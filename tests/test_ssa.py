"""The SSA capability's own logic, with fake engines (no simulator): job generation
and planning, the run_network command, the per-engine seeds, the screen that keeps
libRoadRunner off a repeated reactant, and how per-engine results become an
outcome in the correctness and timing jobs."""

from __future__ import annotations

import json
import subprocess
import types
from pathlib import Path

import numpy as np
import pytest

from bench import netfile, specs
from bench.capabilities import ode, ssa

PROTOCOL = {"netgen": "generate_network({overwrite=>1})", "t_end": 100, "n_steps": 10,
            "replicates": 200}


@pytest.fixture
def ssa_spec(spec_data):
    spec_data["capabilities"] = ["ssa"]
    spec_data["protocol"] = {"ssa": dict(PROTOCOL)}
    spec_data["size"] = {"species": 2, "reactions": 4, "ssa_events": 100}
    return spec_data


# --------------------------------------------------------------------------- #
# Specs, jobs and planning
# --------------------------------------------------------------------------- #
def test_engines_id_names_bngsim_against_every_reference():
    assert ssa.engines_id() == "bngsim-vs-run_network-roadrunner-copasi-catalyst"


def test_registry_emits_one_correctness_and_one_timing_job(ssa_spec, write_spec):
    problem = specs.load(write_spec(ssa_spec))
    correctness, timing = ssa.jobs(problem)
    assert (correctness.kind, timing.kind) == ("correctness", "timing")
    assert timing.requires == correctness.id
    assert correctness.id == f"ssa/toy_model/{ssa.engines_id()}/auto/correctness"
    # Defaults are part of the definition, so changing one restales the results.
    proto = correctness.definition["protocol"]
    assert proto["seed"] == ssa.DEFAULT_SEED
    assert proto["timing_replicates"] == ssa.DEFAULT_TIMING_REPLICATES
    # The verdict's statistics key correctness only; the timing protocol, timing only.
    assert correctness.definition["verdict"] == ssa.VERDICT
    assert "verdict" not in timing.definition
    assert timing.definition["timing"] == ssa.TIMING_PROTOCOL
    assert correctness.timeout_seconds >= (len(ssa.REFERENCE_ENGINES) + 2) \
        * ssa.engine_budget_seconds(problem)


def test_reference_versions_key_only_this_capability(ssa_spec, write_spec, monkeypatch):
    monkeypatch.setattr(ssa.env, "roadrunner_identity", lambda: {"version": "9.9.9"})
    monkeypatch.setattr(ssa.env, "copasi_identity", lambda: {"version": "4.48.311"})
    monkeypatch.setattr(ssa.env, "catalyst_versions", lambda: {
        "catalyst": "17.2.1", "catalyst_environment": "abc"})
    correctness, _ = ssa.jobs(specs.load(write_spec(ssa_spec)))
    assert correctness.definition["reference_versions"] == {
        "roadrunner": "9.9.9", "copasi": "4.48.311",
        "catalyst": "17.2.1", "catalyst_environment": "abc"}


def test_a_net_source_gets_no_jobs(ssa_spec, write_spec):
    # SBML sources have jobs of their own (tests/test_ssa_sbml.py); a .net source none.
    ssa_spec["source"]["format"] = "net"
    assert ssa.jobs(specs.load(write_spec(ssa_spec))) == []


def test_a_spec_can_carry_ode_and_ssa_and_the_ode_jobs_do_not_change(spec_data, write_spec):
    ode_only = specs.load(write_spec(spec_data))
    spec_data["capabilities"] = ["ode", "ssa"]
    spec_data["protocol"]["ssa"] = dict(PROTOCOL)
    both = specs.load(write_spec(spec_data))
    assert [j.canonical() for j in ode.jobs(ode_only)] == [j.canonical() for j in ode.jobs(both)]
    assert len(ssa.jobs(both)) == 2


@pytest.mark.parametrize("change, message", [
    ({"replicates": 50}, "replicates: an integer from 100"),
    ({"replicates": 100.0}, "replicates: an integer from 100"),
    ({"t_end": 0}, "t_end: must be a positive number"),
    ({"t_end": "1e3"}, "t_end: must be a positive number"),
    ({"n_steps": 0}, "n_steps"),
    ({"seed": -1}, "seed"),
    ({"seed": 2**31}, "seed"),
    ({"timing_replicates": 0}, "timing_replicates"),
    ({"moments": "gaussian"}, "moments: 'linear'"),
    ({"moments": "linear"}, "needs replicates >= 10000"),
    ({"t_start": 5}, "unknown key 't_start'"),
    ({"netgen": "simulate({})"}, "netgen"),
])
def test_invalid_ssa_protocol_is_refused_with_its_name(ssa_spec, write_spec, change, message):
    ssa_spec["protocol"]["ssa"].update(change)
    with pytest.raises(specs.SpecError, match=message.replace("(", r"\(")):
        specs.load(write_spec(ssa_spec))


def test_exact_moments_at_dsmts_size_are_accepted(ssa_spec, write_spec):
    ssa_spec["protocol"]["ssa"].update(moments="linear", replicates=10_000)
    assert specs.load(write_spec(ssa_spec)).protocol_for("ssa")["moments"] == "linear"


def test_planning_grows_with_replicates_and_events(ssa_spec, write_spec):
    small = specs.load(write_spec(ssa_spec))
    ssa_spec["protocol"]["ssa"]["replicates"] = 10_000
    ssa_spec["size"]["ssa_events"] = 10_000
    big = specs.load(write_spec(ssa_spec))
    (c_small, t_small), (c_big, t_big) = ssa.planning_seconds(small), ssa.planning_seconds(big)
    # Beside what starting Catalyst's Julia costs, whatever the ensemble.
    cold = ssa.CATALYST_COLD_SECONDS
    assert c_big - cold > 5 * (c_small - cold) and t_big >= t_small > cold
    # The budget never drops below the floor nor exceeds the cap.
    assert ssa.engine_budget_seconds(small) == ssa.MIN_TIMEOUT_SECONDS
    huge = types.SimpleNamespace(size={"ssa_events": 10**8},
                                 protocol_for=lambda c: dict(PROTOCOL, replicates=10**6))
    assert ssa.engine_budget_seconds(huge) == ssa.ENSEMBLE_BUDGET_CAP_SECONDS


