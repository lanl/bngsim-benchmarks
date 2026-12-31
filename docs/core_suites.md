# Core suites

The core layer is a set of suites, each one bngsim feature on one input format, with
exactly 10 published, verified models in a fixed order (DESIGN §3.2). This file records
each suite's members and what they cover. The specs under `problems/core/` are the
source of truth for membership; `bench list` prints every suite in order, and a suite
name selects its jobs (`bench run ode-net`). A verified problem whose full protocol is
too long for a routine refresh is a **showcase** instead: it keeps its jobs, but no suite
membership, so suite selection, publication, staleness and release runs leave it out
([showcases](showcases.md)).

**Clean members (2026-11-25).** A member is a model that BNGsim and every reference that
applies to it run to completion and answer right: no crash, timeout, refusal
(UNSUPPORTED), missing output, or reference found wrong. A reference that does not apply by
design (run_network on an SBML file with no faithful BNGL form) is not a failure. Where a
member choked a reference and a verified alternative meets the suite's own admission rule,
the alternative replaced it, and the member's spec stays, in no suite, so its result stays
reproducible. Where no such alternative exists, the suite keeps its most informative
members and says why below. A member where BNGsim is the one that is wrong would stay: it
is a bug to fix in BNGsim (none is, in the deterministic suites).

**BNG3 is an alternate simulator in the ODE core suites.** `ode-net` and `ode-sbml`
both append `bng3` to their engine set (`ode.engines_id()`), so every member is
checked against BioNetGen 3 as well as BioNetGen 2's run_network, libRoadRunner,
COPASI and AMICI. BNG3 reads the generated `.net` directly on `ode-net` and the
network derived from the SBML for run_network on `ode-sbml`; it is not an
`ode-antimony` engine because BNG3 reads no Antimony. Its version is part of those
jobs' `reference_versions`, so a BNG3 upgrade re-runs them. The pairwise
whole-corpus versions of these checks are `bngsim-bng3-net` and `bngsim-bng3-sbml`
([sweeps.md](sweeps.md)).

**Catalyst.jl is a reference in the ODE and SSA core suites.** `ode-net`, `ode-sbml`,
`ssa-net` and `ssa-sbml` append it to their engine sets, so every member is checked
against and timed beside Julia's reaction-network simulator. It reads the generated
`.net` and the published SBML as they are, through Julia importers; a file an importer
cannot read is Catalyst.jl's failure and the member stays. Three rules keep the
comparison fair:

- **Defaults meet defaults.** `catalyst` names no solver, and Julia picks one. The ODE
  suites also run `catalyst_fbdf`, one documented expert setting (FBDF with a sparse
  symbolic Jacobian and KLU), reported on the snapshot pages and not in the headline.
  The two are one simulator when a disagreement is judged.
- **No model is edited** to suit an importer.
- **Julia's start-up is reported apart** (`startup_seconds`).

It is in no whole-corpus sweep and not in `ode-antimony`: it reads no Antimony. The
version and the lock file of the packages it runs with are part of those jobs'
`reference_versions`, so moving either re-runs them.

## ode-net: ODE on the `.net` generated from published BNGL

Members are ordered by network size. Positions 1, 3, 5, 7 and 9 also seed the Antimony
ODE suite (#38). Every source is pinned at `wshlavacek/BNGL-Models` main `e1ea38c`.

| # | problem | species / reactions | dynamics | stiffness ratio, peak (sustained) | evidence | how it entered |
|---|---|---|---|---|---|---|
| 1 | `cell_cycle_mitotic_oscillator_lang2024` | 7 / 14 | oscillator (limit cycle, 137.8 min) | 2.7e4 (3.6e2) ‡ | `equations` (+ the publication's oscillation onset) | replaces Vilar 2002 (2026-11-25) |
| 2 | `tcr_signaling_bistability_lipniacki2008` | 37 / 97 | bistable switch | 1.2e3 (1.2e3) ‡ | `data` + `equations` | top-up: bistable switch; also a seed member of ssa-net and psa-net |
| 3 | `scaffolded_mapk_cascade_kocieniewski2012` | 85 / 487 | relaxation (monostable) | 3.0e3 (2.8e3) † | `data` + `theory` | seed |
| 4 | `mek_isoform_erk_feedback_miller2026_kocieniewski2013` | 109 / 689 | transient (EGF-induced ERK pulse) | 3.3e6 (1.0e6) ‡ | `data` + `equations` | replaces Lang 2024 `_fitted` (2026-11-25) |
| 5 | `shp2_regulation_and_function_barua2007` | 149 / 1032 | relaxation (monostable) | 2.1e4 (2.1e4) † | `data` + `structure` | seed |
| 6 | `early_fceri_signaling_faeder2003` | 354 / 3680 | transient | 1.8e5 (1.75e5) ‡ | `data` + `equations` | replaces Barua 2013 (2026-11-25) |
| 7 | `combinatorial_egfr_signaling_blinov2006` | 356 / 3749 | transient, then relaxation | 5.8e4 (2.7e2) † | `data` | seed |
| 8 | `endothelial_vegfr2_and_cd47_signaling_zhang2023` | 870 / 5602 | transient | 7.3e9 (1.3e8) ‡ | `data` + `structure` | top-up: fills the gap between 356 and 1612 species |
| 9 | `mapk_adaptive_resistance_frohlich2023` (`_preeq`) | 1612 / 17516 | transient (EGF-induced pERK pulse in vemurafenib-adapted cells) | 5.8e9 (1.7e9) ‡ | `author_file` + `equations` | replaces the seed's Faeder 2003 `_fyn` variant, which is not published; seeded with the authors' steady state |
| 10 | `ksr1_raf_mek_inhibitor_response_imoto2026` | 2709 / 27457 | relaxation with overshoot | 2.6e8 (2.6e8) ‡ | `data` | top-up: thousands of species |

Stiffness ratio is max |Re λ| / min over nonzero |Re λ| of the ODE Jacobian along the
model's own trajectory. Peak is the maximum over time; sustained is the median.

- † From bngsim's Jacobian characterization of the seed models: conservation-reduced
  Jacobian.
- ‡ Computed for this suite on the record's reference `.net` (or the `.net` BNG2.pl
  generates from the pinned file): bngsim's analytical Jacobian at 16–40 points of the
  model's own horizon (rtol = atol = 1e-8), with conservation modes
  (|λ| < 1e-10 · max |λ|) dropped. That cutoff caps the ratio at 10^10, and 8 and 9 come
  within a factor of 2 of it. For 9 the dropped modes are exactly its 10 conservation laws
  at every sampled time (n − rank S), with a gap of at least 50× to the smallest kept
  mode. For 8 the peak is its first sample, where the smallest kept mode sits just above
  the cutoff, so its sustained value is the robust number.

KSR1's ODE job stays in this suite; its much longer 20-dose steady-state protocol is a
[showcase](showcases.md), not a routine ss-net member.

### What the suite spans (DESIGN §3.2, ODE)

| axis | members |
|---|---|
| size | 7 to 2709 species, roughly log-spaced (6 and 7 sit together at 354 and 356) |
| linear-solver policy | bngsim's automatic policy takes its built-in dense solver on 1–4 and KLU on 5–10 (on Darwin x86 the Linux wheel has no LAPACK, so the BLAS-dense branch never runs). Each correctness result records the branch every member takes. |
| relaxation to steady state | 3, 5, 10 |
| transient pulse | 4, 6, 8, 9 |
| oscillator | 1 |
| bistable switch | 2 |
| strongly stiff | every member reaches a peak ratio above 10^3; 2 only just, 8, 9 and 10 above 10^8 |

### Reference failures (members 8–10)

The suite cannot reach ten clean members without losing its upper half. Members 8, 9 and
10 are the only verified BNGL models in BNGL-Models from 409 to 2709 species that run as
one ODE phase (Kocieniewski 2026, 609 species, needs a pre-equilibrated variant upstream;
Barua 2007 `_shp2phos` fails its Fig. 5 check; Faeder 2003 `_fyn` is not published; Mu
2010 is a two-phase protocol), and size is the axis this suite exists to span. So they
stay, with their references' failures recorded:

- **COPASI** (all three) was recorded as failing, a `KeyError` on a species that no
  reaction changes: Zhang 2023's `PTEN(PIP3docking)`, `mTOR(aktbd)`, `RasGDP(rafbd)` and
  `I`; Fröhlich 2023's `$`-clamped `RAFi` and `EGF`; Imoto 2026's three `$`-clamped drugs.
  That failure was our harness's, not COPASI's ([COPASI and fixed
  species](#copasi-and-fixed-species), below); since 2026-12-04 the harness fills those
  columns, so COPASI is compared on all three.
- **AMICI** (9, 10) does not finish its SBML import and C++ compile within the per-engine
  budget of 3600 s.

BNGsim agrees with every reference that ran on all three (libRoadRunner and run_network;
AMICI on Zhang 2023).

- **BioNetGen 2.9.7**, which the harness pins, generates Fröhlich 2023's network with
  the same 1612 species and 17516 reactions as 2.9.6 (the two `.net` files differ only in
  their version line) and the same parameter/reaction content as 2.9.5 (2.9.6 added unit
  annotations to the `.net` comments). 2.9.4 refused it: its new check that an
  Arrhenius rate law's activation energy not depend on the energy pattern's parameter
  rejected the file's 14 `Ea0_*` (each `-ln(kf) - phi*dG`, the authors' own
  parametrization, `labsyspharm/marm2-supplement` @ `7e97789`), although BioNetGen's rate
  law keeps kr/kf = exp(dG) whatever Ea0 is. 2.9.5 removes the check
  (RuleWorld/bionetgen#360).

### COPASI and fixed species

COPASI records no fixed entity in a time series (`CTimeSeries::init` skips every
`CMath::SimulationType::Fixed` one, by design), and it holds fixed more than what an SBML
declares fixed: a species that no reaction, rule or event changes, such as one that is only
a catalyst or a modifier, is one COPASI marks unused (`CModelEntity::isUsed` false) and
holds fixed. Every other engine reports such a species, at its initial value throughout,
and the harness compares it, so reading COPASI's output by every compared id raised a
`KeyError` (`not in index`). Until 2026-12-04 that was published as COPASI's failure, on
ode-net's Lang 2024 `_fitted` (`cell__CCND`), Barua 2013 (`I`), Zhang 2023, Fröhlich 2023
and Imoto 2026, ode-sbml's Hornberg 2005 (`EGF`), Smith 2013 (11 species) and Koo 2013
(`s1`, `s15`, `s18`, `s24`, `s119`), and the screened DiCamillo 2016, Smith 2010 and
Padala 2017. It was our harness's. Plain python-copasi 4.49.312 (`importSBML`, an LSODA
time course, the time series' SBML ids) and BASICO 0.93 leave out exactly the same
species on Hornberg 2005, Smith 2013 and Koo 2013: each a `REACTIONS` species that
nothing in its SBML changes, and each (on Hornberg 2005 and Koo 2013, where it was
checked) one COPASI marks unused, outside its variable species.

The harness (ode harness version 7, ssa 3: `bench.capabilities.copasi_fixed`) now fills
a compared species COPASI leaves out with COPASI's own value of it, and only when both
hold: COPASI holds it fixed (declared `FIXED`, or unused), and the SBML COPASI read gives
nothing that could change it over a run (a boundary species, or net stoichiometry 0 in
every reaction; no rule or event sets it; its compartment's size is constant). Every
filled species is recorded, by id with its value, in COPASI's configuration
(`fixed_species_filled`), and the verdict then compares it as it compares every other
column. A missing species that fails either check is still COPASI's failure. The same
holds for COPASI's direct method (ssa), which reads particle numbers.

### Membership decisions

- **Seed:** six representative published BNGL models: real-world, stiff systems spread
  along the trend of Jacobian density (nonzeros over N²) against network size N. Three are
  kept as they are.
- **Faeder 2003 `_fyn` dropped:** its own header states that the Fyn extension is not
  part of the published paper, so it cannot meet the published-and-verified rule (§4.1).
  `mapk_adaptive_resistance_frohlich2023` takes its place in the same size range.
- **Fröhlich 2023, `_preeq` in place of the primary:** the record's committed checks did
  not qualify: the comparison with the authors' model read a CSV that nothing committed
  generates, and the Fig. 2A comparison asserted no tolerance. A re-runnable check
  against the authors' MARM2.0 release (`labsyspharm/marm2-supplement` @ `7e97789`,
  wshlavacek/BNGL-Models#59) found the primary has the authors' exact model (parameters
  to 1.3e-13, identical network). Its seeds, though, are a 24 h integration, where the
  authors pre-equilibrate to steady state, so under their protocol it misses their
  simulation by up to 1.1e-2. BNGL-Models now adds `_preeq`, the same model seeded with
  the authors' steady state and written mechanically. Its run_network output reproduces
  the authors' own simulation to 1.8e-6.
- **Top-ups** fill what the seed lacks: a small model, a bistable switch, the gap above
  356 species, and a network in the thousands.
- **Clean members (2026-11-25).** Three members choked a reference, and each has a
  verified replacement every reference runs cleanly on (BNGsim-independent evidence on
  the exact file, the file's own ODE action as the protocol):
  - **Vilar 2002 → Lang 2024's mitotic oscillator** (the record's primary file, the
    G2/M + M/A oscillator of S1 Appendix Eqs. 16–26). AMICI 1.1.0 (the build then
    pinned) stops on Vilar 2002 at its protocol's tolerances (status -1, too much
    work), as it does on Kochanczyk 2017's oscillator (the one other small verified
    oscillator): on its own default budget of 10,000 steps for the whole run, which
    AMICI counts over the run where the other engines count per output interval.
    AMICI 1.2.0 with more steps finishes both and agrees with BNGsim (Vilar 2002 in
    52,152 steps, to 2.2e-7 of a species' peak; Kochanczyk 2017 in 19,815, to 1.8e-5;
    a re-run on 2026-12-06 given 1,000,000), so the failure is AMICI's default as its
    users meet it, not its integrator's. The Lang oscillator keeps the suite's small
    oscillator and agrees with all four references to 1.0e-5. Its record's check
    (SciPy against BNG2.pl, 1.7e-6; the publication's oscillation onset to 0.01%)
    printed its verdict without asserting it;
    the asserts are on BNGL-Models branch
    `verify-cell_cycle_oscillator_lang2024-asserts` (not merged yet; the `.bngl` is
    unchanged), recorded as pending in the spec.
  - **Lang 2024 `_fitted` → the MEK isoform network at Kocieniewski and Lipniacki
    2013's parameters** (`_kocieniewski2013`, its Fig. 4 WT curves asserted). `_fitted`
    stops AMICI (status -1) at t = 134,995 of 136,472, on the same default budget: given
    more, AMICI 1.2.0 finishes in 10,449 steps and agrees with BNGsim to 4.2e-8.
    COPASI's recorded failure on it (no column for its
    constant CCND) was our harness's ([COPASI and fixed
    species](#copasi-and-fixed-species)). The
    replacement is not an oscillator, which is why the oscillator moved to position 1.
    `_fitted` stays in sens-net.
  - **Barua 2013 → Faeder 2003** (its own active ODE action, 10 nM IgE dimer, 600 s; its
    Fig. 3 asserted, and an independent SciPy integration of the generated network).
    COPASI's recorded failure, no column for Barua 2013's `I`, which its only reaction
    leaves unchanged, was our harness's ([COPASI and fixed
    species](#copasi-and-fixed-species)).
    Barua 2013 stays in ss-net.

  Screened and not taken: Kochanczyk 2017 (AMICI -1, on its default budget, above),
  Salazar-Cavazos 2020 and the reduced NF-κB model (clean, but their peak stiffness is
  below 10^3), Erickson 2019 (clean, but a 27-species relaxation beside Lipniacki 2008,
  where the vacated slot was mid-size), Rohrs 2018, Cheemalavagu 2024 and CaMKII `_pp1`
  (each has a species COPASI drops), Dushek 2011 (steady-state checks only).

## ode-sbml: ODE on published SBML, read as it is

Every member is a curated BioModels file, pinned at `sys-bio/temp-biomodels`
`6a09daf4`, the commit lanl/bngsim's rr_parity corpus pins. Its protocol is the time
course of the SED-ML that sits beside it there, whose `<model source>` is the pinned
file. Members are ordered by size. Positions 2, 4, 6, 8 and 10 also seed the Antimony
ODE suite (#38).

| # | problem | BioModels | species / reactions | events | output (from t=0) | evidence | how it entered |
|---|---|---|---|---|---|---|---|
| 1 | `tau_network_ultrasensitivity_yuraszeck2010` | BIOMD0000000542 | 45 / 84 | none | 0–5000, 1000 steps | `author_file`: Fig. 6, the aggregation-prone simulation | ranking, 2026-11-25 |
| 2 | `pi3k_akt_mapk_melanoma_pappalardo2016` | BIOMD0000000666 | 48 / 48 | none | 0–180000, 1000 | `author_file`: Fig. 4A | ranking, 2026-11-25 |
| 3 | `amyloid_beta_proteostasis_abcc1_krohn2011` | BIOMD0000000618 | 52 / 0 (rate rules) | none | 0–150, 1000 | `author_file`: Fig. 2 | ranking, 2026-11-25 |
| 4 | `p53_cell_fate_irradiation_hat2016` | BIOMD0000000943 | 53 (52) / 83 | 2 (irradiation on at t=2592000, off at 2592601) | t=2592000–2851800, 1000 | `author_file`: Fig. 7 | ranking, 2026-11-25 |
| 5 | `cell_cycle_dna_damage_iwamoto2011` | BIOMD0000000939 | 60 / 126 | none | 0–6000, 1000 | `author_file`: Fig. 3 | ranking, 2026-11-25 |
| 6 | `map3k8_vemurafenib_resistance_giani2019` | BIOMD0000000883 | 75 / 85 | none | 0–14400, 1000 | `author_file`: Fig. 2C, the with-inhibitor curve | top-up |
| 7 | `alpha_synuclein_parkinsons_bst_sass2009` | BIOMD0000000575 | 76 / 58 | none | 0–100, 1000 | `author_file`: Fig. 15, the baseline model | top-up |
| 8 | `glucose_phosphotransferase_system_nishio2008` | BIOMD0000000571 | 76 / 92 | 1 (t=500) | 0–1000, 1000 | `author_file`: Fig. 3A | top-up |
| 9 | `hepatocyte_calcium_propagation_verma2016` | BIOMD0000000834 | 76 (75) / 134 | 1 (t=200) | t=400–700, 43 | `author_file`: Fig. 2 ‡ | seed |
| 10 | `alpha_synuclein_neuronal_homeostasis_ouzounoglou2014` | BIOMD0000000559 | 90 / 136 | none | 0–600000, 1000 | `author_file`: Fig. 7 of Supplementary material 5 | seed |

Species are counted as bngsim's `Model.from_sbml` counts them, the count the suite is
ranked by; where the SBML's own count differs it is in parentheses (Hat 2016's and Verma
2016's include the parameter an event sets). Each `author_file` row is a curated BioModels
entry whose curators reproduced the named figure of the source publication; the spec quotes what the
curation reproduced and how it covers the pinned file.

- ‡ The curators of Verma 2016 describe their reproduction of Fig. 2 as similar in
  pattern but not exact.

### Protocol and comparison

- The output window and its steps are the SED-ML's. Hat 2016 and Verma 2016 output
  from t=2592000 and t=400, after integrating from t=0, so the protocol has an
  `output_start` beside its `t_start`.
- `rtol` is the SED-ML's: 1e-6 on every member. The SED-MLs give no absolute tolerance,
  only COPASI's adjustment factor, so `atol` is 1e-9, the value lanl/bngsim's rr_parity
  job manifest uses for them. BNGsim takes it as a plain float, its own per-species
  ceiling, as an SBML user passes it; on the `.net` path it is held exactly instead, to
  match run_network.
- **Nishio 2008's `atol` is 1e-15 instead.** 34 of its 59 compared species are promoter
  binding sites, free or bound, in molar units, whose peaks lie between 1.5e-11 and
  1e-9: wholly below 1e-9. At 1e-9, the engines that hold atol exactly do not resolve them:
  - AMICI and run_network land 2–6% of a species' peak off the converged solution
    (rtol 1e-10, atol 1e-18), and so does BNGsim given `bngsim.ExactAtol`;
  - BNGsim's float atol, libRoadRunner and COPASI scale it per species, and are
    within 1e-5.

  At 1e-15, every compared species peaks at 1.5e4 atol or more, and every engine is
  within 7.5e-4 of the converged solution: run_network is the worst, AMICI is at
  1.1e-5. To see the disagreement, set the spec's `atol` back to 1e-9 and re-run the
  correctness job. run_network and AMICI are then each 10.4 atol off, on species that
  peak at 180 and 460 atol (IICB_Mlc, 6% of its peak; mRNA_ptsG, 2%). That is just
  past the per-species check's floor of 10 atol, so a protocol this loose leaves the
  check little to judge.
- **SED-ML algorithm parameters.** Each SED-ML's algorithm names KiSAO parameters. The
  protocol carries the ones an engine can apply, as the SED-ML sets them, and every
  engine that can apply one does, recording how in its configuration
  (`sedml_settings`):
  - `max_step`, KISAO:0000467 (Max Internal Step Size): BNGsim `Simulator.run(max_step=)`,
    libRoadRunner `maximum_time_step`, COPASI's LSODA `Max Internal Step Size`, AMICI
    `set_max_step_size`. It is a must: run_network has no option to cap its step, so on
    a model whose SED-ML caps it run_network is not run (unsupported, with that reason),
    never run uncapped. Of every ode-sbml member and screened candidate, only Winter
    2017's SED-ML sets it (to 1).
  - `max_steps`, KISAO:0000415 (internal steps per output interval): 10000 in every
    member's SED-ML but von Dassow 2000's (100000) and Krohn 2011's (none). BNGsim,
    libRoadRunner (`maximum_num_steps`) and COPASI (`Max Internal Steps`) count per
    output interval, as the SED-ML does, and take it. BNGsim's is a batch it retries
    while the run advances, not a hard cap, so a model that needs more steps in one
    interval can stop libRoadRunner or COPASI and not BNGsim; no member does.
    AMICI's `max_steps` is a budget over the whole run (before each output time it
    gives CVODES what is left of it), so AMICI gets the SED-ML's count times the
    run's output intervals (`set_max_steps`), and records that budget. run_network's
    `-M` is over the whole run too, and run_network raises CVODE's per-interval count
    itself when it runs out, so for it the setting is recorded as not applied.
    Where a protocol sets no `max_steps` (every `.net` protocol), AMICI runs on its
    own default, 10,000 steps for the whole run, as its users run it; a run that
    uses that up fails as AMICI's own, and its record names the limit ("too much
    work: it used up its step budget for the whole run, AMICI's default of 10000
    steps"). AMICI reports it as status -1 where CVODES runs out inside an output
    interval, and as status -99 where AMICI's own check before an output time finds
    the budget gone (its log: "Reached maximum number of steps"); a -99 for any other
    reason is not named so. An adjoint's backward pass (AMICI's default budget there:
    100 times the forward one) and a simulation to a steady state at t = inf
    (`posteq_status` -2) are named as theirs. Until 2026-12-06 the harness gave AMICI
    that default on SBML protocols too.
  - `reduced_model`, KISAO:0000216 (integrate the model reduced by its conservation
    laws): false in every SED-ML that sets algorithm parameters. AMICI, which reduces on
    import by default, imports without the reduction (`compute_conservation_laws=False`);
    COPASI's LSODA takes it as `Integrate Reduced Model` and libRoadRunner's
    `conservedMoietyAnalysis` follows it (both off by default); BNGsim's and
    run_network's time courses integrate the full model.
  - Not mapped: KISAO:0000571, COPASI's absolute tolerance adjustment factor (above).

  Until 2026-12-04 the harness passed rtol only. On Winter 2017 that made a DIFF of
  libRoadRunner's and COPASI's that was ours ([the
  evidence](evidence/winter2017_maxstep.md)).
