"""The sweeps of BNGsim against BioNetGen's own simulators: run_network (ODE and exact
SSA) and standalone NFsim (docs/sweeps.md)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from bench import sweeps

REPO = Path(__file__).resolve().parents[1]


def _corpus(tmp_path: Path, name: str, models: list[dict]) -> Path:
    root = tmp_path / "sweeps"
    (root / "corpora").mkdir(parents=True, exist_ok=True)
    (root / "corpora" / f"{name}.json").write_text(json.dumps(
        {"corpus": name, "schema": 1, "models": models, "excluded": []}), encoding="utf-8")
    return root


def _bngl_entry(i: int, **protocol) -> dict:
    return {"id": f"m{i}", "model": f"fast/m{i}.bngl",
            "source": {"repo": "lanl/bngsim", "commit": "a" * 40, "path": f"m{i}.bngl",
                       "sha256": f"{i:064x}", "format": "bngl"},
            "class": "example", "protocol": {"netgen": "generate_network()", **protocol},
            "size": {"species": 3, "reactions": 4}}


def _isolated(name, fn):
    try:
        traj, config = fn(lambda s: None)
    except RuntimeError as exc:
        return {"error": str(exc), "seconds": 0.0}
    return {"trajectory": traj, "config": config, "seconds": 0.0}


# --------------------------------------------------------------------------- #
# bngsim-run_network: the ODE pair with run_network as the other engine
# --------------------------------------------------------------------------- #
def test_bngsim_run_network_jobs_name_run_network_and_its_version(tmp_path):
    sw = sweeps.SWEEPS["bngsim-run_network"]
    assert (sw.corpus, sw.kind, sw.pair) == ("bngl-ode", "ode", "run_network")
    root = _corpus(tmp_path, "bngl-ode", [_bngl_entry(1, t_start=0.0, t_end=1.0, n_steps=10)])
    _, js = sweeps.jobs(sw, root)
    c, t = js
    assert c.id == "bngsim-run_network/m1/bngsim-vs-run_network/auto/correctness"
    assert "run_network" in c.definition["reference_versions"]
    assert c.definition["arbitration"]["arbiters"] == ["roadrunner", "copasi"]
    assert t.requires == c.id and t.requires_outcomes == ("PASS",)


def test_run_network_is_not_asked_to_cap_its_step(monkeypatch, tmp_path):
    from bench.capabilities import ode, pair_ode

    off = np.ones((3, 1))
    calls = []
    monkeypatch.setattr(ode, "_cold_bngsim", lambda prep: (lambda stage: (off, {})))

    def cold_ref(name, prep, out, timeout):
        calls.append((name, prep["proto"].get("max_step")))
        return lambda stage: (2 * off, {})
    monkeypatch.setattr(ode, "_cold_reference", cold_ref)

    class Judge:
        def verdict(self, a, b):
            return {"passed": bool(np.allclose(a, b))}

        def agree(self, a, b):
            return None if a is None or b is None else bool(np.allclose(a, b))

    prep = {"format": "bngl", "proto": {"t_start": 0.0, "t_end": 1.0, "n_steps": 2,
                                        "rtol": 1e-9, "atol": 1e-12}}
    sw = sweeps.SWEEPS["bngsim-run_network"]
    a, _ = pair_ode.arbitrate(prep, off, 2 * off, sw, _isolated, tmp_path, 1.0, Judge())
    checks = {c["check"]: c for c in a["checks"]}
    assert checks["capped step"]["votes"] == []
    assert "not run" in checks["capped step"]["evidence"]
    assert all(step is None for name, step in calls if name == "run_network")
    # Both arbiters side with BNGsim's answer... here they side with neither (2x off).
    assert "third engine roadrunner" in checks and "third engine copasi" in checks


def test_run_network_has_no_presim_apart_from_its_solve():
    from bench.capabilities import pair_ode

    pre = pair_ode._presim("run_network", {"command": []})
    assert pre["total_seconds"] is None and "inside every solve" in pre["role"]
    # BNG3 is timed in-process, but its .net read is inside every timed run too.
    pre = pair_ode._presim("bng3", {})
    assert pre["total_seconds"] is None and "reads the .net" in pre["role"]
    assert pair_ode._presim("roadrunner", {"load_seconds": 0.5})["total_seconds"] == 0.5


# --------------------------------------------------------------------------- #
# bngsim-nfsim: BNGsim's NFsim against standalone NFsim
# --------------------------------------------------------------------------- #
def _nf_entry(i: int) -> dict:
    e = _bngl_entry(i)
    e["protocol"] = {"actions": 'simulate({method=>"nf",t_end=>10,n_steps=>20})'}
    e["tier"] = "fast"
    return e


def test_bngsim_nfsim_jobs_put_bngsims_nfsim_against_standalone_nfsim(tmp_path):
    sw = sweeps.SWEEPS["bngsim-nfsim"]
    assert sweeps.SWEEPS["rm-nfsim"].timing_names == ("nf_exact", "nf_reject")
    assert sw.timing_names == ("nf_reject", "nfsim")
    root = _corpus(tmp_path, "bngl-nf", [_nf_entry(1)])
    _, (c, t) = sweeps.jobs(sw, root)
    assert c.id == "bngsim-nfsim/m1/nf_reject-vs-nfsim/auto/correctness"
    assert c.definition["pair"] == ["nf_reject", "nfsim"]
    assert c.definition["setting"]["sessions"] == {"nf_reject": "NfsimSession"}
    assert "nfsim" in c.definition["reference_versions"]
    assert c.definition["arbitration"]["cross_checks"] == ["nf_exact"]
    # rm-nfsim's jobs keep their ids.
    _, (rc, _) = sweeps.jobs(sweeps.SWEEPS["rm-nfsim"], root)
    assert rc.id == "rm-nfsim/m1/nf_exact-vs-nf_reject/auto/correctness"
    assert "reference_versions" not in rc.definition


@pytest.mark.parametrize("name", ["bngsim-nfsim", "rm-nfsim"])
def test_nf_sweeps_run_no_standalone_rulemonkey(tmp_path, name):
    # nf_exact is the RuleMonkey the bngsim wheel embeds; a standalone driver pinned to
    # one version is not the same code across wheels, so no job names or keys one.
    root = _corpus(tmp_path, "bngl-nf", [_nf_entry(1)])
    _, (c, t) = sweeps.jobs(sweeps.SWEEPS[name], root)
    for job in (c, t):
        assert "rulemonkey" not in json.dumps(job.definition)
        assert "rm_driver" not in json.dumps(job.definition)
    assert "arbiter_versions" not in c.definition["arbitration"]


def _nf_prep():
    return {"nf": SimpleNamespace(phases=[SimpleNamespace(duration=1.0, n_points=3, sets=[])]),
            "names": ["A"], "text": "", "info": {}}


def test_bngsim_nfsim_arbitration_never_lets_nf_exact_vote(monkeypatch, tmp_path):
    from bench.capabilities import nf, pair_nf
    from bench.specs import Problem

    rng = np.random.default_rng(7)
    n = 200

    def ens(lam):
        return rng.poisson(lam, size=(n, 3, 1)).astype(float)
    # BNGsim's NFsim is off (20); standalone NFsim and nf_exact agree (10).
    stacks = {"nf_reject": ens(20.0), "nfsim": ens(10.0)}
    monkeypatch.setattr(nf, "_cold_bngsim", lambda name, prep, k, seed:
                        (lambda stage: (ens(20.0 if name == "nf_reject" else 10.0), {})))
    monkeypatch.setattr(nf, "_cold_reference", lambda name, prep, k, seed, w, t:
                        (lambda stage: (ens(10.0), {})))
    monkeypatch.setattr(nf, "_unsupported", lambda name, prep: None)
    problem = Problem(id="m", layer="breadth", title="m", source={}, publications=(),
                      verification={}, capabilities=("bngsim-nfsim",),
                      protocol={"bngsim-nfsim": {"replicates": n}})
    sw = sweeps.SWEEPS["bngsim-nfsim"]
    assert sw.arbiters == ("run_network",) and sw.cross_checks == ("nf_exact",)
    a, arrays = pair_nf.arbitrate(problem, _nf_prep(), stacks, sw, _isolated, tmp_path, 1.0,
                                  n, 1)
    checks = {c["check"]: c for c in a["checks"]}
    # nf_exact agrees with standalone NFsim and disagrees with nf_reject, and still casts
    # no vote; the model has no finite network, so run_network has none either.
    assert checks["cross-check nf_exact"]["votes"] == []
    assert "no vote" in checks["cross-check nf_exact"]["evidence"]
    assert "vs_nf_reject" in checks["cross-check nf_exact"]
    assert "vs_nfsim" in checks["cross-check nf_exact"]
    assert checks["third engine run_network"]["votes"] == []
    assert not any("rulemonkey" in name for name in checks)
    assert a["status"] == "unattributed"
    assert "fresh_nf_reject" in arrays and "fresh_nfsim" in arrays


def test_a_network_free_refusal_is_unsupported_in_both_sweeps(monkeypatch, tmp_path):
    from bench.capabilities import nf, pair_nf
    from bench.specs import Problem

    monkeypatch.setattr(nf, "_prepare", lambda p, ctx: {
        **_nf_prep(), "proto": {"replicates": 4, "seed": 1}})
    monkeypatch.setattr(nf, "_cold_bngsim", lambda name, prep, k, seed: (
        lambda stage: (_ for _ in ()).throw(RuntimeError(
            "UNSUPPORTED: RuleMonkeySession cannot set a parameter between steps"))))
    monkeypatch.setattr(nf, "_cold_reference", lambda name, prep, k, seed, w, t:
                        (lambda stage: (np.zeros((4, 3, 1)), {})))
    monkeypatch.setattr(nf, "_unsupported", lambda name, prep: None)
    monkeypatch.setattr(pair_nf, "run_isolated", lambda fn, budget, w: _isolated("x", fn))
    for name in ("rm-nfsim", "bngsim-nfsim"):
        problem = Problem(id="m", layer="breadth", title="m", source={}, publications=(),
                          verification={}, capabilities=(name,),
                          protocol={name: {"replicates": 4}})
        job = SimpleNamespace(kind="correctness")
        rec = pair_nf.run_correctness(job, problem, {"workdir": str(tmp_path),
                                                     "subprocess_timeout": 10.0},
                                      sweeps.SWEEPS[name])
        assert rec["outcome"] == "UNSUPPORTED", (name, rec)


@pytest.mark.parametrize("exact, reject, want", [
    ("TIMEOUT: no result within the 1200 s per-engine budget",
     "TIMEOUT: no result within the 1200 s per-engine budget", "TIMEOUT"),
    (None, "TIMEOUT: no result within the 1200 s per-engine budget", "TIMEOUT"),
    (None, "RuntimeError: nf_reject failed", "EXCEPTION")])
def test_rm_nfsim_failures_are_bngsims_own_never_the_models_or_a_references(
        monkeypatch, tmp_path, exact, reject, want):
    # Both sides of rm-nfsim are BNGsim's methods: two out of their budget is BNGsim's
    # TIMEOUT (not BAD_TEST), and nf_reject failing is not a reference failure.
    from bench.capabilities import nf, pair_nf
    from bench.specs import Problem

    errors = {"nf_exact": exact, "nf_reject": reject}

    def cold(name, prep, k, seed):
        def fn(stage):
            if errors[name]:
                raise RuntimeError(errors[name])
            return np.zeros((4, 3, 1)), {}
        return fn

    monkeypatch.setattr(nf, "_prepare", lambda p, ctx: {
        **_nf_prep(), "proto": {"replicates": 4, "seed": 1}})
    monkeypatch.setattr(nf, "_cold_bngsim", cold)
    monkeypatch.setattr(pair_nf, "run_isolated", lambda fn, budget, w: _isolated("x", fn))
    problem = Problem(id="m", layer="breadth", title="m", source={}, publications=(),
                      verification={}, capabilities=("rm-nfsim",),
                      protocol={"rm-nfsim": {"replicates": 4}})
    rec = pair_nf.run_correctness(SimpleNamespace(kind="correctness"), problem,
                                  {"workdir": str(tmp_path), "subprocess_timeout": 10.0},
                                  sweeps.SWEEPS["rm-nfsim"])
    assert rec["outcome"] == want, rec
    assert rec["nf_reject_error"] == reject


def test_bngsim_nfsim_rows_time_two_engines_per_trajectory():
    from bench import sweep_report

    sw = sweeps.SWEEPS["bngsim-nfsim"]
    assert sweep_report.timed(sw) == (("nf_reject", "nf_reject"), ("nfsim", "nfsim"))
    assert sweep_report.ratios(sw) == (("nfsim", "nf_reject"),)
    assert "ratio_nfsim_over_nf_reject" in sweep_report.columns(sw)


# --------------------------------------------------------------------------- #
# bngsim-run_network-ssa: exact SSA on the subset
# --------------------------------------------------------------------------- #
def _ssa_entry(i: int) -> dict:
    e = _bngl_entry(i, t_end=10.0, n_steps=20, replicates=100, timing_replicates=20)
    e["size"] = {"species": 3, "reactions": 4, "ssa_events": 500, "ssa_ms_run_network": 12.0}
    return e


def test_ssa_sweep_jobs_and_rows(tmp_path):
    from bench import sweep_report

    sw = sweeps.SWEEPS["bngsim-run_network-ssa"]
    assert (sw.corpus, sw.kind, sw.pair) == ("bngl-ssa", "ssa", "run_network")
    assert "structure-bngl-ssa" in sweeps.STRUCTURE
    root = _corpus(tmp_path, "bngl-ssa", [_ssa_entry(1)])
    probs, (c, t) = sweeps.jobs(sw, root)
    assert c.id == "bngsim-run_network-ssa/m1/bngsim-vs-run_network/auto/correctness"
    assert c.definition["protocol"]["seed"] == sweeps.SSA_SEED
    assert c.definition["model_preparation"]  # whole counts, for every engine
    assert c.definition["verdict"]["alpha"] == 1e-3
    assert t.requires == c.id and t.requires_outcomes == ("PASS",)
    assert c.est_seconds > 20 and t.est_seconds > 40
    assert sweep_report.timed(sw) == (("bngsim", "bngsim"), ("run_network", "other"))
    assert sweep_report.ratios(sw) == (("other", "bngsim"),)
    # The structure columns are read from the model's structure-bngl-ssa job.
    rec_dir = tmp_path / "r"
    from bench.results import freshness_key, result_path

    (sjob,) = sweeps.jobs(sweeps.SWEEPS["structure-bngl-ssa"], root)[1]
    assert sjob.id == sweeps.structure_job_id("bngl-ssa", "m1")
    fp = {"x": 1}
    path = result_path(rec_dir, sjob)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"outcome": "PASS", "key": freshness_key(sjob, fp),
                                "measurements": {"structure": {"conservation_laws": 2}}}),
                    encoding="utf-8")
    cells = sweep_report.structure_cells(sw, probs[0], rec_dir, fp)
    assert cells["structure_conservation_laws"] == 2


def test_ssa_arbitration_votes_and_skips_what_does_not_apply(monkeypatch, tmp_path):
    from bench.capabilities import pair_ssa, ssa

    rng = np.random.default_rng(11)
    n = 200

    def ens(lam):
        return rng.poisson(lam, size=(n, 3, 1)).astype(float)
    stacks = {"bngsim": ens(10.0), "run_network": ens(20.0)}
    monkeypatch.setattr(ssa, "_cold_bngsim", lambda prep, k, seed: (lambda stage: (ens(10.0), {})))
    # run_network is off on fresh seeds too; COPASI agrees with BNGsim; libRoadRunner
    # does not apply (a repeated reactant).
    monkeypatch.setattr(ssa, "_cold_reference", lambda name, prep, k, seed, w, t: (
        lambda stage: (ens(20.0 if name == "run_network" else 10.0), {})))
    monkeypatch.setattr(ssa, "_unsupported", lambda name, prep:
                        "UNSUPPORTED: A + A" if name == "roadrunner" else None)
    prep = {"proto": {"t_end": 2.0, "n_steps": 2, "seed": 1}, "species_names": ["A"],
            "network": None, "info": {"netfile_error": "unreadable"}}
    a, arrays = pair_ssa.arbitrate(prep, stacks, sweeps.SWEEPS["bngsim-run_network-ssa"],
                                   _isolated, tmp_path, 1.0, n, 1)
    checks = {c["check"]: c for c in a["checks"]}
    assert checks["fresh draw"]["votes"] == []
    assert checks["third engine copasi"]["votes"] == ["run_network"]
    assert checks["third engine roadrunner"]["votes"] == []
    assert checks["exact moments"]["votes"] == []
    assert "not applicable" in checks["exact moments"]["evidence"]
    assert a["status"] == "attributed" and a["wrong"] == "run_network"
    assert "arbiter_copasi" in arrays and "fresh_bngsim" in arrays


def _subset_tool():
    spec = importlib.util.spec_from_file_location("build_ssa_subset",
                                                  REPO / "tools" / "build_ssa_subset.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_the_ssa_subset_rule_and_ensemble_sizes():
    tool = _subset_tool()
    base = [_bngl_entry(i, t_start=0.0, t_end=5.0, n_steps=500) for i in range(1, 5)]
    corpus = {"built_from": {"repo": "lanl/bngsim"}, "models": base}
    probes = {
        "m1": {"id": "m1", "network": {"species": 3, "reactions": 4},
               "probe": {"seconds": 0.01, "events": 200, "bionetgen": "2.9.5"}},
        "m2": {"id": "m2", "network": {"species": 3, "reactions": 4},
               "probe": {"seconds": 2.0, "events": 900_000, "bionetgen": "2.9.5"}},
        "m3": {"id": "m3", "reason": "5000000 events in one trajectory, more than 1000000",
               "probe": {"seconds": 3.0, "events": 5_000_000}},
        "m4": {"id": "m4", "reason": "its time course starts at t = 1, not 0"},
    }
    doc = tool.build(corpus, probes)
    assert doc["corpus"] == "bngl-ssa" and doc["n_models"] == 2
    m1, m2 = doc["models"]
    assert m1["protocol"]["n_steps"] == tool.MAX_INTERVALS  # 500 output intervals capped
    assert (m1["protocol"]["replicates"], m1["protocol"]["timing_replicates"]) == (1000, 100)
    assert (m2["protocol"]["replicates"], m2["protocol"]["timing_replicates"]) == (100, 5)
    assert m1["size"]["ssa_events"] == 200 and m1["size"]["ssa_ms_run_network"] == 10.0
    assert [e["id"] for e in doc["excluded"]] == ["m3", "m4"]
    assert doc["rule"]["max_events"] == tool.MAX_EVENTS


def test_the_committed_ssa_subset_keeps_to_its_rule():
    doc = sweeps.load_corpus(REPO / "sweeps", "bngl-ssa")
    ode_doc = sweeps.load_corpus(REPO / "sweeps", "bngl-ode")
    ode = {m["id"]: m for m in ode_doc["models"]}
    rule = doc["rule"]
    assert doc["n_models"] == len(doc["models"])
    ids = [m["id"] for m in doc["models"]] + [e["id"] for e in doc["excluded"]]
    assert len(ids) == len(set(ids)) and set(ode) <= set(ids)
    # bng_parity's own exact-SSA track joins at the pin bngl-ode reads.
    assert doc["built_from"]["ssa_track"]["commit"] == ode_doc["built_from"]["commit"]
    for m in doc["models"]:
        if m.get("track") == "ssa":
            assert m["id"] not in ode and m["source"]["repo"] == "lanl/bngsim"
            assert m["source"]["commit"] == ode_doc["built_from"]["commit"]
        else:
            src = ode[m["id"]]
            assert m["source"] == src["source"]
            assert m["protocol"]["netgen"] == src["protocol"]["netgen"]
        assert 1 <= m["probe"]["events"] <= rule["max_events"]
        assert m["probe"]["seconds"] <= rule["probe_seconds"]
        if "max_ensemble_seconds" in rule:  # rule 5, from a rebuild on
            assert m["protocol"]["replicates"] * m["probe"]["seconds"] \
                <= rule["max_ensemble_seconds"]
        assert m["size"]["species"] <= rule["max_species"]
        assert m["protocol"]["n_steps"] <= rule["max_intervals"]
    assert all(e.get("reason") for e in doc["excluded"])


@pytest.mark.parametrize("name", ["bngsim-run_network", "bngsim-run_network-ssa",
                                 "bngsim-bng3-net", "bngsim-bng3-sbml", "bngsim-nfsim",
                                 "scipy-net", "scipy-bngsim-rhs-net", "scipy-scan-net",
                                 "scipy-bngsim-rhs-scan-net"])
def test_the_new_sweeps_are_pairwise_and_have_reports(name):
    from bench import sweep_report

    assert name in sweeps.PAIRWISE
    sw = sweeps.SWEEPS[name]
    cols = sweep_report.columns(sw)
    assert "counted" in cols and any(c.startswith("ratio_") for c in cols)


def test_a_timing_whose_other_engine_failed_is_not_counted(tmp_path):
    from bench import sweep_report
    from bench.results import freshness_key, key_parts, result_path

    sw = sweeps.SWEEPS["bngsim-run_network"]
    root = _corpus(tmp_path, "bngl-ode", [_bngl_entry(1, t_start=0.0, t_end=1.0, n_steps=10)])
    probs, (c, t) = sweeps.jobs(sw, root)
    results = tmp_path / "r"
    fps = {"correctness": {"bngsim": "x"}, "timing": {"bngsim": "x", "node_type": "n"}}

    def write(job, outcome, **extra):
        path = result_path(results, job)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"job": job.id, "kind": job.kind, "outcome": outcome,
                                    "key": freshness_key(job, fps[job.kind]),
                                    "key_parts": key_parts(job, fps[job.kind]), **extra}))
    times = {"bngsim": {"median_seconds": 0.5, "ci_low": 0.4, "ci_high": 0.6}}
    write(c, "PASS")
    write(t, "PASS", run_network_error="RuntimeError: run_network produced no .cdat",
          measurements={"times": times})
    r = sweep_report.row(sw, c, t, results, fps, {c.id: c, t.id: t}, probs[0])
    assert r["bngsim_solve_s"] == 0.5 and r["other_solve_s"] is None
    assert not r["counted"] and r["ratio_other_over_bngsim"] is None
    # The row says which engine was not timed, and why.
    assert r["timing"] == ("PASS (run_network not timed: "
                           "RuntimeError: run_network produced no .cdat)")
    write(t, "PASS", measurements={"times": {**times, "run_network": {
        "median_seconds": 1.0, "ci_low": 0.9, "ci_high": 1.1}}})
    r = sweep_report.row(sw, c, t, results, fps, {c.id: c, t.id: t}, probs[0])
    assert r["counted"] and r["ratio_other_over_bngsim"] == pytest.approx(2.0)
    assert r["timing"] == "PASS"


# --------------------------------------------------------------------------- #
# A fresh process per solve (run_network, standalone NFsim): what is timed, where
# it runs from, and how a ratio against it is labeled
# --------------------------------------------------------------------------- #
def test_a_ratio_against_a_fresh_process_is_not_called_a_warm_solve():
    from bench import sweep_report as sr

    S = sweeps.SWEEPS
    assert sr.ratio_label(S["rr-net"], "other", "bngsim") == "warm solve"
    assert sr.ratio_label(S["rm-nfsim"], "nf_reject", "nf_exact") == "warm solve"
    assert sr.ratio_label(S["scipy-net"], "other", "bngsim") == "warm solve"
    assert sr.ratio_label(S["scipy-bngsim-rhs-net"], "other", "bngsim") == "warm solve"
    assert sr.ratio_label(S["bngsim-run_network"], "other", "bngsim") == (
        "per solve, run_network a fresh process each (start-up included)")
    assert sr.ratio_label(S["bngsim-run_network-ssa"], "other", "bngsim") == (
        "per trajectory, run_network a fresh process each (start-up included)")
    assert sr.ratio_label(S["bngsim-bng3-net"], "other", "bngsim") == (
        "per solve, bng3 reading the .net in every run (input included)")
    assert sr.ratio_label(S["bngsim-bng3-sbml"], "other", "bngsim") == (
        "per solve, bng3 reading the .net in every run (input included)")
    assert sr.ratio_label(S["bngsim-nfsim"], "nfsim", "nf_reject") == (
        "per trajectory, nfsim a fresh process each (start-up included)")
    assert sr.ratio_label(S["rm-nfsim"], "nfsim", "nf_exact").startswith("per trajectory, nfsim")


def _nf_row(i: int, **cells) -> dict:
    return {"model": f"m{i}", "species": 3, "outcome": "PASS", "compared": "ensembles",
            "finding": "PASS", "timing": "PASS", "attribution": "", "attributed_wrong": "",
            "refuted_by": "", "reviewed_attribution": None, "counted": True, **cells}


def test_the_summary_leads_with_the_own_solve_against_a_fresh_process():
    from bench import sweep_report as sr

    rows = [_nf_row(i, ratio_nfsim_over_nf_reject=8.0, nfsim_own_solve_s=1.2,
                    nf_reject_own_solve_s=1.0, ratio_nf_reject_over_nf_exact=1.0,
                    nf_exact_own_solve_s=1.5, ratio_nfsim_over_nf_exact=8.0)
            for i in range(3)]
    lines = sr.render(sweeps.SWEEPS["bngsim-nfsim"], rows)
    ratio = [ln for ln in lines if ln.startswith("- nfsim/nf_reject")]
    assert ratio[0].startswith("- nfsim/nf_reject own solve per trajectory")
    assert ratio[1].startswith("- nfsim/nf_reject per trajectory, nfsim a fresh process each")
    assert not any("warm solve" in ln for ln in ratio)
    # Between BNGsim's two in-process methods the warm solve still leads.
    lines = sr.render(sweeps.SWEEPS["rm-nfsim"], rows)
    ratio = [ln for ln in lines if ln.startswith("- nf_reject/nf_exact")]
    assert ratio[0].startswith("- nf_reject/nf_exact warm solve")
    assert ratio[1].startswith("- nf_reject/nf_exact own solve")
    ratio = [ln for ln in lines if ln.startswith("- nfsim/nf_exact")]
    assert ratio[0].startswith("- nfsim/nf_exact own solve")


def test_only_the_run_network_sweeps_key_their_timed_unit(tmp_path):
    entry = _bngl_entry(1, t_start=0.0, t_end=1.0, n_steps=10)
    for name, unit in (("bngsim-run_network", {"run_network": 2}),
                       ("bngsim-bng3-net", None), ("rr-net", None)):
        _, (c, t) = sweeps.jobs(sweeps.SWEEPS[name], _corpus(tmp_path / name, "bngl-ode",
                                                              [entry]))
        assert t.definition.get("timed_unit") == unit and "timed_unit" not in c.definition
    # BNG3 re-reads its .net in-process; it is not a fresh subprocess to stage.
    sbml = {"id": "m1", "source": {"repo": "r", "commit": "a" * 40, "path": "m.xml",
                                    "sha256": "1" * 64, "format": "sbml"},
            "protocol": {"t_start": 0.0, "t_end": 1.0, "n_steps": 10}}
    _, (c, t) = sweeps.jobs(sweeps.SWEEPS["bngsim-bng3-sbml"],
                            _corpus(tmp_path / "bng3-sbml", "biomodels", [sbml]))
    assert "timed_unit" not in t.definition and "timed_unit" not in c.definition
    _, (c, t) = sweeps.jobs(sweeps.SWEEPS["bngsim-run_network-ssa"],
                            _corpus(tmp_path / "ssa", "bngl-ssa", [_ssa_entry(1)]))
    assert t.definition["timed_unit"] == {"run_network": 2} and "timed_unit" not in c.definition


@pytest.fixture
def fake_bng(tmp_path, monkeypatch):
    """``_fake_run_network``, with the cached launch prefix cleared before and after,
    so no other test sees the stand-in's."""
    from bench import env

    env.run_network_launch.cache_clear()
    yield _fake_run_network(tmp_path, monkeypatch)
    env.run_network_launch.cache_clear()


