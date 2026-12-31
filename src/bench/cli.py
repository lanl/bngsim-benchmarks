"""The ``bench`` command.

    bench list [PATTERN...]          problems and the jobs they define
    bench plan [PATTERN...]          where each job stands: fresh, stale, missing, ...
    bench run  [PATTERN...]          run every job without a current result
    bench submit [PATTERN...]        the same, as a Slurm job array (see slurm.example.yaml)
    bench rescore [PATTERN...]       re-score stored correctness results with the current verdict
    bench gather                     assemble results into reports/
    bench bundle create [PATTERN...]  package current results, reports and the environment
                                     lock into a portable, checksummed bundle
    bench bundle validate BUNDLE     check a bundle without its original results tree
    bench publish SUITE              a suite's results, scrubbed, into published/ (to commit)
    bench publish --index            regenerate published/README.md, index.json and every
                                     snapshot's CSVs and README.md from the committed data
    bench sharding publish           the parameter-sharding study, scrubbed, into
                                     published/sharding/ (to commit)
    bench showcase publish PROBLEM   a showcase's study, scrubbed, into showcases/ (to
                                     commit), beside published/ (docs/showcases.md)
    bench showcase index             regenerate showcases/README.md, index.json and every
                                     study's tables, README.md and figures
    bench models index               regenerate models/ (the catalog) from the specs and
                                     the pinned model files' computed features
    bench staleness                  which published snapshots are out of date, and why
    bench fetch-bionetgen            download and check BioNetGen
    bench fetch-catalyst             install the pinned Julia and Catalyst.jl
    bench fetch-models [PATTERN...]  download and check the pinned model files
    bench fetch-glibc                install a newer glibc loader (old-glibc Linux)
    bench doctor                     the environment a job would record
    bench precompile                 compile the environment's Python to bytecode (after install)
    bench sweep ...                  pairwise sweeps over whole corpora (bench sweep -h)

PATTERN selects jobs whose id contains it (a problem id, a capability, "timing"),
or names a core suite ("ode-net"), selecting every job of its members. A showcase
demonstration (marked in ``bench list``) is left out of a run of every job, and a
pattern naming its problem or capability takes it. An opt-in job needs its opt-in text
in the pattern, "course-np=" for the N_p sweep's points; ``bench gather`` reads every
job's result.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import signal
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

from . import jobs as jobs_mod
from . import specs

ROOT = Path.cwd()

# A run that stopped a job at its deadline is not a clean success: the job wrote no
# result and the next run must pick it up. Slurm and shell automation see this status.
EXIT_CUT = 3


def run_exit_status(summary) -> int:
    """The process status of a finished run: a worker failure, a deadline cut, or clean."""
    if summary.failed:
        return 1
    return EXIT_CUT if summary.cut else 0


def _packing_options(ap: argparse.ArgumentParser) -> None:
    """How ``bench submit`` (and ``bench sweep submit``) packs the jobs into tasks."""
    ap.add_argument("--spread", type=int, metavar="N",
                    help="pack into at most N tasks (the nodes the array may hold at once), "
                         "each as short as it can be (no shorter than the longest unit), "
                         "instead of filling few tasks to the allocation")
    ap.add_argument("--task-seconds", type=float, metavar="S",
                    help="fill each task to an estimated S seconds at most (a unit longer "
                         "than that has a task of its own); 1 gives every unit its own task. "
                         "With --spread, the spread's tasks are no longer than S either")
    ap.add_argument("--set-aside-seconds", type=float, metavar="S",
                    help="leave out every unit estimated longer than S seconds, and name "
                         "them (for an array of their own)")


def _gib(text: str) -> float:
    v = float(text)
    if v < 0:
        raise argparse.ArgumentTypeError("give 0 (no limit) or more GiB")
    return v


def _memory_options(ap: argparse.ArgumentParser) -> None:
    """How ``bench run`` (and ``bench sweep run``) bounds its workers by memory."""
    ap.add_argument("--peaks", type=Path, metavar="FILE",
                    help="each job's expected peak memory, a JSON object of job id to bytes "
                         "(`bench submit` writes one beside an array's tasks); a job's own "
                         "earlier record gives it otherwise")
    ap.add_argument("--memory-gb", type=_gib, metavar="GIB",
                    help="the memory, in GiB, the jobs running at once may take by their "
                         "expected peaks (default: 80%% of the node's); 0 for no limit")


def memory_config(args) -> dict:
    """RunConfig's memory settings from ``_memory_options``."""
    from . import memory

    peaks = memory.read_peaks(args.peaks) if getattr(args, "peaks", None) else {}
    gb = getattr(args, "memory_gb", None)
    return {"peaks": peaks, "memory_bytes": None if gb is None else gb * (1 << 30)}


def print_harness(s) -> None:
    """The jobs a harness failure broke, each to run again alone, and what came of it."""
    if s.harness:
        print(f"{len(s.harness)} jobs met a harness failure (the node out of memory) and were "
              "to run again, alone:")
        for jid, why in s.harness.items():
            then = ("failed again" if jid in s.failed else
                    s.outcomes[jid] if jid in s.outcomes else
                    "not run again before the deadline" if jid in s.deferred else
                    "not run again")
            print(f"  {jid}: {why} ({then})")


def _common(ap: argparse.ArgumentParser) -> None:
    ap.add_argument("--problems", type=Path, default=ROOT / "problems",
                    help="problem specs (default: ./problems)")
    ap.add_argument("--results", type=Path, default=ROOT / "results",
                    help="per-job results (default: ./results)")
    ap.add_argument("--cache", type=Path, default=ROOT / ".cache",
                    help="downloads: models, BioNetGen (default: ./.cache)")


def _expand_suites(patterns: list[str] | None, problems: list[specs.Problem]) -> list[str]:
    """Patterns with each suite name (``ode-net``) replaced by its members' jobs of
    the suite's capability: a problem in two suites (an ODE and a steady-state one)
    has jobs of each, and a suite selects its own."""
    members = specs.suite_members(problems)
    out: list[str] = []
    for pat in patterns or []:
        if pat in members:
            cap = specs.SUITES[pat][0]
            out.extend(f"{cap}/{p.id}/" for p in members[pat])
        else:
            out.append(pat)
    return out


def _load_jobs(args, *, every: bool = False) -> list[jobs_mod.Job]:
    """The jobs ``args`` name (``jobs_mod.select``); ``every`` also takes the opt-in
    jobs no pattern names (``bench gather``)."""
    problems = specs.load_all(args.problems)
    all_jobs = jobs_mod.jobs_for(problems)
    jobs_from = getattr(args, "jobs_from", None)
    if jobs_from is not None:
        if args.patterns:
            raise SystemExit("give job patterns or --jobs-from, not both")
        ids = [ln.strip() for ln in jobs_from.read_text(encoding="utf-8").splitlines()]
        ids = [i for i in ids if i and not i.startswith("#")]
        try:
            return jobs_mod.select_exact(all_jobs, ids)
        except ValueError as exc:
            raise SystemExit(f"{jobs_from}: {exc}") from exc
    patterns = _expand_suites(getattr(args, "patterns", None), problems)
    chosen = jobs_mod.select(all_jobs, patterns, every=every)
    # A pattern that matched opt-in jobs without naming them: say so, not nothing.
    ids = {j.id for j in chosen}
    passed = [j for j in all_jobs if j.opt_in and j.id not in ids
              and any(p in j.id for p in patterns or [])]
    if passed:
        texts = ", ".join(sorted({repr(j.opt_in) for j in passed}))
        n = len(passed)
        print(f"note: {n} opt-in job{'' if n == 1 else 's'} the patterns match "
              f"{'is' if n == 1 else 'are'} left out; a pattern with {texts} names "
              f"{'it' if n == 1 else 'them'} (bench list marks them)", file=sys.stderr)
    return chosen


_DURATION_RE = re.compile(r"^(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?$")


def parse_duration(text: str) -> float:
    """``9h30m``, ``45m``, ``90s``, or a plain number of seconds."""
    text = text.strip()
    try:
        return float(text)
    except ValueError:
        pass
    m = _DURATION_RE.match(text)
    if not m or not any(m.groups()):
        raise argparse.ArgumentTypeError(f"not a duration: {text!r} (e.g. 9h30m, 45m, 90s)")
    h, mi, s = (int(g or 0) for g in m.groups())
    return float(h * 3600 + mi * 60 + s)


def slurm_end_time() -> float:
    """The current Slurm allocation's end time, from squeue."""
    import os

    jid = os.environ.get("SLURM_JOB_ID")
    if not jid:
        raise SystemExit("--until slurm: not inside a Slurm allocation (SLURM_JOB_ID is unset)")
    out = subprocess.run(["squeue", "-h", "-j", jid, "-o", "%e"],
                         capture_output=True, text=True, timeout=30, check=False)
    text = out.stdout.strip()
    try:
        return dt.datetime.fromisoformat(text).timestamp()
    except ValueError:
        raise SystemExit(f"--until slurm: could not read the end time from squeue: {text!r}")


