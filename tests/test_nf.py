"""The network-free capability's own logic, with fake engines (no simulator): specs and
jobs, seeds, the references that apply, how per-engine ensembles become an outcome,
the cross-setting and same-seed records, re-scoring from stored ensembles, timing, and
the standalone references' adapters driven by stand-in executables."""

from __future__ import annotations

import json
import os
import stat
import types
from pathlib import Path

import numpy as np
import pytest

from bench import nfactions, specs
from bench.capabilities import nf, ssa

ACTIONS = 'simulate({method=>"nf",t_end=>10,n_steps=>10,seed=>4})'
PROTOCOL = {"actions": ACTIONS, "replicates": 200}


@pytest.fixture
def nf_spec(spec_data):
    spec_data["capabilities"] = ["nf"]
    spec_data["protocol"] = {"nf": dict(PROTOCOL)}
    spec_data["size"] = {"nf_events": 1000}
    return spec_data


# --------------------------------------------------------------------------- #
# Specs, jobs and planning
# --------------------------------------------------------------------------- #
def test_two_settings_each_with_a_correctness_and_a_timing_job(nf_spec, write_spec):
    problem = specs.load(write_spec(nf_spec))
    jobs = nf.jobs(problem)
    assert [(j.setting, j.kind) for j in jobs] == [
        ("nf_reject", "correctness"), ("nf_reject", "timing"),
        ("nf_exact", "correctness"), ("nf_exact", "timing")]
    c = jobs[0]
    assert c.id == "nf/toy_model/bngsim-vs-nfsim/nf_reject/correctness"
    assert jobs[1].requires == c.id and jobs[3].requires == jobs[2].id
    assert c.definition["setting"] == {"method": "nf_reject", "session": "NfsimSession"}
    assert c.definition["verdict"] == nf.VERDICT and "verdict" not in jobs[1].definition
    assert c.definition["protocol"]["seed"] == nf.DEFAULT_SEED
    assert c.definition["protocol"]["timing_replicates"] == nf.DEFAULT_TIMING_REPLICATES


def test_a_finite_network_adds_exact_ssa_references(nf_spec, write_spec):
    nf_spec["protocol"]["nf"]["netgen"] = "generate_network({overwrite=>1})"
    problem = specs.load(write_spec(nf_spec))
    assert nf.references(problem) == ["nfsim", "run_network", "bngsim_ssa"]
    assert nf.jobs(problem)[0].engines == "bngsim-vs-nfsim-run_network-bngsim_ssa"


def test_the_references_are_not_a_second_copy_of_the_engine_under_test(nf_spec, write_spec):
    # BNGsim's nf_exact is RuleMonkey, so RuleMonkey under its own driver is no reference:
    # a second copy, at whatever version, would only drift from the first at each upgrade.
    assert set(nf.REFERENCE_ENGINES) == {"nfsim", "run_network", "bngsim_ssa"}
    assert nf.ENGINE_SEED_BLOCKS == {"nf_reject": 0, "nf_exact": 1, "nfsim": 2,
                                     "run_network": 4, "bngsim_ssa": 5}
    problem = specs.load(write_spec(nf_spec))
    assert nf.references(problem) == ["nfsim"]
    c = nf.jobs(problem)[0]
    assert "reference_versions" not in c.definition
    assert "rulemonkey" not in c.engines and "rulemonkey" not in json.dumps(c.definition)


def test_a_non_bngl_source_gets_no_jobs_and_is_refused(nf_spec, write_spec):
    nf_spec["source"]["format"] = "sbml"
    with pytest.raises(specs.SpecError, match="needs a BNGL source"):
        specs.load(write_spec(nf_spec))


@pytest.mark.parametrize("change, message", [
    ({"replicates": 50}, "replicates: an integer from 100"),
    ({"timing_replicates": 0}, "timing_replicates"),
    ({"seed": -1}, "seed"),
    ({"actions": ""}, "actions: 'own'"),
    ({"actions": 'simulate({method=>"ssa",t_end=>1,n_steps=>1})'}, "not network-free"),
    ({"netgen": "simulate({})"}, "netgen"),
    ({"t_end": 5}, "unknown key 't_end'"),
])
def test_an_invalid_nf_protocol_is_refused_with_its_name(nf_spec, write_spec, change, message):
    nf_spec["protocol"]["nf"].update(change)
    with pytest.raises(specs.SpecError, match=message.replace("(", r"\(")):
        specs.load(write_spec(nf_spec))


def test_own_actions_are_accepted_by_the_spec_and_read_at_run_time(nf_spec, write_spec):
    nf_spec["protocol"]["nf"]["actions"] = "own"
    assert specs.load(write_spec(nf_spec)).protocol_for("nf")["actions"] == "own"


def test_planning_grows_with_replicates_and_events_and_the_budget_is_bounded(nf_spec,
                                                                              write_spec):
    small = specs.load(write_spec(nf_spec))
    nf_spec["protocol"]["nf"]["replicates"] = 5000
    nf_spec["size"]["nf_events"] = 10**6
    big = specs.load(write_spec(nf_spec))
    (c_small, t_small), (c_big, t_big) = nf.planning_seconds(small), nf.planning_seconds(big)
    assert c_big > 10 * c_small and t_big > t_small > 0
    assert nf.engine_budget_seconds(small) == nf.MIN_TIMEOUT_SECONDS
    assert nf.engine_budget_seconds(big) == nf.ENGINE_BUDGET_CAP_SECONDS


