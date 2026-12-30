"""Sweeps (docs/sweeps.md): corpus manifests become problems and jobs that never meet
the core suites, a DIFF's attribution is combined strictly, and the sweep machinery's
pure parts (sampling, the sensitivity-set cap, SBML rate parameters) do what they say."""

from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import pytest

from bench import arbitration as attr
from bench import jobs as jobs_mod
from bench import sweeps

REPO = Path(__file__).resolve().parents[1]


def _corpus(tmp_path: Path, name: str, models: list[dict]) -> Path:
    root = tmp_path / "sweeps"
    (root / "corpora").mkdir(parents=True, exist_ok=True)
    (root / "corpora" / f"{name}.json").write_text(json.dumps(
        {"corpus": name, "schema": 1, "models": models, "excluded": []}), encoding="utf-8")
    return root


def _sbml_entry(i: int, species: int = 5) -> dict:
    return {"id": f"biomd{i:010d}", "model": f"BIOMD{i:010d}",
            "source": {"repo": "sys-bio/temp-biomodels", "commit": "a" * 40,
                       "path": f"final/BIOMD{i:010d}/m.xml", "sha256": f"{i:064x}",
                       "format": "sbml"},
            "class": "peer_reviewed", "protocol": {"t_start": 0.0, "t_end": 10.0, "n_steps": 100},
            "size": {"species": species, "reactions": 2 * species}}


def _ant_entry(path: str, species: int = 2) -> dict:
    return {"id": "ssys." + path[:-4].lower().replace("/", "."), "model": path,
            "source": {"repo": "lanl/ssys", "commit": "b" * 40, "path": path,
                       "sha256": "c" * 64, "format": "antimony"},
            "class": "test", "protocol": {"t_start": 0.0, "t_end": 20.0, "n_steps": 400},
            "size": {"species": species, "reactions": 0}}


def test_committed_corpora_load_and_every_sweep_names_one():
    for sw in sweeps.SWEEPS.values():
        doc = sweeps.load_corpus(REPO / "sweeps", sw.corpus)
        assert doc["models"], sw.corpus
        pin = doc["built_from"]
        if "corpus" in pin:  # a subset of another corpus, pinned by that one
            pin = sweeps.load_corpus(REPO / "sweeps", pin["corpus"])["built_from"]
        assert pin["repo"] in ("lanl/bngsim", "lanl/ssys") and len(pin["commit"]) == 40
        for m in doc["models"]:
            src = m["source"]
            assert len(src["commit"]) == 40 and len(src["sha256"]) == 64, m["id"]


def test_a_sweeps_row_records_why_the_other_simulator_gave_no_result():
    # The row carries it so a published page can say "too slow" where an engine only ran
    # out of the budget this harness gave it, instead of counting it as a failure (#280).
    from bench.sweep_report import reference_result

    budget = "TIMEOUT: no result within the 1200 s per-engine budget (stopped in: build)"
    nested = ("CodegenBuildError: Failed to build (CodegenBuildError: Codegen compilation "
              "timed out after 600 s (56.2 MB C source at -O0))")
    assert reference_result({"amici_error": budget}, "amici") == "too slow"
    assert reference_result({"amici_error": nested}, "amici") == "too slow"
    assert reference_result({"amici_error": "UNSUPPORTED: no faithful form"},
                            "amici") == "declined"
    assert reference_result({"amici_error": "RuntimeError: status -1"}, "amici") == "failed"
    # As a forked engine's error is recorded: the harness's refusal behind the
    # exception's type is a decline too (856, 1027 in amici-ode-sbml read "failed").
    harness = ("RuntimeError: UNSUPPORTED: the harness cannot read TM's concentration from "
               "AMICI's amount: its compartment tV changes size and is no AMICI state")
    assert reference_result({"amici_error": harness}, "amici") == "declined"
    for failed in ("SensitivityUnsupportedError: max()", "RuntimeError: unsupported x",
                   "RuntimeError: a message that says UNSUPPORTED: later"):
        assert reference_result({"amici_error": failed}, "amici") == "failed", failed
    assert reference_result({"amici_error": ""}, "amici") == ""
    assert reference_result(None, "amici") == ""
    # It is the other simulator's error, never BNGsim's.
    assert reference_result({"bngsim_error": budget}, "amici") == ""


def test_sweep_jobs_are_their_own_and_never_a_suites(tmp_path):
    root = _corpus(tmp_path, "biomodels", [_sbml_entry(1), _sbml_entry(2)])
    probs, js = sweeps.jobs(sweeps.SWEEPS["rr-sbml"], root)
    assert [p.layer for p in probs] == ["breadth", "breadth"]
    assert all(not p.suites for p in probs)
    ids = [j.id for j in js]
    assert ids == ["rr-sbml/biomd0000000001/bngsim-vs-roadrunner/auto/correctness",
                   "rr-sbml/biomd0000000002/bngsim-vs-roadrunner/auto/correctness",
                   "rr-sbml/biomd0000000001/bngsim-vs-roadrunner/auto/timing",
                   "rr-sbml/biomd0000000002/bngsim-vs-roadrunner/auto/timing"]
    c = js[0]
    # The sweep's own tolerances, and the arbitration in the correctness job only.
    assert c.definition["protocol"]["rtol"] == sweeps.ODE_TOLERANCES["rtol"]
    assert "arbitration" in c.definition and "arbitration" not in js[2].definition
    assert js[2].requires == c.id
    # No sweep is a capability a spec could list, and no suite is a sweep.
    from bench import specs
    from bench.capabilities import CAPABILITIES
    assert not set(sweeps.SWEEPS) & set(CAPABILITIES)
    assert not set(sweeps.SWEEPS) & set(specs.SUITES)


def test_the_copasi_sweep_is_a_release_sweep(capsys):
    # A one-off's section is hidden once a newer bngsim is shown, so the COPASI sweep
    # runs with every release; the SciPy sweeps stay one-off studies.
    from bench import cli

    assert "copasi-sbml" in sweeps.SWEEPS
    assert not sweeps.SWEEPS["copasi-sbml"].once
    assert {"copasi-sbml", "rr-sbml"} <= set(sweeps.release_names())
    assert "scipy-net" not in sweeps.release_names()
    assert cli.main(["sweep", "list", "--names", "--release"]) == 0
    names = capsys.readouterr().out.split()
    assert "copasi-sbml" in names and "rr-sbml" in names and "scipy-net" not in names


def test_the_copasi_sweep_is_the_one_copasi_pair(tmp_path):
    sw = sweeps.SWEEPS["copasi-sbml"]
    assert sw.pair == "copasi" and sw.arbiters == ("roadrunner", "amici")
    assert sw.timing_names == ("bngsim", "copasi")
    root = _corpus(tmp_path, "biomodels", [_sbml_entry(1)])
    _, (correctness, timing) = sweeps.jobs(sw, root)
    assert correctness.id == (
        "copasi-sbml/biomd0000000001/bngsim-vs-copasi/auto/correctness")
    assert correctness.definition["pair"] == "copasi"
    assert correctness.definition["arbitration"]["arbiters"] == ["roadrunner", "amici"]
    assert "copasi" in correctness.definition["reference_versions"]
    assert timing.id == "copasi-sbml/biomd0000000001/bngsim-vs-copasi/auto/timing"
    assert timing.requires == correctness.id and timing.requires_outcomes == ("PASS",)
    assert (timing.definition["timing"]["min_rounds"],
            timing.definition["timing"]["max_rounds"],
            timing.definition["timing"]["budget_seconds"]) == (5, 20, 120.0)


def test_amici_and_rr_sweeps_on_one_corpus_have_distinct_jobs(tmp_path):
    root = _corpus(tmp_path, "biomodels", [_sbml_entry(1)])
    _, rr = sweeps.jobs(sweeps.SWEEPS["rr-sbml"], root)
    _, am = sweeps.jobs(sweeps.SWEEPS["amici-sens-sbml"], root)
    assert not {j.id for j in rr} & {j.id for j in am}
    assert am[0].definition["protocol"]["parameters"]["max"] == sweeps.SENS_MAX_PARAMETERS


def test_amici_sweeps_key_the_patched_build_not_just_its_version(monkeypatch, tmp_path):
    from bench import env

    label = "1.2.0 + backported fixes (wshlavacek/AMICI v1.2.0-bench.2, abc123)"
    monkeypatch.setattr(env, "amici_identity", lambda: {"version": "1.2.0"})
    monkeypatch.setattr(env, "amici_version", lambda: label)
    root = _corpus(tmp_path, "biomodels", [_sbml_entry(1)])

    _, sens = sweeps.jobs(sweeps.SWEEPS["amici-sens-sbml"], root)
    assert sens[0].definition["reference_versions"]["amici"] == label

    _, ode = sweeps.jobs(sweeps.SWEEPS["rr-sbml"], root)
    assert ode[0].definition["arbitration"]["arbiter_versions"]["amici"] == label


def test_a_sens_sweeps_correctness_definition_names_copasi_and_its_version(monkeypatch,
                                                                           tmp_path):
    # COPASI arbitrates a trajectory disagreement (#308): a record without its check
    # is of another definition, and a new COPASI restales it.
    from bench import env

    monkeypatch.setattr(env, "copasi_identity", lambda: {"version": "4.49.313"})
    root = _corpus(tmp_path, "biomodels", [_sbml_entry(1)])
    _, sens = sweeps.jobs(sweeps.SWEEPS["amici-sens-sbml"], root)
    arb = sens[0].definition["arbitration"]
    assert arb["arbiters"] == ["roadrunner", "copasi", "fd_roadrunner"]
    assert arb["arbiter_versions"]["copasi"] == "4.49.313"
    monkeypatch.setattr(env, "copasi_identity", lambda: {"version": "4.50.0"})
    _, again = sweeps.jobs(sweeps.SWEEPS["amici-sens-sbml"], root)
    assert again[0].definition != sens[0].definition  # part of the freshness key


def test_problem_for_finds_a_sweep_jobs_problem(tmp_path):
    root = _corpus(tmp_path, "biomodels", [_sbml_entry(1)])
    probs, js = sweeps.load_all(root, ["rr-sbml", "amici-sens-sbml"])
    for j in js:
        assert sweeps.problem_for(j, probs).capabilities == (j.capability,)


def test_sample_spreads_over_sizes():
    sw = sweeps.SWEEPS["rr-sbml"]
    probs = [sweeps.problem(sw, _sbml_entry(i, species=i)) for i in range(1, 101)]
    picked = sweeps.sample(probs, 5)
    sizes = [p.size["species"] for p in picked]
    assert sizes[0] == 1 and sizes[-1] == 100 and len(sizes) == 5
    assert sweeps.sample(probs, 0) == probs


def test_select_exact_reads_a_sweep_task_file(tmp_path):
    root = _corpus(tmp_path, "biomodels", [_sbml_entry(1), _sbml_entry(2)])
    _, js = sweeps.jobs(sweeps.SWEEPS["rr-sbml"], root)
    t = "rr-sbml/biomd0000000002/bngsim-vs-roadrunner/auto/timing"
    got = [j.id for j in jobs_mod.select_exact(js, [t])]
    assert got == ["rr-sbml/biomd0000000002/bngsim-vs-roadrunner/auto/correctness", t]


# --------------------------------------------------------------------------- #
# Attribution
# --------------------------------------------------------------------------- #
def test_one_vote_attributes():
    a = attr.combine([attr.check("tight tolerance", []),
                      attr.check("capped step", ["roadrunner"], "stepped over")])
    assert a["status"] == attr.ATTRIBUTED and a["wrong"] == "roadrunner"
    assert a["basis"] == ["capped step"]
    assert attr.label(a) == "roadrunner wrong (capped step)"


def test_agreeing_votes_attribute_and_conflicting_ones_do_not():
    same = attr.combine([attr.check("a", ["bngsim"]), attr.check("b", ["bngsim"])])
    assert same["status"] == attr.ATTRIBUTED and same["wrong"] == "bngsim"
    split = attr.combine([attr.check("a", ["bngsim"]), attr.check("b", ["roadrunner"])])
    assert split["status"] == attr.UNATTRIBUTED and split["wrong"] is None
    assert "checks disagree" in split["reason"]


def test_no_vote_is_unattributed_never_silent():
    a = attr.combine([attr.check("third engine copasi", [], "agrees with neither")])
    assert a["status"] == attr.UNATTRIBUTED and a["reason"] == "no check decided"
    assert attr.label(a).startswith("unattributed")


def test_a_fresh_draw_that_passes_is_not_reproduced():
    a = attr.combine([attr.check("fresh draw", [attr.NEITHER])])
    assert a["status"] == attr.NOT_REPRODUCED and a["wrong"] is None


def test_third_engine_and_consensus_votes():
    assert attr.third_engine("amici", True, False, "roadrunner")["votes"] == ["roadrunner"]
    assert attr.third_engine("amici", False, True, "roadrunner")["votes"] == ["bngsim"]
    assert attr.third_engine("amici", True, True, "roadrunner")["votes"] == []
    assert attr.third_engine("x", None, True, "roadrunner")["votes"] == []
    assert attr.third_engine("nfsim", False, True, "nf_reject",
                             system="nf_exact")["votes"] == ["nf_exact"]
    assert attr.consensus("t", True, True, False, "rr", "at tight")["votes"] == ["rr"]
    assert attr.consensus("t", True, False, False, "rr", "at tight")["votes"] == [attr.BOTH]
    assert attr.consensus("t", False, None, None, "rr", "at tight")["votes"] == []
    assert attr.consensus("t", None, None, None, "rr", "at tight")["votes"] == []


# --------------------------------------------------------------------------- #
# The AMICI sweeps' sensitivity set
# --------------------------------------------------------------------------- #
def test_cap_keeps_everything_under_the_limits():
    from bench.capabilities.pair_sens import cap

    kept, left = cap(list("abcdef"), 10, {"max": 50, "cell_budget": 20000})
    assert kept == list("abcdef") and left == []


