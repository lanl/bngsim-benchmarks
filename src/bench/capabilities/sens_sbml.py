"""Forward sensitivities on SBML, from PEtab benchmark problems (the sens-sbml suite):
the sens capability's second input path.

The input is a PEtab problem (``bench.petab_problem``): the pinned SBML (the spec's
``source``) and its four tables (the spec's ``petab:`` block, each pinned by sha256
at the same commit). The problem is applied as PEtab defines it -- every simulation
condition of the measurement table with its condition-table overrides, the
parameter table's nominal values, a pre-equilibration to steady state where the
measurement table names one, the observables and noise model of every measurement
row -- and the sensitivity set is the estimated parameters that are the model's own
SBML parameters (the PEtab parameters that enter the ODE; noise, scaling and
condition-table parameters never reach the state).

**Engines.** The system under test is BNGsim on the SBML (``Model.from_sbml``), one
model and one Simulator for the sensitivity set, run through every condition: the
condition's parameters (``set_param``), ``reset()`` (so an initial assignment
follows them), its species' initial values (``set_concentration``), then a run
from t = 0 to the condition's measurement times. A pre-equilibration is BNGsim's
own recipe (docs/user-guide/steady-state.md, "Pre-equilibration"): the
pre-equilibration condition run with ``steady_state=True`` on the same Simulator,
then the simulation condition's parameters, then the measured run with
``carry_sensitivities=True``. A pre-equilibration BNGsim does not report steady
(``steady_state_reached`` false: for a model that reads the clock it never stops
early, issue #710) is BNGsim's refusal, recorded as UNSUPPORTED in its own words.
A species the simulation condition sets is written after the pre-equilibration,
and bngsim is told its new sensitivity row (``declare_ic_sensitivity``: zero for a
number, the derivative of the parameter a cell names); so is every species a
condition writes after ``reset()``. bngsim 0.19.0 will not carry sensitivities
across such a reset, and that refusal is UNSUPPORTED in its own words; later bngsim
carries them (lanl/bngsim#1950). Both of CVODES' correctors are run, as on the
``.net`` path.

The references:

- **amici** -- AMICI's own PEtab importer (``amici.importers.petab.v1``), which reads
  the problem through the ``petab`` library: an application of the problem
  independent of the harness's. Its forward sensitivities of the states and of
  the observables, its log-likelihood and its gradient, per condition, with its
  steady-state pre-equilibration. Its sensitivities are on the PEtab parameter
  scale and are put back on a linear one.
- **fd_roadrunner** -- central finite differences from libRoadRunner, which shares
  no code with BNGsim: the harness's application of each condition, every
  parameter of the sensitivity set moved up and down by a relative step ``h`` and
  ``h/2`` (with any species whose condition-table cell names it) at tolerances far
  tighter than the protocol's, a pre-equilibration by
  integration to ``preeq_max_time`` (its residual recorded). Observables follow from
  its state sensitivities through the same formulas as BNGsim's.

COPASI is not wired for PEtab conditions on this path (recorded as not applicable).

**What is compared.** The outputs are the state species (by SBML semantics: an
amount for a species with ``hasOnlySubstanceUnits``, a concentration otherwise;
BNGsim reports concentrations, which the harness multiplies by the constant
compartment size where SBML means an amount) and the observables, each at the
measurement times of every condition, the conditions laid end to end on one
time axis; an observable is read only at the rows that measure it. The verdict is
the sens capability's column error (``bench.sensitivity``) on the semi-scaled
sensitivity, with its refutation and coverage rules. Beside it, two checks of the
problem as a whole: BNGsim's log-likelihood at nominal against AMICI's (and the
reference value AMICI's v1.1.0 benchmark test holds, where the spec gives one),
and its gradient over the sensitivity set against AMICI's forward gradient. The
outcome is DIFF when the column verdict, the likelihood or the gradient disagrees
with an unrefuted reference.

**A sampled verdict.** A problem too large to compare whole names a seeded
``sample`` in its protocol. On Froehlich_CellSystems2018, one engine's sensitivities
of every state and observable at every condition would take some 370 GB. The sample
names:

- ``conditions``: the simulation conditions whose states and observables the column
  verdict reads, for every engine;
- ``fd_parameters``: the parameters of the sensitivity set that the finite
  differences move, on those conditions;
- ``gradient``: ``sample`` where the gradient checks cover only the sampled
  conditions (``all``, every condition, by default).

The first two are drawn by ``sampled``, and the record lists both. The likelihood
check against AMICI still covers every condition, and the gradient check every
condition and parameter unless ``gradient`` is ``sample``. There BNGsim and AMICI
solve only the sampled conditions with sensitivities and the others without, and the
gradient is that of the sampled conditions' measurements. On Froehlich_CellSystems2018
BNGsim's steady state with the sensitivities takes some 9 s a condition, and where it
refuses them (12 of the 50 sampled) the time course to the steady state some 30 min,
so a gradient over all 9,169 conditions would take some 1,100 h. The likelihood check
against the finite differences covers the sampled conditions. libRoadRunner refutes a
likelihood disagreement with AMICI only if the disagreement shows on those conditions
and not on the others. A refutation of AMICI's columns excuses a gradient disagreement
only for the parameters whose columns were refuted, and for none where conditions are
sampled. There, BNGsim's second configuration is also compared with the default by its
likelihood and gradient (docs/core_suites.md).

**Steady-state measurements.** A condition measured only at t = inf is solved to its
steady state from its initial state:

- BNGsim: ``Simulator.steady_state`` with the sensitivity set, which returns
  ``dY_ss/dp = -J^-1 df/dp`` (one factorization and a back-solve per parameter, no
  sensitivity integration);
- AMICI: its PEtab simulation at t = inf, the state and its sensitivities integrated
  to the steady state together, as AMICI's defaults do, never by its Newton solve
  alone, and its steady-state check tightened (``AMICI_STEADY_STATE``: by default it
  stops 0.3% short of Froehlich's steady state), both modes recorded;
- libRoadRunner: integration to ``preeq_max_time``, its residual recorded, so the
  finite differences difference a steady state too.

Each engine records how many of those conditions it solved. Where BNGsim's
``steady_state`` refuses the sensitivities, it says why (no root near the solve's
state that its Newton steps leave in place, or columns that move under a tiny move of
the state), and names the route left: a time course with forward sensitivities run to
the steady state, read at its last point. The harness takes that route
(``Simulator.run`` to ``preeq_max_time``, which BNGsim must mark steady there), which
is what AMICI's integration does too, and the record counts each condition's route and
keeps the first refusals. It takes it only where the refusal names it
(``TIME_COURSE_ROUTE``). A refusal that names none (for example, at a steady state on
a rate law's branch point, which has no derivative) is BNGsim's refusal of the
condition. On Froehlich it gives the columns ``steady_state`` refuses, matching
AMICI's integration-mode columns, in some 30 min a condition with all 4,088 columns. A
condition that BNGsim reports not converged, or whose time course is not steady at
``preeq_max_time``, is BNGsim's refusal, in its own words: the job is UNSUPPORTED,
with the count.

BNGsim's Simulator is built with its ∂f/∂p derivation budget lifted
(``SENS_DERIV_BUDGET``). The budget is wall-clock: a build that passes it hands the
columns to CVODES' difference quotient, so which right-hand side a job measured
would depend on the machine's speed (Froehlich's derivation fits the budget on one
machine and passes it on another), and with the difference quotient Froehlich's
time course to the steady state does not finish in hours (lanl/bngsim#2101). With
the budget lifted, Froehlich's build takes some 5 min, and its steady states with
the sensitivities some 9 s a condition rather than 15. The record says whether the
analytic right-hand side was built. No
CVODES corrector runs at a steady state, so where every condition is one the second
configuration is not run. A steady state after a pre-equilibration is refused.

**Parts.** Every engine evaluates one condition at a time and keeps each condition's
states, the sensitivities of the verdict's conditions only, and each measurement
row's observable and its gradient. So its memory does not grow with the number of
conditions times the sensitivity set. An engine whose planned time passes
``PART_SECONDS`` has its conditions dealt round-robin into parts (``Job.parts``),
the verdict's first, so each part gets an even share of the costly ones.
Where the spec plans steady states at which BNGsim's steady_state refuses the
sensitivities (``size.steady_state_sensitivities_refused``) and the time course that
then gives them is long, each of BNGsim's parts gets at most one condition solved
with them, since which ones it refuses is not known before the run (``part_counts``).
So does each of AMICI's parts where its integration of a steady state's sensitivities
is long (on Froehlich some 800-950 s, at some 3 GiB a process).
Each part runs as a process of its own under the engine budget, repeats its engine's
build, and stores what it computed beside the job's record. The run that scores the
job reads the parts, so its result is the same whether or not the job was split.

**Timing** interleaves, per engine, one evaluation of the whole problem: every
condition's forward-sensitivity solve (BNGsim's two correctors, AMICI's forward
mode through its PEtab simulation), a plain solve of every condition (BNGsim and
libRoadRunner: the unit of a finite-difference gradient) and AMICI's adjoint
gradient of the PEtab log-likelihood (decision D7, timing only). Where conditions
are sampled, it times the sampled conditions and reports the whole problem's cost as
derived from them. A condition whose sensitivities BNGsim sought from the time course to
the steady state is timed once per engine, BNGsim's in its cold run, and not in every
round (``TIMED_ONCE``, the record's ``timed_once``). On Froehlich such a condition takes
some 30 min, so a round of the sample would take some 6 h. Each engine's time adds
those seconds to each of its rounds, which repeat the other timed conditions. The
reproducibility check and the intervals cover those rounds only. AMICI's trial runs
first, in a forked child under the engine budget: on Froehlich it integrates the 38
other sampled steady states' sensitivities, some 10 h, so it is stopped at the budget
and AMICI is not timed there (recorded as such; the plan holds the trial at the budget).
"""

from __future__ import annotations

import contextlib
import hashlib
import math
import os
import shutil
import time
import types
from pathlib import Path
from typing import Any

import numpy as np

from .. import amici_cache, env, fetch
from .. import sensitivity as sv
from ..jobs import CORRECTNESS, TIMING, Job
from ..petab_problem import PetabError, PetabProblem, state_species
from ..specs import Problem
from ..timing import absolute_time_stats, round_robin_interleaved
from . import sens
from ._common import (amici_solver_settings, amici_solver_stats, amici_steady_stats,
                      bngsim_names, budget_expired, correctness_failures,
                      correctness_timeouts, engine_role,
                      first_solves, isolated_trial, merge_solver_stats, reproducibility,
                      require_finite_amici, roadrunner_settings, run_isolated, solver_stats,
                      threads)

CAPABILITY = sens.CAPABILITY
# The SBML path's own version, a key only SBML jobs carry.
# 2: a species a rate rule integrates is compared (petab_problem.state_species): the
#    compared set changes, so a stored record measured another set of columns.
SBML_HARNESS_VERSION = "2"
REFERENCES = ("amici", "fd_roadrunner")
NOT_WIRED = {"copasi": "COPASI is not wired for PEtab conditions on the SBML path"}
CONFIGURATIONS = sens.CONFIGURATIONS
DEFAULT_CONFIGURATION = sens.DEFAULT_CONFIGURATION
# The column verdict is the .net path's; the problem-level checks are this path's:
# - llh_atol / llh_rtol: BNGsim's log-likelihood against AMICI's, |a - b| <=
#   llh_atol + llh_rtol |b| (AMICI's own benchmark test compares with atol 1e-3);
# - gradient_tol: the largest difference of the semi-scaled gradient p dL/dp over
#   the sensitivity set, as a fraction of the gradient's size (``gradient_check``).
VERDICT = {**sens.VERDICT, "llh_atol": 1e-3, "llh_rtol": 1e-6, "gradient_tol": 1e-3}
FD_DEFAULTS = {"fd_step": 1e-3, "fd_rtol": 1e-10}
PREEQ_DEFAULTS = {"preeq_max_time": 1.0e6}
TIMING_PROTOCOL = sens.TIMING_PROTOCOL
REPRO_TOL = sens.REPRO_TOL
SETTING = sens.DEFAULT_SETTING


def engines_id() -> str:
    return "bngsim-vs-" + "-".join(REFERENCES)


def sampled(names: list[str], k: int | None, seed: int) -> list[str]:
    """``k`` of ``names``, in their own order: those ranked first by the sha256 of
    ``"<seed>:<name>"``. Every name of the list, when ``k`` is None or not below
    its length. The draw does not depend on the order of ``names``. With one seed,
    a smaller sample is part of a larger one. It needs no random-number stream, so
    it does not change between numpy versions."""
    if k is None or k >= len(names):
        return list(names)
    rank = sorted(names, key=lambda n: hashlib.sha256(f"{seed}:{n}".encode()).hexdigest())
    chosen = set(rank[:k])
    return [n for n in names if n in chosen]


def protocol(problem: Problem) -> dict[str, Any]:
    p = dict(problem.protocol_for(CAPABILITY))
    # The N_p sweep's own block (bench.capabilities.sens_np) keys only the sweep's jobs,
    # each point on its own values, so adding or changing it restales no job here.
    p.pop("np_sweep", None)
    for k, v in {**FD_DEFAULTS, **PREEQ_DEFAULTS}.items():
        p.setdefault(k, v)
    p.setdefault("fd_atol", float(p["atol"]) / 100.0)
    return p


def _petab_identity() -> str | None:
    try:
        import petab

        return getattr(petab, "__version__", None)
    except Exception:  # noqa: BLE001 - recorded as missing
        return None


def jobs(problem: Problem) -> list[Job]:
    engines = engines_id()
    proto = protocol(problem)
    base = {
        "harness": f"{CAPABILITY}/{engines}/{sens.HARNESS_VERSION}",
        "input": {"format": "sbml", "harness": SBML_HARNESS_VERSION},
        "source_sha256": problem.source["sha256"],
        "petab_sha256": {k: v["sha256"] for k, v in sorted(problem.petab.items())},
        "protocol": proto,
        "setting": {"configurations": CONFIGURATIONS, "codegen": "auto",
                    "linear_solver": "auto"},
        "reference_versions": {
            "amici": env.amici_version(),
            "roadrunner": env.roadrunner_identity().get("version"),
            "petab": _petab_identity(),
        },
    }
    est_c, est_t = planning_seconds(problem)
    definition = {**base, "verdict": VERDICT}
    split = part_counts(problem)
    if split:
        # In the key: a stored part holds the conditions this split deals it.
        definition["parts"] = split
    parts = part_seconds(problem)
    correctness = Job(CAPABILITY, problem.id, engines, SETTING, CORRECTNESS,
                      definition=definition, est_seconds=est_c,
                      timeout_seconds=max(sens.MIN_TIMEOUT_SECONDS, sens.TIMEOUT_FACTOR * est_c,
                                          4 * engine_budget_seconds(problem)),
                      parts=parts)
    timing = Job(CAPABILITY, problem.id, engines, SETTING, TIMING,
                 definition={**base, "timing": TIMING_PROTOCOL,
                             "timing_check": sens.REPRO_CHECK_VERSION},
                 est_seconds=est_t,
                 timeout_seconds=max(sens.MIN_TIMEOUT_SECONDS, sens.TIMEOUT_FACTOR * est_t),
                 requires=correctness.id)
    return [correctness, timing]


# --------------------------------------------------------------------------- #
# Planning (never part of a freshness key)
# --------------------------------------------------------------------------- #
def all_steady(problem: Problem) -> bool:
    """Whether the spec says every condition is measured at steady state (its
    ``size.steady_state_conditions``: planning only)."""
    size = problem.size
    return 0 < size.get("conditions", 0) <= size.get("steady_state_conditions", 0)


def engine_names(problem: Problem) -> list[str]:
    """The engines a correctness job runs: BNGsim's configurations, or only its
    default where every condition is a steady state (no corrector runs there), and
    the references."""
    configs = [DEFAULT_CONFIGURATION] if all_steady(problem) else list(CONFIGURATIONS)
    return [*configs, *REFERENCES]


def _shape(problem: Problem) -> tuple[int, int, int, int]:
    """The reactions, sensitivity parameters, conditions and steady states planned on."""
    size = problem.size
    rxn = size.get("reactions") or 10 * size.get("species", 10)
    n_p = len(problem.protocol_for(CAPABILITY).get("parameters") or []) or 20
    conds = size.get("conditions", 1)
    return rxn, n_p, conds, min(conds, size.get("steady_state_conditions", 0))


def _course_seconds(rxn: int) -> float:
    """A plain time course of one condition."""
    return 0.003 + 2e-5 * rxn ** 1.5


