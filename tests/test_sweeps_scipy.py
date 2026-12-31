"""BNGsim vs SciPy sweeps: SciPy's LSODA on the network's equations written in NumPy,
and on BNGsim's own; what each engine records, what it refuses, and that neither is
part of a suite."""

from __future__ import annotations

import json
import re
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from bench import attribution, env, numpy_rhs, publish, staleness, sweeps
from bench.capabilities import ode, pair_ode, scipy_ode

PROTO = {"t_start": 0.0, "t_end": 4.0, "n_steps": 8, "rtol": 1e-9, "atol": 1e-12}
# A -> B at 0.5, from 10: A(t) = 10 exp(-t/2).
DECAY = """begin parameters
    1 k 0.5
end parameters
begin species
    1 A() 10
    2 B() 0
end species
begin reactions
    1 1 2 k
end reactions
begin groups
    1 Atot 1
end groups
"""


def _corpus(tmp_path: Path) -> Path:
    root = tmp_path / "sweeps"
    (root / "corpora").mkdir(parents=True, exist_ok=True)
    model = {"id": "m1", "model": "fast/m1.bngl",
             "source": {"repo": "lanl/bngsim", "commit": "a" * 40, "path": "m1.bngl",
                        "sha256": f"{1:064x}", "format": "bngl"},
             "class": "example",
             "protocol": {"netgen": "generate_network()", "t_start": 0.0, "t_end": 1.0,
                          "n_steps": 10},
             "size": {"species": 3, "reactions": 4}}
    (root / "corpora" / "bngl-ode.json").write_text(json.dumps(
        {"corpus": "bngl-ode", "schema": 1, "models": [model], "excluded": []}),
        encoding="utf-8")
    return root


def _engine(name: str, tmp_path: Path, text: str = DECAY, **proto):
    net = tmp_path / "m.net"
    net.write_text(text, encoding="utf-8")
    prep = {"net": net, "proto": {**PROTO, **proto}}
    return ode._build_reference(name, prep, sparse=False, out_prefix=tmp_path / "o", timeout=60)


def test_the_scipy_sweeps_are_one_off_studies_on_the_bngl_corpus():
    numpy_, own = sweeps.SWEEPS["scipy-net"], sweeps.SWEEPS["scipy-bngsim-rhs-net"]
    assert (numpy_.pair, own.pair) == ("scipy", "scipy_bngsim_rhs")
    for sw in (numpy_, own):
        assert (sw.corpus, sw.kind, sw.once) == ("bngl-ode", "ode", True)
        assert sw.arbiters == ("run_network", "copasi")
        assert sw.name not in sweeps.release_names()


def test_scipy_is_in_no_suite():
    """The suites' engine names are every ODE suite job's id: SciPy there would rerun
    them all."""
    assert set(ode.pair_engines()) == {"scipy", "scipy_bngsim_rhs"}
    assert not set(ode.pair_engines()) & {*ode.REFERENCE_ENGINES, *ode.SBML_REFERENCE_ENGINES,
                                          *ode.ANTIMONY_REFERENCE_ENGINES}
    assert ode.engines_id() == ("bngsim-vs-run_network-roadrunner-copasi-amici-bng3-"
                                "catalyst-catalyst_fbdf")


def test_scipy_jobs_key_scipys_version_and_the_equations_the_harness_writes(
        monkeypatch, tmp_path):
    monkeypatch.setattr(pair_ode.env, "scipy_identity", lambda: {"version": "2.0.0"})
    root = _corpus(tmp_path)
    for name, pair in (("scipy-net", "scipy"), ("scipy-bngsim-rhs-net", "scipy_bngsim_rhs")):
        _, (c, t) = sweeps.jobs(sweeps.SWEEPS[name], root)
        assert c.id == f"{name}/m1/bngsim-vs-{pair}/auto/correctness"
        assert t.requires == c.id and t.requires_outcomes == ("PASS",)
        for job in (c, t):
            # Both engines are one SciPy, so one version.
            assert job.definition["reference_versions"] == {"scipy": "2.0.0"}
            assert job.definition.get("numpy_rhs") == (
                numpy_rhs.VERSION if pair == "scipy" else None)
        assert "timed_unit" not in t.definition
    # No other sweep's jobs name the equations.
    _, (c, _) = sweeps.jobs(sweeps.SWEEPS["bngsim-run_network"], root)
    assert "numpy_rhs" not in c.definition


def test_the_environment_pins_an_exact_scipy_and_records_the_installed_one():
    root = Path(__file__).resolve().parents[1]
    pinned = staleness.pins(root)["scipy"]
    assert re.fullmatch(r"\d+\.\d+\.\d+(rc\d+)?", pinned)
    assert env.scipy_identity()["version"] == pinned
    assert env.environment()["scipy"] == env.scipy_identity()


@pytest.mark.parametrize("engine", ["scipy", "scipy_bngsim_rhs"])
def test_both_engines_are_scipy_to_a_reader(engine):
    rec = {"job_id": f"scipy-net/m1/bngsim-vs-{engine}/auto/timing",
           "environment": {"scipy": {"version": "2.0.0"}}}
    assert attribution.family(engine) == "scipy"
    assert attribution.engine_version(rec, engine) == "2.0.0"
    assert attribution.label(engine, "2.0.0") == "SciPy 2.0.0"
    assert publish._used_engines(rec) == {"scipy": "2.0.0"}


