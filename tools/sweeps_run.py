#!/usr/bin/env python3
"""Run every release sweep for a bngsim release, on demand: launch, status, estimate.

One-off studies (``Sweep.once``, e.g. the SciPy sweeps) are left out of a release's
list; ``bench sweep`` still runs them on demand.

    sweeps_run.py launch VERSION     queue every sweep's correctness, then (chained) its
                                     timing, then (chained) a report
    sweeps_run.py status VERSION     where the sweeps' Slurm jobs and jobs stand
    sweeps_run.py estimate           what the full sweeps would cost, from the jobs'
                                     planning estimates (and measured results, if any)

The sweeps (docs/sweeps.md) run the way ``tools/release_run.py launch`` runs the suites:

    launch    -> correctness arrays (slurm.correctness.yaml; units too long for it in
                 a second array on slurm.correctness-long.yaml)
              -> chain job, after the correctness arrays (afterany)
    chain     -> timing arrays (slurm.yaml; slurm.timing-long.yaml for units too long,
                 and for a share of the rest when its QOS adds nodes of the same CPU
                 model), each packing only the timing jobs whose correctness result
                 lets them run (for a pairwise sweep: a current PASS)
              -> collect job, after the timing arrays (afterany)
    collect   -> bench sweep gather (reports/sweeps/), bench sweep cost, and the sweeps'
                 report (sweeps-run/REPORT.md)

in a **run worktree**: a detached checkout of one commit with its own environment, so a
merge during the run changes nothing a later task runs. By default the sweeps join the
release run's worktree, ``<home>/run-bngsim-VERSION`` (``release_run.py launch`` made it:
same commit, environment, configs and timing node type), keeping their own manifest,
``SWEEPS.json``, and state directory, ``sweeps-run/``, beside the release run's; with no
release run there, launch makes ``<home>/sweeps-bngsim-VERSION`` the same way. The
sweeps' results go to the worktree's ``results/sweeps/``.

``launch --dry-run`` writes every submission and script and submits nothing;
``--test-only`` asks sbatch about each. ``--sweeps`` names a subset; ``--sample N``
runs N models of each (a pilot). ``chain`` and ``collect`` are the run's own jobs.

The sweeps' arrays hold at most a share of each QOS's per-user node limit at once
(``--nodes``; by default the limit less what the user's other jobs hold, one node kept
free, and the release run's share while it runs, planned again when the chain job
submits the timing arrays), as max_concurrent in the sweeps' own copies of the configs,
in ``sweeps-run/``. ``tools/release_run.py go`` launches the sweeps right after the
suites, which take half of what is free; its ``status`` and ``publish`` cover the sweeps.

The driver needs Python 3.11 and PyYAML, as release_run.py does, and reads its
helpers from it (the same shell, Slurm and git plumbing).
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]


def _release_run():
    """tools/release_run.py, as a module (its helpers: shell, Slurm, git, configs)."""
    if "release_run" in sys.modules:
        return sys.modules["release_run"]
    spec = importlib.util.spec_from_file_location("release_run",
                                                  Path(__file__).with_name("release_run.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["release_run"] = mod  # its dataclasses look the module up while it loads
    spec.loader.exec_module(mod)
    return mod


rr = _release_run()
DriverError = rr.DriverError
say, now = rr.say, rr.now
ERROR = 1

SCHEMA = 1
MANIFEST = "SWEEPS.json"
STATE = "sweeps-run"
RESULTS = Path("results") / "sweeps"
REPORTS = Path("reports") / "sweeps"
CHAIN_TIME = "1:00:00"
COLLECT_TIME = "4:00:00"
INSTALL_MINUTES = 120
# The node-plan protocol this driver's chain job keeps (release_run.NODE_PLAN): it plans
# the sweeps' share again before their timing arrays. release_run.py go launches the
# sweeps only into a run worktree whose own copy of this file has it.
NODE_PLAN = 1
# The chain and collect jobs take --round (the round they were submitted for, so one a
# later --resume replaced does nothing). They run the run worktree's own copy of this
# file, so a launch passes --round only to a copy that declares this.
ROUND_PIN = 1


def sweep_names(root: Path, bench: list[str]) -> list[str]:
    """Every release sweep ``bench.sweeps`` defines, read from the source as
    ``bench sweep list --release`` prints them (the driver does not import the
    harness): the structure sweeps first, so each model's structure is there for
    every other sweep's rows. One-off studies are left out."""
    done = rr.SHELL.run([*bench, "sweep", "list", "--names", "--release"], cwd=root,
                        env=rr.clean_env(), check=False)
    names = [ln.strip() for ln in done.out.splitlines() if ln.strip() and " " not in ln.strip()]
    if done.returncode != 0 or not names:
        # A run worktree frozen before --release existed: its list has no one-off
        # studies anyway, so the plain list is the same set.
        done = rr.SHELL.run([*bench, "sweep", "list", "--names"], cwd=root,
                            env=rr.clean_env(), check=False)
        names = [ln.strip() for ln in done.out.splitlines()
                 if ln.strip() and " " not in ln.strip()]
    if not names:
        raise DriverError(f"`bench sweep list --names` gave no sweeps in {root}: "
                          f"{(done.out + done.err)[-400:]}")
    return sorted(names, key=lambda n: (not n.startswith("structure-"),))


def bench_cmd(manifest: dict[str, Any] | None) -> list[str]:
    return shlex.split((manifest or {}).get("bench") or rr.DEFAULT_BENCH)


@dataclass
class SweepRun:
    """The sweeps of one release: their run worktree, manifest and harness calls."""
    path: Path
    manifest: dict[str, Any] = field(default_factory=dict)
    dry: bool = False
    test_only: bool = False
    # Earlier rounds' jobs a --resume --allow-running submitted beside: this round's
    # chain job waits for them too.
    still_active: list[str] = field(default_factory=list)

    @property
    def state(self) -> Path:
        return self.path / STATE

    @property
    def round(self) -> int:
        return int(self.manifest.get("round") or 1)

    @property
    def sweeps(self) -> list[str]:
        return list(self.manifest.get("sweeps") or [])

    @property
    def python(self) -> list[str]:
        return shlex.split(self.manifest.get("python") or rr.DEFAULT_PYTHON)

    def config(self, name: str) -> Path | None:
        """The sweeps' copy of a local config: theirs in sweeps-run/, which holds their
        node limits, else the run worktree's."""
        for p in (self.state / name, self.path / name):
            if p.is_file():
                return p
        return None

    def load(self) -> "SweepRun":
        path = self.path / MANIFEST
        if not path.is_file():
            raise DriverError(f"no {MANIFEST} in {self.path}: launch the sweeps first")
        self.manifest = json.loads(path.read_text(encoding="utf-8"))
        return self

    def save(self) -> None:
        path = self.path / MANIFEST
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(self.manifest, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, path)

    def event(self, what: str) -> None:
        self.manifest.setdefault("events", []).append({"at": now(), "what": what})
        say(what)

    def sweep(self, argv: list[str], *, check: bool = True, log: str | None = None) -> Any:
        """``bench sweep <argv>`` in the run worktree, its environment and results."""
        sub, rest = argv[0], argv[1:]
        extra = ["--results", str(self.path / RESULTS)] if sub not in ("list",) else []
        if self.manifest.get("sample") and sub in ("submit", "plan", "gather", "cost", "fetch"):
            extra += ["--sample", str(self.manifest["sample"])]
        return rr.SHELL.run([*bench_cmd(self.manifest), "sweep", sub, *extra, *rest],
                            cwd=self.path, env=rr.clean_env(), check=check,
                            log=self.state / "logs" / log if log else None)


def home(args: argparse.Namespace) -> Path:
    return rr.runs_home(args)


def run_path(args: argparse.Namespace, version: str) -> Path:
    """The run worktree: ``--run``; else the one that holds the sweeps' manifest (the
    release run's, else the sweeps' own); else, for a new launch, the release run's,
    when there is one to join, or the sweeps' own."""
    if getattr(args, "run", None):
        return Path(args.run).resolve()
    release = home(args) / f"run-bngsim-{version}"
    own = home(args) / f"sweeps-bngsim-{version}"
    for p in (release, own):
        if (p / MANIFEST).is_file():
            return p
    return release if (release / rr.MANIFEST).is_file() else own


