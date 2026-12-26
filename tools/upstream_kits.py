#!/usr/bin/env python3
"""Issue kits for the reference-engine failures the benchmarks find, one per root cause.

    python3 tools/upstream_kits.py plan              group the ledger's rows; write upstream/PLAN.md
    python3 tools/upstream_kits.py make GROUP        scaffold the kit upstream/GROUP/
    python3 tools/upstream_kits.py verify KIT        run the kit's repro on the pinned engine
    python3 tools/upstream_kits.py file KIT          print the gh command that files it
    python3 tools/upstream_kits.py body KIT          print the issue body that command posts
    python3 tools/upstream_kits.py record KIT URL    record the filed issue (upstream/filed.yaml)

The ledger is published/reference-failures.json (``bench publish --index``). Its rows are
grouped by root cause in upstream/groups.yaml (reviewed by hand: one group per engine and
failure mechanism, with its target repo and triage); a group that gets an issue (triage
bug or performance) gets a kit, upstream/<engine>/<slug>/: ISSUE.md (the draft), a repro
that uses the engine alone, requirements.txt and status.json. upstream/filed.yaml records
every filed issue; the ledger links each row to the issues that cover it. upstream/README.md
is the filing workflow.

Python's standard library is enough for every command but ``verify`` (which runs the
repro in the benchmark's environments on the cluster, or in the current Python with
``--local``). Nothing here writes to GitHub: ``file`` prints the command for you to run.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from bench import attribution, upstream  # noqa: E402  (both need only the standard library)

LEDGER = Path("published") / "reference-failures.json"
PLAN = "PLAN.md"
SECTIONS = ("published", "screening", "extra_modes", "bngsim_own")
# Where each kind of kit runs on the cluster (``verify``): the benchmark's own pixi
# environment (AMICI 1.3.0 since 2026-12-15, 1.2.0 with backported fixes before;
# COPASI 4.49.313 since main 61c1d7d), the AMICI worktree it was built in first, or
# BioNetGen's command line.
HOME = Path.home()
ENVS = {
    "bench": {"manifest": os.environ.get("UPSTREAM_KITS_BENCH_MANIFEST",
                                         str(HOME / "bngsim-benchmarks" / "pixi.toml"))},
    "amici-patched": {"manifest": os.environ.get("UPSTREAM_KITS_AMICI_MANIFEST",
                                                 str(HOME / "wt" / "amici-patched" / "pixi.toml")),
                      "missing": "pending patched AMICI"},
    "bng": {"manifest": os.environ.get("UPSTREAM_KITS_BENCH_MANIFEST",
                                       str(HOME / "bngsim-benchmarks" / "pixi.toml")),
            "BNGPATH": os.environ.get("UPSTREAM_KITS_BNGPATH", str(
                HOME / "wt" / "scratch" / "upstream-kits" / "bng-loader" / "BioNetGen-2.9.7"))},
    # A plain virtual environment with an engine release newer than the bench pins had
    # (COPASI 4.49.313 / BASICO 0.93, which the bench environment now pins too).
    "copasi-latest": {"python": os.environ.get("UPSTREAM_KITS_COPASI_PYTHON", str(
        HOME / "wt" / "scratch" / "upstream-kits" / "kits-copasi" / "venv-latest" / "bin"
        / "python")), "missing": "no COPASI 4.49.313 environment"},
}
CT = os.environ.get("UPSTREAM_KITS_CT", str(HOME / "wt" / "bin" / "ct"))
# Where a cluster run works (shared by the node it runs on; never a node-local /tmp).
SCRATCH = HOME / "wt" / "scratch" / "upstream-kits" / "run"
# The pinned engine each kind of kit's requirements start from (``make``).
BNG_RELEASE = ("https://github.com/RuleWorld/bionetgen/releases/tag/BioNetGen-2.9.7\n"
               "# (unpack the macOS tarball and set BNGPATH to its directory)\n")
REQUIREMENTS = {
    "amici": "amici==1.2.0\n",
    "copasi": "copasi-basico==0.93\npython-copasi==4.49.313\n",
    "roadrunner": "libroadrunner==2.12.0\n",
    "bngsim": "bngsim==0.18.0\n",
    "run_network": "# BioNetGen 2.9.7 (run_network 3.0): " + BNG_RELEASE,
    "nfsim": "# BioNetGen 2.9.7 (NFsim 2.0.3): " + BNG_RELEASE,
}
ENV_OF = {"run_network": "bng", "nfsim": "bng"}
KIT_NOTES = "<!-- kit notes"
INCLUDE = re.compile(r"^<!--\s*include\s+(\S+)\s*-->\s*$")
LANG = {".py": "python", ".sh": "sh", ".xml": "xml", ".net": "text", ".bngl": "text"}


class KitError(SystemExit):
    pass


def today() -> str:
    return _dt.date.today().isoformat()


# --------------------------------------------------------------------------- #
# The ledger, its rows and the groups
# --------------------------------------------------------------------------- #
def row_id(section: str, e: dict[str, Any]) -> str:
    """A ledger row's id: ``section:suite:problem:setting:engine:kind``."""
    return ":".join([section, e["suite"], e["problem"], e.get("setting") or "",
                     e["engine"], e["kind"]])


