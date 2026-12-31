"""ODE simulation of BNGL and SBML models: BNGsim against a registry of reference engines.

BNGsim is the system under test; it is compared, on one problem, against every
reference ODE engine in ``REFERENCE_ENGINES``:

- **run_network** -- BioNetGen's CVODE binary, the trusted dense oracle, run as a
  fresh subprocess the way BNG2.pl runs it (reads the ``.net``).
- **roadrunner** -- libRoadRunner's CVODE, an in-process library that reads SBML
  exported from the same ``.net``, so its verdict also validates the export.
- **copasi** -- COPASI's LSODA (the ``deterministic`` method), an in-process
  library driven through BASICO, reading the same exported SBML.
- **amici** -- AMICI's CVODES, which compiles the exported SBML to a C++/SWIG
  extension once and then integrates the forward problem.
- **bng3** -- BioNetGen 3 (RuleWorld/BNG3), the C++ successor to BioNetGen 2,
  reading the same ``.net`` as run_network through BNGL actions (``readFile`` +
  ``simulate``) executed in-process, and integrating it with its own (``native``)
  CVODE; never its optional BNGsim backend. Every run reads the ``.net`` again:
  its Python API keeps no network loaded from a ``.net`` (``Bng3ODE``).
- **catalyst**, **catalyst_fbdf** -- Catalyst.jl, in a Julia process of its own, reading
  the same ``.net``: with the solver Julia picks by itself, and with one expert setting
  (``bench.capabilities.catalyst``).

Further SBML-reading references drop in the same way, with the same
warm/run/config contract; nothing else changes when one is added. Adding one
re-ids every ODE job (``engines_id``) and re-runs the corpus.

Pipeline, per problem:

1. **Network generation.** BNG2.pl runs on a copy of the model with every action
   removed and the spec's ``generate_network(...)`` call appended, producing a
   ``.net``. The same ``.net`` feeds BNGsim and run_network.
2. **SBML export.** The ``.net`` is loaded once and written to SBML
   (``bngsim.convert.write_sbml``); the SBML-reading engines read that. Both the
   ``.net`` and the SBML are built once in ``_prepare`` and charged to no engine.
3. Every engine integrates the protocol and returns a species trajectory in
   **BNGsim's column order**.

The correctness job records a verdict of BNGsim against *each* reference and
passes only when BNGsim agrees with every one -- a genuine cross-engine check. A
reference agrees only when bngsim's own deterministic verdict (``parity_core.differ``,
vendored unmodified) passes AND a per-species check does, which judges every compared
species with signal against its own peak, with a floor tied to the protocol's atol and
no verdict on a species whose whole range sits at that floor -- unless no species clears
it, when every species is judged, and a non-finite value is always judged (see
``species_check`` and the constants beside ``VERDICT_VERSION``). The job stores the
trajectories it compared, so a verdict change is re-scored (``rescore``) rather than
re-simulated. The timing job
interleaves all the engines round-robin in one drift-cancelling run (``bench.timing``)
and reports each engine's absolute time with a bootstrap CI; a speedup is only a
derived view (``gather``), never a stored headline.

A reference engine that crashes is a result to attribute, not a bug to patch: the
correctness job records it as ``REFERENCE_FAILED`` with a ``<name>_error`` and
still scores BNGsim against the references that ran, and the timing job gives each
reference a trial run, records any crash the same way, and drops it from the timed
set -- BNGsim and the surviving references are still timed. A disagreement takes
precedence: when a reference that ran disagrees with BNGsim the outcome is
``DIFF``, whatever else failed (the failures are still recorded), so a wrong
answer is never timed. The one exception is a disagreement other references refute
(``refute``): at least two others agree with BNGsim and disagree with that
reference, and none agrees with it. That reference failed, as a crash does
(``REFERENCE_FAILED``, its verdict marked ``refuted_by``).

**Per-engine wall budget.** In the correctness job every engine (BNGsim and each
reference) builds and solves cold in its own forked child process, with its own
wall budget (``engine_budget_seconds``, at most ``ENGINE_BUDGET_CAP_SECONDS``). An
engine that does not finish is killed with its whole process tree (AMICI's
compiler included) and recorded as ``<name>_error = "TIMEOUT: ..."``, naming the
stage it was in; a reference timeout is ``REFERENCE_FAILED``, a BNGsim timeout
``TIMEOUT``: each failure is its own engine's. So one slow reference (AMICI's
C++ compile, libRoadRunner's LLVM build on a 10^4-reaction network) costs at most
its budget and never the other engines' results. A reference that crashes the
process outright (a segfault) is attributed the same way. The timing job does
not re-try a reference that timed out in the correctness job: it records it and
times the rest, nor one that failed there in any other way. Every other reference
gets its trial run in a forked child under the same budget (``isolated_trial``),
before it is built in the timing process, so a reference that crashes or hangs
there is recorded and dropped as well.

**Column alignment** is the one real correctness risk, and it is self-checking:
run_network and BNG3 read the same ``.net`` as BNGsim, so their columns share that
order by construction; Catalyst.jl's are found by the names in it; an SBML engine's columns are aligned to BNGsim's ``species_names``
by a species-name -> SBML-id map (not by position), guarding on an equal count.
If an alignment were wrong, the verdict would fail.

Setting ``auto`` leaves every BNGsim choice (linear solver, compiled or
interpreted right-hand side) to bngsim, as a user gets it.

**SBML models** (the ode-sbml suite) take a second path through the same
registry, with no network generation and no export: BNGsim reads the pinned
SBML with ``Model.from_sbml``, and roadrunner, COPASI, AMICI and Catalyst.jl read
the same file. Their protocol is the model's SED-ML time course, which may start its
output (``output_start``) after the integration starts (``t_start``). What is
compared is each **state species** of the SBML, by its SBML id: every species
the SBML neither declares ``constant`` nor sets by an assignment rule (those are
functions of the parameters and the state, and not every engine reports them).
Every engine must report every state species, at the protocol's output times,
or it has failed; nothing is aligned by position. BNGsim takes ``atol`` as a
plain float, its own reading of an absolute tolerance, as an SBML user gets it
(the ``.net`` path holds it exactly instead, to match run_network).

run_network reads only ``.net``, so for an SBML model it runs on a network
derived from the SBML (``derive_network``): ``bngsim.convert.sbml_to_bngl``
writes compartmental BNGL, whose fixed-time events become phases of the
protocol; BNG2.pl generates the ``.net``; and the phases run as BNG2.pl runs
them, a fresh run_network per phase from the state the last one left. The
derivation is model preparation, charged to no engine, and it gates
run_network: if the SBML has no faithful BNGL form, or BNGsim on the derived
network does not reproduce BNGsim on the SBML, run_network is *not applicable*
to the model. That is recorded with its reason, and it is left out of the count
of references, not counted as a failure. A run_network failure after a faithful
derivation is a reference failure like any other. BNG3 runs the same phases on the
same derived network (``Bng3SBML``), so it applies exactly where run_network's
derivation does.

**Antimony models** (the ode-antimony suite) are converted at job time from a
member of the other two ODE suites (a spec's ``derived`` block): a BNGL member
through its ``.net`` and the SBML exported from it, an SBML member from the pinned
file, each to Antimony with libantimony. The conversion is model preparation,
charged to no engine, and the ``.ant``'s sha256 is recorded in every result.
BNGsim reads the ``.ant`` (``Model.from_antimony``); libRoadRunner, COPASI and
AMICI, which read only SBML, read it through libantimony's SBML (what tellurium's
``loada`` and AMICI's ``antimony2sbml`` do), converted in each engine's own build
and charged to its load. run_network reads no Antimony and takes no part. What
is compared is the source's state species, by SBML id, as on the SBML path. A
second correctness job, the **cross-format check**, compares BNGsim on the
``.ant`` with BNGsim on the source (the ``.net``, or the pinned SBML) under the
same tolerances, as its own result.

The reference for correctness is run_network with its default (dense) linear
solver, as in bngsim's own parity checks. A model's ``sparse`` option (BNG2.pl's
``sparse=>1``, run_network ``-b``, an iterative Krylov solver) is not trusted as
an oracle: on some models it leaves the solution by more than the comparison
tolerance even at tight tolerances. When a model asks for ``sparse``, the
correctness job also records whether the sparse run agrees with the dense one,
and the timing job times run_network with the authors' setting only when it does;
otherwise it times the dense run.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import time
import warnings
from pathlib import Path
from typing import Any

import numpy as np

from .. import amici_cache, attribution, env, fetch
from ..jobs import CORRECTNESS, TIMING, Job
from ..specs import Problem
from ..timing import absolute_time_stats, round_robin_interleaved
from . import copasi_fixed
# The method-independent parts of the pipeline live in _common, shared with the
# other capabilities; they keep their names here, where they were first written.
from ._common import (  # noqa: F401 - re-exported under their ode names
    all_passed,
    amici_budget_key,
    amici_failure,
    amici_solver_settings,
    amici_solver_stats,
    bngsim_names,
    bngsim_refused,
    budget_expired,
    copasi_settings,
    correctness_failures,
    correctness_timeouts,
    export_sbml,
    first_solves,
    generate_network,
    isolated_trial,
    max_err_over_peak,
    netgen_bngl,
    network_size,
    prepare_network,
    progress,
    read_dat,
    recorded_command,
    require_finite_amici,
    roadrunner_settings,
    run_isolated,
    set_amici_max_steps,
    solver_stats,
)
from ._common import engine_role as _engine_role
from ._common import outcome as _outcome
from ._common import reproducibility as _reproducibility
from ._common import threads as _threads
from .catalyst import COLD_SECONDS as CATALYST_COLD_SECONDS
from .catalyst import CatalystFbdfODE, CatalystFbdfSBML, CatalystODE, CatalystSBML

CAPABILITY = "ode"
# Bump when this module's computation changes; every result it wrote goes stale.
# 2: the correctness reference is run_network's dense solver, not the model's
#    sparse option; timing uses sparse only where it agrees with dense.
# 3: correctness records max_err_over_peak.
# 4: BNGsim is compared against a registry of reference engines (run_network and
#    libRoadRunner), not run_network alone; timing interleaves all engines
#    round-robin and reports each engine's absolute time.
# 5: the registry carries COPASI and AMICI as well; the timing job gives each
#    reference a trial run and drops any that crash (recording a <name>_error),
#    so one crashing reference no longer loses BNGsim and the survivors' timings.
# 6: BNGsim's and AMICI's solver counters (``solver_stats``) and every reference's
#    integrator settings are recorded, in both jobs; a timing records each engine's
#    first solve (``first_solve``) and the warm-up round's times.
# 7: a species COPASI holds fixed and so leaves out of its output (one no reaction,
#    rule or event changes) is filled at COPASI's value of it (copasi_fixed) when
#    COPASI and the SBML both say it is fixed; it was a KeyError, recorded as
#    COPASI's failure. COPASI's column selection moved out of its timed run.
# 8: AMICI's compiled model comes from the store of compiled models when it holds
#    it (bench.amici_cache): its record says so (codegen_cache_hit,
#    codegen_seconds_source, codegen_build), and its cold_seconds is then the import
#    and the first solve; a result AMICI timed out on while compiling is run again,
#    now with a build it can import.
HARNESS_VERSION = "8"
# The SBML path's own version, a key only SBML jobs carry, so it moves without
# restaling a .net result (and HARNESS_VERSION moves both).
# 2: the protocol's SED-ML algorithm parameters (max_step, max_steps) are applied
#    by every engine that can (SEDML_KISAO); run_network, which cannot cap its
#    step, is not run on a model whose SED-ML caps it.
# 3: AMICI's amount of a species with only substance units, in a compartment whose
#    size is not 1, is read as its concentration (``amount_sizes``), as every other
#    engine reports it.
# 4: the SED-ML's KISAO:0000216 (reduced_model) as well: AMICI imports without its
#    conservation-law reduction, as the SED-ML says (compute_conservation_laws=False).
SBML_HARNESS_VERSION = "4"
# The Antimony path's own version, a key only Antimony jobs carry.
ANTIMONY_HARNESS_VERSION = "1"

TIMING_PROTOCOL = {"warmup_rounds": 1, "min_rounds": 5, "max_rounds": 20, "budget_seconds": 120.0}

# A timing-only part of the key (sibling of the protocol, not inside it): bump to
# restale every timing result without disturbing correctness. 1 adds the
# per-repetition reproducibility check (issue #8). 2: a timing records each engine's
# first solve apart from its pre-sim and warm median (``first_solve``), and the
# interleave's warm-up times; what is timed is unchanged. 3: AMICI's pre-sim may come
# from a stored build (bench.amici_cache): a timing records whether it did
# (``codegen_cache_hit``) and where its compile seconds come from
# (``codegen_seconds_source``); what is timed is unchanged. 4: BNGsim records its
# species alone (``run(record="species")``, lanl/bngsim#2164, bngsim 0.20.0 on): its
# solve no longer evaluates every observable and function at each output row, which
# no comparison reads and no reference does; its species are byte for byte the same,
# so correctness results stand.
REPRO_CHECK_VERSION = 4
# Worst a kept repetition may disagree with the first run, as a fraction of each
# species' peak, before the timing is not trusted. bngsim reproduces its first run
# to ~3e-9; a reset that solves another trajectory is off by >=10% of the peak, so
# this sits far from both. Loosen to 1e-4 if a stiff model ever drifts legitimately
# near it (still a 1000x margin over the bug).
REPRO_TOL = 1e-6
LINEAR_SOLVER_NAMES = {0: "dense", 1: "KLU", 2: "LAPACK-dense"}

# SED-ML algorithm parameters an SBML protocol carries as its SED-ML sets them, by
# protocol key (docs/core_suites.md, "SED-ML algorithm parameters"). Every engine
# that can apply one does, and records how (``sedml_settings``):
# - max_step (KISAO:0000467, maximum internal step size) is a must: an engine that
#   cannot cap its step is not run on that model, with the reason, never run
#   uncapped (run_network has no such option). Winter 2017's SED-ML sets it to 1;
#   uncapped, libRoadRunner and COPASI step over its stimulus.
# - max_steps (KISAO:0000415, maximum number of internal steps) is CVODE's and
#   LSODA's count per output interval; it is applied as that where an engine's count
#   means that (BNGsim, libRoadRunner, COPASI). AMICI counts over the whole run, so it
#   gets the count times the output intervals (``set_amici_max_steps``). run_network's
#   -M is over the whole run too, and run_network raises CVODE's per-interval count
#   itself, so for it the setting is recorded as not applied, with the reason.
#   BNGsim's max_steps is a batch it retries while the run advances, not a hard cap.
# - reduced_model (KISAO:0000216, integrate the model reduced by its conservation
#   laws): false in every SED-ML here. AMICI, which reduces on import by default,
#   imports without the reduction (compute_conservation_laws=False); COPASI's LSODA
#   takes it as Integrate Reduced Model; libRoadRunner's conservedMoietyAnalysis
#   follows it; BNGsim's and run_network's time courses integrate the full model.
SEDML_KISAO = {"max_step": "KISAO:0000467", "max_steps": "KISAO:0000415",
               "reduced_model": "KISAO:0000216"}
RUN_NETWORK_NO_MAX_STEPS = ("not applied: run_network's -M is a budget over the whole run, "
                            "and it raises CVODE's per-interval count itself when it runs out")
RUN_NETWORK_NO_MAX_STEP = ("UNSUPPORTED: the SED-ML caps the integrator's step "
                           "(KISAO:0000467, max_step = {h:g}), and run_network has no option "
                           "to cap it")


def _bngsim_steps(proto: dict[str, Any]) -> dict[str, Any]:
    """BNGsim's ``max_step`` / ``max_steps`` keywords, where the protocol sets them."""
    out: dict[str, Any] = {}
    if proto.get("max_step") is not None:
        out["max_step"] = float(proto["max_step"])
    if proto.get("max_steps") is not None:
        out["max_steps"] = int(proto["max_steps"])
    return out


def sedml_settings(proto: dict[str, Any], applied: dict[str, str]) -> dict[str, Any]:
    """What an engine's config records of the SED-ML algorithm parameters its
    protocol sets: each one's KiSAO id, value and how the engine applied it (or
    ``not applied: <why>``). Empty when the protocol sets none."""
    out = {key: {"kisao": kisao, "value": proto[key], "applied": applied[key]}
           for key, kisao in SEDML_KISAO.items() if proto.get(key) is not None}
    return {"sedml_settings": out} if out else {}


def _rr_steps(integrator, proto: dict[str, Any]) -> None:
    """libRoadRunner's CVODE settings for the protocol's SED-ML parameters."""
    if proto.get("max_step") is not None:
        integrator.setValue("maximum_time_step", float(proto["max_step"]))
    if proto.get("max_steps") is not None:
        integrator.setValue("maximum_num_steps", int(proto["max_steps"]))


def _rr_reduced(rr, proto: dict[str, Any]) -> None:
    """libRoadRunner's conserved-moiety reduction as the SED-ML sets it (off, its
    default, in every SED-ML here): set only where it differs, since setting it
    regenerates the model."""
    want = proto.get("reduced_model")
    if want is not None and bool(getattr(rr, "conservedMoietyAnalysis", False)) != bool(want):
        rr.conservedMoietyAnalysis = bool(want)


def _amici_import(proto: dict[str, Any]) -> dict[str, Any]:
    """sbml2amici's keywords for the protocol's SED-ML parameters: the
    conservation-law reduction AMICI applies by default, off where the SED-ML says
    not to integrate the reduced model."""
    if proto.get("reduced_model") is None:
        return {}
    return {"compute_conservation_laws": bool(proto["reduced_model"])}


# sbml2amici's keywords on the SBML exported from a ``.net`` (and the module name
# below): the forward problem only, AMICI's own conservation-law default.
AMICI_NET_OPTIONS: dict[str, Any] = {"generate_sensitivity_code": False}
AMICI_MODULE = "bench_model"


def amici_sbml_options(proto: dict[str, Any]) -> dict[str, Any]:
    """sbml2amici's keywords on a pinned SBML (or libantimony's): the forward
    problem, and the conservation-law reduction as the protocol's SED-ML sets it."""
    return {"generate_sensitivity_code": False, **_amici_import(proto)}


def amici_build(sbml: Path, options: dict[str, Any], module: str = AMICI_MODULE):
    """The AMICI model for ``sbml``: from the store of compiled models when it
    holds this build (``bench.amici_cache``), else compiled into ``amici_model``
    beside the SBML (the job's node-local scratch) with these options, and stored."""
    return amici_cache.build(inputs={"sbml": sbml}, sbml=sbml, options=options, module=module,
                             outdir=sbml.parent / "amici_model",
                             compile=sbml2amici(sbml, options), load=import_amici_module,
                             label=sbml.name)


def sbml2amici(sbml: Path, options: dict[str, Any]):
    """A compile function for ``amici_cache.build``: ``sbml2amici`` with exactly the
    keyed ``options`` (and no output)."""
    def compile(name: str, outdir: Path) -> None:
        from amici.importers.sbml import SbmlImporter

        SbmlImporter(str(sbml)).sbml2amici(name, str(outdir), verbose=False, **options)
    return compile


def import_amici_module(name: str, directory: Path):
    """A load function for ``amici_cache.build``: the model's module."""
    import amici

    return amici.import_model_module(name, str(directory))


RR_SEDML = {"max_step": "CVODE maximum_time_step",
            "max_steps": "CVODE maximum_num_steps (per output interval)",
            "reduced_model": "conservedMoietyAnalysis"}
