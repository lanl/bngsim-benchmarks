"""Slurm job arrays for unattended runs: ``bench submit``.

``bench submit`` picks the jobs that need running by the same rule as
``bench run``, packs them into array tasks that fit the allocation's wall-time
limit, writes a submission directory, and hands its batch script to sbatch:

    slurm/<UTC time>/
        submit.sbatch     the array job script
        tasks/0000.txt    the job ids array task 0 runs, one per line
        logs/             one log per array task (%A_%a.out)
        plan.json         the settings, each task's jobs and estimated cost,
                          and the Slurm job id once submitted

Each array task runs ``bench run --jobs-from tasks/NNNN.txt`` on its node with a
deadline at the end of its allocation: correctness jobs first, then the timing
jobs whose correctness job passed, as on a checked-out node. A correctness job
and the timing jobs that require it, run together, always go to the same task, so
a timing job does not wait on another task (but for a correctness job split into
parts: ``split_unit``); a timing job whose correctness result is already current
needs nothing on its node, and is packed on its own (``units``). A job that does
not finish by the deadline is stopped without a result; ``bench plan`` shows it
and the next submit picks it up.

``--kind`` submits one kind of job only, so the two can run on different nodes:
``--kind correctness`` packs no timing job, and ``--kind timing`` packs only the
timing jobs whose correctness result is current and lets them run -- never a
correctness job, and never a timing job still waiting on one (tools/release_run.py
runs correctness on any node and timing on the timing nodes this way).

``--estimates FILE`` plans with other estimates than the specs': a JSON mapping of job
id to seconds, each the least a job is planned at (tools/release_run.py writes one from
the wall times earlier runs measured). Estimates only decide the packing; they are
never part of a result's key.

The cluster settings come from a YAML file that is not committed, because it
names local infrastructure. ``slurm.example.yaml`` shows every key.
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import heapq
import json
import re
import shlex
import subprocess
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from .jobs import KINDS, TIMING, Job
from .specs import Problem, source_files


class ConfigError(ValueError):
    def __init__(self, path: Path | str, problems: list[str]):
        self.path = str(path)
        self.problems = problems
        super().__init__(f"{path}:\n" + "\n".join(f"  - {p}" for p in problems))


class SubmitError(RuntimeError):
    pass


# A value written after "#SBATCH --key=". Slurm reads these lines itself, not a
# shell, so nothing can be quoted: refuse whitespace, quotes and shell syntax.
_SBATCH_VALUE = re.compile(r"^[A-Za-z0-9_.,:|&!*()\[\]+=@/%-]+$")
_SBATCH_OPTION = re.compile(r"^--[A-Za-z][A-Za-z0-9-]*(=[A-Za-z0-9_.,:|&!*()\[\]+=@/%-]+)?$")
# Paths written into #SBATCH lines and the script: plain characters only.
_PLAIN_PATH = re.compile(r"^[A-Za-z0-9_.,:+=@/~-]+$")


@dataclass(frozen=True)
class SlurmConfig:
    time_limit: str
    cpus_per_task: int
    partition: str | None = None
    account: str | None = None
    qos: str | None = None
    constraint: str | None = None
    exclusive: bool = False
    timing_workers: int = 1
    max_concurrent: int | None = None
    max_array_size: int = 1001
    margin_seconds: float = 300.0
    startup_seconds: float = 300.0
    node_type: str | None = None
    job_name: str = "bngsim-bench"
    bench: str = "pixi run --frozen bench"
    setup: tuple[str, ...] = ()
    extra_sbatch: tuple[str, ...] = ()
    # The partitions tools/release_run.py may choose a run's timing pool from (one CPU
    # model, by its cpu_model node feature); `bench submit` itself does not read it.
    pool_partitions: tuple[str, ...] = ()

    @property
    def time_limit_seconds(self) -> int:
        return parse_time_limit(self.time_limit)

    @property
    def capacity_seconds(self) -> float:
        """How long the jobs of one array task may take, by their estimates."""
        return self.time_limit_seconds - self.margin_seconds - self.startup_seconds


_REQUIRED = ("time_limit", "cpus_per_task")
_KEYS = {f.name for f in dataclasses.fields(SlurmConfig)}


def parse_time_limit(text: str) -> int:
    """Seconds in a Slurm time limit: ``M``, ``M:S``, ``H:M:S``, ``D-H``,
    ``D-H:M`` or ``D-H:M:S``."""
    m = re.fullmatch(r"(?:(\d+)-)?(\d+)(?::(\d+))?(?::(\d+))?", text.strip())
    if not m:
        raise ValueError(f"not a Slurm time limit: {text!r}")
    days, a, b, c = m.groups()
    a, b, c = int(a), (int(b) if b is not None else None), (int(c) if c is not None else None)
    if days is not None:  # D-H, D-H:M, D-H:M:S
        h, mi, s = a, b or 0, c or 0
        if any(x >= 60 for x in (mi, s)):
            raise ValueError(f"not a Slurm time limit: {text!r}")
        total = int(days) * 86400 + h * 3600 + mi * 60 + s
    elif c is not None:  # H:M:S
        if b >= 60 or c >= 60:
            raise ValueError(f"not a Slurm time limit: {text!r}")
        total = a * 3600 + b * 60 + c
    elif b is not None:  # M:S
        if b >= 60:
            raise ValueError(f"not a Slurm time limit: {text!r}")
        total = a * 60 + b
    else:  # M
        total = a * 60
    if total <= 0:
        raise ValueError(f"a Slurm time limit must be positive: {text!r}")
    return total


def _positive_int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) and v > 0


def _number(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0


def validate_config(data: Any, path: Path | str = "<config>") -> SlurmConfig:
    """A SlurmConfig, or a ConfigError naming every bad field at once."""
    errs: list[str] = []
    if not isinstance(data, dict):
        raise ConfigError(path, ["the file must hold a mapping of settings"])
    for k in sorted(set(data) - _KEYS):
        errs.append(f"unknown key {k!r}")
    for k in _REQUIRED:
        if data.get(k) is None:
            errs.append(f"{k} is required")

    tl = data.get("time_limit")
    if tl is not None:
        if not isinstance(tl, str):
            # YAML reads an unquoted 10:00:00 as the integer 36000 (base 60).
            errs.append("time_limit must be a quoted string, e.g. \"10:00:00\"")
        else:
            try:
                parse_time_limit(tl)
            except ValueError as exc:
                errs.append(f"time_limit: {exc}")
    for k in ("cpus_per_task", "timing_workers", "max_array_size", "max_concurrent"):
        v = data.get(k)
        if v is not None and not _positive_int(v):
            errs.append(f"{k} must be a positive integer, not {v!r}")
    for k in ("margin_seconds", "startup_seconds"):
        v = data.get(k)
        if v is not None and not _number(v):
            errs.append(f"{k} must be a number of seconds >= 0, not {v!r}")
    for k in ("partition", "account", "qos", "constraint", "job_name"):
        v = data.get(k)
        if v is not None and not (isinstance(v, str) and _SBATCH_VALUE.match(v)):
            errs.append(f"{k} {v!r} is not a plain Slurm value (no spaces, quotes or shell syntax)")
    if data.get("exclusive") is not None and not isinstance(data["exclusive"], bool):
        errs.append("exclusive must be true or false")
    nt = data.get("node_type")
    if nt is not None and not (isinstance(nt, str) and nt.strip() and "\n" not in nt):
        errs.append("node_type must be the one-line node type `bench doctor` prints on a compute node")
    b = data.get("bench")
    if b is not None and not (isinstance(b, str) and b.strip() and "\n" not in b):
        errs.append("bench must be a one-line command")
    for k in ("setup", "extra_sbatch", "pool_partitions"):
        v = data.get(k)
        if v is None:
            continue
        if not (isinstance(v, list) and all(isinstance(x, str) for x in v)):
            errs.append(f"{k} must be a list of strings")
            continue
        for x in v:
            if "\n" in x:
                errs.append(f"{k}: {x!r} spans more than one line")
            elif k == "extra_sbatch" and not _SBATCH_OPTION.match(x):
                errs.append(f"extra_sbatch: {x!r} is not one --option or --option=value")
            elif k == "pool_partitions" and not _SBATCH_VALUE.match(x):
                errs.append(f"pool_partitions: {x!r} is not a plain partition name")
    if not errs:
        kw = {k: v for k, v in data.items() if v is not None}
        for k in ("setup", "extra_sbatch", "pool_partitions"):
            if k in kw:
                kw[k] = tuple(kw[k])
        for k in ("margin_seconds", "startup_seconds"):
            if k in kw:
                kw[k] = float(kw[k])
        cfg = SlurmConfig(**kw)
        if cfg.capacity_seconds <= 0:
            errs.append(
                f"time_limit {cfg.time_limit} leaves no time for jobs after margin_seconds "
                f"{cfg.margin_seconds:g} and startup_seconds {cfg.startup_seconds:g}")
        else:
            return cfg
    raise ConfigError(path, errs)


def load_config(path: Path | str) -> SlurmConfig:
    p = Path(path)
    if not p.exists():
        raise ConfigError(p, [(
            "no such file. Copy slurm.example.yaml to slurm.yaml and fill it in "
            "(slurm.yaml is git-ignored: it names local infrastructure)")])
    try:
        data = yaml.safe_load(p.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ConfigError(p, [f"not valid YAML: {exc}"]) from exc
    return validate_config(data, p)


# --- Packing ---------------------------------------------------------------


def phase_bound(costs: list[float], workers: int) -> float:
    """An upper bound on how long ``workers`` take to run ``costs`` when each
    free worker takes the next job in list order, as the runner does (Graham's
    list-scheduling bound: sum/w + (1 - 1/w) * max)."""
    if not costs:
        return 0.0
    return sum(costs) / workers + (1.0 - 1.0 / workers) * max(costs)


@dataclass
class Task:
    jobs: list[Job] = field(default_factory=list)
    # running sums and maxima of the two phases' estimated costs
    c_sum: float = 0.0
    c_max: float = 0.0
    t_sum: float = 0.0
    t_max: float = 0.0

    def bound(self, cfg: SlurmConfig) -> float:
        return _bound(self.c_sum, self.c_max, self.t_sum, self.t_max, cfg)

    def add(self, unit: list[Job]) -> None:
        self.jobs.extend(unit)
        for j in unit:
            if j.kind == TIMING:
                self.t_sum += j.est_seconds
                self.t_max = max(self.t_max, j.est_seconds)
            else:
                self.c_sum += j.est_seconds
                self.c_max = max(self.c_max, j.est_seconds)

    def bound_with(self, unit: list[Job], cfg: SlurmConfig) -> float:
        c = [j.est_seconds for j in unit if j.kind != TIMING]
        t = [j.est_seconds for j in unit if j.kind == TIMING]
        return _bound(self.c_sum + sum(c), max([self.c_max, *c]),
                      self.t_sum + sum(t), max([self.t_max, *t]), cfg)


def _bound(c_sum: float, c_max: float, t_sum: float, t_max: float, cfg: SlurmConfig) -> float:
    w, tw = cfg.cpus_per_task, cfg.timing_workers
    c = c_sum / w + (1.0 - 1.0 / w) * c_max if c_sum else 0.0
    t = t_sum / tw + (1.0 - 1.0 / tw) * t_max if t_sum else 0.0
    return c + t


@dataclass
class Packing:
    tasks: list[Task]
    long: list[list[Job]]  # units too long for one allocation, not packed
    # Units longer than ``set_aside_seconds``, not packed: they go to an array of their own.
    set_aside: list[list[Job]] = field(default_factory=list)
    # The most a task's bound was filled to: the allocation's capacity, or less
    # (``task_seconds``, ``spread``).
    task_seconds: float | None = None


def to_run(jobs: list[Job], results_dir: Path | str,
           fingerprints: dict[str, dict[str, Any]], attributions: Any = None,
           kind: str | None = None) -> list[Job]:
    """The jobs ``bench run`` would launch: correctness jobs without a current
    result, and timing jobs without one whose correctness job has passed or will
    run first. Blocked timing jobs (their correctness job did not pass) are left
    out.

    ``kind`` keeps one kind only. ``CORRECTNESS``: the correctness jobs alone.
    ``TIMING``: the timing jobs whose correctness result is current and lets them
    run now; one still waiting on its correctness job (no result, or one not
    current) is left out, as is the correctness job itself, so a timing-only
    submission never runs correctness."""
    from .results import status

    if kind not in (None, *KINDS):
        raise ValueError(f"kind must be one of {', '.join(KINDS)}, not {kind!r}")
    by_id = {j.id: j for j in jobs}
    out = []
    for j in jobs:
        if kind is not None and j.kind != kind:
            continue
        st = status(j, results_dir, fingerprints, by_id, attributions=attributions).state
        if st in ("missing", "stale") or (kind is None and j.kind == TIMING
                                          and st == "waiting"):
            out.append(j)
    return out


def waiting_timing(jobs: list[Job], results_dir: Path | str,
                   fingerprints: dict[str, dict[str, Any]], attributions: Any = None
                   ) -> list[Job]:
    """The timing jobs without a current result that wait on a correctness result
    that is missing or not current: what ``to_run(kind=TIMING)`` leaves out besides
    the blocked ones."""
    from .results import status

    by_id = {j.id: j for j in jobs}
    return [j for j in jobs if j.kind == TIMING
            and status(j, results_dir, fingerprints, by_id,
                       attributions=attributions).state == "waiting"]


def read_peaks(path: Path | str) -> dict[str, float]:
    """An ``--estimates`` file's peak memory: job id to bytes, where an entry is an
    object with its ``peak_bytes`` (tools/release_run.py writes it from an earlier run's
    records). A bare number is seconds, not memory, and gives none."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise SubmitError(f"could not read the peaks in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise SubmitError(f"{path}: not an object of job id to seconds")
    return {jid: float(v["peak_bytes"]) for jid, v in data.items()
            if isinstance(v, dict) and _number(v.get("peak_bytes")) and v["peak_bytes"] > 0}


