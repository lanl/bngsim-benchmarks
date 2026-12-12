"""The network-free sweeps' pair: BNGsim's RuleMonkey against its NFsim (``rm-nfsim``),
and BNGsim's NFsim against standalone NFsim (``bngsim-nfsim``).

The ``rm-nfsim`` sweep (``bench.sweeps``) compares BNGsim's two network-free engines
on the BNG-XML BNG2.pl writes from each model -- ``nf_exact``, the embedded RuleMonkey
(``RuleMonkeySession``), and ``nf_reject``, the embedded NFsim (``NfsimSession``) --
reusing the ``nf`` capability's engines, seeds, seed-count rounding and verdict. Both
are BNGsim's, so the question per model is whether BNGsim's two methods sample the
same law, and what each costs; standalone NFsim breaks a tie and is timed beside them.
The protocol is the model's representative network-free ``simulate`` run from the
seed species (``tools/build_sweep_corpora.py``). In this sweep's records the
``bngsim`` side of the outcome vocabulary is ``nf_exact`` and the other engine
``nf_reject``, and a failure of either is BNGsim's (``_common.pair_outcome``): TIMEOUT
where one ran out of its budget, UNSUPPORTED where one refused the protocol, EXCEPTION
otherwise, each with its error under the method's name; never BAD_TEST or
REFERENCE_FAILED.
A disagreement is never refuted into a reference failure here, since neither side is
a reference: it stays DIFF, with the side the tiebreaker puts it on.

**Correctness.** Each engine draws ``replicates`` trajectories in its own fork, from
its own seed block (``nf.seed_for``); the parity finding is the SSA capability's
two-sample permutation max-T test on per-cell means and variances of the model's
observables (false-alarm rate ``alpha`` = 1e-3), with bngsim's parity_core ensemble
verdict recorded beside it.

**Arbitration** of a DIFF (``bench.arbitration``): a fresh draw of both ensembles
from new seeds (a disagreement that does not recur is a false alarm of the test);
standalone NFsim 2.0.1 through BNG2.pl, the tiebreaker; and, where the model's network
is finite (it carries a ``generate_network``), exact SSA on it by run_network, the
one arbiter independent of both. Each is compared with each side by the same test.
``rm_driver``, RuleMonkey's own driver, runs beside them as a same-lineage
cross-check of the embedding: its comparisons are recorded, and it casts no vote,
since it is the code ``nf_exact`` embeds.

**bngsim-nfsim** runs the same jobs with BNGsim's ``nf_reject`` (the NFsim it embeds)
as the system and standalone NFsim 2.0.1, driven by BNG2.pl as the nf suites drive it,
as the other engine: a reference, so EXCEPTION means BNGsim's NFsim failed and
REFERENCE_FAILED standalone NFsim. A DIFF is arbitrated by a fresh draw, by
``rm_driver`` (RuleMonkey's own driver, which shares no code with NFsim, so here it
votes) and by exact SSA on the finite network where there is one; BNGsim's own
``nf_exact`` runs beside them as a cross-check without a vote. As in the nf suites,
no reference is refuted on a disagreement: it stays DIFF, with its attribution. Its
timing is ``nf_reject`` against standalone NFsim, per trajectory. In both sweeps,
BNGsim's refusal of a protocol (``nf.bngsim_refused``: RuleMonkeySession cannot set a
parameter between network-free steps) is UNSUPPORTED, as in the nf suites.

**Timing** runs only where the two agreed (PASS): ``nf_exact``, ``nf_reject`` and
standalone NFsim interleaved round-robin, an ensemble of ``timing_replicates``
trajectories per repetition, reported per trajectory, so each of the three speed
comparisons -- nf_reject against NFsim, nf_exact against NFsim, nf_exact against
nf_reject -- is a ratio of two times of one quantity. Each BNGsim session is built
once, cold (BNG2.pl's ``writeXML`` and the session's XML read are its pre-simulation
cost), its first ensemble timed apart (``first_solve``); NFsim runs as a fresh
BNG2.pl process per trajectory, its start-up inside its time, with its own reported
simulation time beside it (``solve_split``), as in the ``nf`` capability.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import numpy as np

from .. import arbitration as attr
from .. import stochastic
from ..jobs import CORRECTNESS, TIMING, Job
from ..specs import Problem
from ..timing import absolute_time_stats, round_robin_interleaved
from . import nf
from ._common import correctness_timeouts, first_solves, generate_network, network_size, \
    pair_outcome, progress, reproducibility, run_isolated, threads

# 2: standalone NFsim the tiebreaker, rm_driver a cross-check without a vote; the
#    timing times NFsim always, not rm_driver, records first solves and the solve
#    split, and runs only after a PASS.
# 3: either side may be standalone NFsim (bngsim-nfsim); BNGsim's refusal is
#    UNSUPPORTED.
HARNESS_VERSION = "3"
# A sweep times a model only where its two engines agreed (pair_ode.TIMED_AFTER).
TIMED_AFTER = ("PASS",)
# BNGsim's network-free methods, each a session of the embedded engine.
BNGSIM_METHODS = ("nf_exact", "nf_reject")
TIMING_PROTOCOL = dict(nf.TIMING_PROTOCOL)
VERDICT = dict(nf.VERDICT)
FRESH_SEED_OFFSET = 500_000
LINEAGE = {"nfsim": "standalone NFsim, as BioNetGen runs it: the code nf_reject embeds",
           "rulemonkey": "rm_driver, RuleMonkey's own driver: the code nf_exact embeds, "
                         "and none of NFsim's",
           "run_network": "exact SSA on the generated network: independent of every "
                          "network-free engine",
           "nf_exact": "BNGsim's RuleMonkey: BNGsim's own other network-free method"}
REPRO_TOL = nf.REPRO_TOL
# The standalone engine timed beside the pair: the nf capability's NFsim reference
# (NFsim 2.0.1 as BNG2.pl drives it).
STANDALONE = ("nfsim",)
# Planning only: seconds per trajectory by lanl/bngsim's cost tier of the model.
TIER_TRAJECTORY_SECONDS = {"original": 0.05, "fast": 0.05, "slow": 0.5, "glacial": 5.0}


def _tag(msg: str) -> None:
    progress("pair_nf", msg)


def sides(sweep) -> tuple[str, str]:
    """The sweep's two sides: BNGsim's method under test, and the other engine."""
    return sweep.system, sweep.pair


def _cold(name: str, prep: dict[str, Any], n: int, seed: int, workdir: Path, timeout: float,
          offset: int = 0):
    """One engine's cold ensemble: a BNGsim session, or a standalone engine."""
    first = nf.seed_for(name, seed) + offset
    if name in BNGSIM_METHODS:
        return nf._cold_bngsim(name, prep, n, first)
    return nf._cold_reference(name, prep, n, first, workdir / f"{name}{'_fresh' if offset else ''}",
                              timeout)


