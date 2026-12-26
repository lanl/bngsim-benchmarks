"""tools/autopilot.py: the one action a release needs now, from its evidence, and the
self-queueing Slurm job that takes it. The decision is a pure function of the evidence,
so each state of a release is a test here; nothing runs."""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import pytest
from conftest import REPO

if "release_run" not in sys.modules:
    _spec = importlib.util.spec_from_file_location("release_run",
                                                   REPO / "tools" / "release_run.py")
    _rr = importlib.util.module_from_spec(_spec)
    sys.modules["release_run"] = _rr
    _spec.loader.exec_module(_rr)
sys.path.insert(0, str(REPO / "tools"))
import autopilot as ap  # noqa: E402

V = "0.21.0"
CMDS = {name: ap.Step([name]) for name in ("go", "go-sweeps", "collect", "sweeps-collect",
                                           "resume", "sweeps-resume", "publish")}


def decide(**kw):
    e = ap.Evidence(V, **kw)
    return ap.decide(e, report_md=Path("REPORT.md"), sweeps_report=Path("SWEEPS.md"),
                     cmds=CMDS)


def argvs(a):
    return [s.argv for s in a.steps]


def report(open_=(), **kw):
    return {"generated": "2026-12-22T00:00:00Z",
            "suites": {"ode-net": {"open": list(open_), "complete": not open_}}, **kw}


LAUNCHED = dict(pinned=True, launched=True, run_round=1, report_current=True,
                sweeps_launched=True, sweeps_round=1, sweeps_collected=True)


def test_a_new_release_starts_with_go_which_bumps_merges_on_green_and_launches():
    a = decide()
    assert (a.kind, argvs(a)) == (ap.RUN, [["go"]])
    assert "bump" in a.text
    # Once main pins it, go launches.
    assert "launch the run" in decide(pinned=True).text


def test_a_closed_bump_pull_request_needs_a_person():
    a = decide(bump_pr={"state": "CLOSED", "url": "u"})
    assert a.kind == ap.PERSON and "closed" in a.text


def test_running_jobs_are_waited_for():
    assert decide(**{**LAUNCHED, "suites_active": True}).kind == ap.WAIT
    assert decide(**{**LAUNCHED, "sweeps_active": True}).kind == ap.WAIT


def test_ended_jobs_without_a_report_are_collected():
    a = decide(**{**LAUNCHED, "report_current": False, "report": report()})
    assert argvs(a) == [["collect"]]
    a = decide(**{**LAUNCHED, "report": report(), "sweeps_collected": False})
    assert argvs(a) == [["sweeps-collect"]]


def test_unlaunched_sweeps_are_launched_by_go():
    a = decide(**{**LAUNCHED, "sweeps_launched": False, "report": report()})
    assert argvs(a) == [["go-sweeps"]]


def test_jobs_without_a_result_get_another_round_up_to_the_cap():
    rep = report([{"job": "ode/x", "state": "missing", "reason": ""}])
    a = decide(**{**LAUNCHED, "report": rep, "sweeps_open": {"rr-sbml": 3}})
    assert a.kind == ap.RUN and argvs(a) == [["resume"], ["sweeps-resume"]]
    a = decide(**{**LAUNCHED, "run_round": ap.MAX_ROUNDS, "report": rep})
    assert a.kind == ap.PERSON and "rounds" in a.text


def test_blocked_and_withheld_timings_wait_for_a_person_not_another_round():
    rep = report([{"job": "ode/x/timing", "state": "blocked", "reason": "DIFF"}],
                 needs_human=[{"where": "ode-net #1 x (auto)", "diffs": ["S1"]}])
    a = decide(**{**LAUNCHED, "report": rep})
    assert a.kind == ap.PERSON and "disagreement that stands: ode-net #1 x (auto)" in a.text


def test_bngsim_wrong_in_a_core_suite_stops_before_publishing():
    rep = report(bngsim_wrong=[{"where": "ss-net #2 y (auto)", "outcome": "EXCEPTION"}])
    assert decide(**{**LAUNCHED, "report": rep}).kind == ap.PERSON


