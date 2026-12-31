"""What people have established about published results, read from a reviewed file.

    published/attributions.yaml

A verdict is arithmetic; who is wrong when two engines disagree is sometimes a finding
only a person can make, from evidence a reader can follow. This file holds those
findings, and ``bench publish --index`` applies them to every committed snapshot:

- ``diffs``: a DIFF the evidence puts on the reference engine or on a convention the
  engines differ in, for one (suite, problem, setting, reference) at the reference
  version it was established on. It applies only while that reference's version
  matches; otherwise the DIFF stands. Where the job's attributions would leave
  BNGsim with no reference agreeing (every reference that ran disagrees, each
  disagreement attributed), an entry applies only to the BNGsim versions it names
  (``bngsim``, the ones it was established on, matched on the version string alone;
  ``sole_evidence``): nothing else in the job then checks BNGsim, and without them a
  later BNGsim would be counted correct there whatever it returned. Agreement counts
  only from another tool (``is_external``): BNGsim's own engines and checks do not.
  The raw verdict is never changed: the row
  keeps ``status`` DIFF and the job its outcome; the summaries count it under
  "BNGsim correct", with the reason and the evidence beside it.
- ``issues``: upstream issues, each linked from the rows it explains (a reference's
  failure, or a BNGsim result), matched by engine, problem, setting, version and error
  text.
- ``harness``: a reference's failure our own harness caused (it ran the engine wrongly),
  matched the same way. It is not the engine's: it is kept off the reference-failure
  ledger and named as ours. An entry may also name one of the harness's own checks of
  BNGsim (``HARNESS_CHECKS``: the steady state's engine-free checks), for a DIFF that
  check scored wrongly: the check is our code, so its error is ours, not BNGsim's.
- ``screening``: reference-engine failures found while screening candidate members
  that were then left out, so the published suites, which avoid models the references
  fail on, do not hide them. Each names the model, the engine and version, what failed,
  and the evidence.

The module also classifies a correctness.csv row for people (``kind``, ``symptom``).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

FILE = "attributions.yaml"
SCHEMA = 1
NOT_FILED = "not filed yet"

# Who a disagreement is attributed to.
WRONG = ("reference", "convention")
# What a reference's failure is, for people (``kind``). ``timeout`` was the old
# word for ``too slow``; it is gone from the vocabulary, and a screening entry
# that still uses it is refused.
KINDS = ("crash", "did not converge", "too slow", "missing output", "wrong answer",
         "refuted", "DIFF (attributed)", "unsupported")
# Configurations the harness adds beyond an engine's default or the method a
# suite needs: AMICI's two direct Newton steady-state modes, and Catalyst.jl with
# the stiff solver an expert would choose. Their results are
# reported apart from the engine's headline totals (a suite's own settings, such
# as run_network's N_c or AMICI's adjoint, are not extra: the suite asks for them).
EXTRA_MODES = frozenset({"amici_newton", "amici_newton_only", "catalyst_fbdf"})

# The engine a row's name belongs to: a reference variant (run_network@nc=10,
# run_network_fd, fd_roadrunner, amici_adjoint, amici_gradient) is its engine's;
# BNGsim's own engines and checks (bngsim*, the PSA check against its own exact SSA,
# the steady state's engine-free checks) are BNGsim's.
FAMILIES = {"run_network_fd": "run_network", "fd_roadrunner": "roadrunner",
            "amici_adjoint": "amici", "amici_gradient": "amici",
            "roadrunner_central_fd": "roadrunner",
            "run_network_central_fd": "run_network",
            # The steady-state AMICI modes are one engine's configurations, so a
            # failure is AMICI's (collapsed with its other modes), not a new tool's.
            "amici_newton": "amici", "amici_newton_only": "amici",
            # SciPy on BNGsim's equations and SciPy on the harness's: one solver.
            "scipy_bngsim_rhs": "scipy",
            # Catalyst.jl's default solver and one expert setting: one tool.
            "catalyst_fbdf": "catalyst"}
BNGSIM_OWN = ("exact", "engine_free")
# Engines the harness no longer runs. Records written by earlier runs still carry them;
# the tables built from those records leave them out (``publish.snapshot_tables``).
# ``rulemonkey``: RuleMonkey's own driver (rm_driver), dropped because BNGsim's nf_exact
# is RuleMonkey, and a second copy at another version is no comparison.
RETIRED = ("rulemonkey",)
# The harness's own checks of BNGsim's answer, computed by our code with no engine: a
# ``harness`` entry may name one, for a DIFF the check got wrong (``harness_for``). A
# row of one is matched by its own name, not its family (BNGsim's).
HARNESS_CHECKS = ("engine_free",)
# What an issue cell says where no issue is filed yet but the failure needs checking
# before one can be: ``check: <what>``.
CHECK = "check: "
# Where a record's environment keeps each engine's version.
VERSION_KEYS = {"run_network": "bionetgen"}
# Each engine as people name it, with its version (and the wrapper it is driven
# through, where there is one).
LABELS = {"run_network": "run_network (BioNetGen {v})", "roadrunner": "libRoadRunner {v}",
          "copasi": "COPASI {v}", "amici": "AMICI {v}", "bng3": "BNG3 {v}", "nfsim": "NFsim {v}",
          "scipy": "SciPy {v}", "catalyst": "Catalyst.jl {v}", "bngsim": "BNGsim {v}"}


def family(engine: str | None) -> str:
    base = str(engine or "").split("@", 1)[0]
    if base.startswith("bngsim") or base in BNGSIM_OWN:
        return "bngsim"
    return FAMILIES.get(base, base)


def is_reference(engine: str | None) -> bool:
    return bool(engine) and family(engine) != "bngsim"


def is_external(engine: str | None) -> bool:
    """A reference engine that is another tool: not BNGsim's."""
    return is_reference(engine)


