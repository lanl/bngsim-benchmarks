"""The discontinuity set as routine opt-in jobs: generated specs, job selection,
the capability's per-case record, and gather."""

from __future__ import annotations

import json
import types
from pathlib import Path

import pytest

from bench import discontinuity as D
from bench import jobs as jobs_mod
from bench import specs
from bench.capabilities import discontinuity as cap
from bench.discontinuity.specs import N_CASES

REPO = Path(__file__).resolve().parents[1]
PROBLEMS = REPO / "problems"
REF = D.suite_record()["ref"]
# What the committed specs promise: each case's points, and the set's.
SPEC_POINTS = {p.protocol["discontinuity"]["case"]: p.size["points"]
               for p in specs.load_all(PROBLEMS) if "discontinuity" in p.capabilities}
POINTS = sum(SPEC_POINTS.values())
WITH_POINTS = sum(n > 0 for n in SPEC_POINTS.values())
# The set without the case the selection tests leave out of it.
LESS = POINTS - SPEC_POINTS["many_switches_3000"]


def test_generated_specs_are_the_committed_ones(tmp_path):
    from bench.discontinuity.specs import generate_specs

    paths = generate_specs(tmp_path)
    assert len(paths) == N_CASES
    for path in paths:
        committed = PROBLEMS / "standards" / path.name
        assert committed.read_text(encoding="utf-8") == path.read_text(encoding="utf-8")


def test_specs_cover_every_case():
    problems = [p for p in specs.load_all(PROBLEMS) if "discontinuity" in p.capabilities]
    assert len(problems) == N_CASES
    assert {p.protocol["discontinuity"]["case"] for p in problems} == set(D.by_name())
    for p in problems:
        assert p.layer == "standards"
        assert p.source["format"] == "python"
        assert p.source["repo"] == "lanl/bngsim"
        assert p.source["path"].startswith("parity_checks/discontinuity/_cases/")
        assert p.size["points"] == len(D.points(D.by_name()[p.protocol["discontinuity"]["case"]]))


def test_discontinuity_jobs_are_opt_in():
    problems = specs.load_all(PROBLEMS)
    jobs = [j for j in jobs_mod.jobs_for(problems) if j.capability == "discontinuity"]
    assert len(jobs) == N_CASES
    assert all(j.opt_in == "discontinuity" for j in jobs)
    assert jobs_mod.select(jobs, []) == []
    assert len(jobs_mod.select(jobs, ["discontinuity/"])) == N_CASES
    for j in jobs:
        assert j.definition["suite"]["ref"] == REF
        assert j.definition["amici"]
        assert j.definition["case"] in D.by_name()


def _write_rows(results: Path, case, outcome: str = "PASS", wrong_key: str | None = None):
    for engine in D.ENGINES:
        path = D.rows_path(results, engine, case.name)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as fh:
            for p in D.points(case):
                out = "DIFF" if engine == "bngsim" and case.key(p) == wrong_key else outcome
                fh.write(json.dumps(D.record(case, p, engine, out), default=str) + "\n")


def test_capability_runs_a_case_and_classes_both_engines(tmp_path, monkeypatch):
    case = D.by_name()["step_state"]
    problem = next(p for p in specs.load_all(PROBLEMS)
                   if p.id == "discontinuity_step_state")
    job = next(j for j in jobs_mod.jobs_for([problem]) if j.capability == "discontinuity")
    results, cache = tmp_path / "results", tmp_path / "cache"

    def fake_prepare(args, *, aggregate=True):
        entry = cache / D.NAME / "coverage" / f"{case.name}.json"
        entry.parent.mkdir(parents=True, exist_ok=True)
        entry.write_text(json.dumps({"in": True, "build_seconds": 1.0}), encoding="utf-8")
        return {case.name: {"in": True}}

    def fake_run(args):
        _write_rows(Path(args.results), case)
        return 0

    monkeypatch.setattr(D, "prepare", fake_prepare)
    monkeypatch.setattr(D, "run", fake_run)
    body = cap.run(job, problem, {"results_dir": str(results), "cache_dir": str(cache)})
    assert body["outcome"] == "PASS"
    assert body["measurements"]["counts"] == {
        "bngsim": {"right": len(D.points(case))},
        "amici": {"right": len(D.points(case))},
    }
    assert body["verdicts"]["discontinuity"] == {
        "passed": True, "bngsim": True, "amici": True}


