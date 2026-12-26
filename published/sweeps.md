# Sweeps: large collections of models

Every sweep for bngsim 0.21.0. A sweep compares BNGsim with another simulator, or compares two settings of BNGsim, on every model in a large collection (a corpus), such as BioModels. Sweeps are not counted in the correctness totals of the front page, [README.md](README.md), which also shows the comparisons with other simulators.

## BNGsim compared with another simulator

A sweep runs BNGsim and one other simulator on every model of a large collection, such as BioModels. With hundreds of models, the brackets give the 10th and 90th percentiles of the ratios instead of the lowest and highest: 80% of the models lie between them. A model is compared only where both simulators finished and agreed; the last column says how many were not, and why, BNGsim's own failures first.

| sweep | compared with | models compared | BNGsim speedup: median [10th, 90th percentile] | BNGsim faster on | not compared, and why |
|---|---|--:|:-:|--:|---|
| [bngsim-run_network](sweeps/bngsim-run_network/bngsim-0.21.0-9396728b2e36/summary.md) | BioNetGen 2 (run_network)<br><sub>ODE</sub> | 564 of 585<br><sub>BNGL models (.net)</sub> | **7.1×** [4.1×, 16×] | 563 of 564 (99.8%) | 1 BNGsim declined, 2 disagreed, 13 could not be prepared, 5 other simulator too slow |
| [bngsim-run_network-ssa](sweeps/bngsim-run_network-ssa/bngsim-0.21.0-9396728b2e36/summary.md) | BioNetGen 2 (run_network)<br><sub>exact stochastic simulation</sub> | 417 of 425<br><sub>BNGL models (.net)</sub> | **11×** [2.5×, 27×] | 417 of 417 (100%) | 4 BNGsim too slow, 4 could not be prepared |
| [bngsim-nfsim](sweeps/bngsim-nfsim/bngsim-0.21.0-9396728b2e36/summary.md) | BioNetGen 2 (NFsim)<br><sub>network-free: BNGsim (NFsim)</sub> | 206 of 227<br><sub>BNGL models (BNG-XML)</sub> | **23×** [1.1×, 196×] | 192 of 206 (93%) | 13 BNGsim too slow, 1 BNGsim error, 1 disagreed, 1 other simulator failed, 5 other simulator too slow |
| [rm-nfsim](sweeps/rm-nfsim/bngsim-0.21.0-9396728b2e36/summary.md) | BioNetGen 2 (NFsim)<br><sub>network-free: BNGsim (RuleMonkey)</sub> | 206 of 227<br><sub>BNGL models (BNG-XML)</sub> | **26×** [0.84×, 437×] | 179 of 206 (87%) | 18 BNGsim too slow, 1 BNGsim declined, 2 not timed |
| [rr-net](sweeps/rr-net/bngsim-0.21.0-9396728b2e36/summary.md) | libRoadRunner<br><sub>ODE</sub> | 564 of 585<br><sub>BNGL models (.net)</sub> | **1.0×** [0.78×, 1.8×] | 286 of 564 (51%) | 1 BNGsim declined, 2 disagreed, 5 other simulator failed, 13 could not be prepared |
| [rr-sbml](sweeps/rr-sbml/bngsim-0.21.0-9396728b2e36/summary.md) | libRoadRunner<br><sub>ODE</sub> | 938 of 992<br><sub>BioModels (SBML)</sub> | **1.1×** [0.66×, 1.6×] | 548 of 938 (58%) | 7 BNGsim declined, 15 disagreed, 6 other simulator failed, 26 could not be prepared |
| [rr-antimony](sweeps/rr-antimony/bngsim-0.21.0-9396728b2e36/summary.md) | libRoadRunner<br><sub>ODE</sub> | 117 of 117<br><sub>Antimony models</sub> | **1.1×** [1.0×, 1.2×] | 107 of 117 (91%) | none |
| [copasi-sbml](sweeps/copasi-sbml/bngsim-0.21.0-9396728b2e36/summary.md) | COPASI<br><sub>ODE</sub> | 939 of 992<br><sub>BioModels (SBML)</sub> | **7.2×** [1.8×, 17×] | 924 of 939 (98%) | 7 BNGsim declined, 9 disagreed, 10 other simulator failed, 26 could not be prepared, 1 other simulator too slow |
| [amici-ode-net](sweeps/amici-ode-net/bngsim-0.21.0-9396728b2e36/summary.md) | AMICI<br><sub>ODE</sub> | 507 of 585<br><sub>BNGL models (.net)</sub> | **1.9×** [1.1×, 3.6×] | 479 of 507 (94%) | 1 BNGsim declined, 26 disagreed, 23 other simulator failed, 13 could not be prepared, 15 other simulator too slow |
| [amici-ode-sbml](sweeps/amici-ode-sbml/bngsim-0.21.0-9396728b2e36/summary.md) | AMICI<br><sub>ODE</sub> | 865 of 992<br><sub>BioModels (SBML)</sub> | **3.0×** [1.3×, 5.7×] | 832 of 865 (96%) | 7 BNGsim declined, 13 disagreed, 80 other simulator failed, 26 could not be prepared, 1 other simulator declined |
| [amici-ode-antimony](sweeps/amici-ode-antimony/bngsim-0.21.0-9396728b2e36/summary.md) | AMICI<br><sub>ODE</sub> | 116 of 117<br><sub>Antimony models</sub> | **2.7×** [2.1×, 3.0×] | 116 of 116 (100%) | 1 other simulator failed |
| [amici-sens-net](sweeps/amici-sens-net/bngsim-0.21.0-9396728b2e36/summary.md) | AMICI<br><sub>forward sensitivities</sub> | 466 of 585<br><sub>BNGL models (.net)</sub> | **2.2×** [1.4×, 3.5×] | 449 of 466 (96%) | 1 BNGsim too slow, 19 BNGsim declined, 2 disagreed, 70 other simulator failed, 14 could not be prepared, 9 other simulator too slow, 4 not timed |
| [amici-sens-sbml](sweeps/amici-sens-sbml/bngsim-0.21.0-9396728b2e36/summary.md) | AMICI<br><sub>forward sensitivities</sub> | 790 of 992<br><sub>BioModels (SBML)</sub> | **1.6×** [0.71×, 2.7×] | 635 of 790 (80%) | 9 BNGsim too slow, 1 BNGsim error, 53 BNGsim declined, 18 disagreed, 75 other simulator failed, 34 could not be prepared, 2 other simulator too slow, 1 other simulator declined, 9 not timed |
| [amici-sens-antimony](sweeps/amici-sens-antimony/bngsim-0.21.0-9396728b2e36/summary.md) | AMICI<br><sub>forward sensitivities</sub> | 76 of 117<br><sub>Antimony models</sub> | **2.0×** [1.4×, 2.5×] | 75 of 76 (99%) | 1 other simulator failed, 40 not timed |
| [bngsim-bng3-net](sweeps/bngsim-bng3-net/bngsim-0.21.0-9396728b2e36/summary.md) | BioNetGen 3<br><sub>ODE</sub> | 555 of 585<br><sub>BNGL models (.net)</sub> | **9.4×** [4.5×, 24×] | 553 of 555 (99.6%) | 1 BNGsim declined, 2 disagreed, 14 other simulator failed, 13 could not be prepared |
| [bngsim-bng3-sbml](sweeps/bngsim-bng3-sbml/bngsim-0.21.0-9396728b2e36/summary.md) | BioNetGen 3<br><sub>ODE</sub> | 780 of 992<br><sub>BioModels (SBML)</sub> | **54×** [17×, 216×] | 780 of 780 (100%) | 7 BNGsim declined, 11 disagreed, 9 other simulator failed, 26 could not be prepared, 159 does not apply |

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
| [amici-ode-antimony](sweeps/amici-ode-antimony/bngsim-0.21.0-9396728b2e36/summary.md) | ssys (117) | 116 of 117 | 116 of 117 | [rows.csv](sweeps/amici-ode-antimony/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/amici-parity.svg) |
| [amici-ode-net](sweeps/amici-ode-net/bngsim-0.21.0-9396728b2e36/summary.md) | bngl-ode (585) | 507 of 585 | 507 of 585 | [rows.csv](sweeps/amici-ode-net/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/amici-parity.svg) |
| [amici-ode-sbml](sweeps/amici-ode-sbml/bngsim-0.21.0-9396728b2e36/summary.md) | biomodels (992) | 865 of 992 | 865 of 992 | [rows.csv](sweeps/amici-ode-sbml/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/amici-parity.svg) |
| [amici-sens-antimony](sweeps/amici-sens-antimony/bngsim-0.21.0-9396728b2e36/summary.md) | ssys (117) | 116 of 117 | 76 of 117 | [rows.csv](sweeps/amici-sens-antimony/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/amici-parity.svg) |
| [amici-sens-net](sweeps/amici-sens-net/bngsim-0.21.0-9396728b2e36/summary.md) | bngl-ode (585) | 470 of 585 | 466 of 585 | [rows.csv](sweeps/amici-sens-net/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/amici-parity.svg) |
| [amici-sens-sbml](sweeps/amici-sens-sbml/bngsim-0.21.0-9396728b2e36/summary.md) | biomodels (992) | 799 of 992 | 790 of 992 | [rows.csv](sweeps/amici-sens-sbml/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/amici-parity.svg) |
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
| [settings-sens-sbml](sweeps/settings-sens-sbml/bngsim-0.21.0-9396728b2e36/summary.md) | biomodels (992) | 883 of 992 | 887 of 992 | [rows.csv](sweeps/settings-sens-sbml/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/settings.svg) |
| [structure-biomodels](sweeps/structure-biomodels/bngsim-0.21.0-9396728b2e36/summary.md) | biomodels (992) | 964 of 992 | – | [rows.csv](sweeps/structure-biomodels/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/structure.svg) |
| [structure-bngl-nf](sweeps/structure-bngl-nf/bngsim-0.21.0-9396728b2e36/summary.md) | bngl-nf (227) | 226 of 227 | – | [rows.csv](sweeps/structure-bngl-nf/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/structure.svg) |
| [structure-bngl-ode](sweeps/structure-bngl-ode/bngsim-0.21.0-9396728b2e36/summary.md) | bngl-ode (585) | 567 of 585 | – | [rows.csv](sweeps/structure-bngl-ode/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/structure.svg) |
| [structure-bngl-ssa](sweeps/structure-bngl-ssa/bngsim-0.21.0-9396728b2e36/summary.md) | bngl-ssa (425) | 417 of 425 | – | [rows.csv](sweeps/structure-bngl-ssa/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/structure.svg) |
| [structure-ssys](sweeps/structure-ssys/bngsim-0.21.0-9396728b2e36/summary.md) | ssys (117) | 117 of 117 | – | [rows.csv](sweeps/structure-ssys/bngsim-0.21.0-9396728b2e36/rows.csv) | [view](sweeps/figures/structure.svg) |

This page is generated by `bench publish --index` from the published results, so it should not be edited by hand.