def engine_version(rec: dict[str, Any], engine: str) -> str | None:
    """The version of ``engine`` that ran in the job ``rec`` records, from its
    environment; COPASI's with the BASICO it is driven through, e.g. ``4.48.311
    (BASICO 0.92)``; a build that is not a release by its ``label`` (AMICI built
    from a fork's tag reports the release's version: ``env.amici_identity``), e.g.
    ``1.2.0 + backported fixes (wshlavacek/AMICI v1.2.0-bench.2, f9f0dfe3)``, never
    as the release."""
    fam = family(engine)
    d = (rec.get("environment") or {}).get(VERSION_KEYS.get(fam, fam)) or {}
    if not isinstance(d, dict) or d.get("version") is None:
        return None
    if "label" in d:
        return None if d["label"] is None else str(d["label"])
    v = str(d["version"])
    if fam == "copasi" and d.get("basico"):
        v += f" (BASICO {d['basico']})"
    return v


def bngsim_version(rec: dict[str, Any]) -> str | None:
    """The BNGsim version the job ``rec`` records ran, from its environment (what a
    ``diffs`` entry's ``bngsim`` is matched on)."""
    v = ((rec.get("environment") or {}).get("bngsim") or {}).get("version")
    return None if v is None else str(v)


def label(engine: str, version: str | None) -> str:
    """``libRoadRunner 2.11.0``, ``run_network (BioNetGen 2.9.3)``."""
    fam = family(engine)
    text = LABELS.get(fam, fam + " {v}").format(v=version or "(version not recorded)")
    return text


def _version_key(version: str | None) -> str:
    """The engine's own version, without the wrapper: ``4.48.311 (BASICO 0.92)`` ->
    ``4.48.311``. A build that is not a release keeps what it is, so it never matches
    an attribution of the release: ``1.2.0 + backported fixes (wshlavacek/AMICI ...)``
    -> ``1.2.0 + backported fixes``."""
    return str(version or "").split(" (", 1)[0]


