"""The discontinuity standards set: the vendored suite is bngsim's, byte for
byte; the points are the ones the set promises; each run is classed as its
record says; and a slice runs on both engines."""

from __future__ import annotations

import json
import re
import time
import types
import urllib.request
from pathlib import Path

import pytest
import yaml

from bench import discontinuity as D
from bench.discontinuity.specs import N_CASES
from bench.fetch import sha256_file

STANDARDS = Path(__file__).resolve().parents[1] / "problems" / "standards"

# ── The vendored suite ──────────────────────────────────────────────────────


def test_record_names_the_release_and_a_full_commit():
    rec = D.suite_record()
    assert re.fullmatch(r"[0-9a-f]{40}", rec["commit"])
    assert rec["upstream"] == "lanl/bngsim"
    assert rec["path"] == "parity_checks/discontinuity"
    assert re.fullmatch(r"v\d+\.\d+\.\d+", rec["ref"])  # a release, never a branch


def test_every_vendored_file_matches_its_recorded_sha256():
    rec = D.suite_record()
    on_disk = sorted(str(p.relative_to(D.SUITE)) for p in D.SUITE.rglob("*")
                     if p.is_file() and p.name != "VENDOR.json" and "__pycache__" not in p.parts)
    assert on_disk == sorted(rec["files"]), "a file was added to or removed from the copy"
    for name, want in rec["files"].items():
        assert sha256_file(D.SUITE / name) == want, f"discontinuity/{name} was edited"


@pytest.mark.network
def test_vendored_files_match_upstream_at_the_recorded_commit():
    rec = D.suite_record()
    for name in rec["files"]:
        url = (f"https://raw.githubusercontent.com/{rec['upstream']}/{rec['commit']}/"
               f"{rec['path']}/{name}")
        req = urllib.request.Request(url, headers={"User-Agent": "bngsim-benchmarks"})
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read()
        assert (D.SUITE / name).read_bytes() == body, f"{name} differs from {url}"


# ── The points ──────────────────────────────────────────────────────────────


def test_the_set_holds_every_case_and_its_ode_time_courses():
    cases = D.cases()
    assert len(cases) == N_CASES
    assert len({c.name for c in cases}) == len(cases)
    # The committed specs say how many points each case has: a suite re-vendored
    # without them (tools/build_discontinuity_specs.py) fails here.
    promised = {}
    for path in STANDARDS.glob("discontinuity_*.yaml"):
        spec = yaml.safe_load(path.read_text(encoding="utf-8"))
        promised[spec["protocol"]["discontinuity"]["case"]] = spec["size"]["points"]
    assert {c.name: len(D.points(c)) for c in cases} == promised
    assert sum(promised.values()) > 15000
    for c in cases:
        for p in D.points(c):
            assert p.engine == "ode"
            assert type(p.grid).__name__ != "SteadyState"


def test_the_points_keep_what_the_suite_leaves_out():
    """The suite's nightly drops the points whose outcome turns on the step
    sequence; the set keeps them, and their rows say why the suite drops them."""
    kept = 0
    for c in D.cases():
        keys = {c.key(p) for p in D.points(c)}
        for key in c.exclude:
            kept += key in keys
    assert kept > 0


def test_a_slice_is_drawn_from_the_cases_points():
    for c in D.cases():
        keys = {c.key(p) for p in D.points(c)}
        assert all(c.key(p) in keys for p in D.slice_points(c))


def test_select_by_name_family_and_shard():
    assert [c.name for c in D.select("step_state")] == ["step_state"]
    assert [c.name for c in D.select("many_switches_30")] == ["many_switches_30"]
    names = {c.name for c in D.select("slide_*,step_state")}
    assert "step_state" in names and "slide_species" in names
    assert all(n == "step_state" or n.startswith("slide_") for n in names)
    with pytest.raises(ValueError, match="no_such_case"):
        D.select("step_state,no_such_case")
    assert {c.family for c in D.select(family="slide")} == {"slide"}
    shards = [{c.name for c in D.select(shard=f"{i}/3")} for i in (1, 2, 3)]
    assert set().union(*shards) == {c.name for c in D.cases()}
    assert sum(len(s) for s in shards) == len(D.cases())
    with pytest.raises(ValueError):
        D.select(shard="4/3")


