# Times, model by model

Every suite's times for bngsim 0.22.0, one number per cell, the fastest in each row in bold. [README.md](README.md) summarizes them, and each suite's own page (linked under its heading) has the full record: every engine's load, compile and first run, the number of timed runs and the confidence interval of each median.

How to read the speedup at the foot of each table: each number is how many times faster BNGsim was than the simulator in that column: the other simulator's time divided by BNGsim's, on the same model. **Above 1× means BNGsim was faster; below 1× means it was slower.** A cell gives the median over the suite's cases (a case is one model, or one model in one setting or at one PSA level), the lowest and highest ratios in brackets, and in how many cases BNGsim was faster. Only cases where both simulators gave a correct answer are compared. Where either one gave no usable answer (too slow, a crash, a wrong answer), the count is given after the semicolon, and those cases are not in the median. A cell also says where a time could not be checked for correctness (a whole fit, an adjoint gradient) or is an estimate (finite differences, from the simulator's plain runs).

A cell without a time says why: too slow (the simulator did not finish within its time limit), crash, did not converge, unsupported (the simulator, or our code for running it, cannot run the model faithfully), withheld (BNGsim's answer had not passed its check when the timing ran), or – (the simulator does not apply to the model). A ✗ marks the time of a wrong answer, which is never compared.

Contents: [fit-net (objective at 21 fixed points)](#fit-net-parameter-fitting-pybionetfit-with-bngsim-against-pybionetfit-with-bionetgen-2-objective-at-21-fixed-points) · [fit-net (one whole fit)](#fit-net-parameter-fitting-pybionetfit-with-bngsim-against-pybionetfit-with-bionetgen-2-one-whole-fit) · [ode-net](#ode-net-ode-simulation-of-bionetgen-networks-net) · [ode-sbml](#ode-sbml-ode-simulation-of-sbml-models) · [ssa-sbml](#ssa-sbml-exact-stochastic-simulation-ssa-of-sbml-models) · [ss-net](#ss-net-steady-states-of-net-networks) · [ss-sbml](#ss-sbml-steady-states-of-sbml-models) · [ssa-net](#ssa-net-exact-stochastic-simulation-ssa-of-net-networks) · [psa-net](#psa-net-partial-scaling-stochastic-simulation-psa-of-net-networks) · [sens-net](#sens-net-forward-sensitivities-of-net-networks) · [sens-net (gradient)](#sens-net-gradient-of-a-log-likelihood-net-networks) · [ode-antimony](#ode-antimony-ode-simulation-of-antimony-models) · [sens-sbml](#sens-sbml-forward-sensitivities-of-sbml-models) · [nf-xml-aggregation (RuleMonkey in BNGsim)](#nf-xml-aggregation-network-free-simulation-of-aggregation-models-rulemonkey-in-bngsim) · [nf-xml-aggregation (NFsim built into BNGsim)](#nf-xml-aggregation-network-free-simulation-of-aggregation-models-nfsim-built-into-bngsim) · [nf-xml-signaling (RuleMonkey in BNGsim)](#nf-xml-signaling-network-free-simulation-of-signaling-models-rulemonkey-in-bngsim) · [nf-xml-signaling (NFsim built into BNGsim)](#nf-xml-signaling-network-free-simulation-of-signaling-models-nfsim-built-into-bngsim) · [Sweeps](sweeps.md) · [Parameter sharding](#parameter-sharding)

## Suites

### fit-net: parameter fitting: PyBioNetFit with BNGsim against PyBioNetFit with BioNetGen 2 (objective at 21 fixed points)

This suite tests parameter fitting with PyBioNetFit (PyBNF), with BNGsim or BioNetGen simulating the model, on curated fitting problems from BNGL-Models. Full record: [bngsim-0.22.0-264b78b85774](fit-net/bngsim-0.22.0-264b78b85774/README.md).

**Time** per evaluation of the objective:

| model | PyBioNetFit + BNGsim | PyBioNetFit + BioNetGen 2 |
|---|--:|--:|
| [Erickson 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Erickson-2019/igf1r/igf1r.bngl) | **162 ms** | 2.57 s |
| [Jaruszewicz-Blonska 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Jaruszewicz-Blonska-2023/reduced_onoff/reduced_onoff.bngl) | **80.1 ms** | 1.51 s |
| [Kirsch 2020 (binding)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/p38atf2_binding/p38atf2_binding.bngl) | **48.3 ms** | 799 ms |
| [Kirsch 2020 (phosphorylation)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/ppatf2_phospho/ppatf2_phospho.bngl) | **63.4 ms** | 922 ms |
| [Lin 2021](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Lin-2021/nyc_multiphase/nyc_multiphase.bngl) | **74.9 ms** | 787 ms |
| [Salazar-Cavazos 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Salazar-Cavazos-2019/egfr_simpull/egfr_simpull.bngl) | **140 ms** | 1.23 s |
| [Zhang 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Zhang-2023/tumor_growth/tumor_growth.bngl) | **89.7 ms** | 3.25 s |
| [Rukhlenko 2022 (TrkA)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trka/cstar_trka.bngl) | **115 ms** | 1.05 s |
| [Rukhlenko 2022 (TrkB)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trkb/cstar_trkb.bngl) | **143 ms** | 1.25 s |
| [Rukhlenko 2022 (SKMEL-133)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_skmel133/cstar_skmel133.bngl) | **115 ms** | 1.51 s |
| **BNGsim speedup** |  | **14×** [8.7×, 36×]<br><sub>faster on 10 of 10</sub> |

Both columns run PyBioNetFit, the same fitting program: with BNGsim, or with BioNetGen (run_network) simulating the model.


### fit-net: parameter fitting: PyBioNetFit with BNGsim against PyBioNetFit with BioNetGen 2 (one whole fit)

This suite tests parameter fitting with PyBioNetFit (PyBNF), with BNGsim or BioNetGen simulating the model, on curated fitting problems from BNGL-Models. Full record: [bngsim-0.22.0-264b78b85774](fit-net/bngsim-0.22.0-264b78b85774/README.md).

**Time** per fit:

| model | PyBioNetFit + BNGsim | PyBioNetFit + BioNetGen 2 |
|---|--:|--:|
| [Erickson 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Erickson-2019/igf1r/igf1r.bngl) | **24.0 min** | 3.52 h |
| [Jaruszewicz-Blonska 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Jaruszewicz-Blonska-2023/reduced_onoff/reduced_onoff.bngl) | **21.4 min** | 2.63 h |
| [Kirsch 2020 (binding)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/p38atf2_binding/p38atf2_binding.bngl) | **45.1 s** | 2.59 min |
| [Kirsch 2020 (phosphorylation)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/ppatf2_phospho/ppatf2_phospho.bngl) | **26.1 s** | 1.79 min |
| [Lin 2021](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Lin-2021/nyc_multiphase/nyc_multiphase.bngl) | **5.42 min** | 29.6 min |
| [Salazar-Cavazos 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Salazar-Cavazos-2019/egfr_simpull/egfr_simpull.bngl) | **2.84 min** | 17.2 min |
| [Zhang 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Zhang-2023/tumor_growth/tumor_growth.bngl) | **13.8 min** | 3.95 h |
| [Rukhlenko 2022 (TrkA)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trka/cstar_trka.bngl) | **1.23 min** | 3.85 min |
| [Rukhlenko 2022 (TrkB)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trkb/cstar_trkb.bngl) | **1.46 min** | 4.52 min |
| [Rukhlenko 2022 (SKMEL-133)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_skmel133/cstar_skmel133.bngl) | **1.16 min** | 5.34 min |
| **BNGsim speedup** |  | **5.0×** [3.1×, 17×]<br><sub>faster on 10 of 10; times not checked for correctness</sub> |

Both columns run PyBioNetFit, the same fitting program: with BNGsim, or with BioNetGen (run_network) simulating the model.


### ode-net: ODE simulation of BioNetGen networks (.net)

This suite tests simulation with ordinary differential equations (ODEs) of reaction networks (.net files) that BioNetGen generates from published BNGL models. Full record: [bngsim-0.22.0-264b78b85774](ode-net/bngsim-0.22.0-264b78b85774/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per run:

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI | BioNetGen 3 | Catalyst.jl |
|---|--:|--:|--:|--:|--:|--:|--:|
| [Lang 2024](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/cell_cycle_oscillator_lang2024/cell_cycle_oscillator_lang2024.bngl) | **3.34 ms** | 29.7 ms | 4.82 ms | 52.0 ms | 10.1 ms | 200 ms | 5.19 ms |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl) | **4.08 ms** | 36.1 ms | 4.51 ms | 39.0 ms | 7.73 ms | 38.7 ms | 39.1 ms |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl) | **8.16 ms** | 66.2 ms | 11.8 ms | 282 ms | 22.7 ms | 123 ms | 67.4 ms |
| [Kocieniewski 2013](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mek_isoform_erk_feedback_miller2026/mek_isoform_erk_feedback_miller2026_kocieniewski2013.bngl) | **12.0 ms** | 144 ms | 34.0 ms | 1.70 s | 36.2 ms | 190 ms | 60.3 ms |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | **6.71 ms** | 84.5 ms | 16.0 ms | 557 ms | 14.4 ms | 250 ms | 17.0 ms |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl) | 181 ms | 968 ms | 400 ms | 8.08 s | 209 ms | 1.17 s | **119 ms** |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl) | **260 ms** | 601 ms | 626 ms | 3.89 s | 1.29 s | 1.69 s | 1.37 s |
| [Zhang 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/endothelial_vegfr2_and_cd47_signaling_zhang2023/endothelial_vegfr2_and_cd47_signaling_zhang2023.bngl) | **383 ms** | 1.34 min | 1.46 s | 1.97 min | too slow | 1.82 min | crash |
| [Fröhlich 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_adaptive_resistance_frohlich2023/mapk_adaptive_resistance_frohlich2023_preeq.bngl) | **1.37 s** | 2.21 min | 24.4 s | 23.0 min | too slow | crash | crash |
| [Imoto 2026](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/ksr1_raf_mek_inhibitor_response_imoto2026/ksr1_raf_mek_inhibitor_response_imoto2026.bngl) | **4.36 s** | 6.51 min | 3.26 min | too slow | too slow | did not converge | crash |
| **BNGsim speedup** |  | **10×** [2.3×, 210×]<br><sub>faster on 10 of 10</sub> | **2.4×** [1.1×, 45×]<br><sub>faster on 10 of 10</sub> | **45×** [9.6×, 1011×]<br><sub>faster on 9 of 9; 1 too slow</sub> | **2.8×** [1.2×, 5.0×]<br><sub>faster on 7 of 7; 3 too slow</sub> | **15×** [6.5×, 285×]<br><sub>faster on 8 of 8; 1 crash, 1 did not converge</sub> | **5.0×** [0.66×, 9.6×]<br><sub>faster on 6 of 7; 3 crash</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one run</summary>

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI | BioNetGen 3 | Catalyst.jl |
|---|--:|--:|--:|--:|--:|--:|--:|
| [Lang 2024](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/cell_cycle_oscillator_lang2024/cell_cycle_oscillator_lang2024.bngl) | 1.06 s | **703 ms** | 737 ms | 846 ms | 30.8 s | 1.03 s | 1.03 min |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl) | 1.89 s | **1.27 s** | 1.44 s | 1.55 s | 32.3 s | 1.32 s | 53.1 s |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl) | 4.57 s | **1.89 s** | 2.42 s | 2.72 s | 37.6 s | 2.04 s | 52.8 s |
| [Kocieniewski 2013](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mek_isoform_erk_feedback_miller2026/mek_isoform_erk_feedback_miller2026_kocieniewski2013.bngl) | 6.81 s | **2.41 s** | 3.18 s | 4.98 s | 47.2 s | 2.61 s | 55.4 s |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | 9.04 s | **3.20 s** | 4.62 s | 5.26 s | 1.02 min | 3.54 s | 55.6 s |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl) | 23.4 s | **7.05 s** | 23.0 s | 27.2 s | 4.28 min | 7.25 s | 1.02 min |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl) | 28.9 s | **9.02 s** | 25.9 s | 26.4 s | 4.81 min | 10.2 s | 1.11 min |
| [Zhang 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/endothelial_vegfr2_and_cd47_signaling_zhang2023/endothelial_vegfr2_and_cd47_signaling_zhang2023.bngl) | **51.2 s** | 1.70 min | 56.3 s | 3.46 min | too slow | 2.19 min | crash |
| [Fröhlich 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_adaptive_resistance_frohlich2023/mapk_adaptive_resistance_frohlich2023_preeq.bngl) | **2.20 min** | 2.78 min | 5.90 min | 30.1 min | too slow | crash | crash |
| [Imoto 2026](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/ksr1_raf_mek_inhibitor_response_imoto2026/ksr1_raf_mek_inhibitor_response_imoto2026.bngl) | **5.69 min** | 7.38 min | 15.6 min | too slow | too slow | did not converge | crash |
| **BNGsim speedup** |  | **0.52×** [0.30×, 2.0×]<br><sub>faster on 3 of 10</sub> | **0.83×** [0.47×, 2.7×]<br><sub>faster on 3 of 10</sub> | **0.82×** [0.58×, 14×]<br><sub>faster on 3 of 9; 1 too slow</sub> | **10×** [6.8×, 29×]<br><sub>faster on 7 of 7; 3 too slow</sub> | **0.42×** [0.31×, 2.6×]<br><sub>faster on 1 of 8; 1 crash, 1 did not converge</sub> | **8.1×** [2.3×, 58×]<br><sub>faster on 7 of 7; 3 crash</sub> |

