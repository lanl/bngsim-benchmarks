"""How the published results are presented: paired comparisons, one number per cell.

``bench publish --index`` writes these pages from the same snapshots as index.json
(``summary.generated``):

    published/README.md            the front page: correctness in one table; speed in
                                   two (repeat runs, one run from scratch) and a summary
                                   figure; the sweeps in one table and their figures;
                                   status in a sentence
    published/correctness.md       every suite's verdicts, model by model; the standards
    published/timing.md            every suite's times, model by model; sharding
    published/sweeps.md            every sweep: its figure, its data, how many agreed
    published/status.md            every snapshot's status, and why one is out of date
    published/glossary.md          the words the pages use
    published/figures/speedups.svg the summary figure (``figures.forest``)
    published/results.html         all of it in one self-contained file (``report_html``)

Every page follows the same rules, so that no table can be misread
(docs/published_format.md, "How results are presented"):

1. Paired. Speed is compared model by model, on the models where both simulators gave
   a checked answer. No statistic of one simulator's times is set beside a statistic
   of another's over other models.
2. One direction. Every ratio is the other simulator's time divided by BNGsim's, so
   above 1× means BNGsim was faster, on every page.
3. Median and range. Over the models of a suite, a comparison is the median of the
   per-model ratios with the lowest and highest in brackets, and how many models it
   covers. The median is taken on a log scale: with an even count, the geometric mean
   of the middle two, so that inverting every ratio inverts the median.
4. Nothing dropped silently. Where the other simulator gave no usable time (too slow,
   a crash, a wrong answer), the count is given beside the ratio. It is not in the
   median, which is the conservative choice for BNGsim.
5. Two costs apart. A repeat run (the model already loaded) and one run from scratch
   (load, compile, first run) are separate tables, never one cell.
6. One number per cell, in units people read (3.14 ms, 23.0 min). The full record of
   every number is in the snapshot pages; the HTML gives details on hover.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from . import attribution, staleness
from . import summary as S

REPEAT, ONCE = "repeat", "once"
ESTIMATED, UNCHECKED = "estimated", "not checked"
MEASURES = {
    REPEAT: ("Repeat runs", "the model already loaded and, where the simulator compiles "
                            "it, compiled"),
    ONCE: ("One run from scratch", "load the model, compile it where the simulator does, "
                                   "and run it once"),
}
CORRECTNESS_PAGE, TIMING_PAGE, STATUS_PAGE = "correctness.md", "timing.md", "status.md"
SWEEPS_PAGE = "sweeps.md"
# The heading of the sweeps on the front page, sweeps.md and the HTML report.
SWEEPS_HEADING = "Sweeps: large collections of models"
GLOSSARY_PAGE, HTML_PAGE = "glossary.md", "results.html"
# Where GitHub Pages serves published/ (the repository's main branch, from its root).
SITE = "https://lanl.github.io/bngsim-benchmarks/published/"
FIGURE_DIR, FOREST = "figures", "speedups.svg"

# The reference simulators as the speed tables' columns, in this order. A reference
# engine is a column by its family (``attribution.family``); PyBioNetFit's legacy
# backend runs BioNetGen's run_network, so fit-net's comparison is in that column.
COLUMNS = {c: S.SIMULATORS[c] for c in ("run_network", "roadrunner", "copasi", "amici",
                                          "nfsim", "bng3", "catalyst", "scipy")}
COLUMN_OF = {"bionetgen": "run_network"}
# Any simulator can be the one compared against (the HTML report's "compare against"):
# BNGsim, or a reference by its column.
BNGSIM = "bngsim"
NAMES = {BNGSIM: "BNGsim", **COLUMNS}
# Configurations beyond an engine's default that a suite adds (AMICI's Newton modes in
# ss-*, Catalyst.jl's FBDF in ode-*), BNGsim's own alternatives (its Newton mode, its simultaneous sensitivity
# corrector, its finite differences) and the building block of a finite difference (a
# plain solve): the snapshot pages report them; the headline compares defaults.
EXTRA_ENGINES = frozenset(attribution.EXTRA_MODES) | {"bngsim_newton", "bngsim_simultaneous",
                                                      "bngsim_ode_central_fd"}
HEADLINE_QUANTITIES = {"sens": ("sensitivities", "llh_gradient")}
# Settings that repeat BNGsim's calculation to give a reference more modes: one is enough.
REPEATED_SETTINGS = {"steady_state": ("amici-direct",)}
# Capabilities whose settings are different calculations, each its own comparison.
SPLIT_SETTINGS = frozenset({"fit", "nf"})

# What each suite compares, in a few words (the full sentence is summary.DESCRIPTIONS).
SHORT = {
    "fit-net": "parameter fitting: PyBioNetFit with BNGsim against PyBioNetFit with "
               "BioNetGen 2",
    "ode-net": "ODE simulation of BioNetGen networks (.net)",
    "ode-sbml": "ODE simulation of SBML models",
    "ode-antimony": "ODE simulation of Antimony models",
    "ssa-net": "exact stochastic simulation (SSA) of .net networks",
    "ssa-sbml": "exact stochastic simulation (SSA) of SBML models",
    "ss-net": "steady states of .net networks",
    "ss-sbml": "steady states of SBML models",
    "psa-net": "partial-scaling stochastic simulation (PSA) of .net networks",
    "sens-net": "forward sensitivities of .net networks",
    "sens-sbml": "forward sensitivities of SBML models",
    "nf-xml-aggregation": "network-free simulation of aggregation models",
    "nf-xml-signaling": "network-free simulation of signaling models",
}
SETTING_WORDS = {
    ("fit", "fixed-points"): "objective at 21 fixed points",
    ("fit", "end-to-end"): "one whole fit",
    ("nf", "nf_exact"): "RuleMonkey in BNGsim",
    ("nf", "nf_reject"): "NFsim built into BNGsim",
}
QUANTITY_WORDS = {"llh_gradient": "gradient of a log-likelihood"}
# BNGsim's side of a comparison, where it is one method of BNGsim's or BNGsim inside
# another program; and a column's name where the program there is not the column's own.
OWN = {("nf", "nf_exact"): "BNGsim (RuleMonkey)", ("nf", "nf_reject"): "BNGsim (NFsim)",
       ("fit", ""): "PyBioNetFit + BNGsim"}
LABELS = {"fit": {"run_network": "PyBioNetFit + BioNetGen 2"}}
FIT_UNITS = {"fixed-points": "per evaluation of the objective", "end-to-end": "per fit"}
# How close to 1× a median must be to read "about the same".
SAME = 1.1

# What a cell says where a simulator has no time to compare: timing.csv's status.
NOT_TIMED = {"timeout": "too slow", "crash": "crash", "n/a": "unsupported",
             "not_applicable": "–", "withheld": "withheld", "pending": "pending"}
# Results that mean the simulator does not apply to the model: no cell, no count.
ABSENT = ("–",)
# A reference's correctness results that say why it has no time (summary.SIM_RESULTS).
FAILURES = ("wrong answer", "did not converge", "crash", "too slow", "unsupported",
            "not judged")


@dataclass
class Time:
    """One simulator's time on one model for one measure. ``state`` is blank where the
    time is usable in a comparison, else why not (``too slow``, ``crash``, ``wrong
    answer``, ``–`` where the simulator does not apply). ``seconds`` may be set with a
    state: a wrong answer's time is shown, marked, but never compared."""
    seconds: float | None = None
    state: str = ""
    detail: str = ""
    trajectories: str = ""
    # How the answer behind the time was checked: "" (its own correctness row),
    # ESTIMATED (a time computed from plain runs, the derivatives checked by the
    # reference's finite-difference row) or UNCHECKED (no correctness row of its own).
    basis: str = ""

    @property
    def usable(self) -> bool:
        return self.seconds is not None and self.seconds > 0 and not self.state


@dataclass
class Line:
    """One model (in one setting, at one PSA level) of a comparison."""
    position: int
    problem: str
    setting: str
    label: str
    link: str | None
    verdict: str
    bngsim: dict[str, Time] = field(default_factory=dict)
    refs: dict[str, dict[str, Time]] = field(default_factory=dict)
    sub: str = ""

    @property
    def name(self) -> str:
        return f"{self.label} ({self.sub})" if self.sub else self.label


@dataclass
class Summary:
    """BNGsim against one reference over a comparison's models, for one measure."""
    ratios: list[float]
    missing: Counter
    names: list[str] = field(default_factory=list)
    # Where BNGsim had no usable time but the reference applied; how the compared
    # times were checked (``Time.basis``), by count.
    bngsim_missing: Counter = field(default_factory=Counter)  # the base's own failures
    bases: Counter = field(default_factory=Counter)
    base: str = BNGSIM  # whose time is the denominator

    @property
    def n(self) -> int:
        return len(self.ratios)

    @property
    def median(self) -> float | None:
        return log_median(self.ratios)

    @property
    def low(self) -> float | None:
        return min(self.ratios) if self.ratios else None

    @property
    def high(self) -> float | None:
        return max(self.ratios) if self.ratios else None

    @property
    def faster(self) -> int:
        return sum(1 for r in self.ratios if r > 1)

    def __bool__(self) -> bool:
        return bool(self.ratios or self.missing or self.bngsim_missing)