def test_the_ssa_net_suite_loads_and_declares_what_it_tests():
    from conftest import REPO

    problems = specs.load_all(REPO / "problems")
    members = specs.suite_members(problems)["ssa-net"]
    assert len(members) == specs.SUITE_SIZE
    by_id = {p.id: p for p in members}
    # The two former pilots keep their protocols (and with them their results).
    shz = by_id["three_stage_stochastic_gene_expression_shahrezaei2008"]
    lin = by_id["bursty_autoregulated_gene_expression_lin2016"]
    assert shz.suites["ssa-net"] == 3 and lin.suites["ssa-net"] == 1
    assert shz.protocol_for("ssa")["moments"] == "linear"
    assert "moments" not in lin.protocol_for("ssa")
    for p in members:
        assert p.layer == "core" and p.source["format"] == "bngl", p.id
        assert [j.kind for j in ssa.jobs(p)] == ["correctness", "timing"], p.id
        # Each ensemble's planned cost stays inside the cap the per-engine budget applies.
        assert ssa.engine_budget_seconds(p) <= ssa.ENSEMBLE_BUDGET_CAP_SECONDS


# --------------------------------------------------------------------------- #
# Seeds and the run_network command
# --------------------------------------------------------------------------- #
def test_every_engine_draws_from_its_own_seed_block():
    firsts = [ssa.seed_for(name, 1) for name in ("bngsim", *ssa.REFERENCE_ENGINES)]
    assert firsts == [1, 10_000_001, 20_000_001, 30_000_001, 40_000_001]
    # The largest ensemble a spec may ask for never reaches the next block, and
    # the largest seed fits COPASI's C int.
    assert 10**6 < ssa.SEED_BLOCK
    assert ssa.seed_for("copasi", 2**30) + 10**6 < 2**31


@pytest.mark.parametrize("version, on_the_fly", [("2.9.7", ["--on-the-fly"]), ("2.9.6", [])])
def test_run_network_command_is_what_bng2pl_runs_for_ssa(monkeypatch, version, on_the_fly):
    # From 2.9.7, BNG2.pl passes --on-the-fly after the method (BNGAction.pm, simulate):
    # every network here is generated from BNGL with rules.
    monkeypatch.setattr(ssa.env, "run_network_bin", lambda: Path("/bng/bin/run_network"))
    monkeypatch.setattr(ssa.env, "run_network_launch", lambda: [])
    monkeypatch.setattr(ssa.env, "bionetgen_identity", lambda: {"version": version})
    cmd = ssa.run_network_command(Path("m.net"), {"t_end": 600, "n_steps": 300}, Path("o/rn"), 7)
    assert cmd == ["/bng/bin/run_network", "-o", "o/rn", "-p", "ssa", *on_the_fly, "-h", "7",
                   "--cdat", "1", "--fdat", "0", "-g", "m.net", "m.net", "2.0", "300"]


def test_run_network_config_records_no_scratch_paths(monkeypatch, tmp_path):
    monkeypatch.setattr(ssa.env, "run_network_bin", lambda: Path("/bng/bin/run_network"))
    monkeypatch.setattr(ssa.env, "run_network_launch", lambda: ["/glibc/ld.so"])
    monkeypatch.setattr(ssa.env, "bionetgen_identity", lambda: {"version": "2.9.7"})
    eng = ssa.RunNetworkSSA(tmp_path / "netgen" / "model.net", {"t_end": 10, "n_steps": 5},
                            tmp_path / "rn" / "rn", timeout=10)
    cmd = eng.config()["command"]
    assert str(tmp_path) not in " ".join(cmd)
    assert cmd[:7] == ["-o", "<out>", "-p", "ssa", "--on-the-fly", "-h", "<seed>"]


@pytest.mark.parametrize("body, how", [
    ("echo 'edgepop: X'\nkill -SEGV $$", r"killed by signal 11\): edgepop: X"),
    ("echo 'ERROR: scaling factor of 0 th reaction < 1' >&2\nexit 1",
     r"exit 1\): ERROR: scaling factor"),
    ("echo 'edgepop: X'\nexec sleep 30", r"no result within 1 s, so stopped\): edgepop: X"),
])
def test_run_network_runs_in_its_output_directory_and_says_how_it_failed(
        monkeypatch, tmp_path, body, how):
    script = tmp_path / "bin" / "run_network"
    script.parent.mkdir()
    # A stand-in binary: where it ran, then a crash or an error exit (no core file).
    script.write_text(f"#!/bin/sh\nulimit -c 0\npwd > ran_in.txt\n{body}\n")
    script.chmod(0o755)
    monkeypatch.setattr(ssa.env, "run_network_bin", lambda: script)
    monkeypatch.setattr(ssa.env, "run_network_launch", lambda: [])
    eng = ssa.RunNetworkSSA(tmp_path / "m.net", {"t_end": 10, "n_steps": 5},
                            tmp_path / "out" / "rn", timeout=1)
    with pytest.raises(RuntimeError, match=r"run_network failed at seed 7 \(" + how):
        eng.trajectory(7)
    ran_in = Path((tmp_path / "out" / "ran_in.txt").read_text().strip())
    assert ran_in.resolve() == (tmp_path / "out").resolve()


