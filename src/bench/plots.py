"""Figures for the published sweep sections, generated from their ``rows.csv``.

The sweeps are the breadth layer's measurements, and their natural summary is a
picture: one point per model, on logarithmic axes, against an equal-cost line.
``bench publish --index`` writes these SVGs under ``published/sweeps/figures/``
and the landing page links and embeds them beside the sweep table. They are a
function of the committed rows alone, so the summary test regenerates them.
"""

from __future__ import annotations

import io
import json
import math
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import LogLocator  # noqa: E402

from .summary import _read_csv  # noqa: E402

FIGURE_DIR = "figures"
FIGURES = {
    "legacy-parity.svg": "BNGsim compared with BioNetGen 2 (run_network, and NFsim)",
    "bng3-parity.svg": "BNGsim compared with BioNetGen 3",
    "rr-parity.svg": "BNGsim compared with libRoadRunner",
    "copasi-parity.svg": "BNGsim compared with COPASI",
    "scipy-parity.svg": "BNGsim compared with SciPy",
    "amici-parity.svg": "BNGsim compared with AMICI",
    "network-free.svg": "BNGsim (RuleMonkey) compared with BNGsim (NFsim) and BioNetGen 2 (NFsim)",
    "settings.svg": "BNGsim's default settings compared with the alternatives",
    "lapack-routing.svg": "The KLU sparse solver compared with dense solvers",
    "structure.svg": "Size and structure of the models in each corpus",
}
# The sweeps of each figure in the order of its panels, (a) first: the order a caption
# names them in (``present.figure_sweeps``); the summary test checks it against the
# panel titles of each committed figure.
PANELS = {
    "legacy-parity.svg": ("bngsim-run_network", "bngsim-run_network-ssa", "bngsim-nfsim"),
    "bng3-parity.svg": ("bngsim-bng3-net", "bngsim-bng3-sbml"),
    "rr-parity.svg": ("rr-net", "rr-sbml", "rr-antimony"),
    "copasi-parity.svg": ("copasi-sbml",),
    "scipy-parity.svg": ("scipy-net", "scipy-bngsim-rhs-net", "scipy-scan-net",
                         "scipy-bngsim-rhs-scan-net"),
    "amici-parity.svg": ("amici-ode-net", "amici-ode-sbml", "amici-ode-antimony",
                         "amici-sens-net", "amici-sens-sbml", "amici-sens-antimony"),
    "network-free.svg": ("rm-nfsim",),
    "settings.svg": ("settings-ode-sbml", "settings-ode-net", "settings-sens-sbml",
                     "settings-sens-net"),
    "lapack-routing.svg": ("settings-ode-sbml", "settings-ode-net"),
    "structure.svg": ("structure-bngl-ode", "structure-bngl-ssa", "structure-bngl-nf",
                      "structure-biomodels", "structure-ssys"),
}
FIGURE_FOR = {
    "bngsim-run_network": "legacy-parity.svg",
    "bngsim-run_network-ssa": "legacy-parity.svg",
    "bngsim-bng3-net": "bng3-parity.svg",
    "bngsim-bng3-sbml": "bng3-parity.svg",
    "bngsim-nfsim": "legacy-parity.svg",
    "rr-net": "rr-parity.svg",
    "rr-sbml": "rr-parity.svg",
    "rr-antimony": "rr-parity.svg",
    "copasi-sbml": "copasi-parity.svg",
    "scipy-net": "scipy-parity.svg",
    "scipy-bngsim-rhs-net": "scipy-parity.svg",
    "scipy-scan-net": "scipy-parity.svg",
    "scipy-bngsim-rhs-scan-net": "scipy-parity.svg",
    "amici-ode-net": "amici-parity.svg",
    "amici-ode-sbml": "amici-parity.svg",
    "amici-ode-antimony": "amici-parity.svg",
    "amici-sens-net": "amici-parity.svg",
    "amici-sens-sbml": "amici-parity.svg",
    "amici-sens-antimony": "amici-parity.svg",
    "rm-nfsim": "network-free.svg",
    "settings-ode-net": "settings.svg",
    "settings-ode-sbml": "settings.svg",
    "settings-sens-net": "settings.svg",
    "settings-sens-sbml": "settings.svg",
    "structure-bngl-ode": "structure.svg",
    "structure-bngl-ssa": "structure.svg",
    "structure-bngl-nf": "structure.svg",
    "structure-biomodels": "structure.svg",
    "structure-ssys": "structure.svg",
}

RC = {
    "font.size": 8,
    "axes.linewidth": 0.7,
    "xtick.major.size": 3,
    "ytick.major.size": 3,
    "xtick.minor.size": 2,
    "ytick.minor.size": 2,
    "svg.hashsalt": "bngsim-benchmarks",
}


def figure_for(sweep: str, *, partial: bool = False) -> str | None:
    """The figure a sweep's rows appear in, if it has one.

    A targeted partial build (the LAPACK routing pilot) gets its own figure
    rather than replacing the full-corpus one.
    """
    if partial and sweep in {"settings-ode-sbml", "settings-ode-net", "rr-sbml"}:
        return "lapack-routing.svg"
    return FIGURE_FOR.get(sweep)