def engine_build_seconds(problem: Problem, n_p: int | None = None) -> dict[str, float]:
    """Planned seconds for each engine's cold build, with the sensitivity set or ``n_p``
    of its parameters (the N_p sweep, bench.capabilities.sens_np). Each part of an
    engine split into parts repeats it: a part runs in a process of its own, with an
    empty compile cache (bench.worker)."""
    rxn, n_set, _, _ = _shape(problem)
    n_p = n_set if n_p is None else n_p
    # BNGsim derives its sensitivity right-hand side to the end (SENS_DERIV_BUDGET): on
    # Froehlich (2,686 reactions) the build took 286 s with its 4,088 parameters, and
    # 267 s and 384 s with 1 and 3.
    bngsim = 5.0 + 2e-2 * rxn + 2.2e-5 * n_p * rxn
    # libRoadRunner compiles the model as it loads it: 45 s on Froehlich.
    return {"bngsim": bngsim, "bngsim_simultaneous": bngsim, "amici": 30.0 + 0.5 * rxn,
            "fd_roadrunner": 2.0 + 1.6e-2 * rxn}


def steady_state_course_seconds(problem: Problem) -> float:
    """Planned seconds for BNGsim's time course to the steady state with the
    sensitivities, where its steady_state refuses them (``_time_course_to_steady``): on
    Froehlich 1,735 s and 1,813 s with its 4,088 parameters."""
    rxn, n_p, _, _ = _shape(problem)
    return 0.8 * (1 + n_p) * _course_seconds(rxn) / 5


def amici_steady_state_seconds(problem: Problem) -> float:
    """Planned seconds for AMICI's steady state with the sensitivities, which it
    integrates to the steady state with the state (``AMICI_STEADY_STATE``), planned as
    BNGsim's time course there is (``steady_state_course_seconds``). On Froehlich, on
    one CPU: 797 s at SHP77 with AMICI 1.2.0, and 801-936 s at SHP77 and three other
    sampled conditions with AMICI 1.1.0 (issue #67); planned at 957 s."""
    rxn, n_p, _, _ = _shape(problem)
    return 0.42 * (1 + n_p) * _course_seconds(rxn) / 5


def _conditions(problem: Problem, timed: bool = False) -> dict[str, float]:
    """How many conditions an evaluation solves, of each kind. Every condition is
    solved with the sensitivities, unless the gradient checks cover the sample
    (``sample.gradient``): then only the sample's are, and the others without. The
    timing job (``timed``) solves only the sample's where conditions are sampled, all
    with the sensitivities. A sample is planned with the problem's share of steady
    states."""
    _, _, conds, steady = _shape(problem)
    sample = problem.protocol_for(CAPABILITY).get("sample") or {}
    n_sample = min(conds, sample.get("conditions", conds))
    if timed:
        n = with_sens = n_sample
    else:
        n = conds
        with_sens = n_sample if sample.get("gradient") == "sample" else conds
    share = steady / conds if conds else 0.0
    return {"course_sens": with_sens * (1 - share), "course_plain": (n - with_sens) * (1 - share),
            "steady_sens": with_sens * share, "steady_plain": (n - with_sens) * share}


def _refused_share(problem: Problem) -> float:
    """The share of the steady states solved with the sensitivities where BNGsim's
    steady_state refuses them: ``size.steady_state_sensitivities_refused``, a pilot's
    count among the sampled conditions (or every one, where none are sampled)."""
    _, _, conds, _ = _shape(problem)
    sample = problem.protocol_for(CAPABILITY).get("sample") or {}
    n_sample = min(conds, sample.get("conditions", conds))
    refused = problem.size.get("steady_state_sensitivities_refused", 0)
    return min(1.0, refused / n_sample) if n_sample else 0.0


def _steady_seconds(problem: Problem) -> dict[str, float]:
    """One steady state's planned seconds. Without the sensitivities, a solve: on
    Froehlich (2,686 reactions), 0.5 s. BNGsim's with them: the solve, then a
    factorization and a back-solve per parameter, 9 s with Froehlich's 4,088 parameters
    and the analytic right-hand side; where its steady_state refuses them, the time
    course to the steady state gives them (``steady_state_course_seconds``). AMICI's
    with them: its integration of the state and the sensitivities to the steady state
    (``amici_steady_state_seconds``)."""
    rxn, n_p, _, _ = _shape(problem)
    solve = _course_seconds(rxn) / 5
    return {"plain": solve, "bngsim": solve + 0.8e-6 * n_p * rxn,
            "bngsim_course": steady_state_course_seconds(problem),
            "amici": amici_steady_state_seconds(problem)}


def refused_seconds(problem: Problem, timed: bool = False) -> dict[str, float]:
    """The part of each engine's ``engine_seconds`` spent on the steady states where
    BNGsim's steady_state is planned to refuse the sensitivities (``_refused_share``):
    BNGsim's time courses there, and AMICI's integrations at the same conditions."""
    n = _conditions(problem, timed)["steady_sens"] * _refused_share(problem)
    ss = _steady_seconds(problem)
    return {"bngsim": n * ss["bngsim_course"], "bngsim_simultaneous": n * ss["bngsim_course"],
            "amici": n * ss["amici"], "fd_roadrunner": 0.0}


def engine_seconds(problem: Problem, timed: bool = False) -> dict[str, float]:
    """Planned seconds for each engine's cold build and first evaluation, of every
    condition or, with ``timed``, of those the timing job solves (``_conditions``)."""
    rxn, n_p, conds, steady = _shape(problem)
    n = _conditions(problem, timed)
    per_condition = _course_seconds(rxn)
    # A time course integrates the state and its sensitivity columns together.
    course = n["course_sens"] * 2.0 * (1 + n_p) * per_condition + n["course_plain"] * per_condition
    ss = _steady_seconds(problem)
    refused = _refused_share(problem)
    bngsim_ss = (1 - refused) * ss["bngsim"] + refused * ss["bngsim_course"]
    bngsim = course + n["steady_sens"] * bngsim_ss + n["steady_plain"] * ss["plain"]
    amici = 0.3 * course + n["steady_sens"] * ss["amici"] + n["steady_plain"] * ss["plain"]
    # The finite differences move only a sample's parameters, on its conditions, at the
    # finite-difference tolerances: a time course costs 3 times a plain one's seconds, and
    # an integration to preeq_max_time at a steady state 4.2 times (on Froehlich it took
    # 7.4-21.8 s, 11.6 s on average, at the 50 sampled conditions: a Slurm pilot).
    sample = problem.protocol_for(CAPABILITY).get("sample") or {}
    fd_p = min(n_p, sample.get("fd_parameters", n_p))
    fd_conds = min(conds, sample.get("conditions", conds))
    share = steady / conds if conds else 0.0
    fd_solve = fd_conds * per_condition * (3.0 * (1 - share) + 4.2 * share)
    build = engine_build_seconds(problem)
    return {
        "bngsim": build["bngsim"] + bngsim,
        "bngsim_simultaneous": build["bngsim_simultaneous"] + bngsim,
        "amici": build["amici"] + amici,
        "fd_roadrunner": build["fd_roadrunner"] + (4 * fd_p + 1) * fd_solve,
    }


# An engine planned to take longer than this is split into parts of about this long
# each: its conditions dealt round-robin (``Job.parts``, ``engine_chunks``). A part runs
# under the engine budget (an hour at most), so this leaves it twice its plan.
PART_SECONDS = 1800.0


def part_counts(problem: Problem) -> dict[str, int]:
    """How many parts each engine split into parts has; an engine in one piece is
    not listed, so a problem that needs no parts has an empty dict."""
    per = engine_seconds(problem)
    counts = {name: math.ceil(per[name] / PART_SECONDS) for name in engine_names(problem)}
    # An engine whose steady state with the sensitivities can take more than half of
    # PART_SECONDS has the conditions it solves with them dealt one to a part (the deal
    # puts the verdict's conditions first: engine_chunks), since a part holding two such
    # steady states could pass the engine budget, its build repeated. Every one of those
    # conditions, time courses too: the deal does not sort them by kind.
    # - BNGsim, where the spec plans refusals (_refused_share): which steady states its
    #   steady_state refuses the sensitivities at is not known before the run, and the
    #   time course that then gives them is long;
    # - AMICI, which integrates the sensitivities at every one (AMICI_STEADY_STATE). On
    #   Froehlich each of its parts also peaks at some 3 GiB (issue #67: a process that
    #   integrated three conditions, one at a time, 2.97 GiB); a Job has no field for a
    #   part's memory to plan from (issue #126).
    slow = {"amici": amici_steady_state_seconds(problem)}
    if _refused_share(problem) > 0:
        slow.update(dict.fromkeys(CONFIGURATIONS, steady_state_course_seconds(problem)))
    n = _conditions(problem)
    one_each = round(n["course_sens"] + n["steady_sens"])
    for name, seconds in slow.items():
        if name in counts and n["steady_sens"] and seconds > PART_SECONDS / 2:
            counts[name] = max(counts[name], one_each)
    return {name: k for name, k in counts.items() if k > 1}


def part_name(engine: str, index: int) -> str:
    return f"{engine}-{index:03d}"


def part_seconds(problem: Problem) -> dict[str, float]:
    """Each part's planned seconds: its engine's build, and its share of the evaluation."""
    per, build = engine_seconds(problem), engine_build_seconds(problem)
    return {part_name(name, i): build[name] + (per[name] - build[name]) / k
            for name, k in part_counts(problem).items() for i in range(k)}


def planning_seconds(problem: Problem) -> tuple[float, float]:
    per, build = engine_seconds(problem), engine_build_seconds(problem)
    split = part_counts(problem)
    names = engine_names(problem)
    correctness = 30.0 + sum(per[name] + (split.get(name, 1) - 1) * build[name]
                             for name in names)
    # Timing builds BNGsim and AMICI once, then solves the timed conditions with each in
    # a cold run, the warm-up rounds, and at least min_rounds rounds that run at least
    # budget_seconds in all; those where BNGsim's steady_state is planned to refuse the
    # sensitivities, once each (TIMED_ONCE).
    timed, once = engine_seconds(problem, timed=True), refused_seconds(problem, timed=True)
    if _refused_share(problem) >= 1 and not _conditions(problem, timed=True)["course_sens"]:
        # None left for the rounds: they repeat every timed condition.
        once = dict.fromkeys(once, 0.0)
    timed_names = [name for name in names if name != "fd_roadrunner"]
    # AMICI's trial runs first in a forked child under the engine budget (isolated_trial):
    # one more build, and one more run of the repeated conditions. A trial planned past
    # the budget is stopped there, and AMICI is then not timed (on Froehlich, whose
    # repeated steady states AMICI integrates): the plan holds the trial, cut at the
    # budget, and none of AMICI's runs.
    trial = timed["amici"] - once["amici"]
    cut = "amici" in timed_names and trial > engine_budget_seconds(problem)
    if cut:
        timed_names.remove("amici")
    builds = sum(build[name] for name in timed_names)
    once_all = sum(once[name] for name in timed_names)
    runs = sum(timed[name] - build[name] - once[name] for name in timed_names)
    timing = (60.0 + builds + once_all + (1 + TIMING_PROTOCOL["warmup_rounds"]) * runs
              + max(TIMING_PROTOCOL["min_rounds"] * runs, TIMING_PROTOCOL["budget_seconds"]))
    if "amici" in timed_names:
        timing += trial
    elif cut:
        timing += engine_budget_seconds(problem)
    return correctness, timing


def engine_budget_seconds(problem: Problem) -> float:
    slowest = max(engine_seconds(problem).values())
    return min(sens.ENGINE_BUDGET_CAP_SECONDS,
               max(sens.MIN_TIMEOUT_SECONDS, sens.TIMEOUT_FACTOR * slowest))


# --------------------------------------------------------------------------- #
# Preparation
# --------------------------------------------------------------------------- #
def _fetch_petab(problem: Problem, ctx: dict[str, Any], dest: Path) -> dict[str, Path]:
    """The SBML and the PEtab tables, sha256-checked, copied side by side into the
    job's scratch (where AMICI compiles beside them)."""
    dest.mkdir(parents=True, exist_ok=True)
    files = {"sbml": fetch.model_file(problem.source, ctx["cache_dir"])}
    for role, f in problem.petab.items():
        files[role] = fetch.model_file({"repo": problem.source["repo"],
                                        "commit": problem.source["commit"],
                                        "path": f["path"], "sha256": f["sha256"]},
                                       ctx["cache_dir"])
    out = {}
    for role, path in files.items():
        out[role] = dest / path.name
        shutil.copyfile(path, out[role])
    return out


def prepare(problem: Problem, ctx: dict[str, Any]) -> dict[str, Any]:
    proto = protocol(problem)
    workdir = Path(ctx["workdir"])
    files = _fetch_petab(problem, ctx, workdir / "petab")
    pp = PetabProblem(files["sbml"], files["conditions"], files["measurements"],
                      files["observables"], files["parameters"])
    after = [c.id for c in pp.conditions if c.steady_state and c.preeq]
    if after:
        raise PetabError(f"{len(after)} condition(s) measured at t = inf after a "
                         f"pre-equilibration (e.g. {after[0]}); the harness solves a steady "
                         f"state from a condition's initial state only")
    steady = [c.steady_state for c in pp.conditions]
    params, excluded = pp.sensitivity_parameters()
    listed = proto.get("parameters")
    if listed is not None and list(listed) != params:
        raise ValueError(f"protocol.sens.parameters is not the problem's sensitivity set: "
                         f"spec {list(listed)[:5]}... vs PEtab {params[:5]}... "
                         f"({len(listed)} vs {len(params)})")
    if not params:
        raise ValueError(f"no parameter to differentiate (left out: {excluded})")
    states = state_species(pp.model)
    info_m = pp.model
    hosu = [s for s in states if info_m["species"][s]["hosu"]]
    variable = [c for c, d in info_m["compartments"].items() if not d["constant"]]
    sizes = np.array([info_m["compartments"][info_m["species"][s]["compartment"]]["size"]
                      if s in hosu else 1.0 for s in states])
    # The conditions the column verdict reads, and the parameters the finite
    # differences move: every one, or the protocol's seeded sample of them.
    sample = proto.get("sample")
    ids = [c.id for c in pp.conditions]
    if sample:
        chosen = set(sampled(ids, sample.get("conditions"), int(sample["seed"])))
        fd_params = sampled(params, sample.get("fd_parameters"), int(sample["seed"]))
    else:
        chosen, fd_params = set(ids), list(params)
    verdict = [k for k, c in enumerate(ids) if c in chosen]
    in_verdict = set(verdict)
    # The conditions the gradient checks cover: every one, or the sample's
    # (protocol.sens.sample.gradient), where only those are solved with sensitivities.
    gradient_sampled = bool(sample) and sample.get("gradient") == "sample" \
        and len(verdict) < len(ids)
    verdict_rows = [j for j, row in enumerate(pp.rows) if row.condition in in_verdict]
    times = [pp.conditions[k].times for k in verdict]
    offsets = np.cumsum([0] + [t.size for t in times])
    output_model = pp.output_model(states, params)
    observables = output_model.observables
    cells = _observable_cells(pp, offsets, observables, verdict)
    values = np.array([pp.nominal[p] for p in params])
    info = {
        "network": {"species": len(info_m["species"]), "state_species": len(states),
                    "events": info_m["events"]},
        "petab": pp.summary(),
        "parameters": {"selection": "estimated SBML parameters", "n": len(params),
                       "names": params, "excluded": excluded,
                       "scales_in_petab": {p: pp.scales.get(p) for p in params}},
        "species_in_amount": hosu,
    }
    if sample:
        info["sample"] = {
            "seed": int(sample["seed"]),
            "drawn": "the first k of each list ranked by sha256 of '<seed>:<id>'",
            "conditions": [ids[k] for k in verdict], "of_conditions": len(ids),
            "fd_parameters": fd_params, "of_parameters": len(params),
            "gradient": "the sampled conditions" if gradient_sampled else "every condition"}
    if any(steady):
        info["steady_state_conditions"] = sum(steady)
    if variable:
        info["variable_compartments"] = variable
    if hosu and variable and any(info_m["species"][s]["compartment"] in variable for s in hosu):
        raise ValueError("an amount-only species in a compartment whose size changes: the "
                         "harness's concentration-to-amount factor would not be constant")
    # BNGsim is given a condition's amount-only species as the amount over its
    # compartment's SBML size, and the sensitivity row of that value with the size held
    # (BngsimPetab._set_species). A size a rule or an initial assignment sets is neither.
    sized = info_m["rule_targets"] | info_m["initial_assignment_targets"]
    resized = sorted({s for c in pp.conditions for s in (*c.species, *c.preeq_species)
                      if info_m["species"][s]["hosu"]
                      and info_m["species"][s]["compartment"] in sized})
    if resized:
        raise PetabError(f"the condition table sets amount-only species {resized[:3]} in a "
                         f"compartment whose size an SBML rule or initial assignment sets; the "
                         f"harness converts their amounts by the SBML size, and does not "
                         f"differentiate the size")
    cond_rows: list[list[int]] = [[] for _ in ids]
    for j, row in enumerate(pp.rows):
        cond_rows[row.condition].append(j)
    return {"format": "sbml", "proto": proto, "petab": pp, "files": files,
            "params": params, "values": values, "scales": np.abs(values),
            "states": states, "amount_factor": sizes, "times": times, "offsets": offsets,
            "observables": observables, "cells": cells, "output_model": output_model,
            "verdict": verdict, "verdict_rows": verdict_rows, "fd_params": fd_params,
            "sampled_conditions": len(verdict) < len(ids),
            "sampled_fd": len(fd_params) < len(params), "steady": steady,
            "gradient_sampled": gradient_sampled,
            "all_steady": bool(steady) and all(steady), "cond_rows": cond_rows,
            "info": info}