def protocol(problem: Problem) -> dict[str, Any]:
    p = dict(problem.protocol[problem.capabilities[0]])
    p.setdefault("seed", nf.DEFAULT_SEED)
    p.setdefault("timing_replicates", nf.DEFAULT_TIMING_REPLICATES)
    return p


def _nf_problem(problem: Problem) -> Problem:
    """The problem as the nf capability reads it: its protocol under ``nf``, without
    the arbiters' network generation (built only when a DIFF needs it)."""
    p = {k: v for k, v in protocol(problem).items() if k != "netgen"}
    return Problem(id=problem.id, layer=problem.layer, title=problem.title,
                   source=problem.source, publications=(), verification={},
                   capabilities=("nf",), protocol={"nf": p}, size=problem.size)


def jobs(problem: Problem, sweep) -> list[Job]:
    if problem.source.get("format") != "bngl":
        return []
    from .. import env
    from ..sweeps import SWEEP_HARNESS_VERSION, timing_protocol

    proto = protocol(problem)
    system, other = sides(sweep)
    rm = env.rulemonkey_identity()
    base = {
        "harness": f"pair_nf/{HARNESS_VERSION}/nf/{nf.HARNESS_VERSION}",
        "sweep": {"name": sweep.name, "harness": SWEEP_HARNESS_VERSION},
        "source_sha256": problem.source["sha256"],
        "protocol": proto,
        "pair": [system, other],
        "setting": {"sessions": {n: nf.SESSION[n] for n in (system, other)
                                 if n in BNGSIM_METHODS}},
    }
    if other not in BNGSIM_METHODS:
        base["reference_versions"] = {"nfsim": env.nfsim_identity().get("version")}
    rm_key = {"version": rm.get("version"), "commit": rm.get("commit"),
              "sha256": rm.get("sha256"), "built": rm.get("built")}
    est_c, est_t = planning_seconds(problem)
    correctness = Job(
        sweep.name, problem.id, f"{system}-vs-{other}", "auto", CORRECTNESS,
        definition={**base, "verdict": VERDICT,
                    "arbitration": {"version": attr.ATTRIBUTION_VERSION,
                                    "arbiters": list(sweep.arbiters),
                                    "cross_checks": list(sweep.cross_checks),
                                    "fresh_seed_offset": FRESH_SEED_OFFSET,
                                    "arbiter_versions": {"rulemonkey": rm_key}}},
        est_seconds=est_c, timeout_seconds=max(1800.0, 4.0 * est_c, 8 * _budget({})),
    )
    timing = Job(
        sweep.name, problem.id, f"{system}-vs-{other}", "auto", TIMING,
        definition={**base, "timing": timing_protocol(sweep, TIMING_PROTOCOL),
                    "timing_check": nf.REPRO_CHECK_VERSION,
                    "standalone": list(STANDALONE)},
        est_seconds=est_t, timeout_seconds=max(1800.0, 4.0 * est_t), requires=correctness.id,
        requires_outcomes=TIMED_AFTER,
    )
    return [correctness, timing]


