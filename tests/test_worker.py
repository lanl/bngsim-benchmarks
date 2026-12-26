"""The worker runs one job in the environment the harness promises: the forced
settings are in place before the capability runs, whatever the caller set, and
the result records them."""

from __future__ import annotations

import json
import os

import pytest
from conftest import BNGSIM

from bench import env, jobs, specs, worker
from bench.capabilities import CAPABILITIES
from bench.results import result_path

FP = {
    "bngsim": BNGSIM.fingerprint,
    "bionetgen": {"version": "2.9.3", "sha256": "c" * 64},
    "harness": env.harness_identity(),
}


@pytest.fixture
def one_job(tmp_path, spec_data, write_spec, monkeypatch):
    """A problem on disk, its correctness job, and a fake capability that
    reports the environment it ran in."""
    problems = tmp_path / "problems"
    problem = specs.load(write_spec(spec_data, directory=problems))
    job = next(j for j in jobs.jobs_for([problem]) if j.kind == jobs.CORRECTNESS)
    seen: dict[str, str | None] = {}

    def run(job, problem, ctx):
        seen.update({k: os.environ.get(k) for k in env.HARNESS_ENV})
        return {"outcome": "PASS"}

    monkeypatch.setattr(CAPABILITIES[job.capability], "run", run)
    monkeypatch.setattr(env, "fingerprint", lambda *, timing: FP)
    monkeypatch.setattr(env, "environment", lambda: {"harness": env.harness_identity()})
    # Every variable the worker writes is registered here, so it is restored.
    for k, v in env.SINGLE_THREAD_ENV.items():
        monkeypatch.setenv(k, v)
    monkeypatch.setenv("BNGSIM_CODEGEN_CACHE_DIR", str(tmp_path / "unused"))
    monkeypatch.delenv("BENCH_CPU", raising=False)
    args = ["--job", job.id, "--problems", str(problems),
            "--results", str(tmp_path / "results"), "--cache", str(tmp_path / "cache")]
    return job, args, seen, tmp_path / "results"


@pytest.mark.parametrize("caller_value", [None, "0", "off"])
def test_strict_codegen_is_on_when_the_capability_runs(one_job, monkeypatch, caller_value):
    _, args, seen, _ = one_job
    if caller_value is None:
        monkeypatch.delenv("BNGSIM_CODEGEN_STRICT", raising=False)
    else:
        # A caller that turned it off must not get a job that falls back silently.
        monkeypatch.setenv("BNGSIM_CODEGEN_STRICT", caller_value)
    assert worker.main(args) == 0
    assert seen == env.HARNESS_ENV


def test_result_records_the_forced_settings(one_job, monkeypatch):
    job, args, _, results = one_job
    monkeypatch.delenv("BNGSIM_CODEGEN_STRICT", raising=False)
    assert worker.main(args) == 0
    record = json.loads(result_path(results, job).read_text())
    assert record["outcome"] == "PASS"
    assert record["environment"]["harness"]["forced_env"] == env.HARNESS_ENV


def test_usable_cpus_counts_the_cpus_from_before_the_pin(one_job, monkeypatch):
    # A job given 28 CPUs, which the worker pins to CPU 5: its record says it could
    # use 28 (a sharded job runs its shards on the other 27) and was pinned to 5. Read
    # after the pin, the affinity is {5}, and usable_cpus would wrongly be 1.
    job, args, _, results = one_job
    affinity = set(range(28))

    def pin(_pid, cpus):
        affinity.clear()
        affinity.update(cpus)

    monkeypatch.setattr(os, "sched_getaffinity", lambda _pid: set(affinity), raising=False)
    monkeypatch.setattr(os, "sched_setaffinity", pin, raising=False)
    monkeypatch.setenv("BENCH_CPU", "5")
    monkeypatch.setattr(env, "_JOB_CPUS", None)
    monkeypatch.setattr(env, "environment", lambda: {"host": env.host_identity()})
    env.host_identity.cache_clear()
    try:
        assert worker.main(args) == 0
    finally:
        env.host_identity.cache_clear()
    record = json.loads(result_path(results, job).read_text())
    assert affinity == {5}
    assert record["pinned_cpu"] == 5
    assert record["environment"]["host"]["usable_cpus"] == 28


def test_bngsims_compile_wall_follows_the_wall_the_job_runs_under(one_job, monkeypatch):
    # Two nested walls stopped a build the outer one would have allowed: bngsim's
    # codegen wall is 600 s by default, inside a 1200 s per-engine budget (#278). The
    # worker sets it to its own timeout; an engine under a budget tightens it to that.
    job, args, _, _ = one_job
    seen: dict[str, str | None] = {}

    def run(job_, problem, ctx):
        seen["wall"] = os.environ.get("BNGSIM_CODEGEN_TIMEOUT")
        return {"outcome": "PASS"}

    monkeypatch.setattr(CAPABILITIES[job.capability], "run", run)
    # A caller's own 600 s does not survive: the job's wall decides.
    monkeypatch.setenv("BNGSIM_CODEGEN_TIMEOUT", "600")
    assert worker.main([*args, "--subprocess-timeout", "4321"]) == 0
    assert seen["wall"] == "4321.0"
    # It is not a forced setting: the value is this job's wall, not a fixed choice, so
    # it stays out of the freshness key.
    assert "BNGSIM_CODEGEN_TIMEOUT" not in env.HARNESS_ENV
    assert env.codegen_timeout_env(1200.0) == {"BNGSIM_CODEGEN_TIMEOUT": "1200.0"}
    assert env.codegen_timeout_env(0.0) == {}