</details>

BioNetGen 2 (run_network) and BioNetGen 3 cannot keep a model loaded between runs: each of their runs starts the program again or reads the model file again, as its users run it, and its repeat-run time includes that.


### ode-sbml: ODE simulation of SBML models

This suite tests ODE simulation of published SBML models, read as they are. Full record: [bngsim-0.22.0-264b78b85774](ode-sbml/bngsim-0.22.0-264b78b85774/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per run:

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI | BioNetGen 3 | Catalyst.jl |
|---|--:|--:|--:|--:|--:|--:|--:|
| [Yuraszeck 2010](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000542/BIOMD0000000542_url.xml) | **3.26 ms** | 134 ms | 4.51 ms | 58.0 ms | 7.61 ms | 793 ms | 73.4 ms |
| [Pappalardo 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000666/BIOMD0000000666_url.xml) | 6.65 ms | 180 ms | **5.60 ms** | 46.8 ms | 11.8 ms | 945 ms | 176 ms |
| [Krohn 2011](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000618/BIOMD0000000618_url.xml) | **4.91 ms** | 106 ms | 7.16 ms | 52.7 ms | 7.97 ms | 366 ms | 43.3 ms |
| [Hat 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000943/Hat2016.xml) | **11.5 ms** | – | 11.5 ms | 104 ms | 18.4 ms | – | crash |
| [Iwamoto 2011](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000939/Iwamoto2010.xml) | 6.93 ms | 185 ms | **6.86 ms** | 90.3 ms | 12.2 ms | 760 ms | 15.7 ms |
| [Gianì 2019](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000883/Giani2019.xml) | 8.52 ms | 240 ms | **7.84 ms** | 88.1 ms | 12.4 ms | 1.22 s | 28.4 ms |
| [Sass 2009](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000575/BIOMD0000000575_url.xml) | **2.70 ms** | 171 ms | 3.33 ms | 52.5 ms | 12.0 ms | 901 ms | 5.29 ms |
| [Verma 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000834/Verma2016.xml) | **6.63 ms** | 225 ms | 11.4 ms | 115 ms | 11.9 ms | 1.62 s | 32.0 ms |
| [Ouzounoglou 2014](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000559/BIOMD0000000559_url.xml) | **3.02 ms** | 158 ms | 5.55 ms | 103 ms | 25.2 ms | 114 ms | 11.1 ms |
| **BNGsim speedup** |  | **31×** [22×, 63×]<br><sub>faster on 8 of 8</sub> | **1.2×** [0.84×, 1.8×]<br><sub>faster on 6 of 9</sub> | **13×** [7.0×, 34×]<br><sub>faster on 9 of 9</sub> | **1.8×** [1.5×, 8.3×]<br><sub>faster on 9 of 9</sub> | **143×** [38×, 333×]<br><sub>faster on 8 of 8</sub> | **4.2×** [2.0×, 26×]<br><sub>faster on 8 of 8; 1 crash</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one run</summary>

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI | BioNetGen 3 | Catalyst.jl |
|---|--:|--:|--:|--:|--:|--:|--:|
| [Yuraszeck 2010](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000542/BIOMD0000000542_url.xml) | 236 ms | 137 ms | **128 ms** | 419 ms | 30.4 s | 1.14 s | 51.6 s |
| [Pappalardo 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000666/BIOMD0000000666_url.xml) | 260 ms | 288 ms | **138 ms** | 325 ms | 29.2 s | 1.04 s | 50.9 s |
| [Krohn 2011](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000618/BIOMD0000000618_url.xml) | 189 ms | **103 ms** | 127 ms | 381 ms | 32.6 s | 439 ms | 47.3 s |
| [Hat 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000943/Hat2016.xml) | 1.17 s | – | **222 ms** | 496 ms | 30.9 s | – | crash |
| [Iwamoto 2011](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000939/Iwamoto2010.xml) | 316 ms | **197 ms** | 237 ms | 600 ms | 29.5 s | 880 ms | 51.0 s |
| [Gianì 2019](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000883/Giani2019.xml) | 321 ms | 240 ms | **121 ms** | 491 ms | 32.6 s | 1.35 s | 50.9 s |
| [Sass 2009](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000575/BIOMD0000000575_url.xml) | 319 ms | **176 ms** | 211 ms | 499 ms | 34.1 s | 982 ms | 50.9 s |
| [Verma 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000834/Verma2016.xml) | 421 ms | 226 ms | **150 ms** | 563 ms | 44.3 s | 1.69 s | 52.7 s |
| [Ouzounoglou 2014](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000559/BIOMD0000000559_url.xml) | 407 ms | 243 ms | 261 ms | 698 ms | 36.9 s | **240 ms** | 51.3 s |
| **BNGsim speedup** |  | **0.59×** [0.54×, 1.1×]<br><sub>faster on 1 of 8</sub> | **0.54×** [0.19×, 0.75×]<br><sub>faster on 0 of 9</sub> | **1.6×** [0.43×, 2.0×]<br><sub>faster on 8 of 9</sub> | **105×** [27×, 173×]<br><sub>faster on 9 of 9</sub> | **3.5×** [0.59×, 4.8×]<br><sub>faster on 7 of 8</sub> | **161×** [125×, 251×]<br><sub>faster on 8 of 8; 1 crash</sub> |

</details>

BioNetGen 2 (run_network) and BioNetGen 3 cannot keep a model loaded between runs: each of their runs starts the program again or reads the model file again, as its users run it, and its repeat-run time includes that.


### ssa-sbml: exact stochastic simulation (SSA) of SBML models

This suite tests exact stochastic simulation (Gillespie's algorithm) of published SBML models, with amounts taken as molecule counts. Full record: [bngsim-0.22.0-264b78b85774](ssa-sbml/bngsim-0.22.0-264b78b85774/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per trajectory:

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | Catalyst.jl |
|---|--:|--:|--:|--:|--:|
| [Evans 2008](https://raw.githubusercontent.com/sbmlteam/sbml-test-suite/473e119dd57226c3a7a729d598f9007f06f781c3/cases/stochastic/00035/00035-sbml-l3v2.xml) | 360 µs | 12.3 ms | 329 µs | 372 µs | **25.6 µs** |
| [Proctor 2012](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000462/BIOMD0000000462_url.xml) | 297 ms | – | 381 ms | 1.18 s | **186 ms** |
| [Elowitz 2000](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000012/BIOMD0000000012_url.xml) | **41.3 ms** | – | 128 ms | 61.6 ms | crash |
| [Proctor 2017](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000862/Proctor2017_model0.xml) | 3.45 ms | – | 5.77 ms ✗ | 5.53 ms | **1.21 ms** |
| [Vilar 2002](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000035/BIOMD0000000035_url.xml) | 131 ms | 337 ms | 284 ms | 222 ms | **90.7 ms** |
| [Passos 2010](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000287/BIOMD0000000287_url.xml) | **38.0 s** | – | 1.21 min | 1.03 min | crash |
| [Besozzi 2012](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000478/BIOMD0000000478_url.xml) | 9.65 s | – | 30.8 s | 17.1 s | **6.83 s** |
| [Proctor 2007 (proteasome)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000105/BIOMD0000000105_url.xml) | 41.7 ms | – | 59.3 ms | 66.9 ms | **26.2 ms** |
| [Proctor 2010](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000293/BIOMD0000000293_url.xml) | **4.12 s** | – | 26.4 s | 10.1 s | crash |
| **BNGsim speedup** |  | **9.4×** [2.6×, 34×]<br><sub>faster on 2 of 2</sub> | **2.0×** [0.91×, 6.4×]<br><sub>faster on 7 of 8; 1 wrong answer</sub> | **1.6×** [1.0×, 4.0×]<br><sub>faster on 9 of 9</sub> | **0.63×** [0.071×, 0.71×]<br><sub>faster on 0 of 6; 3 crash</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one ensemble of trajectories</summary>

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | Catalyst.jl |
|---|--:|--:|--:|--:|--:|
| [Evans 2008](https://raw.githubusercontent.com/sbmlteam/sbml-test-suite/473e119dd57226c3a7a729d598f9007f06f781c3/cases/stochastic/00035/00035-sbml-l3v2.xml) | 291 ms | 1.18 s | **64.9 ms** | 74.8 ms | 28.3 s |
| [Proctor 2012](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000462/BIOMD0000000462_url.xml) | **6.63 s** | – | 7.66 s | 23.7 s | 45.2 s |
| [Elowitz 2000](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000012/BIOMD0000000012_url.xml) | **5.87 s** | – | 12.8 s | 6.23 s | crash |
| [Proctor 2017](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000862/Proctor2017_model0.xml) | 982 ms | – | 641 ms ✗ | **633 ms** | 22.0 s |
| [Vilar 2002](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000035/BIOMD0000000035_url.xml) | **13.5 s** | 33.9 s | 28.4 s | 22.4 s | 29.5 s |
| [Passos 2010](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000287/BIOMD0000000287_url.xml) | **39.2 s** | – | 1.23 min | 1.03 min | crash |
| [Besozzi 2012](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000478/BIOMD0000000478_url.xml) | **10.6 s** | – | 30.8 s | 17.3 s | 44.4 s |
| [Proctor 2007 (proteasome)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000105/BIOMD0000000105_url.xml) | **4.95 s** | – | 6.19 s | 6.89 s | 44.4 s |
| [Proctor 2010](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000293/BIOMD0000000293_url.xml) | **5.66 s** | – | 27.1 s | 11.1 s | crash |
| **BNGsim speedup** |  | **3.2×** [2.5×, 4.1×]<br><sub>faster on 2 of 2</sub> | **2.0×** [0.22×, 4.8×]<br><sub>faster on 7 of 8; 1 wrong answer</sub> | **1.6×** [0.26×, 3.6×]<br><sub>faster on 7 of 9</sub> | **7.8×** [2.2×, 97×]<br><sub>faster on 6 of 6; 3 ensembles of different sizes</sub> |

</details>

BioNetGen 2 (run_network) cannot keep a model loaded between runs: each of its runs starts the program again or reads the model file again, as its users run it, and its repeat-run time includes that.


### ss-net: steady states of .net networks

This suite tests steady-state calculation for reaction networks (.net files) that BioNetGen generates from published BNGL models. Each model has two tests of the same BNGsim calculation. The amici-direct test adds AMICI's two Newton-solver modes to the reference simulators of the other test. Full record: [bngsim-0.22.0-264b78b85774](ss-net/bngsim-0.22.0-264b78b85774/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per run:

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI |
|---|--:|--:|--:|--:|--:|
| [Gardner 2000](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/genetic_switch_gardner2000/genetic_switch_gardner2000.bngl) | **173 ms** | 1.34 s | wrong answer | wrong answer | 290 ms |
| [Dreisigmeyer 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/lac_operon_dreisigmeyer2008/lac_operon_dreisigmeyer2008.bngl) | 127 ms | 1.63 s | **77.5 ms** | 175 ms | 134 ms |
| [Hlavacek 2001](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/kinetic_proofreading_hlavacek2001/kinetic_proofreading_hlavacek2001.bngl) | 56.1 ms | 291 ms | **2.98 ms** | 59.6 ms | 53.1 ms |
| [McMillan 2021](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tnf_tnfr1_sequential_binding_mcmillan2021/tnf_tnfr1_sequential_binding_mcmillan2021.bngl) | 26.4 ms | 120 ms | **1.88 ms** | 48.4 ms | 29.3 ms |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl) | 101 ms | 453 ms | wrong answer | did not converge | **74.3 ms** |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl) | 621 ms | 2.37 s | **257 ms** | did not converge | 321 ms |
| [Michalski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/camkii_holoenzyme_activation_michalski2012/camkii_holoenzyme_activation_michalski2012_pp1.bngl) | **822 ms** | 2.36 s | wrong answer | 14.0 s | 1.22 s |
| [Dushek 2011](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/membrane_anchored_multisite_phosphorylation_dushek2011/membrane_anchored_multisite_phosphorylation_dushek2011.bngl) | 689 ms | 3.96 s | wrong answer | did not converge | **426 ms** |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | 184 ms | 861 ms | **138 ms** | 5.94 min | wrong answer |
| [Barua 2013](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/beta_catenin_destruction_complex_barua2013/beta_catenin_destruction_complex_barua2013.bngl) | 5.57 s | 18.5 s | did not converge | did not converge | **1.69 s** |
| **BNGsim speedup** |  | **4.6×** [2.9×, 13×]<br><sub>faster on 10 of 10</sub> | **0.41×** [0.053×, 0.75×]<br><sub>faster on 0 of 5; 1 did not converge, 4 wrong answer</sub> | **1.8×** [1.1×, 1934×]<br><sub>faster on 5 of 5; 4 did not converge, 1 wrong answer</sub> | **0.95×** [0.30×, 1.7×]<br><sub>faster on 4 of 9; 1 wrong answer</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one run</summary>

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI |
|---|--:|--:|--:|--:|--:|
| [Gardner 2000](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/genetic_switch_gardner2000/genetic_switch_gardner2000.bngl) | **1.40 s** | 1.93 s | wrong answer | wrong answer | 28.3 s |
| [Dreisigmeyer 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/lac_operon_dreisigmeyer2008/lac_operon_dreisigmeyer2008.bngl) | 1.31 s | 2.27 s | **798 ms** | 893 ms | 29.6 s |
| [Hlavacek 2001](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/kinetic_proofreading_hlavacek2001/kinetic_proofreading_hlavacek2001.bngl) | 1.49 s | 1.40 s | **1.14 s** | 1.17 s | 29.3 s |
| [McMillan 2021](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tnf_tnfr1_sequential_binding_mcmillan2021/tnf_tnfr1_sequential_binding_mcmillan2021.bngl) | 1.26 s | **982 ms** | 998 ms | 998 ms | 29.3 s |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl) | 1.98 s | **1.60 s** | wrong answer | did not converge | 30.5 s |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl) | 5.40 s | **4.33 s** | 7.25 s | did not converge | 38.7 s |
| [Michalski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/camkii_holoenzyme_activation_michalski2012/camkii_holoenzyme_activation_michalski2012_pp1.bngl) | 1.66 min | **49.9 s** | wrong answer | 1.06 min | 1.86 min |
| [Dushek 2011](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/membrane_anchored_multisite_phosphorylation_dushek2011/membrane_anchored_multisite_phosphorylation_dushek2011.bngl) | **7.76 s** | 9.96 s | wrong answer | did not converge | 44.4 s |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | 9.49 s | **4.06 s** | 39.5 s | 6.38 min | wrong answer |
| [Barua 2013](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/beta_catenin_destruction_complex_barua2013/beta_catenin_destruction_complex_barua2013.bngl) | **41.6 s** | 42.9 s | did not converge | did not converge | 4.34 min |
| **BNGsim speedup** |  | **0.87×** [0.43×, 1.7×]<br><sub>faster on 4 of 10</sub> | **0.79×** [0.61×, 4.2×]<br><sub>faster on 2 of 5; 1 did not converge, 4 wrong answer</sub> | **0.78×** [0.64×, 40×]<br><sub>faster on 1 of 5; 4 did not converge, 1 wrong answer</sub> | **15×** [1.1×, 23×]<br><sub>faster on 9 of 9; 1 wrong answer</sub> |

