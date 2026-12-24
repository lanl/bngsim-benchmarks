"""The sweeps' reports: one row per model per sweep, and the cost of the full sweeps.

    reports/sweeps/<sweep>.json, <sweep>.csv   every model's row
    reports/sweeps/summary.md                  per sweep: outcomes, attributions, times

A row is the sweep's one parity finding for the model -- the outcome, the worst
disagreement, the arbitration's attribution of a DIFF, the references that refuted
the other engine, and what ``published/attributions.yaml`` says about the row --
beside each timed engine's absolute times: its pre-simulation cost (load, code
generation, compile, measured once, cold), its first solve, and its warm solve
(median with a bootstrap 95% CI), with its version, its integrator's linear solver,
Jacobian and code-generation backend, and its solver counters where it reports them.
A sweep times a model only where its two engines agreed (its timing job requires a
PASS), so every timing shown is a cost of the same answer; otherwise the row says
why it is withheld. A ratio is a derived view, never stored.
"""

from __future__ import annotations

import csv
import json
import math
from collections import Counter
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np

from . import arbitration as attr
from . import attribution as reviewed
from .capabilities import _common
from .jobs import CORRECTNESS, TIMING
from .results import _changed, freshness_key, key_parts, read_result, unmet_requirement

# Each sweep's timed engines and the column prefix each one's times go under, and the
# ratios a summary reports (numerator, denominator: prefixes), the headline first.
TIMED = {
    "ode": lambda sw: ((("bngsim", "bngsim"), (sw.pair, "other")),
                       (("other", "bngsim"),)),
    "scan": lambda sw: ((("bngsim", "bngsim"), (sw.pair, "other")),
                        (("other", "bngsim"),)),
    "sens": lambda sw: ((("bngsim", "bngsim"), (sw.pair, "other"), ("bngsim_ode", "bngsim_ode"),
                         (f"{sw.pair}_ode", "other_ode")),
                        (("other", "bngsim"), ("other_ode", "bngsim_ode"))),
    # rm-nfsim times BNGsim's two methods and standalone NFsim; bngsim-nfsim, BNGsim's
    # NFsim and standalone NFsim.
    "nf": lambda sw: (
        ((("nf_exact", "nf_exact"), ("nf_reject", "nf_reject"), ("nfsim", "nfsim")),
         (("nf_reject", "nf_exact"), ("nfsim", "nf_exact"), ("nfsim", "nf_reject")))
        if sw.system == "nf_exact" else
        (((sw.system, sw.system), (sw.pair, sw.pair)), ((sw.pair, sw.system),))),
    "ssa": lambda sw: ((("bngsim", "bngsim"), (sw.pair, "other")), (("other", "bngsim"),)),
}
# The sweeps whose timed unit is an ensemble, reported per trajectory.
PER_TRAJECTORY = ("nf", "ssa")
# The sweeps whose timed unit is a pass over a series of parameter sets, reported per
# solve (``capabilities.pair_scan``).
PER_SOLVE = ("scan",)
# Per timed engine (``<prefix>_<field>``).
ENGINE_FIELDS = ("version", "presim_s", "codegen_from", "codegen_built_on", "first_solve_s",
                 "solve_s",
                 "solve_ci_low", "solve_ci_high", "own_solve_s", "backend", "linear_solver",
                 "jacobian", "n_steps", "n_rhs_evals", "n_jac_evals")
COUNTERS = ("n_steps", "n_rhs_evals", "n_jac_evals")


def timed(sw) -> tuple[tuple[str, str], ...]:
    return TIMED[sw.kind](sw)[0]


def fresh_process(engine: str) -> bool:
    """Whether an engine is timed as a fresh process per solve or trajectory, its
    start-up inside every timed unit (run_network; standalone NFsim through BNG2.pl),
    by the roles the timing records give it."""
    from .capabilities import nf
    from .capabilities._common import FRESH_SUBPROCESS, engine_role

    return FRESH_SUBPROCESS in (engine_role(engine), nf.ROLES.get(engine))


def reads_input_each_run(engine: str) -> bool:
    """Whether an engine is timed in-process but reads its input in every run
    (BNG3: ``capabilities._common.READS_INPUT_EACH_RUN``), so its timed unit is
    not a warm solve of an already-loaded model either."""
    from .capabilities._common import READS_INPUT_EACH_RUN, engine_role

    return engine_role(engine) == READS_INPUT_EACH_RUN


def ratio_label(sw, num: str, den: str) -> str:
    """What a ratio of two timed engines' solves compares: warm solves, or, where an
    engine is a fresh process each time, its time per process (start-up included)
    against the other's; BNG3 re-reads its ``.net`` in every timed run, so its
    ratio is per solve with that input work included, not a warm solve."""
    engines = {prefix: engine for engine, prefix in timed(sw)}
    pair = [engines.get(p, p) for p in (num, den)]
    fresh = [e for e in pair if fresh_process(e)]
    readers = [e for e in pair if reads_input_each_run(e)]
    unit = "trajectory" if sw.kind in PER_TRAJECTORY else "solve"
    if fresh:
        return (f"per {unit}, {' and '.join(fresh)} a fresh process each "
                "(start-up included)")
    if readers:
        return (f"per {unit}, {' and '.join(readers)} reading the .net in every "
                "run (input included)")
    if sw.kind in PER_SOLVE:
        return "per solve, the parameters changed before each"
    return "warm solve"


# How many rounds a timing measured, and which rule stopped it (bench.timing: the
# sweeps' early stop, ``ci_half_width``, or ``budget``, ``max_rounds``).
STOP_COLUMNS = ("timing_rounds", "timing_stop")


def stop_cells(shown: dict[str, Any] | None) -> dict[str, Any]:
    """A timing record's rounds and the rule that stopped them (its ``repetitions``;
    ``timing_stop`` is empty for a record from before the early stop)."""
    reps = ((shown or {}).get("measurements") or {}).get("repetitions") or {}
    return {"timing_rounds": reps.get("rounds") if shown is not None else None,
            "timing_stop": (reps.get("stop") or {}).get("reason")}


def ratios(sw) -> tuple[tuple[str, str], ...]:
    return TIMED[sw.kind](sw)[1]


def ratio_column(num: str, den: str) -> str:
    return f"ratio_{num}_over_{den}"