@pytest.mark.parametrize("timing", [False, True])
def test_forced_settings_are_part_of_the_freshness_key(timing):
    # Changing a forced setting must make every old result stale.
    assert env.fingerprint(timing=timing)["harness"]["forced_env"] == env.HARNESS_ENV


def test_result_names_the_code_the_job_started_on(one_job, monkeypatch):
    # The checkout moves on while the job runs (a commit lands, a file changes):
    # the result still names the code the job loaded, read as it started.
    job, args, _, results = one_job
    checkout = {"commit": "a" * 40, "dirty": False, "source_sha256": "1" * 64}
    monkeypatch.setattr(env, "read_harness_source", lambda: dict(checkout))
    monkeypatch.setattr(env, "_HARNESS_SOURCE", None)
    monkeypatch.setattr(env, "environment", lambda: {"harness_source": env.harness_source()})

    def run(job, problem, ctx):
        checkout.update(commit="b" * 40, source_sha256="2" * 64)
        return {"outcome": "PASS"}

    monkeypatch.setattr(CAPABILITIES[job.capability], "run", run)
    assert worker.main(args) == 0
    record = json.loads(result_path(results, job).read_text())
    assert record["environment"]["harness_source"] == {
        "commit": "a" * 40, "dirty": False, "source_sha256": "1" * 64}


def test_the_worker_loads_every_module_a_job_could_import(monkeypatch):
    # A module a capability imports only when it needs it is loaded at job start,
    # so a long job never reads a later commit's copy of it.
    import importlib
    import pkgutil
    import sys

    import bench

    worker._load_harness()
    names = [m.name for m in pkgutil.walk_packages(bench.__path__, "bench.")]
    assert "bench.capabilities.ssa_sbml" in names and "bench.results" in names
    for name in names:
        if name.split(".")[1] not in worker._FRONT_END:
            assert name in sys.modules, name
    assert importlib.import_module("bench.capabilities.ssa_sbml")


def test_harness_source_is_read_once_and_kept(monkeypatch):
    calls = []
    monkeypatch.setattr(env, "read_harness_source",
                        lambda: calls.append(1) or {"commit": str(len(calls))})
    monkeypatch.setattr(env, "_HARNESS_SOURCE", None)
    assert env.harness_source() == {"commit": "1"}
    assert env.harness_source() == {"commit": "1"} and len(calls) == 1
    # A worker re-captures it as its job starts.
    assert env.capture_harness_source() == {"commit": "2"}
    assert env.harness_source() == {"commit": "2"}


def test_the_source_digest_names_the_package_source():
    src = env.read_harness_source()
    digest = env.source_digest()
    assert len(digest) == 64 and digest == env.source_digest()
    if src:  # in a git checkout
        assert src["source_sha256"] == digest and len(src["commit"]) == 40


@pytest.mark.parametrize("kind", [jobs.CORRECTNESS, jobs.TIMING])
def test_only_a_timing_job_compiles_amici_again_on_its_node(tmp_path, spec_data, write_spec,
                                                           monkeypatch, kind):
    # bench.amici_cache.timing_build: a timing job's timed AMICI build compiles on the
    # timing node; a correctness job's imports the stored build.
    from bench import amici_cache

    problems = tmp_path / "problems"
    problem = specs.load(write_spec(spec_data, directory=problems))
    job = next(j for j in jobs.jobs_for([problem]) if j.kind == kind)
    seen = {}

    def run(job, problem, ctx):
        seen["timed"] = amici_cache._timed_here()
        return {"outcome": "PASS"}

    monkeypatch.setattr(CAPABILITIES[job.capability], "run", run)
    monkeypatch.setattr(env, "fingerprint", lambda *, timing: FP)
    monkeypatch.setattr(env, "environment", lambda: {"harness": env.harness_identity()})
    for k, v in env.SINGLE_THREAD_ENV.items():
        monkeypatch.setenv(k, v)
    monkeypatch.setenv("BNGSIM_CODEGEN_CACHE_DIR", str(tmp_path / "unused"))
    monkeypatch.delenv("BENCH_CPU", raising=False)
    args = ["--job", job.id, "--problems", str(problems),
            "--results", str(tmp_path / "results"), "--cache", str(tmp_path / "cache")]
    try:
        assert worker.main(args) == 0
    finally:
        amici_cache.timing_build(False)
        amici_cache.configure(None)
    assert seen == {"timed": kind == jobs.TIMING}
