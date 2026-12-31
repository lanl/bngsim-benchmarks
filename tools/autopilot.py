"""The release autopilot: one action at a time, from bump to merged results.

``tools/release_run.py next VERSION`` says what a release needs now, in one line:

    RUN: <command>        an automatic step is ready (tick takes it)
    WAIT: <why>           jobs are running, or CI is; nothing to do yet
    PERSON: <what>        a decision only a person can make; the line says where to look
    DONE: <what>          the results are merged

and exits 0, 10, 20 or 30 to match. ``tools/release_run.py tick VERSION`` takes the RUN
step itself, mails once for a new PERSON line, and writes every decision to the
autopilot's log. ``tools/release_run.py autopilot VERSION`` submits a small Slurm job
that queues the next tick and then ticks; so a release runs to its merged results with
no one watching its jobs, and survives the session that started it.

Every decision is made again from evidence each time, the same evidence the driver's
own steps use: origin/main's pin, the pull requests on GitHub, RUN.json and SWEEPS.json,
Slurm's accounting, and the run's report (release-run/report.json). The autopilot keeps
no state of its own but its log and what it has mailed (``<home>/autopilot-bngsim-V/``).

Where it stops for a person, by design: a reference engine behind its newest release
before the launch (the release is measured against the newest engines: bump it on main
first, or write ``ENGINES_OK`` in the autopilot's directory to run on the pins as they
are), a bump that is not clean, CI that fails, a pull request closed by hand, a disagreement that stands in a core suite (the report's
``needs_human``), BNGsim wrong in a core suite otherwise (``bngsim_wrong``), jobs still
without a result after ``MAX_ROUNDS`` rounds, a results pull request that leaves out a
suite, set or sweep (it would drop off the pages, which show only the shown release),
and any step or check that errs. A sweep's
findings do not stop it: they are published with the sweep (its row says how many models
were left out, and why) and listed in the mail that says the release is done; so are
units that fit no allocation. New reference failures do not
stop it either: they are recorded results (published/reference-failures.md).

The heavy steps (installing an environment, importing the engines) are run with the
tick's Slurm variables removed, so the driver places each on a compute node of its own
size, as it does from a login node (``release_run.reexec_on_node``); the tick job itself
stays small.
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
from typing import Any

import release_run as rr

RUN, WAIT, PERSON, DONE = "RUN", "WAIT", "PERSON", "DONE"
EXIT = {RUN: 0, WAIT: 10, PERSON: 20, DONE: 30}
# Rounds of a run (its first and each resume) before jobs still without a result are a
# person's to look at: a unit that fails the same way every round is not a scheduling
# problem.
MAX_ROUNDS = 4
# A tick looks at a pull request's CI for at most this long (two looks a minute apart,
# rr.wait_for_checks); ``next`` off a compute node looks once.
CI_LOOK_SECONDS, CI_LOOK_POLL = 180.0, 60.0
# Suite job states that are final, or wait for a person (blocked and withheld timings
# wait for an attribution): another round gives them nothing.
FINAL_STATES = ("fresh", "blocked", "withheld")
TICK_MINUTES, PERSON_TICK_MINUTES = 30, 120
TICK_TIME, TICK_CPUS = "10:00:00", 2
# In the autopilot's directory: a person's word that this release runs on the engine pins
# as they are, though one is behind its newest release.
ENGINES_OK = "ENGINES-OK"


@dataclass
class Step:
    argv: list[str]
    cwd: str | None = None  # where it runs (a worktree's own driver runs in the worktree)


@dataclass
class Action:
    kind: str
    text: str
    steps: list[Step] = field(default_factory=list)

    def line(self) -> str:
        return f"{self.kind}: {self.text}"


@dataclass
class Evidence:
    """What a release looks like now, from the driver's own sources."""
    version: str
    pinned: bool = False                       # origin/main pins this bngsim
    bump_pr: dict[str, Any] | None = None      # the bump's pull request
    run_exists: bool = False                   # RUN.json
    run_dry: bool = False
    launched: bool = False                     # RUN.json with a submitted job
    run_round: int = 0
    run_given: bool = False                    # --run named a worktree other than go's
    suites_active: bool = False                # a suites' job has not ended
    report: dict[str, Any] | None = None       # release-run/report.json
    report_current: bool = False               # written after the newest submission
    sweeps_launched: bool = False
    sweeps_round: int = 0
    sweeps_active: bool = False
    sweeps_collected: bool = False             # collected after the newest submission
    sweeps_open: dict[str, int] | None = field(default_factory=dict)  # None: not looked
    publish_branch: bool = False               # publish-bngsim-V committed, not pushed
    publish_pr: dict[str, Any] | None = None
    publish_ci: str | None = None              # pass / fail / skipped / timeout
    publish_head: str | None = None
    # What the results pull request leaves out (PUBLISH-PR.md's "Not published" lines).
    publish_left_out: list[str] = field(default_factory=list)
    # Before the launch: the reference engines behind their newest release on main's pins
    # ("<engine> <newest>"), and whether a person said to run on the pins as they are.
    engines_behind: list[str] | None = field(default_factory=list)  # None: not known
    engines_ok: bool = False


