"""The Antimony sweeps (rr-antimony, amici-sens-antimony, structure-ssys) and their corpus,
the Antimony test models of lanl/ssys (docs/sweeps.md)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

from bench import sweeps
from bench.capabilities import pair_ode, pair_sens

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
import build_ssys_corpus as ssys  # noqa: E402

PIN = "138ca971485ff0fb24b805f25c1ee52bdb079cb3"


def _corpus(tmp_path: Path, models: list[dict]) -> Path:
    root = tmp_path / "sweeps"
    (root / "corpora").mkdir(parents=True, exist_ok=True)
    (root / "corpora" / "ssys.json").write_text(json.dumps(
        {"corpus": "ssys", "schema": 1, "models": models, "excluded": []}), encoding="utf-8")
    return root


def _entry(path: str = "test_models1/m01_exp_decay.ant", sha: str = "c" * 64) -> dict:
    return {"id": ssys.model_id(path), "model": path,
            "source": {"repo": "lanl/ssys", "commit": PIN, "path": path, "sha256": sha,
                       "format": "antimony"},
            "class": "test", "protocol": {"t_start": 0.0, "t_end": 20.0, "n_steps": 400},
            "size": {"species": 1, "reactions": 0}}


def test_the_committed_corpus_is_ssyss_117_test_models_pinned():
    doc = sweeps.load_corpus(REPO / "sweeps", "ssys")
    assert doc["built_from"] == {"repo": "lanl/ssys", "commit": PIN,
                                 "files": [f"{d}/*.ant" for d in ssys.DIRS]}
    assert doc["n_models"] == len(doc["models"]) == 117 and not doc["excluded"]
    for m in doc["models"]:
        src = m["source"]
        assert src["repo"] == "lanl/ssys" and src["commit"] == PIN and src["format"] == "antimony"
        assert src["path"].split("/")[0] in ssys.DIRS and src["path"].endswith(".ant")
        assert len(src["sha256"]) == 64 and m["class"] == "test" and m["license"] == "MIT"
        p = m["protocol"]
        assert set(p) == {"t_start", "t_end", "n_steps"} and p["t_end"] > p["t_start"]
        assert m["size"]["species"] >= 1
    by_dir = {d: sum(m["source"]["path"].startswith(d + "/") for m in doc["models"])
              for d in ssys.DIRS}
    assert by_dir == {"test_models1": 29, "test_models2": 28, "test_models3": 40,
                      "test_models4": 20}


def test_the_sim_line_gives_the_protocol_and_its_other_keys_are_not_applied():
    text = "model m()\n  x' = -x\n  x = 1\nend\n// @SIM T_START=0; T_END=20; N_STEPS =400 EPS_INIT=1e-6\n"
    sim = ssys.sim_metadata(text)
    assert sim == {"T_START": "0", "T_END": "20", "N_STEPS": "400", "EPS_INIT": "1e-6"}
    assert ssys.protocol(sim) == {"t_start": 0.0, "t_end": 20.0, "n_steps": 400}
    # ssys's own defaults for what the line leaves out; no end time is no protocol.
    assert ssys.protocol({"T_END": "5"}) == {"t_start": 0.0, "t_end": 5.0, "n_steps": 500}
    with pytest.raises(ValueError):
        ssys.protocol({"T_START": "0"})
    with pytest.raises(ValueError):
        ssys.protocol({"T_START": "3", "T_END": "3"})
    assert ssys.sim_metadata("model m()\nend\n") is None
    assert ssys.model_id("test_models2/S1987_D1_orbit_e0.1.ant") == \
        "ssys.test_models2.s1987_d1_orbit_e0.1"


def test_rate_rule_parameters_are_declared_species_and_nothing_else_changes():
    text = "model m()\n  k = 0.3\n  S = 10\n  S' = -k*S\nend\n// @SIM T_END=20\n"
    new, declared = pair_ode.declare_states(text)
    assert declared == ["S"]
    assert "  species S;\nend" in new and new.startswith(text[:text.index("end")])
    # Already species: the text as it is.
    same = "model m()\n  species S\n  S = 10\n  S' = -S\nend\n"
    assert pair_ode.declare_states(same) == (same, [])
    import libsbml

    model = libsbml.readSBMLFromString(pair_ode._antimony_sbml(new)).getModel()
    assert model.getSpecies("S") is not None and model.getParameter("S") is None
    assert model.getNumRules() == 1 and model.getRule(0).isRate()


def test_antimony_sweeps_jobs_are_their_own_and_carry_the_preparation(tmp_path):
    root = _corpus(tmp_path, [_entry()])
    _, rr = sweeps.jobs(sweeps.SWEEPS["rr-antimony"], root)
    _, am = sweeps.jobs(sweeps.SWEEPS["amici-sens-antimony"], root)
    _, st = sweeps.jobs(sweeps.SWEEPS["structure-ssys"], root)
    assert [j.id for j in rr] == [
        "rr-antimony/ssys.test_models1.m01_exp_decay/bngsim-vs-roadrunner/auto/correctness",
        "rr-antimony/ssys.test_models1.m01_exp_decay/bngsim-vs-roadrunner/auto/timing"]
    assert am[0].id == \
        "amici-sens-antimony/ssys.test_models1.m01_exp_decay/bngsim-vs-amici/auto/correctness"
    assert st[0].id == sweeps.structure_job_id("ssys", "ssys.test_models1.m01_exp_decay")
    for j in (rr[0], am[0]):
        inp = j.definition["input"]
        assert inp["format"] == "antimony" and inp["prep"] == pair_ode.ANTIMONY_PREP_VERSION
    assert rr[0].definition["protocol"]["output_start"] == 0.0
    assert rr[0].definition["protocol"]["rtol"] == sweeps.ODE_TOLERANCES["rtol"]
    assert am[0].definition["setting"]["parameter_rule"] == pair_sens.PARAMETER_RULE_VERSION["sbml"]
    assert am[0].definition["protocol"]["parameters"]["rule"] == "every_parameter"
    assert sweeps.SWEEPS["rr-antimony"].arbiters == ("amici", "copasi")
    assert sweeps.SWEEPS["amici-sens-antimony"].arbiters == ("roadrunner", "copasi",
                                                             "fd_roadrunner")
    assert "rr-antimony" in sweeps.PAIRWISE and "structure-ssys" in sweeps.STRUCTURE


def test_the_antimony_preparation_hands_every_engine_the_declared_text(tmp_path):
    text = ("model m()\n  k = 0.3\n  S = 10\n  S' = -k*S\n  species A\n  A = 2\n  A' = -A\n"
            "end\n// @SIM T_START=0 T_END=20 N_STEPS=40\n")
    pinned = tmp_path / "m.ant"
    pinned.write_text(text, encoding="utf-8")
    import hashlib

    from bench import fetch
    sha = hashlib.sha256(text.encode()).hexdigest()
    entry = _entry("test_models1/m.ant", sha)
    cache = tmp_path / "cache"
    dest = fetch.model_cache_path(entry["source"], cache)
    dest.parent.mkdir(parents=True)
    dest.write_bytes(pinned.read_bytes())
    prob = sweeps.problem(sweeps.SWEEPS["rr-antimony"], entry)
    work = tmp_path / "work"
    prep = pair_ode.prepare(prob, {"cache_dir": cache, "workdir": work})
    assert prep["format"] == "antimony" and prep["species_ids"] == ["S", "A"]
    a = prep["info"]["antimony"]
    assert a["declared_species"] == ["S"] and a["pinned_sha256"] == sha
    assert "species S;" in Path(prep["ant"]).read_text()
    # The sensitivity path: the same text for BNGsim, its SBML for AMICI; k reaches a
    # rate rule, so it is differentiated; the compared variables are both.
    sprob = sweeps.problem(sweeps.SWEEPS["amici-sens-antimony"], entry)
    sp = pair_sens.prepare(sprob, {"cache_dir": cache, "workdir": tmp_path / "work2"})
    assert sp["format"] == "sbml" and sp["files"]["ant"].suffix == ".ant"
    assert sp["states"] == ["S", "A"] and sp["params"] == ["k"]
    assert sp["info"]["antimony"]["declared_species"] == ["S"]


def test_antimony_rows_have_the_structure_columns(tmp_path):
    from bench import sweep_report

    sw = sweeps.SWEEPS["rr-antimony"]
    cols = sweep_report.columns(sw)
    assert "structure_jacobian_nnz" in cols and "structure_molecule_types" not in cols
    assert "other_presim_s" in cols and "ratio_other_over_bngsim" in cols
    sens_cols = sweep_report.columns(sweeps.SWEEPS["amici-sens-antimony"])
    assert "other_ode_solve_s" in sens_cols