def planning_seconds(problem: Problem) -> tuple[float, float]:
    """A tier's typical cost (lanl/bngsim's tiers order models by cost), planning only."""
    reps = int(protocol(problem)["replicates"])
    per = TIER_TRAJECTORY_SECONDS.get(problem.verification.get("tier", ""), 0.5)
    correctness = 20.0 + 2 * reps * per
    # Three engines, at least five rounds of five trajectories each, NFsim's start-up
    # (about a second a trajectory) inside its own.
    return correctness, 60.0 + 3 * 40 * per


def _budget(ctx: dict[str, Any]) -> float:
    from ..sweeps import ENGINE_BUDGET_SECONDS

    return float(ctx.get("engine_budget_seconds") or ENGINE_BUDGET_SECONDS)


def _verdict(a: np.ndarray, b: np.ndarray, seed: int, k: int, prep: dict[str, Any]
             ) -> dict[str, Any]:
    v = stochastic.two_sample_verdict(
        a, b, alpha=VERDICT["alpha"], permutations=VERDICT["permutations"],
        stop_exceedances=VERDICT["stop_exceedances"],
        seed=int(np.random.SeedSequence([int(seed), int(k), 11]).generate_state(1)[0]),
        times=nf.times(prep["nf"]), species=prep["names"])
    if "reason" not in v:
        v["parity_core"] = stochastic.parity_core_verdict(a, b)
    return v


def _short(v: dict[str, Any]) -> dict[str, Any]:
    return {k: v.get(k) for k in ("passed", "p_value", "z_max", "replicates", "reason")
            if k in v}


def run_correctness(job: Job, problem: Problem, ctx: dict[str, Any], sweep) -> dict[str, Any]:
    try:
        prep = nf._prepare(_nf_problem(problem), ctx)
    except Exception as exc:  # noqa: BLE001
        return {"outcome": "BAD_TEST", "error": f"{type(exc).__name__}: {exc}"[:1000]}
    proto, info = prep["proto"], prep["info"]
    workdir = Path(ctx["workdir"])
    budget = _budget(ctx)
    info["engine_budget_seconds"] = budget
    timeout = min(float(ctx["subprocess_timeout"]), budget)
    n, seed = int(proto["replicates"]), int(proto["seed"])
    system, other = sides(sweep)

    def isolated(name: str, fn) -> dict[str, Any]:
        _tag(f"{name}: start (budget {budget:g} s; {threads()} threads)")
        out = run_isolated(fn, budget, workdir / "isolated" / name.replace(" ", "_"))
        _tag(f"{name}: {out.get('error') or 'done'} after {out['seconds']:.1f} s")
        return out

    rec: dict[str, Any] = {}
    stacks: dict[str, np.ndarray] = {}
    configs: dict[str, Any] = {}
    for name in (system, other):
        reason = None if name in BNGSIM_METHODS else nf._unsupported(name, prep)
        out = {"error": reason} if reason else isolated(
            name, _cold(name, prep, n, seed, workdir, timeout))
        if "error" in out:
            rec[f"{name}_error"] = out["error"]
        else:
            stacks[name], configs[name] = out["trajectory"], out["config"]
    info["engines"] = configs
    verdicts: dict[str, Any] = {}
    if len(stacks) == 2:
        verdicts[other] = _verdict(stacks[system], stacks[other], seed, 0, prep)
    passed = None if not verdicts else bool(verdicts[other].get("passed"))
    # In rm-nfsim both sides are BNGsim's methods, so a failure of either is BNGsim's.
    result = pair_outcome(rec.get(f"{system}_error"), rec.get(f"{other}_error"), passed,
                          refused=nf.bngsim_refused, other_is_bngsim=other in BNGSIM_METHODS)
    rec.update({"outcome": result, "measurements": info})
    if verdicts:
        rec["verdicts"] = verdicts
    if result == "DIFF":
        rec["attribution"], extra = arbitrate(problem, prep, stacks, sweep, isolated, workdir,
                                              timeout, n, seed)
        stacks.update(extra)
    rec["_trajectories"] = {"time": nf.times(prep["nf"]),
                            "species": np.asarray(prep["names"], dtype=str),
                            **{k: np.asarray(v, dtype=np.float64) for k, v in stacks.items()}}
    return rec


