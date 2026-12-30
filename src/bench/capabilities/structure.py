"""Each corpus model's structure, computed once and shown in every sweep's rows.

A sweep's row says how two engines compare on a model; what kind of model it is --
how large, how sparse its Jacobian, how many conservation laws it holds, how stiff
it is -- explains much of why. The structure sweeps (``structure-biomodels``,
``structure-bngl-ode``, ``structure-bngl-nf``, ``structure-ssys``; ``bench.sweeps``)
run one job per corpus model that reads it as the sweeps read it (the SBML file, the
network its own ``generate_network`` builds, an Antimony model's text as the pairwise
sweeps hand it to BNGsim; a network-free model's BNG-XML) and records, with BNGsim's
model of it:

- ``species``, ``reactions``: the model's state and reaction counts as BNGsim loads
  it (an SBML model's rule-set species and a ``.net``'s every species included; a
  reversible reaction BNGsim splits counts twice, and a rate rule counts as a
  reaction). They can differ from the model's own counts, so the structure sweep's
  rows show them as ``bngsim_species`` and ``bngsim_reactions``, beside the corpus's;
- ``jacobian_nnz``, ``jacobian_density``: the structural nonzeros of the ODE
  Jacobian ``df/dx`` and their fraction of ``species**2``, from the sparsity
  pattern BNGsim derives for its linear solver (``Model._core.jacobian_sparsity``),
  with its estimate of the LU factor's fill (``lu_fill_estimate``);
- ``conservation_laws``: the number of independent linear conservation laws of the
  stoichiometry (``Model.conservation_laws``);
- a **stiffness indicator** from the eigenvalues of the Jacobian at the initial
  state (``Model.jacobian(x0, t0)``, dense, up to ``EIGEN_MAX_SPECIES`` species):
  ``stiffness_span = max |Re lambda| * (t_end - t_start)``, the number of time
  constants of the fastest mode in the protocol's horizon -- about the steps an
  explicit method would need for stability, so a value far above the output points
  means the time course is stiff on that horizon -- beside the classic
  ``stiffness_ratio = max |Re lambda| / min |Re lambda|`` over the decaying modes
  (``Re lambda < -1e-9 max |lambda|``; the zero modes of the conservation laws are
  left out). Both are local, at t0: an indicator, not a measurement of the run.

A network-free model with no finite network has no Jacobian: its job records the
BNG-XML's molecule types, reaction rules and seed species instead, and where the
corpus names its ``generate_network`` (a finite network), the network's structure
as well.

There is no timing job: the structure does not depend on the node, and nothing is
timed. Every other sweep's rows read these records (``bench.sweep_report``), so each
field is computed once per model, whatever sweeps run on it.
"""

from __future__ import annotations

import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import numpy as np

from ..jobs import CORRECTNESS, Job
from ..specs import Problem
from ._common import bngsim_refused, budget_expired, prepare_network, progress, run_isolated

HARNESS_VERSION = "1"
# Dense eigenvalues past this many species cost more than the job is worth.
EIGEN_MAX_SPECIES = 2500
# A decaying mode: Re lambda below this fraction of the largest |lambda|, negative.
DECAY_FRACTION = 1e-9
FIELDS = ("species", "reactions", "jacobian_nnz", "jacobian_density", "lu_fill_estimate",
          "conservation_laws", "stiffness_span", "stiffness_ratio", "jacobian_source",
          "molecule_types", "reaction_rules", "seed_species")


def _tag(msg: str) -> None:
    progress("structure", msg)


def jobs(problem: Problem, sweep) -> list[Job]:
    from ..sweeps import SWEEP_HARNESS_VERSION

    proto = dict(problem.protocol[problem.capabilities[0]])
    definition = {"harness": f"structure/{HARNESS_VERSION}",
                  "sweep": {"name": sweep.name, "harness": SWEEP_HARNESS_VERSION},
                  "source_sha256": problem.source["sha256"],
                  "input": problem.source.get("format"), "protocol": proto,
                  "eigen_max_species": EIGEN_MAX_SPECIES, "decay_fraction": DECAY_FRACTION}
    n = int(problem.size.get("species") or 50)
    est = 5.0 + 2e-8 * min(n, EIGEN_MAX_SPECIES) ** 3
    return [Job(sweep.name, problem.id, "bngsim", "auto", CORRECTNESS, definition=definition,
                est_seconds=est, timeout_seconds=max(1800.0, 4 * est))]


def _budget(ctx: dict[str, Any]) -> float:
    from ..sweeps import ENGINE_BUDGET_SECONDS

    return float(ctx.get("engine_budget_seconds") or ENGINE_BUDGET_SECONDS)


def stiffness(J: np.ndarray, span: float) -> dict[str, Any]:
    """The stiffness indicator of a Jacobian on a horizon ``span`` (see the module
    docstring)."""
    a = np.asarray(J, dtype=float)
    bad = int(np.count_nonzero(~np.isfinite(a)))
    if bad:
        # NumPy's eigenvalue call raises LinAlgError on an inf or a NaN rather than
        # returning one, and that exception was being recorded as BNGsim failing on
        # the model. It is this census's own call that cannot run: record what the
        # Jacobian held and leave the indicator blank (#267). A Jacobian that is not
        # finite at t0 is worth a look of its own, so say how much of it, and which.
        return {"stiffness_span": None, "stiffness_ratio": None,
                "stiffness_note":
                    f"{bad} of {a.size} Jacobian entries are not finite at t0 "
                    f"({int(np.count_nonzero(np.isnan(a)))} NaN, "
                    f"{int(np.count_nonzero(np.isinf(a)))} inf): no eigenvalues computed"}
    lam = np.linalg.eigvals(a)
    if lam.size == 0 or not np.all(np.isfinite(lam)):
        return {"stiffness_span": None, "stiffness_ratio": None,
                "stiffness_note": "no finite eigenvalues"}
    top = float(np.max(np.abs(lam)))
    re = -lam.real[lam.real < -DECAY_FRACTION * top] if top > 0 else np.zeros(0)
    if re.size == 0:
        return {"stiffness_span": 0.0, "stiffness_ratio": None,
                "stiffness_note": "no decaying mode at t0"}
    return {"stiffness_span": float(re.max() * span), "stiffness_ratio": float(re.max() / re.min()),
            "fastest_rate": float(re.max()), "slowest_rate": float(re.min())}


