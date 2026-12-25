## settings-sens-net: BNGsim's sensitivity corrector against its default on BNG .net networks

585 of 585 models have a correctness result: BAD_TEST 13, DIFF 4, EXCEPTION 1, NOT_APPLICABLE 4, PASS 543, TIMEOUT 1, UNSUPPORTED 19.
Timed: 547.

### sensitivity_corrector

BNGsim's default against simultaneous: timed on 543 models; it is the fastest on 232 and the fastest or within 10% of it on 538 (99%). On 4 more timed models no alternative was timed in a configuration of its own; they are left out.
- `simultaneous`: timed on 543; time over the default's, geometric mean 1.01 (95% CI 1-1.02); **changed the answer on 4**; failed on 21.

Where the default is not within 10% of the fastest:

| model | species | fastest | its time over the default's |
|---|---:|---|---:|
| rulehub.examples.ml.mlsvm.ml_svm | 3 | simultaneous | 0.752 |
| rulehub.examples.ml.mlkmeans.ml_kmeans | 4 | simultaneous | 0.877 |
| bngl_models.my_models.ode.egfr_net_6 | 356 | simultaneous | 0.893 |
| bngl_models.my_models.ode.before_bunching | 593 | simultaneous | 0.905 |
| bngl_models.my_models.ode.toy-jim | 25 | simultaneous | 0.908 |

Structure not shown on 18 of 585 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