# ── Classing a run ──────────────────────────────────────────────────────────


def rec(outcome: str, **kw) -> dict:
    return {"outcome": outcome, "note": "", "subclass": None, "warnings": [],
            "logged": [], "notices": [], "owes_refusal": False, **kw}


@pytest.mark.parametrize(("row", "want"), [
    (rec("PASS"), "right"),
    (rec("PASS", note="refused as owed (no answer): x"), "refused_as_owed"),
    (rec("PASS", note="refused as permitted (slide): x"), "refused"),
    (rec("PASS", note="known #1991: refused as owed (no answer): x"), "refused_as_owed"),
    (rec("PASS", note="known #1626: refused as permitted (slide): x"), "refused"),
    (rec("PASS", note="known #1626: species 0.5x tol"), "right"),
    (rec("DIFF", owes_refusal=True), "answered_where_none_exists"),
    (rec("DIFF"), "wrong_silent"),
    (rec("DIFF", warnings=["DeprecationWarning"]), "wrong_silent"),
    (rec("DIFF", warnings=["RuntimeWarning"]), "wrong_warned"),
    (rec("UNSUPPORTED", subclass="amici:cannot_express"), "cannot_express"),
    (rec("UNSUPPORTED", subclass="SensitivityUnsupportedError"), "refused"),
    (rec("TIMEOUT"), "timeout"),
    (rec("REFERENCE_FAILED"), "reference_failed"),
    (rec("EXCEPTION", subclass="crashed"), "crashed"),
    (rec("EXCEPTION", subclass="harness:child"), "harness_error"),
    (rec("EXCEPTION", subclass="reference:ValueError"), "reference_failed"),
    (rec("EXCEPTION", subclass="solver"), "solver_failure"),
    (rec("EXCEPTION", subclass="amici:AMICI_TOO_MUCH_WORK"), "solver_failure"),
    (rec("SOMETHING_NEW"), "harness_error"),
])
def test_classify(row, want):
    assert D.classify(row) == want
    assert want in D.CLASSES


def notice(code: str, category: str = "log") -> dict:
    return {"code": code, "category": category, "message": "m"}


def test_a_notice_whose_code_says_the_numbers_stand_is_no_warning():
    row = rec("DIFF", notices=[notice("jacobian.difference_quotient_retry")],
              logged=[{"logger": "bngsim", "level": "WARNING", "message": "retried"}])
    assert D.warned_by(row) == []
    assert D.classify(row) == "wrong_silent"


def test_a_notice_that_warns_of_the_result_is_a_warning():
    row = rec("DIFF", notices=[notice("solver.roundoff_steps", "RoundoffStepWarning")],
              warnings=["RoundoffStepWarning"])
    assert D.warned_by(row) == ["notice:solver.roundoff_steps"]
    assert D.classify(row) == "wrong_warned"


def test_the_declined_sensitivity_rhs_warns_of_wrong_columns():
    """bngsim's advice for this code says the columns stand, but it gives the
    same code where its message says every column is wrong after a crossing."""
    assert "sens.rhs_difference_quotient" not in D.NUMBERS_STAND
    row = rec("DIFF", notices=[notice("sens.rhs_difference_quotient")],
              state_ratio=0.1, sens_ratio=5e3, k_state=1e3, k_sens=1e3)
    assert D.classify(row) == "wrong_warned"