def test_the_pilot_specs_load_and_declare_what_they_test():
    from conftest import REPO

    problems = {p.id: p for p in specs.load_all(REPO / "problems")}
    camkii = problems["camkii_holoenzyme_activation_michalski2012_nfsim"]
    tnf = problems["tnf_tnfr1_sequential_binding_mcmillan2021"]
    # Both pilots became core members, their protocols unchanged.
    assert camkii.layer == "core"
    # The TNF pilot became the aggregation suite's finite anchor, its NF protocol unchanged;
    # it is also ss-net's bounded steady-state member (its ODE scan, not the NF protocol).
    assert tnf.layer == "core" and tnf.suites == {"nf-xml-aggregation": 3, "ss-net": 4}
    assert camkii.protocol_for("nf")["actions"] == "own"
    assert "netgen" not in camkii.protocol_for("nf")
    # The finite anchor: exact SSA on its generated network is a reference.
    assert tnf.protocol_for("nf")["netgen"].startswith("generate_network(")
    proto = nfactions.protocol(tnf.protocol_for("nf")["actions"])
    assert proto.single and proto.gml == 2147483647 and proto.phases[0].n_steps == 100


def test_every_engine_draws_from_its_own_seed_block_and_steps_never_meet():
    firsts = [nf.seed_for(name, 1) for name in nf.ENGINE_SEED_BLOCKS]
    assert len(set(firsts)) == len(firsts)
    gaps = sorted(firsts)
    assert min(b - a for a, b in zip(gaps, gaps[1:])) == nf.SEED_BLOCK
    last = nf.phase_seed(nf.seed_for("bngsim_ssa", 2**30) + specs.NF_MAX_REPLICATES,
                         nf.MAX_PHASES - 1)
    assert last < 2**31  # NFsim and run_network read a signed 32-bit seed
    assert nf.PHASE_SEED_STRIDE * nf.MAX_PHASES <= nf.SEED_BLOCK
    assert nf.PHASE_SEED_STRIDE >= specs.NF_MAX_REPLICATES


# --------------------------------------------------------------------------- #
# Which references apply
# --------------------------------------------------------------------------- #
TWO_STEP = nfactions.protocol(
    'simulate_nf({t_end=>5,n_steps=>5})\nsetParameter("k",2)\nsimulate_nf({t_end=>10,n_steps=>5})')


def test_exact_ssa_cannot_replay_a_multi_step_protocol():
    prep = {"nf": TWO_STEP, "net": Path("m.net")}
    assert nf.RunNetworkSSA.unsupported(prep).startswith("UNSUPPORTED")
    assert nf.BngsimSSA.unsupported({"nf": nfactions.protocol(ACTIONS), "net": None}) \
        .startswith("UNSUPPORTED")
    assert nf.NfsimBNG2.unsupported(prep) is None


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
    1 A 1
    2 B 2
