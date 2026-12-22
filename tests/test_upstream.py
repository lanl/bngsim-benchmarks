"""The registry of filed upstream issues (upstream/filed.yaml) and the ledger reading it."""

from __future__ import annotations

import json

import pytest
import yaml
from conftest import REPO

from bench import attribution, ledger, upstream

UPSTREAM = REPO / "upstream"


# --------------------------------------------------------------------------- #
# The YAML subset
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("name", [upstream.FILED, upstream.GROUPS])
def test_the_committed_files_read_the_same_with_and_without_pyyaml(name):
    path = UPSTREAM / name
    if not path.exists():
        pytest.skip(f"no {name}")
    text = path.read_text(encoding="utf-8")
    assert upstream.parse_text(text, name) == yaml.safe_load(text)


def test_what_the_tool_writes_reads_back_the_same_both_ways():
    data = {"schema": 1, "filed": [
        {"url": "https://github.com/o/r/issues/1", "title": 'a "quoted" title: x, y # z',
         "covers": {"problems": ["p1", "p2"], "error": "not in index|KeyError: \\["},
         "rows": ["published:s:p1:auto:copasi:crash"], "kit": "", "n": 3, "none": None},
        {"url": "https://github.com/o/r/issues/2#issuecomment-9", "title": "Fröhlich"}]}
    text = "# a comment\n" + "\n".join(upstream.dump_value(data)) + "\n"
    assert upstream.parse_text(text) == data == yaml.safe_load(text)


def test_the_subset_reader_refuses_what_it_does_not_take():
    with pytest.raises(upstream.UpstreamError, match="JSON literal"):
        upstream.parse_text("schema: 1\ntitle: plain words\n", "f.yaml")
    with pytest.raises(upstream.UpstreamError, match="given twice"):
        upstream.parse_text('a: 1\na: 2\n', "f.yaml")


def test_a_registry_entry_needs_a_github_url_its_repo_and_no_twin():
    ok = {"url": "https://github.com/o/r/issues/1", "repo": "o/r"}
    assert upstream.filed_entries({"schema": 1, "filed": [ok]}) == [ok]
    for bad, msg in [({"url": "https://example.com/1"}, "GitHub issue"),
                     ({**ok, "repo": "o/other"}, "is not the URL's"),
                     ({**ok, "covers": {"problems": ["p"]}}, "about"),
                     ({**ok, "about": "x", "covers": {"engine": "x"}}, "takes only")]:
        with pytest.raises(upstream.UpstreamError, match=msg):
            upstream.filed_entries({"schema": 1, "filed": [bad]})
    with pytest.raises(upstream.UpstreamError, match="twice"):
        upstream.filed_entries({"schema": 1, "filed": [ok, ok]})
    assert upstream.repo_of("https://github.com/o/r/issues/7#issuecomment-1") == "o/r"


# --------------------------------------------------------------------------- #
# The ledger reads the registry
# --------------------------------------------------------------------------- #
def _repo(tmp_path, filed, attributions=None):
    (tmp_path / "published").mkdir()
    (tmp_path / "upstream").mkdir()
    (tmp_path / "upstream" / "filed.yaml").write_text(
        "\n".join(upstream.dump_value({"schema": 1, "filed": filed})) + "\n")
    if attributions is not None:
        (tmp_path / "published" / "attributions.yaml").write_text(yaml.safe_dump(attributions))
    return tmp_path / "published"


