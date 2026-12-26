"""The published results as one self-contained HTML file: ``published/results.html``.

The same comparisons as the Markdown pages (``bench.present``), from the same snapshots,
in one file a reader can download and open in any browser: no network access, no
external script, style or font. Without JavaScript every table and figure is there;
with it, a table sorts by any column and the speed tables switch between the two costs.
Pointing at a number gives what is behind it (the models of a median, a time's
interval and setup costs).

Links go to the repository on GitHub, so they work wherever the file is opened.
"""

from __future__ import annotations

import re
from html import escape
from pathlib import Path
from typing import Any

from . import present as P
from . import summary as S

REPO = "https://github.com/lanl/bngsim-benchmarks"
BLOB = f"{REPO}/blob/main/published/"

CSS = """
:root{color-scheme:light;--bg:#f9f9f7;--surface:#fcfcfb;--ink:#0b0b0b;--ink2:#52514e;
--mute:#898781;--line:#e1e0d9;--axis:#c3c2b7;--band:#f3f2ee;--fast:#2a78d6;--slow:#e34948;
--link:#1c5cab}
@media (prefers-color-scheme:dark){:root{color-scheme:dark;--bg:#0d0d0d;--surface:#1a1a19;
--ink:#f0efec;--ink2:#c3c2b7;--line:#2c2c2a;--axis:#383835;--band:#232322;--fast:#3987e5;
--slow:#e66767;--link:#86b6ef}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
font:15px/1.5 system-ui,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif}
main{max-width:1280px;margin:0 auto;padding:24px 20px 60px}
h1{font-size:26px;margin:0 0 6px}h2{font-size:20px;margin:36px 0 8px;
padding-top:8px;border-top:1px solid var(--line)}h3{font-size:16px;margin:22px 0 6px}
p{margin:8px 0;max-width:80ch}a{color:var(--link)}
.lead{font-size:17px}.mute{color:var(--mute)}.ink2{color:var(--ink2)}
nav{position:sticky;top:0;background:var(--bg);padding:8px 0;margin:12px 0;
border-bottom:1px solid var(--line);z-index:2}nav a{margin-right:16px}
.callout{background:var(--surface);border:1px solid var(--line);border-left:4px solid
var(--fast);padding:10px 14px;margin:14px 0;max-width:80ch}
table{border-collapse:collapse;background:var(--surface);margin:10px 0 6px;
font-variant-numeric:tabular-nums}
th,td{border-bottom:1px solid var(--line);padding:5px 10px;vertical-align:top}
th{text-align:left;font-weight:600;color:var(--ink2);white-space:nowrap;
border-bottom:1px solid var(--axis)}
th.sort{cursor:pointer}th.sort:after{content:" ↕";color:var(--mute);font-weight:400}
td.n{text-align:right;white-space:nowrap}td.c{text-align:center}
td.s{min-width:140px;border-left:3px solid transparent}td.s .top{white-space:nowrap}
td.s.fast{border-left-color:var(--fast)}td.s.slow{border-left-color:var(--slow)}
td.s small,td.suite small,td.n small{display:block;color:var(--ink2);font-size:13px}
td.suite{min-width:190px;max-width:240px}td.suite a{font-weight:600}tr.foot td{border-top:1px solid var(--axis);
background:var(--band)}.wrap{overflow-x:auto}
.toggle{margin:8px 0}.toggle select{font:inherit;padding:3px 6px;margin-right:12px;
border:1px solid var(--axis);background:var(--surface);color:var(--ink);border-radius:4px}.toggle button{font:inherit;padding:4px 12px;margin-right:6px;
border:1px solid var(--axis);background:var(--surface);color:var(--ink);border-radius:4px;
cursor:pointer}.toggle button[aria-pressed=true]{border-color:var(--fast);
box-shadow:inset 0 -2px 0 var(--fast)}
details{margin:10px 0}summary{cursor:pointer;font-weight:600}
figure{margin:12px 0;overflow-x:auto}svg.plot{max-width:100%;height:auto;
background:#fff}figcaption{color:var(--ink2);font-size:13px;
max-width:80ch}dl{max-width:85ch}dt{font-weight:600;margin-top:10px}dd{margin:2px 0 0 0}
.note{color:var(--ink2);font-size:14px}
"""