def parse_until(text: str, now: float | None = None) -> float:
    """An ISO 8601 time, ``HH:MM`` (today, or tomorrow if already past), or ``slurm``."""
    now = time.time() if now is None else now
    if text == "slurm":
        return slurm_end_time()
    m = re.match(r"^(\d{1,2}):(\d{2})$", text)
    if m:
        base = dt.datetime.fromtimestamp(now)
        t = base.replace(hour=int(m.group(1)), minute=int(m.group(2)), second=0, microsecond=0)
        if t.timestamp() <= now:
            t += dt.timedelta(days=1)
        return t.timestamp()
    try:
        return dt.datetime.fromisoformat(text).timestamp()
    except ValueError:
        raise argparse.ArgumentTypeError(f"not a time: {text!r} (ISO 8601, HH:MM, or slurm)")


def cmd_list(args) -> int:
    problems = specs.load_all(args.problems)
    for p in problems:
        size = ", ".join(f"{k} {v}" for k, v in p.size.items())
        print(f"{p.id}  [{p.layer}]  {', '.join(p.capabilities)}" + (f"  ({size})" if size else ""))
    for name, members in specs.suite_members(problems).items():
        cap, formats = specs.SUITES[name]
        print(f"\nsuite {name} ({cap} on {'/'.join(formats)}):")
        for m in members:
            print(f"  {m.suites[name]:>2}  {m.id}")
    # Every job, the showcase and opt-in ones marked: a run of every job leaves them
    # out, and a pattern names them (an opt-in one only with its own text).
    jobs = _load_jobs(args, every=True)
    print(f"\n{len(jobs)} jobs:")
    for j in jobs:
        marks = []
        if j.showcase:
            marks.append("showcase: a pattern names it")
        if j.opt_in:
            marks.append(f"opt-in: a pattern with {j.opt_in!r}")
        print(f"  {j.id}" + (f"  ({'; '.join(marks)})" if marks else ""))
    return 0


def cmd_plan(args) -> int:
    from .results import fingerprints_now, status

    jobs = _load_jobs(args)
    fps = fingerprints_now()
    by_id = {j.id: j for j in jobs}
    from . import attribution

    notes = attribution.beside(args.problems)
    sts = [status(j, args.results, fps, by_id, attributions=notes) for j in jobs]
    for st in sts:
        extra = f"  {st.outcome}" if st.outcome else ""
        reason = f"  ({st.reason})" if st.reason else ""
        print(f"{st.state:<8} {st.job.id}{extra}{reason}")
    counts = Counter(st.state for st in sts)
    todo = [st for st in sts if st.state in ("missing", "stale", "waiting")]
    est = sum(st.job.est_seconds for st in todo)
    print("\n" + ", ".join(f"{k} {v}" for k, v in sorted(counts.items()))
          + f"; to run: {len(todo)} jobs, roughly {est / 60:.0f} min serially")
    return 0


def cmd_run(args) -> int:
    from .runner import RunConfig, run

    until = None
    if args.until and args.budget:
        raise SystemExit("give --until or --budget, not both")
    if args.until:
        until = parse_until(args.until)
    elif args.budget:
        until = time.time() + parse_duration(args.budget)
    cfg = RunConfig(
        problems_dir=args.problems.resolve(), results_dir=args.results.resolve(),
        cache_dir=args.cache.resolve(), workers=args.workers,
        timing_workers=args.timing_workers, until=until, margin_seconds=args.margin,
        limit=args.next, force=args.force, **memory_config(args),
    )
    jobs = _load_jobs(args)
    if until is not None:
        print(f"deadline {dt.datetime.fromtimestamp(until).isoformat(timespec='seconds')}"
              f" (margin {args.margin:g} s)")
    s = run(jobs, cfg)
    counts = Counter(s.outcomes.values())
    print("\nran {} jobs: {}".format(len(s.outcomes), ", ".join(f"{k} {v}" for k, v in sorted(counts.items())) or "none"))
    if s.deferred:
        print(f"deferred {len(s.deferred)} jobs that would not finish before the deadline")
    if s.cut:
        print(f"stopped {len(s.cut)} jobs at the deadline; they run again next time")
    print_harness(s)
    if s.failed:
        print(f"{len(s.failed)} workers failed without a result:")
        for jid, why in s.failed.items():
            print(f"  {jid}: {why}")
    skipped = Counter(s.skipped.values())
    if skipped:
        print("not run: " + ", ".join(f"{k} {v}" for k, v in sorted(skipped.items())))
    return run_exit_status(s)


def cmd_submit(args) -> int:
    from . import slurm
    from .results import fingerprints_now

    try:
        cfg = slurm.load_config(args.config)
    except slurm.ConfigError as exc:
        print(exc, file=sys.stderr)
        return 2
    problems = specs.load_all(args.problems)
    jobs = _load_jobs(args)
    if args.assume_pass:
        if not (args.dry_run and args.kind == jobs_mod.TIMING):
            print("bench submit: --assume-pass plans timing only: give it with --dry-run "
                  "--kind timing", file=sys.stderr)
            return 2
        import dataclasses

        # Planning only: each timing job without its requirement, so it packs as missing.
        jobs = [dataclasses.replace(j, requires=None, requires_outcomes=None) for j in jobs
                if j.kind == jobs_mod.TIMING]
    try:
        estimates = slurm.read_estimates(args.estimates) if args.estimates else None
        peaks = slurm.read_peaks(args.estimates) if args.estimates else None
        sub = slurm.submit(
            jobs, problems, cfg, root=ROOT, problems_dir=args.problems,
            results_dir=args.results, cache_dir=args.cache, out_dir=args.out,
            fingerprints=fingerprints_now(), dry_run=args.dry_run, skip_long=args.skip_long,
            kind=args.kind, estimates=estimates, spread=args.spread,
            task_seconds=args.task_seconds, set_aside_seconds=args.set_aside_seconds,
            peaks=peaks,
        )
    except slurm.SubmitError as exc:
        print(f"bench submit: {exc}", file=sys.stderr)
        return 2
    p = sub.packing
    if p.set_aside:
        print(f"set aside {len(p.set_aside)} units longer than {args.set_aside_seconds:g} s "
              "(each to an array of its own):")
        for u in p.set_aside:
            print(f"  {' + '.join(j.task_id for j in u)}")
    if p.long and args.set_aside_seconds is not None:  # named for tools/release_run.py
        print(f"too long for one allocation ({len(p.long)}):")
        for u in p.long:
            print(f"  {' + '.join(j.task_id for j in u)}")
    if sub.waiting:
        print(f"not submitted: {len(sub.waiting)} timing jobs whose correctness result is "
              "missing or not current (`bench plan` lists them as waiting)")
    if not p.tasks:
        print("nothing to run: every selected job has a current result"
              + (f" ({len(p.long)} too long for one allocation, skipped)" if p.long else ""))
        return 0
    n_jobs = sum(len(t.jobs) for t in p.tasks)
    longest = max(t.bound(cfg) for t in p.tasks)
    n = len(p.tasks)
    print(f"{n_jobs} jobs in {n} array task{'s' if n != 1 else ''} of {cfg.cpus_per_task} CPUs; "
          f"longest estimate {longest / 3600:.2f} h of a {cfg.time_limit_seconds / 3600:.2f} h "
          "time limit")
    if p.long:
        print(f"skipped {slurm.problems_in(p.long)} problems too long for one allocation "
              "(listed in plan.json)")
    print(f"wrote {sub.directory}")
    if sub.job_id is None:
        print(f"dry run: submit it with  sbatch {sub.directory / 'submit.sbatch'}")
    else:
        print(f"submitted Slurm job {sub.job_id}; logs in {sub.directory / 'logs'}")
    return 0


def cmd_rescore(args) -> int:
    from .jobs import CORRECTNESS
    from .rescore import rescore
    from .results import fingerprints_now

    jobs = [j for j in _load_jobs(args) if j.kind == CORRECTNESS]
    done = rescore(jobs, args.results, fingerprints_now()[CORRECTNESS], force=args.force,
                   dry_run=args.dry_run)
    for r in done:
        if r.state == "rescored":
            change = r.before if r.before == r.after else f"{r.before} -> {r.after}"
            print(f"{'rescored':<16} {r.job.id}  {change}")
        elif r.state != "current" or args.verbose:
            extra = f"  {r.before}" if r.before else ""
            print(f"{r.state:<16} {r.job.id}{extra}" + (f"  ({r.reason})" if r.reason else ""))
    counts = Counter(r.state for r in done)
    changed = sum(1 for r in done if r.state == "rescored" and r.before != r.after)
    tally = ", ".join(f"{k} {v}" for k, v in sorted(counts.items())) or "nothing selected"
    dry = " (dry run: nothing written)" if args.dry_run else ""
    print(f"\n{tally}; {changed} outcomes changed{dry}")
    return 0


