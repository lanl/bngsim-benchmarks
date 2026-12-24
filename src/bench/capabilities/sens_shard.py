"""BNGsim parameter sharding for forward sensitivities on one ``.net``.

``Simulator.compute_all_sensitivities`` splits the parameter columns into chunks,
integrates each chunk on a clone of the model, and stitches the partial tensors
back into one ``(time, species, parameter)`` tensor. This capability measures that
path against the two references that bracket it:

- **serial** -- the ordinary coupled forward-sensitivity solve
  (``Simulator(sensitivity_params=...)``), the correctness oracle and the serial
  timing baseline;
- **base** -- the same ODE solve with no sensitivities, the floor sharding cannot
  go below, because every chunk integrates the state trajectory again.

For each requested shard count the job records the actual BNGsim configuration
(``chunk_size``, ``n_chunks``, ``n_workers``), the stitched tensor's agreement with
the serial tensor under the sensitivity column verdict (``bench.sensitivity``),
wall time and process CPU time. CPU time is measured with ``time.process_time``
around the same call, so it includes every worker thread and exposes the base
integration each shard repeats. A shard count whose stitched tensor does not
reproduce the serial tensor is a DIFF, never a timing point.

Only a single measured phase from the network's initial state can be sharded:
``compute_all_sensitivities`` has no parameter-set/species-reset protocol and does
not carry sensitivities across a phase boundary. The six eligible ``sens-net``
members are the suite; the four multi-phase members are excluded by the spec
validator (``specs._validate_sens_shard_protocol``). The study is BNGsim-only:
neither AMICI nor COPASI exposes an equivalent partition of one forward solve.

Timing runs on a whole node (``Job.whole_node``): the runner does not pin it to
one CPU, and no other job runs beside it. The worker grid is fixed at 1..6, not
taken from ``os.cpu_count()``, so two machines measure the same configurations.
"""

from __future__ import annotations

import math
import time
from pathlib import Path
from typing import Any

import numpy as np

from .. import netfile
from ..jobs import CORRECTNESS, TIMING, Job
from ..specs import Problem
from ..timing import absolute_time_stats, round_robin_interleaved
from . import sens
from ._common import budget_expired, engine_role, progress, run_isolated
from .pair_sens import bngsim_refused

CAPABILITY = "sens_shard"
HARNESS_VERSION = "1"
ENGINES = "bngsim-shard"
MAX_SHARDS = 6
TIMING_PROTOCOL = dict(sens.TIMING_PROTOCOL)
REPRO_TOL = sens.REPRO_TOL
VERDICT = sens.VERDICT
# A sharded timing runs only where every stitched tensor reproduced the serial one.
TIMED_AFTER = ("PASS",)


def shard_plan(n_params: int, max_shards: int = MAX_SHARDS) -> list[dict[str, Any]]:
    """The distinct BNGsim configurations for requested shard counts 1..N.

    ``chunk_size = ceil(n_params / requested)`` and BNGsim then makes
    ``ceil(n_params / chunk_size)`` chunks, which can be fewer than requested
    (11 parameters at requested 4 and 5 both give chunk size 3 and 4 chunks).
    Each distinct ``(chunk_size, n_chunks)`` is measured once; every requested
    count that maps to it is kept as an alias, and ``n_workers`` is the actual
    chunk count so no worker sits idle.
    """
    if n_params < 1:
        raise ValueError("a sharding plan needs at least one parameter")
    out: list[dict[str, Any]] = []
    seen: dict[tuple[int, int], dict[str, Any]] = {}
    for requested in range(1, min(max_shards, n_params) + 1):
        chunk_size = math.ceil(n_params / requested)
        n_chunks = math.ceil(n_params / chunk_size)
        key = (chunk_size, n_chunks)
        if key in seen:
            seen[key]["requested_workers"].append(requested)
            continue
        point = {"requested_workers": [requested], "chunk_size": chunk_size,
                 "n_chunks": n_chunks, "n_workers": n_chunks}
        seen[key] = point
        out.append(point)
    return out


def settings(problem: Problem) -> list[str]:
    """The sensitivity settings this problem shards (``auto`` and, where the
    fitted set is another selection, ``fitted``)."""
    return sens.settings(problem)


def _protocol(problem: Problem, setting: str) -> dict[str, Any]:
    return sens.protocol(problem, setting)


