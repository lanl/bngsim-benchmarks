# BNGsim benchmark results

Results for **bngsim 0.20.0** (build `ffa0ddc5ec43`), compared with the other simulators that can run the same models: BioNetGen (run_network, NFsim and BioNetGen 3), libRoadRunner, COPASI and AMICI. Every time was measured on the same type of computer: Intel(R) Xeon(R) CPU E5-2695 v4 @ 2.10GHz, x86_64, Linux.

**Easier to read:** [the same results as one web page](https://lanl.github.io/bngsim-benchmarks/published/results.html), with tables you can sort and details when you point at a number. The page is the file [results.html](results.html): downloaded, it works without a network connection.

More: [Correctness, model by model](correctness.md) · [Times, model by model](timing.md) · [What the reference engines got wrong, and where they were too slow](reference-failures.md) · [Status](status.md) · [Glossary](glossary.md) · [All results as JSON](index.json)

## The simulators

BioNetGen comes in several programs, and BNGsim has two network-free methods, so every page names each one the same way:

| name on these pages | version | what it is | how it is timed |
|---|---|---|---|
| BNGsim | 0.20.0 | the simulator these benchmarks test (bngsim on PyPI) | in the same process, the model kept loaded between runs |
| BNGsim (RuleMonkey) | 0.20.0 | BNGsim's network-free method nf_exact: the RuleMonkey algorithm, built into BNGsim | in the same process, the model kept loaded between runs |
| BNGsim (NFsim) | 0.20.0 | BNGsim's network-free method nf_reject: NFsim's code, built into BNGsim | in the same process, the model kept loaded between runs |
| BioNetGen 2 (run_network) | 2.9.5 | the network simulator (ODE, SSA and PSA) of the BioNetGen 2 distribution | started as a new process for every run (it cannot keep a model loaded) |
| BioNetGen 2 (NFsim) | 2.0.1 | the standalone NFsim program of the BioNetGen 2 distribution | started by BNG2.pl as a new process for every trajectory |
| BioNetGen 3 | 3.0.0a1 | BioNetGen 3 (the bionetgen 3 package) with its own ODE solver (CVODE), on the same .net file | in the same process, reading the .net file again for every run |
| libRoadRunner | 2.12.0 | an SBML simulator (ODE, SSA, steady state) | in the same process, the model kept loaded between runs |
| COPASI | 4.49.313 | an SBML simulator (ODE, SSA, steady state), run through BASICO | in the same process, the model kept loaded between runs |
| AMICI | 1.3.0 | an SBML simulator that compiles each model to C++ (ODE, sensitivities, steady state) | in the same process, the model kept loaded between runs |
| PyBioNetFit + BNGsim | 0.20.0 | the PyBioNetFit fitting program, with BNGsim simulating the model | PyBioNetFit's own runs |
| PyBioNetFit + BioNetGen 2 | 2.9.5 | the PyBioNetFit fitting program, with BioNetGen 2 (run_network) simulating the model | PyBioNetFit's own runs |

Not run in these benchmarks: BioNetGen 3's stochastic methods (SSA, PSA) and NFsim run from BioNetGen 3.

## Correctness

BNGsim gave a correct answer in **185 of 185 tests** (130 models in 13 suites), and was wrong in none.

How an answer is judged: a test runs one model with BNGsim and with every other simulator that can run it, and compares the answers. A simulator's answer is correct when it agrees with the others. When one simulator disagrees with two that agree, the one that disagrees is wrong. When BNGsim and one other simulator disagree and no third simulator settles it, the test counts against BNGsim, unless a review traced the disagreement to the other simulator ([attributions.yaml](attributions.yaml)).

| simulator | version | tests it ran in | correct | wrong answer | failed to finish | unsupported |
|---|---|--:|--:|--:|--:|--:|
| **BNGsim** | 0.20.0 | 185 | 185 | 0 | 0 | 0 |
| BioNetGen 2 (run_network) | 2.9.5 | 110 | 110 | 0 | 0 | 0 |
| libRoadRunner | 2.12.0 | 100 | 88 | 10 | 2 | 0 |
| COPASI | 4.49.313 | 98 | 76 | 6 | 16 | 0 |
| AMICI | 1.3.0 | 95 | 88 | 2 | 5 | 0 |
| BioNetGen 2 (NFsim) | 2.0.1 | 40 | 40 | 0 | 0 | 0 |
| BioNetGen 3 | 3.0.0a1 | 19 | 17 | 0 | 2 | 0 |
| PyBioNetFit + BioNetGen 2 | 2.9.5 | 10 | 10 | 0 | 0 | 0 |

A simulator is run only in the tests it applies to: an SBML simulator is not run on a BioNetGen XML file, for example. Failed to finish counts a crash, a solver that reported it could not converge, and a run that exceeded its time limit. Unsupported means the simulator, or our code for running it, cannot run that model faithfully. [correctness.md](correctness.md) gives every model's result.

## Speed

Each number is how many times faster BNGsim was than the simulator in that column: the other simulator's time divided by BNGsim's, on the same model. **Above 1× means BNGsim was faster; below 1× means it was slower.** A cell gives the median over the suite's cases (a case is one model, or one model in one setting or at one PSA level), the lowest and highest ratios in brackets, and in how many cases BNGsim was faster. Only cases where both simulators gave a correct answer are compared. Where either one gave no usable answer (too slow, a crash, a wrong answer), the count is given after the semicolon, and those cases are not in the median. A cell also says where a time could not be checked for correctness (a whole fit, an adjoint gradient) or is an estimate (finite differences, from the simulator's plain runs).