def cmd_gather(args) -> int:
    from . import standards
    from .gather import gather
    from .results import fingerprints_now

    # Every stored result, the opt-in jobs' too (the N_p sweep's table).
    reports = gather(_load_jobs(args, every=True), args.results, args.reports,
                     fingerprints_now())
    for name, rows in sorted(reports.items()):
        print(f"{name}: {len(rows)} rows -> {args.reports / (name + '.json')}")
    rows = standards.gather(args.results)
    if rows:
        args.reports.mkdir(parents=True, exist_ok=True)
        (args.reports / "standards.json").write_text(
            json.dumps(rows, indent=1, default=str) + "\n", encoding="utf-8")
        (args.reports / "standards.md").write_text(
            standards.render_markdown(rows), encoding="utf-8")
        print(f"standards: {len(rows)} record(s) -> {args.reports / 'standards.json'}")
    print(f"summary -> {args.reports / 'summary.md'}")
    return 0


def _release(published: Path, offline: bool) -> tuple[dict | None, str | None]:
    """The newest bngsim release to judge the snapshots by, and why it could not be
    looked up: on PyPI now, or (``offline``) the one published/index.json records."""
    from . import staleness, summary

    recorded = summary.recorded_release(published)
    if offline:
        return recorded, None
    try:
        releases = staleness.look_up_releases()
    except (OSError, ValueError) as exc:
        return recorded, f"could not look up the newest bngsim release on PyPI: {exc}"
    return {"version": releases[-1], "releases": releases,
            "checked": dt.datetime.now(dt.UTC).date().isoformat()}, None


def cmd_publish(args) -> int:
    from . import summary
    from .publish import PublishError, default_slurm_config, publish
    from .results import fingerprints_now

    if not args.suite and not args.index:
        print("give a suite to publish, or --index to regenerate the summaries",
              file=sys.stderr)
        return 2
    problems = specs.load_all(args.problems)
    jobs = jobs_mod.jobs_for(problems)
    if args.suite:
        try:
            dest = publish(args.suite, problems, jobs, args.results, args.out,
                           fingerprints_now(), root=ROOT,
                           slurm_config=default_slurm_config(ROOT),
                           allow_partial=args.allow_partial)
        except PublishError as exc:
            print(exc, file=sys.stderr)
            return 1
        print(f"published {args.suite} -> {dest}")
    # The summaries: every snapshot's README and the index, with each suite's status.
    release, error = _release(args.out, args.offline)
    if error:
        kept = f"keeping the recorded {release['version']} ({release['checked']})" \
            if release else "no release recorded"
        print(f"warning: {error}; {kept}", file=sys.stderr)
    written = summary.write(summary.generated(args.out, problems, jobs, release=release,
                                              root=ROOT))
    for path in written:
        print(f"wrote {path}")
    if not written:
        print("summaries already current")
    return 0


def cmd_staleness(args) -> int:
    from . import staleness, summary

    problems = specs.load_all(args.problems)
    jobs = jobs_mod.jobs_for(problems)
    release, error = _release(args.out, args.offline)
    if error:
        print(error, file=sys.stderr)
        return 2
    idx = summary.index(args.out, problems, jobs, release=release, root=ROOT)
    for e in idx["suites"]:
        print(f"{e['suite']:<20} {e['status']:<14} {e.get('snapshot') or ''}")
        for why in e.get("reasons") or []:
            print(f"    - {why}")
        for note in e.get("notes") or []:
            print(f"    ({note})")
    stale = [e for e in idx["suites"] if e["status"] == staleness.OUT_OF_DATE]
    seen = (f"{release['version']} (looked up {release['checked']})" if release
            else "not looked up")
    print(f"\nnewest bngsim release on PyPI: {seen}")
    counts = Counter(e["status"] for e in idx["suites"])
    print(", ".join(f"{counts[s]} {s.lower()}" for s in
                    (staleness.OUT_OF_DATE, staleness.CURRENT, staleness.NOT_PUBLISHED)))
    shown = summary.committed_status(args.out) == summary.status_of(idx)
    if not shown:
        print("published/README.md does not show this: run `bench publish --index` "
              "and commit it")
    if args.json:
        args.json.write_text(json.dumps(
            [{k: e.get(k) for k in ("suite", "status", "snapshot", "reasons")}
             for e in idx["suites"]], indent=1) + "\n", encoding="utf-8")
    if args.markdown:
        args.markdown.write_text(summary.staleness_markdown(idx, shown=shown,
                                                            link_base=args.link_base),
                                 encoding="utf-8")
    if args.write:
        written = summary.write(summary.generated(args.out, problems, jobs, release=release,
                                                  root=ROOT))
        for path in written:
            print(f"wrote {path}")
    return 1 if stale else 0


def cmd_fetch_bionetgen(args) -> int:
    from .fetch import fetch_bionetgen

    print(fetch_bionetgen(args.cache))
    return 0


def cmd_fetch_catalyst(args) -> int:
    from .fetch import fetch_catalyst

    print(fetch_catalyst(args.cache))
    return 0


def cmd_precompile(args) -> int:
    """Compile the environment's Python to bytecode once, so no process compiles it
    at import (``env.precompile``)."""
    from . import env

    before = env.bytecode_identity()["packages"]
    failed = env.precompile()
    after = env.bytecode_identity()
    for name, p in after["packages"].items():
        was = before.get(name, {}).get("compiled", 0)
        print(f"{name}: {p['compiled']} of {p['modules']} modules compiled (was {was})")
    if failed:
        print(f"{len(failed)} files would not compile and stay compiled at import, "
              f"e.g. {failed[0]}")
    gaps = env.bytecode_gaps(after)
    if gaps:
        print("FAIL still uncompiled: " + ", ".join(
            f"{name} {c}/{m}" for name, (c, m) in sorted(gaps.items())))
        return 1
    print("OK   every engine package imports from bytecode")
    return 0


def cmd_fetch_glibc(args) -> int:
    from .fetch import fetch_glibc

    print(fetch_glibc(args.cache))
    return 0


def _model_sources(problems: list[specs.Problem]) -> dict[tuple[str, str], tuple[dict, list[str]]]:
    """Each distinct cached model file the problems read, keyed as the cache is
    (sha256, file name), with the problems that read it. Same bytes under the
    same name are one entry; under another name they are a second entry, since
    BioNetGen names its outputs after the model file and a job reads that path."""
    from .fetch import model_cache_path

    out: dict[tuple[str, str], tuple[dict, list[str]]] = {}
    for p in problems:
        for source in specs.source_files(p):
            key = (source["sha256"], model_cache_path(source, "").name)
            out.setdefault(key, (source, []))[1].append(p.id)
    return out


def cmd_fetch_models(args) -> int:
    from .fetch import model_cache_state, model_file

    problems = specs.load_all(args.problems)
    if args.patterns:
        wanted = {j.problem for j in _load_jobs(args)}
        problems = [p for p in problems if p.id in wanted]
    counts: Counter[str] = Counter()
    for (sha, _), (source, ids) in _model_sources(problems).items():
        where = f"{source['repo']}@{source['commit'][:12]}:{source['path']}"
        state = model_cache_state(source, args.cache)
        if state == "cached":
            counts["cached"] += 1
            print(f"{'cached':<9} {sha[:12]}  {where}")
            continue
        try:
            model_file(source, args.cache)
        except Exception as exc:  # report every file, then fail
            counts["failed"] += 1
            print(f"{'FAIL':<9} {sha[:12]}  {where}\n{'':<10}{exc}\n"
                  f"{'':<10}(named by {', '.join(ids)})")
            continue
        counts["fetched"] += 1
        print(f"{'refetched' if state == 'corrupt' else 'fetched':<9} {sha[:12]}  {where}")
    total = sum(counts.values())
    print(f"\n{total} model files for {len(problems)} problems: "
          f"{counts['cached']} already cached, {counts['fetched']} fetched, "
          f"{counts['failed']} failed -> {args.cache / 'models'}")
    return 1 if counts["failed"] else 0


