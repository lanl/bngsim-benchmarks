## settings-ode-sbml: BNGsim's ODE settings against its defaults on BioModels SBML

992 of 992 models have a correctness result: BAD_TEST 26, DIFF 5, PASS 954, UNSUPPORTED 7.
Timed: 959.

### backend

BNGsim's default against exprtk, cc, mir: timed on 959 models; it is the fastest on 903 and the fastest or within 10% of it on 958 (100%).
- `exprtk`: timed on 958; time over the default's, geometric mean 1.54 (95% CI 1.52-1.57); **changed the answer on 1**; failed on 7.
- `cc`: timed on 0 where it is not the default's configuration; ran as the default on 959 (left out); failed on 7.
- `mir`: timed on 959; time over the default's, geometric mean 1.05 (95% CI 1.05-1.06); failed on 7.

Where the default is not within 10% of the fastest:

| model | species | fastest | its time over the default's |
|---|---:|---|---:|
| biomd0000000346 | 2 | exprtk | 0.871 |

### linear_solver

BNGsim's default against dense, lapack_dense, klu: timed on 955 models; it is the fastest on 674 and the fastest or within 10% of it on 880 (92%). On 4 more timed models no alternative was timed in a configuration of its own; they are left out.
- `dense`: timed on 315 where it is not the default's configuration; time over the default's, geometric mean 1.39 (95% CI 1.35-1.44); ran as the default on 644 (left out); failed on 7.
- `lapack_dense`: timed on 0; not available in this bngsim build.
- `klu`: timed on 640 where it is not the default's configuration; time over the default's, geometric mean 0.998 (95% CI 0.988-1.01); ran as the default on 315 (left out); **changed the answer on 4**; failed on 7.

Where the default is not within 10% of the fastest:

| model | species | fastest | its time over the default's |
|---|---:|---|---:|
| biomd0000000711 | 11 | klu | 0.472 |
| biomd0000000583 | 23 | klu | 0.703 |
| biomd0000000873 | 42 | klu | 0.722 |
| biomd0000000183 | 67 | klu | 0.736 |
| biomd0000000466 | 34 | klu | 0.747 |
| biomd0000000143 | 20 | klu | 0.757 |
| biomd0000000475 | 23 | klu | 0.76 |
| biomd0000001000 | 23 | klu | 0.763 |
| biomd0000001001 | 23 | klu | 0.765 |
| biomd0000000954 | 25 | klu | 0.774 |
| biomd0000000861 | 26 | klu | 0.777 |
| biomd0000000704 | 17 | klu | 0.787 |
| biomd0000001002 | 23 | klu | 0.791 |
| biomd0000000823 | 16 | klu | 0.798 |
| biomd0000000934 | 16 | klu | 0.819 |
| biomd0000000038 | 17 | klu | 0.82 |
| biomd0000000315 | 20 | klu | 0.822 |
| biomd0000000347 | 26 | klu | 0.826 |
| biomd0000000091 | 16 | klu | 0.827 |
| biomd0000000265 | 23 | klu | 0.83 |
| biomd0000000030 | 18 | klu | 0.835 |
| biomd0000001003 | 23 | klu | 0.836 |
| biomd0000000042 | 15 | klu | 0.838 |
| biomd0000000365 | 30 | klu | 0.838 |
| biomd0000000389 | 22 | klu | 0.841 |
| biomd0000000479 | 28 | klu | 0.843 |
| biomd0000000545 | 14 | klu | 0.845 |
| biomd0000000358 | 12 | klu | 0.849 |
| biomd0000000739 | 24 | klu | 0.854 |
| biomd0000000446 | 27 | klu | 0.854 |
| biomd0000000625 | 19 | klu | 0.858 |
| biomd0000000028 | 16 | klu | 0.858 |
| biomd0000000147 | 24 | klu | 0.862 |
| biomd0000000048 | 23 | klu | 0.863 |
| biomd0000000443 | 19 | klu | 0.867 |
| biomd0000000439 | 20 | klu | 0.87 |
| biomd0000000857 | 10 | klu | 0.871 |
| biomd0000001077 | 15 | klu | 0.872 |
| biomd0000000676 | 15 | klu | 0.873 |
| biomd0000000600 | 18 | klu | 0.874 |
| biomd0000000826 | 13 | klu | 0.879 |
| biomd0000000899 | 12 | klu | 0.88 |
| biomd0000001055 | 19 | klu | 0.881 |
| biomd0000000411 | 10 | klu | 0.882 |
| biomd0000000011 | 22 | klu | 0.882 |
| biomd0000000646 | 18 | klu | 0.887 |
| biomd0000000458 | 7 | klu | 0.888 |
| biomd0000000336 | 18 | klu | 0.889 |
| biomd0000000952 | 15 | klu | 0.89 |
| biomd0000000297 | 19 | klu | 0.89 |
| biomd0000001017 | 13 | klu | 0.891 |
| biomd0000000596 | 15 | klu | 0.891 |
| biomd0000000734 | 23 | klu | 0.892 |
| biomd0000000810 | 14 | klu | 0.893 |
| biomd0000000786 | 16 | klu | 0.894 |
| biomd0000000206 | 9 | klu | 0.895 |
| biomd0000000013 | 27 | klu | 0.895 |
| biomd0000000794 | 17 | klu | 0.895 |
| biomd0000000364 | 14 | klu | 0.896 |
| biomd0000000736 | 12 | klu | 0.896 |
| biomd0000000467 | 20 | klu | 0.896 |
| biomd0000000002 | 13 | klu | 0.897 |
| biomd0000000035 | 10 | klu | 0.897 |
| biomd0000000444 | 18 | klu | 0.9 |
| biomd0000000738 | 12 | klu | 0.901 |
| biomd0000000110 | 15 | klu | 0.901 |
| biomd0000000755 | 9 | klu | 0.902 |
| biomd0000000089 | 16 | klu | 0.903 |
| biomd0000000046 | 16 | klu | 0.903 |
| biomd0000000843 | 10 | klu | 0.903 |
| biomd0000000788 | 8 | klu | 0.903 |
| biomd0000000859 | 13 | klu | 0.905 |
| biomd0000000735 | 23 | klu | 0.907 |
| biomd0000000232 | 14 | klu | 0.907 |
| biomd0000000022 | 13 | klu | 0.908 |

### jacobian

BNGsim's default against fd: timed on 941 models; it is the fastest on 749 and the fastest or within 10% of it on 939 (100%). On 18 more timed models no alternative was timed in a configuration of its own; they are left out.
- `fd`: timed on 941 where it is not the default's configuration; time over the default's, geometric mean 1.11 (95% CI 1.09-1.12); ran as the default on 13 (left out); **changed the answer on 5**; failed on 7.

Where the default is not within 10% of the fastest:

| model | species | fastest | its time over the default's |
|---|---:|---|---:|
| biomd0000000711 | 11 | fd | 0.518 |
| biomd0000000458 | 7 | fd | 0.904 |

### klu_ordering

klu_amd, klu_colamd: not available in this bngsim build, so no comparison (the variants are recorded as unavailable).

Structure not shown on 28 of 992 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

