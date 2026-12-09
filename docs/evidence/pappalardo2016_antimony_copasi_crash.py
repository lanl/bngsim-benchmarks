"""Pappalardo 2016 (BIOMD0000000666) through Antimony: COPASI's import of the job's SBML.

Run from a checkout of this repository, in its environment:

    pixi run python docs/evidence/pappalardo2016_antimony_copasi_crash.py [TRIES]

It builds the SBML that ode-antimony's job hands COPASI, the way the harness does: the
pinned file (``bench fetch`` downloads it) to Antimony (``ode.sbml_to_antimony``) and back
to SBML (``ode.antimony_to_sbml``, what ``CopasiAntimony`` writes to model.xml). It checks
that SBML's sha256 against the one the published 0.19.0 record holds. Then it imports it
with COPASI in TRIES fresh processes (48 by default), each with
``CDataModel.importSBMLFromString`` and nothing else, beside variants that change only the
model's history:

- the pinned file as published;
- the job's SBML with no creators;
- the job's SBML with its first creator only;
- the job's SBML with its creators rewritten in vCard 3.0 form, the published file's form
  (names, email and organisation kept).

It prints each file's creators (those of its SBML model history, the first rdf:RDF in the
model's annotation) and how each process ended. The crash comes and goes, and how often
changes from one batch of processes to the next, so a batch with no crash shows nothing.
This process never imports COPASI: on macOS, libantimony's loadAntimonyString dies of a bus
error in a process that has imported COPASI.
"""

import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from bench import env, fetch, specs  # noqa: E402
from bench.capabilities import ode  # noqa: E402

SPEC = ROOT / "problems" / "core" / "pi3k_akt_mapk_melanoma_pappalardo2016_antimony.yaml"
RECORD = (ROOT / "published" / "ode-antimony" / "bngsim-0.19.0-a8bc81b4e217" / "jobs" / "ode"
          / "pi3k_akt_mapk_melanoma_pappalardo2016_antimony" / "bngsim-vs-roadrunner-copasi-amici"
          / "auto" / "correctness.json")
IMPORT = ("import sys, COPASI\n"
          "dm = COPASI.CRootContainer.addDatamodel()\n"
          "ok = dm.importSBMLFromString(sys.stdin.read())\n"
          "sys.exit(0 if ok else 3)\n")
VCARD3 = 'xmlns:vCard="http://www.w3.org/2001/vcard-rdf/3.0#"'
RDF = re.compile(r"<rdf:RDF\b.*?</rdf:RDF>", re.S)
BAG = re.compile(r"(<dcterms:creator>\s*<rdf:Bag>)(.*?)(</rdf:Bag>\s*</dcterms:creator>)", re.S)
LI = re.compile(r"<rdf:li\b.*?</rdf:li>", re.S)


def recorded_sha256() -> set[str]:
    """The sha256 of the SBML libantimony wrote, as the 0.19.0 record holds it."""
    out: set[str] = set()

    def walk(x):
        if isinstance(x, dict):
            if "antimony_seconds" in x and "sbml_sha256" in x:
                out.add(x["sbml_sha256"])
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)

    walk(json.loads(RECORD.read_text(encoding="utf-8")))
    return out


def creators(sbml: str) -> str:
    """The form and number of the creators in the model history: the first rdf:RDF in the
    model's own annotation (a file COPASI wrote has a second, in COPASI's annotation)."""
    m = RDF.search(sbml, sbml.index("<annotation>", sbml.index("<model ")))
    history = m.group(0) if m else ""
    v4 = history.count("<vCard4:family-name>")
    v3 = history.count("<vCard:Family>")
    return ", ".join(f"{n} in {form}" for n, form in ((v4, "vCard 4"), (v3, "vCard 3.0")) if n) \
        or "none"