def _report_model_cache(problems: list[specs.Problem], cache_dir: Path) -> None:
    """One doctor line on the model cache. A gap is a warning, not a failure:
    a job downloads its own model on first use (and `bench submit` fetches all
    of them up front), so only a host with no network would be stuck."""
    from .fetch import model_cache_state

    states = Counter(model_cache_state(src, cache_dir)
                     for src, _ in _model_sources(problems).values())
    total = sum(states.values())
    if states["cached"] == total:
        print(f"OK   {total} model files cached and sha256-checked ({cache_dir / 'models'})")
        return
    gaps = [f"{n} {what}" for what, n in (("not cached", states["missing"]),
                                          ("with the wrong sha256", states["corrupt"])) if n]
    print(f"WARN {total} model files: {', '.join(gaps)} "
          "(run `pixi run fetch-models`; otherwise each job downloads its own)")


def _check_run_network_loads(env) -> bool:
    """Whether run_network actually launches here, and under which loader.

    run_network with no args prints its version and exits 1; the point is only
    that it *loads*. A machine whose glibc is too old fails with a GLIBC error
    unless a newer loader was fetched (`fetch-glibc`).
    """
    launch = env.run_network_launch()
    loader = env.glibc_identity()
    try:
        proc = subprocess.run([*launch, str(env.run_network_bin())],
                              capture_output=True, text=True, timeout=30, check=False)
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"FAIL run_network: cannot launch ({type(exc).__name__}: {exc})")
        return False
    out = (proc.stdout + proc.stderr)
    # The dynamic loader's failure phrasings: a shared object it cannot open, a
    # symbol version the host libc lacks (the GLIBC_2.34 case this swap fixes), or
    # a missing symbol. Any of them means run_network did not actually load -- key
    # off the failure, not off the absence of "GLIBC" (a libstdc++ "cannot open
    # shared object" failure carries no "GLIBC" and must not read as OK).
    load_failed = any(s in out for s in (
        "error while loading shared libraries",
        "not found (required by",
        "symbol lookup error",
        "undefined symbol",
    ))
    if "run_network" in out and not load_failed:
        where = (f"under glibc {loader.get('glibc_version')} ({loader.get('tag')})"
                 if loader.get("swapped") else "with the host loader")
        print(f"OK   run_network loads {where}")
        return True
    detail = out.strip().splitlines()
    msg = detail[-1][:200] if detail else f"exit {proc.returncode}"
    hint = "" if loader.get("swapped") else " (run `pixi run fetch-glibc`)"
    print(f"FAIL run_network does not load: {msg}{hint}")
    return False


# A trivial BNG .net -- one species, one degradation reaction -- used only to
# exercise bngsim's native core end to end (parse + load) in a child process.
# from_net reads a .net directly, so this needs no BNGPATH, no BNG2.pl and no
# network: it isolates the compiled core itself.
_SELFTEST_NET = """\
# bngsim-benchmarks doctor core self-test network
begin parameters
    1 _rateLaw1  1.0
end parameters
begin species
    1 A() 100
end species
begin reactions
    1 1 0 _rateLaw1 #_R1
end reactions
"""


def _selftest_verdict(returncode: int, stderr: str) -> tuple[bool, list[str]]:
    """Turn a core self-test child's exit into (passed, lines-to-print).

    returncode 0 means from_net loaded the model. A NEGATIVE returncode means the
    child died on a signal N (-N): a native crash with no Python traceback -- the
    failure mode this check exists for. Classically an ABI mismatch: a bngsim core
    built against one libstdc++ run against another (a pre-GCC-9 build of
    std::filesystem::path run against a GCC>=9 libstdc++ corrupts the heap inside
    from_net). A POSITIVE returncode is an ordinary Python exception (e.g. the core
    rejected the net) -- surfaced verbatim, not as an ABI diagnosis.
    """
    if returncode == 0:
        return True, ["OK   bngsim core loads a model (from_net)"]
    if returncode < 0:
        sig = -returncode
        try:
            name = signal.Signals(sig).name
        except ValueError:
            name = f"signal {sig}"
        return False, [
            f"FAIL bngsim core crashed loading a trivial model ({name}) -- almost always a C++",
            "     libstdc++ ABI mismatch between the compiler that built bngsim's core and this",
            "     environment's libstdc++ (e.g. a system GCC<9 build of std::filesystem run",
            "     against a conda-forge GCC>=9 libstdc++). Rebuild bngsim's core with the SAME",
            "     toolchain that provides your runtime libstdc++; see docs/BUILD_NOTES.md.",
        ]
    tail = (stderr.strip().splitlines() or ["(no output)"])[-1][:200]
    return False, [f"FAIL bngsim core could not load the self-test model: {tail}"]


def _check_core_loads_net() -> bool:
    """Whether bngsim's native core actually LOADS a model here, not just imports.

    doctor's build-commit check confirms only that ``import bngsim`` works. But the
    compiled core can import cleanly and then segfault on first real use, leaving no
    traceback and no result -- just ``exit -11`` hours into a timing run on an
    otherwise-wasted exclusive node. We catch it before that: load a trivial .net in
    a CHILD process (so a fatal signal cannot take doctor down) with core dumps
    disabled, and translate the exit into an actionable message.
    """
    import tempfile

    def _no_core() -> None:  # pragma: no cover - POSIX child setup
        import resource

        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))

    code = "import sys, bngsim; bngsim.Model.from_net(sys.argv[1])"
    with tempfile.TemporaryDirectory() as d:
        net = Path(d) / "selftest.net"
        net.write_text(_SELFTEST_NET, encoding="utf-8")
        try:
            proc = subprocess.run(
                [sys.executable, "-c", code, str(net)],
                capture_output=True, text=True, timeout=120, check=False,
                preexec_fn=_no_core,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            print(f"FAIL bngsim core: cannot run the load self-test ({type(exc).__name__}: {exc})")
            return False
    passed, lines = _selftest_verdict(proc.returncode, proc.stderr)
    for line in lines:
        print(line)
    return passed


def _check_roadrunner_loads(env) -> bool:
    """Whether libRoadRunner, the SBML reference ODE engine, imports here.

    The environment is pinned to install it (``libroadrunner`` on PyPI, imported
    as ``roadrunner``); a missing or unimportable package is a broken environment,
    so this FAILs rather than warns. The version comes from package metadata
    without the import; the import confirms the wheel actually loads on this host.
    """
    ident = env.roadrunner_identity()
    if not ident.get("version"):
        print(f"FAIL libRoadRunner: {ident.get('error') or 'not installed'} "
              "(pinned in pixi.toml as `libroadrunner`)")
        return False
    try:
        env.import_roadrunner()
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL libRoadRunner {ident['version']} does not import: {type(exc).__name__}: {exc}")
        return False
    print(f"OK   libRoadRunner {ident['version']} imports")
    return True


def _check_bng3_loads(env) -> bool:
    """Whether BioNetGen 3, a reference ODE engine, imports here.

    The environment is pinned to install it (``bionetgen`` 3.x on PyPI, imported as
    ``bionetgen``); a missing or unimportable package, or PyBioNetGen in its place
    (the same name below 3.0), is a broken environment, so this FAILs rather than
    warns. The import confirms its C++ extension loads on this host.
    """
    ident = env.bng3_identity()
    if not ident.get("version"):
        print(f"FAIL BNG3: {ident.get('error') or 'not installed'} "
              "(pinned in pixi.toml as `bionetgen`)")
        return False
    try:
        env.import_bng3()
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL BNG3 {ident['version']} does not import: "
              f"{type(exc).__name__}: {exc}")
        return False
    print(f"OK   BNG3 {ident['version']} imports")
    return True


def _check_catalyst_loads(env) -> bool:
    """Whether Catalyst.jl, a reference engine of the ODE and SSA suites, loads here.

    ``bench fetch-catalyst`` installs it (pixi does not); a missing copy, or one that is
    not what this checkout pins, is a broken environment, so this FAILs. The check
    starts the process a job starts, which loads the packages as they were compiled at
    install and refuses to compile any: its seconds are what a job's start-up costs.
    """
    import tempfile

    ident = env.catalyst_identity()
    if ident.get("error"):
        print(f"FAIL Catalyst.jl: {ident['error']}")
        return False
    from .capabilities.catalyst import CatalystError, Process

    with tempfile.TemporaryDirectory(prefix="bench-doctor-") as tmp:
        try:
            process = Process(Path(tmp))
        except (CatalystError, OSError) as exc:
            print(f"FAIL Catalyst.jl {ident['version']} does not start: {exc}")
            return False
        seconds = process.startup_seconds
        process.close()
    print(f"OK   Catalyst.jl {ident['version']} (Julia {ident['julia']}) starts in {seconds:.0f} s")
    return True


