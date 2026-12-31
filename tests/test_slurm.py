"""`bench submit`: Slurm settings, packing jobs into array tasks, and the batch
script.

The packing oracle is a simulation of the runner itself: each free worker takes
the next job in list order, correctness jobs first, then timing jobs. Every
packed task must finish inside the allocation by that simulation, which is
independent of the bound the packer uses. The batch script is checked by
running it with bash, with a stand-in for bench that records what it was given.
"""

from __future__ import annotations

import dataclasses
import heapq
import json
import os
import random
import stat
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest
import yaml
from conftest import REPO

from bench import cli, jobs, results, slurm, specs
from bench.jobs import CORRECTNESS, TIMING, Job

# --- time limits ------------------------------------------------------------


@pytest.mark.parametrize(
    "text, seconds",
    [("30", 1800), ("600", 36000), ("5:30", 330), ("10:00:00", 36000),
     ("1-0", 86400), ("1-12", 129600), ("2-03:04", 2 * 86400 + 3 * 3600 + 4 * 60),
     ("0-00:00:45", 45), ("36:00:00", 129600)],
)
def test_slurm_time_limit_formats(text, seconds):
    assert slurm.parse_time_limit(text) == seconds


@pytest.mark.parametrize("text", ["", "1h", "10:60:00", "1:2:3:4", "-5", "0", "00:00",
                                  "1-2:60", "5:60", "UNLIMITED"])
def test_bad_time_limits_are_refused(text):
    with pytest.raises(ValueError):
        slurm.parse_time_limit(text)


# --- settings ----------------------------------------------------------------

MINIMAL = {"time_limit": "1:00:00", "cpus_per_task": 8}


def test_committed_example_config_is_valid():
    cfg = slurm.load_config(REPO / "slurm.example.yaml")
    assert cfg.time_limit_seconds == 36000
    assert cfg.capacity_seconds == 36000 - cfg.margin_seconds - cfg.startup_seconds
    # The example must not name any real partition or account.
    assert cfg.partition is cfg.account is cfg.qos is cfg.constraint is None


def test_minimal_config_takes_the_defaults():
    cfg = slurm.validate_config(dict(MINIMAL))
    assert (cfg.timing_workers, cfg.bench, cfg.setup) == (1, "pixi run --frozen bench", ())


def test_unquoted_yaml_time_limit_is_refused(tmp_path):
    # YAML 1.1 reads 10:00:00 as the base-60 integer 36000, which Slurm would
    # take as 36000 minutes.
    p = tmp_path / "slurm.yaml"
    p.write_text("time_limit: 10:00:00\ncpus_per_task: 8\n")
    assert yaml.safe_load(p.read_text())["time_limit"] == 36000
    with pytest.raises(slurm.ConfigError, match="quoted string"):
        slurm.load_config(p)


@pytest.mark.parametrize(
    "change, message",
    [
        ({"cpus_per_task": 0}, "cpus_per_task must be a positive integer"),
        ({"cpus_per_task": True}, "cpus_per_task must be a positive integer"),
        ({"timing_workers": 1.5}, "timing_workers must be a positive integer"),
        ({"partition": "a b"}, "partition 'a b' is not a plain Slurm value"),
        ({"partition": "x\n#SBATCH --account=y"}, "partition"),
        ({"account": "$(touch /tmp/x)"}, "account"),
        ({"constraint": "'cpu'"}, "constraint"),
        ({"extra_sbatch": ["--mail-type=END; rm -rf ~"]}, "extra_sbatch"),
        ({"extra_sbatch": ["-x"]}, "extra_sbatch"),
        ({"extra_sbatch": "--exclusive"}, "extra_sbatch must be a list"),
        ({"setup": ["module load a\nmodule load b"]}, "spans more than one line"),
        ({"bench": ""}, "bench must be a one-line command"),
        ({"exclusive": "yes"}, "exclusive must be true or false"),
        ({"margin_seconds": -1}, "margin_seconds"),
        ({"time_limit": "5"}, "leaves no time for jobs"),
        ({"colour": "red"}, "unknown key 'colour'"),
        ({"cpus_per_task": None}, "cpus_per_task is required"),
    ],
)
def test_bad_settings_are_refused_with_their_name(change, message):
    with pytest.raises(slurm.ConfigError, match=message.replace("$", r"\$").replace("(", r"\(")):
        slurm.validate_config({**MINIMAL, **change})


def test_every_bad_setting_is_reported_at_once():
    with pytest.raises(slurm.ConfigError) as err:
        slurm.validate_config({**MINIMAL, "cpus_per_task": 0, "partition": "a b"})
    assert len(err.value.problems) == 2


def test_missing_config_points_at_the_example(tmp_path):
    with pytest.raises(slurm.ConfigError, match="slurm.example.yaml"):
        slurm.load_config(tmp_path / "slurm.yaml")


# --- packing -----------------------------------------------------------------


def _greedy(costs: list[float], workers: int) -> float:
    """Makespan when each free worker takes the next cost in list order."""
    if not costs:
        return 0.0
    free = [0.0] * workers
    end = 0.0
    for c in costs:
        start = heapq.heappop(free)
        heapq.heappush(free, start + c)
        end = max(end, start + c)
    return end


def simulate(task_jobs: list[Job], cfg: slurm.SlurmConfig) -> float:
    """How long the runner takes on one task: all correctness jobs, then all
    timing jobs, each phase in list order."""
    c = [j.est_seconds for j in task_jobs if j.kind == CORRECTNESS]
    t = [j.est_seconds for j in task_jobs if j.kind == TIMING]
    return _greedy(c, cfg.cpus_per_task) + _greedy(t, cfg.timing_workers)


