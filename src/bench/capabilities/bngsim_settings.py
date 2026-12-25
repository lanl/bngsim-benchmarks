"""The settings sweeps: BNGsim against itself, one setting changed at a time.

Whether BNGsim's defaults are the right ones is a question of the whole range of
models, not of ten, so the settings sweeps (``bench.sweeps``, kind ``settings``) run
every model of a corpus under BNGsim's defaults and under each alternative of one
setting, every other setting left at its default, and compare each alternative's
answer and warm time with the default's:

- ``settings-ode-sbml`` (BioModels SBML) and ``settings-ode-net`` (the BNGL corpus's
  ``.net`` networks), ODE time courses:

  - **backend** of the right-hand side: the interpreter (``exprtk``,
    ``codegen=False``), compiled C (``cc``, ``codegen=True``) and the MIR JIT
    (``mir``, ``codegen=True`` with ``BNGSIM_CODEGEN_JIT=mir``); the default
    interprets below ``BNGSIM_CODEGEN_THRESHOLD`` species and compiles C at or above
    it (the harness keeps bngsim on its C compiler, ``env.HARNESS_ENV``);
  - **linear solver**: forced built-in dense (``force_dense_linear_solver``),
    forced BLAS/LAPACK dense (the same, with ``BNGSIM_LAPACK_DENSE=1``) and forced
    sparse KLU (``force_sparse_linear_solver``), against the automatic choice;
    the LAPACK variant is listed unavailable on a build without that backend, so
    it never silently times the built-in LU as though it were LAPACK;
  - **KLU ordering**, AMD against COLAMD, where the bngsim build exposes the choice
    (``klu_ordering_option``; lanl/bngsim#2176 asks for one): a build without it
    runs no such variant and its records say so;
  - **Jacobian**: finite differences (``jacobian="fd"``) against the default
    analytical one;

- ``settings-sens-sbml`` and ``settings-sens-net``, forward sensitivities on the AMICI
  sweeps' problems (``pair_sens``: the same models, parameters and protocol): the
  **sensitivity corrector**, simultaneous against the default staggered;

- the **network-free method** -- ``nf_exact`` against the default ``nf_reject``
  (``method="nf"``) -- is the ``rm-nfsim`` sweep's comparison already: its rows are
  the setting's (``bench.settings_report``), with no jobs of their own.

**Correctness.** The default and each alternative build and solve cold, each in its
own forked child under the sweeps' per-engine budget; each alternative's answer is
judged against the default's by the gate of its kind (the ODE gate, ``ode._verdict``;
for sensitivities that gate on the trajectories and the sensitivity column verdict,
``pair_sens``). Each variant's record says what it ran (backend, linear solver,
Jacobian), so an alternative that left BNGsim's choice as it was (a forced dense
solver on a model the default already solves dense) is named ``same_as_default``.
The outcome: EXCEPTION or TIMEOUT when the default failed (UNSUPPORTED when BNGsim
declined the model); DIFF when an alternative
disagrees with it (a finding: which setting changes the answer); REFERENCE_FAILED
when an alternative failed and none disagrees; PASS when every alternative agreed.

**Timing** runs after any outcome in which the default ran (``TIMED_AFTER``): the
default and every alternative that agreed with it in the correctness job,
interleaved round-robin on one pinned core (``bench.timing``), each built once cold
-- its pre-sim -- with its first solve timed apart, then timed warm, every kept
repetition checked against its first run. An alternative that failed or disagreed
is not timed, and the record says why.
"""

from __future__ import annotations

import contextlib
import inspect
import os
import time
from pathlib import Path
from typing import Any

import numpy as np

from ..jobs import CORRECTNESS, TIMING, Job
from ..specs import Problem
from ..timing import absolute_time_stats, round_robin_interleaved
from . import ode
from ._common import first_solves, progress, reproducibility, run_isolated, threads

# Bump when this module's computation changes; every result it wrote goes stale.
HARNESS_VERSION = "2"
TIMING_PROTOCOL = dict(ode.TIMING_PROTOCOL)
REPRO_TOL = ode.REPRO_TOL
DEFAULT = "default"
# A settings timing runs wherever the default ran: an alternative that failed or
# disagreed is left out of it, not the model.
TIMED_AFTER = ("PASS", "DIFF", "REFERENCE_FAILED")

