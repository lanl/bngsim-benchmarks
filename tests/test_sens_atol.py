"""BNGsim's atol in the sensitivity runs (sens 4): a plain float, bngsim's per-species
ceiling, on the ``.net`` as on the PEtab path, in the core suites and in the sweeps that
use those engines; sens_shard alone holds it exactly, on every one of its solves. Every
record made when those runs held it exactly is stale, and not merely re-scorable."""

from __future__ import annotations

import dataclasses
import sys
import types

import numpy as np
import pytest

from bench import rescore, results, specs, sweeps
from bench.capabilities import sens, sens_shard
from bench.jobs import CORRECTNESS, TIMING

PROTO = {"t_end": 10.0, "n_steps": 4, "rtol": 1e-8, "atol": 1e-10}


class _Exact(float):
    """Stands in for bngsim.ExactAtol: a float the test can tell apart from one."""


class _Model:
    species_names = ["A()", "B()"]

    def set_param(self, name, value):
        pass

    def reset(self):
        pass


class _Sim:
    codegen_backend, codegen_cache_hit, jacobian_strategy = "cc", False, "analytic"
    has_analytic_sens_rhs, sens_rhs_decline_reason = True, None

    def __init__(self, model, method, **kw):
        self.params, self.calls = list(kw.get("sensitivity_params") or []), []

    def run(self, **kw):
        self.calls.append(kw)
        n = kw["n_points"]
        return types.SimpleNamespace(
            species=np.ones((n, 2)), sensitivities=np.zeros((n, 2, len(self.params))),
            sensitivity_params=self.params, solver_stats={"n_steps": 3})


@pytest.fixture
def fake_bngsim(monkeypatch):
    mod = types.ModuleType("bngsim")
    mod.Model = types.SimpleNamespace(from_net=lambda path: _Model())
    mod.Simulator, mod.ExactAtol = _Sim, _Exact
    monkeypatch.setitem(sys.modules, "bngsim", mod)
    return mod


def _prep(tmp_path):
    return {"net": tmp_path / "m.net", "proto": PROTO, "params": ["k1"],
            "schedule": sens._plain_schedule(PROTO)}


@pytest.mark.parametrize("engine", ["sens", "plain"])
def test_bngsim_takes_atol_as_its_own_per_species_float_on_the_net(fake_bngsim, tmp_path,
                                                                   engine):
    # ExactAtol(1e-12) let BNGsim miss a 1.4e-9 species of BIOMD0000000362 by 1% of its
    # peak in the amici-sens-sbml sweep; bngsim's float did not.
    p = _prep(tmp_path)
    eng = (sens.BngsimSens(p["net"], PROTO, p["params"]) if engine == "sens"
           else sens.BngsimPlain(p["net"], PROTO))
    eng.run()
    assert [(type(c["atol"]), c["atol"]) for c in eng.sim.calls] == [(float, 1e-10)]
    assert eng.config()["atol"] == sens.ATOL_FLOAT == "float (per-species ceiling)"


def test_sens_shard_holds_atol_exactly_on_its_serial_plain_and_sharded_solves(fake_bngsim,
                                                                              tmp_path):
    # So the shards and the solves they are judged and timed against share a tolerance.
    p = _prep(tmp_path)
    serial, _ = sens_shard._serial(p)
    base, _ = sens_shard._base(p)
    for eng in (serial, base):
        assert [type(c["atol"]) for c in eng.sim.calls] == [_Exact]
        assert eng.config()["atol"] == sens.ATOL_EXACT
    shard = sens_shard.ShardedSens(p["net"], PROTO, p["params"], chunk_size=1, n_workers=1)
    assert type(shard.atol) is _Exact and shard.atol == 1e-10


# --------------------------------------------------------------------------- #
# What goes stale
# --------------------------------------------------------------------------- #
FP = {"bngsim": {"version": "0.21.0", "build_commit": "abc"},
      "harness": {"bench": "0.1.0", "parity_core": {"commit": "c"}}}
# The definitions' harness, as the bngsim 0.21.0 records carry it.
OLD_HARNESS = {"sens-net": "sens/{engines}/3", "sens-sbml": "sens/{engines}/3",
               "amici-sens": "pair_sens/3/sens/3",
               "settings-sens": "bngsim_settings/2/pair_sens/3"}


def _core_jobs(spec_data, write_spec):
    net = dict(spec_data, capabilities=["sens"], protocol={"sens": {
        "netgen": "generate_network({overwrite=>1})", "t_end": 10, "n_steps": 20,
        "rtol": 1e-8, "atol": 1e-8, "parameters": "rate_constants"}})
    sbml = dict(spec_data, id="toy_petab", layer="core", capabilities=["sens"],
                source=dict(spec_data["source"], path="Benchmark-Models/T/model.xml",
                            format="sbml"),
                petab={role: {"path": f"Benchmark-Models/T/{role}.tsv", "sha256": "c" * 64}
                       for role in ("conditions", "measurements", "observables",
                                    "parameters")},
                verification={"kind": "author_file", "evidence": "the PEtab collection"},
                protocol={"sens": {"rtol": 1e-8, "atol": 1e-10, "parameters": ["k1", "k2"],
                                   "llh_reference": -1.5}},
                size={"species": 3, "reactions": 2, "conditions": 3})
    return {"sens-net": sens.jobs(specs.load(write_spec(net))),
            "sens-sbml": sens.jobs(specs.load(write_spec(sbml)))}


