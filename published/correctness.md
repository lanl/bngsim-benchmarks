# Correctness, model by model

How an answer is judged: a test runs one model with BNGsim and with every other simulator that can run it, and compares the answers. A simulator's answer is correct when it agrees with the others. When one simulator disagrees with two that agree, the one that disagrees is wrong. When BNGsim and one other simulator disagree and no third simulator settles it, the test counts against BNGsim, unless a review traced the disagreement to the other simulator ([attributions.yaml](attributions.yaml)).

In the tables, ✓ means correct; a word says what went wrong otherwise; – means the simulator does not apply to the model. A simulator run in several modes on one test (AMICI's Newton solver, for example) is counted once, by its default mode. Every failure of another simulator is listed, with its report to the simulator's developers, in [reference-failures.md](reference-failures.md).

We checked BNGsim's answers in 185 tests of 130 models in 13 suites. Each test runs one model with BNGsim and with every reference simulator that can run it. Speed is compared only on answers that passed this check, except where a timing table says a time could not be checked.

- BNGsim was correct in 185 of 185 tests. In 138 of these tests, every reference simulator agreed with BNGsim. In 44, a reference simulator failed (it crashed, timed out or was contradicted by two other simulators), and the others agreed with BNGsim. In 3, a review traced every disagreement to a reference simulator or to a difference in conventions ([attributions.yaml](attributions.yaml)).
- BNGsim was never wrong. A result counts as wrong if a disagreement stands or if BNGsim fails or runs out of time.
- BNGsim declined no tests. BNGsim declines a model or protocol that it does not support, and it says why.

The table below gives the results of every simulator in the same tests. A simulator is counted once in each test, whichever of its modes ran.

| simulator | version | tests | correct | wrong answer | did not converge | crash | too slow | unsupported |
|---|---|--:|--:|--:|--:|--:|--:|--:|
| **BNGsim** | 0.22.0 | 185 | 185 | 0 | 0 | 0 | 0 | 0 |
| BioNetGen 2 (run_network) | 2.9.7 | 110 | 110 | 0 | 0 | 0 | 0 | 0 |
| libRoadRunner | 2.12.0 | 100 | 88 | 10 | 2 | 0 | 0 | 0 |
| COPASI | 4.49.313 | 98 | 77 | 6 | 8 | 2 | 5 | 0 |
| AMICI | 1.3.0 | 95 | 88 | 2 | 1 | 0 | 4 | 0 |
| BioNetGen 2 (NFsim) | 2.0.3 | 40 | 40 | 0 | 0 | 0 | 0 | 0 |
| BioNetGen 3 | 3.0.0a1 | 19 | 17 | 0 | 1 | 1 | 0 | 0 |
| Catalyst.jl | 17.2.1 | 40 | 30 | 1 | 0 | 8 | 1 | 0 |
| PyBioNetFit + BioNetGen 2 | 2.9.7 | 10 | 10 | 0 | 0 | 0 | 0 | 0 |

A simulator is run only in the tests to which it applies; for example, an SBML simulator is not run on a BioNetGen XML file. Each reference simulator's answer is compared with BNGsim's. Correct means that the two agreed and the test's answer stands: every simulator that gave an answer agreed, or the one that disagreed was outvoted by two that agreed. Wrong answer means that the simulator was the one outvoted, that a review traced a disagreement to it, that it returned no value for a compared species or time, or that its steady state failed our direct check of the model's rates of change. Did not converge means the solver ran and reported that it could not reach a result; crash means it died or raised an unexpected error; too slow means it returned nothing within its time budget. Unsupported means that the simulator, or our code for running it, cannot run the model or protocol faithfully. Each failure of a reference simulator is listed, with its report to the simulator's developers, in [reference-failures.md](reference-failures.md).

## Suites

### fit-net

This suite tests parameter fitting with PyBioNetFit (PyBNF), with BNGsim or BioNetGen simulating the model, on curated fitting problems from BNGL-Models. 10 models, 10 tests. BNGsim was correct in 10 of 10. Full record: [bngsim-0.22.0-264b78b85774](fit-net/bngsim-0.22.0-264b78b85774/README.md).

| model | BNGsim | PyBioNetFit + BioNetGen 2 |
|---|:-:|:-:|
| [Erickson 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Erickson-2019/igf1r/igf1r.bngl) | ✓ | ✓ |
| [Jaruszewicz-Blonska 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Jaruszewicz-Blonska-2023/reduced_onoff/reduced_onoff.bngl) | ✓ | ✓ |
| [Kirsch 2020 (binding)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/p38atf2_binding/p38atf2_binding.bngl) | ✓ | ✓ |
| [Kirsch 2020 (phosphorylation)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/ppatf2_phospho/ppatf2_phospho.bngl) | ✓ | ✓ |
| [Lin 2021](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Lin-2021/nyc_multiphase/nyc_multiphase.bngl) | ✓ | ✓ |
| [Salazar-Cavazos 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Salazar-Cavazos-2019/egfr_simpull/egfr_simpull.bngl) | ✓ | ✓ |
| [Zhang 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Zhang-2023/tumor_growth/tumor_growth.bngl) | ✓ | ✓ |
| [Rukhlenko 2022 (TrkA)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trka/cstar_trka.bngl) | ✓ | ✓ |
| [Rukhlenko 2022 (TrkB)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trkb/cstar_trkb.bngl) | ✓ | ✓ |
| [Rukhlenko 2022 (SKMEL-133)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_skmel133/cstar_skmel133.bngl) | ✓ | ✓ |

The best objective value each whole fit found, with the same number of iterations (lower is better).

| model | PyBioNetFit with BNGsim | PyBioNetFit with BioNetGen |
|---|--:|--:|
| Erickson 2019 | 5.69274 | 5.69274 |
| Jaruszewicz-Blonska 2023 | 0.381339 | 0.381321 |
| Kirsch 2020 (binding) | 17.1718 | 14.2364 |
| Kirsch 2020 (phosphorylation) | 0.0121369 | 0.0121369 |
| Lin 2021 | 1020.47 | 1098.16 |
| Salazar-Cavazos 2019 | 360.472 | 360.472 |
| Zhang 2023 | 1.86279 | 1.86279 |
| Rukhlenko 2022 (TrkA) | 2.14670 | 2.14739 |
| Rukhlenko 2022 (TrkB) | 21.9420 | 21.9420 |
| Rukhlenko 2022 (SKMEL-133) | 1678.15 | 1678.15 |

### ode-net

This suite tests simulation with ordinary differential equations (ODEs) of reaction networks (.net files) that BioNetGen generates from published BNGL models. 10 models, 10 tests. BNGsim was correct in 10 of 10. Full record: [bngsim-0.22.0-264b78b85774](ode-net/bngsim-0.22.0-264b78b85774/README.md).

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI | BioNetGen 3 | Catalyst.jl |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| [Lang 2024](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/cell_cycle_oscillator_lang2024/cell_cycle_oscillator_lang2024.bngl) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Kocieniewski 2013](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mek_isoform_erk_feedback_miller2026/mek_isoform_erk_feedback_miller2026_kocieniewski2013.bngl) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Zhang 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/endothelial_vegfr2_and_cd47_signaling_zhang2023/endothelial_vegfr2_and_cd47_signaling_zhang2023.bngl) | ✓ | ✓ | ✓ | ✓ | too slow | ✓ | crash |
| [Fröhlich 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_adaptive_resistance_frohlich2023/mapk_adaptive_resistance_frohlich2023_preeq.bngl) | ✓ | ✓ | ✓ | ✓ | too slow | crash | crash |
| [Imoto 2026](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/ksr1_raf_mek_inhibitor_response_imoto2026/ksr1_raf_mek_inhibitor_response_imoto2026.bngl) | ✓ | ✓ | ✓ | too slow | too slow | did not converge | crash |