@dataclass
class Group:
    """One comparison: one suite (one setting where its settings are different
    calculations), BNGsim against each reference, model by model."""
    key: str
    suite: str
    snapshot: str
    title: str
    what: str
    unit: str
    capability: str
    columns: list[str]
    lines: list[Line]
    measures: list[str]
    notes: list[str] = field(default_factory=list)
    part: str = ""
    own: str = "BNGsim"                                  # BNGsim's side, as its column says
    labels: dict[str, str] = field(default_factory=dict)  # a column's name here, if not its own

    def label(self, who: str) -> str:
        """``who``'s name in this comparison: BNGsim's own method or wrapper where it
        has one (``BNGsim (RuleMonkey)``, ``PyBioNetFit + BNGsim``), else the
        simulator's name."""
        if who == BNGSIM:
            return self.own
        return self.labels.get(who) or NAMES.get(who, who)

    def unit_for(self, measure: str) -> str:
        """What one time of ``measure`` covers: a run, a trajectory, an ensemble."""
        if measure == ONCE:
            sizes = {line.bngsim[ONCE].trajectories for line in self.lines
                     if ONCE in line.bngsim and line.bngsim[ONCE].trajectories}
            if sizes:
                return (f"for one ensemble of {sizes.pop()} trajectories" if len(sizes) == 1
                        else "for one ensemble of trajectories")
            return "for one run" if self.unit == "per run" else self.unit
        return self.unit

    @property
    def participants(self) -> list[str]:
        """BNGsim and every reference of the comparison, each a possible base."""
        return [BNGSIM, *self.columns]

    def time_of(self, line: Line, who: str, measure: str) -> Time | None:
        return line.bngsim.get(measure) if who == BNGSIM else \
            (line.refs.get(who) or {}).get(measure)

    def summary(self, measure: str, column: str, base: str = BNGSIM) -> Summary:
        """``column``'s time over ``base``'s, model by model (BNGsim's by default): only
        where both answers are usable, every other case counted by why."""
        ratios, names, missing, ours, bases = [], [], Counter(), Counter(), Counter()
        for line in self.lines:
            b = self.time_of(line, base, measure)
            o = self.time_of(line, column, measure)
            if b is None or o is None or o.state in ABSENT or b.state in ABSENT:
                continue
            if not b.usable:
                ours[b.state or "not measured"] += 1
                continue
            if measure == ONCE and o.trajectories != b.trajectories:
                missing["ensembles of different sizes"] += 1
                continue
            if o.usable:
                ratios.append(o.seconds / b.seconds)
                names.append(line.name)
                for t in (b, o):
                    if t.basis:
                        bases[t.basis] += 1
            else:
                missing[o.state or "not measured"] += 1
        order = sorted(range(len(ratios)), key=lambda i: ratios[i])
        return Summary([ratios[i] for i in order], missing, [names[i] for i in order],
                       ours, bases, base)

    def bngsim_missing(self, measure: str) -> Counter:
        return Counter(line.bngsim[measure].state or "not measured" for line in self.lines
                       if measure in line.bngsim and not line.bngsim[measure].usable
                       and line.bngsim[measure].state not in ABSENT)


# ---------------------------------------------------------------- numbers as text

def log_median(values: list[float]) -> float | None:
    """The median of positive ratios on a log scale: the middle value, or with an even
    count the geometric mean of the middle two (so the median of 1/x is 1/median)."""
    if not values:
        return None
    s = sorted(values)
    m = len(s) // 2
    return s[m] if len(s) % 2 else math.sqrt(s[m - 1] * s[m])


def percentile(values: list[float], q: float) -> float | None:
    """The ``q`` quantile (0..1) of ``values`` on a log scale, interpolating linearly in
    log between the order statistics."""
    if not values:
        return None
    s = sorted(math.log(v) for v in values)
    pos = q * (len(s) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(s) - 1)
    return math.exp(s[lo] + (s[hi] - s[lo]) * (pos - lo))


def ratio(x: float | None) -> str:
    """A ratio as a table reads it: two significant figures, whole numbers from 10
    (``0.61×``, ``2.4×``, ``212×``)."""
    return "–" if x is None else f"{S._ratio(x)}×"


def _three(v: float) -> str:
    """Three significant figures, trailing zeros kept (3.10, 21.0, 212)."""
    if v >= 100:
        return f"{v:.0f}"
    if v >= 10:
        return f"{v:.1f}"
    return f"{v:.2f}"


UNITS = ((1e-6, "µs", 1e-3), (1e-3, "ms", 1.0), (1.0, "s", 60.0), (60.0, "min", 3600.0),
         (3600.0, "h", math.inf))


def duration(seconds: float | None) -> str:
    """A time in the unit people read it in (µs, ms, s, min, h), to three figures:
    ``3.14 ms``, ``1.12 s``, ``23.0 min``."""
    if seconds is None:
        return "–"
    for scale, unit, top in UNITS:
        if seconds < top or top == math.inf:
            v = float(f"{seconds / scale:.3g}")
            # Rounding can reach the next unit: 0.9996 s is 1.00 s, not 1000 ms.
            if v * scale >= top:
                continue
            return f"{_three(v)} {unit}"
    return f"{seconds:.3g} s"


def direction(median: float | None) -> str:
    """The median in words: ``faster``, ``slower`` or ``about the same``."""
    if median is None:
        return ""
    if median >= SAME:
        return "faster"
    if median <= 1 / SAME:
        return "slower"
    return "about the same"


def missing_text(missing: Counter) -> str:
    """``3 too slow, 1 crash``: why a reference gave no usable time, most first."""
    order = ["too slow", "crash", "did not converge", "wrong answer", "unsupported",
             "declined", "not judged", "withheld", "pending", "not measured",
             "ensembles of different sizes"]
    keys = sorted(missing, key=lambda k: (order.index(k) if k in order else len(order), k))
    return ", ".join(f"{missing[k]} {k}" for k in keys if missing[k])


def notes_of(s: Summary) -> list[str]:
    """What a summary's number does not cover or rests on, in a few words each."""
    out = []
    if s.missing:
        out.append(missing_text(s.missing))
    if s.bngsim_missing:
        out.append(f"{NAMES.get(s.base, s.base)} {missing_text(s.bngsim_missing)}")
    if s.bases.get(UNCHECKED):
        out.append("times not checked for correctness")
    if s.bases.get(ESTIMATED):
        out.append("time estimated from plain runs")
    return out


def cell(s: Summary | None) -> str:
    """A speed table's cell: the median ratio in bold, the range in brackets, and below
    it on how many cases BNGsim was faster, what either simulator failed on, and
    whether a time was not checked or is an estimate."""
    if not s:
        return ""
    lines = []
    if s.n:
        top = f"**{ratio(s.median)}**"
        if s.n > 1:
            top += f" [{ratio(s.low)}, {ratio(s.high)}]"
        lines.append(top)
        lines.append(f"faster on {s.faster} of {s.n}")
    else:
        lines.append("no time to compare")
    lines += notes_of(s)
    return lines[0] + "<br><sub>" + "; ".join(lines[1:]) + "</sub>" if len(lines) > 1 \
        else lines[0]


# ---------------------------------------------------------------- the model

def _family_results(snap: S.Snapshot) -> dict[tuple[int, str], dict[str, str]]:
    """Each job's result for each simulator family (``summary.simulator_results``), the
    worst over a member's jobs in one setting."""
    caps = snap.manifest.get("capabilities") or []
    out: dict[tuple[int, str], dict[str, str]] = {}
    for key, g in S._groups(snap.correctness):
        mine = out.setdefault(key, {})
        for fam, res in S.simulator_results(g, caps, headline=True).items():
            mine[fam] = res if fam not in mine else min((mine[fam], res),
                                                        key=S.SIM_RANK.index)
    return out


def _engine_results(snap: S.Snapshot) -> dict[tuple[int, str], dict[str, str]]:
    """Each job's result for each reference engine by its exact name (PSA's
    ``run_network@nc=10``), where correctness.csv has a row of that name."""
    out: dict[tuple[int, str], dict[str, str]] = {}
    for key, g in S._groups(snap.correctness):
        mine = out.setdefault(key, {})
        for r in g:
            res = S._reference_result(r)
            e = r.get("engine") or ""
            if res and attribution.is_reference(e):
                mine[e] = res if e not in mine else min((mine[e], res), key=S.SIM_RANK.index)
    return out


def _verdicts(snap: S.Snapshot) -> dict[tuple[int, str], str]:
    caps = snap.manifest.get("capabilities") or []
    out: dict[tuple[int, str], str] = {}
    for key, g in S._groups(snap.correctness):
        out[key] = S._worst(out.get(key), S.bngsim_result(g, caps)[0])
    return out


def _detail(row: dict[str, str], shared_key: str | None, shared: float) -> str:
    """The numbers behind a time, for hover text: rounds and interval; the parts of a
    one-shot cost."""
    bits = []
    lo, hi = S._number(row.get("sim_ci_low_seconds")), S._number(row.get("sim_ci_high_seconds"))
    if row.get("rounds"):
        bits.append(f"median of {row['rounds']} timed runs")
    if lo is not None and hi is not None:
        n = S._number(row.get("trajectories"))
        k = n if n else 1.0
        bits.append(f"95% interval {duration(lo / k)}–{duration(hi / k)}")
    presim, stored = S._presim_value(row)
    if presim is not None:
        bits.append(f"load and compile {duration(presim)}"
                    + (" (stored build)" if stored else ""))
    elif S._in_sim(row):
        bits.append("load is in every run")
    first = S._number(row.get("first_solve_seconds"))
    if first is not None:
        bits.append(f"first run {duration(first)}")
    if shared and S._reads_shared_input(row.get("engine") or "", shared_key):
        step = "BNG2.pl network generation" if shared_key == "netgen_seconds" \
            else "BNG2.pl writing the BNG-XML"
        bits.append(f"{step} {duration(shared)}")
    if row.get("trajectories"):
        bits.append(f"{row['trajectories']} trajectories per ensemble")
    return "; ".join(bits)