def test_unreadable_publication_attributions_stop_before_publishing():
    rep = report(attributions_problem="published/attributions.yaml is not readable at abc")
    a = decide(**{**LAUNCHED, "report": rep})
    assert a.kind == ap.PERSON and "the publication's attributions: published/" in a.text


def test_new_reference_failures_and_sweep_findings_do_not_stop_publishing():
    rep = report(new_reference_failures=[{"where": "w", "engine": "copasi"}])
    a = decide(**{**LAUNCHED, "report": rep})
    assert a.kind == ap.RUN and argvs(a) == [["publish"]]


def test_sweeps_still_open_after_the_cap_are_published_without_and_named():
    a = decide(**{**LAUNCHED, "report": report(), "sweeps_round": ap.MAX_ROUNDS,
                  "sweeps_open": {"rr-sbml": 2}})
    assert argvs(a) == [["publish"]] and "rr-sbml" in a.text


def test_the_results_pull_request_is_pushed_then_merged_on_green():
    assert argvs(decide(**{**LAUNCHED, "publish_branch": True})) == [["push-publish", V]]
    pr = {"state": "OPEN", "url": "u", "number": 7}
    assert decide(publish_pr=pr, publish_ci=None).kind == ap.WAIT
    assert decide(publish_pr=pr, publish_ci="timeout").kind == ap.WAIT
    assert decide(publish_pr=pr, publish_ci="fail").kind == ap.PERSON
    a = decide(publish_pr=pr, publish_ci="pass", publish_head="abc123")
    assert a.kind == ap.RUN
    assert argvs(a)[0][:4] == ["gh", "pr", "merge", "7"] and argvs(a)[0][-1] == "abc123"
    assert decide(publish_pr={**pr, "state": "MERGED"}).kind == ap.DONE


def test_a_results_pull_request_that_leaves_something_out_waits_for_a_person():
    """0.21.0's results were merged without the discontinuity set, whose publish had
    failed: the pages show only the shown release, so the set dropped off them."""
    body = "\n".join([
        "bench publish on the results of the bngsim 0.21.0 release run (commit", "", "- ode-net",
        "", ap.rr.LEFT_OUT_HEAD,
        "- discontinuity: RuntimeError: the run is incomplete",
        "- parameter sharding: no snapshot", "",
        "bench sweep publish on the results", "", "- rr-sbml: 992 models", "",
        ap.rr.LEFT_OUT_HEAD, "- copasi-sbml: 3 of 992 jobs without a current result"])
    assert ap.left_out(body) == ["discontinuity", "parameter sharding", "copasi-sbml"]
    assert ap.left_out("- ode-net\n- rr-sbml: 992 models\n") == []
    pr = {"state": "OPEN", "url": "u", "number": 7}
    left = ["discontinuity"]
    a = decide(publish_pr=pr, publish_ci="pass", publish_head="abc", publish_left_out=left)
    assert a.kind == ap.PERSON and "leaves out discontinuity" in a.text
    assert "merge it by hand" in a.text
    # CI still decides first, and a person's merge ends it.
    assert decide(publish_pr=pr, publish_ci=None, publish_left_out=left).kind == ap.WAIT
    assert decide(publish_pr=pr, publish_ci="fail", publish_left_out=left).kind == ap.PERSON
    assert decide(publish_pr={**pr, "state": "MERGED"}, publish_left_out=left).kind == ap.DONE


def test_the_body_is_read_from_github_else_from_the_file_publish_wrote(tmp_path, monkeypatch):
    local = tmp_path / "PUBLISH-PR.md"
    local.write_text(f"{ap.rr.LEFT_OUT_HEAD}\n- discontinuity: crashed\n")

    class Gh:
        def __init__(self, done):
            self.done = done

        def run(self, argv, **kw):
            assert argv[:3] == ["gh", "pr", "view"]
            return self.done

    # A person published it and took its line out: GitHub's body says so.
    monkeypatch.setattr(ap.rr, "SHELL", Gh(ap.rr.Done(0, json.dumps({"body": "- ode-net\r\n"}))))
    assert ap.left_out(ap._pr_body(7, local)) == []
    for done in (ap.rr.Done(1, "", "HTTP 502"), ap.rr.Done(0, "not json")):
        monkeypatch.setattr(ap.rr, "SHELL", Gh(done))
        assert ap.left_out(ap._pr_body(7, local)) == ["discontinuity"]
    assert ap._pr_body(7, tmp_path / "missing.md") == ""