@pytest.mark.parametrize("ratios", [
    {"state_ratio": 5e3, "sens_ratio": 0.1, "k_state": 1e3, "k_sens": 1e3},
    {"state_ratio": 5e3, "sens_ratio": None, "k_state": 1e3, "k_sens": 1e3},
    {},  # a grid that moved: no ratios at all
])
def test_a_sensitivity_notice_does_not_speak_to_wrong_species(ratios):
    row = rec("DIFF", notices=[notice("sens.rhs_difference_quotient")], **ratios)
    assert D.warned_by(row) == []
    assert D.classify(row) == "wrong_silent"


def test_a_nan_column_ratio_is_wrong_columns():
    row = rec("DIFF", notices=[notice("sens.nan_rows")], sens_ratio=float("nan"),
              k_sens=1e3)
    assert D.classify(row) == "wrong_warned"


def test_a_warning_no_notice_accounts_for_counts():
    row = rec("DIFF", notices=[notice("codegen.failed", "CodegenWarning")],
              warnings=["CodegenWarning", "RuntimeWarning"])
    assert D.warned_by(row) == ["warning:RuntimeWarning"]


def test_a_line_amici_logs_is_a_warning():
    row = rec("DIFF", logged=[{"logger": "amici.sim.sundials._swig_wrappers",
                               "level": "WARNING", "message": "[CVODES] slow"}])
    assert D.warned_by(row) == ["log:amici.sim.sundials._swig_wrappers"]
    assert D.classify(row) == "wrong_warned"


def test_the_listener_keeps_each_line_once_with_a_count():
    import logging

    heard = D._Listener()
    rec_ = logging.LogRecord("amici.x", logging.WARNING, __file__, 1, "[AMICI:NaN] a", None, None)
    heard.emit(rec_)  # not listening: not kept
    heard.on = True
    for _ in range(100_000):
        heard.emit(rec_)
    for i in range(3 * D.MAX_LINES):
        heard.emit(logging.LogRecord("amici.x", logging.WARNING, __file__, 1, f"line {i}",
                                     None, None))
    heard.notice("log", "sens.nan_rows", "first\nsecond")
    got = heard.take()
    assert len(got["logged"]) == D.MAX_LINES + 1
    assert got["logged"][0] == {"logger": "amici.x", "level": "WARNING",
                                "message": "[AMICI:NaN] a", "count": 100_000}
    over = got["logged"][-1]
    assert over["logger"] == "amici.x" and over["count"] == 2 * D.MAX_LINES + 1
    assert got["notices"] == [{"code": "sens.nan_rows", "category": "log",
                               "message": "first", "count": 1}]
    assert heard.take() == {"logged": [], "notices": []}


def test_bngsim_chooses_its_own_compiled_code():
    D._on_path()
    import _sweep as S

    before = S.codegen_of
    try:
        D._bngsim_defaults(S)
        assert S.codegen_of("ode", None, ()) is None
        assert S.codegen_of("ode", None, ("k",)) is None
        assert S.codegen_of("ode-compiled", None, ()) is True
    finally:
        S.codegen_of = before


def test_numbers_stand_codes_are_bngsims_and_say_so():
    notices = pytest.importorskip("bngsim._notices")
    for code in D.NUMBERS_STAND:
        assert code in notices.CODES, f"{code} is not one of bngsim's notice codes"
        advice = notices.ACTIONS[code]
        assert advice.startswith(("Nothing to fix", "The numbers stand", "Where the message",
                                  "Fix or unset")), f"{code}: {advice}"


def test_record_keeps_what_a_reader_needs():
    case = D.by_name()["step_state"]
    p = D.points(case)[0]
    r = D.record(case, p, "bngsim", "DIFF", note="n", seconds=0.5,
                 extra={"warnings": ["RuntimeWarning"], "state_ratio": 3.0})
    for k in ("case", "family", "key", "engine", "row", "rtol", "grid", "sens", "reference",
              "outcome", "note", "seconds", "warnings", "logged", "notices", "state_ratio",
              "owes_refusal", "known", "left_out_by_suite", "warned_by", "class"):
        assert k in r
    assert r["class"] == "wrong_warned"
    json.dumps(r, default=str)


# ── The watchdog ────────────────────────────────────────────────────────────