@pytest.mark.parametrize("seed", range(20))
def test_phase_bound_is_never_below_the_runners_makespan(seed):
    rng = random.Random(seed)
    costs = [rng.expovariate(1 / 100) for _ in range(rng.randint(1, 60))]
    w = rng.randint(1, 16)
    assert slurm.phase_bound(costs, w) >= _greedy(costs, w) - 1e-9


def test_phase_bound_on_one_worker_is_the_sum():
    assert slurm.phase_bound([3.0, 4.0, 5.0], 1) == 12.0


def make_jobs(costs: list[tuple[float, float | None]]) -> list[Job]:
    """One problem per (correctness cost, timing cost or None), in runner order."""
    corr, timing = [], []
    for i, (c, t) in enumerate(costs):
        cj = Job("ode", f"p{i:03d}", "a-vs-b", "auto", CORRECTNESS, est_seconds=c)
        corr.append(cj)
        if t is not None:
            timing.append(Job("ode", f"p{i:03d}", "a-vs-b", "auto", TIMING,
                              est_seconds=t, requires=cj.id))
    return corr + timing


def cfg_with(**kw) -> slurm.SlurmConfig:
    base = {"time_limit": "20", "cpus_per_task": 1, "margin_seconds": 100,
            "startup_seconds": 100}  # 1000 s for jobs
    return slurm.validate_config({**base, **kw})


@pytest.mark.parametrize("seed", range(15))
def test_every_packed_task_finishes_inside_the_allocation(seed):
    rng = random.Random(seed)
    cfg = cfg_with(time_limit="2:00:00", cpus_per_task=rng.choice([1, 4, 16, 64]),
                   timing_workers=rng.choice([1, 2]))
    costs = [(rng.uniform(5, 300), rng.choice([None, rng.uniform(10, 600)]))
             for _ in range(rng.randint(1, 200))]
    js = make_jobs(costs)
    packing = slurm.pack(js, cfg)
    packed = [j.id for t in packing.tasks for j in t.jobs]
    assert sorted(packed) == sorted(j.id for j in js)  # each job exactly once
    assert not packing.long
    for t in packing.tasks:
        assert simulate(t.jobs, cfg) <= cfg.capacity_seconds + 1e-9
        assert t.bound(cfg) <= cfg.capacity_seconds + 1e-9
        # a timing job is in the same task as the correctness job it requires
        ids = {j.id for j in t.jobs}
        assert all(j.requires in ids for j in t.jobs if j.requires)
        # correctness jobs come first, as the runner runs them
        kinds = [j.kind for j in t.jobs]
        assert kinds == sorted(kinds, key=jobs.KINDS.index)


def test_packing_known_answer():
    # 10 correctness jobs of 400 s, one worker, 1000 s per task: two per task.
    packing = slurm.pack(make_jobs([(400.0, None)] * 10), cfg_with())
    assert [len(t.jobs) for t in packing.tasks] == [2] * 5


def test_parallel_workers_share_a_task():
    # 64 jobs of 100 s on 64 workers take 100 s: one task.
    packing = slurm.pack(make_jobs([(100.0, None)] * 64), cfg_with(cpus_per_task=64))
    assert len(packing.tasks) == 1


def test_a_problem_too_long_for_one_allocation_is_set_aside():
    js = make_jobs([(100.0, 950.0), (100.0, 100.0)])
    packing = slurm.pack(js, cfg_with())
    assert [[j.problem for j in u] for u in packing.long] == [["p000", "p000"]]
    assert [j.problem for t in packing.tasks for j in t.jobs] == ["p001", "p001"]


def test_timing_jobs_whose_correctness_result_is_current_pack_on_their_own():
    # One problem's correctness job (50 s) and three timing jobs that require it (450 s
    # each), one worker, 1000 s a task. Worked by hand: submitted together they are one
    # unit of 50 + 3 * 450 = 1400 s, too long for a task. With the correctness result
    # current (the correctness job not submitted), each timing job is a unit of its own:
    # two fit a task (900 s), the third has one of its own.
    corr = Job("sens", "p000", "a-vs-b", "auto", CORRECTNESS, est_seconds=50.0)
    timing = [Job("sens", "p000", "a-vs-b", f"point={k}", TIMING, est_seconds=450.0,
                  requires=corr.id) for k in (1, 2, 3)]
    assert slurm.units([corr, *timing]) == [[corr, *timing]]
    assert slurm.units(timing) == [[j] for j in timing]
    together = slurm.pack([corr, *timing], cfg_with())
    assert not together.tasks and len(together.long) == 1
    assert {j.id for j in together.long[0]} == {j.id for j in [corr, *timing]}
    alone = slurm.pack(timing, cfg_with())
    assert not alone.long and sorted(len(t.jobs) for t in alone.tasks) == [1, 2]
    assert sorted(j.id for t in alone.tasks for j in t.jobs) == sorted(j.id for j in timing)
    # A timing job of another problem whose correctness job is submitted stays with it.
    other = make_jobs([(100.0, 200.0)])
    mixed = slurm.units([*timing, *other])
    assert mixed == [[timing[0]], [timing[1]], [timing[2]], other]
    # Two timing jobs too long for a task, of one problem: two units, one problem.
    longer = [dataclasses.replace(j, est_seconds=1200.0) for j in timing[:2]]
    long_units = slurm.pack(longer, cfg_with()).long
    assert len(long_units) == 2 and slurm.problems_in(long_units) == 1


