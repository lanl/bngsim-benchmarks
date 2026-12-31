# Published results

`published/` holds our own results, one snapshot per suite, of one BNGsim release and
build, written by `bench publish SUITE` and committed. Anyone can re-run the same suite (`bench run
SUITE`, or `bench submit SUITE` on a Slurm cluster) and compare what they get with what
is here.

```
published/README.md      the front page: the newest release's correctness and speed in
                         four tables and one figure, the sweeps in a table and their
                         figures, status in a sentence (generated)
published/correctness.md every suite's verdicts, model by model; standards (generated)
published/timing.md      every suite's times, model by model; sharding (generated)
published/sweeps.md      every sweep: the comparisons, every figure, each sweep's data
                         (generated)
published/status.md      every suite's snapshot and why one is out of date (generated)
published/glossary.md    the words the pages use (generated)
published/results.html   all of the above in one self-contained file (generated)
published/figures/speedups.svg  the front page's summary figure, of the suites and sweeps (generated)
published/index.json     the same, machine-readable (generated)
published/reference-failures.md   every reference-engine failure, by engine, each with
                                  its upstream issue or "not filed yet" (generated)
published/reference-failures.json the same, machine-readable (generated)
published/skipped-releases.json   bngsim releases skipped on purpose, each with why
published/provisional-releases.json  bngsim releases whose results are provisional,
                                  each with why
published/attributions.yaml       what people have established about the results:
                                  attributed disagreements, upstream issues, failures
                                  of our own harness, screening findings (reviewed)
published/<suite>/bngsim-<version>-<build commit>/
    manifest.json        what was measured, on what, with which engines and harness
    correctness.csv      one row per (problem, setting, reference engine)
    timing.csv           one row per (problem, setting, engine)
    solver_stats.csv     ode and sens suites: one row per (job, engine), the
                         integrator's settings and counters
    psa.csv              psa suites: one row per (job, PSA variant), PSA's diagnostics
    README.md            the snapshot for people, generated from the three files above
    jobs/<job id>.json   every job's full result record
    jobs/<job id>.npz    a correctness job's stored trajectories, when the suite's
                         total is at most 5 MB (see Trajectories below)
published/sharding/bngsim-<version>-<build commit>/
    manifest.json        bngsim, host/node, members, protocol, jobs, file hashes
    sharding.csv         one row per (problem, setting, shard configuration)
    README.md            the two figures and the best wall configuration and
                         speedup per member
published/sharding/figures/speedup.svg   every member's speedup and efficiency (generated)
published/sharding/figures/benefit.svg   the members sharding helps: wall and CPU time
                                         against workers (generated)
    jobs/<job id>.json   every sharding job's full scrubbed result record
```