def test_capability_marks_known_wrong_and_left_out(tmp_path, monkeypatch):
    case = D.by_name()["step_state"]
    # Marked here: which points bngsim gets wrong is its own list, which a release empties.
    known_key = case.key(D.points(case)[0])
    monkeypatch.setitem(case.known, known_key, types.SimpleNamespace(issue=1))
    problem = next(p for p in specs.load_all(PROBLEMS)
                   if p.id == "discontinuity_step_state")
    job = next(j for j in jobs_mod.jobs_for([problem]) if j.capability == "discontinuity")
    results, cache = tmp_path / "results", tmp_path / "cache"

    def fake_prepare(args, *, aggregate=True):
        entry = cache / D.NAME / "coverage" / f"{case.name}.json"
        entry.parent.mkdir(parents=True, exist_ok=True)
        entry.write_text(json.dumps({"in": True}), encoding="utf-8")
        return {case.name: {"in": True}}

    def fake_run(args):
        _write_rows(Path(args.results), case, wrong_key=known_key)
        return 0

    monkeypatch.setattr(D, "prepare", fake_prepare)
    monkeypatch.setattr(D, "run", fake_run)
    body = cap.run(job, problem, {"results_dir": str(results), "cache_dir": str(cache)})
    assert body["outcome"] == "DIFF"
    m = body["measurements"]
    assert m["counts"]["bngsim"]["wrong_silent"] == 1
    assert m["known_wrong"] == 1
    assert m["known_marked"] >= 1
    assert m["left_out_by_suite"]["points"] >= 0


def test_capability_refuses_missing_rows(tmp_path, monkeypatch):
    case = D.by_name()["step_state"]
    problem = next(p for p in specs.load_all(PROBLEMS)
                   if p.id == "discontinuity_step_state")
    job = next(j for j in jobs_mod.jobs_for([problem]) if j.capability == "discontinuity")

    monkeypatch.setattr(D, "prepare", lambda args, *, aggregate=True: {})
    monkeypatch.setattr(D, "run", lambda args: 0)
    body = cap.run(job, problem, {"results_dir": str(tmp_path / "results"),
                                  "cache_dir": str(tmp_path / "cache")})
    assert body["outcome"] == "EXCEPTION"
    assert "missing" in body["error"]


def _synthetic_records(results: Path):
    from bench import env
    from bench.results import freshness_key, write_result

    problems = [p for p in specs.load_all(PROBLEMS) if "discontinuity" in p.capabilities]
    jobs = [j for j in jobs_mod.jobs_for(problems) if j.capability == "discontinuity"]
    fp = env.fingerprint(timing=False)
    for i, job in enumerate(jobs, 1):
        outcome = "PASS" if i % 10 else "DIFF"
        rec = {
            "outcome": outcome,
            "measurements": {
                "case": job.definition["case"],
                "family": "step",
                "points": 10,
                "counts": {"bngsim": {"right": 9, "wrong_silent": 1},
                           "amici": {"right": 10}},
                "passed": {"bngsim": outcome == "PASS", "amici": True},
                "known_marked": 1,
                "known_wrong": 0 if outcome == "PASS" else 1,
                "left_out_by_suite": {"points": 2, "counts": {"right": 2}},
                "owes_refusal": 0,
                "amici_coverage": {"in": True},
                "elapsed_sec": 1.0,
            },
            "verdicts": {"discontinuity": {"passed": outcome == "PASS"}},
        }
        rec["key"] = freshness_key(job, fp)
        write_result(results, job, rec)
    return jobs, fp


def test_gather_reports_discontinuity_cases(tmp_path):
    from bench import gather

    jobs, fp = _synthetic_records(tmp_path / "results")
    reports = gather.gather(
        jobs, tmp_path / "results", tmp_path / "reports", {"correctness": fp, "timing": fp}
    )
    rows = reports["discontinuity-correctness"]
    assert len(rows) == N_CASES
    assert rows[0]["discontinuity"]["counts"]["amici"] == {"right": 10}
    text = (tmp_path / "reports" / "summary.md").read_text()
    assert "## discontinuity-correctness" in text
    assert "known wrong" in text


@pytest.mark.parametrize("row", [
    {"outcome": "EXCEPTION", "subclass": "CodegenToolchainError"},
    {"outcome": "EXCEPTION", "subclass": "solver",
     "notices": [{"code": "codegen.toolchain"}]},
])
def test_codegen_toolchain_is_a_harness_error(row):
    assert D.classify(row) == "harness_error"