</details>

BioNetGen 2 (run_network) cannot keep a model loaded between runs: each of its runs starts the program again or reads the model file again, as its users run it, and its repeat-run time includes that.

AMICI is run in its default mode, which integrates to the steady state; its Newton-solver modes are on the suite's own page.


### ss-sbml: steady states of SBML models

This suite tests steady-state calculation for published SBML models, read as they are. Each model has two tests of the same BNGsim calculation. The amici-direct test adds AMICI's two Newton-solver modes to the reference simulators of the other test. Full record: [bngsim-0.22.0-264b78b85774](ss-sbml/bngsim-0.22.0-264b78b85774/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per run:

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI |
|---|--:|--:|--:|--:|--:|
| [Baker 2013](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000550/BIOMD0000000550_url.xml) | 36.1 ms | 261 ms | **17.3 ms** | 27.7 ms | 27.4 ms |
| [Tyson 2003 (negative feedback)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000309/BIOMD0000000309_url.xml) | 18.9 ms | 217 ms | 213 ms | 19.2 ms | **12.0 ms** |
| [Tyson 2003 (activation)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000311/BIOMD0000000311_url.xml) | 19.8 ms | 221 ms | 214 ms | 30.8 ms | **13.9 ms** |
| [Tyson 2003 (inhibition)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000310/BIOMD0000000310_url.xml) | 18.6 ms | 224 ms | 220 ms | 21.7 ms | **12.1 ms** |
| [Markevich 2004 (ordered)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000027/BIOMD0000000027_url.xml) | 24.7 ms | 263 ms | 234 ms | 49.6 ms | **21.4 ms** |
| [Markevich 2004 (two kinases)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000031/BIOMD0000000031_url.xml) | 23.1 ms | 259 ms | 216 ms | 39.7 ms | **17.4 ms** |
| [Chickarmane 2006](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000204/BIOMD0000000204_url.xml) | 29.0 ms | 339 ms | 286 ms | 60.4 ms | **25.0 ms** |
| [Markevich 2004 (random)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000028/BIOMD0000000028_url.xml) | 48.1 ms | 217 ms | 731 ms | 178 ms | **38.0 ms** |
| [Blasi 2016](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Blasi_CellSystems2016/model_Blasi_CellSystems2016.xml) | 1.14 ms | 17.5 ms | **165 µs** | 19.8 ms | 657 µs |
| [Ralser 2007](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000247/BIOMD0000000247_url.xml) | 133 ms | 1.12 s | 149 ms | 16.1 s | **68.8 ms** |
| **BNGsim speedup** |  | **11×** [4.5×, 15×]<br><sub>faster on 10 of 10</sub> | **9.7×** [0.14×, 15×]<br><sub>faster on 8 of 10</sub> | **1.9×** [0.77×, 122×]<br><sub>faster on 9 of 10</sub> | **0.73×** [0.52×, 0.86×]<br><sub>faster on 0 of 10</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one run</summary>

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI |
|---|--:|--:|--:|--:|--:|
| [Baker 2013](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000550/BIOMD0000000550_url.xml) | 121 ms | 216 ms | 84.2 ms | **79.9 ms** | 24.4 s |
| [Tyson 2003 (negative feedback)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000309/BIOMD0000000309_url.xml) | 150 ms | 302 ms | 634 ms | **105 ms** | 33.8 s |
| [Tyson 2003 (activation)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000311/BIOMD0000000311_url.xml) | 136 ms | 184 ms | 561 ms | **113 ms** | 32.4 s |
| [Tyson 2003 (inhibition)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000310/BIOMD0000000310_url.xml) | 156 ms | 315 ms | 604 ms | **107 ms** | 31.6 s |
| [Markevich 2004 (ordered)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000027/BIOMD0000000027_url.xml) | 156 ms | 361 ms | 618 ms | **118 ms** | 32.7 s |
| [Markevich 2004 (two kinases)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000031/BIOMD0000000031_url.xml) | 163 ms | 360 ms | 593 ms | **109 ms** | 31.8 s |
| [Chickarmane 2006](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000204/BIOMD0000000204_url.xml) | 178 ms | 476 ms | 797 ms | **158 ms** | 32.5 s |
| [Markevich 2004 (random)](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000028/BIOMD0000000028_url.xml) | **167 ms** | 224 ms | 1.26 s | 312 ms | 28.9 s |
| [Blasi 2016](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Blasi_CellSystems2016/model_Blasi_CellSystems2016.xml) | 235 ms | **20.4 ms** | 188 ms | 167 ms | 28.4 s |
| [Ralser 2007](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000247/BIOMD0000000247_url.xml) | 742 ms | 1.76 s | **535 ms** | 16.7 s | 46.2 s |
| **BNGsim speedup** |  | **2.0×** [0.087×, 2.7×]<br><sub>faster on 9 of 10</sub> | **3.9×** [0.70×, 7.6×]<br><sub>faster on 7 of 10</sub> | **0.73×** [0.66×, 23×]<br><sub>faster on 2 of 10</sub> | **198×** [62×, 238×]<br><sub>faster on 10 of 10</sub> |

