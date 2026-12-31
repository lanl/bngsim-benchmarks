"""The release watch: notice a new bngsim release and start its autopilot, unattended.

``tools/release_run.py autopilot VERSION`` takes one release from bump to merged results,
but someone has to start it, and on a cluster that disables ``scrontab`` nothing runs
``check`` on a schedule. The watch closes that gap: ``tools/release_run.py watch``
submits a small Slurm job that queues its successor (``WATCH_MINUTES`` later) and then
looks once, the way ``check`` does:

- a bngsim release on PyPI newer than main's pin (not skipped on purpose), or a pinned
  release no published suite has measured: it starts that release's autopilot, unless
  its ticks are already queued (then there is nothing to do), it was stopped by hand
  (a STOP file: mailed once, left alone), or it is DONE (mailed once);
- no release waiting, but the staleness workflow's issue is open (a change merged after
  the shown release was published left its suites out of date): it runs
  ``tools/release_run.py refresh`` for the pinned release (tools/refresh.py), which
  re-scores and publishes them when a re-score settles it, merges that on green, and
  otherwise says why a re-run is needed (mailed once); not while that release's
  autopilot is ticking (it publishes them);
- a reference engine behind its newest release: mailed once for each set of engines,
  beside whatever it does about bngsim;
- nothing waiting: nothing.

So the chain is one small job every few hours, forever, until ``watch --stop``. An
autopilot chain that died (no tick queued, no DONE, no STOP) is started again by the
next look. Its files are in ``<home>/watch/``: ``log.jsonl`` (every look), ``mailed.json``,
``tick-<job>.log``, ``watch.sbatch`` and the ``STOP`` marker.
"""

from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

import autopilot as ap
import refresh
import release_run as rr

# How often the watch looks, and the look job's size: it fetches, asks PyPI and GitHub,
# submits an autopilot tick or runs a refresh (whose heavy part takes a node of its own),
# so it is small.
WATCH_MINUTES = 360
WATCH_TIME, WATCH_CPUS = "2:00:00", 2  # a refresh waits up to 45 min for CI
JOB_NAME = "bngsim-release-watch"

START, REFRESH, QUIET, NOTE = "START", "REFRESH", "QUIET", "NOTE"
# watch-tick's exit once it has logged and mailed its own failure; any other non-zero
# exit (an uncaught error, a bad option, no python) is mailed by the look job.
REPORTED = 3
# The state of a release's autopilot, from its directory and the queue.
NONE, QUEUED, DONE, STOPPED = "none", "queued", "done", "stopped"


@dataclass
class Look:
    """What the watch sees: check's bngsim code and release, its lines, the reference
    engines behind their newest release, and that release's autopilot."""
    code: int
    version: str | None = None
    lines: list[str] = field(default_factory=list)
    behind: list[str] = field(default_factory=list)   # "<engine> <its newest release>"
    autopilot: str = NONE
    # Another release's autopilot ticking (its version), and a run or bump of this
    # release made by hand (what was found), both of which the watch leaves alone.
    other_autopilot: str | None = None
    by_hand: str | None = None
    pin: str | None = None        # the release main pins (the shown one when none waits)
    stale: bool = False           # the staleness workflow's issue is open
    pin_autopilot: str = NONE     # the pinned release's autopilot


@dataclass
class Action:
    kind: str                 # START: the version's autopilot; REFRESH: refresh it;
    #                           NOTE: mail once; QUIET: nothing
    text: str
    version: str | None = None
    key: str | None = None    # what a NOTE is mailed once for

    def line(self) -> str:
        return f"{self.kind}: {self.text}"