# --------------------------------------------------------------------------- #
# The decision: a pure function of the evidence
# --------------------------------------------------------------------------- #
def unfit_jobs(report: dict[str, Any], round_: int) -> set[str]:
    """The jobs of this round's units that fit no allocation (never submitted)."""
    return {j for c in report.get("cannot_fit") or [] if int(c.get("round") or 0) == round_
            for u in c.get("units") or [] for j in u}


def resumable(report: dict[str, Any], round_: int) -> list[tuple[str, dict[str, Any]]]:
    """The suites' jobs without a current result that another round may give one: not
    the final ones, and not those that fit no allocation (another round would not
    submit them either)."""
    unfit = unfit_jobs(report, round_)
    return [(name, o) for name, s in (report.get("suites") or {}).items()
            for o in s.get("open") or [] if o.get("state") not in FINAL_STATES
            and o.get("job") not in unfit]


def findings(report: dict[str, Any]) -> list[str]:
    """What in the core suites a person must decide before the results are published."""
    out = []
    if report.get("attributions_problem"):
        out.append(f"the publication's attributions: {report['attributions_problem']}")
    for x in report.get("needs_human") or []:
        out.append(f"disagreement that stands: {x['where']}")
    for x in report.get("bngsim_wrong") or []:
        out.append(f"BNGsim wrong: {x['where']} ({x.get('outcome')})")
    return out


def left_out(body: str) -> list[str]:
    """The names publish lists as not published in a pull request body it wrote: each
    ``- <name>: <why>`` line under a ``release_run.LEFT_OUT_HEAD`` line, up to the next
    line that is not one."""
    out, under = [], False
    for ln in body.splitlines():
        if ln.strip() == rr.LEFT_OUT_HEAD:
            under = True
            continue
        if under and ln.startswith("- "):
            out.append(ln[2:].split(": ", 1)[0].strip())
            continue
        under = False
    return out


