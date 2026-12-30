"""A sweep's parameter series: BNGsim and one other engine solving the same model again
and again, its parameters changed before every solve, as a fit or a scan does.

The ODE sweeps (``pair_ode``) time a warm solve of the model as it is written. A fit
never repeats a solve: it sets new parameter values, and with them often new initial
amounts, and solves once. The scan sweeps (``scipy-scan-net``,
``scipy-bngsim-rhs-scan-net``; ``bench.sweeps``) time that. Everything a comparison of
two ODE engines needs is ``pair_ode``'s: the model's preparation, the engines, the
verdict, the arbitration of a DIFF, the timing protocol.

**The series** (``sweeps.SCAN_SERIES``, part of a job's definition) is the network as
written, then seeded draws. A draw multiplies every parameter it varies by its own ``factor ** u``,
``u`` uniform in [-1, 1]: each between half and twice its written value. The parameters
varied are those the ``.net`` writes as a number other than zero and that some reaction
rate or initial amount depends on, except where BNGsim says its value is already folded
into the network (``Model.frozen_params``: a compartment's size, which BNG2.pl writes
into the rates as a number, so no engine that reads the ``.net`` can change it). A
network with none is NOT_APPLICABLE. Both engines get the same values. The output is at
most ``sweeps.SCAN_MAX_INTERVALS`` intervals of the model's time course: data to fit are
few.

**Correctness.** Each engine loads the network once, in its own forked child, and solves
the whole series in order. A solve that fails, or runs past an equal share of the
engine's budget, costs that parameter set and not the rest. The two engines are then
compared at each parameter set with the ODE gate, one verdict a set. In this order:

- BNGsim gave no answer where the other engine did: BNGsim's failure, by
  ``_common.pair_outcome`` (EXCEPTION, TIMEOUT, UNSUPPORTED);
- the two disagree at some set: DIFF, arbitrated (``pair_ode.arbitrate``) at the worst
  set, on the network with that set's values written in it. Where the arbiters refute
  the other engine there, the next worst is arbitrated, and so on: REFERENCE_FAILED
  where they refute it at every one, DIFF at the first where they do not;
- the other engine gave no answer where BNGsim did: REFERENCE_FAILED;
- PASS. A set neither engine solved is counted (``series.unsolved``) and says nothing
  about either: a model's equations need not have a solution at values its author did
  not choose.

**Timing** runs after a PASS. One repetition is one pass over the series, less the sets
neither engine solved: for each, set the parameters, reset to the initial amounts they
imply, solve, keep the species. ``times`` are a pass's and ``times_per_solve`` those
divided by its number of solves, which is what the reports give. Where a pass would take
the slower engine more than ``PASS_SECONDS``, by the correctness job's own seconds, it
is of the first sets only (``timed_sets``). An engine's first solve is one solve, of the
network as written.
"""

from __future__ import annotations

import json
import random
import signal
import time
from collections.abc import Callable
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np

from .. import netfile
from ..jobs import CORRECTNESS, Job
from ..specs import Problem
from ..timing import absolute_time_stats, round_robin_interleaved
from . import ode, pair_ode
from ._common import bngsim_refused, engine_role, exception_text, first_solves, \
    isolated_trial, pair_outcome, progress, reproducibility, run_isolated, threads

# Bump when this module's computation changes; every result it wrote goes stale (and a
# change of ``pair_ode``'s or ``ode``'s, whose versions are in the definition too).
HARNESS_VERSION = "1"
# The share of an engine's budget its solves may use in the correctness job, divided
# equally among them; the rest is for its load.
SOLVE_SHARE = 0.9
# The most a timed pass should take the slower engine, and the fewest sets in one.
PASS_SECONDS = 20.0
MIN_TIMED_SETS = 3
# The rows of each trajectory a timing job keeps to check that every pass reproduces the
# first: every trajectory of every pass would not fit in memory.
KEPT_ROWS = 11


