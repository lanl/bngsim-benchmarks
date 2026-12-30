"""Peak memory in each record, workers bounded by memory as well as cores, and a job a
node out of memory broke run again alone and never recorded as the model's outcome
(issue #126). A fake launcher stands in for the worker process, as in test_runner."""

from __future__ import annotations

import json
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

from bench import jobs, memory, results, runner, specs
from bench.jobs import CORRECTNESS, TIMING
from bench.runner import Launch, Memory, RunConfig, run

FPS = {
    CORRECTNESS: {"bngsim": {"build_commit": "abc"}},
    TIMING: {"bngsim": {"build_commit": "abc"}, "node_type": "n"},
}
GIB = float(1 << 30)


def _jobs(tmp_path, spec_data, write_spec, n):
    for i in range(n):
        write_spec(dict(spec_data, id=f"model_{i}"))
    return [j for j in jobs.jobs_for(specs.load_all(tmp_path / "problems"))
            if j.kind == CORRECTNESS]


def _cfg(tmp_path, **kw):
    return RunConfig(problems_dir=tmp_path / "problems", results_dir=tmp_path / "results",
                     cache_dir=tmp_path / "cache", quiet=True, **kw)


def _write(cfg, job, outcome="PASS", **extra):
    f = FPS[job.kind]
    results.write_result(cfg.results_dir, job, {
        "outcome": outcome, "key": results.freshness_key(job, f),
        "key_parts": results.key_parts(job, f), **extra})


# --- the signatures ---------------------------------------------------------------


@pytest.mark.parametrize("text", [
    "ImportError: libstdc++.so.6: failed to map segment from shared object",
    "Importing the numpy C-extensions failed. This error can happen for many reasons",
    "  File \"x\", line 1191, in get_data\nMemoryError",
    "RuntimeError: std::bad_alloc",
    "OSError: [Errno 12] Cannot allocate memory",
    "run_network: error while loading shared libraries: libm.so.6: cannot open",
])
def test_a_node_out_of_memory_is_recognized(text):
    assert memory.harness_failure(f"some output\n{text}\nmore") is not None


def test_a_records_strings_are_read_beside_large_arrays():
    body = {"outcome": "EXCEPTION", "times": [0.1] * 100000,
            "verdicts": {"x": {"passed": True, "values": [[1.0, 2.0]] * 10}},
            "bngsim_error": "RuntimeError: CVODE failed\nMemoryError: std::bad_alloc"}
    assert memory.harness_failure(body) == "MemoryError: std::bad_alloc"
    assert memory.harness_failure({"outcome": "DIFF", "error": "CVODE flag -3"}) is None
    assert memory.harness_failure({"outcome": "PASS"}) is None


def test_peak_memory_counts_the_largest_child():
    touch = "b = bytearray(300 << 20); b[::4096] = b'x' * len(b[::4096])"
    subprocess.run([sys.executable, "-c", touch], check=True)
    got = memory.job_memory(scratch_bytes=12345)
    assert got["memory"]["rss_children_bytes"] >= 300 << 20
    assert got["peak_rss_bytes"] >= got["memory"]["rss_children_bytes"]
    assert got["memory"]["scratch_bytes"] == 12345
    rec = {"peak_rss_bytes": 1000, "memory": {"scratch_bytes": 24}}
    assert memory.expected_peak(rec) == 1024.0
    # The worker's own peak and its child's are not added: a forked child's counts what it
    # inherited, and the two need not coincide (#282, #316).
    rec = {"peak_rss_bytes": 600, "memory": {"rss_self_bytes": 600, "rss_children_bytes": 500,
                                             "scratch_bytes": 24}}
    assert memory.expected_peak(rec) == 624.0
    assert memory.expected_peak({"wall_seconds": 3.0}) is None


