"""Sweeps: BNGsim against one other engine over a whole public corpus (docs/sweeps.md).

A **sweep** is a pairwise comparison -- parity and timing -- of BNGsim with one
other engine, on every model of a pinned corpus. It is the breadth tier of
docs/DESIGN.md §3.4, run with the harness's own engines, fork isolation, budgets,
verdicts and timing protocol, and kept out of the core suites: its corpora are
manifests under ``sweeps/corpora/`` (built by ``tools/build_sweep_corpora.py``),
its jobs are generated here rather than from problem specs, its results live in
their own directory (``results/sweeps/`` by default) and its reports and published
rows are its own (``bench sweep gather``, ``bench sweep publish``).

Every model yields, per sweep, one **parity finding** (BNGsim against the other
engine; the AMICI sensitivity sweeps compare trajectories and full forward
sensitivities, the plain AMICI ODE sweeps trajectories alone) and a **pair of
absolute timings** (BNGsim's and the other engine's, each its
pre-simulation cost -- load, code generation, compile -- beside its warm solve),
the same two numbers the suites report. A DIFF carries an **attribution** -- which
engine is wrong -- found by arbitration inside the correctness job: a third engine,
a tight-tolerance re-run, a capped-step re-run (``bench.arbitration``); what no
check decides is ``unattributed``, for manual triage, and says so.

Jobs are ``<sweep>/<model>/<engines>/<setting>/<kind>``, e.g.
``rr-sbml/biomd0000000012/bngsim-vs-roadrunner/auto/correctness``: the sweep's name
is the capability segment, so a sweep's results never share a path with a suite's.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .jobs import Job
from .specs import Problem

# Bump when what a sweep computes changes in a way its modules' own versions do not
# capture; part of every sweep job's definition.
# 2: outcome rule 3 (``_common.OUTCOME_RULE``) -- a budget running out is TIMEOUT
#    wherever the budget is, a state BNGsim declines is UNSUPPORTED, and a settings
#    sweep with no sensitivity to compare is NOT_APPLICABLE (#267).
SWEEP_HARNESS_VERSION = "2"
CORPORA_DIR = "corpora"
LAYER = "breadth"

# The deterministic sweeps' tolerances: the ones lanl/bngsim's rr_parity forces on
# both engines, tight enough that a pass is an agreement of two converged solutions
# rather than of two tolerance errors.
ODE_TOLERANCES = {"rtol": 1e-9, "atol": 1e-12}
# The forward-sensitivity sweeps: the same tolerances, so the trajectories they
# compare are the ODE sweeps' and a sensitivity disagreement is not a looser
# integration's.
SENS_TOLERANCES = dict(ODE_TOLERANCES)
# The sensitivity set: every parameter there is to differentiate (pair_sens), the
# full forward sensitivities. A limit here (at most this many parameters, at most
# this many species x parameters) would take an evenly spaced subset in the model's
# own order; the sweeps set none.
SENS_MAX_PARAMETERS = None
SENS_CELL_BUDGET = None
# The network-free sweep: trajectories per engine for the verdict, by lanl/bngsim's
# cost tier of the model (its glacial models take minutes a trajectory), and per
# timed repetition.
NF_REPLICATES = {"original": 100, "fast": 100, "slow": 50, "glacial": 20}
NF_TIMING_REPLICATES = 5
NF_SEED = 1
# The exact-SSA sweep: its corpus entries carry their ensemble sizes, set by the
# subset's probe (tools/build_ssa_subset.py); every ensemble starts from this seed's
# block of each engine (``ssa.seed_for``).
SSA_SEED = 1
# The scan sweeps (pair_scan): the parameter sets both engines solve, the network as
# written and then draws, each parameter varied between 1/factor and factor times its
# written value; and the most output intervals of a solve (one corpus model asks for
# 100,000, where data to fit are few).
SCAN_SERIES = {"version": 1, "sets": 21, "factor": 2.0, "seed": 1}
SCAN_MAX_INTERVALS = 100
# The most wall time one engine gets for its cold build and solve in a sweep's
# correctness job: 20 minutes, so a corpus of a thousand models finishes in hours
# however many engines stall, and an engine over it is a recorded TIMEOUT.
ENGINE_BUDGET_SECONDS = 1200.0
# A sweep's timing stops measuring a model early once the ratios its rows report are
# known closely enough: from the fifth measured round on (the suites' own minimum, so
# each engine's interval in the rows rests on as many rounds as before), as soon as the
# 95% bootstrap interval of every such ratio has a half-width of at most 2% of the ratio
# (``bench.timing.round_robin_interleaved``). Otherwise the capability's rule stops it,
# as in the suites: at 20 rounds, or once 5 rounds and 120 s of measuring are done.
# Replayed on the recorded repetitions of 129 pilot timings, this rule ran 8% less wall
# time; the 71 timings it stopped early moved their ratios by 0.5% (median) and 2.6%
# (95th percentile) from all their rounds' (docs/sweeps.md section 3).
TIMING_STOP = {"ci_half_width": 0.02, "ci_min_rounds": 5}


def timing_ratios(sweep: "Sweep") -> list[list[str]]:
    """The ratios a sweep's rows report (``bench.sweep_report``), as pairs of the engine
    names its timing records use (numerator, denominator), the headline first."""
    from .sweep_report import TIMED

    timed, ratios = TIMED[sweep.kind](sweep)
    engine = {prefix: name for name, prefix in timed}
    return [[engine[a], engine[b]] for a, b in ratios]


def timing_protocol(sweep: "Sweep", base: dict[str, Any],
                    ratios: list[list[str]] | None = None) -> dict[str, Any]:
    """A sweep timing job's interleave settings (part of its definition): the
    capability's ``base``, the early stop (``TIMING_STOP``) and the ratios it watches
    (``timing_ratios``, unless given)."""
    return {**base, **TIMING_STOP,
            "ratios": [list(r) for r in (timing_ratios(sweep) if ratios is None else ratios)]}


@dataclass(frozen=True)
class Sweep:
    name: str
    title: str
    corpus: str
    kind: str  # the pair module: "ode", "scan", "sens", "ssa" or "nf"
    pair: str  # the other engine
    # Engines run only to arbitrate a DIFF, in the order tried.
    arbiters: tuple[str, ...] = ()
    # Engines run beside the arbiters on a DIFF whose answer is recorded but casts no
    # vote (BNGsim's own other network-free method).
    cross_checks: tuple[str, ...] = ()
    # Optional per-sweep notes for the report.
    notes: tuple[str, ...] = field(default_factory=tuple)
    # BNGsim's side, as the sweep's records name it: "bngsim", or in a network-free
    # sweep the BNGsim method under test (``nf_exact``, ``nf_reject``).
    system: str = "bngsim"
    # A one-off study, not part of every release's sweep run (``sweeps_run``):
    # it stays a ``bench sweep`` like any other. Its published section stays in
    # published/sweeps/, but the pages show it only while its bngsim is the shown one.
    once: bool = False

    @property
    def engines(self) -> str:
        if self.kind == "settings":
            return "bngsim-settings"
        return f"{self.system}-vs-{self.pair}"

    @property
    def solve(self) -> str:
        """What the sweep's protocol solves: "ode", "scan", "sens", "ssa" or "nf"."""
        return self.pair if self.kind == "settings" else self.kind

    @property
    def timing_names(self) -> tuple[str, str]:
        """The two engines of the sweep's pair of timings, as its timing records name
        them: BNGsim's and the other engine's (for rm-nfsim, BNGsim's RuleMonkey and
        its NFsim; for bngsim-nfsim, BNGsim's NFsim and standalone NFsim)."""
        return (self.system, self.pair)


