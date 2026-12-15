"""The cost of a log-likelihood gradient against the number of parameters differentiated
(issue #67): BNGsim's forward sensitivities beside AMICI's forward and adjoint
gradients, on a PEtab problem (the sens capability's SBML path, ``sens_sbml``).

**What is swept.** A PEtab problem whose sens protocol holds an ``np_sweep`` gets one
timing job per point of ``np_sweep.points``: setting ``course-np=<N_p>``, engines
``bngsim-vs-amici``. At a point the sensitivity set is cut to ``N_p`` of its
parameters, drawn by ``sens_sbml.sampled`` with ``np_sweep.seed``, so the subsets nest
and a point at the set's size is the whole set. The other parameters stay at their
nominal values and are not differentiated. The points are opt-in (``Job.opt_in``): a
run of every job, or of the problem's id, leaves them out, and a pattern with
``course-np=`` names them (``course-np=10/`` one point; ``course-np=10`` would also
match 100 and 1000). Each requires the problem's auto correctness job: submitted with
it, the points named together pack with it as one Slurm unit; once its result is
current, each point packs on its own (``bench.slurm.units``).

**The time-course arm** (``ARM``). ``np_sweep.course.conditions`` simulation
conditions, drawn by ``sampled`` with the seed of the protocol's ``sample`` (so they lie
inside the verdict's sample, and are the same at every point). Each is integrated from
t = 0 from its own initial state (a pre-equilibrated condition is refused) to a grid of
output times log-spaced from ``times.first`` to ``times.last``, ``per_decade`` points a
decade: the same grid for every condition and row. On Froehlich_CellSystems2018, whose
measurements are all at t = inf, the arm reads the approach to the steady state, not the
steady state the auto jobs solve for.

**The objective** is decision D7's (``sens.synthetic_likelihood``), on the problem's own
observables. At each condition, for each observable a measurement row of the condition
names, one synthetic row per grid time: data ``GRADIENT_DATA_FACTOR`` times BNGsim's
nominal value of the observable (from a plain BNGsim run), noise scale
``GRADIENT_SIGMA_FRACTION`` of the observable's peak at the condition on its
transformation's scale, floored at ``SIGMA_FLOOR_ATOLS`` atols, and held fixed (its
derivative zero). The observable's transformation and noise distribution are the
observables table's, its observable and noise parameters the condition's own
measurement rows' (a condition whose rows of one observable give it different ones is
refused). The objective is the same at every point.

**Rows** (``ROWS``), each the gradient of that log-likelihood over the subset, computed
inside the timed call, as a fit pays for it:

- ``bngsim_gradient``: BNGsim's forward sensitivities (staggered corrector) on the grid,
  then the observables, their sensitivities and the likelihood by the harness
  (``bench.petab_problem.OutputModel``, the steps ``sens_sbml`` checks BNGsim's
  likelihood with);
- ``bngsim_simultaneous_gradient``: the same with the simultaneous corrector;
- ``amici_gradient``: AMICI's forward sensitivities, on the model AMICI's PEtab importer
  built for the problem (``sens_sbml.AmiciPetab``), through ExpDatas the arm makes from
  that importer's: its parameter mapping, then the grid, the synthetic data and noise
  scales, and ``plist`` set last to the subset (``simulate_petab`` would map ``plist``
  back to every estimated parameter), run by ``run_simulation`` one condition at a time,
  reporting the likelihood and its gradient only; the gradient is put back on a linear
  parameter scale;
- ``amici_adjoint``: the same ExpDatas, AMICI's adjoint sensitivities.

BNGsim's output step (the harness's Python, per row) is inside its timed call, and its
seconds are also recorded apart (``output_step_seconds``).

**Timing.** Every row's engine is built first, cold, in the job's own process (the
pre-sim the record reports), then each row gets a trial of one condition in a forked
child that holds the built engine and only runs (``isolated_trial``), under
``trial_budget``: a row whose trial fails is dropped and recorded, the rest are timed. A
failed trial of ``bngsim_gradient``, the row the others are compared with, fails the
job. Then, at ``N_p <= ROUNDS_MAX_NP``, each row's first evaluation (every condition),
and the timing protocol (``sens.TIMING_PROTOCOL``) round-robin over the rows; above it,
each condition once per row (``TIMED_ONCE``), the rows condition by condition, so each
condition's rows are adjacent in time, BNGsim's first evaluation after its build the
timed one. Each row's time is the sum over the conditions of its per-condition median
(at one evaluation, its per-condition seconds), the same statistic at every point; its
95% interval resamples whole rounds and forms that sum in each resample. The whole
problem's cost is derived from it.

**Recorded** beside the times: the per-condition seconds of every evaluation, each row's
pre-sim, counters and first evaluation, the agreement of each row's gradient with
``bngsim_gradient``'s (``sens.gradient_agreement``), each row's repetitions checked on its
gradient (``reproducibility``), and what the problem's correctness job does not cover
here (``COVERAGE``).

**Sharded points.** An ``np_sweep.shard`` block adds points of their own
(``course-shard-np=<N_p>``, ``sens_np_shard``): the same subset, arm and objective, with
BNGsim's forward gradient split by parameter over the CPUs of one node, beside AMICI's
adjoint.
"""

from __future__ import annotations

import copy
import dataclasses
import hashlib
import math
import time
from pathlib import Path
from typing import Any

import numpy as np

from .. import env
from ..jobs import CORRECTNESS, TIMING, Job
from ..petab_problem import PetabError, Row
from ..specs import Problem
from ..timing import absolute_time_stats, round_robin_interleaved
from . import sens, sens_sbml
from ._common import (amici_solver_settings, amici_solver_stats, first_solves, isolated_trial,
                      reproducibility, require_finite_amici)