def _time(row: dict[str, str] | None, measure: str, result: str | None,
          shared_key: str | None, shared: float, capability: str, basis: str = "") -> Time:
    """A simulator's time for a measure from its timing row, and whether it may be
    compared: a wrong answer or a run our harness got wrong may not."""
    if row is None:
        return Time(state="–")
    status = row.get("status") or ""
    if status != "timed":
        # A reference that failed in its correctness job is not timed, and timing.csv
        # calls that a crash whatever it was: its correctness result says what it was
        # (a wrong answer, a solver that did not converge).
        word = NOT_TIMED.get(status, status or "–")
        if word not in ABSENT + ("withheld", "pending") and result in FAILURES:
            word = result
        return Time(state=word)
    if measure == REPEAT or capability == "fit":
        # A fit's time is PyBioNetFit's own: per objective evaluation (repeated), or
        # one whole fit (run once, from a fresh start).
        seconds = S._per_trajectory(row)
    else:
        seconds = S._cold_value(row, shared_key, shared)
    state = ""
    if result == "wrong answer":
        state = "wrong answer"
    elif result == "not judged":
        state = "not judged"
    return Time(seconds, state, _detail(row, shared_key, shared),
                row.get("trajectories") or "", basis)


def _bngsim_engine(engines: set[str]) -> str | None:
    own = sorted((e for e in engines if e.startswith("bngsim") and e not in EXTRA_ENGINES
                  and "@" not in e), key=len)
    return own[0] if own else None


def groups(snap: S.Snapshot, entry: dict[str, Any], labels: dict[str, str]) -> list[Group]:
    """A snapshot's comparisons: one per suite, or per setting or quantity where those
    are different calculations (fit-net's fixed points and whole fits, the network-free
    methods, sens-net's gradient)."""
    caps = snap.manifest.get("capabilities") or []
    capability = caps[0] if caps else ""
    families = _family_results(snap)
    engines_by = _engine_results(snap)
    verdicts = _verdicts(snap)
    by_member = {}
    for (pos, _), v in verdicts.items():
        by_member[pos] = S._worst(by_member.get(pos), v)
    quantities = list(HEADLINE_QUANTITIES.get(capability) or
                      S._quantity_order(snap.timing)[:1])
    repeated = REPEATED_SETTINGS.get(capability, ())
    per_trajectory = any(r.get("trajectories") for r in snap.timing
                         if (r.get("engine") or "").startswith("bngsim"))
    unit = {"fit": "per objective evaluation or fit"}.get(
        capability, "per trajectory" if per_trajectory else "per run")
    out = []
    for q in quantities:
        rows = [r for r in snap.timing if S._quantity(r) == q and r.get("engine")
                and (r.get("setting") or "") not in repeated]
        # A timing job stopped as a whole (fit-net's 4-hour limit) has one row with no
        # engine: an engine with no row of its own there did not finish.
        stopped = {(int(r["position"]), r.get("setting") or "") for r in snap.timing
                   if not r.get("engine") and (r.get("status") or "").upper() == "TIMEOUT"}
        if not rows:
            continue
        jobs: dict[tuple[int, str], list[dict[str, str]]] = {}
        for r in rows:
            jobs.setdefault((int(r["position"]), r.get("setting") or ""), []).append(r)
        # The shared input step is recorded on whichever row of the job has it, which
        # may be a row of another quantity.
        shared_of = {key: S._shared_input_value(g) for key, g in S._groups(snap.timing)}
        base = _bngsim_engine({r["engine"] for r in rows})
        if base is None:
            continue
        settings = list(dict.fromkeys([*(st for (_, st), _ in S._groups(snap.correctness)
                                         if any(k[1] == st for k in jobs)),
                                       *(st for _, st in jobs)]))
        parts = [[s] for s in settings] if capability in SPLIT_SETTINGS else [settings]
        for part in parts:
            lines, columns = [], []
            for key in sorted(k for k in jobs if k[1] in part):
                pos, setting = key
                g = jobs[key]
                by = {r["engine"]: r for r in g}
                shared_key, shared = shared_of.get(key, (None, 0.0))
                problem = g[0]["problem"]
                verdict = verdicts.get(key) or by_member.get(pos) or S.NOT_JUDGED
                levels = sorted({e.split("@", 1)[1] for e in by if "@" in e}, key=S._natural) \
                    if capability == "psa" else [""]
                for level in levels:
                    suffix = f"@{level}" if level else ""
                    mine = by.get(base + suffix)
                    line = Line(pos, problem, setting,
                                labels.get(problem) or problem,
                                _link(snap, problem), verdict,
                                sub=f"N_c = {level.split('=', 1)[-1]}" if level else "")
                    for m in (REPEAT, ONCE):
                        t = _time(mine, m, None, shared_key, shared, capability,
                                  "" if key in verdicts else UNCHECKED)
                        if t.seconds is not None and verdict != S.CORRECT:
                            t.state = {S.WRONG: "wrong answer", S.DECLINES: "declined",
                                       S.PENDING: "pending"}.get(verdict, "not judged")
                        line.bngsim[m] = t
                    for e, r in by.items():
                        if e.startswith("bngsim") or e in EXTRA_ENGINES \
                                or e.split("@", 1)[0] in EXTRA_ENGINES:
                            continue
                        if ("@" in e) != bool(level) or (level and not e.endswith(suffix)):
                            continue
                        col = COLUMN_OF.get(attribution.family(e), attribution.family(e))
                        if col not in COLUMNS:
                            continue
                        own = (engines_by.get(key) or {}).get(e)
                        res = own or (families.get(key) or {}).get(attribution.family(e))
                        basis = "" if own else ESTIMATED if "_central_fd" in e else UNCHECKED
                        line.refs[col] = {m: _time(r, m, res, shared_key, shared, capability,
                                                   basis)
                                          for m in (REPEAT, ONCE)}
                        if col not in columns:
                            columns.append(col)
                    lines.append(line)
            for line in lines:
                if (line.position, line.setting) in stopped:
                    for m in (REPEAT, ONCE):
                        if line.bngsim[m].state in ABSENT:
                            line.bngsim[m] = Time(state="too slow")
                    for col in columns:
                        line.refs.setdefault(col, {m: Time(state="too slow")
                                                   for m in (REPEAT, ONCE)})
            if not lines:
                continue
            # A simulator that applies to none of the models gets no column of dashes
            # (COPASI in sens-sbml).
            columns = [c for c in COLUMNS if c in columns and any(
                (line.refs.get(c) or {}).get(REPEAT, Time(state="–")).state not in ABSENT
                for line in lines)]
            setting_words = SETTING_WORDS.get((capability, part[0])) if len(part) == 1 \
                else None
            what = SHORT.get(snap.suite, snap.suite)
            key = snap.suite
            if q in QUANTITY_WORDS:
                what = f"{QUANTITY_WORDS[q]}, {what.split(' of ', 1)[-1]}" \
                    if " of " in what else QUANTITY_WORDS[q]
                key += f"-{q.replace('_', '-')}"
            if setting_words and capability in SPLIT_SETTINGS:
                what += f" ({setting_words})"
                key += f"-{part[0].replace('_', '-')}"
            measures = [REPEAT, ONCE] if capability != "fit" else \
                [ONCE] if part == ["end-to-end"] else [REPEAT]
            unit_here = FIT_UNITS.get(part[0], unit) if capability == "fit" else unit
            own = OWN.get((capability, part[0]), OWN.get((capability, ""), "BNGsim")) \
                if len(part) == 1 else OWN.get((capability, ""), "BNGsim")
            grp = Group(key, snap.suite, entry.get("snapshot") or "", snap.suite, what,
                        unit_here, capability, columns, lines, measures,
                        part=setting_words or "", own=own,
                        labels=dict(LABELS.get(capability) or {}))
            grp.notes = _notes(snap, grp, rows)
            out.append(grp)
    return out


def _link(snap: S.Snapshot, problem: str) -> str | None:
    for m in snap.manifest.get("members") or []:
        src = m.get("source") or {}
        if m.get("problem") == problem and src.get("repo") and src.get("commit") \
                and src.get("path"):
            return S.model_url(src)
    return None