def test_a_run_that_was_cut_short_measured_a_lower_bound(tmp_path):
    # A build killed by its wall, or a job the node ran out of memory under, measured
    # only the part that ran: planning the job at that figure packs it the same way
    # again (bench #279).
    big = 8 << 30
    whole = {"outcome": "PASS", "peak_rss_bytes": big, "memory": {"rss_children_bytes": big}}
    assert memory.expected_peak(whole) == float(big)
    assert not memory.truncated(whole)

    for cut in ({"outcome": "TIMEOUT"},
                {"outcome": "EXCEPTION", "bngsim_error":
                 "CodegenBuildError: Codegen compilation timed out after 600 s "
                 "(56.2 MB C source at -O0)"},
                {"outcome": "EXCEPTION", "error": "g++: virtual memory exhausted: "
                 "Cannot allocate memory"}):
        rec = {**whole, **cut}
        assert memory.truncated(rec), cut
        assert memory.expected_peak(rec) == memory.TRUNCATED_FACTOR * big, cut
    # And never below the default, however little the cut-short run had reached.
    small = {"outcome": "TIMEOUT", "peak_rss_bytes": 1000, "memory": {}}
    assert memory.expected_peak(small) == memory.DEFAULT_PEAK_BYTES


@pytest.mark.parametrize("stage, solving", [
    ("first solve", True), ("first sharded solve", True), ("first evaluation (3 condition(s))",
                                                           True),
    ("solve", True), ("perturbed solves (3 condition(s))", True),
    ("run_network solve (subprocess)", True), ("ensemble of 100 (nf_reject)", True),
    ("parameter set 3 of 10", True), ("steady state at 4 point(s)", True),
    # A build, a load, or nothing said: the run may not have reached its peak (#279).
    ("load + codegen (sensitivity RHS)", False), ("build (default)", False),
    ("SBML import + sensitivity code generation + C++ compile", False),
    ("build + trial run", False), ("BNG2.pl network generation", False), ("start", False),
])
def test_a_budget_that_ran_out_in_a_solve_does_not_multiply_the_memory(stage, solving):
    # BIOMD0000000496 timed out in its first solve at 19 GiB and was expected at 478 GiB,
    # so it ran with every other job of its node held back (#316).
    big = 19 << 30
    error = f"TIMEOUT: no result within the 1200 s per-engine budget (stopped in: {stage})"
    for key in ("bngsim_error", "amici_error"):  # the job's own run, or another engine's
        rec = {"outcome": "TIMEOUT", "peak_rss_bytes": big, key: error,
               "memory": {"rss_self_bytes": big, "rss_children_bytes": big}}
        assert memory.truncated(rec) is not solving, key
        assert memory.expected_peak(rec) == (1 if solving else memory.TRUNCATED_FACTOR) * big
    # Out of memory in a solve is still a lower bound, whatever the budget did.
    rec = {"outcome": "TIMEOUT", "peak_rss_bytes": big, "bngsim_error": error,
           "copasi_error": "MemoryError: std::bad_alloc"}
    assert memory.truncated(rec)


def test_every_stage_an_engine_solves_in_is_one_the_planner_knows():
    # A stage renamed to something the planner does not read as a solve would bring the
    # factor back for it, and a build read as a solve would drop it.
    import re

    caps = Path(memory.__file__).parent / "capabilities"
    stages = {m for f in caps.glob("*.py")
              for m in re.findall(r'\bstage\(f?"([^"]+)"', f.read_text(encoding="utf-8"))}
    assert len(stages) > 20
    for s in stages:
        builds = re.search(r"load|import|build|codegen|generation|sbml_to_bngl|check", s)
        assert bool(memory._SOLVING.search(f"(stopped in: {s})")) is not bool(builds), s


def test_a_reference_that_ran_out_of_its_budget_does_not_cut_the_job_short():
    # Only the job's own work counts: a reference killed at the same budget next time
    # holds the same memory again, and a timing job carries its correctness job's
    # reference timeouts forward (ode.run_timing), so reading those as "cut short"
    # planned a job that ran to completion at TRUNCATED_FACTOR times its true peak.
    big = 8 << 30
    whole = {"outcome": "PASS", "peak_rss_bytes": big, "memory": {"rss_children_bytes": big}}
    for ran in ({"outcome": "REFERENCE_FAILED", "amici_error":
                 "TIMEOUT: no result within the 1200 s per-engine budget"},
                {"amici_error": "TIMEOUT in the correctness job, so not timed "
                 "(TIMEOUT: no result within the 1200 s per-engine budget)"},
                {"copasi_error": "CodegenBuildError: compilation timed out after 600 s"}):
        rec = {**whole, **ran}
        assert not memory.truncated(rec), ran
        assert memory.expected_peak(rec) == float(big), ran