CAPABILITY = sens.CAPABILITY
# Bump when the sweep's computation changes: every point goes stale.
SWEEP_VERSION = "1"
ARM = "time_course"
SETTING_PREFIX = "course-np="
ENGINES = "bngsim-vs-amici"
ROWS = ("bngsim_gradient", "bngsim_simultaneous_gradient", "amici_gradient", "amici_adjoint")
REFERENCE_ROW = "bngsim_gradient"
BNGSIM_ROWS = {"bngsim_gradient": "staggered", "bngsim_simultaneous_gradient": "simultaneous"}
# The synthetic objective's noise-scale floor, in atols (as sens.synthetic_likelihood's).
SIGMA_FLOOR_ATOLS = 100.0
# A point above this many parameters is timed once per condition (TIMED_ONCE): on
# Froehlich one evaluation of the four rows at N_p = 4,088 takes some 9 h.
ROUNDS_MAX_NP = 1000
TIMED_ONCE = {"evaluations": 1, "order": "condition by condition, every row"}
TIMED_ONCE_NOTE = ("Each condition was run once per row, the rows condition by condition, "
                   "BNGsim's first evaluation after its build the timed one, AMICI's after a "
                   "one-condition trial in a forked child: no rounds, so no interval, and no "
                   "repetition to check (reproducibility n_reps 0).")
COVERAGE = ("The problem's correctness job checks BNGsim's steady-state sensitivities, not its "
            "time-course ones, nor the simultaneous corrector; on this arm the agreement of the "
            "four gradients and the small-problem test of the sweep are what check them.")
N_BOOT = 2000


# --------------------------------------------------------------------------- #
# Jobs and keys
# --------------------------------------------------------------------------- #
def sweep_spec(problem: Problem) -> dict[str, Any] | None:
    """The problem's ``protocol.sens.np_sweep``, or None."""
    if problem.source.get("format") != "sbml":
        return None
    return problem.protocol_for(CAPABILITY).get("np_sweep") or None


def setting(n_p: int) -> str:
    return f"{SETTING_PREFIX}{int(n_p)}"


def is_sweep_setting(value: str | None) -> bool:
    return str(value or "").startswith(SETTING_PREFIX)


def n_p_of(value: str) -> int:
    if not is_sweep_setting(value):
        raise ValueError(f"not a sweep setting: {value!r}")
    return int(value[len(SETTING_PREFIX):])


def timed_once(n_p: int) -> bool:
    return n_p > ROUNDS_MAX_NP


def condition_seed(problem: Problem) -> int:
    """The seed the arm's conditions are drawn with: the protocol's ``sample``'s, so they
    lie inside the verdict's sample, else the sweep's own."""
    proto = problem.protocol_for(CAPABILITY)
    sample = proto.get("sample") or {}
    return int(sample["seed"]) if "seed" in sample else int(proto["np_sweep"]["seed"])


def subset(names: list[str], n_p: int, seed: int) -> list[str]:
    """``n_p`` of the sensitivity set ``names``, in its own order (``sens_sbml.sampled``:
    nested for one seed, the whole set at its size)."""
    return sens_sbml.sampled(list(names), int(n_p), int(seed))


def grid(times: dict[str, Any]) -> np.ndarray:
    """The arm's output times: ``per_decade`` log-spaced points a decade, from ``first``
    to ``last`` (specs checks that ``last`` falls on the grid)."""
    first, last = float(times["first"]), float(times["last"])
    n = int(round(math.log10(last / first) * int(times["per_decade"]))) + 1
    return np.logspace(math.log10(first), math.log10(last), n)


def definition(problem: Problem, n_p: int) -> dict[str, Any]:
    """What one point computes, and nothing else: no other point's N_p, no setting of the
    auto jobs' references (libRoadRunner, the finite differences), so a change to one
    point or to the auto jobs restales no other point."""
    proto = problem.protocol_for(CAPABILITY)
    sweep = proto["np_sweep"]
    names = subset(proto["parameters"], n_p, sweep["seed"])
    return {
        "harness": f"{CAPABILITY}/{ENGINES}/{sens.HARNESS_VERSION}",
        "sweep": {"version": SWEEP_VERSION, "arm": ARM},
        "input": {"format": "sbml", "harness": sens_sbml.SBML_HARNESS_VERSION},
        "source_sha256": problem.source["sha256"],
        "petab_sha256": {k: v["sha256"] for k, v in sorted(problem.petab.items())},
        "tolerances": {"rtol": float(proto["rtol"]), "atol": float(proto["atol"])},
        # AMICI's step budget, which the AMICI rows' solver reads from the protocol
        # (sens_sbml.AmiciPetab._solver); the auto jobs' keys hold it with the protocol.
        "max_steps": proto.get("max_steps"),
        "parameters": {"n": int(n_p), "of": len(proto["parameters"]),
                       "seed": int(sweep["seed"]),
                       "names_sha256": hashlib.sha256("\n".join(names).encode()).hexdigest()},
        "conditions": {"seed": condition_seed(problem), "k": int(sweep["course"]["conditions"])},
        "times": {k: sweep["course"]["times"][k] for k in ("first", "last", "per_decade")},
        "objective": {"data_factor": sens.GRADIENT_DATA_FACTOR,
                      "sigma_fraction_of_peak": sens.GRADIENT_SIGMA_FRACTION,
                      "sigma_floor_atols": SIGMA_FLOOR_ATOLS},
        "rows": list(ROWS),
        "timing": dict(TIMED_ONCE) if timed_once(n_p) else dict(sens.TIMING_PROTOCOL),
        "timing_check": sens.REPRO_CHECK_VERSION,
        "reference_versions": {"amici": env.amici_version(),
                               "petab": sens_sbml._petab_identity()},
    }