def test_a_task_size_below_the_allocation_gives_more_shorter_tasks():
    # 160 jobs of 100 s on 16 workers fill two 1000 s tasks; capped at 250 s, a task
    # holds 25 at most, so they spread over seven.
    js = make_jobs([(100.0, None)] * 160)
    cfg = cfg_with(cpus_per_task=16)
    assert len(slurm.pack(js, cfg).tasks) == 2
    capped = slurm.pack(js, cfg, task_seconds=250.0)
    assert len(capped.tasks) > 2 and all(t.bound(cfg) <= 250.0 for t in capped.tasks)
    assert capped.task_seconds == 250.0
    # A unit longer than the task size has a task of its own; 1 s gives each its own.
    js = make_jobs([(600.0, None), (100.0, None), (100.0, None)])
    assert [len(t.jobs) for t in slurm.pack(js, cfg, task_seconds=300.0).tasks] == [1, 2]
    assert [len(t.jobs) for t in slurm.pack(js, cfg, task_seconds=1.0).tasks] == [1, 1, 1]


@pytest.mark.parametrize("seed", range(10))
def test_a_spread_packing_fits_the_nodes_and_is_never_longer(seed):
    rng = random.Random(seed)
    cfg = cfg_with(time_limit="10:00:00", cpus_per_task=rng.choice([4, 16, 36]))
    js = make_jobs([(rng.uniform(5, 3000), rng.choice([None, rng.uniform(10, 600)]))
                    for _ in range(rng.randint(20, 300))])
    nodes = rng.randint(2, 12)
    full, spread = slurm.pack(js, cfg), slurm.pack_spread(js, cfg, nodes)
    assert sorted(j.id for t in spread.tasks for j in t.jobs) == sorted(j.id for j in js)
    longest = max(t.bound(cfg) for t in spread.tasks)
    assert longest <= max(t.bound(cfg) for t in full.tasks) + 1e-6
    if len(full.tasks) < nodes:
        assert len(spread.tasks) <= nodes
    for t in spread.tasks:
        assert simulate(t.jobs, cfg) <= t.bound(cfg) + 1e-9 <= cfg.capacity_seconds + 1e-6


def test_spreading_over_more_nodes_shortens_the_longest_task():
    js = make_jobs([(1000.0, None)] * 360)  # 100 core-hours of 1000 s jobs
    cfg = cfg_with(time_limit="10:00:00", cpus_per_task=36)
    full = slurm.pack(js, cfg)
    spread = slurm.pack_spread(js, cfg, 8)
    assert len(full.tasks) < len(spread.tasks) <= 8
    assert max(t.bound(cfg) for t in spread.tasks) < 0.5 * max(t.bound(cfg) for t in full.tasks)
    # Never shorter than the longest unit, and the allocation's packing when it takes
    # the nodes already.
    one = make_jobs([(5000.0, None)] + [(10.0, None)] * 10)
    assert max(t.bound(cfg) for t in slurm.pack_spread(one, cfg, 8).tasks) >= 5000.0
    assert len(slurm.pack_spread(js, cfg, 1).tasks) == len(full.tasks)


def test_a_spread_on_a_long_allocation_keeps_its_tasks_to_a_cap():
    # A 2-day allocation spread over one node would pack 30 h of work into one task; capped
    # at a 10-hour allocation's fill, it comes in waves, so a raised throttle helps.
    cfg = cfg_with(time_limit="2-00:00:00", cpus_per_task=1)
    js = make_jobs([(1800.0, None)] * 60)  # 30 h of 30-minute timing units
    assert len(slurm.pack_spread(js, cfg, 1).tasks) == 1
    cap = 9.8 * 3600
    capped = slurm.pack_spread(js, cfg, 1, task_seconds=cap)
    assert len(capped.tasks) == 4 and all(t.bound(cfg) <= cap for t in capped.tasks)
    assert sorted(j.id for t in capped.tasks for j in t.jobs) == sorted(j.id for j in js)
    # Over 4 nodes, one wave of four tasks; over 6, the least fill that takes 6 tasks.
    assert len(slurm.pack_spread(js, cfg, 4, task_seconds=cap).tasks) == 4
    six = slurm.pack_spread(js, cfg, 6, task_seconds=cap)
    assert len(six.tasks) == 6 and max(t.bound(cfg) for t in six.tasks) <= 5.5 * 3600
    # A unit longer than the cap has a task of its own, and every other task keeps to the
    # cap still; without a cap nothing changes.
    big = make_jobs([(20 * 3600.0, None)] + [(3600.0, None)] * 40)
    for nodes in (2, 4, 7):
        tasks = slurm.pack_spread(big, cfg, nodes, task_seconds=cap).tasks
        assert sorted(len(t.jobs) for t in tasks if t.bound(cfg) > cap) == [1]
        assert sorted(j.id for t in tasks for j in t.jobs) == sorted(j.id for j in big)
    assert [len(t.jobs) for t in slurm.pack_spread(js, cfg, 3).tasks] == \
        [len(t.jobs) for t in slurm.pack_spread(js, cfg, 3, task_seconds=None).tasks]