BNGSIM_SEDML = {"max_step": "Simulator.run(max_step=)",
                "max_steps": ("Simulator.run(max_steps=) (a batch per output interval, which "
                              "BNGsim retries while the run advances: not a hard cap)"),
                "reduced_model": "full model (BNGsim's time course takes no reduction)"}
COPASI_SEDML = {"max_step": "LSODA Max Internal Step Size",
                "max_steps": "LSODA Max Internal Steps (per output interval)",
                "reduced_model": "LSODA Integrate Reduced Model"}
# AMICI's max_steps entry is the budget the run was given (``set_amici_max_steps``).
AMICI_SEDML = {"max_step": "CVODES set_max_step_size",
               "max_steps": "CVODES set_max_steps (the count times the output intervals)",
               "reduced_model": "sbml2amici compute_conservation_laws"}
RUN_NETWORK_SEDML = {"max_step": "n/a (not run)", "max_steps": RUN_NETWORK_NO_MAX_STEPS,
                     "reduced_model": "full network (run_network takes no reduction)"}
COPASI_MAX_STEP = "Max Internal Step Size"
COPASI_REDUCED = "Integrate Reduced Model"


def _copasi_steps(dm, proto: dict[str, Any]) -> dict[str, Any]:
    """BASICO keywords for the protocol's SED-ML parameters on COPASI's LSODA. A
    step cap COPASI's method cannot take is raised as UNSUPPORTED (BASICO would
    skip an unknown method parameter silently, leaving the run uncapped)."""
    kw: dict[str, Any] = {}
    if proto.get("max_steps") is not None:
        kw["max_steps"] = int(proto["max_steps"])
    method: dict[str, Any] = {}
    if proto.get("max_step") is not None:
        method[COPASI_MAX_STEP] = float(proto["max_step"])
    if proto.get("reduced_model") is not None:
        method[COPASI_REDUCED] = bool(proto["reduced_model"])
    if method:
        import COPASI

        task = dm.getTask("Time-Course")
        task.setMethodType(COPASI.CTaskEnum.Method_deterministic)
        for name in method:
            if task.getMethod().getParameter(name) is None:
                raise RuntimeError(
                    f"UNSUPPORTED: the SED-ML sets {name!r}, which COPASI's LSODA has no "
                    "parameter for")
        kw["settings"] = {"method": method}
    return kw


def _copasi_check_steps(dm, proto: dict[str, Any]) -> None:
    """After a run: COPASI's method holds the protocol's step cap (never uncapped)
    and its reduction setting."""
    if proto.get("max_step") is None and proto.get("reduced_model") is None:
        return
    method = dm.getTask("Time-Course").getMethod()
    if proto.get("max_step") is not None:
        p = method.getParameter(COPASI_MAX_STEP)
        if p is None or p.getDblValue() != float(proto["max_step"]):
            raise RuntimeError(
                "UNSUPPORTED: COPASI's LSODA did not take the SED-ML's step cap "
                f"(KISAO:0000467, max_step = {float(proto['max_step']):g})")
    if proto.get("reduced_model") is not None:
        p = method.getParameter(COPASI_REDUCED)
        if p is None or bool(p.getBoolValue()) != bool(proto["reduced_model"]):
            raise RuntimeError(
                "UNSUPPORTED: COPASI's LSODA did not take the SED-ML's Integrate Reduced "
                f"Model (KISAO:0000216, {bool(proto['reduced_model'])})")

# The correctness gate: a reference agrees with BNGsim only when bngsim's vendored
# verdict (parity_core.differ, unmodified) passes AND so does a per-species check
# (``species_check``). The vendored verdict can hard-fail a species only when its
# peak is past SIGNIF_FLOOR (1e-3) of the file-wide peak or its range past 1e-3 of
# the largest range, so on a model whose species span many decades most species are
# never judged: of the ode-sbml suite it judged 1 of Nishio 2008's 59 compared
# species and 16 of Smith 2013's 105, and passed AMICI on Smith although AMICI never
# gave the first of its two insulin doses. The per-species check judges every species
# with signal on its own scale: its worst disagreement over the run against the larger
# of SPECIES_TOL of its own peak (over both engines) and SPECIES_ATOL_FACTOR times the
# protocol's atol. A species whose peak does not clear SPECIES_FLOOR_SIGNAL floors has
# no signal to judge and is left out (``n_judged``) when another species clears it;
# when none does, every species is judged. A non-finite value is judged whatever its
# peak, since it has no magnitude to be at the floor with.
#
# Calibrated on the ode-net and ode-sbml suites (docs/DESIGN.md §6.4):
# - SPECIES_TOL = 1e-2, the vendored movement gate's own ceiling, now on every
#   species. Every comparison that should pass is inside it: the worst is
#   libRoadRunner on Koo 2013 at 4.6e-3 of a species' peak (its own integration
#   error at the SED-ML's rtol of 1e-6, 4.4e-3 from the converged solution), the
#   next Koo 2013 at 5.8e-4 and Verma 2016 at 2.2e-4, and every ode-net comparison
#   is under 1e-4. Every known-bad one is past it by 10x or more: AMICI on Smith
#   2013 (the missing insulin dose, 1.0), COPASI (1.0) and libRoadRunner (0.13) on
#   Winter 2017.
# - SPECIES_ATOL_FACTOR = 10, the vendored MOVE_ATOL_FACTOR: two solvers holding
#   their local error to atol differ by a few atol on a species near zero (bngsim's
#   rr_ode census: up to 3.8 atol on comparisons that pass). Every species of a
#   passing comparison past 1e-2 of its peak is under 2e-8 atol (one engine reports
#   round-off where the other holds exact zero, e.g. TP53 Ser15~p on Lang 2024 at
#   1e-26 against atol 1e-12), so the floor costs none of them.
# Bump VERDICT_VERSION whenever the check, its constants, or how the two halves are
# combined change. It is a correctness-only part of the job definition (as
# timing_check is timing-only), so every ODE correctness result goes stale -- and
# ``bench rescore`` re-scores it from its stored trajectories -- while no timing
# job's definition, id or key changes. The outcome rule (``_common.OUTCOME_RULE``)
# is part of the scoring too, so it moves this as well.
# 1: the vendored verdict AND the per-species check.
# 2: outcome rule 2 -- a disagreement is DIFF even when another reference failed.
# 3: a disagreement two other references refute (``refute``) is the reference's own:
#    REFERENCE_FAILED, its verdict marked ``refuted_by``, as in the sens and nf
#    capabilities. Any other disagreement is still DIFF.
# 4: outcome rule 3 -- a budget running out is TIMEOUT wherever the budget is, and a
#    state BNGsim declines is UNSUPPORTED (``_common.OUTCOME_RULE``). ``_score`` read
#    only the first half until bngsim 0.22.0, whose default engine refuses models by
#    name. No version for that: no published ODE suite has a BNGsim failure to re-score.
# 5: a species with no signal above the floor is not judged (``SPECIES_FLOOR_SIGNAL``).
VERDICT_VERSION = 5
# How many other references must agree with BNGsim and disagree with a reference for
# its disagreement to be refuted: two independent engines against one.
REFUTE_MIN = 2
SPECIES_TOL = 1e-2
SPECIES_ATOL_FACTOR = 10.0
# - SPECIES_FLOOR_SIGNAL = 3. A species whose largest value over the whole run is within a
#   few multiples of the floor has no signal above the magnitude the floor declares
#   untrustworthy: one engine holding zero where the other holds noise is then a
#   full-amplitude error, and the check fails a species it has itself classified as sitting
#   at the floor. Such a species is not judged. Calibrated over the 5,283 comparisons of the
#   0.21.0 run that carry this check: of the 98 that fail, 96 do so on a species above ten
#   floors and 94 above a hundred. 109 comparisons have their worst species inside ten
#   floors; 107 of them pass already and the 2 that fail are the artifact (biomd0000000480's
#   s6 at 0.98 floors, err 1.662e-11 against a peak of 1.663e-11, where the vendored verdict
#   passes; and biomd0000000608's x_52 at 2.02), so the rule costs no detection we make
#   today. The nearest real failure is biomd0000000951's VIIIa at 49.6 floors, a 16x margin
#   (bench #293).
# When no species clears the floor every species is judged, and a comparison in which
# neither engine returned a number does not pass: review of #293 found that the floor
# alone let a model whose every species sits at it pass vacuously (and that judging only
# its largest species let a full-amplitude error on a smaller one through). Both guards
# live in species_check rather than in a second threshold -- a relative one (1e-3 of the
# model's largest species, say) stops skipping anything at all once that largest species
# is under about 3000 floors, which is common.
SPECIES_FLOOR_SIGNAL = 3.0


def protocol(problem: Problem) -> dict[str, Any]:
    """The ODE protocol with defaults filled in, as it enters a job definition.

    An SBML protocol's output starts where its integration does unless it says
    otherwise; a BNGL protocol has run_network's ``sparse`` option instead."""
    p = dict(problem.protocol_for(CAPABILITY))
    p.setdefault("t_start", 0)
    if problem.source.get("format") == "sbml":
        p.setdefault("output_start", p["t_start"])
    else:
        p.setdefault("sparse", False)
    return p


def output_times(proto: dict[str, Any]) -> np.ndarray:
    """The protocol's output times: ``n_steps`` equal steps from the output start
    (the integration start unless the protocol names another) to ``t_end``."""
    start = float(proto.get("output_start", proto["t_start"]))
    return np.linspace(start, float(proto["t_end"]), int(proto["n_steps"]) + 1)


def engines_id() -> str:
    """The ``engines`` id segment: BNGsim versus every registered reference.

    Derived from the populated registry, so adding a reference engine re-ids the
    jobs and re-runs them, which is the intended behaviour.
    """
    return "bngsim-vs-" + "-".join(REFERENCE_ENGINES)


def jobs(problem: Problem) -> list[Job]:
    fmt = problem.source.get("format")
    if fmt not in ("bngl", "sbml"):
        return []
    if problem.input_format == "antimony":
        return antimony_jobs(problem)
    proto = protocol(problem)
    engines = engines_id()
    base = {
        "harness": f"{CAPABILITY}/{engines}/{HARNESS_VERSION}",
        "source_sha256": problem.source["sha256"],
        "protocol": proto,
        "setting": {"solver": "auto", "codegen": "auto"},
        # The reference-engine versions key only this capability's freshness, not
        # the global per-kind fingerprint: a roadrunner/copasi/amici change restales
        # ode results, never a future capability that does not use it (see
        # env.fingerprint). run_network's version rides the global fingerprint.
        "reference_versions": {
            "roadrunner": env.roadrunner_identity().get("version"),
            "copasi": env.copasi_identity().get("version"),
            "amici": env.amici_version(),
            "bng3": env.bng3_version(),
            **env.catalyst_versions(),
        },
    }
    if fmt == "sbml":
        # Only an SBML job carries this, so a .net job's definition is unchanged.
        base["input"] = {"format": "sbml", "harness": SBML_HARNESS_VERSION}
    # How AMICI's whole-run step budget follows from a protocol's max_steps: only a
    # job whose protocol sets one carries it (a .net protocol cannot).
    base.update(amici_budget_key(proto))
    est_c, est_t = planning_seconds(problem)
    # Catalyst's two set-ups each start Julia and compile the model, once in the
    # correctness job and twice in the timing (the isolated trial, then the timed one).
    est_c += 2 * CATALYST_COLD_SECONDS
    est_t += 4 * CATALYST_COLD_SECONDS
    # The per-engine budgets bound the engines; the job timeout is the backstop for
    # what they do not cover (netgen, export, the sparse check), so it leaves room
    # for every engine to use its whole budget.
    backstop = (len(REFERENCE_ENGINES) + 2) * engine_budget_seconds(problem)
    correctness = Job(
        CAPABILITY, problem.id, engines, "auto", CORRECTNESS,
        # A correctness-only part of the key (as timing_check is timing-only): a
        # verdict change restales every correctness result, which `bench rescore`
        # re-scores from its stored trajectories, and no timing result.
        definition={**base, "verdict": VERDICT_VERSION},
        est_seconds=est_c,
        timeout_seconds=max(MIN_TIMEOUT_SECONDS, TIMEOUT_FACTOR * est_c, backstop),
    )
    timing = Job(
        CAPABILITY, problem.id, engines, "auto", TIMING,
        definition={**base, "timing": TIMING_PROTOCOL, "timing_check": REPRO_CHECK_VERSION},
        est_seconds=est_t,
        timeout_seconds=max(MIN_TIMEOUT_SECONDS, TIMEOUT_FACTOR * est_t),
        requires=correctness.id,
    )
    return [correctness, timing]


# Planning only: never part of a freshness key. A job's cost is dominated by work
# that grows faster than the network -- AMICI's SBML-to-C++ compile, libRoadRunner's
# SBML read, run_network's solve -- so the estimate grows as reactions**1.5. The
# constant is calibrated on beta_catenin_destruction_complex_barua2013 (2737
# reactions, about 5 min for correctness on x86, AMICI's compile 220 s of it) and is
# provisional until the larger core models have run. The timeout leaves room for a
# slower node; a deadline still stops a job that would not finish in its allocation.
MIN_TIMEOUT_SECONDS = 1800.0
TIMEOUT_FACTOR = 4.0
# The most wall time any one engine gets to build and solve cold in the correctness
# job. It is looser than a 20-min per-engine wall limit, so a
# reference that is merely slow (run_network on a 2.7e4-reaction network, ~20 min)
# still yields a verdict, and tight enough that netgen + BNGsim + four references
# fit a 10 h allocation. Like a job timeout it is planning, not part of the
# freshness key: an engine that finishes inside it gives the same result either
# way; a result records the budget it ran under.
ENGINE_BUDGET_CAP_SECONDS = 3600.0


def engine_budget_seconds(problem: Problem) -> float:
    """Wall budget for one engine's cold build + solve in the correctness job."""
    est_c, _ = planning_seconds(problem)
    return min(ENGINE_BUDGET_CAP_SECONDS, max(MIN_TIMEOUT_SECONDS, TIMEOUT_FACTOR * est_c))


def planning_seconds(problem: Problem) -> tuple[float, float]:
    """Rough wall-clock estimates (correctness, timing) for one problem."""
    reactions = problem.size.get("reactions") or 10 * problem.size.get("species", 100)
    correctness = 30.0 + 0.0021 * reactions ** 1.5
    # Timing repeats every engine's solve over at least min_rounds plus warmup, and
    # builds each reference twice: once in its isolated trial, once to be timed.
    timing = 60.0 + 2.0 * correctness
    return correctness, timing


# --------------------------------------------------------------------------- #
# The system under test and the reference engines
# --------------------------------------------------------------------------- #
def _bngsim_record(sim) -> str:
    """What a BNGsim solve records: ``"species"`` where its ``Simulator.run`` takes
    ``record`` (bngsim 0.20.0 on, lanl/bngsim#2164), ``"all"`` before. Every
    comparison reads the species alone, and every reference returns only the species
    it is asked for, so a solve need not evaluate each observable and function at
    every output row; the species are the same either way."""
    import inspect

    try:
        takes = "record" in inspect.signature(type(sim).run).parameters
    except (TypeError, ValueError):
        takes = False
    return "species" if takes else "all"


def _bngsim_record_kw(sim) -> dict[str, str]:
    """The ``run`` keyword for :func:`_bngsim_record`'s choice (none for ``"all"``,
    the default, so an older bngsim is called as before)."""
    return {"record": "species"} if _bngsim_record(sim) == "species" else {}


class BngsimODE:
    """One loaded BNGsim model, ready to integrate the protocol repeatedly.

    The system under test, timed warm (model loaded, state reset between runs).
    """

    def __init__(self, net: Path, proto: dict[str, Any]):
        import bngsim

        self.proto = proto
        t0 = time.perf_counter()
        self.model = bngsim.Model.from_net(str(net))
        self.load_seconds = time.perf_counter() - t0
        self.sim = bngsim.Simulator(self.model, method="ode")
        # run_network holds -a atol exactly for every species; bngsim reads a plain
        # float as a per-species ceiling, so the comparison passes it exactly.
        self.atol = bngsim.ExactAtol(float(proto["atol"]))

    def run(self, **options):
        """One solve; ``options`` are further keywords of ``Simulator.run``."""
        p = self.proto
        return self.sim.run(
            t_span=(float(p["t_start"]), float(p["t_end"])),
            n_points=int(p["n_steps"]) + 1,
            rtol=float(p["rtol"]),
            atol=self.atol,
            **_bngsim_steps(p),
            **_bngsim_record_kw(self.sim),
            **options,
        )

    def warm(self):
        self.model.reset()
        return self.run()

    @staticmethod
    def trajectory(result) -> np.ndarray:
        """The species trajectory, copied: ``.species`` may be a buffer the next
        run overwrites, which would make an anchor silently track a later run."""
        return np.array(result.species)

    def config(self, result) -> dict[str, Any]:
        stats = getattr(result, "solver_stats", None) or {}
        code = stats.get("linear_solver")
        return {
            "codegen_backend": self.sim.codegen_backend,
            "codegen_cache_hit": self.sim.codegen_cache_hit,
            "jacobian": self.sim.jacobian_strategy,
            "linear_solver": LINEAR_SOLVER_NAMES.get(code, f"kind_{code}"),
            "load_seconds": self.load_seconds,
            "jacobian_seconds": float(self.sim.last_jacobian_sec),
            "codegen_seconds": float(self.sim.last_codegen_sec),
            "record": _bngsim_record(self.sim),
            # CVODE's counters for this solve, as bngsim reports them.
            "solver_stats": solver_stats([result]),
            **sedml_settings(self.proto, BNGSIM_SEDML),
        }


def run_network_command(net: Path, proto: dict[str, Any], out_prefix: Path) -> list[str]:
    """The run_network call BNG2.pl makes for this simulate."""
    t_start, t_end, n_steps = float(proto["t_start"]), float(proto["t_end"]), int(proto["n_steps"])
    cmd = [
        # On a host whose glibc is too old to load run_network, this prefixes the
        # command with a newer loader (env.run_network_launch); [] otherwise.
        *env.run_network_launch(),
        str(env.run_network_bin()), "-o", str(out_prefix), "-p", "cvode",
        "-a", repr(float(proto["atol"])), "-r", repr(float(proto["rtol"])),
    ]
    if proto.get("sparse"):
        cmd.append("-b")
    if t_start != 0.0:
        cmd += ["-i", repr(t_start)]
    cmd += [
        "--cdat", "1", "--fdat", "0", "-g", str(net), str(net),
        repr((t_end - t_start) / n_steps), str(n_steps),
    ]
    return cmd


def _launch_run_network(cmd: list[str], out_prefix: Path, *, timeout: float) -> Path:
    """One run_network process; the ``.cdat`` it wrote (a file left by an earlier
    run is removed first, so it cannot stand in for this one's)."""
    cdat = Path(f"{out_prefix}.cdat")
    cdat.unlink(missing_ok=True)
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=False)
    if proc.returncode != 0:
        tail = (proc.stderr.strip() or proc.stdout.strip()).splitlines()
        raise RuntimeError(f"run_network failed: {(tail[-1] if tail else '')[:300]}")
    if not cdat.exists():
        raise RuntimeError("run_network produced no .cdat")
    return cdat


def _run_network(cmd: list[str], out_prefix: Path, *, timeout: float):
    return read_dat(_launch_run_network(cmd, out_prefix, timeout=timeout))


