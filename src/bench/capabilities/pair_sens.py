"""A sweep's AMICI pair: BNGsim against AMICI on trajectories AND forward sensitivities.

The AMICI sensitivity sweeps (``amici-sens-sbml``, ``amici-sens-net``,
``amici-sens-antimony``; ``bench.sweeps``; their plain-ODE counterparts are
``amici-ode-*``) compare, per model, BNGsim's CVODES forward sensitivities (its
default, staggered corrector) with AMICI's, and the state trajectories both solve
alongside them, reusing the ``sens`` capability's engines and verdict:

- a ``.net`` (amici-sens-net): BNGsim reads the ``.net`` the model's own
  ``generate_network`` builds, AMICI the SBML exported from it (``sens.AmiciSens``),
  as in the sens-net suite; outputs are the species and the ``.net``'s observables;
- an SBML model (amici-sens-sbml): BNGsim reads the pinned SBML (``Model.from_sbml``,
  the harness of the sens-sbml suite, ``sens_sbml.BngsimPetab``, on one condition: the
  model as it is), AMICI imports the same file; outputs are the state species in SBML
  units (an amount for a species with ``hasOnlySubstanceUnits``, else a concentration;
  such a species in a compartment whose size varies in time cannot be put in amounts
  from BNGsim's concentration by a constant, so AMICI's side is refused, UNSUPPORTED:
  ``amount_refusal``);
- an Antimony model (amici-sens-antimony, the ``ssys`` corpus): the pinned text, its
  rate-rule variables declared species (``pair_ode.prepare_antimony``); BNGsim reads
  it with ``Model.from_antimony``, AMICI (and libRoadRunner and COPASI, for the
  arbiters) libantimony's SBML of the same text, as the ode-antimony suite's AMICI
  does; from there on it is the SBML path, its sensitivity set the SBML rule on that
  SBML.

**The sensitivity set** is every parameter of the model there is to differentiate
-- the full forward sensitivities, with no subset: on a ``.net``, every parameter
written as a number that reaches a reaction rate or an initial amount
(``independent``, as the sens-net suite differentiates); in SBML, every constant
global parameter no rule, initial assignment or event sets, with a non-zero value,
that a kinetic law, a rate rule or a species' initial assignment reads, directly or
through assignment rules and function definitions, and every reaction-local
parameter with a non-zero value; but not one the size of a compartment holding a
compared amount-only species reads (``size_parameters``: the harness converts BNGsim's
concentration to an amount by the size, not by its sensitivity). Every
parameter left out is recorded with why (``SENS_MAX_PARAMETERS`` and
``SENS_CELL_BUDGET`` can cap the set to an evenly spaced subset; the sweeps set
neither). A model with no parameter to differentiate is compared on its trajectories
alone (``pair_ode``, BNGsim against AMICI), its record saying why its sensitivities
were not. The time
course is the model's from t = 0 (an SBML output start later than the integration
start is not used: every output time from the start is compared; a ``t_start`` other
than 0 shifts the time course to start at 0, which the job records, and refuses a
model that reads the clock).

**Correctness.** Each side builds and solves cold in its own fork under the sweep's
per-engine budget. Two verdicts make the parity finding, which passes only when both
do: the ODE gate on the state trajectories (``ode._verdict``) and the sensitivity
column verdict on the semi-scaled ``p dy/dp`` (``bench.sensitivity``, the sens
suites' ``VERDICT``). A DIFF is arbitrated (``bench.arbitration``): the trajectories
by two third ODE engines, each its own check, as in the ODE sweeps (run_network on
the ``.net`` or libRoadRunner on the SBML, and COPASI on the SBML, or on the SBML
exported from the ``.net``), so a split between them -- BNGsim and COPASI firing an
event libRoadRunner and AMICI do not -- is "checks disagree", not one engine's
convention blaming the other side; the sensitivities by central finite differences
from an engine sharing no code with BNGsim (run_network on the ``.net``;
libRoadRunner on the SBML), each finite-difference column judged only where its own
two-step error estimate resolves it; and both by both sides re-run at tight
tolerances. A sensitivity disagreement the finite differences refute -- on every
column AMICI fails, they agree with BNGsim and disagree with AMICI, two independent
engines against one, the rule of the sens suites (``sensitivity.refuted``) -- is
AMICI's own, and so is a trajectory disagreement the two third engines refute by the
ODE sweeps' rule (``ode.refute``: both agree with BNGsim and disagree with AMICI, and
neither agrees with AMICI): that part's verdict records ``refuted_by``. The outcome
is REFERENCE_FAILED only where each part passed or was refuted (``refuted_outcome``);
where one failed unrefuted, it stays DIFF with its attribution.

**Timing** runs only where the correctness job found the two in agreement (PASS).
Interleaved round-robin: BNGsim's and AMICI's forward-sensitivity solves
(the sweep's pair of timings), and beside them each one's plain solve of the same
time course (BNGsim's own plain build; AMICI's compiled model with sensitivities
off). Each plain solve is checked against its engine's sensitivity solve
(``plain_check``: finite, the same state trajectory by the ODE gate, every timed
repetition reproducing the first), and its ratio is counted only where both pass.
Each engine's pre-simulation cost -- BNGsim's load and sensitivity code
generation, AMICI's code generation and C++ compile and load -- is measured once,
cold, and each one's first solve after it apart (``first_solve``). AMICI's compile
comes from the store of compiled models where the environment has one: its config
then says so (``codegen_seconds_source``), and the pre-sim keeps it apart.
"""

from __future__ import annotations

import re
import shutil
import time
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np

from .. import arbitration as attr
from .. import env, fetch, netfile
from .. import sensitivity as sv
from ..jobs import CORRECTNESS, TIMING, Job
from ..petab_problem import Condition, read_sbml, state_species
from ..specs import Problem
from ..timing import absolute_time_stats, round_robin_interleaved
from . import ode, sens, sens_sbml
from ._common import amici_budget_key, amici_failure, \
    bngsim_refused as _bngsim_refused, correctness_timeouts, engine_role, \
    first_solves, pair_outcome, prepare_network, progress, reproducibility, run_isolated, \
    set_amici_max_steps, threads

# 2: AMICI's sensitivity disagreement refuted by the finite differences
#    (REFERENCE_FAILED); the timing records each engine's first solve and runs only
#    after a PASS. The SBML path's one condition is a petab_problem.Condition, as
#    sens_sbml's engines now read one (its steady_state).
# 3: a species a rate rule integrates is compared (petab_problem.state_species): the
#    compared set changes, so a stored record measured another set of columns.
HARNESS_VERSION = "3"
# A sweep times a model only where its two engines agreed (pair_ode.TIMED_AFTER).
TIMED_AFTER = ("PASS",)
TIMING_PROTOCOL = dict(sens.TIMING_PROTOCOL)
VERDICT = sens.VERDICT
FD_DEFAULTS = dict(sens.FD_DEFAULTS)
TIGHT = {"rtol_factor": 1e-3, "rtol_min": 1e-12, "atol_factor": 1e-3}
# Per input format, so a change to one path's rule restales only its results.
# sbml 2: reaction-local parameters are rate parameters too. bngl 2: every
# independent parameter (rate and initial amount), not only the rate constants.
# sbml 3: and every parameter a species' initial assignment reads.
PARAMETER_RULE_VERSION = {"bngl": 2, "sbml": 3, "antimony": 3}
# The .net's parameter convention (sens.select_parameters).
NET_PARAMETERS = "independent"
# A parameter a compared amount's compartment size reads is left out of the SBML
# sensitivity set (``size_parameters``): a correctness-only key, as no model of the
# biomodels or ssys corpus has one, so no timing measured another set.
SIZE_PARAMETERS = "left out: a parameter a compared amount's compartment size reads/1"
# The SED-ML algorithm parameters an SBML protocol may carry (ode.SEDML_KISAO).
SEDML_KEYS = tuple(ode.SEDML_KISAO)
# The harness's own limit, not BNGsim's (so BAD_TEST, never UNSUPPORTED): this path
# starts every time course at 0, which shifts a model's clock.
HARNESS_T0 = ("not run here: the time course does not start at 0 and {what}, and the AMICI "
              "sweeps' sensitivity path starts every time course at 0 (the harness's limit)")