def decide(e: Evidence, *, report_md: Path, sweeps_report: Path | None,
           cmds: dict[str, Step]) -> Action:
    """The one thing the release needs now. ``cmds``: the driver's commands by name
    (``commands``)."""
    v = e.version
    # The results.
    if e.publish_pr is not None:
        state = e.publish_pr.get("state")
        url = e.publish_pr.get("url")
        if state == "MERGED":
            return Action(DONE, f"bngsim {v}'s results are merged ({url})")
        if state == "CLOSED":
            return Action(PERSON, f"the results pull request {url} was closed without being "
                                  "merged: reopen it, or remove the publish worktree and branch "
                                  "to publish again")
        if e.publish_ci == "pass" and e.publish_left_out:
            # A set or sweep that failed to publish would drop off the pages without a
            # word: the pages show only the shown release's results.
            return Action(PERSON, f"the results pull request {url} leaves out "
                                  f"{', '.join(e.publish_left_out)} (its body says why): "
                                  "publish them into it and take their lines out of its "
                                  "body, or merge it by hand as it is")
        if e.publish_ci == "pass":
            return Action(RUN, f"merge {url} (CI passed at {str(e.publish_head)[:12]})",
                          [Step(["gh", "pr", "merge", str(e.publish_pr["number"]), "--repo",
                                 rr.PR_REPO, "--merge", "--match-head-commit",
                                 str(e.publish_head)])])
        if e.publish_ci in ("fail", "skipped"):
            return Action(PERSON, f"CI of the results pull request {url}: {e.publish_ci}")
        return Action(WAIT, f"CI of the results pull request {url}")
    if e.publish_branch:
        return Action(RUN, f"push publish-bngsim-{v} and open its pull request",
                      [Step(["push-publish", v])])
    # The bump, up to a submitted run: go does each of these steps, once.
    if not e.launched:
        if e.bump_pr is not None and e.bump_pr.get("state") == "CLOSED" and not e.pinned:
            return Action(PERSON, f"the bump pull request {e.bump_pr.get('url')} was closed "
                                  "without being merged")
        if e.run_given:
            return Action(PERSON, f"--run names a worktree that is not launched; go "
                                  f"launches only <home>/run-bngsim-{v}: launch that one by "
                                  "hand, or drop --run")
        if e.run_dry:
            return Action(PERSON, f"<home>/run-bngsim-{v} holds a dry run: remove it "
                                  "(`git worktree remove --force`), then the autopilot "
                                  "launches the real one")
        if e.run_exists and e.run_round >= MAX_ROUNDS:
            return Action(PERSON, f"the launch of bngsim {v} has submitted nothing in "
                                  f"{e.run_round} rounds (RUN.json's events say why)")
        if e.engines_behind is None and not e.engines_ok:
            # Not known is not current: a lookup that failed must not let a release
            # past a hold. The next tick looks again.
            return Action(WAIT, "the reference engines could not be compared with their "
                                "newest releases: looking again next tick")
        if e.engines_behind and not e.engines_ok:
            # A release is measured against the newest engines: bump them on main first.
            where = (f"; then remove <home>/run-bngsim-{v} (made at the old pins, never "
                     "launched) so go makes it again at main" if e.run_exists else "")
            return Action(PERSON, f"reference engines behind their newest release: "
                                  f"{', '.join(e.engines_behind)}. Bump them on main first "
                                  f"(bngsim {v} then runs on them){where}; or write "
                                  f"<home>/autopilot-bngsim-{v}/{ENGINES_OK} to run on the "
                                  "pins as they are")
        what = ("launch the run and the sweeps" if e.pinned else
                "bump, open the pull request, merge it when CI passes, launch")
        return Action(RUN, f"go {v} ({what})", [cmds["go"]])
    # A launched run.
    if e.suites_active or e.sweeps_active:
        which = " and ".join(w for w, on in (("the suites", e.suites_active),
                                             ("the sweeps", e.sweeps_active)) if on)
        return Action(WAIT, f"{which}' Slurm jobs of bngsim {v} are running or queued "
                            f"(round {e.run_round})")
    if not e.sweeps_launched:
        return Action(RUN, f"go {v} (launch the sweeps)", [cmds["go-sweeps"]])
    if not e.report_current:
        return Action(RUN, f"collect the suites of round {e.run_round} (no report after "
                           "their jobs ended)", [cmds["collect"]])
    if not e.sweeps_collected:
        return Action(RUN, f"collect the sweeps of round {e.sweeps_round}",
                      [cmds["sweeps-collect"]])
    found = findings(e.report or {})
    if found:
        return Action(PERSON, f"{len(found)} finding(s) in the core suites need a person "
                              f"before publishing: {'; '.join(found[:3])}"
                              + (" ..." if len(found) > 3 else "") + f" (see {report_md}). "
                              "Settle each (attribute it in published/attributions.yaml on "
                              "main and pin that commit, `tools/release_run.py publish-commit "
                              f"{v} <sha>`, or file it), then `tools/release_run.py report "
                              f"--run {report_md.parent.parent}`: the autopilot goes on once "
                              "the report has none")
    if e.sweeps_open is None:
        return Action(WAIT, "the sweeps' jobs are judged on a compute node: the tick does "
                            f"that (or `tools/release_run.py status {v}`)")
    steps, why = [], []
    left = resumable(e.report or {}, e.run_round)
    if left:
        if e.run_round >= MAX_ROUNDS:
            return Action(PERSON, f"{len(left)} suite job(s) still without a result after "
                                  f"{e.run_round} rounds (see {report_md})")
        steps.append(cmds["resume"])
        why.append(f"{len(left)} suite job(s)")
    open_sweeps = {k: n for k, n in e.sweeps_open.items() if n}
    if open_sweeps and e.sweeps_round < MAX_ROUNDS:
        steps.append(cmds["sweeps-resume"])
        why.append(f"{sum(open_sweeps.values())} sweep job(s)")
    if steps:
        return Action(RUN, f"resume: {', '.join(why)} without a current result", steps)
    return Action(RUN, f"publish bngsim {v}" + (
        f" (sweeps still open after {MAX_ROUNDS} rounds are left out: "
        f"{', '.join(sorted(open_sweeps))}; see {sweeps_report})" if open_sweeps else ""),
                  [cmds["publish"]])


# --------------------------------------------------------------------------- #
# The evidence
# --------------------------------------------------------------------------- #
def _newest_submission(manifest: dict[str, Any]) -> str:
    return max((str(e.get("submitted") or "") for e in manifest.get("submissions") or []
                if e.get("job_id")), default="")


def _active(manifest: dict[str, Any]) -> bool:
    ids = rr.manifest_ids(manifest)
    try:
        return bool(rr.active_ids(manifest)) or rr.squeue_lists(ids)
    except rr.DriverError:
        return True  # sacct not read: wait, and look again next tick