# B is produced and never consumed, so run_network asks BNG2.pl about it ("edgepop")
# when it first becomes populated.
EDGE_NET = """begin parameters
    1 k 1
end parameters
begin species
    1 A() 10
    2 B() 0
end species
begin reactions
    1 1 2 k #R1
end reactions
begin groups
    1 B 2
end groups
"""


def test_run_network_is_answered_as_bng2pl_answers_an_edgepop(monkeypatch, tmp_path):
    # A stand-in that asks once, crashes unless BNG2.pl's reply comes, and counts
    # the replies it was given.
    script = tmp_path / "bin" / "run_network"
    script.parent.mkdir()
    script.write_text("#!/bin/sh\nulimit -c 0\necho 'edgepop: B()'\nread reply\n"
                      "[ \"$reply\" = continue ] || kill -SEGV $$\n"
                      "n=1; while read r; do n=$((n+1)); done; echo $n > replies.txt\n"
                      "out=$2\nfor t in 0 2 4 6 8 10; do echo \"$t 10 0\"; done > $out.cdat\n")
    script.chmod(0o755)
    monkeypatch.setattr(ssa.env, "run_network_bin", lambda: script)
    monkeypatch.setattr(ssa.env, "run_network_launch", lambda: [])
    net = tmp_path / "m.net"
    net.write_text(EDGE_NET, encoding="utf-8")
    eng = ssa.RunNetworkSSA(net, {"t_end": 10, "n_steps": 5}, tmp_path / "out" / "rn", timeout=10)
    assert eng.trajectory(7).shape == (6, 2)
    # One reply per species and one more.
    assert (tmp_path / "out" / "replies.txt").read_text().strip() == "3"


@pytest.mark.integration
def test_the_real_run_network_completes_once_its_edgepop_is_answered(tmp_path):
    # Through BioNetGen 2.9.5, no reply makes run_network read end of file and die
    # by signal 11 (bionetgen#361). 2.9.6 completes without one. With BNG2.pl's
    # reply, every version finishes.
    net = tmp_path / "ab.net"
    net.write_text(EDGE_NET, encoding="utf-8")
    proto = {"t_end": 10, "n_steps": 5}
    cmd = ssa.run_network_command(net, proto, tmp_path / "bare", 1)
    bare = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                          cwd=tmp_path, check=False)
    version = tuple(int(p) for p in ssa.env.bionetgen_identity()["version"].split("."))
    if version >= (2, 9, 6):
        assert bare.returncode == 0 and (tmp_path / "bare.gdat").exists()
    else:
        assert bare.returncode == -11 and "edgepop: B()" in bare.stdout
    eng = ssa.RunNetworkSSA(net, proto, tmp_path / "rn" / "rn", timeout=60)
    values = eng.trajectory(1)
    assert values.shape == (6, 2) and values[-1].sum() == 10


@pytest.mark.integration
def test_the_real_run_network_asks_with_on_the_fly_and_runs_the_same_trajectory(tmp_path):
    # From 2.9.7 run_network asks about B only when given --on-the-fly (bionetgen#394),
    # as BNG2.pl and the harness give it; BNG2.pl's reply changes nothing, so the
    # trajectory is the one run_network draws without the flag.
    if ssa.env.run_network_on_the_fly() != ["--on-the-fly"]:
        pytest.skip("this run_network predates --on-the-fly (BioNetGen < 2.9.7)")
    net = tmp_path / "ab.net"
    net.write_text(EDGE_NET, encoding="utf-8")
    proto = {"t_end": 10, "n_steps": 5}
    runs = {}
    for name in ("with", "without"):
        cmd = ssa.run_network_command(net, proto, tmp_path / name, 3)
        if name == "without":
            cmd.remove("--on-the-fly")
        runs[name] = subprocess.run(cmd, input=ssa.edgepop_replies(net), capture_output=True,
                                    text=True, cwd=tmp_path, check=True)
    assert "edgepop: B()" in runs["with"].stdout
    assert "edgepop" not in runs["without"].stdout
    for ext in ("cdat", "gdat"):
        assert (tmp_path / f"with.{ext}").read_bytes() == (tmp_path / f"without.{ext}").read_bytes()


# --------------------------------------------------------------------------- #
# The repeated-reactant screen
# --------------------------------------------------------------------------- #
DIMER_NET = netfile.parse("""begin parameters
 1 k 1
end parameters
begin species
 1 A() 10
 2 B() 0
end species
begin reactions
 1 1,1 2 0.5*k #R_dimerize
end reactions
""")


def test_roadrunner_is_not_run_on_a_repeated_reactant():
    reason = ssa.RoadRunnerSSA.unsupported(DIMER_NET)
    assert reason.startswith("UNSUPPORTED") and "R_dimerize" in reason
    assert ssa.RoadRunnerSSA.unsupported(netfile.parse("begin species\n 1 A() 1\nend species\n")) \
        is None
    assert ssa.RoadRunnerSSA.unsupported(None) is None


# Munsky 2012's m_avg_reg evaluates to 24.999999999999996 (float noise); Rohrs 2018's
# LCK is 19.703 (the file's own fraction).
NOISY_NET = """begin parameters
 1 k 100/300
 2 g 1/300
 3 m k/g*0.25
 4 lck 19.703
end parameters
begin species
 1 A() m
 2 B() 3
 3 C() lck  # a fractional seed
end species
begin reactions
 1 1 0 g #R_clear
end reactions
"""


def test_roadrunner_is_not_run_from_a_non_integer_count():
    # libRoadRunner's gillespie starts from the amount as it is, the other engines
    # from whole molecules.
    reason = ssa.RoadRunnerSSA.unsupported(netfile.parse(NOISY_NET))
    assert reason.startswith("UNSUPPORTED: 2 species start at a non-integer count")
    assert "A() = 24.999999999999996" in reason
    whole = netfile.parse("begin species\n 1 A() 25\n 2 B() 0\nend species\n")
    assert ssa.RoadRunnerSSA.unsupported(whole) is None


