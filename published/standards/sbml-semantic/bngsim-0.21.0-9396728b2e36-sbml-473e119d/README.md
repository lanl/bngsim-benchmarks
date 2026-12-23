# sbml-semantic

SBML Test Suite semantic cases (TimeCourse), in the suite's conventions. BNGsim 0.21.0 (9396728b2e36), suite 3.4.0-36-g473e119dd at `473e119dd572`.

This is a standards conformance artifact, not a core suite. The suite is used whole at its pinned commit; the per-case rows are in `conformance.csv`.

Measured versions: BNGsim (suite conventions) 0.21.0, BNGsim (defaults) 0.21.0, libRoadRunner 2.12.0, AMICI 1.3.0, COPASI 4.49.313.

## Conventions: `sbml-test-suite`

BNGsim ran in its SBML Test Suite conventions mode (`sbml_test_suite=True`, the runners' `--sbml-test-suite`), not at its defaults. This is a deliberate non-default mode: every other track in this repository runs each engine at its own defaults, but this one tests conformance to the SBML specification, and the suite's expected values follow the spec's constants. In this mode the `avogadro` csymbol reads as the spec's 6.02214179e23 instead of BNGsim's default, the SI value 6.02214076e23 (cases 00960, 00961 and 01323), and an empty `AlgebraicRule` is refused, as the suite's tag-level `AlgebraicRule` declaration says (case 01244). Nothing else about the load or the run changes.

## Engines (fair shared grading)

Every engine is graded through the same kernel, with the same tolerances and variable resolution. *Pass* and *fail* are measured here on the versions this benchmark runs, over the supported core cases; `supported pass` is pass / (pass + fail), the official table's metric.

BNGsim runs twice. **BNGsim (suite conventions)** is the configuration of its public submission: the SBML spec's Avogadro constant and refusal of an empty `AlgebraicRule`. **BNGsim (defaults)** uses the SI-exact constant and treats an empty rule as a no-op. The suite row takes *unsupported* from the public tag declaration plus clean measured refusals. The defaults row is classified from its own clean refusals, because a tag-level `AlgebraicRule` declaration cannot distinguish an empty rule (supported at defaults) from a non-empty one (refused). For the other engines, *unsupported* is their public declaration plus clean measured refusals. The official-equivalent score below is BNGsim's suite-conventions run alone; the other engines have no official-runner wrapper here.

| engine | supported | unsupported | pass | fail | supported pass |
|---|---:|---:|---:|---:|---:|
| BNGsim (suite conventions) | 1466 | 200 | 1466 | 0 | 100.0% |
| BNGsim (defaults) | 1467 | 199 | 1464 | 3 | 99.8% |
| libRoadRunner | 1383 | 283 | 1380 | 3 | 99.8% |
| AMICI | 1195 | 471 | 1145 | 50 | 95.8% |
| COPASI | 1308 | 358 | 1271 | 37 | 97.2% |

The core denominator is this checkout's 1,666 cases (1,789 in-scope TimeCourse cases less 123 hierarchical comp cases). The official database uses 1,664 core cases from its own 1,821-case selection; the two are not mixed.

Hierarchical `comp` cases are outside the shared core comparison: BNGsim's suite-conventions run passed 114 and failed 0 of 114 supported; its defaults run passed 114 and failed 0 of 114 supported. The other public submissions do not cover comp.

Support declarations: BNGsim (suite conventions) 0.11.31 (2026-07-06, https://sbml.bioquant.uni-heidelberg.de/submission/details/72); BNGsim (defaults): measured clean refusals; the suite-conventions tag declaration is not applied (suite submission 0.11.31, https://sbml.bioquant.uni-heidelberg.de/submission/details/72); libRoadRunner 2.2.0 (2025-08-23, https://sbml.bioquant.uni-heidelberg.de/submission/details/67); AMICI 1.0.1 (2026-04-27, https://sbml.bioquant.uni-heidelberg.de/submission/details/71); COPASI 4.34.251 (2022-01-13, https://sbml.bioquant.uni-heidelberg.de/submission/details/62).

## Official-equivalent score (BNGsim)

| outcome | cases |
|---|---:
| Match | 1580 |
| NoMatch | 0 |
| CannotSolve | 0 |
| Unsupported | 243 |
| Error | 0 |
| Unavailable | 0 |
| Skipped | 0 |

## BNGsim's fair status

| status | cases |
|---|---:
| load_fail | 176 |
| pass | 1580 |
| sim_fail | 33 |
| skipped | 34 |

Files: `sbml_test_suite_results.json` (fair, with per-engine summaries and tag support), `score_results.json` (official-equivalent, with `_meta`), `record.json` (bench provenance/freshness), `conformance.csv` (per-case, per-engine), `tag_support.csv` (per-tag, per-engine).

Re-run: `bench standards fetch && bench standards run --engines all && bench standards score && bench standards publish`.