def test_meminfo_and_the_node_budget(tmp_path, monkeypatch):
    f = tmp_path / "meminfo"
    f.write_text("MemTotal:       131869132 kB\nMemFree: 1 kB\nMemAvailable:    1000 kB\n")
    assert memory.meminfo(str(f)) == {"MemTotal": 131869132 * 1024, "MemAvailable": 1024000}
    assert memory.meminfo(str(tmp_path / "none")) == {}
    monkeypatch.setattr(memory, "meminfo", lambda path="": {"MemTotal": 128 * (1 << 30)})
    monkeypatch.setenv("SLURM_MEM_PER_NODE", str(64 * 1024))  # MB: less than the node's
    assert memory.node_memory() == 64 * GIB
    monkeypatch.delenv("SLURM_MEM_PER_NODE")
    assert memory.node_memory() == 128 * GIB


# --- workers bounded by memory ---------------------------------------------------


class Tracker:
    """A launcher that holds each job ``seconds`` and tracks the expected peaks running."""

    def __init__(self, peaks, seconds=0.05):
        self.peaks, self.seconds = peaks, seconds
        self.live: dict[str, float] = {}
        self.worst = 0.0
        self.order: list[str] = []
        self.beside: dict[str, int] = {}
        self.lock = threading.Lock()

    def __call__(self, job, timeout, cpu, cfg):
        with self.lock:
            self.live[job.id] = self.peaks.get(job.id, memory.DEFAULT_PEAK_BYTES)
            self.worst = max(self.worst, sum(self.live.values()))
            self.order.append(job.id)
            self.beside[job.id] = len(self.live) - 1
        time.sleep(self.seconds)
        _write(cfg, job)
        with self.lock:
            self.live.pop(job.id)
        return Launch(0, False, self.seconds, f"PASS {job.id}\n")


def test_the_running_jobs_expected_peaks_stay_within_the_budget(tmp_path, spec_data,
                                                                write_spec, monkeypatch):
    js = _jobs(tmp_path, spec_data, write_spec, 8)
    heavy = js[2].id
    peaks = {j.id: 2 * GIB for j in js} | {heavy: 7 * GIB}
    monkeypatch.setattr(memory, "available", lambda: None)
    fake = Tracker(peaks)
    s = run(js, _cfg(tmp_path, workers=4, memory_bytes=8 * GIB, peaks=peaks),
            fingerprints=FPS, launcher=fake)
    assert set(s.outcomes.values()) == {"PASS"} and len(s.outcomes) == 8
    assert fake.worst <= 8 * GIB
    # The heavy job ran with no neighbor; the others four at a time at most.
    assert fake.beside[heavy] == 0
    assert max(fake.beside.values()) == 3


class Timed(Tracker):
    """A Tracker whose jobs take their own seconds (``durations``, else ``seconds``)."""

    def __init__(self, peaks, durations, seconds=0.05):
        super().__init__(peaks, seconds)
        self.durations = durations

    def __call__(self, job, timeout, cpu, cfg):
        with self.lock:
            self.live[job.id] = self.peaks.get(job.id, memory.DEFAULT_PEAK_BYTES)
            self.worst = max(self.worst, sum(self.live.values()))
            self.order.append(job.id)
            self.beside[job.id] = len(self.live) - 1
        time.sleep(self.durations.get(job.id, self.seconds))
        _write(cfg, job)
        with self.lock:
            self.live.pop(job.id)
        return Launch(0, False, self.seconds, "")


def test_small_jobs_behind_a_heavy_one_do_not_keep_it_out(tmp_path, spec_data, write_spec,
                                                         monkeypatch):
    # Four 1 GiB jobs run; the 6 GiB job behind them needs half of them gone. The small
    # jobs behind it start only where they leave it room, so it starts once two have
    # ended, not after all twenty behind it (which plain first fit would do).
    js = _jobs(tmp_path, spec_data, write_spec, 25)
    heavy = js[4].id
    peaks = {j.id: 1 * GIB for j in js} | {heavy: 6 * GIB}
    monkeypatch.setattr(memory, "available", lambda: None)
    fake = Timed(peaks, {j.id: 0.3 for j in js[:4]}, seconds=0.05)
    run(js, _cfg(tmp_path, workers=4, memory_bytes=8 * GIB, peaks=peaks), fingerprints=FPS,
        launcher=fake)
    assert fake.order.index(heavy) <= 6
    assert fake.worst <= 8 * GIB