def test_more_work_than_the_nodes_hold_at_once_runs_in_whole_waves():
    # 25 full tasks' worth on 12 nodes: three waves at the allocation's fill leave the
    # last wave one task; filled less, three whole waves end sooner.
    cfg = cfg_with(time_limit="10:00:00", cpus_per_task=1)
    js = make_jobs([(3000.0, None)] * 11 * 25)  # 25 tasks of 11 jobs fill 33000 s each
    full = slurm.pack(js, cfg)
    spread = slurm.pack_spread(js, cfg, 12)

    def makespan(p):
        return sum(sorted((t.bound(cfg) for t in p.tasks), reverse=True)[::12])
    assert len(full.tasks) == 25 and makespan(spread) < makespan(full)
    assert len(spread.tasks) % 12 == 0 or len(spread.tasks) <= 36


def test_units_past_a_set_aside_bound_are_left_out_and_named():
    js = make_jobs([(900.0, None), (100.0, 50.0), (2000.0, None)])
    packing = slurm.pack(js, cfg_with(), set_aside_seconds=500.0)
    assert [[j.problem for j in u] for u in packing.set_aside] == [["p000"]]
    assert [[j.problem for j in u] for u in packing.long] == [["p002"]]
    assert [j.problem for t in packing.tasks for j in t.jobs] == ["p001", "p001"]


# --- which jobs are submitted -------------------------------------------------

FPS = {
    CORRECTNESS: {"bngsim": {"build_commit": "abc"}},
    TIMING: {"bngsim": {"build_commit": "abc"}, "node_type": "login node"},
}


def record(res_dir, job, outcome, fp):
    results.write_result(res_dir, job, {"outcome": outcome, "key": results.freshness_key(job, fp),
                                        "key_parts": results.key_parts(job, fp)})


@pytest.fixture
def pair():
    js = make_jobs([(10.0, 20.0)])
    return js[0], js[1]


def test_only_jobs_without_a_current_result_are_submitted(tmp_path, pair):
    c, t = pair
    assert slurm.to_run([c, t], tmp_path, FPS) == [c, t]  # nothing yet: both
    record(tmp_path, c, "PASS", FPS[CORRECTNESS])
    assert slurm.to_run([c, t], tmp_path, FPS) == [t]  # correctness current
    record(tmp_path, t, "PASS", FPS[TIMING])
    assert slurm.to_run([c, t], tmp_path, FPS) == []


def test_timing_job_behind_a_failed_correctness_job_is_not_submitted(tmp_path, pair):
    c, t = pair
    record(tmp_path, c, "DIFF", FPS[CORRECTNESS])
    assert slurm.to_run([c, t], tmp_path, FPS) == []


def test_stale_correctness_resubmits_its_timing_job_too(tmp_path, pair):
    c, t = pair
    old = {CORRECTNESS: {"bngsim": {"build_commit": "old"}},
           TIMING: {"bngsim": {"build_commit": "old"}, "node_type": "login node"}}
    record(tmp_path, c, "PASS", old[CORRECTNESS])
    record(tmp_path, t, "PASS", old[TIMING])
    assert slurm.to_run([c, t], tmp_path, FPS) == [c, t]


# --- one kind of job only (bench submit --kind) ----------------------------------


def test_kind_correctness_packs_no_timing_job(tmp_path, pair):
    c, t = pair
    assert slurm.to_run([c, t], tmp_path, FPS, kind=CORRECTNESS) == [c]
    record(tmp_path, c, "PASS", FPS[CORRECTNESS])
    assert slurm.to_run([c, t], tmp_path, FPS, kind=CORRECTNESS) == []


def test_kind_timing_runs_only_timing_jobs_whose_correctness_is_current(tmp_path, pair):
    c, t = pair
    # No correctness result yet: a plain submit packs both, a timing-only one neither,
    # and says the timing job is waiting.
    assert slurm.to_run([c, t], tmp_path, FPS) == [c, t]
    assert slurm.to_run([c, t], tmp_path, FPS, kind=TIMING) == []
    assert slurm.waiting_timing([c, t], tmp_path, FPS) == [t]
    for outcome in ("PASS", "REFERENCE_FAILED"):
        record(tmp_path, c, outcome, FPS[CORRECTNESS])
        assert slurm.to_run([c, t], tmp_path, FPS, kind=TIMING) == [t]
        assert slurm.waiting_timing([c, t], tmp_path, FPS) == []


@pytest.mark.parametrize("outcome", ["DIFF", "EXCEPTION", "TIMEOUT", "BAD_TEST", "UNSUPPORTED"])
def test_kind_timing_leaves_a_timing_job_out_behind_a_failed_correctness_job(tmp_path, pair,
                                                                             outcome):
    c, t = pair
    record(tmp_path, c, outcome, FPS[CORRECTNESS])
    assert slurm.to_run([c, t], tmp_path, FPS, kind=TIMING) == []
    assert slurm.waiting_timing([c, t], tmp_path, FPS) == []  # blocked, not waiting


def test_kind_timing_never_repacks_a_stale_correctness_job(tmp_path, pair):
    c, t = pair
    old = {CORRECTNESS: {"bngsim": {"build_commit": "old"}}}
    record(tmp_path, c, "PASS", old[CORRECTNESS])
    assert slurm.to_run([c, t], tmp_path, FPS) == [c, t]
    assert slurm.to_run([c, t], tmp_path, FPS, kind=TIMING) == []
    assert slurm.waiting_timing([c, t], tmp_path, FPS) == [t]


def test_an_unknown_kind_is_refused(tmp_path, pair):
    with pytest.raises(ValueError, match="kind must be one of"):
        slurm.to_run(list(pair), tmp_path, FPS, kind="timings")


# --- submit --------------------------------------------------------------------