SWEEPS: dict[str, Sweep] = {s.name: s for s in (
    Sweep("rr-sbml", "BNGsim vs libRoadRunner: ODE on BioModels SBML", "biomodels", "ode",
          "roadrunner", arbiters=("amici", "copasi")),
    # The one COPASI sweep: the core suites' COPASI comparison over the whole
    # BioModels corpus. COPASI is otherwise an arbiter, not a sweep's other engine.
    # A release sweep: a one-off's section is hidden once a newer bngsim is shown.
    Sweep("copasi-sbml", "BNGsim vs COPASI: ODE on BioModels SBML", "biomodels", "ode",
          "copasi", arbiters=("roadrunner", "amici")),
    Sweep("rr-net", "BNGsim vs libRoadRunner: ODE on SBML exported from BNG .net",
          "bngl-ode", "ode", "roadrunner", arbiters=("run_network", "copasi")),
    # AMICI is paired twice on each corpus: plain ODE (``amici-ode-*``) and full
    # forward sensitivities (``amici-sens-*``), so the names say which is which.
    Sweep("amici-ode-sbml", "BNGsim vs AMICI: plain ODE on BioModels SBML",
          "biomodels", "ode", "amici", arbiters=("roadrunner", "copasi")),
    Sweep("amici-sens-sbml", "BNGsim vs AMICI: full forward sensitivities on BioModels SBML",
          "biomodels", "sens", "amici", arbiters=("roadrunner", "copasi", "fd_roadrunner")),
    Sweep("amici-ode-net", "BNGsim vs AMICI: plain ODE on BNG .net networks (AMICI reads "
          "the exported SBML)", "bngl-ode", "ode", "amici",
          arbiters=("run_network", "copasi")),
    Sweep("amici-sens-net", "BNGsim vs AMICI: full forward sensitivities on SBML exported "
          "from BNG .net", "bngl-ode", "sens", "amici",
          arbiters=("run_network", "copasi", "run_network_fd")),
    Sweep("rr-antimony", "BNGsim vs libRoadRunner: ODE on the Antimony models of lanl/ssys",
          "ssys", "ode", "roadrunner", arbiters=("amici", "copasi")),
    Sweep("amici-ode-antimony", "BNGsim vs AMICI: plain ODE on the Antimony models of "
          "lanl/ssys", "ssys", "ode", "amici", arbiters=("roadrunner", "copasi")),
    Sweep("amici-sens-antimony", "BNGsim vs AMICI: full forward sensitivities on the Antimony "
          "models of lanl/ssys", "ssys", "sens", "amici",
          arbiters=("roadrunner", "copasi", "fd_roadrunner")),
    Sweep("rm-nfsim", "RuleMonkey vs NFsim: BNGsim's two network-free engines (nf_exact vs "
          "nf_reject), standalone NFsim the tiebreaker and timed beside them", "bngl-nf",
          "nf", "nf_reject", arbiters=("nfsim", "run_network"), system="nf_exact"),
    # BNGsim against BioNetGen's own simulators, on BioNetGen's own inputs.
    Sweep("bngsim-run_network", "BNGsim vs BioNetGen's run_network: ODE on BNG .net networks",
          "bngl-ode", "ode", "run_network", arbiters=("roadrunner", "copasi")),
    Sweep("bngsim-run_network-ssa", "BNGsim vs BioNetGen's run_network: exact SSA on the BNG "
          ".net networks small enough for an ensemble", "bngl-ssa", "ssa", "run_network",
          arbiters=("copasi", "roadrunner")),
    # BNG3 reads a .net directly. On BioModels SBML it reads the network derived for
    # run_network (there is no BNG3 Antimony sweep: BNG3 reads no Antimony).
    Sweep("bngsim-bng3-net", "BNGsim vs BioNetGen 3: ODE on BNG .net networks",
          "bngl-ode", "ode", "bng3", arbiters=("roadrunner", "copasi")),
    Sweep("bngsim-bng3-sbml", "BNGsim vs BioNetGen 3: ODE on BioModels SBML, through the "
          "network derived from it", "biomodels", "ode", "bng3",
          arbiters=("roadrunner", "copasi")),
    # SciPy has solvers and no models, so it is paired twice (capabilities/scipy_ode.py):
    # on the network's equations written in NumPy by the harness, which checks BNGsim
    # independently, and on BNGsim's own equations and Jacobian, which does not but is the
    # fastest way of using SciPy that was tried. Studies of one SciPy release, not part
    # of a BNGsim release.
    Sweep("scipy-net", "BNGsim vs SciPy: ODE on BNG .net networks, SciPy's LSODA on their "
          "equations written in NumPy", "bngl-ode", "ode", "scipy",
          arbiters=("run_network", "copasi"), once=True),
    Sweep("scipy-bngsim-rhs-net", "BNGsim vs SciPy: ODE on BNG .net networks, SciPy's LSODA "
          "on BNGsim's own equations and Jacobian", "bngl-ode", "ode", "scipy_bngsim_rhs",
          arbiters=("run_network", "copasi"), once=True),
    # The same two pairs as a fit uses them: the parameters change before every solve.
    Sweep("scipy-scan-net", "BNGsim vs SciPy: ODE over a series of parameter sets on BNG "
          ".net networks, SciPy's LSODA on their equations written in NumPy", "bngl-ode",
          "scan", "scipy", arbiters=("run_network", "copasi"), once=True),
    Sweep("scipy-bngsim-rhs-scan-net", "BNGsim vs SciPy: ODE over a series of parameter sets "
          "on BNG .net networks, SciPy's LSODA on BNGsim's own equations and Jacobian",
          "bngl-ode", "scan", "scipy_bngsim_rhs", arbiters=("run_network", "copasi"),
          once=True),
    Sweep("bngsim-nfsim", "BNGsim's NFsim (nf_reject) vs standalone NFsim, as BioNetGen runs "
          "it: network-free on BNG-XML", "bngl-nf", "nf", "nfsim",
          arbiters=("run_network",), cross_checks=("nf_exact",), system="nf_reject"),
    # BNGsim against itself, one setting changed at a time (bngsim_settings): the
    # pair names the kind of solve. The network-free method's setting is rm-nfsim's.
    Sweep("settings-ode-sbml", "BNGsim's ODE settings against its defaults on BioModels SBML",
          "biomodels", "settings", "ode"),
    Sweep("settings-ode-net", "BNGsim's ODE settings against its defaults on BNG .net networks",
          "bngl-ode", "settings", "ode"),
    Sweep("settings-sens-sbml", "BNGsim's sensitivity corrector against its default on "
          "BioModels SBML", "biomodels", "settings", "sens"),
    Sweep("settings-sens-net", "BNGsim's sensitivity corrector against its default on BNG "
          ".net networks", "bngl-ode", "settings", "sens"),
)}
# Each corpus model's structure, computed once (bench.capabilities.structure) and
# shown in every sweep's rows on that corpus.
for _corpus in ("biomodels", "bngl-ode", "bngl-nf", "bngl-ssa", "ssys"):
    SWEEPS[f"structure-{_corpus}"] = Sweep(
        f"structure-{_corpus}", f"Each {_corpus} model's structure (size, Jacobian sparsity, "
        "conservation laws, stiffness at t0)", _corpus, "structure", "")