# Each setting's alternatives: Simulator keywords, environment, and what the
# variant's config must then report (``expect``) for it to have taken effect.
ODE_SETTINGS: dict[str, dict[str, dict[str, Any]]] = {
    "backend": {
        "exprtk": {"sim": {"codegen": False}},
        "cc": {"sim": {"codegen": True}, "env": {"BNGSIM_CODEGEN_JIT": "cc"}},
        "mir": {"sim": {"codegen": True}, "env": {"BNGSIM_CODEGEN_JIT": "mir"},
                "needs": "mir"},
    },
    "linear_solver": {
        "dense": {"sim": {"force_dense_linear_solver": True}},
        # The optimized BLAS/LAPACK factor, distinct from the built-in dense LU
        # above: a build without it records this variant as unavailable rather
        # than silently timing the built-in one (lanl/bngsim-benchmarks#167).
        "lapack_dense": {"sim": {"force_dense_linear_solver": True},
                         "env": {"BNGSIM_LAPACK_DENSE": "1"},
                         "needs": "lapack_dense"},
        "klu": {"sim": {"force_sparse_linear_solver": True}, "needs": "klu"},
    },
    "jacobian": {
        "fd": {"sim": {"jacobian": "fd"}},
    },
}
SENS_SETTINGS: dict[str, dict[str, dict[str, Any]]] = {
    "sensitivity_corrector": {
        "simultaneous": {"method": "simultaneous"},
    },
}
SENS_DEFAULT_METHOD = "staggered"
# The KLU ordering, where the build takes it as a Simulator keyword (any keyword
# whose name says ordering); both variants force KLU, so they differ only in it.
KLU_ORDERINGS = ("amd", "colamd")


def _tag(msg: str) -> None:
    progress("bngsim_settings", msg)


def klu_ordering_option() -> str | None:
    """The Simulator keyword that sets KLU's ordering, if this bngsim build has one."""
    try:
        import bngsim

        params = inspect.signature(bngsim.Simulator).parameters
    except Exception:  # noqa: BLE001 - no bngsim, or no signature: no option
        return None
    return next((n for n in params if "ordering" in n.lower()), None)


def klu_ordering_ran(spec: dict[str, Any], config: dict[str, Any]) -> str | None:
    """The KLU ordering a variant solved with, where the build takes one as a keyword:
    the variant's own, else the keyword's default; None when it did not solve with
    KLU, the build has no such keyword, or its default names none. BNGsim's config
    does not report it, so without this a ``klu_amd`` on a model the default already
    solves with KLU would read as the default's own configuration."""
    option = klu_ordering_option()
    if option is None or str(config.get("linear_solver") or "").upper() != "KLU":
        return None
    asked = (spec.get("sim") or {}).get(option)
    if asked is not None:
        return str(asked)
    try:
        import bngsim

        default = inspect.signature(bngsim.Simulator).parameters[option].default
    except Exception:  # noqa: BLE001 - no default to read
        return None
    return None if default in (None, inspect.Parameter.empty) else str(default)


def _features() -> dict[str, bool]:
    """Which optional parts the installed bngsim was built with (``mir``, ``klu``,
    ...: ``env.bngsim_build_features``), by name; empty when they cannot be read, and
    then no alternative is marked unavailable for want of one."""
    try:
        from .. import env

        return dict(env.bngsim_build_features().get("features") or {})
    except Exception:  # noqa: BLE001
        return {}


def variants(kind: str) -> dict[str, dict[str, Any]]:
    """Every variant of a settings sweep of ``kind`` ("ode", "sens"): the default,
    then each setting's alternatives, as ``{name: {"setting", "sim", "env",
    "method"}}``; an alternative the build cannot run is listed with ``unavailable``."""
    out: dict[str, dict[str, Any]] = {DEFAULT: {"setting": None}}
    feats = _features()
    if kind == "ode":
        table = {k: dict(v) for k, v in ODE_SETTINGS.items()}
        option = klu_ordering_option()
        table["klu_ordering"] = {
            f"klu_{o}": ({"sim": {"force_sparse_linear_solver": True, option: o}, "needs": "klu"}
                         if option else
                         {"unavailable": "this bngsim build has no KLU ordering option "
                                         "(lanl/bngsim#2176)"})
            for o in KLU_ORDERINGS}
    else:
        table = SENS_SETTINGS
    for setting, alts in table.items():
        for name, spec in alts.items():
            v = {"setting": setting, **spec}
            if spec.get("needs") and feats and not feats.get(spec["needs"]):
                v["unavailable"] = f"this bngsim build has no {spec['needs']}"
            out[name] = v
    return out


