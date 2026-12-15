"""The N_p sweep's sharded forward gradient (bench.capabilities.sens_np_shard, issue #67):
its jobs and keys, its spec, its layout of shards and groups, the shards' processes, how
a core count's groups combine in the report, and (integration) the sharded gradient
against the closed form of tests/test_sens_np_closed_form.py."""
from __future__ import annotations

import copy
import os
import time

import numpy as np
import pytest
import test_sens_np_closed_form as cf
import yaml

from bench import gather, jobs as jobs_mod, specs
from bench.capabilities import sens, sens_np, sens_np_shard as shard, sens_sbml

FROEHLICH = cf.Path(__file__).resolve().parents[1] / "problems" / "core" / \
    "pan_cancer_drug_response_froehlich2018.yaml"
PROBLEM = "sens/pan_cancer_drug_response_froehlich2018/bngsim-vs-amici"
AUTO_CORRECTNESS = ("sens/pan_cancer_drug_response_froehlich2018/bngsim-vs-amici-fd_roadrunner/"
                    "auto/correctness")
# The sharded jobs' ids, spelled out: at most 27 shards a node, so C cores are
# ceil(C / 27) groups, worked by hand: 2 to 16 cores one, 32 two, 64 three, 128 five
# (128 / 27 = 4.7), 256 ten (9.5), 512 nineteen (18.96), 1,024 thirty-eight (37.9): 81.
SHARDED = [f"{PROBLEM}/course-shard-np=4088-cores={c}-group={g}of{n}/timing"
           for c, n in ((2, 1), (4, 1), (8, 1), (16, 1), (32, 2), (64, 3), (128, 5), (256, 10),
                        (512, 19), (1024, 38)) for g in range(1, n + 1)]


def _froehlich() -> specs.Problem:
    return specs.load(FROEHLICH)


@pytest.fixture
def froehlich_with(tmp_path):
    """Froehlich's spec with its sens protocol changed by ``edit``."""
    def load(edit):
        data = yaml.safe_load(FROEHLICH.read_text(encoding="utf-8"))
        edit(data["protocol"]["sens"])
        d = tmp_path / "problems"
        d.mkdir(exist_ok=True)
        path = d / FROEHLICH.name
        path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
        return specs.load(path)
    return load


# --------------------------------------------------------------------------- #
# Layout: shards and groups
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("n_p, cores, want", [
    (4088, 20, [205] * 8 + [204] * 12),   # 20 * 204 = 4080: 8 left over
    (4088, 80, [52] * 8 + [51] * 72),     # 80 * 51 = 4080
    (4088, 60, [69] * 8 + [68] * 52),     # 60 * 68 = 4080
    (4, 3, [2, 1, 1]),
    (4, 4, [1, 1, 1, 1]),
    (5, 1, [5]),
])
def test_the_layout_cuts_the_subset_into_one_shard_per_core(n_p, cores, want):
    # Worked by hand: divmod(n_p, cores), the larger shards first.
    assert shard.layout(n_p, cores) == want


@pytest.mark.parametrize("n_p, cores", [(3, 4), (4, 0), (0, 0)])
def test_no_layout_has_more_cores_than_parameters_or_none(n_p, cores):
    with pytest.raises(ValueError):
        shard.layout(n_p, cores)


@pytest.mark.parametrize("cores, node_cpus, want", [
    (20, 27, [20]), (27, 27, [27]), (28, 27, [14, 14]), (40, 27, [20, 20]),
    (60, 27, [20, 20, 20]), (80, 27, [27, 27, 26]), (3, 2, [2, 1]),
])
def test_the_groups_hold_at_most_node_cpus_shards_each_as_even_as_can_be(cores, node_cpus, want):
    assert shard.group_counts(cores, node_cpus) == want
    starts = [shard.group_shards(cores, node_cpus, g)[0] for g in range(1, len(want) + 1)]
    assert starts == [sum(want[:i]) for i in range(len(want))]


def test_the_groups_cover_every_shard_once_in_order():
    names = [f"p{i}" for i in range(4088)]
    pieces = shard.split(names, shard.layout(4088, 80))
    got = []
    for g in range(1, 4):
        first, count = shard.group_shards(80, 27, g)
        got += [p for piece in pieces[first:first + count] for p in piece]
    assert got == names


def test_split_refuses_sizes_that_do_not_add_up():
    with pytest.raises(ValueError):
        shard.split(["a", "b", "c"], [2, 2])


@pytest.mark.parametrize("value", [
    "course-shard-np=4088-cores=80-group=0of3", "course-shard-np=4088-cores=80-group=4of3",
    "course-shard-np=10-cores=20-group=1of1", "course-shard-np=4088-cores=80",
    "course-np=4088", "course-shard-np=4088-cores=80-group=1of3x",
])
def test_a_malformed_setting_is_refused(value):
    with pytest.raises(ValueError):
        shard.parse_setting(value)


def test_a_setting_reads_back_as_written():
    s = shard.setting(4088, 80, 2, 3)
    assert s == "course-shard-np=4088-cores=80-group=2of3"
    assert shard.parse_setting(s) == (4088, 80, 2, 3)
    assert shard.is_shard_setting(s) and not sens_np.is_sweep_setting(s)