### ode-sbml

This suite tests ODE simulation of published SBML models, read as they are. 10 models, 10 tests. BNGsim was correct in 10 of 10. Full record: [bngsim-0.22.0-264b78b85774](ode-sbml/bngsim-0.22.0-264b78b85774/README.md).

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI | BioNetGen 3 | Catalyst.jl |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| [Yuraszeck 2010](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000542/BIOMD0000000542_url.xml) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Pappalardo 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000666/BIOMD0000000666_url.xml) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Krohn 2011](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000618/BIOMD0000000618_url.xml) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Hat 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000943/Hat2016.xml) | ✓ | – | ✓ | ✓ | ✓ | – | crash |
| [Iwamoto 2011](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000939/Iwamoto2010.xml) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Gianì 2019](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000883/Giani2019.xml) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Sass 2009](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000575/BIOMD0000000575_url.xml) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Nishio 2008](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000571/BIOMD0000000571_url.xml) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | wrong answer |
| [Verma 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000834/Verma2016.xml) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Ouzounoglou 2014](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000559/BIOMD0000000559_url.xml) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

### ssa-sbml

This suite tests exact stochastic simulation (Gillespie's algorithm) of published SBML models, with amounts taken as molecule counts. 10 models, 10 tests. BNGsim was correct in 10 of 10. Full record: [bngsim-0.22.0-264b78b85774](ssa-sbml/bngsim-0.22.0-264b78b85774/README.md).

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | Catalyst.jl |
|---|:-:|:-:|:-:|:-:|:-:|
| [Evans 2008](https://raw.githubusercontent.com/sbmlteam/sbml-test-suite/473e119dd57226c3a7a729d598f9007f06f781c3/cases/stochastic/00035/00035-sbml-l3v2.xml) | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Proctor 2012](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000462/BIOMD0000000462_url.xml) | ✓ | – | ✓ | ✓ | ✓ |
| [Elowitz 2000](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000012/BIOMD0000000012_url.xml) | ✓ | – | ✓ | ✓ | crash |
| [Proctor 2017](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000862/Proctor2017_model0.xml) | ✓ | – | wrong answer | ✓ | ✓ |
| [Vilar 2002](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000035/BIOMD0000000035_url.xml) | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Passos 2010](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000287/BIOMD0000000287_url.xml) | ✓ | – | ✓ | ✓ | crash |
| [Besozzi 2012](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000478/BIOMD0000000478_url.xml) | ✓ | – | ✓ | ✓ | ✓ |
| [Proctor 2007 (proteasome)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000105/BIOMD0000000105_url.xml) | ✓ | – | ✓ | ✓ | ✓ |
| [Proctor 2007 (telomere)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000087/BIOMD0000000087_url.xml) | ✓ | – | wrong answer | wrong answer | crash |
| [Proctor 2010](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000293/BIOMD0000000293_url.xml) | ✓ | – | ✓ | ✓ | crash |

### ss-net

This suite tests steady-state calculation for reaction networks (.net files) that BioNetGen generates from published BNGL models. Each model has two tests of the same BNGsim calculation. The amici-direct test adds AMICI's two Newton-solver modes to the reference simulators of the other test. 10 models, 20 tests (10 amici-direct, 10 integration). BNGsim was correct in 20 of 20. Full record: [bngsim-0.22.0-264b78b85774](ss-net/bngsim-0.22.0-264b78b85774/README.md).

| model | setting | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI |
|---|---|:-:|:-:|:-:|:-:|:-:|
| [Gardner 2000](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/genetic_switch_gardner2000/genetic_switch_gardner2000.bngl) | amici-direct | ✓ | ✓ | wrong answer | wrong answer | ✓ |
|  | integration | ✓ | ✓ | wrong answer | wrong answer | ✓ |
| [Dreisigmeyer 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/lac_operon_dreisigmeyer2008/lac_operon_dreisigmeyer2008.bngl) | amici-direct | ✓ | ✓ | ✓ | ✓ | ✓ |
|  | integration | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Hlavacek 2001](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/kinetic_proofreading_hlavacek2001/kinetic_proofreading_hlavacek2001.bngl) | amici-direct | ✓ | ✓ | ✓ | ✓ | ✓ |
|  | integration | ✓ | ✓ | ✓ | ✓ | ✓ |
| [McMillan 2021](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tnf_tnfr1_sequential_binding_mcmillan2021/tnf_tnfr1_sequential_binding_mcmillan2021.bngl) | amici-direct | ✓ | ✓ | ✓ | ✓ | ✓ |
|  | integration | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl) | amici-direct | ✓ | ✓ | wrong answer | did not converge | ✓ |
|  | integration | ✓ | ✓ | wrong answer | did not converge | ✓ |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl) | amici-direct | ✓ | ✓ | ✓ | did not converge | ✓ |
|  | integration | ✓ | ✓ | ✓ | did not converge | ✓ |
| [Michalski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/camkii_holoenzyme_activation_michalski2012/camkii_holoenzyme_activation_michalski2012_pp1.bngl) | amici-direct | ✓ | ✓ | wrong answer | ✓ | ✓ |
|  | integration | ✓ | ✓ | wrong answer | ✓ | ✓ |
| [Dushek 2011](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/membrane_anchored_multisite_phosphorylation_dushek2011/membrane_anchored_multisite_phosphorylation_dushek2011.bngl) | amici-direct | ✓ | ✓ | wrong answer | did not converge | ✓ |
|  | integration | ✓ | ✓ | wrong answer | did not converge | ✓ |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | amici-direct | ✓ | ✓ | ✓ | ✓ | wrong answer |
|  | integration | ✓ | ✓ | ✓ | ✓ | wrong answer |
| [Barua 2013](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/beta_catenin_destruction_complex_barua2013/beta_catenin_destruction_complex_barua2013.bngl) | amici-direct | ✓ | ✓ | did not converge | did not converge | ✓ |
|  | integration | ✓ | ✓ | did not converge | did not converge | ✓ |

