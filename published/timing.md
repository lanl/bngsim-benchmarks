# Times, model by model

Every suite's times for bngsim 0.21.0, one number per cell, the fastest in each row in bold. [README.md](README.md) summarizes them, and each suite's own page (linked under its heading) has the full record: every engine's load, compile and first run, the number of timed runs and the confidence interval of each median.

How to read the speedup at the foot of each table: each number is how many times faster BNGsim was than the simulator in that column: the other simulator's time divided by BNGsim's, on the same model. **Above 1× means BNGsim was faster; below 1× means it was slower.** A cell gives the median over the suite's cases (a case is one model, or one model in one setting or at one PSA level), the lowest and highest ratios in brackets, and in how many cases BNGsim was faster. Only cases where both simulators gave a correct answer are compared. Where either one gave no usable answer (too slow, a crash, a wrong answer), the count is given after the semicolon, and those cases are not in the median. A cell also says where a time could not be checked for correctness (a whole fit, an adjoint gradient) or is an estimate (finite differences, from the simulator's plain runs).

A cell without a time says why: too slow (the simulator did not finish within its time limit), crash, did not converge, unsupported (the simulator, or our code for running it, cannot run the model faithfully), withheld (BNGsim's answer had not passed its check when the timing ran), or – (the simulator does not apply to the model). A ✗ marks the time of a wrong answer, which is never compared.

Contents: [fit-net (objective at 21 fixed points)](#fit-net-parameter-fitting-pybionetfit-with-bngsim-against-pybionetfit-with-bionetgen-2-objective-at-21-fixed-points) · [fit-net (one whole fit)](#fit-net-parameter-fitting-pybionetfit-with-bngsim-against-pybionetfit-with-bionetgen-2-one-whole-fit) · [ode-net](#ode-net-ode-simulation-of-bionetgen-networks-net) · [ode-sbml](#ode-sbml-ode-simulation-of-sbml-models) · [ssa-sbml](#ssa-sbml-exact-stochastic-simulation-ssa-of-sbml-models) · [ss-net](#ss-net-steady-states-of-net-networks) · [ss-sbml](#ss-sbml-steady-states-of-sbml-models) · [ssa-net](#ssa-net-exact-stochastic-simulation-ssa-of-net-networks) · [psa-net](#psa-net-partial-scaling-stochastic-simulation-psa-of-net-networks) · [sens-net](#sens-net-forward-sensitivities-of-net-networks) · [sens-net (gradient)](#sens-net-gradient-of-a-log-likelihood-net-networks) · [ode-antimony](#ode-antimony-ode-simulation-of-antimony-models) · [sens-sbml](#sens-sbml-forward-sensitivities-of-sbml-models) · [nf-xml-aggregation (RuleMonkey in BNGsim)](#nf-xml-aggregation-network-free-simulation-of-aggregation-models-rulemonkey-in-bngsim) · [nf-xml-aggregation (NFsim built into BNGsim)](#nf-xml-aggregation-network-free-simulation-of-aggregation-models-nfsim-built-into-bngsim) · [nf-xml-signaling (RuleMonkey in BNGsim)](#nf-xml-signaling-network-free-simulation-of-signaling-models-rulemonkey-in-bngsim) · [nf-xml-signaling (NFsim built into BNGsim)](#nf-xml-signaling-network-free-simulation-of-signaling-models-nfsim-built-into-bngsim) · [Sweeps](#sweeps) · [Parameter sharding](#parameter-sharding)

## Suites

### fit-net: parameter fitting: PyBioNetFit with BNGsim against PyBioNetFit with BioNetGen 2 (objective at 21 fixed points)

This suite tests parameter fitting with PyBioNetFit (PyBNF), with BNGsim or BioNetGen simulating the model, on curated fitting problems from BNGL-Models. Full record: [bngsim-0.21.0-9396728b2e36](fit-net/bngsim-0.21.0-9396728b2e36/README.md).

**Time** per evaluation of the objective:

| model | PyBioNetFit + BNGsim | PyBioNetFit + BioNetGen 2 |
|---|--:|--:|
| [Erickson 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Erickson-2019/igf1r/igf1r.bngl) | **123 ms** | 2.51 s |
| [Jaruszewicz-Blonska 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Jaruszewicz-Blonska-2023/reduced_onoff/reduced_onoff.bngl) | **74.9 ms** | 1.49 s |
| [Kirsch 2020 (binding)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/p38atf2_binding/p38atf2_binding.bngl) | **37.8 ms** | 752 ms |
| [Kirsch 2020 (phosphorylation)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/ppatf2_phospho/ppatf2_phospho.bngl) | **49.4 ms** | 915 ms |
| [Lin 2021](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Lin-2021/nyc_multiphase/nyc_multiphase.bngl) | **64.5 ms** | 762 ms |
| [Salazar-Cavazos 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Salazar-Cavazos-2019/egfr_simpull/egfr_simpull.bngl) | **101 ms** | 1.18 s |
| [Zhang 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Zhang-2023/tumor_growth/tumor_growth.bngl) | **82.2 ms** | 3.18 s |
| [Rukhlenko 2022 (TrkA)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trka/cstar_trka.bngl) | **85.2 ms** | 1.01 s |
| [Rukhlenko 2022 (TrkB)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trkb/cstar_trkb.bngl) | **132 ms** | 1.28 s |
| [Rukhlenko 2022 (SKMEL-133)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_skmel133/cstar_skmel133.bngl) | **90.1 ms** | 1.40 s |
| **BNGsim speedup** |  | **17×** [9.7×, 39×]<br><sub>faster on 10 of 10</sub> |

Both columns run PyBioNetFit, the same fitting program: with BNGsim, or with BioNetGen (run_network) simulating the model.


### fit-net: parameter fitting: PyBioNetFit with BNGsim against PyBioNetFit with BioNetGen 2 (one whole fit)

This suite tests parameter fitting with PyBioNetFit (PyBNF), with BNGsim or BioNetGen simulating the model, on curated fitting problems from BNGL-Models. Full record: [bngsim-0.21.0-9396728b2e36](fit-net/bngsim-0.21.0-9396728b2e36/README.md).

**Time** per fit:

| model | PyBioNetFit + BNGsim | PyBioNetFit + BioNetGen 2 |
|---|--:|--:|
| [Erickson 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Erickson-2019/igf1r/igf1r.bngl) | **18.9 min** | 3.43 h |
| [Jaruszewicz-Blonska 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Jaruszewicz-Blonska-2023/reduced_onoff/reduced_onoff.bngl) | **21.5 min** | 2.68 h |
| [Kirsch 2020 (binding)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/p38atf2_binding/p38atf2_binding.bngl) | **39.1 s** | 2.66 min |
| [Kirsch 2020 (phosphorylation)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/ppatf2_phospho/ppatf2_phospho.bngl) | **24.5 s** | 1.81 min |
| [Lin 2021](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Lin-2021/nyc_multiphase/nyc_multiphase.bngl) | **6.50 min** | 29.4 min |
| [Salazar-Cavazos 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Salazar-Cavazos-2019/egfr_simpull/egfr_simpull.bngl) | **2.39 min** | 17.2 min |
| [Zhang 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Zhang-2023/tumor_growth/tumor_growth.bngl) | 13.2 min | too slow |
| [Rukhlenko 2022 (TrkA)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trka/cstar_trka.bngl) | **1.06 min** | 3.87 min |
| [Rukhlenko 2022 (TrkB)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trkb/cstar_trkb.bngl) | **1.30 min** | 4.54 min |
| [Rukhlenko 2022 (SKMEL-133)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_skmel133/cstar_skmel133.bngl) | **1.03 min** | 5.48 min |
| **BNGsim speedup** |  | **4.5×** [3.5×, 11×]<br><sub>faster on 9 of 9; 1 too slow; times not checked for correctness</sub> |

Both columns run PyBioNetFit, the same fitting program: with BNGsim, or with BioNetGen (run_network) simulating the model.


### ode-net: ODE simulation of BioNetGen networks (.net)

This suite tests simulation with ordinary differential equations (ODEs) of reaction networks (.net files) that BioNetGen generates from published BNGL models. Full record: [bngsim-0.21.0-9396728b2e36](ode-net/bngsim-0.21.0-9396728b2e36/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per run:

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI | BioNetGen 3 |
|---|--:|--:|--:|--:|--:|--:|
| [Lang 2024](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/cell_cycle_oscillator_lang2024/cell_cycle_oscillator_lang2024.bngl) | **3.17 ms** | 30.2 ms | 4.71 ms | 52.6 ms | 10.1 ms | 203 ms |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl) | 4.66 ms | 36.8 ms | **4.48 ms** | 38.2 ms | 7.80 ms | 38.4 ms |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl) | **7.67 ms** | 66.0 ms | 11.4 ms | 285 ms | 22.9 ms | 124 ms |
| [Kocieniewski 2013](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mek_isoform_erk_feedback_miller2026/mek_isoform_erk_feedback_miller2026_kocieniewski2013.bngl) | **11.6 ms** | 146 ms | 33.6 ms | 1.73 s | 36.8 ms | 191 ms |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | **6.48 ms** | 83.0 ms | 16.1 ms | 567 ms | 14.5 ms | 255 ms |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl) | **183 ms** | 964 ms | 404 ms | 7.98 s | 207 ms | 1.17 s |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl) | **260 ms** | 598 ms | 627 ms | 3.91 s | 1.30 s | 1.69 s |
| [Zhang 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/endothelial_vegfr2_and_cd47_signaling_zhang2023/endothelial_vegfr2_and_cd47_signaling_zhang2023.bngl) | **385 ms** | 1.34 min | 1.46 s | 1.98 min | too slow | 1.86 min |
| [Fröhlich 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_adaptive_resistance_frohlich2023/mapk_adaptive_resistance_frohlich2023_preeq.bngl) | **1.38 s** | 2.20 min | 24.2 s | 22.8 min | too slow | crash |
| [Imoto 2026](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/ksr1_raf_mek_inhibitor_response_imoto2026/ksr1_raf_mek_inhibitor_response_imoto2026.bngl) | **4.38 s** | 6.50 min | 3.32 min | 24.5 min | too slow | did not converge |
| **BNGsim speedup** |  | **11×** [2.3×, 209×]<br><sub>faster on 10 of 10</sub> | **2.4×** [0.96×, 45×]<br><sub>faster on 9 of 10</sub> | **62×** [8.2×, 994×]<br><sub>faster on 10 of 10</sub> | **3.0×** [1.1×, 5.0×]<br><sub>faster on 7 of 7; 3 too slow</sub> | **16×** [6.4×, 289×]<br><sub>faster on 8 of 8; 1 crash, 1 did not converge</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one run</summary>

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI | BioNetGen 3 |
|---|--:|--:|--:|--:|--:|--:|
| [Lang 2024](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/cell_cycle_oscillator_lang2024/cell_cycle_oscillator_lang2024.bngl) | 997 ms | **652 ms** | 674 ms | 813 ms | 29.0 s | 969 ms |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl) | 1.83 s | **1.28 s** | 1.44 s | 1.56 s | 30.8 s | 1.33 s |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl) | 4.74 s | **1.88 s** | 2.44 s | 3.14 s | 38.7 s | 1.93 s |
| [Kocieniewski 2013](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mek_isoform_erk_feedback_miller2026/mek_isoform_erk_feedback_miller2026_kocieniewski2013.bngl) | 6.65 s | **2.31 s** | 3.12 s | 4.91 s | 47.9 s | 2.45 s |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | 9.27 s | **3.37 s** | 4.75 s | 5.38 s | 1.01 min | 3.63 s |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl) | 23.4 s | **6.97 s** | 22.7 s | 27.0 s | 4.30 min | 7.23 s |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl) | 30.7 s | **9.44 s** | 26.9 s | 26.8 s | 4.80 min | 10.5 s |
| [Zhang 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/endothelial_vegfr2_and_cd47_signaling_zhang2023/endothelial_vegfr2_and_cd47_signaling_zhang2023.bngl) | **51.0 s** | 1.69 min | 57.0 s | 3.08 min | too slow | 2.26 min |
| [Fröhlich 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_adaptive_resistance_frohlich2023/mapk_adaptive_resistance_frohlich2023_preeq.bngl) | **2.21 min** | 2.77 min | 6.03 min | 30.6 min | too slow | crash |
| [Imoto 2026](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/ksr1_raf_mek_inhibitor_response_imoto2026/ksr1_raf_mek_inhibitor_response_imoto2026.bngl) | **5.72 min** | 7.25 min | 15.0 min | 40.2 min | too slow | did not converge |
| **BNGsim speedup** |  | **0.51×** [0.30×, 2.0×]<br><sub>faster on 3 of 10</sub> | **0.83×** [0.47×, 2.7×]<br><sub>faster on 3 of 10</sub> | **0.87×** [0.58×, 14×]<br><sub>faster on 4 of 10</sub> | **9.4×** [6.5×, 29×]<br><sub>faster on 7 of 7; 3 too slow</sub> | **0.40×** [0.31×, 2.7×]<br><sub>faster on 1 of 8; 1 crash, 1 did not converge</sub> |