# How BNGsim names a reaction-local SBML parameter; AMICI and libsbml's local
# parameter converter name it <reaction>_<parameter>.
LOCAL_PREFIX = "_lp_"
REPRO_TOL = sens.REPRO_TOL
# When a DIFF is AMICI's own failure (``refuted_outcome``): a correctness-only key.
# 1: its sensitivities refuted by the finite differences, its trajectories agreeing.
# 2: its trajectories refuted too, by two third engines (the ODE sweeps' rule), the
#    outcome REFERENCE_FAILED where each part passed or was refuted.
REFUTATION = 2


def _tag(msg: str) -> None:
    progress("pair_sens", msg)


def protocol(problem: Problem) -> dict[str, Any]:
    p = dict(problem.protocol[problem.capabilities[0]])
    p.setdefault("t_start", 0)
    for k, v in FD_DEFAULTS.items():
        p.setdefault(k, v)
    p["fd_atol"] = min(float(p["fd_atol"]), float(p["atol"]) / 100.0)
    return p


def jobs(problem: Problem, sweep) -> list[Job]:
    fmt = problem.source.get("format")
    if fmt not in ("bngl", "sbml", "antimony"):
        return []
    from ..sweeps import SWEEP_HARNESS_VERSION, timing_protocol
    from .pair_ode import antimony_input

    proto = protocol(problem)
    base = {
        "harness": f"pair_sens/{HARNESS_VERSION}/sens/{sens.HARNESS_VERSION}",
        "sweep": {"name": sweep.name, "harness": SWEEP_HARNESS_VERSION},
        "source_sha256": problem.source["sha256"],
        "input": antimony_input() if fmt == "antimony" else fmt,
        "protocol": proto,
        "pair": sweep.pair,
        "setting": {"sensitivity_method": "staggered", "codegen": "auto",
                    "parameter_rule": PARAMETER_RULE_VERSION[fmt]},
        "reference_versions": {"amici": env.amici_version()},
    }
    # AMICI's whole-run step budget, where a SED-ML sets max_steps (_sens_proto): it
    # keys the correctness job only. A row is timed only after a PASS, whose AMICI
    # solve finished within any budget it was given, so its timing is unchanged.
    amici = amici_budget_key(proto)
    est_c, est_t = planning_seconds(problem)
    correctness = Job(
        sweep.name, problem.id, sweep.engines, "auto", CORRECTNESS,
        definition={**base, **amici, **net_reader_key(fmt), **ode.bngsim_names_key(fmt),
                    **ode.amount_sizes_key(fmt),
                    **({"size_parameters": SIZE_PARAMETERS} if fmt != "bngl" else {}),
                    "verdict": {"sens": VERDICT, "ode": ode.VERDICT_VERSION},
                    "arbitration": {"version": attr.ATTRIBUTION_VERSION,
                                    "arbiters": list(sweep.arbiters), "tight": TIGHT,
                                    "refutation": REFUTATION,
                                    "arbiter_versions": {
                                        "roadrunner": env.roadrunner_identity().get("version"),
                                        "copasi": env.copasi_identity().get("version")}}},
        # Up to seven engine runs in a row, each in its own budget: both sides, two
        # third engines, the finite differences, and both sides at tight tolerances.
        est_seconds=est_c, timeout_seconds=max(1800.0, 4.0 * est_c, 8 * _budget({})),
    )
    timing = Job(
        sweep.name, problem.id, sweep.engines, "auto", TIMING,
        definition={**base, "timing": timing_protocol(sweep, TIMING_PROTOCOL),
                    "timing_check": sens.REPRO_CHECK_VERSION},
        est_seconds=est_t, timeout_seconds=max(1800.0, 4.0 * est_t), requires=correctness.id,
        requires_outcomes=TIMED_AFTER,
    )
    return [correctness, timing]


def net_reader_key(fmt: str) -> dict[str, Any]:
    """A .net correctness job's key of how the reader takes a fixed species: the
    species check (``sens._prepare``) compares the reader's names with BNGsim's, so
    the five bngl-ode models with a fixed species in a compartment (``@cell::$X``)
    were BAD_TEST before the reader took one (``netfile.FIXED_SPECIES`` 2). Timing
    runs only after a PASS, and the SBML and Antimony paths never read a .net."""
    return {"fixed_species": netfile.FIXED_SPECIES} if fmt == "bngl" else {}


def planning_seconds(problem: Problem) -> tuple[float, float]:
    """AMICI's code generation and compile dominate (about 25 s at 100 reactions,
    growing faster than the network)."""
    reactions = problem.size.get("reactions") or 10 * problem.size.get("species", 30)
    correctness = 40.0 + 0.003 * reactions ** 1.5
    return correctness, 60.0 + 1.3 * correctness


def _budget(ctx: dict[str, Any]) -> float:
    from ..sweeps import ENGINE_BUDGET_SECONDS

    return float(ctx.get("engine_budget_seconds") or ENGINE_BUDGET_SECONDS)