def jobs(problem: Problem) -> list[Job]:
    """One timing job per point, each requiring the problem's auto correctness job, and
    each opt-in: only a pattern with ``course-np=`` selects it (``jobs.select``)."""
    sweep = sweep_spec(problem)
    if not sweep:
        return []
    requires = Job(CAPABILITY, problem.id, sens_sbml.engines_id(), sens_sbml.SETTING,
                   CORRECTNESS).id
    out = []
    for n_p in sweep["points"]:
        est = planning_seconds(problem, n_p)
        out.append(Job(CAPABILITY, problem.id, ENGINES, setting(n_p), TIMING,
                       definition=definition(problem, n_p), est_seconds=est,
                       timeout_seconds=max(sens.MIN_TIMEOUT_SECONDS, sens.TIMEOUT_FACTOR * est),
                       requires=requires, opt_in=SETTING_PREFIX))
    return out


# --------------------------------------------------------------------------- #
# Planning (never part of a key)
# --------------------------------------------------------------------------- #
# Calibrated on Froehlich_CellSystems2018 (2,686 reactions), one CPU: a plain time
# course of a condition took 6.4 s (libRoadRunner, issue #64), some 2.3 times
# sens_sbml's planned course; a forward-sensitivity condition took about 6.4 s + 0.295 s
# per parameter for BNGsim (1,211 s at 4,088) and 6.4 s + 0.219 s per parameter for
# AMICI (800-1,018 s at 4,088). The adjoint is not yet measured there; it is planned at
# three plain courses, whatever N_p.
PLAIN_COURSE_FACTOR = 2.3
PER_PARAMETER = {"bngsim": 0.046, "amici": 0.034}  # of a plain course
ADJOINT_COURSES = 3.0
PREPARE_SECONDS = 120.0


def condition_seconds(problem: Problem, n_p: int) -> dict[str, float]:
    """Each row's planned seconds for one condition."""
    rxn = sens_sbml._shape(problem)[0]
    plain = PLAIN_COURSE_FACTOR * sens_sbml._course_seconds(rxn)
    bngsim = plain * (1.0 + PER_PARAMETER["bngsim"] * n_p)
    return {"bngsim_gradient": bngsim, "bngsim_simultaneous_gradient": bngsim,
            "amici_gradient": plain * (1.0 + PER_PARAMETER["amici"] * n_p),
            "amici_adjoint": plain * ADJOINT_COURSES, "plain": plain}


def planning_seconds(problem: Problem, n_p: int) -> float:
    """One point: its builds (BNGsim twice with the subset and once plain, AMICI's
    compile), the data's plain run, every row's one-condition trial, and its
    evaluations (a first one, the warm-up and the minimum rounds; or one)."""
    sweep = problem.protocol_for(CAPABILITY)["np_sweep"]
    k = int(sweep["course"]["conditions"])
    per = condition_seconds(problem, n_p)
    one = sum(v for name, v in per.items() if name in ROWS)
    build = sens_sbml.engine_build_seconds(problem, n_p)
    builds = 2 * build["bngsim"] + sens_sbml.engine_build_seconds(problem, 0)["bngsim"] \
        + build["amici"]
    evaluations = 1 if timed_once(n_p) else \
        1 + sens.TIMING_PROTOCOL["warmup_rounds"] + sens.TIMING_PROTOCOL["min_rounds"]
    return PREPARE_SECONDS + builds + k * per["plain"] + one + evaluations * k * one


def trial_budget(problem: Problem, n_p: int, row: str) -> float:
    """A row's trial (one condition, its engine already built): 4 times its planned
    run, within the bounds of every other engine budget (``sens.MIN_TIMEOUT_SECONDS``,
    ``sens.ENGINE_BUDGET_CAP_SECONDS``)."""
    return min(sens.ENGINE_BUDGET_CAP_SECONDS,
               max(sens.MIN_TIMEOUT_SECONDS,
                   sens.TIMEOUT_FACTOR * condition_seconds(problem, n_p)[row]))


# --------------------------------------------------------------------------- #
# The time-course arm: the problem it solves
# --------------------------------------------------------------------------- #
def _transformed(values: np.ndarray, transform: str) -> np.ndarray:
    if transform == "log":
        return np.log(values)
    if transform == "log10":
        return np.log10(values)
    return values


def course_arm(prep: dict[str, Any], problem: Problem, n_p: int) -> dict[str, Any]:
    """``prep`` (``sens_sbml.prepare``) cut to the arm: the subset, the arm's conditions
    with the grid as their times, and one synthetic row per (condition, observable it
    measures, grid time), its data and noise scale still to fill (``fill_objective``).
    The engines read it as they read ``prep``."""
    proto = problem.protocol_for(CAPABILITY)
    sweep = proto["np_sweep"]
    pp = prep["petab"]
    ids = [c.id for c in pp.conditions]
    chosen = set(sens_sbml.sampled(ids, int(sweep["course"]["conditions"]),
                                   condition_seed(problem)))
    picked = [k for k, cid in enumerate(ids) if cid in chosen]
    times = grid(sweep["course"]["times"])
    params = subset(prep["params"], n_p, sweep["seed"])
    pos = {p: i for i, p in enumerate(prep["params"])}
    values = prep["values"][[pos[p] for p in params]]

    conditions, rows, rows_of = [], [], []
    for i, k in enumerate(picked):
        cond = pp.conditions[k]
        if cond.preeq:
            raise PetabError(f"condition {cond.id} is pre-equilibrated; the time-course arm "
                             "integrates a condition from its own initial state")
        overrides: dict[str, tuple[list[float], list[float]]] = {}
        for j in prep["cond_rows"][k]:
            row = pp.rows[j]
            got = (list(row.observable_parameters), list(row.noise_parameters))
            if overrides.setdefault(row.observable, got) != got:
                raise PetabError(f"condition {cond.id}: the measurement rows of {row.observable} "
                                 "give it different observable or noise parameters, so the "
                                 "arm has no one value for its synthetic rows")
        mine = []
        for obs, (o_par, n_par) in overrides.items():
            for it, t in enumerate(times):
                mine.append(len(rows))
                rows.append(Row(index=-1, condition=i, time=float(t), time_index=it,
                                observable=obs, measurement=math.nan,
                                observable_parameters=list(o_par),
                                noise_parameters=list(n_par)))
        rows_of.append(mine)
        conditions.append(dataclasses.replace(cond, times=times.copy(), rows=[]))

    arm_pp = copy.copy(pp)
    arm_pp.conditions, arm_pp.rows = conditions, rows
    arm = {**prep,
           "petab": arm_pp, "params": params, "values": values, "scales": np.abs(values),
           "steady": [False] * len(conditions), "all_steady": False,
           "times": [times] * len(conditions), "cond_rows": rows_of, "rows_of": rows_of,
           "picked": picked, "grid": times, "n_all_conditions": len(ids),
           "output_model": arm_pp.output_model(prep["states"], params),
           "plain_output_model": arm_pp.output_model(prep["states"], []),
           "sigma": np.full(len(rows), math.nan)}
    for key in ("verdict", "verdict_rows", "cells", "offsets", "fd_params"):
        arm.pop(key, None)
    arm["sampled_conditions"] = arm["sampled_fd"] = arm["gradient_sampled"] = False
    return arm