# --------------------------------------------------------------------------- #
# Submitting
# --------------------------------------------------------------------------- #
def history_dirs(run: SweepRun) -> list[Path]:
    """Where earlier sweeps' wall times are read: every run's results/sweeps in the
    runs homes launch recorded (the runs home, and the default one when that is
    another; the chain job's own copy of this file could not tell the default), this
    run's, and ``--history``."""
    homes = [Path(h) for h in run.manifest.get("homes") or []] or rr.homes_read(run.path.parent)
    dirs = [d for h in homes for pattern in (
        "run-bngsim-*/results/sweeps", "sweeps-bngsim-*/results/sweeps")
        for d in sorted(h.glob(pattern))] + [run.path / RESULTS]
    dirs += [Path(d) for d in run.manifest.get("history") or []]
    out: list[Path] = []
    for d in dirs:
        if d.resolve() not in out:
            out.append(d.resolve())
    return out


def estimates_file(run: SweepRun, role: str, kind: str) -> Path | None:
    """This round's planning estimates for ``kind`` from earlier wall times (each job at
    release_run.py's HISTORY_FACTOR times its newest one; bench plans the larger of
    that and its own estimate), or None when nothing was measured."""
    est = {j: e for j, e in rr.planning_estimates(rr.measured_seconds(history_dirs(run))).items()
           if j.endswith("/" + kind)}
    if not est:
        return None
    path = run.state / f"estimates-{role}-r{run.round}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(est, indent=1) + "\n", encoding="utf-8")
    return path


def _submit(run: SweepRun, *, kind: str, role: str, config: Path, names: list[str] | None = None,
            ids_file: Path | None = None, estimates: Path | None = None,
            extra: list[str] | None = None) -> dict[str, Any]:
    """One array on ``config``: the jobs of the sweeps ``names``, or the jobs listed in
    ``ids_file``, that have no current result (``--skip-long``: units too long for one
    allocation are left out, and listed in the plan); ``extra``, more options."""
    out = run.path / "slurm" / role
    argv = ["submit", "--kind", kind, "--skip-long", "--config", str(config), "--out", str(out),
            *rr.spread_argv(run, config), *(extra or []), *(names or []),
            *(["--jobs-from", str(ids_file)] if ids_file is not None else [])]
    if estimates is not None:
        argv += ["--estimates", str(estimates)]
    if run.dry:
        argv.insert(1, "--dry-run")
    done = run.sweep(argv, log=f"submit-{role}-r{run.round}.txt")
    got = rr.parse_submit(done.out)
    entry: dict[str, Any] = {"role": role, "round": run.round, "kind": kind,
                             "config": config.name, "submitted": now(),
                             "job_id": None if run.dry else got["job_id"],
                             "waiting": got["waiting"]}
    if got["directory"] is None:
        entry["nothing"] = True
        if got["too_long"]:
            entry["too_long"] = got["too_long"]  # every unit left was too long for it
        return entry
    sub_dir = Path(got["directory"])
    entry["dir"] = str(sub_dir.relative_to(run.path)) if sub_dir.is_relative_to(run.path) \
        else str(sub_dir)
    entry.update(rr.summarize_plan(sub_dir))
    if run.dry and run.test_only:
        entry["test_only"] = rr.test_only(sub_dir / "submit.sbatch")
    return entry


_TOO_LONG = re.compile(r"problems are estimated to take longer than one allocation "
                       r"\([^)]*\):\n((?:  \S.*\n?)+)")


def too_long_units(run: SweepRun, *, kind: str, role: str, config: Path,
                   names: list[str] | None = None, ids_file: Path | None = None,
                   estimates: Path | None = None) -> list[list[str]]:
    """The units too long for one allocation of ``config``, by name ([] when they cannot
    be read): ``bench sweep submit`` without --skip-long refuses them and names each, and
    a dry run writes nothing."""
    done = run.sweep(["submit", "--kind", kind, "--dry-run", "--config", str(config),
                      "--out", str(run.path / "slurm" / "plan" / f"{role}-too-long"),
                      *(names or []),
                      *(["--jobs-from", str(ids_file)] if ids_file is not None else []),
                      *(["--estimates", str(estimates)] if estimates else [])],
                     check=False, log=f"too-long-{role}-{config.stem}-r{run.round}.txt")
    m = _TOO_LONG.search(done.err + done.out)
    # A unit is named by its task ids (``a + b``), or, by a harness before that, by its
    # first job, or for a timing unit by the correctness job it waits on.
    return [ln.strip().split(" + ") for ln in m.group(1).splitlines() if ln.strip()] if m else []


def _ids_file(run: SweepRun, name: str, ids: list[str]) -> Path:
    path = run.state / f"{name}-r{run.round}.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(ids) + "\n", encoding="utf-8")
    return path


# The sweeps' timing runs on the long QOS's nodes too, beside the normal QOS's: the dry
# plan that splits the work between the two arrays packs it into tasks of at most this
# many seconds (a unit longer than that has one of its own), so whole tasks can be moved
# in even steps.
SPLIT_GRAIN_SECONDS = 3600


# What two timing configs must share for their arrays to time a run's models alike: one
# CPU model (partition, constraint, node type, as the run's timing pool sets them), the
# same node use (whole nodes, timing jobs at once, CPUs a task) and the same set-up and
# harness command. A key one config sets and the other leaves out counts as different,
# so the split is off (the safe way).
SAME_TIMING = ("partition", "constraint", "node_type", "exclusive", "timing_workers",
               "cpus_per_task", "setup", "extra_sbatch", "bench")


def long_split_nodes(config: Path | None, long_config: Path | None) -> tuple[int, int] | None:
    """The nodes at once of the timing arrays on ``config`` and on ``long_config``, when
    both may run side by side and add up: the long config names another QOS than the
    normal one, both have a share of nodes (their max_concurrent), and both time alike
    (``SAME_TIMING``). None otherwise: then the long config takes only the units too
    long for the normal one."""
    if config is None or long_config is None:
        return None
    a, b = rr.load_yaml(config), rr.load_yaml(long_config)
    if not a.get("node_type") or any(a.get(k) != b.get(k) for k in SAME_TIMING):
        return None
    if not b.get("qos") or a.get("qos") == b.get("qos"):
        return None
    n, m = rr.share_of(config), rr.share_of(long_config)
    return (n, m) if n and m else None


# The longest task of the long config's share of a split (but a unit longer than that,
# alone): short enough to pack around the units too long for the normal config, which
# the share often holds, and to come in waves a throttle raised later shortens.
LONG_TASK_SECONDS = 3 * 3600


def wave_argv(run: SweepRun, plan: dict[str, Any]) -> list[str]:
    """``--task-seconds`` for the long config's share of a split: no task longer than
    LONG_TASK_SECONDS, nor than one allocation of the normal config (``plan``'s
    capacity), so the long array comes in waves, packs around its long units, and a
    throttle raised later (the hand-over) shortens it, instead of a few long tasks
    planned for the nodes held at the split."""
    cap = min(float(plan.get("capacity_seconds") or LONG_TASK_SECONDS), LONG_TASK_SECONDS)
    return (["--task-seconds", str(int(cap))]
            if rr._bench_takes(run.path, "--task-seconds") else [])


def split_tasks(tasks: list[dict[str, Any]], nodes: tuple[int, int], *,
                fixed: set[str] = frozenset(), preload: list[float] | float = ()) -> list[str]:
    """The job ids of plan.json ``tasks`` that go to the long config's array, so the two
    arrays end about together. Both arrays' nodes are scheduled as one pool, each task
    on the node free first: the long array's start with ``preload`` (the units too long
    for the normal config, each a task of its own) and the tasks that hold a job of
    ``fixed`` (bound for the long config already); then the other tasks, longest first,
    each to the array whose node is free first (a tie stays on the normal one)."""
    import heapq

    n, m = nodes
    ends = [[0.0] * max(1, n), [0.0] * max(1, m)]

    def put(a: int, e: float) -> None:
        heapq.heappush(ends[a], heapq.heappop(ends[a]) + e)

    def ids(t: dict[str, Any]) -> list[str]:
        return [j.split("#", 1)[0] for j in t["jobs"]]

    out: list[str] = []
    for e in sorted([preload] if isinstance(preload, (int, float)) else preload,
                    reverse=True):
        if e:
            put(1, float(e))
    rest = []
    for t in sorted(tasks, key=lambda t: (-float(t["est_seconds"]), t.get("index", 0))):
        if fixed and set(ids(t)) & set(fixed):
            put(1, float(t["est_seconds"]))
            out += ids(t)
        else:
            rest.append(t)
    for t in rest:
        e = float(t["est_seconds"])
        if ends[1][0] < ends[0][0]:
            put(1, e)
            out += ids(t)
        else:
            put(0, e)
    return out


