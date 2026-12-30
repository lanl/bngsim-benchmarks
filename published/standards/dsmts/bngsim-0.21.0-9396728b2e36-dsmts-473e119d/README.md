# dsmts

Discrete Stochastic Models Test Suite (DSMTS), 39 stochastic cases. BNGsim 0.21.0 (9396728b2e36), suite 3.4.0-36-g473e119dd at `473e119dd572`.

The 39 DSMTS-proper stochastic cases, used whole. Each case's SBML and published mean/sd CSVs are pinned by SHA-256; BNGsim draws 10000 exact-SSA replicates per case. The verdict is the suite's own Z/Y test with each case's settings ranges; `strict_pass` requires no exceedances beyond those covered by a recorded annotation.

## Outcomes

| outcome | cases |
|---|---:
| PASS | 39 |
| DIFF | 0 |
| UNSUPPORTED | 0 |
| BAD_TEST | 0 |
| EXCEPTION | 0 |
| SKIP | 0 |

Strict pass: 38 / 39.

## Cases

| case | synopsis | outcome | strict | Z failures | Y failures |
|---|---|---|---|---:|---:|
| 00001 | Basic two-reaction system | PASS | yes | 0 | 0 |
| 00002 | Basic two-reaction system with local parameters. | PASS | yes | 0 | 0 |
| 00003 | Basic two-reaction system. | PASS | yes | 0 | 3 |
| 00004 | Basic two-reaction system. | PASS | yes | 0 | 0 |
| 00005 | Basic two-reaction system. | PASS | yes | 0 | 0 |
| 00006 | Basic two-reaction system with boundary species | PASS | yes | 0 | 0 |
| 00007 | Basic two-reaction system with two species | PASS | yes | 0 | 0 |
| 00008 | Basic two-reaction system | PASS | yes | 0 | 0 |
| 00009 | Basic two-reaction system | PASS | yes | 0 | 0 |
| 00010 | Basic two-reaction system | PASS | yes | 0 | 0 |
| 00011 | Basic two-reaction system | PASS | yes | 0 | 0 |
| 00012 | Basic two-reaction system | PASS | yes | 0 | 0 |
| 00013 | Basic two-reaction system | PASS | yes | 0 | 0 |
| 00014 | Basic two-reaction system | PASS | yes | 0 | 0 |
| 00015 | Basic two-reaction system | PASS | yes | 0 | 0 |
| 00016 | Basic two-reaction system | PASS | yes | 0 | 0 |
| 00017 | Basic two-reaction system | PASS | yes | 0 | 0 |
| 00018 | Basic two-reaction system | PASS | yes | 0 | 0 |
| 00019 | Basic two-reaction system plus an assignment rule | PASS | yes | 0 | 0 |
| 00020 | Basic two-reaction system. | PASS | yes | 0 | 0 |
| 00021 | Basic two-reaction system. | PASS | yes | 0 | 0 |
| 00022 | Basic two-reaction system. | PASS | yes | 0 | 0 |
| 00023 | Basic two-reaction system. | PASS | yes | 0 | 0 |
| 00024 | Basic two-reaction system. | PASS | yes | 0 | 0 |
| 00025 | Basic two-reaction system. | PASS | yes | 0 | 0 |
| 00026 | Basic two-reaction system. | PASS | yes | 0 | 0 |
| 00027 | Basic two-reaction system. | PASS | yes | 0 | 0 |
| 00028 | Basic two-reaction system with event. | PASS | yes | 0 | 0 |
| 00029 | Basic two-reaction system with event. | PASS | yes | 0 | 0 |
| 00030 | Basic two-reaction system. | PASS | yes | 0 | 0 |
| 00031 | Basic two-reaction system. | PASS | yes | 0 | 0 |
| 00032 | Basic two-reaction system with event. | PASS | yes | 0 | 0 |
| 00033 | Basic two-reaction system with event. | PASS | yes | 28 | 0 |
| 00034 | Basic two-reaction system. | PASS | yes | 0 | 0 |
| 00035 | Basic two-reaction system. | PASS | yes | 0 | 0 |
| 00036 | Basic two-reaction system. | PASS | yes | 0 | 0 |
| 00037 | Basic two-reaction system. | PASS | yes | 0 | 0 |
| 00038 | Basic two-reaction system. | PASS | yes | 0 | 0 |
| 00039 | Basic two-reaction system. | PASS | no | 1 | 0 |

Files: `conformance.csv` (one row per case), `cases.json` (per-variable Z/Y detail), `record.json` (provenance), `manifest.json` (hashes).

Re-run: `bench standards dsmts fetch && bench submit 'dsmts/' && bench standards dsmts publish`.