def _tag(msg: str) -> None:
    progress("pair_scan", msg)


def jobs(problem: Problem, sweep) -> list[Job]:
    """``pair_ode``'s two jobs, with this module's version in their definitions and the
    time a series takes. The series is in the protocol (``sweeps._protocol``)."""
    out = []
    for job in pair_ode.jobs(problem, sweep):
        # A solve is a small part of the ODE estimate and most of this one.
        est = 2.0 * job.est_seconds
        out.append(replace(
            job, est_seconds=est,
            definition={**job.definition,
                        "harness": f"pair_scan/{HARNESS_VERSION}/{job.definition['harness']}"},
            timeout_seconds=max(job.timeout_seconds, 4.0 * est,
                                0.0 if job.kind == CORRECTNESS else 2.0 * 3600)))
    return out


# --------------------------------------------------------------------------- #
# The series
# --------------------------------------------------------------------------- #
def varied(net: Path) -> dict[str, float]:
    """The parameters the series varies in a network, with their written values."""
    import bngsim

    st = netfile.structure(net.read_text(encoding="utf-8"))
    matters = st.reaching_rates() | st.reaching_initial()
    frozen = set(getattr(bngsim.Model.from_net(str(net)), "frozen_params", ()) or ())
    return {name: value for name, value in st.primary().items()
            if value != 0 and name in matters and name not in frozen}


def series(written: dict[str, float], problem_id: str, rule: dict[str, Any]
           ) -> list[dict[str, float]]:
    """The series' parameter sets: the written values, then the draws. Python's own
    generator, whose sequence for a seed does not change with its version."""
    rng = random.Random(f"{rule['seed']}/{problem_id}")
    factor = float(rule["factor"])
    return [dict(written)] + [
        {name: value * factor ** rng.uniform(-1.0, 1.0) for name, value in written.items()}
        for _ in range(int(rule["sets"]) - 1)]


def _prepare(problem: Problem, ctx: dict[str, Any], sweep
             ) -> tuple[dict[str, Any], list[dict[str, float]], dict[str, str]]:
    """The prepared network, the series, and why the other engine does not apply (by
    its name; empty where it does)."""
    prep = pair_ode.prepare(problem, ctx)
    written = varied(prep["net"])
    rule = prep["proto"]["series"]
    prep["info"]["series"] = {**rule, "parameters": list(written)}
    # Read by the engine whose equations the harness writes (``scipy_ode.SciPyODE``).
    prep["proto"] = {**prep["proto"], "vary": list(written)}
    why = pair_ode._not_applicable(prep, ctx, sweep)
    if not written:
        why = {sweep.pair: "the network has no parameter to vary: none written as a number "
                           "other than zero reaches a reaction rate or an initial amount"}
    return prep, series(written, problem.id, rule), why


# --------------------------------------------------------------------------- #
# The engines
# --------------------------------------------------------------------------- #
class BngsimScan(ode.BngsimODE):
    """One loaded BNGsim model whose parameters are set before each solve."""

    def set_parameters(self, values: dict[str, float]) -> None:
        self.model.set_params(values)
        self.model.reset()  # to the initial amounts these values imply


@contextmanager
def _alarm(seconds: float):
    """Raise in this process once ``seconds`` are up: SciPy's solvers have no time limit,
    and call back into Python at every evaluation, where the alarm is heard."""
    def ring(*_):
        raise TimeoutError(f"TIMEOUT: no result within the {seconds:.3g} s for one "
                           "parameter set")

    before = signal.signal(signal.SIGALRM, ring)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0.0)
        signal.signal(signal.SIGALRM, before)


def _limited(engine, seconds: float):
    """One solve of ``engine`` at the values it holds, for at most ``seconds``."""
    if not isinstance(engine, BngsimScan):
        with _alarm(seconds):
            return engine.run()
    import bngsim

    try:
        return engine.run(timeout=seconds)
    except bngsim.SimulationTimeout as exc:
        raise TimeoutError(f"TIMEOUT: {exc}") from exc