@pytest.fixture
def setup(tmp_path, spec_data, write_spec):
    """Two problems on disk; their jobs; a config; paths for a submission."""
    problems_dir = tmp_path / "problems"
    write_spec(spec_data, directory=problems_dir)
    write_spec(dict(spec_data, id="second_model"), directory=problems_dir)
    problems = specs.load_all(problems_dir)
    all_jobs = jobs.jobs_for(problems)
    paths = {"root": tmp_path, "problems_dir": problems_dir,
             "results_dir": tmp_path / "results", "cache_dir": tmp_path / "cache",
             "out_dir": tmp_path / "slurm"}
    return problems, all_jobs, paths


class Recorder:
    def __init__(self, job_id="4242", error=None):
        self.calls: list = []
        self.job_id, self.error = job_id, error

    def __call__(self, *args):
        self.calls.append(args)
        if self.error:
            raise self.error
        return self.job_id


def do_submit(setup, cfg, **kw):
    problems, all_jobs, paths = setup
    kw.setdefault("check", Recorder())
    kw.setdefault("sbatch", Recorder())
    return slurm.submit(all_jobs, problems, cfg, fingerprints=FPS, **paths, **kw)


def test_dry_run_writes_the_submission_without_submitting(setup):
    sbatch = Recorder()
    sub = do_submit(setup, cfg_with(cpus_per_task=4), dry_run=True, sbatch=sbatch)
    assert sbatch.calls == []
    listed = [ln for f in sorted((sub.directory / "tasks").glob("*.txt"))
              for ln in f.read_text().splitlines()]
    assert sorted(listed) == sorted(j.id for j in setup[1])
    plan = json.loads((sub.directory / "plan.json").read_text())
    assert plan["slurm_job_id"] is None
    assert [t["jobs"] for t in plan["tasks"]] == [
        (sub.directory / "tasks" / f"{i:04d}.txt").read_text().split() for i in range(len(plan["tasks"]))]
    assert (sub.directory / "logs").is_dir()  # Slurm does not create it
    syntax = subprocess.run(["bash", "-n", str(sub.directory / "submit.sbatch")],
                            capture_output=True, text=True, check=False)
    assert syntax.returncode == 0, syntax.stderr


def test_submit_calls_sbatch_once_and_records_the_job_id(setup):
    sbatch = Recorder("98765")
    sub = do_submit(setup, cfg_with(cpus_per_task=4), sbatch=sbatch)
    assert sbatch.calls == [(sub.directory / "submit.sbatch",)]
    assert sub.job_id == "98765"
    assert json.loads((sub.directory / "plan.json").read_text())["slurm_job_id"] == "98765"


def test_nothing_to_run_writes_nothing(setup):
    _, all_jobs, paths = setup
    for j in all_jobs:
        record(paths["results_dir"], j, "PASS", FPS[j.kind])
    sbatch = Recorder()
    sub = do_submit(setup, cfg_with(), sbatch=sbatch)
    assert sub.directory is None and sbatch.calls == []
    assert not paths["out_dir"].exists()


def test_preflight_sees_only_the_needed_problems_and_runs_before_writing(setup):
    _, all_jobs, paths = setup
    for j in all_jobs:
        if j.problem == "second_model":
            record(paths["results_dir"], j, "PASS", FPS[j.kind])
    check = Recorder()
    do_submit(setup, cfg_with(), check=check, dry_run=True)
    assert [[p.id for p in c[0]] for c in check.calls] == [["toy_model"]]
    with pytest.raises(slurm.SubmitError, match="offline"):
        do_submit(setup, cfg_with(), check=Recorder(error=slurm.SubmitError("offline")))
    assert len(list(paths["out_dir"].iterdir())) == 1  # only the dry run's directory


def test_too_long_problems_stop_the_submission_unless_skipped(setup):
    # The toy jobs are estimated at about 30 s and 105 s; 30 s leaves no room.
    cfg = cfg_with(time_limit="0:40", margin_seconds=5, startup_seconds=5)
    with pytest.raises(slurm.SubmitError, match="longer than one allocation") as refused:
        do_submit(setup, cfg)
    sub = do_submit(setup, cfg, skip_long=True)
    assert sub.directory is None  # nothing left that fits
    assert len(sub.packing.long) == 2
    # Each unit is named by its own task ids, as plan.json lists it (release_run reads it).
    for u in sub.packing.long:
        assert f"  {' + '.join(j.task_id for j in u)}\n" in str(refused.value)


def test_more_tasks_than_the_array_allows_are_refused(setup):
    # 20 min less 20 s holds one toy problem (about 14 min of jobs, 12 of them starting
    # Catalyst's Julia six times) but not both.
    cfg = cfg_with(max_array_size=1, time_limit="20", margin_seconds=10, startup_seconds=10)
    with pytest.raises(slurm.SubmitError, match="exceed max_array_size 1"):
        do_submit(setup, cfg)


def test_node_type_judges_timing_results_for_the_compute_nodes(setup):
    _, all_jobs, paths = setup
    compute = {**FPS[TIMING], "node_type": "compute node"}
    for j in all_jobs:
        record(paths["results_dir"], j, "PASS", FPS[CORRECTNESS] if j.kind == CORRECTNESS else compute)
    # From the login node, the compute nodes' timing results look stale ...
    sub = do_submit(setup, cfg_with(), dry_run=True)
    assert {j.kind for t in sub.packing.tasks for j in t.jobs} == {TIMING}
    # ... unless the config says which node type the tasks run on.
    sub = do_submit(setup, cfg_with(node_type="compute node"), dry_run=True)
    assert sub.directory is None


