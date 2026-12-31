"""Readable summaries of the published results, generated from the published data.

    published/<suite>/<label>/README.md   one snapshot: what it measured on what, every
                                          member's correctness, the timings
    published/README.md                   the results page: one bngsim release's results,
                                          correctness first (each simulator's tally),
                                          then a table per suite, the sweep figures,
                                          sharding and standards; every snapshot's status
    published/index.json                  the same index, machine-readable
    published/reference-failures.md       every reference-engine failure on the suites
                                          the page shows, by engine, each with its
                                          upstream issue (bench.ledger)

published/ holds one snapshot per suite (``publish.replace_older``): the page shows the
suites of the newest bngsim release any suite was published for, and names the others
as not yet run on it. A snapshot's README is a function of that snapshot's
manifest.json, correctness.csv and timing.csv (and, for PSA, its job records'
accuracy), and its CSVs of its manifest and job records (``publish.snapshot_tables``).
The index is a function of the snapshots, problems/ and the
code (``bench.staleness``), and of the newest bngsim release seen on PyPI, which
index.json records with the day it was looked up. So every one of these files can be
regenerated from what is committed: tests/test_summary.py does so and fails on any
difference, and ``bench publish --index`` rewrites them, the CSVs included.
"""

from __future__ import annotations

import csv
import io
import json
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from statistics import geometric_mean, median
from typing import Any

from . import attribution, specs, staleness

INDEX_SCHEMA = 2
README = "README.md"
INDEX_JSON = "index.json"

# What each suite tests, in complete sentences for readers without context (the suites
# themselves are specs.SUITES). Where a suite tests a model more than one way, the
# description says what each setting named in its table means.
_NET = "reaction networks (.net files) that BioNetGen generates from published BNGL models"
_SS_SETTINGS = ("Each model has two tests of the same BNGsim calculation. The amici-direct "
                "test adds AMICI's two Newton-solver modes to the reference simulators of "
                "the other test.")
_NF_SETTINGS = ("Each model is tested with both of BNGsim's network-free methods: "
                "nf_reject, which uses the NFsim code built into BNGsim, and nf_exact, "
                "which uses the built-in RuleMonkey code.")
DESCRIPTIONS = {
    "fit-net": "This suite tests parameter fitting with PyBioNetFit (PyBNF), with BNGsim or "
               "BioNetGen simulating the model, on curated fitting problems from "
               "BNGL-Models.",
    "ode-net": "This suite tests simulation with ordinary differential equations (ODEs) "
               f"of {_NET}.",
    "ode-sbml": "This suite tests ODE simulation of published SBML models, read as they "
                "are.",
    "ssa-sbml": "This suite tests exact stochastic simulation (Gillespie's algorithm) of "
                "published SBML models, with amounts taken as molecule counts.",
    "ss-net": f"This suite tests steady-state calculation for {_NET}. {_SS_SETTINGS}",
    "ss-sbml": "This suite tests steady-state calculation for published SBML models, read "
               f"as they are. {_SS_SETTINGS}",
    "ssa-net": f"This suite tests exact stochastic simulation (Gillespie's algorithm) of "
               f"{_NET}.",
    "psa-net": "This suite tests partial scaling (PSA), an approximate stochastic method, "
               f"on {_NET}.",
    "sens-net": f"This suite tests forward sensitivity analysis of {_NET}. This method "
                "computes the derivatives of a model's solution with respect to its "
                "parameters by solving extra equations along with the model. "
                "Sensitivities are computed for every independent parameter (auto) and, "
                "where the original study fitted fewer than 10 parameters, separately "
                "for those (fitted).",
    "ode-antimony": "This suite tests ODE simulation of Antimony files converted from "
                    "ode-net and ode-sbml models. Each model has two tests: BNGsim on the "
                    "Antimony file against BNGsim on the original file (self-consistency), "
                    "and BNGsim against the reference simulators (with references).",
    "sens-sbml": "This suite tests forward sensitivity analysis of SBML models from the "
                 "PEtab benchmark collection.",
    "nf-xml-aggregation": "This suite tests network-free simulation of multivalent "
                          "aggregation models, read from the BioNetGen XML files "
                          "generated from published BNGL models. Network-free "
                          "simulation applies the rules of a model directly, without "
                          f"generating its reaction network. {_NF_SETTINGS}",
    "nf-xml-signaling": "This suite tests network-free simulation of signaling and gene "
                        "circuit models, read from the BioNetGen XML files generated from "
                        f"published BNGL models. {_NF_SETTINGS}",
}

# Job outcomes in the order a tally lists them; any other comes after, by name.
OUTCOMES = ("PASS", "REFERENCE_FAILED", "DIFF", "UNSUPPORTED", "EXCEPTION", "TIMEOUT",
            "BAD_TEST", "NOT_APPLICABLE", "PENDING")
OUTCOME_MEANINGS = {
    "PASS": "BNGsim agreed with every reference simulator. Counted as correct.",
    "REFERENCE_FAILED": "BNGsim agreed with every reference simulator that gave an answer. "
                        "Another crashed, timed out or was contradicted by two other "
                        "simulators. Counted as correct.",
    "DIFF": "BNGsim disagreed with a reference simulator that no other simulator "
            "contradicts. Counted as wrong, unless a review traced every such disagreement "
            "to the reference simulator (published/attributions.yaml); then counted as "
            "correct.",
    "UNSUPPORTED": "BNGsim declined the model or protocol and said why. Counted as "
                   "declined.",
    "EXCEPTION": "BNGsim failed on a model that a reference simulator ran. Counted as "
                 "wrong.",
    "TIMEOUT": "BNGsim did not finish in the time allowed -- its run, or a build its "
               "run needs. Counted as wrong.",
    "BAD_TEST": "The model could not be prepared, or every simulator failed. Not judged.",
    "NOT_APPLICABLE": "No reference simulator can run the model (for example, BNG3 on an "
                      "SBML model with no faithful BNGL form), so there is nothing to "
                      "compare. Not judged.",
    "PENDING": "The test had no result yet when the suite's results were published, and "
               "the results are marked partial. Counted only as pending.",
}
# What BNGsim's result on a job is, for people, from the job's correctness.csv rows
# (``bngsim_result``). The outcome codes stay in the CSVs; the tables say these.
CORRECT, WRONG, DECLINES, NOT_JUDGED = "correct", "wrong", "declines", "not judged"
PENDING = "pending"
RESULT_WORDS = {
    "PASS": "correct", "REFERENCE_FAILED": "correct", "attributed": "correct (attributed)",
    "DIFF": "wrong (DIFF)", "EXCEPTION": "wrong (error)", "TIMEOUT": "wrong (timeout)",
    "UNSUPPORTED": "declines", "BAD_TEST": "not judged",
    "NOT_APPLICABLE": "not judged (no applicable reference)",
    "harness": "not judged (our harness)",
    "harness_agreed": "correct (the DIFF is our harness's)", "PENDING": "pending",
}
# A capability whose DIFF can come from something no reference row shows (sens: BNGsim's
# own configurations, its observables, its likelihood and gradient checks): an
# attribution of its rows never makes the job correct.
ROWLESS_DIFF = frozenset({"sens"})
REFERENCE_FAILURES = "reference-failures.md"
# The section that lists what a reference did on its own, and the anchor that
# links to it. A run that was only too slow is in it and is not a failure, so the
# title says both and the counts keep them apart (#280).
REFERENCE_SECTION = "What the reference engines got wrong, and where they were too slow"
REFERENCE_ANCHOR = "#" + REFERENCE_SECTION.lower().replace(",", "").replace(" ", "-")
# Environment versions, not engine labels: ``bionetgen`` is BioNetGen 2's
# distribution (run_network, NFsim), while BNG3 is the separate 3.x package that
# happens to share the PyPI/import name. The fitting application is PyBioNetFit
# (PyBNF), not PyBioNetGen; its ``bionetgen`` backend is labelled separately in the
# fit tables (``_fit_engine_label``).
ENGINE_NAMES = {"bionetgen": "BioNetGen 2 distribution", "roadrunner": "libRoadRunner",
                "copasi": "COPASI", "amici": "AMICI",
                "bng3": "BioNetGen 3 (BNG3)", "nfsim": "NFsim", "scipy": "SciPy",
                "catalyst": "Catalyst.jl", "antimony": "Antimony", "petab": "PEtab"}


def _fit_engine_label(engine: str, capability: str = "") -> str:
    """The human name of a fit-table engine. The job/CSV id ``bionetgen`` is
    PyBioNetFit's legacy-backend setting, not the PyBioNetGen library's name."""
    return "PyBioNetFit" if capability == "fit" and engine == "bionetgen" else engine
# A per-reference status as a table cell (correctness.csv's ``status``).
STATUS_CELLS = {"ok": "ok", "crash": "crash", "timeout": "too slow",
                "n/a": "unsupported", "not_applicable": "–"}
# Which half of the ODE gate a DIFF failed (correctness.csv's ``failed_check``).
FAILED_CHECKS = {"vendored": "failed bngsim's vendored verdict",
                 "species": "failed the per-species check",
                 "both": "failed both the vendored verdict and the per-species check"}
NOT_TIMED = {"crash": "crash", "timeout": "too slow", "n/a": "unsupported",
             "not_applicable": "not applicable"}
FORMAT_DOC = "docs/published_format.md"


# --------------------------------------------------------------------------- #
# Reading a snapshot
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Snapshot:
    path: Path
    manifest: dict[str, Any]
    correctness: list[dict[str, str]]
    timing: list[dict[str, str]]

    @property
    def suite(self) -> str:
        return self.manifest["suite"]

    @property
    def label(self) -> str:
        return self.path.name


def _read_csv(path: Path) -> list[dict[str, str]]:
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def read_snapshot(path: Path) -> Snapshot:
    path = Path(path)
    return Snapshot(path, json.loads((path / "manifest.json").read_text(encoding="utf-8")),
                    _read_csv(path / "correctness.csv"), _read_csv(path / "timing.csv"))


def snapshots(published: Path) -> dict[str, list[Path]]:
    """Every core-suite snapshot directory under ``published``, by suite, oldest
    first (by the manifest's ``published`` time, then the label).

    A sharding snapshot (``published/sharding/<label>/``) is two levels down as
    well, but it is a separate track, indexed by ``bench.sharding.index``: it is
    not a suite snapshot and is left out here.
    """
    out: dict[str, list[tuple[str, str, Path]]] = {}
    for man in sorted(Path(published).glob("*/*/manifest.json")):
        m = json.loads(man.read_text(encoding="utf-8"))
        suite = m.get("suite") or man.parent.parent.name
        if suite == "sharding" or m.get("kind") == "sharding":
            continue
        out.setdefault(suite, []).append(
            (m.get("published") or "", man.parent.name, man.parent))
    return {s: [p for _, _, p in sorted(v)] for s, v in sorted(out.items())}


# --------------------------------------------------------------------------- #
# Formatting
# --------------------------------------------------------------------------- #
def _natural(name: str) -> list[Any]:
    """Sort key putting ``nc=30`` before ``nc=100``."""
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", name)]


def _sig(x: float, digits: int) -> str:
    if x >= 10 ** digits:
        return f"{x:.0f}"
    if x >= 1e-4:
        return f"{x:#.{digits}g}".rstrip(".")
    return f"{x:.{digits - 1}e}"


def seconds(text: str | None, digits: int = 3) -> str:
    """A time in seconds as people read it: three significant figures (no exponent
    from 0.0001 s up)."""
    return "" if text in (None, "") else _sig(float(text), digits)


def solve_cells(median: str | None, low: str | None, high: str | None) -> tuple[str, str]:
    """A median and its confidence interval, to as many significant figures (3 to 6)
    as it takes for the interval's ends to differ."""
    if median in (None, ""):
        return "", ""
    if low in (None, "") or high in (None, ""):
        return seconds(median), ""
    for digits in range(3, 7):
        lo, hi = seconds(low, digits), seconds(high, digits)
        if lo != hi:
            break
    return seconds(median, digits), f"{lo}–{hi}"


def _ratio(x: float) -> str:
    return f"{x:.0f}" if x >= 10 else f"{x:#.2g}".rstrip(".")


def _cell(text: Any) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def one_line(text: str | None, limit: int = 200) -> str:
    """The first line of an error, cut at ``limit`` characters, as a code span."""
    first = (text or "").strip().splitlines()[0].strip() if (text or "").strip() else ""
    if len(first) > limit:
        first = first[: limit - 1].rstrip() + "…"
    tick = "``" if "`" in first else "`"
    pad = " " if tick == "``" else ""
    return f"{tick}{pad}{first}{pad}{tick}" if first else ""


def _table(header: list[str], align: str, rows: list[list[str]]) -> list[str]:
    seps = {"l": "---", "r": "--:", "c": ":-:"}
    return (["| " + " | ".join(header) + " |",
             "|" + "|".join(seps[a] for a in align) + "|"]
            + ["| " + " | ".join(_cell(c) for c in r) + " |" for r in rows])


def tally(outcomes: list[str]) -> str:
    """``4 PASS, 6 REFERENCE_FAILED``, in the order of OUTCOMES."""
    counts = Counter(outcomes)
    order = [o for o in OUTCOMES if o in counts] + sorted(set(counts) - set(OUTCOMES))
    return ", ".join(f"{counts[o]} {o}" for o in order)


def _positions(ps: list[int]) -> str:
    """``1-4, 7``."""
    ps = sorted(set(ps))
    runs: list[list[int]] = []
    for p in ps:
        if runs and p == runs[-1][-1] + 1:
            runs[-1].append(p)
        else:
            runs.append([p])
    return ", ".join(f"#{r[0]}" if len(r) == 1 else f"#{r[0]}-{r[-1]}" for r in runs)


def _when(stamp: str | None) -> str:
    m = re.match(r"^(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2})", stamp or "")
    return f"{m.group(1)} {m.group(2)} UTC" if m else (stamp or "")


# --------------------------------------------------------------------------- #
# One snapshot's README
# --------------------------------------------------------------------------- #
def _groups(rows: list[dict[str, str]]) -> list[tuple[tuple[int, str], list[dict[str, str]]]]:
    """Rows grouped by job, each keyed by its (position, setting), in the order the CSV
    lists them. A member may have more than one correctness job in a setting (ode-antimony:
    the check of the conversion and the reference engines); a correctness row names its
    job (``job_id``), so each is its own group, under the same key. A row with no job
    (timing.csv) is grouped by (position, setting) alone."""
    out: dict[tuple[int, str, str], list[dict[str, str]]] = {}
    for r in rows:
        out.setdefault((int(r["position"]), r.get("setting") or "", r.get("job_id") or ""),
                       []).append(r)
    return [((pos, setting), g) for (pos, setting, _), g in out.items()]


def _job_label(rows: list[dict[str, str]]) -> str:
    """A job's engines, from its id (``bngsim-vs-bngsim_net``), to tell apart two jobs
    of one member in one setting."""
    parts = (rows[0].get("job_id") or "").split("/")
    return parts[2] if len(parts) > 2 else ""


def _engine_order(names: set[str], manifest: dict[str, Any]) -> list[str]:
    """BNGsim's own engines first, then the references in the order the job ids name
    them (``bngsim-vs-run_network-roadrunner-copasi-amici``), then the rest."""
    named: list[str] = []
    for job in manifest.get("jobs") or []:
        parts = job["job_id"].split("/")
        if len(parts) > 2:
            for n in parts[2].split("-"):
                if n not in named:
                    named.append(n)
    own = sorted((n for n in names if n.startswith("bngsim")), key=_natural)
    refs = [n for n in named if n in names and n not in own]
    rest = sorted(names - set(own) - set(refs), key=_natural)
    return own + refs + rest


def model_url(src: dict[str, Any] | None) -> str | None:
    """A member's model file at its pinned commit, as its raw text, so a link opens the
    model itself rather than GitHub's page about it (and follows no redirect where the
    repository has since moved)."""
    src = src or {}
    if not (src.get("repo") and src.get("commit") and src.get("path")):
        return None
    return f"https://raw.githubusercontent.com/{src['repo']}/{src['commit']}/{src['path']}"


def _member_cell(snap: Snapshot, problem: str) -> str:
    for m in snap.manifest.get("members") or []:
        src = m.get("source") or {}
        if m.get("problem") == problem and src.get("repo") and src.get("commit") \
                and src.get("path"):
            return f"[{problem}]({model_url(src)})"
    return problem


def _size(row: dict[str, str]) -> str:
    sp, rx = row.get("species") or "", row.get("reactions") or ""
    return f"{sp} / {rx}" if sp or rx else ""


def _verdict(row: dict[str, str]) -> str:
    """A reference's cell: ``ok``; a disagreement (``DIFF (species)``, ``refuted``,
    ``DIFF, attributed`` to the reference or ``DIFF, convention``); what it got wrong
    otherwise (``crash``, ``timeout``, ``missing output``, ``wrong answer``,
    ``unsupported``), with ``(our harness)`` where our harness caused it; ``–`` where
    the comparison does not apply."""
    status = row.get("status") or ""
    if status == "DIFF":
        if row.get("refuted_by") or f"{row.get('engine')}: refuted" in (row.get("agreement")
                                                                         or ""):
            return "refuted"
        if row.get("attributed_to") == "reference":
            return "DIFF, attributed"
        if row.get("attributed_to") == "convention":
            return "DIFF, convention"
        if row.get("attributed_to") == "harness":
            return "DIFF (our harness)"
        fc = row.get("failed_check")
        return f"DIFF ({fc})" if fc else "DIFF"
    word = attribution.kind(row) if attribution.is_reference(row.get("engine")) else None
    if word == "wrong answer":
        sub = attribution.subkind(row)
        if sub:
            word = f"wrong answer ({sub})"
    word = word or STATUS_CELLS.get(status, status)
    return f"{word} (our harness)" if row.get("attributed_to") == "harness" else word


def _diff_detail(row: dict[str, str]) -> str:
    """A disagreement with one reference, in a few words: ``amici (max error / peak
    5.2e+219; failed the per-species check)``."""
    bits = []
    if row.get("max_err_over_peak"):
        bits.append(f"max error / peak {float(row['max_err_over_peak']):.2g}")
    if row.get("failed_check") in FAILED_CHECKS:
        bits.append(FAILED_CHECKS[row["failed_check"]])
    return f"{row.get('engine')}" + (f" ({'; '.join(bits)})" if bits else "")


def _standing(row: dict[str, str]) -> bool:
    """A disagreement that stands against BNGsim: not refuted, not attributed (to the
    reference, a convention, or our own harness)."""
    return (row.get("status") == "DIFF" and not row.get("refuted_by")
            and row.get("attributed_to") not in ("reference", "convention", "harness"))