</details>

BioNetGen 2 (run_network) cannot keep a model loaded between runs: each of its runs starts the program again or reads the model file again, as its users run it, and its repeat-run time includes that.

AMICI is run in its default mode, which integrates to the steady state; its Newton-solver modes are on the suite's own page.


### ssa-net: exact stochastic simulation (SSA) of .net networks

This suite tests exact stochastic simulation (Gillespie's algorithm) of reaction networks (.net files) that BioNetGen generates from published BNGL models. Full record: [bngsim-0.22.0-264b78b85774](ssa-net/bngsim-0.22.0-264b78b85774/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per trajectory:

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | Catalyst.jl |
|---|--:|--:|--:|--:|--:|
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl) | **331 µs** | 13.2 ms | 559 µs | 1.24 ms | 437 µs |
| [McKane 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/demographic_noise_predator_prey_cycles_mckane2005/demographic_noise_predator_prey_cycles_mckane2005.bngl) | 27.0 ms | 126 ms | 43.2 ms | 51.4 ms | **15.7 ms** |
| [Shahrezaei 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/three_stage_stochastic_gene_expression_shahrezaei2008/three_stage_stochastic_gene_expression_shahrezaei2008.bngl) | 293 µs | 13.7 ms | 729 µs | 1.95 ms | **90.4 µs** |
| [Hlavacek 2001](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/kinetic_proofreading_hlavacek2001/kinetic_proofreading_hlavacek2001.bngl) | 10.4 ms | 60.2 ms | 21.6 ms | 19.5 ms | **8.35 ms** |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl) | 132 ms | 336 ms | 296 ms | 229 ms | **118 ms** |
| [Munsky 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/two_state_gene_expression_noise_munsky2012/two_state_gene_expression_noise_munsky2012.bngl) | **581 µs** | 9.71 ms | 1.07 ms | 10.0 ms | too slow |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl) | 49.3 s | 1.20 min | 2.78 min | 29.9 s | **16.6 s** |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007.bngl) | 3.55 s | 5.65 s | 8.46 s | 5.44 s | **272 ms** |
| [Dushek 2011](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/membrane_anchored_multisite_phosphorylation_dushek2011/membrane_anchored_multisite_phosphorylation_dushek2011.bngl) | **959 µs** | 16.7 ms | 6.96 ms | 135 ms | 1.37 ms |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl) | 2.37 s | 4.84 s | 40.7 s | 27.5 s | **684 ms** |
| **BNGsim speedup** |  | **5.2×** [1.5×, 47×]<br><sub>faster on 10 of 10</sub> | **2.3×** [1.6×, 17×]<br><sub>faster on 10 of 10</sub> | **2.7×** [0.61×, 140×]<br><sub>faster on 9 of 10</sub> | **0.58×** [0.077×, 1.4×]<br><sub>faster on 2 of 9; 1 too slow</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one ensemble of trajectories</summary>

| model | BNGsim | BioNetGen 2 (run_network) | libRoadRunner | COPASI | Catalyst.jl |
|---|--:|--:|--:|--:|--:|
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl) | 770 ms | 1.72 s | **587 ms** | 687 ms | 35.4 s |
| [McKane 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/demographic_noise_predator_prey_cycles_mckane2005/demographic_noise_predator_prey_cycles_mckane2005.bngl) | 1.42 s | 1.98 s | **1.13 s** | 1.25 s | 22.5 s |
| [Shahrezaei 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/three_stage_stochastic_gene_expression_shahrezaei2008/three_stage_stochastic_gene_expression_shahrezaei2008.bngl) | 989 ms | 1.95 s | **826 ms** | 943 ms | 22.2 s |
| [Hlavacek 2001](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/kinetic_proofreading_hlavacek2001/kinetic_proofreading_hlavacek2001.bngl) | **2.72 s** | 7.06 s | 3.24 s | 3.09 s | 24.6 s |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl) | **2.92 s** | 4.31 s | 3.95 s | 3.27 s | 23.6 s |
| [Munsky 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/two_state_gene_expression_noise_munsky2012/two_state_gene_expression_noise_munsky2012.bngl) | 1.21 s | 2.62 s | **1.04 s** | 2.19 s | too slow |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl) | 51.3 s | 1.23 min | 2.80 min | **32.3 s** | 40.3 s |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007.bngl) | **17.0 s** | 20.2 s | 26.3 s | 21.3 s | 32.6 s |
| [Dushek 2011](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/membrane_anchored_multisite_phosphorylation_dushek2011/membrane_anchored_multisite_phosphorylation_dushek2011.bngl) | **6.50 s** | 7.63 s | 7.05 s | 20.1 s | 29.2 s |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl) | 14.1 s | **10.8 s** | 1.04 min | 47.0 s | 29.4 s |
| **BNGsim speedup** |  | **1.5×** [0.76×, 2.6×]<br><sub>faster on 9 of 10</sub> | **1.1×** [0.76×, 4.4×]<br><sub>faster on 6 of 10</sub> | **1.1×** [0.63×, 3.3×]<br><sub>faster on 6 of 10</sub> | **8.1×** [0.79×, 46×]<br><sub>faster on 8 of 9; 1 ensembles of different sizes</sub> |

</details>

BioNetGen 2 (run_network) cannot keep a model loaded between runs: each of its runs starts the program again or reads the model file again, as its users run it, and its repeat-run time includes that.


### psa-net: partial-scaling stochastic simulation (PSA) of .net networks

This suite tests partial scaling (PSA), an approximate stochastic method, on reaction networks (.net files) that BioNetGen generates from published BNGL models. Full record: [bngsim-0.22.0-264b78b85774](psa-net/bngsim-0.22.0-264b78b85774/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per trajectory:

| model | BNGsim | BioNetGen 2 (run_network) |
|---|--:|--:|
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl), N_c = 10 | **2.95 ms** | 16.3 ms |
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl), N_c = 30 | **2.82 ms** | 16.0 ms |
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl), N_c = 100 | **3.31 ms** | 16.7 ms |
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl), N_c = 300 | **3.80 ms** | 17.5 ms |
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl), N_c = 1000 | **4.05 ms** | 17.9 ms |
| [Samoilov 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_induced_bistable_futile_cycle_samoilov2005/noise_induced_bistable_futile_cycle_samoilov2005_unordered_pair.bngl), N_c = 10 | 5.60 s | **4.97 s** |
| [Samoilov 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_induced_bistable_futile_cycle_samoilov2005/noise_induced_bistable_futile_cycle_samoilov2005_unordered_pair.bngl), N_c = 30 | 5.63 s | **4.89 s** |
| [Samoilov 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_induced_bistable_futile_cycle_samoilov2005/noise_induced_bistable_futile_cycle_samoilov2005_unordered_pair.bngl), N_c = 100 | 5.54 s | **4.88 s** |
| [Samoilov 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_induced_bistable_futile_cycle_samoilov2005/noise_induced_bistable_futile_cycle_samoilov2005_unordered_pair.bngl), N_c = 300 | 5.68 s | **4.88 s** |
| [Samoilov 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_induced_bistable_futile_cycle_samoilov2005/noise_induced_bistable_futile_cycle_samoilov2005_unordered_pair.bngl), N_c = 1000 | 5.51 s | **4.88 s** |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl), N_c = 10 | 304 ms | **275 ms** |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl), N_c = 30 | 395 ms | **366 ms** |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl), N_c = 100 | 419 ms | **382 ms** |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl), N_c = 300 | 441 ms | **407 ms** |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl), N_c = 1000 | 480 ms | **430 ms** |
| [Kochanczyk 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_relaxation_oscillations_kochanczyk2017/mapk_relaxation_oscillations_kochanczyk2017.bngl), N_c = 10 | 6.36 s | **5.53 s** |
| [Kochanczyk 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_relaxation_oscillations_kochanczyk2017/mapk_relaxation_oscillations_kochanczyk2017.bngl), N_c = 30 | 7.56 s | **6.61 s** |
| [Kochanczyk 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_relaxation_oscillations_kochanczyk2017/mapk_relaxation_oscillations_kochanczyk2017.bngl), N_c = 100 | 10.0 s | **8.59 s** |
| [Kochanczyk 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_relaxation_oscillations_kochanczyk2017/mapk_relaxation_oscillations_kochanczyk2017.bngl), N_c = 300 | 14.7 s | **13.9 s** |
| [Kochanczyk 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_relaxation_oscillations_kochanczyk2017/mapk_relaxation_oscillations_kochanczyk2017.bngl), N_c = 1000 | **31.5 s** | 31.6 s |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl), N_c = 10 | **1.17 s** | 1.24 s |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl), N_c = 30 | **2.19 s** | 2.25 s |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl), N_c = 100 | 5.06 s | **4.84 s** |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl), N_c = 300 | 9.14 s | **7.82 s** |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl), N_c = 1000 | 27.4 s | **26.0 s** |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl), N_c = 10 | **689 ms** | 1.24 s |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl), N_c = 30 | **1.35 s** | 1.87 s |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl), N_c = 100 | **1.37 s** | 1.88 s |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl), N_c = 300 | **1.42 s** | 1.88 s |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl), N_c = 1000 | **1.37 s** | 1.89 s |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl), N_c = 10 | 38.9 s | **25.7 s** |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl), N_c = 30 | 52.1 s | **30.9 s** |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl), N_c = 100 | 54.7 s | **32.5 s** |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl), N_c = 300 | 1.02 min | **36.9 s** |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl), N_c = 1000 | 1.27 min | **47.0 s** |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007_benchmark.bngl), N_c = 10 | 1.06 s | **638 ms** |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007_benchmark.bngl), N_c = 30 | 1.31 s | **790 ms** |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007_benchmark.bngl), N_c = 100 | 1.14 s | **644 ms** |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007_benchmark.bngl), N_c = 300 | 946 ms | **876 ms** |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007_benchmark.bngl), N_c = 1000 | **1.29 s** | 1.37 s |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl), N_c = 10 | 6.58 s | **5.86 s** |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl), N_c = 30 | **6.04 s** | 6.05 s |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl), N_c = 100 | **5.95 s** | 6.03 s |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl), N_c = 300 | 6.20 s | **6.06 s** |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl), N_c = 1000 | 6.17 s | **6.06 s** |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl), N_c = 10 | **9.58 s** | 11.4 s |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl), N_c = 30 | 17.8 s | **17.1 s** |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl), N_c = 100 | 35.2 s | **26.5 s** |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl), N_c = 300 | 1.02 min | **41.2 s** |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl), N_c = 1000 | 1.76 min | **1.09 min** |
| **BNGsim speedup** |  | **0.92×** [0.57×, 5.7×]<br><sub>faster on 17 of 50</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one ensemble of trajectories</summary>