</details>

BioNetGen 2 (run_network) and BioNetGen 3 cannot keep a model loaded between runs: each of their runs starts the program again or reads the model file again, as its users run it, and its repeat-run time includes that.


### ode-sbml: ODE simulation of SBML models

This suite tests ODE simulation of published SBML models, read as they are. Full record: [bngsim-0.21.0-9396728b2e36](ode-sbml/bngsim-0.21.0-9396728b2e36/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per run:

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI | BioNetGen 3 |
|---|--:|--:|--:|--:|--:|--:|
| [Yuraszeck 2010](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000542/BIOMD0000000542_url.xml) | **2.75 ms** | 136 ms | 4.51 ms | 53.0 ms | 7.56 ms | 797 ms |
| [Pappalardo 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000666/BIOMD0000000666_url.xml) | 6.11 ms | 181 ms | **5.59 ms** | 47.4 ms | 11.4 ms | 949 ms |
| [Krohn 2011](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000618/BIOMD0000000618_url.xml) | **4.35 ms** | 104 ms | 7.12 ms | 53.1 ms | 8.05 ms | 369 ms |
| [Hat 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000943/Hat2016.xml) | 15.3 ms | – | **10.7 ms** | 102 ms | 18.5 ms | – |
| [Iwamoto 2011](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000939/Iwamoto2010.xml) | **6.33 ms** | 184 ms | 6.85 ms | 90.7 ms | 11.7 ms | 762 ms |
| [Gianì 2019](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000883/Giani2019.xml) | 9.42 ms | 240 ms | **7.70 ms** | 89.7 ms | 12.3 ms | 1.22 s |
| [Sass 2009](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000575/BIOMD0000000575_url.xml) | **2.17 ms** | 171 ms | 3.28 ms | 51.2 ms | 11.8 ms | 911 ms |
| [Nishio 2008](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000571/BIOMD0000000571_url.xml) | 8.59 ms | 200 ms | **7.18 ms** | 113 ms | 13.1 ms | 541 ms |
| [Verma 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000834/Verma2016.xml) | **8.85 ms** | 224 ms | 11.2 ms | 112 ms | 11.8 ms | 1.60 s |
| [Ouzounoglou 2014](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000559/BIOMD0000000559_url.xml) | **2.61 ms** | 156 ms | 5.58 ms | 110 ms | 23.4 ms | 111 ms |
| **BNGsim speedup** |  | **29×** [23×, 79×]<br><sub>faster on 9 of 9</sub> | **1.2×** [0.70×, 2.1×]<br><sub>faster on 6 of 10</sub> | **13×** [6.7×, 42×]<br><sub>faster on 10 of 10</sub> | **1.9×** [1.2×, 9.0×]<br><sub>faster on 10 of 10</sub> | **130×** [43×, 420×]<br><sub>faster on 9 of 9</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one run</summary>

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI | BioNetGen 3 |
|---|--:|--:|--:|--:|--:|--:|
| [Yuraszeck 2010](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000542/BIOMD0000000542_url.xml) | 259 ms | 136 ms | **127 ms** | 331 ms | 30.2 s | 798 ms |
| [Pappalardo 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000666/BIOMD0000000666_url.xml) | 254 ms | 289 ms | **137 ms** | 315 ms | 27.2 s | 999 ms |
| [Krohn 2011](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000618/BIOMD0000000618_url.xml) | 247 ms | 159 ms | **129 ms** | 350 ms | 31.5 s | 601 ms |
| [Hat 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000943/Hat2016.xml) | 2.01 s | – | **225 ms** | 514 ms | 31.7 s | – |
| [Iwamoto 2011](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000939/Iwamoto2010.xml) | 695 ms | **189 ms** | 223 ms | 602 ms | 30.1 s | 879 ms |
| [Gianì 2019](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000883/Giani2019.xml) | 727 ms | 243 ms | **123 ms** | 523 ms | 30.5 s | 1.34 s |
| [Sass 2009](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000575/BIOMD0000000575_url.xml) | 219 ms | **174 ms** | 237 ms | 486 ms | 32.0 s | 952 ms |
| [Nishio 2008](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000571/BIOMD0000000571_url.xml) | 975 ms | 411 ms | **191 ms** | 511 ms | 31.9 s | 539 ms |
| [Verma 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000834/Verma2016.xml) | 812 ms | **231 ms** | 269 ms | 545 ms | 36.1 s | 1.71 s |
| [Ouzounoglou 2014](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000559/BIOMD0000000559_url.xml) | 349 ms | 162 ms | 347 ms | 727 ms | 31.1 s | **118 ms** |
| **BNGsim speedup** |  | **0.46×** [0.27×, 1.1×]<br><sub>faster on 1 of 9</sub> | **0.40×** [0.11×, 1.1×]<br><sub>faster on 1 of 10</sub> | **1.0×** [0.26×, 2.2×]<br><sub>faster on 5 of 10</sub> | **63×** [16×, 146×]<br><sub>faster on 10 of 10</sub> | **2.1×** [0.34×, 4.4×]<br><sub>faster on 7 of 9</sub> |

</details>

BioNetGen 2 (run_network) and BioNetGen 3 cannot keep a model loaded between runs: each of their runs starts the program again or reads the model file again, as its users run it, and its repeat-run time includes that.


### ssa-sbml: exact stochastic simulation (SSA) of SBML models

This suite tests exact stochastic simulation (Gillespie's algorithm) of published SBML models, with amounts taken as molecule counts. Full record: [bngsim-0.21.0-9396728b2e36](ssa-sbml/bngsim-0.21.0-9396728b2e36/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per trajectory:

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI |
|---|--:|--:|--:|--:|
| [Evans 2008](https://raw.githubusercontent.com/sbmlteam/sbml-test-suite/473e119dd57226c3a7a729d598f9007f06f781c3/cases/stochastic/00035/00035-sbml-l3v2.xml) | 342 µs | 12.2 ms | **326 µs** | 390 µs |
| [Proctor 2012](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000462/BIOMD0000000462_url.xml) | **206 ms** | – | 390 ms | 1.18 s |
| [Elowitz 2000](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000012/BIOMD0000000012_url.xml) | **42.1 ms** | – | 129 ms | 60.2 ms |
| [Proctor 2017](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000862/Proctor2017_model0.xml) | **3.73 ms** | – | 5.79 ms ✗ | 5.62 ms |
| [Vilar 2002](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000035/BIOMD0000000035_url.xml) | **135 ms** | 336 ms | 279 ms | 221 ms |
| [Passos 2010](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000287/BIOMD0000000287_url.xml) | **45.5 s** | – | 1.21 min | 59.4 s |
| [Besozzi 2012](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000478/BIOMD0000000478_url.xml) | **9.71 s** | – | 30.7 s | 16.3 s |
| [Proctor 2007 (proteasome)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000105/BIOMD0000000105_url.xml) | **41.4 ms** | – | 60.1 ms | 73.3 ms |
| [Proctor 2007 (telomere)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000087/BIOMD0000000087_url.xml) | 24.0 ms | – | 51.9 ms ✗ | 2.50 s ✗ |
| [Proctor 2010](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000293/BIOMD0000000293_url.xml) | **4.03 s** | – | 32.1 s | 10.0 s |
| **BNGsim speedup** |  | **9.4×** [2.5×, 36×]<br><sub>faster on 2 of 2</sub> | **2.0×** [0.95×, 8.0×]<br><sub>faster on 7 of 8; 2 wrong answer</sub> | **1.6×** [1.1×, 5.7×]<br><sub>faster on 9 of 9; 1 wrong answer</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one ensemble of trajectories</summary>

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI |
|---|--:|--:|--:|--:|
| [Evans 2008](https://raw.githubusercontent.com/sbmlteam/sbml-test-suite/473e119dd57226c3a7a729d598f9007f06f781c3/cases/stochastic/00035/00035-sbml-l3v2.xml) | 283 ms | 1.23 s | 339 ms | **191 ms** |
| [Proctor 2012](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000462/BIOMD0000000462_url.xml) | **4.98 s** | – | 8.39 s | 23.8 s |
| [Elowitz 2000](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000012/BIOMD0000000012_url.xml) | **5.69 s** | – | 12.9 s | 6.14 s |
| [Proctor 2017](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000862/Proctor2017_model0.xml) | 1.82 s | – | 802 ms ✗ | **689 ms** |
| [Vilar 2002](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000035/BIOMD0000000035_url.xml) | **13.9 s** | 33.6 s | 28.1 s | 22.2 s |
| [Passos 2010](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000287/BIOMD0000000287_url.xml) | **47.9 s** | – | 1.22 min | 1.02 min |
| [Besozzi 2012](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000478/BIOMD0000000478_url.xml) | **10.8 s** | – | 31.2 s | 16.6 s |
| [Proctor 2007 (proteasome)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000105/BIOMD0000000105_url.xml) | **4.79 s** | – | 6.31 s | 7.48 s |
| [Proctor 2007 (telomere)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000087/BIOMD0000000087_url.xml) | 1.20 s | – | 1.18 s ✗ | 49.7 s ✗ |
| [Proctor 2010](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000293/BIOMD0000000293_url.xml) | **5.43 s** | – | 32.7 s | 10.9 s |
| **BNGsim speedup** |  | **3.2×** [2.4×, 4.3×]<br><sub>faster on 2 of 2</sub> | **1.8×** [1.2×, 6.0×]<br><sub>faster on 8 of 8; 2 wrong answer</sub> | **1.5×** [0.38×, 4.8×]<br><sub>faster on 7 of 9; 1 wrong answer</sub> |

</details>

BioNetGen 2 (run_network) cannot keep a model loaded between runs: each of its runs starts the program again or reads the model file again, as its users run it, and its repeat-run time includes that.


### ss-net: steady states of .net networks

This suite tests steady-state calculation for reaction networks (.net files) that BioNetGen generates from published BNGL models. Each model has two tests of the same BNGsim calculation. The amici-direct test adds AMICI's two Newton-solver modes to the reference simulators of the other test. Full record: [bngsim-0.21.0-9396728b2e36](ss-net/bngsim-0.21.0-9396728b2e36/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per run:

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI |
|---|--:|--:|--:|--:|--:|
| [Gardner 2000](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/genetic_switch_gardner2000/genetic_switch_gardner2000.bngl) | **157 ms** | 1.55 s | wrong answer | wrong answer | 283 ms |
| [Dreisigmeyer 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/lac_operon_dreisigmeyer2008/lac_operon_dreisigmeyer2008.bngl) | 113 ms | 1.65 s | **79.2 ms** | 182 ms | 138 ms |
| [Hlavacek 2001](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/kinetic_proofreading_hlavacek2001/kinetic_proofreading_hlavacek2001.bngl) | 50.2 ms | 296 ms | **2.91 ms** | 61.9 ms | 59.4 ms |
| [McMillan 2021](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tnf_tnfr1_sequential_binding_mcmillan2021/tnf_tnfr1_sequential_binding_mcmillan2021.bngl) | 25.0 ms | 125 ms | **1.94 ms** | 47.7 ms | 30.6 ms |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl) | 97.3 ms | 458 ms | wrong answer | did not converge | **75.8 ms** |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl) | 616 ms | 2.32 s | **263 ms** | did not converge | 324 ms |
| [Michalski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/camkii_holoenzyme_activation_michalski2012/camkii_holoenzyme_activation_michalski2012_pp1.bngl) | **828 ms** | 2.37 s | wrong answer | 14.2 s | 1.17 s |
| [Dushek 2011](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/membrane_anchored_multisite_phosphorylation_dushek2011/membrane_anchored_multisite_phosphorylation_dushek2011.bngl) | 672 ms | 3.98 s | wrong answer | did not converge | **432 ms** |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | 181 ms | 863 ms | **140 ms** | 5.92 min | wrong answer |
| [Barua 2013](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/beta_catenin_destruction_complex_barua2013/beta_catenin_destruction_complex_barua2013.bngl) | 5.53 s | 18.4 s | did not converge | did not converge | **1.74 s** |
| **BNGsim speedup** |  | **4.9×** [2.9×, 15×]<br><sub>faster on 10 of 10</sub> | **0.43×** [0.058×, 0.78×]<br><sub>faster on 0 of 5; 1 did not converge, 4 wrong answer</sub> | **1.9×** [1.2×, 1966×]<br><sub>faster on 5 of 5; 4 did not converge, 1 wrong answer</sub> | **1.2×** [0.31×, 1.8×]<br><sub>faster on 5 of 9; 1 wrong answer</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one run</summary>

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI |
|---|--:|--:|--:|--:|--:|
| [Gardner 2000](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/genetic_switch_gardner2000/genetic_switch_gardner2000.bngl) | **1.05 s** | 2.05 s | wrong answer | wrong answer | 26.2 s |
| [Dreisigmeyer 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/lac_operon_dreisigmeyer2008/lac_operon_dreisigmeyer2008.bngl) | 1.03 s | 2.11 s | **708 ms** | 797 ms | 27.8 s |
| [Hlavacek 2001](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/kinetic_proofreading_hlavacek2001/kinetic_proofreading_hlavacek2001.bngl) | 1.30 s | 1.27 s | **1.01 s** | 1.03 s | 28.4 s |
| [McMillan 2021](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tnf_tnfr1_sequential_binding_mcmillan2021/tnf_tnfr1_sequential_binding_mcmillan2021.bngl) | 1.21 s | 983 ms | **966 ms** | 1.00 s | 26.3 s |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl) | 1.98 s | **1.68 s** | wrong answer | did not converge | 31.2 s |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl) | **5.20 s** | 6.34 s | 7.21 s | did not converge | 38.1 s |
| [Michalski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/camkii_holoenzyme_activation_michalski2012/camkii_holoenzyme_activation_michalski2012_pp1.bngl) | 1.66 min | **49.8 s** | wrong answer | 1.05 min | 1.85 min |
| [Dushek 2011](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/membrane_anchored_multisite_phosphorylation_dushek2011/membrane_anchored_multisite_phosphorylation_dushek2011.bngl) | **7.86 s** | 9.67 s | wrong answer | did not converge | 44.1 s |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | 8.67 s | **3.66 s** | 38.9 s | 6.33 min | wrong answer |
| [Barua 2013](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/beta_catenin_destruction_complex_barua2013/beta_catenin_destruction_complex_barua2013.bngl) | **41.1 s** | 42.6 s | did not converge | did not converge | 4.19 min |
| **BNGsim speedup** |  | **1.0×** [0.42×, 2.0×]<br><sub>faster on 5 of 10</sub> | **0.80×** [0.69×, 4.5×]<br><sub>faster on 2 of 5; 1 did not converge, 4 wrong answer</sub> | **0.79×** [0.63×, 44×]<br><sub>faster on 1 of 5; 4 did not converge, 1 wrong answer</sub> | **16×** [1.1×, 27×]<br><sub>faster on 9 of 9; 1 wrong answer</sub> |

