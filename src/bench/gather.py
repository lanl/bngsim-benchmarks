"""Assemble per-job results into one report per capability and kind.

    reports/<capability>-<kind>.json   every row, with what it was measured on
    reports/summary.md                 a readable table of the same

A row records whether its result is current (its key matches this environment),
so a report never silently mixes builds: a stale row is marked as such. A timing is
reported only beside a current correctness result that lets it run (PASS or
REFERENCE_FAILED); otherwise its row is ``WITHHELD``, with the reason and none of the
numbers (``withheld_row``).
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .jobs import CORRECTNESS, TIMING, Job
from .results import freshness_key, read_result, unmet_requirement


def _row(job: Job, rec: dict[str, Any], current: bool) -> dict[str, Any]:
    m = rec.get("measurements", {})
    env = rec.get("environment", {})
    row: dict[str, Any] = {
        "job_id": job.id,
        "problem": job.problem,
        "setting": job.setting,
        "outcome": rec.get("outcome"),
        "current": current,
        "bngsim": (env.get("bngsim") or {}).get("build_commit"),
        "node_type": env.get("node_type"),
        "network": m.get("network"),
    }
    if job.kind == CORRECTNESS and job.capability in STOCHASTIC:
        # A stochastic verdict is a test: one p-value per comparison (BNGsim against
        # each reference ensemble, and against exact moments where there are any).
        # The table shows the smallest -- the comparison closest to failing.
        verdicts = rec.get("verdicts") or {}
        row["verdicts"] = {name: {"passed": v.get("passed"), "p_value": _p_value(v),
                                  "z_max": v.get("z_max"), "alpha": v.get("alpha"),
                                  "replicates": v.get("replicates"), "test": v.get("test")}
                           for name, v in verdicts.items()}
        for name, by in refuters(rec).items():
            row["verdicts"][name]["refuted_by"] = by
        ps = [_p_value(v) for v in verdicts.values() if _p_value(v) is not None]
        row["min_p_value"] = min(ps) if ps else None
        row["replicates"] = (m.get("ensembles") or {}).get("bngsim", {}).get("replicates")
        # Network-free: BNGsim's other engine drawn and compared beside the verdicts,
        # and the same-seed check of the embedding (recorded, never scored).
        cross = m.get("cross_setting") or {}
        if cross.get("verdict"):
            row["cross_setting"] = {"setting": cross.get("setting"),
                                    "passed": cross["verdict"].get("passed"),
                                    "p_value": _p_value(cross["verdict"])}
        if m.get("same_seed"):
            row["same_seed"] = m["same_seed"]
    elif job.kind == CORRECTNESS and job.capability in STEADY:
        # One agreement per reference, at every point of the protocol: the worst
        # species' distance from the reference's state over what the verdict allows
        # (at most 1 agrees). BNGsim's own state against the harness's engine-free
        # checks is kept apart from them: it is not a reference.
        verdicts = dict(rec.get("verdicts") or {})
        checks = verdicts.pop("engine_free", None)
        row["verdicts"] = {name: {k: v.get(k) for k in ("passed", "max_ratio", "worst_point",
                                                       "worst_species", "points_agreed",
                                                       "points", "max_rel")}
                           for name, v in verdicts.items()}
        ratios = [v.get("max_ratio") for v in verdicts.values()
                  if isinstance(v.get("max_ratio"), (int, float))]
        row["max_ratio"] = max(ratios) if ratios else None
        row["points"] = len(m.get("points") or []) or None
        row["engine_free"] = _engine_free_summary(checks)
    elif job.kind == CORRECTNESS and job.capability in SHARDING:
        # A sharding verdict is a stitched tensor's column error against the
        # coupled serial solve, one per shard configuration.
        verdicts = rec.get("verdicts") or {}
        row["verdicts"] = {name: {k: v.get(k) for k in
                                  ("passed", "max_error", "n_judged", "n_failed",
                                   "trajectory_max_err_over_peak")}
                           for name, v in verdicts.items()}
        errs = [v.get("max_error") for v in verdicts.values()
                if isinstance(v.get("max_error"), (int, float))]
        row["worst_column_err"] = max(errs) if errs else None
        params = m.get("parameters") or {}
        row["parameters"] = params.get("n")
        row["shard_plan"] = m.get("shard_plan")
    elif job.kind == CORRECTNESS and job.capability in DSMTS:
        # A DSMTS case's verdict is the suite's Z/Y test against its published
        # mean/sd, one result per case (bench.capabilities.dsmts).
        m = rec.get("measurements") or {}
        row["dsmts"] = {k: m.get(k) for k in
                        ("case", "synopsis", "replicates", "seed", "strict_pass",
                         "n_z_failures", "n_y_failures", "z_max", "y_max",
                         "annotations", "elapsed_sec")}
        row["verdicts"] = rec.get("verdicts") or {}
    elif job.kind == CORRECTNESS and job.capability in DISCONTINUITY:
        # A discontinuity case's runs on both engines, classed against the
        # suite's exact answer (bench.capabilities.discontinuity).
        m = rec.get("measurements") or {}
        row["discontinuity"] = {k: m.get(k) for k in
                                ("case", "family", "points", "counts", "passed",
                                 "known_marked", "known_wrong", "left_out_by_suite",
                                 "owes_refusal", "amici_coverage", "elapsed_sec")}
        row["verdicts"] = rec.get("verdicts") or {}
    elif job.kind == CORRECTNESS and job.capability in SENSITIVITY:
        # A sensitivity verdict is a column error (bench.sensitivity): the worst
        # column's difference over its scale, per reference. A reference whose
        # disagreement two other engines refute is named as such, not as a DIFF.
        verdicts = rec.get("verdicts") or {}
        row["verdicts"] = {name: {k: v.get(k) for k in
                                  ("passed", "max_error", "n_judged", "n_columns", "n_failed",
                                   "refuted_by", "params_judged", "params_failed")}
                           for name, v in verdicts.items()}
        errs = [v.get("max_error") for v in verdicts.values()
                if isinstance(v.get("max_error"), (int, float)) and "refuted_by" not in v]
        # Not "max_error": a row key ending in "_error" names a failed engine.
        row["worst_column_err"] = max(errs) if errs else None
        params = m.get("parameters") or {}
        row["parameters"] = params.get("n")
        row["convention"] = params.get("convention")
        row["parameters_excluded"] = params.get("excluded")
        # A configuration agrees when its columns do and, where they were also compared
        # (a sampled verdict), its likelihood and gradient.
        row["configurations"] = {
            name: {"passed": c.get("passed") and all(
                       (c.get(k) or {}).get("passed") is not False for k in ("llh", "gradient")),
                   "max_error": c.get("max_error")}
            for name, c in (m.get("configurations") or {}).items()}
        row["coverage"] = m.get("coverage")
        if m.get("sample"):
            # The columns were compared on a sample of the conditions, and the finite
            # differences moved a sample of the parameters.
            row["sample"] = {"conditions": len(m["sample"]["conditions"]),
                             "of_conditions": m["sample"]["of_conditions"],
                             "fd_parameters": len(m["sample"]["fd_parameters"]),
                             "of_parameters": m["sample"]["of_parameters"]}
            if m["sample"].get("gradient") == "the sampled conditions":
                # The gradient checks covered the sampled conditions too.
                row["sample"]["gradient"] = "sample"
        bn_steady = (m.get("steady_state") or {}).get("bngsim")
        if bn_steady:
            # Conditions measured at steady state: how many BNGsim solved, and where it
            # took their sensitivities from (steady_state, the time course its
            # refusal names, or none).
            row["steady_state"] = {k: bn_steady[k] for k in
                                   ("conditions", "solved", "refused", "sensitivities")
                                   if k in bn_steady}
        if m.get("protocol_phases"):
            row["phases"] = len(m["protocol_phases"])
        if m.get("references_agreement"):
            # BNGsim gave nothing to judge (it refused the protocol): whether the
            # references agree with each other, as evidence beside the outcome.
            row["references_agreement"] = {
                pair: {k: v.get(k) for k in ("passed", "max_error", "n_judged")}
                for pair, v in m["references_agreement"].items()}
    elif job.kind == CORRECTNESS:
        # One verdict of BNGsim against each reference engine. The table shows the
        # worst agreement across references (the hardest check the row passed) and
        # keeps the per-engine numbers for the JSON.
        verdicts = rec.get("verdicts") or {}
        row["verdicts"] = {name: {"max_err_over_peak": v.get("max_err_over_peak"),
                                  "max_rel": v.get("max_rel"), "n_cells": v.get("n_cells"),
                                  "passed": v.get("passed"),
                                  # Both halves of the gate, where the record has them
                                  # (one scored before the per-species check has neither).
                                  "vendored_passed": v.get("vendored_passed"),
                                  "species_check": _species_summary(v.get("species_check")),
                                  # Other references that refute its disagreement.
                                  **({"refuted_by": v["refuted_by"]}
                                     if v.get("refuted_by") else {})}
                           for name, v in verdicts.items()}
        # A refuted reference's error is its own, not BNGsim's: left out of the worst.
        judged = {n: v for n, v in verdicts.items() if not v.get("refuted_by")}
        peaks = [v.get("max_err_over_peak") for v in judged.values()
                 if v.get("max_err_over_peak") is not None]
        row["max_err_over_peak"] = max(peaks) if peaks else None
        row["worst_species"] = worst_species(judged)
    else:
        # Absolute time per engine (bngsim + each reference), with its bootstrap CI
        # and whether that engine reproduced its first run. A speedup is derived in
        # rendering against a baseline, never stored here (docs/DESIGN.md 6.3).
        repro = m.get("reproducibility") or {}
        reps = m.get("repetitions") or {}
        row.update(
            times=m.get("times") or {},
            reproducible={name: (r or {}).get("passed") for name, r in repro.items()},
            rounds=reps.get("rounds"),
            warmup_rounds=reps.get("warmup_rounds"),
            presim=_presim(m),
            bngsim_cold_seconds=m.get("bngsim_cold_seconds"),
            # Each engine's first solve, apart from its pre-sim and the warm median
            # (``_common.first_solves``); absent from a record that predates it.
            first_solve=m.get("first_solve") or {},
            reference_solver=((m.get("references") or {}).get("run_network") or {}).get("solver"),
            bngsim_config={k: (m.get("bngsim") or {}).get(k)
                           for k in ("codegen_backend", "linear_solver", "jacobian")},
        )
        if job.capability in SENSITIVITY:
            # Every BNGsim configuration and the plain solves are engines of their
            # own; the finite-difference baselines are derived from the plain solves.
            row.update(presim=_sens_presim(m), fd_baselines=m.get("fd_baselines") or {},
                       parameters=(m.get("parameters") or {}).get("n"),
                       convention=(m.get("parameters") or {}).get("convention"),
                       adjoint=m.get("adjoint"))
            if m.get("timed_once"):
                # Conditions each engine ran once, their seconds added to every round
                # of the others (sens_sbml.TIMED_ONCE).
                row["timed_once"] = {"conditions": len(m["timed_once"]["conditions"]),
                                     "seconds": m["timed_once"]["seconds"]}
        if job.capability in STOCHASTIC:
            # A timed repetition is an ensemble; the per-trajectory time is derived.
            row.update(timing_replicates=m.get("timing_replicates"),
                       times_per_trajectory=m.get("times_per_trajectory") or {},
                       bngsim_config={"propensity_backend":
                                      (m.get("bngsim") or {}).get("propensity_backend")})
            if m.get("solve_split"):
                # Each engine's own account of its solve, apart from its start-up.
                row["solve_split"] = m["solve_split"]
    # Any engine's failure is recorded under "<name>_error"; pass every one through,
    # plus the generic "error" of a job that failed before any engine ran.
    for k, val in rec.items():
        if k == "error" or k.endswith("_error"):
            if val:
                row[k] = val
    # A reference that does not apply to the model, with its reason: shown, never
    # counted as attempted.
    if rec.get("not_applicable"):
        row["not_applicable"] = dict(rec["not_applicable"])
    # Whatever else a capability reports, by its own hook (psa: per-N_c rows).
    extra = getattr(_capability(job.capability), "report_fields", None)
    if extra is not None:
        row.update(extra(job.kind, m))
    return row


def _capability(name: str):
    from .capabilities import CAPABILITIES

    return CAPABILITIES.get(name)


# Capabilities whose correctness verdict is a statistical test on ensembles.
STOCHASTIC = frozenset({"ssa", "psa", "nf"})
# Capabilities whose correctness verdict is a steady state's agreement, point by point.
STEADY = frozenset({"steady_state"})
# Capabilities whose correctness verdict is a sensitivity column error.
SENSITIVITY = frozenset({"sens"})
# BNGsim-only parameter sharding: its own correctness and timing tables.
SHARDING = frozenset({"sens_shard"})
# The DSMTS stochastic conformance cases: one Z/Y verdict per case.
DSMTS = frozenset({"dsmts"})
# bngsim's discontinuity suite: one case's runs on bngsim and AMICI.
DISCONTINUITY = frozenset({"discontinuity"})


def refuters(rec: dict[str, Any]) -> dict[str, list[str]]:
    """Each reference whose disagreement with BNGsim other references refute, and
    which: an ODE or sensitivity verdict's own ``refuted_by``."""
    verdicts = rec.get("verdicts") or {}
    return {name: list(v["refuted_by"]) for name, v in verdicts.items()
            if not v.get("passed") and v.get("refuted_by")}