def read_estimates(path: Path | str) -> dict[str, float]:
    """A ``--estimates`` file: a JSON object of job id to seconds (or to an object whose
    ``seconds`` is that), the least each job is planned at."""
    p = Path(path)
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise SubmitError(f"could not read the estimates in {p}: {exc}") from exc
    if not isinstance(data, dict):
        raise SubmitError(f"{p}: not an object of job id to seconds")
    out: dict[str, float] = {}
    for jid, v in data.items():
        sec = v.get("seconds") if isinstance(v, dict) else v
        if not _number(sec):
            raise SubmitError(f"{p}: {jid}: not a number of seconds: {sec!r}")
        out[jid] = float(sec)
    return out


def with_amici_recompile(jobs: list[Job], results_dir: Path | str) -> list[Job]:
    """``jobs``, each timing job planned with the AMICI compile it will repeat on the
    timing node (``bench.amici_cache.timing_build``), as its correctness job's record
    gives it (``amici_cache.timing_compile_seconds``): a spec's estimate does not hold
    it. Apply it before ``with_estimates``, so a history estimate (an earlier run's wall
    time, the recompile in it where that run made one) is not added to."""
    from . import amici_cache
    from .results import read_result

    out = []
    for j in jobs:
        extra = 0.0
        if j.kind == TIMING and j.requires:
            extra = amici_cache.timing_compile_seconds(read_result(results_dir, j.requires))
        out.append(dataclasses.replace(j, est_seconds=j.est_seconds + extra) if extra else j)
    return out