def _rows(published: Path, sweep: str, version: str | None = None) -> list[dict[str, str]]:
    """The rows of the sweep's full-corpus snapshot: the one the results page lists.

    A LAPACK evaluation or another pilot is published beside the full snapshot
    with ``partial: true``. The page's sweep table leaves it out, so a figure
    does too, also where no full snapshot is published yet. With ``version``,
    only a snapshot of that bngsim release counts, because the page shows the
    sweeps of one release.
    """
    for path in sorted((Path(published) / "sweeps" / sweep).glob("bngsim-*"), reverse=True):
        try:
            prov = json.loads((path / "provenance.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if prov.get("partial"):
            continue
        if version and (prov.get("bngsim") or {}).get("version") != version:
            continue
        return _read_csv(path / "rows.csv")
    return []


def _number(row: dict[str, str], key: str) -> float | None:
    try:
        value = float(row.get(key) or "")
    except ValueError:
        return None
    return value if math.isfinite(value) and value > 0 else None


def _points(rows: list[dict[str, str]], xkey: str, ykey: str, *,
            flag: str | None = None) -> list[tuple[float, float]]:
    out = []
    for row in rows:
        if row.get("outcome") != "PASS" or row.get("timing") != "PASS":
            continue
        if flag is not None and row.get(flag) != "True":
            continue
        x, y = _number(row, xkey), _number(row, ykey)
        if x is not None and y is not None:
            out.append((x, y))
    return out


def _limits(values: list[float]) -> tuple[float, float]:
    positive = [v for v in values if v > 0]
    if not positive:
        return 1.0, 10.0
    lo = 10.0 ** math.floor(math.log10(min(positive)))
    hi = 10.0 ** math.ceil(math.log10(max(positive)))
    if lo == hi:
        lo, hi = lo / 10.0, hi * 10.0
    return lo, hi


def _geomean(values: list[float]) -> float:
    return math.exp(sum(math.log(v) for v in values) / len(values)) if values else float("nan")


def _log_axes(ax, lo: float, hi: float) -> None:
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.xaxis.set_minor_locator(LogLocator(base=10.0, subs=tuple(range(2, 10))))
    ax.yaxis.set_minor_locator(LogLocator(base=10.0, subs=tuple(range(2, 10))))
    ax.tick_params(labelsize=7)
    ax.grid(False)


def _scatter(ax, points: list[tuple[float, float]], *, title: str,
             xlabel: str, ylabel: str,
             limits: tuple[float, float] | None = None) -> None:
    """One log-log equal-cost panel; points below the line are faster in y."""
    ax.set_title(title, fontsize=9, pad=5)
    if not points:
        ax.text(0.5, 0.5, "no paired timings", ha="center", va="center",
                transform=ax.transAxes, fontsize=8, color="0.4")
        ax.set_xticks([])
        ax.set_yticks([])
        return
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    lo, hi = limits or _limits(xs + ys)
    _log_axes(ax, lo, hi)
    ax.plot([lo, hi], [lo, hi], color="0.45", lw=0.9, ls="--", zorder=1)
    ax.scatter(xs, ys, color="black", s=8, alpha=0.65, edgecolors="none", zorder=3)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel(xlabel, fontsize=8)
    ax.set_ylabel(ylabel, fontsize=8)
    gm = _geomean([x / y for x, y in points])
    ax.text(0.03, 0.97, f"n={len(points)}\ngeometric mean x/y={gm:.3g}×",
            transform=ax.transAxes, ha="left", va="top", fontsize=7)


def _svg(fig) -> str:
    buf = io.StringIO()
    # The salt must be active while saving, not only while drawing: it is what
    # makes the SVG's clip-path and marker ids a function of the figure.
    with plt.rc_context(RC):
        fig.savefig(buf, format="svg", bbox_inches="tight", metadata={"Date": None})
    plt.close(fig)
    # matplotlib leaves trailing spaces in path data; they are noise in a
    # generated file that is committed and diffed.
    return "\n".join(line.rstrip() for line in buf.getvalue().splitlines()) + "\n"


def _legacy(published: Path, version: str | None = None) -> str:
    panels = [
        ("bngsim-run_network", "other_solve_s", "bngsim_solve_s",
         "(a) bngsim-run_network: ODE",
         "BioNetGen 2 (run_network) time / solve, start-up included (s)", "BNGsim warm solve (s)"),
        ("bngsim-run_network-ssa", "other_solve_s", "bngsim_solve_s",
         "(b) bngsim-run_network-ssa: SSA",
         "BioNetGen 2 (run_network) time / replicate, start-up included (s)", "BNGsim time / replicate (s)"),
        ("bngsim-nfsim", "nfsim_solve_s", "nf_reject_solve_s",
         "(c) bngsim-nfsim: network-free",
         "BioNetGen 2 (NFsim) time / replicate, start-up included (s)", "BNGsim (NFsim) time / replicate (s)"),
    ]
    with plt.rc_context(RC):
        fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.6), constrained_layout=True)
        for ax, (sweep, xkey, ykey, title, xlabel, ylabel) in zip(axes, panels):
            _scatter(ax, _points(_rows(published, sweep, version), xkey, ykey),
                     title=title, xlabel=xlabel, ylabel=ylabel)
    return _svg(fig)


def _bng3(published: Path, version: str | None = None) -> str:
    """BNG3 against BNGsim on the same ``.net``, and on the network derived from
    BioModels SBML (BNG3 reads no SBML itself, and no Antimony)."""
    panels = [
        ("bngsim-bng3-net", "(a) bngsim-bng3-net: BNGL (.net)"),
        ("bngsim-bng3-sbml", "(b) bngsim-bng3-sbml: BioModels SBML (derived .net)"),
    ]
    with plt.rc_context(RC):
        fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.6), constrained_layout=True)
        for ax, (sweep, title) in zip(axes, panels):
            _scatter(ax, _points(_rows(published, sweep, version), "other_solve_s",
                                 "bngsim_solve_s"),
                     title=title,
                     xlabel="BioNetGen 3 solve, reading the .net each run (s)",
                     ylabel="BNGsim warm solve (s)")
    return _svg(fig)


def _pair_grid(published: Path, panels: list[tuple[str, str, str, str]], *,
               shared: bool, reference: str, flag: str | None = None,
               version: str | None = None) -> str:
    """Three panels of BNGsim against one named reference engine."""
    all_points = [_points(_rows(published, sweep, version), xkey, ykey, flag=flag)
                  for sweep, xkey, ykey, _ in panels]
    limits = _limits([v for points in all_points for pair in points for v in pair]) \
        if shared else None
    with plt.rc_context(RC):
        fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.6), constrained_layout=True)
        for ax, points, (sweep, _, _, title) in zip(axes, all_points, panels):
            _scatter(ax, points, title=title, xlabel=f"{reference} warm solve (s)",
                     ylabel="BNGsim warm solve (s)", limits=limits)
    return _svg(fig)


def _copasi(published: Path, version: str | None = None) -> str:
    """The one COPASI sweep: BNGsim against COPASI on BioModels SBML."""
    points = _points(_rows(published, "copasi-sbml", version),
                     "other_solve_s", "bngsim_solve_s")
    with plt.rc_context(RC):
        fig, ax = plt.subplots(figsize=(4.4, 3.6), constrained_layout=True)
        _scatter(ax, points, title="copasi-sbml: BioModels SBML",
                 xlabel="COPASI warm solve (s)", ylabel="BNGsim warm solve (s)")
    return _svg(fig)