- What is compared is each **state species**: every species the SBML neither declares
  constant nor sets by an assignment rule. Each engine reports them as concentrations,
  by SBML id, at exactly the protocol's output times, or it has failed.
- A reference agrees with BNGsim only when bngsim's vendored verdict **and** a
  per-species check pass (DESIGN §6.4). The per-species check holds each species to
  1e-2 of its own peak, or 10 atol where that is larger, and passes no verdict at all on
  a species whose peak does not clear 3 of those floors — its whole range is at the
  magnitude the floor calls noise — unless no species clears them, when it judges every
  species, so a model the protocol does not resolve cannot pass for want of anything to
  judge. On this suite
  the vendored verdict alone judges few species: 1 of Nishio 2008's 59, for example, and
  16 of Smith 2013's 105.
- libRoadRunner, COPASI and AMICI read the pinned SBML. **run_network** reads a network
  derived from it. `bngsim.convert.sbml_to_bngl` writes compartmental BNGL, in which a
  fixed-time event becomes a change of state between `simulate` phases, and BNG2.pl
  generates the `.net`. The phases then run as BNG2.pl runs them: a fresh run_network
  per phase, from the state the last one left. The derivation is model preparation,
  charged to no engine. It gates run_network: BNGsim on the derived network must
  reproduce BNGsim on the SBML at a tight tolerance. Where the SBML has no faithful
  BNGL form, or the check fails, run_network is *not applicable*. That is recorded with
  its reason, shown in the reports, and left out of the count of references. Hat 2016 is
  the one such member: the converter refuses its irradiation event, whose trigger is a
  time window rather than a rising time threshold.