Showcase demonstrations are published apart, in `showcases/` beside `published/`, with
a format of their own ([docs/showcases.md](showcases.md#publishing-a-showcase)). The
results page points to them. The model catalog is apart too, in `models/` beside
`published/`: one generated page per pinned source model, with its stable B/S/P ID,
bibliography, accession, verification, computed size/features and suite protocols
([docs/models.md](models.md)).

Publishing a snapshot replaces the one before it (`publish.replace_older`), in every
track: a suite, a full sweep, a standards set, parameter sharding. `published/` holds
one bngsim release's results, not a history of them; git history holds the rest. The
results page (`published/README.md`) shows one release, the newest any suite was
published on (`shown_release`), and its totals are over the suites of that release
alone. A suite, sweep, standards set or sharding study whose snapshot is of an older
release is named at the top as not yet run on it, and is not shown until it is
published again.

The READMEs and index.json are generated, never edited: see Summaries and staleness
below.

A snapshot is complete: every job of the suite has a current result, all from one
BNGsim build, and every timing from one node type. `bench publish` refuses otherwise.
The one exception is a member whose correctness outcome does not let its timing run
(`DIFF`, `EXCEPTION`, `BAD_TEST`, `NOT_APPLICABLE`, `TIMEOUT`). Its timing is
**withheld**: it is not
demanded, and its record is not in `jobs/`, even where an earlier run left one. It
gets one `timing.csv` row saying why, with no numbers. A timing is published only
beside a current `PASS` or `REFERENCE_FAILED` correctness result (docs/DESIGN.md
§5.2), or beside a `DIFF` every disagreement of which `published/attributions.yaml`
attributes to the reference (BNGsim is counted correct there): its timing is shown
where a current one was run, and otherwise withheld with the reason `correctness DIFF,
attributed to the reference; no timing was run` (or `...; its timing is not current`).
A snapshot published before a DIFF was attributed says so beside the withheld row.
The other exception is a **partial** snapshot, published on purpose before the suite's
last jobs finish (`bench publish SUITE --allow-partial`): its manifest says `partial`,
and each job with no result yet is **pending**, the same way: not in `jobs/`, one row in
`correctness.csv` or `timing.csv` with outcome `PENDING`, no engine and no numbers, and
in no count of BNGsim's result. A timing beside a pending correctness job is pending
too, whatever an earlier run left. A stale result still refuses a partial snapshot.
Records are scrubbed of where they ran (host names, scheduler job ids, local paths;
paths are rewritten to `.` for the repository, and for another checkout whose `results/`
is published (`--results`, a release run's worktree), `${CHECKOUT}` where such a checkout's
name goes on into another directory's (`${CHECKOUT}-c4/...`), `~` for home and `$TMPDIR`
for a job's scratch directory), and `bench publish` refuses if anything of that kind survives,
a home-relative path (`~/...`) included.

A record's `environment.host.usable_cpus` is how many CPUs the job could use before its
worker pinned it to one; `pinned_cpu` is that one. Records made before the harness read
it before the pin give 1 for every pinned job, the CPU it was pinned to. For a sharded
job of the N<sub>p</sub> sweep (`sens_np_shard`), whose shards run on the job's other
CPUs, `measurements.sweep.shards.cpus_available` gives how many the shards had.

## manifest.json

| key | meaning |
|---|---|
| `schema` | format version of this snapshot (1) |
| `suite`, `capabilities` | the suite and the capabilities its jobs exercise |
| `published` | when the snapshot was written (UTC) |
| `bngsim` | version and compiled build commit of the BNGsim under test; `features`, each optional feature of the wheel (`bngsim.capabilities()["features"]`: `klu`, `lapack_dense`, `mir`, ...) and whether it has it, and `codegen_compiler`, the C compiler its code generation used (`command`, the executable's name, and `version`, the first line of its `--version`): what a result could have run with, and what its code-generation time was spent in. Each is one value where every record agrees, else the list of the distinct ones, and absent where the records do not hold it (snapshots before December 2026). Never part of a freshness key: the build commit names the build |
| `engines` | each engine's version(s) across the records: BioNetGen, libRoadRunner, COPASI and AMICI in every manifest (as recorded in each job's environment), then NFsim (the binary BioNetGen bundles), Antimony and PEtab only where the suite's jobs use them |
| `node_type` | the CPU model, architecture and OS of the timing node |
| `partial` | `true` where the snapshot was published before every job had a result (`--allow-partial`; its pending jobs are in `jobs`), else `false`; absent in snapshots before December 2026, which are all complete |
| `harness` | the harness version, the vendored verdict code, and the git commits of the harness that ran the jobs |
| `members` | the suite's models in position order: source pin (repo, commit, path, sha256), publications, verification evidence, size |
| `jobs` | every job: id, problem, kind, outcome, and the path of its record; for a correctness job that stored trajectories, `trajectories` (the `.npz` path, `in_snapshot`, `bytes`, `sha256`); for a withheld timing, `outcome` `WITHHELD`, `withheld` (the reason, e.g. `correctness DIFF`) and no record; for a pending job of a partial snapshot, `outcome` `PENDING`, `pending` (why: no result yet) and no record |
| `trajectories` | the suite's stored trajectories: `in_snapshot`, the number of `files`, their `total_bytes`, and the `limit_bytes` that decides (5,000,000) |
| `files` | the snapshot's CSVs by name (`correctness`, `timing`, and `solver_stats` or `psa` where its capability has one) and `columns`, this document. A snapshot published before an extra CSV existed does not list it, though `bench publish --index` writes it there too |
| `release_run_cost` | what the release run cost, from Slurm accounting (`sacct`) at publication, when `tools/release_run.py publish` wrote the snapshot (absent before December 2026 and from a hand-run `bench publish`): `this_suite`, the suite's share, and `all_suites`, the run's `total` and its `phases` (correctness, timing, the chain and collect jobs, each with its `allocations`), each in `node_hours`, `cpu_hours_allocated` (AllocCPUS times ElapsedRaw) and `cpu_hours_used` (TotalCPU). Only allocations that had ended are counted (`allocations_not_ended` says how many had not). A suite's share of an array task is its jobs' share of the wall time the task's log gives its jobs; `how` says so, and `read` when it was read. A sweep section's `provenance.json` has the same, with `this_sweep` and `all_sweeps` |

The README's BNGsim line shows `features` and `codegen_compiler` where the manifest
has them (`built with klu (without lapack_dense, mir); code generation: <compiler>`).

## correctness.csv

One row per (problem, reference engine). BNGsim is the system under test; each row is
BNGsim's agreement with one reference.

| column | meaning |
|---|---|
| `suite`, `position`, `problem` | the suite, the model's position in it (1-10), the problem id |
| `setting` | the job's setting (the fourth part of its id): `auto` for most capabilities; a member has one job per setting where a capability runs several (network-free `nf_exact` and `nf_reject`; sens-net's `auto` and `fitted`) |
| `job_id` | the correctness job the row is from (its record is `jobs/<job_id>.json`). A member may have more than one job in a setting, each with its own references (ode-antimony: `bngsim-vs-bngsim_net` or `bngsim-vs-bngsim_sbml`, the check of the conversion, and `bngsim-vs-roadrunner-copasi-amici`); the summaries judge BNGsim on each job apart |
| `species`, `reactions` | size of the generated network |
| `outcome` | the job's outcome: `PASS` (agrees with every reference), `DIFF` (disagrees with one that ran and is not refuted, whatever else failed), `REFERENCE_FAILED` (BNGsim ran; some reference did not, or was refuted, and every other one that ran agrees), `EXCEPTION` (BNGsim failed), `TIMEOUT` (BNGsim ran out of time), `BAD_TEST` (the model could not be prepared, or every engine failed), `NOT_APPLICABLE` (a sweep's only reference does not apply to the model, as BNG3 on SBML with no faithful derived network: no comparison, no timing), `PENDING` (a partial snapshot's job with no result yet: one row, status `pending`, no engine, the reason in `error`) |
| `agreement` | references agreed / attempted, e.g. `FULL 4/4`, `PARTIAL 3/4 (copasi: crash)`; a reference that does not apply is named (`run_network: n/a`) but not counted |
| `engine` | the reference engine |
| `engine_version` | the version of that engine the job ran, from its record (`run_network`: BioNetGen's; COPASI's with the BASICO it is driven through, `4.49.312 (BASICO 0.93)`; AMICI by its version, `1.3.0`, or, built from git as the earlier 1.2.0 with backported fixes was, by its label, `1.2.0 + backported fixes (...)`, never as the release) |
| `integrator` | the reference's method as its configuration names it (`cvode`, `CVODES BDF`, `deterministic (LSODA)`, `ssa (direct method)`, `nleq2`, ...), so a disagreement can be read against how the reference solved; empty where its record names none. Its counters and settings are in solver_stats.csv |
| `status` | `ok` (agrees), `DIFF` (ran, disagrees), `crash` (failed to run), `timeout` (ran past its per-engine wall budget), `n/a` (it cannot simulate this model faithfully, an `UNSUPPORTED` error; counted as attempted), `not_applicable` (the comparison does not exist for this model, so the reference was not run and is not counted: run_network on an SBML model with no faithful BNGL form) |
| `passed` | the verdict, empty when the reference did not run; on ODE, true only when both halves of the gate pass (docs/DESIGN.md §6.4) |
| `failed_check` | for an ODE `DIFF`, which half of the gate failed: `vendored` (bngsim's deterministic verdict, `parity_core.differ`), `species` (the per-species check) or `both`; empty when the reference agreed or did not run, or its verdict has no two halves |
| `refuted_by` | for a reference whose disagreement other references refute (docs/DESIGN.md §5.5, §5.6, §6.4), the references that refute it, space-separated; its `status` stays `DIFF` (the raw verdict) and the job is `REFERENCE_FAILED`; empty otherwise |
| `max_err_over_peak` | worst disagreement as a fraction of each species' peak |
| `max_rel` | bngsim's deterministic verdict's worst relative error over its failing cells (0 when it passes) |
| `n_cells` | trajectory cells compared |
| `cold_seconds` | the reference's cold build + first solve, in seconds, as measured; what the store of compiled models itself cost the job (waiting for another job's lock, copying a build in) is not in it |
| `codegen_from` | for AMICI, whether that cold build compiled its model (`compiled`) or imported a stored build (`stored build`: docs/BUILD_NOTES.md), in which case `cold_seconds` has no compile in it; empty for every other engine, and in snapshots before December 2026, which did not record it |
| `trajectories`, `reference_trajectories` | stochastic suites (`ssa`, `psa`, `nf`): the ensemble sizes the verdict compared, BNGsim's and the reference's (`replicates`, in that order); an exact-moments verdict has BNGsim's only. They decide how small a difference the test can see. Empty where the reference did not run |
| `points` | steady-state suites: the points of the protocol's scan the job solved and judged |
| `parameters`, `k_fit` | sens suites: N_p, the parameters differentiated (`parameters.n`), and the size of the spec's fitted parameter set (`parameters.k_fit`, else the job definition's `protocol.fitted`), empty where the problem names none (a PEtab problem's estimated parameters are its `parameters`). They say how many derivative columns a time or verdict covers, and what a fit of the fitted set would differentiate |
| `error` | why the reference has no verdict; for `not_applicable`, why it does not apply |
| `attributed_to` | what `published/attributions.yaml` says is wrong where this row went wrong: `reference` or `convention` for a `DIFF` attributed at this `engine_version`, `harness` for a failure our harness caused (a reference it ran wrongly, or a `DIFF` its own `engine_free` check scored wrongly); empty otherwise. The `status` and `outcome` stay as scored |
| `attribution`, `evidence` | why, in one line, and the link to the evidence |
| `issue` | upstream issues about this row's engine that this row matches, space-separated |
| `bngsim_issue` | upstream issues about BNGsim's result on this job, space-separated (the same on every row of the job) |

The raw `status` and `error` stay as scored. For readers, `attribution.kind` derives
one of a finer vocabulary: `crash` (the engine or process died, or raised an
unexpected error), `did not converge` (the solver ran and reported that it could not
reach a result: a steady state not found, a Newton failure, an exhausted step
budget), `too slow` (no result within the time budget, with where it stopped),
`missing output` (no value for a compared species or time), `wrong answer` (a check
proves the result wrong, with a sub-label: not a steady state, a different steady
state from the one the initial state reaches, or off the conservation laws),
`refuted`, `DIFF (attributed)`, or `unsupported`. A non-default configuration the
harness adds (AMICI's `amici_newton` and `amici_newton_only` steady-state modes) is
marked `extra`: it is reported in its own section, not in its engine's headline
totals. A suite's own settings (run_network's N_c, AMICI's adjoint) are not extra.

## timing.csv

One row per (problem, engine), BNGsim included, and in a `sens` suite one more per
finite-difference gradient derived from a plain solve. Times are absolute seconds; a
speedup is a ratio of two rows of the same `quantity`, not stored.

| column | meaning |
|---|---|
| `suite`, `position`, `problem`, `setting`, `species`, `reactions`, `outcome` | as above; `outcome` is `PASS` when every timed engine reproduced its first run, and `WITHHELD` (not a job outcome) on the one row of a withheld timing, `PENDING` on the one row of a pending one |
| `engine`, `role` | the engine, and how it was timed (`warm, in-process`, or `fresh subprocess` when every solve is a new process) |
| `engine_version` | the version of the engine that was timed, as in correctness.csv (BNGsim's own rows, `bngsim@nc=N` and `bngsim_ode` included, BNGsim's version); a computed row has its plain solve's |
| `quantity` | what the engine computed, so a time is compared only with one that computed the same thing: in every suite but the `sens` ones, the capability's own output, named by the capability (`ode`, `steady_state`, `psa`, `ssa`, `nf`); in a `sens` suite, `sensitivities` (every output's derivative with respect to every parameter: BNGsim, AMICI and COPASI forward sensitivities, and the finite-difference rows), `llh_gradient` (the gradient of a log-likelihood, one derivative per parameter of one number: `bngsim_gradient`, `amici_adjoint`) or `plain_solve` (a solve without derivatives, the unit of a finite-difference gradient: `bngsim_ode`, `run_network`, `roadrunner`); empty on a row with no engine |
| `parameters`, `k_fit` | sens suites, on every row: N_p and the fitted set's size, as in correctness.csv |
| `derived_from`, `parameters` | on a row computed rather than measured, the plain solve it is computed from and N, the parameters: a central finite-difference gradient costs 2N plain solves, so its `sim_*` columns and its `first_solve_seconds` are that solve's times 2N, and its pre-sim, rounds and `reproducible` are the plain solve's. Its engine is the plain solve's with `_central_fd` (`roadrunner_central_fd`, `run_network_central_fd`, `bngsim_ode_central_fd`). It is not the cost of the correctness references `fd_roadrunner` and `run_network_fd`, which take steps h and h/2 (4N solves) at the tighter `fd_rtol`/`fd_atol`. Empty on a measured row |
| `status` | `timed`, or why it was not: `crash`, `timeout` (it ran past its budget in the correctness job), `n/a`, `not_applicable` (as in correctness.csv), or `withheld`: the member's correctness outcome does not let it be timed, so the row has no engine and no numbers; `pending`: a partial snapshot's timing with no result yet, the same way |
| `presim_seconds` | the one-time cost before the timed solve, measured cold on the timing node: the engine's own code generation + load, for BNGsim as for a reference; empty for a fresh subprocess, whose load is inside every solve, and for AMICI where its `codegen_from` is `stored build`, whose compile was measured on another node (its parts are still given) |
| `codegen_seconds`, `load_seconds`, `backend` | the parts of `presim_seconds`, and BNGsim's code-generation backend. AMICI's `codegen_seconds` is its model's code generation and C++ compile; `load_seconds` is always measured in the job |
| `codegen_from`, `codegen_built_on` | for AMICI, where its `codegen_seconds` come from: `compiled` (this job compiled the model) or `stored build` (it imported a build a job, or a long compile of its own, made before: docs/BUILD_NOTES.md), whose compile seconds were measured when it was made, on the CPU `codegen_built_on` names and with the parallelism its record gives (`codegen_build.parallelism`); so a stored build's `codegen_seconds` may come from another node type than the timing's, and are left out of `presim_seconds`. A timing job compiles AMICI again on the timing node unless the stored compile took over 600 s (in the 0.19.0 sweeps, five builds of 718-1,167 s; in the suites, the day-long `.net` exports) or the compile there failed, so in a timing `stored build` marks only those, and timings recorded before this rule, which imported every stored build. Empty for every other engine, and in snapshots before December 2026, which did not record it |
| `linear_solver`, `jacobian`, `integrator` | how the engine solved, as its configuration names it, so a time can be read against the method behind it: `linear_solver` BNGsim's (`dense`, `KLU`), AMICI's as its solver reports it (`KLU`), run_network's (`dense`, `sparse (-b)`); `jacobian` BNGsim's (`analytical`, ...); `integrator` the engine's method (`CVODES BDF, forward sensitivities`, `cvode`, `ssa`, `psa`, `newton`, ...). Empty where the record names none (BNGsim's ODE integrator is CVODE BDF throughout, and its record names it by its linear solver and Jacobian) |
| `first_solve_seconds`, `first_solve_from` | the engine's first solve in the timing job, apart from its pre-sim and its warm median: the cost a user pays once per model, after the build and before anything is warm. `first_solve_from` says what it was: `after build` (timed right after the engine's cold build, nothing else run by it between: BNGsim's cold run, an in-process reference's trial run), `after trial` (the first warm-up round of the interleave, after a smaller trial run: a stochastic reference's one-trajectory trial), `fresh subprocess` (an engine whose every solve is a new process, so every solve is a cold one: its first warm-up round, or the trial the timing job runs right after preparing its input, as for run_network on an SBML model) or `derived` (a finite-difference row: 2N times its plain solve's first solve). A first ensemble or a first scan of the points where the timed unit is one. Empty in snapshots before December 2026, which did not record it |
| `startup_seconds` | for an engine that runs in a process of its own (Catalyst.jl, in Julia), starting that process and loading its packages: paid once per session whatever the model, and in no other cost here. Empty for every other engine |
| `netgen_seconds`, `xml_seconds` | on BNGsim's row, the shared input step timed beside it, in no engine's `presim_seconds`: BNG2.pl generating the network every engine reads (the `.net`, and the SBML exported from it), or, network-free, writing the BNG-XML BNGsim reads (standalone NFsim's BNG2.pl writes it inside every trajectory) |
| `sim_median_seconds` | median warm solve over the timed rounds; where a sens-sbml job timed some conditions once (its record's `timed_once`: BNGsim took their sensitivities from a time course to the steady state), each round's seconds include theirs, and the interval and `reproducible` cover the repeated conditions only (docs/core_suites.md, sens-sbml) |
| `sim_ci_low_seconds`, `sim_ci_high_seconds` | bootstrap 95% confidence interval of that median |
| `rounds` | timed rounds (engines interleaved round-robin, docs/DESIGN.md section 7) |
| `reproducible` | whether every timed repetition reproduced the engine's first run |
| `trajectories` | stochastic suites: the trajectories in each timed repetition (`timing_replicates`), so a time per trajectory is `sim_median_seconds / trajectories` |
| `points_timed`, `points` | steady-state suites: the points each timed repetition solves (`n_points`), and the protocol's (a timing may time a subset, `timing_points`), so a time per point is `sim_median_seconds / points_timed` |
| `error` | why the engine was not timed; for `not_applicable`, why it does not apply; for `withheld`, the correctness outcome that withholds the timing (`correctness DIFF`) |

**`presim_seconds` changed meaning in December 2026.** Before, BNGsim's was network
generation + code generation + load (`netgen_seconds` + `codegen_seconds` +
`load_seconds`; network-free, `xml_seconds` + load), while a reference's was its own code
generation + load; so BNGsim was charged for the input step every engine shares (ode-net
Vilar 2002: 0.261 s, of which 0.261 s was netgen and 0.00037 s BNGsim's load). Now every
engine's `presim_seconds` is its own code generation + load, and BNGsim's row gives the
shared input step apart, as `netgen_seconds` (a column before, then a part of the total)
and `xml_seconds` (new). The committed snapshots' timing.csv were regenerated so;
`netgen_seconds` + `presim_seconds` gives the old total.

**Cold cost and break-even.** A *cold* cost is what one simulation of a model costs
before anything is warm: the engine's pre-sim + its first solve + the shared input step
where the engine reads it (`netgen_seconds` for every engine that reads BNG2.pl's .net,
or the SBML exported from it; `xml_seconds` for BNGsim's network-free engines, since
standalone NFsim writes its own BNG-XML inside every trajectory). A fresh-subprocess
engine, or BNG3 reading the .net in every run, has its start-up in every solve, so its
cold cost is its first solve + the shared input step, and its pre-sim is shown as
`in sim`. A stored AMICI build's compile was measured on the node `codegen_built_on`
names, so its pre-sim and cold cost carry a † and sum that compile with the load and
first solve measured here. A cold cost is shown as `–` where any part was not measured:
a blank pre-sim is never read as zero. *Break-even* is the number of solves after which
`cold + n × warm` drops below BNGsim's; `one-shot` marks an engine that is cheaper for
one solve but slower warm, and `never` one whose warm solve is not faster. The
top-level page shows each model's warm and cold times with their ratios to BNGsim,
then a per-suite cost table. Each reference row of that table uses only the models
where both it and BNGsim have cold and warm timings (`n` is that count; BNGsim's row is
every model with both of its timings). Its cost columns are medians over those models,
and its `cold time ÷ BNGsim` and `warm time ÷ BNGsim` cells are geometric means of the
per-model engine/BNGsim ratios, never ratios of medians over different model sets. A
ratio above 1× means the engine was slower than BNGsim. Break-even uses the same paired
medians. Each snapshot's timing table shows pre-sim, first solve, cold and warm solve
per engine.

The full record of each job, under `jobs/`, carries everything the CSVs summarize, plus
the per-repetition times, the per-engine configuration and the environment.

## solver_stats.csv

ode and sens suites. One row per (job, engine) with a configuration: BNGsim, each of
its sensitivity configurations and its plain solve, each reference. A time says how
long a solve took; the counters say how much work the integrator did for it, so a
reader can tell an engine that takes more steps from one that pays more per step, and
check which linear solver and Jacobian the time was measured with.

| column | meaning |
|---|---|
| `suite`, `position`, `problem`, `setting` | as in correctness.csv |
| `kind` | the job: `correctness` or `timing` |
| `engine`, `engine_version` | the engine, and its version as in correctness.csv |
| `integrator`, `linear_solver`, `jacobian`, `backend` | as in timing.csv |
| `solves` | how many solves the counters are summed over: the protocol's phases, a PEtab problem's conditions with a time course (a solve to a steady state is counted apart, in the `steady_` columns, and a condition measured at t = inf alone has no time course), the runs of AMICI's last evaluation. An engine run in parts (a sens-sbml problem too large for one process) is counted over every part |
| `n_steps`, `n_rhs_evals`, `n_jac_evals`, `n_jac_rhs_evals`, `n_jac_formations`, `n_err_test_fails`, `n_nonlin_iters`, `n_nonlin_conv_fails`, `n_sens_err_test_fails`, `n_sens_nonlin_conv_fails`, `n_roundoff_steps`, `n_dense_blas_factorizations` | the integrator's counters over the job's last solve of the engine, in BNGsim's names (`Result.solver_stats`, CVODE's counts); AMICI's (`numsteps`, `num_rhs_evals`, `num_err_test_fails`, `num_non_lin_solv_conv_fails`, read at each run's last output time, where they are cumulative) under the same names. They cover the same work for every engine: each phase or condition's time course, a sens-net presimulation included (AMICI counts its `t_presim` in these, as BNGsim counts the phase). AMICI reports no Jacobian or nonlinear-iteration counts, so those are empty on its rows |
| `n_steps_backward`, `n_rhs_evals_backward`, `n_err_test_fails_backward`, `n_nonlin_conv_fails_backward` | an adjoint's backward-problem counters (AMICI's `*_b`) |
| `steady_solves`, `steady_n_steps`, `steady_n_rhs_evals`, `steady_n_newton_steps` | sens-sbml: the solves to a steady state, apart from the time courses: a PEtab pre-equilibration, and a condition measured at t = inf. `steady_solves` is how many ran. BNGsim's are its counters there: a pre-equilibration's or a time course's CVODE steps and right-hand-side evaluations, and a `steady_state` solve's (bngsim's integrates by default: its steps as `steady_n_steps`; a Newton solve's as `steady_n_newton_steps`). AMICI's are the steps it reports for its pre- and post-equilibrations (`preeq_numsteps`, `posteq_numsteps`: [Newton, simulation, Newton]), the simulation's CVODES steps as `steady_n_steps` and the Newton steps as `steady_n_newton_steps`; AMICI reports no right-hand-side count there. Empty where the job has none |
| `note` | why a row has no counters: `libRoadRunner exposes no solver counters`, `COPASI exposes no solver counters` (neither API reports them), `run_network's counters are not read` (the harness reads its trajectories only), or `not recorded` (a record from before they were); on a sens row of a snapshot before December 2026, `the last measured phase only ...`: those records kept five of BNGsim's counters, of the last measured phase, and no `solves`; on a sens-sbml row recorded before the solves to a steady state were counted apart, of a problem that has them, what its counters hold: with a pre-equilibration, BNGsim's `include its pre-equilibrations` and AMICI's `leave out its pre-equilibrations`; with conditions at t = inf, BNGsim's `leave out its steady states at t = inf, but for a time course run to one` and AMICI's `leave out its post-equilibrations, and its solves count the t = inf conditions` |

The integrator settings each reference was run with (AMICI's linear solver, nonlinear
iteration, multistep method and step limit; libRoadRunner's and COPASI's tolerances
and step limits) are in each record's `integrator_settings`, beside its configuration.

## psa.csv

psa suites. One row per (job, BNGsim PSA variant `bngsim@nc=N`): the diagnostics PSA
reported over the variant's trajectories, so its accuracy and speed at each N_c can be
read against how much of the run it actually scaled.

| column | meaning |
|---|---|
| `suite`, `position`, `problem`, `setting`, `kind` | as in solver_stats.csv |
| `engine`, `poplevel` | the variant and its N_c |
| `trajectories` | the trajectories the diagnostics are over (the correctness ensemble, or the timing's) |
| `regime` | `scaled` when some trajectory scaled (some channel fired with multiplicity above 1 while it had propensity), `exact` when none did: the ensemble was exact SSA |
| `scaled_fraction`, `crossed_fraction` | the share of trajectories that scaled, and of those whose populations crossed the activation threshold (scaling became possible) |
| `speedup_mean`, `speedup_median`, `speedup_min`, `speedup_max` | bngsim's `speedup` of each trajectory, the event-rate ratio of exact to scaled events, over the trajectories: not a wall-clock speedup, which timing.csv measures |
| `mbar_max`, `mbar_max_reaction` | the largest mean firing multiplicity of a channel over the trajectories, and its reaction (index) |
| `scaled_reactions` | the reactions that scaled in some trajectory, space-separated indices |
| `peak_population` | the largest population any trajectory reached |

A correctness job's come from each variant's `engines` entry (else `psa.accuracy`), a
timing's from its `references`.

**The PSA table.** `published/psa-net/<label>/README.md` gives, per model and N_c,
BNGsim's and run_network's warm median per trajectory and their ratio, gated on the
cross-engine correctness check at that N_c: a timing is shown only where the check
passed and both engines were timed, and the last column says why a row is blank.
The ∞ row is each engine's exact SSA under the PSA suite's own protocol and horizons,
timed in the same interleave, so it is a like-for-like anchor rather than the ssa-net
suite's exact row. *BNGsim vs run_network* is run_network's per-trajectory time over
BNGsim's (above 1, BNGsim is faster); *vs own exact* is BNGsim's exact SSA time over
its PSA time. *events* is bngsim's median exact/scaled event count per trajectory, the
diagnostic `speedup_median` of psa.csv, not a wall-clock speed-up. Accuracy against
each engine's own exact SSA is reported, not gated: *means vs exact* is the means-only
permutation max-T test, *mean shift d* is the largest |mean PSA − mean exact| in
exact-SD units with its standard error, and *variance ratio* is the median and largest
PSA/exact variance ratio over cells. The landing page's PSA table gives the same
per-trajectory warm times and BNGsim-vs-run_network ratios, with the one-shot cost per
timed ensemble (`cold/ens`) from #224.

## Older snapshots

The snapshots published before December 2026 (bngsim 0.17.2) are regenerated with
every column, filled only from what their records hold, never invented: engine
versions, linear solvers, Jacobians and backends where their configurations name them,
ensemble sizes, points, N_p (and `k_fit` from the job definition), PSA's diagnostics
and BNGsim's sens counters (of the last measured phase). What they never measured is
blank: `first_solve_*`, every ODE counter (BNGsim's and AMICI's), the sens-sbml
counters, and the manifest's `features` and `codegen_compiler`.

## Trajectories

A correctness job stores the trajectories its verdict was computed from beside its
record, as `<job id>.npz` (compressed float64, readable without pickle): every engine's
compared trajectory under the engine's name, all in the same columns, with the output
times (`time`) and the compared species (`species`: BNGsim's species names on the `.net`
path, SBML ids on the SBML path), and `run_network_sparse` where the model asks for a
sparse run. They are what `bench rescore` re-scores a verdict from.

A suite's trajectories go into its snapshot, beside each record, when they total at most
5 MB (5,000,000 bytes); otherwise none of them do. Either way a record's `trajectories`
says what the job stored and whether it is here:

| key | meaning |
|---|---|
| `file` | the `.npz`'s name, relative to the record |
| `bytes`, `sha256` | its size and SHA-256, which identify the file in or out of the snapshot |
| `arrays` | the arrays it holds |
| `in_snapshot` | `true` when the file is beside the record in this snapshot, `false` when it is not |
| `note` | when it is not: why (the suite's total against the limit) |

A record whose job stored nothing (`stored: false`, with a `reason`) names no file.
`bench publish` checks every file it ships against the size and SHA-256 its record
names, and refuses to publish if one is missing or differs.

Measured on the core suites' correctness results of November 2026, neither fits: the
ten ode-sbml files total 13.3 MB (0.1 to 3.4 MB each), and ode-net's eight total 32.7 MB
(9.2 to 9.5 MB for each of its three largest networks), before its two largest models,
which had no current result to measure.

## Attributions

`published/attributions.yaml` holds what people have established about the results,
each entry with evidence a reader can follow (`bench.attribution`). It is reviewed by
hand and committed, and `bench publish --index` applies it to every snapshot. It never
changes a verdict: a row keeps its `status` and a job its `outcome`.

| section | an entry | what it does |
|---|---|---|
| `diffs` | `suite`, `problem`, `setting`, `engine` (a reference), `version` (the reference version it was established on), `wrong` (`reference` or `convention`), `reason`, `evidence` (a URL); optionally `bngsim` (the BNGsim versions it was established on) | fills `attributed_to`, `attribution` and `evidence` on that `DIFF` row while its `engine_version` matches; otherwise the DIFF stands. Where every disagreement of a job is attributed to its reference, the summaries count the job under "BNGsim correct", with the reason; a capability whose DIFF can come from something no row shows (`sens`: BNGsim's own configurations and problem-level checks) is never counted so. Where no other tool agrees with BNGsim on the job (an agreeing row of BNGsim's own engines or checks does not count), the attributions are the only evidence that BNGsim is right, so an entry then applies only to the BNGsim versions its `bngsim` names, matched on the record's version string alone (a build that reports a release's version is taken as that release); for any other BNGsim, or without `bngsim`, its DIFF stands until someone looks again. A sweep compares BNGsim with one engine, so there an entry always needs `bngsim` |
| `issues` | `url`, `summary`, `about` (the engine it is filed about, or `bngsim`), and what it matches: `suites`, `problems`, `settings`, `versions`, `error` (a regular expression searched in the row's error) | fills `issue` on the matching rows of that engine, or `bngsim_issue` on every row of the matching jobs |
| `harness` | `engine`, what it matches (as `issues`), `reason`, `evidence` | marks a reference's failure our harness caused (`attributed_to` `harness`): it is not the engine's, so it is kept off the reference-failure ledger. `engine` may also be `engine_free`, the steady state's engine-free checks (our code, not BNGsim's), for a `DIFF` the check scored wrongly; `versions` (required) then names the BNGsim versions it was established on. Either way the job counts as not judged (our harness) unless another reference, another tool, agrees with BNGsim; then it is correct (`harness_agreed`) |
| `screening` | `suite`, `problem`, `model` (a URL at a pinned commit), `engine`, `version`, `kind`, `symptom`, `evidence`, `link`, `issue` | a failure found while screening a candidate member that was then left out, listed on the ledger (published/reference-failures.md) |

## Summaries and staleness

Several kinds of file under `published/` are generated, so that what people read cannot
drift from the data:

- `published/<suite>/<label>/correctness.csv` and `timing.csv`, written by `bench
  publish SUITE` and rewritten by `bench publish --index` from that snapshot's
  `manifest.json` and job records and `published/attributions.yaml` alone, so a change
  to their rows, or a reviewed attribution, reaches every committed snapshot without a
  rerun.
- `published/<suite>/<label>/README.md`, written by `bench publish SUITE` from that
  snapshot's `manifest.json`, `correctness.csv` and `timing.csv` alone: a header (the
  BNGsim version and build, the engine versions, the harness version and commits, the
  timing node, the date); **BNGsim's result** (below); a correctness table (BNGsim's
  result on each job and every reference's check of it); **what the reference engines
  got wrong**, by engine, each with its version, model, what failed, a one-line symptom
  and its upstream issue or `not filed yet`, then any failure our harness caused and the
  references that do not apply by design; and a timing table (absolute pre-sim and solve
  medians with their 95% CI, per engine), one per `quantity` where a suite timed more
  than one, BNGsim's own first. Each timing table gives pre-sim, first solve, cold
  (one-shot) and warm solve per engine. A speedup appears only as a view derived from one table
  (a reference's solve median over BNGsim's engine of the same quantity: `bngsim`,
  `bngsim_gradient`, `bngsim_ode`); it is not stored. It divides only times of the same
  quantity, whatever the method, and names a method that differs from BNGsim's in the
  column: `roadrunner_central_fd (central finite differences)` (how a libRoadRunner user
  gets the same sensitivities), `amici_adjoint (adjoint)` (another way to the same
  gradient). Network-free, standalone NFsim (`NFsim (standalone)`) divides both BNGsim
  settings, `nf_reject` (the NFsim vendored in BNGsim) and `nf_exact` (RuleMonkey in
  BNGsim), and `RuleMonkey vs NFsim (both in BNGsim)`, on the `nf_exact` row, divides
  BNGsim's `nf_reject` time by its `nf_exact` time. No standalone RuleMonkey is run:
  records of harness versions before 4 carry `rulemonkey` rows (RuleMonkey's own driver,
  `rm_driver`), which the tables and summaries leave out. PSA at `@nc=N` is divided by
  the same `@nc=N`.

  **BNGsim's result** counts the jobs (`summary.bngsim_result`, from the job's rows):
  *correct* where BNGsim agrees with every reference that ran (`PASS`;
  `REFERENCE_FAILED`, a reference crashed, timed out, could not run the model, or was
  refuted) or where every disagreement left is attributed to the reference or to a
  convention (`attributed_to`, a `DIFF` job outside `sens`), or where a disagreement
  is our harness's (`attributed_to` `harness`) and another reference, another tool,
  agrees (`harness_agreed`); *wrong* where a
  disagreement stands, or BNGsim failed (`EXCEPTION`) or ran out of time (`TIMEOUT`),
  each named with what it disagrees with and linked to its record and to any upstream
  issue about it (`bngsim_issue`); *declines* where BNGsim refuses the model or protocol
  in its own words (`UNSUPPORTED`); *not judged* for `BAD_TEST`, and where a
  disagreement is our harness's and no other tool agrees with BNGsim (BNGsim's own
  engines and checks do not count); *pending* for a partial
  snapshot's job with no result yet (`PENDING`), listed and counted apart from every
  other count (`jobs` does not include it). A reference's failure
  is counted apart, as the reference's, and never in BNGsim's column. The outcome codes
  are unchanged in the CSV and named under the table.
