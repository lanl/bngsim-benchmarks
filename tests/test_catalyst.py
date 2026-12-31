"""Catalyst.jl as a reference engine: its pins, its process, and what it reads.

The unit tests need no Julia: a small Python program speaks the worker's protocol in
its place. The integration tests run the real one (`pixi run fetch-catalyst`) on models
whose solutions are known exactly, chosen for what an adapter can get wrong: the units a
species is reported in, a species held fixed, an event that changes a parameter (and so
must not change the next solve), and which seeds an ensemble takes."""

from __future__ import annotations

import json
import re
import sys
import textwrap
import tomllib
from types import SimpleNamespace

import numpy as np
import pytest
from conftest import REPO

from bench import fetch, juliaenv, slurm, staleness
from bench.capabilities import catalyst, ode, ssa
from bench.timing import SelfTimed, round_robin_interleaved

PROTO = {"t_start": 0.0, "t_end": 2.0, "n_steps": 4, "rtol": 1e-8, "atol": 1e-10}


# --------------------------------------------------------------------------- #
# What is pinned
# --------------------------------------------------------------------------- #
def test_every_direct_package_is_pinned_exactly_to_what_the_lock_file_holds():
    project = tomllib.loads((juliaenv.PROJECT / "Project.toml").read_text())
    pinned = juliaenv.pinned()
    registered = {k for k in project["deps"] if k in project["compat"]}
    # The rest are Julia's own standard libraries, fixed by Julia's version.
    assert set(project["deps"]) - registered == {"LinearAlgebra", "Random", "SparseArrays"}
    assert {k: f"={pinned['packages'][k]}" for k in registered} == {
        k: v for k, v in project["compat"].items() if k != "julia"}
    assert project["compat"]["julia"] == f"={juliaenv.JULIA_VERSION}" == f"={pinned['julia']}"


def test_every_julia_build_is_the_pinned_version_with_a_sha256():
    for url, sha in juliaenv.JULIA_BUILDS.values():
        assert f"julia-{juliaenv.JULIA_VERSION}-" in url and re.fullmatch(r"[0-9a-f]{64}", sha)


def test_a_change_to_the_lock_file_alone_restales_results(tmp_path):
    # A solver package can move while Catalyst's version stays.
    for name in ("Project.toml", "Manifest.toml"):
        (tmp_path / name).write_text((juliaenv.PROJECT / name).read_text())
    before = juliaenv.pinned(tmp_path)
    juliaenv.pinned.cache_clear()
    (tmp_path / "Manifest.toml").write_text((tmp_path / "Manifest.toml").read_text() + "\n")
    after = juliaenv.pinned(tmp_path)
    assert after["version"] == before["version"]
    assert after["environment"] != before["environment"]


def test_staleness_pins_what_a_job_is_keyed_on():
    keyed = ode.env.catalyst_versions()
    pins = staleness.pins(REPO)
    assert {k: pins[k] for k in keyed} == keyed


# --------------------------------------------------------------------------- #
# Installing it
# --------------------------------------------------------------------------- #
def test_an_installed_copy_is_reused_and_another_pin_is_not(tmp_path, monkeypatch):
    root = tmp_path / "julia"
    exe = juliaenv.julia_bin(root)
    exe.parent.mkdir(parents=True)
    exe.write_text("")
    assert "not installed" in juliaenv.installed(root)
    marker = {"julia": juliaenv.JULIA_VERSION,
              "manifest_sha256": juliaenv.pinned()["manifest_sha256"]}
    (root / juliaenv.MARKER).write_text(json.dumps(marker))
    monkeypatch.setattr(fetch, "_download", lambda *a, **k: pytest.fail("downloaded again"))
    assert fetch.fetch_catalyst(tmp_path) == root
    (root / juliaenv.MARKER).write_text(json.dumps({**marker, "manifest_sha256": "0" * 64}))
    assert "is not the one this checkout pins" in juliaenv.installed(root)