# --------------------------------------------------------------------------- #
# Jobs and keys
# --------------------------------------------------------------------------- #
def test_froehlich_gets_one_job_per_core_count_and_group():
    p = _froehlich()
    mine = shard.jobs(p)
    assert [j.id for j in mine] == SHARDED
    assert {(j.kind, j.engines, j.requires, j.opt_in) for j in mine} == {
        (jobs_mod.TIMING, "bngsim-vs-amici", AUTO_CORRECTNESS, "course-shard-np=")}
    # After the auto jobs and the sweep's points.
    every = sens.jobs(p)
    assert [j.id for j in every[-len(SHARDED):]] == SHARDED
    assert every[:-len(SHARDED)] == sens_sbml.jobs(p) + sens_np.jobs(p)
    d = mine[-1].definition
    assert d["rows"] == ["bngsim_sharded_gradient", "amici_adjoint"]
    assert d["timing"] == sens.TIMING_PROTOCOL  # rounds, though 4,088 > ROUNDS_MAX_NP
    # The last group of 1,024: 36 groups of 27 and 2 of 26, the larger first, so it
    # starts at 36 * 27 + 26 = 998 and holds 26.
    assert len(mine) == 81
    assert d["sweep"]["shards"] == {"first": 998, "count": 26}


def test_only_a_pattern_with_course_shard_np_runs_the_sharded_jobs():
    every = jobs_mod.jobs_for([_froehlich()])

    def ids(patterns, **kw):
        return [j.id for j in jobs_mod.select(every, patterns, **kw)]
    assert not set(SHARDED) & set(ids(None))
    assert not set(SHARDED) & set(ids(["froehlich2018"]))
    # The sweep's own point does not take them, nor they it.
    assert ids(["course-np=4088/"]) == [AUTO_CORRECTNESS, f"{PROBLEM}/course-np=4088/timing"]
    # Selection lists jobs by kind, then id: group=10of38 before group=1of38.
    assert ids(["course-shard-np=4088-cores=1024-"]) == [AUTO_CORRECTNESS, *sorted(SHARDED[-38:])]
    # The hyphen ends the core count: 2 takes neither 256 nor 512.
    assert ids(["course-shard-np=4088-cores=2-"]) == [AUTO_CORRECTNESS, SHARDED[0]]
    assert ids(["course-shard-np="]) == [AUTO_CORRECTNESS, *sorted(SHARDED)]


def test_the_shard_block_leaves_every_other_jobs_key_as_it_was(froehlich_with):
    with_block = {j.id: j.definition for j in sens.jobs(_froehlich())}
    without = {j.id: j.definition
               for j in sens.jobs(froehlich_with(lambda s: s["np_sweep"].pop("shard")))}
    assert set(with_block) - set(without) == set(SHARDED)
    for job_id, d in without.items():
        assert with_block[job_id] == d, job_id


def test_a_sharded_jobs_key_changes_with_its_own_inputs_only(froehlich_with):
    base = {j.id: j.definition for j in shard.jobs(_froehlich())}

    def edited(edit):
        return {j.id: j.definition for j in shard.jobs(froehlich_with(edit))}
    # Another core count added: the others' keys unchanged.
    more = edited(lambda s: s["np_sweep"]["shard"]["cores"].append(2048))
    assert all(more[k] == v for k, v in base.items())
    # Fewer shards a node: new groups, new keys, also for 16 cores, one group either way.
    fewer = edited(lambda s: s["np_sweep"]["shard"].update(node_cpus=20))
    sixteen = f"{PROBLEM}/course-shard-np=4088-cores=16-group=1of1/timing"
    assert fewer[sixteen] != base[sixteen]
    # 1,024 / 20 = 51.2: 52 groups.
    assert f"{PROBLEM}/course-shard-np=4088-cores=1024-group=52of52/timing" in fewer


@pytest.mark.parametrize("edit, message", [
    (lambda s: s.update(shard=[1]), "shard: a mapping of points, cores and node_cpus"),
    (lambda s: s["shard"].pop("node_cpus"), "shard: a mapping of points, cores and node_cpus"),
    (lambda s: s["shard"].update(size=75), "shard: a mapping of points, cores and node_cpus"),
    (lambda s: s["shard"].update(cores=[40, 20]), "shard.cores: must increase"),
    (lambda s: s["shard"].update(cores=[0]), "shard.cores: a non-empty list"),
    (lambda s: s["shard"].update(points=[5000]), "shard.points: 5000 is more than the 4088"),
    (lambda s: s["shard"].update(points=[50]), "shard.cores: 1024 cores is more than the 50"),
    (lambda s: s["shard"].update(node_cpus=0), "shard.node_cpus: a positive integer"),
])
def test_a_bad_shard_block_is_refused(froehlich_with, edit, message):
    with pytest.raises(specs.SpecError, match=message):
        froehlich_with(lambda s: edit(s["np_sweep"]))


def test_a_jobs_plan_follows_its_largest_shard():
    p = _froehlich()
    plans = {j.setting: j.est_seconds for j in shard.jobs(p)}
    # More cores, smaller shards, a shorter job; every group of 1,024 planned alike
    # (their largest shard is the layout's, 4: 4,088 / 1,024 = 3.99).
    first = [plans[shard.setting(4088, c, 1, n)] for c, n in
             ((2, 1), (4, 1), (8, 1), (16, 1), (32, 2), (64, 3), (128, 5), (256, 10),
              (512, 19), (1024, 38))]
    assert first == sorted(first, reverse=True) and len(set(first)) == len(first)
    assert {plans[shard.setting(4088, 1024, g, 38)] for g in range(1, 39)} == {first[-1]}
    # Each job fits a one-day allocation on its own; the 81 together do not, so they are
    # packed one to a unit (bench.slurm.units), not one after another.
    assert max(plans.values()) < 24 * 3600 < sum(plans.values())
    assert first[-1] < sens_np.planning_seconds(p, 4088) / 5