def jobs(problem: Problem) -> list[Job]:
    if problem.source.get("format") != "bngl" or "sens" not in problem.capabilities:
        return []
    proto = problem.protocol_for("sens")
    if proto.get("phases"):
        return []
    out: list[Job] = []
    max_shards = int(problem.protocol_for(CAPABILITY).get("max_shards", MAX_SHARDS))
    for setting in settings(problem):
        protocol = _protocol(problem, setting)
        base = {
            "harness": f"{CAPABILITY}/{HARNESS_VERSION}/sens/{sens.HARNESS_VERSION}",
            "source_sha256": problem.source["sha256"],
            "protocol": protocol,
            "setting": {"sensitivity_method": "staggered", "codegen": "auto",
                        "linear_solver": "auto"},
            "shard": {"requested_workers": list(range(1, max_shards + 1)),
                      "chunk_rule": "ceil(N_p/requested)",
                      "n_workers_rule": "n_chunks", "deduplicate": True,
                      "serial_reference": "coupled", "baseline": "plain"},
            "fixed_species": netfile.FIXED_SPECIES,
        }
        est_c, est_t = planning_seconds(problem, setting)
        correctness = Job(
            CAPABILITY, problem.id, ENGINES, setting, CORRECTNESS,
            definition={**base, "verdict": VERDICT},
            est_seconds=est_c,
            timeout_seconds=max(1800.0, 4.0 * est_c),
        )
        timing = Job(
            CAPABILITY, problem.id, ENGINES, setting, TIMING,
            definition={**base, "timing": TIMING_PROTOCOL,
                        "timing_check": sens.REPRO_CHECK_VERSION},
            est_seconds=est_t,
            timeout_seconds=max(1800.0, 4.0 * est_t),
            requires=correctness.id,
            requires_outcomes=TIMED_AFTER,
            whole_node=True,
        )
        out += [correctness, timing]
    return out


def planning_seconds(problem: Problem, setting: str = sens.DEFAULT_SETTING) -> tuple[float, float]:
    """Rough estimates. The coupled solve is the expensive part on the large
    members; the shard points repeat it, and timing repeats every point."""
    per = sens.engine_seconds(problem, setting)
    serial = per.get("bngsim", 10.0)
    n = max(1, sens.parameter_count(problem, setting))
    points = len(shard_plan(n))
    correctness = 30.0 + serial * (1 + points) + per.get("bngsim_simultaneous", serial)
    timing = 60.0 + 2 * serial + (TIMING_PROTOCOL["warmup_rounds"] + 3) * serial * (
        2 + points)
    return correctness, timing


# --------------------------------------------------------------------------- #
# Engines
# --------------------------------------------------------------------------- #
class ShardedSens:
    """One ``compute_all_sensitivities`` configuration on one loaded model."""

    def __init__(self, net: Path, proto: dict[str, Any], params: list[str], *,
                 chunk_size: int, n_workers: int, sensitivity_method: str = "staggered"):
        import bngsim

        self.proto, self.params = proto, list(params)
        self.chunk_size, self.n_workers = int(chunk_size), int(n_workers)
        self.method = sensitivity_method
        t0 = time.perf_counter()
        self.model = bngsim.Model.from_net(str(net))
        self.load_seconds = time.perf_counter() - t0
        t1 = time.perf_counter()
        self.sim = bngsim.Simulator(self.model, method="ode",
                                    sensitivity_method=sensitivity_method,
                                    codegen=None)
        self.codegen_seconds = time.perf_counter() - t1
        self.atol = bngsim.ExactAtol(float(proto["atol"]))
        self.stats: dict[str, Any] = {}

    def run(self):
        self.model.reset()
        result = self.sim.compute_all_sensitivities(
            t_span=(0.0, float(self.proto["t_end"])),
            n_points=int(self.proto["n_steps"]) + 1,
            params=self.params,
            chunk_size=self.chunk_size,
            n_workers=self.n_workers,
            rtol=float(self.proto["rtol"]),
            atol=self.atol,
        )
        self.stats = dict(getattr(result, "solver_stats", None) or {})
        return result

    def tensors(self, result) -> tuple[np.ndarray, np.ndarray]:
        names = [str(p) for p in getattr(result, "sensitivity_params", [])]
        if names != self.params:
            raise RuntimeError(
                f"bngsim returned sensitivities for {names[:5]}..., not the "
                f"{len(self.params)} parameters asked for")
        S = np.asarray(result.sensitivities, dtype=float)
        X = np.asarray(result.species, dtype=float)
        want = (int(self.proto["n_steps"]) + 1, len(self.model.species_names),
                len(self.params))
        if S.shape != want:
            raise RuntimeError(f"stitched tensor has shape {S.shape}, expected {want}")
        if not np.all(np.isfinite(S)):
            raise RuntimeError("the stitched sensitivity tensor has non-finite values")
        return S, X

    def config(self) -> dict[str, Any]:
        return {"sensitivity_method": self.method,
                "codegen_backend": getattr(self.sim, "codegen_backend", None),
                "codegen_cache_hit": getattr(self.sim, "codegen_cache_hit", None),
                "load_seconds": self.load_seconds,
                "codegen_seconds": self.codegen_seconds,
                "solver_stats": self.stats}