def test_every_action_is_one_line_with_its_exit_code():
    for a in (decide(), decide(**{**LAUNCHED, "suites_active": True}),
              decide(bump_pr={"state": "CLOSED", "url": "u"}),
              decide(publish_pr={"state": "MERGED", "url": "u"})):
        assert "\n" not in a.line() and a.line().startswith(f"{a.kind}: ")
    assert ap.EXIT == {"RUN": 0, "WAIT": 10, "PERSON": 20, "DONE": 30}


def test_the_tick_job_queues_its_successor_before_it_ticks(tmp_path):
    args = argparse.Namespace(repo=str(tmp_path), home=str(tmp_path / "home"), configs=None,
                              mail_user="me@example.org", no_mail=False)
    text = ap.tick_script(args, V, {"account": "acct", "partition": "scaling",
                                    "qos": "normal", "setup": ["export X=1"],
                                    "cpus_per_task": 36, "exclusive": True})
    assert "#SBATCH --partition=scaling" in text and "#SBATCH --account=acct" in text
    # The tick stays small: the heavy steps place themselves on nodes of their own.
    assert f"#SBATCH --cpus-per-task={ap.TICK_CPUS}" in text and "--exclusive" not in text
    # Never requeued (a requeued tick would queue a second successor), one at a time
    # (a second chain's tick takes no lock and ends), and a successor that cannot be
    # queued is retried, then mailed.
    assert "#SBATCH --no-requeue" in text and "flock -n 9 ||" in text
    assert "for try in 1 2 3" in text and "could not queue the next tick" in text
    lines = text.splitlines()
    queue = next(i for i, ln in enumerate(lines) if "next=$(sbatch" in ln)
    tick = next(i for i, ln in enumerate(lines) if "release_run.py tick" in ln)
    # Queued first, to start after this job ends whatever becomes of it, so a tick that
    # is killed does not end the chain.
    assert queue < tick and "--dependency=afterany:$SLURM_JOB_ID" in lines[queue]
    # DONE (30) or a STOP file cancels the successor; PERSON (20) looks again later.
    assert f"$rc -eq {ap.EXIT['DONE']}" in text and 'scancel "$next"' in text
    assert f"StartTime=now+{ap.PERSON_TICK_MINUTES}minutes" in text
    assert "--mail-user me@example.org" in text
    lock, tick = text.index("flock -n 9"), text.index("release_run.py tick")
    assert lock < text.index("next=$(sbatch") < tick


def test_the_driver_offers_next_tick_and_autopilot(capsys):
    rr = sys.modules["release_run"]
    with pytest.raises(SystemExit):
        rr.main(["--help"])
    out = capsys.readouterr().out
    for name in ("next", "tick", "autopilot"):
        assert name in out


def test_a_closed_results_pull_request_is_not_published_again():
    a = decide(**{**LAUNCHED, "publish_pr": {"state": "CLOSED", "url": "u"},
                  "publish_branch": True})
    assert a.kind == ap.PERSON and "closed" in a.text


def test_a_run_go_would_not_launch_is_a_persons():
    assert decide(run_given=True).kind == ap.PERSON
    assert decide(run_exists=True, run_dry=True).kind == ap.PERSON
    # A launch that keeps submitting nothing is not retried forever.
    assert decide(run_exists=True, run_round=1).kind == ap.RUN
    assert decide(run_exists=True, run_round=ap.MAX_ROUNDS).kind == ap.PERSON


def test_units_that_fit_no_allocation_are_not_resumed_and_do_not_stop_publishing():
    rep = report([{"job": "ode/x", "state": "missing", "reason": ""}],
                 cannot_fit=[{"role": "timing", "round": 1, "units": [["ode/x"]],
                              "why": "longer than one allocation"}])
    a = decide(**{**LAUNCHED, "report": rep})
    assert argvs(a) == [["publish"]]
    # Another round's entry does not exempt this round's job.
    rep["cannot_fit"][0]["round"] = 0
    assert argvs(decide(**{**LAUNCHED, "report": rep})) == [["resume"]]