def bngsim_result(rows: list[dict[str, str]], capabilities=()) -> tuple[str, str]:
    """BNGsim's result on one job, from the job's correctness.csv rows: (``correct``,
    ``wrong``, ``declines`` or ``not judged``; how, a key of RESULT_WORDS).

    Correct: it agrees with every reference that ran (PASS, REFERENCE_FAILED, which
    includes a refuted reference), or every disagreement left is attributed to the
    reference or to a convention (published/attributions.yaml). Wrong: a disagreement
    that stands, an error, or running out of time. Declines: it refused the model or
    protocol in its own words (UNSUPPORTED). Not judged (``harness``): every
    disagreement is attributed, one of them to our own harness (it ran the reference
    wrongly, or its own check of BNGsim scored the DIFF wrongly), and no reference
    agreed with BNGsim (another tool: ``attribution.is_external``; then it is correct,
    ``harness_agreed``). Pending: a partial snapshot's job
    with no result yet (PENDING), in no other count."""
    outcome = (rows[0].get("outcome") if rows else "") or ""
    if outcome == "PENDING":
        return PENDING, outcome
    if outcome in ("PASS", "REFERENCE_FAILED"):
        return CORRECT, outcome
    if outcome == "DIFF":
        diffs = [r for r in rows if r.get("status") == "DIFF" and not r.get("refuted_by")]
        if diffs and not any(_standing(r) for r in diffs) \
                and not set(capabilities) & ROWLESS_DIFF:
            # A disagreement our harness caused (it ran the reference wrongly, or its
            # own check scored it wrongly) is neither BNGsim's nor the reference's:
            # unless another reference, another tool, agreed with BNGsim (not BNGsim's
            # own checks, as in attribution.sole_evidence), the job does not judge it.
            if any(r.get("attributed_to") == "harness" for r in diffs):
                if any(r.get("status") == "ok" and attribution.is_external(r.get("engine"))
                       for r in rows):
                    return CORRECT, "harness_agreed"
                return NOT_JUDGED, "harness"
            return CORRECT, "attributed"
        return WRONG, "DIFF"
    if outcome == "UNSUPPORTED":
        return DECLINES, outcome
    if outcome in ("EXCEPTION", "TIMEOUT"):
        return WRONG, outcome
    return NOT_JUDGED, outcome


def bngsim_tally(groups, capabilities=()) -> dict[str, int]:
    """How many jobs BNGsim got right, wrong, declined, and could not be judged on, and
    of the right ones how many with every reference agreeing (``pass``), with a
    reference that failed or was refuted (``reference_failed``), with every
    disagreement attributed (``attributed``), and with a disagreement our harness caused
    and another reference agreeing (``harness_agreed``). ``pending``: the jobs of a partial
    snapshot with no result yet, which are not among the ``jobs`` counted."""
    out = {"jobs": 0, CORRECT: 0, "pass": 0, "reference_failed": 0, "attributed": 0,
           "harness_agreed": 0, WRONG: 0, DECLINES: 0, "not_judged": 0, "harness": 0, PENDING: 0}
    for _, g in groups:
        word, how = bngsim_result(g, capabilities)
        if word == PENDING:
            out[PENDING] += 1
            continue
        out["jobs"] += 1
        out[word if word != NOT_JUDGED else "not_judged"] += 1
        if how == "harness":
            out["harness"] += 1
        if word == CORRECT:
            out[{"PASS": "pass", "REFERENCE_FAILED": "reference_failed"}.get(how, how)] += 1
    return out


# --------------------------------------------------------------------------- #
# Model labels, and each simulator's result
# --------------------------------------------------------------------------- #
# A citation's first author and year: ``Blinov ML, Faeder JR, ... (2006). ...``.
# A citation's first author's surname, with any particles (``van der Meer``), and year.
_CITATION = re.compile(r"\s*((?:[a-z]+\s)*[^\s,]+)[^()]*?\((\d{4})")


def model_label(problem: specs.Problem | dict[str, Any]) -> str:
    """How the results tables name a model: its ``label`` where it gives one, else its
    first publication's first author and year (``Blinov 2006``), else its id. A
    problem or a snapshot manifest's member."""
    get = problem.get if isinstance(problem, dict) else \
        (lambda key, default=None: getattr(problem, key, default))
    if get("label"):
        return str(get("label"))
    for pub in get("publications") or ():
        m = _CITATION.match(str((pub or {}).get("citation") or ""))
        if m:
            return f"{m.group(1)} {m.group(2)}"
    return str(get("id") or get("problem") or "")


def model_labels(problems: list[specs.Problem], suites: list[str]) -> dict[str, str]:
    """Each member of ``suites`` by its label (``model_label``), unique within every
    suite it is in: a member that shares its label with another member of a suite is
    named by its id instead."""
    members = specs.suite_members(problems)
    out: dict[str, str] = {}
    clash: set[str] = set()
    for suite in suites:
        ps = members.get(suite) or []
        counts = Counter(model_label(p) for p in ps)
        for p in ps:
            out[p.id] = model_label(p)
            if counts[out[p.id]] > 1:
                clash.add(p.id)
    return {pid: (pid if pid in clash else text) for pid, text in sorted(out.items())}


# Each simulator's result on one job, as the correctness table counts it.
SIM_RESULTS = ("correct", "wrong answer", "did not converge", "crash", "too slow",
               "unsupported", "not judged")
# BNGsim's result on a job (``bngsim_result``'s how) in those words.
BNGSIM_SIM_RESULT = {"DIFF": "wrong answer", "EXCEPTION": "crash", "TIMEOUT": "too slow",
                     "UNSUPPORTED": "unsupported"}
# What a reference got wrong (``attribution.kind``) in those words.
# A reference that produced no result inside our budget (``attribution.kind``).
TOO_SLOW = "too slow"
KIND_RESULT = {"refuted": "wrong answer", "DIFF (attributed)": "wrong answer",
               "missing output": "wrong answer", "wrong answer": "wrong answer",
               "did not converge": "did not converge", "crash": "crash",
               "too slow": "too slow", "unsupported": "unsupported"}
# A reference run in several modes on one job (run_network at each N_c, AMICI's
# Newton modes, a finite-difference variant) gets the worst of their results; it is
# unsupported only where no mode of it ran.
SIM_RANK = ("wrong answer", "crash", "did not converge", "too slow", "not judged",
            "correct", "unsupported")
# References that are exact answers, not simulators: in no simulator's tally.
ORACLES = ("analytic",)
# Each reference simulator as the results page names it, by its family.
# One name for each, on every page: the toolkit, then the program where the toolkit has
# more than one, so that BioNetGen 2's NFsim is never mistaken for the NFsim inside
# BNGsim (present.KEY says what each is and how it is run).
SIMULATORS = {"run_network": "BioNetGen 2 (run_network)", "roadrunner": "libRoadRunner",
              "copasi": "COPASI", "amici": "AMICI", "nfsim": "BioNetGen 2 (NFsim)",
              "bng3": "BioNetGen 3", "catalyst": "Catalyst.jl", "scipy": "SciPy",
              "bionetgen": "PyBioNetFit + BioNetGen 2"}
SIMULATOR_ORDER = ("run_network", "roadrunner", "copasi", "amici", "nfsim", "bng3",
                   "catalyst", "scipy", "bionetgen")


def _reference_result(row: dict[str, str]) -> str | None:
    """One reference row's result (SIM_RESULTS), or None where it was not run (the
    comparison does not apply, or the job is pending)."""
    status = row.get("status") or ""
    if status in ("", "not_applicable", "pending"):
        return None
    if row.get("attributed_to") == "harness" and status != "n/a":
        return "not judged"  # our harness ran it wrongly: not the engine's result
    k = attribution.kind(row)
    if k:
        return KIND_RESULT.get(k, "crash")
    if status == "DIFF":
        # A convention the engines differ in: neither is wrong. A disagreement that
        # stands against BNGsim: not settled for the reference either.
        return "correct" if row.get("attributed_to") == "convention" else "not judged"
    return "correct" if status == "ok" else "not judged"


def simulator_results(rows: list[dict[str, str]], capabilities=(), *,
                      headline: bool = False) -> dict[str, str]:
    """Each simulator's result on one job (its correctness.csv rows), BNGsim's
    (``bngsim``) and each reference's by family (``attribution.family``): a word of
    SIM_RESULTS. Oracles and the references not run on the job are left out.

    With ``headline``, the extra configurations (``attribution.is_extra_mode``)
    are left out too: the headline totals count an engine at its default or at
    the settings its suite needs, while its extra modes are reported apart."""
    out: dict[str, str] = {}
    word, how = bngsim_result(rows, capabilities)
    if word != PENDING:
        out["bngsim"] = ("correct" if word == CORRECT else
                         "not judged" if word == NOT_JUDGED else
                         BNGSIM_SIM_RESULT.get(how, "wrong answer"))
    found: dict[str, list[str]] = {}
    for r in rows:
        fam = attribution.family(r.get("engine"))
        if not attribution.is_reference(r.get("engine")) or fam in ORACLES:
            continue
        if headline and attribution.is_extra_mode(r):
            continue
        res = _reference_result(r)
        if res:
            found.setdefault(fam, []).append(res)
    for fam, results in found.items():
        out[fam] = min(results, key=SIM_RANK.index)
    return out


def _short_version(text: str) -> str:
    """A version as a table cell: ``1.2.0 + backported fixes``, not the fork it was
    built from; ``4.49.313``, not the wrapper it is driven through."""
    return text.split(" (", 1)[0]


def simulator_tally(snaps: list[Snapshot]) -> list[dict[str, Any]]:
    """Each simulator's results over the jobs of ``snaps``: BNGsim first, then the
    references (SIMULATOR_ORDER, then by name), each with the versions that ran, its jobs (those it ran in) and a count of each
    result (SIM_RESULTS)."""
    counts: dict[str, Counter] = {}
    versions: dict[str, set[str]] = {}
    for snap in snaps:
        caps = snap.manifest.get("capabilities") or []
        for _, g in _groups(snap.correctness):
            for fam, res in simulator_results(g, caps, headline=True).items():
                c = counts.setdefault(fam, Counter())
                c["jobs"] += 1
                c[res] += 1
            for r in g:
                if attribution.is_reference(r.get("engine")) and r.get("engine_version"):
                    versions.setdefault(attribution.family(r.get("engine")), set()).add(
                        _short_version(r["engine_version"]))
        v = (snap.manifest.get("bngsim") or {}).get("version")
        if v:
            versions.setdefault("bngsim", set()).add(str(v))

    def rank(fam: str) -> tuple:
        return (fam != "bngsim",
                SIMULATOR_ORDER.index(fam) if fam in SIMULATOR_ORDER else len(SIMULATOR_ORDER),
                fam)

    return [{"simulator": fam, "name": "BNGsim" if fam == "bngsim" else SIMULATORS.get(fam, fam),
             "versions": sorted(versions.get(fam) or [], key=_natural),
             "jobs": c["jobs"],
             **{k: c[k] for k in SIM_RESULTS}}
            for fam, c in sorted(counts.items(), key=lambda kv: rank(kv[0]))]


