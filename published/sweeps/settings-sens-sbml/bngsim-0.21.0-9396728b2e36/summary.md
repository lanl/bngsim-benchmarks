## settings-sens-sbml: BNGsim's sensitivity corrector against its default on BioModels SBML

992 of 992 models have a correctness result: BAD_TEST 26, DIFF 9, EXCEPTION 8, NOT_APPLICABLE 12, PASS 880, TIMEOUT 7, UNSUPPORTED 50.
Timed: 888.

### sensitivity_corrector

BNGsim's default against simultaneous: timed on 879 models; it is the fastest on 431 and the fastest or within 10% of it on 871 (99%). On 9 more timed models no alternative was timed in a configuration of its own; they are left out.
- `simultaneous`: timed on 879; time over the default's, geometric mean 1.01 (95% CI 1-1.01); **changed the answer on 9**; failed on 65.

Where the default is not within 10% of the fastest:

| model | species | fastest | its time over the default's |
|---|---:|---|---:|
| biomd0000000661 | 7 | simultaneous | 0.774 |
| biomd0000000386 | 6 | simultaneous | 0.795 |
| biomd0000000564 | 19 | simultaneous | 0.849 |
| biomd0000000059 | 6 | simultaneous | 0.868 |
| biomd0000000172 | 25 | simultaneous | 0.878 |
| biomd0000000003 | 3 | simultaneous | 0.903 |
| biomd0000000886 | 5 | simultaneous | 0.905 |
| biomd0000000295 | 5 | simultaneous | 0.908 |

Structure not shown on 28 of 992 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