def _scipy(published: Path, version: str | None = None) -> str:
    """SciPy against BNGsim on the same ``.net``: on the network's equations written in
    NumPy, and on BNGsim's own equations and Jacobian; the model as written (warm
    solves), and, where those sweeps are published, over a series of parameter sets."""
    rows = [[
        ("scipy-net", "(a) scipy-net: equations in NumPy", "SciPy solve_ivp"),
        ("scipy-bngsim-rhs-net", "(b) scipy-bngsim-rhs-net: BNGsim's equations",
         "SciPy odeint"),
    ], [
        ("scipy-scan-net", "(c) scipy-scan-net: equations in NumPy", "SciPy solve_ivp"),
        ("scipy-bngsim-rhs-scan-net", "(d) scipy-bngsim-rhs-scan-net: BNGsim's equations",
         "SciPy odeint"),
    ]]
    units = ["warm solve (s)", "solve, new parameters each (s)"]
    if not any(_rows(published, sweep, version) for sweep, _, _ in rows[1]):
        rows = rows[:1]
    with plt.rc_context(RC):
        fig, axes = plt.subplots(len(rows), 2, figsize=(7.2, 3.6 * len(rows)),
                                 constrained_layout=True, squeeze=False)
        for line, panels, unit in zip(axes, rows, units):
            for ax, (sweep, title, solver) in zip(line, panels):
                _scatter(ax, _points(_rows(published, sweep, version), "other_solve_s",
                                     "bngsim_solve_s"),
                         title=title, xlabel=f"{solver} {unit}", ylabel=f"BNGsim {unit}")
    return _svg(fig)


def _rr(published: Path, version: str | None = None) -> str:
    return _pair_grid(published, [
        ("rr-net", "other_solve_s", "bngsim_solve_s", "(a) rr-net: BNGL (.net)"),
        ("rr-sbml", "other_solve_s", "bngsim_solve_s", "(b) rr-sbml: BioModels SBML"),
        ("rr-antimony", "other_solve_s", "bngsim_solve_s",
         "(c) rr-antimony: Antimony (ssys)"),
    ], shared=True, reference="libRoadRunner", version=version)


AMICI_CORPORA = (("net", "BNGL (.net)"), ("sbml", "BioModels SBML"),
                 ("antimony", "Antimony (ssys)"))


def _amici_plain(published: Path, corpus: str,
                 version: str | None = None) -> tuple[str, list[tuple[float, float]]]:
    """A corpus's plain-ODE timings against AMICI, and where they came from.

    The corpus's plain-ODE sweep (``amici-ode-*``) once it is published. Until then,
    the plain solve that its sensitivity sweep (``amici-sens-*``) times beside each
    sensitivity solve, kept only where both engines' plain answers were checked
    against their sensitivity solves' (``plain_checked``).
    """
    rows = _rows(published, f"amici-ode-{corpus}", version)
    if rows:
        return f"amici-ode-{corpus}", _points(rows, "other_solve_s", "bngsim_solve_s")
    rows = _rows(published, f"amici-sens-{corpus}", version)
    return (f"amici-sens-{corpus}, plain solves",
            _points(rows, "other_ode_solve_s", "bngsim_ode_solve_s", flag="plain_checked"))


def _amici(published: Path, version: str | None = None) -> str:
    # Top: plain ODE solves. Bottom: the sensitivity sweeps' own solves, which also
    # compute forward sensitivities. They are different quantities, so each row has
    # axis labels and axis limits of its own.
    top, bottom = [], []
    for i, (corpus, label) in enumerate(AMICI_CORPORA):
        source, points = _amici_plain(published, corpus, version)
        top.append((points, f"({'abc'[i]}) {source}\n{label}: plain ODE"))
        sens = f"amici-sens-{corpus}"
        bottom.append((_points(_rows(published, sens, version), "other_solve_s",
                               "bngsim_solve_s"),
                       f"({'def'[i]}) {sens}\n{label}: forward sensitivities"))
    borrowed = any(points and "plain solves" in title for points, title in top)
    rows = [(top, "warm solve"), (bottom, "warm sensitivity solve")]
    with plt.rc_context(RC):
        fig, axes = plt.subplots(2, 3, figsize=(10.5, 6.8), constrained_layout=True)
        for row_axes, (panels, what) in zip(axes, rows):
            limits = _limits([v for points, _ in panels for pair in points for v in pair])
            for ax, (points, title) in zip(row_axes, panels):
                _scatter(ax, points, title=title, xlabel=f"AMICI {what} (s)",
                         ylabel=f"BNGsim {what} (s)", limits=limits)
        fig.suptitle("Top: plain ODE solves. Bottom: solves that also compute forward "
                     "sensitivities."
                     + ("\nEach sensitivity sweep also times a plain ODE solve of each "
                        "model. Where no plain-ODE sweep is published, the top row "
                        "shows those." if borrowed else ""),
                     fontsize=8)
    return _svg(fig)


def _network_free(published: Path, version: str | None = None) -> str:
    rows = _rows(published, "rm-nfsim", version)
    panels = [
        (_points(rows, "nf_reject_solve_s", "nf_exact_solve_s"),
         "(a) rm-nfsim: BNGsim network-free engines",
         "BNGsim (NFsim) time / replicate (s)", "BNGsim (RuleMonkey) time / replicate (s)"),
        (_points(rows, "nfsim_solve_s", "nf_exact_solve_s"),
         "(b) rm-nfsim: standalone NFsim vs RuleMonkey",
         "BioNetGen 2 (NFsim) time / replicate, start-up included (s)",
         "BNGsim (RuleMonkey) time / replicate (s)"),
    ]
    limits = _limits([v for points in panels for pair in points[0] for v in pair])
    with plt.rc_context(RC):
        fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.7), constrained_layout=True)
        for ax, (points, title, xlabel, ylabel) in zip(axes, panels):
            _scatter(ax, points, title=title, xlabel=xlabel, ylabel=ylabel, limits=limits)
    return _svg(fig)


def _setting_ratios(rows: list[dict[str, str]], alternative: str) -> list[float]:
    out = []
    for row in rows:
        if row.get("outcome") != "PASS" or row.get("timing") != "PASS":
            continue
        if row.get(f"{alternative}_status") != "ok":
            continue
        if row.get(f"{alternative}_same_as_default") == "True":
            continue
        default = _number(row, "default_solve_s")
        other = _number(row, f"{alternative}_solve_s")
        if default is not None and other is not None:
            out.append(other / default)
    return out


def _ratio_panel(ax, rows: list[dict[str, str]], alternatives: list[str], *,
                 title: str, ylim: tuple[float, float] | None = None) -> None:
    data, labels = [], []
    for alt in alternatives:
        ratios = _setting_ratios(rows, alt)
        if ratios:
            data.append(ratios)
            labels.append(f"{alt}\n(n={len(ratios)})")
    ax.set_title(title, fontsize=9, pad=5)
    if not data:
        ax.text(0.5, 0.5, "no alternative timings", ha="center", va="center",
                transform=ax.transAxes, fontsize=8, color="0.4")
        ax.set_xticks([])
        ax.set_yticks([])
        return
    ax.axhline(1.0, color="0.45", lw=0.9, ls="--", zorder=1)
    ax.boxplot(data, tick_labels=labels, whis=(5, 95), showfliers=False,
               medianprops={"color": "black", "lw": 1.0},
               boxprops={"linewidth": 0.8}, whiskerprops={"linewidth": 0.8},
               capprops={"linewidth": 0.8})
    ax.set_yscale("log")
    if ylim:
        ax.set_ylim(*ylim)
    ax.set_ylabel("alternative / default warm solve (×)", fontsize=8)
    ax.tick_params(axis="x", labelsize=6)
    ax.tick_params(axis="y", labelsize=7)
    ax.grid(False)