class RunNetworkODE:
    """run_network as a reference engine: a fresh subprocess per run.

    There is no warm run_network -- every BNG simulation is a fresh process that
    reads the ``.net`` -- so its timed unit is a full invocation. Its columns are
    in the ``.net`` species order, which is BNGsim's, so no name map is needed.
    """

    NAME = "run_network"
    INPUT = "net"

    def __init__(self, net: Path, proto: dict[str, Any], out_prefix: Path, *,
                 sparse: bool, timeout: float):
        if proto.get("max_step") is not None:
            raise RuntimeError(RUN_NETWORK_NO_MAX_STEP.format(h=float(proto["max_step"])))
        self.proto = proto
        self.cmd = run_network_command(net, dict(proto, sparse=sparse), out_prefix)
        self.out_prefix = out_prefix
        self.timeout = timeout
        self.sparse = sparse

    def launch(self) -> Path:
        """One run_network process, its output left on disk: what a sweep's timing
        job times (``pair_ode``), reading the output after the timed call."""
        return _launch_run_network(self.cmd, self.out_prefix, timeout=self.timeout)

    @staticmethod
    def read(cdat: Path) -> np.ndarray:
        """The species trajectory ``launch`` wrote."""
        return read_dat(cdat)[1]

    def run(self) -> np.ndarray:
        return self.read(self.launch())

    # A fresh process each time; there is no cheaper warm run to distinguish. (The
    # ode suites time this, the read of its output included; the sweeps time
    # ``launch`` alone.)
    warm = run

    @staticmethod
    def trajectory(values: np.ndarray) -> np.ndarray:
        return np.array(values)

    def config(self) -> dict[str, Any]:
        return {"solver": "sparse (-b)" if self.sparse else "dense",
                "command": recorded_command(self.cmd),
                **sedml_settings(self.proto, RUN_NETWORK_SEDML)}


class RoadRunnerODE:
    """libRoadRunner as a reference engine, reading SBML exported from the ``.net``.

    An in-process library, so it is timed warm like BNGsim: the model is loaded
    once (its cost a separate cold measurement) and each run is ``reset()`` +
    ``simulate()``. Species are selected as **amounts** by SBML id, in BNGsim's
    column order, via the name map -- BNG-derived SBML has a unit compartment, so
    an amount equals a concentration numerically, and an amount is what BNGsim's
    ``.species`` reports. If ``reset()`` ever proved too weak (an event changing a
    parameter), the per-run reproducibility check would trip and the adapter would
    switch to ``resetToOrigin()``.
    """

    NAME = "roadrunner"
    INPUT = "sbml"

    def __init__(self, sbml: Path, species_names: list[str], name_to_id: dict[str, str],
                 proto: dict[str, Any]):
        roadrunner = env.import_roadrunner()

        missing = [n for n in species_names if n not in name_to_id]
        if missing:
            raise RuntimeError(
                f"cannot align {len(missing)} BNGsim species to SBML ids "
                f"(e.g. {missing[:3]}); export/name map is wrong")
        self.selections = [name_to_id[n] for n in species_names]  # bare ids = amounts
        self.proto = proto
        t0 = time.perf_counter()
        self.rr = roadrunner.RoadRunner(str(sbml))
        self.load_seconds = time.perf_counter() - t0
        self.rr.setIntegrator("cvode")
        integrator = self.rr.getIntegrator()
        integrator.setValue("relative_tolerance", float(proto["rtol"]))
        integrator.setValue("absolute_tolerance", float(proto["atol"]))
        _rr_steps(integrator, proto)
        self.rr.timeCourseSelections = ["time"] + self.selections

    def run(self):
        p = self.proto
        return self.rr.simulate(float(p["t_start"]), float(p["t_end"]), int(p["n_steps"]) + 1)

    def warm(self):
        self.rr.reset()
        return self.run()

    @staticmethod
    def trajectory(result) -> np.ndarray:
        # Columns are [time] + the selected ids in BNGsim order; drop time.
        return np.asarray(result)[:, 1:]

    def config(self) -> dict[str, Any]:
        return {
            "integrator": "cvode",
            "version": env.roadrunner_identity().get("version"),
            "output": "amount",
            "load_seconds": self.load_seconds,
            # Its integrator's settings; libRoadRunner exposes no step counters.
            "integrator_settings": roadrunner_settings(self.rr),
            **sedml_settings(self.proto, RR_SEDML),
        }


class CopasiODE:
    """COPASI as a reference engine, reading SBML exported from the ``.net``.

    Driven through BASICO (``copasi-basico``, imported as ``basico``), a
    pure-Python wrapper over COPASI's SWIG bindings. Like roadrunner it is an
    in-process library timed warm: the model is loaded once (its cost a separate
    cold measurement) and each run is one ``run_time_course`` call, which with
    BASICO's default ``use_initial_values=True`` resets to initial conditions
    first -- the same reset-and-rerun contract as roadrunner (verified: repeated
    runs reproduce to the bit).

    Output is read as **concentration**, not particle number. BNG-derived SBML has
    a unit compartment, so a species' concentration equals its amount numerically,
    which is what BNGsim's ``.species`` reports; COPASI's particle *number* is that
    amount times Avogadro, so ``use_numbers`` would be off by ~6e23. Columns are
    keyed by SBML id (``use_sbml_id=True``) and reordered to BNGsim's column order
    by the name map, never by position.

    COPASI leaves out of its output every species it holds fixed, including one no
    reaction, rule or event changes (a catalyst or modifier only). Such a column is
    filled with COPASI's own value of it, only once both COPASI and the SBML say
    nothing changes it (``copasi_fixed``), and recorded (``fixed_species_filled``);
    a missing species that is not fixed is still COPASI's failure.
    """

    NAME = "copasi"
    INPUT = "sbml"

    def __init__(self, sbml: Path, species_names: list[str], name_to_id: dict[str, str],
                 proto: dict[str, Any]):
        import basico

        missing = [n for n in species_names if n not in name_to_id]
        if missing:
            raise RuntimeError(
                f"cannot align {len(missing)} BNGsim species to SBML ids "
                f"(e.g. {missing[:3]}); export/name map is wrong")
        self.selections = [name_to_id[n] for n in species_names]
        self.proto = proto
        self.sbml = Path(sbml)
        self.filled: dict[str, float] | None = None
        t0 = time.perf_counter()
        # Keep the data-model handle and pass it to every call: BASICO otherwise
        # operates on a single global "current model", which concurrent engines
        # in one process would race on. (The suite times serially, but this keeps
        # the adapter correct regardless.)
        self.dm = basico.load_model(str(sbml))
        self.load_seconds = time.perf_counter() - t0
        self.steps = _copasi_steps(self.dm, proto)

    def run(self):
        import basico

        p = self.proto
        t_start, t_end, n_steps = float(p["t_start"]), float(p["t_end"]), int(p["n_steps"])
        # 3-arg form is (start, duration, intervals); the middle arg is a duration,
        # not an end time, so pass t_end - t_start.
        df = basico.run_time_course(
            t_start, t_end - t_start, n_steps,
            method="deterministic",  # COPASI's LSODA
            r_tol=float(p["rtol"]), a_tol=float(p["atol"]),
            automatic=False,  # honour the fixed interval count, not adaptive output
            use_concentrations=True,  # amounts for a unit compartment; NOT use_numbers
            use_sbml_id=True,  # columns keyed by SBML id, for alignment by name map
            model=self.dm,
            **self.steps,
        )
        return df

    # BASICO resets to initial conditions each call (use_initial_values defaults
    # True); there is no cheaper warm path to distinguish.
    warm = run

    def trajectory(self, df) -> np.ndarray:
        """The compared species' columns of a run, in the compared order, outside
        the timed region; a species COPASI holds fixed and so leaves out is filled
        with its value (decided on the first run, then reused)."""
        if self.filled is None:
            _copasi_check_steps(self.dm, self.proto)
            missing = [sid for sid in self.selections if sid not in df.columns]
            self.filled = copasi_fixed.fixed_fill(self.sbml, self.dm, missing)
        if not self.filled:
            return df[self.selections].to_numpy()
        n = len(df.index)
        return np.column_stack([
            np.full(n, self.filled[sid]) if sid in self.filled else df[sid].to_numpy(dtype=float)
            for sid in self.selections])

    def config(self) -> dict[str, Any]:
        return {
            "method": "deterministic (LSODA)",
            "version": env.copasi_identity().get("version"),
            "output": "amount",
            "load_seconds": self.load_seconds,
            # Its method's settings; COPASI exposes no step counters.
            "integrator_settings": copasi_settings(self.dm),
            **copasi_fixed.record(self.filled or {}),
            **sedml_settings(self.proto, COPASI_SEDML),
        }


class AmiciODE:
    """AMICI as a reference engine, reading SBML exported from the ``.net``.

    AMICI compiles the SBML model to a C++/SWIG Python extension and integrates it
    with CVODES. The compile is done once in ``__init__`` -- a cold cost, like
    roadrunner's model load, recorded as ``codegen_seconds`` -- into a directory
    under the job's node-local scratch (``sbml.parent``), which the worker tears
    down afterwards, and the build is stored for later jobs; a job whose build is
    stored already imports it, and records the compile's seconds as measured when it
    was made (``codegen_cache_hit``, ``codegen_seconds_source``: ``bench.amici_cache``).
    Each run then uses a **fresh solver** (``create_solver`` makes
    a new one each call), so no solver state is carried between runs, which gives
    the same independent-integration-from-initial-state contract roadrunner's
    ``reset()`` does. (The reused-solver root-finding leak of the AMICI 1.2.0
    release, AMICI-dev/AMICI#3512, could not reach a run this way, and is fixed in
    1.3.0, the release the environment pins, besides.)

    Columns are read as **amounts** (``rdata.x``, the model state) and aligned to
    BNGsim's order by SBML id via the name map, never by position; BNG-derived SBML
    has a unit compartment, so an amount equals a concentration numerically and is
    what BNGsim's ``.species`` reports. The build is the AMICI 1.3.0 release (see
    ``pixi.toml``), named by ``env.amici_version()``. A non-finite output with a
    success status (AMICI-dev/AMICI#3513, closed as fixed in 1.3.0; kept as a
    defence) is raised as AMICI's failure. The 1.x API is snake_case throughout,
    with the solver enums living in ``amici.sim.sundials`` (not top-level
    ``amici``).
    """

    NAME = "amici"
    INPUT = "sbml"

    def __init__(self, sbml: Path, species_names: list[str], name_to_id: dict[str, str],
                 proto: dict[str, Any]):
        import amici

        missing = [n for n in species_names if n not in name_to_id]
        if missing:
            raise RuntimeError(
                f"cannot align {len(missing)} BNGsim species to SBML ids "
                f"(e.g. {missing[:3]}); export/name map is wrong")
        want_ids = [name_to_id[n] for n in species_names]
        self.proto = proto

        # Compile the model once into the job's node-local scratch, unless the store
        # of compiled models (bench.amici_cache) holds this build. sbml2amici
        # shells out to $CC/$CXX (the conda compiler, per pixi.toml) to build a
        # fresh extension; generate_sensitivity_code=False keeps it to the forward
        # problem, which is all a trajectory comparison needs.
        self.build = amici_build(sbml, AMICI_NET_OPTIONS)
        self.codegen_seconds = self.build.compile_seconds

        t1 = time.perf_counter()
        self.model = self.build.loaded.get_model()
        p = proto
        self.model.set_timepoints(
            np.linspace(float(p["t_start"]), float(p["t_end"]), int(p["n_steps"]) + 1))
        self.load_seconds = self.build.load_seconds + time.perf_counter() - t1

        # rdata.x columns follow model.get_state_ids() (the SBML ids), NOT
        # get_state_ids_solver() (the conservation-law-reduced solver state, a
        # different length). Map BNGsim's ids onto those columns, guarding on any
        # that AMICI does not expose.
        pos = {sid: i for i, sid in enumerate(self.model.get_state_ids())}
        unmapped = [i for i in want_ids if i not in pos]
        if unmapped:
            raise RuntimeError(
                f"cannot align {len(unmapped)} SBML ids to AMICI state ids "
                f"(e.g. {unmapped[:3]}); the SBML export and AMICI disagree")
        self.idx = [pos[i] for i in want_ids]

    def _simulate(self):
        """One forward run from the initial state: the run data and its state."""
        from amici.sim.sundials import (
            LinearMultistepMethod, SensitivityOrder, run_simulation)

        p = self.proto
        # Fresh solver per run: cheap, and it carries no state between runs.
        solver = self.model.create_solver()
        solver.set_relative_tolerance(float(p["rtol"]))
        solver.set_absolute_tolerance(float(p["atol"]))
        solver.set_sensitivity_order(SensitivityOrder.none)
        solver.set_linear_multistep_method(LinearMultistepMethod.BDF)
        if p.get("max_step") is not None:
            solver.set_max_step_size(float(p["max_step"]))
        self._budget = set_amici_max_steps(solver, self.model, p)
        rdata = run_simulation(self.model, solver)
        # Kept for its counters (``config``), read outside any timed region.
        self._last = (rdata, solver)
        if rdata.status != 0:
            raise RuntimeError(amici_failure(rdata, solver, self._budget))
        x = np.asarray(rdata.x)
        # A success status does not by itself guarantee finite output
        # (AMICI-dev/AMICI#3513: NaN with status 0, closed as fixed in 1.3.0; kept as
        # a defence), and a silent NaN would slip past the verdict's NaN-skipping error
        # metric, so every state at every output time must be finite, or this run is
        # AMICI's failure.
        require_finite_amici("rdata.x", x, times=rdata.ts)
        return rdata, x

    def run(self):
        _, x = self._simulate()
        return x[:, self.idx]

    # A fresh solver each run already integrates from the initial state, so warm
    # and cold do the same work (the cost that differs, the compile, is in __init__).
    warm = run

    @staticmethod
    def trajectory(values: np.ndarray) -> np.ndarray:
        # run() already selected the state columns in BNGsim order.
        return np.asarray(values)

    def config(self) -> dict[str, Any]:
        rdata, solver = getattr(self, "_last", (None, None))
        return {
            "integrator": "CVODES BDF",
            "version": env.amici_version(),
            "sensitivities": "none",
            "output": "amount",
            "load_seconds": self.load_seconds,
            # The compile (measured here, or when the stored build was made) and
            # whether it came from the store: ``bench.amici_cache``.
            **self.build.fields(),
            # The last solve's solver settings and CVODES counters, as AMICI reports
            # them (``amici_solver_stats``).
            "integrator_settings": amici_solver_settings(solver) if solver is not None else {},
            "solver_stats": amici_solver_stats([rdata]) if rdata is not None else None,
            **sedml_settings(self.proto, {**AMICI_SEDML, "max_steps": (
                f"CVODES set_max_steps: {self._budget}" if getattr(self, "_budget", None)
                else AMICI_SEDML["max_steps"])}),
        }


# BNG3 ignores, without an error, a ``simulate`` option it does not read, so its
# actions name only options its ODE path reads (ActionDispatch.cpp, v3.0.0a1):
# method, backend, prefix, t_start, t_end, n_steps, sample_times, atol, rtol,
# max_step. That path reads no step count (``max_num_steps`` is read only by other
# actions). ``backend`` is named, as ``native``, so BIONETGEN_FINITE_BACKEND (which
# the action reads when the option is absent) can never select its BNGsim backend.
BNG3_SEDML = {"max_step": "simulate action max_step (CVODE maximum step size)",
              "max_steps": ("not applied: BNG3's simulate action reads no step count on "
                            "its ODE path (an unread option is ignored, not refused)"),
              "reduced_model": "full network (BNG3's time course takes no reduction)"}

# BNG3 picks CVODE's linear solver by the network's size, and no ``simulate`` option
# makes it dense on a large one (``sparse`` only moves a small one to GMRES):
# OdeIntegrator.cpp, v3.0.0a1, dense below 500 species, else GMRES without a
# preconditioner (a matrix-free Newton-Krylov solve, no Jacobian), retried once dense
# when CVODE fails, up to 2,000 species. run_network, by contrast, is run dense on
# every size (``-b`` only where the model asks for it).
BNG3_DENSE_BELOW = 500
BNG3_DENSE_RETRY_UP_TO = 2000


def bng3_linear_solver(n_species: int) -> str:
    """The linear solver BNG3 3.0.0a1 picks for a network of ``n_species`` (its
    actions name no ``sparse``)."""
    if n_species < BNG3_DENSE_BELOW:
        return "dense"
    if n_species <= BNG3_DENSE_RETRY_UP_TO:
        return "GMRES, no preconditioner (BNG3's choice from 500 species; dense if CVODE fails)"
    return "GMRES, no preconditioner (BNG3's choice from 500 species; no dense retry above 2,000)"


def bng3_actions(net: Path, prefix: Path, *, t_start: float, rtol: float, atol: float,
                 t_end: float | None = None, n_steps: int | None = None,
                 times: list[float] | None = None, max_step: float | None = None) -> str:
    """The BNGL actions that run one ODE time course of the ``.net`` in BNG3: read
    the network, then simulate it, writing ``<prefix>.cdat``. Output on ``n_steps``
    equal steps to ``t_end``, or at ``times`` (``sample_times``, which BNG3 reads as
    the output rows, the start included)."""
    for p in (net, prefix):
        if '"' in str(p):
            raise RuntimeError(f"cannot quote the path {p} in a BNGL action")
    opts = ['method=>"ode"', 'backend=>"native"', f'prefix=>"{prefix}"',
            f"t_start=>{float(t_start)!r}"]
    if times is not None:
        opts.append("sample_times=>[" + ",".join(repr(float(t)) for t in times) + "]")
    else:
        opts += [f"t_end=>{float(t_end)!r}", f"n_steps=>{int(n_steps)}"]
    opts += [f"atol=>{float(atol)!r}", f"rtol=>{float(rtol)!r}"]
    if max_step is not None:
        opts.append(f"max_step=>{float(max_step)!r}")
    return ("begin actions\n"
            f'  readFile({{file=>"{net}"}})\n'
            f"  simulate({{{','.join(opts)}}})\n"
            "end actions\n")


class _Bng3Actions:
    """One BNG3 time course of a ``.net``, as BNGL actions executed in-process.

    BNG3's Python API loads only BNGL (``bionetgen.load`` rejects a ``.net``, and a
    model whose actions ``readFile`` a ``.net`` holds no network ``simulate()`` can
    use), so a network reaches it as it reaches a BNGL user: an action file that
    reads the ``.net`` and simulates it, loaded once and executed per run
    (``BioNetGenModel.execute``). Every run therefore reads and compiles the network
    again, like run_network's fresh process, without the process start.
    """

    def __init__(self, net: Path, prefix: Path, **settings):
        bionetgen = env.import_bng3()
        self.prefix = Path(prefix).resolve()
        self.prefix.parent.mkdir(parents=True, exist_ok=True)
        self.cdat = Path(f"{self.prefix}.cdat")
        self.net = net = Path(net).resolve()
        # What picks its linear solver (``bng3_linear_solver``).
        self.n_species = len(net_species(net.read_text(encoding="utf-8").splitlines()))
        # What the record shows: the same actions, the paths by their names only.
        self.recorded = bng3_actions(Path(net.name), Path(self.prefix.name), **settings)
        self.bngl = Path(f"{self.prefix}_actions.bngl")
        self.bngl.write_text(bng3_actions(net, self.prefix, **settings), encoding="utf-8")
        t0 = time.perf_counter()
        self.model = bionetgen.load(str(self.bngl))
        self.load_seconds = time.perf_counter() - t0

    def launch(self) -> Path:
        """Execute the actions; the ``.cdat`` they wrote (an earlier run's is removed
        first, so it cannot stand in for this one's)."""
        self.cdat.unlink(missing_ok=True)
        self.model.execute()
        if not self.cdat.exists():
            raise RuntimeError("BNG3 produced no .cdat")
        return self.cdat