def _prepare(problem: Problem, ctx: dict[str, Any], setting: str) -> dict[str, Any]:
    prep = sens._prepare(problem, ctx, setting)
    if not prep["schedule"]["plain"]:
        raise ValueError("parameter sharding needs one measured phase from the "
                         "network's initial state (compute_all_sensitivities has no "
                         "phase protocol)")
    return prep


# The serial and plain solves hold atol exactly, as the shards do (``ShardedSens``), so
# all three solve at one tolerance; sens-net's own solves take bngsim's float.
def _serial(prep: dict[str, Any]):
    eng = sens.BngsimSens(prep["net"], prep["proto"], prep["params"],
                          schedule=prep["schedule"], exact_atol=True)
    raw = eng.run()
    S, X = eng.tensors(raw)
    return eng, sens.pack(S, X)


def _base(prep: dict[str, Any]):
    eng = sens.BngsimPlain(prep["net"], prep["proto"], schedule=prep["schedule"],
                           exact_atol=True)
    raw = eng.run()
    return eng, np.asarray(eng.trajectory(raw), dtype=float)


def _shard(prep: dict[str, Any], point: dict[str, Any]):
    eng = ShardedSens(prep["net"], prep["proto"], prep["params"],
                      chunk_size=point["chunk_size"], n_workers=point["n_workers"])
    raw = eng.run()
    S, X = eng.tensors(raw)
    return eng, sens.pack(S, X)


def _cold_serial(prep: dict[str, Any]):
    def fn(stage):
        t0 = time.perf_counter()
        stage("load + codegen (coupled sensitivity RHS)")
        eng, packed = _serial(prep)
        stage("first coupled solve")
        return packed, {**eng.config(), "cold_seconds": time.perf_counter() - t0}
    return fn


def _cold_base(prep: dict[str, Any]):
    def fn(stage):
        t0 = time.perf_counter()
        stage("load + codegen (plain)")
        eng, X = _base(prep)
        stage("first plain solve")
        return X, {**eng.config(), "cold_seconds": time.perf_counter() - t0}
    return fn


def _cold_shard(prep: dict[str, Any], point: dict[str, Any]):
    def fn(stage):
        t0 = time.perf_counter()
        stage(f"load (shard {point['n_chunks']} x {point['chunk_size']})")
        eng, packed = _shard(prep, point)
        stage("first sharded solve")
        return packed, {**eng.config(), "shard": dict(point),
                        "cold_seconds": time.perf_counter() - t0}
    return fn


def _run(prep: dict[str, Any], packed: np.ndarray) -> sens._Run:
    S, X = sens.unpack(packed, len(prep["params"]))
    return sens._Run(prep, S[0], X, np.ones(len(prep["params"]), bool))


def _verdict(prep: dict[str, Any], got: np.ndarray, ref: np.ndarray) -> dict[str, Any]:
    a, b = _run(prep, got), _run(prep, ref)
    summary = sens._summary(sens._judge(a, b, float(prep["proto"]["atol"])), prep, a, b)
    return summary


def _classify(error: str | None) -> str:
    if not error:
        return "EXCEPTION"
    if budget_expired(error):
        return "TIMEOUT"
    if bngsim_refused(error) or "UNSUPPORTED" in error.split(":")[:2]:
        return "UNSUPPORTED"
    return "EXCEPTION"


