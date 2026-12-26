# Sweeps

The core suites ([core_suites.md](core_suites.md)) answer, for ten curated models per
feature and format, whether BNGsim is right and what it costs. A **sweep** asks the
same two questions of BNGsim and **one other engine** over a whole public corpus: the
breadth tier of [DESIGN.md](DESIGN.md) §3.4. Ten models can show that BNGsim is right
where it was checked; a corpus of a thousand shows how often it agrees with an
established engine on models nobody picked for it, where the two part ways, and what
each costs across the whole range of model sizes, from a handful of species to
thousands. Each sweep runs with the harness's own engines, fork isolation, per-engine
budgets, verdicts and timing protocol, and is kept out of the suites' tables.

When the code disagrees with this note, one of the two is wrong and gets fixed.

## 1. The sweeps

| Sweep | Pair | Corpus | BNGsim reads | The other engine reads | Parity finding | Timings |
|---|---|---|---|---|---|---|
| `rr-sbml` | BNGsim vs libRoadRunner | `biomodels` (992) | the SBML | the SBML | ODE trajectories | warm solve, first solve, pre-sim |
| `copasi-sbml` | BNGsim vs COPASI | `biomodels` (992) | the SBML | the SBML | ODE trajectories | warm solve, first solve, pre-sim |
| `rr-net` | BNGsim vs libRoadRunner | `bngl-ode` (585) | the BNG-generated `.net` | SBML exported from the `.net` | ODE trajectories | warm solve, first solve, pre-sim |
| `amici-ode-sbml` | BNGsim vs AMICI | `biomodels` (992) | the SBML | the SBML | plain ODE trajectories | warm solve, first solve, pre-sim |
| `amici-sens-sbml` | BNGsim vs AMICI | `biomodels` (992) | the SBML | the SBML | trajectories **and** full forward sensitivities (trajectories alone where the model has no parameter to differentiate) | forward-sensitivity solve, with each engine's plain solve beside it; first solve, pre-sim |
| `amici-ode-net` | BNGsim vs AMICI | `bngl-ode` (585) | the `.net` | SBML exported from the `.net` | plain ODE trajectories | warm solve, first solve, pre-sim |
| `amici-sens-net` | BNGsim vs AMICI | `bngl-ode` (585) | the `.net` | SBML exported from the `.net` | trajectories **and** full forward sensitivities (trajectories alone where the model has no parameter to differentiate) | forward-sensitivity solve, with each engine's plain solve beside it; first solve, pre-sim |
| `rr-antimony` | BNGsim vs libRoadRunner | `ssys` (117) | the Antimony text (`Model.from_antimony`) | libantimony's SBML of the same text | ODE trajectories | warm solve, first solve, pre-sim |
| `amici-ode-antimony` | BNGsim vs AMICI | `ssys` (117) | the Antimony text | libantimony's SBML of the same text | plain ODE trajectories | warm solve, first solve, pre-sim |
| `amici-sens-antimony` | BNGsim vs AMICI | `ssys` (117) | the Antimony text | libantimony's SBML of the same text | trajectories **and** full forward sensitivities (trajectories alone where the model has no parameter to differentiate) | forward-sensitivity solve, with each engine's plain solve beside it; first solve, pre-sim |
| `rm-nfsim` | BNGsim's RuleMonkey (`nf_exact`) vs BNGsim's NFsim (`nf_reject`) | `bngl-nf` (227) | BNG-XML | BNG-XML | ensembles of the observables; standalone NFsim 2.0.3 breaks a tie | time per trajectory of `nf_exact`, `nf_reject` and standalone NFsim |
| `bngsim-run_network` | BNGsim vs BioNetGen's run_network | `bngl-ode` (585) | the BNG-generated `.net` | the same `.net` | ODE trajectories | BNGsim's warm solve against a fresh run_network process per solve, first solve, pre-sim (BNGsim's; run_network's is inside every solve) |
| `bngsim-run_network-ssa` | BNGsim vs run_network, exact SSA | `bngl-ssa` (425) | the `.net`, whole counts | the same `.net` | ensembles of the species | time per trajectory |
| `bngsim-bng3-net` | BNGsim vs BioNetGen 3 | `bngl-ode` (585) | the BNG-generated `.net` | the same `.net`, through BNG3's BNGL actions | ODE trajectories | BNGsim's warm solve against BNG3 re-reading the `.net` in every solve, first solve, pre-sim (BNGsim's; BNG3's read is inside every solve) |
| `bngsim-bng3-sbml` | BNGsim vs BioNetGen 3 | `biomodels` (992) | the SBML | the network derived from the SBML for run_network, through BNG3's BNGL actions | ODE trajectories | as `bngsim-bng3-net`; a model with no faithful derived network is `NOT_APPLICABLE`, and, as in every pairwise sweep, timing is on the models where the two engines agree |
| `scipy-net` | BNGsim vs SciPy | `bngl-ode` (585) | the BNG-generated `.net` | the same `.net`, its equations written in NumPy by the harness | ODE trajectories | warm solve, first solve, pre-sim; a network the harness does not write is `NOT_APPLICABLE` |
| `scipy-bngsim-rhs-net` | BNGsim vs SciPy | `bngl-ode` (585) | the BNG-generated `.net` | BNGsim's own right-hand side and Jacobian of the same `.net` | ODE trajectories (of the two integrators: the equations are the same code) | warm solve, first solve, pre-sim |
| `scipy-scan-net` | BNGsim vs SciPy, new parameters before every solve | `bngl-ode` (585) | the BNG-generated `.net` | as `scipy-net` | ODE trajectories at each of 21 parameter sets | time per solve in a pass over the sets, first solve, pre-sim; a network with no parameter to vary, or one the harness does not write, is `NOT_APPLICABLE` |
| `scipy-bngsim-rhs-scan-net` | BNGsim vs SciPy, new parameters before every solve | `bngl-ode` (585) | the BNG-generated `.net` | as `scipy-bngsim-rhs-net` | ODE trajectories at each of 21 parameter sets (of the two integrators) | time per solve in a pass over the sets, first solve, pre-sim |
| `bngsim-nfsim` | BNGsim's NFsim (`nf_reject`) vs standalone NFsim 2.0.3 (driven by BNG2.pl) | `bngl-nf` (227) | BNG-XML | BNG-XML (through BNG2.pl) | ensembles of the observables | time per trajectory of `nf_reject` and NFsim |

The harness now pins BioNetGen 2.9.7 / NFsim 2.0.3. Published snapshots made before
that pin used 2.9.6 / 2.0.2 (or earlier) and are marked out of date; their versioned rows
remain the record of those runs.

AMICI is the one engine with two sweeps on each of its corpora: `amici-ode-*` for
plain ODE integration and `amici-sens-*` for full forward sensitivities. The names
say which is which, and the published sections carry the same names. The two do
not share compiled AMICI models: the build cache's key includes
`generate_sensitivity_code`, the observation model and fixed parameters, so a plain
ODE build is made for `amici-ode-*` even where `amici-sens-*` has already compiled
the same SBML. A sensitivity build can run a plain trajectory, but it is not the
build a plain-ODE user would make, and its compile cost is not the plain one's.

Why each:

- **rr-sbml, rr-net.** libRoadRunner is a widely used SBML ODE simulator with no code in common with BNGsim.
  Running both on every BioModels file, and on every network BioNetGen generates from
  the BNGL corpus, measures how often two independent ODE solvers give the same
  trajectories, at tolerances tight enough that a pass is an agreement of two
  converged solutions, and what each costs to load and to solve, warm, on the same
  models.
- **copasi-sbml.** COPASI is the other widely used SBML ODE simulator, and the core
  suites already show it is much slower than BNGsim. This is the one sweep that
  measures that claim over a whole corpus rather than ten models: every BioModels
  file, BNGsim against COPASI, with libRoadRunner and AMICI as the third engines on
  a DIFF. There are no COPASI sweeps on the BNGL corpora, for SSA, sensitivities or
  steady state. COPASI gets the sweep's per-engine wall budget (20 min), and a timing
  stops at the usual cap (5 rounds minimum, 20 at most, 120 s of measuring), so a slow
  model is a recorded timeout rather than a run that never ends. It was first a
  one-off study (`once` in `bench.sweeps`), but the pages show only the newest
  release's sweeps, so it vanished from them when 0.21.0 was published; it is now a
  release sweep, run with every release. On bngsim
  0.20.0 the two engines agreed on 939 of the 992 models (all 939 timed); COPASI's
  warm solve was 6.47× BNGsim's geometric mean (95% CI 6.13–6.83), and its
  pre-simulation cost 0.179× (0.172–0.186). The other 53: 28 BAD_TEST, 9 DIFF, 5
  EXCEPTION and 11 REFERENCE_FAILED; four DIFFs were attributed to COPASI, one to
  both, and four are unattributed.
- **amici-ode-sbml, amici-ode-net.** AMICI is also an independent ODE integrator, so
  these sweeps compare plain ODE trajectories with it over the same corpora as the
  sensitivity sweeps, with the ODE sweeps' verdicts and arbiters. They answer the
  integration question on every model, including one with no parameter to
  differentiate, and keep that cost apart from a sensitivity solve's.
- **amici-sens-sbml, amici-sens-net.** Parameter fitting needs gradients, and AMICI is a widely
  used engine for the forward sensitivities of SBML models. These sweeps compare BNGsim's CVODES forward
  sensitivities with AMICI's on every model, with respect to every parameter there is
  to differentiate (§3), and the cost of a forward-sensitivity solve on each side.
  AMICI's code generation and C++ compile are its pre-simulation cost, measured cold
  and reported apart from the solve. A model with no parameter to differentiate has
  no sensitivity comparison: it falls back to the plain ODE pair, and its row says
  so (`compared` is `trajectories`, and it is not counted in the sensitivity ratios).