def _notes(snap: S.Snapshot, grp: Group, rows: list[dict[str, str]]) -> list[str]:
    """What a reader needs to know to read the comparison fairly, in plain words."""
    notes = []
    in_sim = sorted({COLUMNS.get(COLUMN_OF.get(attribution.family(r["engine"]),
                                               attribution.family(r["engine"])), "")
                     for r in rows if S._in_sim(r) and not r["engine"].startswith("bngsim")}
                    - {""})
    if in_sim and grp.capability != "nf":
        notes.append(f"{S._join(in_sim)} cannot keep a model loaded between runs: "
                     f"{'each of its runs' if len(in_sim) == 1 else 'each of their runs'} "
                     "starts the program again or reads the model file again, as its "
                     "users run it, and its repeat-run time includes that.")
    if grp.capability == "nf":
        notes.append("BioNetGen 2 (NFsim) is the standalone NFsim program, run the way its "
                     "users run it: BNG2.pl starts it as a new process for each trajectory, "
                     "so its time includes that start-up. BNGsim's two methods run in the "
                     "same process throughout.")
    if any("_central_fd" in (r.get("engine") or "") for r in rows):
        fd = sorted({COLUMNS.get(attribution.family(r["engine"]), r["engine"])
                     for r in rows if "_central_fd" in r["engine"]
                     and not r["engine"].startswith("bngsim")})
        notes.append(f"{S._join(fd)} {'has' if len(fd) == 1 else 'have'} no forward "
                     "sensitivities of its own here, so its time is that of central "
                     "finite differences: 2N of its plain runs for N parameters, which is "
                     "how its users get the same derivatives.")
    if grp.capability == "fit":
        notes.append("Both columns run PyBioNetFit, the same fitting program: with BNGsim, "
                     "or with BioNetGen (run_network) simulating the model.")
    if grp.key.endswith("llh-gradient"):
        notes.append("AMICI computes the gradient by its adjoint method; BNGsim computes "
                     "it from its forward sensitivities.")
    if grp.capability == "psa":
        notes.append("Each line is one model at one population level N_c, both "
                     "simulators running PSA at that level; a time is compared only "
                     "where the two simulators' answers agreed.")
    if grp.capability == "steady_state":
        notes.append("AMICI is run in its default mode, which integrates to the steady "
                     "state; its Newton-solver modes are on the suite's own page.")
    return notes


def all_groups(entries: list[dict[str, Any]], snaps: dict[Path, S.Snapshot],
               published: Path | None, labels: dict[str, str]) -> list[Group]:
    if published is None:
        return []
    out = []
    for e in entries:
        path = Path(published) / e["snapshot"]
        snap = snaps.get(path) or S.read_snapshot(path)
        out += groups(snap, e, labels)
    return out


# ---------------------------------------------------------------- sweeps

# Each sweep that compares BNGsim with another simulator: its rows' two time columns
# (the other's, BNGsim's), the column of the speed tables, and what it compares.
SWEEP_PAIRS = (
    ("bngsim-run_network", "run_network", "other_solve_s", "bngsim_solve_s", "ODE"),
    ("bngsim-run_network-ssa", "run_network", "other_solve_s", "bngsim_solve_s",
     "exact stochastic simulation"),
    ("bngsim-nfsim", "nfsim", "nfsim_solve_s", "nf_reject_solve_s",
     "network-free: BNGsim (NFsim)"),
    ("rm-nfsim", "nfsim", "nfsim_solve_s", "nf_exact_solve_s",
     "network-free: BNGsim (RuleMonkey)"),
    ("rr-net", "roadrunner", "other_solve_s", "bngsim_solve_s", "ODE"),
    ("rr-sbml", "roadrunner", "other_solve_s", "bngsim_solve_s", "ODE"),
    ("rr-antimony", "roadrunner", "other_solve_s", "bngsim_solve_s", "ODE"),
    ("copasi-sbml", "copasi", "other_solve_s", "bngsim_solve_s", "ODE"),
    ("amici-ode-net", "amici", "other_solve_s", "bngsim_solve_s", "ODE"),
    ("amici-ode-sbml", "amici", "other_solve_s", "bngsim_solve_s", "ODE"),
    ("amici-ode-antimony", "amici", "other_solve_s", "bngsim_solve_s", "ODE"),
    ("amici-sens-net", "amici", "other_solve_s", "bngsim_solve_s", "forward sensitivities"),
    ("amici-sens-sbml", "amici", "other_solve_s", "bngsim_solve_s", "forward sensitivities"),
    ("amici-sens-antimony", "amici", "other_solve_s", "bngsim_solve_s",
     "forward sensitivities"),
    ("bngsim-bng3-net", "bng3", "other_solve_s", "bngsim_solve_s", "ODE"),
    ("bngsim-bng3-sbml", "bng3", "other_solve_s", "bngsim_solve_s", "ODE"),
    ("scipy-net", "scipy", "other_solve_s", "bngsim_solve_s",
     "ODE, SciPy's equations in NumPy"),
    ("scipy-bngsim-rhs-net", "scipy", "other_solve_s", "bngsim_solve_s",
     "ODE, both on BNGsim's equations"),
    ("scipy-scan-net", "scipy", "other_solve_s", "bngsim_solve_s",
     "ODE, new parameters every solve, SciPy's equations in NumPy"),
    ("scipy-bngsim-rhs-scan-net", "scipy", "other_solve_s", "bngsim_solve_s",
     "ODE, new parameters every solve, both on BNGsim's equations"),
)
CORPORA = {"biomodels": "BioModels (SBML)", "bngl-ode": "BNGL models (.net)",
           "bngl-ssa": "BNGL models (.net)", "bngl-nf": "BNGL models (BNG-XML)",
           "ssys": "Antimony models"}
# Why a sweep's model is not compared, by its outcome (docs/sweeps.md): BNGsim's own
# failures first, which a reader must see beside a median that leaves them out.
SWEEP_EXCLUDED = {"TIMEOUT": "BNGsim too slow", "EXCEPTION": "BNGsim error",
                  "UNSUPPORTED": "BNGsim declined", "DIFF": "disagreed",
                  "REFERENCE_FAILED": "other simulator failed",
                  "BAD_TEST": "could not be prepared", "NOT_APPLICABLE": "does not apply"}
# A reference that produced no result inside the budget our harness gave it got nothing
# wrong, so the row says that rather than counting it as the engine failing: the row's
# own ``reference_result`` (sweep_report) is what tells them apart (#280).
SWEEP_TOO_SLOW = "other simulator too slow"
# And one that said it cannot run the model faithfully, or our code for running it
# cannot (an UNSUPPORTED error): it declined, as a suite's reference row says.
SWEEP_DECLINED = "other simulator declined"
# A row published before that column existed (the bngsim 0.21.0 sweeps ran at a commit
# without it) still carries the evidence: its ``finding`` is ``REFERENCE_FAILED
# (amici: TIMEOUT: no result within ...)``, the error of the engines it names, as the
# record holds it (sweep_report._finding). It is read only where the one engine named
# is the sweep's other one, so the error is the one ``reference_result`` would have
# judged; anything else keeps "other simulator failed".
_FINDING_ERROR = re.compile(r"\AREFERENCE_FAILED \((?P<names>[^:()]+): (?P<error>.*)\)\Z",
                            re.S)


def _result_from_finding(finding: str, pair: str) -> str | None:
    """``reference_result``'s "too slow" or "declined" from an older row's finding, or
    None."""
    from .capabilities._common import budget_expired, declined

    m = _FINDING_ERROR.match(finding)
    if not m or [n.strip() for n in m["names"].split(",")] != [pair]:
        return None
    return ("too slow" if budget_expired(m["error"]) else
            "declined" if declined(m["error"]) else None)


def sweep_excluded_label(row: dict, pair: str | None = None) -> str:
    """Why a sweep row is not in the comparison, in the words its column uses. ``pair``
    is the sweep's other engine, for a row older than its ``reference_result``."""
    outcome = row.get("outcome") or ""
    if outcome == "REFERENCE_FAILED":
        result = row.get("reference_result")
        if result is None and pair:
            result = _result_from_finding(row.get("finding") or "", pair)
        if result == "too slow":
            return SWEEP_TOO_SLOW
        if result == "declined":
            return SWEEP_DECLINED
    return SWEEP_EXCLUDED.get(outcome, outcome.lower() or "no outcome")
# Sweeps whose other simulator is started as a new process for every run.
FRESH_PROCESS = frozenset({"bngsim-run_network", "bngsim-run_network-ssa", "bngsim-nfsim",
                           "rm-nfsim"})


@dataclass
class SweepComparison:
    sweep: str
    snapshot: str
    column: str
    what: str
    corpus: str
    models: int
    ratios: list[float]
    points: list[tuple[str, float, float]]
    excluded: Counter = field(default_factory=Counter)

    @property
    def n(self) -> int:
        return len(self.ratios)

    @property
    def excluded_text(self) -> str:
        """``18 BNGsim too slow, 1 BNGsim error``: the models left out and why, in
        SWEEP_EXCLUDED's order."""
        order = [*SWEEP_EXCLUDED.values(), SWEEP_TOO_SLOW, SWEEP_DECLINED, "not timed"]
        keys = sorted(self.excluded, key=lambda k: (order.index(k) if k in order
                                                    else len(order), k))
        return ", ".join(f"{self.excluded[k]} {k}" for k in keys) or "none"

    @property
    def median(self) -> float | None:
        return log_median(self.ratios)

    @property
    def p10(self) -> float | None:
        return percentile(self.ratios, 0.1)

    @property
    def p90(self) -> float | None:
        return percentile(self.ratios, 0.9)

    @property
    def faster(self) -> int:
        return sum(1 for r in self.ratios if r > 1)

    def against(self, base: str) -> SweepComparison | None:
        """The same comparison over ``base``'s times: itself for BNGsim, inverted (BNGsim's
        time over the other's) for its other simulator, None for any third."""
        if base == BNGSIM:
            return self
        if base != self.column:
            return None
        return SweepComparison(self.sweep, self.snapshot, BNGSIM, self.what, self.corpus,
                               self.models, [1 / r for r in self.ratios],
                               [(m, y, x) for m, x, y in self.points], self.excluded)