### ss-sbml

This suite tests steady-state calculation for published SBML models, read as they are. Each model has two tests of the same BNGsim calculation. The amici-direct test adds AMICI's two Newton-solver modes to the reference simulators of the other test. 10 models, 20 tests (10 amici-direct, 10 integration). BNGsim was correct in 20 of 20. Full record: [bngsim-0.22.0-264b78b85774](ss-sbml/bngsim-0.22.0-264b78b85774/README.md).

| model | setting | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI |
|---|---|:-:|:-:|:-:|:-:|:-:|
| [Baker 2013](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000550/BIOMD0000000550_url.xml) | amici-direct | ✓ | ✓ | ✓ | ✓ | ✓ |
|  | integration | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Tyson 2003 (negative feedback)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000309/BIOMD0000000309_url.xml) | amici-direct | ✓ | ✓ | ✓ | ✓ | ✓ |
|  | integration | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Tyson 2003 (activation)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000311/BIOMD0000000311_url.xml) | amici-direct | ✓ | ✓ | ✓ | ✓ | ✓ |
|  | integration | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Tyson 2003 (inhibition)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000310/BIOMD0000000310_url.xml) | amici-direct | ✓ | ✓ | ✓ | ✓ | ✓ |
|  | integration | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Markevich 2004 (ordered)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000027/BIOMD0000000027_url.xml) | amici-direct | ✓ | ✓ | ✓ | ✓ | ✓ |
|  | integration | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Markevich 2004 (two kinases)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000031/BIOMD0000000031_url.xml) | amici-direct | ✓ | ✓ | ✓ | ✓ | ✓ |
|  | integration | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Chickarmane 2006](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000204/BIOMD0000000204_url.xml) | amici-direct | ✓ | ✓ | ✓ | ✓ | ✓ |
|  | integration | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Markevich 2004 (random)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000028/BIOMD0000000028_url.xml) | amici-direct | ✓ | ✓ | ✓ | ✓ | ✓ |
|  | integration | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Blasi 2016](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Blasi_CellSystems2016/model_Blasi_CellSystems2016.xml) | amici-direct | ✓ | ✓ | ✓ | ✓ | ✓ |
|  | integration | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Ralser 2007](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000247/BIOMD0000000247_url.xml) | amici-direct | ✓ | ✓ | ✓ | ✓ | ✓ |
|  | integration | ✓ | ✓ | ✓ | ✓ | ✓ |

