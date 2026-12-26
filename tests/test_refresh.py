"""tools/refresh.py: re-scoring a published release after a change that only re-scores
it. What it refreshes, and what stops it, is a pure function of the staleness rows; the
pull-request steps are tested with gh and git faked."""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys

import pytest
from conftest import REPO

if "release_run" not in sys.modules:
    _spec = importlib.util.spec_from_file_location("release_run",
                                                   REPO / "tools" / "release_run.py")
    _rr = importlib.util.module_from_spec(_spec)
    sys.modules["release_run"] = _rr
    _spec.loader.exec_module(_rr)
sys.path.insert(0, str(REPO / "tools"))
import refresh as rf  # noqa: E402

rr = sys.modules["release_run"]
V = "0.21.0"


def row(suite, *reasons, status="OUT OF DATE", version=V):
    return {"suite": suite, "status": status, "reasons": list(reasons),
            "snapshot": f"{suite}/bngsim-{version}-9396728b2e36"}


def test_a_verdict_change_is_refreshed_by_a_rescore():
    stale = [row("ode-net", "verdict changed: all 10 members"),
             row("ode-sbml", "vendored verdict code is now v0.21.1 (abc) (snapshot: v0.21.0 (def))"),
             row("ssa-net", status="CURRENT")]
    assert rf.plan(stale, V) == (["ode-net", "ode-sbml"], [])


def test_any_other_reason_stops_the_refresh_and_is_named():
    stale = [row("ode-net", "verdict changed: all 10 members"),
             row("ode-sbml", "verdict changed: all 10 members",
                 "protocol changed: 2 of 10 members")]
    suites, stops = rf.plan(stale, V)
    assert stops == ["ode-sbml: protocol changed: 2 of 10 members"]


def test_a_snapshot_of_another_release_is_not_refreshed():
    suites, stops = rf.plan([row("ode-net", "verdict changed: x", version="0.20.0")], V)
    assert suites == [] and "not of bngsim 0.21.0" in stops[0]


def test_no_reason_is_not_rescorable():
    assert not rf.rescorable([])
    assert rf.plan([row("ode-net")], V)[1]


def test_rescore_lines_are_counted_by_state():
    out = "\n".join([
        "rescored         ode/a/bngsim-vs-x/auto/correctness  PASS",
        "rescored         ode/b/bngsim-vs-x/auto/correctness  DIFF -> PASS",
        "not-rescorable   ode/c/bngsim-vs-x/auto/correctness  PASS  (bngsim build)",
        "",
        "rescored 2; 0 outcomes changed (dry run: nothing written)"])
    assert rf.rescore_counts(out) == {"rescored": 2, "not-rescorable": 1}


def test_the_release_runs_cost_is_kept(tmp_path, monkeypatch):
    path = tmp_path / "published" / "ode-net" / f"bngsim-{V}-x" / "manifest.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"suite": "ode-net"}))
    cost = {"read": "t", "this_suite": {"node_hours": 0.0}}
    monkeypatch.setattr(rr, "git_show", lambda wt, ref, rel:
                        json.dumps({"suite": "ode-net", "release_run_cost": cost}))
    rf.keep_costs(tmp_path, ["ode-net"], "origin")
    assert json.loads(path.read_text())["release_run_cost"] == cost


def _args(tmp_path):
    return argparse.Namespace(repo=str(tmp_path), remote="origin", home=str(tmp_path / "home"),
                              configs=None, results=None, run=None, here=False, no_fetch=True,
                              no_push=False)


class FakeShell:
    def __init__(self):
        self.calls = []

    def run(self, argv, **kw):
        self.calls.append(argv)
        return rr.Done(0, "", "")


def test_an_open_refresh_merges_on_green(tmp_path, monkeypatch):
    shell = FakeShell()
    monkeypatch.setattr(rr, "SHELL", shell)
    monkeypatch.setattr(rr, "find_pr", lambda b, local=None: {
        "state": "OPEN", "number": 7, "url": "u", "headRefOid": "h"})
    monkeypatch.setattr(rr, "wait_for_checks", lambda n, **k: ("pass", [], "h"))
    monkeypatch.setattr(rr, "git", lambda *a, **k: "")
    assert rf.refresh(_args(tmp_path), V) == 0
    assert ["gh", "pr", "merge", "7", "--repo", rr.PR_REPO, "--merge",
            "--match-head-commit", "h"] in shell.calls