def _sweeps_open(spath: Path) -> dict[str, int]:
    """Each launched sweep's jobs that may still get a result (``bench sweep plan``)."""
    sr = rr._sweeps_run()
    run = sr.SweepRun(spath).load()
    done = rr.SHELL.run(sr.plan_argv(run), cwd=run.path, env=rr.clean_env(), check=False)
    if done.returncode != 0:
        raise rr.DriverError(f"bench sweep plan failed ({done.returncode}): "
                             f"{(done.err or done.out).strip()[-300:]}")
    return {name: s["open"] for name, s in sr.parse_plan(done.out).items()}


def _head(wt: Path) -> str | None:
    return (rr.git(wt, "rev-parse", "HEAD", check=False) or None) if wt.exists() else None


def _pr_body(number: int, local: Path) -> str:
    """The pull request's body as GitHub shows it now (a person may have published what
    was missing and taken its lines out); the body publish wrote, if GitHub cannot say."""
    done = rr.SHELL.run(["gh", "pr", "view", str(number), "--repo", rr.PR_REPO, "--json",
                         "body"], env=rr.clean_env(), check=False)
    if done.returncode == 0:
        try:
            return str(json.loads(done.out or "{}").get("body") or "")
        except ValueError:
            pass
    return local.read_text(encoding="utf-8") if local.is_file() else ""


def engines_behind(repo: Path, ref: str, fetch=None) -> list[str] | None:
    """The reference engines ``ref`` pins that are behind their newest release, as
    ``check`` reports them (AMICI by its backports); None when any lookup failed, since
    an engine not looked up is not known to be current."""
    try:
        pins = rr.engine_pins(rr.git_show(repo, ref, "pixi.toml") or "",
                              rr.git_show(repo, ref, "pixi.lock") or "",
                              rr.git_show(repo, ref, "src/bench/fetch.py") or "",
                              rr.git_show(repo, ref, "src/bench/env.py") or "",
                              rr.git_show(repo, ref, "src/bench/julia/Project.toml") or "")
        rows = rr.engine_report(pins, fetch)
    except Exception as exc:  # noqa: BLE001 - said, and treated as not known
        rr.say(f"the reference engines could not be compared: {exc}")
        return None
    if any(r.get("error") for r in rows):
        rr.say("the reference engines could not all be compared: "
               + "; ".join(f"{r.get('engine')}: {r['error']}" for r in rows if r.get("error")))
        return None
    return [f"{r['engine']} {r.get('latest')}" for r in rows if r.get("behind")]


def observe(args: argparse.Namespace, version: str, *, heavy: bool = True) -> Evidence:
    """The evidence. Without ``heavy`` (``next`` on a login node), the sweeps' plan is not
    read and CI gets one look."""
    repo = Path(args.repo).resolve()
    home = rr.runs_home(args)
    e = Evidence(version)
    rr.git(repo, "fetch", "--quiet", args.remote)
    e.pinned = rr.pinned_bngsim(rr.git_show(repo, f"{args.remote}/main", "pixi.toml") or "") \
        == version
    run_dir = rr.run_path(args, version)
    e.run_given = run_dir != home / f"run-bngsim-{version}"
    m = rr.read_json(run_dir / rr.MANIFEST)
    if m:
        e.run_exists = True
        e.run_dry = bool(m.get("dry_run"))
        e.run_round = int(m.get("round") or 1)
    if m and not m.get("dry_run") and any(x.get("job_id") for x in m.get("submissions") or []):
        e.launched = True
        e.suites_active = _active(m)
        rep = rr.read_json(run_dir / rr.STATE / "report.json")
        e.report = rep
        e.report_current = bool(rep) and str(rep.get("generated") or "") >= \
            _newest_submission(m)
    if not e.launched:
        e.bump_pr = rr.find_pr(f"bump-bngsim-{version}", _head(home / f"bump-bngsim-{version}"))
        # The pins the launch would run on: a run worktree made but never launched is
        # resumed at its own commit, so it is its pins that count; else main's.
        ref = (_head(run_dir) if e.run_exists else None) or f"{args.remote}/main"
        e.engines_behind = engines_behind(repo, ref)
        e.engines_ok = (home / f"autopilot-bngsim-{version}" / ENGINES_OK).exists()
    spath = rr.sweeps_path(args, version)
    if spath is not None:
        sm = rr.read_json(spath / rr.SWEEPS_MANIFEST) or {}
        if any(x.get("job_id") for x in sm.get("submissions") or []):
            e.sweeps_launched = True
            e.sweeps_round = int(sm.get("round") or 1)
            e.sweeps_active = _active(sm)
            e.sweeps_collected = str(sm.get("collected") or "") >= _newest_submission(sm)
            if e.launched and not e.suites_active and not e.sweeps_active \
                    and e.sweeps_collected:
                e.sweeps_open = _sweeps_open(spath) if heavy else None
    pub = home / f"publish-bngsim-{version}"
    # A closed pull request counts while the publish worktree is still at its head: one
    # a person closed must not be pushed and merged again.
    e.publish_pr = rr.find_pr(f"publish-bngsim-{version}", _head(pub))
    if e.publish_pr is None and pub.exists():
        ahead = rr.git(pub, "rev-list", "--count", f"{args.remote}/main..HEAD", check=False)
        e.publish_branch = ahead not in ("", "0")
    if e.publish_pr is not None and e.publish_pr.get("state") == "OPEN":
        e.publish_left_out = left_out(_pr_body(e.publish_pr["number"],
                                               run_dir / rr.STATE / "PUBLISH-PR.md"))
        e.publish_ci, _, e.publish_head = rr.wait_for_checks(
            e.publish_pr["number"], timeout=CI_LOOK_SECONDS if heavy else 0.0,
            poll=CI_LOOK_POLL)
    return e


