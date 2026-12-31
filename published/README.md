# BNGsim benchmark results

Results for **bngsim 0.22.0** (build `264b78b85774`), compared with the other simulators that can run the same models: BioNetGen (run_network, NFsim and BioNetGen 3), libRoadRunner, COPASI and AMICI. Every time was measured on the same type of computer: Intel(R) Xeon(R) CPU E5-2695 v4 @ 2.10GHz, x86_64, Linux. We have not yet run amici-ode-antimony, amici-ode-net, amici-ode-sbml, amici-sens-antimony, amici-sens-net, amici-sens-sbml, bngsim-bng3-net, bngsim-bng3-sbml, bngsim-nfsim, bngsim-run_network, bngsim-run_network-ssa, copasi-sbml, rm-nfsim, rr-antimony, rr-net, rr-sbml, settings-ode-net, settings-ode-sbml, settings-sens-net, settings-sens-sbml, structure-biomodels, structure-bngl-nf, structure-bngl-ode, structure-bngl-ssa and structure-ssys with bngsim 0.22.0, so their results are not shown.

**Easier to read:** [the same results as one web page](https://lanl.github.io/bngsim-benchmarks/published/results.html), with tables you can sort and details when you point at a number. The page is the file [results.html](results.html): downloaded, it works without a network connection.

More: [Correctness, model by model](correctness.md) · [Times, model by model](timing.md) · [What the reference engines got wrong, and where they were too slow](reference-failures.md) · [Status](status.md) · [Glossary](glossary.md) · [All results as JSON](index.json)

## The simulators

BioNetGen comes in several programs, and BNGsim has two network-free methods, so every page names each one the same way:

| name on these pages | version | what it is | how it is timed |
|---|---|---|---|
| BNGsim | 0.22.0 | the simulator these benchmarks test (bngsim on PyPI) | in the same process, the model kept loaded between runs |
| BNGsim (RuleMonkey) | 0.22.0 | BNGsim's network-free method nf_exact: the RuleMonkey algorithm, built into BNGsim | in the same process, the model kept loaded between runs |
| BNGsim (NFsim) | 0.22.0 | BNGsim's network-free method nf_reject: NFsim's code, built into BNGsim | in the same process, the model kept loaded between runs |
| BioNetGen 2 (run_network) | 2.9.7 | the network simulator (ODE, SSA and PSA) of the BioNetGen 2 distribution | started as a new process for every run (it cannot keep a model loaded) |
| BioNetGen 2 (NFsim) | 2.0.3 | the standalone NFsim program of the BioNetGen 2 distribution | started by BNG2.pl as a new process for every trajectory |
| BioNetGen 3 | 3.0.0a1 | BioNetGen 3 (the bionetgen 3 package) with its own ODE solver (CVODE), on the same .net file | in the same process, reading the .net file again for every run |
| Catalyst.jl | 17.2.1 | Julia's reaction-network simulator (ODE, SSA), with the solver Julia picks by itself | in a Julia process of its own, the model kept loaded between runs |
| libRoadRunner | 2.12.0 | an SBML simulator (ODE, SSA, steady state) | in the same process, the model kept loaded between runs |
| COPASI | 4.49.313 | an SBML simulator (ODE, SSA, steady state), run through BASICO | in the same process, the model kept loaded between runs |
| AMICI | 1.3.0 | an SBML simulator that compiles each model to C++ (ODE, sensitivities, steady state) | in the same process, the model kept loaded between runs |
| PyBioNetFit + BNGsim | 0.22.0 | the PyBioNetFit fitting program, with BNGsim simulating the model | PyBioNetFit's own runs |
| PyBioNetFit + BioNetGen 2 | 2.9.7 | the PyBioNetFit fitting program, with BioNetGen 2 (run_network) simulating the model | PyBioNetFit's own runs |

Not run in these benchmarks: BioNetGen 3's stochastic methods (SSA, PSA) and NFsim run from BioNetGen 3.

## Correctness

BNGsim gave a correct answer in **185 of 185 tests** (130 models in 13 suites), and was wrong in none.

How an answer is judged: a test runs one model with BNGsim and with every other simulator that can run it, and compares the answers. A simulator's answer is correct when it agrees with the others. When one simulator disagrees with two that agree, the one that disagrees is wrong. When BNGsim and one other simulator disagree and no third simulator settles it, the test counts against BNGsim, unless a review traced the disagreement to the other simulator ([attributions.yaml](attributions.yaml)).

| simulator | version | tests it ran in | correct | wrong answer | failed to finish | unsupported |
|---|---|--:|--:|--:|--:|--:|
| **BNGsim** | 0.22.0 | 185 | 185 | 0 | 0 | 0 |
| BioNetGen 2 (run_network) | 2.9.7 | 110 | 110 | 0 | 0 | 0 |
| libRoadRunner | 2.12.0 | 100 | 88 | 10 | 2 | 0 |
| COPASI | 4.49.313 | 98 | 77 | 6 | 15 | 0 |
| AMICI | 1.3.0 | 95 | 88 | 2 | 5 | 0 |
| BioNetGen 2 (NFsim) | 2.0.3 | 40 | 40 | 0 | 0 | 0 |
| BioNetGen 3 | 3.0.0a1 | 19 | 17 | 0 | 2 | 0 |
| Catalyst.jl | 17.2.1 | 40 | 30 | 1 | 9 | 0 |
| PyBioNetFit + BioNetGen 2 | 2.9.7 | 10 | 10 | 0 | 0 | 0 |

A simulator is run only in the tests it applies to: an SBML simulator is not run on a BioNetGen XML file, for example. Failed to finish counts a crash, a solver that reported it could not converge, and a run that exceeded its time limit. Unsupported means the simulator, or our code for running it, cannot run that model faithfully. [correctness.md](correctness.md) gives every model's result.

## Speed

Each number is how many times faster BNGsim was than the simulator in that column: the other simulator's time divided by BNGsim's, on the same model. **Above 1× means BNGsim was faster; below 1× means it was slower.** A cell gives the median over the suite's cases (a case is one model, or one model in one setting or at one PSA level), the lowest and highest ratios in brackets, and in how many cases BNGsim was faster. Only cases where both simulators gave a correct answer are compared. Where either one gave no usable answer (too slow, a crash, a wrong answer), the count is given after the semicolon, and those cases are not in the median. A cell also says where a time could not be checked for correctness (a whole fit, an adjoint gradient) or is an estimate (finite differences, from the simulator's plain runs).

