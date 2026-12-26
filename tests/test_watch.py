"""tools/watch.py: the standing watch that notices a bngsim release and starts its
autopilot. The decision is a pure function of what the watch sees, so each case is a
test here; the look and the job script are tested without Slurm or the network."""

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
import autopilot as ap  # noqa: E402
import watch as w  # noqa: E402

rr = sys.modules["release_run"]


@pytest.fixture(autouse=True)
def _no_sync(monkeypatch, request):
    """The look's checkout sync is tested on a real repository below; elsewhere, off."""
    if "sync" not in request.node.name:
        monkeypatch.setattr(w, "sync_checkout", lambda args, dry_run=False: None)


def look(code, version=None, autopilot=w.NONE, behind=(), lines=("a line",)):
    return w.Look(code, version, list(lines), list(behind), autopilot)


def test_a_release_on_pypi_starts_its_autopilot():
    a = w.decide(look(rr.RELEASE_WAITING, "0.22.0"))
    assert (a.kind, a.version) == (w.START, "0.22.0") and "on PyPI" in a.text


def test_a_pinned_release_nothing_measured_starts_its_autopilot():
    a = w.decide(look(rr.RUN_WAITING, "0.22.0"))
    assert (a.kind, a.version) == (w.START, "0.22.0") and "pinned on main" in a.text


def test_an_autopilot_already_ticking_is_left_to_tick():
    assert w.decide(look(rr.RELEASE_WAITING, "0.22.0", w.QUEUED)).kind == w.QUIET


def test_an_autopilot_stopped_by_hand_is_not_started_again_but_mailed_once():
    a = w.decide(look(rr.RELEASE_WAITING, "0.22.0", w.STOPPED))
    assert a.kind == w.NOTE and "stopped by hand" in a.text and a.key == "stopped 0.22.0"


def test_a_done_autopilot_with_a_release_still_waiting_is_a_persons():
    a = w.decide(look(rr.RUN_WAITING, "0.22.0", w.DONE))
    assert a.kind == w.NOTE and a.key == "done 0.22.0"


def test_nothing_waiting_is_quiet_and_engines_behind_are_mailed_once_per_release():
    assert w.decide(look(rr.NOTHING_TO_DO, lines=["nothing to do: x"])).text == "nothing to do: x"
    a = w.engines_note(look(rr.NOTHING_TO_DO, behind=["copasi 4.45", "antimony 3.1"]))
    b = w.engines_note(look(rr.NOTHING_TO_DO, behind=["antimony 3.1", "copasi 4.45"]))
    assert a.kind == w.NOTE and a.key == b.key == "engines antimony 3.1, copasi 4.45"
    # The next release of the same engine is news again.
    assert w.engines_note(look(rr.NOTHING_TO_DO, behind=["antimony 3.2", "copasi 4.45"])).key != a.key


def test_one_release_at_a_time_and_the_one_waiting_is_said_once():
    a = w.decide(w.Look(rr.RELEASE_WAITING, "0.23.0", [], [], w.NONE, other_autopilot="0.22.0"))
    assert a.kind == w.NOTE and "0.22.0" in a.text and a.key == "waits 0.23.0 for 0.22.0"


def test_a_bump_or_run_made_by_hand_is_not_taken_over():
    a = w.decide(w.Look(rr.RUN_WAITING, "0.22.0", [], [], w.NONE,
                        by_hand="<home>/run-bngsim-0.22.0"))
    assert a.kind == w.NOTE and "by hand" in a.text and a.key == "by hand 0.22.0"


def test_engines_are_noted_beside_the_bngsim_action_not_instead_of_it():
    assert w.engines_note(look(rr.NOTHING_TO_DO)) is None
    b = w.engines_note(look(rr.RELEASE_WAITING, "0.22.0", behind=["copasi 4.45"]))
    assert b.key == "engines copasi 4.45"
    assert w.decide(look(rr.RELEASE_WAITING, "0.22.0", behind=["copasi 4.45"])).kind == w.START