| model | BNGsim | BioNetGen 2 (run_network) |
|---|--:|--:|
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl), N_c = 10 | **826 ms** | 2.21 s |
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl), N_c = 30 | **837 ms** | 2.19 s |
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl), N_c = 100 | **877 ms** | 2.31 s |
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl), N_c = 300 | **907 ms** | 2.37 s |
| [Lin 2016](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/bursty_autoregulated_gene_expression_lin2016/bursty_autoregulated_gene_expression_lin2016.bngl), N_c = 1000 | **818 ms** | 2.42 s |
| [Samoilov 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_induced_bistable_futile_cycle_samoilov2005/noise_induced_bistable_futile_cycle_samoilov2005_unordered_pair.bngl), N_c = 10 | 6.44 s | **5.71 s** |
| [Samoilov 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_induced_bistable_futile_cycle_samoilov2005/noise_induced_bistable_futile_cycle_samoilov2005_unordered_pair.bngl), N_c = 30 | 6.35 s | **5.69 s** |
| [Samoilov 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_induced_bistable_futile_cycle_samoilov2005/noise_induced_bistable_futile_cycle_samoilov2005_unordered_pair.bngl), N_c = 100 | 6.34 s | **5.62 s** |
| [Samoilov 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_induced_bistable_futile_cycle_samoilov2005/noise_induced_bistable_futile_cycle_samoilov2005_unordered_pair.bngl), N_c = 300 | 6.47 s | **5.59 s** |
| [Samoilov 2005](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_induced_bistable_futile_cycle_samoilov2005/noise_induced_bistable_futile_cycle_samoilov2005_unordered_pair.bngl), N_c = 1000 | 6.24 s | **5.66 s** |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl), N_c = 10 | 2.32 s | **2.20 s** |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl), N_c = 30 | 2.78 s | **2.71 s** |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl), N_c = 100 | 2.89 s | **2.73 s** |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl), N_c = 300 | 3.10 s | **2.84 s** |
| [Vilar 2002](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/noise_resistant_circadian_oscillator_vilar2002/noise_resistant_circadian_oscillator_vilar2002.bngl), N_c = 1000 | 3.21 s | **2.95 s** |
| [Kochanczyk 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_relaxation_oscillations_kochanczyk2017/mapk_relaxation_oscillations_kochanczyk2017.bngl), N_c = 10 | 8.07 s | **6.85 s** |
| [Kochanczyk 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_relaxation_oscillations_kochanczyk2017/mapk_relaxation_oscillations_kochanczyk2017.bngl), N_c = 30 | 9.27 s | **8.04 s** |
| [Kochanczyk 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_relaxation_oscillations_kochanczyk2017/mapk_relaxation_oscillations_kochanczyk2017.bngl), N_c = 100 | 11.7 s | **9.99 s** |
| [Kochanczyk 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_relaxation_oscillations_kochanczyk2017/mapk_relaxation_oscillations_kochanczyk2017.bngl), N_c = 300 | 16.3 s | **15.2 s** |
| [Kochanczyk 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_relaxation_oscillations_kochanczyk2017/mapk_relaxation_oscillations_kochanczyk2017.bngl), N_c = 1000 | 34.8 s | **33.1 s** |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl), N_c = 10 | **2.68 s** | 2.72 s |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl), N_c = 30 | **3.69 s** | 3.74 s |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl), N_c = 100 | 6.61 s | **6.50 s** |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl), N_c = 300 | 10.7 s | **9.28 s** |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl), N_c = 1000 | 29.6 s | **27.6 s** |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl), N_c = 10 | **8.21 s** | 13.9 s |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl), N_c = 30 | **14.7 s** | 20.3 s |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl), N_c = 100 | **15.1 s** | 20.2 s |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl), N_c = 300 | **15.6 s** | 20.0 s |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl), N_c = 1000 | **15.0 s** | 20.1 s |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl), N_c = 10 | 43.1 s | **27.7 s** |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl), N_c = 30 | 56.0 s | **32.5 s** |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl), N_c = 100 | 58.5 s | **34.7 s** |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl), N_c = 300 | 1.04 min | **38.7 s** |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl), N_c = 1000 | 1.30 min | **48.7 s** |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007_benchmark.bngl), N_c = 10 | 1.62 min | **1.60 min** |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007_benchmark.bngl), N_c = 30 | 1.63 min | **1.61 min** |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007_benchmark.bngl), N_c = 100 | 1.62 min | **1.60 min** |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007_benchmark.bngl), N_c = 300 | 1.61 min | **1.61 min** |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007_benchmark.bngl), N_c = 1000 | **1.63 min** | 1.63 min |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl), N_c = 10 | 12.9 s | **12.0 s** |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl), N_c = 30 | 12.3 s | **12.1 s** |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl), N_c = 100 | 12.2 s | **12.1 s** |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl), N_c = 300 | 12.3 s | **12.2 s** |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl), N_c = 1000 | 12.4 s | **12.1 s** |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl), N_c = 10 | **18.5 s** | 20.0 s |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl), N_c = 30 | 27.1 s | **25.6 s** |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl), N_c = 100 | 44.8 s | **35.1 s** |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl), N_c = 300 | 1.19 min | **49.7 s** |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl), N_c = 1000 | 1.93 min | **1.23 min** |
| **BNGsim speedup** |  | **0.95×** [0.58×, 3.0×]<br><sub>faster on 14 of 50</sub> |

</details>

BioNetGen 2 (run_network) cannot keep a model loaded between runs: each of its runs starts the program again or reads the model file again, as its users run it, and its repeat-run time includes that.

Each line is one model at one population level N_c, both simulators running PSA at that level; a time is compared only where the two simulators' answers agreed.


### sens-net: forward sensitivities of .net networks

This suite tests forward sensitivity analysis of reaction networks (.net files) that BioNetGen generates from published BNGL models. This method computes the derivatives of a model's solution with respect to its parameters by solving extra equations along with the model. Sensitivities are computed for every independent parameter (auto) and, where the original study fitted fewer than 10 parameters, separately for those (fitted). Full record: [bngsim-0.22.0-264b78b85774](sens-net/bngsim-0.22.0-264b78b85774/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per run:

| model | BNGsim | BioNetGen 2 (run_network) | COPASI | AMICI |
|---|--:|--:|--:|--:|
| [Jaruszewicz-Blonska 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Jaruszewicz-Blonska-2023/reduced_onoff/reduced_onoff.bngl) | **13.3 ms** | 269 ms | wrong answer | 31.0 ms |
| [Erickson 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/igf1r_ligand_binding_erickson2019/igf1r_ligand_binding_erickson2019.bngl) | **10.6 ms** | 225 ms | crash | 27.3 ms |
| [Erickson 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/igf1r_ligand_binding_erickson2019/igf1r_ligand_binding_erickson2019.bngl) | **5.63 ms** | 145 ms | wrong answer | 19.7 ms |
| [Kirsch 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/p38atf2_binding/p38atf2_binding.bngl) | **64.9 ms** | 1.27 s | – | 111 ms |
| [Kirsch 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/p38atf2_binding/p38atf2_binding.bngl) | **20.2 ms** | 230 ms | – | 41.8 ms |
| [Salazar-Cavazos 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/multisite_egfr_phosphorylation_salazarcavazos2020/multisite_egfr_phosphorylation_salazarcavazos2020.bngl) | **185 ms** | 3.64 s | too slow | 646 ms |
| [Salazar-Cavazos 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/multisite_egfr_phosphorylation_salazarcavazos2020/multisite_egfr_phosphorylation_salazarcavazos2020.bngl) | **56.9 ms** | 890 ms | wrong answer | 270 ms |
| [Rukhlenko 2022 (SKMEL-133)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_skmel133_bmra_exact/cstar_skmel133_bmra_exact.bngl) | **361 ms** | 9.31 s | – | 574 ms |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | **132 ms** | 3.69 s | too slow | 224 ms |
| [Rukhlenko 2022 (TrkA)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trka/cstar_trka.bngl) | **2.82 s** | 40.5 s | – | 3.38 s |
| [Rukhlenko 2022 (TrkA)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trka/cstar_trka.bngl) | **303 ms** | 3.59 s | – | 670 ms |
| [Rukhlenko 2022 (TrkB)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trkb/cstar_trkb.bngl) | **5.09 s** | 1.56 min | – | 6.77 s |
| [Rukhlenko 2022 (TrkB)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trkb/cstar_trkb.bngl) | **535 ms** | 8.02 s | – | 1.31 s |
| [Lang 2024](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/cell_cycle_oscillator_lang2024/cell_cycle_oscillator_lang2024_fitted.bngl) | **8.76 s** | 1.91 min | too slow | did not converge |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl) | **6.07 s** | 2.81 min | too slow | 19.5 s |
| **BNGsim speedup** |  | **19×** [11×, 28×]<br><sub>faster on 15 of 15; time estimated from plain runs</sub> | no time to compare<br><sub>4 too slow, 1 crash, 3 wrong answer</sub> | **2.3×** [1.2×, 4.7×]<br><sub>faster on 14 of 14; 1 did not converge</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one run</summary>

| model | BNGsim | BioNetGen 2 (run_network) | COPASI | AMICI |
|---|--:|--:|--:|--:|
| [Jaruszewicz-Blonska 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Jaruszewicz-Blonska-2023/reduced_onoff/reduced_onoff.bngl) | 2.39 s | **1.26 s** | wrong answer | 33.3 s |
| [Erickson 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/igf1r_ligand_binding_erickson2019/igf1r_ligand_binding_erickson2019.bngl) | 4.36 s | **1.31 s** | crash | 29.7 s |
| [Erickson 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/igf1r_ligand_binding_erickson2019/igf1r_ligand_binding_erickson2019.bngl) | 3.91 s | **1.02 s** | wrong answer | 28.2 s |
| [Kirsch 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/p38atf2_binding/p38atf2_binding.bngl) | 4.02 s | **2.60 s** | – | 31.0 s |
| [Kirsch 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/p38atf2_binding/p38atf2_binding.bngl) | 4.12 s | **1.65 s** | – | 33.5 s |
| [Salazar-Cavazos 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/multisite_egfr_phosphorylation_salazarcavazos2020/multisite_egfr_phosphorylation_salazarcavazos2020.bngl) | 15.5 s | **5.94 s** | too slow | 49.2 s |
| [Salazar-Cavazos 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/multisite_egfr_phosphorylation_salazarcavazos2020/multisite_egfr_phosphorylation_salazarcavazos2020.bngl) | 15.3 s | **3.12 s** | wrong answer | 49.0 s |
| [Rukhlenko 2022 (SKMEL-133)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_skmel133_bmra_exact/cstar_skmel133_bmra_exact.bngl) | **9.85 s** | 10.4 s | – | 56.7 s |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | 15.7 s | **7.27 s** | too slow | 56.0 s |
| [Rukhlenko 2022 (TrkA)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trka/cstar_trka.bngl) | **17.4 s** | 43.6 s | – | 53.5 s |
| [Rukhlenko 2022 (TrkA)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trka/cstar_trka.bngl) | 15.5 s | **5.67 s** | – | 51.8 s |
| [Rukhlenko 2022 (TrkB)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trkb/cstar_trkb.bngl) | **19.7 s** | 1.58 min | – | 1.21 min |
| [Rukhlenko 2022 (TrkB)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trkb/cstar_trkb.bngl) | 14.7 s | **10.5 s** | – | 1.08 min |
| [Lang 2024](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/cell_cycle_oscillator_lang2024/cell_cycle_oscillator_lang2024_fitted.bngl) | **15.1 s** | 2.00 min | too slow | did not converge |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl) | **52.7 s** | 2.97 min | too slow | 5.30 min |
| **BNGsim speedup** |  | **0.53×** [0.20×, 8.0×]<br><sub>faster on 5 of 15; time estimated from plain runs</sub> | no time to compare<br><sub>4 too slow, 1 crash, 3 wrong answer</sub> | **5.0×** [3.1×, 14×]<br><sub>faster on 14 of 14; 1 did not converge</sub> |