def _builders(prep: dict[str, Any], pair: str, workdir: Path, timeout: float
              ) -> dict[str, Callable[[], Any]]:
    return {"bngsim": lambda: BngsimScan(prep["net"], prep["proto"]),
            pair: lambda: ode._build_reference(pair, prep, sparse=False,
                                               out_prefix=workdir / pair, timeout=timeout)}


def _config(engine, result) -> dict[str, Any]:
    return engine.config(result) if isinstance(engine, BngsimScan) else engine.config()


def _solve_series(name: str, build: Callable[[], Any], sets: list[dict[str, float]],
                  limit: float, shape: tuple[int, int]):
    """What an engine's forked child runs: the trajectories stacked (not a number where
    a set was not solved) and, in its config, each set's error and seconds."""
    def fn(stage):
        stage(ode.BUILD_STAGE.get(name, "build"))
        engine = build()
        out = np.full((len(sets), *shape), np.nan)
        config: dict[str, Any] = {}
        errors: list[str | None] = []
        seconds: list[float] = []
        for k, values in enumerate(sets):
            stage(f"parameter set {k} of {len(sets)}")
            t0 = time.perf_counter()
            try:
                engine.set_parameters(values)
                result = _limited(engine, limit)
                states = engine.trajectory(result)
                if not np.isfinite(states).all():
                    raise RuntimeError("its states are not finite numbers")
                out[k] = states
                errors.append(None)
                config = config or _config(engine, result)
            except Exception as exc:  # noqa: BLE001 - this set's, not the series'
                errors.append(exception_text(exc, 300) + f" (parameter set {k})")
            seconds.append(time.perf_counter() - t0)
        return out, {**config, "set_errors": errors, "set_seconds": seconds}
    return fn


# --------------------------------------------------------------------------- #
# Correctness
# --------------------------------------------------------------------------- #
def _score(verdict: dict[str, Any]) -> tuple[bool, float]:
    """For the worst of several verdicts: a failed one first, then the per-species
    check's own score."""
    worst = (verdict.get("species_check") or {}).get("worst") or {}
    return not verdict.get("passed"), float(worst.get("score") or 0.0)


def judge_series(judge, bn: np.ndarray | None, ref: np.ndarray | None,
                 bn_errors: list[str | None], ref_errors: list[str | None]
                 ) -> dict[str, Any]:
    """The two engines at each parameter set: which sets both, one or neither solved,
    each compared set's verdict, and what decides the outcome (``bngsim_error``,
    ``other_error``, ``passed``: ``pair_outcome``'s arguments)."""
    n = len(bn_errors)
    both = [k for k in range(n) if bn_errors[k] is None and ref_errors[k] is None]
    bn_alone = [k for k in range(n) if bn_errors[k] is None and ref_errors[k] is not None]
    ref_alone = [k for k in range(n) if bn_errors[k] is not None and ref_errors[k] is None]
    unsolved = [k for k in range(n) if bn_errors[k] is not None and ref_errors[k] is not None]
    verdicts = {k: judge.verdict(bn[k], ref[k]) for k in both}
    order = sorted(verdicts, key=lambda k: _score(verdicts[k]), reverse=True)
    differ = [k for k in order if not verdicts[k].get("passed")]
    bn_error = other_error = passed = None
    if ref_alone:
        bn_error = bn_errors[ref_alone[0]]
    elif not both and not bn_alone:
        bn_error, other_error = bn_errors[0], ref_errors[0]
    elif differ:
        passed = False
    elif bn_alone:
        other_error = ref_errors[bn_alone[0]]
    else:
        passed = True
    return {"solved": both, "bngsim_alone": bn_alone, "other_alone": ref_alone,
            "unsolved": unsolved, "verdicts": verdicts, "order": order, "differ": differ,
            "bngsim_error": bn_error, "other_error": other_error, "passed": passed}