def model_structure(path: Path, fmt: str, t0: float, span: float) -> dict[str, Any]:
    """The structure of one model file as BNGsim loads it (``fmt`` "sbml", "antimony"
    or "net")."""
    import bngsim

    load = {"sbml": bngsim.Model.from_sbml, "antimony": bngsim.Model.from_antimony}.get(
        fmt, bngsim.Model.from_net)
    model = load(str(path))
    out: dict[str, Any] = {"species": int(model.n_species), "reactions": int(model.n_reactions)}
    js = getattr(model._core, "jacobian_sparsity", None)
    if isinstance(js, dict):
        out.update(jacobian_nnz=js.get("nnz"), jacobian_density=js.get("density"),
                   lu_fill_estimate=js.get("lu_fill_estimate"))
    laws = model.conservation_laws
    laws = laws() if callable(laws) else laws
    out["conservation_laws"] = int((laws or {}).get("n_laws") or 0)
    if out["species"] > EIGEN_MAX_SPECIES:
        out.update(stiffness_span=None, stiffness_ratio=None,
                   stiffness_note=f"more than {EIGEN_MAX_SPECIES} species: not computed")
        return out
    t1 = time.perf_counter()
    J = model.jacobian(model.get_state(), float(t0))
    out["jacobian_source"] = getattr(J, "source", None)
    out.update(stiffness(J, span))
    out["eigen_seconds"] = time.perf_counter() - t1
    return out


def xml_structure(xml: Path) -> dict[str, Any]:
    """A network-free model's BNG-XML: its molecule types, rules and seed species."""
    root = ET.parse(xml).getroot()

    def count(tag: str, parent: str) -> int:
        return sum(len([c for c in p if c.tag.rsplit("}", 1)[-1] == tag])
                   for p in root.iter() if p.tag.rsplit("}", 1)[-1] == parent)
    return {"molecule_types": count("MoleculeType", "ListOfMoleculeTypes"),
            "reaction_rules": count("ReactionRule", "ListOfReactionRules"),
            "seed_species": count("Species", "ListOfSpecies")}


def _span(proto: dict[str, Any]) -> tuple[float, float]:
    t0 = float(proto.get("t_start", 0.0))
    return t0, float(proto.get("t_end", 1.0)) - t0


def run(job: Job, problem: Problem, ctx: dict[str, Any], sweep) -> dict[str, Any]:
    from . import pair_nf, pair_ode

    proto = job.definition["protocol"]
    workdir = Path(ctx["workdir"])
    budget = _budget(ctx)
    info: dict[str, Any] = {"engine_budget_seconds": budget}
    fmt = problem.source.get("format")
    netgen = proto.get("netgen")
    try:
        if fmt == "sbml":
            prep = pair_ode.prepare(problem, ctx)
            path, kind = prep["sbml"], "sbml"
            t0, span = _span(proto)
        elif fmt == "antimony":  # the text the pairwise sweeps hand BNGsim
            prep = pair_ode.prepare(problem, ctx)
            path, kind = prep["ant"], "antimony"
            info["antimony"] = prep["info"]["antimony"]
            t0, span = _span(proto)
        elif "actions" in proto:  # network-free: its XML, and a finite network if named
            from . import nf

            nfp = nf._prepare(pair_nf._nf_problem(problem), ctx)
            info["xml"] = xml_structure(nfp["xml"])
            ph = nfp["nf"].phases
            t0, span = 0.0, float(sum(p.duration for p in ph)) if ph else 1.0
            path, kind = None, None
            if netgen:
                net = prepare_network(problem, ctx, netgen)
                path, kind = net["net"], "net"
                info["netgen_seconds"] = net["info"]["netgen_seconds"]
        else:
            net = prepare_network(problem, ctx, netgen)
            path, kind = net["net"], "net"
            info["netgen_seconds"] = net["info"]["netgen_seconds"]
            t0, span = _span(proto)
    except Exception as exc:  # noqa: BLE001
        return {"outcome": "BAD_TEST", "error": f"{type(exc).__name__}: {exc}"[:1000],
                "measurements": info}
    structure: dict[str, Any] = dict(info.get("xml") or {})
    if path is not None:
        def fn(stage):
            stage("load + structure")
            return np.zeros(0), model_structure(Path(path), kind, t0, span)

        _tag(f"{problem.id}: start (budget {budget:g} s)")
        out = run_isolated(fn, budget, workdir / "isolated" / "structure")
        if "error" in out:
            # BNGsim refusing the model in its own words is UNSUPPORTED, as in every
            # other capability: it declined and said why (_common.bngsim_refused).
            err = str(out["error"])
            return {"outcome": "TIMEOUT" if budget_expired(err)
                    else "UNSUPPORTED" if bngsim_refused(err) else "EXCEPTION",
                    "bngsim_error": err[:1000],
                    "measurements": {**info, "structure": structure}}
        structure.update(out["config"])
    structure["horizon"] = {"t_start": t0, "span": span}
    return {"outcome": "PASS", "measurements": {**info, "structure": structure}}