# --------------------------------------------------------------------------- #
# The sensitivity set
# --------------------------------------------------------------------------- #
def cap(params: list[str], n_species: int, rule: dict[str, Any]) -> tuple[list[str], list[str]]:
    """At most ``rule['max']`` parameters and ``rule['cell_budget']`` species x
    parameters: an evenly spaced subset in the given order (each limit None: none).
    (kept, left out)"""
    limits = [len(params)]
    if rule.get("max") is not None:
        limits.append(int(rule["max"]))
    if rule.get("cell_budget") is not None:
        limits.append(int(rule["cell_budget"]) // max(1, n_species))
    n_max = max(1, min(limits))
    if len(params) <= n_max:
        return list(params), []
    idx = sorted({int(round(i * (len(params) - 1) / (n_max - 1))) for i in range(n_max)}) \
        if n_max > 1 else [0]
    kept = [params[i] for i in idx]
    return kept, [p for p in params if p not in set(kept)]


def sbml_rate_parameters(sbml: Path) -> tuple[list[str], dict[str, str]]:
    """The SBML's rate parameters (see the module docstring): the global ones in
    document order, then every reaction-local one, named as BNGsim names it
    (``_lp_<reaction>_<parameter>``); and every parameter left out, with why."""
    import libsbml

    doc = libsbml.readSBMLFromFile(str(sbml))
    m = doc.getModel()
    names_of: dict[str, set[str]] = {}

    def names(ast) -> set[str]:
        out: set[str] = set()
        if ast is None:
            return out
        stack = [ast]
        while stack:
            node = stack.pop()
            if node.isName() or node.getType() == libsbml.AST_FUNCTION:
                if node.getName():
                    out.add(node.getName())
            stack.extend(node.getChild(i) for i in range(node.getNumChildren()))
        return out

    for f in m.getListOfFunctionDefinitions():
        names_of[f.getId()] = names(f.getMath())
    set_by = set()
    for r in m.getListOfRules():
        set_by.add(r.getVariable())
        if r.isAssignment():
            names_of[r.getVariable()] = names(r.getMath())
    for ia in m.getListOfInitialAssignments():
        set_by.add(ia.getSymbol())
    for e in m.getListOfEvents():
        for ea in e.getListOfEventAssignments():
            set_by.add(ea.getVariable())
    reached: set[str] = set()
    todo: list[str] = []
    for r in m.getListOfReactions():
        if r.isSetKineticLaw():
            todo.extend(names(r.getKineticLaw().getMath()))
    for r in m.getListOfRules():
        if r.isRate():
            todo.extend(names(r.getMath()))
    # A species' initial assignment: the parameters it reads set the initial state, so
    # they are differentiated too (both engines seed the sensitivities from it).
    species_ids = {sp.getId() for sp in m.getListOfSpecies()}
    for ia in m.getListOfInitialAssignments():
        if ia.getSymbol() in species_ids:
            todo.extend(names(ia.getMath()))
    while todo:
        n = todo.pop()
        if n in reached:
            continue
        reached.add(n)
        todo.extend(names_of.get(n, ()))
    keep, left = [], {}
    local: list[tuple[str, float]] = []
    for r in m.getListOfReactions():
        if not r.isSetKineticLaw():
            continue
        kl = r.getKineticLaw()
        # Level 3 has local parameters; before it, a kinetic law's own parameters (libsbml
        # lists level 3's local ones under both).
        lps = kl.getListOfLocalParameters() if m.getLevel() >= 3 else kl.getListOfParameters()
        for lp in lps:
            v = lp.getValue() if lp.isSetValue() else float("nan")
            name = f"{LOCAL_PREFIX}{r.getId()}_{lp.getId()}"
            if not np.isfinite(v) or v == 0.0:
                left[name] = "zero or no value: no relative step"
            else:
                local.append((name, float(v)))
    for p in m.getListOfParameters():
        pid = p.getId()
        v = p.getValue() if p.isSetValue() else float("nan")
        if not p.getConstant():
            left[pid] = "not constant"
        elif pid in set_by:
            left[pid] = "set by a rule, an initial assignment or an event"
        elif pid not in reached:
            left[pid] = "reaches no kinetic law, rate rule or species initial assignment"
        elif not np.isfinite(v) or v == 0.0:
            left[pid] = "zero or no value: no relative step"
        else:
            keep.append(pid)
    return keep + [n for n, _ in local], left


def size_parameters(sbml: Path, species: list[str]) -> dict[str, str]:
    """Every id the size of a compartment holding one of ``species`` reads, directly or
    through assignment rules, initial assignments and function definitions, with the
    compartment it sizes.

    A compared amount-only species is BNGsim's concentration times the size, and so is
    its sensitivity, V dc/dp: where the size reads a differentiated parameter, AMICI
    and the finite differences differentiate the amount, V dc/dp + c dV/dp, and
    BNGsim would be blamed for the term the harness leaves out. ``prepare`` leaves
    such a parameter out of the set, with why. ``sbml_rate_parameters`` keeps one
    that a kinetic law reaches through the size's rule."""
    import libsbml

    m = libsbml.readSBMLFromFile(str(sbml)).getModel()
    reads: dict[str, set[str]] = {}
    for f in (m.getFunctionDefinition(i) for i in range(m.getNumFunctionDefinitions())):
        reads.setdefault(f.getId(), set()).update(ode._ast_names(f.getMath()))
    for r in (m.getRule(i) for i in range(m.getNumRules())):
        if r.isAssignment():
            reads.setdefault(r.getVariable(), set()).update(ode._ast_names(r.getMath()))
    for ia in (m.getInitialAssignment(i) for i in range(m.getNumInitialAssignments())):
        reads.setdefault(ia.getSymbol(), set()).update(ode._ast_names(ia.getMath()))
    out: dict[str, str] = {}
    for cid in sorted({m.getSpecies(s).getCompartment() for s in species
                       if m.getSpecies(s) is not None}):
        todo, seen = list(reads.get(cid, ())), set()
        while todo:
            n = todo.pop()
            if n not in seen:
                seen.add(n)
                out.setdefault(n, cid)
                todo.extend(reads.get(n, ()))
    return out


def engine_id(name: str) -> str:
    """A parameter's id for AMICI and libRoadRunner: a reaction-local one as libsbml's
    local-parameter converter promotes it (what AMICI's importer does)."""
    return name[len(LOCAL_PREFIX):] if name.startswith(LOCAL_PREFIX) else name


def sbml_local_values(sbml: Path) -> dict[str, float]:
    import libsbml

    m = libsbml.readSBMLFromFile(str(sbml)).getModel()
    out = {}
    for r in m.getListOfReactions():
        if r.isSetKineticLaw():
            kl = r.getKineticLaw()
            lps = (kl.getListOfLocalParameters() if m.getLevel() >= 3
                   else kl.getListOfParameters())
            for lp in lps:
                if lp.isSetValue():
                    out[f"{LOCAL_PREFIX}{r.getId()}_{lp.getId()}"] = float(lp.getValue())
    return out


def promote_local_parameters(sbml: Path, dest: Path) -> Path:
    """A copy of the SBML with its reaction-local parameters made global, as AMICI's
    importer makes them (libsbml's local-parameter converter), for libRoadRunner's
    finite differences, which cannot set a local parameter."""
    import libsbml

    doc = libsbml.readSBMLFromFile(str(sbml))
    if doc.convert(libsbml.SBMLLocalParameterConverter().getDefaultProperties()) != \
            libsbml.LIBSBML_OPERATION_SUCCESS:
        raise RuntimeError("libsbml could not promote the local parameters")
    dest.parent.mkdir(parents=True, exist_ok=True)
    libsbml.writeSBMLToFile(doc, str(dest))
    return dest


# --------------------------------------------------------------------------- #
# Preparation
# --------------------------------------------------------------------------- #
def _sens_proto(proto: dict[str, Any], info: dict[str, Any]) -> dict[str, Any]:
    """The sens capability's single-phase protocol from t = 0, with the SED-ML's
    max_steps where it sets one: AMICI takes it as a whole-run budget, the count times
    the output intervals (``_common.set_amici_max_steps``). BNGsim's sensitivity
    path keeps its own default, a batch of steps per output interval that it retries
    while the run advances."""
    t0 = float(proto.get("t_start", 0))
    out = {k: proto[k] for k in ("rtol", "atol", "fd_step", "fd_rtol", "fd_atol")}
    out.update(t_end=float(proto["t_end"]) - t0, n_steps=int(proto["n_steps"]))
    if proto.get("max_steps") is not None:
        out["max_steps"] = int(proto["max_steps"])
    if t0:
        info["time_shift"] = t0
    if "output_start" in proto and float(proto["output_start"]) > t0:
        info["output_start_not_used"] = float(proto["output_start"])
    return out


def prepare(problem: Problem, ctx: dict[str, Any]) -> dict[str, Any]:
    proto = protocol(problem)
    rule = proto["parameters"]
    if problem.source.get("format") == "bngl":
        shim = Problem(id=problem.id, layer=problem.layer, title=problem.title,
                       source=problem.source, publications=(), verification={},
                       capabilities=("sens",),
                       protocol={"sens": {"netgen": proto["netgen"], "parameters": NET_PARAMETERS,
                                          "rtol": proto["rtol"], "atol": proto["atol"],
                                          "t_end": float(proto["t_end"]) - float(proto["t_start"]),
                                          "n_steps": int(proto["n_steps"]),
                                          **{k: proto[k] for k in FD_DEFAULTS}}},
                       size=problem.size)
        try:
            prep = sens._prepare(shim, ctx)
        except ValueError as exc:
            if str(exc).startswith("no parameter to differentiate"):
                raise NoParameters(str(exc)) from exc
            raise
        info = prep["info"]
        if float(proto["t_start"]):
            info["time_shift"] = float(proto["t_start"])
            text = Path(prep["net"]).read_text(encoding="utf-8")
            if re.search(r"\btime\s*\(\s*\)", text):
                raise ValueError(HARNESS_T0.format(what="the network reads the clock "
                                                         "(time())"))
        kept, left = cap(prep["params"], len(prep["species_names"]), rule)
        if left:
            idx = [prep["params"].index(p) for p in kept]
            prep.update(params=kept, values=prep["values"][idx], scales=prep["scales"][idx])
            pinfo = info["parameters"]
            pinfo.update(names=kept, n=len(kept), capped_out=left)
        info["parameters"]["rule"] = rule
        prep["format"] = "bngl"
        prep["species"] = list(prep["species_names"])
        prep["grid"] = sens.times(prep["proto"])
        prep["output_names"] = sens._output_names(prep)
        return prep

    workdir = Path(ctx["workdir"])
    files: dict[str, Path] = {}
    extra: dict[str, Any] = {}
    if problem.source.get("format") == "antimony":
        from .pair_ode import prepare_antimony

        ap = prepare_antimony(problem, ctx, proto)
        sbml = files["sbml"] = ap["sbml"]
        files["ant"] = ap["ant"]
        extra["antimony"] = ap["info"]["antimony"]
    else:
        pinned = fetch.model_file(problem.source, ctx["cache_dir"])
        (workdir / "sbml").mkdir(parents=True, exist_ok=True)
        sbml = files["sbml"] = workdir / "sbml" / pinned.name
        shutil.copyfile(pinned, sbml)
    model_info = read_sbml(sbml)
    # The SBML path compares the species the model integrates -- a rate rule's target
    # among them (petab_problem.state_species), as on the ODE path
    # (ode.sbml_species) -- and not those an assignment or algebraic rule determines.
    # An Antimony model's variables are all set by rate rules, so there every variable
    # is compared.
    states = ap["species_ids"] if files.get("ant") else state_species(model_info)
    if not states:
        raise ValueError("the SBML has no state species to compare")
    info: dict[str, Any] = {"network": {"species": len(model_info["species"]),
                                        "state_species": len(states),
                                        "events": model_info["events"]}, **extra}
    # The SED-ML's algorithm parameters (docs/sweeps.md §2): the sensitivity path's
    # engines take none of them but max_steps, which AMICI takes (_sens_proto; its
    # config's sedml_settings) and BNGsim does not, so a record says which it ran
    # without.
    sedml = {k: proto[k] for k in SEDML_KEYS if proto.get(k) is not None}
    if "max_steps" in sedml:
        info["sedml_max_steps"] = {"value": sedml.pop("max_steps"), "applied_by": ["amici"]}
    if sedml:
        info["sedml_not_applied"] = sedml
    sproto = _sens_proto(proto, info)
    if info.get("time_shift"):
        import libsbml

        doc = libsbml.readSBMLFromFile(str(sbml))
        text = libsbml.writeSBMLToString(doc)
        if "http://www.sbml.org/sbml/symbols/time" in text:
            raise ValueError(HARNESS_T0.format(what="the model reads the clock"))
    params, excluded = sbml_rate_parameters(sbml)
    amounts = [s for s in states if model_info["species"][s]["hosu"]]
    for pid, cid in size_parameters(sbml, amounts).items():
        if pid in params:
            params.remove(pid)
            excluded[pid] = (f"sets the size of {cid}, which holds a compared amount: the "
                             "harness converts BNGsim's concentration by the size, not by "
                             "its sensitivity")
    if not params:
        raise NoParameters(f"no rate parameter to differentiate (left out: "
                           f"{dict(list(excluded.items())[:5])})")
    kept, left = cap(params, len(states), rule)
    local_values = sbml_local_values(sbml)
    values = np.array([local_values[p] if p.startswith(LOCAL_PREFIX) else
                       model_info["parameters"][p] for p in kept], dtype=float)
    promoted = None
    if any(p.startswith(LOCAL_PREFIX) for p in kept):
        promoted = promote_local_parameters(sbml, workdir / "sbml_promoted" / sbml.name)
    # An amount-only species' compartment size at t0 (``ode.amount_sizes``: an
    # assignment rule's or initial assignment's value where one sets it), the factor
    # from BNGsim's concentration to its amount; a size that varies in time is refused.
    sizes = ode.amount_sizes(sbml, states)
    factor = np.array([sizes[s] if isinstance(sizes.get(s), float) else 1.0 for s in states])
    grid = np.linspace(0.0, sproto["t_end"], sproto["n_steps"] + 1)
    # One condition: the model as it is (no parameter or species set), on the grid.
    cond = Condition(sim="model", preeq=None, times=grid, parameters={},
                     preeq_parameters=None, species={}, preeq_species={})
    petab = SimpleNamespace(model=model_info, conditions=[cond])
    info["parameters"] = {"rule": rule, "selection": "SBML rate parameters", "n": len(kept),
                          "names": kept, "excluded": excluded, "capped_out": left}
    info["species_in_amount"] = [s for s in states if model_info["species"][s]["hosu"]]
    info["parameters"]["local"] = sum(p.startswith(LOCAL_PREFIX) for p in kept)
    refusal = amount_refusal(sizes, info)
    return {"format": "sbml", "sbml": sbml, "files": files, "petab": petab,
            "engine_params": [engine_id(p) for p in kept], "sbml_promoted": promoted,
            "proto": {**sproto, "preeq_max_time": 1e6}, "params": kept, "values": values,
            "scales": np.abs(values), "states": states, "species": states,
            "amount_factor": factor, "amici_refusal": refusal, "grid": grid,
            "times": [grid], "offsets": np.array([0]), "steady": [False],
            "observables": [], "cells": [], "output_names": list(states), "info": info}


def amount_refusal(sizes: dict[str, float | str], info: dict[str, Any]) -> str | None:
    """Why AMICI's side of the model cannot be compared here (None: it can): a compared
    species with only substance units in a compartment whose size varies in time
    (``sizes``, ``ode.amount_sizes``, gives such a one its compartment's id). AMICI's
    state for it is its amount, BNGsim reports its concentration, and the harness
    turns BNGsim's into an amount by the compartment's size at t0, a constant: on
    biomd0000000856, whose cell volume grows, every amount AMICI and libRoadRunner gave
    was BNGsim's times V(t)/V(0), and BNGsim was blamed (#312). The ODE pair's AMICI
    refuses such a species in a compartment that is no AMICI state (``ode.AmiciSBML``:
    UNSUPPORTED, so the outcome is REFERENCE_FAILED); this path compares amounts, so it
    refuses every such compartment. Recorded in ``info``
    (``amount_in_changing_compartment``)."""
    changing = {s: c for s, c in sizes.items() if isinstance(c, str)}
    if not changing:
        return None
    info["amount_in_changing_compartment"] = changing
    sid, cid = next(iter(changing.items()))
    return (f"UNSUPPORTED: the harness cannot compare {sid}'s amount from AMICI with BNGsim's "
            f"concentration: its compartment {cid} changes size, and the sensitivity path "
            "converts by the compartment's size at t0")


def _with(prep: dict[str, Any], **proto) -> dict[str, Any]:
    return {**prep, "proto": {**prep["proto"], **proto}}


def tight(prep: dict[str, Any]) -> dict[str, Any]:
    p = prep["proto"]
    return _with(prep, rtol=max(float(p["rtol"]) * TIGHT["rtol_factor"], TIGHT["rtol_min"]),
                 atol=float(p["atol"]) * TIGHT["atol_factor"])


# --------------------------------------------------------------------------- #
# Engines (cold, in a fork)
# --------------------------------------------------------------------------- #
class _AmiciSbml(sens.AmiciSens):
    """AMICI on the pinned SBML: ``sens.AmiciSens`` with the state species as their own
    names (no export, no name map) and no observables."""

    def __init__(self, prep: dict[str, Any]):
        if prep.get("amici_refusal"):  # before the compile: nothing to build it for
            raise RuntimeError(prep["amici_refusal"])
        ids = list(prep["states"])
        self.antimony = bool(prep["files"].get("ant"))
        super().__init__(prep["sbml"], ids, {s: s for s in ids}, prep["proto"],
                         prep["engine_params"])

    def config(self) -> dict[str, Any]:
        out = super().config()
        if self.antimony:  # the SBML libantimony wrote from the model's text
            out["input"] = "antimony -> SBML (libantimony)"
        return out


def _amici(prep: dict[str, Any], workdir: Path):
    if prep["format"] == "sbml":
        return _AmiciSbml(prep)
    return sens._build_reference("amici", prep, workdir, 0.0)


def _bngsim(prep: dict[str, Any], method: str | None = "staggered"):
    if prep["format"] == "sbml":
        return sens_sbml.BngsimPetab(prep, sensitivity_method=method)
    if method is None:
        return sens.BngsimPlain(prep["net"], prep["proto"], schedule=prep["schedule"])
    return sens.BngsimSens(prep["net"], prep["proto"], prep["params"],
                           schedule=prep["schedule"], sensitivity_method=method)


def _tensors(prep: dict[str, Any], engine, raw) -> tuple[np.ndarray, np.ndarray]:
    """(S, X) of one run, either format."""
    if prep["format"] == "sbml" and isinstance(engine, sens_sbml.BngsimPetab):
        X, S = engine.tensors(raw)
        return S[0], X[0]
    return engine.tensors(raw)


def cold_bngsim(prep: dict[str, Any]):
    def fn(stage):
        t0 = time.perf_counter()
        stage("load + codegen (sensitivity RHS)")
        eng = _bngsim(prep)
        stage("first solve")
        t1 = time.perf_counter()
        raw = eng.run()
        solve = time.perf_counter() - t1
        S, X = _tensors(prep, eng, raw)
        return sens.pack(S, X), {**eng.config(), "solve_seconds": solve,
                                 "cold_seconds": time.perf_counter() - t0}
    return fn


def cold_amici(prep: dict[str, Any], workdir: Path):
    def fn(stage):
        t0 = time.perf_counter()
        stage("SBML import + sensitivity code generation + C++ compile")
        eng = _amici(prep, workdir)
        stage("first solve")
        t1 = time.perf_counter()
        raw = eng.run()
        solve = time.perf_counter() - t1
        S, X = eng.tensors(raw)
        return sens.pack(S, X), {**eng.config(), "covered": [bool(c) for c in eng.covered],
                                 "solve_seconds": solve, "cold_seconds": time.perf_counter() - t0}
    return fn


def cold_fd(prep: dict[str, Any], workdir: Path, timeout: float):
    if prep["format"] == "bngl":
        return sens._cold_reference(sens.FD, prep, workdir, timeout)

    def fn(stage):
        t0 = time.perf_counter()
        stage("libRoadRunner load")
        fd_prep = {**prep, "params": prep["engine_params"],
                   "fd_params": prep["engine_params"],
                   "files": {"sbml": prep.get("sbml_promoted") or prep["sbml"]}}
        eng = sens_sbml.FdRoadRunner(fd_prep)
        stage("perturbed solves")
        # Named, not left to ``run``'s default: it would solve ``prep["verdict"]``, the
        # conditions sens_sbml's PEtab problem puts in the verdict, and a sweep's prep
        # has no such key (one condition, ``prepare``'s ``petab.conditions``). The
        # arbiter died on that KeyError in every ODE sweep that called it (#268).
        X, fine, coarse = eng.run(conditions=[0])
        return sens.pack(fine[0], X[0], coarse[0]), {
            **eng.config(), "covered": [True] * len(prep["params"]),
            "cold_seconds": time.perf_counter() - t0}
    return fn


def cold_third_ode(prep: dict[str, Any], workdir: Path, timeout: float):
    """The first third ODE engine on the trajectories: run_network on the ``.net``,
    libRoadRunner on the SBML (in SBML units), on the sens protocol's grid."""
    p = prep["proto"]

    def fn(stage):
        t0 = time.perf_counter()
        if prep["format"] == "bngl":
            stage("run_network solve (subprocess)")
            eng = ode.RunNetworkODE(prep["net"], {"t_start": 0, "t_end": p["t_end"],
                                                   "n_steps": p["n_steps"], "rtol": p["rtol"],
                                                   "atol": p["atol"]},
                                    workdir / "third_run_network", sparse=False, timeout=timeout)
            x = np.asarray(eng.run(), dtype=float)
            name = "run_network"
        else:
            stage("libRoadRunner load")
            eng = sens_sbml.RoadRunnerPetab(prep, rtol=float(p["rtol"]), atol=float(p["atol"]))
            stage("solve")
            x = eng.solve(prep["petab"].conditions[0])
            name = "roadrunner"
        return x, {**eng.config(), "engine": name, "cold_seconds": time.perf_counter() - t0}
    return fn


def cold_copasi(prep: dict[str, Any], workdir: Path, timeout: float):
    """COPASI on the trajectories, through the ODE capability's adapter
    (``ode._cold_reference``): the SBML libRoadRunner reads (on the ``.net`` path,
    the SBML exported from it, aligned by the export's name map), on the sens
    protocol's grid from t = 0 at its rtol and atol, and, like ``cold_third_ode``,
    with none of the SED-ML's settings. The adapter reads concentrations and keys
    every column by its id, filling a species COPASI holds fixed and leaves out
    (``copasi_fixed``). On SBML each species is then put in SBML units, as BNGsim's
    is: an amount-only one times its compartment's size (``amount_factor``)."""
    def fn(stage):
        # All of it in the arbiter's own fork: a failure is its check's, casting no vote.
        p = prep["proto"]
        proto = {"t_start": 0.0, "t_end": float(p["t_end"]), "n_steps": int(p["n_steps"]),
                 "rtol": float(p["rtol"]), "atol": float(p["atol"])}
        if prep["format"] == "bngl":
            oprep = {"sbml": prep["sbml"], "species_names": list(prep["species_names"]),
                     "name_to_id": prep["name_to_id"], "proto": proto}
            factor = None
        else:
            oprep = {"format": "sbml", "sbml": prep["sbml"],
                     "species_ids": list(prep["species"]), "proto": proto}
            factor = np.asarray(prep["amount_factor"], dtype=float)
        x, config = ode._cold_reference("copasi", oprep, workdir / "third_copasi",
                                        timeout)(stage)
        x = np.asarray(x, dtype=float)
        if factor is not None:
            x = x * factor
            config = {**config, "output": "SBML semantics (concentration, times the "
                                          "compartment's size if hasOnlySubstanceUnits)"}
        return x, {**config, "engine": "copasi"}
    return fn


def _third_ode(name: str, prep: dict[str, Any], workdir: Path, timeout: float):
    return (cold_copasi if name == "copasi" else cold_third_ode)(prep, workdir, timeout)


# --------------------------------------------------------------------------- #
# Verdicts
# --------------------------------------------------------------------------- #
def _run(prep: dict[str, Any], packed: np.ndarray, config: dict[str, Any], *,
         fd: bool = False) -> sens_sbml.Run:
    """One engine's outputs (species, then any observables), semi-scaled."""
    n_p = len(prep["params"])
    tensors, X = sens.unpack(packed, n_p)
    covered = np.asarray(config.get("covered", [True] * n_p), bool)
    weights = prep.get("weights") if prep["format"] == "bngl" else None

    def out(S):
        if weights is not None:
            return sv.outputs(S, X, weights)
        return S, X
    S_out, y = out(tensors[0])
    sig = sv.scaled(S_out, prep["scales"])
    est = None
    if fd and len(tensors) > 1:
        est = sv.fd_estimate(sv.scaled(out(tensors[1])[0], prep["scales"]), sig)
    run = sens_sbml.Run(sig, y, covered, est)
    run.x = X
    return run


def judge(a: sens_sbml.Run, b: sens_sbml.Run, atol: float) -> sv.Comparison:
    y_peak = np.fmax(a.y_peak, b.y_peak)
    judged = np.broadcast_to(a.covered & b.covered, a.sig.shape[1:]).copy()
    for this, other in ((a, b), (b, a)):
        if this.estimate is not None:
            judged &= sv.fd_resolved(this.estimate, other.sig, this.sig, y_peak, atol=atol,
                                     verdict=VERDICT)
    return sv.compare(a.sig, b.sig, y_peak, atol=atol, verdict=VERDICT, judged=judged)


class _Judge:
    def __init__(self, prep: dict[str, Any]):
        self.prep = prep
        self.atol = float(prep["proto"]["atol"])

    def trajectory(self, a: np.ndarray, b: np.ndarray) -> dict[str, Any]:
        return ode._verdict(np.asarray(a), np.asarray(b), self.atol, species=self.prep["species"],
                            times=self.prep["grid"])

    def sensitivity(self, a, b) -> tuple[dict[str, Any], sv.Comparison]:
        c = judge(a, b, self.atol)
        return c.summary(self.prep["output_names"], self.prep["params"], self.prep["grid"],
                         n_species=len(self.prep["species"])), c

    def agree_x(self, a, b) -> bool | None:
        return None if a is None or b is None else bool(self.trajectory(a, b).get("passed"))

    def agree_s(self, a, b) -> bool | None:
        if a is None or b is None:
            return None
        c = judge(a, b, self.atol)
        return None if not c.judged.any() else bool(c.passed)


def _x_summary(v: dict[str, Any]) -> dict[str, Any]:
    # ``n_judged``/``n_species`` travel with ``worst``, as in ``pair_ode._summary``: the
    # trajectory gate can leave a species unjudged (``ode.SPECIES_FLOOR_SIGNAL``), so a row
    # needs the counts that reconcile a pass with the cell it reports.
    sc = v.get("species_check") or {}
    return {"passed": v.get("passed"), "vendored_passed": v.get("vendored_passed"),
            "worst": sc.get("worst"), "n_fail": sc.get("n_fail"),
            "n_judged": sc.get("n_judged"), "n_species": sc.get("n_species")}


class NoParameters(ValueError):
    """The model has no rate parameter to differentiate."""


# BNGsim's own refusal to differentiate a model (a rate law its differentiator
# declines, with no fallback): its result, UNSUPPORTED, as in the sens capability,
# never an EXCEPTION. bngsim 0.19.0's SensitivityRefusedForParametersError and
# SensitivityRefusedDuringRunError are subclasses of SensitivityUnsupportedError, and
# their messages name the subclass.
BNGSIM_REFUSALS = ("SensitivityUnsupportedError", "SensitivityRefused")


def bngsim_refused(error: str | None) -> bool:
    """``_common.bngsim_refused`` with this capability's own refusals."""
    return _bngsim_refused(error, BNGSIM_REFUSALS)


# The third ODE engines on the trajectories, by input format (an Antimony model's prep
# says "sbml": libRoadRunner and COPASI read libantimony's SBML). A trajectory
# disagreement runs them (``arbitrate``). A model without a sensitivity set is compared
# on its trajectories alone, by the ODE pair (pair_ode) with them as its arbiters, and
# its record says so (``sensitivity``).
TRAJECTORY_ARBITERS = {"sbml": ("roadrunner", "copasi"), "bngl": ("run_network", "copasi"),
                       "antimony": ("roadrunner", "copasi")}


def _trajectories_only(job, problem, ctx, sweep, kind: str, why: str) -> dict[str, Any]:
    from types import SimpleNamespace

    from . import pair_ode

    ode_sweep = SimpleNamespace(name=sweep.name, pair="amici",
                                arbiters=TRAJECTORY_ARBITERS[problem.source["format"]])
    run = pair_ode.run_correctness if kind == CORRECTNESS else pair_ode.run_timing
    rec = run(job, problem, ctx, ode_sweep)
    rec["sensitivity"] = {"applicable": False, "reason": why}
    return rec


def run_correctness(job: Job, problem: Problem, ctx: dict[str, Any], sweep) -> dict[str, Any]:
    try:
        prep = prepare(problem, ctx)
    except NoParameters as exc:
        return _trajectories_only(job, problem, ctx, sweep, CORRECTNESS, str(exc))
    except Exception as exc:  # noqa: BLE001
        msg = f"{type(exc).__name__}: {exc}"[:1000]
        return {"outcome": "UNSUPPORTED" if "UNSUPPORTED" in msg else "BAD_TEST", "error": msg}
    info = prep["info"]
    workdir = Path(ctx["workdir"])
    budget = _budget(ctx)
    info["engine_budget_seconds"] = budget
    timeout = min(float(ctx["subprocess_timeout"]), budget)

    def isolated(name: str, fn) -> dict[str, Any]:
        _tag(f"{name}: start (budget {budget:g} s; {threads()} threads)")
        out = run_isolated(fn, budget, workdir / "isolated" / name.replace(" ", "_"))
        _tag(f"{name}: {out.get('error') or 'done'} after {out['seconds']:.1f} s")
        return out

    rec: dict[str, Any] = {}
    b = isolated("bngsim", cold_bngsim(prep))
    a = isolated("amici", cold_amici(prep, workdir / "amici"))
    bn = am = None
    if "error" in b:
        rec["bngsim_error"] = b["error"]
    else:
        info["bngsim"] = b["config"]
        bn = _run(prep, b["trajectory"], b["config"])
    if "error" in a:
        rec["amici_error"] = a["error"]
    else:
        info["references"] = {"amici": {k: v for k, v in a["config"].items() if k != "covered"}}
        am = _run(prep, a["trajectory"], a["config"])
    j = _Judge(prep)
    verdicts: dict[str, Any] = {}
    passed = None
    if bn is not None and am is not None:
        xv = j.trajectory(bn.x, am.x)
        sv_json, c = j.sensitivity(bn, am)
        verdicts["amici"] = {"passed": bool(xv.get("passed")) and bool(c.passed),
                             "trajectory": _x_summary(xv), "sensitivity": sv_json}
        passed = verdicts["amici"]["passed"]
    result = pair_outcome(rec.get("bngsim_error"), rec.get("amici_error"), passed,
                          refused=bngsim_refused)
    rec.update({"outcome": result, "measurements": info})
    if verdicts:
        rec["verdicts"] = verdicts
    stored = {"bngsim": b.get("trajectory"), "amici": a.get("trajectory")}
    if result == "DIFF":
        v = verdicts["amici"]
        rec["attribution"], extra = arbitrate(prep, bn, am, v, sweep, isolated,
                                              workdir, timeout, j)
        stored.update(extra)
        by = refuted_outcome(v)
        if by:
            # Each part agrees or is refuted (AMICI's trajectories by two third engines,
            # as in the ODE sweeps; its sensitivities by the finite differences, as in
            # the sens suites): AMICI's own failure.
            v["refuted_by"] = by
            rec["attribution"]["refuted_by"] = by
            rec["outcome"] = "REFERENCE_FAILED"
    rec["_trajectories"] = {"time": prep["grid"],
                            "species": np.asarray(prep["species"], dtype=str),
                            "params": np.asarray(prep["params"], dtype=str),
                            **{k: np.asarray(v, float) for k, v in stored.items() if v is not None}}
    return rec


def arbitrate(prep, bn, am, verdict, sweep, isolated, workdir: Path, timeout: float, j: _Judge):
    """The checks of ``bench.arbitration`` on the part (trajectories, sensitivities)
    that disagreed."""
    checks: list[dict[str, Any]] = []
    arrays: dict[str, np.ndarray] = {}
    x_bad = not verdict["trajectory"]["passed"]
    s_bad = not verdict["sensitivity"]["passed"]
    x_refs: dict[str, np.ndarray] = {}  # the third engines' comparable trajectories
    if x_bad:
        # Two third engines, each its own check, as in the ODE sweeps: a split between
        # them (BNGsim and COPASI fire an event libRoadRunner and AMICI do not) is
        # "checks disagree", never one engine's convention blaming the other side.
        for name in TRAJECTORY_ARBITERS[prep["format"]]:
            label = f"third engine {name} (trajectories)"
            out = isolated(f"arbiter {name}", _third_ode(name, prep, workdir, timeout))
            if "error" in out:
                checks.append(attr.check(label, [], f"{name} failed: {out['error']}"[:300]))
                continue
            t = np.asarray(out["trajectory"], dtype=float)
            arrays[f"arbiter_{name}"] = t
            if t.shape != np.shape(bn.x):
                checks.append(attr.check(label, [], f"{name} gave a trajectory of shape "
                                                    f"{t.shape}, the sides' is "
                                                    f"{np.shape(bn.x)}"))
                continue
            x_refs[f"arbiter_{name}"] = t
            c = attr.third_engine(name, j.agree_x(t, bn.x), j.agree_x(t, am.x), "amici")
            c["check"] += " (trajectories)"
            c["vs_bngsim"] = _x_summary(j.trajectory(bn.x, t))
            c["vs_amici"] = _x_summary(j.trajectory(am.x, t))
            checks.append(c)
        refute_trajectories(prep, bn, am, verdict, x_refs)
    if s_bad:
        out = isolated("arbiter fd", cold_fd(prep, workdir / "fd", timeout))
        name = sens.FD if prep["format"] == "bngl" else "fd_roadrunner"
        if "error" in out:
            checks.append(attr.check(f"third engine {name} (sensitivities)", [],
                                     f"{name} failed: {out['error']}"[:300]))
        else:
            arrays[f"arbiter_{name}"] = out["trajectory"]
            fd = _run(prep, out["trajectory"], out["config"], fd=True)
            c = attr.third_engine(name, j.agree_s(fd, bn), j.agree_s(fd, am), "amici")
            c["check"] += " (sensitivities)"
            checks.append(c)
            if refutes(bn, am, fd, j.atol):
                verdict["sensitivity"]["refuted_by"] = [name]
    pt = tight(prep)
    b = isolated("tight bngsim", cold_bngsim(pt))
    a = isolated("tight amici", cold_amici(pt, workdir / "tight_amici"))
    bt = None if "error" in b else _run(prep, b["trajectory"], b["config"])
    at = None if "error" in a else _run(prep, a["trajectory"], a["config"])
    for n, o in (("tight_bngsim", b), ("tight_amici", a)):
        if "error" not in o:
            arrays[n] = o["trajectory"]
    for part, bad, agree, get in (("trajectories", x_bad, j.agree_x, lambda r: r.x),
                                  ("sensitivities", s_bad, j.agree_s, lambda r: r)):
        if not bad:
            continue
        if bt is None or at is None:
            c = attr.consensus(f"tight tolerance ({part})", None, None, None, "amici",
                               "at tight tolerances")
        else:
            rerun = agree(get(bt), get(at))
            on_b = on_a = None
            if rerun:
                on_b = bool(agree(get(bn), get(bt)) and agree(get(bn), get(at)))
                on_a = bool(agree(get(am), get(bt)) and agree(get(am), get(at)))
            c = attr.consensus(f"tight tolerance ({part})", rerun, on_b, on_a, "amici",
                               "at tight tolerances")
        c["settings"] = {k: pt["proto"][k] for k in ("rtol", "atol")}
        for n, o in (("bngsim", b), ("amici", a)):
            if "error" in o:
                c[f"{n}_error"] = o["error"][:300]
        checks.append(c)
    return attr.combine(checks), arrays


def refute_trajectories(prep: dict[str, Any], bn, am, verdict: dict[str, Any],
                        refs: dict[str, np.ndarray]) -> bool:
    """Whether the third engines refute AMICI's trajectories, by the ODE sweeps' rule
    (``pair_ode.refute_pair``, ``ode.refute``): at least two agree with BNGsim and
    disagree with AMICI, and none agrees with AMICI. Marks the trajectory verdict
    ``refuted_by`` (and ``vs_refuters``) in place; the outcome is ``run_correctness``'s."""
    from .pair_ode import refute_pair

    if len(refs) < ode.REFUTE_MIN:
        return False
    grid = np.asarray(prep["grid"], dtype=float)
    # The ODE capability's view of the job: the compared species, on the grid and at the
    # atol ``_Judge`` compares them by.
    view = {"format": prep["format"], "species_ids": list(prep["species"]),
            "species_names": list(prep["species"]),
            "proto": {"t_start": float(grid[0]), "t_end": float(grid[-1]),
                      "n_steps": grid.size - 1, "atol": float(prep["proto"]["atol"])}}
    return refute_pair({"amici": verdict["trajectory"]}, "amici", bn.x, am.x, refs, {}, {},
                       view)


def refuted_outcome(v: dict[str, Any]) -> list[str] | None:
    """The engines that make a DIFF AMICI's own failure (REFERENCE_FAILED), or None
    where it stays DIFF: each part (trajectories, sensitivities) passed or was refuted
    (the trajectories by two third engines, ``refute_trajectories``; the sensitivities
    by the finite differences, ``refutes``), and at least one was refuted. A part that
    failed unrefuted keeps the DIFF."""
    by: list[str] = []
    for part in (v["trajectory"], v["sensitivity"]):
        if part.get("refuted_by"):
            by += [n for n in part["refuted_by"] if n not in by]
        elif not part.get("passed"):
            return None
    return by or None


def refutes(bn, am, fd, atol: float) -> bool:
    """Whether the finite differences refute AMICI's sensitivity disagreement with
    BNGsim: on every column AMICI fails, they agree with BNGsim and disagree with
    AMICI (``sensitivity.refuted``, the sens suites' rule)."""
    c = judge(bn, am, atol)
    if c.passed or not c.judged.any():
        return False
    c_fd = judge(bn, fd, atol)
    between = judge(fd, am, atol)
    return bool(sv.refuted(c.failing, [(c_fd.judged & ~c_fd.failing, between.failing)]))


# --------------------------------------------------------------------------- #
# Timing
# --------------------------------------------------------------------------- #
class _AmiciPlain:
    """AMICI's compiled model solving the time course with sensitivities off."""

    def __init__(self, engine):
        self.engine = engine

    def run(self):
        ss = self.engine._ss
        solver = self.engine.model.create_solver()
        solver.set_relative_tolerance(float(self.engine.proto["rtol"]))
        solver.set_absolute_tolerance(float(self.engine.proto["atol"]))
        solver.set_sensitivity_order(ss.SensitivityOrder.none)
        budget = set_amici_max_steps(solver, self.engine.model, self.engine.proto)
        rdata = ss.run_simulation(self.engine.model, solver)
        if rdata.status != 0:
            raise RuntimeError(amici_failure(rdata, solver, budget))
        return np.asarray(rdata.x, dtype=float)[:, self.engine.idx]


def _presim(config: dict[str, Any]) -> dict[str, Any]:
    from .pair_ode import presim

    return presim(config)


def run_timing(job: Job, problem: Problem, ctx: dict[str, Any], sweep) -> dict[str, Any]:
    try:
        prep = prepare(problem, ctx)
    except NoParameters as exc:
        return _trajectories_only(job, problem, ctx, sweep, TIMING, str(exc))
    except Exception as exc:  # noqa: BLE001
        msg = f"{type(exc).__name__}: {exc}"[:1000]
        return {"outcome": "UNSUPPORTED" if "UNSUPPORTED" in msg else "BAD_TEST", "error": msg}
    info = prep["info"]
    workdir = Path(ctx["workdir"])
    rec: dict[str, Any] = {}

    def capture(eng):
        return lambda raw: sens.pack(*_tensors(prep, eng, raw))

    first_seconds: dict[str, float] = {}
    t0 = time.perf_counter()
    bngsim = _bngsim(prep)
    t1 = time.perf_counter()
    first = bngsim.run()
    first_seconds["bngsim"] = time.perf_counter() - t1
    info["bngsim_cold_seconds"] = time.perf_counter() - t0
    info["bngsim"] = bngsim.config()
    anchor = capture(bngsim)(first)
    plain = _bngsim(prep, None)
    t1 = time.perf_counter()
    plain_first = plain.run()
    first_seconds["bngsim_ode"] = time.perf_counter() - t1
    info["bngsim_ode"] = plain.config()
    runs = {"bngsim": bngsim.run, "bngsim_ode": plain.run}
    caps = {"bngsim": capture(bngsim), "bngsim_ode": lambda raw: _plain_x(prep, plain, raw)}
    # Each plain solve's first answer, and the state trajectory of the same engine's
    # sensitivity solve it must agree with (the one the correctness job compared).
    plain_refs = {"bngsim_ode": (_plain_x(prep, plain, plain_first),
                                 sens.unpack(anchor, len(prep["params"]))[1], "bngsim")}
    # AMICI out of its budget in the correctness job (a compile of hours) would only be
    # so again here, in-process and unbounded: record it and time BNGsim alone.
    timed_out = correctness_timeouts(job, ctx, ["amici"])
    try:
        if "amici" in timed_out:
            raise TimeoutError(f"TIMEOUT in the correctness job, so not timed "
                               f"({timed_out['amici']})")
        t1 = time.perf_counter()
        am = _amici(prep, workdir / "amici")
        built = time.perf_counter() - t1
        t1 = time.perf_counter()
        trial = am.run()  # the trial run, AMICI's first solve after its build
        first_seconds["amici"] = time.perf_counter() - t1
        _, trial_x = am.tensors(trial)
        amp = _AmiciPlain(am)
        t1 = time.perf_counter()
        amp_first = amp.run()
        first_seconds["amici_ode"] = time.perf_counter() - t1
        runs.update({"amici": am.run, "amici_ode": amp.run})
        caps.update({"amici": lambda raw: sens.pack(*am.tensors(raw)),
                     "amici_ode": lambda raw: np.asarray(raw, dtype=float)})
        plain_refs["amici_ode"] = (np.asarray(amp_first, dtype=float), trial_x, "amici")
        info["references"] = {"amici": {**am.config(), "build_seconds": built}}
    except TimeoutError as exc:
        rec["amici_error"] = str(exc)[:400]
    except Exception as exc:  # noqa: BLE001
        rec["amici_error"] = f"{type(exc).__name__}: {exc}"[:400]
    _tag(f"interleaved timing of {', '.join(runs)}")
    reps = round_robin_interleaved(runs, captures=caps, **job.definition["timing"])
    outputs = {n: reps["engines"][n].pop("outputs") for n in runs}
    repro = {"bngsim": reproducibility(_flat(anchor), [_flat(o) for o in outputs["bngsim"]],
                                       REPRO_TOL)}
    if "amici" in runs:
        outs = [_flat(o) for o in outputs["amici"]]
        repro["amici"] = reproducibility(outs[0], outs[1:], REPRO_TOL)
    # The plain solves are timed for the other_ode/bngsim_ode ratio: each must be the
    # same answer as its engine's sensitivity solve, and reproduce its first run, or
    # that ratio is not counted (sweep_report). The headline ratio, of the sensitivity
    # solves, is judged by ``repro`` alone, as before.
    j = _Judge(prep)
    plain_check = {n: _plain_check(j, *plain_refs[n], outputs[n]) for n in plain_refs
                   if n in outputs}
    times = absolute_time_stats({n: reps["engines"][n]["seconds"] for n in runs})
    presim = {"bngsim": _presim(info["bngsim"]), "bngsim_ode": _presim(info["bngsim_ode"])}
    if "amici" in runs:
        presim["amici"] = _presim(info["references"]["amici"])
        presim["amici_ode"] = {**presim["amici"], "note": "the same compiled model"}
    roles = {n: engine_role(n) for n in runs}
    rec.update({
        "outcome": "PASS" if all(r["passed"] for r in repro.values()) else "NOT_REPRODUCIBLE",
        "measurements": {**info, "engine_roles": roles,
                         "first_solve": first_solves(first_seconds, reps, roles),
                         "repetitions": reps, "reproducibility": repro,
                         "plain_check": plain_check, "times": times, "presim": presim},
    })
    return rec


def _plain_x(prep: dict[str, Any], eng, raw) -> np.ndarray:
    """BNGsim's plain solve's state trajectory, in the columns and units of its
    sensitivity solve's (``_tensors``' X): BngsimPetab's on SBML, BngsimPlain's
    species on a ``.net``."""
    if prep["format"] == "sbml" or isinstance(eng, sens_sbml.BngsimPetab):
        return np.asarray(_tensors(prep, eng, raw)[1], dtype=float)
    return np.asarray(eng.trajectory(raw), dtype=float)


def _plain_check(j: _Judge, first: np.ndarray, sens_x: np.ndarray, of: str,
                 outputs: list) -> dict[str, Any]:
    """Whether a timed plain solve is the answer its engine's sensitivity solve gave:
    finite, agreeing with that solve's states by the sweep's ODE gate, and every timed
    repetition reproducing its first run."""
    first = np.asarray(first, dtype=float)
    out: dict[str, Any] = {"against": f"{of}'s sensitivity solve, its state trajectory"}
    out["finite"] = bool(np.isfinite(first).all()
                         and all(np.isfinite(np.asarray(o, float)).all() for o in outputs))
    if np.shape(first) != np.shape(sens_x):
        out.update(agrees=False, reason=f"shape {np.shape(first)} against "
                                        f"{np.shape(sens_x)}")
    else:
        v = j.trajectory(first, sens_x)
        out.update(agrees=bool(v.get("passed")), worst=_x_summary(v).get("worst"))
    rep = reproducibility(_flat2(first), [_flat2(o) for o in outputs], REPRO_TOL)
    out.update(reproducible=bool(rep["passed"]), max_err_over_peak=rep["max_err_over_peak"])
    out["passed"] = bool(out["finite"] and out["agrees"] and out["reproducible"])
    return out


def _flat2(x) -> np.ndarray:
    """A state trajectory as a 2-D array (time by column)."""
    a = np.asarray(x, dtype=float)
    return a.reshape(a.shape[0], -1) if a.ndim else a.reshape(1, 1)


def _flat(packed: np.ndarray) -> np.ndarray:
    """A packed (S, X) as one 2-D array, for the reproducibility check."""
    a = np.asarray(packed, dtype=float)
    return a.reshape(a.shape[0], -1)


def run(job: Job, problem: Problem, ctx: dict[str, Any], sweep) -> dict[str, Any]:
    if job.kind == CORRECTNESS:
        return run_correctness(job, problem, ctx, sweep)
    if job.kind == TIMING:
        return run_timing(job, problem, ctx, sweep)
    raise ValueError(f"unknown job kind {job.kind!r}")


__all__ = ["jobs", "run", "cap", "sbml_rate_parameters", "netfile"]