def long_share(plan: dict[str, Any], split: tuple[int, int], forced: list[str] | set[str]
               ) -> list[str]:
    """The job ids of a dry plan that run on the long config when the timing is split:
    its units too long for the normal config, the tasks holding a job an earlier round
    left without a result (``forced``), and as many more whole tasks as end the two
    arrays about together (``split_tasks``)."""
    long_units = plan.get("long") or []
    preload = [float(x) for x in plan.get("long_seconds") or []]
    ids = {t.split("#", 1)[0] for u in long_units for t in u}
    return sorted(ids | set(split_tasks(plan.get("tasks") or [], split, fixed=set(forced),
                                        preload=preload)))


def submit_phase(run: SweepRun, *, kind: str, role: str, config: Path,
                 long_config: Path | None) -> list[dict[str, Any]]:
    """One kind of job for every sweep: an array on ``config``, and the units too long
    for it in a second array on ``long_config``; what fits neither is recorded in
    ``cannot_fit``, by name. When nothing fits ``config``, whatever is too long for it
    is all that is left, and goes to ``long_config``. On a resumed round, a job an
    earlier round ran that still has no current result (cut at the deadline, or its task
    ended without it) goes to ``long_config`` too, whatever its estimate, as
    ``release_run.py`` does. The timing jobs also go to ``long_config`` when its QOS adds
    nodes on the same CPU model (``long_split_nodes``): split between the two arrays by
    their nodes at once, so both end about together (``split_tasks``). Each submission is
    saved in the manifest as it is made."""
    plan_out = run.path / "slurm" / "plan" / role
    est = estimates_file(run, role, kind)
    split = long_split_nodes(config, long_config) if kind == "timing" else None
    grain = ["--task-seconds", str(SPLIT_GRAIN_SECONDS)] if split else []
    done = run.sweep(["submit", "--kind", kind, "--dry-run", "--skip-long", "--config",
                      str(config), "--out", str(plan_out), *grain, *run.sweeps,
                      *(["--estimates", str(est)] if est else [])],
                     log=f"plan-{role}-r{run.round}.txt")
    got = rr.parse_submit(done.out)
    entries: list[dict[str, Any]] = []

    def add(e: dict[str, Any]) -> dict[str, Any]:
        entries.append(e)
        run.manifest.setdefault("submissions", []).append(e)
        run.save()
        what = "nothing to run" if e.get("nothing") else (
            f"{e['jobs']} jobs in {e['tasks']} tasks, est {e['est_node_hours']} node-h "
            f"({e['partition']}, qos {e['qos']}), job {e['job_id'] or 'not submitted'}")
        run.event(f"{e['role']} (round {run.round}): {what}")
        return e

    def cannot_fit(units: list, cfg: Path) -> None:
        run.manifest.setdefault("cannot_fit", []).append(
            {"role": role, "round": run.round, "units": units,
             "why": f"longer than one allocation of {cfg.name}"})
        run.save()

    def too_long(n: int, cfg: Path, **sel: Any) -> None:
        """``n`` units too long for ``cfg``, which packed none of them (bench sweep
        submit then only counts them): named by a dry run without --skip-long."""
        units = too_long_units(run, kind=kind, role=role, config=cfg, estimates=est, **sel)
        cannot_fit(units or [[f"{n} unit{'s' if n != 1 else ''} (bench sweep submit names "
                              "them without --skip-long)"]], cfg)

    def long_left(e: dict[str, Any], **sel: Any) -> None:
        if e.get("long"):
            cannot_fit(e["long"], long_config)
        elif e.get("nothing") and e.get("too_long"):
            too_long(e["too_long"], long_config, **sel)

    if got["directory"] is None:
        if got["too_long"] and long_config is not None:
            # Nothing fits the normal config: whatever is too long for it is all that is left.
            e = add(_submit(run, kind=kind, role=f"{role}-long", config=long_config,
                            names=run.sweeps, estimates=est))
            long_left(e, names=run.sweeps)
        else:
            if got["too_long"]:
                too_long(got["too_long"], config, names=run.sweeps)
            add({"role": role, "round": run.round, "kind": kind, "config": config.name,
                 "nothing": True, "waiting": got["waiting"], "submitted": now()})
        return entries
    plan = json.loads((Path(got["directory"]) / "plan.json").read_text(encoding="utf-8"))
    long_units = plan.get("long") or []
    long_ids = sorted({t.split("#", 1)[0] for u in long_units for t in u})
    planned = sorted({t.split("#", 1)[0] for task in plan["tasks"] for t in task["jobs"]})
    again = rr.ran_before(run, role) if run.round > 1 and long_config is not None else {}
    forced = [j for j in planned if j in again]
    if forced:
        long_ids = sorted(set(long_ids) | set(forced))
        run.manifest.setdefault("sent_long", []).extend(
            {"role": role, "round": run.round, "job": j, "why": again[j]} for j in forced)
        run.event(f"{role} (round {run.round}): {len(forced)} jobs an earlier round ran without "
                  f"a result go to {long_config.name}: " + "; ".join(
                      f"{j} ({again[j]})" for j in forced[:20])
                  + (f"; and {len(forced) - 20} more" if len(forced) > 20 else ""))
    moved: list[str] = []
    if split:
        share = long_share(plan, split, forced)
        moved = sorted(set(share) - set(long_ids))
        long_ids = sorted(set(long_ids) | set(share))
        long_secs = sum(float(x) for x in plan.get("long_seconds") or [])
        total = sum(float(t["est_seconds"]) for t in plan["tasks"]) + long_secs
        on_long = long_secs + sum(float(t["est_seconds"]) for t in plan["tasks"]
                                  if {j.split("#", 1)[0] for j in t["jobs"]} & set(long_ids))
        run.manifest.setdefault("long_qos_split", []).append(
            {"role": role, "round": run.round, "nodes": {"normal": split[0], "long": split[1]},
             "jobs_long": len(moved), "jobs": len(planned),
             "est_seconds_long": round(on_long, 1), "est_seconds": round(total, 1)})
        run.event(f"{role} (round {run.round}): {len(moved)} of {len(planned)} timing jobs go to "
                  f"{long_config.name}, on {split[1]} nodes of QOS "
                  f"{rr.load_yaml(long_config).get('qos')} beside {split[0]} of QOS "
                  f"{rr.load_yaml(config).get('qos')}, the same CPU model (est "
                  f"{on_long / 3600:.1f} of {total / 3600:.1f} node-h)")
    if forced or moved:
        normal = [j for j in planned if j not in set(long_ids)]
        if normal:
            add(_submit(run, kind=kind, role=role, config=config, estimates=est,
                        ids_file=_ids_file(run, role, normal)))
    else:
        add(_submit(run, kind=kind, role=role, config=config, names=run.sweeps, estimates=est))
    if long_ids and long_config is not None:
        ids_file = _ids_file(run, f"{role}-long", long_ids)
        e = add(_submit(run, kind=kind, role=f"{role}-long", config=long_config,
                        ids_file=ids_file, estimates=est,
                        extra=wave_argv(run, plan) if split else None))
        long_left(e, ids_file=ids_file)
    elif long_units:
        cannot_fit(long_units, config)
    return entries


def _ids(run: SweepRun, roles: tuple[str, ...]) -> list[str]:
    out = []
    for e in run.manifest.get("submissions") or []:
        if e["role"] in roles and e.get("round") == run.round:
            if e.get("job_id"):
                out.append(e["job_id"])
            elif run.dry and e.get("dir"):
                out.append("DRY")
    return out