def fill_objective(arm: dict[str, Any], nominal: np.ndarray) -> dict[str, Any]:
    """The synthetic data and noise scales, from the nominal observables ``nominal`` (one
    per synthetic row): written into the rows (``measurement``) and ``arm["sigma"]``.
    Returns what the record keeps of them."""
    om = arm["output_model"]
    atol = float(arm["proto"]["atol"])
    rows = arm["petab"].rows
    series: dict[tuple[int, str], list[int]] = {}
    for j, row in enumerate(rows):
        series.setdefault((row.condition, row.observable), []).append(j)
    for (_, obs), js in series.items():
        y = np.asarray(nominal[js], dtype=float)
        if not np.all(np.isfinite(y)):
            raise RuntimeError(f"BNGsim's nominal {obs} is not finite on the grid")
        if om.transform[obs] != "lin" and not np.all(y > 0):
            raise RuntimeError(f"BNGsim's nominal {obs} is not positive on the grid, and its "
                               f"transformation is {om.transform[obs]}")
        peak = float(np.max(np.abs(_transformed(y, om.transform[obs]))))
        sigma = max(sens.GRADIENT_SIGMA_FRACTION * peak, SIGMA_FLOOR_ATOLS * atol)
        for j, v in zip(js, y):
            rows[j].measurement = sens.GRADIENT_DATA_FACTOR * float(v)
            arm["sigma"][j] = sigma
    return {"observables": sorted({obs for _, obs in series}),
            "rows": len(rows), "per_condition": len(arm["grid"]),
            "sigma": {f"{arm['petab'].conditions[c].id}/{obs}": float(arm["sigma"][js[0]])
                      for (c, obs), js in series.items()}}


# --------------------------------------------------------------------------- #
# The rows: start(), condition(state, k), finish(state) -> (gradient, llh)
# --------------------------------------------------------------------------- #
class BngsimRow:
    """BNGsim's gradient of the arm's log-likelihood: each condition's forward
    sensitivities on the grid, then its rows' observables, their sensitivities and the
    likelihood by the harness (``OutputModel``), the noise scales held fixed."""

    def __init__(self, arm: dict[str, Any], method: str):
        self.arm, self.method = arm, method
        self.engine = sens_sbml.BngsimPetab(arm, sensitivity_method=method)
        self.om = arm["output_model"]
        self.output_seconds = 0.0

    def start(self) -> dict[str, Any]:
        eng = self.engine
        eng.preeq, eng.steady, eng.run_stats, eng.steady_stats = [], [], [], []
        self.output_seconds = 0.0
        return {"out": self.om.blank(np.nan), "conditions": []}

    def condition(self, state: dict[str, Any], k: int) -> None:
        eng = self.engine
        x, s = eng.tensor(eng._condition(eng.prep["petab"].conditions[k]))
        t0 = time.perf_counter()
        self.om.evaluate({k: x}, {k: s}, rows=self.arm["rows_of"][k], out=state["out"])
        self.output_seconds += time.perf_counter() - t0
        state["conditions"].append(k)

    def finish(self, state: dict[str, Any]) -> tuple[np.ndarray, float]:
        t0 = time.perf_counter()
        out = state["out"]
        rows = [j for k in state["conditions"] for j in self.arm["rows_of"][k]]
        out["sigma"][rows] = self.arm["sigma"][rows]
        out["ssigma"][rows] = 0.0
        lk = self.om.likelihood(out, rows=rows)
        self.output_seconds += time.perf_counter() - t0
        return np.asarray(lk["gradient"], dtype=float), float(lk["llh"])

    def config(self) -> dict[str, Any]:
        return self.engine.config()


