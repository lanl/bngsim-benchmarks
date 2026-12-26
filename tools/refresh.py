"""Refresh a published release after a change that only re-scores it.

A release's autopilot ends when its results pull request merges. A change merged after
that (a new verdict version, new vendored verdict code) leaves the published suites
out of date (the staleness workflow opens its issue), though nothing was measured
differently: their stored trajectories only need scoring again. ``tools/release_run.py
refresh VERSION`` does that, one step per call, like the autopilot's ticks:

1. a refresh pull request already open: wait for its CI (``CI_MINUTES`` at most), then
   merge it on green (``--match-head-commit``); a failure, or one closed by hand, is an
   error for a person;
2. a refresh branch committed but not pushed (an interrupted refresh): push it and open
   its pull request;
3. otherwise, on a compute node: ``bench staleness`` in the driver checkout (which must
   be origin/main, clean) says which published suites are out of date and why. When
   every reason is one ``bench rescore`` settles (``SCORING_REASONS``) and every one is
   of VERSION, it re-scores those suites' records in the run's results
   (``<home>/run-bngsim-VERSION/results``, or ``--results``), publishes them into a new
   worktree ``<home>/refresh-bngsim-VERSION`` on main, keeps each manifest's
   ``release_run_cost`` (re-scoring costs the run nothing), regenerates the index and
   ``upstream/PLAN.md``, commits, pushes and opens the pull request. Any other reason
   (a model, a protocol, an engine) needs a re-run, which this does not start: it says
   so, as an error, with the reasons.

The sweeps are not refreshed: they cannot be re-scored (docs/DESIGN.md 6.2), and the
staleness check does not look at them.
"""

from __future__ import annotations

import argparse
import json
import shlex
import tempfile
from pathlib import Path

import autopilot as ap
import release_run as rr

# Reasons (bench.staleness) that bench rescore settles: the verdict version in a job's
# definition and the vendored comparison core (bench.rescore.SCORING_PARTS).
SCORING_REASONS = ("verdict changed:", "vendored verdict code is now ")
# The issue the staleness workflow keeps open while a published suite is out of date.
STALE_TITLE = "Published results are out of date"
CI_MINUTES = 45
REFRESH_MINUTES = 60
WAITING = 10  # the refresh's pull request is waiting for CI


def branch_name(version: str) -> str:
    return f"refresh-bngsim-{version}"


def rescorable(reasons: list[str]) -> bool:
    return bool(reasons) and all(r.startswith(SCORING_REASONS) for r in reasons)


def plan(stale: list[dict], version: str) -> tuple[list[str], list[str]]:
    """From ``bench staleness --json`` rows: the suites a rescore refreshes, and what
    stops the refresh (a reason only a re-run settles, or a snapshot of another
    release), one line each. A refresh goes ahead only with no line of the second."""
    suites, stops = [], []
    for e in stale:
        if e.get("status") != "OUT OF DATE":
            continue
        name, reasons = e["suite"], list(e.get("reasons") or [])
        snap = str(e.get("snapshot") or "")
        if f"/bngsim-{version}-" not in snap:
            stops.append(f"{name}: its snapshot {snap or '(none)'} is not of bngsim {version}")
        elif not rescorable(reasons):
            stops.append(f"{name}: " + "; ".join(r for r in reasons
                                                 if not r.startswith(SCORING_REASONS)))
        else:
            suites.append(name)
    return suites, stops


def stale_issue() -> dict | None:
    """The staleness workflow's open issue, or None; it raises when GitHub cannot say."""
    done = rr.SHELL.run(["gh", "issue", "list", "--repo", rr.PR_REPO, "--state", "open",
                         "--limit", "200", "--json", "number,title,url,updatedAt"],
                        env=rr.clean_env(), check=False)
    if done.returncode != 0:
        raise rr.DriverError(f"gh issue list failed ({done.returncode}): "
                             f"{(done.err or done.out).strip()[-300:]}")
    issues = [i for i in json.loads(done.out or "[]") if i.get("title") == STALE_TITLE]
    return issues[0] if issues else None


def _bench(repo: Path, *argv: str, check: bool = True) -> rr.Done:
    return rr.SHELL.run([*shlex.split(rr.DEFAULT_BENCH), *argv], cwd=repo, env=rr.clean_env(),
                        check=check)


def rescore_counts(out: str) -> dict[str, int]:
    """bench rescore's lines, counted by state (its first word): rescored, current,
    missing, not-rescorable, no-trajectories."""
    counts: dict[str, int] = {}
    for ln in out.splitlines():
        word = ln.split(" ", 1)[0]
        if word in ("rescored", "current", "missing", "not-rescorable", "no-trajectories") \
                and len(ln.split()) > 1 and "/" in ln:
            counts[word] = counts.get(word, 0) + 1
    return counts


