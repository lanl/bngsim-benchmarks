"""``bench sweep``: the sweeps' own commands (docs/sweeps.md §6).

    bench sweep list   [SWEEP...]                the sweeps, their corpora and job counts
    bench sweep fetch  [SWEEP...]                download and sha256-check every corpus file
    bench sweep plan   [SWEEP...] [--sample N]   where each job stands, and what is left
    bench sweep run    [SWEEP...] [--sample N]   run every job without a current result
    bench sweep submit [SWEEP...] [--sample N]   the same, as a Slurm job array
    bench sweep gather [SWEEP...]                one report per sweep, into reports/sweeps/
    bench sweep publish SWEEP...                 a sweep's rows, into published/sweeps/
    bench sweep cost   [SWEEP...]                the full sweeps' cost, from measured results

A sweep's jobs come from its corpus manifest (``sweeps/corpora/``), never from the
problem specs, and its results go to their own directory (``results/sweeps/``), so
nothing here reaches a core suite's tables. ``--sample N`` takes N models of each
named sweep spread over its corpus by size (a pilot); job-id substrings (``--match``)
narrow further.
"""

from __future__ import annotations

import argparse
import datetime as dt
import sys
import time
from collections import Counter
from pathlib import Path

from . import jobs as jobs_mod
from . import sweeps


def add_parser(sub, root: Path) -> None:
    p = sub.add_parser("sweep", help="pairwise parity and timing sweeps over whole corpora")
    ss = p.add_subparsers(dest="sweep_cmd", required=True)

    def common(q):
        q.add_argument("names", nargs="*", metavar="SWEEP",
                       help=f"sweeps (default: all of {', '.join(sweeps.SWEEPS)})")
        q.add_argument("--root", "--problems", dest="root", type=Path, default=root / "sweeps",
                       help="the sweeps directory, holding corpora/ (default: ./sweeps)")
        q.add_argument("--results", type=Path, default=root / "results" / "sweeps",
                       help="the sweeps' results (default: ./results/sweeps)")
        q.add_argument("--cache", type=Path, default=root / ".cache",
                       help="downloads (default: ./.cache)")
        q.add_argument("--sample", type=int, help="only N models per sweep, spread by size")
        q.add_argument("--match", action="append", default=[],
                       help="only jobs whose id contains this (repeatable; OR'd)")
        q.add_argument("--jobs-from", type=Path,
                       help="exactly the job ids in this file (as `bench sweep submit` writes)")
        if q.prog.split()[-1] in ("plan", "gather", "publish", "cost"):
            q.add_argument("--slurm-config", type=Path,
                           help="judge timing against this config's node type "
                                "(default ./slurm.yaml)")

    q = ss.add_parser("list", help="the sweeps, their corpora and job counts")
    common(q)
    q.add_argument("--names", dest="names_only", action="store_true",
                   help="only the sweeps' names, one a line")
    q.set_defaults(fn=cmd_list)

    q = ss.add_parser("fetch", help="download and check every corpus file")
    common(q)
    q.set_defaults(fn=cmd_fetch)

    q = ss.add_parser("plan", help="where each job stands")
    common(q)
    q.add_argument("--quiet", action="store_true", help="only the totals")
    q.set_defaults(fn=cmd_plan)

    q = ss.add_parser("run", help="run every selected job without a current result")
    common(q)
    q.add_argument("--workers", type=int, default=1, help="concurrent correctness jobs")
    q.add_argument("--timing-workers", type=int, default=1, help="concurrent timing jobs")
    q.add_argument("--until", help="deadline: ISO 8601 time, HH:MM, or 'slurm'")
    q.add_argument("--budget", help="deadline as a duration from now, e.g. 9h30m")
    q.add_argument("--margin", type=float, default=300.0)
    q.add_argument("--next", type=int, help="launch at most this many jobs")
    q.add_argument("--force", action="store_true", help="re-run jobs with a current result")
    q.add_argument("--kind", choices=jobs_mod.KINDS,
                   help="run only this kind of job (correctness anywhere; timing only on the "
                        "timing node type)")
    q.add_argument("--correctness-only", action="store_const", dest="kind",
                   const=jobs_mod.CORRECTNESS, help="the same as --kind correctness")
    from .cli import _memory_options

    _memory_options(q)
    q.set_defaults(fn=cmd_run)

    q = ss.add_parser("submit", help="submit the selected jobs as a Slurm job array")
    common(q)
    q.add_argument("--config", type=Path, default=root / "slurm.yaml")
    q.add_argument("--out", type=Path, default=root / "slurm")
    q.add_argument("--dry-run", action="store_true")
    q.add_argument("--skip-long", action="store_true")
    q.add_argument("--kind", choices=jobs_mod.KINDS,
                   help="submit only this kind of job: correctness (no timing job), or "
                        "timing (only those whose correctness result is current and lets "
                        "them run; never a correctness job)")
    q.add_argument("--correctness-only", action="store_const", dest="kind",
                   const=jobs_mod.CORRECTNESS, help="the same as --kind correctness")
    q.add_argument("--timing-only", action="store_const", dest="kind",
                   const=jobs_mod.TIMING, help="the same as --kind timing")
    q.add_argument("--estimates", type=Path,
                   help="plan with these estimates (bench submit --estimates): a JSON object "
                        "of job id to seconds, the least each job is planned at")
    q.add_argument("--assume-pass", action="store_true",
                   help="with --dry-run --kind timing: plan every timing job as if its "
                        "correctness job had passed (an estimate of the full timing)")
    from .cli import _packing_options

    _packing_options(q)
    q.set_defaults(fn=cmd_submit)

    q = ss.add_parser("gather", help="one report per sweep, into reports/sweeps/")
    common(q)
    q.add_argument("--reports", type=Path, default=root / "reports" / "sweeps")
    q.set_defaults(fn=cmd_gather)

    q = ss.add_parser("publish", help="a sweep's rows, into published/sweeps/ (to commit)")
    common(q)
    q.add_argument("--out", type=Path, default=root / "published" / "sweeps")
    q.add_argument("--allow-partial", action="store_true",
                   help="publish what has run (a pilot); the section records that it is partial")
    q.set_defaults(fn=cmd_publish)

    q = ss.add_parser("cost", help="the full sweeps' cost, from the measured results")
    common(q)
    q.set_defaults(fn=cmd_cost)