class AmiciArm:
    """AMICI's model of the problem (``sens_sbml.AmiciPetab``: its PEtab importer, from
    the store of compiled models or compiled here), and the arm's ExpDatas: the
    importer's, with its parameter mapping at the nominal values
    (``fill_in_parameters``, as ``simulate_petab`` fills them), then the grid, the
    synthetic data and noise scales, and ``plist`` set last to the subset. Shared by
    the forward and adjoint rows (one build)."""

    def __init__(self, arm: dict[str, Any], workdir: Path):
        from amici.sim.sundials.petab.v1 import fill_in_parameters

        self.arm = arm
        self.petab = sens_sbml.AmiciPetab(arm, workdir)
        self._ss = self.petab._ss
        model = self.petab.model
        problem = self.petab.problem
        nominal = dict(zip(problem.x_ids, problem.get_x_nominal(scaled=True), strict=True))
        free_symbols = self.petab.mapping.free_symbols
        nominal = {k: v for k, v in nominal.items() if k in free_symbols}
        edatas = [self._ss.ExpData(e) for e in self.petab.edatas]
        fill_in_parameters(edatas=edatas, problem_parameters=nominal, scaled_parameters=True,
                           parameter_mapping=self.petab.mapping, amici_model=model)
        free = list(model.get_free_parameter_ids())
        missing = [p for p in arm["params"] if p not in free]
        if missing:
            raise RuntimeError(f"AMICI's PEtab model has no free parameter for {missing[:3]}")
        self.plist = [free.index(p) for p in arm["params"]]
        obs = list(model.get_observable_ids())
        times = [float(t) for t in arm["grid"]]
        rows = arm["petab"].rows
        for i, e in enumerate(edatas):
            data = np.full((len(times), len(obs)), np.nan)
            sigma = np.full((len(times), len(obs)), np.nan)
            for j in arm["rows_of"][i]:
                row = rows[j]
                data[row.time_index, obs.index(row.observable)] = row.measurement
                sigma[row.time_index, obs.index(row.observable)] = arm["sigma"][j]
            e.set_timepoints(times)
            e.set_measurements(data.ravel().tolist())
            e.set_noise_scales(sigma.ravel().tolist())
            e.plist = self.plist
        self.edatas = edatas
        scales = [arm["petab"].scales.get(p, "lin") for p in arm["params"]]
        # sllh is on each parameter's PEtab scale (``pscale`` from the mapping); this
        # puts it back on a linear one (``sens_sbml._unscale``).
        self._unscale = lambda g: sens_sbml._unscale(np.asarray(g, dtype=float),
                                                     arm["values"], scales)

    def check_plist(self) -> None:
        """Each ExpData still differentiates exactly the subset (checked after a run)."""
        for i, e in enumerate(self.edatas):
            got = [int(p) for p in e.plist]
            if got != self.plist:
                raise RuntimeError(f"AMICI's ExpData {i} differentiates {len(got)} parameters, "
                                   f"not the {len(self.plist)} of the subset")


class AmiciRow:
    """AMICI's gradient of the arm's log-likelihood, forward or adjoint: each condition's
    ``run_simulation`` on its ExpData, its ``llh`` and ``sllh`` summed, the gradient put
    back on a linear scale. Timed with likelihood-only reporting; its trial reports in
    full, for its counters. The forward row's config carries the build both rows run
    on; the adjoint's names it, unless ``owns_build`` (no forward row beside it: the
    sharded points, ``sens_np_shard``)."""

    def __init__(self, shared: AmiciArm, adjoint: bool, *, owns_build: bool = False):
        self.shared, self.adjoint = shared, adjoint
        self.owns_build = owns_build
        ss = shared._ss
        self.method = ss.SensitivityMethod.adjoint if adjoint else ss.SensitivityMethod.forward
        self.solver = shared.petab._solver(self.method, full=False)
        self.last: list = []

    def start(self, full: bool = False) -> dict[str, Any]:
        solver = self.shared.petab._solver(self.method, full=True) if full else self.solver
        return {"llh": 0.0, "sllh": np.zeros(len(self.shared.plist)), "rdatas": [],
                "solver": solver}

    def condition(self, state: dict[str, Any], k: int) -> None:
        ss = self.shared._ss
        rd = ss.run_simulation(self.shared.petab.model, state["solver"], self.shared.edatas[k])
        if int(rd.status) != 0:
            cid = self.shared.arm["petab"].conditions[k].id
            raise RuntimeError(f"AMICI simulation failed at condition {cid} "
                               f"(status {int(rd.status)})")
        sllh = np.asarray(rd.sllh, dtype=float)
        if sllh.shape != state["sllh"].shape:
            raise RuntimeError(f"AMICI returned {sllh.size} gradient components, not the "
                               f"{state['sllh'].size} of the subset")
        state["llh"] += float(rd.llh)
        state["sllh"] += sllh
        state["rdatas"].append(rd)

    def finish(self, state: dict[str, Any]) -> tuple[np.ndarray, float]:
        self.last = state["rdatas"]
        # A NaN with a success status (AMICI-dev/AMICI#3513) is AMICI's failure.
        require_finite_amici("llh", state["llh"], where=" of the arm")
        require_finite_amici("sllh", state["sllh"], where=" of the arm")
        return self.shared._unscale(state["sllh"]), float(state["llh"])

    def config(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "integrator": f"CVODES BDF, {'adjoint' if self.adjoint else 'forward'} "
                          "sensitivities, likelihood-only reporting",
            "integrator_settings": amici_solver_settings(self.solver),
            "differentiated": len(self.shared.plist),
            # The counters of the last timed evaluation, where likelihood-only
            # reporting fills them (else None: the trial's are recorded beside them).
            "solver_stats": amici_solver_stats(self.last, backward=self.adjoint)
            if self.last else None,
        }
        if self.adjoint and not self.owns_build:
            out["shared_build"] = "amici_gradient"
        else:
            # The build both rows run on: its import and compile (``amici_cache``).
            am = self.shared.petab
            out.update({"importer": sens_sbml.AMICI_PETAB_IMPORTER, "version": env.amici_version(),
                        "load_seconds": am.load_seconds, **am.build.fields()})
        return out


def _one_condition_trial(row, k: int, amici: bool):
    """A row's trial: condition ``k``, its rows' gradient, finite (``isolated_trial``)."""
    def trial():
        state = row.start(full=True) if amici else row.start()
        row.condition(state, k)
        grad, _ = row.finish(state)
        if not np.all(np.isfinite(grad)):
            raise RuntimeError("a gradient component is not finite")
        found: dict[str, Any] = {"gradient_length": int(grad.size)}
        if amici:
            row.shared.check_plist()
            found["solver_stats"] = amici_solver_stats(state["rdatas"], backward=row.adjoint)
            found["reporting"] = "full"
        return found
    return trial