def stale_look(**kw):
    return w.Look(rr.NOTHING_TO_DO, None, ["nothing to do"], [], w.NONE,
                  **{"pin": "0.21.0", "stale": True, **kw})


def test_out_of_date_results_of_the_shown_release_are_refreshed():
    a = w.decide(stale_look())
    assert (a.kind, a.version) == (w.REFRESH, "0.21.0")
    for state in (w.NONE, w.DONE, w.STOPPED):
        assert w.decide(stale_look(pin_autopilot=state)).kind == w.REFRESH


def test_no_refresh_while_the_releases_autopilot_ticks_or_when_current():
    assert w.decide(stale_look(pin_autopilot=w.QUEUED)).kind == w.QUIET
    assert w.decide(stale_look(stale=False)).kind == w.QUIET


def test_a_waiting_release_comes_before_a_refresh():
    a = w.decide(w.Look(rr.RELEASE_WAITING, "0.22.0", [], [], w.NONE, pin="0.21.0", stale=True))
    assert (a.kind, a.version) == (w.START, "0.22.0")


def test_a_check_that_cannot_tell_is_mailed_not_acted_on():
    a = w.decide(look(rr.ERROR, lines=["no network"]))
    assert a.kind == w.NOTE and "no network" in a.text and a.version is None


def test_every_action_is_one_line():
    for lk in (look(rr.RELEASE_WAITING, "1.0.0"), look(rr.ERROR), look(rr.NOTHING_TO_DO)):
        assert "\n" not in w.decide(lk).line()


def _git_show(files):
    return lambda repo, ref, path: files.get(path)


def _args(tmp_path, **kw):
    return argparse.Namespace(repo=str(tmp_path), remote="origin", home=str(tmp_path / "home"),
                              configs=None, mail_user="me@example.org", no_mail=False,
                              dry_run=False, no_fetch=False, **kw)


@pytest.fixture
def main_at(monkeypatch):
    """origin/main pinning ``pin``, with published suites measured at ``measured``."""
    def at(pin, measured=None, skipped=None):
        index = {"suites": [{"suite": "ode-net",
                             "snapshot": f"ode-net/bngsim-{measured}-9396728b2e36"}]
                 } if measured else {}
        files = {"pixi.toml": f'[pypi-dependencies]\nbngsim = "=={pin}"\n',
                 "published/skipped-releases.json": json.dumps(skipped or {}),
                 "published/index.json": json.dumps(index)}
        monkeypatch.setattr(rr, "git", lambda *a, **k: "")
        monkeypatch.setattr(rr, "git_show", _git_show(files))
        monkeypatch.setattr(rr, "engine_pins", lambda *a: {})
        monkeypatch.setattr(rr, "engine_report", lambda pins, fetch: [])
    monkeypatch.setattr(w, "autopilots_ticking", lambda: [])
    monkeypatch.setattr(w.refresh, "stale_issue", lambda: None)
    return at


def test_what_was_made_by_hand_is_told_from_what_an_autopilot_made(tmp_path):
    args = _args(tmp_path)
    home = tmp_path / "home"
    assert w.made_by_hand(args, "0.22.0") is None
    (home / "run-bngsim-0.22.0-r2").mkdir(parents=True)
    assert w.made_by_hand(args, "0.22.0") == "<home>/run-bngsim-0.22.0-r2"
    (home / "bump-bngsim-0.22.0").mkdir()
    assert w.made_by_hand(args, "0.22.0") == "<home>/bump-bngsim-0.22.0"
    (home / "autopilot-bngsim-0.22.0").mkdir()
    (home / "autopilot-bngsim-0.22.0" / "log.jsonl").write_text("{}\n")
    assert w.made_by_hand(args, "0.22.0") is None  # its autopilot's; restart it