</details>

BioNetGen 2 (run_network) cannot keep a model loaded between runs: each of its runs starts the program again or reads the model file again, as its users run it, and its repeat-run time includes that.

AMICI is run in its default mode, which integrates to the steady state; its Newton-solver modes are on the suite's own page.


### ss-sbml: steady states of SBML models

This suite tests steady-state calculation for published SBML models, read as they are. Each model has two tests of the same BNGsim calculation. The amici-direct test adds AMICI's two Newton-solver modes to the reference simulators of the other test. Full record: [bngsim-0.21.0-9396728b2e36](ss-sbml/bngsim-0.21.0-9396728b2e36/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per run:

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI |
|---|--:|--:|--:|--:|--:|
| [Baker 2013](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000550/BIOMD0000000550_url.xml) | 26.5 ms | 264 ms | **17.3 ms** | 29.0 ms | 26.8 ms |
| [Tyson 2003 (negative feedback)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000309/BIOMD0000000309_url.xml) | 13.6 ms | 245 ms | 211 ms | 18.2 ms | **11.7 ms** |
| [Tyson 2003 (activation)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000311/BIOMD0000000311_url.xml) | 14.8 ms | 220 ms | 216 ms | 29.6 ms | **13.6 ms** |
| [Tyson 2003 (inhibition)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000310/BIOMD0000000310_url.xml) | 13.7 ms | 220 ms | 225 ms | 21.8 ms | **11.7 ms** |
| [Markevich 2004 (ordered)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000027/BIOMD0000000027_url.xml) | **19.7 ms** | 264 ms | 237 ms | 52.2 ms | 20.3 ms |
| [Markevich 2004 (two kinases)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000031/BIOMD0000000031_url.xml) | 18.0 ms | 262 ms | 234 ms | 40.1 ms | **17.4 ms** |
| [Chickarmane 2006](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000204/BIOMD0000000204_url.xml) | 24.2 ms | 346 ms | 295 ms | 61.1 ms | **23.6 ms** |
| [Markevich 2004 (random)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000028/BIOMD0000000028_url.xml) | 43.9 ms | 220 ms | 728 ms | 181 ms | **36.7 ms** |
| [Blasi 2016](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Blasi_CellSystems2016/model_Blasi_CellSystems2016.xml) | 1.44 ms | 26.1 ms | **260 µs** | 30.4 ms | 1.08 ms |
| [Ralser 2007](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000247/BIOMD0000000247_url.xml) | 134 ms | 1.14 s | 149 ms | 16.3 s | **69.6 ms** |
| **BNGsim speedup** |  | **14×** [5.0×, 18×]<br><sub>faster on 10 of 10</sub> | **13×** [0.18×, 17×]<br><sub>faster on 8 of 10</sub> | **2.4×** [1.1×, 122×]<br><sub>faster on 10 of 10</sub> | **0.89×** [0.52×, 1.0×]<br><sub>faster on 2 of 10</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one run</summary>

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI |
|---|--:|--:|--:|--:|--:|
| [Baker 2013](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000550/BIOMD0000000550_url.xml) | 76.2 ms | 263 ms | 84.4 ms | **75.2 ms** | 23.9 s |
| [Tyson 2003 (negative feedback)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000309/BIOMD0000000309_url.xml) | **98.5 ms** | 291 ms | 593 ms | 105 ms | 29.7 s |
| [Tyson 2003 (activation)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000311/BIOMD0000000311_url.xml) | **102 ms** | 235 ms | 614 ms | 109 ms | 31.6 s |
| [Tyson 2003 (inhibition)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000310/BIOMD0000000310_url.xml) | 109 ms | 161 ms | 364 ms | **99.6 ms** | 30.8 s |
| [Markevich 2004 (ordered)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000027/BIOMD0000000027_url.xml) | **114 ms** | 238 ms | 591 ms | 118 ms | 31.8 s |
| [Markevich 2004 (two kinases)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000031/BIOMD0000000031_url.xml) | **97.3 ms** | 315 ms | 640 ms | 108 ms | 31.6 s |
| [Chickarmane 2006](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000204/BIOMD0000000204_url.xml) | **158 ms** | 482 ms | 761 ms | 161 ms | 31.3 s |
| [Markevich 2004 (random)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000028/BIOMD0000000028_url.xml) | **185 ms** | 428 ms | 1.82 s | 316 ms | 25.1 s |
| [Blasi 2016](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Blasi_CellSystems2016/model_Blasi_CellSystems2016.xml) | 171 ms | **41.0 ms** | 162 ms | 195 ms | 27.0 s |
| [Ralser 2007](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000247/BIOMD0000000247_url.xml) | 580 ms | 1.13 s | **447 ms** | 16.6 s | 43.4 s |
| **BNGsim speedup** |  | **2.3×** [0.24×, 3.5×]<br><sub>faster on 9 of 10</sub> | **5.0×** [0.77×, 9.8×]<br><sub>faster on 8 of 10</sub> | **1.1×** [0.92×, 29×]<br><sub>faster on 8 of 10</sub> | **281×** [75×, 325×]<br><sub>faster on 10 of 10</sub> |

</details>

BioNetGen 2 (run_network) cannot keep a model loaded between runs: each of its runs starts the program again or reads the model file again, as its users run it, and its repeat-run time includes that.

AMICI is run in its default mode, which integrates to the steady state; its Newton-solver modes are on the suite's own page.


### ssa-net: exact stochastic simulation (SSA) of .net networks

This suite tests exact stochastic simulation (Gillespie's algorithm) of reaction networks (.net files) that BioNetGen generates from published BNGL models. Full record: [bngsim-0.21.0-9396728b2e36](ssa-net/bngsim-0.21.0-9396728b2e36/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per trajectory:

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI |
|---|--:|--:|--:|--:|
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl) | **328 µs** | 13.0 ms | 561 µs | 1.38 ms |
| [McKane 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/demographic_noise_predator_prey_cycles_mckane2005/demographic_noise_predator_prey_cycles_mckane2005.bngl) | **26.9 ms** | 125 ms | 43.4 ms | 51.4 ms |
| [Shahrezaei 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/three_stage_stochastic_gene_expression_shahrezaei2008/three_stage_stochastic_gene_expression_shahrezaei2008.bngl) | **292 µs** | 13.6 ms | 751 µs | 1.92 ms |
| [Hlavacek 2001](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/kinetic_proofreading_hlavacek2001/kinetic_proofreading_hlavacek2001.bngl) | **10.5 ms** | 59.3 ms | 21.5 ms | 19.8 ms |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl) | **133 ms** | 336 ms | 297 ms | 232 ms |
| [Munsky 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/two_state_gene_expression_noise_munsky2012/two_state_gene_expression_noise_munsky2012.bngl) | **569 µs** | 14.1 ms | 1.95 ms | 12.4 ms |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl) | 49.4 s | 1.21 min | 2.73 min | **30.0 s** |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007.bngl) | **3.62 s** | 5.65 s | 8.43 s | 6.05 s |
| [Dushek 2011](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/membrane_anchored_multisite_phosphorylation_dushek2011/membrane_anchored_multisite_phosphorylation_dushek2011.bngl) | **944 µs** | 16.7 ms | 6.98 ms | 125 ms |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl) | **2.32 s** | 4.84 s | 40.1 s | 27.6 s |
| **BNGsim speedup** |  | **5.1×** [1.5×, 47×]<br><sub>faster on 10 of 10</sub> | **2.4×** [1.6×, 17×]<br><sub>faster on 10 of 10</sub> | **2.8×** [0.61×, 133×]<br><sub>faster on 9 of 10</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one ensemble of trajectories</summary>

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI |
|---|--:|--:|--:|--:|
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl) | 810 ms | 1.85 s | **571 ms** | 650 ms |
| [McKane 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/demographic_noise_predator_prey_cycles_mckane2005/demographic_noise_predator_prey_cycles_mckane2005.bngl) | 1.20 s | 1.99 s | **976 ms** | 1.09 s |
| [Shahrezaei 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/three_stage_stochastic_gene_expression_shahrezaei2008/three_stage_stochastic_gene_expression_shahrezaei2008.bngl) | 1.10 s | 2.29 s | **953 ms** | 1.08 s |
| [Hlavacek 2001](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/kinetic_proofreading_hlavacek2001/kinetic_proofreading_hlavacek2001.bngl) | **2.12 s** | 6.48 s | 2.74 s | 2.65 s |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl) | **3.06 s** | 4.32 s | 4.01 s | 3.38 s |
| [Munsky 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/two_state_gene_expression_noise_munsky2012/two_state_gene_expression_noise_munsky2012.bngl) | 1.07 s | 2.70 s | **939 ms** | 2.03 s |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl) | 52.1 s | 1.21 min | 2.77 min | **32.8 s** |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007.bngl) | **15.7 s** | 19.4 s | 25.4 s | 21.1 s |
| [Dushek 2011](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/membrane_anchored_multisite_phosphorylation_dushek2011/membrane_anchored_multisite_phosphorylation_dushek2011.bngl) | **6.43 s** | 7.60 s | 7.00 s | 19.1 s |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl) | 14.3 s | **11.2 s** | 1.04 min | 47.4 s |
| **BNGsim speedup** |  | **1.5×** [0.78×, 3.1×]<br><sub>faster on 9 of 10</sub> | **1.2×** [0.71×, 4.4×]<br><sub>faster on 6 of 10</sub> | **1.2×** [0.63×, 3.3×]<br><sub>faster on 6 of 10</sub> |