JS = """
document.querySelectorAll('table.sortable').forEach(function(t){
  var heads=t.tHead?t.tHead.rows[0].cells:[];
  Array.prototype.forEach.call(heads,function(th,i){
    th.classList.add('sort');th.title='Sort by this column';
    th.addEventListener('click',function(){
      var body=t.tBodies[0],rows=Array.prototype.slice.call(body.rows);
      var foot=rows.filter(function(r){return r.classList.contains('foot')});
      rows=rows.filter(function(r){return !r.classList.contains('foot')});
      var dir=th.dataset.dir==='asc'?-1:1;th.dataset.dir=dir===1?'asc':'desc';
      function key(r){var c=r.cells[i];if(!c)return '';var v=c.dataset.v;
        return v!==undefined&&v!==''?parseFloat(v):c.textContent.trim().toLowerCase()}
      rows.sort(function(a,b){var x=key(a),y=key(b);
        if(typeof x==='number'&&typeof y==='number')return (x-y)*dir;
        if(typeof x==='number')return -1;if(typeof y==='number')return 1;
        return x<y?-dir:x>y?dir:0});
      rows.concat(foot).forEach(function(r){body.appendChild(r)});
    });
  });
});
(function(){
  var sel=document.getElementById('base');
  var buttons=document.querySelectorAll('.toggle button');
  if(!buttons.length)return;
  // ?base=amici opens that view, so a link can point at it.
  var want=new URLSearchParams(location.search).get('base');
  if(sel&&want&&sel.querySelector('option[value="'+want+'"]'))sel.value=want;
  var state={b:sel?sel.value:'bngsim',m:buttons[0].dataset.m};
  function show(){
    buttons.forEach(function(x){x.setAttribute('aria-pressed',
      x.dataset.m===state.m?'true':'false')});
    document.querySelectorAll('[data-base]').forEach(function(el){
      el.hidden=el.dataset.base!==state.b});
    document.querySelectorAll('[data-measure]').forEach(function(el){
      el.hidden=el.dataset.measure!==state.m});
  }
  buttons.forEach(function(x){x.addEventListener('click',function(){
    state.m=x.dataset.m;show()})});
  if(sel)sel.addEventListener('change',function(){state.b=sel.value;show();
    if(history.replaceState){var u=new URL(location.href);u.searchParams.set('base',state.b);
      history.replaceState(null,'',u)}});
  show();
})();
"""


def _url(target: str) -> str:
    """A link of a Markdown page, as a URL that works wherever the HTML is opened."""
    if re.match(r"^[a-z]+://", target) or target.startswith("#"):
        return target
    if target.startswith("../"):
        return f"{REPO}/blob/main/{target[3:]}"
    return BLOB + target


def inline(text: str) -> str:
    """The Markdown this package writes in a sentence, as HTML: links, bold, code."""
    out, pos = [], 0
    pattern = re.compile(r"\[([^\]]+)\]\(([^)\s]+)(?: \"[^\"]*\")?\)|\*\*([^*]+)\*\*|`([^`]+)`")
    for m in pattern.finditer(text):
        out.append(escape(text[pos:m.start()]))
        if m.group(1) is not None:
            out.append(f'<a href="{escape(_url(m.group(2)))}">{inline(m.group(1))}</a>')
        elif m.group(3) is not None:
            out.append(f"<strong>{escape(m.group(3))}</strong>")
        else:
            out.append(f"<code>{escape(m.group(4))}</code>")
        pos = m.end()
    out.append(escape(text[pos:]))
    return "".join(out)