- `published/README.md` and `published/index.json`: every suite of `specs.SUITES`, its
  snapshot (the latest by `published` time, should more than one be present), the tally of its correctness outcomes, BNGsim's
  result (`bngsim_result`: `jobs`, `correct`, of them `pass`, `reference_failed`,
  `attributed` and `harness_agreed`, `wrong`, `declines`, `not_judged`, and `pending`, not among `jobs`),
  whether its release's results are `provisional` and whether the snapshot is
  `partial` (both shown beside the snapshot in the README), its `pending` jobs
  (`correctness`, `timing`), the reference engines' failures
  (`reference_failures`: `failures`, `not_filed`), and its status: `CURRENT` (with a
  note for a newer bngsim release skipped on purpose), `OUT OF DATE` with every reason,
  or `NOT PUBLISHED`, and whether the results page shows it (`shown`: its release is
  `shown_release`'s `version`).

  The pages show one release (`shown_release`: its `version`, the `builds` and the
  `node_types` of the suites shown), and follow the rules in "How results are
  presented" below. `README.md`, the front page, has **Correctness** (BNGsim's result
  totalled over the suites shown, how an answer is judged, and every simulator's
  result on the same jobs: `simulators`, from `summary.simulator_tally`, each
  simulator counted once per job at the worst result of its default or
  suite-required modes, extra modes reported apart; *failed to finish* sums `did not
  converge`, `crash` and `too slow`), **Speed** (the figure, then one table for
  repeat runs and one for a run from scratch: a row per comparison, a column per
  reference simulator, a summary per cell), **Sweeps: large collections of models**
  (one table of the sweeps that compare BNGsim with another simulator, then their
  figures; a line under the title links to it and to `sweeps.md`), any
  **Showcases**, and **Status** in a sentence. A comparison (`present.Group`) is one
  suite, or one setting of it where the settings are different calculations
  (fit-net's fixed points and whole fits; the two network-free methods), or one
  quantity (sens-net's log-likelihood gradient beside its sensitivities). Settings
  that repeat BNGsim's calculation only to add a reference's modes (ss-*'s
  `amici-direct`) are left out, and so are extra modes (`EXTRA_ENGINES`: AMICI's
  Newton modes, BNGsim's Newton, simultaneous and finite-difference alternatives) and
  `plain_solve`; the snapshot pages report them. A reference is a column by its
  family; PyBioNetFit's BioNetGen backend is the run_network column. psa-net compares
  BNGsim and run_network at each N_c, one line per model and N_c.

  `correctness.md` has, per suite, a table of BNGsim's result and each simulator's on
  every model (✓, or what went wrong), fit-net's best objectives, the **Standards
  conformance** results and the outcome codes. `timing.md` has, per comparison, a
  table of times for repeat runs and, folded, one for a run from scratch: one time per
  cell in µs, ms, s, min or h, the fastest of a row in bold, a ✗ after a wrong
  answer's time, a word where there is none, and BNGsim's speedup over each column at
  the foot; notes on how the simulators are run; then **Parameter sharding** (its
  **Sweeps** heading only points to `sweeps.md`, so that an old link still lands).
  `sweeps.md` has every sweep of the release: the front page's table of comparisons,
  every figure with data, and a table of every sweep with its data. `status.md` has every suite's snapshot, whether
  it is shown, why it is out of date, and the outcome codes. `glossary.md` defines the
  words (`present.GLOSSARY`). `results.html` (`bench.report_html`) has the front page
  (the sweep figures in it, their coordinates to 0.01 pt and their ids prefixed per
  figure) and the per-suite tables in one file with no external resource, its links to the
  repository on GitHub, sortable tables, a switch between the two costs, and the
  numbers behind a cell on hover. `figures/speedups.svg` (`bench.figures`) is the
  forest plot of every comparison: each model a dot at its ratio, the range as a
  line, the median as a mark, one panel per cost, then each sweep's median and 10th
  to 90th percentile; it carries a tooltip on each mark.

  Each model is named by its short label (`labels`, from a problem's `label`, else
  its first publication's first author and year, unique within a suite, else its id)
  linking to its file. A timing is published only where BNGsim's correctness job
  passed, or its references failed. The pages call a correctness job a test.
  `index.json` records the standards, sweeps and sharding in their own `standards`,
  `sweeps` and `sharding` arrays (below), so none enters the core `suites` totals, and
  the showcases' snapshots in a `showcases` array (the entries of
  `showcases/index.json`). Its `schema` is 2. `index.json` also records the newest
  bngsim release seen on PyPI (`bngsim_release`: the newest `version`, every final
  release in `releases`, and the day it was `checked`), the releases skipped on
  purpose (`skipped_releases`) and those whose results are provisional
  (`provisional_releases`, each with why, also said at the top of the README and in
  each such snapshot's README header).
- `published/reference-failures.md` and `.json` (`bench.ledger`): every failure of a
  reference engine on its own in the snapshot of each suite the results page shows (the rows
  of each snapshot's "What the reference engines got wrong", one per engine version,
  model and kind of failure, a reference's variants of one job together), then the
  `screening` findings of `attributions.yaml` for models no published snapshot holds,
  and BNGsim's own screening failures apart. Grouped by engine and version, each with
  the model at its pinned commit, what failed, a one-line symptom, the evidence (the
  job's record, any note) and its upstream issue, never blank: a link, or `not filed
  yet`. The counts per engine, with how many are not filed yet, lead. A failure our
  harness caused is not listed. The JSON has `engines` (`label`, `failures`,
  `not_filed`), `published`, `screening`, `extra_modes` (the non-default
  configurations, reported apart) and `bngsim_screening` (each entry: `suite`,
  `problem`, `model`, `setting`, `engine`, `engine_version`, `label`, `kind`,
  `subkind`, `symptom`, `evidence`, `issue`; a published one also `snapshot`,
  `position`, `variants`, `error`, `extra`; a screening one `how`, how it was run)
  and `pins` (the engine versions the environment pins now).

`bench publish SUITE` regenerates all of them; `bench publish --index` regenerates them
without publishing (`--offline`: judge by the release `index.json` records instead of
looking up PyPI).

A snapshot is **OUT OF DATE** (`bench.staleness`) when

| signal | from |
|---|---|
| a newer bngsim release is on PyPI than the snapshot's (pre-releases and yanked releases do not count, nor does a release listed in `published/skipped-releases.json`: it is noted beside `CURRENT` instead) | PyPI's JSON API, looked up by `bench publish` and `bench staleness` |
| the environment pins another bngsim | `pixi.toml` |
| the snapshot is partial: some of its jobs had no result when it was published (`--allow-partial`) | `manifest.json` `partial` and its `PENDING` jobs |
| the suite's members or their positions differ | `problems/` against `manifest.json` `members` |
| a member's jobs differ: a job id defined now is not in the snapshot, or one in it is no longer defined (an engine added, a setting changed) | the job list (`bench list`) against `manifest.json` `jobs` |
| a job's definition differs from the one its record was keyed on: model file (sha256), PEtab tables, protocol, verdict, harness version, setting, timing protocol, input conversion | `Job.definition` now against each record's `key_parts.job.definition` |
| the harness the records were keyed on differs: the bench version, the vendored verdict code, the environment the harness forces | `env.harness_identity()` against each record's `key_parts.environment.harness` |
| a reference engine's version differs from the one the environment pins | `pixi.toml` exact pins (libRoadRunner, COPASI, PEtab, Antimony, AMICI `1.3.0`; an AMICI built from git, as it was from a fork's tag before 1.3.0, by the label its git source in `pixi.toml` and `pixi.lock` gives it, `1.2.0 + backported fixes (wshlavacek/AMICI v1.2.0-bench.2, f9f0dfe3)`, as a job's `env.amici_identity()` names it), and `bench.fetch` (BioNetGen) against the records' `reference_versions` and BioNetGen |

All but the first are read from committed files, never from the installed environment,
so every machine gets the same answer: a job reads its engines' versions from the
environment it runs in, and here they are replaced by what the environment pins. A
withheld timing has no record, so only its correctness job's definition is compared.

Three guards keep this honest:

- `tests/test_summary.py` regenerates every page and `index.json` from the committed
  data (with the release `index.json` records) and fails on any difference, in CI's
  unit tests. A change to a spec, a snapshot or the code that would change a status
  fails there until `bench publish --index` is run and its output committed.
- `bench staleness` prints every suite's status and reasons, looking up PyPI (exit 0
  when every published suite is current, 1 when one is out of date, 2 when PyPI cannot
  be read; `--offline` uses the recorded release). `--markdown FILE` writes the
  out-of-date suites as an issue body; `--write` also regenerates the summaries.
- `.github/workflows/staleness.yml` runs `bench staleness` every Monday, on every push
  to main and on demand, and keeps one issue, "Published results are out of date",
  open and up to date while a suite is out of date (closing it when none is). It
  needs only the workflow's `GITHUB_TOKEN`, with `issues: write`; it does not push.

`published/skipped-releases.json` maps each bngsim release skipped on purpose to why,
with the date of the decision, e.g. `{"0.17.3": "skipped by decision 2026-11-25; the
next measured release is 0.17.4"}`. A skipped release never makes a snapshot out of
date; the next release that is not skipped does.

`published/provisional-releases.json` maps each bngsim release whose published results
are provisional to why, e.g. `{"0.19.0": "produced by a full rehearsal of the release
process; to be replaced by the next release's run"}`. It changes no status and no count:
it marks the release's snapshots `provisional` in `index.json` and says so in the
READMEs. Remove the entry when the results it qualifies are replaced or confirmed.


## How results are presented

The generated pages (`bench.present`) follow six rules, so that a reader cannot take
a wrong conclusion from a table. Tests in `tests/test_present.py` hold them.

1. **Paired.** Speed is compared model by model, on the models where both simulators
   gave a checked, correct answer. No statistic of one simulator's times is set beside
   a statistic of another's over other models: a simulator timed only on the easy
   models must not look faster because BNGsim's figure includes the hard ones.
2. **One direction.** Every ratio is the other simulator's time divided by BNGsim's,
   so above 1× means BNGsim was faster, on every page and in the figure.
3. **Median and range.** Over a suite's models, a comparison is the median of the
   per-model ratios, with the lowest and highest in brackets and on how many of the
   compared models BNGsim was faster: `2.9× [1.2×, 5.0×]`, *faster on 7 of 7*. The
   median is taken on a log scale (`present.log_median`): with an even count, the
   geometric mean of the middle two, so that inverting every ratio inverts the median.
   The models are a chosen set, not a random sample, so no confidence interval is
   given for the median. Over a sweep's hundreds of models, the brackets give the 10th
   and 90th percentiles instead (`present.percentile`, in log), and the share faster
   is never rounded up to 100%.
4. **Nothing dropped silently.** Where the other simulator gave no usable time (too
   slow, a crash, did not converge, a wrong answer, unsupported), the count is given
   beside the ratio (*3 too slow*). Those models are not in the median, which is the
   conservative choice for BNGsim. A wrong answer's time is shown, marked ✗, and never
   compared. A model on which BNGsim has no usable time is not compared, and the
   timing page says so.
5. **Two costs apart.** A repeat run (the model already loaded and, where the
   simulator compiles it, compiled: `sim_median_seconds`, per trajectory for a
   stochastic suite) and one run from scratch (load, compile, first run, and the shared
   BNG2.pl step where the simulator reads it: `summary._cold_value`, per ensemble) are
   separate tables, never one cell. A one-shot comparison of two ensembles of
   different sizes is not made.
6. **One number per cell**, in units people read (`present.duration`: `3.14 ms`,
   `23.0 min`); the snapshot pages keep the full record (pre-sim, first solve,
   intervals, rounds), and the HTML gives it on hover.

## Sweep snapshots

`published/sweeps/<sweep>/bngsim-<version>-<build>/` holds a whole-corpus
parity/timing, settings or structure sweep, outside the 10-member core suites:

```
provenance.json       sweep, corpus pin and size, build, engines, timing node,
                      row/timed/untimed counts, partial flag
rows.csv              one row per model, with the sweep's own outcome column
summary.md            the sweep's outcomes, attributions and timing summary
*.csv                 any setting-specific tables
```

`published/index.json` has a separate `sweeps` array, one entry per published
section, with its provenance fields and the outcome counts read from `rows.csv`;
`suites` remains the core suites and its totals exclude sweeps.
`published/sweeps.md` renders a table of every sweep linking each section's
`summary.md`, with its corpus, PASS-row count, timed count, raw `rows.csv` and
figure (`published/README.md` shows the comparisons and their figures). A
structure sweep has no timing, so its timed cell is `–`. The **Sweep figures**
are generated from those same
committed rows: `published/sweeps/figures/*.svg` (parity against the legacy
stack, libRoadRunner, COPASI and AMICI, network-free engines, settings against
their defaults, KLU against built-in and BLAS/LAPACK dense, and model structure).
Every panel names its source sweep, and each parity axis names its engine
(libRoadRunner, COPASI or AMICI), so a point can be traced to the `rows.csv` linked
in the table. A targeted partial section (the LAPACK routing build, for example)
is listed separately and gets its own figure; the full-corpus snapshots remain
the source for the corpus figures. The figures are a function of the committed
rows alone, so `bench publish --index` regenerates them and the summary test
fails if the committed SVGs differ. Sweep sections are not judged by `staleness.assess`,
which is core-member/job based; `bench sweep plan` and the section's
`provenance.json` are their freshness authority.

## Sharding snapshots

`published/sharding/bngsim-<version>-<build>/` holds the BNGsim-only
parameter-sharding study (`sens_shard`), outside the core suites. It covers the
six single-phase `sens-net` members, each with an `auto` and, where the fitted
set is another parameter selection, a `fitted` setting: 16 jobs (8 correctness,
8 whole-node timing). `bench sharding publish` writes it, and refuses a missing
or stale job, more than one BNGsim build, or timing from more than one node type.

```
manifest.json        bngsim identity and build features; host (names and scheduler
                     ids removed) and timing node; members with their settings,
                     protocols and shard plans; the shard grid, serial/base
                     references, verdict and timing protocol; every job; and the
                     SHA-256 and size of every file below
sharding.csv         one row per (problem, setting, actual shard configuration):
                     requested worker counts (aliases included), chunk_size,
                     n_chunks, n_workers, serial/base/band seconds, wall and CPU
                     seconds with their intervals, speedup over serial, the
                     fastest configuration of the member/setting, and the
                     correctness and timing outcomes and errors
README.md            the best wall configuration and speedup per member, then
                     every configuration
jobs/<job id>.json   every correctness and timing record, scrubbed by the same
                     rules as a suite snapshot
```

`bench publish --index` adds a `sharding` array to `index.json` (one entry per
snapshot: build, node, job/configuration counts, outcomes, the best speedup and
the per-member best configurations) and a **Parameter sharding** section to
`published/README.md`, shown when the snapshot is of the release the page shows,
with two figures, regenerated by `--index`: `benefit.svg`, the members where
sharding pays (a wall-clock speedup of at least 1.5× over the coupled serial
solve on two or more workers), their wall and CPU time against workers beside the
serial time and the ideal, and `speedup.svg`, every member's speedup and parallel
efficiency, including the small ones where sharding costs more than it saves. The
snapshots themselves are written only by `bench sharding publish`; `--index` does
not re-render them. A sharding manifest is not a core-suite manifest, so
`summary.snapshots` (and the core suite tables and totals) leaves it out.

## Standards snapshots

`published/standards/` holds conformance sets that are not core suites, so they
have no positions 1–10 and no per-member job table:

```
published/standards/sbml-semantic/bngsim-<version>-<build>-sbml-<suite commit>/
    manifest.json        standard, bngsim, conventions, engine_conventions,
                         engines, counts, harness, files
    conformance.csv      one row per case: each engine's support/status/error/
                         max error/wall time, and BNGsim's official outcome
    tag_support.csv      one row per (suite tag, engine): support and pass/fail
    sbml_test_suite_results.json  fair payload, including per-engine summaries,
                         the BNGsim defaults run and per-tag support
    score_results.json   the official-equivalent payload, with `_meta`
    record.json          bench provenance and freshness key
    README.md
published/standards/sens-conformance/bngsim-<version>-<build>/
    manifest.json        standard, bngsim, AMICI, counts, files
    conformance.csv      one row per oracle/fixture
    oracle.json          the six analytic-oracle records
    fixtures.json        the seven AMICI-fixture records
    arbitration.json     finite-difference arbitration for the fixtures that ran
    record.json          bench provenance and freshness key
    README.md
published/standards/dsmts/bngsim-<version>-<build>-dsmts-<suite commit>/
    manifest.json        standard, bngsim, counts, harness, files
    conformance.csv      one row per case: outcome, strict pass, Z/Y failures
    cases.json           per-variable Z/Y detail and annotations
    record.json          bench provenance and the exact suite pin
    README.md
published/standards/discontinuity/bngsim-<version>-<build>/
    manifest.json        standard, bngsim, AMICI, counts, known/left-out marks, files
    runs.csv             one row per run: case, family, point, engine, class,
                         outcome/note, ratios, warned_by, known issue, left-out reason
    record.json          counts by engine/class/family and coverage
    amici_coverage.json  which cases AMICI could be given, and why
    README.md            class tables per engine and family, and the caveats
```

`published/index.json` has a separate `standards` array; `suites` remains the
core suites. `published/README.md` renders a “Standards conformance” section
when one exists. Standards snapshots are scrubbed by the same rules as suite
snapshots, and are not subject to `staleness.assess` (which is member/job
based): their `record.json` key is the freshness authority.