</details>

BioNetGen 2 (run_network) cannot keep a model loaded between runs: each of its runs starts the program again or reads the model file again, as its users run it, and its repeat-run time includes that.


### psa-net: partial-scaling stochastic simulation (PSA) of .net networks

This suite tests partial scaling (PSA), an approximate stochastic method, on reaction networks (.net files) that BioNetGen generates from published BNGL models. Full record: [bngsim-0.21.0-9396728b2e36](psa-net/bngsim-0.21.0-9396728b2e36/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per trajectory:

| model | BNGsim | BioNetGen 2 (run_network) |
|---|--:|--:|
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl), N_c = 10 | **2.87 ms** | 16.9 ms |
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl), N_c = 30 | **3.01 ms** | 16.4 ms |
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl), N_c = 100 | **3.27 ms** | 17.2 ms |
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl), N_c = 300 | **3.61 ms** | 18.1 ms |
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl), N_c = 1000 | **4.05 ms** | 18.7 ms |
| [Samoilov 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_induced_bistable_futile_cycle_samoilov2005/noise_induced_bistable_futile_cycle_samoilov2005_unordered_pair.bngl), N_c = 10 | 5.79 s | **4.94 s** |
| [Samoilov 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_induced_bistable_futile_cycle_samoilov2005/noise_induced_bistable_futile_cycle_samoilov2005_unordered_pair.bngl), N_c = 30 | 5.62 s | **4.88 s** |
| [Samoilov 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_induced_bistable_futile_cycle_samoilov2005/noise_induced_bistable_futile_cycle_samoilov2005_unordered_pair.bngl), N_c = 100 | 5.66 s | **4.84 s** |
| [Samoilov 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_induced_bistable_futile_cycle_samoilov2005/noise_induced_bistable_futile_cycle_samoilov2005_unordered_pair.bngl), N_c = 300 | 5.61 s | **4.83 s** |
| [Samoilov 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_induced_bistable_futile_cycle_samoilov2005/noise_induced_bistable_futile_cycle_samoilov2005_unordered_pair.bngl), N_c = 1000 | 5.53 s | **4.90 s** |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl), N_c = 10 | 294 ms | **277 ms** |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl), N_c = 30 | 392 ms | **368 ms** |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl), N_c = 100 | 409 ms | **380 ms** |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl), N_c = 300 | 429 ms | **406 ms** |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl), N_c = 1000 | 462 ms | **428 ms** |
| [Kochanczyk 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_relaxation_oscillations_kochanczyk2017/mapk_relaxation_oscillations_kochanczyk2017.bngl), N_c = 10 | 6.37 s | **5.58 s** |
| [Kochanczyk 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_relaxation_oscillations_kochanczyk2017/mapk_relaxation_oscillations_kochanczyk2017.bngl), N_c = 30 | 7.62 s | **6.59 s** |
| [Kochanczyk 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_relaxation_oscillations_kochanczyk2017/mapk_relaxation_oscillations_kochanczyk2017.bngl), N_c = 100 | 10.2 s | **8.61 s** |
| [Kochanczyk 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_relaxation_oscillations_kochanczyk2017/mapk_relaxation_oscillations_kochanczyk2017.bngl), N_c = 300 | 14.5 s | **13.8 s** |
| [Kochanczyk 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_relaxation_oscillations_kochanczyk2017/mapk_relaxation_oscillations_kochanczyk2017.bngl), N_c = 1000 | **30.9 s** | 31.4 s |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl), N_c = 10 | **1.19 s** | 1.24 s |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl), N_c = 30 | **2.17 s** | 2.25 s |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl), N_c = 100 | 4.96 s | **4.89 s** |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl), N_c = 300 | 8.97 s | **7.86 s** |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl), N_c = 1000 | 26.6 s | **26.1 s** |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl), N_c = 10 | **710 ms** | 1.25 s |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl), N_c = 30 | **1.35 s** | 1.87 s |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl), N_c = 100 | **1.35 s** | 1.88 s |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl), N_c = 300 | **1.41 s** | 1.88 s |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl), N_c = 1000 | **1.34 s** | 1.87 s |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl), N_c = 10 | 38.7 s | **25.7 s** |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl), N_c = 30 | 52.0 s | **30.5 s** |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl), N_c = 100 | 54.9 s | **32.5 s** |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl), N_c = 300 | 1.02 min | **36.7 s** |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl), N_c = 1000 | 1.28 min | **46.7 s** |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007_benchmark.bngl), N_c = 10 | 1.06 s | **640 ms** |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007_benchmark.bngl), N_c = 30 | 1.32 s | **789 ms** |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007_benchmark.bngl), N_c = 100 | 1.16 s | **654 ms** |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007_benchmark.bngl), N_c = 300 | 999 ms | **873 ms** |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007_benchmark.bngl), N_c = 1000 | **1.29 s** | 1.38 s |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl), N_c = 10 | 6.39 s | **5.87 s** |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl), N_c = 30 | 6.33 s | **6.07 s** |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl), N_c = 100 | 6.15 s | **6.05 s** |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl), N_c = 300 | 6.30 s | **6.04 s** |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl), N_c = 1000 | 6.30 s | **6.09 s** |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl), N_c = 10 | **9.75 s** | 11.3 s |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl), N_c = 30 | 17.9 s | **17.0 s** |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl), N_c = 100 | 35.3 s | **26.5 s** |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl), N_c = 300 | 1.03 min | **41.0 s** |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl), N_c = 1000 | 1.76 min | **1.08 min** |
| **BNGsim speedup** |  | **0.94×** [0.57×, 5.9×]<br><sub>faster on 15 of 50</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one ensemble of trajectories</summary>

| model | BNGsim | BioNetGen 2 (run_network) |
|---|--:|--:|
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl), N_c = 10 | **795 ms** | 2.21 s |
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl), N_c = 30 | **767 ms** | 2.21 s |
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl), N_c = 100 | **801 ms** | 2.35 s |
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl), N_c = 300 | **844 ms** | 2.50 s |
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl), N_c = 1000 | **751 ms** | 2.56 s |
| [Samoilov 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_induced_bistable_futile_cycle_samoilov2005/noise_induced_bistable_futile_cycle_samoilov2005_unordered_pair.bngl), N_c = 10 | 6.39 s | **5.56 s** |
| [Samoilov 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_induced_bistable_futile_cycle_samoilov2005/noise_induced_bistable_futile_cycle_samoilov2005_unordered_pair.bngl), N_c = 30 | 6.28 s | **5.43 s** |
| [Samoilov 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_induced_bistable_futile_cycle_samoilov2005/noise_induced_bistable_futile_cycle_samoilov2005_unordered_pair.bngl), N_c = 100 | 6.26 s | **5.49 s** |
| [Samoilov 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_induced_bistable_futile_cycle_samoilov2005/noise_induced_bistable_futile_cycle_samoilov2005_unordered_pair.bngl), N_c = 300 | 6.33 s | **5.54 s** |
| [Samoilov 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_induced_bistable_futile_cycle_samoilov2005/noise_induced_bistable_futile_cycle_samoilov2005_unordered_pair.bngl), N_c = 1000 | 6.17 s | **5.44 s** |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl), N_c = 10 | 2.36 s | **2.21 s** |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl), N_c = 30 | 2.80 s | **2.63 s** |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl), N_c = 100 | 2.91 s | **2.70 s** |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl), N_c = 300 | 2.98 s | **2.81 s** |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl), N_c = 1000 | 3.13 s | **2.93 s** |
| [Kochanczyk 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_relaxation_oscillations_kochanczyk2017/mapk_relaxation_oscillations_kochanczyk2017.bngl), N_c = 10 | 7.81 s | **6.94 s** |
| [Kochanczyk 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_relaxation_oscillations_kochanczyk2017/mapk_relaxation_oscillations_kochanczyk2017.bngl), N_c = 30 | 9.31 s | **7.97 s** |
| [Kochanczyk 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_relaxation_oscillations_kochanczyk2017/mapk_relaxation_oscillations_kochanczyk2017.bngl), N_c = 100 | 11.6 s | **9.91 s** |
| [Kochanczyk 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_relaxation_oscillations_kochanczyk2017/mapk_relaxation_oscillations_kochanczyk2017.bngl), N_c = 300 | 15.9 s | **15.3 s** |
| [Kochanczyk 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_relaxation_oscillations_kochanczyk2017/mapk_relaxation_oscillations_kochanczyk2017.bngl), N_c = 1000 | 33.2 s | **33.0 s** |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl), N_c = 10 | **2.33 s** | 2.37 s |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl), N_c = 30 | **3.36 s** | 3.41 s |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl), N_c = 100 | 6.16 s | **6.04 s** |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl), N_c = 300 | 10.1 s | **8.93 s** |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl), N_c = 1000 | 28.0 s | **27.4 s** |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl), N_c = 10 | **8.34 s** | 13.5 s |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl), N_c = 30 | **14.9 s** | 19.9 s |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl), N_c = 100 | **14.7 s** | 20.1 s |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl), N_c = 300 | **15.3 s** | 19.8 s |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl), N_c = 1000 | **14.8 s** | 19.9 s |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl), N_c = 10 | 41.2 s | **27.4 s** |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl), N_c = 30 | 53.0 s | **32.4 s** |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl), N_c = 100 | 56.3 s | **34.3 s** |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl), N_c = 300 | 1.03 min | **38.6 s** |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl), N_c = 1000 | 1.30 min | **48.8 s** |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007_benchmark.bngl), N_c = 10 | 1.62 min | **1.60 min** |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007_benchmark.bngl), N_c = 30 | 1.63 min | **1.61 min** |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007_benchmark.bngl), N_c = 100 | 1.62 min | **1.60 min** |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007_benchmark.bngl), N_c = 300 | 1.61 min | **1.61 min** |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007_benchmark.bngl), N_c = 1000 | **1.62 min** | 1.63 min |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl), N_c = 10 | 12.3 s | **11.8 s** |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl), N_c = 30 | 12.2 s | **12.0 s** |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl), N_c = 100 | 12.1 s | **12.0 s** |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl), N_c = 300 | **12.2 s** | 12.6 s |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl), N_c = 1000 | 12.2 s | **12.1 s** |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl), N_c = 10 | **18.3 s** | 19.9 s |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl), N_c = 30 | 26.4 s | **25.5 s** |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl), N_c = 100 | 43.9 s | **34.9 s** |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl), N_c = 300 | 1.17 min | **49.5 s** |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl), N_c = 1000 | 1.90 min | **1.22 min** |
| **BNGsim speedup** |  | **0.97×** [0.61×, 3.4×]<br><sub>faster on 15 of 50</sub> |