def row_text(section: str, e: dict[str, Any]) -> str:
    """What an ``error`` pattern is searched in: a snapshot row's error (as the ledger
    matches an issue), a screening finding's symptom."""
    if section in ("published", "extra_modes") or (
            section == "bngsim_own" and e.get("source") != "screening"):
        return str(e.get("error") or "")
    return str(e.get("symptom") or "")


def load_ledger(root: Path = ROOT) -> list[dict[str, Any]]:
    """Every row of the ledger, each with its ``section`` and ``id``."""
    path = root / LEDGER
    if not path.exists():
        raise KitError(f"{LEDGER} not found: run `bench publish --index` first")
    led = json.loads(path.read_text(encoding="utf-8"))
    rows = []
    for section in SECTIONS:
        for e in led.get(section) or []:
            rows.append({**e, "section": section, "id": row_id(section, e),
                         "text": row_text(section, e)})
    return rows


def is_unfiled(row: dict[str, Any]) -> bool:
    issue = row.get("issue") or [attribution.NOT_FILED]
    return issue == [attribution.NOT_FILED] or str(issue[0]).startswith(attribution.CHECK)


def _as_list(v: Any) -> list[str]:
    if v is None:
        return []
    return [str(x) for x in (v if isinstance(v, list) else [v])]


def matches(spec: dict[str, Any], row: dict[str, Any], *, about: str | None = None) -> bool:
    """Whether a group's ``match`` (or a filed issue's ``covers``, with its ``about``)
    takes a ledger row: every field given must match; ``error`` is a regular expression
    searched in the row's text."""
    engine = about if about is not None else spec.get("engine")
    if engine and engine != row["engine"]:
        return False
    for key, field in (("sections", "section"), ("suites", "suite"), ("problems", "problem"),
                       ("settings", "setting"), ("kinds", "kind")):
        want = _as_list(spec.get(key))
        if want and str(row.get(field) or "") not in want:
            return False
    versions = _as_list(spec.get("versions"))
    if versions and str(row.get("engine_version") or "").split(" ", 1)[0] not in versions:
        return False
    if spec.get("error") and not re.search(str(spec["error"]), row["text"]):
        return False
    return True


def load_groups(root: Path = ROOT) -> list[dict[str, Any]]:
    path = root / upstream.DIR / upstream.GROUPS
    if not path.exists():
        return []
    data = upstream.read(path) or {}
    groups = data.get("groups") or []
    seen = set()
    for g in groups:
        for key in ("id", "repo", "triage", "title"):
            if not g.get(key):
                raise KitError(f"{upstream.GROUPS}: group {g.get('id')!r} needs `{key}`")
        if g["triage"] not in upstream.TRIAGE:
            raise KitError(f"{upstream.GROUPS}: {g['id']}: triage must be one of "
                           f"{upstream.TRIAGE}, not {g['triage']!r}")
        if g["triage"] not in upstream.FILE_CLASSES and not g.get("reason"):
            raise KitError(f"{upstream.GROUPS}: {g['id']}: say why there is no issue "
                           "(`reason`)")
        if g["id"] in seen:
            raise KitError(f"{upstream.GROUPS}: {g['id']} given twice")
        seen.add(g["id"])
    return groups


def assign(rows: list[dict[str, Any]], groups: list[dict[str, Any]]
           ) -> tuple[dict[str, list[dict[str, Any]]], list[dict[str, Any]], dict[str, list[str]]]:
    """Each group's rows; the rows in no group; and the rows more than one group takes."""
    by_group: dict[str, list[dict[str, Any]]] = {g["id"]: [] for g in groups}
    loose, twice = [], {}
    for r in rows:
        takers = [g["id"] for g in groups if g.get("match") and matches(g["match"], r)]
        if not takers:
            loose.append(r)
        elif len(takers) > 1:
            twice[r["id"]] = takers
        for t in takers[:1]:
            by_group[t].append(r)
    return by_group, loose, twice