class Bng3ODE:
    """BioNetGen 3 (RuleWorld/BNG3) as a reference engine, reading the same ``.net``
    as BNGsim and run_network.

    Its own CVODE integrates the network (BNG3's ``native`` backend, named in the
    action, never its optional BNGsim backend: ``bng3_actions``), set up as
    run_network's is (BDF, Newton, CVODE's difference-quotient Jacobian), with the
    linear solver BNG3 picks by size: dense below 500 species, as run_network runs,
    GMRES from 500 (``bng3_linear_solver``; a model's ``sparse`` option is not
    passed). Columns are the ``.net``'s species order, BNGsim's, as run_network's are, so no
    name map is needed. Timed in-process, the network read again in every run
    (``_Bng3Actions``).
    """

    NAME = "bng3"
    INPUT = "net"

    def __init__(self, net: Path, proto: dict[str, Any], out_prefix: Path, *,
                 sparse: bool, timeout: float):
        self.proto = proto
        self.engine = _Bng3Actions(
            net, out_prefix, t_start=float(proto["t_start"]), t_end=float(proto["t_end"]),
            n_steps=int(proto["n_steps"]), rtol=float(proto["rtol"]),
            atol=float(proto["atol"]), max_step=proto.get("max_step"))
        self.load_seconds = self.engine.load_seconds

    def launch(self) -> Path:
        return self.engine.launch()

    def run(self) -> np.ndarray:
        return read_dat(self.launch())[1]

    # Every run reads the network again; there is no cheaper warm run.
    warm = run

    @staticmethod
    def trajectory(values: np.ndarray) -> np.ndarray:
        return np.array(values)

    def config(self) -> dict[str, Any]:
        return {"integrator": "CVODE (BNG3's native backend)",
                "linear_solver": bng3_linear_solver(self.engine.n_species),
                "version": env.bng3_version(),
                "input": ".net, by BNGL actions (readFile + simulate)",
                "actions": self.engine.recorded,
                **sedml_settings(self.proto, BNG3_SEDML)}


# The reference engines BNGsim is compared against, in a fixed order. run_network,
# bng3 and catalyst build from the ``.net``; roadrunner, copasi and amici from the SBML.
REFERENCE_ENGINES: dict[str, type] = {
    RunNetworkODE.NAME: RunNetworkODE,
    RoadRunnerODE.NAME: RoadRunnerODE,
    CopasiODE.NAME: CopasiODE,
    AmiciODE.NAME: AmiciODE,
    Bng3ODE.NAME: Bng3ODE,
    CatalystODE.NAME: CatalystODE,
    CatalystFbdfODE.NAME: CatalystFbdfODE,
}


# --------------------------------------------------------------------------- #
# SBML models: the same engines, reading the pinned SBML
# --------------------------------------------------------------------------- #
def _time_scale(proto: dict[str, Any]) -> float:
    """The size of the protocol's times, for telling two of them apart."""
    return max(1.0, abs(float(proto["t_start"])), abs(float(proto["t_end"])))


def _close(a: float, b: float, scale: float) -> bool:
    return abs(float(a) - float(b)) <= 1e-9 * scale


def check_times(times, proto: dict[str, Any]) -> None:
    """Refuse an engine's output unless it is at exactly the protocol's output
    times. The verdict compares rows, never times, so an engine that ran another
    horizon or grid would otherwise be scored row by row against BNGsim."""
    grid = output_times(proto)
    t = np.asarray(times, dtype=float).ravel()
    if t.shape != grid.shape or not np.all(np.abs(t - grid) <= 1e-9 * _time_scale(proto)):
        got = f"{t.size} times from {t[0]:g} to {t[-1]:g}" if t.size else "no times"
        raise RuntimeError(
            f"output is not at the protocol's times: {got}, where the protocol has "
            f"{grid.size} from {grid[0]:g} to {grid[-1]:g}")


def sbml_species(sbml: Path) -> tuple[list[str], dict[str, Any]]:
    """The SBML's state species, in document order, and a census of the file.

    A state species is one the SBML neither declares ``constant`` nor sets by an
    assignment rule: what an ODE solver integrates, and what every engine
    compares. The census records the others by id, so a reader sees what is left
    out and why.
    """
    import libsbml

    doc = libsbml.readSBMLFromFile(str(sbml))
    model = doc.getModel()
    if model is None:
        errors = [doc.getError(i).getMessage().strip() for i in range(doc.getNumErrors())]
        raise RuntimeError(f"libsbml cannot read {sbml.name}: {'; '.join(errors)[:300]}")
    rule_set = {model.getRule(i).getVariable() for i in range(model.getNumRules())
                if model.getRule(i).isAssignment()}
    state, constant, assigned = [], [], []
    for i in range(model.getNumSpecies()):
        sp = model.getSpecies(i)
        sid = sp.getId()
        if sp.getConstant():
            constant.append(sid)
        elif sid in rule_set:
            assigned.append(sid)
        else:
            state.append(sid)
    if not state:
        raise RuntimeError(f"{sbml.name} has no state species to compare")
    census = {
        "species": model.getNumSpecies(),
        "reactions": model.getNumReactions(),
        "events": model.getNumEvents(),
        "compared_species": len(state),
        "not_compared": {"constant": constant, "assignment_rule": assigned},
    }
    return state, census


def _bngsim_sbml_run(sim, proto: dict[str, Any], *, rtol: float, atol):
    """One BNGsim solve of an SBML protocol. An output start after the integration
    start is a first sample time at the integration start, dropped afterwards."""
    t0, t1 = float(proto["t_start"]), float(proto["t_end"])
    grid = output_times(proto)
    kw = {**_bngsim_steps(proto), **_bngsim_record_kw(sim)}
    if _close(grid[0], t0, _time_scale(proto)):
        return sim.run(t_span=(t0, t1), n_points=grid.size, rtol=rtol, atol=atol, **kw)
    return sim.run(sample_times=[t0, *grid.tolist()], rtol=rtol, atol=atol, **kw)


def _leading_rows(proto: dict[str, Any]) -> int:
    """Rows a solve reports before the output starts: the integration start, when
    the output starts later."""
    grid = output_times(proto)
    return 0 if _close(grid[0], float(proto["t_start"]), _time_scale(proto)) else 1


# How BNGsim's names are matched to SBML ids. In the definitions whose recorded results
# it changed (an SBML or Antimony sweep's correctness: bngsim_names_key), so a change
# restales them. 1: an id BNGsim renamed (bngsim 0.20.0's ``_ant_<id>`` for a word its
# expression evaluator keeps, such as null, time, t or In) is found by the id that
# ``describe`` gives the new name (``bngsim_names``).
BNGSIM_NAMES = "SBML id, else the name describe() gives it/1"


def bngsim_names_key(fmt: str) -> dict[str, Any]:
    """An SBML or Antimony sweep correctness job's key of how BNGsim's names are
    matched to SBML ids (``BNGSIM_NAMES``): bngsim 0.20.0's rows of a model with an
    id it renamed were BNGsim EXCEPTIONs before (no column for a compared species, or
    no species for a state). A timing runs only after a PASS, so none of such a model
    was recorded; the .net path reads no SBML id; and no core suite's recorded result
    met a renamed id."""
    return {"bngsim_names": BNGSIM_NAMES} if fmt in ("sbml", "antimony") else {}


def _bngsim_columns(result, species_ids: list[str], model) -> list[int]:
    """BNGsim's column of each compared SBML species, by SBML id (never by
    position), or by the name ``model`` gave an id it renamed (``bngsim_names``). A
    result's names, not the model's: an SBML event that assigns a parameter makes
    it a model state entry that the reported species omit."""
    pos = {name: i for i, name in enumerate(result.species_names)}
    name = bngsim_names(model, species_ids, pos)
    missing = [sid for sid in species_ids if name[sid] not in pos]
    if missing:
        raise RuntimeError(
            f"BNGsim reports no column for {len(missing)} compared SBML species "
            f"(e.g. {missing[:3]})")
    return [pos[name[sid]] for sid in species_ids]


class BngsimSBML(BngsimODE):
    """BNGsim reading the pinned SBML itself (``Model.from_sbml``).

    It reports concentrations, as every SBML engine here is asked to. ``atol`` is
    the plain float an SBML user passes, which BNGsim reads as a per-species
    ceiling; the ``.net`` path holds it exactly, to match run_network's reading,
    but no SBML reference reads it that way (libRoadRunner scales it per species),
    and on a model whose species are nanomolar an exact 1e-9 is no tolerance.
    """

    def __init__(self, sbml: Path, species_ids: list[str], proto: dict[str, Any]):
        import bngsim

        self.proto = proto
        self.species_ids = list(species_ids)
        self.lead = _leading_rows(proto)
        self.columns: list[int] | None = None
        t0 = time.perf_counter()
        self.model = bngsim.Model.from_sbml(str(sbml))
        self.load_seconds = time.perf_counter() - t0
        self.sim = bngsim.Simulator(self.model, method="ode")
        self.atol = float(proto["atol"])

    def run(self):
        return _bngsim_sbml_run(self.sim, self.proto, rtol=float(self.proto["rtol"]),
                                atol=self.atol)

    def trajectory(self, result) -> np.ndarray:
        if self.columns is None:
            self.columns = _bngsim_columns(result, self.species_ids, self.model)
        return np.array(result.species)[self.lead:, self.columns]

    def times(self, result) -> np.ndarray:
        return np.asarray(result.time)[self.lead:]

    def config(self, result) -> dict[str, Any]:
        return {**super().config(result), "input": "sbml (Model.from_sbml)",
                "atol": "float (per-species ceiling)"}


class RoadRunnerSBML(RoadRunnerODE):
    """libRoadRunner reading the pinned SBML.

    Each compared species is selected as a **concentration** (``[id]``), which is
    what BNGsim reports for an SBML model in any compartment. A warm run follows
    ``resetAll()``, not ``reset()``: an SBML event may assign a global parameter,
    which ``reset()`` would leave at its assigned value (issue #8).
    """

    def __init__(self, sbml: Path, species_ids: list[str], proto: dict[str, Any]):
        roadrunner = env.import_roadrunner()

        self.proto = proto
        self.lead = _leading_rows(proto)
        t0 = time.perf_counter()
        self.rr = roadrunner.RoadRunner(str(sbml))
        _rr_reduced(self.rr, proto)
        self.load_seconds = time.perf_counter() - t0
        self.rr.setIntegrator("cvode")
        integrator = self.rr.getIntegrator()
        integrator.setValue("relative_tolerance", float(proto["rtol"]))
        integrator.setValue("absolute_tolerance", float(proto["atol"]))
        _rr_steps(integrator, proto)
        self.rr.timeCourseSelections = ["time"] + [f"[{sid}]" for sid in species_ids]

    def run(self):
        p = self.proto
        grid = output_times(p)
        if self.lead:
            return self.rr.simulate(times=[float(p["t_start"]), *grid.tolist()])
        return self.rr.simulate(float(p["t_start"]), float(p["t_end"]), grid.size)

    def warm(self):
        self.rr.resetAll()
        return self.run()

    def trajectory(self, result) -> np.ndarray:
        return np.asarray(result)[self.lead:, 1:]

    def times(self, result) -> np.ndarray:
        return np.asarray(result)[self.lead:, 0]

    def config(self) -> dict[str, Any]:
        return {**super().config(), "output": "concentration", "reset": "resetAll"}


class CopasiSBML(CopasiODE):
    """COPASI reading the pinned SBML: columns by SBML id, as concentrations.

    An output start after the integration start is asked for as explicit output
    times (BASICO ``values``) over the whole duration; otherwise the call is the
    ``.net`` path's. A compared species COPASI leaves out of its output is filled
    only when it is fixed, as on the ``.net`` path (``CopasiODE.trajectory``).
    """

    def __init__(self, sbml: Path, species_ids: list[str], proto: dict[str, Any]):
        import basico

        self.selections = list(species_ids)
        self.proto = proto
        self.sbml = Path(sbml)
        self.filled = None
        t0 = time.perf_counter()
        self.dm = basico.load_model(str(sbml))
        self.load_seconds = time.perf_counter() - t0
        self.steps = _copasi_steps(self.dm, proto)

    def run(self):
        import basico

        p = self.proto
        t_start, t_end, n_steps = float(p["t_start"]), float(p["t_end"]), int(p["n_steps"])
        kw = dict(method="deterministic", r_tol=float(p["rtol"]), a_tol=float(p["atol"]),
                  automatic=False, use_concentrations=True, use_sbml_id=True, model=self.dm,
                  **self.steps)
        if _leading_rows(p):
            return basico.run_time_course(duration=t_end - t_start,
                                          values=output_times(p).tolist(), **kw)
        return basico.run_time_course(t_start, t_end - t_start, n_steps, **kw)

    warm = run

    @staticmethod
    def times(df) -> np.ndarray:
        return np.asarray(df.index, dtype=float)


# How a compartment's size is read for an amount-only species (``amount_sizes``): a
# key of the correctness definitions whose recorded results it changed
# (``amount_sizes_key``). 1: only a size that varies in time (a rate rule, an event,
# or an assignment rule reading the time, a state or a reaction's flux) is the
# compartment's id; any
# other is its value at t0, an assignment rule's or initial assignment's evaluated
# (libsbml). Before, any compartment a rule or initial assignment set was read as
# changing: AMICI was refused on biomd0000001027's Liver, ModelValue_57 x 0.0549.
AMOUNT_SIZES = "a size that varies in time, else its value at t0/1"


def amount_sizes_key(fmt: str) -> dict[str, Any]:
    """An SBML or Antimony correctness job's key of how a compartment's size is read
    for an amount-only species (``AMOUNT_SIZES``), where AMICI is the other engine (the
    amici-ode and amici-sens sweeps). It changes a result only where the reader had
    refused a size (AMICI's UNSUPPORTED): of 0.21.0's records, six amici-ode-sbml rows
    and none of a core suite or of a sweep where AMICI arbitrates. A .net reads no
    SBML size."""
    return {"amount_sizes": AMOUNT_SIZES} if fmt in ("sbml", "antimony") else {}


_CLOCK = "<time>"  # the clock, under a name no SBML id can have


def _ast_names(ast) -> set[str]:
    """Every identifier an SBML math expression reads, and ``_CLOCK`` for the clock."""
    import libsbml

    out: set[str] = set()
    stack = [ast] if ast is not None else []
    while stack:
        node = stack.pop()
        if node.getType() == libsbml.AST_NAME_TIME:
            out.add(_CLOCK)
        elif node.isName() or node.getType() == libsbml.AST_FUNCTION:
            if node.getName():
                out.add(node.getName())
        stack.extend(node.getChild(i) for i in range(node.getNumChildren()))
    return out


def varying_in_time(model) -> set[str]:
    """The SBML ids whose value can change during a run: every species neither
    constant nor a boundary species (reactions move it), every reaction (its id in
    math is its flux), the target of a rate rule or an event assignment, every id an
    algebraic rule reads, and an assignment rule's target whose formula reads the
    clock or any of these, directly or through other assignment rules and function
    definitions."""
    species = [model.getSpecies(i) for i in range(model.getNumSpecies())]
    out = {_CLOCK} | {sp.getId() for sp in species
                      if not sp.getConstant() and not sp.getBoundaryCondition()}
    out |= {model.getReaction(i).getId() for i in range(model.getNumReactions())}
    functions = {f.getId(): _ast_names(f.getMath())
                 for f in (model.getFunctionDefinition(i)
                           for i in range(model.getNumFunctionDefinitions()))}
    assigned: dict[str, set[str]] = {}
    for rule in (model.getRule(i) for i in range(model.getNumRules())):
        if rule.isRate():
            out.add(rule.getVariable())
        elif rule.isAlgebraic():
            out |= _ast_names(rule.getMath())
        else:
            names, todo = set(), list(_ast_names(rule.getMath()))
            while todo:  # through function definitions
                n = todo.pop()
                if n not in names:
                    names.add(n)
                    todo.extend(functions.get(n, ()))
            assigned[rule.getVariable()] = names
    for event in (model.getEvent(i) for i in range(model.getNumEvents())):
        out |= {event.getEventAssignment(j).getVariable()
                for j in range(event.getNumEventAssignments())}
    grew = True
    while grew:
        grew = False
        for var, names in assigned.items():
            if var not in out and names & out:
                out.add(var)
                grew = True
    return out


def compartment_size_at_t0(model, cid: str) -> float:
    """A compartment's size at the start: its assignment rule's or initial
    assignment's value (libsbml's evaluator, which follows the model's other rules,
    initial assignments and function definitions), else its ``size``; NaN where none
    gives one."""
    import libsbml

    rule = model.getAssignmentRuleByVariable(cid)
    ia = model.getInitialAssignmentBySymbol(cid)
    math = rule.getMath() if rule is not None else ia.getMath() if ia is not None else None
    if math is not None:
        return float(libsbml.SBMLTransforms.evaluateASTNode(math, model))
    comp = model.getCompartment(cid)
    return float(comp.getSize()) if comp is not None and comp.isSetSize() else float("nan")


def amount_sizes(sbml: Path, species_ids: list[str]) -> dict[str, float | str]:
    """The compared species AMICI holds as an amount: those with only substance
    units (``hasOnlySubstanceUnits``) in a compartment whose size is not 1, each with
    its compartment's size: a number where the size is constant in time (its value
    at t0, ``compartment_size_at_t0``), else the compartment's id (a size that varies,
    ``varying_in_time``, or one the SBML gives no value). AMICI's state for such a
    species is its amount, where every other engine here reports, and the SBML path
    compares, its concentration: the harness divides by the size. Winter 2017's 60
    compared species are all such."""
    import libsbml

    model = libsbml.readSBMLFromFile(str(sbml)).getModel()
    if model is None:
        return {}
    varying = varying_in_time(model)
    out: dict[str, float | str] = {}
    for sid in species_ids:
        sp = model.getSpecies(sid)
        if sp is None or not sp.getHasOnlySubstanceUnits():
            continue
        cid = sp.getCompartment()
        size = float("nan") if cid in varying else compartment_size_at_t0(model, cid)
        if not np.isfinite(size):
            out[sid] = cid
        elif size != 1.0:
            out[sid] = size
    return out


class AmiciSBML(AmiciODE):
    """AMICI reading the pinned SBML, from the protocol's start time. A compared
    species must be an AMICI state, read by SBML id. A species AMICI holds as an
    amount (``amount_sizes``) is read as its concentration: its amount over its
    compartment's size, fixed or, for a compartment AMICI integrates, at each time."""

    def __init__(self, sbml: Path, species_ids: list[str], proto: dict[str, Any]):
        import amici

        self.proto = proto
        self.build = amici_build(sbml, amici_sbml_options(proto))
        self.codegen_seconds = self.build.compile_seconds
        t1 = time.perf_counter()
        self.model = self.build.loaded.get_model()
        self.model.set_t0(float(proto["t_start"]))
        self.model.set_timepoints(output_times(proto))
        self.load_seconds = self.build.load_seconds + time.perf_counter() - t1
        pos = {sid: i for i, sid in enumerate(self.model.get_state_ids())}
        unmapped = [sid for sid in species_ids if sid not in pos]
        if unmapped:
            raise RuntimeError(
                f"AMICI has no state for {len(unmapped)} compared SBML species "
                f"(e.g. {unmapped[:3]})")
        self.idx = [pos[sid] for sid in species_ids]
        self.amounts = amount_sizes(sbml, species_ids)
        self.sizes = np.ones(len(species_ids))
        self.size_states: list[tuple[int, int]] = []  # (compared column, AMICI state)
        for k, sid in enumerate(species_ids):
            size = self.amounts.get(sid)
            if isinstance(size, float):
                self.sizes[k] = size
            elif size is not None:
                if size not in pos:
                    raise RuntimeError(
                        f"UNSUPPORTED: the harness cannot read {sid}'s concentration from "
                        f"AMICI's amount: its compartment {size} changes size and is no "
                        "AMICI state")
                self.size_states.append((k, pos[size]))

    def run(self):
        rdata, x = self._simulate()
        sizes = x[:, [j for _, j in self.size_states]] if self.size_states else None
        return np.asarray(rdata.ts, dtype=float), x[:, self.idx], sizes

    warm = run

    def trajectory(self, values) -> np.ndarray:
        out = np.asarray(values[1])
        if not self.amounts:
            return out
        out = out / self.sizes
        for col, (k, _) in enumerate(self.size_states):
            out[:, k] = out[:, k] / np.asarray(values[2])[:, col]
        return out

    def config(self) -> dict[str, Any]:
        return {**super().config(),
                **({"amount_over_size": dict(self.amounts)} if self.amounts else {})}

    @staticmethod
    def times(values) -> np.ndarray:
        return np.asarray(values[0])


