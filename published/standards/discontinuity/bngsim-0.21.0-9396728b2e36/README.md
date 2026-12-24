# discontinuity

bngsim's discontinuity suite: switches and events against exact answers. BNGsim 0.21.0 (9396728b2e36), AMICI 1.3.0, suite v0.20.0 (`ffa0ddc5ec43`).

**Named selection:** amici: every case except many_switches_3000. AMICI's build of this 3,000-switch model did not finish within the four-hour build budget; bngsim's two points are included and both are right.

These cases were written to catch bngsim's failures during its integrator refactor (lanl/bngsim#1781), and bngsim's next integrator is being built against them. The set was not written neutrally.

This snapshot covers 102 cases on bngsim (15326 points) and 101 cases on amici (15324 points), each judged against its exact answer.
93 of bngsim's 102 cases and 92 of AMICI's 101 cases have time-course points; the others are steady-state or diffrax-only cases and have no rows. `runs.csv` has one row per run; `record.json` is the summary; `amici_coverage.json` says which cases AMICI could be given.

## Results by family

### bngsim

| family | right | refused_as_owed | refused | answered_where_none_exists | wrong_warned | wrong_silent | solver_failure | timeout | cannot_express | runs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bend | 1449 | 0 | 0 | 0 | 18 | 43 | 0 | 30 | 0 | 1540 |
| clock | 2689 | 0 | 0 | 0 | 92 | 440 | 261 | 52 | 0 | 3534 |
| coincident | 2090 | 156 | 234 | 66 | 0 | 47 | 56 | 19 | 0 | 2668 |
| event | 1081 | 12 | 72 | 98 | 0 | 61 | 0 | 12 | 0 | 1336 |
| parked | 437 | 0 | 270 | 72 | 0 | 11 | 2 | 0 | 0 | 792 |
| pulse | 839 | 0 | 4 | 0 | 16 | 47 | 32 | 0 | 0 | 938 |
| residual | 823 | 0 | 0 | 0 | 0 | 17 | 0 | 0 | 0 | 840 |
| sawtooth | 631 | 0 | 0 | 0 | 6 | 2 | 41 | 0 | 0 | 680 |
| slide | 398 | 32 | 472 | 0 | 0 | 0 | 2 | 136 | 0 | 1040 |
| step | 1337 | 0 | 306 | 74 | 12 | 78 | 151 | 0 | 0 | 1958 |
| **all** | **11774** | **200** | **1358** | **310** | **144** | **746** | **545** | **249** | **0** | **15326** |

### amici

| family | right | refused_as_owed | refused | answered_where_none_exists | wrong_warned | wrong_silent | solver_failure | timeout | cannot_express | runs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bend | 1065 | 0 | 0 | 0 | 1 | 128 | 345 | 1 | 0 | 1540 |
| clock | 2842 | 0 | 0 | 0 | 0 | 349 | 184 | 159 | 0 | 3534 |
| coincident | 2196 | 0 | 0 | 200 | 0 | 224 | 48 | 0 | 0 | 2668 |
| event | 1142 | 0 | 0 | 110 | 0 | 18 | 60 | 0 | 6 | 1336 |
| parked | 463 | 0 | 0 | 72 | 0 | 245 | 12 | 0 | 0 | 792 |
| pulse | 806 | 0 | 0 | 0 | 0 | 126 | 0 | 0 | 6 | 938 |
| residual | 840 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 840 |
| sawtooth | 680 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 680 |
| slide | 0 | 0 | 0 | 0 | 0 | 0 | 1040 | 0 | 0 | 1040 |
| step | 1397 | 0 | 0 | 158 | 0 | 171 | 86 | 0 | 144 | 1956 |
| **all** | **11431** | **0** | **0** | **540** | **1** | **1261** | **1775** | **160** | **156** | **15324** |

## What the classes mean

| class | meaning |
|---|---:|
| right | matched the exact answer within the case's allowance |
| refused_as_owed | refused where no answer exists, as the case requires |
| refused | refused by name where an answer exists |
| answered_where_none_exists | returned a result where no answer exists |
| wrong_warned | returned a wrong result and raised a warning |
| wrong_silent | returned a wrong result and raised no warning |
| solver_failure | stopped with a solver error |
| crashed | the engine's process died |
| timeout | ran past its time limit |
| cannot_express | the engine cannot be given the case |
| reference_failed | the exact answer could not be computed |
| harness_error | the harness failed; says nothing about the engine |

## Known failures, refused points, and points the nightly leaves out

bngsim's suite marks 2078 runs with a known bngsim issue. Of bngsim's 3352 runs in a failing class, 2078 carry such a mark; the rest are new failures.

On 704 points per engine the case owes a refusal. AMICI has no way to refuse a run, so a result there is classed `answered_where_none_exists` and shown in its own column, not as `wrong_silent`. bngsim: 310, amici: 540.

The set includes 787 points per engine that bngsim's own nightly leaves out because their outcome depends on the exact step sequence. Each row records the reason (`left_out_by_suite`). Their classes: bngsim: {'answered_where_none_exists': 15, 'refused': 23, 'refused_as_owed': 8, 'right': 448, 'solver_failure': 114, 'timeout': 20, 'wrong_silent': 115, 'wrong_warned': 44}, amici: {'answered_where_none_exists': 21, 'cannot_express': 1, 'right': 471, 'solver_failure': 180, 'timeout': 74, 'wrong_silent': 40}.

## AMICI coverage

AMICI could be given 95 of 102 cases; 6 it cannot express; 1 did not build.

Cases AMICI cannot be given:

| case | why |
|---|---:|
| event_unlisted_value | AMICI could not build it: SBMLException: Events with execution delays are currently not supported in AMICI. |
| floor_state | AMICI could not build it: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part of a bs_fy: "floor(bs_Xobs)"! |
| mod_state | AMICI could not build it: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part of a bs_fy: "floor(bs_Xobs)"! |
| table_index_function | net_to_sbml cannot write it: ConversionError: function 'F': expression uses function call(s) 'tfun_F' that net2sbml cannot translate to MathML. |
| table_kink_switch_time | net_to_sbml cannot write it: ConversionError: function 'g': expression uses function call(s) 'tfun_g' that net2sbml cannot translate to MathML. |
| table_step_switch_time | net_to_sbml cannot write it: ConversionError: function 'tf': expression uses function call(s) 'tfun_tf' that net2sbml cannot translate to MathML. |

Cases whose AMICI build did not finish:

| case | why |
|---|---:|
| many_switches_3000 | the build did not finish: {'timeout': 'build many_switches_3000'} |

Files: `runs.csv` (one row per run), `record.json` (counts, coverage and provenance), `amici_coverage.json`, `manifest.json` (hashes).

Re-run: `bench submit 'discontinuity/' && bench discontinuity publish`.