def sweep_comparisons(sweeps: list[dict[str, Any]],
                      published: Path | None) -> list[SweepComparison]:
    """BNGsim against another simulator on every model of a sweep that agreed and was
    timed (the points of its figure), in SWEEP_PAIRS' order."""
    if published is None:
        return []
    from .sweeps import SWEEPS

    by = {e["sweep"]: e for e in sweeps}
    out = []
    for sweep, column, xkey, ykey, what in SWEEP_PAIRS:
        e = by.get(sweep)
        if e is None or not e.get("snapshot"):
            continue
        rows = S._read_csv(Path(published) / e["snapshot"] / "rows.csv")
        points, excluded = [], Counter()
        for row in rows:
            outcome = row.get("outcome") or ""
            if outcome != "PASS":
                excluded[sweep_excluded_label(
                    row, SWEEPS[sweep].pair if sweep in SWEEPS else None)] += 1
                continue
            x, y = S._number(row.get(xkey)), S._number(row.get(ykey))
            if row.get("timing") == "PASS" and x and y and x > 0 and y > 0 \
                    and math.isfinite(x) and math.isfinite(y):
                points.append((row.get("model") or "", x, y))
            else:
                excluded["not timed"] += 1
        if not points:
            continue
        corpus = (e.get("corpus") or {})
        out.append(SweepComparison(sweep, e["snapshot"], column, what,
                                   CORPORA.get(corpus.get("name"), corpus.get("name") or ""),
                                   corpus.get("n_models") or e.get("rows") or len(rows),
                                   [x / y for _, x, y in points], points, excluded))
    return out


# ---------------------------------------------------------------- pages

def _anchor(text: str) -> str:
    """GitHub's anchor for a heading."""
    out = "".join(c for c in text.lower() if c.isalnum() or c in " -_")
    return out.replace(" ", "-")


def _group_link(g: Group, page: str = TIMING_PAGE) -> str:
    return f"[{g.title}]({page}#{_anchor(_group_heading(g))})"


def _group_heading(g: Group) -> str:
    return f"{g.title}: {g.what}"


def how_to_read(base: str = BNGSIM) -> str:
    """How to read a speed table whose ratios are over ``base``'s times."""
    b = NAMES.get(base, base)
    return (
        f"Each number is how many times faster {b} was than the simulator in that column: "
        f"the other simulator's time divided by {b}'s, on the same model. **Above 1× means "
        f"{b} was faster; below 1× means it was slower.** A cell gives the median over the "
        "suite's cases (a case is one model, or one model in one setting or at one PSA "
        "level), the lowest and highest ratios in brackets, and in how many cases "
        f"{b} was faster. Only cases where both simulators gave a correct answer are "
        "compared. Where either one gave no usable answer (too slow, a crash, a wrong "
        "answer), the count is given after the semicolon, and those cases are not in the "
        "median. A cell also says where a time could not be checked for correctness (a "
        "whole fit, an adjoint gradient) or is an estimate (finite differences, from the "
        "simulator's plain runs).")


HOW_TO_READ = how_to_read()

# What each name on the pages is, and how its times are taken (the timing rows' role:
# tests/test_present.py checks these against timing.csv). By name: (the family whose
# version it has, what it is, how it is timed).
IN_PROCESS = "in the same process, the model kept loaded between runs"
KEY = {
    "BNGsim": (BNGSIM, "the simulator these benchmarks test (bngsim on PyPI)", IN_PROCESS),
    "BNGsim (RuleMonkey)": (BNGSIM, "BNGsim's network-free method nf_exact: the RuleMonkey "
                                    "algorithm, built into BNGsim", IN_PROCESS),
    "BNGsim (NFsim)": (BNGSIM, "BNGsim's network-free method nf_reject: NFsim's code, "
                               "built into BNGsim", IN_PROCESS),
    "BioNetGen 2 (run_network)": ("run_network", "the network simulator (ODE, SSA and PSA) "
                                                 "of the BioNetGen 2 distribution",
                                  "started as a new process for every run (it cannot "
                                  "keep a model loaded)"),
    "BioNetGen 2 (NFsim)": ("nfsim", "the standalone NFsim program of the BioNetGen 2 "
                                     "distribution",
                            "started by BNG2.pl as a new process for every trajectory"),
    "BioNetGen 3": ("bng3", "BioNetGen 3 (the bionetgen 3 package) with its own ODE solver "
                            "(CVODE), on the same .net file",
                    "in the same process, reading the .net file again for every run"),
    "Catalyst.jl": ("catalyst", "Julia's reaction-network simulator (ODE, SSA), with the "
                                "solver Julia picks by itself",
                    "in a Julia process of its own, the model kept loaded between runs"),
    "libRoadRunner": ("roadrunner", "an SBML simulator (ODE, SSA, steady state)", IN_PROCESS),
    "COPASI": ("copasi", "an SBML simulator (ODE, SSA, steady state), run through BASICO",
               IN_PROCESS),
    "AMICI": ("amici", "an SBML simulator that compiles each model to C++ (ODE, "
                       "sensitivities, steady state)", IN_PROCESS),
    "SciPy": ("scipy", "Python's general ODE solvers (LSODA), which read no model: given "
                       "each network's equations in NumPy, or BNGsim's own", IN_PROCESS),
    "PyBioNetFit + BNGsim": (BNGSIM, "the PyBioNetFit fitting program, with BNGsim "
                                     "simulating the model", "PyBioNetFit's own runs"),
    "PyBioNetFit + BioNetGen 2": ("bionetgen", "the PyBioNetFit fitting program, with "
                                               "BioNetGen 2 (run_network) simulating the model",
                                  "PyBioNetFit's own runs"),
}
NOT_RUN = ("Not run in these benchmarks: BioNetGen 3's stochastic methods (SSA, PSA) and "
           "NFsim run from BioNetGen 3.")


def key_rows(idx: dict[str, Any], groups_: list[Group]) -> list[list[str]]:
    """The key's rows: every name the pages use, its version, what it is, how it is
    timed."""
    versions = {s["simulator"]: ", ".join(s.get("versions") or []) or "–"
                for s in idx.get("simulators") or []}
    shown = {"BNGsim", *(S.SIMULATORS.get(s["simulator"], "") for s in
                         idx.get("simulators") or [])}
    for g in groups_:
        shown |= {g.label(w) for w in g.participants}
    rows = []
    for name, (family, what, how) in KEY.items():
        if name in shown:
            rows.append([name, versions.get(family, "–"), what, how])
    return rows


def key_table(idx: dict[str, Any], groups_: list[Group]) -> list[str]:
    rows = key_rows(idx, groups_)
    if not rows:
        return []
    return [*S._table(["name on these pages", "version", "what it is", "how it is timed"],
                      "llll", rows), "", NOT_RUN]


def tally_sentence(groups_: list[Group], measure: str, *, limit: int = 8,
                   base: str = BNGSIM) -> str:
    """How the comparisons of one cost came out, counted by their medians, with every
    one where ``base`` was slower named (up to ``limit`` of them): so that no reader has
    to find the unfavorable cells, and no reader takes one cell for the whole."""
    words: dict[str, list[str]] = {"faster": [], "about the same": [], "slower": []}
    for g in groups_:
        if measure not in g.measures or base not in g.participants:
            continue
        for c in g.participants:
            if c == base:
                continue
            s = g.summary(measure, c, base)
            if s.n:
                words[direction(s.median)].append(f"{g.title}{_qualifier(g)} against "
                                                  f"{g.label(c)}")
    n = sum(len(v) for v in words.values())
    if not n:
        return ""
    text = (f"Of these {n} comparisons, {NAMES[base]}'s median was faster in "
            f"{len(words['faster'])}, about the same (within 10%) in "
            f"{len(words['about the same'])} and slower in {len(words['slower'])}")
    slower = words["slower"]
    if slower and len(slower) <= limit:
        text += f": {S._join(slower)}"
    return text + "."


def speed_table(groups_: list[Group], measure: str, *, page: str = TIMING_PAGE) -> list[str]:
    """One row per comparison, one column per reference simulator, a summary per cell."""
    rows_of = [g for g in groups_ if measure in g.measures
               and any(g.summary(measure, c) for c in g.columns)]
    if not rows_of:
        return []
    columns = [c for c in COLUMNS if any(c in g.columns and g.summary(measure, c)
                                         for g in rows_of)]
    rows = []
    for g in rows_of:
        rows.append([f"{_group_link(g, page)}<br><sub>{g.what}</sub>",
                     *(cell(g.summary(measure, c)) if c in g.columns else "" for c in columns)])
    return S._table(["suite", *(COLUMNS[c] for c in columns)], "l" + "c" * len(columns), rows)


def share(k: int, n: int) -> str:
    """``559 of 560 (99.8%)``: a share that is not all is never rounded up to 100%."""
    pct = 100 * k / n if n else 0.0
    # Rounded down where it is not all, so that it never reads as all.
    text = "100%" if k == n else f"{math.floor(pct * 10) / 10:.1f}%" if pct >= 99 \
        else f"{pct:.0f}%"
    return f"{k} of {n} ({text})"