def _sbatch(run: SweepRun, script: Path, depends: list[str], role: str) -> dict[str, Any]:
    dep = [f"--dependency=afterany:{':'.join(depends)}"] if depends else []
    entry: dict[str, Any] = {"role": role, "round": run.round,
                             "script": str(script.relative_to(run.path)),
                             "dependency": dep[0].split("=", 1)[1] if dep else None,
                             "submitted": now(), "job_id": None}
    if run.dry:
        if run.test_only:
            stand_in = os.environ.get("SLURM_JOB_ID")
            entry["test_only"] = rr.test_only(script, [f"--dependency=afterany:{stand_in}"]
                                              if depends and stand_in else [])
    else:
        done = rr.SHELL.run(["sbatch", "--parsable", *dep, str(script)], env=rr.clean_env())
        m = re.match(r"^(\d+)", done.out.strip())
        if not m:
            raise DriverError(f"could not read a job id from sbatch: {done.out!r}")
        entry["job_id"] = m.group(1)
    run.manifest.setdefault("submissions", []).append(entry)
    run.event(f"{role} (round {run.round}): job {entry['job_id'] or 'not submitted'}"
              + (f", after {entry['dependency']}" if dep else ""))
    return entry


def frozen_marker(worktree: Path, name: str) -> int:
    """A ``NAME = N`` marker of the run worktree's own copy of this file (0: none)."""
    try:
        text = (worktree / "tools" / "sweeps_run.py").read_text(encoding="utf-8")
    except OSError:
        return 0
    m = re.search(rf"^{name} = (\d+)", text, re.M)
    return int(m.group(1)) if m else 0


def _driver(run: SweepRun, *argv: str) -> list[str]:
    """How a chain or collect job runs the worktree's own copy of this file: with the
    round it is for, when that copy takes it (``ROUND_PIN``)."""
    pin = ["--round", str(run.round)] if frozen_marker(run.path, "ROUND_PIN") >= 1 else []
    return [*run.python, "tools/sweeps_run.py", *argv, "--run", str(run.path), *pin]


def job_script(path: Path, *, name: str, cfg: dict[str, Any], time_limit: str, log: Path,
               lines: list[str], mail: str | None, what: str,
               mail_user: str | None = None) -> Path:
    """A small sbatch script (the chain or collect job) on ``cfg``'s nodes, as
    release_run.py writes its own."""
    sb = [f"--job-name={name}", f"--time={time_limit}", "--nodes=1", "--ntasks=1",
          "--cpus-per-task=4", f"--output={log}"]
    for key in ("partition", "account", "qos", "constraint"):
        if cfg.get(key):
            sb.append(f"--{key}={cfg[key]}")
    if mail:
        sb.append(f"--mail-type={mail}")
        if mail_user:
            sb.append(f"--mail-user={mail_user}")
    body = ["#!/bin/bash", *(f"#SBATCH {x}" for x in sb), f"# {what}",
            f"# Written by tools/sweeps_run.py at {now()}.", "set -euo pipefail",
            *[str(x) for x in cfg.get("setup") or []], *lines, ""]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(body), encoding="utf-8")
    return path


def _job(run: SweepRun, step: str, time_limit: str, mail: str | None, what: str,
         depends: list[str]) -> dict[str, Any]:
    cfg = rr.load_yaml(run.config(rr.CORRECTNESS_CONFIG))
    script = job_script(
        run.state / f"{step}-r{run.round}.sbatch",
        name=f"bngsim-{run.manifest['version']}-sweeps-{step}", cfg=cfg,
        time_limit=time_limit, log=run.state / "logs" / f"{step}-%j.out",
        lines=[f"cd {shlex.quote(str(run.path))}", shlex.join(_driver(run, step))],
        mail=mail if run.manifest.get("mail") else None,
        mail_user=run.manifest.get("mail_user"), what=what)
    return _sbatch(run, script, depends, step)


# --------------------------------------------------------------------------- #
# launch
# --------------------------------------------------------------------------- #
_ARGV: list[str] = []


def reexec_on_node(cfg: dict[str, Any], minutes: int) -> int:
    """This command again, unchanged, on a compute node of ``cfg``'s partition."""
    argv = [sys.executable, str(Path(__file__).resolve()), *_ARGV, "--here"]
    say(f"on a login node: running this step on a compute node ({cfg.get('partition')})")
    return subprocess.run(rr.on_node(argv, Path.cwd(), cfg, minutes), env=rr.clean_env(),
                          check=False).returncode


def _new_worktree(args: argparse.Namespace, path: Path, version: str) -> str:
    """A run worktree of the sweeps' own, as release_run.py makes one: a detached
    checkout of the commit that pins ``version``, with the checkout's ``.cache`` and
    local Slurm configs."""
    repo = Path(args.repo).resolve()
    if not args.no_fetch:
        rr.git(repo, "fetch", "--quiet", args.remote)
    ref = args.commit or f"{args.remote}/main"
    commit = rr.git(repo, "rev-parse", "--verify", f"{ref}^{{commit}}")
    pin = rr.pinned_bngsim(rr.git_show(repo, commit, "pixi.toml") or "")
    if pin != version and not args.any_pin:
        raise DriverError(f"{commit[:12]} pins bngsim {pin}, not {version} (give --commit)")
    if rr.node_plan_of(rr.git_show(repo, commit, "tools/sweeps_run.py")) < NODE_PLAN:
        raise DriverError(_too_old(path, commit))
    if path.exists():
        raise DriverError(f"{path} exists but holds no {MANIFEST}; move it away")
    rr.git(repo, "worktree", "add", "--quiet", "--detach", str(path), commit)
    (path / ".cache").symlink_to((repo / ".cache").resolve())
    for name, src in rr.configs_in(Path(args.configs or repo).resolve()).items():
        shutil.copyfile(src, path / name)
    return commit


def release_manifest(run: SweepRun) -> dict[str, Any] | None:
    """The release run's manifest: in the sweeps' worktree, else in its own."""
    return (rr.read_json(run.path / rr.MANIFEST)
            or rr.read_json(run.path.parent / f"run-bngsim-{run.manifest['version']}"
                            / rr.MANIFEST))


def plan_nodes(run: SweepRun, args: argparse.Namespace, *, again: bool = False) -> None:
    """The sweeps' nodes at once, by QOS (``release_run.plan_nodes``): ``--nodes``, else
    what is free (the QOS's per-user limit less the user's other jobs, and less the
    release run's share while it runs). ``again`` (a resumed launch) plans the shares
    again the way they were first planned. The sweeps' copies of the configs, in
    sweeps-run/, carry them as max_concurrent; the run worktree's, which the release run
    reads, are left alone."""
    paths = [run.path / n for n in rr.CONFIGS if (run.path / n).is_file()]
    given = rr.parse_nodes(args.nodes, auto=again)
    total = rr.parse_nodes(getattr(args, "total", None))
    with rr.node_plan_lock(run.path.parent, run.manifest["version"]):
        release = release_manifest(run)
        plan = (rr.replan_nodes(run.manifest, release, paths, total=total or None,
                                given=given) if again else None)
        if plan is None:
            if again and not any(given.values()):
                return  # sweeps launched before node shares: as they were
            plan = rr.track_nodes(run.manifest, release, paths, given=given, total=total)
        written = rr.write_node_limits(run.path, run.state, rr.CONFIGS, plan,
                                       writer="tools/sweeps_run.py launch")
        run.manifest["nodes"] = plan
        run.event(f"nodes at once for the sweeps' arrays: {rr.nodes_line(plan)}"
                  + (f" (max_concurrent in {STATE}/)" if written else ""))
        run.save()


def _too_old(path: Path, commit: str) -> str:
    return (f"the sweeps' chain job would run {path}/tools/sweeps_run.py at {commit[:12]}, "
            "which predates their node plan (its timing arrays would not keep their share "
            "of the nodes): launch them in a run of a newer commit")