def test_every_non_integer_count_is_rounded_half_up_for_every_engine(tmp_path):
    from bench.capabilities._common import round_counts

    net = tmp_path / "model.net"
    net.write_text(NOISY_NET, encoding="utf-8")
    out, record = round_counts(net, tmp_path / "model.prepared.net")
    assert out == tmp_path / "model.prepared.net"
    # Float noise and the file's own fraction alike, each recorded from -> to.
    assert record == {"rule": ssa.COUNT_ROUNDING, "rounded": [
        {"index": 1, "species": "A()", "from": 24.999999999999996, "to": 25},
        {"index": 3, "species": "C()", "from": 19.703, "to": 20}]}
    prepared = netfile.read(out)
    assert prepared.initial == [25.0, 3.0, 20.0]
    # Only the rounded amounts are rewritten; the whole one keeps its text.
    text = out.read_text(encoding="utf-8")
    assert " 1 A() 25.0\n" in text and " 2 B() 3\n" in text and " 3 C() 20.0" in text
    # Every engine reads this network (the SBML ones its export), so libRoadRunner,
    # which would start from 19.703 as written, now runs from the same 20 molecules.
    assert ssa.RoadRunnerSSA.unsupported(prepared) is None
    # A network with nothing to round is read as it is.
    clean = tmp_path / "clean.net"
    clean.write_text("begin species\n 1 A() 25\nend species\n", encoding="utf-8")
    assert round_counts(clean, tmp_path / "x.net") == (
        clean, {"rule": ssa.COUNT_ROUNDING, "rounded": []})
    assert not (tmp_path / "x.net").exists()


@pytest.mark.parametrize("x, whole", [(19.703, 20), (2.5, 3), (3.5, 4), (0.4999, 0),
                                      (24.999999999999996, 25), (134.87276, 135)])
def test_a_count_is_rounded_a_half_up_as_run_network_and_bngsim_round_it(x, whole):
    from bench.capabilities._common import non_integer_counts, round_half_up

    assert round_half_up(x) == whole  # Python's round(2.5) would give 2
    assert non_integer_counts(["X()", "Y()"], [x, 7.0]) == [
        {"index": 1, "species": "X()", "from": x, "to": whole}]


def test_a_net_job_names_its_model_preparation(ssa_spec, write_spec):
    correctness, timing = ssa.jobs(specs.load(write_spec(ssa_spec)))
    for j in (correctness, timing):
        assert j.definition["model_preparation"] == ssa.COUNT_ROUNDING


# --------------------------------------------------------------------------- #
# Correctness and timing, with fake engines
# --------------------------------------------------------------------------- #
N_T, N_SP = 11, 2


def _fake_stack(n, seed, shift=0.0):
    """Counts from the same law for every engine (Poisson around a decay), unless
    shifted; deterministic in the seed, like a real engine."""
    rng = np.random.default_rng(seed)
    lam = 5 * np.exp(-np.linspace(0, 1, N_T))[:, None] * np.ones(N_SP) + shift
    out = rng.poisson(lam, (n, N_T, N_SP)).astype(float)
    out[:, 0, :] = 5.0  # the initial condition
    return out


def _prep(moments=None):
    proto = dict(PROTOCOL, seed=1, timing_replicates=8)
    if moments:
        proto["moments"] = moments
    return {"net": Path("m.net"), "sbml": Path("m.xml"), "proto": proto, "info": {},
            "species_names": ["A()", "B()"], "name_to_id": {"A()": "A", "B()": "B"},
            "network": None}


def _fake_bngsim(shift=0.0, boom=None):
    class FakeBngsim:
        NAME = "bngsim"

        def __init__(self, net, proto):
            if boom:
                raise RuntimeError(boom)

        def ensemble(self, n, seed):
            return _fake_stack(n, seed, shift)

        ensemble_detailed = ensemble

        def config(self):
            return {"load_seconds": 0.01, "codegen_seconds": 0.1, "propensity_backend": "cc"}

    return FakeBngsim


def _fake_reference(shift=0.0, boom=None, sleep=0.0):
    class FakeRef:
        INPUT = "sbml"

        def __init__(self, *args, **kwargs):
            pass

        def ensemble(self, n, seed):
            if sleep:
                import time
                time.sleep(sleep)
            if boom:
                raise RuntimeError(boom)
            return _fake_stack(n, seed + 12345, shift)

        def config(self):
            return {"load_seconds": 0.02}

    return FakeRef


def _install(monkeypatch, refs, bngsim=None, moments=None):
    monkeypatch.setattr(ssa, "_prepare", lambda problem, ctx: _prep(moments))
    monkeypatch.setattr(ssa, "BngsimSSA", bngsim or _fake_bngsim())
    monkeypatch.setattr(ssa, "REFERENCE_ENGINES", refs)


def _ctx(tmp_path, **kw):
    return {"workdir": str(tmp_path), "subprocess_timeout": 60, "engine_budget_seconds": 60,
            **kw}


def test_correctness_passes_when_bngsim_samples_the_references_law(monkeypatch, tmp_path):
    _install(monkeypatch, {"run_network": _fake_reference(), "copasi": _fake_reference()})
    rec = ssa.run_correctness(None, None, _ctx(tmp_path))
    assert rec["outcome"] == "PASS", rec
    assert set(rec["verdicts"]) == {"run_network", "copasi"}
    for v in rec["verdicts"].values():
        assert v["passed"] and v["replicates"] == [200, 200] and "parity_core" in v
    ens = rec["measurements"]["ensembles"]
    assert set(ens) == {"bngsim", "run_network", "copasi"}
    assert ens["bngsim"]["replicates"] == 200 and "A()" in ens["bngsim"]["final_mean"]