def test_cap_takes_an_evenly_spaced_subset():
    from bench.capabilities.pair_sens import cap

    params = [f"k{i}" for i in range(100)]
    kept, left = cap(params, 10, {"max": 5, "cell_budget": 20000})
    assert kept == ["k0", "k25", "k50", "k74", "k99"] or kept == ["k0", "k25", "k50", "k75",
                                                                  "k99"]
    assert len(left) == 95 and not set(kept) & set(left)
    # The cell budget binds before the count on a large network.
    kept, _ = cap(params, 5000, {"max": 50, "cell_budget": 20000})
    assert len(kept) == 4


SBML = """<?xml version="1.0" encoding="UTF-8"?>
<sbml xmlns="http://www.sbml.org/sbml/level3/version1/core" level="3" version="1">
 <model id="m">
  <listOfFunctionDefinitions>
   <functionDefinition id="f"><math xmlns="http://www.w3.org/1998/Math/MathML">
    <lambda><bvar><ci>x</ci></bvar><apply><times/><ci>x</ci><ci>kf</ci></apply></lambda>
   </math></functionDefinition>
  </listOfFunctionDefinitions>
  <listOfCompartments><compartment id="c" size="1" constant="true"/></listOfCompartments>
  <listOfSpecies>
   <species id="A" compartment="c" initialConcentration="1" hasOnlySubstanceUnits="false"
            boundaryCondition="false" constant="false"/>
  </listOfSpecies>
  <listOfParameters>
   <parameter id="k1" value="2" constant="true"/>
   <parameter id="kf" value="3" constant="true"/>
   <parameter id="kr" value="4" constant="true"/>
   <parameter id="kz" value="0" constant="true"/>
   <parameter id="unused" value="5" constant="true"/>
   <parameter id="v" value="1" constant="false"/>
   <parameter id="kia" value="6" constant="true"/>
   <parameter id="a0" value="9" constant="true"/>
  </listOfParameters>
  <listOfInitialAssignments>
   <initialAssignment symbol="kia"><math xmlns="http://www.w3.org/1998/Math/MathML">
    <cn>7</cn></math></initialAssignment>
   <initialAssignment symbol="A"><math xmlns="http://www.w3.org/1998/Math/MathML">
    <ci>a0</ci></math></initialAssignment>
  </listOfInitialAssignments>
  <listOfRules>
   <assignmentRule variable="v"><math xmlns="http://www.w3.org/1998/Math/MathML">
    <apply><times/><ci>kr</ci><ci>kz</ci><ci>kia</ci></apply></math></assignmentRule>
  </listOfRules>
  <listOfReactions>
   <reaction id="r" reversible="false" fast="false">
    <listOfReactants><speciesReference species="A" stoichiometry="1" constant="true"/>
    </listOfReactants>
    <kineticLaw><math xmlns="http://www.w3.org/1998/Math/MathML">
     <apply><plus/><apply><times/><ci>k1</ci><ci>A</ci></apply>
      <apply><ci>f</ci><ci>A</ci></apply><ci>v</ci><ci>kl</ci><ci>k0</ci></apply></math>
     <listOfLocalParameters><localParameter id="kl" value="8"/><localParameter id="k0" value="0"/>
     </listOfLocalParameters></kineticLaw>
   </reaction>
  </listOfReactions>
 </model>
</sbml>
"""


def test_sbml_rate_parameters(tmp_path):
    pytest.importorskip("libsbml")
    from bench.capabilities.pair_sens import sbml_rate_parameters

    path = tmp_path / "m.xml"
    path.write_text(SBML, encoding="utf-8")
    keep, left = sbml_rate_parameters(path)
    # k1 directly, kf through a function definition, kr through an assignment rule,
    # a0 through A's initial assignment, then the reaction-local kl as BNGsim names it.
    assert keep == ["k1", "kf", "kr", "a0", "_lp_r_kl"]
    assert left["_lp_r_k0"].startswith("zero")
    assert left["unused"].startswith("reaches no")
    assert left["kz"].startswith("zero")
    assert left["v"] == "not constant"
    assert left["kia"].startswith("set by")


# --------------------------------------------------------------------------- #
# The ODE arbiters' protocols
# --------------------------------------------------------------------------- #
def test_max_step_reaches_bngsim_and_is_refused_by_engines_that_cannot_cap(tmp_path):
    from bench.capabilities import ode

    assert ode._bngsim_steps({"t_end": 1}) == {}
    assert ode._bngsim_steps({"max_step": 0.5}) == {"max_step": 0.5}
    proto = {"t_start": 0, "t_end": 10, "n_steps": 10, "rtol": 1e-8, "atol": 1e-8,
             "max_step": 0.1}
    with pytest.raises(RuntimeError, match="run_network has no option"):
        ode.RunNetworkODE(tmp_path / "m.net", proto, tmp_path / "out", sparse=False, timeout=1)


def test_tight_and_capped_step_protocols():
    from bench.capabilities import pair_ode

    proto = {"t_start": 0.0, "output_start": 100.0, "t_end": 400.0, "n_steps": 1000,
             "rtol": 1e-9, "atol": 1e-12}
    t = pair_ode.tight_protocol(proto)
    assert t["rtol"] == pytest.approx(1e-12) and t["atol"] == pytest.approx(1e-15)
    assert pair_ode.tight_protocol({**proto, "rtol": 1e-6})["rtol"] == pytest.approx(1e-9)
    m = pair_ode.max_step_protocol(proto)
    # A tenth of the output interval (300 / 1000), the tolerances unchanged.
    assert m["max_step"] == pytest.approx(0.03) and m["rtol"] == proto["rtol"]


def test_local_parameters_get_engine_ids_and_a_promoted_copy(tmp_path):
    libsbml = pytest.importorskip("libsbml")
    from bench.capabilities.pair_sens import (engine_id, promote_local_parameters,
                                              sbml_local_values)

    path = tmp_path / "m.xml"
    path.write_text(SBML, encoding="utf-8")
    assert sbml_local_values(path)["_lp_r_kl"] == 8.0
    assert engine_id("_lp_r_kl") == "r_kl" and engine_id("k1") == "k1"
    out = promote_local_parameters(path, tmp_path / "p" / "m.xml")
    m = libsbml.readSBMLFromFile(str(out)).getModel()
    assert m.getParameter("r_kl") is not None and m.getParameter("r_kl").getValue() == 8.0


# --------------------------------------------------------------------------- #
# Reports and cost
# --------------------------------------------------------------------------- #
def test_rank_sum_counts_each_rank_once():
    from bench.sweep_report import _rank_sum

    # Cost measured at ranks 0, 50 and 99 of a 100-model corpus: linear in between.
    assert _rank_sum([0, 50, 99], [1.0, 1.0, 1.0], 100) == pytest.approx(100.0)
    total = _rank_sum([99, 0], [100.0, 0.0], 100)
    assert total == pytest.approx(sum(100.0 * i / 99 for i in range(100)))


def test_sweep_cli_parses_every_subcommand(tmp_path):
    import argparse

    from bench import sweep_cli

    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd")
    sweep_cli.add_parser(sub, tmp_path)
    for cmd in ("list", "fetch", "plan", "run", "submit", "gather", "publish", "cost"):
        args = ap.parse_args(["sweep", cmd, "rr-sbml", "--sample", "3"])
        assert args.names == ["rr-sbml"] and args.sample == 3
    assert ap.parse_args(["sweep", "plan", "--slurm-config", "x.yaml"]).slurm_config.name == "x.yaml"
    # The batch script passes --problems (bench submit's spelling) for the sweeps root.
    assert ap.parse_args(["sweep", "run", "--problems", "/r"]).root == Path("/r")


def test_a_sweep_job_cut_at_the_deadline_is_not_a_clean_exit(monkeypatch, tmp_path):
    from bench import cli, runner, sweep_cli

    monkeypatch.setattr(sweep_cli, "load", lambda args: ([], []))
    monkeypatch.setattr(runner, "run", lambda jobs, cfg: runner.RunSummary(cut=["job"]))
    assert cli.main(["sweep", "run", "--root", str(tmp_path),
                     "--results", str(tmp_path / "results"),
                     "--cache", str(tmp_path / "cache")]) == cli.EXIT_CUT


# --------------------------------------------------------------------------- #
# The AMICI sweeps' arbitration, on synthetic results
# --------------------------------------------------------------------------- #
def _sens_prep(n_t=11, n_x=2, n_p=2):
    import numpy as np

    grid = np.linspace(0.0, 10.0, n_t)
    return {"format": "sbml", "params": [f"k{i}" for i in range(n_p)],
            "scales": np.ones(n_p), "species": [f"S{i}" for i in range(n_x)], "grid": grid,
            "output_names": [f"S{i}" for i in range(n_x)],
            "proto": {"rtol": 1e-9, "atol": 1e-12}}


def _packed(prep, x_scale=1.0, s_scale=1.0):
    import numpy as np

    from bench.capabilities import sens

    t = prep["grid"]
    X = np.stack([np.exp(-t / (i + 1)) * x_scale for i in range(len(prep["species"]))], axis=1)
    S = np.stack([X * (k + 1) * s_scale for k in range(len(prep["params"]))], axis=2)
    return sens.pack(S, X)


def test_sens_arbitration_names_amici_when_finite_differences_and_tight_runs_side_with_bngsim(
        monkeypatch, tmp_path):
    from types import SimpleNamespace

    from bench.capabilities import pair_sens

    prep = _sens_prep()
    good, bad = _packed(prep), _packed(prep, s_scale=1.5)  # AMICI's sensitivities off by half

    def fake(packed, config=None):
        return lambda *a, **k: (lambda stage: (packed, config or {}))
    monkeypatch.setattr(pair_sens, "cold_fd", lambda prep, w, t: fake(good)())
    monkeypatch.setattr(pair_sens, "cold_bngsim", lambda prep: fake(good)())
    monkeypatch.setattr(pair_sens, "cold_amici", lambda prep, w: fake(good)())

    def isolated(name, fn):
        traj, config = fn(lambda s: None)
        return {"trajectory": traj, "config": config, "seconds": 0.0}

    j = pair_sens._Judge(prep)
    bn = pair_sens._run(prep, good, {})
    am = pair_sens._run(prep, bad, {})
    xv = j.trajectory(bn.x, am.x)
    sv_json, c = j.sensitivity(bn, am)
    assert xv["passed"] and not c.passed
    verdict = {"trajectory": {"passed": True}, "sensitivity": sv_json}
    a, arrays = pair_sens.arbitrate(prep, bn, am, verdict,
                                    SimpleNamespace(name="amici-sens-sbml", pair="amici"),
                                    isolated, tmp_path, 1.0, j)
    assert a["status"] == "attributed" and a["wrong"] == "amici", a
    assert set(a["basis"]) == {"third engine fd_roadrunner (sensitivities)",
                               "tight tolerance (sensitivities)"}
    assert "arbiter_fd_roadrunner" in arrays and "tight_bngsim" in arrays


def test_sens_arbitration_leaves_a_split_between_the_trajectory_engines_unattributed(
        monkeypatch, tmp_path):
    # libRoadRunner shares AMICI's convention and COPASI BNGsim's (an event triggered by
    # equality with a scheduled time, #308): one third engine votes each way, and the
    # DIFF is "checks disagree", not BNGsim's.
    from types import SimpleNamespace

    from bench.capabilities import pair_sens

    prep = _sens_prep()
    good, bad = _packed(prep), _packed(prep, x_scale=2.0)  # AMICI's trajectories off

    def fake(packed):
        return lambda stage: (packed, {})
    bn = pair_sens._run(prep, good, {})
    am = pair_sens._run(prep, bad, {})
    monkeypatch.setattr(pair_sens, "cold_third_ode",
                        lambda prep, w, t: lambda stage: (am.x, {"engine": "roadrunner"}))
    monkeypatch.setattr(pair_sens, "cold_copasi",
                        lambda prep, w, t: lambda stage: (bn.x, {"engine": "copasi"}))
    # The tight re-runs disagree as the protocol runs did: they decide nothing.
    monkeypatch.setattr(pair_sens, "cold_bngsim", lambda prep: fake(good))
    monkeypatch.setattr(pair_sens, "cold_amici", lambda prep, w: fake(bad))
    ran = []

    def isolated(name, fn):
        ran.append(name)
        traj, config = fn(lambda s: None)
        return {"trajectory": traj, "config": config, "seconds": 0.0}

    j = pair_sens._Judge(prep)
    assert not j.agree_x(bn.x, am.x)
    verdict = {"trajectory": {"passed": False}, "sensitivity": {"passed": True}}
    a, arrays = pair_sens.arbitrate(prep, bn, am, verdict,
                                    SimpleNamespace(name="amici-sens-sbml", pair="amici"),
                                    isolated, tmp_path, 1.0, j)
    assert a["status"] == "unattributed" and a["wrong"] is None, a
    votes = {c["check"]: c["votes"] for c in a["checks"]}
    assert votes["third engine roadrunner (trajectories)"] == ["bngsim"]
    assert votes["third engine copasi (trajectories)"] == ["amici"]
    assert votes["tight tolerance (trajectories)"] == []
    assert a["reason"].startswith("checks disagree: ")
    assert "refuted_by" not in verdict["trajectory"]  # one third engine each way
    assert ran[:2] == ["arbiter roadrunner", "arbiter copasi"]
    assert "arbiter_roadrunner" in arrays and "arbiter_copasi" in arrays
    copasi = next(c for c in a["checks"] if c["check"].startswith("third engine copasi"))
    assert copasi["vs_bngsim"]["passed"] and not copasi["vs_amici"]["passed"]


