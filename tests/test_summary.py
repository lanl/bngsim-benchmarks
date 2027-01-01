"""The generated summaries of published/: every snapshot's README.md, the index
(published/README.md, index.json), and the guard that they match the committed data."""

from __future__ import annotations

import csv
import json
import re
import shutil
from pathlib import Path

import pytest
from conftest import BNGSIM, REPO
from test_publish import _edit, _member_jobs
from test_staleness import AFTER, NEXT, PIN, published

from bench import cli, plots, specs, staleness, summary
from bench import jobs as jobs_mod

PUBLISHED = REPO / "published"


def pages_text(idx, published=None) -> str:
    """Every generated Markdown page of an index as one text: the sections of the old
    results page are now spread over README.md, correctness.md, timing.md and
    status.md (``summary.pages``)."""
    return "\n".join(text for name, text in summary.pages(idx, published).items()
                     if name.endswith(".md"))


def test_every_committed_summary_is_what_the_committed_data_generates():
    """The guard: each snapshot's CSVs from its job records and its README.md from its
    manifest and CSVs, and the index from the snapshots, problems/, the code and the
    bngsim release index.json records. A spec, a snapshot or the code that changes
    without its summaries fails here."""
    problems = specs.load_all(REPO / "problems")
    files = summary.generated(PUBLISHED, problems, jobs_mod.jobs_for(problems),
                              release=summary.recorded_release(PUBLISHED), root=REPO)
    # Each snapshot's CSVs (its capability's extra ones too) and README; the index
    # (README, json); the ledger (md, json).
    from bench.publish import extra_csvs

    snaps = [p for v in summary.snapshots(PUBLISHED).values() for p in v]
    extra = sum(len(extra_csvs(specs.SUITES[p.parent.name][0])) for p in snaps)
    # The sweep figures with data; the two parameter-sharding figures, with a
    # sharding snapshot.
    idx = json.loads(files[PUBLISHED / summary.INDEX_JSON])
    n_figures = len(plots.available(PUBLISHED, summary.page_release(idx)))
    n_figures += 2 if list((PUBLISHED / "sharding").glob("*/sharding.csv")) else 0
    # The pages beside the front page (correctness, timing, status, glossary, the
    # HTML report and the summary figure).
    assert len(files) == 3 * len(snaps) + extra + 4 + n_figures + len(summary.PAGES)
    stale = [str(p.relative_to(REPO)) for p in summary.differing(files)]
    assert not stale, ("these generated files do not match the committed data; run "
                       "`pixi run bench publish --index --offline` and commit them: "
                       + ", ".join(stale))


def test_the_index_lists_every_suite_with_a_description():
    assert set(summary.DESCRIPTIONS) == set(specs.SUITES)
    idx = json.loads((PUBLISHED / summary.INDEX_JSON).read_text())
    assert [e["suite"] for e in idx["suites"]] == list(specs.SUITES)
    for e in idx["suites"]:
        assert (e["snapshot"] is None) == (e["status"] == staleness.NOT_PUBLISHED)


def test_the_index_lists_every_published_sweep():
    idx = json.loads((PUBLISHED / summary.INDEX_JSON).read_text())
    expected = {p.parent.relative_to(PUBLISHED).as_posix()
                for p in PUBLISHED.glob("sweeps/*/bngsim-*/provenance.json")}
    assert {e["snapshot"] for e in idx["sweeps"]} == expected
    assert [e["sweep"] for e in idx["sweeps"]] == sorted(e["sweep"] for e in idx["sweeps"])
    for e in idx["sweeps"]:
        assert (PUBLISHED / e["snapshot"] / "summary.md").is_file()
        assert (PUBLISHED / e["snapshot"] / "rows.csv").is_file()
        assert e["outcomes"]
    rr = next(e for e in idx["sweeps"] if e["sweep"] == "rr-sbml")
    assert rr["corpus"]["name"] == "biomodels" and rr["corpus"]["n_models"] == 992
    assert 0 < rr["timed"] <= rr["outcomes"]["PASS"]
    assert all(e["figure"] for e in idx["sweeps"])


def test_targeted_partial_sweeps_do_not_replace_the_full_snapshot(tmp_path):
    """A LAPACK/routing pilot is extra evidence, not the corpus figure's data."""
    for build, partial, label in [
        ("bngsim-0.19.0-a8bc81b4e217", False, "full"),
        ("bngsim-0.19.0-ffffffffffff", True, "targeted"),
    ]:
        snap = tmp_path / "sweeps" / "rr-sbml" / build
        snap.mkdir(parents=True)
        (snap / "provenance.json").write_text(json.dumps({
            "sweep": "rr-sbml", "title": "t", "partial": partial,
            "bngsim": {"version": "0.19.0", "build_commit": build[8:]},
            "corpus": {"name": "biomodels", "n_models": 992},
            "rows": 1, "timed": 1, "untimed": 0,
        }))
        (snap / "rows.csv").write_text(f"model,outcome\n{label},PASS\n")
        (snap / "summary.md").write_text("summary\n")
    assert [r["model"] for r in plots._rows(tmp_path, "rr-sbml")] == ["full"]
    entries = summary.sweeps_index(tmp_path)
    assert [e["snapshot"] for e in entries] == [
        "sweeps/rr-sbml/bngsim-0.19.0-a8bc81b4e217",
        "sweeps/rr-sbml/bngsim-0.19.0-ffffffffffff",
    ]
    assert entries[0]["figure"] == "rr-parity.svg"
    assert entries[1]["figure"] == "lapack-routing.svg"


def test_every_shown_suite_has_its_tables_on_the_correctness_and_timing_pages():
    idx = json.loads((PUBLISHED / summary.INDEX_JSON).read_text())
    files = summary.pages(idx, PUBLISHED)
    timing, correctness = files["timing.md"], files["correctness.md"]
    for e in idx["suites"]:
        if not e.get("shown"):
            continue
        assert f"\n### {e['suite']}\n" in correctness
        assert f"({e['snapshot']}/README.md)" in timing
    # One time per cell, in readable units, the fastest in bold; a short model label
    # linking to its file, the id the link's title.
    assert ("| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI | "
            "BioNetGen 3 |") in timing
    from test_present import _seconds, assert_fastest_in_bold

    rows = [r for r in timing.split("\n## Sweeps", 1)[0].splitlines() if r.startswith("| [")]
    for row in rows:
        assert_fastest_in_bold(row)
    assert any(_seconds(c) for r in rows for c in r.split(" | "))
    assert "[Kirsch 2020 (binding)](https://raw.githubusercontent.com/" in correctness
    # A time with no number says why in a word (a whole fit BioNetGen did not finish
    # within the job's limit: too slow), never a blank.
    for row in rows:
        for cell in row.strip().strip("|").split(" | ")[1:]:
            assert cell.strip(), row
    # fit-net's best objectives are on the correctness page.
    assert re.search(r"\| Kirsch 2020 \(binding\) \| [0-9.]+ \| [0-9.]+ \|", correctness)
    # A reference with no answer says how it failed (pinned on made-up rows in
    # test_each_simulators_result_on_a_job); here only that the table has answers.
    assert "| ✓ |" in correctness
    # The model's id does not take a column of its own.
    assert "| fit_p38atf2_binding_kirsch2020 |" not in timing + correctness
    # A synthetic index has no snapshots to read and stays self-contained.
    assert "## Suites" not in pages_text(
        {"bngsim_release": {}, "skipped_releases": {}, "provisional_releases": {},
         "suites": [], "standards": [], "sweeps": []})


def test_a_figures_caption_names_its_sweeps_in_the_order_of_its_panels():
    # plots.PANELS is what a caption follows (present.figure_sweeps); each committed
    # figure's panel titles, "(a) rr-net: ...", say the order its maker drew them in.
    from bench import present

    for path in sorted((PUBLISHED / "sweeps" / plots.FIGURE_DIR).glob("*.svg")):
        titles = re.findall(r"<!-- \([a-z]\) ([a-z0-9_-]+)", path.read_text(encoding="utf-8"))
        drawn = list(dict.fromkeys(titles))
        if drawn:
            assert drawn == list(plots.PANELS[path.name]), path.name
    entries = [{"sweep": s, "figure": "settings.svg"}
               for s in sorted(plots.PANELS["settings.svg"]) + ["settings-new"]]
    assert present.figure_sweeps("settings.svg", entries) == [
        *plots.PANELS["settings.svg"], "settings-new"]


def test_the_amici_figure_distinguishes_plain_ode_from_sensitivity_sweeps():
    files = plots.generated(PUBLISHED)
    text = files[PUBLISHED / "sweeps" / plots.FIGURE_DIR / "amici-parity.svg"]
    assert "plain ODE" in text
    assert "forward sensitivities" in text
    assert "AMICI warm solve (s)" in text
    assert "AMICI warm sensitivity solve (s)" in text
    for name in ("amici-sens-net", "amici-sens-sbml", "amici-sens-antimony"):
        assert name in text
    # Every panel has points: the plain-ODE row is not left empty while the
    # dedicated plain-ODE sweeps are unpublished.
    assert "no paired timings" not in text


def test_the_sweep_figures_say_where_a_time_includes_start_up():
    files = plots.generated(PUBLISHED)
    legacy = files[PUBLISHED / "sweeps" / plots.FIGURE_DIR / "legacy-parity.svg"]
    free = files[PUBLISHED / "sweeps" / plots.FIGURE_DIR / "network-free.svg"]
    # run_network and standalone NFsim start a new process for each run.
    assert legacy.count("start-up included") == 3
    assert free.count("start-up included") == 1
    idx = json.loads((PUBLISHED / summary.INDEX_JSON).read_text())
    readme = pages_text(idx)
    assert ("Where an axis label says start-up included, the simulator was started as a new "
            "process for each run, and its time includes that start-up.") in readme
    # A settings sweep can time more models than agree, and the table says why.
    assert "In a settings sweep, a model is still timed when one alternative" in readme


def test_the_structure_figure_plots_bngsims_species_count_for_every_corpus():
    # The network-free corpus records no species count of its own, only BNGsim's.
    rows = [{"outcome": "PASS", "species": "", "bngsim_species": "4",
             "jacobian_density": "0.5"},
            {"outcome": "PASS", "species": "12", "bngsim_species": "20",
             "jacobian_density": "0.155"}]
    assert plots._structure_points(rows) == [(4.0, 0.5), (20.0, 0.155)]
    text = plots.generated(PUBLISHED)[PUBLISHED / "sweeps" / plots.FIGURE_DIR / "structure.svg"]
    assert "no finite-network Jacobian data" not in text


def test_a_suite_table_has_no_column_for_a_simulator_that_never_applies():
    idx = json.loads((PUBLISHED / summary.INDEX_JSON).read_text())
    timing = summary.pages(idx, PUBLISHED)["timing.md"]
    sens_sbml = timing[timing.index("\n### sens-sbml:"):]
    sens_sbml = sens_sbml[:sens_sbml.index("\n### ", 1)]
    # COPASI does not apply to any sens-sbml model.
    assert "| model | BNGsim | libRoadRunner | AMICI |" in sens_sbml
    # A simulator that applies to some members keeps its column.
    sens_net = timing[timing.index("\n### sens-net:"):]
    assert "| model | BNGsim | BioNetGen 2 (run_network) | COPASI | AMICI |" in sens_net