def test_watch_reports_a_clean_child(tmp_path):
    def fn(stage):
        stage("a")
        print("to the log, not the console")

    assert D._watch(fn, tmp_path, point_budget=30) == {"ok": True}
    assert "to the log" in (tmp_path / "child.log").read_text()


def test_watch_kills_a_stage_past_its_budget(tmp_path):
    def fn(stage):
        import time

        stage("fast")
        stage("slow")
        time.sleep(60)

    assert D._watch(fn, tmp_path, point_budget=1.0, poll=0.05) == {"timeout": "slow"}


def test_watch_reports_an_error_and_a_crash(tmp_path):
    def boom(stage):
        stage("x")
        raise RuntimeError("no")

    def die(stage):
        import os
        import signal

        stage("y")
        os.kill(os.getpid(), signal.SIGKILL)

    got = D._watch(boom, tmp_path / "a", point_budget=30)
    assert got["stage"] == "x" and "RuntimeError: no" in got["error"]
    got = D._watch(die, tmp_path / "b", point_budget=30)
    assert got["stage"] == "y" and "signal 9" in got["crashed"]


def test_run_case_records_a_timeout_and_goes_on(tmp_path, monkeypatch):
    """A point the watchdog kills is recorded as a time-out, and the next child
    starts from the point after it."""
    case = D.by_name()["step_state"]
    keys = [case.key(p) for p in D.points(case)[:3]]

    def fake_job(case_name, engine, rows, amici_cache, todo):
        def fn(stage):
            import time

            for key in todo:
                stage(key)
                if key == keys[1]:
                    time.sleep(60)
                p = {case.key(q): q for q in D.points(case)}[key]
                with rows.open("a") as fh:
                    fh.write(json.dumps(D.record(case, p, engine, "PASS"), default=str) + "\n")
        return fn

    monkeypatch.setattr(D, "_case_job", fake_job)
    got = D.run_case(case, "bngsim", keys, tmp_path, tmp_path / "cache", point_budget=1.0,
                     log=lambda s: None)
    assert [D.classify(r) for r in sorted(got, key=lambda r: keys.index(r["key"]))] == [
        "right", "timeout", "right"]


def fake_row(outcome="PASS"):
    D._on_path()
    import _sweep as S

    return S.Row("m", "x", outcome)


def test_a_cut_off_line_is_dropped_and_its_point_run_again(tmp_path, monkeypatch):
    case = D.by_name()["step_state"]
    keys = [case.key(p) for p in D.points(case)[:3]]
    by_key = {case.key(p): p for p in D.points(case)}
    path = D.rows_path(tmp_path, "bngsim", case.name)
    path.parent.mkdir(parents=True)
    whole = json.dumps(D.record(case, by_key[keys[1]], "bngsim", "PASS"))
    path.write_text(whole + "\n" + json.dumps(D.record(case, by_key[keys[0]], "bngsim",
                                                         "PASS"))[:40])
    ran = []

    def fake_job(case_name, engine, rows, amici_cache, todo):
        def fn(stage):
            for key in todo:
                stage(key)
                with rows.open("a") as fh:
                    fh.write(json.dumps(D.record(case, by_key[key], engine, "PASS")) + "\n")
            ran.extend(todo)
        return fn

    monkeypatch.setattr(D, "_case_job", fake_job)
    D.run_case(case, "bngsim", keys, tmp_path, tmp_path / "cache", log=lambda s: None)
    got = D.read_rows(path)
    assert sorted(r["key"] for r in got) == sorted(keys)
    assert all(D.classify(r) == "right" for r in got)
    assert len(path.read_text().splitlines()) == 3


def test_trim_keeps_whole_lines(tmp_path):
    path = tmp_path / "rows.jsonl"
    path.write_text('{"a": 1}\n{"b": 2}\n')
    D._trim(path)
    assert path.read_text() == '{"a": 1}\n{"b": 2}\n'
    path.write_text('{"a": 1}\n{"b": 2')
    D._trim(path)
    assert path.read_text() == '{"a": 1}\n'
    path.write_text('{"b": 2')
    D._trim(path)
    assert path.read_text() == ""


