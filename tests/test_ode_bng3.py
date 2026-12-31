"""BioNetGen 3 (RuleWorld/BNG3) as a reference ODE engine: its place in the
registries, the BNGL actions that run it (only options BNG3 reads), its record, its
applicability on the SBML path, how it is timed, and, with BNG3 installed, its runs
of small networks with known solutions."""

from __future__ import annotations

import re
import types
from pathlib import Path

import numpy as np
import pytest

from bench import gather, publish
from bench.capabilities import _common, ode

# What BNG3's simulate action reads on its ODE path (ActionDispatch.cpp, v3.0.0a1). It
# ignores any other option without an error, so the actions may name no other.
BNG3_READS = {"method", "backend", "prefix", "t_start", "t_end", "n_steps", "sample_times",
              "atol", "rtol", "max_step"}


def _simulate_options(actions: str) -> dict[str, str]:
    call = next(ln.strip() for ln in actions.splitlines() if ln.strip().startswith("simulate("))
    return dict(re.findall(r"(\w+)=>(\[[^\]]*\]|\"[^\"]*\"|[^,}]+)", call))


def _actions(**over):
    settings = {"t_start": 0.0, "t_end": 600.0, "n_steps": 10, "rtol": 1e-8, "atol": 1e-8,
                **over}
    return ode.bng3_actions(Path("/work/model.net"), Path("/work/out/bng3"), **settings)


# --------------------------------------------------------------------------- #
# Registries
# --------------------------------------------------------------------------- #
def test_bng3_is_a_reference_on_the_net_and_sbml_paths_and_not_on_antimony():
    assert ode.REFERENCE_ENGINES["bng3"] is ode.Bng3ODE
    assert ode.SBML_REFERENCE_ENGINES["bng3"] is ode.Bng3SBML
    # It reads no Antimony; the cross-format check covers the .net.
    assert "bng3" not in ode.ANTIMONY_REFERENCE_ENGINES
    assert "bng3" in ode.engines_id().split("-")
    assert ode.Bng3ODE.INPUT == "net" and ode.Bng3SBML.INPUT == "derived"


# --------------------------------------------------------------------------- #
# The actions
# --------------------------------------------------------------------------- #
def test_the_actions_read_the_net_then_simulate_it_with_only_options_bng3_reads():
    text = _actions()
    lines = [ln.strip() for ln in text.splitlines()]
    assert lines[0] == "begin actions" and lines[-1] == "end actions"
    assert lines[1] == 'readFile({file=>"/work/model.net"})'
    opts = _simulate_options(text)
    assert set(opts) <= BNG3_READS, set(opts) - BNG3_READS
    assert opts["method"] == '"ode"'
    # Named, so BIONETGEN_FINITE_BACKEND can never select BNG3's BNGsim backend.
    assert opts["backend"] == '"native"'
    assert opts["prefix"] == '"/work/out/bng3"'
    assert float(opts["t_start"]) == 0.0 and float(opts["t_end"]) == 600.0
    assert int(opts["n_steps"]) == 10
    assert float(opts["atol"]) == 1e-8 and float(opts["rtol"]) == 1e-8
    assert "max_step" not in opts and "sample_times" not in opts


def test_sample_times_replace_the_equal_steps_and_a_step_cap_is_passed():
    opts = _simulate_options(_actions(t_start=5.0, t_end=None, n_steps=None,
                                      times=[5.0, 7.5, 30.0], max_step=1.0))
    assert "t_end" not in opts and "n_steps" not in opts
    assert [float(t) for t in opts["sample_times"].strip("[]").split(",")] == [5.0, 7.5, 30.0]
    assert float(opts["t_start"]) == 5.0 and float(opts["max_step"]) == 1.0


def test_a_path_bngl_cannot_quote_is_refused():
    with pytest.raises(RuntimeError, match="cannot quote"):
        ode.bng3_actions(Path('/work/a"b.net'), Path("/work/out"), t_start=0.0, t_end=1.0,
                         n_steps=1, rtol=1e-8, atol=1e-8)


# --------------------------------------------------------------------------- #
# The engine, with a stand-in for BNG3
# --------------------------------------------------------------------------- #
class _FakeBng3Model:
    """Executes like a loaded BNG3 model: writes ``<prefix>.cdat`` (or nothing)."""

    write = True

    def __init__(self, path):
        self.path = Path(path)
        self.runs = 0

    def execute(self):
        self.runs += 1
        prefix = re.search(r'prefix=>"([^"]+)"', self.path.read_text()).group(1)
        if self.write:
            Path(prefix + ".cdat").write_text(
                "#          time          S1          S2\n"
                " 0.0 100.0 0.0\n 300.0 50.0 50.0\n 600.0 25.0 75.0\n")


@pytest.fixture
def fake_bng3(monkeypatch):
    loaded = []

    def load(path):
        loaded.append(_FakeBng3Model(path))
        return loaded[-1]

    monkeypatch.setattr(ode.env, "import_bng3", lambda: types.SimpleNamespace(load=load))
    monkeypatch.setattr(ode.env, "bng3_version", lambda: "3.0.0a1")
    return loaded


