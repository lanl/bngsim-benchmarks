"""Run one job in this process and write its result.

    python -m bench.worker --job <id> --problems DIR --results DIR --cache DIR

The runners start one worker process per job, so a crash, a hang or a leak in
one job cannot touch another, and a timeout can always be enforced by killing
the process. A worker that is killed writes nothing; the job simply has no
current result and runs again next time.

Each record holds the job's peak memory beside its wall time (``bench.memory``).
A job whose result shows the node ran out of memory under it (``memory.
harness_failure``) is not recorded: the worker exits with ``memory.HARNESS_EXIT``
and the runner runs it again alone (``--alone``), when what it records is its own.
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import shutil
import sys
import tempfile
import time
import traceback
from pathlib import Path

from . import memory
from .env import HARNESS_ENV, SINGLE_THREAD_ENV
from .env import codegen_timeout_env as _codegen_timeout_env


def _pin_to_cpu() -> int | None:
    cpu = os.environ.get("BENCH_CPU")
    if cpu is None or not hasattr(os, "sched_setaffinity"):
        return None
    try:
        os.sched_setaffinity(0, {int(cpu)})
        return int(cpu)
    except (OSError, ValueError):
        return None


# The front end's modules, which no job imports.
_FRONT_END = frozenset({"cli", "gather", "publish", "rescore", "runner", "slurm", "worker",
                        "sweep_cli", "sweep_report"})


def _load_harness() -> None:
    """Import every module of the harness a job could import, now, so the job
    runs the code of the moment its source was captured: a module a capability
    imports only when it needs it (``ssa_sbml``, ``results``) would otherwise be
    read from the checkout as it is then, which may be a later commit."""
    import importlib
    import pkgutil

    import bench

    for mod in pkgutil.walk_packages(bench.__path__, "bench."):
        if mod.name.split(".")[1] not in _FRONT_END:
            importlib.import_module(mod.name)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="bench.worker")
    ap.add_argument("--job", required=True)
    ap.add_argument("--problems", required=True)
    ap.add_argument("--results", required=True)
    ap.add_argument("--cache", required=True)
    ap.add_argument("--subprocess-timeout", type=float, default=1800.0)
    ap.add_argument("--part", help="run only this part of the job (Job.parts); the "
                    "capability stores it beside the job's result, and no result is written")
    ap.add_argument("--sweeps", action="store_true",
                    help="--problems is a sweeps root (bench.sweeps) and the job a sweep's")
    ap.add_argument("--alone", action="store_true",
                    help="the job runs with no other job of its run beside it (a phase of "
                         "one worker, or again after a harness failure): record its result "
                         "whatever it says")
    ap.add_argument("--whole-node", action="store_true",
                    help="the job measures parallelism on purpose: do not pin it to one "
                         "CPU (the runner has given it the node to itself)")
    args = ap.parse_args(argv)

    # Before anything imports numpy or bngsim: one thread per job.
    for k, v in SINGLE_THREAD_ENV.items():
        os.environ.setdefault(k, v)
    os.environ.update(HARNESS_ENV)
    # bngsim's own compile wall follows the wall this job runs under, so the two
    # never disagree (env.codegen_timeout_env); a correctness job's engine tightens
    # it to its per-engine budget in _common.run_isolated.
    os.environ.update(_codegen_timeout_env(args.subprocess_timeout))
    # The CPUs this job could use before it pins itself to one: a job that runs alone
    # may spread over them (the N_p sweep's sharded points, sens_np_shard).
    job_cpus = sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None
    pinned = None if args.whole_node else _pin_to_cpu()
    scratch = Path(tempfile.mkdtemp(prefix="bench-job-"))
    # An empty, node-local compile cache per job, so a cold measurement is cold
    # and no two jobs share compiled code through the filesystem.
    os.environ["BNGSIM_CODEGEN_CACHE_DIR"] = str(scratch / "codegen")

    from . import env

    # The record's environment.host.usable_cpus counts the CPUs from before the pin
    # (job_cpus), not the one the job is pinned to.
    env.note_job_cpus(job_cpus)
    # The code this job runs: the checkout as it is now, read before the job's
    # code loads and recorded with its result, which is written when the job
    # ends -- hours later for a long one, when the checkout may have moved on.
    env.capture_harness_source()
    from . import jobs, specs
    from .capabilities import CAPABILITIES
    from .results import (drop_trajectories, freshness_key, key_parts, parts_dir,
                          write_result, write_trajectories)

    _load_harness()
    # Compiled AMICI models are kept beside the downloads and reused by every later
    # job (bench.amici_cache): unlike BNGsim's, AMICI's compile is the reference's
    # cost, recorded once when it is made, and a day long on the largest models.
    from . import amici_cache

    amici_cache.configure(args.cache)

    if args.sweeps:
        from . import sweeps

        name = args.job.split("/", 1)[0]
        if name not in sweeps.SWEEPS:
            print(f"no sweep {name!r} (job {args.job!r})", file=sys.stderr)
            return 2
        problems, sweep_jobs = sweeps.load_all(args.problems, [name])
        all_jobs = {j.id: j for j in sweep_jobs}
    else:
        problems = specs.load_all(args.problems)
        all_jobs = {j.id: j for j in jobs.jobs_for(problems)}
    job = all_jobs.get(args.job)
    if job is None:
        print(f"no job {args.job!r} under {args.problems}", file=sys.stderr)
        return 2
    if args.part is not None:
        if args.part not in job.parts:
            print(f"job {args.job!r} has no part {args.part!r}", file=sys.stderr)
            return 2
        job = job.as_part(args.part)
    if args.sweeps:
        problem = sweeps.problem_for(job, problems)
    else:
        problem = next(p for p in problems if p.id == job.problem)
    fp = env.fingerprint(timing=job.kind == jobs.TIMING)
    # A timing job's timed AMICI build compiles on this node, so its pre-sim is this
    # node's, unless the stored compile is too long to repeat (bench.amici_cache).
    amici_cache.timing_build(job.kind == jobs.TIMING)
    ctx = {
        "cache_dir": args.cache,
        "results_dir": args.results,
        # The repository's reviewed attributions are read beside its problems.
        "problems_dir": args.problems,
        "workdir": str(scratch),
        "subprocess_timeout": args.subprocess_timeout,
        # The job's freshness key, which a part is stored under and a job checks
        # its stored parts against.
        "key": freshness_key(job, fp),
        # Whether no other job of the run runs beside this one, the CPUs it could use
        # before pinning, and the one it is pinned to (None: not pinned).
        "alone": bool(args.alone),
        "cpus": job_cpus,
        "pinned_cpu": pinned,
    }
    if job.part is not None:
        ctx["part"] = job.part
    started = dt.datetime.now(dt.UTC)
    t0 = time.perf_counter()
    try:
        if args.sweeps:
            body = sweeps.run(job, problem, ctx)
        else:
            body = CAPABILITIES[job.capability].run(job, problem, ctx)
    except Exception as exc:  # noqa: BLE001 - every failure becomes a result
        body = {
            "outcome": "EXCEPTION",
            "error": f"{type(exc).__name__}: {exc}"[:1000],
            "traceback": traceback.format_exc()[-4000:],
        }
    finally:
        scratch_bytes = memory.tree_bytes(scratch)
        shutil.rmtree(scratch, ignore_errors=True)
    if not args.alone:
        # The node ran out of memory under the job: the harness's failure, not the
        # model's. Nothing is recorded; the runner runs the job again, alone. A part
        # stored its output already (results.write_part), so what it stored is read,
        # and removed, or the run that scores the job would record it.
        broke = memory.harness_failure({k: v for k, v in body.items() if k != "_trajectories"})
        if job.part is not None:
            stored = parts_dir(args.results, job) / f"{job.part}.json"
            try:  # what this run stored, not a file an earlier run left
                text = (stored.read_text(encoding="utf-8")
                        if stored.stat().st_mtime >= started.timestamp() - 1 else "")
            except OSError:
                text = ""
            broke = broke or memory.harness_failure(text)
            if broke:
                stored.unlink(missing_ok=True)
                (parts_dir(args.results, job) / f"{job.part}.npz").unlink(missing_ok=True)
        if broke:
            print(f"HARNESS-FAILURE {job.task_id}: {broke}")
            return memory.HARNESS_EXIT
    if job.part is not None:
        # A part stored its own output (results.write_part); the job's record is
        # written by the run that scores it. The part's peak memory goes beside what it
        # stored, which plans the part next time (its job's record is the scoring run's).
        _note_part_memory(parts_dir(args.results, job) / f"{job.part}.json", started,
                          memory.job_memory(scratch_bytes))
        print(f"{body.get('outcome', '?'):<16} {job.task_id}"
              + (f" -- {body['error']}" if body.get("error") else ""))
        return 0 if body.get("outcome") == "PART_STORED" else 1
    # Arrays a capability hands back to be stored beside the record (the
    # trajectories a correctness verdict was computed from, so it can be
    # re-scored without re-simulating); the record keeps only a pointer.
    arrays = body.pop("_trajectories", None)
    if arrays:
        try:
            body["trajectories"] = write_trajectories(args.results, job, arrays)
        except Exception as exc:  # noqa: BLE001 - the verdict still stands without them
            drop_trajectories(args.results, job)
            body["trajectories"] = {"stored": False, "reason": f"{type(exc).__name__}: {exc}"[:400]}
    else:
        drop_trajectories(args.results, job)
    record = {
        "schema": 1,
        "job_id": job.id,
        "capability": job.capability,
        "problem": job.problem,
        "engines": job.engines,
        "setting": job.setting,
        "kind": job.kind,
        **body,
        "key": freshness_key(job, fp),
        "key_parts": key_parts(job, fp),
        "environment": env.environment(),
        "pinned_cpu": pinned,
        "whole_node": bool(args.whole_node),
        "started": started.isoformat(),
        "wall_seconds": time.perf_counter() - t0,
        **memory.job_memory(scratch_bytes),
    }
    if args.alone:
        record["memory"]["ran_alone"] = True
    write_result(args.results, job, record)
    print(f"{record['outcome']:<16} {job.id}")
    return 0


def _note_part_memory(stored: Path, started: dt.datetime, used: dict) -> None:
    """Add a part's peak memory to the part file this run stored (not one an earlier
    run left), as its record would hold it."""
    import json

    try:
        if stored.stat().st_mtime < started.timestamp() - 1:
            return
        rec = json.loads(stored.read_text(encoding="utf-8"))
        rec.update(used)
        tmp = stored.with_name(f".tmp-{stored.name}")
        tmp.write_text(json.dumps(rec, indent=2, sort_keys=True, default=str) + "\n",
                       encoding="utf-8")
        os.replace(tmp, stored)
    except (OSError, ValueError):
        pass


if __name__ == "__main__":
    sys.exit(main())