![BNGsim's speedup over each simulator, model by model](figures/speedups.svg)

Each dot is one case (a model, or a model in one setting); the diamond is the median; dots to the right of the 1× line are cases where BNGsim was faster.

### Repeat runs

The time of one run with the model already loaded and, where the simulator compiles it, compiled: what a fit or a parameter scan repeats. Each time is the median of repeated runs after one run that is not timed. Of these 38 comparisons, BNGsim's median was faster in 29, about the same (within 10%) in 4 and slower in 5: ssa-sbml against libRoadRunner, ssa-sbml against COPASI, ss-net against libRoadRunner, ss-sbml against AMICI and nf-xml-signaling (RuleMonkey in BNGsim) against BioNetGen 2 (NFsim).

| suite | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI | BioNetGen 2 (NFsim) | BioNetGen 3 |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| [fit-net](timing.md#fit-net-parameter-fitting-pybionetfit-with-bngsim-against-pybionetfit-with-bionetgen-2-objective-at-21-fixed-points)<br><sub>parameter fitting: PyBioNetFit with BNGsim against PyBioNetFit with BioNetGen 2 (objective at 21 fixed points)</sub> | **15×** [9.0×, 37×]<br><sub>faster on 10 of 10</sub> |  |  |  |  |  |
| [ode-net](timing.md#ode-net-ode-simulation-of-bionetgen-networks-net)<br><sub>ODE simulation of BioNetGen networks (.net)</sub> | **11×** [2.3×, 212×]<br><sub>faster on 10 of 10</sub> | **2.5×** [0.97×, 45×]<br><sub>faster on 9 of 10</sub> | **45×** [8.2×, 994×]<br><sub>faster on 9 of 9; 1 too slow</sub> | **2.9×** [1.2×, 5.0×]<br><sub>faster on 7 of 7; 3 too slow</sub> |  | **17×** [6.5×, 287×]<br><sub>faster on 8 of 8; 1 crash, 1 did not converge</sub> |
| [ode-sbml](timing.md#ode-sbml-ode-simulation-of-sbml-models)<br><sub>ODE simulation of SBML models</sub> | **27×** [22×, 75×]<br><sub>faster on 9 of 9</sub> | **1.2×** [0.66×, 2.1×]<br><sub>faster on 6 of 10</sub> | **13×** [6.6×, 40×]<br><sub>faster on 10 of 10</sub> | **1.8×** [1.2×, 9.3×]<br><sub>faster on 10 of 10</sub> |  | **125×** [43×, 411×]<br><sub>faster on 9 of 9</sub> |
| [ssa-sbml](timing.md#ssa-sbml-exact-stochastic-simulation-ssa-of-sbml-models)<br><sub>exact stochastic simulation (SSA) of SBML models</sub> | **9.1×** [2.7×, 31×]<br><sub>faster on 2 of 2</sub> | **0.62×** [0.35×, 2.2×]<br><sub>faster on 1 of 8; 2 wrong answer</sub> | **0.41×** [0.17×, 1.7×]<br><sub>faster on 3 of 9; 1 wrong answer</sub> |  |  |  |
| [ss-net](timing.md#ss-net-steady-states-of-net-networks)<br><sub>steady states of .net networks</sub> | **4.8×** [2.9×, 15×]<br><sub>faster on 10 of 10</sub> | **0.42×** [0.060×, 0.77×]<br><sub>faster on 0 of 5; 1 did not converge, 4 wrong answer</sub> | **2.0×** [1.2×, 1950×]<br><sub>faster on 5 of 5; 4 did not converge, 1 wrong answer</sub> | **1.0×** [0.30×, 1.8×]<br><sub>faster on 5 of 9; 1 wrong answer</sub> |  |  |
| [ss-sbml](timing.md#ss-sbml-steady-states-of-sbml-models)<br><sub>steady states of SBML models</sub> | **14×** [5.0×, 19×]<br><sub>faster on 10 of 10</sub> | **12×** [0.23×, 16×]<br><sub>faster on 8 of 10</sub> | **2.3×** [1.1×, 123×]<br><sub>faster on 10 of 10</sub> | **0.88×** [0.54×, 1.0×]<br><sub>faster on 3 of 10</sub> |  |  |
| [ssa-net](timing.md#ssa-net-exact-stochastic-simulation-ssa-of-net-networks)<br><sub>exact stochastic simulation (SSA) of .net networks</sub> | **5.0×** [0.96×, 32×]<br><sub>faster on 9 of 10</sub> | **2.3×** [0.81×, 18×]<br><sub>faster on 9 of 10</sub> | **2.6×** [0.62×, 142×]<br><sub>faster on 9 of 10</sub> |  |  |  |
| [psa-net](timing.md#psa-net-partial-scaling-stochastic-simulation-psa-of-net-networks)<br><sub>partial-scaling stochastic simulation (PSA) of .net networks</sub> | **0.99×** [0.49×, 5.9×]<br><sub>faster on 24 of 50</sub> |  |  |  |  |  |
| [sens-net](timing.md#sens-net-forward-sensitivities-of-net-networks)<br><sub>forward sensitivities of .net networks</sub> | **18×** [11×, 40×]<br><sub>faster on 15 of 15; time estimated from plain runs</sub> |  | no time to compare<br><sub>4 too slow, 1 crash, 3 wrong answer</sub> | **2.3×** [1.2×, 4.8×]<br><sub>faster on 14 of 14; 1 did not converge</sub> |  |  |
| [sens-net](timing.md#sens-net-gradient-of-a-log-likelihood-net-networks)<br><sub>gradient of a log-likelihood, .net networks</sub> |  |  |  | **5.0×** [1.0×, 22×]<br><sub>faster on 9 of 10; times not checked for correctness</sub> |  |  |
| [ode-antimony](timing.md#ode-antimony-ode-simulation-of-antimony-models)<br><sub>ODE simulation of Antimony models</sub> |  | **1.2×** [0.72×, 14×]<br><sub>faster on 5 of 10</sub> | **14×** [7.3×, 62×]<br><sub>faster on 8 of 8; 1 too slow, 1 crash</sub> | **1.8×** [1.2×, 8.8×]<br><sub>faster on 9 of 9; 1 too slow</sub> |  |  |
| [sens-sbml](timing.md#sens-sbml-forward-sensitivities-of-sbml-models)<br><sub>forward sensitivities of SBML models</sub> |  | **2.7×** [0.80×, 3.8×]<br><sub>faster on 9 of 10; time estimated from plain runs</sub> |  | **1.6×** [0.48×, 2.5×]<br><sub>faster on 8 of 10</sub> |  |  |
| [nf-xml-aggregation](timing.md#nf-xml-aggregation-network-free-simulation-of-aggregation-models-rulemonkey-in-bngsim)<br><sub>network-free simulation of aggregation models (RuleMonkey in BNGsim)</sub> |  |  |  |  | **1.3×** [0.56×, 4.4×]<br><sub>faster on 7 of 10</sub> |  |
| [nf-xml-aggregation](timing.md#nf-xml-aggregation-network-free-simulation-of-aggregation-models-nfsim-built-into-bngsim)<br><sub>network-free simulation of aggregation models (NFsim built into BNGsim)</sub> |  |  |  |  | **1.0×** [0.77×, 3.3×]<br><sub>faster on 5 of 10</sub> |  |
| [nf-xml-signaling](timing.md#nf-xml-signaling-network-free-simulation-of-signaling-models-rulemonkey-in-bngsim)<br><sub>network-free simulation of signaling models (RuleMonkey in BNGsim)</sub> |  |  |  |  | **0.85×** [0.51×, 19×]<br><sub>faster on 4 of 10</sub> |  |
| [nf-xml-signaling](timing.md#nf-xml-signaling-network-free-simulation-of-signaling-models-nfsim-built-into-bngsim)<br><sub>network-free simulation of signaling models (NFsim built into BNGsim)</sub> |  |  |  |  | **1.1×** [0.73×, 12×]<br><sub>faster on 6 of 10</sub> |  |

The fit-net row times PyBioNetFit, a fitting program, running with each simulator: one evaluation of the objective function, repeated.

### One run from scratch

The time to load the model, compile it where the simulator does, and run it once. Of these 38 comparisons, BNGsim's median was faster in 18, about the same (within 10%) in 4 and slower in 16.

| suite | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI | BioNetGen 2 (NFsim) | BioNetGen 3 |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| [fit-net](timing.md#fit-net-parameter-fitting-pybionetfit-with-bngsim-against-pybionetfit-with-bionetgen-2-one-whole-fit)<br><sub>parameter fitting: PyBioNetFit with BNGsim against PyBioNetFit with BioNetGen 2 (one whole fit)</sub> | **4.7×** [3.3×, 11×]<br><sub>faster on 9 of 9; 1 too slow; times not checked for correctness</sub> |  |  |  |  |  |
| [ode-net](timing.md#ode-net-ode-simulation-of-bionetgen-networks-net)<br><sub>ODE simulation of BioNetGen networks (.net)</sub> | **0.55×** [0.27×, 2.0×]<br><sub>faster on 3 of 10</sub> | **0.87×** [0.45×, 2.7×]<br><sub>faster on 3 of 10</sub> | **0.84×** [0.60×, 14×]<br><sub>faster on 3 of 9; 1 too slow</sub> | **10×** [6.9×, 26×]<br><sub>faster on 7 of 7; 3 too slow</sub> |  | **0.43×** [0.28×, 2.6×]<br><sub>faster on 1 of 8; 1 crash, 1 did not converge</sub> |
| [ode-sbml](timing.md#ode-sbml-ode-simulation-of-sbml-models)<br><sub>ODE simulation of SBML models</sub> | **0.50×** [0.25×, 1.2×]<br><sub>faster on 2 of 9</sub> | **0.51×** [0.11×, 0.87×]<br><sub>faster on 0 of 10</sub> | **1.3×** [0.26×, 2.0×]<br><sub>faster on 6 of 10</sub> | **83×** [15×, 175×]<br><sub>faster on 10 of 10</sub> |  | **2.1×** [0.50×, 4.8×]<br><sub>faster on 7 of 9</sub> |
| [ssa-sbml](timing.md#ssa-sbml-exact-stochastic-simulation-ssa-of-sbml-models)<br><sub>exact stochastic simulation (SSA) of SBML models</sub> | **7.8×** [2.5×, 25×]<br><sub>faster on 2 of 2</sub> | **0.58×** [0.33×, 2.1×]<br><sub>faster on 2 of 8; 2 wrong answer</sub> | **0.41×** [0.15×, 1.7×]<br><sub>faster on 3 of 9; 1 wrong answer</sub> |  |  |  |
| [ss-net](timing.md#ss-net-steady-states-of-net-networks)<br><sub>steady states of .net networks</sub> | **0.87×** [0.43×, 2.0×]<br><sub>faster on 4 of 10</sub> | **0.84×** [0.71×, 4.2×]<br><sub>faster on 2 of 5; 1 did not converge, 4 wrong answer</sub> | **0.83×** [0.63×, 41×]<br><sub>faster on 1 of 5; 4 did not converge, 1 wrong answer</sub> | **14×** [1.1×, 25×]<br><sub>faster on 9 of 9; 1 wrong answer</sub> |  |  |
| [ss-sbml](timing.md#ss-sbml-steady-states-of-sbml-models)<br><sub>steady states of SBML models</sub> | **2.4×** [0.27×, 3.4×]<br><sub>faster on 9 of 10</sub> | **4.7×** [0.50×, 12×]<br><sub>faster on 9 of 10</sub> | **1.0×** [0.91×, 27×]<br><sub>faster on 7 of 10</sub> | **264×** [73×, 320×]<br><sub>faster on 10 of 10</sub> |  |  |
| [ssa-net](timing.md#ssa-net-exact-stochastic-simulation-ssa-of-net-networks)<br><sub>exact stochastic simulation (SSA) of .net networks</sub> | **1.6×** [0.92×, 2.9×]<br><sub>faster on 8 of 10</sub> | **1.1×** [0.83×, 4.4×]<br><sub>faster on 7 of 10</sub> | **1.1×** [0.63×, 3.4×]<br><sub>faster on 7 of 10</sub> |  |  |  |
| [psa-net](timing.md#psa-net-partial-scaling-stochastic-simulation-psa-of-net-networks)<br><sub>partial-scaling stochastic simulation (PSA) of .net networks</sub> | **1.0×** [0.60×, 2.6×]<br><sub>faster on 23 of 50</sub> |  |  |  |  |  |
| [sens-net](timing.md#sens-net-forward-sensitivities-of-net-networks)<br><sub>forward sensitivities of .net networks</sub> | **0.46×** [0.18×, 7.2×]<br><sub>faster on 5 of 15; time estimated from plain runs</sub> |  | no time to compare<br><sub>4 too slow, 1 crash, 3 wrong answer</sub> | **5.4×** [2.8×, 12×]<br><sub>faster on 14 of 14; 1 did not converge</sub> |  |  |
| [sens-net](timing.md#sens-net-gradient-of-a-log-likelihood-net-networks)<br><sub>gradient of a log-likelihood, .net networks</sub> |  |  |  | **6.9×** [3.2×, 12×]<br><sub>faster on 10 of 10; times not checked for correctness</sub> |  |  |
| [ode-antimony](timing.md#ode-antimony-ode-simulation-of-antimony-models)<br><sub>ODE simulation of Antimony models</sub> |  | **0.43×** [0.18×, 1.9×]<br><sub>faster on 1 of 10</sub> | **0.58×** [0.30×, 0.88×]<br><sub>faster on 0 of 8; 1 too slow, 1 crash</sub> | **18×** [5.8×, 31×]<br><sub>faster on 9 of 9; 1 too slow</sub> |  |  |
| [sens-sbml](timing.md#sens-sbml-forward-sensitivities-of-sbml-models)<br><sub>forward sensitivities of SBML models</sub> |  | **0.30×** [0.099×, 1.5×]<br><sub>faster on 1 of 10; time estimated from plain runs</sub> |  | **15×** [1.9×, 41×]<br><sub>faster on 10 of 10</sub> |  |  |
| [nf-xml-aggregation](timing.md#nf-xml-aggregation-network-free-simulation-of-aggregation-models-rulemonkey-in-bngsim)<br><sub>network-free simulation of aggregation models (RuleMonkey in BNGsim)</sub> |  |  |  |  | **1.2×** [0.55×, 3.1×]<br><sub>faster on 6 of 10</sub> |  |
| [nf-xml-aggregation](timing.md#nf-xml-aggregation-network-free-simulation-of-aggregation-models-nfsim-built-into-bngsim)<br><sub>network-free simulation of aggregation models (NFsim built into BNGsim)</sub> |  |  |  |  | **0.99×** [0.74×, 2.5×]<br><sub>faster on 5 of 10</sub> |  |
| [nf-xml-signaling](timing.md#nf-xml-signaling-network-free-simulation-of-signaling-models-rulemonkey-in-bngsim)<br><sub>network-free simulation of signaling models (RuleMonkey in BNGsim)</sub> |  |  |  |  | **0.77×** [0.49×, 16×]<br><sub>faster on 4 of 10</sub> |  |
| [nf-xml-signaling](timing.md#nf-xml-signaling-network-free-simulation-of-signaling-models-nfsim-built-into-bngsim)<br><sub>network-free simulation of signaling models (NFsim built into BNGsim)</sub> |  |  |  |  | **0.97×** [0.67×, 4.2×]<br><sub>faster on 5 of 10</sub> |  |

The fit-net row times one whole fit with PyBioNetFit, run once from a fresh start with each simulator.

BNGsim compiles each ODE model to machine code before its first run. On a small model, run once, that costs more than it saves, and a simulator that does not compile can finish first; the compiled code pays off when the model is run again.

The notes under each suite's tables on [timing.md](timing.md) say how each simulator is run, for example which ones start a new process for every run.

### Large collections of models (sweeps)

A sweep runs BNGsim and one other simulator on every model of a large collection, such as BioModels. With hundreds of models, the brackets give the 10th and 90th percentiles of the ratios instead of the lowest and highest: 80% of the models lie between them. A model is compared only where both simulators finished and agreed; the last column says how many were not, and why, BNGsim's own failures first. Sweeps are not counted in the correctness totals above. Figures: [timing.md#sweeps](timing.md#sweeps).

| sweep | compared with | models compared | BNGsim speedup: median [10th, 90th percentile] | BNGsim faster on | not compared, and why |
|---|---|--:|:-:|--:|---|
| [bngsim-run_network](sweeps/bngsim-run_network/bngsim-0.20.0-ffa0ddc5ec43/summary.md) | BioNetGen 2 (run_network)<br><sub>ODE</sub> | 560 of 585<br><sub>BNGL models (.net)</sub> | **7.2×** [4.1×, 16×] | 559 of 560 (99.8%) | 1 BNGsim error, 2 disagreed, 17 could not be prepared, 5 other simulator too slow |
| [bngsim-run_network-ssa](sweeps/bngsim-run_network-ssa/bngsim-0.20.0-ffa0ddc5ec43/summary.md) | BioNetGen 2 (run_network)<br><sub>exact stochastic simulation</sub> | 416 of 425<br><sub>BNGL models (.net)</sub> | **8.2×** [1.4×, 19×] | 408 of 416 (98%) | 3 BNGsim too slow, 2 disagreed, 4 could not be prepared |
| [bngsim-nfsim](sweeps/bngsim-nfsim/bngsim-0.20.0-ffa0ddc5ec43/summary.md) | BioNetGen 2 (NFsim)<br><sub>network-free: BNGsim (NFsim)</sub> | 211 of 227<br><sub>BNGL models (BNG-XML)</sub> | **20×** [0.91×, 185×] | 180 of 211 (85%) | 15 BNGsim too slow, 1 disagreed |
| [rm-nfsim](sweeps/rm-nfsim/bngsim-0.20.0-ffa0ddc5ec43/summary.md) | BioNetGen 2 (NFsim)<br><sub>network-free: BNGsim (RuleMonkey)</sub> | 208 of 227<br><sub>BNGL models (BNG-XML)</sub> | **24×** [0.74×, 437×] | 174 of 208 (84%) | 18 BNGsim too slow, 1 BNGsim error |
| [rr-net](sweeps/rr-net/bngsim-0.20.0-ffa0ddc5ec43/summary.md) | libRoadRunner<br><sub>ODE</sub> | 560 of 585<br><sub>BNGL models (.net)</sub> | **1.0×** [0.79×, 1.7×] | 313 of 560 (56%) | 1 BNGsim error, 2 disagreed, 5 other simulator failed, 17 could not be prepared |
| [rr-sbml](sweeps/rr-sbml/bngsim-0.20.0-ffa0ddc5ec43/summary.md) | libRoadRunner<br><sub>ODE</sub> | 926 of 992<br><sub>BioModels (SBML)</sub> | **1.0×** [0.64×, 1.5×] | 488 of 926 (53%) | 12 BNGsim error, 15 disagreed, 6 other simulator failed, 33 could not be prepared |
| [rr-antimony](sweeps/rr-antimony/bngsim-0.20.0-ffa0ddc5ec43/summary.md) | libRoadRunner<br><sub>ODE</sub> | 109 of 117<br><sub>Antimony models</sub> | **1.1×** [1.0×, 1.2×] | 99 of 109 (91%) | 8 BNGsim error |
| [copasi-sbml](sweeps/copasi-sbml/bngsim-0.20.0-ffa0ddc5ec43/summary.md) | COPASI<br><sub>ODE</sub> | 939 of 992<br><sub>BioModels (SBML)</sub> | **7.3×** [1.8×, 17×] | 925 of 939 (99%) | 5 BNGsim error, 9 disagreed, 10 other simulator failed, 28 could not be prepared, 1 other simulator too slow |
| [amici-ode-sbml](sweeps/amici-ode-sbml/bngsim-0.20.0-ffa0ddc5ec43/summary.md) | AMICI<br><sub>ODE</sub> | 861 of 992<br><sub>BioModels (SBML)</sub> | **3.1×** [1.4×, 5.9×] | 831 of 861 (97%) | 13 disagreed, 85 other simulator failed, 33 could not be prepared |
| [amici-sens-net](sweeps/amici-sens-net/bngsim-0.20.0-ffa0ddc5ec43/summary.md) | AMICI<br><sub>forward sensitivities</sub> | 456 of 585<br><sub>BNGL models (.net)</sub> | **3.6×** [2.0×, 7.3×] | 450 of 456 (99%) | 1 BNGsim too slow, 18 BNGsim declined, 7 disagreed, 71 other simulator failed, 19 could not be prepared, 9 other simulator too slow, 4 not timed |
| [amici-sens-sbml](sweeps/amici-sens-sbml/bngsim-0.20.0-ffa0ddc5ec43/summary.md) | AMICI<br><sub>forward sensitivities</sub> | 713 of 992<br><sub>BioModels (SBML)</sub> | **4.7×** [1.7×, 11×] | 680 of 713 (95%) | 1 BNGsim too slow, 11 BNGsim error, 41 BNGsim declined, 31 disagreed, 62 other simulator failed, 125 could not be prepared, 3 other simulator too slow, 5 not timed |
| [amici-sens-antimony](sweeps/amici-sens-antimony/bngsim-0.20.0-ffa0ddc5ec43/summary.md) | AMICI<br><sub>forward sensitivities</sub> | 72 of 117<br><sub>Antimony models</sub> | **3.2×** [2.2×, 4.7×] | 71 of 72 (99%) | 7 BNGsim error, 1 could not be prepared, 37 not timed |
| [bngsim-bng3-net](sweeps/bngsim-bng3-net/bngsim-0.20.0-ffa0ddc5ec43/summary.md) | BioNetGen 3<br><sub>ODE</sub> | 551 of 585<br><sub>BNGL models (.net)</sub> | **9.5×** [4.6×, 23×] | 550 of 551 (99.8%) | 1 BNGsim error, 2 disagreed, 14 other simulator failed, 17 could not be prepared |
| [bngsim-bng3-sbml](sweeps/bngsim-bng3-sbml/bngsim-0.20.0-ffa0ddc5ec43/summary.md) | BioNetGen 3<br><sub>ODE</sub> | 778 of 992<br><sub>BioModels (SBML)</sub> | **55×** [17×, 210×] | 778 of 778 (100%) | 7 BNGsim error, 11 disagreed, 8 other simulator failed, 26 could not be prepared, 162 does not apply |

## Status

These are the results for bngsim 0.20.0, published 2026-12-16. bngsim 0.21.0 is on PyPI (checked 2026-12-21); its results will replace these when they are published. 13 suites are out of date: something they depend on has changed since they were run, such as a newer version of a simulator; [status.md](status.md) says what for each.

This page and the others in this directory are generated by `bench publish --index` from the published results, so they should not be edited by hand. [docs/published_format.md](../docs/published_format.md) describes the files.