def test_submit_by_kind_splits_correctness_from_timing(setup):
    import datetime as dt

    _, all_jobs, paths = setup
    stamps = iter(dt.datetime(2026, 12, 5, 0, m, tzinfo=dt.UTC) for m in range(10))
    tick = lambda: next(stamps)  # noqa: E731 - one submission directory per call
    sub = do_submit(setup, cfg_with(), dry_run=True, kind=CORRECTNESS, now=tick)
    packed = [j for t in sub.packing.tasks for j in t.jobs]
    assert packed and {j.kind for j in packed} == {CORRECTNESS}
    plan = json.loads((sub.directory / "plan.json").read_text())
    assert plan["kind"] == CORRECTNESS and plan["waiting"] == []
    listed = [ln for f in (sub.directory / "tasks").glob("*.txt")
              for ln in f.read_text().splitlines()]
    assert sorted(listed) == sorted(j.id for j in all_jobs if j.kind == CORRECTNESS)
    # Before any correctness result is stored, a timing-only submit has nothing to run
    # and writes nothing; every timing job is waiting.
    sbatch = Recorder()
    sub = do_submit(setup, cfg_with(), kind=TIMING, sbatch=sbatch, now=tick)
    assert sub.directory is None and sbatch.calls == []
    assert sorted(sub.waiting) == sorted(j.id for j in all_jobs if j.kind == TIMING)
    # One problem's correctness passed, the other's has no result (its task ran out of
    # time, say): only the first problem's timing is packed, and no correctness job.
    for j in all_jobs:
        if j.kind == CORRECTNESS and j.problem == "toy_model":
            record(paths["results_dir"], j, "PASS", FPS[CORRECTNESS])
    sub = do_submit(setup, cfg_with(), kind=TIMING, sbatch=sbatch, now=tick)
    packed = [j for t in sub.packing.tasks for j in t.jobs]
    assert [(j.problem, j.kind) for j in packed] == [("toy_model", TIMING)]
    assert sub.waiting == [j.id for j in all_jobs
                           if j.kind == TIMING and j.problem == "second_model"]
    plan = json.loads((sub.directory / "plan.json").read_text())
    assert plan["kind"] == TIMING and plan["waiting"] == sub.waiting
    listed = (sub.directory / "tasks" / "0000.txt").read_text().split()
    assert listed == [packed[0].id]


def test_a_path_a_sbatch_line_cannot_hold_is_refused(setup):
    problems, all_jobs, paths = setup
    paths = {**paths, "out_dir": paths["root"] / "my runs"}
    with pytest.raises(slurm.SubmitError, match="without spaces"):
        slurm.submit(all_jobs, problems, cfg_with(), fingerprints=FPS, check=Recorder(),
                     sbatch=Recorder(), **paths)


# --- the batch script, run by bash ----------------------------------------------

FAKE_BENCH = textwrap.dedent("""\
    import json, os, sys
    with open(os.environ["FAKE_BENCH_OUT"], "w") as f:
        json.dump({"argv": sys.argv[1:], "cwd": os.getcwd(),
                   "from_setup": os.environ.get("FROM_SETUP")}, f)
""")


def test_batch_script_runs_bench_on_its_own_task_file(setup, tmp_path):
    fake = tmp_path / "fake_bench.py"
    fake.write_text(FAKE_BENCH)
    cfg = cfg_with(time_limit="1:00:00", cpus_per_task=4, timing_workers=2, margin_seconds=120,
                   bench=f"{sys.executable} {fake}", setup=["export FROM_SETUP=yes"],
                   partition="debug", account="proj-1", constraint="cpu&fast",
                   extra_sbatch=["--mail-type=END"], max_concurrent=3)
    sub = do_submit(setup, cfg, dry_run=True)
    script = (sub.directory / "submit.sbatch").read_text()
    for line in ("#SBATCH --time=1:00:00", "#SBATCH --cpus-per-task=4",
                 "#SBATCH --partition=debug", "#SBATCH --account=proj-1",
                 "#SBATCH --constraint=cpu&fast", "#SBATCH --mail-type=END",
                 f"#SBATCH --array=0-{len(sub.packing.tasks) - 1}%3",
                 f"#SBATCH --output={sub.directory}/logs/%A_%a.out"):
        assert line in script.splitlines()
    out = tmp_path / "bench-args.json"
    env = {**os.environ, "SLURM_ARRAY_TASK_ID": "0", "FAKE_BENCH_OUT": str(out)}
    proc = subprocess.run(["bash", str(sub.directory / "submit.sbatch")], env=env,
                          capture_output=True, text=True, timeout=60, check=False)
    assert proc.returncode == 0, proc.stderr
    got = json.loads(out.read_text())
    argv = got["argv"]
    assert argv[:3] == ["run", "--jobs-from", str(sub.directory / "tasks" / "0000.txt")]
    opts = dict(zip(argv[3::2], argv[4::2], strict=True))
    paths = setup[2]
    assert opts["--problems"] == str(paths["problems_dir"].resolve())
    assert opts["--results"] == str(paths["results_dir"].resolve())
    assert opts["--cache"] == str(paths["cache_dir"].resolve())
    assert (opts["--workers"], opts["--timing-workers"], opts["--margin"]) == ("4", "2", "120")
    assert 3600 - 10 <= int(opts["--budget"]) <= 3600  # the rest of the allocation
    assert got["from_setup"] == "yes"
    assert Path(got["cwd"]).resolve() == paths["root"].resolve()