# --------------------------------------------------------------------------- #
# Timing
# --------------------------------------------------------------------------- #
def sum_of_medians(per_round: dict[str, np.ndarray], *, n_boot: int = N_BOOT,
                   confidence: float = 0.95, seed: int = 0) -> dict[str, dict[str, Any]]:
    """Each row's sum over the conditions of its per-condition median, ``per_round[row]``
    being ``(rounds, conditions)`` seconds, with a bootstrap interval of that sum: whole
    rounds resampled, the same indices for every row (as ``absolute_time_stats``). One
    round gives the sum and no interval."""
    sizes = {a.shape[0] for a in per_round.values()}
    if len(sizes) != 1 or 0 in sizes:
        raise ValueError("every row needs the same, non-zero number of rounds")
    size = sizes.pop()
    lo_q, hi_q = (1 - confidence) / 2, 1 - (1 - confidence) / 2
    idx = np.random.default_rng(seed).integers(0, size, size=(n_boot, size))
    out = {}
    for name, a in per_round.items():
        point = float(np.median(a, axis=0).sum())
        entry: dict[str, Any] = {"seconds": point, "rounds": int(size),
                                 "ci_low": None, "ci_high": None, "confidence": None}
        if size > 1:
            boot = np.median(a[idx], axis=1).sum(axis=1)
            lo, hi = np.quantile(boot, [lo_q, hi_q])
            entry.update(ci_low=float(lo), ci_high=float(hi), confidence=confidence)
        out[name] = entry
    return out


def _role(name: str, once: bool) -> str:
    how = "once per condition" if once else "warm, in-process, round-robin"
    what = {"bngsim_gradient": "BNGsim forward sensitivities (staggered) + the harness's "
                               "likelihood gradient",
            "bngsim_simultaneous_gradient": "BNGsim forward sensitivities (simultaneous) + "
                                            "the harness's likelihood gradient",
            "amici_gradient": "AMICI forward sensitivities, likelihood gradient",
            "amici_adjoint": "AMICI adjoint, likelihood gradient"}[name]
    return f"{how} ({what}; timing only)"


def _error(exc: BaseException) -> str:
    return f"{type(exc).__name__}: {exc}"[:400]


