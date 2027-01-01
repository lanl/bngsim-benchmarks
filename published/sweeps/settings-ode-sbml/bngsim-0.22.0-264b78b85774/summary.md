## settings-ode-sbml: BNGsim's ODE settings against its defaults on BioModels SBML

992 of 992 models have a correctness result: BAD_TEST 26, DIFF 4, PASS 955, UNSUPPORTED 7.
Timed: 959.

### backend

BNGsim's default against exprtk, cc, mir: timed on 959 models; it is the fastest on 923 and the fastest or within 10% of it on 954 (99%).
- `exprtk`: timed on 958; time over the default's, geometric mean 1.49 (95% CI 1.46-1.51); **changed the answer on 1**; failed on 7.
- `cc`: timed on 0 where it is not the default's configuration; ran as the default on 959 (left out); failed on 7.
- `mir`: timed on 959; time over the default's, geometric mean 1.05 (95% CI 1.05-1.05); failed on 7.

Where the default is not within 10% of the fastest:

| model | species | fastest | its time over the default's |
|---|---:|---|---:|
| biomd0000000769 | 5 | mir | 0.83 |
| biomd0000000580 | 39 | mir | 0.864 |
| biomd0000000307 | 5 | mir | 0.875 |
| biomd0000000479 | 28 | mir | 0.899 |
| biomd0000000630 | 6 | mir | 0.907 |

### linear_solver

BNGsim's default against dense, lapack_dense, klu: timed on 955 models; it is the fastest on 685 and the fastest or within 10% of it on 892 (93%). On 4 more timed models no alternative was timed in a configuration of its own; they are left out.
- `dense`: timed on 315 where it is not the default's configuration; time over the default's, geometric mean 1.42 (95% CI 1.37-1.47); ran as the default on 644 (left out); failed on 7.
- `lapack_dense`: timed on 0; not available in this bngsim build.
- `klu`: timed on 640 where it is not the default's configuration; time over the default's, geometric mean 1 (95% CI 0.991-1.01); ran as the default on 315 (left out); **changed the answer on 4**; failed on 7.

Where the default is not within 10% of the fastest:

| model | species | fastest | its time over the default's |
|---|---:|---|---:|
| biomd0000000583 | 23 | klu | 0.719 |
| biomd0000000873 | 42 | klu | 0.72 |
| biomd0000000466 | 34 | klu | 0.733 |
| biomd0000000479 | 28 | klu | 0.751 |
| biomd0000000439 | 20 | klu | 0.767 |
| biomd0000000143 | 20 | klu | 0.77 |
| biomd0000001000 | 23 | klu | 0.771 |
| biomd0000001055 | 19 | klu | 0.774 |
| biomd0000000038 | 17 | klu | 0.777 |
| biomd0000001001 | 23 | klu | 0.786 |
| biomd0000000823 | 16 | klu | 0.811 |
| biomd0000000704 | 17 | klu | 0.819 |
| biomd0000000769 | 5 | klu | 0.824 |
| biomd0000000042 | 15 | klu | 0.826 |
| biomd0000000954 | 25 | klu | 0.827 |
| biomd0000001003 | 23 | klu | 0.829 |
| biomd0000000751 | 2 | klu | 0.829 |
| biomd0000000091 | 16 | klu | 0.832 |
| biomd0000000307 | 5 | klu | 0.833 |
| biomd0000000315 | 20 | klu | 0.837 |
| biomd0000000786 | 16 | klu | 0.841 |
| biomd0000000475 | 23 | klu | 0.845 |
| biomd0000000736 | 12 | klu | 0.847 |
| biomd0000001002 | 23 | klu | 0.848 |
| biomd0000000859 | 13 | klu | 0.848 |
| biomd0000000011 | 22 | klu | 0.85 |
| biomd0000000163 | 16 | klu | 0.853 |
| biomd0000000030 | 18 | klu | 0.858 |
| biomd0000000734 | 23 | klu | 0.859 |
| biomd0000000028 | 16 | klu | 0.867 |
| biomd0000000545 | 14 | klu | 0.868 |
| biomd0000000446 | 27 | klu | 0.869 |
| biomd0000000735 | 23 | klu | 0.872 |
| biomd0000000365 | 30 | klu | 0.872 |
| biomd0000000630 | 6 | klu | 0.872 |
| biomd0000000389 | 22 | klu | 0.873 |
| biomd0000000794 | 17 | klu | 0.874 |
| biomd0000000364 | 14 | klu | 0.875 |
| biomd0000000934 | 16 | klu | 0.876 |
| biomd0000000857 | 10 | klu | 0.878 |
| biomd0000000952 | 15 | klu | 0.878 |
| biomd0000000660 | 20 | klu | 0.879 |
| biomd0000000676 | 15 | klu | 0.88 |
| biomd0000000646 | 18 | klu | 0.88 |
| biomd0000000739 | 24 | klu | 0.881 |
| biomd0000000810 | 14 | klu | 0.883 |
| biomd0000000265 | 23 | klu | 0.888 |
| biomd0000001077 | 15 | klu | 0.893 |
| biomd0000000147 | 24 | klu | 0.893 |
| biomd0000000625 | 19 | klu | 0.893 |
| biomd0000000200 | 22 | klu | 0.894 |
| biomd0000000404 | 29 | klu | 0.9 |
| biomd0000000861 | 26 | klu | 0.9 |
| biomd0000000358 | 12 | klu | 0.901 |
| biomd0000000738 | 12 | klu | 0.902 |
| biomd0000000336 | 18 | klu | 0.902 |
| biomd0000000647 | 11 | klu | 0.905 |
| biomd0000000164 | 26 | klu | 0.906 |
| biomd0000000110 | 15 | klu | 0.906 |
| biomd0000000755 | 9 | klu | 0.906 |
| biomd0000000010 | 8 | klu | 0.908 |
| biomd0000000443 | 19 | klu | 0.908 |
| biomd0000000600 | 18 | klu | 0.908 |