PROTO = {"t_start": 0.0, "t_end": 600.0, "n_steps": 2, "rtol": 1e-8, "atol": 1e-8}


def test_the_engine_loads_its_actions_once_and_executes_them_every_run(fake_bng3, tmp_path):
    net = tmp_path / "net" / "model.net"
    net.parent.mkdir()
    net.write_text("begin species\nend species\n")
    engine = ode.Bng3ODE(net, PROTO, tmp_path / "work" / "bng3", sparse=True, timeout=60)
    first = engine.run()
    again = engine.warm()
    assert len(fake_bng3) == 1 and fake_bng3[0].runs == 2
    assert first.shape == (3, 2) and np.array_equal(first, again)
    assert np.array_equal(ode.Bng3ODE.trajectory(first)[:, 0], [100.0, 50.0, 25.0])
    # Dense whatever the model asks: the actions carry no solver choice.
    assert "sparse" not in _simulate_options(engine.engine.recorded)


def test_the_record_names_files_without_where_they_ran(fake_bng3, tmp_path):
    net = tmp_path / "model.net"
    net.write_text("")
    engine = ode.Bng3ODE(net, dict(PROTO, max_step=2.0), tmp_path / "bng3", sparse=False,
                         timeout=60)
    cfg = engine.config()
    assert str(tmp_path) not in str(cfg)
    assert 'readFile({file=>"model.net"})' in cfg["actions"]
    assert 'prefix=>"bng3"' in cfg["actions"]
    assert cfg["version"] == "3.0.0a1"
    assert cfg["integrator"].startswith("CVODE") and cfg["linear_solver"] == "dense"
    # A step cap is applied; BNG3's simulate action has no step count to apply.
    assert cfg["sedml_settings"]["max_step"]["applied"].startswith("simulate action max_step")


@pytest.mark.parametrize("n, want", [
    (499, "dense"),
    (500, "GMRES, no preconditioner (BNG3's choice from 500 species; dense if CVODE fails)"),
    (2000, "GMRES, no preconditioner (BNG3's choice from 500 species; dense if CVODE fails)"),
    (2001, "GMRES, no preconditioner (BNG3's choice from 500 species; no dense retry above 2,000)"),
])
def test_the_record_names_the_linear_solver_bng3_picks_by_size(n, want):
    # BNG3 3.0.0a1 is dense below 500 species and GMRES from 500, whatever the
    # actions say (no option makes it dense): the record must not call it dense.
    assert ode.bng3_linear_solver(n) == want


def test_a_large_networks_record_says_bng3_ran_gmres(fake_bng3, tmp_path):
    net = tmp_path / "model.net"
    net.write_text("begin species\n" + "".join(f"  {i} A{i}() 1\n" for i in range(1, 601))
                   + "end species\n")
    engine = ode.Bng3ODE(net, PROTO, tmp_path / "bng3", sparse=False, timeout=60)
    assert engine.engine.n_species == 600
    assert engine.config()["linear_solver"].startswith("GMRES")


def test_a_run_that_writes_no_output_fails_even_with_an_earlier_runs_output_present(
        fake_bng3, tmp_path):
    net = tmp_path / "model.net"
    net.write_text("")
    engine = ode.Bng3ODE(net, PROTO, tmp_path / "bng3", sparse=False, timeout=60)
    engine.run()
    fake_bng3[0].write = False
    with pytest.raises(RuntimeError, match="no .cdat"):
        engine.run()


# --------------------------------------------------------------------------- #
# Applicability on the SBML path: BNG3 reads the network derived for run_network
# --------------------------------------------------------------------------- #
def _sbml_prep(**proto):
    return {"format": "sbml", "proto": {"t_start": 0.0, "t_end": 1.0, "n_steps": 2,
                                        "rtol": 1e-8, "atol": 1e-8, **proto}, "info": {}}


def test_bng3_does_not_apply_where_no_faithful_network_can_be_derived(monkeypatch, tmp_path):
    monkeypatch.setattr(ode, "_derive_isolated", lambda prep, workdir, budget, timeout: {
        "applicable": False, "reason": "no faithful BNGL form: refused", "info": {}})
    got = ode._not_applicable(_sbml_prep(), tmp_path, 30.0, 30.0)
    assert got == {"run_network": "no faithful BNGL form: refused",
                   "bng3": "no faithful BNGL form: refused"}


def test_bng3_applies_where_the_network_is_derived(monkeypatch, tmp_path):
    derived = {"applicable": True, "net": "d.net", "info": {}}
    monkeypatch.setattr(ode, "_derive_isolated", lambda prep, workdir, budget, timeout: derived)
    prep = _sbml_prep()
    assert ode._not_applicable(prep, tmp_path, 30.0, 30.0) == {}
    assert prep["derived"] is derived


def test_a_step_cap_leaves_bng3_no_network_and_says_why(monkeypatch, tmp_path):
    def derive(*a, **k):
        raise AssertionError("no network is derived when the SED-ML caps the step")

    monkeypatch.setattr(ode, "_derive_isolated", derive)
    got = ode._not_applicable(_sbml_prep(max_step=1.0), tmp_path, 30.0, 30.0)
    assert got["run_network"].startswith("UNSUPPORTED")
    assert "run_network" in got["bng3"] and "does not apply" in got["bng3"]