end groups
"""
EDGE_ACTIONS = 'simulate({method=>"nf",t_end=>10,n_steps=>5})'


def _edge_prep(tmp_path):
    net = tmp_path / "netgen" / "m.net"
    net.parent.mkdir(parents=True)
    net.write_text(EDGE_NET, encoding="utf-8")
    return {"net": net, "nf": nfactions.protocol(EDGE_ACTIONS), "names": ["B", "A"]}


def test_run_network_is_answered_as_bng2pl_answers_an_edgepop(monkeypatch, tmp_path):
    # A stand-in that asks once, crashes unless BNG2.pl's reply comes, and counts
    # the replies it was given.
    script = tmp_path / "bin" / "run_network"
    script.parent.mkdir()
    script.write_text("#!/bin/sh\nulimit -c 0\necho 'edgepop: B()'\nread reply\n"
                      "[ \"$reply\" = continue ] || kill -SEGV $$\n"
                      "n=1; while read r; do n=$((n+1)); done; echo $n > replies.txt\n"
                      "out=$2\n{ echo '# time A B'; for t in 0 2 4 6 8 10; do echo \"$t 10 0\"; "
                      "done; } > $out.gdat\n")
    script.chmod(0o755)
    monkeypatch.setattr(nf.env, "run_network_bin", lambda: script)
    monkeypatch.setattr(nf.env, "run_network_launch", lambda: [])
    eng = nf.RunNetworkSSA(_edge_prep(tmp_path), tmp_path / "out" / "rn", timeout=10)
    values = eng.trajectory(7)
    # Read back by name (B, then A), in the scratch directory the job gave it.
    assert values.shape == (6, 2) and values[0].tolist() == [0.0, 10.0]
    # One reply per species and one more.
    assert (tmp_path / "out" / "replies.txt").read_text().strip() == "3"


@pytest.mark.parametrize("version, on_the_fly", [("2.9.7", ["--on-the-fly"]), ("2.9.6", [])])
def test_run_network_is_called_as_bng2pl_calls_it(monkeypatch, tmp_path, version, on_the_fly):
    monkeypatch.setattr(nf.env, "run_network_bin", lambda: Path("/bng/bin/run_network"))
    monkeypatch.setattr(nf.env, "run_network_launch", lambda: [])
    monkeypatch.setattr(nf.env, "bionetgen_identity", lambda: {"version": version})
    eng = nf.RunNetworkSSA(_edge_prep(tmp_path), tmp_path / "out" / "rn", timeout=10)
    out = str(tmp_path / "out" / "rn")
    assert eng.command(7)[:7 + len(on_the_fly)] == [
        "/bng/bin/run_network", "-o", out, "-p", "ssa", *on_the_fly, "-h", "7"]
    assert eng.config()["command"][:6 + len(on_the_fly)] == [
        "-o", "<out>", "-p", "ssa", *on_the_fly, "-h", "<seed>"]


@pytest.mark.integration
def test_the_real_run_network_completes_once_its_edgepop_is_answered(tmp_path):
    # Through BioNetGen 2.9.5, no reply makes run_network read end of file and die
    # by signal 11 (bionetgen#361). 2.9.6 completes without one. With BNG2.pl's
    # reply, every version finishes.
    import subprocess

    prep = _edge_prep(tmp_path)
    eng = nf.RunNetworkSSA(prep, tmp_path / "rn" / "rn", timeout=60)
    bare = subprocess.run(eng.command(1), stdin=subprocess.DEVNULL, capture_output=True,
                          text=True, cwd=tmp_path, check=False)
    version = tuple(int(p) for p in nf.env.bionetgen_identity()["version"].split("."))
    if version >= (2, 9, 6):
        assert bare.returncode == 0 and (tmp_path / "rn" / "rn.gdat").exists()
    else:
        assert bare.returncode == -11 and "edgepop: B()" in bare.stdout
    values = eng.trajectory(1)
    assert values.shape == (6, 2) and values[-1].sum() == 10


@pytest.mark.parametrize("n", [1, 3])
def test_bngsims_exact_ssa_reference_keeps_its_replicate_axis(fake_bngsim, n):
    prep = {"net": Path("m.net"), "names": ["B", "A"],
            "nf": nfactions.protocol('simulate({method=>"nf",t_end=>10,n_steps=>5})')}
    stack = nf.BngsimSSA(prep).ensemble(n, 7)
    assert stack.shape == (n, 6, 2)


def test_the_grid_is_every_steps_points_from_its_own_start():
    assert nf.times(TWO_STEP).tolist() == [0, 1, 2, 3, 4, 5] * 2


# --------------------------------------------------------------------------- #
# Correctness and timing, with fake engines
# --------------------------------------------------------------------------- #
N_T, N_OBS = 11, 2
NAMES = ["A", "B"]


def _fake_stack(n, seed, shift=0.0):
    rng = np.random.default_rng(seed)
    lam = 5 * np.exp(-np.linspace(0, 1, N_T))[:, None] * np.ones(N_OBS) + shift
    out = rng.poisson(lam, (n, N_T, N_OBS)).astype(float)
    out[:, 0, :] = 5.0
    return out


def _prep():
    proto = dict(PROTOCOL, seed=1, timing_replicates=8)
    return {"proto": proto, "nf": nfactions.protocol(ACTIONS), "names": NAMES,
            "xml": Path("m.xml"), "net": None, "text": "", "info": {"xml_sha256": "x"}}


def _fake_bngsim(shift=None, boom=None):
    shift = shift or {}

    class FakeBngsim:
        NAME = "bngsim"

        def __init__(self, setting, xml, proto, names, v1143_compat=False):
            if boom and setting in boom:
                raise RuntimeError(boom[setting])
            self.setting = setting
            self.split = {"initialize_seconds": 0.0, "simulate_seconds": 0.0}

        def ensemble(self, n, seed):
            self.split = {"initialize_seconds": 0.01 * n, "simulate_seconds": 0.02 * n}
            return _fake_stack(n, seed, shift.get(self.setting, 0.0))

        def config(self):
            return {"method": self.setting, "load_seconds": 0.01, **self.split}

    return FakeBngsim


def _fake_reference(shift=0.0, boom=None, unsupported=None):
    class FakeRef:
        def __init__(self, *args, **kwargs):
            self.split = {"solve_seconds": 0.0}

        @staticmethod
        def unsupported_(prep):
            return unsupported

        def ensemble(self, n, seed):
            if boom:
                raise RuntimeError(boom)
            self.split = {"solve_seconds": 0.5 * n}
            # Same-seed twin of bngsim: the same law, and the same draws per seed.
            return _fake_stack(n, seed, shift)

        def config(self):
            return {"fake": True, **self.split}

    FakeRef.unsupported = staticmethod(lambda prep: unsupported)
    return FakeRef


def _install(monkeypatch, refs, bngsim=None, applicable=None):
    monkeypatch.setattr(nf, "_prepare", lambda problem, ctx: _prep())
    monkeypatch.setattr(nf, "BngsimNF", bngsim or _fake_bngsim())
    monkeypatch.setattr(nf, "REFERENCE_ENGINES", refs)
    monkeypatch.setattr(nf, "references", lambda problem: list(applicable or refs))
    monkeypatch.setattr(nf, "_build_reference",
                        lambda name, prep, workdir, timeout: refs[name]())


def _job(setting="nf_exact", kind="correctness", engines="bngsim-vs-nfsim",
         requires=None):
    return types.SimpleNamespace(
        setting=setting, kind=kind, engines=engines, requires=requires,
        definition={"protocol": dict(PROTOCOL, seed=1),
                    "timing": {"warmup_rounds": 1, "min_rounds": 3, "max_rounds": 3,
                               "budget_seconds": 0.0}})


def _ctx(tmp_path, **kw):
    return {"workdir": str(tmp_path), "subprocess_timeout": 60, "engine_budget_seconds": 60,
            **kw}


def test_correctness_passes_and_records_the_cross_setting(monkeypatch, tmp_path):
    _install(monkeypatch, {"nfsim": _fake_reference()})
    rec = nf.run_correctness(_job("nf_exact"), None, _ctx(tmp_path))
    assert rec["outcome"] == "PASS", rec.get("verdicts")
    assert set(rec["verdicts"]) == {"nfsim"}
    for v in rec["verdicts"].values():
        assert v["passed"] and v["replicates"] == [200, 200] and "parity_core" in v
    m = rec["measurements"]
    # The other setting is drawn and compared, never scored.
    assert m["cross_setting"]["setting"] == "nf_reject"
    assert m["cross_setting"]["verdict"]["passed"]
    # nf_exact is RuleMonkey: no other copy of it is run, so there is no seed-for-seed twin.
    assert "same_seed" not in m and "rulemonkey_lineage" not in m
    arrays = rec["_trajectories"]
    assert {"bngsim", "nfsim", "cross_setting", "observables", "times"} <= set(arrays)
    assert "rulemonkey" not in arrays
    assert arrays["bngsim"].shape == (200, N_T, N_OBS)


@pytest.mark.parametrize("version, compat", [("2.0.1", False), ("1.14.3", True)])
def test_the_reject_setting_checks_its_embedding_against_nfsim(monkeypatch, tmp_path, version,
                                                                compat):
    # BNGsim's v1.14.3 compatibility mode only where the reference is NFsim 1.14.3
    # (BioNetGen 2.9.3, a comparison run); against NFsim 2 (2.9.4, 2.9.5) BNGsim as it is.
    _install(monkeypatch, {"nfsim": _fake_reference()})
    monkeypatch.setattr(nf.env, "nfsim_identity", lambda: {"version": version})
    rec = nf.run_correctness(_job("nf_reject"), None, _ctx(tmp_path))
    # The fakes draw the same per seed, so every one of the trajectories is identical.
    assert rec["measurements"]["same_seed"] == {
        "engine": "nfsim", "trajectories": 5, "identical": 5, "max_abs_difference": 0.0,
        "v1143_compat": compat}
    assert rec["measurements"]["cross_setting"]["setting"] == "nf_exact"


def test_bngsim_sampling_another_law_is_a_diff(monkeypatch, tmp_path):
    _install(monkeypatch, {"nfsim": _fake_reference()},
             bngsim=_fake_bngsim(shift={"nf_exact": 1.5}))
    rec = nf.run_correctness(_job("nf_exact"), None, _ctx(tmp_path))
    assert rec["outcome"] == "DIFF"
    assert not rec["verdicts"]["nfsim"]["passed"]
    assert not rec["measurements"]["cross_setting"]["verdict"]["passed"]


def test_the_other_setting_disagreeing_does_not_fail_this_one(monkeypatch, tmp_path):
    _install(monkeypatch, {"nfsim": _fake_reference()},
             bngsim=_fake_bngsim(shift={"nf_reject": 1.5}))
    rec = nf.run_correctness(_job("nf_exact"), None, _ctx(tmp_path))
    assert rec["outcome"] == "PASS"
    assert not rec["measurements"]["cross_setting"]["verdict"]["passed"]


@pytest.mark.parametrize("fake, key, message", [
    (_fake_reference(boom="NaN stop"), "nfsim_error", "NaN stop"),
    (_fake_reference(unsupported="UNSUPPORTED: two steps"), "nfsim_error", "UNSUPPORTED"),
])
def test_a_failing_or_unsupported_reference_is_a_reference_failure(monkeypatch, tmp_path, fake,
                                                                    key, message):
    _install(monkeypatch, {"nfsim": fake})
    rec = nf.run_correctness(_job("nf_reject"), None, _ctx(tmp_path))
    assert rec["outcome"] == "REFERENCE_FAILED"
    assert message in rec[key]
    assert "verdicts" not in rec and "same_seed" not in rec["measurements"]


FINITE = ("nfsim", "run_network", "bngsim_ssa")


def test_every_reference_agreeing_is_a_pass_and_each_is_a_verdict(monkeypatch, tmp_path):
    _install(monkeypatch, {name: _fake_reference() for name in FINITE})
    rec = nf.run_correctness(_job("nf_exact", engines="bngsim-vs-nfsim-run_network-bngsim_ssa"),
                             None, _ctx(tmp_path))
    assert rec["outcome"] == "PASS" and set(rec["verdicts"]) == set(FINITE)


@pytest.mark.parametrize("name", FINITE)
def test_any_one_reference_disagreeing_is_a_diff(monkeypatch, tmp_path, name):
    # NFsim, run_network and BNGsim's own exact SSA are each another program or
    # algorithm: a disagreement with any one of them is BNGsim's.
    _install(monkeypatch, {n: _fake_reference(shift=1.5 if n == name else 0.0)
                           for n in FINITE})
    rec = nf.run_correctness(_job("nf_exact"), None, _ctx(tmp_path))
    assert rec["outcome"] == "DIFF"
    assert [n for n, v in rec["verdicts"].items() if not v["passed"]] == [name]


def test_a_disagreement_is_a_diff_even_when_another_reference_failed(monkeypatch, tmp_path):
    # The outcome rule (DIFF is never masked).
    _install(monkeypatch, {"nfsim": _fake_reference(shift=1.5),
                           "run_network": _fake_reference(boom="crashed")})
    rec = nf.run_correctness(_job("nf_exact"), None, _ctx(tmp_path))
    assert rec["outcome"] == "DIFF"
    assert "crashed" in rec["run_network_error"]
    assert not rec["verdicts"]["nfsim"]["passed"]
    assert nf.VERDICT["outcome_rule"] == ssa.VERDICT["outcome_rule"]


def test_an_agreeing_reference_does_not_hide_a_failed_one(monkeypatch, tmp_path):
    _install(monkeypatch, {"nfsim": _fake_reference(),
                           "run_network": _fake_reference(boom="crashed")})
    rec = nf.run_correctness(_job("nf_exact"), None, _ctx(tmp_path))
    assert rec["outcome"] == "REFERENCE_FAILED" and rec["verdicts"]["nfsim"]["passed"]


@pytest.mark.parametrize("passed, errors, expected", [
    ({"nfsim": True}, {}, "PASS"),
    ({"nfsim": True, "run_network": True, "bngsim_ssa": True}, {}, "PASS"),
    ({"nfsim": False}, {}, "DIFF"),
    ({"nfsim": False, "run_network": False, "bngsim_ssa": False}, {}, "DIFF"),
    # BNGsim's own exact SSA is another algorithm: a disagreement with it is a DIFF.
    ({"nfsim": True, "run_network": True, "bngsim_ssa": False}, {}, "DIFF"),
    # A reference that failed to run is no agreement, and is never a PASS.
    ({}, {"nfsim": "NaN stop"}, "REFERENCE_FAILED"),
    ({"nfsim": True}, {"run_network": "crashed"}, "REFERENCE_FAILED"),
    ({"nfsim": True, "run_network": True}, {"bngsim_ssa": "UNSUPPORTED: two steps"},
     "REFERENCE_FAILED"),
    ({}, {}, "REFERENCE_FAILED"),
    # A disagreement is a DIFF even when another reference failed.
    ({"nfsim": False}, {"bngsim_ssa": "UNSUPPORTED: two steps"}, "DIFF"),
    ({"nfsim": True, "bngsim_ssa": False}, {"run_network": "crashed"}, "DIFF"),
])
def test_a_reference_that_ran_and_disagrees_refutes_and_all_agreeing_passes(passed, errors,
                                                                            expected):
    applicable = [*passed, *errors]
    verdicts = {name: {"passed": ok} for name, ok in passed.items()}
    assert nf.verdict_outcome(None, errors, applicable, verdicts) == expected


def test_the_rule_is_in_the_verdict_so_a_change_restales_and_rescores():
    # Rule 2 adds RuleMonkey's own refusal of a BNG XML to the set (#267).
    assert nf.VERDICT["bngsim_refusal_rule"] == 2
    assert "RuleMonkey cannot honor this BNG XML" in nf.BNGSIM_REFUSALS
    assert {k: v for k, v in nf.VERDICT.items() if k != "bngsim_refusal_rule"} == nf.SSA_VERDICT


def test_bngsim_failing_is_an_exception_and_with_every_reference_a_bad_test(monkeypatch,
                                                                             tmp_path):
    _install(monkeypatch, {"nfsim": _fake_reference(), "run_network": _fake_reference()},
             bngsim=_fake_bngsim(boom={"nf_exact": "no"}))
    rec = nf.run_correctness(_job("nf_exact"), None, _ctx(tmp_path))
    assert rec["outcome"] == "EXCEPTION" and "no" in rec["bngsim_error"]
    _install(monkeypatch, {"nfsim": _fake_reference(boom="x"),
                           "run_network": _fake_reference(boom="y")},
             bngsim=_fake_bngsim(boom={"nf_exact": "no"}))
    assert nf.run_correctness(_job("nf_exact"), None, _ctx(tmp_path))["outcome"] == "BAD_TEST"


REFUSAL = ("ParameterError: Failed to set RuleMonkey parameter 'lig': Cannot set_param during "
           "active session")


@pytest.mark.parametrize("bn_error, refs, expected", [
    # As a record written before the rule has it, and as the adapter words it now.
    (REFUSAL, {"run_network": "UNSUPPORTED: two steps"}, "UNSUPPORTED"),
    (f"RuntimeError: UNSUPPORTED: bngsim's RuleMonkeySession will not change a parameter "
     f"after initialize: {REFUSAL}", {}, "UNSUPPORTED"),
    # Every reference failing too does not make a refusal a BAD_TEST.
    (REFUSAL, {"nfsim": "x", "run_network": "y"}, "UNSUPPORTED"),
    ("RuntimeError: NFsim error in NFcore/system.cpp", {}, "EXCEPTION"),
    ("TIMEOUT: bngsim ran past its budget", {}, "TIMEOUT"),
])
def test_bngsims_own_refusal_is_unsupported_not_an_exception(bn_error, refs, expected):
    assert nf.verdict_outcome(bn_error, refs, ["nfsim", "run_network"], {}) == expected


class _RefusingSession:
    def __init__(self):
        self.calls = []

    def clear_param_overrides(self):
        pass

    def initialize(self, seed):
        self.calls.append(("initialize", seed))

    def set_param(self, name, value):
        raise ValueError(f"Failed to set RuleMonkey parameter '{name}': Cannot set_param "
                         "during active session")

    def simulate(self, t0, t1, n):
        return types.SimpleNamespace(observables=np.zeros((n, 2)), observable_names=NAMES)


def test_the_adapter_reports_the_refusal_in_bngsims_words():
    # The two-step protocol sets k between its steps; RuleMonkeySession refuses.
    eng = object.__new__(nf.BngsimNF)
    eng.setting, eng.nf, eng.names = "nf_exact", TWO_STEP, NAMES
    eng.session, eng.sets_live = _RefusingSession(), True
    eng.split = {"initialize_seconds": 0.0, "simulate_seconds": 0.0}
    with pytest.raises(RuntimeError, match=r"^UNSUPPORTED: bngsim's RuleMonkeySession .* sets k "
                                           r"before network-free step 2: .*active session"):
        eng.trajectory(7)


def test_a_refusal_rescores_to_unsupported():
    # A stored record from before the rule: EXCEPTION, its error BNGsim's own words.
    job = _job("nf_exact")
    stack = _fake_stack(20, 3)
    arrays = {"nfsim": stack, "observables": np.asarray(NAMES),
              "times": np.linspace(0.0, 10.0, N_T)}
    rec = {"outcome": "EXCEPTION", "bngsim_error": REFUSAL,
           "nfsim_error": "UNSUPPORTED: two steps", "measurements": {}}
    assert nf.rescore(job, rec, arrays)["outcome"] == "UNSUPPORTED"


def test_preparation_failure_is_a_bad_test(monkeypatch, tmp_path):
    def boom(problem, ctx):
        raise nfactions.ActionError("the action parameter_scan cannot be replayed")

    monkeypatch.setattr(nf, "_prepare", boom)
    for run in (nf.run_correctness, nf.run_timing):
        rec = run(_job(), None, _ctx(tmp_path))
        assert rec["outcome"] == "BAD_TEST" and "parameter_scan" in rec["error"]


def test_rescoring_the_stored_ensembles_reproduces_the_verdicts(monkeypatch, tmp_path):
    _install(monkeypatch, {"nfsim": _fake_reference(), "run_network": _fake_reference(boom="x")})
    job = _job("nf_exact", engines="bngsim-vs-nfsim-run_network")
    rec = nf.run_correctness(job, None, _ctx(tmp_path))
    arrays = rec.pop("_trajectories")
    update = nf.rescore(job, json.loads(json.dumps(rec, default=str)), arrays)
    assert update["outcome"] == rec["outcome"] == "REFERENCE_FAILED"
    assert "verdict_basis" not in rec and "verdict_basis" not in update
    assert json.dumps(update["verdicts"], default=str) == json.dumps(rec["verdicts"], default=str)
    assert update["measurements"]["cross_setting"]["verdict"]["p_value"] == \
        rec["measurements"]["cross_setting"]["verdict"]["p_value"]


def test_timing_interleaves_ensembles_and_splits_each_engines_time(monkeypatch, tmp_path):
    _install(monkeypatch, {"nfsim": _fake_reference()})
    rec = nf.run_timing(_job("nf_reject", "timing"), None, _ctx(tmp_path))
    m = rec["measurements"]
    assert rec["outcome"] == "PASS"
    assert set(m["times"]) == {"bngsim", "nfsim"}
    for name, t in m["times"].items():
        assert m["times_per_trajectory"][name]["median_seconds"] == pytest.approx(
            t["median_seconds"] / 8)
    assert all(r["passed"] for r in m["reproducibility"].values())
    assert m["engine_roles"] == {"bngsim": "warm, in-process (system under test)",
                                 "nfsim": "fresh subprocess"}
    assert m["solve_split"]["bngsim"] == {"initialize_seconds": 0.08, "simulate_seconds": 0.16,
                                          "solve_seconds": 0.16}
    assert m["solve_split"]["nfsim"] == {"solve_seconds": 4.0}


def test_timing_skips_a_reference_that_timed_out_in_the_correctness_job(monkeypatch, tmp_path):
    from bench.results import result_path

    corr = "nf/m/x/nf_exact/correctness"
    path = result_path(tmp_path, corr)
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"outcome": "REFERENCE_FAILED",
                                "nfsim_error": "TIMEOUT: no result within the 60 s budget"}))
    _install(monkeypatch, {"nfsim": _fake_reference()})
    rec = nf.run_timing(_job("nf_exact", "timing", requires=corr), None,
                        _ctx(tmp_path, results_dir=str(tmp_path)))
    assert set(rec["measurements"]["times"]) == {"bngsim"}
    assert rec["nfsim_error"].startswith("TIMEOUT in the correctness job")


def test_timing_skips_a_reference_that_cannot_run(monkeypatch, tmp_path):
    _install(monkeypatch, {"nfsim": _fake_reference(unsupported="UNSUPPORTED: two steps")})
    rec = nf.run_timing(_job("nf_exact", "timing"), None, _ctx(tmp_path))
    assert set(rec["measurements"]["times"]) == {"bngsim"}
    assert rec["nfsim_error"] == "UNSUPPORTED: two steps"


# --------------------------------------------------------------------------- #
# The standalone references' adapters, driven by stand-in executables
# --------------------------------------------------------------------------- #
def _exe(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    path.chmod(path.stat().st_mode | stat.S_IXUSR)
    return path


def _adapter_prep(tmp_path, actions=ACTIONS):
    xml = tmp_path / "m.xml"
    xml.write_text("<sbml/>")
    from bench import fetch

    return {"nf": nfactions.protocol(actions), "names": ["B", "A"], "xml": xml,
            "text": "begin model\nend model\n", "info": {"xml_sha256": fetch.sha256_file(xml)}}


FAKE_BNG2 = r"""#!/usr/bin/env perl
# A stand-in for BNG2.pl: reads the model's appended actions and writes, for each
# network-free step, the .gdat and XML BNG2.pl would, and NFsim's report lines.
use strict;
my $file = $ARGV[0];
open(my $in, '<', $file) or die;
my $text = do { local $/; <$in> };
my $k = 0;
while ($text =~ /simulate\w*\(\{(.*?)\}\)/g) {
    my $opts = $1;
    my ($suffix) = $opts =~ /suffix=>"([^"]+)"/;
    my ($seed) = $opts =~ /seed=>(\d+)/;
    my ($n) = $opts =~ /n_steps=>(\d+)/;
    open(my $g, '>', "model_$suffix.gdat") or die;
    print $g "# time B A\n";
    for my $i (0 .. $n) { print $g "$i ", $seed % 1000, " ", $i * 2, "\n"; }
    close $g;
    open(my $x, '>', "model_$suffix.xml") or die;
    print $x "<sbml/>";
    close $x;
    print "full command: $ENV{BNGPATH}/bin/NFsim -xml ./model_$suffix.xml -o ./model_$suffix.gdat -seed $seed -cb\n";
    print "   You just simulated 100 reactions in 0.5s\n";
    print "done.  Total CPU time: 0.75s\n";
    $k++;
}
exit 0;
"""


def test_nfsim_adapter_runs_bng2pl_on_the_protocol_and_reads_each_step(tmp_path, monkeypatch):
    bng = tmp_path / "bng"
    _exe(bng / "BNG2.pl", FAKE_BNG2)
    _exe(bng / "bin" / "NFsim", "#!/bin/sh\nexit 0\n")
    monkeypatch.setenv("BNGPATH", str(bng))
    monkeypatch.setattr(nf.env, "run_network_launch", lambda: [])
    monkeypatch.setattr(nf.env, "nfsim_identity", lambda: {"version": "1.14.3"})
    prep = _adapter_prep(tmp_path, 'simulate_nf({t_end=>4,n_steps=>4,get_final_state=>1})\n'
                                   'setParameter("k",2)\nsimulate_nf({t_end=>8,n_steps=>2})')
    ref = nf.NfsimBNG2(prep, tmp_path / "work", timeout=60)
    stack = ref.ensemble(2, 20_000_001)
    assert stack.shape == (2, 5 + 3, 2)
    # Each step's own seed (the later one 10**6 on), read back by name: B then A.
    assert stack[0, 0].tolist() == [1.0, 0.0] and stack[0, 5].tolist() == [1.0, 0.0]
    assert stack[1, 1].tolist() == [2.0, 2.0]
    bngl = (tmp_path / "work" / "run" / "model.bngl").read_text()
    assert 'setParameter("k",2)' in bngl and 'seed=>21000002' in bngl
    assert ref.split == {"nfsim_simulate_cpu_seconds": 2.0, "nfsim_total_cpu_seconds": 3.0,
                         "reactions": 400}
    cfg = ref.config()
    assert cfg["xml_matches_harness"] is True
    assert cfg["nfsim_command"] == "NFsim -xml model_nfp0.xml -o model_nfp0.gdat -seed <seed> -cb"
    assert str(tmp_path) not in json.dumps(cfg)


def test_nfsim_adapter_reports_a_nan_stop_as_the_known_gap(tmp_path, monkeypatch):
    bng = tmp_path / "bng"
    _exe(bng / "BNG2.pl", FAKE_BNG2.replace('" ", $i * 2,', '" ", ($i > 1 ? "nan" : $i),'))
    monkeypatch.setenv("BNGPATH", str(bng))
    monkeypatch.setattr(nf.env, "run_network_launch", lambda: [])
    ref = nf.NfsimBNG2(_adapter_prep(tmp_path), tmp_path / "work", timeout=60)
    with pytest.raises(RuntimeError, match="nfsim#115"):
        ref.trajectory(5)


def test_nfsim_adapter_names_bng2pls_error(tmp_path, monkeypatch):
    bng = tmp_path / "bng"
    _exe(bng / "BNG2.pl", "#!/usr/bin/env perl\nprint \"ABORT: no such parameter\\n\"; exit 1;\n")
    monkeypatch.setenv("BNGPATH", str(bng))
    monkeypatch.setattr(nf.env, "run_network_launch", lambda: [])
    ref = nf.NfsimBNG2(_adapter_prep(tmp_path), tmp_path / "work", timeout=60)
    with pytest.raises(RuntimeError, match="ABORT: no such parameter"):
        ref.trajectory(5)


# A stand-in for BNG2.pl's writeXML on a model seeding A() at 19.703 through a
# parameter, as BNG2.pl writes it; a setConcentration("A()",N) before it sets N in
# the XML, as BNG2.pl's concentration array does.
FAKE_WRITEXML = r"""#!/usr/bin/env perl
use strict;
my $file = $ARGV[0];
open(my $in, '<', $file) or die;
my $text = do { local $/; <$in> };
exit 0 unless $text =~ /writeXML\(\)/;
my $conc = "A0";
$conc = $1 if $text =~ /setConcentration\("A\(\)",(\d+)\)/;
open(my $x, '>', "model.xml") or die;
print $x qq{<sbml xmlns="http://www.sbml.org/sbml/level3"><model><ListOfParameters>}
  . qq{<Parameter id="A0" type="Constant" value="19.703" expr="19.703"/></ListOfParameters>}
  . qq{<ListOfSpecies><Species id="S1" concentration="$conc" name="A()"/>}
  . qq{<Species id="S2" concentration="0" name="B()"/></ListOfSpecies>}
  . qq{<ListOfObservables><Observable id="O1" name="B" type="Molecules"/>}
  . qq{<Observable id="O2" name="A" type="Molecules"/></ListOfObservables></model></sbml>};