def _ratio_limits(rows: list[dict[str, str]], alternatives: list[str]) -> tuple[float, float]:
    values = [r for alt in alternatives for r in _setting_ratios(rows, alt)]
    return _limits(values) if values else (0.5, 2.0)


def _settings(published: Path, version: str | None = None) -> str:
    ode_alts = ["exprtk", "cc", "mir", "dense", "lapack_dense", "klu", "fd",
                "klu_amd", "klu_colamd"]
    sens_alts = ["simultaneous"]
    ode = [(name, _rows(published, name, version))
           for name in ("settings-ode-sbml", "settings-ode-net")]
    sens = [(name, _rows(published, name, version)) for name in
            ("settings-sens-sbml", "settings-sens-net")]
    ode_limits = _ratio_limits([r for _, rows in ode for r in rows], ode_alts)
    sens_limits = _ratio_limits([r for _, rows in sens for r in rows], sens_alts)
    with plt.rc_context(RC):
        fig, axes = plt.subplots(2, 2, figsize=(9.0, 6.6), constrained_layout=True)
        for ax, (name, rows), title in zip(axes[0], ode, (
                "(a) settings-ode-sbml: BioModels SBML",
                "(b) settings-ode-net: BNGL (.net)")):
            _ratio_panel(ax, rows, ode_alts, title=title, ylim=ode_limits)
        for ax, (name, rows), title in zip(axes[1], sens, (
                "(c) settings-sens-sbml: BioModels SBML",
                "(d) settings-sens-net: BNGL (.net)")):
            _ratio_panel(ax, rows, sens_alts, title=title, ylim=sens_limits)
        fig.suptitle("Boxes: 25–75%; whiskers: 5–95%; only alternatives that differ "
                     "from the default", fontsize=8)
    return _svg(fig)


def _targeted_rows(published: Path, sweep: str) -> list[dict[str, str]]:
    """The targeted partial build's setting rows, if one is published."""
    paths = sorted((Path(published) / "sweeps" / sweep).glob("bngsim-*"),
                   reverse=True)
    for path in paths:
        try:
            prov = json.loads((path / "provenance.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not prov.get("partial"):
            continue
        rows = path / f"{sweep}.linear_solver.csv"
        return _read_csv(rows) if rows.is_file() else []
    return []


def _routing_panel(ax, rows, variants, *, title: str, default: str) -> None:
    """One model per row, each forced solver's warm time over the default's."""
    ax.set_title(title, fontsize=9, pad=5)
    if not rows:
        ax.text(0.5, 0.5, "no targeted LAPACK rows", ha="center", va="center",
                transform=ax.transAxes, fontsize=8, color="0.4")
        ax.set_xticks([])
        ax.set_yticks([])
        return
    labels = [str(r.get("model") or "").rsplit(".", 1)[-1] for r in rows]
    y = list(range(len(rows)))
    values = []
    for key, label, color, marker in variants:
        points = []
        for i, row in enumerate(rows):
            if (row.get(f"{key}_status") or "ok") != "ok":
                continue
            value = _number(row, f"{key}_ratio")
            if value is not None:
                points.append((i, value))
                values.append(value)
        if points:
            ax.scatter([v for _, v in points], [i for i, _ in points],
                       label=label, color=color, marker=marker, s=24,
                       alpha=0.8, edgecolors="none", zorder=3)
    ax.axvline(1.0, color="0.45", lw=0.9, ls="--", zorder=1)
    lo = min([0.8, *values]) * 0.85
    hi = max([1.25, *values]) * 1.18
    ax.set_xscale("log")
    ax.set_xlim(lo, hi)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=6)
    ax.invert_yaxis()
    ax.grid(True, axis="x", which="both", alpha=0.18, lw=0.5)
    ax.set_xlabel(f"warm time / default ({default}), log scale", fontsize=8)
    ax.legend(fontsize=7, loc="best", frameon=False)


def _lapack(published: Path, version: str | None = None) -> str:
    """The targeted KLU/built-in/LAPACK routing pilot, separate from the full sweeps.
    It is a partial build of its own, which ``version`` does not narrow."""
    sbml = _targeted_rows(published, "settings-ode-sbml")
    net = _targeted_rows(published, "settings-ode-net")
    with plt.rc_context(RC):
        fig, axes = plt.subplots(1, 2, figsize=(11.0, 6.0),
                                 constrained_layout=True)
        _routing_panel(
            axes[0], sbml,
            [("dense", "built-in dense", "#4c78a8", "s"),
             ("lapack_dense", "LAPACK dense", "#f58518", "o")],
            title="(a) settings-ode-sbml: large sparse BioModels",
            default="automatic = KLU")
        _routing_panel(
            axes[1], net,
            [("klu", "KLU", "#54a24b", "^"),
             ("dense", "built-in dense", "#4c78a8", "s"),
             ("lapack_dense", "forced LAPACK dense", "#f58518", "o")],
            title="(b) settings-ode-net: high-LU-fill BNGL networks",
            default="automatic = fill-routed LAPACK")
        fig.suptitle("Targeted LAPACK-enabled 0.19.0 build; ratios below 1 are "
                     "faster than the default", fontsize=8)
    return _svg(fig)


def _structure_points(rows: list[dict[str, str]]) -> list[tuple[float, float]]:
    """Each model's species count and Jacobian density, as BNGsim loads the model.

    The density is a fraction of BNGsim's species count squared, and BNGsim's count
    is the one its solver selection reads, so that count is plotted, not the
    corpus's own (``species``). A network-free corpus records no count of its own.
    """
    out = []
    for row in rows:
        if row.get("outcome") != "PASS":
            continue
        species = _number(row, "bngsim_species") or _number(row, "species")
        density = _number(row, "jacobian_density")
        if species is not None and density is not None:
            out.append((species, density))
    return out


def _structure(published: Path, version: str | None = None) -> str:
    panels = [
        ("structure-bngl-ode", "(a) structure-bngl-ode: BNGL ODE"),
        ("structure-bngl-ssa", "(b) structure-bngl-ssa: BNGL SSA"),
        ("structure-bngl-nf", "(c) structure-bngl-nf: network-free"),
        ("structure-biomodels", "(d) structure-biomodels: BioModels"),
        ("structure-ssys", "(e) structure-ssys: Antimony ssys"),
    ]
    points = [_structure_points(_rows(published, name, version)) for name, _ in panels]
    # Species counts set the x axis; the density is the y axis (set below). Using
    # both here would squash every species count into the right edge.
    xlim = _limits([pair[0] for pairs in points for pair in pairs])
    densities = [pair[1] for pairs in points for pair in pairs]
    ylo, _ = _limits(densities) if densities else (1e-4, 1.0)
    with plt.rc_context(RC):
        fig, axes = plt.subplots(2, 3, figsize=(10.5, 6.5), constrained_layout=True)
        for ax, pairs, (_, title) in zip(axes.flat, points, panels):
            ax.set_title(title, fontsize=9, pad=5)
            if not pairs:
                ax.text(0.5, 0.5, "no finite-network Jacobian data", ha="center",
                        va="center", transform=ax.transAxes, fontsize=8, color="0.4")
                ax.set_xticks([])
                ax.set_yticks([])
                continue
            xs, ys = [p[0] for p in pairs], [p[1] for p in pairs]
            _log_axes(ax, *xlim)
            ax.set_ylim(ylo, 1.0)
            # Unclipped, so the many models with a dense Jacobian (density 1) show
            # whole on the top edge rather than cut in half.
            ax.scatter(xs, ys, color="black", s=7, alpha=0.6, edgecolors="none",
                       clip_on=False)
            ax.axvline(50, color="0.45", lw=0.8, ls="--")
            ax.axhline(0.1, color="0.45", lw=0.8, ls="--")
            ax.set_xlabel("species N", fontsize=8)
            ax.set_ylabel("Jacobian density", fontsize=8)
            # Lower left: small networks are dense, so that corner is empty.
            ax.text(0.03, 0.03, f"n={len(pairs)}", transform=ax.transAxes,
                    ha="left", va="bottom", fontsize=7)
        axes.flat[-1].axis("off")
        axes.flat[-1].text(
            0.0, 0.75,
            "Dashed lines mark N = 50 and\n"
            "Jacobian density = 0.1, the\n"
            "auto solver-selection boundary.\n\n"
            "Each point is one model with a\n"
            "finite generated network.",
            fontsize=9, va="top")
    return _svg(fig)


# --------------------------------------------------------------------------- #
# Parameter sharding (published/sharding/, bench.sharding)
# --------------------------------------------------------------------------- #
SHARDING_FIGURE = "speedup.svg"
SHARDING_TITLE = "Speedup and parallel efficiency of parameter sharding"
SHARDING_BENEFIT_FIGURE = "benefit.svg"
SHARDING_BENEFIT_TITLE = "Wall-clock and CPU time of parameter sharding where it pays"
# The best wall-clock speedup over the serial solve from which a member is one where
# sharding pays, and is drawn in the benefit figure.
SHARDING_BENEFIT = 1.5
# The speedup over the serial solve from which one chunk alone, on one worker, is
# reported as faster than the serial solve: the two paths integrate the same equations
# with the same solver, so a gap is in what surrounds the integration, not parallel
# work. bngsim 0.19.0 on the Xeon node ran one chunk 1.05-1.55x faster on the largest
# networks with identical CVODES step and evaluation counts; the same release on
# macOS arm64 did not (0.95-0.99x).
ONE_CHUNK_GAP = 1.03
# One hue per member, in the members' order: the reference categorical palette's
# first six slots (validated for CVD separation on white). Contrast against white
# is below 3:1 for four of them, so each member also has its own marker, and the
# snapshot's tables carry every value.
SERIES_COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17",
                 "#6a4ce2", "#ec4647"]
