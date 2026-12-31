# Sweeps: large collections of models

Every sweep for bngsim 0.22.0. A sweep compares BNGsim with another simulator, or compares two settings of BNGsim, on every model in a large collection (a corpus), such as BioModels. Sweeps are not counted in the correctness totals of the front page, [README.md](README.md), which also shows the comparisons with other simulators.

## BNGsim compared with another simulator

A sweep runs BNGsim and one other simulator on every model of a large collection, such as BioModels. With hundreds of models, the brackets give the 10th and 90th percentiles of the ratios instead of the lowest and highest: 80% of the models lie between them. A model is compared only where both simulators finished and agreed; the last column says how many were not, and why, BNGsim's own failures first.

| sweep | compared with | models compared | BNGsim speedup: median [10th, 90th percentile] | BNGsim faster on | not compared, and why |
|---|---|--:|:-:|--:|---|
| [bngsim-run_network](sweeps/bngsim-run_network/bngsim-0.22.0-264b78b85774/summary.md) | BioNetGen 2 (run_network)<br><sub>ODE</sub> | 573 of 585<br><sub>BNGL models (.net)</sub> | **6.2×** [3.6×, 12×] | 569 of 573 (99.3%) | 1 BNGsim declined, 2 disagreed, 4 could not be prepared, 5 other simulator too slow |
| [bngsim-run_network-ssa](sweeps/bngsim-run_network-ssa/bngsim-0.22.0-264b78b85774/summary.md) | BioNetGen 2 (run_network)<br><sub>exact stochastic simulation</sub> | 419 of 425<br><sub>BNGL models (.net)</sub> | **11×** [2.5×, 27×] | 419 of 419 (100%) | 4 BNGsim too slow, 2 could not be prepared |
| [bngsim-nfsim](sweeps/bngsim-nfsim/bngsim-0.22.0-264b78b85774/summary.md) | BioNetGen 2 (NFsim)<br><sub>network-free: BNGsim (NFsim)</sub> | 211 of 227<br><sub>BNGL models (BNG-XML)</sub> | **21×** [1.0×, 185×] | 192 of 211 (91%) | 15 BNGsim too slow, 1 disagreed |
| [rm-nfsim](sweeps/rm-nfsim/bngsim-0.22.0-264b78b85774/summary.md) | BioNetGen 2 (NFsim)<br><sub>network-free: BNGsim (RuleMonkey)</sub> | 211 of 227<br><sub>BNGL models (BNG-XML)</sub> | **27×** [1.2×, 471×] | 195 of 211 (92%) | 15 BNGsim too slow, 1 BNGsim declined |
| [rr-net](sweeps/rr-net/bngsim-0.22.0-264b78b85774/summary.md) | libRoadRunner<br><sub>ODE</sub> | 573 of 585<br><sub>BNGL models (.net)</sub> | **0.88×** [0.58×, 1.6×] | 181 of 573 (32%) | 1 BNGsim declined, 2 disagreed, 5 other simulator failed, 4 could not be prepared |
| [rr-sbml](sweeps/rr-sbml/bngsim-0.22.0-264b78b85774/summary.md) | libRoadRunner<br><sub>ODE</sub> | 939 of 992<br><sub>BioModels (SBML)</sub> | **1.1×** [0.71×, 1.4×] | 591 of 939 (63%) | 7 BNGsim declined, 14 disagreed, 6 other simulator failed, 26 could not be prepared |
| [rr-antimony](sweeps/rr-antimony/bngsim-0.22.0-264b78b85774/summary.md) | libRoadRunner<br><sub>ODE</sub> | 117 of 117<br><sub>Antimony models</sub> | **0.88×** [0.80×, 1.0×] | 12 of 117 (10%) | none |
| [copasi-sbml](sweeps/copasi-sbml/bngsim-0.22.0-264b78b85774/summary.md) | COPASI<br><sub>ODE</sub> | 939 of 992<br><sub>BioModels (SBML)</sub> | **6.8×** [1.8×, 17×] | 925 of 939 (99%) | 7 BNGsim declined, 9 disagreed, 10 other simulator failed, 26 could not be prepared, 1 other simulator too slow |
| [amici-ode-net](sweeps/amici-ode-net/bngsim-0.22.0-264b78b85774/summary.md) | AMICI<br><sub>ODE</sub> | 507 of 585<br><sub>BNGL models (.net)</sub> | **1.6×** [0.97×, 3.1×] | 447 of 507 (88%) | 1 BNGsim declined, 26 disagreed, 33 other simulator failed, 4 could not be prepared, 14 other simulator too slow |
| [amici-ode-sbml](sweeps/amici-ode-sbml/bngsim-0.22.0-264b78b85774/summary.md) | AMICI<br><sub>ODE</sub> | 865 of 992<br><sub>BioModels (SBML)</sub> | **3.0×** [1.2×, 4.6×] | 838 of 865 (97%) | 7 BNGsim declined, 13 disagreed, 80 other simulator failed, 26 could not be prepared, 1 other simulator declined |
| [amici-ode-antimony](sweeps/amici-ode-antimony/bngsim-0.22.0-264b78b85774/summary.md) | AMICI<br><sub>ODE</sub> | 116 of 117<br><sub>Antimony models</sub> | **2.2×** [1.9×, 2.5×] | 116 of 116 (100%) | 1 other simulator failed |
| [amici-sens-net](sweeps/amici-sens-net/bngsim-0.22.0-264b78b85774/summary.md) | AMICI<br><sub>forward sensitivities</sub> | 468 of 585<br><sub>BNGL models (.net)</sub> | **2.1×** [1.4×, 3.5×] | 455 of 468 (97%) | 9 BNGsim declined, 3 disagreed, 84 other simulator failed, 4 could not be prepared, 13 other simulator too slow, 4 not timed |
| [amici-sens-sbml](sweeps/amici-sens-sbml/bngsim-0.22.0-264b78b85774/summary.md) | AMICI<br><sub>forward sensitivities</sub> | 792 of 992<br><sub>BioModels (SBML)</sub> | **1.7×** [0.75×, 2.7×] | 656 of 792 (83%) | 6 BNGsim too slow, 39 BNGsim declined, 20 disagreed, 90 other simulator failed, 33 could not be prepared, 2 other simulator too slow, 1 other simulator declined, 9 not timed |
| [amici-sens-antimony](sweeps/amici-sens-antimony/bngsim-0.22.0-264b78b85774/summary.md) | AMICI<br><sub>forward sensitivities</sub> | 76 of 117<br><sub>Antimony models</sub> | **1.9×** [1.4×, 2.4×] | 75 of 76 (99%) | 1 other simulator failed, 40 not timed |
| [bngsim-bng3-net](sweeps/bngsim-bng3-net/bngsim-0.22.0-264b78b85774/summary.md) | BioNetGen 3<br><sub>ODE</sub> | 564 of 585<br><sub>BNGL models (.net)</sub> | **8.0×** [3.7×, 21×] | 563 of 564 (99.8%) | 1 BNGsim declined, 2 disagreed, 14 other simulator failed, 4 could not be prepared |
| [bngsim-bng3-sbml](sweeps/bngsim-bng3-sbml/bngsim-0.22.0-264b78b85774/summary.md) | BioNetGen 3<br><sub>ODE</sub> | 782 of 992<br><sub>BioModels (SBML)</sub> | **48×** [16×, 201×] | 782 of 782 (100%) | 7 BNGsim declined, 11 disagreed, 8 other simulator failed, 26 could not be prepared, 158 does not apply |

