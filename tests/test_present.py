"""The presentation rules of the published pages (bench.present, bench.report_html,
bench.figures): paired comparisons only, one direction for every ratio, the median and
range of the per-model ratios with how many models, every failure counted beside the
number and never dropped, and a self-contained HTML report."""

from __future__ import annotations

import json
import math
import re
from collections import Counter

import pytest
from conftest import REPO

from bench import present as P
from bench import specs, summary

PUBLISHED = REPO / "published"


@pytest.fixture(scope="module")
def pages():
    idx = json.loads((PUBLISHED / summary.INDEX_JSON).read_text())
    return idx, summary.pages(idx, PUBLISHED)


def _line(name, bngsim, other, state="", bngsim_state=""):
    return P.Line(1, name, "auto", name, None, summary.CORRECT,
                  bngsim={P.REPEAT: P.Time(bngsim, bngsim_state)},
                  refs={"amici": {P.REPEAT: P.Time(other, state)}})


def _group(lines):
    return P.Group("g", "ode-net", "ode-net/x", "ode-net", "ODE", "per run", "ode",
                   ["amici"], lines, [P.REPEAT])


# The committed pages hold whatever the shown release measured, so the tests that read
# them check rules that hold for any release, not its numbers (a results pull request
# must not need a test edit); the wording of a cell is pinned on made-up data above.
_UNIT = {"µs": 1e-6, "ms": 1e-3, "s": 1.0, "min": 60.0, "h": 3600.0}


def _seconds(cell: str) -> float | None:
    """A time cell's seconds, bold or not; None for anything else (a word, a time
    marked wrong or not judged)."""
    m = re.fullmatch(r"(\*\*)?([0-9.]+) (µs|ms|s|min|h)(\*\*)?", cell.strip())
    if not m or m.group(1) != m.group(4):
        return None
    return float(m.group(2)) * _UNIT[m.group(3)]


def assert_fastest_in_bold(row: str) -> None:
    """In a row of times, the fastest correct time is the bold one (ties may both be),
    and there is one whenever two or more correct times stand side by side."""
    cells = [c.strip() for c in row.strip().strip("|").split(" | ")][1:]
    times = [(c.startswith("**"), _seconds(c)) for c in cells if _seconds(c) is not None]
    bold = [t for b, t in times if b]
    if len(times) > 1:
        assert bold, row
    for t in bold:
        assert t <= min(x for _, x in times), row


SPEED_CELL = re.compile(r"\*\*[0-9.]+×\*\*(?: \[[0-9.]+×, [0-9.]+×\])?<br><sub>faster on "
                        r"(\d+) of (\d+)(?:; ([^<]+))?</sub>")
# How a cell says why a model has no time: a count and one of these words (present's
# missing_text order, and the verdict's results). A new word is a renderer change, and
# this list changes with it; new data never needs it to.
MISSING_WORDS = frozenset(["too slow", "crash", "did not converge", "wrong answer",
                           "unsupported", "declined", "not judged", "withheld", "pending",
                           "not measured", "ensembles of different sizes", "not timed",
                           *summary.SIM_RESULTS, *summary.KIND_RESULT.values()])


# What a cell may say besides the counts (bench.present.notes).
CELL_NOTES = ("times not checked for correctness", "time estimated from plain runs")


def reasons(text: str) -> list[str]:
    """Every ``<count> <why>`` after ``faster on N of M`` in the speed cells of ``text``,
    checking the counts' shape on the way: N <= M, and each piece a count and why or a
    note (``CELL_NOTES``)."""
    out = []
    for m in SPEED_CELL.finditer(text):
        n, of, why = int(m.group(1)), int(m.group(2)), m.group(3)
        assert n <= of, m.group(0)
        for part in (why.split("; ") if why else []):
            if part in CELL_NOTES:
                continue
            # The reference's counts, or BNGsim's after its name: "BNGsim 1 too slow".
            counts = re.fullmatch(r"(?:[^\d,;]+ )?(\d+ [^,]+(?:, \d+ [^,]+)*)", part)
            assert counts, m.group(0)
            out += counts.group(1).split(", ")
    return out