# --------------------------------------------------------------------------- #
# Correctness
# --------------------------------------------------------------------------- #
def _max_shards(job, problem: Problem | None) -> int:
    if problem is not None:
        return int(problem.protocol_for(CAPABILITY).get("max_shards", MAX_SHARDS))
    requested = ((getattr(job, "definition", None) or {}).get("shard") or {}).get(
        "requested_workers") or []
    return max(requested) if requested else MAX_SHARDS


def run_correctness(job: Job, problem: Problem, ctx: dict[str, Any]) -> dict[str, Any]:
    try:
        prep = _prepare(problem, ctx, job.setting)
    except Exception as exc:  # noqa: BLE001 - bad test input
        return {"outcome": "BAD_TEST", "error": f"{type(exc).__name__}: {exc}"}
    info = prep["info"]
    workdir = Path(ctx["workdir"])
    budget = float(ctx.get("engine_budget_seconds") or 1800.0)
    info["engine_budget_seconds"] = budget

    def isolated(name: str, fn) -> dict[str, Any]:
        progress(CAPABILITY, f"{name}: start (budget {budget:g} s)")
        out = run_isolated(fn, budget, workdir / "isolated" / name)
        progress(CAPABILITY, f"{name}: {out.get('error') or 'done'} after {out['seconds']:.1f} s")
        return out

    serial = isolated("serial", _cold_serial(prep))
    if "error" in serial:
        return {"outcome": _classify(serial["error"]), "bngsim_error": serial["error"],
                "measurements": info}
    info["bngsim"] = serial["config"]
    info["serial"] = serial["config"]
    ref = serial["trajectory"]
    points = shard_plan(len(prep["params"]), _max_shards(job, problem))
    info["shard_plan"] = points
    verdicts: dict[str, Any] = {}
    errors: dict[str, str] = {}
    configs: dict[str, Any] = {}
    for point in points:
        name = f"shard_{point['n_chunks']}"
        out = isolated(name, _cold_shard(prep, point))
        if "error" in out:
            errors[name] = out["error"]
            continue
        configs[name] = out["config"]
        verdicts[name] = _verdict(prep, out["trajectory"], ref)
        verdicts[name]["shard"] = dict(point)
    info["shards"] = configs
    info["shard_verdicts"] = verdicts
    info["parameters"] = dict(info.get("parameters") or {})
    info["parameters"]["shard_plan"] = points
    rec: dict[str, Any] = {"outcome": "PASS", "verdicts": verdicts,
                           "measurements": info}
    for name, err in errors.items():
        rec[f"{name}_error"] = err
    if errors:
        rec["outcome"] = _classify(next(iter(errors.values())))
    elif any(not v.get("passed") for v in verdicts.values()):
        rec["outcome"] = "DIFF"
    return rec


# --------------------------------------------------------------------------- #
# Timing
# --------------------------------------------------------------------------- #
def _stats(seconds: list[float]) -> dict[str, float]:
    """Median/CI, tolerating a zero CPU reading on a very fast model."""
    try:
        return absolute_time_stats({"x": seconds})["x"]
    except ValueError:
        med = float(np.median(np.asarray(seconds, dtype=float)))
        return {"median_seconds": med, "ci_low": med, "ci_high": med,
                "confidence": 0.95, "rounds": len(seconds)}