</details>

BioNetGen 2 (run_network) cannot keep a model loaded between runs: each of its runs starts the program again or reads the model file again, as its users run it, and its repeat-run time includes that.

Each line is one model at one population level N_c, both simulators running PSA at that level; a time is compared only where the two simulators' answers agreed.


### sens-net: forward sensitivities of .net networks

This suite tests forward sensitivity analysis of reaction networks (.net files) that BioNetGen generates from published BNGL models. This method computes the derivatives of a model's solution with respect to its parameters by solving extra equations along with the model. Sensitivities are computed for every independent parameter (auto) and, where the original study fitted fewer than 10 parameters, separately for those (fitted). Full record: [bngsim-0.21.0-9396728b2e36](sens-net/bngsim-0.21.0-9396728b2e36/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per run:

| model | BNGsim | BioNetGen 2 (run_network) | COPASI | AMICI |
|---|--:|--:|--:|--:|
| [Jaruszewicz-Blonska 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Jaruszewicz-Blonska-2023/reduced_onoff/reduced_onoff.bngl) | **15.3 ms** | 254 ms | wrong answer | 31.3 ms |
| [Erickson 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/igf1r_ligand_binding_erickson2019/igf1r_ligand_binding_erickson2019.bngl) | **11.0 ms** | 232 ms | crash | 28.2 ms |
| [Erickson 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/igf1r_ligand_binding_erickson2019/igf1r_ligand_binding_erickson2019.bngl) | **8.34 ms** | 189 ms | wrong answer | 30.3 ms |
| [Kirsch 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/p38atf2_binding/p38atf2_binding.bngl) | **68.2 ms** | 1.18 s | – | 113 ms |
| [Kirsch 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/p38atf2_binding/p38atf2_binding.bngl) | **20.0 ms** | 227 ms | – | 41.6 ms |
| [Salazar-Cavazos 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/multisite_egfr_phosphorylation_salazarcavazos2020/multisite_egfr_phosphorylation_salazarcavazos2020.bngl) | **187 ms** | 3.60 s | too slow | 652 ms |
| [Salazar-Cavazos 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/multisite_egfr_phosphorylation_salazarcavazos2020/multisite_egfr_phosphorylation_salazarcavazos2020.bngl) | **58.6 ms** | 897 ms | wrong answer | 275 ms |
| [Rukhlenko 2022 (SKMEL-133)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_skmel133_bmra_exact/cstar_skmel133_bmra_exact.bngl) | **370 ms** | 9.05 s | – | 576 ms |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | **137 ms** | 3.71 s | too slow | 222 ms |
| [Rukhlenko 2022 (TrkA)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trka/cstar_trka.bngl) | **3.04 s** | 39.9 s | – | 3.35 s |
| [Rukhlenko 2022 (TrkA)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trka/cstar_trka.bngl) | **326 ms** | 3.55 s | – | 671 ms |
| [Rukhlenko 2022 (TrkB)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trkb/cstar_trkb.bngl) | **6.04 s** | 1.53 min | – | 6.72 s |
| [Rukhlenko 2022 (TrkB)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trkb/cstar_trkb.bngl) | **640 ms** | 8.03 s | – | 1.30 s |
| [Lang 2024](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/cell_cycle_oscillator_lang2024/cell_cycle_oscillator_lang2024_fitted.bngl) | **8.67 s** | 1.93 min | too slow | did not converge |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl) | **5.67 s** | 2.83 min | too slow | 19.4 s |
| **BNGsim speedup** |  | **17×** [11×, 30×]<br><sub>faster on 15 of 15; time estimated from plain runs</sub> | no time to compare<br><sub>4 too slow, 1 crash, 3 wrong answer</sub> | **2.1×** [1.1×, 4.7×]<br><sub>faster on 14 of 14; 1 did not converge</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one run</summary>

| model | BNGsim | BioNetGen 2 (run_network) | COPASI | AMICI |
|---|--:|--:|--:|--:|
| [Jaruszewicz-Blonska 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Jaruszewicz-Blonska-2023/reduced_onoff/reduced_onoff.bngl) | 2.72 s | **1.19 s** | wrong answer | 32.9 s |
| [Erickson 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/igf1r_ligand_binding_erickson2019/igf1r_ligand_binding_erickson2019.bngl) | 4.54 s | **1.50 s** | crash | 29.2 s |
| [Erickson 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/igf1r_ligand_binding_erickson2019/igf1r_ligand_binding_erickson2019.bngl) | 3.97 s | **1.23 s** | wrong answer | 29.9 s |
| [Kirsch 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/p38atf2_binding/p38atf2_binding.bngl) | 4.33 s | **3.12 s** | – | 30.9 s |
| [Kirsch 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/p38atf2_binding/p38atf2_binding.bngl) | 4.38 s | **1.63 s** | – | 31.4 s |
| [Salazar-Cavazos 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/multisite_egfr_phosphorylation_salazarcavazos2020/multisite_egfr_phosphorylation_salazarcavazos2020.bngl) | 15.1 s | **5.60 s** | too slow | 48.7 s |
| [Salazar-Cavazos 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/multisite_egfr_phosphorylation_salazarcavazos2020/multisite_egfr_phosphorylation_salazarcavazos2020.bngl) | 15.2 s | **2.96 s** | wrong answer | 48.7 s |
| [Rukhlenko 2022 (SKMEL-133)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_skmel133_bmra_exact/cstar_skmel133_bmra_exact.bngl) | **7.95 s** | 10.8 s | – | 50.1 s |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | 15.2 s | **7.18 s** | too slow | 55.4 s |
| [Rukhlenko 2022 (TrkA)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trka/cstar_trka.bngl) | **18.7 s** | 44.4 s | – | 55.5 s |
| [Rukhlenko 2022 (TrkA)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trka/cstar_trka.bngl) | 15.6 s | **5.70 s** | – | 49.7 s |
| [Rukhlenko 2022 (TrkB)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trkb/cstar_trkb.bngl) | **19.1 s** | 1.59 min | – | 1.18 min |
| [Rukhlenko 2022 (TrkB)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trkb/cstar_trkb.bngl) | 15.0 s | **10.5 s** | – | 1.10 min |
| [Lang 2024](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/cell_cycle_oscillator_lang2024/cell_cycle_oscillator_lang2024_fitted.bngl) | **19.6 s** | 2.00 min | too slow | did not converge |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl) | **52.3 s** | 2.96 min | too slow | 5.34 min |
| **BNGsim speedup** |  | **0.47×** [0.19×, 6.1×]<br><sub>faster on 5 of 15; time estimated from plain runs</sub> | no time to compare<br><sub>4 too slow, 1 crash, 3 wrong answer</sub> | **5.2×** [3.0×, 12×]<br><sub>faster on 14 of 14; 1 did not converge</sub> |

</details>

BioNetGen 2 (run_network) cannot keep a model loaded between runs: each of its runs starts the program again or reads the model file again, as its users run it, and its repeat-run time includes that.

BioNetGen 2 (run_network) has no forward sensitivities of its own here, so its time is that of central finite differences: 2N of its plain runs for N parameters, which is how its users get the same derivatives.


### sens-net: gradient of a log-likelihood, .net networks

This suite tests forward sensitivity analysis of reaction networks (.net files) that BioNetGen generates from published BNGL models. This method computes the derivatives of a model's solution with respect to its parameters by solving extra equations along with the model. Sensitivities are computed for every independent parameter (auto) and, where the original study fitted fewer than 10 parameters, separately for those (fitted). Full record: [bngsim-0.21.0-9396728b2e36](sens-net/bngsim-0.21.0-9396728b2e36/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per run:

| model | BNGsim | AMICI |
|---|--:|--:|
| [Jaruszewicz-Blonska 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Jaruszewicz-Blonska-2023/reduced_onoff/reduced_onoff.bngl) | **15.4 ms** | 38.9 ms |
| [Erickson 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/igf1r_ligand_binding_erickson2019/igf1r_ligand_binding_erickson2019.bngl) | **11.2 ms** | 60.3 ms |
| [Erickson 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/igf1r_ligand_binding_erickson2019/igf1r_ligand_binding_erickson2019.bngl) | **8.74 ms** | 90.6 ms |
| [Kirsch 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/p38atf2_binding/p38atf2_binding.bngl) | 68.3 ms | **67.5 ms** |
| [Kirsch 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/p38atf2_binding/p38atf2_binding.bngl) | **20.0 ms** | 66.4 ms |
| [Salazar-Cavazos 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/multisite_egfr_phosphorylation_salazarcavazos2020/multisite_egfr_phosphorylation_salazarcavazos2020.bngl) | **188 ms** | 1.04 s |
| [Salazar-Cavazos 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/multisite_egfr_phosphorylation_salazarcavazos2020/multisite_egfr_phosphorylation_salazarcavazos2020.bngl) | **59.3 ms** | 1.10 s |
| [Rukhlenko 2022 (SKMEL-133)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_skmel133_bmra_exact/cstar_skmel133_bmra_exact.bngl) | **375 ms** | 1.69 s |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | **137 ms** | 2.09 s |
| [Rukhlenko 2022 (TrkA)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trka/cstar_trka.bngl) | – | unsupported |
| [Rukhlenko 2022 (TrkA)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trka/cstar_trka.bngl) | – | unsupported |
| [Rukhlenko 2022 (TrkB)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trkb/cstar_trkb.bngl) | – | unsupported |
| [Rukhlenko 2022 (TrkB)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trkb/cstar_trkb.bngl) | – | unsupported |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl) | **5.68 s** | 5.98 s |
| **BNGsim speedup** |  | **4.9×** [0.99×, 19×]<br><sub>faster on 9 of 10; times not checked for correctness</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one run</summary>

| model | BNGsim | AMICI |
|---|--:|--:|
| [Jaruszewicz-Blonska 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Jaruszewicz-Blonska-2023/reduced_onoff/reduced_onoff.bngl) | **2.71 s** | 32.9 s |
| [Erickson 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/igf1r_ligand_binding_erickson2019/igf1r_ligand_binding_erickson2019.bngl) | **4.47 s** | 29.2 s |
| [Erickson 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/igf1r_ligand_binding_erickson2019/igf1r_ligand_binding_erickson2019.bngl) | **3.90 s** | 30.0 s |
| [Kirsch 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/p38atf2_binding/p38atf2_binding.bngl) | **4.42 s** | 30.9 s |
| [Kirsch 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/p38atf2_binding/p38atf2_binding.bngl) | **4.37 s** | 31.5 s |
| [Salazar-Cavazos 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/multisite_egfr_phosphorylation_salazarcavazos2020/multisite_egfr_phosphorylation_salazarcavazos2020.bngl) | **15.1 s** | 49.0 s |
| [Salazar-Cavazos 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/multisite_egfr_phosphorylation_salazarcavazos2020/multisite_egfr_phosphorylation_salazarcavazos2020.bngl) | **15.2 s** | 49.5 s |
| [Rukhlenko 2022 (SKMEL-133)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_skmel133_bmra_exact/cstar_skmel133_bmra_exact.bngl) | **7.87 s** | 51.1 s |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | **15.2 s** | 57.2 s |
| [Rukhlenko 2022 (TrkA)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trka/cstar_trka.bngl) | – | unsupported |
| [Rukhlenko 2022 (TrkA)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trka/cstar_trka.bngl) | – | unsupported |
| [Rukhlenko 2022 (TrkB)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trkb/cstar_trkb.bngl) | – | unsupported |
| [Rukhlenko 2022 (TrkB)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trkb/cstar_trkb.bngl) | – | unsupported |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl) | **52.4 s** | 5.11 min |
| **BNGsim speedup** |  | **6.5×** [3.2×, 12×]<br><sub>faster on 10 of 10; times not checked for correctness</sub> |