def test_a_wrong_julia_tarball_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(juliaenv, "build", lambda: ("https://x/julia.tar.gz", "0" * 64))
    monkeypatch.setattr(fetch, "_download",
                        lambda url, dest, timeout=0: dest.write_bytes(b"not Julia"))
    with pytest.raises(SystemExit, match="sha256 mismatch"):
        fetch.fetch_catalyst(tmp_path)
    assert not list((tmp_path / "julia").glob("*.tar.gz"))
    assert not (tmp_path / "julia" / juliaenv.MARKER).exists()


def test_a_job_writes_only_to_its_own_scratch_and_drops_the_callers_julia(tmp_path, monkeypatch):
    monkeypatch.setenv("JULIA_LOAD_PATH", "/home/someone/packages")
    monkeypatch.setenv("JULIA_CPU_TARGET", "native")
    env = juliaenv.environment(tmp_path / "root", tmp_path / "scratch")
    # Julia writes to the first depot, and reads the rest.
    assert env["JULIA_DEPOT_PATH"].split(":")[0] == str(tmp_path / "scratch")
    assert env["JULIA_LOAD_PATH"] == "@:@stdlib" and "JULIA_CPU_TARGET" not in env


# --------------------------------------------------------------------------- #
# The process, with a stand-in for Julia
# --------------------------------------------------------------------------- #
FAKE = '''
import json, sys
import array
say = lambda d: print(json.dumps(d), flush=True)
say({"ready": True, "startup_seconds": 20.0, "julia": JULIA, "catalyst": CATALYST})
solves = 0
for line in sys.stdin:
    r = json.loads(line)
    if r["do"] == "load":
        say({"ok": True, "load_seconds": 3.0, "species": 2, "reactions": 1, "method": "Direct",
             "amount_over_size": [], "copied_each_solve": False, "asked": r})
    elif r["do"] == "solve":
        solves += 1
        say({"ok": True, "seconds": 0.25} if solves < 4 else
            {"ok": False, "error": "the solver stopped at t = 1.0"})
    elif r["do"] == "describe":
        say({"ok": True, "methods_used": ["Tsit5", "FBDF"], "solver_stats": {"n_steps": 7}})
    elif r["do"] in ("trajectory", "trajectories"):
        shape = [2, 3] if r["do"] == "trajectory" else [2, 2, 3]
        n = 6 if r["do"] == "trajectory" else 12
        array.array("d", [solves * 100.0 + i for i in range(n)]).tofile(open(r["out"], "wb"))
        say({"ok": True, "shape": shape})
    elif r["do"] == "ensemble":
        say({"ok": True, "seconds": 0.5})
    else:
        print("ERROR: segfault in user code", file=sys.stderr); sys.exit(3)
'''


@pytest.fixture
def fake(tmp_path, monkeypatch):
    pinned = juliaenv.pinned()
    script = tmp_path / "fake.py"

    def install(julia=pinned["julia"], version=pinned["version"]):
        script.write_text(f"JULIA, CATALYST = {julia!r}, {version!r}\n" + FAKE)

    install()
    monkeypatch.setattr(juliaenv, "installed", lambda root=None: None)
    monkeypatch.setattr(juliaenv, "home", lambda: tmp_path)
    monkeypatch.setattr(juliaenv, "command", lambda root: [sys.executable, str(script)])
    return install


@pytest.fixture
def net(tmp_path):
    path = tmp_path / "m.net"
    path.write_text(NET)
    return path