def run_correctness(job: Job, problem: Problem, ctx: dict[str, Any], sweep) -> dict[str, Any]:
    try:
        prep, sets, not_applicable = _prepare(problem, ctx, sweep)
    except Exception as exc:  # noqa: BLE001
        return {"outcome": "BAD_TEST", "error": f"{type(exc).__name__}: {exc}"[:1000]}
    info = prep["info"]
    if not_applicable:
        return {"outcome": "NOT_APPLICABLE", "not_applicable": not_applicable,
                "measurements": info}
    pair, workdir = sweep.pair, Path(ctx["workdir"])
    budget = pair_ode._budget(ctx)
    limit = SOLVE_SHARE * budget / len(sets)
    info["engine_budget_seconds"] = budget
    info["series"]["seconds_per_set"] = limit
    timeout = min(float(ctx["subprocess_timeout"]), budget)
    shape = (len(ode.output_times(prep["proto"])), len(prep["species_names"]))

    def isolated(name: str, fn) -> dict[str, Any]:
        _tag(f"{name}: start (budget {budget:g} s; {threads()} threads)")
        out = run_isolated(fn, budget, workdir / "isolated" / name.replace(" ", "_"))
        _tag(f"{name}: {out.get('error') or 'done'} after {out['seconds']:.1f} s")
        return out

    solved: dict[str, np.ndarray | None] = {}
    errors: dict[str, list[str | None]] = {}
    for name, build in _builders(prep, pair, workdir, timeout).items():
        out = isolated(name, _solve_series(name, build, sets, limit, shape))
        if "error" in out:  # the whole child: a load that failed, a crash, the budget
            solved[name], errors[name] = None, [out["error"]] * len(sets)
            continue
        solved[name], config = out["trajectory"], out["config"]
        errors[name] = config.pop("set_errors")
        info["series"].setdefault("seconds", {})[name] = config.pop("set_seconds")
        if name == "bngsim":
            info["bngsim"] = config
        else:
            info["references"] = {pair: config}

    judge = pair_ode._Judge(prep)
    found = judge_series(judge, solved["bngsim"], solved[pair], errors["bngsim"], errors[pair])
    info["series"].update({k: found[k] for k in ("solved", "bngsim_alone", "other_alone",
                                                 "unsolved", "differ")})
    info["series"]["errors"] = {name: {str(k): e for k, e in enumerate(es) if e}
                                for name, es in errors.items()}
    rec: dict[str, Any] = {
        "outcome": pair_outcome(found["bngsim_error"], found["other_error"], found["passed"],
                                refused=bngsim_refused),
        "measurements": info}
    if found["bngsim_error"]:
        rec["bngsim_error"] = found["bngsim_error"]
    if found["other_error"]:
        rec[f"{pair}_error"] = found["other_error"]
    stored: dict[str, Any] = {
        "parameter_names": np.asarray(list(sets[0]), dtype=str),
        "parameter_values": np.array([list(s.values()) for s in sets], dtype=float)}
    if found["order"]:
        worst = found["order"][0]
        if rec["outcome"] == "DIFF":
            worst, refuted, rec["attribution"], extra = _arbitrate(
                prep, sets, solved["bngsim"], solved[pair], found, sweep, isolated, workdir,
                timeout, judge)
            stored.update(pair_ode._stored(prep, {
                "bngsim": solved["bngsim"][worst], pair: solved[pair][worst], **extra}))
            if refuted:
                rec["outcome"] = "REFERENCE_FAILED"
        rec["verdicts"] = {pair: {**found["verdicts"][worst], "parameter_set": worst,
                                  "sets_compared": len(found["solved"]),
                                  "sets_differing": len(found["differ"])}}
    rec["_trajectories"] = stored
    return rec