def _sweep_rows(published: Path, sweep: str, rows: list[dict[str, str]], *,
                partial: bool = False, version: str = "0.20.0",
                build: str = "bngsim-x") -> None:
    snap = published / "sweeps" / sweep / build
    snap.mkdir(parents=True)
    (snap / "provenance.json").write_text(json.dumps(
        {"sweep": sweep, "partial": partial, "bngsim": {"version": version}}))
    keys = list(dict.fromkeys(k for row in rows for k in row))
    lines = [",".join(keys)] + [",".join(row.get(k, "") for k in keys) for row in rows]
    (snap / "rows.csv").write_text("\n".join(lines) + "\n")


def test_the_copasi_sweep_has_its_own_figure(tmp_path):
    ok = {"outcome": "PASS", "timing": "PASS",
          "other_solve_s": "0.2", "bngsim_solve_s": "0.1"}
    _sweep_rows(tmp_path, "copasi-sbml", [ok])
    assert plots.figure_for("copasi-sbml") == "copasi-parity.svg"
    files = plots.generated(tmp_path)
    path = tmp_path / "sweeps" / plots.FIGURE_DIR / "copasi-parity.svg"
    assert set(files) == {path}
    assert "copasi-sbml" in files[path]
    assert "COPASI warm solve (s)" in files[path]


def test_the_scipy_sweeps_share_a_figure(tmp_path):
    ok = {"outcome": "PASS", "timing": "PASS",
          "other_solve_s": "0.2", "bngsim_solve_s": "0.1"}
    _sweep_rows(tmp_path, "scipy-net", [ok])
    _sweep_rows(tmp_path, "scipy-bngsim-rhs-net", [ok])
    files = plots.generated(tmp_path)
    path = tmp_path / "sweeps" / plots.FIGURE_DIR / "scipy-parity.svg"
    assert set(files) == {path}
    # One panel each, named by whose equations SciPy solves and with which of its solvers.
    for text in ("scipy-net: equations in NumPy", "scipy-bngsim-rhs-net: BNGsim's equations",
                 "SciPy solve_ivp warm solve (s)", "SciPy odeint warm solve (s)"):
        assert text in files[path]
    assert "scan" not in files[path]
    # The scan sweeps get a second row of panels once one of them is published.
    _sweep_rows(tmp_path, "scipy-scan-net", [ok])
    text = plots.generated(tmp_path)[path]
    assert "scipy-scan-net: equations in NumPy" in text and "scipy-net: equations" in text
    assert "SciPy solve_ivp solve, new parameters each (s)" in text


def test_the_scipy_sweeps_are_told_apart_in_the_results_table(tmp_path):
    from bench import present

    pairs = {sweep: (column, what) for sweep, column, _, _, what in present.SWEEP_PAIRS}
    assert pairs["scipy-net"][0] == pairs["scipy-bngsim-rhs-net"][0] == "scipy"
    assert "NumPy" in pairs["scipy-net"][1]
    assert "BNGsim's equations" in pairs["scipy-bngsim-rhs-net"][1]
    for scan in ("scipy-scan-net", "scipy-bngsim-rhs-scan-net"):
        assert pairs[scan][0] == "scipy" and "new parameters" in pairs[scan][1]
    assert present.COLUMNS["scipy"] == "SciPy" and "SciPy" in present.KEY


def test_the_amici_figure_plots_plain_ode_from_the_sensitivity_sweeps_until_its_own(
        tmp_path):
    ok = {"outcome": "PASS", "timing": "PASS"}
    _sweep_rows(tmp_path, "amici-sens-net", [
        {"model": "a", **ok, "plain_checked": "True", "other_solve_s": "2.0",
         "bngsim_solve_s": "0.5", "other_ode_solve_s": "0.04", "bngsim_ode_solve_s": "0.01"},
        # A plain solve that was not checked against its sensitivity solve is left out.
        {"model": "b", **ok, "plain_checked": "False", "other_solve_s": "3.0",
         "bngsim_solve_s": "1.0", "other_ode_solve_s": "0.05", "bngsim_ode_solve_s": "0.02"},
    ])
    # The sensitivity sweep's plain solves fill the plain-ODE row; its own solves, the
    # sensitivity row.
    assert plots._amici_plain(tmp_path, "net") == ("amici-sens-net, plain solves",
                                                   [(0.04, 0.01)])
    text = plots._amici(tmp_path)
    assert "amici-sens-net, plain solves" in text
    assert "Where no plain-ODE sweep is published" in text
    # Only the two other corpora's panels are empty.
    assert text.count("no paired timings") == 4
    # Once the plain-ODE sweep is published, it takes the row over.
    _sweep_rows(tmp_path, "amici-ode-net", [
        {"model": "a", **ok, "other_solve_s": "0.03", "bngsim_solve_s": "0.02"}])
    assert plots._amici_plain(tmp_path, "net") == ("amici-ode-net", [(0.03, 0.02)])
    text = plots._amici(tmp_path)
    assert "amici-ode-net" in text
    assert "amici-sens-net, plain solves" not in text
    assert "Where no plain-ODE sweep is published" not in text


def test_a_figure_plots_only_the_sweeps_the_page_lists(tmp_path):
    """The page's sweep table lists the full snapshots of the page's release, so the
    figures plot those and nothing else: not a pilot (a partial snapshot), even with
    no full snapshot published yet, and not an older release's snapshot."""
    ok = {"outcome": "PASS", "timing": "PASS"}
    _sweep_rows(tmp_path, "amici-sens-net", [
        {"model": "a", **ok, "plain_checked": "True", "other_solve_s": "2.0",
         "bngsim_solve_s": "0.5", "other_ode_solve_s": "0.04", "bngsim_ode_solve_s": "0.01"}])
    # A pilot of the plain-ODE sweep, on a sample of its corpus.
    _sweep_rows(tmp_path, "amici-ode-net", [
        {"model": "a", **ok, "other_solve_s": "0.03", "bngsim_solve_s": "0.02"}],
        partial=True)
    assert plots._rows(tmp_path, "amici-ode-net") == []
    assert plots._amici_plain(tmp_path, "net") == ("amici-sens-net, plain solves",
                                                   [(0.04, 0.01)])
    assert "amici-ode-net" not in plots._amici(tmp_path)
    # A pilot alone draws no figure.
    _sweep_rows(tmp_path, "rr-net", [
        {"model": "a", **ok, "other_solve_s": "0.03", "bngsim_solve_s": "0.02"}],
        partial=True)
    assert "rr-parity.svg" not in plots.available(tmp_path)
    # An older release's full snapshot is left out of the page's release's figures.
    _sweep_rows(tmp_path, "rm-nfsim", [{"model": "a", **ok}], version="0.19.0")
    assert "network-free.svg" in plots.available(tmp_path)
    assert plots.available(tmp_path, "0.20.0") == ["amici-parity.svg"]
    assert plots._rows(tmp_path, "rm-nfsim", "0.20.0") == []
    assert set(plots.generated(tmp_path, "0.20.0")) == {
        tmp_path / "sweeps" / plots.FIGURE_DIR / "amici-parity.svg"}


def test_the_sweep_figures_are_generated_and_embedded():
    files = plots.generated(PUBLISHED)
    # A figure is drawn once a full sweep of its has data.
    assert set(files) == {PUBLISHED / "sweeps" / plots.FIGURE_DIR / name
                          for name in plots.available(PUBLISHED)}
    for path, text in files.items():
        assert "<svg" in text and "</svg>" in text, path
    # Every panel names its source sweep, and the parity figures name the
    # reference engine rather than a generic "reference".
    for sweep, name in plots.FIGURE_FOR.items():
        path = PUBLISHED / "sweeps" / plots.FIGURE_DIR / name
        if path in files and plots._rows(PUBLISHED, sweep):
            assert sweep in files[path], (sweep, name)
    rr = (PUBLISHED / "sweeps" / plots.FIGURE_DIR / "rr-parity.svg")
    amici = (PUBLISHED / "sweeps" / plots.FIGURE_DIR / "amici-parity.svg")
    assert "libRoadRunner warm solve (s)" in files[rr]
    assert "AMICI warm solve (s)" in files[amici]
    assert "reference warm solve (s)" not in files[rr] + files[amici]
    idx = json.loads((PUBLISHED / summary.INDEX_JSON).read_text())
    readme = pages_text(idx)
    # sweeps.md shows the figures, then the table of the sweeps they plot. Only the
    # shown release's sweeps are drawn: a sweep of an older bngsim is named on the
    # front page as not yet run with it, not plotted.
    version = (idx.get("shown_release") or {}).get("version")
    shown = {e["figure"] for e in idx["sweeps"] if e.get("figure") and not e.get("partial")
             and (e.get("bngsim") or {}).get("version") == version}
    assert shown
    for name in shown:
        assert f"![{plots.FIGURES[name]}](sweeps/{plots.FIGURE_DIR}/{name})" in readme
    page = summary.pages(idx)["sweeps.md"]
    assert page.index("## Figures") < page.index("![") < page.index("| sweep | corpus")

def test_every_committed_csv_row_names_its_setting():
    for paths in summary.snapshots(PUBLISHED).values():
        for p in paths:
            snap = summary.read_snapshot(p)
            jobs = {(j["problem"], j["job_id"].split("/")[3]) for j in snap.manifest["jobs"]}
            for row in snap.correctness + snap.timing:
                assert (row["problem"], row["setting"]) in jobs, (p, row["problem"])


# --------------------------------------------------------------------------- #
# A snapshot's README
# --------------------------------------------------------------------------- #
def _snapshot(spec_data, write_spec, tmp_path, edit=None):
    return published(tmp_path, spec_data, write_spec, edit)