def test_the_median_of_ratios_is_taken_on_a_log_scale():
    assert P.log_median([1.0, 4.0, 2.0]) == 2.0
    # An even count: the geometric mean of the middle two, not their mean.
    assert P.log_median([1.0, 4.0]) == pytest.approx(2.0)
    values = [0.5, 3.0, 8.0, 11.0]
    # Inverting every ratio inverts the median: "BNGsim 3x faster" and "the other 3x
    # slower" are the same statement.
    assert P.log_median([1 / v for v in values]) == pytest.approx(1 / P.log_median(values))
    assert P.log_median([]) is None


def test_a_sweep_row_says_too_slow_where_the_other_simulator_only_ran_out_of_time():
    # "other simulator failed" was every REFERENCE_FAILED row, including the ones where
    # the engine answered nothing because our budget ran out. Slow is not wrong (#280).
    from bench.present import SWEEP_TOO_SLOW, sweep_excluded_label

    slow = {"outcome": "REFERENCE_FAILED", "reference_result": "too slow"}
    assert sweep_excluded_label(slow) == SWEEP_TOO_SLOW
    assert sweep_excluded_label({"outcome": "REFERENCE_FAILED",
                                 "reference_result": "failed"}) == "other simulator failed"
    # A row published before the column existed is judged by its own finding, which
    # holds the error of the engine it names -- only where that is the sweep's other
    # engine alone -- and otherwise keeps the old wording rather than claiming to know.
    assert sweep_excluded_label({"outcome": "REFERENCE_FAILED"}) == "other simulator failed"
    old = {"outcome": "REFERENCE_FAILED", "finding": "REFERENCE_FAILED (amici: TIMEOUT: "
           "no result within the 1200 s per-engine budget (stopped in: first solve))"}
    assert sweep_excluded_label(old, "amici") == SWEEP_TOO_SLOW
    assert sweep_excluded_label(old) == "other simulator failed"  # no pair: no guess
    assert sweep_excluded_label(old, "roadrunner") == "other simulator failed"
    cut = {"outcome": "REFERENCE_FAILED", "finding": "REFERENCE_FAILED (run_network: "
           "TimeoutExpired: Command '['/vast/projects/antigenaut/users/)"}
    assert sweep_excluded_label(cut, "run_network") == SWEEP_TOO_SLOW
    for finding in ("REFERENCE_FAILED (amici, copasi: TIMEOUT: no result within 1200 s)",
                    "REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed "
                    "with status -12)",
                    "REFERENCE_FAILED: amici refuted by copasi, run_network"):
        assert sweep_excluded_label({"outcome": "REFERENCE_FAILED", "finding": finding},
                                    "amici") == "other simulator failed", finding
    # A row that has the column is never second-guessed from its finding.
    assert sweep_excluded_label({**old, "reference_result": "failed"},
                                "amici") == "other simulator failed"
    assert sweep_excluded_label({"outcome": "DIFF"}) == "disagreed"
    assert sweep_excluded_label({"outcome": ""}) == "no outcome"


def test_a_sweep_row_says_declined_where_the_other_simulator_cannot_run_the_model():
    # UNSUPPORTED: the simulator, or our code for running it, cannot run the model
    # faithfully (README). The row's own column, or an older row's finding.
    from bench.present import SWEEP_DECLINED, sweep_excluded_label

    assert sweep_excluded_label({"outcome": "REFERENCE_FAILED",
                                 "reference_result": "declined"}) == SWEEP_DECLINED
    old = {"outcome": "REFERENCE_FAILED", "finding": "REFERENCE_FAILED (amici: RuntimeError: "
           "UNSUPPORTED: the harness cannot read TM's concentration from AMICI's amount)"}
    assert sweep_excluded_label(old, "amici") == SWEEP_DECLINED
    assert sweep_excluded_label(old, "roadrunner") == "other simulator failed"
    crash = {"outcome": "REFERENCE_FAILED", "finding": "REFERENCE_FAILED (amici: "
             "RuntimeError: AMICI simulation failed with status -12)"}
    assert sweep_excluded_label(crash, "amici") == "other simulator failed"


def test_every_ratio_is_the_other_simulators_time_over_bngsims():
    s = _group([_line("a", 1.0, 3.0), _line("b", 2.0, 1.0)]).summary(P.REPEAT, "amici")
    assert s.ratios == [0.5, 3.0]
    assert s.faster == 1 and s.n == 2
    assert P.cell(s) == "**1.2×** [0.50×, 3.0×]<br><sub>faster on 1 of 2</sub>"