def test_a_solve_is_timed_by_the_process_and_only_the_last_can_be_read(fake, net, tmp_path):
    e = catalyst.CatalystODE(net, PROTO, tmp_path / "c", sparse=False, timeout=9)
    first, second = e.run(), e.warm()
    assert (first.seconds, second.seconds) == (0.25, 0.25)
    assert e.trajectory(second).tolist() == [[200.0, 201.0, 202.0], [203.0, 204.0, 205.0]]
    with pytest.raises(RuntimeError, match="solve 1 is gone"):
        e.trajectory(first)
    cfg = e.config()
    assert (cfg["load_seconds"], cfg["startup_seconds"]) == (3.0, 20.0)
    assert cfg["integrator"] == "chosen by solve(): Tsit5, FBDF"
    assert cfg["solver_stats"] == {"n_steps": 7, "solves": 1}


def test_an_error_is_the_importers_or_solvers_own_message(fake, net, tmp_path):
    e = catalyst.CatalystODE(net, PROTO, tmp_path / "c", sparse=False, timeout=9)
    for _ in range(3):
        e.run()
    with pytest.raises(catalyst.CatalystError, match="stopped at t = 1.0"):
        e.run()
    # A process that dies says how.
    with pytest.raises(catalyst.CatalystError, match=r"exit status 3.*segfault in user code"):
        e.process.ask("crash")


def test_a_process_that_loaded_other_versions_is_refused(fake, tmp_path):
    fake(version="17.0.0")
    with pytest.raises(catalyst.CatalystError, match="not the pinned"):
        catalyst.Process(tmp_path)


def test_the_expert_setting_asks_for_fbdf_and_the_default_for_nothing(fake, net, tmp_path):
    asked = {cls.NAME: cls(net, PROTO, tmp_path / "c", sparse=False, timeout=9).loaded["asked"]
             for cls in (catalyst.CatalystODE, catalyst.CatalystFbdfODE)}
    assert asked["catalyst"]["solver"] == "default"
    assert asked["catalyst_fbdf"]["solver"] == "fbdf"
    assert asked["catalyst"]["max_steps"] is None  # the protocol sets none: SciML's own


def test_max_steps_per_interval_becomes_a_budget_for_the_whole_run():
    assert catalyst.step_budget(PROTO) is None
    assert catalyst.step_budget({**PROTO, "max_steps": 100}) == 400
    # The stretch before a later output start is an interval too.
    assert catalyst.step_budget({**PROTO, "max_steps": 100, "output_start": 1.0}) == 500


def test_an_ensemble_is_an_array_and_timed_by_the_process(fake, net, tmp_path):
    e = catalyst.CatalystSSA(net, {"t_end": 2.0, "n_steps": 1}, tmp_path / "c", timeout=9)
    timed = e.timed_ensemble(2, 7)
    assert timed.seconds == 0.5 and timed.value.shape == (2, 2, 3)
    assert np.array_equal(e.ensemble(2, 7), timed.value)
    assert e.config()["method"] == "Direct (chosen by JumpProcesses.jl)"


def test_the_interleave_takes_an_engines_own_seconds():
    reps = round_robin_interleaved(
        {"a": lambda: SelfTimed(0.125, "x"), "b": lambda: "y"}, warmup_rounds=1, min_rounds=5,
        max_rounds=5, clock=iter(range(10_000)).__next__, captures={"a": str, "b": str})
    a, b = reps["engines"]["a"], reps["engines"]["b"]
    assert (a["seconds"], a["warmup_seconds"], a["outputs"]) == ([0.125] * 5, [0.125], ["x"] * 5)
    assert b["seconds"] == [1] * 5


# --------------------------------------------------------------------------- #
# In the suites
# --------------------------------------------------------------------------- #
def test_catalyst_is_in_the_four_suites_and_not_on_antimony():
    assert list(ode.REFERENCE_ENGINES)[-2:] == ["catalyst", "catalyst_fbdf"]
    assert list(ode.SBML_REFERENCE_ENGINES) == list(ode.REFERENCE_ENGINES)
    assert not {"catalyst", "catalyst_fbdf"} & set(ode.ANTIMONY_REFERENCE_ENGINES)
    assert list(ssa.REFERENCE_ENGINES)[-1] == "catalyst"