</details>

AMICI computes the gradient by its adjoint method; BNGsim computes it from its forward sensitivities.


### ode-antimony: ODE simulation of Antimony models

This suite tests ODE simulation of Antimony files converted from ode-net and ode-sbml models. Each model has two tests: BNGsim on the Antimony file against BNGsim on the original file (self-consistency), and BNGsim against the reference simulators (with references). Full record: [bngsim-0.21.0-9396728b2e36](ode-antimony/bngsim-0.21.0-9396728b2e36/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per run:

| model | BNGsim | libRoadRunner | COPASI | AMICI |
|---|--:|--:|--:|--:|
| [Lang 2024](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/cell_cycle_oscillator_lang2024/cell_cycle_oscillator_lang2024.bngl) | 5.75 ms | **4.86 ms** | 54.1 ms | 10.0 ms |
| [Pappalardo 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000666/BIOMD0000000666_url.xml) | 8.99 ms | **8.64 ms** | crash | 17.8 ms |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl) | **8.04 ms** | 11.6 ms | 283 ms | 22.2 ms |
| [Hat 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000943/Hat2016.xml) | 13.4 ms | **10.5 ms** | 105 ms | 18.8 ms |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | **9.26 ms** | 15.7 ms | 566 ms | 14.6 ms |
| [Gianì 2019](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000883/Giani2019.xml) | 10.2 ms | **7.72 ms** | 88.2 ms | 12.2 ms |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl) | **260 ms** | 640 ms | 3.93 s | 1.29 s |
| [Nishio 2008](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000571/BIOMD0000000571_url.xml) | 8.33 ms | **7.06 ms** | 112 ms | 12.8 ms |
| [Fröhlich 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_adaptive_resistance_frohlich2023/mapk_adaptive_resistance_frohlich2023_preeq.bngl) | **1.75 s** | 24.2 s | 23.6 min | too slow |
| [Ouzounoglou 2014](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000559/BIOMD0000000559_url.xml) | **2.74 ms** | 5.47 ms | 104 ms | 23.8 ms |
| **BNGsim speedup** |  | **1.2×** [0.76×, 14×]<br><sub>faster on 5 of 10</sub> | **15×** [7.8×, 808×]<br><sub>faster on 9 of 9; 1 crash</sub> | **1.7×** [1.2×, 8.7×]<br><sub>faster on 9 of 9; 1 too slow</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one run</summary>

| model | BNGsim | libRoadRunner | COPASI | AMICI |
|---|--:|--:|--:|--:|
| [Lang 2024](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/cell_cycle_oscillator_lang2024/cell_cycle_oscillator_lang2024.bngl) | 1.05 s | **729 ms** | 870 ms | 27.8 s |
| [Pappalardo 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000666/BIOMD0000000666_url.xml) | 986 ms | **271 ms** | crash | 32.9 s |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl) | 5.23 s | **2.97 s** | 3.63 s | 39.8 s |
| [Hat 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000943/Hat2016.xml) | 2.02 s | **388 ms** | 762 ms | 30.0 s |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | 10.6 s | **5.60 s** | 6.18 s | 1.01 min |
| [Gianì 2019](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000883/Giani2019.xml) | 1.07 s | **299 ms** | 865 ms | 30.9 s |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl) | 39.0 s | **32.6 s** | 35.4 s | 4.93 min |
| [Nishio 2008](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000571/BIOMD0000000571_url.xml) | 2.22 s | **398 ms** | 804 ms | 33.3 s |
| [Fröhlich 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_adaptive_resistance_frohlich2023/mapk_adaptive_resistance_frohlich2023_preeq.bngl) | **3.97 min** | 7.47 min | 31.4 min | too slow |
| [Ouzounoglou 2014](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000559/BIOMD0000000559_url.xml) | 1.48 s | **305 ms** | 959 ms | 31.9 s |
| **BNGsim speedup** |  | **0.38×** [0.18×, 1.9×]<br><sub>faster on 1 of 10</sub> | **0.69×** [0.36×, 7.9×]<br><sub>faster on 1 of 9; 1 crash</sub> | **15×** [5.7×, 33×]<br><sub>faster on 9 of 9; 1 too slow</sub> |

</details>


### sens-sbml: forward sensitivities of SBML models

This suite tests forward sensitivity analysis of SBML models from the PEtab benchmark collection. Full record: [bngsim-0.21.0-9396728b2e36](sens-sbml/bngsim-0.21.0-9396728b2e36/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per run:

| model | BNGsim | libRoadRunner | AMICI |
|---|--:|--:|--:|
| [Armistead 2024](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Armistead_CellDeathDis2024/model_Armistead_CellDeathDis2024.xml) | **8.37 ms** | 26.7 ms | 17.6 ms |
| [Boehm 2014](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Boehm_JProteomeRes2014/model_Boehm_JProteomeRes2014.xml) | **6.24 ms** | 12.6 ms | 15.1 ms |
| [Sneyd 2002](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Sneyd_PNAS2002/model_Sneyd_PNAS2002.xml) | **46.9 ms** | 137 ms | 80.8 ms |
| [Fujita 2010](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Fujita_SciSignal2010/model_Fujita_SciSignal2010.xml) | **72.1 ms** | 158 ms | 157 ms |
| [Raia 2011](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Raia_CancerResearch2011/model_Raia_CancerResearch2011.xml) | **60.2 ms** | 152 ms | 131 ms |
| [Giordano 2020](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Giordano_Nature2020/model_Giordano_Nature2020.xml) | 52.9 ms | 131 ms | **30.7 ms** |
| [Zheng 2012](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Zheng_PNAS2012/model_Zheng_PNAS2012.xml) | **56.7 ms** | 170 ms | 68.1 ms |
| [Bachmann 2011](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Bachmann_MSB2011/model_Bachmann_MSB2011.xml) | **1.08 s** | 1.74 s | 1.25 s |
| [Smith 2013](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Smith_BMCSystBiol2013/model_Smith_BMCSystBiol2013.xml) | 14.2 s | 11.4 s | **6.62 s** |
| [Lucarelli 2018](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Lucarelli_CellSystems2018/model_Lucarelli_CellSystems2018.xml) | **1.12 s** | 3.14 s | 1.68 s |
| **BNGsim speedup** |  | **2.5×** [0.80×, 3.2×]<br><sub>faster on 9 of 10; time estimated from plain runs</sub> | **1.6×** [0.47×, 2.4×]<br><sub>faster on 8 of 10</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one run</summary>

| model | BNGsim | libRoadRunner | AMICI |
|---|--:|--:|--:|
| [Armistead 2024](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Armistead_CellDeathDis2024/model_Armistead_CellDeathDis2024.xml) | 692 ms | **116 ms** | 29.2 s |
| [Boehm 2014](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Boehm_JProteomeRes2014/model_Boehm_JProteomeRes2014.xml) | 805 ms | **69.6 ms** | 31.3 s |
| [Sneyd 2002](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Sneyd_PNAS2002/model_Sneyd_PNAS2002.xml) | 2.11 s | **404 ms** | 29.4 s |
| [Fujita 2010](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Fujita_SciSignal2010/model_Fujita_SciSignal2010.xml) | 960 ms | **498 ms** | 40.4 s |
| [Raia 2011](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Raia_CancerResearch2011/model_Raia_CancerResearch2011.xml) | 861 ms | **480 ms** | 30.0 s |
| [Giordano 2020](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Giordano_Nature2020/model_Giordano_Nature2020.xml) | 2.60 s | **272 ms** | 35.5 s |
| [Zheng 2012](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Zheng_PNAS2012/model_Zheng_PNAS2012.xml) | 2.42 s | **307 ms** | 31.2 s |
| [Bachmann 2011](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Bachmann_MSB2011/model_Bachmann_MSB2011.xml) | **3.31 s** | 4.08 s | 35.3 s |
| [Smith 2013](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Smith_BMCSystBiol2013/model_Smith_BMCSystBiol2013.xml) | 28.1 s | **13.9 s** | 56.3 s |
| [Lucarelli 2018](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Lucarelli_CellSystems2018/model_Lucarelli_CellSystems2018.xml) | 3.30 s | **3.25 s** | 46.4 s |
| **BNGsim speedup** |  | **0.31×** [0.086×, 1.2×]<br><sub>faster on 1 of 10; time estimated from plain runs</sub> | **14×** [2.0×, 42×]<br><sub>faster on 10 of 10</sub> |

</details>

libRoadRunner has no forward sensitivities of its own here, so its time is that of central finite differences: 2N of its plain runs for N parameters, which is how its users get the same derivatives.


### nf-xml-aggregation: network-free simulation of aggregation models (RuleMonkey in BNGsim)

This suite tests network-free simulation of multivalent aggregation models, read from the BioNetGen XML files generated from published BNGL models. Network-free simulation applies the rules of a model directly, without generating its reaction network. Each model is tested with both of BNGsim's network-free methods: nf_reject, which uses the NFsim code built into BNGsim, and nf_exact, which uses the built-in RuleMonkey code. Full record: [bngsim-0.21.0-9396728b2e36](nf-xml-aggregation/bngsim-0.21.0-9396728b2e36/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per trajectory:

| model | BNGsim (RuleMonkey) | BioNetGen 2 (NFsim) |
|---|--:|--:|
| [Goldstein 1980](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_heterogeneity_goldstein1980/blbr_heterogeneity_goldstein1980.bngl) | **278 ms** | 645 ms |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007.bngl) | 14.3 s | **9.56 s** |
| [McMillan 2021](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tnf_tnfr1_sequential_binding_mcmillan2021/tnf_tnfr1_sequential_binding_mcmillan2021.bngl) | 1.35 s | **1.02 s** |
| [Macken 1982](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_solution_macken1982/tlbr_solution_macken1982.bngl) | **89.9 ms** | 417 ms |
| [Yang 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_yang2008/tlbr_yang2008.bngl) | **137 ms** | 509 ms |
| [Dembo 1978](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_dembo1978/blbr_dembo1978.bngl) | **2.00 s** | 3.31 s |
| [Posner 1995](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_rings_posner1995/blbr_rings_posner1995.bngl) | **5.82 s** | 7.43 s |
| [Monine 2010](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_steric_monine2010/tlbr_steric_monine2010.bngl) | **1.00 s** | 5.40 s |
| [Posner 2004](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_cooperativity_posner2004/blbr_cooperativity_posner2004.bngl) | **997 ms** | 1.17 s |
| [Mitra 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/egfr_oligomerization_mitra2019/egfr_oligomerization_mitra2019.bngl) | 46.7 s | **31.2 s** |
| **BNGsim speedup** |  | **1.5×** [0.67×, 5.4×]<br><sub>faster on 7 of 10</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one ensemble of trajectories</summary>

| model | BNGsim (RuleMonkey) | BioNetGen 2 (NFsim) |
|---|--:|--:|
| [Goldstein 1980](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_heterogeneity_goldstein1980/blbr_heterogeneity_goldstein1980.bngl) | **6.51 s** | 11.8 s |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007.bngl) | 29.4 s | **18.6 s** |
| [McMillan 2021](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tnf_tnfr1_sequential_binding_mcmillan2021/tnf_tnfr1_sequential_binding_mcmillan2021.bngl) | 28.3 s | **20.7 s** |
| [Macken 1982](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_solution_macken1982/tlbr_solution_macken1982.bngl) | **2.70 s** | 8.27 s |
| [Yang 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_yang2008/tlbr_yang2008.bngl) | **4.09 s** | 10.2 s |
| [Dembo 1978](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_dembo1978/blbr_dembo1978.bngl) | **21.1 s** | 33.0 s |
| [Posner 1995](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_rings_posner1995/blbr_rings_posner1995.bngl) | **29.8 s** | 37.0 s |
| [Monine 2010](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_steric_monine2010/tlbr_steric_monine2010.bngl) | **11.9 s** | 53.7 s |
| [Posner 2004](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_cooperativity_posner2004/blbr_cooperativity_posner2004.bngl) | **21.5 s** | 23.2 s |
| [Mitra 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/egfr_oligomerization_mitra2019/egfr_oligomerization_mitra2019.bngl) | 1.60 min | **1.04 min** |
| **BNGsim speedup** |  | **1.4×** [0.63×, 4.5×]<br><sub>faster on 7 of 10</sub> |