def _check_copasi_loads(env) -> bool:
    """Whether COPASI, the SBML reference ODE engine driven through BASICO, works here.

    The environment is pinned to install it (``copasi-basico`` + ``python-copasi``
    on PyPI, imported as ``basico`` / ``COPASI``); a missing or unimportable
    package is a broken environment, so this FAILs rather than warns. The version
    comes from metadata without the import; the import then confirms the native
    ``python-copasi`` extension actually loads on this host (e.g. the aarch64 wheel
    against the node's glibc).
    """
    ident = env.copasi_identity()
    if not ident.get("version"):
        print(f"FAIL COPASI: {ident.get('error') or 'not installed'} "
              "(pinned in pixi.toml as `copasi-basico` + `python-copasi`)")
        return False
    try:
        import basico  # noqa: F401
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL COPASI {ident['version']} does not import: {type(exc).__name__}: {exc}")
        return False
    print(f"OK   COPASI {ident['version']} imports (basico {ident.get('basico')})")
    return True


_AMICI_SELFTEST = r'''
import sys, tempfile, numpy as np
import amici
from amici.importers.sbml import SbmlImporter
from amici.sim.sundials import run_simulation, SensitivityOrder, LinearMultistepMethod

# A trivial irreversible conversion A -> B, k=1, as SBML. Compiling and running
# this exercises exactly the runtime path AmiciODE uses: sbml2amici shells out to
# $CC/$CXX to build a fresh extension, then CVODES integrates it.
SBML = """<?xml version="1.0" encoding="UTF-8"?>
<sbml xmlns="http://www.sbml.org/sbml/level3/version2/core" level="3" version="2">
  <model>
    <listOfCompartments><compartment id="c" size="1" constant="true"/></listOfCompartments>
    <listOfSpecies>
      <species id="A" compartment="c" initialAmount="1" hasOnlySubstanceUnits="true" boundaryCondition="false" constant="false"/>
      <species id="B" compartment="c" initialAmount="0" hasOnlySubstanceUnits="true" boundaryCondition="false" constant="false"/>
    </listOfSpecies>
    <listOfParameters><parameter id="k" value="1" constant="true"/></listOfParameters>
    <listOfReactions>
      <reaction id="r" reversible="false">
        <listOfReactants><speciesReference species="A" stoichiometry="1" constant="true"/></listOfReactants>
        <listOfProducts><speciesReference species="B" stoichiometry="1" constant="true"/></listOfProducts>
        <kineticLaw><math xmlns="http://www.w3.org/1998/Math/MathML">
          <apply><times/><ci>k</ci><ci>A</ci></apply>
        </math></kineticLaw>
      </reaction>
    </listOfReactions>
  </model>
</sbml>"""

with tempfile.TemporaryDirectory() as d:
    xml = d + "/m.xml"
    open(xml, "w").write(SBML)
    SbmlImporter(xml).sbml2amici("st", d + "/st", generate_sensitivity_code=False, verbose=False)
    model = amici.import_model_module("st", d + "/st").get_model()
    model.set_timepoints(np.linspace(0.0, 1.0, 3))
    solver = model.create_solver()
    solver.set_sensitivity_order(SensitivityOrder.none)
    solver.set_linear_multistep_method(LinearMultistepMethod.BDF)
    rdata = run_simulation(model, solver)
    assert rdata.status == 0, f"status {rdata.status}"
    x = np.asarray(rdata.x)
    assert x.shape == (3, 2), f"shape {x.shape}"
    assert np.all(np.isfinite(x)), "non-finite output"
    # A decays, B grows; a smoke that the integration actually ran.
    assert x[-1, 0] < x[0, 0] and x[-1, 1] > x[0, 1], "trajectory did not evolve"
sys.exit(0)
'''


def _check_scipy_loads(env) -> bool:
    """Whether SciPy, the other engine of the SciPy sweeps, works here: a missing
    package, or solvers whose compiled part does not load on this host, is a broken
    environment, so this FAILs rather than warns."""
    ident = env.scipy_identity()
    if not ident.get("version"):
        print(f"FAIL SciPy: {ident.get('error') or 'not installed'} "
              "(pinned in pixi.toml as `scipy`)")
        return False
    try:
        import scipy.integrate  # noqa: F401
    except Exception as exc:  # noqa: BLE001 - any import failure is a FAIL
        print(f"FAIL SciPy {ident['version']} does not import: {type(exc).__name__}: {exc}")
        return False
    print(f"OK   SciPy {ident['version']} imports")
    return True


def _check_amici_loads(env) -> bool:
    """Whether AMICI, the CVODES reference engine, compiles AND runs a model here.

    AMICI ships an sdist only, so it is built from source on install, and every
    model it runs compiles a fresh C++ extension via ``sbml2amici`` using
    ``$CC``/``$CXX``. That per-model compile is the ABI-risky step -- a mismatch
    between the compiler and this env's libstdc++ is what segfaulted bngsim's core
    on ARM -- so a bare ``import amici`` is not enough: doctor must exercise the
    compile+run, as ``_check_core_loads_net`` does for bngsim. It runs in a CHILD
    process (a fatal signal cannot take doctor down) and translates a crash into an
    actionable ABI message. FAILs (not warns): the environment is pinned to install
    AMICI, so an absent or broken one is a broken environment.
    """
    ident = env.amici_identity()
    if not ident.get("version"):
        print(f"FAIL AMICI: {ident.get('error') or 'not installed'} "
              "(pinned in pixi.toml as `amici`)")
        return False
    if ident.get("error"):
        # Installed, but not identifiable (a git install that records no commit): a
        # result could not name the AMICI it ran.
        print(f"FAIL AMICI {ident['version']}: {ident['error']}")
        return False
    # A build from git reports its release's version; name it by its label.
    ident = {**ident, "version": ident.get("label") or ident["version"]}

    def _no_core() -> None:  # pragma: no cover - POSIX child setup
        import resource

        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))

    try:
        proc = subprocess.run(
            [sys.executable, "-c", _AMICI_SELFTEST],
            capture_output=True, text=True, timeout=300, check=False,
            preexec_fn=_no_core,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"FAIL AMICI {ident['version']}: cannot run the compile self-test "
              f"({type(exc).__name__}: {exc})")
        return False
    if proc.returncode == 0:
        print(f"OK   AMICI {ident['version']} compiles and runs a model")
        return True
    if proc.returncode < 0:
        sig = -proc.returncode
        try:
            name = signal.Signals(sig).name
        except ValueError:
            name = f"signal {sig}"
        print(f"FAIL AMICI {ident['version']} crashed compiling/running a model ({name}) -- almost")
        print("     always a C++ libstdc++ ABI mismatch between $CC/$CXX and this environment's")
        print("     libstdc++. Set CC/CXX to the conda-forge compiler; see docs/BUILD_NOTES.md.")
        return False
    tail = (proc.stderr.strip().splitlines() or ["(no output)"])[-1][:200]
    print(f"FAIL AMICI {ident['version']} could not compile/run the self-test model: {tail}")
    return False


def _check_nfsim_loads(env) -> bool:
    """Whether the standalone NFsim (bundled with BioNetGen) launches here, under
    the same loader as run_network, and which version it reports.

    NFsim with no arguments prints its banner (``starting NFsim v1.14.3...``) and
    exits. The network-free capability runs it through BNG2.pl, whose ``bin/NFsim``
    the harness wraps with this launch prefix (``env.bng_launch_tree``).
    """
    from .env import LOAD_FAILURES  # the loader's messages, as run_network's staging reads them

    ident = env.nfsim_identity()
    if not ident.get("path"):
        print(f"FAIL NFsim: {ident.get('error')}")
        return False
    try:
        proc = subprocess.run([*env.run_network_launch(), ident["path"]], capture_output=True,
                              text=True, timeout=30, check=False)
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"FAIL NFsim: cannot launch ({type(exc).__name__}: {exc})")
        return False
    out = proc.stdout + proc.stderr
    m = re.search(r"starting NFsim v([0-9][0-9.]*[0-9])", out)
    if m and not any(s in out for s in LOAD_FAILURES):
        want = ident.get("version")
        if want and m.group(1) != want:
            print(f"FAIL NFsim reports v{m.group(1)}, but {ident.get('bundled_with')} "
                  f"should bundle v{want}")
            return False
        print(f"OK   NFsim {m.group(1)} loads ({ident['path']})")
        return True
    detail = out.strip().splitlines()
    print(f"FAIL NFsim does not load: {detail[-1][:200] if detail else proc.returncode}")
    return False


def _encoding_is_utf8(enc: str) -> bool:
    """Whether ``enc`` names UTF-8, however it is spelled (``UTF-8``, ``utf8``)."""
    try:
        import codecs

        return codecs.lookup(enc).name == "utf-8"
    except (LookupError, TypeError):
        return False