def test_a_failed_copasi_casts_no_vote(monkeypatch, tmp_path):
    from types import SimpleNamespace

    from bench.capabilities import pair_sens

    prep = _sens_prep()
    good, bad = _packed(prep), _packed(prep, x_scale=2.0)
    bn = pair_sens._run(prep, good, {})
    am = pair_sens._run(prep, bad, {})
    monkeypatch.setattr(pair_sens, "cold_third_ode",
                        lambda prep, w, t: lambda stage: (am.x, {}))
    monkeypatch.setattr(pair_sens, "cold_bngsim", lambda prep: lambda stage: (good, {}))
    monkeypatch.setattr(pair_sens, "cold_amici", lambda prep, w: lambda stage: (bad, {}))

    def isolated(name, fn):
        if name == "arbiter copasi":
            return {"error": "RuntimeError: COPASI's time series lacks S1", "seconds": 0.0}
        traj, config = fn(lambda s: None)
        return {"trajectory": traj, "config": config, "seconds": 0.0}

    verdict = {"trajectory": {"passed": False}, "sensitivity": {"passed": True}}
    sweep = SimpleNamespace(name="amici-sens-sbml", pair="amici")
    j = pair_sens._Judge(prep)
    a, _ = pair_sens.arbitrate(prep, bn, am, verdict, sweep, isolated, tmp_path, 1.0, j)
    copasi = next(c for c in a["checks"] if c["check"] == "third engine copasi (trajectories)")
    assert copasi["votes"] == [] and copasi["evidence"].startswith("copasi failed: Runtime")
    # libRoadRunner's vote alone stands, as before.
    assert a["status"] == "attributed" and a["wrong"] == "bngsim"


def test_cold_copasi_runs_the_ode_adapter_on_the_sens_grid_in_sbml_units(monkeypatch,
                                                                       tmp_path):
    import numpy as np

    from bench.capabilities import pair_sens

    seen = {}

    def cold_reference(name, oprep, out_prefix, timeout):
        seen.update(name=name, prep=oprep)
        n_t = int(oprep["proto"]["n_steps"]) + 1
        return lambda stage: (np.ones((n_t, len(oprep["species_ids"]))), {"output": "amount"})

    monkeypatch.setattr(pair_sens.ode, "_cold_reference", cold_reference)
    prep = _sens_prep()
    prep.update(sbml="m.xml", amount_factor=np.array([1.0, 2.5]),
                proto={"rtol": 1e-9, "atol": 1e-12, "t_end": 10.0, "n_steps": 10,
                       "max_steps": 10000})
    x, config = pair_sens.cold_copasi(prep, tmp_path, 1.0)(lambda s: None)
    assert seen["name"] == "copasi" and seen["prep"]["format"] == "sbml"
    # By id, in the compared order; the shifted grid from 0; no SED-ML setting, as
    # libRoadRunner's third-engine run takes none.
    assert seen["prep"]["species_ids"] == prep["species"]
    assert seen["prep"]["proto"] == {"t_start": 0.0, "t_end": 10.0, "n_steps": 10,
                                     "rtol": 1e-9, "atol": 1e-12}
    # A concentration, times the compartment's size where the SBML means an amount.
    assert np.array_equal(x, np.tile([1.0, 2.5], (11, 1)))
    assert config["engine"] == "copasi" and "SBML semantics" in config["output"]


@pytest.mark.parametrize("case", ["x refuted, s passed", "x refuted, s refuted",
                                  "x refuted, s unrefuted", "x not refuted",
                                  "x passed, s refuted"])
def test_amicis_diff_is_its_own_failure_only_where_each_part_passed_or_was_refuted(
        case, monkeypatch, tmp_path):
    # Trajectories: refuted by the ODE sweeps' rule, both third engines agreeing with
    # BNGsim and not with AMICI. Sensitivities: by the finite differences. A part that
    # fails unrefuted keeps the DIFF.
    from types import SimpleNamespace

    from bench.capabilities import pair_sens, sens

    prep = _sens_prep()
    prep.update(info={}, proto={**prep["proto"], "t_end": 10.0, "n_steps": 10})
    good = _packed(prep)
    S, X = sens.unpack(good, len(prep["params"]))
    x_bad, s_bad = case != "x passed, s refuted", case != "x refuted, s passed"
    amici = sens.pack(S[0] * (1.5 if s_bad else 1.0), X * (2.0 if x_bad else 1.0))
    copasi_fails = case == "x not refuted"
    fd_fails = case == "x refuted, s unrefuted"

    def fn(out):
        def run(stage):
            if isinstance(out, Exception):
                raise out
            return out, {}
        return lambda *a, **k: run
    monkeypatch.setattr(pair_sens, "prepare", lambda p, ctx: prep)
    monkeypatch.setattr(pair_sens, "cold_bngsim", fn(good))
    monkeypatch.setattr(pair_sens, "cold_amici", fn(amici))
    monkeypatch.setattr(pair_sens, "cold_third_ode", fn(X))
    monkeypatch.setattr(pair_sens, "cold_copasi",
                        fn(RuntimeError("COPASI failed") if copasi_fails else X))
    monkeypatch.setattr(pair_sens, "cold_fd", fn(RuntimeError("FD failed") if fd_fails
                                                 else sens.pack(S[0], X, S[0])))

    def run_isolated(f, budget, workdir):
        try:
            traj, config = f(lambda s: None)
        except Exception as exc:  # noqa: BLE001 - as the fork reports it
            return {"error": f"{type(exc).__name__}: {exc}", "seconds": 0.0}
        return {"trajectory": traj, "config": config, "seconds": 0.0}
    monkeypatch.setattr(pair_sens, "run_isolated", run_isolated)
    rec = pair_sens.run_correctness(SimpleNamespace(kind="correctness"), None,
                                    {"workdir": str(tmp_path), "subprocess_timeout": 10.0},
                                    sweeps.SWEEPS["amici-sens-sbml"])
    v = rec["verdicts"]["amici"]
    x_by = v["trajectory"].get("refuted_by")
    s_by = v["sensitivity"].get("refuted_by")
    assert x_by == (None if case in ("x not refuted", "x passed, s refuted")
                    else ["copasi", "roadrunner"])
    assert s_by == (None if case in ("x refuted, s passed", "x refuted, s unrefuted")
                    else ["fd_roadrunner"])
    if case in ("x refuted, s unrefuted", "x not refuted"):
        assert rec["outcome"] == "DIFF" and "refuted_by" not in v
        assert rec["attribution"]["wrong"] == "amici"  # the votes still name it
    else:
        assert rec["outcome"] == "REFERENCE_FAILED"
        assert v["refuted_by"] == rec["attribution"]["refuted_by"] == (x_by or []) + (s_by or [])


def test_refuted_outcome_needs_every_part_passed_or_refuted():
    from bench.capabilities.pair_sens import refuted_outcome

    def v(x, s):
        return {"trajectory": x, "sensitivity": s}
    ok, bad = {"passed": True}, {"passed": False}
    x_ref = {"passed": False, "refuted_by": ["copasi", "roadrunner"]}
    s_ref = {"passed": False, "refuted_by": ["fd_roadrunner"]}
    assert refuted_outcome(v(ok, ok)) is None  # nothing refuted: not AMICI's failure
    assert refuted_outcome(v(x_ref, ok)) == ["copasi", "roadrunner"]
    assert refuted_outcome(v(ok, s_ref)) == ["fd_roadrunner"]
    assert refuted_outcome(v(x_ref, s_ref)) == ["copasi", "roadrunner", "fd_roadrunner"]
    assert refuted_outcome(v(x_ref, bad)) is None
    assert refuted_outcome(v(bad, s_ref)) is None


_GROWING_CELL = """<?xml version="1.0" encoding="UTF-8"?>
<sbml xmlns="http://www.sbml.org/sbml/level3/version1/core" level="3" version="1">
  <model id="m">
    <listOfCompartments>
      <compartment id="V" size="1.2" spatialDimensions="3" constant="{constant}"/>
      <compartment id="W" size="2" spatialDimensions="3" constant="true"/>
    </listOfCompartments>
    <listOfSpecies>
      <species id="A" compartment="V" initialAmount="1" hasOnlySubstanceUnits="true"
               boundaryCondition="false" constant="false"/>
      <species id="B" compartment="W" initialAmount="1" hasOnlySubstanceUnits="true"
               boundaryCondition="false" constant="false"/>
    </listOfSpecies>
    <listOfParameters>
      <parameter id="k" value="0.5" constant="true"/>
      <parameter id="g" value="0.1" constant="true"/>
    </listOfParameters>
    {rules}
    <listOfReactions>
      <reaction id="r" reversible="false" fast="false">
        <listOfReactants><speciesReference species="A" stoichiometry="1" constant="true"/>
        </listOfReactants>
        <listOfProducts><speciesReference species="B" stoichiometry="1" constant="true"/>
        </listOfProducts>
        <kineticLaw><math xmlns="http://www.w3.org/1998/Math/MathML">
          <apply><times/><ci>k</ci><ci>A</ci></apply></math></kineticLaw>
      </reaction>
    </listOfReactions>
    {events}
  </model>
</sbml>
"""
_MATHML = '<math xmlns="http://www.w3.org/1998/Math/MathML">{}</math>'
_GROWTH = ('<listOfRules><rateRule variable="V">'
           + _MATHML.format("<apply><times/><ci>g</ci><ci>V</ci></apply>")
           + "</rateRule></listOfRules>")


def _cell(constant="true", rules="", events=""):
    return _GROWING_CELL.format(constant=constant, rules=rules, events=events)


def _rule(math):
    return ('<listOfRules><assignmentRule variable="V">' + _MATHML.format(math)
            + "</assignmentRule></listOfRules>")


def _sens_sbml_prep(tmp_path, text):
    import hashlib

    from bench import fetch
    from bench.capabilities import pair_sens

    entry = _sbml_entry(856)
    entry["source"]["sha256"] = hashlib.sha256(text.encode()).hexdigest()
    cache = tmp_path / "cache"
    dest = fetch.model_cache_path(entry["source"], cache)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text, encoding="utf-8")
    problem = sweeps.problem(sweeps.SWEEPS["amici-sens-sbml"], entry)
    return problem, pair_sens.prepare(problem, {"cache_dir": cache, "workdir": tmp_path / "w"})


def test_an_amount_in_a_compartment_that_changes_size_is_amicis_unsupported_not_a_diff(
        monkeypatch, tmp_path):
    # biomd0000000856 (#312): the harness put BNGsim's concentration in amounts by the
    # cell's SBML volume, a constant, while the volume grew, and blamed BNGsim. As in
    # amici-ode-sbml, AMICI's side is refused (UNSUPPORTED): REFERENCE_FAILED.
    import numpy as np

    from bench.capabilities import pair_sens, sens

    problem, prep = _sens_sbml_prep(
        tmp_path, _cell("false", _GROWTH))
    assert prep["info"]["amount_in_changing_compartment"] == {"A": "V"}
    assert prep["amici_refusal"].startswith("UNSUPPORTED: the harness cannot compare A's")
    with pytest.raises(RuntimeError, match="UNSUPPORTED"):
        pair_sens._amici(prep, tmp_path / "amici")  # refused before any compile

    n_t, n_x, n_p = len(prep["grid"]), len(prep["species"]), len(prep["params"])
    packed = sens.pack(np.ones((n_t, n_x, n_p)), np.ones((n_t, n_x)))
    monkeypatch.setattr(pair_sens, "cold_bngsim", lambda prep: lambda stage: (packed, {}))

    def run_isolated(fn, budget, workdir):
        try:
            traj, config = fn(lambda s: None)
        except Exception as exc:  # noqa: BLE001 - as the fork reports it
            return {"error": f"{type(exc).__name__}: {exc}", "seconds": 0.0}
        return {"trajectory": traj, "config": config, "seconds": 0.0}
    monkeypatch.setattr(pair_sens, "run_isolated", run_isolated)
    job = sweeps.jobs(sweeps.SWEEPS["amici-sens-sbml"], _corpus(tmp_path, "biomodels", [
        _sbml_entry(856)]))[1][0]
    rec = pair_sens.run_correctness(job, problem, {
        "cache_dir": tmp_path / "cache", "workdir": tmp_path / "w2", "subprocess_timeout": 60},
        sweeps.SWEEPS["amici-sens-sbml"])
    assert rec["outcome"] == "REFERENCE_FAILED" and "attribution" not in rec
    assert rec["amici_error"].startswith("RuntimeError: UNSUPPORTED: the harness cannot")


def test_an_amount_in_a_compartment_of_fixed_size_is_compared_by_that_size(tmp_path):
    _, prep = _sens_sbml_prep(tmp_path, _cell())
    assert prep["amici_refusal"] is None
    assert "amount_in_changing_compartment" not in prep["info"]
    assert list(prep["amount_factor"]) == [1.2, 2.0]


_TIMES_30 = "<apply><times/><ci>g</ci><cn>30</cn></apply>"
_EVENT = ('<listOfEvents><event id="e" useValuesFromTriggerTime="true"><trigger '
          'initialValue="true" persistent="true">'
          + _MATHML.format("<apply><gt/><csymbol encoding='text' definitionURL="
                           "'http://www.sbml.org/sbml/symbols/time'>t</csymbol><cn>5</cn></apply>")
          + '</trigger><listOfEventAssignments><eventAssignment variable="V">'
          + _MATHML.format("<cn>2</cn>") + "</eventAssignment></listOfEventAssignments>"
          "</event></listOfEvents>")