def test_the_look_sees_another_releases_autopilot(tmp_path, main_at, monkeypatch):
    main_at("0.22.0", measured="0.21.0")
    monkeypatch.setattr(ap, "queued_ticks", lambda v, **k: [])
    monkeypatch.setattr(w, "autopilots_ticking", lambda: ["0.22.0"])
    got = w.look(_args(tmp_path), releases=["0.22.0", "0.23.0"])
    assert (got.version, got.other_autopilot) == ("0.23.0", "0.22.0")
    assert w.decide(got).kind == w.NOTE
    # A queue that cannot be read starts nothing and mails nothing: the next look sees.
    monkeypatch.setattr(w, "autopilots_ticking", lambda: None)
    got = w.look(_args(tmp_path), releases=["0.22.0", "0.23.0"])
    assert got.other_autopilot is None and w.decide(got).kind == w.QUIET


def test_the_look_finds_the_release_check_would_bump(tmp_path, main_at, monkeypatch):
    main_at("0.21.0", measured="0.21.0", skipped={"0.21.1": "yanked"})
    monkeypatch.setattr(ap, "queued_ticks", lambda v, **k: [])
    got = w.look(_args(tmp_path), releases=["0.20.0", "0.21.0", "0.21.1", "0.22.0"])
    assert (got.code, got.version, got.autopilot) == (rr.RELEASE_WAITING, "0.22.0", w.NONE)
    assert any("0.21.1 is skipped on purpose" in ln for ln in got.lines)
    # Its autopilot's state comes from the queue first, then its directory.
    sd = tmp_path / "home" / "autopilot-bngsim-0.22.0"
    sd.mkdir(parents=True)
    (sd / "DONE").write_text("x")
    assert w.look(_args(tmp_path), releases=["0.22.0"]).autopilot == w.DONE
    (sd / "STOP").write_text("x")
    assert w.look(_args(tmp_path), releases=["0.22.0"]).autopilot == w.STOPPED
    monkeypatch.setattr(ap, "queued_ticks", lambda v, **k: ["123"])
    assert w.look(_args(tmp_path), releases=["0.22.0"]).autopilot == w.QUEUED


def test_a_queue_that_cannot_be_read_counts_as_ticking(tmp_path, main_at, monkeypatch):
    main_at("0.21.0", measured="0.21.0")
    monkeypatch.setattr(ap, "queued_ticks", lambda v, **k: None)
    got = w.look(_args(tmp_path), releases=["0.22.0"])
    assert got.autopilot == w.QUEUED and w.decide(got).kind == w.QUIET


def test_the_look_sees_a_pinned_release_nothing_measured(tmp_path, main_at, monkeypatch):
    main_at("0.22.0", measured="0.21.0")
    monkeypatch.setattr(ap, "queued_ticks", lambda v, **k: [])
    got = w.look(_args(tmp_path), releases=["0.21.0", "0.22.0"])
    assert (got.code, got.version) == (rr.RUN_WAITING, "0.22.0")


def test_the_look_is_quiet_when_main_is_current(tmp_path, main_at):
    main_at("0.21.0", measured="0.21.0")
    got = w.look(_args(tmp_path), releases=["0.21.0"])
    assert (got.code, got.version) == (rr.NOTHING_TO_DO, None)
    assert w.decide(got).kind == w.QUIET


def test_an_engine_lookup_that_fails_does_not_stop_the_look(tmp_path, main_at, monkeypatch):
    main_at("0.21.0", measured="0.21.0")

    def boom(pins, fetch):
        raise RuntimeError("rate limited")
    monkeypatch.setattr(rr, "engine_report", boom)
    got = w.look(_args(tmp_path), releases=["0.21.0"])
    assert got.code == rr.NOTHING_TO_DO and "rate limited" in got.lines[-1]


def test_no_network_is_an_error_look(tmp_path, monkeypatch):
    def fail(*a, **k):
        raise rr.DriverError("fetch failed:\nfatal: unable to access")
    monkeypatch.setattr(rr, "git", fail)
    got = w.look(_args(tmp_path), releases=["0.22.0"])
    a = w.decide(got)
    assert got.code == rr.ERROR and a.kind == w.NOTE and "\n" not in a.line()