def test_a_reference_without_a_usable_time_is_counted_beside_the_median_not_in_it():
    g = _group([_line("a", 1.0, 2.0), _line("b", 1.0, None, "too slow"),
                _line("c", 1.0, None, "too slow"), _line("d", 1.0, 9.0, "wrong answer"),
                _line("e", 1.0, None, "–")])
    s = g.summary(P.REPEAT, "amici")
    # Only the paired, correct model is in the ratios; the wrong answer's time is
    # never compared; a simulator that does not apply is neither.
    assert s.ratios == [2.0]
    assert s.missing == Counter({"too slow": 2, "wrong answer": 1})
    assert P.cell(s) == "**2.0×**<br><sub>faster on 1 of 1; 2 too slow, 1 wrong answer</sub>"


def test_a_model_without_a_usable_bngsim_time_is_not_compared():
    g = _group([_line("a", 1.0, 2.0), _line("b", 3.0, 1.0, bngsim_state="wrong answer")])
    assert g.summary(P.REPEAT, "amici").ratios == [2.0]
    assert g.bngsim_missing(P.REPEAT) == Counter({"wrong answer": 1})


@pytest.mark.parametrize("seconds,text", [
    (0.00314, "3.14 ms"), (0.0009996, "1.00 ms"), (1.12, "1.12 s"), (59.97, "1.00 min"),
    (1375.0, "22.9 min"), (12727.0, "3.54 h"), (4.2e-5, "42.0 µs"), (None, "–")])
def test_times_are_in_the_unit_people_read(seconds, text):
    assert P.duration(seconds) == text


def test_a_share_that_is_not_all_is_never_rounded_up_to_all():
    assert P.share(559, 560) == "559 of 560 (99.8%)"
    assert P.share(560, 560) == "560 of 560 (100%)"
    assert P.share(313, 560) == "313 of 560 (56%)"


def test_every_suite_has_a_short_description():
    assert set(P.SHORT) == set(specs.SUITES)


def test_the_front_page_is_short_and_every_speed_cell_is_paired(pages):
    _, files = pages
    text = files[summary.README]
    assert len(text) < 30_000
    tables = re.findall(r"\n\|[^\n]*\n\|[-:|]+\|\n", text)
    assert len(tables) <= 5
    # Every speed cell is a median, a range where there is more than one model, and
    # the count it covers; never a time beside another simulator's time.
    cells = [c for row in text.splitlines() if row.startswith("| [")
             for c in row.split(" | ") if "<br><sub>" in c and "×" in c]
    assert cells
    for cell in cells:
        assert "faster on " in cell and " s<br>" not in cell, cell
    # A median covering only some models says the rest beside it, with why (the
    # wording is pinned on made-up data in test_a_missing_time_is_counted_not_paired).
    assert SPEED_CELL.search(text)
    reasons(text)
    assert "Above 1× means BNGsim was faster" in text
    # The figure, the HTML report and the detail pages are linked from the front page.
    for target in (f"{P.FIGURE_DIR}/{P.FOREST}", P.HTML_PAGE, P.TIMING_PAGE,
                   P.CORRECTNESS_PAGE, P.STATUS_PAGE, P.GLOSSARY_PAGE, P.SWEEPS_PAGE):
        assert f"]({target})" in text


def _shown_sweeps(idx):
    """The full sweeps of the release the pages show."""
    return [e for e in summary._shown(idx["sweeps"], summary.page_release(idx))
            if not e.get("partial")]


def _compared_figures(idx):
    """The figures of the shown sweeps that compare BNGsim with another simulator on
    some model (``sweep_comparisons``: a pair with no model compared has no row)."""
    from bench import plots

    compared = {c.sweep for c in P.sweep_comparisons(_shown_sweeps(idx), PUBLISHED)}
    return [name for name in plots.FIGURES if any(
        e.get("figure") == name and e["sweep"] in compared for e in _shown_sweeps(idx))]


