"""BNGsim vs BioNetGen 3 sweeps: the ``.net`` pair, the SBML pair through the
network derived for run_network, BNG3's version in the jobs, and its timing unit
(an in-process engine that re-reads the ``.net`` every run, not run_network's
fresh process)."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from bench import sweeps
from bench.capabilities import ode, pair_ode


def _corpus(tmp_path: Path, name: str, models: list[dict]) -> Path:
    root = tmp_path / "sweeps"
    (root / "corpora").mkdir(parents=True, exist_ok=True)
    (root / "corpora" / f"{name}.json").write_text(json.dumps(
        {"corpus": name, "schema": 1, "models": models, "excluded": []}),
        encoding="utf-8")
    return root


def _bngl_entry(i: int = 1, **protocol) -> dict:
    return {"id": f"m{i}", "model": f"fast/m{i}.bngl",
            "source": {"repo": "lanl/bngsim", "commit": "a" * 40,
                       "path": f"m{i}.bngl", "sha256": f"{i:064x}", "format": "bngl"},
            "class": "example",
            "protocol": {"netgen": "generate_network()", "t_start": 0.0, "t_end": 1.0,
                         "n_steps": 10, **protocol},
            "size": {"species": 3, "reactions": 4}}


def _sbml_entry(i: int = 1) -> dict:
    return {"id": f"m{i}", "model": f"BIOMD{i:010d}",
            "source": {"repo": "sys-bio/temp-biomodels", "commit": "a" * 40,
                       "path": f"m{i}.xml", "sha256": f"{i:064x}", "format": "sbml"},
            "class": "peer_reviewed",
            "protocol": {"t_start": 0.0, "t_end": 1.0, "n_steps": 10},
            "size": {"species": 3, "reactions": 4}}


def test_bng3_sweeps_cover_net_and_sbml_but_not_antimony():
    net = sweeps.SWEEPS["bngsim-bng3-net"]
    sbml = sweeps.SWEEPS["bngsim-bng3-sbml"]
    assert (net.corpus, net.kind, net.pair) == ("bngl-ode", "ode", "bng3")
    assert (sbml.corpus, sbml.kind, sbml.pair) == ("biomodels", "ode", "bng3")
    assert net.arbiters == sbml.arbiters == ("roadrunner", "copasi")
    # BNG3 reads a .net, directly or derived from SBML; it reads no Antimony.
    assert not [s for s in sweeps.SWEEPS.values()
                if s.pair == "bng3" and s.corpus == "ssys"]
    assert "bng3" not in ode.ANTIMONY_REFERENCE_ENGINES
    # The core ODE suites already include BNG3 as an alternate simulator.
    assert "bng3" in ode.engines_id().split("-")


def test_bng3_jobs_name_the_engine_and_key_its_version(monkeypatch, tmp_path):
    monkeypatch.setattr(pair_ode.env, "bng3_identity", lambda: {"version": "3.0.0a1"})
    for name, corpus, entry, want in (
        ("bngsim-bng3-net", "bngl-ode", _bngl_entry(),
         "bngsim-bng3-net/m1/bngsim-vs-bng3/auto/correctness"),
        ("bngsim-bng3-sbml", "biomodels", _sbml_entry(),
         "bngsim-bng3-sbml/m1/bngsim-vs-bng3/auto/correctness"),
    ):
        _, (c, t) = sweeps.jobs(sweeps.SWEEPS[name],
                                _corpus(tmp_path / name, corpus, [entry]))
        assert c.id == want
        assert c.definition["reference_versions"] == {"bng3": "3.0.0a1"}
        assert c.definition["arbitration"]["arbiters"] == ["roadrunner", "copasi"]
        # BNG3 reads the network again in-process; only run_network is a fresh
        # subprocess whose timed unit needs its own definition key.
        assert "timed_unit" not in t.definition
        assert t.requires == c.id and t.requires_outcomes == ("PASS",)


def test_bng3_sbml_derivation_is_run_before_engines_and_only_bng3_is_reported(
        monkeypatch, tmp_path):
    calls = []

    def derive(prep, workdir, budget, timeout):
        calls.append((budget, timeout))
        return {"applicable": False, "reason": "no faithful BNGL form: refused", "info": {}}

    monkeypatch.setattr(ode, "_derive_isolated", derive)
    prep = {"format": "sbml", "proto": {"t_start": 0.0, "t_end": 1.0, "n_steps": 2,
                                         "rtol": 1e-9, "atol": 1e-12}, "info": {}}
    got = pair_ode._derived_not_applicable(
        prep, {"workdir": str(tmp_path), "engine_budget_seconds": 30,
               "subprocess_timeout": 60}, sweeps.SWEEPS["bngsim-bng3-sbml"])
    assert got == {"bng3": "no faithful BNGL form: refused"}
    assert calls == [(30.0, 30.0)]
    assert prep["info"]["derived_network"] == {}
    # A .net pair needs no derivation.
    assert pair_ode._derived_not_applicable(
        {"format": "bngl", "info": {}}, {"workdir": str(tmp_path)},
        sweeps.SWEEPS["bngsim-bng3-net"]) == {}


def test_bng3_sbml_not_applicable_is_not_a_reference_failure(monkeypatch, tmp_path):
    prep = {"format": "sbml", "info": {},
            "proto": {"t_start": 0.0, "t_end": 1.0, "n_steps": 2,
                      "rtol": 1e-9, "atol": 1e-12}}
    monkeypatch.setattr(pair_ode, "prepare", lambda problem, ctx: prep)
    monkeypatch.setattr(pair_ode, "_derived_not_applicable",
                        lambda prep, ctx, sweep: {"bng3": "no faithful BNGL form"})
    monkeypatch.setattr(ode, "_cold_bngsim",
                        lambda prep: (lambda stage: (np.ones((3, 1)), {})))

    def no_reference(*args, **kwargs):
        raise AssertionError("BNG3 must not run where it does not apply")

    monkeypatch.setattr(ode, "_cold_reference", no_reference)
    monkeypatch.setattr(pair_ode, "run_isolated",
                        lambda fn, budget, workdir: {**dict(zip(
                            ("trajectory", "config"), fn(lambda stage: None))),
                            "seconds": 0.0})
    rec = pair_ode.run_correctness(
        SimpleNamespace(kind="correctness"), None,
        {"workdir": str(tmp_path), "subprocess_timeout": 60,
         "engine_budget_seconds": 30},
        sweeps.SWEEPS["bngsim-bng3-sbml"])
    assert rec["outcome"] == "NOT_APPLICABLE"
    assert rec["not_applicable"] == {"bng3": "no faithful BNGL form"}
    assert "bng3_error" not in rec and "verdicts" not in rec
    assert rec["measurements"]["bngsim"] == {}


def test_a_bng3_sbml_disagreement_stays_a_diff_and_is_only_left_out_of_timing(
        monkeypatch, tmp_path):
    """Every pairwise sweep's agreement subset is for timing; a disagreement is
    still a correctness finding, never relabelled NOT_APPLICABLE."""
    prep = {"format": "sbml", "info": {},
            "proto": {"t_start": 0.0, "t_end": 1.0, "n_steps": 2,
                      "rtol": 1e-9, "atol": 1e-12}}
    monkeypatch.setattr(pair_ode, "prepare", lambda problem, ctx: prep)
    monkeypatch.setattr(pair_ode, "_derived_not_applicable", lambda *a: {})
    monkeypatch.setattr(ode, "_cold_bngsim",
                        lambda prep: (lambda stage: (np.ones((3, 1)), {})))
    monkeypatch.setattr(ode, "_cold_reference",
                        lambda name, prep, out, timeout: (
                            lambda stage: (np.full((3, 1), 2.0), {})))
    monkeypatch.setattr(pair_ode, "run_isolated",
                        lambda fn, budget, workdir: {**dict(zip(
                            ("trajectory", "config"), fn(lambda stage: None))),
                            "seconds": 0.0})
    rec = pair_ode.run_correctness(
        SimpleNamespace(kind="correctness"), None,
        {"workdir": str(tmp_path), "subprocess_timeout": 60,
         "engine_budget_seconds": 30},
        sweeps.SWEEPS["bngsim-bng3-sbml"])
    assert rec["outcome"] == "DIFF"
    assert not rec["verdicts"]["bng3"]["passed"]
    assert "not_applicable" not in rec
    assert "agreement_subset" not in rec


class _Bng3Like:
    """The part of Bng3ODE's interface that decides its timing unit."""

    def launch(self):
        return Path("bng3.cdat")

    def run(self):
        return np.ones((3, 1))

    warm = run

    @staticmethod
    def trajectory(values):
        return np.asarray(values)


class _Fresh:
    def launch(self):
        return Path("run_network.cdat")

    @staticmethod
    def read(path):
        return np.ones((3, 1))

    def warm(self):
        raise AssertionError("a fresh-process engine is timed on launch, not warm")

    @staticmethod
    def trajectory(values):
        return np.asarray(values)


def test_bng3_is_timed_on_its_in_process_warm_run_not_its_launch_helper():
    run, capture = pair_ode.timed_unit(_Bng3Like())
    assert run().shape == (3, 1)
    assert capture(run()).shape == (3, 1)
    # run_network keeps its launch-only timed unit.
    run, capture = pair_ode.timed_unit(_Fresh())
    assert run() == Path("run_network.cdat")
    assert capture(run()).shape == (3, 1)