def test_a_job_past_the_deadline_holds_no_room(tmp_path, spec_data, write_spec, monkeypatch):
    # The heavy job at the head cannot finish before the deadline: it is set aside at
    # once, and the small jobs behind it start beside the running one, not after it.
    import dataclasses

    js = _jobs(tmp_path, spec_data, write_spec, 5)
    heavy = dataclasses.replace(js[1], est_seconds=10_000.0)
    js = [js[0], heavy, *js[2:]]
    peaks = {j.id: 1 * GIB for j in js} | {heavy.id: 7.5 * GIB}  # no room beside js[0]
    monkeypatch.setattr(memory, "available", lambda: None)
    fake = Timed(peaks, {js[0].id: 0.5}, seconds=0.05)
    s = run(js, _cfg(tmp_path, workers=4, memory_bytes=8 * GIB, peaks=peaks,
                     until=time.time() + 3600, margin_seconds=0.0), fingerprints=FPS,
            launcher=fake)
    assert heavy.task_id in s.deferred and heavy.id not in fake.order
    assert fake.order[:4] == [js[0].id, *[j.id for j in js[2:]]]
    assert all(fake.beside[j.id] >= 1 for j in js[2:4])  # beside js[0], not after it


def test_a_short_job_starts_beside_a_waiting_heavy_one_that_could_not_start_yet(
        tmp_path, spec_data, write_spec, monkeypatch):
    # A 5 GiB job runs, planned for 100 s; the 6 GiB job behind it waits for it. A short
    # 1 GiB job behind both may start now: it is planned to end before the heavy one could
    # start anyway. A long one may not.
    import dataclasses

    js = _jobs(tmp_path, spec_data, write_spec, 4)
    big = dataclasses.replace(js[0], est_seconds=100.0)
    heavy = dataclasses.replace(js[1], est_seconds=50.0)
    short = dataclasses.replace(js[2], est_seconds=10.0)
    long_ = dataclasses.replace(js[3], est_seconds=500.0)
    order = [big, heavy, long_, short]
    peaks = {big.id: 5 * GIB, heavy.id: 6 * GIB, short.id: 1 * GIB, long_.id: 1 * GIB}
    monkeypatch.setattr(memory, "available", lambda: None)
    fake = Timed(peaks, {big.id: 0.5}, seconds=0.05)
    run(order, _cfg(tmp_path, workers=4, memory_bytes=8 * GIB, peaks=peaks), fingerprints=FPS,
        launcher=fake)
    assert fake.order[:2] == [big.id, short.id] and fake.beside[short.id] == 1
    assert fake.order.index(heavy.id) < fake.order.index(long_.id)


def test_a_short_job_may_start_where_it_ends_before_the_heavy_one_could():
    job = lambda i, est: jobs.Job("ode", f"m{i}", "e", "auto", CORRECTNESS,  # noqa: E731
                                  est_seconds=est)
    mem = Memory(budget=8 * GIB, floor=None, available=lambda: None,
                 expect=lambda j: 6 * GIB if j.problem == "m0" else 1 * GIB)
    pending = [job(0, 100.0), job(1, 500.0), job(2, 50.0)]
    # 4 GiB held: the heavy job waits; beside its room nothing fits.
    assert mem.admit(pending, held=4 * GIB, running=4) is None
    # The running jobs are planned to end in 60 s: the 50 s job may start, not the 500 s.
    assert mem.admit(pending, held=4 * GIB, running=4, window=60.0) == 2