# The sweeps a release runs: every sweep except the one-off studies.
def release_names() -> list[str]:
    return [name for name, sweep in SWEEPS.items() if not sweep.once]


# The pairwise sweeps, BNGsim's own settings sweeps, and the structure sweeps.
PAIRWISE = tuple(n for n, s in SWEEPS.items() if s.kind not in ("settings", "structure"))
SETTINGS = tuple(n for n, s in SWEEPS.items() if s.kind == "settings")
STRUCTURE = tuple(n for n, s in SWEEPS.items() if s.kind == "structure")


def structure_job_id(corpus: str, problem_id: str) -> str:
    """The id of a corpus model's structure job, which every sweep's rows read."""
    return f"structure-{corpus}/{problem_id}/bngsim/auto/correctness"


def module(sweep: Sweep):
    """The capability module that runs ``sweep``'s jobs."""
    if sweep.kind == "ode":
        from .capabilities import pair_ode as mod
    elif sweep.kind == "scan":
        from .capabilities import pair_scan as mod
    elif sweep.kind == "sens":
        from .capabilities import pair_sens as mod
    elif sweep.kind == "nf":
        from .capabilities import pair_nf as mod
    elif sweep.kind == "ssa":
        from .capabilities import pair_ssa as mod
    elif sweep.kind == "settings":
        from .capabilities import bngsim_settings as mod
    elif sweep.kind == "structure":
        from .capabilities import structure as mod
    else:  # pragma: no cover - SWEEPS is fixed
        raise ValueError(f"unknown sweep kind {sweep.kind!r}")
    return mod