### jacobian

BNGsim's default against fd: timed on 941 models; it is the fastest on 770 and the fastest or within 10% of it on 934 (99%). On 18 more timed models no alternative was timed in a configuration of its own; they are left out.
- `fd`: timed on 941 where it is not the default's configuration; time over the default's, geometric mean 1.12 (95% CI 1.1-1.13); ran as the default on 14 (left out); **changed the answer on 4**; failed on 7.

Where the default is not within 10% of the fastest:

| model | species | fastest | its time over the default's |
|---|---:|---|---:|
| biomd0000000307 | 5 | fd | 0.806 |
| biomd0000000751 | 2 | fd | 0.813 |
| biomd0000000769 | 5 | fd | 0.837 |
| biomd0000000895 | 9 | fd | 0.851 |
| biomd0000000031 | 6 | fd | 0.87 |
| biomd0000000630 | 6 | fd | 0.872 |
| biomd0000000479 | 28 | fd | 0.908 |

### klu_ordering

BNGsim's default against klu_amd, klu_colamd: timed on 955 models; it is the fastest on 454 and the fastest or within 10% of it on 881 (92%). On 4 more timed models no alternative was timed in a configuration of its own; they are left out.
- `klu_amd`: timed on 955; time over the default's, geometric mean 0.997 (95% CI 0.992-1); **changed the answer on 4**; failed on 7.
- `klu_colamd`: timed on 955; time over the default's, geometric mean 1.02 (95% CI 1.01-1.02); **changed the answer on 4**; failed on 7.

Where the default is not within 10% of the fastest:

| model | species | fastest | its time over the default's |
|---|---:|---|---:|
| biomd0000000143 | 20 | klu_colamd | 0.7 |
| biomd0000000873 | 42 | klu_amd | 0.706 |
| biomd0000000583 | 23 | klu_amd | 0.72 |
| biomd0000000466 | 34 | klu_amd | 0.747 |
| biomd0000000479 | 28 | klu_amd | 0.75 |
| biomd0000001000 | 23 | klu_amd | 0.764 |
| biomd0000000439 | 20 | klu_colamd | 0.765 |
| biomd0000000038 | 17 | klu_colamd | 0.775 |
| biomd0000001001 | 23 | klu_amd | 0.776 |
| biomd0000000457 | 166 | klu_colamd | 0.778 |
| biomd0000001055 | 19 | klu_colamd | 0.784 |
| biomd0000000448 | 27 | klu_colamd | 0.803 |
| biomd0000000895 | 9 | klu_amd | 0.806 |
| biomd0000000307 | 5 | klu_colamd | 0.81 |
| biomd0000000704 | 17 | klu_amd | 0.817 |
| biomd0000001002 | 23 | klu_colamd | 0.817 |
| biomd0000001003 | 23 | klu_amd | 0.818 |
| biomd0000000954 | 25 | klu_amd | 0.82 |
| biomd0000000823 | 16 | klu_amd | 0.823 |
| biomd0000000042 | 15 | klu_amd | 0.826 |
| biomd0000000769 | 5 | klu_amd | 0.828 |
| biomd0000000580 | 39 | klu_colamd | 0.828 |
| biomd0000000091 | 16 | klu_amd | 0.828 |
| biomd0000000475 | 23 | klu_colamd | 0.83 |
| biomd0000000859 | 13 | klu_amd | 0.838 |
| biomd0000000786 | 16 | klu_amd | 0.84 |
| biomd0000000315 | 20 | klu_amd | 0.842 |
| biomd0000001006 | 10 | klu_amd | 0.847 |
| biomd0000000736 | 12 | klu_amd | 0.849 |
| biomd0000000751 | 2 | klu_amd | 0.85 |
| biomd0000000734 | 23 | klu_amd | 0.851 |
| biomd0000000163 | 16 | klu_amd | 0.855 |
| biomd0000000646 | 18 | klu_amd | 0.857 |
| biomd0000000826 | 13 | klu_colamd | 0.859 |
| biomd0000000625 | 19 | klu_colamd | 0.86 |
| biomd0000000030 | 18 | klu_amd | 0.862 |
| biomd0000000794 | 17 | klu_amd | 0.863 |
| biomd0000000086 | 17 | klu_colamd | 0.863 |
| biomd0000000265 | 23 | klu_amd | 0.863 |
| biomd0000000934 | 16 | klu_amd | 0.863 |
| biomd0000000389 | 22 | klu_amd | 0.868 |
| biomd0000000364 | 14 | klu_amd | 0.868 |
| biomd0000000545 | 14 | klu_colamd | 0.869 |
| biomd0000000630 | 6 | klu_colamd | 0.869 |
| biomd0000000028 | 16 | klu_amd | 0.872 |
| biomd0000000660 | 20 | klu_amd | 0.874 |
| biomd0000000031 | 6 | klu_amd | 0.876 |
| biomd0000000739 | 24 | klu_amd | 0.877 |
| biomd0000000446 | 27 | klu_amd | 0.877 |
| biomd0000000200 | 22 | klu_amd | 0.878 |
| biomd0000000857 | 10 | klu_amd | 0.879 |
| biomd0000000011 | 22 | klu_amd | 0.879 |
| biomd0000000952 | 15 | klu_amd | 0.88 |
| biomd0000000146 | 36 | klu_colamd | 0.881 |
| biomd0000000676 | 15 | klu_amd | 0.881 |
| biomd0000000358 | 12 | klu_amd | 0.882 |
| biomd0000000861 | 26 | klu_amd | 0.884 |
| biomd0000000735 | 23 | klu_colamd | 0.884 |
| biomd0000001077 | 15 | klu_colamd | 0.888 |
| biomd0000000365 | 30 | klu_colamd | 0.894 |
| biomd0000000600 | 18 | klu_amd | 0.895 |
| biomd0000000147 | 24 | klu_amd | 0.896 |
| biomd0000000788 | 8 | klu_colamd | 0.896 |
| biomd0000000336 | 18 | klu_colamd | 0.897 |
| biomd0000000862 | 9 | klu_colamd | 0.902 |
| biomd0000000755 | 9 | klu_colamd | 0.903 |
| biomd0000000164 | 26 | klu_amd | 0.904 |
| biomd0000000072 | 7 | klu_colamd | 0.905 |
| biomd0000000010 | 8 | klu_amd | 0.905 |
| biomd0000000411 | 10 | klu_colamd | 0.905 |
| biomd0000000651 | 29 | klu_colamd | 0.906 |
| biomd0000000738 | 12 | klu_colamd | 0.907 |
| biomd0000000404 | 29 | klu_amd | 0.908 |
| biomd0000000810 | 14 | klu_colamd | 0.909 |

Structure not shown on 28 of 992 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