def test_an_open_refresh_still_in_ci_waits_and_a_red_one_is_an_error(tmp_path, monkeypatch):
    monkeypatch.setattr(rr, "SHELL", FakeShell())
    monkeypatch.setattr(rr, "find_pr", lambda b, local=None: {
        "state": "OPEN", "number": 7, "url": "u", "headRefOid": "h"})
    monkeypatch.setattr(rr, "git", lambda *a, **k: "")
    monkeypatch.setattr(rr, "wait_for_checks", lambda n, **k: ("timeout", [], "h"))
    assert rf.refresh(_args(tmp_path), V) == rf.WAITING
    monkeypatch.setattr(rr, "wait_for_checks", lambda n, **k: ("fail", [], "h"))
    with pytest.raises(rr.DriverError, match="CI of the refresh"):
        rf.refresh(_args(tmp_path), V)


def test_a_refresh_closed_by_hand_is_an_error(tmp_path, monkeypatch):
    monkeypatch.setattr(rr, "find_pr", lambda b, local=None: {"state": "CLOSED", "url": "u"})
    monkeypatch.setattr(rr, "git", lambda *a, **k: "")
    with pytest.raises(rr.DriverError, match="closed without being merged"):
        rf.refresh(_args(tmp_path), V)


def test_a_committed_refresh_not_pushed_is_pushed(tmp_path, monkeypatch):
    shell = FakeShell()
    monkeypatch.setattr(rr, "SHELL", shell)
    wt = tmp_path / "home" / rf.branch_name(V)
    wt.mkdir(parents=True)
    (wt / ".refresh-pr.md").write_text("body")
    monkeypatch.setattr(rr, "find_pr", lambda b, local=None: None)
    pushed = []

    def git(repo, *argv, check=True):
        if argv[0] == "rev-list":
            return "1"
        if argv[0] == "push":
            pushed.append(argv)
        return ""
    monkeypatch.setattr(rr, "git", git)
    assert rf.refresh(_args(tmp_path), V) == 0
    assert pushed and any(c[:3] == ["gh", "pr", "create"] and str(wt / ".refresh-pr.md") in c
                          for c in shell.calls)


def test_the_driver_offers_refresh(capsys):
    with pytest.raises(SystemExit):
        rr.main(["--help"])
    assert "refresh" in capsys.readouterr().out


def test_an_earlier_refresh_merged_does_not_swallow_the_next_one(tmp_path, monkeypatch):
    shell = FakeShell()
    monkeypatch.setattr(rr, "SHELL", shell)
    wt = tmp_path / "home" / rf.branch_name(V)
    wt.mkdir(parents=True)
    (wt / ".refresh-pr.md").write_text("body")
    # GitHub keeps listing the last refresh, merged, under the same branch name.
    monkeypatch.setattr(rr, "find_pr", lambda b, local=None: {
        "state": "MERGED", "number": 3, "url": "u", "headRefOid": "old"})
    pushed = []

    def git(repo, *argv, check=True):
        if argv[:2] == ("rev-parse", "HEAD"):
            return "new"
        if argv[0] == "rev-list":
            return "1"
        if argv[0] in ("push", "branch", "worktree"):
            pushed.append(argv)
        return ""
    monkeypatch.setattr(rr, "git", git)
    assert rf.refresh(_args(tmp_path), V) == 0
    assert any(a[0] == "push" for a in pushed)
    assert not any(a[:2] == ("branch", "-D") for a in pushed)
    assert any(c[:3] == ["gh", "pr", "create"] for c in shell.calls)


def test_removing_a_refresh_prunes_a_worktree_deleted_by_hand(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(rr, "git", lambda repo, *argv, check=True: calls.append(argv) or "")
    rf._remove(_args(tmp_path), tmp_path / "gone", "refresh-bngsim-0.21.0")
    assert calls == [("worktree", "prune"), ("branch", "-D", "refresh-bngsim-0.21.0")]


def test_a_driver_without_bionetgen_in_its_cache_is_told_so(tmp_path, monkeypatch):
    args = _args(tmp_path)
    args.here = True  # the node's step
    with pytest.raises(rr.DriverError, match="cache/bionetgen is missing"):
        rf.refresh(args, V)
