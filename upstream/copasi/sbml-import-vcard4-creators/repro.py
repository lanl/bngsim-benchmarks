"""COPASI's SBML import crashes, some of the time, on a model whose history lists several
creators in vCard 4 form (the form libSBML writes for SBML Level 3 Version 2): a segfault, or
an abort from the allocator (glibc's "free(): invalid pointer", macOS's "free_tiny_botch").
The same creators in vCard 3.0 form import every time.

    python -m pip install python-copasi==4.49.312 antimony==3.3.0
    python repro.py

(antimony is needed only for the round trip in part 2, which is skipped without it; it has no
wheel for Linux aarch64.)

Each import runs in a new Python process (CDataModel.importSBMLFromString on the file's
text), so one crash cannot affect the next. The crash is intermittent, so the script imports
each file TRIES times and counts the processes that a signal killed.

1. Two minimal SBML Level 3 Version 2 models: one compartment, one species, one reaction,
   and a model history with three creators (family and given names only, no dates). They
   differ only in the creators' vCard form: vCard 4 (vCard4:hasName, vCard4:family-name,
   vCard4:given-name) or vCard 3.0 (vCard:N, vCard:Family, vCard:Given).
2. BIOMD0000000666 (Pappalardo et al. 2016), downloaded from a pinned URL and checked
   against its sha256: the file as published, which lists the model's three creators in
   vCard 3.0 form, and, where antimony is installed, the SBML libAntimony 3.3.0 writes for
   it after a round trip through Antimony (loadSBMLFile, getAntimonyString,
   loadAntimonyString, getSBMLString): Level 3 Version 2, with the three creators in
   vCard 4 form. The round trip runs in a process of its own, without COPASI: on macOS,
   loadAntimonyString in a process that has imported COPASI dies of a bus error.
"""
import hashlib
import platform
import subprocess
import sys
import urllib.request

TRIES = 24
IMPORT = ("import sys, COPASI\n"
          "dm = COPASI.CRootContainer.addDatamodel()\n"
          "ok = dm.importSBMLFromString(sys.stdin.read())\n"
          "sys.exit(0 if ok else 3)\n")
# The model (on stdin) to Antimony and back to SBML (on stdout), as our benchmark does.
ROUND_TRIP = ("import sys, tempfile, antimony\n"
              "with tempfile.NamedTemporaryFile('wb', suffix='.xml') as fh:\n"
              "    fh.write(sys.stdin.buffer.read())\n"
              "    fh.flush()\n"
              "    if antimony.loadSBMLFile(fh.name) < 0:\n"
              "        sys.exit(antimony.getLastError())\n"
              "ant = antimony.getAntimonyString(antimony.getMainModuleName())\n"
              "antimony.clearPreviousLoads()\n"
              "if antimony.loadAntimonyString(ant) < 0:\n"
              "    sys.exit(antimony.getLastError())\n"
              "sys.stdout.write(antimony.getSBMLString(antimony.getMainModuleName()))\n")


def python(code, **kw):
    return subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, **kw)


version = python("import COPASI; print(COPASI.CVersion.VERSION.getVersion())", text=True)
print("COPASI", version.stdout.strip(), "| Python", platform.python_version(),
      "|", platform.system(), platform.machine(), *platform.libc_ver())

NS = ('xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" '
      'xmlns:dcterms="http://purl.org/dc/terms/" '
      'xmlns:vCard="http://www.w3.org/2001/vcard-rdf/3.0#" '
      'xmlns:vCard4="http://www.w3.org/2006/vcard/ns#"')
NAMES = [("Doe", "Jane"), ("Roe", "Richard"), ("Poe", "Pat")]


def vcard4(family, given):
    return ('<rdf:li rdf:parseType="Resource"><vCard4:hasName rdf:parseType="Resource">'
            f'<vCard4:family-name>{family}</vCard4:family-name>'
            f'<vCard4:given-name>{given}</vCard4:given-name></vCard4:hasName></rdf:li>')