def _p(text: str, cls: str = "") -> str:
    return f'<p{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>{inline(text)}</p>'


def _table(header: list[str], rows: list[list[str]], *, align: str = "",
           sortable: bool = True, foot: list[str] | None = None) -> str:
    """A table of cells already in HTML; ``align``: l, r (numbers) or c per column."""
    def td(c: str, a: str) -> str:
        if c.startswith("<td"):
            return c
        return f'<td class="{ {"r": "n", "c": "c"}.get(a, "")}">{c}</td>'.replace(' class=""', "")

    al = align or "l" * len(header)
    head = "".join(f"<th>{h}</th>" for h in header)
    body = "".join("<tr>" + "".join(td(c, al[i] if i < len(al) else "l")
                                    for i, c in enumerate(r)) + "</tr>" for r in rows)
    if foot:
        body += '<tr class="foot">' + "".join(td(c, al[i] if i < len(al) else "l")
                                             for i, c in enumerate(foot)) + "</tr>"
    cls = ' class="sortable"' if sortable else ""
    return f'<div class="wrap"><table{cls}><thead><tr>{head}</tr></thead><tbody>{body}' \
           '</tbody></table></div>'


def _speed_td(s: P.Summary | None, column: str = "") -> str:
    if not s:
        return "<td></td>"
    if not s.n:
        return ('<td class="s"><small>no time to compare</small>'
                + "".join(f"<small>{escape(n)}</small>" for n in P.notes_of(s)) + "</td>")
    kind = {"faster": "fast", "slower": "slow"}.get(P.direction(s.median), "")
    tip = "; ".join(f"{n}: {P.ratio(r)}" for n, r in zip(s.names, s.ratios))
    rng = f" [{P.ratio(s.low)}, {P.ratio(s.high)}]" if s.n > 1 else ""
    miss = "".join(f"<small>{escape(n)}</small>" for n in P.notes_of(s))
    return (f'<td class="s {kind}" data-v="{s.median:.6g}" title="{escape(tip)}">'
            f"<span class=\"top\"><strong>{P.ratio(s.median)}</strong>{rng}</span>"
            f"<small>faster on {s.faster} of {s.n}</small>{miss}</td>")


def _speed_matrix(groups: list[P.Group], measure: str, base: str = P.BNGSIM) -> str:
    """One row per comparison ``base`` is in, one column per other simulator, each cell
    that simulator's time over ``base``'s."""
    rows_of = [g for g in groups if measure in g.measures and base in g.participants
               and any(g.summary(measure, c, base) for c in g.participants if c != base)]
    columns = [c for c in P.NAMES if c != base and any(
        c in g.participants and g.summary(measure, c, base) for g in rows_of)]
    rows = [[f'<td class="suite"><a href="#{escape(g.key)}">{escape(g.title)}</a>'
             f"<small>{escape(g.what)}</small></td>",
             *(_speed_td(g.summary(measure, c, base)) if c in g.participants else "<td></td>"
               for c in columns)] for g in rows_of]
    return _table(["suite", *(P.NAMES[c] for c in columns)], rows)


def _time_td(t: P.Time | None, best: float | None) -> str:
    if t is None:
        return '<td class="n">–</td>'
    if t.seconds is not None and t.state in ("", "wrong answer", "not judged"):
        text = escape(P.duration(t.seconds))
        if t.usable and best is not None and t.seconds == best:
            text = f"<strong>{text}</strong>"
        if t.state == "wrong answer":
            text += " ✗"
        elif t.state == "not judged":
            text += " (not judged)"
        tip = f' title="{escape(t.detail)}"' if t.detail else ""
        return f'<td class="n" data-v="{t.seconds:.6g}"{tip}>{text}</td>'
    return f'<td class="n mute">{escape(t.state or "not measured")}</td>'