# --------------------------------------------------------------------------- #
# Doing it
# --------------------------------------------------------------------------- #
def state_dir(args: argparse.Namespace, version: str) -> Path:
    d = rr.runs_home(args) / f"autopilot-bngsim-{version}"
    d.mkdir(parents=True, exist_ok=True)
    return d


def log(args: argparse.Namespace, version: str, **entry: Any) -> None:
    entry = {"at": rr.now(), **entry}
    with open(state_dir(args, version) / "log.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")


def mail_to(args: argparse.Namespace) -> str:
    return getattr(args, "mail_user", None) or rr.git(Path(args.repo), "config", "user.email",
                                                      check=False)


def mail(args: argparse.Namespace, version: str, subject: str, body: str) -> bool:
    """Send a mail; True only when it was sent (or mail is turned off on purpose)."""
    if getattr(args, "no_mail", False):
        return True
    user = mail_to(args)
    if not user or not shutil.which("mail"):
        return False
    p = subprocess.run(["mail", "-s", f"bngsim {version} release: {subject}", user],
                       input=body, text=True, check=False)
    return p.returncode == 0


def mail_once(args: argparse.Namespace, version: str, key: str, subject: str,
              body: str) -> None:
    """Mail ``body`` unless a mail with ``key`` was sent before; a mail that could not
    be sent is tried again next tick."""
    sd = state_dir(args, version)
    mailed = rr.read_json(sd / "mailed.json") or {}
    if key in mailed:
        return
    if mail(args, version, subject, body):
        mailed[key] = rr.now()
        (sd / "mailed.json").write_text(json.dumps(mailed, indent=1) + "\n", encoding="utf-8")
    else:
        log(args, version, kind="mail-failed", key=key)


def commands(args: argparse.Namespace, version: str) -> dict[str, Step]:
    """The driver's commands, as a person would run them: go, launch and publish from
    this checkout, with its configs and runs home; a collect with the run's own copy of
    the driver, in its own environment (it imports the run's bngsim, as the run's collect
    job does)."""
    py = sys.executable
    tools = Path(rr.__file__).resolve().parent
    rel, sw = [py, str(tools / "release_run.py")], [py, str(tools / "sweeps_run.py")]
    where = ["--repo", str(Path(args.repo).resolve()), "--home", str(rr.runs_home(args))]
    # Resolved: the tick runs its steps after cd-ing into the checkout.
    cfg = (["--configs", str(Path(args.configs).resolve())]
           if getattr(args, "configs", None) else [])
    run_dir = rr.run_path(args, version)
    spath = rr.sweeps_path(args, version) or run_dir
    at = ["--run", str(run_dir)] if getattr(args, "run", None) else []
    run = rr.Run(run_dir)
    if (run_dir / rr.MANIFEST).is_file():
        run.load()
    sr = rr._sweeps_run()
    srun = sr.SweepRun(spath)
    if (spath / rr.SWEEPS_MANIFEST).is_file():
        srun.load()
    return {
        "go": Step([*rel, "go", version, "--merge-on-green", *where, *cfg]),
        "go-sweeps": Step([*rel, "go", version, *where, *cfg]),
        "collect": Step(rr._driver(run, "collect"), str(run_dir)),
        "sweeps-collect": Step(sr._driver(srun, "collect"), str(spath)),
        "resume": Step([*rel, "launch", version, "--resume", *where, *at, *cfg]),
        "sweeps-resume": Step([*sw, "launch", version, "--resume", *where, "--run",
                               str(spath), *cfg]),
        "publish": Step([*rel, "publish", version, *where, *at]),
    }