def decide(look: Look) -> Action:
    """The one thing the watch does now: a pure function of what it sees."""
    if look.code == rr.ERROR:
        why = " ".join((look.lines[0] if look.lines else "check could not tell").split())
        return Action(NOTE, f"the watch could not tell whether a release waits: {why}",
                      key=f"error: {why[:120]}")
    if look.code in (rr.RELEASE_WAITING, rr.RUN_WAITING) and look.version:
        v = look.version
        what = ("is on PyPI and main does not pin it" if look.code == rr.RELEASE_WAITING
                else "is pinned on main but no published suite measured it")
        if look.autopilot == QUEUED:
            return Action(QUIET, f"bngsim {v} {what}; its autopilot is running", v)
        if look.autopilot == STOPPED:
            return Action(NOTE, f"bngsim {v} {what}, but its autopilot was stopped by hand "
                                f"(<home>/autopilot-bngsim-{v}/STOP): the watch leaves it. "
                                f"Start it with `tools/release_run.py autopilot {v}`",
                          v, key=f"stopped {v}")
        if look.autopilot == DONE:
            return Action(NOTE, f"bngsim {v} {what}, but its autopilot says its results are "
                                f"merged (<home>/autopilot-bngsim-{v}/DONE): look at "
                                f"published/index.json and `tools/release_run.py next {v}`",
                          v, key=f"done {v}")
        if look.other_autopilot:
            # One release at a time: a second go would bump the same pin and launch a
            # second run on the same nodes. Mailed once, since an older autopilot stuck
            # waiting for a person would hold this one back without a word.
            o = look.other_autopilot
            return Action(NOTE, f"bngsim {v} {what}; it waits for bngsim {o}'s autopilot "
                                f"to finish (or `tools/release_run.py autopilot {o} --stop`)",
                          v, key=f"waits {v} for {o}")
        if look.by_hand:
            return Action(NOTE, f"bngsim {v} {what}, but {look.by_hand} was made by hand (no "
                                f"autopilot of {v} ever ran): the watch leaves it. Hand it to "
                                f"the autopilot with `tools/release_run.py autopilot {v}`",
                          v, key=f"by hand {v}")
        return Action(START, f"bngsim {v} {what}: start its autopilot", v)
    if look.stale and look.pin and look.code != rr.ERROR:
        v = look.pin
        if look.pin_autopilot == QUEUED:
            return Action(QUIET, f"published results are out of date, but bngsim {v}'s "
                                 "autopilot is running: it publishes them", v)
        return Action(REFRESH, f"published results of bngsim {v} are out of date: refresh "
                               "them (`tools/release_run.py refresh`)", v)
    return Action(QUIET, look.lines[0] if look.lines else "nothing to do")


def engines_note(look: Look) -> Action | None:
    """The reference engines behind their newest release, mailed once for each engine release,
    beside whatever the watch does about bngsim."""
    if not look.behind:
        return None
    names = ", ".join(sorted(look.behind))
    return Action(NOTE, f"reference engines behind their newest release: {names} "
                        "(`tools/release_run.py check` says more; bump them in pixi.toml "
                        "/ src/bench/fetch.py)", key=f"engines {names}")


# --------------------------------------------------------------------------- #
# Looking
# --------------------------------------------------------------------------- #
def autopilot_state(args: argparse.Namespace, version: str) -> str:
    """The release's autopilot: queued ticks, else DONE or STOP in its directory, else
    none. A queue that cannot be read counts as queued, so the watch starts no second
    chain."""
    queued = ap.queued_ticks(version)
    if queued is None or queued:
        return QUEUED
    sd = rr.runs_home(args) / f"autopilot-bngsim-{version}"
    if (sd / "STOP").exists():
        return STOPPED
    if (sd / "DONE").exists():
        return DONE
    return NONE


def autopilots_ticking() -> list[str] | None:
    """The releases whose autopilot has a tick queued or running, or None when squeue
    cannot be read."""
    done = rr.SHELL.run(["squeue", "-h", "-u", os.environ.get("USER", ""), "-o", "%j"],
                        env=rr.clean_env(), check=False)
    if done.returncode != 0:
        return None
    prefix = ap.job_name("")
    return sorted({n[len(prefix):] for n in done.out.split() if n.startswith(prefix)})


def made_by_hand(args: argparse.Namespace, version: str) -> str | None:
    """A bump or run of ``version`` in the runs home that no autopilot made (its
    autopilot directory has no log): a person's, which the watch must not take over. A
    run elsewhere (another --home, a --run outside it) is not seen."""
    home = rr.runs_home(args)
    if (home / f"autopilot-bngsim-{version}" / "log.jsonl").exists():
        return None
    for name in (f"bump-bngsim-{version}", f"run-bngsim-{version}"):
        if (home / name).exists():
            return f"<home>/{name}"
    runs = sorted(p.name for p in home.glob(f"run-bngsim-{version}-*") if p.is_dir())
    return f"<home>/{runs[0]}" if runs else None