def _detail_tables(g: P.Group) -> str:
    out = []
    for m in g.measures:
        title, meaning = P.MEASURES[m]
        rows = []
        for line in g.lines:
            times = [line.bngsim.get(m), *((line.refs.get(c) or {}).get(m) for c in g.columns)]
            usable = [t.seconds for t in times if t is not None and t.usable]
            best = min(usable) if len(usable) > 1 else None
            name = escape(line.label)
            if line.link:
                name = f'<a href="{escape(line.link)}" title="{escape(line.problem)}">{name}</a>'
            if line.sub:
                name += f", {escape(line.sub)}"
            rows.append([name, *(_time_td(t, best) for t in times)])
        foot = ["<strong>BNGsim speedup</strong>", "<td></td>",
                *(_speed_td(g.summary(m, c)) for c in g.columns)]
        what = (f"({escape(g.unit_for(m))})" if g.capability == "fit"
                else f"({escape(meaning)}, {escape(g.unit_for(m))})")
        out.append(f"<h4>{'Time' if g.capability == 'fit' else escape(title)} "
                   f"<span class=\"mute\">{what}</span></h4>"
                   + _table(["model", g.label(P.BNGSIM), *(g.label(c) for c in g.columns)],
                            rows,
                            align="l" + "r" * (1 + len(g.columns)), foot=foot))
    return "".join(out)


def _sweeps(comps: list[P.SweepComparison]) -> str:
    rows = []
    for c in comps:
        kind = {"faster": "fast", "slower": "slow"}.get(P.direction(c.median), "")
        rows.append([f'<a href="{escape(BLOB + c.snapshot)}/summary.md">{escape(c.sweep)}</a>',
                     f'<td class="suite">{escape(P.COLUMNS[c.column])}'
                     f"<small>{escape(c.what)}</small></td>",
                     f'<td class="n" data-v="{c.n}">{c.n} of {c.models}'
                     f"<small>{escape(c.corpus)}</small></td>",
                     f'<td class="s {kind}" data-v="{c.median:.6g}"><span class="top"><strong>'
                     f"{P.ratio(c.median)}</strong> [{P.ratio(c.p10)}, {P.ratio(c.p90)}]</span></td>",
                     f'<td class="n" data-v="{c.faster / c.n:.4f}">'
                     f"{escape(P.share(c.faster, c.n))}</td>",
                     f'<td class="note">{escape(c.excluded_text)}</td>'])
    return _table(["sweep", "compared with", "models compared",
                   "BNGsim speedup: median [10th, 90th percentile]", "BNGsim faster on",
                   "not compared, and why"], rows)


def _short(m: re.Match[str]) -> str:
    """An attribute's coordinates to 0.01 pt, a hundredth of what a screen shows."""
    return re.sub(r"-?\d+\.\d{3,}",
                  lambda n: f"{float(n.group(0)):.2f}".rstrip("0").rstrip("."), m.group(0))


def _plot(svg: str, prefix: str, label: str = "") -> str:
    """A sweep figure (matplotlib's SVG file) as an ``<svg>`` element to put in the page:
    without the XML prolog and metadata, every id prefixed and its style scoped to it, so
    that no two figures on the page share an id and none restyles the page; its points'
    coordinates to 0.01 pt, so that the page stays small."""
    svg = re.sub(r'\b(?:d|x|y)="[^"]*"', _short, svg)
    svg = re.sub(r"^\s*<\?xml[^>]*\?>\s*", "", svg)
    svg = re.sub(r"^<!DOCTYPE[^>]*>\s*", "", svg)
    svg = re.sub(r"\s*<metadata>.*?</metadata>", "", svg, count=1, flags=re.S)
    svg = re.sub(r'\bid="([^"]+)"', lambda m: f'id="{prefix}-{m.group(1)}"', svg)
    svg = re.sub(r'(\bhref=")#([^"]+)"', lambda m: f'{m.group(1)}#{prefix}-{m.group(2)}"', svg)
    svg = re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{prefix}-{m.group(1)})", svg)
    svg = re.sub(r"(<style\b[^>]*>)(.*?)(</style>)",
                 lambda m: m.group(1) + _scoped(m.group(2), prefix) + m.group(3), svg,
                 flags=re.S)
    label = f' aria-label="{escape(label)}"' if label else ""
    return re.sub(r"^<svg\b", f'<svg id="{prefix}" class="plot" role="img"{label}',
                  svg.strip(), count=1)