def run_timing(job: Job, problem: Problem, ctx: dict[str, Any]) -> dict[str, Any]:
    try:
        prep = _prepare(problem, ctx, job.setting)
    except Exception as exc:  # noqa: BLE001
        return {"outcome": "BAD_TEST", "error": f"{type(exc).__name__}: {exc}"}
    info = prep["info"]
    workdir = Path(ctx["workdir"])
    budget = float(ctx.get("engine_budget_seconds") or 1800.0)
    points = shard_plan(len(prep["params"]), _max_shards(job, problem))

    # Cold builds and first solves. The anchors are the first solve's outputs;
    # every kept repetition is checked against them below.
    serial_engine, serial_packed = _serial(prep)
    serial_S, serial_X = sens.unpack(serial_packed, len(prep["params"]))
    serial_anchor = (serial_S[0], serial_X)
    base_engine, base_X = _base(prep)
    shard_engines: dict[str, ShardedSens] = {}
    shard_anchors: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    for point in points:
        name = f"shard_{point['n_chunks']}"
        eng = ShardedSens(prep["net"], prep["proto"], prep["params"],
                          chunk_size=point["chunk_size"],
                          n_workers=point["n_workers"])
        raw = eng.run()
        S, X = eng.tensors(raw)
        shard_engines[name] = eng
        shard_anchors[name] = (S, X)

    serial_run = sens._Run(prep, serial_anchor[0], serial_anchor[1],
                           np.ones(len(prep["params"]), bool))
    shard_runs = {name: sens._Run(prep, S, X, np.ones(len(prep["params"]), bool))
                  for name, (S, X) in shard_anchors.items()}

    def check_serial(result) -> dict[str, Any]:
        S, X = serial_engine.tensors(result)
        got = sens._Run(prep, S, X, np.ones(len(prep["params"]), bool))
        c = sens._judge(got, serial_run, float(prep["proto"]["atol"]))
        return {"passed": bool(c.passed),
                "max_error": float(c.summary(sens._output_names(prep), prep["params"],
                                             sens.times(prep["proto"]),
                                             n_species=len(prep["species_names"]))["max_error"]),
                "trajectory": sens.trajectory_error(X, serial_anchor[1],
                                                     float(prep["proto"]["atol"]))}

    def check_base(result) -> dict[str, Any]:
        X = np.asarray(base_engine.trajectory(result), dtype=float)
        return {"passed": bool(sens.trajectory_error(X, base_X,
                                                     float(prep["proto"]["atol"])) <= REPRO_TOL),
                "trajectory": sens.trajectory_error(X, base_X,
                                                     float(prep["proto"]["atol"]))}

    def check_shard(name: str):
        def check(result) -> dict[str, Any]:
            eng = shard_engines[name]
            S, X = eng.tensors(result)
            got = sens._Run(prep, S, X, np.ones(len(prep["params"]), bool))
            c = sens._judge(got, shard_runs[name], float(prep["proto"]["atol"]))
            return {"passed": bool(c.passed),
                    "max_error": float(c.summary(
                        sens._output_names(prep), prep["params"],
                        sens.times(prep["proto"]),
                        n_species=len(prep["species_names"]))["max_error"]),
                    "trajectory": sens.trajectory_error(X, shard_anchors[name][1],
                                                         float(prep["proto"]["atol"]))}
        return check

    runs = {"serial": serial_engine.run, "base": base_engine.run}
    captures = {"serial": check_serial, "base": check_base}
    for name, eng in shard_engines.items():
        runs[name] = eng.run
        captures[name] = check_shard(name)

    # CPU time is process-wide, so it includes the shard threads. The wrapper
    # records one CPU delta per call, warm-up rounds included, in call order.
    cpu: dict[str, list[float]] = {name: [] for name in runs}

    def timed(name, fn):
        def call():
            c0 = time.process_time()
            try:
                return fn()
            finally:
                cpu[name].append(time.process_time() - c0)
        return call

    timed_runs = {name: timed(name, fn) for name, fn in runs.items()}
    reps = round_robin_interleaved(timed_runs, captures=captures,
                                   **job.definition["timing"])
    warmup = int(job.definition["timing"].get("warmup_rounds", 1))
    wall = {name: reps["engines"][name]["seconds"] for name in runs}
    cpu_measured = {name: vals[warmup:] for name, vals in cpu.items()}
    if any(len(v) != len(wall[name]) for name, v in cpu_measured.items()):
        return {"outcome": "EXCEPTION",
                "error": "CPU/wall repetition counts differ; the timing is not usable"}
    times = {name: _stats(wall[name]) for name in runs}
    cpu_times = {name: _stats(cpu_measured[name]) for name in runs}
    for name in runs:
        times[name].update({
            "cpu_median_seconds": cpu_times[name]["median_seconds"],
            "cpu_ci_low": cpu_times[name]["ci_low"],
            "cpu_ci_high": cpu_times[name]["ci_high"],
        })
    repro = {}
    for name in runs:
        checks = reps["engines"][name].get("outputs", [])
        repro[name] = {"passed": bool(checks) and all(c["passed"] for c in checks),
                       "checks": checks}
    reproducible = all(r["passed"] for r in repro.values())
    serial_s = times["serial"]["median_seconds"]
    base_s = times["base"]["median_seconds"]
    shard_rows = []
    for point in points:
        name = f"shard_{point['n_chunks']}"
        shard_rows.append({**point, "wall_s": times[name]["median_seconds"],
                           "cpu_s": cpu_times[name]["median_seconds"],
                           "wall_ci_low": times[name]["ci_low"],
                           "wall_ci_high": times[name]["ci_high"],
                           "cpu_ci_low": cpu_times[name]["ci_low"],
                           "cpu_ci_high": cpu_times[name]["ci_high"]})
    best = min(shard_rows, key=lambda r: r["wall_s"])
    info.update({
        "parameters": {**(info.get("parameters") or {}), "shard_plan": points},
        "shard_plan": points,
        "serial": serial_engine.config(),
        "base": base_engine.config(),
        "shards": {name: eng.config() for name, eng in shard_engines.items()},
        "serial_coupled_s": serial_s,
        "base_solve_s": base_s,
        "band_s": serial_s - base_s,
        "shard_points": shard_rows,
        "best": best,
        "speedup_vs_serial": serial_s / best["wall_s"] if best["wall_s"] > 0 else None,
        "one_shard_wall_s": next((r["wall_s"] for r in shard_rows
                                   if r["n_chunks"] == 1), None),
    })
    return {"outcome": "PASS" if reproducible else "NOT_REPRODUCIBLE",
            "measurements": {**info,
                             "engine_roles": {name: engine_role(name) for name in runs},
                             "times": times,
                             "cpu_times": cpu_times,
                             "reproducibility": repro,
                             "repetitions": {"rounds": reps["rounds"],
                                             "warmup_rounds": reps["warmup_rounds"],
                                             "wall": wall,
                                             "cpu": cpu_measured}}}