def test_a_filed_issue_covers_the_rows_it_matches(tmp_path):
    published = _repo(tmp_path, [
        {"url": "https://github.com/copasi/basico/issues/9", "repo": "copasi/basico",
         "title": "t", "about": "copasi", "covers": {"error": "not in index"}},
        {"url": "https://github.com/lanl/bngsim/issues/5#issuecomment-77",
         "repo": "lanl/bngsim", "kind": "comment", "title": "c", "about": "bngsim",
         "covers": {"problems": ["m1"]}},
        {"url": "https://github.com/o/r/issues/3", "repo": "o/r", "title": "no rows"}],
        {"schema": 1, "issues": [
            {"url": "https://github.com/copasi/basico/issues/9", "summary": "old",
             "about": "copasi", "problems": ["nothing"]},
            {"status": "check: what", "summary": "s", "about": "amici", "error": "x"}]})
    notes = attribution.load(published)
    assert [(i.url, i.about) for i in notes.issues] == [
        ("", "amici"), ("https://github.com/copasi/basico/issues/9", "copasi"),
        # A comment links the issue it is on.
        ("https://github.com/lanl/bngsim/issues/5", "bngsim")]
    row = {"engine": "copasi", "problem": "m1", "suite": "ode-sbml", "status": "crash",
           "error": "KeyError: \"['EGF'] not in index\""}
    out = attribution.annotate(notes, row)
    assert out["issue"] == "https://github.com/copasi/basico/issues/9"
    assert out["bngsim_issue"] == "https://github.com/lanl/bngsim/issues/5"


def test_a_screening_finding_takes_the_filed_issues_that_match_it(tmp_path):
    published = _repo(tmp_path, [
        {"url": "https://github.com/AMICI-dev/AMICI/issues/8", "repo": "AMICI-dev/AMICI",
         "title": "t", "about": "amici", "covers": {"error": "status -1"}},
        {"url": "https://github.com/lanl/bngsim/issues/6", "repo": "lanl/bngsim",
         "title": "t", "about": "bngsim", "covers": {"problems": ["bad"]}}],
        {"schema": 1, "screening": [
            {"suite": "ode-net", "problem": "osc", "model": "https://x/osc.bngl",
             "engine": "amici", "version": "1.1.0", "kind": "crash",
             "symptom": "AMICI simulation failed with status -1", "evidence": "e"},
            {"suite": "ode-sbml", "problem": "ok", "model": "https://x/ok.xml",
             "engine": "amici", "version": "1.1.0", "kind": "crash",
             "symptom": "something else", "evidence": "e"},
            {"suite": "ode-sbml", "problem": "bad", "model": "https://x/bad.xml",
             "engine": "bngsim", "version": "0.17.2", "kind": "crash", "symptom": "renames",
             "evidence": "e"}]})
    led = ledger.ledger(published, {}, attribution.load(published))
    assert {e["problem"]: e["issue"] for e in led["screening"]} == {
        "osc": ["https://github.com/AMICI-dev/AMICI/issues/8"], "ok": ["not filed yet"]}
    assert [e["issue"] for e in led["bngsim_own"]] == [["https://github.com/lanl/bngsim/issues/6"]]
    assert led["engines"] == [{"label": "AMICI 1.1.0", "failures": 2, "too_slow": 0,
                               "not_filed": 1, "to_check": 0}]


OWN_REPO = "https://github.com/lanl/bngsim-benchmarks/issues/"


def test_a_sensitivity_with_no_derivative_names_the_issue_that_explains_it():
    # Two classes of row where the quantity asked for does not exist at the point asked
    # for: the sensitivity RHS at t = 0 (AMICI fails identically) and an output point
    # that is exactly the breakpoint its parameter sets. Until the records say so
    # themselves, each row names #285 and the evidence beside it (#285, #280's sibling).
    notes = attribution.load(REPO / "published")
    issue = "https://github.com/lanl/bngsim-benchmarks/issues/285"

    def seen(suite, problem, engine, error):
        row = {"suite": suite, "problem": problem, "setting": "auto", "engine": engine,
               "status": "failed", "error": error}
        return attribution.annotate(notes, row).get("bngsim_issue")

    assert seen("settings-sens-sbml", "biomd0000000527", "bngsim-settings",
                "SimulationError: Forward sensitivity returned a non-finite value: 1 nan "
                "cell(s) at the first affected output point t=10") == issue
    assert seen("settings-sens-sbml", "biomd0000000719", "bngsim-settings",
                "SimulationError: CVODE integration failed at t=0.153000 with flag=-42 "
                "(CV_FIRST_SRHSFUNC_ERR)") == issue
    # The AMICI pair's row carries AMICI's own failure at the same point.
    assert seen("amici-sens-sbml", "biomd0000000451", "amici",
                "RuntimeError: AMICI simulation failed with status -42") == issue
    assert seen("amici-sens-sbml", "biomd0000000849", "amici",
                "SBMLException: SBML extensions are currently not supported!") == issue
    # Another model's unrelated failure is not explained by it.
    assert seen("settings-sens-sbml", "biomd0000000001", "bngsim-settings",
                "RuntimeError: something else") is None
    assert (REPO / "docs" / "evidence" / "sensitivity_without_a_derivative.md").is_file()


