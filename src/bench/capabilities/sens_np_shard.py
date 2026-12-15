"""The N_p sweep's sharded forward gradient (issue #67): BNGsim's forward sensitivities of
the time-course arm (``sens_np``) split by parameter over many cores, one shard of the
parameters per core, timed for its wall-clock time beside AMICI's adjoint gradient.

**Points.** A PEtab problem whose ``np_sweep`` holds a ``shard`` block gets, for each
``N_p`` of ``shard.points`` and each core count ``C`` of ``shard.cores``, timing jobs of
setting ``course-shard-np=<N_p>-cores=<C>-group=<i>of<g>``, engines ``bngsim-vs-amici``.
A point differentiates the sweep's own subset of ``N_p`` parameters (``sens_np.subset``,
the subset of the point ``course-np=<N_p>``) on the sweep's arm and objective
(``sens_np.course_arm``, ``sens_np.fill_objective``). The jobs are opt-in
(``Job.opt_in``): only a pattern with ``course-shard-np=`` names them, and a pattern with
``course-np=`` does not. Each requires the problem's auto correctness job, as the sweep's
points do. The shard block is in no other job's key, so adding or changing it restales
none of the sweep's points.

**Shards and groups.** The subset, in its own order, is cut into ``C`` contiguous shards
(``layout``), their sizes differing by at most one (the larger first). A job runs on one
node, so the shards are dealt to ``g = ceil(C / shard.node_cpus)`` groups of consecutive
shards (``group_counts``: at most ``node_cpus`` each, their counts differing by at most
one), and each group is a job of its own, on a node of its own: group ``i`` of ``g``
runs its shards at once, each BNGsim's staggered forward gradient of the arm's
log-likelihood over the shard's own parameters (``sens_np.BngsimRow``), in a process of
its own (``ShardPool``), pinned to a CPU of its own where the system allows it. The
shards share nothing, so the groups need not run at the same time: what runs on one node
is all that its timing depends on, and the wall-clock time of ``C`` cores is, condition
by condition, that of the slowest group (``combine``, at ``bench gather``).

**Rows** (``ROWS``): ``bngsim_sharded_gradient``, each condition sent to every shard of
the group at once and timed until the last shard answers, its gradient the group's
shards' pieces in order (the components of the group's parameters), and
``amici_adjoint``, the sweep's adjoint row over the whole subset, in the job's own
process. Both are timed in the sweep's interleaved rounds (``sens.TIMING_PROTOCOL``),
after a first evaluation, and each row's time is the sum over the arm's conditions of
its per-condition median, with its 95% interval (``sens_np.sum_of_medians``). Beside it,
each row's core-seconds, by the same statistic: per condition, the CPU time of every
process that computed the row (each shard's for the sharded row, the job's for the
adjoint), summed. The group's gradient is compared with the adjoint's components of the
same parameters. Every shard computes the log-likelihood; the first shard's is
reported, and the largest spread between the group's shards in any evaluation recorded.

**The node.** The shards need the CPUs to themselves. The sharded row runs only in a job
that runs alone (``ctx["alone"]``: a phase of one worker, ``bench.runner``) and has a CPU
for each of its group's shards besides its own; else the row is refused, and the job
fails, the sharded row being the one the adjoint is compared with. ``ctx["cpus"]`` are
the CPUs the job's worker could use before it pinned itself to one (``bench.worker``).
Where the system has no CPU affinity (macOS) the shards are not pinned, and
``os.cpu_count()`` counts the CPUs.

**Builds.** The job builds its first shard's engine itself, with the empty compile cache
the worker gave it: the cold build, reported as the row's pre-sim. Then it forks the
shards, having freed that engine. Every shard, the first included, builds its own from
the warm cache on its own CPU, all at once, so each engine's memory sits by the CPU that
runs it: BNGsim's compiled code is the same for every subset of parameters (its
generated sensitivity code reads the parameter list at run time, and its cache key holds
none). The wall-clock time of the forked builds is recorded beside the pre-sim
(``shards.parallel_build_seconds``).

**Trials.** The sharded row's trial runs one condition on the shards themselves, under
``sens_np.trial_budget`` for the largest shard: a shard that raises, dies or runs past
the budget fails the job. The adjoint's trial is the sweep's (``isolated_trial``); a
failed one drops the adjoint and is recorded.
"""

from __future__ import annotations

import os
import re
import signal
import sys
import time
from multiprocessing import Pipe
from multiprocessing.connection import wait as wait_for_answers
from pathlib import Path
from typing import Any

import numpy as np

from ..jobs import CORRECTNESS, TIMING, Job
from ..specs import Problem
from ..timing import absolute_time_stats, round_robin_interleaved
from . import sens, sens_np, sens_sbml
from ._common import first_solves, isolated_trial, reproducibility

CAPABILITY = sens.CAPABILITY
# Bump when the sharded computation changes: every sharded job goes stale.
SHARD_VERSION = "1"
SETTING_PREFIX = "course-shard-np="
_SETTING = re.compile(r"course-shard-np=(\d+)-cores=(\d+)-group=(\d+)of(\d+)")
ROW = "bngsim_sharded_gradient"
ADJOINT = "amici_adjoint"
ROWS = (ROW, ADJOINT)
METHOD = "staggered"
# Seconds a shard is given to stop when the pool closes, before it is killed.
STOP_SECONDS = 10.0
# How long a shard has to report its engine's configuration after the runs.
CONFIG_SECONDS = 60.0
# What the record's ``bngsim`` takes from the first shard's engine after the runs.
RUN_KEYS = ("solver_stats", "steady_solver_stats", "linear_solver")


# --------------------------------------------------------------------------- #
# Jobs and keys
# --------------------------------------------------------------------------- #
def shard_spec(problem: Problem) -> dict[str, Any] | None:
    """The problem's ``protocol.sens.np_sweep.shard``, or None."""
    sweep = sens_np.sweep_spec(problem)
    return (sweep or {}).get("shard") or None


def setting(n_p: int, cores: int, group: int, groups: int) -> str:
    return f"{SETTING_PREFIX}{int(n_p)}-cores={int(cores)}-group={int(group)}of{int(groups)}"