def test_no_fetch_is_honoured(tmp_path, main_at, monkeypatch):
    main_at("0.21.0", measured="0.21.0")
    calls = []
    monkeypatch.setattr(rr, "git", lambda *a, **k: calls.append(a) or "")
    args = _args(tmp_path)
    args.no_fetch = True
    w.look(args, releases=["0.21.0"])
    assert calls == []


def test_an_error_is_mailed_again_once_a_look_has_succeeded_in_between(tmp_path, monkeypatch):
    args = _args(tmp_path)
    sd = w.state_dir(args)
    (sd / "mailed.json").write_text(json.dumps({"error: x": "t", "engines a 1": "t"}))
    monkeypatch.setattr(w, "look", lambda a: look(rr.NOTHING_TO_DO))
    w.watch_tick(args)
    assert json.loads((sd / "mailed.json").read_text()) == {"engines a 1": "t"}


def test_a_start_runs_the_autopilot_with_the_watchs_own_settings_and_mails_once(
        tmp_path, monkeypatch):
    monkeypatch.setattr(w, "look", lambda args: look(rr.RELEASE_WAITING, "0.22.0"))
    started, mailed = [], []
    monkeypatch.setattr(ap, "cmd_autopilot", lambda a: started.append(a) or 0)
    monkeypatch.setattr(w, "mail_once", lambda args, key, s, b: mailed.append(key))
    args = _args(tmp_path, configs_dir=None)
    assert w.watch_tick(args) == 0
    (a,) = started
    assert (a.version, a.stop, a.run, a.repo, a.home, a.mail_user) == (
        "0.22.0", False, None, args.repo, args.home, "me@example.org")
    assert mailed == ["started 0.22.0"]
    log = [json.loads(ln) for ln in
           (tmp_path / "home" / "watch" / "log.jsonl").read_text().splitlines()]
    assert [x["kind"] for x in log] == [w.START, "started"]


