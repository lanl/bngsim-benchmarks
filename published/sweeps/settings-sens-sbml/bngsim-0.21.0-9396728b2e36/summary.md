## settings-sens-sbml: BNGsim's sensitivity corrector against its default on BioModels SBML

992 of 992 models have a correctness result: BAD_TEST 26, DIFF 5, EXCEPTION 7, NOT_APPLICABLE 12, PASS 883, TIMEOUT 9, UNSUPPORTED 50.
Timed: 887.

### sensitivity_corrector

BNGsim's default against simultaneous: timed on 882 models; it is the fastest on 436 and the fastest or within 10% of it on 875 (99%). On 5 more timed models no alternative was timed in a configuration of its own; they are left out.
- `simultaneous`: timed on 882; time over the default's, geometric mean 1.01 (95% CI 1-1.01); **changed the answer on 5**; failed on 64.

Where the default is not within 10% of the fastest:

| model | species | fastest | its time over the default's |
|---|---:|---|---:|
| biomd0000000661 | 7 | simultaneous | 0.785 |
| biomd0000000386 | 6 | simultaneous | 0.793 |
| biomd0000000564 | 19 | simultaneous | 0.841 |
| biomd0000000457 | 166 | simultaneous | 0.862 |
| biomd0000000059 | 6 | simultaneous | 0.87 |
| biomd0000000174 | 4 | simultaneous | 0.874 |
| biomd0000000886 | 5 | simultaneous | 0.905 |

Structure not shown on 28 of 992 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