# --------------------------------------------------------------------------- #
# Timing and reporting
# --------------------------------------------------------------------------- #
def test_bng3_is_timed_in_process_with_its_network_read_in_every_run():
    role = _common.engine_role("bng3")
    assert role == _common.READS_INPUT_EACH_RUN == gather._READS_INPUT_EACH_RUN
    # Its load is inside every timed rep, as run_network's is: no pre-sim to report.
    assert gather._presim_cells({"role": role, "load_seconds": 0.003}) == (
        "in sim", "reads the .net in every rep")
    # Its first solve is its trial run's, right after its build, as an in-process
    # reference's is: not a fresh subprocess's.
    first = _common.first_solves({"bng3": 0.6}, {"engines": {"bng3": {}}}, {"bng3": role})
    assert first["bng3"] == {"seconds": 0.6, "source": _common.AFTER_BUILD,
                             "warmup_round": False}


def test_a_manifest_names_bng3_only_for_a_job_that_ran_it():
    env = {"bng3": {"version": "3.0.0a1"}}
    ran = {"job_id": "ode/m/bngsim-vs-run_network-roadrunner-copasi-amici-bng3/auto/correctness",
           "environment": env}
    did_not = {"job_id": "ssa/m/bngsim-vs-run_network-roadrunner-copasi/auto/correctness",
               "environment": env}
    assert publish._used_engines(ran)["bng3"] == "3.0.0a1"
    assert "bng3" not in publish._used_engines(did_not)


# --------------------------------------------------------------------------- #
# With BNG3 installed: small networks with known solutions
# --------------------------------------------------------------------------- #
def _require_bng3():
    if not ode.env.bng3_identity().get("version"):
        pytest.skip("BioNetGen 3 is not installed")


# Three species in an order no sort would give, decaying A -> B at k = 1.
ORDERED_NET = """begin parameters
    1 k1 1.0
end parameters
begin species
    1 Zed() 50
    2 Apple() 100
    3 Mid() 0
end species
begin reactions
    1 2 3 k1
end reactions
begin groups
end groups
"""


@pytest.mark.integration
def test_bng3_integrates_the_net_in_its_species_order(tmp_path, monkeypatch):
    _require_bng3()
    # The backend it runs is named in its actions, so this cannot move it to BNGsim.
    monkeypatch.setenv("BIONETGEN_FINITE_BACKEND", "bngsim")
    net = tmp_path / "m.net"
    net.write_text(ORDERED_NET)
    proto = {"t_start": 0.0, "t_end": 2.0, "n_steps": 4, "rtol": 1e-10, "atol": 1e-10}
    engine = ode.Bng3ODE(net, proto, tmp_path / "bng3", sparse=False, timeout=60)
    y = engine.trajectory(engine.run())
    t = np.linspace(0.0, 2.0, 5)
    want = np.column_stack([np.full_like(t, 50.0), 100 * np.exp(-t), 100 * (1 - np.exp(-t))])
    assert y.shape == want.shape
    assert np.max(np.abs(y - want)) < 1e-6
    # A warm run solves the same problem again.
    assert np.array_equal(engine.trajectory(engine.warm()), y)


@pytest.mark.integration
def test_bng3_runs_a_derived_protocols_phases_from_the_state_each_leaves(tmp_path):
    _require_bng3()
    net = tmp_path / "d.net"
    net.write_text(ORDERED_NET)
    # Apple decays over [0, 1]; then it is set to 40 and decays over [1, 2], sampled at
    # times that are not equal steps.
    phases = [{"t_start": 0.0, "t_end": 1.0, "dt": 0.5, "n": 2, "changes": []},
              {"t_start": 1.0, "t_end": 2.0, "times": [1.25, 1.5, 2.0], "changes": [(1, 40.0)]}]
    derived = {"net": str(net), "phases": phases, "columns": [1, 2], "boundary_times": []}
    proto = {"t_start": 0.0, "t_end": 2.0, "n_steps": 4, "rtol": 1e-10, "atol": 1e-10}
    engine = ode.Bng3SBML(derived, proto, tmp_path / "bng3", timeout=60)
    values = engine.run()
    times, y = engine.times(values), engine.trajectory(values)
    assert np.allclose(times, [0.0, 0.5, 1.0, 1.5, 2.0])
    apple = np.where(times <= 1.0, 100 * np.exp(-times), 40 * np.exp(-(times - 1.0)))
    mid_at_1 = 100 * (1 - np.exp(-1.0))
    mid = np.where(times <= 1.0, 100 * (1 - np.exp(-times)),
                   mid_at_1 + 40 * (1 - np.exp(-(times - 1.0))))
    assert np.max(np.abs(y[:, 0] - apple)) < 1e-6
    assert np.max(np.abs(y[:, 1] - mid)) < 1e-6
    assert len(engine.config()["actions"]) == 2
    # Again, from the same files: the same answer.
    assert np.array_equal(engine.trajectory(engine.run()), y)