@pytest.mark.parametrize("constant, rules, events, want", [
    # A size constant in time is read at t0, whatever sets it (#311 review: Liver in
    # biomd0000001027 is ModelValue_57 * 0.0549, and AMICI was refused on it).
    ("true", "", "", 1.2),
    ("false", "", "", 1.2),  # declared non-constant, but nothing changes it
    ("false", _rule(_TIMES_30), "", 3.0),  # an assignment rule of constants
    ("true", '<listOfInitialAssignments><initialAssignment symbol="V">'
     + _MATHML.format(_TIMES_30) + "</initialAssignment></listOfInitialAssignments>", "", 3.0),
    # A size that varies in time is the compartment's id: refused.
    ("false", _GROWTH, "", "V"),  # a rate rule
    ("false", _rule("<apply><plus/><cn>1</cn><ci>A</ci></apply>"), "", "V"),  # a state
    ("false", _rule("<apply><plus/><cn>1</cn><csymbol encoding='text' definitionURL="
                    "'http://www.sbml.org/sbml/symbols/time'>t</csymbol></apply>"), "", "V"),
    ("false", "", _EVENT, "V"),  # an event
    # A reaction's id in math is its flux, which varies with the state.
    ("false", _rule("<apply><plus/><cn>1</cn><ci>r</ci></apply>"), "", "V"),
])
def test_a_compartment_size_is_refused_only_where_it_varies_in_time(
        constant, rules, events, want, tmp_path):
    from bench.capabilities import ode

    sbml = tmp_path / "m.xml"
    sbml.write_text(_cell(constant, rules, events), encoding="utf-8")
    sizes = ode.amount_sizes(sbml, ["A", "B"])
    assert sizes == {"A": pytest.approx(want) if isinstance(want, float) else want, "B": 2.0}


def test_a_size_that_reads_a_reaction_flux_varies_in_time():
    # C = 1 + J with J a reaction's id: its flux, so C is not held at its t0 value.
    import libsbml

    from bench.capabilities import ode

    via = ('<listOfFunctionDefinitions><functionDefinition id="f">'
           + _MATHML.format("<lambda><bvar><ci>x</ci></bvar><ci>x</ci></lambda>")
           + "</functionDefinition></listOfFunctionDefinitions>")
    for rule in ("<apply><plus/><cn>1</cn><ci>r</ci></apply>",
                 "<apply><ci>f</ci><ci>r</ci></apply>"):  # through a function too
        text = _cell("false", _rule(rule)).replace("<listOfCompartments>",
                                                   via + "<listOfCompartments>")
        model = libsbml.readSBMLFromString(text).getModel()
        assert {"r", "V"} <= ode.varying_in_time(model), rule
    model = libsbml.readSBMLFromString(_cell("false", _rule(_TIMES_30))).getModel()
    assert "V" not in ode.varying_in_time(model)


def test_the_sens_path_converts_an_amount_by_the_size_a_constant_rule_gives(tmp_path):
    _, prep = _sens_sbml_prep(tmp_path, _cell("false", _rule(_TIMES_30)))
    assert prep["amici_refusal"] is None
    assert list(prep["amount_factor"]) == pytest.approx([3.0, 2.0])  # not the size, 1.2


def test_a_parameter_a_compared_amounts_size_reads_is_left_out_of_the_set(tmp_path):
    # A's amount is BNGsim's concentration times V, and V = 30 g: AMICI and the finite
    # differences would differentiate V dc/dg + c dV/dg, the harness gives BNGsim's
    # V dc/dg alone. The kinetic law reads V, so g reaches it and would be kept.
    from bench.capabilities import pair_sens

    text = _cell("false", _rule(_TIMES_30)).replace(
        "<apply><times/><ci>k</ci><ci>A</ci></apply>",
        "<apply><times/><ci>k</ci><ci>A</ci><ci>V</ci></apply>")
    sbml = tmp_path / "m.xml"
    sbml.write_text(text, encoding="utf-8")
    assert "g" in pair_sens.sbml_rate_parameters(sbml)[0]
    assert pair_sens.size_parameters(sbml, ["A"]) == {"g": "V"}
    assert pair_sens.size_parameters(sbml, ["B"]) == {}  # W's size is its own
    _, prep = _sens_sbml_prep(tmp_path, text)
    assert prep["params"] == ["k"]
    why = prep["info"]["parameters"]["excluded"]["g"]
    assert why.startswith("sets the size of V, which holds a compared amount")
    assert prep["amici_refusal"] is None  # the rest is still compared
    job = sweeps.jobs(sweeps.SWEEPS["amici-sens-sbml"],
                      _corpus(tmp_path, "biomodels", [_sbml_entry(1)]))[1][0]
    assert job.definition["size_parameters"] == pair_sens.SIZE_PARAMETERS


def test_cold_fd_moves_the_promoted_parameter_ids_it_compares(monkeypatch, tmp_path):
    from bench.capabilities import pair_sens

    seen = {}

    class FakeFd:
        def __init__(self, prep):
            seen.update(prep)

        def run(self, conditions=None):  # sens_sbml.FdRoadRunner.run's signature
            seen["conditions"] = conditions
            return ([0.0],), ([0.0],), ([0.0],)

        def config(self):
            return {}

    monkeypatch.setattr(pair_sens.sens_sbml, "FdRoadRunner", FakeFd)
    monkeypatch.setattr(pair_sens.sens, "pack", lambda *args: None)
    prep = {"format": "sbml", "params": ["k1", "_lp_r_k2"],
            "engine_params": ["k1", "r_k2"], "sbml": "original.xml",
            "sbml_promoted": "promoted.xml"}
    pair_sens.cold_fd(prep, tmp_path, 1.0)(lambda stage: None)
    assert seen["params"] == ["k1", "r_k2"]
    assert seen["fd_params"] == ["k1", "r_k2"]
    assert seen["files"] == {"sbml": "promoted.xml"}
    assert seen["conditions"] == [0]


def test_the_fd_arbiter_solves_the_sweeps_one_condition(monkeypatch, tmp_path):
    # A sweep's prep has one condition and no PEtab verdict, so the arbiter has to be
    # told which condition to solve: `run()`'s default iterates `prep["verdict"]`, and
    # every ODE sweep that called the arbiter got KeyError: 'verdict' instead of a
    # vote (#268). Runs the real FdRoadRunner over a faked libRoadRunner.
    from types import SimpleNamespace

    import numpy as np

    from bench.capabilities import pair_sens, sens_sbml

    solved = []

    class FakeRoadRunner:
        def __init__(self, prep, rtol, atol):
            self.prep = prep

        def solve(self, cond, over=None):
            solved.append(over)
            return np.ones((3, 2))

        def config(self):
            return {"engine": "libRoadRunner (fake)"}

    monkeypatch.setattr(sens_sbml, "RoadRunnerPetab", FakeRoadRunner)
    monkeypatch.setattr(pair_sens.sens, "pack",
                        lambda fine, x, coarse: {"fine": fine, "x": x, "coarse": coarse})
    prep = {"format": "sbml", "params": ["k1"], "engine_params": ["k1"],
            "values": np.array([2.0]), "sbml": "m.xml",
            "proto": {"fd_rtol": 1e-8, "fd_atol": 1e-10, "fd_step": 1e-3},
            "petab": SimpleNamespace(model={}, conditions=[SimpleNamespace(id="c0")])}
    out, config = pair_sens.cold_fd(prep, tmp_path, 1.0)(lambda stage: None)
    # The nominal solve and the four perturbed ones (h and h/2, up and down).
    assert len(solved) == 5 and out["x"].shape == (3, 2)
    assert config["covered"] == [True] and config["fd_step"] == 1e-3


def test_nf_arbitration_names_the_side_an_arbiter_disagrees_with(monkeypatch, tmp_path):
    from types import SimpleNamespace

    import numpy as np

    from bench.capabilities import nf, pair_nf
    from bench.specs import Problem

    rng = np.random.default_rng(3)
    n = 200

    def ens(lam):
        return rng.poisson(lam, size=(n, 3, 1)).astype(float)
    stacks = {"nf_exact": ens(10.0), "nf_reject": ens(20.0)}
    monkeypatch.setattr(nf, "_cold_bngsim", lambda name, prep, k, seed:
                        (lambda stage: (ens(10.0 if name == "nf_exact" else 20.0), {})))
    monkeypatch.setattr(nf, "_cold_reference", lambda name, prep, k, seed, w, t:
                        (lambda stage: (ens(10.0), {})))
    monkeypatch.setattr(nf, "_unsupported", lambda name, prep: None)

    def isolated(name, fn):
        traj, config = fn(lambda s: None)
        return {"trajectory": traj, "config": config, "seconds": 0.0}

    prep = {"nf": SimpleNamespace(phases=[SimpleNamespace(duration=1.0, n_points=3, sets=[])]),
            "names": ["A"], "text": "", "info": {}}
    problem = Problem(id="m", layer="breadth", title="m", source={}, publications=(),
                      verification={}, capabilities=("rm-nfsim",),
                      protocol={"rm-nfsim": {"replicates": n}})
    sweep = sweeps.SWEEPS["rm-nfsim"]
    # No standalone RuleMonkey runs beside them: nf_exact is the one RuleMonkey.
    assert sweep.arbiters == ("nfsim", "run_network") and sweep.cross_checks == ()
    a, arrays = pair_nf.arbitrate(problem, prep, stacks, sweep, isolated, tmp_path, 1.0, n, 1)
    checks = {c["check"]: c for c in a["checks"]}
    assert checks["fresh draw"]["votes"] == []  # the difference recurs
    assert checks["third engine nfsim"]["votes"] == ["nf_reject"]
    assert checks["third engine run_network"]["votes"] == []  # no finite network
    assert not any("rulemonkey" in c for c in checks)
    assert a["status"] == "attributed" and a["wrong"] == "nf_reject"
    assert "lineage" in checks["third engine nfsim"]


# --------------------------------------------------------------------------- #
# Timing only where the two engines agreed; refutation
# --------------------------------------------------------------------------- #
def _write(results, job, outcome, fps, **extra):
    from bench.results import freshness_key, key_parts, result_path

    path = result_path(results, job)
    path.parent.mkdir(parents=True, exist_ok=True)
    rec = {"job": job.id, "kind": job.kind, "outcome": outcome,
           "key": freshness_key(job, fps[job.kind]), "key_parts": key_parts(job, fps[job.kind]),
           **extra}
    path.write_text(json.dumps(rec), encoding="utf-8")
    return rec


def _fps():
    return {"correctness": {"bngsim": "x"}, "timing": {"bngsim": "x", "node_type": "n"}}


@pytest.mark.parametrize("name", list(sweeps.PAIRWISE))
def test_a_sweep_times_a_model_only_after_its_two_engines_agreed(tmp_path, name):
    from bench.results import unmet_requirement

    sw = sweeps.SWEEPS[name]
    entry = _sbml_entry(1)
    if sw.corpus == "ssys":
        entry = _ant_entry("test_models1/m01_exp_decay.ant")
    elif sw.corpus != "biomodels":
        entry = {**entry, "source": {**entry["source"], "format": "bngl"},
                 "protocol": {"netgen": "generate_network()", "t_start": 0.0, "t_end": 1.0,
                              "n_steps": 10, "actions": []}}
    root = _corpus(tmp_path, sw.corpus, [entry])
    _, js = sweeps.jobs(sw, root)
    c, t = js
    assert t.requires == c.id and t.requires_outcomes == ("PASS",)
    by_id = {j.id: j for j in js}
    results, fps = tmp_path / "r", _fps()
    _write(results, c, "PASS", fps)
    assert unmet_requirement(t, results, fps, by_id) is None
    for blocked in ("REFERENCE_FAILED", "DIFF"):
        _write(results, c, blocked, fps)
        assert unmet_requirement(t, results, fps, by_id) == ("blocked", f"correctness {blocked}")


def test_a_suite_timing_still_runs_after_a_reference_failure(tmp_path):
    from bench.jobs import Job
    from bench.results import unmet_requirement

    c = Job("ode", "m", "bngsim-vs-x", "auto", "correctness")
    t = Job("ode", "m", "bngsim-vs-x", "auto", "timing", requires=c.id)
    results, fps = tmp_path / "r", _fps()
    _write(results, c, "REFERENCE_FAILED", fps)
    assert unmet_requirement(t, results, fps, {c.id: c, t.id: t}) is None


def test_two_arbiters_refute_the_other_engine_and_one_does_not():
    import numpy as np

    from bench.capabilities import pair_ode

    t = np.linspace(0.0, 10.0, 11)
    good = np.stack([np.exp(-t), 1 - np.exp(-t)], axis=1)
    bad = good * np.array([1.0, 1.3])
    prep = {"format": "sbml", "species_ids": ["A", "B"],
            "proto": {"t_start": 0.0, "output_start": 0.0, "t_end": 10.0, "n_steps": 10,
                      "rtol": 1e-9, "atol": 1e-12}}
    judge = pair_ode._Judge(prep)
    for arbiters, refuted in ((("amici", "copasi"), True), (("amici",), False)):
        verdicts = {"roadrunner": judge.verdict(good, bad)}
        assert not verdicts["roadrunner"]["passed"]
        arrays = {f"arbiter_{a}": good.copy() for a in arbiters}
        attribution = {}
        got = pair_ode.refute_pair(verdicts, "roadrunner", good, bad, arrays,
                                   {"references": {}}, attribution, prep)
        assert got is refuted
        assert (verdicts["roadrunner"].get("refuted_by") == ["amici", "copasi"]) is refuted


def test_finite_differences_refute_amici_sensitivities():
    from bench.capabilities import pair_sens

    prep = _sens_prep()
    good, bad = _packed(prep), _packed(prep, s_scale=1.5)
    bn, am, fd = (pair_sens._run(prep, x, {}) for x in (good, bad, good))
    assert pair_sens.refutes(bn, am, fd, 1e-12)
    # Finite differences that side with AMICI refute nothing.
    assert not pair_sens.refutes(bn, am, pair_sens._run(prep, bad, {}), 1e-12)


def test_every_parameter_is_differentiated_with_no_cap():
    from bench.capabilities.pair_sens import cap

    params = [f"k{i}" for i in range(500)]
    kept, left = cap(params, 2000, {"max": sweeps.SENS_MAX_PARAMETERS,
                                    "cell_budget": sweeps.SENS_CELL_BUDGET})
    assert kept == params and left == []