def with_creators(sbml: str, edit) -> str:
    """``sbml`` with the model's creator list (one Bag; libantimony writes one) edited."""
    bags = BAG.findall(sbml)
    if len(bags) != 1:
        raise SystemExit(f"expected one creator Bag in the job's SBML, found {len(bags)}")
    return BAG.sub(lambda m: m.group(1) + edit(LI.findall(m.group(2))) + m.group(3), sbml)


def as_vcard3(li: str) -> str:
    """One vCard 4 creator (``rdf:li``) in vCard 3.0 form."""
    def field(tag):
        m = re.search(rf"<vCard4:{tag}>(.*?)</vCard4:{tag}>", li, re.S)
        return m.group(1) if m else None

    out = ('<rdf:li rdf:parseType="Resource"><vCard:N rdf:parseType="Resource">'
           f'<vCard:Family>{field("family-name") or ""}</vCard:Family>'
           f'<vCard:Given>{field("given-name") or ""}</vCard:Given></vCard:N>')
    if field("hasEmail"):
        out += f'<vCard:EMAIL>{field("hasEmail")}</vCard:EMAIL>'
    if field("organization-name"):
        out += ('<vCard:ORG rdf:parseType="Resource">'
                f'<vCard:Orgname>{field("organization-name")}</vCard:Orgname></vCard:ORG>')
    return out + "</rdf:li>"


def vcard3_creators(sbml: str) -> str:
    out = with_creators(sbml, lambda lis: "".join(as_vcard3(li) for li in lis))
    if VCARD3 not in out:  # declare the vCard 3.0 prefix on the model's rdf:RDF
        out = re.sub(r"<rdf:RDF\b", f"<rdf:RDF {VCARD3}", out, count=1)
    return out


def imports(sbml: str, tries: int) -> dict[str, int]:
    """How ``tries`` fresh processes ended importing ``sbml``."""
    out: dict[str, int] = {}
    for _ in range(tries):
        r = subprocess.run([sys.executable, "-I", "-c", IMPORT], input=sbml, text=True,
                           capture_output=True)
        key = ("ok" if r.returncode == 0 else f"signal {-r.returncode}" if r.returncode < 0
               else f"import failed (exit {r.returncode})")
        out[key] = out.get(key, 0) + 1
    return out


def main() -> None:
    tries = int(sys.argv[1]) if len(sys.argv) > 1 else 48
    problem = specs.load(SPEC)
    pinned = fetch.model_file(problem.source, ROOT / ".cache")
    with tempfile.TemporaryDirectory() as td:
        ant = Path(td) / "model.ant"
        ant.write_text(ode.sbml_to_antimony(pinned), encoding="utf-8")
        job = ode.antimony_to_sbml(ant)
    sha = hashlib.sha256(job.encode("utf-8")).hexdigest()
    recorded = recorded_sha256()
    version = subprocess.run([sys.executable, "-I", "-c",
                              "import COPASI; print(COPASI.CVersion.VERSION.getVersion())"],
                             capture_output=True, text=True).stdout.strip()
    print(f"COPASI {version}, libantimony {env.antimony_identity().get('version')}")
    print(f"the job's SBML: sha256 {sha[:16]}..., "
          f"{'the same as' if sha in recorded else 'NOT the same as'} the 0.19.0 record's "
          f"({', '.join(s[:16] + '...' for s in sorted(recorded))})")
    print()
    files = {
        "as published": pinned.read_text(encoding="utf-8"),
        "the job's SBML (libantimony)": job,
        "the job's SBML, no creators": with_creators(job, lambda lis: ""),
        "the job's SBML, first creator only": with_creators(job, lambda lis: lis[0]),
        "the job's SBML, creators in vCard 3.0 form": vcard3_creators(job),
    }
    print(f"| file | creators | {tries} fresh imports |")
    print("|---|---|---|")
    for name, sbml in files.items():
        counts = imports(sbml, tries)
        print(f"| {name} | {creators(sbml)} | "
              + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())) + " |")


if __name__ == "__main__":
    main()