def test_a_shard_arm_is_the_arm_cut_to_its_parameters():
    class Petab:
        def output_model(self, states, names):
            return ("output model", tuple(states), tuple(names))
    grid = [0.1, 1.0]
    arm = {"params": ["a", "b", "c", "d"], "values": np.array([1.0, 2.0, 3.0, 4.0]),
           "scales": np.array([10.0, 20.0, 30.0, 40.0]), "states": ["X", "Y"],
           "petab": Petab(), "grid": grid, "output_model": "the whole arm's"}
    got = shard.shard_arm(arm, ["b", "d"])
    assert got["params"] == ["b", "d"]
    np.testing.assert_array_equal(got["values"], [2.0, 4.0])
    np.testing.assert_array_equal(got["scales"], [20.0, 40.0])
    assert got["output_model"] == ("output model", ("X", "Y"), ("b", "d"))
    assert got["grid"] is grid and got["petab"] is arm["petab"]
    # The arm itself is left whole.
    assert arm["params"] == ["a", "b", "c", "d"] and len(arm["values"]) == 4


def test_a_groups_agreement_is_scaled_by_the_whole_gradient():
    # Worked by hand: the group holds parameters 2 and 3; the adjoint's whole gradient,
    # semi-scaled (scales all 1 but parameter 1's, 2), is [10, -40, 1.1, 2.0], largest
    # 40. The group differs from it by 0.1 at parameter 2: 0.1 / 40 = 0.0025 (not 0.1 /
    # 2.0, the group's own largest).
    got = shard.group_agreement(np.array([1.0, 2.0]), np.array([10.0, -20.0, 1.1, 2.0]),
                                [2, 3], np.array([1.0, 2.0, 1.0, 1.0]))
    assert got["max_rel_difference"] == pytest.approx(0.0025)
    assert got["n_parameters"] == 2


# --------------------------------------------------------------------------- #
# The node: alone, enough CPUs
# --------------------------------------------------------------------------- #
def test_the_shards_take_the_jobs_cpus_but_its_own(monkeypatch):
    monkeypatch.setattr(os, "sched_setaffinity", lambda *a: None, raising=False)
    monkeypatch.setattr(shard, "cpu_socket", lambda cpu: None)  # no topology: number order
    assert shard.shard_cpus({"cpus": [7, 4, 5, 6], "pinned_cpu": 5}) == ([4, 6, 7], True)
    # Not pinned: the first CPU is left for the job.
    assert shard.shard_cpus({"cpus": [7, 4, 5, 6], "pinned_cpu": None}) == ([5, 6, 7], True)


@pytest.mark.parametrize("layout", ["halves", "alternating"])
def test_a_group_takes_the_sockets_in_turn(monkeypatch, layout):
    """A 28-CPU node of two sockets, numbered by halves (0-13, 14-27) or alternately
    (even, odd); the job on CPU 0. Worked by hand: the 27 left are 13 on CPU 0's socket
    and 14 on the other, so a group of 20 takes 10 on each, one of 27 all of them, and
    the order starts with the lowest CPU of each socket."""
    def socket(cpu):
        return cpu // 14 if layout == "halves" else cpu % 2
    monkeypatch.setattr(os, "sched_setaffinity", lambda *a: None, raising=False)
    monkeypatch.setattr(shard, "cpu_socket", socket)
    monkeypatch.setattr(shard, "cpu_core", lambda cpu: cpu)  # one thread a core
    got, pinned = shard.shard_cpus({"cpus": list(range(28)), "pinned_cpu": 0})
    assert pinned and sorted(got) == list(range(1, 28))
    assert got[:4] == ([1, 14, 2, 15] if layout == "halves" else [2, 1, 4, 3])
    for n, want in ((20, [10, 10]), (26, [13, 13]), (27, [13, 14])):
        on = [socket(c) for c in got[:n]]
        assert sorted([on.count(0), on.count(1)]) == want, n
    # Where no CPU's core can be read, the same order: the sockets in turn alone.
    monkeypatch.setattr(shard, "cpu_core", lambda cpu: None)
    assert shard.shard_cpus({"cpus": list(range(28)), "pinned_cpu": 0})[0] == got


