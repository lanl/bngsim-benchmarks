"""Publish one suite's results as a machine-readable snapshot, to be committed.

    bench publish SUITE [--out published]

writes ``published/<suite>/<label>/``, where ``label`` names the BNGsim build the
results were measured on (``bngsim-<version>-<build commit>``):

    manifest.json        what was measured, on what, with which engines and harness,
                         and the suite's members with their provenance
    correctness.csv      one row per (problem, setting, reference engine)
    timing.csv           one row per (problem, setting, engine)
    solver_stats.csv     ode and sens suites: one row per (job, engine), its integrator's
                         settings and counters
    psa.csv              psa suites: one row per (job, PSA variant), PSA's diagnostics
    README.md            the same for people, generated from the three files above
    jobs/<job id>.json   every job's full result record
    jobs/<job id>.npz    the trajectories a correctness job stored, when the suite's
                         total is at most TRAJECTORIES_LIMIT_BYTES

A snapshot is all or nothing. Every job of the suite must have a current result
(a timing judged on the node type it was measured on), so a published set never
mixes BNGsim builds or misses a model. The one exception is a timing its member's
correctness result does not let run (DIFF, EXCEPTION, BAD_TEST, TIMEOUT, ...): it is
not demanded, and the snapshot withholds it -- one timing.csv row with the reason,
no numbers and no record -- even where an earlier run left one. A suite published
before its last jobs finish (``allow_partial``, ``bench publish --allow-partial``) is
marked partial, and each job with no result yet is listed as PENDING, the same way:
one row with the reason, no numbers and no record; a stale result is still refused.
Records are scrubbed of where they ran --
host names, scheduler job ids, local paths -- and publishing refuses outright if
any of that survives the scrub, rather than leak it. The column meanings are in
docs/published_format.md.
"""

from __future__ import annotations

import csv
import datetime as dt
import getpass
import io
import json
import os
import re
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from . import attribution, specs
from .gather import (FD_SUFFIX, PENDING, SENSITIVITY, STEADY, STOCHASTIC, WITHHELD,
                     _errored_engines,
                     _presim, _presim_total, _sens_presim, _why, codegen_from, failed_check,
                     reference_agreement, refuters, timing_quantity)
from .jobs import CORRECTNESS, TIMING, Job
from .results import (_sha256, freshness_key, read_result, result_path, trajectories_path,
                      unmet_requirement)

SCHEMA = 1

# Fields that say where a job ran, not what it measured: dropped before publishing.
_DROP = (
    ("environment", "host", "hostname"),
    ("environment", "host", "slurm_job_id"),
    ("environment", "bionetgen", "bngpath"),
)

CORRECTNESS_COLUMNS = [
    "suite", "position", "problem", "setting", "job_id", "species", "reactions", "outcome",
    "agreement",
    "engine", "engine_version", "integrator", "status", "passed", "failed_check", "refuted_by",
    "max_err_over_peak", "max_rel", "n_cells", "cold_seconds", "codegen_from", "trajectories",
    "reference_trajectories", "points", "parameters", "k_fit", "error",
    "attributed_to", "attribution", "evidence", "issue", "bngsim_issue",
]
TIMING_COLUMNS = [
    "suite", "position", "problem", "setting", "species", "reactions", "outcome", "engine",
    "engine_version", "role", "quantity", "derived_from", "parameters", "k_fit", "status",
    "presim_seconds", "codegen_seconds", "codegen_from", "codegen_built_on", "load_seconds",
    "startup_seconds", "netgen_seconds", "xml_seconds",
    "backend", "linear_solver", "jacobian", "integrator", "first_solve_seconds",
    "first_solve_from", "sim_median_seconds", "sim_ci_low_seconds", "sim_ci_high_seconds",
    "rounds", "reproducible", "trajectories", "points_timed", "points", "error",
]
# The counters of solver_stats.csv, in BNGsim's names (``_common.solver_stats``; AMICI's
# are mapped onto them, ``_common.AMICI_COUNTERS``), then the adjoint's.
SOLVER_COUNTERS = [
    "n_steps", "n_rhs_evals", "n_jac_evals", "n_jac_rhs_evals", "n_jac_formations",
    "n_err_test_fails", "n_nonlin_iters", "n_nonlin_conv_fails", "n_sens_err_test_fails",
    "n_sens_nonlin_conv_fails", "n_roundoff_steps", "n_dense_blas_factorizations",
    "n_steps_backward",
    "n_rhs_evals_backward", "n_err_test_fails_backward", "n_nonlin_conv_fails_backward",
]
# The integrations to a steady state, counted apart (``steady_solver_stats``): a PEtab
# pre-equilibration, a condition measured at t = inf. BNGsim's are CVODE counters as
# above; AMICI's are its preeq/posteq steps, CVODES's and Newton's.
STEADY_COUNTERS = ["n_steps", "n_rhs_evals", "n_newton_steps"]
SOLVER_STATS_COLUMNS = [
    "suite", "position", "problem", "setting", "kind", "engine", "engine_version", "integrator",
    "linear_solver", "jacobian", "backend", "solves", *SOLVER_COUNTERS,
    "steady_solves", *(f"steady_{k}" for k in STEADY_COUNTERS), "note",
]
PSA_COLUMNS = [
    "suite", "position", "problem", "setting", "kind", "engine", "poplevel", "trajectories",
    "regime", "scaled_fraction", "crossed_fraction", "speedup_mean", "speedup_median",
    "speedup_min", "speedup_max", "mbar_max", "mbar_max_reaction", "scaled_reactions",
    "peak_population",
]
# The per-suite CSVs beside correctness.csv and timing.csv, by the capabilities whose
# snapshots have them: the integrators' counters where the capability integrates
# ODEs, PSA's diagnostics per N_c where it runs PSA.
SOLVER_STATS_CSV, PSA_CSV = "solver_stats.csv", "psa.csv"
EXTRA_CSVS = {SOLVER_STATS_CSV: ("ode", "sens"), PSA_CSV: ("psa",)}
# What a solver_stats.csv row with no counters says, by engine family: the references
# whose APIs expose none, the one whose counters the harness does not read, and every
# other engine (a record from before they were recorded).
NO_COUNTERS = {"roadrunner": "libRoadRunner exposes no solver counters",
               "copasi": "COPASI exposes no solver counters",
               "run_network": "run_network's counters are not read",
               "bng3": "BNG3's simulate action reports no solver counters"}
NOT_RECORDED = "not recorded"
# On a record from before the solves to a steady state were counted apart (#106), of a
# problem that had them, what each family's counters hold: by the problem's
# pre-equilibrations and its conditions at t = inf (``_steady_not_apart``).
STEADY_NOT_APART = {
    ("bngsim", "preeq"): "include its pre-equilibrations",
    ("bngsim", "inf"): "leave out its steady states at t = inf, but for a time course run "
                       "to one",
    ("amici", "preeq"): "leave out its pre-equilibrations",
    ("amici", "inf"): "leave out its post-equilibrations, and its solves count the t = inf "
                      "conditions"}
STEADY_RECORDED_BEFORE = "recorded before the solves to a steady state were counted apart"


# A suite's stored correctness trajectories go into its snapshot when they total at
# most this; otherwise each record says which file it stored, its size and sha256,
# and that the file is not in the snapshot (docs/published_format.md).
TRAJECTORIES_LIMIT_BYTES = 5_000_000