# --------------------------------------------------------------------------- #
# The file
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Match:
    """Which rows an entry applies to: every field given must match (an empty one
    matches anything). ``error`` is a regular expression searched in the row's error."""
    engine: str = ""
    suites: tuple[str, ...] = ()
    problems: tuple[str, ...] = ()
    settings: tuple[str, ...] = ()
    versions: tuple[str, ...] = ()
    error: str = ""

    def matches(self, row: dict[str, Any]) -> bool:
        if self.engine and (_check(row.get("engine")) if self.engine in HARNESS_CHECKS
                            else family(row.get("engine"))) != self.engine:
            return False
        if self.suites and row.get("suite") not in self.suites:
            return False
        if self.problems and row.get("problem") not in self.problems:
            return False
        if self.settings and (row.get("setting") or "") not in self.settings:
            return False
        if self.versions and _version_key(row.get("engine_version")) not in self.versions:
            return False
        if self.error and not re.search(self.error, str(row.get("error") or "")):
            return False
        return True


@dataclass(frozen=True)
class Diff:
    """A reviewed DIFF. ``version`` is the reference's version it was established on;
    ``bngsim`` the BNGsim versions (a row's ``bngsim_version``, the version string
    alone: a build that reports a release's version is taken as that release) on
    which it may be a job's only evidence that BNGsim is correct (``sole_evidence``)."""
    suite: str
    problem: str
    setting: str
    engine: str
    version: str
    wrong: str
    reason: str
    evidence: str
    bngsim: tuple[str, ...] = ()

    def applies(self, row: dict[str, Any]) -> bool:
        return (row.get("suite") == self.suite and row.get("problem") == self.problem
                and (row.get("setting") or "") == self.setting
                and row.get("engine") == self.engine
                and _version_key(row.get("engine_version")) == self.version)


@dataclass(frozen=True)
class Issue:
    """An upstream issue. ``about`` is the engine it is filed about: a reference, whose
    rows it explains (``match.engine``), or ``bngsim``, whose result on a job it
    explains (every row of the jobs it matches)."""
    url: str
    summary: str
    about: str
    match: Match
    status: str = ""


@dataclass(frozen=True)
class Harness:
    reason: str
    evidence: str
    match: Match


@dataclass(frozen=True)
class Screening:
    suite: str
    problem: str
    model: str
    engine: str
    version: str
    kind: str
    symptom: str
    evidence: str
    link: str
    issue: str
    setting: str = "auto"


@dataclass(frozen=True)
class Notes:
    diffs: tuple[Diff, ...] = ()
    issues: tuple[Issue, ...] = ()
    harness: tuple[Harness, ...] = ()
    screening: tuple[Screening, ...] = field(default=())


class AttributionError(ValueError):
    """The attributions file is not as documented; the message says where."""


def _text(entry: dict[str, Any], key: str, where: str, *, required: bool = True) -> str:
    v = entry.get(key)
    if v is None or (isinstance(v, str) and not v.strip()):
        if required:
            raise AttributionError(f"{where}: `{key}` is required")
        return ""
    if not isinstance(v, (str, int, float)):
        raise AttributionError(f"{where}: `{key}` must be text")
    return " ".join(str(v).split())


def _list(entry: dict[str, Any], key: str, where: str) -> tuple[str, ...]:
    v = entry.get(key)
    if v is None:
        return ()
    if isinstance(v, (str, int, float)):
        return (str(v),)
    if not isinstance(v, list) or not all(isinstance(x, (str, int, float)) for x in v):
        raise AttributionError(f"{where}: `{key}` must be a list of names")
    return tuple(str(x) for x in v)


def _url(text: str, where: str) -> str:
    if not re.match(r"^https://\S+$", text):
        raise AttributionError(f"{where}: evidence must be a URL a reader can follow, "
                               f"not {text!r}")
    return text