def arbitrate(problem: Problem, prep: dict[str, Any], stacks: dict[str, np.ndarray], sweep,
              isolated, workdir: Path, timeout: float, n: int, seed: int):
    checks: list[dict[str, Any]] = []
    arrays: dict[str, np.ndarray] = {}
    system, other = sides(sweep)
    # A fresh draw of both ensembles.
    fresh = {}
    for name in (system, other):
        out = isolated(f"fresh {name}", _cold(name, prep, n, seed, workdir, timeout,
                                              offset=FRESH_SEED_OFFSET))
        if "error" not in out:
            fresh[name] = out["trajectory"]
            arrays[f"fresh_{name}"] = out["trajectory"]
    if len(fresh) == 2:
        v = _verdict(fresh[system], fresh[other], seed, 1, prep)
        checks.append(attr.check(
            "fresh draw", [] if not v.get("passed") else [attr.NEITHER],
            "the disagreement recurs on new seeds" if not v.get("passed") else
            "the disagreement does not recur on new seeds", verdict=_short(v)))
    else:
        checks.append(attr.check("fresh draw", [], "a fresh ensemble did not complete"))
    # Third engines, then the cross-checks (recorded, no vote).
    voters = set(sweep.arbiters)
    for name in (*sweep.arbiters, *getattr(sweep, "cross_checks", ())):
        label = f"third engine {name}" if name in voters else f"cross-check {name}"
        if name == "run_network":
            netgen = protocol(problem).get("netgen")
            if not netgen:
                checks.append(attr.check(label, [], "no finite network: the model names no "
                                         "generate_network"))
                continue
            try:
                pre = "".join(s.render() + "\n" for s in prep["nf"].phases[0].sets)
                net, secs = generate_network(prep["text"], pre + netgen, workdir / "netgen",
                                             timeout=timeout)
                prep["net"] = net
                prep["info"]["ssa_netgen_seconds"] = secs
                prep["info"]["network"] = network_size(net)
            except Exception as exc:  # noqa: BLE001
                checks.append(attr.check(label, [], f"network generation failed: {exc}"[:300]))
                continue
        reason = None if name in BNGSIM_METHODS else nf._unsupported(name, prep)
        if reason:
            checks.append(attr.check(label, [], reason[:300]))
            continue
        out = isolated(f"arbiter {name}", _cold(name, prep, n, seed, workdir / "arb", timeout))
        if "error" in out:
            checks.append(attr.check(label, [], f"{name} failed: {out['error']}"[:300]))
            continue
        t = out["trajectory"]
        arrays[f"arbiter_{name}"] = t
        vs = _verdict(stacks[system], t, seed, 10 + len(checks), prep)
        vo = _verdict(stacks[other], t, seed, 20 + len(checks), prep)
        c = attr.third_engine(name, vs.get("passed"), vo.get("passed"), other, system=system)
        if name not in voters:
            c = attr.check(label, [], c["evidence"] + " (a cross-check: no vote)")
        c.update(lineage=LINEAGE.get(name), **{f"vs_{system}": _short(vs),
                                               f"vs_{other}": _short(vo)})
        checks.append(c)
    return attr.combine(checks), arrays