def is_shard_setting(value: str | None) -> bool:
    return str(value or "").startswith(SETTING_PREFIX)


def parse_setting(value: str) -> tuple[int, int, int, int]:
    """``(N_p, cores, group, groups)`` of a sharded setting."""
    m = _SETTING.fullmatch(str(value or ""))
    if not m:
        raise ValueError(f"not a sharded sweep setting: {value!r}")
    n_p, cores, group, groups = (int(x) for x in m.groups())
    if not (1 <= group <= groups <= cores <= n_p):
        raise ValueError(f"not a sharded sweep setting: {value!r}")
    return n_p, cores, group, groups


def _even(total: int, parts: int) -> list[int]:
    base, extra = divmod(total, parts)
    return [base + 1] * extra + [base] * (parts - extra)


def layout(n_p: int, cores: int) -> list[int]:
    """The shards' sizes: ``cores`` shards of ``n_p`` parameters, their sizes differing by
    at most one, the larger first."""
    if not 1 <= cores <= n_p:
        raise ValueError(f"no layout of {n_p} parameters on {cores} cores")
    return _even(n_p, cores)


def group_counts(cores: int, node_cpus: int) -> list[int]:
    """How many shards each group runs: ``ceil(cores / node_cpus)`` groups, at most
    ``node_cpus`` shards each, their counts differing by at most one, the larger first."""
    if cores < 1 or node_cpus < 1:
        raise ValueError(f"no groups of {cores} shards at {node_cpus} a node")
    return _even(cores, -(-cores // node_cpus))


def group_shards(cores: int, node_cpus: int, group: int) -> tuple[int, int]:
    """Group ``group``'s (1-based) first shard and number of shards."""
    counts = group_counts(cores, node_cpus)
    if not 1 <= group <= len(counts):
        raise ValueError(f"no group {group} of {len(counts)}")
    return sum(counts[:group - 1]), counts[group - 1]


def split(names: list[str], sizes: list[int]) -> list[list[str]]:
    """``names`` cut into contiguous pieces of ``sizes``, in order."""
    if sum(sizes) != len(names):
        raise ValueError(f"shards of {sum(sizes)} parameters for a subset of {len(names)}")
    out, i = [], 0
    for s in sizes:
        out.append(list(names[i:i + s]))
        i += s
    return out


def definition(problem: Problem, n_p: int, cores: int, group: int) -> dict[str, Any]:
    """The sweep point's definition (``sens_np.definition``: subset, arm, objective,
    references), with the sharding, this job's group, the two rows, and the rounds."""
    spec = shard_spec(problem)
    node_cpus = int(spec["node_cpus"])
    first, count = group_shards(cores, node_cpus, group)
    d = sens_np.definition(problem, n_p)
    d["sweep"] = {**d["sweep"], "shard": SHARD_VERSION, "cores": int(cores),
                  "node_cpus": node_cpus, "group": int(group),
                  "groups": len(group_counts(cores, node_cpus)),
                  "shards": {"first": first, "count": count}}
    d["rows"] = list(ROWS)
    d["timing"] = dict(sens.TIMING_PROTOCOL)
    return d


def jobs(problem: Problem) -> list[Job]:
    """One timing job per point, core count and group, each requiring the problem's auto
    correctness job, each opt-in: only a pattern with ``course-shard-np=`` selects it."""
    spec = shard_spec(problem)
    if not spec:
        return []
    requires = Job(CAPABILITY, problem.id, sens_sbml.engines_id(), sens_sbml.SETTING,
                   CORRECTNESS).id
    out = []
    for n_p in spec["points"]:
        for cores in spec["cores"]:
            groups = len(group_counts(int(cores), int(spec["node_cpus"])))
            for group in range(1, groups + 1):
                est = planning_seconds(problem, n_p, cores, group)
                out.append(Job(CAPABILITY, problem.id, sens_np.ENGINES,
                               setting(n_p, cores, group, groups), TIMING,
                               definition=definition(problem, n_p, cores, group),
                               est_seconds=est,
                               timeout_seconds=max(sens.MIN_TIMEOUT_SECONDS,
                                                   sens.TIMEOUT_FACTOR * est),
                               requires=requires, opt_in=SETTING_PREFIX))
    return out


def planning_seconds(problem: Problem, n_p: int, cores: int, group: int) -> float:
    """One job (``sens_np.planning_seconds``' calibration): the builds (BNGsim's plain one
    and its cold sensitivity one, the shards' warm ones planned as another cold one,
    AMICI's), the data's plain run, the two rows' trials and their evaluations (a first
    one, the warm-up and the minimum rounds), the sharded row's condition planned as its
    largest shard's."""
    sweep = problem.protocol_for(CAPABILITY)["np_sweep"]
    k = int(sweep["course"]["conditions"])
    largest = max(layout(n_p, cores))
    per = sens_np.condition_seconds(problem, largest)
    one = per["bngsim_gradient"] + sens_np.condition_seconds(problem, n_p)[ADJOINT]
    build = sens_sbml.engine_build_seconds(problem, largest)
    builds = 2 * build["bngsim"] + sens_sbml.engine_build_seconds(problem, 0)["bngsim"] \
        + build["amici"]
    evaluations = 1 + sens.TIMING_PROTOCOL["warmup_rounds"] + sens.TIMING_PROTOCOL["min_rounds"]
    return sens_np.PREPARE_SECONDS + builds + k * per["plain"] + one + evaluations * k * one


# --------------------------------------------------------------------------- #
# The shards
# --------------------------------------------------------------------------- #
def shard_arm(arm: dict[str, Any], names: list[str]) -> dict[str, Any]:
    """The arm (``sens_np.course_arm``, its objective filled) differentiating ``names``
    only: the same conditions, grid, rows, data and noise scales."""
    pos = {p: i for i, p in enumerate(arm["params"])}
    idx = [pos[p] for p in names]
    return {**arm, "params": list(names), "values": arm["values"][idx],
            "scales": arm["scales"][idx],
            "output_model": arm["petab"].output_model(arm["states"], list(names))}


def group_agreement(group: np.ndarray, adjoint: np.ndarray, idx: list[int],
                    scales: np.ndarray) -> dict[str, Any]:
    """How far the group's components are from the adjoint's components of the same
    parameters, on the sweep's terms (``sens.gradient_agreement``): the largest
    difference of the semi-scaled gradient ``scale * dL/dp``, as a fraction of the
    largest component of the whole gradient (the adjoint's, the job having no other),
    not of the group's own, so a group of small components reads as the sweep would."""
    whole = np.asarray(adjoint, float).ravel() * scales
    a = whole[idx]
    b = np.asarray(group, float).ravel() * scales[idx]
    ok = np.isfinite(a)
    finite = whole[np.isfinite(whole)]
    peak = float(np.max(np.abs(finite))) if finite.size else 0.0
    err = float(np.max(np.abs(a[ok] - b[ok]))) / peak if peak > 0 and ok.any() else None
    return {"max_rel_difference": err, "n_parameters": int(ok.sum()),
            "scaled_by": "the largest component of the adjoint's whole gradient",
            "note": "timing only: the gradients are compared to show the two engines "
                    "differentiate the same objective, not judged"}


def cpu_socket(cpu: int) -> int | None:
    """The socket (physical package) Linux puts ``cpu`` on; None where it can't say."""
    path = Path(f"/sys/devices/system/cpu/cpu{cpu}/topology/physical_package_id")
    try:
        return int(path.read_text().strip())
    except (OSError, ValueError):
        return None


def cpu_core(cpu: int) -> int | None:
    """The core Linux puts ``cpu`` on (its ``core_id``, unique within a socket); None
    where it can't say."""
    path = Path(f"/sys/devices/system/cpu/cpu{cpu}/topology/core_id")
    try:
        return int(path.read_text().strip())
    except (OSError, ValueError):
        return None


def spread(cpus: list[int], busy: list[int] | tuple[int, ...] = ()) -> list[int]:
    """``cpus`` in the order the shards take them: a thread of every core before a second
    thread of any (the cores of the ``busy`` CPUs, the job's own, counting as taken), and
    at each of those levels the sockets in turn (the lowest CPU of each socket, then the
    next of each, ...). So the first n of them sit as evenly on the sockets as the CPUs
    allow: a group of 20 shards on a node of two 14-core sockets takes 10 on each, not
    13 and 7 sharing one socket's cache and memory bandwidth. On a node of two threads
    a core, two shards share a core only once every core has one. Number order where a
    CPU's socket can't be read; the sockets in turn alone where a core can't."""
    every = sorted(set(cpus) | set(busy))
    sockets = {c: cpu_socket(c) for c in every}
    if not cpus or any(sockets[c] is None for c in cpus):
        return sorted(cpus)
    cores = {c: cpu_core(c) for c in every}
    by_core = all(cores[c] is not None for c in cpus)
    # How many threads of each core (socket, core_id) are taken so far.
    taken: dict[tuple[int, int], int] = {}
    if by_core:
        for b in busy:
            if sockets[b] is not None and cores[b] is not None:
                key = (sockets[b], cores[b])
                taken[key] = taken.get(key, 0) + 1
    level: dict[int, int] = {}
    for c in sorted(cpus):
        if by_core:
            key = (sockets[c], cores[c])
            level[c] = taken.get(key, 0)
            taken[key] = level[c] + 1
        else:
            level[c] = 0
    # Each CPU's place among its socket's CPUs of the same level, lowest first.
    place: dict[int, int] = {}
    count: dict[tuple[int, int], int] = {}
    for c in sorted(cpus, key=lambda c: (level[c], c)):
        k = (sockets[c], level[c])
        place[c] = count.get(k, 0)
        count[k] = place[c] + 1
    return sorted(cpus, key=lambda c: (level[c], place[c], sockets[c]))


def shard_cpus(ctx: dict[str, Any]) -> tuple[list[int | None], bool]:
    """The CPUs the shards may take, in the order they take them, and whether they are
    pinned to them: the job's CPUs (``ctx["cpus"]``) less the one the job runs on (the
    first, where it is not pinned), in ``spread``'s order, or, with no CPU affinity, one
    fewer than the CPUs the system counts, unpinned."""
    cpus = ctx.get("cpus")
    if cpus is not None and hasattr(os, "sched_setaffinity"):
        own = ctx.get("pinned_cpu")
        cpus = sorted(int(c) for c in cpus)
        busy = [own] if own is not None else cpus[:1]
        rest = [c for c in cpus if c not in busy]
        return spread(rest, busy), True
    return [None] * max((os.cpu_count() or 1) - 1, 0), False


def _error(exc: BaseException) -> str:
    return f"{type(exc).__name__}: {exc}"[:400]


def _serve(conn, make, cpu: int | None) -> None:
    """A shard's process: pin to ``cpu``, build its row (``make()``), then answer the
    job's requests until it says stop or goes away. Every answer is ``("ok", value)``
    or ``("error", text)``."""
    try:
        if cpu is not None:
            os.sched_setaffinity(0, {cpu})
        t0 = time.perf_counter()
        row = make()
        built = time.perf_counter() - t0
        conn.send(("ok", {"build_seconds": built, "cpu": cpu, "config": row.config()}))
    except BaseException as exc:  # noqa: BLE001 - every failure is the job's to report
        conn.send(("error", _error(exc)))
        return
    state = None
    while True:
        try:
            op, arg = conn.recv()
        except (EOFError, OSError):
            return
        try:
            if op == "stop":
                conn.send(("ok", None))
                return
            if op == "start":
                state, out = row.start(), None
            elif op == "condition":
                w, c = time.perf_counter(), time.process_time()
                row.condition(state, arg)
                out = (time.perf_counter() - w, time.process_time() - c)
            elif op == "finish":
                w, c = time.perf_counter(), time.process_time()
                grad, llh = row.finish(state)
                out = (np.asarray(grad, dtype=float), float(llh), time.perf_counter() - w,
                       time.process_time() - c, float(row.output_seconds))
            elif op == "config":
                out = row.config()  # after the runs: the solver's counters, its linear solver
            else:
                raise ValueError(f"unknown request {op!r}")
            conn.send(("ok", out))
        except BaseException as exc:  # noqa: BLE001
            conn.send(("error", _error(exc)))


class ShardPool:
    """The shards' processes, forked from the job: shard ``i`` built by ``makers[i]()``
    in its own process, pinned to ``cpus[i]`` when ``pin``. ``ask`` sends a request to
    every shard at once and returns their answers in shard order; a shard that answers
    with an error, dies or (with a ``timeout``) does not answer in time raises here, and
    the pool is then unusable: ``close`` it. ``close`` stops every shard, killing one
    that does not stop."""

    def __init__(self, makers: list, cpus: list[int | None], *, pin: bool,
                 timeout: float | None = None):
        if len(cpus) < len(makers):
            raise ValueError(f"{len(makers)} shards for {len(cpus)} CPUs")
        self.cpus = [c if pin else None for c in cpus[:len(makers)]]
        self.pinned = bool(pin)
        self.conns: list = []
        self.pids: list[int] = []
        self._reaped: dict[int, int] = {}
        try:
            for make, cpu in zip(makers, self.cpus):
                mine, theirs = Pipe()
                sys.stdout.flush()
                sys.stderr.flush()
                pid = os.fork()
                if pid == 0:  # the shard: never return into the job's stack
                    code = 0
                    try:
                        mine.close()
                        for c in self.conns:
                            c.close()
                        _serve(theirs, make, cpu)
                    except BaseException:  # noqa: BLE001
                        code = 1
                    finally:
                        os._exit(code)
                theirs.close()
                self.conns.append(mine)
                self.pids.append(pid)
            self.ready = self._answers("build", timeout)
        except BaseException:
            self.close()
            raise

    def __len__(self) -> int:
        return len(self.conns)

    def ask(self, op: str, arg: Any = None, *, timeout: float | None = None) -> list[Any]:
        for i, c in enumerate(self.conns):
            try:
                c.send((op, arg))
            except OSError as exc:
                raise RuntimeError(f"{op}: shard {i} is gone ({self._fate(i)})") from exc
        return self._answers(op, timeout)

    def _answers(self, what: str, timeout: float | None) -> list[Any]:
        deadline = None if timeout is None else time.monotonic() + timeout
        out: list[Any] = [None] * len(self.conns)
        pending = dict(enumerate(self.conns))
        errors = []
        while pending:
            left = None if deadline is None else max(deadline - time.monotonic(), 0.0)
            ready = wait_for_answers(list(pending.values()), timeout=left)
            if not ready:
                raise TimeoutError(f"{what}: shard(s) {sorted(pending)} did not answer in "
                                   f"{timeout:g} s")
            for c in ready:
                i = next(j for j, cj in pending.items() if cj is c)
                try:
                    status, value = c.recv()
                except (EOFError, OSError) as exc:
                    raise RuntimeError(f"{what}: shard {i} died ({self._fate(i)})") from exc
                del pending[i]
                if status == "error":
                    errors.append(f"shard {i}: {value}")
                else:
                    out[i] = value
        if errors:
            raise RuntimeError(f"{what}: " + "; ".join(errors))
        return out

    def _fate(self, i: int, wait: float = 1.0) -> str:
        """How shard ``i``'s process ended, waiting up to ``wait`` seconds for it (its pipe
        can close a moment before its exit status is there)."""
        pid = self.pids[i]
        deadline = time.monotonic() + wait
        while pid not in self._reaped:
            try:
                done, status = os.waitpid(pid, os.WNOHANG)
            except ChildProcessError:
                return "already reaped"
            if done:
                self._reaped[pid] = status
            elif time.monotonic() >= deadline:
                return "still running"
            else:
                time.sleep(0.01)
        status = self._reaped[pid]
        if os.WIFSIGNALED(status):
            return f"killed by signal {os.WTERMSIG(status)}"
        return f"exit code {os.WEXITSTATUS(status)}"

    def close(self) -> None:
        for c in self.conns:
            try:
                c.send(("stop", None))
            except OSError:
                pass
        deadline = time.monotonic() + STOP_SECONDS
        for pid in self.pids:
            while pid not in self._reaped:
                try:
                    done, status = os.waitpid(pid, os.WNOHANG)
                except ChildProcessError:
                    self._reaped[pid] = 0
                    break
                if done:
                    self._reaped[pid] = status
                elif time.monotonic() >= deadline:
                    try:
                        os.kill(pid, signal.SIGKILL)
                        self._reaped[pid] = os.waitpid(pid, 0)[1]
                    except (OSError, ChildProcessError):
                        self._reaped[pid] = 0
                else:
                    time.sleep(0.02)
        for c in self.conns:
            c.close()
        self.conns = []


class ShardedRow:
    """BNGsim's gradient, sharded: each request sent to every shard of ``pool``, the
    gradient the shards' pieces in order. ``timeout`` bounds each request (the trial's
    budget); None waits as long as the shards take."""

    def __init__(self, pool: ShardPool, sizes: list[int], timeout: float | None = None):
        if len(pool) != len(sizes):
            raise ValueError(f"{len(pool)} shards for a layout of {len(sizes)}")
        self.pool, self.sizes, self.timeout = pool, list(sizes), timeout

    def start(self) -> dict[str, Any]:
        self.pool.ask("start", timeout=self.timeout)
        return {"cpu": [], "shard_seconds": [], "llh_spread": None}

    def condition(self, state: dict[str, Any], k: int) -> None:
        answers = self.pool.ask("condition", k, timeout=self.timeout)
        state["cpu"].append(float(sum(a[1] for a in answers)))
        state["shard_seconds"].append([float(a[0]) for a in answers])

    def finish(self, state: dict[str, Any]) -> tuple[np.ndarray, float]:
        answers = self.pool.ask("finish", timeout=self.timeout)
        pieces = [np.asarray(a[0], dtype=float) for a in answers]
        got = [p.size for p in pieces]
        if got != self.sizes:
            raise RuntimeError(f"the shards returned {got} gradient components, not {self.sizes}")
        llhs = [a[1] for a in answers]
        state["llh_spread"] = float(max(llhs) - min(llhs))
        state["finish_cpu"] = float(sum(a[3] for a in answers))
        return np.concatenate(pieces), float(llhs[0])


def _trial(row: ShardedRow, budget: float | None = None) -> dict[str, Any]:
    """The sharded row's trial: condition 0, its gradient finite, the whole trial (start,
    the condition and finish) within ``budget`` seconds (None: no bound). A trial past
    its budget raises ``TimeoutError``, and the pool is then unusable."""
    deadline = None if budget is None else time.monotonic() + budget

    def left() -> float | None:
        if deadline is None:
            return None
        rest = deadline - time.monotonic()
        if rest <= 0:
            raise TimeoutError(f"the trial ran past its budget of {budget:g} s")
        return rest

    try:
        row.timeout = left()
        state = row.start()
        row.timeout = left()
        row.condition(state, 0)
        row.timeout = left()
        grad, _ = row.finish(state)
    finally:
        row.timeout = None
    if not np.all(np.isfinite(grad)):
        raise RuntimeError("a gradient component is not finite")
    return {"gradient_length": int(grad.size), "shard_seconds": state["shard_seconds"][0]}


# --------------------------------------------------------------------------- #
# The job
# --------------------------------------------------------------------------- #
def _role(name: str, k: int) -> str:
    if name == ROW:
        return (f"warm, round-robin (BNGsim forward sensitivities (staggered) in {k} "
                f"processes, one shard of the parameters each, + the harness's likelihood "
                f"gradient; wall-clock time; timing only)")
    return "warm, in-process, round-robin (AMICI adjoint, likelihood gradient; timing only)"


def run(job: Job, problem: Problem, ctx: dict[str, Any]) -> dict[str, Any]:
    if job.kind != TIMING:
        raise ValueError(f"a sharded sweep job is a timing job, not {job.kind!r}")
    n_p, cores, group, groups = parse_setting(job.setting)
    spec = shard_spec(problem)
    if spec is None:
        raise ValueError(f"{problem.id} has no np_sweep.shard block")
    node_cpus = int(spec["node_cpus"])
    if groups != len(group_counts(cores, node_cpus)):
        raise ValueError(f"{job.setting}: {cores} cores make "
                         f"{len(group_counts(cores, node_cpus))} groups at {node_cpus} a node, "
                         f"not {groups}")
    first_shard, count = group_shards(cores, node_cpus, group)
    if not ctx.get("alone"):
        raise RuntimeError("the sharded row needs the node's CPUs to itself, and this job "
                           "does not run alone (a phase of one worker)")
    cpus, pin = shard_cpus(ctx)
    if len(cpus) < count:
        raise RuntimeError(f"group {group} of {groups} runs {count} shards, and the job has "
                           f"{len(cpus)} CPUs besides its own")
    workdir = Path(ctx["workdir"])
    t0 = time.perf_counter()
    try:
        prep = sens_sbml.prepare(problem, ctx)
        arm = sens_np.course_arm(prep, problem, n_p)
    except Exception as exc:  # noqa: BLE001 - a bad test input, a labelled row
        return {"outcome": "BAD_TEST", "error": _error(exc)}
    prepare_seconds = time.perf_counter() - t0
    hc = arm["petab"].conditions
    n_cond = len(hc)
    info = dict(prep["info"])
    info.pop("sample", None)

    # The objective: BNGsim's nominal observables on the grid, from a plain run, written
    # into the arm before any shard is made from it.
    sens_sbml._progress("objective: plain BNGsim run of the arm's conditions")
    t1 = time.perf_counter()
    plain = sens_sbml.BngsimPetab(arm, sensitivity_method=None)
    X, S = plain.tensors(plain.run())
    nominal = arm["plain_output_model"].evaluate(X, S)["y"]
    objective = sens_np.fill_objective(arm, nominal)
    objective.update(seconds=time.perf_counter() - t1, engine="BNGsim, no sensitivities",
                     data_factor=sens.GRADIENT_DATA_FACTOR,
                     sigma_fraction_of_peak=sens.GRADIENT_SIGMA_FRACTION,
                     sigma_floor_atols=sens_np.SIGMA_FLOOR_ATOLS)
    del plain, X, S

    all_sizes = layout(n_p, cores)
    all_names = split(arm["params"], all_sizes)
    sizes = all_sizes[first_shard:first_shard + count]
    names = all_names[first_shard:first_shard + count]
    mine = [p for part in names for p in part]
    pos = {p: i for i, p in enumerate(arm["params"])}
    idx = np.array([pos[p] for p in mine], dtype=int)
    arms = [shard_arm(arm, part) for part in names]

    # The cold build, in this process: the group's first shard's engine, kept for its
    # figures only. Each shard builds its own on its own CPU, from the warm cache.
    sens_sbml._progress(f"{ROW}: group {group} of {groups}, cold build of its first shard")
    first = sens_np.BngsimRow(arms[0], METHOD)
    cold = first.config()
    del first
    makers = [lambda a=a: sens_np.BngsimRow(a, METHOD) for a in arms]
    errors: dict[str, str] = {}
    pool = None
    try:
        sens_sbml._progress(f"{ROW}: {count} shards ({min(sizes)}-{max(sizes)} parameters), "
                            "built from the warm cache")
        t2 = time.perf_counter()
        pool = ShardPool(makers, cpus, pin=pin)
        parallel_build = time.perf_counter() - t2
        rows: dict[str, Any] = {ROW: ShardedRow(pool, sizes)}

        sens_sbml._progress("amici: build")
        try:
            shared = sens_np.AmiciArm(arm, workdir / "amici")
            rows[ADJOINT] = sens_np.AmiciRow(shared, adjoint=True, owns_build=True)
        except Exception as exc:  # noqa: BLE001
            errors[ADJOINT] = _error(exc)

        # Trials: the shards' own condition 0 under the largest shard's budget (a
        # failure is the job's), then the adjoint's in a forked child.
        trials: dict[str, Any] = {}
        budget_override = ctx.get("engine_budget_seconds")
        budget = float(budget_override or sens_np.trial_budget(problem, max(sizes),
                                                                "bngsim_gradient"))
        sens_sbml._progress(f"{ROW}: trial run of one condition (budget {budget:g} s)")
        try:
            found = _trial(rows[ROW], budget)
        except Exception as exc:
            raise RuntimeError(f"{ROW}, the row the adjoint is compared with, failed its "
                               f"trial: {_error(exc)}") from exc
        trials[ROW] = {"budget_seconds": budget, "condition": hc[0].id, **found}
        if ADJOINT in rows:
            budget = float(budget_override or sens_np.trial_budget(problem, n_p, ADJOINT))
            sens_sbml._progress(f"{ADJOINT}: trial run of one condition (budget {budget:g} s)")
            err, found = isolated_trial(sens_np._one_condition_trial(rows[ADJOINT], 0, True),
                                        budget, workdir / "isolated" / ADJOINT)
            trials[ADJOINT] = {"budget_seconds": budget, "condition": hc[0].id, **found}
            if err is not None:
                errors[ADJOINT] = err[:400]
                trials[ADJOINT]["error"] = err[:400]
                del rows[ADJOINT]

        live = [r for r in ROWS if r in rows]
        calls: dict[str, list[list[float]]] = {name: [] for name in live}
        cpu_calls: dict[str, list[list[float]]] = {name: [] for name in live}
        shard_seconds: list[list[list[float]]] = []
        llh_spreads: list[float] = []

        def evaluate(name: str) -> tuple[np.ndarray, float]:
            row = rows[name]
            state = row.start()
            secs, cpu = [], []
            for c in range(n_cond):
                ws, cs = time.perf_counter(), time.process_time()
                row.condition(state, c)
                secs.append(time.perf_counter() - ws)
                here = time.process_time() - cs
                cpu.append(here + (state["cpu"][-1] if name == ROW else 0.0))
            out = row.finish(state)
            calls[name].append(secs)
            cpu_calls[name].append(cpu)
            if name == ROW:
                shard_seconds.append(state["shard_seconds"])
                llh_spreads.append(state["llh_spread"])
            return out

        first_seconds: dict[str, float] = {}
        gradients: dict[str, np.ndarray] = {}
        llh: dict[str, float] = {}
        for name in list(live):
            sens_sbml._progress(f"{name}: first evaluation")
            try:
                ts = time.perf_counter()
                gradients[name], llh[name] = evaluate(name)
                first_seconds[name] = time.perf_counter() - ts
            except Exception as exc:  # noqa: BLE001
                if name == ROW:
                    raise
                errors[name] = _error(exc)
                live.remove(name)
                del calls[name], cpu_calls[name]
        sens_sbml._progress(f"interleaved timing of {', '.join(live)}")
        runs = {name: (lambda name=name: evaluate(name)) for name in live}
        captures = {name: (lambda out: np.asarray(out[0], dtype=float)[None, :]) for name in live}
        reps = round_robin_interleaved(runs, captures=captures, **sens.TIMING_PROTOCOL)
        outputs = {name: reps["engines"][name].pop("outputs") for name in live}
        repro = {name: reproducibility(gradients[name][None, :], outputs[name], sens.REPRO_TOL)
                 for name in live}
        if ADJOINT in live:
            rows[ADJOINT].shared.check_plist()
        # Each shard's engine as it ran: its last evaluation's solver counters among them
        # (the job's cold-built engine never ran).
        shard_configs = pool.ask("config", timeout=CONFIG_SECONDS)
        shard_builds = [float(a["build_seconds"]) for a in pool.ready]
        shard_cpus_used = [a["cpu"] for a in pool.ready]
    finally:
        if pool is not None:
            pool.close()

    skip = 1 + int(reps["warmup_rounds"])  # the first evaluation, then the warm-ups
    summed = sens_np.sum_of_medians({name: np.array(calls[name][skip:]) for name in live})
    core = sens_np.sum_of_medians({name: np.array(cpu_calls[name][skip:]) for name in live})
    times_ = absolute_time_stats({name: reps["engines"][name]["seconds"] for name in live})
    # The group's components against the adjoint's components of the same parameters.
    agreement = ({ADJOINT: group_agreement(gradients[ROW], gradients[ADJOINT], idx,
                                           arm["scales"])}
                 if ADJOINT in live else {})
    roles = {name: _role(name, count) for name in live}
    # The cold build's figures from the job's engine; how it ran from the first shard's.
    ran = {k: shard_configs[0][k] for k in RUN_KEYS if k in shard_configs[0]}
    bngsim_cfg = {**cold, **ran, "ran_in": "the group's first shard",
                  "trial": trials.get(ROW)}
    references = ({ADJOINT: {**rows[ADJOINT].config(), "trial": trials.get(ADJOINT)}}
                  if ADJOINT in live else {})
    measurements: dict[str, Any] = {
        **info,
        "parameters": {"n": n_p, "of": len(prep["params"]), "names": arm["params"],
                       "seed": int(problem.protocol_for(CAPABILITY)["np_sweep"]["seed"]),
                       "drawn": "the first n of the sensitivity set ranked by sha256 of "
                                "'<seed>:<name>' (sens_sbml.sampled)"},
        "sweep": {
            "arm": sens_np.ARM, "sharded": True, "n_p": n_p, "timing": "rounds",
            "conditions": [c.id for c in hc], "of_conditions": arm["n_all_conditions"],
            "condition_seed": sens_np.condition_seed(problem),
            "times": [float(t) for t in arm["grid"]],
            "objective": objective,
            "shards": {
                "cores": cores, "node_cpus": node_cpus, "group": group, "groups": groups,
                "first": first_shard, "count": count, "sizes": sizes,
                "all_sizes": all_sizes, "names": names,
                "cpus_available": len(cpus), "pinned": bool(pin), "cpus": shard_cpus_used,
                "sockets": [None if c is None else cpu_socket(c) for c in shard_cpus_used],
                "cold_build": "the group's first shard's engine, built in the job's "
                              "process (the pre-sim) and freed before the shards were "
                              "forked; every shard built its own from the warm cache",
                "build_seconds": shard_builds,
                "parallel_build_seconds": parallel_build,
                "configs": shard_configs,
                # Each sharded evaluation's per-condition seconds of every shard.
                "per_condition_shard_seconds": shard_seconds,
                "llh_spread": max(llh_spreads) if llh_spreads else None,
            },
            # The evaluations before the measured rounds: the first, then the warm-ups.
            "rounds_skipped": skip,
            "sum_of_condition_medians": summed,
            "core_seconds": core,
            "core_seconds_note": "per condition, the CPU time of every process that "
                                 "computed the row (each shard's for the sharded row, the "
                                 "job's for the adjoint), summed; then the sum over the "
                                 "conditions of per-condition medians",
            "per_condition_seconds": {name: calls[name] for name in live},
            "per_condition_core_seconds": {name: cpu_calls[name] for name in live},
            "agreement": agreement,
            # The sharded row's gradient: the group's components, in the order of
            # ``shards.names``; the adjoint's: the whole subset's, in the order of
            # ``parameters.names``. Linear scale.
            "gradients": {name: [float(v) for v in gradients[name]] for name in live},
            "llh": llh,
            "trials": trials,
            "prepare_seconds": prepare_seconds,
            "coverage": sens_np.COVERAGE,
            "peak_memory": "the largest resident set of any one process, the job's or a "
                           "shard's, recorded by the worker: not the node's use. The "
                           "shards are forked from the job and share its pages until "
                           "they write them, and each resident set counts the shared "
                           "pages, so the node's use is less than the shards' count "
                           "times that",
            "row_seconds_note": "a condition goes to every shard at once and the next one "
                                "when the last shard has answered, so the sharded row's "
                                "time is the sum over the conditions of the slowest "
                                "shard's: shards that ran their conditions without waiting "
                                "would take the largest of their own sums "
                                "(shards.per_condition_shard_seconds), no more",
        },
        "bngsim": bngsim_cfg,
        "configurations": {},
        "references": references,
        "engine_roles": roles,
        "first_solve": first_solves(first_seconds, reps, roles),
        "reproducibility": repro,
        "times": times_,
        "repetitions": reps,
    }
    reproducible = all(r["passed"] for r in repro.values())
    rec: dict[str, Any] = {"outcome": "PASS" if reproducible else "NOT_REPRODUCIBLE",
                           "measurements": measurements}
    for name, err in errors.items():
        rec[f"{name}_error"] = err
    return rec


# --------------------------------------------------------------------------- #
# Report (through sens_np.report_fields and sens_np.report_lines)
# --------------------------------------------------------------------------- #
def report_fields(m: dict[str, Any]) -> dict[str, Any]:
    """What gather keeps of a group's record: its group, its sharded row's measured
    rounds (per condition, seconds and core-seconds), the adjoint's time and measured
    rounds (per condition, seconds), and the agreement."""
    sweep = m.get("sweep") or {}
    shards = sweep.get("shards") or {}
    skip = int(sweep.get("rounds_skipped") or 0)
    per = sweep.get("per_condition_seconds") or {}
    per_core = sweep.get("per_condition_core_seconds") or {}
    summed = sweep.get("sum_of_condition_medians") or {}
    adj = summed.get(ADJOINT) or {}
    return {"shard": {
        "n_p": sweep.get("n_p"), "cores": shards.get("cores"), "group": shards.get("group"),
        "groups": shards.get("groups"), "sizes": shards.get("all_sizes") or [],
        "rounds": (per.get(ROW) or [])[skip:], "core_rounds": (per_core.get(ROW) or [])[skip:],
        "adjoint": {"seconds": adj.get("seconds"), "ci": (adj.get("ci_low"), adj.get("ci_high")),
                    "core_seconds": ((sweep.get("core_seconds") or {}).get(ADJOINT) or {})
                    .get("seconds"),
                    "rounds": (per.get(ADJOINT) or [])[skip:]},
        "agreement": ((sweep.get("agreement") or {}).get(ADJOINT) or {}).get(
            "max_rel_difference"),
    }}


def combine(rounds: list[Any]) -> np.ndarray:
    """The wall-clock seconds of every group at once, from each group's measured rounds
    (``(rounds, conditions)`` seconds): in each round and condition, the slowest group's.
    The groups ran on nodes of their own and share nothing, so pairing their rounds in
    order is as good as any pairing; the rounds beyond the fewest any group has are
    left out."""
    arrays = [np.asarray(r, dtype=float) for r in rounds]
    if not arrays or any(a.ndim != 2 or a.shape[0] == 0 for a in arrays):
        raise ValueError("every group needs at least one round of per-condition seconds")
    if len({a.shape[1] for a in arrays}) != 1:
        raise ValueError("the groups timed different numbers of conditions")
    n = min(a.shape[0] for a in arrays)
    return np.max(np.stack([a[:n] for a in arrays]), axis=0)


def combined(groups: list[dict[str, Any]]) -> dict[str, Any]:
    """A core count's numbers from its groups' ``report_fields``: the sharded wall-clock
    time (``combine``, then the sweep's statistic), its core-seconds (the groups' summed,
    round by round), the adjoint's seconds (each group timed it on its own node: the
    median of theirs, and their range), and the worst agreement.

    Also both rows with the conditions in parallel as well, one core per condition
    (``parallel``): every shard of every condition on a core of its own (the core count
    times the conditions), its time in a round the slowest condition's of the combined
    round, and the adjoint on one core per condition, its time in a round its slowest
    condition's; each the median over the rounds. Derived, not run that way: each core
    then runs one shard's condition, at the load the groups ran under (a node's group of
    shards busy at once)."""
    n = min(len(g["rounds"]) for g in groups)
    both = combine([g["rounds"] for g in groups])
    wall = sens_np.sum_of_medians({"wall": both})["wall"]
    across = sens_np.sum_of_medians({"wall": both.max(axis=1, keepdims=True)})["wall"]
    adj_across = [float(np.median(np.asarray(g["adjoint"]["rounds"], dtype=float).max(axis=1)))
                  for g in groups if g["adjoint"].get("rounds")]
    core = sens_np.sum_of_medians({"core": np.sum(
        [np.asarray(g["core_rounds"], dtype=float)[:n] for g in groups], axis=0)})["core"]
    adj = [g["adjoint"]["seconds"] for g in groups if g["adjoint"]["seconds"] is not None]
    adj_core = [g["adjoint"]["core_seconds"] for g in groups
                if g["adjoint"]["core_seconds"] is not None]
    agree = [g["agreement"] for g in groups if g["agreement"] is not None]
    # A group whose adjoint was dropped (its trial or first evaluation failed) still
    # passes: the adjoint's figures and the agreement are then the other groups', and
    # these counts say how many.
    return {"wall": wall, "core_seconds": core["seconds"], "rounds": n,
            "groups": len(groups), "adjoint_groups": len(adj),
            "agreement_groups": len(agree),
            "parallel": {"wall": across,
                         "adjoint": float(np.median(adj_across)) if adj_across else None},
            "adjoint": float(np.median(adj)) if adj else None,
            "adjoint_range": (min(adj), max(adj)) if adj else None,
            "adjoint_core_seconds": float(np.median(adj_core)) if adj_core else None,
            "agreement": max(agree) if agree else None}


def _ratio(a: Any, b: Any) -> str:
    return f"{a / b:.3g}" if a and b else ""


def report_lines(rows: list[dict[str, Any]]) -> list[str]:
    """The sharded table: per problem, point and core count, once every group has passed,
    the sharded row's wall-clock seconds (``combined``) beside the adjoint's, their
    ratio, the core-seconds, and the agreement; a core count with a group missing says
    which, and one whose groups timed different numbers of conditions says so. When a
    group's adjoint was dropped, the adjoint's time and the agreement say how many groups
    they cover; the ratio, the adjoint's core-seconds and its time with the conditions in
    parallel are taken over the same groups, unmarked."""
    shown = [r for r in rows if r.get("shard") and r.get("outcome") == "PASS"]
    if not shown:
        return []
    lines = ["", "Sharded forward gradient against AMICI's adjoint (issue #67, time-course "
             "arm; one shard of the parameters per core, at most node_cpus shards a node, "
             "each node's group a job of its own; seconds over the arm's conditions, sum "
             "of per-condition medians [95% interval], the sharded row's the slowest "
             "group's in each round and condition; the adjoint's the median of the "
             "groups' own timings; core-seconds the CPU time of every process of the row; "
             "agreement as the largest semi-scaled difference over the largest component, "
             "the worst group's. With the conditions in parallel as well, derived from the "
             "same rounds: one core per shard and condition, a round's time its slowest "
             "condition's; the adjoint on one core per condition, likewise; medians over "
             "the rounds):"]
    for problem in sorted({r["problem"] for r in shown}):
        mine = [r for r in shown if r["problem"] == problem]
        lines += ["", f"{problem}:", "",
                  f"| N_p | cores | nodes | parameters a shard | {ROW} (s) | {ADJOINT} (s) "
                  f"| wall ratio | {ROW} core-s | {ADJOINT} core-s | {ADJOINT} vs {ROW} "
                  "| conditions in parallel: cores | sharded (s) | adjoint cores | adjoint (s) "
                  "| current |",
                  "|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
        for n_p, cores in sorted({(r["shard"]["n_p"], r["shard"]["cores"]) for r in mine}):
            groups = sorted((r for r in mine if (r["shard"]["n_p"], r["shard"]["cores"])
                             == (n_p, cores)), key=lambda r: r["shard"]["group"])
            want = groups[0]["shard"]["groups"]
            have = {r["shard"]["group"] for r in groups}
            sizes = groups[0]["shard"]["sizes"]
            per = (f"{min(sizes)}" + (f"-{max(sizes)}" if max(sizes) != min(sizes) else "")
                   if sizes else "")
            missing = sorted(set(range(1, want + 1)) - have)
            if missing:
                lines.append(f"| {n_p} | {cores} | {want} | {per} | groups "
                             f"{', '.join(map(str, missing))} of {want} not passed | "
                             "| | | | | | | | | |")
                continue
            # A group re-run after the arm's conditions changed, beside one not yet
            # re-run: their rounds cannot be combined.
            counts = sorted({len(r["shard"]["rounds"][0]) if r["shard"]["rounds"] else 0
                             for r in groups})
            if len(counts) > 1:
                lines.append(f"| {n_p} | {cores} | {want} | {per} | groups timed different "
                             f"numbers of conditions ({', '.join(map(str, counts))}) | "
                             "| | | | | | | | | |")
                continue
            c = combined([r["shard"] for r in groups])
            w = c["wall"]
            n_cond = len(groups[0]["shard"]["rounds"][0]) if groups[0]["shard"]["rounds"] else 0
            par = c["parallel"]
            adj = (f"{c['adjoint']:.4g}" if c["adjoint"] is not None else "")
            if c["adjoint_range"] and c["adjoint_groups"] > 1:
                adj += f" ({c['adjoint_range'][0]:.4g}-{c['adjoint_range'][1]:.4g})"
            agreement = "" if c["agreement"] is None else f"{c['agreement']:.1e}"
            # The adjoint's time and the agreement say when they leave a group out (the
            # ratio, the adjoint's core-seconds and its parallel time do not).
            if adj and c["adjoint_groups"] < c["groups"]:
                adj += f" [{c['adjoint_groups']} of {c['groups']} groups]"
            if agreement and c["agreement_groups"] < c["groups"]:
                agreement += f" [{c['agreement_groups']} of {c['groups']} groups]"
            lines.append("| " + " | ".join([
                str(n_p), str(cores), str(want), per,
                sens_np._cell(w["seconds"], (w["ci_low"], w["ci_high"])), adj,
                _ratio(w["seconds"], c["adjoint"]),
                f"{c['core_seconds']:.4g}",
                "" if c["adjoint_core_seconds"] is None else f"{c['adjoint_core_seconds']:.4g}",
                agreement,
                str(cores * n_cond), f"{par['wall']['seconds']:.4g}", str(n_cond),
                "" if par["adjoint"] is None else f"{par['adjoint']:.4g}",
                "yes" if all(r.get("current") for r in groups) else "no"]) + " |")
    lines.append("\n(The wall ratio is the sharded row's over the adjoint's: above 1, the "
                 "sharded gradient takes longer.)")
    return lines