def columns(sw) -> list[str]:
    """A sweep's row columns, in order."""
    out = ["model", "class", "species", "reactions", *structure_cell_columns(sw),
           "outcome", "compared", "reference_result", "finding",
           "worst", "attribution", "attributed_wrong", "refuted_by", "reviewed_attribution",
           "reviewed_reason", "evidence", "issue", "bngsim_issue", "timing", "counted",
           *STOP_COLUMNS]
    if sw.kind == "sens":
        out.append("plain_checked")
    for _, prefix in timed(sw):
        out += [f"{prefix}_{f}" for f in ENGINE_FIELDS]
    out += [ratio_column(n, d) for n, d in ratios(sw)]
    if launches_run_network(sw):
        out.append(LAUNCH_COLUMN)
    return out + ["current", "outcome_now", "correctness_job", "correctness_wall_s",
                  "timing_wall_s"]


def _num(x) -> str:
    """A number as a short cell (`` <x>``), or nothing where there is none: an error
    over the peak of a species that is zero throughout is recorded as null."""
    return f" {x:.2g}" if isinstance(x, (int, float)) and not isinstance(x, bool) else ""


# Where a sweep's timing job launched run_network (``env.run_network_staged``): a copy
# on its node-local scratch, or, where the copy failed, the repository's .cache.
LAUNCH_COLUMN = "run_network_launched_from"
FROM_CACHE = "repository .cache"


def launches_run_network(sw) -> bool:
    """Whether a sweep times run_network (whose timing job runs it from a copy)."""
    return any(engine == "run_network" for engine, _ in timed(sw))


def launched_from(trec: dict[str, Any] | None) -> tuple[str | None, str | None]:
    """Where a timing record's run_network ran, as a cell, and why it did not run
    from a scratch copy (None when it did, or the record says nothing)."""
    where = ((trec or {}).get("measurements") or {}).get("run_network_launch")
    if not isinstance(where, dict):
        return None, None
    if where.get("copied_to_scratch"):
        return f"scratch copy ({where.get('filesystem')})", None
    why = str(where.get("error") or "no copy")
    return f"{FROM_CACHE} ({where.get('source_filesystem')})", why


def from_cache(row: dict[str, Any]) -> bool:
    """Whether a row's run_network was timed from the repository's .cache, not a
    scratch copy (``launched_from``)."""
    return str(row.get(LAUNCH_COLUMN) or "").startswith(FROM_CACHE)


def _one_line(text: Any, n: int = 120) -> str:
    """An error as one line of at most ``n`` characters, for a row's cell."""
    return " ".join(str(text).split())[:n]


def _md(text: Any) -> str:
    """A cell for a markdown table: a ``|`` would end it."""
    return str(text).replace("|", "\\|")


def _worst(rec: dict[str, Any]) -> str:
    """The worst disagreement in the record's verdicts, as a short cell."""
    cells = []
    for name, v in (rec.get("verdicts") or {}).items():
        w = ((v.get("species_check") or {}).get("worst") or {})
        if w:
            err = w.get("err_over_peak", w.get("error_over_peak"))
            cells.append(f"{name}: {w.get('species')}{_num(err)}")
        tr = (v.get("trajectory") or {}).get("worst") or {}
        if tr:
            cells.append(f"{name} trajectory: {tr.get('species')}{_num(tr.get('err_over_peak'))}")
        sw = (v.get("sensitivity") or {}).get("worst") or {}
        if sw:
            err = sw.get("error")
            cells.append(f"{name} sensitivity: d{sw.get('output')}/d{sw.get('parameter')}"
                         + (_num(err) or f" {err}"))
        if v.get("p_value") is not None:
            cells.append(f"{name}: p={v['p_value']:.3g}")
    return "; ".join(cells)


def _refuted_by(rec: dict[str, Any] | None) -> list[str]:
    """The engines that refuted the other engine, where that made the outcome
    REFERENCE_FAILED. A part refuted beside a DIFF (an AMICI sweep's sensitivities the
    finite differences refute while its trajectories disagree) refuted nothing: in
    0.21.0 the summary counted four such DIFFs as REFERENCE_FAILED."""
    if (rec or {}).get("outcome") != "REFERENCE_FAILED":
        return []
    out: list[str] = []
    for v in ((rec or {}).get("verdicts") or {}).values():
        for name in v.get("refuted_by") or (v.get("sensitivity") or {}).get("refuted_by") or []:
            if name not in out:
                out.append(name)
    return out


def _finding(rec: dict[str, Any] | None, pair: str) -> str:
    if rec is None:
        return "missing"
    out = rec.get("outcome", "?")
    by = _refuted_by(rec)
    if by and out == "REFERENCE_FAILED":
        return f"{out}: {pair} refuted by {', '.join(by)}"
    a = rec.get("attribution")
    if a:
        return f"{out}: {attr.label(a)}"
    errs = [k[: -len("_error")] for k in rec if k.endswith("_error") and rec[k]]
    if errs and out != "PASS":
        return f"{out} ({', '.join(errs)}: {_one_line(rec[errs[0] + '_error'])})"
    return out


def _config(m: dict[str, Any], engine: str) -> dict[str, Any]:
    """An engine's config in a sweep record: BNGsim's (and its plain solve's) at the
    top of the measurements, a reference's under ``references``, a network-free
    engine's under ``engines``."""
    for cfg in (m.get(engine), (m.get("references") or {}).get(engine),
                (m.get("engines") or {}).get(engine)):
        if isinstance(cfg, dict):
            return cfg
    return {}