def _p_value(v: dict[str, Any]) -> float | None:
    """A stochastic verdict's p-value, comparable to its alpha: the permutation
    p-value of a two-ensemble comparison, or the Bonferroni-adjusted one against
    exact moments (the smallest per-cell p-value, ``p_min``, for a record without it)."""
    p = v.get("p_value", v.get("p_min"))
    return p if isinstance(p, (int, float)) else None


def _species_summary(check: dict[str, Any] | None) -> dict[str, Any] | None:
    if not check:
        return None
    # ``n_judged`` travels with ``worst`` so a reader can reconcile a pass against the cell
    # it reports: species under ``ode.SPECIES_FLOOR_SIGNAL`` floors are not judged when
    # another species clears them (when none does, every species is), so ``worst`` is
    # always a judged species.
    return {k: check.get(k) for k in ("passed", "n_fail", "n_species", "n_at_floor", "tol",
                                      "floor", "floor_signal", "n_judged", "failing", "worst")}


def _engine_free_summary(check: dict[str, Any] | None) -> dict[str, Any] | None:
    """A steady state's engine-free checks (residual, conservation) without their
    per-point lists."""
    if not check:
        return None
    out: dict[str, Any] = {"passed": check.get("passed"), "evaluated": check.get("evaluated")}
    for part in ("residual", "conservation"):
        c = check.get(part)
        if isinstance(c, dict):
            out[part] = {k: c[k] for k in ("passed", "max", "tol", "worst_point",
                                           "worst_species", "n_laws", "reason") if k in c}
    if check.get("reason"):
        out["reason"] = check["reason"]
    return out