# -- run_network on a network derived from the SBML --------------------------
# The derived network is checked with BNGsim on both sides at this tolerance
# (float atol on both), tight enough that what remains is the model, not the
# integration.
FAITHFULNESS_RTOL = 1e-10
FAITHFULNESS_ATOL = 1e-18
_NET_SPECIES_RE = re.compile(r"^(\s*\d+\s+)(\S+)(\s+)(\S+)(.*)$", re.DOTALL)


def net_species(lines: list[str]) -> list[tuple[int, str]]:
    """``(line index, name)`` of each species of a ``.net``, in order."""
    out: list[tuple[int, str]] = []
    inside = False
    for i, line in enumerate(lines):
        s = line.strip()
        if s.startswith("begin species"):
            inside = True
        elif s.startswith("end species"):
            break
        elif inside and s and not s.startswith("#"):
            m = _NET_SPECIES_RE.match(line)
            if m:
                out.append((i, m.group(2)))
    return out


def net_groups(lines: list[str]) -> dict[str, list[tuple[int, float]]]:
    """Each group (observable) of a ``.net``: its name and its ``(species index,
    weight)`` members, the index 0-based, as BNG2.pl resolved the pattern."""
    out: dict[str, list[tuple[int, float]]] = {}
    inside = False
    for line in lines:
        s = line.strip()
        if s.startswith("begin groups"):
            inside = True
        elif s.startswith("end groups"):
            break
        elif inside and s and not s.startswith("#"):
            fields = s.split()
            if len(fields) < 2:
                continue
            members = []
            for item in (fields[2].split(",") if len(fields) > 2 else []):
                weight, _, index = item.rpartition("*")
                members.append((int(index) - 1, float(weight) if weight else 1.0))
            out[fields[1]] = members
    return out


def species_key(name: str) -> tuple[str | None, str]:
    """``(compartment, molecule)`` of a one-molecule BNG species name, in either
    form BNG writes it (``@c::$M()`` in a ``.net``, ``@c:M()`` in an action);
    a fixed species' ``$`` is left out, as BNG2.pl leaves it out."""
    s = name.lstrip("$")
    comp = None
    if s.startswith("@"):
        comp, _, s = s[1:].partition(":")
        s = s.lstrip(":")
    s = s.lstrip("$")
    return comp, s[:-2] if s.endswith("()") else s


def align_derived(species_ids: list[str], lines: list[str]) -> tuple[list[int], list[str]]:
    """The derived network's species index of each compared SBML species, and the
    ids it cannot place. The converter writes an observable named after each SBML
    species, which BNG2.pl resolves to that species' index; failing that, the
    molecule is named after the id. Never by position."""
    rows = net_species(lines)
    groups = net_groups(lines)
    by_molecule: dict[str, list[int]] = {}
    for k, (_, name) in enumerate(rows):
        by_molecule.setdefault(species_key(name)[1], []).append(k)
    columns, missing = [], []
    for sid in species_ids:
        members = groups.get(sid)
        if members is not None and len(members) == 1 and members[0][1] == 1.0:
            columns.append(members[0][0])
        elif members is None and len(by_molecule.get(sid, [])) == 1:
            columns.append(by_molecule[sid][0])
        else:
            missing.append(sid)
    return columns, missing


def sample_phase(t0: float, t1: float, grid: np.ndarray, scale: float) -> dict[str, Any]:
    """How run_network samples one phase ``[t0, t1]``: the protocol's output times
    inside it and its end. ``{"dt", "n"}`` (run_network's ``sample_time n``) when
    those are equal steps from ``t0``, as for a single phase on the protocol's own
    grid; else ``{"times"}``, which run_network needs three of, so a phase with
    fewer gets midpoints (rows no output time reads)."""
    pts = [float(g) for g in grid if g > t0 + 1e-9 * scale and g <= t1 + 1e-9 * scale]
    if not pts or not _close(pts[-1], t1, scale):
        pts.append(float(t1))
    h = (t1 - t0) / len(pts)
    if all(_close(p, t0 + (k + 1) * h, scale) for k, p in enumerate(pts)):
        return {"dt": h, "n": len(pts)}
    while len(pts) < 3:
        knots = [t0, *pts]
        k = max(range(len(pts)), key=lambda i: knots[i + 1] - knots[i])
        pts.insert(k, (knots[k] + knots[k + 1]) / 2)
    return {"times": pts}


def stitch(outputs: list[tuple[np.ndarray, np.ndarray]], phases: list[dict[str, Any]],
           grid: np.ndarray, scale: float) -> tuple[np.ndarray, np.ndarray]:
    """The protocol's output rows from the phases' outputs. Each phase's rows are
    its start and its samples; an output time at a boundary between phases is the
    earlier phase's last row, the state before the next phase's changes."""
    times, rows = [], []
    for g in grid:
        if _close(g, phases[0]["t_start"], scale):
            j = 0
        else:
            j = next((j for j, ph in enumerate(phases)
                      if g > ph["t_start"] + 1e-9 * scale and g <= ph["t_end"] + 1e-9 * scale),
                     None)
            if j is None:
                raise RuntimeError(f"no phase of the derived protocol covers t={g:g}")
        t, v = outputs[j]
        k = int(np.argmin(np.abs(np.asarray(t) - g)))
        if not _close(t[k], g, scale):
            raise RuntimeError(f"phase {j} has no output row at t={g:g}")
        times.append(float(t[k]))
        rows.append(np.asarray(v)[k])
    return np.asarray(times), np.vstack(rows)


def boundary_times(phases: list[dict[str, Any]], grid: np.ndarray, scale: float) -> list[float]:
    """Output times at which the derived protocol changes the state between
    phases, where an SBML event fired. What is reported at that instant, before
    or after the change, is the conversion's convention, not the network's."""
    marks = [ph["t_start"] for ph in phases if ph["changes"]]
    return [float(g) for g in grid if any(_close(g, m, scale) for m in marks)]


def _set_net_values(lines: list[str], rows: list[tuple[int, str]],
                    values: dict[int, float]) -> list[str]:
    """A copy of a ``.net``'s lines with the given species' values replaced."""
    out = list(lines)
    for k, value in values.items():
        i = rows[k][0]
        m = _NET_SPECIES_RE.match(out[i])
        out[i] = f"{m.group(1)}{m.group(2)}{m.group(3)}{value!r}{m.group(5)}"
    return out


def _summarized_command(cmd: list[str], phase: dict[str, Any]) -> list[str]:
    """A phase's recorded command, with a list of sample times summarized."""
    if "times" not in phase:
        return cmd
    n = len(phase["times"])
    return [*cmd[:-n], f"<{n} sample times, {phase['times'][0]:g} to {phase['times'][-1]:g}>"]


def _phase_command(net: Path, phase: dict[str, Any], rtol: float, atol: float,
                   out_prefix: Path) -> list[str]:
    """The run_network call for one phase, as BNG2.pl makes it."""
    cmd = [
        *env.run_network_launch(),
        str(env.run_network_bin()), "-o", str(out_prefix), "-p", "cvode",
        "-a", repr(float(atol)), "-r", repr(float(rtol)),
    ]
    if float(phase["t_start"]) != 0.0:
        cmd += ["-i", repr(float(phase["t_start"]))]
    cmd += ["--cdat", "1", "--fdat", "0", "-g", str(net), str(net)]
    if "dt" in phase:
        cmd += [repr(float(phase["dt"])), str(int(phase["n"]))]
    else:
        cmd += [repr(float(t)) for t in phase["times"]]
    return cmd


class RunNetworkSBML:
    """run_network on the network derived from the SBML (``derive_network``).

    The protocol runs as BNG2.pl runs a sequence of ``simulate`` actions: a fresh
    run_network per phase, each from the ``.net`` with the species set to the last
    row the phase before wrote, and to any value the protocol sets in between (an
    SBML event's assignment). An event-free model on its own output grid is one
    run_network call, exactly as on the ``.net`` path. Columns are the compared
    species, found in the derived network by name.
    """

    NAME = "run_network"
    INPUT = "derived"

    def __init__(self, derived: dict[str, Any], proto: dict[str, Any], out_prefix: Path, *,
                 timeout: float):
        self.net = Path(derived["net"])
        self.phases = derived["phases"]
        self.columns = derived["columns"]
        self.boundary = derived.get("boundary_times", [])
        self.proto = proto
        self.out_prefix = Path(out_prefix)
        self.out_prefix.parent.mkdir(parents=True, exist_ok=True)
        self.timeout = timeout
        self.lines = self.net.read_text(encoding="utf-8").splitlines(keepends=True)
        self.rows = net_species(self.lines)
        self.commands: list[list[str]] = []

    def _phase_net(self, j: int, state: np.ndarray | None, changes) -> Path:
        if j == 0 and not changes:
            return self.net
        values: dict[int, float] = {}
        if state is not None:
            values.update({k: float(v) for k, v in enumerate(state)})
        values.update({int(k): float(v) for k, v in changes})
        path = self.out_prefix.parent / f"{self.out_prefix.name}_phase{j}.net"
        path.write_text("".join(_set_net_values(self.lines, self.rows, values)), encoding="utf-8")
        return path

    def _solve(self, j: int, net: Path, phase: dict[str, Any], prefix: Path):
        """One phase: its output times, every species' values, and what the record
        shows of the call."""
        p = self.proto
        cmd = _phase_command(net, phase, float(p["rtol"]), float(p["atol"]), prefix)
        t, values, _ = _run_network(cmd, prefix, timeout=self.timeout)
        return t, values, _summarized_command(recorded_command(cmd), phase)

    def run(self):
        p = self.proto
        outputs = []
        state = None
        commands = []
        for j, phase in enumerate(self.phases):
            net = self._phase_net(j, state, phase["changes"])
            prefix = Path(f"{self.out_prefix}_p{j}")
            t, values, recorded = self._solve(j, net, phase, prefix)
            if values.shape[1] != len(self.rows):
                raise RuntimeError(f"{self.NAME} wrote {values.shape[1]} species columns, "
                                   f"the derived network has {len(self.rows)}")
            outputs.append((t, values))
            state = values[-1]
            commands.append(recorded)
        self.commands = commands
        times, rows = stitch(outputs, self.phases, output_times(p), _time_scale(p))
        return times, rows[:, self.columns]

    warm = run

    @staticmethod
    def trajectory(values) -> np.ndarray:
        return np.asarray(values[1])

    @staticmethod
    def times(values) -> np.ndarray:
        return np.asarray(values[0])

    def config(self) -> dict[str, Any]:
        return {"solver": "dense", "input": "network derived from the SBML",
                "phases": len(self.phases), "commands": self.commands,
                "boundary_times": self.boundary,
                **sedml_settings(self.proto, RUN_NETWORK_SEDML)}


class Bng3SBML(RunNetworkSBML):
    """BNG3 on the network derived from the SBML, through the same phases as
    run_network: each phase's ``.net`` (the state the last phase left, and any value
    the protocol sets in between) read and simulated by BNGL actions
    (``_Bng3Actions``). It shares run_network's derivation and so its applicability
    (``_not_applicable``). BNG3 reads SBML itself only through its Atomizer, which
    would test that import rather than its solver, so it is not used here."""

    NAME = "bng3"
    INPUT = "derived"

    def __init__(self, derived: dict[str, Any], proto: dict[str, Any], out_prefix: Path, *,
                 timeout: float):
        super().__init__(derived, proto, out_prefix, timeout=timeout)
        env.import_bng3()
        # One loaded action file per phase: a phase reads the same path every run,
        # rewritten by ``_phase_net`` with that run's state before it is executed (a
        # phase handed another path is loaded again, so it never reads a stale one).
        self._actions: dict[int, _Bng3Actions] = {}

    def _solve(self, j: int, net: Path, phase: dict[str, Any], prefix: Path):
        p = self.proto
        engine = self._actions.get(j)
        if engine is None or engine.net != Path(net).resolve():
            t0, t1 = float(phase["t_start"]), float(phase["t_end"])
            grid = ({"t_end": t1, "n_steps": int(phase["n"])} if "dt" in phase
                    else {"times": [t0, *(float(t) for t in phase["times"])]})
            engine = _Bng3Actions(net, prefix, t_start=t0, rtol=float(p["rtol"]),
                                  atol=float(p["atol"]), max_step=p.get("max_step"), **grid)
            self._actions[j] = engine
        t, values, _ = read_dat(engine.launch())
        return t, values, engine.recorded

    def config(self) -> dict[str, Any]:
        return {"integrator": "CVODE (BNG3's native backend)",
                "linear_solver": bng3_linear_solver(len(self.rows)),
                "version": env.bng3_version(),
                "input": "network derived from the SBML, by BNGL actions (readFile + simulate)",
                "phases": len(self.phases), "actions": self.commands,
                "boundary_times": self.boundary,
                **sedml_settings(self.proto, BNG3_SEDML)}


def _bngsim_net_phases(net: Path, phases: list[dict[str, Any]], proto: dict[str, Any],
                       rtol: float, atol: float) -> tuple[np.ndarray, np.ndarray]:
    """BNGsim on the derived network, through the same phases run_network runs:
    the faithfulness check of the derivation and of the phase driver at once."""
    import bngsim

    model = bngsim.Model.from_net(str(net))
    sim = bngsim.Simulator(model, method="ode")
    outputs = []
    state = None
    for j, phase in enumerate(phases):
        if state is None:
            model.reset()
            values = np.asarray(model.get_state(), dtype=float)
        else:
            values = np.array(state, dtype=float)
        for k, v in phase["changes"]:
            values[int(k)] = float(v)
        model.set_state(values)
        t0, t1 = float(phase["t_start"]), float(phase["t_end"])
        if "dt" in phase:
            r = sim.run(t_span=(t0, t1), n_points=int(phase["n"]) + 1, rtol=rtol, atol=atol)
        else:
            r = sim.run(sample_times=[t0, *phase["times"]], rtol=rtol, atol=atol)
        out = np.array(r.species)
        outputs.append((np.asarray(r.time), out))
        state = out[-1]
    return stitch(outputs, phases, output_times(proto), _time_scale(proto))