def test_the_sweeps_are_a_section_of_the_front_page_with_their_figures(pages):
    """A reader of the front page finds the sweeps without looking for them: a line
    under the title links to their section, a section of its own (not under Speed),
    with the figure of every sweep compared with another simulator in it."""
    idx, files = pages
    text = files[summary.README]
    anchor = P._anchor(P.SWEEPS_HEADING)
    top = text[:text.index("\n## ")]
    assert f"](#{anchor})" in top and f"]({P.SWEEPS_PAGE})" in top
    assert f"\n## {P.SWEEPS_HEADING}\n" in text
    section = text[text.index(f"\n## {P.SWEEPS_HEADING}\n"):]
    section = section[:section.index("\n## ", 1)]
    figures = _compared_figures(idx)
    assert figures
    for name in figures:
        assert f"](sweeps/figures/{name})" in section, name
    # The figures of sweeps that compare nothing with another simulator are on
    # sweeps.md, which has every figure and every sweep.
    page = files[P.SWEEPS_PAGE]
    shown = _shown_sweeps(idx)
    for e in shown:
        assert f"[{e['sweep']}]({e['snapshot']}/summary.md)" in page
    for name in {e["figure"] for e in shown}:
        assert re.search(rf"!\[[^\]]+\]\(sweeps/figures/{re.escape(name)}\)", page), name
    # timing.md keeps its Sweeps heading for old links, and sends them there.
    timing = files[P.TIMING_PAGE]
    assert f"]({P.SWEEPS_PAGE})" in timing.split("\n## Sweeps", 1)[1]


def test_the_html_report_carries_the_sweep_figures(pages):
    idx, files = pages
    html = files[P.HTML_PAGE]
    from bench import plots

    sweeps = html[html.index('<h2 id="sweeps">'):html.index('<h2 id="suites">')]
    figures = _compared_figures(idx)
    from html import unescape

    plotted = re.findall(r'<svg id="(f\d+)" class="plot" role="img" aria-label="([^"]+)"',
                         sweeps)
    assert [unescape(label) for _, label in plotted] == [plots.FIGURES[n] for n in figures]
    # A figure's prefix is its place in plots.FIGURES, so adding one renames no other.
    assert [p for p, _ in plotted] == [f"f{list(plots.FIGURES).index(n)}" for n in figures]
    assert "<?xml" not in html and "<!DOCTYPE svg" not in html
    # Several figures on one page: no id twice, every reference to one that is there,
    # and every rule of a figure's style sheet kept to that figure.
    ids = re.findall(r'\bid="([^"]+)"', html)
    assert len(ids) == len(set(ids))
    refs = set(re.findall(r'href="#([^"]+)"', html)) | set(re.findall(r"url\(#([^)]+)\)", html))
    assert refs <= set(ids)
    for prefix, _ in plotted:
        figure = sweeps[sweeps.index(f'<svg id="{prefix}"'):]
        figure = figure[:figure.index("</svg>")]
        sheets = re.findall(r"<style\b[^>]*>(.*?)</style>", figure, flags=re.S)
        assert sheets
        for sheet in sheets:
            sheet = re.sub(r"^\s*<!\[CDATA\[|\]\]>\s*$", "", sheet)
            for selector in re.findall(r"(?:^|\})\s*([^{}]+?)\s*\{", sheet):
                assert all(x.strip().startswith(f"#{prefix} ")
                           for x in re.split(r",(?![^()]*\))", selector)), (prefix, selector)
    # The line under the title points at them.
    top = html[:html.index("<nav>")]
    assert 'href="#sweeps"' in top


def test_sweeps_with_no_comparison_are_still_linked_from_the_front_page(pages):
    """Only settings and structure sweeps for the release (the comparisons not run yet):
    no comparison section, but sweeps.md, which has them, is linked from the top."""
    idx, _ = pages
    only = {**idx, "sweeps": [e for e in idx["sweeps"]
                              if e["sweep"].startswith(("settings-", "structure-"))]}
    assert only["sweeps"]
    files = summary.pages(only, PUBLISHED)
    front, html, page = files[summary.README], files[P.HTML_PAGE], files[P.SWEEPS_PAGE]
    assert f"\n## {P.SWEEPS_HEADING}\n" not in front
    top = front[:front.index("\n## ")]
    assert f"]({P.SWEEPS_PAGE})" in top
    assert f"#{P._anchor(P.SWEEPS_HEADING)}" not in front
    assert 'id="sweeps"' not in html and f"{P.SWEEPS_PAGE}\"" in html
    assert "## Figures" in page and "also shows the comparisons" not in page
    assert "## BNGsim compared with another simulator" not in page