def engine_cells(trec: dict[str, Any] | None, engine: str, prefix: str, per_trajectory: bool
                 ) -> dict[str, Any]:
    """One timed engine's cells (``ENGINE_FIELDS``) from a timing record (None: empty)."""
    from .gather import codegen_from
    from .publish import solver_columns

    out: dict[str, Any] = {f"{prefix}_{f}": None for f in ENGINE_FIELDS}
    if trec is None:
        return out
    m = trec.get("measurements") or {}
    # A scan's records hold a pass's times and, beside them, each solve's.
    times = (m.get("times_per_trajectory") if per_trajectory else
             m.get("times_per_solve") or m.get("times"))
    t = (times or {}).get(engine)
    if not t:
        return out
    pre = (m.get("presim") or {}).get(engine) or {}
    cfg = _config(m, engine)
    solver = solver_columns(cfg, engine)
    stats = cfg.get("solver_stats") if isinstance(cfg.get("solver_stats"), dict) else {}
    first = ((m.get("first_solve") or {}).get(engine) or {}).get("seconds")
    if per_trajectory and first is not None:
        first = first / max(1, int(m.get("timing_replicates") or 1))
    version_of = "bngsim" if engine.startswith(("bngsim", "nf_")) else engine
    # A network-free engine's own measure of its solve (BNGsim's simulate calls,
    # NFsim's reported simulation time), apart from its start-up: per trajectory.
    own = ((m.get("solve_split") or {}).get(engine) or {}).get("solve_seconds")
    if own is not None:
        own = own / max(1, int(m.get("timing_replicates") or 1))
    out.update({
        f"{prefix}_version": reviewed.engine_version(trec, version_of),
        f"{prefix}_presim_s": pre.get("total_seconds"),
        # Where an AMICI compile's seconds came from (gather.codegen_from, as the suites'
        # timing.csv says it): compiled in this job, or a stored build and its CPU.
        f"{prefix}_codegen_from": codegen_from(pre).get("codegen_from"),
        f"{prefix}_codegen_built_on": codegen_from(pre).get("codegen_built_on"),
        f"{prefix}_first_solve_s": first,
        f"{prefix}_solve_s": t.get("median_seconds"),
        f"{prefix}_solve_ci_low": t.get("ci_low"),
        f"{prefix}_solve_ci_high": t.get("ci_high"),
        f"{prefix}_own_solve_s": own,
        f"{prefix}_backend": solver["backend"],
        f"{prefix}_linear_solver": solver["linear_solver"],
        f"{prefix}_jacobian": solver["jacobian"],
        **{f"{prefix}_{c}": stats.get(c) for c in COUNTERS},
    })
    return out


def reference_result(crec: dict[str, Any] | None, pair: str) -> str:
    """Why the other simulator gave no result: ``too slow`` (a budget ran out -- the
    per-engine budget, or a build wall inside it), ``declined`` (it says it cannot run
    the model faithfully) or ``failed``; nothing where it answered.

    A sweep's row carries it so the published pages can say "too slow" where an engine
    was only slow, instead of counting it among the answers an engine got wrong (#280).
    The record's own error is the evidence, so no row is re-judged by reading it.
    """
    err = str((crec or {}).get(f"{pair}_error") or "")
    if not err:
        return ""
    if _common.budget_expired(err):
        return "too slow"
    return "declined" if _common.declined(err) else "failed"


def reviewed_cells(sw, problem, crec: dict[str, Any] | None, notes) -> dict[str, Any]:
    """What ``published/attributions.yaml`` says about the row: a reviewed attribution
    of its DIFF to the other engine (or a convention), our harness's part in its
    failure, and the upstream issues about it (``attribution.annotate``, with the
    sweep's name as the suite)."""
    empty = {"reviewed_attribution": None, "reviewed_reason": None, "evidence": None,
             "issue": None, "bngsim_issue": None}
    if crec is None or notes is None:
        return empty
    pair = sw.pair
    status = ("DIFF" if crec.get("outcome") == "DIFF" else
              "refuted" if _refuted_by(crec) else
              "failed" if crec.get(f"{pair}_error") else "ok")
    row = {"suite": sw.name, "problem": problem.id, "setting": "auto", "engine": pair,
           "engine_version": reviewed.engine_version(crec, pair),
           "bngsim_version": reviewed.bngsim_version(crec), "status": status,
           "error": crec.get(f"{pair}_error") or crec.get("bngsim_error"),
           "refuted_by": " ".join(_refuted_by(crec)) or None}
    # A sweep compares BNGsim with one engine: an attribution of its DIFF is the row's
    # only evidence, so it holds for the BNGsim versions its entry names.
    (a,) = reviewed.sole_evidence(notes, [reviewed.annotate(notes, row)])
    return {"reviewed_attribution": a.get("attributed_to"),
            "reviewed_reason": a.get("attribution"), "evidence": a.get("evidence"),
            "issue": a.get("issue"), "bngsim_issue": a.get("bngsim_issue")}


# Each model's structure, from its corpus's structure job (bench.capabilities.structure).
STRUCTURE_FIELDS = ("jacobian_nnz", "jacobian_density", "lu_fill_estimate",
                    "conservation_laws", "stiffness_span", "stiffness_ratio")
NF_STRUCTURE_FIELDS = ("molecule_types", "reaction_rules", "seed_species")


def structure_fields(sw) -> tuple[str, ...]:
    return (NF_STRUCTURE_FIELDS + STRUCTURE_FIELDS) if sw.corpus == "bngl-nf" \
        else STRUCTURE_FIELDS


def structure_cell_columns(sw) -> list[str]:
    """A sweep row's structure columns: each field, and the structure job's outcome."""
    return [*(f"structure_{f}" for f in structure_fields(sw)), "structure_outcome"]


@lru_cache(maxsize=16)
def _structure_jobs(corpus: str, path: str, mtime_ns: int, size: int) -> dict[str, Any]:
    """The structure jobs of the corpus manifest at ``path``, by model id (the file's
    mtime and size key the cache, so a rewritten manifest is read again)."""
    from . import sweeps

    name = f"structure-{corpus}"
    if name not in sweeps.SWEEPS:
        return {}
    root = Path(path).parent.parent
    if sweeps.corpus_path(root, corpus) != Path(path):
        return {}
    _, js = sweeps.jobs(sweeps.SWEEPS[name], root)
    return {j.problem: j for j in js}


def structure_job(sw, problem):
    """The structure job of ``problem``'s model, built from the corpus manifest the
    problem was read from (``problem.path``), as the structure sweep builds it; None
    where that manifest is not at hand."""
    try:
        st = Path(problem.path).stat() if problem.path else None
    except OSError:
        st = None
    if st is None:
        return None
    return _structure_jobs(sw.corpus, str(Path(problem.path)), st.st_mtime_ns,
                           st.st_size).get(problem.id)


def structure_cells(sw, problem, results_dir, fp: dict[str, Any] | None = None
                    ) -> dict[str, Any]:
    """The model's structure columns (``structure_<field>``), from the structure job
    of its corpus, and that job's outcome (``structure_outcome``). The fields are
    read only from a record that is current under ``fp`` (the correctness
    fingerprint; the environment's by default): a record of another BNGsim build or
    of another model file leaves them empty and reads ``not current``, as a job that
    has not run reads ``missing``."""
    from .results import fingerprints_now
    from .sweeps import structure_job_id

    job = structure_job(sw, problem)
    rec = read_result(results_dir, job if job is not None else
                      structure_job_id(sw.corpus, problem.id))
    if rec is None:
        status = "missing"
    else:
        fp = fingerprints_now()[CORRECTNESS] if fp is None else fp
        status = (rec.get("outcome") or "missing") if (
            job is not None and rec.get("key") == freshness_key(job, fp)) else "not current"
    st = ((rec.get("measurements") or {}).get("structure") or {}) if status == "PASS" else {}
    return {**{f"structure_{f}": st.get(f) for f in structure_fields(sw)},
            "structure_outcome": status}