### ssa-net

This suite tests exact stochastic simulation (Gillespie's algorithm) of reaction networks (.net files) that BioNetGen generates from published BNGL models. 10 models, 10 tests. BNGsim was correct in 10 of 10. Full record: [bngsim-0.22.0-264b78b85774](ssa-net/bngsim-0.22.0-264b78b85774/README.md).

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | Catalyst.jl |
|---|:-:|:-:|:-:|:-:|:-:|
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl) | ✓ | ✓ | ✓ | ✓ | ✓ |
| [McKane 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/demographic_noise_predator_prey_cycles_mckane2005/demographic_noise_predator_prey_cycles_mckane2005.bngl) | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Shahrezaei 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/three_stage_stochastic_gene_expression_shahrezaei2008/three_stage_stochastic_gene_expression_shahrezaei2008.bngl) | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Hlavacek 2001](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/kinetic_proofreading_hlavacek2001/kinetic_proofreading_hlavacek2001.bngl) | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl) | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Munsky 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/two_state_gene_expression_noise_munsky2012/two_state_gene_expression_noise_munsky2012.bngl) | ✓ | ✓ | ✓ | ✓ | too slow |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl) | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007.bngl) | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Dushek 2011](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/membrane_anchored_multisite_phosphorylation_dushek2011/membrane_anchored_multisite_phosphorylation_dushek2011.bngl) | ✓ | ✓ | ✓ | ✓ | ✓ |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl) | ✓ | ✓ | ✓ | ✓ | ✓ |

### psa-net