# --------------------------------------------------------------------------- #
# Corpora
# --------------------------------------------------------------------------- #
def corpus_path(root: str | Path, corpus: str) -> Path:
    return Path(root) / CORPORA_DIR / f"{corpus}.json"


def load_corpus(root: str | Path, corpus: str) -> dict[str, Any]:
    path = corpus_path(root, corpus)
    doc = json.loads(path.read_text(encoding="utf-8"))
    if doc.get("corpus") != corpus:
        raise ValueError(f"{path}: corpus {doc.get('corpus')!r}, expected {corpus!r}")
    ids = [m["id"] for m in doc["models"]]
    dups = sorted({i for i in ids if ids.count(i) > 1})
    if dups:
        raise ValueError(f"{path}: duplicate ids {dups[:5]}")
    return doc


def _protocol(sweep: Sweep, entry: dict[str, Any]) -> dict[str, Any]:
    """The protocol a sweep runs a corpus entry at: the corpus's time course (or
    network-free actions) with the sweep's own tolerances and settings."""
    p = dict(entry["protocol"])
    if sweep.solve == "ode":
        p.update(ODE_TOLERANCES)
    elif sweep.solve == "scan":
        p.update(ODE_TOLERANCES)
        p.update(series=dict(SCAN_SERIES), n_steps=min(int(p["n_steps"]), SCAN_MAX_INTERVALS))
    elif sweep.solve == "sens":
        p.update(SENS_TOLERANCES)
        p["parameters"] = {"rule": "every_parameter", "max": SENS_MAX_PARAMETERS,
                           "cell_budget": SENS_CELL_BUDGET}
    elif sweep.kind == "structure":
        if entry.get("netgen"):
            p["netgen"] = entry["netgen"]
    elif sweep.solve == "ssa":
        p.setdefault("seed", SSA_SEED)
    elif sweep.solve == "nf":
        p.update({"replicates": NF_REPLICATES.get(entry.get("tier", ""), 50),
                  "timing_replicates": NF_TIMING_REPLICATES, "seed": NF_SEED})
        if entry.get("netgen"):
            p["netgen"] = entry["netgen"]
    return p