def _sweep_jobs(tmp_path, monkeypatch):
    from bench.capabilities import bngsim_settings
    from test_sweeps import _ant_entry, _corpus, _sbml_entry
    from test_sweeps_bng import _bngl_entry

    monkeypatch.setattr(bngsim_settings, "klu_ordering_option", lambda: None)
    roots = {"biomodels": _corpus(tmp_path / "s", "biomodels", [_sbml_entry(1)]),
             "ssys": _corpus(tmp_path / "a", "ssys", [_ant_entry("test_models1/m01.ant")]),
             "bngl-ode": _corpus(tmp_path / "b", "bngl-ode",
                                 [_bngl_entry(1, t_start=0.0, t_end=1.0, n_steps=10)])}
    return {name: sweeps.jobs(sw, roots[sw.corpus])[1] for name, sw in sweeps.SWEEPS.items()
            if sw.corpus in roots}


def _stale_for_more_than_scoring(tmp_path, job, harness):
    """Whether a record made under ``harness`` is stale for ``job``, and not re-scorable
    even by a capability that re-scores (the change is outside the scoring parts)."""
    old = dataclasses.replace(job, definition={**job.definition, "harness": harness})
    results.write_result(tmp_path, old, {"key": results.freshness_key(old, FP),
                                         "key_parts": results.key_parts(old, FP),
                                         "outcome": "PASS"})
    fps = {CORRECTNESS: FP, TIMING: FP}
    st = results.status(job, tmp_path, fps, {job.id: job})
    scoring_only = (rescore._without_scoring(results.key_parts(old, FP))
                    == rescore._without_scoring(results.key_parts(job, FP)))
    return (st.state == "stale" and "job definition" in st.reason and not scoring_only
            and rescore.rescore_one(job, tmp_path, FP).state == "not-rescorable")


def test_every_sensitivity_record_made_with_exact_atol_is_stale(spec_data, write_spec,
                                                                tmp_path, monkeypatch):
    core = _core_jobs(spec_data, write_spec)
    swept = _sweep_jobs(tmp_path, monkeypatch)
    assert sens.HARNESS_VERSION == "4"
    checked = []
    for suite, js in core.items():
        for j in js:
            assert j.definition["harness"].endswith("/4"), j.id
            old = OLD_HARNESS[suite].format(engines=j.engines)
            if j.kind == CORRECTNESS:
                assert _stale_for_more_than_scoring(tmp_path / suite, j, old), j.id
            assert (results.freshness_key(dataclasses.replace(
                j, definition={**j.definition, "harness": old}), FP)
                != results.freshness_key(j, FP)), j.id
            checked.append(j.id)
    for name, js in swept.items():
        if sweeps.SWEEPS[name].solve != "sens":
            continue
        family = "settings-sens" if name.startswith("settings-") else "amici-sens"
        for j in js:
            assert j.definition["harness"].endswith(f"/sens/{sens.HARNESS_VERSION}"), j.id
            if j.kind == CORRECTNESS:
                assert _stale_for_more_than_scoring(tmp_path / name, j,
                                                    OLD_HARNESS[family]), j.id
            checked.append(j.id)
    assert {c.split("/")[0] for c in checked} == {
        "sens", "amici-sens-sbml", "amici-sens-net", "amici-sens-antimony",
        "settings-sens-sbml", "settings-sens-net"}


def test_the_ode_settings_sweeps_are_keyed_by_the_ode_engines(tmp_path, monkeypatch):
    # Their variants run ode's BNGsim engines, so ode's version is in their key, and not
    # sens's (#314). Without it a change to those engines left their records current.
    from bench.capabilities import bngsim_settings, ode, pair_ode

    names = ("settings-ode-sbml", "settings-ode-net")
    before = _sweep_jobs(tmp_path / "a", monkeypatch)
    for name in names:
        assert {j.definition["harness"] for j in before[name]} == {
            f"bngsim_settings/{bngsim_settings.HARNESS_VERSION}/pair_ode/"
            f"{pair_ode.HARNESS_VERSION}/ode/{ode.HARNESS_VERSION}"}
    monkeypatch.setattr(ode, "HARNESS_VERSION", ode.HARNESS_VERSION + "-changed")
    after = _sweep_jobs(tmp_path / "b", monkeypatch)
    for name in names:
        for old, new in zip(before[name], after[name], strict=True):
            assert old.id == new.id
            assert results.freshness_key(old, FP) != results.freshness_key(new, FP), old.id