# The status of a reference that does not apply to the model: it was not run, and
# its row says why (the record's ``not_applicable``).
NOT_APPLICABLE = "not_applicable"


class PublishError(RuntimeError):
    """The suite cannot be published as asked; the message says why."""


# --------------------------------------------------------------------------- #
# Scrubbing
# --------------------------------------------------------------------------- #
# Where a checkout's path ends: not before a character a directory name goes on
# with (a word character, ``@``, ``+``, ``~`` or ``-``), nor before a ``.`` that
# does (``repo.bak``); a ``.`` that ends a sentence ends it.
_CHECKOUT_END = r"(?![\w@+~-]|\.[\w.-])"


def _replacements(root: Path, *more: Path) -> list[tuple[re.Pattern[str], str]]:
    """Local path prefixes and what each becomes, longest first: the repository
    (``root``) and any other checkout the results were made in (``more``) become
    ``.``, home ``~``, the job's scratch directory ``$TMPDIR``. Where a checkout's name
    goes on (``repo-c4`` beside ``repo``), the path is another directory's, so what
    is rewritten there reads ``${CHECKOUT}`` (``${CHECKOUT}-c4/...``), not ``.``: no
    occurrence of a checkout's path is left. It ends in no word character, so ``leaks``
    and ``home_paths`` still see what follows it. A checkout is looked for as it is
    named and as it resolves here, where a symlink may lead elsewhere than on the
    machine the records were made on."""
    user = re.escape(getpass.getuser())
    checkouts = sorted({s for p in (root, *more) for s in (os.path.abspath(p), str(p.resolve()))},
                       key=len, reverse=True)
    subs = [
        *(sub for c in checkouts for sub in (
            (re.compile(re.escape(c) + _CHECKOUT_END), "."),
            (re.compile(re.escape(c)), "${CHECKOUT}"))),
        (re.compile(re.escape(str(Path.home().resolve()))), "~"),
        (re.compile(re.escape(str(Path.home()))), "~"),
        (re.compile(rf"(?:/ram)?/tmp/{user}(?=/|$)"), "$TMPDIR"),
        (re.compile(r"(?:/ram)?/tmp/bench-job-[A-Za-z0-9_]+"), "$TMPDIR/bench-job"),
    ]
    return subs


def _sweep(obj: Any, subs: list[tuple[re.Pattern[str], str]]) -> Any:
    if isinstance(obj, str):
        for pat, rep in subs:
            obj = pat.sub(rep, obj)
        return obj
    if isinstance(obj, dict):
        return {k: _sweep(v, subs) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_sweep(v, subs) for v in obj]
    return obj


def scrub(rec: dict[str, Any], root: Path, *more: Path) -> dict[str, Any]:
    """A copy of ``rec`` without the fields that say where it ran, and with local
    paths rewritten relative to the repository (``.``; ``more``: other checkouts the
    results were made in, the same), home (``~``) or the job's scratch directory
    (``$TMPDIR``)."""
    rec = json.loads(json.dumps(rec, default=str))
    for path in _DROP:
        d: Any = rec
        for k in path[:-1]:
            d = d.get(k) if isinstance(d, dict) else None
        if isinstance(d, dict):
            d.pop(path[-1], None)
    return _sweep(rec, _replacements(root, *more))


def results_checkout(results_dir: Path) -> list[Path]:
    """The checkout of this repository whose ``results/`` ``results_dir`` is, when it
    is another one than the publishing checkout's (a release run's worktree): its
    paths in the records are rewritten to ``.`` too, as publishing from it would.
    Empty for any other directory."""
    parent = Path(results_dir).resolve().parent
    if Path(results_dir).name == "results" and (parent / "src" / "bench").is_dir() \
            and (parent / "problems").is_dir():
        return [parent]
    return []


# A path under home that the scrub left home-relative (``~/...``): it still says where
# the job ran, so publishing refuses it.
_HOME_RELATIVE = re.compile(r"(?<![\w$~])~/")


def home_paths(obj: Any, where: str = "") -> list[str]:
    """Every string in ``obj`` that holds a home-relative path (``~/...``)."""
    if isinstance(obj, str):
        return [f"{where}: home-relative path {obj[:120]!r}"] if _HOME_RELATIVE.search(obj) else []
    if isinstance(obj, dict):
        return [x for k, v in obj.items() for x in home_paths(v, f"{where}.{k}")]
    if isinstance(obj, list):
        return [x for i, v in enumerate(obj) for x in home_paths(v, f"{where}[{i}]")]
    return []


def forbidden_tokens(raw_records: list[dict[str, Any]], slurm_config: Path | None) -> list[str]:
    """What must never appear in a published file: the hosts and scheduler job ids
    the raw records name, this user, and the local scheduler settings."""
    tokens: set[str] = {getpass.getuser(), str(Path.home())}
    for rec in raw_records:
        host = (rec.get("environment") or {}).get("host") or {}
        for k in ("hostname", "slurm_job_id"):
            if host.get(k):
                tokens.add(str(host[k]))
    if slurm_config is not None and slurm_config.exists():
        import yaml

        data = yaml.safe_load(slurm_config.read_text(encoding="utf-8")) or {}
        if data.get("account"):
            tokens.add(str(data["account"]))
        # A partition, QOS or constraint named by a plain word ("scaling", "normal",
        # "long", "general") identifies nothing, and the same word is ordinary text in a
        # record (PSA's "scaling" method, a citation's "normal"); only a distinctive
        # name (with a digit, a hyphen or another sign, e.g. "skylake-gold") is local.
        for k in ("partition", "qos", "constraint"):
            if data.get(k) and not _PLAIN_WORD.fullmatch(str(data[k])):
                tokens.add(str(data[k]))
    return sorted(t for t in tokens if t)


_PLAIN_WORD = re.compile(r"[A-Za-z]+")