@pytest.mark.parametrize("engine", ["scipy", "scipy_bngsim_rhs"])
def test_an_engine_solves_a_decay_at_the_protocols_times(engine, tmp_path):
    e = _engine(engine, tmp_path)
    t = np.linspace(0, 4, 9)
    want = np.column_stack([10 * np.exp(-t / 2), 10 * (1 - np.exp(-t / 2))])
    first, second = e.trajectory(e.run()), e.trajectory(e.warm())
    np.testing.assert_allclose(first, want, atol=2e-7)
    np.testing.assert_array_equal(first, second)  # a warm solve starts where the first did
    assert pair_ode.timed_unit(e)[0] == e.warm
    config = e.config()
    assert config["integrator"].startswith("LSODA")
    assert config["version"] == env.scipy_identity()["version"]
    assert config["load_seconds"] > 0
    assert config["solver_stats"]["n_rhs_evals"] > 0 and config["solver_stats"]["solves"] == 1
    assert "sedml_settings" not in config


def test_each_engine_says_whose_equations_and_jacobian_it_used(tmp_path):
    numpy_, own = _engine("scipy", tmp_path), _engine("scipy_bngsim_rhs", tmp_path)
    numpy_.run(), own.run()
    a, b = numpy_.config(), own.config()
    assert "NumPy" in a["input"] and "BNGsim" in b["input"]
    assert a["equations"]["version"] == numpy_rhs.VERSION and "equations" not in b
    assert "finite differences" in a["jacobian"] and b["jacobian"] == "BNGsim's (analytical)"
    # solve_ivp returns one of LSODA's counters; odeint all three.
    assert set(a["solver_stats"]) == {"n_rhs_evals", "solves"}
    assert {"n_steps", "n_rhs_evals", "n_jac_evals"} <= set(b["solver_stats"])


@pytest.mark.parametrize("engine", ["scipy", "scipy_bngsim_rhs"])
def test_a_capped_step_is_capped(engine, tmp_path):
    """The capped-step check of a DIFF runs both sides with a max_step."""
    assert "scipy" not in pair_ode.CANNOT_CAP_STEP
    free, capped = _engine(engine, tmp_path), _engine(engine, tmp_path, max_step=0.004)
    free.run(), capped.run()
    # 4 time units at 0.004 is at least 1000 steps, each at least one evaluation.
    assert free.counters["n_rhs_evals"] < 1000 <= capped.counters["n_rhs_evals"]
    assert capped.config()["sedml_settings"]["max_step"]["value"] == 0.004


def test_a_long_interval_does_not_stop_odeint_at_its_default_500_steps(tmp_path):
    text = DECAY.replace("begin parameters\n    1 k 0.5\nend parameters",
                         "begin functions\n    1 k() 0.5*(1+sin(50*time()))\nend functions")
    e = _engine("scipy_bngsim_rhs", tmp_path, text, n_steps=1)
    e.trajectory(e.run())
    assert e.counters["n_steps"] > 500


def test_a_solve_scipy_calls_a_success_is_refused_where_its_states_are_not_finite():
    states = np.ones((5, 2))
    np.testing.assert_array_equal(scipy_ode._SciPy.trajectory(states), states)
    states[3, 1] = np.nan
    with pytest.raises(RuntimeError, match="not finite from output time 4 of 5"):
        scipy_ode._SciPy.trajectory(states)


def test_a_solve_scipy_calls_a_failure_is_one(tmp_path):
    e = _engine("scipy_bngsim_rhs", tmp_path, max_steps=1)
    with pytest.warns(Warning, match="Excess work"), \
            pytest.raises(RuntimeError, match="odeint failed: Excess work"):
        e.run()


def test_a_network_the_harness_does_not_write_is_not_applicable(monkeypatch, tmp_path):
    net = tmp_path / "m.net"
    net.write_text(DECAY.replace("1 1 2 k", "1 1 2 Sat k k"), encoding="utf-8")
    prep = {"net": net, "info": {}, "proto": PROTO, "species_names": ["A()", "B()"]}
    ctx = {"workdir": str(tmp_path), "subprocess_timeout": 60, "engine_budget_seconds": 30}
    sweep = sweeps.SWEEPS["scipy-net"]
    why = pair_ode._not_applicable(prep, ctx, sweep)
    assert list(why) == ["scipy"] and "Sat rate law" in why["scipy"]
    # SciPy on BNGsim's equations needs none of the harness's.
    assert pair_ode._not_applicable(prep, ctx, sweeps.SWEEPS["scipy-bngsim-rhs-net"]) == {}

    monkeypatch.setattr(pair_ode, "prepare", lambda problem, ctx: prep)
    monkeypatch.setattr(ode, "_cold_bngsim",
                        lambda prep: (lambda stage: (np.ones((9, 2)), {})))
    monkeypatch.setattr(pair_ode, "run_isolated",
                        lambda fn, budget, workdir: {**dict(zip(
                            ("trajectory", "config"), fn(lambda stage: None))),
                            "seconds": 0.0})

    def no_reference(*args, **kwargs):
        raise AssertionError("SciPy must not run where it does not apply")

    monkeypatch.setattr(ode, "_cold_reference", no_reference)
    rec = pair_ode.run_correctness(SimpleNamespace(kind="correctness"), None, ctx, sweep)
    assert rec["outcome"] == "NOT_APPLICABLE" and rec["not_applicable"] == why
    assert "scipy_error" not in rec and "verdicts" not in rec