</details>

BioNetGen 2 (run_network) cannot keep a model loaded between runs: each of its runs starts the program again or reads the model file again, as its users run it, and its repeat-run time includes that.

BioNetGen 2 (run_network) has no forward sensitivities of its own here, so its time is that of central finite differences: 2N of its plain runs for N parameters, which is how its users get the same derivatives.


### sens-net: gradient of a log-likelihood, .net networks

This suite tests forward sensitivity analysis of reaction networks (.net files) that BioNetGen generates from published BNGL models. This method computes the derivatives of a model's solution with respect to its parameters by solving extra equations along with the model. Sensitivities are computed for every independent parameter (auto) and, where the original study fitted fewer than 10 parameters, separately for those (fitted). Full record: [bngsim-0.22.0-264b78b85774](sens-net/bngsim-0.22.0-264b78b85774/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per run:

| model | BNGsim | AMICI |
|---|--:|--:|
| [Jaruszewicz-Blonska 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Jaruszewicz-Blonska-2023/reduced_onoff/reduced_onoff.bngl) | **13.6 ms** | 37.3 ms |
| [Erickson 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/igf1r_ligand_binding_erickson2019/igf1r_ligand_binding_erickson2019.bngl) | **10.8 ms** | 58.8 ms |
| [Erickson 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/igf1r_ligand_binding_erickson2019/igf1r_ligand_binding_erickson2019.bngl) | **5.81 ms** | 58.5 ms |
| [Kirsch 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/p38atf2_binding/p38atf2_binding.bngl) | **65.9 ms** | 71.4 ms |
| [Kirsch 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/p38atf2_binding/p38atf2_binding.bngl) | **20.5 ms** | 65.6 ms |
| [Salazar-Cavazos 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/multisite_egfr_phosphorylation_salazarcavazos2020/multisite_egfr_phosphorylation_salazarcavazos2020.bngl) | **187 ms** | 1.04 s |
| [Salazar-Cavazos 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/multisite_egfr_phosphorylation_salazarcavazos2020/multisite_egfr_phosphorylation_salazarcavazos2020.bngl) | **57.3 ms** | 1.12 s |
| [Rukhlenko 2022 (SKMEL-133)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_skmel133_bmra_exact/cstar_skmel133_bmra_exact.bngl) | **367 ms** | 1.67 s |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | **133 ms** | 2.13 s |
| [Rukhlenko 2022 (TrkA)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trka/cstar_trka.bngl) | – | unsupported |
| [Rukhlenko 2022 (TrkA)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trka/cstar_trka.bngl) | – | unsupported |
| [Rukhlenko 2022 (TrkB)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trkb/cstar_trkb.bngl) | – | unsupported |
| [Rukhlenko 2022 (TrkB)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trkb/cstar_trkb.bngl) | – | unsupported |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl) | 6.03 s | **5.97 s** |
| **BNGsim speedup** |  | **5.0×** [0.99×, 20×]<br><sub>faster on 9 of 10; times not checked for correctness</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one run</summary>

| model | BNGsim | AMICI |
|---|--:|--:|
| [Jaruszewicz-Blonska 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Jaruszewicz-Blonska-2023/reduced_onoff/reduced_onoff.bngl) | **2.37 s** | 33.3 s |
| [Erickson 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/igf1r_ligand_binding_erickson2019/igf1r_ligand_binding_erickson2019.bngl) | **4.27 s** | 29.7 s |
| [Erickson 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/igf1r_ligand_binding_erickson2019/igf1r_ligand_binding_erickson2019.bngl) | **3.84 s** | 28.3 s |
| [Kirsch 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/p38atf2_binding/p38atf2_binding.bngl) | **4.10 s** | 30.9 s |
| [Kirsch 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Kirsch-2020/p38atf2_binding/p38atf2_binding.bngl) | **4.13 s** | 33.5 s |
| [Salazar-Cavazos 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/multisite_egfr_phosphorylation_salazarcavazos2020/multisite_egfr_phosphorylation_salazarcavazos2020.bngl) | **15.5 s** | 49.6 s |
| [Salazar-Cavazos 2020](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/multisite_egfr_phosphorylation_salazarcavazos2020/multisite_egfr_phosphorylation_salazarcavazos2020.bngl) | **15.3 s** | 49.6 s |
| [Rukhlenko 2022 (SKMEL-133)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_skmel133_bmra_exact/cstar_skmel133_bmra_exact.bngl) | **9.77 s** | 57.4 s |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | **15.6 s** | 57.9 s |
| [Rukhlenko 2022 (TrkA)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trka/cstar_trka.bngl) | – | unsupported |
| [Rukhlenko 2022 (TrkA)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trka/cstar_trka.bngl) | – | unsupported |
| [Rukhlenko 2022 (TrkB)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trkb/cstar_trkb.bngl) | – | unsupported |
| [Rukhlenko 2022 (TrkB)](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/pybnf-jobs/Rukhlenko-2022/cstar_trkb/cstar_trkb.bngl) | – | unsupported |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl) | **52.7 s** | 5.07 min |
| **BNGsim speedup** |  | **6.4×** [3.2×, 14×]<br><sub>faster on 10 of 10; times not checked for correctness</sub> |

</details>

AMICI computes the gradient by its adjoint method; BNGsim computes it from its forward sensitivities.


### ode-antimony: ODE simulation of Antimony models

This suite tests ODE simulation of Antimony files converted from ode-net and ode-sbml models. Each model has two tests: BNGsim on the Antimony file against BNGsim on the original file (self-consistency), and BNGsim against the reference simulators (with references). Full record: [bngsim-0.22.0-264b78b85774](ode-antimony/bngsim-0.22.0-264b78b85774/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per run:

| model | BNGsim | libRoadRunner | COPASI | AMICI |
|---|--:|--:|--:|--:|
| [Lang 2024](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/cell_cycle_oscillator_lang2024/cell_cycle_oscillator_lang2024.bngl) | 5.92 ms | **4.92 ms** | 52.5 ms | 10.0 ms |
| [Pappalardo 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000666/BIOMD0000000666_url.xml) | 9.58 ms | **8.55 ms** | crash | 18.1 ms |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl) | **8.38 ms** | 11.5 ms | 280 ms | 22.1 ms |
| [Hat 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000943/Hat2016.xml) | 11.1 ms | **10.4 ms** | 106 ms | 18.5 ms |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | **9.35 ms** | 15.7 ms | 563 ms | 14.4 ms |
| [Gianì 2019](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000883/Giani2019.xml) | 8.48 ms | **7.65 ms** | 87.8 ms | 12.5 ms |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl) | **259 ms** | 627 ms | 3.96 s | 1.30 s |
| [Nishio 2008](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000571/BIOMD0000000571_url.xml) | **5.68 ms** | 7.12 ms | 114 ms | 13.0 ms |
| [Fröhlich 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_adaptive_resistance_frohlich2023/mapk_adaptive_resistance_frohlich2023_preeq.bngl) | **1.74 s** | 24.2 s | 23.6 min | too slow |
| [Ouzounoglou 2014](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000559/BIOMD0000000559_url.xml) | **2.85 ms** | 5.52 ms | 108 ms | 23.2 ms |
| **BNGsim speedup** |  | **1.3×** [0.83×, 14×]<br><sub>faster on 6 of 10</sub> | **20×** [8.9×, 813×]<br><sub>faster on 9 of 9; 1 crash</sub> | **1.9×** [1.5×, 8.1×]<br><sub>faster on 9 of 9; 1 too slow</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one run</summary>

