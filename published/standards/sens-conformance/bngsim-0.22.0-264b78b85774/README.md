# sens-conformance

AMICI sensitivity edge cases (analytic oracles + AMICI fixtures). BNGsim 0.22.0 (264b78b85774).

Six analytic oracles and seven AMICI fixtures, run as a standards conformance set, not a core suite. Per-case outcomes are in `conformance.csv`; the full records are `oracle.json`, `fixtures.json` and `arbitration.json`.

| kind | case | outcome | detail |
|---|---|---|---|
| oracle | ic_only | PASS | 4.698184477711691e-09 |
| oracle | ic_nested | PASS | 3.0967616161290567e-09 |
| oracle | ic_const_assignment | PASS | 4.037166462544127e-09 |
| oracle | ic_and_rate | PASS | 5.896174797988057e-07 |
| oracle | scale_spread | PASS | 1.302848440697314e-08 |
| oracle | conserved_total | PASS | 8.881784197001252e-16 |
| fixture | dirac | PASS | 0.0001303386446053309 |
| fixture | events | PASS | 1.123424269723185e-05 |
| fixture | jakstat_adjoint | PASS | 0.0002675465526518175 |
| fixture | nested_events | PASS | 8.056984260240086e-07 |
| fixture | neuron | PASS | 3.09789918996868e-05 |
| fixture | robertson | UNSUPPORTED | None |
| fixture | steadystate | PASS | 2.0937196328363932e-05 |

Re-run: `bench sens-conformance prepare && bench sens-conformance run && bench sens-conformance publish`.