def _executable(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")
    path.chmod(0o755)


RUN_NETWORK_NO_ARGS = "echo 'run_network 3.0'; exit 1"


def _fake_run_network(tmp_path: Path, monkeypatch, loader: str = RUN_NETWORK_NO_ARGS) -> Path:
    """A BioNetGen tree with a run_network binary and a glibc loader tree, as
    ``bench fetch-bionetgen`` and ``fetch-glibc`` leave them: stand-in scripts, the
    loader doing ``loader`` (by default what run_network with no arguments does: print
    its version, and exit 1)."""
    from bench import env

    bng = tmp_path / "BioNetGen"
    (bng / "bin").mkdir(parents=True)
    _executable(bng / "bin" / "run_network", "#!/bin/sh\nexit 1\n")
    glibc = tmp_path / "glibc" / "rocky-test"
    (glibc / "tree" / "lib64").mkdir(parents=True)
    _executable(glibc / "tree" / "lib64" / "ld-linux-x86-64.so.2", f"#!/bin/sh\n{loader}\n")
    (glibc / "tree" / "lib64" / "libc.so.6").symlink_to("ld-linux-x86-64.so.2")
    (glibc / env.GLIBC_MARKER).write_text(json.dumps(
        {"tag": "rocky-test", "ld_so": "tree/lib64/ld-linux-x86-64.so.2",
         "library_path": ["tree/lib64"]}), encoding="utf-8")
    monkeypatch.setenv("BNGPATH", str(bng))
    monkeypatch.setenv("BENCH_GLIBC_ROOT", str(glibc))
    return bng


def test_run_network_is_launched_from_a_copy_on_scratch_while_staged(tmp_path, fake_bng):
    from bench import env

    bng = fake_bng
    before = (env.run_network_bin(), env.run_network_launch())
    dest = tmp_path / "scratch" / "launch"
    with env.run_network_staged(dest) as where:
        assert env.run_network_bin() == dest / "bin" / "run_network"
        assert env.run_network_bin().read_bytes() == (bng / "bin" / "run_network").read_bytes()
        launch = env.run_network_launch()
        assert launch[0] == str(dest / "glibc" / "rocky-test" / "tree" / "lib64"
                                / "ld-linux-x86-64.so.2")
        assert launch[2] == str(dest / "glibc" / "rocky-test" / "tree" / "lib64")
        assert (dest / "glibc" / "rocky-test" / "tree" / "lib64" / "libc.so.6").is_symlink()
    assert where["copied_to_scratch"] is True and where["glibc_loader"] is True
    assert "error" not in where
    assert (env.run_network_bin(), env.run_network_launch()) == before


def test_a_copy_that_does_not_launch_leaves_run_network_where_it_is(tmp_path, monkeypatch):
    from bench import env

    env.run_network_launch.cache_clear()
    try:
        bng = _fake_run_network(tmp_path, monkeypatch, loader=(
            "echo 'run_network: error while loading shared libraries: libc.so.6' >&2; exit 127"))
        with env.run_network_staged(tmp_path / "launch") as where:
            assert env.run_network_bin() == bng / "bin" / "run_network"
            assert env.run_network_launch()[0].startswith(str(tmp_path / "glibc"))
    finally:
        env.run_network_launch.cache_clear()
    assert where["copied_to_scratch"] is False
    assert where["error"].startswith("OSError: the copy does not launch")


@pytest.mark.parametrize("loader, why", [
    ("kill -KILL $$", "killed by signal 9"),  # (a SIGSEGV would leave a core file)
    ("echo 'cannot execute binary file' >&2; exit 126",
     "exit status 126 without run_network's version line: cannot execute binary file"),
    ("exit 0", "exit status 0 without run_network's version line, and no output"),
])
def test_a_copy_that_crashes_or_says_nothing_is_not_taken_as_launching(
        tmp_path, monkeypatch, loader, why):
    # Only a run_network that prints its version line has launched: a signal, or an
    # exit with no version line (whatever the status), leaves it where it is.
    from bench import env

    env.run_network_launch.cache_clear()
    try:
        bng = _fake_run_network(tmp_path, monkeypatch, loader=loader)
        with env.run_network_staged(tmp_path / "launch") as where:
            assert env.run_network_bin() == bng / "bin" / "run_network"
    finally:
        env.run_network_launch.cache_clear()
    assert where["copied_to_scratch"] is False
    assert where["error"] == f"OSError: the copy does not launch: {why}"


def test_the_doctor_and_the_staging_read_one_list_of_loader_failures():
    import inspect

    from bench import cli, env

    assert "from .env import LOAD_FAILURES" in inspect.getsource(cli._check_nfsim_loads)
    assert not hasattr(cli, "_LOAD_FAILURES")
    assert "not found (required by" in env.LOAD_FAILURES


def test_a_copy_that_fails_leaves_run_network_where_it_is(tmp_path, monkeypatch):
    from bench import env

    monkeypatch.setenv("BNGPATH", str(tmp_path / "missing"))
    monkeypatch.delenv("BENCH_GLIBC_ROOT", raising=False)
    with env.run_network_staged(tmp_path / "launch") as where:
        assert env.run_network_bin() == tmp_path / "missing" / "bin" / "run_network"
    assert where["copied_to_scratch"] is False and "FileNotFoundError" in where["error"]


class _SlowRead:
    """A fresh process per solve: ``launch`` writes its output at once, ``read``
    takes ``READ_S`` to parse it, as run_network's ``.cdat`` read does (slower here, so
    a timing that holds it cannot be mistaken for one that does not)."""

    READ_S = 0.2

    def __init__(self, out: Path, values: np.ndarray):
        self.out, self.values, self.bins = out, values, []

    def launch(self) -> Path:
        from bench import env

        self.bins.append(env.run_network_bin())
        self.out.parent.mkdir(parents=True, exist_ok=True)
        np.save(self.out, self.values)
        return self.out

    def read(self, out: Path) -> np.ndarray:
        import time

        time.sleep(self.READ_S)
        return np.load(out)

    def run(self):
        return self.read(self.launch())

    warm = run

    @staticmethod
    def trajectory(values):
        return np.array(values)

    def config(self):
        return {"command": ["-o", "<out>"]}


TIMING_ONCE = {"warmup_rounds": 1, "min_rounds": 2, "max_rounds": 2, "budget_seconds": 0.0}


def test_run_networks_ode_timing_holds_its_process_alone(tmp_path, monkeypatch, fake_bng):
    from bench.capabilities import ode, pair_ode

    values = np.ones((3, 2))

    class Bngsim:
        def run(self):
            return SimpleNamespace(species=values)

        warm = run

        @staticmethod
        def trajectory(result):
            return np.array(result.species)

        def config(self, result=None):
            return {"load_seconds": 0.0, "codegen_seconds": 0.0}

    engines = []

    def reference(name, prep, *, sparse, out_prefix, timeout):
        engines.append(_SlowRead(Path(f"{out_prefix}.npy"), values))
        return engines[-1]
    monkeypatch.setattr(pair_ode, "prepare", lambda problem, ctx: {
        "format": "bngl", "proto": {"t_start": 0.0, "t_end": 1.0, "n_steps": 2}, "info": {}})
    monkeypatch.setattr(ode, "_build_bngsim", lambda prep: Bngsim())
    monkeypatch.setattr(ode, "_build_reference", reference)
    monkeypatch.setattr(pair_ode, "correctness_failures", lambda job, ctx, names: {})
    monkeypatch.setattr(pair_ode, "isolated_trial", lambda fn, budget, d: (fn(), (None, {}))[1])
    job = SimpleNamespace(definition={"timing": TIMING_ONCE})
    ctx = {"workdir": str(tmp_path / "work"), "subprocess_timeout": 60.0}
    rec = pair_ode.run_timing(job, None, ctx, sweeps.SWEEPS["bngsim-run_network"])
    assert rec["outcome"] == "PASS", rec
    m = rec["measurements"]
    # The read of its output is outside the timed call (it would be >= 0.2 s inside).
    assert m["times"]["run_network"]["median_seconds"] < _SlowRead.READ_S / 2
    assert m["reproducibility"]["run_network"]["passed"]
    # It ran from the copy on the job's scratch, and the record says so.
    assert m["run_network_launch"]["copied_to_scratch"] is True
    launched = engines[-1].bins
    assert launched and all(b == tmp_path / "work" / "launch" / "bin" / "run_network"
                            for b in launched)


def test_run_networks_ssa_timing_holds_its_processes_alone(tmp_path, monkeypatch, fake_bng):
    from bench.capabilities import pair_ssa, ssa

    traj = np.ones((3, 2))

    class Bngsim:
        def ensemble(self, k, seed):
            return np.stack([traj] * k)

        def config(self):
            return {"load_seconds": 0.0, "codegen_seconds": 0.0}

    class RunNetwork:
        def __init__(self):
            self.bins = []

        def ensemble(self, k, seed):
            return self.read_ensemble(self.launch_ensemble(k, seed))

        def launch_ensemble(self, k, seed):
            from bench import env

            self.bins.append(env.run_network_bin())
            return [k] * k

        def read_ensemble(self, out):
            import time

            time.sleep(_SlowRead.READ_S)
            return np.stack([traj] * len(out))

        def config(self):
            return {"method": "ssa"}

    rn = RunNetwork()
    monkeypatch.setattr(ssa, "_prepare", lambda problem, ctx: {
        "proto": {"timing_replicates": 2, "seed": 1, "t_end": 1.0, "n_steps": 2}, "info": {}})
    monkeypatch.setattr(pair_ssa, "_ssa_problem", lambda problem: problem)
    monkeypatch.setattr(ssa, "_build_bngsim", lambda prep: Bngsim())
    monkeypatch.setattr(ssa, "_build_reference", lambda name, prep, out_prefix, timeout: rn)
    monkeypatch.setattr(pair_ssa, "correctness_failures", lambda job, ctx, names: {})
    monkeypatch.setattr(pair_ssa, "isolated_trial", lambda fn, budget, d: (fn(), (None, {}))[1])
    job = SimpleNamespace(definition={"timing": TIMING_ONCE})
    ctx = {"workdir": str(tmp_path / "work"), "subprocess_timeout": 60.0}
    rec = pair_ssa.run_timing(job, None, ctx, sweeps.SWEEPS["bngsim-run_network-ssa"])
    assert rec["outcome"] == "PASS", rec
    m = rec["measurements"]
    assert m["times"]["run_network"]["median_seconds"] < _SlowRead.READ_S / 2
    assert m["run_network_launch"]["copied_to_scratch"] is True
    assert rn.bins and all(b == tmp_path / "work" / "launch" / "bin" / "run_network"
                           for b in rn.bins)


def test_an_ssa_ensembles_processes_each_write_their_own_output(tmp_path, monkeypatch):
    import sys

    from bench.capabilities import pair_ssa, ssa

    writer = ("import sys, numpy as np; p = sys.argv[1]; "
              "np.savetxt(p + '.cdat', np.column_stack([np.arange(3.0), "
              "np.full(3, float(sys.argv[2])), np.zeros(3)]), header='time A B')")
    monkeypatch.setattr(ssa, "run_network_command", lambda net, proto, prefix, seed, method:
                        [sys.executable, "-c", writer, str(prefix), str(seed)])
    net = tmp_path / "m.net"
    net.write_text("begin species\n1 A() 1\n2 B() 0\nend species\n", encoding="utf-8")
    eng = ssa.RunNetworkSSA(net, {"t_end": 1.0, "n_steps": 2}, tmp_path / "rn" / "rn",
                            timeout=60.0)
    run, capture = pair_ssa.timed_ensemble(eng, 3, 10)
    out = run()
    assert len(set(out)) == 3 and all(p.exists() for p in out)
    np.testing.assert_array_equal(eng.read_ensemble(out)[:, 0, 0], [10.0, 11.0, 12.0])
    assert not any(p.exists() for p in out)  # read, then removed
    summary = capture(run())
    np.testing.assert_array_equal(summary, ssa._summary(eng.ensemble(3, 10)))


def test_an_ensemble_planned_past_half_the_budget_is_left_out():
    tool = _subset_tool()
    corpus = {"built_from": {"repo": "lanl/bngsim"},
              "models": [_bngl_entry(i, t_start=0.0, t_end=5.0, n_steps=10) for i in (1, 2)]}
    probes = {f"m{i}": {"id": f"m{i}", "network": {"species": 3, "reactions": 4},
                        "probe": {"seconds": s, "events": 500, "bionetgen": "2.9.5"}}
              for i, s in ((1, 5.9), (2, 6.5))}
    doc = tool.build(corpus, probes)
    assert doc["rule"]["max_ensemble_seconds"] == 600.0
    assert [m["id"] for m in doc["models"]] == ["m1"]
    (ex,) = doc["excluded"]
    assert ex["id"] == "m2" and "plans 650 s, more than 600 s" in ex["reason"]
    assert ex["probe"]["seconds"] == 6.5


def test_the_ode_sweep_times_the_real_run_networks_process_alone(tmp_path, monkeypatch):
    import sys

    from bench.capabilities import ode, pair_ode

    prefix = tmp_path / "run_network"
    writer = ("import sys, numpy as np; np.savetxt(sys.argv[1] + '.cdat', "
              "np.column_stack([np.arange(3.0), [1.0, 2.0, 3.0]]), header='time A')")
    monkeypatch.setattr(ode, "run_network_command", lambda net, proto, out:
                        [sys.executable, "-c", writer, str(out)])
    eng = ode.RunNetworkODE(tmp_path / "m.net", {"t_start": 0.0, "t_end": 2.0, "n_steps": 2},
                            prefix, sparse=False, timeout=60.0)
    run, capture = pair_ode.timed_unit(eng)
    assert run == eng.launch  # the process alone, not warm (launch + read)
    out = run()
    assert out == Path(f"{prefix}.cdat") and out.exists()
    np.testing.assert_array_equal(capture(out), [[1.0], [2.0], [3.0]])
    # A file an earlier launch left cannot stand in for a launch that wrote none.
    eng.cmd = [sys.executable, "-c", "pass"]
    with pytest.raises(RuntimeError, match="produced no .cdat"):
        eng.launch()


def test_an_ssa_launch_does_not_take_an_earlier_launchs_output(tmp_path, monkeypatch):
    import sys

    from bench.capabilities import ssa

    monkeypatch.setattr(ssa, "run_network_command", lambda net, proto, prefix, seed, method:
                        [sys.executable, "-c", "pass"])
    net = tmp_path / "m.net"
    net.write_text("begin species\n1 A() 1\nend species\n", encoding="utf-8")
    eng = ssa.RunNetworkSSA(net, {"t_end": 1.0, "n_steps": 2}, tmp_path / "rn" / "rn",
                            timeout=60.0)
    Path(f"{eng.out_prefix}0.cdat").write_text("# time A\n0 1\n0.5 1\n1 1\n")
    with pytest.raises(RuntimeError, match="produced no .cdat"):
        eng.launch_ensemble(1, 1)


def _rn_rows(tmp_path, launch: dict | None = None, *, stale: bool = False,
             error: str | None = None):
    """One bngsim-run_network row, both engines timed, from a timing record with this
    ``run_network_launch``; ``stale``, keyed on another definition."""
    from bench import sweep_report
    from bench.results import freshness_key, key_parts, result_path

    sw = sweeps.SWEEPS["bngsim-run_network"]
    root = _corpus(tmp_path, "bngl-ode", [_bngl_entry(1, t_start=0.0, t_end=1.0, n_steps=10)])
    probs, (c, t) = sweeps.jobs(sw, root)
    results = tmp_path / "r"
    fps = {"correctness": {"bngsim": "x"}, "timing": {"bngsim": "x", "node_type": "n"}}
    times = {"bngsim": {"median_seconds": 0.5}, "run_network": {"median_seconds": 1.0}}
    for job, extra in ((c, {}), (t, {"measurements": {
            "times": times, **({"run_network_launch": launch} if launch else {})},
            **({"run_network_error": error} if error else {})})):
        path = result_path(results, job)
        path.parent.mkdir(parents=True, exist_ok=True)
        fp = {**fps[job.kind], "stale": True} if (stale and job is t) else fps[job.kind]
        path.write_text(json.dumps({"job": job.id, "kind": job.kind, "outcome": "PASS",
                                    "key": freshness_key(job, fp),
                                    "key_parts": key_parts(job, fp), **extra}))
    return sw, sweep_report.row(sw, c, t, results, fps, {c.id: c, t.id: t}, probs[0])


def test_a_run_network_not_launched_from_its_scratch_copy_is_shown_and_not_counted(tmp_path):
    from bench import sweep_report

    ok = {"copied_to_scratch": True, "filesystem": "tmpfs", "source_filesystem": "nfs"}
    sw, r = _rn_rows(tmp_path / "a", ok)
    assert r["counted"] and r["run_network_launched_from"] == "scratch copy (tmpfs)"
    assert "run_network_launched_from" in sweep_report.columns(sw)
    assert "run_network_launched_from" not in sweep_report.columns(sweeps.SWEEPS["rr-net"])
    failed = {"copied_to_scratch": False, "source_filesystem": "nfs",
              "error": "OSError: [Errno 28] No space left on device"}
    _, r = _rn_rows(tmp_path / "b", failed)
    assert not r["counted"] and r["ratio_other_over_bngsim"] is None
    assert r["run_network_launched_from"] == "repository .cache (nfs)"
    assert r["timing"] == ("PASS (run_network not launched from a scratch copy: "
                           "OSError: [Errno 28] No space left on device)")


def test_a_timing_that_is_not_current_is_not_counted(tmp_path):
    _, r = _rn_rows(tmp_path / "a", {"copied_to_scratch": True}, stale=True)
    assert r["current"] is False and not r["counted"] and r["ratio_other_over_bngsim"] is None
    # Shown with its times, and the cell says what moved since it ran.
    assert r["timing"] == "PASS (not current: stale changed; not counted)"
    assert r["bngsim_solve_s"] == 0.5
    _, r = _rn_rows(tmp_path / "b", {"copied_to_scratch": True})
    assert r["current"] is True and r["counted"] and r["timing"] == "PASS"


def _rn_section(tmp_path, timings: list[dict]):
    """A bngsim-run_network corpus of one model per entry of ``timings``, each with a
    current PASS correctness record and a PASS timing record with that entry's
    ``node_type`` (the timing fingerprint's), ``launch`` and ``stale``; and the
    arguments to publish it with."""
    import argparse

    from bench.results import freshness_key, key_parts, result_path

    sw = sweeps.SWEEPS["bngsim-run_network"]
    root = _corpus(tmp_path, "bngl-ode", [_bngl_entry(i + 1, t_start=0.0, t_end=1.0,
                                                      n_steps=10) for i in range(len(timings))])
    _, js = sweeps.jobs(sw, root)
    results = tmp_path / "r"
    fps = {"correctness": {"bngsim": "x"}, "timing": {"bngsim": "x", "node_type": "A"}}
    env = {"bngsim": {"version": "0.19.0", "build_commit": "b1"}}
    cs = [j for j in js if j.kind == "correctness"]
    ts = {j.requires: j for j in js if j.kind == "timing"}
    times = {"bngsim": {"median_seconds": 0.5}, "run_network": {"median_seconds": 9.0}}
    for c, spec in zip(cs, timings):
        t = ts[c.id]
        fp_t = {**fps["timing"], "node_type": spec["node_type"]}
        for job, fp, extra in (
                (c, fps["correctness"], {"environment": env}),
                (t, fp_t, {"environment": {**env, "node_type": spec["node_type"]},
                           "measurements": {"times": times,
                                            "run_network_launch": spec["launch"]}})):
            path = result_path(results, job)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({"job": job.id, "kind": job.kind, "outcome": "PASS",
                                        "key": freshness_key(job, fp),
                                        "key_parts": key_parts(job, fp), **extra}))
    args = argparse.Namespace(names=[sw.name], root=root, results=results, sample=None,
                              match=[], jobs_from=None, out=tmp_path / "pub")
    return sw, args, fps