</details>

BioNetGen 2 (NFsim) is the standalone NFsim program, run the way its users run it: BNG2.pl starts it as a new process for each trajectory, so its time includes that start-up. BNGsim's two methods run in the same process throughout.


### nf-xml-aggregation: network-free simulation of aggregation models (NFsim built into BNGsim)

This suite tests network-free simulation of multivalent aggregation models, read from the BioNetGen XML files generated from published BNGL models. Network-free simulation applies the rules of a model directly, without generating its reaction network. Each model is tested with both of BNGsim's network-free methods: nf_reject, which uses the NFsim code built into BNGsim, and nf_exact, which uses the built-in RuleMonkey code. Full record: [bngsim-0.21.0-9396728b2e36](nf-xml-aggregation/bngsim-0.21.0-9396728b2e36/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per trajectory:

| model | BNGsim (NFsim) | BioNetGen 2 (NFsim) |
|---|--:|--:|
| [Goldstein 1980](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_heterogeneity_goldstein1980/blbr_heterogeneity_goldstein1980.bngl) | **218 ms** | 660 ms |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007.bngl) | **9.07 s** | 9.35 s |
| [McMillan 2021](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tnf_tnfr1_sequential_binding_mcmillan2021/tnf_tnfr1_sequential_binding_mcmillan2021.bngl) | **835 ms** | 1.03 s |
| [Macken 1982](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_solution_macken1982/tlbr_solution_macken1982.bngl) | **123 ms** | 424 ms |
| [Yang 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_yang2008/tlbr_yang2008.bngl) | **214 ms** | 528 ms |
| [Dembo 1978](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_dembo1978/blbr_dembo1978.bngl) | **2.93 s** | 3.31 s |
| [Posner 1995](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_rings_posner1995/blbr_rings_posner1995.bngl) | 7.83 s | **7.49 s** |
| [Monine 2010](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_steric_monine2010/tlbr_steric_monine2010.bngl) | **3.78 s** | 5.38 s |
| [Posner 2004](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_cooperativity_posner2004/blbr_cooperativity_posner2004.bngl) | **963 ms** | 1.16 s |
| [Mitra 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/egfr_oligomerization_mitra2019/egfr_oligomerization_mitra2019.bngl) | 39.4 s | **31.2 s** |
| **BNGsim speedup** |  | **1.2×** [0.79×, 3.4×]<br><sub>faster on 8 of 10</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one ensemble of trajectories</summary>

| model | BNGsim (NFsim) | BioNetGen 2 (NFsim) |
|---|--:|--:|
| [Goldstein 1980](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_heterogeneity_goldstein1980/blbr_heterogeneity_goldstein1980.bngl) | **5.27 s** | 11.9 s |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007.bngl) | 18.8 s | **18.5 s** |
| [McMillan 2021](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tnf_tnfr1_sequential_binding_mcmillan2021/tnf_tnfr1_sequential_binding_mcmillan2021.bngl) | **18.3 s** | 20.7 s |
| [Macken 1982](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_solution_macken1982/tlbr_solution_macken1982.bngl) | **3.14 s** | 13.1 s |
| [Yang 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_yang2008/tlbr_yang2008.bngl) | **5.24 s** | 10.0 s |
| [Dembo 1978](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_dembo1978/blbr_dembo1978.bngl) | **29.9 s** | 33.3 s |
| [Posner 1995](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_rings_posner1995/blbr_rings_posner1995.bngl) | 42.9 s | **36.8 s** |
| [Monine 2010](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_steric_monine2010/tlbr_steric_monine2010.bngl) | **39.8 s** | 53.7 s |
| [Posner 2004](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_cooperativity_posner2004/blbr_cooperativity_posner2004.bngl) | **20.6 s** | 23.2 s |
| [Mitra 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/egfr_oligomerization_mitra2019/egfr_oligomerization_mitra2019.bngl) | 1.35 min | **1.03 min** |
| **BNGsim speedup** |  | **1.1×** [0.76×, 4.2×]<br><sub>faster on 7 of 10</sub> |

</details>

BioNetGen 2 (NFsim) is the standalone NFsim program, run the way its users run it: BNG2.pl starts it as a new process for each trajectory, so its time includes that start-up. BNGsim's two methods run in the same process throughout.


### nf-xml-signaling: network-free simulation of signaling models (RuleMonkey in BNGsim)

This suite tests network-free simulation of signaling and gene circuit models, read from the BioNetGen XML files generated from published BNGL models. Each model is tested with both of BNGsim's network-free methods: nf_reject, which uses the NFsim code built into BNGsim, and nf_exact, which uses the built-in RuleMonkey code. Full record: [bngsim-0.21.0-9396728b2e36](nf-xml-signaling/bngsim-0.21.0-9396728b2e36/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per trajectory:

| model | BNGsim (RuleMonkey) | BioNetGen 2 (NFsim) |
|---|--:|--:|
| [Dushek 2011](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/membrane_anchored_multisite_phosphorylation_dushek2011/membrane_anchored_multisite_phosphorylation_dushek2011.bngl) | **31.6 ms** | 586 ms |
| [Cortes 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/lambda_switch_cortes2017/lambda_switch_cortes2017_pergenome.bngl) | 1.12 s | **933 ms** |
| [Arkin 1998](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e511c4acb367898758dc7794ed89157428d73cb9/models/lambda_switch_arkin1998/lambda_switch_arkin1998_fullcircuit_exact.bngl) | **3.81 s** | 5.26 s |
| [Dolan 2015](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/dc5c8a028485c8fcd206d26a667f166a40cccd92/models/p53_nhej_dolan2015/p53_nhej_dolan2015.bngl) | **12.8 s** | 30.1 s |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl) | 19.8 s | **11.3 s** |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl) | **851 ms** | 918 ms |
| [Michalski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/camkii_holoenzyme_activation_michalski2012/camkii_holoenzyme_activation_michalski2012_nfsim.bngl) | **96.3 ms** | 453 ms |
| [Chylek 2014](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_chylek2014/tcr_signaling_chylek2014.bngl) | 24.3 s | **17.4 s** |
| [Creamer 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/erbb_receptor_signaling_creamer2012/erbb_receptor_signaling_creamer2012.bngl) | 26.9 s | **20.7 s** |
| **BNGsim speedup** |  | **1.1×** [0.57×, 19×]<br><sub>faster on 5 of 9</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one ensemble of trajectories</summary>

| model | BNGsim (RuleMonkey) | BioNetGen 2 (NFsim) |
|---|--:|--:|
| [Dushek 2011](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/membrane_anchored_multisite_phosphorylation_dushek2011/membrane_anchored_multisite_phosphorylation_dushek2011.bngl) | **3.89 s** | 1.05 min |
| [Cortes 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/lambda_switch_cortes2017/lambda_switch_cortes2017_pergenome.bngl) | 23.4 s | **18.7 s** |
| [Arkin 1998](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e511c4acb367898758dc7794ed89157428d73cb9/models/lambda_switch_arkin1998/lambda_switch_arkin1998_fullcircuit_exact.bngl) | **12.6 s** | 15.5 s |
| [Dolan 2015](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/dc5c8a028485c8fcd206d26a667f166a40cccd92/models/p53_nhej_dolan2015/p53_nhej_dolan2015.bngl) | **20.5 s** | 30.4 s |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl) | 20.3 s | **11.2 s** |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl) | 5.72 s | **4.54 s** |
| [Michalski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/camkii_holoenzyme_activation_michalski2012/camkii_holoenzyme_activation_michalski2012_nfsim.bngl) | **3.47 s** | 8.92 s |
| [Chylek 2014](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_chylek2014/tcr_signaling_chylek2014.bngl) | 25.8 s | **17.2 s** |
| [Creamer 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/erbb_receptor_signaling_creamer2012/erbb_receptor_signaling_creamer2012.bngl) | 33.2 s | **20.5 s** |
| **BNGsim speedup** |  | **0.80×** [0.55×, 16×]<br><sub>faster on 4 of 9</sub> |

</details>

BioNetGen 2 (NFsim) is the standalone NFsim program, run the way its users run it: BNG2.pl starts it as a new process for each trajectory, so its time includes that start-up. BNGsim's two methods run in the same process throughout.


### nf-xml-signaling: network-free simulation of signaling models (NFsim built into BNGsim)

This suite tests network-free simulation of signaling and gene circuit models, read from the BioNetGen XML files generated from published BNGL models. Each model is tested with both of BNGsim's network-free methods: nf_reject, which uses the NFsim code built into BNGsim, and nf_exact, which uses the built-in RuleMonkey code. Full record: [bngsim-0.21.0-9396728b2e36](nf-xml-signaling/bngsim-0.21.0-9396728b2e36/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per trajectory:

| model | BNGsim (NFsim) | BioNetGen 2 (NFsim) |
|---|--:|--:|
| [Dushek 2011](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/membrane_anchored_multisite_phosphorylation_dushek2011/membrane_anchored_multisite_phosphorylation_dushek2011.bngl) | **81.6 ms** | 534 ms |
| [Cortes 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/lambda_switch_cortes2017/lambda_switch_cortes2017_pergenome.bngl) | **784 ms** | 937 ms |
| [Arkin 1998](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e511c4acb367898758dc7794ed89157428d73cb9/models/lambda_switch_arkin1998/lambda_switch_arkin1998_fullcircuit_exact.bngl) | **5.04 s** | 5.20 s |
| [Dolan 2015](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/dc5c8a028485c8fcd206d26a667f166a40cccd92/models/p53_nhej_dolan2015/p53_nhej_dolan2015.bngl) | **1.59 s** | 30.2 s |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl) | **11.0 s** | 11.3 s |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl) | **637 ms** | 913 ms |
| [Michalski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/camkii_holoenzyme_activation_michalski2012/camkii_holoenzyme_activation_michalski2012_nfsim.bngl) | **177 ms** | 453 ms |
| [Chylek 2014](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_chylek2014/tcr_signaling_chylek2014.bngl) | 18.5 s | **17.4 s** |
| [Creamer 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/erbb_receptor_signaling_creamer2012/erbb_receptor_signaling_creamer2012.bngl) | 21.6 s | **21.1 s** |
| **BNGsim speedup** |  | **1.2×** [0.94×, 19×]<br><sub>faster on 7 of 9</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one ensemble of trajectories</summary>

| model | BNGsim (NFsim) | BioNetGen 2 (NFsim) |
|---|--:|--:|
| [Dushek 2011](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/membrane_anchored_multisite_phosphorylation_dushek2011/membrane_anchored_multisite_phosphorylation_dushek2011.bngl) | **8.79 s** | 51.0 s |
| [Cortes 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/lambda_switch_cortes2017/lambda_switch_cortes2017_pergenome.bngl) | **16.5 s** | 18.7 s |
| [Arkin 1998](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e511c4acb367898758dc7794ed89157428d73cb9/models/lambda_switch_arkin1998/lambda_switch_arkin1998_fullcircuit_exact.bngl) | 16.4 s | **15.5 s** |
| [Dolan 2015](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/dc5c8a028485c8fcd206d26a667f166a40cccd92/models/p53_nhej_dolan2015/p53_nhej_dolan2015.bngl) | **10.3 s** | 29.9 s |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl) | 11.5 s | **11.4 s** |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl) | 4.70 s | **4.56 s** |
| [Michalski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/camkii_holoenzyme_activation_michalski2012/camkii_holoenzyme_activation_michalski2012_nfsim.bngl) | **4.59 s** | 9.06 s |
| [Chylek 2014](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_chylek2014/tcr_signaling_chylek2014.bngl) | 20.4 s | **17.4 s** |
| [Creamer 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/erbb_receptor_signaling_creamer2012/erbb_receptor_signaling_creamer2012.bngl) | 26.6 s | **20.7 s** |
| **BNGsim speedup** |  | **0.99×** [0.78×, 5.8×]<br><sub>faster on 4 of 9</sub> |