def push_publish(args: argparse.Namespace, version: str) -> None:
    """Push the publish branch and open its pull request, with the body publish wrote
    (in the run worktree's driver directory)."""
    home = rr.runs_home(args)
    wt, branch = home / f"publish-bngsim-{version}", f"publish-bngsim-{version}"
    body = rr.run_path(args, version) / rr.STATE / "PUBLISH-PR.md"
    if not body.is_file():
        raise rr.DriverError(f"{body} is missing: publish wrote no pull request body")
    rr.git(wt, "push", "--quiet", "-u", args.remote, f"HEAD:refs/heads/{branch}")
    rr.SHELL.run(["gh", "pr", "create", "--repo", rr.PR_REPO, "--base", "main", "--head",
                  branch, "--title", f"Publish the bngsim {version} results", "--body-file",
                  str(body)], env=rr.clean_env())


def next_action(args: argparse.Namespace, version: str, *,
                heavy: bool = True) -> tuple[Action, Evidence]:
    e = observe(args, version, heavy=heavy)
    run_dir = rr.run_path(args, version)
    spath = rr.sweeps_path(args, version)
    return decide(e, report_md=run_dir / rr.STATE / "REPORT.md",
                  sweeps_report=(spath / "sweeps-run" / "REPORT.md") if spath else None,
                  cmds=commands(args, version)), e


def cmd_next(args: argparse.Namespace) -> int:
    version = rr._version(args.version)
    action, _ = next_action(args, version, heavy=rr.in_allocation())
    rr.say(action.line())
    return EXIT[action.kind]


def _done_mail(args: argparse.Namespace, version: str, action: Action) -> str:
    """What the mail at DONE says: what was published, and what a person may want to
    look at (the sweeps' findings, units that fit no allocation, what publish left out)."""
    parts = [action.text]
    rep = rr.read_json(rr.run_path(args, version) / rr.STATE / "report.json") or {}
    if rep.get("cannot_fit"):
        parts.append("Units that fit no allocation (not run):\n" + "\n".join(
            f"- {c.get('role')} (round {c.get('round')}): {c.get('why')}"
            for c in rep["cannot_fit"]))
    steps = sorted((state_dir(args, version) / "steps").glob("*release_run-publish*.txt"))
    if steps:
        left = [ln for ln in steps[-1].read_text(encoding="utf-8").splitlines()
                if "not published" in ln.lower() or "left out" in ln.lower()]
        if left:
            parts.append("What publish left out:\n" + "\n".join(left))
    spath = rr.sweeps_path(args, version)
    rep_md = spath / "sweeps-run" / "REPORT.md" if spath else None
    if rep_md and rep_md.is_file():
        parts.append("The sweeps' report:\n\n" + rep_md.read_text(encoding="utf-8")[:20000])
    return "\n\n".join(parts) + "\n"


def tick(args: argparse.Namespace, version: str) -> int:
    action, _ = next_action(args, version)
    rr.say(action.line())
    log(args, version, kind=action.kind, text=action.text)
    sd = state_dir(args, version)
    if action.kind == PERSON:
        mail_once(args, version, action.text, "a person is needed", action.text + "\n")
        return EXIT[PERSON]
    if action.kind == DONE:
        if not (sd / "DONE").exists():
            if not mail(args, version, "done", _done_mail(args, version, action)):
                log(args, version, kind="mail-failed", key="done")
                return EXIT[WAIT]  # the mail is tried again next tick
            (sd / "DONE").write_text(rr.now() + "\n", encoding="utf-8")
        return EXIT[DONE]
    if action.kind == WAIT:
        return EXIT[WAIT]
    for step in action.steps:
        if step.argv[0] == "push-publish":
            push_publish(args, version)
            log(args, version, step="push-publish", rc=0)
            continue
        argv = step.argv
        rr.say(f"$ {shlex.join(argv)}")
        # Without the tick's Slurm variables, the driver runs each heavy part of the step
        # on a compute node of its own size, as it does from a login node.
        p = subprocess.run(argv, cwd=step.cwd, env=rr.clean_env(), text=True,
                           capture_output=True, check=False)
        out = p.stdout + p.stderr
        (sd / "steps").mkdir(exist_ok=True)
        name = f"{Path(argv[1]).stem}-{argv[2]}" if len(argv) > 2 else argv[0]
        (sd / "steps" / f"{rr.now().replace(':', '')}-{name}.txt").write_text(
            f"$ {shlex.join(argv)}\n{out}", encoding="utf-8")
        log(args, version, step=shlex.join(argv), rc=p.returncode, tail=out[-2000:])
        rr.say(out[-4000:])
        if p.returncode != 0:
            # go's CI that has not finished is a wait, not a failure; anything else
            # is a person's to look at, mailed once for this step and exit code.
            if "go" in argv[2:3] and "Run go again to keep waiting" in out:
                return EXIT[WAIT]
            what = (f"`{shlex.join(argv[1:4])} ...` exited {p.returncode}: "
                    + " ".join(out.strip().splitlines()[-3:])[:600])
            mail_once(args, version, f"step {name} exit {p.returncode}", "a step failed",
                      what + f"\n\nFull output: {sd / 'steps'}\n")
            return EXIT[PERSON]
    return EXIT[RUN]