SERIES_MARKERS = ["o", "s", "^", "D", "v", "P", "X", "*"]
SETTING_STYLES = {"auto": "-", "fitted": "--"}


def _sharding_series(rows: list[dict[str, str]]) -> list[dict[str, Any]]:
    """One series per (problem, setting), in the CSV's member order: every timed
    configuration's worker count, speedup over the serial solve, and parallel
    efficiency against the same calculation in one chunk on one worker,
    ``T(1 chunk) / (workers x T(workers))``, the standard definition. Against the
    serial solve instead, a difference between the serial and sharded code paths
    (``one_chunk``, the one-chunk speedup over the serial solve) would read as
    parallel efficiency above 1. Without a one-chunk point, efficiency falls back to
    speedup over the serial solve per worker."""
    series: dict[tuple[str, str], dict[str, Any]] = {}
    for row in rows:
        if row.get("timing_outcome") != "PASS":
            continue
        workers = _number(row, "n_workers")
        speedup = _number(row, "speedup_vs_serial")
        if workers is None or speedup is None:
            continue
        key = (row.get("problem") or "", row.get("setting") or "")
        s = series.setdefault(key, {"problem": key[0], "setting": key[1],
                                    "parameters": row.get("parameters") or "?",
                                    "points": {}, "wall_at": {}, "cpu_at": {},
                                    "serial": _number(row, "serial_s")})
        s["points"][int(workers)] = speedup
        s["wall_at"][int(workers)] = _number(row, "wall_s")
        s["cpu_at"][int(workers)] = _number(row, "cpu_s")
    for s in series.values():
        s["workers"] = sorted(s["points"])
        s["speedup"] = [s["points"][w] for w in s["workers"]]
        # speedup_w / (w * speedup_1) = T_1 / (w * T_w), the serial time cancelling.
        s["one_chunk"] = s["points"].get(1)
        base = s["one_chunk"] or 1.0
        s["efficiency"] = [s["points"][w] / (w * base) for w in s["workers"]]
        s["wall"] = [s["wall_at"][w] for w in s["workers"]]
        s["cpu"] = [s["cpu_at"][w] for w in s["workers"]]
        # The best speedup on two or more workers: one chunk is not sharding, even
        # where its solve beats the coupled one.
        s["best"] = max((v for w, v in zip(s["workers"], s["speedup"]) if w >= 2),
                        default=0.0)
    return list(series.values())


def _series_label(s: dict[str, Any], labels: dict[str, str] | None) -> str:
    return (f"{(labels or {}).get(s['problem'], s['problem'])} ({s['setting']}, "
            f"{s['parameters']} parameters)")


