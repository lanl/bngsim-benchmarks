"""The cross-suite ledger of reference-engine failures (published/reference-failures.*)."""

from __future__ import annotations

import json

from conftest import BNGSIM, REPO

from bench import attribution, ledger, summary

PUBLISHED = REPO / "published"


def _snap(tmp_path, suite, rows, members=("m1",)):
    path = tmp_path / "published" / suite / BNGSIM.snapshot
    manifest = {"suite": suite, "published": "2026-12-01T00:00:00Z",
                "members": [{"problem": m, "position": i + 1,
                             "source": {"repo": "o/r", "commit": "c" * 40, "path": f"{m}.xml"}}
                            for i, m in enumerate(members)],
                "jobs": [{"job_id": f"ode/{m}/bngsim-vs-x/auto/correctness", "problem": m,
                          "kind": "correctness", "file": f"jobs/ode/{m}/x/auto/correctness.json"}
                         for m in members]}
    return path, summary.Snapshot(path, manifest, rows, [])


def _row(**kw):
    return {"suite": "ode-sbml", "position": "1", "problem": "m1", "setting": "auto",
            "outcome": "REFERENCE_FAILED", "engine": "copasi",
            "engine_version": "4.48.311 (BASICO 0.92)", "status": "crash",
            "error": "KeyError: \"['EGF'] not in index\"", **kw}


def test_a_reference_that_was_only_too_slow_is_counted_apart_from_the_failures(tmp_path):
    # Slow is not wrong: an engine that produced nothing inside the budget our harness
    # gave it is reported as that, with its own column and out of the failure totals,
    # and the heading no longer calls it something the engine got wrong (#280).
    notes = attribution.parse({"schema": 1, "screening": []})
    path, snap = _snap(tmp_path, "ode-sbml", [
        _row(engine="amici", engine_version="1.1.0", status="timeout",
             error="TIMEOUT: no result within the 1200 s per-engine budget"),
        _row()])
    led = ledger.ledger(tmp_path / "published", {path: snap}, notes)
    by_label = {e["label"]: e for e in led["engines"]}
    assert by_label["AMICI 1.1.0"]["too_slow"] == 1
    assert by_label["AMICI 1.1.0"]["failures"] == 0
    assert by_label["COPASI 4.48.311 (BASICO 0.92)"] == {
        "label": "COPASI 4.48.311 (BASICO 0.92)", "failures": 1, "too_slow": 0,
        "not_filed": 1, "to_check": 0}
    text = ledger.markdown(led)
    assert "1 failures, and 1 runs that were only too slow" in text
    assert "Of the 2 rows," in text
    assert "| AMICI 1.1.0 | 0 | 1 |" in text
    assert "A run that was only too slow is not a failure" in text


def test_every_failure_has_an_issue_or_says_not_filed_yet(tmp_path):
    notes = attribution.parse({"schema": 1, "screening": [
        {"suite": "ode-sbml", "problem": "gone", "model": "https://x/gone.xml",
         "engine": "amici", "version": "1.1.0", "kind": "crash", "symptom": "status -1",
         "evidence": "ran 0-100", "issue": "https://github.com/AMICI-dev/AMICI/issues/1"},
        # A model still in a published snapshot is shown with that snapshot's rows.
        {"suite": "ode-sbml", "problem": "m1", "model": "https://x/m1.xml", "engine": "copasi",
         "version": "4.48.311", "kind": "missing output", "symptom": "s", "evidence": "e"},
        {"suite": "ode-sbml", "problem": "bad", "model": "https://x/bad.xml",
         "engine": "bngsim", "version": "0.17.2", "kind": "crash", "symptom": "renames null",
         "evidence": "e"}]})
    path, snap = _snap(tmp_path, "ode-sbml", [
        _row(), _row(engine="amici", engine_version="1.1.0", status="ok", error=None),
        _row(engine="run_network", engine_version="2.9.3", attributed_to="harness",
             error="edgepop: X")])
    led = ledger.ledger(tmp_path / "published", {path: snap}, notes)
    [pub] = led["published"]
    assert (pub["label"], pub["kind"], pub["issue"]) == (
        "COPASI 4.48.311 (BASICO 0.92)", "missing output", ["not filed yet"])
    assert pub["evidence"] == [
        f"ode-sbml/{BNGSIM.snapshot}/jobs/ode/m1/x/auto/correctness.json"]
    [scr] = led["screening"]
    assert scr["problem"] == "gone" and scr["issue"] == ["https://github.com/AMICI-dev/AMICI/issues/1"]
    assert [e["problem"] for e in led["bngsim_own"]] == ["bad"]
    assert led["engines"] == [
        {"label": "COPASI 4.48.311 (BASICO 0.92)", "failures": 1, "too_slow": 0,
         "not_filed": 1, "to_check": 0},
        {"label": "AMICI 1.1.0", "failures": 1, "too_slow": 0, "not_filed": 0, "to_check": 0}]
    text = ledger.markdown(led)
    # engine | failures | too slow | not filed yet | to check first
    assert "| COPASI 4.48.311 (BASICO 0.92) | 1 | 0 | 1 | 0 |" in text
    assert "edgepop" not in text  # our harness's failure is not the engine's
    assert "[AMICI-dev/AMICI#1](https://github.com/AMICI-dev/AMICI/issues/1)" in text
    assert "pins AMICI 1.3.0, its latest release" in text
    assert "## BNGsim's own failures" in text


def test_the_committed_ledger_never_leaves_an_issue_blank():
    led = json.loads((PUBLISHED / ledger.JSON).read_text())
    entries = led["published"] + led["screening"]
    assert entries
    for e in entries:
        assert e["issue"] and all(u == attribution.NOT_FILED or u.startswith("https://")
                                  or u.startswith(attribution.CHECK) for u in e["issue"])
        assert e["kind"] in attribution.KINDS and attribution.is_external(e["engine"])
    # Every row is counted once, as a failure or as a run that was only too slow (#280).
    assert sum(e["failures"] + e["too_slow"] for e in led["engines"]) == len(entries)
    assert sum(e["too_slow"] for e in led["engines"]) == \
        sum(1 for e in entries if e["kind"] == ledger.TOO_SLOW)
    text = (PUBLISHED / ledger.MARKDOWN).read_text()
    assert "not filed yet" in text
    # Linked from the index and from every snapshot's own section.
    assert f"]({ledger.MARKDOWN})" in (PUBLISHED / "README.md").read_text()
    for paths in summary.snapshots(PUBLISHED).values():
        for p in paths:
            assert f"](../../{ledger.MARKDOWN})" in (p / "README.md").read_text()


def test_a_failure_to_check_first_says_so_instead_of_not_filed(tmp_path):
    notes = attribution.parse({"schema": 1, "issues": [
        {"about": "copasi", "error": "not in index", "summary": "s",
         "status": "check: BASICO or our column selection"}]})
    from bench import publish

    rows = [attribution.annotate(notes, _row())]
    path, snap = _snap(tmp_path, "ode-sbml", rows)
    led = ledger.ledger(tmp_path / "published", {path: snap}, notes)
    assert led["published"][0]["issue"] == ["check: BASICO or our column selection"]
    assert led["engines"][0]["to_check"] == 1 and led["engines"][0]["not_filed"] == 0
    assert "| check: BASICO or our column selection |" in ledger.markdown(led)
    assert publish  # the CSV carries it in `issue`