def _observable_cells(pp: PetabProblem, offsets: np.ndarray, observables: list[str],
                      verdict: list[int]):
    """Each measurement row of the verdict's conditions, with its cell on the
    outputs' time axis, ``(row, global time index, observable index)``; the first
    row of a cell is the one read (replicates)."""
    index = {o: k for k, o in enumerate(observables)}
    position = {k: i for i, k in enumerate(verdict)}
    seen: dict[tuple[int, int], int] = {}
    cell_rows = []
    for j, row in enumerate(pp.rows):
        if row.condition not in position:
            continue
        cell = (int(offsets[position[row.condition]] + row.time_index), index[row.observable])
        if cell not in seen:
            seen[cell] = j
            cell_rows.append((j, *cell))
    return cell_rows


# --------------------------------------------------------------------------- #
# Engines
# --------------------------------------------------------------------------- #
def _sample_times(times: np.ndarray) -> tuple[list[float], slice]:
    """The run's sample times from t = 0, and the rows of its output that are the
    measurement times (a run needs two sample times; a condition measured at t = 0
    alone is run to a moment after it, and that row dropped)."""
    t = [float(x) for x in times]
    if t[0] > 0:
        return [0.0, *t], slice(1, 1 + len(t))
    if len(t) == 1:
        return [0.0, 1e-9], slice(0, 1)
    return t, slice(0, len(t))


# Set while BNGsim's Simulator is built (see the module docstring): the ∂f/∂p
# derivation runs to the end, so every machine builds the same right-hand side.
SENS_DERIV_BUDGET = {"BNGSIM_SENS_DERIV_BUDGET_S": "inf"}

# bngsim 0.19.0's own words when it will not carry sensitivities across a species written
# after a run (here, after a pre-equilibration). Later bngsim carries them once told the
# written species' row; told none, it raises a UsageError: the harness's mistake.
_BNGSIM_NO_SEED = sens._BNGSIM_NO_SEED

# Where BNGsim's steady_state refuses the sensitivities and a time course can give them,
# its refusal names that route in these words (bngsim 0.18.0: the checks that the steady
# state is an isolated root, and that the Jacobian's step does not decide the columns).
# A refusal without them (for example, at a steady state on a rate law's branch point,
# which has no derivative) is BNGsim's refusal of the condition.
TIME_COURSE_ROUTE = "result.sensitivities at the last time point"


@contextlib.contextmanager
def _env(values: dict[str, str]):
    """``values`` set in the environment for the block, then put back as they were."""
    old = {k: os.environ.get(k) for k in values}
    os.environ.update(values)
    try:
        yield
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class BngsimPetab:
    """BNGsim on the PEtab problem's SBML (see the module docstring)."""

    def __init__(self, prep: dict[str, Any], *, sensitivity_method: str | None = "staggered"):
        import bngsim

        self.prep, self.proto = prep, prep["proto"]
        self.method = sensitivity_method
        self.params = list(prep["params"]) if sensitivity_method else []
        t0 = time.perf_counter()
        # A model given as Antimony (the AMICI sweep of the ssys corpus) is read from its
        # text; every other engine reads libantimony's SBML of it (``files["sbml"]``).
        ant = prep["files"].get("ant")
        self.input = "antimony (Model.from_antimony)" if ant else "sbml (Model.from_sbml)"
        self.model = (bngsim.Model.from_antimony(str(ant)) if ant else
                      bngsim.Model.from_sbml(str(prep["files"]["sbml"])))
        self.load_seconds = time.perf_counter() - t0
        t1 = time.perf_counter()
        kw = ({"sensitivity_params": self.params, "sensitivity_method": sensitivity_method}
              if sensitivity_method else {})
        with _env(SENS_DERIV_BUDGET):
            self.sim = bngsim.Simulator(self.model, method="ode", **kw)
        self.codegen_seconds = time.perf_counter() - t1
        # A plain float, bngsim's per-species ceiling, as the plain SBML path gives it
        # (``sens.bngsim_atol``): on every solve here, the tight re-runs and the plain
        # partner (``sensitivity_method=None``) alike.
        self.atol = sens.bngsim_atol(self.proto)
        self.rtol = float(self.proto["rtol"])
        names = list(self.model.species_names)
        pos = {n: i for i, n in enumerate(names)}
        # Each state species and each parameter of the set by BNGsim's name: its SBML
        # id, or the name BNGsim gave an id it renamed (``bngsim_names``).
        state = bngsim_names(self.model, prep["states"], pos)
        missing = [s for s in prep["states"] if state[s] not in pos]
        if missing:
            raise RuntimeError(f"BNGsim reports no species for {len(missing)} state species "
                               f"(e.g. {missing[:3]})")
        self.columns = [pos[state[s]] for s in prep["states"]]
        self.param_name = bngsim_names(self.model, self.params, set(self.model.param_names),
                                       kind="parameters")
        self.factor = prep["amount_factor"]
        self.species_index = pos
        self.stats: dict[str, Any] = {}
        self.preeq: list[dict[str, Any]] = []
        self.steady: list[dict[str, Any]] = []
        # The solver counters of the last evaluation, over its conditions: their time
        # courses (``run_stats``), and apart from those their solves to a steady state
        # (``steady_stats``: a pre-equilibration, a condition at t = inf by
        # ``steady_state`` or by the time course its refusal names), as AMICI reports
        # its own (``amici_steady_stats``).
        self.run_stats: list = []
        self.steady_stats: list = []
        self._refusal = getattr(bngsim, "SimulationError", RuntimeError)
        self._no_sensitivities: np.ndarray | None = None

    def _set_species(self, cond, preeq: bool = False) -> None:
        """Write a condition's species, or with ``preeq`` its pre-equilibration's
        (``set_concentration``; an amount-only species' amount over its
        compartment's size). Then, with the sensitivity set, give bngsim each
        written species' new sensitivity row (``declare_ic_sensitivity``, after the
        writes, since a write drops a row declared before it): the derivative of the
        value written, on the linear scale every engine's sensitivities are compared
        on. A number's row is zero. A cell that names a parameter of the set has 1
        for it, over the compartment's size for an amount-only species (a constant:
        ``prepare`` refuses a size a rule or initial assignment sets). After a reset
        the row is the species' initial condition; after a run it replaces the row
        the run left, which the next ``run(carry_sensitivities=True)`` starts from
        (lanl/bngsim#1950)."""
        values = cond.preeq_species if preeq else cond.species
        if not values:
            return
        named = cond.preeq_species_parameters if preeq else cond.species_parameters
        info = self.prep["petab"].model
        rows: dict[str, dict[str, float]] = {}
        for s, v in values.items():
            d = info["species"][s]
            # A constant size (``prepare`` refuses one a rule or initial assignment sets).
            size = info["compartments"][d["compartment"]]["size"] if d["hosu"] else 1.0
            self.model.set_concentration(s, float(v / size))
            p = named.get(s)
            rows[s] = {self.param_name[p]: 1.0 / size} if p in self.params else {}
        if self.params:
            # By BNGsim's names: unlike set_concentration, declare_ic_sensitivity reads
            # no SBML id that BNGsim renamed (``bngsim_names``).
            name = bngsim_names(self.model, rows, self.species_index)
            self.model.declare_ic_sensitivity({name[s]: row for s, row in rows.items()})

    def _start(self, cond) -> None:
        """A condition's parameters, ``reset()``, then its species."""
        for p, v in cond.parameters.items():
            self.model.set_param(p, v)
        self.model.reset()
        self._set_species(cond)

    def _steady_state(self, cond, sens: bool = True) -> "SteadyRun":
        """A condition measured at t = inf: ``steady_state`` from its initial state,
        with the sensitivity set when ``sens``. Where ``steady_state`` refuses the
        sensitivities and its refusal names the time course with forward sensitivities
        run to the steady state as the route left (``TIME_COURSE_ROUTE``), that time
        course (``_time_course_to_steady``). Not converged, or a refusal that names no
        such route (for example, at a steady state on a rate law's branch point, which
        has no derivative), is BNGsim's refusal of the condition, kept in its own words
        (the job counts them)."""
        self._start(cond)
        sens = sens and bool(self.params)
        kw: dict[str, Any] = {"sensitivity_params": self.params} if sens else {}
        if self.proto.get("steady_state_tol") is not None:
            kw["tol"] = float(self.proto["steady_state_tol"])
        note: dict[str, Any] = {"condition": cond.id,
                                "sensitivities": "steady_state" if sens else "none"}
        try:
            ss = self.sim.steady_state(max_time=float(self.proto["preeq_max_time"]),
                                       rtol=self.rtol, atol=self.atol, **kw)
        except self._refusal as exc:
            reason = f"{type(exc).__name__}: {exc}"
            if not sens or TIME_COURSE_ROUTE not in str(exc):
                note["refused"] = reason
                self.steady.append(note)
                return SteadyRun(None, reason, sens)
            note["steady_state_refused"] = reason
            return self._time_course_to_steady(cond, note)
        note.update(_steady_note(ss))
        # Its work, with the other integrations to a steady state (bngsim's
        # steady_state integrates by default), as AMICI's post-equilibration is counted.
        self._note_stats(types.SimpleNamespace(solver_stats=_steady_counters(ss)), steady=True)
        if not ss.converged:
            note["refused"] = (f"not converged (residual {note.get('residual')}, "
                               f"continued_run_distance {note.get('continued_run_distance')})")
        self.steady.append(note)
        return SteadyRun(ss, note.get("refused"), sens)

    def _time_course_to_steady(self, cond, note: dict[str, Any]) -> "SteadyRun":
        """The sensitivities ``steady_state`` refused, from a time course with forward
        sensitivities run from the condition's initial state to ``preeq_max_time``,
        where BNGsim must mark it steady. It checks at the output points, here only the
        last: ``||f||_2 / n`` under its tolerance, and (bngsim issue #1516) every
        sensitivity column's ``||dS/dt||_2 / n`` under the smaller of that tolerance and
        atol, so the columns must have settled too. Read at that point: the route
        BNGsim's refusal names, and the one AMICI's integration takes."""
        self._start(cond)
        note["sensitivities"] = "time_course"
        try:
            r = self.sim.run(t_span=(0.0, float(self.proto["preeq_max_time"])), n_points=2,
                             steady_state=True, rtol=self.rtol, atol=self.atol)
            self._note_stats(r, steady=True)
        except self._refusal as exc:
            note["refused"] = (f"{note['steady_state_refused']} -- and the time course to "
                               f"the steady state: {type(exc).__name__}: {exc}")
            self.steady.append(note)
            return SteadyRun(None, note["refused"], True)
        stats = dict(getattr(r, "solver_stats", None) or {})
        t_end = float(np.asarray(r.time)[-1])
        reached = bool(stats.get("steady_state_reached"))
        note.update(time_course_t_end=t_end, steady_state_reached=reached)
        if not reached:
            note["refused"] = (f"{note['steady_state_refused']} -- and the time course with "
                               f"forward sensitivities was not steady at t = {t_end:g}")
            self.steady.append(note)
            return SteadyRun(None, note["refused"], True)
        self.stats = stats
        self.steady.append(note)
        return SteadyRun(types.SimpleNamespace(
            concentrations=np.asarray(r.species, dtype=float)[-1],
            sensitivity=np.asarray(r.sensitivities, dtype=float)[-1],
            sensitivity_params=list(r.sensitivity_params)), None, True)

    def _condition(self, cond, sens: bool = True) -> Any:
        """One condition's raw result. ``sens`` False skips the sensitivities of a
        steady state (a time course integrates them with the state regardless)."""
        if cond.steady_state:
            return self._steady_state(cond, sens)
        sens_on = bool(self.params)
        sample, lead = _sample_times(cond.times)
        if cond.preeq:
            for p, v in cond.preeq_parameters.items():
                self.model.set_param(p, v)
            self.model.reset()
            self._set_species(cond, preeq=True)
            r = self.sim.run(t_span=(0.0, float(self.proto["preeq_max_time"])), n_points=2,
                             steady_state=True, rtol=self.rtol, atol=self.atol)
            self._note_stats(r, steady=True)
            stats = dict(getattr(r, "solver_stats", None) or {})
            reached = bool(stats.get("steady_state_reached"))
            self.preeq.append({"condition": cond.id, "steady_state_reached": reached,
                               "t_end": float(np.asarray(r.time)[-1])})
            if not reached:
                raise RuntimeError(
                    f"UNSUPPORTED: bngsim did not reach a steady state in the pre-equilibration "
                    f"{cond.preeq!r} of {cond.sim!r} within {self.proto['preeq_max_time']:g} "
                    f"(solver_stats steady_state_reached false; a model that reads the clock or "
                    f"has an event is never marked steady, bngsim issue #710)")
            for p, v in cond.parameters.items():
                self.model.set_param(p, v)
            self._set_species(cond)
            extra = {"carry_sensitivities": True} if sens_on else {}
            try:
                result = self.sim.run(sample_times=sample, rtol=self.rtol, atol=self.atol,
                                      **extra)
            except Exception as exc:
                # bngsim 0.19.0's refusal is BNGsim's result; any other failure
                # (later bngsim's error for a row it was not given) stays an exception.
                if extra and cond.species and _BNGSIM_NO_SEED in str(exc):
                    raise RuntimeError(
                        f"UNSUPPORTED: bngsim will not carry forward sensitivities across "
                        f"the species reset of the simulation condition {cond.sim!r} "
                        f"({sorted(cond.species)[:3]}) after its pre-equilibration "
                        f"{cond.preeq!r}: {exc}") from exc
                raise
        else:
            self._start(cond)
            result = self.sim.run(sample_times=sample, rtol=self.rtol, atol=self.atol)
        self._note_stats(result)
        return result, lead

    def _note_stats(self, result, steady: bool = False) -> None:
        """Keep ``result``'s solver counters for ``config``: a time course's, or with
        ``steady`` an integration to a steady state's (an engine built without
        ``__init__``, as a test may, starts its lists here)."""
        name = "steady_stats" if steady else "run_stats"
        if not hasattr(self, name):
            setattr(self, name, [])
        getattr(self, name).append(getattr(result, "solver_stats", None))

    def run(self, conditions: list[int] | None = None):
        """The raw results of some conditions (every one by default), in order."""
        self.preeq, self.steady, self.run_stats, self.steady_stats = [], [], [], []
        conds = self.prep["petab"].conditions
        ks = range(len(conds)) if conditions is None else conditions
        return [self._condition(conds[k]) for k in ks]

    def run_timed(self, conditions: list[int]) -> tuple[list[Any], list[float], list[bool]]:
        """``run`` of ``conditions``, with each one's seconds and whether its
        sensitivities were sought from the time course to the steady state
        (``steady_state`` refused them: ``_time_course_to_steady``)."""
        self.preeq, self.steady, self.run_stats, self.steady_stats = [], [], [], []
        conds = self.prep["petab"].conditions
        out, seconds, course = [], [], []
        for k in conditions:
            seen = len(self.steady)
            t0 = time.perf_counter()
            out.append(self._condition(conds[k]))
            seconds.append(time.perf_counter() - t0)
            course.append(any(n.get("steady_state_refused") for n in self.steady[seen:]))
        return out, seconds, course

    def stream(self, conditions: list[int], sens: set[int] | None = None):
        """``(k, x, s)`` for each of ``conditions`` in turn: the condition's states and
        sensitivities as ``tensors`` gives them, one condition held at a time. With
        ``sens``, a steady state outside it is solved without sensitivities (NaN)."""
        self.preeq, self.steady, self.run_stats, self.steady_stats = [], [], [], []
        conds = self.prep["petab"].conditions
        for k in conditions:
            x, s = self.tensor(self._condition(conds[k], sens is None or k in sens))
            yield k, x, s

    def tensor(self, raw) -> tuple[np.ndarray, np.ndarray]:
        """One condition's states ``(n_t, n_x)`` and sensitivities ``(n_t, n_x, n_p)``;
        NaN for a steady state BNGsim refused."""
        n_x, n_p = len(self.columns), len(self.params)
        if isinstance(raw, SteadyRun):
            if raw.refused is not None:
                return np.full((1, n_x), np.nan), np.full((1, n_x, n_p), np.nan)
            ss = raw.result
            x = np.asarray(ss.concentrations, dtype=float)[self.columns][None, :] * self.factor
            if not self.params:
                return x, np.zeros((1, n_x, 0))
            if not raw.sens:
                # One read-only NaN block, shared by every condition solved without them.
                if self._no_sensitivities is None:
                    self._no_sensitivities = np.full((1, n_x, n_p), np.nan)
                    self._no_sensitivities.setflags(write=False)
                return x, self._no_sensitivities
            names = list(ss.sensitivity_params)
            if not self._asked_for(names):
                raise RuntimeError(f"bngsim returned steady-state sensitivities for "
                                   f"{names[:5]}..., not the {n_p} parameters asked for")
            s = np.asarray(ss.sensitivity, dtype=float)[self.columns, :][None, :, :]
            if getattr(ss, "linear_solver", None) is not None:
                self.stats = {"linear_solver_name": ss.linear_solver}
            return x, s * self.factor[None, :, None]
        result, lead = raw
        x = np.asarray(result.species, dtype=float)[lead, self.columns] * self.factor
        if not self.params:
            return x, np.zeros((x.shape[0], x.shape[1], 0))
        names = list(result.sensitivity_params)
        if not self._asked_for(names):
            raise RuntimeError(f"bngsim returned sensitivities for {names[:5]}..., not "
                               f"the {n_p} parameters asked for")
        s = np.asarray(result.sensitivities, dtype=float)[lead, self.columns, :]
        self.stats = dict(getattr(result, "solver_stats", None) or {})
        return x, s * self.factor[None, :, None]

    def _asked_for(self, names: list[str]) -> bool:
        """Whether ``names``, a result's ``sensitivity_params``, are the parameters of
        the set in order: by SBML id, or by the name BNGsim gave an id it renamed
        (``bngsim_names``), which is the name it reports."""
        return names == self.params or names == [self.param_name[p] for p in self.params]

    def tensors(self, results) -> tuple[list[np.ndarray], list[np.ndarray]]:
        X, S = [], []
        for raw in results:
            x, s = self.tensor(raw)
            X.append(x)
            S.append(s)
        return X, S

    def config(self) -> dict[str, Any]:
        from .ode import LINEAR_SOLVER_NAMES

        code = self.stats.get("linear_solver")
        out = {
            "input": self.input,
            "sensitivity_method": self.method,
            "codegen_backend": getattr(self.sim, "codegen_backend", None),
            "load_seconds": self.load_seconds,
            "codegen_seconds": self.codegen_seconds,
            "atol": sens.ATOL_FLOAT,
            # The Jacobian, and the counters of the last evaluation: CVODE's summed
            # over its conditions' time courses, and apart from those its solves to a
            # steady state (None without any; a Newton solve's steps as Newton steps).
            "jacobian": getattr(self.sim, "jacobian_strategy", None),
            "solver_stats": solver_stats(getattr(self, "run_stats", None) or []),
            "steady_solver_stats": solver_stats(getattr(self, "steady_stats", None) or []),
        }
        if "linear_solver" not in out and not self.params:
            code = (out["solver_stats"] or {}).get("linear_solver")
            out["linear_solver"] = (LINEAR_SOLVER_NAMES.get(code, f"kind_{code}")
                                    if code is not None else None)
        if self.params:
            out.update({
                "sens_deriv_budget": dict(SENS_DERIV_BUDGET),
                "analytic_sensitivity_rhs": bool(self.sim.has_analytic_sens_rhs),
                "sensitivity_rhs_decline": self.sim.sens_rhs_decline_reason,
                "linear_solver": LINEAR_SOLVER_NAMES.get(code, f"kind_{code}")
                if code is not None else self.stats.get("linear_solver_name"),
            })
        if self.preeq:
            out["preequilibration"] = self.preeq
        if self.steady:
            out["steady_state_conditions"] = self.steady
        return out


