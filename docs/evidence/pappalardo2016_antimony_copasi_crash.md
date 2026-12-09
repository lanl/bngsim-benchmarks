# Pappalardo 2016 through Antimony: COPASI's SBML import crashes on the model history libantimony writes

ode-antimony's member 2, `pi3k_akt_mapk_melanoma_pappalardo2016_antimony`, converts
BIOMD0000000666 (Pappalardo et al. 2016) to Antimony with libantimony 3.3.0, and hands each
reference that reads SBML the SBML libantimony writes back. COPASI 4.49.312 dies importing
that SBML in some processes and not in others:

- Under main's harness, its import was killed by signal 11 in 3 of 3 runs on a cluster node,
  and the job ended REFERENCE_FAILED
  ([#137](https://github.com/lanl/bngsim-benchmarks/issues/137)).
- In the published 0.19.0 run (harness 29c9a88), it passed. It agreed with BNGsim to
  2.3e-5 of a species' peak, as libRoadRunner 2.11.0 and AMICI did.

The crash is COPASI's ([bug 3374](https://tracker.copasi.org/show_bug.cgi?id=3374); fix
proposed in [copasi/COPASI#22](https://github.com/copasi/COPASI/pull/22)). It is a memory error
in COPASI's SBML import, reached when the model history lists several creators in vCard 4 form. That is the form libSBML writes creators in
for SBML Level 3 Version 2, and so the form libantimony's SBML has. The harness hands COPASI
the same bytes under both commits, so the 0.19.0 pass was an import that happened to get
through. [core_suites.md](../core_suites.md#ode-antimony-ode-on-antimony-converted-from-the-other-two-ode-suites)
recorded the crash when the member joined the suite (10 of 12 fresh loads).

## What COPASI reads did not change

[pappalardo2016_antimony_copasi_crash.py](pappalardo2016_antimony_copasi_crash.py) builds the
job's SBML as the harness does. It converts the pinned file to Antimony with
`ode.sbml_to_antimony` and back to SBML with `ode.antimony_to_sbml`, what `CopasiAntimony`
writes to its model.xml. Then it checks that SBML's sha256 against the one the 0.19.0
record holds: both are `d1ad6a9a577aaf2f…`. Between 29c9a88 and main:

- `pixi.lock`, `pixi.toml` and `pyproject.toml` are the same, so the environment is too.
- The ODE capability changed how AMICI is built and cached, and how run_network is
  launched. No line that touches COPASI, BASICO or libantimony changed.

## The crash is in COPASI's import, and in the model history

The script then imports the job's SBML, and variants of it that change only the model
history, with COPASI. Each import runs in a fresh process that calls
`CDataModel.importSBMLFromString` and nothing else, with no harness, no BASICO and no other
engine loaded:

    pixi run python docs/evidence/pappalardo2016_antimony_copasi_crash.py

Its output (2026-12-09, COPASI 4.49.312, libantimony 3.3.0, Python 3.12, the bench
environment less AMICI, Linux x86_64 glibc 2.39, emulated in a container on an Apple M4
Max):

    the job's SBML: sha256 d1ad6a9a577aaf2f..., the same as the 0.19.0 record's (d1ad6a9a577aaf2f...)

| file | creators | 48 fresh imports |
|---|---|---|
| as published | 3 in vCard 3.0 | ok 48 |
| the job's SBML (libantimony) | 3 in vCard 4 | ok 21, signal 11 27 |
| the job's SBML, no creators | none | ok 48 |
| the job's SBML, first creator only | 1 in vCard 4 | ok 48 |
| the job's SBML, creators in vCard 3.0 form | 3 in vCard 3.0 | ok 48 |

On macOS 26.5 (Apple M4 Max, the bench environment) the same day, in a batch where the job's
SBML seldom crashed (see below):

| file | creators | 48 fresh imports |
|---|---|---|
| as published | 3 in vCard 3.0 | ok 48 |
| the job's SBML (libantimony) | 3 in vCard 4 | ok 47, signal 6 1 |
| the job's SBML, no creators | none | ok 48 |
| the job's SBML, first creator only | 1 in vCard 4 | ok 48 |
| the job's SBML, creators in vCard 3.0 form | 3 in vCard 3.0 | ok 48 |

Only the job's SBML crashes. The same three creators in vCard 3.0 form, with the same
names, emails and organisations (libSBML reads all three back), import every time. So do
one vCard 4 creator and no creators.

The upstream kit,
[upstream/copasi/sbml-import-vcard4-creators](../../upstream/copasi/sbml-import-vcard4-creators/),
shows the same with a minimal model: one species, one reaction, and three creators with
family and given names only. Its [repro.py](../../upstream/copasi/sbml-import-vcard4-creators/repro.py)
uses python-copasi alone. Each form was imported 24 times, in two batches on the same day:

| platform | COPASI | vCard 4 creators: crashed of 24 | how | vCard 3.0 creators |
|---|---|---|---|---|
| macOS arm64 | 4.49.312 | 11, then 7 | SIGABRT (`free_tiny_botch`); one SIGSEGV | none crashed |
| Linux x86_64, glibc 2.39 (emulated) | 4.49.312 | 14, then 2 | SIGSEGV | none crashed |
| Linux aarch64, glibc 2.39 | 4.49.312 | 6, then 21 | SIGABRT (`free(): invalid pointer`) or SIGSEGV | none crashed |
| Linux aarch64, glibc 2.39 | 4.49.313, the latest | 7, then 22 | SIGABRT or SIGSEGV | none crashed |

On Linux x86_64, the minimal model with one vCard 4 creator never crashed in 24 imports,
whichever vCard fields it had. With two creators, 1 of 24 imports crashed.

## Where it crashes

The crash happens in the MIRIAM save at the end of the import. On macOS, malloc catches a
bad `free`: `CDataModel::importSBMLFromString` → `CDataModel::commonAfterLoad` →
`CMIRIAMInfo::save` → `CRDFGraph::toXmlString` → `CRDFGraph::toXmlNode` →
`TreeNode::~TreeNode` (four or five levels deep) → `free_tiny_botch`. glibc on aarch64
aborts with `free(): invalid pointer`, and on x86_64 the process segfaults.

We traced it in a debug build of COPASI's source (`develop` at ed16778, macOS arm64, with
AddressSanitizer). `toXmlNode` builds a tree of `TreeNode`s from the graph's triplets, and
`~TreeNode` deletes its children. During an import, COPASI writes the model's RDF out and reads
it back more than once (in `CRDFGraphConverter::SBML2Copasi`, then in `CMIRIAMInfo::save`). The
crash comes from three steps across those passes:

1. COPASI has no vCard 4 terms, so `toXmlNode` writes none of the creators' vCard 4 triplets,
   and each creator's blank node is left with nothing to write. `TreeNode::isResourceOnly()`
   is true for such a node, so it is written as `rdf:resource="CopasiId2"`: the blank node's
   ID, written as if it were a URI.
2. When that RDF is read back, the parser gives the new blank nodes the same IDs
   (`CopasiId2`, `CopasiId3`, ...). `searchTreeByResource` and `nodeMap` match a node on that
   string alone, so the lookup for the blank node `_:CopasiId4` can return the resource
   `<CopasiId4>`, which is already in the tree. That node then has two parents, and
   `delete rootNode` frees it twice. AddressSanitizer reports a heap-use-after-free in
   `TreeNode::~TreeNode`, under `delete rootNode`.
3. The triplets are a `std::set<CRDFTriplet>` ordered by predicate URI and then by the
   `pSubject` and `pObject` pointers. So whether the lookup finds the wrong node changes
   with heap addresses. One creator leaves no ID for another to collide with, which is why
   one never crashed. Creators in vCard 3.0 form keep children that COPASI writes, so they
   are never written as resources.

When the import does not crash, COPASI keeps the creators as nested `rdf:Bag`s of
`rdf:resource="CopasiIdN"` links, so the creators are lost either way.

### Why it comes and goes

The rate depends on the process, not only the file:

- On the Mac, the job's SBML crashed 11 of 24, 2 of 24, 0 of 24, 1 of 48 and 4 of 24
  times in five batches of fresh processes, all on the same day. The kit's minimal model
  went from 14 to 2 of 24 on x86_64 Linux, and from 6 to 21 of 24 on arm64 Linux.
- In the container, imports in a child forked from a process that had first loaded the
  job's engines crashed 3 of 12 times. From a bare process, 10 of 12 crashed.
- The harness imports in a child forked from the worker (`run_isolated`), so the worker's
  heap is the child's. Under main's harness and under 29c9a88's, the job itself crashed in
  the container on some runs and passed on others (without AMICI, which the container does
  not build).

So a change elsewhere in the harness can move the rate on one node, as #137's A/B saw,
without changing anything COPASI reads.

## The fix

We sent COPASI a fix, [copasi/COPASI#22](https://github.com/copasi/COPASI/pull/22) (open,
against `release/Version-4.49`), and linked it from bug 3374. It changes only
`copasi/MIRIAM/CRDFGraph.cpp`:

- A blank node is never written as `rdf:resource`.
- Lookups match blank node IDs only against blank nodes, and URIs only against resources,
  so a file that already has `rdf:resource="CopasiIdN"` links is safe too.
- A tree node gets at most one parent, and `toXmlNode` deletes every node it created, from
  the `toBeDeleted` list it already kept, instead of each node deleting its children.

We built `develop` at ed16778 with and without the fix (macOS arm64, Apple clang 21) and ran
the kit's repro.py, unchanged, through each build's Python bindings, 100 imports of each file,
each in a new process:

| file | without the fix | with the fix |
|---|---|---|
| minimal model, three creators in vCard 4 form | 42 crashed (SIGABRT) | none crashed |
| BIOMD0000000666 after libantimony's round trip (the job's SBML) | 19 crashed | none crashed |
| the same files with the creators in vCard 3.0 form | none crashed | none crashed |

With the fix, COPASI drops creators in vCard 4 form, since it cannot read them. For the 19
`.xml` and `.cps` files in COPASI's `tests/test-data` and for BIOMD0000000666 as published,
COPASI saves the same MIRIAM annotations with and without the fix, apart from the order of
elements and the numbers in object keys, which change from run to run anyway. The pull request
adds three C++ tests (`tests/test_rdf_blank_nodes.cpp`), which fail without the fix and pass
with it.

## Attribution

COPASI's bug. The group `copasi/sbml-import-vcard4-creators` in
[upstream/groups.yaml](../../upstream/groups.yaml) covers this member's COPASI crash rows
(killed by signal 6 or 11). Its kit holds the issue as filed on COPASI's tracker,
[bug 3374](https://tracker.copasi.org/show_bug.cgi?id=3374), which
[upstream/filed.yaml](../../upstream/filed.yaml) records, so the ledger links it from those
rows. The harness keeps handing COPASI the SBML libantimony writes, as it hands it to every
reference that reads SBML. Until a COPASI release has the fix, where the import crashes the row
stays REFERENCE_FAILED. The published 0.19.0 row, where it got through, stays PASS.

Seen on the way, not in any row: on macOS, libantimony 3.3.0's `loadAntimonyString` dies of a
bus error in its Markdown notes parser (`maddy::FindProtectedSpans` under
`libsbml::SBase::setNotesFromMarkdown`) in a process that has imported COPASI first. In a
process of its own the conversion works. The harness converts in each reference's own
process before that reference loads, and the script and the kit keep COPASI out of the
converting process.