@pytest.mark.parametrize("layout", ["adjacent", "split"])
def test_on_a_node_of_two_threads_a_core_every_core_gets_a_shard_first(monkeypatch, layout):
    """Two sockets of 4 cores, 2 threads a core: 16 CPUs, the job on CPU 0. "adjacent":
    a core's threads are CPUs 2k and 2k+1, socket 0 holding 0-7; "split" (as Linux often
    numbers them): CPUs 0-7 are the first threads of the 8 cores, alternating sockets,
    and 8-15 their second threads. Worked by hand: 7 cores have no thread taken (the
    job's core has one), so the first 7 shards each get a core of their own, 3 on the
    job's socket and 4 on the other, and none shares the job's core; the next 8 are
    second threads."""
    if layout == "adjacent":
        def socket(cpu):
            return cpu // 8

        def core(cpu):
            return (cpu % 8) // 2
        first = [2, 8, 4, 10, 6, 12, 14]
    else:
        def socket(cpu):
            return cpu % 2

        def core(cpu):
            return (cpu % 8) // 2
        first = [2, 1, 4, 3, 6, 5, 7]
    monkeypatch.setattr(os, "sched_setaffinity", lambda *a: None, raising=False)
    monkeypatch.setattr(shard, "cpu_socket", socket)
    monkeypatch.setattr(shard, "cpu_core", core)
    got, _ = shard.shard_cpus({"cpus": list(range(16)), "pinned_cpu": 0})
    assert sorted(got) == list(range(1, 16))
    assert got[:7] == first
    cores = [(socket(c), core(c)) for c in got[:7]]
    assert len(set(cores)) == 7 and (socket(0), core(0)) not in cores
    assert [socket(c) for c in got[:7]].count(socket(0)) == 3


def test_with_no_cpu_affinity_the_shards_are_counted_not_pinned(monkeypatch):
    monkeypatch.delattr(os, "sched_setaffinity", raising=False)
    monkeypatch.setattr(os, "cpu_count", lambda: 8)
    assert shard.shard_cpus({"cpus": None}) == ([None] * 7, False)


def _job(cores=3, group=1, groups=2):
    return jobs_mod.Job("sens", "p", "bngsim-vs-amici", shard.setting(4, cores, group, groups),
                        jobs_mod.TIMING)


class Reached(BaseException):
    """Raised where a refused job must not get: not an Exception, so no handler of the
    job's swallows it."""


@pytest.fixture
def no_work(monkeypatch):
    """Fails the test if a job gets as far as reading its problem."""
    def refuse(*_a, **_k):
        raise Reached("the job did its work instead of refusing")
    monkeypatch.setattr(sens_sbml, "prepare", refuse)


def test_a_job_that_does_not_run_alone_refuses_the_sharded_row(decay_sharded, no_work,
                                                               tmp_path):
    with pytest.raises(RuntimeError, match="does not run alone"):
        shard.run(_job(), decay_sharded, {"workdir": str(tmp_path), "alone": False})
    # Alone, it goes on to its work.
    with pytest.raises(Reached):
        shard.run(_job(), decay_sharded, {"workdir": str(tmp_path), "alone": True,
                                          "cpus": None})


def test_a_job_with_fewer_cpus_than_its_shards_refuses(decay_sharded, no_work, tmp_path,
                                                       monkeypatch):
    # 3 cores at 2 a node: group 1 of 2 runs 2 shards.
    monkeypatch.setattr(shard, "shard_cpus", lambda ctx: ([None] * 1, False))
    with pytest.raises(RuntimeError, match="group 1 of 2 runs 2 shards, and the job has 1 CPUs"):
        shard.run(_job(), decay_sharded, {"workdir": str(tmp_path), "alone": True})
    # With 2 it goes on to its work.
    monkeypatch.setattr(shard, "shard_cpus", lambda ctx: ([None] * 2, False))
    with pytest.raises(Reached):
        shard.run(_job(), decay_sharded, {"workdir": str(tmp_path), "alone": True})


def test_a_setting_whose_groups_disagree_with_the_spec_is_refused(decay_sharded, no_work,
                                                                   tmp_path):
    with pytest.raises(ValueError, match="3 cores make 2 groups at 2 a node, not 1"):
        shard.run(_job(3, 1, 1), decay_sharded, {"workdir": str(tmp_path), "alone": True})


def test_the_worker_tells_the_job_whether_it_runs_alone_and_its_cpus(tmp_path, spec_data,
                                                                     write_spec, monkeypatch):
    from conftest import BNGSIM

    from bench import env, worker
    from bench.capabilities import CAPABILITIES

    problems = tmp_path / "problems"
    problem = specs.load(write_spec(spec_data, directory=problems))
    job = next(j for j in jobs_mod.jobs_for([problem]) if j.kind == jobs_mod.CORRECTNESS)
    seen = []
    monkeypatch.setattr(CAPABILITIES[job.capability], "run",
                        lambda job, problem, ctx: seen.append(dict(ctx)) or {"outcome": "PASS"})
    fp = {"bngsim": BNGSIM.fingerprint, "bionetgen": {"version": "2.9.3", "sha256": "c" * 64},
          "harness": env.harness_identity()}
    monkeypatch.setattr(env, "fingerprint", lambda *, timing: fp)
    monkeypatch.setattr(env, "environment", lambda: {"harness": env.harness_identity()})
    for k, v in env.SINGLE_THREAD_ENV.items():
        monkeypatch.setenv(k, v)
    monkeypatch.setenv("BNGSIM_CODEGEN_CACHE_DIR", str(tmp_path / "unused"))
    monkeypatch.delenv("BENCH_CPU", raising=False)  # never pin the test's own process
    args = ["--job", job.id, "--problems", str(problems),
            "--results", str(tmp_path / "results"), "--cache", str(tmp_path / "cache")]
    assert worker.main(args) == 0
    assert worker.main([*args, "--alone"]) == 0
    want = sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None
    assert [(c["alone"], c["cpus"], c["pinned_cpu"]) for c in seen] == [
        (False, want, None), (True, want, None)]