# --------------------------------------------------------------------------- #
# Report rows
# --------------------------------------------------------------------------- #
def _timing_record(engines, per_traj=False):
    times = {e: {"median_seconds": s, "ci_low": 0.9 * s, "ci_high": 1.1 * s}
             for e, s in engines.items()}
    m = {"times": times, "presim": {e: {"total_seconds": 2 * s} for e, s in engines.items()},
         "first_solve": {e: {"seconds": 3 * s, "source": "after build"} for e, s in engines.items()},
         "bngsim": {"codegen_backend": "cc", "linear_solver": "KLU",
                    "solver_stats": {"n_steps": 40, "n_rhs_evals": 90}}}
    if per_traj:
        m["times_per_trajectory"] = times
        m["timing_replicates"] = 5
    return m


def test_a_row_shows_each_engines_fields_and_counts_only_where_both_agreed(tmp_path):
    from bench import sweep_report

    sw = sweeps.SWEEPS["rr-sbml"]
    root = _corpus(tmp_path, "biomodels", [_sbml_entry(1)])
    probs, js = sweeps.jobs(sw, root)
    c, t = js
    by_id = {j.id: j for j in js}
    results, fps = tmp_path / "r", _fps()
    env = {"bngsim": {"version": "0.19.0"}, "roadrunner": {"version": "2.11.0"}}
    _write(results, c, "PASS", fps, environment=env)
    _write(results, t, "PASS", fps, environment=env,
           measurements=_timing_record({"bngsim": 0.5, "roadrunner": 1.0}))
    r = sweep_report.row(sw, c, t, results, fps, by_id, probs[0])
    assert r["counted"] and r["ratio_other_over_bngsim"] == pytest.approx(2.0)
    assert r["bngsim_backend"] == "cc" and r["bngsim_linear_solver"] == "KLU"
    assert r["bngsim_n_steps"] == 40 and r["bngsim_first_solve_s"] == pytest.approx(1.5)
    assert r["bngsim_version"] == "0.19.0" and r["other_version"] == "2.11.0"
    assert r["other_codegen_from"] is None  # libRoadRunner names no compile source
    assert set(sweep_report.columns(sw)) >= set(r) - {"compared"}
    # Behind a refuted reference the timing is withheld and nothing is counted.
    _write(results, c, "REFERENCE_FAILED", fps, environment=env,
           verdicts={"roadrunner": {"passed": False, "refuted_by": ["amici", "copasi"]}})
    r = sweep_report.row(sw, c, t, results, fps, by_id, probs[0])
    assert not r["counted"] and r["ratio_other_over_bngsim"] is None
    assert r["timing"] == "withheld: correctness REFERENCE_FAILED"
    assert r["refuted_by"] == "amici copasi" and "refuted by amici, copasi" in r["finding"]


def test_rm_nfsim_rows_carry_three_engines_per_trajectory(tmp_path):
    from bench import sweep_report

    sw = sweeps.SWEEPS["rm-nfsim"]
    names = [e for e, _ in sweep_report.timed(sw)]
    assert names == ["nf_exact", "nf_reject", "nfsim"]
    assert sweep_report.ratios(sw) == (("nf_reject", "nf_exact"), ("nfsim", "nf_exact"),
                                       ("nfsim", "nf_reject"))
    rec = _timing_record({"nf_exact": 0.2, "nfsim": 1.0}, per_traj=True)
    rec["solve_split"] = {"nfsim": {"solve_seconds": 0.05}}
    cells = sweep_report.engine_cells({"measurements": rec}, "nfsim", "nfsim", True)
    assert cells["nfsim_solve_s"] == 1.0 and cells["nfsim_first_solve_s"] == pytest.approx(0.6)
    # NFsim's own simulation time, per trajectory, apart from BNG2.pl's start-up.
    assert cells["nfsim_own_solve_s"] == pytest.approx(0.01)


def test_a_reviewed_attribution_reaches_a_sweep_row(tmp_path):
    from bench import attribution, sweep_report

    sw = sweeps.SWEEPS["rr-sbml"]
    root = _corpus(tmp_path, "biomodels", [_sbml_entry(1)])
    probs, _ = sweeps.jobs(sw, root)
    entry = {"suite": "rr-sbml", "problem": "biomd0000000001", "setting": "auto",
             "engine": "roadrunner", "version": "2.11.0", "wrong": "reference",
             "reason": "it steps over the stimulus", "evidence": "https://example.org/e"}
    # A sweep compares BNGsim with one engine, so the attribution is the row's only
    # evidence: it holds for the BNGsim versions the entry names.
    notes = attribution.parse({"schema": 1, "diffs": [{**entry, "bngsim": ["0.19.0"]}]})
    crec = {"outcome": "DIFF", "environment": {"roadrunner": {"version": "2.11.0"},
                                               "bngsim": {"version": "0.19.0"}}}
    cells = sweep_report.reviewed_cells(sw, probs[0], crec, notes)
    assert cells["reviewed_attribution"] == "reference"
    assert cells["evidence"] == "https://example.org/e"
    crec["environment"]["roadrunner"]["version"] = "2.12.0"
    assert sweep_report.reviewed_cells(sw, probs[0], crec, notes)["reviewed_attribution"] is None
    crec["environment"]["roadrunner"]["version"] = "2.11.0"
    crec["environment"]["bngsim"]["version"] = "0.20.0"
    cells = sweep_report.reviewed_cells(sw, probs[0], crec, notes)
    assert cells["reviewed_attribution"] is None and cells["reviewed_reason"] is None
    # An entry that names no BNGsim never stands for one.
    unscoped = attribution.parse({"schema": 1, "diffs": [entry]})
    crec["environment"]["bngsim"]["version"] = "0.19.0"
    assert sweep_report.reviewed_cells(sw, probs[0], crec, unscoped)[
        "reviewed_attribution"] is None


def test_a_sweeps_batch_script_runs_bench_sweep_run(tmp_path):
    from bench import slurm

    cfg = slurm.validate_config({"time_limit": "1:00:00", "cpus_per_task": 4,
                                 "bench": "bench"}, "<test>")
    script = slurm.batch_script(cfg, n_tasks=2, sub_dir=tmp_path / "sub", root=tmp_path,
                                problems_dir=tmp_path / "sweeps", results_dir=tmp_path / "r",
                                cache_dir=tmp_path / "c", created="now", run_command="sweep run")
    line = next(ln for ln in script.splitlines() if "--jobs-from" in ln)
    assert line.startswith("bench sweep run --jobs-from ")
    assert f"--problems {tmp_path / 'sweeps'}" in script


def test_bngsims_refusal_to_differentiate_is_unsupported():
    from bench.capabilities.pair_sens import bngsim_refused

    assert bngsim_refused("SensitivityUnsupportedError: Forward sensitivity is not supported "
                          "for this model: ... uses unsupported construct: max()")
    assert bngsim_refused("ValueError: UNSUPPORTED: the sens path starts at 0")
    assert not bngsim_refused("RuntimeError: CVODE failed")
    assert not bngsim_refused(None)


def test_a_construct_bngsim_will_not_simulate_is_a_refusal_in_every_capability():
    # bngsim refuses delay, AlgebraicRule and fast="true" under ODE with a hard
    # ModelError: its result, UNSUPPORTED, not a failure (#264).
    from bench.capabilities import nf
    from bench.capabilities import pair_sens
    from bench.capabilities._common import bngsim_refused

    refusals = (
        'ModelError: Model contains fast="true" reaction(s) [reaction:R12], a '
        "fast-equilibrium constraint bngsim cannot honor under ODE - the kinetic law "
        "would integrate as an ordinary reaction, silently ignoring the constraint "
        "(RoadRunner refuses the same model). To restore the legacy "
        "silent-approximation behavior, set BNGSIM_ALLOW_UNSUPPORTED_CONSTRUCTS=1.",
        "ModelError: Failed to load SBML file /tmp/m.xml: Model contains constructs "
        "bngsim cannot faithfully simulate under ODE (no DDE/DAE solver):\n"
        "  - delay [reaction:R4]\nPreviously these were dropped silently, integrating "
        "a different mathematical system with no warning (RoadRunner refuses the same "
        "models).",
        "ModelError: Model contains an empty AlgebraicRule. bngsim can simulate it as "
        "a no-op, but the SBML Test Suite's conventions refuse every AlgebraicRule.",
    )
    for msg in refusals:
        assert bngsim_refused(msg), msg
        # Every capability's own test knows them too, beside its own refusals.
        assert nf.bngsim_refused(msg) and pair_sens.bngsim_refused(msg), msg
        # run_isolated reports a child's exception as a 400-character string, which
        # cuts the env var and the code off the end: the match cannot depend on them.
        assert bngsim_refused(msg[:400]), msg
    # What stays a failure.
    assert not bngsim_refused("LinAlgError: Array must not contain infs or NaNs")
    assert not bngsim_refused("RuntimeError: CVODE failed")
    assert not bngsim_refused("")
    assert not bngsim_refused(None)
    # Each capability keeps its own refusals.
    assert nf.bngsim_refused("RuntimeError: Cannot set_param during active session")
    assert pair_sens.bngsim_refused("SensitivityUnsupportedError: uses max()")
    assert not nf.bngsim_refused("SensitivityUnsupportedError: uses max()")


class _Coded(Exception):
    def __init__(self, message, code=None):
        super().__init__(message)
        self.code = code


@pytest.mark.parametrize("code, refused", [
    ("held.not_supported", True), ("held.slide", True), ("solver.branch_not_finite", True),
    ("solver.branch_not_unique", True), ("solver.branches_not_settled", True),
    ("solver.chattering", True), ("solver.slide_not_unique", True),
    # Failures, and the harness's own misuse of a call: not refusals of the model.
    ("solver.failed", False), ("solver.stalled", False), ("usage.not_supported", False),
    (None, False), (7, False),
])
def test_a_refusal_bngsim_names_by_code_is_unsupported_in_every_capability(
        tmp_path, code, refused):
    # bngsim 0.22.0's default ODE engine refuses a model whose switches it cannot follow
    # with a code, in words that differ from case to case. A child's exception comes back
    # as text cut at 400 characters, so the code goes ahead of the message.
    from bench.capabilities import nf, pair_sens
    from bench.capabilities._common import bngsim_refused, run_isolated

    message = "The held engine cannot place every crossing of switch 3: " + "x" * 600

    def refuses(stage):
        raise _Coded(message, code)

    error = run_isolated(refuses, 60, tmp_path)["error"]
    assert len(error) == 400
    assert error.startswith(f"_Coded: UNSUPPORTED: {code}: The held engine" if refused
                            else "_Coded: The held engine")
    for test in (bngsim_refused, nf.bngsim_refused, pair_sens.bngsim_refused):
        assert test(error) is refused


def test_a_state_bngsim_will_not_answer_at_is_a_refusal_too(monkeypatch, tmp_path):
    # Not a construct in the model but a point of its trajectory: bngsim declines and
    # says why, which is UNSUPPORTED, and the structure census wrote EXCEPTION (#267).
    from types import SimpleNamespace

    from bench.capabilities import structure
    from bench.capabilities._common import bngsim_refused

    refusals = (
        "SimulationError: Model.jacobian() has no value at this state: it sits where a "
        "rate law changes branch (a comparison, if(), abs(), min() or max() at a point "
        "where its arguments are equal), so the derivative is not defined there.",
        "SimulationError: Simulation failed: At t=3.6e+02 the state has come to rest on "
        "the surface of a state-dependent rate-law switch (residual 'sw' = -1.2e-09, "
        "tolerance 1e-12).",
        "ModelError: RuleMonkey cannot honor this BNG XML: RateLaw@totalrate: Rule 'RR1' "
        "(_R1) uses the TotalRate keyword, and its reactant pattern A(s) can match one "
        "species more than once.",
        # Model.jacobian() raises two of these, and the other one reads differently
        # after the colon: matched by the sentence it opens with, not by that tail.
        "SimulationError: Model.jacobian() has no value at this state: a rate law "
        "changes branch here (a comparison, if(), a step of floor() or rint()) and its "
        "value jumps, so the right-hand side has no derivative across it. A state "
        "beside the branch point has one.",
        # The third refusal the same method raises: the step itself decides the
        # difference quotient, so bngsim will not call it the Jacobian.
        "SimulationError: Model.jacobian() does not return this difference quotient: "
        "the entry d(rate of A)/dB is 1.5 with B stepped by 1.5e-08 of the state's "
        "largest concentration, and 2.5 stepped by 1e-06, more than 1e-4 of itself "
        "apart.",
    )
    for msg in refusals[:2] + refusals[3:]:
        assert bngsim_refused(msg), msg
        assert bngsim_refused(msg[:400]), msg
    # RuleMonkey is BNGsim's own network-free engine: its refusal is nf's (#260).
    from bench.capabilities import nf

    assert nf.bngsim_refused(refusals[2]) and not bngsim_refused(refusals[2])
    # What stays a failure: a solver that gave up says nothing about a state it declines.
    assert not bngsim_refused("SimulationError: Simulation failed: CVODE made no progress")

    # And the structure census says so for the record it writes.
    monkeypatch.setattr(structure, "prepare_network",
                        lambda problem, ctx, netgen: {"net": tmp_path / "m.net",
                                                      "info": {"netgen_seconds": 0.0}})
    monkeypatch.setattr(structure, "run_isolated",
                        lambda fn, budget, w: {"error": refusals[0], "seconds": 1.0})
    job = SimpleNamespace(definition={"protocol": {"t_end": 10.0}})
    rec = structure.run(job, SimpleNamespace(id="m", source={"format": "net"}, size={}),
                        {"workdir": str(tmp_path)}, sweeps.SWEEPS["structure-bngl-ode"])
    assert rec["outcome"] == "UNSUPPORTED"