| model | BNGsim | libRoadRunner | COPASI | AMICI |
|---|--:|--:|--:|--:|
| [Lang 2024](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/cell_cycle_oscillator_lang2024/cell_cycle_oscillator_lang2024.bngl) | 1.15 s | **730 ms** | 871 ms | 29.8 s |
| [Pappalardo 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000666/BIOMD0000000666_url.xml) | 1.04 s | **299 ms** | crash | 30.5 s |
| [Kocieniewski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/scaffolded_mapk_cascade_kocieniewski2012/scaffolded_mapk_cascade_kocieniewski2012.bngl) | 5.12 s | **2.71 s** | 3.44 s | 41.1 s |
| [Hat 2016](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000943/Hat2016.xml) | 1.13 s | **406 ms** | 769 ms | 33.9 s |
| [Barua 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/shp2_regulation_and_function_barua2007/shp2_regulation_and_function_barua2007.bngl) | 10.7 s | **5.63 s** | 6.25 s | 1.06 min |
| [Gianì 2019](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000883/Giani2019.xml) | 1.50 s | **477 ms** | 842 ms | 32.5 s |
| [Blinov 2006](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/combinatorial_egfr_signaling_blinov2006/combinatorial_egfr_signaling_blinov2006.bngl) | 38.7 s | **32.7 s** | 39.1 s | 4.98 min |
| [Nishio 2008](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000571/BIOMD0000000571_url.xml) | 1.45 s | **432 ms** | 739 ms | 35.7 s |
| [Fröhlich 2023](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/mapk_adaptive_resistance_frohlich2023/mapk_adaptive_resistance_frohlich2023_preeq.bngl) | **3.95 min** | 7.44 min | 31.8 min | too slow |
| [Ouzounoglou 2014](https://raw.githubusercontent.com/sys-bio/temp-biomodels/6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000559/BIOMD0000000559_url.xml) | 1.57 s | **306 ms** | 943 ms | 37.0 s |
| **BNGsim speedup** |  | **0.43×** [0.19×, 1.9×]<br><sub>faster on 1 of 10</sub> | **0.67×** [0.51×, 8.0×]<br><sub>faster on 2 of 9; 1 crash</sub> | **24×** [6.0×, 30×]<br><sub>faster on 9 of 9; 1 too slow</sub> |

</details>


### sens-sbml: forward sensitivities of SBML models

This suite tests forward sensitivity analysis of SBML models from the PEtab benchmark collection. Full record: [bngsim-0.22.0-264b78b85774](sens-sbml/bngsim-0.22.0-264b78b85774/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per run:

| model | BNGsim | libRoadRunner | AMICI |
|---|--:|--:|--:|
| [Armistead 2024](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Armistead_CellDeathDis2024/model_Armistead_CellDeathDis2024.xml) | **8.65 ms** | 26.9 ms | 16.9 ms |
| [Boehm 2014](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Boehm_JProteomeRes2014/model_Boehm_JProteomeRes2014.xml) | **6.34 ms** | 12.7 ms | 15.3 ms |
| [Sneyd 2002](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Sneyd_PNAS2002/model_Sneyd_PNAS2002.xml) | **47.1 ms** | 131 ms | 81.6 ms |
| [Fujita 2010](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Fujita_SciSignal2010/model_Fujita_SciSignal2010.xml) | **65.4 ms** | 158 ms | 159 ms |
| [Raia 2011](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Raia_CancerResearch2011/model_Raia_CancerResearch2011.xml) | **59.8 ms** | 151 ms | 132 ms |
| [Giordano 2020](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Giordano_Nature2020/model_Giordano_Nature2020.xml) | 35.7 ms | 139 ms | **30.7 ms** |
| [Zheng 2012](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Zheng_PNAS2012/model_Zheng_PNAS2012.xml) | **56.0 ms** | 166 ms | 69.0 ms |
| [Bachmann 2011](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Bachmann_MSB2011/model_Bachmann_MSB2011.xml) | **1.02 s** | 1.77 s | 1.27 s |
| [Smith 2013](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Smith_BMCSystBiol2013/model_Smith_BMCSystBiol2013.xml) | 7.81 s | 11.4 s | **6.75 s** |
| [Lucarelli 2018](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Lucarelli_CellSystems2018/model_Lucarelli_CellSystems2018.xml) | **1.10 s** | 3.09 s | 1.70 s |
| **BNGsim speedup** |  | **2.6×** [1.5×, 3.9×]<br><sub>faster on 10 of 10; time estimated from plain runs</sub> | **1.6×** [0.86×, 2.4×]<br><sub>faster on 8 of 10</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one run</summary>

| model | BNGsim | libRoadRunner | AMICI |
|---|--:|--:|--:|
| [Armistead 2024](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Armistead_CellDeathDis2024/model_Armistead_CellDeathDis2024.xml) | 797 ms | **111 ms** | 30.5 s |
| [Boehm 2014](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Boehm_JProteomeRes2014/model_Boehm_JProteomeRes2014.xml) | 828 ms | **77.8 ms** | 31.8 s |
| [Sneyd 2002](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Sneyd_PNAS2002/model_Sneyd_PNAS2002.xml) | 2.13 s | **410 ms** | 28.2 s |
| [Fujita 2010](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Fujita_SciSignal2010/model_Fujita_SciSignal2010.xml) | 763 ms | **483 ms** | 35.0 s |
| [Raia 2011](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Raia_CancerResearch2011/model_Raia_CancerResearch2011.xml) | 861 ms | **478 ms** | 31.0 s |
| [Giordano 2020](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Giordano_Nature2020/model_Giordano_Nature2020.xml) | 8.06 s | **536 ms** | 36.3 s |
| [Zheng 2012](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Zheng_PNAS2012/model_Zheng_PNAS2012.xml) | 2.43 s | **621 ms** | 31.1 s |
| [Bachmann 2011](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Bachmann_MSB2011/model_Bachmann_MSB2011.xml) | **2.94 s** | 3.04 s | 37.3 s |
| [Smith 2013](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Smith_BMCSystBiol2013/model_Smith_BMCSystBiol2013.xml) | 22.0 s | **13.9 s** | 56.6 s |
| [Lucarelli 2018](https://raw.githubusercontent.com/Benchmarking-Initiative/Benchmark-Models-PEtab/4d2085084b289f6215a95475b1ee639fd7d42283/Benchmark-Models/Lucarelli_CellSystems2018/model_Lucarelli_CellSystems2018.xml) | **3.31 s** | 3.35 s | 46.5 s |
| **BNGsim speedup** |  | **0.38×** [0.066×, 1.0×]<br><sub>faster on 2 of 10; time estimated from plain runs</sub> | **14×** [2.6×, 46×]<br><sub>faster on 10 of 10</sub> |

</details>

libRoadRunner has no forward sensitivities of its own here, so its time is that of central finite differences: 2N of its plain runs for N parameters, which is how its users get the same derivatives.


### nf-xml-aggregation: network-free simulation of aggregation models (RuleMonkey in BNGsim)

This suite tests network-free simulation of multivalent aggregation models, read from the BioNetGen XML files generated from published BNGL models. Network-free simulation applies the rules of a model directly, without generating its reaction network. Each model is tested with both of BNGsim's network-free methods: nf_reject, which uses the NFsim code built into BNGsim, and nf_exact, which uses the built-in RuleMonkey code. Full record: [bngsim-0.22.0-264b78b85774](nf-xml-aggregation/bngsim-0.22.0-264b78b85774/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per trajectory:

| model | BNGsim (RuleMonkey) | BioNetGen 2 (NFsim) |
|---|--:|--:|
| [Goldstein 1980](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_heterogeneity_goldstein1980/blbr_heterogeneity_goldstein1980.bngl) | **176 ms** | 554 ms |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007.bngl) | **8.68 s** | 8.69 s |
| [McMillan 2021](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tnf_tnfr1_sequential_binding_mcmillan2021/tnf_tnfr1_sequential_binding_mcmillan2021.bngl) | **868 ms** | 1.02 s |
| [Macken 1982](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_solution_macken1982/tlbr_solution_macken1982.bngl) | **57.7 ms** | 410 ms |
| [Yang 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_yang2008/tlbr_yang2008.bngl) | **89.2 ms** | 497 ms |
| [Dembo 1978](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_dembo1978/blbr_dembo1978.bngl) | **1.40 s** | 2.99 s |
| [Posner 1995](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_rings_posner1995/blbr_rings_posner1995.bngl) | **4.22 s** | 7.39 s |
| [Monine 2010](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_steric_monine2010/tlbr_steric_monine2010.bngl) | **298 ms** | 3.77 s |
| [Posner 2004](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_cooperativity_posner2004/blbr_cooperativity_posner2004.bngl) | **611 ms** | 1.23 s |
| [Mitra 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/egfr_oligomerization_mitra2019/egfr_oligomerization_mitra2019.bngl) | **14.3 s** | 31.7 s |
| **BNGsim speedup** |  | **2.2×** [1.0×, 13×]<br><sub>faster on 10 of 10</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one ensemble of trajectories</summary>

| model | BNGsim (RuleMonkey) | BioNetGen 2 (NFsim) |
|---|--:|--:|
| [Goldstein 1980](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_heterogeneity_goldstein1980/blbr_heterogeneity_goldstein1980.bngl) | **4.53 s** | 11.2 s |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007.bngl) | 19.3 s | **17.4 s** |
| [McMillan 2021](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tnf_tnfr1_sequential_binding_mcmillan2021/tnf_tnfr1_sequential_binding_mcmillan2021.bngl) | **18.8 s** | 20.6 s |
| [Macken 1982](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_solution_macken1982/tlbr_solution_macken1982.bngl) | **2.13 s** | 12.1 s |
| [Yang 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_yang2008/tlbr_yang2008.bngl) | **2.74 s** | 9.90 s |
| [Dembo 1978](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_dembo1978/blbr_dembo1978.bngl) | **14.9 s** | 29.8 s |
| [Posner 1995](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_rings_posner1995/blbr_rings_posner1995.bngl) | **22.1 s** | 37.4 s |
| [Monine 2010](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_steric_monine2010/tlbr_steric_monine2010.bngl) | **4.39 s** | 38.1 s |
| [Posner 2004](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_cooperativity_posner2004/blbr_cooperativity_posner2004.bngl) | **13.9 s** | 24.4 s |
| [Mitra 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/egfr_oligomerization_mitra2019/egfr_oligomerization_mitra2019.bngl) | **30.7 s** | 1.06 min |
| **BNGsim speedup** |  | **2.0×** [0.90×, 8.7×]<br><sub>faster on 9 of 10</sub> |

</details>

BioNetGen 2 (NFsim) is the standalone NFsim program, run the way its users run it: BNG2.pl starts it as a new process for each trajectory, so its time includes that start-up. BNGsim's two methods run in the same process throughout.


### nf-xml-aggregation: network-free simulation of aggregation models (NFsim built into BNGsim)

This suite tests network-free simulation of multivalent aggregation models, read from the BioNetGen XML files generated from published BNGL models. Network-free simulation applies the rules of a model directly, without generating its reaction network. Each model is tested with both of BNGsim's network-free methods: nf_reject, which uses the NFsim code built into BNGsim, and nf_exact, which uses the built-in RuleMonkey code. Full record: [bngsim-0.22.0-264b78b85774](nf-xml-aggregation/bngsim-0.22.0-264b78b85774/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per trajectory:

| model | BNGsim (NFsim) | BioNetGen 2 (NFsim) |
|---|--:|--:|
| [Goldstein 1980](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_heterogeneity_goldstein1980/blbr_heterogeneity_goldstein1980.bngl) | **218 ms** | 559 ms |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007.bngl) | 9.04 s | **8.70 s** |
| [McMillan 2021](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tnf_tnfr1_sequential_binding_mcmillan2021/tnf_tnfr1_sequential_binding_mcmillan2021.bngl) | **749 ms** | 1.02 s |
| [Macken 1982](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_solution_macken1982/tlbr_solution_macken1982.bngl) | **117 ms** | 413 ms |
| [Yang 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_yang2008/tlbr_yang2008.bngl) | **221 ms** | 506 ms |
| [Dembo 1978](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_dembo1978/blbr_dembo1978.bngl) | **2.91 s** | 2.98 s |
| [Posner 1995](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_rings_posner1995/blbr_rings_posner1995.bngl) | 8.00 s | **7.46 s** |
| [Monine 2010](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_steric_monine2010/tlbr_steric_monine2010.bngl) | **3.76 s** | 3.81 s |
| [Posner 2004](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_cooperativity_posner2004/blbr_cooperativity_posner2004.bngl) | **970 ms** | 1.23 s |
| [Mitra 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/egfr_oligomerization_mitra2019/egfr_oligomerization_mitra2019.bngl) | 37.1 s | **31.7 s** |
| **BNGsim speedup** |  | **1.1×** [0.85×, 3.5×]<br><sub>faster on 7 of 10</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one ensemble of trajectories</summary>

| model | BNGsim (NFsim) | BioNetGen 2 (NFsim) |
|---|--:|--:|
| [Goldstein 1980](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_heterogeneity_goldstein1980/blbr_heterogeneity_goldstein1980.bngl) | **5.34 s** | 11.3 s |
| [Rubenstein 2007](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/prion_nucleated_polymerization_rubenstein2007/prion_nucleated_polymerization_rubenstein2007.bngl) | 18.8 s | **17.3 s** |
| [McMillan 2021](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tnf_tnfr1_sequential_binding_mcmillan2021/tnf_tnfr1_sequential_binding_mcmillan2021.bngl) | **17.9 s** | 20.9 s |
| [Macken 1982](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_solution_macken1982/tlbr_solution_macken1982.bngl) | **3.34 s** | 8.13 s |
| [Yang 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_yang2008/tlbr_yang2008.bngl) | **5.21 s** | 10.1 s |
| [Dembo 1978](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_dembo1978/blbr_dembo1978.bngl) | 30.0 s | **29.8 s** |
| [Posner 1995](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_rings_posner1995/blbr_rings_posner1995.bngl) | 42.3 s | **37.7 s** |
| [Monine 2010](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tlbr_steric_monine2010/tlbr_steric_monine2010.bngl) | 40.4 s | **38.1 s** |
| [Posner 2004](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/blbr_cooperativity_posner2004/blbr_cooperativity_posner2004.bngl) | **20.7 s** | 24.5 s |
| [Mitra 2019](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/egfr_oligomerization_mitra2019/egfr_oligomerization_mitra2019.bngl) | 1.31 min | **1.05 min** |
| **BNGsim speedup** |  | **1.1×** [0.80×, 2.4×]<br><sub>faster on 5 of 10</sub> |