def test_publish_writes_the_snapshot_readme_from_its_own_files(spec_data, write_spec,
                                                               tmp_path):
    _, _, dest = _snapshot(spec_data, write_spec, tmp_path)
    text = (dest / "README.md").read_text()
    assert text == summary.snapshot_readme(summary.read_snapshot(dest))
    assert text.startswith(f"# ode-net: bngsim {PIN} ({BNGSIM.build_commit})\n")
    for line in (f"- BNGsim: {PIN}, build {BNGSIM.build_commit}",
                 "- Environment: BioNetGen 2 distribution 2.9.3, libRoadRunner 2.11.0, "
                 "COPASI 4.48.311, "
                 "AMICI 1.1.0",
                 "- Harness: bench 0.1.0 at commit cccccccccccc",
                 "- Timing node: Some CPU @ 2.10GHz, x86_64, Linux",
                 "- Published: 2026-11-23 12:00 UTC"):
        assert line in text.splitlines()
    # BNGsim's own result leads; the outcome codes stay in the CSV, and are named.
    assert text.index("## BNGsim's result") < text.index("## Correctness")
    assert "- **BNGsim correct: 10 of 10** (10 with every reference agreeing)" in text
    assert "- **BNGsim wrong: 0**" in text and "- **BNGsim declines: 0**" in text
    assert "The outcome codes are in correctness.csv: 10 PASS." in text
    # A reference that timed out is the reference's failure, listed once per member
    # under its own heading, with an upstream issue or "not filed yet".
    assert ("| COPASI 4.48.311 | 1 | model_01 | too slow | no result within the 3600 s "
            "per-engine budget | not filed yet |") in text
    assert text.count("| too slow | no result within the 3600 s") == 10
    assert "10 failures, each the reference's own, not BNGsim's: COPASI 4.48.311 10 (10 not "\
        "filed yet)." in text
    # Absolute times; the speedup only derived from them.
    # BNGsim's own pre-sim (codegen + load), as a reference's; BNG2.pl's network
    # generation, every engine's input, beside it and in neither.
    assert ("| 1 | model_01 | 5 | netgen 1.00 | bngsim | 2.10 | 0.0500 | 3.15 | 0.500 | "
            "0.400–0.600 |") in text
    assert ("|  |  |  |  | roadrunner | 3.00 | 0.100 | 4.10 | 0.800 | 0.700–0.900 |"
            ) in text
    assert "| 1 | model_01 | 1.6 |" in text  # roadrunner / bngsim = 0.8 / 0.5


def test_a_diff_a_withheld_timing_and_a_reference_that_does_not_apply(spec_data, write_spec,
                                                                      tmp_path):
    why = "no faithful BNGL form"

    def edit(jobs, results):
        corr, _ = _member_jobs(jobs, "model_02")
        _edit(results, corr, outcome="DIFF", verdicts={"roadrunner": {
            "passed": False, "max_err_over_peak": 0.25, "max_rel": 0.1, "n_cells": 10,
            "vendored_passed": True, "species_check": {"passed": False}}})
        for job in jobs:
            if job.problem == "model_03":
                _edit(results, job, not_applicable={"run_network": why})

    _, _, dest = _snapshot(spec_data, write_spec, tmp_path, edit)
    text = (dest / "README.md").read_text()
    assert "- **BNGsim correct: 9 of 10**" in text and "- **BNGsim wrong: 1**:" in text
    assert "The outcome codes are in correctness.csv: 9 PASS, 1 DIFF." in text
    assert ("| 2 | [model_02](https://raw.githubusercontent.com/owner/models/" + "a" * 40
            + "/models/m2/m2.bngl) | 9 / 14 | wrong (DIFF) |  | DIFF (species) | too slow |"
            ) in text
    # The one BNGsim got wrong is named, with how far off, and linked to its record.
    assert ("  - #2 model_02: disagrees with roadrunner (max error / peak 0.25; failed the "
            "per-species check) ([record](jobs/ode/model_02/") in text
    assert "| 2 | model_02 |  |  | – |  |  |  | withheld: correctness DIFF |  |" in text
    assert f"- run_network, #3: `{why}`" in text


def test_a_long_or_multiline_error_is_one_line_and_cut():
    assert summary.one_line("A\nB") == "`A`"
    cut = summary.one_line("x" * 300)
    assert len(cut) == 202 and cut.endswith("…`")
    assert summary.one_line("uses `bngsim`") == "`` uses `bngsim` ``"


def test_times_keep_the_figures_their_interval_needs():
    assert summary.seconds("0.04797851") == "0.0480"
    assert summary.seconds("269.88") == "270" and summary.seconds("1586.85") == "1587"
    assert summary.solve_cells("269.882", "269.878", "269.919") == ("269.88", "269.88–269.92")
    assert summary.solve_cells("0.5", "0.4", "0.6") == ("0.500", "0.400–0.600")


# --------------------------------------------------------------------------- #
# The index, and the commands
# --------------------------------------------------------------------------- #
def test_the_index_says_why_a_snapshot_is_out_of_date(spec_data, write_spec, tmp_path):
    problems, jobs, dest = _snapshot(spec_data, write_spec, tmp_path)
    release = {"version": NEXT, "checked": "2026-11-25"}
    idx = summary.index(tmp_path / "published", problems, jobs, release=release, root=REPO)
    entry = next(e for e in idx["suites"] if e["suite"] == "ode-net")
    assert entry["snapshot"] == f"ode-net/{BNGSIM.snapshot}"
    assert entry["status"] == staleness.OUT_OF_DATE
    assert f"bngsim {NEXT} is on PyPI (snapshot: {PIN})" in entry["reasons"]
    assert entry["correctness"] == {"jobs": 10, "outcomes": {"PASS": 10}}
    others = [e for e in idx["suites"] if e["suite"] != "ode-net"]
    assert {e["status"] for e in others} == {staleness.NOT_PUBLISHED}
    text = pages_text(idx)
    assert (f"The newest bngsim release on PyPI is {NEXT} (checked on 2026-11-25)."
            in text)
    readme = f"ode-net/{BNGSIM.snapshot}/README.md"
    assert (f"| [ode-net]({readme}) | 10 | 10 | {PIN}, 2026-11-23 | "
            "10 of 10 correct, 0 wrong | out of date |") in text
    assert f"bngsim {NEXT} is on PyPI (snapshot: {PIN})" in text
    assert "| ss-net | – | – | – | – | not published |" in text
    assert ("- BNGsim was correct in 10 of 10 tests. In 10 of these tests, every reference "
            "simulator agreed with BNGsim.") in text
    assert entry["bngsim_result"]["correct"] == 10 and entry["bngsim_result"]["wrong"] == 0
    # Every reference row of this fixture is a budget running out, and the index used to
    # call all ten of them failures. They are counted apart now (#280).
    assert entry["reference_failures"] == {"failures": 0, "too_slow": 10, "not_filed": 10}
    md = summary.staleness_markdown(idx, shown=False, link_base="https://x/published")
    assert f"[{BNGSIM.snapshot}](https://x/published/ode-net/" in md
    assert "does not show this yet" in md

def test_the_landing_page_distinguishes_suite_models_from_correctness_jobs(
        spec_data, write_spec, tmp_path):
    problems, jobs, _ = _snapshot(spec_data, write_spec, tmp_path)
    idx = summary.index(tmp_path / "published", problems, jobs, release=None, root=REPO)
    entry = next(e for e in idx["suites"] if e["suite"] == "ode-net")
    entry["correctness"]["jobs"] = 20
    entry["job_recipe"] = "20 tests (10 auto, 10 fitted)"
    entry["bngsim_result"].update(jobs=20, correct=19, wrong=1)
    text = pages_text(idx)
    assert "We checked BNGsim's answers in 20 tests of 10 models in 1 suite." in text
    assert "- BNGsim was wrong in 1 test." in text
    assert "| 10 | 20 (10 auto, 10 fitted) |" in text
    assert "| 19 of 20 correct, 1 wrong |" in text

def test_the_landing_page_has_a_separate_sweeps_table():
    idx = {
        "bngsim_release": {}, "skipped_releases": {}, "provisional_releases": {},
        "suites": [], "standards": [],
        "sweeps": [
            {"sweep": "rr-sbml", "snapshot": "sweeps/rr-sbml/bngsim-x",
             "bngsim": {"version": "0.19.0", "build_commit": "a8bc81b4e217"},
             "corpus": {"name": "biomodels", "n_models": 992},
             "rows": 992, "timed": 923, "untimed": 0, "partial": False,
             "outcomes": {"PASS": 923, "DIFF": 69}, "figure": "rr-parity.svg"},
            {"sweep": "structure-bngl-ode", "snapshot": "sweeps/structure-bngl-ode/bngsim-x",
             "bngsim": {"version": "0.19.0", "build_commit": "a8bc81b4e217"},
             "corpus": {"name": "bngl-ode", "n_models": 585},
             "rows": 585, "timed": 0, "untimed": 0, "partial": False,
             "outcomes": {"PASS": 585}},
        ],
    }
    text = pages_text(idx)
    assert "## Sweeps" in text and "Results for **bngsim 0.19.0**" in text
    assert f"![{plots.FIGURES['rr-parity.svg']}](sweeps/figures/rr-parity.svg)" in text
    assert ("| [rr-sbml](sweeps/rr-sbml/bngsim-x/summary.md) | biomodels (992) | "
            "923 of 992 | 923 of 992 | [rows.csv](sweeps/rr-sbml/bngsim-x/rows.csv) | "
            "[view](sweeps/figures/rr-parity.svg) |") in text
    assert ("| [structure-bngl-ode](sweeps/structure-bngl-ode/bngsim-x/summary.md) | "
            "bngl-ode (585) | 585 of 585 | – | "
            "[rows.csv](sweeps/structure-bngl-ode/bngsim-x/rows.csv) | – |") in text
    # No suite is published, so there is no correctness section to point at.
    assert "[Correctness](#correctness)" not in text

def test_the_job_recipe_names_the_settings_behind_extra_jobs():
    expected = {
        "nf-xml-aggregation": "20 tests (10 nf_exact, 10 nf_reject)",
        "nf-xml-signaling": "20 tests (10 nf_exact, 10 nf_reject)",
        "sens-net": "15 tests (10 auto, 5 fitted)",
        "ode-antimony": "20 tests (10 self-consistency, 10 with references)",
    }
    for suite, recipe in expected.items():
        snap = summary.read_snapshot(summary.snapshots(PUBLISHED)[suite][-1])
        assert summary._job_recipe(snap.manifest) == recipe


def test_the_landing_page_shows_one_release_and_names_suites_not_yet_run_on_it(
        spec_data, write_spec, tmp_path):
    problems, jobs, dest = _snapshot(spec_data, write_spec, tmp_path)
    out = tmp_path / "published"
    # Another suite's only snapshot is of an older release.
    old = out / "ss-net" / "bngsim-0.0.1-old"
    shutil.copytree(dest, old)
    manifest = json.loads((old / "manifest.json").read_text())
    manifest["published"] = "2026-11-22T12:00:00Z"
    manifest["suite"] = "ss-net"
    manifest["bngsim"] = {"version": "0.0.1", "build_commit": "old"}
    (old / "manifest.json").write_text(json.dumps(manifest))

    files = summary.generated(out, problems, jobs, release=None, root=REPO)
    idx = json.loads(files[out / summary.INDEX_JSON])
    assert idx["schema"] == summary.INDEX_SCHEMA
    assert idx["shown_release"]["version"] == PIN
    entry = next(e for e in idx["suites"] if e["suite"] == "ode-net")
    assert entry["snapshot"] == f"ode-net/{dest.name}" and entry["shown"] is True
    assert "older" not in entry
    hidden = next(e for e in idx["suites"] if e["suite"] == "ss-net")
    assert hidden["snapshot"] == f"ss-net/{old.name}" and hidden["shown"] is False

    landing = files[out / summary.README]
    timing, status = files[out / "timing.md"], files[out / "status.md"]
    assert f"Results for **bngsim {PIN}**" in landing
    assert (f"We have not yet run ss-net with bngsim {PIN}, so its results are not shown."
            in landing)
    assert "### ode-net:" in timing and "### ss-net" not in timing
    assert f"| 0.0.1, 2026-11-22 | not yet run with {PIN} | out of date |" in status
    for name in ("README.md", "correctness.md", "timing.md", "status.md"):
        assert f"](ss-net/{old.name}" not in files[out / name]
    assert "archive" not in landing.lower()
    assert not any("archive" in str(path) for path in files)