def _synthetic_job_records(results: Path):
    from bench import env
    from bench.results import freshness_key, write_result

    problems = [p for p in specs.load_all(PROBLEMS) if "discontinuity" in p.capabilities]
    jobs = [j for j in jobs_mod.jobs_for(problems) if j.capability == "discontinuity"]
    fp = env.fingerprint(timing=False)
    for job in jobs:
        rec = {"outcome": "PASS", "measurements": {"case": job.definition["case"]},
               "key": freshness_key(job, fp)}
        write_result(results, job, rec)
    return jobs


def _write_all_rows(results: Path, *, broken: bool = False):
    for case in D.cases():
        for engine in D.ENGINES:
            path = D.rows_path(results, engine, case.name)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("w", encoding="utf-8") as fh:
                for i, p in enumerate(D.points(case)):
                    if broken and engine == "bngsim" and i == 0:
                        rec = D.record(case, p, engine, "EXCEPTION", subclass="harness:child")
                    else:
                        rec = D.record(case, p, engine, "PASS")
                    fh.write(json.dumps(rec, default=str) + "\n")


def _write_coverage(cache: Path):
    root = cache / D.NAME / "coverage"
    root.mkdir(parents=True, exist_ok=True)
    for case in D.cases():
        (root / f"{case.name}.json").write_text(json.dumps({"in": True}), encoding="utf-8")


def _publish_args(tmp_path):
    return types.SimpleNamespace(
        results=tmp_path / "results" / "standards" / D.NAME,
        jobs_results=tmp_path / "results",
        problems=PROBLEMS,
        cache=tmp_path / "cache",
        out=tmp_path / "published",
        root=REPO,
    )


def test_publish_writes_snapshot_and_index(tmp_path):
    from bench.discontinuity.publish import index, publish

    _synthetic_job_records(tmp_path / "results")
    _write_all_rows(tmp_path / "results" / "standards" / D.NAME)
    _write_coverage(tmp_path / "cache")
    dest = publish(_publish_args(tmp_path))
    assert sorted(p.name for p in dest.iterdir()) == [
        "README.md", "amici_coverage.json", "manifest.json", "record.json", "runs.csv"]
    manifest = json.loads((dest / "manifest.json").read_text())
    assert manifest["counts"]["cases"] == N_CASES
    assert manifest["counts"]["cases_with_points"] == WITH_POINTS
    assert manifest["counts"]["points_per_engine"] == POINTS
    assert manifest["counts"]["runs"] == {"bngsim": POINTS, "amici": POINTS}
    assert manifest["counts"]["outcomes"] == {"PASS": N_CASES}
    assert manifest["standard"]["ref"] == REF
    assert "runs.csv" in manifest["files"] and "manifest.json" not in manifest["files"]
    text = (dest / "README.md").read_text()
    assert "not written neutrally" in text
    assert "answered_where_none_exists" in text
    assert "left_out_by_suite" in text
    assert (dest / "runs.csv").read_text().splitlines()[0].startswith("case,family,point,engine")
    [entry] = index(tmp_path / "published")
    assert entry["name"] == "discontinuity"
    from bench import standards

    assert any(e["name"] == "discontinuity" for e in standards.index(tmp_path / "published"))


def test_publish_refuses_missing_or_stale_jobs(tmp_path):
    from bench.discontinuity.publish import publish

    _synthetic_job_records(tmp_path / "results")
    (tmp_path / "results" / "discontinuity" / "discontinuity_step_state" /
     "bngsim-amici" / "default" / "correctness.json").unlink()
    with pytest.raises(RuntimeError, match="not complete and current"):
        publish(_publish_args(tmp_path))