def reference_failures(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    """The rows where a reference engine, another tool, got something wrong
    (``attribution.kind``), each with its ``kind``, ``subkind`` and ``symptom``;
    not the ones our harness caused, nor BNGsim's own engines and checks.
    ``extra`` marks a non-default configuration (AMICI's Newton modes), which the
    headline totals leave out."""
    out = []
    for r in rows:
        if not attribution.is_reference(r.get("engine")) or r.get("attributed_to") == "harness":
            continue
        k = attribution.kind(r)
        if k:
            out.append({**r, "kind": k, "subkind": attribution.subkind(r),
                        "symptom": attribution.symptom(r),
                        "extra": attribution.is_extra_mode(r)})
    return out


def collapse(fails: list[dict[str, str]]) -> list[dict[str, str]]:
    """One entry per engine, job and kind of failure: a reference run in several
    variants of one job (run_network at each N_c) that fails each the same way is one
    thing to report, with its variants named (``variants``)."""
    out: dict[tuple, dict[str, Any]] = {}
    for r in fails:
        key = (attribution.family(r.get("engine")), r.get("engine_version"), r.get("suite"),
               r.get("position"), r.get("problem"), r["kind"], r.get("issue") or "")
        entry = out.setdefault(key, {**r, "variants": [], "settings": [], "job_ids": [],
                                     "extra": True, "subkinds": set()})
        entry["extra"] = entry["extra"] and bool(r.get("extra"))
        if r.get("subkind"):
            entry["subkinds"].add(r["subkind"])
        for k, v in (("variants", r.get("engine") or ""), ("settings", r.get("setting") or "")):
            if v not in entry[k]:
                entry[k].append(v)
        if r.get("job_id") and r["job_id"] not in entry["job_ids"]:
            entry["job_ids"].append(r["job_id"])
    for r in out.values():
        r["subkind"] = "; ".join(sorted(r.pop("subkinds", set())))
        r["variants"].sort(key=_natural)
        r["setting"] = ", ".join(r["settings"])
        # A variant that is a mode of a family engine (AMICI's direct Newton) must
        # be named even when it is the only one that failed: the family label alone
        # would hide which configuration got it wrong.
        if len(r["variants"]) > 1 or any(
                attribution.family(v) != v for v in r["variants"]):
            r["symptom"] = f"in {', '.join(r['variants'])}: {r['symptom']}"
    return list(out.values())


def harness_failures(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    """The rows of a reference our harness ran wrongly (not those of its own checks of
    BNGsim, which the headline names)."""
    return [r for r in rows if r.get("attributed_to") == "harness"
            and attribution.is_reference(r.get("engine"))]


def issue_link(url: str) -> str:
    """``[AMICI-dev/AMICI#3620](url)`` for a GitHub issue, else the URL as a link."""
    m = re.match(r"https://github\.com/([^/]+/[^/]+)/issues/(\d+)", url or "")
    return f"[{m.group(1)}#{m.group(2)}]({url})" if m else f"<{url}>"


def issues_cell(text: str | None) -> str:
    """Every issue a row names, linked; what to check before one is filed (``check:
    ...``); or ``not filed yet``."""
    if (text or "").startswith(attribution.CHECK):
        return text or ""
    urls = (text or "").split()
    return ", ".join(issue_link(u) for u in urls) if urls else attribution.NOT_FILED


def _engine_label(row: dict[str, str]) -> str:
    if (row.get("engine") or "").split("@", 1)[0] in attribution.HARNESS_CHECKS:
        # The harness's own check of BNGsim's answer, which BNGsim's label would hide.
        return f"our harness's engine-free checks of BNGsim {row.get('engine_version') or ''}".rstrip()
    if row.get("suite") == "fit-net" and (row.get("engine") or "").split("@", 1)[0] \
            == "bionetgen":
        version = row.get("engine_version")
        return f"PyBioNetFit (BioNetGen {version} backend)" if version \
            else "PyBioNetFit (legacy BioNetGen backend)"
    return attribution.label(row.get("engine") or "", row.get("engine_version") or None)


def _build_text(b: dict[str, Any]) -> str:
    """What the manifest says the bngsim wheel was built with, for the BNGsim line:
    ``; built with klu (without lapack_dense, mir); code generation: <compiler
    --version>``. Empty where the manifest records neither (a snapshot from before
    they were recorded)."""
    out = ""
    f = b.get("features")
    if isinstance(f, dict) and f:
        on = [k for k, v in f.items() if v]
        off = [k for k, v in f.items() if not v]
        out += f"; built with {', '.join(on) or 'no optional features'}"
        if off:
            out += f" (without {', '.join(off)})"
    c = b.get("codegen_compiler")
    if isinstance(c, dict) and (c.get("version") or c.get("command")):
        out += f"; code generation: {c.get('version') or c.get('command')}"
    return out


def _header(snap: Snapshot, provisional: str | None = None) -> list[str]:
    m = snap.manifest
    b = m.get("bngsim") or {}
    engines = ", ".join(f"{ENGINE_NAMES.get(k, k)} {', '.join(map(str, v))}"
                        for k, v in (m.get("engines") or {}).items()
                        if v and k not in attribution.RETIRED)
    h = m.get("harness") or {}
    cores = "; ".join(f"{c.get('upstream')} {c.get('ref')} ({str(c.get('commit'))[:12]})"
                      for c in h.get("parity_core") or [])
    harness = f"bench {', '.join(h.get('bench') or ['?'])}"
    commits = ", ".join(str(c)[:12] for c in h.get("source_commits") or [])
    if commits:
        harness += f" at commit{'s' if len(h['source_commits']) > 1 else ''} {commits}"
    if cores:
        harness += f"; verdict code {cores}"
    node = (m.get("node_type") or "none (no timing)").replace(" | ", ", ")
    n = len(m.get("members") or [])
    what = DESCRIPTIONS.get(snap.suite, snap.suite)
    lines = [
        f"# {snap.suite}: bngsim {b.get('version')} ({b.get('build_commit')})",
        "",
        f"{what} It has {n} models, each run by BNGsim and by the reference simulators "
        "that check it.",
        "This page is generated by `bench publish` from the `manifest.json`, "
        "`correctness.csv` and `timing.csv` files in this directory, so it should not be "
        f"edited by hand. The columns are described in [{FORMAT_DOC}](../../../{FORMAT_DOC}).",
        "",
        f"- BNGsim: {b.get('version')}, build {b.get('build_commit')}{_build_text(b)}",
        f"- Environment: {engines}" if engines else "- Environment: (not recorded)",
        f"- Harness: {harness}",
        f"- Timing node: {node}",
        f"- Published: {_when(m.get('published'))}",
    ]
    if provisional:
        lines.append(f"- Provisional: {provisional}")
    if m.get("partial"):
        p = pending_jobs(m)
        n = p["correctness"] + p["timing"]
        lines.append(f"- Partial: {n} test{'s' if n != 1 else ''} ({p['correctness']} "
                     f"of correctness, {p['timing']} of timing) had no result when these "
                     "results were published. They are marked pending in the tables below "
                     "and left out of every total.")
    return lines


def pending_jobs(manifest: dict[str, Any]) -> dict[str, int]:
    """How many of a snapshot's correctness and timing jobs are pending (PENDING: a
    partial snapshot's jobs with no result)."""
    out = {"correctness": 0, "timing": 0}
    for j in manifest.get("jobs") or []:
        if j.get("outcome") == "PENDING" and j.get("kind") in out:
            out[j["kind"]] += 1
    return out


def _job_file(snap: Snapshot, problem: str, setting: str,
              job_id: str | None = None) -> str | None:
    """The record of a member's correctness job in this snapshot: the job ``job_id``
    where given, else the member's first in its setting."""
    for j in snap.manifest.get("jobs") or []:
        parts = j.get("job_id", "").split("/")
        if j.get("kind") == "correctness" and j.get("problem") == problem \
                and len(parts) > 3 and parts[3] == setting and j.get("file") \
                and (not job_id or j["job_id"] == job_id):
            return j["file"]
    return None


def _where(pos: int, problem: str, setting: str, multi: bool) -> str:
    return f"#{pos} {problem}" + (f" [{setting}]" if multi else "")


def _bngsim_error(rows: list[dict[str, str]]) -> str:
    """BNGsim's own error on a job: its row's (``bngsim``), or the job's."""
    for r in rows:
        if r.get("engine") in (None, "", "bngsim") and r.get("error"):
            return one_line(r["error"])
    return ""


def _record_link(snap: Snapshot, problem: str, setting: str, job_id: str | None = None) -> str:
    f = _job_file(snap, problem, setting, job_id)
    return f"[record]({f})" if f else ""


def _bngsim_issues(rows: list[dict[str, str]]) -> list[str]:
    urls: list[str] = []
    for r in rows:
        for u in (r.get("bngsim_issue") or "").split():
            if u not in urls:
                urls.append(u)
    return urls


def _headline(snap: Snapshot) -> list[str]:
    """BNGsim's own result first: how many jobs it got right, wrong and declined, each
    one it got wrong or declined named and linked, then the count of what the reference
    engines got wrong, which is theirs, not BNGsim's."""
    groups = _groups(snap.correctness)
    caps = snap.manifest.get("capabilities") or []
    multi = len({st for (_, st), _ in groups}) > 1
    t = bngsim_tally(groups, caps)
    parts = []
    if t["pass"]:
        parts.append(f"{t['pass']} with every reference agreeing")
    if t["reference_failed"]:
        parts.append(f"{t['reference_failed']} where a reference failed or was refuted and "
                     "every other one agrees")
    if t["attributed"]:
        parts.append(f"{t['attributed']} where every disagreement is the reference's, or a "
                     "convention's, by a reviewed attribution (below)")
    if t["harness_agreed"]:
        parts.append(f"{t['harness_agreed']} where another reference agrees and a "
                     "disagreement is our harness's, by a reviewed attribution (below)")
    lines = ["", "## BNGsim's result", "",
             f"- **BNGsim correct: {t[CORRECT]} of {t['jobs']}**"
             + (f" ({'; '.join(parts)})" if parts else "")]
    wrong, declined, attributed, ours, pending = [], [], [], [], []
    ours_agreed: list[str] = []  # jobs correct where a disagreement was our harness's
    ours_checks = 0  # of the jobs not judged for our harness, those its own check misjudged
    jobs_of = Counter(key for key, _ in groups)
    for (pos, setting), g in groups:
        word, how = bngsim_result(g, caps)
        where = _where(pos, g[0]["problem"], setting, multi)
        if jobs_of[(pos, setting)] > 1 and _job_label(g):
            where += f" ({_job_label(g)})"
        if word == PENDING:
            pending.append(f"  - {where}: {one_line(g[0].get('error')) or 'no result yet'}")
            continue
        links = [x for x in [_record_link(snap, g[0]["problem"], setting, g[0].get("job_id")),
                             *map(issue_link, _bngsim_issues(g))] if x]
        tail = f" ({', '.join(links)})" if links else ""
        if word == WRONG and how == "DIFF":
            standing = [_diff_detail(r) for r in g if _standing(r)]
            what = ("disagrees with " + ", ".join(standing)) if standing else \
                "disagrees with a check no reference row shows (see the record)"
            wrong.append(f"  - {where}: {what}{tail}")
        elif word == WRONG:
            err = _bngsim_error(g)
            wrong.append(f"  - {where}: {RESULT_WORDS[how]}" + (f", {err}" if err else "")
                         + tail)
        elif word == DECLINES:
            err = _bngsim_error(g)
            declined.append(f"  - {where}: " + (err or "unsupported") + tail)
        elif how == "harness":
            ours_checks += any(r.get("status") == "DIFF" and r.get("attributed_to") == "harness"
                               and not attribution.is_reference(r.get("engine")) for r in g)
            for r in g:
                if r.get("status") == "DIFF" and r.get("attributed_to") == "harness":
                    ev = f" ([evidence]({r['evidence']}))" if r.get("evidence") else ""
                    ours.append(f"  - {where}, {_engine_label(r)}: "
                                f"{r.get('attribution') or ''}{ev}")
        elif how == "harness_agreed":
            for r in g:
                if r.get("status") == "DIFF" and r.get("attributed_to"):
                    ev = f" ([evidence]({r['evidence']}))" if r.get("evidence") else ""
                    ours_agreed.append(f"  - {where}, {_engine_label(r)}"
                                       + (" (our harness)" if r["attributed_to"] == "harness"
                                          else "") + f": {r.get('attribution') or ''}{ev}")
        elif how == "attributed":
            for r in g:
                if r.get("status") == "DIFF" and r.get("attributed_to"):
                    ev = f" ([evidence]({r['evidence']}))" if r.get("evidence") else ""
                    attributed.append(f"  - {where}, {_engine_label(r)}: "
                                      f"{r.get('attribution') or ''}{ev}")
    lines.append(f"- **BNGsim wrong: {t[WRONG]}**" + (":" if wrong else ""))
    lines += wrong
    lines.append(f"- **BNGsim declines: {t[DECLINES]}**" + (" (it refuses the model or "
                 "protocol, saying why):" if declined else ""))
    lines += declined
    if t["not_judged"]:
        others, ours_n = t["not_judged"] - t.get("harness", 0), t.get("harness", 0)
        why = []
        if others:
            why.append(("" if not ours_n else f"{others} where ")
                       + "the model could not be prepared, or every engine failed")
        if ours_n - ours_checks:
            why.append(f"{ours_n - ours_checks} where our harness ran a reference wrongly, "
                       "so its disagreement is neither BNGsim's nor the reference's")
        if ours_checks:
            why.append(f"{ours_checks} where our harness's own check of BNGsim's answer "
                       "scored a DIFF wrongly, so the DIFF is not BNGsim's")
        lines.append(f"- Not judged: {t['not_judged']} ({'; '.join(why)})"
                     + (":" if ours else ""))
        lines += ours
    if pending:
        lines.append(f"- Pending: {len(pending)} (a partial snapshot: no result yet, "
                     "counted in no total above):")
        lines += pending
    fails_all = collapse(reference_failures(snap.correctness))
    fails = [f for f in fails_all if not f.get("extra")]
    extra = [f for f in fails_all if f.get("extra")]
    slow = [f for f in fails if f["kind"] == TOO_SLOW]
    wrong = len(fails) - len(slow)
    lines.append(f"- Reference engines: {wrong} failure{'s' if wrong != 1 else ''} "
                 "of a reference engine on its own"
                 + (f", and {len(slow)} run{'s' if len(slow) != 1 else ''} that only ran out "
                    "of the time budget this harness gave it" if slow else "")
                 + f", listed under [{REFERENCE_SECTION}]({REFERENCE_ANCHOR})"
                 f"; every suite's: [{REFERENCE_FAILURES}](../../{REFERENCE_FAILURES}).")
    if extra:
        lines.append(f"- Non-default modes: {len(extra)} further failure"
                     f"{'s' if len(extra) != 1 else ''} in configurations the harness adds "
                     "(AMICI's Newton steady-state modes), reported apart from the "
                     "engines' headline totals.")
    if attributed:
        lines += ["", "Disagreements attributed to the reference, or to a convention the engines "
                  "differ in (published/attributions.yaml; "
                  "the DIFF stays in correctness.csv):", "", *[x[2:] for x in attributed]]
    if ours_agreed:
        lines += ["", "Disagreements where another reference agrees with BNGsim and one was our "
                  "harness's: it ran a reference wrongly, or its own check scored BNGsim's answer "
                  "wrongly (published/attributions.yaml; the DIFF stays in correctness.csv):", "",
                  *[x[2:] for x in ours_agreed]]
    return lines


def _correctness(snap: Snapshot) -> list[str]:
    groups = _groups(snap.correctness)
    caps = snap.manifest.get("capabilities") or []
    multi = len({s for (_, s), _ in groups}) > 1
    engines = _engine_order({r["engine"] for r in snap.correctness if r.get("engine")},
                            snap.manifest)
    jobs = [j for j in snap.manifest.get("jobs") or [] if j.get("kind") == "correctness"]
    n_members = len(snap.manifest.get("members") or [])
    count = f" ({len(jobs)} correctness jobs)" if len(jobs) != n_members else ""
    lines = ["", "## Correctness", "",
             f"BNGsim's result on each job{count}, then each reference's check of BNGsim: ok; "
             "DIFF (it disagrees; for an ODE, which half of the gate failed); refuted (it "
             "disagrees, and other references agree with BNGsim and disagree with it); DIFF, "
             "attributed (the disagreement is the reference's, by a reviewed attribution); "
             "crash, did not converge (the solver ran and reported no result), too slow "
             "(no result within its time budget), missing output (it returned no value for "
             "a compared species or time), wrong answer (what it returned fails an "
             "engine-free check), unsupported "
             "(it cannot run the model faithfully), each the reference's own failure; – (the "
             "comparison does not apply). The outcome codes are in correctness.csv: "
             f"{tally([g[0]['outcome'] for _, g in groups])}.", ""]
    header = ["#", "model", *(["setting"] if multi else []), "species / reactions",
              "BNGsim", *(_fit_engine_label(e, caps[0] if caps else "")
                          for e in engines)]
    align = "rl" + ("l" if multi else "") + "rl" + "l" * len(engines)
    rows, na = [], {}
    last = None
    for (pos, setting), g in groups:
        by = {r.get("engine") or "": r for r in g}
        problem = g[0]["problem"]
        again, last = pos == last, pos
        _, how = bngsim_result(g, caps)
        rows.append(["" if again else str(pos), "" if again else _member_cell(snap, problem),
                     *([setting] if multi else []), "" if again else _size(g[0]),
                     RESULT_WORDS.get(how, how),
                     *(_verdict(by[e]) if e in by else "" for e in engines)])
        for r in g:
            if r.get("status") == "not_applicable":
                na.setdefault((r["engine"], r.get("error") or ""), []).append(pos)
    lines += _table(header, align, rows)
    lines += _reference_section(snap, multi)
    ours = harness_failures(snap.correctness)
    if ours:
        lines += ["", "Not the engines' failures but our harness's own: it ran the engine "
                  "wrongly, or not the way the engine can run the protocol.", ""]
        seen: dict[tuple[str, str], list[str]] = {}
        for r in ours:
            seen.setdefault((r["engine"].split("@", 1)[0], r.get("attribution") or ""),
                            []).append(_where(int(r["position"]), r["problem"],
                                              r.get("setting") or "", multi))
        lines += [f"- {engine}, {', '.join(dict.fromkeys(ws))}: {why}"
                  for (engine, why), ws in seen.items()]
    if na:
        lines += ["", "Not applicable by design:", ""]
        lines += [f"- {engine}, {_positions(ps)}: {one_line(reason)}"
                  for (engine, reason), ps in na.items()]
    return lines


def _reference_section(snap: Snapshot, multi: bool) -> list[str]:
    """What each reference engine got wrong on its own, by engine, as a list to file
    upstream issues from: engine and version, model, what, one-line symptom, issue.
    Non-default configurations (AMICI's Newton modes) are a separate section: they
    are not in the engine's headline totals."""
    fails_all = collapse(reference_failures(snap.correctness))
    fails = [f for f in fails_all if not f.get("extra")]
    extra = [f for f in fails_all if f.get("extra")]
    lines = ["", f"## {REFERENCE_SECTION}", ""]
    if not fails_all:
        return lines + ["Nothing: every reference that applies ran and agreed with BNGsim, "
                        "or disagreed with it where BNGsim is counted wrong above."]

    def table(rs: list[dict[str, str]]) -> list[str]:
        by_engine: dict[str, list[dict[str, str]]] = {}
        for r in rs:
            by_engine.setdefault(_engine_label(r), []).append(r)
        rows = []
        for e, ers in by_engine.items():
            for r in ers:
                what = r["kind"] + (f" ({r['subkind']})" if r.get("subkind") else "")
                rows.append([e, r["position"], r["problem"],
                             *([r.get("setting") or ""] if multi else []),
                             what, r["symptom"], issues_cell(r.get("issue"))])
        n_slow = sum(1 for r in rs if r["kind"] == TOO_SLOW)
        n_wrong = len(rs) - n_slow
        return [f"{n_wrong} failure{'s' if n_wrong != 1 else ''}"
                + (f", and {n_slow} {'runs that were' if n_slow != 1 else 'run that was'} "
                   "only too slow "
                   "(no result inside this harness's budget, which the symptom names)"
                   if n_slow else "") + ".",
                *_table(["engine", "#", "model", *(["setting"] if multi else []), "what",
                         "symptom", "upstream issue"],
                        "lrl" + ("l" if multi else "") + "lll", rows)]

    if fails:
        by_engine: dict[str, list[dict[str, str]]] = {}
        for r in fails:
            by_engine.setdefault(_engine_label(r), []).append(r)
        counts = "; ".join(
            f"{e} {len(rs)}" + (f" ({sum(1 for r in rs if not r.get('issue'))} "
                                f"{attribution.NOT_FILED})"
                                if any(not r.get('issue') for r in rs) else "")
            for e, rs in by_engine.items())
        lines += [f"{len(fails)} failure{'s' if len(fails) != 1 else ''}, each the reference's "
                  f"own, not BNGsim's: {counts}. "
                  f"Every suite's: [{REFERENCE_FAILURES}](../../{REFERENCE_FAILURES}).", ""]
        lines += table(fails)
    if extra:
        lines += ["", "### Non-default modes", "",
                  "Configurations the harness adds beyond the engine's default (AMICI's "
                  "direct Newton steady-state modes). They are not in the engine's "
                  "headline totals above.", ""]
        lines += table(extra)
    return lines


# What a timing row computed (timing.csv's ``quantity``), as a heading and what it
# means, for a snapshot that timed more than one thing. A quantity not listed is
# headed by its name.
QUANTITIES = {
    "fit": ("objective evaluation / fit",
            "a PyBNF objective evaluation at a fixed parameter point, or one "
            "end-to-end fit at a fixed iteration budget"),
    "sens_shard": ("parameter-sharded forward sensitivities",
                   "the stitched sensitivity tensor from parameter-sharded CVODES jobs"),
    "sensitivities": ("Forward sensitivities",
                      "Every engine here computes the sensitivities BNGsim does: each "
                      "output's derivative with respect to each parameter. A "
                      "`*_central_fd` row is computed, not measured: central differences, "
                      "2N of the plain solves below by the engine it names, N the "
                      "parameters (given beside it), at the protocol's tolerances; its "
                      "interval is the plain solve's, scaled by 2N. It is not the cost of "
                      "the correctness references `fd_roadrunner` and `run_network_fd`, "
                      "which take two steps (4N solves) at tighter tolerances."),
    "llh_gradient": ("Gradient of a log-likelihood",
                     "One derivative per parameter of one number, not the sensitivity "
                     "matrix above, so not comparable with it. `amici_adjoint` is AMICI's "
                     "adjoint; `bngsim_gradient`, where the suite times one, is BNGsim's, "
                     "from its forward sensitivities (BNGsim has no adjoint). A member "
                     "with no row here timed no gradient; why, if a reason was recorded, "
                     "is in the first table."),
    "plain_solve": ("One plain solve",
                    "No derivatives: the unit a finite-difference gradient repeats, timed "
                    "beside the sensitivities so that cost can be derived. Not comparable "
                    "with the derivatives above."),
}


def _quantity(row: dict[str, str]) -> str:
    return row.get("quantity") or ""


def _quantity_order(rows: list[dict[str, str]]) -> list[str]:
    """The quantities a snapshot timed: BNGsim's own first, then QUANTITIES' order,
    then the rest by name. A row with no engine (a withheld or failed timing) has none."""
    seen = {_quantity(r) for r in rows if r.get("engine")}
    own = next((_quantity(r) for r in rows if r.get("engine") == "bngsim"), None)
    rest = [*(q for q in QUANTITIES if q in seen), *sorted(seen - set(QUANTITIES))]
    if own is None:  # no bngsim row: the first quantity seen leads
        return rest or [""]
    return [own, *(q for q in rest if q != own)]


def _timing(snap: Snapshot) -> list[str]:
    groups = _groups(snap.timing)
    if not groups:
        return ["", "## Timing", "", "No timing in this snapshot."]
    engines = _engine_order({r["engine"] for r in snap.timing if r.get("engine")},
                            snap.manifest)
    rank = {e: i for i, e in enumerate(engines)}
    lines = ["", "## Timing", "",
             "Absolute seconds on the timing node. *pre-sim*: the one-time cost before the "
             "timed solves, measured cold: each engine's own code generation and load, "
             "BNGsim's as a reference's; `in sim` for an engine started fresh for every "
             "solve, or reading the .net in every run, whose load is inside every solve; "
             "`–` where it was not recorded. A stored build's compile is marked †: it was "
             "measured where the build was made, on the node named by `codegen_built_on` "
             "in timing.csv, and its load here. *first solve*: the first solve after the "
             "build, before the timed rounds. *cold*: pre-sim + first solve + the shared "
             "input step where the engine reads it, the cost of simulating the model once; "
             "`–` where a part was not measured, since a blank pre-sim is not zero. "
             "*shared input*: BNG2.pl generating "
             "the network every engine reads (the `.net`, or the SBML exported from it) or, "
             "network-free, writing the BNG-XML (standalone NFsim's BNG2.pl writes it inside "
             "every trajectory); it is timed once beside BNGsim and is in no engine's "
             "pre-sim. *solve*: "
             "the median warm solve over the timed rounds, with its bootstrap 95% "
             "confidence interval. An engine that did not run in the correctness job is "
             "not timed (its reason is under Correctness); a timing whose correctness "
             "outcome does not let it run is withheld, except beside a DIFF attributed to "
             "the reference, where BNGsim is counted correct and its timing is shown "
             "where one was run.", ""]
    capability = next(iter(snap.manifest.get("capabilities") or []), "")
    roles: dict[str, list[str]] = {}
    for r in sorted(snap.timing, key=lambda r: rank.get(r.get("engine") or "", len(rank))):
        if r.get("status") == "timed" and r.get("role") \
                and r["role"] not in roles.setdefault(r["engine"], []):
            roles[r["engine"]].append(r["role"])
    by_role: dict[str, list[str]] = {}
    for e, rs in roles.items():
        for role in rs:
            by_role.setdefault(role, []).append(e)
    if by_role:
        lines += ["How each engine is timed:", "",
                  *(f"- {', '.join(_fit_engine_label(e, capability) for e in es)}: {role}"
                    for role, es in by_role.items()), ""]
    quantities = _quantity_order(snap.timing)
    for i, q in enumerate(quantities):
        rows = [r for r in snap.timing
                if _quantity(r) == q or (i == 0 and not r.get("engine"))]
        if len(quantities) > 1:
            title, meaning = QUANTITIES.get(q, (q, ""))
            lines += ["", f"### {title}", "", *([meaning, ""] if meaning else [])]
        lines += _timing_table(snap, _groups(rows), engines, rank,
                               "####" if len(quantities) > 1 else "###")
    return lines


def _attributed(snap: Snapshot) -> set[tuple[int, str]]:
    """The jobs where BNGsim is counted correct by an attribution of every disagreement."""
    caps = snap.manifest.get("capabilities") or []
    return {key for key, g in _groups(snap.correctness)
            if bngsim_result(g, caps) == (CORRECT, "attributed")}


def _ours(snap: Snapshot) -> set[tuple[int, str]]:
    """The jobs where a disagreement was our harness's: not judged, or correct where
    another reference agrees (either way a timing behind it stays withheld)."""
    caps = snap.manifest.get("capabilities") or []
    return {key for key, g in _groups(snap.correctness)
            if bngsim_result(g, caps)[1] in ("harness", "harness_agreed")}


def _timing_table(snap: Snapshot, groups: list, engines: list[str],
                  rank: dict[str, int], level: str = "###") -> list[str]:
    """One table of timings that computed the same thing, and its speedups."""
    capability = next(iter(snap.manifest.get("capabilities") or []), "")
    multi = len({s for (_, s), _ in _groups(snap.timing)}) > 1
    attributed = _attributed(snap)
    ours = _ours(snap)
    has_shared = any(_shared_input(r) for _, g in groups for r in g)
    header = ["#", "model", *(["setting"] if multi else []), "rounds",
              *(["shared input"] if has_shared else []), "engine", "pre-sim",
              "first solve", "cold", "solve", "95% CI"]
    align = ("rl" + ("l" if multi else "") + "r" + ("r" if has_shared else "")
            + "l" + "r" * 4 + "l")
    rows, failed = [], []
    solve: dict[tuple[int, str], dict[str, float]] = {}
    last = None
    for (pos, setting), g in groups:
        g = sorted(g, key=lambda r: rank.get(r.get("engine") or "", len(rank)))
        problem = g[0]["problem"]
        rounds = next((r.get("rounds") for r in g if r.get("rounds")), "") or ""
        step = next((x for x in map(_shared_input, g) if x), "")
        shared_key, shared_seconds = _shared_input_value(g)
        again, last = pos == last, pos
        for i, r in enumerate(g):
            first = i == 0
            lead = [str(pos) if first and not again else "",
                    problem if first and not again else "",
                    *([setting if first else ""] if multi else []), rounds if first else "",
                    *([step if first else ""] if has_shared else [])]
            status = r.get("status") or ""
            engine = _fit_engine_label(r.get("engine") or "", capability)
            if r.get("derived_from") and r.get("parameters"):
                engine += f" (2 × {r['parameters']} {r['derived_from']} solves)"
            if status == "timed":
                med, ci = solve_cells(r.get("sim_median_seconds"), r.get("sim_ci_low_seconds"),
                                      r.get("sim_ci_high_seconds"))
                if r.get("reproducible") == "False":
                    med += " (not reproducible)"
                rows.append([*lead, engine, _presim_cell(r), _first_solve_cell(r),
                                 _cold_cell(r, shared_key, shared_seconds), med, ci])
                if r.get("sim_median_seconds"):
                    solve.setdefault((pos, setting), {})[r["engine"]] = \
                        float(r["sim_median_seconds"])
            elif not r.get("engine") and status == "pending":
                rows.append([*lead, "–", "", "", "",
                                 f"pending: {r.get('error') or 'no result yet'}", ""])
            elif not r.get("engine"):
                what = (f"withheld: {r.get('error')}" if status == "withheld"
                        else f"timing failed: {status}")
                if status == "withheld" and (pos, setting) in attributed \
                        and "attributed" not in (r.get("error") or ""):
                    # Withheld when published; the DIFF has been attributed since.
                    what += ", since attributed to the reference; no timing in this snapshot"
                elif status == "withheld" and (pos, setting) in ours:
                    what += ", since found to be our harness's; no timing in this snapshot"
                rows.append([*lead, "–", "", "", "", what, ""])
                if status != "withheld":
                    failed.append(f"- #{pos} {problem}" + (f" [{setting}]" if multi else "")
                                  + f": {status}, {one_line(r.get('error'))}")
            else:
                rows.append([*lead, engine, "", "", "",
                             f"not timed: {NOT_TIMED.get(status, status)}", ""])
    lines = _table(header, align, rows)
    if failed:
        lines += ["", "Timing jobs that failed:", "", *failed]
    names = [e for e in engines if any(r.get("engine") == e for _, g in groups for r in g)]
    lines += _speedups(groups, solve, names, multi, level, capability)
    return lines


# The method of an engine whose method differs from BNGsim's in the same table.
METHODS = {"_central_fd": "central finite differences", "amici_adjoint": "adjoint",
           "amici_newton": "Newton, integration fallback",
           "amici_newton_only": "Newton only"}


def _method_label(engine: str, capability: str = "") -> str:
    """``roadrunner_central_fd (central finite differences)``, ``amici_adjoint
    (adjoint)``, network-free ``NFsim (standalone)``; any other engine as it is."""
    if capability == "nf" and engine == "nfsim":
        return "NFsim (standalone)"
    if capability == "fit" and engine == "bionetgen":
        return "PyBioNetFit"
    base = engine.split("@", 1)[0]
    for key, method in METHODS.items():
        if base.endswith(key) or base == key:
            return f"{engine} ({method})"
    return engine


def _shared_input(row: dict[str, str]) -> str:
    """The shared input step a timing row records beside BNGsim's pre-sim: ``netgen
    0.261`` (BNG2.pl's network generation) or ``xml 0.217`` (network-free, its BNG-XML),
    or blank."""
    for key, label in (("netgen_seconds", "netgen"), ("xml_seconds", "xml")):
        if row.get(key):
            return f"{label} {seconds(row[key])}"
    return ""


def _number(value: Any) -> float | None:
    """A CSV cell as a float, or None where it is blank or not a number."""
    try:
        return float(value) if value not in (None, "") else None
    except (TypeError, ValueError):
        return None


def _per_trajectory(row: dict[str, str]) -> float | None:
    """A stochastic timing row's median per trajectory. ``sim_median_seconds`` is
    per timed ensemble; ``trajectories`` says how many trajectories that was."""
    total = _number(row.get("sim_median_seconds"))
    if total is None:
        return None
    n = _number(row.get("trajectories"))
    return total / n if n else total


def _shared_input_value(rows: list[dict[str, str]]) -> tuple[str | None, float]:
    """The shared BNG2.pl step of one timing job, from whichever row records it
    (``netgen_seconds`` or ``xml_seconds``), and its seconds."""
    for key in ("netgen_seconds", "xml_seconds"):
        for r in rows:
            value = _number(r.get(key))
            if value is not None:
                return key, value
    return None, 0.0


def _reads_shared_input(engine: str, key: str | None) -> bool:
    """Whether ``engine``'s one-shot cost includes the shared input step. Every
    engine reads BNG2.pl's .net (or the SBML exported from it); network-free, only
    BNGsim reads the shared BNG-XML, since standalone NFsim writes its own inside
    every trajectory."""
    if key == "netgen_seconds":
        return True
    if key == "xml_seconds":
        return engine.startswith("bngsim")
    return False


def _in_sim(row: dict[str, str]) -> bool:
    """Whether an engine's load/start-up is inside every timed solve, so it has no
    separate pre-sim: a fresh subprocess, or BNG3 reading the .net in every run."""
    role = row.get("role") or ""
    return "fresh subprocess" in role or "reads the .net in every run" in role


def _presim_value(row: dict[str, str]) -> tuple[float | None, bool]:
    """An engine's pre-sim in seconds and whether it includes a stored build's
    compile. ``presim_seconds`` is blank for a stored build (its compile was measured
    where the build was made), so sum the recorded parts and mark it."""
    stored = row.get("codegen_from") == "stored build"
    value = _number(row.get("presim_seconds"))
    if value is not None:
        return value, stored
    if stored:
        codegen = _number(row.get("codegen_seconds"))
        load = _number(row.get("load_seconds"))
        if codegen is not None:
            return codegen + (load or 0.0), True
    return None, stored


def _cold_value(row: dict[str, str], shared_key: str | None = None,
                shared: float = 0.0) -> float | None:
    """A one-shot cost: pre-sim + first solve + the shared input step where the
    engine reads it. None where a part was not measured: a blank pre-sim is not
    zero. A fresh-subprocess engine's first solve already includes its start-up."""
    first = _number(row.get("first_solve_seconds"))
    if first is None:
        return None
    presim, _ = _presim_value(row)
    if _in_sim(row):
        cold = first
    elif presim is not None:
        cold = presim + first
    else:
        return None
    if shared and _reads_shared_input(row.get("engine") or "", shared_key):
        cold += shared
    return cold


def _presim_cell(row: dict[str, str]) -> str:
    value, stored = _presim_value(row)
    if value is not None:
        return seconds(value) + ("†" if stored else "")
    return "in sim" if _in_sim(row) else "–"


def _first_solve_cell(row: dict[str, str]) -> str:
    value = _number(row.get("first_solve_seconds"))
    return seconds(value) if value is not None else "–"


def _cold_cell(row: dict[str, str], shared_key: str | None = None,
               shared: float = 0.0) -> str:
    value = _cold_value(row, shared_key, shared)
    if value is None:
        return "–"
    return seconds(value) + ("†" if _presim_value(row)[1] else "")


def _break_even(cold: float | None, warm: float | None,
                bngsim_cold: float | None, bngsim_warm: float | None) -> str:
    """The solves after which ``cold + n × warm`` drops below BNGsim's, from the
    suite's median costs. ``never`` where the engine's warm solve is not faster, and
    ``one-shot`` where it is cheaper cold but slower warm."""
    if cold is None or warm is None or bngsim_cold is None or bngsim_warm is None:
        return "–"
    if warm < bngsim_warm:
        if cold <= bngsim_cold:
            return "1"
        return f"{int((cold - bngsim_cold) / (bngsim_warm - warm)) + 1:,}"
    if cold < bngsim_cold:
        return "one-shot"
    return "never"


# Network-free: BNGsim's two engines, divided one by the other in the speedup view.
NF_SETTINGS = {"nf_reject": "NFsim vendored in BNGsim", "nf_exact": "RuleMonkey in BNGsim"}
NF_PAIR = "RuleMonkey vs NFsim (both in BNGsim)"


def _speedups(groups: list, solve: dict[tuple[int, str], dict[str, float]],
              engines: list[str], multi: bool, level: str = "###",
              capability: str = "") -> list[str]:
    """Each reference's solve median over BNGsim's, among timings of one quantity, each
    column naming its method where that differs from BNGsim's (``METHODS``): BNGsim's
    engine is its first one there (``bngsim``, ``bngsim_gradient``, ``bngsim_ode``;
    ``bngsim@nc=N`` for a reference at the same ``@nc=N``). Network-free, standalone
    NFsim divides both settings, BNGsim's two engines are divided one by the other
    (``NF_PAIR``, on the nf_exact row: nf_reject's time over nf_exact's). Derived from
    the table above, never stored."""
    own = [e for e in engines if e.startswith("bngsim") and "_central_fd" not in e]
    if not own:
        return []
    base = own[0].split("@", 1)[0]
    refs = [e for e in engines if not e.startswith("bngsim")]

    def ratio(times: dict[str, float], ref: str, setting: str) -> str:
        mine = base + (ref[ref.index("@"):] if "@" in ref else "")
        if ref in times and times.get(mine):
            return _ratio(times[ref] / times[mine])
        return ""

    def pair(pos: int, setting: str) -> str:
        """nf_reject's time over nf_exact's, BNGsim's own two engines on one member."""
        if capability != "nf" or setting != "nf_exact":
            return ""
        exact = (solve.get((pos, "nf_exact")) or {}).get(base)
        reject = (solve.get((pos, "nf_reject")) or {}).get(base)
        return _ratio(reject / exact) if exact and reject else ""

    rows = []
    for (pos, setting), g in groups:
        times = solve.get((pos, setting)) or {}
        cells = [ratio(times, r, setting) for r in refs] + [pair(pos, setting)]
        if any(cells):
            rows.append([str(pos), g[0]["problem"], *([setting] if multi else []), *cells])
    if not rows:
        return []
    names = [*refs, NF_PAIR]
    used = [i for i in range(len(names)) if any(r[-len(names) + i] for r in rows)]
    lead = 3 if multi else 2
    rows = [r[:lead] + [r[lead + i] for i in used] for r in rows]
    header = ["#", "model", *(["setting"] if multi else []),
              *(_method_label(names[i], capability) for i in used)]
    whose = ("BNGsim's (`bngsim`; for a reference at `@nc=N`, `bngsim@nc=N`)"
             if base == "bngsim" else f"BNGsim's (`{base}`)")
    like = {"nf": " Both BNGsim settings are divided by standalone NFsim (BNG2.pl running "
                  "NFsim, a fresh process for every trajectory, so its start-up is in its "
                  "time): `nf_reject`, the NFsim vendored in BNGsim, and `nf_exact`, "
                  f"RuleMonkey in BNGsim. *{NF_PAIR}* divides BNGsim's `nf_reject` time by its "
                  "`nf_exact` time on the same member (two timing jobs on one node type): "
                  "above 1, its RuleMonkey is the faster.",
            "sens": " A column computed by another method than BNGsim's says which: "
                    "central finite differences (2N plain solves by the engine it names, the "
                    "way a user of that engine gets the same sensitivities) or AMICI's "
                    "adjoint (another way to the same gradient)."}.get(capability, "")
    return (["", f"{level} Speedup (derived)", "",
             f"Each reference's solve median divided by {whose}, from the table above: "
             f"above 1, BNGsim solves faster. Pre-sim costs are not in it.{like}", ""]
            + _table(header, "rl" + ("l" if multi else "") + "r" * len(used), rows))


def snapshot_readme(snap: Snapshot, provisional: str | None = None) -> str:
    """The README of one snapshot, from its manifest and CSVs (and, for PSA, its job
    records' accuracy): BNGsim's own result first, then each job's, what the references
    got wrong, PSA's speedups and accuracy, and the timings.
    ``provisional``: why its release's results are provisional, if they are
    (published/provisional-releases.json)."""
    psa = _psa_section(snap) if "psa" in (snap.manifest.get("capabilities") or []) else []
    return "\n".join(_header(snap, provisional) + _headline(snap) + _correctness(snap)
                     + psa + _timing(snap)) + "\n"


# --------------------------------------------------------------------------- #
# The index
# --------------------------------------------------------------------------- #
def newest_version(versions) -> str | None:
    """The newest of some bngsim versions: the highest final release, else the last
    by name."""
    vs = sorted({str(v) for v in versions if v},
                key=lambda v: (staleness.release_key(v) or (), v))
    return vs[-1] if vs else None


def _version(entry: dict[str, Any]) -> str | None:
    return (entry.get("bngsim") or {}).get("version")


def index(published: Path, problems: list[specs.Problem], jobs: list, *,
          release: dict[str, str] | None, root: Path,
          snaps: dict[Path, Snapshot] | None = None) -> dict[str, Any]:
    """Every suite of specs.SUITES: its snapshot, the tally of its correctness
    outcomes, BNGsim's result (``bngsim_tally``) and the reference engines' failures,
    its status (``bench.staleness``), and whether the results page shows it
    (``shown``): it shows the snapshots of one bngsim release, the newest any suite
    was published for (``shown_release``), and no other. ``simulators``: each
    simulator's results over the shown suites (``simulator_tally``); ``labels``: how
    the page names their members (``model_labels``). ``snaps`` are the snapshots as
    their files are to be written (``generated``), read from disk where not given."""
    published = Path(published)
    snaps = snaps or {}
    found = snapshots(published)
    members = specs.suite_members(problems)
    pins = staleness.pins(root)
    skipped = staleness.skipped_releases(published)
    provisional = staleness.provisional_releases(published)
    latest = {suite: snaps.get(found[suite][-1]) or read_snapshot(found[suite][-1])
              for suite in specs.SUITES if found.get(suite)}
    shown_version = newest_version(_version(s.manifest) for s in latest.values())
    suites = []
    for suite, (cap, formats) in specs.SUITES.items():
        entry: dict[str, Any] = {
            "suite": suite, "description": DESCRIPTIONS.get(suite, ""), "capability": cap,
            "formats": list(formats), "members": len(members.get(suite) or []),
        }
        snap = latest.get(suite)
        if snap is None:
            entry.update(snapshot=None, shown=False, status=staleness.NOT_PUBLISHED,
                         reasons=[], notes=[])
            suites.append(entry)
            continue
        m = snap.manifest
        outcomes = [j.get("outcome") for j in m.get("jobs") or []
                    if j.get("kind") == "correctness"]
        fails_all = collapse(reference_failures(snap.correctness))
        fails = [f for f in fails_all if not f.get("extra")]
        extra = [f for f in fails_all if f.get("extra")]
        reasons, notes = staleness.assess(snap.path, problems, jobs, pins=pins,
                                          release=release, skipped=skipped)
        entry.update(
            snapshot=snap.path.relative_to(published).as_posix(),
            shown=_version(m) == shown_version,
            published=m.get("published"), bngsim=m.get("bngsim"),
            node_type=m.get("node_type"),
            # Its release's results are provisional (published/provisional-releases.json);
            # it was published before every job had a result (its PENDING jobs).
            provisional=_version(m) in provisional,
            partial=bool(m.get("partial")), pending=pending_jobs(m),
            job_recipe=_job_recipe(m),
            correctness={"jobs": len(outcomes),
                         "outcomes": dict(sorted(Counter(outcomes).items()))},
            bngsim_result=bngsim_tally(_groups(snap.correctness), m.get("capabilities") or []),
            # A run that was only too slow is counted apart here as it is in the
            # ledger, so a reader of the JSON never adds it to the failures (#280).
            reference_failures={"failures": sum(1 for f in fails if f["kind"] != TOO_SLOW),
                                "too_slow": sum(1 for f in fails if f["kind"] == TOO_SLOW),
                                "not_filed": sum(1 for f in fails if not f.get("issue")),
                                **({"extra_modes": len(extra)} if extra else {})},
            status=staleness.OUT_OF_DATE if reasons else staleness.CURRENT, reasons=reasons,
            notes=notes)
        suites.append(entry)
    shown = [latest[e["suite"]] for e in suites if e.get("shown")]
    # Standards conformance is a separate track (bench.standards): whole
    # published sets, not 10-member core suites.
    from . import standards
    # Parameter sharding is a separate BNGsim-only study (bench.sharding), like
    # standards and sweeps outside the core suites and their totals.
    from . import sharding
    # The showcases are kept apart, in showcases/ beside published/ (bench.showcase):
    # the page only points to them.
    from . import showcase

    return {"schema": INDEX_SCHEMA, "bngsim_release": release,
            "shown_release": None if shown_version is None else {
                "version": shown_version,
                "builds": sorted({str((s.manifest.get("bngsim") or {}).get("build_commit"))
                                  for s in shown}),
                "node_types": sorted({s.manifest["node_type"] for s in shown
                                      if s.manifest.get("node_type")})},
            "skipped_releases": skipped, "provisional_releases": provisional,
            "suites": suites, "simulators": simulator_tally(shown),
            "labels": model_labels(problems, [s.suite for s in shown]),
            "standards": standards.index(published),
            "sweeps": sweeps_index(published),
            "sharding": sharding.index(published),
            "showcases": showcase.index(published.parent / showcase.DIR),
            "generated_by": "bench publish --index", "formats": FORMAT_DOC}


def _job_recipe(manifest: dict[str, Any]) -> str:
    """What a suite's correctness tests are, in the reader's terms.

    ``10 tests`` when each member has one; otherwise the settings that make more
    (``20 tests (10 nf_exact, 10 nf_reject)``, ``15 tests (10 auto, 5 fitted)``),
    or, where one setting has two tests per member, what the second one is
    (``20 tests (10 self-consistency, 10 with references)`` for ode-antimony).
    """
    jobs = [j for j in manifest.get("jobs") or [] if j.get("kind") == "correctness"]
    n = len(jobs)
    settings = Counter((j.get("job_id") or "").split("/")[3]
                       if len((j.get("job_id") or "").split("/")) > 3 else ""
                       for j in jobs)
    if len(settings) > 1:
        return f"{n} tests (" + ", ".join(f"{count} {name}" for name, count in settings.items()) + ")"
    own = sum("bngsim-vs-bngsim" in (j.get("job_id") or "") for j in jobs)
    if own:
        return f"{n} tests ({own} self-consistency, {n - own} with references)"
    return f"{n} tests"


def _result_cell(t: dict[str, int]) -> str:
    """``9 of 10 correct, 1 wrong``, with declined, not judged and pending only where
    there are any."""
    cell = f"{t[CORRECT]} of {t['jobs']} correct, {t[WRONG]} wrong"
    if t.get(DECLINES):
        cell += f", {t[DECLINES]} declined"
    if t.get("not_judged"):
        cell += f", {t['not_judged']} not judged"
    if t.get(PENDING):
        cell += f", {t[PENDING]} pending"
    return cell


def sweeps_index(published: Path | str) -> list[dict[str, Any]]:
    """Every published sweep section, for ``published/index.json`` and the
    landing page. A sweep is a whole-corpus comparison, not a core suite: its
    provenance names the corpus and build, and its rows carry its own outcomes.
    """
    published = Path(published)
    root = published / "sweeps"
    out = []
    if not root.is_dir():
        return out
    from . import plots

    for path in sorted(root.glob("*/bngsim-*/provenance.json")):
        try:
            prov = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        snap = path.parent
        outcomes: Counter = Counter()
        rows_csv = snap / "rows.csv"
        if rows_csv.is_file():
            try:
                outcomes.update(r.get("outcome") or "" for r in _read_csv(rows_csv)
                                if r.get("outcome"))
            except (OSError, csv.Error):
                pass
        out.append({
            "sweep": prov.get("sweep") or snap.parent.name,
            "title": prov.get("title"),
            "snapshot": snap.relative_to(published).as_posix(),
            "figure": plots.figure_for(prov.get("sweep") or snap.parent.name,
                                           partial=bool(prov.get("partial"))),
            "bngsim": prov.get("bngsim"),
            "corpus": prov.get("corpus"),
            "rows": prov.get("rows"),
            "timed": prov.get("timed"),
            "untimed": prov.get("untimed"),
            "partial": bool(prov.get("partial")),
            "outcomes": dict(sorted(outcomes.items())),
            "created": prov.get("created"),
        })
        # Full-corpus snapshots are the sweep's primary evidence; a targeted
    # partial build (e.g. the LAPACK evaluation) stays beside them without
    # becoming the row a reader or a test sees first.
    return sorted(out, key=lambda e: (e["sweep"], bool(e.get("partial"))))


def _sweep_figure_lines(entries: list[dict[str, Any]], figures: list[str]) -> list[str]:
    """Each of ``figures`` (those with data, in ``plots.FIGURES``' order) under a line
    that names it and the sweeps it plots, after a sentence on how to read them."""
    from . import plots
    from .present import START_UP, SWEEP_FIGURES_LEAD, figure_sweeps

    if not figures:
        return []
    lines = [SWEEP_FIGURES_LEAD + (f" {START_UP}" if {"legacy-parity.svg", "network-free.svg"}
                                   & set(figures) else ""), ""]
    for name in figures:
        names = figure_sweeps(name, entries)
        sweeps = f" Sweep{'s' if len(names) != 1 else ''}: {_join(names)}." if names else ""
        lines += [f"**{plots.FIGURES[name]}.**{sweeps}",
                  "", f"![{plots.FIGURES[name]}](sweeps/{plots.FIGURE_DIR}/{name})", ""]
    return lines


def _sweeps_page(entries: list[dict[str, Any]], figures: list[str], comps: list[Any],
                 version: str | None) -> str:
    """published/sweeps.md: every sweep of the page's release. The comparisons with
    another simulator (the front page's table), every figure with data (``figures``),
    then a table of every sweep with its data."""
    from . import plots
    from . import present as P
    from .sweeps import SWEEPS

    lines = [f"# {P.SWEEPS_HEADING}", ""]
    if not entries:
        return "\n".join(lines + [f"No sweeps are published for bngsim {version}."
                                   if version else "No sweeps are published.", ""])
    lines += [(f"Every sweep for bngsim {version}. " if version else "Every sweep. ")
              + "A sweep compares BNGsim with another simulator, or compares two settings "
              "of BNGsim, on every model in a large collection (a corpus), such as "
              "BioModels. Sweeps are not counted in the correctness totals of the front "
              "page, [README.md](README.md)"
              + (", which also shows the comparisons with other simulators." if comps
                 else "."), ""]
    if comps:
        lines += ["## BNGsim compared with another simulator", "", P.SWEEPS_LEAD, "",
                  *P.sweep_table(comps), ""]
    if figures:
        lines += ["## Figures", "", *_sweep_figure_lines(entries, figures)]
    rows = []
    # A settings sweep times a model whose alternative settings mostly agree with the
    # default even where one disagrees, so it can time more models than agree.
    over = False
    for e in entries:
        corpus = e.get("corpus") or {}
        outcomes = e.get("outcomes") or {}
        n = sum(outcomes.values())
        result = f"{outcomes.get('PASS', 0)} of {n}" if n else "–"
        timed, untimed = e.get("timed") or 0, e.get("untimed") or 0
        total = e.get("rows") or (timed + untimed)
        timing = f"{timed} of {total}" if timed or untimed else "–"
        where = str(corpus.get("name") or "–")
        if corpus.get("n_models") is not None:
            where += f" ({corpus['n_models']})"
        figure = e.get("figure")
        sweep = SWEEPS.get(e["sweep"])
        over = over or bool(sweep and sweep.kind == "settings"
                            and timed > outcomes.get("PASS", 0))
        rows.append([f"[{e['sweep']}]({e['snapshot']}/summary.md)", where, result, timing,
                     f"[rows.csv]({e['snapshot']}/rows.csv)",
                     f"[view](sweeps/{plots.FIGURE_DIR}/{figure})"
                     if figure in figures else "–"])
    lines += [f"## Every sweep ({len(entries)})", "",
              "Agree gives the number of models on which the answers agreed (the rows of "
              "the sweep's rows.csv with the outcome PASS), and timed gives the number with "
              "a time."
              + (" In a settings sweep, a model is still timed when one alternative setting "
                 "disagrees with the default, so timed can be larger than agree."
                 if over else "")
              + " The summary of each sweep says how it was run and gives every "
              "outcome.", "",
              *_table(["sweep", "corpus (models)", "agree", "timed", "data", "figure"],
                      "llrrll", rows), "",
              "This page is generated by `bench publish --index` from the published "
              "results, so it should not be edited by hand."]
    return "\n".join(lines) + "\n"


def _timing_status(row: dict[str, str]) -> str:
    """A timing cell for a row that was not timed: why, in a few words."""
    status = row.get("status") or ""
    if status == "withheld":
        return f"withheld: {row.get('error') or 'correctness'}"
    if status == "pending":
        return "pending"
    return NOT_TIMED.get(status, status) or "–"


def _fit_objectives(snap: Snapshot) -> dict[tuple[str, str, str], Any]:
    """Final/best objective of each end-to-end fit, from its job record.

    ``timing.csv`` deliberately holds times, not the fit's output. The landing page's
    fit-net table shows the two together, so it reads the small job records the
    snapshot already carries. A missing or unreadable record is simply not shown;
    the snapshot remains the authority.
    """
    out: dict[tuple[str, str, str], Any] = {}
    for entry in snap.manifest.get("jobs") or []:
        parts = (entry.get("job_id") or "").split("/")
        if len(parts) != 5 or parts[0] != "fit" or parts[4] != "timing":
            continue
        _, problem, engine, setting, _ = parts
        if setting == "fixed-points":
            continue
        try:
            record = json.loads((snap.path / entry["file"]).read_text(encoding="utf-8"))
        except (OSError, ValueError, KeyError):
            continue
        objective = (record.get("measurements") or {}).get("final_objective")
        if isinstance(objective, (int, float)):
            out[(problem, setting, engine)] = objective
    return out


def _objective(value: Any) -> str:
    """A final objective to six significant figures, or a dash when there is none."""
    return "–" if value is None else _sig(float(value), 6)


# A timing engine as a column of the landing page's suite tables.
COLUMNS = {"run_network": "run_network", "roadrunner": "RoadRunner", "copasi": "COPASI",
           "amici": "AMICI", "amici_newton": "AMICI (Newton)",
           "amici_newton_only": "AMICI (Newton only)", "amici_adjoint": "AMICI (adjoint)",
           "nfsim": "NFsim", "bng3": "BNG3", "catalyst": "Catalyst.jl",
           "catalyst_fbdf": "Catalyst.jl (FBDF, KLU)",
           "roadrunner_central_fd": "RoadRunner (central FD)",
           "run_network_central_fd": "run_network (central FD)"}
# The fitting suite times PyBioNetFit on two backends, BNGsim and legacy BioNetGen.
FIT_COLUMNS = {"bngsim": "PyBNF with BNGsim (s)", "bionetgen": "PyBNF with BioNetGen"}
FIT_OBJECTIVES = {"bngsim": "objective with BNGsim", "bionetgen": "objective with BioNetGen"}
# BNGsim's verdict on a member in a setting, as the ``ok`` column says it, worst first
# where the member has more than one job there.
OK_CELLS = {WRONG: "✗", DECLINES: "declines", NOT_JUDGED: "–", PENDING: "pending",
            CORRECT: "✓"}
# A timing that was not taken, as a cell.
NOT_TIMED_CELLS = {"crash": "crash", "timeout": "too slow", "n/a": "unsupported",
                   "not_applicable": "–", "withheld": "withheld", "pending": "pending"}
SUITES_INTRO = (
    "Each table below covers one suite, and the suite's name links to its full results, "
    "which give the record of every test and the verdict on each reference simulator. A "
    "table has one row per model, or one row per model and setting where the suite tests "
    "a model in more than one way. The ok column gives "
    "BNGsim's result: ✓ (correct), ✗ (wrong) or declines (BNGsim declined the model and "
    "said why). Unless a note under a table says otherwise, each time is the median of "
    "repeated runs, in seconds, after a first run that is not timed. In the simulation "
    "suites, each cell also gives the one-shot *cold* cost below the warm solve: "
    "pre-sim (code generation and load) + first solve + the shared input step where "
    "the engine reads it. After a reference simulator's warm or cold time, in "
    "parentheses, is that time divided by BNGsim's, so a ratio above 1× means that "
    "BNGsim was faster. A cold `–` means a part was not measured, not that it cost "
    "nothing. A ✗ after a time marks a wrong answer. A cell without a "
    "time says why there is none: wrong answer, crash, timeout, unsupported (the "
    "simulator, or our code for running it, cannot run the model faithfully), withheld "
    "(BNGsim's answer had not yet passed its correctness test when the timing ran) or "
    "– (the simulator does not apply). Each model name links to the model file, and "
    "the link's tooltip gives the model's identifier.")


def _model_cell(snap: Snapshot, problem: str, labels: dict[str, str]) -> str:
    """A model as a short label linking to its file, its id the link's title."""
    text = labels.get(problem) or next(
        (model_label(m) for m in snap.manifest.get("members") or []
         if m.get("problem") == problem), problem)
    for m in snap.manifest.get("members") or []:
        src = m.get("source") or {}
        if m.get("problem") == problem and src.get("repo") and src.get("commit") \
                and src.get("path"):
            return f"[{text}]({model_url(src)} \"{problem}\")"
    return text


def _worst(a: str | None, b: str) -> str:
    order = list(OK_CELLS)
    return b if a is None or order.index(b) < order.index(a) else a


def _cost_engine_label(engine: str) -> str:
    """An engine's name in a cost table, including a PSA population level's."""
    if engine == "bngsim":
        return "BNGsim"
    if "@nc=" in engine:
        base, nc = engine.split("@nc=", 1)
        return f"{_cost_engine_label(base)} N_c = {nc}"
    return COLUMNS.get(engine, engine)


def _cost_summary(snap: Snapshot, trows: list[dict[str, str]], engines: list[str],
                  order: list[tuple[int, str]]) -> str:
    """Per engine, the median pre-sim, one-shot and warm costs over the models where
    both it and BNGsim were timed, the paired cold and warm ratios to BNGsim, and the
    solve count where the one-shot cost's head start is paid back. Empty for a suite
    with no BNGsim one-shot cost (fitting, whose first solve is a whole fit).

    The ratios are geometric means of the per-model engine/BNGsim ratios over the
    same models as the cost medians, never ratios of medians over different model
    sets: a reference that is timed on only the easy models must not look faster
    than BNGsim because BNGsim's median also includes the hard ones.
    """
    capability = next(iter(snap.manifest.get("capabilities") or []), "")
    if capability == "fit":
        return ""
    by_job: dict[tuple[int, str], list[dict[str, str]]] = {}
    for (pos, setting), g in _groups(trows):
        by_job.setdefault((pos, setting), []).extend(g)
    series: dict[str, dict[tuple[int, str], dict[str, Any]]] = {}
    for engine in ["bngsim", *engines]:
        per_key: dict[tuple[int, str], dict[str, Any]] = {}
        for key in order:
            g = by_job.get(key) or []
            shared_key, shared_seconds = _shared_input_value(g)
            r = next((r for r in g if (r.get("engine") or "") == engine), None)
            if r is None or r.get("status") != "timed":
                continue
            presim, was_stored = _presim_value(r)
            per_key[key] = {
                "presim": presim,
                "stored": was_stored,
                "in_sim": _in_sim(r),
                "cold": _cold_value(r, shared_key, shared_seconds),
                "warm": _number(r.get("sim_median_seconds")),
            }
        series[engine] = per_key
    bngsim = series["bngsim"]
    bngsim_keys = [k for k in order if k in bngsim
                   and bngsim[k]["cold"] is not None
                   and bngsim[k]["warm"] is not None]
    if not bngsim_keys:
        return ""

    def stats(engine: str, keys: list[tuple[int, str]]):
        rows = [series[engine][k] for k in keys]
        presims = [r["presim"] for r in rows if r["presim"] is not None]
        return {
            "presim": median(presims) if presims else None,
            "cold": median([r["cold"] for r in rows]),
            "warm": median([r["warm"] for r in rows]),
            "stored": any(r["stored"] for r in rows),
            "in_sim": any(r["in_sim"] for r in rows),
        }

    def paired_ratio(engine: str, keys: list[tuple[int, str]], field: str) -> float | None:
        values = [series[engine][k][field] / bngsim[k][field] for k in keys]
        return geometric_mean(values) if values else None

    rows = []
    for engine in ["bngsim", *engines]:
        if engine == "bngsim":
            keys = bngsim_keys
        else:
            keys = [k for k in bngsim_keys if k in series[engine]
                    and series[engine][k]["cold"] is not None
                    and series[engine][k]["warm"] is not None]
        if not keys:
            continue
        st = stats(engine, keys)
        mark = "†" if st["stored"] else ""
        presim_cell = ("in sim" if st["in_sim"] and st["presim"] is None else
                       (seconds(st["presim"]) + mark if st["presim"] is not None else "–"))
        cold_cell = seconds(st["cold"]) + mark
        if engine == "bngsim":
            cold_ratio = warm_ratio = 1.0
            break_even = "–"
        else:
            cold_ratio = paired_ratio(engine, keys, "cold")
            warm_ratio = paired_ratio(engine, keys, "warm")
            b_cold = median([bngsim[k]["cold"] for k in keys])
            b_warm = median([bngsim[k]["warm"] for k in keys])
            break_even = _break_even(st["cold"], st["warm"], b_cold, b_warm)
        rows.append([
            _cost_engine_label(engine),
            str(len(keys)),
            presim_cell, cold_cell,
            f"{_ratio(cold_ratio)}×" if cold_ratio is not None else "–",
            seconds(st["warm"]),
            f"{_ratio(warm_ratio)}×" if warm_ratio is not None else "–",
            break_even,
        ])
    if len(rows) < 2:
        return ""
    note = ("One-shot cost and break-even over the models where both the engine and "
            "BNGsim have cold and warm timings (`n` is that count; BNGsim's row uses "
            "every model with both of its timings). Cost columns are medians over those "
            "models. `cold time ÷ BNGsim` and `warm time ÷ BNGsim` are geometric means "
            "of the per-model engine/BNGsim ratios, not ratios of the medians: above "
            "1× means the engine was slower than BNGsim. *cold* is pre-sim + first "
            "solve + the shared input step where the engine reads it; *break-even* is "
            "the number of solves after which cold + n × warm drops below BNGsim's. "
            "`one-shot` means cheaper for one solve but slower warm, and `never` means "
            "the warm solve is not faster.")
    if capability == "psa":
        note += (" PSA's rows here are per timed ensemble of trajectories "
                 "(`timing_replicates`), not per trajectory; the table above is per "
                 "trajectory.")
    return "\n".join([
        note,
        *_table(["engine", "n", "pre-sim (s)", "cold (s)", "cold time ÷ BNGsim",
                 "warm (s)", "warm time ÷ BNGsim", "break-even"], "lrrrrrrr", rows),
    ])


def _suite_table(snap: Snapshot, labels: dict[str, str]) -> tuple[list[str], list[str]]:
    """A suite's table for the landing page: per member and setting, BNGsim's verdict,
    its time on the suite's primary quantity and each reference's, with the reference's
    time over BNGsim's; and the notes the table needs."""
    caps = snap.manifest.get("capabilities") or []
    capability = caps[0] if caps else ""
    order: list[tuple[int, str]] = []
    problem_of: dict[int, str] = {}
    verdict: dict[tuple[int, str], str] = {}
    results: dict[tuple[int, str], dict[str, str]] = {}
    for (pos, setting), g in _groups(snap.correctness):
        key = (pos, setting)
        if key not in verdict:
            order.append(key)
        problem_of[pos] = g[0]["problem"]
        verdict[key] = _worst(verdict.get(key), bngsim_result(g, caps)[0])
        mine = results.setdefault(key, {})
        for fam, res in simulator_results(g, caps, headline=True).items():
            mine[fam] = res if fam not in mine else min((mine[fam], res), key=SIM_RANK.index)
    primary = _quantity_order(snap.timing)[0] if snap.timing else ""
    trows = [r for r in snap.timing if _quantity(r) == primary or not r.get("engine")]
    timing: dict[tuple[int, str], list[dict[str, str]]] = {}
    for (pos, setting), g in _groups(trows):
        timing.setdefault((pos, setting), []).extend(g)
        problem_of.setdefault(pos, g[0]["problem"])
        if (pos, setting) not in order:
            order.append((pos, setting))
    first = {k: i for i, k in enumerate(order)}
    order.sort(key=lambda k: (k[0], first[k]))
    engines = [e for e in _engine_order({r["engine"] for r in trows if r.get("engine")},
                                        snap.manifest) if not e.startswith("bngsim")]
    multi = len({s for _, s in order}) > 1
    objectives = _fit_objectives(snap) if capability == "fit" else {}

    def number(r: dict[str, str] | None) -> float | None:
        try:
            return float(r["sim_median_seconds"]) if r and r.get("status") == "timed" else None
        except (KeyError, TypeError, ValueError):
            return None

    rows = []
    used: set[str] = set()
    last = None
    for pos, setting in order:
        g = timing.get((pos, setting)) or []
        by = {r.get("engine") or "": r for r in g}
        shared_key, shared_seconds = _shared_input_value(g)
        bngsim_row = by.get("bngsim")
        mine = number(bngsim_row)
        mine_cold = _cold_value(bngsim_row, shared_key, shared_seconds) \
            if bngsim_row is not None else None
        if mine is not None:
            own = seconds(bngsim_row["sim_median_seconds"])
            if capability != "fit":
                own += f"<br>cold {_cold_cell(bngsim_row, shared_key, shared_seconds)}"
        else:
            r = bngsim_row or by.get("")
            own = NOT_TIMED_CELLS.get((r or {}).get("status") or "", "–") if r else "–"
        res = results.get((pos, setting)) or {}
        cells = []
        for e in engines:
            r, fam = by.get(e), attribution.family(e)
            t = number(r)
            if t is not None:
                cell = seconds(r["sim_median_seconds"])
                if mine:
                    cell += f" ({_ratio(t / mine)}×)"
                if res.get(fam) == "wrong answer":
                    cell += " ✗"
                if capability != "fit":
                    cold = _cold_value(r, shared_key, shared_seconds)
                    cell += f"<br>cold {_cold_cell(r, shared_key, shared_seconds)}"
                    if cold is not None and mine_cold:
                        cell += f" ({_ratio(cold / mine_cold)}×)"
                used.add(e)
            elif res.get(fam) not in (None, "correct", "not judged"):
                cell = res[fam]
                used.add(e)
            elif r is not None:
                cell = NOT_TIMED_CELLS.get(r.get("status") or "", r.get("status") or "–")
                # A simulator that does not apply to any member gets no column of
                # dashes (COPASI in sens-sbml).
                if cell != "–":
                    used.add(e)
            else:
                cell = "–"
            cells.append(cell)
        problem = problem_of[pos]
        row = ["" if pos == last else _model_cell(snap, problem, labels),
               *([setting] if multi else []),
               # A row with no correctness job of its own (fit-net's end-to-end fits,
               # judged by its fixed points) says nothing in the ok column.
               OK_CELLS.get(verdict[(pos, setting)], "–") if (pos, setting) in verdict
               else "", own, *cells]
        if capability == "fit":
            row += [_objective(objectives.get((problem, setting, e)))
                    if setting != "fixed-points" else "–" for e in ("bngsim", *engines)]
        rows.append(row)
        last = pos
    keep = [i for i, e in enumerate(engines) if e in used]
    lead = 3 + multi
    names = FIT_COLUMNS if capability == "fit" else COLUMNS
    header = ["model", *(["setting"] if multi else []), "ok",
              names.get("bngsim", "BNGsim (s)"), *(names.get(engines[i], engines[i])
                                                   for i in keep)]
    if capability == "fit":
        header += [FIT_OBJECTIVES["bngsim"],
                   *(FIT_OBJECTIVES.get(engines[i], f"objective with {engines[i]}")
                     for i in keep)]
        rows = [r[:lead] + [r[lead + i] for i in keep] + [r[lead + len(engines)]]
                + [r[lead + len(engines) + 1 + i] for i in keep] for r in rows]
    else:
        rows = [r[:lead] + [r[lead + i] for i in keep] for r in rows]
    align = "l" + ("l" if multi else "") + "cr" + "r" * (len(header) - lead)
    notes = []
    kept = {engines[i] for i in keep}
    if any("_central_fd" in e for e in kept):
        notes.append("Central FD means central finite differences. For N parameters, they "
                     "take 2N ordinary simulations, which is how a user of that simulator "
                     "would obtain the same sensitivities. The time given is 2N times the "
                     "simulator's measured simulation time.")
    if "nfsim" in kept and capability == "nf":
        notes.append("NFsim is the standalone NFsim program, started as a new process for "
                     "each trajectory.")
    if capability == "fit":
        notes.append("In the fixed-points setting, the objective function is evaluated once "
                     "at each of 21 shared parameter sets. In the end-to-end setting, one "
                     "whole fit is run for a fixed number of iterations, and the objective "
                     "columns give the best value found (lower is better).")
    cost = _cost_summary(snap, trows, engines, order)
    if cost:
        notes.append(cost)
    return _table(header, align, rows), notes


# PSA's population levels as the landing page's columns, and how an N_c's accuracy
# against BNGsim's exact SSA is marked.
ACCURATE = {True: "≈", False: "≠"}


def _psa_points(snap: Snapshot) -> list[dict[str, Any]]:
    """Per member: its network, BNGsim's exact SSA time, and for each N_c BNGsim's PSA
    time, diagnostics, its accuracy against exact SSA (its record's ``psa.accuracy``)
    and its verdict against run_network's PSA at the same N_c (correctness.csv)."""
    caps = snap.manifest.get("capabilities") or []
    times: dict[tuple[str, str], float] = {}
    rows: dict[tuple[str, str], dict[str, str]] = {}
    shared: dict[tuple[str, str], tuple[str | None, float]] = {}
    for r in snap.timing:
        rows[(r["problem"], r.get("engine") or "")] = r
        per = _per_trajectory(r)
        if r.get("status") == "timed" and per is not None:
            times[(r["problem"], r.get("engine") or "")] = per
    for (pos, setting), g in _groups(snap.timing):
        shared[(g[0]["problem"], setting)] = _shared_input_value(g)
    out = []
    for (pos, setting), g in _groups(snap.correctness):
        problem = g[0]["problem"]
        shared_key, shared_seconds = shared.get((problem, setting), (None, 0.0))
        try:
            rec = json.loads((snap.path / (_job_file(snap, problem, setting) or "")).read_text(
                encoding="utf-8"))
        except (OSError, ValueError, IsADirectoryError):
            rec = {}
        m = rec.get("measurements") or {}
        verdicts = {r["engine"].split("@", 1)[1]: r.get("status") or ""
                    for r in g if (r.get("engine") or "").startswith("run_network@")}
        exactness = {r["engine"].split("@", 1)[1]: r.get("status") or ""
                     for r in g if (r.get("engine") or "").startswith("exact@")}
        exact_verdict = next((r.get("status") or "" for r in g
                              if (r.get("engine") or "") == "run_network"), "")
        levels = []
        for nc, acc in sorted(((m.get("psa") or {}).get("accuracy") or {}).items(),
                              key=lambda kv: _natural(kv[0])):
            acc = acc or {}
            bngsim_acc = acc.get("bngsim") or {}
            rn_acc = acc.get("run_network") or {}
            means = bngsim_acc.get("means") or {}
            rn_means = rn_acc.get("means") or {}
            d = acc.get("bngsim_psa") or {}
            level_row = rows.get((problem, f"bngsim@{nc}"))
            rn_row = rows.get((problem, f"run_network@{nc}"))
            levels.append({
                "nc": nc, "poplevel": acc.get("poplevel"),
                "seconds": times.get((problem, f"bngsim@{nc}")),
                "cold": (_cold_value(level_row, shared_key, shared_seconds)
                         if level_row is not None else None),
                "rn_seconds": times.get((problem, f"run_network@{nc}")),
                "bn_row": level_row, "rn_row": rn_row,
                "regime": d.get("regime"),
                "scaled_fraction": d.get("scaled_fraction"),
                "mbar_max": (d.get("mbar_max") or {}).get("value"),
                "predicted": (d.get("speedup") or {}).get("median"),
                "passed": means.get("passed"),
                "p_value": means.get("p_value"),
                "mean_shift": (bngsim_acc.get("mean_shift_sd") or {}).get("max"),
                "mean_shift_se": (bngsim_acc.get("mean_shift_sd") or {}).get("se"),
                "variance_median": (bngsim_acc.get("variance_ratio") or {}).get("median"),
                "variance_max": (bngsim_acc.get("variance_ratio") or {}).get("max"),
                "rn_passed": rn_means.get("passed"),
                "rn_p_value": rn_means.get("p_value"),
                "rn_mean_shift": (rn_acc.get("mean_shift_sd") or {}).get("max"),
                "rn_mean_shift_se": (rn_acc.get("mean_shift_sd") or {}).get("se"),
                "rn_variance_median": (rn_acc.get("variance_ratio") or {}).get("median"),
                "rn_variance_max": (rn_acc.get("variance_ratio") or {}).get("max"),
                "flagged": (acc.get("poplevel") is not None
                            and float(acc["poplevel"]) >= float(
                                (m.get("psa") or {}).get("flag_from_poplevel", 100))
                            and d.get("regime") == "scaled"
                            and means.get("passed") is False),
                "verdict": verdicts.get(nc, ""),
                "exactness": exactness.get(nc, "")})
        exact_row = rows.get((problem, "bngsim"))
        exact_rn_row = rows.get((problem, "run_network"))
        out.append({"position": pos, "problem": problem, "setting": setting,
                    "ok": bngsim_result(g, caps)[0],
                    "reactions": (m.get("network") or {}).get("reactions"),
                    "species": (m.get("network") or {}).get("species"),
                    "exact": times.get((problem, "bngsim")),
                    "exact_cold": (_cold_value(exact_row, shared_key, shared_seconds)
                                   if exact_row is not None else None),
                    "exact_rn": times.get((problem, "run_network")),
                    "exact_bn_row": exact_row, "exact_rn_row": exact_rn_row,
                    "exact_verdict": exact_verdict,
                    "levels": levels})
    return out


def _psa_gate(verdict: str, bngsim_row: dict[str, str] | None,
              reference_row: dict[str, str] | None) -> tuple[bool, str]:
    """Whether a PSA timing may be shown: the cross-engine correctness check must
    pass and both engines must have a timing. Returns (shown, why not)."""
    if verdict != "ok":
        return False, {"DIFF": "differs"}.get(verdict, verdict or "not checked")
    for row in (bngsim_row, reference_row):
        if row is None:
            return False, "not timed"
        if (row.get("status") or "") != "timed":
            return False, _timing_status(row)
    return True, ""


def _psa_cell(level: dict[str, Any]) -> str:
    """One N_c cell of the landing page: BNGsim's per-trajectory PSA time, its
    warm speed-up over run_network at the same N_c in parentheses (gated on the
    cross-engine check), and whether its means agree with exact SSA."""
    shown, why = _psa_gate(level.get("verdict") or "", level.get("bn_row"),
                           level.get("rn_row"))
    if not shown:
        return f"– ({why})"
    t = level.get("seconds")
    if t is None:
        return "–"
    cell = _sig(t, 3)
    rn = level.get("rn_seconds")
    if rn and t:
        cell += f" ({_ratio(rn / t)}×)"
    passed = level.get("passed")
    return cell + (f" {ACCURATE[passed]}" if isinstance(passed, bool) else "")


def _psa_exact_cell(p: dict[str, Any]) -> str:
    """The ∞ cell: BNGsim's exact SSA per trajectory and, in parentheses, its
    warm speed-up over run_network's exact SSA (gated)."""
    shown, why = _psa_gate(p.get("exact_verdict") or "", p.get("exact_bn_row"),
                           p.get("exact_rn_row"))
    if not shown:
        return f"– ({why})"
    if not p.get("exact"):
        return "–"
    cell = _sig(p["exact"], 3)
    if p.get("exact_rn"):
        cell += f" ({_ratio(p['exact_rn'] / p['exact'])}×)"
    return cell


PSA_NOTE = (
    "Correctness is checked against run_network's PSA at the same population level, N_c. "
    "Accuracy is checked against BNGsim's exact stochastic simulation: ≈ means that the "
    "ensemble means agree with those of exact simulation, and ≠ means that they differ "
    "(a permutation max-T test over every species and time, with the Westfall-Young "
    "correction and α = 0.001). BNGsim's documentation gives N_c = 100 to 1000 as the "
    "working range of PSA. Below this range, a difference from exact simulation is "
    "expected, so the suite flags a difference only for N_c of 100 or more. Warm times "
    "are medians per trajectory. In parentheses is run_network's time over BNGsim's at "
    "the same N_c, shown only where the cross-engine correctness check passed and both "
    "engines were timed; above 1, BNGsim is faster. The one-shot costs per timed "
    "ensemble are in the cost table below.")


def _psa_compact(snap: Snapshot, labels: dict[str, str]) -> tuple[list[str], list[str]]:
    """psa-net's table for the landing page: per member, exact SSA's time, then at each
    N_c BNGsim's PSA time, its speedup and whether it agrees with exact SSA."""
    points = _psa_points(snap)
    ncs = sorted({lv["nc"] for p in points for lv in p["levels"]}, key=_natural)
    rows = []
    for p in points:
        by = {lv["nc"]: lv for lv in p["levels"]}
        rows.append([_model_cell(snap, p["problem"], labels), OK_CELLS.get(p["ok"], "–"),
                     str(p["reactions"] or "–"), _psa_exact_cell(p),
                     *(_psa_cell(by[nc]) if nc in by else "–" for nc in ncs)])
    header = ["model", "ok", "reactions", "exact (s/traj)",
              *(f"N_c = {nc.split('=', 1)[-1]} (s/traj)" for nc in ncs)]
    engines = [e for e in _engine_order({r.get("engine") or "" for r in snap.timing},
                                        snap.manifest) if e and e != "bngsim"]
    cost = _cost_summary(snap, snap.timing, engines,
                         [(p["position"], p["setting"]) for p in points])
    return (_table(header, "lcrr" + "r" * len(ncs), rows),
            [PSA_NOTE, *([cost] if cost else [])])


def _psa_section(snap: Snapshot) -> list[str]:
    """A psa-net snapshot's own PSA tables: per member and N_c, BNGsim's and
    run_network's warm cost per trajectory and their ratio (gated on the
    cross-engine check), the scaling diagnostics, and each engine's accuracy
    against its own exact SSA."""
    points = _psa_points(snap)
    if not points:
        return []

    def means(passed: Any, p_value: Any) -> str:
        text = ("same" if passed else "differ") if isinstance(passed, bool) else "–"
        return text + (f" (p {_sig(p_value, 2)})" if p_value is not None else "")

    def shift(value: Any, se: Any) -> str:
        if value is None:
            return "–"
        return _sig(value, 2) + (f" ± {_sig(se, 1)}" if se is not None else "")

    def variance(med: Any, hi: Any) -> str:
        return f"{_sig(med, 3)}, {_sig(hi, 3)}" if hi is not None else "–"

    cost_rows, diagnostic_rows, accuracy_rows = [], [], []
    for p in points:
        label = model_label(next((m for m in snap.manifest.get("members") or []
                                  if m.get("problem") == p["problem"]), {"id": p["problem"]}))
        shown, why = _psa_gate(p["exact_verdict"], p.get("exact_bn_row"),
                               p.get("exact_rn_row"))
        if shown:
            exact_bn = _sig(p["exact"], 3) if p["exact"] else "–"
            exact_rn = _sig(p["exact_rn"], 3) if p.get("exact_rn") else "–"
            exact_ratio = (f"{_ratio(p['exact_rn'] / p['exact'])}×"
                           if p.get("exact_rn") and p.get("exact") else "–")
        else:
            exact_bn = exact_rn = exact_ratio = "–"
        cost_rows.append([f"#{p['position']} {label}", "∞ (exact SSA)", exact_bn,
                          exact_rn, exact_ratio, "1×", "agrees" if shown else why])
        diagnostic_rows.append([f"#{p['position']} {label}", "∞", "exact", "–", "–", "–"])
        accuracy_rows.append([f"#{p['position']} {label}", "∞", "BNGsim", "–", "–", "–", ""])
        accuracy_rows.append(["", "", "run_network", "–", "–", "–", ""])
        for lv in p["levels"]:
            shown, why = _psa_gate(lv["verdict"], lv.get("bn_row"), lv.get("rn_row"))
            t, rn = lv["seconds"], lv["rn_seconds"]
            if shown:
                bngsim = _sig(t, 3) if t else "–"
                reference = _sig(rn, 3) if rn else "–"
                ratio = f"{_ratio(rn / t)}×" if t and rn else "–"
                own = f"{_ratio(p['exact'] / t)}×" if t and p.get("exact") else "–"
            else:
                bngsim = reference = ratio = own = "–"
            cost_rows.append(["", lv["nc"].split("=", 1)[-1], bngsim, reference, ratio,
                              own, "agrees" if shown else why])
            regime = lv["regime"] or "–"
            if lv.get("exactness"):
                regime += (" (= exact: ok)" if lv["exactness"] == "ok"
                           else f" (= exact: {lv['exactness']})")
            diagnostic_rows.append([
                "", lv["nc"].split("=", 1)[-1], regime,
                f"{lv['scaled_fraction']:.0%}"
                if lv["scaled_fraction"] is not None else "–",
                _sig(lv["mbar_max"], 2) if lv["mbar_max"] else "–",
                f"{_ratio(lv['predicted'])}×" if lv["predicted"] else "–",
            ])
            accuracy_rows.append([
                "", lv["nc"].split("=", 1)[-1], "BNGsim",
                means(lv["passed"], lv["p_value"]),
                shift(lv["mean_shift"], lv["mean_shift_se"]),
                variance(lv["variance_median"], lv["variance_max"]),
                "FLAG" if lv["flagged"] else "",
            ])
            accuracy_rows.append([
                "", "", "run_network",
                means(lv["rn_passed"], lv["rn_p_value"]),
                shift(lv["rn_mean_shift"], lv["rn_mean_shift_se"]),
                variance(lv["rn_variance_median"], lv["rn_variance_max"]), "",
            ])
    return ["", "## Partial scaling", "",
            "Warm times are medians per trajectory. *N_c*: the population level below "
            "which a reaction channel is not scaled (∞: exact SSA). The ∞ row is each "
            "engine's exact SSA under this suite's own protocol and horizons, timed in "
            "the same interleave, so it is a like-for-like anchor, not the ssa-net "
            "suite's exact row. *BNGsim vs run_network* is run_network's time over "
            "BNGsim's; above 1, BNGsim is faster. *vs own exact* is BNGsim's exact SSA "
            "time over its PSA time. A timing is shown only where the cross-engine "
            "correctness check passed and both engines were timed; the last column says "
            "why a row is blank.", "",
            *_table(["model", "N_c", "BNGsim (s/traj)", "run_network (s/traj)",
                     "BNGsim vs run_network", "vs own exact", "vs run_network"],
                    "lrrrrrl", cost_rows),
            "",
            "Scaling diagnostics. *regime*: whether any bngsim trajectory scaled; where "
            "none did, PSA is exact SSA and the row also says whether its ensemble "
            "agrees with the exact one (*= exact*). *scaled*: the share of trajectories "
            "that scaled; *max m̄*: the largest mean firing multiplicity; *events*: "
            "bngsim's median exact/scaled event count per trajectory, a diagnostic, not "
            "a wall-clock speed-up.", "",
            *_table(["model", "N_c", "regime", "scaled", "max m̄", "events"],
                    "lrlrrr", diagnostic_rows),
            "",
            "Accuracy against each engine's own exact SSA, reported and never gating a "
            "job. *means*: a means-only permutation max-T test (Westfall-Young, α = "
            "0.001), with its p. *mean shift d*: the largest |mean PSA − mean exact| in "
            "exact-SD units, ± its standard error. *variance ratio*: the median and "
            "largest PSA/exact variance ratio over cells. *FLAG*: at an N_c in PSA's "
            "working range (100 to 1000) bngsim's PSA scaled and its means differ from "
            "exact SSA; below that range a difference is expected and is reported only.", "",
            *_table(["model", "N_c", "engine", "means vs exact", "mean shift d",
                     "variance ratio", "flag"],
                    "lrlllll", accuracy_rows)]


def _suite_section(snap: Snapshot, entry: dict[str, Any],
                   labels: dict[str, str]) -> list[str]:
    """One suite on the landing page: what it is, BNGsim's result, its table."""
    t = entry.get("bngsim_result") or {}
    what = DESCRIPTIONS.get(snap.suite, snap.suite)
    result = f"BNGsim was correct in {t.get(CORRECT, 0)} of {t.get('jobs', 0)} tests"
    extra = [f"{t[k]} {word}" for k, word in ((WRONG, "wrong"), (DECLINES, "declined"),
                                              ("not_judged", "not judged"),
                                              (PENDING, "pending")) if t.get(k)]
    if extra:
        result += f" ({', '.join(extra)})"
    marks = "".join(f" These results are {word}." for word, on in
                    (("provisional", entry.get("provisional")),
                     ("partial", entry.get("partial"))) if on)
    caps = snap.manifest.get("capabilities") or []
    table, notes = (_psa_compact if "psa" in caps else _suite_table)(snap, labels)
    return ["", f"### [{snap.suite}]({entry['snapshot']}/{README})", "",
            f"{what} The suite has {entry.get('members')} models and "
            f"{entry.get('job_recipe')}. {result}.{marks}", "",
            *table, *(x for note in notes for x in ("", note))]


def _suites_section(entries: list[dict[str, Any]], labels: dict[str, str],
                    published: Path | None, snaps: dict[Path, Snapshot]) -> list[str]:
    """The landing page's per-suite tables, empty without the published directory (a
    synthetic index has no snapshots to read)."""
    if published is None or not entries:
        return []
    lines = ["", "## Suites", "", SUITES_INTRO]
    for e in entries:
        path = Path(published) / e["snapshot"]
        snap = snaps.get(path) or read_snapshot(path)
        lines += _suite_section(snap, e, labels)
    return lines


def _join(items: list[str]) -> str:
    """``a``, ``a and b``, ``a, b and c``: a list in a sentence, without a serial comma."""
    items = list(items)
    if len(items) < 2:
        return "".join(items)
    return f"{', '.join(items[:-1])} and {items[-1]}"


def _tests(n: int) -> str:
    return f"{n} test{'s' if n != 1 else ''}"


def _correctness_section(entries: list[dict[str, Any]],
                         simulators: list[dict[str, Any]]) -> list[str]:
    """The landing page's correctness: BNGsim's result over the suites shown, then each
    simulator's on the same jobs."""
    if not entries:
        return []
    total: Counter = Counter()
    n_members = 0
    for e in entries:
        total.update(e["bngsim_result"])
        n_members += e["members"]
    # Why BNGsim's answers count as correct: one sentence per kind, the first one
    # saying "of these tests".
    kinds = [(total["pass"], "every reference simulator agreed with BNGsim."),
             (total["reference_failed"],
              "a reference simulator failed (it crashed, timed out or was contradicted by "
              "two other simulators), and the others agreed with BNGsim."),
             (total["attributed"],
              "a review traced every disagreement to a reference simulator or to a "
              f"difference in conventions ([{attribution.FILE}]({attribution.FILE}))."),
             (total["harness_agreed"],
              "another reference simulator agreed with BNGsim, and a review traced the "
              f"disagreement to our test code ([{attribution.FILE}]({attribution.FILE})).")]
    why = [f"In {n}{' of these tests' if not i else ''}, {text}"
           for i, (n, text) in enumerate((n, t) for n, t in kinds if n)]
    n_suites = len(entries)
    lines = ["", "## Correctness", "",
             f"We checked BNGsim's answers in {total['jobs']} tests of {n_members} models "
             f"in {n_suites} suite{'s' if n_suites != 1 else ''}. Each test runs one model "
             "with BNGsim and with every reference simulator that can run it. Speed is "
             "compared only on answers that passed this check, except where a timing "
             "table says a time could not be checked.", "",
             f"- BNGsim was correct in {total[CORRECT]} of {total['jobs']} tests."
             + "".join(f" {w}" for w in why),
             (f"- BNGsim was wrong in {_tests(total[WRONG])}. " if total[WRONG]
              else "- BNGsim was never wrong. ")
             + "A result counts as wrong if a disagreement stands or if BNGsim fails or "
             "runs out of time."
             + (" The full results for each suite list every wrong result."
                if total[WRONG] else ""),
             (f"- BNGsim declined {_tests(total[DECLINES])}. " if total[DECLINES]
              else "- BNGsim declined no tests. ")
             + "BNGsim declines a model or protocol that it does not support, and it "
             "says why.",
             *([f"- {_tests(total['not_judged'])} could not be judged, because the model "
                "could not be prepared or no reference simulator can run it."]
               if total["not_judged"] else []),
             *([f"- {_tests(total[PENDING])} had no result when the results were "
                "published. These tests are left out of the counts above."]
               if total[PENDING] else [])]
    if simulators:
        cols = [k for k in SIM_RESULTS if k != "not judged"
                or any(s.get(k) for s in simulators)]
        rows = []
        for s in simulators:
            name = f"**{s['name']}**" if s["simulator"] == "bngsim" else s["name"]
            rows.append([name,
                         ", ".join(s.get("versions") or []) or "–", str(s["jobs"]),
                         *(str(s.get(k, 0)) for k in cols)])
        lines += ["", "The table below gives the results of every simulator in the same "
                  "tests. A simulator is counted once in each test, whichever of its modes "
                  "ran.", "",
                  *_table(["simulator", "version", "tests", *cols], "llr" + "r" * len(cols),
                          rows),
                  "",
                  "A simulator is run only in the tests to which it applies; for example, "
                  "an SBML simulator is not run on a BioNetGen XML file. Each reference "
                  "simulator's answer is compared with BNGsim's. Correct means that the two "
                  "agreed and the test's answer stands: every simulator that gave an answer "
                  "agreed, or the one that disagreed was outvoted by two that agreed. Wrong "
                  "answer means that the simulator was the one outvoted, that a review traced "
                  "a disagreement to it, "
                  "that it returned no value for a compared species or time, or that its "
                  "steady state failed our direct check of the model's rates of change. "
                  "Did not converge means the solver ran and reported that it could not "
                  "reach a result; crash means it died or raised an unexpected error; too "
                  "slow means it returned nothing within its time budget. Unsupported "
                  "means that the simulator, or our code for running it, cannot run the "
                  "model or protocol faithfully. Each failure of a reference simulator is "
                  "listed, with its report to the simulator's developers, in "
                  f"[{REFERENCE_FAILURES}]({REFERENCE_FAILURES})."]
    return lines


def _sharding_section(entry: dict[str, Any] | None,
                      published: Path | None = None) -> list[str]:
    """The landing page's parameter-sharding section, empty when there is none.
    ``published``: where the entry's ``sharding.csv`` is read, for the members whose
    one chunk alone beat the serial solve (``plots.one_chunk_gaps``)."""
    if not entry:
        return []
    from . import plots

    gaps = []
    if published is not None and (Path(published) / entry["csv"]).is_file():
        gaps = plots.one_chunk_gaps(_read_csv(Path(published) / entry["csv"]))
    gap_text = ""
    if gaps:
        low, high = min(g["one_chunk"] for g in gaps), max(g["one_chunk"] for g in gaps)
        span = f"{low:.2f}" if f"{low:.2f}" == f"{high:.2f}" else f"{low:.2f} to {high:.2f}"
        gap_text = (
            f" For {_join([plots._series_label(g, None) for g in gaps])}, one group on "
            f"one worker, which is not sharding, was already {span} times as fast as the "
            "undivided calculation, so part of the speedup in panel a is not parallel "
            "work. Panel b measures every configuration against that one-group run.")

    outcomes = {k: n for k, n in (entry.get("correctness") or {}).items() if n}
    n = sum(outcomes.values())
    if not outcomes:
        checked = "No correctness test has a result yet."
    elif set(outcomes) == {"PASS"}:
        checked = f"All {n} correctness tests passed." if n != 1 else \
            "The one correctness test passed."
    else:
        checked = (f"Of the {n} correctness tests, "
                   + _join([f"{c} had the outcome {k}" for k, c in sorted(outcomes.items())])
                   + ".")
    return ["", "## Parameter sharding", "",
            "BNGsim computes sensitivities, the derivatives of a model's solution with "
            "respect to its parameters, by solving one extra set of equations for each "
            "parameter along with the model. It can divide the parameters into "
            "groups and solve the groups in parallel, which we call parameter sharding. "
            "We checked each way of dividing the parameters against the undivided "
            "calculation on one core, and we timed it against that calculation on a whole "
            "computer. These tests run only BNGsim and are not counted in the totals above. "
            f"{checked} The [full results]({entry['snapshot']}/{README}) and the data "
            f"([{Path(entry['csv']).name}]({entry['csv']})) give every configuration.", "",
            f"**{plots.SHARDING_BENEFIT_TITLE}.** This figure shows the models for which "
            "sharding pays, that is, for which it is at least "
            f"{plots.SHARDING_BENEFIT:g} times faster than the undivided calculation with two "
            "or more workers (parallel processes). The CPU time is summed over all "
            "workers.", "",
            f"![{plots.SHARDING_BENEFIT_TITLE}](sharding/{plots.FIGURE_DIR}/"
            f"{plots.SHARDING_BENEFIT_FIGURE})", "",
            f"**{plots.SHARDING_TITLE}.** This figure shows every model, including the small "
            "ones for which sharding costs more than it saves (a speedup below 1 in panel "
            "a). Points on the dotted line show perfect scaling." + gap_text, "",
            f"![{plots.SHARDING_TITLE}](sharding/{plots.FIGURE_DIR}/{plots.SHARDING_FIGURE})"]


def _showcases_section(entries: list[dict[str, Any]]) -> list[str]:
    """The landing page's pointer to the showcases (``showcases/``), empty when there are
    none."""
    if not entries:
        return []
    from . import showcase

    base = f"../{showcase.DIR}"
    items = []
    for e in entries:
        b = e.get("bngsim") or {}
        node = (e.get("node_type") or "").replace(" | ", ", ")
        items.append(f"- [{e['model']}: {e['study_title']}]({base}/{e['readme']}), "
                     f"measured with bngsim {b.get('version')}"
                     + (f" on {node}" if node else "") + ".")
    return ["", "## Showcases", "",
            "We also ran a few large applications in full. They are too costly to repeat "
            "for every bngsim release, so we report them separately, in "
            f"[showcases]({base}/{README}), each with the bngsim build, the other "
            "simulators and the computer it was measured with. They are not counted in "
            "the totals above.", "", *items]


#: A head-to-head set's per-engine classes, in the order its table lists them.
#: ``right``, ``refused_as_owed`` and a suite-permitted refusal are passes;
#: ``cannot_express`` says the engine could not be given the case;
#: ``reference_failed`` and ``harness_error`` say nothing about the engine;
#: every other class is a failure.
_HEAD_TO_HEAD_CLASSES = (
    ("right", "right"),
    ("refused_as_owed", "refused as owed"),
    ("wrong_warned", "wrong (warned)"),
    ("wrong_silent", "wrong (silent)"),
    ("refused", "refused"),
    ("answered_where_none_exists", "answered where none exists"),
    ("solver_failure", "solver failure"),
    ("crashed", "crashed"),
    ("timeout", "timeout"),
    ("cannot_express", "cannot express"),
    ("reference_failed", "reference failed"),
    ("harness_error", "harness error"),
)


def _engine_name(engine: str) -> str:
    return "BNGsim" if engine == "bngsim" else ENGINE_NAMES.get(engine, engine)


def _head_to_head_section(e: dict[str, Any]) -> list[str]:
    """One head-to-head set (the discontinuity suite): each engine's points by
    class, so the page compares BNGsim with the other engine instead of showing
    a conformance score the set does not have."""
    counts = e.get("counts") or {}
    classes = counts.get("classes") or {}
    engines = [x for x in ("bngsim", "amici") if x in classes]
    engines += sorted(set(classes) - set(engines))
    split = counts.get("refused_split") or {}
    shown = []
    for key, label in _HEAD_TO_HEAD_CLASSES:
        if key == "refused" and split:
            for kind, kind_label in (("permitted", "refused (permitted)"),
                                     ("unsupported", "refused (unsupported)")):
                if any((split.get(x) or {}).get(kind) for x in engines):
                    shown.append((f"refused_{kind}", kind_label))
        elif any((classes.get(x) or {}).get(key) for x in engines):
            shown.append((key, label))
    cases = counts.get("cases_by_engine") or {}
    with_points = counts.get("cases_with_points_by_engine") or {}
    points = counts.get("points_by_engine") or {}
    rows = []
    for engine in engines:
        c = classes.get(engine) or {}
        n = points.get(engine)
        right = c.get("right", 0)
        cell = {}
        for key, _ in shown:
            if key in ("refused_permitted", "refused_unsupported"):
                value = (split.get(engine) or {}).get(key[len("refused_"):], 0)
            else:
                value = c.get(key, 0)
            if key == "right" and n:
                cell[key] = f"{value:,} ({100 * value / n:.1f}%)"
            else:
                cell[key] = f"{value:,}"
        rows.append([_engine_name(engine),
                     f"{cases[engine]:,}" if isinstance(cases.get(engine), int) else "–",
                     f"{with_points[engine]:,}"
                     if isinstance(with_points.get(engine), int) else "–",
                     f"{n:,}" if isinstance(n, int) else "–",
                     *(cell[key] for key, _ in shown)])
    # What the reader needs to compare the columns fairly.
    notes = ["Right means the point matched the exact answer within the case's "
             "allowance; refused as owed means no answer exists and the engine "
             "refused as the case requires. A permitted refusal is one the suite "
             "allows where an answer exists but the engine may decline it, and it "
             "passes under the suite's own rules; an unsupported refusal declines a "
             "case that has an answer. Wrong (warned or silent), answered where none "
             "exists, solver failure, crashed and timeout are failures. Cannot express "
             "means the engine could not be given the case; reference failed and "
             "harness error say nothing about the engine."]
    coverage = counts.get("amici_coverage") or {}
    total_cases = counts.get("set_cases")
    if coverage and total_cases:
        bits = []
        if coverage.get("out"):
            bits.append(f"it cannot express {coverage['out']}")
        if coverage.get("not_built"):
            bits.append(f"{coverage['not_built']} did not finish building")
        notes.append(f"AMICI could be given {coverage.get('in', 0)} of the {total_cases} "
                     f"cases" + (f": {', '.join(bits)}" if bits else "")
                     + f". BNGsim ran {cases.get('bngsim', total_cases)}.")
    owes = (counts.get("owes_refusal") or {}).get("points_per_engine")
    if owes:
        notes.append(f"On the {owes:,} points per engine where the case owes a refusal, "
                     "AMICI has no way to refuse, so a result there is answered where "
                     "none exists rather than wrong.")
    if with_points:
        notes.append("Only "
                     + _join([f"{with_points[x]} of {_engine_name(x)}'s {cases[x]} cases"
                              for x in engines if x in with_points and x in cases])
                     + " have time-course points; the others have none.")
    versus = " vs ".join(_engine_name(x) for x in engines)
    return ["", f"### {e['name']}: {versus}", "",
            f"Each engine is judged against the suite's exact answer at every point, "
            f"so this compares {' and '.join(_engine_name(x) for x in engines)} directly "
            f"rather than reporting a conformance score. The "
            f"[{e['name']} page]({e['snapshot']}/{README}) gives every case and family. "
            + " ".join(notes), "",
            *_table(["engine", "cases", "with points", "points",
                     *(label for _, label in shown)],
                    "l" + "r" * (3 + len(shown)), rows)]


def _standards_section(entries: list[dict[str, Any]]) -> list[str]:
    """The landing page's standards-conformance section, empty when there is none.

    A set with an official score or BNGsim's fair runner gets the match/pass
    table. A head-to-head set (the discontinuity suite) has neither, so it gets
    its own per-engine table instead of a fallback number in both columns.
    """
    if not entries:
        return []
    scored = [e for e in entries if not (e.get("counts") or {}).get("classes")]
    head_to_head = [e for e in entries if (e.get("counts") or {}).get("classes")]
    lines = ["", "## Standards conformance", "",
             "We also ran published test sets in full. These results are not counted in the "
             "totals above.", ""]
    if scored:
        rows = []
        for e in scored:
            std = e.get("standard") or {}
            counts = e.get("counts") or {}
            official = counts.get("official") or {}
            fair = (counts.get("fair") or {}).get("summary") or {}
            fair_pass = (fair.get("bngsim") or {}).get("pass")
            outcomes = counts.get("outcomes") or {}
            match = official.get("match", outcomes.get("PASS", "–"))
            passed = fair_pass if fair_pass is not None else outcomes.get("PASS", "–")
            rows.append([f"[{e['name']}]({e['snapshot']}/{README})",
                         f"{std.get('describe')} ({str(std.get('commit'))[:8]})",
                         str(match), str(passed)])
        # A set that runs BNGsim outside its defaults says so here, not only in its
        # own README: everywhere else every engine runs at its defaults.
        suite_conventions = sorted({e["name"] for e in scored
                                    if e.get("conventions") == "sbml-test-suite"})
        note = ([f"For {_join(suite_conventions)}, BNGsim runs in its SBML Test Suite mode, "
                 "which is not its default. We use this mode because the expected results of "
                 "the test suite use the constants of the SBML specification (for example, "
                 "its value of Avogadro's number). The set's page says what the mode changes. "
                 "Everywhere else, every simulator runs with its default settings.", ""]
                if suite_conventions else [])
        lines += ["Match is the number of test cases that the official scoring of a test "
                  "set accepts, and pass is the number that pass under the grading of "
                  "BNGsim's own test runner. The page for each set gives the result for "
                  "every test case.", "",
                  *note,
                  *_table(["test set", "version", "match", "pass"], "llrr", rows)]
    # A set that ran more than one engine also reports each engine's declared
    # support and its supported pass rate, the official database's metric.
    from .standards import ENGINE_LABELS
    for e in scored:
        support = ((e.get("counts") or {}).get("fair") or {}).get("support") or {}
        core = support.get("core") or {}
        if not core:
            continue
        rows = []
        for engine, s in core.items():
            pct = (f"{100 * s['supported_pass']:.1f}%"
                   if s.get("supported_pass") is not None else "–")
            rows.append([ENGINE_LABELS.get(engine, engine), str(s.get("supported", 0)),
                         str(s.get("unsupported", 0)), str(s.get("pass", 0)),
                         str(s.get("fail", 0)), pct])
        lines += ["", f"### {e['name']}: support and supported pass", "",
                  "Pass and fail are measured here over the supported cases. "
                  "Unsupported is the engine's public SBML Test Suite Database "
                  "declaration plus any clean measured refusal. BNGsim runs twice: "
                  "in the suite's conventions (its submission's configuration) and "
                  "at its own defaults; the defaults run is classified from its own "
                  "refusals because an empty AlgebraicRule is a supported no-op "
                  "there. The hierarchical comp cases are excluded (the other "
                  "submissions do not cover them); the table uses this checkout's "
                  "1,666 core cases, not the official database's 1,664.",
                  "",
                  *_table(["engine", "supported", "unsupported", "pass", "fail",
                           "supported pass"], "lrrrrr", rows)]
    for e in head_to_head:
        lines += _head_to_head_section(e)
    return lines


def _count_cell(recipe: str) -> str:
    """A job recipe in a column headed "tests": ``20 (10 auto, 10 fitted)``."""
    return re.sub(r"^(\d+) tests?\b", r"\1", recipe or "")


def _status_section(idx: dict[str, Any], seen: str, version: str | None) -> list[str]:
    """Every suite's snapshot, whether it is shown (of bngsim ``version``) and whether it
    is out of date; what the outcome codes mean."""
    rows, stale = [], []
    for e in idx["suites"]:
        if e.get("snapshot") is None:
            rows.append([e["suite"], "–", "–", "–", "–", "not published"])
            continue
        readme = f"{e['snapshot']}/{README}"
        b = e.get("bngsim") or {}
        if e["status"] == staleness.CURRENT:
            status = "current" + (f" ({'; '.join(e['notes'])})" if e.get("notes") else "")
        else:
            status = str(e["status"]).lower()
            stale.append(f"- {e['suite']} (bngsim {b.get('version')}): "
                         + "; ".join(e["reasons"]) + ".")
        published = f"{b.get('version')}, {str(e.get('published') or '')[:10]}"
        if e.get("shown"):
            p = e.get("pending") or {}
            n_pending = (p.get("correctness") or 0) + (p.get("timing") or 0)
            published += "".join(f", {word}" for word, on in
                                 (("provisional", e.get("provisional")),
                                  ("partial", e.get("partial"))) if on) \
                + (f" ({_tests(n_pending)} pending)" if e.get("partial") else "")
            rows.append([f"[{e['suite']}]({readme})", str(e["members"]),
                         _count_cell(e["job_recipe"]), published,
                         _result_cell(e["bngsim_result"]), status])
        else:
            rows.append([e["suite"], str(e["members"]), _count_cell(e["job_recipe"]), published,
                         f"not yet run with {version}", status])
    legend = [f"- {o}: {OUTCOME_MEANINGS[o]}" for o in OUTCOMES]
    return ["", "## Status", "", seen, "",
            *_table(["suite", "models", "tests", "bngsim, published", "BNGsim's result",
                     "status"], "lrllll", rows),
            "",
            *(["<details>",
               f"<summary>Why the results of {len(stale)} suite"
               f"{'s are' if len(stale) != 1 else ' are'} out of date</summary>", "",
               *stale, "", "</details>", ""] if stale else []),
            "A suite's results are out of date when a newer bngsim release is on PyPI or "
            "when the repository would now test something different: the suite's models, "
            "a model file, a protocol, the way an answer is judged, our test code "
            "(problems/ and the code) or the version of a simulator. Regenerating this page "
            "(`bench publish --index`) does not rerun any test. `bench staleness` reports "
            "why results are out of date; a weekly workflow runs it and keeps an issue open "
            "while any suite is out of date. New results for a suite replace the old ones, "
            "so this directory holds the results of one bngsim release, and git history "
            "holds the rest.",
            "",
            "BNGsim's result counts a test as correct if BNGsim agreed with every reference "
            "simulator that ran. A failure of a reference simulator (a crash, a timeout or "
            "an answer contradicted by two other simulators) does not count against "
            "BNGsim, and neither does a disagreement that a review traced to the reference "
            "simulator. A test counts as wrong if a disagreement stands or if BNGsim failed "
            "or ran out of time, and as declined if BNGsim declined the model or protocol "
            "and said why. The outcome of each test is recorded as one of the following "
            "codes in the suite's correctness.csv.",
            "",
            *legend]


def _shown(entries: list[dict[str, Any]], version: str | None) -> list[dict[str, Any]]:
    return [e for e in entries if version and _version(e) == version]


def page_release(idx: dict[str, Any]) -> str | None:
    """The bngsim release whose results the page shows: the one its suites were
    published for (``shown_release``), or with no suite published, the newest
    release of the rest."""
    return (idx.get("shown_release") or {}).get("version") or newest_version(
        _version(e) for key in ("standards", "sweeps", "sharding") for e in idx.get(key) or [])


def index_readme(idx: dict[str, Any], published: Path | None = None,
                 snaps: dict[Path, Snapshot] | None = None) -> str:
    """The results page (``published/README.md``): the front page of ``pages``."""
    return pages(idx, published, snaps)[README]


# The pages ``pages`` writes beside the front page, relative to published/.
PAGES = ("correctness.md", "timing.md", "sweeps.md", "status.md", "glossary.md",
         "results.html", "figures/speedups.svg")


def pages(idx: dict[str, Any], published: Path | None = None,
          snaps: dict[Path, Snapshot] | None = None,
          sweep_svgs: dict[str, str] | None = None) -> dict[str, str]:
    """Every top-level page of one bngsim release's results (``shown_release``), by
    its path under published/: the front page (README.md), correctness and timing
    model by model, the sweeps, the status of every snapshot, the glossary, the summary
    figure and the self-contained HTML report (``bench.present``, ``bench.report_html``).
    The figure is left out where there is nothing to compare. ``sweep_svgs`` are the
    sweep figures by file name (``plots.generated``), which the HTML report carries;
    without them, the committed figures are read (``generated`` passes the ones it
    draws, and the summary test keeps the committed ones current)."""
    from . import figures, plots, present, report_html

    snaps = snaps or {}
    rel = idx.get("bngsim_release") or {}
    seen = (f"The newest bngsim release on PyPI is {rel['version']} (checked on "
            f"{rel['checked']})." if rel.get("version")
            else "We have not checked for the newest bngsim release on PyPI.")
    if idx.get("skipped_releases"):
        skipped = idx["skipped_releases"]
        seen += (f" We skipped {_join(skipped)} on purpose "
                 f"([{staleness.SKIPPED_FILE}]({staleness.SKIPPED_FILE})), so no results "
                 f"are out of date because of {'it' if len(skipped) == 1 else 'them'}.")
    version = page_release(idx)
    suites = [e for e in idx["suites"] if e.get("shown")]
    standards = _shown(idx.get("standards") or [], version)
    sweeps = [e for e in _shown(idx.get("sweeps") or [], version) if not e.get("partial")]
    sharding = _shown(idx.get("sharding") or [], version)[-1:]
    hidden = [e["suite"] for e in idx["suites"] if e.get("snapshot") and not e.get("shown")]
    hidden += [f"the {e['name']} test set" for e in idx.get("standards") or []
               if e not in standards]
    hidden += sorted({e["sweep"] for e in idx.get("sweeps") or []}
                     - {e["sweep"] for e in sweeps})
    if idx.get("sharding") and not sharding:
        hidden.append("the parameter-sharding study")
    # A figure with a full sweep behind it has data (``plots.available``).
    sweep_figures = [name for name in plots.FIGURES
                     if any(e.get("figure") == name for e in sweeps)]
    labels = idx.get("labels") or {}
    groups = present.all_groups(suites, snaps, published, labels)
    comparisons = present.sweep_comparisons(sweeps, published)
    forest = figures.forest(groups, comparisons) if groups or comparisons else ""
    # The front page and the HTML report show the figures of the sweeps compared with
    # another simulator; sweeps.md has every figure.
    compared = {c.sweep for c in comparisons}
    compared_figures = [name for name in sweep_figures if any(
        e.get("figure") == name and e["sweep"] in compared for e in sweeps)]
    if sweep_svgs is None:
        sweep_svgs = {}
        for name in compared_figures if published is not None else []:
            path = Path(published) / "sweeps" / plots.FIGURE_DIR / name
            if path.is_file():
                sweep_svgs[name] = path.read_text(encoding="utf-8")
    # timing.md had the sweeps; its heading stays, so that an old link still lands.
    sweeps_lines = ["", "## Sweeps", "", "The sweeps, every one with its figure and data, "
                    f"are on [{present.SWEEPS_PAGE}]({present.SWEEPS_PAGE})"
                    + ("; the front page shows those that compare BNGsim with another "
                       "simulator ([README.md](README.md"
                       f"#{present._anchor(present.SWEEPS_HEADING)}))." if comparisons
                       else ".")] if sweeps else []
    sharding_lines = _sharding_section(sharding[0] if sharding else None, published)
    standards_lines = _standards_section(standards)
    showcases_lines = _showcases_section(idx.get("showcases") or [])
    out = {
        README: present.landing(idx, groups, comparisons, version, hidden, bool(forest),
                                showcases_lines,
                                sweep_figures=_sweep_figure_lines(sweeps, compared_figures),
                                sweeps_page=bool(sweeps)),
        "correctness.md": present.correctness_page(idx, published, snaps, version,
                                                   standards_lines),
        "timing.md": present.timing_page(groups, version, sweeps_lines, sharding_lines),
        present.SWEEPS_PAGE: _sweeps_page(sweeps, sweep_figures, comparisons, version),
        "status.md": present.status_page(idx, seen, version),
        "glossary.md": present.glossary_page(),
    }
    if forest:
        out[f"{present.FIGURE_DIR}/{present.FOREST}"] = forest
    out[present.HTML_PAGE] = report_html.report(
        idx, published, snaps, groups, comparisons, version, hidden, forest, out,
        [(name, sweep_svgs[name], present.figure_sweeps(name, sweeps))
         for name in compared_figures if name in sweep_svgs], sweeps_page=bool(sweeps))
    return out


def status_of(idx: dict[str, Any] | None) -> list[tuple[Any, ...]] | None:
    """What an index says about each suite -- snapshot, status, reasons -- without
    the day the bngsim release was looked up."""
    if not idx:
        return None
    return [(e.get("suite"), e.get("snapshot"), e.get("status"), tuple(e.get("reasons") or ()),
             tuple(e.get("notes") or ())) for e in idx.get("suites") or []]


def committed_status(published: Path) -> list[tuple[Any, ...]] | None:
    """``status_of`` the committed published/index.json."""
    try:
        return status_of(json.loads((Path(published) / INDEX_JSON).read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return None


def staleness_markdown(idx: dict[str, Any], *, shown: bool, link_base: str | None) -> str:
    """The out-of-date suites as markdown, for the issue the staleness workflow keeps:
    each with its latest snapshot and every reason. ``shown`` says whether the
    committed index already says so; ``link_base`` is the URL published/ paths are
    relative to (plain paths without it)."""
    rel = idx.get("bngsim_release") or {}
    stale = [e for e in idx["suites"] if e["status"] == staleness.OUT_OF_DATE]
    unpublished = [e["suite"] for e in idx["suites"] if e["status"] == staleness.NOT_PUBLISHED]

    def where(e: dict[str, Any]) -> str:
        label = e["snapshot"].split("/", 1)[-1]
        if link_base:
            return f"[{label}]({link_base.rstrip('/')}/{e['snapshot']}/{README})"
        return f"`published/{e['snapshot']}`"

    seen = (f"newest bngsim release on PyPI: {rel['version']}, looked up {rel['checked']}"
            if rel.get("version") else "bngsim release not looked up")
    if idx.get("skipped_releases"):
        seen += "; skipped on purpose: " + ", ".join(idx["skipped_releases"])
    lines = [f"{len(stale)} published suite{'s are' if len(stale) != 1 else ' is'} out of "
             f"date ({seen}).", ""]
    if stale:
        lines += _table(["suite", "snapshot", "why"], "lll",
                        [[e["suite"], where(e), "; ".join(e["reasons"])] for e in stale])
        lines.append("")
    if unpublished:
        lines += [f"Not published yet: {', '.join(unpublished)}.", ""]
    if not shown:
        lines += ["The committed `published/README.md` does not show this yet: run "
                  "`pixi run bench publish --index` and commit it.", ""]
    lines += ["To bring a suite up to date, re-run it (`bench submit SUITE`), publish it "
              "(`bench publish SUITE`) and commit `published/`. The staleness workflow "
              "(`.github/workflows/staleness.yml`) updates this issue every week and on "
              "every push to main, and closes it when every published suite is current."]
    return "\n".join(lines) + "\n"


def recorded_release(published: Path) -> dict[str, str] | None:
    """The bngsim release the committed index records, if any."""
    try:
        idx = json.loads((Path(published) / INDEX_JSON).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    rel = idx.get("bngsim_release")
    return rel if isinstance(rel, dict) and rel.get("version") else None


def generated(published: Path, problems: list[specs.Problem], jobs: list, *,
              release: dict[str, str] | None, root: Path) -> dict[Path, str]:
    """Every generated file under ``published`` and what it should hold."""
    from .publish import (CORRECTNESS_COLUMNS, EXTRA_TABLES, TIMING_COLUMNS, csv_text,
                          snapshot_extra_tables, snapshot_tables)

    published = Path(published)
    files = {}
    snaps: dict[Path, Snapshot] = {}
    provisional = staleness.provisional_releases(published)
    for paths in snapshots(published).values():
        for p in paths:
            # The CSVs from the snapshot's own records, then the README from them.
            corr, timing = snapshot_tables(p)
            texts = {"correctness.csv": csv_text(CORRECTNESS_COLUMNS, corr),
                     "timing.csv": csv_text(TIMING_COLUMNS, timing)}
            # The extra CSVs of the snapshot's capability (solver counters, PSA's
            # diagnostics), from the same records.
            texts.update({name: csv_text(EXTRA_TABLES[name][0], rows)
                          for name, rows in snapshot_extra_tables(p).items()})
            files.update({p / name: text for name, text in texts.items()})
            snap = read_snapshot(p)
            snap = Snapshot(p, snap.manifest, *(
                list(csv.DictReader(io.StringIO(texts[name])))
                for name in ("correctness.csv", "timing.csv")))
            snaps[p] = snap
            files[p / README] = snapshot_readme(
                snap, provisional.get((snap.manifest.get("bngsim") or {}).get("version")))
    idx = index(published, problems, jobs, release=release, root=root, snaps=snaps)
    files[published / INDEX_JSON] = json.dumps(idx, indent=1) + "\n"
    # The sweep figures, from the same committed rows as the page's sweep table: the
    # full snapshots of the page's release. The HTML report carries them too.
    from . import plots

    sweep_figures = plots.generated(published, page_release(idx))
    files.update({published / name: text for name, text in pages(
        idx, published, snaps, {p.name: t for p, t in sweep_figures.items()}).items()})
    # Every reference-engine failure, by engine, across the suites the page shows and
    # screening.
    from . import ledger

    shown = {p for p, s in snaps.items()
             if any(e.get("shown") and e.get("snapshot") == p.relative_to(published).as_posix()
                    for e in idx["suites"])}
    files.update(ledger.files(published, {p: snaps[p] for p in shown},
                              attribution.load(published), staleness.pins(root)))
    files.update(sweep_figures)
    # The parameter-sharding figures, from the newest snapshot's committed CSV.
    files.update(plots.sharding_generated(published, idx.get("sharding") or [],
                                          labels={p.id: model_label(p) for p in problems}))
    return files


def differing(files: dict[Path, str]) -> list[Path]:
    """The generated files whose committed text is not what they should hold."""
    return [p for p, text in files.items()
            if not p.exists() or p.read_text(encoding="utf-8") != text]


def write(files: dict[Path, str]) -> list[Path]:
    """Write every file that differs; return those written."""
    changed = differing(files)
    for p in changed:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(files[p], encoding="utf-8")
    return changed