def _arbitrate(prep: dict[str, Any], sets: list[dict[str, float]], bn: np.ndarray,
               ref: np.ndarray, found: dict[str, Any], sweep, isolated, workdir: Path,
               timeout: float, judge
               ) -> tuple[int, bool, dict[str, Any], dict[str, np.ndarray]]:
    """``pair_ode``'s arbitration of the sets where the two engines differ, the worst
    first, until one where the arbiters do not refute the other engine: that set,
    whether every set was refuted, its attribution and its trajectories."""
    verdicts, pair = found["verdicts"], sweep.pair
    for k in found["differ"]:
        at = _at(prep, sets[k], workdir / f"set_{k}")
        attribution, extra = pair_ode.arbitrate(
            at, bn[k], ref[k], sweep, lambda name, fn, k=k: isolated(f"set {k} {name}", fn),
            at["net"].parent, timeout, judge)
        attribution["parameter_set"] = k
        refuted = pair_ode.refute_pair({pair: verdicts[k]}, pair, bn[k], ref[k], extra,
                                       prep["info"], attribution, at)
        if not refuted:
            break
    return k, refuted, attribution, extra


def _at(prep: dict[str, Any], values: dict[str, float], where: Path) -> dict[str, Any]:
    """The prepared network with one parameter set's values written in it, for engines
    that read a file: the arbiters, and both sides' re-runs."""
    from ._common import export_sbml

    where.mkdir(parents=True, exist_ok=True)
    net = where / "model.net"
    net.write_text(netfile.with_parameters(prep["net"].read_text(encoding="utf-8"), values),
                   encoding="utf-8")
    sbml, names, name_to_id = export_sbml(net, where / "model.xml")
    if names != prep["species_names"]:
        raise RuntimeError("the network with other parameter values has other species")
    proto = {k: v for k, v in prep["proto"].items() if k not in ("vary", "series")}
    return {**prep, "net": net, "sbml": sbml, "name_to_id": name_to_id, "proto": proto}


# --------------------------------------------------------------------------- #
# Timing
# --------------------------------------------------------------------------- #
def timed_sets(solved: list[int], seconds: dict[str, list[float]]) -> list[int]:
    """The parameter sets of a timed pass: those both engines solved, in order, as many
    as take the slower engine ``PASS_SECONDS`` (never fewer than ``MIN_TIMED_SETS``)."""
    out: list[int] = []
    spent = dict.fromkeys(seconds, 0.0)
    for k in solved:
        for name in spent:
            spent[name] += seconds[name][k]
        if len(out) >= MIN_TIMED_SETS and max(spent.values(), default=0.0) > PASS_SECONDS:
            break
        out.append(k)
    return out


def _correctness_series(job: Job, ctx: dict[str, Any]) -> dict[str, Any]:
    """What this timing job's correctness job found of the series."""
    from ..results import result_path

    rec = json.loads(result_path(ctx["results_dir"], job.requires).read_text(encoding="utf-8"))
    return rec["measurements"]["series"]


def one_pass(engine, sets: list[dict[str, float]]) -> list[np.ndarray]:
    """The timed unit: every set in turn, its species kept. BNGsim's are copied out of
    its result, a buffer the next solve may overwrite; SciPy returns a new array."""
    copied = isinstance(engine, BngsimScan)
    out = []
    for values in sets:
        engine.set_parameters(values)
        result = engine.run()
        out.append(np.array(result.species) if copied else result)
    return out


def _kept(engine, states: list[np.ndarray]) -> np.ndarray:
    """A pass's trajectories, checked (a SciPy solve that is not finite is refused) and
    thinned to ``KEPT_ROWS`` rows each, side by side: one row a time, one column a
    species of a set, so each is judged against its own peak."""
    if not isinstance(engine, BngsimScan):
        states = [engine.trajectory(s) for s in states]
    rows = np.unique(np.linspace(0, len(states[0]) - 1, KEPT_ROWS).round().astype(int))
    return np.hstack([s[rows] for s in states])