# --------------------------------------------------------------------------- #
# The shards' processes, with rows that need no engine
# --------------------------------------------------------------------------- #
VALUES = {"a": 1.0, "b": 2.0, "c": 3.0, "d": 4.0}
BURN = 0.05  # CPU seconds each shard spends on each condition


class FakeRow:
    """A row over ``names``: each condition burns BURN CPU seconds; the gradient is each
    parameter's value times (1 + the conditions run), the llh 1.5 (plus ``llh_shift``)."""

    def __init__(self, names, fail=None, llh_shift=0.0, pause=0.0):
        self.names, self.fail, self.llh_shift = names, fail, llh_shift
        self.pause = pause  # wall seconds slept in each condition and in finish
        self.output_seconds = 0.0
        self.ran = 0

    def start(self):
        return {"seen": []}

    def condition(self, state, k):
        if self.fail == ("raise", k):
            raise ValueError("boom")
        if self.fail == ("die", k):
            os._exit(3)
        if self.fail == ("hang", k):
            time.sleep(120)
        time.sleep(self.pause)
        t = time.process_time()
        while time.process_time() - t < BURN:
            pass
        state["seen"].append(k)
        self.ran += 1

    def finish(self, state):
        time.sleep(self.pause)
        return (np.array([VALUES[n] * (1 + len(state["seen"])) for n in self.names]),
                1.5 + self.llh_shift)

    def config(self):
        affinity = sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None
        return {"names": self.names, "pid": os.getpid(), "affinity": affinity,
                "conditions_run": self.ran}


def _makers(parts, fails=None, shifts=None, pause=0.0):
    fails, shifts = fails or {}, shifts or {}
    return [lambda i=i, part=part: FakeRow(part, fails.get(i), shifts.get(i, 0.0), pause)
            for i, part in enumerate(parts)]