def _names(args) -> list[str]:
    bad = [n for n in args.names if n not in sweeps.SWEEPS]
    if bad:
        raise SystemExit(f"unknown sweep {', '.join(bad)} (one of {', '.join(sweeps.SWEEPS)})")
    return list(args.names) or list(sweeps.SWEEPS)


def load(args):
    """The selected sweeps' problems and jobs."""
    probs, out = [], []
    names = _names(args)
    if args.jobs_from is not None:
        ids = [ln.strip() for ln in args.jobs_from.read_text(encoding="utf-8").splitlines()]
        ids = [i for i in ids if i and not i.startswith("#")]
        names = sorted({i.split("/", 1)[0] for i in ids})
    for name in names:
        sw = sweeps.SWEEPS[name]
        ps = sweeps.problems(sw, args.root)
        if args.sample:
            ps = sweeps.sample(ps, args.sample)
        _, js = sweeps.jobs(sw, args.root, only=ps)
        probs += ps
        out += js
    if args.jobs_from is not None:
        out = jobs_mod.select_exact(out, ids)
    elif args.match:
        out = jobs_mod.select(out, args.match)
    return probs, out


def cmd_list(args) -> int:
    if args.names_only:
        for name in _names(args):
            print(name)
        return 0
    for name in _names(args):
        sw = sweeps.SWEEPS[name]
        doc = sweeps.load_corpus(args.root, sw.corpus)
        pin = doc.get("built_from") or {}
        print(f"{name}: {sw.title}")
        print(f"  corpus {sw.corpus}: {len(doc['models'])} models "
              f"({len(doc.get('excluded') or [])} excluded), built from "
              f"{pin.get('repo')}@{str(pin.get('commit'))[:12]}")
        print(f"  pair: bngsim vs {sw.pair}; arbiters: {', '.join(sw.arbiters) or 'none'}")
    probs, js = load(args)
    print(f"\n{len(probs)} problems, {len(js)} jobs selected")
    return 0


def cmd_fetch(args) -> int:
    from . import fetch

    probs, _ = load(args)
    seen: dict[tuple[str, str], str] = {}
    failed = []
    for p in probs:
        key = (p.source["sha256"], Path(p.source["path"]).name)
        if key in seen:
            continue
        try:
            fetch.model_file(p.source, args.cache)
            seen[key] = "ok"
        except Exception as exc:  # noqa: BLE001
            failed.append(f"{p.id}: {exc}")
            seen[key] = "failed"
    print(f"{sum(v == 'ok' for v in seen.values())} files cached, {len(failed)} failed")
    for f in failed:
        print(f"  {f}")
    return 1 if failed else 0


def cmd_plan(args) -> int:
    from .results import status

    _, js = load(args)
    fps = _fingerprints(args)
    by_id = {j.id: j for j in js}
    sts = [status(j, args.results, fps, by_id) for j in js]
    if not args.quiet:
        for st in sts:
            extra = f"  {st.outcome}" if st.outcome else ""
            print(f"{st.state:<8} {st.job.id}{extra}")
    counts = Counter(st.state for st in sts)
    todo = [st for st in sts if st.state in ("missing", "stale", "waiting")]
    est = sum(st.job.est_seconds for st in todo)
    print(", ".join(f"{k} {v}" for k, v in sorted(counts.items()))
          + f"; to run: {len(todo)} jobs, roughly {est / 3600:.1f} h serially (planning estimate)")
    return 0


def _deadline(args) -> float | None:
    from .cli import parse_duration, parse_until

    if args.until and args.budget:
        raise SystemExit("give --until or --budget, not both")
    if args.until:
        return parse_until(args.until)
    if args.budget:
        return time.time() + parse_duration(args.budget)
    return None