def test_without_sweeps_no_page_mentions_them():
    idx = {"bngsim_release": {}, "skipped_releases": {}, "provisional_releases": {},
           "suites": [], "standards": [], "sweeps": []}
    files = summary.pages(idx)
    assert "## Sweeps" not in files[summary.README] + files[P.TIMING_PAGE]
    assert "No sweeps are published" in files[P.SWEEPS_PAGE]
    assert "Large collections of models" not in files[P.HTML_PAGE]
    assert 'id="sweeps"' not in files[P.HTML_PAGE]


def test_a_sweep_figure_keeps_its_shape_in_the_html_report():
    from bench import report_html

    svg = ('<?xml version="1.0"?>\n<!DOCTYPE svg PUBLIC "x"\n  "y">\n'
           '<svg xmlns:xlink="http://www.w3.org/1999/xlink" width="10pt" viewBox="0 0 10 10">'
           "<metadata>m</metadata><defs><style type=\"text/css\">*{stroke: red}</style>"
           '<path id="m1" d="M 0.123456 1.5\nL -2.987654 3"/><clipPath id="c1"/></defs>'
           '<g clip-path="url(#c1)"><use xlink:href="#m1" x="1.234567" y="2.5"/></g></svg>')
    out = report_html._plot(svg, "sfig", "A <figure>")
    assert out.startswith('<svg id="sfig" class="plot" role="img" '
                          'aria-label="A &lt;figure&gt;" xmlns:xlink=')
    assert "<metadata>" not in out and "<?xml" not in out and "DOCTYPE" not in out
    assert 'id="sfig-m1" d="M 0.12 1.5\nL -2.99 3"' in out
    assert 'clip-path="url(#sfig-c1)"' in out and 'xlink:href="#sfig-m1"' in out
    assert 'x="1.23" y="2.5"' in out
    # The viewBox is the figure's own, never rounded.
    assert 'viewBox="0 0 10 10"' in out and 'width="10pt"' in out
    assert "#sfig *{stroke: red}" in out
    # Every selector of every rule, in a CDATA wrapper too; an at-rule cannot be scoped.
    assert report_html._scoped("<![CDATA[\n*{a: b}\n.x, g > path {c: d}\n]]>", "p") == \
        "<![CDATA[#p *{a: b}#p .x, #p g > path{c: d}\n]]>"
    assert report_html._scoped("a:is(.x, .y){c: d}", "p") == "#p a:is(.x, .y){c: d}"
    for sheet in ("@media print{*{a: b}}", '@import url("x.css");'):
        with pytest.raises(ValueError, match="at-rule"):
            report_html._scoped(sheet, "p")


def test_the_timing_page_has_one_number_per_cell(pages):
    _, files = pages
    text = files[P.TIMING_PAGE]
    suites = text.split("\n## Sweeps", 1)[0]
    rows = [r for r in suites.splitlines() if r.startswith("| [")]
    assert rows
    for row in rows:
        for cell in row.split(" | ")[1:]:
            cell = cell.strip(" |")
            # A time, a time marked wrong, or a word saying why there is none: no
            # ratio, no second time.
            assert "×" not in cell and "<br>" not in cell, row
        assert_fastest_in_bold(row)
    assert any(_seconds(c) for r in rows for c in r.split(" | "))


def test_the_html_report_is_self_contained(pages):
    _, files = pages
    html = files[P.HTML_PAGE]
    assert html.startswith("<!doctype html>")
    assert "<script src" not in html and "<link" not in html
    # A figure's url(#id) points inside the page; any other url() would load something.
    assert "@import" not in html and not re.search(r"url\((?!#)", html)
    # Every link is to the repository or a model's source, never a resource to load.
    for src in re.findall(r'\bsrc="([^"]+)"', html):
        pytest.fail(f"external resource {src}")
    assert html.count("<svg") >= 1
    assert "Above 1× means BNGsim was faster" in html


def test_the_figure_is_a_function_of_the_comparisons(pages):
    _, files = pages
    svg = files[f"{P.FIGURE_DIR}/{P.FOREST}"]
    assert svg.startswith("<svg") and svg.rstrip().endswith("</svg>")
    assert "BNGsim faster →" in svg and "← BNGsim slower" in svg
    # One dot per model and comparison, each with its model and ratio on hover.
    assert re.search(r"<title>Lang 2024: [0-9.]+×</title>", svg)