def structure_records(sw, rows: list[dict[str, Any]], results_dir) -> list[dict[str, Any]]:
    """The structure records a sweep's rows read their structure fields from (each
    row whose ``structure_outcome`` is PASS)."""
    from .sweeps import structure_job_id

    out = []
    for r in rows:
        if r.get("structure_outcome") == "PASS":
            rec = read_result(results_dir, structure_job_id(sw.corpus, r["model"]))
            if rec is not None:
                out.append(rec)
    return out


def row(sweep, job_c, job_t, results_dir, fps, by_id, problem, notes=None) -> dict[str, Any]:
    crec = read_result(results_dir, job_c)
    trec = read_result(results_dir, job_t) if job_t is not None else None
    unmet = (unmet_requirement(job_t, results_dir, fps, by_id) if job_t is not None else None)
    m = (crec or {}).get("measurements") or {}
    # The record's network where it has a count (pair_sens records no reactions),
    # else the corpus's.
    net = {**(problem.size or {}), **(m.get("network") or {})}
    timing = ("withheld: " + unmet[1]) if unmet else (
        "missing" if trec is None else trec.get("outcome"))
    shown = trec if (unmet is None and trec is not None) else None
    # A timed engine the timing job could not time (it failed to build or run, or
    # failed in the correctness job) is named beside the timing's outcome, with why.
    untimed = [(e, str(shown[f"{e}_error"])) for e, _ in timed(sweep)
               if shown is not None and shown.get(f"{e}_error")]
    if untimed:
        timing = f"{timing} ({untimed[0][0]} not timed: {_one_line(untimed[0][1])})"
    # A run_network the timing job could not launch from its scratch copy ran from the
    # repository's .cache instead (network storage, about 1.5 ms more a process): its
    # timing is shown, and not counted.
    where, not_copied = launched_from(shown) if launches_run_network(sweep) else (None, None)
    if not_copied:
        timing = f"{timing} (run_network not launched from a scratch copy: " \
                 f"{_one_line(not_copied)})"
    a = (crec or {}).get("attribution") or {}
    if sweep.kind == "sens":
        compared = ("trajectories" if ((crec or {}).get("sensitivity") or {}).get("applicable")
                    is False else "trajectories+sensitivities")
    else:
        compared = "ensembles" if sweep.kind in PER_TRAJECTORY else "trajectories"
    current = bool(crec and crec.get("key") == freshness_key(job_c, fps[CORRECTNESS]))
    if shown is not None:
        timing_current = shown.get("key") == freshness_key(job_t, fps[TIMING])
        current = current and timing_current
        if not timing_current:
            # Shown, with its times, but not counted: say what moved since it ran.
            changed = _changed(shown.get("key_parts"), key_parts(job_t, fps[TIMING]))
            timing = f"{timing} (not current: {', '.join(changed)} changed; not counted)"
    out = {
        "model": problem.id, "class": problem.verification.get("class"),
        "species": net.get("species"), "reactions": net.get("reactions"),
        "outcome": (crec or {}).get("outcome", "missing"), "compared": compared,
        "reference_result": reference_result(crec, sweep.pair),
        "finding": _finding(crec, sweep.pair),
        "worst": _worst(crec or {}), "attribution": a.get("status", ""),
        "attributed_wrong": a.get("wrong") or "",
        "refuted_by": " ".join(_refuted_by(crec)) or "",
        **reviewed_cells(sweep, problem, crec, notes),
        **structure_cells(sweep, problem, results_dir, fps[CORRECTNESS]),
        "timing": timing, **stop_cells(shown),
    }
    per_traj = sweep.kind in PER_TRAJECTORY
    # An AMICI sweep's model with no sensitivity set is compared, and timed, on its
    # trajectories alone (pair_sens._trajectories_only, by pair_ode): its timed solves
    # are plain ODE solves, so they go in the plain-solve columns, never in the
    # sensitivity ones.
    traj_only = sweep.kind == "sens" and compared == "trajectories"
    plain_of = {"bngsim_ode": "bngsim", f"{sweep.pair}_ode": sweep.pair}
    for engine, prefix in timed(sweep):
        source = plain_of.get(engine) if traj_only else engine
        out.update(engine_cells(shown if source else None, source or engine, prefix,
                                per_traj))
    # A timing counts where both engines agreed, both engines of the headline ratio were
    # timed, and every timed repetition reproduced the first run: the same answer, at
    # two costs. A timing job whose other engine failed to build or run is not counted,
    # nor one that is not current (it measured what the harness no longer does), nor
    # one whose run_network did not run from its scratch copy.
    # A record written before the current outcome rule may carry another label for the
    # same stored errors: it is not current (publish refuses it) until it runs again.
    now = outcome_now(sweep, crec)
    if now is not None and now != out["outcome"]:
        current = False
    agreed = bool(shown is not None and out["outcome"] == "PASS"
                  and shown.get("outcome") == "PASS")
    num, den = ratios(sweep)[0]
    out["counted"] = bool(agreed and current and not not_copied
                          and out.get(f"{num}_solve_s") and out.get(f"{den}_solve_s"))
    if sweep.kind == "sens":
        # The plain solves timed beside the sensitivity solves: whether the timing job
        # checked them against those solves (pair_sens._plain_check; None for a record
        # from before it did, or one whose AMICI was not timed). A trajectories-only
        # row has no such solves: its AMICI build carries no sensitivity code, so its
        # plain times are shown and no plain ratio of it is given or counted.
        out["plain_checked"] = None if traj_only else _plain_checked(shown, sweep)
    for num, den in ratios(sweep):
        a_, b_ = out.get(f"{num}_solve_s"), out.get(f"{den}_solve_s")
        ok = out["counted"]
        if sweep.kind == "sens" and (num, den) == ("other_ode", "bngsim_ode"):
            ok = ok and out["plain_checked"] is True
        out[ratio_column(num, den)] = (a_ / b_) if (ok and a_ and b_) else None
    if launches_run_network(sweep):
        out[LAUNCH_COLUMN] = where
    out.update({"current": current, "correctness_wall_s": (crec or {}).get("wall_seconds"),
                "timing_wall_s": (trec or {}).get("wall_seconds"),
                "outcome_now": now if now != out["outcome"] else None,
                "correctness_job": job_c.id})
    return out