def test_correctness_is_a_diff_when_bngsim_samples_another_law(monkeypatch, tmp_path):
    _install(monkeypatch, {"run_network": _fake_reference(), "copasi": _fake_reference()},
             bngsim=_fake_bngsim(shift=1.5))
    rec = ssa.run_correctness(None, None, _ctx(tmp_path))
    assert rec["outcome"] == "DIFF"
    assert not any(v["passed"] for v in rec["verdicts"].values())


def test_a_crashing_reference_is_recorded_and_the_rest_still_judge(monkeypatch, tmp_path):
    _install(monkeypatch, {"run_network": _fake_reference(boom="edgepop"),
                           "copasi": _fake_reference()})
    rec = ssa.run_correctness(None, None, _ctx(tmp_path))
    assert rec["outcome"] == "REFERENCE_FAILED"
    assert "edgepop" in rec["run_network_error"]
    assert set(rec["verdicts"]) == {"copasi"} and rec["verdicts"]["copasi"]["passed"]


def test_a_disagreement_is_a_diff_even_when_another_reference_failed(monkeypatch, tmp_path):
    # A crashed (or UNSUPPORTED) reference must not hide a survivor's disagreement:
    # REFERENCE_FAILED would let the timing job time a wrong answer.
    _install(monkeypatch, {"run_network": _fake_reference(boom="edgepop"),
                           "copasi": _fake_reference()}, bngsim=_fake_bngsim(shift=1.5))
    rec = ssa.run_correctness(None, None, _ctx(tmp_path))
    assert rec["outcome"] == "DIFF"
    assert "edgepop" in rec["run_network_error"]
    assert set(rec["verdicts"]) == {"copasi"} and not rec["verdicts"]["copasi"]["passed"]


def test_the_outcome_rule_is_part_of_the_verdict():
    from bench.capabilities import _common

    assert ssa.VERDICT["outcome_rule"] == _common.OUTCOME_RULE


def test_a_reference_out_of_its_budget_is_a_reference_failure(monkeypatch, tmp_path):
    _install(monkeypatch, {"run_network": _fake_reference(sleep=300), "copasi": _fake_reference()})
    rec = ssa.run_correctness(None, None, _ctx(tmp_path, engine_budget_seconds=1.0))
    assert rec["outcome"] == "REFERENCE_FAILED"
    err = rec["run_network_error"]
    assert err.startswith("TIMEOUT") and "ensemble of 200" in err
    assert rec["verdicts"]["copasi"]["passed"]


def test_bngsim_failing_is_an_exception_and_failing_with_every_reference_a_bad_test(
        monkeypatch, tmp_path):
    _install(monkeypatch, {"copasi": _fake_reference()}, bngsim=_fake_bngsim(boom="no"))
    assert ssa.run_correctness(None, None, _ctx(tmp_path))["outcome"] == "EXCEPTION"
    _install(monkeypatch, {"copasi": _fake_reference(boom="no")}, bngsim=_fake_bngsim(boom="no"))
    assert ssa.run_correctness(None, None, _ctx(tmp_path))["outcome"] == "BAD_TEST"


def test_an_unsupported_reference_is_not_run_and_reads_as_a_reference_failure(
        monkeypatch, tmp_path):
    ran = []

    class Picky(_fake_reference()):
        @staticmethod
        def unsupported(network):
            return "UNSUPPORTED: not this model"

        def ensemble(self, n, seed):
            ran.append(n)
            return super().ensemble(n, seed)

    _install(monkeypatch, {"roadrunner": Picky, "copasi": _fake_reference()})
    rec = ssa.run_correctness(None, None, _ctx(tmp_path))
    assert rec["outcome"] == "REFERENCE_FAILED" and not ran
    assert rec["roadrunner_error"] == "UNSUPPORTED: not this model"


def test_exact_moments_are_a_reference_and_judge_every_engine(monkeypatch, tmp_path):
    _install(monkeypatch, {"copasi": _fake_reference()}, moments="linear")
    t = np.linspace(0, 1, N_T)
    lam = 5 * np.exp(-t)[:, None] * np.ones(N_SP)
    lam_var = lam.copy()
    lam_var[0] = 0.0  # the initial condition is exact
    lam[0] = 5.0
    monkeypatch.setattr(ssa, "exact_moments", lambda prep: (lam, lam_var))
    rec = ssa.run_correctness(None, None, _ctx(tmp_path))
    assert rec["outcome"] == "PASS", rec["verdicts"]
    assert rec["verdicts"]["analytic"]["passed"] and "p_min" in rec["verdicts"]["analytic"]
    assert rec["measurements"]["reference_vs_analytic"]["copasi"]["passed"]
    assert "analytic" in rec["measurements"]["ensembles"]


def test_moments_that_cannot_be_computed_are_a_failed_reference(monkeypatch, tmp_path):
    _install(monkeypatch, {"copasi": _fake_reference()}, moments="linear")
    rec = ssa.run_correctness(None, None, _ctx(tmp_path))  # network is None: unreadable
    assert rec["outcome"] == "REFERENCE_FAILED" and "analytic_error" in rec


def test_preparation_failure_is_a_bad_test(monkeypatch, tmp_path):
    def boom(problem, ctx):
        raise RuntimeError("BNG2.pl network generation failed")

    monkeypatch.setattr(ssa, "_prepare", boom)
    for run in (ssa.run_correctness, ssa.run_timing):
        rec = run(None, None, _ctx(tmp_path))
        assert rec["outcome"] == "BAD_TEST" and "network generation" in rec["error"]