def run(job: Job, problem: Problem, ctx: dict[str, Any]) -> dict[str, Any]:
    if job.kind != TIMING:
        raise ValueError(f"a sweep point is a timing job, not {job.kind!r}")
    n_p = n_p_of(job.setting)
    once = timed_once(n_p)
    workdir = Path(ctx["workdir"])
    t0 = time.perf_counter()
    try:
        prep = sens_sbml.prepare(problem, ctx)
        arm = course_arm(prep, problem, n_p)
    except Exception as exc:  # noqa: BLE001 - a bad test input, a labelled row
        return {"outcome": "BAD_TEST", "error": _error(exc)}
    prepare_seconds = time.perf_counter() - t0
    hc = arm["petab"].conditions
    n_cond = len(hc)
    info = dict(prep["info"])
    info.pop("sample", None)

    # Builds, cold, in this process (each row's pre-sim): BNGsim's first, with the empty
    # compile cache the worker gave this job.
    rows: dict[str, Any] = {}
    errors: dict[str, str] = {}
    for name, method in BNGSIM_ROWS.items():
        sens_sbml._progress(f"{name}: build")
        try:
            rows[name] = BngsimRow(arm, method)
        except Exception as exc:  # noqa: BLE001
            errors[name] = _error(exc)

    # The objective: BNGsim's nominal observables on the grid, from a plain run.
    sens_sbml._progress("objective: plain BNGsim run of the arm's conditions")
    t1 = time.perf_counter()
    plain = sens_sbml.BngsimPetab(arm, sensitivity_method=None)
    X, S = plain.tensors(plain.run())
    nominal = arm["plain_output_model"].evaluate(X, S)["y"]
    objective = fill_objective(arm, nominal)
    objective.update(seconds=time.perf_counter() - t1, engine="BNGsim, no sensitivities",
                     data_factor=sens.GRADIENT_DATA_FACTOR,
                     sigma_fraction_of_peak=sens.GRADIENT_SIGMA_FRACTION,
                     sigma_floor_atols=SIGMA_FLOOR_ATOLS)
    del plain, X, S

    # AMICI's build, after the data its ExpDatas hold.
    sens_sbml._progress("amici: build")
    try:
        shared = AmiciArm(arm, workdir / "amici")
        rows["amici_gradient"] = AmiciRow(shared, adjoint=False)
        rows["amici_adjoint"] = AmiciRow(shared, adjoint=True)
    except Exception as exc:  # noqa: BLE001
        errors["amici_gradient"] = errors["amici_adjoint"] = _error(exc)

    # A trial of one condition per row, in a forked child holding the built engines.
    trials: dict[str, Any] = {}
    budget_override = ctx.get("engine_budget_seconds")
    for name in [r for r in ROWS if r in rows]:
        budget = float(budget_override or trial_budget(problem, n_p, name))
        sens_sbml._progress(f"{name}: trial run of one condition (budget {budget:g} s)")
        err, found = isolated_trial(_one_condition_trial(rows[name], 0, name.startswith("amici")),
                                    budget, workdir / "isolated" / name)
        trials[name] = {"budget_seconds": budget, "condition": hc[0].id, **found}
        if err is not None:
            errors[name] = err[:400]
            trials[name]["error"] = err[:400]
            del rows[name]
    if REFERENCE_ROW not in rows:
        raise RuntimeError(f"{REFERENCE_ROW}, the row the others are compared with, did not "
                           f"run: {errors.get(REFERENCE_ROW)}")

    live = [r for r in ROWS if r in rows]
    calls: dict[str, list[list[float]]] = {name: [] for name in live}
    output_seconds: dict[str, list[float]] = {name: [] for name in live if name in BNGSIM_ROWS}

    def evaluate(name: str) -> tuple[np.ndarray, float]:
        row = rows[name]
        state = row.start()
        secs = []
        for k in range(n_cond):
            ts = time.perf_counter()
            row.condition(state, k)
            secs.append(time.perf_counter() - ts)
        out = row.finish(state)
        calls[name].append(secs)
        if name in output_seconds:
            output_seconds[name].append(row.output_seconds)
        return out

    first_seconds: dict[str, float] = {}
    gradients: dict[str, np.ndarray] = {}
    llh: dict[str, float] = {}
    reps: dict[str, Any] = {}
    repro: dict[str, Any] = {}
    if once:
        sens_sbml._progress(f"timed once: {n_cond} conditions, the rows condition by condition")
        states = {name: rows[name].start() for name in live}
        secs: dict[str, list[float]] = {name: [] for name in live}
        for k in range(n_cond):
            for name in [r for r in live if r in states]:
                try:
                    ts = time.perf_counter()
                    rows[name].condition(states[name], k)
                    secs[name].append(time.perf_counter() - ts)
                except Exception as exc:  # noqa: BLE001 - that row's failure, recorded
                    if name == REFERENCE_ROW:
                        raise
                    errors[name] = _error(exc)
                    del states[name]
        live = [r for r in live if r in states]
        for name in live:
            gradients[name], llh[name] = rows[name].finish(states[name])
            calls[name].append(secs[name])
            if name in output_seconds:
                output_seconds[name].append(rows[name].output_seconds)
            first_seconds[name] = sum(secs[name])
            repro[name] = reproducibility(gradients[name][None, :], [], sens.REPRO_TOL)
        per_round = {name: np.array(calls[name]) for name in live}
    else:
        for name in list(live):
            sens_sbml._progress(f"{name}: first evaluation")
            try:
                ts = time.perf_counter()
                gradients[name], llh[name] = evaluate(name)
                first_seconds[name] = time.perf_counter() - ts
            except Exception as exc:  # noqa: BLE001
                if name == REFERENCE_ROW:
                    raise
                errors[name] = _error(exc)
                live.remove(name)
        sens_sbml._progress(f"interleaved timing of {', '.join(live)}")
        runs = {name: (lambda name=name: evaluate(name)) for name in live}
        captures = {name: (lambda out: np.asarray(out[0], dtype=float)[None, :]) for name in live}
        reps = round_robin_interleaved(runs, captures=captures, **sens.TIMING_PROTOCOL)
        outputs = {name: reps["engines"][name].pop("outputs") for name in live}
        for name in live:
            repro[name] = reproducibility(gradients[name][None, :], outputs[name], sens.REPRO_TOL)
        skip = 1 + int(reps["warmup_rounds"])  # the first evaluation, then the warm-ups
        per_round = {name: np.array(calls[name][skip:]) for name in live}
    for name in [r for r in live if r.startswith("amici")][:1]:
        rows[name].shared.check_plist()

    summed = sum_of_medians(per_round)
    times_ = ({name: {"median_seconds": summed[name]["seconds"], "ci_low": None,
                      "ci_high": None, "confidence": None, "rounds": 1}
               for name in live} if once
              else absolute_time_stats({name: reps["engines"][name]["seconds"] for name in live}))
    factor = arm["n_all_conditions"] / n_cond
    agreement = {name: sens.gradient_agreement(gradients[REFERENCE_ROW], gradients[name],
                                               arm["scales"])
                 for name in live if name != REFERENCE_ROW}
    roles = {name: _role(name, once) for name in live}
    configs = {name: rows[name].config() for name in live}
    references = {name: {**configs[name], "trial": trials.get(name)}
                  for name in live if name.startswith("amici")}
    bngsim_cfg = {name: {**configs[name], "trial": trials.get(name)}
                  for name in live if name in BNGSIM_ROWS}
    reproducible = all(r["passed"] for r in repro.values())
    measurements: dict[str, Any] = {
        **info,
        "parameters": {"n": n_p, "of": len(prep["params"]), "names": arm["params"],
                       "seed": int(problem.protocol_for(CAPABILITY)["np_sweep"]["seed"]),
                       "drawn": "the first n of the sensitivity set ranked by sha256 of "
                                "'<seed>:<name>' (sens_sbml.sampled)"},
        "sweep": {
            "arm": ARM, "n_p": n_p, "timing": "once" if once else "rounds",
            "rounds_max_n_p": ROUNDS_MAX_NP,
            "conditions": [c.id for c in hc], "of_conditions": arm["n_all_conditions"],
            "condition_seed": condition_seed(problem),
            "times": [float(t) for t in arm["grid"]],
            "objective": objective,
            "sum_of_condition_medians": summed,
            "whole_problem_seconds": {
                name: factor * s["seconds"] for name, s in summed.items()},
            "derived": f"the whole problem's seconds: the sum over the {n_cond} conditions "
                       f"x {factor:g} (every condition of the problem, as a time course on "
                       "the arm's grid)",
            "per_condition_seconds": {name: calls[name] for name in live},
            "output_step_seconds": output_seconds,
            "agreement": agreement,
            # Each row's gradient of its first evaluation (its one, timed once), linear
            # scale, in the order of ``parameters.names``.
            "gradients": {name: [float(v) for v in gradients[name]] for name in live},
            "llh": llh,
            "trials": trials,
            "prepare_seconds": prepare_seconds,
            "coverage": COVERAGE,
            "peak_memory": "the job's peak resident set, recorded by the worker",
        },
        # gather's pre-sim reads BNGsim's staggered build here, its other configuration
        # under configurations, AMICI's under references.
        "bngsim": bngsim_cfg.get(REFERENCE_ROW, {}),
        "configurations": {k: v for k, v in bngsim_cfg.items() if k != REFERENCE_ROW},
        "references": references,
        "engine_roles": roles,
        "first_solve": first_solves(first_seconds,
                                    reps or {"engines": {name: {} for name in live}}, roles),
        "reproducibility": repro,
        "times": times_,
    }
    if reps:
        measurements["repetitions"] = reps
    if once:
        measurements["sweep"]["timed_once"] = TIMED_ONCE_NOTE
    rec: dict[str, Any] = {"outcome": "PASS" if reproducible else "NOT_REPRODUCIBLE",
                           "measurements": measurements}
    for name, err in errors.items():
        rec[f"{name}_error"] = err
    return rec