</details>

BioNetGen 2 (NFsim) is the standalone NFsim program, run the way its users run it: BNG2.pl starts it as a new process for each trajectory, so its time includes that start-up. BNGsim's two methods run in the same process throughout.


### nf-xml-signaling: network-free simulation of signaling models (RuleMonkey in BNGsim)

This suite tests network-free simulation of signaling and gene circuit models, read from the BioNetGen XML files generated from published BNGL models. Each model is tested with both of BNGsim's network-free methods: nf_reject, which uses the NFsim code built into BNGsim, and nf_exact, which uses the built-in RuleMonkey code. Full record: [bngsim-0.22.0-264b78b85774](nf-xml-signaling/bngsim-0.22.0-264b78b85774/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per trajectory:

| model | BNGsim (RuleMonkey) | BioNetGen 2 (NFsim) |
|---|--:|--:|
| [Dushek 2011](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/membrane_anchored_multisite_phosphorylation_dushek2011/membrane_anchored_multisite_phosphorylation_dushek2011.bngl) | **12.5 ms** | 613 ms |
| [Cortes 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/lambda_switch_cortes2017/lambda_switch_cortes2017_pergenome.bngl) | **776 ms** | 936 ms |
| [Arkin 1998](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e511c4acb367898758dc7794ed89157428d73cb9/models/lambda_switch_arkin1998/lambda_switch_arkin1998_fullcircuit_exact.bngl) | **3.34 s** | 5.22 s |
| [Dolan 2015](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/dc5c8a028485c8fcd206d26a667f166a40cccd92/models/p53_nhej_dolan2015/p53_nhej_dolan2015.bngl) | **6.78 s** | 29.6 s |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl) | **6.57 s** | 10.2 s |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl) | **361 ms** | 928 ms |
| [Michalski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/camkii_holoenzyme_activation_michalski2012/camkii_holoenzyme_activation_michalski2012_nfsim.bngl) | **55.6 ms** | 461 ms |
| [Chylek 2014](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_chylek2014/tcr_signaling_chylek2014.bngl) | **10.2 s** | 17.0 s |
| [Creamer 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/erbb_receptor_signaling_creamer2012/erbb_receptor_signaling_creamer2012.bngl) | **15.5 s** | 20.2 s |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl) | 46.9 s | **35.2 s** |
| **BNGsim speedup** |  | **1.6×** [0.75×, 49×]<br><sub>faster on 9 of 10</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one ensemble of trajectories</summary>

| model | BNGsim (RuleMonkey) | BioNetGen 2 (NFsim) |
|---|--:|--:|
| [Dushek 2011](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/membrane_anchored_multisite_phosphorylation_dushek2011/membrane_anchored_multisite_phosphorylation_dushek2011.bngl) | **1.91 s** | 1.01 min |
| [Cortes 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/lambda_switch_cortes2017/lambda_switch_cortes2017_pergenome.bngl) | **16.6 s** | 18.6 s |
| [Arkin 1998](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e511c4acb367898758dc7794ed89157428d73cb9/models/lambda_switch_arkin1998/lambda_switch_arkin1998_fullcircuit_exact.bngl) | **10.9 s** | 15.7 s |
| [Dolan 2015](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/dc5c8a028485c8fcd206d26a667f166a40cccd92/models/p53_nhej_dolan2015/p53_nhej_dolan2015.bngl) | **14.2 s** | 30.0 s |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl) | **7.32 s** | 9.85 s |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl) | **3.28 s** | 4.62 s |
| [Michalski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/camkii_holoenzyme_activation_michalski2012/camkii_holoenzyme_activation_michalski2012_nfsim.bngl) | **2.54 s** | 11.3 s |
| [Chylek 2014](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_chylek2014/tcr_signaling_chylek2014.bngl) | **12.0 s** | 17.6 s |
| [Creamer 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/erbb_receptor_signaling_creamer2012/erbb_receptor_signaling_creamer2012.bngl) | **19.7 s** | 20.6 s |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl) | 48.0 s | **35.8 s** |
| **BNGsim speedup** |  | **1.4×** [0.75×, 32×]<br><sub>faster on 9 of 10</sub> |

</details>

BioNetGen 2 (NFsim) is the standalone NFsim program, run the way its users run it: BNG2.pl starts it as a new process for each trajectory, so its time includes that start-up. BNGsim's two methods run in the same process throughout.


### nf-xml-signaling: network-free simulation of signaling models (NFsim built into BNGsim)

This suite tests network-free simulation of signaling and gene circuit models, read from the BioNetGen XML files generated from published BNGL models. Each model is tested with both of BNGsim's network-free methods: nf_reject, which uses the NFsim code built into BNGsim, and nf_exact, which uses the built-in RuleMonkey code. Full record: [bngsim-0.22.0-264b78b85774](nf-xml-signaling/bngsim-0.22.0-264b78b85774/README.md).

**Repeat runs** (the model already loaded and, where the simulator compiles it, compiled), per trajectory:

| model | BNGsim (NFsim) | BioNetGen 2 (NFsim) |
|---|--:|--:|
| [Dushek 2011](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/membrane_anchored_multisite_phosphorylation_dushek2011/membrane_anchored_multisite_phosphorylation_dushek2011.bngl) | **79.1 ms** | 569 ms |
| [Cortes 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/lambda_switch_cortes2017/lambda_switch_cortes2017_pergenome.bngl) | **786 ms** | 935 ms |
| [Arkin 1998](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e511c4acb367898758dc7794ed89157428d73cb9/models/lambda_switch_arkin1998/lambda_switch_arkin1998_fullcircuit_exact.bngl) | **5.12 s** | 5.30 s |
| [Dolan 2015](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/dc5c8a028485c8fcd206d26a667f166a40cccd92/models/p53_nhej_dolan2015/p53_nhej_dolan2015.bngl) | **1.44 s** | 29.6 s |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl) | 11.1 s | **10.4 s** |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl) | **651 ms** | 921 ms |
| [Michalski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/camkii_holoenzyme_activation_michalski2012/camkii_holoenzyme_activation_michalski2012_nfsim.bngl) | **175 ms** | 457 ms |
| [Chylek 2014](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_chylek2014/tcr_signaling_chylek2014.bngl) | 18.6 s | **17.5 s** |
| [Creamer 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/erbb_receptor_signaling_creamer2012/erbb_receptor_signaling_creamer2012.bngl) | **20.5 s** | 20.6 s |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl) | 41.4 s | **35.7 s** |
| **BNGsim speedup** |  | **1.1×** [0.86×, 21×]<br><sub>faster on 7 of 10</sub> |

<details>
<summary>One run from scratch (load the model, compile it where the simulator does, and run it once), for one ensemble of trajectories</summary>

| model | BNGsim (NFsim) | BioNetGen 2 (NFsim) |
|---|--:|--:|
| [Dushek 2011](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/membrane_anchored_multisite_phosphorylation_dushek2011/membrane_anchored_multisite_phosphorylation_dushek2011.bngl) | **8.68 s** | 36.7 s |
| [Cortes 2017](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/lambda_switch_cortes2017/lambda_switch_cortes2017_pergenome.bngl) | **16.8 s** | 18.7 s |
| [Arkin 1998](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e511c4acb367898758dc7794ed89157428d73cb9/models/lambda_switch_arkin1998/lambda_switch_arkin1998_fullcircuit_exact.bngl) | 16.7 s | **16.0 s** |
| [Dolan 2015](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/dc5c8a028485c8fcd206d26a667f166a40cccd92/models/p53_nhej_dolan2015/p53_nhej_dolan2015.bngl) | **10.0 s** | 29.4 s |
| [Faeder 2003](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/early_fceri_signaling_faeder2003/early_fceri_signaling_faeder2003.bngl) | 11.5 s | **10.2 s** |
| [Rohrs 2018](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/car_cd3zeta_phosphorylation_rohrs2018/car_cd3zeta_phosphorylation_rohrs2018.bngl) | 4.76 s | **4.56 s** |
| [Michalski 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/camkii_holoenzyme_activation_michalski2012/camkii_holoenzyme_activation_michalski2012_nfsim.bngl) | **4.27 s** | 8.86 s |
| [Chylek 2014](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_chylek2014/tcr_signaling_chylek2014.bngl) | 20.5 s | **17.9 s** |
| [Creamer 2012](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/erbb_receptor_signaling_creamer2012/erbb_receptor_signaling_creamer2012.bngl) | 26.5 s | **20.6 s** |
| [Lipniacki 2008](https://raw.githubusercontent.com/wshlavacek/BNGL-Models/e1ea38cf2f14aad7d770188a142118ab61c02ace/models/tcr_signaling_bistability_lipniacki2008/tcr_signaling_bistability_lipniacki2008.bngl) | 41.4 s | **35.1 s** |
| **BNGsim speedup** |  | **0.96×** [0.77×, 4.2×]<br><sub>faster on 4 of 10</sub> |

</details>

BioNetGen 2 (NFsim) is the standalone NFsim program, run the way its users run it: BNG2.pl starts it as a new process for each trajectory, so its time includes that start-up. BNGsim's two methods run in the same process throughout.


## Sweeps

The sweeps, every one with its figure and data, are on [sweeps.md](sweeps.md); the front page shows those that compare BNGsim with another simulator ([README.md](README.md#sweeps-large-collections-of-models)).

## Parameter sharding

BNGsim computes sensitivities, the derivatives of a model's solution with respect to its parameters, by solving one extra set of equations for each parameter along with the model. It can divide the parameters into groups and solve the groups in parallel, which we call parameter sharding. We checked each way of dividing the parameters against the undivided calculation on one core, and we timed it against that calculation on a whole computer. These tests run only BNGsim and are not counted in the totals above. All 8 correctness tests passed. The [full results](sharding/bngsim-0.22.0-264b78b85774/README.md) and the data ([sharding.csv](sharding/bngsim-0.22.0-264b78b85774/sharding.csv)) give every configuration.

**Wall-clock and CPU time of parameter sharding where it pays.** This figure shows the models for which sharding pays, that is, for which it is at least 1.5 times faster than the undivided calculation with two or more workers (parallel processes). The CPU time is summed over all workers.

![Wall-clock and CPU time of parameter sharding where it pays](sharding/figures/benefit.svg)

**Speedup and parallel efficiency of parameter sharding.** This figure shows every model, including the small ones for which sharding costs more than it saves (a speedup below 1 in panel a). Points on the dotted line show perfect scaling. For multisite_egfr_phosphorylation_salazarcavazos2020 (fitted, 6 parameters), shp2_regulation_and_function_barua2007 (auto, 22 parameters) and multisite_egfr_phosphorylation_salazarcavazos2020 (auto, 24 parameters), one group on one worker, which is not sharding, was already 1.10 to 1.65 times as fast as the undivided calculation, so part of the speedup in panel a is not parallel work. Panel b measures every configuration against that one-group run.

![Speedup and parallel efficiency of parameter sharding](sharding/figures/speedup.svg)