def cmd_launch(args: argparse.Namespace) -> int:
    version = rr._version(args.version)
    path = run_path(args, version)
    rr.parse_nodes(args.nodes, auto=args.resume), rr.parse_nodes(args.total)  # stop here if bad
    if not rr.in_allocation() and not args.here:
        repo = Path(args.repo).resolve()
        cfg_dir = path if (path / rr.CORRECTNESS_CONFIG).is_file() else Path(
            args.configs or repo)
        return reexec_on_node(rr.load_yaml(cfg_dir / rr.CORRECTNESS_CONFIG), INSTALL_MINUTES)
    run = SweepRun(path, dry=args.dry_run, test_only=args.test_only)
    if (path / MANIFEST).exists():
        run.load()
        if run.manifest.get("dry_run") and not run.dry:
            raise DriverError(
                f"{path / MANIFEST} holds a dry run of the sweeps: remove it and {run.state}/, "
                f"then launch {version}" if run.manifest.get("joined_release_run") else
                f"{path} holds a dry run of the sweeps in a worktree of their own: `git "
                f"worktree remove --force {path}`, then launch {version}")
        if not args.resume:
            raise DriverError(f"{path / MANIFEST} exists: `launch {version} --resume` submits "
                              "what is left of the sweeps")
        if run.dry and not run.manifest.get("dry_run"):
            raise DriverError(f"{path / MANIFEST} holds a real run of the sweeps: a dry --resume "
                              "would move its round under its jobs; `launch --dry-run --run DIR` "
                              "makes a dry run elsewhere")
        head = rr.git(path, "rev-parse", "HEAD")
        if head != run.manifest["commit"]:
            raise DriverError(f"{path} is at {head}, not the sweeps' {run.manifest['commit']}")
        if not run.dry:
            active = rr.active_ids(run.manifest)
            if active and not args.allow_running:
                raise DriverError(
                    f"jobs of the sweeps are still pending or running ({', '.join(active)}): "
                    "resume once they end (`status` shows them), or give --allow-running to "
                    "submit what has no result yet alongside them (it may then run twice)")
            busy = running_steps(run, active)
            if busy:
                raise DriverError(
                    f"a chain or collect job of the sweeps is running ({', '.join(busy)}): it "
                    "rewrites SWEEPS.json, so even --allow-running waits for it to end")
            run.still_active = active
        run.manifest["round"] = run.round + 1
        run.event(f"resume: round {run.round}")
        plan_nodes(run, args, again=True)
    else:
        if args.resume:
            raise DriverError(f"no sweeps to resume at {path}")
        joined = (path / rr.MANIFEST).is_file()
        if joined:
            release = json.loads((path / rr.MANIFEST).read_text(encoding="utf-8"))
            commit = release["commit"]
            if release.get("version") != version:
                raise DriverError(f"{path} is the run of bngsim {release.get('version')}")
            if rr.frozen_node_plan(path, "sweeps_run.py") < NODE_PLAN:
                raise DriverError(_too_old(path, commit))
            bench, python = release.get("bench"), release.get("python")
        else:
            commit = _new_worktree(args, path, version)
            bench, python = args.bench, args.python
        run.manifest = {
            "schema": SCHEMA, "version": version, "commit": commit, "worktree": str(path),
            "joined_release_run": joined, "results": str(path / RESULTS), "created": now(),
            "dry_run": run.dry, "round": 1, "sample": args.sample,
            "bench": bench or rr.DEFAULT_BENCH, "python": python or rr.DEFAULT_PYTHON,
            "mail": not args.no_mail, "mail_user": args.mail_user,
            "history": [str(Path(h).expanduser().resolve()) for h in args.history or []],
            "homes": [str(h) for h in rr.homes_read(home(args))],
            "submissions": [], "cannot_fit": [], "events": []}
        known = sweep_names(path, bench_cmd(run.manifest))
        chosen = [n.strip() for n in (args.sweeps or "").split(",") if n.strip()] or known
        bad = [n for n in chosen if n not in known]
        if bad:
            raise DriverError(f"no sweep {', '.join(bad)} (the sweeps: {', '.join(known)})")
        run.state.mkdir(parents=True, exist_ok=True)
        run.manifest["sweeps"] = chosen
        run.save()
        run.event(f"sweeps in {path} at {commit[:12]} (bngsim {version}"
                  + (", the release run's worktree)" if joined else ")"))
        plan_nodes(run, args)
        run.save()
        if not joined:
            _prepare_env(run, args)
    try:
        if not args.no_fetch_models:
            run.sweep(["fetch", *run.sweeps], log="fetch.txt")
        submit_phase(run, kind="correctness", role="sweeps-correctness",
                     config=run.config(rr.CORRECTNESS_CONFIG),
                     long_config=run.config(rr.CORRECTNESS_LONG_CONFIG))
        _job(run, "chain", CHAIN_TIME, "FAIL",
             "After the sweeps' correctness arrays: submit their timing arrays, then collect.",
             _ids(run, ("sweeps-correctness", "sweeps-correctness-long")) + [
                 j for j in run.still_active if j in _ids_any(run, ("sweeps-correctness",
                                                                    "sweeps-correctness-long"))])
        run.manifest.setdefault("plans", []).append(launch_plan(run))
    finally:
        run.save()
    say("")
    say(f"sweeps manifest: {path / MANIFEST}")
    say(f"status:  tools/sweeps_run.py status {version} --run {path}")
    return 0


def launch_plan(run: SweepRun) -> dict[str, Any]:
    """What this round of the sweeps will occupy and roughly how long it takes, printed
    and recorded (SWEEPS.json ``plans``): each correctness array, and the timing as if
    every correctness job passed (a dry ``bench sweep submit --assume-pass``), split
    between the normal and the long timing config as the chain job splits it
    (``long_split_nodes``), from the planning estimates, with no wait for a node counted
    (``release_run.array_plan``)."""
    mine = [e for e in run.manifest.get("submissions") or [] if e.get("round") == run.round]
    corr = [a for a in (rr.array_plan(run, e) for e in mine) if a]
    timing = timing_long = timing_alone = None
    tcfg = run.config(rr.TIMING_CONFIG)
    if tcfg is not None and rr._bench_takes(run.path, "--spread"):
        est = estimates_file(run, "sweeps-timing", "timing")
        lcfg = run.config(rr.TIMING_LONG_CONFIG)
        split = long_split_nodes(tcfg, lcfg)

        def assumed(cfg: Path, tag: str, spread: list[str],
                    ids: list[str] | None = None) -> dict[str, Any]:
            sel = (["--jobs-from", str(_ids_file(run, f"plan-sweeps-timing{tag}", ids))]
                   if ids is not None else run.sweeps)
            done = run.sweep(["submit", "--kind", "timing", "--dry-run", "--assume-pass",
                              "--skip-long", "--config", str(cfg), "--out",
                              str(run.path / "slurm" / "plan"
                                  / f"sweeps-timing-assumed-r{run.round}{tag}"),
                              *spread, *sel, *(["--estimates", str(est)] if est else [])],
                             check=False, log=f"plan-sweeps-timing-assumed-r{run.round}{tag}.txt")
            return rr.parse_submit(done.out)

        got = assumed(tcfg, "", ["--task-seconds", str(SPLIT_GRAIN_SECONDS)] if split
                      else rr.spread_argv(run, tcfg))
        if got["directory"] and split:
            whole = rr.read_json(Path(got["directory"]) / "plan.json") or {}
            tasks = whole.get("tasks") or []
            ids = sorted({j.split("#", 1)[0] for t in tasks for j in t["jobs"]})
            again = rr.ran_before(run, "sweeps-timing") if run.round > 1 else {}
            to_long = set(long_share(whole, split, [j for j in ids if j in again]))
            normal = [j for j in ids if j not in to_long]
            # For comparison: the timing without the split, as before it: the normal QOS
            # takes everything but the units too long for it, which run on the long one.
            g = assumed(tcfg, "-normal-alone", rr.spread_argv(run, tcfg))
            if g["directory"]:
                timing_alone = rr.array_plan(run, {
                    "role": "sweeps-timing without the split (for comparison)",
                    "dir": g["directory"]})
                units = sorted((float(x) for x in whole.get("long_seconds") or []),
                               reverse=True)
                if units:
                    timing_alone["long_units_hours"] = round(
                        rr.array_wall(units, rr.share_of(lcfg)) / 3600, 2)
                    timing_alone["hours"] = max(timing_alone["hours"],
                                                timing_alone["long_units_hours"])
            got = (assumed(tcfg, "-normal", rr.spread_argv(run, tcfg), normal) if normal
                   else {"directory": None})
            if to_long:
                g = assumed(lcfg, "-long", rr.spread_argv(run, lcfg) + wave_argv(run, whole),
                            sorted(to_long))
                if g["directory"]:
                    timing_long = rr.array_plan(run, {
                        "role": "sweeps-timing-long (if every correctness job passed)",
                        "dir": g["directory"]})
        if got["directory"]:
            timing = rr.array_plan(run, {"role": "sweeps-timing (if every correctness job "
                                                 "passed)", "dir": got["directory"]})
    c_hours = max([a["hours"] for a in corr] or [0.0])
    arrays = [a for a in (timing, timing_long) if a]
    t_hours = max(a["hours"] for a in arrays) if arrays else None
    plan = {"round": run.round, "made": now(), "correctness": corr, "timing": timing,
            "timing_long": timing_long, "timing_normal_alone": timing_alone,
            "correctness_hours": c_hours, "timing_hours": t_hours,
            "sweeps_hours": round(c_hours + t_hours, 2) if t_hours is not None else None,
            "how": "as release_run.py's plan (release_run.launch_plan)"}
    say("")
    say(f"plan of the sweeps (round {run.round}; estimates, no wait for a node counted):")
    for a in corr:
        say("  " + rr.plan_line(a, a["role"]))
    if timing:
        say("  " + rr.plan_line(timing, "timing, if every correctness job passed (nodes as "
                                        "now; planned again when the chain job runs)"))
    if timing_long:
        say("  " + rr.plan_line(timing_long, "  and beside it, on the long QOS (the same CPU "
                                             "model)"))
    if t_hours is not None:
        say(f"  the sweeps: about {plan['sweeps_hours']:.1f} h to their report")
    if timing_alone and t_hours is not None:
        say(f"  (without the split, the normal QOS taking all but the units too long for "
            f"it, the timing would take about {timing_alone['hours']:.1f} h, the sweeps "
            f"about {c_hours + timing_alone['hours']:.1f} h)")
    return plan