def _match(entry: dict[str, Any], where: str) -> Match:
    m = Match(engine=_text(entry, "engine", where, required=False),
              suites=_list(entry, "suites", where), problems=_list(entry, "problems", where),
              settings=_list(entry, "settings", where), versions=_list(entry, "versions", where),
              error=_text(entry, "error", where, required=False))
    if m.error:
        try:
            re.compile(m.error)
        except re.error as exc:
            raise AttributionError(f"{where}: `error` is not a regular expression: {exc}") from exc
    if not (m.engine or m.problems or m.error):
        raise AttributionError(f"{where}: name an engine, problems or an error to match")
    return m


def parse(data: Any, where: str = FILE) -> Notes:
    if data is None:
        return Notes()
    if not isinstance(data, dict):
        raise AttributionError(f"{where}: expected a mapping")
    if data.get("schema", SCHEMA) != SCHEMA:
        raise AttributionError(f"{where}: schema {data.get('schema')!r}, expected {SCHEMA}")
    unknown = set(data) - {"schema", "diffs", "issues", "harness", "screening"}
    if unknown:
        raise AttributionError(f"{where}: unknown section(s) {sorted(unknown)}")

    def entries(section: str) -> list[tuple[str, dict[str, Any]]]:
        items = data.get(section) or []
        if not isinstance(items, list) or not all(isinstance(e, dict) for e in items):
            raise AttributionError(f"{where}: `{section}` must be a list of mappings")
        return [(f"{where} {section}[{i}]", e) for i, e in enumerate(items)]

    diffs = []
    for at, e in entries("diffs"):
        wrong = _text(e, "wrong", at)
        if wrong not in WRONG:
            raise AttributionError(f"{at}: `wrong` must be one of {WRONG}, not {wrong!r}")
        d = Diff(suite=_text(e, "suite", at), problem=_text(e, "problem", at),
                 setting=_text(e, "setting", at, required=False) or "auto",
                 engine=_text(e, "engine", at), version=_text(e, "version", at), wrong=wrong,
                 reason=_text(e, "reason", at), evidence=_url(_text(e, "evidence", at), at),
                 bngsim=_list(e, "bngsim", at))
        if not is_reference(d.engine):
            raise AttributionError(f"{at}: {d.engine!r} is BNGsim's own; only a reference's "
                                   "disagreement can be attributed")
        diffs.append(d)
    issues = []
    for at, e in entries("issues"):
        about = _text(e, "about", at)
        match = _match({**e, "engine": None if about == "bngsim" else about}, at)
        url = _text(e, "url", at, required=False)
        status = _text(e, "status", at, required=False)
        if bool(url) == bool(status):
            raise AttributionError(f"{at}: give an issue's `url`, or the `status` of one not "
                                   "filed yet (`check: ...`), not both")
        if status and not status.startswith(CHECK):
            raise AttributionError(f"{at}: `status` must start with {CHECK!r}")
        issues.append(Issue(url=_url(url, at) if url else "", status=status,
                            summary=_text(e, "summary", at), about=about, match=match))
    harness = []
    for at, e in entries("harness"):
        h = Harness(reason=_text(e, "reason", at),
                    evidence=_text(e, "evidence", at, required=False), match=_match(e, at))
        if not h.match.engine or not (is_reference(h.match.engine)
                                      or h.match.engine in HARNESS_CHECKS):
            raise AttributionError(f"{at}: name the reference engine the harness ran wrongly, "
                                   f"or the harness's own check ({', '.join(HARNESS_CHECKS)})")
        if h.match.engine in HARNESS_CHECKS and not h.match.versions:
            # The check's rows are BNGsim's: an entry for any version would set aside a
            # later BNGsim's DIFF there whatever it returned (as ``Diff.bngsim``).
            raise AttributionError(f"{at}: name the BNGsim versions (`versions`) the "
                                   f"{h.match.engine} entry was established on")
        harness.append(h)
    screening = []
    for at, e in entries("screening"):
        s = Screening(suite=_text(e, "suite", at), problem=_text(e, "problem", at),
                      model=_url(_text(e, "model", at), at), engine=_text(e, "engine", at),
                      version=_text(e, "version", at), kind=_text(e, "kind", at),
                      symptom=_text(e, "symptom", at), evidence=_text(e, "evidence", at),
                      link=_text(e, "link", at, required=False),
                      issue=_text(e, "issue", at, required=False) or NOT_FILED,
                      setting=_text(e, "setting", at, required=False) or "auto")
        if s.kind not in KINDS:
            raise AttributionError(f"{at}: `kind` must be one of {KINDS}, not {s.kind!r}")
        for url in filter(None, (s.link, s.issue if s.issue != NOT_FILED
                                 and not s.issue.startswith(CHECK) else "")):
            _url(url, at)
        screening.append(s)
    return Notes(tuple(diffs), tuple(issues), tuple(harness), tuple(screening))