def test_a_skipped_release_leaves_the_snapshot_current_and_says_so(spec_data, write_spec,
                                                                   tmp_path):
    problems, jobs, _ = _snapshot(spec_data, write_spec, tmp_path)
    why = f"skipped by decision 2026-11-25; the next measured release is {AFTER}"
    (tmp_path / "published" / staleness.SKIPPED_FILE).write_text(json.dumps({NEXT: why}))
    release = {"version": NEXT, "releases": [PIN, NEXT], "checked": "2026-11-25"}
    idx = summary.index(tmp_path / "published", problems, jobs, release=release, root=REPO)
    entry = next(e for e in idx["suites"] if e["suite"] == "ode-net")
    assert (entry["status"], entry["reasons"]) == (staleness.CURRENT, [])
    assert entry["notes"] == [f"bngsim {NEXT} skipped: {why}"]
    assert idx["skipped_releases"] == {NEXT: why}
    text = pages_text(idx)
    assert f"| current (bngsim {NEXT} skipped: {why}) |" in text
    assert (f"We skipped {NEXT} on purpose ([{staleness.SKIPPED_FILE}]"
            f"({staleness.SKIPPED_FILE})), so no results are out of date because of it."
            in text)


def _pending_model_07(jobs, results):
    corr, _ = _member_jobs(jobs, "model_07")
    (results / f"{corr.id}.json").unlink()


def test_a_partial_snapshot_counts_its_pending_jobs_apart(spec_data, write_spec, tmp_path):
    from bench.publish import NO_RESULT_YET

    problems, jobs, dest = published(tmp_path, spec_data, write_spec, _pending_model_07,
                                     allow_partial=True)
    text = (dest / "README.md").read_text()
    # Pending, not wrong, and in no total; the snapshot says it is partial.
    assert "- **BNGsim correct: 9 of 9** (9 with every reference agreeing)" in text
    assert "- **BNGsim wrong: 0**" in text and "Not judged" not in text
    assert ("- Pending: 1 (a partial snapshot: no result yet, counted in no total above):\n"
            f"  - #7 model_07: `{NO_RESULT_YET}`\n") in text
    assert ("- Partial: 2 tests (1 of correctness, 1 of timing) had no result when these "
            "results were published. They are marked pending in the tables below and left "
            "out of every total.") in text
    assert "The outcome codes are in correctness.csv: 9 PASS, 1 PENDING." in text
    assert ("| 7 | [model_07](https://raw.githubusercontent.com/owner/models/" + "a" * 40
            + "/models/m7/m7.bngl) | 9 / 14 | pending |  |  |") in text
    assert f"| 7 | model_07 |  |  | – |  |  |  | pending: {NO_RESULT_YET} |  |" in text
    assert "timing failed" not in text and "Timing jobs that failed" not in text
    idx = summary.index(tmp_path / "published", problems, jobs, release=None, root=REPO)
    entry = next(e for e in idx["suites"] if e["suite"] == "ode-net")
    assert (entry["partial"], entry["provisional"]) == (True, False)
    assert entry["pending"] == {"correctness": 1, "timing": 1}
    # Out of date until it is published again, complete (and so for the weekly check).
    assert entry["status"] == staleness.OUT_OF_DATE
    assert entry["reasons"] == ["partial: no result yet for model_07"]
    assert entry["correctness"] == {"jobs": 10, "outcomes": {"PASS": 9, "PENDING": 1}}
    t = entry["bngsim_result"]
    assert (t["jobs"], t["correct"], t["wrong"], t["not_judged"], t["pending"]) == (9, 9, 0, 0, 1)
    text = pages_text(idx)
    assert (f"| 10 | 10 | {PIN}, 2026-11-23, partial (2 tests pending) | 9 of 9 correct, "
            "0 wrong, 1 pending | out of date |") in text
    assert "partial: no result yet for model_07" in text
    assert ("- 1 test had no result when the results were published. These tests are left "
            "out of the counts above.") in text


def test_a_partial_snapshot_with_only_a_timing_pending_is_counted_too(spec_data, write_spec,
                                                                      tmp_path):
    def edit(jobs, results):
        _, tim = _member_jobs(jobs, "model_03")
        (results / f"{tim.id}.json").unlink()

    problems, jobs, dest = published(tmp_path, spec_data, write_spec, edit, allow_partial=True)
    idx = summary.index(tmp_path / "published", problems, jobs, release=None, root=REPO)
    entry = next(e for e in idx["suites"] if e["suite"] == "ode-net")
    assert entry["pending"] == {"correctness": 0, "timing": 1}
    assert entry["bngsim_result"]["jobs"] == 10 and entry["bngsim_result"]["pending"] == 0
    assert entry["reasons"] == ["partial: no result yet for model_03"]
    text = (dest / "README.md").read_text()
    assert "1 test (0 of correctness, 1 of timing) had no result" in text
    assert "- Pending:" not in text
    assert "partial (1 test pending)" in pages_text(idx)


def test_a_provisional_release_is_marked_in_the_index_and_its_readmes(spec_data, write_spec,
                                                                      tmp_path):
    problems, jobs, dest = published(tmp_path, spec_data, write_spec)
    out = tmp_path / "published"
    why = "produced by a full rehearsal of the release process; to be replaced"
    (out / staleness.PROVISIONAL_FILE).write_text(json.dumps({PIN: why + "."}))
    files = summary.generated(out, problems, jobs, release=None, root=REPO)
    idx = json.loads(files[out / summary.INDEX_JSON])
    assert idx["provisional_releases"] == {PIN: why + "."}
    entry = next(e for e in idx["suites"] if e["suite"] == "ode-net")
    assert (entry["provisional"], entry["partial"]) == (True, False)
    assert entry["status"] == staleness.CURRENT
    readme = files[out / summary.README]
    assert (f"The results for bngsim {PIN} are provisional: {why} "
            f"([{staleness.PROVISIONAL_FILE}]({staleness.PROVISIONAL_FILE})).") in readme
    assert (f"| 10 | 10 | {PIN}, 2026-11-23, provisional | 10 of 10 correct,"
            in files[out / "status.md"])
    assert f"- Provisional: {why}." in files[dest / summary.README].splitlines()
    # Another release's results being provisional marks nothing here.
    (out / staleness.PROVISIONAL_FILE).write_text(json.dumps({NEXT: why}))
    files = summary.generated(out, problems, jobs, release=None, root=REPO)
    entry = next(e for e in json.loads(files[out / summary.INDEX_JSON])["suites"]
                 if e["suite"] == "ode-net")
    assert entry["provisional"] is False
    assert "Provisional" not in files[dest / summary.README]
    # Nor on the results page, which shows only bngsim {PIN}.
    assert "are provisional" not in files[out / summary.README]


@pytest.mark.parametrize("data", [{"0.19.0rc1": "rehearsal"}, {"0.19.0": " "}, ["0.19.0"]])
def test_the_provisional_file_maps_final_releases_to_why(tmp_path, data):
    assert staleness.provisional_releases(tmp_path) == {}
    (tmp_path / staleness.PROVISIONAL_FILE).write_text(json.dumps(data))
    with pytest.raises(ValueError, match="reason each is provisional"):
        staleness.provisional_releases(tmp_path)


def test_two_correctness_jobs_of_a_member_in_one_setting_are_judged_apart(tmp_path):
    """ode-antimony runs two correctness jobs per member in one setting, each with its
    own references: BNGsim's result, the tally and the record links are per job."""
    from bench import ledger

    a = "ode/m_antimony/bngsim-vs-bngsim_net/auto/correctness"
    b = "ode/m_antimony/bngsim-vs-roadrunner-copasi-amici/auto/correctness"
    manifest = {"suite": "ode-antimony", "capabilities": ["ode"],
                "members": [{"position": 1, "problem": "m_antimony"}],
                "jobs": [{"job_id": j, "problem": "m_antimony", "kind": "correctness",
                          "outcome": o, "file": f"jobs/{j}.json"}
                         for j, o in ((a, "PASS"), (b, "DIFF"))]}
    row = {"suite": "ode-antimony", "position": "1", "problem": "m_antimony",
           "setting": "auto"}
    corr = [{**row, "job_id": a, "outcome": "PASS", "engine": "bngsim_net", "status": "ok"},
            {**row, "job_id": b, "outcome": "DIFF", "engine": "roadrunner", "status": "DIFF",
             "max_err_over_peak": "0.25"},
            {**row, "job_id": b, "outcome": "DIFF", "engine": "copasi", "status": "crash",
             "error": "RuntimeError: boom"}]
    snap = summary.Snapshot(tmp_path / "ode-antimony" / "s", manifest, corr, [])
    groups = summary._groups(snap.correctness)
    assert [k for k, _ in groups] == [(1, "auto"), (1, "auto")]
    t = summary.bngsim_tally(groups, ["ode"])
    assert (t["jobs"], t["correct"], t["wrong"]) == (2, 1, 1)
    text = summary.snapshot_readme(snap)
    assert "- **BNGsim correct: 1 of 2**" in text
    assert ("  - #1 m_antimony (bngsim-vs-roadrunner-copasi-amici): disagrees with roadrunner "
            f"(max error / peak 0.25) ([record](jobs/{b}.json))") in text
    # The reference's own failure links the record of the job it is in.
    (entry,) = ledger._published_entries(tmp_path, {snap.path: snap})
    assert entry["engine"] == "copasi" and entry["evidence"] == [f"ode-antimony/s/jobs/{b}.json"]


def test_no_committed_snapshot_is_out_of_date_for_a_skipped_release():
    """A release skipped on purpose (skipped-releases.json) never makes a snapshot out
    of date; other reasons (an engine or harness change awaiting the next run) may."""
    idx = json.loads((PUBLISHED / summary.INDEX_JSON).read_text())
    published = [e for e in idx["suites"] if e["snapshot"]]
    skipped = json.loads((PUBLISHED / "skipped-releases.json").read_text())
    assert published
    for e in published:
        text = json.dumps(e)
        for version in skipped:
            assert f"bngsim {version} is on PyPI" not in text, e["suite"]