def test_a_build_past_its_budget_is_charged_once_to_each_point(tmp_path, monkeypatch):
    case = D.by_name()["step_state"]
    keys = [case.key(p) for p in D.points(case)[:4]]
    children = []

    def fake_job(case_name, engine, rows, amici_cache, todo):
        def fn(stage):
            import time

            stage(D.build_stage(case_name))
            time.sleep(60)
        children.append(todo)
        return fn

    monkeypatch.setattr(D, "_case_job", fake_job)
    t0 = time.monotonic()
    got = D.run_case(case, "amici", keys, tmp_path, tmp_path / "cache", point_budget=60,
                     build_budget=1.0, log=lambda s: None)
    assert time.monotonic() - t0 < 30, "the build stage was given the point budget"
    assert len(children) == 1
    assert sorted(r["key"] for r in got) == sorted(keys)
    assert {(r["subclass"], D.classify(r)) for r in got} == {("amici:build", "timeout")}


def test_a_point_recorded_before_its_child_is_killed_is_not_recorded_again(
        tmp_path, monkeypatch):
    case = D.by_name()["step_state"]
    keys = [case.key(p) for p in D.points(case)[:2]]
    by_key = {case.key(p): p for p in D.points(case)}

    def fake_job(case_name, engine, rows, amici_cache, todo):
        def fn(stage):
            import time

            for key in todo:
                stage(key)
                with rows.open("a") as fh:
                    fh.write(json.dumps(D.record(case, by_key[key], engine, "PASS")) + "\n")
            time.sleep(60)  # hangs after its last record, under its last stage
        return fn

    monkeypatch.setattr(D, "_case_job", fake_job)
    got = D.run_case(case, "bngsim", keys, tmp_path, tmp_path / "cache", point_budget=1.0,
                     log=lambda s: None)
    assert sorted(r["key"] for r in got) == sorted(keys)
    assert all(D.classify(r) == "right" for r in got)


def test_a_point_the_suite_fails_outside_the_run_is_charged_to_that_point(
        tmp_path, monkeypatch):
    """The real child, with the suite's ``run_point`` raising at one point: the
    other points run, in the same child."""
    D._on_path()
    import _sweep as S

    case = D.by_name()["step_state"]
    keys = [case.key(p) for p in D.points(case)[:3]]

    def run_point(case_, p, options=None):
        if case_.key(p) == keys[1]:
            raise KeyError("a species the case observes")
        return fake_row("PASS")

    monkeypatch.setattr(S, "run_point", run_point)
    got = D.run_case(case, "bngsim", keys, tmp_path, tmp_path / "cache", log=lambda s: None)
    by = {r["key"]: r for r in got}
    assert len(got) == 3
    assert D.classify(by[keys[0]]) == D.classify(by[keys[2]]) == "right"
    assert by[keys[1]]["subclass"] == "harness:KeyError"
    assert D.classify(by[keys[1]]) == "harness_error"


def test_summarize_says_how_much_of_the_set_it_holds(tmp_path):
    case = D.by_name()["step_state"]
    pts = D.points(case)
    path = D.rows_path(tmp_path, "bngsim", case.name)
    path.parent.mkdir(parents=True)
    line = json.dumps(D.record(case, pts[0], "bngsim", "PASS"), default=str) + "\n"
    path.write_text(line + line)  # one point recorded twice
    out = D.summarize(types.SimpleNamespace(results=tmp_path))
    cov = out["coverage"]["bngsim"]
    assert out["duplicates"] == 1 and out["points"]["bngsim"] == 1
    assert cov["cases"] == 1 and cov["points"] == 1
    assert cov["set_points_of_these_cases"] == len(pts)
    assert cov["missing"] == len(pts) - 1