def planned(jobs: list[Job], results_dir: Path | str,
            estimates: dict[str, float] | None) -> list[Job]:
    """``jobs`` as ``submit`` plans them: each timing job with the AMICI compile it
    will repeat (``with_amici_recompile``), then each at the larger of that and an
    earlier run's estimate (``with_estimates``), whose wall time already holds the
    recompile where that run made one, so it is not added twice."""
    return with_estimates(with_amici_recompile(jobs, results_dir), estimates)


def with_estimates(jobs: list[Job], estimates: dict[str, float] | None) -> list[Job]:
    """``jobs``, each planned at the larger of its own estimate and ``estimates``'
    (by job id). A job with parts keeps their shares: each part is scaled by as much
    as the job, so the parts still add up to it."""
    if not estimates:
        return list(jobs)
    out = []
    for j in jobs:
        sec = estimates.get(j.id)
        if sec is None or sec <= j.est_seconds:
            out.append(j)
            continue
        f = sec / j.est_seconds if j.est_seconds > 0 else 1.0
        out.append(dataclasses.replace(
            j, est_seconds=sec, parts={k: v * f for k, v in j.parts.items()}))
    return out


# A unit whose correctness job has parts is split once its bound passes this share
# of an allocation, not only when it would not fit: its parts then run side by
# side (on one task's workers, or in tasks of their own), and an estimate that is
# low still leaves the allocation room.
SPLIT_FRACTION = 0.5