def test_publish_index_and_staleness_commands(spec_data, write_spec, tmp_path, monkeypatch):
    _snapshot(spec_data, write_spec, tmp_path)
    monkeypatch.setattr(cli, "ROOT", REPO)  # pixi.toml's pins
    out = tmp_path / "published"
    common = ["--problems", str(tmp_path / "problems"), "--out", str(out)]
    assert cli.main(["publish", "--problems", str(tmp_path / "problems")]) == 2
    # Offline with no release recorded, the snapshot is judged on the rest: current.
    assert cli.main(["publish", "--index", "--offline", *common]) == 0
    assert (out / "README.md").exists() and (out / "index.json").exists()
    assert cli.main(["staleness", "--offline", *common]) == 0
    # A newer release recorded in the index makes the snapshot out of date (exit 1).
    idx = json.loads((out / "index.json").read_text())
    idx["bngsim_release"] = {"version": NEXT, "checked": "2026-12-01"}
    (out / "index.json").write_text(json.dumps(idx))
    md = tmp_path / "issue.md"
    assert cli.main(["staleness", "--offline", *common, "--markdown", str(md)]) == 1
    assert f"bngsim {NEXT} is on PyPI" in md.read_text()
    assert "does not show this yet" in md.read_text()
    assert cli.main(["publish", "--index", "--offline", *common]) == 0
    assert f"bngsim {NEXT} is on PyPI" in (out / "README.md").read_text()
    assert cli.main(["staleness", "--offline", *common, "--markdown", str(md)]) == 1
    assert "does not show this yet" not in md.read_text()


def test_publish_looks_up_the_release_and_keeps_the_recorded_one_when_it_cannot(
        spec_data, write_spec, tmp_path, monkeypatch, capsys):
    _snapshot(spec_data, write_spec, tmp_path)
    monkeypatch.setattr(cli, "ROOT", REPO)
    out = tmp_path / "published"
    common = ["--problems", str(tmp_path / "problems"), "--out", str(out)]
    monkeypatch.setattr(staleness, "look_up_releases", lambda: ["0.17.1", "0.17.2"])
    assert cli.main(["publish", "--index", *common]) == 0
    rel = json.loads((out / "index.json").read_text())["bngsim_release"]
    assert rel["version"] == "0.17.2" and rel["releases"] == ["0.17.1", "0.17.2"]
    assert len(rel["checked"]) == 10

    def down():
        raise OSError("no network")

    monkeypatch.setattr(staleness, "look_up_releases", down)
    assert cli.main(["publish", "--index", *common]) == 0
    assert "keeping the recorded 0.17.2" in capsys.readouterr().err
    assert cli.main(["staleness", *common]) == 2


# --------------------------------------------------------------------------- #
# Like with like: a timing is compared only with timings that computed the same
# thing (timing.csv's ``quantity``)
# --------------------------------------------------------------------------- #
def _sens_problem(suite="sens-net"):
    from bench.publish import _Member

    return _Member("igf1r", {suite: 1}, None)


def _sens_timing():
    from test_gather import _sens_records

    _, timing = _sens_records()
    m = timing["measurements"]
    m["times"]["bngsim_gradient"] = {"median_seconds": 0.0261, "ci_low": 0.026, "ci_high": 0.027}
    m["times"]["amici_adjoint"] = {"median_seconds": 0.0302, "ci_low": 0.030, "ci_high": 0.031}
    m["engine_roles"].update(bngsim_ode="warm, in-process (plain solve)",
                             amici_adjoint="warm, in-process (adjoint gradient; timing only)")
    m["reproducibility"].update(bngsim_gradient={"passed": True}, amici_adjoint={"passed": True})
    return timing


def test_each_sens_timing_row_says_what_it_computed():
    from bench.publish import timing_rows

    rows = {r["engine"]: r for r in timing_rows("sens-net", _sens_problem(), _sens_timing())}
    assert {e: r["quantity"] for e, r in rows.items()} == {
        "bngsim": "sensitivities", "bngsim_simultaneous": "sensitivities",
        "amici": "sensitivities", "copasi": "sensitivities",
        "run_network_central_fd": "sensitivities", "bngsim_ode_central_fd": "sensitivities",
        "bngsim_gradient": "llh_gradient", "amici_adjoint": "llh_gradient",
        "bngsim_ode": "plain_solve", "run_network": "plain_solve"}
    # The role is the record's, for every engine it names (the plain solve too).
    assert rows["bngsim_ode"]["role"] == "warm, in-process (plain solve)"
    assert rows["run_network"]["role"] == "fresh subprocess"
    # The pre-sim of a configuration is its own build's.
    assert rows["bngsim_simultaneous"]["codegen_seconds"] == 0.001


def test_a_finite_difference_row_is_derived_from_its_plain_solve_and_says_so():
    from bench.publish import timing_rows

    timing = _sens_timing()
    timing["measurements"]["first_solve"] = {
        "bngsim_ode": {"seconds": 0.0014, "source": "after build"},
        "run_network": {"seconds": 0.0097, "source": "fresh subprocess"},
    }
    rows = {r["engine"]: r for r in timing_rows("sens-net", _sens_problem(), timing)}
    fd, plain = rows["run_network_central_fd"], rows["run_network"]
    assert fd["derived_from"] == "run_network" and fd["parameters"] == 11
    assert fd["role"].startswith("computed, not measured: central differences")
    assert fd["sim_median_seconds"] == pytest.approx(22 * 0.0097)
    assert fd["sim_ci_low_seconds"] == pytest.approx(22 * plain["sim_ci_low_seconds"])
    assert fd["sim_ci_high_seconds"] == pytest.approx(22 * plain["sim_ci_high_seconds"])
    # The one-shot cost is derived the same way: 2N first solves.
    assert fd["first_solve_seconds"] == pytest.approx(22 * 0.0097)
    assert fd["first_solve_from"] == "derived"
    assert fd["reproducible"] is True and fd["rounds"] == 20
    # A row measured, not derived, names nothing it was derived from.
    assert all(r.get("derived_from") is None for e, r in rows.items()
               if not e.endswith("_central_fd"))


def test_a_plain_solve_with_no_time_gives_no_finite_difference_row():
    from bench.publish import timing_rows

    timing = _sens_timing()
    del timing["measurements"]["times"]["run_network"]
    engines = {r["engine"] for r in timing_rows("sens-net", _sens_problem(), timing)}
    assert "run_network_central_fd" not in engines and "bngsim_ode_central_fd" in engines


def test_a_sens_engine_with_no_quantity_is_refused():
    from bench.publish import PublishError, timing_rows

    timing = _sens_timing()
    timing["measurements"]["times"]["newtool"] = {"median_seconds": 0.01}
    with pytest.raises(PublishError, match="newtool"):
        timing_rows("sens-net", _sens_problem(), timing)


def test_every_other_suites_engines_compute_its_own_output():
    from bench.gather import timing_quantity

    for capability, _ in specs.SUITES.values():
        if capability != "sens":
            assert timing_quantity(capability, "bngsim") == capability
            assert timing_quantity(capability, "run_network@nc=10") == capability
    assert timing_quantity("sens", "run_network@nc=10") == "plain_solve"
    assert timing_quantity("sens", "newtool") is None


# A timing table's cell as people read it, back to the engine it names.
_ENGINE_OF = {"NFsim": "nfsim", "RuleMonkey vs NFsim": "bngsim", "PyBioNetFit": "bionetgen"}


def _timing_sections(readme: str) -> list[tuple[str, list[str], list[str]]]:
    """Each table under ## Timing: (heading, the engines its rows name, the engines its
    speedup table divides), the engine cell's derivation note cut off."""
    text = readme.split("\n## Timing\n", 1)[1]
    out: list[tuple[str, list[str], list[str]]] = []
    heading, rows, ratios, header = "", [], [], None
    for line in text.splitlines():
        if line.startswith("###") and "Speedup" not in line:
            if rows:
                out.append((heading, rows, ratios))
            heading, rows, ratios, header = line, [], [], None
        elif line.startswith("| #"):
            header = [c.strip() for c in line.strip("|").split("|")]
        elif line.startswith("|--"):
            continue
        elif line.startswith("|") and header:
            cells = [c.strip() for c in line.strip("|").split("|")]
            if "engine" in header:
                engine = cells[header.index("engine")].split(" (")[0]
                if engine and engine != "–":
                    rows.append(_ENGINE_OF.get(engine, engine))
            else:
                ratios += [_ENGINE_OF.get(h.split(" (")[0], h.split(" (")[0])
                           for h, c in zip(header[2:], cells[2:]) if c and h != "setting"]
    if rows:
        out.append((heading, rows, ratios))
    return out


def _quantities(snap) -> dict[str, set[str]]:
    out: dict[str, set[str]] = {}
    for r in snap.timing:
        if r.get("engine"):
            out.setdefault(r["engine"], set()).add(r.get("quantity") or "")
    return out


def _mixed(readme: str, quantity: dict[str, set[str]], label: str = "") -> list[str]:
    """Every table of ``readme``'s timing that shows, or divides, timings of more than
    one quantity."""
    bad = []
    for heading, engines, ratios in _timing_sections(readme):
        seen = set().union(*(quantity[e] for e in engines + ratios))
        if len(seen) > 1:
            bad.append(f"{label} {heading or '(first table)'}: {sorted(seen)}")
    return bad


def test_no_committed_timing_table_compares_unlike_quantities():
    """The guard asked for: a table, or its speedups, never puts a plain solve or a
    log-likelihood gradient beside BNGsim's sensitivities, in any suite."""
    checked = 0
    for paths in summary.snapshots(PUBLISHED).values():
        for p in paths:
            snap = summary.read_snapshot(p)
            assert all(r.get("quantity") for r in snap.timing if r.get("engine")), p
            assert not _mixed((p / "README.md").read_text(), _quantities(snap), snap.label)
            checked += 1
    assert checked == sum(len(v) for v in summary.snapshots(PUBLISHED).values()) > 0


def test_the_guard_fails_on_the_tables_as_first_published():
    """A negative control: rendered without ``quantity``, as they were first
    published, the sens snapshots put sensitivities, plain solves and log-likelihood
    gradients in one table and its speedups, and the guard says so."""
    import dataclasses

    for suite in ("sens-net", "sens-sbml"):
        for p in summary.snapshots(PUBLISHED)[suite]:
            snap = summary.read_snapshot(p)
            blank = dataclasses.replace(snap, timing=[{**r, "quantity": ""}
                                                      for r in snap.timing])
            [bad] = _mixed(summary.snapshot_readme(blank), _quantities(snap))
            assert "'llh_gradient', 'plain_solve', 'sensitivities'" in bad, p


@pytest.mark.parametrize("p", summary.snapshots(PUBLISHED)["sens-sbml"], ids=lambda p: p.name)
def test_the_sens_readme_divides_bngsims_sensitivities_by_the_fd_gradient_not_a_plain_solve(p):
    readme = (p / "README.md").read_text()
    sections = {h: (e, r) for h, e, r in _timing_sections(readme)}
    engines, ratios = sections["### Forward sensitivities"]
    # The same quantity by another method, named as such (#61).
    assert "roadrunner_central_fd" in ratios and "roadrunner" not in ratios + engines
    assert "| roadrunner_central_fd (central finite differences) |" in readme
    # Named apart from the correctness reference, which costs 4N solves, not 2N.
    assert "fd_roadrunner" not in ratios + engines
    assert "amici_adjoint" not in ratios + engines
    assert set(sections["### One plain solve"][0]) == {"bngsim_ode", "roadrunner"}
    assert "roadrunner_central_fd (2 × 43 roadrunner solves)" in readme