def cmd_standards(args) -> int:
    from . import standards

    if args.standards_cmd == "list":
        for name, info in standards.STANDARDS.items():
            print(f"{name}: {info['title']}")
            print(f"  {info['source']}@{info['commit']} ({info['describe']})")
        try:
            path = standards.suite_dir(args.cache)
            pin = standards.verify_pin(path)
            print(f"  cache: {path} ({pin['case_dirs']} cases, "
                  f"{'pinned' if pin['pinned'] else 'unpinned'})")
        except Exception as exc:  # noqa: BLE001 - a missing cache is information
            print(f"  cache: {exc}")
        return 0
    if args.standards_cmd == "fetch":
        path = standards.fetch(args.cache, force=args.force)
        print(f"SBML Test Suite ready at {path}")
        return 0
    if args.standards_cmd == "run":
        return standards.run(args)
    if args.standards_cmd == "score":
        return standards.score(args)
    if args.standards_cmd == "merge":
        return standards.merge(args)
    if args.standards_cmd == "publish":
        standards.publish(args)
        return 0
    if args.standards_cmd == "dsmts":
        from . import dsmts

        if args.dsmts_cmd == "list":
            for cid, case in dsmts.proper_cases().items():
                print(f"{cid}  {case.get('synopsis', '')}")
            root = dsmts.corpus_dir(args.cache)
            info = dsmts.verify_corpus(root)
            print(f"corpus: {root} ({info['files']} files, "
                  f"{'ok' if info['ok'] else 'INCOMPLETE'})")
            return 0
        if args.dsmts_cmd == "fetch":
            root = dsmts.fetch(args.cache, force=args.force)
            print(f"DSMTS corpus ready at {root}")
            return 0
        if args.dsmts_cmd == "publish":
            dsmts.publish(args)
            return 0
    raise AssertionError(args.standards_cmd)


def cmd_sharding(args) -> int:
    from . import sharding
    from .publish import PublishError, default_slurm_config
    from .results import fingerprints_now

    if args.sharding_cmd == "publish":
        problems = specs.load_all(args.problems)
        jobs = jobs_mod.jobs_for(problems)
        try:
            dest = sharding.publish(problems, jobs, args.results, args.out,
                                    fingerprints_now(), root=args.root,
                                    slurm_config=default_slurm_config(args.root))
        except PublishError as exc:
            print(f"bench sharding publish: {exc}", file=sys.stderr)
            return 1
        print(f"published parameter sharding -> {dest}")
        return 0
    raise AssertionError(args.sharding_cmd)


def cmd_showcase(args) -> int:
    from . import showcase
    from .publish import PublishError, default_slurm_config

    if args.showcase_cmd == "publish":
        problems = specs.load_all(args.problems)
        jobs = jobs_mod.jobs_for(problems)
        try:
            dest = showcase.publish(problems, jobs, args.problem, args.results, args.out,
                                    root=args.root, study=args.study,
                                    slurm_config=default_slurm_config(args.root),
                                    made_in=args.made_in, remote=args.remote,
                                    repo=args.repo)
        except PublishError as exc:
            print(f"bench showcase publish: {exc}", file=sys.stderr)
            return 1
        print(f"published the showcase -> {dest}")
        manifest = json.loads((dest / showcase.MANIFEST).read_text(encoding="utf-8"))
        for e in manifest.get("left_out") or []:
            print(f"left out (optional): {e['job_id']}: {e['reason']}", file=sys.stderr)
        print("run `bench publish --index` so the results page points to it",
              file=sys.stderr)
        return 0
    if args.showcase_cmd == "index":
        try:
            written = showcase.write(showcase.generated(args.out))
        except PublishError as exc:
            print(f"bench showcase index: {exc}", file=sys.stderr)
            return 1
        for path in written:
            print(f"wrote {path}")
        if not written:
            print("every generated showcase file is up to date")
        return 0
    raise AssertionError(args.showcase_cmd)


def cmd_models(args) -> int:
    from . import catalog

    if args.models_cmd == "index":
        problems = specs.load_all(args.problems)
        try:
            files = catalog.generated(args.out, problems=problems, cache_dir=args.cache,
                                      refresh=args.refresh, offline=args.offline)
        except catalog.CatalogError as exc:
            print(f"bench models index: {exc}", file=sys.stderr)
            return 1
        if args.check:
            stale = catalog.differing(files)
            for path in stale:
                print(f"stale {path}", file=sys.stderr)
            if stale:
                return 1
            print("every generated model-catalog file is up to date")
            return 0
        written = catalog.write(files)
        for path in written:
            print(f"wrote {path}")
        return 0
    raise AssertionError(args.models_cmd)


def cmd_doctor(args) -> int:
    import locale

    from . import env
    from ._vendor import VENDOR_JSON, parity_core_record
    from .fetch import sha256_file

    ok = True
    info = env.environment()
    print(json.dumps(info, indent=2, default=str))
    enc = locale.getpreferredencoding(False)
    if _encoding_is_utf8(enc):
        print(f"OK   text files are read as {enc}")
    else:
        ok = False
        print(f"FAIL text files are read as {enc}, not UTF-8 "
              "(set PYTHONUTF8=1; a model with a non-ASCII byte would fail to load)")
    gaps = env.bytecode_gaps(info["python_bytecode"])
    if gaps:
        print("WARN not compiled to bytecode: " + ", ".join(
            f"{name} {c}/{m} modules" for name, (c, m) in sorted(gaps.items()))
            + "; each process compiles them at import, inside a timed setup"
            + ("" if info["python_bytecode"]["writes"] else
               ", and this one cannot keep them (PYTHONDONTWRITEBYTECODE)")
            + " (run `pixi run precompile`)")
    else:
        print("OK   the engines' Python imports from bytecode")
    b, g = info["bngsim"], info["bionetgen"]
    if not b.get("build_commit"):
        ok = False
        print(f"FAIL bngsim: {b.get('error') or 'no build commit'}")
    else:
        # The core imported (it stamped a commit); confirm it also LOADS a model.
        # A core that imports but segfaults in from_net otherwise sails past doctor
        # and dies only mid-run (see docs/BUILD_NOTES.md, ABI mismatch).
        ok = _check_core_loads_net() and ok
    if g.get("error"):
        ok = False
        print(f"FAIL BioNetGen: {g['error']} (run `pixi run fetch-bionetgen`)")
    elif not g.get("fetched"):
        print("WARN BioNetGen: not the fetched, sha256-checked copy")
    if not g.get("error"):
        ok = _check_run_network_loads(env) and ok
    ok = _check_roadrunner_loads(env) and ok
    ok = _check_copasi_loads(env) and ok
    ok = _check_amici_loads(env) and ok
    ok = _check_bng3_loads(env) and ok
    ok = _check_catalyst_loads(env) and ok
    ok = _check_scipy_loads(env) and ok
    if not g.get("error"):
        ok = _check_nfsim_loads(env) and ok
    rec = parity_core_record()
    for name, want in rec["files"].items():
        if sha256_file(VENDOR_JSON.parent / "parity_core" / name) != want:
            ok = False
            print(f"FAIL vendored parity_core/{name} differs from VENDOR.json")
    try:
        problems = specs.load_all(args.problems)
        print(f"OK   {len(problems)} problem specs load")
        _report_model_cache(problems, args.cache)
    except specs.SpecError as exc:
        ok = False
        print(f"FAIL problem specs:\n{exc}")
    # The fitting suite's separate interpreter (application layer): a warning
    # here, and required by `bench submit` only when a fit job is selected.
    try:
        from . import env as _env

        pybnf = _env.pybnf_identity()
        if pybnf.get("error"):
            print(f"WARN PyBNF: {pybnf['error']}")
        else:
            print(f"OK   PyBNF: {pybnf.get('pybnf')} "
                  f"(bngsim {pybnf.get('bngsim')} {str(pybnf.get('bngsim_build'))[:12]}, "
                  f"libRoadRunner {pybnf.get('roadrunner')})")
    except Exception as exc:  # noqa: BLE001 - information, not a failure
        print(f"WARN PyBNF: {exc}")
    # Standards corpora are optional: a missing checkout is a warning, not a
    # reason the core environment is not ready.
    try:
        from . import standards

        pin = standards.verify_pin(standards.suite_dir(args.cache))
        print(f"OK   SBML Test Suite: {pin['case_dirs']} cases at "
              f"{str(pin['commit'])[:12]} ({pin['describe']})")
    except Exception as exc:  # noqa: BLE001 - information, not a failure
        print(f"WARN SBML Test Suite: {exc}")
    print("READY" if ok else "NOT READY")
    return 0 if ok else 1


