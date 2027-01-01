## settings-sens-net: BNGsim's sensitivity corrector against its default on BNG .net networks

585 of 585 models have a correctness result: BAD_TEST 4, DIFF 5, NOT_APPLICABLE 4, PASS 563, UNSUPPORTED 9.
Timed: 568.

### sensitivity_corrector

BNGsim's default against simultaneous: timed on 563 models; it is the fastest on 220 and the fastest or within 10% of it on 559 (99%). On 5 more timed models no alternative was timed in a configuration of its own; they are left out.
- `simultaneous`: timed on 563; time over the default's, geometric mean 1.01 (95% CI 1-1.02); **changed the answer on 5**; failed on 9.

Where the default is not within 10% of the fastest:

| model | species | fastest | its time over the default's |
|---|---:|---|---:|
| rulehub.examples.ml.mlsvm.ml_svm | 3 | simultaneous | 0.844 |
| bngl_models.my_models.ode.toy-jim_1 | 25 | simultaneous | 0.895 |
| bngl_models.my_models.ode.egfr_net_6 | 356 | simultaneous | 0.898 |
| bngl_models.my_models.ode.before_bunching | 593 | simultaneous | 0.9 |

Structure not shown on 9 of 585 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