def test_prepare_keeps_every_shards_entries(tmp_path, monkeypatch):
    pytest.importorskip("amici")
    D._on_path()
    import _amici

    monkeypatch.setattr(_amici, "coverage",
                        lambda cases, log=print: {c.name: {"in": True} for c in cases})
    args = types.SimpleNamespace(case="", family="", cache=tmp_path,
                                 point_budget=60.0, build_budget=60.0)
    cover_path = tmp_path / D.NAME / "amici_coverage.json"
    D.prepare(types.SimpleNamespace(**vars(args), shard="1/40"))
    # A shard running alongside read the file before the first one wrote it,
    # and writes after it: what it read held none of the first shard's cases.
    cover_path.write_text("{}")
    D.prepare(types.SimpleNamespace(**vars(args), shard="2/40"))
    cover = json.loads(cover_path.read_text())
    want = {c.name for c in D.select(shard="1/40")} | {c.name for c in D.select(shard="2/40")}
    assert set(cover) == want


def test_summarize_counts_by_engine_and_family(tmp_path):
    case = D.by_name()["step_state"]
    p = D.points(case)[0]
    for engine, outcome in (("bngsim", "PASS"), ("amici", "DIFF")):
        path = D.rows_path(tmp_path, engine, case.name)
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps(D.record(case, p, engine, outcome), default=str) + "\n")
    out = D.summarize(types.SimpleNamespace(results=tmp_path))
    assert out["counts"] == {"bngsim": {"right": 1}, "amici": {"wrong_silent": 1}}
    assert out["by_family"]["amici"] == {case.family: {"wrong_silent": 1}}
    assert out["suite"]["ref"] == D.suite_record()["ref"]
    assert json.loads((tmp_path / "record.json").read_text())["name"] == "discontinuity"


# ── A slice on both engines ─────────────────────────────────────────────────


@pytest.mark.integration
def test_a_slice_runs_on_both_engines(tmp_path, monkeypatch):
    pytest.importorskip("bngsim")
    pytest.importorskip("amici")
    monkeypatch.setenv("BNGSIM_CODEGEN_CACHE_DIR", str(tmp_path / "codegen"))
    args = types.SimpleNamespace(
        case="step_state,table_step_switch_time", family="", shard="", engine="both",
        slice=True, cache=tmp_path / "cache", results=tmp_path / "results",
        point_budget=D.DEFAULT_POINT_BUDGET, build_budget=D.DEFAULT_BUILD_BUDGET, fresh=True)
    assert D.run(args) == 0
    rows = {e: D.read_rows(D.rows_path(args.results, e, "step_state")) for e in D.ENGINES}
    for e in D.ENGINES:
        assert len(rows[e]) == len(D.slice_points(D.by_name()["step_state"])), e
    # bngsim's own suite marks where bngsim 0.20.0 is wrong (an output time
    # 1 ulp off, #1799); everything else is right on both engines.
    assert all(D.classify(r) == "right" or r["known"] for r in rows["bngsim"]), rows["bngsim"]
    assert {D.classify(r) for r in rows["amici"]} == {"right"}, rows["amici"]
    # AMICI cannot be given a table function; bngsim says its columns are wrong.
    table = {e: D.read_rows(D.rows_path(args.results, e, "table_step_switch_time"))
             for e in D.ENGINES}
    assert {D.classify(r) for r in table["amici"]} == {"cannot_express"}
    wrong = [r for r in table["bngsim"] if r["outcome"] == "DIFF"]
    assert wrong and all(D.classify(r) == "wrong_warned" for r in wrong)
    # bngsim 0.21.0 names why: the jump at the crossing is dropped from the
    # sensitivities (0.20.0 gave the more general rhs_difference_quotient notice).
    assert all("notice:sens.crossing_jump_dropped" in r["warned_by"] for r in wrong)
    rec_ = json.loads((Path(args.results) / "record.json").read_text())
    assert set(rec_["counts"]) == set(D.ENGINES)