COPIED = {"copied_to_scratch": True, "filesystem": "tmpfs", "source_filesystem": "nfs"}
NOT_COPIED = {"copied_to_scratch": False, "source_filesystem": "nfs",
              "error": "OSError: [Errno 28] No space left on device"}


def test_a_pilot_section_refuses_a_timing_it_shows_from_another_node_type(tmp_path):
    # m2's timing was measured on node type B: not current where A times, so not
    # counted, but its times are still shown, so the section's one-node-type check
    # must see it, pilot or not.
    from bench import sweep_cli, sweep_report

    sw, args, fps = _rn_section(tmp_path, [{"node_type": "A", "launch": COPIED},
                                           {"node_type": "B", "launch": COPIED}])
    rows, _, trecs = sweep_report.rows_for(sw.name, sweep_cli.load, args, fps)
    assert [r["counted"] for r in rows] == [True, False] and len(trecs) == 2
    with pytest.raises(sweep_report.PublishError, match="2 node types"):
        sweep_report.publish(sw.name, sweep_cli.load, args, fps, allow_partial=True)


def test_a_section_with_run_network_timed_from_cache_is_not_whole(tmp_path):
    # A copy that failed leaves a current timing, so nothing re-runs it, and it is not
    # counted: a release section refuses it, and a pilot says it is partial.
    import json as _json

    from bench import sweep_cli, sweep_report

    sw, args, fps = _rn_section(tmp_path, [{"node_type": "A", "launch": COPIED},
                                           {"node_type": "A", "launch": NOT_COPIED}])
    with pytest.raises(sweep_report.PublishError,
                       match=r"1 timed with run_network launched from the repository's \.cache"):
        sweep_report.publish(sw.name, sweep_cli.load, args, fps)
    out = sweep_report.publish(sw.name, sweep_cli.load, args, fps, allow_partial=True)
    prov = _json.loads((out / "provenance.json").read_text())
    assert prov["partial"] is True and prov["timed"] == 1 and prov["node_type"] == "A"
    # With both launched from their copies, the section is whole.
    sw, args, fps = _rn_section(tmp_path / "whole", [{"node_type": "A", "launch": COPIED},
                                                     {"node_type": "A", "launch": COPIED}])
    out = sweep_report.publish(sw.name, sweep_cli.load, args, fps)
    prov = _json.loads((out / "provenance.json").read_text())
    assert prov["partial"] is False and prov["timed"] == 2