def outcome_now(sweep, crec: dict[str, Any] | None) -> str | None:
    """The outcome the current rule (``_common.pair_outcome``) gives a pairwise sweep's
    correctness record from the errors it stores, where those decide it: BNGsim's side
    failed (in rm-nfsim, either side). None where they do not, and for a model the
    harness could not prepare."""
    if crec is None or sweep.kind not in ("ode", "scan", "sens", "nf", "ssa") or "error" in crec:
        return None
    from .capabilities import nf, pair_sens
    from .capabilities._common import bngsim_refused, pair_outcome
    from .capabilities.pair_nf import BNGSIM_METHODS

    system = sweep.system if sweep.kind == "nf" else "bngsim"
    bn, other = crec.get(f"{system}_error"), crec.get(f"{sweep.pair}_error")
    both = sweep.kind == "nf" and sweep.pair in BNGSIM_METHODS
    if not bn and not (both and other):
        return None
    # The refusal test of the capability that wrote the record, or this says a current
    # record is stale: pair_sens's own beside the shared refusals, nf's, the shared ones
    # alone for pair_ode (an ODE sweep, and a sens model compared on its trajectories
    # alone, which ran pair_ode's correctness) and pair_scan, and none for pair_ssa, which gives
    # pair_outcome none.
    traj = (crec.get("sensitivity") or {}).get("applicable") is False
    refused = (pair_sens.bngsim_refused if sweep.kind == "sens" and not traj
               else nf.bngsim_refused if sweep.kind == "nf"
               else None if sweep.kind == "ssa" else bngsim_refused)
    return pair_outcome(bn, other, None, refused=refused, other_is_bngsim=both)


def _ratios_of(values) -> list[float]:
    """The finite, positive ratios among ``values``: what a geometric mean holds."""
    return [float(x) for x in values if x is not None and math.isfinite(x) and x > 0]


def _presim_line(num: str, den: str, counted: list[dict[str, Any]]) -> list[str]:
    """The pre-simulation ratio's summary line, over the rows whose two pre-sims were
    both measured in their timing job. A compile read from the store of compiled AMICI
    models (``<prefix>_codegen_from`` "stored build") was measured when the build was
    made, on another node, so it is left out of the mean, and the line says how many
    were."""
    from .gather import STORED_BUILD

    have = [r for r in counted if r.get(f"{num}_presim_s") and r.get(f"{den}_presim_s")]
    stored = [r for r in have if STORED_BUILD in (r.get(f"{num}_codegen_from"),
                                                  r.get(f"{den}_codegen_from"))]
    vals = _ratios_of([r[f"{num}_presim_s"] / r[f"{den}_presim_s"] for r in have
                       if r not in stored])
    left = (f"; {len(stored)} left out, whose compile came from a stored build, measured "
            "where it was built") if stored else ""
    g = _geomean_ci(vals)
    if g:
        return [f"- {num}/{den} pre-simulation, geometric mean {g[0]:.3g} "
                f"(95% CI {g[1]:.3g}-{g[2]:.3g}; {len(vals)} models{left})"]
    if stored:
        return [f"- {num}/{den} pre-simulation: not reported; every one of the {len(stored)} "
                "timed models' compiles came from a stored build, measured where it was "
                "built, not on the timing node"]
    return []


def _plain_checked(trec: dict[str, Any] | None, sweep) -> bool | None:
    """Whether a sensitivity sweep's timing checked both of its timed plain solves and
    found each the answer of its engine's sensitivity solve (``plain_check``); None
    where it has no timing, or was recorded before the check."""
    if trec is None:
        return None
    pc = (trec.get("measurements") or {}).get("plain_check")
    need = ("bngsim_ode", f"{sweep.pair}_ode")
    if not isinstance(pc, dict) or any(n not in pc for n in need):
        return None
    return all(bool((pc.get(n) or {}).get("passed")) for n in need)


def _geomean_ci(ratios: list[float]) -> tuple[float, float, float] | None:
    r = np.log([x for x in ratios if x and x > 0])
    if r.size == 0:
        return None
    mu, sd = float(r.mean()), float(r.std(ddof=1)) if r.size > 1 else 0.0
    half = 1.96 * sd / math.sqrt(r.size) if r.size > 1 else 0.0
    return math.exp(mu), math.exp(mu - half), math.exp(mu + half)


def _notes(args):
    """The reviewed attributions beside the sweeps root (``published/attributions.yaml``),
    or None where there are none to read."""
    try:
        return reviewed.beside(args.root)
    except Exception:  # noqa: BLE001 - a report without them still says what ran
        return None


def rows_for(name: str, load, args, fps) -> tuple[list[dict[str, Any]], list[Any], list[Any]]:
    """A sweep's rows, and its correctness and timing records (for provenance)."""
    from . import sweeps

    sw = sweeps.SWEEPS[name]
    args.names = [name]
    probs, js = load(args)
    by_id = {j.id: j for j in js}
    pmap = {p.id: p for p in probs}
    timing_of = {j.requires: j for j in js if j.kind == TIMING}
    notes = _notes(args)
    rows, crecs, trecs = [], [], []
    for j in js:
        if j.kind != CORRECTNESS:
            continue
        t = timing_of.get(j.id)
        r = row(sw, j, t, args.results, fps, by_id, pmap[j.problem], notes)
        rows.append(r)
        crec = read_result(args.results, j)
        if crec is not None:
            crecs.append(crec)
        trec = read_result(args.results, t) if t is not None else None
        # Every timing a row shows, counted or not (a trajectories-only row's plain
        # times, a timing whose other engine failed), is published, so publish's
        # one-build, one-node-type check and the provenance must see it.
        if (trec is not None and not str(r["timing"]).startswith("withheld")
                and unmet_requirement(t, args.results, fps, by_id) is None):
            trecs.append(trec)
    return rows, crecs, trecs