def sharding_figure(rows: list[dict[str, str]], *, label: str = "",
                    labels: dict[str, str] | None = None) -> str:
    """Two panels on one snapshot's ``sharding.csv``: (a) wall-clock speedup over
    the coupled serial solve against the number of workers, with the linear ideal
    and break-even lines; (b) parallel efficiency against one chunk on one worker
    (``_sharding_series``), so 1 is perfect scaling whatever the one-chunk run costs
    beside the serial solve. A member
    keeps its colour and marker in both; ``auto`` is solid, ``fitted`` dashed."""
    series = _sharding_series(rows)
    colors: dict[str, tuple[str, str]] = {}
    for s in series:
        if s["problem"] not in colors:
            i = len(colors) % len(SERIES_COLORS)
            colors[s["problem"]] = (SERIES_COLORS[i], SERIES_MARKERS[i])
    with plt.rc_context(RC):
        fig, (ax_s, ax_e) = plt.subplots(1, 2, figsize=(10.5, 4.9), layout="constrained")
        if not series:
            for ax in (ax_s, ax_e):
                ax.text(0.5, 0.5, "no timed configurations", ha="center", va="center",
                        transform=ax.transAxes, fontsize=8, color="0.4")
                ax.set_xticks([])
                ax.set_yticks([])
            return _svg(fig)
        top = max(w for s in series for w in s["workers"])
        xs = list(range(1, top + 1))
        speeds = [v for s in series for v in s["speedup"]]
        lo = 2.0 ** math.floor(math.log2(min(speeds + [1.0])))
        hi = 2.0 ** math.ceil(math.log2(max(speeds + [float(top)])))

        ax_s.plot(xs, xs, color="0.55", lw=0.9, ls=":", zorder=1)
        ax_s.text(top, top, " ideal (linear)", fontsize=7, color="0.35",
                  ha="right", va="bottom", rotation=0)
        ax_s.axhline(1.0, color="0.55", lw=0.9, zorder=1)
        ax_s.text(top + 0.3, 1.0, "serial solve ", fontsize=7, color="0.35",
                  ha="right", va="top")
        ax_e.axhline(1.0, color="0.55", lw=0.9, ls=":", zorder=1)
        ax_e.text(top, 1.0, "ideal ", fontsize=7, color="0.35", ha="right", va="bottom")

        handles, names = [], []
        for s in series:
            color, marker = colors[s["problem"]]
            style = SETTING_STYLES.get(s["setting"], "-.")
            kw = dict(color=color, marker=marker, ls=style, lw=1.6, ms=5,
                      markeredgecolor="white", markeredgewidth=0.6, zorder=3)
            (h,) = ax_s.plot(s["workers"], s["speedup"], **kw)
            ax_e.plot(s["workers"], s["efficiency"], **kw)
            handles.append(h)
            names.append(_series_label(s, labels))

        ax_s.set_yscale("log", base=2)
        ax_s.set_ylim(lo, hi)
        ticks = [2.0 ** k for k in range(int(math.log2(lo)), int(math.log2(hi)) + 1)]
        ax_s.set_yticks(ticks, [f"{t:g}×" for t in ticks])
        ax_s.yaxis.set_minor_locator(matplotlib.ticker.NullLocator())
        ax_s.set_ylabel("speedup over the serial solve (wall)", fontsize=8)
        ax_s.set_title("(a) Wall-clock speedup", fontsize=9, pad=5)
        effs = [v for s in series for v in s["efficiency"]]
        ax_e.set_ylim(0.0, max(1.1, math.ceil(max(effs) * 10) / 10 + 0.05))
        ax_e.set_ylabel("parallel efficiency: one-chunk time ÷ (workers × time)",
                        fontsize=8)
        ax_e.set_title("(b) Parallel efficiency, against one chunk", fontsize=9, pad=5)
        for ax in (ax_s, ax_e):
            ax.set_xlim(0.7, top + 0.3)
            ax.set_xticks(xs)
            ax.set_xlabel("workers (parameter chunks)", fontsize=8)
            ax.tick_params(labelsize=7)
            ax.grid(axis="y", color="0.9", lw=0.6)
            ax.set_axisbelow(True)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
        fig.legend(handles, names, loc="outside lower center", ncol=2, fontsize=7,
                   frameon=False, handlelength=3.2)
        if label:
            fig.suptitle(label, fontsize=9)
    return _svg(fig)


def one_chunk_gaps(rows: list[dict[str, str]]) -> list[dict[str, Any]]:
    """The members whose one chunk on one worker ran at least ONE_CHUNK_GAP times as
    fast as the serial solve, fastest first: part of their speedup over the serial
    solve is not parallel work."""
    out = [s for s in _sharding_series(rows)
           if s["one_chunk"] is not None and s["one_chunk"] >= ONE_CHUNK_GAP]
    return sorted(out, key=lambda s: -s["one_chunk"])


def _plain_tick(value: float, _pos: Any = None) -> str:
    """A log axis's tick as a plain number, labelled at 1, 2, 3 and 5 of each decade."""
    if value <= 0:
        return ""
    lead = round(value / 10 ** math.floor(math.log10(value) + 1e-9))
    return f"{value:g}" if lead in (1, 2, 3, 5) else ""