close $x;
exit 0;
"""


def test_every_nf_job_names_its_model_preparation(nf_spec, write_spec):
    for j in nf.jobs(specs.load(write_spec(nf_spec))):
        assert j.definition["model_preparation"] == nf.COUNT_ROUNDING


def test_a_fractional_seed_is_rounded_half_up_for_every_engine(tmp_path, monkeypatch):
    # NFsim 2.0.1 truncated 19.703 to 19, BNGsim rounded it to 20: every engine is
    # given 20, by BNG2.pl's own setConcentration, and the record says so.
    bng = tmp_path / "bng"
    _exe(bng / "BNG2.pl", FAKE_WRITEXML)
    monkeypatch.setenv("BNGPATH", str(bng))
    model = tmp_path / "m.bngl"
    model.write_text("begin model\nend model\n")
    monkeypatch.setattr(nf.fetch, "model_file", lambda source, cache: model)
    problem = types.SimpleNamespace(protocol_for=lambda cap: dict(PROTOCOL), source={})
    monkeypatch.setattr(nf, "protocol", lambda p: {**PROTOCOL, "seed": 1})
    prep = nf._prepare(problem, {"workdir": str(tmp_path / "w"), "subprocess_timeout": 60,
                                 "cache_dir": str(tmp_path)})
    assert prep["info"]["model_preparation"] == {"rule": nf.COUNT_ROUNDING, "rounded": [
        {"index": 1, "species": "A()", "from": 19.703, "to": 20}]}
    # BNGsim's sessions read this XML ...
    assert nf.seed_counts(prep["xml"]) == [("A()", 20.0), ("B()", 0.0)]
    assert prep["info"]["xml_sha256"] == nf.fetch.sha256_file(prep["xml"])
    # ... and BNG2.pl, driving NFsim, sets the same count before the protocol.
    assert prep["seed_sets"] == 'setConcentration("A()",20)\n'
    _exe(bng / "BNG2.pl", FAKE_BNG2)
    monkeypatch.setattr(nf.env, "run_network_launch", lambda: [])
    ref = nf.NfsimBNG2(prep, tmp_path / "work", timeout=60)
    ref.trajectory(5)
    bngl = (tmp_path / "work" / "run" / "model.bngl").read_text()
    assert bngl.index('setConcentration("A()",20)') < bngl.index("simulate(")


def test_whole_seed_counts_leave_the_model_as_it_is(tmp_path):
    xml = tmp_path / "m.xml"
    xml.write_text('<sbml><model><ListOfSpecies><Species id="S1" concentration="25" '
                   'name="A()"/></ListOfSpecies></model></sbml>')
    out, sets, record, seconds = nf.whole_seed_counts("", None, xml, tmp_path / "w", timeout=1)
    assert (out, sets, record, seconds) == (xml, "", {"rule": nf.COUNT_ROUNDING, "rounded": []},
                                            0.0)


def test_observable_names_come_from_the_xml_in_order(tmp_path):
    xml = tmp_path / "m.xml"
    xml.write_text('<sbml xmlns="http://www.sbml.org/sbml/level3"><model><ListOfObservables>'
                   '<Observable id="O1" name="Obs_U" type="Molecules"/>'
                   '<Observable id="O2" name="Obs_P" type="Species"/>'
                   '</ListOfObservables></model></sbml>')
    assert nf.observable_names(xml) == ["Obs_U", "Obs_P"]
    assert os.path.exists(xml)


def test_a_timeout_kills_bng2s_children_too(tmp_path):
    """BNG2.pl runs NFsim as its own child; a trajectory that runs out of time must not
    leave NFsim running once BNG2.pl is killed (bench #329)."""
    import os
    import subprocess
    import time

    from bench.capabilities import _common

    pidfile = tmp_path / "child.pid"
    script = f"sleep 60 & echo $! > {pidfile}; wait"
    with pytest.raises(subprocess.TimeoutExpired):
        _common.run_tree(["bash", "-c", script], timeout=1.0)
    child = int(pidfile.read_text())
    for _ in range(50):
        try:
            os.kill(child, 0)
        except ProcessLookupError:
            break
        time.sleep(0.1)
    else:
        os.kill(child, 9)
        pytest.fail("the grandchild outlived the timeout")
    done = _common.run_tree(["bash", "-c", "echo out; echo err >&2; exit 3"], timeout=10)
    assert (done.returncode, done.stdout, done.stderr) == (3, "out\n", "err\n")


def test_bng2s_tree_stays_in_the_workers_process_group(tmp_path):
    """A worker killed as a group (bench.runner's killpg) must take BNG2.pl with it, so
    run_tree does not move the child to a group of its own."""
    import os

    from bench.capabilities import _common

    done = _common.run_tree(["bash", "-c", "ps -o pgid= -p $$"], timeout=10)
    assert int(done.stdout.split()[0]) == os.getpgrp()