class SteadyRun:
    """BNGsim's steady state for one condition (with its sensitivities when
    ``sens``), or its refusal."""

    def __init__(self, result, refused: str | None, sens: bool = True):
        self.result, self.refused, self.sens = result, refused, sens


def _steady_counters(ss) -> dict[str, int]:
    """A BNGsim steady state's counters, as ``steady_stats`` keeps them: an
    integration's CVODE steps and right-hand-side evaluations, a Newton solve's steps
    as Newton steps (``SteadyStateResult.method_used``, ``n_steps``, ``n_rhs_evals``)."""
    out: dict[str, int] = {}
    n, rhs = getattr(ss, "n_steps", None), getattr(ss, "n_rhs_evals", None)
    if n is not None:
        newton = str(getattr(ss, "method_used", "") or "") == "newton"
        out["n_newton_steps" if newton else "n_steps"] = int(n)
    if rhs is not None:
        out["n_rhs_evals"] = int(rhs)
    return out


def _steady_note(ss) -> dict[str, Any]:
    """What the record keeps of one BNGsim steady state."""
    out: dict[str, Any] = {"converged": bool(ss.converged)}
    for a in ("method_used", "n_steps", "residual", "continued_run_distance",
              "sens_jacobian_source", "sens_dfdp_source", "sens_output_source"):
        v = getattr(ss, a, None)
        if isinstance(v, (float, np.floating)):
            v = float(v) if np.isfinite(v) else str(v)
        elif isinstance(v, (np.integer,)):
            v = int(v)
        if v not in (None, ""):
            out[a] = v
    return out


def steady_summary(notes: list[dict[str, Any]], keep: int = 5) -> dict[str, Any]:
    """An engine's steady states over its conditions: how many it solved, how many it
    refused (the first few in its own words), where it took the sensitivities from
    (BNGsim: ``steady_state``, the time course its refusal names, or none asked
    for), and how it solved them."""
    refused = [n for n in notes if n.get("refused")]
    out: dict[str, Any] = {"conditions": len(notes), "solved": len(notes) - len(refused),
                           "refused": len(refused)}
    if refused:
        out["refusals"] = [{"condition": n["condition"], "reason": str(n["refused"])[:1200]}
                           for n in refused[:keep]]
    declined = [n for n in notes if n.get("steady_state_refused")]
    if declined:
        out["steady_state_sensitivities_refused"] = len(declined)
        out["steady_state_refusals"] = [
            {"condition": n["condition"], "reason": str(n["steady_state_refused"])[:1200]}
            for n in declined[:keep]]
    for key in ("sensitivities", "method_used", "sens_jacobian_source", "sens_dfdp_source",
                "sens_output_source"):
        counts: dict[str, int] = {}
        for n in notes:
            if key in n:
                counts[str(n[key])] = counts.get(str(n[key]), 0) + 1
        if counts:
            out[key] = counts
    for key in ("residual", "continued_run_distance", "time_course_t_end"):
        vals = [n[key] for n in notes if isinstance(n.get(key), (int, float))]
        if vals:
            out[f"max_{key}"] = float(max(vals))
    steps = [n["n_steps"] for n in notes if isinstance(n.get("n_steps"), int)]
    if steps:
        out["n_steps"] = {"median": float(np.median(steps)), "max": int(max(steps))}
    return out


def _unscale(sx: np.ndarray, values: np.ndarray, scales: list[str]) -> np.ndarray:
    """AMICI's sensitivities on each parameter's PEtab scale, back on a linear one
    (axis -1 is the parameter axis)."""
    factor = np.ones(len(values))
    for k, (v, s) in enumerate(zip(values, scales)):
        if s == "log10":
            factor[k] = 1.0 / (v * np.log(10.0))
        elif s == "log":
            factor[k] = 1.0 / v
    return sx * factor


# AMICI at a steady state (a problem with t = inf measurements). AMICI integrates the
# state and its sensitivities to the steady state together (steady-state computation
# and sensitivity modes integrationOnly: AMICI's defaults, set here so that the record
# names them and a change of default does not move them), and never runs its Newton
# solver: Newton's method alone can converge on a non-physical steady state. Nor does
# it take the sensitivities from the linear system at the steady state alone: on
# Froehlich_CellSystems2018 at SHP77 that left three columns up to 4.4 times the
# column tolerance from BNGsim's, where AMICI's integrated ones agree with BNGsim's to
# 5.6e-7 (issue #67). The integration costs some 800-950 s a condition there, against
# 2.7 s for the linear system (amici_steady_state_seconds plans it). With these modes,
# AMICI's adjoint (timing only) integrates at the steady state too.
# AMICI's steady-state check is a rate test with tolerances 100 times the run's
# (steady_state_tolerance_factor 100). On Froehlich its states at that check are short
# of the steady state (at HT144 they are up to 0.3% from BNGsim's root), which a column
# verdict at 1e-3 would read as a difference. At a factor of 1e-3 its states are 3e-8
# from BNGsim's root at HT144. So the harness tightens the state's check. The
# sensitivities' check keeps AMICI's default factor (100 times the run's tolerances),
# recorded beside it.
AMICI_STEADY_STATE = {"tolerance_factor": 1e-3,
                      "computation_mode": "integrationOnly",
                      "sensitivity_mode": "integrationOnly"}


def _amici_enum(ss, enum: str, member: str):
    """An AMICI enum member, from its enum class or its flat SWIG constant."""
    e = getattr(ss, enum, None)
    if e is not None and hasattr(e, member):
        return getattr(e, member)
    import amici

    return getattr(amici._installation.amici, f"{enum}_{member}")


def _set_amici_steady_state(model, ss) -> None:
    """``AMICI_STEADY_STATE``'s modes, on an AMICI model (its tolerance factor goes on
    each solver: ``AmiciPetab._solver``)."""
    model.set_steady_state_computation_mode(_amici_enum(
        ss, "SteadyStateComputationMode", AMICI_STEADY_STATE["computation_mode"]))
    model.set_steady_state_sensitivity_mode(_amici_enum(
        ss, "SteadyStateSensitivityMode", AMICI_STEADY_STATE["sensitivity_mode"]))


# What AMICI's PEtab importer is given to compile a problem (the keywords
# import_petab_problem passes on to import_model_sbml, which the store keys on).
AMICI_PETAB_IMPORTER = "amici.importers.petab.v1 import_model_sbml"
AMICI_PETAB_OPTIONS: dict[str, Any] = {"generate_sensitivity_code": True,
                                       "non_estimated_parameters_as_constants": True,
                                       "hybridization": None, "jax": False}