def test_the_status_is_a_sentence_on_the_front_page_and_a_table_on_its_own(pages):
    idx, files = pages
    front = files[summary.README]
    assert "## Status" in front and "| suite | models | tests |" not in front
    assert "| suite | models | tests |" in files[P.STATUS_PAGE]


def test_the_judging_rule_is_stated_as_agreement_not_as_bngsims_verdict(pages):
    _, files = pages
    for name in (summary.README, P.CORRECTNESS_PAGE):
        text = files[name]
        assert "agreed with BNGsim's checked answer" not in text
        assert "counts against BNGsim" in text


def test_a_sweep_summary_uses_its_middle_80_percent():
    c = P.SweepComparison("rr-sbml", "s", "roadrunner", "ODE", "BioModels", 10,
                          [float(v) for v in range(1, 11)], [])
    assert c.median == pytest.approx(math.sqrt(30))
    assert c.p10 < c.median < c.p90


def test_a_reference_that_failed_its_correctness_job_is_named_by_how_it_failed(pages):
    _, files = pages
    text = files[summary.README]
    # timing.csv says "crash" for every reference its correctness job failed; the
    # verdict says what it was (did not converge, wrong answer), so each reason in a
    # speed cell is a count and a word from the verdict's vocabulary.
    for piece in reasons(text):
        assert piece.split(" ", 1)[1] in MISSING_WORDS, piece


def test_a_sweep_says_which_models_it_left_out_and_why_bngsims_first(pages):
    _, files = pages
    rows = [r for r in files[summary.README].splitlines() if r.startswith("| [rm-")]
    assert rows
    for row in rows:
        left = row.rstrip(" |").rsplit(" | ", 1)[-1].strip()
        pieces = left.split(", ") if left else []
        # Each is a count and why; BNGsim's own reasons come first.
        assert all(re.fullmatch(r"\d+ .+", p) for p in pieces), row
        own = [" BNGsim " in f" {p} " for p in pieces]
        assert own == sorted(own, reverse=True), row


def test_a_time_no_correctness_test_checked_says_so(pages):
    _, files = pages
    text = files[summary.README]
    once = text[text.index("### One run from scratch"):]
    # A whole fit runs once, from a fresh start, and has no answer of its own to check.
    assert re.search(r"one whole fit\)</sub> \| \*\*[0-9.]+×\*\*", once)
    assert re.search(r"(?:; |<sub>faster on \d+ of \d+; )times not checked for correctness</sub>",
                     once)
    # Central finite differences are 2N plain runs, computed rather than measured.
    assert "time estimated from plain runs" in text


def test_the_status_page_does_not_point_to_itself(pages):
    _, files = pages
    assert f"]({P.STATUS_PAGE})" not in files[P.STATUS_PAGE]


def test_a_large_share_is_rounded_down():
    assert P.share(9999, 10000) == "9999 of 10000 (99.9%)"


def test_a_model_link_opens_the_model_file_itself():
    # Its raw text at the pinned commit, not GitHub's page about it, which may also go
    # through a redirect where the repository has moved (Benchmark-Models-PEtab).
    src = {"repo": "Benchmarking-Initiative/Benchmark-Models-PEtab", "commit": "4d20850",
           "path": "Benchmark-Models/Fujita_SciSignal2010/model_Fujita_SciSignal2010.xml"}
    assert summary.model_url(src) == (
        "https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/"
        "4d20850/Benchmark-Models/Fujita_SciSignal2010/model_Fujita_SciSignal2010.xml")
    assert summary.model_url({"repo": "r"}) is None


def test_any_simulator_can_be_the_one_compared_against():
    g = _group([_line("a", 1.0, 3.0), _line("b", 2.0, 1.0), _line("c", 1.0, 4.0)])
    over_bngsim = g.summary(P.REPEAT, "amici")
    over_amici = g.summary(P.REPEAT, P.BNGSIM, base="amici")
    # The same pairs, each ratio inverted, so the median is inverted too.
    assert sorted(1 / r for r in over_bngsim.ratios) == pytest.approx(over_amici.ratios)
    assert over_amici.median == pytest.approx(1 / over_bngsim.median)
    assert over_amici.faster == 1 and over_amici.base == "amici"
    # The base's own failures are named by the base.
    g = _group([_line("a", 1.0, None, "too slow"), _line("b", 1.0, 2.0)])
    s = g.summary(P.REPEAT, P.BNGSIM, base="amici")
    assert "AMICI 1 too slow" in P.notes_of(s)