def look(args: argparse.Namespace, *, releases=None, fetch=None) -> Look:
    """check's view of bngsim and the reference engines, from origin/main and PyPI."""
    repo = Path(args.repo).resolve()
    ref = f"{args.remote}/main"
    try:
        if not getattr(args, "no_fetch", False):
            rr.git(repo, "fetch", "--quiet", args.remote)
        toml = rr.git_show(repo, ref, "pixi.toml")
        if toml is None:
            raise rr.DriverError(f"no pixi.toml at {ref} in {repo}")
        pin = rr.pinned_bngsim(toml)
        skipped = json.loads(rr.git_show(repo, ref, "published/skipped-releases.json") or "{}")
        found = releases if releases is not None else rr.pypi_releases()
    except (rr.DriverError, OSError, ValueError) as exc:
        return Look(rr.ERROR, lines=[str(exc)])
    if not found:
        return Look(rr.ERROR, lines=["PyPI lists no final bngsim release"])
    code, version, lines = rr.bngsim_step(pin, skipped, found,
                                          lambda: rr.git_show(repo, ref, "published/index.json"))
    behind: list[str] = []
    try:
        pins = rr.engine_pins(toml, rr.git_show(repo, ref, "pixi.lock") or "",
                              rr.git_show(repo, ref, "src/bench/fetch.py") or "",
                              rr.git_show(repo, ref, "src/bench/env.py") or "",
                              rr.git_show(repo, ref, "src/bench/julia/Project.toml") or "")
        behind = [f"{r['engine']} {r.get('latest')}" for r in rr.engine_report(pins, fetch)
                  if r["behind"]]
    except Exception as exc:  # noqa: BLE001 - an engine lookup must not stop the watch
        lines.append(f"the reference engines could not be compared: {exc}")
    out = Look(code, version, lines, behind, pin=pin)
    if version:
        out.autopilot = autopilot_state(args, version)
        if out.autopilot != QUEUED:
            ticking = autopilots_ticking()
            if ticking is None:
                out.autopilot = QUEUED  # not known: start nothing, look again later
            else:
                others = [v for v in ticking if v != version]
                out.other_autopilot = others[0] if others else None
                out.by_hand = made_by_hand(args, version)
    elif pin:
        try:
            out.stale = refresh.stale_issue() is not None
        except rr.DriverError as exc:
            lines.append(f"the staleness issue could not be read: {exc}")
        if out.stale:
            # Not while any release's autopilot ticks: its publication is on its way, and
            # a refresh beside it would edit published/ under it.
            out.pin_autopilot = autopilot_state(args, pin)
            ticking = autopilots_ticking()
            if ticking is None or ticking:
                out.pin_autopilot = QUEUED
    return out


# --------------------------------------------------------------------------- #
# Doing it
# --------------------------------------------------------------------------- #
def state_dir(args: argparse.Namespace) -> Path:
    d = rr.runs_home(args) / "watch"
    d.mkdir(parents=True, exist_ok=True)
    return d