# --------------------------------------------------------------------------- #
# Stored ensembles and re-scoring them
# --------------------------------------------------------------------------- #
def _same(a, b) -> bool:
    """Equal as recorded (NaN-safe: what the JSON record would hold)."""
    return json.dumps(a, sort_keys=True, default=str) == json.dumps(b, sort_keys=True, default=str)


def test_a_correctness_record_stores_every_ensemble_it_scored(monkeypatch, tmp_path):
    _install(monkeypatch, {"run_network": _fake_reference(), "roadrunner": _fake_reference(boom="x"),
                           "copasi": _fake_reference()})
    rec = ssa.run_correctness(None, None, _ctx(tmp_path))
    arrays = rec["_trajectories"]
    # Every engine that ran, as scored (a failed one has none), and the grid.
    assert set(arrays) == {"time", "species", "keep", "bngsim", "run_network", "copasi"}
    np.testing.assert_array_equal(arrays["time"], ssa.times(_prep()["proto"]))
    assert list(arrays["species"]) == ["A()", "B()"] and arrays["keep"].all()
    for name in ("bngsim", "run_network", "copasi"):
        assert arrays[name].shape == (200, N_T, N_SP) and arrays[name].dtype == np.float64
    np.testing.assert_array_equal(arrays["bngsim"], _fake_stack(200, ssa.seed_for("bngsim", 1)))


def test_a_record_with_no_ensemble_stores_nothing(monkeypatch, tmp_path):
    _install(monkeypatch, {"copasi": _fake_reference(boom="no")}, bngsim=_fake_bngsim(boom="no"))
    assert "_trajectories" not in ssa.run_correctness(None, None, _ctx(tmp_path))


def _stored_and_read(tmp_path, rec):
    """The record's ensembles as the worker stores them and a reader gets them back."""
    from bench import results

    job = "ssa/m/e/auto/correctness"
    meta = results.write_trajectories(tmp_path / "results", job, rec.pop("_trajectories"))
    return results.read_trajectories(tmp_path / "results", job, {"trajectories": meta})


@pytest.mark.parametrize("case", ["pass", "diff", "reference_failed", "moments", "kept_rows"])
def test_rescoring_the_stored_ensembles_gives_the_runs_verdicts(monkeypatch, tmp_path, case):
    refs = {"run_network": _fake_reference(), "copasi": _fake_reference()}
    bngsim, moments, keep = None, None, None
    if case == "diff":
        bngsim = _fake_bngsim(shift=1.5)
    if case == "reference_failed":
        refs["copasi"] = _fake_reference(boom="edgepop")
    if case == "moments":
        moments = "linear"
        lam = 5 * np.exp(-np.linspace(0, 1, N_T))[:, None] * np.ones(N_SP)
        lam_var = lam.copy()
        lam[0], lam_var[0] = 5.0, 0.0
        monkeypatch.setattr(ssa, "exact_moments", lambda prep: (lam, lam_var))
    _install(monkeypatch, refs, bngsim=bngsim, moments=moments)
    if case == "kept_rows":
        # An SBML model's time-event rows are left out of every comparison.
        keep = np.ones(N_T, dtype=bool)
        keep[4] = False
        prep = dict(_prep(), keep=keep)
        monkeypatch.setattr(ssa, "_prepare", lambda problem, ctx: prep)
    rec = ssa.run_correctness(None, None, _ctx(tmp_path))
    arrays = _stored_and_read(tmp_path, rec)
    if keep is not None:
        np.testing.assert_array_equal(arrays["keep"], keep)
    if moments:
        assert {"analytic_mean", "analytic_variance"} <= set(arrays)
    job = types.SimpleNamespace(definition={"protocol": _prep(moments)["proto"]})
    update = ssa.rescore(job, json.loads(json.dumps(rec, default=str)), arrays)
    assert update["outcome"] == rec["outcome"] == {
        "pass": "PASS", "diff": "DIFF", "reference_failed": "REFERENCE_FAILED",
        "moments": "PASS", "kept_rows": "PASS"}[case]
    assert _same(update["verdicts"], rec["verdicts"])
    if moments:
        assert _same(update["measurements"]["reference_vs_analytic"],
                     rec["measurements"]["reference_vs_analytic"])


def test_bench_rescore_rescores_a_stored_ssa_result(monkeypatch, tmp_path, ssa_spec, write_spec):
    # A result stale only in its scoring (another vendored comparison core) is
    # re-scored from its stored ensembles and is current again, as ode's are.
    from bench import results
    from bench.rescore import rescore_one

    job = next(j for j in ssa.jobs(specs.load(write_spec(ssa_spec))) if j.kind == "correctness")
    fp = {"bngsim": {"version": "0.17.3"}, "harness": {"parity_core": {"commit": "new"}}}
    old = {**fp, "harness": {"parity_core": {"commit": "old"}}}
    _install(monkeypatch, {"run_network": _fake_reference(), "copasi": _fake_reference()})
    rec = ssa.run_correctness(None, None, _ctx(tmp_path))
    results_dir = tmp_path / "results"
    rec["trajectories"] = results.write_trajectories(results_dir, job, rec.pop("_trajectories"))
    rec = json.loads(json.dumps({**rec, "key": results.freshness_key(job, old),
                                 "key_parts": results.key_parts(job, old)}, default=str))
    results.write_result(results_dir, job, rec)
    got = rescore_one(job, results_dir, fp)
    assert got.state == "rescored" and got.before == got.after == "PASS"
    new = results.read_result(results_dir, job)
    assert new["key"] == results.freshness_key(job, fp) and _same(new["verdicts"], rec["verdicts"])


def _timing_job(requires=None):
    return types.SimpleNamespace(
        definition={"timing": {"warmup_rounds": 1, "min_rounds": 3, "max_rounds": 3,
                               "budget_seconds": 0.0}},
        requires=requires)