def test_the_html_report_switches_the_simulator_compared_against(pages):
    _, files = pages
    html = files[P.HTML_PAGE]
    assert '<select id="base">' in html and '<option value="amici">AMICI</option>' in html
    # BNGsim's view shows without JavaScript; each other view waits for the selector.
    assert '<div data-base="bngsim">' in html and '<div data-base="amici" hidden>' in html
    assert "AMICI faster →" in html and "Above 1× means AMICI was faster" in html


def test_every_simulator_has_one_name_and_its_key_says_how_it_is_timed(pages):
    import csv
    _, files = pages
    front = files[summary.README]
    # The BioNetGen programs and BNGsim's two network-free methods are told apart.
    for name in ("BioNetGen 2 (run_network)", "BioNetGen 2 (NFsim)", "BioNetGen 3",
                 "BNGsim (RuleMonkey)", "BNGsim (NFsim)"):
        assert f"| {name} |" in front
    assert P.NOT_RUN in front
    # The key's "how it is timed" agrees with every timing row's role.
    roles = {"run_network": "fresh subprocess", "nfsim": "fresh subprocess",
             "bng3": "in-process, reads the .net in every run", "roadrunner": "warm, in-process",
             "copasi": "warm, in-process", "amici": "warm, in-process"}
    key = {fam: how for name, (fam, _, how) in P.KEY.items()}
    assert "new process" in key["run_network"] and "new process" in key["nfsim"]
    assert "reading the .net file again" in key["bng3"]
    for path in PUBLISHED.glob("*/bngsim-*/timing.csv"):
        for r in csv.DictReader(path.open()):
            want = roles.get(r.get("engine") or "")
            if want and r.get("role"):
                assert r["role"].startswith(want), (path, r["engine"], r["role"])


def test_the_rules_the_committed_pages_are_held_to_catch_what_they_should():
    assert_fastest_in_bold("| [m](u) | **3.17 ms** | 30.2 ms | 1.93 min | too slow |")
    assert_fastest_in_bold("| [m](u) | 997 ms | **652 ms** | 29.0 s |")
    assert_fastest_in_bold("| [m](u) | 1.00 s | too slow |")  # one time: no bold needed
    assert _seconds("3.17 ms") == pytest.approx(0.00317) and _seconds("**1.93 min**") > 115
    assert _seconds("3.17 ms ✗") is None and _seconds("**3.17 ms") is None
    for bad in ("| [m](u) | **30.2 ms** | 3.17 ms |",      # bold is not the fastest
                "| [m](u) | 30.2 ms | 3.17 ms |"):         # two times and no bold
        with pytest.raises(AssertionError):
            assert_fastest_in_bold(bad)
    cell = "**3.0×** [1.1×, 5.0×]<br><sub>faster on 7 of 7; 3 too slow; {}</sub>"
    assert reasons(cell.format("time estimated from plain runs")) == ["3 too slow"]
    assert reasons("**2.0×**<br><sub>faster on 1 of 1; BNGsim 1 too slow, 2 crash</sub>") \
        == ["1 too slow", "2 crash"]
    with pytest.raises(AssertionError):
        reasons("**2.0×**<br><sub>faster on 3 of 1</sub>")
    with pytest.raises(AssertionError):
        reasons("**2.0×**<br><sub>faster on 1 of 1; too slow</sub>")



def test_a_reference_that_failed_its_correctness_job_is_shown_by_how_it_failed():
    """timing.csv says crash for every reference its correctness job failed, whatever it
    was; the cell takes the correctness result's word instead."""
    row = {"status": "crash"}
    assert P._time(row, P.REPEAT, "did not converge", None, 0.0, "ode").state == "did not converge"
    assert P._time(row, P.REPEAT, "wrong answer", None, 0.0, "ode").state == "wrong answer"
    assert P._time(row, P.REPEAT, None, None, 0.0, "ode").state == "crash"
    # A time withheld for an attribution stays withheld whatever the result.
    assert P._time({"status": "withheld"}, P.REPEAT, "wrong answer", None, 0.0, "ode").state \
        == P.NOT_TIMED.get("withheld", "withheld")