def derive_network(sbml: Path, species_ids: list[str], proto: dict[str, Any], workdir: Path, *,
                   timeout: float, stage=lambda text: None) -> dict[str, Any]:
    """The network run_network reads for an SBML model, or why there is none.

    1. ``bngsim.convert.sbml_to_bngl`` (strict) writes compartmental BNGL; a
       fixed-time SBML event becomes a ``setConcentration`` between ``simulate``
       phases. A model it refuses has no faithful BNGL form.
    2. BNG2.pl generates the ``.net`` from it.
    3. Each compared species is found in the network by name, and each phase is
       sampled at the protocol's output times.
    4. BNGsim on the derived network, run through those phases, must reproduce
       BNGsim on the SBML at a tight tolerance, away from the instants the state
       is changed (``boundary_times``). A converter that dropped an event, say,
       fails here.

    Returns ``{"applicable": True, "net", "columns", "phases", "boundary_times",
    "info"}``, or ``{"applicable": False, "reason", "info"}``. Model preparation:
    charged to no engine.
    """
    import bngsim
    from bngsim.convert import parse_bngl_protocol, sbml_to_bngl

    workdir = Path(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    info: dict[str, Any] = {}

    def not_applicable(reason: str) -> dict[str, Any]:
        return {"applicable": False, "reason": reason[:400], "info": info}

    t_start, t_end = float(proto["t_start"]), float(proto["t_end"])
    grid = output_times(proto)
    scale = _time_scale(proto)

    stage("sbml_to_bngl")
    t0 = time.perf_counter()
    try:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            report = sbml_to_bngl(str(sbml), str(workdir / f"{sbml.stem}.bngl"), strict=True,
                                  t_span=(t_start, t_end), n_points=grid.size)
    except bngsim.ConversionError as exc:
        return not_applicable(f"no faithful BNGL form: bngsim.convert.sbml_to_bngl refuses it "
                              f"({exc})")
    except Exception as exc:  # noqa: BLE001 - the converter's failure, not run_network's
        return not_applicable(f"bngsim.convert.sbml_to_bngl failed: {type(exc).__name__}: {exc}")
    info["conversion_seconds"] = time.perf_counter() - t0
    info["converter_notes"] = sorted({str(w.message)[:300] for w in caught})
    info["bngsim_only"] = [str(x)[:300] for x in (report.bngsim_only or [])]
    text = report.output_text

    # The phases: the converter's simulate steps and the state changes between them.
    phases: list[dict[str, Any]] = []
    pending: list[tuple[str, float]] = []
    steps = parse_bngl_protocol(text).steps if "begin actions" in text else ()
    for step in steps:
        kind = getattr(step, "kind", None)
        if type(step).__name__ == "StateChange":
            if kind != "set_concentration" or step.value is None or step.value_expr:
                return not_applicable(f"the derived protocol has a {kind} step ({step.target}), "
                                      f"which this run_network driver does not run")
            pending.append((step.target, float(step.value)))
        elif kind == "simulate" and getattr(step, "method", "ode") == "ode":
            a, b = (float(x) for x in step.t_span)
            phases.append({"t_start": a, "t_end": b, "changes": pending})
            pending = []
        else:
            return not_applicable(f"the derived protocol has a {kind} step, which this "
                                  f"run_network driver does not run")
    if not phases:
        phases = [{"t_start": t_start, "t_end": t_end, "changes": pending}]
        pending = []
    if pending:
        return not_applicable("the derived protocol changes the state after its last phase")
    ends = [(ph["t_start"], ph["t_end"]) for ph in phases]
    if (not _close(ends[0][0], t_start, scale) or not _close(ends[-1][1], t_end, scale)
            or any(not _close(ends[j][0], ends[j - 1][1], scale) for j in range(1, len(ends)))):
        return not_applicable(f"the derived protocol's phases {ends} do not run "
                              f"[{t_start:g}, {t_end:g}] in order")

    stage("BNG2.pl network generation")
    try:
        net, info["netgen_seconds"] = generate_network(
            text, "generate_network({overwrite=>1})", workdir / "netgen", timeout=timeout)
    except Exception as exc:  # noqa: BLE001
        return not_applicable(f"BNG2.pl cannot build the derived model: {exc}")
    info["network"] = network_size(net)

    net_lines = net.read_text(encoding="utf-8").splitlines(keepends=True)
    rows = net_species(net_lines)
    columns, unaligned = align_derived(species_ids, net_lines)
    if unaligned:
        return not_applicable(f"cannot find {len(unaligned)} compared species in the derived "
                              f"network by name (e.g. {unaligned[:3]})")
    keys = {species_key(name): k for k, (_, name) in enumerate(rows)}
    for ph in phases:
        changes = []
        for target, value in ph["changes"]:
            k = keys.get(species_key(target))
            if k is None:
                return not_applicable(f"the derived protocol sets {target}, which is not a "
                                      f"species of the derived network")
            changes.append([k, value])
        ph["change_targets"] = [target for target, _ in ph["changes"]]
        ph["changes"] = changes
        ph.update(sample_phase(ph["t_start"], ph["t_end"], grid, scale))
    boundary = boundary_times(phases, grid, scale)

    stage("faithfulness check (BNGsim on the derived network vs on the SBML)")
    try:
        _, derived = _bngsim_net_phases(net, phases, proto, FAITHFULNESS_RTOL, FAITHFULNESS_ATOL)
        model = bngsim.Model.from_sbml(str(sbml))
        result = _bngsim_sbml_run(bngsim.Simulator(model, method="ode"), proto,
                                  rtol=FAITHFULNESS_RTOL, atol=FAITHFULNESS_ATOL)
        source = np.array(result.species)[_leading_rows(proto):,
                                          _bngsim_columns(result, species_ids, model)]
    except Exception as exc:  # noqa: BLE001
        return not_applicable(f"the faithfulness check could not run: {type(exc).__name__}: {exc}")
    keep = np.array([not any(_close(g, b, scale) for b in boundary) for g in grid])
    # The vendored verdict alone decides (the timing job derives the network too,
    # and decides the same way); the per-species check is recorded beside it.
    verdict = _vendored_verdict(derived[:, columns][keep], source[keep], FAITHFULNESS_ATOL)
    check = species_check(derived[:, columns][keep], source[keep], FAITHFULNESS_ATOL,
                          species=species_ids, times=grid[keep])
    info["faithfulness"] = {
        "passed": bool(verdict.get("passed")),
        "max_err_over_peak": verdict.get("max_err_over_peak"),
        "species_check": _check_summary(check),
        "rtol": FAITHFULNESS_RTOL, "atol": FAITHFULNESS_ATOL,
        "rows_not_compared": boundary,
    }
    if not verdict.get("passed"):
        return not_applicable(
            f"the derived network is not faithful: BNGsim on it misses BNGsim on the SBML "
            f"by {verdict.get('max_err_over_peak'):.3g} of a species' peak")
    info["phases"] = len(phases)
    return {"applicable": True, "net": str(net), "columns": columns, "phases": phases,
            "boundary_times": boundary, "info": info}


SBML_REFERENCE_ENGINES: dict[str, type] = {
    RunNetworkSBML.NAME: RunNetworkSBML,
    RoadRunnerSBML.NAME: RoadRunnerSBML,
    CopasiSBML.NAME: CopasiSBML,
    AmiciSBML.NAME: AmiciSBML,
    Bng3SBML.NAME: Bng3SBML,
    CatalystSBML.NAME: CatalystSBML,
    CatalystFbdfSBML.NAME: CatalystFbdfSBML,
}


def _derived_readers() -> list[str]:
    """The references of an SBML model that read the network derived from it:
    run_network, which it is derived for, and every other registered reference that
    reads it (BNG3). They apply only where a faithful network can be derived
    (``_not_applicable``)."""
    return ["run_network", *(n for n, c in SBML_REFERENCE_ENGINES.items()
                             if n != "run_network" and getattr(c, "INPUT", None) == "derived")]


# --------------------------------------------------------------------------- #
# Antimony models: a member of ode-net or ode-sbml, converted at job time
# --------------------------------------------------------------------------- #
# The cross-format check's reference: BNGsim on the source the .ant came from.
CROSS_FORMAT_ENGINES = {"bngl": "bngsim_net", "sbml": "bngsim_sbml"}


def _sha256_text(text: str) -> str:
    import hashlib

    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sbml_to_antimony(sbml: Path) -> str:
    """libantimony's Antimony for an SBML file (its main module)."""
    import antimony

    antimony.clearPreviousLoads()
    if antimony.loadSBMLFile(str(sbml)) < 0:
        raise RuntimeError(f"libantimony cannot read {Path(sbml).name}: "
                           f"{(antimony.getLastError() or '').strip()[:300]}")
    text = antimony.getAntimonyString(antimony.getMainModuleName())
    if not text:
        raise RuntimeError(f"libantimony wrote no Antimony for {Path(sbml).name}")
    return text


def antimony_to_sbml(ant: Path) -> str:
    """The SBML libantimony writes for an Antimony file's main module: what
    tellurium's ``loada`` hands libRoadRunner, what AMICI's ``antimony2sbml``
    hands its SBML importer, and what ``Model.from_antimony`` reads internally."""
    import antimony

    antimony.clearPreviousLoads()
    if antimony.loadAntimonyFile(str(ant)) < 0:
        raise RuntimeError(f"libantimony cannot read {Path(ant).name}: "
                           f"{(antimony.getLastError() or '').strip()[:300]}")
    text = antimony.getSBMLString(antimony.getMainModuleName())
    if not text:
        raise RuntimeError(f"libantimony wrote no SBML for {Path(ant).name}")
    return text


class BngsimAntimony(BngsimSBML):
    """BNGsim reading the ``.ant`` (``Model.from_antimony``: libantimony, then its
    SBML loader), reporting the compared species by SBML id. Its load is the
    whole read, the conversion included; ``atol`` is a plain float, as on the SBML
    path."""

    def __init__(self, ant: Path, species_ids: list[str], proto: dict[str, Any]):
        import bngsim

        self.proto = proto
        self.species_ids = list(species_ids)
        self.lead = _leading_rows(proto)
        self.columns: list[int] | None = None
        t0 = time.perf_counter()
        self.model = bngsim.Model.from_antimony(str(ant))
        self.load_seconds = time.perf_counter() - t0
        self.sim = bngsim.Simulator(self.model, method="ode")
        self.atol = float(proto["atol"])

    def config(self, result) -> dict[str, Any]:
        return {**BngsimODE.config(self, result), "input": "antimony (Model.from_antimony)",
                "atol": "float (per-species ceiling)"}


class _ReadsAntimony:
    """An SBML-reading reference given the ``.ant``: it converts it with
    libantimony (``antimony_to_sbml``) inside its own build, into its own
    directory, and reads that SBML. The conversion is part of its load, as it is
    of BNGsim's, and is also recorded alone (``antimony_seconds``)."""

    INPUT = "antimony"

    def __init__(self, ant: Path, species_ids: list[str], proto: dict[str, Any],
                 workdir: Path):
        t0 = time.perf_counter()
        text = antimony_to_sbml(Path(ant))
        self.antimony_seconds = time.perf_counter() - t0
        workdir = Path(workdir)
        workdir.mkdir(parents=True, exist_ok=True)
        sbml = workdir / "model.xml"
        sbml.write_text(text, encoding="utf-8")
        self.sbml_sha256 = _sha256_text(text)
        super().__init__(sbml, species_ids, proto)
        self.load_seconds += self.antimony_seconds

    def config(self) -> dict[str, Any]:
        return {**super().config(), "input": "antimony -> SBML (libantimony)",
                "antimony_seconds": self.antimony_seconds, "sbml_sha256": self.sbml_sha256}


class RoadRunnerAntimony(_ReadsAntimony, RoadRunnerSBML):
    """libRoadRunner on the ``.ant``, through libantimony's SBML."""


class CopasiAntimony(_ReadsAntimony, CopasiSBML):
    """COPASI on the ``.ant``, through libantimony's SBML."""


class AmiciAntimony(_ReadsAntimony, AmiciSBML):
    """AMICI on the ``.ant``, through libantimony's SBML (its own
    ``antimony2sbml`` makes the same two calls); compiled beside it."""


# The references of an Antimony model: every reference that reads SBML, given the
# .ant. run_network reads no Antimony; the cross-format check covers the .net.
ANTIMONY_REFERENCE_ENGINES: dict[str, type] = {
    RoadRunnerAntimony.NAME: RoadRunnerAntimony,
    CopasiAntimony.NAME: CopasiAntimony,
    AmiciAntimony.NAME: AmiciAntimony,
}


class BngsimSourceNet(BngsimODE):
    """The cross-format check's reference for a ``.net`` member: BNGsim on the
    ``.net`` the ``.ant`` came from, at the same rtol and the same float atol as
    BNGsim on the ``.ant`` (so only the reader differs), its columns the compared
    SBML ids through the export's name map. The exported SBML has one compartment
    of volume 1, so an amount is a concentration."""

    NAME = CROSS_FORMAT_ENGINES["bngl"]

    def __init__(self, net: Path, species_names: list[str], name_to_id: dict[str, str],
                 species_ids: list[str], proto: dict[str, Any]):
        super().__init__(net, proto)
        self.atol = float(proto["atol"])
        pos = {name_to_id[n]: i for i, n in enumerate(species_names) if n in name_to_id}
        missing = [sid for sid in species_ids if sid not in pos]
        if missing:
            raise RuntimeError(f"cannot place {len(missing)} compared species in the .net "
                               f"(e.g. {missing[:3]}); the export's name map is wrong")
        self.columns = [pos[sid] for sid in species_ids]

    def trajectory(self, result) -> np.ndarray:
        return np.array(result.species)[:, self.columns]

    @staticmethod
    def times(result) -> np.ndarray:
        return np.asarray(result.time)

    def config(self, result) -> dict[str, Any]:
        return {**super().config(result), "input": ".net (Model.from_net)",
                "atol": "float (per-species ceiling)"}


def _registry(prep: dict[str, Any]) -> dict[str, type]:
    """The reference engines of a prepared model, by its format."""
    if prep.get("format") == "antimony":
        return ANTIMONY_REFERENCE_ENGINES
    return REFERENCE_ENGINES


def is_cross_format(job: Job) -> bool:
    """Whether ``job`` is an Antimony member's cross-format check."""
    engines = getattr(job, "engines", None)
    return engines in {f"bngsim-vs-{n}" for n in CROSS_FORMAT_ENGINES.values()}


def job_references(job: Job) -> tuple[str, ...]:
    """The reference engines a job compares BNGsim against, by name."""
    if is_cross_format(job):
        return (job.engines.split("-vs-", 1)[1],)
    if ((getattr(job, "definition", None) or {}).get("input") or {}).get("format") == "antimony":
        return tuple(ANTIMONY_REFERENCE_ENGINES)
    return tuple(REFERENCE_ENGINES)


def antimony_engines_id() -> str:
    """The ``engines`` id segment of an Antimony member's correctness and timing."""
    return "bngsim-vs-" + "-".join(ANTIMONY_REFERENCE_ENGINES)


def antimony_jobs(problem: Problem) -> list[Job]:
    """An Antimony member's jobs: correctness against the references and timing,
    as for any ODE model, and the cross-format check (BNGsim on the ``.ant``
    against BNGsim on its source), a correctness job of its own."""
    fmt = problem.source["format"]
    proto = protocol(problem)
    engines = antimony_engines_id()
    # The conversion is part of what the job computes: a new libantimony restales it
    # (bngsim's own SBML export, on the .net path, rides bngsim's fingerprint).
    conversion = {"format": "antimony", "from": fmt, "harness": ANTIMONY_HARNESS_VERSION,
                  "antimony": env.antimony_identity().get("version")}
    base = {
        "harness": f"{CAPABILITY}/{engines}/{HARNESS_VERSION}",
        "source_sha256": problem.source["sha256"],
        "protocol": proto,
        "setting": {"solver": "auto", "codegen": "auto"},
        "reference_versions": {
            "roadrunner": env.roadrunner_identity().get("version"),
            "copasi": env.copasi_identity().get("version"),
            "amici": env.amici_version(),
        },
        "input": conversion,
        **amici_budget_key(proto),
    }
    est_c, est_t = planning_seconds(problem)
    budget = engine_budget_seconds(problem)
    backstop = (len(ANTIMONY_REFERENCE_ENGINES) + 2) * budget
    correctness = Job(
        CAPABILITY, problem.id, engines, "auto", CORRECTNESS,
        definition={**base, "verdict": VERDICT_VERSION},
        est_seconds=est_c,
        timeout_seconds=max(MIN_TIMEOUT_SECONDS, TIMEOUT_FACTOR * est_c, backstop),
    )
    timing = Job(
        CAPABILITY, problem.id, engines, "auto", TIMING,
        definition={**base, "timing": TIMING_PROTOCOL, "timing_check": REPRO_CHECK_VERSION},
        est_seconds=est_t,
        timeout_seconds=max(MIN_TIMEOUT_SECONDS, TIMEOUT_FACTOR * est_t),
        requires=correctness.id,
    )
    xf = f"bngsim-vs-{CROSS_FORMAT_ENGINES[fmt]}"
    est_x = cross_format_seconds(problem)
    cross = Job(
        CAPABILITY, problem.id, xf, "auto", CORRECTNESS,
        definition={"harness": f"{CAPABILITY}/{xf}/{HARNESS_VERSION}",
                    "source_sha256": problem.source["sha256"], "protocol": proto,
                    "setting": {"solver": "auto", "codegen": "auto"},
                    "input": conversion, "verdict": VERDICT_VERSION},
        est_seconds=est_x,
        timeout_seconds=max(MIN_TIMEOUT_SECONDS, TIMEOUT_FACTOR * est_x, 3 * budget),
    )
    return [correctness, timing, cross]


def cross_format_seconds(problem: Problem) -> float:
    """Planning only: the cross-format check is two BNGsim solves and the
    conversion, a fraction of a correctness job."""
    est_c, _ = planning_seconds(problem)
    return 60.0 + 0.25 * est_c


def _prepare_antimony(problem: Problem, ctx: dict[str, Any]) -> dict[str, Any]:
    """The ``.ant`` of a derived member, written in the job's own scratch, and
    what the engines compare. Model preparation, charged to no engine.

    A ``.net`` member's SBML is the one ode-net's references read (the ``.net``
    BNG2.pl generates, written by ``bngsim.convert.write_sbml``), and every
    ``.net`` species is compared, in BNGsim's order, by its SBML id. An SBML
    member's is the pinned file, and its state species are compared, as on the
    SBML path. libantimony converts that SBML to the ``.ant``; the ``.ant`` is then
    read back once here, to check that it keeps every compared species (a
    conversion that loses one is a bad test input, not an engine's failure)."""
    fmt = problem.source["format"]
    proto = protocol(problem)
    workdir = Path(ctx["workdir"])
    prep: dict[str, Any] = {"format": "antimony", "source_format": fmt, "proto": proto}
    if fmt == "bngl":
        net = prepare_network(problem, ctx, proto["netgen"])
        info = net["info"]
        source_sbml = Path(net["sbml"])
        missing = [n for n in net["species_names"] if n not in net["name_to_id"]]
        if missing:
            raise RuntimeError(f"the SBML export names no id for {len(missing)} species "
                               f"(e.g. {missing[:3]})")
        species_ids = [net["name_to_id"][n] for n in net["species_names"]]
        prep.update(net=net["net"], species_names=net["species_names"],
                    name_to_id=net["name_to_id"])
        _, census = sbml_species(source_sbml)
    else:
        pinned = fetch.model_file(problem.source, ctx["cache_dir"])
        (workdir / "sbml").mkdir(parents=True, exist_ok=True)
        source_sbml = workdir / "sbml" / pinned.name
        shutil.copyfile(pinned, source_sbml)
        species_ids, census = sbml_species(source_sbml)
        size = {"species": census["species"], "reactions": census["reactions"]}
        info = {"network": size, "sbml": census}
        if problem.size.get("reactions") not in (None, size["reactions"]):
            info["size_mismatch"] = {"spec": problem.size, "sbml": size}

    t0 = time.perf_counter()
    text = sbml_to_antimony(source_sbml)
    seconds = time.perf_counter() - t0
    (workdir / "antimony").mkdir(parents=True, exist_ok=True)
    ant = workdir / "antimony" / "model.ant"
    ant.write_text(text, encoding="utf-8")
    source_text = source_sbml.read_bytes()
    conversion: dict[str, Any] = {
        "from": fmt,
        "via": ("BNGL -> .net (BNG2.pl) -> SBML (bngsim.convert.write_sbml) -> Antimony"
                if fmt == "bngl" else "pinned SBML -> Antimony"),
        "antimony": env.antimony_identity().get("version"),
        "sbml_sha256": __import__("hashlib").sha256(source_text).hexdigest(),
        "ant_sha256": _sha256_text(text),
        "ant_bytes": len(text.encode("utf-8")),
        "conversion_seconds": seconds,
        "compared_species": len(species_ids),
    }
    # Read the .ant back once: every compared species must survive the conversion.
    t0 = time.perf_counter()
    back = workdir / "antimony" / "readback.xml"
    back.write_text(antimony_to_sbml(ant), encoding="utf-8")
    conversion["readback_seconds"] = time.perf_counter() - t0
    import libsbml

    model = libsbml.readSBMLFromFile(str(back)).getModel()
    have = {model.getSpecies(i).getId() for i in range(model.getNumSpecies())} if model else set()
    lost = [sid for sid in species_ids if sid not in have]
    if lost:
        raise RuntimeError(f"the .ant loses {len(lost)} compared species "
                           f"(e.g. {lost[:3]}): libantimony's conversion is not faithful")
    if model is not None:
        _, back_census = sbml_species(back)
        conversion["readback"] = {k: back_census[k] for k in
                                  ("species", "reactions", "events", "compared_species")}
    info["antimony"] = conversion
    prep.update(ant=ant, source_sbml=source_sbml, species_ids=species_ids, info=info)
    prep["info"].setdefault("sbml", census)
    return prep


def _compared_species(prep: dict[str, Any]) -> list[str] | None:
    """The compared species: SBML ids on the SBML and Antimony paths, BNGsim's
    species names on the ``.net`` path."""
    if prep.get("format") in ("sbml", "antimony"):
        return prep.get("species_ids")
    return prep.get("species_names")


def _cold_bngsim_source(prep: dict[str, Any]):
    """The cross-format check's reference, cold: BNGsim on the source format."""
    def fn(stage):
        t0 = time.perf_counter()
        stage(BUILD_STAGE["bngsim"])
        proto = prep["proto"]
        if prep["source_format"] == "bngl":
            engine = BngsimSourceNet(prep["net"], prep["species_names"], prep["name_to_id"],
                                     prep["species_ids"], proto)
        else:
            engine = BngsimSBML(prep["source_sbml"], prep["species_ids"], proto)
        stage("first solve")
        result = engine.run()
        check_times(engine.times(result), proto)
        return (engine.trajectory(result),
                {**engine.config(result), "cold_seconds": time.perf_counter() - t0})
    return fn


def run_cross_format(job: Job, problem: Problem, ctx: dict[str, Any]) -> dict[str, Any]:
    """The cross-format check: BNGsim on the ``.ant`` against BNGsim on the source
    it came from, scored by the ODE gate (vendored verdict AND per-species check).
    Each BNGsim read builds and solves cold in its own fork, under the per-engine
    budget, as in the correctness job."""
    try:
        prep = _prepare(problem, ctx)
    except Exception as exc:  # noqa: BLE001
        return {"outcome": "BAD_TEST", "error": f"{type(exc).__name__}: {exc}"}
    proto, info = prep["proto"], prep["info"]
    workdir = Path(ctx["workdir"])
    budget = float(ctx.get("engine_budget_seconds") or engine_budget_seconds(problem))
    info["engine_budget_seconds"] = budget
    source = CROSS_FORMAT_ENGINES[prep["source_format"]]

    def isolated(name: str, fn) -> dict[str, Any]:
        _progress(f"{name}: start (budget {budget:g} s; {_threads()} threads in the worker)")
        out = run_isolated(fn, budget, workdir / "isolated" / name)
        _progress(f"{name}: {out.get('error') or 'done'} after {out['seconds']:.1f} s")
        return out

    bn, bn_error = None, None
    out = isolated("bngsim", _cold_bngsim(prep))
    if "error" in out:
        bn_error = out["error"]
    else:
        info["bngsim"] = out["config"]
        bn = out["trajectory"]
    refs: dict[str, np.ndarray] = {}
    ref_errors: dict[str, str] = {}
    references: dict[str, Any] = {}
    out = isolated(source, _cold_bngsim_source(prep))
    if "error" in out:
        ref_errors[source] = out["error"]
    else:
        refs[source] = out["trajectory"]
        references[source] = out["config"]
    info["references"] = references
    verdicts, outcome = _score(bn, refs, references, proto, species=prep["species_ids"],
                               bn_error=bn_error, ref_errors=ref_errors, not_applicable={},
                               registry=(source,))
    rec: dict[str, Any] = {"outcome": outcome, "measurements": info,
                           "cross_format": {"source_format": prep["source_format"],
                                            "reference": source}}
    if verdicts:
        rec["verdicts"] = verdicts
        rec["cross_format"]["passed"] = bool(verdicts[source].get("passed")) \
            if source in verdicts else None
    if bn_error:
        rec["bngsim_error"] = bn_error
    for name, err in ref_errors.items():
        rec[f"{name}_error"] = err
    stored = stored_trajectories(prep, bn, refs, {})
    if stored:
        rec["_trajectories"] = stored
    return rec


def pair_engines() -> dict[str, type]:
    """The engines a sweep pairs with BNGsim on a ``.net`` and no suite compares it
    with (SciPy). Apart from ``REFERENCE_ENGINES``, whose names are every ODE suite
    job's id (``engines_id``): a new one there reruns every suite's jobs."""
    from .scipy_ode import ENGINES

    return ENGINES


def _build_reference(name: str, prep: dict[str, Any], *, sparse: bool,
                     out_prefix: Path, timeout: float):
    """Construct one reference engine from the prepared artifacts."""
    if prep.get("format") == "antimony":
        cls = ANTIMONY_REFERENCE_ENGINES[name]
        return cls(prep["ant"], prep["species_ids"], prep["proto"], out_prefix)
    if prep.get("format") == "sbml":
        cls = SBML_REFERENCE_ENGINES[name]
        if cls.INPUT == "derived":
            return cls(prep["derived"], prep["proto"], out_prefix, timeout=timeout)
        return cls(prep["sbml"], prep["species_ids"], prep["proto"])
    cls = REFERENCE_ENGINES.get(name) or pair_engines()[name]
    if cls.INPUT == "net":
        return cls(prep["net"], prep["proto"], out_prefix, sparse=sparse, timeout=timeout)
    return cls(prep["sbml"], prep["species_names"], prep["name_to_id"], prep["proto"])


# --------------------------------------------------------------------------- #
# Per-engine isolation (correctness job)
# --------------------------------------------------------------------------- #
# What each engine is doing while it builds, for a timeout's error message.
BUILD_STAGE = {
    "bngsim": "load + codegen",
    "run_network": "solve (subprocess)",
    "roadrunner": "SBML load (LLVM JIT)",
    "copasi": "SBML load",
    "amici": "SBML import + C++ compile",
    "bng3": "read .net + solve (in-process)",
    "catalyst": "Julia start + model load",
    "catalyst_fbdf": "Julia start + model load",
    "scipy": "read .net + write its equations in NumPy",
    "scipy_bngsim_rhs": "BNGsim load + first Jacobian",
}


def _progress(msg: str) -> None:
    progress(CAPABILITY, msg)


def _build_bngsim(prep: dict[str, Any]):
    """The system under test, from the ``.net`` or, for an SBML model, the SBML
    (for an Antimony model, the ``.ant``)."""
    if prep.get("format") == "antimony":
        return BngsimAntimony(prep["ant"], prep["species_ids"], prep["proto"])
    if prep.get("format") == "sbml":
        return BngsimSBML(prep["sbml"], prep["species_ids"], prep["proto"])
    return BngsimODE(prep["net"], prep["proto"])


def _checked_trajectory(engine, result, prep: dict[str, Any]) -> np.ndarray:
    """An engine's trajectory; for an SBML model, only once its output is at the
    protocol's times (a ``.net`` engine's grid is the one it was asked for)."""
    if prep.get("format") in ("sbml", "antimony"):
        check_times(engine.times(result), prep["proto"])
    return engine.trajectory(result)


def _cold_bngsim(prep: dict[str, Any]):
    def fn(stage):
        t0 = time.perf_counter()
        stage(BUILD_STAGE["bngsim"])
        engine = _build_bngsim(prep)
        stage("first solve")
        result = engine.run()
        return (_checked_trajectory(engine, result, prep),
                {**engine.config(result), "cold_seconds": time.perf_counter() - t0})
    return fn


def _cold_reference(name: str, prep: dict[str, Any], out_prefix: Path, timeout: float):
    def fn(stage):
        t0 = time.perf_counter()
        stage(BUILD_STAGE.get(name, "build"))
        ref = _build_reference(name, prep, sparse=False, out_prefix=out_prefix, timeout=timeout)
        stage("first solve")
        values = ref.run()
        return (_checked_trajectory(ref, values, prep),
                {**ref.config(), "cold_seconds": amici_cache.cold_seconds(t0, ref)})
    return fn


def _derive_isolated(prep: dict[str, Any], workdir: Path, budget: float, timeout: float):
    """``derive_network`` in a forked child under ``budget``: what it returns, or
    run_network not applicable, with the reason, when the derivation itself
    failed or ran out of time (it is preparation, never run_network's failure)."""
    def fn(stage):
        derived = derive_network(prep["sbml"], prep["species_ids"], prep["proto"],
                                 workdir / "derived", timeout=timeout, stage=stage)
        return np.zeros(0), derived

    _progress(f"run_network: deriving a network from the SBML (budget {budget:g} s)")
    out = run_isolated(fn, budget, workdir / "isolated" / "derive")
    if "error" in out:
        derived = {"applicable": False, "info": {},
                   "reason": f"the network derivation failed: {out['error']}"[:400]}
    else:
        derived = out["config"]
    derived.setdefault("info", {})["seconds"] = out["seconds"]
    _progress("run_network: " + ("derived network ready" if derived.get("applicable")
                                 else f"not applicable ({derived.get('reason')})"))
    return derived


# --------------------------------------------------------------------------- #
# Verdict and reproducibility
# --------------------------------------------------------------------------- #
def _prepare(problem: Problem, ctx: dict[str, Any]) -> dict[str, Any]:
    if problem.input_format == "antimony":
        return _prepare_antimony(problem, ctx)
    if problem.source.get("format") == "sbml":
        return _prepare_sbml(problem, ctx)
    proto = protocol(problem)
    return {**prepare_network(problem, ctx, proto["netgen"]), "proto": proto}


def _prepare_sbml(problem: Problem, ctx: dict[str, Any]) -> dict[str, Any]:
    """An SBML model needs no network: the pinned file, copied to the job's own
    scratch (AMICI compiles beside it), and its state species."""
    proto = protocol(problem)
    pinned = fetch.model_file(problem.source, ctx["cache_dir"])
    workdir = Path(ctx["workdir"])
    (workdir / "sbml").mkdir(parents=True, exist_ok=True)
    sbml = workdir / "sbml" / pinned.name
    shutil.copyfile(pinned, sbml)
    species_ids, census = sbml_species(sbml)
    size = {"species": census["species"], "reactions": census["reactions"]}
    info: dict[str, Any] = {"network": size, "sbml": census}
    if problem.size.get("reactions") not in (None, size["reactions"]):
        info["size_mismatch"] = {"spec": problem.size, "sbml": size}
    return {"format": "sbml", "sbml": sbml, "species_ids": species_ids, "proto": proto,
            "info": info}


def _vendored_verdict(bn: np.ndarray, ref: np.ndarray, atol: float) -> dict[str, Any]:
    """bngsim's own deterministic verdict (``parity_core.differ``), unmodified,
    on the rows and columns the two trajectories share."""
    from .._vendor.parity_core import differ

    n_t = min(bn.shape[0], ref.shape[0])
    n_sp = min(bn.shape[1], ref.shape[1])
    if n_t == 0 or n_sp == 0:
        return {"passed": False, "reason": "nothing to compare"}
    v = differ.deterministic_verdict(bn[:n_t, :n_sp], ref[:n_t, :n_sp], atol=atol)
    keep = (
        "passed", "max_rel", "max_abs", "n_cells", "n_fail", "n_soft_fail",
        "n_hard_fail", "budget_forgiven", "no_signal", "max_err_over_movement",
    )
    out = {k: v[k] for k in keep if k in v}
    out["max_err_over_peak"] = max_err_over_peak(bn[:n_t, :n_sp], ref[:n_t, :n_sp])
    out["shapes"] = {"bngsim": list(bn.shape), "reference": list(ref.shape)}
    return out


def _verdict(bn: np.ndarray, ref: np.ndarray, atol: float, *,
             species: list[str] | None = None, times: np.ndarray | None = None
             ) -> dict[str, Any]:
    """BNGsim against one reference: the vendored verdict AND the per-species
    check, both recorded, ``passed`` only when both pass.

    The vendored verdict's own result keeps its flat keys (``max_rel``,
    ``n_hard_fail``, ...) with its pass as ``vendored_passed``; the per-species
    check is ``species_check``."""
    out = _vendored_verdict(bn, ref, atol)
    if "reason" in out:
        return out
    n_t = min(bn.shape[0], ref.shape[0])
    n_sp = min(bn.shape[1], ref.shape[1])
    check = species_check(bn[:n_t, :n_sp], ref[:n_t, :n_sp], atol,
                          species=None if species is None else list(species)[:n_sp],
                          times=None if times is None else np.asarray(times)[:n_t])
    out["vendored_passed"] = bool(out["passed"])
    out["species_check"] = check
    out["passed"] = bool(out["vendored_passed"] and check["passed"])
    return out


# --------------------------------------------------------------------------- #
# The per-species check, beside the vendored verdict (constants at the top)
# --------------------------------------------------------------------------- #
def _finite_abs_diff(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """|a - b| cell by cell, where two equal values (two NaNs, or the same
    infinity) differ by 0 and a finite value against a non-finite one, or two
    different non-finite values, by infinity."""
    with np.errstate(invalid="ignore", over="ignore"):
        d = np.abs(a - b)
    fa, fb = np.isfinite(a), np.isfinite(b)
    same = (np.isnan(a) & np.isnan(b)) | (~fa & ~fb & (a == b))
    d = np.where(fa & fb, d, np.inf)
    return np.where(same, 0.0, d)


def species_check(a: np.ndarray, b: np.ndarray, atol: float, *,
                  species: list[str] | None = None, times: np.ndarray | None = None,
                  tol: float | None = None, atol_factor: float | None = None
                  ) -> dict[str, Any]:
    """Each species' worst disagreement, judged against that species' own scale.

    ``a`` (BNGsim) and ``b`` (the reference) are aligned ``(n_time, n_species)``
    arrays. A species fails when ``max_t |a - b|`` is past ``allowed = max(tol *
    peak, floor)``, where ``peak`` is its largest magnitude over time on either
    side (so an engine that moves a species the other holds at zero is judged
    against what it moved it to) and ``floor = atol_factor * atol``. A
    non-finite value against a finite one always fails.

    A species whose ``peak`` is within ``SPECIES_FLOOR_SIGNAL`` floors is **not judged**
    when another species clears that: its whole range sits at the magnitude the floor
    declares untrustworthy, so one engine holding zero where the other holds noise would
    otherwise read as a full-amplitude error. When no species clears it, every species is
    judged, so that a model the protocol does not resolve cannot pass for want of anything
    to judge. A non-finite value is judged regardless: it has no magnitude to be at the
    floor with. A comparison in which neither engine returned a number anywhere does not
    pass at all (``reason``).

    Reports the worst judged species by ``err / allowed`` (its name, error, peak, the
    floor, and the time of its worst cell), how many species fail and which, how many sit
    at the floor (their peak is so small that the floor, not their peak, sets what they may
    be off by) and how many were judged at all."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    if a.shape != b.shape:
        raise ValueError(f"shape mismatch: {a.shape} vs {b.shape}")
    tol = SPECIES_TOL if tol is None else float(tol)
    factor = SPECIES_ATOL_FACTOR if atol_factor is None else float(atol_factor)
    floor = factor * float(atol)
    out: dict[str, Any] = {"tol": tol, "atol": float(atol), "atol_factor": factor,
                           "floor": floor, "n_species": int(a.shape[1])}
    if a.size == 0:
        return {**out, "passed": False, "reason": "nothing to compare"}
    diff = _finite_abs_diff(a, b)
    err = diff.max(axis=0)
    mag = np.maximum(np.where(np.isfinite(a), np.abs(a), 0.0),
                     np.where(np.isfinite(b), np.abs(b), 0.0))
    peak = mag.max(axis=0)
    allowed = np.maximum(tol * peak, floor)
    with np.errstate(divide="ignore", invalid="ignore"):
        score = np.where(err > 0, err / np.where(allowed > 0, allowed, np.inf), 0.0)
    score = np.where(np.isnan(score), np.inf, score)
    # A species with no signal above the floor is not judged (``SPECIES_FLOOR_SIGNAL``):
    # there is nothing there to compare, and the worst cell is taken among the species that
    # are judged, so it names one the check actually decided. A non-finite value is judged
    # whatever its peak -- ``peak`` is built from the finite values alone, so a species the
    # reference reports as nan contributes nothing to its own peak and would otherwise look
    # negligible; it has no magnitude to be at the floor with, and the rule above is that it
    # always fails.
    signal = peak > SPECIES_FLOOR_SIGNAL * floor
    # When no species clears the floor, every species is judged, as before the floor had a
    # signal threshold. A model whose every species sits at the floor is one whose protocol
    # does not resolve it, not one where the engines agree, so "nothing cleared the floor"
    # must never be the reason a disagreement passes. (Judging only its largest species
    # would let a full-amplitude error on a smaller one through.) Otherwise the floor is
    # absolute: beyond whether any species clears it, which are skipped does not depend on
    # how large the others are, which a relative floor does not give (one of 1e-3 of the
    # model's largest species silently stops skipping anything once that species is under
    # about 3000 floors).
    judged = (signal if signal.any() else np.ones_like(signal)) | ~np.isfinite(err)
    # Two engines that both returned no number at all have not agreed: nan against nan is a
    # zero difference and contributes no peak, so without this the comparison would pass on
    # an empty judgment (as ``sens.Comparison.passed`` guards with ``judged.any()``).
    comparable = bool(np.isfinite(a).any() or np.isfinite(b).any())
    fails = (score > 1.0) & judged
    j = int(np.argmax(np.where(judged, score, -np.inf)) if judged.any() else np.argmax(score))
    names = list(species) if species is not None else [f"#{k}" for k in range(a.shape[1])]

    def name(k: int) -> str:
        return str(names[k]) if k < len(names) else f"#{k}"

    worst: dict[str, Any] = {
        "species": name(j), "index": j, "err": float(err[j]), "peak": float(peak[j]),
        "err_over_peak": float(err[j] / peak[j]) if peak[j] > 0 else None,
        "allowed": float(allowed[j]), "score": float(score[j]),
    }
    if times is not None and len(times) == a.shape[0]:
        worst["t"] = float(np.asarray(times)[int(np.argmax(diff[:, j]))])
    failing = [name(int(k)) for k in np.argsort(-score) if fails[k]]
    result = {**out, "passed": comparable and not bool(fails.any()),
              "n_fail": int(fails.sum()), "failing": failing[:10],
              "n_at_floor": int(np.sum(tol * peak < floor)),
              "floor_signal": float(SPECIES_FLOOR_SIGNAL),
              "n_judged": int(judged.sum()), "worst": worst}
    if not comparable:
        result["reason"] = "neither engine returned a number for any species"
    return result


def sparse_check(net: Path, proto: dict[str, Any], workdir: Path, dense: np.ndarray,
                 timeout: float, *, keep: dict[str, np.ndarray] | None = None
                 ) -> dict[str, Any] | None:
    """Whether run_network with the authors' ``sparse`` option agrees with the
    dense reference; None when the protocol does not ask for sparse. ``keep``,
    when given, receives the sparse trajectory as ``run_network_sparse``."""
    if not proto.get("sparse"):
        return None
    try:
        engine = RunNetworkODE(net, proto, workdir / "rn_sparse", sparse=True, timeout=timeout)
        t0 = time.perf_counter()
        values = engine.run()
        seconds = time.perf_counter() - t0
    except Exception as exc:  # noqa: BLE001
        return {"agrees_with_dense": False, "error": f"{type(exc).__name__}: {exc}"[:400]}
    if keep is not None:
        keep["run_network_sparse"] = np.asarray(values, dtype=np.float64)
    # The vendored verdict alone decides whether the timing job may time the
    # authors' sparse setting; the correctness job records the per-species check
    # of the same two runs beside it (``_score``).
    v = _vendored_verdict(values, dense, float(proto["atol"]))
    return {"agrees_with_dense": bool(v.get("passed")), "max_rel": v.get("max_rel"),
            "n_hard_fail": v.get("n_hard_fail"), "seconds": seconds}


# --------------------------------------------------------------------------- #
# Jobs
# --------------------------------------------------------------------------- #
def run_correctness(job: Job, problem: Problem, ctx: dict[str, Any]) -> dict[str, Any]:
    try:
        prep = _prepare(problem, ctx)
    except Exception as exc:  # noqa: BLE001
        return {"outcome": "BAD_TEST", "error": f"{type(exc).__name__}: {exc}"}
    proto, info = prep["proto"], prep["info"]
    atol = float(proto["atol"])
    workdir = Path(ctx["workdir"])
    budget = float(ctx.get("engine_budget_seconds") or engine_budget_seconds(problem))
    info["engine_budget_seconds"] = budget
    # A subprocess an engine starts (run_network) never outlives the engine's budget.
    timeout = min(float(ctx["subprocess_timeout"]), budget)

    def isolated(name: str, fn) -> dict[str, Any]:
        _progress(f"{name}: start (budget {budget:g} s; {_threads()} threads in the worker)")
        out = run_isolated(fn, budget, workdir / "isolated" / name)
        _progress(f"{name}: {out.get('error') or 'done'} after {out['seconds']:.1f} s")
        return out

    not_applicable = _not_applicable(prep, workdir, budget, timeout)

    bn = None
    bn_error = None
    out = isolated("bngsim", _cold_bngsim(prep))
    if "error" in out:
        bn_error = out["error"]
    else:
        info["bngsim"] = out["config"]
        bn = out["trajectory"]

    references: dict[str, Any] = {}
    ref_trajectories: dict[str, np.ndarray] = {}
    ref_errors: dict[str, str] = {}
    registry = _registry(prep)
    for name in registry:
        if name in not_applicable:
            continue
        out = isolated(name, _cold_reference(name, prep, workdir / name, timeout))
        if "error" in out:
            ref_errors[name] = out["error"]
        else:
            ref_trajectories[name] = out["trajectory"]
            references[name] = out["config"]
    info["references"] = references

    # run_network's authors' sparse setting, judged against its own dense run.
    sparse_traj: dict[str, np.ndarray] = {}
    if "run_network" in ref_trajectories and prep.get("format") != "sbml":
        check = sparse_check(prep["net"], proto, workdir, ref_trajectories["run_network"], timeout,
                             keep=sparse_traj)
        if check is not None:
            info["sparse_reference"] = check

    species = _compared_species(prep)
    verdicts, outcome = _score(bn, ref_trajectories, references, proto, species=species,
                               bn_error=bn_error, ref_errors=ref_errors,
                               not_applicable=not_applicable, registry=registry)
    if "run_network_sparse" in sparse_traj and "sparse_reference" in info:
        info["sparse_reference"]["species_check"] = _sparse_species_check(
            sparse_traj["run_network_sparse"], ref_trajectories["run_network"], proto, species)
    rec: dict[str, Any] = {"outcome": outcome, "measurements": info}
    if verdicts:
        rec["verdicts"] = verdicts
    if bn_error:
        rec["bngsim_error"] = bn_error
    for name, err in ref_errors.items():
        rec[f"{name}_error"] = err
    if not_applicable:
        rec["not_applicable"] = not_applicable
    stored = stored_trajectories(prep, bn, ref_trajectories, sparse_traj)
    if stored:
        rec["_trajectories"] = stored
    return rec


def stored_trajectories(prep: dict[str, Any], bn: np.ndarray | None,
                        refs: dict[str, np.ndarray],
                        sparse: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    """What a correctness job stores beside its record (the worker writes it as
    ``<job id>.npz``): every engine's compared trajectory as it was scored, each
    under its engine's name and in the same columns, with the output times
    (``time``) and the compared species (``species``: BNGsim's species names on
    the ``.net`` path, SBML ids on the SBML path). run_network's sparse run, when
    the model asks for one, is ``run_network_sparse``. Enough to re-score every
    verdict (``bench rescore``) without re-simulating; empty when no engine ran."""
    engines = {**({"bngsim": bn} if bn is not None else {}), **refs, **sparse}
    if not engines:
        return {}
    species = _compared_species(prep)
    out: dict[str, np.ndarray] = {
        "time": output_times(prep["proto"]),
        "species": np.asarray([str(s) for s in species or []], dtype=str),
    }
    for name, traj in engines.items():
        out[name] = np.asarray(traj, dtype=np.float64)
    return out


def _not_applicable(prep: dict[str, Any], workdir: Path, budget: float,
                    timeout: float) -> dict[str, str]:
    """References that do not apply to this model, each with its reason; for an
    SBML model, the references that read the network derived from it (run_network
    and BNG3: ``_derived_readers``) when no faithful network can be derived. Records
    the derivation in the measurements either way, and on success leaves the derived
    network in ``prep`` for them to read. run_network cannot cap its step, so on a
    model whose SED-ML caps it (``max_step``) it is not run, and no network is
    derived for it; BNG3, which reads the network derived for run_network, then has
    none to read."""
    if prep.get("format") != "sbml":
        return {}
    if prep["proto"].get("max_step") is not None:
        reason = RUN_NETWORK_NO_MAX_STEP.format(h=float(prep["proto"]["max_step"]))
        prep["info"]["derived_network"] = {"skipped": reason}
        _progress(f"run_network: not applicable ({reason})")
        out = {"run_network": reason}
        for name in _derived_readers():
            out.setdefault(name, "no network is derived from the SBML, since run_network, "
                                 f"which it is derived for, does not apply ({reason})")
        return out
    derived = _derive_isolated(prep, workdir, budget, timeout)
    prep["info"]["derived_network"] = derived.get("info", {})
    if derived.get("applicable"):
        prep["derived"] = derived
        return {}
    return {name: str(derived.get("reason")) for name in _derived_readers()}


def _reference_verdict(bn: np.ndarray, ref: np.ndarray, atol: float, config: dict[str, Any],
                       proto: dict[str, Any], species: list[str] | None = None) -> dict[str, Any]:
    """BNGsim against one reference. Rows at the instants a derived network's
    protocol changes the state (``boundary_times``: an SBML event, translated to
    an action between run_network phases) are left out, and named: what is
    reported at that instant is the conversion's convention, not run_network's."""
    grid = output_times(proto)
    boundary = config.get("boundary_times") or []
    if not boundary:
        return _verdict(bn, ref, atol, species=species, times=grid)
    scale = _time_scale(proto)
    keep = np.array([not any(_close(g, b, scale) for b in boundary) for g in grid])
    n = min(bn.shape[0], ref.shape[0], keep.size)
    v = _verdict(bn[:n][keep[:n]], ref[:n][keep[:n]], atol, species=species,
                 times=grid[:n][keep[:n]])
    v["rows_not_compared"] = list(boundary)
    return v


def _score(bn: np.ndarray | None, refs: dict[str, np.ndarray], configs: dict[str, Any],
           proto: dict[str, Any], *, species: list[str] | None, bn_error: str | None,
           ref_errors: dict[str, str], not_applicable: dict[str, str],
           registry=None) -> tuple[dict[str, Any], str]:
    """The verdict of BNGsim against each reference that ran, and the job's
    outcome. The one place both are computed, from a run (``run_correctness``)
    or from its stored trajectories (``rescore``), so the two cannot drift."""
    atol = float(proto["atol"])
    verdicts: dict[str, Any] = {}
    if bn is not None:
        for name, traj in refs.items():
            verdicts[name] = _reference_verdict(bn, traj, atol, configs.get(name) or {}, proto,
                                                species)
        refute(verdicts, refs, configs, proto, species)
    registry = REFERENCE_ENGINES if registry is None else registry
    # A refuted reference failed, as a crash does: the rest decide.
    refuted = {name: "refuted" for name, v in verdicts.items() if v.get("refuted_by")}
    outcome = _outcome(bn_error, {**ref_errors, **refuted}, len(registry) - len(not_applicable),
                       all_passed({n: v for n, v in verdicts.items() if n not in refuted}))
    if bngsim_refused(bn_error):
        outcome = "UNSUPPORTED"  # it declined the model and said why, whatever else failed
    elif bn_error and budget_expired(bn_error) and outcome == "EXCEPTION":
        outcome = "TIMEOUT"  # BNGsim, not a reference, ran out of time
    return verdicts, outcome


def refute(verdicts: dict[str, Any], refs: dict[str, np.ndarray], configs: dict[str, Any],
           proto: dict[str, Any], species: list[str] | None) -> None:
    """Mark each disagreement that other references refute, in place.

    A reference that disagrees with BNGsim is refuted when at least ``REFUTE_MIN``
    other references agree with BNGsim and disagree with it, and no reference agrees
    with it: each of them judged against it by the same gate (the vendored verdict AND
    the per-species check), on its own trajectory. Its verdict then records
    ``refuted_by`` (those references) and ``vs_refuters`` (how far it is from each).
    Two set-ups of one simulator (Catalyst's) read the model with the same code, so
    they count as one: neither supports nor refutes the other, and both together are
    one of the ``REFUTE_MIN``.
    Every ODE reference reads the model with code of its own, independent of BNGsim's;
    the cross-format check's reference is BNGsim itself, so it never takes part."""
    atol = float(proto["atol"])
    names = [n for n in verdicts if n in refs and n not in CROSS_FORMAT_ENGINES.values()]
    agree = [n for n in names if verdicts[n].get("passed")]
    family = attribution.family
    for name in names:
        v = verdicts[name]
        others = [n for n in names if family(n) != family(name)]
        if v.get("passed") or len({family(n) for n in agree if n in others}) < REFUTE_MIN:
            continue
        against: dict[str, Any] = {}
        for other in others:
            boundary = sorted({t for c in (configs.get(other), configs.get(name))
                               for t in (c or {}).get("boundary_times") or []})
            pair = _reference_verdict(refs[other], refs[name], atol,
                                      {"boundary_times": boundary} if boundary else {},
                                      proto, species)
            against[other] = {"passed": bool(pair.get("passed")),
                              "max_err_over_peak": pair.get("max_err_over_peak"),
                              "worst": (pair.get("species_check") or {}).get("worst")}
        refuters = sorted(n for n in agree if n in others and not against[n]["passed"])
        if len({family(n) for n in refuters}) >= REFUTE_MIN and not any(a["passed"] for a in against.values()):
            v["refuted_by"] = refuters
            v["vs_refuters"] = {n: against[n] for n in refuters}


def _check_summary(check: dict[str, Any]) -> dict[str, Any]:
    """A per-species check as an informational field beside a decision it does
    not take part in (the faithfulness and sparse checks)."""
    return {k: check.get(k) for k in ("passed", "n_fail", "floor", "tol", "n_judged",
                                      "n_species", "worst")}


def _sparse_species_check(sparse: np.ndarray, dense: np.ndarray, proto: dict[str, Any],
                          species: list[str] | None) -> dict[str, Any]:
    n_t = min(sparse.shape[0], dense.shape[0])
    n_sp = min(sparse.shape[1], dense.shape[1])
    return _check_summary(species_check(
        sparse[:n_t, :n_sp], dense[:n_t, :n_sp], float(proto["atol"]),
        species=None if species is None else list(species)[:n_sp],
        times=output_times(proto)[:n_t]))


def rescore(job: Job, record: dict[str, Any], arrays: dict[str, np.ndarray]) -> dict[str, Any]:
    """A correctness record re-scored from its stored trajectories with the
    current verdict: the record's new ``verdicts`` and ``outcome`` (and, where it
    stored a sparse run, its sparse check's per-species result). Engine failures,
    configurations and not-applicable references are the record's own."""
    proto = job.definition["protocol"]
    species = [str(s) for s in arrays["species"]] if "species" in arrays else None
    registry = job_references(job)
    refs = {name: arrays[name] for name in registry if name in arrays}
    ref_errors = {name: str(record[f"{name}_error"]) for name in registry
                  if record.get(f"{name}_error")}
    m = record.get("measurements") or {}
    verdicts, outcome = _score(arrays.get("bngsim"), refs, m.get("references") or {}, proto,
                               species=species, bn_error=record.get("bngsim_error"),
                               ref_errors=ref_errors,
                               not_applicable=record.get("not_applicable") or {},
                               registry=registry)
    update: dict[str, Any] = {"outcome": outcome}
    if verdicts:
        update["verdicts"] = verdicts
    sparse = m.get("sparse_reference")
    if sparse is not None and "run_network_sparse" in arrays and "run_network" in arrays:
        sparse = dict(sparse)
        sparse["species_check"] = _sparse_species_check(
            arrays["run_network_sparse"], arrays["run_network"], proto, species)
        update["measurements"] = {**m, "sparse_reference": sparse}
    return update


def _correctness_timeouts(job: Job, ctx: dict[str, Any]) -> dict[str, str]:
    """References recorded as timed out by this timing job's correctness job."""
    return correctness_timeouts(job, ctx, job_references(job))


def run_timing(job: Job, problem: Problem, ctx: dict[str, Any]) -> dict[str, Any]:
    try:
        prep = _prepare(problem, ctx)
    except Exception as exc:  # noqa: BLE001
        # A model that cannot be read or whose network cannot be built is a bad
        # test input, not an engine failure. Report it as a labelled failed row and
        # not the worker's generic EXCEPTION (and not a missing row in gather).
        return {"outcome": "BAD_TEST", "error": f"{type(exc).__name__}: {exc}"}
    proto, info = prep["proto"], prep["info"]
    workdir = Path(ctx["workdir"])
    timeout = ctx["subprocess_timeout"]
    # Derived before any engine loads, so the derivation's fork is from a process
    # that has started no engine threads.
    not_applicable = (_not_applicable(prep, workdir, engine_budget_seconds(problem),
                                      float(timeout))
                      if prep.get("format") == "sbml" else {})

    # BNGsim cold: load and first integration, with the empty compile cache the
    # worker gave this job. Its trajectory anchors the warm runs' reproducibility
    # (a reset bug shows on the first warm run, which warm-vs-warm would miss). The
    # first integration's own seconds are kept apart too (``first_solve``).
    first_seconds: dict[str, float] = {}
    t0 = time.perf_counter()
    bngsim_engine = _build_bngsim(prep)
    t1 = time.perf_counter()
    first = bngsim_engine.run()
    first_seconds["bngsim"] = time.perf_counter() - t1
    info["bngsim_cold_seconds"] = time.perf_counter() - t0
    info["bngsim"] = bngsim_engine.config(first)
    bngsim_cold = _checked_trajectory(bngsim_engine, first, prep)

    # Build each reference and give it one trial run, isolating any that fail. A
    # reference can crash inside run() rather than __init__ (COPASI drops a constant
    # source species and then raises on the missing column; AMICI can fail at
    # integration), and the interleave's warm-up round is not fault-isolated -- so a
    # trial run here is what keeps one crasher from taking down the whole timing job.
    # The trial runs first in a forked child (``isolated_trial``), forked where the
    # in-process build would start, so a reference that kills its process outright
    # or overruns its budget is caught there; only a reference that survived it is
    # built in-process. (COPASI's SBML load segfaults about half the time on Koo
    # 2013's Antimony on a Gold 6152 node, in a process already holding
    # libRoadRunner, and once took the worker and every engine's timing with it.
    # A crash that only sometimes happens can still pass the trial and strike the
    # in-process build; that is why a reference the correctness job recorded as
    # failed, as it had COPASI there, is not built at all.)
    # A failed reference is recorded (as <name>_error) and dropped from the timed
    # set, exactly as the correctness job records REFERENCE_FAILED; BNGsim and the
    # surviving references are still timed. The trial results are discarded (the real
    # timing is the interleave below), at the cost of two extra cold runs per engine.
    # BNGsim is never dropped -- it ran cold above, and a BNGsim failure there is an
    # EXCEPTION the worker records, not an engine we quietly skip.
    #
    # run_network is timed as the authors ran it only if that run is right: time
    # sparse only where it agrees with the dense run. Its dense run and sparse check
    # are themselves the trial, so no extra warm() is needed for it; it runs as a
    # subprocess, so it needs no fork of its own.
    references: dict[str, Any] = {}
    engines: dict[str, Any] = {"bngsim": bngsim_engine}
    ref_errors: dict[str, str] = {}
    # A reference that ran out of its budget in the correctness job would only do
    # so again here, in-process and unbounded: record it and time the rest. One that
    # failed there otherwise gave no answer worth timing: record why, and time the rest.
    timed_out = _correctness_timeouts(job, ctx)
    failed = correctness_failures(job, ctx, job_references(job))
    budget = float(ctx.get("engine_budget_seconds") or engine_budget_seconds(problem))

    def trial(name: str):
        def fn():
            engine = _build_reference(name, prep, sparse=False,
                                      out_prefix=workdir / "trial" / name, timeout=timeout)
            _checked_trajectory(engine, engine.warm(), prep)
        return fn

    for name in _registry(prep):
        if name in not_applicable:
            continue
        if name in timed_out:
            ref_errors[name] = f"TIMEOUT in the correctness job, so not timed ({timed_out[name]})"
            _progress(f"{name}: skipped, {ref_errors[name]}")
            continue
        if name in failed:
            ref_errors[name] = f"failed in the correctness job, so not timed ({failed[name][:300]})"
            _progress(f"{name}: skipped, {ref_errors[name]}")
            continue
        _progress(f"{name}: build + trial run")
        if name != "run_network":
            err, _ = isolated_trial(trial(name), budget, workdir / "isolated" / name)
            if err is not None:
                ref_errors[name] = err[:400]
                _progress(f"{name}: dropped after its trial run, {err[:300]}")
                continue
        try:
            if name == "run_network" and prep.get("format") not in ("sbml", "antimony"):
                dense_engine = RunNetworkODE(prep["net"], proto, workdir / "rn_dense",
                                             sparse=False, timeout=timeout)
                dense = RunNetworkODE.trajectory(dense_engine.run())
                check = sparse_check(prep["net"], proto, workdir, dense, timeout)
                use_sparse = bool(check and check["agrees_with_dense"])
                if check is not None:
                    info["sparse_reference"] = check
                engine = RunNetworkODE(prep["net"], proto, workdir / "rn", sparse=use_sparse,
                                       timeout=timeout)
            else:
                engine = _build_reference(name, prep, sparse=False, out_prefix=workdir / name,
                                          timeout=timeout)
                # Trial run: COPASI/AMICI surface failures here, not in __init__ --
                # and the trajectory too, since an SBML engine selects its columns
                # there, outside the timed region. It is the engine's first solve after
                # its build in this process, so its seconds are its first solve.
                t1 = time.perf_counter()
                values = engine.warm()
                trial_seconds = time.perf_counter() - t1
                _checked_trajectory(engine, values, prep)
                first_seconds[name] = trial_seconds
            engines[name] = engine
            references[name] = engine.config()
        except Exception as exc:  # noqa: BLE001
            ref_errors[name] = f"{type(exc).__name__}: {exc}"[:400]
    info["references"] = references

    # Interleave every engine round-robin in one drift-cancelling run. The timed
    # callable returns each engine's raw result; the trajectory is extracted
    # outside the timed region (the capture), so it does not bias the measurement.
    _progress(f"interleaved timing of {', '.join(engines)}")
    runs = {name: eng.warm for name, eng in engines.items()}
    captures = {name: eng.trajectory for name, eng in engines.items()}
    reps = round_robin_interleaved(runs, captures=captures, **job.definition["timing"])

    # Every kept repetition must reproduce the first run (issue #8). BNGsim's warm
    # re-runs are measured against its cold first run; each reference's are measured
    # against its own first kept repetition (a legitimately-sparse run_network run
    # differs from dense but is still reproducible).
    outputs = {name: reps["engines"][name].pop("outputs") for name in runs}
    repro: dict[str, Any] = {"bngsim": _reproducibility(bngsim_cold, outputs["bngsim"], REPRO_TOL)}
    for name in engines:  # the surviving references; a dropped one is not in `engines`
        if name == "bngsim":
            continue
        outs = outputs[name]
        repro[name] = _reproducibility(outs[0], outs[1:], REPRO_TOL) if outs else \
            {"passed": True, "n_reps": 0, "max_err_over_peak": 0.0, "worst_rep": None,
             "per_rep": [], "tol": REPRO_TOL}
    reproducible = all(r["passed"] for r in repro.values())

    seconds_by_engine = {name: reps["engines"][name]["seconds"] for name in runs}
    times = absolute_time_stats(seconds_by_engine)
    roles = {name: _engine_role(name) for name in engines}
    rec: dict[str, Any] = {
        # A dropped reference does not fail the row: it is recorded, not scored
        # (parity_core.taxonomy). The outcome rests only on whether BNGsim and the
        # surviving references each reproduced their first run.
        "outcome": "PASS" if reproducible else "NOT_REPRODUCIBLE",
        "measurements": {
            **info,
            "engine_roles": roles,
            # Each engine's first solve: BNGsim's cold run and an in-process
            # reference's trial run, right after its build; run_network's (a fresh
            # process per solve) its warm-up round.
            "first_solve": first_solves(first_seconds, reps, roles),
            "repetitions": reps,
            "reproducibility": repro,
            "times": times,
        },
    }
    for name, err in ref_errors.items():
        rec[f"{name}_error"] = err
    if not_applicable:
        rec["not_applicable"] = not_applicable
    return rec


def run(job: Job, problem: Problem, ctx: dict[str, Any]) -> dict[str, Any]:
    if job.kind == CORRECTNESS and is_cross_format(job):
        return run_cross_format(job, problem, ctx)
    if job.kind == CORRECTNESS:
        return run_correctness(job, problem, ctx)
    if job.kind == TIMING:
        return run_timing(job, problem, ctx)
    raise ValueError(f"unknown job kind {job.kind!r}")
