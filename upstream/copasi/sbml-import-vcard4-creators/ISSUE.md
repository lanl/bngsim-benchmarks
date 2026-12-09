# SBML import crashes, freeing an invalid pointer in CRDFGraph::toXmlNode, on a model history with several creators in vCard 4 form

COPASI sometimes crashes while importing an SBML Level 3 Version 2 model whose model history lists several creators in vCard 4 form (`vCard4:hasName` with `vCard4:family-name` and `vCard4:given-name`). This is the form libSBML 5.21 uses for creators in Level 3 Version 2. On Linux the process segfaults, or glibc aborts with `free(): invalid pointer`. On macOS, malloc aborts because something freed a pointer it had not allocated, or had already freed. The same model with its creators in vCard 3.0 form never crashed, and neither did a model with a single vCard 4 creator.

The crash is intermittent. We imported each model 24 times, each time in a new Python process. Between two such rounds of 24 on the same machine, on the same day, the number of crashes ranged from 2 to 22.

We tested COPASI 4.49.312 and 4.49.313 (python-copasi from PyPI) with Python 3.12, on Linux x86_64 and aarch64 (glibc 2.39) and on macOS arm64. The script calls COPASI's Python API directly, without BASICO.

## Repro

The script below builds a minimal model: one compartment, one species, one reaction, and a model history with three creators, each with a family name and a given name only. It writes this model twice, once with the creators in vCard 4 form and once in vCard 3.0 form.

It also tests BIOMD0000000666 (Pappalardo et al. 2016) twice:

- as published, where the creators are in vCard 3.0 form;
- after libAntimony 3.3.0 converts it to Antimony and back to SBML, which writes the same three creators in vCard 4 form.

The script imports each file 24 times. Each import runs in a new Python process that calls `CDataModel.importSBMLFromString`, and the script counts how many of those processes were killed by a signal.

<!-- include repro.py -->

Its output on macOS:

```
COPASI 4.49.312+ (Source) | Python 3.12.16 | Darwin arm64

1. minimal model, three creators, 24 imports each
   vCard 4 creators: ok 17, signal 6 7
   vCard 3.0 creators: ok 24

2. BIOMD0000000666, 24 imports each
   as published (vCard 3.0 creators): ok 24
   libAntimony's SBML: sha256 d1ad6a9a577aaf2f...
   as written by libAntimony (vCard 4 creators): ok 20, signal 6 4
REPRODUCED: the vCard 4 creators crashed 7 of 24 imports, the same creators in vCard 3.0 form none
```

We ran the script twice on each platform, on the same day. These are the minimal model's results, as crashes out of 24 imports in the first run and then the second:

| platform | COPASI | vCard 4 creators: crashes of 24 | signal | vCard 3.0 creators: crashes |
|---|---|---|---|---|
| macOS arm64 | 4.49.312 | 11, then 7 | SIGABRT from malloc; one SIGSEGV | none |
| Linux x86_64, glibc 2.39 | 4.49.312 | 14, then 2 | SIGSEGV | none |
| Linux aarch64, glibc 2.39 | 4.49.312 | 6, then 21 | SIGABRT (`free(): invalid pointer`) or SIGSEGV | none |
| Linux aarch64, glibc 2.39 | 4.49.313 | 7, then 22 | SIGABRT or SIGSEGV | none |

On Linux x86_64, the minimal model with one vCard 4 creator never crashed in 24 imports, whatever vCard fields that creator had. With two creators, 1 of 24 imports crashed.

## Expected

The model imports without crashing every time, whichever vCard form its creators are in.

## Observed

The crash happens at the end of the import, when COPASI writes the model's MIRIAM annotation back out as RDF/XML (`CMIRIAMInfo::save`). This is the stack of one crash, from the macOS crash report. `free_tiny_botch` is macOS malloc reporting a free of a pointer it did not allocate, or had already freed.

```
libsystem_malloc.dylib  malloc_zone_error
libsystem_malloc.dylib  free_tiny_botch
_COPASI.cpython-312-darwin.so  TreeNode::~TreeNode()     (5 frames)
_COPASI.cpython-312-darwin.so  CRDFGraph::toXmlNode()
_COPASI.cpython-312-darwin.so  CRDFGraph::toXmlString()
_COPASI.cpython-312-darwin.so  CMIRIAMInfo::save()
_COPASI.cpython-312-darwin.so  CDataModel::commonAfterLoad(CProcessReport*, bool const&)
_COPASI.cpython-312-darwin.so  CDataModel::importSBMLFromString(std::string const&, CProcessReport*, bool const&, bool, bool)
_COPASI.cpython-312-darwin.so  _wrap_CDataModel_importSBMLFromString
```

We have not confirmed the cause, but reading `copasi/MIRIAM/CRDFGraph.cpp` suggests one:

- `TreeNode`'s destructor deletes its children.
- `CRDFGraph::toXmlNode` can attach a node it has already placed in the tree (found through `nodeMap` or `searchTreeByResource`) under a second parent, without checking whether it already has one. Deleting `rootNode` would then free that node twice.
- `mTriplets` is a `std::set<CRDFTriplet>`, ordered by predicate and then by the values of the `pSubject` and `pObject` pointers. So the order in which `toXmlNode` visits the triplets, and with it the shape of the tree, can change from run to run with heap addresses. That would explain why the crash is intermittent.

We found this while benchmarking simulators on BioModels models that we convert to Antimony and back to SBML with libAntimony. On BIOMD0000000666, COPASI crashed on import in 3 of 3 runs on our Linux x86_64 cluster, after passing in an earlier run on byte-identical SBML. When the import does not crash, COPASI simulates the model correctly. Its time course agrees with our simulator, BNGsim, to within 2.3e-5 of each species' peak value, as libRoadRunner 2.11.0's and AMICI's do.

<!-- kit notes (not part of the issue; `tools/upstream_kits.py file` leaves this out)
Layer: COPASI core (SBML import: CDataModel::commonAfterLoad -> CMIRIAMInfo::save -> CRDFGraph::toXmlNode);
repro.py uses python-copasi's API only (CDataModel.importSBMLFromString), no BASICO. Our adapter
(src/bench/capabilities/ode.py CopasiAntimony) writes libAntimony's SBML to model.xml and loads it with
basico.load_model, which imports it the same way.
Ledger rows: none in a published snapshot. The 0.19.0 snapshot has ode-antimony
pi3k_akt_mapk_melanoma_pappalardo2016_antimony auto copasi PASS (harness 29c9a88): that import got through. Under
main's harness it crashed (killed by signal 11, REFERENCE_FAILED) in 3 of 3 runs on a Linux x86_64 node
(lanl/bngsim-benchmarks#137). COPASI is handed the same SBML in both (sha256 d1ad6a9a577aaf2f..., in the 0.19.0
record and from main's harness, and from repro.py's round trip). Evidence:
docs/evidence/pappalardo2016_antimony_copasi_crash.md.
Not in this issue (seen on the way, not in any benchmark row): on macOS, libAntimony 3.3.0's loadAntimonyString
dies of a bus error in its Markdown notes parser (maddy::FindProtectedSpans, under
libsbml::SBase::setNotesFromMarkdown) in a process that has imported COPASI first. In a process of its own it
works, so repro.py runs the round trip apart from COPASI.
Verified 2026-12-09, two batches of 24 imports of each file, the second with repro.py as it is here: COPASI
4.49.312 on macOS arm64 (the bench environment; vCard 4 11, then 7 crashed; libAntimony's SBML 11, then 4),
Linux x86_64 (an emulated container with the bench environment's lock, less AMICI; 14, then 2; libAntimony's
SBML 14, then 17), and Linux aarch64 (a native container, python-copasi from PyPI; 6, then 21); COPASI 4.49.313
on Linux aarch64 (7, then 22). vCard 3.0 and the file as published: none crashed anywhere. Python 3.12
throughout.
Searched for duplicates, 2026-12-09: gh search issues --repo copasi/basico "vCard" | "creator" (none) |
"MIRIAM" (#34, a notebook error) | "segfault" | "segmentation fault" | "crash": #76 (closed; a parameter with
units and a truncated distrib distribution), #90 (closed; areEqualSubtrees after a data model was removed), #10
(closed; BIOMD0000000516 after BIOMD0000000513). None is in the RDF writer. GitHub issues are disabled on
copasi/COPASI; no commit there has touched copasi/MIRIAM since 2026-07-21 (b93cd6cd5, "Bug 3342 Improved Common
Name resolution"). tracker.copasi.org not searched (login required): search "vCard", "toXmlNode" and "creator"
there before filing.
Filed 2026-12-09 as bug 3374, with the text above; the cause there is our reading of the code.
Cause confirmed the same day, after filing, in a debug build of COPASI's source (develop ed16778, macOS
arm64, AddressSanitizer; docs/evidence/pappalardo2016_antimony_copasi_crash.md, "Where it crashes"). The guess
above holds: a tree node gets a second parent and is freed twice, and the walk order follows pointers. What puts
the node there: COPASI writes none of the vCard 4 triplets, so each creator's blank node has nothing to write,
isResourceOnly() writes it as rdf:resource="CopasiIdN", and on the next pass a new blank node reuses that ID
and the lookups, which match on the ID string alone, confuse the two.
Fix: copasi/COPASI#22 (opened 2026-12-09, base release/Version-4.49, open), with tests/test_rdf_blank_nodes.cpp
and tests/test-data/vcard4-creators.xml. Commented on bug 3374 with the cause and a link to the pull request,
2026-12-09. Same source with and without the fix, repro.py through each build's Python bindings, 100 imports
each: vCard 4 42 crashed, then none; libAntimony's SBML 19, then none; vCard 3.0 and the file as published
none either way. With the fix, COPASI drops creators in vCard 4 form (it cannot read them).
-->