def test_an_error_in_a_timing_cell_is_one_line_and_does_not_break_the_table(tmp_path):
    from bench import sweep_report

    sw, r = _rn_rows(tmp_path, {"copied_to_scratch": True},
                     error="RuntimeError: run_network failed |\n  exit 1")
    assert r["timing"] == "PASS (run_network not timed: RuntimeError: run_network failed | exit 1)"
    (line,) = [ln for ln in sweep_report.render(sw, [r]) if ln.startswith("| m1 |")]
    assert "failed \\| exit 1" in line and line.count(" | ") == 7


def test_the_readers_fixed_species_rule_keys_only_a_net_sens_correctness_job(tmp_path):
    # Its sens species check is the only sweep result the rule changed (five bngl-ode
    # models); the SBML and Antimony paths never read a .net, and a timing runs only
    # after a PASS.
    from bench import netfile

    root = _corpus(tmp_path, "bngl-ode", [_bngl_entry(1, t_end=1.0, n_steps=2)])
    for name in ("amici-sens-net", "settings-sens-net"):
        _, js = sweeps.jobs(sweeps.SWEEPS[name], root)
        by_kind = {j.kind: j for j in js}
        assert by_kind["correctness"].definition["fixed_species"] == netfile.FIXED_SPECIES
        assert "fixed_species" not in by_kind["timing"].definition
    _, js = sweeps.jobs(sweeps.SWEEPS["bngsim-run_network-ssa"],
                        _corpus(tmp_path / "ssa", "bngl-ssa",
                                [_bngl_entry(2, t_end=1.0, n_steps=2, replicates=10)]))
    assert not any("fixed_species" in j.definition for j in js)