def benefit_figure(rows: list[dict[str, str]], *, label: str = "",
                   labels: dict[str, str] | None = None) -> str:
    """One panel per member where sharding pays (a best wall-clock speedup of at least
    SHARDING_BENEFIT on two or more workers), on one snapshot's ``sharding.csv``: the wall-clock time of each
    configuration and the CPU time it spent (every worker thread), against the number
    of workers, with the coupled serial solve and the ideal, the serial time divided by
    the workers. The members it leaves out are in ``sharding_figure``."""
    series = [s for s in _sharding_series(rows) if s["best"] >= SHARDING_BENEFIT]
    series.sort(key=lambda s: -s["best"])
    n = max(len(series), 1)
    cols = min(n, 3)
    nrows = math.ceil(n / cols)
    with plt.rc_context(RC):
        fig, axes = plt.subplots(nrows, cols, figsize=(3.6 * cols, 3.2 * nrows + 0.5),
                                 layout="constrained", squeeze=False)
        flat = [ax for row in axes for ax in row]
        for ax in flat[len(series):]:
            ax.set_axis_off()
        if not series:
            ax = flat[0]
            ax.set_axis_on()
            ax.text(0.5, 0.5, f"no member reaches {SHARDING_BENEFIT:g}×", ha="center",
                    va="center", transform=ax.transAxes, fontsize=8, color="0.4")
            ax.set_xticks([])
            ax.set_yticks([])
            return _svg(fig)
        handles = []
        for i, (ax, s) in enumerate(zip(flat, series)):
            color = SERIES_COLORS[i % len(SERIES_COLORS)]
            top = max(s["workers"])
            xs = list(range(1, top + 1))
            serial = s["serial"]
            values = [v for v in s["wall"] + s["cpu"] if v] + ([serial] if serial else [])
            if serial:
                ideal = ax.plot(xs, [serial / w for w in xs], color="0.55", lw=0.9, ls=":",
                                zorder=1, label="ideal: serial ÷ workers")[0]
                line = ax.axhline(serial, color="0.55", lw=0.9, zorder=1,
                                  label="coupled serial solve")
                values.append(serial / top)
            wall = ax.plot(s["workers"], s["wall"], color=color, marker="o", lw=1.6, ms=5,
                           markeredgecolor="white", markeredgewidth=0.6, zorder=3,
                           label="wall clock")[0]
            cpu = ax.plot(s["workers"], s["cpu"], color=color, marker="s", lw=1.2, ms=4,
                          ls="--", markerfacecolor="white", zorder=3,
                          label="CPU, all workers")[0]
            if not handles:
                handles = [wall, cpu] + ([line, ideal] if serial else [])
            ax.set_yscale("log")
            ax.set_ylim(min(values) / 1.4, max(values) * 1.4)
            ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(_plain_tick))
            ax.yaxis.set_minor_formatter(matplotlib.ticker.FuncFormatter(_plain_tick))
            ax.set_xlim(0.7, top + 0.3)
            ax.set_xticks(xs)
            ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
            ax.set_xlabel("workers (parameter chunks)", fontsize=8)
            ax.set_ylabel("seconds", fontsize=8)
            best_at = next(w for w, v in zip(s["workers"], s["speedup"])
                           if w >= 2 and v == s["best"])
            name = (labels or {}).get(s["problem"], s["problem"])
            # The name has a line of its own: a long model id beside the parameter
            # count ran into the next panel's title.
            ax.set_title(f"({chr(97 + i)}) {name}\n{s['parameters']} parameters, best "
                         f"{s['best']:.1f}× on {best_at} workers ({s['setting']})",
                         fontsize=8, pad=5)
            ax.tick_params(labelsize=7)
            ax.grid(axis="y", which="major", color="0.9", lw=0.6)
            ax.set_axisbelow(True)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
        fig.legend(handles, [h.get_label() for h in handles], loc="outside lower center",
                   ncol=4, fontsize=7, frameon=False, handlelength=3.0)
        if label:
            fig.suptitle(label, fontsize=9)
    return _svg(fig)


def sharding_generated(published: Path | str, entries: list[dict[str, Any]], *,
                       labels: dict[str, str] | None = None) -> dict[Path, str]:
    """The sharding figures, from the newest snapshot's committed ``sharding.csv``
    (``entries`` as ``bench.sharding.index`` orders them): every member's speedup and
    efficiency, and the members where sharding pays; none without a snapshot.
    ``labels``: how the legends name each problem (its id where not given)."""
    if not entries:
        return {}
    published = Path(published)
    latest = entries[-1]
    rows = _read_csv(published / latest["csv"])
    b = latest.get("bngsim") or {}
    label = (f"bngsim {b.get('version')} ({str(b.get('build_commit'))[:12]}), "
             f"{latest.get('node_type') or 'no timing node'}")
    where = published / "sharding" / FIGURE_DIR
    return {where / SHARDING_FIGURE: sharding_figure(rows, label=label, labels=labels),
            where / SHARDING_BENEFIT_FIGURE: benefit_figure(rows, label=label, labels=labels)}


# The sweeps whose targeted partial build feeds the LAPACK routing figure.
LAPACK_SWEEPS = ("settings-ode-sbml", "settings-ode-net")


def available(published: Path | str, version: str | None = None) -> list[str]:
    """The sweep figures with data under ``published``, in FIGURES' order: those with
    a full sweep behind them, of bngsim ``version`` where it is given (the LAPACK
    routing figure, a targeted build)."""
    published = Path(published)
    out = []
    for name in FIGURES:
        if name == "lapack-routing.svg":
            found = any(_targeted_rows(published, s) for s in LAPACK_SWEEPS)
        else:
            found = any(_rows(published, s, version)
                        for s, f in FIGURE_FOR.items() if f == name)
        if found:
            out.append(name)
    return out


def generated(published: Path | str, version: str | None = None) -> dict[Path, str]:
    """Every sweep figure with data under ``published`` (``available``), as SVG text.

    With ``version``, a figure plots only that bngsim release's sweeps, as the
    results page's sweep table lists only them."""
    published = Path(published)
    if not (published / "sweeps").is_dir():
        return {}
    makers = {
        "legacy-parity.svg": _legacy,
        "bng3-parity.svg": _bng3,
        "rr-parity.svg": _rr,
        "copasi-parity.svg": _copasi,
        "scipy-parity.svg": _scipy,
        "amici-parity.svg": _amici,
        "network-free.svg": _network_free,
        "settings.svg": _settings,
        "lapack-routing.svg": _lapack,
        "structure.svg": _structure,
    }
    return {published / "sweeps" / FIGURE_DIR / name: makers[name](published, version)
            for name in available(published, version)}


# --------------------------------------------------------------------------- #
# Showcases (bench.showcase): figures in a study's own snapshot, from its tables
# --------------------------------------------------------------------------- #
# Each method keeps its hue and marker in both gradient figures, in this order: BNGsim's
# forward method (staggered, and sharded over cores), BNGsim's simultaneous corrector,
# AMICI's forward method, AMICI's adjoint method. Four of the validated slots above
# (CVD separation passes; contrast with white is below 3:1 for three, so each also has
# its marker, and the page's tables carry every value).
GRADIENT_ROWS = ("bngsim_gradient", "bngsim_simultaneous_gradient", "amici_gradient",
                 "amici_adjoint")
GRADIENT_STYLE = {row: (SERIES_COLORS[i], SERIES_MARKERS[i])
                  for i, row in enumerate(GRADIENT_ROWS)}