def test_timing_interleaves_ensembles_and_reports_per_trajectory_times(monkeypatch, tmp_path):
    _install(monkeypatch, {"run_network": _fake_reference(), "copasi": _fake_reference()})
    rec = ssa.run_timing(_timing_job(), None, _ctx(tmp_path))
    m = rec["measurements"]
    assert rec["outcome"] == "PASS"
    assert set(m["times"]) == {"bngsim", "run_network", "copasi"}
    assert m["timing_replicates"] == 8
    for name, t in m["times"].items():
        assert m["times_per_trajectory"][name]["median_seconds"] == pytest.approx(
            t["median_seconds"] / 8)
    # The same seeds every round: each engine reproduced its first ensemble exactly.
    assert all(r["passed"] and r["max_err_over_peak"] == 0.0
               for r in m["reproducibility"].values())
    assert m["engine_roles"]["run_network"] == "fresh subprocess"
    assert m["bngsim"]["propensity_backend"] == "cc"


@pytest.mark.parametrize("n", [1, 3])
def test_bngsims_ensemble_keeps_its_replicate_axis_for_one_trajectory(fake_bngsim, n):
    # bngsim's squeeze returns a one-replicate run's lone Result, whose arrays are 2-D.
    stack = ssa.BngsimSSA(Path("m.net"), dict(PROTOCOL)).ensemble(n, 7)
    assert stack.shape == (n, PROTOCOL["n_steps"] + 1, 2)
    assert ssa._summary(stack).shape == (PROTOCOL["n_steps"] + 1, 4)


def test_timing_of_one_trajectory_per_ensemble_times_bngsim(fake_bngsim, monkeypatch, tmp_path):
    # Every .net timing job with timing_replicates 1 failed in BNGsim's anchor
    # (AxisError in _summary) before BngsimSSA.ensemble kept the replicate axis.
    real = ssa.BngsimSSA
    _install(monkeypatch, {"copasi": _fake_reference()}, bngsim=real)
    prep = _prep()
    prep["proto"]["timing_replicates"] = 1
    monkeypatch.setattr(ssa, "_prepare", lambda problem, ctx: prep)
    rec = ssa.run_timing(_timing_job(), None, _ctx(tmp_path))
    assert rec["outcome"] == "PASS", rec
    assert rec["measurements"]["reproducibility"]["bngsim"]["passed"]


def test_a_timing_job_restales_with_the_timing_check(ssa_spec, write_spec):
    problem = specs.load(write_spec(ssa_spec))
    _, timing = ssa.jobs(problem)
    assert timing.definition["timing_check"] == ssa.REPRO_CHECK_VERSION == 3


def test_timing_flags_an_engine_whose_rerun_is_not_its_first_run(monkeypatch, tmp_path):
    class Drifting(_fake_reference()):
        calls = 0

        def ensemble(self, n, seed):
            Drifting.calls += 1
            return super().ensemble(n, seed + Drifting.calls)  # a reseed that does not take

    _install(monkeypatch, {"copasi": Drifting})
    rec = ssa.run_timing(_timing_job(), None, _ctx(tmp_path))
    assert rec["outcome"] == "NOT_REPRODUCIBLE"
    assert not rec["measurements"]["reproducibility"]["copasi"]["passed"]


def test_timing_drops_a_crashing_or_timed_out_reference_and_times_the_rest(
        monkeypatch, tmp_path):
    from bench.results import result_path

    corr = "ssa/m/x/auto/correctness"
    path = result_path(tmp_path, corr)
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"outcome": "REFERENCE_FAILED",
                                "run_network_error": "TIMEOUT: no result within the 1800 s budget"}))
    _install(monkeypatch, {"run_network": _fake_reference(sleep=300),
                           "roadrunner": _fake_reference(boom="x"), "copasi": _fake_reference()})
    rec = ssa.run_timing(_timing_job(requires=corr), None,
                         _ctx(tmp_path, results_dir=str(tmp_path)))
    assert set(rec["measurements"]["times"]) == {"bngsim", "copasi"}
    assert rec["run_network_error"].startswith("TIMEOUT in the correctness job")
    assert rec["roadrunner_error"].startswith("RuntimeError")
    assert rec["outcome"] == "PASS"


# --------------------------------------------------------------------------- #
# COPASI's direct method, for real (python-copasi is in the environment)
# --------------------------------------------------------------------------- #
_SBML = """<?xml version="1.0" encoding="UTF-8"?>
<sbml xmlns="http://www.sbml.org/sbml/level3/version1/core" level="3" version="1">
  <model id="dimer">
    <listOfCompartments>
      <compartment id="c" size="1" constant="true" spatialDimensions="3"/>
    </listOfCompartments>
    <listOfSpecies>
      <species id="A" compartment="c" initialAmount="40" hasOnlySubstanceUnits="true"
               boundaryCondition="false" constant="false"/>
      <species id="B" compartment="c" initialAmount="0" hasOnlySubstanceUnits="true"
               boundaryCondition="false" constant="false"/>
    </listOfSpecies>
    <listOfParameters>
      <parameter id="kf" value="0.5" constant="true"/>
      <parameter id="kr" value="1" constant="true"/>
    </listOfParameters>
    <listOfReactions>
      <reaction id="bind" reversible="false">
        <listOfReactants><speciesReference species="A" stoichiometry="1" constant="true"/>
        </listOfReactants>
        <listOfProducts><speciesReference species="B" stoichiometry="1" constant="true"/>
        </listOfProducts>
        <kineticLaw><math xmlns="http://www.w3.org/1998/Math/MathML">
          <apply><times/><ci>kf</ci><ci>A</ci></apply></math></kineticLaw>
      </reaction>
      <reaction id="unbind" reversible="false">
        <listOfReactants><speciesReference species="B" stoichiometry="1" constant="true"/>
        </listOfReactants>
        <listOfProducts><speciesReference species="A" stoichiometry="1" constant="true"/>
        </listOfProducts>
        <kineticLaw><math xmlns="http://www.w3.org/1998/Math/MathML">
          <apply><times/><ci>kr</ci><ci>B</ci></apply></math></kineticLaw>
      </reaction>
    </listOfReactions>
  </model>
</sbml>
"""