This suite tests partial scaling (PSA), an approximate stochastic method, on reaction networks (.net files) that BioNetGen generates from published BNGL models. 10 models, 10 tests. BNGsim was correct in 10 of 10. Full record: [bngsim-0.22.0-264b78b85774](psa-net/bngsim-0.22.0-264b78b85774/README.md).

| model | BNGsim | BioNetGen 2 (run_network) |
|---|:-:|:-:|
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl) | ✓ | ✓ |
| [Samoilov 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_induced_bistable_futile_cycle_samoilov2005/noise_induced_bistable_futile_cycle_samoilov2005_unordered_pair.bngl) | ✓ | ✓ |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl) | ✓ | ✓ |
| [Kochanczyk 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_relaxation_oscillations_kochanczyk2017/mapk_relaxation_oscillations_kochanczyk2017.bngl) | ✓ | ✓ |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl) | ✓ | ✓ |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl) | ✓ | ✓ |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl) | ✓ | ✓ |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007_benchmark.bngl) | ✓ | ✓ |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl) | ✓ | ✓ |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl) | ✓ | ✓ |

### sens-net

This suite tests forward sensitivity analysis of reaction networks (.net files) that BioNetGen generates from published BNGL models. This method computes the derivatives of a model's solution with respect to its parameters by solving extra equations along with the model. Sensitivities are computed for every independent parameter (auto) and, where the original study fitted fewer than 10 parameters, separately for those (fitted). 10 models, 15 tests (10 auto, 5 fitted). BNGsim was correct in 15 of 15. Full record: [bngsim-0.22.0-264b78b85774](sens-net/bngsim-0.22.0-264b78b85774/README.md).

| model | setting | BNGsim | BioNetGen 2 (run_network) | COPASI | AMICI |
|---|---|:-:|:-:|:-:|:-:|
| [Jaruszewicz-Blonska 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Jaruszewicz-Blonska-2023/reduced_onoff/reduced_onoff.bngl) | auto | ✓ | ✓ | wrong answer | ✓ |
| [Erickson 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/igf1r_ligand_binding_erickson2019/igf1r_ligand_binding_erickson2019.bngl) | auto | ✓ | ✓ | crash | ✓ |
|  | fitted | ✓ | ✓ | wrong answer | ✓ |
| [Kirsch 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/p38atf2_binding/p38atf2_binding.bngl) | auto | ✓ | ✓ | – | ✓ |
|  | fitted | ✓ | ✓ | – | ✓ |
| [Salazar-Cavazos 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/multisite_egfr_phosphorylation_salazarcavazos2020/multisite_egfr_phosphorylation_salazarcavazos2020.bngl) | auto | ✓ | ✓ | too slow | ✓ |
|  | fitted | ✓ | ✓ | wrong answer | ✓ |
| [Rukhlenko 2022 (SKMEL-133)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_skmel133_bmra_exact/cstar_skmel133_bmra_exact.bngl) | auto | ✓ | ✓ | – | ✓ |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | auto | ✓ | ✓ | too slow | ✓ |
| [Rukhlenko 2022 (TrkA)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trka/cstar_trka.bngl) | auto | ✓ | ✓ | – | ✓ |
|  | fitted | ✓ | ✓ | – | ✓ |
| [Rukhlenko 2022 (TrkB)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trkb/cstar_trkb.bngl) | auto | ✓ | ✓ | – | ✓ |
|  | fitted | ✓ | ✓ | – | ✓ |
| [Lang 2024](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/cell_cycle_oscillator_lang2024/cell_cycle_oscillator_lang2024_fitted.bngl) | auto | ✓ | ✓ | too slow | did not converge |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl) | auto | ✓ | ✓ | too slow | ✓ |

### ode-antimony

This suite tests ODE simulation of Antimony files converted from ode-net and ode-sbml models. Each model has two tests: BNGsim on the Antimony file against BNGsim on the original file (self-consistency), and BNGsim against the reference simulators (with references). 10 models, 20 tests (10 self-consistency, 10 with references). BNGsim was correct in 20 of 20. Full record: [bngsim-0.22.0-264b78b85774](ode-antimony/bngsim-0.22.0-264b78b85774/README.md).