def test_a_submission_without_catalyst_is_refused_on_the_login_node(tmp_path, monkeypatch):
    monkeypatch.setattr(ode.env, "bngsim_identity", lambda: {"version": "1", "build_commit": "c"})
    monkeypatch.setattr(ode.env, "bionetgen_identity", lambda: {"version": "2.9.6"})
    monkeypatch.setattr(ode.env, "catalyst_identity", lambda: {"error": "not installed"})
    problem = SimpleNamespace(capabilities=("ssa",), id="m")
    with pytest.raises(slurm.SubmitError, match="Catalyst.jl: not installed"):
        slurm.preflight([problem], tmp_path)


# --------------------------------------------------------------------------- #
# The real one, on models with exact solutions
# --------------------------------------------------------------------------- #
NET = textwrap.dedent("""\
    begin parameters
        1 k 0.5
    end parameters
    begin species
        1 A(b!1).B(a!1) 100
        2 $C() 7
        3 D(s~P) 0
    end species
    begin reactions
        1 1 3 k #_R1
    end reactions
    begin groups
        1 Total 1,3
    end groups
    """)

# X decays at rate k in a compartment of size 2, and k doubles at t = 0.7. X is an amount
# (10, so 5 as a concentration); Y, in the same compartment, is given as a concentration.
SBML = textwrap.dedent("""\
    <?xml version="1.0" encoding="UTF-8"?>
    <sbml xmlns="http://www.sbml.org/sbml/level3/version1/core" level="3" version="1">
    <model id="m">
    <listOfCompartments>
      <compartment id="c" spatialDimensions="3" size="2" constant="true"/>
    </listOfCompartments>
    <listOfSpecies>
      <species id="X" compartment="c" initialAmount="10" hasOnlySubstanceUnits="true"
        boundaryCondition="false" constant="false"/>
      <species id="Y" compartment="c" initialConcentration="3" hasOnlySubstanceUnits="false"
        boundaryCondition="false" constant="false"/>
    </listOfSpecies>
    <listOfParameters><parameter id="k" value="0.5" constant="false"/></listOfParameters>
    <listOfReactions>
      <reaction id="rx" reversible="false" fast="false">
        <listOfReactants>
          <speciesReference species="X" stoichiometry="1" constant="true"/></listOfReactants>
        <kineticLaw><math xmlns="http://www.w3.org/1998/Math/MathML">
          <apply><times/><ci>k</ci><ci>X</ci></apply></math></kineticLaw>
      </reaction>
      <reaction id="ry" reversible="false" fast="false">
        <listOfReactants>
          <speciesReference species="Y" stoichiometry="1" constant="true"/></listOfReactants>
        <kineticLaw><math xmlns="http://www.w3.org/1998/Math/MathML">
          <apply><times/><ci>c</ci><ci>k</ci><ci>Y</ci></apply></math></kineticLaw>
      </reaction>
    </listOfReactions>
    <listOfEvents>
      <event id="e" useValuesFromTriggerTime="true">
        <trigger initialValue="false" persistent="true">
          <math xmlns="http://www.w3.org/1998/Math/MathML"><apply><geq/>
            <csymbol encoding="text" definitionURL="http://www.sbml.org/sbml/symbols/time">t</csymbol>
            <cn>0.7</cn></apply></math></trigger>
        <listOfEventAssignments><eventAssignment variable="k">
          <math xmlns="http://www.w3.org/1998/Math/MathML"><cn>1</cn></math>
        </eventAssignment></listOfEventAssignments>
      </event>
    </listOfEvents>
    </model></sbml>
    """)

needs_julia = pytest.mark.skipif(juliaenv.installed() is not None,
                                 reason=f"Catalyst.jl: {juliaenv.installed()}")
ODES = [catalyst.CatalystODE, catalyst.CatalystFbdfODE]
SBMLS = [catalyst.CatalystSBML, catalyst.CatalystFbdfSBML]