def test_a_heavy_job_is_not_passed_over_for_good(tmp_path, spec_data, write_spec,
                                                 monkeypatch):
    # Behind the heavy job, small jobs start only where they leave it room, so it starts
    # as soon as the jobs before it end, not after the whole queue.
    js = _jobs(tmp_path, spec_data, write_spec, 10)
    heavy = js[1].id
    peaks = {j.id: 1 * GIB for j in js} | {heavy: 6 * GIB}
    monkeypatch.setattr(memory, "available", lambda: None)
    fake = Tracker(peaks)
    run(js, _cfg(tmp_path, workers=4, memory_bytes=8 * GIB, peaks=peaks), fingerprints=FPS,
        launcher=fake)
    assert fake.order.index(heavy) <= 3
    assert fake.worst <= 8 * GIB


def test_admission_reads_the_memory_available_now():
    job = lambda i: jobs.Job("ode", f"m{i}", "e", "auto", CORRECTNESS)  # noqa: E731
    pending = [job(i) for i in range(3)]
    avail = {"now": 10 * GIB}
    mem = Memory(budget=100 * GIB, floor=2 * GIB, expect=lambda j: 3 * GIB,
                 available=lambda: avail["now"])
    assert mem.admit(pending, held=3 * GIB, running=1) == 0
    avail["now"] = 4 * GIB  # 4 - 3 leaves less than the floor of 2
    assert mem.admit(pending, held=3 * GIB, running=1) is None
    assert mem.admit(pending, held=0.0, running=0) == 0  # alone, the first always starts
    assert Memory(None, None, lambda j: 1e12, lambda: 0.0).admit(pending, 1e12, 5) == 0


def test_a_part_is_planned_from_its_own_stored_peak(tmp_path, spec_data, write_spec):
    import dataclasses

    js = _jobs(tmp_path, spec_data, write_spec, 1)
    whole = dataclasses.replace(js[0], parts={"a": 10.0, "b": 10.0})
    cfg = _cfg(tmp_path, peaks={whole.id: 0.3 * GIB})
    # The job's record (the scoring run's) and history say 0.3 GiB: a part ignores them.
    _write(cfg, whole, peak_rss_bytes=int(0.3 * GIB))
    mem = runner.phase_memory(cfg)
    assert mem.expect(whole.as_part("a")) == memory.DEFAULT_PEAK_BYTES
    results.write_part(cfg.results_dir, whole, "b", "k", {"peak_rss_bytes": int(4 * GIB),
                                                         "memory": {"scratch_bytes": 0}})
    assert runner.phase_memory(cfg).expect(whole.as_part("b")) == 4 * GIB
    assert runner.phase_memory(cfg).expect(whole) == 0.3 * GIB


def test_a_jobs_own_earlier_record_gives_its_expected_peak(tmp_path, spec_data, write_spec):
    js = _jobs(tmp_path, spec_data, write_spec, 2)
    cfg = _cfg(tmp_path, peaks={js[1].id: 3 * GIB})
    _write(cfg, js[0], peak_rss_bytes=int(5 * GIB), memory={"scratch_bytes": int(GIB)})
    mem = runner.phase_memory(cfg)
    assert mem.expect(js[0]) == 6 * GIB
    assert mem.expect(js[1]) == 3 * GIB
    assert runner.phase_memory(_cfg(tmp_path, memory_bytes=0)).budget is None
    assert runner.phase_memory(_cfg(tmp_path, memory_bytes=5 * GIB)).budget == 5 * GIB


# --- a harness failure runs again, alone ----------------------------------------------


class Breaking:
    """A launcher whose ``broken`` jobs meet a harness failure ``times`` times: the worker
    reports it (HARNESS_EXIT, no record), or dies before the job (exit 1, its output)."""

    def __init__(self, broken, *, how="record", times=1):
        self.broken, self.how, self.times = dict.fromkeys(broken, times), how, None
        self.calls: list[tuple[str, bool]] = []
        self.lock = threading.Lock()

    def __call__(self, job, timeout, cpu, cfg):
        with self.lock:
            self.calls.append((job.id, cfg.alone))
            left = self.broken.get(job.id, 0)
            if left:
                self.broken[job.id] = left - 1
        if left:
            if self.how == "record":
                return Launch(memory.HARNESS_EXIT, False, 1.0,
                              f"HARNESS-FAILURE {job.id}: MemoryError: std::bad_alloc\n")
            return Launch(1, False, 1.0, "Traceback (most recent call last):\n  ...\n"
                          "Original error was: libstdc++.so.6: failed to map segment from "
                          "shared object\n")
        _write(cfg, job, **({"memory": {"ran_alone": True}} if cfg.alone else {}))
        return Launch(0, False, 1.0, f"PASS {job.id}\n")