def run_timing(job: Job, problem: Problem, ctx: dict[str, Any], sweep) -> dict[str, Any]:
    try:
        prep = nf._prepare(_nf_problem(problem), ctx)
    except Exception as exc:  # noqa: BLE001
        return {"outcome": "BAD_TEST", "error": f"{type(exc).__name__}: {exc}"[:1000]}
    proto, info = prep["proto"], prep["info"]
    workdir = Path(ctx["workdir"])
    timeout = float(ctx["subprocess_timeout"])
    k, seed = int(proto["timing_replicates"]), int(proto["seed"])
    info["timing_replicates"] = k
    engines: dict[str, Any] = {}
    anchors: dict[str, np.ndarray] = {}
    presim: dict[str, Any] = {}
    first_seconds: dict[str, float] = {}
    rec: dict[str, Any] = {}
    sessions = [n for n in sides(sweep) if n in BNGSIM_METHODS]
    standalone = [n for n in (*sides(sweep), *STANDALONE) if n not in BNGSIM_METHODS]
    standalone = list(dict.fromkeys(standalone))
    # Each BNGsim session cold: built (its XML read), then a first ensemble, timed
    # apart, which anchors the warm ones.
    for name in sessions:
        t0 = time.perf_counter()
        eng = nf.BngsimNF(name, prep["xml"], prep["nf"], prep["names"])
        build = time.perf_counter() - t0
        t1 = time.perf_counter()
        anchors[name] = nf._summary(eng.ensemble(k, nf.seed_for(name, seed)))
        first_seconds[name] = time.perf_counter() - t1
        engines[name] = eng
        presim[name] = {"xml_seconds": info.get("xml_seconds"), "session_seconds": build,
                        "load_seconds": build,
                        "total_seconds": float(info.get("xml_seconds") or 0.0) + build}
    # Standalone NFsim, unless it does not apply to the protocol or ran out of its
    # budget in the correctness job's arbitration.
    timed_out = correctness_timeouts(job, ctx, standalone)
    for name in standalone:
        reason = nf._unsupported(name, prep)
        if reason:
            rec[f"{name}_error"] = reason[:300]
            continue
        if name in timed_out:
            rec[f"{name}_error"] = f"TIMEOUT in the correctness job, so not timed ({timed_out[name]})"
            continue
        try:
            eng = nf._build_reference(name, prep, workdir, timeout=timeout)
            eng.ensemble(1, nf.seed_for(name, seed))  # trial
            engines[name] = eng
            presim[name] = {"role": "fresh subprocess per trajectory (start-up inside)"}
        except Exception as exc:  # noqa: BLE001
            rec[f"{name}_error"] = f"{type(exc).__name__}: {exc}"[:400]
    _tag(f"interleaved timing of {', '.join(engines)}, {k} trajectories per ensemble")
    runs = {name: (lambda e=eng, s=nf.seed_for(name, seed): e.ensemble(k, s))
            for name, eng in engines.items()}
    captures = {name: (lambda v, e=eng: (nf._summary(v), dict(getattr(e, "split", {}) or {})))
                for name, eng in engines.items()}
    reps = round_robin_interleaved(runs, captures=captures, **job.definition["timing"])
    outputs = {n: reps["engines"][n].pop("outputs") for n in runs}
    summaries = {n: [o[0] for o in outs] for n, outs in outputs.items()}
    splits = {n: [o[1] for o in outs] for n, outs in outputs.items()}
    repro = {}
    for name in runs:
        if name in anchors:
            repro[name] = reproducibility(anchors[name], summaries[name], REPRO_TOL)
        else:
            repro[name] = reproducibility(summaries[name][0], summaries[name][1:], REPRO_TOL)
    times_ = absolute_time_stats({n: reps["engines"][n]["seconds"] for n in runs})
    per_traj = {n: {key: t[key] / k for key in ("median_seconds", "ci_low", "ci_high")}
                for n, t in times_.items()}
    # Each engine's own account of where an ensemble's time went, median over the kept
    # rounds, as the nf capability reports it.
    solve_split = {}
    for name, rows in splits.items():
        if rows and rows[0]:
            med = {key: float(np.median([r[key] for r in rows])) for key in rows[0]}
            key = nf.SOLVE_KEY.get("bngsim" if name in BNGSIM_METHODS else name)
            if key in med:
                med["solve_seconds"] = med[key]
            solve_split[name] = med
    roles = {n: ("bngsim" if n in BNGSIM_METHODS else nf._role(n)) for n in engines}
    rec.update({
        "outcome": "PASS" if all(r["passed"] for r in repro.values()) else "NOT_REPRODUCIBLE",
        "measurements": {**info, "engines": {n: e.config() for n, e in engines.items()},
                         "engine_roles": roles,
                         "first_solve": first_solves(first_seconds, reps, roles),
                         "repetitions": reps, "reproducibility": repro, "times": times_,
                         "times_per_trajectory": per_traj, "solve_split": solve_split,
                         "presim": presim},
    })
    return rec


def run(job: Job, problem: Problem, ctx: dict[str, Any], sweep) -> dict[str, Any]:
    if job.kind == CORRECTNESS:
        return run_correctness(job, problem, ctx, sweep)
    if job.kind == TIMING:
        return run_timing(job, problem, ctx, sweep)
    raise ValueError(f"unknown job kind {job.kind!r}")