def _prepare_env(run: SweepRun, args: argparse.Namespace) -> None:
    """The worktree's own environment and downloads, then bench doctor (READY)."""
    if args.no_install:
        run.event("environment: not installed (--no-install)")
    else:
        rr.SHELL.run(["pixi", "install", "--locked"], cwd=run.path, env=rr.clean_env(),
                     log=run.state / "logs" / "install.txt")
        run.event("environment: pixi install --locked")
    bench = bench_cmd(run.manifest)
    rr.SHELL.run([*bench, "fetch-bionetgen"], cwd=run.path, env=rr.clean_env(),
                 log=run.state / "logs" / "fetch-bionetgen.txt")
    # No sweep runs Catalyst.jl, but doctor checks every engine the environment has.
    rr.SHELL.run([*bench, "fetch-catalyst"], cwd=run.path, env=rr.clean_env(),
                 log=run.state / "logs" / "fetch-catalyst.txt")
    doc = rr.SHELL.run([*bench, "doctor"], cwd=run.path, env=rr.clean_env(), check=False)
    (run.state / "doctor.txt").write_text(doc.out + doc.err, encoding="utf-8")
    ready = bool(re.search(r"^READY$", doc.out, re.M))
    run.event(f"bench doctor: {'READY' if ready else 'NOT READY'}")
    if not ready and not args.allow_not_ready:
        raise DriverError(f"bench doctor is NOT READY; see {run.state / 'doctor.txt'}")


# --------------------------------------------------------------------------- #
# chain and collect
# --------------------------------------------------------------------------- #
def _attach(args: argparse.Namespace) -> SweepRun:
    run = SweepRun(Path(args.run).resolve()).load()
    run.dry = bool(run.manifest.get("dry_run")) or bool(getattr(args, "dry_run", False))
    run.test_only = bool(getattr(args, "test_only", False))
    return run


def superseded(run: SweepRun, args: argparse.Namespace, step: str) -> bool:
    """Whether this chain or collect job is of a round a later ``--resume`` replaced
    (its own chain and collect run that round): then it does nothing, so no round's
    timing or report is made twice. A job of a round the manifest has not reached
    means the manifest lost that round: an error, so the job fails and mails."""
    mine = getattr(args, "round", None)
    if mine is None or mine == run.round:
        return False
    if mine > run.round:
        raise DriverError(f"{step} of round {mine}, but {run.path / MANIFEST} is at round "
                          f"{run.round}: the manifest lost a round (was it rewritten?)")
    run.event(f"{step} of round {mine}: round {run.round} has replaced it; nothing to do")
    run.save()
    return True


def running_steps(run: SweepRun, active: list[str]) -> list[str]:
    """The sweeps' chain and collect jobs among ``active`` that are running (each
    rewrites SWEEPS.json as it goes)."""
    steps = {e["job_id"] for e in run.manifest.get("submissions") or []
             if e.get("role") in ("chain", "collect") and e.get("job_id")}
    ids = [j for j in active if j in steps]
    return sorted({r["id"].split("_", 1)[0] for r in rr._slurm_states(ids)
                   if r["state"].split()[0] in ("RUNNING", "COMPLETING")})


def _ids_any(run: SweepRun, roles: tuple[str, ...]) -> set[str]:
    """The job ids of ``roles``' submissions in any round."""
    return {e["job_id"] for e in run.manifest.get("submissions") or []
            if e["role"] in roles and e.get("job_id")}


def cmd_chain(args: argparse.Namespace) -> int:
    """After the correctness arrays: the timing arrays, then the collect job after them
    (submitted even when a step before it failed, so the sweeps end in a report)."""
    run = _attach(args)
    if superseded(run, args, "chain"):
        return 0
    ok = True
    try:
        rr.replan_for_timing(run, other=lambda: release_manifest(run),
                             writer="tools/sweeps_run.py chain", what="the sweeps' timing arrays")
        submit_phase(run, kind="timing", role="sweeps-timing",
                     config=run.config(rr.TIMING_CONFIG),
                     long_config=run.config(rr.TIMING_LONG_CONFIG))
    except Exception as exc:  # noqa: BLE001 - recorded, then the report still runs
        ok = False
        run.event(f"chain: {type(exc).__name__}: {exc}")
    finally:
        _job(run, "collect", COLLECT_TIME, "END,FAIL",
             "After the sweeps' timing arrays: gather, cost and the sweeps' report.",
             _ids(run, ("sweeps-timing", "sweeps-timing-long")))
        run.save()
    return 0 if ok else 1