</details>

BioNetGen 2 (NFsim) is the standalone NFsim program, run the way its users run it: BNG2.pl starts it as a new process for each trajectory, so its time includes that start-up. BNGsim's two methods run in the same process throughout.


## Sweeps

A sweep compares BNGsim with another simulator, or compares two settings of BNGsim, on every model in a large collection (a corpus), such as BioModels. Sweeps are not counted in the totals above. In each timing figure, a point is one model on which the two answers agreed, and the axes are logarithmic. Where an axis label says start-up included, the simulator was started as a new process for each run, and its time includes that start-up. The table below the figures lists the sweeps.

**BNGsim compared with BioNetGen 2 (run_network, and NFsim).** Sweeps: bngsim-nfsim, bngsim-run_network and bngsim-run_network-ssa.

![BNGsim compared with BioNetGen 2 (run_network, and NFsim)](sweeps/figures/legacy-parity.svg)

**BNGsim compared with BioNetGen 3.** Sweeps: bngsim-bng3-net and bngsim-bng3-sbml.

![BNGsim compared with BioNetGen 3](sweeps/figures/bng3-parity.svg)

**BNGsim compared with libRoadRunner.** Sweeps: rr-antimony, rr-net and rr-sbml.

![BNGsim compared with libRoadRunner](sweeps/figures/rr-parity.svg)

**BNGsim compared with COPASI.** Sweep: copasi-sbml.

![BNGsim compared with COPASI](sweeps/figures/copasi-parity.svg)

**BNGsim compared with AMICI.** Sweeps: amici-ode-antimony, amici-ode-net, amici-ode-sbml, amici-sens-antimony, amici-sens-net and amici-sens-sbml.

![BNGsim compared with AMICI](sweeps/figures/amici-parity.svg)

**BNGsim (RuleMonkey) compared with BNGsim (NFsim) and BioNetGen 2 (NFsim).** Sweep: rm-nfsim.

![BNGsim (RuleMonkey) compared with BNGsim (NFsim) and BioNetGen 2 (NFsim)](sweeps/figures/network-free.svg)

**BNGsim's default settings compared with the alternatives.** Sweeps: settings-ode-net, settings-ode-sbml, settings-sens-net and settings-sens-sbml.

![BNGsim's default settings compared with the alternatives](sweeps/figures/settings.svg)

**Size and structure of the models in each corpus.** Sweeps: structure-biomodels, structure-bngl-nf, structure-bngl-ode, structure-bngl-ssa and structure-ssys.

![Size and structure of the models in each corpus](sweeps/figures/structure.svg)

<details><summary>The 25 sweeps behind the figures</summary>

Agree gives the number of models on which the answers agreed (the rows of the sweep's rows.csv with the outcome PASS), and timed gives the number with a time. In a settings sweep, a model is still timed when one alternative setting disagrees with the default, so timed can be larger than agree. The summary of each sweep says how it was run and gives every outcome.

| sweep | corpus (models) | agree | timed | data | figure |
|---|---|--:|--:|---|---|
| [amici-ode-antimony](sweeps/amici-ode-antimony/bngsim-0.21.0-9396728b2e36/summary.md) | ssys (117) | 116 of 117 | 116 of 117 | [rows.csv](sweeps/amici-ode-antimony/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/amici-parity.svg) |
| [amici-ode-net](sweeps/amici-ode-net/bngsim-0.21.0-9396728b2e36/summary.md) | bngl-ode (585) | 507 of 585 | 507 of 585 | [rows.csv](sweeps/amici-ode-net/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/amici-parity.svg) |
| [amici-ode-sbml](sweeps/amici-ode-sbml/bngsim-0.21.0-9396728b2e36/summary.md) | biomodels (992) | 861 of 992 | 861 of 992 | [rows.csv](sweeps/amici-ode-sbml/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/amici-parity.svg) |
| [amici-sens-antimony](sweeps/amici-sens-antimony/bngsim-0.21.0-9396728b2e36/summary.md) | ssys (117) | 116 of 117 | 76 of 117 | [rows.csv](sweeps/amici-sens-antimony/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/amici-parity.svg) |
| [amici-sens-net](sweeps/amici-sens-net/bngsim-0.21.0-9396728b2e36/summary.md) | bngl-ode (585) | 470 of 585 | 466 of 585 | [rows.csv](sweeps/amici-sens-net/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/amici-parity.svg) |
| [amici-sens-sbml](sweeps/amici-sens-sbml/bngsim-0.21.0-9396728b2e36/summary.md) | biomodels (992) | 794 of 992 | 785 of 992 | [rows.csv](sweeps/amici-sens-sbml/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/amici-parity.svg) |
| [bngsim-bng3-net](sweeps/bngsim-bng3-net/bngsim-0.21.0-9396728b2e36/summary.md) | bngl-ode (585) | 555 of 585 | 555 of 585 | [rows.csv](sweeps/bngsim-bng3-net/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/bng3-parity.svg) |
| [bngsim-bng3-sbml](sweeps/bngsim-bng3-sbml/bngsim-0.21.0-9396728b2e36/summary.md) | biomodels (992) | 780 of 992 | 780 of 992 | [rows.csv](sweeps/bngsim-bng3-sbml/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/bng3-parity.svg) |
| [bngsim-nfsim](sweeps/bngsim-nfsim/bngsim-0.21.0-9396728b2e36/summary.md) | bngl-nf (227) | 206 of 227 | 206 of 227 | [rows.csv](sweeps/bngsim-nfsim/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/legacy-parity.svg) |
| [bngsim-run_network](sweeps/bngsim-run_network/bngsim-0.21.0-9396728b2e36/summary.md) | bngl-ode (585) | 564 of 585 | 564 of 585 | [rows.csv](sweeps/bngsim-run_network/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/legacy-parity.svg) |
| [bngsim-run_network-ssa](sweeps/bngsim-run_network-ssa/bngsim-0.21.0-9396728b2e36/summary.md) | bngl-ssa (425) | 417 of 425 | 417 of 425 | [rows.csv](sweeps/bngsim-run_network-ssa/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/legacy-parity.svg) |
| [copasi-sbml](sweeps/copasi-sbml/bngsim-0.21.0-9396728b2e36/summary.md) | biomodels (992) | 939 of 992 | 939 of 992 | [rows.csv](sweeps/copasi-sbml/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/copasi-parity.svg) |
| [rm-nfsim](sweeps/rm-nfsim/bngsim-0.21.0-9396728b2e36/summary.md) | bngl-nf (227) | 208 of 227 | 206 of 227 | [rows.csv](sweeps/rm-nfsim/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/network-free.svg) |
| [rr-antimony](sweeps/rr-antimony/bngsim-0.21.0-9396728b2e36/summary.md) | ssys (117) | 117 of 117 | 117 of 117 | [rows.csv](sweeps/rr-antimony/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/rr-parity.svg) |
| [rr-net](sweeps/rr-net/bngsim-0.21.0-9396728b2e36/summary.md) | bngl-ode (585) | 564 of 585 | 564 of 585 | [rows.csv](sweeps/rr-net/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/rr-parity.svg) |
| [rr-sbml](sweeps/rr-sbml/bngsim-0.21.0-9396728b2e36/summary.md) | biomodels (992) | 938 of 992 | 938 of 992 | [rows.csv](sweeps/rr-sbml/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/rr-parity.svg) |
| [settings-ode-net](sweeps/settings-ode-net/bngsim-0.21.0-9396728b2e36/summary.md) | bngl-ode (585) | 568 of 585 | 571 of 585 | [rows.csv](sweeps/settings-ode-net/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/settings.svg) |
| [settings-ode-sbml](sweeps/settings-ode-sbml/bngsim-0.21.0-9396728b2e36/summary.md) | biomodels (992) | 954 of 992 | 959 of 992 | [rows.csv](sweeps/settings-ode-sbml/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/settings.svg) |
| [settings-sens-net](sweeps/settings-sens-net/bngsim-0.21.0-9396728b2e36/summary.md) | bngl-ode (585) | 543 of 585 | 547 of 585 | [rows.csv](sweeps/settings-sens-net/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/settings.svg) |
| [settings-sens-sbml](sweeps/settings-sens-sbml/bngsim-0.21.0-9396728b2e36/summary.md) | biomodels (992) | 880 of 992 | 888 of 992 | [rows.csv](sweeps/settings-sens-sbml/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/settings.svg) |
| [structure-biomodels](sweeps/structure-biomodels/bngsim-0.21.0-9396728b2e36/summary.md) | biomodels (992) | 964 of 992 | – | [rows.csv](sweeps/structure-biomodels/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/structure.svg) |
| [structure-bngl-nf](sweeps/structure-bngl-nf/bngsim-0.21.0-9396728b2e36/summary.md) | bngl-nf (227) | 226 of 227 | – | [rows.csv](sweeps/structure-bngl-nf/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/structure.svg) |
| [structure-bngl-ode](sweeps/structure-bngl-ode/bngsim-0.21.0-9396728b2e36/summary.md) | bngl-ode (585) | 567 of 585 | – | [rows.csv](sweeps/structure-bngl-ode/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/structure.svg) |
| [structure-bngl-ssa](sweeps/structure-bngl-ssa/bngsim-0.21.0-9396728b2e36/summary.md) | bngl-ssa (425) | 417 of 425 | – | [rows.csv](sweeps/structure-bngl-ssa/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/structure.svg) |
| [structure-ssys](sweeps/structure-ssys/bngsim-0.21.0-9396728b2e36/summary.md) | ssys (117) | 117 of 117 | – | [rows.csv](sweeps/structure-ssys/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/structure.svg) |

</details>

## Parameter sharding

BNGsim computes sensitivities, the derivatives of a model's solution with respect to its parameters, by solving one extra set of equations for each parameter along with the model. It can divide the parameters into groups and solve the groups in parallel, which we call parameter sharding. We checked each way of dividing the parameters against the undivided calculation on one core, and we timed it against that calculation on a whole computer. These tests run only BNGsim and are not counted in the totals above. All 8 correctness tests passed. The [full results](sharding/bngsim-0.21.0-9396728b2e36/README.md) and the data ([sharding.csv](sharding/bngsim-0.21.0-9396728b2e36/sharding.csv)) give every configuration.

**Wall-clock and CPU time of parameter sharding where it pays.** This figure shows the models for which sharding pays, that is, for which it is at least 1.5 times faster than the undivided calculation with two or more workers (parallel processes). The CPU time is summed over all workers.

![Wall-clock and CPU time of parameter sharding where it pays](sharding/figures/benefit.svg)

**Speedup and parallel efficiency of parameter sharding.** This figure shows every model, including the small ones for which sharding costs more than it saves (a speedup below 1 in panel a). Points on the dotted line show perfect scaling. For multisite_egfr_phosphorylation_salazarcavazos2020 (fitted, 6 parameters), shp2_regulation_and_function_barua2007 (auto, 22 parameters), multisite_egfr_phosphorylation_salazarcavazos2020 (auto, 24 parameters) and combinatorial_egfr_signaling_blinov2006 (auto, 43 parameters), one group on one worker, which is not sharding, was already 1.05 to 1.69 times as fast as the undivided calculation, so part of the speedup in panel a is not parallel work. Panel b measures every configuration against that one-group run.

![Speedup and parallel efficiency of parameter sharding](sharding/figures/speedup.svg)