| model | BNGsim | libRoadRunner | COPASI | AMICI |
|---|:-:|:-:|:-:|:-:|
| [Lang 2024](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/cell_cycle_oscillator_lang2024/cell_cycle_oscillator_lang2024.bngl) | ✓ | ✓ | ✓ | ✓ |
| [Pappalardo 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000666/BIOMD0000000666_url.xml) | ✓ | ✓ | crash | ✓ |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl) | ✓ | ✓ | ✓ | ✓ |
| [Hat 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000943/Hat2016.xml) | ✓ | ✓ | ✓ | ✓ |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | ✓ | ✓ | ✓ | ✓ |
| [Gianì 2019](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000883/Giani2019.xml) | ✓ | ✓ | ✓ | ✓ |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl) | ✓ | ✓ | ✓ | ✓ |
| [Nishio 2008](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000571/BIOMD0000000571_url.xml) | ✓ | ✓ | ✓ | ✓ |
| [Fröhlich 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_adaptive_resistance_frohlich2023/mapk_adaptive_resistance_frohlich2023_preeq.bngl) | ✓ | ✓ | ✓ | too slow |
| [Ouzounoglou 2014](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000559/BIOMD0000000559_url.xml) | ✓ | ✓ | ✓ | ✓ |

### sens-sbml

This suite tests forward sensitivity analysis of SBML models from the PEtab benchmark collection. 10 models, 10 tests. BNGsim was correct in 10 of 10. Full record: [bngsim-0.22.0-264b78b85774](sens-sbml/bngsim-0.22.0-264b78b85774/README.md).

| model | BNGsim | libRoadRunner | AMICI |
|---|:-:|:-:|:-:|
| [Armistead 2024](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Armistead_CellDeathDis2024/model_Armistead_CellDeathDis2024.xml) | ✓ | ✓ | ✓ |
| [Boehm 2014](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Boehm_JProteomeRes2014/model_Boehm_JProteomeRes2014.xml) | ✓ | ✓ | ✓ |
| [Sneyd 2002](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Sneyd_PNAS2002/model_Sneyd_PNAS2002.xml) | ✓ | ✓ | ✓ |
| [Fujita 2010](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Fujita_SciSignal2010/model_Fujita_SciSignal2010.xml) | ✓ | ✓ | ✓ |
| [Raia 2011](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Raia_CancerResearch2011/model_Raia_CancerResearch2011.xml) | ✓ | ✓ | ✓ |
| [Giordano 2020](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Giordano_Nature2020/model_Giordano_Nature2020.xml) | ✓ | ✓ | ✓ |
| [Zheng 2012](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Zheng_PNAS2012/model_Zheng_PNAS2012.xml) | ✓ | ✓ | ✓ |
| [Bachmann 2011](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Bachmann_MSB2011/model_Bachmann_MSB2011.xml) | ✓ | ✓ | ✓ |
| [Smith 2013](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Smith_BMCSystBiol2013/model_Smith_BMCSystBiol2013.xml) | ✓ | ✓ | ✓ |
| [Lucarelli 2018](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Lucarelli_CellSystems2018/model_Lucarelli_CellSystems2018.xml) | ✓ | ✓ | ✓ |

### nf-xml-aggregation

This suite tests network-free simulation of multivalent aggregation models, read from the BioNetGen XML files generated from published BNGL models. Network-free simulation applies the rules of a model directly, without generating its reaction network. Each model is tested with both of BNGsim's network-free methods: nf_reject, which uses the NFsim code built into BNGsim, and nf_exact, which uses the built-in RuleMonkey code. 10 models, 20 tests (10 nf_exact, 10 nf_reject). BNGsim was correct in 20 of 20. Full record: [bngsim-0.22.0-264b78b85774](nf-xml-aggregation/bngsim-0.22.0-264b78b85774/README.md).