def worst_species(verdicts: dict[str, Any]) -> dict[str, Any] | None:
    """The species closest to (or furthest past) what the per-species check allows,
    over every reference: its name, the reference, its error, its peak, and what it
    was allowed (``allowed``: the larger of the check's tolerance times its peak and
    the atol floor). None when no verdict carries a per-species check."""
    best = None
    for name, v in verdicts.items():
        w = ((v or {}).get("species_check") or {}).get("worst")
        if w and (best is None or (w.get("score") or 0) > (best.get("score") or 0)):
            best = {**w, "reference": name,
                    "floor": (v.get("species_check") or {}).get("floor")}
    return best


def gather(
    jobs: list[Job],
    results_dir: str | Path,
    reports_dir: str | Path,
    fingerprints: dict[str, dict[str, Any]],
) -> dict[str, list[dict[str, Any]]]:
    reports: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_id = {j.id: j for j in jobs}
    for job in jobs:
        rec = read_result(results_dir, job)
        unmet = (unmet_requirement(job, results_dir, fingerprints, by_id)
                 if job.kind == TIMING else None)
        if unmet is not None:
            row = withheld_row(job, rec, unmet, results_dir, by_id)
            if row is not None:
                reports[f"{job.capability}-{job.kind}"].append(row)
            continue
        if rec is None:
            continue
        current = rec.get("key") == freshness_key(job, fingerprints[job.kind])
        reports[f"{job.capability}-{job.kind}"].append(_row(job, rec, current))
    out = Path(reports_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in reports.items():
        (out / f"{name}.json").write_text(json.dumps(rows, indent=2, default=str) + "\n",
                                          encoding="utf-8")
    (out / "summary.md").write_text(render(reports), encoding="utf-8")
    return dict(reports)


# The outcome a gathered (or published) timing row reads when its numbers are
# withheld: not a job outcome, but the report's refusal to show one.
WITHHELD = "WITHHELD"
# The outcome of a published job that has no result yet: a partial snapshot
# (``bench publish --allow-partial``) lists it, with no numbers and no record.
PENDING = "PENDING"


def withheld_row(job: Job, rec: dict[str, Any] | None, unmet: tuple[str, str],
                 results_dir: str | Path, by_id: dict[str, Job]) -> dict[str, Any] | None:
    """The row of a timing job whose correctness result does not let it run: its
    problem and size, ``outcome`` WITHHELD and the reason (``withheld``, e.g.
    ``"correctness DIFF"``), and none of its numbers, even where an earlier run left
    a timing record. ``current`` is whether that is final: true when a current
    correctness result blocks the timing, false when the correctness result is
    missing or stale, so the row may still change. None when there is neither a
    timing record nor a correctness outcome to report (nothing was decided)."""
    state, reason = unmet
    req = by_id.get(job.requires or "")
    req_rec = read_result(results_dir, req) if req is not None else None
    if rec is None and state != "blocked":
        return None
    m = (req_rec or {}).get("measurements") or (rec or {}).get("measurements") or {}
    return {"job_id": job.id, "problem": job.problem, "setting": job.setting,
            "outcome": WITHHELD, "withheld": reason, "current": state == "blocked",
            "network": m.get("network")}


def _fmt(x: Any, spec: str) -> str:
    return "" if x is None else format(x, spec)


def _sec(x: Any) -> str:
    """Seconds at four significant figures, so a millisecond solve reads as
    ``0.001108`` and not ``0.00``. The run-to-run spread (the CI) bounds the real
    precision; this just stops the renderer from throwing digits away."""
    return "" if x is None else f"{x:.4g}"


# Pre-simulation cost: the one-time load/build an engine pays before the timed solve,
# its own code generation (AMICI compiles SBML->C++, BNGsim its right-hand side) and
# load, the same parts for every engine. It is reported beside the solve time because a
# small solve can hide a large build -- the re-simulation claim (docs/DESIGN.md 1, 7.3).
_PRESIM_PARTS = ("codegen_seconds", "load_seconds")
# The shared input step, timed beside BNGsim's pre-sim but in no engine's: BNG2.pl
# generating the network every engine reads (the .net, or the SBML exported from it),
# or, network-free, writing the BNG-XML BNGsim reads (NFsim's BNG2.pl runs
# write it inside every trajectory).
INPUT_PARTS = ("netgen_seconds", "xml_seconds")


def _presim(m: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Per-engine pre-simulation breakdown, pulled from the timing measurements.

    Each entry carries the engine's recorded ``role`` (``engine_roles``), so the
    renderer can tell an engine whose load is genuinely folded into every solve
    (``fresh subprocess``: run_network) from one whose pre-sim number is missing."""
    roles = m.get("engine_roles") or {}
    bng = m.get("bngsim") or {}
    out: dict[str, dict[str, Any]] = {
        "bngsim": {
            "netgen_seconds": m.get("netgen_seconds"),
            "xml_seconds": m.get("xml_seconds"),
            "codegen_seconds": bng.get("codegen_seconds"),
            "load_seconds": bng.get("load_seconds"),
            "backend": bng.get("codegen_backend") or bng.get("propensity_backend"),
            "role": roles.get("bngsim"),
        }
    }
    for name, rv in (m.get("references") or {}).items():
        rv = rv or {}
        out[name] = {
            "codegen_seconds": rv.get("codegen_seconds"),
            "load_seconds": rv.get("load_seconds"),
            "role": roles.get(name),
        }
        if rv.get("startup_seconds") is not None:
            out[name]["startup_seconds"] = rv["startup_seconds"]
        out[name].update(codegen_from(rv))
    return out


# Where an engine's codegen_seconds come from (``codegen_from``): its compile in this
# job, or a stored build's, measured when that build was made (bench.amici_cache).
COMPILED, STORED_BUILD = "compiled", "stored build"


def codegen_from(config: dict[str, Any] | None) -> dict[str, Any]:
    """``codegen_from`` (``compiled`` or ``stored build``) and, for a stored build,
    ``codegen_built_on`` (the CPU it was built on), from an engine's config; empty for
    an engine that does not say (every one but AMICI, and AMICI before December 2026)."""
    source = (config or {}).get("codegen_seconds_source")
    if source == "measured":
        return {"codegen_from": COMPILED}
    if source == "cache":
        return {"codegen_from": STORED_BUILD,
                "codegen_built_on": ((config or {}).get("codegen_build") or {}).get("cpu_model")}
    return {}


def _sens_presim(m: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """``_presim`` for a sensitivity timing: each BNGsim configuration and the plain
    BNGsim solve have their own load and compile, recorded under ``configurations``."""
    out = _presim(m)
    roles = m.get("engine_roles") or {}
    for name, c in (m.get("configurations") or {}).items():
        c = c or {}
        out[name] = {"codegen_seconds": c.get("codegen_seconds"),
                     "load_seconds": c.get("load_seconds"),
                     "backend": c.get("codegen_backend"), "role": roles.get(name)}
    # A gradient engine runs on the build of the engine it is a view of (BNGsim's
    # sensitivity build, AMICI's model; in the N_p sweep, AMICI's forward gradient's):
    # its pre-sim cost is that build's.
    for name, built_by in (("bngsim_gradient", ("bngsim",)),
                           ("bngsim_sharded_gradient", ("bngsim",)),
                           ("amici_adjoint", ("amici", "amici_gradient"))):
        source = next((b for b in built_by if b in out), None)
        if name in roles and source is not None:
            out[name] = {**out[source], "role": roles.get(name)}
    return out


# The role ``run_timing`` records for an engine run as a fresh process per solve: its
# load is inside every timed rep, so there is no separate pre-sim number to report.
_FRESH_SUBPROCESS = "fresh subprocess"
# The same for an in-process engine that reads its input again in every run (BNG3:
# ``capabilities._common.READS_INPUT_EACH_RUN``).
_READS_INPUT_EACH_RUN = "in-process, reads the .net in every run"
_IN_SIM = "in sim"


def _presim_total(d: dict[str, Any] | None) -> float | None:
    """An engine's pre-sim, its code generation plus its load. None for a build taken
    from the store of compiled models: its compile seconds were measured where and when
    it was made, its load here, so their sum is no one measurement (the parts are still
    reported, the compile labelled: ``codegen_from``, ``codegen_built_on``)."""
    if not d or d.get("codegen_from") == STORED_BUILD:
        return None
    vals = [d.get(k) for k in _PRESIM_PARTS]
    vals = [v for v in vals if isinstance(v, (int, float))]
    return sum(vals) if vals else None


def input_seconds(d: dict[str, Any] | None) -> tuple[str, float] | None:
    """The shared input step recorded beside an engine's pre-sim (``INPUT_PARTS``), as
    (its name, seconds), or None."""
    for key in INPUT_PARTS:
        v = (d or {}).get(key)
        if isinstance(v, (int, float)):
            return key[: -len("_seconds")], float(v)
    return None


def _presim_cells(d: dict[str, Any] | None) -> tuple[str, str]:
    """The (total, breakdown) pre-sim cells for one engine. A fresh-subprocess engine
    is labelled, not given an invented split; a missing number stays blank. The shared
    input step is named after the parts, outside the total."""
    if d and d.get("role") == _FRESH_SUBPROCESS:
        return _IN_SIM, "fresh subprocess per rep"
    if d and d.get("role") == _READS_INPUT_EACH_RUN:
        return _IN_SIM, "reads the .net in every rep"
    parts = []
    for key in _PRESIM_PARTS:
        v = (d or {}).get(key)
        if isinstance(v, (int, float)):
            label = key[: -len("_seconds")]
            if key == "codegen_seconds" and (d or {}).get("backend"):
                label += f" [{d['backend']}]"
            if key == "codegen_seconds" and (d or {}).get("codegen_from") == STORED_BUILD:
                label += f" [{STORED_BUILD}" + (
                    f", built on {d['codegen_built_on']}]" if d.get("codegen_built_on") else "]")
            parts.append(f"{label} {_sec(v)}")
    text = " + ".join(parts)
    shared = input_seconds(d)
    if shared:
        text += f"; shared input, not in it: {shared[0]} {_sec(shared[1])}"
    if isinstance((d or {}).get("startup_seconds"), (int, float)):
        text += f"; its process's start-up, not in it: {_sec(d['startup_seconds'])}"
    return _sec(_presim_total(d)), text


# The derived-speedup baseline: the reference every other engine's time is divided
# against. run_network is the trusted dense oracle and the historical baseline, so
# a reader sees "how much faster than run_network" without a stored ratio (6.3).
SPEEDUP_BASELINE = "run_network"
# A capability whose references do not include run_network, or for which it is not
# the tool of record, names its own: the network-free one divides by standalone
# NFsim, the network-free engine of record; forward sensitivities by AMICI, the
# standard forward-sensitivity tool (run_network there is a plain solve, the unit of
# a finite-difference gradient).
SPEEDUP_BASELINES = {"nf": "nfsim", "sens": "amici", "sens_shard": "serial"}


# What each engine of a timing computes, so a time is compared only with one that
# computed the same thing. In every capability but ``sens`` each engine computes the
# capability's own output (a trajectory, a steady state, an ensemble), named by the
# capability. A sensitivity timing also times what is not a sensitivity solve: a plain
# solve (the unit of a finite-difference gradient) and the gradient of a
# log-likelihood (one derivative per parameter of one number, not the sensitivity
# matrix). The finite-difference rows ``bench publish`` derives from the plain solves
# compute the sensitivities, by central differences.
SENSITIVITIES, LLH_GRADIENT, PLAIN_SOLVE = "sensitivities", "llh_gradient", "plain_solve"
SENS_QUANTITIES = {
    "bngsim": SENSITIVITIES, "bngsim_simultaneous": SENSITIVITIES,
    "amici": SENSITIVITIES, "copasi": SENSITIVITIES,
    "bngsim_gradient": LLH_GRADIENT, "amici_adjoint": LLH_GRADIENT,
    # The N_p sweep's other rows (bench.capabilities.sens_np).
    "bngsim_simultaneous_gradient": LLH_GRADIENT, "amici_gradient": LLH_GRADIENT,
    # Its sharded points' (bench.capabilities.sens_np_shard).
    "bngsim_sharded_gradient": LLH_GRADIENT,
    "bngsim_ode": PLAIN_SOLVE, "run_network": PLAIN_SOLVE, "roadrunner": PLAIN_SOLVE,
}
# The finite-difference gradient derived from each plain solve: 2N of them. Not the
# correctness references fd_roadrunner and run_network_fd, which take steps h and h/2
# (4N solves) at tighter tolerances, so named apart from them.
FD_SUFFIX = "_central_fd"
SENS_QUANTITIES.update({f"{plain}{FD_SUFFIX}": SENSITIVITIES
                        for plain, q in list(SENS_QUANTITIES.items()) if q == PLAIN_SOLVE})


# A speedup divides BNGsim's time by another engine's time of the same quantity
# (``timing_quantity``), whatever the method, and the tables name the method: a
# finite-difference gradient is how a libRoadRunner or run_network user gets the same
# sensitivities, AMICI's adjoint another way to the same gradient, and network-free,
# standalone NFsim divides both BNGsim settings (nf_reject, the NFsim vendored in BNGsim;
# nf_exact, RuleMonkey in BNGsim).


def timing_quantity(capability: str, engine: str) -> str | None:
    """What ``engine`` computes in a ``capability`` timing (``SENS_QUANTITIES``); None
    for a sensitivity engine not in the table, which nothing should be compared with."""
    if capability in SHARDING:
        return PLAIN_SOLVE if engine == "base" else SENSITIVITIES
    if capability not in SENSITIVITY:
        return capability
    return SENS_QUANTITIES.get(engine.split("@", 1)[0])


def _engine_order(rows: list[dict[str, Any]]) -> list[str]:
    """Every engine seen across the timing rows, BNGsim first then references in
    first-seen order, so the per-engine table has a stable column set."""
    order: list[str] = ["bngsim"]
    for r in rows:
        for name in (r.get("times") or {}):
            if name not in order:
                order.append(name)
    return order


def render(reports: dict[str, list[dict[str, Any]]]) -> str:
    lines = ["# Results summary", ""]
    for name in sorted(reports):
        rows = reports[name]
        counts = Counter(r["outcome"] for r in rows)
        stale = sum(1 for r in rows if not r["current"])
        tally = ", ".join(f"{k} {v}" for k, v in sorted(counts.items()))
        lines += [f"## {name}", "", tally + (f" ({stale} not current)" if stale else ""), ""]
        capability = name.rsplit("-", 1)[0]
        stochastic = capability in STOCHASTIC
        if name.endswith(CORRECTNESS):
            if capability in SHARDING:
                lines += _sens_correctness_table(rows)
            elif capability in DISCONTINUITY:
                lines += _discontinuity_correctness_table(rows)
            elif capability in DSMTS:
                lines += _dsmts_correctness_table(rows)
            elif capability in SENSITIVITY:
                lines += _sens_correctness_table(rows)
            elif capability in STEADY:
                lines += _steady_correctness_table(rows)
            else:
                lines += (_stochastic_correctness_table(rows) if stochastic
                          else _correctness_table(rows))
        elif name.endswith(TIMING):
            lines += _timing_table(rows, per_trajectory=stochastic,
                                   baseline=SPEEDUP_BASELINES.get(capability, SPEEDUP_BASELINE),
                                   capability=capability)
            if capability in SHARDING:
                pass  # the sharding table below is the like-for-like view
            elif capability in SENSITIVITY:
                lines += ["", f"*x {SPEEDUP_BASELINES['sens']}* divides sensitivities by "
                          "sensitivities only: a plain solve (the unit of a finite-difference "
                          "gradient) and a log-likelihood gradient compute something else, "
                          "and the tables below put each beside its like."]
                lines += _fd_baseline_table(rows)
                lines += _gradient_table(rows)
        extra = getattr(_capability(capability), "report_lines", None)
        if extra is not None:
            lines += extra(name.rsplit("-", 1)[1], rows)
        lines.append("")
    return "\n".join(lines)


def _errored_engines(r: dict[str, Any]) -> set[str]:
    """References that failed to run, recorded as ``<name>_error`` (not the generic
    job-level ``error``)."""
    return {k[: -len("_error")] for k in r
            if k.endswith("_error") and k != "error" and r.get(k)}


def _why(r: dict[str, Any], name: str) -> str:
    """How a reference failed to run: ``timeout`` (a budget ran out -- its per-engine
    budget, or a build wall inside it), ``n/a`` (it cannot simulate this model
    faithfully, so it was not run) or ``crash`` (anything else)."""
    from .capabilities._common import budget_expired, declined

    err = str(r.get(f"{name}_error") or "")
    if budget_expired(err):
        return "timeout"
    return "n/a" if declined(err) else "crash"


def reference_agreement(r: dict[str, Any]) -> str:
    """BNGsim's agreement with its references as one derived label, beside (never
    instead of) the outcome enum: ``FULL 4/4`` when every reference ran and agreed;
    ``PARTIAL 3/4 (copasi: crash)`` when the only shortfall is a reference that failed
    to run; ``DIFF 3/4 (roadrunner: diff)`` when a reference ran and disagreed. ``n/m``
    is agreed / attempted, where a crashed reference counts as attempted. A reference
    that does not apply to the model is named (``run_network: n/a``) but not counted.
    Blank when no reference was attempted (e.g. the job failed before any engine
    ran)."""
    verdicts = r.get("verdicts") or {}
    crashed = _errored_engines(r) - set(verdicts)
    attempted = len(verdicts) + len(crashed)
    if not attempted:
        return ""
    passed = sum(1 for v in verdicts.values() if v.get("passed"))
    # A reference whose disagreement other references refute (``refuters``) failed,
    # as a crash did: it is not a DIFF of BNGsim.
    refuted = sorted(set(refuters(r)) | {name for name, v in verdicts.items()
                                         if not v.get("passed") and v.get("refuted_by")})
    diffs = sorted(name for name, v in verdicts.items()
                   if not v.get("passed") and name not in refuted)
    misses = sorted([(name, _why(r, name)) for name in crashed]
                    + [(name, "diff") for name in diffs]
                    + [(name, "refuted") for name in refuted]
                    + [(name, "n/a") for name in (r.get("not_applicable") or {})])
    label = "DIFF" if diffs else ("PARTIAL" if crashed or refuted else "FULL")
    named = f" ({', '.join(f'{n}: {why}' for n, why in misses)})" if misses else ""
    return f"{label} {passed}/{attempted}{named}"


def _correctness_table(rows: list[dict[str, Any]]) -> list[str]:
    """One row per problem: the outcome enum, BNGsim's agreement with its references
    (``FULL 4/4`` / ``PARTIAL 3/4 (copasi: crash)``, see ``reference_agreement``), the
    worst agreement, and each reference individually -- ``ok``, ``DIFF`` (ran but
    disagreed), ``crash`` (failed to run) or ``n/a`` (does not apply to the model). A
    single broken reference no longer hides the others behind one
    ``REFERENCE_FAILED``."""
    refs = sorted({name for r in rows for name in (r.get("verdicts") or {})}
                  | {name for r in rows for name in _errored_engines(r)}
                  | {name for r in rows for name in (r.get("not_applicable") or {})})
    header = ["problem", "species", "outcome", "references", "max error / peak",
              "worst species", *(f"vs {name}" for name in refs), "current"]
    lines = ["| " + " | ".join(header) + " |",
             "|---|---:|---|---|---:|---|" + "---|" * len(refs) + "--|"]
    for r in rows:
        sp = (r.get("network") or {}).get("species")
        verdicts = r.get("verdicts") or {}
        errs = _errored_engines(r)
        cells = []
        for name in refs:
            v = verdicts.get(name)
            if v is not None:
                cells.append(_verdict_cell(v))
            elif name in errs:
                cells.append(_why(r, name))
            elif name in (r.get("not_applicable") or {}):
                cells.append("n/a")
            else:
                cells.append("")
        lines.append("| " + " | ".join([
            r["problem"], _fmt(sp, "d"), r["outcome"], reference_agreement(r),
            _fmt(r.get("max_err_over_peak"), ".2e"), _worst_cell(r.get("worst_species")),
            *cells, "yes" if r["current"] else "no",
        ]) + " |")
    lines += ["", "*max error / peak*: the worst disagreement over every reference not "
              "refuted, as a fraction of the reference's own peak of that species (1.0 where "
              "one engine holds a species at zero and the other reports round-off). *worst "
              "species*: the species nearest to failing the per-species check, over the same "
              "references: "
              "its worst error as a fraction of its own peak over both engines or, where "
              "the species is so small that the check's atol floor sets what it may be "
              "off by, as a percentage of that floor. A reference passes only "
              "when bngsim's vendored verdict AND the per-species check both pass; *DIFF "
              "(species)*, *DIFF (vendored)* or *DIFF (both)* says which failed. *refuted*: "
              "the reference disagreed with BNGsim, while at least two others agree with "
              "BNGsim and disagree with it, and none agrees with it."]
    return lines


def _problem_cell(r: dict[str, Any]) -> str:
    """The problem, with its setting where a capability runs more than one (the
    network-free ``nf_reject`` and ``nf_exact``); ``auto`` is left unsaid."""
    setting = r.get("setting")
    return r["problem"] + (f" [{setting}]" if setting not in (None, "", "auto") else "")


def _stochastic_correctness_table(rows: list[dict[str, Any]]) -> list[str]:
    """One row per problem, as ``_correctness_table`` but for a statistical verdict:
    the smallest p-value over the comparisons beside the outcome and the agreement
    label, the ensemble size, and each comparison's result with its p-value --
    ``ok (p 0.41)``, ``DIFF (p 0.0005)``, ``refuted`` (a network-free reference of
    BNGsim's own lineage alone disagreed), or why a reference did not run. A
    comparison fails when its p-value is at most alpha (in the JSON row)."""
    refs = sorted({name for r in rows for name in (r.get("verdicts") or {})}
                  | {name for r in rows for name in _errored_engines(r)})
    header = ["problem", "species", "outcome", "references", "min p", "replicates",
              *(f"vs {name}" for name in refs), "current"]
    lines = ["| " + " | ".join(header) + " |",
             "|---|---:|---|---|---:|---:|" + "---|" * len(refs) + "--|"]
    for r in rows:
        sp = (r.get("network") or {}).get("species")
        verdicts = r.get("verdicts") or {}
        errs = _errored_engines(r)
        cells = []
        for name in refs:
            v = verdicts.get(name)
            if v is not None:
                p = v.get("p_value")
                cells.append(("ok" if v.get("passed") else
                              "refuted" if v.get("refuted_by") else "DIFF")
                             + (f" (p {p:.2g})" if p is not None else ""))
            elif name in errs:
                cells.append(_why(r, name))
            else:
                cells.append("")
        lines.append("| " + " | ".join([
            _problem_cell(r), _fmt(sp, "d"), r["outcome"], reference_agreement(r),
            _fmt(r.get("min_p_value"), ".2g"), _fmt(r.get("replicates"), "d"), *cells,
            "yes" if r["current"] else "no",
        ]) + " |")
    return lines


def _steady_correctness_table(rows: list[dict[str, Any]]) -> list[str]:
    """One row per problem, as ``_correctness_table`` but for a steady state: the
    number of points, the worst agreement over the references, each reference's
    result -- ``ok``, ``DIFF (k/n points)``, or why it was not scored -- and BNGsim's
    own state against the engine-free checks."""
    refs = sorted(({name for r in rows for name in (r.get("verdicts") or {})}
                   | {name for r in rows for name in _errored_engines(r)}) - {"bngsim"})
    header = ["problem", "species", "points", "outcome", "references", "worst ratio",
              *(f"vs {name}" for name in refs), "engine-free", "current"]
    lines = ["| " + " | ".join(header) + " |",
             "|---|---:|---:|---|---|---:|" + "---|" * len(refs) + "---|--|"]
    for r in rows:
        sp = (r.get("network") or {}).get("species")
        verdicts = r.get("verdicts") or {}
        errs = _errored_engines(r)
        cells = []
        for name in refs:
            v = verdicts.get(name)
            if v is not None:
                agreed, n = v.get("points_agreed"), v.get("points")
                cells.append("ok" if v.get("passed") else
                             f"DIFF ({agreed}/{n} points)" if isinstance(agreed, int)
                             and isinstance(n, int) else "DIFF")
            elif name in errs:
                cells.append(_why(r, name))
            else:
                cells.append("")
        lines.append("| " + " | ".join([
            r["problem"], _fmt(sp, "d"), _fmt(r.get("points"), "d"), r["outcome"],
            reference_agreement(r), _fmt(r.get("max_ratio"), ".3g"), *cells,
            _engine_free_cell(r.get("engine_free")), "yes" if r["current"] else "no",
        ]) + " |")
    lines += ["", "*worst ratio*: over every reference and every point, the worst species' "
              "distance from the reference's state as a fraction of what the verdict allows "
              "it (bench.capabilities.steady); a reference agrees when it is at most 1 at "
              "every point, and *DIFF (k/n points)* says at how many it was. *engine-free*: "
              "BNGsim's state against the harness's own checks of the .net, which involve no "
              "engine: each species' net rate a vanishing part of its gross flux "
              "(*residual*), and every conservation law's initial total kept "
              "(*conservation*). *crash*: the reference failed, or did not answer the "
              "question -- it did not settle, its state fails an engine-free check, or it "
              "returned a root the integration from the initial state does not reach -- so "
              "it was not scored (its reason is in the JSON row); *timeout*: it ran past its "
              "per-engine wall budget."]
    return lines


def _engine_free_cell(c: dict[str, Any] | None) -> str:
    if not c:
        return ""
    if c.get("evaluated") is False:
        return "not evaluated"
    if c.get("passed"):
        return "ok"
    failed = [part for part in ("residual", "conservation")
              if (c.get(part) or {}).get("passed") is False]
    return f"FAIL ({', '.join(failed)})" if failed else "FAIL"


def failed_check(v: dict[str, Any]) -> str | None:
    """Which half of the ODE correctness gate a failed verdict failed: ``vendored``
    (bngsim's deterministic verdict), ``species`` (the per-species check) or
    ``both``. None when it passed, or when its record does not carry both halves."""
    if v.get("passed"):
        return None
    vendored = v.get("vendored_passed")
    species = (v.get("species_check") or {}).get("passed")
    if vendored is None or species is None:
        return None
    if not vendored and not species:
        return "both"
    return "species" if vendored else "vendored"


def _verdict_cell(v: dict[str, Any]) -> str:
    """``ok``, ``refuted`` (other references refute its disagreement), or ``DIFF``
    with which half of the gate failed, where the record has both halves."""
    if v.get("passed"):
        return "ok"
    if v.get("refuted_by"):
        return "refuted"
    half = failed_check(v)
    return f"DIFF ({half})" if half else "DIFF"


def _short(name: str, n: int = 40) -> str:
    return name if len(name) <= n else name[: n - 1] + "…"


def _worst_cell(w: dict[str, Any] | None) -> str:
    """The worst species as ``<name> (<reference>) 3.1e-02 of peak``, or, where
    the atol floor set what it was allowed, its error as a percentage of that floor."""
    if not w:
        return ""
    where = f"`{_short(str(w.get('species')))}` ({w.get('reference')})"
    floor, peak, err = w.get("floor"), w.get("peak"), w.get("err")
    if floor and w.get("allowed") == floor and err is not None:
        return f"{where} {err / floor * 100:.2g}% of floor"
    if peak and err is not None:
        return f"{where} {err / peak:.1e} of peak"
    return where


def _timing_table(rows: list[dict[str, Any]], *, per_trajectory: bool = False,
                  baseline: str = SPEEDUP_BASELINE, capability: str = "") -> list[str]:
    """One row per (problem, engine): the one-time pre-sim cost (load/compile) and its
    breakdown beside the per-solve median time with its bootstrap CI, whether the
    engine reproduced its first run, and a derived speedup versus the baseline
    reference. Two numbers, not one: a fast solve can sit behind a slow build (AMICI
    compiles SBML->C++), and the fitting-loop amortization argument needs both. A
    reference that crashed during timing gets a row saying so rather than vanishing.
    Absolute times are the artifact; the speedup is a view (docs/DESIGN.md 6.3, 7.3)."""
    engines = _engine_order(rows)
    # A stochastic timing's repetition is an ensemble: label it so, and add the
    # derived time per trajectory beside it.
    unit = "ensemble" if per_trajectory else "sim"
    # Where the engines report their own solve time (network-free), it is shown per
    # trajectory beside the wall time, which for a subprocess holds its start-up.
    solve = per_trajectory and any(r.get("solve_split") for r in rows)
    header = ["problem", "species", "engine", "outcome", "pre-sim (s)",
              "pre-sim parts (s)", f"{unit} median (s)", f"{unit} 95% CI (s)",
              *(["per trajectory (s)"] if per_trajectory else []),
              *(["solve per trajectory (s)"] if solve else []),
              f"x {baseline}", "reproducible", "rounds", "current"]
    lines = ["| " + " | ".join(header) + " |",
             "|---|---:|---|---|---:|---|---:|---|" + ("---:|" if per_trajectory else "")
             + ("---:|" if solve else "") + "---:|---|---:|---|"]
    for r in rows:
        sp = (r.get("network") or {}).get("species")
        if r.get("withheld"):
            # No numbers, only why: the correctness result does not let it be timed.
            lines.append("| " + " | ".join([
                _problem_cell(r), _fmt(sp, "d"), "", r["outcome"], "", "",
                f"withheld: {r['withheld']}", "", *([""] if per_trajectory else []),
                *([""] if solve else []), "", "", "", "yes" if r["current"] else "no",
            ]) + " |")
            continue
        times = r.get("times") or {}
        per_traj = r.get("times_per_trajectory") or {}
        presim = r.get("presim") or {}
        repro = r.get("reproducible") or {}
        # A derived number is only trusted when the job passed; a NOT_REPRODUCIBLE
        # (or failed) row would otherwise publish a speedup against times it distrusts.
        trusted = r.get("outcome") == "PASS"
        base_engine = baseline
        base = (times.get(base_engine) or {}).get("median_seconds") if trusted else None
        split = r.get("solve_split") or {}
        k = r.get("timing_replicates")
        for engine in engines:
            t = times.get(engine)
            if not t:
                continue
            median = t.get("median_seconds")
            ci = (f"{_sec(t.get('ci_low'))}–{_sec(t.get('ci_high'))}"
                  if trusted and t.get("ci_low") is not None else "")
            same = (timing_quantity(capability, engine) is not None
                    and timing_quantity(capability, engine)
                    == timing_quantity(capability, base_engine))
            speed = (base / median if trusted and same and base and median else None)
            rep = repro.get(engine)
            total, parts = _presim_cells(presim.get(engine))
            lines.append("| " + " | ".join([
                _problem_cell(r), _fmt(sp, "d"), engine, r["outcome"],
                total, parts, _sec(median), ci,
                *([_sec((per_traj.get(engine) or {}).get("median_seconds"))]
                  if per_trajectory else []),
                *([_sec((split.get(engine) or {}).get("solve_seconds") / k
                        if (split.get(engine) or {}).get("solve_seconds") is not None and k
                        else None)] if solve else []),
                _fmt(speed, ".2f"),
                "" if rep is None else ("yes" if rep else "NO"),
                _fmt(r.get("rounds"), "d"), "yes" if r["current"] else "no",
            ]) + " |")
        for engine in sorted(_errored_engines(r) - set(times)):
            lines.append("| " + " | ".join([
                _problem_cell(r), _fmt(sp, "d"), engine, r["outcome"], "", "", _why(r, engine),
                "", *([""] if per_trajectory else []), *([""] if solve else []), "", "", "",
                "yes" if r["current"] else "no",
            ]) + " |")
        for engine in sorted(set(r.get("not_applicable") or {}) - set(times)):
            lines.append("| " + " | ".join([
                _problem_cell(r), _fmt(sp, "d"), engine, r["outcome"], "", "", "n/a",
                "", *([""] if per_trajectory else []), *([""] if solve else []), "", "", "",
                "yes" if r["current"] else "no",
            ]) + " |")
    lines += ["", "Times in seconds. *pre-sim* is the one-time load/build before the "
              "timed solve, measured once (cold), so it has no CI: every engine's own "
              "codegen [backend] + load. The shared input step (BNG2.pl's network "
              "generation, *netgen*, or network-free its BNG-XML, *xml*), which every "
              "engine's input comes from, is named beside bngsim's parts and is in no "
              "engine's pre-sim. A codegen marked *[stored build]* is AMICI's compile "
              "as measured when that build was made (on the CPU named), reused from the "
              "store of compiled models; its load was measured here, and no pre-sim "
              "total is made of the two. *in sim*: "
              "the engine runs as a fresh subprocess per solve (run_network), or reads "
              "its .net again in every solve (BNG3), so its load is inside "
              "every sim rep. *sim* is the warm-solve median over the rounds, with a "
              "bootstrap 95% CI; *crash*: the reference failed to run and was dropped "
              "from the timed set (its error is in the JSON row); *timeout*: it ran "
              "past its per-engine wall budget in the correctness job, so it was not "
              "timed; *n/a*: the engine does not apply to the model (its reason is in "
              "the JSON row). *WITHHELD*: a timing is shown only beside a current PASS or "
              "REFERENCE_FAILED correctness result; the row says why it is not (e.g. "
              "*correctness DIFF*), and none of its numbers are shown."]
    if per_trajectory:
        n = sorted({r.get("timing_replicates") for r in rows if r.get("timing_replicates")})
        lines += ["", "A timed repetition is an *ensemble* of "
                  + (" / ".join(map(str, n)) if n else "N")
                  + " trajectories, from the same seeds every round, so every round must "
                  "reproduce the first; *per trajectory* is the ensemble median divided by "
                  "the ensemble size. For bngsim, *codegen* is building the SSA simulator, "
                  "which compiles the propensities where it can [cc]. *n/a*: the reference "
                  "cannot simulate this model's exact SSA, so it was not run."]
    if solve:
        lines += ["", "*solve per trajectory* is each engine's own account of its solve, apart "
                  "from its start-up: bngsim's session simulate calls (wall), NFsim's "
                  "reported simulation CPU time. For a "
                  "network-free bngsim, *xml* is BNG2.pl writing the BNG-XML and *load* "
                  "building the session from it; NFsim's runs are BNG2.pl processes, which "
                  "parse the model and write the XML for every trajectory."]
    return lines


def _sens_references_cell(r: dict[str, Any]) -> str:
    """``reference_agreement``, or, where BNGsim refused the protocol and so has no
    verdict, whether the references agree with each other (their worst column)."""
    agree = r.get("references_agreement")
    if not agree:
        return reference_agreement({k: v for k, v in r.items() if k != "bngsim_error"})
    errs = [v.get("max_error") for v in agree.values() if isinstance(v.get("max_error"), (int, float))]
    word = "agree" if all(v.get("passed") for v in agree.values()) else "disagree"
    return f"references {word} with each other" + (f" ({max(errs):.2g})" if errs else "")


def _discontinuity_correctness_table(rows: list[dict[str, Any]]) -> list[str]:
    """One row per discontinuity case: each engine's classes against the exact
    answer, bngsim's known-wrong marks, and the points bngsim's nightly leaves out."""
    lines = [("| case | family | outcome | bngsim right | bngsim wrong silent | "
              "AMICI right | AMICI answered, no answer | known wrong | left out | current |"),
             "|---|---|---|---:|---:|---:|---:|---:|---:|---|"]
    for r in rows:
        d = r.get("discontinuity") or {}
        counts = d.get("counts") or {}
        b = counts.get("bngsim") or {}
        a = counts.get("amici") or {}
        left = (d.get("left_out_by_suite") or {}).get("points")
        lines.append("| " + " | ".join([
            str(d.get("case") or r["problem"]), str(d.get("family") or ""),
            r["outcome"], _fmt(b.get("right"), "d"), _fmt(b.get("wrong_silent"), "d"),
            _fmt(a.get("right"), "d"), _fmt(a.get("answered_where_none_exists"), "d"),
            _fmt(d.get("known_wrong"), "d"), _fmt(left, "d"),
            "yes" if r["current"] else "no",
        ]) + " |")
    lines += ["", ("*known wrong*: bngsim runs that are wrong (or refused) where the suite "
                   "marks a known bngsim issue. *left out*: points per engine that bngsim's "
                   "own nightly leaves out because their outcome depends on the step "
                   "sequence; this set runs them. *answered, no answer*: AMICI returned a "
                   "result where the case owes a refusal.")]
    return lines


def _dsmts_correctness_table(rows: list[dict[str, Any]]) -> list[str]:
    """One row per DSMTS case: the suite's Z/Y verdict and its exceedances."""
    lines = [("| case | synopsis | outcome | strict | Z failures | Y failures | "
              "max Z | max Y | replicates | current |"),
             "|---|---|---|---|---:|---:|---:|---:|---:|---|"]
    for r in rows:
        d = r.get("dsmts") or {}
        lines.append("| " + " | ".join([
            str(d.get("case") or r["problem"]), d.get("synopsis") or "",
            r["outcome"], "yes" if d.get("strict_pass") else "no",
            _fmt(d.get("n_z_failures"), "d"), _fmt(d.get("n_y_failures"), "d"),
            _fmt(d.get("z_max"), ".3g"), _fmt(d.get("y_max"), ".3g"),
            _fmt(d.get("replicates"), "d"), "yes" if r["current"] else "no",
        ]) + " |")
    lines += ["", ("*Z/Y*: the suite's per-time-point statistics against its published "
                   "mean/sd. A case passes with at most one exceedance per variable; "
                   "`strict` requires no exceedances beyond a recorded annotation. "
                   "Cells with zero published SD are skipped.")]
    return lines


def _sens_correctness_table(rows: list[dict[str, Any]]) -> list[str]:
    """One row per problem, as ``_correctness_table`` but for a sensitivity verdict:
    the number of parameters, the worst column error over the references that were
    not refuted, and each reference's result with its own worst column error --
    ``ok (3.5e-07)``, ``DIFF (0.12)``, ``refuted (1.1)`` (two other references agree
    with BNGsim where it does not), or why it did not run; and whether every further
    BNGsim configuration agreed with the default one. *parameters* is their number
    and the problem's convention (``independent``, ``fitted``, ``listed``)."""
    refs = sorted(({name for r in rows for name in (r.get("verdicts") or {})}
                   | {name for r in rows for name in _errored_engines(r)}
                   | {name for r in rows for name in (r.get("not_applicable") or {})})
                  - {"bngsim"})
    header = ["problem", "species", "parameters", "outcome", "references", "max column error",
              *(f"vs {name}" for name in refs), "configurations", "current"]
    lines = ["| " + " | ".join(header) + " |",
             "|---|---:|---:|---|---|---:|" + "---|" * len(refs) + "---|--|"]
    for r in rows:
        sp = (r.get("network") or {}).get("species")
        verdicts = r.get("verdicts") or {}
        errs = _errored_engines(r)
        cells = []
        for name in refs:
            v = verdicts.get(name)
            if v is not None:
                e = v.get("max_error")
                word = "ok" if v.get("passed") else ("refuted" if v.get("refuted_by") else "DIFF")
                cells.append(word + (f" ({e:.2g})" if isinstance(e, (int, float)) else
                                     f" ({e})" if e else ""))
            elif name in errs:
                cells.append(_why(r, name))
            elif name in (r.get("not_applicable") or {}):
                cells.append("n/a")
            else:
                cells.append("")
        configs = r.get("configurations") or {}
        bad = sorted(n for n, c in configs.items() if not c.get("passed"))
        n_params = " ".join(filter(None, [_fmt(r.get("parameters"), "d"), r.get("convention")]))
        lines.append("| " + " | ".join([
            _problem_cell(r), _fmt(sp, "d"), n_params, r["outcome"],
            _sens_references_cell(r), _fmt(r.get("worst_column_err"), ".2e"), *cells,
            ("DIFF (" + ", ".join(bad) + ")") if bad else ("agree" if configs else ""),
            "yes" if r["current"] else "no",
        ]) + " |")
    lines += ["", "A *column* is one output's sensitivity to one parameter over time; its error is "
              "the largest difference of the semi-scaled sensitivity p dy/dp, as a fraction of "
              "the column's peak (with absolute floors), and a comparison passes when every "
              "column it judges is within the tolerance in the JSON row (docs/DESIGN.md §5.6). "
              "*refuted*: the reference disagreed with BNGsim, and on every column it failed "
              "another reference agreed with BNGsim and not with it. *n/a*: the reference "
              "does not apply to the problem's protocol (COPASI to a multi-phase one). "
              "*UNSUPPORTED*: BNGsim refused the protocol in its own words (bngsim 0.19.0 "
              "will not carry sensitivities across a species reset); the references' agreement "
              "with each other is in the JSON row. "
              "*configurations*: each further BNGsim configuration against the default one. "
              "A problem's *[fitted]* row differentiates its fitted set only."]
    return lines


def _fd_baseline_table(rows: list[dict[str, Any]]) -> list[str]:
    """What a finite-difference gradient would cost, derived from the measured plain
    solves: N + 1 of them for forward differences, 2N for central ones, beside the
    measured forward-sensitivity solves. Only rows that passed are shown."""
    lines = ["", "Finite-difference baselines (derived from the plain solves, not measured):", "",
             "| problem | parameters | plain solve by | plain solve (s) | forward FD, N+1 (s) "
             "| central FD, 2N (s) | bngsim sensitivities (s) |",
             "|---|---:|---|---:|---:|---:|---:|"]
    for r in rows:
        if r.get("outcome") != "PASS":
            continue
        times = r.get("times") or {}
        bn = (times.get("bngsim") or {}).get("median_seconds")
        for engine, b in sorted((r.get("fd_baselines") or {}).items()):
            plain = (times.get(engine) or {}).get("median_seconds")
            lines.append("| " + " | ".join([
                _problem_cell(r), _fmt(b.get("parameters"), "d"), engine, _sec(plain),
                _sec(b.get("forward_seconds")), _sec(b.get("central_seconds")), _sec(bn),
            ]) + " |")
    return lines


def _gradient_table(rows: list[dict[str, Any]]) -> list[str]:
    """The gradient of a synthetic log-likelihood, timing only (decision D7): BNGsim's
    from its forward sensitivities beside AMICI's adjoint (BNGsim has none), with how
    far apart the two gradients are. Only rows that passed and timed both, and not the
    N_p sweep's, sharded or not (another objective, on a time-course arm: its own
    tables, ``sens_np.report_lines``)."""
    shown = [r for r in rows if r.get("outcome") == "PASS" and not r.get("sweep")
             and not r.get("shard")
             and {"bngsim_gradient", "amici_adjoint"} <= set(r.get("times") or {})]
    if not shown:
        return []
    lines = ["", "Gradient of a log-likelihood (timing only; data 0.9 x the nominal "
             "observables, noise 10% of each one's peak):", "",
             "| problem | parameters | bngsim forward-sensitivity gradient (s) "
             "| AMICI adjoint gradient (s) | AMICI forward sensitivities (s) "
             "| gradients differ by |",
             "|---|---:|---:|---:|---:|---:|"]
    for r in shown:
        times = r.get("times") or {}
        agree = ((r.get("adjoint") or {}).get("agreement") or {}).get("max_rel_difference")
        lines.append("| " + " | ".join([
            _problem_cell(r), _fmt(r.get("parameters"), "d"),
            _sec((times.get("bngsim_gradient") or {}).get("median_seconds")),
            _sec((times.get("amici_adjoint") or {}).get("median_seconds")),
            _sec((times.get("amici") or {}).get("median_seconds")),
            _fmt(agree, ".1e"),
        ]) + " |")
    return lines