def leaks(obj: Any, tokens: list[str], where: str = "") -> list[str]:
    """Every place in ``obj`` (keys and string values) where a token appears as a
    whole word; numbers are not searched."""
    found: list[str] = []
    pats = [(t, re.compile(rf"(?<![A-Za-z0-9_]){re.escape(t)}(?![A-Za-z0-9_])")) for t in tokens]
    if isinstance(obj, str):
        found += [f"{where}: {t!r}" for t, p in pats if p.search(obj)]
    elif isinstance(obj, dict):
        for k, v in obj.items():
            found += leaks(k, tokens, f"{where}.{k} (key)")
            found += leaks(v, tokens, f"{where}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            found += leaks(v, tokens, f"{where}[{i}]")
    return found


# --------------------------------------------------------------------------- #
# Rows
# --------------------------------------------------------------------------- #
def _size(rec: dict[str, Any], problem: specs.Problem) -> tuple[Any, Any]:
    net = (rec.get("measurements") or {}).get("network") or problem.size or {}
    return net.get("species"), net.get("reactions")


def _not_applicable(rec: dict[str, Any], *, besides: set[str]) -> dict[str, str]:
    """References that do not apply to the model (run_network on an SBML model with
    no faithful network), with the reason, that have no other row."""
    return {name: str(reason) for name, reason in sorted((rec.get("not_applicable") or {}).items())
            if name not in besides}


def _get(d: Any, *path: str) -> Any:
    for k in path:
        d = d.get(k) if isinstance(d, dict) else None
    return d


def engine_config(rec: dict[str, Any], engine: str) -> dict[str, Any]:
    """The configuration a record keeps for ``engine`` (``{}`` where it keeps none):
    BNGsim's (``measurements.bngsim``, which the BNGsim gradient also runs on), a
    sensitivity configuration's (``configurations`` in a timing,
    ``configuration_configs`` in a correctness job, whose ``configurations`` are
    verdicts), a reference's (``references``), or a PSA variant's (``engines``)."""
    m = rec.get("measurements") or {}
    if engine in ("bngsim", "bngsim_gradient"):
        return m.get("bngsim") or {}
    groups = ["configuration_configs", "references", "engines"]
    if rec.get("kind") != CORRECTNESS:
        groups.insert(0, "configurations")
    for group in groups:
        cfg = (m.get(group) or {}).get(engine)
        if isinstance(cfg, dict):
            # A correctness job's bngsim_newton (steady) keeps its config inside.
            return cfg.get("config") if isinstance(cfg.get("config"), dict) else cfg
    cfg = m.get(engine)
    if isinstance(cfg, dict) and isinstance(cfg.get("config"), dict):
        return cfg["config"]
    return {}


def solver_columns(cfg: dict[str, Any], engine: str) -> dict[str, Any]:
    """An engine's integrator, linear solver, Jacobian and code-generation backend as
    its config names them, each None where it names none: ``integrator`` its
    ``integrator`` or ``method`` (or a steady-state reference's ``solver``),
    or its ``task`` (COPASI's), ``linear_solver`` its ``linear_solver``, else its
    reported solver settings' (AMICI), else run_network's ``solver`` (``dense``,
    ``sparse (-b)``)."""
    settings = cfg.get("integrator_settings") or {}
    run_network = attribution.family(engine) == "run_network"

    def text(key: str) -> str | None:
        v = cfg.get(key)
        return v if isinstance(v, str) and v else None

    return {
        # The first that names one: a COPASI steady state's ``method`` is its settings,
        # its ``task`` the method.
        "integrator": text("integrator") or text("method")
        or (None if run_network else text("solver")) or text("task")
        # AMICI's steady state names its computation mode, not an integrator.
        or text("mode"),
        "linear_solver": text("linear_solver") or settings.get("linear_solver")
        or (text("solver") if run_network else None),
        "jacobian": cfg.get("jacobian"),
        "backend": cfg.get("codegen_backend") or cfg.get("propensity_backend"),
    }


def _k_fit(rec: dict[str, Any]) -> int | None:
    """The size of a sensitivity problem's fitted parameter set: the record's
    ``parameters.k_fit``, else its job definition's ``protocol.fitted``; None where
    the problem names none."""
    m = rec.get("measurements") or {}
    k = _get(m, "parameters", "k_fit")
    if isinstance(k, int):
        return k
    fitted = _get(rec, "key_parts", "job", "definition", "protocol", "fitted")
    return len(fitted) if isinstance(fitted, list) and fitted else None


def _parameters(rec: dict[str, Any]) -> dict[str, Any]:
    """``parameters`` (N_p, the parameters differentiated) and ``k_fit`` of a
    sensitivity record; empty for any other."""
    n = _get(rec, "measurements", "parameters", "n")
    if not isinstance(n, int):
        return {}
    return {"parameters": n, "k_fit": _k_fit(rec)}


def _replicates(v: dict[str, Any] | None) -> tuple[Any, Any]:
    """BNGsim's and the reference's ensemble sizes in a stochastic verdict: its
    ``replicates`` pair (``[BNGsim, reference]``), or one count (an analytic verdict:
    BNGsim's alone)."""
    r = (v or {}).get("replicates")
    if isinstance(r, list) and len(r) == 2:
        return r[0], r[1]
    return (r, None) if isinstance(r, int) else (None, None)


def _points(rec: dict[str, Any]) -> int | None:
    """The number of points a steady-state job's protocol solves: its recorded
    ``points``, or what a timing of a subset names them out of (``timing_points.of``)."""
    m = rec.get("measurements") or {}
    of = _get(m, "timing_points", "of")
    if isinstance(of, int):
        return of
    pts = m.get("points")
    return len(pts) if isinstance(pts, list) else None


def correctness_rows(suite: str, problem: specs.Problem, rec: dict[str, Any],
                     setting: str | None = None,
                     notes: attribution.Notes | None = None,
                     job_id: str | None = None) -> list[dict]:
    """One row per reference engine: its verdict, or why it has none -- including a
    reference that does not apply to the model, so no engine is left out. ``setting``
    is the job's (a member may have a job per setting: network-free ``nf_exact`` and
    ``nf_reject``); the record's own when not given. Each row carries the version of
    its engine that ran and what the reviewed ``notes`` (published/attributions.yaml)
    say about it (``attribution.annotate``); the verdict itself is the record's."""
    verdicts = rec.get("verdicts") or {}
    refs = (rec.get("measurements") or {}).get("references") or {}
    species, reactions = _size(rec, problem)
    base = {"suite": suite, "position": problem.suites[suite], "problem": problem.id,
            "setting": setting or rec.get("setting"), "job_id": job_id or rec.get("job_id"),
            "species": species, "reactions": reactions, "outcome": rec.get("outcome"),
            "agreement": reference_agreement(rec),
            # What an attribution scoped to BNGsim versions is matched on (no column).
            "bngsim_version": attribution.bngsim_version(rec)}
    m = rec.get("measurements") or {}
    capability = specs.SUITES[suite][0]
    if capability in SENSITIVITY:
        base.update(_parameters(rec))
    if capability in STEADY:
        base["points"] = _points(rec)
    ensembles = (m.get("ensembles") or {}) if capability in STOCHASTIC else {}
    rows = []
    refuted = refuters(rec)
    for engine in sorted(set(verdicts) | _errored_engines(rec)):
        v = verdicts.get(engine)
        if v is not None:
            status = "ok" if v.get("passed") else "DIFF"
        else:
            status = _why(rec, engine)
        # A stochastic verdict's ensemble sizes; only where there is a verdict (a
        # reference that did not run compared no ensemble).
        traj, ref_traj = _replicates(v) if capability in STOCHASTIC else (None, None)
        if v is not None and ref_traj is None and ensembles:
            ref_traj = _get(ensembles, engine, "replicates")
        rows.append({**base, "engine": engine,
                     "engine_version": attribution.engine_version(rec, engine),
                     "integrator": solver_columns(engine_config(rec, engine),
                                                  engine)["integrator"],
                     "trajectories": traj, "reference_trajectories": ref_traj,
                     "status": status,
                     "passed": None if v is None else bool(v.get("passed")),
                     # Which half of the ODE gate a DIFF failed (vendored, species, both).
                     "failed_check": None if v is None else failed_check(v),
                     # The references whose agreement with BNGsim refutes this one's
                     # disagreement: the status stays DIFF, the raw verdict.
                     "refuted_by": " ".join(refuted.get(engine) or []) or None,
                     "max_err_over_peak": (v or {}).get("max_err_over_peak"),
                     "max_rel": (v or {}).get("max_rel"),
                     "n_cells": (v or {}).get("n_cells"),
                     "cold_seconds": (refs.get(engine) or {}).get("cold_seconds"),
                     # Whether that cold build compiled or imported a stored build.
                     "codegen_from": codegen_from(refs.get(engine)).get("codegen_from"),
                     "error": rec.get(f"{engine}_error")})
    for engine, reason in _not_applicable(rec, besides={r["engine"] for r in rows}).items():
        rows.append({**base, "engine": engine,
                     "engine_version": attribution.engine_version(rec, engine),
                     "status": NOT_APPLICABLE, "error": reason})
    if not rows:  # the job failed before any engine ran
        rows.append({**base, "engine": None, "status": rec.get("outcome"),
                     "error": rec.get("error") or rec.get("bngsim_error")})
    notes = notes or attribution.Notes()
    return attribution.sole_evidence(notes, [attribution.annotate(notes, r) for r in rows])


def _quantity(capability: str, engine: str) -> str:
    """``timing_quantity``, refusing a sensitivity engine it does not know: a new one
    must say what it computes before it is published beside the others."""
    q = timing_quantity(capability, engine)
    if q is None:
        raise PublishError(f"no quantity for the {capability} engine {engine!r}: add it to "
                           "bench.gather.SENS_QUANTITIES")
    return q


def _fd_rows(base: dict, m: dict[str, Any], timed: list[dict]) -> list[dict]:
    """A central finite-difference gradient's cost, one row per timed plain solve that
    ``fd_baselines`` derives one from: 2N of its solves, N the parameters. Computed,
    not measured (``derived_from`` names the plain solve; the interval is its interval
    scaled by 2N); its pre-sim is the plain solve's, paid once."""
    by_engine = {r["engine"]: r for r in timed}
    rows = []
    for plain, b in sorted((m.get("fd_baselines") or {}).items()):
        src = by_engine.get(plain)
        n = (b or {}).get("parameters")
        if src is None or not isinstance(n, int) or n < 1:
            continue

        def scaled(x: Any, k: int = 2 * n) -> Any:
            return None if x is None else k * x

        engine, at, nc = plain.partition("@")
        name = f"{engine}{FD_SUFFIX}{at}{nc}"
        rows.append({**base, "engine": name, "engine_version": src.get("engine_version"),
                     "role": (f"computed, not measured: central differences, 2N plain solves "
                              f"by {plain} (N, the parameters)"
                              + (f"; {src['role']}" if src.get("role") else "")),
                     "quantity": _quantity(base["capability"], name), "derived_from": plain,
                     "parameters": n, "status": "timed",
                     **{k: src.get(k) for k in ("presim_seconds", "codegen_seconds",
                                                "load_seconds", "netgen_seconds",
                                                "xml_seconds", "backend", "linear_solver",
                                                "jacobian", "integrator", "rounds",
                                                "reproducible")},
                     "sim_median_seconds": b.get("central_seconds"),
                     "sim_ci_low_seconds": scaled(src.get("sim_ci_low_seconds")),
                     "sim_ci_high_seconds": scaled(src.get("sim_ci_high_seconds")),
                     # The same 2N plain solves, including the first one, so a
                     # one-shot cost can be derived beside the warm gradient.
                     "first_solve_seconds": scaled(src.get("first_solve_seconds")),
                     "first_solve_from": ("derived" if src.get("first_solve_seconds")
                                          is not None else None),
                     "error": None})
    return rows


def timing_rows(suite: str, problem: specs.Problem, rec: dict[str, Any],
                setting: str | None = None) -> list[dict]:
    """One row per engine: what it computed (``quantity``), its one-time pre-sim cost
    and per-solve time, or why it was not timed; for a sensitivity timing, also the
    central finite-difference gradient each plain solve gives (``_fd_rows``).
    ``setting`` as in ``correctness_rows``."""
    m = rec.get("measurements") or {}
    times = m.get("times") or {}
    capability = specs.SUITES[suite][0]
    presim = _sens_presim(m) if capability in SENSITIVITY else _presim(m)
    repro = m.get("reproducibility") or {}
    rounds = (m.get("repetitions") or {}).get("rounds")
    species, reactions = _size(rec, problem)
    base = {"suite": suite, "position": problem.suites[suite], "problem": problem.id,
            "setting": setting or rec.get("setting"),
            "species": species, "reactions": reactions, "outcome": rec.get("outcome")}
    if capability in SENSITIVITY:
        base.update(_parameters(rec))
    # What every timed repetition holds: a stochastic timing's ensemble of
    # ``timing_replicates`` trajectories per engine; a steady-state timing's points,
    # of the protocol's.
    unit: dict[str, Any] = {}
    if capability in STOCHASTIC:
        unit["trajectories"] = m.get("timing_replicates")
    if capability in STEADY:
        unit["points_timed"] = m.get("n_points")
        unit["points"] = _points(rec) if _points(rec) is not None else m.get("n_points")
    first = m.get("first_solve") or {}
    roles = m.get("engine_roles") or {}
    rows = []
    for engine, t in times.items():
        p = presim.get(engine) or {}
        solver = solver_columns(engine_config(rec, engine), engine)
        rows.append({**base, "engine": engine,
                     "engine_version": attribution.engine_version(rec, engine),
                     "role": p.get("role"),
                     "quantity": _quantity(capability, engine), "status": "timed",
                     "linear_solver": solver["linear_solver"], "jacobian": solver["jacobian"],
                     "integrator": solver["integrator"],
                     "first_solve_seconds": (first.get(engine) or {}).get("seconds"),
                     "first_solve_from": _first_solve_from(first.get(engine),
                                                           roles.get(engine)),
                     **unit,
                     # The engine's own code generation + load; the shared input
                     # step (netgen, network-free xml) beside it, in no engine's.
                     "presim_seconds": _presim_total(p),
                     "codegen_seconds": p.get("codegen_seconds"),
                     # The compile in this job, or a stored build's (and its CPU).
                     "codegen_from": p.get("codegen_from"),
                     "codegen_built_on": p.get("codegen_built_on"),
                     "load_seconds": p.get("load_seconds"),
                     # An engine in a process of its own: starting it, in no other cost.
                     "startup_seconds": p.get("startup_seconds"),
                     "netgen_seconds": p.get("netgen_seconds"),
                     "xml_seconds": p.get("xml_seconds"),
                     # The pre-sim's, else the engine's own config's (a PSA variant's).
                     "backend": p.get("backend") or solver["backend"],
                     "sim_median_seconds": t.get("median_seconds"),
                     "sim_ci_low_seconds": t.get("ci_low"),
                     "sim_ci_high_seconds": t.get("ci_high"), "rounds": rounds,
                     "reproducible": (repro.get(engine) or {}).get("passed"),
                     "error": None})
    rows += _fd_rows({**base, "capability": capability}, m, rows)
    for row in rows:
        row.pop("capability", None)
    for engine in sorted(_errored_engines(rec) - set(times)):
        rows.append({**base, "engine": engine,
                     "engine_version": attribution.engine_version(rec, engine),
                     "quantity": _quantity(capability, engine),
                     "status": _why(rec, engine), "error": rec.get(f"{engine}_error")})
    for engine, reason in _not_applicable(rec, besides={r["engine"] for r in rows}).items():
        rows.append({**base, "engine": engine,
                     "engine_version": attribution.engine_version(rec, engine),
                     "quantity": _quantity(capability, engine),
                     "status": NOT_APPLICABLE, "error": reason})
    if not rows:
        rows.append({**base, "engine": None, "status": rec.get("outcome"),
                     "error": rec.get("error") or rec.get("bngsim_error")})
    return rows


def withheld_timing_row(suite: str, problem: specs.Problem, correctness: dict[str, Any],
                        reason: str, setting: str | None = None) -> dict:
    """The one row of a timing the snapshot withholds: the member, its setting and
    size, outcome WITHHELD, status ``withheld`` and the reason (e.g. ``correctness
    DIFF``) in ``error``; no engine, no numbers."""
    species, reactions = _size(correctness, problem)
    return {"suite": suite, "position": problem.suites[suite], "problem": problem.id,
            "setting": setting or correctness.get("setting"), "species": species,
            "reactions": reactions, "outcome": WITHHELD,
            "engine": None, "status": "withheld", "error": reason}


# Why a partial snapshot's job has no row of numbers (``pending_row``).
NO_RESULT_YET = "no result yet when this snapshot was published"


def pending_row(suite: str, problem: specs.Problem, setting: str | None, job_id: str,
                reason: str = NO_RESULT_YET) -> dict:
    """The one row of a job a partial snapshot lists with no result: the member, its
    setting, the job and the member's size (from its spec), outcome PENDING, status
    ``pending`` and the reason in ``error``; no engine, no numbers. The same in
    correctness.csv and timing.csv."""
    species, reactions = _size({}, problem)
    return {"suite": suite, "position": problem.suites[suite], "problem": problem.id,
            "setting": setting, "job_id": job_id, "species": species, "reactions": reactions,
            "outcome": PENDING, "engine": None, "status": "pending", "error": reason}


def _job_base(suite: str, problem: specs.Problem, rec: dict[str, Any],
              setting: str | None, kind: str) -> dict[str, Any]:
    return {"suite": suite, "position": problem.suites[suite], "problem": problem.id,
            "setting": setting or rec.get("setting"), "kind": kind}


def _stats_engines(rec: dict[str, Any]) -> list[str]:
    """The engines a job ran that have a config: BNGsim, each sensitivity
    configuration, each reference (``engine_config``), in that order."""
    m = rec.get("measurements") or {}
    names = ["bngsim"] if isinstance(m.get("bngsim"), dict) else []
    groups = ["configuration_configs", "references"]
    if rec.get("kind") != CORRECTNESS:
        groups.insert(0, "configurations")
    for group in groups:
        for name, cfg in sorted((m.get(group) or {}).items()):
            if isinstance(cfg, dict) and name not in names:
                names.append(name)
    return names


# ``_common.first_solves``'s sources: a record from before it named every fresh-process
# engine's source so (#106) calls run_network's trial on an SBML model AFTER_BUILD.
AFTER_BUILD, FRESH_SUBPROCESS = "after build", "fresh subprocess"


def _first_solve_from(first: dict[str, Any] | None, role: str | None) -> str | None:
    """Where an engine's first solve came from (``first_solve_from``): as recorded,
    except that an engine timed as a fresh subprocess is ``fresh subprocess`` whatever
    an older record calls its explicitly timed trial."""
    source = (first or {}).get("source")
    if source == AFTER_BUILD and str(role or "").startswith(FRESH_SUBPROCESS):
        return FRESH_SUBPROCESS
    return source


def solver_stats_rows(suite: str, problem: specs.Problem, rec: dict[str, Any],
                      setting: str | None = None, kind: str | None = None) -> list[dict]:
    """One row per engine of a job that has a config (``_stats_engines``): its
    integrator, linear solver, Jacobian and backend, and the integrator's counters
    over the job's last solve of it (``solves`` of them summed: a protocol's phases, a
    PEtab problem's conditions), in BNGsim's names. An engine with no counters says
    why in ``note``: its API exposes none, the harness does not read them
    (``NO_COUNTERS``), or its record predates them (``NOT_RECORDED``). A record from
    before every phase was counted holds BNGsim's five counters of its last measured
    phase: ``solves`` is empty there, and the note says so."""
    kind = kind or rec.get("kind")
    base = _job_base(suite, problem, rec, setting, kind)
    rows = []
    for engine in _stats_engines(rec):
        cfg = engine_config(rec, engine)
        stats = cfg.get("solver_stats") if isinstance(cfg.get("solver_stats"), dict) else None
        row = {**base, "engine": engine,
               "engine_version": attribution.engine_version(rec, engine),
               **solver_columns(cfg, engine)}
        if stats:
            row.update({k: stats.get(k) for k in SOLVER_COUNTERS if k in stats})
            row["solves"] = stats.get("solves")
            if stats.get("solves") is None:
                row["note"] = "the last measured phase only (recorded before every phase was)"
            elif "steady_solver_stats" not in cfg:
                row["note"] = _steady_not_apart(rec, attribution.family(engine))
        else:
            row["note"] = NO_COUNTERS.get(attribution.family(engine), NOT_RECORDED)
        steady = cfg.get("steady_solver_stats")
        if isinstance(steady, dict):
            row["steady_solves"] = steady.get("solves")
            row.update({f"steady_{k}": steady.get(k) for k in STEADY_COUNTERS if k in steady})
        rows.append(row)
    return rows


def _steady_not_apart(rec: dict[str, Any], family: str) -> str | None:
    """On a record from before the solves to a steady state were counted apart, what a
    BNGsim or AMICI row's counters hold, by what the problem has (BNGsim-independent:
    its PEtab pre-equilibrations, ``measurements.petab``, and its conditions at
    t = inf, ``measurements.steady_state_conditions``); None where it has neither."""
    m = rec.get("measurements") or {}
    kinds = [k for k, n in (("preeq", (m.get("petab") or {}).get("with_preequilibration")),
                            ("inf", m.get("steady_state_conditions"))) if n]
    parts = [STEADY_NOT_APART[(family, k)] for k in kinds if (family, k) in STEADY_NOT_APART]
    if not parts:
        return None
    return f"its counters {' and '.join(parts)} ({STEADY_RECORDED_BEFORE})"


def psa_rows(suite: str, problem: specs.Problem, rec: dict[str, Any],
             setting: str | None = None, kind: str | None = None) -> list[dict]:
    """One row per BNGsim PSA variant (``bngsim@nc=N``) of a job: the diagnostics its
    run reported (``psa``, ``psa.psa_summary``: the regime, the share of trajectories
    that scaled and that crossed the activation threshold, bngsim's event-rate
    ``speedup`` over them, the largest mean firing multiplicity and its reaction),
    from a correctness job's ``engines`` (else its ``psa.accuracy``) or a timing's
    ``references``."""
    kind = kind or rec.get("kind")
    m = rec.get("measurements") or {}
    base = _job_base(suite, problem, rec, setting, kind)
    found: dict[str, tuple[Any, dict[str, Any]]] = {}
    for group in ("engines", "references"):
        for name, cfg in (m.get(group) or {}).items():
            if isinstance(cfg, dict) and isinstance(cfg.get("psa"), dict):
                found.setdefault(name, (cfg.get("poplevel"), cfg["psa"]))
    for nc, acc in ((m.get("psa") or {}).get("accuracy") or {}).items():
        d = (acc or {}).get("bngsim_psa")
        name = f"bngsim@{nc}"
        if isinstance(d, dict) and name not in found:
            found[name] = ((acc or {}).get("poplevel"), d)
    rows = []
    for name in sorted(found, key=lambda n: (float(found[n][0] or 0), n)):
        poplevel, d = found[name]
        speed = d.get("speedup") or {}
        mbar = d.get("mbar_max") or {}
        scaled = d.get("scaled_reactions")
        rows.append({**base, "engine": name, "poplevel": poplevel,
                     "trajectories": d.get("trajectories"), "regime": d.get("regime"),
                     "scaled_fraction": d.get("scaled_fraction"),
                     "crossed_fraction": d.get("crossed_fraction"),
                     **{f"speedup_{k}": speed.get(k) for k in ("mean", "median", "min", "max")},
                     "mbar_max": mbar.get("value"), "mbar_max_reaction": mbar.get("reaction"),
                     "scaled_reactions": (" ".join(map(str, scaled))
                                          if isinstance(scaled, list) else scaled),
                     "peak_population": d.get("peak_population")})
    return rows


# Each extra CSV's columns and the function giving one job's rows of it.
EXTRA_TABLES = {SOLVER_STATS_CSV: (SOLVER_STATS_COLUMNS, solver_stats_rows),
                PSA_CSV: (PSA_COLUMNS, psa_rows)}


def extra_csvs(capability: str) -> list[str]:
    """The extra CSVs a snapshot of ``capability`` has (``EXTRA_CSVS``)."""
    return [name for name, caps in EXTRA_CSVS.items() if capability in caps]


def csv_text(columns: list[str], rows: list[dict]) -> str:
    """The CSV a snapshot commits for ``rows``: every column, empty for None."""
    fh = io.StringIO()
    w = csv.DictWriter(fh, fieldnames=columns, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    for row in rows:
        w.writerow({c: ("" if row.get(c) is None else row.get(c)) for c in columns})
    return fh.getvalue()


def _write_csv(path: Path, columns: list[str], rows: list[dict]) -> None:
    path.write_text(csv_text(columns, rows), encoding="utf-8", newline="")


def replace_older(dest: Path) -> list[Path]:
    """Remove every other snapshot beside ``dest``, the one just written.

    published/ holds one snapshot per suite, sweep, standard and study: the
    results of one bngsim release, not a history of them. A superseded snapshot
    stays in git history; nothing on the results page reads it. Returns the
    directories removed.
    """
    dest = Path(dest).resolve()
    removed = []
    for sibling in sorted(dest.parent.glob("bngsim-*")):
        if sibling.is_dir() and sibling.resolve() != dest:
            shutil.rmtree(sibling)
            removed.append(sibling)
    return removed


def attributed_diff(suite: str, problem: Any, rec: dict[str, Any] | None,
                    setting: str | None, notes: attribution.Notes) -> bool:
    """Whether ``rec``, a correctness result, is a DIFF every disagreement of which
    the reviewed ``notes`` attribute to the reference: BNGsim is counted correct there
    (``summary.bngsim_result``), so its timing is not withheld."""
    if not rec or rec.get("outcome") != "DIFF":
        return False
    from .summary import bngsim_result

    rows = correctness_rows(suite, problem, rec, setting, notes)
    return bngsim_result(rows, [specs.SUITES[suite][0]]) == ("correct", "attributed")


def _attributed_suites(job: Job, notes: attribution.Notes) -> list[str]:
    """The suites of ``job``'s capability where ``notes`` attribute a disagreement on
    its problem."""
    return sorted({d.suite for d in notes.diffs if d.problem == job.problem
                   and specs.SUITES.get(d.suite, ("",))[0] == job.capability})


def attributed_job(job: Job, rec: dict[str, Any] | None, notes: attribution.Notes) -> bool:
    """Whether ``rec``, the result of the correctness job ``job``, is a DIFF every
    disagreement of which ``notes`` attribute, in a suite of its capability: BNGsim is
    counted correct there, so its timing may run (``results.unmet_requirement``)."""
    return any(attributed_diff(suite, _Member(job.problem, {suite: 0}, None), rec,
                               job.setting, notes)
               for suite in _attributed_suites(job, notes))


def blamed_references(job: Job, rec: dict[str, Any] | None,
                      notes: attribution.Notes) -> set[str]:
    """The references whose disagreement in ``rec`` (``job``'s correctness result, or
    that of the timing job ``job`` requires) ``notes`` put on the reference."""
    if not rec:
        return set()
    out: set[str] = set()
    for suite in _attributed_suites(job, notes):
        for r in correctness_rows(suite, _Member(job.problem, {suite: 0}, None), rec,
                                  job.setting, notes):
            if r.get("attributed_to") == "reference":
                out.add(r["engine"])
    return out


@dataclass(frozen=True)
class _Member:
    """A member as its snapshot's manifest records it: what the row functions read of
    a ``specs.Problem``."""
    id: str
    suites: dict[str, int]
    size: dict[str, Any] | None


def snapshot_tables(path: Path) -> tuple[list[dict], list[dict]]:
    """The rows of a snapshot's correctness.csv and timing.csv, rebuilt from its own
    manifest.json and job records, in the order ``publish`` writes them. Its CSVs are
    a function of the snapshot alone, as its README is, so a change to the rows
    reaches every committed snapshot without a rerun (``bench publish --index``)."""
    path = Path(path)
    manifest = json.loads((path / "manifest.json").read_text(encoding="utf-8"))
    notes = attribution.load(path.parent.parent)
    suite = manifest["suite"]
    members = {m["problem"]: _Member(m["problem"], {suite: m["position"]}, m.get("size"))
               for m in manifest.get("members") or []}
    corr_rows: list[dict] = []
    time_rows: list[dict] = []
    for entry in manifest.get("jobs") or []:
        parts = entry["job_id"].split("/")
        problem, setting = members[entry["problem"]], parts[3]
        if entry.get("outcome") == PENDING:
            row = pending_row(suite, problem, setting, entry["job_id"],
                              entry.get("pending") or NO_RESULT_YET)
            (corr_rows if entry["kind"] == CORRECTNESS else time_rows).append(row)
            continue
        if entry.get("withheld"):
            # A snapshot committed before the entry named its requirement: the job's
            # own id with the correctness kind, as every timing then required.
            requires = entry.get("requires") or "/".join([*parts[:-1], CORRECTNESS])
            rec = json.loads((path / "jobs" / f"{requires}.json").read_text(encoding="utf-8"))
            time_rows.append(withheld_timing_row(suite, problem, rec, entry["withheld"],
                                                 setting))
            continue
        rec = json.loads((path / entry["file"]).read_text(encoding="utf-8"))
        if entry["kind"] == CORRECTNESS:
            corr_rows += correctness_rows(suite, problem, rec, setting, notes, entry["job_id"])
        else:
            time_rows += timing_rows(suite, problem, rec, setting)

    def kept(row: dict) -> bool:
        return attribution.family(row.get("engine")) not in attribution.RETIRED

    return [r for r in corr_rows if kept(r)], [r for r in time_rows if kept(r)]


def snapshot_extra_tables(path: Path) -> dict[str, list[dict]]:
    """The rows of each extra CSV a snapshot's capability has (``extra_csvs``),
    rebuilt from its own manifest.json and job records as ``snapshot_tables`` does,
    so a snapshot published before the CSV existed gets it too, filled from what its
    records hold."""
    path = Path(path)
    manifest = json.loads((path / "manifest.json").read_text(encoding="utf-8"))
    suite = manifest["suite"]
    names = extra_csvs(specs.SUITES[suite][0]) if suite in specs.SUITES else []
    members = {m["problem"]: _Member(m["problem"], {suite: m["position"]}, m.get("size"))
               for m in manifest.get("members") or []}
    out: dict[str, list[dict]] = {name: [] for name in names}
    for entry in manifest.get("jobs") or []:
        if entry.get("withheld") or entry.get("outcome") == PENDING or not names:
            continue
        rec = json.loads((path / entry["file"]).read_text(encoding="utf-8"))
        problem, setting = members[entry["problem"]], entry["job_id"].split("/")[3]
        for name in names:
            out[name] += EXTRA_TABLES[name][1](suite, problem, rec, setting, entry["kind"])
    return out


# --------------------------------------------------------------------------- #
# Publish
# --------------------------------------------------------------------------- #
# Engines every manifest names, from each record's environment.
ENGINES = ("bionetgen", "roadrunner", "copasi", "amici")
# Engines a manifest names only where the suite uses them, after ENGINES.
USED_ENGINES = ("nfsim", "bng3", "catalyst", "scipy", "antimony", "petab")


def _used_engines(rec: dict[str, Any]) -> dict[str, Any]:
    """The USED_ENGINES one record's job used, with the version it ran: NFsim (the
    binary BioNetGen bundles), BNG3, Catalyst.jl and SciPy where the job's engines name them,
    Antimony where its input was converted with it, PEtab where its definition keys on
    it."""
    parts = str(rec.get("job_id") or "").split("/")
    named = set(parts[2].split("-")) if len(parts) > 2 else set()
    definition = ((rec.get("key_parts") or {}).get("job") or {}).get("definition") or {}
    refs = definition.get("reference_versions") or {}
    environment = rec.get("environment") or {}
    out: dict[str, Any] = {}
    if "nfsim" in named:
        out["nfsim"] = (environment.get("nfsim") or {}).get("version")
    if "bng3" in named:
        out["bng3"] = (environment.get("bng3") or {}).get("version")
    if "catalyst" in named:
        out["catalyst"] = (environment.get("catalyst") or {}).get("version")
    if any(attribution.family(n) == "scipy" for n in named):
        out["scipy"] = (environment.get("scipy") or {}).get("version")
    conversion = definition.get("input")
    if isinstance(conversion, dict) and "antimony" in conversion:
        out["antimony"] = conversion["antimony"]
    if "petab" in refs:
        out["petab"] = refs["petab"]
    return out


def _engine_version(rec: dict[str, Any], name: str) -> Any:
    """The version a record's environment names engine ``name`` by: its ``label``
    where it has one (AMICI built from git, which reports the release's version:
    ``env.amici_identity``), else its ``version``."""
    e = (rec.get("environment") or {}).get(name)
    if not isinstance(e, dict):
        return None
    return e["label"] if "label" in e else e.get("version")


def engine_versions(records: list[dict[str, Any]]) -> dict[str, list[Any]]:
    """The manifest's ``engines``: each engine's versions across the records, for
    ENGINES always and for USED_ENGINES where a record's job used one."""
    out: dict[str, list[Any]] = {}
    for name in ENGINES:
        versions = out.setdefault(name, [])
        for rec in records:
            v = _engine_version(rec, name)
            if v is not None and v not in versions:
                versions.append(v)
    used: dict[str, list[Any]] = {}
    for rec in records:
        for name, version in _used_engines(rec).items():
            versions = used.setdefault(name, [])
            if version is not None and version not in versions:
                versions.append(version)
    out.update({name: used[name] for name in USED_ENGINES if name in used})
    return out


def _distinct(records: list[dict[str, Any]], *path: str) -> list[Any]:
    out: list[Any] = []
    for rec in records:
        d: Any = rec
        for k in path:
            d = d.get(k) if isinstance(d, dict) else None
        if d is not None and d not in out:
            out.append(d)
    return out


def build_features(records: list[dict[str, Any]]) -> dict[str, Any]:
    """The manifest's record of what the bngsim wheel was built with, from the
    records' environments (``env.bngsim_build_features``): ``features`` (each optional
    feature and whether the wheel has it) and ``codegen_compiler`` (the C compiler its
    code generation used), each as one value where every record agrees, else the
    list of the distinct ones; left out where no record holds it (a record from
    before they were recorded)."""
    out: dict[str, Any] = {}
    for key in ("features", "codegen_compiler"):
        values = _distinct(records, "environment", "bngsim", key)
        if values:
            out[key] = values[0] if len(values) == 1 else values
    return out


def publish(
    suite: str,
    problems: list[specs.Problem],
    jobs: list[Job],
    results_dir: Path,
    out_dir: Path,
    fingerprints: dict[str, dict[str, Any]],
    *,
    root: Path,
    slurm_config: Path | None = None,
    now: dt.datetime | None = None,
    allow_partial: bool = False,
) -> Path:
    """Write the snapshot for ``suite`` and return its directory. With
    ``allow_partial``, a job with no result yet does not refuse it: the snapshot is
    marked partial and lists the job as PENDING (a stale result still refuses it)."""
    members = specs.suite_members(problems).get(suite)
    if not members:
        raise PublishError(f"no suite {suite!r}; known: {', '.join(specs.suite_members(problems))}")
    member_ids = {p.id for p in members}
    # The suite's capability only: a member may also sit in a suite of another.
    capability = specs.SUITES[suite][0]
    suite_jobs = [j for j in jobs if j.problem in member_ids and j.capability == capability]
    by_problem = {p.id: p for p in members}

    # A timing whose member's current correctness result blocks it is withheld: not
    # demanded, not read, not shipped. (One whose correctness result is missing or
    # stale is not withheld: the correctness job makes the snapshot incomplete.) The
    # exception is a DIFF every disagreement of which is attributed to the reference
    # (published/attributions.yaml): BNGsim is counted correct there, so its timing is
    # shown where a current one exists, and withheld, saying so, where none does.
    by_id = {j.id: j for j in jobs}
    notes = attribution.load(out_dir)
    withheld: dict[str, str] = {}
    beside_attributed: set[str] = set()
    for job in suite_jobs:
        unmet = (unmet_requirement(job, results_dir, fingerprints, by_id)
                 if job.kind == TIMING else None)
        if unmet is None or unmet[0] != "blocked":
            continue
        req = by_id[job.requires]
        if attributed_diff(suite, by_problem[job.problem], read_result(results_dir, req),
                           req.setting, notes):
            if read_result(results_dir, job) is not None:
                beside_attributed.add(job.id)
                continue
            withheld[job.id] = f"{unmet[1]}, attributed to the reference; no timing was run"
        else:
            withheld[job.id] = unmet[1]

    raw: dict[str, dict[str, Any]] = {}
    missing: list[str] = []
    pending: set[str] = set()
    for job in suite_jobs:
        if job.id in withheld:
            continue
        rec = read_result(results_dir, job)
        if rec is None and allow_partial:
            pending.add(job.id)
        elif rec is None:
            missing.append(f"{job.id}: no result")
        else:
            raw[job.id] = rec
    # A timing is shown only beside its member's correctness result: while that is
    # pending, so is the timing, whatever an earlier run left.
    for job in suite_jobs:
        if job.kind == TIMING and job.requires in pending:
            raw.pop(job.id, None)
            pending.add(job.id)
    # A timing is current on the node type it was measured on: judge it there.
    # (A timing beside an attributed DIFF is not demanded, so it does not decide it.)
    node_types = sorted({r.get("environment", {}).get("node_type") for j, r in raw.items()
                         if r.get("kind") == TIMING and j not in beside_attributed} - {None})
    if len(node_types) > 1:
        raise PublishError("timing results come from more than one node type: "
                           + "; ".join(node_types))
    fps = dict(fingerprints)
    if node_types:
        fps[TIMING] = {**fps[TIMING], "node_type": node_types[0]}
    for job in suite_jobs:
        rec = raw.get(job.id)
        if rec is not None and rec.get("key") != freshness_key(job, fps[job.kind]):
            if job.id in beside_attributed:  # not demanded: withheld, saying why
                raw.pop(job.id)
                withheld[job.id] = ("correctness DIFF, attributed to the reference; its "
                                    "timing is not current")
                continue
            missing.append(f"{job.id}: result is stale")
    if missing:
        raise PublishError(f"suite {suite!r} is not complete and current:\n  "
                           + "\n  ".join(missing))
    if not raw:
        raise PublishError(f"suite {suite!r} has no result to publish")

    # Stored trajectories: in the snapshot when the suite's total is small enough,
    # each checked against the sha256 its record names; otherwise named, not shipped.
    stored = {j.id: raw[j.id]["trajectories"] for j in suite_jobs if j.id in raw
              and isinstance(raw[j.id].get("trajectories"), dict)
              and raw[j.id]["trajectories"].get("file")}
    total = sum(int(meta.get("bytes") or 0) for meta in stored.values())
    ship = bool(stored) and total <= TRAJECTORIES_LIMIT_BYTES
    sources: dict[str, Path] = {}
    if ship:
        bad = []
        for job in suite_jobs:
            if job.id not in stored:
                continue
            src = trajectories_path(results_dir, job)
            if not src.exists():
                bad.append(f"{job.id}: {src.name} is missing")
            elif _sha256(src) != stored[job.id].get("sha256"):
                bad.append(f"{job.id}: {src.name} is not the file its record names")
            sources[job.id] = src
        if bad:
            raise PublishError("stored trajectories do not match their records:\n  "
                               + "\n  ".join(bad))

    records = list(raw.values())
    builds = _distinct(records, "environment", "bngsim")
    bngsim = {"version": builds[0].get("version"), "build_commit": builds[0].get("build_commit")}
    label = f"bngsim-{bngsim['version']}-{(bngsim['build_commit'] or 'unknown')[:12]}"
    dest = out_dir / suite / label

    tokens = forbidden_tokens(records, slurm_config)
    made_in = results_checkout(results_dir)
    scrubbed = {jid: scrub(rec, root, *made_in) for jid, rec in raw.items()}
    for jid in stored:
        meta = scrubbed[jid]["trajectories"]
        meta["in_snapshot"] = ship
        if not ship:
            meta["note"] = (f"not in this snapshot: the suite's stored trajectories total "
                            f"{total} bytes, over the {TRAJECTORIES_LIMIT_BYTES}-byte limit; "
                            "bytes and sha256 identify the file")
    found: list[str] = []
    for jid, rec in scrubbed.items():
        found += leaks(rec, tokens, jid) + home_paths(rec, jid)

    corr_rows: list[dict] = []
    time_rows: list[dict] = []
    extras = extra_csvs(capability)
    extra_rows: dict[str, list[dict]] = {name: [] for name in extras}
    job_entries = []
    for job in sorted(suite_jobs, key=lambda j: (by_problem[j.problem].suites[suite], j.kind)):
        p = by_problem[job.problem]
        if job.id in pending:
            row = pending_row(suite, p, job.setting, job.id)
            (corr_rows if job.kind == CORRECTNESS else time_rows).append(row)
            job_entries.append({"job_id": job.id, "problem": job.problem, "kind": job.kind,
                                "outcome": PENDING, "pending": NO_RESULT_YET})
            continue
        if job.id in withheld:
            time_rows.append(withheld_timing_row(suite, p, scrubbed[job.requires],
                                                 withheld[job.id], job.setting))
            # The correctness job it waits on, read back by ``snapshot_tables``: not
            # always this job's id with another kind (the N_p sweep's points require
            # the problem's auto correctness job).
            job_entries.append({"job_id": job.id, "problem": job.problem, "kind": job.kind,
                                "outcome": WITHHELD, "withheld": withheld[job.id],
                                "requires": job.requires})
            continue
        rec = scrubbed[job.id]
        if job.kind == CORRECTNESS:
            corr_rows += correctness_rows(suite, p, rec, job.setting, notes, job.id)
        else:
            time_rows += timing_rows(suite, p, rec, job.setting)
        for name in extras:
            extra_rows[name] += EXTRA_TABLES[name][1](suite, p, rec, job.setting, job.kind)
        entry = {"job_id": job.id, "problem": job.problem, "kind": job.kind,
                 "outcome": rec.get("outcome"), "file": f"jobs/{job.id}.json"}
        if job.id in stored:
            entry["trajectories"] = {"file": f"jobs/{job.id}.npz", "in_snapshot": ship,
                                     "bytes": stored[job.id].get("bytes"),
                                     "sha256": stored[job.id].get("sha256")}
        job_entries.append(entry)

    manifest = {
        "schema": SCHEMA,
        "suite": suite,
        "capabilities": sorted({j.capability for j in suite_jobs}),
        "published": (now or dt.datetime.now(dt.UTC)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "bngsim": {**bngsim, **build_features(records)},
        "engines": engine_versions(records),
        "node_type": node_types[0] if node_types else None,
        # Published before every job had a result: the PENDING jobs below.
        "partial": bool(pending),
        "harness": {
            "bench": _distinct(records, "environment", "harness", "bench"),
            "parity_core": _distinct(records, "environment", "harness", "parity_core"),
            "source_commits": _distinct(records, "environment", "harness_source", "commit"),
        },
        "members": [{
            "position": p.suites[suite], "problem": p.id, "title": p.title,
            "source": p.source, "publications": list(p.publications),
            "verification": p.verification, "size": p.size,
        } for p in members],
        "jobs": job_entries,
        "trajectories": {"in_snapshot": ship, "files": len(stored), "total_bytes": total,
                         "limit_bytes": TRAJECTORIES_LIMIT_BYTES},
        "files": {"correctness": "correctness.csv", "timing": "timing.csv",
                  **{name.removesuffix(".csv"): name for name in extras},
                  "columns": "docs/published_format.md"},
    }
    found += leaks(_sweep(manifest, _replacements(root, *made_in)), tokens, "manifest")
    found += home_paths(_sweep(manifest, _replacements(root, *made_in)), "manifest")
    if found:
        raise PublishError("refusing to publish: local details survived the scrub:\n  "
                           + "\n  ".join(found[:40]))

    if dest.exists():
        shutil.rmtree(dest)
    (dest / "jobs").mkdir(parents=True)
    for job in suite_jobs:
        if job.id in withheld or job.id in pending:
            continue
        path = result_path(dest / "jobs", job)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(scrubbed[job.id], indent=1, sort_keys=True) + "\n",
                        encoding="utf-8")
        if job.id in sources:
            shutil.copyfile(sources[job.id], trajectories_path(dest / "jobs", job))
    _write_csv(dest / "correctness.csv", CORRECTNESS_COLUMNS, corr_rows)
    _write_csv(dest / "timing.csv", TIMING_COLUMNS, time_rows)
    for name in extras:
        _write_csv(dest / name, EXTRA_TABLES[name][0], extra_rows[name])
    (dest / "manifest.json").write_text(
        json.dumps(_sweep(manifest, _replacements(root, *made_in)), indent=1) + "\n",
        encoding="utf-8")
    # The snapshot's summary for people, from the three files just written (bench.summary).
    from .summary import README, read_snapshot, snapshot_readme

    (dest / README).write_text(snapshot_readme(read_snapshot(dest)), encoding="utf-8")
    replace_older(dest)
    return dest


def default_slurm_config(root: Path) -> Path | None:
    p = Path(os.environ.get("BENCH_SLURM_CONFIG", root / "slurm.yaml"))
    return p if p.exists() else None