def test_a_jacobian_that_is_not_finite_is_the_censuss_own_limit(monkeypatch, tmp_path):
    # numpy's eigenvalue call raises LinAlgError on an inf or a NaN rather than
    # returning one, and that exception was recorded as BNGsim failing on the model.
    # The census records what the Jacobian held instead (#267).
    import numpy as np

    from bench.capabilities import structure

    out = structure.stiffness(np.array([[1.0, np.inf], [np.nan, -2.0]]), 1.0)
    assert out["stiffness_span"] is None and out["stiffness_ratio"] is None
    assert "2 of 4 Jacobian entries are not finite at t0" in out["stiffness_note"]
    assert "1 NaN, 1 inf" in out["stiffness_note"]
    # A finite Jacobian is still measured.
    finite = structure.stiffness(np.array([[-1.0, 0.0], [0.0, -10.0]]), 1.0)
    assert finite["stiffness_ratio"] == 10.0


def test_an_ode_sweep_reads_bngsims_construct_refusal_as_unsupported(monkeypatch, tmp_path):
    # pair_ode gave pair_outcome no refusal test at all, so every refusal in an ODE
    # sweep came out EXCEPTION -- a BNGsim failure -- or BAD_TEST beside a reference
    # that failed on the same model (#264).
    from types import SimpleNamespace

    from bench.capabilities import ode, pair_ode

    monkeypatch.setattr(pair_ode, "prepare", lambda p, ctx: {"proto": {}, "info": {}})
    monkeypatch.setattr(ode, "_cold_bngsim", lambda prep: "bngsim")
    monkeypatch.setattr(ode, "_cold_reference", lambda name, prep, w, t: name)
    errors = {"bngsim": 'ModelError: Model contains fast="true" reaction(s) '
                        "[reaction:R12], a fast-equilibrium constraint bngsim cannot "
                        "honor under ODE",
              "roadrunner": "RuntimeError: roadrunner refuses the same model"}
    monkeypatch.setattr(pair_ode, "run_isolated",
                        lambda fn, budget, w: {"error": errors[fn], "seconds": 0.0})
    monkeypatch.setattr(pair_ode, "_Judge", lambda prep: None)
    monkeypatch.setattr(pair_ode, "_stored", lambda prep, arrays: {})
    rec = pair_ode.run_correctness(SimpleNamespace(kind="correctness"), None,
                                   {"workdir": str(tmp_path), "subprocess_timeout": 10.0},
                                   sweeps.SWEEPS["rr-sbml"])
    assert rec["outcome"] == "UNSUPPORTED"


def test_a_shifted_clock_is_the_harnesss_limit_not_bngsims():
    from bench.capabilities.pair_sens import HARNESS_T0, bngsim_refused

    msg = HARNESS_T0.format(what="the model reads the clock")
    assert "UNSUPPORTED" not in msg and not bngsim_refused(msg)


def test_a_stored_amici_build_is_named_in_the_row():
    from bench import sweep_report

    rec = {"measurements": {"times": {"amici": {"median_seconds": 1.0}},
                            "presim": {"amici": {"total_seconds": 30.0,
                                                 "codegen_seconds_source": "cache",
                                                 "codegen_build": {"cpu_model": "CPU X"}}}}}
    cells = sweep_report.engine_cells(rec, "amici", "other", False)
    assert cells["other_codegen_from"] == "stored build"
    assert cells["other_codegen_built_on"] == "CPU X"


# --------------------------------------------------------------------------- #
# What one other engine's failure says, and what a summary counts (#102)
# --------------------------------------------------------------------------- #
def test_one_other_engine_failing_beside_bngsim_never_puts_bngsims_failure_on_the_model():
    from bench.capabilities._common import pair_outcome
    from bench.capabilities.pair_sens import bngsim_refused

    out_of_time = "TIMEOUT: no result within the 1200 s per-engine budget"
    # BNGsim out of its budget is BNGsim's TIMEOUT, whatever the other engine did.
    assert pair_outcome(out_of_time, "killed by signal 11", None) == "TIMEOUT"
    assert pair_outcome(out_of_time, None, None) == "TIMEOUT"
    # BNGsim's refusal is UNSUPPORTED, beside the other engine's failure or not.
    refusal = "SensitivityUnsupportedError: uses unsupported construct: max()"
    assert pair_outcome(refusal, "AMICI simulation failed with status -1", None,
                        refused=bngsim_refused) == "UNSUPPORTED"
    # A build wall inside bngsim is a budget running out too, not a crash (#267).
    built_too_slowly = (
        "CodegenBuildError: Failed to build the compiled right-hand side forward "
        "sensitivity requires (CodegenBuildError: Codegen compilation timed out after "
        "600 s (56.2 MB C source at -O0). The RHS, the analytical Jacobian, and the "
        "output evaluator are all sharded; raise the budget with BNGSIM_CODEGEN_TIMEOUT.)")
    assert pair_outcome(built_too_slowly, None, None) == "TIMEOUT"
    # Including beside the other engine's own failure, where it was BAD_TEST: our
    # budget is not evidence that the model is at fault.
    assert pair_outcome(built_too_slowly, "SBMLException: features not supported",
                        None) == "TIMEOUT"
    # A BNGsim error beside the other engine's is still BAD_TEST; alone, EXCEPTION.
    assert pair_outcome("RuntimeError: CVODE failed", "SBMLException: delay", None) == "BAD_TEST"
    assert pair_outcome("RuntimeError: CVODE failed", None, None) == "EXCEPTION"
    assert pair_outcome(None, "killed by signal 11", None) == "REFERENCE_FAILED"
    assert pair_outcome(None, None, True) == "PASS" and pair_outcome(None, None, False) == "DIFF"
    # rm-nfsim: both sides are BNGsim's, so a failure of either is BNGsim's own.
    for bn, other, want in ((out_of_time, out_of_time, "TIMEOUT"),
                            (None, out_of_time, "TIMEOUT"),
                            (None, "RuntimeError: rm failed", "EXCEPTION"),
                            ("RuntimeError: x", "RuntimeError: y", "EXCEPTION")):
        assert pair_outcome(bn, other, None, other_is_bngsim=True) == want, (bn, other)


def test_rr_sbml_bngsim_out_of_budget_beside_a_crashed_reference_is_a_timeout(
        monkeypatch, tmp_path):
    from types import SimpleNamespace

    from bench.capabilities import ode, pair_ode

    monkeypatch.setattr(pair_ode, "prepare", lambda p, ctx: {"proto": {}, "info": {}})
    monkeypatch.setattr(ode, "_cold_bngsim", lambda prep: "bngsim")
    monkeypatch.setattr(ode, "_cold_reference", lambda name, prep, w, t: name)
    errors = {"bngsim": "TIMEOUT: no result within the 1200 s per-engine budget",
              "roadrunner": "killed by signal 11"}
    monkeypatch.setattr(pair_ode, "run_isolated",
                        lambda fn, budget, w: {"error": errors[fn], "seconds": 0.0})
    monkeypatch.setattr(pair_ode, "_Judge", lambda prep: None)
    monkeypatch.setattr(pair_ode, "_stored", lambda prep, arrays: {})
    rec = pair_ode.run_correctness(SimpleNamespace(kind="correctness"), None,
                                   {"workdir": str(tmp_path), "subprocess_timeout": 10.0},
                                   sweeps.SWEEPS["rr-sbml"])
    assert rec["outcome"] == "TIMEOUT"
    assert rec["roadrunner_error"] == "killed by signal 11"


def test_amici_sweep_bngsim_out_of_budget_beside_an_amici_failure_is_a_timeout(
        monkeypatch, tmp_path):
    from types import SimpleNamespace

    from bench.capabilities import pair_sens

    prep = {"info": {}, "proto": {"atol": 1e-12}, "grid": np.linspace(0, 1, 3),
            "species": ["A"], "params": ["k"]}
    monkeypatch.setattr(pair_sens, "prepare", lambda p, ctx: prep)
    monkeypatch.setattr(pair_sens, "cold_bngsim", lambda prep: "bngsim")
    monkeypatch.setattr(pair_sens, "cold_amici", lambda prep, w: "amici")
    errors = {"bngsim": "TIMEOUT: no result within the 1200 s per-engine budget",
              "amici": "RuntimeError: AMICI simulation failed with status -1"}
    monkeypatch.setattr(pair_sens, "run_isolated",
                        lambda fn, budget, w: {"error": errors[fn], "seconds": 0.0})
    rec = pair_sens.run_correctness(SimpleNamespace(kind="correctness"), None,
                                    {"workdir": str(tmp_path), "subprocess_timeout": 10.0},
                                    sweeps.SWEEPS["amici-sens-sbml"])
    assert rec["outcome"] == "TIMEOUT" and rec["amici_error"].endswith("status -1")


def _sens_rows(n=3, **extra):
    rows = []
    for i in range(n):
        r = {"model": f"m{i}", "species": 3, "outcome": "PASS", "finding": "PASS",
             "attribution": "", "attributed_wrong": "", "reviewed_attribution": None,
             "timing": "PASS", "counted": True, "compared": "trajectories+sensitivities",
             "bngsim_presim_s": 2.0, "other_presim_s": 30.0, "bngsim_solve_s": 1.0,
             "other_solve_s": 4.0, "ratio_other_over_bngsim": 4.0,
             "ratio_other_ode_over_bngsim_ode": None, "other_codegen_from": "stored build",
             "other_codegen_built_on": "Another CPU"}
        r.update(extra)
        rows.append(r)
    return rows


def test_the_pre_sim_ratio_leaves_out_compiles_from_a_stored_build():
    from bench import sweep_report

    sw = sweeps.SWEEPS["amici-sens-sbml"]
    text = "\n".join(sweep_report.render(sw, _sens_rows()))
    assert "pre-simulation, geometric mean" not in text
    assert "not reported; every one of the 3 timed models' compiles came from a stored build" \
        in text
    rows = _sens_rows()
    rows[0].update(other_codegen_from="compiled", other_presim_s=20.0)
    text = "\n".join(sweep_report.render(sw, rows))
    assert ("other/bngsim pre-simulation, geometric mean 10 (95% CI 10-10; 1 models; 2 left "
            "out, whose compile came from a stored build") in text


def test_each_mean_counts_the_ratios_it_holds():
    from bench import sweep_report

    sw = sweeps.SWEEPS["amici-sens-sbml"]
    rows = _sens_rows()
    rows[0]["ratio_other_ode_over_bngsim_ode"] = 2.0  # a plain ratio on one model alone
    text = "\n".join(sweep_report.render(sw, rows))
    assert "other/bngsim warm solve, geometric mean 4 (95% CI 4-4; 3 models)" in text
    assert "other_ode/bngsim_ode warm solve, geometric mean 2 (95% CI 2-2; 1 models)" in text


def test_a_refutation_counts_only_where_it_made_the_outcome_reference_failed():
    # In 0.21.0 the AMICI sweeps' summaries counted four DIFFs (077, 318, 436 and one
    # .net) as "amici refuted by other engines (REFERENCE_FAILED)": their sensitivities
    # were refuted while their trajectories disagreed. The ODE sweeps' counts stand.
    from bench import sweep_report as sr

    fd = {"passed": False, "refuted_by": ["fd_roadrunner"]}
    diff = {"outcome": "DIFF", "verdicts": {"amici": {"passed": False, "sensitivity": fd,
                                                      "trajectory": {"passed": False}}}}
    assert sr._refuted_by(diff) == [] and sr._finding(diff, "amici") == "DIFF"
    by_x = {"outcome": "REFERENCE_FAILED", "verdicts": {"amici": {
        "passed": False, "refuted_by": ["copasi", "roadrunner"], "sensitivity": {"passed": True},
        "trajectory": {"passed": False, "refuted_by": ["copasi", "roadrunner"]}}}}
    assert sr._finding(by_x, "amici") == "REFERENCE_FAILED: amici refuted by copasi, roadrunner"
    # A record that kept the refuters on its sensitivity verdict alone is still read.
    by_s = {"outcome": "REFERENCE_FAILED", "verdicts": {"amici": {"sensitivity": fd}}}
    assert sr._refuted_by(by_s) == ["fd_roadrunner"]
    ode = {"outcome": "REFERENCE_FAILED",
           "verdicts": {"amici": {"passed": False, "refuted_by": ["copasi", "roadrunner"]}}}
    assert sr._refuted_by(ode) == ["copasi", "roadrunner"]
    sw = sweeps.SWEEPS["amici-sens-sbml"]
    rows = _sens_rows(2)
    rows[0].update(outcome="DIFF", refuted_by=" ".join(sr._refuted_by(diff)))
    rows[1].update(outcome="REFERENCE_FAILED", refuted_by=" ".join(sr._refuted_by(by_x)))
    assert "amici refuted by other engines (REFERENCE_FAILED): 1." in sr.render(sw, rows)


def test_cold_copasi_on_a_net_reads_the_exported_sbml_by_its_name_map(monkeypatch, tmp_path):
    # A slip here would drop COPASI's vote on every amici-sens-net DIFF, silently.
    import numpy as np

    from bench.capabilities import pair_sens

    seen = {}

    def cold_reference(name, oprep, out_prefix, timeout):
        seen.update(name=name, prep=oprep)
        n_t = int(oprep["proto"]["n_steps"]) + 1
        return lambda stage: (np.full((n_t, len(oprep["species_names"])), 2.0), {})

    monkeypatch.setattr(pair_sens.ode, "_cold_reference", cold_reference)
    names = ["A(b)", "B(a)"]
    prep = {"format": "bngl", "sbml": "model.xml", "net": "model.net", "species_names": names,
            "species": list(names), "name_to_id": {"A(b)": "S1", "B(a)": "S2"},
            "proto": {"rtol": 1e-8, "atol": 1e-10, "t_end": 50.0, "n_steps": 5}}
    x, config = pair_sens.cold_copasi(prep, tmp_path, 1.0)(lambda s: None)
    o = seen["prep"]
    # The .net path of the ODE capability's adapter (CopasiODE): no SBML format, so
    # columns by the export's name map, in BNGsim's species order.
    assert seen["name"] == "copasi" and "format" not in o and o["sbml"] == "model.xml"
    assert o["species_names"] == names and o["name_to_id"] == prep["name_to_id"]
    assert o["proto"] == {"t_start": 0.0, "t_end": 50.0, "n_steps": 5, "rtol": 1e-8,
                          "atol": 1e-10}
    # An amount on a .net (a unit compartment): no factor, and none asked of the prep.
    assert np.array_equal(x, np.full((6, 2), 2.0)) and config["engine"] == "copasi"
    assert "SBML semantics" not in str(config.get("output"))
    # And it builds CopasiODE itself from that prep.
    from bench.capabilities import ode

    built = {}
    monkeypatch.setattr(ode.CopasiODE, "__init__",
                        lambda self, *a: built.setdefault("args", a) and None)
    ode._build_reference("copasi", o, sparse=False, out_prefix=tmp_path, timeout=1.0)
    assert built["args"] == ("model.xml", names, prep["name_to_id"], o["proto"])