@pytest.mark.parametrize("how", ["record", "startup"])
def test_a_harness_failure_runs_again_alone_after_the_phase(tmp_path, spec_data, write_spec,
                                                            how):
    js = _jobs(tmp_path, spec_data, write_spec, 4)
    fake = Breaking([js[1].id], how=how)
    cfg = _cfg(tmp_path, workers=3)
    s = run(js, cfg, fingerprints=FPS, launcher=fake)
    assert s.outcomes == {j.id: "PASS" for j in js} and not s.failed
    assert js[1].id in s.harness
    # Its retry comes after every other job of the phase, alone.
    assert fake.calls[-1] == (js[1].id, True)
    assert [c for c in fake.calls if c[1]] == [(js[1].id, True)]
    rec = results.read_result(cfg.results_dir, js[1])
    assert rec["memory"]["ran_alone"]


def test_a_second_harness_failure_alone_leaves_no_result(tmp_path, spec_data, write_spec):
    js = _jobs(tmp_path, spec_data, write_spec, 2)
    fake = Breaking([js[0].id], how="startup", times=2)
    cfg = _cfg(tmp_path, workers=2)
    s = run(js, cfg, fingerprints=FPS, launcher=fake)
    assert js[0].id not in s.outcomes and results.read_result(cfg.results_dir, js[0]) is None
    assert "harness failure, again when run alone" in s.failed[js[0].id]
    assert [c for c in fake.calls if c[0] == js[0].id] == [(js[0].id, False), (js[0].id, True)]


def test_one_worker_means_alone_and_no_rerun(tmp_path, spec_data, write_spec):
    js = _jobs(tmp_path, spec_data, write_spec, 2)
    fake = Breaking([js[0].id], how="startup")
    s = run(js, _cfg(tmp_path, workers=1), fingerprints=FPS, launcher=fake)
    # The job ran with nothing beside it: no second try, and the worker was told so.
    assert [c for c in fake.calls if c[0] == js[0].id] == [(js[0].id, True)]
    assert "harness failure, again when run alone" in s.failed[js[0].id] and not s.harness


def test_a_one_worker_phase_runs_every_job_whatever_failed_before(tmp_path, spec_data,
                                                                  write_spec):
    # Timing runs one job at a time: three harness failures in a row there are three
    # jobs' own, and the rest still run (only a rerun phase gives up after three).
    js = _jobs(tmp_path, spec_data, write_spec, 6)
    fake = Breaking([j.id for j in js[:3]], how="startup")
    s = run(js, _cfg(tmp_path, workers=1), fingerprints=FPS, launcher=fake)
    assert len(fake.calls) == 6
    assert sorted(s.outcomes) == sorted(j.id for j in js[3:])
    assert all("again when run alone" in s.failed[j.id] for j in js[:3])


def test_a_broken_environment_is_not_rerun_job_by_job(tmp_path, spec_data, write_spec):
    js = _jobs(tmp_path, spec_data, write_spec, 6)
    fake = Breaking([j.id for j in js], how="startup", times=2)
    s = run(js, _cfg(tmp_path, workers=3), fingerprints=FPS, launcher=fake)
    alone = [c for c in fake.calls if c[1]]
    assert len(alone) == runner.ALONE_IN_A_ROW
    assert len(s.failed) == 6 and not s.outcomes
    assert sum("not run again" in v for v in s.failed.values()) == 6 - runner.ALONE_IN_A_ROW


def test_the_kernels_kill_is_a_harness_failure_and_our_timeout_is_not(tmp_path, spec_data,
                                                                      write_spec):
    import signal as sig

    js = _jobs(tmp_path, spec_data, write_spec, 2)
    calls = []

    def oom(job, timeout, cpu, cfg):
        calls.append((job.id, cfg.alone))
        if job.id == js[0].id and not cfg.alone:
            return Launch(-sig.SIGKILL, False, 1.0, "")
        _write(cfg, job)
        return Launch(0, False, 1.0, "")

    s = run(js, _cfg(tmp_path, workers=2), fingerprints=FPS, launcher=oom)
    assert "SIGKILL" in s.harness[js[0].id] and s.outcomes[js[0].id] == "PASS"
    assert runner._harness(Launch(-sig.SIGKILL, True, 1.0, "")) is None  # our own timeout


