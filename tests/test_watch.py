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


def test_nothing_waiting_is_quiet_and_engines_behind_are_mailed_once_per_set():
    assert w.decide(look(rr.NOTHING_TO_DO, lines=["nothing to do: x"])).text == "nothing to do: x"
    a = w.decide(look(rr.NOTHING_TO_DO, behind=["copasi", "antimony"]))
    b = w.decide(look(rr.NOTHING_TO_DO, behind=["antimony", "copasi"]))
    assert a.kind == w.NOTE and a.key == b.key == "engines antimony, copasi"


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
                              dry_run=False, **kw)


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
    return at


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
        raise rr.DriverError("fetch failed")
    monkeypatch.setattr(rr, "git", fail)
    got = w.look(_args(tmp_path), releases=["0.22.0"])
    assert got.code == rr.ERROR and w.decide(got).kind == w.NOTE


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
    assert w.cmd_watch_tick(_args(tmp_path)) == 1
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


def test_the_driver_offers_watch_and_watch_tick(capsys):
    with pytest.raises(SystemExit):
        rr.main(["--help"])
    out = capsys.readouterr().out
    assert "watch" in out and "watch-tick" in out