- **rr-antimony, amici-ode-antimony, amici-sens-antimony.** Antimony is the text form many
  modelers write ODE models in, and BNGsim reads it itself (`Model.from_antimony`),
  where libRoadRunner and AMICI are given the SBML libantimony writes from it (what
  tellurium and AMICI's own `antimony2sbml` hand them). These sweeps run the rr and
  AMICI pairs, plain ODE and forward sensitivities, with the same verdicts, arbiters
  and timing, on every model of a public corpus written directly in Antimony:
  lanl/ssys's 117 test models, ODE systems from the S-system and power-law literature
  and from systems biology, most of them written as rate rules rather than reactions,
  which neither the BioModels nor the BNGL corpora exercise much. Each engine's
  record says which path it read.
- **rm-nfsim.** BNGsim simulates a rule-based model without a network in two ways:
  rejection of null events (the NFsim it embeds, `nf_reject`) and exact event times
  (the RuleMonkey it embeds, `nf_exact`). They are different algorithms for the same
  law, so on every network-free model they must agree in distribution; where they do
  not, one of them is wrong, and standalone NFsim 2.0.3, as BioNetGen runs it, says
  which. The timing answers which of the three gets the same ensemble faster:
  `nf_reject` against NFsim, `nf_exact` against NFsim, and `nf_exact` against
  `nf_reject`, each a ratio of times per trajectory. The harness runs no standalone
  RuleMonkey: `nf_exact` is the RuleMonkey the BNGsim wheel embeds, whichever version
  that is.
- **bngsim-run_network, bngsim-run_network-ssa, bngsim-nfsim.** BioNetGen's own
  simulators are what a BNGL model's author ran, on the inputs BioNetGen writes:
  run_network reads the generated `.net` for ODE and exact SSA, and NFsim the
  BNG-XML, each as BNG2.pl runs it. These sweeps put BNGsim against them on every
  model of the BNGL corpus that each can run: whether BNGsim gives the answer
  BioNetGen gives on the same file, and what each costs. run_network is a fresh
  process per solve, so its timed solve includes reading the `.net`, as a BNG2.pl
  `simulate` does; BNGsim's load is its pre-sim, measured apart. ODE: run_network as
  BNG2.pl runs `simulate_ode` (dense CVODE), BNGsim holding `atol` exactly as
  run_network does. Exact SSA runs on the subset of networks small enough for an
  ensemble (§2, `bngl-ssa`), every non-integer initial count rounded half up for
  both engines. Network-free: BNGsim's `nf_reject` (the NFsim it embeds) against
  standalone NFsim 2.0.3, so this compares an engine with its own upstream; the
  rm-nfsim sweep compares BNGsim's two methods with each other.
- **bngsim-bng3-net, bngsim-bng3-sbml.** BioNetGen 3 (BNG3) is BioNetGen 2's C++
  successor and a separately installed 3.x package (the PyPI/import name
  `bionetgen` is shared with PyBioNetGen, which is not BNG3). On a BNGL corpus it
  reads the same `.net` as BNGsim and run_network, through `readFile` and `simulate`
  BNGL actions with BNG3's own native CVODE backend, never its optional BNGsim
  backend. On BioModels it does not read the SBML itself (that would test its
  Atomizer): it reads the same network derived for run_network, and a model with
  no faithful derived network is `NOT_APPLICABLE`, not a BNG3 failure. The
  derivation already checks that BNGsim on the derived `.net` reproduces BNGsim on
  the SBML. What it cannot do is make BNG2's conversion a BNG3 result: a BNG3
  disagreement on the derived network is a normal `DIFF`, recorded and arbitrated
  like any other, not a statement about the conversion. As in every pairwise
  sweep, the timed comparison is the subset where the two simulators agree: the
  whole corpus has a parity finding, and only a `PASS` is timed and contributes
  ratios. BNG3 re-reads the `.net` in every run, so its timed solve includes that
  input work, like run_network's fresh process but without the process start.
  There is no BNG3 Antimony sweep: BNG3 reads no Antimony (the core ode-antimony
  suite likewise leaves BNG3 out). The separate SBML processing study
  ([sbml_success.md](sbml_success.md), `tests/test_sbml_success.py`) measures
  BNG3's own SBML conversion (`from_sbml` + `write_net`) beside BNGsim's, and
  every simulator's success with its own denominator.
- **scipy-net, scipy-bngsim-rhs-net.** SciPy is what a Python user without a simulator
  solves ODEs with. It has solvers and no models, so what it is given decides both what
  the comparison means and most of what it costs. The two sweeps are the two ends of
  that range:
  - `scipy-net` is SciPy without BNGsim. The harness writes the network's equations in
    NumPy from the `.net` (`bench.numpy_rhs`, which has no BNGsim code in it), and
    `scipy.integrate.solve_ivp` integrates them with `method="LSODA"` and no Jacobian.
    It is an independent check of BNGsim. The harness does not write a network with a
    `Sat` or `MM` rate law or the function `mratio`; that is 5 of the 585, and each is
    `NOT_APPLICABLE`, not a SciPy failure.
  - `scipy-bngsim-rhs-net` is the fastest of the ways of using SciPy tried in
    [#292](https://github.com/lanl/bngsim-benchmarks/issues/292): BNGsim's C++
    right-hand side and Jacobian (`Model.rhs`, `Model.jacobian`), given to
    `scipy.integrate.odeint`, whose loop over the steps is compiled where `solve_ivp`'s
    is Python. It compares the integrators and the cost of calling through Python. It
    does **not** check BNGsim's reading of a network, which both sides share.

  Both integrate with LSODA, a method from the same family COPASI uses, at the sweeps'
  tolerances. SciPy reports success for a solution that is not a finite number, so the
  harness refuses one. `solve_ivp` returns only LSODA's count of right-hand-side
  evaluations; `odeint` returns its steps and Jacobians too. Both sweeps are one-off
  studies (`once`) of the SciPy release that `pixi.toml` pins, run on demand
  ([#292](https://github.com/lanl/bngsim-benchmarks/issues/292)).
- **scipy-scan-net, scipy-bngsim-rhs-scan-net.** The other sweeps time the same solve
  again and again. A fit or a parameter scan sets new parameter values before every
  solve. These two sweeps time that, for the same two ways of using SciPy, as one-off
  studies too. Each engine loads the model once. The harness's NumPy equations take the
  parameters as inputs, so SciPy pays for new values, not for new equations. The
  parameter sets, and what a set that fails does to the result, are in §3.

For **every model** a sweep records one **parity finding** and, where the two engines
agree, each timed engine's absolute times: its one-time *pre-simulation* cost (load,
code generation, compile), measured once and cold; its *first solve* after that; and
its warm *solve* median with a bootstrap 95% CI. A ratio of two engines' times is a
derived view in the reports, never stored. In `rm-nfsim`'s records the `bngsim` side
of the outcome vocabulary is `nf_exact`: EXCEPTION means BNGsim's RuleMonkey failed,
REFERENCE_FAILED its NFsim.

## 2. Corpora

Each corpus is a manifest, `sweeps/corpora/<corpus>.json`, built by
`tools/build_sweep_corpora.py` from lanl/bngsim's own parity corpora at one pinned
lanl/bngsim commit, or, for `ssys`, by `tools/build_ssys_corpus.py` from lanl/ssys at
one pinned commit (each read with `git show <commit>:<path>`, so the manifest describes
that commit exactly). Every model file is pinned by repository, commit, path and the
sha256 of its bytes, fetched and checked like a spec's (`bench sweep fetch`), and
carries its DESIGN §4.3 provenance class. What a corpus leaves out is listed in its
`excluded` block with the reason.

| Corpus | Models | From | Pinned files | Protocol | Excluded |
|---|---:|---|---|---|---|
| `biomodels` | 992 | bngsim `rr_parity/ode_jobs.json` (the jobs whose SBML is in temp-biomodels) | sys-bio/temp-biomodels @ `6a09daf` (the ode-sbml suite's pin), sha256 from bngsim's `temp_biomodels_manifest.json` | the time course of the SED-ML the job names (`t_start`, `t_end`, `n_steps`, an `output_start` where the SED-ML starts its output later), with that SED-ML's algorithm parameters every engine can be given (below); the SED-ML is pinned beside the SBML by its own sha256 | 331 read from the BioModels REST API (19 curated, 312 non-curated): not in temp-biomodels at the pin |
| `bngl-ode` | 585 | bngsim `bng_parity` (895 BNGL from RuleHub, BNGL-Models and RuleMonkey), the ODE models `ode_fullnet` generated a network for | lanl/bngsim @ `08f4fe4b`, `parity_checks/bng_parity/models/...`, sha256 of the vendored bytes (three are bngsim's `__PATCHED` copies; the upstream origin and its sha256 are recorded beside) | the model's own `generate_network` and the time course `ode_fullnet` resolved from its own actions (571; 14 its default of 100 time units in 100 steps) | 7 whose network generation did not finish in 300 s |
| `bngl-ssa` | 425 | the BNGL models whose network is small enough for an exact-SSA ensemble, by a probe of run_network's own (below; `tools/build_ssa_subset.py`): 332 of `bngl-ode`'s, and 93 of bng_parity's stochastic track, the models whose own actions run exact SSA (none of them in `bngl-ode`) | as `bngl-ode` | the model's `generate_network` and its ODE time course (a track model: its own representative SSA `simulate`, the longest, as bng_parity picks it), on at most 100 output intervals, with the probe's ensemble sizes | 270, each with the rule it breaks (below) |
| `ssys` | 117 | lanl/ssys's Antimony test collection (its `TEST_MODELS.md`): every `.ant` of `test_models1/` to `test_models4/`, all of class `test` (ssys's own validation suite, published equations with initial conditions and horizons its authors chose), MIT | lanl/ssys @ `138ca971`, sha256 of the bytes | the file's own `// @SIM T_START=.. T_END=.. N_STEPS=..` line (ssys's defaults 0 and 500 for a key it leaves out); its other keys (`EPS_INIT`, `EPS_SLACK`, settings of ssys's recasting) are kept beside the entry and applied by no engine | none (a file with no `@SIM` end time, or one libantimony cannot read, would be) |
| `bngl-nf` | 227 | bng_parity's network-free track (the 235 jobs whose methods include `nf`) | as `bngl-ode` | the model's representative network-free `simulate` (the one of longest span, `parameter_scan` included), its `t_end`, `n_steps` and `gml` resolved against the model's parameters, run from the seed species; the model's `generate_network` where bng_parity also runs it on a network (57), for exact SSA as an arbiter | 8 with no network-free simulate whose `t_end` resolves (their actions are commented out) |

**The exact-SSA subset** (`bngl-ssa`). The candidates are the 585 `bngl-ode` models
and the 110 models of bng_parity's stochastic track whose own actions run exact SSA
(its jobs whose methods include `ssa`; their authors wrote them for SSA, in molecule
counts). The cost of an exact-SSA trajectory is its number of reaction events, which
a network's size does not tell: it depends on the populations and rates. So BioNetGen
decides: for each candidate, `tools/build_ssa_subset.py` generates the network, rounds
its initial counts half up (as every SSA engine then reads it) and draws ONE trajectory with run_network `-p ssa`
from seed 1. A model is a member when (1) its time course starts at 0; (2) its network
has at most 2000 species; (3) the probe finishes within 10 s, so 100 such trajectories
can fit the 20-minute engine budget; and (4) it fires between 1 and 10^6 events
(run_network's `TOTAL STEPS`). A rebuild adds (5): the ensemble the probe plans
(its replicates times its seconds) is at most half the engine budget, a margin for a
one-trajectory probe and a busier node (basal_egfr_signaling_hela_s3's run_network
ensemble took 661 s in the bngsim 0.19.0 sweeps, against the 534 s its probe plans);
the committed manifest predates it, and its one member past the bound is
`rulehub.tutorials.nativetutorials.fceriji.fceri_ji` (819 s planned). A rebuild that
applies it to the committed members must drop the member from the manifest by
hand, or reuse their probes (`--probes` takes a scratch file, not committed, which
can be written from the manifest's `probe` and `size` entries): probing
again moves every member whose new probe crosses an ensemble-size threshold (0.1 s,
1 s), or rule 3 or 5, and each such move restales that member's jobs. The probe
shares no code with BNGsim, so the subset cannot leave a model out because BNGsim
would be slow or wrong on it. Each member
draws 1000 trajectories per engine where the probe took at most 0.1 s, else 100, and
its timing ensembles are 100, 20 or 5 trajectories by the same probe. Of the 585
`bngl-ode` models, 332 are members; 137 are slower than 10 s a trajectory, 47 past
10^6 events, 34 start after t = 0, 17 fire nothing, 9 have a negative propensity,
which run_network refuses (exact SSA is undefined there), 2 crash run_network (signal
11) on a network none of whose reactions has a non-zero rate, and 7 have a network
BNG2.pl 2.9.5 did not generate when the subset was built. Of the 110 track models, 93 are members; 8 are past
10^6 events, 5 slower than 10 s, 1 starts after t = 0, and 3 have no SSA `simulate`
whose `t_end` resolves.
The subset is pinned in the manifest with each probe's numbers, and rebuilt when the
`bngl-ode` corpus or the BioNetGen pin changes.

**An Antimony model's variables.** Antimony makes a variable it is given no type for a
global parameter, and in 51 of the 117 ssys files every ODE variable is one, integrated
by a rate rule (`X' = ...` with no `species X`). None of the SBML readers here reports
a parameter as a state, so the harness hands every engine the text with each such
variable declared a species (`species X, Y;` before the model's `end`), in the model's
default compartment of size 1: its rule, its initial value and every expression
reading it are unchanged, so the ODE is the same (`pair_ode.declare_states`; a
declaration that would change anything else is refused, BAD_TEST, the harness's
limit). The record keeps the declared names and the sha256 of the pinned and the
handed text. What is compared is every variable the model integrates, by SBML id
(`ode.sbml_species`), rate-rule species included, on the sensitivity path too. An id
that BNGsim renamed (from bngsim 0.20.0, `_ant_t` for `t`, as for any word its
expression evaluator keeps for itself) is found by the id that `describe()` gives the
new name (`_common.bngsim_names`), a parameter of the sensitivity set too. A
`t_start` other than 0 (one ssys model starts at 6) is the ODE path's output start;
the sensitivity path shifts the course to 0 as for SBML (§3).

**SED-ML algorithm parameters.** Where a model's SED-ML sets the step cap
(KISAO:0000467, `max_step`), the internal steps per output interval (KISAO:0000415,
`max_steps`) or whether to integrate the model reduced by its conservation laws
(KISAO:0000216, `reduced_model`), the protocol carries it and every engine that can
apply it does, as in the ode-sbml suite (`ode.SEDML_KISAO`); an engine that cannot
cap its step (run_network) is not asked to run that model. A run that ignores its
SED-ML's settings can disagree for the harness's reasons, not the engines'
(docs/evidence/winter2017_maxstep.md). 415 of the 992 SED-MLs set at least one: one
caps the step (Winter 2017), 415 set `max_steps` and 413 `reduced_model`. AMICI
counts its `max_steps` over the whole run, not per output interval, so wherever it
runs it gets the SED-ML's count times the run's output intervals; on a model whose
SED-ML sets none it runs on its own default, 10,000 steps for the whole run, and a
run that uses that up fails as AMICI's own, with the limit named in its error. The
AMICI sweeps' sensitivity path takes `max_steps` that way for AMICI
(`sedml_max_steps` in the record) and none of the others yet, and its records say so
(`sedml_not_applied`); BNGsim's sensitivity path keeps its own default there, a
batch of steps per output interval that it retries while the run advances.

Each sweep sets its own tolerances: `rtol` 1e-9 and `atol` 1e-12 for every
deterministic sweep, the tolerances lanl/bngsim's `rr_parity` forces on both engines,
so that a pass is the agreement of two converged solutions. bngsim's per-model
adjudications in `ode_jobs.json` (a tolerance override, "RoadRunner steps over a
pulse", ...) are carried in each entry as `bngsim_adjudication`, for triage, and **not
applied**: every model runs the sweep's one protocol, and a DIFF is attributed by the
sweep's own checks. In the sensitivity sweeps (amici-sens-*, settings-sens-*), BNGsim
takes `atol` as a plain float, its own per-species ceiling, in the sensitivity solve,
its plain partner and the tight re-runs alike. The other engines take it as a scalar, so
BNGsim's tolerance is the same or tighter: conservative for its times. On a `.net`, the
ODE sweeps' BNGsim holds `atol` exactly instead, as run_network holds its `-a` (DESIGN
§5.6); so does an amici-sens-net model with no parameter to differentiate, which is
compared on its trajectories alone through the ODE pair.

## 3. Jobs, results and reports

A sweep's jobs are generated from its corpus manifest, never from the problem specs:
`<sweep>/<model>/<engines>/auto/<kind>`, e.g.
`rr-sbml/biomd0000000627/bngsim-vs-roadrunner/auto/correctness`. The sweep's name is
the capability segment, so no sweep job shares an id, a path or a report with a suite
job. One correctness and one timing job per model, run by the pair modules
`bench.capabilities.pair_ode`, `pair_sens`, `pair_ssa` and `pair_nf`, which reuse the
`ode`, `sens`, `ssa` and `nf` capabilities' engines, preparation and verdicts
unchanged:

- **correctness**: each side builds and solves cold in its own forked child under a
  per-engine wall budget of 20 minutes (an engine over it is a recorded TIMEOUT:
  REFERENCE_FAILED for the other engine, TIMEOUT for BNGsim), then the verdict: the
  ODE gate (bngsim's vendored deterministic verdict AND the per-species check, DESIGN
  §6.4); for the AMICI sensitivity sweeps, that gate on the trajectories AND the
  sensitivity column verdict (DESIGN §5.6) on the semi-scaled `p dy/dp`; for the
  network-free sweeps (`rm-nfsim`, `bngsim-nfsim`), the permutation max-T test on
  means and variances (DESIGN §5.3, alpha = 1e-3), on 100 trajectories per engine (50
  for a
  model lanl/bngsim's cost tiers class as slow, 20 as glacial, whose trajectories take
  minutes); for `bngsim-run_network-ssa`, the same test on the species, on the
  subset's ensemble sizes (§2). The outcome vocabulary is the suites', with one
  reference: a BNGsim that ran out of its budget is TIMEOUT whatever the other engine
  did (one other engine failing beside it is no evidence that the model is at fault;
  BAD_TEST is left for a BNGsim error beside the other engine's, and for a model the
  harness cannot prepare). A budget is a budget wherever it is: bngsim's own codegen
  compile wall (`Codegen compilation timed out after 600 s (56.2 MB C source at -O0)`,
  raised as a `CodegenBuildError`) is a TIMEOUT too, not an EXCEPTION
  (`_common.budget_expired`, DESIGN §6.1). A settings sweep that has no sensitivity to
  compare -- a model with no parameter to differentiate, where the AMICI sweeps fall
  back to comparing trajectories against AMICI but two settings of BNGsim have nothing
  to fall back to -- is `NOT_APPLICABLE`, not BAD_TEST. In the AMICI sensitivity and network-free sweeps BNGsim's
  refusal of a protocol in its own words is UNSUPPORTED, also whatever the other
  engine did, as in the nf suites (a model an AMICI sensitivity sweep compares on its
  trajectories alone takes the ODE sweeps' rule, which has no such refusal). In
  `bngsim-nfsim` the `bngsim` side is
  `nf_reject` (EXCEPTION means BNGsim's NFsim failed, REFERENCE_FAILED standalone
  NFsim); in `rm-nfsim` both sides are BNGsim's, so a failure of either is BNGsim's
  (TIMEOUT, UNSUPPORTED or EXCEPTION, never BAD_TEST or REFERENCE_FAILED). Where the
  other engine is a derived-network reader and the SBML has no faithful BNGL form
  (BNG3 on BioModels), the model is `NOT_APPLICABLE`: no comparison exists, so it
  is not a BNGsim result, not a BNG3 failure, and its timing is withheld. The same holds
  where the harness does not write a network's equations for SciPy (`scipy-net`). A record
  written before this rule (2026-12-06) can carry another label for the same stored
  errors: `bench sweep gather` lists such correctness jobs in `relabel.txt` beside its
  reports (re-run them with `bench sweep run --jobs-from <reports>/relabel.txt
  --correctness-only --force`), and publish counts them as not current.
  The trajectories (ensembles, tensors) are stored beside the record, arbiters'
  included.

  The **scan sweeps** (`capabilities.pair_scan`) compare the two engines at 21 parameter
  sets a model: the network as written, then 20 seeded draws (`sweeps.SCAN_SERIES`). A
  draw multiplies each parameter by its own factor between 1/2 and 2, uniform on a log
  scale. The parameters that vary are those written in the `.net` as a number other than
  zero that a reaction rate or an initial amount depends on. A compartment's size is not
  one of them: BNG2.pl writes it into the rates as a number. Output is at most 100
  intervals. Each set has its own ODE verdict and its own time limit, an equal share of
  the engine's budget. A set that only BNGsim fails at makes the model BNGsim's failure;
  one where the two disagree makes it a DIFF, arbitrated at the worst set with that set's
  values written into the network; one that only SciPy fails at makes it
  REFERENCE_FAILED. A set neither engine can solve is counted and left out: a model need
  not have a solution at values its author did not choose. The parameter values are
  stored beside the record. One timed repetition is a pass over the sets both engines
  solved: for each, set the parameters, reset to the initial amounts they imply, solve
  and keep the species. The rows give the pass's time divided by its number of solves.
  On a model where a pass would take the slower engine more than 20 s, it is over the
  first sets only, at least 3.
- **timing** is the sweep's agreement subset. Every pairwise sweep, whatever its
  engines or corpus, times only the models whose two simulators agree: a current
  correctness PASS. A model where they disagree, where the other engine failed or
  was refuted, or where BNGsim failed, is not timed (its row says why it is
  withheld); its parity finding is still reported. The engines are interleaved
  round-robin on one pinned core
  (DESIGN §7), each built once cold first, its first solve timed apart, then timed
  warm, every kept repetition checked against the first run; the AMICI sensitivity
  sweeps interleave each side's plain solve beside its sensitivity solve. Measuring
  stops early once the ratios the sweep's rows report are known closely enough: from
  the fifth measured round on (the suites' minimum, so each engine's interval in the
  rows
  rests on as many rounds as before), as soon as the 95% bootstrap interval of every
  such ratio (whole rounds resampled, the same rounds for both engines, as each
  engine's own interval is) has a half-width of at most 2% of the ratio
  (`sweeps.TIMING_STOP`; in a settings sweep, every setting's ratio to the default).
  Otherwise the suites' rule stops it: at 20 rounds, or once 5 rounds and 120 s of
  measuring are done. The record's `repetitions.stop` says which rule stopped it,
  after how many rounds, and each ratio's last interval. Replayed on the recorded
  repetitions of 129 pilot timings, the early stop ran 8% less wall time. It stopped
  71 of them early; their ratios moved by 0.5% (median), 2.6% (95th percentile) and
  4.3% (most) from what all their rounds gave, and in 56 of the 71 the all-rounds
  ratio lay inside the interval it stopped on (an interval from few rounds of a
  drifting machine is narrower than it should be). An engine that is
  a fresh process per solve or trajectory (run_network, standalone NFsim through
  BNG2.pl) has no warm solve: its timed unit is the whole process, start-up and the
  model's read included, so a ratio against it says as much about the process as
  about the integrator, and the summary labels it so ("per solve, run_network a
  fresh process each") and leads with the engines' own account of their solve where
  there is one. run_network is timed on its process alone, its output read after the
  timed call, and launched from a copy on the job's node-local scratch, not from the
  repository's `.cache`, which may be network storage (the record's
  `run_network_launch` says where it ran, and so does the row's
  `run_network_launched_from`; a timing whose copy failed or did not launch ran
  from `.cache`, and is shown but not counted, and `bench sweep publish` refuses
  the section until that timing is re-run with `--force`, or `--allow-partial` says
  it is a pilot). A timing whose other engine could
  not be timed says which and why in its row's `timing` cell, and is not counted
  where that engine is in the headline ratio (in `rm-nfsim`, an untimed standalone
  NFsim leaves `nf_reject/nf_exact` counted). Nor is a timing that is not current
  counted (in the settings sweeps too): its row shows its times, and its `timing`
  cell says what changed since it ran. Network
  generation and the SBML export are model preparation, charged to neither side
  (recorded). Each engine's version, integrator, linear solver, Jacobian,
  code-generation backend and solver counters (steps, right-hand-side and Jacobian
  evaluations, where the engine reports them) are recorded beside its times, as in
  the suites.

**The sensitivity set** of the AMICI sensitivity sweeps is every parameter there is to
differentiate, the full forward sensitivities with no subset: on a `.net`, every
parameter written as a number that reaches a reaction rate or an initial amount
(`independent`, as the sens-net suite differentiates); in SBML, every constant global
parameter no rule, initial assignment or event sets, with a non-zero value, that a
kinetic law, a rate rule or a species' initial assignment reads, directly or through
assignment rules and function definitions (both engines seed the sensitivities of an
initial state a parameter sets), and every reaction-local parameter with a non-zero
value (158 of the 992 BioModels have no global rate parameter, 148 of them keep their
constants local), but not a parameter the size of a compartment holding a compared
amount-only species reads, directly or through rules and initial assignments: the
harness converts BNGsim's concentration to an amount by the size, not by its
sensitivity, so AMICI's dV/dp term would blame BNGsim (no BioModels or ssys model has
one); on an Antimony model, the SBML rule on libantimony's SBML of the text
the engines are handed. A
local parameter is `_lp_<reaction>_<parameter>` to BNGsim and `<reaction>_<parameter>`
to AMICI (libsbml's local-parameter converter, which AMICI's importer runs);
libRoadRunner cannot set a local parameter, so its finite differences read a copy of
the SBML with the locals promoted the same way. Every parameter left out is recorded
with why. A model with no parameter to differentiate is compared on its trajectories
alone, BNGsim against AMICI through the ODE pair, and its record says why its
sensitivities were not. Outputs are the state species (in SBML units on the SBML
path; on an Antimony model every variable it integrates, §2) and, on a `.net`, its
observables. AMICI's state for a `hasOnlySubstanceUnits` species is its amount, BNGsim
reports its concentration, and the harness multiplies BNGsim's by the compartment's
size at t0 (an assignment rule's or initial assignment's value where one sets it). Where
the size varies in time (a rate rule, an event, or an assignment rule that reads the
time or a state), no constant converts one into the other, so AMICI's side is refused
(UNSUPPORTED, so REFERENCE_FAILED), as amici-ode-sbml refuses it where AMICI does not
integrate the size. On biomd0000000856, whose cell volume grows, the amounts had
differed by V(t)/V(0), and BNGsim was blamed (#312). A size an assignment rule holds
constant is not refused: biomd0000001027's Liver is `ModelValue_57 * 0.0549`. The time
course runs from t = 0: an SBML
output start is not used (every output time from the start is compared), and a
`t_start` other than 0 shifts the course to start at 0, which a model that reads the
clock cannot take: such a model is not run here (BAD_TEST, the harness's limit, not
BNGsim's), and rr-sbml runs it on its own time course.

**AMICI's compiled models.** AMICI's code generation and compile depend only on what
it is given, and take from seconds to hours, so a sweep's AMICI build is stored and
reused like every other job's (`bench.amici_cache`). The plain-ODE sweeps compile it
without sensitivity code and the sensitivity sweeps with it; the build's options are
part of its cache key, so the two never share a build or a pre-sim. The correctness
job compiles a
model once, and every later correctness run with the same inputs and AMICI build
imports it (on the pilot's smallest models, a correctness job of 23 s became one of
3 s). The timing job compiles it again, on the timing node, so its pre-sim is that
node's, unless the stored compile took over 600 s (five of the 0.19.0 sweeps' builds,
718-1,167 s) or fails there, and then imports it. A reused
build's config says so (`codegen_seconds_source` "cache", the compile seconds measured
when it was made, on that job's node), and the row keeps the source beside the
pre-sim (`other_codegen_from`, `compiled` or `stored build`, and
`other_codegen_built_on`, the CPU it was built on), so a compile time read from the
store is never taken for one measured on the timing node: the summary's pre-sim ratio
leaves such rows out, and says how many it left out.

Results go to `results/sweeps/` (`bench sweep run --results`), reports to
`reports/sweeps/` (`bench sweep gather`): per sweep a CSV and a JSON of one row per
model, and a `summary.md` with the outcome and attribution tallies and, over the
models where both engines agreed, the geometric mean of each solve-time ratio and of
the pre-sim ratio with its 95% CI. A row holds

- the finding: the outcome, what was compared, the worst disagreement, the
  arbitration's attribution of a DIFF (`attribution`, `attributed_wrong`), the
  engines that refuted the other engine (`refuted_by`), and what
  `published/attributions.yaml` says about the row (`reviewed_attribution`,
  `reviewed_reason`, `evidence`, `issue`, `bngsim_issue`; its entries name the sweep
  as their `suite`);
- per timed engine (`bngsim_`, `other_`, and in the AMICI sensitivity sweeps
  `bngsim_ode_`, `other_ode_`; in `rm-nfsim` `nf_exact_`, `nf_reject_`, `nfsim_`; in
  `bngsim-nfsim`
  `nf_reject_`, `nfsim_`): `version`,
  `presim_s`, `codegen_from` and `codegen_built_on`, `first_solve_s`, `solve_s` with
  `solve_ci_low` and
  `solve_ci_high`, `own_solve_s` (a network-free engine's own measure of its solve per
  trajectory -- BNGsim's simulate calls, NFsim's reported simulation time -- apart
  from the start-up a fresh NFsim process pays inside its wall time), `backend`,
  `linear_solver`, `jacobian`, `n_steps`, `n_rhs_evals`, `n_jac_evals`;
- `timing_rounds` and `timing_stop`: how many rounds the timing measured, and which
  rule stopped it (`ci_half_width`, the early stop of §3; `budget`; `max_rounds`; empty
  for a timing recorded before the early stop);
- `counted`: whether the row's timing counts (both engines agreed, every repetition
  reproduced, both engines of the headline ratio timed, the timing current, and,
  in the run_network sweeps, run_network launched from its scratch copy), and the
  derived ratios (`ratio_<a>_over_<b>`) where it does. In the
  AMICI sensitivity sweeps the plain solves timed beside the sensitivity solves are
  checked in the timing job against them (finite, the same trajectory by the ODE gate,
  every repetition reproducing the first): `plain_checked`, and
  `ratio_other_ode_over_bngsim_ode`
  only where it is true (a record from before the check, or one whose AMICI was not
  timed, leaves it empty). A model compared on its trajectories alone (no sensitivity
  set) is timed on its plain ODE solves, which its row holds under `bngsim_ode_` and
  `other_ode_`, never under `bngsim_` and `other_`; it gives no ratio and is not
  counted (its AMICI build has no sensitivity code, unlike the plain solves the plain
  ratio compares);
- the model's structure (`structure_<field>`, §8): Jacobian nonzeros and density, LU
  fill, conservation laws, the stiffness indicator; for a network-free model its
  molecule types, rules and seed species. `structure_outcome` is the structure job's
  outcome: `not current` where its record is of another BNGsim build or another file of
  the model (the fields are then left empty, never shown from it), `missing` where it
  has not run.

`bench sweep publish` writes a sweep's published section,
`published/sweeps/<sweep>/bngsim-<version>-<build>/`: the same rows (`rows.csv`), the
summary and the provenance (the corpus pin, the bngsim build and its features, every
engine's versions, the timing node type), from one build on one node type, all read from
the records. A section is complete only when every model has a current correctness
result and every timing that result allows has run; otherwise publish refuses, unless a
pilot passes `--allow-partial`, and the provenance says `partial` (with `untimed`, the
rows whose timing is missing). The core suites' `published/<suite>/` and their summary
tables never include a sweep.

## 4. Attribution of a DIFF

A DIFF is never masked. What the sweep adds, in the same correctness job, is **which
engine is wrong**, by checks that each may name a side (`bench.arbitration`):

| Check | ODE sweeps (including the plain AMICI sweeps) | AMICI sensitivity sweeps | rm-nfsim | bngsim-nfsim | bngsim-run_network-ssa |
|---|---|---|---|---|---|
| a **third engine** at the protocol's settings, compared with each side | SBML: AMICI and COPASI; `.net`: run_network on the same `.net` (libRoadRunner in `bngsim-run_network`) and COPASI on the exported SBML | trajectories: run_network (`.net`) or libRoadRunner (SBML), and COPASI (on the SBML; on a `.net`, the SBML exported from it), each its own check; sensitivities: central finite differences from run_network (`.net`) or libRoadRunner (SBML), each column judged only where its own two-step error estimate resolves it | standalone NFsim 2.0.3 (the tiebreaker), exact SSA by run_network where the network is finite (independent of both) | exact SSA by run_network where the network is finite (independent of the network-free engines); BNGsim's `nf_exact` beside it, recorded without a vote | COPASI's and libRoadRunner's exact SSA on the exported SBML (each where it simulates the jump process exactly), and the exact moments where every propensity is at most linear |
| a **tight-tolerance re-run** of both sides (rtol a thousandth, at least 1e-12; atol a thousandth) | yes | yes | -- | -- | -- |
| a **capped-step re-run** of both sides, the step at most a tenth of the output interval (or the SED-ML's cap, if smaller; engines that cannot cap their step, run_network and COPASI, are not asked to) | yes (not in `bngsim-run_network`: run_network cannot cap its step) | -- | -- | -- | -- |
| a **fresh draw** of both ensembles from new seeds | -- | -- | yes | yes | yes |

The plain AMICI sweeps use the ODE column with their own third engines: libRoadRunner
and COPASI on SBML and Antimony, run_network and COPASI on a `.net`. The AMICI
sensitivity sweeps check a trajectory disagreement against the same two, on the
sensitivity protocol's grid and in its units (SBML units: COPASI's concentration of a
`hasOnlySubstanceUnits` species is multiplied by its compartment's size, as BNGsim's
is), so a split between them comes out unattributed, as it does in the ODE sweeps.
On BioModels with an event triggered by equality with a scheduled time, BNGsim and
COPASI fire it and libRoadRunner and AMICI do not; with libRoadRunner as its only
trajectory arbiter (and its finite differences as the sensitivity one), amici-sens-sbml
put six of those DIFFs on BNGsim in 0.21.0 (#308).

The COPASI sweep, `copasi-sbml`, uses libRoadRunner and AMICI. The BNG3 sweeps
use libRoadRunner and COPASI on either corpus (on `.net`, both read the SBML exported
from it), so a disagreement is checked against engines independent of both BNG3 and
BioNetGen 2. BNG3 can cap its step, so the capped-step re-run applies to it. The SciPy
sweeps use run_network and COPASI, and SciPy can cap its step.

A third engine agreeing with one side and not the other votes against the other. A
re-run whose two sides agree gives the converged answer; a side whose protocol run is
off it is wrong at the protocol's settings (both sides off it: `both`). A fresh draw
that passes means the disagreement was a false alarm of the test (`not_reproduced`).
The DIFF is **attributed** when at least one check voted and every vote names the
same side; otherwise it is **unattributed** -- no check decided, or two checks name
different sides -- and the record says which, for manual triage. Every check's
evidence, settings and trajectories are kept.

**Refutation**, the suites' rule, turns a disagreement that is plainly the other
engine's own into its failure. In the ODE sweeps (including the plain AMICI sweeps),
where at least two arbiters agree with BNGsim and disagree with the other engine, and
none agrees with it (`ode.refute`), the other engine's verdict records `refuted_by`
and the outcome is REFERENCE_FAILED, as for a crash. In the AMICI sensitivity sweeps,
a sensitivity disagreement the finite differences refute -- on every column AMICI
fails, they agree with BNGsim and disagree with AMICI, two independent engines against
one (`sensitivity.refuted`) -- is AMICI's, and so is a trajectory disagreement its two
third engines refute by the ODE rule; each part's verdict records `refuted_by`. The
outcome is REFERENCE_FAILED only where each part passed or was refuted: AMICI's
trajectories refuted beside sensitivities that fail unrefuted stay DIFF, with their
attribution. In `rm-nfsim` both sides are
BNGsim's, so a disagreement is never a reference's failure: it stays DIFF, with the
side the tiebreaker puts it on.
The stochastic suites refute no reference, so neither do `bngsim-nfsim` and
`bngsim-run_network-ssa`: a disagreement stays DIFF, with its attribution.

**Reviewed attributions.** What the automatic checks cannot settle, a person settles
with BNGsim-independent evidence (DESIGN §4.1) in `published/attributions.yaml`, with
the sweep's name as the entry's `suite`: a DIFF put on the other engine at its
version, our harness's part in a failure, an upstream issue. The reports and the
published rows show it beside the finding; the outcome is never changed.

Before a DIFF is put on the other engine, the harness is checked first: the SED-ML's
settings (§2), species units (an amount against a concentration), species an engine
holds fixed (COPASI omits them from its output by design; the harness fills them at
their value), and seed counts that are not whole numbers (rounded half up for every
network-free engine).

## 5. Running, and cost

```sh
bench sweep list                      # the sweeps, their corpora, job counts
bench sweep list --names --release    # what a release run queues (one-offs omitted)
bench sweep fetch                     # download and check every corpus file
bench sweep run rr-sbml --sample 10 --kind correctness --workers 8   # a pilot
bench sweep submit rr-sbml --config <correctness config> --kind correctness
bench sweep submit rr-sbml --config <timing config> --kind timing    # timing node only
bench sweep plan --slurm-config <timing config>   # what is left (timing judged on its node type)
bench sweep gather --slurm-config <timing config>   # reports/sweeps/ (timings current on its node type)
bench sweep cost                      # node-hours of the full sweeps, from measured results
bench sweep publish rr-sbml           # published/sweeps/rr-sbml/<build>/
```

`--sample N` takes N models of a sweep's corpus spread evenly over its sizes (the
smallest, the largest and evenly spaced ranks between). `bench sweep cost`
interpolates each job kind's measured wall time over the corpus's size ranks and
sums it (so the largest model counts once, not N/10 times), adds each job's measured
worker start-up, and divides by the workers a node runs. `bench sweep submit` packs
jobs into array tasks exactly as `bench submit` does; its batch script runs `bench
sweep run`. For a release run, submit each sweep's correctness to a correctness
partition first (`--kind correctness`), then its timing to the timing node type
(`--kind timing`), which packs only the timing jobs whose correctness result is a
current PASS: correctness can run anywhere, at any parallelism; timing only on the
one node type the run's timing uses (DESIGN §7.4), one timing worker per node.
`tools/sweeps_run.py` does all of that for every release sweep, and
`tools/release_run.py go VERSION` runs it right after the suites, in the same run
worktree; its `status` and `publish` cover the sweeps ([release_run.md](release_run.md)).
A one-off study (the four SciPy sweeps) is launched on demand with `bench sweep`, not
queued by every release. The pages show only the newest release's sweeps, so a one-off
study's section stays in `published/sweeps/` but is not shown once a newer release is.

## 6. Pilot and cost

Each release's sweeps start from a pilot: a few models of every sweep, spread over its
corpus's sizes, run end to end, from which `bench sweep cost` prices the full sweeps.
The latest pilot, its outcomes and that cost are in [sweeps_pilot.md](sweeps_pilot.md).

## 7. The settings sweeps: are BNGsim's defaults the right ones?

A default is a bet on the whole range of models. The settings sweeps take every model
of a corpus and run BNGsim under its defaults and under each alternative of one
setting, every other setting left at its default
(`bench.capabilities.bngsim_settings`):

| Sweep | Corpus | Setting | Default | Alternatives |
|---|---|---|---|---|
| `settings-ode-sbml`, `settings-ode-net` | `biomodels` (992), `bngl-ode` (585) | backend of the right-hand side | interpreted below 256 species, compiled C at or above | `exprtk` (interpreted), `cc` (compiled C), `mir` (the MIR JIT) |
| | | linear solver | automatic (built-in dense, KLU or BLAS dense by size, density and LU fill) | `dense` (forced built-in dense), `lapack_dense` (forced dense with `BNGSIM_LAPACK_DENSE=1`; unavailable on a build without LAPACK), `klu` (forced KLU) |
| | | KLU ordering | COLAMD (SUNDIALS' default) | `klu_amd`, `klu_colamd`, both forcing KLU, where the bngsim build exposes the choice (lanl/bngsim#2176 asks for it); bngsim 0.19.0 does not, so the variants are recorded as unavailable |
| | | Jacobian | analytical | `fd` (finite differences) |
| `settings-sens-sbml`, `settings-sens-net` | `biomodels`, `bngl-ode`: the AMICI sweeps' problems | sensitivity corrector | staggered | `simultaneous` |
| (`rm-nfsim`'s rows) | `bngl-nf` (227) | network-free method | `nf_reject` (what `method="nf"` runs) | `nf_exact` |

The ODE and sensitivity settings sweeps use the pairwise sweeps' protocols (rtol 1e-9,
atol 1e-12; for sensitivities every parameter). The harness keeps bngsim on its C
compiler (`BNGSIM_CODEGEN_JIT=cc`), so the default's compiled backend is `cc`; the
`mir` variant sets `BNGSIM_CODEGEN_JIT=mir` for its own build only. The network-free
method needs no jobs of its own: `rm-nfsim` already times both engines per trajectory
where their ensembles agree, so its rows are this setting's.

The targeted KLU/built-in-dense/LAPACK-dense routing evaluation, with its separate
benchmark-build provenance and the large-sparse and high-fill regimes, is in
[KLU vs BLAS/LAPACK dense: routing evidence](lapack-routing.md).

**Correctness** runs the default and every alternative cold, each in its own fork under
the 20-minute budget, and judges each alternative's answer against the default's (the
ODE gate; for sensitivities, the gate on the trajectories and the sensitivity column
verdict). Each variant's record says what it ran (backend, linear solver, Jacobian, and
the KLU ordering where the build takes one), so an alternative that left BNGsim's
choice as it was -- a forced dense solver on a model the default already solves
dense -- is marked `same_as_default`. BNGsim does not report its KLU ordering, so the harness
records the one each variant asked for, or the keyword's default where it asked for
none (`klu_ordering_ran`). An alternative the bngsim build lacks (`mir`, or `klu` and
the KLU orderings, by the build's own features: `bngsim.capabilities()`) is not run and
is recorded as unavailable. The outcome: PASS when every alternative agrees with the
default, DIFF when one changes the answer (that is a finding about the setting: which
models it breaks), REFERENCE_FAILED when one failed and none disagrees, and EXCEPTION,
TIMEOUT or UNSUPPORTED when the default itself failed or BNGsim declined the model.

**Timing** runs wherever the default ran: the default and every alternative that
agreed with it, interleaved round-robin on one pinned core (DESIGN §7), each built
once cold -- its pre-sim -- with its first solve timed apart, then timed warm, every
kept repetition checked against its first run. An alternative that failed or
disagreed is not timed, and the record says why.

**Reports.** Each row holds, per variant, its status, `same_as_default`, its
disagreement with the default, its pre-sim, first solve and warm solve with its CI,
what it ran and its step count, and its warm solve's ratio to the default's (a derived
view). Per setting (`reports/sweeps/<sweep>.<setting>.csv`, and the published
section's `<sweep>.<setting>.csv`): each model's default time and each alternative's
ratio to it; and the summary says on how many models the default is the fastest, and
the fastest or within 10% of it, each alternative's geometric-mean ratio with its 95%
CI, where an alternative changed the answer or failed, and lists the models where the
default is not within 10% of the fastest, with the fastest alternative and its ratio.
On a model where an alternative ran the default's own configuration
(`same_as_default`), its ratio is the default's time over itself, noise: the row keeps
it, and the summary leaves it out of that alternative's geometric mean and of the race
for fastest, and counts those timed models apart ("ran as the default on N (left
out)"). A model where no alternative was timed in a configuration of its own (each ran
as the default, failed or disagreed) has nothing to compare the default with: it is
not counted for the default either, and the summary says how many there were. A mean
over one model is given as that model's ratio, with no interval.

## 8. Each model's structure

How two engines compare on a model depends on what kind of model it is, so every row
carries the model's structure, computed once per model by the structure sweeps
(`structure-biomodels`, `structure-bngl-ode`, `structure-bngl-nf`, `structure-bngl-ssa`,
`structure-ssys`;
`bench.capabilities.structure`): one job per corpus model, on any node, no timing.
Each reads the model as the other sweeps do (the SBML file; the network its own
`generate_network` builds; an Antimony model's text as BNGsim is handed it, §2) and
records, from BNGsim's model of it:

| Field | What it is |
|---|---|
| `species`, `reactions` | the state and reaction counts as BNGsim loads the model: BNGsim's own counts, which can differ from the model's (an SBML model's rule-set species count as species, a reversible reaction BNGsim splits counts twice, a rate rule counts as a reaction). The structure sweep's rows show them as `bngsim_species` and `bngsim_reactions`, beside `species` and `reactions`, the model's own counts as the corpus has them (libsbml's for an SBML file; none for bngl-nf, whose corpus records no size). `jacobian_density` is relative to BNGsim's species count |
| `jacobian_nnz`, `jacobian_density` | the structural nonzeros of the ODE Jacobian df/dx, and their fraction of species², from the sparsity pattern BNGsim derives for its linear solver; with BNGsim's estimate of the LU factor's fill (`lu_fill_estimate`) |
| `conservation_laws` | the number of independent linear conservation laws of the stoichiometry |
| `stiffness_span` | the stiffness indicator: max \|Re λ\| × (t_end − t_start), over the eigenvalues λ of the Jacobian at the initial state, dense, for up to 2500 species. It counts the time constants of the fastest decaying mode in the protocol's horizon, about the steps an explicit method would need to stay stable, so a value far above the number of output points means the time course is stiff on that horizon |
| `stiffness_ratio` | the classic stiffness ratio, max \|Re λ\| / min \|Re λ\| over the decaying modes (Re λ < −1e-9 max \|λ\|, so the conservation laws' zero modes are left out); recorded beside the span, and less robust (a nearly conserved slow mode makes it large) |

Both stiffness numbers are taken at t0: they indicate, they do not measure the run (the
solver counters in the timing records do that). A network-free model whose network is
not finite has no Jacobian: its job records the BNG-XML's `molecule_types`,
`reaction_rules` and `seed_species`, and, where the corpus names a `generate_network`
(57 models), the finite network's fields as well. Every other sweep's rows show these
as `structure_<field>`, read from the structure job of the model's corpus, and only
from a record that is current (the BNGsim build and the model file the job would run
now), with that job's outcome as `structure_outcome`; a published section takes the
structure records its rows show into its one-build check, and its provenance counts
the rows whose structure is not shown (`structure_not_shown`, also in its summary). A
release run queues the structure sweeps first (`tools/sweeps_run.py`).