## Figures

In each timing figure, a point is one model on which the two answers agreed, and the axes are logarithmic. Where an axis label says start-up included, the simulator was started as a new process for each run, and its time includes that start-up.

**BNGsim compared with BioNetGen 2 (run_network, and NFsim).** Sweeps: bngsim-run_network, bngsim-run_network-ssa and bngsim-nfsim.

![BNGsim compared with BioNetGen 2 (run_network, and NFsim)](sweeps/figures/legacy-parity.svg)

**BNGsim compared with BioNetGen 3.** Sweeps: bngsim-bng3-net and bngsim-bng3-sbml.

![BNGsim compared with BioNetGen 3](sweeps/figures/bng3-parity.svg)

**BNGsim compared with libRoadRunner.** Sweeps: rr-net, rr-sbml and rr-antimony.

![BNGsim compared with libRoadRunner](sweeps/figures/rr-parity.svg)

**BNGsim compared with COPASI.** Sweep: copasi-sbml.

![BNGsim compared with COPASI](sweeps/figures/copasi-parity.svg)

**BNGsim compared with AMICI.** Sweeps: amici-ode-net, amici-ode-sbml, amici-ode-antimony, amici-sens-net, amici-sens-sbml and amici-sens-antimony.

![BNGsim compared with AMICI](sweeps/figures/amici-parity.svg)

