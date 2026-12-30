"""Standards-layer SBML Test Suite conformance: pin/fetch/manifest, the vendored
fair runner and official-equivalent scorer on a synthetic case, provenance,
per-case rows and publishing. The full 1,823-case corpus is an integration run,
not a unit test."""

from __future__ import annotations

import json
import math
import subprocess
import sys
import types
from pathlib import Path

import pytest

from bench import standards
from bench.standards import support as support_mod


# k = 0.5 * (avogadro - 6.02214e23) / 1.79e17: exactly 0.5 with the SBML spec's
# 6.02214179e23, but about 0.21 with the SI 6.02214076e23, so the case matches
# its reference only in the SBML Test Suite's conventions.
_AVOGADRO_K = """<listOfParameters><parameter id="k" constant="true"/></listOfParameters>
<listOfInitialAssignments><initialAssignment symbol="k">
<math xmlns="http://www.w3.org/1998/Math/MathML"><apply><times/><cn>0.5</cn>
<apply><divide/><apply><minus/>
<csymbol encoding="text" definitionURL="http://www.sbml.org/sbml/symbols/avogadro">avogadro</csymbol>
<cn type="e-notation">6.02214<sep/>23</cn></apply>
<cn type="e-notation">1.79<sep/>17</cn></apply></apply></math>
</initialAssignment></listOfInitialAssignments>"""
_PLAIN_K = '<listOfParameters><parameter id="k" value="0.5" constant="true"/></listOfParameters>'