# --- sbatch itself -------------------------------------------------------------


@pytest.fixture
def fake_sbatch(tmp_path, monkeypatch):
    def install(body: str) -> Path:
        bin_dir = tmp_path / "bin"
        bin_dir.mkdir(exist_ok=True)
        exe = bin_dir / "sbatch"
        exe.write_text("#!/bin/sh\n" + body)
        exe.chmod(exe.stat().st_mode | stat.S_IXUSR)
        monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
        return tmp_path / "sbatch-args"

    return install


def test_run_sbatch_reads_the_parsable_job_id(fake_sbatch, tmp_path):
    args = fake_sbatch(f'echo "$@" > {tmp_path}/sbatch-args\necho "4242;cluster1"\n')
    assert slurm.run_sbatch(tmp_path / "submit.sbatch") == "4242"
    assert args.read_text().split() == ["--parsable", str(tmp_path / "submit.sbatch")]


@pytest.mark.parametrize("body, message", [
    ('echo "sbatch: error: invalid partition" >&2\nexit 1\n', "invalid partition"),
    ('echo "Submitted batch job 7"\n', "could not read a job id"),
])
def test_run_sbatch_failures_are_reported(fake_sbatch, tmp_path, body, message):
    fake_sbatch(body)
    with pytest.raises(slurm.SubmitError, match=message):
        slurm.run_sbatch(tmp_path / "submit.sbatch")


def test_missing_sbatch_suggests_a_dry_run(tmp_path, monkeypatch):
    monkeypatch.setenv("PATH", str(tmp_path))
    with pytest.raises(slurm.SubmitError, match="--dry-run"):
        slurm.run_sbatch(tmp_path / "submit.sbatch")


# --- the command line ----------------------------------------------------------


def test_cli_submit_end_to_end_with_a_fake_sbatch(setup, fake_sbatch, monkeypatch, capsys):
    _, _, paths = setup
    config = paths["root"] / "slurm.yaml"
    config.write_text(yaml.safe_dump({"time_limit": "1:00:00", "cpus_per_task": 8}))
    fake_sbatch('echo 555\n')
    monkeypatch.setattr(slurm, "preflight", lambda problems, cache: None)
    monkeypatch.setattr(results, "fingerprints_now", lambda: FPS)
    args = ["--problems", str(paths["problems_dir"]), "--results", str(paths["results_dir"]),
            "--cache", str(paths["cache_dir"]), "--config", str(config),
            "--out", str(paths["out_dir"])]
    assert cli.main(["submit", *args]) == 0
    out = capsys.readouterr().out
    assert "4 jobs in 1 array task of 8 CPUs" in out and "submitted Slurm job 555" in out
    # A bad config is refused before anything is written.
    config.write_text("time_limit: 1\n")
    assert cli.main(["submit", *args]) == 2
    assert len(list(paths["out_dir"].iterdir())) == 1


def test_cli_submit_kind_timing_says_what_waits(setup, fake_sbatch, monkeypatch, capsys):
    _, all_jobs, paths = setup
    config = paths["root"] / "slurm.yaml"
    config.write_text(yaml.safe_dump({"time_limit": "1:00:00", "cpus_per_task": 8}))
    fake_sbatch('echo 556\n')
    monkeypatch.setattr(slurm, "preflight", lambda problems, cache: None)
    monkeypatch.setattr(results, "fingerprints_now", lambda: FPS)
    for j in all_jobs:
        if j.kind == CORRECTNESS and j.problem == "toy_model":
            record(paths["results_dir"], j, "PASS", FPS[CORRECTNESS])
    args = ["submit", "--kind", "timing", "--problems", str(paths["problems_dir"]),
            "--results", str(paths["results_dir"]), "--cache", str(paths["cache_dir"]),
            "--config", str(config), "--out", str(paths["out_dir"])]
    assert cli.main(args) == 0
    out = capsys.readouterr().out
    assert "not submitted: 1 timing jobs whose correctness result is missing" in out
    assert "1 jobs in 1 array task of 8 CPUs" in out and "submitted Slurm job 556" in out
    with pytest.raises(SystemExit):
        cli.main([*args[:2], "timings", *args[3:]])


def test_run_jobs_from_refuses_unknown_ids_and_patterns(setup, tmp_path):
    _, all_jobs, paths = setup
    listed = tmp_path / "task.txt"
    listed.write_text(f"# a comment\n{all_jobs[0].id}\nnot/a/job\n")
    base = ["run", "--problems", str(paths["problems_dir"]), "--results", str(paths["results_dir"]),
            "--jobs-from", str(listed)]
    with pytest.raises(SystemExit, match="no such job: not/a/job"):
        cli.main(base)
    listed.write_text(f"{all_jobs[0].id}\n")
    with pytest.raises(SystemExit, match="not both"):
        cli.main([*base, "toy"])


def test_select_exact_adds_the_required_correctness_job():
    js = make_jobs([(1.0, 2.0), (1.0, 2.0)])
    timing = [j for j in js if j.kind == TIMING]
    assert jobs.select_exact(js, [timing[1].id]) == [js[1], timing[1]]
    with pytest.raises(ValueError, match="no such job: x, y"):
        jobs.select_exact(js, ["x", timing[0].id, "y"])


# --- planning estimates (bench submit --estimates) -------------------------------


