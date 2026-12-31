# BNGsim benchmark results

Results for **bngsim 0.21.0** (build `9396728b2e36`), compared with the other simulators that can run the same models: BioNetGen (run_network, NFsim and BioNetGen 3), libRoadRunner, COPASI and AMICI. Every time was measured on the same type of computer: Intel(R) Xeon(R) CPU E5-2695 v4 @ 2.10GHz, x86_64, Linux.

**Easier to read:** [the same results as one web page](https://lanl.github.io/bngsim-benchmarks/published/results.html), with tables you can sort and details when you point at a number. The page is the file [results.html](results.html): downloaded, it works without a network connection.

**Large collections of models:** 16 sweeps run BNGsim and one other simulator on every model of a large collection, such as BioModels (SBML), 992 models: [their speedups and figures](#sweeps-large-collections-of-models). [sweeps.md](sweeps.md) has every sweep, with its data.

More: [Correctness, model by model](correctness.md) · [Times, model by model](timing.md) · [Every sweep](sweeps.md) · [What the reference engines got wrong, and where they were too slow](reference-failures.md) · [Status](status.md) · [Glossary](glossary.md) · [All results as JSON](index.json)

## The simulators

BioNetGen comes in several programs, and BNGsim has two network-free methods, so every page names each one the same way:

| name on these pages | version | what it is | how it is timed |
|---|---|---|---|
| BNGsim | 0.21.0 | the simulator these benchmarks test (bngsim on PyPI) | in the same process, the model kept loaded between runs |
| BNGsim (RuleMonkey) | 0.21.0 | BNGsim's network-free method nf_exact: the RuleMonkey algorithm, built into BNGsim | in the same process, the model kept loaded between runs |
| BNGsim (NFsim) | 0.21.0 | BNGsim's network-free method nf_reject: NFsim's code, built into BNGsim | in the same process, the model kept loaded between runs |
| BioNetGen 2 (run_network) | 2.9.6 | the network simulator (ODE, SSA and PSA) of the BioNetGen 2 distribution | started as a new process for every run (it cannot keep a model loaded) |
| BioNetGen 2 (NFsim) | 2.0.2 | the standalone NFsim program of the BioNetGen 2 distribution | started by BNG2.pl as a new process for every trajectory |
| BioNetGen 3 | 3.0.0a1 | BioNetGen 3 (the bionetgen 3 package) with its own ODE solver (CVODE), on the same .net file | in the same process, reading the .net file again for every run |
| libRoadRunner | 2.12.0 | an SBML simulator (ODE, SSA, steady state) | in the same process, the model kept loaded between runs |
| COPASI | 4.49.313 | an SBML simulator (ODE, SSA, steady state), run through BASICO | in the same process, the model kept loaded between runs |
| AMICI | 1.3.0 | an SBML simulator that compiles each model to C++ (ODE, sensitivities, steady state) | in the same process, the model kept loaded between runs |
| PyBioNetFit + BNGsim | 0.21.0 | the PyBioNetFit fitting program, with BNGsim simulating the model | PyBioNetFit's own runs |
| PyBioNetFit + BioNetGen 2 | 2.9.6 | the PyBioNetFit fitting program, with BioNetGen 2 (run_network) simulating the model | PyBioNetFit's own runs |

Not run in these benchmarks: BioNetGen 3's stochastic methods (SSA, PSA) and NFsim run from BioNetGen 3.

## Correctness

BNGsim gave a correct answer in **185 of 185 tests** (130 models in 13 suites), and was wrong in none.

How an answer is judged: a test runs one model with BNGsim and with every other simulator that can run it, and compares the answers. A simulator's answer is correct when it agrees with the others. When one simulator disagrees with two that agree, the one that disagrees is wrong. When BNGsim and one other simulator disagree and no third simulator settles it, the test counts against BNGsim, unless a review traced the disagreement to the other simulator ([attributions.yaml](attributions.yaml)).

| simulator | version | tests it ran in | correct | wrong answer | failed to finish | unsupported |
|---|---|--:|--:|--:|--:|--:|
| **BNGsim** | 0.21.0 | 185 | 185 | 0 | 0 | 0 |
| BioNetGen 2 (run_network) | 2.9.6 | 110 | 110 | 0 | 0 | 0 |
| libRoadRunner | 2.12.0 | 100 | 88 | 10 | 2 | 0 |
| COPASI | 4.49.313 | 98 | 78 | 6 | 14 | 0 |
| AMICI | 1.3.0 | 95 | 88 | 2 | 5 | 0 |
| BioNetGen 2 (NFsim) | 2.0.2 | 40 | 38 | 0 | 2 | 0 |
| BioNetGen 3 | 3.0.0a1 | 19 | 17 | 0 | 2 | 0 |
| PyBioNetFit + BioNetGen 2 | 2.9.6 | 10 | 10 | 0 | 0 | 0 |

A simulator is run only in the tests it applies to: an SBML simulator is not run on a BioNetGen XML file, for example. Failed to finish counts a crash, a solver that reported it could not converge, and a run that exceeded its time limit. Unsupported means the simulator, or our code for running it, cannot run that model faithfully. [correctness.md](correctness.md) gives every model's result.

## Speed

Each number is how many times faster BNGsim was than the simulator in that column: the other simulator's time divided by BNGsim's, on the same model. **Above 1× means BNGsim was faster; below 1× means it was slower.** A cell gives the median over the suite's cases (a case is one model, or one model in one setting or at one PSA level), the lowest and highest ratios in brackets, and in how many cases BNGsim was faster. Only cases where both simulators gave a correct answer are compared. Where either one gave no usable answer (too slow, a crash, a wrong answer), the count is given after the semicolon, and those cases are not in the median. A cell also says where a time could not be checked for correctness (a whole fit, an adjoint gradient) or is an estimate (finite differences, from the simulator's plain runs).

![BNGsim's speedup over each simulator, model by model](figures/speedups.svg)

Each dot is one case (a model, or a model in one setting); the diamond is the median; dots to the right of the 1× line are cases where BNGsim was faster.

### Repeat runs

The time of one run with the model already loaded and, where the simulator compiles it, compiled: what a fit or a parameter scan repeats. Each time is the median of repeated runs after one run that is not timed. Of these 38 comparisons, BNGsim's median was faster in 34, about the same (within 10%) in 2 and slower in 2: ss-net against libRoadRunner and ss-sbml against AMICI.

| suite | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI | BioNetGen 2 (NFsim) | BioNetGen 3 |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| [fit-net](timing.md#fit-net-parameter-fitting-pybionetfit-with-bngsim-against-pybionetfit-with-bionetgen-2-objective-at-21-fixed-points)<br><sub>parameter fitting: PyBioNetFit with BNGsim against PyBioNetFit with BioNetGen 2 (objective at 21 fixed points)</sub> | **17×** [9.7×, 39×]<br><sub>faster on 10 of 10</sub> |  |  |  |  |  |
| [ode-net](timing.md#ode-net-ode-simulation-of-bionetgen-networks-net)<br><sub>ODE simulation of BioNetGen networks (.net)</sub> | **11×** [2.3×, 209×]<br><sub>faster on 10 of 10</sub> | **2.4×** [0.96×, 45×]<br><sub>faster on 9 of 10</sub> | **62×** [8.2×, 994×]<br><sub>faster on 10 of 10</sub> | **3.0×** [1.1×, 5.0×]<br><sub>faster on 7 of 7; 3 too slow</sub> |  | **16×** [6.4×, 289×]<br><sub>faster on 8 of 8; 1 crash, 1 did not converge</sub> |
| [ode-sbml](timing.md#ode-sbml-ode-simulation-of-sbml-models)<br><sub>ODE simulation of SBML models</sub> | **29×** [23×, 79×]<br><sub>faster on 9 of 9</sub> | **1.2×** [0.70×, 2.1×]<br><sub>faster on 6 of 10</sub> | **13×** [6.7×, 42×]<br><sub>faster on 10 of 10</sub> | **1.9×** [1.2×, 9.0×]<br><sub>faster on 10 of 10</sub> |  | **130×** [43×, 420×]<br><sub>faster on 9 of 9</sub> |
| [ssa-sbml](timing.md#ssa-sbml-exact-stochastic-simulation-ssa-of-sbml-models)<br><sub>exact stochastic simulation (SSA) of SBML models</sub> | **9.4×** [2.5×, 36×]<br><sub>faster on 2 of 2</sub> | **2.0×** [0.95×, 8.0×]<br><sub>faster on 7 of 8; 2 wrong answer</sub> | **1.6×** [1.1×, 5.7×]<br><sub>faster on 9 of 9; 1 wrong answer</sub> |  |  |  |
| [ss-net](timing.md#ss-net-steady-states-of-net-networks)<br><sub>steady states of .net networks</sub> | **4.9×** [2.9×, 15×]<br><sub>faster on 10 of 10</sub> | **0.43×** [0.058×, 0.78×]<br><sub>faster on 0 of 5; 1 did not converge, 4 wrong answer</sub> | **1.9×** [1.2×, 1966×]<br><sub>faster on 5 of 5; 4 did not converge, 1 wrong answer</sub> | **1.2×** [0.31×, 1.8×]<br><sub>faster on 5 of 9; 1 wrong answer</sub> |  |  |
| [ss-sbml](timing.md#ss-sbml-steady-states-of-sbml-models)<br><sub>steady states of SBML models</sub> | **14×** [5.0×, 18×]<br><sub>faster on 10 of 10</sub> | **13×** [0.18×, 17×]<br><sub>faster on 8 of 10</sub> | **2.4×** [1.1×, 122×]<br><sub>faster on 10 of 10</sub> | **0.89×** [0.52×, 1.0×]<br><sub>faster on 2 of 10</sub> |  |  |
| [ssa-net](timing.md#ssa-net-exact-stochastic-simulation-ssa-of-net-networks)<br><sub>exact stochastic simulation (SSA) of .net networks</sub> | **5.1×** [1.5×, 47×]<br><sub>faster on 10 of 10</sub> | **2.4×** [1.6×, 17×]<br><sub>faster on 10 of 10</sub> | **2.8×** [0.61×, 133×]<br><sub>faster on 9 of 10</sub> |  |  |  |
| [psa-net](timing.md#psa-net-partial-scaling-stochastic-simulation-psa-of-net-networks)<br><sub>partial-scaling stochastic simulation (PSA) of .net networks</sub> | **0.94×** [0.57×, 5.9×]<br><sub>faster on 15 of 50</sub> |  |  |  |  |  |
| [sens-net](timing.md#sens-net-forward-sensitivities-of-net-networks)<br><sub>forward sensitivities of .net networks</sub> | **17×** [11×, 30×]<br><sub>faster on 15 of 15; time estimated from plain runs</sub> |  | no time to compare<br><sub>4 too slow, 1 crash, 3 wrong answer</sub> | **2.1×** [1.1×, 4.7×]<br><sub>faster on 14 of 14; 1 did not converge</sub> |  |  |
| [sens-net](timing.md#sens-net-gradient-of-a-log-likelihood-net-networks)<br><sub>gradient of a log-likelihood, .net networks</sub> |  |  |  | **4.9×** [0.99×, 19×]<br><sub>faster on 9 of 10; times not checked for correctness</sub> |  |  |
| [ode-antimony](timing.md#ode-antimony-ode-simulation-of-antimony-models)<br><sub>ODE simulation of Antimony models</sub> |  | **1.2×** [0.76×, 14×]<br><sub>faster on 5 of 10</sub> | **15×** [7.8×, 808×]<br><sub>faster on 9 of 9; 1 crash</sub> | **1.7×** [1.2×, 8.7×]<br><sub>faster on 9 of 9; 1 too slow</sub> |  |  |
| [sens-sbml](timing.md#sens-sbml-forward-sensitivities-of-sbml-models)<br><sub>forward sensitivities of SBML models</sub> |  | **2.5×** [0.80×, 3.2×]<br><sub>faster on 9 of 10; time estimated from plain runs</sub> |  | **1.6×** [0.47×, 2.4×]<br><sub>faster on 8 of 10</sub> |  |  |
| [nf-xml-aggregation](timing.md#nf-xml-aggregation-network-free-simulation-of-aggregation-models-rulemonkey-in-bngsim)<br><sub>network-free simulation of aggregation models (RuleMonkey in BNGsim)</sub> |  |  |  |  | **1.5×** [0.67×, 5.4×]<br><sub>faster on 7 of 10</sub> |  |
| [nf-xml-aggregation](timing.md#nf-xml-aggregation-network-free-simulation-of-aggregation-models-nfsim-built-into-bngsim)<br><sub>network-free simulation of aggregation models (NFsim built into BNGsim)</sub> |  |  |  |  | **1.2×** [0.79×, 3.4×]<br><sub>faster on 8 of 10</sub> |  |
| [nf-xml-signaling](timing.md#nf-xml-signaling-network-free-simulation-of-signaling-models-rulemonkey-in-bngsim)<br><sub>network-free simulation of signaling models (RuleMonkey in BNGsim)</sub> |  |  |  |  | **1.1×** [0.57×, 19×]<br><sub>faster on 5 of 9</sub> |  |
| [nf-xml-signaling](timing.md#nf-xml-signaling-network-free-simulation-of-signaling-models-nfsim-built-into-bngsim)<br><sub>network-free simulation of signaling models (NFsim built into BNGsim)</sub> |  |  |  |  | **1.2×** [0.94×, 19×]<br><sub>faster on 7 of 9</sub> |  |

The fit-net row times PyBioNetFit, a fitting program, running with each simulator: one evaluation of the objective function, repeated.

### One run from scratch

The time to load the model, compile it where the simulator does, and run it once. Of these 38 comparisons, BNGsim's median was faster in 20, about the same (within 10%) in 5 and slower in 13.

| suite | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI | BioNetGen 2 (NFsim) | BioNetGen 3 |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| [fit-net](timing.md#fit-net-parameter-fitting-pybionetfit-with-bngsim-against-pybionetfit-with-bionetgen-2-one-whole-fit)<br><sub>parameter fitting: PyBioNetFit with BNGsim against PyBioNetFit with BioNetGen 2 (one whole fit)</sub> | **4.5×** [3.5×, 11×]<br><sub>faster on 9 of 9; 1 too slow; times not checked for correctness</sub> |  |  |  |  |  |
| [ode-net](timing.md#ode-net-ode-simulation-of-bionetgen-networks-net)<br><sub>ODE simulation of BioNetGen networks (.net)</sub> | **0.51×** [0.30×, 2.0×]<br><sub>faster on 3 of 10</sub> | **0.83×** [0.47×, 2.7×]<br><sub>faster on 3 of 10</sub> | **0.87×** [0.58×, 14×]<br><sub>faster on 4 of 10</sub> | **9.4×** [6.5×, 29×]<br><sub>faster on 7 of 7; 3 too slow</sub> |  | **0.40×** [0.31×, 2.7×]<br><sub>faster on 1 of 8; 1 crash, 1 did not converge</sub> |
| [ode-sbml](timing.md#ode-sbml-ode-simulation-of-sbml-models)<br><sub>ODE simulation of SBML models</sub> | **0.46×** [0.27×, 1.1×]<br><sub>faster on 1 of 9</sub> | **0.40×** [0.11×, 1.1×]<br><sub>faster on 1 of 10</sub> | **1.0×** [0.26×, 2.2×]<br><sub>faster on 5 of 10</sub> | **63×** [16×, 146×]<br><sub>faster on 10 of 10</sub> |  | **2.1×** [0.34×, 4.4×]<br><sub>faster on 7 of 9</sub> |
| [ssa-sbml](timing.md#ssa-sbml-exact-stochastic-simulation-ssa-of-sbml-models)<br><sub>exact stochastic simulation (SSA) of SBML models</sub> | **3.2×** [2.4×, 4.3×]<br><sub>faster on 2 of 2</sub> | **1.8×** [1.2×, 6.0×]<br><sub>faster on 8 of 8; 2 wrong answer</sub> | **1.5×** [0.38×, 4.8×]<br><sub>faster on 7 of 9; 1 wrong answer</sub> |  |  |  |
| [ss-net](timing.md#ss-net-steady-states-of-net-networks)<br><sub>steady states of .net networks</sub> | **1.0×** [0.42×, 2.0×]<br><sub>faster on 5 of 10</sub> | **0.80×** [0.69×, 4.5×]<br><sub>faster on 2 of 5; 1 did not converge, 4 wrong answer</sub> | **0.79×** [0.63×, 44×]<br><sub>faster on 1 of 5; 4 did not converge, 1 wrong answer</sub> | **16×** [1.1×, 27×]<br><sub>faster on 9 of 9; 1 wrong answer</sub> |  |  |
| [ss-sbml](timing.md#ss-sbml-steady-states-of-sbml-models)<br><sub>steady states of SBML models</sub> | **2.3×** [0.24×, 3.5×]<br><sub>faster on 9 of 10</sub> | **5.0×** [0.77×, 9.8×]<br><sub>faster on 8 of 10</sub> | **1.1×** [0.92×, 29×]<br><sub>faster on 8 of 10</sub> | **281×** [75×, 325×]<br><sub>faster on 10 of 10</sub> |  |  |
| [ssa-net](timing.md#ssa-net-exact-stochastic-simulation-ssa-of-net-networks)<br><sub>exact stochastic simulation (SSA) of .net networks</sub> | **1.5×** [0.78×, 3.1×]<br><sub>faster on 9 of 10</sub> | **1.2×** [0.71×, 4.4×]<br><sub>faster on 6 of 10</sub> | **1.2×** [0.63×, 3.3×]<br><sub>faster on 6 of 10</sub> |  |  |  |
| [psa-net](timing.md#psa-net-partial-scaling-stochastic-simulation-psa-of-net-networks)<br><sub>partial-scaling stochastic simulation (PSA) of .net networks</sub> | **0.97×** [0.61×, 3.4×]<br><sub>faster on 15 of 50</sub> |  |  |  |  |  |
| [sens-net](timing.md#sens-net-forward-sensitivities-of-net-networks)<br><sub>forward sensitivities of .net networks</sub> | **0.47×** [0.19×, 6.1×]<br><sub>faster on 5 of 15; time estimated from plain runs</sub> |  | no time to compare<br><sub>4 too slow, 1 crash, 3 wrong answer</sub> | **5.2×** [3.0×, 12×]<br><sub>faster on 14 of 14; 1 did not converge</sub> |  |  |
| [sens-net](timing.md#sens-net-gradient-of-a-log-likelihood-net-networks)<br><sub>gradient of a log-likelihood, .net networks</sub> |  |  |  | **6.5×** [3.2×, 12×]<br><sub>faster on 10 of 10; times not checked for correctness</sub> |  |  |
| [ode-antimony](timing.md#ode-antimony-ode-simulation-of-antimony-models)<br><sub>ODE simulation of Antimony models</sub> |  | **0.38×** [0.18×, 1.9×]<br><sub>faster on 1 of 10</sub> | **0.69×** [0.36×, 7.9×]<br><sub>faster on 1 of 9; 1 crash</sub> | **15×** [5.7×, 33×]<br><sub>faster on 9 of 9; 1 too slow</sub> |  |  |
| [sens-sbml](timing.md#sens-sbml-forward-sensitivities-of-sbml-models)<br><sub>forward sensitivities of SBML models</sub> |  | **0.31×** [0.086×, 1.2×]<br><sub>faster on 1 of 10; time estimated from plain runs</sub> |  | **14×** [2.0×, 42×]<br><sub>faster on 10 of 10</sub> |  |  |
| [nf-xml-aggregation](timing.md#nf-xml-aggregation-network-free-simulation-of-aggregation-models-rulemonkey-in-bngsim)<br><sub>network-free simulation of aggregation models (RuleMonkey in BNGsim)</sub> |  |  |  |  | **1.4×** [0.63×, 4.5×]<br><sub>faster on 7 of 10</sub> |  |
| [nf-xml-aggregation](timing.md#nf-xml-aggregation-network-free-simulation-of-aggregation-models-nfsim-built-into-bngsim)<br><sub>network-free simulation of aggregation models (NFsim built into BNGsim)</sub> |  |  |  |  | **1.1×** [0.76×, 4.2×]<br><sub>faster on 7 of 10</sub> |  |
| [nf-xml-signaling](timing.md#nf-xml-signaling-network-free-simulation-of-signaling-models-rulemonkey-in-bngsim)<br><sub>network-free simulation of signaling models (RuleMonkey in BNGsim)</sub> |  |  |  |  | **0.80×** [0.55×, 16×]<br><sub>faster on 4 of 9</sub> |  |
| [nf-xml-signaling](timing.md#nf-xml-signaling-network-free-simulation-of-signaling-models-nfsim-built-into-bngsim)<br><sub>network-free simulation of signaling models (NFsim built into BNGsim)</sub> |  |  |  |  | **0.99×** [0.78×, 5.8×]<br><sub>faster on 4 of 9</sub> |  |

The fit-net row times one whole fit with PyBioNetFit, run once from a fresh start with each simulator.

BNGsim compiles each ODE model to machine code before its first run. On a small model, run once, that costs more than it saves, and a simulator that does not compile can finish first; the compiled code pays off when the model is run again.

The notes under each suite's tables on [timing.md](timing.md) say how each simulator is run, for example which ones start a new process for every run.

## Sweeps: large collections of models

A sweep runs BNGsim and one other simulator on every model of a large collection, such as BioModels. With hundreds of models, the brackets give the 10th and 90th percentiles of the ratios instead of the lowest and highest: 80% of the models lie between them. A model is compared only where both simulators finished and agreed; the last column says how many were not, and why, BNGsim's own failures first. Sweeps are not counted in the correctness totals above.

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

[sweeps.md](sweeps.md) has every sweep, each with its figure, how many of its models agreed, and its data.

## Showcases

We also ran a few large applications in full. They are too costly to repeat for every bngsim release, so we report them separately, in [showcases](../showcases/README.md), each with the bngsim build, the other simulators and the computer it was measured with. They are not counted in the totals above.

- [Fröhlich 2018: Cost of a gradient over a time course](../showcases/pan_cancer_drug_response_froehlich2018/gradient-time-course/bngsim-0.20.0-ffa0ddc5ec43/README.md), measured with bngsim 0.20.0 on Intel(R) Xeon(R) Gold 6132 CPU @ 2.60GHz, x86_64, Linux.

## Status

These are the results for bngsim 0.21.0, published 2026-12-25. bngsim 0.22.0 is on PyPI (checked 2026-12-31); its results will replace these when they are published. 13 suites are out of date: something they depend on has changed since they were run, such as a newer version of a simulator; [status.md](status.md) says what for each.

This page and the others in this directory are generated by `bench publish --index` from the published results, so they should not be edited by hand. [docs/published_format.md](../docs/published_format.md) describes the files.