def test_an_fd_row_of_an_nc_plain_solve_keeps_its_suffix_and_quantity():
    from bench.publish import timing_rows

    timing = _sens_timing()
    m = timing["measurements"]
    m["times"]["run_network@nc=10"] = m["times"].pop("run_network")
    m["fd_baselines"]["run_network@nc=10"] = m["fd_baselines"].pop("run_network")
    rows = {r["engine"]: r for r in timing_rows("sens-net", _sens_problem(), timing)}
    assert rows["run_network_central_fd@nc=10"]["quantity"] == "sensitivities"


@pytest.mark.parametrize("p", summary.snapshots(PUBLISHED)["sens-sbml"], ids=lambda p: p.name)
def test_a_snapshot_with_no_bngsim_row_has_no_empty_section_or_derived_base(p):
    import dataclasses

    snap = summary.read_snapshot(p)
    snap = dataclasses.replace(snap, timing=[r for r in snap.timing if r["engine"] != "bngsim"])
    readme = summary.snapshot_readme(snap)
    headings = [h for h, _, _ in _timing_sections(readme)]
    assert headings[0] == "### Forward sensitivities"
    assert [h for h in readme.splitlines() if h.startswith("#") and not h.strip("# ")] == []
    assert "`bngsim_ode_central_fd`" not in readme.split("Speedup", 1)[1].split("\n\n")[1]


# --------------------------------------------------------------------------- #
# BNGsim's own result, apart from what the reference engines got wrong
# --------------------------------------------------------------------------- #
def _r(outcome, engine="roadrunner", status="ok", **kw):
    return {"outcome": outcome, "engine": engine, "status": status, **kw}


@pytest.mark.parametrize("rows, caps, result", [
    ([_r("PASS")], ["ode"], ("correct", "PASS")),
    ([_r("REFERENCE_FAILED"), _r("REFERENCE_FAILED", "copasi", "crash")], ["ode"],
     ("correct", "REFERENCE_FAILED")),
    # Refuted: the job is REFERENCE_FAILED and the DIFF row says by whom.
    ([_r("REFERENCE_FAILED"), _r("REFERENCE_FAILED", "amici", "DIFF", refuted_by="a b")],
     ["ode"], ("correct", "REFERENCE_FAILED")),
    ([_r("DIFF", status="DIFF")], ["ode"], ("wrong", "DIFF")),
    # Every disagreement attributed to the reference: correct, the DIFF kept in the CSV.
    ([_r("DIFF", status="DIFF", attributed_to="reference"),
      _r("DIFF", "copasi", "DIFF", attributed_to="convention"), _r("DIFF", "amici", "crash")],
     ["ode"], ("correct", "attributed")),
    # A disagreement our own harness caused judges neither engine: with no reference
    # agreeing, the job does not judge BNGsim; with one agreeing, BNGsim is correct.
    ([_r("DIFF", status="DIFF", attributed_to="harness"), _r("DIFF", "amici", "crash")],
     ["ode"], ("not judged", "harness")),
    ([_r("DIFF", status="DIFF", attributed_to="harness"), _r("DIFF", "amici")],
     ["ode"], ("correct", "harness_agreed")),
    # Agreeing counts only from another tool: BNGsim's own engine-free checks passing
    # do not make a harness-caused DIFF's job correct.
    ([_r("DIFF", status="DIFF", attributed_to="harness"), _r("DIFF", "amici", "timeout"),
      _r("DIFF", "engine_free")], ["steady_state"], ("not judged", "harness")),
    ([_r("DIFF", status="DIFF", attributed_to="harness"), _r("DIFF", "copasi", "DIFF")],
     ["ode"], ("wrong", "DIFF")),
    # So is a DIFF our harness's own check of BNGsim scored wrongly (the steady state's
    # engine-free checks), where every reference failed.
    ([_r("DIFF", "engine_free", "DIFF", attributed_to="harness"),
      _r("DIFF", "amici", "timeout"), _r("DIFF", "run_network", "crash")],
     ["steady_state"], ("not judged", "harness")),
    ([_r("DIFF", "engine_free", "DIFF", attributed_to="harness"), _r("DIFF", "amici")],
     ["steady_state"], ("correct", "harness_agreed")),
    # One attributed and one standing: wrong.
    ([_r("DIFF", status="DIFF", attributed_to="reference"), _r("DIFF", "copasi", "DIFF")],
     ["ode"], ("wrong", "DIFF")),
    # A DIFF no row shows (a sens configuration disagreeing) stays wrong, and so does a
    # sens job whose rows are attributed: its DIFF can come from elsewhere.
    ([_r("DIFF")], ["ode"], ("wrong", "DIFF")),
    ([_r("DIFF", status="DIFF", attributed_to="reference")], ["sens"], ("wrong", "DIFF")),
    # BNGsim's own check disagreeing (PSA against its exact SSA) is never attributable.
    ([_r("DIFF", "exact@nc=10", "DIFF")], ["psa"], ("wrong", "DIFF")),
    ([_r("EXCEPTION", "bngsim", "crash")], ["nf"], ("wrong", "EXCEPTION")),
    ([_r("TIMEOUT", None, "TIMEOUT")], ["ode"], ("wrong", "TIMEOUT")),
    ([_r("UNSUPPORTED", "bngsim", "crash")], ["sens"], ("declines", "UNSUPPORTED")),
    ([_r("BAD_TEST", None, "BAD_TEST")], ["ode"], ("not judged", "BAD_TEST")),
])
def test_bngsims_result_on_a_job(rows, caps, result):
    assert summary.bngsim_result(rows, caps) == result


@pytest.mark.parametrize("rows, caps, expected", [
    ([_r("PASS"), _r("PASS", "copasi")], ["ode"],
     {"bngsim": "correct", "roadrunner": "correct", "copasi": "correct"}),
    # Refuted by two others: that reference's wrong answer; a crash: its crash.
    ([_r("REFERENCE_FAILED"), _r("REFERENCE_FAILED", "amici", "DIFF", refuted_by="a b"),
      _r("REFERENCE_FAILED", "copasi", "crash")], ["ode"],
     {"bngsim": "correct", "roadrunner": "correct", "amici": "wrong answer",
      "copasi": "crash"}),
    # Not run where it does not apply; an exact answer is no simulator.
    ([_r("PASS"), _r("PASS", "copasi", "not_applicable"), _r("PASS", "analytic")], ["ode"],
     {"bngsim": "correct", "roadrunner": "correct"}),
    # Several modes of one simulator are one job, at the worst of their results.
    ([_r("REFERENCE_FAILED"), _r("REFERENCE_FAILED", "amici_newton", "crash"),
      _r("REFERENCE_FAILED", "amici")], ["steady_state"],
     {"bngsim": "correct", "roadrunner": "correct", "amici": "crash"}),
    ([_r("PASS", "run_network@nc=10"), _r("PASS", "run_network@nc=30", "timeout")], ["psa"],
     {"bngsim": "correct", "run_network": "too slow"}),
    # What our harness cannot run is unsupported, not a failure of the engine's.
    ([_r("PASS", "nfsim"), _r("PASS", "run_network", "n/a", attributed_to="harness")], ["nf"],
     {"bngsim": "correct", "nfsim": "correct", "run_network": "unsupported"}),
    # A disagreement that stands is BNGsim's wrong answer and judges no reference.
    ([_r("DIFF", status="DIFF")], ["ode"], {"bngsim": "wrong answer", "roadrunner": "not judged"}),
    # Attributed: the reference's wrong answer; a convention: neither is wrong.
    ([_r("DIFF", status="DIFF", attributed_to="reference"),
      _r("DIFF", "copasi", "DIFF", attributed_to="convention")], ["ode"],
     {"bngsim": "correct", "roadrunner": "wrong answer", "copasi": "correct"}),
    # Our harness ran it wrongly: not the engine's result.
    ([_r("DIFF", status="DIFF", attributed_to="harness"), _r("DIFF", "amici")], ["ode"],
     {"bngsim": "correct", "roadrunner": "not judged", "amici": "correct"}),
    ([_r("UNSUPPORTED", "bngsim", "crash")], ["sens"], {"bngsim": "unsupported"}),
    ([_r("PENDING", None, "pending")], ["ode"], {}),
])
def test_each_simulators_result_on_a_job(rows, caps, expected):
    assert summary.simulator_results(rows, caps) == expected


def test_headline_results_leave_out_non_default_modes():
    rows = [_r("REFERENCE_FAILED"),
            _r("REFERENCE_FAILED", "amici_newton", "crash"),
            _r("REFERENCE_FAILED", "amici_newton_only", "crash"),
            _r("REFERENCE_FAILED", "amici")]
    assert summary.simulator_results(rows, ["steady_state"]) == {
        "bngsim": "correct", "roadrunner": "correct", "amici": "crash"}
    assert summary.simulator_results(rows, ["steady_state"], headline=True) == {
        "bngsim": "correct", "roadrunner": "correct", "amici": "correct"}


def test_the_simulator_tally_adds_up_over_the_shown_suites():
    idx = json.loads((PUBLISHED / summary.INDEX_JSON).read_text())
    tally = {s["simulator"]: s for s in idx["simulators"]}
    shown = [e for e in idx["suites"] if e.get("shown")]
    bngsim = tally["bngsim"]
    assert idx["simulators"][0]["simulator"] == "bngsim"
    assert bngsim["jobs"] == sum(e["bngsim_result"]["jobs"] for e in shown)
    assert bngsim["correct"] == sum(e["bngsim_result"]["correct"] for e in shown)
    assert bngsim["versions"] == [idx["shown_release"]["version"]]
    for s in idx["simulators"]:
        assert s["jobs"] == sum(s[k] for k in summary.SIM_RESULTS), s["simulator"]
        assert s["jobs"] <= bngsim["jobs"]
    assert not any(s["simulator"] == "rulemonkey" for s in idx["simulators"])
    text = pages_text(idx, PUBLISHED)
    assert f"| **BNGsim** | {bngsim['versions'][0]} | {bngsim['jobs']} | {bngsim['correct']} |" \
        in text
    assert "rm_driver" not in text and "†" not in text


@pytest.mark.parametrize("problem, label", [
    ({"id": "x", "label": "Kirsch 2020 (binding)"}, "Kirsch 2020 (binding)"),
    ({"id": "x", "publications": [{"citation": "Blinov ML, Faeder JR (2006) A network"}]},
     "Blinov 2006"),
    ({"id": "x", "publications": [{"citation": "Salazar-Cavazos E, et al. (2020) Mol"}]},
     "Salazar-Cavazos 2020"),
    ({"id": "x", "publications": [{"citation": "van der Meer A, Smith B (1999) T"}]},
     "van der Meer 1999"),
    ({"id": "x", "publications": [{"citation": "no year here"}]}, "x"),
    ({"problem": "member_id"}, "member_id"),
])
def test_a_model_is_named_by_its_label_else_first_author_and_year(problem, label):
    assert summary.model_label(problem) == label