def test_an_ordinary_worker_crash_is_not_run_again(tmp_path, spec_data, write_spec):
    js = _jobs(tmp_path, spec_data, write_spec, 2)
    calls = []

    def crash(job, timeout, cpu, cfg):
        calls.append(job.id)
        return Launch(1, False, 1.0, "Traceback ... KeyError: 'x'")

    s = run(js, _cfg(tmp_path, workers=2), fingerprints=FPS, launcher=crash)
    assert sorted(calls) == sorted(j.id for j in js) and not s.harness
    assert all(v.startswith("worker exit 1") for v in s.failed.values())


# --- the worker: peak memory recorded; a harness failure recorded only alone ----------


@pytest.fixture
def worker_job(tmp_path, spec_data, write_spec, monkeypatch):
    from bench import env, worker
    from bench.capabilities import CAPABILITIES

    problems = tmp_path / "problems"
    problem = specs.load(write_spec(spec_data, directory=problems))
    job = next(j for j in jobs.jobs_for([problem]) if j.kind == CORRECTNESS)
    body = {"outcome": "PASS"}
    monkeypatch.setattr(CAPABILITIES[job.capability], "run", lambda job, problem, ctx: dict(body))
    monkeypatch.setattr(env, "fingerprint", lambda *, timing: {"bngsim": {"build_commit": "x"}})
    monkeypatch.setattr(env, "environment", lambda: {})
    # Every variable the worker writes is registered here, so it is restored.
    for k, v in {**env.SINGLE_THREAD_ENV, **env.HARNESS_ENV}.items():
        monkeypatch.setenv(k, v)
    monkeypatch.setenv("BNGSIM_CODEGEN_CACHE_DIR", str(tmp_path / "unused"))
    monkeypatch.delenv("BENCH_CPU", raising=False)
    args = ["--job", job.id, "--problems", str(problems), "--results", str(tmp_path / "results"),
            "--cache", str(tmp_path / "cache")]
    from bench import amici_cache

    try:
        yield worker, job, args, body, tmp_path / "results"
    finally:  # the worker configures the AMICI build cache for its process
        amici_cache.timing_build(False)
        amici_cache.configure(None)


def test_a_record_holds_the_jobs_peak_memory_beside_its_wall_time(worker_job):
    worker, job, args, _, res = worker_job
    assert worker.main(args) == 0
    rec = json.loads(results.result_path(res, job).read_text())
    assert rec["peak_rss_bytes"] > 0 and rec["wall_seconds"] > 0
    assert set(rec["memory"]) == {"rss_self_bytes", "rss_children_bytes", "scratch_bytes"}


def test_a_part_the_node_ran_out_of_memory_under_is_not_stored(worker_job, monkeypatch, capsys):
    import dataclasses

    from bench.capabilities import CAPABILITIES

    worker, job, args, _, res = worker_job
    split = dataclasses.replace(job, parts={"a": 10.0, "b": 10.0})
    monkeypatch.setattr(jobs, "jobs_for", lambda problems: [split])

    def run_part(job, problem, ctx):
        results.write_part(ctx["results_dir"], job, ctx["part"], ctx["key"],
                           {"error": "MemoryError: std::bad_alloc"})
        return {"outcome": "PART_STORED"}

    monkeypatch.setattr(CAPABILITIES[job.capability], "run", run_part)
    stored = results.parts_dir(res, job) / "a.json"
    assert worker.main([*args, "--part", "a"]) == memory.HARNESS_EXIT
    assert not stored.exists()  # the run that scores the job will not read it
    assert f"HARNESS-FAILURE {split.as_part('a').task_id}" in capsys.readouterr().out
    assert worker.main([*args, "--part", "a", "--alone"]) == 0  # alone, it is its own
    assert stored.exists()
    # The part's own peak goes beside what it stored, and plans it next time.
    rec = json.loads(stored.read_text())
    assert rec["peak_rss_bytes"] > 0 and "scratch_bytes" in rec["memory"]
    assert rec["error"] == "MemoryError: std::bad_alloc" and rec["key"]