def _gone(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return True
    return False


def test_the_sharded_gradient_is_the_shards_pieces_in_order_and_their_cpu_summed():
    parts = [["a", "b"], ["c"], ["d"]]
    pool = shard.ShardPool(_makers(parts, shifts={2: 1e-3}), [None] * 3, pin=False)
    try:
        pids = {c["config"]["pid"] for c in pool.ready}
        assert len(pids) == 3 and os.getpid() not in pids
        row = shard.ShardedRow(pool, [2, 1, 1])
        state = row.start()
        row.condition(state, 0)
        row.condition(state, 1)
        grad, llh = row.finish(state)
        # Each shard's own engine, as it is after the runs, not as it was built.
        assert [c["config"]["conditions_run"] for c in pool.ready] == [0, 0, 0]
        after = pool.ask("config")
        assert [c["conditions_run"] for c in after] == [2, 2, 2]
        assert [c["names"] for c in after] == parts
    finally:
        pool.close()
    # Two conditions: each value times 3, in the subset's order a, b, c, d.
    np.testing.assert_array_equal(grad, [3.0, 6.0, 9.0, 12.0])
    assert llh == 1.5 and state["llh_spread"] == pytest.approx(1e-3)
    # Every shard's CPU counts: three shards of BURN each, per condition.
    assert all(c >= 3 * BURN for c in state["cpu"]) and len(state["cpu"]) == 2
    assert all(len(s) == 3 and min(s) >= BURN * 0.99 for s in state["shard_seconds"])
    assert all(_gone(p) for p in pool.pids)


@pytest.mark.parametrize("fail, message", [
    (("raise", 1), r"condition: shard 1: ValueError: boom"),
    (("die", 1), r"condition: shard 1 died \(exit code 3\)"),
])
def test_a_shard_that_fails_fails_the_row_and_every_shard_stops(fail, message):
    pool = shard.ShardPool(_makers([["a"], ["b"], ["c"]], fails={1: fail}), [None] * 3, pin=False)
    try:
        row = shard.ShardedRow(pool, [1, 1, 1])
        state = row.start()
        row.condition(state, 0)
        with pytest.raises(RuntimeError, match=message):
            row.condition(state, 1)
    finally:
        pool.close()
    assert all(_gone(p) for p in pool.pids)


def test_a_shard_that_hangs_times_out_and_is_killed(monkeypatch):
    monkeypatch.setattr(shard, "STOP_SECONDS", 0.5)
    pool = shard.ShardPool(_makers([["a"], ["b"]], fails={0: ("hang", 0)}), [None] * 2, pin=False)
    t0 = time.monotonic()
    try:
        row = shard.ShardedRow(pool, [1, 1], timeout=1.0)
        state = row.start()
        with pytest.raises(TimeoutError, match=r"shard\(s\) \[0\] did not answer in 1 s"):
            row.condition(state, 0)
    finally:
        pool.close()
    assert time.monotonic() - t0 < 30
    assert all(_gone(p) for p in pool.pids)


def test_the_trial_is_bounded_as_a_whole_not_request_by_request():
    """The shards sleep 0.6 s in the condition and 0.6 s in finish. Each request alone is
    within a budget of 1.0 s; the trial as a whole (about 1.25 s, the condition's CPU and
    the pipes included) is not: it must time out in finish, with no shard left. With a
    budget of 5 s it passes."""
    pool = shard.ShardPool(_makers([["a"], ["b"]], pause=0.6), [None] * 2, pin=False)
    try:
        row = shard.ShardedRow(pool, [1, 1])
        with pytest.raises(TimeoutError, match=r"finish: shard\(s\) \[0, 1\] did not answer"):
            shard._trial(row, 1.0)
        assert row.timeout is None
    finally:
        pool.close()
    assert all(_gone(p) for p in pool.pids)
    pool = shard.ShardPool(_makers([["a"], ["b"]], pause=0.6), [None] * 2, pin=False)
    try:
        row = shard.ShardedRow(pool, [1, 1])
        found = shard._trial(row, 5.0)
        assert found["gradient_length"] == 2 and row.timeout is None
    finally:
        pool.close()


def test_a_shard_that_cannot_build_fails_the_pool_and_no_shard_is_left(monkeypatch):
    forked = []
    real_fork = os.fork

    def fork():
        pid = real_fork()
        if pid:
            forked.append(pid)
        return pid
    monkeypatch.setattr(os, "fork", fork)

    def broken():
        raise OSError("no engine")
    makers = _makers([["a"], ["b"]]) + [broken]
    with pytest.raises(RuntimeError, match="build: shard 2: OSError: no engine"):
        shard.ShardPool(makers, [None] * 3, pin=False)
    assert len(forked) == 3 and all(_gone(p) for p in forked)


def test_the_row_refuses_pieces_of_the_wrong_size():
    pool = shard.ShardPool(_makers([["a", "b"], ["c"]]), [None] * 2, pin=False)
    try:
        row = shard.ShardedRow(pool, [1, 2])
        state = row.start()
        with pytest.raises(RuntimeError, match=r"returned \[2, 1\] gradient components"):
            row.finish(state)
    finally:
        pool.close()


@pytest.mark.skipif(not hasattr(os, "sched_setaffinity") or len(
    os.sched_getaffinity(0) if hasattr(os, "sched_getaffinity") else ()) < 3,
    reason="needs CPU affinity and 3 CPUs")
def test_each_shard_is_pinned_to_its_own_cpu():
    cpus = sorted(os.sched_getaffinity(0))[1:3]
    pool = shard.ShardPool(_makers([["a"], ["b"]]), cpus, pin=True)
    try:
        assert [c["config"]["affinity"] for c in pool.ready] == [[cpus[0]], [cpus[1]]]
        assert [c["cpu"] for c in pool.ready] == cpus
    finally:
        pool.close()


# --------------------------------------------------------------------------- #
# Report: a core count's groups combined
# --------------------------------------------------------------------------- #
def test_the_combined_round_is_the_slowest_group_condition_by_condition():
    a = [[1.0, 5.0], [2.0, 4.0], [9.0, 9.0]]
    b = [[3.0, 1.0], [1.0, 6.0]]
    # Rounds paired in order; b has two, so a's third is left out.
    np.testing.assert_array_equal(shard.combine([a, b]), [[3.0, 5.0], [2.0, 6.0]])
    with pytest.raises(ValueError):
        shard.combine([a, [[1.0]]])


def _group_row(group, groups, rounds, adj=150.0, adj_rounds=None, core=None, agree=1e-9,
               current=True, cores=40, adjoint=True):
    """A group's gathered row; ``adjoint`` False: its adjoint was dropped, as ``run``
    records it (no adjoint figures, no agreement)."""
    m = {"sweep": {
        "n_p": 4088, "rounds_skipped": 2,
        "shards": {"cores": cores, "group": group, "groups": groups,
                   "all_sizes": shard.layout(4088, cores)},
        "per_condition_seconds": {
            "bngsim_sharded_gradient": [[99.0, 99.0], [99.0, 99.0], *rounds],
            "amici_adjoint": [[0.0, 0.0], [0.0, 0.0], *(adj_rounds or [[adj / 2] * 2] * 3)]},
        "per_condition_core_seconds": {"bngsim_sharded_gradient":
                                       [[0.0, 0.0], [0.0, 0.0], *(core or rounds)]},
        "sum_of_condition_medians": {"amici_adjoint": {"seconds": adj, "ci_low": adj * 0.9,
                                                       "ci_high": adj * 1.1}},
        "core_seconds": {"amici_adjoint": {"seconds": adj}},
        "agreement": {"amici_adjoint": {"max_rel_difference": agree}},
        "sharded": True}}
    if not adjoint:
        s = m["sweep"]
        for k in ("per_condition_seconds", "sum_of_condition_medians", "core_seconds",
                  "agreement"):
            s[k].pop("amici_adjoint", None)
    return {"problem": "p", "outcome": "PASS", "current": current,
            **sens.report_fields("timing", m)}


def test_gather_reports_a_core_count_from_all_its_groups():
    g1 = _group_row(1, 2, [[10.0, 20.0], [12.0, 18.0], [11.0, 19.0]], adj=150.0,
                    adj_rounds=[[70.0, 80.0], [72.0, 78.0], [71.0, 79.0]], agree=1e-9)
    g2 = _group_row(2, 2, [[14.0, 16.0], [9.0, 21.0], [13.0, 17.0]], adj=160.0,
                    adj_rounds=[[75.0, 85.0], [77.0, 83.0], [76.0, 84.0]], agree=3e-9)
    # Worked by hand. Combined rounds: [14, 20], [12, 21], [13, 19]; per-condition
    # medians 13 and 20: 33 s. Core-seconds: the groups summed, [24, 36], [21, 39],
    # [24, 36]: medians 24 and 36, 60. Conditions in parallel: each combined round's
    # slowest condition, 20, 21, 19: median 20. Adjoint: the groups' 150 and 160, median
    # 155; in parallel, each group's slowest condition's median, 79 and 84: 81.5.
    c = shard.combined([g1["shard"], g2["shard"]])
    assert c["wall"]["seconds"] == pytest.approx(33.0)
    assert c["core_seconds"] == pytest.approx(60.0)
    assert c["parallel"]["wall"]["seconds"] == pytest.approx(20.0)
    assert c["adjoint"] == 155.0 and c["adjoint_range"] == (150.0, 160.0)
    assert c["parallel"]["adjoint"] == pytest.approx(81.5)
    assert c["agreement"] == 3e-9
    text = "\n".join(sens.report_lines("timing", [g2, g1]))
    assert "| 4088 | 40 | 2 | 102-103 | 33 [" in text
    assert "| 155 (150-160) | 0.213 | 60 | 155 | 3.0e-09 | 80 | 20 | 2 | 81.5 | yes |" in text
    # Not in the sweep's table nor the auto jobs' gradient table.
    assert "Gradient cost against the number of parameters" not in text
    assert gather._gradient_table([g1, g2]) == []


def test_a_core_count_with_a_group_missing_says_which():
    g1 = _group_row(1, 3, [[10.0, 20.0]] * 3, cores=80)
    g3 = _group_row(3, 3, [[10.0, 20.0]] * 3, cores=80)
    text = "\n".join(sens.report_lines("timing", [g1, g3]))
    assert "| 4088 | 80 | 3 | 51-52 | groups 2 of 3 not passed |" in text


def test_a_core_count_whose_groups_timed_different_numbers_of_conditions_says_so():
    """60 cores' group 2 re-run after the arm went from 2 conditions to 3, groups 1 and 3
    not yet (the odd group in the middle, so a check of only the first and last group
    misses it): that core count's line says so, and the rest of the table still renders.
    Worked by hand: 20 cores, one group of rounds [10, 20], is 10 + 20 = 30 s."""
    g1 = _group_row(1, 3, [[10.0, 20.0]] * 3, cores=60)
    g2 = _group_row(2, 3, [[10.0, 20.0, 30.0]] * 3, cores=60)
    g3 = _group_row(3, 3, [[10.0, 20.0]] * 3, cores=60)
    g20 = _group_row(1, 1, [[10.0, 20.0]] * 3, cores=20)
    text = "\n".join(sens.report_lines("timing", [g1, g2, g3, g20]))
    assert ("| 4088 | 60 | 3 | 68-69 | groups timed different numbers of conditions "
            "(2, 3) |") in text
    assert "| 4088 | 20 | 1 | 204-205 | 30 [" in text


def test_a_figure_that_leaves_out_a_group_says_how_many():
    """Group 2's adjoint was dropped and the group still passed. Worked by hand: the
    adjoint is the median of groups 1 and 3 (150 and 160: 155, range 150-160) and the
    agreement the worse of theirs (3e-9), each over 2 of the 3 groups."""
    rounds = [[10.0, 20.0]] * 3
    g1 = _group_row(1, 3, rounds, adj=150.0, agree=1e-9, cores=80)
    g2 = _group_row(2, 3, rounds, cores=80, adjoint=False)
    g3 = _group_row(3, 3, rounds, adj=160.0, agree=3e-9, cores=80)
    c = shard.combined([g["shard"] for g in (g1, g2, g3)])
    assert (c["groups"], c["adjoint_groups"], c["agreement_groups"]) == (3, 2, 2)
    text = "\n".join(sens.report_lines("timing", [g1, g2, g3]))
    assert "| 155 (150-160) [2 of 3 groups] |" in text
    assert "| 3.0e-09 [2 of 3 groups] |" in text
    # With every group's adjoint, the cells name no count.
    g2 = _group_row(2, 3, rounds, adj=155.0, agree=2e-9, cores=80)
    text = "\n".join(sens.report_lines("timing", [g1, g2, g3]))
    assert "groups]" not in text and "| 155 (150-160) |" in text


def test_gather_knows_the_sharded_row():
    assert gather.SENS_QUANTITIES["bngsim_sharded_gradient"] == gather.LLH_GRADIENT
    m = {"bngsim": {"codegen_seconds": 260.0, "load_seconds": 3.0},
         "engine_roles": {"bngsim_sharded_gradient": "warm", "amici_adjoint": "warm"},
         "references": {"amici_adjoint": {"load_seconds": 2.0, "codegen_seconds": 900.0}}}
    pre = gather._sens_presim(m)
    assert pre["bngsim_sharded_gradient"]["codegen_seconds"] == 260.0
    assert pre["amici_adjoint"]["codegen_seconds"] == 900.0


# --------------------------------------------------------------------------- #
# Integration: the sharded gradient against the closed form
# --------------------------------------------------------------------------- #
@pytest.fixture
def decay_sharded(tmp_path, monkeypatch):
    """The closed-form problem of test_sens_np_closed_form with a shard block: N_p 4 on
    4 cores (four shards of 1), 3 cores (shards of 2, 1, 1) and 1 core, at most 2 shards
    a node: 4 cores as 2 groups of 2, 3 as groups of 2 and 1."""
    spec = copy.deepcopy(cf.SPEC)
    spec["protocol"]["sens"]["np_sweep"]["shard"] = {"points": [4], "cores": [1, 3, 4],
                                                     "node_cpus": 2}
    monkeypatch.setattr(cf, "SPEC", spec)
    problem, files = cf.build_problem(tmp_path)
    monkeypatch.setattr(sens_sbml, "_fetch_petab", lambda *_: files)
    return problem


@pytest.mark.integration
@pytest.mark.parametrize("cores, group, groups, names", [
    (1, 1, 1, [["k0", "k1", "k2", "k3"]]),
    (3, 1, 2, [["k0", "k1"], ["k2"]]),
    (3, 2, 2, [["k3"]]),
    (4, 2, 2, [["k2"], ["k3"]]),
])
def test_each_groups_gradient_is_the_closed_forms_over_its_parameters(
        decay_sharded, tmp_path, monkeypatch, cores, group, groups, names):
    """Tolerances as in test_sens_np_closed_form: a forward row's gradient is good to
    some 1e-8 of its largest component at rtol 1e-10, so 1e-6; the adjoint's 1e-5. A
    shard's piece out of order, the wrong group's parameters, or a wrong scale is off by
    order one."""
    pytest.importorskip("bngsim")
    pytest.importorskip("amici.sim.sundials")
    if hasattr(os, "sched_getaffinity") and len(os.sched_getaffinity(0)) >= 3:
        ctx_cpus = sorted(os.sched_getaffinity(0))  # pinned, as on a node
    else:
        ctx_cpus = None
        monkeypatch.setattr(shard, "shard_cpus", lambda ctx: ([None] * 2, False))
    job = next(j for j in shard.jobs(decay_sharded)
               if j.setting == shard.setting(4, cores, group, groups))
    rec = shard.run(job, decay_sharded, {"workdir": str(tmp_path), "alone": True,
                                         "cpus": ctx_cpus, "pinned_cpu": None,
                                         "engine_budget_seconds": 600})
    assert rec["outcome"] == "PASS", {k: v for k, v in rec.items() if k != "measurements"}
    assert not [k for k in rec if k.endswith("_error")]
    m = rec["measurements"]
    sweep = m["sweep"]
    s = sweep["shards"]
    assert s["names"] == names and s["sizes"] == [len(n) for n in names]
    assert (s["group"], s["groups"], s["cores"]) == (group, groups, cores)
    if ctx_cpus is not None:
        assert s["pinned"] and len(set(s["cpus"])) == len(names)
    subset = cf.SUBSETS[4]
    assert m["parameters"]["names"] == subset
    mine = [p for part in names for p in part]
    want_llh, want_grad, _ = cf.closed_form(cf.SAMPLED_CONDITIONS, subset)
    scale = np.array([cf.K[p] for p in subset])
    peak = float(np.max(np.abs(want_grad * scale)))
    idx = [subset.index(p) for p in mine]
    got = np.array(sweep["gradients"]["bngsim_sharded_gradient"])
    assert np.max(np.abs((got - want_grad[idx]) * scale[idx])) <= 1e-6 * peak, got.tolist()
    adj = np.array(sweep["gradients"]["amici_adjoint"])
    assert np.max(np.abs((adj - want_grad) * scale)) <= 1e-5 * peak, adj.tolist()
    assert sweep["llh"]["bngsim_sharded_gradient"] == pytest.approx(want_llh, rel=1e-6, abs=1e-6)
    assert s["llh_spread"] <= 1e-6 * max(1.0, abs(want_llh))
    assert sweep["agreement"]["amici_adjoint"]["max_rel_difference"] < 1e-5
    # How the first shard's engine ran: its counters, not the job's unrun copy's.
    assert m["bngsim"]["solver_stats"] is not None and m["bngsim"]["linear_solver"]
    assert all(c["solver_stats"] is not None for c in s["configs"])
    # The time is the sweep's statistic over the measured rounds; the core-seconds too.
    skip = sweep["rounds_skipped"]
    assert skip == 1 + m["repetitions"]["warmup_rounds"]
    for name in shard.ROWS:
        per = np.array(sweep["per_condition_seconds"][name])
        assert per.shape == (skip + m["repetitions"]["rounds"], 2)
        assert sweep["sum_of_condition_medians"][name]["seconds"] == pytest.approx(
            float(np.median(per[skip:], axis=0).sum()), rel=1e-12)
        core = np.array(sweep["per_condition_core_seconds"][name])
        assert sweep["core_seconds"][name]["seconds"] == pytest.approx(
            float(np.median(core[skip:], axis=0).sum()), rel=1e-12)
    assert len(s["per_condition_shard_seconds"]) == skip + m["repetitions"]["rounds"]
    assert all(len(cond) == len(names) for ev in s["per_condition_shard_seconds"] for cond in ev)
    assert len(s["build_seconds"]) == len(names) and s["parallel_build_seconds"] > 0
    # Every shard built its own engine, the first included (a handed-over engine takes
    # microseconds; a warm load of even this model, milliseconds).
    assert min(s["build_seconds"]) > 1e-3, s["build_seconds"]
    assert m["bngsim"]["codegen_seconds"] is not None
    assert all(r["passed"] for r in m["reproducibility"].values())