def beside(problems_dir: Path | str) -> Notes:
    """The attributions of the repository whose problems are at ``problems_dir``
    (``<root>/problems`` beside ``<root>/published``), as the runner reads them."""
    return load(Path(problems_dir).parent / "published")


def load(published: Path | str) -> Notes:
    """The attributions under ``published`` (none when there is no file), with the
    upstream issues the repo's registry records (``bench.upstream``: upstream/filed.yaml
    beside published/), which replace any entry of this file with the same URL."""
    path = Path(published) / FILE
    notes = Notes()
    if path.exists():
        import yaml

        notes = parse(yaml.safe_load(path.read_text(encoding="utf-8")), str(path.name))
    return with_filed(notes, Path(published).parent)


def with_filed(notes: Notes, root: Path | str) -> Notes:
    """``notes`` with the issues filed under the repo ``root`` (upstream/filed.yaml):
    each entry that ``covers`` ledger rows becomes an ``Issue`` matched as this file's
    are (a comment's, linking the issue it is on); an entry of ``notes`` with the same
    URL is dropped."""
    from . import upstream

    filed = []
    for k, e in enumerate(upstream.load_filed(root)):
        if e.get("covers") is None:
            continue
        at = f"{upstream.DIR}/{upstream.FILED} filed[{k}]"
        about = str(e["about"])
        match = _match({**e["covers"], "engine": None if about == "bngsim" else about}, at)
        filed.append(Issue(url=_url(str(e["url"]).split("#", 1)[0], at), summary=" ".join(
            str(e.get("title") or "").split()), about=about, match=match))
    if not filed:
        return notes
    urls = {i.url for i in filed}
    kept = tuple(i for i in notes.issues if not i.url or i.url not in urls)
    return Notes(notes.diffs, kept + tuple(filed), notes.harness, notes.screening)


# --------------------------------------------------------------------------- #
# Applying it to a row
# --------------------------------------------------------------------------- #
def diff_for(notes: Notes, row: dict[str, Any]) -> Diff | None:
    """The attribution of a reference's DIFF row, if one applies at its version."""
    if row.get("status") != "DIFF" or row.get("refuted_by"):
        return None
    return next((d for d in notes.diffs if d.applies(row)), None)