class AmiciPetab:
    """AMICI's PEtab importer on the problem (see the module docstring). Built once
    (code generation and the C++ compile: ``codegen_seconds``) for some of the
    harness's conditions (every one by default: a part builds its own), then each run
    is ``simulate_petab`` of some of them at the nominal parameters, with forward
    sensitivities at the protocol's tolerances."""

    NAME = "amici"

    def __init__(self, prep: dict[str, Any], workdir: Path, *, adjoint: bool = False,
                 conditions: list[int] | None = None):
        import amici.sim.sundials as ss
        import petab.v1 as petab
        from amici.importers.petab.v1 import import_petab_problem
        from amici.sim.sundials.petab.v1 import create_edatas
        from amici.sim.sundials.petab.v1._parameter_mapping import create_parameter_mapping

        import logging

        # AMICI's PEtab mapping logs every condition at DEBUG; a job log needs none of it.
        logging.getLogger("amici").setLevel(logging.WARNING)
        self._ss = ss
        self.prep, self.proto = prep, prep["proto"]
        f = prep["files"]
        self.problem = petab.Problem.from_files(
            sbml_file=str(f["sbml"]), condition_file=str(f["conditions"]),
            measurement_file=str(f["measurements"]), parameter_file=str(f["parameters"]),
            observable_files=[str(f["observables"])])
        outdir = Path(workdir) / "amici_petab_model"

        def compile(module: str, out: Path) -> None:
            # What import_petab_problem(compile_=True) compiles, without its import:
            # the import is the load, timed apart, on a miss as on a hit.
            from amici.importers.petab.v1._sbml_import import import_model_sbml

            Path(out).mkdir(parents=True, exist_ok=True)
            import_model_sbml(petab_problem=self.problem, model_name=module,
                              output_dir=str(out), **AMICI_PETAB_OPTIONS)

        def load(module: str, directory: Path):
            # The importer's own import of a compiled model: the module, its model, and
            # AMICI's check of the model against the problem.
            return import_petab_problem(self.problem, output_dir=str(directory),
                                        model_name=module, compile_=False)

        # Built from every PEtab table (the SBML and what the importer adds to it), under
        # a module name of its own per build; imported from the store of compiled models
        # when it holds this build (bench.amici_cache), else compiled in the job's
        # scratch, stored and imported.
        self.build = amici_cache.build(
            inputs={k: f[k] for k in ("sbml", "conditions", "measurements", "parameters",
                                      "observables")},
            sbml=f["sbml"], options={"importer": AMICI_PETAB_IMPORTER, **AMICI_PETAB_OPTIONS},
            module="bench_petab_", unique_module=True, outdir=outdir, compile=compile,
            load=load, label=Path(f["sbml"]).name)
        self.codegen_seconds = self.build.compile_seconds
        t1 = time.perf_counter()
        self.model = self.build.loaded
        every = self.problem.get_simulation_conditions_from_measurement_df()
        # AMICI's conditions in the harness's order, by (pre-equilibration, simulation).
        order = {}
        cols = list(every.columns)
        for i, r in every.reset_index(drop=True).iterrows():
            pre = r["preequilibrationConditionId"] if "preequilibrationConditionId" in cols \
                else None
            order[(pre or None, r["simulationConditionId"])] = i
        hc = prep["petab"].conditions
        self.harness = list(range(len(hc))) if conditions is None else list(conditions)
        self.local = {k: i for i, k in enumerate(self.harness)}
        self.conditions = every.iloc[[order[(hc[k].preeq, hc[k].sim)]
                                      for k in self.harness]].reset_index(drop=True)
        self.mapping = create_parameter_mapping(petab_problem=self.problem,
                                                simulation_conditions=self.conditions,
                                                scaled_parameters=True,
                                                amici_model=self.model)
        self.edatas = create_edatas(amici_model=self.model, petab_problem=self.problem,
                                    simulation_conditions=self.conditions)
        self.load_seconds = self.build.load_seconds + time.perf_counter() - t1
        self.adjoint = adjoint
        state_ids = list(self.model.get_state_ids())
        pos = {s: i for i, s in enumerate(state_ids)}
        missing = [s for s in prep["states"] if s not in pos]
        if missing:
            raise RuntimeError(f"AMICI has no state for {missing[:3]}")
        self.idx = [pos[s] for s in prep["states"]]
        free = list(self.model.get_free_parameter_ids())
        self.free = free
        self.covered = np.array([p in free for p in prep["params"]], bool)
        self.pidx = [free.index(p) for p, c in zip(prep["params"], self.covered) if c]
        self.uncovered = {p: "not a free parameter of AMICI's PEtab model"
                          for p, c in zip(prep["params"], self.covered) if not c}
        self.obs_ids = list(self.model.get_observable_ids())
        self.steady: list[dict[str, Any]] = []
        # Conditions measured at t = inf: AMICI_STEADY_STATE (a problem without them,
        # pre-equilibrated ones included, keeps AMICI's defaults: the same modes, at
        # AMICI's own tolerance factor).
        self.steady_state = any(prep.get("steady") or [])
        if self.steady_state:
            _set_amici_steady_state(self.model, ss)

    def _solver(self, method, full: bool = True, sensitivities: bool = True):
        ss = self._ss
        solver = self.model.create_solver()
        solver.set_relative_tolerance(float(self.proto["rtol"]))
        solver.set_absolute_tolerance(float(self.proto["atol"]))
        solver.set_max_steps(int(self.proto.get("max_steps", 100000)))
        if self.steady_state:
            solver.set_steady_state_tolerance_factor(AMICI_STEADY_STATE["tolerance_factor"])
        if sensitivities:
            solver.set_sensitivity_order(ss.SensitivityOrder.first)
            solver.set_sensitivity_method(method)
        else:
            solver.set_sensitivity_order(ss.SensitivityOrder.none)
        if not full:
            # The likelihood and its gradient only: no state or sensitivity arrays.
            solver.set_return_data_reporting_mode(ss.RDataReporting.likelihood)
        return solver

    def run(self, conditions: list[int] | None = None, *, full: bool = True,
            sensitivities: bool = True):
        """``simulate_petab`` of some of this build's conditions (every one by
        default); ``full`` False returns only their likelihood and its gradient, and
        ``sensitivities`` False the likelihood alone. The result's
        ``harness_conditions`` lists them, in the order of its ReturnDatas."""
        from amici.sim._parameter_mapping import ParameterMapping
        from amici.sim.sundials.petab.v1 import simulate_petab

        ss = self._ss
        ks = self.harness if conditions is None else list(conditions)
        idx = [self.local[k] for k in ks]
        method = ss.SensitivityMethod.adjoint if self.adjoint else ss.SensitivityMethod.forward
        whole = idx == list(range(len(self.harness)))
        res = simulate_petab(
            self.problem, amici_model=self.model,
            solver=self._solver(method, full, sensitivities),
            simulation_conditions=self.conditions if whole else self.conditions.iloc[idx],
            edatas=self.edatas if whole else [self.edatas[i] for i in idx],
            parameter_mapping=self.mapping if whole else ParameterMapping(
                [self.mapping[i] for i in idx]),
            scaled_parameters=False, failfast=False)
        res["harness_conditions"] = ks
        hc = self.prep["petab"].conditions
        for k, rd in zip(ks, res["rdatas"]):
            if hc[k].steady_state:
                self.steady.append(_amici_steady_note(hc[k].id, rd))
        bad = [(hc[k].id, int(r.status)) for k, r in zip(ks, res["rdatas"]) if r.status != 0]
        if bad:
            raise RuntimeError(f"AMICI simulation failed for {len(bad)} of {len(ks)} "
                               f"condition(s) (condition, status): {bad[:5]}")
        self._require_finite_likelihood(res)
        return res

    def add_stats(self, res) -> None:
        """Add the CVODES counters of ``res``'s ReturnDatas to this engine's
        (``config``): its forward problems' and, apart from those, its integrations to
        a steady state (pre- and post-equilibrations, ``amici_steady_stats``); called
        outside any timed region."""
        self.solver_stats = merge_solver_stats(
            getattr(self, "solver_stats", None),
            amici_solver_stats(res["rdatas"], backward=self.adjoint))
        self.steady_solver_stats = merge_solver_stats(
            getattr(self, "steady_solver_stats", None),
            amici_steady_stats(res["rdatas"], backward=self.adjoint))

    def _require_finite_likelihood(self, res) -> None:
        """Raise unless every likelihood and gradient component AMICI reported in
        ``res`` is finite. ``llh_check`` reads a non-finite reference as "no reference
        value" and ``gradient_check`` skips a non-finite component, so a NaN with a
        success status (AMICI-dev/AMICI#3513) would otherwise pass unseen. The
        states, sensitivities and observables are checked where they are read
        (``tensors``, ``observables``)."""
        hc = self.prep["petab"].conditions
        for k, rd in zip(res["harness_conditions"], res["rdatas"]):
            require_finite_amici("llh", rd.llh, where=f" of condition {hc[k].id}")
        require_finite_amici("llh", res["llh"], where=" of the problem")
        sllh = res.get("sllh") or {}
        require_finite_amici("sllh", [float(v) for v in sllh.values()],
                             where=" of the problem")

    def tensors(self, res) -> tuple[list[np.ndarray], list[np.ndarray]]:
        """The states and sensitivities of ``res``'s conditions, in its order."""
        X, S = [], []
        params = self.prep["params"]
        scales = [self.prep["petab"].scales.get(p, "lin") for p in params]
        values = self.prep["values"]
        hc = self.prep["petab"].conditions
        for k, rd in zip(res["harness_conditions"], res["rdatas"]):
            c = hc[k]
            ts = np.asarray(rd.ts, dtype=float)
            # Every state and sensitivity AMICI returned for the condition, at every
            # output time, must be finite (AMICI-dev/AMICI#3513), not only the ones
            # read below.
            require_finite_amici("rdata.x", rd.x, times=ts, where=f" of condition {c.id}")
            require_finite_amici("rdata.sx", rd.sx, times=ts, where=f" of condition {c.id}")
            it = np.searchsorted(ts, c.times)
            x = np.asarray(rd.x, dtype=float)[it][:, self.idx]
            sx = np.asarray(rd.sx, dtype=float)  # (nt, len(plist), nx)
            cols = self._plist_columns(k, sx.shape[1])
            s = np.full((len(it), len(self.idx), len(params)), np.nan)
            s_cov = np.transpose(sx[it][:, cols, :], (0, 2, 1))[:, self.idx, :]
            s[:, :, self.covered] = _unscale(
                s_cov, values[self.covered], [sc for sc, cv in zip(scales, self.covered) if cv])
            X.append(x)
            S.append(s)
        return X, S

    def _plist_columns(self, k: int, width: int) -> list[int]:
        """The columns of harness condition ``k``'s ``sx``/``sy`` that hold the covered
        parameters: AMICI's PEtab simulation differentiates, per condition, only the
        model parameters its ``ExpData.plist`` names (those mapped to estimated
        PEtab parameters there)."""
        plist = [int(i) for i in self.edatas[self.local[k]].plist]
        if len(plist) != width:
            raise RuntimeError(f"AMICI's sensitivities have {width} parameters, its plist "
                               f"{len(plist)}")
        out = []
        for f in self.pidx:
            if f not in plist:
                raise RuntimeError(f"AMICI does not differentiate {self.free[f]} in its "
                                   f"condition {k}")
            out.append(plist.index(f))
        return out

    def observables(self, res, rows: list[int] | None = None) -> tuple[np.ndarray, np.ndarray]:
        """AMICI's own observable value and sensitivities at the measurement rows of
        ``res``'s conditions (or at ``rows``, all of them among those), NaN at the
        others."""
        prep = self.prep
        all_rows = prep["petab"].rows
        at = {k: i for i, k in enumerate(res["harness_conditions"])}
        if rows is None:
            rows = [j for j, row in enumerate(all_rows) if row.condition in at]
        y = np.full(len(all_rows), np.nan)
        sy = np.full((len(all_rows), len(prep["params"])), np.nan)
        scales = [prep["petab"].scales.get(p, "lin") for p, c in
                  zip(prep["params"], self.covered) if c]
        for j in rows:
            row = all_rows[j]
            rd = res["rdatas"][at[row.condition]]
            ts = np.asarray(rd.ts, dtype=float)
            it = int(np.searchsorted(ts, row.time))
            io = self.obs_ids.index(row.observable)
            y[j] = float(np.asarray(rd.y)[it, io])
            sy_all = np.asarray(rd.sy, dtype=float)
            s = sy_all[it, self._plist_columns(row.condition, sy_all.shape[1]), io]
            sy[j, self.covered] = _unscale(s, prep["values"][self.covered], scales)
        # NaN marks a row no condition of ``res`` measures; at the rows read, AMICI's
        # observable and its sensitivities must be finite (AMICI-dev/AMICI#3513).
        require_finite_amici("rdata.y", y[rows], where=" at the measurement rows")
        require_finite_amici("rdata.sy", sy[np.ix_(rows, np.flatnonzero(self.covered))],
                             where=" at the measurement rows")
        return y, sy

    def likelihood(self, res) -> dict[str, Any]:
        sllh = res.get("sllh") or {}
        grad = np.array([float(sllh.get(p, np.nan)) for p in self.prep["params"]])
        return {"llh": float(res["llh"]), "gradient": grad}

    def condition_llh(self, res) -> dict[int, float]:
        """AMICI's log-likelihood of each of ``res``'s conditions' measurements (its
        ReturnData's own), by harness condition."""
        return {k: float(rd.llh) for k, rd in zip(res["harness_conditions"], res["rdatas"])}

    def steady_modes(self) -> dict[str, str]:
        """AMICI's steady-state computation and sensitivity modes, by name."""
        ss = self._ss
        out = {}
        for what, enum in (("computation", "SteadyStateComputationMode"),
                           ("sensitivity", "SteadyStateSensitivityMode")):
            e = getattr(ss, enum, None)
            get = getattr(self.model, f"get_steady_state_{what}_mode", None)
            if e is None or get is None:
                continue
            names = {int(getattr(e, n)): n for n in dir(e)
                     if not n.startswith("_") and isinstance(getattr(e, n), int)
                     and n[0].islower() and n not in ("real", "imag", "numerator",
                                                      "denominator")}
            v = int(get())
            out[what] = names.get(v, str(v))
        return out

    def config(self) -> dict[str, Any]:
        solver = self._solver(self._ss.SensitivityMethod.adjoint if self.adjoint
                              else self._ss.SensitivityMethod.forward)
        out = {
            "importer": "amici.importers.petab.v1 (petab " + str(_petab_identity()) + ")",
            "version": env.amici_version(),
            "integrator": "CVODES BDF, forward sensitivities" if not self.adjoint
            else "CVODES BDF, adjoint sensitivities",
            "sensitivities": "on the PEtab parameter scale, put back on a linear one",
            "not_differentiated": self.uncovered,
            "load_seconds": self.load_seconds,
            # The compile (measured here, or when the stored build was made) and
            # whether it came from the store: ``bench.amici_cache``.
            **self.build.fields(),
            "integrator_settings": amici_solver_settings(solver),
            # Summed over the evaluations ``add_stats`` was given: the forward
            # problems', and apart from those the integrations to a steady state.
            "solver_stats": getattr(self, "solver_stats", None),
            "steady_solver_stats": getattr(self, "steady_solver_stats", None),
        }
        if self.steady:
            out["steady_state_modes"] = self.steady_modes()
            out["steady_state_tolerance_factor"] = AMICI_STEADY_STATE["tolerance_factor"]
            # The sensitivities' check at the steady state: AMICI's default, as it reads.
            out["steady_state_sensi_tolerance_factor"] = float(
                solver.get_steady_state_sensi_tolerance_factor())
            out["steady_state_conditions"] = self.steady
        return out


def _amici_steady_note(cid: str, rd) -> dict[str, Any]:
    """What the record keeps of one AMICI steady state (its postequilibration): the
    status of its Newton solve, its integration and its Newton solve after that, and
    the steps each took."""
    note: dict[str, Any] = {"condition": cid}
    try:
        status = [int(s) for s in np.asarray(rd.posteq_status).ravel()]
        steps = [int(s) for s in np.asarray(rd.posteq_numsteps).ravel()]
        note["posteq_status"] = status
        note["posteq_numsteps"] = steps
        note["method_used"] = "+".join(n for n, s in zip(("newton", "integration", "newton"),
                                                         status) if s != 0) or "none"
        wrms = float(rd.posteq_wrms)
        note["residual"] = wrms if np.isfinite(wrms) else str(wrms)
    except Exception as exc:  # noqa: BLE001 - a diagnostic, not part of the verdict
        note["posteq"] = f"unreadable: {type(exc).__name__}: {exc}"[:200]
    if int(rd.status) != 0:
        note["refused"] = f"AMICI status {int(rd.status)}"
    return note


class RoadRunnerPetab:
    """libRoadRunner applying each condition as the harness reads it: the run's own
    state, every parameter of the condition set (``resetAll`` first, so nothing of
    the last condition stays), ``reset()`` (initial assignments follow the
    parameters), the condition's species, then a run from t = 0. A
    pre-equilibration is integrated to ``preeq_max_time`` and its largest scaled
    rate of change recorded, and so is a condition measured at t = inf, whose state at
    ``preeq_max_time`` is its steady state. Species are selected by SBML semantics (an
    amount for a species with ``hasOnlySubstanceUnits``, a concentration otherwise)."""

    def __init__(self, prep: dict[str, Any], *, rtol: float, atol: float):
        roadrunner = env.import_roadrunner()

        self.prep = prep
        info = prep["petab"].model
        t0 = time.perf_counter()
        self.rr = roadrunner.RoadRunner(str(prep["files"]["sbml"]))
        self.load_seconds = time.perf_counter() - t0
        self.rr.setIntegrator("cvode")
        integ = self.rr.getIntegrator()
        integ.setValue("relative_tolerance", float(rtol))
        integ.setValue("absolute_tolerance", float(atol))
        integ.setValue("maximum_num_steps", 1_000_000)
        self.sel = [s if info["species"][s]["hosu"] else f"[{s}]" for s in prep["states"]]
        self.rr.timeCourseSelections = ["time"] + self.sel
        self.preeq_residual: list[float] = []
        self.steady_residual: list[float] = []

    def _residual(self) -> float:
        """How far from steady an integration ended: the largest rate of change of a
        floating species over its concentration (a diagnostic, not part of a result)."""
        try:
            rr = self.rr
            rates = np.abs(np.asarray(rr.model.getFloatingSpeciesConcentrationRates(),
                                      dtype=float))
            state = np.abs(np.asarray(rr.model.getFloatingSpeciesConcentrations(),
                                      dtype=float))
            return float(np.max(rates / np.maximum(state, 1e-12))) if rates.size else 0.0
        except Exception:  # noqa: BLE001 - not part of the result
            return float("nan")

    def _set(self, params: dict[str, float], species: dict[str, float]) -> None:
        info = self.prep["petab"].model
        for p, v in params.items():
            self.rr[p] = float(v)
        for s, v in species.items():
            self.rr[s if info["species"][s]["hosu"] else f"[{s}]"] = float(v)

    def solve(self, cond, over: dict[str, float] | None = None) -> np.ndarray:
        """One condition's states, with the parameters of ``over`` moved (and so a
        species whose cell names one of them)."""
        over = over or {}
        rr = self.rr
        rr.resetAll()

        def species(values: dict[str, float], named: dict[str, str]) -> dict[str, float]:
            return {s: over.get(named.get(s, ""), v) for s, v in values.items()}

        if cond.preeq:
            self._set({**cond.preeq_parameters, **over}, {})
            rr.reset()
            self._set({}, species(cond.preeq_species, cond.preeq_species_parameters))
            rr.simulate(0.0, float(self.prep["proto"]["preeq_max_time"]), 2)
            self.preeq_residual.append(self._residual())
            self._set({**cond.parameters, **over},
                      species(cond.species, cond.species_parameters))
        else:
            self._set({**cond.parameters, **over}, {})
            rr.reset()
            self._set({}, species(cond.species, cond.species_parameters))
        if cond.steady_state:
            out = np.asarray(rr.simulate(0.0, float(self.prep["proto"]["preeq_max_time"]), 2),
                             dtype=float)
            self.steady_residual.append(self._residual())
            return out[-1:, 1:]
        sample, rows = _sample_times(cond.times)
        out = np.asarray(rr.simulate(times=sample), dtype=float)
        return out[rows, 1:]

    def config(self) -> dict[str, Any]:
        out = {"integrator": "cvode", "version": env.roadrunner_identity().get("version"),
               "output": "SBML semantics (amount if hasOnlySubstanceUnits, else concentration)",
               "load_seconds": self.load_seconds,
               # Its integrator's settings; libRoadRunner exposes no step counters.
               "integrator_settings": roadrunner_settings(self.rr)}
        if self.preeq_residual:
            out["preeq_max_scaled_rate"] = max(self.preeq_residual)
        if self.steady_residual:
            out["steady_state_max_scaled_rate"] = max(self.steady_residual)
            out["steady_state_solves"] = len(self.steady_residual)
        return out