def _scoped(css: str, prefix: str) -> str:
    """A figure's style sheet with every selector inside ``#prefix``: matplotlib's
    ``*{stroke-linejoin: round}`` would otherwise apply to the whole page. A CDATA
    wrapper is kept; an at-rule is refused, as it could not be scoped this way."""
    cdata = re.fullmatch(r"\s*<!\[CDATA\[(.*)\]\]>\s*", css, flags=re.S)
    body = cdata.group(1) if cdata else css
    if "@" in body:
        raise ValueError(f"cannot scope the at-rule in a figure's style sheet: {body!r}")

    def rule(m: re.Match[str]) -> str:
        # A comma inside parentheses (``:is(a, b)``) does not separate selectors.
        selectors = [x.strip() for x in re.split(r",(?![^()]*\))", m.group(2))]
        return m.group(1) + ", ".join(f"#{prefix} {x}" for x in selectors) + "{"

    scoped = re.sub(r"(^|\})\s*([^{}]+?)\s*\{", rule, body)
    return f"<![CDATA[{scoped}]]>" if cdata else scoped


def report(idx: dict[str, Any], published: Path | None, snaps: dict[Path, S.Snapshot],
           groups: list[P.Group], comps: list[P.SweepComparison], version: str | None,
           hidden: list[str], forest: str, pages: dict[str, str],
           sweep_figures: list[tuple[str, str, list[str]]] = (),
           sweeps_page: bool = False) -> str:
    """The HTML report; ``pages`` are the Markdown pages it links to. ``sweep_figures``
    are the figures of the sweeps compared, each its file name (``plots.FIGURES``), its
    SVG and the sweeps it plots, shown under their table; ``sweeps_page`` says there are
    sweeps at all, so that sweeps.md is linked."""
    suites = [e for e in idx.get("suites") or [] if e.get("shown")]
    shown = idx.get("shown_release") or {}
    nodes = "; ".join(n.replace(" | ", ", ") for n in shown.get("node_types") or [])
    builds = ", ".join(shown.get("builds") or [])
    title = f"BNGsim benchmark results: bngsim {version}" if version else \
        "BNGsim benchmark results"
    b = [f"<h1>{escape(title)}</h1>"]
    if version:
        b.append(_p(f"Results for **bngsim {version}**" + (f" (build `{builds}`)" if builds
                                                           else "")
                    + ", compared with the other simulators that can run the same models: "
                    "BioNetGen (run_network, NFsim and BioNetGen 3), libRoadRunner, COPASI "
                    "and AMICI." + (f" Every time was measured on one type of computer: "
                                    f"{nodes}." if nodes else ""), "lead"))
    b.append(_p(P.status_sentence(idx, version).replace(
        f"[{P.STATUS_PAGE}]({P.STATUS_PAGE})", f"[the status page]({P.STATUS_PAGE})"),
        "ink2"))
    if hidden:
        b.append(_p(f"We have not yet run {S._join(hidden)} with bngsim {version}, so "
                    f"{'its results are' if len(hidden) == 1 else 'their results are'} not "
                    "shown.", "ink2"))
    if comps or sweeps_page:
        b.append(_p(P.sweeps_pointer(comps, "#sweeps")))
    key = P.key_rows(idx, groups)
    if key:
        b.append(_p("BioNetGen comes in several programs, and BNGsim has two network-free "
                    "methods, so every table names each one the same way:")
                 + _table(["name on these pages", "version", "what it is", "how it is timed"],
                          [[escape(c) for c in r] for r in key], sortable=False)
                 + _p(P.NOT_RUN, "note"))
    nav = [("correctness", "Correctness"), ("speed", "Speed"),
           *([("sweeps", "Sweeps")] if comps else []), ("suites", "Suites, model by model"),
           ("glossary", "Glossary")]
    b.append("<nav>" + "".join(f'<a href="#{a}">{t}</a>' for a, t in nav) + "</nav>")
    if suites:
        b += ['<h2 id="correctness">Correctness</h2>',
              _p(P._correctness_lead(suites), "lead"), _p(P.JUDGING),
              _table(P.SIMULATOR_HEADER,
                     [[inline(c) for c in r] for r in P._simulator_rows(
                         idx.get("simulators") or [])], align="llrrrrr"),
              _p("Failed to finish counts a crash, a solver that reported it could not "
                 "converge, and a run that exceeded its time limit. Unsupported means the "
                 "simulator, or our code for running it, cannot run that model faithfully. "
                 f"Every failure of another simulator is listed in [{S.REFERENCE_FAILURES}]"
                 f"({S.REFERENCE_FAILURES}).", "note")]
    if groups:
        from . import figures

        bases = [x for x in P.NAMES if any(x in g.participants for g in groups)]
        measures = [m for m in P.MEASURES if any(m in g.measures for g in groups)]
        b += ['<h2 id="speed">Speed</h2>',
              '<div class="toggle"><label for="base">Compare against: </label>'
              '<select id="base">' + "".join(
                  f'<option value="{x}">{escape(P.NAMES[x])}</option>' for x in bases)
              + '</select> <span role="group" aria-label="Which cost">'
              + "".join(f'<button type="button" data-m="{m}">{escape(P.MEASURES[m][0])}'
                        "</button>" for m in measures) + "</span></div>"]
        for x in bases:
            who = P.NAMES[x]
            # Without JavaScript only BNGsim's view shows; the selector shows the others.
            part = [f'<div data-base="{x}"{"" if x == P.BNGSIM else " hidden"}>',
                    f'<div class="callout">{inline(P.how_to_read(x))}</div>']
            if x != P.BNGSIM:
                part.append(_p(f"The suites were chosen to test BNGsim: {who} is compared "
                               "here on the models of those suites it ran, so two simulators "
                               "other than BNGsim may share only a few models.", "note"))
            for m in measures:
                t, meaning = P.MEASURES[m]
                extra = ("BNGsim compiles each ODE model to machine code before its first "
                         "run. On a small model, run once, that costs more than it saves, "
                         "and a simulator that does not compile can finish first; the "
                         "compiled code pays off when the model is run again."
                         if m == P.ONCE else
                         "What a fit or a parameter scan repeats. Each time is the median of "
                         "repeated runs after one run that is not timed.")
                part.append(f'<section data-measure="{m}"><h3>{escape(t)} '
                            f'<span class="mute">({escape(meaning)})</span></h3>'
                            + _p(P.tally_sentence(groups, m, base=x))
                            + _speed_matrix(groups, m, x) + _p(extra, "note") + "</section>")
            svg = forest if x == P.BNGSIM else figures.forest(groups, comps, x)
            if svg:
                part.append("<figure>" + svg + "<figcaption>Each dot is one case (a model, or "
                            "a model in one setting); the diamond is the median; dots right of "
                            f"the 1× line are cases where {escape(who)} was faster. Point at a "
                            "dot or a diamond for its numbers.</figcaption></figure>")
            part.append("</div>")
            b.append("".join(part))
    if comps:
        from . import plots

        b += [f'<h2 id="sweeps">{escape(P.SWEEPS_HEADING)}</h2>',
              _p("A sweep runs BNGsim and one other simulator on every model of a large "
                 "collection, such as BioModels, and compares the repeat-run times of the "
                 "models on which they agreed. The brackets give the 10th and 90th "
                 "percentiles of the ratios: 80% of the models lie between them. The last "
                 "column says how many models were not compared, and why, BNGsim's own "
                 "failures first. Sweeps are not counted in the correctness totals."),
              _sweeps(comps)]
        if sweep_figures:
            b.append(_p(P.SWEEP_FIGURES_LEAD + (f" {P.START_UP}" if {
                "legacy-parity.svg", "network-free.svg"} & {f[0] for f in sweep_figures}
                else "")))
        for name, svg, names in sweep_figures:
            # A figure's ids keep their prefix when another figure is added.
            b.append("<figure>" + _plot(svg, f"f{list(plots.FIGURES).index(name)}",
                                        plots.FIGURES[name])
                     + f"<figcaption><strong>{escape(plots.FIGURES[name])}.</strong>"
                     + (f" Sweep{'s' if len(names) != 1 else ''}: "
                        f"{escape(S._join(names))}." if names else "")
                     + "</figcaption></figure>")
        b.append(_p(f"[{P.SWEEPS_PAGE}]({P.SWEEPS_PAGE}) has every sweep, each with its "
                    "figure, how many of its models agreed, and its data."))
    if groups:
        b.append('<h2 id="suites">Suites, model by model</h2>')
        b.append(_p("Every time below is one number: the fastest in each row in bold, a ✗ "
                    "for the time of a wrong answer (never compared). Point at a time for "
                    "how it was measured. A cell without a time says why: too slow (did not "
                    "finish within the time limit), crash, unsupported, withheld, or – (the "
                    "simulator does not apply)."))
        labels = idx.get("labels") or {}
        for g in groups:
            entry = next((e for e in suites if e["suite"] == g.suite), {})
            notes = "".join(_p(n, "note") for n in g.notes)
            corr = ""
            if published is not None and entry and g is next(
                    x for x in groups if x.suite == g.suite):
                snap = snaps.get(Path(published) / entry["snapshot"]) or \
                    S.read_snapshot(Path(published) / entry["snapshot"])
                rows = P.correctness_table(snap, labels)
                corr = ("<details><summary>Correctness of every simulator on these models"
                        "</summary>" + _md_table(rows) + "</details>")
            b.append(f'<section id="{escape(g.key)}"><h3>{escape(g.title)}: {escape(g.what)}'
                     "</h3>" + _p(S.DESCRIPTIONS.get(g.suite, "") + " Full record: "
                                  f"[{g.snapshot.split('/', 1)[-1]}]({g.snapshot}/{S.README}).")
                     + _detail_tables(g) + notes + corr + "</section>")
    b.append('<h2 id="glossary">Glossary</h2><dl>' + "".join(
        f"<dt>{escape(t)}</dt><dd>{inline(d)}</dd>" for t, d in P.GLOSSARY) + "</dl>")
    b.append(_p(f"Generated by `bench publish --index` from the published results in "
                f"[{REPO}]({REPO}); the same numbers are in [index.json](index.json), the "
                "per-model times in each suite's timing.csv, and "
                "[docs/published_format.md](../docs/published_format.md) describes the "
                "files.", "mute"))
    return ("<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f"<title>{escape(title)}</title>\n<style>{CSS.strip()}</style>\n</head>\n<body>\n"
            "<main>\n" + "\n".join(b) + "\n</main>\n<script>" + JS.strip()
            + "</script>\n</body>\n</html>\n")


def _md_table(lines: list[str]) -> str:
    """A Markdown table this package wrote (``summary._table``), as HTML."""
    def cells(line: str) -> list[str]:
        parts = re.split(r"(?<!\\)\|", line.strip())[1:-1]
        return [p.strip().replace("\\|", "|") for p in parts]

    header = cells(lines[0])
    aligns = "".join({"---": "l", "--:": "r", ":-:": "c"}.get(a, "l")
                     for a in cells(lines[1]))
    rows = [[inline(c) for c in cells(r)] for r in lines[2:]]
    return _table([escape(h) for h in header], rows, align=aligns)