def test_a_job_the_node_ran_out_of_memory_under_is_not_recorded(worker_job, capsys):
    worker, job, args, body, res = worker_job
    body.update(outcome="EXCEPTION", bngsim_error="MemoryError: std::bad_alloc")
    assert worker.main(args) == memory.HARNESS_EXIT
    assert not results.result_path(res, job).exists()
    assert f"HARNESS-FAILURE {job.id}: MemoryError: std::bad_alloc" in capsys.readouterr().out
    # Alone on the node, what it records is its own.
    assert worker.main([*args, "--alone"]) == 0
    rec = json.loads(results.result_path(res, job).read_text())
    assert rec["outcome"] == "EXCEPTION" and rec["memory"]["ran_alone"] is True


def test_bench_run_takes_peaks_and_a_memory_budget(tmp_path, monkeypatch):
    from bench import cli, sweep_cli

    seen = {}
    monkeypatch.setattr(runner, "run", lambda js, cfg: seen.setdefault("cfg", cfg) and
                        runner.RunSummary())
    peaks = tmp_path / "peaks.json"
    peaks.write_text(json.dumps({"a/correctness": 3e9}))
    monkeypatch.setattr(cli, "_load_jobs", lambda args: [])
    assert cli.main(["run", "--peaks", str(peaks), "--memory-gb", "64",
                     "--problems", str(tmp_path), "--results", str(tmp_path / "r")]) == 0
    assert seen["cfg"].peaks == {"a/correctness": 3e9}
    assert seen["cfg"].memory_bytes == 64 * GIB
    seen.clear()
    assert cli.main(["run", "--problems", str(tmp_path), "--results", str(tmp_path / "r")]) == 0
    assert seen["cfg"].peaks == {} and seen["cfg"].memory_bytes is None
    seen.clear()
    monkeypatch.setattr(sweep_cli, "load", lambda args: ([], []))
    assert cli.main(["sweep", "run", "--memory-gb", "0", "--peaks", str(peaks)]) == 0
    assert seen["cfg"].memory_bytes == 0 and seen["cfg"].peaks == {"a/correctness": 3e9}


def test_one_models_jobs_of_several_sweeps_do_not_run_side_by_side():
    # Five sweeps of one corpus list its models in one order: spread from one point,
    # model i of each would land side by side. Each sweep starts at its own point.
    js = [jobs.Job(cap, f"biomd{i:04d}", "e", "auto", CORRECTNESS)
          for cap in ("amici-sens-sbml", "rr-sbml", "settings-ode-sbml", "settings-sens-sbml",
                      "structure-biomodels") for i in range(200)]
    out = runner.mixed(js)
    where: dict[str, list[int]] = {}
    for k, j in enumerate(out):
        where.setdefault(j.problem, []).append(k)
    gap = min(min(b - a for a, b in zip(sorted(v), sorted(v)[1:])) for v in where.values())
    assert gap >= 100  # a fifth of the list apart, far more than a node's 36 workers


def test_a_sweeps_jobs_are_spread_among_the_others():
    # A task lists each sweep's jobs together; run so, 30 of one memory-heavy sweep's
    # jobs ran side by side. Spread, each sweep's share of any stretch is its share of all.
    js = [jobs.Job(cap, f"m{i}", "e", "auto", CORRECTNESS)
          for cap, n in (("settings-sens-sbml", 40), ("structure-biomodels", 40), ("rr-sbml", 8))
          for i in range(n)]
    out = runner.mixed(js)
    assert sorted(j.id for j in out) == sorted(j.id for j in js)
    for w in range(len(out) - 11):
        window = [j.capability for j in out[w:w + 12]]
        assert window.count("settings-sens-sbml") <= 7
        assert window.count("rr-sbml") <= 2
    # Each keeps its own order, from a point of its own, and one capability alone is
    # left as it is.
    order = [int(j.problem[1:]) for j in out if j.capability == "rr-sbml"]
    k = order.index(0)
    assert order[k:] + order[:k] == list(range(8))
    one = [j for j in js if j.capability == "rr-sbml"]
    assert runner.mixed(one) == one