def sole_evidence(notes: Notes, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """One job's annotated rows (``annotate``), with an attribution taken back where it
    would be the job's only evidence that BNGsim is correct and its entry does not name
    the BNGsim version the job ran (``Diff.bngsim``). That is the case when no
    reference that is another tool agrees (an ``ok`` row of ``is_external``: BNGsim's
    own engines and checks, ``bngsim_ssa``, ``exact@nc=...`` and ``engine_free`` are
    not) and every standing DIFF is
    attributed: nothing in the job then checks BNGsim, so an entry established on one
    BNGsim's result would count any later BNGsim correct there, whatever it returned.
    Its DIFF stands until someone looks again and names the versions the entry holds
    for."""
    if any(r.get("status") == "ok" and is_external(r.get("engine")) for r in rows):
        return rows
    diffs = [r for r in rows if r.get("status") == "DIFF" and not r.get("refuted_by")]
    if not diffs or any(r.get("attributed_to") not in WRONG for r in diffs):
        return rows
    drop = set()
    for r in diffs:
        d = diff_for(notes, r)
        if d is not None and str(r.get("bngsim_version") or "") not in d.bngsim:
            drop.add(id(r))
    return [{**r, "attributed_to": None, "attribution": None, "evidence": None}
            if id(r) in drop else r for r in rows]


def issues_for(notes: Notes, row: dict[str, Any]) -> list[Issue]:
    """The issues about the row's own engine that match it."""
    return [i for i in notes.issues if i.about != "bngsim" and i.match.matches(row)]


def bngsim_issues_for(notes: Notes, row: dict[str, Any]) -> list[Issue]:
    """The issues about BNGsim's result on the row's job."""
    return [i for i in notes.issues if i.about == "bngsim" and i.match.matches(row)]


def _check(engine: str | None) -> str:
    """A row's engine name without its variant (``engine_free``)."""
    return str(engine or "").split("@", 1)[0]


def harness_for(notes: Notes, row: dict[str, Any]) -> Harness | None:
    """Our harness's part in a reference's failure, or in a DIFF one of its own checks
    of BNGsim scored (``HARNESS_CHECKS``), if a reviewed entry says so."""
    if row.get("status") in (None, "", "ok", "not_applicable"):
        return None
    if not is_reference(row.get("engine")) and not (
            _check(row.get("engine")) in HARNESS_CHECKS and row.get("status") == "DIFF"):
        return None
    return next((h for h in notes.harness if h.match.matches(row)), None)


def annotate(notes: Notes, row: dict[str, Any]) -> dict[str, Any]:
    """A correctness.csv row with what the file says about it: ``attributed_to``
    (``reference``, ``convention``, or ``harness`` for a failure our harness caused),
    ``attribution`` (why), ``evidence`` (a link), ``issue`` (upstream issues about the
    row's engine) and ``bngsim_issue`` (about BNGsim's result on the job), each list
    space-separated."""
    out = dict(row)
    d = diff_for(notes, row)
    h = None if d else harness_for(notes, row)
    if d is not None:
        out.update(attributed_to=d.wrong, attribution=d.reason, evidence=d.evidence)
    elif h is not None:
        out.update(attributed_to="harness", attribution=h.reason, evidence=h.evidence or None)
    issues = issues_for(notes, row)
    out["issue"] = (" ".join(i.url for i in issues if i.url)
                    or next((i.status for i in issues if i.status), None))
    out["bngsim_issue"] = " ".join(i.url for i in bngsim_issues_for(notes, row)
                                   if i.url) or None
    return out


# --------------------------------------------------------------------------- #
# A row for people
# --------------------------------------------------------------------------- #
_MISSING = re.compile(r"KeyError: \"?\[(?P<names>[^\]]*)\] not in index")
_OFF_GRID = re.compile(r"output is not at the protocol's times: (?P<what>.*)")
_STATE = re.compile(r"^(OTHER_STATE|NOT_A_STEADY_STATE): ")
_OFF_MANIFOLD = re.compile(r"^OFF_MANIFOLD: ")
# A solver that ran and reported that it could not reach a result: not a crash.
_NONCONVERGENCE = re.compile(
    r"steady state not found|Jacobian matrix singular|failed to converge"
    r"|SteadyStateSolver failed|AMICI steady state failed"
    r"|AMICI simulation failed with status -1\b|step budget|too much work",
    re.I)


def is_extra_mode(row: dict[str, Any]) -> bool:
    """Whether ``row`` is a configuration the harness adds beyond the engine's
    default or the suite's required method (``EXTRA_MODES``). The setting must be
    the additive one: a suite that made such a mode its own required method would
    not be extra."""
    base = str(row.get("engine") or "").split("@", 1)[0]
    setting = row.get("setting")
    return base in EXTRA_MODES and (not setting or setting == "amici-direct")


def kind(row: dict[str, Any]) -> str | None:
    """What a reference's row says it got wrong, for people (``KINDS``), or None when
    it did not get anything wrong (it agreed, or the comparison does not apply)."""
    status = row.get("status") or ""
    err = str(row.get("error") or "")
    if status == "DIFF":
        if row.get("refuted_by"):
            return "refuted"
        return "DIFF (attributed)" if row.get("attributed_to") == "reference" else None
    if status == "timeout":
        return "too slow"
    if status == "n/a":
        return "unsupported"
    if status == "crash":
        if _MISSING.search(err) or _OFF_GRID.search(err):
            return "missing output"
        if _STATE.search(err) or _OFF_MANIFOLD.search(err):
            return "wrong answer"
        if _NONCONVERGENCE.search(err):
            return "did not converge"
        return "crash"
    return None


def subkind_text(k: str | None, text: str) -> str:
    """The kind of wrong answer in ``text`` (a row's error, or a screening
    finding's symptom), for the ledger's ``what`` column."""
    if k == "wrong answer":
        if _OFF_MANIFOLD.search(text) or "conservation law" in text:
            return "off the conservation laws"
        if re.match(r"^OTHER_STATE: ", text) or "unstable steady state" in text:
            return "a different steady state"
        if re.match(r"^NOT_A_STEADY_STATE: ", text) or "not a steady state" in text:
            return "not a steady state"
    if k == "DIFF (attributed)":
        low = text.lower()
        if "event" in low:
            return "event semantics"
        if "conservation law" in low:
            return "off the conservation laws"
        if "steady state" in low:
            return "steady state"
    return ""


def subkind(row: dict[str, Any]) -> str:
    """``subkind_text`` for a correctness.csv row, with its reviewed attribution."""
    text = f"{row.get('error') or ''} {row.get('attribution') or ''}"
    return subkind_text(kind(row), text)


# A job's scratch directory in a scrubbed error, which says nothing to a reader.
_SCRATCH = re.compile(r"\$TMPDIR/bench-job[-A-Za-z0-9_]*/(?:\S*/)?bin/")


def _first(text: str) -> str:
    line = (text or "").strip().splitlines()[0].strip() if (text or "").strip() else ""
    return _SCRATCH.sub("", line)


def symptom(row: dict[str, Any]) -> str:
    """One line saying what the reference did, from its row: the error, with what the
    harness saw where the error alone does not say it."""
    err = _first(str(row.get("error") or ""))
    k = kind(row)
    if k == "refuted":
        err_peak = row.get("max_err_over_peak")
        worst = f" (worst species off by {float(err_peak):.2g} of its peak)" if err_peak else ""
        return (f"disagrees with BNGsim{worst}; {', '.join(str(row['refuted_by']).split())} "
                "agree with BNGsim and disagree with it")
    if k == "DIFF (attributed)":
        return str(row.get("attribution") or "")
    if k == "missing output":
        m = _MISSING.search(err)
        if m:
            names = ", ".join(n.strip().strip("'\"") for n in m.group("names").split(","))
            via = (" BASICO's run_time_course" if family(row.get("engine")) == "copasi"
                   else "")
            return f"the time course{via} returned has no column for {names} ({err})"
        m = _OFF_GRID.search(err)
        return (f"the time course returned is not at the requested times: {m.group('what')}"
                if m else err)
    for prefix in ("TIMEOUT: ", "UNSUPPORTED: ", "RuntimeError: "):
        if err.startswith(prefix):
            err = err[len(prefix):]
    return err