def test_publish_refuses_incomplete_rows(tmp_path):
    from bench.discontinuity.publish import publish

    _synthetic_job_records(tmp_path / "results")
    case = D.by_name()["step_state"]
    for engine in D.ENGINES:
        path = D.rows_path(tmp_path / "results" / "standards" / D.NAME, engine, case.name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")
    _write_coverage(tmp_path / "cache")
    with pytest.raises(RuntimeError, match="incomplete"):
        publish(_publish_args(tmp_path))


def test_publish_refuses_harness_error_rows(tmp_path):
    from bench.discontinuity.publish import publish

    _synthetic_job_records(tmp_path / "results")
    _write_all_rows(tmp_path / "results" / "standards" / D.NAME, broken=True)
    _write_coverage(tmp_path / "cache")
    with pytest.raises(RuntimeError, match="harness errors"):
        publish(_publish_args(tmp_path))



def test_the_largest_case_gets_a_long_build_budget():
    problem = next(p for p in specs.load_all(PROBLEMS)
                   if p.id == "discontinuity_many_switches_3000")
    job = next(j for j in jobs_mod.jobs_for([problem]) if j.capability == "discontinuity")
    assert job.est_seconds >= 5 * 3600
    assert job.timeout_seconds == 8 * 3600
    assert cap.BUILD_BUDGETS["many_switches_3000"] == 4 * 3600


def test_publish_names_a_selection_that_leaves_a_case_out(tmp_path):
    from bench.discontinuity.publish import publish

    _synthetic_job_records(tmp_path / "results")
    # The excluded case has no job result: a named selection does not need it.
    (tmp_path / "results" / "discontinuity" / "discontinuity_many_switches_3000" /
     "bngsim-amici" / "default" / "correctness.json").unlink()
    _write_all_rows(tmp_path / "results" / "standards" / D.NAME)
    _write_coverage(tmp_path / "cache")
    args = _publish_args(tmp_path)
    args.exclude_case = "many_switches_3000"
    args.exclude_reason = "AMICI's build did not finish within the 4-hour budget"
    dest = publish(args)
    manifest = json.loads((dest / "manifest.json").read_text())
    assert manifest["selection"] == {
        "kind": "named", "excluded": ["many_switches_3000"], "skipped": [],
        "reason": "AMICI's build did not finish within the 4-hour budget"}
    assert manifest["counts"]["cases"] == N_CASES - 1
    assert manifest["counts"]["set_cases"] == N_CASES
    assert manifest["counts"]["points_per_engine"] == LESS
    assert manifest["counts"]["set_points_per_engine"] == POINTS
    assert manifest["counts"]["runs"] == {"bngsim": LESS, "amici": LESS}
    text = (dest / "README.md").read_text()
    assert "Named selection" in text and "many_switches_3000" in text
    assert (f"{N_CASES - 1} cases on bngsim ({LESS} points) and "
            f"{N_CASES - 1} cases on amici ({LESS} points)") in text
    assert "many_switches_3000" not in (dest / "runs.csv").read_text()
    # The excluded case's build state stays visible in the coverage file.
    cover = json.loads((dest / "amici_coverage.json").read_text())
    assert cover["many_switches_3000"] == {"in": True}


def test_publish_can_leave_one_engine_out_of_a_case(tmp_path):
    import csv

    from bench.discontinuity.publish import publish

    _synthetic_job_records(tmp_path / "results")
    # The case has no joint job record: it ran on bngsim alone.
    (tmp_path / "results" / "discontinuity" / "discontinuity_many_switches_3000" /
     "bngsim-amici" / "default" / "correctness.json").unlink()
    _write_all_rows(tmp_path / "results" / "standards" / D.NAME)
    _write_coverage(tmp_path / "cache")
    args = _publish_args(tmp_path)
    args.skip = "many_switches_3000:amici"
    args.exclude_reason = "AMICI's build did not finish within the 4-hour budget"
    dest = publish(args)
    manifest = json.loads((dest / "manifest.json").read_text())
    assert manifest["selection"] == {
        "kind": "named", "excluded": [],
        "skipped": [{"case": "many_switches_3000", "engine": "amici"}],
        "reason": "AMICI's build did not finish within the 4-hour budget"}
    assert manifest["counts"]["cases_by_engine"] == {"bngsim": N_CASES, "amici": N_CASES - 1}
    assert manifest["counts"]["points_by_engine"] == {"bngsim": POINTS, "amici": LESS}
    assert manifest["counts"]["cases_with_points_by_engine"] == {"bngsim": WITH_POINTS, "amici": WITH_POINTS - 1}
    assert manifest["counts"]["runs"] == {"bngsim": POINTS, "amici": LESS}
    with (dest / "runs.csv").open() as fh:
        rows = list(csv.DictReader(fh))
    assert {r["engine"] for r in rows if r["case"] == "many_switches_3000"} == {"bngsim"}
    text = (dest / "README.md").read_text()
    assert "amici: every case except many_switches_3000" in text
    assert (f"{N_CASES} cases on bngsim ({POINTS} points) and "
            f"{N_CASES - 1} cases on amici ({LESS} points)") in text
    record = json.loads((dest / "record.json").read_text())
    assert record["coverage"]["bngsim"]["cases"] == WITH_POINTS
    assert record["coverage"]["amici"]["cases"] == WITH_POINTS - 1