def run(job: Job, problem: Problem, ctx: dict[str, Any]) -> dict[str, Any]:
    if job.kind == CORRECTNESS:
        return run_correctness(job, problem, ctx)
    if job.kind == TIMING:
        return run_timing(job, problem, ctx)
    return {"outcome": "BAD_TEST", "error": f"unknown job kind {job.kind!r}"}


def report_fields(kind: str, m: dict[str, Any]) -> dict[str, Any]:
    """The sharding measurements a report row carries (JSON, not only CSV)."""
    if kind == CORRECTNESS:
        return {"shard_plan": m.get("shard_plan"),
                "shards": {name: {"passed": v.get("passed"),
                                   "max_error": v.get("max_error"),
                                   "trajectory_max_err_over_peak":
                                       v.get("trajectory_max_err_over_peak"),
                                   "shard": v.get("shard")}
                           for name, v in (m.get("shard_verdicts") or {}).items()}}
    return {k: m.get(k) for k in ("serial_coupled_s", "base_solve_s", "band_s",
                                  "shard_points", "best", "speedup_vs_serial",
                                  "one_shard_wall_s", "cpu_times")}


def report_lines(kind: str, rows: list[dict[str, Any]]) -> list[str]:
    """A compact sharding table for ``reports/summary.md``."""
    if kind != TIMING:
        return []
    out = ["", "### Parameter sharding", "",
           "Wall and CPU are medians over the interleaved rounds; `serial` is the "
           "coupled solve, `base` the same solve without sensitivities. `best` is "
           "the shard configuration with the lowest wall time.", "",
           "| problem | setting | serial s | base s | band s | best chunks | best wall s | CPU s | speedup |",
           "|---|---|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        best = r.get("best") or {}
        out.append(
            f"| {r.get('problem')} | {r.get('setting')} | "
            f"{_f(r.get('serial_coupled_s'))} | {_f(r.get('base_solve_s'))} | "
            f"{_f(r.get('band_s'))} | {best.get('n_chunks', '')} | "
            f"{_f(best.get('wall_s'))} | {_f(best.get('cpu_s'))} | "
            f"{_f(r.get('speedup_vs_serial'))} |")
    return out


def _f(v) -> str:
    return "" if not isinstance(v, (int, float)) else f"{v:.4g}"


__all__ = ["CAPABILITY", "HARNESS_VERSION", "ENGINES", "MAX_SHARDS", "VERDICT",
           "TIMING_PROTOCOL", "shard_plan", "jobs", "run", "run_correctness",
           "run_timing", "report_fields", "report_lines"]