| model | setting | BNGsim | BioNetGen 2 (run_network) | BioNetGen 2 (NFsim) |
|---|---|:-:|:-:|:-:|
| [Goldstein 1980](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_heterogeneity_goldstein1980/blbr_heterogeneity_goldstein1980.bngl) | nf_exact | ✓ | – | ✓ |
|  | nf_reject | ✓ | – | ✓ |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007.bngl) | nf_exact | ✓ | ✓ | ✓ |
|  | nf_reject | ✓ | ✓ | ✓ |
| [McMillan 2021](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tnf_tnfr1_sequential_binding_mcmillan2021/tnf_tnfr1_sequential_binding_mcmillan2021.bngl) | nf_exact | ✓ | ✓ | ✓ |
|  | nf_reject | ✓ | ✓ | ✓ |
| [Macken 1982](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_solution_macken1982/tlbr_solution_macken1982.bngl) | nf_exact | ✓ | – | ✓ |
|  | nf_reject | ✓ | – | ✓ |
| [Yang 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_yang2008/tlbr_yang2008.bngl) | nf_exact | ✓ | – | ✓ |
|  | nf_reject | ✓ | – | ✓ |
| [Dembo 1978](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_dembo1978/blbr_dembo1978.bngl) | nf_exact | ✓ | – | ✓ |
|  | nf_reject | ✓ | – | ✓ |
| [Posner 1995](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_rings_posner1995/blbr_rings_posner1995.bngl) | nf_exact | ✓ | – | ✓ |
|  | nf_reject | ✓ | – | ✓ |
| [Monine 2010](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_steric_monine2010/tlbr_steric_monine2010.bngl) | nf_exact | ✓ | – | ✓ |
|  | nf_reject | ✓ | – | ✓ |
| [Posner 2004](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_cooperativity_posner2004/blbr_cooperativity_posner2004.bngl) | nf_exact | ✓ | – | ✓ |
|  | nf_reject | ✓ | – | ✓ |
| [Mitra 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/egfr_oligomerization_mitra2019/egfr_oligomerization_mitra2019.bngl) | nf_exact | ✓ | – | ✓ |
|  | nf_reject | ✓ | – | ✓ |

### nf-xml-signaling

This suite tests network-free simulation of signaling and gene circuit models, read from the BioNetGen XML files generated from published BNGL models. Each model is tested with both of BNGsim's network-free methods: nf_reject, which uses the NFsim code built into BNGsim, and nf_exact, which uses the built-in RuleMonkey code. 10 models, 20 tests (10 nf_exact, 10 nf_reject). BNGsim was correct in 20 of 20. Full record: [bngsim-0.22.0-264b78b85774](nf-xml-signaling/bngsim-0.22.0-264b78b85774/README.md).

| model | setting | BNGsim | BioNetGen 2 (run_network) | BioNetGen 2 (NFsim) |
|---|---|:-:|:-:|:-:|
| [Dushek 2011](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/membrane_anchored_multisite_phosphorylation_dushek2011/membrane_anchored_multisite_phosphorylation_dushek2011.bngl) | nf_exact | ✓ | ✓ | ✓ |
|  | nf_reject | ✓ | ✓ | ✓ |
| [Cortes 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/lambda_switch_cortes2017/lambda_switch_cortes2017_pergenome.bngl) | nf_exact | ✓ | ✓ | ✓ |
|  | nf_reject | ✓ | ✓ | ✓ |
| [Arkin 1998](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e511c4acb367898758dc7794ed89157428d73cb9/models/lambda_switch_arkin1998/lambda_switch_arkin1998_fullcircuit_exact.bngl) | nf_exact | ✓ | – | ✓ |
|  | nf_reject | ✓ | – | ✓ |
| [Dolan 2015](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/dc5c8a028485c8fcd206d26a667f166a40cccd92/models/p53_nhej_dolan2015/p53_nhej_dolan2015.bngl) | nf_exact | ✓ | – | ✓ |
|  | nf_reject | ✓ | – | ✓ |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl) | nf_exact | ✓ | ✓ | ✓ |
|  | nf_reject | ✓ | ✓ | ✓ |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl) | nf_exact | ✓ | ✓ | ✓ |
|  | nf_reject | ✓ | ✓ | ✓ |
| [Michalski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/camkii_holoenzyme_activation_michalski2012/camkii_holoenzyme_activation_michalski2012_nfsim.bngl) | nf_exact | ✓ | – | ✓ |
|  | nf_reject | ✓ | – | ✓ |
| [Chylek 2014](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_chylek2014/tcr_signaling_chylek2014.bngl) | nf_exact | ✓ | – | ✓ |
|  | nf_reject | ✓ | – | ✓ |
| [Creamer 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/erbb_receptor_signaling_creamer2012/erbb_receptor_signaling_creamer2012.bngl) | nf_exact | ✓ | – | ✓ |
|  | nf_reject | ✓ | – | ✓ |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl) | nf_exact | ✓ | ✓ | ✓ |
|  | nf_reject | ✓ | ✓ | ✓ |

## Standards conformance

We also ran published test sets in full. These results are not counted in the totals above.

Match is the number of test cases that the official scoring of a test set accepts, and pass is the number that pass under the grading of BNGsim's own test runner. The page for each set gives the result for every test case.