def settings_of(kind: str) -> dict[str, list[str]]:
    """Each setting's alternatives, in order (the report's grouping)."""
    out: dict[str, list[str]] = {}
    for name, v in variants(kind).items():
        if v["setting"]:
            out.setdefault(v["setting"], []).append(name)
    return out


def _definition_variants(vs: dict[str, dict[str, Any]]) -> dict[str, Any]:
    return {n: {k: v for k, v in spec.items() if k != "needs"} for n, spec in vs.items()}


def jobs(problem: Problem, sweep) -> list[Job]:
    fmt = problem.source.get("format")
    if fmt not in ("bngl", "sbml"):
        return []
    from ..sweeps import SWEEP_HARNESS_VERSION, timing_protocol

    kind = sweep.pair  # "ode" or "sens"
    mod = _pair(kind)
    proto = mod.protocol(problem)
    vs = variants(kind)
    harness = (f"bngsim_settings/{HARNESS_VERSION}/{mod.__name__.rsplit('.', 1)[-1]}/"
               f"{mod.HARNESS_VERSION}")
    if kind == "sens":
        from . import sens

        # The variants are sens's engines (``pair_sens._bngsim``), so sens's version keys
        # these jobs too, as it keys pair_sens's: sens 4 (BNGsim's float atol) restales
        # every settings-sens record. The ODE kind's key has no such part, so adding one
        # would restale every settings-ode record for nothing.
        harness += f"/sens/{sens.HARNESS_VERSION}"
    base = {
        "harness": harness,
        "sweep": {"name": sweep.name, "harness": SWEEP_HARNESS_VERSION},
        "source_sha256": problem.source["sha256"],
        "input": fmt,
        "protocol": proto,
        "variants": _definition_variants(vs),
    }
    reader: dict[str, Any] = ode.bngsim_names_key(fmt)
    if kind == "sens":
        from .pair_sens import PARAMETER_RULE_VERSION, net_reader_key

        base["parameter_rule"] = PARAMETER_RULE_VERSION[fmt]
        reader.update(net_reader_key(fmt))
    est_c, est_t = planning_seconds(problem, kind, len(vs))
    engines = "bngsim-settings"
    correctness = Job(sweep.name, problem.id, engines, "auto", CORRECTNESS,
                      definition={**base, **reader, "verdict": _verdict_version(kind)},
                      est_seconds=est_c,
                      timeout_seconds=max(1800.0, 4.0 * est_c, (len(vs) + 1) * _budget({})))
    timing = Job(sweep.name, problem.id, engines, "auto", TIMING,
                 definition={**base,
                             "timing": timing_protocol(sweep, TIMING_PROTOCOL,
                                                       [[v, DEFAULT] for v in vs if v != DEFAULT]),
                             "timing_check": ode.REPRO_CHECK_VERSION},
                 est_seconds=est_t, timeout_seconds=max(1800.0, 4.0 * est_t),
                 requires=correctness.id, requires_outcomes=TIMED_AFTER)
    return [correctness, timing]


def _verdict_version(kind: str):
    if kind == "sens":
        from . import sens

        return {"sens": sens.VERDICT, "ode": ode.VERDICT_VERSION}
    return ode.VERDICT_VERSION


def _pair(kind: str):
    if kind == "sens":
        from . import pair_sens as mod
    else:
        from . import pair_ode as mod
    return mod


def planning_seconds(problem: Problem, kind: str, n_variants: int) -> tuple[float, float]:
    """Each variant cold once (correctness), then built once and timed for at least
    five rounds (timing): the ODE pair's estimate per engine, times the variants."""
    reactions = problem.size.get("reactions") or 10 * problem.size.get("species", 30)
    one = 3.0 + 0.0005 * reactions ** 1.5
    if kind == "sens":
        one *= 4
    return 5.0 + n_variants * one, 15.0 + n_variants * 3 * one