def _copasi(tmp_path):
    pytest.importorskip("basico")
    sbml = tmp_path / "dimer.xml"
    sbml.write_text(_SBML)
    proto = {"t_end": 5.0, "n_steps": 10}
    return ssa.CopasiSSA(sbml, ["A", "B"], {"A": "A", "B": "B"}, proto)


def test_copasi_trajectories_are_each_a_function_of_their_own_seed(tmp_path):
    # Each trajectory is its own COPASI run, whose start() reseeds and resets the
    # direct method (its propensity search order too), so a trajectory does not
    # depend on the trajectories before it.
    eng = _copasi(tmp_path)
    forward = [eng.trajectory(s) for s in (11, 12, 13)]
    backward = [eng.trajectory(s) for s in (13, 12, 11)][::-1]
    for a, b in zip(forward, backward):
        np.testing.assert_array_equal(a, b)
    assert a.shape == (11, 2) and (a.sum(axis=1) == 40).all()
    assert not np.array_equal(forward[0], forward[1])


def test_copasi_times_its_per_run_start_once_and_it_leaves_no_trace(tmp_path, monkeypatch):
    eng = _copasi(tmp_path)
    start = eng.config()["start_seconds"]
    assert isinstance(start, float) and 0.0 <= start < 1.0
    got = eng.ensemble(3, 7)
    monkeypatch.setattr(ssa.CopasiSSA, "_time_start", lambda self: None)
    np.testing.assert_array_equal(_copasi(tmp_path).ensemble(3, 7), got)


# --------------------------------------------------------------------------- #
# A reference too long for one budget runs as chunks of its ensemble
# --------------------------------------------------------------------------- #
def _seeded_reference():
    """A reference whose trajectory i comes from seed + i alone, as every real one's."""
    class SeededRef:
        INPUT = "sbml"

        def __init__(self, *args, **kwargs):
            pass

        def ensemble(self, n, seed):
            return np.concatenate([_fake_stack(1, seed + i) for i in range(n)])

        def config(self):
            return {"load_seconds": 0.02}

    return SeededRef


def test_a_long_reference_ensemble_is_planned_as_chunks(ssa_spec, write_spec):
    ssa_spec["size"] = {"species": 2, "reactions": 4, "ssa_ms_roadrunner": 280000}
    problem = specs.load(write_spec(ssa_spec))
    correctness, _ = ssa.jobs(problem)
    # 200 trajectories of 280 s is past CHUNK_SECONDS four times over: four chunks.
    assert ssa.chunks(problem, ssa.protocol(problem))["roadrunner"] == [
        ("roadrunner.1of4", 0, 50), ("roadrunner.2of4", 50, 50),
        ("roadrunner.3of4", 100, 50), ("roadrunner.4of4", 150, 50)]
    assert "roadrunner" not in correctness.parts and "bngsim" in correctness.parts
    assert correctness.parts["roadrunner.2of4"] == pytest.approx(10.0 + 50 * 280.0)
    assert ssa.engine_budget_seconds(problem) == ssa.ENSEMBLE_BUDGET_CAP_SECONDS
    # BNGsim's ensemble is one run_replicates call and is never chunked.
    ssa_spec["size"]["ssa_ms_bngsim"] = 280000
    assert ssa.chunks(specs.load(write_spec(ssa_spec)), ssa.protocol(problem))["bngsim"] == [
        ("bngsim", 0, 200)]


def test_chunks_make_up_the_ensemble_the_whole_run_draws(monkeypatch, tmp_path, ssa_spec,
                                                         write_spec):
    from bench import results

    ssa_spec["size"] = {"species": 2, "reactions": 4, "ssa_ms_copasi": 150000}
    problem = specs.load(write_spec(ssa_spec))
    _install(monkeypatch, {"run_network": _seeded_reference(), "copasi": _seeded_reference()})
    job = ssa.jobs(problem)[0]
    names = list(job.parts)
    assert [n for n in names if n.startswith("copasi")] == ["copasi.1of3", "copasi.2of3",
                                                           "copasi.3of3"]
    ctx = _ctx(tmp_path / "w", results_dir=str(tmp_path / "res"), key="K1")
    for name in names:
        assert ssa.run_correctness(job.as_part(name), problem, {**ctx, "part": name}) == {
            "outcome": "PART_STORED"}
    rec = ssa.run_correctness(job, problem, ctx)
    assert rec["outcome"] == "PASS", rec
    assert sorted(rec["measurements"]["from_parts"]) == ["bngsim", "copasi", "run_network"]
    # The chunks, joined, are the ensemble one whole run draws from the same seeds.
    first = ssa.seed_for("copasi", 1)
    whole = _seeded_reference()().ensemble(200, first)
    joined = np.concatenate([results.read_part(tmp_path / "res", job, n, "K1")[1]["trajectory"]
                             for n in ("copasi.1of3", "copasi.2of3", "copasi.3of3")])
    assert np.array_equal(joined, whole)
    assert [c["trajectories"] for c in rec["measurements"]["references"]["copasi"]["chunks"]] \
        == [67, 67, 66]
    # And a run with nothing stored runs the chunks one after another, to the same verdicts.
    again = ssa.run_correctness(None, problem, _ctx(tmp_path / "w2"))
    assert again["verdicts"]["copasi"]["p_value"] == rec["verdicts"]["copasi"]["p_value"]