def cmd_run(args) -> int:
    from .cli import memory_config, print_harness, run_exit_status
    from .runner import RunConfig, run

    _, js = load(args)
    if args.kind == jobs_mod.CORRECTNESS:
        js = [j for j in js if j.kind == jobs_mod.CORRECTNESS]
    elif args.kind == jobs_mod.TIMING:
        # A timing job is judged by its correctness result, which must be current:
        # a correctness job without one is not run here (``slurm.to_run``'s rule).
        from .results import fingerprints_now
        from .slurm import to_run

        from . import attribution
        keep = {j.id for j in to_run(js, args.results, fingerprints_now(),
                                     attribution.beside(args.root), kind=jobs_mod.TIMING)}
        js = [j for j in js if j.id in keep or j.kind == jobs_mod.CORRECTNESS]
    until = _deadline(args)
    cfg = RunConfig(problems_dir=args.root.resolve(), results_dir=args.results.resolve(),
                    cache_dir=args.cache.resolve(), workers=args.workers,
                    timing_workers=args.timing_workers, until=until,
                    margin_seconds=args.margin, limit=args.next, force=args.force,
                    sweeps=True, **memory_config(args))
    if until is not None:
        print(f"deadline {dt.datetime.fromtimestamp(until).isoformat(timespec='seconds')}")
    s = run(js, cfg)
    counts = Counter(s.outcomes.values())
    print("\nran {} jobs: {}".format(len(s.outcomes), ", ".join(
        f"{k} {v}" for k, v in sorted(counts.items())) or "none"))
    if s.deferred:
        print(f"deferred {len(s.deferred)} jobs that would not finish before the deadline")
    if s.cut:
        print(f"stopped {len(s.cut)} jobs at the deadline; they run again next time")
    print_harness(s)
    for jid, why in s.failed.items():
        print(f"  failed {jid}: {why}")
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
    probs, js = load(args)
    if args.assume_pass:
        if not (args.dry_run and args.kind == jobs_mod.TIMING):
            print("bench sweep submit: --assume-pass plans timing only: give it with "
                  "--dry-run --kind timing", file=sys.stderr)
            return 2
        import dataclasses

        # Planning only: each timing job without its requirement, so it packs as missing,
        # with the AMICI compile it will repeat, read from its requirement's record first.
        js = [dataclasses.replace(j, requires=None, requires_outcomes=None)
              for j in slurm.with_amici_recompile(
                  [j for j in js if j.kind == jobs_mod.TIMING], args.results)]
    try:
        estimates = slurm.read_estimates(args.estimates) if args.estimates else None
        peaks = slurm.read_peaks(args.estimates) if args.estimates else None
        sub = slurm.submit(js, probs, cfg, root=Path.cwd(), problems_dir=args.root,
                           results_dir=args.results, cache_dir=args.cache, out_dir=args.out,
                           fingerprints=fingerprints_now(), dry_run=args.dry_run,
                           skip_long=args.skip_long, kind=args.kind, estimates=estimates,
                           spread=args.spread, task_seconds=args.task_seconds,
                           set_aside_seconds=args.set_aside_seconds, peaks=peaks,
                           run_command="sweep run")
    except slurm.SubmitError as exc:
        print(f"bench sweep submit: {exc}", file=sys.stderr)
        return 2
    # What bench submit prints, line for line (tools/sweeps_run.py reads it).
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
              "missing or not current (`bench sweep plan` lists them as waiting)")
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


def _fingerprints(args):
    """This environment's fingerprints, with timing judged against the timing node
    type the Slurm config names (``--slurm-config``, else ./slurm.yaml), where timing
    ran, rather than this node's."""
    from . import slurm
    from .jobs import TIMING
    from .results import fingerprints_now

    fps = fingerprints_now()
    path = getattr(args, "slurm_config", None) or Path.cwd() / "slurm.yaml"
    if Path(path).exists():
        try:
            nt = slurm.load_config(path).node_type
        except slurm.ConfigError:
            nt = None
        if nt:
            fps = {**fps, TIMING: {**fps[TIMING], "node_type": nt}}
    return fps


def cmd_gather(args) -> int:
    from .sweep_report import gather

    out = gather(_names(args), load, args, _fingerprints(args))
    for name, rows in out.items():
        print(f"{name}: {len(rows)} models -> {args.reports / (name + '.csv')}")
    print(f"summary -> {args.reports / 'summary.md'}")
    return 0


def cmd_publish(args) -> int:
    from .sweep_report import PublishError, publish

    rc = 0
    for name in _names(args):
        try:
            print(f"published {name} -> {publish(name, load, args, _fingerprints(args), allow_partial=args.allow_partial)}")
        except PublishError as exc:
            print(exc, file=sys.stderr)
            rc = 1
    return rc


def cmd_cost(args) -> int:
    from .sweep_report import cost

    print(cost(_names(args), args))
    return 0