def _number_or_none(text: Any) -> float | None:
    try:
        x = float(text)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def _plain_axes(ax) -> None:
    ax.tick_params(labelsize=7)
    ax.grid(axis="y", which="major", color="0.9", lw=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def _line_kw(row: str) -> dict[str, Any]:
    color, marker = GRADIENT_STYLE[row]
    return dict(color=color, marker=marker, lw=1.5, ms=6, markeredgecolor="white",
                markeredgewidth=0.6, zorder=3)


def _empty(ax, text: str) -> None:
    ax.text(0.5, 0.5, text, ha="center", va="center", transform=ax.transAxes,
            fontsize=8, color="0.4")
    ax.set_xticks([])
    ax.set_yticks([])


def gradient_cost_figure(rows: list[dict[str, str]], names: dict[str, str], *,
                         label: str = "") -> str:
    """One log-log panel on a gradient study's ``gradient_cost.csv``: each method's
    seconds against the number of parameters, at the points that passed, with the 95%
    interval where the point was timed in rounds."""
    passed = [r for r in rows if r.get("outcome") == "PASS"]
    conditions = next((r["conditions"] for r in passed if r.get("conditions")), "")
    with plt.rc_context(RC):
        fig, ax = plt.subplots(figsize=(5.6, 4.4), layout="constrained")
        series = []
        for row in GRADIENT_ROWS:
            pts = sorted((int(r["n_p"]), _number_or_none(r["seconds"]),
                          _number_or_none(r.get("ci_low_s")), _number_or_none(r.get("ci_high_s")))
                         for r in passed if r["row"] == row
                         and _number_or_none(r["seconds"]) is not None)
            if pts:
                series.append((row, pts))
        if not series:
            _empty(ax, "no timed points")
            return _svg(fig)
        for row, pts in series:
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            low = [p[1] - p[2] if p[2] is not None else 0.0 for p in pts]
            high = [p[3] - p[1] if p[3] is not None else 0.0 for p in pts]
            ax.errorbar(xs, ys, yerr=[low, high], label=names.get(row, row), capsize=2,
                        elinewidth=0.8, **_line_kw(row))
        ax.set_xscale("log")
        ax.set_yscale("log")
        xs = sorted({p[0] for _, pts in series for p in pts})
        ax.set_xticks(xs, [f"{x:,}" for x in xs])
        ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
        ax.set_xlabel("number of parameters differentiated, $N_p$", fontsize=8)
        ax.set_ylabel(f"seconds over the {conditions} conditions" if conditions
                      else "seconds", fontsize=8)
        _plain_axes(ax)
        ax.legend(loc="upper left", fontsize=7, frameon=False)
        if label:
            fig.suptitle(label, fontsize=9)
    return _svg(fig)


def cores_figure(rows: list[dict[str, str]], *, label: str = "") -> str:
    """Two panels on a gradient study's ``cores.csv`` (one N_p): (a) the wall-clock
    seconds of BNGsim's sharded gradient against the number of cores, from its 1-core
    time, with the ideal (the 1-core time over the cores) and AMICI's adjoint on one
    core; (b) the CPU time summed over the cores, against the 1-core time."""
    done = sorted((r for r in rows if not r.get("not_combined")
                   and _number_or_none(r.get("sharded_s")) is not None),
                  key=lambda r: int(r["cores"]))
    n_ps = sorted({int(r["n_p"]) for r in done})
    with plt.rc_context(RC):
        fig, (ax_w, ax_c) = plt.subplots(1, 2, figsize=(10.5, 4.4), layout="constrained")
        if not done:
            for ax in (ax_w, ax_c):
                _empty(ax, "no combined core counts")
            return _svg(fig)
        done = [r for r in done if int(r["n_p"]) == n_ps[-1]]
        one = _number_or_none(done[0].get("one_core_s"))
        cores = [int(r["cores"]) for r in done]
        wall = [float(r["sharded_s"]) for r in done]
        core_s = [_number_or_none(r.get("sharded_core_s")) for r in done]
        xs_all = ([1] if one is not None else []) + cores
        bngsim = "BNGsim, forward (staggered), sharded"
        if one is not None:
            ax_w.plot(xs_all, [one / x for x in xs_all], color="0.55", lw=0.9, ls=":",
                      zorder=1)
            ax_w.text(xs_all[-1], one / xs_all[-1], "ideal ", fontsize=7, color="0.35",
                      ha="right", va="top")
        ax_w.plot(xs_all, ([one] if one is not None else []) + wall, label=bngsim,
                  **_line_kw("bngsim_gradient"))
        adj = [(c, _number_or_none(r.get("adjoint_s"))) for c, r in zip(cores, done)]
        adj = [(c, a) for c, a in adj if a is not None]
        if adj:
            ax_w.plot([c for c, _ in adj], [a for _, a in adj],
                      label="AMICI, adjoint (1 core)", **_line_kw("amici_adjoint"))
        ax_w.set_yscale("log")
        ax_w.set_ylabel("wall-clock seconds over the conditions", fontsize=8)
        ax_w.set_title("(a) Wall-clock time", fontsize=9, pad=5)
        pts = [(c, s) for c, s in zip(cores, core_s) if s is not None]
        if one is not None:
            ax_c.axhline(one, color="0.55", lw=0.9, ls=":", zorder=1)
            ax_c.text(xs_all[-1], one, "1 core ", fontsize=7, color="0.35",
                      ha="right", va="bottom")
        ax_c.plot(([1] if one is not None else []) + [c for c, _ in pts],
                  ([one] if one is not None else []) + [s for _, s in pts],
                  **_line_kw("bngsim_gradient"))
        adj_c = [(c, _number_or_none(r.get("adjoint_core_s"))) for c, r in zip(cores, done)]
        adj_c = [(c, a) for c, a in adj_c if a is not None]
        if adj_c:
            ax_c.plot([c for c, _ in adj_c], [a for _, a in adj_c],
                      **_line_kw("amici_adjoint"))
        top = max([s for _, s in pts] + ([one] if one is not None else []))
        ax_c.set_ylim(0.0, top * 1.15)
        ax_c.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(
            lambda v, _pos: f"{v:,.0f}"))
        ax_c.set_ylabel("CPU time summed over the cores (core-seconds)", fontsize=8)
        ax_c.set_title("(b) CPU time", fontsize=9, pad=5)
        for ax in (ax_w, ax_c):
            ax.set_xscale("log", base=2)
            ax.set_xticks(xs_all, [f"{x:,}" for x in xs_all])
            ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
            ax.set_xlabel(f"cores (N$_p$ = {n_ps[-1]:,})", fontsize=8)
            _plain_axes(ax)
        fig.legend(loc="outside lower center", ncol=2, fontsize=7, frameon=False)
        if label:
            fig.suptitle(label, fontsize=9)
    return _svg(fig)


__all__ = ["FIGURE_DIR", "FIGURES", "FIGURE_FOR", "GRADIENT_ROWS", "GRADIENT_STYLE",
           "ONE_CHUNK_GAP", "SHARDING_BENEFIT",
           "SHARDING_BENEFIT_FIGURE", "SHARDING_BENEFIT_TITLE", "SHARDING_FIGURE",
           "SHARDING_TITLE", "available", "benefit_figure", "cores_figure",
           "figure_for", "generated", "gradient_cost_figure", "one_chunk_gaps",
           "sharding_figure", "sharding_generated"]