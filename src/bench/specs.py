"""Problem specifications: one YAML file per problem under ``problems/``.

A problem is a model file (pinned by repository, commit, path and sha256), the
publication it comes from, the evidence that the file reproduces that
publication, the capabilities it exercises, and a fixed protocol per capability.
See docs/DESIGN.md sections 4 and 5.1.

Loading a spec validates it completely and reports every problem at once, so a
broken spec is found when the job list is built, not hours into a run.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

LAYERS = ("pilot", "standards", "core", "series", "breadth", "application")

# docs/DESIGN.md section 4.1. "pending" is allowed only in the pilot layer, whose
# models are provisional until the core suites are chosen and audited.
VERIFICATION_KINDS = ("author_file", "equations", "data", "theory", "structure")
PENDING = "pending"

# docs/DESIGN.md section 3.2. A core suite is one feature on one input format,
# holding exactly SUITE_SIZE problems in a fixed order (positions 1..SUITE_SIZE).
# Each entry: the capability its members exercise, and the source formats it takes.
# A suite is registered when its members are committed, so every registered suite
# that appears in a set of specs must be complete.
SUITE_SIZE = 10
SUITES: dict[str, tuple[str, tuple[str, ...]]] = {
    "ode-net": ("ode", ("bngl",)),  # ODE on the .net generated from published BNGL
    "ode-sbml": ("ode", ("sbml",)),  # ODE on published SBML, read as it is
    "ssa-sbml": ("ssa", ("sbml",)),  # exact SSA on published SBML, amounts as molecule counts
    "ss-net": ("steady_state", ("bngl",)),  # steady state on the .net generated from published BNGL
    "ss-sbml": ("steady_state", ("sbml",)),  # steady state on published SBML, read as it is
    "ssa-net": ("ssa", ("bngl",)),  # exact SSA on the .net generated from published BNGL
    "psa-net": ("psa", ("bngl",)),  # partial scaling (PSA) on the .net from published BNGL
    "sens-net": ("sens", ("bngl",)),  # forward sensitivities on the .net from published BNGL
    # ODE on Antimony converted at job time from ode-net and ode-sbml members (``derived``)
    "ode-antimony": ("ode", ("antimony",)),
    "sens-sbml": ("sens", ("sbml",)),  # forward sensitivities on SBML, from PEtab problems
    # Network-free on the BNG-XML BNG2.pl writes from published BNGL: multivalent aggregation.
    "nf-xml-aggregation": ("nf", ("bngl",)),
    # Network-free on BNG-XML from published BNGL: signaling and gene circuits.
    "nf-xml-signaling": ("nf", ("bngl",)),
}

# A PEtab problem's tables (a spec's ``petab:`` block): the YAML is optional.
PETAB_ROLES = ("yaml", "conditions", "measurements", "observables", "parameters")
PETAB_REQUIRED = ("conditions", "measurements", "observables", "parameters")

# Formats a member may be converted to from its pinned source (a spec's ``derived``
# block), and the capabilities that read each. A derived member is the model of
# another suite's member, converted at job time and read in the new format; its
# source and protocol are that member's (``check_derived``).
DERIVED_FORMATS: dict[str, tuple[str, ...]] = {"antimony": ("ode",)}

_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_.=@-]*$")
_SHA1_RE = re.compile(r"^[0-9a-f]{40}$")
_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


class SpecError(ValueError):
    """A spec that does not validate; ``problems`` lists every reason."""

    def __init__(self, path: Path | str, problems: list[str]):
        self.path = str(path)
        self.problems = problems
        super().__init__(f"{path}:\n  - " + "\n  - ".join(problems))


@dataclass(frozen=True)
class Problem:
    id: str
    layer: str
    title: str
    source: dict[str, str]
    publications: tuple[dict[str, str], ...]
    verification: dict[str, str]
    capabilities: tuple[str, ...]
    protocol: dict[str, dict[str, Any]]
    size: dict[str, int] = field(default_factory=dict)
    suites: dict[str, int] = field(default_factory=dict)
    path: str = ""
    # A PEtab problem's tables, by role (``PETAB_ROLES``), each {path, sha256} in the
    # source's repository at the source's commit (decision D12). Empty otherwise.
    petab: dict[str, dict[str, str]] = field(default_factory=dict)
    # A member converted from another suite's member: {from, suite, position, format}.
    derived: dict[str, Any] = field(default_factory=dict)

    def protocol_for(self, capability: str) -> dict[str, Any]:
        return self.protocol[capability]

    @property
    def input_format(self) -> str | None:
        """The format the engines read: the source's, or the format a derived
        member is converted to."""
        return self.derived.get("format") or self.source.get("format")


def _validate_ode_protocol(p: Any, where: str, errs: list[str],
                           source_format: str | None = None) -> None:
    """The ODE protocol. A BNGL model names its network generation (``netgen``)
    and may ask for run_network's ``sparse`` solver. An SBML model has neither:
    it is read as it is, and its protocol is its SED-ML time course, whose output
    may start (``output_start``) after the integration does (``t_start``), with
    the SED-ML's algorithm parameters an engine can apply: ``max_step``
    (KISAO:0000467, the largest internal step), ``max_steps`` (KISAO:0000415,
    the most internal steps per output interval) and ``reduced_model``
    (KISAO:0000216, whether to integrate the model reduced by its conservation
    laws)."""
    if not isinstance(p, dict):
        errs.append(f"{where}: must be a mapping")
        return
    if source_format == "sbml":
        allowed = {"t_start", "output_start", "t_end", "n_steps", "rtol", "atol",
                   "max_step", "max_steps", "reduced_model"}
        required: tuple[str, ...] = ("t_end", "n_steps", "rtol", "atol")
    else:
        allowed = {"netgen", "t_start", "t_end", "n_steps", "rtol", "atol", "sparse"}
        required = ("netgen", "t_end", "n_steps", "rtol", "atol")
    for k in sorted(set(p) - allowed):
        errs.append(f"{where}: unknown key {k!r}"
                    + (" (an SBML model is read as it is)" if source_format == "sbml"
                       and k in ("netgen", "sparse") else ""))
    for k in required:
        if k not in p:
            errs.append(f"{where}: missing {k!r}")
    netgen = p.get("netgen")
    if netgen is not None and not (
        isinstance(netgen, str) and netgen.strip().startswith("generate_network(")
    ):
        errs.append(f"{where}.netgen: must be a generate_network(...) call")
    t_start = p.get("t_start", 0)
    t_end = p.get("t_end")
    if not isinstance(t_start, (int, float)) or isinstance(t_start, bool):
        errs.append(f"{where}.t_start: must be a number")
    elif isinstance(t_end, (int, float)) and not isinstance(t_end, bool):
        if not t_end > t_start:
            errs.append(f"{where}: t_end must be greater than t_start")
    elif t_end is not None:
        errs.append(f"{where}.t_end: must be a number")
    n_steps = p.get("n_steps")
    if n_steps is not None and (
        not isinstance(n_steps, int) or isinstance(n_steps, bool) or n_steps < 1
    ):
        errs.append(f"{where}.n_steps: must be a positive integer")
    for k in ("rtol", "atol"):
        v = p.get(k)
        if v is not None and (
            not isinstance(v, (int, float)) or isinstance(v, bool) or not v > 0
        ):
            errs.append(f"{where}.{k}: must be a positive number")
    if "max_step" in p and (not isinstance(p["max_step"], (int, float))
                            or isinstance(p["max_step"], bool) or not p["max_step"] > 0):
        errs.append(f"{where}.max_step: must be a positive number")
    if "max_steps" in p and not _int_in(p["max_steps"], 1, 2**31 - 1):
        errs.append(f"{where}.max_steps: must be a positive integer")
    if "reduced_model" in p and not isinstance(p["reduced_model"], bool):
        errs.append(f"{where}.reduced_model: must be true or false")
    if "sparse" in p and not isinstance(p["sparse"], bool):
        errs.append(f"{where}.sparse: must be true or false")
    if "output_start" in p:
        out = p["output_start"]
        if not isinstance(out, (int, float)) or isinstance(out, bool):
            errs.append(f"{where}.output_start: must be a number")
        elif (isinstance(t_start, (int, float)) and not isinstance(t_start, bool)
              and isinstance(t_end, (int, float)) and not isinstance(t_end, bool)
              and not t_start <= out < t_end):
            errs.append(f"{where}.output_start: must be at least t_start and less than t_end")


def _int_in(v: Any, lo: int, hi: int) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) and lo <= v <= hi


# DSMTS's advice for a test against exact moments, which rests on the central limit
# theorem (bench.stochastic.analytic_verdict).
SSA_MOMENTS_MIN_REPLICATES = 10_000


def _validate_ssa_protocol(p: Any, where: str, errs: list[str],
                           source_format: str | None = None) -> None:
    """Exact SSA: the grid ``0..t_end`` in ``n_steps``, the ensemble size per engine
    for correctness (``replicates``) and per timed repetition (``timing_replicates``),
    the base ``seed`` every engine's seeds derive from, and optionally exact moments
    as a further reference (bench.capabilities.ssa). A BNGL model names its network
    generation (``netgen``) and may declare ``moments: linear`` (exact moments of a
    first-order network); an SBML model is read as it is, and its exact moments, if
    any, are a pinned table (``moments: {kind: table, ...}``, as DSMTS publishes them)."""
    if not isinstance(p, dict):
        errs.append(f"{where}: must be a mapping")
        return
    sbml = source_format == "sbml"
    allowed = {"t_end", "n_steps", "replicates", "timing_replicates", "seed", "moments"}
    required = ["t_end", "n_steps", "replicates"]
    if not sbml:
        allowed.add("netgen")
        required.insert(0, "netgen")
    for k in sorted(set(p) - allowed):
        errs.append(f"{where}: unknown key {k!r}"
                    + (" (an SBML model is read as it is)" if sbml and k == "netgen" else ""))
    for k in required:
        if k not in p:
            errs.append(f"{where}: missing {k!r}")
    netgen = p.get("netgen")
    if netgen is not None and not sbml and not (
        isinstance(netgen, str) and netgen.strip().startswith("generate_network(")
    ):
        errs.append(f"{where}.netgen: must be a generate_network(...) call")
    t_end = p.get("t_end")
    if t_end is not None and (
        not isinstance(t_end, (int, float)) or isinstance(t_end, bool) or not t_end > 0
    ):
        errs.append(f"{where}.t_end: must be a positive number (SSA runs from t = 0)")
    if "n_steps" in p and not _int_in(p["n_steps"], 1, 10**6):
        errs.append(f"{where}.n_steps: must be a positive integer")
    # Each engine's seeds come from a block of 10**7 (ssa.SEED_BLOCK), and COPASI's
    # seed is a C int: these bounds keep every block disjoint and in range.
    if "replicates" in p and not _int_in(p["replicates"], 100, 10**6):
        errs.append(f"{where}.replicates: an integer from 100 to 1000000")
    if "timing_replicates" in p and not _int_in(p["timing_replicates"], 1, 10**6):
        errs.append(f"{where}.timing_replicates: an integer from 1 to 1000000")
    if "seed" in p and not _int_in(p["seed"], 0, 2**30):
        errs.append(f"{where}.seed: an integer from 0 to 2**30")
    if "moments" in p:
        before = len(errs)
        if sbml:
            _validate_moments_table(p["moments"], f"{where}.moments", errs)
        elif p["moments"] != "linear":
            errs.append(f"{where}.moments: 'linear' (exact moments of a first-order network)")
        if len(errs) == before and _int_in(p.get("replicates"), 0, SSA_MOMENTS_MIN_REPLICATES - 1):
            errs.append(f"{where}: a test against exact moments needs replicates >= "
                        f"{SSA_MOMENTS_MIN_REPLICATES}")


def _validate_moments_table(m: Any, where: str, errs: list[str]) -> None:
    """A pinned table of exact means and standard deviations (``kind: table``): two
    CSV files in one GitHub repository at one commit, each sha256-checked, whose
    first column is the time and whose other columns are species ids (the DSMTS
    ``-mean.csv`` / ``-sd.csv`` layout)."""
    if not isinstance(m, dict) or m.get("kind") != "table":
        errs.append(f"{where}: a mapping with kind: table, repo, commit, mean and sd "
                    "(an SBML model's exact moments are a pinned table)")
        return
    for k in sorted(set(m) - {"kind", "repo", "commit", "mean", "sd"}):
        errs.append(f"{where}: unknown key {k!r}")
    if not _REPO_RE.match(str(m.get("repo", ""))):
        errs.append(f"{where}.repo: GitHub owner/name")
    if not _SHA1_RE.match(str(m.get("commit", ""))):
        errs.append(f"{where}.commit: a full 40-character commit hash")
    for k in ("mean", "sd"):
        f = m.get(k)
        if not isinstance(f, dict):
            errs.append(f"{where}.{k}: a mapping with path and sha256")
            continue
        for extra in sorted(set(f) - {"path", "sha256"}):
            errs.append(f"{where}.{k}: unknown key {extra!r}")
        fpath = f.get("path")
        if not isinstance(fpath, str) or not fpath or fpath.startswith("/") or ".." in fpath:
            errs.append(f"{where}.{k}.path: a relative path inside the repository")
        if not _SHA256_RE.match(str(f.get("sha256", ""))):
            errs.append(f"{where}.{k}.sha256: 64 lowercase hex characters")


def _number(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _positive(v: Any) -> bool:
    return _number(v) and v > 0


# A parameter name as BioNetGen writes one in a .net (and an SBML id allows): ASCII
# letters, digits and underscores, not starting with a digit. One pattern for every
# protocol that names parameters (steady_state's doses, sens's parameter lists).
_PARAM_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

# The most points a steady-state scan may ask for: each is a solve per engine.
STEADY_MAX_POINTS = 1000


def _scan_points(scan: Any) -> int | None:
    """How many points a steady-state scan names, where it can be told."""
    if not isinstance(scan, dict):
        return None
    if isinstance(scan.get("values"), list):
        return len(scan["values"])
    return scan["points"] if _int_in(scan.get("points"), 2, STEADY_MAX_POINTS) else None


def _validate_steady_protocol(p: Any, where: str, errs: list[str],
                              source_format: str | None = None) -> None:
    """Steady state of the generated network, from its seed species
    (bench.capabilities.steady): the integration horizon ``t_end`` and its output
    grid ``n_steps`` for the integration references, the integrators' ``rtol`` and
    ``atol``, parameters set for every point (``parameters``), and optionally a
    dose-response ``scan`` of one parameter -- explicit ``values``, or ``min``,
    ``max`` and ``points``, spaced on a ``log`` scale or linearly -- and the
    problem's own per-engine wall budget (``engine_budget_seconds``, planning only),
    and the points its timing job solves when that is not every one
    (``timing_points``: indices into the scan's points, ascending; timing only).

    An SBML model (the ss-sbml suite) has no ``netgen``; it may set species'
    initial concentrations for every point (``species``, SBML ids), and its scan
    may set one (``scan.species``) instead of a parameter."""
    if not isinstance(p, dict):
        errs.append(f"{where}: must be a mapping")
        return
    sbml = source_format == "sbml"
    allowed = {"t_end", "n_steps", "rtol", "atol", "parameters", "scan", "engine_budget_seconds",
               "timing_points"}
    allowed.add("species" if sbml else "netgen")
    for k in sorted(set(p) - allowed):
        errs.append(f"{where}: unknown key {k!r}")
    for k in ("t_end", "rtol", "atol") if sbml else ("netgen", "t_end", "rtol", "atol"):
        if k not in p:
            errs.append(f"{where}: missing {k!r}")
    netgen = p.get("netgen")
    if netgen is not None and not (
        isinstance(netgen, str) and netgen.strip().startswith("generate_network(")
    ):
        errs.append(f"{where}.netgen: must be a generate_network(...) call")
    if "t_end" in p and not (_number(p["t_end"]) and p["t_end"] > 0):
        errs.append(f"{where}.t_end: must be a positive number (integration runs from t = 0)")
    # The integration references are judged settled on the second half of their
    # output, so the grid needs a point inside it besides the last.
    if "n_steps" in p and not _int_in(p["n_steps"], 2, 10**5):
        errs.append(f"{where}.n_steps: an integer from 2 to 100000")
    for k in ("rtol", "atol", "engine_budget_seconds"):
        if k in p and not (_number(p[k]) and p[k] > 0):
            errs.append(f"{where}.{k}: must be a positive number")
    params = p.get("parameters", {})
    if not isinstance(params, dict):
        errs.append(f"{where}.parameters: a mapping of parameter name to value")
        params = {}
    for name, v in params.items():
        if not (isinstance(name, str) and _PARAM_NAME_RE.match(name)):
            errs.append(f"{where}.parameters: {name!r} is not a parameter name")
        if not _number(v):
            errs.append(f"{where}.parameters.{name}: must be a number")
    species = p.get("species", {})
    if not isinstance(species, dict):
        errs.append(f"{where}.species: a mapping of species id to initial concentration")
        species = {}
    for name, v in species.items():
        if not (isinstance(name, str) and _PARAM_NAME_RE.match(name)):
            errs.append(f"{where}.species: {name!r} is not an SBML id")
        elif name in params:
            errs.append(f"{where}.species: {name!r} is also set in parameters")
        if not (_number(v) and v >= 0):
            errs.append(f"{where}.species.{name}: must be a non-negative number")
    params = {**params, **species}
    scan = p.get("scan")
    if "timing_points" in p:
        tp = p["timing_points"]
        n = _scan_points(scan)
        if scan is None:
            errs.append(f"{where}.timing_points: needs a scan to choose points from")
        elif not (isinstance(tp, list) and tp and all(isinstance(i, int) and not isinstance(i, bool)
                                                       for i in tp)
                  and tp == sorted(set(tp))):
            errs.append(f"{where}.timing_points: an ascending list of distinct point indices")
        elif n is not None and not (0 <= tp[0] and tp[-1] < n):
            errs.append(f"{where}.timing_points: indices from 0 to {n - 1} (the scan's points)")
    if scan is None:
        return
    if not isinstance(scan, dict):
        errs.append(f"{where}.scan: a mapping (parameter, and values or min/max/points)")
        return
    target_keys = {"parameter", "species"} if sbml else {"parameter"}
    for k in sorted(set(scan) - target_keys - {"values", "min", "max", "points", "log"}):
        errs.append(f"{where}.scan: unknown key {k!r}")
    target = "species" if sbml and "species" in scan else "parameter"
    if sbml and "species" in scan and "parameter" in scan:
        errs.append(f"{where}.scan: a parameter or a species, not both")
    name = scan.get(target)
    if not (isinstance(name, str) and _PARAM_NAME_RE.match(name)):
        errs.append(f"{where}.scan.{target}: the name of the {target} scanned")
    elif name in params:
        errs.append(f"{where}.scan.{target}: {name!r} is also set in parameters")
    if "values" in scan:
        if any(k in scan for k in ("min", "max", "points", "log")):
            errs.append(f"{where}.scan: values, or min/max/points/log, not both")
        vals = scan["values"]
        if not (isinstance(vals, list) and 1 <= len(vals) <= STEADY_MAX_POINTS
                and all(_number(v) for v in vals)):
            errs.append(f"{where}.scan.values: a list of 1 to {STEADY_MAX_POINTS} numbers")
        elif len(set(vals)) != len(vals):
            errs.append(f"{where}.scan.values: each value once")
        return
    for k in ("min", "max", "points"):
        if k not in scan:
            errs.append(f"{where}.scan: missing {k!r} (or give values)")
    lo, hi = scan.get("min"), scan.get("max")
    if ("min" in scan and not _number(lo)) or ("max" in scan and not _number(hi)):
        errs.append(f"{where}.scan: min and max must be numbers")
    elif _number(lo) and _number(hi) and not hi > lo:
        errs.append(f"{where}.scan: max must be greater than min")
    if "points" in scan and not _int_in(scan["points"], 2, STEADY_MAX_POINTS):
        errs.append(f"{where}.scan.points: an integer from 2 to {STEADY_MAX_POINTS}")
    if "log" in scan and not isinstance(scan["log"], bool):
        errs.append(f"{where}.scan.log: must be true or false")
    elif scan.get("log") and _number(lo) and not lo > 0:
        errs.append(f"{where}.scan: a log scale needs min > 0")


# Partial scaling's critical population sizes (bench.capabilities.psa): each is an
# ensemble per engine, with seed blocks of its own.
PSA_MAX_POPLEVELS = 10


# The fewest trajectories an exact-SSA ensemble of a PSA job may hold: the permutation
# test's false-alarm rate is exact at any size; below this it has little power.
PSA_MIN_EXACT_REPLICATES = 20


def _validate_psa_protocol(p: Any, where: str, errs: list[str],
                           source_format: str | None = None) -> None:
    """Partial scaling (PSA) on the generated network against exact SSA: the ssa
    protocol (grid, ensemble sizes, seed) without exact moments -- PSA's law is an
    approximation -- plus the critical population sizes ``poplevels``, a strictly
    increasing list of numbers above 1 (bench.capabilities.psa), and optionally
    ``exact_replicates``, a smaller ensemble for the two exact-SSA (N_c = infinity)
    ensembles where an exact trajectory costs far more than a scaled one."""
    if not isinstance(p, dict):
        errs.append(f"{where}: must be a mapping")
        return
    if "moments" in p:
        errs.append(f"{where}: unknown key 'moments' (PSA samples an approximate law; "
                    "exact moments belong to the ssa protocol)")
    _validate_ssa_protocol({k: v for k, v in p.items()
                            if k not in ("poplevels", "moments", "exact_replicates")},
                           where, errs)
    # Fewer trajectories for the two exact-SSA ensembles, where an exact trajectory
    # costs minutes and a scaled one seconds (the N_c = infinity rows).
    if "exact_replicates" in p:
        n = p.get("replicates")
        if not _int_in(p["exact_replicates"], PSA_MIN_EXACT_REPLICATES, 10**6) or (
                _int_in(n, 1, 10**6) and p["exact_replicates"] > n):
            errs.append(f"{where}.exact_replicates: an integer from "
                        f"{PSA_MIN_EXACT_REPLICATES} to replicates")
    if "poplevels" in p:
        lv = p["poplevels"]
        if not (isinstance(lv, list) and 1 <= len(lv) <= PSA_MAX_POPLEVELS
                and all(_number(v) and 1 < v < float("inf") for v in lv)):
            errs.append(f"{where}.poplevels: a list of 1 to {PSA_MAX_POPLEVELS} numbers, "
                        "each greater than 1 (N_c)")
        elif any(b <= a for a, b in zip(lv, lv[1:])):
            errs.append(f"{where}.poplevels: strictly increasing, each N_c once")
# Network-free ensembles: the most replicates (each engine's seeds come from a block
# of 10**7, with 10**6 per later network-free step; bench.capabilities.nf).
NF_MAX_REPLICATES = 10**6


def _validate_nf_protocol(p: Any, where: str, errs: list[str],
                          source_format: str | None = None) -> None:
    """Network-free simulation (bench.capabilities.nf): the protocol BNG2.pl runs
    for the NFsim reference and every other engine replays -- ``actions``, the
    file's own action block (``own``) or a list of BNGL actions, holding
    network-free ``simulate`` steps and ``setParameter`` (bench.nfactions); the
    ensemble size per engine for correctness (``replicates``) and per timed
    repetition (``timing_replicates``); the base ``seed``; and, for a model whose
    network is finite, the ``netgen`` call that makes exact SSA on it a further
    reference. The model must be BNGL: BNG2.pl writes the BNG-XML every engine reads."""
    from . import nfactions

    if not isinstance(p, dict):
        errs.append(f"{where}: must be a mapping")
        return
    if source_format not in (None, "bngl"):
        errs.append(f"{where}: network-free simulation needs a BNGL source "
                    "(BNG2.pl writes the BNG-XML every engine reads)")
    allowed = {"actions", "replicates", "timing_replicates", "seed", "netgen"}
    for k in sorted(set(p) - allowed):
        errs.append(f"{where}: unknown key {k!r}")
    for k in ("actions", "replicates"):
        if k not in p:
            errs.append(f"{where}: missing {k!r}")
    actions = p.get("actions")
    if actions is not None and actions != "own":
        if not (isinstance(actions, str) and actions.strip()):
            errs.append(f"{where}.actions: 'own' (the file's action block) or BNGL actions")
        else:
            try:
                nfactions.protocol(actions)
            except nfactions.ActionError as exc:
                errs.append(f"{where}.actions: {exc}")
    netgen = p.get("netgen")
    if netgen is not None and not (
        isinstance(netgen, str) and netgen.strip().startswith("generate_network(")
    ):
        errs.append(f"{where}.netgen: must be a generate_network(...) call")
    if "replicates" in p and not _int_in(p["replicates"], 100, NF_MAX_REPLICATES):
        errs.append(f"{where}.replicates: an integer from 100 to {NF_MAX_REPLICATES}")
    if "timing_replicates" in p and not _int_in(p["timing_replicates"], 1, NF_MAX_REPLICATES):
        errs.append(f"{where}.timing_replicates: an integer from 1 to {NF_MAX_REPLICATES}")
    if "seed" in p and not _int_in(p["seed"], 0, 2**30):
        errs.append(f"{where}.seed: an integer from 0 to 2**30")


# The parameter conventions a sensitivity protocol may name instead of a list
# (bench.capabilities.sens.select_parameters reads the same three): every independent
# parameter (a number in the .net that reaches a rate or an initial amount), every
# rate constant (one that reaches a rate), or the problem's fitted set.
SENS_PARAMETER_CLASSES = ("independent", "rate_constants", "fitted")


def _finite(v: Any) -> bool:
    return _number(v) and v == v and abs(v) != float("inf")


def _names(v: Any, where: str, errs: list[str]) -> list[str]:
    """A non-empty list of distinct parameter names (reported into ``errs``)."""
    if not isinstance(v, list) or not v:
        errs.append(f"{where}: a non-empty list of parameter names")
        return []
    bad = [x for x in v if not (isinstance(x, str) and _PARAM_NAME_RE.match(x))]
    if bad:
        errs.append(f"{where}: not parameter names: {bad[:5]}")
    elif len(set(v)) != len(v):
        errs.append(f"{where}: a name is listed twice")
    return [x for x in v if isinstance(x, str)]


def _values(v: Any, where: str, errs: list[str], *, positive: bool = False) -> dict[str, Any]:
    """A non-empty mapping of parameter name to a (finite, or positive) number."""
    if not isinstance(v, dict) or not v:
        errs.append(f"{where}: a non-empty mapping of parameter name to number")
        return {}
    for k, x in v.items():
        if not (isinstance(k, str) and _PARAM_NAME_RE.match(k)):
            errs.append(f"{where}: {k!r} is not a parameter name")
        elif not (_positive(x) if positive else _finite(x)):
            errs.append(f"{where}.{k}: must be a {'positive' if positive else 'finite'} number")
    return v


# What a sens protocol on an SBML source (a PEtab problem, bench.capabilities.sens_sbml)
# may hold: the solves' tolerances, the sensitivity set as the PEtab tables give it
# (re-derived from them by the harness and a unit test, so a spec cannot drift from
# the problem), the finite differences' step and tolerances, how long a
# pre-equilibration may integrate, AMICI's v1.1.0 benchmark log-likelihood, a seeded
# sample for a problem too large to compare whole (``_validate_sens_sample``), and the
# N_p sweep of issue #67 (``_validate_np_sweep``).
_SENS_SBML_KEYS = {"rtol", "atol", "parameters", "fd_step", "fd_rtol", "fd_atol",
                   "preeq_max_time", "llh_reference", "max_steps", "sample", "np_sweep"}
# protocol.sens.sample: the seed, how many simulation conditions the column verdict
# reads, how many parameters of the sensitivity set the finite differences move
# (bench.capabilities.sens_sbml.sampled draws them), and which conditions the gradient
# checks cover: every one (``all``, the default) or the sampled ones (``sample``).
_SENS_SAMPLE_KEYS = {"seed", "conditions", "fd_parameters", "gradient"}
_SENS_SAMPLE_GRADIENT = ("all", "sample")


def _validate_sens_sample(s: Any, where: str, errs: list[str]) -> None:
    if not isinstance(s, dict):
        errs.append(f"{where}: must be a mapping")
        return
    for k in sorted(set(s) - _SENS_SAMPLE_KEYS):
        errs.append(f"{where}: unknown key {k!r}")
    if "seed" not in s:
        errs.append(f"{where}: missing 'seed'")
    elif not _int_in(s["seed"], 0, 2**32 - 1):
        errs.append(f"{where}.seed: an integer from 0 to 4294967295")
    if not set(s) & {"conditions", "fd_parameters"}:
        errs.append(f"{where}: samples nothing (give conditions, fd_parameters or both)")
    for k in ("conditions", "fd_parameters"):
        if k in s and not _int_in(s[k], 1, 10**6):
            errs.append(f"{where}.{k}: a positive integer")
    if "gradient" in s:
        if s["gradient"] not in _SENS_SAMPLE_GRADIENT:
            errs.append(f"{where}.gradient: one of {', '.join(_SENS_SAMPLE_GRADIENT)}")
        elif s["gradient"] == "sample" and "conditions" not in s:
            errs.append(f"{where}.gradient: 'sample' needs a sample of conditions")


# protocol.sens.np_sweep (bench.capabilities.sens_np): the seed of the parameter
# subsets, the points (numbers of parameters, increasing, none above the sensitivity
# set), and the time-course arm: how many simulation conditions, and its output grid,
# log-spaced from ``first`` to ``last`` at ``per_decade`` points a decade.
_NP_SWEEP_KEYS = {"seed", "points", "course"}
_NP_COURSE_KEYS = {"conditions", "times"}
_NP_TIMES_KEYS = {"first", "last", "per_decade"}


def _validate_np_sweep(s: Any, where: str, errs: list[str], n_set: int | None) -> None:
    if not isinstance(s, dict):
        errs.append(f"{where}: must be a mapping")
        return
    for k in sorted(set(s) - _NP_SWEEP_KEYS):
        errs.append(f"{where}: unknown key {k!r}")
    for k in sorted(_NP_SWEEP_KEYS - set(s)):
        errs.append(f"{where}: missing {k!r}")
    if "seed" in s and not _int_in(s["seed"], 0, 2**32 - 1):
        errs.append(f"{where}.seed: an integer from 0 to 4294967295")
    points = s.get("points")
    if "points" in s:
        if not (isinstance(points, list) and points
                and all(_int_in(n, 1, 10**6) for n in points)):
            errs.append(f"{where}.points: a non-empty list of positive integers")
        elif any(b <= a for a, b in zip(points, points[1:])):
            errs.append(f"{where}.points: must increase")
        elif n_set is not None and points[-1] > n_set:
            errs.append(f"{where}.points: {points[-1]} is more than the {n_set} parameters "
                        "of the sensitivity set")
    course = s.get("course")
    if "course" not in s:
        return
    if not isinstance(course, dict):
        errs.append(f"{where}.course: must be a mapping")
        return
    for k in sorted(set(course) - _NP_COURSE_KEYS):
        errs.append(f"{where}.course: unknown key {k!r}")
    if not _int_in(course.get("conditions"), 1, 10**6):
        errs.append(f"{where}.course.conditions: a positive integer")
    t = course.get("times")
    if not isinstance(t, dict) or set(t) != _NP_TIMES_KEYS:
        errs.append(f"{where}.course.times: a mapping of first, last and per_decade")
        return
    if not (_positive(t["first"]) and _positive(t["last"]) and t["last"] > t["first"]):
        errs.append(f"{where}.course.times: first and last positive, last after first")
    elif not _int_in(t["per_decade"], 1, 1000):
        errs.append(f"{where}.course.times.per_decade: a positive integer")
    else:
        steps = math.log10(t["last"] / t["first"]) * t["per_decade"]
        if abs(steps - round(steps)) > 1e-9:
            errs.append(f"{where}.course.times: last is not on the grid from first at "
                        f"{t['per_decade']} points a decade")


def _validate_sens_sbml_protocol(p: Any, where: str, errs: list[str]) -> None:
    if not isinstance(p, dict):
        errs.append(f"{where}: must be a mapping")
        return
    for k in sorted(set(p) - _SENS_SBML_KEYS):
        errs.append(f"{where}: unknown key {k!r} (a PEtab problem's conditions, times and "
                    "observables come from its tables)")
    for k in ("rtol", "atol", "parameters"):
        if k not in p:
            errs.append(f"{where}: missing {k!r}")
    for k in ("rtol", "atol", "fd_rtol", "fd_atol", "preeq_max_time"):
        if k in p and not _positive(p[k]):
            errs.append(f"{where}.{k}: must be a positive number")
    if "fd_step" in p and not (_positive(p["fd_step"]) and p["fd_step"] <= 0.1):
        errs.append(f"{where}.fd_step: a relative step in (0, 0.1]")
    for fd, k in (("fd_rtol", "rtol"), ("fd_atol", "atol")):
        if _positive(p.get(fd)) and _positive(p.get(k)) and not p[fd] <= p[k]:
            errs.append(f"{where}.{fd}: must not be looser than {k}")
    if "parameters" in p:
        _names(p["parameters"], f"{where}.parameters", errs)
    if "llh_reference" in p and not _finite(p["llh_reference"]):
        errs.append(f"{where}.llh_reference: a finite number")
    if "max_steps" in p and not _int_in(p["max_steps"], 1, 10**9):
        errs.append(f"{where}.max_steps: a positive integer")
    if "sample" in p:
        _validate_sens_sample(p["sample"], f"{where}.sample", errs)
    if "np_sweep" in p:
        n_set = len(p["parameters"]) if isinstance(p.get("parameters"), list) else None
        _validate_np_sweep(p["np_sweep"], f"{where}.np_sweep", errs, n_set)
        # The arm's conditions lie inside the verdict's sample (sens_np.course_arm draws
        # them with the sample's seed), so no more of them than the sample has.
        sample = p.get("sample") if isinstance(p.get("sample"), dict) else {}
        course = p["np_sweep"].get("course") if isinstance(p["np_sweep"], dict) else None
        k = course.get("conditions") if isinstance(course, dict) else None
        if (_int_in(k, 1, 10**6) and _int_in(sample.get("conditions"), 1, 10**6)
                and k > sample["conditions"]):
            errs.append(f"{where}.np_sweep.course.conditions: {k} is more than the "
                        f"{sample['conditions']} conditions of {where}.sample")


def _validate_sens_protocol(p: Any, where: str, errs: list[str],
                            source_format: str | None = None) -> None:
    """Forward sensitivities on the generated network (bench.capabilities.sens).

    The measured grid ``0..t_end`` in ``n_steps`` and the solves' tolerances; which
    ``parameters`` to differentiate -- a convention or a list -- with the problem's
    ``fitted`` set beside it; a scale for any parameter whose value is zero
    (``parameter_scales``); the finite differences' step and tolerances; and the
    protocol: one measured phase of ``t_end`` in ``n_steps``, or an ordered list of
    ``phases``, each of a ``duration``, measured on ``n_steps`` or not at all, with
    parameter values it ``set``s and species it ``reset``s (to a number or an
    expression of the parameters) as it starts. An SBML source is a PEtab problem,
    whose protocol is its tables (``_validate_sens_sbml_protocol``)."""
    if source_format == "sbml":
        _validate_sens_sbml_protocol(p, where, errs)
        return
    if not isinstance(p, dict):
        errs.append(f"{where}: must be a mapping")
        return
    allowed = {"netgen", "t_end", "n_steps", "rtol", "atol", "parameters", "fitted",
               "parameter_scales", "phases", "fd_step", "fd_rtol", "fd_atol"}
    for k in sorted(set(p) - allowed):
        errs.append(f"{where}: unknown key {k!r}")
    phased = "phases" in p
    for k in ("netgen", "rtol", "atol", "parameters", *(() if phased else ("t_end", "n_steps"))):
        if k not in p:
            errs.append(f"{where}: missing {k!r}")
    if phased:
        for k in ("t_end", "n_steps"):
            if k in p:
                errs.append(f"{where}.{k}: the phases give the grid (each measured phase its "
                            "own duration and n_steps)")
    netgen = p.get("netgen")
    if netgen is not None and not (
        isinstance(netgen, str) and netgen.strip().startswith("generate_network(")
    ):
        errs.append(f"{where}.netgen: must be a generate_network(...) call")
    if "t_end" in p and not _positive(p["t_end"]):
        errs.append(f"{where}.t_end: must be a positive number (the measured phase starts "
                    "at t = 0)")
    if "n_steps" in p and not _int_in(p["n_steps"], 1, 10**5):
        errs.append(f"{where}.n_steps: an integer from 1 to 100000")
    for k in ("rtol", "atol", "fd_rtol", "fd_atol"):
        if k in p and not _positive(p[k]):
            errs.append(f"{where}.{k}: must be a positive number")
    if "fd_step" in p and not (_positive(p["fd_step"]) and p["fd_step"] <= 0.1):
        errs.append(f"{where}.fd_step: a relative step in (0, 0.1]")
    # The finite differences judge the sensitivity solves, so they must be the
    # tighter of the two.
    for fd, k in (("fd_rtol", "rtol"), ("fd_atol", "atol")):
        if _positive(p.get(fd)) and _positive(p.get(k)) and not p[fd] <= p[k]:
            errs.append(f"{where}.{fd}: must not be looser than {k}")

    params = p.get("parameters")
    if params is None:
        pass
    elif isinstance(params, str):
        if params not in SENS_PARAMETER_CLASSES:
            errs.append(f"{where}.parameters: one of {', '.join(SENS_PARAMETER_CLASSES)}, "
                        "or a list of parameter names")
    elif isinstance(params, list):
        _names(params, f"{where}.parameters", errs)
    else:
        errs.append(f"{where}.parameters: one of {', '.join(SENS_PARAMETER_CLASSES)}, "
                    "or a non-empty list of parameter names")
    if "fitted" in p:
        _names(p["fitted"], f"{where}.fitted", errs)
    elif params == "fitted":
        errs.append(f"{where}.fitted: required with parameters: fitted (the problem's "
                    "fitted set)")
    if "parameter_scales" in p:
        _values(p["parameter_scales"], f"{where}.parameter_scales", errs, positive=True)

    if phased:
        _validate_sens_phases(p["phases"], f"{where}.phases", errs)


# A species as a reset names it: a BioNetGen species string, as the .net writes it.
_SPECIES_NAME_RE = re.compile(r"^\$?[A-Za-z_][^\s#]*$")
# A reset's expression: parameter names, numbers and arithmetic, no spaces or comments.
_RESET_EXPR_RE = re.compile(r"^[A-Za-z0-9_.+\-*/^()]+$")


def _validate_sens_phases(phases: Any, where: str, errs: list[str]) -> None:
    """An ordered list of finite phases, run back to back: each a ``duration``,
    ``n_steps`` when it is measured, the parameters it ``set``s and the species it
    ``reset``s as it starts. At least one is measured."""
    if not isinstance(phases, list) or not phases:
        errs.append(f"{where}: a non-empty list of phases")
        return
    measured = 0
    for i, ph in enumerate(phases):
        at = f"{where}[{i}]"
        if not isinstance(ph, dict):
            errs.append(f"{at}: a mapping (duration, n_steps, set, reset)")
            continue
        for k in sorted(set(ph) - {"duration", "n_steps", "set", "reset"}):
            errs.append(f"{at}: unknown key {k!r}"
                        + (" (a steady-state phase is not supported yet: give a duration)"
                           if k == "steady_state" else ""))
        if not _positive(ph.get("duration")):
            errs.append(f"{at}.duration: a positive time")
        if "n_steps" in ph:
            measured += 1
            if not _int_in(ph["n_steps"], 1, 10**5):
                errs.append(f"{at}.n_steps: an integer from 1 to 100000")
        if "set" in ph:
            _values(ph["set"], f"{at}.set", errs)
        reset = ph.get("reset")
        if reset is None:
            continue
        if not isinstance(reset, dict) or not reset:
            errs.append(f"{at}.reset: a non-empty mapping of species to a number or an "
                        "expression of the parameters")
            continue
        for name, v in reset.items():
            if not (isinstance(name, str) and _SPECIES_NAME_RE.match(name)):
                errs.append(f"{at}.reset: {name!r} is not a species name")
            elif not (_finite(v) or (isinstance(v, str) and _RESET_EXPR_RE.match(v))):
                errs.append(f"{at}.reset.{name}: a finite number or an expression of the "
                            "parameters")
    if not measured:
        errs.append(f"{where}: no phase is measured (give one an n_steps)")


# One validator per capability's protocol. A capability without one cannot be
# named in a spec. Each is called with the source's format (``source_format``);
# one whose capability runs on a single input format may ignore it.
PROTOCOL_VALIDATORS = {
    "ode": _validate_ode_protocol,
    "ssa": _validate_ssa_protocol,
    "steady_state": _validate_steady_protocol,
    "psa": _validate_psa_protocol,
    "nf": _validate_nf_protocol,
    "sens": _validate_sens_protocol,
}


def _validate_derived(d: Any, caps: Any, errs: list[str]) -> None:
    """A derived member's ``derived`` block: the member it is converted from
    (``from``, the problem id, and that member's ``suite`` and ``position``) and
    the ``format`` it is converted to. Only a capability that reads that format
    may be listed, so the member has no jobs that would repeat its source's."""
    if d == {}:
        return
    if not isinstance(d, dict):
        errs.append("derived: a mapping (from, suite, position, format)")
        return
    for k in sorted(set(d) - {"from", "suite", "position", "format", "conversion"}):
        errs.append(f"derived: unknown key {k!r}")
    if not isinstance(d.get("from"), str) or not _ID_RE.match(d.get("from") or ""):
        errs.append("derived.from: the id of the problem it is converted from")
    if d.get("suite") not in SUITES:
        errs.append(f"derived.suite: the source member's suite (one of {', '.join(SUITES)})")
    pos = d.get("position")
    if not isinstance(pos, int) or isinstance(pos, bool) or not 1 <= pos <= SUITE_SIZE:
        errs.append(f"derived.position: an integer from 1 to {SUITE_SIZE}")
    fmt = d.get("format")
    if fmt not in DERIVED_FORMATS:
        errs.append(f"derived.format: one of {', '.join(DERIVED_FORMATS)}")
    elif isinstance(caps, list):
        for cap in caps:
            if cap not in DERIVED_FORMATS[fmt]:
                errs.append(f"derived: capability {cap!r} does not read {fmt}")
    if "conversion" in d and not (isinstance(d["conversion"], str) and d["conversion"].strip()):
        errs.append("derived.conversion: a description of the conversion")


def validate(data: Any, path: Path | str = "<spec>") -> Problem:
    errs: list[str] = []
    if not isinstance(data, dict):
        raise SpecError(path, ["top level must be a mapping"])

    allowed = {
        "id", "layer", "title", "source", "publications", "verification",
        "capabilities", "protocol", "size", "suites", "petab", "derived",
    }
    for k in sorted(set(data) - allowed):
        errs.append(f"unknown key {k!r}")

    pid = data.get("id")
    if not isinstance(pid, str) or not _ID_RE.match(pid):
        errs.append("id: lowercase letters, digits and _.=@- only, starting with a letter or digit")
    elif Path(path).suffix in (".yaml", ".yml") and Path(path).stem != pid:
        errs.append(f"id {pid!r} must match the file name {Path(path).name!r}")

    layer = data.get("layer")
    if layer not in LAYERS:
        errs.append(f"layer: one of {', '.join(LAYERS)}")

    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        errs.append("title: required")

    source = data.get("source")
    if not isinstance(source, dict):
        errs.append("source: required mapping (repo, commit, path, sha256)")
        source = {}
    else:
        if not _REPO_RE.match(str(source.get("repo", ""))):
            errs.append("source.repo: GitHub owner/name")
        if not _SHA1_RE.match(str(source.get("commit", ""))):
            errs.append("source.commit: a full 40-character commit hash")
        spath = source.get("path")
        if not isinstance(spath, str) or not spath or spath.startswith("/") or ".." in spath:
            errs.append("source.path: a relative path inside the repository")
        if not _SHA256_RE.match(str(source.get("sha256", ""))):
            errs.append("source.sha256: 64 lowercase hex characters")
        if source.get("format") not in ("bngl", "sbml", "net"):
            errs.append("source.format: bngl, sbml or net")

    pubs = data.get("publications")
    if not isinstance(pubs, list) or not pubs:
        errs.append("publications: at least one, each with a citation")
        pubs = []
    else:
        for i, pub in enumerate(pubs):
            if not isinstance(pub, dict) or not str(pub.get("citation", "")).strip():
                errs.append(f"publications[{i}]: needs a citation")

    ver = data.get("verification")
    if not isinstance(ver, dict):
        errs.append("verification: required mapping (kind, evidence)")
        ver = {}
    else:
        kind = ver.get("kind")
        if kind == PENDING:
            if layer != "pilot":
                errs.append("verification.kind: 'pending' is allowed only in the pilot layer")
        elif kind not in VERIFICATION_KINDS:
            errs.append(f"verification.kind: one of {', '.join(VERIFICATION_KINDS)}")
        if kind == "structure" and not str(ver.get("reason", "")).strip():
            errs.append("verification: kind 'structure' needs a written reason")
        if not str(ver.get("evidence", "")).strip():
            errs.append("verification.evidence: where the evidence lives")

    caps = data.get("capabilities")
    if not isinstance(caps, list) or not caps:
        errs.append("capabilities: a non-empty list")
        caps = []
    protocol = data.get("protocol")
    if not isinstance(protocol, dict):
        errs.append("protocol: a mapping with one entry per capability")
        protocol = {}
    for cap in caps:
        if cap not in PROTOCOL_VALIDATORS:
            errs.append(f"capabilities: unknown capability {cap!r}")
        elif cap not in protocol:
            errs.append(f"protocol: missing an entry for capability {cap!r}")
        else:
            PROTOCOL_VALIDATORS[cap](protocol[cap], f"protocol.{cap}", errs,
                                     source_format=source.get("format"))
    for cap in sorted(set(protocol) - set(caps)):
        errs.append(f"protocol.{cap}: not a listed capability")

    size = data.get("size", {})
    if not isinstance(size, dict) or not all(
        isinstance(v, int) and not isinstance(v, bool) and v >= 0 for v in size.values()
    ):
        errs.append("size: a mapping of non-negative integers")
        size = {}

    petab = data.get("petab", {})
    if not isinstance(petab, dict):
        errs.append("petab: a mapping of table role to {path, sha256}")
        petab = {}
    elif petab:
        if isinstance(source, dict) and source.get("format") != "sbml":
            errs.append("petab: only an SBML source is a PEtab problem's model")
        for role in sorted(set(petab) - set(PETAB_ROLES)):
            errs.append(f"petab: unknown table {role!r} (one of {', '.join(PETAB_ROLES)})")
        for role in PETAB_REQUIRED:
            if role not in petab:
                errs.append(f"petab: missing the {role} table")
        for role, f in petab.items():
            fpath = f.get("path") if isinstance(f, dict) else None
            if not isinstance(fpath, str) or not fpath or fpath.startswith("/") or ".." in fpath:
                errs.append(f"petab.{role}.path: a relative path inside the source's repository")
            if not isinstance(f, dict) or not _SHA256_RE.match(str(f.get("sha256", ""))):
                errs.append(f"petab.{role}.sha256: 64 lowercase hex characters")
    if "sens" in (caps or []) and isinstance(source, dict) and source.get("format") == "sbml" \
            and not petab:
        errs.append("petab: an SBML sens problem is a PEtab problem (its tables are required)")

    derived = data.get("derived", {})
    _validate_derived(derived, caps, errs)

    suites = data.get("suites", {})
    if not isinstance(suites, dict):
        errs.append("suites: a mapping of suite name to position")
        suites = {}
    for name, pos in suites.items():
        if name not in SUITES:
            errs.append(f"suites: unknown suite {name!r} (one of {', '.join(SUITES)})")
            continue
        cap, formats = SUITES[name]
        if layer != "core":
            errs.append(f"suites.{name}: only a core problem may belong to a suite")
        if cap not in caps:
            errs.append(f"suites.{name}: a member must list capability {cap!r}")
        if isinstance(derived, dict) and derived.get("format"):
            if derived.get("format") not in formats:
                errs.append(f"suites.{name}: a derived member's format must be one of "
                            f"{', '.join(formats)}")
        elif isinstance(source, dict) and source.get("format") not in formats:
            errs.append(f"suites.{name}: source.format must be one of {', '.join(formats)}")
        if not isinstance(pos, int) or isinstance(pos, bool) or not 1 <= pos <= SUITE_SIZE:
            errs.append(f"suites.{name}: position must be an integer from 1 to {SUITE_SIZE}")

    if errs:
        raise SpecError(path, errs)
    return Problem(
        id=pid,
        layer=layer,
        title=title.strip(),
        source={k: str(v) for k, v in source.items()},
        publications=tuple({k: str(v) for k, v in p.items()} for p in pubs),
        verification={k: str(v) for k, v in ver.items()},
        capabilities=tuple(caps),
        protocol={k: dict(v) for k, v in protocol.items()},
        size=dict(size),
        suites=dict(suites),
        path=str(path),
        petab={k: {kk: str(vv) for kk, vv in v.items()} for k, v in petab.items()},
        derived=dict(derived) if isinstance(derived, dict) else {},
    )


def load(path: str | Path) -> Problem:
    path = Path(path)
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise SpecError(path, [f"not valid YAML: {exc}"]) from exc
    return validate(data, path)


def load_all(root: str | Path) -> list[Problem]:
    """Every spec under ``root``, sorted by id. Raises on the first invalid file
    only after collecting all of them, so one run reports every broken spec."""
    root = Path(root)
    problems: list[Problem] = []
    errors: list[SpecError] = []
    for path in sorted(root.rglob("*.yaml")):
        try:
            problems.append(load(path))
        except SpecError as exc:
            errors.append(exc)
    if errors:
        raise SpecError(root, [str(e) for e in errors])
    seen: dict[str, str] = {}
    dups = []
    for p in problems:
        if p.id in seen:
            dups.append(f"duplicate id {p.id!r}: {seen[p.id]} and {p.path}")
        seen[p.id] = p.path
    if dups:
        raise SpecError(root, dups)
    suite_errs = check_suites(problems) + check_derived(problems)
    if suite_errs:
        raise SpecError(root, suite_errs)
    return sorted(problems, key=lambda p: p.id)


def suite_members(problems: list[Problem]) -> dict[str, list[Problem]]:
    """Each suite named by ``problems``, its members in position order."""
    out: dict[str, list[Problem]] = {}
    for p in problems:
        for name in p.suites:
            out.setdefault(name, []).append(p)
    return {name: sorted(ms, key=lambda p: p.suites[name]) for name, ms in sorted(out.items())}


def check_suites(problems: list[Problem]) -> list[str]:
    """Every suite the problems name holds exactly SUITE_SIZE of them, one at
    each position 1..SUITE_SIZE (docs/DESIGN.md section 3.2)."""
    errs: list[str] = []
    for name, members in suite_members(problems).items():
        by_pos: dict[int, list[str]] = {}
        for p in members:
            by_pos.setdefault(p.suites[name], []).append(p.id)
        for pos, ids in sorted(by_pos.items()):
            if len(ids) > 1:
                errs.append(f"suite {name!r}: position {pos} is held by {', '.join(ids)}")
        missing = [i for i in range(1, SUITE_SIZE + 1) if i not in by_pos]
        if missing:
            errs.append(f"suite {name!r}: {len(members)} of {SUITE_SIZE} members; "
                        f"no member at position {', '.join(map(str, missing))}")
    return errs


def check_derived(problems: list[Problem]) -> list[str]:
    """Every derived member names a problem that holds the named position of the
    named suite, and has that problem's source and, for each capability it
    lists, that problem's protocol: a derived member is the same model run the
    same way, only read in another format."""
    by_id = {p.id: p for p in problems}
    errs: list[str] = []
    for p in problems:
        if not p.derived:
            continue
        src = by_id.get(p.derived.get("from"))
        if src is None:
            errs.append(f"{p.id}: derived from {p.derived.get('from')!r}, which no spec defines")
            continue
        if src.derived:
            errs.append(f"{p.id}: derived from {src.id}, which is itself derived")
        suite, pos = p.derived.get("suite"), p.derived.get("position")
        if src.suites.get(suite) != pos:
            errs.append(f"{p.id}: {src.id} is not member {pos} of {suite}")
        if dict(src.source) != dict(p.source):
            errs.append(f"{p.id}: its source is not {src.id}'s")
        for cap in p.capabilities:
            if src.protocol.get(cap) != p.protocol.get(cap):
                errs.append(f"{p.id}: its {cap} protocol is not {src.id}'s")
    return errs