def _sens_timing(plain_check=None, traj_only=False):
    m = _timing_record({"bngsim": 1.0, "amici": 4.0, "bngsim_ode": 0.5, "amici_ode": 1.0})
    if plain_check is not None:
        m["plain_check"] = plain_check
    return m


@pytest.mark.parametrize("plain_check, checked", [
    (None, None),
    ({"bngsim_ode": {"passed": True}}, None),  # AMICI was not timed: nothing checked
    ({"bngsim_ode": {"passed": True}, "amici_ode": {"passed": True}}, True),
    ({"bngsim_ode": {"passed": True}, "amici_ode": {"passed": False}}, False)])
def test_an_amici_sweeps_plain_ratio_counts_only_where_its_plain_solves_were_checked(
        tmp_path, plain_check, checked):
    from bench import sweep_report

    sw = sweeps.SWEEPS["amici-sens-sbml"]
    root = _corpus(tmp_path, "biomodels", [_sbml_entry(1)])
    probs, js = sweeps.jobs(sw, root)
    c, t = js
    results, fps = tmp_path / "r", _fps()
    _write(results, c, "PASS", fps)
    _write(results, t, "PASS", fps, measurements=_sens_timing(plain_check))
    r = sweep_report.row(sw, c, t, results, fps, {j.id: j for j in js}, probs[0])
    assert r["counted"] and r["ratio_other_over_bngsim"] == pytest.approx(4.0)
    assert r["plain_checked"] is checked
    assert r["ratio_other_ode_over_bngsim_ode"] == (pytest.approx(2.0) if checked else None)
    assert "plain_checked" in sweep_report.columns(sw)


def test_a_model_compared_on_trajectories_alone_puts_its_ode_times_in_the_plain_columns(
        tmp_path):
    from bench import sweep_report

    sw = sweeps.SWEEPS["amici-sens-sbml"]
    root = _corpus(tmp_path, "biomodels", [_sbml_entry(1)])
    probs, js = sweeps.jobs(sw, root)
    c, t = js
    results, fps = tmp_path / "r", _fps()
    # pair_sens._trajectories_only: pair_ode's records, BNGsim and AMICI plain ODE solves.
    _write(results, c, "PASS", fps, sensitivity={"applicable": False, "reason": "none"})
    _write(results, t, "PASS", fps, sensitivity={"applicable": False, "reason": "none"},
           measurements=_timing_record({"bngsim": 0.5, "amici": 1.5}))
    r = sweep_report.row(sw, c, t, results, fps, {j.id: j for j in js}, probs[0])
    assert r["compared"] == "trajectories"
    assert r["bngsim_solve_s"] is None and r["other_solve_s"] is None
    assert r["bngsim_ode_solve_s"] == 0.5 and r["other_ode_solve_s"] == 1.5
    # No ratio of it, given or counted: its AMICI build has no sensitivity code.
    assert not r["counted"] and r["ratio_other_over_bngsim"] is None
    assert r["ratio_other_ode_over_bngsim_ode"] is None and r["plain_checked"] is None


def test_publish_refuses_a_section_whose_timings_have_not_all_run(tmp_path):
    import argparse

    from bench import sweep_cli, sweep_report

    sw = sweeps.SWEEPS["rr-sbml"]
    root = _corpus(tmp_path, "biomodels", [_sbml_entry(i) for i in range(1, 5)])
    _, js = sweeps.jobs(sw, root)
    results, fps = tmp_path / "r", _fps()
    env = {"bngsim": {"version": "0.19.0", "build_commit": "abc"}}
    for j in js:
        if j.kind == "correctness":
            _write(results, j, "PASS", fps, environment=env)
    first_timing = next(j for j in js if j.kind == "timing")
    _write(results, first_timing, "PASS", fps, environment={**env, "node_type": "n"},
           measurements=_timing_record({"bngsim": 0.5, "roadrunner": 1.0}))
    args = argparse.Namespace(names=["rr-sbml"], root=root, results=results, sample=None,
                              match=[], jobs_from=None, out=tmp_path / "pub")
    with pytest.raises(sweep_report.PublishError, match="3 without the timing"):
        sweep_report.publish("rr-sbml", sweep_cli.load, args, fps)
    out = sweep_report.publish("rr-sbml", sweep_cli.load, args, fps, allow_partial=True)
    prov = json.loads((out / "provenance.json").read_text(encoding="utf-8"))
    assert prov["partial"] and prov["untimed"] == 3 and prov["timed"] == 1


def test_a_plain_solve_is_checked_against_its_engines_sensitivity_solve():
    from bench.capabilities import pair_sens

    t = np.linspace(0, 1, 11)
    x = np.stack([np.exp(-t), 1 - np.exp(-t)], axis=1)
    prep = {"proto": {"atol": 1e-12}, "species": ["A", "B"], "grid": t}
    j = pair_sens._Judge(prep)
    ok = pair_sens._plain_check(j, x, x.copy(), "bngsim", [x.copy(), x.copy()])
    assert ok["passed"] and ok["finite"] and ok["agrees"] and ok["reproducible"]
    # Another trajectory: not the answer the sensitivity solve gave.
    off = pair_sens._plain_check(j, 1.1 * x, x, "amici", [1.1 * x])
    assert off["finite"] and not off["agrees"] and not off["passed"]
    # A NaN with a success status (AMICI-dev/AMICI#3513), in a timed repetition.
    bad = x.copy()
    bad[3, 0] = np.nan
    nan = pair_sens._plain_check(j, x, x, "amici", [bad])
    assert not nan["finite"] and not nan["passed"]
    # A repetition that solved something else.
    rep = pair_sens._plain_check(j, x, x, "bngsim", [x, 2 * x])
    assert not rep["reproducible"] and not rep["passed"]


def test_the_amici_sweeps_timing_checks_its_plain_solves(monkeypatch, tmp_path):
    # The plain solves are captured and judged against the same engine's sensitivity
    # solve; a wrong plain answer withholds the plain ratio, not the headline.
    from types import SimpleNamespace

    from bench.capabilities import pair_sens

    t = np.linspace(0, 1, 6)
    X = np.stack([np.exp(-t), 1 - np.exp(-t)], axis=1)
    S = np.zeros((6, 2, 1))
    prep = {"format": "bngl", "info": {}, "proto": {"atol": 1e-12}, "params": ["k"],
            "species": ["A", "B"], "grid": t}

    class Engine:
        def __init__(self, x):
            self.x = x

        def run(self):
            return "raw"

        def tensors(self, raw):
            return S, X

        def trajectory(self, raw):
            return self.x

        def config(self):
            return {}

    monkeypatch.setattr(pair_sens, "prepare", lambda p, ctx: prep)
    monkeypatch.setattr(pair_sens, "_bngsim", lambda prep, method="staggered": Engine(X))
    monkeypatch.setattr(pair_sens, "_amici", lambda prep, w: Engine(X))
    monkeypatch.setattr(pair_sens, "_AmiciPlain",
                        lambda am: SimpleNamespace(run=lambda: 1.1 * X))  # a wrong answer
    job = SimpleNamespace(kind="timing", requires=None, definition={"timing": {
        "warmup_rounds": 1, "min_rounds": 2, "max_rounds": 2, "budget_seconds": 0.0}})
    rec = pair_sens.run_timing(job, None, {"workdir": str(tmp_path)},
                               sweeps.SWEEPS["amici-sens-net"])
    pc = rec["measurements"]["plain_check"]
    assert pc["bngsim_ode"]["passed"] and pc["bngsim_ode"]["reproducible"]
    assert pc["amici_ode"]["agrees"] is False and not pc["amici_ode"]["passed"]
    assert rec["outcome"] == "PASS"  # the sensitivity solves reproduced


def test_the_worst_cell_takes_a_species_that_is_zero_throughout():
    # Its error over its peak is recorded as null; gather must not stop on it.
    from bench import sweep_report

    rec = {"verdicts": {"amici": {
        "trajectory": {"worst": {"err": 0.0, "err_over_peak": None, "species": "A()"}},
        "sensitivity": {"worst": {"error": 0.0, "output": "A()", "parameter": "k"}},
        "species_check": {"worst": {"err_over_peak": None, "species": "B()"}}}}}
    assert sweep_report._worst(rec) == "amici: B(); amici trajectory: A(); amici sensitivity: " \
                                       "dA()/dk 0"
    rec["verdicts"]["amici"]["trajectory"]["worst"]["err_over_peak"] = 0.0123
    assert "amici trajectory: A() 0.012" in sweep_report._worst(rec)


def test_publish_checks_the_build_and_node_of_every_timing_it_shows(tmp_path):
    # A trajectories-only row is not counted, but its plain times are published, so
    # the one-build, one-node-type check must see its timing.
    import argparse

    from bench import sweep_cli, sweep_report

    sw = sweeps.SWEEPS["amici-sens-sbml"]
    root = _corpus(tmp_path, "biomodels", [_sbml_entry(1), _sbml_entry(2)])
    _, js = sweeps.jobs(sw, root)
    results, fps = tmp_path / "r", _fps()
    by_problem = {}
    for j in js:
        by_problem.setdefault(j.problem, {})[j.kind] = j
    sens_row, traj_row = by_problem["biomd0000000001"], by_problem["biomd0000000002"]
    env = {"bngsim": {"version": "0.19.0", "build_commit": "abc"}, "node_type": "A"}
    _write(results, sens_row["correctness"], "PASS", fps, environment=env)
    _write(results, sens_row["timing"], "PASS", fps, environment=env,
           measurements=_sens_timing())
    traj = {"sensitivity": {"applicable": False, "reason": "none"}}
    other = {"bngsim": {"version": "0.19.0", "build_commit": "OTHER"}, "node_type": "B"}
    _write(results, traj_row["correctness"], "PASS", fps, environment=other, **traj)
    _write(results, traj_row["timing"], "PASS", fps, environment=other, **traj,
           measurements=_timing_record({"bngsim": 0.5, "amici": 1.5}))
    args = argparse.Namespace(names=["amici-sens-sbml"], root=root, results=results, sample=None,
                              match=[], jobs_from=None, out=tmp_path / "pub")
    with pytest.raises(sweep_report.PublishError, match="2 builds and 2 node types"):
        sweep_report.publish("amici-sens-sbml", sweep_cli.load, args, fps)


def test_a_record_labelled_before_the_current_rule_is_flagged_and_not_current(tmp_path):
    import argparse

    from bench import sweep_cli, sweep_report

    sw = sweeps.SWEEPS["bngsim-nfsim"]
    entry = {**_sbml_entry(1), "source": {**_sbml_entry(1)["source"], "format": "bngl"},
             "protocol": {"t_end": 1.0, "n_steps": 2, "replicates": 4}}
    root = _corpus(tmp_path, "bngl-nf", [entry])
    probs, js = sweeps.jobs(sw, root)
    c = next(j for j in js if j.kind == "correctness")
    results, fps = tmp_path / "r", _fps()
    # Both out of their budget, labelled BAD_TEST by the rule before pair_outcome.
    out = "TIMEOUT: no result within the 1200 s per-engine budget"
    _write(results, c, "BAD_TEST", fps, nf_reject_error=out, nfsim_error=out)
    r = sweep_report.row(sw, c, None, results, fps, {j.id: j for j in js}, probs[0])
    assert r["outcome"] == "BAD_TEST" and r["outcome_now"] == "TIMEOUT" and not r["current"]
    assert {"outcome_now", "correctness_job"} <= set(sweep_report.UNPUBLISHED)
    args = argparse.Namespace(names=["bngsim-nfsim"], root=root, results=results, sample=None,
                              match=[], jobs_from=None, reports=tmp_path / "rep")
    sweep_report.gather(["bngsim-nfsim"], sweep_cli.load, args, fps)
    assert (tmp_path / "rep" / "relabel.txt").read_text(encoding="utf-8").split() == [c.id]
    assert "BAD_TEST -> TIMEOUT 1" in (tmp_path / "rep" / "summary.md").read_text(
        encoding="utf-8")
    # Labelled as the rule labels it now: nothing to flag.
    _write(results, c, "TIMEOUT", fps, nf_reject_error=out, nfsim_error=out)
    r = sweep_report.row(sw, c, None, results, fps, {j.id: j for j in js}, probs[0])
    assert r["outcome_now"] is None and r["current"]
    sweep_report.gather(["bngsim-nfsim"], sweep_cli.load, args, fps)
    assert not (tmp_path / "rep" / "relabel.txt").exists()