![BNGsim's speedup over each simulator, model by model](figures/speedups.svg)

Each dot is one case (a model, or a model in one setting); the diamond is the median; dots to the right of the 1× line are cases where BNGsim was faster.

### Repeat runs

The time of one run with the model already loaded and, where the simulator compiles it, compiled: what a fit or a parameter scan repeats. Each time is the median of repeated runs after one run that is not timed. Of these 42 comparisons, BNGsim's median was faster in 36, about the same (within 10%) in 2 and slower in 4: ssa-sbml against Catalyst.jl, ss-net against libRoadRunner, ss-sbml against AMICI and ssa-net against Catalyst.jl.

| suite | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI | BioNetGen 2 (NFsim) | BioNetGen 3 | Catalyst.jl |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| [fit-net](timing.md#fit-net-parameter-fitting-pybionetfit-with-bngsim-against-pybionetfit-with-bionetgen-2-objective-at-21-fixed-points)<br><sub>parameter fitting: PyBioNetFit with BNGsim against PyBioNetFit with BioNetGen 2 (objective at 21 fixed points)</sub> | **14×** [8.7×, 36×]<br><sub>faster on 10 of 10</sub> |  |  |  |  |  |  |
| [ode-net](timing.md#ode-net-ode-simulation-of-bionetgen-networks-net)<br><sub>ODE simulation of BioNetGen networks (.net)</sub> | **10×** [2.3×, 210×]<br><sub>faster on 10 of 10</sub> | **2.4×** [1.1×, 45×]<br><sub>faster on 10 of 10</sub> | **45×** [9.6×, 1011×]<br><sub>faster on 9 of 9; 1 too slow</sub> | **2.8×** [1.2×, 5.0×]<br><sub>faster on 7 of 7; 3 too slow</sub> |  | **15×** [6.5×, 285×]<br><sub>faster on 8 of 8; 1 crash, 1 did not converge</sub> | **5.0×** [0.66×, 9.6×]<br><sub>faster on 6 of 7; 3 crash</sub> |
| [ode-sbml](timing.md#ode-sbml-ode-simulation-of-sbml-models)<br><sub>ODE simulation of SBML models</sub> | **31×** [22×, 63×]<br><sub>faster on 8 of 8</sub> | **1.2×** [0.84×, 1.8×]<br><sub>faster on 6 of 9</sub> | **13×** [7.0×, 34×]<br><sub>faster on 9 of 9</sub> | **1.8×** [1.5×, 8.3×]<br><sub>faster on 9 of 9</sub> |  | **143×** [38×, 333×]<br><sub>faster on 8 of 8</sub> | **4.2×** [2.0×, 26×]<br><sub>faster on 8 of 8; 1 crash</sub> |
| [ssa-sbml](timing.md#ssa-sbml-exact-stochastic-simulation-ssa-of-sbml-models)<br><sub>exact stochastic simulation (SSA) of SBML models</sub> | **9.4×** [2.6×, 34×]<br><sub>faster on 2 of 2</sub> | **2.0×** [0.91×, 6.4×]<br><sub>faster on 7 of 8; 1 wrong answer</sub> | **1.6×** [1.0×, 4.0×]<br><sub>faster on 9 of 9</sub> |  |  |  | **0.63×** [0.071×, 0.71×]<br><sub>faster on 0 of 6; 3 crash</sub> |
| [ss-net](timing.md#ss-net-steady-states-of-net-networks)<br><sub>steady states of .net networks</sub> | **4.6×** [2.9×, 13×]<br><sub>faster on 10 of 10</sub> | **0.41×** [0.053×, 0.75×]<br><sub>faster on 0 of 5; 1 did not converge, 4 wrong answer</sub> | **1.8×** [1.1×, 1934×]<br><sub>faster on 5 of 5; 4 did not converge, 1 wrong answer</sub> | **0.95×** [0.30×, 1.7×]<br><sub>faster on 4 of 9; 1 wrong answer</sub> |  |  |  |
| [ss-sbml](timing.md#ss-sbml-steady-states-of-sbml-models)<br><sub>steady states of SBML models</sub> | **11×** [4.5×, 15×]<br><sub>faster on 10 of 10</sub> | **9.7×** [0.14×, 15×]<br><sub>faster on 8 of 10</sub> | **1.9×** [0.77×, 122×]<br><sub>faster on 9 of 10</sub> | **0.73×** [0.52×, 0.86×]<br><sub>faster on 0 of 10</sub> |  |  |  |
| [ssa-net](timing.md#ssa-net-exact-stochastic-simulation-ssa-of-net-networks)<br><sub>exact stochastic simulation (SSA) of .net networks</sub> | **5.2×** [1.5×, 47×]<br><sub>faster on 10 of 10</sub> | **2.3×** [1.6×, 17×]<br><sub>faster on 10 of 10</sub> | **2.7×** [0.61×, 140×]<br><sub>faster on 9 of 10</sub> |  |  |  | **0.58×** [0.077×, 1.4×]<br><sub>faster on 2 of 9; 1 too slow</sub> |
| [psa-net](timing.md#psa-net-partial-scaling-stochastic-simulation-psa-of-net-networks)<br><sub>partial-scaling stochastic simulation (PSA) of .net networks</sub> | **0.92×** [0.57×, 5.7×]<br><sub>faster on 17 of 50</sub> |  |  |  |  |  |  |
| [sens-net](timing.md#sens-net-forward-sensitivities-of-net-networks)<br><sub>forward sensitivities of .net networks</sub> | **19×** [11×, 28×]<br><sub>faster on 15 of 15; time estimated from plain runs</sub> |  | no time to compare<br><sub>4 too slow, 1 crash, 3 wrong answer</sub> | **2.3×** [1.2×, 4.7×]<br><sub>faster on 14 of 14; 1 did not converge</sub> |  |  |  |
| [sens-net](timing.md#sens-net-gradient-of-a-log-likelihood-net-networks)<br><sub>gradient of a log-likelihood, .net networks</sub> |  |  |  | **5.0×** [0.99×, 20×]<br><sub>faster on 9 of 10; times not checked for correctness</sub> |  |  |  |
| [ode-antimony](timing.md#ode-antimony-ode-simulation-of-antimony-models)<br><sub>ODE simulation of Antimony models</sub> |  | **1.3×** [0.83×, 14×]<br><sub>faster on 6 of 10</sub> | **20×** [8.9×, 813×]<br><sub>faster on 9 of 9; 1 crash</sub> | **1.9×** [1.5×, 8.1×]<br><sub>faster on 9 of 9; 1 too slow</sub> |  |  |  |
| [sens-sbml](timing.md#sens-sbml-forward-sensitivities-of-sbml-models)<br><sub>forward sensitivities of SBML models</sub> |  | **2.6×** [1.5×, 3.9×]<br><sub>faster on 10 of 10; time estimated from plain runs</sub> |  | **1.6×** [0.86×, 2.4×]<br><sub>faster on 8 of 10</sub> |  |  |  |
| [nf-xml-aggregation](timing.md#nf-xml-aggregation-network-free-simulation-of-aggregation-models-rulemonkey-in-bngsim)<br><sub>network-free simulation of aggregation models (RuleMonkey in BNGsim)</sub> |  |  |  |  | **2.2×** [1.0×, 13×]<br><sub>faster on 10 of 10</sub> |  |  |
| [nf-xml-aggregation](timing.md#nf-xml-aggregation-network-free-simulation-of-aggregation-models-nfsim-built-into-bngsim)<br><sub>network-free simulation of aggregation models (NFsim built into BNGsim)</sub> |  |  |  |  | **1.1×** [0.85×, 3.5×]<br><sub>faster on 7 of 10</sub> |  |  |
| [nf-xml-signaling](timing.md#nf-xml-signaling-network-free-simulation-of-signaling-models-rulemonkey-in-bngsim)<br><sub>network-free simulation of signaling models (RuleMonkey in BNGsim)</sub> |  |  |  |  | **1.6×** [0.75×, 49×]<br><sub>faster on 9 of 10</sub> |  |  |
| [nf-xml-signaling](timing.md#nf-xml-signaling-network-free-simulation-of-signaling-models-nfsim-built-into-bngsim)<br><sub>network-free simulation of signaling models (NFsim built into BNGsim)</sub> |  |  |  |  | **1.1×** [0.86×, 21×]<br><sub>faster on 7 of 10</sub> |  |  |

The fit-net row times PyBioNetFit, a fitting program, running with each simulator: one evaluation of the objective function, repeated.

### One run from scratch

The time to load the model, compile it where the simulator does, and run it once. Of these 42 comparisons, BNGsim's median was faster in 25, about the same (within 10%) in 3 and slower in 14.

| suite | BioNetGen 2 (run_network) | libRoadRunner | COPASI | AMICI | BioNetGen 2 (NFsim) | BioNetGen 3 | Catalyst.jl |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| [fit-net](timing.md#fit-net-parameter-fitting-pybionetfit-with-bngsim-against-pybionetfit-with-bionetgen-2-one-whole-fit)<br><sub>parameter fitting: PyBioNetFit with BNGsim against PyBioNetFit with BioNetGen 2 (one whole fit)</sub> | **5.0×** [3.1×, 17×]<br><sub>faster on 10 of 10; times not checked for correctness</sub> |  |  |  |  |  |  |
| [ode-net](timing.md#ode-net-ode-simulation-of-bionetgen-networks-net)<br><sub>ODE simulation of BioNetGen networks (.net)</sub> | **0.52×** [0.30×, 2.0×]<br><sub>faster on 3 of 10</sub> | **0.83×** [0.47×, 2.7×]<br><sub>faster on 3 of 10</sub> | **0.82×** [0.58×, 14×]<br><sub>faster on 3 of 9; 1 too slow</sub> | **10×** [6.8×, 29×]<br><sub>faster on 7 of 7; 3 too slow</sub> |  | **0.42×** [0.31×, 2.6×]<br><sub>faster on 1 of 8; 1 crash, 1 did not converge</sub> | **8.1×** [2.3×, 58×]<br><sub>faster on 7 of 7; 3 crash</sub> |
| [ode-sbml](timing.md#ode-sbml-ode-simulation-of-sbml-models)<br><sub>ODE simulation of SBML models</sub> | **0.59×** [0.54×, 1.1×]<br><sub>faster on 1 of 8</sub> | **0.54×** [0.19×, 0.75×]<br><sub>faster on 0 of 9</sub> | **1.6×** [0.43×, 2.0×]<br><sub>faster on 8 of 9</sub> | **105×** [27×, 173×]<br><sub>faster on 9 of 9</sub> |  | **3.5×** [0.59×, 4.8×]<br><sub>faster on 7 of 8</sub> | **161×** [125×, 251×]<br><sub>faster on 8 of 8; 1 crash</sub> |
| [ssa-sbml](timing.md#ssa-sbml-exact-stochastic-simulation-ssa-of-sbml-models)<br><sub>exact stochastic simulation (SSA) of SBML models</sub> | **3.2×** [2.5×, 4.1×]<br><sub>faster on 2 of 2</sub> | **2.0×** [0.22×, 4.8×]<br><sub>faster on 7 of 8; 1 wrong answer</sub> | **1.6×** [0.26×, 3.6×]<br><sub>faster on 7 of 9</sub> |  |  |  | **7.8×** [2.2×, 97×]<br><sub>faster on 6 of 6; 3 ensembles of different sizes</sub> |
| [ss-net](timing.md#ss-net-steady-states-of-net-networks)<br><sub>steady states of .net networks</sub> | **0.87×** [0.43×, 1.7×]<br><sub>faster on 4 of 10</sub> | **0.79×** [0.61×, 4.2×]<br><sub>faster on 2 of 5; 1 did not converge, 4 wrong answer</sub> | **0.78×** [0.64×, 40×]<br><sub>faster on 1 of 5; 4 did not converge, 1 wrong answer</sub> | **15×** [1.1×, 23×]<br><sub>faster on 9 of 9; 1 wrong answer</sub> |  |  |  |
| [ss-sbml](timing.md#ss-sbml-steady-states-of-sbml-models)<br><sub>steady states of SBML models</sub> | **2.0×** [0.087×, 2.7×]<br><sub>faster on 9 of 10</sub> | **3.9×** [0.70×, 7.6×]<br><sub>faster on 7 of 10</sub> | **0.73×** [0.66×, 23×]<br><sub>faster on 2 of 10</sub> | **198×** [62×, 238×]<br><sub>faster on 10 of 10</sub> |  |  |  |
| [ssa-net](timing.md#ssa-net-exact-stochastic-simulation-ssa-of-net-networks)<br><sub>exact stochastic simulation (SSA) of .net networks</sub> | **1.5×** [0.76×, 2.6×]<br><sub>faster on 9 of 10</sub> | **1.1×** [0.76×, 4.4×]<br><sub>faster on 6 of 10</sub> | **1.1×** [0.63×, 3.3×]<br><sub>faster on 6 of 10</sub> |  |  |  | **8.1×** [0.79×, 46×]<br><sub>faster on 8 of 9; 1 ensembles of different sizes</sub> |
| [psa-net](timing.md#psa-net-partial-scaling-stochastic-simulation-psa-of-net-networks)<br><sub>partial-scaling stochastic simulation (PSA) of .net networks</sub> | **0.95×** [0.58×, 3.0×]<br><sub>faster on 14 of 50</sub> |  |  |  |  |  |  |
| [sens-net](timing.md#sens-net-forward-sensitivities-of-net-networks)<br><sub>forward sensitivities of .net networks</sub> | **0.53×** [0.20×, 8.0×]<br><sub>faster on 5 of 15; time estimated from plain runs</sub> |  | no time to compare<br><sub>4 too slow, 1 crash, 3 wrong answer</sub> | **5.0×** [3.1×, 14×]<br><sub>faster on 14 of 14; 1 did not converge</sub> |  |  |  |
| [sens-net](timing.md#sens-net-gradient-of-a-log-likelihood-net-networks)<br><sub>gradient of a log-likelihood, .net networks</sub> |  |  |  | **6.4×** [3.2×, 14×]<br><sub>faster on 10 of 10; times not checked for correctness</sub> |  |  |  |
| [ode-antimony](timing.md#ode-antimony-ode-simulation-of-antimony-models)<br><sub>ODE simulation of Antimony models</sub> |  | **0.43×** [0.19×, 1.9×]<br><sub>faster on 1 of 10</sub> | **0.67×** [0.51×, 8.0×]<br><sub>faster on 2 of 9; 1 crash</sub> | **24×** [6.0×, 30×]<br><sub>faster on 9 of 9; 1 too slow</sub> |  |  |  |
| [sens-sbml](timing.md#sens-sbml-forward-sensitivities-of-sbml-models)<br><sub>forward sensitivities of SBML models</sub> |  | **0.38×** [0.066×, 1.0×]<br><sub>faster on 2 of 10; time estimated from plain runs</sub> |  | **14×** [2.6×, 46×]<br><sub>faster on 10 of 10</sub> |  |  |  |
| [nf-xml-aggregation](timing.md#nf-xml-aggregation-network-free-simulation-of-aggregation-models-rulemonkey-in-bngsim)<br><sub>network-free simulation of aggregation models (RuleMonkey in BNGsim)</sub> |  |  |  |  | **2.0×** [0.90×, 8.7×]<br><sub>faster on 9 of 10</sub> |  |  |
| [nf-xml-aggregation](timing.md#nf-xml-aggregation-network-free-simulation-of-aggregation-models-nfsim-built-into-bngsim)<br><sub>network-free simulation of aggregation models (NFsim built into BNGsim)</sub> |  |  |  |  | **1.1×** [0.80×, 2.4×]<br><sub>faster on 5 of 10</sub> |  |  |
| [nf-xml-signaling](timing.md#nf-xml-signaling-network-free-simulation-of-signaling-models-rulemonkey-in-bngsim)<br><sub>network-free simulation of signaling models (RuleMonkey in BNGsim)</sub> |  |  |  |  | **1.4×** [0.75×, 32×]<br><sub>faster on 9 of 10</sub> |  |  |
| [nf-xml-signaling](timing.md#nf-xml-signaling-network-free-simulation-of-signaling-models-nfsim-built-into-bngsim)<br><sub>network-free simulation of signaling models (NFsim built into BNGsim)</sub> |  |  |  |  | **0.96×** [0.77×, 4.2×]<br><sub>faster on 4 of 10</sub> |  |  |

The fit-net row times one whole fit with PyBioNetFit, run once from a fresh start with each simulator.

BNGsim compiles each ODE model to machine code before its first run. On a small model, run once, that costs more than it saves, and a simulator that does not compile can finish first; the compiled code pays off when the model is run again.

The notes under each suite's tables on [timing.md](timing.md) say how each simulator is run, for example which ones start a new process for every run.

## Showcases

We also ran a few large applications in full. They are too costly to repeat for every bngsim release, so we report them separately, in [showcases](../showcases/README.md), each with the bngsim build, the other simulators and the computer it was measured with. They are not counted in the totals above.

- [Fröhlich 2018: Cost of a gradient over a time course](../showcases/pan_cancer_drug_response_froehlich2018/gradient-time-course/bngsim-0.20.0-ffa0ddc5ec43/README.md), measured with bngsim 0.20.0 on Intel(R) Xeon(R) Gold 6132 CPU @ 2.60GHz, x86_64, Linux.

## Status

These are the results for bngsim 0.22.0, published 2026-12-31. This is the newest release on PyPI (checked 2026-12-31). Every suite is up to date ([status.md](status.md)).

This page and the others in this directory are generated by `bench publish --index` from the published results, so they should not be edited by hand. [docs/published_format.md](../docs/published_format.md) describes the files.
