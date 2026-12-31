## settings-sens-sbml: BNGsim's sensitivity corrector against its default on BioModels SBML

992 of 992 models have a correctness result: BAD_TEST 26, DIFF 6, EXCEPTION 5, NOT_APPLICABLE 12, PASS 900, REFERENCE_FAILED 1, TIMEOUT 6, UNSUPPORTED 36.
Timed: 901.

### sensitivity_corrector

BNGsim's default against simultaneous: timed on 896 models; it is the fastest on 355 and the fastest or within 10% of it on 885 (99%). On 5 more timed models no alternative was timed in a configuration of its own; they are left out.
- `simultaneous`: timed on 896; time over the default's, geometric mean 1 (95% CI 0.999-1.01); **changed the answer on 6**; failed on 45.

Where the default is not within 10% of the fastest:

| model | species | fastest | its time over the default's |
|---|---:|---|---:|
| biomd0000000661 | 7 | simultaneous | 0.785 |
| biomd0000000387 | 7 | simultaneous | 0.859 |
| biomd0000000304 | 5 | simultaneous | 0.859 |
| biomd0000000432 | 11 | simultaneous | 0.864 |
| biomd0000000457 | 166 | simultaneous | 0.873 |
| biomd0000000433 | 11 | simultaneous | 0.879 |
| biomd0000000886 | 5 | simultaneous | 0.887 |
| biomd0000000383 | 6 | simultaneous | 0.891 |
| biomd0000000525 | 18 | simultaneous | 0.899 |
| biomd0000000863 | 6 | simultaneous | 0.905 |
| biomd0000000378 | 6 | simultaneous | 0.909 |

Structure not shown on 28 of 992 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