def vcard3(family, given):
    return ('<rdf:li rdf:parseType="Resource"><vCard:N rdf:parseType="Resource">'
            f'<vCard:Family>{family}</vCard:Family><vCard:Given>{given}</vCard:Given>'
            '</vCard:N></rdf:li>')


def model(creators):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<sbml xmlns="http://www.sbml.org/sbml/level3/version2/core" level="3" version="2">
  <model metaid="m" id="m">
    <annotation>
      <rdf:RDF {NS}>
        <rdf:Description rdf:about="#m">
          <dcterms:creator><rdf:Bag>{"".join(creators)}</rdf:Bag></dcterms:creator>
        </rdf:Description>
      </rdf:RDF>
    </annotation>
    <listOfCompartments>
      <compartment id="c" spatialDimensions="3" size="1" constant="true"/>
    </listOfCompartments>
    <listOfSpecies>
      <species id="A" compartment="c" initialConcentration="1" hasOnlySubstanceUnits="false"
               boundaryCondition="false" constant="false"/>
    </listOfSpecies>
    <listOfParameters><parameter id="k" value="0.1" constant="true"/></listOfParameters>
    <listOfReactions>
      <reaction id="r" reversible="false">
        <listOfReactants>
          <speciesReference species="A" stoichiometry="1" constant="true"/>
        </listOfReactants>
        <kineticLaw><math xmlns="http://www.w3.org/1998/Math/MathML">
          <apply><times/><ci>k</ci><ci>A</ci></apply></math></kineticLaw>
      </reaction>
    </listOfReactions>
  </model>
</sbml>
"""


def imports(sbml):
    """How TRIES new processes ended importing ``sbml``: {"ok": n, "signal 11": n, ...}."""
    out = {}
    for _ in range(TRIES):
        r = python(IMPORT, input=sbml, text=True)
        key = ("ok" if r.returncode == 0 else f"signal {-r.returncode}" if r.returncode < 0
               else f"import failed (exit {r.returncode})")
        out[key] = out.get(key, 0) + 1
    return out


def show(label, counts):
    """Print ``counts``; return how many of the processes a signal killed."""
    print(f"   {label}: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    return sum(v for k, v in counts.items() if k.startswith("signal"))


print(f"\n1. minimal model, three creators, {TRIES} imports each")
crash4 = show("vCard 4 creators", imports(model([vcard4(*n) for n in NAMES])))
crash3 = show("vCard 3.0 creators", imports(model([vcard3(*n) for n in NAMES])))

print(f"\n2. BIOMD0000000666, {TRIES} imports each")
URL = ("https://raw.githubusercontent.com/sys-bio/temp-biomodels/"
       "6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000666/BIOMD0000000666_url.xml")
data = urllib.request.urlopen(URL, timeout=120).read()
SHA256 = "66b48f943523ee1f02d1695309df3769dd898a2217af3c41b7b0820d9d99d6e6"
if hashlib.sha256(data).hexdigest() != SHA256:
    raise SystemExit(f"{URL}: sha256 mismatch")
show("as published (vCard 3.0 creators)", imports(data.decode()))
if python("import antimony").returncode:
    print("   as written by libAntimony: skipped (pip install antimony==3.3.0)")
else:
    rt = python(ROUND_TRIP, input=data)
    if rt.returncode:
        raise SystemExit("the Antimony round trip failed: " + rt.stderr.decode()[-400:])
    print(f"   libAntimony's SBML: sha256 {hashlib.sha256(rt.stdout).hexdigest()[:16]}...")
    show("as written by libAntimony (vCard 4 creators)", imports(rt.stdout.decode()))

if crash4 and not crash3:
    print(f"REPRODUCED: the vCard 4 creators crashed {crash4} of {TRIES} imports, "
          f"the same creators in vCard 3.0 form none")
else:
    print(f"NOT REPRODUCED: vCard 4 creators crashed {crash4} of {TRIES} imports, "
          f"vCard 3.0 {crash3}")