def cmd_bundle(args) -> int:
    """Create or validate a portable result bundle."""
    from . import bundle

    if args.bundle_cmd == "validate":
        try:
            manifest = bundle.validate(args.bundle)
        except bundle.BundleError as exc:
            print(exc, file=sys.stderr)
            return 1
        bng = manifest.get("bngsim") or {}
        print(f"valid bundle: {len(manifest.get('jobs') or [])} job results, "
              f"bngsim {bng.get('version')} ({bng.get('build_commit')})")
        return 0
    try:
        selected = [] if args.sweeps_only else _load_jobs(args, every=args.all)
        sweep_jobs = []
        if args.sweeps:
            names = [n.strip() for n in args.sweeps.split(",") if n.strip()]
            from . import sweeps as sweeps_mod
            bad = [n for n in names if n not in sweeps_mod.SWEEPS]
            if bad:
                raise bundle.BundleError(
                    f"unknown sweep {', '.join(bad)} (one of {', '.join(sweeps_mod.SWEEPS)})")
            _, sweep_jobs = sweeps_mod.load_all(args.sweeps_root, names)
        dest = bundle.create(
            selected, problems=specs.load_all(args.problems), results_dir=args.results,
            out_dir=args.out, root=ROOT, sweep_jobs=sweep_jobs,
            sweeps_results=args.sweeps_results or args.results / "sweeps",
            reports_dir=args.reports)
    except (bundle.BundleError, OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 1
    print(f"wrote {dest}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="bench", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("list", help="problems and their jobs")
    _common(p)
    p.add_argument("patterns", nargs="*")
    p.set_defaults(fn=cmd_list)

    p = sub.add_parser("plan", help="where each job stands")
    _common(p)
    p.add_argument("patterns", nargs="*")
    p.set_defaults(fn=cmd_plan)

    p = sub.add_parser("run", help="run jobs without a current result")
    _common(p)
    p.add_argument("patterns", nargs="*")
    p.add_argument("--workers", type=int, default=1, help="concurrent correctness jobs")
    p.add_argument("--timing-workers", type=int, default=1, help="concurrent timing jobs")
    p.add_argument("--until", help="deadline: ISO 8601 time, HH:MM, or 'slurm'")
    p.add_argument("--budget", help="deadline as a duration from now, e.g. 9h30m")
    p.add_argument("--margin", type=float, default=300.0,
                   help="seconds kept free before the deadline (default 300)")
    p.add_argument("--next", type=int, help="launch at most this many jobs")
    p.add_argument("--force", action="store_true", help="re-run jobs with a current result")
    p.add_argument("--jobs-from", type=Path,
                   help="run exactly the job ids in this file, one per line (as `bench submit` writes)")
    _memory_options(p)
    p.set_defaults(fn=cmd_run)

    p = sub.add_parser("submit", help="submit jobs as a Slurm job array")
    _common(p)
    p.add_argument("patterns", nargs="*")
    p.add_argument("--config", type=Path, default=ROOT / "slurm.yaml",
                   help="cluster settings (default: ./slurm.yaml; see slurm.example.yaml)")
    p.add_argument("--out", type=Path, default=ROOT / "slurm",
                   help="where submission directories go (default: ./slurm)")
    p.add_argument("--dry-run", action="store_true",
                   help="write the submission directory but do not call sbatch")
    p.add_argument("--skip-long", action="store_true",
                   help="submit the rest when some problems would not fit one allocation")
    p.add_argument("--kind", choices=jobs_mod.KINDS,
                   help="submit only this kind of job: correctness (no timing job), or "
                        "timing (only those whose correctness result is current and lets "
                        "them run; never a correctness job)")
    p.add_argument("--estimates", type=Path,
                   help="plan with these estimates: a JSON object of job id to seconds, the "
                        "least each job is planned at (the specs' estimates otherwise)")
    _packing_options(p)
    p.add_argument("--assume-pass", action="store_true",
                   help="with --dry-run --kind timing: plan every timing job as if its "
                        "correctness job had passed (what the timing would cost)")
    p.set_defaults(fn=cmd_submit)

    p = sub.add_parser("rescore",
                       help="re-score stored correctness results with the current verdict")
    _common(p)
    p.add_argument("patterns", nargs="*")
    p.add_argument("--force", action="store_true",
                   help="re-score current results too (they are rewritten as they are)")
    p.add_argument("--dry-run", action="store_true", help="report, but write nothing")
    p.add_argument("--verbose", action="store_true", help="also list the current results")
    p.set_defaults(fn=cmd_rescore)

    p = sub.add_parser("gather", help="assemble results into reports")
    _common(p)
    p.add_argument("--reports", type=Path, default=ROOT / "reports")
    p.set_defaults(fn=cmd_gather, patterns=None)

    p = sub.add_parser("bundle", help="create or validate a portable result bundle")
    bs = p.add_subparsers(dest="bundle_cmd", required=True)
    q = bs.add_parser("create", help="package selected current results and reports")
    _common(q)
    q.add_argument("patterns", nargs="*")
    q.add_argument("--out", type=Path, default=ROOT / "result-bundle",
                   help="new bundle directory (default: ./result-bundle)")
    q.add_argument("--reports", type=Path,
                   help="copy these gathered reports instead of generating them")
    q.add_argument("--jobs-from", type=Path,
                   help="exactly the job ids in this file, one per line")
    q.add_argument("--all", action="store_true",
                   help="also select opt-in jobs and showcase demonstrations")
    q.add_argument("--sweeps",
                   help="also bundle these sweeps, comma-separated (their jobs come from "
                        "the pinned corpora)")
    q.add_argument("--sweeps-root", type=Path, default=ROOT / "sweeps",
                   help="the sweeps directory holding corpora/ (default: ./sweeps)")
    q.add_argument("--sweeps-results", type=Path,
                   help="the sweeps' results (default: RESULTS/sweeps)")
    q.add_argument("--sweeps-only", action="store_true",
                   help="bundle only the sweeps named by --sweeps, no suite jobs")
    q.set_defaults(fn=cmd_bundle)
    q = bs.add_parser("validate", help="check a bundle without its original results")
    q.add_argument("bundle", type=Path)
    q.set_defaults(fn=cmd_bundle)

    p = sub.add_parser("publish",
                       help="write a suite's results, scrubbed, to published/ for committing")
    _common(p)
    p.add_argument("suite", nargs="?", help="a suite name, e.g. ode-net")
    p.add_argument("--out", type=Path, default=ROOT / "published")
    p.add_argument("--index", action="store_true",
                   help="only regenerate the summaries: published/README.md, index.json "
                        "and every snapshot's CSVs and README.md, from its job records "
                        "(publishing a suite does too)")
    p.add_argument("--offline", action="store_true",
                   help="judge the snapshots by the bngsim release index.json records "
                        "instead of looking up PyPI")
    p.add_argument("--allow-partial", action="store_true",
                   help="publish the suite before its last jobs finish: the snapshot is "
                        "marked partial and lists each job with no result yet as PENDING "
                        "(a stale result is still refused)")
    p.set_defaults(fn=cmd_publish, patterns=None)

    p = sub.add_parser("staleness",
                       help="which published snapshots are out of date, and why "
                            "(exit 1 when one is, 2 when PyPI cannot be read)")
    _common(p)
    p.add_argument("--out", type=Path, default=ROOT / "published",
                   help="the published results (default: ./published)")
    p.add_argument("--offline", action="store_true",
                   help="use the bngsim release index.json records instead of PyPI")
    p.add_argument("--markdown", type=Path,
                   help="also write the out-of-date suites as markdown (an issue body)")
    p.add_argument("--link-base", default=None,
                   help="URL that published/ paths in --markdown are relative to")
    p.add_argument("--write", action="store_true",
                   help="also regenerate the summaries with this status (as publish --index)")
    p.add_argument("--json", type=Path,
                   help="also write each suite's status, snapshot and reasons as JSON")
    p.set_defaults(fn=cmd_staleness, patterns=None)

    p = sub.add_parser("fetch-bionetgen", help="download and check BioNetGen")
    _common(p)
    p.set_defaults(fn=cmd_fetch_bionetgen)

    p = sub.add_parser("fetch-catalyst",
                       help="install the pinned Julia and Catalyst.jl's locked packages")
    _common(p)
    p.set_defaults(fn=cmd_fetch_catalyst)

    p = sub.add_parser("fetch-models",
                       help="download and check every model file the specs pin")
    _common(p)
    p.add_argument("patterns", nargs="*",
                   help="only the problems with a job matching one of these")
    p.set_defaults(fn=cmd_fetch_models)

    p = sub.add_parser("precompile",
                       help="compile the environment's Python to bytecode, once per install")
    p.set_defaults(fn=cmd_precompile)

    p = sub.add_parser("fetch-glibc",
                       help="install a newer glibc loader (old-glibc Linux hosts only)")
    _common(p)
    p.set_defaults(fn=cmd_fetch_glibc)

    p = sub.add_parser("doctor", help="the environment a job would record")
    _common(p)
    p.set_defaults(fn=cmd_doctor)

    p = sub.add_parser("standards", help="standards-layer conformance sets "
                       "(SBML Test Suite)")
    ss = p.add_subparsers(dest="standards_cmd", required=True)

    def standards_name():
        from . import standards

        return standards.NAME

    def std_common(q, *, results=True):
        q.add_argument("--cache", type=Path, default=ROOT / ".cache",
                       help="downloads and the suite checkout (default: ./.cache)")
        q.add_argument("--suite-dir", type=Path,
                       help="a checkout or its cases/semantic (default: "
                            "$SBML_TEST_SUITE_DIR or the cache)")
        q.add_argument("--allow-unpinned", action="store_true",
                       help="run a checkout that is not at the pinned commit")
        if results:
            q.add_argument("--results", type=Path,
                           default=ROOT / "results" / "standards" / standards_name(),
                           help="where the conformance payloads and record go")

    q = ss.add_parser("list", help="the standards sets and the cached suite")
    q.add_argument("--cache", type=Path, default=ROOT / ".cache")
    q.set_defaults(fn=cmd_standards)
    q = ss.add_parser("fetch", help="sparse-checkout the pinned SBML Test Suite")
    q.add_argument("--cache", type=Path, default=ROOT / ".cache")
    q.add_argument("--force", action="store_true", help="re-checkout even if present")
    q.set_defaults(fn=cmd_standards)
    q = ss.add_parser("run", help="run the fair SBML Test Suite harness")
    std_common(q)
    q.add_argument("--engines", default="bngsim",
                   help="comma list of bngsim,rr,amici,copasi, or all; "
                        "bng3 is available for the native-reader probe")
    q.add_argument("--bngsim-defaults", dest="bngsim_defaults",
                   action="store_true", default=True,
                   help="also run BNGsim at its own defaults beside the suite "
                        "conventions (default when bngsim is selected)")
    q.add_argument("--no-bngsim-defaults", dest="bngsim_defaults",
                   action="store_false",
                   help="run only the suite-conventions BNGsim")
    q.add_argument("--mode", default="both", choices=("correctness", "timing", "both"))
    q.add_argument("--effort", default="high", choices=("low", "medium", "high"))
    q.add_argument("--quick", type=int, default=0, help="first N cases after filters")
    q.add_argument("--case", default="", help="one case, e.g. 00001")
    q.add_argument("--tag-prefix", default="", help="only cases with this tag prefix")
    q.add_argument("--shard", metavar="I/N",
                   help="run only shard I of N (1-based) of the case list; "
                        "merge the shards with `bench standards merge`")
    q.set_defaults(fn=cmd_standards)
    q = ss.add_parser("score", help="the official-equivalent SBML Test Suite score")
    std_common(q)
    q.add_argument("--effort", default="high", choices=("low", "medium", "high"))
    q.add_argument("--quick", type=int, default=0, help="first N cases after filters")
    q.add_argument("--case", default="", help="one case, e.g. 00001")
    q.set_defaults(fn=cmd_standards)
    q = ss.add_parser("merge", help="merge shard results from `run --shard` into one set")
    q.add_argument("--shards", type=Path, nargs="+", required=True,
                   help="the shard result directories, each with its payload and record")
    q.add_argument("--out", type=Path, required=True,
                   help="where the merged payload and record go")
    q.add_argument("--allow-partial", action="store_true",
                   help="merge a subset of the suite (a pilot), not all 1,823 cases")
    q.set_defaults(fn=cmd_standards)
    q = ss.add_parser("publish", help="publish the conformance snapshot")
    q.add_argument("--results", type=Path,
                   default=ROOT / "results" / "standards" / standards_name())
    q.add_argument("--out", type=Path, default=ROOT / "published")
    q.add_argument("--root", type=Path, default=ROOT,
                   help="the checkout the results were made in (for scrubbing)")
    q.set_defaults(fn=cmd_standards)

    # DSMTS: the 39 stochastic cases, generated into problems/standards and run
    # as opt-in jobs (`bench submit 'dsmts/'`), published as a standards snapshot.
    d = ss.add_parser("dsmts", help="the 39 DSMTS stochastic cases")
    ds = d.add_subparsers(dest="dsmts_cmd", required=True)
    q = ds.add_parser("list", help="the cases and the corpus's verification state")
    q.add_argument("--cache", type=Path, default=ROOT / ".cache")
    q.set_defaults(fn=cmd_standards)
    q = ds.add_parser("fetch", help="fetch and verify the pinned stochastic corpus")
    q.add_argument("--cache", type=Path, default=ROOT / ".cache")
    q.add_argument("--force", action="store_true", help="re-checkout even if present")
    q.set_defaults(fn=cmd_standards)
    q = ds.add_parser("publish", help="publish the DSMTS conformance snapshot")
    q.add_argument("--problems", type=Path, default=ROOT / "problems")
    q.add_argument("--results", type=Path, default=ROOT / "results")
    q.add_argument("--out", type=Path, default=ROOT / "published")
    q.add_argument("--root", type=Path, default=ROOT,
                   help="the checkout the results were made in (for scrubbing)")
    q.set_defaults(fn=cmd_standards)

    p = sub.add_parser("sharding", help="the BNGsim parameter-sharding study "
                       "(sens_shard)")
    ss = p.add_subparsers(dest="sharding_cmd", required=True)
    q = ss.add_parser("publish", help="publish the sharding snapshot")
    q.add_argument("--problems", type=Path, default=ROOT / "problems",
                   help="problem specs (default: ./problems)")
    q.add_argument("--results", type=Path, default=ROOT / "results",
                   help="per-job results (default: ./results)")
    q.add_argument("--out", type=Path, default=ROOT / "published",
                   help="the published results (default: ./published)")
    q.add_argument("--root", type=Path, default=ROOT,
                   help="the checkout the results were made in (for scrubbing)")
    q.set_defaults(fn=cmd_sharding)

    p = sub.add_parser("showcase", help="publish a showcase's results to showcases/ "
                       "(docs/showcases.md)")
    ss = p.add_subparsers(dest="showcase_cmd", required=True)
    q = ss.add_parser("publish", help="publish one study of a showcase problem")
    q.add_argument("problem", help="the showcase problem's id")
    q.add_argument("--study", default=None,
                   help="the study to publish (default: the problem's only one)")
    q.add_argument("--problems", type=Path, default=ROOT / "problems",
                   help="problem specs (default: ./problems)")
    q.add_argument("--results", type=Path, default=ROOT / "results",
                   help="per-job results (default: ./results)")
    q.add_argument("--out", type=Path, default=ROOT / "showcases",
                   help="the showcases' results (default: ./showcases)")
    q.add_argument("--root", type=Path, default=ROOT,
                   help="the checkout the results were made in (for scrubbing)")
    q.add_argument("--made-in", type=Path, action="append", default=[], metavar="PATH",
                   help="another checkout the records were made in, whose paths are "
                   "scrubbed as --root's are (repeatable)")
    q.add_argument("--remote", default=None, metavar="URL_OR_NAME",
                   help="the repository each record's harness commit must be on, on a "
                   "branch or tag (default: lanl/bngsim-benchmarks on GitHub)")
    q.add_argument("--repo", type=Path, default=None,
                   help="the checkout that shows a commit is behind a branch's or tag's "
                   "tip (default: the current directory)")
    q.set_defaults(fn=cmd_showcase)
    q = ss.add_parser("index", help="regenerate the showcases' index and every study's "
                      "tables, README.md and figures from the committed job records")
    q.add_argument("--out", type=Path, default=ROOT / "showcases",
                   help="the showcases' results (default: ./showcases)")
    q.set_defaults(fn=cmd_showcase)

    p = sub.add_parser("models", help="the model catalog in models/ "
                       "(docs/models.md)")
    ss = p.add_subparsers(dest="models_cmd", required=True)
    q = ss.add_parser("index", help="regenerate models/ from the specs and the pinned "
                      "model files (or the committed feature cache)")
    q.add_argument("--problems", type=Path, default=ROOT / "problems",
                   help="problem specs (default: ./problems)")
    q.add_argument("--out", type=Path, default=ROOT / "models",
                   help="the catalog (default: ./models)")
    q.add_argument("--cache", type=Path, default=ROOT / ".cache",
                   help="downloaded model files (default: ./.cache)")
    q.add_argument("--refresh", action="store_true",
                   help="recompute every feature from the pinned model files")
    q.add_argument("--offline", action="store_true",
                   help="use only the committed feature cache; never download")
    q.add_argument("--check", action="store_true",
                   help="report stale files and exit 1 instead of writing")
    q.set_defaults(fn=cmd_models)

    from . import sweep_cli
    from .discontinuity import add_parser as add_discontinuity
    from .sens_conformance import add_parser as add_sens_conformance

    sweep_cli.add_parser(sub, ROOT)
    add_sens_conformance(sub)
    add_discontinuity(sub)

    args = ap.parse_args(argv)
    try:
        return args.fn(args)
    except specs.SpecError as exc:
        print(exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