def test_the_report_reads_a_construct_refusal_as_the_ode_capability_does(tmp_path):
    # The report says what the current rule gives a record's stored errors, so it must
    # ask the same refusal test the capability asked: an ODE sweep's refusal recorded
    # before pair_ode had one belongs in relabel.txt, and one recorded as UNSUPPORTED
    # since is current, not a record to re-run forever (#264).
    from bench import sweep_report

    sw = sweeps.SWEEPS["rr-sbml"]
    root = _corpus(tmp_path, "biomodels", [_sbml_entry(1)])
    probs, js = sweeps.jobs(sw, root)
    c = next(j for j in js if j.kind == "correctness")
    results, fps, jobs = tmp_path / "r", _fps(), {j.id: j for j in js}
    refusal = ('ModelError: Model contains fast="true" reaction(s) [reaction:R12], a '
               "fast-equilibrium constraint bngsim cannot honor under ODE")
    errors = {"bngsim_error": refusal, "roadrunner_error": "RuntimeError: refused too"}
    _write(results, c, "BAD_TEST", fps, **errors)
    r = sweep_report.row(sw, c, None, results, fps, jobs, probs[0])
    assert r["outcome_now"] == "UNSUPPORTED" and not r["current"]
    _write(results, c, "UNSUPPORTED", fps, **errors)
    r = sweep_report.row(sw, c, None, results, fps, jobs, probs[0])
    assert r["outcome_now"] is None and r["current"]


def test_bngsims_refusal_subclasses_are_refusals():
    from bench.capabilities.pair_sens import bngsim_refused

    # bngsim 0.19.0: both subclass SensitivityUnsupportedError, named in their messages.
    assert bngsim_refused("SensitivityRefusedForParametersError: Forward sensitivity: the "
                          "column of parameter '_rateLaw1' moves the counter species")
    assert bngsim_refused("SensitivityRefusedDuringRunError: Forward sensitivity: at t=34.5 "
                          "the state is held within a few ulp of the surface")


def test_bngsim_run_network_ssa_bngsim_out_of_budget_beside_run_network_is_a_timeout(
        monkeypatch, tmp_path):
    from types import SimpleNamespace

    from bench.capabilities import pair_ssa, ssa

    prep = {"proto": {"replicates": 4, "seed": 1, "t_end": 1.0, "n_steps": 2},
            "info": {}, "species_names": ["A"]}
    monkeypatch.setattr(pair_ssa, "_ssa_problem", lambda p: p)
    monkeypatch.setattr(ssa, "_prepare", lambda p, ctx: prep)
    monkeypatch.setattr(ssa, "_cold_bngsim", lambda prep, n, seed: "bngsim")
    monkeypatch.setattr(ssa, "_cold_reference", lambda name, prep, n, seed, w, t: name)
    out = "TIMEOUT: no result within the 1200 s per-engine budget"
    monkeypatch.setattr(pair_ssa, "run_isolated",
                        lambda fn, budget, w: {"error": out, "seconds": 0.0})
    rec = pair_ssa.run_correctness(SimpleNamespace(kind="correctness"), None,
                                   {"workdir": str(tmp_path), "subprocess_timeout": 10.0},
                                   sweeps.SWEEPS["bngsim-run_network-ssa"])
    assert rec["outcome"] == "TIMEOUT" and rec["run_network_error"] == out


# --------------------------------------------------------------------------- #
# AMICI's step budget: the SED-ML's max_steps over the whole run (_common)
# --------------------------------------------------------------------------- #
def test_only_rows_whose_sedml_sets_a_step_count_are_keyed_by_amicis_budget(tmp_path):
    from bench.capabilities._common import AMICI_STEP_BUDGET

    capped = _sbml_entry(2)
    capped["protocol"] = {**capped["protocol"], "max_steps": 10000}
    root = _corpus(tmp_path, "biomodels", [_sbml_entry(1), capped])
    # The correctness jobs only: a row is timed after a PASS, whose AMICI solve
    # finished within any budget (and AMICI only arbitrates rr-sbml).
    for name, kinds in (("amici-sens-sbml", ("correctness",)), ("rr-sbml", ("correctness",))):
        _, js = sweeps.jobs(sweeps.SWEEPS[name], root)
        keyed = {(j.problem, j.kind) for j in js
                 if j.definition.get("amici_step_budget") == AMICI_STEP_BUDGET}
        assert keyed == {("biomd0000000002", k) for k in kinds}, name


def test_how_bngsims_names_meet_sbml_ids_keys_the_sbml_and_antimony_correctness_jobs(
        tmp_path, monkeypatch):
    # bngsim 0.20.0's rows of a model with an id it renamed (_ant_null for null) were
    # BNGsim EXCEPTIONs; the harness now finds the id (ode.bngsim_names_key). Timing
    # runs only after a PASS, the .net path reads no SBML id, and structure looks
    # nothing up by id: only these correctness jobs are keyed.
    from bench.capabilities import bngsim_settings, ode
    from test_sweeps_bng import _bngl_entry

    monkeypatch.setattr(bngsim_settings, "klu_ordering_option", lambda: None)
    roots = {"biomodels": _corpus(tmp_path / "s", "biomodels", [_sbml_entry(1)]),
             "ssys": _corpus(tmp_path / "a", "ssys", [_ant_entry("test_models1/m01.ant")]),
             "bngl-ode": _corpus(tmp_path / "b", "bngl-ode",
                                 [_bngl_entry(1, t_start=0.0, t_end=1.0, n_steps=10)])}
    keyed = set()
    for name, sw in sweeps.SWEEPS.items():
        if sw.corpus not in roots:
            continue
        for j in sweeps.jobs(sw, roots[sw.corpus])[1]:
            if j.definition.get("bngsim_names") == ode.BNGSIM_NAMES:
                keyed.add((name, j.kind))
    assert keyed == {(n, "correctness") for n in (
        "rr-sbml", "copasi-sbml", "amici-ode-sbml", "amici-sens-sbml",
        "bngsim-bng3-sbml", "settings-ode-sbml", "settings-sens-sbml", "rr-antimony",
        "amici-ode-antimony", "amici-sens-antimony")}


def test_the_sensitivity_path_hands_amici_the_sedml_step_count():
    from bench.capabilities import pair_sens

    info: dict = {}
    proto = {"t_start": 0, "t_end": 10.0, "n_steps": 100, "rtol": 1e-9, "atol": 1e-12,
             "fd_step": 1e-3, "fd_rtol": 1e-12, "fd_atol": 1e-14, "max_steps": 10000}
    assert pair_sens._sens_proto(proto, info)["max_steps"] == 10000
    del proto["max_steps"]
    assert "max_steps" not in pair_sens._sens_proto(proto, info)


def test_amicis_plain_time_course_takes_the_budget_and_names_it():
    # pair_sens's sensitivity-free solve (a timing's warm solve) gets the same budget
    # as the sensitivity solve, and a run that used it up says so.
    from types import SimpleNamespace

    from bench.capabilities import pair_sens

    class Solver:
        def __init__(self):
            self.max_steps, self.set = 10000, []

        def set_max_steps(self, n):
            self.max_steps = n
            self.set.append(n)

        def get_max_steps(self):
            return self.max_steps

        def __getattr__(self, name):
            return lambda *a: None

    solvers: list = []

    def solver():
        solvers.append(Solver())
        return solvers[-1]

    model = SimpleNamespace(t0=lambda: 0.0, get_timepoints=lambda: list(np.linspace(0, 10, 11)),
                            create_solver=solver)
    rdata = SimpleNamespace(status=-1, t_last=6.25, x=np.zeros((11, 2)))
    engine = SimpleNamespace(
        model=model, idx=[0], proto={"rtol": 1e-8, "atol": 1e-8, "max_steps": 500},
        _ss=SimpleNamespace(SensitivityOrder=SimpleNamespace(none=0),
                            run_simulation=lambda m, s: rdata))
    with pytest.raises(RuntimeError, match=(
            r"^AMICI simulation failed with status -1 \(too much work: it used up its step "
            r"budget for the whole run, 5000 steps \(the protocol's max_steps of 500 per output "
            r"interval times its 10 output intervals\), before t = 6\.25\)$")):
        pair_sens._AmiciPlain(engine).run()
    assert solvers[0].set == [5000]
    del engine.proto["max_steps"]
    rdata.status = 0
    pair_sens._AmiciPlain(engine).run()
    assert solvers[1].set == []


@pytest.mark.parametrize("name", [n for n in sweeps.SWEEPS if n not in sweeps.STRUCTURE])
def test_a_sweep_timing_stops_on_the_ratios_its_rows_report(name):
    # Every sweep's timing job carries the early stop and the ratios it watches: the
    # ones its rows report, the headline first, in its records' engine names (each
    # settings variant against the default). It keeps the suites' own rule beside it.
    from bench import sweep_report
    from bench.capabilities import bngsim_settings

    sw = sweeps.SWEEPS[name]
    probs = sweeps.problems(sw, REPO / "sweeps")
    _, js = sweeps.jobs(sw, REPO / "sweeps", only=probs[:1])
    t = next(j for j in js if j.kind == "timing").definition["timing"]
    assert t["ci_half_width"] == sweeps.TIMING_STOP["ci_half_width"] == 0.02
    # Never before the suites' own minimum: each engine's interval rests on 5 rounds.
    assert t["ci_min_rounds"] == sweeps.TIMING_STOP["ci_min_rounds"] == t["min_rounds"] == 5
    assert (t["warmup_rounds"], t["min_rounds"], t["max_rounds"], t["budget_seconds"]) == \
        (1, 5, 20, 120.0)
    if sw.kind == "settings":
        names = [v for v in bngsim_settings.variants(sw.pair) if v != bngsim_settings.DEFAULT]
        assert t["ratios"] == [[v, bngsim_settings.DEFAULT] for v in names]
    else:
        engine = {prefix: e for e, prefix in sweep_report.timed(sw)}
        assert t["ratios"] == [[engine[a], engine[b]] for a, b in sweep_report.ratios(sw)]
        assert t["ratios"][0] == [sw.pair if sw.kind != "nf" or sw.system != "nf_exact"
                                  else "nf_reject", sw.system]


def test_a_suite_timing_keeps_its_rule():
    from bench.capabilities import nf, ode, sens, ssa

    for mod in (ode, nf, sens, ssa):
        assert "ci_half_width" not in mod.TIMING_PROTOCOL


def _after_a_tick(value):
    """``value``, once ``time.perf_counter`` has moved on. A stub solve that returns at
    once can read zero seconds where that clock is coarse (41.7 ns on Apple silicon), and
    a timing record refuses a zero time, as it should: a real solve never takes none."""
    t0 = time.perf_counter()
    while time.perf_counter() == t0:
        pass
    return value


def test_a_sweep_timing_record_says_how_many_rounds_ran_and_why(monkeypatch, tmp_path):
    from types import SimpleNamespace

    from bench.capabilities import pair_sens

    t = np.linspace(0, 1, 6)
    X = np.stack([np.exp(-t), 1 - np.exp(-t)], axis=1)
    S = np.zeros((6, 2, 1))
    prep = {"format": "bngl", "info": {}, "proto": {"atol": 1e-12}, "params": ["k"],
            "species": ["A", "B"], "grid": t}

    class Engine:
        def run(self):
            return _after_a_tick("raw")

        def tensors(self, raw):
            return S, X

        def trajectory(self, raw):
            return X

        def config(self):
            return {}

    monkeypatch.setattr(pair_sens, "prepare", lambda p, ctx: prep)
    monkeypatch.setattr(pair_sens, "_bngsim", lambda prep, method="staggered": Engine())
    monkeypatch.setattr(pair_sens, "_amici", lambda prep, w: Engine())
    monkeypatch.setattr(pair_sens, "_AmiciPlain",
                        lambda am: SimpleNamespace(run=lambda: _after_a_tick(X)))
    sw = sweeps.SWEEPS["amici-sens-net"]
    # The rule a job carries, with an interval no timing can miss: it stops at round 5.
    timing = {**sweeps.timing_protocol(sw, pair_sens.TIMING_PROTOCOL), "ci_half_width": 1e9}
    job = SimpleNamespace(kind="timing", requires=None, definition={"timing": timing})
    rec = pair_sens.run_timing(job, None, {"workdir": str(tmp_path)}, sw)
    reps = rec["measurements"]["repetitions"]
    assert reps["rounds"] == 5
    assert reps["stop"]["reason"] == "ci_half_width" and reps["stop"]["rounds"] == 5
    assert set(reps["stop"]["ratios"]) == {"amici/bngsim", "amici_ode/bngsim_ode"}
    assert all(len(e["seconds"]) == 5 for e in reps["engines"].values())


def test_a_row_says_how_many_rounds_its_timing_ran_and_why_it_stopped(tmp_path):
    from bench import settings_report, sweep_report

    sw = sweeps.SWEEPS["rr-sbml"]
    root = _corpus(tmp_path, "biomodels", [_sbml_entry(1)])
    probs, js = sweeps.jobs(sw, root)
    c, t = js
    by_id = {j.id: j for j in js}
    results, fps = tmp_path / "r", _fps()
    _write(results, c, "PASS", fps)
    m = _timing_record({"bngsim": 0.5, "roadrunner": 1.0})
    m["repetitions"] = {"rounds": 3, "stop": {"reason": "ci_half_width", "rounds": 3}}
    _write(results, t, "PASS", fps, measurements=m)
    r = sweep_report.row(sw, c, t, results, fps, by_id, probs[0])
    assert (r["timing_rounds"], r["timing_stop"]) == (3, "ci_half_width")
    assert {"timing_rounds", "timing_stop"} <= set(sweep_report.columns(sw))
    assert "timing_rounds" not in sweep_report.UNPUBLISHED  # published, as the suites' rounds
    # A record from before the early stop gives its rounds and no stop; none shown, neither.
    m["repetitions"] = {"rounds": 20}
    _write(results, t, "PASS", fps, measurements=m)
    r = sweep_report.row(sw, c, t, results, fps, by_id, probs[0])
    assert (r["timing_rounds"], r["timing_stop"]) == (20, None)
    _write(results, c, "DIFF", fps)
    r = sweep_report.row(sw, c, t, results, fps, by_id, probs[0])
    assert (r["timing_rounds"], r["timing_stop"]) == (None, None)
    assert {"timing_rounds", "timing_stop"} <= set(
        settings_report.columns(sweeps.SWEEPS["settings-ode-sbml"]))