# --------------------------------------------------------------------------- #
# Report (gather's hooks, through sens.report_fields and sens.report_lines)
# --------------------------------------------------------------------------- #
def report_fields(kind: str, m: dict[str, Any]) -> dict[str, Any]:
    sweep = m.get("sweep") if kind == TIMING else None
    if not sweep:
        return {}
    if sweep.get("sharded"):
        from . import sens_np_shard

        return sens_np_shard.report_fields(m)
    return {"sweep": {
        "n_p": sweep.get("n_p"), "timing": sweep.get("timing"),
        "conditions": len(sweep.get("conditions") or []),
        "seconds": {name: s.get("seconds") for name, s in
                    (sweep.get("sum_of_condition_medians") or {}).items()},
        "ci": {name: (s.get("ci_low"), s.get("ci_high")) for name, s in
               (sweep.get("sum_of_condition_medians") or {}).items()},
        "agreement": {name: (a or {}).get("max_rel_difference")
                      for name, a in (sweep.get("agreement") or {}).items()},
        "whole_problem_seconds": sweep.get("whole_problem_seconds") or {},
    }}


def crossover(points: list[tuple[int, float, float]]) -> dict[str, Any]:
    """Where ``a`` becomes cheaper than ``b``, from ``(N_p, a_seconds, b_seconds)`` points:
    the first pair of adjacent measured points between which ``a - b`` changes from not
    negative to negative, interpolated linearly in log cost against log N_p, never
    extrapolated."""
    pts = sorted(p for p in points if p[1] and p[2] and p[1] > 0 and p[2] > 0)
    if not pts:
        return {"n_p": None, "note": "no point has both"}
    if pts[0][1] < pts[0][2]:
        return {"n_p": None, "note": f"cheaper already at the first point (N_p {pts[0][0]})"}
    for (n1, a1, b1), (n2, a2, b2) in zip(pts, pts[1:]):
        d1, d2 = math.log(a1) - math.log(b1), math.log(a2) - math.log(b2)
        if d1 >= 0 > d2:
            x = math.log(n1) + d1 / (d1 - d2) * (math.log(n2) - math.log(n1))
            return {"n_p": math.exp(x), "between": [n1, n2],
                    "note": "interpolated in log cost against log N_p"}
    return {"n_p": None,
            "note": f"none in range (N_p {pts[0][0]}-{pts[-1][0]}; not extrapolated)"}


def _cell(seconds: Any, ci: Any) -> str:
    if seconds is None:
        return ""
    lo, hi = ci or (None, None)
    return f"{seconds:.4g}" + (f" [{lo:.4g}, {hi:.4g}]" if lo is not None else " (once)")


def report_lines(kind: str, rows: list[dict[str, Any]]) -> list[str]:
    """The sweep table: per problem and point, each row's seconds (the sum over the arm's
    conditions of per-condition medians, with its interval), the agreements beside
    them, whether the point's result is current, and the N_p at which AMICI's adjoint
    becomes cheaper than each forward row: from the current points (one number from two
    builds, grids or node types would mean neither), and, where some point is not
    current, also from every point, saying which are not. A timing is judged on the node
    type ``bench gather`` runs on, so a gather on another type marks every point not
    current and only the second line has a number. Then the sharded points' table
    (``sens_np_shard.report_lines``)."""
    if kind != TIMING:
        return []
    from . import sens_np_shard

    return _sweep_lines(rows) + sens_np_shard.report_lines(rows)


def _sweep_lines(rows: list[dict[str, Any]]) -> list[str]:
    shown = [r for r in rows if r.get("sweep") and r.get("outcome") == "PASS"]
    if not shown:
        return []
    lines = ["", "Gradient cost against the number of parameters (issue #67, time-course arm; "
             "seconds over the arm's conditions, sum of per-condition medians [95% interval]; "
             "agreement with bngsim_gradient as the largest semi-scaled difference over its "
             "largest component):"]
    for problem in sorted({r["problem"] for r in shown}):
        mine = sorted((r for r in shown if r["problem"] == problem),
                      key=lambda r: r["sweep"]["n_p"])
        lines += ["", f"{problem}:", "",
                  "| N_p | timing | " + " | ".join(f"{n} (s)" for n in ROWS)
                  + " | " + " | ".join(f"{n} vs bngsim_gradient" for n in ROWS[1:])
                  + " | current |",
                  "|---:|---|" + "---:|" * (2 * len(ROWS) - 1) + "---|"]
        for r in mine:
            s = r["sweep"]
            lines.append("| " + " | ".join([
                str(s["n_p"]), str(s.get("timing") or ""),
                *(_cell(s["seconds"].get(n), s["ci"].get(n)) for n in ROWS),
                *("" if s["agreement"].get(n) is None else f"{s['agreement'][n]:.1e}"
                  for n in ROWS[1:]),
                "yes" if r.get("current") else "no"]) + " |")
        now = [r for r in mine if r.get("current")]
        stale = [str(r["sweep"]["n_p"]) for r in mine if not r.get("current")]
        for other in ("bngsim_gradient", "amici_gradient"):
            line = f"\namici_adjoint cheaper than {other}: "
            line += _crossover_text(now, other) if now else "no current point"
            if stale:
                line += (f"; over every point, N_p {', '.join(stale)} not current among "
                         f"them: {_crossover_text(mine, other)}")
            lines.append(line)
        if stale:
            lines.append("\n(A timing is current only on the node type it ran on, the "
                         "bngsim build and the protocol it was timed with; a gather on "
                         "another node type marks every point not current.)")
    return lines


def _crossover_text(rows: list[dict[str, Any]], other: str) -> str:
    c = crossover([(r["sweep"]["n_p"], r["sweep"]["seconds"].get("amici_adjoint"),
                    r["sweep"]["seconds"].get(other)) for r in rows])
    return f"N_p ~ {c['n_p']:.3g} ({c['note']})" if c["n_p"] else c["note"]