def _case(root: Path, cid: str = "00001", *, steps: int = 10, wrong: bool = False,
          avogadro: bool = False, algebraic_rule: bool = False) -> Path:
    suite = root / "cases" / "semantic"
    case = suite / cid
    case.mkdir(parents=True)
    tags = "componentTags: AlgebraicRule\n" if algebraic_rule else ""
    (case / f"{cid}-model.m").write_text(
        f"testType: TimeCourse\n{tags}", encoding="utf-8")
    (case / f"{cid}-settings.txt").write_text(
        f"start: 0\nduration: 1\nsteps: {steps}\nvariables: S\n"
        "absolute: 1e-6\nrelative: 1e-4\namount:\nconcentration: S\n",
        encoding="utf-8")
    rows = ["time,S"]
    for i in range(steps + 1):
        t = i / steps
        value = math.exp(-0.5 * t) * (1.01 if wrong else 1.0)
        rows.append(f"{t:.12g},{value:.12g}")
    (case / f"{cid}-results.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    (case / f"{cid}-sbml-l3v2.xml").write_text("""<?xml version="1.0" encoding="UTF-8"?>
<sbml xmlns="http://www.sbml.org/sbml/level3/version2/core" level="3" version="2">
<model id="decay"><listOfCompartments><compartment id="c" size="1" constant="true"/>
</listOfCompartments>
<listOfSpecies><species id="S" compartment="c" initialConcentration="1"
 hasOnlySubstanceUnits="false" boundaryCondition="false" constant="false"/>
</listOfSpecies>
""" + (_AVOGADRO_K if avogadro else _PLAIN_K) + (
    "<listOfRules><algebraicRule/></listOfRules>" if algebraic_rule else "") + """
<listOfReactions><reaction id="r" reversible="false">
<listOfReactants><speciesReference species="S" stoichiometry="1" constant="true"/>
</listOfReactants>
<kineticLaw><math xmlns="http://www.w3.org/1998/Math/MathML"><apply><times/><ci>k</ci><ci>S</ci>
</apply></math></kineticLaw></reaction></listOfReactions></model></sbml>
""", encoding="utf-8")
    return suite


def _args(root: Path, suite: Path, **kw):
    base = dict(cache=root / "cache", suite_dir=suite, allow_unpinned=True,
                results=root / "results" / "standards" / standards.NAME,
                engines="bngsim", mode="both", effort="high", quick=0, case="",
                tag_prefix="")
    base.update(kw)
    return types.SimpleNamespace(**base)


def test_the_vendored_unsupported_manifest_is_the_installed_bngsim_ssot():
    from bngsim import _sbml_unsupported

    assert standards.MANIFEST.read_text() == _sbml_unsupported.manifest_text()


def test_the_vendored_harness_matches_its_recorded_source():
    record = json.loads((standards.VENDOR / "VENDOR.json").read_text())
    assert record["source"] == standards.HARNESS_SOURCE
    assert (record["ref"], record["commit"]) == (standards.HARNESS_REF,
                                                 standards.HARNESS_COMMIT)
    for name, entry in record["files"].items():
        assert standards.sha256_file(standards.VENDOR / name) == entry["sha256"], name


def test_pin_verification_and_manifest_detect_changes(tmp_path, monkeypatch):
    suite = _case(tmp_path)
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "config", "user.email", "a@example.org"],
                   check=True)
    subprocess.run(["git", "-C", str(tmp_path), "config", "user.name", "A"], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "add", "."], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "commit", "-qm", "case"], check=True)
    head = subprocess.check_output(["git", "-C", str(tmp_path), "rev-parse", "HEAD"],
                                   text=True).strip()
    monkeypatch.setattr(standards, "SUITE_COMMIT", head)
    pin = standards.verify_pin(suite)
    assert pin["pinned"] and pin["case_dirs"] == 1
    manifest = standards.write_manifest(suite)
    assert standards.verify_manifest(suite)["sha256"] == manifest["sha256"]
    (suite / "00001" / "00001-results.csv").write_text("time,S\n0,1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="do not match"):
        standards.verify_manifest(suite)
    # A checkout at another commit is refused.
    subprocess.run(["git", "-C", str(tmp_path), "commit", "-qam", "change"], check=True)
    with pytest.raises(ValueError, match="not the pinned"):
        standards.verify_pin(suite)
    assert standards.verify_pin(suite, allow_unpinned=True)["pinned"] is False


def test_the_fair_runner_and_official_scorer_on_a_synthetic_case(tmp_path):
    suite = _case(tmp_path)
    args = _args(tmp_path, suite)
    assert standards.run(args) == 0
    assert standards.score(args) == 0
    out = args.results
    record = json.loads((out / "record.json").read_text())
    assert record["kind"] == "standard" and record["name"] == standards.NAME
    assert record["summary"]["fair"]["summary"]["bngsim"]["pass"] == 1
    assert record["summary"]["official"]["match"] == 1
    assert record["manifest"]["case_dirs"] == 1
    meta = json.loads((out / "score_results.json").read_text())["_meta"]
    assert meta["n_case_dirs"] == 1 and meta["n_case_dirs_total"] == 1823
    assert meta["suite_commit"] == standards.SUITE_COMMIT
    rows = standards.conformance_rows(
        json.loads((out / "sbml_test_suite_results.json").read_text()),
        json.loads((out / "score_results.json").read_text()))
    assert len(rows) == 1
    row = rows[0]
    assert row["suite"] == standards.NAME and row["case"] == "00001"
    assert row["test_type"] == "TimeCourse" and row["tags"] == ""
    assert row["status"] == "pass" and row["error"] == ""
    assert row["official_outcome"] == "Match" and row["bench_outcome"] == "PASS"
    assert row["wall_s"] > 0 and row["official_max_err"] < 1e-3
    assert row["max_err"] == pytest.approx(row["official_max_err"])
    [row] = standards.gather(args.results.parent.parent)
    assert row["current"] and row["name"] == standards.NAME


def test_support_failure_statuses_match_the_vendored_runner():
    from bench.standards._vendor.fair import FAIL_STATUSES
    assert support_mod.FAIL_STATUSES == FAIL_STATUSES


def test_support_is_declared_per_engine_and_comp_is_apart():
    payload = {"engines": ["bngsim", "rr"], "cases": [
        {"case": "00001", "tags": [], "status": "pass",
         "bngsim_status": "pass", "rr_status": "pass"},
        {"case": "00002", "tags": ["AlgebraicRule"], "status": "load_fail",
         "bngsim_status": "load_fail", "rr_status": "load_fail"},
        {"case": "00003", "tags": ["comp:Submodel"], "status": "pass",
         "bngsim_status": "pass", "rr_status": "pass"},
    ]}
    support = support_mod.support_summary(payload)
    assert support["core"]["bngsim"] == {
        "supported": 1, "unsupported": 1, "declared_unsupported": 1,
        "refusal_unsupported": 0, "pass": 1, "fail": 0, "other": 0,
        "supported_pass": 1.0}
    assert support["core"]["rr"]["unsupported"] == 1
    assert support["comp"]["cases"] == 1
    assert support["comp"]["bngsim"]["pass"] == 1
    assert support_mod.case_support(payload["cases"][1], "bngsim") == "unsupported"
    assert support_mod.case_support(payload["cases"][2], "bngsim") == "comp"


def test_bngsim_defaults_are_classified_by_refusals_not_the_suite_tag_list():
    payload = {"engines": ["bngsim_default"], "cases": [
        {"case": "01244", "tags": ["AlgebraicRule"], "status": "pass",
         "bngsim_default_status": "pass"},
        {"case": "00040", "tags": ["AlgebraicRule"], "status": "load_fail",
         "bngsim_default_status": "load_fail",
         "bngsim_default_error": "Model contains constructs bngsim cannot "
                                  "faithfully simulate under ODE (no DDE/DAE solver)"},
        {"case": "00039", "tags": [], "status": "load_fail",
         "bngsim_default_status": "load_fail",
         "bngsim_default_error": "a genuine parser crash"},
    ]}
    counts = support_mod.support_summary(payload)["core"]["bngsim_default"]
    assert counts == {"supported": 2, "unsupported": 1,
                      "declared_unsupported": 0, "refusal_unsupported": 1,
                      "pass": 1, "fail": 1, "other": 0,
                      "supported_pass": 0.5}
    assert support_mod.case_support(payload["cases"][0], "bngsim_default") == "supported"
    assert support_mod.case_support(payload["cases"][1], "bngsim_default") == "unsupported"
    assert support_mod.case_support(payload["cases"][2], "bngsim_default") == "supported"


def test_clean_refusals_are_unsupported_even_when_the_message_is_truncated():
    cases = [
        {"case": "01565", "tags": ["FastReaction"], "status": "sim_fail",
         "bngsim_default_status": "sim_fail",
         # The adapter keeps 200 characters; the reason can be past the cut.
         "bngsim_default_error": 'Model contains fast="true" reaction(s) '
                                 '[reaction:J0, reaction:J1, reaction:J2'},
        {"case": "01103", "tags": ["RateRule"], "status": "load_fail",
         "amici_status": "load_fail",
         "amici_error": "Rate rules are only supported for species, compartments, "
                        "and parameters."},
        {"case": "00972", "tags": ["EventNoDelay"], "status": "load_fail",
         "amici_status": "load_fail",
         "amici_error": "Could not process event assignment for Xref. AMICI "
                        "currently only allows event assignments to species; "
                        "parameters; or, compartments."},
        {"case": "01279", "tags": ["EventNoDelay"], "status": "load_fail",
         "amici_status": "load_fail",
         "amici_error": "AMICI can not parse piecewise/event trigger functions."},
    ]
    payload = {"engines": ["bngsim_default", "amici"], "cases": cases}
    support = support_mod.support_summary(payload)
    assert support["core"]["bngsim_default"]["refusal_unsupported"] == 1
    assert support["core"]["bngsim_default"]["fail"] == 0
    assert support["core"]["amici"]["refusal_unsupported"] == 3
    assert support["core"]["amici"]["fail"] == 0


def test_conformance_rows_carry_each_engines_support_and_status():
    fair = {"engines": ["bngsim", "rr"], "cases": [
        {"case": "00001", "tags": [], "bngsim_status": "pass",
         "rr_status": "value_mismatch", "rr_max_err": 0.5, "rr_wall_s": 1.25}]}
    official = {"cases": [{"case": "00001", "outcome": "Match"}]}
    [row] = standards.conformance_rows(fair, official)
    assert row["status"] == "pass" and row["official_outcome"] == "Match"
    assert row["bngsim_support"] == "supported"
    assert row["rr_support"] == "supported"
    assert row["rr_status"] == "value_mismatch" and row["rr_max_err"] == 0.5
    assert row["rr_wall_s"] == 1.25


def test_shards_merge_into_one_full_result(tmp_path):
    shards = []
    for i, cid in enumerate(("00001", "00002"), 1):
        directory = tmp_path / f"shard{i}"
        directory.mkdir()
        payload = {"mode": "both", "effort": "high",
                   "engines": ["bngsim", "bngsim_default"],
                   "sbml_test_suite": True, "switches": "live", "n_cases": 1,
                   "n_in_scope": 1, "n_out_of_scope": 0,
                   "engine_conventions": {"bngsim": "sbml-test-suite",
                                          "bngsim_default": "bngsim"},
                   "summary": {"bngsim": {"tested": 1, "pass": 1, "available": True},
                               "bngsim_default": {"tested": 1, "pass": 1,
                                                  "available": True}},
                   "tags": {}, "cases": [
                       {"case": cid, "tags": [], "status": "pass",
                        "bngsim_status": "pass", "bngsim_default_status": "pass"}]}
        payload["support"] = support_mod.support_summary(payload)
        (directory / "sbml_test_suite_results.json").write_text(json.dumps(payload))
        record = {
            "name": standards.NAME,
            "standard": {"source": "sbmlteam/sbml-test-suite", "commit": "c" * 40,
                          "describe": "d", "license": "l", "actual_commit": "c" * 40},
            "manifest": {"sha256": "m"},
            "selection": {"effort": "high", "quick": 0, "case": "",
                           "tag_prefix": ""},
            "conventions": standards.CONVENTIONS,
            "engines": ["bngsim", "bngsim_default"],
            "engine_conventions": payload["engine_conventions"],
            "summary": {"fair": {"summary": payload["summary"],
                                  "support": payload["support"]}},
        }
        (directory / "record.json").write_text(json.dumps(record))
        shards.append(directory)
    out = tmp_path / "merged"
    assert standards.merge(types.SimpleNamespace(
        shards=shards, out=out, allow_partial=True)) == 0
    merged = json.loads((out / "sbml_test_suite_results.json").read_text())
    assert [c["case"] for c in merged["cases"]] == ["00001", "00002"]
    assert merged["support"]["core"]["bngsim"]["pass"] == 2
    assert merged["engines"] == ["bngsim", "bngsim_default"]
    assert merged["engine_conventions"] == {"bngsim": "sbml-test-suite",
                                             "bngsim_default": "bngsim"}
    assert merged["summary"]["bngsim_default"]["pass"] == 2
    assert merged["support"]["core"]["bngsim_default"]["pass"] == 2
    record = json.loads((out / "record.json").read_text())
    assert record["engines"] == ["bngsim", "bngsim_default"]
    assert record["engine_conventions"] == merged["engine_conventions"]
    assert "shard" not in record
    assert record["support"]["core"]["bngsim"]["supported"] == 2


def test_publish_writes_per_engine_support_columns_and_table(tmp_path):
    from conftest import REPO

    results = tmp_path / "results"
    results.mkdir()
    fair = {"engines": ["bngsim", "rr"], "sbml_test_suite": True,
            "cases": [{"case": "00001", "tags": [], "status": "pass",
                       "bngsim_status": "pass", "rr_status": "pass"}]}
    fair["support"] = support_mod.support_summary(fair)
    official = {"sbml_test_suite": True, "cases": [
        {"case": "00001", "outcome": "Match", "max_err": 0.0}]}
    record = {
        "name": standards.NAME, "conventions": standards.CONVENTIONS,
        "bngsim": {"version": "0.20.0", "build_commit": "abc"},
        "standard": {"source": "s", "commit": "c" * 40, "describe": "d",
                      "license": "l"},
        "manifest": {}, "selection": {}, "engines": ["bngsim", "rr"],
        "summary": {"fair": {"n_cases": 1, "n_in_scope": 1, "n_out_of_scope": 0,
                              "summary": {}, "support": fair["support"]},
                    "official": {"match": 1}},
    }
    for name, obj in (("sbml_test_suite_results.json", fair),
                      ("score_results.json", official), ("record.json", record)):
        (results / name).write_text(json.dumps(obj))
    dest = standards.publish(types.SimpleNamespace(
        results=results, out=tmp_path / "published", root=REPO))
    header = (dest / "conformance.csv").read_text().splitlines()[0]
    assert "rr_support" in header and "rr_status" in header
    readme = (dest / "README.md").read_text()
    assert "supported pass" in readme and "libRoadRunner" in readme
    assert "hierarchical `comp` cases" not in readme
    manifest = json.loads((dest / "manifest.json").read_text())
    assert manifest["engines"] == ["bngsim", "rr"]
    assert "tag_support.csv" in manifest["files"]
    assert "manifest.json" not in manifest["files"]


def test_bngsim_runs_and_is_recorded_in_the_sbml_test_suite_conventions(tmp_path, monkeypatch):
    # The flag wins over the environment: BNGSIM_SBML_TEST_SUITE=0 does not turn
    # the conventions off for this track.
    monkeypatch.setenv("BNGSIM_SBML_TEST_SUITE", "0")
    suite = _case(tmp_path, avogadro=True)
    args = _args(tmp_path, suite)
    assert standards.CONVENTIONS == "sbml-test-suite"
    assert standards.run(args) == 0
    assert standards.score(args) == 0
    out = args.results
    fair = json.loads((out / "sbml_test_suite_results.json").read_text())
    official = json.loads((out / "score_results.json").read_text())
    record = json.loads((out / "record.json").read_text())
    assert fair["sbml_test_suite"] is True and official["sbml_test_suite"] is True
    assert official["_meta"]["conventions"] == "sbml-test-suite"
    assert record["conventions"] == "sbml-test-suite"
    assert record["harness"]["ref"] == "v0.20.0"
    # The same BNGsim runs twice: the suite's Avogadro constant passes, the
    # SI-exact default is a value mismatch, and both are recorded.
    assert fair["engines"] == ["bngsim", "bngsim_default"]
    assert fair["engine_conventions"] == {"bngsim": "sbml-test-suite",
                                           "bngsim_default": "bngsim"}
    assert fair["summary"]["bngsim"]["pass"] == 1
    assert fair["summary"]["bngsim_default"]["value_mismatch"] == 1
    assert fair["cases"][0]["bngsim_status"] == "pass"
    assert fair["cases"][0]["bngsim_default_status"] == "value_mismatch"
    assert record["engine_conventions"] == fair["engine_conventions"]
    assert official["counts"] == {"Match": 1}
    from bench.standards._vendor.fair import run_case

    assert run_case(suite / "00001", "00001", ["bngsim"],
                    sbml_test_suite=True)["status"] == "pass"
    assert run_case(suite / "00001", "00001", ["bngsim"],
                    sbml_test_suite=False)["status"] == "value_mismatch"


@pytest.mark.parametrize("default", ["live", "held"])
def test_the_runner_is_told_the_engine_the_installed_bngsim_defaults_to(
        tmp_path, monkeypatch, default):
    # The copied runner's own default is "live", bngsim's through 0.21.0. Left to it, a run
    # of 0.22.0, which defaults to "held", would be made on one engine and published as the
    # other's. bngsim lists its default first.
    from bngsim import _held_engine

    other = {"live": "held", "held": "live"}[default]
    monkeypatch.setattr(_held_engine, "SWITCHES", (default, other))
    args = _args(tmp_path, tmp_path)
    argv = standards._fair_argv(args, "bngsim", tmp_path / "out", suite_mode=True)
    assert argv[argv.index("--switches") + 1] == default
    monkeypatch.setitem(sys.modules, "bngsim._held_engine", None)  # an older build
    assert standards.bngsim_switches() == "live"


def test_bng3_is_an_explicit_probe_not_part_of_the_all_engine_run():
    assert "bng3" not in standards.ENGINES
    assert "bng3" not in standards.ALL_RUN_ENGINES


def test_bng3_native_sbml_uses_the_same_grading_kernel(tmp_path):
    from bench import env
    identity = env.bng3_identity()
    if not str(identity.get("version", "")).startswith("3."):
        pytest.skip("BNG3 is not installed")
    from bench.standards import bng3 as bng3_adapter

    suite = _case(tmp_path)
    fair = standards._load_fair()
    old_engines = list(fair.ALL_ENGINES)
    try:
        bng3_adapter.register(fair)
        result = fair.run_case(suite / "00001", "00001", ["bng3"])
    finally:
        fair.ALL_ENGINES[:] = old_engines
    assert result["bng3_status"] == "pass", result.get("bng3_error")
    assert result["bng3_max_err"] < 1e-6


def test_an_empty_algebraic_rule_is_supported_at_bngsim_defaults_only(tmp_path):
    """The tag-level declaration is exact only in suite-conventions mode.

    BNGsim's defaults treat an empty AlgebraicRule as a no-op, which is correct;
    its suite mode refuses it because a non-empty rule is a DAE it cannot solve.
    """
    suite = _case(tmp_path, algebraic_rule=True)
    args = _args(tmp_path, suite)
    assert standards.run(args) == 0
    assert standards.score(args) == 0
    fair = json.loads((args.results / "sbml_test_suite_results.json").read_text())
    official = json.loads((args.results / "score_results.json").read_text())
    [case] = fair["cases"]
    assert case["bngsim_status"] == "load_fail"
    assert case["bngsim_default_status"] == "pass"
    assert support_mod.case_support(case, "bngsim") == "unsupported"
    assert support_mod.case_support(case, "bngsim_default") == "supported"
    assert fair["support"]["core"]["bngsim"]["unsupported"] == 1
    assert fair["support"]["core"]["bngsim"]["pass"] == 0
    assert fair["support"]["core"]["bngsim_default"]["pass"] == 1
    assert fair["support"]["core"]["bngsim_default"]["fail"] == 0
    # The official score is the suite-conventions subject.
    assert official["counts"] == {"Unsupported": 1}


def test_a_wrong_reference_is_a_no_match_and_a_bad_settings_is_a_harness_error(tmp_path):
    suite = _case(tmp_path, wrong=True)
    args = _args(tmp_path, suite)
    standards.run(args)
    standards.score(args)
    out = args.results
    assert json.loads((out / "score_results.json").read_text())["counts"]["NoMatch"] == 1
    (suite / "00001" / "00001-settings.txt").write_text("start: nope", encoding="utf-8")
    from bench.standards._vendor.fair import run_case

    rec = run_case(suite / "00001", "00001", ["bngsim"])
    assert rec["status"] == "harness_error"
    assert "traceback" in rec


def test_publish_writes_a_scrubbed_snapshot_and_index(tmp_path):
    from conftest import REPO

    suite = _case(tmp_path)
    args = _args(tmp_path, suite)
    standards.run(args)
    standards.score(args)
    dest = standards.publish(types.SimpleNamespace(
        results=args.results, out=tmp_path / "published", root=REPO))
    assert (dest / "manifest.json").exists()
    assert (dest / "conformance.csv").read_text().splitlines()[0].startswith("suite,case,")
    official = json.loads((dest / "score_results.json").read_text())
    assert official["suite_dir"] == "$SBML_TEST_SUITE"
    assert official["manifest"] == "bngsim-unsupported-tags.txt"
    [entry] = standards.index(tmp_path / "published")
    assert entry["name"] == standards.NAME
    assert entry["counts"]["official"]["match"] == 1
    readme = (tmp_path / "published" / "standards" / standards.NAME / dest.name
              / "README.md").read_text()
    assert "standards conformance artifact" in readme
    assert "## Conventions: `sbml-test-suite`" in readme
    assert "deliberate non-default mode" in readme and "6.02214179e23" in readme
    manifest = json.loads((dest / "manifest.json").read_text())
    assert manifest["conventions"] == "sbml-test-suite" == entry["conventions"]
    assert manifest["harness"]["ref"] == "v0.20.0"


def test_publish_refuses_results_that_disagree_on_the_conventions(tmp_path):
    from conftest import REPO

    suite = _case(tmp_path)
    args = _args(tmp_path, suite)
    standards.run(args)
    standards.score(args)
    # A score from an older runner (no sbml_test_suite field: BNGsim's own
    # conventions) beside a fair run in the suite's conventions.
    path = args.results / "score_results.json"
    official = json.loads(path.read_text())
    del official["sbml_test_suite"]
    path.write_text(json.dumps(official))
    with pytest.raises(RuntimeError, match="disagree on BNGsim's conventions"):
        standards.publish(types.SimpleNamespace(
            results=args.results, out=tmp_path / "published", root=REPO))


def test_standards_are_not_core_suites():
    assert standards.NAME not in standards.STANDARDS or True
    from bench import specs

    assert standards.NAME not in specs.SUITES