def split_unit(unit: list[Job], done_parts: dict[str, set[str]] | None = None
               ) -> list[list[Job]] | None:
    """A unit whose correctness job has parts (``Job.parts``), as one unit per part
    not yet stored, each that part's copy of the job -- the longest part's with
    the unit's timing jobs too, so a job is timed once, by the task likely to store
    its last part, which scores the job and then times it (if another task stores
    the last part, the timing job waits for the next run) -- or, when every part
    is stored, the unit with the job planned at its remaining cost. None for a
    unit whose job has no parts."""
    corr = next((j for j in unit if j.kind != TIMING and j.parts and j.part is None), None)
    if corr is None:
        return None
    rest = [j for j in unit if j is not corr]
    done = (done_parts or {}).get(corr.id, set())
    todo = [p for p in corr.parts if p not in done]
    if not todo:
        return [[dataclasses.replace(corr, est_seconds=corr.remainder_seconds), *rest]]
    longest = max(todo, key=lambda p: corr.parts[p])
    return [[corr.as_part(p), *(rest if p == longest else [])] for p in todo]


def units(jobs: list[Job]) -> list[list[Job]]:
    """``jobs`` as packing units, in the order of each unit's first job: a correctness
    job with the timing jobs among ``jobs`` that require it, and every other job on its
    own -- also a timing job whose correctness job is not among ``jobs`` (its result is
    current), which can then go to a task, and a node, of its own."""
    ids = {j.id for j in jobs}
    grouped: dict[str, list[Job]] = {}
    for j in jobs:
        grouped.setdefault(j.requires if j.requires in ids else j.id, []).append(j)
    return list(grouped.values())