def _budget(ctx: dict[str, Any]) -> float:
    from ..sweeps import ENGINE_BUDGET_SECONDS

    return float(ctx.get("engine_budget_seconds") or ENGINE_BUDGET_SECONDS)


# --------------------------------------------------------------------------- #
# Building a variant
# --------------------------------------------------------------------------- #
@contextlib.contextmanager
def simulator_options(**kw):
    """Build every ``bngsim.Simulator`` inside with ``kw`` added: the harness's
    adapters construct theirs as ``bngsim.Simulator(model, method="ode", ...)``."""
    if not kw:
        yield
        return
    import bngsim

    original = bngsim.Simulator

    def make(model, *args, **kwargs):
        return original(model, *args, **{**kwargs, **kw})

    bngsim.Simulator = make
    try:
        yield
    finally:
        bngsim.Simulator = original


@contextlib.contextmanager
def environment(values: dict[str, str] | None):
    values = values or {}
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


class Variant:
    """One variant of BNGsim on a prepared model: built under its settings, its
    first run under them too (a backend compiles there), then warm."""

    def __init__(self, kind: str, name: str, spec: dict[str, Any], prep: dict[str, Any]):
        self.kind, self.name, self.spec, self.prep = kind, name, spec, prep
        t0 = time.perf_counter()
        with environment(spec.get("env")), simulator_options(**(spec.get("sim") or {})):
            if kind == "sens":
                from . import pair_sens

                self.engine = pair_sens._bngsim(prep, spec.get("method", SENS_DEFAULT_METHOD))
            else:
                self.engine = ode._build_bngsim(prep)
        self.build_seconds = time.perf_counter() - t0

    def first(self):
        return self.run()

    def run(self):
        # The environment is part of the variant, not only of its build: a solver
        # can read an option such as BNGSIM_LAPACK_DENSE again on a warm re-entry.
        # Keeping it here is what makes the timed repetitions the same variant the
        # correctness job and the first solve ran.
        with environment(self.spec.get("env")):
            return self.engine.run()

    def warm(self):
        with environment(self.spec.get("env")):
            if self.kind == "sens":
                return self.engine.run()
            return self.engine.warm()

    def output(self, raw) -> np.ndarray:
        """What the variant is judged on: the trajectory, or the packed (S, X)."""
        if self.kind == "sens":
            from . import pair_sens, sens

            return sens.pack(*pair_sens._tensors(self.prep, self.engine, raw))
        return ode._checked_trajectory(self.engine, raw, self.prep)

    def config(self, raw) -> dict[str, Any]:
        cfg = self.engine.config(raw) if self.kind == "ode" else self.engine.config()
        return {**cfg, "build_seconds": self.build_seconds}


def prepare(kind: str, problem: Problem, ctx: dict[str, Any]) -> dict[str, Any]:
    return _pair(kind).prepare(problem, ctx)


def _cold(kind: str, name: str, spec: dict[str, Any], prep: dict[str, Any]):
    def fn(stage):
        t0 = time.perf_counter()
        stage(f"build ({name})")
        v = Variant(kind, name, spec, prep)
        stage("first solve")
        t1 = time.perf_counter()
        raw = v.first()
        solve = time.perf_counter() - t1
        config = {**v.config(raw), "solve_seconds": solve,
                  "cold_seconds": time.perf_counter() - t0}
        ordering = klu_ordering_ran(spec, config)
        if ordering is not None:
            config["klu_ordering"] = ordering
        return v.output(raw), config
    return fn


# What a variant's config reports of what it ran: compared with the default's to
# name an alternative that left BNGsim's choice as it was. ``klu_ordering`` is the
# harness's own record (klu_ordering_ran), present only where the build takes one.
EFFECT_KEYS = ("codegen_backend", "linear_solver", "jacobian", "sensitivity_method",
               "klu_ordering")


def effect(config: dict[str, Any]) -> dict[str, Any]:
    return {k: config.get(k) for k in EFFECT_KEYS if config.get(k) is not None}