For sbml-semantic, BNGsim runs in its SBML Test Suite mode, which is not its default. We use this mode because the expected results of the test suite use the constants of the SBML specification (for example, its value of Avogadro's number). The set's page says what the mode changes. Everywhere else, every simulator runs with its default settings.

| test set | version | match | pass |
|---|---|--:|--:|
| [sbml-semantic](standards/sbml-semantic/bngsim-0.22.0-264b78b85774-sbml-473e119d/README.md) | 3.4.0-36-g473e119dd (473e119d) | 1580 | 1580 |
| [sens-conformance](standards/sens-conformance/bngsim-0.22.0-264b78b85774/README.md) | 6 analytic oracles + 7 AMICI fixtures (5dd7069c) | 12 | 12 |
| [dsmts](standards/dsmts/bngsim-0.22.0-264b78b85774-dsmts-473e119d/README.md) | 3.4.0-36-g473e119dd (473e119d) | 39 | 39 |

### sbml-semantic: support and supported pass

Pass and fail are measured here over the supported cases. Unsupported is the engine's public SBML Test Suite Database declaration plus any clean measured refusal. BNGsim runs twice: in the suite's conventions (its submission's configuration) and at its own defaults; the defaults run is classified from its own refusals because an empty AlgebraicRule is a supported no-op there. The hierarchical comp cases are excluded (the other submissions do not cover them); the table uses this checkout's 1,666 core cases, not the official database's 1,664.

| engine | supported | unsupported | pass | fail | supported pass |
|---|--:|--:|--:|--:|--:|
| BNGsim (suite conventions) | 1466 | 200 | 1466 | 0 | 100.0% |
| BNGsim (defaults) | 1467 | 199 | 1464 | 3 | 99.8% |
| libRoadRunner | 1383 | 283 | 1380 | 3 | 99.8% |
| AMICI | 1195 | 471 | 1145 | 50 | 95.8% |
| COPASI | 1308 | 358 | 1270 | 38 | 97.1% |

### discontinuity: BNGsim vs AMICI

Each engine is judged against the suite's exact answer at every point, so this compares BNGsim and AMICI directly rather than reporting a conformance score. The [discontinuity page](standards/discontinuity/bngsim-0.22.0-264b78b85774/README.md) gives every case and family. Right means the point matched the exact answer within the case's allowance; refused as owed means no answer exists and the engine refused as the case requires. A permitted refusal is one the suite allows where an answer exists but the engine may decline it, and it passes under the suite's own rules; an unsupported refusal declines a case that has an answer. Wrong (warned or silent), answered where none exists, solver failure, crashed and timeout are failures. Cannot express means the engine could not be given the case; reference failed and harness error say nothing about the engine. AMICI could be given 95 of the 102 cases: it cannot express 6, 1 did not finish building. BNGsim ran 102. On the 694 points per engine where the case owes a refusal, AMICI has no way to refuse, so a result there is answered where none exists rather than wrong. Only 93 of BNGsim's 102 cases and 92 of AMICI's 101 cases have time-course points; the others have none.

| engine | cases | with points | points | right | refused as owed | wrong (warned) | wrong (silent) | refused (permitted) | answered where none exists | solver failure | timeout | cannot express |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| BNGsim | 102 | 93 | 15,590 | 14,115 (90.5%) | 694 | 8 | 1 | 772 | 0 | 0 | 0 | 0 |
| AMICI | 101 | 92 | 15,588 | 11,430 (73.3%) | 0 | 1 | 1,302 | 0 | 500 | 2,039 | 160 | 156 |

## Outcome codes

Each test's outcome is recorded as one of these codes in the suite's correctness.csv:

- PASS: BNGsim agreed with every reference simulator. Counted as correct.
- REFERENCE_FAILED: BNGsim agreed with every reference simulator that gave an answer. Another crashed, timed out or was contradicted by two other simulators. Counted as correct.
- DIFF: BNGsim disagreed with a reference simulator that no other simulator contradicts. Counted as wrong, unless a review traced every such disagreement to the reference simulator (published/attributions.yaml); then counted as correct.
- UNSUPPORTED: BNGsim declined the model or protocol and said why. Counted as declined.
- EXCEPTION: BNGsim failed on a model that a reference simulator ran. Counted as wrong.
- TIMEOUT: BNGsim did not finish in the time allowed -- its run, or a build its run needs. Counted as wrong.
- BAD_TEST: The model could not be prepared, or every simulator failed. Not judged.
- NOT_APPLICABLE: No reference simulator can run the model (for example, BNG3 on an SBML model with no faithful BNGL form), so there is nothing to compare. Not judged.
- PENDING: The test had no result yet when the suite's results were published, and the results are marked partial. Counted only as pending.