def problems_in(units: list[list[Job]]) -> int:
    """How many problems ``units`` hold: a problem's timing jobs packed on their own
    (``units``) are a unit each, so a problem can be several units."""
    return len({(j.capability, j.problem) for u in units for j in u})


def pack(jobs: list[Job], cfg: SlurmConfig,
         done_parts: dict[str, set[str]] | None = None, *,
         task_seconds: float | None = None,
         set_aside_seconds: float | None = None) -> Packing:
    """Pack ``jobs`` (all to be run) into array tasks by first-fit decreasing.

    A unit is a correctness job and the timing jobs that require it (or such a
    timing job alone, when its correctness result is already current: ``units``). Each
    task's bound on its run time stays within ``cfg.capacity_seconds``, and within
    ``task_seconds`` when that is less: a unit longer than ``task_seconds`` then
    has a task (a node) of its own, and the tasks are shorter, so more of them run
    at once (``pack_spread``). A unit longer than ``SPLIT_FRACTION`` of the
    capacity whose correctness job has parts is split into one unit per part still
    to run (``split_unit``; ``done_parts`` names the parts already stored, by job
    id). A unit that is still too long cannot be run in one allocation: it is
    returned in ``long`` and not packed. A unit longer than ``set_aside_seconds``
    (but not too long) is returned in ``set_aside`` and not packed.
    """
    cap = cfg.capacity_seconds
    fill = min(cap, task_seconds) if task_seconds else cap
    packed: list[list[Job]] = []
    for unit in units(jobs):
        split = (split_unit(unit, done_parts)
                 if Task().bound_with(unit, cfg) > SPLIT_FRACTION * cap else None)
        packed.extend(split or [unit])
    bounds = {id(u): Task().bound_with(u, cfg) for u in packed}
    ordered = sorted(packed, key=lambda u: (-bounds[id(u)], u[0].task_id))
    tasks: list[Task] = []
    long: list[list[Job]] = []
    aside: list[list[Job]] = []
    for unit in ordered:
        b = bounds[id(unit)]
        if b > cap:
            long.append(unit)
            continue
        if set_aside_seconds is not None and b > set_aside_seconds:
            aside.append(unit)
            continue
        if b <= fill:  # one longer than ``fill`` joins no task: it has one of its own
            for task in tasks:
                if task.bound_with(unit, cfg) <= fill:
                    task.add(unit)
                    break
            else:
                tasks.append(Task())
                tasks[-1].add(unit)
        else:
            tasks.append(Task())
            tasks[-1].add(unit)
    order = {j.id: i for i, j in enumerate(jobs)}
    for t in tasks:
        t.jobs.sort(key=lambda j: order[j.id])
    return Packing(tasks, long, aside, fill if fill < cap else None)