def test_filed_issues_live_in_the_registry_not_in_attributions():
    data = yaml.safe_load((REPO / "published" / attribution.FILE).read_text(encoding="utf-8"))
    # An issue filed in another project belongs in upstream/filed.yaml, which the ledger
    # reads; an issue in this repository -- about how we record a row rather than about
    # an engine -- has no kit and no place there, so a row may name it here.
    assert [i for i in data.get("issues") or []
            if i.get("url") and not str(i["url"]).startswith(OWN_REPO)] == []
    filed = {e["url"] for e in upstream.load_filed(REPO)}
    for s in data.get("screening") or []:
        if str(s.get("issue", "")).startswith("https://"):
            assert s["issue"].split("#")[0] in {u.split("#")[0] for u in filed}
    notes = attribution.load(REPO / "published")
    assert any(i.url for i in notes.issues)


# The rows a filed issue covered that no latest snapshot or screening finding holds any
# more, each with why. A row of the registry is either linked from the ledger or here.
GONE = {
    "published:ode-sbml:shear_stress_nitric_oxide_koo2013:auto:copasi:missing output":
        "the model left ode-sbml",
    "published:ode-sbml:insulin_signalling_oxidative_stress_smith2013:auto:amici:DIFF (attributed)":
        "the model left ode-sbml",
    "published:psa-net:bursty_autoregulated_gene_expression_lin2016:auto:run_network:crash":
        "BioNetGen 2.9.5's run_network runs it",
    "published:psa-net:prion_nucleated_polymerization_rubenstein2007_benchmark:auto:run_network:crash":
        "BioNetGen 2.9.5's run_network runs it",
}


def _row_key(row_id: str) -> tuple[str, ...]:
    """A ledger row's id without its section: a row that moved from a published
    snapshot to the screening findings (its model left the suite) is the same row."""
    return tuple(row_id.split(":")[1:])


def test_the_committed_ledger_links_what_the_registry_records():
    """Each row a filed issue covers is linked to it from the committed ledger, in
    whatever section holds the row now; a row no section holds is in GONE, saying why."""
    led = json.loads((REPO / "published" / ledger.JSON).read_text(encoding="utf-8"))
    links: dict[tuple[str, ...], set[str]] = {}
    for sec in ("published", "screening", "bngsim_own"):
        for e in led[sec]:
            row = _row_key(":".join([sec, e["suite"], e["problem"], e.get("setting") or "",
                                     e["engine"], e["kind"]]))
            links.setdefault(row, set()).update(u.split("#")[0] for u in e["issue"]
                                                if u.startswith("https://"))
    rows = []
    for e in upstream.load_filed(REPO):
        for row in e.get("rows") or []:
            rows.append(row)
            if _row_key(row) in links:
                assert e["url"].split("#")[0] in links[_row_key(row)], (e["url"], row)
                assert row not in GONE, f"{row} is in the ledger again: take it out of GONE"
            else:
                assert row in GONE, f"{row} ({e['url']}) is linked from no ledger row"
    assert set(GONE) <= set(rows), "GONE names a row no filed issue covers"