def keep_costs(wt: Path, suites: list[str], remote: str) -> None:
    """Put back each re-published manifest's ``release_run_cost`` (bench publish writes
    none; the release driver adds it from sacct): re-scoring changes no cost."""
    for suite in suites:
        for path in sorted((wt / "published" / suite).glob("bngsim-*/manifest.json")):
            rel = str(path.relative_to(wt))
            old = rr.git_show(wt, f"{remote}/main", rel)
            if not old:
                continue
            cost = json.loads(old).get("release_run_cost")
            data = json.loads(path.read_text(encoding="utf-8"))
            if cost and data.get("release_run_cost") is None:
                data["release_run_cost"] = cost
                path.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")


def pr_body(version: str, suites: list[str], counts: dict[str, int], issue: dict | None) -> str:
    changed = counts.get("rescored", 0)
    return "\n".join([
        f"The published bngsim {version} results of {', '.join(suites)} were out of date "
        "for a reason a re-score settles (a new verdict version or vendored verdict code). "
        "`tools/release_run.py refresh` re-scored their stored trajectories with `bench "
        "rescore` (nothing was simulated again) and published them again.",
        "",
        f"- Records re-scored: {changed}. Each keeps its old key and outcome in its "
        "`rescored` history; `outcome` is the new verdict's.",
        "- Same snapshots and build. Each manifest keeps the release run's cost.",
        "- The sweeps are not refreshed (they cannot be re-scored; docs/DESIGN.md 6.2).",
        "",
        *([f"Closes #{issue['number']}."] if issue else []), ""])


def _refresh_pr(args: argparse.Namespace, version: str, wt: Path) -> int | None:
    """Steps 1 and 2: the refresh's pull request, if it has one; None when there is
    none and nothing is waiting to be pushed."""
    branch = branch_name(version)
    local = ap._head(wt)
    pr = rr.find_pr(branch, local)
    if pr is not None and pr.get("state") == "MERGED" and pr.get("headRefOid") != local:
        # An earlier refresh of this release, merged: not this one's. (find_pr keeps
        # every merged pull request under the branch name.)
        pr = None
    if pr is not None and pr.get("state") == "OPEN":
        ci, _, head = rr.wait_for_checks(pr["number"], timeout=CI_MINUTES * 60.0,
                                         poll=ap.CI_LOOK_POLL)
        if ci == "pass":
            rr.SHELL.run(["gh", "pr", "merge", str(pr["number"]), "--repo", rr.PR_REPO,
                          "--merge", "--match-head-commit", str(head)], env=rr.clean_env())
            rr.say(f"merged {pr['url']} (CI passed at {str(head)[:12]})")
            _remove(args, wt, branch)
            return 0
        if ci in ("fail", "skipped"):
            raise rr.DriverError(f"CI of the refresh pull request {pr['url']}: {ci}")
        rr.say(f"waiting for CI of {pr['url']} ({ci})")
        return WAITING
    if pr is not None and pr.get("state") == "CLOSED":
        raise rr.DriverError(f"the refresh pull request {pr['url']} was closed without being "
                             f"merged: remove {wt} and its branch to refresh again")
    if wt.exists():
        ahead = rr.git(wt, "rev-list", "--count", f"{args.remote}/main..HEAD", check=False)
        if pr is None and ahead not in ("", "0"):
            if getattr(args, "no_push", False):
                rr.say(f"{wt} holds a refresh not pushed (--no-push): look at it, then "
                       "refresh again without --no-push")
                return 0
            body = wt / ".refresh-pr.md"
            rr.git(wt, "push", "--quiet", "-u", args.remote, f"HEAD:refs/heads/{branch}")
            rr.SHELL.run(["gh", "pr", "create", "--repo", rr.PR_REPO, "--base", "main",
                          "--head", branch, "--title",
                          f"Re-score the published bngsim {version} results",
                          *(["--body-file", str(body)] if body.is_file() else
                            ["--body", pr_body(version, [], {}, None)])],
                          env=rr.clean_env())
            rr.say(f"pushed {branch} and opened its pull request")
            return 0
        _remove(args, wt, branch)  # merged, or nothing committed: start again
    return None


def _remove(args: argparse.Namespace, wt: Path, branch: str) -> None:
    """The worktree and its local branch, gone; also when a person deleted the directory
    by hand (git still holds the worktree until it is pruned, and keeps the branch)."""
    repo = Path(args.repo).resolve()
    if wt.exists():
        rr.git(repo, "worktree", "remove", "--force", str(wt), check=False)
    rr.git(repo, "worktree", "prune", check=False)
    rr.git(repo, "branch", "-D", branch, check=False)