def test_estimates_only_ever_raise_a_jobs_plan_and_scale_its_parts():
    j = Job("ssa", "p", "a-vs-b", "auto", CORRECTNESS, est_seconds=100.0,
            parts={"a": 30.0, "b": 50.0})
    other = Job("ode", "q", "a-vs-b", "auto", CORRECTNESS, est_seconds=40.0)
    raised, kept = slurm.with_estimates([j, other], {j.id: 400.0, other.id: 10.0})
    assert raised.est_seconds == 400.0 and raised.parts == {"a": 120.0, "b": 200.0}
    assert raised.remainder_seconds == 80.0  # the parts keep their share of the job
    assert kept is other  # an estimate below the spec's changes nothing
    assert slurm.with_estimates([j], None) == [j]


def test_read_estimates_takes_seconds_or_records(tmp_path):
    p = tmp_path / "e.json"
    p.write_text(json.dumps({"a/correctness": 12, "b/timing": {"seconds": 3.5, "why": "x"}}))
    assert slurm.read_estimates(p) == {"a/correctness": 12.0, "b/timing": 3.5}
    p.write_text(json.dumps({"a": "soon"}))
    with pytest.raises(slurm.SubmitError, match="not a number of seconds"):
        slurm.read_estimates(p)
    p.write_text("[1]")
    with pytest.raises(slurm.SubmitError, match="not an object"):
        slurm.read_estimates(p)


def test_a_job_measured_longer_than_an_allocation_is_set_aside_as_long(setup):
    _, all_jobs, _ = setup
    corr = next(j for j in all_jobs if j.kind == CORRECTNESS and j.problem == "toy_model")
    cfg = cfg_with(time_limit="40:00", margin_seconds=10, startup_seconds=10)
    sub = do_submit(setup, cfg, dry_run=True, skip_long=True,
                    estimates={corr.id: 2 * cfg.capacity_seconds})
    assert [u[0].problem for u in sub.packing.long] == ["toy_model"]
    plan = json.loads((sub.directory / "plan.json").read_text())
    assert plan["estimates"] == {corr.id: {"spec": round(corr.est_seconds, 1),
                                           "planned": 2 * cfg.capacity_seconds}}
    assert plan["long"] and all("/toy_model/" in j for j in plan["long"][0])
    # Without the estimate both problems fit.
    import datetime as dt

    sub = do_submit(setup, cfg, dry_run=True, skip_long=True,
                    now=lambda: dt.datetime(2030, 1, 1, tzinfo=dt.UTC))
    assert not sub.packing.long


def test_peaks_go_beside_the_tasks_and_every_task_reads_them(setup, tmp_path):
    _, all_jobs, _ = setup
    corr = [j for j in all_jobs if j.kind == CORRECTNESS]
    peaks = {corr[0].id: 6e9, "other/job/x/auto/correctness": 1e9}
    sub = do_submit(setup, cfg_with(cpus_per_task=4), dry_run=True, peaks=peaks)
    assert json.loads((sub.directory / "peaks.json").read_text()) == {corr[0].id: 6e9}
    script = (sub.directory / "submit.sbatch").read_text()
    assert f"--peaks {sub.directory / 'peaks.json'}" in script
    import datetime as dt

    sub = do_submit(setup, cfg_with(cpus_per_task=4), dry_run=True,
                    now=lambda: dt.datetime(2030, 1, 1, tzinfo=dt.UTC))
    assert not (sub.directory / "peaks.json").exists()
    assert "--peaks" not in (sub.directory / "submit.sbatch").read_text()
    est = tmp_path / "e.json"
    est.write_text(json.dumps({"a": {"seconds": 3, "peak_bytes": 5e9}, "b": {"seconds": 4},
                               "c": 7e8}))
    assert slurm.read_peaks(est) == {"a": 5e9}  # a bare number is seconds, not memory
    assert slurm.read_estimates(est) == {"a": 3.0, "b": 4.0, "c": 7e8}


def test_cli_submit_reads_an_estimates_file(setup, monkeypatch, capsys):
    _, all_jobs, paths = setup
    config = paths["root"] / "slurm.yaml"
    config.write_text(yaml.safe_dump({"time_limit": "40:00", "cpus_per_task": 8,
                                      "margin_seconds": 10, "startup_seconds": 10}))
    monkeypatch.setattr(slurm, "preflight", lambda problems, cache: None)
    monkeypatch.setattr(results, "fingerprints_now", lambda: FPS)
    corr = next(j for j in all_jobs if j.kind == CORRECTNESS and j.problem == "second_model")
    est = paths["root"] / "estimates.json"
    est.write_text(json.dumps({corr.id: {"seconds": 5000}}))
    args = ["submit", "--dry-run", "--skip-long", "--estimates", str(est),
            "--problems", str(paths["problems_dir"]), "--results", str(paths["results_dir"]),
            "--cache", str(paths["cache_dir"]), "--config", str(config),
            "--out", str(paths["out_dir"])]
    assert cli.main(args) == 0
    out = capsys.readouterr().out
    assert "skipped 1 problems too long for one allocation" in out
    est.write_text("{")
    assert cli.main(args) == 2
    assert "could not read the estimates" in capsys.readouterr().err


def test_pool_partitions_is_a_list_of_plain_names():
    cfg = slurm.validate_config({**MINIMAL, "pool_partitions": ["a", "b-c"]})
    assert cfg.pool_partitions == ("a", "b-c")
    with pytest.raises(slurm.ConfigError, match="not a plain partition name"):
        slurm.validate_config({**MINIMAL, "pool_partitions": ["a b"]})
    with pytest.raises(slurm.ConfigError, match="must be a list of strings"):
        slurm.validate_config({**MINIMAL, "pool_partitions": "a"})