def log(args: argparse.Namespace, **entry) -> None:
    with open(state_dir(args) / "log.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"at": rr.now(), **entry}) + "\n")


def mail_once(args: argparse.Namespace, key: str, subject: str, body: str) -> None:
    """Mail ``body`` unless a mail with ``key`` was sent before; one that could not be
    sent is tried again at the next look."""
    if getattr(args, "no_mail", False):
        return
    sd = state_dir(args)
    mailed = rr.read_json(sd / "mailed.json") or {}
    if key in mailed:
        return
    user = ap.mail_to(args)
    sent = bool(user) and shutil.which("mail") is not None and subprocess.run(
        ["mail", "-s", f"bngsim release watch: {subject}", user], input=body, text=True,
        check=False).returncode == 0
    if sent:
        mailed[key] = rr.now()
        (sd / "mailed.json").write_text(json.dumps(mailed, indent=1) + "\n", encoding="utf-8")
    else:
        log(args, kind="mail-failed", key=key)


def start_autopilot(args: argparse.Namespace, version: str) -> None:
    """``tools/release_run.py autopilot VERSION`` with the watch's own checkout, home,
    configs and mail."""
    ap.cmd_autopilot(argparse.Namespace(
        version=version, stop=False, run=None, repo=args.repo, remote=args.remote,
        home=getattr(args, "home", None), configs=getattr(args, "configs", None),
        mail_user=getattr(args, "mail_user", None), no_mail=getattr(args, "no_mail", False),
        no_fetch=True))


def forget_errors(args: argparse.Namespace) -> None:
    """After a look that could tell, the next failure is news again: drop the error
    keys from what was mailed."""
    path = state_dir(args) / "mailed.json"
    mailed = rr.read_json(path) or {}
    kept = {k: t for k, t in mailed.items() if not k.startswith("error")}
    if kept != mailed:
        path.write_text(json.dumps(kept, indent=1) + "\n", encoding="utf-8")


def run_refresh(args: argparse.Namespace, version: str) -> None:
    """``tools/release_run.py refresh VERSION``, as a person would run it (without the
    look job's Slurm variables, so its heavy part takes a compute node of its own); a
    refresh that cannot go on is mailed once for what it says."""
    me = Path(__file__).resolve().parent / "release_run.py"
    argv = [sys.executable, str(me), "refresh", version, "--repo", str(Path(args.repo).resolve()),
            "--home", str(rr.runs_home(args)),
            *(["--configs", str(Path(args.configs).resolve())]
              if getattr(args, "configs", None) else [])]
    p = subprocess.run(argv, env=rr.clean_env(), text=True, capture_output=True, check=False)
    out = (p.stdout + p.stderr).strip()
    log(args, kind="refresh", version=version, rc=p.returncode, tail=out[-2000:])
    rr.say(out[-4000:])
    if p.returncode not in (0, refresh.WAITING):
        why = " ".join(out.splitlines()[-3:])[:600]
        mail_once(args, f"refresh {version}: {why[:200]}", f"bngsim {version}: the refresh "
                  "needs a person", f"`tools/release_run.py refresh {version}` exited "
                  f"{p.returncode}: {why}\n")


def sync_checkout(args: argparse.Namespace, *, dry_run: bool = False) -> str | None:
    """Fast-forward the checkout the watch and the autopilots run from (``--repo``: a
    checkout of their own, ``<home>/driver``, never a person's or a coordinator's, which
    test jobs and worktree environments also run from) to origin/main, so a driver fix
    merged there (and a refresh, which needs main's code) takes effect with no one
    pulling: only when it is main or a detached HEAD main is ahead of, with no local
    changes to tracked files, and no release's autopilot is ticking (a release in flight
    keeps the driver it started with). With ``dry_run``, only say what it would do. None
    when it is current or was moved on; else why not, for a person."""
    repo = Path(args.repo).resolve()
    # Only a linked worktree (git's own dir is not the common one): a main checkout is
    # someone's own, and the jobs and environments run from it must not move.
    git_dir = rr.git(repo, "rev-parse", "--absolute-git-dir", check=False)
    common = rr.git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir", check=False)
    if not git_dir or git_dir == common:
        return (None if dry_run else
                f"{repo} is a main checkout, which the watch never moves: run the watch "
                "from a driver worktree of its own (docs/release_run.md)")
    ticking = autopilots_ticking()
    if ticking is None or ticking:
        return None  # hands off mid-release; the next look tries again
    if getattr(args, "no_fetch", False):
        return None
    rr.git(repo, "fetch", "--quiet", args.remote)
    main = rr.git(repo, "rev-parse", f"{args.remote}/main")
    if rr.git(repo, "rev-parse", "HEAD") == main:
        return None
    branch = rr.git(repo, "rev-parse", "--abbrev-ref", "HEAD", check=False)
    if branch not in ("main", "HEAD"):  # HEAD: detached, as a driver worktree is
        return f"{repo} is on {branch or 'no branch'}, not main"
    if rr.git(repo, "status", "--porcelain", "--untracked-files=no", check=False):
        return f"{repo} has local changes"
    if dry_run:
        rr.say(f"would fast-forward {repo} to {args.remote}/main ({main[:12]})")
        return None
    done = rr.SHELL.run(["git", "-C", str(repo), "merge", "--ff-only", "--quiet",
                         f"{args.remote}/main"], env=rr.clean_env(), check=False)
    if done.returncode != 0:
        return f"{repo} cannot fast-forward to {args.remote}/main ({main[:12]})"
    log(args, kind="synced", to=main)
    return None


def watch_tick(args: argparse.Namespace) -> int:
    stuck = sync_checkout(args, dry_run=getattr(args, "dry_run", False))
    if stuck:
        rr.say(f"not synced: {stuck}")
        if not getattr(args, "dry_run", False):
            mail_once(args, f"checkout {stuck}", "its checkout is not main's",
                      f"{stuck}: driver fixes merged on main (and refresh) do not reach the "
                      "watch and the autopilots until it is on main, clean.\n")
    seen = look(args)
    action, engines = decide(seen), engines_note(seen)
    rr.say(action.line())
    if engines:
        rr.say(engines.line())
    if getattr(args, "dry_run", False):
        return 0
    log(args, kind=action.kind, text=action.text)
    if engines and engines.key:
        mail_once(args, engines.key, engines.text[:80], engines.text + "\n")
    if action.kind == NOTE and action.key:
        mail_once(args, action.key, action.text[:80], action.text + "\n")
    elif action.kind == REFRESH and action.version:
        run_refresh(args, action.version)
    elif action.kind == START and action.version:
        start_autopilot(args, action.version)
        log(args, kind="started", version=action.version)
        mail_once(args, f"started {action.version}", f"started bngsim {action.version}",
                  action.text + f"\n\nIts log: {rr.runs_home(args)}/autopilot-bngsim-"
                  f"{action.version}/log.jsonl\n")
    if seen.code != rr.ERROR:
        forget_errors(args)  # the whole look went through: the next failure is news
    return 0


def cmd_watch_tick(args: argparse.Namespace) -> int:
    """One look. Any error is logged and mailed (once for its kind); the chain goes on."""
    try:
        return watch_tick(args)
    except Exception as exc:  # noqa: BLE001 - the watch must report, not die silently
        what = f"{type(exc).__name__}: {exc}"
        rr.say(f"the look failed: {what}")
        try:
            log(args, kind="error", text=what)
            mail_once(args, f"error {type(exc).__name__}: {str(exc)[:120]}",
                      "the look failed", what + "\n")
        except Exception:  # noqa: BLE001
            return 1  # not reported: the look job mails it
        return REPORTED


# --------------------------------------------------------------------------- #
# The watch job: a Slurm job that queues the next look, then looks
# --------------------------------------------------------------------------- #
def watch_script(args: argparse.Namespace, cfg: dict) -> str:
    """The look job. One at a time (a lock in the state directory: a second chain's job
    exits at once and so ends that chain); it queues its successor first, so a look
    killed by its time limit or a node failure does not end the chain; a STOP file ends
    it. A successor it cannot queue is mailed."""
    sd = state_dir(args)
    q = shlex.quote
    py = sys.executable
    me = Path(__file__).resolve().parent / "release_run.py"
    sb = ["#!/bin/bash", f"#SBATCH --job-name={JOB_NAME}", f"#SBATCH --output={sd}/tick-%j.log",
          f"#SBATCH --time={WATCH_TIME}", "#SBATCH --nodes=1", "#SBATCH --ntasks=1",
          f"#SBATCH --cpus-per-task={WATCH_CPUS}", "#SBATCH --no-requeue"]
    for key in ("account", "partition", "qos"):
        if cfg.get(key):
            sb.append(f"#SBATCH --{key}={cfg[key]}")
    setup = [str(s) for s in cfg.get("setup") or []]
    argv = [py, str(me), "watch-tick", "--repo", str(Path(args.repo).resolve()),
            "--remote", args.remote, "--home", str(rr.runs_home(args)),
            *(["--configs", str(Path(args.configs).resolve())]
              if getattr(args, "configs", None) else []),
            *(["--mail-user", args.mail_user] if getattr(args, "mail_user", None) else []),
            *(["--no-mail"] if getattr(args, "no_mail", False) else [])]
    to = "" if getattr(args, "no_mail", False) else ap.mail_to(args)
    say_mail = (f'echo "$1" | mail -s "bngsim release watch: look job" {q(to)}'
                if to else 'echo "$1" >&2')
    stop = q(str(sd / "STOP"))
    return "\n".join([
        *sb, "set -u", *setup,
        # Each look inherits the last one's environment and runs setup again: keep PATH
        # from growing without end.
        'PATH=$(printf %s "$PATH" | awk -v RS=: \'!seen[$0]++\' | paste -sd: -)',
        f"notify() {{ {say_mail}; }}",
        f"cd {q(str(Path(args.repo).resolve()))}",
        f"exec 9>{q(str(sd / 'watch.lock'))}",
        'flock -n 9 || { echo "another look holds the lock: this chain ends"; exit 0; }',
        f"[ -e {stop} ] && exit 0",
        "next=",
        "for try in 1 2 3; do",
        "  next=$(sbatch --parsable --dependency=afterany:$SLURM_JOB_ID "
        f"--begin=now+{WATCH_MINUTES}minutes {q(str(sd / 'watch.sbatch'))}) && break",
        "  sleep 60",
        "done",
        '[ -z "$next" ] && notify "could not queue the next look after job $SLURM_JOB_ID: '
        'the watch stops; start it again with tools/release_run.py watch"',
        shlex.join(argv),
        "rc=$?",
        # 0: looked; REPORTED: the look failed and mailed it. Anything else did not get
        # that far (no python, an import or syntax error, an option the checkout no
        # longer has), so it is mailed here.
        f'[ $rc -ne 0 ] && [ $rc -ne {REPORTED} ] && notify "look job $SLURM_JOB_ID '
        'exited $rc (see its log); the next look is queued"',
        f'[ -e {stop} ] && [ -n "$next" ] && scancel "$next"',
        "exit 0", ""])


def queued_looks(*, pending_only: bool = False) -> list[str] | None:
    done = rr.SHELL.run(["squeue", "-h", "-u", os.environ.get("USER", ""), "-n", JOB_NAME,
                         *(["-t", "PENDING"] if pending_only else []), "-o", "%i"],
                        env=rr.clean_env(), check=False)
    return done.out.split() if done.returncode == 0 else None


def cmd_watch(args: argparse.Namespace) -> int:
    """Start (or stop, with --stop) the watch's look jobs."""
    sd = state_dir(args)
    if args.stop:
        (sd / "STOP").write_text(rr.now() + "\n", encoding="utf-8")
        pending = queued_looks(pending_only=True)
        if pending is None:
            raise rr.DriverError("squeue could not be read: the STOP file is written, so "
                                 "the next look ends the chain")
        for j in pending:
            rr.SHELL.run(["scancel", j], env=rr.clean_env(), check=False)
        rr.say(f"the release watch stopped: {len(pending)} queued look(s) cancelled. Remove "
               f"{sd / 'STOP'} and run watch again to start it")
        return 0
    queued = queued_looks()
    if queued is None:
        raise rr.DriverError("squeue could not be read, so whether a look is queued is not "
                             "known: try again")
    if queued:
        rr.say(f"the release watch is already running: job(s) {', '.join(queued)}; log "
               f"{sd / 'log.jsonl'}")
        return 0
    (sd / "STOP").unlink(missing_ok=True)
    cfg = rr.load_yaml(rr.configs_in(Path(args.configs or args.repo).resolve())[
        rr.CORRECTNESS_CONFIG])
    script = sd / "watch.sbatch"
    script.write_text(watch_script(args, cfg), encoding="utf-8")
    script.chmod(0o755)
    done = rr.SHELL.run(["sbatch", "--parsable", str(script)], env=rr.clean_env(slurm=True))
    rr.say(f"the release watch: job {done.out.strip()} submitted; it looks every "
           f"{WATCH_MINUTES // 60} h and starts a release's autopilot when one waits. Log: "
           f"{sd / 'log.jsonl'}; what it would do now: `tools/release_run.py watch-tick "
           "--dry-run`; stop: `tools/release_run.py watch --stop`")
    return 0


def add_parsers(sub, common) -> None:
    """``watch`` and ``watch-tick``, for release_run.py's command line."""
    p = sub.add_parser("watch", help="look for a new bngsim release every few hours, in "
                                     "Slurm jobs, and start its autopilot")
    common(p, configs=True)
    p.add_argument("--mail-user", help="who is mailed (default: git config user.email)")
    p.add_argument("--no-mail", action="store_true")
    p.add_argument("--stop", action="store_true", help="cancel the queued looks and stop")
    p.set_defaults(fn=cmd_watch)
    p = sub.add_parser("watch-tick", help="look once (the watch's job); --dry-run only says "
                                          "what it would do")
    common(p, configs=True)
    p.add_argument("--mail-user", help="who is mailed (default: git config user.email)")
    p.add_argument("--no-mail", action="store_true")
    p.add_argument("--dry-run", action="store_true", help="say what it would do; do nothing")
    p.set_defaults(fn=cmd_watch_tick)