@pytest.fixture(scope="module")
def one_julia(tmp_path_factory):
    process = catalyst.Process(tmp_path_factory.mktemp("julia"))
    yield process
    process.close()


@pytest.fixture
def julia(one_julia, monkeypatch):
    """One process for every test here (a job gives each engine its own): starting Julia
    and compiling its packages' code again for each would take most of the time."""
    monkeypatch.setattr(catalyst, "Process", lambda scratch: one_julia)


def survival(t):
    """exp of minus the integral of k: 0.5 until t = 0.7, then 1."""
    return np.exp(-np.where(t < 0.7, 0.5 * t, 0.35 + (t - 0.7)))


@pytest.mark.integration
@needs_julia
@pytest.mark.usefixtures("julia")
@pytest.mark.parametrize("cls", ODES, ids=lambda c: c.NAME)
def test_the_net_is_read_in_its_own_species_order(cls, net, tmp_path):
    e = cls(net, PROTO, tmp_path / "c", sparse=False, timeout=60)
    y = e.trajectory(e.run())
    a = 100 * np.exp(-0.5 * ode.output_times(PROTO))
    # The second species is held fixed ($), which Catalyst makes a parameter.
    np.testing.assert_allclose(y, np.column_stack([a, np.full(5, 7.0), 100 - a]), atol=1e-5)
    assert np.array_equal(e.trajectory(e.warm()), y)


@pytest.mark.integration
@needs_julia
@pytest.mark.usefixtures("julia")
@pytest.mark.parametrize("cls", SBMLS, ids=lambda c: c.NAME)
def test_sbml_is_reported_as_concentrations_and_an_event_does_not_outlive_a_solve(cls, tmp_path):
    path = tmp_path / "m.xml"
    path.write_text(SBML)
    e = cls(path, ["Y", "X"], PROTO)
    s = survival(ode.output_times(PROTO))
    for _ in range(3):  # a second solve starts from k = 0.5 again
        np.testing.assert_allclose(e.trajectory(e.warm()), np.column_stack([3 * s, 5 * s]),
                                   rtol=1e-5)
    assert e.config()["amount_over_size"] == ["X"]


@pytest.mark.integration
@needs_julia
@pytest.mark.usefixtures("julia")
def test_an_ssa_ensemble_has_the_exact_moments_and_takes_consecutive_seeds(net, tmp_path):
    e = catalyst.CatalystSSA(net, {"t_end": 2.0, "n_steps": 4}, tmp_path / "c", timeout=60)
    n = 4000
    y = e.ensemble(n, 11)
    assert y.shape == (n, 5, 3) and np.all(y == np.round(y)) and np.all(y[..., 1] == 7)
    assert np.all(y[..., 0] + y[..., 2] == 100)
    # Each molecule survives with probability p, independently: binomial, exactly.
    p = np.exp(-0.5 * np.linspace(0, 2, 5))[1:]
    var = 100 * p * (1 - p)
    a = y[:, 1:, 0]
    assert np.all(np.abs(a.mean(0) - 100 * p) < 5 * np.sqrt(var / n))
    assert np.all(np.abs(a.var(0, ddof=1) / var - 1) < 5 * np.sqrt(2 / n))
    # Trajectory i takes seed 11 + i, so an ensemble can be drawn in pieces.
    np.testing.assert_array_equal(e.ensemble(3, 13), y[2:5])


@pytest.mark.integration
@needs_julia
@pytest.mark.usefixtures("julia")
def test_a_model_the_importer_cannot_read_fails_with_its_message(tmp_path):
    path = tmp_path / "m.xml"
    path.write_text(SBML.replace("<apply><geq/>", "<apply><and/><true/><apply><geq/>")
                    .replace("<cn>0.7</cn></apply>", "<cn>0.7</cn></apply></apply>"))
    with pytest.raises(catalyst.CatalystError, match="gated triggers"):
        catalyst.CatalystSBML(path, ["X"], PROTO)