def sweep_table(comps: list[SweepComparison], *, link_base: str = "") -> list[str]:
    if not comps:
        return []
    rows = []
    for c in comps:
        rows.append([f"[{c.sweep}]({link_base}{c.snapshot}/summary.md)",
                     f"{COLUMNS[c.column]}<br><sub>{c.what}</sub>",
                     f"{c.n} of {c.models}<br><sub>{c.corpus}</sub>",
                     f"**{ratio(c.median)}** [{ratio(c.p10)}, {ratio(c.p90)}]",
                     share(c.faster, c.n), c.excluded_text])
    return S._table(["sweep", "compared with", "models compared",
                     "BNGsim speedup: median [10th, 90th percentile]", "BNGsim faster on",
                     "not compared, and why"], "llrcrl", rows)


def figure_sweeps(name: str, entries: list[dict[str, Any]]) -> list[str]:
    """The sweeps a sweep figure plots (``entries`` of index.json's ``sweeps``), in the
    order of its panels (``plots.PANELS``), any other by name after them."""
    from . import plots

    order = {s: i for i, s in enumerate(plots.PANELS.get(name, ()))}
    return sorted((e["sweep"] for e in entries if e.get("figure") == name),
                  key=lambda s: (order.get(s, len(order)), s))


def sweeps_pointer(comps: list[SweepComparison], anchor: str) -> str:
    """The line near the top of the front page (and the HTML report) that says the sweeps
    are there and where: ``anchor`` is their section on the same page. With sweeps but
    none compared with another simulator (``comps`` empty), only where sweeps.md is."""
    if not comps:
        return (f"**Large collections of models:** [{SWEEPS_PAGE}]({SWEEPS_PAGE}) has the "
                "sweeps, each with its figure and data.")
    biggest = max(comps, key=lambda c: c.models)
    return (f"**Large collections of models:** {len(comps)} sweep"
            f"{'s run' if len(comps) != 1 else ' runs'} BNGsim and one other simulator on "
            f"every model of a large collection, such as {biggest.corpus}, "
            f"{biggest.models} models: [their speedups and figures]({anchor}). "
            f"[{SWEEPS_PAGE}]({SWEEPS_PAGE}) has every sweep, with its data.")


def status_sentence(idx: dict[str, Any], version: str | None) -> str:
    """The front page's status: which release, what is newer, where the details are."""
    rel = idx.get("bngsim_release") or {}
    shown = [e for e in idx.get("suites") or [] if e.get("shown")]
    stale = [e for e in idx.get("suites") or [] if e.get("status") == staleness.OUT_OF_DATE]
    dates = sorted(str(e.get("published") or "")[:10] for e in shown if e.get("published"))
    when = (f", published {dates[0]}" if dates and dates[0] == dates[-1] else
            f", published {dates[0]} to {dates[-1]}" if dates else "")
    text = f"These are the results for bngsim {version}{when}." if version else \
        "No results are published yet."
    newest = rel.get("version")
    if version and newest and newest != version and \
            (staleness.release_key(newest) or ()) > (staleness.release_key(version) or ()):
        text += (f" bngsim {newest} is on PyPI (checked {rel.get('checked')}); its "
                 "results will replace these when they are published.")
    elif version and newest == version:
        text += f" This is the newest release on PyPI (checked {rel.get('checked')})."
    if stale:
        n = len(stale)
        text += (f" {n} suite{'s are' if n != 1 else ' is'} out of date: something "
                 f"{'they depend' if n != 1 else 'it depends'} on has changed since "
                 f"{'they were' if n != 1 else 'it was'} run, such as a newer version of "
                 f"a simulator; [{STATUS_PAGE}]({STATUS_PAGE}) says what for each.")
    else:
        text += f" Every suite is up to date ([{STATUS_PAGE}]({STATUS_PAGE}))."
    return text


def _correctness_lead(entries: list[dict[str, Any]]) -> str:
    total: Counter = Counter()
    n_members = 0
    for e in entries:
        total.update(e.get("bngsim_result") or {})
        n_members += e.get("members") or 0
    jobs = total["jobs"]
    text = (f"BNGsim gave a correct answer in **{total[S.CORRECT]} of {jobs} tests** "
            f"({n_members} models in {len(entries)} suites)")
    extra = [f"{total[k]} {w}" for k, w in ((S.WRONG, "wrong"), (S.DECLINES, "declined"),
                                            ("not_judged", "not judged"),
                                            (S.PENDING, "pending")) if total[k]]
    return text + (f"; {', '.join(extra)}." if extra else ", and was wrong in none.")


JUDGING = (
    "How an answer is judged: a test runs one model with BNGsim and with every other "
    "simulator that can run it, and compares the answers. A simulator's answer is "
    "correct when it agrees with the others. When one simulator disagrees with two that "
    "agree, the one that disagrees is wrong. When BNGsim and one other simulator "
    "disagree and no third simulator settles it, the test counts against BNGsim, unless "
    "a review traced the disagreement to the other simulator ([attributions.yaml]"
    "(attributions.yaml)).")


def _simulator_rows(simulators: list[dict[str, Any]]) -> list[list[str]]:
    rows = []
    for s in simulators:
        failed = sum(s.get(k, 0) for k in ("did not converge", "crash", "too slow"))
        name = f"**{s['name']}**" if s["simulator"] == "bngsim" else s["name"]
        rows.append([name, ", ".join(s.get("versions") or []) or "–", str(s["jobs"]),
                     str(s.get("correct", 0)), str(s.get("wrong answer", 0)), str(failed),
                     str(s.get("unsupported", 0))])
    return rows


SIMULATOR_HEADER = ["simulator", "version", "tests it ran in", "correct", "wrong answer",
                    "failed to finish", "unsupported"]


# What a sweep is and how its row reads (README.md, sweeps.md, results.html).
SWEEPS_LEAD = ("A sweep runs BNGsim and one other simulator on every model of a large "
               "collection, such as BioModels. With hundreds of models, the brackets give "
               "the 10th and 90th percentiles of the ratios instead of the lowest and "
               "highest: 80% of the models lie between them. A model is compared only where "
               "both simulators finished and agreed; the last column says how many were "
               "not, and why, BNGsim's own failures first.")
SWEEP_FIGURES_LEAD = ("In each timing figure, a point is one model on which the two "
                      "answers agreed, and the axes are logarithmic.")
# Said under it where a figure has a simulator started as a new process for every run.
START_UP = ("Where an axis label says start-up included, the simulator was started as a "
            "new process for each run, and its time includes that start-up.")