def pack_spread(jobs: list[Job], cfg: SlurmConfig, nodes: int,
                done_parts: dict[str, set[str]] | None = None, *,
                set_aside_seconds: float | None = None,
                task_seconds: float | None = None) -> Packing:
    """``pack``, spread over ``nodes`` tasks at once: each task filled to the least
    bound (no less than the longest unit's) that still packs the jobs into at most
    ``nodes`` tasks, so they all run at once and end about together, instead of
    filling few tasks to the allocation. When the allocation's capacity already
    takes ``nodes`` tasks or more, the packing is ``pack``'s. ``task_seconds`` fills
    no task past that bound (a unit longer than it has a task of its own), as if it
    were the capacity: an array on a long allocation then still comes in waves of
    tasks no longer than a shorter allocation's, so more nodes given to it later
    (a raised throttle) shorten it."""
    cap = min(cfg.capacity_seconds, task_seconds) if task_seconds else cfg.capacity_seconds

    def at(seconds: float | None) -> Packing:
        return pack(jobs, cfg, done_parts,
                    task_seconds=cap if seconds is None else min(seconds, cap),
                    set_aside_seconds=set_aside_seconds)

    def least(lo: float, hi: float, tasks: int) -> Packing:
        """The packing at the least fill in [lo, hi] that takes at most ``tasks``."""
        if len(at(lo).tasks) <= tasks:
            return at(lo)
        for _ in range(40):
            mid = (lo + hi) / 2
            if len(at(mid).tasks) <= tasks:
                hi = mid
            else:
                lo = mid
            if hi - lo < 60:
                break
        return at(hi)

    def makespan(p: Packing) -> float:
        free = [0.0] * nodes
        for t in p.tasks:  # in index order, each on the first node free
            heapq.heappush(free, heapq.heappop(free) + t.bound(cfg))
        return max(free)

    full = at(None)
    if nodes <= 1 or not full.tasks:
        return full
    # The longest unit, alone (one longer than the cap has a task of its own at any fill).
    lo = min(max(t.bound(cfg) for t in at(1e-9).tasks), cap)
    hi = cap
    if len(full.tasks) < nodes:
        return least(lo, hi, nodes)
    # More work than one task a node holds: run it in whole waves of ``nodes`` tasks, as
    # few and as short as it takes (a last wave of a few tasks wastes the rest).
    waves = -(-len(full.tasks) // nodes)
    tries = [full] + [least(lo, hi, k * nodes) for k in range(waves, waves + 3)]
    return min(tries, key=lambda p: (makespan(p), len(p.tasks)))


# --- The submission directory ---------------------------------------------


def batch_script(cfg: SlurmConfig, *, n_tasks: int, sub_dir: Path, root: Path,
                 problems_dir: Path, results_dir: Path, cache_dir: Path,
                 created: str, run_command: str = "run", peaks: bool = False) -> str:
    for name, p in (("submission directory", sub_dir), ("repository", root)):
        if not _PLAIN_PATH.match(str(p)):
            raise SubmitError(f"the {name} path {str(p)!r} has characters a #SBATCH line "
                              "cannot hold; use a path without spaces or quotes")
    array = f"0-{n_tasks - 1}" + (f"%{cfg.max_concurrent}" if cfg.max_concurrent else "")
    sb = [
        f"--job-name={cfg.job_name}",
        f"--array={array}",
        f"--time={cfg.time_limit}",
        "--nodes=1",
        "--ntasks=1",
        f"--cpus-per-task={cfg.cpus_per_task}",
    ]
    for key in ("partition", "account", "qos", "constraint"):
        v = getattr(cfg, key)
        if v:
            sb.append(f"--{key}={v}")
    if cfg.exclusive:
        sb.append("--exclusive")
    sb.append(f"--output={sub_dir}/logs/%A_%a.out")
    sb.extend(cfg.extra_sbatch)
    q = shlex.quote
    lines = ["#!/bin/bash", *(f"#SBATCH {x}" for x in sb),
             f"# Written by `bench submit` at {created}. plan.json in this directory",
             "# lists each task's jobs and estimated cost.",
             "set -euo pipefail",
             "START=$(date +%s)",
             f"cd {q(str(root))}"]
    if cfg.setup:
        lines += ["# setup (from the config file)", *cfg.setup]
    lines += [
        "TASK=$(printf '%04d' \"$SLURM_ARRAY_TASK_ID\")",
        "# The deadline is the end of this allocation, less what has run already.",
        f"LEFT=$(( {cfg.time_limit_seconds} - ( $(date +%s) - START ) ))",
        f"{cfg.bench} {run_command} --jobs-from {q(str(sub_dir / 'tasks'))}/\"$TASK\".txt \\",
        (f"    --problems {q(str(problems_dir))} --results {q(str(results_dir))} "
         f"--cache {q(str(cache_dir))} \\"),
        (f"    --workers {cfg.cpus_per_task} --timing-workers {cfg.timing_workers} "
         f"--budget \"$LEFT\" --margin {cfg.margin_seconds:g}"
         + (f" --peaks {q(str(sub_dir / 'peaks.json'))}" if peaks else "")),
        "",
    ]
    return "\n".join(lines)


def preflight(problems: list[Problem], cache_dir: Path) -> None:
    """Fail here, on the login node, rather than in every array task: bngsim and
    BioNetGen must be installed, and every model is downloaded and checked now,
    so compute nodes need no network."""
    from . import env, fetch

    b, g = env.bngsim_identity(), env.bionetgen_identity()
    if not b.get("build_commit"):
        raise SubmitError(f"bngsim is not usable here: {b.get('error') or 'no build commit'}")
    if g.get("error"):
        raise SubmitError(f"BioNetGen: {g['error']} (run `pixi run fetch-bionetgen`)")
    if any({"ode", "ssa"} & set(p.capabilities) for p in problems):
        catalyst = env.catalyst_identity()
        if catalyst.get("error"):
            raise SubmitError(f"Catalyst.jl: {catalyst['error']}")
    if any("fit" in p.capabilities for p in problems):
        pybnf = env.pybnf_identity()
        if pybnf.get("error"):
            raise SubmitError(f"PyBNF: {pybnf['error']}")
        if (pybnf.get("bngsim") != b.get("version")
                or pybnf.get("bngsim_build") != b.get("build_commit")):
            raise SubmitError(
                f"PyBNF's bngsim {pybnf.get('bngsim')} "
                f"{str(pybnf.get('bngsim_build'))[:12]} is not this environment's "
                f"{b.get('version')} {str(b.get('build_commit'))[:12]}")
    for p in problems:
        for source in source_files(p):
            try:
                fetch.model_file(source, cache_dir)
            except Exception as exc:
                raise SubmitError(f"could not fetch {source['path']} for {p.id}: {exc}") \
                    from exc


def run_sbatch(script: Path) -> str:
    """Submit ``script``; the Slurm job id."""
    try:
        out = subprocess.run(["sbatch", "--parsable", str(script)], capture_output=True,
                             text=True, timeout=120, check=False)
    except FileNotFoundError as exc:
        raise SubmitError("sbatch not found: run `bench submit` on a Slurm login node, "
                          "or use --dry-run") from exc
    if out.returncode != 0:
        raise SubmitError(f"sbatch failed ({out.returncode}): {out.stderr.strip()}")
    m = re.match(r"^(\d+)(;\S+)?$", out.stdout.strip())
    if not m:
        raise SubmitError(f"could not read a job id from sbatch's output: {out.stdout!r}")
    return m.group(1)


@dataclass
class Submission:
    directory: Path | None
    packing: Packing
    job_id: str | None = None
    # With kind TIMING: the timing jobs left out because their correctness result
    # is missing or not current (``waiting_timing``), by id.
    waiting: list[str] = field(default_factory=list)


def submit(
    jobs: list[Job],
    problems: list[Problem],
    cfg: SlurmConfig,
    *,
    root: Path,
    problems_dir: Path,
    results_dir: Path,
    cache_dir: Path,
    out_dir: Path,
    fingerprints: dict[str, dict[str, Any]],
    dry_run: bool = False,
    skip_long: bool = False,
    kind: str | None = None,
    estimates: dict[str, float] | None = None,
    spread: int | None = None,
    task_seconds: float | None = None,
    set_aside_seconds: float | None = None,
    peaks: dict[str, float] | None = None,
    now: Callable[[], dt.datetime] = lambda: dt.datetime.now(dt.UTC),
    sbatch: Callable[[Path], str] | None = None,
    check: Callable[[list[Problem], Path], None] | None = None,
    run_command: str = "run",
) -> Submission:
    """Pack the jobs that need running, write a submission directory, and submit
    it (unless ``dry_run``). Nothing is written when nothing needs running.
    ``kind`` submits one kind of job only (``to_run``). ``estimates`` (job id to
    seconds) plans a job at more than its spec's estimate (``with_estimates``).
    ``spread`` packs into at most that many tasks, each as short as it can be
    (``pack_spread``); ``task_seconds`` fills each task to at most that bound
    (``pack``, and with ``spread`` too); ``set_aside_seconds`` leaves the units longer
    than that out (``Packing.set_aside``, listed in plan.json). ``peaks``
    (job id to bytes, the peak memory an earlier run measured) goes beside the tasks,
    ``peaks.json``, which every task's ``bench run --peaks`` reads to bound its workers
    by memory (``bench.memory``)."""
    if cfg.node_type:
        # Judge timing results against the compute nodes' type, not this node's.
        fingerprints = {**fingerprints,
                        TIMING: {**fingerprints[TIMING], "node_type": cfg.node_type}}
    from . import attribution

    notes = attribution.beside(problems_dir)
    todo = to_run(jobs, results_dir, fingerprints, notes, kind=kind)
    waiting = ([j.id for j in waiting_timing(jobs, results_dir, fingerprints, notes)]
               if kind == TIMING else [])
    from .results import part_fresh

    done_parts = {j.id: {p for p in j.parts if part_fresh(results_dir, j, p, fingerprints[j.kind])}
                  for j in todo if j.parts}
    spec_est = {j.id: j.est_seconds for j in todo}
    todo = planned(todo, results_dir, estimates)
    raised = {j.id: {"spec": round(spec_est[j.id], 1), "planned": round(j.est_seconds, 1)}
              for j in todo if j.est_seconds != spec_est[j.id]}
    if spread:
        packing = pack_spread(todo, cfg, spread, done_parts, set_aside_seconds=set_aside_seconds,
                              task_seconds=task_seconds)
    else:
        packing = pack(todo, cfg, done_parts, task_seconds=task_seconds,
                       set_aside_seconds=set_aside_seconds)
    if packing.long and not skip_long:
        # Each unit by its task ids (a timing unit's own, not the correctness job it
        # waits on), as plan.json's ``long`` lists them; tools/release_run.py reads them.
        names = "\n".join(f"  {' + '.join(j.task_id for j in u)}" for u in packing.long)
        raise SubmitError(
            f"{problems_in(packing.long)} problems are estimated to take longer than one "
            f"allocation ({cfg.capacity_seconds:g} s of {cfg.time_limit}):\n{names}\n"
            "Run them on a checked-out node with `bench run`, or pass --skip-long "
            "to submit the rest.")
    if not packing.tasks:
        return Submission(None, packing, waiting=waiting)
    if len(packing.tasks) > cfg.max_array_size:
        raise SubmitError(
            f"{len(packing.tasks)} array tasks exceed max_array_size {cfg.max_array_size}; "
            "select fewer jobs, or raise max_array_size if the cluster allows it")
    needed = {j.problem for t in packing.tasks for j in t.jobs}
    (check or preflight)([p for p in problems if p.id in needed], cache_dir)

    created = now()
    stamp = created.strftime("%Y%m%dT%H%M%SZ")
    sub_dir = out_dir.resolve() / stamp
    if sub_dir.exists():
        raise SubmitError(f"{sub_dir} already exists")
    (sub_dir / "tasks").mkdir(parents=True)
    (sub_dir / "logs").mkdir()
    for i, t in enumerate(packing.tasks):
        (sub_dir / "tasks" / f"{i:04d}.txt").write_text(
            "".join(f"{j.task_id}\n" for j in t.jobs), encoding="utf-8")
    mine = {j.id: peaks[j.id] for t in packing.tasks for j in t.jobs if j.id in (peaks or {})}
    if mine:
        (sub_dir / "peaks.json").write_text(json.dumps(mine, indent=1, sort_keys=True) + "\n",
                                            encoding="utf-8")
    script = sub_dir / "submit.sbatch"
    script.write_text(batch_script(
        cfg, n_tasks=len(packing.tasks), sub_dir=sub_dir, root=root.resolve(),
        problems_dir=problems_dir.resolve(), results_dir=results_dir.resolve(),
        cache_dir=cache_dir.resolve(), created=created.isoformat(timespec="seconds"),
        run_command=run_command, peaks=bool(mine)),
        encoding="utf-8")
    plan = {
        "created": created.isoformat(timespec="seconds"),
        "config": dataclasses.asdict(cfg),
        "capacity_seconds": cfg.capacity_seconds,
        "tasks": [{"index": i, "est_seconds": round(t.bound(cfg), 1),
                   "jobs": [j.task_id for j in t.jobs]} for i, t in enumerate(packing.tasks)],
        "long": [[j.task_id for j in u] for u in packing.long],
        # Each of those units' estimated length, in the same order.
        "long_seconds": [round(Task().bound_with(u, cfg), 1) for u in packing.long],
        # Units longer than --set-aside-seconds, left out (each with its bound), and the
        # most a task was filled to when less than the capacity (--spread, --task-seconds).
        "set_aside": [{"jobs": [j.task_id for j in u],
                       "est_seconds": round(Task().bound_with(u, cfg), 1)}
                      for u in packing.set_aside],
        "task_seconds": round(packing.task_seconds, 1) if packing.task_seconds else None,
        "spread": spread,
        "kind": kind,
        "waiting": waiting,
        # The jobs planned at more than their spec's estimate (--estimates), in seconds.
        "estimates": raised,
        "slurm_job_id": None,
    }
    plan_path = sub_dir / "plan.json"
    plan_path.write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
    sub = Submission(sub_dir, packing, waiting=waiting)
    if dry_run:
        return sub
    sub.job_id = (sbatch or run_sbatch)(script)
    plan["slurm_job_id"] = sub.job_id
    plan_path.write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
    return sub