def cmd_tick(args: argparse.Namespace) -> int:
    """Take the next step if it is automatic; mail once for each new PERSON line. Any
    error is logged and mailed (once for its kind) and makes the tick a PERSON tick, so
    the chain goes on, more slowly, and says why."""
    version = rr._version(args.version)
    try:
        return tick(args, version)
    except Exception as exc:  # noqa: BLE001 - the tick must report, not die silently
        what = f"{type(exc).__name__}: {exc}"
        rr.say(f"PERSON: the tick failed: {what}")
        try:
            log(args, version, kind="error", text=what)
            mail_once(args, version, f"error {type(exc).__name__}: {str(exc)[:120]}",
                      "the tick failed", what + "\n")
        except Exception:  # noqa: BLE001
            pass
        return EXIT[PERSON]


# --------------------------------------------------------------------------- #
# The tick job: a Slurm job that queues the next tick, then ticks
# --------------------------------------------------------------------------- #
def job_name(version: str) -> str:
    return f"autopilot-bngsim-{version}"


def tick_script(args: argparse.Namespace, version: str, cfg: dict[str, Any]) -> str:
    """The tick job. Only one tick runs at a time (a lock in the state directory): a
    second chain's tick exits at once and so ends that chain. It queues its successor
    first (to start after it ends, whatever becomes of it), so a tick killed by its time
    limit or a node failure does not end the chain; then it ticks; on DONE, or with a
    STOP file, it cancels the successor. A successor it cannot queue, or a tick that
    exits with no code of the autopilot's, is mailed."""
    sd = state_dir(args, version)
    q = shlex.quote
    py = sys.executable
    me = Path(__file__).resolve().parent / "release_run.py"
    sb = ["#!/bin/bash", f"#SBATCH --job-name={job_name(version)}",
          f"#SBATCH --output={sd}/tick-%j.log", f"#SBATCH --time={TICK_TIME}",
          "#SBATCH --nodes=1", "#SBATCH --ntasks=1", f"#SBATCH --cpus-per-task={TICK_CPUS}",
          "#SBATCH --no-requeue"]
    for key in ("account", "partition", "qos"):
        if cfg.get(key):
            sb.append(f"#SBATCH --{key}={cfg[key]}")
    setup = [str(s) for s in cfg.get("setup") or []]
    argv = [py, str(me), "tick", version, "--repo", str(Path(args.repo).resolve()),
            "--home", str(rr.runs_home(args)),
            *(["--configs", str(Path(args.configs).resolve())]
              if getattr(args, "configs", None) else []),
            *(["--run", str(Path(args.run).resolve())] if getattr(args, "run", None) else []),
            *(["--mail-user", args.mail_user] if getattr(args, "mail_user", None) else []),
            *(["--no-mail"] if getattr(args, "no_mail", False) else [])]
    to = "" if getattr(args, "no_mail", False) else mail_to(args)
    say_mail = (f'echo "$1" | mail -s "bngsim {version} release: tick job" {q(to)}'
                if to else 'echo "$1" >&2')
    stop = q(str(sd / "STOP"))
    return "\n".join([
        *sb, "set -u", *setup,
        f"notify() {{ {say_mail}; }}",
        f"cd {q(str(Path(args.repo).resolve()))}",
        f"exec 9>{q(str(sd / 'tick.lock'))}",
        'flock -n 9 || { echo "another tick holds the lock: this chain ends"; exit 0; }',
        f"[ -e {stop} ] && exit 0",
        "next=",
        "for try in 1 2 3; do",
        "  next=$(sbatch --parsable --dependency=afterany:$SLURM_JOB_ID "
        f"--begin=now+{TICK_MINUTES}minutes {q(str(sd / 'tick.sbatch'))}) && break",
        "  sleep 60",
        "done",
        '[ -z "$next" ] && notify "could not queue the next tick after job $SLURM_JOB_ID: '
        f'the autopilot stops; start it again with tools/release_run.py autopilot {version}"',
        shlex.join(argv),
        "rc=$?",
        f'if [ $rc -eq {EXIT[DONE]} ] || [ -e {stop} ]; then',
        '  [ -n "$next" ] && scancel "$next"',
        f"elif [ $rc -eq {EXIT[PERSON]} ]; then",
        '  [ -n "$next" ] && scontrol update JobId="$next" '
        f"StartTime=now+{PERSON_TICK_MINUTES}minutes",
        f"elif [ $rc -ne {EXIT[RUN]} ] && [ $rc -ne {EXIT[WAIT]} ]; then",
        '  notify "tick job $SLURM_JOB_ID exited $rc (see its log); the next tick is queued"',
        "fi",
        "exit 0", ""])