def landing(idx: dict[str, Any], groups_: list[Group], sweeps: list[SweepComparison],
            version: str | None,
            hidden: list[str], has_figure: bool, showcases_lines: list[str] = (),
            sweep_figures: list[str] = (), sweeps_page: bool = False) -> str:
    """The front page: every number on it paired with BNGsim's. ``sweep_figures`` are
    the lines that show the figures of the sweeps compared (``summary``), put under
    their table in a section of its own, so that a reader finds them without looking;
    ``sweeps_page`` says there are sweeps at all, so that sweeps.md is linked."""
    shown_release = idx.get("shown_release") or {}
    suites = [e for e in idx.get("suites") or [] if e.get("shown")]
    builds = ", ".join(f"`{b}`" for b in shown_release.get("builds") or [])
    nodes = "; ".join(n.replace(" | ", ", ") for n in shown_release.get("node_types") or [])
    lines = ["# BNGsim benchmark results", ""]
    if version:
        lines += [f"Results for **bngsim {version}**" + (f" (build {builds})" if builds else "")
                  + ", compared with the other simulators that can run the same models: "
                  "BioNetGen (run_network, NFsim and BioNetGen 3), libRoadRunner, COPASI "
                  "and AMICI."
                  + (f" Every time was measured on the same type of computer: {nodes}."
                     if nodes else "")
                  + (f" We have not yet run {S._join(hidden)} with bngsim {version}, so "
                     f"{'its results are' if len(hidden) == 1 else 'their results are'} "
                     "not shown." if hidden else ""), ""]
    else:
        lines += ["No results are published yet.", ""]
    for v, why in sorted((idx.get("provisional_releases") or {}).items()):
        if v == version:
            lines += [f"The results for bngsim {v} are provisional: {why.rstrip('.')} "
                      f"([{staleness.PROVISIONAL_FILE}]({staleness.PROVISIONAL_FILE})).", ""]
    lines += [f"**Easier to read:** [the same results as one web page]({SITE}{HTML_PAGE}), "
              "with tables you can sort and details when you point at a number. The page is "
              f"the file [{HTML_PAGE}]({HTML_PAGE}): downloaded, it works without a network "
              "connection.", "",
              *([sweeps_pointer(sweeps, f"#{_anchor(SWEEPS_HEADING)}"), ""]
                if sweeps or sweeps_page else []),
              "More: " + " · ".join(f"[{t}]({p})" for t, p in (
                  ("Correctness, model by model", CORRECTNESS_PAGE),
                  ("Times, model by model", TIMING_PAGE),
                  *([("Every sweep", SWEEPS_PAGE)] if sweeps or sweeps_page else []),
                  (S.REFERENCE_SECTION, S.REFERENCE_FAILURES),
                  ("Status", STATUS_PAGE), ("Glossary", GLOSSARY_PAGE),
                  ("All results as JSON", S.INDEX_JSON))), ""]
    key = key_table(idx, groups_)
    if key:
        lines += ["## The simulators", "", "BioNetGen comes in several programs, and BNGsim "
                  "has two network-free methods, so every page names each one the same "
                  "way:", "", *key, ""]
    if suites:
        lines += ["## Correctness", "", _correctness_lead(suites), "", JUDGING, "",
                  *S._table(SIMULATOR_HEADER, "llrrrrr",
                            _simulator_rows(idx.get("simulators") or [])),
                  "", "A simulator is run only in the tests it applies to: an SBML simulator "
                  "is not run on a BioNetGen XML file, for example. Failed to finish counts "
                  "a crash, a solver that reported it could not converge, and a run that "
                  "exceeded its time limit. Unsupported means the simulator, or our code "
                  "for running it, cannot run that model faithfully. "
                  f"[{CORRECTNESS_PAGE}]({CORRECTNESS_PAGE}) gives every model's result.", ""]
    if groups_:
        lines += ["## Speed", "", HOW_TO_READ, ""]
        if has_figure:
            lines += [f"![BNGsim's speedup over each simulator, model by model]"
                      f"({FIGURE_DIR}/{FOREST})", "",
                      "Each dot is one case (a model, or a model in one setting); the "
                      "diamond is the median; dots to the right of the 1× line are cases "
                      "where BNGsim was faster.", ""]
        for m in (REPEAT, ONCE):
            table = speed_table(groups_, m)
            if not table:
                continue
            title, meaning = MEASURES[m]
            lines += [f"### {title}", "", (f"The time to {meaning}." if m == ONCE else
                      f"The time of one run with {meaning}: what a fit or a parameter scan "
                      "repeats. Each time is the median of repeated runs after one run that "
                      "is not timed.") + " " + tally_sentence(groups_, m), "", *table, ""]
            if any(g.capability == "fit" and m in g.measures for g in groups_):
                lines += [("The fit-net row times PyBioNetFit, a fitting program, running "
                           "with each simulator: one evaluation of the objective function, "
                           "repeated." if m == REPEAT else
                           "The fit-net row times one whole fit with PyBioNetFit, run once "
                           "from a fresh start with each simulator."), ""]
            if m == ONCE:
                lines += ["BNGsim compiles each ODE model to machine code before its first "
                          "run. On a small model, run once, that costs more than it saves, "
                          "and a simulator that does not compile can finish first; the "
                          "compiled code pays off when the model is run again.", ""]
        compared = {g.suite for g in groups_}
        none = [e["suite"] for e in suites if e["suite"] not in compared]
        if none:
            lines += [f"No speed comparison for {S._join(none)}: "
                      f"{'it has' if len(none) == 1 else 'they have'} no BNGsim time to "
                      "compare with.", ""]
        lines += ["The notes under each suite's tables on "
                  f"[{TIMING_PAGE}]({TIMING_PAGE}) say how each simulator is run, for "
                  "example which ones start a new process for every run.", ""]
    if sweeps:
        lines += [f"## {SWEEPS_HEADING}", "", SWEEPS_LEAD + " Sweeps are not counted in "
                  "the correctness totals above.", "", *sweep_table(sweeps), ""]
        lines += [*sweep_figures]
        lines += [f"[{SWEEPS_PAGE}]({SWEEPS_PAGE}) has every sweep, each with its figure, "
                  "how many of its models agreed, and its data.", ""]
    lines += [*showcases_lines[1:], *([""] if showcases_lines else []),
              "## Status", "", status_sentence(idx, version), "",
              "This page and the others in this directory are generated by `bench publish "
              "--index` from the published results, so they should not be edited by hand. "
              f"[docs/published_format.md](../{S.FORMAT_DOC}) describes the files."]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- timing.md

def _detail_table(g: Group, measure: str) -> list[str]:
    """One comparison's times, model by model: one number per cell, the fastest in
    bold, a wrong answer marked; BNGsim's speedup over each column at the foot."""
    header = ["model", g.label(BNGSIM), *(g.label(c) for c in g.columns)]
    rows = []
    for line in g.lines:
        times = [line.bngsim.get(measure) or Time(state="–"),
                 *((line.refs.get(c) or {}).get(measure) or Time(state="–")
                   for c in g.columns)]
        best = min((t.seconds for t in times if t.usable), default=None)
        cells = []
        for t in times:
            if t.seconds is not None and t.state in ("", "wrong answer", "not judged"):
                text = duration(t.seconds)
                if t.usable and t.seconds == best and sum(x.usable for x in times) > 1:
                    text = f"**{text}**"
                if t.state == "wrong answer":
                    text += " ✗"
                elif t.state == "not judged":
                    text += " (not judged)"
            elif t.seconds is None and not t.state:
                text = "not measured"
            else:
                text = t.state
            cells.append(text)
        name = f"[{line.label}]({line.link})" if line.link else line.label
        rows.append([name + (f", {line.sub}" if line.sub else ""), *cells])
    foot = ["**BNGsim speedup**", "", *(cell(g.summary(measure, c)) for c in g.columns)]
    return S._table(header, "l" + "r" * (len(header) - 1), rows + [foot])


def _bngsim_problem_note(g: Group) -> list[str]:
    out = []
    for m in g.measures:
        miss = g.bngsim_missing(m)
        if miss:
            out.append(f"{MEASURES[m][0]}: BNGsim has no usable time on {sum(miss.values())} "
                       f"of these lines ({missing_text(miss)}); they are not compared.")
    return out


def _qualifier(g: Group) -> str:
    """`` (one whole fit)``: what tells a suite's comparisons apart, for a contents line."""
    return f" ({g.part})" if g.part else \
        (" (gradient)" if g.key.endswith("llh-gradient") else "")


def timing_page(groups_: list[Group], version: str | None, sweeps_lines: list[str],
                sharding_lines: list[str]) -> str:
    lines = ["# Times, model by model", "",
             f"Every suite's times for bngsim {version}, one number per cell, the fastest "
             "in each row in bold. [README.md](README.md) summarizes them, and each suite's "
             "own page (linked under its heading) has the full record: every engine's "
             "load, compile and first run, the number of timed runs and the confidence "
             "interval of each median.", "",
             "How to read the speedup at the foot of each table: " + HOW_TO_READ[0].lower()
             + HOW_TO_READ[1:], "",
             "A cell without a time says why: too slow (the simulator did not finish within "
             "its time limit), crash, did not converge, unsupported (the simulator, or our "
             "code for running it, cannot run the model faithfully), withheld (BNGsim's "
             "answer had not passed its check when the timing ran), or – (the simulator "
             "does not apply to the model). A ✗ marks the time of a wrong answer, which is "
             "never compared.", ""]
    if groups_:
        lines += ["Contents: " + " · ".join(
                      f"[{g.title}{_qualifier(g)}](#{_anchor(_group_heading(g))})"
                      for g in groups_)
                  + (f" · [Sweeps]({SWEEPS_PAGE})" if sweeps_lines else "")
                  + (" · [Parameter sharding](#parameter-sharding)" if sharding_lines else ""),
                  "", "## Suites"]
    for g in groups_:
        lines += ["", f"### {_group_heading(g)}", "",
                  f"{S.DESCRIPTIONS.get(g.suite, '')} Full record: "
                  f"[{g.snapshot.split('/', 1)[-1]}]({g.snapshot}/{S.README}).", ""]
        for m in g.measures:
            title, meaning = MEASURES[m]
            table = _detail_table(g, m)
            if g.capability == "fit":
                lines += [f"**Time** {g.unit_for(m)}:", "", *table, ""]
            elif m == REPEAT:
                lines += [f"**{title}** ({meaning}), {g.unit_for(m)}:", "", *table, ""]
            else:
                lines += ["<details>",
                          f"<summary>{title} ({meaning}), {g.unit_for(m)}</summary>", "",
                          *table, "", "</details>", ""]
        lines += [*(x for n in g.notes + _bngsim_problem_note(g) for x in (n, ""))]
    lines += sweeps_lines + sharding_lines
    return "\n".join(lines).rstrip("\n") + "\n"


# ---------------------------------------------------------------- correctness.md

RESULT_CELLS = {"correct": "✓", "wrong answer": "wrong answer", "did not converge":
                "did not converge", "crash": "crash", "too slow": "too slow",
                "unsupported": "unsupported", "not judged": "not judged"}
BNGSIM_CELLS = {S.CORRECT: "✓", S.WRONG: "wrong", S.DECLINES: "declines",
                S.NOT_JUDGED: "not judged", S.PENDING: "pending"}


def correctness_table(snap: S.Snapshot, labels: dict[str, str]) -> list[str]:
    """Per model (and setting), BNGsim's result and each simulator's, in words."""
    caps = snap.manifest.get("capabilities") or []
    order: list[tuple[int, str]] = []
    verdict: dict[tuple[int, str], str] = {}
    results: dict[tuple[int, str], dict[str, str]] = {}
    problem_of: dict[int, str] = {}
    for key, g in S._groups(snap.correctness):
        if key not in verdict:
            order.append(key)
        problem_of[key[0]] = g[0]["problem"]
        verdict[key] = S._worst(verdict.get(key), S.bngsim_result(g, caps)[0])
        mine = results.setdefault(key, {})
        for fam, res in S.simulator_results(g, caps, headline=True).items():
            if fam == "bngsim":
                continue
            mine[fam] = res if fam not in mine else min((mine[fam], res), key=S.SIM_RANK.index)
    fams = [f for f in S.SIMULATOR_ORDER if any(f in r for r in results.values())]
    fams += sorted({f for r in results.values() for f in r} - set(fams))
    multi = len({s for _, s in order}) > 1
    rows, last = [], None
    for pos, setting in order:
        problem = problem_of[pos]
        label = labels.get(problem) or problem
        link = _link(snap, problem)
        name = "" if pos == last else (f"[{label}]({link})" if link else label)
        res = results.get((pos, setting)) or {}
        rows.append([name, *([setting] if multi else []),
                     BNGSIM_CELLS.get(verdict[(pos, setting)], "–"),
                     *(RESULT_CELLS.get(res.get(f), "–") if f in res else "–" for f in fams)])
        last = pos
    header = ["model", *(["setting"] if multi else []), "BNGsim",
              *(S.SIMULATORS.get(f, f) for f in fams)]
    return S._table(header, "l" + ("l" if multi else "") + "c" * (1 + len(fams)), rows)