def test_labels_are_unique_within_a_suite_or_fall_back_to_the_id():
    problems = specs.load_all(REPO / "problems")
    labels = summary.model_labels(problems, list(specs.SUITES))
    for suite, members in specs.suite_members(problems).items():
        if suite not in specs.SUITES:
            continue
        named = [labels[p.id] for p in members]
        assert len(named) == len(set(named)), suite
    for p in problems:
        if p.label:
            assert len(p.label) <= specs.LABEL_MAX


def test_a_single_amici_mode_failure_names_the_mode():
    rows = [_r("REFERENCE_FAILED", "amici_newton", "crash", suite="ss-net",
               position="3", problem="kinetic", setting="amici-direct",
               engine_version="1.2.0", error="RuntimeError: off the manifold")]
    [one] = summary.collapse(summary.reference_failures(rows))
    assert one["variants"] == ["amici_newton"]
    assert one["extra"] is True
    assert one["symptom"].startswith("in amici_newton: ")


def test_reference_failures_are_the_references_own_and_collapse_by_model():
    rows = [_r("REFERENCE_FAILED", f"run_network@nc={n}", "crash", suite="psa-net",
               position="1", problem="lin", setting="auto", engine_version="2.9.3",
               error=f"RuntimeError: run_network failed at seed {n}: ERROR: x",
               issue="https://github.com/RuleWorld/bionetgen/issues/358") for n in (10, 30)]
    rows += [_r("REFERENCE_FAILED", "bngsim_ssa", "crash", problem="lin"),
             _r("REFERENCE_FAILED", "run_network", "crash", problem="rohrs",
                attributed_to="harness", attribution="no reply on stdin"),
             _r("REFERENCE_FAILED", "copasi", "not_applicable", problem="x")]
    fails = summary.reference_failures(rows)
    assert [f["engine"] for f in fails] == ["run_network@nc=10", "run_network@nc=30"]
    [one] = summary.collapse(fails)
    assert one["symptom"] == "in run_network@nc=10, run_network@nc=30: run_network failed at " \
        "seed 10: ERROR: x"
    assert summary.issues_cell(one["issue"]) == (
        "[RuleWorld/bionetgen#358](https://github.com/RuleWorld/bionetgen/issues/358)")
    assert summary.issues_cell(None) == "not filed yet"
    assert [r["problem"] for r in summary.harness_failures(rows)] == ["rohrs"]


def test_an_attributed_diff_reads_correct_and_names_the_reference_and_the_evidence(
        spec_data, write_spec, tmp_path):
    def edit(jobs, results):
        corr, _ = _member_jobs(jobs, "model_02")
        _edit(results, corr, outcome="DIFF", verdicts={"roadrunner": {
            "passed": False, "max_err_over_peak": 0.13, "max_rel": 0.1, "n_cells": 10}})

    (tmp_path / "published").mkdir()
    (tmp_path / "published" / "attributions.yaml").write_text(
        "schema: 1\n"
        "diffs:\n"
        "  - {suite: ode-net, problem: model_02, setting: auto, engine: roadrunner,\n"
        "     version: '2.11.0', wrong: reference, reason: steps over the stimulus,\n"
        f"     evidence: 'https://example.org/note', bngsim: ['{BNGSIM.version}']}}\n")
    _, _, dest = _snapshot(spec_data, write_spec, tmp_path, edit)
    text = (dest / "README.md").read_text()
    assert ("- **BNGsim correct: 10 of 10** (9 with every reference agreeing; 1 where every "
            "disagreement is the reference's, or a convention's, by a reviewed attribution "
            "(below))") in text
    assert ("- #2 model_02, libRoadRunner 2.11.0: steps over the stimulus "
            "([evidence](https://example.org/note))") in text
    assert "| correct (attributed) | DIFF, attributed | too slow |" in text
    assert ("| libRoadRunner 2.11.0 | 2 | model_02 | DIFF (attributed) | steps over the "
            "stimulus | not filed yet |") in text
    # The raw verdict is still the CSV's.
    assert "The outcome codes are in correctness.csv: 9 PASS, 1 DIFF." in text


def test_a_diff_our_harness_caused_is_not_judged_and_named_ours(
        spec_data, write_spec, tmp_path):
    def edit(jobs, results):
        corr, _ = _member_jobs(jobs, "model_02")
        _edit(results, corr, outcome="DIFF", verdicts={"roadrunner": {
            "passed": False, "max_err_over_peak": 0.13, "max_rel": 0.1, "n_cells": 10}})

    (tmp_path / "published").mkdir()
    (tmp_path / "published" / "attributions.yaml").write_text(
        "schema: 1\n"
        "harness:\n"
        "  - {engine: roadrunner, problems: [model_02],\n"
        "     reason: the harness did not pass the SED-ML's step cap,\n"
        "     evidence: 'https://example.org/cap'}\n")
    _, _, dest = _snapshot(spec_data, write_spec, tmp_path, edit)
    text = (dest / "README.md").read_text()
    assert "- **BNGsim correct: 9 of 10**" in text
    assert ("- Not judged: 1 (1 where our harness ran a reference wrongly, so its "
            "disagreement is neither BNGsim's nor the reference's):") in text
    assert ("  - #2 model_02, libRoadRunner 2.11.0: the harness did not pass the SED-ML's "
            "step cap ([evidence](https://example.org/cap))") in text
    assert "| not judged (our harness) | DIFF (our harness) |" in text
    # Ours, so not one of the reference engines' failures.
    assert "| libRoadRunner 2.11.0 | 2 | model_02 |" not in text


def test_a_diff_our_harness_check_scored_is_named_as_the_checks():
    # A job whose only DIFF is the engine-free checks', attributed to our harness, every
    # reference failed: not judged, said to be the check's, and not listed among the
    # references our harness ran wrongly.
    base = {"suite": "ss-net", "position": "10", "problem": "imoto", "setting": "newton",
            "job_id": "steady_state/imoto/x/newton/correctness", "outcome": "DIFF"}
    rows = [{**base, "engine": "engine_free", "engine_version": "0.19.0", "status": "DIFF",
             "attributed_to": "harness", "attribution": "the reader missed the clamp",
             "evidence": "https://example.org/clamp"},
            {**base, "engine": "amici", "engine_version": "1.2.0", "status": "timeout",
             "error": "TIMEOUT: no result"}]
    snap = summary.Snapshot(Path("ss-net/bngsim-0.19.0-x"),
                            {"suite": "ss-net", "capabilities": ["steady_state"]}, rows, [])
    text = "\n".join(summary._headline(snap))
    assert ("- Not judged: 1 (1 where our harness's own check of BNGsim's answer scored a "
            "DIFF wrongly, so the DIFF is not BNGsim's):") in text
    assert ("  - #10 imoto, our harness's engine-free checks of BNGsim 0.19.0: the reader "
            "missed the clamp ([evidence](https://example.org/clamp))") in text
    assert "ran a reference wrongly" not in text
    assert summary.harness_failures(rows) == []


def test_a_diff_our_harness_caused_where_another_reference_agrees_is_said_to_be_ours():
    # Correct, since another tool agrees; counted and listed as our harness's, not as a
    # disagreement attributed to the reference. Both ways our harness can cause one.
    def job(pos, problem, harness_row):
        base = {"suite": "ss-net", "position": str(pos), "problem": problem,
                "setting": "newton", "job_id": f"steady_state/{problem}/x/newton/correctness",
                "outcome": "DIFF"}
        return [{**base, **harness_row, "status": "DIFF", "attributed_to": "harness",
                 "evidence": "https://example.org/e"},
                {**base, "engine": "amici", "engine_version": "1.2.0", "status": "ok"}]
    rows = (job(1, "m1", {"engine": "engine_free", "engine_version": "0.19.0",
                          "attribution": "check misread"})
            + job(2, "m2", {"engine": "roadrunner", "engine_version": "2.11.0",
                            "attribution": "ran it wrongly"}))
    snap = summary.Snapshot(Path("ss-net/bngsim-0.19.0-x"),
                            {"suite": "ss-net", "capabilities": ["steady_state"]}, rows, [])
    text = "\n".join(summary._headline(snap))
    assert ("- **BNGsim correct: 2 of 2** (2 where another reference agrees and a "
            "disagreement is our harness's, by a reviewed attribution (below))") in text
    assert "the reference's, or a convention's" not in text
    assert "Disagreements where another reference agrees with BNGsim and one was our " in text
    assert ("- #1 m1, our harness's engine-free checks of BNGsim 0.19.0 (our harness): check "
            "misread ([evidence](https://example.org/e))") in text
    assert ("- #2 m2, libRoadRunner 2.11.0 (our harness): ran it wrongly "
            "([evidence](https://example.org/e))") in text
    assert summary.bngsim_tally(summary._groups(rows), ["steady_state"])["harness_agreed"] == 2


def test_every_committed_summary_leads_with_bngsims_result_and_adds_up():
    idx = json.loads((PUBLISHED / summary.INDEX_JSON).read_text())
    for e in idx["suites"]:
        if not e["snapshot"]:
            continue
        t = e["bngsim_result"]
        # A partial snapshot's pending jobs are in no count but their own.
        assert t["jobs"] + t["pending"] == e["correctness"]["jobs"]
        assert t["pending"] == e["correctness"]["outcomes"].get("PENDING", 0)
        assert t["pending"] == 0 or e["partial"]
        assert t["correct"] + t["wrong"] + t["declines"] + t["not_judged"] == t["jobs"]
        assert t["pass"] + t["reference_failed"] + t["attributed"] == t["correct"]
        assert t["pass"] == e["correctness"]["outcomes"].get("PASS", 0)
        assert t["declines"] == e["correctness"]["outcomes"].get("UNSUPPORTED", 0)
        text = (PUBLISHED / e["snapshot"] / "README.md").read_text()
        assert text.index("## BNGsim's result") < text.index("## Correctness") \
            < text.index("## What the reference engines got wrong")
        assert f"- **BNGsim correct: {t['correct']} of {t['jobs']}**" in text


@pytest.mark.parametrize("p", summary.snapshots(PUBLISHED)["nf-xml-signaling"],
                         ids=lambda p: p.name)
def test_network_free_speedups_divide_both_settings_by_nfsim(p):
    readme = (p / "README.md").read_text()
    speed = readme.split("### Speedup (derived)", 1)[1]
    assert ("| # | model | setting | NFsim (standalone) | RuleMonkey vs NFsim (both in BNGsim) |"
            in speed)
    # No standalone RuleMonkey is run, so none is timed or named.
    assert "rm_driver" not in readme and "| rulemonkey |" not in readme