def test_sweeps_not_judged_yet_are_waited_for_not_published_without():
    a = decide(**{**LAUNCHED, "report": report(), "sweeps_open": None})
    assert a.kind == ap.WAIT


def test_a_mail_that_could_not_be_sent_is_tried_again(tmp_path, monkeypatch):
    args = argparse.Namespace(repo=str(tmp_path), home=str(tmp_path / "home"),
                              mail_user="me@example.org", no_mail=False)
    sent = []
    monkeypatch.setattr(ap, "mail", lambda *a, **k: bool(sent.append(a)) and False)
    ap.mail_once(args, V, "k", "s", "b")
    assert not (ap.state_dir(args, V) / "mailed.json").exists()
    monkeypatch.setattr(ap, "mail", lambda *a, **k: True)
    ap.mail_once(args, V, "k", "s", "b")
    ap.mail_once(args, V, "k", "s", "b")
    assert "k" in (ap.state_dir(args, V) / "mailed.json").read_text()


def test_a_tick_that_errs_reports_and_keeps_the_chain(tmp_path, monkeypatch):
    args = argparse.Namespace(repo=str(tmp_path), home=str(tmp_path / "home"), version=V,
                              mail_user="me@example.org", no_mail=True)
    def boom(*a, **k):
        raise sys.modules["release_run"].DriverError("gh: not logged in")
    monkeypatch.setattr(ap, "next_action", boom)
    assert ap.cmd_tick(args) == ap.EXIT["PERSON"]
    assert "gh: not logged in" in (ap.state_dir(args, V) / "log.jsonl").read_text()


def test_a_reference_engine_behind_holds_the_release_before_its_launch():
    a = decide(engines_behind=["BioNetGen (with NFsim) 2.9.7"])
    assert a.kind == ap.PERSON and "BioNetGen (with NFsim) 2.9.7" in a.text
    assert ap.ENGINES_OK in a.text
    # Also once main pins it, until the launch; a person may say to run on the pins.
    assert decide(pinned=True, engines_behind=["x 2"]).kind == ap.PERSON
    a = decide(engines_behind=["x 2"], engines_ok=True)
    assert (a.kind, argvs(a)) == (ap.RUN, [["go"]])
    # A launched run is not held: the engines it measured are in its results.
    assert decide(**LAUNCHED, engines_behind=["x 2"]).kind != ap.PERSON


def test_an_engine_lookup_that_fails_is_not_known(monkeypatch, tmp_path):
    rr = ap.rr  # the module the autopilot calls (another test may have loaded its own)
    monkeypatch.setattr(rr, "git_show", lambda *a: "")

    def boom(pins, fetch=None):
        raise RuntimeError("rate limited")
    monkeypatch.setattr(rr, "engine_pins", lambda *a: {})
    monkeypatch.setattr(rr, "engine_report", boom)
    assert ap.engines_behind(tmp_path, "origin/main") is None
    rows = [{"engine": "BioNetGen (with NFsim)", "latest": "2.9.7", "behind": True},
            {"engine": "libRoadRunner", "latest": "2.11.0", "behind": False}]
    monkeypatch.setattr(rr, "engine_report", lambda pins, fetch=None: rows)
    assert ap.engines_behind(tmp_path, "origin/main") == ["BioNetGen (with NFsim) 2.9.7"]
    # One engine not looked up: not known, so not current.
    rows[1] = {**rows[1], "behind": False, "error": "PyPI timed out"}
    assert ap.engines_behind(tmp_path, "origin/main") is None


def test_engines_not_known_wait_rather_than_launch():
    a = decide(engines_behind=None)
    assert a.kind == ap.WAIT and "could not be compared" in a.text
    assert decide(engines_behind=None, engines_ok=True).kind == ap.RUN
    # A run made at the old pins and never launched: the hold says to remove it.
    a = decide(engines_behind=["x 2"], run_exists=True)
    assert a.kind == ap.PERSON and "remove <home>/run-bngsim-" in a.text