def filed_by_kit(root: Path = ROOT) -> dict[str, list[dict[str, Any]]]:
    out: dict[str, list[dict[str, Any]]] = {}
    for e in upstream.load_filed(root):
        if e.get("kit"):
            out.setdefault(str(e["kit"]), []).append(e)
    return out


# --------------------------------------------------------------------------- #
# Kits
# --------------------------------------------------------------------------- #
def kit_dir(kit: str, root: Path = ROOT) -> Path:
    if not re.match(r"^[a-z_]+/[a-z0-9][a-z0-9._-]*$", kit):
        raise KitError(f"a kit id is <engine>/<slug>, not {kit!r}")
    return root / upstream.DIR / kit


def read_status(kit: str, root: Path = ROOT) -> dict[str, Any]:
    path = kit_dir(kit, root) / "status.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def write_status(kit: str, status: dict[str, Any], root: Path = ROOT) -> None:
    path = kit_dir(kit, root) / "status.json"
    path.write_text(json.dumps(status, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def issue_parts(kit: str, root: Path = ROOT, *, plain: bool = False) -> tuple[str, str]:
    """The title of the kit's ISSUE.md and the body to post: the text after the title,
    without the trailing kit notes, with each ``<!-- include FILE -->`` line replaced by
    the file in a collapsed block (gh cannot attach files); ``plain``, for a tracker that
    shows text as it is, the file between two lines that name it."""
    d = kit_dir(kit, root)
    path = d / "ISSUE.md"
    if not path.exists():
        raise KitError(f"{path.relative_to(root)} not found")
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or not lines[0].startswith("# "):
        raise KitError(f"{path.relative_to(root)}: the first line is the title, `# ...`")
    title = lines[0][2:].strip()
    body: list[str] = []
    for line in lines[1:]:
        if line.startswith(KIT_NOTES):
            break
        m = INCLUDE.match(line)
        if m:
            inc = d / m.group(1)
            if not inc.is_file():
                raise KitError(f"{path.relative_to(root)}: includes {m.group(1)}, "
                               "which the kit does not have")
            text = inc.read_text(encoding="utf-8").rstrip("\n")
            if plain:
                body += [f"----- {m.group(1)} -----", text, f"----- end of {m.group(1)} -----"]
                continue
            fence = "````" if "```" in text else "```"
            body += [f"<details><summary>{m.group(1)}</summary>", "",
                     fence + LANG.get(inc.suffix, ""), text, fence, "", "</details>"]
        else:
            body.append(line)
    while body and not body[0].strip():
        body.pop(0)
    while body and not body[-1].strip():
        body.pop()
    return title, "\n".join(body) + "\n"


def _scaffold_issue(group: dict[str, Any], rows: list[dict[str, Any]], repro: str) -> str:
    models = sorted({f"{r['problem']} ({r['suite']})" for r in rows})
    return "\n".join([
        f"# {group['title']}",
        "",
        "TWO SENTENCES: what fails, and the smallest input that shows it.",
        "",
        "ENGINE VERSION (pip / release), Python 3.12, OS.",
        "",
        "## Repro",
        "",
        "STEPS, the smallest model or command that shows it. The whole script:",
        "",
        f"<!-- include {repro} -->",
        "",
        "## Expected",
        "",
        "EXPECTED.",
        "",
        "## Observed",
        "",
        "OBSERVED (the exact output).",
        "",
        "EVIDENCE: one or two sentences (what other engines give on the same input).",
        "",
        f"{KIT_NOTES} (not part of the issue; `tools/upstream_kits.py file` leaves this out)",
        "Ledger rows: " + "; ".join(models),
        "Searched for duplicates, DATE: QUERIES: RESULTS.",
        "-->",
        "",
    ])


def _scaffold_repro(engine: str) -> tuple[str, str]:
    if engine in ("run_network", "nfsim"):
        return "repro.sh", "\n".join([
            "#!/bin/sh",
            "# WHAT IT SHOWS. Needs BioNetGen 2.9.7: set BNGPATH to its directory.",
            "set -eu",
            'here=$(cd "$(dirname "$0")" && pwd)',
            ': "${BNGPATH:?set BNGPATH to the BioNetGen 2.9.7 directory}"',
            'echo "BioNetGen $(cat "$BNGPATH/VERSION")"',
            "# Fetch the pinned model and check its sha256, then run the engine as the job did.",
            'echo "REPRODUCED: ..."   # or NOT REPRODUCED: ...',
            "",
        ])
    return "repro.py", "\n".join([
        '"""WHAT IT SHOWS.',
        "",
        "    python -m pip install -r requirements.txt",
        "    python repro.py",
        '"""',
        "import hashlib",
        "import urllib.request",
        "from pathlib import Path",
        "",
        "HERE = Path(__file__).resolve().parent",
        "",
        "",
        "def fetch(url, sha256):",
        '    data = urllib.request.urlopen(url, timeout=120).read()',
        "    if hashlib.sha256(data).hexdigest() != sha256:",
        '        raise SystemExit(f"{url}: sha256 mismatch")',
        "    path = Path(url.rsplit('/', 1)[1])",
        "    path.write_bytes(data)",
        "    return path",
        "",
        "",
        "# print(ENGINE, VERSION) first; then run it as the job did; end with one of",
        '# print("REPRODUCED: ...") / print("NOT REPRODUCED: ...")',
        "",
    ])


def make(group_id: str, root: Path = ROOT) -> Path:
    """The kit for a group: missing files scaffolded, status.json's rows and covers
    synced from the group (its verification and filing kept)."""
    groups = {g["id"]: g for g in load_groups(root)}
    if group_id not in groups:
        raise KitError(f"no group {group_id!r} in {upstream.DIR}/{upstream.GROUPS}")
    g = groups[group_id]
    if g["triage"] not in upstream.FILE_CLASSES:
        raise KitError(f"{group_id} is triaged {g['triage']}: no issue, so no kit "
                       f"({g.get('reason')})")
    by_group, _, _ = assign(load_ledger(root), list(groups.values()))
    rows = by_group[group_id]
    engine = group_id.split("/", 1)[0]
    d = kit_dir(group_id, root)
    d.mkdir(parents=True, exist_ok=True)
    have = [p.name for p in d.iterdir()]
    repro = next((n for n in ("repro.py", "repro.sh") if n in have), None)
    if repro is None:
        repro, text = _scaffold_repro(engine)
        (d / repro).write_text(text, encoding="utf-8")
    if "ISSUE.md" not in have:
        (d / "ISSUE.md").write_text(_scaffold_issue(g, rows, repro), encoding="utf-8")
    if "requirements.txt" not in have:
        (d / "requirements.txt").write_text(REQUIREMENTS.get(engine, ""), encoding="utf-8")
    status = read_status(group_id, root)
    run = ["bash", repro] if repro.endswith(".sh") else ["python", "-I", repro]
    status = {
        "schema": 1, "kit": group_id, "engine": engine, "repo": g["repo"],
        "triage": g["triage"],
        "found_on": status.get("found_on") or (sorted({str(r.get("engine_version"))
                                                       for r in rows}) or [None])[0],
        "rows": [r["id"] for r in rows] or status.get("rows") or [],
        "covers": _covers(g) if g.get("match") else status.get("covers"),
        "verify": status.get("verify") or {"env": ENV_OF.get(engine, "bench"), "run": run},
        "confirmed": status.get("confirmed") or [],
        "filed": status.get("filed"),
        **{k: v for k, v in status.items() if k not in (
            "schema", "kit", "engine", "repo", "triage", "found_on", "rows", "covers",
            "verify", "confirmed", "filed")},
    }
    write_status(group_id, status, root)
    return d


def _covers(group: dict[str, Any]) -> dict[str, Any]:
    """A group's match as a filed issue's ``covers`` (the ledger matches it on engine,
    suites, problems, settings, versions and error)."""
    m = group.get("match") or {}
    out = {"about": group.get("about") or m.get("engine") or group["id"].split("/", 1)[0]}
    for k in upstream.COVER_KEYS:
        if m.get(k):
            out[k] = m[k]
    return out


# --------------------------------------------------------------------------- #
# verify
# --------------------------------------------------------------------------- #
def verify_command(kit: str, *, local: bool, minutes: int, root: Path = ROOT,
                   env_name: str | None = None
                   ) -> tuple[list[str] | None, dict[str, str], str | None]:
    """The command that runs the kit's repro (in its own environment, or ``env_name``),
    its environment, and why it cannot run (an environment not built yet), if it
    cannot."""
    status = read_status(kit, root)
    v = status.get("verify") or {}
    run = list(v.get("run") or ["python", "-I", "repro.py"])
    d = kit_dir(kit, root)
    script = d / run[-1]
    run = run[:-1] + [str(script)]
    env_name = env_name or v.get("env") or "bench"
    env = ENVS.get(env_name)
    if env is None:
        raise KitError(f"{kit}: unknown verify env {env_name!r} (one of {sorted(ENVS)})")
    extra = {k: env[k] for k in ("BNGPATH",) if k in env}
    if local:
        if run[0] == "python":
            run[0] = sys.executable
        return run, extra, None
    where = env.get("python") or env["manifest"]
    if not Path(where).exists():
        return None, extra, env.get("missing") or f"no {env_name} environment"
    prefix = [CT, "-t", str(minutes), "-p", os.environ.get("UPSTREAM_KITS_PARTITION", "scaling")]
    if env.get("python"):
        return prefix + [env["python"], *run[1:]], extra, None
    pixi = ["pixi", "run", "--manifest-path", env["manifest"], "--frozen"]
    sets = [f"{k}={v}" for k, v in extra.items()]  # argv, not a shell line
    if sets:
        return prefix + ["env", *sets, *pixi, *run], extra, None
    return prefix + pixi + run, extra, None


def outcome(output: str) -> tuple[str | None, bool | None, str]:
    """The version a repro names on its first line, whether its last verdict line says
    the failure reproduced, and that line."""
    lines = [ln for ln in output.splitlines() if ln.strip()
             and not ln.lstrip().startswith(("WARN ", "ct: "))]
    version = lines[0].strip() if lines else None
    for ln in reversed(lines):
        s = ln.strip()
        if s.startswith("NOT REPRODUCED"):
            return version, False, s
        if s.startswith("REPRODUCED"):
            return version, True, s
    return version, None, lines[-1].strip() if lines else ""


def verify(kit: str, *, local: bool = False, minutes: int = 30, root: Path = ROOT,
           workdir: Path | None = None, env_name: str | None = None) -> dict[str, Any]:
    cmd, extra, missing = verify_command(kit, local=local, minutes=minutes, root=root,
                                         env_name=env_name)
    status = read_status(kit, root)
    if not status:
        raise KitError(f"{kit}: no status.json; run `make` first")
    if cmd is None:
        entry = {"version": None, "date": today(), "reproduced": None, "summary": missing}
    else:
        work = Path(workdir or os.environ.get("UPSTREAM_KITS_WORK") or (
            SCRATCH if not local and SCRATCH.parent.is_dir() else tempfile.mkdtemp(prefix="kit-")))
        work = work / kit.replace("/", "__")
        work.mkdir(parents=True, exist_ok=True)
        env = {**os.environ, **extra}
        print("$", " ".join(shlex.quote(c) for c in cmd), f"(in {work})", flush=True)
        proc = subprocess.run(cmd, cwd=work, env=env, capture_output=True, text=True)
        output = proc.stdout + proc.stderr
        (work / "verify.out").write_text(output, encoding="utf-8")
        sys.stdout.write(output)
        version, reproduced, line = outcome(proc.stdout or output)
        entry = {"version": version, "date": today(),
                 "env": "local" if local else (env_name or (status.get("verify") or {}).get("env")
                                               or "bench"),
                 "platform": "local" if local else "Linux x86_64 compute node (ct)",
                 "reproduced": reproduced,
                 "summary": line if proc.returncode == 0 or reproduced is not None
                 else f"exit {proc.returncode}: {line}"}
    status.setdefault("confirmed", []).append(entry)
    write_status(kit, status, root)
    return entry


# --------------------------------------------------------------------------- #
# record, file
# --------------------------------------------------------------------------- #
def record(kit: str, url: str, *, date: str | None = None, title: str | None = None,
           existing: bool = False, root: Path = ROOT) -> dict[str, Any]:
    """Add the filed issue to upstream/filed.yaml (and the kit's status.json), so the
    next ``bench publish --index`` links it from every ledger row the kit covers.
    ``existing``: an issue someone else already filed about the same root cause, linked
    instead of filing a duplicate."""
    repo = upstream.repo_of(url)
    if repo is None:
        raise KitError(f"{url!r} is not a GitHub issue or issue-comment URL, or a bug in "
                       f"{sorted(upstream.TRACKERS)}")
    path = root / upstream.DIR / upstream.FILED
    entries = upstream.load_filed(root) if path.exists() else []
    if any(e["url"] == url for e in entries):
        raise KitError(f"{url} is already recorded in {upstream.DIR}/{upstream.FILED}")
    status = read_status(kit, root)
    groups = {g["id"]: g for g in load_groups(root)}
    if not status and kit not in groups:
        raise KitError(f"no kit or group {kit!r}")
    want = status.get("repo") or groups.get(kit, {}).get("repo")
    if want and want != repo:
        raise KitError(f"{kit} is for {want}, but {url} is in {repo}")
    if title is None:
        try:
            title = issue_parts(kit, root)[0]
        except KitError:
            title = groups.get(kit, {}).get("title", "")
    covers = status.get("covers")
    if covers is None and kit in groups and groups[kit].get("match"):
        covers = _covers(groups[kit])
    entry: dict[str, Any] = {
        "url": url, "repo": repo,
        "kind": "existing" if existing else "comment" if "#issuecomment-" in url else "issue",
        "date": date or today(), "kit": kit, "title": title,
    }
    if covers:
        entry["about"] = covers["about"]
        entry["covers"] = {k: v for k, v in covers.items() if k != "about"}
    rows = status.get("rows")
    if rows is None and kit in groups:
        by_group, _, _ = assign(load_ledger(root), list(groups.values()))
        rows = [r["id"] for r in by_group[kit]]
    if rows:
        entry["rows"] = rows
    text = path.read_text(encoding="utf-8") if path.exists() else _filed_header()
    if not text.endswith("\n"):
        text += "\n"
    text += "\n".join(upstream.dump_value([entry], 2)) + "\n"
    upstream.filed_entries(upstream.parse_text(text, str(path)))  # it still reads
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    if status:
        if existing:
            status["existing_issue"] = url
        else:
            status["filed"] = {"url": url, "date": entry["date"], "kind": entry["kind"]}
        write_status(kit, status, root)
    if (root / LEDGER).exists() and groups:
        write_plan(root)
    return entry


def _filed_header() -> str:
    return "\n".join([
        "# Upstream issues and comments filed about what the benchmarks found: the",
        "# registry `bench publish --index` reads to link each ledger row",
        "# (published/reference-failures.md) to the issues that cover it.",
        "#",
        "# Written by `python3 tools/upstream_kits.py record <kit> <url>`; see README.md.",
        "# Each entry: url, repo, kind (issue | comment | existing: filed by someone",
        "# else about the same cause, linked instead of a duplicate), date, kit (the group in",
        "# groups.yaml, and its kit dir if it has one), title; about (the engine) and",
        "# covers (the rows it explains, matched like attributions.yaml's issues: suites,",
        "# problems, settings, versions, error), and rows (their ids when recorded).",
        "# A comment covers rows as the issue it is on. Values are JSON literals.",
        "schema: 1",
        "filed:",
        "",
    ])


def file_command(kit: str, root: Path = ROOT) -> str:
    """The command that files the kit's issue, or posts it as a comment on the issue its
    status.json names (``post_as.comment_on``); ``body`` makes the text it posts."""
    status = read_status(kit, root)
    if not status:
        raise KitError(f"{kit}: no status.json")
    title, _ = issue_parts(kit, root)
    tool = "python3 tools/upstream_kits.py"
    tracker = upstream.TRACKERS.get(status["repo"])
    if tracker:
        return "\n".join([
            f"# {status['repo']} is {tracker['name']}, not GitHub: file it by hand (log in first).",
            f"# 1. Open {tracker['new']}",
            f"# 2. Summary: {title}",
            f"# 3. Description: paste what this prints: {tool} body --plain {kit}",
            f"# 4. Then: {tool} record {kit} https://{status['repo']}/show_bug.cgi?id=<number>",
        ])
    on = (status.get("post_as") or {}).get("comment_on")
    if on:
        m = re.search(r"/(?:issues|pull)/(\d+)$", on)
        if not m or upstream.repo_of(on) != status["repo"]:
            raise KitError(f"{kit}: post_as.comment_on must be an issue of {status['repo']}")
        return f"{tool} body {kit} | gh issue comment {m.group(1)} -R {status['repo']} --body-file -"
    return (f"{tool} body {kit} | gh issue create -R {status['repo']} "
            f"--title {shlex.quote(title)} --body-file -")


def file_warnings(kit: str, root: Path = ROOT) -> list[str]:
    status = read_status(kit, root)
    out = []
    if status.get("filed"):
        out.append(f"already filed: {status['filed']['url']}")
    last = (status.get("confirmed") or [None])[-1]
    if last is None:
        out.append("not verified yet (`verify`)")
    elif last.get("reproduced") is False:
        out.append(f"did NOT reproduce on {last.get('version')} ({last.get('date')})")
    elif last.get("reproduced") is None:
        out.append(f"verification incomplete: {last.get('summary')}")
    _, body = issue_parts(kit, root)
    for word in ("TWO SENTENCES", "ENGINE VERSION", "EXPECTED.", "OBSERVED (", "STEPS,",
                 "EVIDENCE:"):
        if word in body:
            out.append(f"ISSUE.md still has the placeholder {word!r}")
    return out


# --------------------------------------------------------------------------- #
# plan
# --------------------------------------------------------------------------- #
def group_status(g: dict[str, Any], rows: list[dict[str, Any]],
                 filed: dict[str, list[dict[str, Any]]], root: Path = ROOT) -> str:
    own = [e for e in filed.get(g["id"], []) if e.get("kind") != "existing"]
    known = [e for e in filed.get(g["id"], []) if e.get("kind") == "existing"]
    out = []
    if own:
        out.append("filed: " + ", ".join(f"[{_short(e['url'])}]({e['url']}) "
                                         f"({e.get('date')})" for e in own))
    if known:
        out.append("already reported upstream: " + ", ".join(
            f"[{_short(e['url'])}]({e['url']})" for e in known))
    if own or (known and not kit_dir(g["id"], root).is_dir()):
        return "; ".join(out)
    if known:
        # A kit beside an existing issue adds to it (a comment): say how far it got.
        return "; ".join(out + [_kit_status(g, root)])
    if rows and not any(is_unfiled(r) for r in rows):
        return "filed (linked in the ledger): " + ", ".join(sorted({
            u for r in rows for u in r.get("issue") or [] if u.startswith("http")}))
    if g["triage"] not in upstream.FILE_CLASSES:
        return f"no issue: {g['reason']}"
    return _kit_status(g, root)


def _kit_status(g: dict[str, Any], root: Path = ROOT) -> str:
    status = read_status(g["id"], root) if kit_dir(g["id"], root).is_dir() else {}
    if not status:
        return "no kit yet"
    last = (status.get("confirmed") or [None])[-1]
    if last is None:
        return f"[kit]({g['id']}/), not verified yet"
    if last.get("reproduced") is None:
        return f"[kit]({g['id']}/), {last.get('summary')}"
    word = "reproduced" if last["reproduced"] else "did NOT reproduce"
    todo = "to post as a comment" if (status.get("post_as") or {}).get("comment_on") else "to file"
    return f"[kit]({g['id']}/), {word} on {last.get('version')} ({last.get('date')}): {todo}"


def _cell(text: str) -> str:
    return " ".join(str(text).split()).replace("|", "\\|")


def _short(url: str) -> str:
    repo = upstream.repo_of(url) or ""
    num = re.search(r"/(?:issues|pull)/(\d+)|show_bug\.cgi\?id=(\d+)", url)
    tail = " (comment)" if "#issuecomment-" in url else ""
    return f"{repo}#{(num.group(1) or num.group(2)) if num else '?'}{tail}"


def plan_text(root: Path = ROOT) -> tuple[str, list[str]]:
    """upstream/PLAN.md, and what is wrong with the grouping (a row in no group or in
    two)."""
    rows = load_ledger(root)
    groups = load_groups(root)
    by_group, loose, twice = assign(rows, groups)
    filed = filed_by_kit(root)
    problems = [f"row in no group: {r['id']}" for r in loose]
    problems += [f"row in more than one group: {rid} ({', '.join(gs)})"
                 for rid, gs in twice.items()]
    n_unfiled = sum(is_unfiled(r) for r in rows)
    lines = [
        "# Upstream issues: the plan",
        "",
        "Generated by `python3 tools/upstream_kits.py plan` from the ledger "
        "([published/reference-failures.json](../published/reference-failures.json)), "
        f"[{upstream.GROUPS}]({upstream.GROUPS}) and [{upstream.FILED}]({upstream.FILED}); "
        "do not edit. How to file one: [README.md](README.md).",
        "",
        f"{len(rows)} ledger rows, {n_unfiled} of them with no issue filed yet, in "
        f"{len(groups)} groups, one per root cause. Triage: *bug* and *performance* get an "
        "issue and a kit; *expected-behavior* (how the engine is meant to behave), *ours* "
        "(our adapter's or harness's doing), *fixed-in-current* (the failure was on a "
        "superseded version and the current one passes) and *needs-check* say why not.",
        "",
        "| group | target repo | triage | rows | status |",
        "|---|---|---|--:|---|",
    ]
    for g in groups:
        rs = by_group.get(g["id"], [])
        lines.append(f"| {g['id']}: {_cell(g['title'])} | {g['repo']} | {g['triage']} | "
                     f"{len(rs)} | {_cell(group_status(g, rs, filed, root))} |")
    lines += ["", "## Rows by group", ""]
    for g in groups:
        rs = by_group.get(g["id"], [])
        if not rs:
            continue
        lines.append(f"- **{g['id']}**: " + "; ".join(
            f"{r['problem']} ({r['suite']}, {r.get('setting') or '-'}, {r['kind']}, "
            f"{r['engine']} {r.get('engine_version')})" for r in rs))
    others = [e for e in upstream.load_filed(root) if str(e.get("kit") or "") not in
              {g["id"] for g in groups}]
    if others:
        lines += ["", "## Also filed", "",
                  "Issues and comments about what the benchmarks found that cover no "
                  "reference-engine failure in the ledger.", ""]
        lines += [f"- [{_short(e['url'])}]({e['url']}) ({e.get('date')}): {e.get('title')}"
                  for e in others]
    if problems:
        lines += ["", "## Not grouped", ""] + [f"- {p}" for p in problems]
    return "\n".join(lines) + "\n", problems


def write_plan(root: Path = ROOT) -> list[str]:
    text, problems = plan_text(root)
    (root / upstream.DIR / PLAN).write_text(text, encoding="utf-8")
    return problems


# --------------------------------------------------------------------------- #
# The command line
# --------------------------------------------------------------------------- #
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="upstream_kits", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan", help="group the ledger's rows; write upstream/PLAN.md")
    p = sub.add_parser("make", help="scaffold a group's kit")
    p.add_argument("group")
    p = sub.add_parser("verify", help="run a kit's repro on the pinned engine")
    p.add_argument("kit")
    p.add_argument("--local", action="store_true", help="run it here, in this Python")
    p.add_argument("--minutes", type=int, default=30)
    p.add_argument("--env", choices=sorted(ENVS),
                   help="run it in this environment instead of the kit's own")
    p = sub.add_parser("record", help="record a filed issue in upstream/filed.yaml")
    p.add_argument("kit")
    p.add_argument("url")
    p.add_argument("--date")
    p.add_argument("--existing", action="store_true",
                   help="an issue someone else filed about the same cause: link it instead")
    p = sub.add_parser("file", help="print the gh command that files a kit's issue")
    p.add_argument("kit")
    p = sub.add_parser("body", help="print the issue body that command posts")
    p.add_argument("kit")
    p.add_argument("--plain", action="store_true",
                   help="the repro as plain text, for a tracker that is not GitHub")
    a = ap.parse_args(argv)
    if a.cmd == "plan":
        problems = write_plan()
        print(f"wrote {upstream.DIR}/{PLAN}")
        for line in problems:
            print("  " + line)
        return 1 if problems else 0
    if a.cmd == "make":
        d = make(a.group)
        print(f"kit: {d.relative_to(ROOT)}/ (fill in ISSUE.md and the repro, then `verify`)")
        return 0
    if a.cmd == "verify":
        e = verify(a.kit, local=a.local, minutes=a.minutes, env_name=a.env)
        print(f"{a.kit}: reproduced={e['reproduced']} on {e['version']}: {e['summary']}")
        if (ROOT / LEDGER).exists() and load_groups():
            write_plan()
        return 0
    if a.cmd == "record":
        e = record(a.kit, a.url, date=a.date, existing=a.existing)
        print(f"recorded {e['url']} for {a.kit} in {upstream.DIR}/{upstream.FILED}")
        print("next: `pixi run bench publish --index --offline` if you have the bench env "
              "(else the next publish links it), then commit upstream/ (and published/) "
              "and push")
        return 0
    if a.cmd == "file":
        for w in file_warnings(a.kit):
            print(f"# warning: {w}", file=sys.stderr)
        print(file_command(a.kit))
        return 0
    if a.cmd == "body":
        sys.stdout.write(issue_parts(a.kit, plain=a.plain)[1])
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