def test_the_standards_section_says_which_set_runs_in_the_suite_conventions():
    entry = {"snapshot": "standards/x/b", "bngsim": {"version": "0.20.0",
             "build_commit": "ffa0ddc5ec43"}, "standard": {"describe": "d", "commit": "c"},
             "counts": {}}
    lines = "\n".join(summary._standards_section([
        {**entry, "name": "sbml-semantic", "conventions": "sbml-test-suite"},
        {**entry, "name": "sens-conformance", "conventions": "bngsim"},
        {**entry, "name": "dsmts"}]))
    assert ("For sbml-semantic, BNGsim runs in its SBML Test Suite mode, which is not its "
            "default.") in lines
    assert "For sens-conformance" not in lines and "For dsmts" not in lines
    # A section whose sets all run at BNGsim's defaults has no such note.
    assert "SBML Test Suite mode" not in "\n".join(summary._standards_section(
        [{**entry, "name": "dsmts"}]))


def _shown_snapshot(suite: str) -> Path:
    """The suite's snapshot the committed index shows, so a new publication does not
    leave a test reading a path it removed."""
    idx = json.loads((PUBLISHED / summary.INDEX_JSON).read_text())
    return PUBLISHED / next(e["snapshot"] for e in idx["suites"]
                            if e["suite"] == suite and e.get("shown"))


def test_psa_exact_anchor_is_both_engines_under_the_psa_protocol():
    """The ∞ row is each engine's exact SSA under the PSA suite's own protocol and
    horizons, timed in the same interleave, not the ssa-net exact row."""
    with (_shown_snapshot("psa-net") / "timing.csv").open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    by_problem = {}
    for r in rows:
        by_problem.setdefault(r["problem"], {})[r["engine"]] = r
    assert len(by_problem) == 10
    for engines in by_problem.values():
        bngsim, reference = engines["bngsim"], engines["run_network"]
        assert bngsim["quantity"] == reference["quantity"] == "psa"
        assert bngsim["setting"] == reference["setting"]
        assert bngsim["rounds"] == reference["rounds"]
        assert bngsim["trajectories"] == reference["trajectories"]
    assert summary._per_trajectory({"sim_median_seconds": "10",
                                    "trajectories": "4"}) == pytest.approx(2.5)
    assert summary._per_trajectory({"sim_median_seconds": "10",
                                    "trajectories": ""}) == pytest.approx(10)


def test_the_psa_table_compares_bngsim_with_run_network_per_trajectory():
    snap = summary.read_snapshot(_shown_snapshot("psa-net"))
    text = summary.snapshot_readme(snap)
    assert ("| model | N_c | BNGsim (s/traj) | run_network (s/traj) | "
            "BNGsim vs run_network | vs own exact | vs run_network |") in text
    assert "| model | N_c | regime | scaled | max m̄ | events |" in text
    assert ("| model | N_c | engine | means vs exact | mean shift d | variance ratio | flag |"
            ) in text
    # Its first row is the exact SSA's (N_c = ∞), whatever the times and verdicts are.
    assert re.search(r"\| #1 Lin 2016 \| ∞ \(exact SSA\) \|(?: [^|\n]+ \|){5}\n", text)
    assert "mean shift d" in text and "per trajectory" in text


def test_psa_timings_are_gated_on_the_cross_engine_check():
    timed = {"status": "timed"}
    assert summary._psa_gate("ok", timed, timed) == (True, "")
    assert summary._psa_gate("DIFF", timed, timed) == (False, "differs")
    assert summary._psa_gate("ok", timed, {"status": "withheld",
                                            "error": "correctness DIFF"}) == (
        False, "withheld: correctness DIFF")
    assert summary._psa_gate("ok", None, timed) == (False, "not timed")
    level = {"verdict": "DIFF", "bn_row": timed, "rn_row": timed, "seconds": 1.0}
    assert summary._psa_cell(level) == "– (differs)"


def test_cold_cost_adds_presim_first_solve_and_shared_input():
    bngsim = {"engine": "bngsim", "role": "warm, in-process",
              "presim_seconds": "2.1", "first_solve_seconds": "0.05"}
    assert summary._cold_value(bngsim, "netgen_seconds", 1.0) == pytest.approx(3.15)
    roadrunner = {"engine": "roadrunner", "role": "warm, in-process",
                  "presim_seconds": "3.0", "first_solve_seconds": "0.1"}
    assert summary._cold_value(roadrunner, "netgen_seconds", 1.0) == pytest.approx(4.1)
    # A fresh subprocess's first solve already includes its start-up; the shared
    # BNG2.pl step is still paid once, beside it.
    fresh = {"engine": "run_network", "role": "fresh subprocess",
             "first_solve_seconds": "0.129"}
    assert summary._cold_value(fresh, "netgen_seconds", 1.0) == pytest.approx(1.129)
    # Network-free, standalone NFsim writes its own BNG-XML in every trajectory,
    # while BNGsim reads the shared one.
    nfsim = {"engine": "nfsim", "role": "fresh subprocess",
             "first_solve_seconds": "10"}
    assert summary._cold_value(nfsim, "xml_seconds", 0.5) == pytest.approx(10.0)
    nf = {"engine": "bngsim", "role": "warm, in-process",
          "presim_seconds": "0.03", "first_solve_seconds": "3.2"}
    assert summary._cold_value(nf, "xml_seconds", 0.45) == pytest.approx(3.68)


def test_a_stored_builds_compile_is_shown_with_its_mark_not_dropped():
    row = {"engine": "amici", "role": "warm, in-process",
           "codegen_from": "stored build", "codegen_seconds": "30",
           "load_seconds": "0.1", "first_solve_seconds": "0.02",
           "codegen_built_on": "Some CPU"}
    assert summary._presim_value(row)[0] == pytest.approx(30.1)
    assert summary._presim_value(row)[1] is True
    assert summary._presim_cell(row) == "30.1†"
    assert summary._cold_cell(row) == "30.1†"


def test_a_blank_presim_is_not_zero():
    row = {"engine": "bngsim", "role": "warm, in-process",
           "first_solve_seconds": "0.1"}
    assert summary._presim_cell(row) == "–"
    assert summary._cold_value(row) is None
    assert summary._cold_cell(row) == "–"


def test_break_even_counts_the_solves_that_repay_the_setup():
    assert summary._break_even(100, 1, 10, 2) == "91"
    assert summary._break_even(5, 1, 10, 2) == "1"
    assert summary._break_even(5, 3, 10, 2) == "one-shot"
    assert summary._break_even(20, 3, 10, 2) == "never"
    assert summary._break_even(None, 1, 10, 2) == "–"


def test_a_head_to_head_set_shows_both_engines_points_not_a_fallback_score():
    """The discontinuity set has no official or fair-runner score. Its row must
    compare BNGsim with AMICI over all their points, not put one job-outcome
    count in both the match and pass columns."""
    entry = {
        "name": "discontinuity",
        "snapshot": "standards/discontinuity/bngsim-x",
        "standard": {"describe": "d", "commit": "c"},
        "counts": {
            "classes": {
                "bngsim": {"right": 80, "refused_as_owed": 5, "wrong_silent": 10,
                          "refused": 5, "answered_where_none_exists": 2,
                          "solver_failure": 3, "timeout": 1},
                "amici": {"right": 70, "wrong_warned": 1, "wrong_silent": 20,
                         "answered_where_none_exists": 4, "solver_failure": 6,
                         "timeout": 2, "cannot_express": 3},
            },
            "cases_by_engine": {"bngsim": 3, "amici": 3},
            "cases_with_points_by_engine": {"bngsim": 2, "amici": 2},
            "points_by_engine": {"bngsim": 106, "amici": 106},
            "refused_split": {"bngsim": {"permitted": 3, "unsupported": 2},
                              "amici": {"permitted": 0, "unsupported": 0}},
            "set_cases": 3,
            "amici_coverage": {"in": 2, "out": 1, "not_built": 0},
            "owes_refusal": {"points_per_engine": 7},
        },
    }
    lines = "\n".join(summary._standards_section([entry]))
    assert "### discontinuity: BNGsim vs AMICI" in lines
    assert "| test set | version | match | pass |" not in lines
    assert ("| engine | cases | with points | points | right | refused as owed | "
            "wrong (warned) | wrong (silent) | refused (permitted) | "
            "refused (unsupported) | answered where none exists | solver failure | "
            "timeout | cannot express |") in lines
    assert ("| BNGsim | 3 | 2 | 106 | 80 (75.5%) | 5 | 0 | 10 | 3 | 2 | 2 | 3 | 1 | 0 |"
            ) in lines
    assert ("| AMICI | 3 | 2 | 106 | 70 (66.0%) | 0 | 1 | 20 | 0 | 0 | 4 | 6 | 2 | 3 |"
            ) in lines
    assert "A permitted refusal" in lines
    assert "passes under the suite's own rules" in lines
    assert "On the 7 points per engine where the case owes a refusal" in lines


def test_the_published_discontinuity_row_shows_its_points_and_failures():
    """The published discontinuity set gets the head-to-head table, built from
    its own index counts: each engine's cases, points and right share, every
    class it has, and its refusals split into permitted and unsupported columns.
    It checks the rule, not one release's numbers, so a results PR stays green."""
    idx = json.loads((PUBLISHED / summary.INDEX_JSON).read_text())
    entry = next(e for e in idx["standards"] if e["name"] == "discontinuity")
    counts = entry["counts"]
    classes, split = counts["classes"], counts["refused_split"]
    lines = summary._standards_section(idx["standards"])
    start = lines.index("### discontinuity: BNGsim vs AMICI")
    table = []
    for line in lines[start + 1:]:
        if line.startswith("|"):
            table.append([c.strip() for c in line.strip("|").split("|")])
        elif table:
            break
    header, rows = table[0], {r[0]: dict(zip(table[0], r)) for r in table[2:]}
    assert header[:5] == ["engine", "cases", "with points", "points", "right"]
    # Not the old fallback: one job-outcome count in both a match and a pass column.
    assert "match" not in header and "pass" not in header
    # Refusals never share one column: the suite's permitted ones pass under its rules.
    assert "refused" not in header
    labels = dict(summary._HEAD_TO_HEAD_CLASSES)
    assert set(rows) == {summary._engine_name(x) for x in classes}
    for engine, c in classes.items():
        row = rows[summary._engine_name(engine)]
        n = counts["points_by_engine"][engine]
        assert row["cases"] == f"{counts['cases_by_engine'][engine]:,}"
        assert row["with points"] == f"{counts['cases_with_points_by_engine'][engine]:,}"
        assert row["points"] == f"{n:,}"
        assert row["right"] == f"{c.get('right', 0):,} ({100 * c.get('right', 0) / n:.1f}%)"
        for kind in ("permitted", "unsupported"):
            value = split[engine][kind]
            assert row.get(f"refused ({kind})", "0") == f"{value:,}"
        assert split[engine]["permitted"] + split[engine]["unsupported"] == c.get("refused", 0)
        for key, value in c.items():
            if key not in ("right", "refused"):
                assert row[labels[key]] == f"{value:,}"
        # Every point is in exactly one class.
        assert sum(c.values()) == n