- At an instant where the derived protocol changes the state (an event's time on the
  output grid: Nishio 2008's t=500), what run_network reports is the conversion's
  convention, before or after the change. Those rows are left out of run_network's
  verdict, and named in it.

### What the suite spans (DESIGN §3.2, ODE)

| axis | members |
|---|---|
| size | 45 to 90 species: no curated BioModel with a figure-reproducing SED-ML has more than 148, and the five above 90 each choke a reference (below), so this suite cannot reach the thousands the `.net` suite does |
| events | 4 (two, a time window), 8 (one), 9 (one, before the output starts) |
| output after the integration start | 4, 9 |
| rate rules | 1 (four species), 3 (every species), 7 |
| compartments that are not of volume 1 | 6 |
| linear-solver policy | bngsim's automatic policy takes its dense solver on 1 and 2 and KLU on the rest |

### Membership decisions

- **Seed and criterion:** the largest curated BioModels that carry a
  figure-reproducing SED-ML horizon. That is the `figure_sedml` tier of lanl/bngsim's
  rr_parity corpus, 424 models, ranked by bngsim's species count and then by SBML
  reactions. The seed is the top six of this ranking, including a three-way tie at 76
  species that Verma 2016 wins on reactions.
- **Pinning:** Giani 2019 is missing from lanl/bngsim's temp-biomodels manifest; its
  sha256 was checked against the file at the pinned commit.
- **Clean members (2026-11-25).** Five of the ten were replaced because a reference
  failed on them as the harness then ran it, four of them seeds; each is replaced by
  the next model down the same ranking that every reference runs cleanly on (ranks 12,
  19, 20, 22 and 23 of the tier). The suite's top end falls from 148 species to 90: it
  keeps the criterion, and loses its largest models. Three of the five failures
  turned out to be our harness's (Winter 2017, Hornberg 2005 and Koo 2013, as below),
  so a reference is known to fail on two of them, Smith 2013 and von Dassow 2000.
  Their specs stay, in no suite:
  - **Winter 2017 (BIOMD0000000627): published as a DIFF of libRoadRunner's and
    COPASI's; it was our harness's.** libRoadRunner was 0.13 of a capillary species'
    peak off (CO2, `species_24`), and COPASI 1.0 off (GLU): the model sits at steady
    state until a stimulus that its assignment rules switch on in time, from t ≈ 197,
    and both integrators stepped over that onset. The model's SED-ML caps the internal
    step at 1 (KISAO:0000467), which the harness did not pass; with the cap, both agree
    with BNGsim ([the evidence](evidence/winter2017_maxstep.md)). AMICI 1.1.0, the
    build that measurement ran, cannot import the model (its importer reads the
    rate-ruled compartment `venous_balloon` with `getValue()`, which a libsbml
    `Compartment` lacks: AMICI-dev/AMICI#3620). The AMICI the environment now builds,
    1.2.0 plus backported upstream fixes, carries the fix (#3627) and imports it. A
    first correctness run with it (2026-12-04) read AMICI as DIFF, every species off by
    its compartment's size: AMICI's state for a species with only substance units is
    its amount, and the harness compared it as a concentration, our error again, now
    corrected (ode SBML harness version 3). With the SED-ML's settings and that
    correction, libRoadRunner, COPASI and AMICI each agree with BNGsim to 3.1e-5 of a
    species' peak or better; run_network is not run (it cannot cap its step). Whether
    Winter 2017 returns to the suite is open.
  - **Koo 2013 (BIOMD0000000468):** COPASI's own time series is right, but BASICO 0.92
    drops the times: two species (`s23`, `s39`) are named `Time`, and BASICO treats every
    column titled `Time` as the time column (copasi/basico#91, fixed in BASICO 0.93,
    which the environment now pins). With 0.93 (and COPASI 4.49.312, 2026-12-04) the
    times come back, and COPASI then has no column for five species no reaction
    changes, each only a modifier (`s1`, `s15`, `s18`, `s24`, `s119`: a `KeyError`, as
    on Hornberg 2005 below, and our harness's: [COPASI and fixed
    species](#copasi-and-fixed-species)). The timing job of its Antimony form lost
    its worker when COPASI's SBML load segfaulted on a Gold 6152 node (DESIGN §5.2).
  - **Hornberg 2005 (BIOMD0000000667):** COPASI has no column for `EGF`, which no
    reaction changes (a `KeyError`, our harness's: [COPASI and fixed
    species](#copasi-and-fixed-species)). With that corrected, no reference failure of
    its own is known; whether it returns to the suite is open.
  - **Smith 2013 (BIOMD0000000474, its events variant): DIFF, and AMICI is the
    outlier.** AMICI never gives the first insulin dose (its trigger, `time > 0`, is
    false at t = 0 and true from then on, so by SBML's semantics it fires at once);
    libRoadRunner and run_network give it and agree with BNGsim. COPASI has no column
    for 11 species no reaction changes (our harness's: [COPASI and fixed
    species](#copasi-and-fixed-species)).
  - **von Dassow 2000 (BIOMD0000001065):** AMICI returns status -10
    (`AMICI_UNRECOVERABLE_ERROR`), and run_network on the derived network stops with
    CVODE error -4; libRoadRunner and COPASI agree with BNGsim to 2e-6.

  Screened down the ranking and not taken: DiCamillo 2016 (rank 11) and Smith 2010
  (14), COPASI's output lacked a species no reaction changes, which was our harness's
  ([COPASI and fixed species](#copasi-and-fixed-species)), so no reference is known to
  fail on either, and whether to take them is open; Reyes-Palomares 2012 (13), AMICI
  cannot import `floor(time/24)`; Rao 2014 (16), run_network on the derived network is
  off by 3.8e-2 of a species' peak where libRoadRunner, COPASI and AMICI agree with
  BNGsim (to 1.3e-5); Padala 2017 (17) and Cloutier 2009 (18), BNGsim reports two species
  under a renamed id (`null`, `NAn` read as `_ant_null`, `_ant_NAn`: bngsim renames an
  SBML id that is an ExprTk reserved word and exposes the new name), a BNGsim defect
  to fix that also fails Padala's COPASI; ranks 15 and 21 have only an auto-generated
  SED-ML (no figure).

## ode-antimony: ODE on Antimony, converted from the other two ODE suites

A derived suite (DESIGN §3.2): no published Antimony set reaches the sizes of the other
two, so it interleaves them. Positions 1, 3, 5, 7 and 9 are ode-net's members at those
positions, positions 2, 4, 6, 8 and 10 ode-sbml's. Each member's spec is
`<source member>_antimony`, with a `derived:` block naming the member it is converted
from; its source pin, evidence and ODE protocol are that member's, and `bench` refuses
a spec whose source or protocol has moved away from it. A derived member is as
published and verified as the model it came from.

| # | problem | from | species / reactions | events | how it is converted |
|---|---|---|---|---|---|
| 1 | `cell_cycle_mitotic_oscillator_lang2024_antimony` | ode-net 1 | 7 / 14 | none | `.net` -> SBML -> Antimony |
| 2 | `pi3k_akt_mapk_melanoma_pappalardo2016_antimony` | ode-sbml 2 | 48 / 48 | none | SBML -> Antimony |
| 3 | `scaffolded_mapk_cascade_kocieniewski2012_antimony` | ode-net 3 | 85 / 487 | none | `.net` -> SBML -> Antimony |
| 4 | `p53_cell_fate_irradiation_hat2016_antimony` | ode-sbml 4 | 53 / 83 | 2 (a time window) | SBML -> Antimony |
| 5 | `shp2_regulation_and_function_barua2007_antimony` | ode-net 5 | 149 / 1032 | none | `.net` -> SBML -> Antimony |
| 6 | `map3k8_vemurafenib_resistance_giani2019_antimony` | ode-sbml 6 | 75 / 85 | none | SBML -> Antimony |
| 7 | `combinatorial_egfr_signaling_blinov2006_antimony` | ode-net 7 | 356 / 3749 | none | `.net` -> SBML -> Antimony |
| 8 | `glucose_phosphotransferase_system_nishio2008_antimony` | ode-sbml 8 | 76 / 92 | 1 (t=500) | SBML -> Antimony |
| 9 | `mapk_adaptive_resistance_frohlich2023_antimony` (`_preeq`) | ode-net 9 | 1612 / 17516 | none | `.net` -> SBML -> Antimony |
| 10 | `alpha_synuclein_neuronal_homeostasis_ouzounoglou2014_antimony` | ode-sbml 10 | 90 / 136 | none | SBML -> Antimony |

The members follow their sources: when ode-net and ode-sbml took clean members on
2026-11-25, six of these changed with them (Vilar 2002, Lang 2024 `_fitted`, Koo 2013,
Barua 2013, Hornberg 2005 and von Dassow 2000 left; the derived specs of the members that
left were removed, their sources' stay). Two members still choke a reference:

- **Fröhlich 2023 (9):** as in ode-net, AMICI does not finish its import and compile
  within 3600 s. (COPASI's recorded failure, no column for the two `$`-clamped
  species, was our harness's: [COPASI and fixed species](#copasi-and-fixed-species).)
- **Pappalardo 2016 (2): COPASI segfaults** in `importSBML` on the SBML libantimony
  writes for the model: 10 of 12 loads crash, each in a fresh process with nothing else
  loaded, where 12 of 12 loads of the pinned SBML (ode-sbml 2) succeed. The cause is the
  model history. libantimony writes the model's three creators in vCard 4 form (the pinned
  file has vCard 3.0), and on several vCard 4 creators COPASI's MIRIAM save frees a node
  of its RDF tree twice. Whether an import crashes depends on heap addresses, which is why
  the 0.19.0 run's import got through
  ([evidence](evidence/pappalardo2016_antimony_copasi_crash.md); the upstream kit
  `copasi/sbml-import-vcard4-creators`, filed as COPASI
  [bug 3374](https://tracker.copasi.org/show_bug.cgi?id=3374); fix proposed in
  [copasi/COPASI#22](https://github.com/copasi/COPASI/pull/22)). libRoadRunner and AMICI
  agree with BNGsim (5.2e-5 and 1.2e-5 of a species' peak), and the cross-format check
  passes.

### Conversion

- **At job time**, as the `.net` is: a BNGL member's `.net` (BNG2.pl, the protocol's
  `netgen`) is written to SBML by `bngsim.convert.write_sbml`, the same SBML ode-net's
  references read; an SBML member's pinned file is used as it is. libantimony (the
  `antimony` package, pinned in the lock at 3.3.0) converts that SBML to Antimony. The
  conversion is model preparation, charged to no engine. Every result records the
  `.ant`'s sha256 and the sha256 of the SBML it came from (`measurements.antimony`), and
  every job's definition the libantimony version, so a new converter re-runs the suite.
- **Why not a pinned `.ant`:** everything the conversion reads is already pinned (the
  source's sha256, BioNetGen, bngsim and libantimony are all in the job's key), and it is
  deterministic: libantimony writes no date into the file, and converting each member
  twice gives the same bytes. A pinned `.ant` would add a second copy of each model, in a
  repository of its own, that could drift from the model it claims to be.
- The `.ant` is read back once, before any engine runs, and must keep every compared
  species; a conversion that loses one is a bad test input, not an engine's failure.
- libantimony is not cheap on the largest members: Fröhlich 2023 takes it about 1.5 min
  each way, Blinov 2006 about 7 s. It is charged to no engine at preparation, and to the
  engine that reads the `.ant` at its load.
- The round trip does not keep every flag: a species that the source declares both
  `constant` and a boundary condition comes back a boundary species that is not
  `constant` (12 of Giani 2019's, 17 of Nishio 2008's and Fröhlich 2023's 2 fixed
  species, among others). Their values do not move either way. This is why the compared
  species are taken from the source, not from the `.ant`.

### Engines and comparison

- **BNGsim** reads the `.ant` with `Model.from_antimony` (libantimony, then its SBML
  loader). `atol` is a plain float, as on the SBML path.
- **libRoadRunner, COPASI and AMICI** read only SBML (libRoadRunner's own API too;
  tellurium's `loada` is libantimony in front of it). Each converts the `.ant` to SBML
  with libantimony inside its own build, with the calls tellurium's `loada` and AMICI's
  `antimony2sbml` make, and reads that. The conversion is part of its load, as it is of
  BNGsim's, and is recorded alone beside it (`antimony_seconds`, and the SBML's sha256).
- **run_network** reads no Antimony and takes no part; the cross-format check below
  compares BNGsim on the `.ant` with BNGsim on the `.net`.
- What is compared is each `.net` species, for a member from ode-net (in BNGsim's
  order, by the SBML id the export gave it), and each state species of the source
  SBML, for a member from ode-sbml, as ode-sbml compares it. The verdict is the ODE
  capability's: bngsim's vendored verdict and the per-species check.

### Cross-format check

Each member has a second correctness job,
`ode/<member>/bngsim-vs-bngsim_net/auto/correctness` (or `bngsim_sbml`): BNGsim on the
`.ant` against BNGsim on the source the `.ant` came from (`Model.from_net` on the
`.net`, `Model.from_sbml` on the pinned SBML), under the ODE gate. Both reads run at the
protocol's `rtol` and the same float `atol`, so only the reader differs; on the `.net`
side this is not ode-net's exact `atol`. It is reported as its own result, beside the
references' verdict.

### What the suite spans (DESIGN §3.2, ODE)

| axis | members |
|---|---|
| size | 7 to 1612 species and 14 to 17516 reactions, the range of both source suites up to ode-net's 9 |
| oscillator | 1 |
| relaxation to steady state | 3, 5 |
| events | 4 (two, a time window), 8 (one, at t=500) |
| linear-solver policy | dense (1, 2, 3) and KLU (the rest), as bngsim's automatic policy chooses |
| conversion paths | both: `.net` -> SBML -> Antimony (odd), SBML -> Antimony (even) |

## ssa-sbml: exact SSA on published SBML, amounts as molecule counts

Ten SBML models whose amounts are molecule counts, run with each engine's exact SSA:
BNGsim, libRoadRunner (gillespie) and COPASI (direct method) read the pinned file;
run_network reads a network derived from it where that network has the SBML's jumps
(DESIGN §5.3). Ordered by species, then reactions. Horizons are the published ones
(the curation figures, or DSMTS's settings), never a placeholder SED-ML's. Pins: the
SBML Test Suite at `sbmlteam/sbml-test-suite` 473e119d for DSMTS, `sys-bio/temp-biomodels`
6a09daf4 for the BioModels.

| # | problem | source | species / reactions | events | horizon, steps | replicates | references | evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | `dimerisation_dsmts_003_06` | DSMTS 003-06 | 1 / 2 | none | 50, 50 | 10^4 | run_network (derived), rr, COPASI, exact moments (table) | `theory` |
| 2 | `abeta_dimer_aggregation_proctor2012` | BIOMD0000000462 | 6 / 8 | none | 100 y, 100 | 5000 | rr, COPASI; run_network n/a | `author_file`: Figs 5A, 5B (COPASI stochastic) |
| 3 | `repressilator_elowitz2000` | BIOMD0000000012 | 6 / 12 | none | 1000 min, 100 | 10^4 | rr, COPASI; run_network n/a | `author_file`: Fig. 1c |
| 4 | `mirna_positive_feedback_osteoarthritis_proctor2017` | BIOMD0000000862 | 9 / 11 | 2 (t = 3600, 7200 s) | 8 h, 100 | 10^4 | rr (time-event warning), COPASI; run_network n/a | `author_file`: Suppl. Fig. A(i) |
| 5 | `noise_resistant_circadian_oscillator_vilar2002_sbml` | BIOMD0000000035 | 10 / 16 | none | 400 h, 200 | 10^4 | run_network (derived), rr, COPASI | `author_file`: Fig. 2AB |
| 6 | `p21_ros_senescence_passos2010` | BIOMD0000000287 | 23 / 37 | 3 (t = 172800, 172860, 691200 s) | 10 d, 100 | 100 | rr (time-event warning), COPASI; run_network n/a | `author_file`: Fig. S17 (Fig. 3B stochastic) |
| 7 | `ras_camp_pka_oscillations_besozzi2012` | BIOMD0000000478 | 33 / 39 | none | 1400 a.u., 140 | 200 | rr, COPASI; run_network n/a | `author_file`: Fig. 6 (COPASI stochastic) |
| 8 | `ubiquitin_proteasome_system_proctor2007` | BIOMD0000000105 | 39 / 94 | none | 20 h, 100 | 10^4 | rr, COPASI; run_network n/a | `author_file`: Fig. 3 (Gillespie2) |
| 9 | `telomere_uncapping_checkpoint_proctor2007` | BIOMD0000000087 | 55 / 43 | 9 state-triggered | 12 h, 100 | 4000 | rr, COPASI; run_network n/a (state events) | `author_file`: Fig. 5 (Gillespie 2.0) |
| 10 | `uchl1_protein_aggregation_proctor2010` | BIOMD0000000293 | 136 / 316 | none | 20 h, 100 | 200 | rr, COPASI; run_network n/a | `author_file`: Fig. 2 (COPASI stochastic) |

run_network n/a: the network `bngsim.convert.sbml_to_bngl` derives keeps the ODE but
writes each law that is not mass action as per-species flux reactions, so its jumps
are not the SBML's (members 2-4, 7, 8, 10); it refuses state-triggered events (9);
and on 6 it would set a parameter it promotes to a species to 0.6, which run_network's
SSA rounds to 1. Each result records the reason.

### What the suite spans (DESIGN §3.2, SSA)

| axis | members |
|---|---|
| size | 1 to 136 species, 2 to 316 reactions |
| exact moments | 1 (the DSMTS tables) |
| repeated reactants, written `k*X*(X-1)/2` | 2, 7, 8, 10; 1 keeps that law with the monomer written out |
| time-triggered events | 4, 6 (rows at an event instant left out) |
| state-triggered events | 9 |
| cost per trajectory | 1 ms (1) to minutes (6: about 1.35e8 events) |

### Membership decisions

- **Seed:** six curated BioModels whose amounts are molecule counts, chosen for exact SSA
  (BIOMD0000000860, 864, 862, 035, 478 and 344). Members, horizons and pins are those of
  the stochastic-suites proposal (§2.2 and Appendix B), accepted 2026-11-23: 862, 035 and
  478 kept, 287 and 105 in for 860 and 864, and 087 for 344.
- **Ensemble sizes** below the 10^4 default (462: 5000, 087: 4000, 478, 293: 200,
  287: 100) are a cost decision (2026-11-24); each verdict records its replicates.
  287's correctness job runs each engine as its own array task (its parts).
- **libRoadRunner on time-triggered events** (4, 6) is run, not screened out: 2.11
  fires them, at its first reaction event after the trigger, and warns that this is
  not precise; the warning is in its configuration.
- **COPASI on 087** looked wrong in a wave-1 probe (n = 10); a DIFF it causes is
  recorded, not worked around.
- **DSMTS 003-06 in place of 003-01** (2026-12-04): on 003-01 COPASI's direct method misses
  the exact moments (BNGsim and libRoadRunner pass them; COPASI against BNGsim z 6.4), as on
  every DSMTS dimerisation variant whose reaction consumes P twice (003-02, -03, -04), a
  reference that is wrong, recorded and not worked around. 003-06 is 003-01's process with
  the monomer eliminated (0 -> P2 at k1*(100 - 2 P2)*(99 - 2 P2)/2, P2 -> 0), the same
  propensity convention as an explicit law, with exact mean and SD tables (an independent
  CME reproduces them to 5e-7) and a derived network with the SBML's jumps, so run_network
  applies too. Smoke at 10^4: PASS against every reference and the tables (2026-11-25, and
  again on bngsim 0.18.0, 2026-12-04).
- **Kept though a reference is wrong** (no clean candidate with BNGsim-independent evidence,
  2026-11-25 screen of the DSMTS cases and the curated BioModels with molecule counts): 862
  (member 4), where libRoadRunner's time events lag (it fires them at its first reaction
  after the trigger; DIFF against it while COPASI agrees), as on every time-event candidate
  (BIOMD188, 189, 286; 287 at a weaker z); and 087 (member 9), where both references disagree
  with BNGsim. Its one state-event alternative, BIOMD285, has COPASI wrong (every cell dies at
  t ~ 0) and libRoadRunner agreeing; it is no clean swap, so 087 stays.
- **The release run's DIFFs on 4 and 9 are the references'** (bngsim 0.19.0, 2026-12-05;
  [evidence](evidence/ssa_sbml_events.md)). An independent exact SSA agrees with BNGsim on
  both (p 0.14 and 0.10). On 4, libRoadRunner fires the 3600 s event at its next reaction.
  On 9, libRoadRunner fires an event that is already true at t = 0 whenever the run before it
  ended with that trigger false (its trigger state survives `resetAll()`). Also on 9, COPASI
  fires an event when a count steps off a whole-number threshold on the false side (with the
  thresholds moved by one half, it agrees). Each is attributed in
  [published/attributions.yaml](../published/attributions.yaml) and has an upstream kit.
  The bngsim 0.20.0 release run (2026-12-15) reran these with libRoadRunner 2.12.0 and
  COPASI 4.49.313 and found the same DIFFs. BNGsim's ensembles were 0.19.0's to the last
  digit, and each DIFF is attributed again for the new versions
  ([re-check](evidence/ssa_sbml_events.md#re-check-on-the-bngsim-0200-run)).

## ss-net: steady state on the `.net` generated from published BNGL

Members are ordered by network size. Each runs a dose-response: a scan of one
parameter, every point solved from the file's seed species at that point's parameters,
as BNG's `parameter_scan` does (`bench.capabilities.steady`). Where the file has its own
`parameter_scan` and the verification checks those points, the scan is the file's;
otherwise it is the verification's.

| # | problem | species / reactions | dose (points) | mono / bistable | evidence | how it entered |
|---|---|---|---|---|---|---|
| 1 | `genetic_switch_gardner2000` | 2 / 4 | alpha_2, 1–500 linear (100, the file's scan) | bistable for 14.76 < alpha_2 < 80.57 (13 points) | `equations`: exact fixed points of Box 1 Eq. 1, both stable branches and the saddle | seed |
| 2 | `lac_operon_dreisigmeyer2008` | 3 / 8 | l_ext, 1e-2–1e6 uM log (100, the file's scan) | monostable (relabelled) | `equations`: SciPy Eq. 1 at all 100 doses | seed |
| 3 | `kinetic_proofreading_hlavacek2001` | 9 / 14 | koff, 1e-3–1 /s log (20) | monostable | `theory`: closed form D_i/D = alpha^i (1 − alpha) at every dose | seed |
| 4 | `tnf_tnfr1_sequential_binding_mcmillan2021` | 9 / 24 | TNFR1_conc, 1000–23000 nM (7, the file's scan) | monostable, negatively cooperative | `equations`: BNG2.pl's dose scan vs an independent SciPy occupancy ODE at all 7 doses | replaces Imoto 2026: a bounded routine member |
| 5 | `tcr_signaling_bistability_lipniacki2008` | 37 / 97 | N_agonist, 1–1000 log (20) | bistable for 8.85 < N < 772 (13 points) | `equations` (independent 37-state ODE, both branches) + `data` (Fig. 7A) | top-up: the second switch |
| 6 | `scaffolded_mapk_cascade_kocieniewski2012` | 85 / 487 | Stot, 1e1–1e6 log (61, the file's scan) | monostable, biphasic (prozone) | `data`: digitized Fig. 2 | seed |
| 7 | `camkii_holoenzyme_activation_michalski2012_pp1` | 132 / 868 | CaM4_tot, 1e-4–1 uM log (25, the file's scan), a clamped species | monostable, non-equilibrium | `data` (Fig. 5a at three PP1 levels) + `equations` | top-up |
| 8 | `membrane_anchored_multisite_phosphorylation_dushek2011` | 143 / 284 | r = E/F, 0.01–100 log (41, the file's scan) | monostable (linear network) | `theory`: exact null space at every dose + `data` (Fig. 2) | top-up: an exact reference at every dose |
| 9 | `shp2_regulation_and_function_barua2007` | 149 / 1032 | Rtot, 0.05–0.5 uM linear (10, the file's scan), through R_dim = Rtot/2 | monostable | `data`: digitized Fig. 3 | seed |
| 10 | `beta_catenin_destruction_complex_barua2013` | 409 / 2737 | APCtot, 31855–3185540 log (11, the file's scan) | monostable; 4 write-only sinks | `data`: digitized Fig. 5A | seed |

### Protocol and comparison

- The system under test is BNGsim's steady-state solve at its default,
  `steady_state(method="integration")` (CVODE until the state stops moving; the
  default since lanl/bngsim#28), as every engine runs at its own default. BNGsim's
  opt-in Newton solve (the same CVODE burst, then KINSOL) is run and recorded beside
  it as `bngsim_newton`, not scored. Before steady harness 3 (bngsim 0.20.0's
  published run and earlier) the roles were the other way round: Newton was judged
  and timed as `bngsim`, and integration recorded as `bngsim_integration`. The
  references are run_network integrating to the protocol's horizon
  (the integration reference, which must have settled), libRoadRunner's
  `steadyState`, COPASI's steady-state task and AMICI's steady state by simulation, on
  the SBML exported from the same `.net`; and two engine-free checks, the residual and
  every conservation law's initial total (DESIGN §5, `bench.capabilities.steady`).
- A reference that returns a state the integration from the initial state does not
  reach (a saddle, the other branch of a switch), a state that fails an engine-free
  check, or no state is `REFERENCE_FAILED` with its reason, and is not scored.
- Horizons and tolerances are the verification's or the file's scan's, lengthened
  where a file's own scan does not settle: Gardner 2000 (t = 1000, not 20), kinetic
  proofreading (20000 s, not 1000), the lac operon (5000 min, not 500), Barua 2007
  (1e4 s, not 1e3) and Barua 2013 (1e6 s, not 2.5e5).
- Barua 2013's four write-only sinks grow forever, so the full system has no steady
  state; they are left out of every comparison and check (BNGsim's `mask`).
- Every member also has an **AMICI direct-Newton job pair** (`setting
  amici-direct`): the same references plus `amici_newton`
  (`integrateIfNewtonFails`) and `amici_newton_only` (`newtonOnly`). AMICI ships
  Newton disabled, so both set `newton_max_steps = 100` and turn sensitivities off
  as a method as well as order none. They use the protocol's tolerances and the
  same compiled model; only the steady-state computation mode differs. A
  write-only sink is excluded on AMICI's reduced solver-state vector
  (`get_state_ids_solver`), as BNGsim's mask excludes it, and a sink a conservation
  law eliminated is an error rather than a different subspace. The direct jobs
  are additive: the legacy jobs (setting `integration`, `newton` before steady
  harness 3) keep their own ids, definitions and results.
  A direct root that the integration from the initial state does not reach is
  AMICI's failure, recorded with its reason and not scored.
- TNF 2021 is the file's own seven-dose `parameter_scan`, each dose from free TNF and
  receptor to equilibrium at 10,000 s. Its finite 9-species network makes the full scan a
  routine job; the independent SciPy occupancy ODE in the record is a second check at
  every dose.
- Imoto 2026's full 20-dose steady-state protocol is a **showcase**, not a member of this
  suite: each dose is a full relaxation of a 2709-species network, and the complete
  correctness/timing pair can need a 48 h allocation. Its ODE job remains routine in
  ode-net. See [showcases](showcases.md).

### What the suite spans (DESIGN §3.2, steady state)

| axis | members |
|---|---|
| size | 2 to 409 species |
| bistable | 1, 5 (each run on the branch the seed reaches; the verification covers both) |
| conservation laws (a singular Jacobian) | 3, 4, 5, 6, 7, 8, 9, 10 |
| write-only sinks (masked) | 10 |
| the dose is a clamped species | 7 |
| the dose sets a conserved total or an initial amount | 5, 6, 8, 9, 10 |
| an exact reference at every dose | 3, 8 |

### Membership decisions

- **Seed:** six published BNGL models with a steady-state dose-response, from a 2-species
  toggle switch to a 409-species network, all kept. The lac operon is labelled bistable
  in bngsim's own steady-state suite; it is monostable at the
  published growth rate (one root at every dose), as its record says, and is kept
  with that label. Barua 2013 is kept with its sinks masked.
- **Top-ups** (proposal D6, accepted): Lipniacki 2008 for a second genuine switch,
  CaMKII `_pp1` and Dushek 2011 between 37 and 149 species (Dushek also gives an exact
  reference at every dose), and Imoto 2026 for thousands of species. Imoto's full
  steady-state protocol moved to [showcases](showcases.md) on 2026-12-14; TNF 2021 takes
  its place with a bounded, independently checked seven-dose titration, and the members
  after it move up one position.
- **Seed evidence closed upstream** (D6c): Gardner's second branch and saddle
  (wshlavacek/BNGL-Models#67), the closed form at all 20 kinetic proofreading doses
  (#68), and both branches of Lipniacki 2008 against the equations and Fig. 7A (#69).
- **Not run yet:** the proposal's continuation along each branch of the bistable
  members, `steady_states()` multistart root counts, the file's `parameter_scan`
  replayed by `run_bngl`, and steady-state sensitivities. The capability solves each
  point from the seed only; these are settings to add.
- **Reference failures (2026-11-25): the suite keeps its ten.** Only the kinetic
  proofreading model and the lac operon run cleanly on every reference. On the other
  members BNGsim passes both engine-free checks and agrees with run_network's settled
  integration, and with every reference that answered. The failures, recorded and not
  worked around:
  - libRoadRunner's `steadyState` and COPASI's steady-state task land on a root the
    integration from the seed does not reach on the two switches: the saddle on Gardner
    2000 (both), the other branch on Lipniacki 2008 (libRoadRunner); on CaMKII `_pp1`
    libRoadRunner moves a conservation law's total (by 0.92 of it), and on Dushek 2011
    and Barua 2013 it returns no steady state (a net rate 0.96 of a species' gross flux;
    NLEQ's singular Jacobian).
  - COPASI finds no steady state from the seed on Lipniacki 2008, Kocieniewski 2012,
    Dushek 2011 and Barua 2013.
  - AMICI's simulation to steady state stops early on Barua 2007 (a net rate 1.6e-4 of a
    species' gross flux against the checks' 1e-4).
  - On TNF 2021, AMICI's `newtonOnly` direct solve fails at point 0 (status -99), while
    its `integrateIfNewtonFails` and simulation modes agree with BNGsim.

  The search for a clean thousands-species alternative found none: Fröhlich 2023
  `_preeq` has one steady state, not a published dose-response; the Ste5 `molar_1ps`
  variant reinterprets its table's units; Dembo 1978 `_with_rings` has no committed
  network; Faeder 2003's primary has a continuum of steady states; Miller 2026 does not
  converge and Kocieniewski 2026 oscillates. Rather than force one into the routine
  suite, Imoto 2026's full protocol is now a [showcase](showcases.md), and TNF 2021 is
  the bounded replacement. Its published Source Data comparison is printed, not asserted,
  so its verdict rests on the independent ODE check, the engine-free checks and engine
  agreement, as the other members' does. The two switches are the suite's only bistable
  members, and a root-finder that lands on another root of a switch is what this suite
  exists to find; the other five are its members from 85 to 409 species, a range no
  clean alternative covers. So they stay, and their failures are results.
- **Verdict 2 (2026-11-25):** the engine-free checks take ss-sbml's refinements (below);
  on a bench-node re-run of eight members every outcome and attribution is as before.

## ss-sbml: steady state on published SBML, read as it is

Every member but one is a curated BioModels file, pinned at `sys-bio/temp-biomodels`
`6a09daf4` (the commit ode-sbml pins), whose curation note names a published
*steady-state* figure: a dose-response curve or a bifurcation diagram. Member 9 is a
PEtab benchmark problem whose measurements are all at steady state, pinned at
`Benchmarking-Initiative/Benchmark-Models-PEtab` `4d20850`. Members are ordered by SBML
species count (dynamic species in parentheses). The suite's design is
`suites-deterministic.md` §2.4 (decision D5).

| # | problem | source | species / reactions | laws | dose (points) | roots at the file's own parameters | evidence |
|---|---|---|---|---|---|---|---|
| 1 | `inflammation_rheumatoid_arthritis_baker2013` | BIOMD0000000550 | 2 (rate rules) / 0 | 0 | alpha2 (`parameter_2`), 1–25 linear (20) | 1 stable; bistable for ~7.5 < alpha2 < ~15.5 | `author_file`: Fig. 3a |
| 2 | `negative_feedback_homeostasis_tyson2003` | BIOMD0000000309 | 4 (1) / 4 | 0 | the boundary signal S, 0.1–2 linear (20) | none isolated at the file's S = 0 (the scan starts at 0.1); monostable over the scan | `author_file`: Fig. 1g |
| 3 | `mutual_activation_switch_tyson2003` | BIOMD0000000311 | 4 (1) / 5 | 0 | the boundary signal S, 0–20 linear (20) | 2 stable + 1 saddle | `author_file`: Fig. 1e |
| 4 | `mutual_inhibition_toggle_switch_tyson2003` | BIOMD0000000310 | 4 (1) / 6 | 0 | the boundary signal S, 0–2 linear (20) | 1 stable; bistable for ~0.85 < S < ~1.7 | `author_file`: Fig. 1f |
| 5 | `mapk_double_phosphorylation_ordered_markevich2004` | BIOMD0000000027 | 5 (3) / 4 | 1 | the constant kinase MAPKK, 5–100 nM linear (20) | 2 stable + 1 saddle | `author_file`: Fig. 3 |
| 6 | `mapk_double_phosphorylation_two_kinases_markevich2004` | BIOMD0000000031 | 6 (3) / 4 | 1 | the constant kinase MAPKK2, 0–5 nM linear (20), at the file's MAPKK1 = 100 nM | 1 stable; bistable for ~2.3 < MAPKK2 < ~3.2 nM | `author_file`: supplementary Fig. 9B |
| 7 | `embryonic_stem_cell_switch_chickarmane2006` | BIOMD0000000204 | 12 (5) / 10 | 0 | the signal A, 0–100 linear (20) | 2 stable + 1 saddle | `author_file`: Fig. 10 |
| 8 | `mapk_double_phosphorylation_random_markevich2004` | BIOMD0000000028 | 16 / 17 | 3 | MEK, 300–400 nM linear (20), at ERK 1000 nM and MKP3 180 nM | 1 stable | `author_file`: Fig. 5 |
| 9 | `histone_h4_acetylation_motifs_blasi2016` | PEtab `Blasi_CellSystems2016` | 16 / 32 | 1 | none: one point, the PEtab nominal parameters | 1 stable | `author_file`: the PEtab problem, 252 measurements at t = inf |
| 10 | `carbohydrate_flux_oxidative_stress_ralser2007` | BIOMD0000000247 | 31 (24) / 25 | 2 | relative TPI activity (`k_rel_TPI`), 0.25–1 linear (20) | 1 stable | `author_file`: Fig. 5a |

Laws: conservation laws among the dynamic species, from the SBML's stoichiometry.
Roots: `steady_states(n_starts=200)` at the file's own parameters (the proposal's
probe). Each `author_file` row quotes its curation note in the spec's evidence; the
curation figure is the curators' re-simulation, not a numeric oracle, so the suite's
numeric correctness rests on the engines agreeing with each other, with long-time
integration and with the engine-free checks.

### Protocol and comparison

- Each point starts from the file's initial state at that point's doses (BNG
  `parameter_scan` with `reset_conc`), as on the `.net` path. A dose is an SBML global
  parameter or, for members 2–8, a species' initial concentration (`scan.species`).
  Member 8 also sets ERK and MKP3 at every point (`species`), to the totals the
  curation note gives for its MEK scan; the file's own values are 800 and 100 nM.
- `rtol` 1e-8, `atol` 1e-10 and the horizon 1e6 on every member.
- The compared species are the SBML's state species, by id, as concentrations.
  run_network integrates each point's network derived from the SBML
  (`ode.derive_network`, its faithfulness check included) to the horizon; it applies to
  all ten members.
- The engine-free checks read the derived network for the residual, and the SBML's own
  stoichiometry for the conservation laws (the converter writes each reaction as
  signed per-species fluxes, so the derived network's stoichiometry carries no laws).
  Three refinements over the `.net` verdict of the time, each found on this suite's
  members: the residual's floor also scales with the flux at the point's initial state
  (Wilhelm 2009's off state is the origin); species moved by a rate rule are left out of
  the residual (Baker 2013 has only those); a law passes within 10 atol absolute
  (Chickarmane 2006's genes are held at 0). The first and the last, with the law
  coefficient floor, are the `.net` path's too since its verdict 2 (ss-net).
- **Continuation is not yet run.** The design asks for both branches of the bistable
  members (each point seeded from the last, or from the seeds a curation note names);
  every point here starts from the file's initial state, so each dose-response follows
  the branch that state reaches.
- Every member also has the additive **AMICI direct-Newton job pair** (`setting
  amici-direct`), as on ss-net: the same references plus `integrateIfNewtonFails`
  and `newtonOnly`, Newton enabled and sensitivities off. The SBML suite has no
  write-only sinks, so its direct solves are unmasked, as its legacy ones are.

### What the suite spans

| axis | members |
|---|---|
| size | 2 to 31 species (at most 24 dynamic): curated BioModels with a steady-state curation are small, and the larger PEtab pre-equilibration problems read the clock, which `steady_state()` refuses (proposal §2.4) |
| bistable at the file's parameters | 3, 5, 7 |
| a switch crossed by the dose from the initial state | 1, 3, 4, 6, 7 |
| conservation laws (a singular full Jacobian) | 5, 6, 8, 9, 10 |
| rate rules only | 1 |
| species doses (constant or boundary species) | 2, 3, 4, 5, 6, 7, 8 |
| assignment rules | 2, 3, 4, 9, 10 |
| two compartments | 10 |
| steady-state data | 9 |

### Membership decisions

- **Criterion** (D5): curated BioModels whose curation reproduces a published
  steady-state curve or bifurcation diagram, that `steady_state()` accepts (no events,
  no clock), plus Blasi 2016 from PEtab for steady-state data; ordered by species count.
- **Blasi 2016** replaces BIOMD0000000210 (Chickarmane, Peterson 2008), the first
  alternate. It runs at the PEtab problem's nominal parameters, which the SBML holds
  rounded to 3–4 digits.
- **Dose grids** follow the curation notes' or figures' ranges where they give one
  (1, 2, 4, 5, 6, 8), at 20 points; Tyson 2003's homeostasis model (2) starts at S = 0.1,
  since at S = 0 no engine finds a steady state and the integration does not settle.
  Where they do not (3, 7, 10), the grid was chosen to cross the curated figure's
  response from the file's initial state: Ralser 2007 stops at `k_rel_TPI` = 0.25
  because at 0.1 BNGsim finds no steady state within 1e6 (DHAP is still growing, past
  4e6), while 0.2 converges.
- **Clean members (2026-11-25).** Three members choked a reference and are replaced by
  models of the same criterion every reference runs cleanly on; their specs stay, in no
  suite:
  - **Wilhelm 2009 (BIOMD0000000233):** COPASI returns the saddle (at S = 0.8) and
    libRoadRunner the other stable branch (at S = 1.1), at points the integration from
    the initial state does not reach; BNGsim agrees with run_network and AMICI at all 20.
  - **Palani 2011 (BIOMD0000000325):** libRoadRunner returns an unstable root at
    L = 3.79.
  - **Curien 2009 (BIOMD0000000212):** AMICI's integration to steady state stops before
    the threonine pool settles at the lowest dose (a net rate 9.5e-4 of its gross flux;
    a mode of about 1e7 s).

  In their place: Tyson 2003's homeostasis (BIOMD0000000309, Fig. 1g) and toggle
  (BIOMD0000000310, Fig. 1f) models, and Markevich 2004's two-kinase form
  (BIOMD0000000031, supplementary Fig. 9B), each from the curation-note search of §2.4.
  The suite now holds three models from each of the two publications, distinct BioModels entries
  each with its own curation. Screened and not taken: BIOMD0000000210, the named first
  alternate (COPASI returns the saddle; libRoadRunner an unstable root);
  BIOMD0000000009 (libRoadRunner not at a steady state); BIOMD0000000602 (COPASI finds
  none); BIOMD0000000245 (libRoadRunner returns the washout root, AMICI has no state for
  biomass, COPASI finds none; the harness's residual check also misjudges this model,
  whose parameters a rate rule moves: a gap to close before it could be admitted);
  BIOMD0000000505 (no engine converges); BIOMD0000000629 (AMICI not at a steady state);
  BIOMD0000000069 and 257 (no dose of the file as it is matches the curated figure).

## ssa-net: exact SSA on the `.net` generated from published BNGL

Members are ordered by network size, as in `ode-net`. Each correctness job compares BNGsim's
exact SSA ensemble with run_network's, libRoadRunner's and COPASI's (and with the network's
exact moments where `moments: linear` is declared), by the permutation max-T test of DESIGN
§5.3.

| # | problem | species / reactions | copy numbers | protocol (t_end; ensemble) | stochastic behaviour | evidence | how it entered |
|---|---|---|---|---|---|---|---|
| 1 | `bursty_autoregulated_gene_expression_lin2016` | 2 / 4 | mRNA 0–5, protein up to ~1100 | 3600 s; 10^4 | bursty autoregulation; Hill law | `data` (Fig. 3b) | seed |
| 2 | `demographic_noise_predator_prey_cycles_mckane2005` | 3 / 5 | N = 3200 individuals | 1200; 10^3 | noise-sustained quasi-cycles | `theory` (LNA spectrum) | seed |
| 3 | `three_stage_stochastic_gene_expression_shahrezaei2008` | 4 / 6 | DNA 1, mRNA 0–4, protein 0–155 | 2e4 s; 10^4, exact moments | promoter switching, bursts | `theory` (CME) | seed |
| 4 | `kinetic_proofreading_hlavacek2001` | 9 / 14 | 602 ligands beside 3e5 receptors; dimers 10–60 | 600 s; 10^4 | relaxation to a proofreading steady state | `theory` (exact steady state) | in place of Samoilov 2005 `_unordered_pair` (itself in place of the seed's primary) |
| 5 | `noise_resistant_circadian_oscillator_vilar2002` | 9 / 16 | genes 1, mRNA < 1 on average, proteins ~2e3 | 400 h; 10^3 | limit cycle under noise | `equations` + `data` | top-up; BNGL twin of `ssa-sbml`'s BIOMD0000000035 |
| 6 | `two_state_gene_expression_noise_munsky2012` | 10 / 14 | promoters 1, mRNA 0–134 | 6000 s; 10^4 | bimodal, long-tailed and Poisson transcripts; `if()` laws | `theory` (FSP, Eq. 2) | seed |
| 7 | `tcr_signaling_bistability_lipniacki2008` | 37 / 97 | pMHC 30 … ERK 3e5 | 3 h; 100 | bistable switch | `data` (Fig. 7B, ODE) | seed |
| 8 | `prion_nucleated_polymerization_rubenstein2007` | 41 / 483 | 3 seed trimers beside 600 PrPC | 365 d; 150 | nucleation or extinction | `data` (Fig. 2, SSA) | replaces the seed's `_benchmark` |
| 9 | `membrane_anchored_multisite_phosphorylation_dushek2011` | 143 / 284 | one substrate molecule | 1000 s; 2000 | Bernoulli occupancies; 20 identical sites | `data` + `theory` | top-up |
| 10 | `early_fceri_signaling_faeder2003` | 354 / 3680 | Lyn 28 … Lig 6000 | 600 s; 200 | early response, thousands of reactions | `data` (Fig. 3) | top-up, in place of Kochańczyk 2017 |

### Protocol and comparison

- A protocol is the record's own stochastic action (McKane, kinetic proofreading, Vilar,
  Lipniacki, Rubenstein, Faeder), run as an ensemble from the record's seed state rather than as its
  one seeded trajectory, or, where the record samples a stationary distribution from one
  long trajectory or has no SSA action, an ensemble relaxing from the seed state over
  a stated window (Lin, Shahrezaei, Munsky, Dushek). Each spec says which and why.
- Every member runs its record's horizon. Each engine has up to 8 h for its ensemble, as a
  part of its own (`bench submit` splits a long job into one array task per engine), and a
  reference whose ensemble is planned past 4 h runs it in chunks of the same seeds (DESIGN
  §5.3). Lipniacki 2008's 3 h costs per trajectory BNGsim 64 s, run_network 130 s,
  libRoadRunner 279 s (its 100 run as two chunks of 50) and COPASI 56 s; Faeder 2003's
  10 min BNGsim 3.8 s, run_network 9 s, libRoadRunner 47 s and COPASI 34 s, most of COPASI's
  the task's initialisation, repeated for each trajectory's seed (one-trajectory probe of
  every engine, 2026-11-25). The specs give each engine's cost (`size.ssa_ms_<engine>`).
- Every non-integer initial count is rounded half up for every engine (DESIGN §5.3):
  Munsky 2012's three regulated transcripts start at 24.999999999999996 as the file
  evaluates, so libRoadRunner, which does not round, now starts from the same 25 molecules
  as the rest. It is the only member with a count that is not whole.
- Exact moments are declared only for member 3. Member 9's network is first order in one
  molecule, so its moments are known too, but 143 species is past the linear-moment
  solver's limit of 40.

### What the suite spans (DESIGN §3.2, SSA)

| axis | members |
|---|---|
| copy numbers | one molecule (9); single-copy genes or promoters (1, 3, 5, 6); up to ~3e5 (7) |
| size | 2–354 species, 4–3680 reactions |
| known moments | in the job: exact moments (3); in the records' checks: LNA spectrum (2), CME (3), FSP (6), the Markov chain's null space (9); the CME's stationary mean ratios of the proofreading chain (4: E[D_i]/E[D_i-1] = 2/3, checked on the smoke) |
| dynamics | stationary distributions (1, 3, 6); limit cycle (5); quasi-cycles (2); bistable switch (7); nucleation and extinction (8); relaxation (4, 9, 10) |
| rate laws | mass action; functional: Hill (1), `if()` (6) |

### Membership decisions

- **Seed:** eight published BNGL models simulated with exact SSA in their source
  studies. Five are kept as they are.
- **Samoilov 2005, `_unordered_pair` for the primary:** the primary's driver `N + N` fires
  at twice the convention under which `_unordered_pair` reproduces the publication's Fig. 3A
  (one mode where the publication has two); BNGL-Models#72 asserts that check.
- **Kinetic proofreading (Hlavacek 2001) in place of Samoilov `_unordered_pair`**
  (2026-12-04): Samoilov's repeated reactant (`N + N`) makes libRoadRunner UNSUPPORTED by
  design, so not every reference could judge it; it stays in `psa-net`. Kinetic proofreading
  meets the admission criterion: published, its file verified without BNGsim (the exact
  steady state against BNG2.pl, 1e-6 asserted), counts, and the record's own (commented) SSA
  action. Its first-order modification steps pin the CME's stationary means
  (E[D_i]/E[D_i-1] = 2/3, E[D_5]/E[D_4] = 2), which every engine met within 4e-4 on a 10^4
  smoke (bngsim 0.18.0, BioNetGen 2.9.5); that smoke passed against all three references
  (COPASI p 0.27, libRoadRunner p 0.012, run_network p 0.12). No other candidate keeps a
  repeated reactant with libRoadRunner able to run it, so that axis now rests on `psa-net`
  (Samoilov) and on `ssa-sbml`'s laws written `k*X*(X-1)/2`.
- **Kochańczyk 2017 out:** its record declares no exact-SSA action, and exact SSA is about
  6e8 events per hour of its protocol. It stays in `psa-net`.
- **Rubenstein 2007, the primary for `_benchmark`:** `_benchmark` has no stochastic check;
  the primary's Fig. 2 check is of SSA. `_benchmark` moves to `psa-net`.
- **Top-ups:** Vilar 2002 (asserted in BNGL-Models#73), Dushek 2011 (#71) and Faeder 2003
  (Fig. 3 data check, #70) in place of Kochańczyk.

## psa-net: partial scaling (PSA) on the `.net`

Every correctness job draws BNGsim's and run_network's ensembles at exact SSA and at N_c =
10, 30, 100, 300 and 1000, and gates like for like and exactness where nothing scaled
(DESIGN §5.4); PSA's error against exact SSA is reported per N_c.

| # | problem | species / reactions | populations | protocol (t_end; ensemble) | run_network PSA | how it entered |
|---|---|---|---|---|---|---|
| 1 | `bursty_autoregulated_gene_expression_lin2016` | 2 / 4 | mRNA 0–5 beside protein ~1100 | 3.6e4 s; 10^4 | runs (2.9.3 aborted at t = 0: a zeroth-order reaction) | top-up |
| 2 | `noise_induced_bistable_futile_cycle_samoilov2005_unordered_pair` | 7 / 10 | E, N ≤ 20 beside X ~1.8e3 | 10 s; 100 | runs | top-up |
| 3 | `noise_resistant_circadian_oscillator_vilar2002` | 9 / 16 | genes 1 beside proteins ~2e3 | 400 h; 500 | runs | top-up |
| 4 | `mapk_relaxation_oscillations_kochanczyk2017` | 34 / 65 | 6e3–3e6 | 1 h; 200, exact 40 | runs | seed |
| 5 | `tcr_signaling_bistability_lipniacki2008` | 37 / 97 | 10–3e5 | 3 h; 200, exact 100 | runs | seed |
| 6 | `car_cd3zeta_phosphorylation_rohrs2018` | 65 / 192 | LCK 20 beside CD3ζ 2e4 | 1000 min; 1000 | runs, given BNG2.pl's edgepop replies | top-up |
| 7 | `scaffolded_mapk_cascade_kocieniewski2012` | 85 / 487 | 1e5–5e5 | 500 s; 100 | runs | top-up |
| 8 | `prion_nucleated_polymerization_rubenstein2007_benchmark` | 121 / 3843 | 3 seed trimers beside PrPC 3.8e3 | 10 d; 200 | runs (2.9.3 crashed at t = 0: a zeroth-order reaction) | seed |
| 9 | `early_fceri_signaling_faeder2003` | 354 / 3680 | Lyn 28 … Lig 6000 | 600 s; 200 | runs | top-up |
| 10 | `combinatorial_egfr_signaling_blinov2006` | 356 / 3749 | 1.3e4–1.2e6 | 120 s; 100 | runs | top-up |

### Protocol and comparison

- *exact N* (`exact_replicates`) is a smaller ensemble for the two exact-SSA ensembles
  alone, where an exact trajectory costs tens of seconds and a scaled one seconds
  (Kochańczyk: 49 s exact, 1.5–5.5 s scaled, per 10 min).
- Every member runs its record's protocol whole: Kochańczyk the record's PSA hour,
  Lipniacki its 3 h, Kocieniewski and Blinov their ODE protocols' 500 s and 120 s (their
  commented stochastic actions), Faeder its 10 min, Rohrs its 1000 min. Each of the twelve
  ensembles has up to 8 h and is a part of its own (`bench submit` splits a long job into
  one array task per ensemble). BNGsim's PSA runs interpreted propensities and is no faster
  than exact SSA on Kocieniewski and Blinov at the larger N_c. The specs give each
  ensemble's measured cost per trajectory (`size.psa_ms_<variant>`, one-trajectory probes,
  2026-11-25); the slowest ensemble of the suite is Lipniacki's run_network exact SSA, about
  3.7 h.
- **run_network's PSA on a zeroth-order reaction** (0 -> X): run_network 2.9.3 aborted at
  t = 0 on Lin 2016 (its documented "scaling factor of 0 th reaction < 1") and crashed at
  t = 0 on both Rubenstein 2007 files and Munsky 2012. BioNetGen 2.9.5 fixed it
  (bionetgen#358): on 2.9.5 Lin 2016 passes all seven verdicts (run_network exact p 0.48,
  PSA p 0.15–0.74) and Rubenstein `_benchmark` all six (p 0.80; 0.006–0.74), their full
  protocols (smoke, 2026-12-04, bngsim 0.18.0). So both stay; the swaps drafted for them
  under 2.9.3 (kinetic proofreading, TNF 2021) were not made. Rohrs 2018's run_network
  failures were the harness's: run_network asks BNG2.pl (`edgepop`) when a species no
  reaction consumes first appears, and was given no reply (DESIGN §5.3). Through 2.9.5
  that was fatal; 2.9.6 completes without a reply (bionetgen#361); 2.9.7 asks only when
  given `--on-the-fly` (bionetgen#394), which the harness passes, as BNG2.pl does.

### What the suite spans (DESIGN §3.2, PSA)

| axis | members |
|---|---|
| populations spanning orders of magnitude | every member; 2–3 orders (1–3, 6, 8, 9), 3 or more (4, 5, 10) |
| low copies beside scaled ones | single genes (3), low-copy enzymes or drivers (2, 6, 9), seed aggregates (8), mRNA (1) |
| uniformly large populations | 7, 10 |
| size | 2–356 species, 4–3843 reactions |
| the three published models of Lin et al. 2019 | 4, 5, 8 |

### Membership decisions

- **Seed:** the three published models of Lin, Feng & Hlavacek (2019), kept whole.
- **Top-ups**, by Lin et al.'s own rule (populations large enough to make exact SSA slow),
  with populations spanning two to three orders and exact SSA feasible as the N_c = ∞
  reference: Lin 2016, Samoilov `_unordered_pair`, Vilar 2002, Rohrs 2018, Kocieniewski 2012,
  Faeder 2003 and Blinov 2006.

## sens-net: forward sensitivities on the `.net` generated from published BNGL

BNGsim's CVODES forward sensitivities `dx/dp` against AMICI's, central finite
differences from `run_network` and COPASI's (DESIGN §5.6). Every member is pinned at
`wshlavacek/BNGL-Models` main `e1ea38c`, where the upstream checks of #60–#66 (and every
later one) are merged; members 6, 9 and 10 are `ode-net`'s files. Each protocol is the
member's published experiment: one measured phase from the network's seeds, or an
ordered list of finite phases (`phases`: a duration, the parameters each sets, the
species each resets; D3b). Members are ordered by N x N_p as the proposal counted it
(`suites-deterministic.md` §2.1); with the parameter counts the harness takes from the
generated networks, 4 and 5 swap (1800 against 1760).

| # | problem | species / reactions | N_p (convention) | protocol | evidence | how it entered |
|---|---|---|---|---|---|---|
| 1 | `nfkb_reduced_onoff_jaruszewiczblonska2023` | 7 / 15 | 13 (fitted) | one phase, 0–43200 s, 144 steps; TNF on for 0–7200 s through a clock-gated rate | `author_file`: the authors' S1 Code file, 7.7e-7 of peak | seed |
| 2 | `igf1r_ligand_binding_erickson2019` | 27 / 96 | 11 (independent; the fitted 7 a setting) | one phase, 0–14400 s, 48 | `author_file`: the authors' `IGF1R_fit.bngl` at Table 1, 1.2e-7 of peak | seed, the curated record's file |
| 3 | `atf2_phosphoswitch_kirsch2020` | 48 / 152 | 21 (independent; the fitted 4 a setting) | 20000 s at Stim = 0, then Stim = 1 over 0–2466 s, 18 | `author_file`: the authors' Supplementary Software 1, difference 0 | seed, at its stimulated protocol |
| 4 | `multisite_egfr_phosphorylation_salazarcavazos2020` | 75 / 618 | 24 (independent; the fitted 6 a setting) | one phase, 25 nM EGF, 0–300 s, 300 | `data`: the PEtab collection's published fit, 1/2 chi^2 within 4.2e-6 | seed, the curated record's file |
| 5 | `cstar_skmel133_melanoma_rukhlenko2022` | 44 / 56 | 40 (fitted, less 3 derived) | 86400 s without inhibitors, then the ERK inhibitor at dose 1 over 0–86400 s, 864 | `author_file`: the authors' `SKMEL-133-3.bngl`, 15 of 16 phases bit-identical, 1 at 2.7e-14 | seed, at its published protocol |
| 6 | `shp2_regulation_and_function_barua2007` | 149 / 1032 | 22 (independent) | one phase, 0–1000 s, 200 | `data` + `structure` (`ode-net` 5) | seed |
| 7 | `cstar_trka_ngf_rukhlenko2022` | 82 / 405 | 88 (independent; the fitted 8 a setting) | 50000 s, S reset to 2*S0, 50000 s, then Lig_on = 1 over 0–2700 s, 270 | `author_file`: the authors' `TrkA_S_model.bngl`, all 9 phases bit-identical | seed, at its published protocol |
| 8 | `cstar_trkb_bdnf_rukhlenko2022` | 114 / 645 | 91 (independent; the fitted 8 a setting) | as 7 | `author_file`: the authors' `TrkB_S_model.bngl`, all 9 phases bit-identical | seed, at its published protocol |
| 9 | `cell_cycle_oscillator_lang2024` (`_fitted`) | 73 / 332 | 158 (fitted: 114 rate constants and 47 initial values, less 3 at zero) | one phase, 0–136471.6 s, 300 | `author_file` + `equations` (`ode-net` 3) | seed, `_fitted` in place of `v3_2_0` |
| 10 | `combinatorial_egfr_signaling_blinov2006` | 356 / 3749 | 43 (independent) | one phase, 0–120 s, 120 | `data` (`ode-net` 6) | seed |

N_p is the number of parameters differentiated, as the harness selects them from the
generated `.net` (`sens.select_parameters`): `independent` is every parameter written as a
number that reaches a rate or an initial amount, less one the protocol sets, one that sizes
a compartment, and one whose value is zero without a `parameter_scales` entry; `fitted` is
the problem's fitted set. Where the fitted set is below 10, every independent parameter is
differentiated and the fitted set is a job setting of its own (D3c).

### What the suite spans (DESIGN §3.2, sensitivities)

| axis | members |
|---|---|
| size | 7 to 356 species; N_p 11 to 158; N x N_p 91 to 15.3k |
| multi-phase protocol, sensitivities carried across | 3 and 5 (a parameter changed between phases), 7 and 8 (and a species reset: S := 2*S0) |
| derived-parameter chains to rates and initial amounts | 2, 4; initial values differentiated in 2, 3, 4, 6, 7, 8, 9, 10 |
| rates that switch during a run | 1 (TNF on, then off, through a clock species) |
| piecewise `if()` rates of the state | 5, 7, 8 (the phenotype coordinate's force) |
| oscillator | 9 |
| N_p above 50 | 7, 8, 9 |

### Membership decisions

- **Seed:** eleven published BNGL sensitivity problems: eight PyBNF-fitted problems, named
  here by their BNGL-Models job (Erickson 2019 `igf1r`, Jaruszewicz-Błońska 2023 `reduced_onoff`, Kirsch 2020
  `p38atf2_binding`, Salazar-Cavazos 2020 `egfr_simpull`, Lang 2024 `v3_2_0`, and Rukhlenko
  2022's `cstar_trka`, `cstar_trkb` and `cstar_skmel133_bmra_exact`) and three large
  networks differentiated over every independent parameter (Barua 2007, Blinov 2006,
  Faeder 2003 `_fyn`). Proposal §2.1, decisions D3, D3b, D3c (§4.2).
- **Faeder 2003 `_fyn` dropped:** not published (its own header says so), as in
  `ode-net`. That leaves exactly ten, so there is no top-up (§4.1).
- **Lang 2024 `v3_2_0` replaced by `cell_cycle_oscillator_lang2024_fitted`:** `v3_2_0` is
  the `_fused` network at the pre-fit nominal point; `_fitted`
  (`ode-net` 3) is the same network at the authors' optimum (§4.1).
- **Erickson 2019: the curated record's file in place of the job file:** the job ships the
  Kiselyov et al. 2009 pre-fit point; the record is at Erickson et al.'s Table 1 (§4.1).
- **Jaruszewicz-Błońska 2023, Erickson 2019, Kirsch 2020, Salazar-Cavazos 2020, TrkA, TrkB
  and SK-MEL-133 verified upstream** (D3): one BNGL-Models PR
  each, a pinned author file or published fit and a BNG2.pl check with an asserted
  tolerance (#63, #64, #65, #66, #60, #61, #62). Every one passed, so no fallback of §2.1
  was needed. Kirsch 2020's data comparison is reported, not asserted (the Source Data's error
  bars admit no derived tolerance); its evidence is the authors' own file, which the job
  file reproduces exactly.
- **The published protocols, not unstimulated relaxations:** Kirsch 2020, TrkA, TrkB and
  SK-MEL-133 do not run from the seed state without their stimulus. Kirsch 2020 equilibrates
  and then stimulates; SK-MEL-133 equilibrates for the authors' 86400 s and then adds the ERK
  inhibitor (the job's first experiment and the authors' first 86400 s arm; the job file
  routes that inhibitor through the parameter `I_ERK_conc`, so the change is a parameter
  set, and the inhibitor species it seeds takes part in no reaction); TrkA and TrkB run the
  authors' 50000 s, S := 2*S0, 50000 s, then ligand. Every equilibration is finite:
  p38-ATF2 has an absorbing state, and from the seeds the cSTAR Trk networks' steady state
  lies in another basin of S than the authors' protocol reaches (upstream check).
- **Parameters:** SK-MEL-133's three force coefficients `beta_SRC`, `beta_mTOR`, `beta_PKC` are
  fitted but written as derived parameters (`x / phen_scale`), so they cannot be
  differentiated as parameters: 40 of its 43. Lang's fitted set has three rate constants
  at zero at the optimum, which have no relative step: 158 of 161. Salazar-Cavazos counts
  24 independent parameters, the proposal 23.
- **Grids and tolerances:** the measured grid is coarser than the authors' output grid
  for 7 and 8 (10 s, not 1 s) and than the `ode-net` protocol for 9 and 10 (every fourth
  point; 1 s, not 0.2 s), so that one engine's sensitivities stay at tens of MB. The
  cSTAR members and Lang run at rtol 1e-10 / atol 1e-12 and their finite differences at
  1e-12 / 1e-14: BioNetGen's defaults err up to 1.45e-2 of a species' peak on TrkB
  (upstream check). BNGsim takes `atol` as a plain float, its own per-species ceiling,
  in the sensitivity solve and the plain one; ode-net holds it exactly instead, to
  match run_network (DESIGN §5.6).
- **Expected references that do not apply:** COPASI's time-course sensitivities cannot
  start from an earlier phase's, so it is `not_applicable` on 3, 5, 7 and 8. BNGsim through
  0.19.0 refuses to carry sensitivities across a species reset (7, 8), which is BNGsim's
  result to record. Later bngsim carries them (lanl/bngsim#1950) once the harness gives it
  the reset species' row, which it does after every reset.
- **Reference failures (2026-11-25): the suite keeps its ten.** Only Kirsch 2020 and
  SK-MEL-133 (3, 5) run cleanly on every reference that applies. The others:
  - COPASI's time-course sensitivities are refuted by AMICI and the finite differences on
    the reduced NF-κB model (`k_3`, `k_deg`) and on the fitted sets of Erickson 2019 and
    Salazar-Cavazos 2020; fail on Erickson 2019's zero-valued parameter; and run past
    their budget (1800–3600 s) on Salazar-Cavazos 2020, Barua 2007, Lang 2024 and Blinov
    2006. AMICI fails on Lang 2024 too (status -1): it uses up its default budget of
    10,000 steps for the whole run at t = 71,324 of 136,472. Given 1,000,000 (a re-run
    on 2026-12-06, AMICI 1.2.0), it finishes in 17,461 steps and agrees with BNGsim on
    all 12,956 columns (1.1e-7 of a column's peak); the failure is AMICI's default, as
    its users run it.
  - BNGsim refuses TrkA and TrkB (7, 8): it does not carry sensitivities across the
    S := 2·S0 reset (AMICI's chain and the finite differences agree with each other there,
    to 2.4e-5–1.7e-4). That is BNGsim's gap, a bug to fix, so they stay. It was fixed
    after 0.19.0 (lanl/bngsim#1950): given the row of S after the reset, bngsim main
    passes all four TrkA and TrkB jobs against AMICI and the finite differences.

  The accepted fallbacks of §2.1 (D3) were screened, and none is cleaner: AMICI stops
  (status -1) on Miller 2026 `_kocieniewski2013` (TrkA's), Barua 2013 (TrkB's) and Vilar
  2002 (the NF-κB model's), where COPASI also runs past its budget on the first two.
  Each time AMICI used up its default budget of 10,000 steps for the whole run; given
  1,000,000 (re-run on 2026-12-06, AMICI 1.2.0) it finishes all three and agrees with
  BNGsim on every column (11,766, 19,496 and 78,069 steps; to 9.8e-7, 5.9e-7 and
  1.0e-7 of a column's peak). Beyond that,
  AMICI's sensitivity to the initial amount of a species no reaction changes (a
  catalyst) is wrong on Cheemalavagu 2024 (SK-MEL-133's; PTP1 and PTP3, where the finite
  differences agree with BNGsim) and on Rohrs 2018 (Erickson's; LCK), and COPASI is
  refuted on Rohrs 2018 as well. BNGsim agrees with the finite differences on every one.
  So the seed's members stay, each failure recorded.

### Parameter sharding (sens_shard)

Six of the ten `sens-net` members have one measured phase from the network's
initial state, so BNGsim can shard their forward-sensitivity solve
(`compute_all_sensitivities`): `nfkb_reduced_onoff_jaruszewiczblonska2023`,
`igf1r_ligand_binding_erickson2019`,
`multisite_egfr_phosphorylation_salazarcavazos2020`,
`shp2_regulation_and_function_barua2007`, `cell_cycle_oscillator_lang2024` and
`combinatorial_egfr_signaling_blinov2006`. The four multi-phase members are
excluded: the sharded call has no parameter-set/species-reset protocol and does
not carry sensitivities across a phase boundary. Each member runs `auto` and,
where the fitted set is a different selection (Erickson 2019 and
Salazar-Cavazos 2020), `fitted`: 16 jobs, a correctness and a whole-node timing
job per setting.

The requested worker grid is fixed at 1–6, not the host's CPU count. BNGsim turns
a request into `chunk_size = ceil(N_p / requested)` and
`n_chunks = ceil(N_p / chunk_size)` chunks, so different requests can name one
configuration; each distinct `(chunk_size, n_chunks)` is measured once with its
requested counts kept as aliases and `n_workers = n_chunks`. The stitched tensor
must pass the sensitivity column verdict against the coupled serial solve
(correctness oracle); a configuration that does not is a DIFF and is not timed.
Every solve here, sharded, serial and plain, holds `atol` exactly (`bngsim.ExactAtol`),
unlike sens-net's own solves, so all of them run at one tolerance.
Timing reports wall and process CPU (which includes every worker thread) beside
the serial coupled solve and the plain solve (`base`, the floor each shard
repeats, since every chunk integrates the trajectory again). Snapshots are
`published/sharding/<label>/` (`bench sharding publish`, then
`bench publish --index`); see `docs/published_format.md`. A release run submits
the `sens_shard/` correctness jobs with the suites, times them in the chain job,
and publishes the snapshot with the suites.

## sens-sbml: forward sensitivities on SBML, from PEtab benchmark problems

BNGsim's forward sensitivities on the SBML of ten PEtab benchmark problems, each applied
as PEtab defines it, against AMICI's own PEtab importer and central finite differences
from libRoadRunner (`bench.capabilities.sens_sbml`). Every member is pinned at
`Benchmarking-Initiative/Benchmark-Models-PEtab` `4d20850` (the commit BNGL-Models' Grein
job and AMICI v1.1.0's CI resolved): the SBML is the spec's `source`, and its `petab:` block
pins the YAML and the four tables by sha256 (D12). Members are ordered by N x N_p, N the
SBML species and N_p the sensitivity set (`suites-deterministic.md` §2.2, decision D4).

| # | problem | PEtab id | species / reactions | conditions (measurements) | estimated / N_p | what the problem adds | AMICI v1.1.0 CI |
|---|---|---|---|---|---|---|---|
| 1 | `sphingolipid_rheostat_apoptosis_armistead2024` | `Armistead_CellDeathDis2024` | 4 / 8 | 2 (58), each setting a switch and four initial values | 14 / 10 | initial values set per condition | G |
| 2 | `stat5_dimerization_isoforms_boehm2014` | `Boehm_JProteomeRes2014` | 8 / 9 | 1 (48) | 9 / 6 | two compartments of unequal volume; initial assignments | G + L |
| 3 | `ip3_receptor_type2_dynamics_sneyd2002` | `Sneyd_PNAS2002` | 6 / 10 | 9 (135), IP3 and Ca doses | 15 / 14 | a dose-response read as nine conditions | G + L |
| 4 | `akt_pathway_low_pass_filter_fujita2010` | `Fujita_SciSignal2010` | 9 / 11 | 6 (144), EGF steps and ramps | 19 / 16 | a time-dependent input set per condition; scaling parameters | G + L |
| 5 | `il13_signaling_lymphoma_raia2011` | `Raia_CancerResearch2011` | 14 / 16 | 4 (205), IL13 doses | 39 / 18 | two compartments (10 / 100); a noise model that reads the state | G |
| 6 | `covid19_italy_interventions_giordano2020` | `Giordano_Nature2020` | 13 / 13 | 1 (313) | 50 / 43 | 55 `piecewise` terms in time (rates switched at intervention dates) | G |
| 7 | `histone_h3_k27_k36_methylation_zheng2012` | `Zheng_PNAS2012` | 15 / 60 | 1 after a pre-equilibration (60) | 46 / 45 | **pre-equilibration**: sensitivities carried from a steady state | G + L |
| 8 | `jak2_stat5_dual_feedback_bachmann2011` | `Bachmann_MSB2011` | 25 / 36 | 36 (541) | 113 / 27 | initial values set per condition through initial assignments; log10 observables | L |
| 9 | `insulin_signalling_oxidative_stress_smith2013_petab` | `Smith_BMCSystBiol2013` | 133 / 367 | 35 (62), species and parameters set | 25 / 16 | **3 events** (insulin pulses); 5 compartments of 6.4e-14 to 1.65e-11; amount-only species | L (AMICI's own regression value) |
| 10 | `smad_complex_gene_expression_lucarelli2018` | `Lucarelli_CellSystems2018` | 33 / 57 | 16 (1755) | 84 / 69 | three estimated totals reach initial values through the condition table; 65 log10 observables | L |

Evidence: every member is `author_file` (the collection holds the authors' model, data and
fitted nominal parameters). AMICI v1.1.0's benchmark test checks each at that commit: G, the
likelihood gradient against finite differences at nominal plus 5% noise; L, the
log-likelihood at nominal against a stored value, which the specs copy as `llh_reference`.

### Protocol and comparison

- **The PEtab problem is applied, not just its SBML** (the SBML alone applies none of
  the tables). For each simulation condition of the measurement table: the SBML's values,
  overridden by every SBML parameter's nominal value in the parameter table, overridden
  by the condition table (a number, or a parameter-table id standing for its nominal
  value); initial assignments evaluated at those values; the condition's species
  initial values; the condition's measurement times from t = 0. A pre-equilibration
  runs the pre-equilibration condition to steady state on the same model, then the
  simulation condition's parameters take effect and the state, with its
  sensitivities, carries over, except a species the simulation condition sets, which
  starts again at that value with that value's derivative as its sensitivity row (zero
  for a number). No member sets one after a pre-equilibration. The harness reads the
  tables itself (`bench.petab_problem`, no `petab` library); AMICI reads them through
  `petab` 0.10.0, an independent application.
- **Sensitivity set:** the estimated parameters that are the model's own SBML parameters,
  in parameter-table order: not a noise, scaling or offset parameter (those never reach the
  state), not a condition-table column (the experiment's). The spec writes the set down; the
  harness and a unit test re-derive it from the pinned tables and refuse a spec that differs.
- **Engines:** BNGsim (`Model.from_sbml`, both CVODES correctors, `atol` a plain float, its
  per-species ceiling, as on the ode-sbml path), its pre-equilibration by
  its own recipe (`run(steady_state=True)`, then `carry_sensitivities=True`); AMICI's PEtab
  importer (`amici.importers.petab.v1`, `simulate_petab` with forward sensitivities, its
  steady-state pre-equilibration; sensitivities on the PEtab scale put back on a linear
  one); libRoadRunner central differences at steps 1e-3 and 5e-4 of each parameter, at
  rtol 1e-10 and atol 1e-12. COPASI is not wired for PEtab conditions (recorded).
- **Outputs:** the state species, by SBML semantics (an amount for a species with
  `hasOnlySubstanceUnits`, a concentration otherwise; BNGsim reports concentrations, which
  the harness multiplies by the constant compartment size for Smith's amount-only species),
  and every measurement row's observable, at each condition's measurement times, the
  conditions end to end. The verdict is `sens-net`'s column error of the semi-scaled
  sensitivity (tol 1e-3, with its floors, refutation and coverage rules). An observable is
  formed from the states by the harness for BNGsim and the finite differences, and by AMICI
  itself for AMICI.
- **Problem-level checks**, part of the outcome: BNGsim's PEtab log-likelihood at nominal
  against AMICI's (atol 1e-3 + rtol 1e-6; AMICI's cost functions, 1.2.0's as 1.1.0's,
  keep the Jacobian term of a log-transformed observable, as PEtab's do) and against
  AMICI's stored value; its gradient over the sensitivity set against AMICI's forward
  gradient, within 1e-3 of the size of the rows' contributions (at the fitted point the
  gradient is a cancelled sum).
- **A sampled verdict** (`protocol.sens.sample`) is for a problem too large to compare whole.
  No member sets it; the core problem `pan_cancer_drug_response_froehlich2018` does.
  - `conditions`: the simulation conditions the column verdict reads, for every engine.
  - `fd_parameters`: the parameters the finite differences move, on those conditions.
  - `gradient`: the conditions the gradient checks cover, `all` (the default) or `sample`,
    the sampled ones. With `sample`, BNGsim and AMICI solve the other conditions without
    sensitivities, for the likelihood. Froehlich sets it: there BNGsim's steady state with
    the 4,088 sensitivities takes some 9 s a condition, and where `steady_state` refuses them
    (12 of the 50 sampled, in a pilot with bngsim 0.18.0) the time course to the steady state
    takes some 30 min a condition. At that share of all 9,169 conditions, the gradient would
    take some 1,100 h.
  - `conditions` and `fd_parameters` are each the given number of ids ranked first by the
    sha256 of `<seed>:<id>`. With one seed, a smaller sample is part of a larger one. The
    record lists both.
  - The likelihood check against AMICI still covers every condition. The gradient check
    covers every parameter, and every condition unless `gradient` is `sample`. The likelihood
    check against the finite differences covers the sampled conditions. libRoadRunner refutes
    a likelihood disagreement with AMICI only if AMICI also disagrees on those conditions and
    agrees on the others.
  - A refutation of AMICI's columns excuses a gradient disagreement only for the parameters
    whose columns were refuted, and for none where conditions are sampled. Such a DIFF, with
    `gradient_vs_amici_unrefuted_parameters` passed, means that AMICI's columns were refuted
    inside the sample and that nothing vouches outside it.
  - Where conditions are sampled, BNGsim's second configuration is compared with the default
    by its likelihood and gradient as well, over the conditions each check covers.
  - A sampled verdict's scales are the sample's own, and so are the columns the finite
    differences resolve and those counted as significant. A PASS on more
    conditions does not imply a PASS on fewer: not of the whole problem for a sample, nor of
    a larger sample for a smaller one.
- **Steady-state measurements** (t = inf). A condition measured only at steady state is
  solved to it from the condition's initial state. A condition measured at t = inf after a
  pre-equilibration is refused (the harness solves only from an initial state). No member
  has such measurements; the core problem `pan_cancer_drug_response_froehlich2018` has them
  at all 9,169 of its conditions.
  - BNGsim: `Simulator.steady_state` with the sensitivity set, `dY_ss/dp = -J^-1 ∂f/∂p`
    (one factorization and a back-solve per parameter, no sensitivity integration). Where
    it refuses the sensitivities, it names the route left: a time course with forward
    sensitivities run to the steady state. The harness takes that route (`run` to
    `preeq_max_time`, which BNGsim must mark steady there), and the record counts each
    condition's route and keeps the first refusals. A condition that BNGsim reports not
    converged, whose refusal names no time course (for example, at a steady state on a
    rate law's branch point, which has no derivative), or whose time course is not steady
    at `preeq_max_time`, is BNGsim's refusal: the job is UNSUPPORTED, with the count.
  - AMICI: its PEtab simulation at t = inf, the state and its sensitivities integrated to
    the steady state together (steady-state computation and sensitivity modes
    `integrationOnly`, AMICI's defaults), and its steady-state check at 1e-3 of the run's
    tolerances rather than 100 times them (`AMICI_STEADY_STATE`, recorded). It never runs
    its Newton solver, since Newton's method alone can converge on a non-physical steady
    state, and never takes the sensitivities from the linear system at the steady state
    alone: on Froehlich at SHP77 that left three columns up to 4.4 times the column
    tolerance from BNGsim's, where AMICI's integrated ones agree with BNGsim's (#67). The
    integration costs some 800-950 s a condition there. With the default check AMICI's
    states stop short of Froehlich's steady state (at HT144 they are up to 0.3% from
    BNGsim's root).
  - libRoadRunner: integration to `preeq_max_time`, its residual recorded, so the finite
    differences difference a steady state too.
  - BNGsim's Simulator is built with its ∂f/∂p derivation budget lifted
    (`SENS_DERIV_BUDGET`). The budget is wall-clock: a build that passes it hands the
    columns to CVODES' difference quotient, so which right-hand side a job measured would
    depend on the machine's speed, and with the difference quotient Froehlich's time course
    to the steady state does not finish in hours (lanl/bngsim#2101). With the budget lifted
    Froehlich's build takes some 5 min. The record says whether the analytic right-hand
    side was built.
  - No CVODES corrector runs at a steady state, so where every condition is one, BNGsim's
    second configuration is not run.
- `rtol` 1e-8 and `atol` 1e-10 on every member; a pre-equilibration, and a time course to a
  steady state, may integrate to 1e6 (`preeq_max_time`).
- **Parts.** Every engine evaluates one condition at a time and keeps each condition's
  states, the sensitivities of the verdict's conditions only, and each measurement row's
  observable and its gradient, so its memory does not grow with the number of conditions
  times the sensitivity set. An engine planned to take longer than `PART_SECONDS` (30 min)
  has its conditions dealt round-robin into parts (`Job.parts`), the verdict's first, so
  each part gets an even share of the costly ones. Where the spec plans refused steady
  states (`size.steady_state_sensitivities_refused`), each of BNGsim's parts gets at most
  one condition solved with the sensitivities, since which ones BNGsim refuses is not
  known before the run. So does each of AMICI's parts where its integration of a steady
  state's sensitivities takes more than half of `PART_SECONDS` (on Froehlich, every one:
  50 parts of one integration each, at some 3 GiB a process; the plan has no memory
  field, #126). Each part runs as a process of its own under the engine budget,
  repeats its engine's build, and stores what it computed beside the job's record. The run
  that scores the job reads the parts, so its result is the same whether or not the job
  was split.
- **Timing** interleaves one evaluation of the whole problem per engine: both BNGsim
  correctors (the default alone where every condition is a steady state), AMICI's forward
  sensitivities and its adjoint gradient of the PEtab log-likelihood (D7, timing only), and
  the plain solves of BNGsim and libRoadRunner that a finite-difference gradient pays
  N_p + 1 or 2 N_p times.
  - Where conditions are sampled, it times the sampled conditions and scales their time up
    to the whole problem's by the number of conditions (the record's `timed_conditions`).
  - A condition whose sensitivities BNGsim took from the time course to the steady state
    is timed once per engine, BNGsim's in its cold run, and not in every round (the
    record's `timed_once`). On Froehlich one takes some 30 min, so a round of the sample
    would take some 6 h. Each engine's time adds those once-timed seconds to each of its
    rounds, which repeat the other timed conditions. The reproducibility check and the
    confidence intervals cover those rounds only.
  - AMICI's trial runs first, in a forked child under the engine budget. On Froehlich it
    integrates the sensitivities of the 38 other sampled steady states, some 10 h, so it
    stops at the budget and AMICI is not timed there (its record names the timeout). The
    plan holds the trial at the budget and none of AMICI's rounds.
- **Planning** (`bench plan`, never part of a freshness key) reads two `size` keys beside
  the others: `steady_state_conditions`, the conditions measured at t = inf, and
  `steady_state_sensitivities_refused`, the number of sampled conditions (of all conditions,
  where none are sampled) at which BNGsim refused the steady-state sensitivities in a pilot.
  Each of those is planned at its time course's cost. AMICI's steady state with the
  sensitivities is planned as its integration: 0.42 times a plain steady-state solve per
  sensitivity column and the state, some 957 s on Froehlich (measured on one CPU: 797 s at
  SHP77 with AMICI 1.2.0, 801-936 s at four conditions with 1.1.0; #67). The finite
  differences' integration to the steady state is planned at 4.2 times a plain time
  course's seconds, from a pilot of libRoadRunner at Froehlich's 50 sampled conditions
  (11.6 s on average); a finite-difference time course stays at 3 times. libRoadRunner's
  load grows with the model (45 s on Froehlich).

### What the suite spans (DESIGN §3.2, sensitivities)

| axis | members |
|---|---|
| size | 4 to 133 species; N_p 6 to 69; N x N_p 40 to 2277 |
| conditions | 1 to 36 simulation conditions; 48 to 1755 measurements |
| pre-equilibration, sensitivities carried from a steady state | 7 |
| events | 9 |
| the clock read by an assignment rule (a time-dependent input, `piecewise` rates) | 4, 6; 9's events trigger on time |
| compartments of unequal size | 2, 5, 9 |
| initial values set per condition (directly or through initial assignments) | 1, 8, 9, 10 |
| log-transformed observables | 8, 10 |
| observable and noise parameters (scalings, offsets, a noise model of the state) | 4, 5, 8, 9, 10 |

### Membership decisions

- **Seed:** six problems of the PEtab benchmark collection. Kept: Armistead, Boehm, Sneyd,
  Raia, each at its PEtab nominal parameters and every condition. Replaced: Perelson 1996
  (N_p = 2, a nominal 210 log-likelihood units from the optimum) and Crauste 2017 (AMICI's
  own test excludes its gradient for numerical failures; Bruno 2016, an alternative for its
  place, has per-condition estimated initial values BNGsim's sensitivity path cannot
  route). Boehm stays below the 10-parameter floor (D4).
- **Top-ups** by the criterion of proposal §2.2: at least 10 estimated parameters, N_p <= 200,
  validated by AMICI v1.1.0's CI at the pinned commit, the largest N x N_p: Giordano, Zheng,
  Bachmann, Isensee, Smith, Lucarelli.
- **Isensee 2018 replaced by Fujita 2010** (D4: record the refusal once, then replace). BNGsim
  does not reach a steady state in Isensee's pre-equilibration: the model reads the clock, and
  BNGsim never marks such a model steady (bngsim issue #710), so its correctness job is
  UNSUPPORTED in BNGsim's words. Its spec stays (`pka_rii_phosphorylation_camp_isensee2018`,
  no suite) so the refusal is reproducible. Fujita 2010 is the first alternate BNGsim can
  pre-equilibrate (Weber 2015 reads the clock too); it has no pre-equilibration, and takes
  its place by N x N_p (4).
- **Smith 2013** is the PEtab problem's file, not `ode-sbml`'s BIOMD0000000474: the problem's
  parameter table sets 54 of the model's parameters and its conditions three species.

## nf-xml-aggregation: network-free on BNG-XML, multivalent aggregation

Network-free simulation of the BNG-XML that BNG2.pl's `writeXML()` writes from published
BNGL, on the eight multivalent-aggregation models of a seed set of thirteen published
network-free BNGL models (kept whole; the other five seed nf-xml-signaling) plus two
top-ups: the strict finite-network anchor and polymerization with turnover
(suites-stochastic.md §2.4). Every job runs one of BNGsim's
two network-free engines (`nf_reject`, `nf_exact`, two settings) against standalone NFsim
driven by BNG2.pl and, on a finite or negligibly truncated network, exact
SSA by run_network and by BNGsim. (Harness versions before 4 also ran RuleMonkey's own
driver, `rm_driver`; it was removed in 2026-12 because it was not the RuleMonkey the BNGsim
wheel embeds, DESIGN §5.5.) Members are ordered by particle count as the proposal
ranked them (at the largest dose of a scan); see the protocol notes for the one dose each
scan member runs.

| # | problem | particles in the protocol | network | protocol (one network-free run) | replicates | evidence | how it entered |
|---|---|---|---|---|---:|---|---|
| 1 | `blbr_heterogeneity_goldstein1980` | 50 antibodies (excess-ligand mode) | unbounded chains | default dose 1e-8 M, 0–10 s, 50 steps, -bscb | 1000 | `theory`: Goldstein–Wofsy Eqs. 13–14 (Fig. 5) | seed |
| 2 | `prion_nucleated_polymerization_rubenstein2007` | 600 PrPC + 3 seed trimers → ~3.7e4 PrPSc | unbounded chains; SSA on the 40-subunit truncation (41 / 483) | 0–365 days, 73 steps | 100 | `data`: Fig. 2, by SSA (shared with ssa-net 8) | top-up: polymerization with turnover |
| 3 | `tnf_tnfr1_sequential_binding_mcmillan2021` | 3,613 | **finite, 9 / 24** | 0–10,000 s, 100 steps | 1000 | `equations`: BNG2.pl vs an independent ODE; Fig. 1b Source Data printed | top-up: the strict finite anchor |
| 4 | `tlbr_solution_macken1982` | 4,500 | unbounded, acyclic | own: 0–500 s, 250 steps, -bscb | 1000 | `theory`: Eq. 11, Eq. 21, Theorem 1 | seed |
| 5 | `tlbr_yang2008` | 4,500 | unbounded | own: 0–3000 s, 300 steps | 1000 | `theory`: mean-field bond ODE | seed |
| 6 | `blbr_dembo1978` | 33,000 | unbounded chains | own: 0–3000 s, 300 steps, -bscb | 500 | `theory`: Dembo–Goldstein equilibrium | seed |
| 7 | `blbr_rings_posner1995` | 33,000 | unbounded, with rings | own: 0–3000 s, 300 steps, -bscb -utl 5 | 250 | `theory`: Posner Eqs. 14a–i | seed |
| 8 | `tlbr_steric_monine2010` | 4,515 at 7 nM (scan to ~1.3e5) | unbounded, acyclic | the record's single-dose run: 7 nM, 0–5000 s, 250 steps, -bscb | 500 | `data`: Fig. 2a | seed |
| 9 | `blbr_cooperativity_posner2004` | 2,707 at 1 nM (scan to ~1.8e5) | unbounded | default 1 nM, 0–10 s, 50 steps | 1000 | `theory`: Wofsy–Goldstein Eqs. 10, 15, 17 | seed |
| 10 | `egfr_oligomerization_mitra2019` | ~3.0e5 EGF + 900 receptors (30 nM) | unbounded, with rings | the file's 30 nM time course, 0–600 s, 60 steps, -bscb -utl 5 | 100 | `data`: Kozer 2013 | seed |

### Protocol and comparison

- **One network-free run per member.** Every engine replays the protocol, so it can hold
  only network-free `simulate` steps and `setParameter` (bench.nfactions). The action
  blocks of Goldstein, Monine and Posner 2004 are a `parameter_scan` (so is Mitra's first
  protocol), which no engine but BNG2.pl can replay. Each of those runs one dose: the
  file's default (Goldstein 1e-8 M, near the peak of Fig. 5's bell; Posner 2004 1 nM),
  the record's own single-dose alternative (Monine 7 nM, commented out in its action
  block), or the record's time course (Mitra). A scan is a series of independent runs, so
  one dose loses no engine path; the dose curve stays the record's own check.
- **Mitra 2019 runs its whole 600 s time course.** It is 2.1e6 events at a steady ~3.5e3 per
  simulated second: per trajectory `nf_exact` 63 s, `nf_reject` 37 s and
  BNG2.pl's NFsim 34 s (scaling node, 2026-11-25), so its 100 trajectories, the fewest a job
  takes, make a job of about 5.5 h.
- **NFsim flags.** `-bscb` and `-cb` are the same in NFsim 1.14.3 (one seed, one
  trajectory under either; measured on Yang 2008 and Posner 1995), and BNG2.pl passes
  `-cb` by default, so every member blocks same-complex binding in every engine, whether
  or not its file writes `-bscb`. Posner 1995 and Mitra pass `-utl 5` (RuleWorld/nfsim#52).
- **Ensemble sizes**: 1000 trajectories where one costs under about 2 s in the slowest
  engine, fewer where it costs more (measured per engine on a general node, 2026-11-24):
  Dembo 1978 and Monine 2010 about 5 s, Posner 1995 9 s; 100, the fewest a job takes, for
  Rubenstein 2007 (its whole year: `nf_exact` 18 s) and Mitra 2019. Each
  engine has up to 8 h (`nf.ENGINE_BUDGET_CAP_SECONDS`), and a job runs its engines one
  after another inside one allocation.
- **NFsim's final state is not read back.** BNG2.pl reads NFsim's species file back after
  a run with `get_final_state=>1` (its default); on Dembo 1978's chains that took BNG2.pl
  over three minutes per trajectory against NFsim's 3 s. The harness runs the protocol's
  last step with `get_final_state=>0`, since no step follows it; the trajectory is the
  same (DESIGN §5.5).
- **Rubenstein 2007** is the one member whose network is truncated: exact SSA runs on the
  network `generate_network` writes at `max_stoich` 40, the file's own. The chain-length
  tail is negligible: in a BioNetGen SSA run to 365 days no chain ever exceeded 27
  subunits, and at day 365 2e-4 of the aggregates held 20 or more. Its NF protocol is its
  SSA run over the whole year as a network-free one (the file's commented network-free
  action), output every five days.

### Membership decisions

- The seed is the network-free set's aggregation group, whole (Q11, Q13); Yang 2008 is kept beside
  its near-duplicate Macken 1982 as the rejection-method paper behind `nf_reject`.
- TNF 2021 was the network-free capability's pilot; it entered unchanged as the strict
  finite anchor; both of its pilot jobs passed, correctness and timing.
- Each member's network-free check of the exact file, not run through BNGsim, is the
  upstream work of suites-stochastic.md §3.2 items 1–3, one BNGL-Models PR per record,
  all merged; every spec pins BNGL-Models main @ e1ea38c. No PR changed one of these
  `.bngl` files.

### Evidence (BNG2.pl NFsim 1.14.3 or exact SSA, never BNGsim)

| # | BNGL-Models PR (commit) | what is asserted | result |
|---|---|---|---|
| 1 | #77 (168a072) | 18 doses x 64 seeds against Eqs. 13–14, 4.32 SE + 0.01 | worst 0.41 of the tolerance |
| 2 | — (ssa-net's check) | SSA against Fig. 2's saturated levels, < 5% of full scale | 3.91% |
| 3 | — (pilot) | BNG2.pl's dose scan against an independent SciPy ODE, 2e-6 absolute (Fig. 1b Source Data printed, RMSE 0.072 / 0.067) | 1.4e-9 |
| 4 | #85 (0c3b431) | 3 doses x 200 seeds against Eq. 11 kinetics and Eq. 21 | max \|z\| 3.76 of 5.33; Eq. 21 within 2.0% |
| 5 | #87 (d4cceef) | 200 seeds against the mean-field bond ODE; Fig. 3 caption's rejected fractions | bonds 293.13 ± 0.17 vs 293.21 |
| 6 | #76 (05f6bb4) | 3 doses x 20 seeds against the exact chain theory and Perelson–DeLisi kinetics | max \|z\| 1.66 and 2.16 |
| 7 | #78 (78d7f9a) | a measured ring identity, equilibrium and kinetics against Eqs. 14a–i, 60 seeds | max \|z\| 1.20, 1.58, 2.37 |
| 8 | #86 (936660b) | 24 fresh scans against Fig. 2a, RMS λ < 0.02 | 0.0153 ± 0.0005 |
| 9 | #75 (2cd5a16) | 120 seeds x 20 doses against Wofsy–Goldstein | max \|q − theory\| 0.0016 |
| 10 | #79 (5b8ebb1) | Kozer 2013 data, χ² < 30 | 13.90 ± 0.50 |

### Outcomes and attribution (standalone NFsim 2.0.1, BioNetGen 2.9.4; 2026-11-25)

- PASS in both settings: Goldstein 1980, Rubenstein 2007, TNF 2021, Yang 2008, Dembo 1978,
  Posner 1995, Monine 2010.
- **Macken 1982 `nf_reject`: BNGsim is wrong.** DIFF against NFsim 2.0.1 (z 13.6;
  `Obs_Agg_1R_2L` at 2 s, 0.12 against 0.46): the reaction-pick bias of the NfsimSession
  vendored in bngsim (NFsim #124; lanl/bngsim#1438). Its `nf_exact` passes. It stays: a bug to
  fix in bngsim.
- **Posner 2004 and Mitra 2019: DIFF from the seed-rounding convention only.** Their files seed
  fractional counts (Posner 2004's ligand 1806.64, Mitra's EGFR 134.87), which BNGsim and
  run_network round half up and NFsim truncates (RuleWorld/nfsim#160,
  lanl/bngsim#1954). Given the half-up-rounded seeds, NFsim 2.0.1 agrees with BNGsim in both
  settings (Posner 2004 p 0.096 and 0.24, Mitra 0.29 and 0.95). Since 2026-12-04 every engine
  is given the half-up-rounded seeds (model preparation, DESIGN §5.3 and §5.5), so that
  convention no longer enters a verdict; these results predate it.

## nf-xml-signaling: network-free on BNG-XML, signaling and gene circuits

The rest of nf-xml-aggregation's network-free seed set -- site-dynamics signaling (Creamer
2012, Dolan 2015, Chylek 2014) and the phage-lambda circuits (Arkin 1998 `_exact`, Cortes
2017 `_pergenome`) -- plus five top-ups: CaMKII `_nfsim`, the one asserted network-free
check in the corpus that runs without BNGsim, and four finite-network anchors spanning one
particle to about 1e6 (suites-stochastic.md §2.5). Jobs and references as in nf-xml-aggregation.
Members are ordered by particle count.

| # | problem | particles | network | protocol (network-free) | replicates | evidence | how it entered |
|---|---|---|---|---|---:|---|---|
| 1 | `membrane_anchored_multisite_phosphorylation_dushek2011` | 1 | **finite, 143 / 284** | 0-1000 s, 50 steps (the ssa protocol) | 2000 | `theory`: exact CTMC (shared with ssa-net 9) | top-up: finite anchor |
| 2 | `lambda_switch_cortes2017` (`_pergenome`) | 1,001 | **finite, 22 / 82** | MOI 3, 0–60 min, 120 steps (the record's Fig. S3 condition) | 1000 | `data`: Fig. S3 by NFsim and by SSA; fails at MOI 1 ‖ | seed |
| 3 | `lambda_switch_arkin1998` (`_fullcircuit_exact`) | 1,212 | not generable | MOI 6, the Fig. 6a run to the decision, 0–2100 s, 210 steps | 300 | `data`: Fig. 6a by NFsim 2.0.1; misses it from MOI 4 ‖ | seed |
| 4 | `p53_nhej_dolan2015` | 2,341 | unbounded | the first 240 min of the file's run, 24 steps | 100 | `theory`: the publication's baseline, 300 cells by NFsim; its transient-pulse claim unverified | seed |
| 5 | `early_fceri_signaling_faeder2003` | 6,828 | **finite, 354 / 3680** | 0-600 s, 60 steps (the ssa protocol) | 200 | `data`: Fig. 3 (shared with ssa-net 10) | top-up: the classic finite anchor |
| 6 | `car_cd3zeta_phosphorylation_rohrs2018` | ~2.0e4 | **finite, 65 / 192** | 0-1000 min, 100 steps (the psa protocol) | 800 | `data`: ODE vs the publication (shared with psa-net 6) | top-up: functional rate laws, a fractional seed (rounded for every engine) |
| 7 | `camkii_holoenzyme_activation_michalski2012_nfsim` | 2,509 holoenzymes | not generable (44,368 configurations) | own: 0-6 s, 60 steps | 1000 | `theory` + `data`: BNG2.pl NFsim, cell [17] | top-up: the clean NF check |
| 8 | `tcr_signaling_chylek2014` | ~8,400 at Fx = 0.0025 (67,042 at the file's 0.02) | unbounded | two-phase, the file's own, at Fx = 0.0025 (on-rates rescaled) | 100 | `data`: Fig. S6 by NFsim | seed |
| 9 | `erbb_receptor_signaling_creamer2012` | ~4,800 at f = 0.001 (~9.6e4 at the file's 0.02) | unbounded | two-phase, the file's own, at f = 0.001 | 100 | `data`: Fig. 4 by NFsim, on the fixed file ‡ | seed |
| 10 | `tcr_signaling_bistability_lipniacki2008` | 925,633 | **finite, 37 / 97** | 0-600 s, 60 steps (the ssa action's first 10 min) | 100 | `data`: Fig. 7B by ODE (shared with ode-net 2) | top-up: the high-particle finite anchor |

- ‖ **Arkin 1998 `_exact` stays** (decided 2026-11-25). Under stock NFsim 1.14.3 it had no
  admissible check: that NFsim fires a symmetric functional-rate rule at half the exact rate
  (the defect bngsim fixed as lanl/bngsim#195; reproducer 500.2 ± 2.0 against 1000.2), the
  file's dimer dilution rules have that shape, and BNG2.pl aborted the file's NFsim run after
  it completed (NFsim notes the `~PLUS` states on stderr). NFsim 2.0.1 fixes the defect and
  BNG2.pl no longer aborts, and the record's Fig. 6a check was redone with it, without BNGsim
  (BNGL-Models#88, pinned; the file is unchanged): the engine is admissible and the file misses
  Fig. 6a from MOI 4 up (z +4.4 to +7.3), asserted as the finding. Its protocol is now the
  record's whole Fig. 6a run to the decision (2100 s): on bngsim 0.18.0 a trajectory costs
  3–5 s in every engine (BNGsim's `nf_reject` took 140 s on bngsim 0.17). Cortes 2017
  `_pergenome` is admitted with its Fig. S3 miss at MOI 1 recorded: its engine check (NFsim
  against exact SSA on its finite network, without BNGsim) passes.
- ‡ **Creamer 2012's file had a scaling bug**, fixed in BNGL-Models#80 and pinned: ten
  association constants were not divided by f, so below f = 1 they ran 1/f times too slow
  (the pre-fix file fails Fig. 4 at z 25.3). Results from before the re-pin compare the
  engines on the pre-fix rules.
- **Dolan 2015's file is pinned at BNGL-Models#90** (dc5c8a0): its action now carries
  `seed=>2015`, the seed its reference/ was run at, so a plain BNG2.pl run reproduces
  reference/; the model block is unchanged. The suite's protocol names no seed: every engine
  draws its own, as for every member.

### Protocol and comparison

- **Finite anchors** (1, 2, 5, 6, 10) add exact SSA on the generated network (run_network and
  BNGsim) as references; their nf protocol is the ssa or psa one where the file sits in those
  suites, except Lipniacki's, the first 10 min of its 3 h: a network-free trajectory of its
  925,633 particles over 10 min costs an engine 31–70 s, so the whole 3 h would cost 10–20
  min a trajectory.
- **Windows and subvolumes still cut for cost**, the same for every engine: a network-free job
  runs its engines one after another inside one allocation (10 h), at least 100 trajectories
  each, so these do not fit at the record's own horizon or subvolume: Dolan (240 of 2400 min;
  210–270 s per whole run in each engine, bngsim 0.18.0 and NFsim 2.0.1), Lipniacki (10 of 180 min), Chylek (Fx 0.02 → 0.0025, its two set on-rates
  scaled by 0.02/Fx, as the record's own reduced check does) and Creamer (f 0.02 → 0.001;
  BNG2.pl's NFsim 5–6 min a trajectory at the file's f). Each would fit with its engines as
  parts of their own, as the ssa and psa jobs have (an open item).
- **Two-phase members (8, 9)** replay the file's own `setParameter` between the runs. BNGsim's
  `RuleMonkeySession` refuses `set_param` on a live session ("Cannot set_param during active
  session"), a documented BNGsim limitation their `nf_exact` jobs record. `NfsimSession`
  applies a live change to the rates.
- **Non-integer seed counts.** BNGsim and run_network round a fractional seed count half up;
  NFsim through 2.0.1 truncated it (RuleWorld/nfsim#160, lanl/bngsim#1954), while 2.0.2
  and 2.0.3 round half up; libRoadRunner reads it as written. So every one is rounded half up
  first, for every engine, by BNG2.pl's own `setConcentration` before the protocol
  (DESIGN §5.5; decided 2026-12-04), and the record lists each species rounded: Rohrs
  2018's LCK 19.703 -> 20, CaMKII's, Chylek's and Creamer's seeds here, and in the
  aggregation suite TNF 2021's, Monine 2010's, Posner 2004's and Mitra 2019's.

### Outcomes and attribution (standalone NFsim 2.0.1, BioNetGen 2.9.4; 2026-11-25)

- PASS in both settings: Dushek 2011, Cortes 2017, Faeder 2003, CaMKII 2012, Lipniacki 2008,
  Arkin 1998 (NFsim 2.0.1 runs it through BNG2.pl), Dolan 2015 (NFsim
  2.0.1 keeps the `$Sink` clamp that 1.14.3 ignored), and the `nf_reject` settings of Chylek
  2014 and Creamer 2012. Creamer's earlier early-transient "lag" against NFsim 1.14.3 was that
  NFsim not enforcing the `+`/`.` molecularity of its rules (fixed in NFsim 2.0.0); BNGsim was
  right.
- **Rohrs 2018: DIFF against NFsim from the seed convention only** (LCK 19.703 was 20
  molecules in BNGsim and run_network, 19 in NFsim; every engine now gets 20).
  run_network, given BNG2.pl's edgepop replies, runs and agrees with BNGsim (p 0.26 and
  0.87), so BioNetGen's own two engines disagreed on this file.
- **Chylek 2014 and Creamer 2012 `nf_exact`**: BNGsim's `RuleMonkeySession` refuses the
  protocol's mid-run `set_param` (above): a BNGsim limitation, recorded, never worked around.
- Arkin 1998 `_exact`: the file itself misses Fig. 6a from MOI 4 under NFsim 2.0.1 without
  BNGsim (its BNGL-Models branch records it); the engines agree on it.

## Parameter sharding: BNGsim's `compute_all_sensitivities`

A BNGsim-only scaling study, not a cross-engine suite. Six `sens-net` members have a
single measured phase from the network's initial state, which is the only protocol
`compute_all_sensitivities` can run: `nfkb_reduced_onoff_jaruszewiczblonska2023`,
`igf1r_ligand_binding_erickson2019`,
`multisite_egfr_phosphorylation_salazarcavazos2020`,
`shp2_regulation_and_function_barua2007`, `cell_cycle_oscillator_lang2024` and
`combinatorial_egfr_signaling_blinov2006`. The four multi-phase members are
excluded: the call has no parameter-set/species-reset protocol and does not carry
sensitivities across a phase boundary.

For each member, at its `sens` settings (`auto`, plus `fitted` where that is a
separate selection), the study compares:

- the **serial** coupled solve (`Simulator(sensitivity_params=...)`), the
  correctness oracle and serial timing baseline;
- the **base** plain solve, the floor every shard repeats;
- every distinct **shard** configuration for requested worker counts 1–6:
  `chunk_size = ceil(N_p/requested)`, `n_chunks = ceil(N_p/chunk_size)`, and
  `n_workers = n_chunks`. Duplicate configurations are measured once and keep
  every requested count as an alias.

Correctness is the suite's own semi-scaled sensitivity column verdict
(`bench.sensitivity`) between each stitched tensor and the serial tensor, plus the
state trajectory. A shard configuration that does not reproduce the serial tensor
is a DIFF and is not timed. Timing records wall time (`perf_counter`) and process
CPU time (`process_time`, which includes every shard thread) over the same
interleaved rounds, with the first solve of each configuration apart. It runs on a
whole node (`Job.whole_node`): the runner does not pin it to one CPU and no other
job runs beside it. The worker grid is fixed at 1–6, never `os.cpu_count()`, so two
machines measure the same configurations. Reports give `serial_coupled_s`,
`base_solve_s`, their difference (`band_s`), every shard's wall/CPU time, the best
wall configuration, and the speedup against the coupled serial solve.


## fit-net: parameter fitting (application layer)

The application suite of DESIGN §3.5, not a core suite: ten curated
BNGL-Models `pybnf-jobs/` at positions 1–10. Each member is a whole pinned job
(model, conf and data), with a fixed-point table of the published parameter
point plus 20 seeded draws. Four jobs per member: fixed-point correctness
(objective agreement between PyBioNetFit's bngsim and legacy BioNetGen
backends), fixed-point timing (paired cost per objective evaluation), and one
end-to-end fit per backend at the committed budget. See `docs/fitting.md` for
the members, the protocol, the PyBioNetFit interpreter and the validation
status.