# --------------------------------------------------------------------------- #
# Correctness
# --------------------------------------------------------------------------- #
class _Judge:
    def __init__(self, kind: str, prep: dict[str, Any]):
        self.kind, self.prep = kind, prep
        if kind == "sens":
            from . import pair_sens

            self.sens = pair_sens._Judge(prep)
        else:
            self.ode = None

    def verdict(self, default: np.ndarray, alt: np.ndarray) -> dict[str, Any]:
        if self.kind == "sens":
            from . import pair_sens

            bn = pair_sens._run(self.prep, default, {})
            al = pair_sens._run(self.prep, alt, {})
            xv = self.sens.trajectory(bn.x, al.x)
            sj, c = self.sens.sensitivity(bn, al)
            return {"passed": bool(xv.get("passed")) and bool(c.passed),
                    "trajectory": pair_sens._x_summary(xv), "sensitivity": sj}
        proto = self.prep["proto"]
        v = ode._verdict(default, alt, float(proto["atol"]),
                         species=ode._compared_species(self.prep),
                         times=ode.output_times(proto))
        sc = v.get("species_check") or {}
        return {"passed": bool(v.get("passed")), "vendored_passed": v.get("vendored_passed"),
                "max_err_over_peak": v.get("max_err_over_peak"), "worst": sc.get("worst"),
                "n_fail": sc.get("n_fail"), "n_judged": sc.get("n_judged"),
                "n_species": sc.get("n_species")}


def _nothing_to_compare(exc: BaseException, msg: str) -> bool:
    """Whether preparation stopped because this sweep has no comparison to make on
    this model, rather than because the model could not be prepared: the sensitivity
    settings on a model with no parameter to differentiate (``pair_sens.NoParameters``),
    and a protocol the harness itself holds back (``pair_sens.HARNESS_T0``).

    The sens pair falls back to comparing trajectories (``pair_sens._trajectories_only``)
    because it has another engine to compare with; two settings of BNGsim have none, so
    the job does not apply -- NOT_APPLICABLE, never BAD_TEST, which says the model could
    not be prepared or every simulator failed (#267).
    """
    from . import pair_sens

    return isinstance(exc, pair_sens.NoParameters) or "not run here:" in msg


def run_correctness(job: Job, problem: Problem, ctx: dict[str, Any], sweep) -> dict[str, Any]:
    kind = sweep.pair
    try:
        prep = prepare(kind, problem, ctx)
    except Exception as exc:  # noqa: BLE001
        msg = f"{type(exc).__name__}: {exc}"[:1000]
        if _nothing_to_compare(exc, msg):
            return {"outcome": "NOT_APPLICABLE", "error": msg}
        return {"outcome": "UNSUPPORTED" if "UNSUPPORTED" in msg else "BAD_TEST", "error": msg}
    info = prep["info"]
    workdir = Path(ctx["workdir"])
    budget = _budget(ctx)
    info["engine_budget_seconds"] = budget
    vs = job.definition["variants"]
    outputs: dict[str, np.ndarray] = {}
    results: dict[str, dict[str, Any]] = {}
    for name, spec in vs.items():
        if spec.get("unavailable"):
            results[name] = {"setting": spec.get("setting"), "status": "unavailable",
                             "reason": spec["unavailable"]}
            continue
        _tag(f"{name}: start (budget {budget:g} s; {threads()} threads)")
        out = run_isolated(_cold(kind, name, spec, prep), budget,
                           workdir / "isolated" / name)
        _tag(f"{name}: {out.get('error') or 'done'} after {out['seconds']:.1f} s")
        r: dict[str, Any] = {"setting": spec.get("setting")}
        if "error" in out:
            r.update(status="failed", error=str(out["error"])[:600])
        else:
            outputs[name] = out["trajectory"]
            r.update(status="ok", config=out["config"])
        results[name] = r
    rec: dict[str, Any] = {"measurements": info, "variants": results}
    if DEFAULT not in outputs:
        from ._common import budget_expired
        from .pair_sens import bngsim_refused

        err = results[DEFAULT].get("error", "the default did not run")
        rec["bngsim_error"] = err
        rec["outcome"] = ("TIMEOUT" if budget_expired(err) else
                          "UNSUPPORTED" if bngsim_refused(err) else "EXCEPTION")
        return rec
    judge = _Judge(kind, prep)
    base = effect(results[DEFAULT]["config"])
    disagree, failed = [], []
    for name, r in results.items():
        if name == DEFAULT or r["status"] == "unavailable":
            continue
        if r["status"] == "failed":
            failed.append(name)
            continue
        r["verdict"] = judge.verdict(outputs[DEFAULT], outputs[name])
        r["same_as_default"] = effect(r["config"]) == base
        if not r["verdict"]["passed"]:
            r["status"] = "disagrees"
            disagree.append(name)
    rec["outcome"] = "DIFF" if disagree else ("REFERENCE_FAILED" if failed else "PASS")
    rec["disagree"], rec["failed"] = disagree, failed
    rec["_trajectories"] = {k: np.asarray(v, float) for k, v in outputs.items()}
    return rec