def refresh(args: argparse.Namespace, version: str) -> int:
    home = rr.runs_home(args)
    wt = home / branch_name(version)
    repo = Path(args.repo).resolve()
    if not args.here:
        if not args.no_fetch:
            rr.git(repo, "fetch", "--quiet", args.remote)
        done = _refresh_pr(args, version, wt)
        if done is not None:
            return done
        if not rr.in_allocation():
            cfg = rr.load_yaml(rr.configs_in(Path(args.configs or repo).resolve())[
                rr.CORRECTNESS_CONFIG])
            return rr.reexec_on_node(args, cfg, REFRESH_MINUTES)
    # The fingerprint reads BioNetGen's identity from BNGPATH, which pixi.toml puts under
    # the checkout's own .cache: without it every record reads stale for BioNetGen.
    if not (repo / ".cache" / "bionetgen").is_dir():
        raise rr.DriverError(f"{repo}/.cache/bionetgen is missing: link the checkout's .cache "
                             "to one that has it (docs/release_run.md, the watch)")
    head = rr.git(repo, "rev-parse", "HEAD")
    main = rr.git(repo, "rev-parse", f"{args.remote}/main")
    if head != main or rr.git(repo, "status", "--porcelain", "--untracked-files=no"):
        raise rr.DriverError(f"{repo} must be {args.remote}/main ({main[:12]}) and clean to "
                             f"refresh with main's code; it is at {head[:12]}")
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "staleness.json"
        done = _bench(repo, "staleness", "--offline", "--json", str(out), check=False)
        if done.returncode not in (0, 1) or not out.is_file():
            raise rr.DriverError(f"bench staleness failed ({done.returncode}): "
                                 f"{(done.err or done.out).strip()[-300:]}")
        stale = json.loads(out.read_text(encoding="utf-8"))
    suites, stops = plan(stale, version)
    if stops:
        raise rr.DriverError("out of date for a reason a re-score does not settle (a run "
                             "must measure it again): " + " | ".join(stops))
    if not suites:
        rr.say(f"every published suite of bngsim {version} is current: nothing to refresh")
        return 0
    results = Path(args.results).resolve() if args.results else \
        rr.run_path(args, version) / "results"
    if not results.is_dir():
        raise rr.DriverError(f"no results at {results}: name the run's with --results")
    common = ["--results", str(results)]
    # --verbose lists the records already current too: re-scored by hand, or by a
    # collect, they still need publishing.
    dry = _bench(repo, "rescore", *common, *suites, "--dry-run", "--verbose").out
    counts = rescore_counts(dry)
    bad = {k: n for k, n in counts.items() if k in ("missing", "not-rescorable",
                                                     "no-trajectories")}
    if bad or not (counts.get("rescored") or counts.get("current")):
        raise rr.DriverError(f"bench rescore --dry-run of {', '.join(suites)}: "
                             f"{bad or 'no records'} ({results})")
    _bench(repo, "rescore", *common, *suites)
    _remove(args, wt, branch_name(version))  # a branch left by hand would stop -b
    rr.git(repo, "worktree", "add", "--quiet", "-b", branch_name(version), str(wt),
           f"{args.remote}/main")
    for suite in suites:
        _bench(repo, "publish", suite, *common, "--out", str(wt / "published"))
    keep_costs(wt, suites, args.remote)
    # In the driver checkout's environment (a pixi run in the new worktree would install
    # one of its own); the script writes the PLAN.md of the checkout it is in.
    rr.SHELL.run([*shlex.split(rr.DEFAULT_PYTHON), str(wt / "tools" / "upstream_kits.py"),
                  "plan"], cwd=repo, env=rr.clean_env())
    rr.git(wt, "add", "-A", "published", "upstream")
    rr.git(wt, "commit", "--quiet", "-m",
           f"Re-score the published bngsim {version} results: {', '.join(suites)}")
    issue = None
    try:
        issue = stale_issue()
    except rr.DriverError as exc:
        rr.say(f"the staleness issue could not be read: {exc}")
    (wt / ".refresh-pr.md").write_text(pr_body(version, suites, counts, issue), encoding="utf-8")
    rr.say(f"re-scored {counts.get('rescored', 0)} records of {', '.join(suites)} "
           f"({counts.get('current', 0)} were current already) and committed them in {wt}")
    if args.no_push:
        rr.say("not pushed (--no-push): the next refresh pushes it and opens the pull request")
        return 0
    return _refresh_pr(args, version, wt) or 0


def cmd_refresh(args: argparse.Namespace) -> int:
    return refresh(args, rr._version(args.version))


def add_parsers(sub, common) -> None:
    p = sub.add_parser("refresh", help="re-score a published release's out-of-date suites "
                                       "and publish them (one step per call)")
    common(p, configs=True)
    p.add_argument("version")
    p.add_argument("--results", help="the run's results (default: "
                                     "<home>/run-bngsim-VERSION/results)")
    p.add_argument("--run", help="the run worktree (default: <home>/run-bngsim-VERSION)")
    p.add_argument("--no-push", action="store_true",
                   help="commit the refresh but do not push it or open its pull request")
    p.add_argument("--here", action="store_true", help=argparse.SUPPRESS)
    p.set_defaults(fn=cmd_refresh)