def test_a_dry_run_says_what_it_would_do_and_does_nothing(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(w, "look", lambda args: look(rr.RELEASE_WAITING, "0.22.0"))
    monkeypatch.setattr(ap, "cmd_autopilot", lambda a: pytest.fail("started"))
    args = _args(tmp_path)
    args.dry_run = True
    assert w.watch_tick(args) == 0
    assert "START: bngsim 0.22.0" in capsys.readouterr().out
    assert not (tmp_path / "home" / "watch" / "log.jsonl").exists()


def test_a_note_is_mailed_once(tmp_path, monkeypatch):
    sent = []
    monkeypatch.setattr(w.shutil, "which", lambda name: "/usr/bin/mail")
    monkeypatch.setattr(w.subprocess, "run", lambda argv, **k: sent.append(argv) or
                        argparse.Namespace(returncode=0))
    args = _args(tmp_path)
    w.mail_once(args, "engines copasi", "s", "b")
    w.mail_once(args, "engines copasi", "s", "b")
    assert len(sent) == 1 and sent[0][-1] == "me@example.org"


def test_a_look_that_errs_is_logged_and_the_chain_goes_on(tmp_path, monkeypatch):
    def boom(args):
        raise RuntimeError("bad")
    monkeypatch.setattr(w, "look", boom)
    monkeypatch.setattr(w, "mail_once", lambda *a: None)
    assert w.cmd_watch_tick(_args(tmp_path)) == w.REPORTED
    assert "RuntimeError: bad" in (tmp_path / "home" / "watch" / "log.jsonl").read_text()


def test_the_watch_job_queues_its_successor_before_it_looks(tmp_path):
    args = _args(tmp_path)
    text = w.watch_script(args, {"account": "acct", "partition": "scaling", "qos": "normal",
                                 "setup": ["export X=1"], "cpus_per_task": 36,
                                 "exclusive": True})
    assert "#SBATCH --partition=scaling" in text and "#SBATCH --account=acct" in text
    assert f"#SBATCH --cpus-per-task={w.WATCH_CPUS}" in text and "--exclusive" not in text
    assert "#SBATCH --no-requeue" in text and "flock -n 9 ||" in text
    assert f"--begin=now+{w.WATCH_MINUTES}minutes" in text
    assert "--dependency=afterany:$SLURM_JOB_ID" in text
    lock, queue, tick = (text.index("flock -n 9"), text.index("next=$(sbatch"),
                         text.index("release_run.py watch-tick"))
    assert lock < queue < tick
    assert "--mail-user me@example.org" in text and "export X=1" in text
    assert 'scancel "$next"' in text  # a STOP written during the look ends the chain
    # A look that never got as far as reporting (no python, bad options) is mailed.
    assert "rc=$?" in text and f"[ $rc -ne 0 ] && [ $rc -ne {w.REPORTED} ] && notify" in text
    assert text.index("rc=$?") > tick
    # PATH is deduplicated after setup, so a chain that never ends does not grow it.
    assert text.index("export X=1") < text.index("PATH=$(printf")
    assert "--remote origin" in text


def test_the_driver_offers_watch_and_watch_tick(capsys):
    with pytest.raises(SystemExit):
        rr.main(["--help"])
    out = capsys.readouterr().out
    assert "watch" in out and "watch-tick" in out


def test_a_start_that_fails_keeps_its_error_mailed_once(tmp_path, monkeypatch):
    args = _args(tmp_path)
    monkeypatch.setattr(w, "look", lambda a: look(rr.RELEASE_WAITING, "0.22.0"))

    def refused(a):
        raise rr.DriverError("sbatch: invalid qos")
    monkeypatch.setattr(ap, "cmd_autopilot", refused)
    sent = []
    monkeypatch.setattr(w.shutil, "which", lambda name: "/usr/bin/mail")
    monkeypatch.setattr(w.subprocess, "run", lambda argv, **k: sent.append(argv) or
                        argparse.Namespace(returncode=0))
    for _ in range(3):
        assert w.cmd_watch_tick(args) == w.REPORTED
    assert len(sent) == 1


def test_the_look_sees_the_staleness_issue_of_the_shown_release(tmp_path, main_at, monkeypatch):
    main_at("0.21.0", measured="0.21.0")
    monkeypatch.setattr(w.refresh, "stale_issue", lambda: {"number": 320})
    monkeypatch.setattr(ap, "queued_ticks", lambda v, **k: [])
    got = w.look(_args(tmp_path), releases=["0.21.0"])
    assert (got.pin, got.stale, got.pin_autopilot) == ("0.21.0", True, w.NONE)
    assert w.decide(got).kind == w.REFRESH
    # Not while any release's autopilot ticks (or the queue cannot be read).
    for ticking in (["0.22.0"], None):
        monkeypatch.setattr(w, "autopilots_ticking", lambda t=ticking: t)
        got = w.look(_args(tmp_path), releases=["0.21.0"])
        assert got.pin_autopilot == w.QUEUED and w.decide(got).kind == w.QUIET
    monkeypatch.setattr(w, "autopilots_ticking", lambda: [])

    def unreadable():
        raise rr.DriverError("gh down")
    monkeypatch.setattr(w.refresh, "stale_issue", unreadable)
    got = w.look(_args(tmp_path), releases=["0.21.0"])
    assert not got.stale and "gh down" in got.lines[-1] and w.decide(got).kind == w.QUIET


def test_a_refresh_that_cannot_go_on_is_mailed_once_for_what_it_says(tmp_path, monkeypatch):
    monkeypatch.setattr(w, "look", lambda args: stale_look())
    runs, mailed = [], []
    monkeypatch.setattr(w.subprocess, "run", lambda argv, **k: runs.append(argv) or
                        argparse.Namespace(returncode=2, stdout="",
                                           stderr="release_run refresh: protocol changed"))
    monkeypatch.setattr(w, "mail_once", lambda args, key, s, b: mailed.append(key))
    assert w.watch_tick(_args(tmp_path)) == 0
    (argv,) = runs
    assert argv[2:4] == ["refresh", "0.21.0"] and "--home" in argv
    assert mailed == ["refresh 0.21.0: release_run refresh: protocol changed"]
    # A refresh waiting for CI (10) or done (0) is not mailed.
    mailed.clear()
    monkeypatch.setattr(w.subprocess, "run", lambda argv, **k:
                        argparse.Namespace(returncode=w.refresh.WAITING, stdout="", stderr=""))
    w.watch_tick(_args(tmp_path))
    assert mailed == []


def _repo_with_remote(tmp_path, monkeypatch):
    # A CI runner has no git identity of its own.
    for var, value in (("GIT_AUTHOR_NAME", "t"), ("GIT_AUTHOR_EMAIL", "t@x"),
                       ("GIT_COMMITTER_NAME", "t"), ("GIT_COMMITTER_EMAIL", "t@x")):
        monkeypatch.setenv(var, value)
    origin, repo = tmp_path / "origin.git", tmp_path / "repo"
    rr.git(tmp_path, "init", "-q", "--bare", "-b", "main", str(origin))
    rr.git(tmp_path, "clone", "-q", str(origin), str(repo))
    (repo / "f").write_text("1\n")
    for argv in (["add", "f"], ["commit", "-q", "-m", "one"], ["push", "-q", "origin", "main"]):
        rr.git(repo, *argv)
    other = tmp_path / "other"
    rr.git(tmp_path, "clone", "-q", str(origin), str(other))
    (other / "f").write_text("2\n")
    for argv in (["commit", "-q", "-am", "two"], ["push", "-q", "origin", "main"]):
        rr.git(other, *argv)
    return repo


def _driver(repo, tmp_path):
    """A linked worktree of ``repo``, detached at its HEAD: the watch's own checkout."""
    drv = tmp_path / "driver"
    rr.git(repo, "worktree", "add", "-q", "--detach", str(drv), "HEAD")
    return drv


def test_the_look_syncs_its_driver_checkout_to_main_only_when_hands_off(tmp_path, monkeypatch):
    repo = _repo_with_remote(tmp_path, monkeypatch)
    drv = _driver(repo, tmp_path)
    args = _args(tmp_path)
    args.repo = str(drv)
    monkeypatch.setattr(w, "autopilots_ticking", lambda: ["0.22.0"])
    assert w.sync_checkout(args) is None and (drv / "f").read_text() == "1\n"  # mid-release
    monkeypatch.setattr(w, "autopilots_ticking", lambda: [])
    (drv / "f").write_text("local\n")
    assert "local changes" in w.sync_checkout(args)
    rr.git(drv, "checkout", "-q", "--", "f")
    rr.git(drv, "checkout", "-q", "-b", "work")
    assert "on work, not main" in w.sync_checkout(args)
    rr.git(drv, "checkout", "-q", "--detach", "HEAD")
    # A dry run says what it would do and moves nothing.
    assert w.sync_checkout(args, dry_run=True) is None and (drv / "f").read_text() == "1\n"
    assert w.sync_checkout(args) is None and (drv / "f").read_text() == "2\n"
    assert w.sync_checkout(args) is None  # current: nothing to do


def test_a_main_checkout_is_never_synced(tmp_path, monkeypatch):
    repo = _repo_with_remote(tmp_path, monkeypatch)
    args = _args(tmp_path)
    args.repo = str(repo)
    monkeypatch.setattr(w, "autopilots_ticking", lambda: [])
    assert "main checkout" in w.sync_checkout(args)
    assert (repo / "f").read_text() == "1\n"
    assert w.sync_checkout(args, dry_run=True) is None


def test_a_checkout_that_cannot_sync_is_mailed_once(tmp_path, monkeypatch):
    monkeypatch.setattr(w, "sync_checkout", lambda args, dry_run=False: "/r is on work, not main")
    monkeypatch.setattr(w, "look", lambda a: look(rr.NOTHING_TO_DO))
    mailed = []
    monkeypatch.setattr(w, "mail_once", lambda args, key, s, b: mailed.append(key))
    w.watch_tick(_args(tmp_path))
    assert mailed == ["checkout /r is on work, not main"]