**BNGsim (RuleMonkey) compared with BNGsim (NFsim) and BioNetGen 2 (NFsim).** Sweep: rm-nfsim.

![BNGsim (RuleMonkey) compared with BNGsim (NFsim) and BioNetGen 2 (NFsim)](sweeps/figures/network-free.svg)

**BNGsim's default settings compared with the alternatives.** Sweeps: settings-ode-sbml, settings-ode-net, settings-sens-sbml and settings-sens-net.

![BNGsim's default settings compared with the alternatives](sweeps/figures/settings.svg)

**Size and structure of the models in each corpus.** Sweeps: structure-bngl-ode, structure-bngl-ssa, structure-bngl-nf, structure-biomodels and structure-ssys.

![Size and structure of the models in each corpus](sweeps/figures/structure.svg)

## Every sweep (25)

Agree gives the number of models on which the answers agreed (the rows of the sweep's rows.csv with the outcome PASS), and timed gives the number with a time. In a settings sweep, a model is still timed when one alternative setting disagrees with the default, so timed can be larger than agree. The summary of each sweep says how it was run and gives every outcome.

| sweep | corpus (models) | agree | timed | data | figure |
|---|---|--:|--:|---|---|
| [amici-ode-antimony](sweeps/amici-ode-antimony/bngsim-0.22.0-264b78b85774/summary.md) | ssys (117) | 116 of 117 | 116 of 117 | [rows.csv](sweeps/amici-ode-antimony/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/amici-parity.svg) |
| [amici-ode-net](sweeps/amici-ode-net/bngsim-0.22.0-264b78b85774/summary.md) | bngl-ode (585) | 507 of 585 | 507 of 585 | [rows.csv](sweeps/amici-ode-net/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/amici-parity.svg) |
| [amici-ode-sbml](sweeps/amici-ode-sbml/bngsim-0.22.0-264b78b85774/summary.md) | biomodels (992) | 865 of 992 | 865 of 992 | [rows.csv](sweeps/amici-ode-sbml/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/amici-parity.svg) |
| [amici-sens-antimony](sweeps/amici-sens-antimony/bngsim-0.22.0-264b78b85774/summary.md) | ssys (117) | 116 of 117 | 76 of 117 | [rows.csv](sweeps/amici-sens-antimony/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/amici-parity.svg) |
| [amici-sens-net](sweeps/amici-sens-net/bngsim-0.22.0-264b78b85774/summary.md) | bngl-ode (585) | 472 of 585 | 468 of 585 | [rows.csv](sweeps/amici-sens-net/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/amici-parity.svg) |
| [amici-sens-sbml](sweeps/amici-sens-sbml/bngsim-0.22.0-264b78b85774/summary.md) | biomodels (992) | 801 of 992 | 792 of 992 | [rows.csv](sweeps/amici-sens-sbml/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/amici-parity.svg) |
| [bngsim-bng3-net](sweeps/bngsim-bng3-net/bngsim-0.22.0-264b78b85774/summary.md) | bngl-ode (585) | 564 of 585 | 564 of 585 | [rows.csv](sweeps/bngsim-bng3-net/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/bng3-parity.svg) |
| [bngsim-bng3-sbml](sweeps/bngsim-bng3-sbml/bngsim-0.22.0-264b78b85774/summary.md) | biomodels (992) | 782 of 992 | 782 of 992 | [rows.csv](sweeps/bngsim-bng3-sbml/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/bng3-parity.svg) |
| [bngsim-nfsim](sweeps/bngsim-nfsim/bngsim-0.22.0-264b78b85774/summary.md) | bngl-nf (227) | 211 of 227 | 211 of 227 | [rows.csv](sweeps/bngsim-nfsim/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/legacy-parity.svg) |
| [bngsim-run_network](sweeps/bngsim-run_network/bngsim-0.22.0-264b78b85774/summary.md) | bngl-ode (585) | 573 of 585 | 573 of 585 | [rows.csv](sweeps/bngsim-run_network/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/legacy-parity.svg) |
| [bngsim-run_network-ssa](sweeps/bngsim-run_network-ssa/bngsim-0.22.0-264b78b85774/summary.md) | bngl-ssa (425) | 419 of 425 | 419 of 425 | [rows.csv](sweeps/bngsim-run_network-ssa/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/legacy-parity.svg) |
| [copasi-sbml](sweeps/copasi-sbml/bngsim-0.22.0-264b78b85774/summary.md) | biomodels (992) | 939 of 992 | 939 of 992 | [rows.csv](sweeps/copasi-sbml/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/copasi-parity.svg) |
| [rm-nfsim](sweeps/rm-nfsim/bngsim-0.22.0-264b78b85774/summary.md) | bngl-nf (227) | 211 of 227 | 211 of 227 | [rows.csv](sweeps/rm-nfsim/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/network-free.svg) |
| [rr-antimony](sweeps/rr-antimony/bngsim-0.22.0-264b78b85774/summary.md) | ssys (117) | 117 of 117 | 117 of 117 | [rows.csv](sweeps/rr-antimony/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/rr-parity.svg) |
| [rr-net](sweeps/rr-net/bngsim-0.22.0-264b78b85774/summary.md) | bngl-ode (585) | 573 of 585 | 573 of 585 | [rows.csv](sweeps/rr-net/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/rr-parity.svg) |
| [rr-sbml](sweeps/rr-sbml/bngsim-0.22.0-264b78b85774/summary.md) | biomodels (992) | 939 of 992 | 939 of 992 | [rows.csv](sweeps/rr-sbml/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/rr-parity.svg) |
| [settings-ode-net](sweeps/settings-ode-net/bngsim-0.22.0-264b78b85774/summary.md) | bngl-ode (585) | 578 of 585 | 580 of 585 | [rows.csv](sweeps/settings-ode-net/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/settings.svg) |
| [settings-ode-sbml](sweeps/settings-ode-sbml/bngsim-0.22.0-264b78b85774/summary.md) | biomodels (992) | 955 of 992 | 959 of 992 | [rows.csv](sweeps/settings-ode-sbml/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/settings.svg) |
| [settings-sens-net](sweeps/settings-sens-net/bngsim-0.22.0-264b78b85774/summary.md) | bngl-ode (585) | 563 of 585 | 568 of 585 | [rows.csv](sweeps/settings-sens-net/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/settings.svg) |
| [settings-sens-sbml](sweeps/settings-sens-sbml/bngsim-0.22.0-264b78b85774/summary.md) | biomodels (992) | 900 of 992 | 901 of 992 | [rows.csv](sweeps/settings-sens-sbml/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/settings.svg) |
| [structure-biomodels](sweeps/structure-biomodels/bngsim-0.22.0-264b78b85774/summary.md) | biomodels (992) | 964 of 992 | – | [rows.csv](sweeps/structure-biomodels/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/structure.svg) |
| [structure-bngl-nf](sweeps/structure-bngl-nf/bngsim-0.22.0-264b78b85774/summary.md) | bngl-nf (227) | 226 of 227 | – | [rows.csv](sweeps/structure-bngl-nf/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/structure.svg) |
| [structure-bngl-ode](sweeps/structure-bngl-ode/bngsim-0.22.0-264b78b85774/summary.md) | bngl-ode (585) | 576 of 585 | – | [rows.csv](sweeps/structure-bngl-ode/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/structure.svg) |
| [structure-bngl-ssa](sweeps/structure-bngl-ssa/bngsim-0.22.0-264b78b85774/summary.md) | bngl-ssa (425) | 419 of 425 | – | [rows.csv](sweeps/structure-bngl-ssa/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/structure.svg) |
| [structure-ssys](sweeps/structure-ssys/bngsim-0.22.0-264b78b85774/summary.md) | ssys (117) | 117 of 117 | – | [rows.csv](sweeps/structure-ssys/bngsim-0.22.0-264b78b85774/rows.csv) | [view](sweeps/figures/structure.svg) |

This page is generated by `bench publish --index` from the published results, so it should not be edited by hand.