def run_timing(job: Job, problem: Problem, ctx: dict[str, Any], sweep) -> dict[str, Any]:
    try:
        prep, sets, not_applicable = _prepare(problem, ctx, sweep)
    except Exception as exc:  # noqa: BLE001
        return {"outcome": "BAD_TEST", "error": f"{type(exc).__name__}: {exc}"[:1000]}
    info = prep["info"]
    if not_applicable:
        return {"outcome": "NOT_APPLICABLE", "not_applicable": not_applicable,
                "measurements": info}
    pair, workdir = sweep.pair, Path(ctx["workdir"])
    timeout = float(ctx["subprocess_timeout"])
    found = _correctness_series(job, ctx)
    use = timed_sets(found["solved"], found["seconds"])
    info["series"].update({"solved": found["solved"], "timed": use})
    points = [sets[k] for k in use]
    builders = _builders(prep, pair, workdir, timeout)

    engines: dict[str, Any] = {}
    first_seconds: dict[str, float] = {}
    rec: dict[str, Any] = {}

    def build(name: str) -> None:
        """Build an engine and time its first solve apart (of the network as written, or
        of the first set both engines solved)."""
        t0 = time.perf_counter()
        engine = builders[name]()
        built = time.perf_counter() - t0
        t0 = time.perf_counter()
        engine.set_parameters(points[0])
        result = engine.run()
        first_seconds[name] = time.perf_counter() - t0
        config = {**_config(engine, result), "build_seconds": built}
        if name == "bngsim":
            info["bngsim"] = config
        else:
            info["references"] = {pair: config}
        engines[name] = engine

    build("bngsim")

    # The other engine's trial, in a forked child, as in the ODE sweeps: a crash or a
    # hang costs only it. One solve: the correctness job ran them all.
    def trial():
        engine = builders[pair]()
        _kept(engine, one_pass(engine, points[:1]))

    err, _ = isolated_trial(trial, pair_ode._budget(ctx), workdir / "isolated" / pair)
    if err is not None:
        rec[f"{pair}_error"] = err[:400]
    else:
        try:
            build(pair)
        except Exception as exc:  # noqa: BLE001
            rec[f"{pair}_error"] = f"{type(exc).__name__}: {exc}"[:400]

    _tag(f"interleaved timing of {', '.join(engines)}, {len(points)} solves a pass")
    reps = round_robin_interleaved(
        {n: (lambda e=e: one_pass(e, points)) for n, e in engines.items()},
        captures={n: (lambda states, e=e: _kept(e, states)) for n, e in engines.items()},
        **job.definition["timing"])
    kept = {n: reps["engines"][n].pop("outputs") for n in engines}
    repro = {n: reproducibility(out[0], out[1:], pair_ode.REPRO_TOL)
             for n, out in kept.items()}
    seconds = {n: reps["engines"][n]["seconds"] for n in engines}
    presim = {"bngsim": pair_ode.presim(info["bngsim"])}
    if pair in engines:
        presim[pair] = pair_ode.presim(info["references"][pair])
    roles = {n: engine_role(n) for n in engines}
    rec.update({
        "outcome": "PASS" if all(r["passed"] for r in repro.values()) else "NOT_REPRODUCIBLE",
        "measurements": {**info, "engine_roles": roles,
                         "first_solve": first_solves(first_seconds, reps, roles),
                         "repetitions": reps, "reproducibility": repro,
                         "solves_per_pass": len(points),
                         "times": absolute_time_stats(seconds),
                         "times_per_solve": absolute_time_stats(
                             {n: [t / len(points) for t in ts] for n, ts in seconds.items()}),
                         "presim": presim},
    })
    return rec


def run(job: Job, problem: Problem, ctx: dict[str, Any], sweep) -> dict[str, Any]:
    if job.kind == CORRECTNESS:
        return run_correctness(job, problem, ctx, sweep)
    return run_timing(job, problem, ctx, sweep)