def gather(names: list[str], load, args, fps) -> dict[str, list[dict[str, Any]]]:
    from . import sweeps

    out_dir = Path(args.reports)
    out_dir.mkdir(parents=True, exist_ok=True)
    reports: dict[str, list[dict[str, Any]]] = {}
    relabel: list[str] = []
    lines = ["# Sweeps", "",
             "Pairwise parity and timing over whole corpora (docs/sweeps.md). Kept out of the "
             "core suites' tables. Times are absolute seconds on the node each row records; "
             "a ratio is a derived view, over the models where both engines agreed.", ""]
    from . import settings_report

    for name in names:
        sw = sweeps.SWEEPS[name]
        if sw.kind == "structure":
            rows = structure_rows(name, load, args)
            reports[name] = rows
            _write_rows(out_dir / f"{name}.csv", rows, structure_columns(sw))
            (out_dir / f"{name}.json").write_text(json.dumps(rows, indent=1, default=str)
                                                  + "\n", encoding="utf-8")
            lines += render_structure(sw, rows)
            continue
        settings = sw.kind == "settings"
        rows, _, _ = (settings_report.rows_for if settings else rows_for)(name, load, args, fps)
        reports[name] = rows
        (out_dir / f"{name}.json").write_text(json.dumps(rows, indent=1, default=str) + "\n",
                                              encoding="utf-8")
        with open(out_dir / f"{name}.csv", "w", newline="", encoding="utf-8") as fh:
            cols = settings_report.columns(sw) if settings else columns(sw)
            w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
        lines += settings_report.report(sw, rows, out_dir) if settings else render(sw, rows)
        relabel += [r["correctness_job"] for r in rows if r.get("outcome_now")]
    # The correctness jobs whose recorded outcome the current rule labels otherwise, for
    # `bench sweep run --jobs-from <reports>/relabel.txt --correctness-only --force`.
    path = out_dir / "relabel.txt"
    if relabel:
        path.write_text("\n".join(relabel) + "\n", encoding="utf-8")
        print(f"warning: {len(relabel)} correctness records carry an outcome the current rule "
              f"gives otherwise; their job ids are in {path} (re-run them with --force)")
    else:
        path.unlink(missing_ok=True)
    if "rm-nfsim" in reports:
        lines += nf_method_section(reports["rm-nfsim"], out_dir)
    (out_dir / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return reports


def nf_method_section(rm_rows: list[dict[str, Any]], out_dir: Path | None) -> list[str]:
    """BNGsim's network-free method as a setting, from rm-nfsim's rows: nf_exact
    against the default nf_reject, per trajectory (``settings_report.NF_SETTING``)."""
    from . import settings_report as sr

    setting, default, alts = sr.NF_SETTING
    table = sr.nf_method_rows(rm_rows)
    if out_dir is not None:
        sr._write_csv(Path(out_dir) / f"rm-nfsim.{setting}.csv", table)
    return ["## BNGsim's network-free method (from rm-nfsim)", ""] + sr.render_setting(
        setting, default, list(alts), table, rm_rows)


def _fmt(x, spec=".4g"):
    return "" if x is None else format(x, spec)


def render(sw, rows: list[dict[str, Any]]) -> list[str]:
    ran = [r for r in rows if r["outcome"] != "missing"]
    tally = Counter(r["outcome"] for r in ran)
    att = Counter(f"{r['attribution']}{(': ' + r['attributed_wrong']) if r['attributed_wrong'] else ''}"
                  for r in ran if r["outcome"] == "DIFF")
    refuted = [r for r in ran if r.get("refuted_by")]
    rev = Counter(r["reviewed_attribution"] for r in ran if r.get("reviewed_attribution"))
    # A ratio compares like with like: an AMICI sweep's headline is its sensitivity
    # solves, so a model compared on its trajectories alone is left out of it.
    counted = [r for r in ran if r.get("counted")
               and not (sw.kind == "sens" and r.get("compared") == "trajectories")]
    pre = timed(sw)
    out = [f"## {sw.name}: {sw.title}", "",
           f"{len(ran)} of {len(rows)} models have a correctness result: "
           + (", ".join(f"{k} {v}" for k, v in sorted(tally.items())) or "none") + "."]
    if att:
        out.append("DIFF attributions by the sweep's checks: "
                   + ", ".join(f"{k} {v}" for k, v in sorted(att.items())) + ".")
    if refuted:
        out.append(f"{sw.pair} refuted by other engines (REFERENCE_FAILED): {len(refuted)}.")
    if rev:
        out.append("Reviewed attributions (published/attributions.yaml): "
                   + ", ".join(f"{k} {v}" for k, v in sorted(rev.items())) + ".")
    relabel = Counter(f"{r['outcome']} -> {r['outcome_now']}" for r in ran
                      if r.get("outcome_now"))
    if relabel:
        out.append(f"{sum(relabel.values())} models' recorded outcome is not what the current "
                   "rule gives their stored errors (recorded before it; re-run them, "
                   "`relabel.txt`): " + ", ".join(f"{k} {v}" for k, v in sorted(relabel.items()))
                   + ".")
    out.append(f"Timed where both agreed: {len(counted)} models.")
    for i, (num, den) in enumerate(ratios(sw)):
        # Each mean says how many ratios it holds: a ratio's engines need not both have
        # been timed on every counted model (NFsim in rm-nfsim), nor its plain solves
        # checked (an AMICI sweep's plain ratio, ``plain_checked``).
        label = ratio_label(sw, num, den)
        vals = _ratios_of([r[ratio_column(num, den)] for r in counted])
        g = _geomean_ci(vals)
        wall = (f"- {num}/{den} {label}, geometric mean {g[0]:.3g} "
                f"(95% CI {g[1]:.3g}-{g[2]:.3g}; {len(vals)} models)") if g else None
        own_vals = _ratios_of([r[f"{num}_own_solve_s"] / r[f"{den}_own_solve_s"] for r in counted
                               if r.get(f"{num}_own_solve_s") and r.get(f"{den}_own_solve_s")])
        go = _geomean_ci(own_vals)
        own = (f"- {num}/{den} own solve per trajectory (start-up left out), geometric "
               f"mean {go[0]:.3g} (95% CI {go[1]:.3g}-{go[2]:.3g}; {len(own_vals)} models)"
               ) if go else None
        # Where a fresh process's start-up is in its time, each engine's own account of
        # its solve is the comparison of the solvers, so it leads.
        lead_own = label != "warm solve"
        out += [x for x in ((own, wall) if lead_own else (wall, own)) if x]
        # An AMICI sweep's plain solves share their engines' builds with the
        # sensitivity solves, so only the headline pair has a pre-sim of its own.
        if i == 0 or sw.kind in PER_TRAJECTORY:
            out += _presim_line(num, den, counted)
    unit = ("s per trajectory" if sw.kind in PER_TRAJECTORY else
            "s per solve" if sw.kind in PER_SOLVE else "s")
    head = " | ".join(f"{p} pre-sim s | {p} solve {unit}" for _, p in pre[:3])
    out += ["", f"| model | species | finding | {head} | timing |",
            "|---|---:|---|" + "---:|---:|" * min(3, len(pre)) + "---|"]
    for r in rows:
        cells = " | ".join(f"{_fmt(r.get(p + '_presim_s'))} | {_fmt(r.get(p + '_solve_s'))}"
                           for _, p in pre[:3])
        out.append(f"| {r['model']} | {r['species'] or ''} | {_md(r['finding'])} | {cells} | "
                   f"{_md(r['timing'])} |")
    return out + [""]


# --------------------------------------------------------------------------- #
# Cost of the full sweeps, from what has been measured
# --------------------------------------------------------------------------- #
CORRECTNESS_CPUS_PER_NODE = 36  # a 36-core correctness node: one worker per physical core
TIMING_WORKERS_PER_NODE = 1  # one timing job per node, on one pinned core (DESIGN §7)
# What a job costs outside its own record's wall time: the worker process's start and
# imports, measured on the pilot (runner-reported minus recorded wall: 1.2 s per
# correctness job, 0.6 s per timing job).
JOB_OVERHEAD_SECONDS = {CORRECTNESS: 1.5, TIMING: 1.0}


def _rank_sum(ranks: list[int], costs: list[float], n: int) -> float:
    """The corpus total of a cost measured at some size ranks: the cost interpolated
    linearly over rank (a pilot's ranks are evenly spaced, ``sweeps.sample``) and
    summed over every rank 0..n-1, so the largest model counts once, not N/20 times."""
    order = np.argsort(ranks)
    r = np.asarray(ranks, float)[order]
    c = np.asarray(costs, float)[order]
    return float(np.interp(np.arange(n), r, c).sum())


def cost(names: list[str], args) -> str:
    """Node-hours for each full sweep, from the pilot's measured wall times: each job
    kind's wall time interpolated over the corpus's size ranks and summed
    (``_rank_sum``), over the workers a node runs."""
    from . import sweeps
    from .sweep_cli import load

    lines = ["| sweep | corpus | measured corr/timing | corr s median (max) | timing s median "
             "(max) | corr CPU-h | corr node-h (36/node) | timing node-h (1/node) |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    total = [0.0, 0.0, 0.0]
    sample = getattr(args, "sample", None)
    for name in names:
        sw = sweeps.SWEEPS[name]
        probs = sweeps.problems(sw, args.root)
        ranked = sorted(probs, key=lambda p: (p.size.get("species", 0),
                                              p.size.get("reactions", 0), p.id))
        rank = {p.id: i for i, p in enumerate(ranked)}
        args.names, args.sample = [name], sample
        _, js = load(args)
        walls: dict[str, tuple[list[int], list[float]]] = {CORRECTNESS: ([], []),
                                                           TIMING: ([], [])}
        for j in js:
            r = read_result(args.results, j)
            if r and r.get("wall_seconds") and j.problem in rank:
                walls[j.kind][0].append(rank[j.problem])
                walls[j.kind][1].append(float(r["wall_seconds"]) + JOB_OVERHEAD_SECONDS[j.kind])
        (cr, cw), (tr, tw) = walls[CORRECTNESS], walls[TIMING]
        n = len(probs)
        if not cw:
            lines.append(f"| {name} | {n} | 0/0 | | | | | |")
            continue
        c_cpu = _rank_sum(cr, cw, n) / 3600
        t_tot = _rank_sum(tr, tw, n) / 3600 if tw else float("nan")
        row = [c_cpu, c_cpu / CORRECTNESS_CPUS_PER_NODE, t_tot / TIMING_WORKERS_PER_NODE]
        total = [a + (b if np.isfinite(b) else 0.0) for a, b in zip(total, row)]
        med = (lambda x: f"{np.median(x):.0f} ({max(x):.0f})" if x else "")
        lines.append(f"| {name} | {n} | {len(cw)}/{len(tw)} | {med(cw)} | {med(tw)} | "
                     + " | ".join(f"{x:.1f}" for x in row) + " |")
    lines.append("| total | | | | | " + " | ".join(f"{x:.1f}" for x in total) + " |")
    return "\n".join(lines)


# --------------------------------------------------------------------------- #
# A sweep's published section
# --------------------------------------------------------------------------- #
class PublishError(RuntimeError):
    pass


# What a published row leaves out: the run's bookkeeping, not a measurement.
UNPUBLISHED = ("current", "correctness_wall_s", "timing_wall_s", "outcome_now",
               "correctness_job")


def publish(name: str, load, args, fps, *, allow_partial: bool = False) -> Path:
    """Write ``published/sweeps/<sweep>/bngsim-<version>-<build>/``: the rows (one per
    model), the summary and the provenance -- the corpus pin, the build and its
    features, every engine's versions, the timing node type -- from the records
    themselves. Every row's correctness result must be current (a pilot passes
    ``allow_partial`` and the section says how many are), and every timing shown must
    come from one node type and one BNGsim build."""
    import datetime as dt

    from . import env, sweeps
    from .publish import build_features, engine_versions

    from . import settings_report

    sw = sweeps.SWEEPS[name]
    settings = sw.kind == "settings"
    if sw.kind == "structure":
        rows = structure_rows(name, load, args)
        args.names = [name]
        _, js = load(args)
        crecs = [r for r in (read_result(args.results, j) for j in js) if r is not None]
        trecs = []
    else:
        rows, crecs, trecs = (settings_report.rows_for if settings else rows_for)(
            name, load, args, fps)
    # The structure records the rows show are part of the section too: one build.
    srecs = structure_records(sw, rows, args.results) if sw.kind != "structure" else []
    builds = {((r.get("environment") or {}).get("bngsim") or {}).get("build_commit")
              for r in crecs + trecs + srecs}
    versions = {((r.get("environment") or {}).get("bngsim") or {}).get("version")
                for r in crecs + trecs + srecs}
    nodes = {(r.get("environment") or {}).get("node_type") for r in trecs}
    stale = [r["model"] for r in rows if not r["current"] and r["outcome"] != "missing"]
    missing = [r["model"] for r in rows if r["outcome"] == "missing"]
    # A timing whose run_network ran from .cache (its copy failed) is current, so
    # nothing re-runs it, and it is not counted: a section is not whole with it.
    uncopied = [r["model"] for r in rows if from_cache(r)]
    # A row whose timing could run (its correctness lets it) but has no record: the
    # section is incomplete until it runs, as it is for a missing correctness result.
    untimed = [r["model"] for r in rows if r["outcome"] != "missing"
               and r.get("timing") == "missing" and sw.kind != "structure"]
    doc = sweeps.load_corpus(args.root, sw.corpus)
    sampled = len(rows) < len(doc["models"])
    if (stale or missing or untimed or sampled) and not allow_partial:
        raise PublishError(f"{name}: {len(rows)} of the corpus's {len(doc['models'])} models "
                           f"selected, {len(missing)} without a correctness result, "
                           f"{len(untimed)} without the timing their correctness allows and "
                           f"{len(stale)} not current (e.g. {(missing + untimed + stale)[:3]}); "
                           "run them, or pass --allow-partial for a pilot")
    if uncopied and not allow_partial:
        raise PublishError(f"{name}: {len(uncopied)} timed with run_network launched from the "
                           f"repository's .cache, not a scratch copy (e.g. {uncopied[:3]}), "
                           "which are not counted; re-run their timing jobs (--force), or "
                           "pass --allow-partial for a pilot")
    builds.discard(None)
    versions.discard(None)
    nodes.discard(None)
    if len(builds) > 1 or len(nodes) > 1:
        raise PublishError(f"{name}: results from {len(builds)} builds and {len(nodes)} node "
                           "types; a published section is one build on one node type")
    if builds:
        build, version = next(iter(builds)), next(iter(versions), None)
    else:
        b = env.bngsim_identity()
        build, version = b.get("build_commit"), b.get("version")
    out = Path(args.out) / name / f"bngsim-{version}-{str(build)[:12]}"
    out.mkdir(parents=True, exist_ok=True)
    shown = [r for r in rows if r["outcome"] != "missing"]
    cols = [c for c in (structure_columns(sw) if sw.kind == "structure" else
                        settings_report.columns(sw) if settings else columns(sw))
            if c not in UNPUBLISHED]
    with open(out / "rows.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(shown)
    summary = (render_structure(sw, shown) if sw.kind == "structure" else
               settings_report.report(sw, shown, out) if settings else render(sw, shown))
    if name == "rm-nfsim":
        summary += nf_method_section(shown, out)
    # Rows whose structure is not shown: its record missing, not current or failed.
    no_structure = (sum(r.get("structure_outcome") != "PASS" for r in shown)
                    if sw.kind != "structure" else 0)
    if no_structure:
        summary += [f"Structure not shown on {no_structure} of {len(shown)} rows (the model's "
                    "structure record missing, not current or not a PASS: "
                    "`structure_outcome`).", ""]
    records = crecs + trecs
    prov = {"sweep": name, "title": sw.title, "pair": sw.pair, "arbiters": list(sw.arbiters),
            "cross_checks": list(sw.cross_checks),
            "corpus": {"name": sw.corpus, "built_from": doc.get("built_from"),
                       "n_models": len(doc["models"]), "n_excluded": len(doc.get("excluded") or [])},
            "rows": len(shown), "timed": sum(bool(r.get("counted")) for r in shown),
            "untimed": len(untimed),
            **({} if sw.kind == "structure" else {"structure_not_shown": no_structure}),
            "partial": bool(missing or stale or untimed or sampled or uncopied),
            "bngsim": {"version": version, "build_commit": build, **build_features(records)},
            "engines": engine_versions(records),
            "node_type": next(iter(nodes)) if nodes else None,
            "harness": {k: env.harness_source().get(k) for k in ("commit", "dirty")},
            "created": dt.datetime.now(dt.UTC).isoformat(timespec="seconds")}
    (out / "provenance.json").write_text(json.dumps(prov, indent=1, default=str) + "\n",
                                         encoding="utf-8")
    (out / "summary.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    # A full-corpus snapshot replaces every other one of its sweep; a pilot
    # (partial) is published beside the full one without removing it.
    if not prov["partial"]:
        from .publish import replace_older

        replace_older(out)
    return out


# --------------------------------------------------------------------------- #
# The structure sweeps' own rows
# --------------------------------------------------------------------------- #
def structure_columns(sw) -> list[str]:
    return ["model", "class", "outcome", "error", "species", "reactions", "bngsim_species",
            "bngsim_reactions", *structure_fields(sw), "jacobian_source", "current"]


def structure_rows(name: str, load, args) -> list[dict[str, Any]]:
    from . import sweeps
    from .results import fingerprints_now

    sw = sweeps.SWEEPS[name]
    args.names = [name]
    probs, js = load(args)
    pmap = {p.id: p for p in probs}
    fp = fingerprints_now()[CORRECTNESS]
    rows = []
    for j in js:
        rec = read_result(args.results, j)
        st = ((rec or {}).get("measurements") or {}).get("structure") or {}
        p = pmap[j.problem]
        rows.append({"model": p.id, "class": p.verification.get("class"),
                     "outcome": (rec or {}).get("outcome", "missing"),
                     "error": (rec or {}).get("error") or (rec or {}).get("bngsim_error"),
                     # The model's own counts, as the corpus has them, beside BNGsim's
                     # (bench.capabilities.structure), which may differ: a reversible
                     # reaction BNGsim splits counts twice, a rate rule counts as a
                     # reaction, a rule-set parameter as a species.
                     "species": (p.size or {}).get("species"),
                     "reactions": (p.size or {}).get("reactions"),
                     "bngsim_species": st.get("species"),
                     "bngsim_reactions": st.get("reactions"),
                     **{f: st.get(f) for f in structure_fields(sw)},
                     "jacobian_source": st.get("jacobian_source"),
                     "current": bool(rec and rec.get("key") == freshness_key(j, fp))})
    return rows


def render_structure(sw, rows: list[dict[str, Any]]) -> list[str]:
    ran = [r for r in rows if r["outcome"] == "PASS"]
    out = [f"## {sw.name}: {sw.title}", "",
           f"{len(ran)} of {len(rows)} models measured."]

    def q(field):
        v = [r[field] for r in ran if isinstance(r.get(field), (int, float))]
        if not v:
            return "none"
        a = np.asarray(v, float)
        return (f"median {np.median(a):.3g} (5-95%: {np.percentile(a, 5):.3g}-"
                f"{np.percentile(a, 95):.3g}; {a.size} models)")
    for f in ("species", "reactions", "bngsim_species", "bngsim_reactions",
              *structure_fields(sw)):
        out.append(f"- {f}: {q(f)}")
    return out + [""]


def _write_rows(path: Path, rows: list[dict[str, Any]], cols: list[str]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