# --------------------------------------------------------------------------- #
# Timing
# --------------------------------------------------------------------------- #
def _correctness_record(job: Job, ctx: dict[str, Any]) -> dict[str, Any]:
    import json

    from ..results import result_path

    try:
        return json.loads(result_path(ctx["results_dir"], job.requires).read_text(
            encoding="utf-8"))
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def run_timing(job: Job, problem: Problem, ctx: dict[str, Any], sweep) -> dict[str, Any]:
    kind = sweep.pair
    try:
        prep = prepare(kind, problem, ctx)
    except Exception as exc:  # noqa: BLE001
        return {"outcome": "BAD_TEST", "error": f"{type(exc).__name__}: {exc}"[:1000]}
    info = prep["info"]
    crec = _correctness_record(job, ctx)
    checked = crec.get("variants") or {}
    rec: dict[str, Any] = {}
    skipped: dict[str, str] = {}
    built: dict[str, Variant] = {}
    anchors: dict[str, np.ndarray] = {}
    configs: dict[str, Any] = {}
    first_seconds: dict[str, float] = {}
    for name, spec in job.definition["variants"].items():
        c = checked.get(name) or {}
        if spec.get("unavailable"):
            skipped[name] = spec["unavailable"]
            continue
        if name != DEFAULT and c.get("status") != "ok":
            skipped[name] = (f"{c.get('status') or 'not checked'} in the correctness job"
                             + (f": {str(c.get('error'))[:200]}" if c.get("error") else ""))
            continue
        try:
            v = Variant(kind, name, spec, prep)
            t1 = time.perf_counter()
            raw = v.first()
            first_seconds[name] = time.perf_counter() - t1
            anchors[name] = v.output(raw)
            configs[name] = v.config(raw)
            built[name] = v
        except Exception as exc:  # noqa: BLE001
            if name == DEFAULT:
                raise
            skipped[name] = f"{type(exc).__name__}: {exc}"[:400]
    _tag(f"interleaved timing of {', '.join(built)}")
    reps = round_robin_interleaved({n: v.warm for n, v in built.items()},
                                   captures={n: v.output for n, v in built.items()},
                                   **job.definition["timing"])
    outs = {n: reps["engines"][n].pop("outputs") for n in built}

    def flat(a):
        a = np.asarray(a, float)
        return a.reshape(a.shape[0], -1)
    repro = {n: reproducibility(flat(anchors[n]), [flat(o) for o in outs[n]], REPRO_TOL)
             for n in built}
    times = absolute_time_stats({n: reps["engines"][n]["seconds"] for n in built})
    roles = {n: "in-process" for n in built}
    presim = {n: {"total_seconds": c.get("build_seconds"),
                  **{k: c[k] for k in ("load_seconds", "codegen_seconds", "jacobian_seconds",
                                       "codegen_cache_hit") if c.get(k) is not None}}
              for n, c in configs.items()}
    rec.update({
        "outcome": "PASS" if all(r["passed"] for r in repro.values()) else "NOT_REPRODUCIBLE",
        "measurements": {**info, "variants": configs, "skipped": skipped,
                         "engine_roles": roles,
                         "first_solve": first_solves(first_seconds, reps, roles),
                         "repetitions": reps, "reproducibility": repro, "times": times,
                         "presim": presim},
    })
    return rec


def run(job: Job, problem: Problem, ctx: dict[str, Any], sweep) -> dict[str, Any]:
    if job.kind == CORRECTNESS:
        return run_correctness(job, problem, ctx, sweep)
    if job.kind == TIMING:
        return run_timing(job, problem, ctx, sweep)
    raise ValueError(f"unknown job kind {job.kind!r}")