def _fit_objective_table(snap: S.Snapshot, labels: dict[str, str]) -> list[str]:
    objectives = S._fit_objectives(snap)
    if not objectives:
        return []
    rows = []
    for problem in dict.fromkeys(p for p, _, _ in objectives):
        rows.append([labels.get(problem) or problem,
                     *(S._objective(objectives.get((problem, "end-to-end", e)))
                       for e in ("bngsim", "bionetgen"))])
    return ["", "The best objective value each whole fit found, with the same number of "
            "iterations (lower is better).", "",
            *S._table(["model", "PyBioNetFit with BNGsim", "PyBioNetFit with BioNetGen"],
                      "lrr", rows)]


def correctness_page(idx: dict[str, Any], published: Path | None,
                     snaps: dict[Path, S.Snapshot], version: str | None,
                     standards_lines: list[str]) -> str:
    suites = [e for e in idx.get("suites") or [] if e.get("shown")]
    labels = idx.get("labels") or {}
    lines = ["# Correctness, model by model", ""]
    if suites:
        lines += [JUDGING, "",
                  "In the tables, ✓ means correct; a word says what went wrong otherwise; – "
                  "means the simulator does not apply to the model. A simulator run in "
                  "several modes on one test (AMICI's Newton solver, for example) is "
                  "counted once, by its default mode. Every failure of another simulator "
                  f"is listed, with its report to the simulator's developers, in [{S.REFERENCE_FAILURES}]"
                  f"({S.REFERENCE_FAILURES}).", "",
                  *S._correctness_section(suites, idx.get("simulators") or [])[3:], ""]
    if suites and published is not None:
        lines += ["## Suites"]
        for e in suites:
            path = Path(published) / e["snapshot"]
            snap = snaps.get(path) or S.read_snapshot(path)
            t = e.get("bngsim_result") or {}
            lines += ["", f"### {e['suite']}", "",
                      f"{S.DESCRIPTIONS.get(e['suite'], '')} {e.get('members')} models, "
                      f"{e.get('job_recipe')}. BNGsim was correct in {t.get(S.CORRECT, 0)} "
                      f"of {t.get('jobs', 0)}. Full record: "
                      f"[{e['snapshot'].split('/', 1)[-1]}]({e['snapshot']}/{S.README}).", "",
                      *correctness_table(snap, labels)]
            if (snap.manifest.get("capabilities") or [""])[0] == "fit":
                lines += _fit_objective_table(snap, labels)
    lines += standards_lines
    lines += ["", "## Outcome codes", "",
              "Each test's outcome is recorded as one of these codes in the suite's "
              "correctness.csv:", "",
              *(f"- {o}: {S.OUTCOME_MEANINGS[o]}" for o in S.OUTCOMES)]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- status.md

def status_page(idx: dict[str, Any], seen: str, version: str | None) -> str:
    body = S._status_section(idx, seen, version)
    sentence = status_sentence(idx, version)
    sentence = sentence.replace(f"; [{STATUS_PAGE}]({STATUS_PAGE}) says what for each",
                                "; the table says what for each")
    sentence = sentence.replace(f" ([{STATUS_PAGE}]({STATUS_PAGE}))", "")
    return "\n".join(["# Status", "", sentence, "", *body[3:]]) + "\n"


# ---------------------------------------------------------------- glossary.md

GLOSSARY = (
    ("BNGsim", "The simulator these benchmarks test (the Python package `bngsim`)."),
    ("Reference simulator", "Any other simulator that runs the same model: BioNetGen 2 "
                            "(run_network), BioNetGen 2 (NFsim), BioNetGen 3, libRoadRunner, "
                            "COPASI, AMICI; for fitting, PyBioNetFit + BioNetGen 2. The "
                            "front page's key says what each is and how it is timed."),
    ("Suite", "A set of about 10 published models tested one way, for example ODE "
              "simulation of SBML files (ode-sbml)."),
    ("Test", "One model run with BNGsim and every reference simulator that can run it, "
             "with their answers compared. A suite that tests a model in two ways (two "
             "settings) has two tests of it."),
    ("Correct", "An answer that agrees with the other simulators' answers within the "
                "suite's tolerances. When one simulator disagrees with two that agree, the "
                "one that disagrees is wrong. When BNGsim and one other simulator "
                "disagree with no third to settle it, the test counts against BNGsim "
                "unless a review traced the disagreement to the other simulator "
                "(attributions.yaml)."),
    ("Declines", "BNGsim refused a model or protocol that it does not support, and said "
                 "why. Counted apart from correct and wrong."),
    ("Too slow", "The simulator did not finish within the time limit of the test."),
    ("Crash", "The simulator stopped with an error, or its process died."),
    ("Did not converge", "The simulator's solver ran and reported that it could not reach "
                         "an answer."),
    ("Unsupported", "The simulator, or our code for running it, cannot run the model "
                    "faithfully, for example a model feature it does not implement."),
    ("Withheld", "A time not shown because BNGsim's answer had not yet passed its check "
                 "when the timing ran."),
    ("Repeat run", "One run of a model that is already loaded and, where the simulator "
                   "compiles models, compiled: what a fit or a parameter scan repeats. "
                   "The time is the median of repeated runs after one untimed run. A "
                   "simulator that cannot keep a model loaded (BioNetGen 2 (run_network), "
                   "BioNetGen 3, BioNetGen 2 (NFsim)) pays its start-up in every run."),
    ("One run from scratch", "Loading the model, compiling it where the simulator does, "
                             "and running it once; for a BioNetGen model, the network "
                             "generation by BNG2.pl that every simulator reading it needs "
                             "is included too. What a single simulation costs."),
    ("Case", "One comparison of two times: one model, or one model in one setting where "
             "a suite runs it more than one way, or one model at one PSA population level."),
    ("Not checked", "A time compared although no correctness test checked that answer: a "
                    "whole fit (each fit may end at a different point; the same model's "
                    "objective function is checked at fixed points) or AMICI's adjoint "
                    "gradient."),
    ("Estimated", "A time computed rather than measured: central finite differences, 2N "
                  "of the simulator's measured plain runs for N parameters."),
    ("Speedup", "The other simulator's time divided by BNGsim's on the same model. Above "
                "1× means BNGsim was faster: 3× means the other simulator took three times "
                "as long. Below 1× means BNGsim was slower."),
    ("Median [lowest, highest]", "How the speedups over a suite's cases are summarized: "
                                 "the middle value, and the smallest and largest. With an "
                                 "even number of cases the median is the geometric mean "
                                 "of the middle two. Only cases where both simulators "
                                 "gave a correct answer are included."),
    ("Faster on k of n", "In how many of the n compared cases BNGsim's time was shorter."),
    ("Sweep", "BNGsim and one other simulator run on every model of a large collection "
              "(a corpus), such as BioModels. Not counted in the suites' totals."),
    ("10th and 90th percentile", "For a sweep: 10% of the models have a smaller speedup "
                                 "than the first number and 10% a larger one than the "
                                 "second."),
    ("ODE", "Ordinary differential equations: a deterministic simulation of a model's "
            "concentrations over time."),
    ("SSA", "Gillespie's stochastic simulation algorithm: exact random trajectories of "
            "molecule counts."),
    ("PSA", "Partial scaling, an approximate stochastic method; its population level "
            "N_c sets how much is approximated (larger is more exact)."),
    ("Steady state", "The state where a model's concentrations no longer change."),
    ("Forward sensitivities", "The derivatives of a model's outputs with respect to its "
                              "parameters, computed along with the simulation."),
    ("Finite differences", "Derivatives estimated by running the model again with each "
                           "parameter changed a little: 2N runs for N parameters (central "
                           "differences)."),
    ("Adjoint", "AMICI's other way to compute the gradient of one number (a "
                "log-likelihood) with respect to the parameters."),
    ("Network-free simulation", "Stochastic simulation that applies a model's rules "
                                "directly, without generating its reaction network. "
                                "BNGsim has two methods: RuleMonkey and its built-in NFsim."),
    (".net, SBML, Antimony, BNG-XML", "Model file formats: the reaction network BioNetGen "
                                      "generates, the Systems Biology Markup Language, a "
                                      "human-readable model language, and BioNetGen's XML "
                                      "for network-free simulation."),
)


def glossary_page() -> str:
    lines = ["# Glossary", "", "The words the pages in this directory use.", ""]
    for term, meaning in GLOSSARY:
        lines += [f"**{term}**: {meaning}", ""]
    return "\n".join(lines).rstrip("\n") + "\n"