class FdRoadRunner:
    """Central finite differences of libRoadRunner's solves at steps ``h`` and
    ``h/2`` (``bench.sensitivity``), per condition, at ``fd_rtol``/``fd_atol``: on
    the verdict's conditions, moving the sample's parameters (every one, without a
    sample). A parameter not moved is NaN and not covered."""

    NAME = "fd_roadrunner"

    def __init__(self, prep: dict[str, Any]):
        proto = prep["proto"]
        self.prep = prep
        self.engine = RoadRunnerPetab(prep, rtol=float(proto["fd_rtol"]),
                                      atol=float(proto["fd_atol"]))
        self.h = float(proto["fd_step"])
        moved = set(prep["fd_params"])
        self.covered = np.array([p in moved for p in prep["params"]], bool)

    def solve(self, c: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Condition ``c``'s states and the two steps' sensitivities."""
        prep = self.prep
        cond = prep["petab"].conditions[c]
        x0 = self.engine.solve(cond)
        sf = np.full((*x0.shape, len(prep["params"])), np.nan)
        sc = np.full_like(sf, np.nan)
        for k, (p, v) in enumerate(zip(prep["params"], prep["values"])):
            if not self.covered[k]:
                continue
            d = {}
            for step in (self.h, self.h / 2):
                up = self.engine.solve(cond, {p: v * (1 + step)})
                dn = self.engine.solve(cond, {p: v * (1 - step)})
                d[step] = (up - dn) / (2 * step * v)
            sc[:, :, k], sf[:, :, k] = d[self.h], d[self.h / 2]
        return x0, sf, sc

    def run(self, conditions: list[int] | None = None) -> tuple[list, list, list]:
        """Per condition of the problem, its states and the two steps' sensitivities;
        None for a condition not solved (outside the verdict, or not among
        ``conditions``)."""
        prep = self.prep
        n = len(prep["petab"].conditions)
        X: list = [None] * n
        fine: list = [None] * n
        coarse: list = [None] * n
        for c in prep["verdict"] if conditions is None else conditions:
            X[c], fine[c], coarse[c] = self.solve(c)
        return X, fine, coarse

    def config(self) -> dict[str, Any]:
        p = self.prep["proto"]
        return {**self.engine.config(), "method": "central differences at h and h/2",
                "fd_step": self.h, "fd_rtol": p["fd_rtol"], "fd_atol": p["fd_atol"]}


# --------------------------------------------------------------------------- #
# Outputs and verdicts
# --------------------------------------------------------------------------- #
def output_tensors(prep: dict[str, Any], X: list[np.ndarray], S: list[np.ndarray],
                   y_rows: np.ndarray, sy_rows: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """``(sig, y)``: the semi-scaled sensitivities ``(n_T, n_out, n_p)`` and values
    ``(n_T, n_out)`` of the states then the observables, the verdict's conditions
    end to end; an observable's cell holds its measurement row's value, zero where
    no row. ``X`` and ``S`` are per condition of the problem."""
    Xc = np.concatenate([X[k] for k in prep["verdict"]])
    Sc = np.concatenate([S[k] for k in prep["verdict"]])
    n_T, n_x = Xc.shape
    n_o, n_p = len(prep["observables"]), len(prep["params"])
    yo, so = np.zeros((n_T, n_o)), np.zeros((n_T, n_o, n_p))
    for j, t, o in prep["cells"]:
        yo[t, o] = y_rows[j]
        so[t, o] = sy_rows[j]
    sig = sv.scaled(np.concatenate([Sc, so], axis=1), prep["scales"])
    return sig, np.concatenate([Xc, yo], axis=1)


class Run:
    """One engine's outputs, as the verdict reads them."""

    def __init__(self, sig: np.ndarray, y: np.ndarray, covered: np.ndarray,
                 estimate: np.ndarray | None = None):
        self.sig, self.y = sig, y
        self.y_peak = np.max(np.where(np.isfinite(y), np.abs(y), 0.0), axis=0)
        self.covered = np.asarray(covered, bool)
        self.estimate = estimate


def judge(a: Run, b: Run, atol: float) -> sv.Comparison:
    y_peak = np.fmax(a.y_peak, b.y_peak)
    judged = np.broadcast_to(a.covered & b.covered, a.sig.shape[1:]).copy()
    for this, other in ((a, b), (b, a)):
        if this.estimate is not None:
            judged &= sv.fd_resolved(this.estimate, other.sig, this.sig, y_peak, atol=atol,
                                     verdict=VERDICT)
    return sv.compare(a.sig, b.sig, y_peak, atol=atol, verdict=VERDICT, judged=judged)


def output_names(prep: dict[str, Any]) -> list[str]:
    return [*prep["states"], *(f"observable:{o}" for o in prep["observables"])]


def time_labels(prep: dict[str, Any]) -> np.ndarray:
    """The outputs' time axis as times (each condition's own, end to end)."""
    return np.concatenate(prep["times"])


def summary(c: sv.Comparison, prep: dict[str, Any], a: Run, b: Run) -> dict[str, Any]:
    out = c.summary(output_names(prep), prep["params"], time_labels(prep),
                    n_species=len(prep["states"]))
    if "worst" in out:
        t_index = int(c.worst_time[tuple(np.unravel_index(
            int(np.argmax(np.where(c.judged, c.errors, -1.0))), c.errors.shape))])
        k = int(np.searchsorted(prep["offsets"], t_index, side="right") - 1)
        out["worst"]["condition"] = prep["petab"].conditions[prep["verdict"][k]].id
        if not np.isfinite(out["worst"]["time"]):  # a steady state (JSON has no infinity)
            out["worst"]["time"] = "inf"
    n_x = len(prep["states"])
    out["trajectory_max_err_over_peak"] = sens.trajectory_error(
        a.y[:, :n_x], b.y[:, :n_x], float(prep["proto"]["atol"]))
    return out


def verdicts(prep: dict[str, Any], bn: Run, refs: dict[str, Run]
             ) -> tuple[dict[str, Any], dict[str, sv.Comparison]]:
    """BNGsim against each reference, with the refutation rule of ``sens.verdicts``."""
    atol = float(prep["proto"]["atol"])
    vs_bn = {name: judge(bn, run, atol) for name, run in refs.items()}
    out = {name: summary(c, prep, bn, refs[name]) for name, c in vs_bn.items()}
    for name, c in vs_bn.items():
        if c.passed or not c.judged.any():
            continue
        vouchers, by = [], []
        for other, c_other in vs_bn.items():
            if other == name:
                continue
            between = judge(refs[other], refs[name], atol)
            vouchers.append((c_other.judged & ~c_other.failing, between.failing))
            if (c_other.judged & ~c_other.failing & between.failing & c.failing).any():
                by.append(other)
        if sv.refuted(c.failing, vouchers):
            out[name]["refuted_by"] = sorted(by)
    return out, vs_bn


def coverage(prep: dict[str, Any], bn: Run, vs_bn: dict[str, sv.Comparison],
             verdict_json: dict[str, Any]) -> dict[str, Any]:
    judged = np.zeros(bn.sig.shape[1:], bool)
    for name, c in vs_bn.items():
        if c.passed and "refuted_by" not in verdict_json[name]:
            judged |= c.judged
    floor = sv.column_scale(np.zeros_like(bn.sig), np.zeros_like(bn.sig), bn.y_peak,
                            atol=float(prep["proto"]["atol"]), verdict=VERDICT)
    significant = sv.peak(bn.sig) >= floor
    missing = significant & ~judged
    return {"n_columns": int(judged.size), "n_significant": int(significant.sum()),
            "n_judged": int((significant & judged).sum()),
            "unjudged": [p for k, p in enumerate(prep["params"]) if missing[:, k].any()]}


def llh_check(bn: float, ref: float | None) -> dict[str, Any]:
    if ref is None or not np.isfinite(ref):
        return {"passed": None, "reason": "no reference value"}
    diff = abs(bn - ref)
    allowed = VERDICT["llh_atol"] + VERDICT["llh_rtol"] * abs(ref)
    return {"passed": bool(diff <= allowed), "bngsim": bn, "reference": ref,
            "abs_difference": diff, "allowed": allowed}


def amici_llh_refuted(checks: dict[str, Any]) -> bool:
    """Whether libRoadRunner refutes a likelihood disagreement between BNGsim and
    AMICI: its likelihood at nominal sides with BNGsim's. With a sample of
    conditions, libRoadRunner solves those only, so AMICI must disagree with BNGsim
    on them (``llh_vs_amici_sampled``) and agree on the rest
    (``llh_vs_amici_unsampled``), which no third engine solved."""
    rr_side = checks.get("llh_vs_fd_roadrunner_nominal", {}).get("passed") is True
    if "llh_vs_amici_sampled" in checks:
        rr_side = (rr_side and checks["llh_vs_amici_sampled"].get("passed") is False
                   and checks.get("llh_vs_amici_unsampled", {}).get("passed") is True)
    return rr_side


def gradient_check(bn: np.ndarray, ref: np.ndarray, scales: np.ndarray,
                   params: list[str], magnitude: np.ndarray | None = None) -> dict[str, Any]:
    """BNGsim's semi-scaled gradient ``p dL/dp`` against a reference's, as a fraction
    of the gradient's own size. At the nominal parameters -- the authors' fit --
    the gradient is near zero: a sum of the rows' contributions that cancel. So the
    size it is held to is the larger of its largest component and the largest
    sum of the absolute row contributions (``magnitude``, the likelihood's
    ``gradient_magnitude``): an error in the derivative of one row shows at that
    scale, the integrator's error in a cancelled sum does not."""
    a, b = np.asarray(ref, float) * scales, np.asarray(bn, float) * scales
    ok = np.isfinite(a)
    if not ok.any():
        return {"passed": None, "reason": "the reference differentiated no parameter"}
    peak = float(np.max(np.abs(b[ok])))
    size = peak
    if magnitude is not None:
        size = max(size, float(np.max(np.abs(np.asarray(magnitude, float) * scales))))
    if size == 0.0 or not np.isfinite(size):
        return {"passed": bool(np.allclose(a[ok], b[ok])), "max_rel_difference": None}
    rel = np.abs(a - b) / size
    k = int(np.nanargmax(np.where(ok, rel, -1.0)))
    err = float(rel[k])
    return {"passed": bool(err <= VERDICT["gradient_tol"]), "max_rel_difference": err,
            "worst_parameter": params[k], "tol": VERDICT["gradient_tol"],
            "n_parameters": int(ok.sum()), "semi_scaled_peak": peak, "semi_scaled_size": size}


# --------------------------------------------------------------------------- #
# The correctness job
# --------------------------------------------------------------------------- #
def _progress(msg: str) -> None:
    sens.progress(CAPABILITY, msg)


# AMICI runs a part's conditions in batches of this many, so its ReturnDatas (one
# condition's forward sensitivities of every state: 45 MB on Froehlich) stay few.
AMICI_BATCH = 25


def engine_conditions(prep: dict[str, Any], name: str) -> list[int]:
    """The conditions an engine solves, the verdict's first: only those for the
    finite differences, every one for the others."""
    verdict = list(prep["verdict"])
    if name == FdRoadRunner.NAME:
        return verdict
    chosen = set(verdict)
    return verdict + [k for k in range(len(prep["petab"].conditions)) if k not in chosen]


def sensitivity_conditions(prep: dict[str, Any]) -> set[int] | None:
    """The conditions BNGsim and AMICI solve with sensitivities: the verdict's where
    the gradient covers the sample (``prep["gradient_sampled"]``), else every one
    (None)."""
    return set(prep["verdict"]) if prep.get("gradient_sampled") else None


def engine_chunks(prep: dict[str, Any], name: str, k: int) -> list[list[int]]:
    """An engine's conditions dealt round-robin into ``k`` parts. The verdict's come
    first, so each part gets as even a share of the conditions solved with
    sensitivities as of the others."""
    conds = engine_conditions(prep, name)
    return [conds[i::k] for i in range(k)]


def _save_arrays(path: Path, arrays: dict[str, np.ndarray]) -> None:
    with open(path, "wb") as f:
        np.savez(f, **{k: np.asarray(v) for k, v in arrays.items()})


def _rows_of(prep: dict[str, Any], conds: list[int]) -> list[int]:
    return sorted(j for k in conds for j in prep["cond_rows"][k])


def _chunk_bngsim(prep: dict[str, Any], name: str, conds: list[int], arrays: Path):
    """BNGsim's configuration ``name`` on some conditions, one at a time: each one's
    states, the verdict's ones' sensitivities, and its rows' observables."""
    def fn(stage):
        t0 = time.perf_counter()
        stage("load + codegen (sensitivity RHS)")
        eng = BngsimPetab(prep, **CONFIGURATIONS[name])
        stage(f"first evaluation ({len(conds)} condition(s))")
        om = prep["output_model"]
        verdict = set(prep["verdict"])
        out = om.blank()
        n = len(prep["petab"].conditions)
        X: list = [None] * n
        S: list = [None] * n
        xs, ss_, s_conds = [], [], []
        t1 = time.perf_counter()
        for k, x, s in eng.stream(conds, sens=sensitivity_conditions(prep)):
            X[k], S[k] = x, s
            om.evaluate(X, S, rows=prep["cond_rows"][k], out=out)
            xs.append(x)
            if k in verdict:
                ss_.append(s)
                s_conds.append(k)
            X[k] = S[k] = None
        solve = time.perf_counter() - t1
        rows = _rows_of(prep, conds)
        n_x, n_p = len(prep["states"]), len(prep["params"])
        _save_arrays(arrays, {
            "conditions": np.array(conds, int), "s_conditions": np.array(s_conds, int),
            "x": np.concatenate(xs) if xs else np.zeros((0, n_x)),
            "s": np.concatenate(ss_) if ss_ else np.zeros((0, n_x, n_p)),
            "rows": np.array(rows, int), **{f: out[f][rows] for f in out}})
        config = {**eng.config(), "solve_seconds": solve,
                  "cold_seconds": amici_cache.cold_seconds(t0, eng)}
        return np.zeros(0), config
    return fn


def _chunk_amici(prep: dict[str, Any], conds: list[int], workdir: Path, arrays: Path):
    """AMICI on some conditions, in batches: the likelihood and its gradient of each
    batch (the likelihood alone outside the verdict where the gradient covers the
    sample), the verdict's conditions' states and sensitivities, and AMICI's own
    observables at their rows."""
    def fn(stage):
        t0 = time.perf_counter()
        stage("PEtab import + sensitivity code generation + C++ compile")
        eng = AmiciPetab(prep, workdir, conditions=conds)
        stage(f"first evaluation (simulate_petab, {len(conds)} condition(s))")
        verdict = set(prep["verdict"])
        full = [k for k in conds if k in verdict]
        lean = [k for k in conds if k not in verdict]
        n_x, n_p = len(prep["states"]), len(prep["params"])
        llh, grad = 0.0, np.zeros(n_p)
        per_condition: dict[int, float] = {}
        xs, ss_, x_conds = [], [], []
        y_rows = np.full(len(prep["petab"].rows), np.nan)
        sy_rows = np.full((len(prep["petab"].rows), n_p), np.nan)
        t1 = time.perf_counter()
        whole = len(conds) <= AMICI_BATCH and not lean
        batches = ([(None, True)] if whole else
                   [(full[i:i + AMICI_BATCH], True) for i in range(0, len(full), AMICI_BATCH)]
                   + [(lean[i:i + 8 * AMICI_BATCH], False)
                      for i in range(0, len(lean), 8 * AMICI_BATCH)])
        sampled_gradient = bool(prep.get("gradient_sampled"))
        for batch, keep in batches:
            differentiate = keep or not sampled_gradient
            res = eng.run(batch, full=keep, sensitivities=differentiate)
            if hasattr(eng, "add_stats"):  # recorded where the engine keeps counters
                eng.add_stats(res)
            lik = eng.likelihood(res)
            llh += lik["llh"]
            if differentiate:
                grad += lik["gradient"]
            per_condition.update(eng.condition_llh(res))
            if keep:
                X, S = eng.tensors(res)
                xs.extend(X)
                ss_.extend(S)
                x_conds.extend(res["harness_conditions"])
                y, sy = eng.observables(res)
                got = np.isfinite(y)
                y_rows[got], sy_rows[got] = y[got], sy[got]
            del res
        solve = time.perf_counter() - t1
        rows = _rows_of(prep, x_conds)
        _save_arrays(arrays, {
            "conditions": np.array(conds, int), "s_conditions": np.array(x_conds, int),
            "x": np.concatenate(xs) if xs else np.zeros((0, n_x)),
            "s": np.concatenate(ss_) if ss_ else np.zeros((0, n_x, n_p)),
            "rows": np.array(rows, int), "y": y_rows[rows], "sy": sy_rows[rows],
            "llh_conditions": np.array([per_condition[k] for k in conds]),
            "gradient": grad})
        config = {**eng.config(), "covered": [bool(c) for c in eng.covered],
                  "solve_seconds": solve, "cold_seconds": amici_cache.cold_seconds(t0, eng),
                  "llh": llh}
        return np.zeros(0), config
    return fn


def _chunk_fd(prep: dict[str, Any], conds: list[int], arrays: Path):
    """The finite differences on some of the verdict's conditions."""
    def fn(stage):
        t0 = time.perf_counter()
        stage("libRoadRunner load")
        eng = FdRoadRunner(prep)
        stage(f"perturbed solves ({len(conds)} condition(s))")
        om = prep["output_model"]
        n = len(prep["petab"].conditions)
        X: list = [None] * n
        fine: list = [None] * n
        coarse: list = [None] * n
        of, oc = om.blank(), om.blank()
        xs, fs, cs = [], [], []
        for c in conds:
            X[c], fine[c], coarse[c] = eng.solve(c)
            om.evaluate(X, fine, rows=prep["cond_rows"][c], out=of)
            om.evaluate(X, coarse, rows=prep["cond_rows"][c], out=oc)
            xs.append(X[c])
            fs.append(fine[c])
            cs.append(coarse[c])
            X[c] = fine[c] = coarse[c] = None
        rows = _rows_of(prep, conds)
        n_x, n_p = len(prep["states"]), len(prep["params"])
        _save_arrays(arrays, {
            "conditions": np.array(conds, int), "s_conditions": np.array(conds, int),
            "x": np.concatenate(xs) if xs else np.zeros((0, n_x)),
            "s": np.concatenate(fs) if fs else np.zeros((0, n_x, n_p)),
            "s_coarse": np.concatenate(cs) if cs else np.zeros((0, n_x, n_p)),
            "rows": np.array(rows, int), **{f: of[f][rows] for f in of},
            "sy_coarse": oc["sy"][rows]})
        config = {**eng.config(), "covered": eng.covered.tolist(),
                  "cold_seconds": amici_cache.cold_seconds(t0, eng)}
        return np.zeros(0), config
    return fn


def _chunk_fn(prep: dict[str, Any], name: str, conds: list[int], workdir: Path,
              arrays: Path):
    if name in CONFIGURATIONS:
        return _chunk_bngsim(prep, name, conds, arrays)
    if name == AmiciPetab.NAME:
        return _chunk_amici(prep, conds, workdir / "amici", arrays)
    return _chunk_fd(prep, conds, arrays)


def _split(prep: dict[str, Any], arrays: dict[str, np.ndarray], key: str, conds_key: str,
           into: list) -> None:
    """Put a chunk's concatenated per-condition array back per condition."""
    times = [prep["petab"].conditions[k].times.size for k in arrays[conds_key]]
    at = np.cumsum([0, *times])
    for i, k in enumerate(arrays[conds_key]):
        into[int(k)] = arrays[key][at[i]:at[i + 1]]


def _join_notes(configs: list[dict[str, Any]], key: str = "steady_state_conditions"
                ) -> list[dict[str, Any]]:
    return [n for c in configs for n in c.get(key) or []]


# A config's counters (``solver_stats``, ``steady_solver_stats``), summed over an
# engine's chunks by ``_first_config``.
COUNTER_KEYS = ("solver_stats", "steady_solver_stats")


def _first_config(configs: list[dict[str, Any]]) -> dict[str, Any]:
    """An engine's config from its chunks' own: the first chunk's, its per-condition
    lists dropped (the pre-equilibrations joined), its seconds summed over the chunks,
    and its solver counters too, so they cover every condition as an unsplit engine's
    do (a chunk with none, no integration of that kind, adds nothing)."""
    out = {k: v for k, v in configs[0].items() if k != "steady_state_conditions"}
    for key in ("solve_seconds", "cold_seconds", "load_seconds", "codegen_seconds"):
        if all(key in c for c in configs):
            out[key] = float(sum(c[key] for c in configs))
    for key in COUNTER_KEYS:
        if any(key in c for c in configs):
            total = None
            for c in configs:
                total = merge_solver_stats(total, c.get(key))
            out[key] = total
    if any(c.get("preequilibration") for c in configs):
        out["preequilibration"] = _join_notes(configs, "preequilibration")
    if all("codegen_cache_hit" in c for c in configs):
        # Chunks of one build (AMICI's): a compile paid once, by the chunk that missed
        # the store of compiled models, is not counted again for the chunks that then
        # imported it; with every chunk a hit, the stored build's one compile.
        measured = [c["codegen_seconds"] for c in configs
                    if c.get("codegen_seconds_source") == "measured"]
        out["codegen_seconds"] = float(sum(measured)) if measured else float(
            configs[0]["codegen_seconds"])
        out["codegen_cache_hit"] = all(c["codegen_cache_hit"] for c in configs)
        out["codegen_seconds_source"] = "measured" if measured else "cache"
    if len(configs) > 1:
        out["parts"] = len(configs)
    return out


def assemble(prep: dict[str, Any], name: str, chunks: list[dict[str, Any]]
             ) -> dict[str, Any]:
    """One engine's chunks (``{"arrays", "config"}`` each) as the verdict reads the
    engine: ``{"trajectory", "config"}`` (as one evaluation of the whole problem
    gives them), or ``{"error"}`` where BNGsim refused a steady state."""
    om = prep["output_model"]
    n = len(prep["petab"].conditions)
    X: list = [None] * n
    S: list = [None] * n
    configs = [c["config"] for c in chunks]
    config = _first_config(configs)
    notes = _join_notes(configs)
    if notes:
        config["steady_state"] = steady_summary(notes)
    if name in CONFIGURATIONS:
        refused = [x for x in notes if x.get("refused")]
        if refused:
            first = refused[0]
            return {"error": f"UNSUPPORTED: bngsim's steady_state refused {len(refused)} of "
                             f"{len(notes)} steady-state condition(s) (first, "
                             f"{first['condition']}: {str(first['refused'])[:300]})",
                    "config": config}
        out = om.blank()
        for c in chunks:
            a = c["arrays"]
            _split(prep, a, "x", "conditions", X)
            _split(prep, a, "s", "s_conditions", S)
            for f in out:
                out[f][a["rows"]] = a[f]
        lik = om.likelihood(out)
        sampled = (om.likelihood(out, rows=prep["verdict_rows"])
                   if prep["sampled_conditions"] else lik)
        # The gradient covers every condition, or the sample's (gradient_sampled: the
        # others were solved without sensitivities, so their rows' gradient is NaN).
        grad = sampled if prep.get("gradient_sampled") else lik
        sig, y = output_tensors(prep, X, S, out["y"], out["sy"])
        config.update({"llh": lik["llh"],
                       "llh_without_log_jacobian": lik["llh_without_log_jacobian"],
                       "gradient": grad["gradient"].tolist(),
                       "gradient_magnitude": grad["gradient_magnitude"].tolist()})
        if prep["sampled_conditions"]:
            config["llh_sampled"] = sampled["llh"]
        if prep.get("gradient_sampled"):
            config["gradient_of"] = "the sampled conditions' measurements"
        return {"trajectory": np.concatenate([sig, y[:, :, None]], axis=2), "config": config}
    if name == AmiciPetab.NAME:
        n_p = len(prep["params"])
        y_rows = np.full(len(prep["petab"].rows), np.nan)
        sy_rows = np.full((len(prep["petab"].rows), n_p), np.nan)
        grad = np.zeros(n_p)
        llh = 0.0
        per_condition: dict[int, float] = {}
        for c in chunks:
            a = c["arrays"]
            _split(prep, a, "x", "s_conditions", X)
            _split(prep, a, "s", "s_conditions", S)
            y_rows[a["rows"]], sy_rows[a["rows"]] = a["y"], a["sy"]
            grad += a["gradient"]
            llh += float(c["config"]["llh"])
            per_condition.update(zip(a["conditions"].tolist(), a["llh_conditions"].tolist()))
        verdict = prep["verdict"]
        sig, y = output_tensors(prep, X, S, y_rows, sy_rows)
        # The harness's observables on AMICI's states: a check of the harness's
        # application of the observable table against AMICI's (recorded).
        rows = prep["verdict_rows"]
        mine = om.evaluate(X, [None if s is None else np.nan_to_num(s) for s in S], rows=rows)
        peak = np.maximum(np.abs(y_rows[rows]), 1e-300)
        config.update({"llh": llh, "gradient": grad.tolist(),
                       "harness_observables_vs_amici_max_rel": float(np.max(
                           np.abs(mine["y"][rows] - y_rows[rows])
                           / np.maximum(peak, np.max(peak) * 1e-12)))})
        if prep["sampled_conditions"]:
            config["llh_sampled"] = float(sum(per_condition[k] for k in verdict))
        if prep.get("gradient_sampled"):
            config["gradient_of"] = "the sampled conditions' measurements"
        return {"trajectory": np.concatenate([sig, y[:, :, None]], axis=2), "config": config}
    # The finite differences: every chunk is some of the verdict's conditions.
    fine: list = [None] * n
    coarse: list = [None] * n
    of, oc = om.blank(), om.blank()
    for c in chunks:
        a = c["arrays"]
        _split(prep, a, "x", "conditions", X)
        _split(prep, a, "s", "conditions", fine)
        _split(prep, a, "s_coarse", "conditions", coarse)
        for f in of:
            of[f][a["rows"]] = a[f]
        oc["y"][a["rows"]], oc["sy"][a["rows"]] = a["y"], a["sy_coarse"]
    rows = prep["verdict_rows"] if prep["sampled_conditions"] else None
    sig_f, y = output_tensors(prep, X, fine, of["y"], of["sy"])
    sig_c, _ = output_tensors(prep, X, coarse, oc["y"], oc["sy"])
    lik = om.likelihood(of, rows=rows)
    config["llh"] = lik["llh"]
    if rows is not None:
        config["llh_of"] = "the sampled conditions' measurements"
    if not (prep["sampled_conditions"] or prep["sampled_fd"]):
        config["gradient"] = lik["gradient"].tolist()
    return {"trajectory": np.concatenate([sig_f, sig_c, y[:, :, None]], axis=2),
            "config": config}


# What a stored part keeps besides its arrays (Job.parts), and the harness source its
# task ran (provenance: the job's record names its own).
_PART_FIELDS = ("config", "error", "seconds", "harness_source")


def _run_chunk(prep: dict[str, Any], name: str, label: str, conds: list[int], budget: float,
               workdir: Path) -> dict[str, Any]:
    """One chunk of an engine in a process of its own: ``{"arrays", "config",
    "seconds"}``, or ``{"error", "seconds"}``."""
    where = workdir / "isolated" / label
    where.mkdir(parents=True, exist_ok=True)
    arrays = where / "arrays.npz"
    arrays.unlink(missing_ok=True)
    _progress(f"{label}: start ({len(conds)} condition(s); budget {budget:g} s; "
              f"{threads()} threads in the worker)")
    out = run_isolated(_chunk_fn(prep, name, conds, workdir, arrays), budget, where)
    _progress(f"{label}: {out.get('error') or 'done'} after {out['seconds']:.1f} s")
    if "error" in out:
        return {"error": out["error"], "seconds": out["seconds"]}
    with np.load(arrays, allow_pickle=False) as z:
        got = {k: z[k] for k in z.files}
    arrays.unlink(missing_ok=True)
    return {"arrays": got, "config": out["config"], "seconds": out["seconds"]}


def _stored_chunk(job: Job | None, label: str, ctx: dict[str, Any]) -> dict[str, Any] | None:
    """A chunk as a part of this job stored it under the job's current key."""
    if (job is None or label not in job.parts or not ctx.get("key")
            or not ctx.get("results_dir")):
        return None
    from ..results import read_part

    got = read_part(ctx["results_dir"], job, label, ctx["key"])
    if got is None:
        return None
    rec, arrays = got
    out = {k: rec[k] for k in _PART_FIELDS if k in rec}
    if "error" not in out:
        if not arrays:
            return None
        out["arrays"] = arrays
    out["from_part"] = True
    _progress(f"{label}: the part its own task stored ({out.get('seconds', 0):.1f} s there)")
    return out


def store_part(job: Job, label: str, out: dict[str, Any], ctx: dict[str, Any]) -> None:
    from ..results import write_part

    record = {k: out[k] for k in _PART_FIELDS if k in out}
    record["harness_source"] = env.harness_source()
    write_part(ctx["results_dir"], job, label, ctx["key"], record, out.get("arrays"))


def engine_output(prep: dict[str, Any], name: str, job: Job | None, ctx: dict[str, Any],
                  budget: float) -> dict[str, Any]:
    """One engine's evaluation of the problem as the verdict reads it (``assemble``):
    its chunks, each from the part a task of its own stored (``Job.parts``) or run
    here."""
    k = int(((job.definition if job else {}).get("parts") or {}).get(name, 1))
    workdir = Path(ctx["workdir"])
    chunks, from_parts = [], 0
    for i, conds in enumerate(engine_chunks(prep, name, k)):
        label = part_name(name, i) if k > 1 else name
        got = _stored_chunk(job, label, ctx) if k > 1 else None
        if got is None:
            got = _run_chunk(prep, name, label, conds, budget, workdir)
        else:
            from_parts += 1
        if "error" in got:
            # The part is named after the engine's own words, so that a TIMEOUT or a
            # refusal leads the error as it does for an engine run whole: the job's
            # outcome and the timing job's correctness_timeouts read it there.
            return {"error": got["error"] if k == 1 else f"{got['error']} (part {label})"}
        chunks.append(got)
    out = assemble(prep, name, chunks)
    if from_parts:
        out.setdefault("config", {})["from_parts"] = from_parts
    return out


def run_part(job: Job, problem: Problem, ctx: dict[str, Any]) -> dict[str, Any]:
    """One part of a split job (``Job.parts``): one engine's chunk of conditions,
    stored beside the job's record for the run that scores it."""
    try:
        prep = prepare(problem, ctx)
    except Exception as exc:  # noqa: BLE001
        return {"outcome": "BAD_TEST", "error": f"{type(exc).__name__}: {exc}"[:600]}
    label = ctx["part"]
    name, _, index = label.rpartition("-")
    k = int(job.definition["parts"][name])
    conds = engine_chunks(prep, name, k)[int(index)]
    budget = float(ctx.get("engine_budget_seconds") or engine_budget_seconds(problem))
    out = _run_chunk(prep, name, label, conds, budget, Path(ctx["workdir"]))
    store_part(job, label, out, ctx)
    return {"outcome": "PART_STORED"}


def _run_from(prep: dict[str, Any], packed: np.ndarray, config: dict[str, Any], *,
              fd: bool = False) -> Run:
    n_p = len(prep["params"])
    y = packed[:, :, -1]
    covered = np.asarray(config.get("covered", [True] * n_p), bool)
    if fd:
        fine, coarse = packed[:, :, :n_p], packed[:, :, n_p:2 * n_p]
        return Run(fine, y, covered, sv.fd_estimate(coarse, fine))
    return Run(packed[:, :, :n_p], y, covered)


def run_correctness(job: Job, problem: Problem, ctx: dict[str, Any]) -> dict[str, Any]:
    if ctx.get("part"):
        return run_part(job, problem, ctx)
    try:
        prep = prepare(problem, ctx)
    except Exception as exc:  # noqa: BLE001 - a bad test input, a labelled row
        return {"outcome": "BAD_TEST", "error": f"{type(exc).__name__}: {exc}"[:600]}
    info = prep["info"]
    budget = float(ctx.get("engine_budget_seconds") or engine_budget_seconds(problem))
    info["engine_budget_seconds"] = budget
    split = job.definition.get("parts") if job is not None else None
    if split:
        info["parts"] = dict(split)

    def evaluate(name: str) -> dict[str, Any]:
        out = engine_output(prep, name, job, ctx, budget)
        steady = (out.get("config") or {}).get("steady_state")
        if steady is not None:
            info.setdefault("steady_state", {})[name] = steady
        return out

    bn_runs: dict[str, Run] = {}
    bn_errors: dict[str, str] = {}
    configs: dict[str, Any] = {}
    names = [DEFAULT_CONFIGURATION] if prep["all_steady"] else list(CONFIGURATIONS)
    if prep["all_steady"]:
        info["configurations_not_run"] = {
            n: "every condition is measured at steady state, where no CVODES corrector runs"
            for n in CONFIGURATIONS if n not in names}
    for name in names:
        out = evaluate(name)
        if "error" in out:
            bn_errors[name] = out["error"]
        else:
            configs[name] = out["config"]
            bn_runs[name] = _run_from(prep, out["trajectory"], out["config"])
    info["bngsim"] = configs.get(DEFAULT_CONFIGURATION, {})
    bn_error = bn_errors.get(DEFAULT_CONFIGURATION)

    references: dict[str, Any] = {}
    ref_runs: dict[str, Run] = {}
    ref_errors: dict[str, str] = {}
    for name in REFERENCES:
        out = evaluate(name)
        if "error" in out:
            ref_errors[name] = out["error"]
            continue
        references[name] = out["config"]
        try:
            ref_runs[name] = _run_from(prep, out["trajectory"], out["config"],
                                       fd=name == FdRoadRunner.NAME)
        except Exception as exc:  # noqa: BLE001 - an unreadable result is a failed reference
            ref_errors[name] = f"{type(exc).__name__}: {exc}"[:400]
    info["references"] = references

    verdict_json: dict[str, Any] = {}
    consistent = True
    checks: dict[str, Any] = {}
    if bn_error is None:
        bn = bn_runs[DEFAULT_CONFIGURATION]
        verdict_json, vs_bn = verdicts(prep, bn, ref_runs)
        atol = float(prep["proto"]["atol"])
        others = {}
        for name, run in bn_runs.items():
            if name != DEFAULT_CONFIGURATION:
                others[name] = summary(judge(run, bn, atol), prep, run, bn)
                consistent &= bool(others[name]["passed"])
        if prep["sampled_conditions"]:
            # The other configurations' columns are compared on the sample only; their
            # likelihood and gradient cover every condition.
            ref = configs[DEFAULT_CONFIGURATION]
            for name, o in others.items():
                o["llh"] = llh_check(configs[name]["llh"], ref["llh"])
                o["gradient"] = gradient_check(
                    np.asarray(configs[name]["gradient"], float),
                    np.asarray(ref["gradient"], float), prep["scales"], prep["params"],
                    np.asarray(ref["gradient_magnitude"], float))
                consistent &= (o["llh"]["passed"] is not False
                               and o["gradient"]["passed"] is not False)
        info["configurations"] = others
        info["coverage"] = coverage(prep, bn, vs_bn, verdict_json)
        bcfg = configs[DEFAULT_CONFIGURATION]
        g_bn = np.asarray(bcfg["gradient"], float)
        if "amici" in references:
            checks["llh_vs_amici"] = llh_check(bcfg["llh"], references["amici"]["llh"])
            checks["gradient_vs_amici"] = gradient_check(
                g_bn, np.asarray(references["amici"]["gradient"], float), prep["scales"],
                prep["params"], np.asarray(bcfg["gradient_magnitude"], float))
            if prep.get("gradient_sampled"):
                checks["gradient_vs_amici"]["of"] = "the sampled conditions' measurements"
        sampled_conditions = prep["sampled_conditions"]
        if "fd_roadrunner" in references:
            # The finite differences solve the verdict's conditions only.
            checks["llh_vs_fd_roadrunner_nominal"] = llh_check(
                bcfg["llh_sampled"] if sampled_conditions else bcfg["llh"],
                references["fd_roadrunner"]["llh"])
            if sampled_conditions:
                checks["llh_vs_fd_roadrunner_nominal"]["of"] = \
                    "the sampled conditions' measurements"
        if "amici" in references and sampled_conditions:
            checks["llh_vs_amici_sampled"] = {
                **llh_check(bcfg["llh_sampled"], references["amici"]["llh_sampled"]),
                "of": "the sampled conditions' measurements"}
            checks["llh_vs_amici_unsampled"] = {
                **llh_check(bcfg["llh"] - bcfg["llh_sampled"],
                            references["amici"]["llh"] - references["amici"]["llh_sampled"]),
                "of": "the other conditions' measurements"}
        ref_llh = prep["proto"].get("llh_reference")
        if ref_llh is not None:
            checks["llh_vs_amici_benchmark_reference"] = llh_check(bcfg["llh"],
                                                                   float(ref_llh))
        info["problem_checks"] = checks
    elif len(ref_runs) > 1:
        a, b = list(ref_runs)
        info["references_agreement"] = {
            f"{a}_vs_{b}": summary(judge(ref_runs[a], ref_runs[b],
                                         float(prep["proto"]["atol"])), prep,
                                   ref_runs[a], ref_runs[b])}
    if bn_error is None:
        bn_error = next((f"{name}: {err}" for name, err in bn_errors.items()), None)
    unjudged = info.get("coverage", {}).get("unjudged", [])
    # A likelihood or gradient that disagrees with AMICI is a DIFF unless libRoadRunner's
    # solve (its likelihood at nominal) sides with BNGsim against AMICI.
    llh_am = checks.get("llh_vs_amici", {})
    if llh_am.get("passed") is False:
        if amici_llh_refuted(checks):
            llh_am["refuted_by"] = ["fd_roadrunner"]
        else:
            consistent = False
    # A refutation of AMICI's columns excuses its gradient where the columns cover what
    # the gradient does. With sampled finite-difference parameters that is the parameters
    # whose columns were refuted; with sampled conditions it is none of them.
    if checks.get("gradient_vs_amici", {}).get("passed") is False:
        excused = "refuted_by" in verdict_json.get("amici", {})
        if excused and (prep["sampled_conditions"] or prep["sampled_fd"]):
            refuted_parameters = vs_bn["amici"].failing.any(axis=0)
            rest = gradient_check(
                g_bn, np.where(refuted_parameters, np.nan,
                               np.asarray(references["amici"]["gradient"], float)),
                prep["scales"], prep["params"], np.asarray(bcfg["gradient_magnitude"], float))
            checks["gradient_vs_amici_unrefuted_parameters"] = rest
            excused = not prep["sampled_conditions"] and rest["passed"] is not False
        if not excused:
            consistent = False
    result = sens.sens_outcome(bn_error, ref_errors, len(REFERENCES), verdict_json, consistent,
                               unjudged)
    if result == "PASS" and llh_am.get("refuted_by"):
        result = "REFERENCE_FAILED"
    if bn_error and result == "EXCEPTION" and budget_expired(bn_error):
        result = "TIMEOUT"
    if bn_error and result in ("EXCEPTION", "BAD_TEST") and \
            any(part.strip() == "UNSUPPORTED" for part in bn_error.split(":")[:2]):
        result = "UNSUPPORTED"
    rec: dict[str, Any] = {"outcome": result, "measurements": info}
    if verdict_json:
        rec["verdicts"] = verdict_json
    if bn_error:
        rec["bngsim_error"] = bn_error
    for name, err in ref_errors.items():
        rec[f"{name}_error"] = err
    rec["not_applicable"] = dict(NOT_WIRED)
    return rec


# --------------------------------------------------------------------------- #
# The timing job
# --------------------------------------------------------------------------- #
# How a timing job treats the conditions whose sensitivities BNGsim sought from the time
# course to the steady state, as its record states it (``timed_once``).
TIMED_ONCE = ("BNGsim's steady_state refused these conditions' sensitivities, so they were "
              "sought from the time course to the steady state. Each engine ran these "
              "conditions once, BNGsim in its cold run, and those seconds are added to each of "
              "its rounds, which repeat the other timed conditions. The reproducibility "
              "check and the intervals cover those rounds only.")


class _Timed:
    """An engine's evaluation as the interleave calls it, and what each repetition
    is checked on (its semi-scaled sensitivities, or its trajectory)."""

    def __init__(self, run, capture):
        self.run, self.capture = run, capture


def _role(name: str) -> str:
    if name in CONFIGURATIONS:
        return (f"warm, in-process (system under test, "
                f"{CONFIGURATIONS[name]['sensitivity_method']} corrector, every condition)")
    if name == "bngsim_ode":
        return "warm, in-process (plain solve of every condition: the unit of an FD gradient)"
    if name == "roadrunner":
        return "warm, in-process (plain solve of every condition: the unit of an FD gradient)"
    if name == "amici":
        return "warm, in-process (simulate_petab with forward sensitivities, every condition)"
    if name == "amici_adjoint":
        return ("warm, in-process (simulate_petab with adjoint sensitivities: the PEtab "
                "log-likelihood gradient; timing only)")
    return engine_role(name)


def run_timing(job: Job, problem: Problem, ctx: dict[str, Any]) -> dict[str, Any]:
    try:
        prep = prepare(problem, ctx)
    except Exception as exc:  # noqa: BLE001
        return {"outcome": "BAD_TEST", "error": f"{type(exc).__name__}: {exc}"[:600]}
    info = prep["info"]
    workdir = Path(ctx["workdir"])
    scales = prep["scales"]
    n_all = len(prep["petab"].conditions)
    # With sampled conditions, those are timed (one evaluation of the whole problem
    # would hold every condition's sensitivities), and the whole problem's cost is
    # derived from them.
    conds = list(prep["verdict"]) if prep["sampled_conditions"] else list(range(n_all))

    def sens_capture(eng):
        def capture(raw):
            X, S = eng.tensors(raw)
            sig = sv.scaled(np.concatenate(S), scales)
            if prep["sampled_conditions"]:
                # Each column's peak over the outputs: what a repetition is checked on,
                # without holding every repetition's sensitivities.
                return np.nan_to_num(np.max(np.abs(sig), axis=1), nan=0.0)
            return np.nan_to_num(sig.reshape(sig.shape[0], -1), nan=0.0)
        return capture

    def runner(eng, ks):
        return lambda: eng.run(ks)

    def once_seconds(fn) -> float:
        t0 = time.perf_counter()
        fn()
        return time.perf_counter() - t0

    hc = prep["petab"].conditions
    # Each engine's first evaluation right after its build (``first_solve``): of the
    # repeated conditions plus, where some are timed once, its run of those, as its
    # rounds are counted. The runs are the ones this job always made.
    first_seconds: dict[str, float] = {}

    def timed_first(name: str, fn):
        t = time.perf_counter()
        out = fn()
        first_seconds[name] = time.perf_counter() - t
        return out

    t0 = time.perf_counter()
    first_engine = BngsimPetab(prep, **CONFIGURATIONS[DEFAULT_CONFIGURATION])
    first, cond_seconds, course = timed_first(DEFAULT_CONFIGURATION,
                                              lambda: first_engine.run_timed(conds))
    info["bngsim_cold_seconds"] = time.perf_counter() - t0
    steady_notes = list(first_engine.steady)
    # A condition whose sensitivities BNGsim sought from the time course to the steady
    # state (some 30 min each on Froehlich) is timed once per engine, BNGsim's in this
    # cold run; the rounds repeat the others (TIMED_ONCE). With none left for the
    # rounds, they repeat every condition.
    once = [k for k, c in zip(conds, course) if c]
    repeated = [k for k, c in zip(conds, course) if not c]
    if not repeated:
        once, repeated = [], list(conds)
    once_s: dict[str, float] = {}
    if once:
        once_s[DEFAULT_CONFIGURATION] = sum(s for s, c in zip(cond_seconds, course) if c)
    keep = set(repeated)
    anchor = sens_capture(first_engine)([r for r, k in zip(first, conds) if k in keep])
    info["bngsim"] = {k: v for k, v in first_engine.config().items()
                      if k != "steady_state_conditions"}
    if steady_notes:
        info["bngsim"]["steady_state"] = steady_summary(steady_notes)
    timed: dict[str, _Timed] = {DEFAULT_CONFIGURATION: _Timed(runner(first_engine, repeated),
                                                              sens_capture(first_engine))}
    configs: dict[str, Any] = {}
    for name, cfg in CONFIGURATIONS.items():
        if name == DEFAULT_CONFIGURATION or prep["all_steady"]:
            continue
        eng = BngsimPetab(prep, **cfg)
        eng.tensors(timed_first(name, lambda eng=eng: eng.run(repeated)))
        configs[name] = eng.config()
        if once:
            once_s[name] = once_seconds(runner(eng, once))
        timed[name] = _Timed(runner(eng, repeated), sens_capture(eng))
    plain = BngsimPetab(prep, sensitivity_method=None)
    timed_first("bngsim_ode", lambda: plain.run(repeated))
    configs["bngsim_ode"] = {k: v for k, v in plain.config().items()
                             if k != "steady_state_conditions"}
    if once:
        once_s["bngsim_ode"] = once_seconds(runner(plain, once))
    timed["bngsim_ode"] = _Timed(runner(plain, repeated),
                                 lambda raw, e=plain: np.concatenate(e.tensors(raw)[0]))
    info["configurations"] = configs

    # Each reference's trial runs first in a forked child (``isolated_trial``), forked
    # where its in-process build would start, so one that raises, crashes the process
    # outright or overruns its budget is recorded and dropped, not the whole job.
    references: dict[str, Any] = {}
    ref_errors: dict[str, str] = {}
    timed_out = correctness_timeouts(job, ctx, REFERENCES)
    failed = correctness_failures(job, ctx, REFERENCES)
    budget = float(ctx.get("engine_budget_seconds") or engine_budget_seconds(problem))
    rtol, atol = float(prep["proto"]["rtol"]), float(prep["proto"]["atol"])

    def rr_trial():
        rr = RoadRunnerPetab(prep, rtol=rtol, atol=atol)
        for k in repeated:
            rr.solve(hc[k])

    _progress("roadrunner: build + trial run")
    if "fd_roadrunner" in failed:  # its plain solves are what the FD reference ran
        ref_errors["roadrunner"] = ("failed in the correctness job, so not timed "
                                    f"({failed['fd_roadrunner'][:300]})")
    else:
        err, _ = isolated_trial(rr_trial, budget, workdir / "isolated" / "roadrunner")
        if err is not None:
            ref_errors["roadrunner"] = err[:400]
    if "roadrunner" not in ref_errors:
        try:
            rr = RoadRunnerPetab(prep, rtol=rtol, atol=atol)

            def rr_runner(ks, rr=rr):
                cs = [hc[k] for k in ks]
                return lambda: [rr.solve(c) for c in cs]
            timed_first("roadrunner", rr_runner(repeated))
            if once:
                once_s["roadrunner"] = once_seconds(rr_runner(once))
            timed["roadrunner"] = _Timed(rr_runner(repeated), lambda raw: np.concatenate(raw))
            references["roadrunner"] = rr.config()
        except Exception as exc:  # noqa: BLE001
            ref_errors["roadrunner"] = f"{type(exc).__name__}: {exc}"[:400]

    def amici_trial():
        am = AmiciPetab(prep, workdir / "trial" / "amici", conditions=conds)
        am.tensors(am.run(repeated))

    if "amici" in timed_out:
        ref_errors["amici"] = f"TIMEOUT in the correctness job, so not timed ({timed_out['amici']})"
    elif "amici" in failed:
        ref_errors["amici"] = f"failed in the correctness job, so not timed ({failed['amici'][:300]})"
    else:
        _progress("amici: build + trial run")
        err, _ = isolated_trial(amici_trial, budget, workdir / "isolated" / "amici")
        if err is not None:
            ref_errors["amici"] = err[:400]
    if "amici" not in ref_errors:
        try:
            am = AmiciPetab(prep, workdir / "amici", conditions=conds)
            res = timed_first("amici", lambda: am.run(repeated))
            am.tensors(res)
            if hasattr(am, "add_stats"):
                am.add_stats(res)
            if once:
                once_s["amici"] = once_seconds(lambda: am.run(once))
            timed["amici"] = _Timed(lambda: am.run(repeated), sens_capture(am))
            references["amici"] = {k: v for k, v in am.config().items()
                                   if k != "steady_state_conditions"}
            adj = AmiciPetab.__new__(AmiciPetab)
            adj.__dict__.update(am.__dict__)
            adj.adjoint = True

            def adjoint_trial(adj=adj):
                adj.run(repeated)

            err, _ = isolated_trial(adjoint_trial, budget,
                                    workdir / "isolated" / "amici_adjoint")
            if err is not None:
                ref_errors["amici_adjoint"] = err[:400]
            else:
                try:
                    g = timed_first("amici_adjoint", lambda: adj.run(repeated))
                    if once:
                        once_s["amici_adjoint"] = once_seconds(lambda: adj.run(once))
                    timed["amici_adjoint"] = _Timed(
                        lambda: adj.run(repeated), lambda raw: np.array([[float(raw["llh"])]]))
                    references["amici_adjoint"] = {
                        "shared_build": "amici", "llh": float(g["llh"]),
                        "solver_stats": amici_solver_stats(
                            (g.get("rdatas") if isinstance(g, dict) else None) or [],
                            backward=True),
                        "steady_solver_stats": amici_steady_stats(
                            (g.get("rdatas") if isinstance(g, dict) else None) or [],
                            backward=True)}
                except Exception as exc:  # noqa: BLE001
                    ref_errors["amici_adjoint"] = f"{type(exc).__name__}: {exc}"[:400]
        except Exception as exc:  # noqa: BLE001
            ref_errors["amici"] = f"{type(exc).__name__}: {exc}"[:400]
    info["references"] = references

    _progress(f"interleaved timing of {', '.join(timed)}")
    runs = {name: t.run for name, t in timed.items()}
    captures = {name: t.capture for name, t in timed.items()}
    reps = round_robin_interleaved(runs, captures=captures, **job.definition["timing"])
    outputs = {name: reps["engines"][name].pop("outputs") for name in runs}
    repro = {DEFAULT_CONFIGURATION: reproducibility(anchor, outputs[DEFAULT_CONFIGURATION],
                                                    REPRO_TOL)}
    for name in runs:
        if name != DEFAULT_CONFIGURATION:
            outs = outputs[name]
            repro[name] = reproducibility(outs[0], outs[1:], REPRO_TOL)
    reproducible = all(r["passed"] for r in repro.values())
    seconds = {name: reps["engines"][name]["seconds"] for name in runs}
    if once:
        # Each engine's seconds for every timed condition: its run of those timed once,
        # added to each of its rounds over the others.
        seconds = {name: [s + once_s[name] for s in secs] for name, secs in seconds.items()}
        info["timed_once"] = {"conditions": [hc[k].id for k in once],
                              "seconds": {name: once_s[name] for name in runs},
                              "method": TIMED_ONCE}
    times_ = absolute_time_stats(seconds)
    n = len(prep["params"])
    baselines = {name: {"forward_seconds": (n + 1) * times_[name]["median_seconds"],
                        "central_seconds": 2 * n * times_[name]["median_seconds"],
                        "parameters": n}
                 for name in ("bngsim_ode", "roadrunner") if name in times_}
    if prep["sampled_conditions"]:
        factor = n_all / len(conds)
        info["timed_conditions"] = {
            "conditions": len(conds), "of_conditions": n_all,
            "derived": f"the whole problem's seconds: the sampled conditions' x {factor:g}",
            "whole_problem_seconds": {name: factor * s["median_seconds"]
                                      for name, s in times_.items()}}
    roles = {name: _role(name) for name in runs}
    if once:
        # As a round is counted: a first evaluation of the repeated conditions, plus the
        # engine's run of those timed once (BNGsim's cold evaluation held them both).
        first_seconds = {name: s + (once_s.get(name, 0.0) if name != DEFAULT_CONFIGURATION
                                    else 0.0)
                         for name, s in first_seconds.items()}
    rec: dict[str, Any] = {
        "outcome": "PASS" if reproducible else "NOT_REPRODUCIBLE",
        "measurements": {**info, "engine_roles": roles,
                         "first_solve": first_solves(
                             {k: v for k, v in first_seconds.items() if k in runs}, reps,
                             roles),
                         "repetitions": reps, "reproducibility": repro, "times": times_,
                         "fd_baselines": baselines},
    }
    for name, err in ref_errors.items():
        rec[f"{name}_error"] = err
    rec["not_applicable"] = dict(NOT_WIRED)
    return rec


def run(job: Job, problem: Problem, ctx: dict[str, Any]) -> dict[str, Any]:
    if job.kind == CORRECTNESS:
        return run_correctness(job, problem, ctx)
    if job.kind == TIMING:
        return run_timing(job, problem, ctx)
    raise ValueError(f"unknown job kind {job.kind!r}")


__all__ = ["PetabError", "jobs", "run", "prepare", "VERDICT", "engines_id"]
