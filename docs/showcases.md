# Showcase demonstrations

A **showcase** is a verified problem whose full protocol is worth keeping, but too
expensive for a routine suite refresh. It is not a separate suite. The spec lists the
capability under `showcase:` and has no suite membership for that capability, so:

- suite selection (`bench run ss-net`, `bench submit ss-net`, release runs) leaves the
  showcase jobs out;
- a run of every job (`bench run`, `bench submit`, `bench plan` with no pattern) leaves
  them out too, while a pattern naming the problem or capability takes them;
- `bench publish`, the staleness check and release publication do not wait for them;
- the jobs remain defined and reproducible, and an explicit pattern runs them;
- `specs.validate` refuses to put a showcase capability back into a routine suite;
- their results are published apart from `published/`, in `showcases/`
  ([Publishing a showcase](#publishing-a-showcase)).

A problem may be routine in one capability and a showcase in another. KSR1 is the
example: its 22-minute ODE job is member 10 of `ode-net`, while its 20-dose steady-state
protocol is a showcase.

## KSR1-RAF-MEK inhibitor response (Imoto 2026)

`problems/core/ksr1_raf_mek_inhibitor_response_imoto2026.yaml` keeps the complete
steady-state protocol: 20 doses, each a full relaxation of a 2709-species /
27,457-reaction network, with a 6 h per-engine budget and a 48 h allocation ceiling.
The standard correctness/timing pair took 27 h 50 m in the 0.19.0 run; the AMICI
direct pair is the other long job. This is why it is not in `ss-net`.

Run it explicitly, on a long allocation:

```sh
bench run steady_state/ksr1_raf_mek_inhibitor_response_imoto2026 --kind correctness
bench run steady_state/ksr1_raf_mek_inhibitor_response_imoto2026 --kind timing
# or submit it with a long Slurm config:
bench submit steady_state/ksr1_raf_mek_inhibitor_response_imoto2026 \
    --config slurm.correctness-long.yaml
```

The correctness job solves and judges all 20 doses. Timing solves the four
`timing_points` (RAFi1_0 = 0, 1.2, 5 and 50), not all 20. Results stay under
`results/steady_state/ksr1_raf_mek_inhibitor_response_imoto2026/` and can be gathered
with `bench gather steady_state/ksr1_raf_mek_inhibitor_response_imoto2026`.

The clamped-drug conservation-check finding from the 0.19.0 run is in
[evidence/imoto2026_clamped_drug.md](evidence/imoto2026_clamped_drug.md).

## Pan-cancer drug response (Froehlich 2018)

`problems/core/pan_cancer_drug_response_froehlich2018.yaml` is the PEtab
Froehlich_CellSystems2018 problem: 9,169 conditions and 4,088 sensitivity parameters.
Its full sensitivity calculation is far beyond a routine suite. It is a showcase for
issues #64 and #67, not a `sens-sbml` member.

Run the automatic jobs explicitly:

```sh
bench run sens/pan_cancer_drug_response_froehlich2018
```

The `np_sweep` points are additionally opt-in, because each is a timing job of hours;
name one with its `course-np=` text, for example:

```sh
bench run course-np=10/
```

The sweep's sharded points are opt-in as well, by their `course-shard-np=` text. Each
needs a node's CPUs to itself (see the README):

```sh
bench run course-shard-np=4088-cores=64-
```

Its gradient-cost study (`gradient-time-course`) is the time-course arm of #67: the
problem's auto correctness job, the six `course-np=` points and the 81
`course-shard-np=` jobs, 88 in all. Its page reports each method's cost against N_p,
the N_p from which AMICI's adjoint is the cheaper one, and BNGsim's gradient split over
2 to 1,024 cores. A time on several nodes is the slowest node's, so where one node took
more than 1.2 times the median node's time, the page names it and gives the time of the
others. The five points below 4,088 are optional: with the correctness job,
the 4,088 point (the 1-core time) and the sharded jobs alone, 83 jobs, the page reports
the cost at N_p = 4,088 and the split over the cores. To publish it, run every job of the study with one bngsim build and
one version of each reference engine, whichever you choose, the timings on one node type
with one timing worker a node (`timing_workers: 1`) so that each sharded job has the node
to itself, then publish it:

```sh
bench submit sens/pan_cancer_drug_response_froehlich2018 --kind correctness
bench submit course-np= course-shard-np= --kind timing
bench showcase publish pan_cancer_drug_response_froehlich2018
bench publish --index
```

Without the optional points, submit `course-np=4088/ course-shard-np=` instead.

The steady-state arm of #67 and the fit are not studies yet.

## Publishing a showcase

A showcase's results do not go to `published/`. That page reports one bngsim release on
one type of computer and is kept current with each release, and the staleness check
opens an issue when it is not. A showcase is a demonstration of what BNGsim can do, not
a benchmark of the current release: it is run once, on a long allocation, with the
bngsim build, the other engines and the computer its author chooses, and it is not run
again as they move on. So its results go to `showcases/`, beside `published/`:

```
showcases/README.md      every study's snapshot (generated)
showcases/index.json     the same, machine-readable (generated)
showcases/<problem>/<study>/bngsim-<version>-<build commit>/
    manifest.json        the problem and the study; BNGsim, the other engines and the
                         node type; the protocol; every job, and the optional ones left
                         out; each job record's SHA-256
    <table>.csv          the study's tables, from the job records (generated)
    README.md            the study's page, with its figures (generated)
    <figure>.svg         the figures, from the tables (generated)
    jobs/<job id>.json   every job's full result record, scrubbed of where it ran
```

A showcase problem may hold several studies, each a set of its jobs with tables, a page
and figures of its own (`bench.showcase`; the first is `bench.showcase_gradient`).
`bench showcase publish PROBLEM [--study NAME]` writes one study's snapshot and the
showcases' index. It judges each record by the environment it was run in, not by the
checkout that publishes, and refuses a study that is not complete and coherent: every
job needs a result of the job as the spec now defines it (apart from the reference
engines' versions it was run with), all from one BNGsim build and one version of each
reference engine, every timing from one node type; each timing's correctness result must
let it run, and every timing must have passed. A study is run once, so a timing that
failed is run again (`bench run PATTERN --force`) rather than published as a gap. A
study may mark some of its jobs optional. One of those joins the snapshot only if its
result passed and is part of the same run (one build, the same reference versions and
node type); otherwise publishing leaves it out, prints it, and the manifest's
`left_out` says why.
Records are scrubbed by the suite publisher's rules, and publishing refuses if a host
name, scheduler job id or local path survives. Records made in more than one checkout
(a worktree per run, say) name each with `--made-in PATH`, so that its paths are
rewritten to `.` as the publishing checkout's are; until its checkout is named, a path
under a directory whose name extends a checkout's (`bngsim-benchmarks-c4` beside
`bngsim-benchmarks`) reads `${CHECKOUT}-c4/...`. A study keeps one snapshot: a later
one, if its author publishes one, replaces it, and the old one stays in git history.

A snapshot names the commits of this repository its records were made at
(`harness.sources` in the manifest, and a paragraph of the page), each with its
`pixi.lock` as the environment they were run in. So publishing refuses a record that
names no full harness commit, one made with uncommitted changes or that does not say
whether it was (`harness_source.dirty` not `false`), and one whose commit is
on no branch or tag of lanl/bngsim-benchmarks (`--remote URL_OR_NAME` names another
repository). A commit behind a branch's or tag's tip counts, as the checkout that
publishes shows it (`--repo`, the current directory by default; a shallow clone is told
to fetch its history first); one only under a pull request's ref does not. The records are written whole, with each list of values on one
line.

Then `bench publish --index` regenerates the results page, whose **Showcases** section
points to each study (and `published/index.json`, whose `showcases` array lists them).
The tables, pages and figures are generated from the committed job records, so
`bench showcase index` regenerates them after a change to the code, and a test checks
that the committed files match.

## Adding a showcase

1. Keep the problem in `problems/core/` with its pinned source, verification and full
   protocol.
2. Add `showcase: [<capability>]`.
3. Remove that capability's suite membership. If the problem is routine in another
   capability, keep that membership.
4. Document the scientific purpose, expected cost and explicit run command here.
5. Run the ordinary unit tests. `specs.validate` will reject a showcase capability that
   is also a member of a routine suite.
6. To publish its results, add a study to `bench.showcase` (its jobs, tables, page and
   figures) if none of the existing ones applies.