def cmd_collect(args: argparse.Namespace) -> int:
    run = _attach(args)
    if superseded(run, args, "collect"):
        return 0
    timing = str(run.config(rr.TIMING_CONFIG) or run.path / rr.TIMING_CONFIG)
    gather = run.sweep(["gather", "--reports", str(run.path / REPORTS), "--slurm-config", timing,
                        *run.sweeps], log=f"gather-r{run.round}.txt", check=False)
    cost = run.sweep(["cost", *run.sweeps], log=f"cost-r{run.round}.txt", check=False)
    summary = run.path / REPORTS / "summary.md"
    lines = [f"# Sweeps of bngsim {run.manifest['version']} (round {run.round})", "",
             f"Worktree {run.path} at {run.manifest['commit'][:12]}; results in "
             f"{run.path / RESULTS}.", "", "## Cost, from the measured wall times", "",
             cost.out.strip(), ""]
    if run.manifest.get("cannot_fit"):
        lines += ["## Units that fit no allocation", ""]
        lines += [f"- {c['role']}: " + "; ".join(" + ".join(u) for u in c["units"])
                  for c in run.manifest["cannot_fit"]]
        lines.append("")
    if gather.returncode != 0:
        # The gathered rows (and summary) are not this round's: say so, read none.
        tail = "\n".join((gather.out + gather.err).strip().splitlines()[-15:])
        lines += ["## Disagreements that need a person", "",
                  f"Not known: `bench sweep gather` failed (exit {gather.returncode}), so there "
                  f"are no rows to read (`{run.state / 'logs' / f'gather-r{run.round}.txt'}`):",
                  "", "```", tail, "```", ""]
    else:
        lines += needs_a_person(run.path / REPORTS, run.sweeps)
        if summary.is_file():
            lines += [summary.read_text(encoding="utf-8")]
    (run.state / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    run.manifest["collected"] = now()
    run.event(f"collect (round {run.round}): report {run.state / 'REPORT.md'}"
              + (f"; bench sweep gather FAILED (exit {gather.returncode})"
                 if gather.returncode else ""))
    if not rr.active_rest(run):
        release = release_manifest(run)
        if release is not None:
            rpath = run.path if (run.path / rr.MANIFEST).is_file() else \
                run.path.parent / f"run-bngsim-{run.manifest['version']}"
            rr.hand_over(run, rr.Run(rpath, manifest=release),
                         what=f"collect (round {run.round})")
    run.save()
    if run.manifest.get("mail") and not run.dry and shutil.which("mail"):
        subject = f"bngsim {run.manifest['version']} sweeps: report" + (
            " (gather FAILED)" if gather.returncode else "")
        with open(run.state / "REPORT.md", encoding="utf-8") as fh:
            subprocess.run(["mail", "-s", subject,
                            run.manifest.get("mail_user") or os.environ.get("USER", "")],
                           stdin=fh, check=False)
    return 1 if gather.returncode else 0


# The outcomes of a row BNGsim failed in: it raised, or ran out of time, on a model the
# reference ran (bench.summary counts both as BNGsim wrong).
BNGSIM_FAILED = ("EXCEPTION", "TIMEOUT")
# The names an attribution gives BNGsim's side (bench.sweeps: a sweep's ``system``, which
# is "bngsim" or one of its two network-free engines, nf_exact and nf_reject, both of
# them in rm-nfsim), and "both" (each side off the re-runs' answer, BNGsim's included).
# In a settings sweep both sides are BNGsim.
BNGSIM_SIDES = ("bngsim", "nf_exact", "nf_reject", "both")


def blames_bngsim(sweep: str, wrong: str) -> bool:
    return sweep.startswith("settings-") or any(w in BNGSIM_SIDES for w in wrong.split("/"))


def needs_a_person(reports: Path, names: list[str]) -> list[str]:
    """Every row a person has to look at, from the gathered rows, unless a reviewed
    attribution (published/attributions.yaml) explains it: each DIFF the sweep's own
    checks did not attribute; each DIFF they did attribute, by the engine they blame (one
    blamed on BNGsim is a release bug until BNGsim-independent evidence says otherwise,
    and one blamed on a reference gets an upstream issue); and each row BNGsim failed in
    (EXCEPTION, TIMEOUT)."""
    open_, blamed, failed = [], {}, []
    for name in names:
        path = reports / f"{name}.json"
        if not path.is_file():
            continue
        for r in json.loads(path.read_text(encoding="utf-8")):
            if r.get("reviewed_attribution"):
                continue
            line = f"- {name} {r['model']}: {r.get('finding')}" + (
                f" ({r['worst']})" if r.get("worst") else "")
            if r.get("outcome") == "DIFF" and r.get("attribution") == "attributed":
                wrong = r.get("attributed_wrong") or "an engine not named"
                blamed.setdefault((blames_bngsim(name, wrong), wrong), []).append(line)
            elif r.get("outcome") == "DIFF":
                open_.append(line)
            elif r.get("outcome") in BNGSIM_FAILED:
                failed.append(line)
    out = ["## Disagreements that need a person", ""]
    if not (open_ or blamed or failed):
        return out + ["None.", ""]
    if open_:
        out += ["DIFFs no check attributed (get BNGsim-independent evidence, then attribute "
                "each in published/attributions.yaml or file it):", "", *open_, ""]
    for ours, engine in sorted(blamed, key=lambda k: (not k[0], k[1])):
        what = ("BNGsim's side: a BNGsim bug until BNGsim-independent evidence says otherwise; "
                "confirm, then file it against lanl/bngsim" if ours else
                "confirm, then file it upstream and attribute it in published/attributions.yaml")
        out += [f"DIFFs the sweep's checks attributed to {engine} ({what}):", "",
                *blamed[(ours, engine)], ""]
    if failed:
        out += ["BNGsim failed (EXCEPTION, TIMEOUT) where the reference ran:", "", *failed, ""]
    return out


# --------------------------------------------------------------------------- #
# status and estimate
# --------------------------------------------------------------------------- #
# The states `bench sweep plan` gives a job without a current result that may still get
# one; a sweep is complete when none of its jobs is in one (fresh and blocked are final).
OPEN_STATES = ("missing", "stale", "waiting")
PLAN_STATES = ("fresh", *OPEN_STATES, "blocked")


def plan_argv(run: SweepRun, names: list[str] | None = None) -> list[str]:
    """``bench sweep plan`` of the sweeps (every job, one a line), against their results
    and their timing config's node type."""
    timing = run.config(rr.TIMING_CONFIG)
    return [*bench_cmd(run.manifest), "sweep", "plan", "--results", str(run.path / RESULTS),
            *(["--sample", str(run.manifest["sample"])] if run.manifest.get("sample") else []),
            *(["--slurm-config", str(timing)] if timing else []), *(names or run.sweeps)]


def parse_plan(text: str) -> dict[str, dict[str, Any]]:
    """Each sweep's jobs by state, from ``bench sweep plan``'s lines (``<state> <job id>``;
    a job id starts with its sweep's name): ``{sweep: {jobs, states, open, complete}}``."""
    out: dict[str, dict[str, Any]] = {}
    for ln in text.splitlines():
        parts = ln.split()
        if len(parts) < 2 or parts[0] not in PLAN_STATES or "/" not in parts[1]:
            continue
        e = out.setdefault(parts[1].split("/", 1)[0], {"jobs": 0, "states": {}})
        e["jobs"] += 1
        e["states"][parts[0]] = e["states"].get(parts[0], 0) + 1
    for e in out.values():
        e["open"] = sum(e["states"].get(k, 0) for k in OPEN_STATES)
        e["complete"] = e["jobs"] > 0 and e["open"] == 0
    return out


def print_jobs(run: SweepRun) -> None:
    """The sweeps' manifest line, node shares and one table of their Slurm jobs."""
    m = run.manifest
    say(f"sweeps of bngsim {m['version']} at {m['commit'][:12]} in {run.path} "
        f"(round {run.round}{', dry run' if m.get('dry_run') else ''}"
        + (f", a pilot of {m['sample']} models a sweep" if m.get("sample") else "") + ")")
    if m.get("nodes"):
        say(f"nodes at once for the sweeps' arrays: {rr.nodes_line(m['nodes'])}")
    ids = [e["job_id"] for e in m.get("submissions") or [] if e.get("job_id")]
    states: dict[str, dict[str, int]] = {}
    try:
        rows = rr._slurm_states(ids)
    except DriverError as exc:
        rows = []
        say(f"WARNING: {exc}")
    for r in rows:
        parent = r["id"].split("_", 1)[0].split(".", 1)[0]
        states.setdefault(parent, {})
        states[parent][r["state"]] = states[parent].get(r["state"], 0) + rr._array_size(r["id"])
    say(f"{'round':<6}{'role':<26}{'job':<10}{'tasks':>6}{'est node-h':>12}  state")
    for e in m.get("submissions") or []:
        jid = e.get("job_id") or "-"
        st = ", ".join(f"{k} {n}" for k, n in sorted(states.get(jid, {}).items())) or (
            "nothing to run" if e.get("nothing") else "not submitted" if jid == "-" else "?")
        role = e["role"] if e["role"].startswith("sweeps-") else f"sweeps-{e['role']}"
        say(f"{e.get('round', 1):<6}{role:<26}{jid:<10}{e.get('tasks', ''):>6}"
            f"{e.get('est_node_hours', ''):>12}  {st}")


def print_states(run: SweepRun, done: Any) -> int:
    """One row per sweep from ``bench sweep plan``'s output: its jobs by state and
    whether it is complete (what ``release_run.py publish`` publishes)."""
    states = parse_plan(done.out)
    if not states:
        say(f"\nbench sweep plan: could not read the sweeps' states:\n"
            f"{(done.out + done.err)[-800:]}")
        return 1
    say("")
    say(f"{'sweep':<24}{'jobs':>7}  " + "".join(f"{k:>9}" for k in PLAN_STATES) + "  complete")
    pilot = bool(run.manifest.get("sample"))
    for name in run.sweeps:
        e = states.get(name, {"jobs": 0, "states": {}, "complete": False})
        done = "yes" if e["complete"] else "no"
        say(f"{name:<24}{e['jobs']:>7}  " + "".join(f"{e['states'].get(k, 0):>9}"
                                                   for k in PLAN_STATES)
            + f"  {done + ' (a pilot)' if pilot else done}")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    version = rr._version(args.version)
    run = SweepRun(run_path(args, version)).load()
    print_jobs(run)
    rr.show_cost(run.path / MANIFEST, rr.sweep_groups, by="sweeps", what="the sweeps")
    if args.plan == "none":
        return 0
    return print_states(run, rr.SHELL.run(plan_argv(run), cwd=run.path, env=rr.clean_env(),
                                          check=False))


def cmd_estimate(args: argparse.Namespace) -> int:
    """Every sweep's jobs packed as a launch would pack them (``bench sweep submit
    --dry-run``, planning estimates), per sweep and kind; with measured results in
    ``--results``, the cost interpolated from them as well (``bench sweep cost``)."""
    root = Path(args.repo).resolve()
    cfgs = rr.configs_in(Path(args.configs or root).resolve())
    bench = shlex.split(args.bench or rr.DEFAULT_BENCH)
    names = args.sweeps.split(",") if args.sweeps else sweep_names(root, bench)
    out = Path(args.out).resolve()
    results = Path(args.results).resolve() if args.results else root / RESULTS
    rows = []
    measured = rr.planning_estimates(rr.measured_seconds(
        [Path(h).expanduser().resolve() for h in args.history]))
    est_files = {}
    for kind in ("correctness", "timing"):
        est = {j: e for j, e in measured.items() if j.endswith("/" + kind)}
        if est:
            out.mkdir(parents=True, exist_ok=True)
            est_files[kind] = out / f"estimates-{kind}.json"
            est_files[kind].write_text(json.dumps(est, indent=1) + "\n", encoding="utf-8")
    for name in names:
        for kind, cfg in (("correctness", rr.CORRECTNESS_CONFIG), ("timing", rr.TIMING_CONFIG)):
            sub = out / name / kind
            argv = [*bench, "sweep", "submit", name, "--kind", kind, "--dry-run", "--skip-long",
                    "--config", str(cfgs[cfg]), "--out", str(sub), "--results", str(results)]
            if kind in est_files:
                argv += ["--estimates", str(est_files[kind])]
            if kind == "timing":
                # A timing job waits on its correctness result; plan it as if every one
                # had passed, by judging the timing jobs alone.
                argv.append("--assume-pass")
            done = rr.SHELL.run(argv, cwd=root, env=rr.clean_env(), check=False)
            got = rr.parse_submit(done.out)
            plan = rr.summarize_plan(Path(got["directory"])) if got["directory"] else {}
            rows.append({"sweep": name, "kind": kind, **{k: plan.get(k) for k in (
                "jobs", "tasks", "est_node_hours", "longest_task_hours", "partition")},
                "long": len(plan.get("long") or [])})
    say("| sweep | kind | jobs | tasks | est node-h | longest task h | too long |")
    say("|---|---|---:|---:|---:|---:|---:|")
    for r in rows:
        say(f"| {r['sweep']} | {r['kind']} | {r['jobs'] or 0} | {r['tasks'] or 0} | "
            f"{r['est_node_hours'] or 0} | {r['longest_task_hours'] or 0} | {r['long']} |")
    tot = {k: sum(r["est_node_hours"] or 0 for r in rows if r["kind"] == k)
           for k in ("correctness", "timing")}
    say(f"| total | correctness | | | {tot['correctness']:.1f} | | |")
    say(f"| total | timing | | | {tot['timing']:.1f} | | |")
    (out / "estimate.json").parent.mkdir(parents=True, exist_ok=True)
    (out / "estimate.json").write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")
    return 0


# --------------------------------------------------------------------------- #
def main(argv: list[str] | None = None) -> int:
    # On a compute node the driver's clean environment hides a PyYAML installed in
    # the user's site; re-enter the checkout's pixi environment, as release_run does.
    rr._in_an_environment_with_yaml(Path(__file__).resolve(),
                                    sys.argv[1:] if argv is None else argv)
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    def where(p, *, version=True):
        if version:
            p.add_argument("version")
        p.add_argument("--home", help="where run worktrees go (default $BENCH_RELEASE_HOME, "
                                      "else ../bngsim-release)")
        p.add_argument("--run", help="the run worktree (default: the release run's, else "
                                     "<home>/sweeps-bngsim-VERSION)")

    p = sub.add_parser("launch", help="queue every sweep: correctness, then timing, then a report")
    where(p)
    p.add_argument("--repo", default=str(REPO), help="the checkout to make a worktree from")
    p.add_argument("--configs", help="where the local Slurm configs are (default: --repo)")
    p.add_argument("--remote", default="origin")
    p.add_argument("--commit", help="the commit to run (default: the remote's main)")
    p.add_argument("--any-pin", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--no-fetch", action="store_true", help="do not git fetch first")
    p.add_argument("--no-fetch-models", action="store_true",
                   help="do not run bench sweep fetch (the cache is filled)")
    p.add_argument("--no-install", action="store_true", help="use the environment as it is")
    p.add_argument("--allow-not-ready", action="store_true")
    p.add_argument("--sweeps", help="comma-separated sweeps (default: every one)")
    p.add_argument("--sample", type=int, help="only N models of each sweep (a pilot)")
    p.add_argument("--history", action="append", default=[],
                   help="more sweeps results to plan from (repeatable; every run's "
                        "results/sweeps in the runs home is read anyway)")
    p.add_argument("--resume", action="store_true", help="submit what is left, as a new round")
    p.add_argument("--allow-running", action="store_true",
                   help="with --resume: submit even while some of the sweeps' jobs are still "
                        "pending or running")
    p.add_argument("--dry-run", action="store_true", help="write everything, submit nothing")
    p.add_argument("--test-only", action="store_true", help="with --dry-run: sbatch --test-only")
    p.add_argument("--bench", help=f"how to run bench (default {rr.DEFAULT_BENCH!r})")
    p.add_argument("--python", help=f"how to run python (default {rr.DEFAULT_PYTHON!r})")
    p.add_argument("--mail-user")
    p.add_argument("--no-mail", action="store_true")
    p.add_argument("--nodes", action="append", metavar="QOS=N",
                   help="the most array tasks (one node each) the sweeps hold at once on QOS, "
                        "for the whole run (repeatable, or QOS=N,QOS=M). Without it, each "
                        "phase plans the share from what is free: the QOS's per-user limit "
                        "(sacctmgr) less what your other jobs hold, one node kept free, and "
                        "the release run's share while it runs")
    # release_run.py go's: the run's total on a QOS.
    p.add_argument("--total", action="append", help=argparse.SUPPRESS)
    p.add_argument("--here", action="store_true", help=argparse.SUPPRESS)
    p.set_defaults(fn=cmd_launch)

    for name, fn in (("chain", cmd_chain), ("collect", cmd_collect)):
        p = sub.add_parser(name, help=f"(internal) the sweeps' {name} job")
        p.add_argument("--run", required=True)
        p.add_argument("--round", type=int, help="the round it was submitted for")
        p.add_argument("--dry-run", action="store_true")
        p.set_defaults(fn=fn)

    p = sub.add_parser("status", help="where the sweeps' Slurm jobs and jobs stand")
    where(p)
    p.add_argument("--plan", choices=("here", "none"), default="here")
    p.set_defaults(fn=cmd_status)

    p = sub.add_parser("estimate", help="what the full sweeps would cost")
    p.add_argument("--repo", default=str(REPO))
    p.add_argument("--configs", help="where the local Slurm configs are (default: --repo)")
    p.add_argument("--sweeps", help="comma-separated sweeps (default: every one)")
    p.add_argument("--out", default="sweeps-estimate", help="where the dry submissions go")
    p.add_argument("--results", help="measured results to judge freshness by (default: none "
                                     "current, so every job is planned)")
    p.add_argument("--history", action="append", default=[],
                   help="sweeps results whose wall times raise the planning estimates")
    p.add_argument("--bench")
    p.set_defaults(fn=cmd_estimate)

    args = ap.parse_args(argv)
    _ARGV[:] = list(argv if argv is not None else sys.argv[1:])
    try:
        return args.fn(args)
    except DriverError as exc:
        print(f"sweeps_run.py {args.cmd}: {exc}", file=sys.stderr)
        return ERROR


if __name__ == "__main__":
    sys.exit(main())