def problem(sweep: Sweep, entry: dict[str, Any], path: str = "") -> Problem:
    """A corpus entry as the Problem a capability module reads (never a spec file:
    breadth models carry their provenance class, not a verification)."""
    return Problem(
        id=entry["id"],
        layer=LAYER,
        title=entry.get("model", entry["id"]),
        source=dict(entry["source"]),
        publications=(),
        verification={"kind": "breadth", "class": str(entry.get("class", "")),
                      **({"tier": entry["tier"]} if entry.get("tier") else {})},
        capabilities=(sweep.name,),
        protocol={sweep.name: _protocol(sweep, entry)},
        size=dict(entry.get("size") or {}),
        path=path,
    )


def problems(sweep: Sweep, root: str | Path) -> list[Problem]:
    doc = load_corpus(root, sweep.corpus)
    path = str(corpus_path(root, sweep.corpus))
    return [problem(sweep, e, path) for e in doc["models"]]


def jobs(sweep: Sweep, root: str | Path,
         only: list[Problem] | None = None) -> tuple[list[Problem], list[Job]]:
    """The sweep's problems and its jobs (correctness before timing, stable order)."""
    from .jobs import KINDS

    probs = problems(sweep, root) if only is None else only
    mod = module(sweep)
    out: list[Job] = []
    for p in probs:
        out.extend(mod.jobs(p, sweep))
    return probs, sorted(out, key=lambda j: (KINDS.index(j.kind), j.id))


def load_all(root: str | Path, names: list[str] | None = None
             ) -> tuple[list[Problem], list[Job]]:
    """Every sweep's problems and jobs (or the named sweeps')."""
    probs: list[Problem] = []
    out: list[Job] = []
    for name in names or list(SWEEPS):
        p, j = jobs(SWEEPS[name], root)
        probs += p
        out += j
    return probs, out


def problem_for(job: Job, problems_: list[Problem]) -> Problem:
    """A sweep job's problem: the one of that id in the job's sweep (two corpora may
    hold the same model id)."""
    for p in problems_:
        if p.id == job.problem and job.capability in p.capabilities:
            return p
    raise KeyError(f"no problem {job.problem!r} in sweep {job.capability!r}")


def sweep_of(job: Job) -> Sweep:
    return SWEEPS[job.capability]


def run(job: Job, problem_: Problem, ctx: dict[str, Any]) -> dict[str, Any]:
    """Run one sweep job (the worker's entry point for a sweep job)."""
    sweep = sweep_of(job)
    ctx.setdefault("engine_budget_seconds", ENGINE_BUDGET_SECONDS)
    return module(sweep).run(job, problem_, ctx, sweep)


def sample(problems_: list[Problem], n: int) -> list[Problem]:
    """``n`` problems spread evenly over the corpus by size (species, then id), for a
    pilot: the smallest, the largest and evenly spaced ranks between."""
    if n <= 0 or n >= len(problems_):
        return list(problems_)
    ranked = sorted(problems_, key=lambda p: (p.size.get("species", 0),
                                              p.size.get("reactions", 0), p.id))
    if n == 1:
        return [ranked[0]]
    picks = sorted({round(i * (len(ranked) - 1) / (n - 1)) for i in range(n)})
    return [ranked[i] for i in picks]