def queued_ticks(version: str, *, pending_only: bool = False) -> list[str] | None:
    """The tick jobs in the queue (pending ones only, with ``pending_only``), or None
    when squeue cannot be read."""
    done = rr.SHELL.run(["squeue", "-h", "-u", os.environ.get("USER", ""), "-n",
                         job_name(version), *(["-t", "PENDING"] if pending_only else []),
                         "-o", "%i"], env=rr.clean_env(), check=False)
    return done.out.split() if done.returncode == 0 else None


def cmd_autopilot(args: argparse.Namespace) -> int:
    """Start (or stop, with --stop) the tick jobs of a release."""
    version = rr._version(args.version)
    sd = state_dir(args, version)
    if args.stop:
        (sd / "STOP").write_text(rr.now() + "\n", encoding="utf-8")
        pending = queued_ticks(version, pending_only=True)
        if pending is None:
            raise rr.DriverError("squeue could not be read: the STOP file is written, so "
                                 "the next tick ends the chain")
        for j in pending:
            rr.SHELL.run(["scancel", j], env=rr.clean_env(), check=False)
        rr.say(f"autopilot of bngsim {version} stopped: {len(pending)} queued tick(s) "
               "cancelled; a tick that is running finishes its step and queues no other. "
               f"Remove {sd / 'STOP'} and run autopilot again to start it")
        return 0
    queued = queued_ticks(version)
    if queued is None:
        raise rr.DriverError("squeue could not be read, so whether a tick is queued is not "
                             "known: try again")
    if queued:
        rr.say(f"autopilot of bngsim {version} is already running: tick job(s) "
               f"{', '.join(queued)}; log {sd / 'log.jsonl'}")
        return 0
    (sd / "STOP").unlink(missing_ok=True)
    cfg = rr.load_yaml(rr.configs_in(Path(args.configs or args.repo).resolve())[
        rr.CORRECTNESS_CONFIG])
    script = sd / "tick.sbatch"
    script.write_text(tick_script(args, version, cfg), encoding="utf-8")
    script.chmod(0o755)
    done = rr.SHELL.run(["sbatch", "--parsable", str(script)], env=rr.clean_env(slurm=True))
    rr.say(f"autopilot of bngsim {version}: tick job {done.out.strip()} submitted; it ticks "
           f"every {TICK_MINUTES} min (every {PERSON_TICK_MINUTES} min while a person is "
           f"needed) until the results are merged. Log: {sd / 'log.jsonl'}; what it would do "
           f"now: `tools/release_run.py next {version}`; stop: `tools/release_run.py "
           f"autopilot {version} --stop`")
    return 0


def add_parsers(sub, common) -> None:
    """``next``, ``tick`` and ``autopilot``, for release_run.py's command line."""
    for name, fn, helptext in (
            ("next", cmd_next, "say the one thing the release needs now (exit 0 RUN, 10 "
                               "WAIT, 20 PERSON, 30 DONE)"),
            ("tick", cmd_tick, "take the next step if it is automatic (the autopilot's job)"),
            ("autopilot", cmd_autopilot, "tick in Slurm jobs until the results are merged")):
        p = sub.add_parser(name, help=helptext)
        common(p, configs=True)
        p.add_argument("version")
        p.add_argument("--run", help="the run worktree (default: <home>/run-bngsim-VERSION)")
        if name != "next":
            p.add_argument("--mail-user", help="who is mailed (default: git config user.email)")
            p.add_argument("--no-mail", action="store_true")
        if name == "autopilot":
            p.add_argument("--stop", action="store_true",
                           help="cancel the queued tick jobs and stop ticking")
        p.set_defaults(fn=fn)
