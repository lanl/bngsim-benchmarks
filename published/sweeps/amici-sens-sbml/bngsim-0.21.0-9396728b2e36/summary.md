## amici-sens-sbml: BNGsim vs AMICI: full forward sensitivities on BioModels SBML

992 of 992 models have a correctness result: BAD_TEST 34, DIFF 18, EXCEPTION 1, PASS 799, REFERENCE_FAILED 78, TIMEOUT 9, UNSUPPORTED 53.
DIFF attributions by the sweep's checks: attributed: amici 5, attributed: bngsim 2, unattributed 11.
amici refuted by other engines (REFERENCE_FAILED): 10.
Timed where both agreed: 790 models.
- other/bngsim warm solve, geometric mean 1.45 (95% CI 1.39-1.52; 790 models)
- other/bngsim pre-simulation, geometric mean 9.88 (95% CI 9.51-10.3; 790 models)
- other_ode/bngsim_ode warm solve, geometric mean 2.23 (95% CI 2.16-2.3; 789 models)

| model | species | finding | bngsim pre-sim s | bngsim solve s | other pre-sim s | other solve s | bngsim_ode pre-sim s | bngsim_ode solve s | timing |
|---|---:|---|---:|---:|---:|---:|---:|---:|---|
| biomd0000000001 | 12 | PASS | 1.751 | 0.03798 | 24.54 | 0.1116 | 0.3561 | 0.002295 | PASS |
| biomd0000000002 | 13 | PASS | 0.6063 | 0.04269 | 19.79 | 0.07518 | 0.3519 | 0.001512 | PASS |
| biomd0000000003 | 3 | PASS | 1.688 | 0.01249 | 21.08 | 0.02435 | 0.2869 | 0.001075 | PASS |
| biomd0000000004 | 5 | PASS | 1.963 | 0.01342 | 22.68 | 0.02836 | 0.3422 | 0.001156 | PASS |
| biomd0000000005 | 9 | PASS | 1.464 | 0.03149 | 25.34 | 0.06465 | 0.2871 | 0.003111 | PASS |
| biomd0000000006 | 4 | PASS | 1.232 | 0.003312 | 27.46 | 0.01452 | 0.2204 | 0.0008319 | PASS |
| biomd0000000007 | 22 | UNSUPPORTED (amici, bngsim: SBMLException: Events with execution delays are currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000008 | 5 | PASS | 1.977 | 0.017 | 22.5 | 0.03421 | 0.3552 | 0.001027 | PASS |
| biomd0000000009 | 26 | PASS | 1.702 | 0.05905 | 23.5 | 0.08536 | 0.413 | 0.001849 | PASS |
| biomd0000000010 | 8 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000011 | 22 | PASS | 2.315 | 0.04159 | 21.48 | 0.07812 | 0.4112 | 0.001493 | PASS |
| biomd0000000012 | 6 | PASS | 2.432 | 0.01743 | 21.03 | 0.02469 | 0.2184 | 0.001256 | PASS |
| biomd0000000013 | 27 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000014 | 86 | PASS | 10.97 | 2.15 | 25 | 2.506 | 2.134 | 0.005564 | PASS |
| biomd0000000015 | 18 | PASS | 5.758 | 1.803 | 28.08 | 0.3938 | 0.6186 | 0.004886 | PASS |
| biomd0000000016 | 7 | PASS | 2.159 | 0.02367 | 24.97 | 0.0336 | 0.3149 | 0.001227 | PASS |
| biomd0000000017 | 19 | PASS | 5.834 | 0.411 | 29.35 | 0.2929 | 0.5817 | 0.003212 | PASS |
| biomd0000000018 | 33 | PASS | 5.34 | 0.5311 | 32.81 | 0.4841 | 0.7182 | 0.002536 | PASS |
| biomd0000000019 | 100 | PASS | 9.23 | 2.873 | 34.19 | 5.459 | 1.638 | 0.02264 | PASS |
| biomd0000000020 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000021 | 10 | PASS | 2.848 | 0.1016 | 19.75 | 0.09701 | 0.2995 | 0.002115 | PASS |
| biomd0000000022 | 13 | PASS | 3.569 | 0.2475 | 23.83 | 0.1406 | 0.3486 | 0.002298 | PASS |
| biomd0000000023 | 13 | PASS | 3.913 | 0.09551 | 32 | 0.1083 | 0.3999 | 0.001657 | PASS |
| biomd0000000026 | 11 | PASS | 1.631 | 0.0175 | 20.1 | 0.03952 | 0.3003 | 0.001241 | PASS |
| biomd0000000027 | 5 | PASS | 1.918 | 0.01176 | 26.55 | 0.02639 | 0.3289 | 0.001207 | PASS |
| biomd0000000028 | 16 | PASS | 0.5536 | 0.04653 | 19.69 | 0.08216 | 0.331 | 0.001718 | PASS |
| biomd0000000029 | 6 | PASS | 2.793 | 0.01705 | 27.57 | 0.0271 | 0.2805 | 0.0008535 | PASS |
| biomd0000000030 | 18 | PASS | 0.6234 | 0.05776 | 20.89 | 0.106 | 0.3799 | 0.001944 | PASS |
| biomd0000000031 | 6 | PASS | 1.844 | 0.0078 | 25.78 | 0.01728 | 0.3189 | 0.0008503 | PASS |
| biomd0000000032 | 37 | PASS | 2.119 | 0.5348 | 26.3 | 0.8802 | 0.3853 | 0.007549 | PASS |
| biomd0000000033 | 32 | PASS | 2.807 | 0.2829 | 25.31 | 0.5032 | 0.3357 | 0.004409 | PASS |
| biomd0000000035 | 10 | PASS | 1.526 | 0.05261 | 25.13 | 0.09862 | 0.2946 | 0.002646 | PASS |
| biomd0000000036 | 3 | PASS | 1.989 | 0.01833 | 25.91 | 0.02566 | 0.3392 | 0.001343 | PASS |
| biomd0000000037 | 12 | PASS | 1.788 | 0.01484 | 25.92 | 0.0393 | 0.3608 | 0.001269 | PASS |
| biomd0000000038 | 17 | PASS | 1.705 | 0.0455 | 27.09 | 0.06332 | 0.3742 | 0.002196 | PASS |
| biomd0000000039 | 5 | PASS | 1.771 | 0.03282 | 19.52 | 0.0748 | 0.3128 | 0.001742 | PASS |
| biomd0000000040 | 5 | REFERENCE_FAILED (amici: SBMLException: StoichiometryMath is currently not supported for species references.) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000041 | 10 | PASS | 3.26 | 0.06415 | 22.2 | 0.0863 | 0.301 | 0.002031 | PASS |
| biomd0000000042 | 15 | PASS | 2.294 | 1.009 | 19.69 | 1.19 | 0.4855 | 0.01579 | PASS |
| biomd0000000043 | 5 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000044 | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000045 | 4 | PASS | 1.653 | 0.01422 | 19.3 | 0.03304 | 0.3046 | 0.001196 | PASS |
| biomd0000000046 | 16 | PASS | 1.624 | 0.01492 | 26.65 | 0.03675 | 0.3765 | 0.0009908 | PASS |
| biomd0000000047 | 2 | PASS | 1.787 | 0.01288 | 25.46 | 0.02485 | 0.3196 | 0.001089 | PASS |
| biomd0000000048 | 23 | PASS | 2.226 | 0.1209 | 22.22 | 0.1964 | 0.4705 | 0.002528 | PASS |
| biomd0000000049 | 99 | PASS | 5.272 | 2.468 | 28.44 | 2.581 | 1.535 | 0.004895 | PASS |
| biomd0000000050 | 14 | PASS | 1.575 | 0.01309 | 20.1 | 0.03357 | 0.2689 | 0.0009869 | PASS |
| biomd0000000051 | 18 | PASS | 9.332 | 3.469 | 28.88 | 0.7359 | 1.016 | 0.006313 | PASS |
| biomd0000000052 | 11 | PASS | 1.429 | 0.008094 | 19.54 | 0.02286 | 0.2478 | 0.0009189 | PASS |
| biomd0000000053 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000054 | 3 | PASS | 2.37 | 0.01841 | 22.23 | 0.01844 | 0.3795 | 0.001213 | PASS |
| biomd0000000055 | 13 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000056 | 54 | PASS | 14.29 | 1.975 | 29.93 | 1.081 | 1.653 | 0.009738 | PASS |
| biomd0000000057 | 6 | PASS | 2.019 | 0.02769 | 22.56 | 0.05366 | 0.3031 | 0.001358 | PASS |
| biomd0000000058 | 4 | PASS | 2.655 | 0.03684 | 22.56 | 0.08447 | 0.2538 | 0.001367 | PASS |
| biomd0000000059 | 6 | PASS | 10.08 | 0.2088 | 26.61 | 0.1184 | 0.9217 | 0.001912 | PASS |
| biomd0000000060 | 4 | PASS | 1.711 | 0.01273 | 19.54 | 0.02101 | 0.276 | 0.001288 | PASS |
| biomd0000000061 | 25 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000062 | 4 | PASS | 2.198 | 0.01919 | 22.25 | 0.03056 | 0.3031 | 0.001515 | PASS |
| biomd0000000063 | 9 | PASS | 11.26 | 0.9086 | 52.86 | 0.1572 | 0.9747 | 0.003432 | PASS |
| biomd0000000064 | 26 | PASS | 12.12 | 1.226 | 34.51 | 0.8939 | 1.608 | 0.006728 | PASS |
| biomd0000000065 | 9 | PASS | 2.428 | 0.03437 | 26.37 | 0.05008 | 0.4089 | 0.001326 | PASS |
| biomd0000000066 | 11 | PASS | 5.15 | 0.2685 | 25.63 | 0.1217 | 0.8217 | 0.001812 | PASS |
| biomd0000000067 | 8 | PASS | 2.502 | 0.04506 | 27.1 | 0.05977 | 0.3245 | 0.001754 | PASS |
| biomd0000000068 | 9 | PASS | 2.062 | 0.007972 | 25.85 | 0.01303 | 0.2783 | 0.000887 | PASS |
| biomd0000000069 | 10 | PASS | 1.82 | 0.01388 | 22.78 | 0.03125 | 0.3135 | 0.0009697 | PASS |
| biomd0000000070 | 45 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000071 | 27 | PASS | 14.38 | 0.711 | 31.35 | 0.397 | 2.607 | 0.003025 | PASS |
| biomd0000000072 | 7 | PASS | 0.3744 | 0.01505 | 20.09 | 0.03811 | 0.3013 | 0.002027 | PASS |
| biomd0000000073 | 16 | PASS | 4.289 | 0.3396 | 22.87 | 0.2292 | 0.41 | 0.002701 | PASS |
| biomd0000000074 | 19 | PASS | 4.526 | 0.3735 | 20.1 | 0.2743 | 0.4331 | 0.002424 | PASS |
| biomd0000000075 | 13 | DIFF: unattributed (no check decided) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000076 | 3 | PASS | 1.932 | 0.009421 | 25.61 | 0.02396 | 0.2741 | 0.0008761 | PASS |
| biomd0000000077 | 8 | REFERENCE_FAILED: amici refuted by copasi, roadrunner, fd_roadrunner |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000078 | 16 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000079 | 3 | PASS | 1.691 | 0.01409 | 20.17 | 0.02935 | 0.2384 | 0.001122 | PASS |
| biomd0000000080 | 10 | PASS | 0.4058 | 0.01053 | 19.55 | 0.01797 | 0.2999 | 0.001192 | PASS |
| biomd0000000081 | 23 | PASS | 3.213 | 0.1211 | 30.78 | 0.1767 | 0.3857 | 0.005331 | PASS |
| biomd0000000082 | 10 | PASS | 0.3781 | 0.006768 | 19.43 | 0.01988 | 0.2546 | 0.0008527 | PASS |
| biomd0000000083 | 19 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000084 | 8 | PASS | 2.105 | 0.01972 | 20.75 | 0.04046 | 0.3013 | 0.0012 | PASS |
| biomd0000000085 | 17 | PASS | 1.628 | 0.04292 | 19.56 | 0.07902 | 0.3966 | 0.001596 | PASS |
| biomd0000000086 | 17 | PASS | 1.995 | 0.06824 | 19.8 | 0.1244 | 0.4599 | 0.001808 | PASS |
| biomd0000000087 | 55 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'G2MRecoveryCompleted) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000088 | 105 | PASS | 5.809 | 3.278 | 33.52 | 4.222 | 1.274 | 0.01083 | PASS |
| biomd0000000089 | 16 | PASS | 4.572 | 0.561 | 22.31 | 0.2438 | 0.4213 | 0.003886 | PASS |
| biomd0000000090 | 26 | PASS | 2.929 | 0.1839 | 27.36 | 0.09124 | 0.3354 | 0.002507 | PASS |
| biomd0000000091 | 16 | PASS | 2.1 | 0.04843 | 25.45 | 0.1103 | 0.3631 | 0.002097 | PASS |
| biomd0000000092 | 4 | PASS | 0.3041 | 0.002256 | 19.68 | 0.00973 | 0.2569 | 0.0006891 | PASS |
| biomd0000000093 | 34 | PASS | 3.212 | 0.2125 | 26.45 | 0.3174 | 0.4869 | 0.002426 | PASS |
| biomd0000000094 | 34 | PASS | 3.203 | 0.2102 | 28.07 | 0.305 | 0.4826 | 0.002558 | PASS |
| biomd0000000095 | 19 | PASS | 4.409 | 0.8204 | 27.06 | 0.2902 | 0.4793 | 0.005014 | PASS |
| biomd0000000096 | 19 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_0000002' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000097 | 19 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_0000002' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000098 | 2 | PASS | 2.362 | 0.2341 | 19.55 | 0.1264 | 0.2846 | 0.003749 | PASS |
| biomd0000000099 | 7 | PASS | 0.4002 | 0.01687 | 19.76 | 0.02849 | 0.3142 | 0.0011 | PASS |
| biomd0000000100 | 5 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000101 | 6 | PASS | 1.674 | 0.00661 | 24.19 | 0.01545 | 0.3054 | 0.001524 | PASS |
| biomd0000000102 | 13 | PASS | 1.745 | 0.0405 | 20.49 | 0.0896 | 0.3846 | 0.00121 | PASS |
| biomd0000000103 | 17 | PASS | 2.457 | 0.06044 | 21.1 | 0.1317 | 0.3527 | 0.001538 | PASS |
| biomd0000000104 | 6 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000105 | 39 | PASS | 5.135 | 0.04508 | 29.43 | 0.08215 | 0.7465 | 0.001846 | PASS |
| biomd0000000106 | 25 | PASS | 3.854 | 0.2754 | 25.94 | 0.3608 | 0.4453 | 0.003827 | PASS |
| biomd0000000107 | 14 | PASS | 2.575 | 0.06143 | 22.15 | 0.07111 | 0.3147 | 0.001955 | PASS |
| biomd0000000108 | 9 | PASS | 1.685 | 0.01167 | 26.5 | 0.04132 | 0.3476 | 0.001131 | PASS |
| biomd0000000109 | 57 | PASS | 3.134 | 0.3153 | 27.71 | 0.427 | 0.7831 | 0.004978 | PASS |
| biomd0000000110 | 15 | PASS | 2.006 | 0.08765 | 27.05 | 0.1243 | 0.4181 | 0.002296 | PASS |
| biomd0000000111 | 10 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_0000001' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000112 | 10 | PASS | 1.808 | 0.01845 | 20.64 | 0.03999 | 0.304 | 0.001373 | PASS |
| biomd0000000113 | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000114 | 2 | PASS | 1.761 | 0.01231 | 22.07 | 0.01577 | 0.2697 | 0.001131 | PASS |
| biomd0000000115 | 2 | PASS | 1.862 | 0.02093 | 20.7 | 0.02394 | 0.2557 | 0.001362 | PASS |
| biomd0000000116 | 6 | PASS | 1.833 | 0.0172 | 21 | 0.03315 | 0.319 | 0.0007958 | PASS |
| biomd0000000117 | 2 | DIFF: unattributed (no check decided) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000118 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000119 | 1 | PASS | 3.636 | 0.1225 | 25.57 | 0.08966 | 0.3163 | 0.001699 | PASS |
| biomd0000000120 | 5 | PASS | 1.714 | 0.006697 | 24.18 | 0.01676 | 0.3996 | 0.001738 | PASS |
| biomd0000000121 | 6 | PASS | 1.846 | 0.01196 | 24.51 | 0.01239 | 0.3902 | 0.002217 | PASS |
| biomd0000000122 | 14 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_0000001' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000123 | 14 | PASS | 2.027 | 0.02704 | 22.43 | 0.05079 | 0.4062 | 0.001211 | PASS |
| biomd0000000124 | 2 | PASS | 2.769 | 0.04034 | 27.08 | 0.04778 | 0.3148 | 0.001976 | PASS |
| biomd0000000125 | 5 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000126 | 9 | PASS |  |  |  |  | 1.512 | 0.003355 | PASS |
| biomd0000000127 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000128 | 3 | PASS | 2.694 | 0.02806 | 27.88 | 0.05145 | 0.4683 | 0.00191 | PASS |
| biomd0000000129 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000130 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000131 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000132 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000133 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000134 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000135 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000136 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000137 | 21 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000138 | 1 | PASS | 2.328 | 0.01963 | 25.69 | 0.03292 | 0.4012 | 0.0009179 | PASS |
| biomd0000000139 | 24 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_0000001' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000140 | 24 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_0000001' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000141 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000142 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000143 | 20 | PASS | 1.995 | 0.07344 | 19.98 | 0.1196 | 0.4025 | 0.002631 | PASS |
| biomd0000000144 | 18 | PASS | 3.761 | 0.1688 | 29.4 | 0.1696 | 0.4684 | 0.004831 | PASS |
| biomd0000000145 | 7 | PASS | 2.822 | 0.07657 | 20.83 | 0.04908 | 0.2615 | 0.001657 | PASS |
| biomd0000000146 | 36 | PASS | 3.441 | 0.4098 | 26.73 | 0.5445 | 0.4932 | 0.004491 | PASS |
| biomd0000000147 | 24 | PASS | 2.12 | 0.1187 | 19.69 | 0.2318 | 0.5189 | 0.001807 | PASS |
| biomd0000000148 | 7 | PASS | 2.874 | 0.0222 | 38.5 | 0.02134 | 0.1985 | 0.003624 | PASS |
| biomd0000000149 | 28 | PASS | 3.003 | 0.1966 | 25.38 | 0.2889 | 0.3575 | 0.003307 | PASS |
| biomd0000000150 | 4 | PASS | 1.442 | 0.00334 | 21.09 | 0.01043 | 0.2452 | 0.0008819 | PASS |
| biomd0000000151 | 68 | PASS | 2.978 | 0.5537 | 29.11 | 0.6961 | 0.6651 | 0.002705 | PASS |
| biomd0000000152 | 64 | PASS | 2.791 | 0.6171 | 37.42 | 0.7627 | 0.6874 | 0.007474 | PASS |
| biomd0000000153 | 75 | PASS | 3.418 | 0.9061 | 36.92 | 1.09 | 0.9361 | 0.007864 | PASS |
| biomd0000000154 | 2 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "delay" of type "<class 'sbmlmath.cfunction.Delay'>" as part of a : "d) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000155 | 2 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "delay" of type "<class 'sbmlmath.cfunction.Delay'>" as part of a : "d) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000156 | 3 | PASS | 1.196 | 0.00583 | 20.79 | 0.01519 | 0.3002 | 0.0009843 | PASS |
| biomd0000000157 | 3 | PASS | 1.49 | 0.01188 | 20.33 | 0.02773 | 0.2355 | 0.001679 | PASS |
| biomd0000000158 | 3 | PASS | 1.577 | 0.02154 | 26.95 | 0.04318 | 0.2904 | 0.003805 | PASS |
| biomd0000000159 | 3 | PASS | 1.328 | 0.004234 | 20.13 | 0.01314 | 0.2979 | 0.0008039 | PASS |
| biomd0000000160 | 25 | PASS | 2.452 | 0.2269 | 24.98 | 0.2466 | 0.3043 | 0.002867 | PASS |
| biomd0000000161 | 46 | UNSUPPORTED (bngsim: SensitivityRefusedForParametersError: Forward sensitivity: at t=0.000181789 the state is held within a few ulp of the su) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000162 | 32 | PASS | 8.658 | 2.121 | 41.78 | 2.097 | 1.13 | 0.01048 | PASS |
| biomd0000000163 | 16 | PASS | 1.854 | 0.03127 | 19.13 | 0.05343 | 0.3968 | 0.00162 | PASS |
| biomd0000000164 | 26 | PASS | 3.662 | 0.1559 | 31.43 | 0.1807 | 0.4667 | 0.004417 | PASS |
| biomd0000000165 | 37 | PASS | 3.124 | 0.1897 | 32.32 | 0.2461 | 0.4489 | 0.004347 | PASS |
| biomd0000000166 | 3 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000167 | 9 | PASS | 1.879 | 0.01174 | 26.68 | 0.02614 | 0.3455 | 0.00154 | PASS |
| biomd0000000168 | 7 | PASS | 1.942 | 0.019 | 22.71 | 0.03645 | 0.352 | 0.001229 | PASS |
| biomd0000000169 | 11 | PASS | 2.392 | 0.04248 | 19.62 | 0.072 | 0.3734 | 0.001517 | PASS |
| biomd0000000170 | 7 | PASS | 2.148 | 0.0514 | 23.69 | 0.04477 | 0.3771 | 0.001342 | PASS |
| biomd0000000171 | 12 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000172 | 25 | PASS | 6.167 | 0.9223 | 35.35 | 0.9037 | 0.6344 | 0.004377 | PASS |
| biomd0000000173 | 26 | PASS | 2.259 | 0.01981 | 30.67 | 0.05476 | 0.5396 | 0.001985 | PASS |
| biomd0000000174 | 4 | PASS | 2.242 | 0.01968 | 19.83 | 0.02581 | 0.3461 | 0.001019 | PASS |
| biomd0000000175 | 120 | PASS | 10.49 | 4.279 | 25.12 | 5.039 | 3.06 | 0.01199 | PASS |
| biomd0000000176 | 25 | PASS | 6.689 | 0.552 | 33.76 | 0.5767 | 0.6568 | 0.002512 | PASS |
| biomd0000000177 | 28 | PASS | 6.722 | 0.7261 | 35.08 | 0.7566 | 0.727 | 0.004481 | PASS |
| biomd0000000178 | 6 | PASS | 1.346 | 0.003013 | 19.88 | 0.01131 | 0.2368 | 0.0007975 | PASS |
| biomd0000000179 | 7 | PASS | 2.43 | 0.03063 | 25.89 | 0.03121 | 0.3317 | 0.001922 | PASS |
| biomd0000000180 | 8 | PASS | 2.456 | 0.04408 | 24.38 | 0.03643 | 0.2416 | 0.002335 | PASS |
| biomd0000000181 | 6 | PASS | 3.174 | 0.06032 | 18.9 | 0.04815 | 0.2591 | 0.001216 | PASS |
| biomd0000000182 | 37 | PASS | 4.475 | 0.243 | 27.1 | 0.3185 | 0.6259 | 0.003355 | PASS |
| biomd0000000183 | 67 | PASS | 11.59 | 0.3576 | 33.94 | 0.3439 | 3.158 | 0.01456 | PASS |
| biomd0000000184 | 3 | PASS | 2.807 | 0.09184 | 21.28 | 0.0376 | 0.2351 | 0.00164 | PASS |
| biomd0000000185 | 8 | PASS | 2.735 | 0.04223 | 22.29 | 0.04499 | 0.4146 | 0.001708 | PASS |
| biomd0000000186 | 11 | PASS | 1.595 | 0.01599 | 22.97 | 0.02968 | 0.3177 | 0.001807 | PASS |
| biomd0000000187 | 11 | PASS | 1.727 | 0.01549 | 23.48 | 0.02911 | 0.3229 | 0.001815 | PASS |
| biomd0000000188 | 20 | PASS | 1.854 | 0.02162 | 27.31 | 0.05206 | 0.3228 | 0.001941 | PASS |
| biomd0000000189 | 18 | PASS | 1.646 | 0.01565 | 30.12 | 0.03617 | 0.3247 | 0.001831 | PASS |
| biomd0000000190 | 11 | PASS | 3.495 | 0.1232 | 31.04 | 0.1319 | 0.4036 | 0.001937 | PASS |
| biomd0000000191 | 3 | PASS | 2.162 | 0.01316 | 26.8 | 0.02682 | 0.3145 | 0.0009452 | PASS |
| biomd0000000192 | 13 | PASS | 1.633 | 0.02637 | 26.78 | 0.04113 | 0.3319 | 0.001593 | PASS |
| biomd0000000193 | 8 | PASS | 1.743 | 0.009083 | 25.07 | 0.02052 | 0.3288 | 0.00155 | PASS |
| biomd0000000194 | 5 | PASS | 1.367 | 0.004094 | 24.69 | 0.01076 | 0.2519 | 0.001393 | PASS |
| biomd0000000195 | 11 | PASS | 6.21 | 0.1966 | 29.41 | 0.1378 | 0.7399 | 0.003546 | PASS |
| biomd0000000197 | 7 | PASS | 1.646 | 0.009898 | 21.54 | 0.02241 | 0.3107 | 0.001021 | PASS |
| biomd0000000198 | 12 | PASS | 1.507 | 0.01773 | 26.72 | 0.03473 | 0.2942 | 0.001628 | PASS |
| biomd0000000199 | 15 | PASS | 1.443 | 0.01528 | 25.07 | 0.0297 | 0.2868 | 0.001416 | PASS |
| biomd0000000200 | 22 | PASS | 1.988 | 0.1061 | 26.97 | 0.1454 | 0.5015 | 0.00224 | PASS |
| biomd0000000201 | 26 | PASS | 4.444 | 0.4429 | 29.49 | 0.3594 | 0.7369 | 0.003298 | PASS |
| biomd0000000202 | 9 | PASS | 3.319 | 0.1369 | 25.05 | 0.1232 | 0.3141 | 0.001951 | PASS |
| biomd0000000203 | 12 | PASS | 2.832 | 0.03239 | 26.67 | 0.05866 | 0.4138 | 0.00117 | PASS |
| biomd0000000204 | 12 | PASS | 2.536 | 0.03264 | 27.27 | 0.05794 | 0.3755 | 0.001168 | PASS |
| biomd0000000205 | 194 | PASS | 3.391 | 7.85 | 24.18 | 8.021 | 2.116 | 0.01198 | PASS |
| biomd0000000206 | 9 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000207 | 6 | PASS | 2.312 | 0.02383 | 24.43 | 0.04576 | 0.3702 | 0.001084 | PASS |
| biomd0000000208 | 6 | PASS | 1.7 | 0.01346 | 22.44 | 0.03065 | 0.2888 | 0.0016 | PASS |
| biomd0000000209 | 20 | PASS | 2.893 | 0.06848 | 27.53 | 0.1359 | 0.3716 | 0.00153 | PASS |
| biomd0000000210 | 18 | PASS | 2.753 | 0.04088 | 27.25 | 0.07001 | 0.4183 | 0.00134 | PASS |
| biomd0000000211 | 27 | PASS | 4.83 | 1.05 | 27.83 | 0.9892 | 0.5719 | 0.00571 | PASS |
| biomd0000000212 | 31 | PASS | 4.183 | 0.2841 | 27.06 | 0.1681 | 0.4439 | 0.002645 | PASS |
| biomd0000000213 | 14 | PASS | 2.576 | 0.07416 | 25.55 | 0.08536 | 0.282 | 0.001377 | PASS |
| biomd0000000214 | 16 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000215 | 7 | PASS | 1.902 | 0.0207 | 22.02 | 0.04419 | 0.3412 | 0.001216 | PASS |
| biomd0000000216 | 6 | PASS | 2.157 | 0.01785 | 20.9 | 0.0269 | 0.3521 | 0.001086 | PASS |
| biomd0000000217 | 22 | PASS | 13.88 | 1.864 | 61.63 | 1.002 | 1.426 | 0.003765 | PASS |
| biomd0000000218 | 13 | PASS | 4.025 | 0.2161 | 29.6 | 0.2901 | 0.4212 | 0.002454 | PASS |
| biomd0000000219 | 13 | PASS | 3.888 | 0.2819 | 28.78 | 0.2464 | 0.4155 | 0.002743 | PASS |
| biomd0000000220 | 58 | PASS | 2.658 | 0.2455 | 22.74 | 0.4332 | 0.4851 | 0.002041 | PASS |
| biomd0000000221 | 12 | PASS | 3.3 | 0.1554 | 28.18 | 0.1979 | 0.3388 | 0.002429 | PASS |
| biomd0000000222 | 12 | PASS | 3.419 | 0.1605 | 28.07 | 0.1821 | 0.346 | 0.002333 | PASS |
| biomd0000000223 | 86 | PASS | 6.787 | 1.716 | 29.14 | 1.579 | 1.569 | 0.005302 | PASS |
| biomd0000000224 | 4 | PASS | 1.784 | 0.01311 | 20.83 | 0.03008 | 0.2832 | 0.001115 | PASS |
| biomd0000000225 | 5 | PASS | 3.4 | 0.07034 | 26.67 | 0.03673 | 0.2511 | 0.001323 | PASS |
| biomd0000000226 | 24 | PASS | 1.913 | 0.02803 | 25.26 | 0.06311 | 0.407 | 0.001112 | PASS |
| biomd0000000227 | 60 | PASS | 3.637 | 0.3389 | 30.73 | 0.3978 | 0.5131 | 0.003809 | PASS |
| biomd0000000228 | 9 | PASS | 2.463 | 0.03463 | 19.58 | 0.07158 | 0.3986 | 0.001052 | PASS |
| biomd0000000229 | 7 | PASS | 1.403 | 0.01341 | 19.85 | 0.02684 | 0.2437 | 0.0009477 | PASS |
| biomd0000000230 | 26 | PASS | 2.877 | 0.09236 | 27.11 | 0.206 | 0.3366 | 0.001644 | PASS |
| biomd0000000231 | 6 | PASS | 1.464 | 0.006009 | 24.56 | 0.01597 | 0.2559 | 0.0008606 | PASS |
| biomd0000000232 | 14 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000233 | 4 | PASS | 1.512 | 0.004732 | 26.62 | 0.01177 | 0.2239 | 0.001045 | PASS |
| biomd0000000234 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000235 | 622 | PASS |  |  |  |  |  |  | EXCEPTION |
| biomd0000000236 | 7 | PASS | 3.726 | 0.09853 | 29.81 | 0.04747 | 0.3071 | 0.001278 | PASS |
| biomd0000000237 | 26 | PASS | 2.58 | 0.1251 | 31.87 | 0.1814 | 0.5277 | 0.0039 | PASS |
| biomd0000000238 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000239 | 59 | PASS | 16.09 | 4.784 | 37.62 | 4.934 | 2.387 | 0.005839 | PASS |
| biomd0000000240 | 6 | PASS | 2.163 | 0.01106 | 22.31 | 0.02875 | 0.348 | 0.000878 | PASS |
| biomd0000000241 | 5 | PASS | 1.425 | 0.0228 | 28.14 | 0.04143 | 0.2539 | 0.003482 | PASS |
| biomd0000000242 | 6 | PASS | 2.105 | 0.01982 | 19.26 | 0.03694 | 0.339 | 0.001011 | PASS |
| biomd0000000243 | 23 | PASS | 0.5844 | 0.0408 | 20.43 | 0.08191 | 0.3723 | 0.002155 | PASS |
| biomd0000000244 | 47 | PASS | 21.27 | 6.323 | 38.05 | 1.58 | 2.225 | 0.00902 | PASS |
| biomd0000000245 | 11 | PASS | 3.285 | 0.0751 | 31.27 | 0.09131 | 0.4062 | 0.001598 | PASS |
| biomd0000000246 | 29 | TIMEOUT (amici, bngsim: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| biomd0000000247 | 31 | PASS | 18.95 | 3.234 | 78.93 | 1.358 | 1.884 | 0.009752 | PASS |
| biomd0000000248 | 9 | PASS | 5.384 | 0.23 | 35.88 | 0.1727 | 0.4602 | 0.003333 | PASS |
| biomd0000000249 | 9 | PASS | 2.343 | 0.04837 | 25.96 | 0.07768 | 0.4099 | 0.003296 | PASS |
| biomd0000000250 | 49 | PASS | 5.216 | 1.144 | 28.35 | 0.7655 | 0.7796 | 0.003386 | PASS |
| biomd0000000251 | 10 | PASS | 2.255 | 0.03904 | 22.33 | 0.03853 | 0.3631 | 0.001442 | PASS |
| biomd0000000252 | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -99 (too much work: it used up its step budget for the whole run, AMIC) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000253 | 6 | PASS | 2.632 | 0.03003 | 26.42 | 0.04452 | 0.2349 | 0.001288 | PASS |
| biomd0000000254 | 4 | PASS | 1.569 | 0.005954 | 22.39 | 0.016 | 0.2755 | 0.001122 | PASS |
| biomd0000000255 | 504 | PASS | 30.2 | 4.922 | 87.48 | 11.24 | 27.73 | 0.02682 | PASS |
| biomd0000000256 | 27 | PASS | 3.066 | 0.232 | 28.32 | 0.2739 | 0.854 | 0.004302 | PASS |
| biomd0000000257 | 11 | PASS | 1.639 | 0.02458 | 26.07 | 0.04522 | 0.3319 | 0.001387 | PASS |
| biomd0000000258 | 3 | PASS | 1.714 | 0.007208 | 20.17 | 0.01668 | 0.2693 | 0.0008836 | PASS |
| biomd0000000259 | 17 | PASS | 1.658 | 0.04481 | 19.42 | 0.08732 | 0.2994 | 0.001541 | PASS |
| biomd0000000260 | 17 | PASS | 1.868 | 0.04274 | 20.52 | 0.09245 | 0.3273 | 0.001555 | PASS |
| biomd0000000261 | 17 | PASS | 1.874 | 0.04013 | 20.36 | 0.08591 | 0.3157 | 0.001475 | PASS |
| biomd0000000262 | 11 | PASS | 1.601 | 0.01512 | 28.19 | 0.03475 | 0.3143 | 0.001606 | PASS |
| biomd0000000263 | 11 | PASS | 1.653 | 0.01331 | 28.99 | 0.03391 | 0.3405 | 0.001507 | PASS |
| biomd0000000264 | 14 | PASS | 1.995 | 0.024 | 30.92 | 0.04419 | 0.3496 | 0.001822 | PASS |
| biomd0000000265 | 23 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'divisionEvent' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000266 | 8 | PASS |  |  |  |  | 1.879 | 0.001161 | PASS |
| biomd0000000267 | 4 | PASS | 1.313 | 0.002592 | 20.03 | 0.009686 | 0.3054 | 0.0008286 | PASS |
| biomd0000000268 | 44 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000269 | 18 | PASS | 2.869 | 0.0611 | 27.7 | 0.07258 | 0.2921 | 0.001837 | PASS |
| biomd0000000270 | 33 | PASS | 1.66 | 0.1033 | 27.13 | 0.2097 | 0.4951 | 0.003428 | PASS |
| biomd0000000271 | 6 | PASS | 1.579 | 0.007962 | 21.06 | 0.02582 | 0.2646 | 0.001242 | PASS |
| biomd0000000272 | 6 | PASS | 1.52 | 0.003887 | 19.36 | 0.01375 | 0.2426 | 0.0007568 | PASS |
| biomd0000000273 | 19 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000274 | 3 | PASS | 1.453 | 0.005477 | 17.63 | 0.02359 | 0.2375 | 0.0007258 | PASS |
| biomd0000000275 | 5 | PASS | 2.371 | 0.02489 | 20.59 | 0.03523 | 0.3321 | 0.001283 | PASS |
| biomd0000000276 | 3 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000277 | 3 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000278 | 3 | PASS | 2.411 | 0.0177 | 25.33 | 0.03913 | 0.1875 | 0.001948 | PASS |
| biomd0000000279 | 3 | PASS | 2.812 | 0.02722 | 33.8 | 0.02022 | 0.1992 | 0.002906 | PASS |
| biomd0000000280 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000281 | 32 | PASS | 2.129 | 0.04739 | 24.84 | 0.0776 | 0.4922 | 0.003176 | PASS |
| biomd0000000282 | 6 | PASS | 1.516 | 0.004214 | 28.2 | 0.01186 | 0.2832 | 0.001114 | PASS |
| biomd0000000283 | 4 | PASS | 1.75 | 0.002375 | 20.07 | 0.008743 | 0.3751 | 0.0009438 | PASS |
| biomd0000000284 | 9 | PASS |  |  |  |  | 0.3704 | 0.001337 | PASS |
| biomd0000000285 | 27 | UNSUPPORTED (bngsim: SensitivityRefusedDuringRunError: Forward sensitivity: event 'PIcellDeath' fires at t=2.74613e-27 where its trigger, whi) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000286 | 59 | PASS | 4.526 | 0.2263 | 28.78 | 0.3703 | 0.667 | 0.004418 | PASS |
| biomd0000000287 | 23 | PASS | 2.387 | 0.04043 | 27.62 | 0.1015 | 0.3654 | 0.002351 | PASS |
| biomd0000000288 | 19 | PASS | 3.76 | 0.1981 |  |  | 0.3793 | 0.002933 | PASS (amici not timed: RuntimeError: AMICI simulation failed with status -10) |
| biomd0000000289 | 5 | PASS | 1.645 | 0.009436 | 26.66 | 0.02717 | 0.2763 | 0.001033 | PASS |
| biomd0000000290 | 5 | PASS | 1.695 | 0.009867 | 24.97 | 0.02779 | 0.2709 | 0.00101 | PASS |
| biomd0000000291 | 10 | PASS | 2.157 | 0.01349 | 29.09 | 0.02215 | 0.4653 | 0.001103 | PASS |
| biomd0000000292 | 6 | PASS | 1.264 | 0.005272 | 26.38 | 0.01296 | 0.2709 | 0.0008887 | PASS |
| biomd0000000293 | 136 | PASS | 15.14 | 1.245 | 33.48 | 1.755 | 3.415 | 0.007422 | PASS |
| biomd0000000294 | 11 | PASS | 2.56 | 0.06307 | 26.3 | 0.09145 | 0.3033 | 0.003346 | PASS |
| biomd0000000295 | 5 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000296 | 7 | PASS | 1.752 | 0.01029 | 24.48 | 0.02112 | 0.3237 | 0.0009503 | PASS |
| biomd0000000297 | 19 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_0000004' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000298 | 10 | PASS | 2.705 | 0.06971 | 20.99 | 0.07559 | 0.2597 | 0.00157 | PASS |
| biomd0000000299 | 3 | PASS | 1.811 | 0.01364 | 20.78 | 0.01862 | 0.2837 | 0.001128 | PASS |
| biomd0000000300 | 16 | PASS | 3.285 | 0.01324 | 26.39 | 0.01882 | 0.4388 | 0.001437 | PASS |
| biomd0000000301 | 8 | PASS | 2.255 | 0.05166 | 28.86 | 0.04975 | 0.3337 | 0.003989 | PASS |
| biomd0000000302 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000303 | 42 | PASS | 2.808 | 0.2598 | 24.88 | 0.4063 | 0.5054 | 0.002408 | PASS |
| biomd0000000304 | 5 | PASS | 2.525 | 0.02344 | 24 | 0.02675 | 0.2827 | 0.0009204 | PASS |
| biomd0000000305 | 9 | PASS | 2.75 | 0.01458 | 28.31 | 0.02409 | 0.247 | 0.0012 | PASS |
| biomd0000000306 | 5 | PASS | 1.759 | 0.008059 | 24.73 | 0.02424 | 0.2868 | 0.001129 | PASS |
| biomd0000000307 | 5 | PASS | 1.873 | 0.00477 | 24.49 | 0.01369 | 0.2971 | 0.000776 | PASS |
| biomd0000000308 | 6 | PASS | 1.842 | 0.006068 | 26.07 | 0.01701 | 0.296 | 0.0007394 | PASS |
| biomd0000000309 | 4 | PASS | 1.787 | 0.04038 | 24.88 | 0.018 | 0.256 | 0.001167 | PASS |
| biomd0000000310 | 4 | PASS | 1.982 | 0.004211 | 25.11 | 0.012 | 0.3291 | 0.000771 | PASS |
| biomd0000000311 | 4 | PASS | 1.952 | 0.004244 | 25.66 | 0.01197 | 0.29 | 0.0007541 | PASS |
| biomd0000000312 | 3 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000313 | 16 | PASS | 1.652 | 0.02606 | 26.35 | 0.06078 | 0.328 | 0.001403 | PASS |
| biomd0000000314 | 12 | PASS | 1.643 | 0.0148 | 26.54 | 0.02953 | 0.3337 | 0.001479 | PASS |
| biomd0000000315 | 20 | PASS | 1.817 | 0.1019 | 23.55 | 0.1572 | 0.4491 | 0.002203 | PASS |
| biomd0000000316 | 3 | PASS | 1.677 | 0.007934 | 27.16 | 0.01084 | 0.3864 | 0.003413 | PASS |
| biomd0000000317 | 4 | PASS | 1.502 | 0.01183 | 27.27 | 0.01658 | 0.2776 | 0.002989 | PASS |
| biomd0000000318 | 7 | REFERENCE_FAILED: amici refuted by copasi, roadrunner, fd_roadrunner |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000319 | 3 | PASS | 1.709 | 0.005488 | 19.51 | 0.01916 | 0.2603 | 0.0007689 | PASS |
| biomd0000000320 | 9 | PASS | 2.127 | 0.03137 | 22.96 | 0.05916 | 0.3822 | 0.001611 | PASS |
| biomd0000000321 | 3 | PASS | 1.802 | 0.00922 | 22.1 | 0.01741 | 0.327 | 0.001166 | PASS |
| biomd0000000322 | 4 | PASS | 1.817 | 0.0187 | 19.87 | 0.02344 | 0.2756 | 0.001169 | PASS |
| biomd0000000323 | 3 | PASS | 1.952 | 0.02234 | 20.63 | 0.02417 | 0.2824 | 0.001816 | PASS |
| biomd0000000324 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000325 | 6 | PASS | 1.649 | 0.007687 | 25.71 | 0.02598 | 0.2582 | 0.0007954 | PASS |
| biomd0000000326 | 71 | PASS | 5.843 | 0.449 | 28.59 | 0.4501 | 0.8327 | 0.006923 | PASS |
| biomd0000000327 | 8 | UNSUPPORTED (amici, bngsim: CalledProcessError: Command '['/vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.21.0-r2/.pixi/envs/defau) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000328 | 18 | PASS | 2.78 | 0.0687 | 19.65 | 0.1067 | 0.3095 | 0.001932 | PASS |
| biomd0000000329 | 3 | PASS | 1.587 | 0.03193 | 19.77 | 0.06012 | 0.2472 | 0.002163 | PASS |
| biomd0000000330 | 5 | PASS | 1.859 | 0.01727 | 17.42 | 0.0383 | 0.3178 | 0.001136 | PASS |
| biomd0000000331 | 7 | PASS | 2.639 | 0.1138 | 19.01 | 0.154 | 0.3396 | 0.002942 | PASS |
| biomd0000000332 | 78 | PASS | 5.932 | 1.11 | 26.13 | 1.29 | 0.9238 | 0.004491 | PASS |
| biomd0000000333 | 54 | PASS | 3.67 | 0.5144 | 21.45 | 0.5547 | 0.5838 | 0.003456 | PASS |
| biomd0000000334 | 74 | PASS | 5.614 | 1.074 | 26.9 | 1.278 | 0.9023 | 0.004736 | PASS |
| biomd0000000335 | 34 | PASS | 1.718 | 0.08049 | 19.89 | 0.1333 | 0.4555 | 0.001627 | PASS |
| biomd0000000336 | 18 | PASS | 1.465 | 0.04378 | 22.09 | 0.04833 | 0.3817 | 0.002634 | PASS |
| biomd0000000337 | 3 | PASS | 1.469 | 0.006346 | 24.62 | 0.01327 | 0.2788 | 0.001668 | PASS |
| biomd0000000338 | 54 | DIFF: amici wrong (third engine roadrunner (trajectories), third engine copasi (trajectories)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000339 | 54 | DIFF: amici wrong (third engine roadrunner (trajectories), third engine copasi (trajectories)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000340 | 54 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000341 | 3 | PASS | 1.491 | 0.009153 | 17.95 | 0.02569 | 0.2507 | 0.001155 | PASS |
| biomd0000000342 | 21 | PASS | 2.292 | 0.06733 | 32.08 | 0.1113 | 0.3308 | 0.003856 | PASS |
| biomd0000000343 | 26 | PASS | 1.724 | 0.04608 | 24.88 | 0.06061 | 0.3224 | 0.003653 | PASS |
| biomd0000000344 | 54 | PASS | 7.971 | 0.4202 | 30.61 | 0.562 | 0.9655 | 0.006398 | PASS |
| biomd0000000345 | 13 | PASS | 2.122 | 0.02104 | 26.32 | 0.06336 | 0.4276 | 0.001277 | PASS |
| biomd0000000346 | 2 | PASS | 1.367 | 0.005262 | 17.7 | 0.01091 | 0.2193 | 0.001035 | PASS |
| biomd0000000347 | 26 | PASS | 3.299 | 0.1103 | 27.34 | 0.1264 | 0.3674 | 0.00266 | PASS |
| biomd0000000348 | 7 | PASS | 8.934 | 0.3706 | 26.8 | 0.1284 | 0.7964 | 0.001865 | PASS |
| biomd0000000349 | 7 | PASS | 6.819 | 0.2071 | 27.25 | 0.138 | 0.6178 | 0.001929 | PASS |
| biomd0000000350 | 14 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000351 | 6 | PASS | 2.373 | 0.02191 | 24.14 | 0.0466 | 0.3567 | 0.001642 | PASS |
| biomd0000000352 | 6 | PASS | 2.541 | 0.02111 | 22.72 | 0.03481 | 0.3718 | 0.001014 | PASS |
| biomd0000000353 | 28 | REFERENCE_FAILED (amici: CalledProcessError: Command '['/vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.21.0-r2/.pixi/envs/defau) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000354 | 6 | PASS | 2.185 | 0.02802 | 22.95 | 0.06139 | 0.357 | 0.001245 | PASS |
| biomd0000000355 | 9 | PASS | 2.996 | 0.04147 | 25.06 | 0.07655 | 0.2947 | 0.001474 | PASS |
| biomd0000000356 | 32 | PASS | 4.512 | 0.4592 | 24.75 | 0.4689 | 0.6027 | 0.002999 | PASS |
| biomd0000000357 | 9 | PASS | 0.3767 | 0.01224 | 19.23 | 0.03657 | 0.2629 | 0.00128 | PASS |
| biomd0000000358 | 12 | PASS | 1.722 | 0.04185 | 25.67 | 0.07575 | 0.2987 | 0.003035 | PASS |
| biomd0000000359 | 9 | PASS | 0.4435 | 0.01609 | 19.55 | 0.05017 | 0.2785 | 0.001455 | PASS |
| biomd0000000360 | 9 | PASS | 0.4362 | 0.01389 | 20.01 | 0.03689 | 0.2891 | 0.001479 | PASS |
| biomd0000000361 | 8 | PASS | 0.3366 | 0.01207 | 19.34 | 0.03153 | 0.2364 | 0.001378 | PASS |
| biomd0000000362 | 34 | PASS | 1.924 | 0.08799 | 19.73 | 0.1469 | 0.4721 | 0.001766 | PASS |
| biomd0000000363 | 4 | PASS | 0.2876 | 0.002327 | 19.32 | 0.01013 | 0.2451 | 0.0006924 | PASS |
| biomd0000000364 | 14 | PASS | 0.4838 | 0.02224 | 23.99 | 0.05339 | 0.3229 | 0.001212 | PASS |
| biomd0000000365 | 30 | PASS | 0.8534 | 0.02087 | 22.07 | 0.03665 | 0.5082 | 0.001819 | PASS |
| biomd0000000366 | 12 | PASS | 1.714 | 0.01476 | 27.26 | 0.03113 | 0.3377 | 0.001199 | PASS |
| biomd0000000367 | 3 | PASS | 1.242 | 0.004854 | 18.12 | 0.01217 | 0.2359 | 0.0008089 | PASS |
| biomd0000000368 | 8 | PASS | 1.667 | 0.008575 | 19.33 | 0.0195 | 0.2909 | 0.00096 | PASS |
| biomd0000000369 | 7 | PASS | 1.61 | 0.01246 | 17.65 | 0.02562 | 0.267 | 0.001331 | PASS |
| biomd0000000370 | 32 | REFERENCE_FAILED (amici: CalledProcessError: Command '['/vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.21.0-r2/.pixi/envs/defau) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000371 | 3 | PASS | 1.844 | 0.01013 | 23.52 | 0.02212 | 0.2857 | 0.0008317 | PASS |
| biomd0000000372 | 6 | PASS | 2.471 | 0.02049 | 22.27 | 0.03115 | 0.3089 | 0.0009606 | PASS |
| biomd0000000373 | 7 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for this model: it has no analytic sensitivity right-h) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000374 | 5 | DIFF: unattributed (no check decided) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000375 | 5 | DIFF: unattributed (no check decided) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000376 | 11 | DIFF: unattributed (no check decided) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000377 | 4 | PASS | 2.123 | 1.141 | 23.79 | 1.046 | 0.2151 | 0.02639 | PASS |
| biomd0000000378 | 6 | PASS | 3.547 | 3.053 | 26.1 | 1.671 | 0.3566 | 0.02265 | PASS |
| biomd0000000379 | 12 | PASS | 2.986 | 0.05824 | 25.2 | 0.07891 | 0.293 | 0.00154 | PASS |
| biomd0000000380 | 16 | PASS | 3.504 | 0.1317 | 27.57 | 0.1316 | 0.3585 | 0.001609 | PASS |
| biomd0000000381 | 5 | PASS | 1.595 | 0.02134 | 23.96 | 0.05225 | 0.3211 | 0.001437 | PASS |
| biomd0000000382 | 6 | PASS | 2.328 | 0.009814 | 23.34 | 0.01608 | 0.3682 | 0.0009328 | PASS |
| biomd0000000383 | 6 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for this model: it has no analytic sensitivity right-h) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000384 | 6 | PASS | 1.934 | 0.08059 | 26.78 | 0.01888 | 0.3867 | 0.001847 | PASS |
| biomd0000000385 | 6 | PASS | 19.44 | 1.181 | 263.7 | 0.02823 | 0.5546 | 0.03262 | PASS |
| biomd0000000386 | 6 | PASS | 7.646 | 0.262 | 33.15 | 0.01736 | 2.698 | 0.01136 | PASS |
| biomd0000000387 | 7 | PASS | 2.763 | 2.164 | 26.05 | 0.01918 | 0.5504 | 0.003934 | PASS |
| biomd0000000388 | 8 | PASS | 1.949 | 0.02257 | 26.48 | 0.03748 | 0.3389 | 0.001383 | PASS |
| biomd0000000389 | 22 | PASS | 1.638 | 0.03433 | 26.38 | 0.06126 | 0.4182 | 0.00158 | PASS |
| biomd0000000390 | 11 | PASS | 2.784 | 0.0352 | 25.22 | 0.04688 | 0.3003 | 0.001326 | PASS |
| biomd0000000391 | 22 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000392 | 53 | PASS | 10.52 | 2.11 | 38.31 | 1.313 | 2.573 | 0.007958 | PASS |
| biomd0000000393 | 58 | TIMEOUT (bngsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: first solve)) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| biomd0000000394 | 23 | PASS | 2.964 | 0.09242 | 28.98 | 0.1235 | 0.3197 | 0.002135 | PASS |
| biomd0000000395 | 23 | PASS | 2.031 | 0.04695 | 26.64 | 0.08632 | 0.4197 | 0.001713 | PASS |
| biomd0000000396 | 36 | PASS | 4.004 | 0.2034 | 29.69 | 0.2519 | 0.4899 | 0.002606 | PASS |
| biomd0000000397 | 50 | PASS | 2.648 | 0.2305 | 24.31 | 0.3328 | 0.4135 | 0.002893 | PASS |
| biomd0000000398 | 27 | PASS | 3.58 | 0.0882 | 28.3 | 0.1202 | 0.3616 | 0.002347 | PASS |
| biomd0000000399 | 100 | PASS | 9.011 | 2.896 | 31.38 | 5.626 | 1.631 | 0.02436 | PASS |
| biomd0000000400 | 13 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000401 | 3 | PASS | 2.848 | 0.02371 | 35.29 | 0.0179 | 0.2071 | 0.002516 | PASS |
| biomd0000000402 | 4 | PASS | 3.77 | 0.04348 | 42.73 | 0.02999 | 0.2676 | 0.002899 | PASS |
| biomd0000000403 | 4 | PASS | 3.615 | 0.04708 | 43.31 | 0.02878 | 0.2739 | 0.003007 | PASS |
| biomd0000000404 | 29 | PASS | 2.796 | 0.2382 | 30.28 | 0.6053 | 0.4908 | 0.005552 | PASS |
| biomd0000000405 | 6 | PASS | 1.458 | 0.01268 | 24.48 | 0.02485 | 0.3395 | 0.001929 | PASS |
| biomd0000000406 | 49 | PASS | 10.35 | 0.8293 | 29.12 | 0.5708 | 1.237 | 0.004443 | PASS |
| biomd0000000407 | 47 | PASS | 4.117 | 0.3734 | 20.73 | 0.4708 | 0.5052 | 0.001904 | PASS |
| biomd0000000408 | 10 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000409 | 24 | PASS | 3.59 | 0.1775 | 28.06 | 0.1932 | 0.391 | 0.002521 | PASS |
| biomd0000000410 | 53 | PASS | 4.039 | 0.8391 | 21.73 | 0.8309 | 0.7565 | 0.002706 | PASS |
| biomd0000000411 | 10 | PASS | 4.036 | 0.2404 | 28.84 | 0.1881 | 0.3627 | 0.003923 | PASS |
| biomd0000000412 | 79 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000413 | 5 | PASS | 1.537 | 0.006036 | 20.35 | 0.01809 | 0.2517 | 0.0008467 | PASS |
| biomd0000000414 | 1 | PASS | 1.586 | 0.00328 | 21.23 | 0.01295 | 0.2135 | 0.0009512 | PASS |
| biomd0000000415 | 10 | PASS | 1.807 | 0.006747 | 21.73 | 0.01777 | 0.3136 | 0.0009551 | PASS |
| biomd0000000416 | 32 | PASS | 4.158 | 0.4487 | 22.25 | 0.45 | 0.471 | 0.005827 | PASS |
| biomd0000000417 | 1 | PASS | 3.325 | 0.01926 | 22.99 | 0.01319 | 0.1812 | 0.0008573 | PASS |
| biomd0000000418 | 1 | PASS | 3.427 | 0.02176 | 20.15 | 0.01287 | 0.2741 | 0.0008579 | PASS |
| biomd0000000419 | 3 | PASS | 7.466 | 0.09121 | 21.13 | 0.01747 | 0.8563 | 0.0009505 | PASS |
| biomd0000000420 | 2 | PASS | 5.002 | 0.04515 | 22.5 | 0.01718 | 0.3951 | 0.0008916 | PASS |
| biomd0000000421 | 2 | PASS | 5.446 | 0.04985 | 22.73 | 0.01687 | 0.4268 | 0.0009087 | PASS |
| biomd0000000422 | 37 | PASS | 2.766 | 0.1563 | 32.2 | 0.2364 | 0.309 | 0.004328 | PASS |
| biomd0000000423 | 9 | PASS | 1.627 | 0.02927 | 19.66 | 0.05459 | 0.2638 | 0.001541 | PASS |
| biomd0000000424 | 55 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000425 | 1 | PASS | 1.36 | 0.003398 | 20.51 | 0.01055 | 0.2134 | 0.0007863 | PASS |
| biomd0000000426 | 34 | PASS | 13.37 | 3.665 | 46.12 | 2.277 | 1.52 | 0.005447 | PASS |
| biomd0000000427 | 21 | PASS | 4.735 | 0.489 | 24.78 | 0.4083 | 0.422 | 0.004137 | PASS |
| biomd0000000428 | 31 | PASS | 5.88 | 1.201 | 33.03 | 1.118 | 0.6774 | 0.006188 | PASS |
| biomd0000000429 | 15 | UNSUPPORTED (amici, bngsim: RuntimeError: UNSUPPORTED: the harness cannot compare species_1's amount from AMICI with BNGsim's concentration: its com) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000430 | 27 | PASS | 0.893 | 0.07176 | 21.55 | 0.1405 | 0.53 | 0.001969 | PASS |
| biomd0000000431 | 27 | PASS | 0.8139 | 0.1065 | 19.93 | 0.1879 | 0.4195 | 0.002236 | PASS |
| biomd0000000432 | 11 | PASS | 3.353 | 0.05213 | 28.29 | 0.05795 | 0.4242 | 0.001259 | PASS |
| biomd0000000433 | 11 | PASS | 3.215 | 0.04966 | 26.57 | 0.08876 | 0.4043 | 0.001213 | PASS |
| biomd0000000434 | 34 | PASS | 2.758 | 0.2309 | 23.7 | 0.2203 | 0.3404 | 0.002932 | PASS |
| biomd0000000435 | 4 | PASS | 2.629 | 0.1251 | 20.96 | 0.04363 | 0.2395 | 0.00158 | PASS |
| biomd0000000436 | 13 | REFERENCE_FAILED: amici refuted by copasi, roadrunner, fd_roadrunner |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000437 | 61 | UNSUPPORTED (amici, bngsim: SBMLException: AMICI does not support SBML elements or measurement channels with ID `time`. This can be fixed by renamin) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000438 | 10 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -43) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000439 | 20 | PASS | 0.4776 | 0.07296 | 24.07 | 0.1235 | 0.3179 | 0.005114 | PASS |
| biomd0000000440 | 11 | PASS | 2.772 | 0.03221 | 28.16 | 0.05123 | 0.3125 | 0.001219 | PASS |
| biomd0000000441 | 11 | PASS | 2.748 | 0.03201 | 26.41 | 0.04862 | 0.2918 | 0.001231 | PASS |
| biomd0000000442 | 13 | PASS | 2.909 | 0.04406 | 26.89 | 0.06264 | 0.3157 | 0.001359 | PASS |
| biomd0000000443 | 19 | PASS | 3.73 | 0.1361 | 28.43 | 0.1465 | 0.3925 | 0.002282 | PASS |
| biomd0000000444 | 18 | PASS | 3.799 | 0.1313 | 27.59 | 0.1407 | 0.393 | 0.002197 | PASS |
| biomd0000000445 | 32 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000446 | 27 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for this model: it has no analytic sensitivity right-h) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000447 | 13 | PASS | 1.713 | 0.01891 | 20.69 | 0.04616 | 0.3715 | 0.00098 | PASS |
| biomd0000000448 | 27 | PASS | 3.301 | 0.3108 | 20.49 | 0.3323 | 0.3042 | 0.003906 | PASS |
| biomd0000000449 | 27 | PASS | 3.363 | 0.3027 | 21.65 | 0.3644 | 0.3524 | 0.004039 | PASS |
| biomd0000000450 | 53 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000451 | 94 | BAD_TEST (amici, bngsim: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000452 | 109 | PASS | 6.107 | 2.063 | 24.46 | 2.142 | 1.121 | 0.00468 | PASS |
| biomd0000000453 | 109 | PASS | 6.23 | 2.076 | 24.88 | 2.032 | 1.157 | 0.004601 | PASS |
| biomd0000000454 | 8 | PASS | 1.903 | 0.01018 | 26.72 | 0.01677 | 0.3582 | 0.0006823 | PASS |
| biomd0000000455 | 9 | PASS | 2.03 | 0.01783 | 28.58 | 0.02795 | 0.357 | 0.001003 | PASS |
| biomd0000000456 | 11 | PASS | 1.944 | 0.01915 | 26.07 | 0.03546 | 0.3696 | 0.001095 | PASS |
| biomd0000000457 | 166 | PASS | 29.56 | 16.71 | 85.17 | 2.273 | 7.07 | 0.194 | PASS |
| biomd0000000458 | 7 | PASS | 1.737 | 0.01337 | 26.51 | 0.02662 | 0.3067 | 0.001207 | PASS |
| biomd0000000459 | 4 | PASS | 1.553 | 0.006201 | 26.54 | 0.01693 | 0.2324 | 0.0009023 | PASS |
| biomd0000000460 | 4 | PASS | 1.637 | 0.006696 | 26.39 | 0.01703 | 0.2657 | 0.0009584 | PASS |
| biomd0000000461 | 4 | PASS | 1.543 | 0.007999 | 26.99 | 0.02791 | 0.2518 | 0.001187 | PASS |
| biomd0000000462 | 6 | PASS | 1.71 | 0.004524 | 25.76 | 0.01607 | 0.265 | 0.0007017 | PASS |
| biomd0000000463 | 39 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000464 | 14 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000465 | 16 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000466 | 34 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000467 | 20 | PASS | 2.622 | 0.04356 | 25.93 | 0.07339 | 0.3032 | 0.001378 | PASS |
| biomd0000000468 | 79 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000469 | 786 | TIMEOUT (amici, bngsim: SBMLException: The SBML model contains features that are currently not supported by the AMICI SBML importer.) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| biomd0000000470 | 786 | TIMEOUT (amici, bngsim: SBMLException: The SBML model contains features that are currently not supported by the AMICI SBML importer.) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| biomd0000000471 | 657 | TIMEOUT (amici, bngsim: SBMLException: The SBML model contains features that are currently not supported by the AMICI SBML importer.) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| biomd0000000472 | 657 | TIMEOUT (amici, bngsim: SBMLException: The SBML model contains features that are currently not supported by the AMICI SBML importer.) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| biomd0000000473 | 713 | TIMEOUT (amici, bngsim: SBMLException: The SBML model contains features that are currently not supported by the AMICI SBML importer.) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| biomd0000000474 | 133 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: first solve)) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000475 | 23 | PASS | 1.463 | 0.06212 | 18.9 | 0.1695 | 0.3536 | 0.00273 | PASS |
| biomd0000000476 | 16 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000477 | 43 | PASS | 4.688 | 0.3784 | 21.61 | 0.5718 | 0.429 | 0.003086 | PASS |
| biomd0000000478 | 33 | PASS | 2.553 | 0.206 | 28.04 | 0.424 | 0.3339 | 0.003995 | PASS |
| biomd0000000479 | 28 | PASS | 0.8355 | 0.2448 | 23.94 | 0.3174 | 0.4491 | 0.007204 | PASS |
| biomd0000000480 | 41 | PASS | 10.65 | 3.002 | 38.03 | 1.192 | 1.45 | 0.01293 | PASS |
| biomd0000000481 | 42 | PASS | 5.778 | 0.3907 | 33.08 | 0.4238 | 0.5913 | 0.00536 | PASS |
| biomd0000000482 | 23 | PASS | 3.222 | 0.1965 | 21.45 | 0.2895 | 0.3437 | 0.002965 | PASS |
| biomd0000000483 | 8 | PASS | 1.632 | 0.00401 | 19.87 | 0.01334 | 0.2822 | 0.000656 | PASS |
| biomd0000000484 | 2 | PASS | 1.431 | 0.003117 | 20.15 | 0.008902 | 0.2971 | 0.001048 | PASS |
| biomd0000000485 | 2 | PASS | 1.423 | 0.004602 | 20.88 | 0.01317 | 0.2378 | 0.0008709 | PASS |
| biomd0000000486 | 2 | PASS | 1.358 | 0.001354 | 18.96 | 0.005911 | 0.2771 | 0.0005695 | PASS |
| biomd0000000487 | 6 | PASS | 1.181 | 0.002455 | 19.05 | 0.01147 | 0.2034 | 0.000603 | PASS |
| biomd0000000488 | 69 | PASS | 4.943 | 0.3929 | 30.7 | 0.5563 | 0.7248 | 0.004832 | PASS |
| biomd0000000489 | 53 | PASS | 2.865 | 0.329 | 27.91 | 0.599 | 0.5241 | 0.002258 | PASS |
| biomd0000000490 | 33 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000491 | 57 | PASS | 4.091 | 0.8955 | 23.31 | 1.04 | 0.6086 | 0.002662 | PASS |
| biomd0000000492 | 52 | PASS | 4.079 | 0.7538 | 22.13 | 1.008 | 0.6103 | 0.002507 | PASS |
| biomd0000000493 | 3 | UNSUPPORTED (amici, bngsim: SBMLException: Events with execution delays are currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000494 | 80 | PASS | 9.793 | 3.107 | 39.58 | 1.212 | 1.171 | 0.009737 | PASS |
| biomd0000000495 | 11 | PASS | 2.3 | 0.03316 | 25.22 | 0.06345 | 0.3469 | 0.001169 | PASS |
| biomd0000000496 | 295 | TIMEOUT (bngsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: first solve)) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| biomd0000000497 | 295 | TIMEOUT (bngsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: first solve)) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| biomd0000000499 | 26 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'parameter_2', read once at load for the initial v) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000502 | 21 | PASS | 3.949 | 0.1306 | 30.48 | 0.1344 | 0.4706 | 0.002834 | PASS |
| biomd0000000503 | 76 | PASS | 13.81 | 2.622 | 44.01 | 1.529 | 1.533 | 0.00662 | PASS |
| biomd0000000504 | 75 | PASS | 4.268 | 0.5983 | 26.75 | 0.9339 | 0.658 | 0.002465 | PASS |
| biomd0000000505 | 54 | PASS | 69.55 | 21.23 | 105.3 | 6.378 | 16.41 | 0.01934 | PASS |
| biomd0000000506 | 54 | PASS | 69.95 | 20.53 | 102.4 | 5.444 | 16.39 | 0.01822 | PASS |
| biomd0000000507 | 3 | PASS | 1.699 | 0.01122 | 26.14 | 0.01834 | 0.2751 | 0.001179 | PASS |
| biomd0000000508 | 16 | PASS | 3.594 | 0.1985 | 25.25 | 0.1906 | 0.3008 | 0.00299 | PASS |
| biomd0000000509 | 16 | PASS | 3.511 | 0.3208 | 22.97 | 0.3172 | 0.3001 | 0.00356 | PASS |
| biomd0000000510 | 47 | PASS | 10.23 | 3.658 | 36.41 | 2.547 | 1.281 | 0.009266 | PASS |
| biomd0000000511 | 46 | PASS | 10.15 | 3.917 | 37.96 | 2.591 | 1.254 | 0.00978 | PASS |
| biomd0000000512 | 39 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000513 | 31 | PASS | 6.648 | 1.302 | 31.39 | 0.9787 | 0.7187 | 0.006161 | PASS |
| biomd0000000514 | 46 | PASS | 9.749 | 3.9 | 35.42 | 2.884 | 1.19 | 0.009915 | PASS |
| biomd0000000515 | 51 | PASS | 11.73 | 4.605 | 38.76 | 3.608 | 1.41 | 0.009972 | PASS |
| biomd0000000516 | 50 | PASS | 11.74 | 4.686 | 38.46 | 3.427 | 1.536 | 0.009861 | PASS |
| biomd0000000517 | 4 | PASS | 2.119 | 0.0124 | 23 | 0.02562 | 0.3987 | 0.0008869 | PASS |
| biomd0000000518 | 4 | PASS | 1.962 | 0.01166 | 21.56 | 0.02459 | 0.3334 | 0.0007047 | PASS |
| biomd0000000519 | 3 | PASS | 1.674 | 0.006278 | 21.55 | 0.01543 | 0.2813 | 0.0006521 | PASS |
| biomd0000000520 | 3 | PASS | 1.628 | 0.005771 | 19.66 | 0.01822 | 0.2296 | 0.000658 | PASS |
| biomd0000000521 | 4 | PASS | 1.417 | 0.004778 | 21.94 | 0.01273 | 0.2567 | 0.0008055 | PASS |
| biomd0000000522 | 16 | PASS | 2.958 | 0.1733 | 27.39 | 0.1337 | 0.2805 | 0.002529 | PASS |
| biomd0000000523 | 18 | PASS | 2.164 | 0.01385 | 26.44 | 0.03452 | 0.3621 | 0.001095 | PASS |
| biomd0000000524 | 18 | PASS | 1.87 | 0.01189 | 26.8 | 0.03169 | 0.362 | 0.001023 | PASS |
| biomd0000000525 | 18 | PASS | 2.088 | 0.01711 | 28.78 | 0.04244 | 0.4257 | 0.001134 | PASS |
| biomd0000000526 | 18 | PASS | 1.805 | 0.01524 | 24.65 | 0.03808 | 0.3908 | 0.001054 | PASS |
| biomd0000000527 | 1 | EXCEPTION (bngsim: SimulationError: Simulation failed: Forward sensitivity returned a non-finite value: 1 nan cell(s) at the first affected) |  |  |  |  |  |  | withheld: correctness EXCEPTION |
| biomd0000000528 | 13 | PASS | 4.047 | 0.09859 | 27.22 | 0.09399 | 0.2708 | 0.001669 | PASS |
| biomd0000000529 | 13 | PASS | 6.378 | 0.3031 | 28.65 | 0.1263 | 0.3223 | 0.002295 | PASS |
| biomd0000000530 | 10 | PASS | 1.936 | 0.0148 | 27.14 | 0.03576 | 0.3224 | 0.001071 | PASS |
| biomd0000000533 | 11 | PASS | 1.808 | 0.01235 | 20.58 | 0.0185 | 0.2925 | 0.001497 | PASS |
| biomd0000000534 | 41 | PASS | 4.053 | 0.2948 | 24.5 | 0.2457 | 0.6391 | 0.00674 | PASS |
| biomd0000000535 | 42 | PASS | 4.439 | 0.3316 | 28.29 | 0.2877 | 0.6674 | 0.007831 | PASS |
| biomd0000000536 | 39 | PASS | 4.048 | 0.164 | 31.68 | 0.1728 | 0.6258 | 0.004593 | PASS |
| biomd0000000537 | 44 | PASS | 4.55 | 0.4131 | 28.93 | 0.5103 | 0.6894 | 0.01124 | PASS |
| biomd0000000538 | 3 | PASS | 1.506 | 0.002375 | 20.12 | 0.00703 | 0.3213 | 0.0008408 | PASS |
| biomd0000000539 | 6 | PASS | 1.536 | 0.1564 | 20.08 | 0.2837 | 0.2423 | 0.01115 | PASS |
| biomd0000000540 | 22 | PASS | 2.626 | 0.02938 | 31.2 | 0.04861 | 0.4271 | 0.00326 | PASS |
| biomd0000000541 | 37 | PASS | 3.233 | 0.1328 | 30.18 | 0.1644 | 0.3489 | 0.004327 | PASS |
| biomd0000000542 | 45 | PASS | 4.974 | 1.162 | 29.89 | 1.414 | 0.7611 | 0.006602 | PASS |
| biomd0000000543 | 111 | PASS | 4.382 | 2.077 | 29.07 | 2.293 | 1.264 | 0.004233 | PASS |
| biomd0000000544 | 108 | PASS | 4.353 | 1.47 | 28.71 | 2.004 | 1.191 | 0.004201 | PASS |
| biomd0000000545 | 14 | PASS | 2.096 | 0.05595 | 26.49 | 0.09166 | 0.3355 | 0.002455 | PASS |
| biomd0000000546 | 3 | PASS | 1.446 | 0.005277 | 19.51 | 0.009231 | 0.2676 | 0.001119 | PASS |
| biomd0000000547 | 12 | UNSUPPORTED (amici, bngsim: CalledProcessError: Command '['/vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.21.0-r2/.pixi/envs/defau) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000548 | 3 | PASS | 1.47 | 0.02837 | 18.18 | 0.05541 | 0.2262 | 0.004756 | PASS |
| biomd0000000549 | 2 | PASS | 1.505 | 0.004536 | 22.27 | 0.01269 | 0.3488 | 0.000824 | PASS |
| biomd0000000550 | 2 | PASS | 1.235 | 0.003458 | 17.75 | 0.009312 | 0.2306 | 0.0006511 | PASS |
| biomd0000000551 | 2 | PASS | 2.071 | 0.01631 | 26.17 | 0.02588 | 0.2833 | 0.002135 | PASS |
| biomd0000000552 | 3 | PASS | 1.291 | 0.00408 | 19.79 | 0.009172 | 0.2347 | 0.0009804 | PASS |
| biomd0000000553 | 3 | PASS | 1.358 | 0.004073 | 19.25 | 0.009629 | 0.2271 | 0.0009685 | PASS |
| biomd0000000554 | 51 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000556 | 6 | PASS | 2.82 | 0.009479 | 31.4 | 0.01068 | 0.4527 | 0.0008879 | PASS |
| biomd0000000557 | 25 | PASS | 2.816 | 0.1337 | 26.45 | 0.2133 | 0.3539 | 0.004101 | PASS |
| biomd0000000558 | 2 | PASS | 1.637 | 0.01375 | 26.22 | 0.05397 | 0.3115 | 0.002592 | PASS |
| biomd0000000559 | 90 | PASS | 4.178 | 0.1883 | 27.7 | 0.6868 | 0.8994 | 0.005258 | PASS |
| biomd0000000560 | 65 | PASS | 4.297 | 0.5559 | 26.97 | 0.7906 | 0.6309 | 0.00304 | PASS |
| biomd0000000563 | 10 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000564 | 19 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000565 | 26 | PASS | 7.674 | 3.759 | 26.91 | 1.603 | 0.793 | 0.007363 | PASS |
| biomd0000000566 | 2 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000567 | 2 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000568 | 39 | PASS | 12.33 | 5.304 | 27.72 | 1.362 | 1.194 | 0.02069 | PASS |
| biomd0000000569 | 21 | PASS | 3.725 | 0.04176 | 23.13 | 0.05178 | 0.455 | 0.00194 | PASS |
| biomd0000000570 | 20 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'from_increase_to_sta) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000571 | 76 | PASS | 4.161 | 2.49 | 31.63 | 3.24 | 0.8469 | 0.02114 | PASS |
| biomd0000000572 | 26 | PASS | 7.888 | 6.246 | 27.86 | 4.251 | 0.9426 | 0.01855 | PASS |
| biomd0000000573 | 2 | PASS | 1.487 | 0.01293 | 20.56 | 0.02267 | 0.2516 | 0.001544 | PASS |
| biomd0000000575 | 76 | PASS | 10.37 | 3.837 | 33.31 | 1.594 | 1.309 | 0.006468 | PASS |
| biomd0000000576 | 42 | PASS | 3.147 | 0.3287 | 27.33 | 0.3953 | 0.4953 | 0.004004 | PASS |
| biomd0000000577 | 32 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000578 | 76 | PASS | 7.128 | 0.6082 | 31.07 | 0.5905 | 0.9438 | 0.006146 | PASS |
| biomd0000000579 | 240 | PASS | 8.876 | 9.789 | 29.9 | 10.99 | 2.175 | 0.02289 | PASS |
| biomd0000000580 | 39 | PASS | 2.253 | 0.1285 | 25.51 | 0.1415 | 0.497 | 0.004558 | PASS |
| biomd0000000581 | 28 | PASS | 2.06 | 0.08323 | 28.34 | 0.1588 | 0.4114 | 0.002394 | PASS |
| biomd0000000582 | 40 | PASS | 2.991 | 0.2308 | 26.53 | 0.1923 | 0.4076 | 0.005606 | PASS |
| biomd0000000583 | 23 | PASS | 2.508 | 0.2762 | 25.48 | 0.4812 | 0.3509 | 0.004538 | PASS |
| biomd0000000584 | 35 | PASS | 2.75 | 0.1122 | 25.67 | 0.08668 | 0.2457 | 0.003196 | PASS |
| biomd0000000585 | 23 | PASS | 1.914 | 0.03338 | 22.39 | 0.05613 | 0.3646 | 0.001729 | PASS |
| biomd0000000586 | 10 | PASS | 1.987 | 0.01347 | 28.79 | 0.02999 | 0.3966 | 0.001337 | PASS |
| biomd0000000587 | 10 | PASS | 2.122 | 0.01331 | 29.12 | 0.02648 | 0.4269 | 0.001312 | PASS |
| biomd0000000588 | 76 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000589 | 13 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000590 | 9 | PASS | 2.542 | 0.05743 | 20.92 | 0.08351 | 0.2827 | 0.002008 | PASS |
| biomd0000000591 | 13 | PASS | 2.071 | 0.01435 | 26.06 | 0.02747 | 0.335 | 0.001616 | PASS |
| biomd0000000594 | 33 | PASS | 7.024 | 0.06912 | 21.72 | 0.06241 | 0.9228 | 0.002221 | PASS |
| biomd0000000595 | 218 | PASS | 59.59 | 1.32 | 85.62 | 1.248 | 18.35 | 0.03219 | PASS |
| biomd0000000596 | 15 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000597 | 28 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000598 | 28 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000599 | 30 | PASS | 2.822 | 0.06999 | 21.24 | 0.1568 | 0.4154 | 0.002282 | PASS |
| biomd0000000600 | 18 | PASS | 2.223 | 0.04009 | 27.34 | 0.05646 | 0.4261 | 0.00149 | PASS |
| biomd0000000602 | 56 | PASS | 7.108 | 0.7943 | 31.2 | 0.3994 | 1.142 | 0.002441 | PASS |
| biomd0000000603 | 29 | PASS | 10.45 | 6.55 | 31.15 | 1.746 | 1.551 | 0.0162 | PASS |
| biomd0000000604 | 29 | PASS | 10.36 | 5.116 | 34.2 | 1.47 | 1.492 | 0.01397 | PASS |
| biomd0000000605 | 29 | PASS | 10.69 | 5.721 | 29.66 | 1.558 | 1.548 | 0.01484 | PASS |
| biomd0000000606 | 29 | PASS | 10.08 | 4.571 | 30.61 | 1.142 | 1.493 | 0.01165 | PASS |
| biomd0000000607 | 29 | PASS | 10.44 | 4.948 | 30.2 | 1.241 | 1.511 | 0.01378 | PASS |
| biomd0000000608 | 52 | PASS | 12.06 | 1.782 | 28.6 | 0.7681 | 3.231 | 0.004652 | PASS |
| biomd0000000609 | 5 | PASS | 1.428 | 0.01122 | 19.93 | 0.0333 | 0.2967 | 0.001406 | PASS |
| biomd0000000610 | 29 | PASS | 10.01 | 0.9775 | 30.77 | 0.361 | 1.484 | 0.005447 | PASS |
| biomd0000000611 | 66 | PASS | 3.804 | 0.5535 | 28.06 | 0.744 | 0.5688 | 0.003151 | PASS |
| biomd0000000612 | 37 | PASS | 3.446 | 0.1748 | 34.5 | 0.2983 | 0.464 | 0.003868 | PASS |
| biomd0000000613 | 31 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'Pic0', read once at load for the initial value of) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000614 | 1 | PASS | 1.413 | 0.001996 | 20.13 | 0.007674 | 0.2259 | 0.0006571 | PASS |
| biomd0000000615 | 4 | PASS | 2.017 | 0.008858 | 20.96 | 0.02143 | 0.3562 | 0.00114 | PASS |
| biomd0000000616 | 4 | PASS | 1.844 | 0.01036 | 22.56 | 0.01595 | 0.3466 | 0.002073 | PASS |
| biomd0000000617 | 1 | PASS | 4.619 | 0.0671 | 19.64 | 0.01987 | 0.2149 | 0.00214 | PASS |
| biomd0000000618 | 52 | PASS | 4.931 | 0.2483 | 26.56 | 0.1837 | 0.9014 | 0.005498 | PASS |
| biomd0000000620 | 35 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'Anakinra_Administrat) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000621 | 35 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'Anakinra_Administrat) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000622 | 11 | PASS | 1.837 | 0.0424 | 26.68 | 0.09859 | 0.3893 | 0.001656 | PASS |
| biomd0000000623 | 31 | PASS | 3.234 | 0.2847 | 27.31 | 0.3761 | 0.3848 | 0.003594 | PASS |
| biomd0000000624 | 7 | PASS | 1.616 | 0.008352 | 25.45 | 0.03872 | 0.2927 | 0.001157 | PASS |
| biomd0000000625 | 19 | PASS | 2.588 | 0.1302 | 26.03 | 0.1564 | 0.4682 | 0.002062 | PASS |
| biomd0000000626 | 6 | PASS | 1.896 | 0.02042 | 20.72 | 0.03874 | 0.3104 | 0.00104 | PASS |
| biomd0000000627 | 65 | BAD_TEST (amici, bngsim: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000628 | 135 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_1' has a state) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000629 | 5 | PASS | 0.3435 | 0.00412 | 20.69 | 0.01645 | 0.301 | 0.001064 | PASS |
| biomd0000000630 | 6 | PASS | 1.833 | 0.007142 | 28.06 | 0.01884 | 0.3321 | 0.000804 | PASS |
| biomd0000000631 | 12 | PASS | 2.812 | 0.06332 | 22.56 | 0.09257 | 0.3077 | 0.0016 | PASS |
| biomd0000000632 | 9 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'CycECdk2a_0', read once at load for the initial v) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000634 | 69 | PASS | 5.079 | 0.4012 | 30.79 | 0.5652 | 0.7564 | 0.004897 | PASS |
| biomd0000000635 | 80 | PASS | 4.931 | 1.23 | 29.6 | 1.659 | 1.129 | 0.002738 | PASS |
| biomd0000000636 | 78 | PASS | 5.824 | 1.271 | 34.03 | 2.305 | 1.257 | 0.004671 | PASS |
| biomd0000000639 | 17 | PASS | 1.783 | 0.01347 | 26.97 | 0.02773 | 0.3502 | 0.0009492 | PASS |
| biomd0000000640 | 45 | PASS | 2.667 | 0.2331 | 23.76 | 0.2507 | 0.6183 | 0.004227 | PASS |
| biomd0000000641 | 12 | PASS | 1.71 | 0.01425 | 29.47 | 0.02243 | 0.321 | 0.001458 | PASS |
| biomd0000000642 | 4 | PASS | 1.573 | 0.008987 | 24.54 | 0.02204 | 0.2679 | 0.0008875 | PASS |
| biomd0000000644 | 6 | PASS | 2.803 | 0.007237 | 24.74 | 0.01814 | 0.2258 | 0.001567 | PASS |
| biomd0000000646 | 18 | PASS | 2.31 | 0.08692 | 20.44 | 0.1104 | 0.4786 | 0.002619 | PASS |
| biomd0000000647 | 11 | PASS | 0.4035 | 0.007494 | 19.5 | 0.01362 | 0.2587 | 0.0008887 | PASS |
| biomd0000000648 | 54 | PASS | 6.661 | 0.9941 | 25.64 | 1.284 | 0.7697 | 0.007341 | PASS |
| biomd0000000650 | 3 | PASS | 1.607 | 0.02158 | 23.97 | 0.03306 | 0.282 | 0.003332 | PASS |
| biomd0000000651 | 29 | PASS | 2.329 | 0.2409 | 20.16 | 0.4391 | 0.4301 | 0.004888 | PASS |
| biomd0000000652 | 54 | PASS | 6.8 | 0.8512 | 28.84 | 0.5887 | 0.7745 | 0.00388 | PASS |
| biomd0000000653 | 54 | PASS | 6.494 | 0.8279 | 27.65 | 0.6274 | 0.7694 | 0.003898 | PASS |
| biomd0000000654 | 54 | PASS | 6.58 | 0.8238 | 26.81 | 0.6123 | 0.7592 | 0.003998 | PASS |
| biomd0000000655 | 54 | PASS | 6.302 | 0.8416 | 25.94 | 0.6137 | 0.7727 | 0.003942 | PASS |
| biomd0000000656 | 54 | PASS | 6.365 | 0.8313 | 26.87 | 0.6266 | 0.754 | 0.003808 | PASS |
| biomd0000000657 | 3 | PASS | 2.927 | 1.038 | 19.71 | 0.4244 | 0.2294 | 0.01487 | PASS |
| biomd0000000658 | 16 | PASS | 2.237 | 0.09042 | 27.89 | 0.1939 | 0.4832 | 0.003572 | PASS |
| biomd0000000659 | 7 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'Position_0' has a tr) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000660 | 20 | PASS | 2.626 | 0.3028 | 30.31 | 0.2981 | 0.3897 | 0.00797 | PASS |
| biomd0000000661 | 7 | PASS | 1.853 | 0.08831 | 20.84 | 0.2182 | 0.3385 | 0.004013 | PASS |
| biomd0000000662 | 5 | PASS | 1.838 | 0.01106 | 27.15 | 0.02965 | 0.3639 | 0.001055 | PASS |
| biomd0000000663 | 3 | PASS | 1.492 | 0.005865 | 19.49 | 0.01179 | 0.2774 | 0.0008767 | PASS |
| biomd0000000664 | 8 | PASS | 1.756 | 0.02694 | 23.42 | 0.02912 | 0.3351 | 0.002209 | PASS |
| biomd0000000665 | 8 | PASS | 2.073 | 0.02445 | 28.5 | 0.08772 | 0.42 | 0.002616 | PASS |
| biomd0000000666 | 48 | PASS | 4.683 | 1.577 | 25.09 | 1.765 | 0.5451 | 0.01451 | PASS |
| biomd0000000667 | 103 | PASS | 4.254 | 4.161 | 29.32 | 7.413 | 1.469 | 0.02779 | PASS |
| biomd0000000668 | 14 | PASS | 2.677 | 0.01748 | 24.5 | 0.02909 | 0.4106 | 0.001474 | PASS |
| biomd0000000669 | 7 | PASS | 6.301 | 0.05189 | 31.81 | 0.04043 | 0.5327 | 0.003296 | PASS |
| biomd0000000670 | 3 | PASS | 1.475 | 0.005932 | 17.85 | 0.009774 | 0.3087 | 0.0009051 | PASS |
| biomd0000000671 | 7 | PASS | 1.608 | 0.01318 | 17.85 | 0.02124 | 0.2715 | 0.001046 | PASS |
| biomd0000000672 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000674 | 53 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000675 | 21 | PASS | 6.153 | 0.826 | 40 | 0.6692 | 0.8757 | 0.01438 | PASS |
| biomd0000000676 | 15 | PASS | 2.205 | 0.01569 | 27.32 | 0.01926 | 0.463 | 0.001066 | PASS |
| biomd0000000677 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000678 | 4 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000679 | 4 | PASS | 1.611 | 0.007477 | 24.13 | 0.01478 | 0.2993 | 0.0007935 | PASS |
| biomd0000000680 | 4 | PASS | 1.722 | 0.00719 | 23.81 | 0.01314 | 0.2919 | 0.0007767 | PASS |
| biomd0000000681 | 4 | PASS | 1.795 | 0.01235 | 28.68 | 0.02116 | 0.2896 | 0.001882 | PASS |
| biomd0000000682 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000683 | 4 | PASS | 1.637 | 0.02753 | 24.62 | 0.04629 | 0.3175 | 0.003347 | PASS |
| biomd0000000684 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000685 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000686 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000687 | 15 | PASS | 1.775 | 0.07827 | 20.13 | 0.1781 | 0.3931 | 0.003362 | PASS |
| biomd0000000688 | 16 | PASS | 1.789 | 0.05482 | 19.23 | 0.1068 | 0.3678 | 0.002159 | PASS |
| biomd0000000689 | 17 | PASS | 1.762 | 0.01968 | 27.17 | 0.03243 | 0.3409 | 0.001289 | PASS |
| biomd0000000690 | 17 | PASS | 1.651 | 0.02386 | 25.29 | 0.04518 | 0.3143 | 0.001577 | PASS |
| biomd0000000691 | 19 | PASS | 2.211 | 6.094 | 27.03 | 5.956 | 0.3037 | 0.2323 | PASS |
| biomd0000000692 | 8 | PASS | 1.62 | 0.009931 | 19.23 | 0.02839 | 0.2908 | 0.00105 | PASS |
| biomd0000000693 | 27 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000695 | 12 | UNSUPPORTED (amici, bngsim: AttributeError: 'And' object has no attribute 'evalf') |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000696 | 9 | PASS | 3.055 | 0.1316 | 23.21 | 0.1726 | 0.4957 | 0.01603 | PASS |
| biomd0000000697 | 16 | PASS | 3.188 | 0.4128 | 30.85 | 0.1746 | 0.4436 | 0.004962 | PASS |
| biomd0000000698 | 7 | PASS | 2.662 | 0.08172 | 28.99 | 0.108 | 0.3959 | 0.003683 | PASS |
| biomd0000000699 | 36 | PASS | 3.929 | 0.08523 | 27.54 | 0.06606 | 0.5926 | 0.004519 | PASS |
| biomd0000000700 | 30 | PASS | 3.619 | 0.6116 | 25.56 | 0.5051 | 0.5288 | 0.008596 | PASS |
| biomd0000000701 | 36 | PASS | 3.65 | 0.0919 | 26.58 | 0.07001 | 0.5894 | 0.004572 | PASS |
| biomd0000000702 | 36 | PASS | 3.345 | 0.1075 | 24.44 | 0.08976 | 0.5692 | 0.005264 | PASS |
| biomd0000000703 | 11 | PASS | 5.971 | 0.6234 | 24.35 | 0.3933 | 0.5559 | 0.003012 | PASS |
| biomd0000000704 | 17 | PASS | 2.143 | 0.163 | 21.41 | 0.2361 | 0.5377 | 0.00419 | PASS |
| biomd0000000705 | 43 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, 10000) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000706 | 57 | PASS | 5.291 | 1.402 | 31.83 | 184.3 | 1.31 | 0.00687 | PASS |
| biomd0000000707 | 5 | PASS | 1.6 | 0.05998 | 19.64 | 0.0953 | 0.247 | 0.003626 | PASS |
| biomd0000000708 | 5 | PASS | 1.452 | 0.006263 | 19.18 | 0.01689 | 0.2739 | 0.0008379 | PASS |
| biomd0000000709 | 5 | PASS | 1.482 | 0.01246 | 20.81 | 0.04934 | 0.2654 | 0.001184 | PASS |
| biomd0000000710 | 7 | PASS | 1.339 | 0.02063 | 20.94 | 0.03542 | 0.2934 | 0.001498 | PASS |
| biomd0000000711 | 11 | PASS | 2.153 | 0.2483 | 26.57 | 0.2725 | 0.4346 | 0.01409 | PASS |
| biomd0000000712 | 4 | PASS | 1.761 | 0.01199 | 22.5 | 0.01814 | 0.2945 | 0.001337 | PASS |
| biomd0000000713 | 3 | PASS | 1.612 | 0.006516 | 20.36 | 0.01141 | 0.2726 | 0.000925 | PASS |
| biomd0000000714 | 4 | PASS | 2.235 | 0.01396 | 22.39 | 0.02825 | 0.3866 | 0.001019 | PASS |
| biomd0000000715 | 5 | PASS | 1.61 | 0.01069 | 20.37 | 0.01555 | 0.3123 | 0.001347 | PASS |
| biomd0000000716 | 4 | PASS |  |  |  |  | 0.3146 | 0.004293 | PASS |
| biomd0000000717 | 4 | PASS | 1.679 | 0.006585 | 26.81 | 0.02198 | 0.3308 | 0.001395 | PASS |
| biomd0000000718 | 16 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'Pelong_threshold' ha) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000719 | 7 | BAD_TEST (amici, bngsim: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000720 | 9 | PASS | 2.149 | 0.3827 | 23.54 | 0.4733 | 0.2671 | 0.007181 | PASS |
| biomd0000000721 | 5 | PASS | 2.4 | 0.04384 | 20.83 | 0.04194 | 0.3855 | 0.001235 | PASS |
| biomd0000000722 | 5 | PASS | 2.245 | 0.04416 | 27.43 | 0.05414 | 0.3964 | 0.002176 | PASS |
| biomd0000000723 | 25 | PASS | 7.418 | 4.185 | 25.07 | 3.859 | 1.244 | 0.02359 | PASS |
| biomd0000000724 | 39 | PASS | 2.807 | 0.09196 | 23.26 | 0.1688 | 0.6263 | 0.002532 | PASS |
| biomd0000000725 | 51 | PASS | 4.603 | 0.8695 | 30.54 | 0.8124 | 0.7642 | 0.004897 | PASS |
| biomd0000000726 | 8 | PASS | 1.616 | 0.01773 | 20.91 | 0.02907 | 0.2953 | 0.001007 | PASS |
| biomd0000000727 | 30 | PASS | 5.125 | 0.402 | 35.45 | 0.3967 | 0.7399 | 0.005352 | PASS |
| biomd0000000728 | 2 | PASS | 1.324 | 0.3835 | 19.38 | 0.6343 | 0.2224 | 0.05457 | PASS |
| biomd0000000729 | 3 | PASS | 1.688 | 0.05726 | 23.15 | 0.1104 | 0.281 | 0.003585 | PASS |
| biomd0000000730 | 45 | PASS | 6.415 | 2.446 | 29.97 | 1.651 | 1.062 | 0.005557 | PASS |
| biomd0000000731 | 18 | PASS | 4.157 | 0.2338 | 29.46 | 0.1146 | 0.4768 | 0.002406 | PASS |
| biomd0000000732 | 5 | PASS | 1.677 | 0.04775 | 26.44 | 0.09418 | 0.2968 | 0.003052 | PASS |
| biomd0000000733 | 3 | PASS | 1.826 | 0.009599 | 20.1 | 0.01928 | 0.3073 | 0.001147 | PASS |
| biomd0000000734 | 23 | PASS | 4.012 | 0.1177 | 33.04 | 0.2254 | 0.5782 | 0.004824 | PASS |
| biomd0000000735 | 23 | PASS | 4.004 | 0.143 | 31.77 | 0.2097 | 0.586 | 0.004782 | PASS |
| biomd0000000736 | 12 | DIFF: amici wrong (third engine roadrunner (trajectories), third engine copasi (trajectories), third engine fd_roadrunner (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000737 | 12 | PASS | 2.629 | 0.03004 | 27.64 | 0.06505 | 0.3136 | 0.001512 | PASS |
| biomd0000000738 | 12 | PASS | 3.142 | 0.02493 | 28.25 | 0.0501 | 0.4171 | 0.001183 | PASS |
| biomd0000000739 | 24 | PASS | 1.86 | 0.04349 | 23.64 | 0.01652 | 0.4288 | 0.00171 | PASS |
| biomd0000000740 | 43 | PASS | 6.396 | 0.1243 | 31.71 | 0.14 | 0.872 | 0.002227 | PASS |
| biomd0000000741 | 4 | PASS | 1.67 | 0.009627 | 22.45 | 0.02271 | 0.3239 | 0.0009215 | PASS |
| biomd0000000742 | 2 | PASS | 1.644 | 0.004144 | 20.04 | 0.01117 | 0.2517 | 0.0008014 | PASS |
| biomd0000000743 | 4 | PASS | 2.429 | 0.01895 | 19.94 | 0.02691 | 0.2446 | 0.0007905 | PASS |
| biomd0000000744 | 5 | PASS | 1.823 | 0.03007 | 19.87 | 0.04268 | 0.3576 | 0.001277 | PASS |
| biomd0000000745 | 5 | PASS | 1.868 | 0.002949 | 20.2 | 0.005584 | 0.3377 | 0.0004571 | PASS |
| biomd0000000746 | 3 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, 20000) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000747 | 33 | PASS | 1.852 | 0.3165 | 23.08 | 0.552 | 0.4953 | 0.005501 | PASS |
| biomd0000000748 | 4 | PASS | 1.828 | 0.01285 | 21.2 | 0.02214 | 0.3404 | 0.001211 | PASS |
| biomd0000000749 | 4 | PASS | 2.293 | 0.006241 | 23.43 | 0.007678 | 0.3787 | 0.0007148 | PASS |
| biomd0000000750 | 8 | PASS | 2.688 | 0.06455 | 21.31 | 0.08934 | 0.4493 | 0.001574 | PASS |
| biomd0000000751 | 2 | PASS | 1.521 | 0.04985 | 21.77 | 0.09026 | 0.2491 | 0.005099 | PASS |
| biomd0000000752 | 3 | PASS | 1.774 | 0.06032 | 21.27 | 0.1184 | 0.2504 | 0.003657 | PASS |
| biomd0000000753 | 2 | PASS | 1.464 | 0.00536 | 20.08 | 0.01042 | 0.2705 | 0.0007884 | PASS |
| biomd0000000754 | 3 | PASS | 1.771 | 0.0295 | 19.93 | 0.05865 | 0.2947 | 0.001779 | PASS |
| biomd0000000755 | 9 | DIFF: amici wrong (third engine fd_roadrunner (sensitivities), tight tolerance (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000756 | 4 | PASS | 1.935 | 0.06275 | 19.59 | 0.1148 | 0.3185 | 0.002577 | PASS |
| biomd0000000757 | 10 | PASS | 2.476 | 0.06411 | 22.49 | 0.09773 | 0.3985 | 0.002135 | PASS |
| biomd0000000758 | 2 | PASS | 1.405 | 0.00847 | 19.54 | 0.01663 | 0.2457 | 0.001396 | PASS |
| biomd0000000759 | 6 | PASS | 2.08 | 0.03237 | 20.76 | 0.05491 | 0.3867 | 0.001322 | PASS |
| biomd0000000760 | 2 | PASS | 1.483 | 0.008932 | 19.42 | 0.01223 | 0.2535 | 0.0008509 | PASS |
| biomd0000000761 | 6 | PASS | 1.976 | 0.01963 | 20.35 | 0.0249 | 0.3897 | 0.001372 | PASS |
| biomd0000000762 | 2 | PASS | 1.384 | 0.004409 | 19.48 | 0.008051 | 0.2622 | 0.0006341 | PASS |
| biomd0000000763 | 3 | PASS | 1.67 | 0.03161 | 22.01 | 0.06979 | 0.3178 | 0.002495 | PASS |
| biomd0000000764 | 4 | PASS | 1.809 | 0.01528 | 23.99 | 0.02585 | 0.3249 | 0.001337 | PASS |
| biomd0000000765 | 4 | PASS | 1.548 | 0.005281 | 21.87 | 0.01013 | 0.2833 | 0.001108 | PASS |
| biomd0000000766 | 5 | PASS | 1.868 | 0.0405 | 18.77 | 0.06745 | 0.3226 | 0.0023 | PASS |
| biomd0000000767 | 3 | PASS | 1.517 | 0.004292 | 26.39 | 0.01012 | 0.2865 | 0.0006285 | PASS |
| biomd0000000768 | 5 | PASS | 2.003 | 0.01603 | 21.6 | 0.02914 | 0.3596 | 0.001062 | PASS |
| biomd0000000769 | 5 | PASS | 2.167 | 0.1673 | 21.27 | 0.5521 | 0.3944 | 0.003595 | PASS |
| biomd0000000770 | 4 | PASS | 1.782 | 3.036 | 20.99 | 21.31 | 0.2136 | 0.002889 | PASS |
| biomd0000000771 | 3 | PASS | 1.676 | 0.005013 | 20 | 0.008704 | 0.2636 | 0.0006968 | PASS |
| biomd0000000773 | 3 | PASS | 2.481 | 0.03598 | 20.44 | 0.04506 | 0.2551 | 0.001123 | PASS |
| biomd0000000774 | 2 | PASS | 1.959 | 0.01625 | 22.56 | 0.0271 | 0.3433 | 0.001109 | PASS |
| biomd0000000775 | 4 | PASS | 2.03 | 0.01652 | 27.37 | 0.01447 | 0.3587 | 0.002911 | PASS |
| biomd0000000776 | 2 | PASS | 1.819 | 0.004656 | 24.3 | 0.008336 | 0.3572 | 0.0008665 | PASS |
| biomd0000000777 | 3 | PASS | 1.465 | 0.005496 | 19.65 | 0.01076 | 0.2592 | 0.001096 | PASS |
| biomd0000000778 | 3 | PASS | 1.577 | 0.04918 | 21.72 | 0.09065 | 0.276 | 0.002859 | PASS |
| biomd0000000779 | 6 | PASS | 3.312 | 0.03733 | 21.92 | 0.0476 | 0.3219 | 0.001196 | PASS |
| biomd0000000780 | 4 | PASS | 1.626 | 0.01258 | 21.33 | 0.02716 | 0.2963 | 0.001066 | PASS |
| biomd0000000781 | 3 | PASS | 1.53 | 0.00781 | 19.36 | 0.01838 | 0.326 | 0.001013 | PASS |
| biomd0000000782 | 2 | PASS | 1.518 | 0.004899 | 19.55 | 0.01504 | 0.2452 | 0.0008976 | PASS |
| biomd0000000783 | 3 | PASS | 1.607 | 0.1503 | 20.34 | 0.2419 | 0.2563 | 0.007495 | PASS |
| biomd0000000784 | 3 | PASS | 2.766 | 0.01712 | 22.22 | 0.00951 | 0.2637 | 0.0007275 | PASS |
| biomd0000000785 | 2 | PASS | 1.323 | 0.02003 | 20.35 | 0.04303 | 0.2547 | 0.00297 | PASS |
| biomd0000000786 | 16 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000787 | 2 | PASS | 1.662 | 0.04961 | 25.75 | 0.07381 | 0.3211 | 0.007735 | PASS |
| biomd0000000788 | 8 | PASS | 2.078 | 0.04644 | 19.62 | 0.06708 | 0.3329 | 0.002411 | PASS |
| biomd0000000789 | 4 | REFERENCE_FAILED (amici: SBMLException: Event virus_treatment_1 has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000790 | 4 | PASS | 1.594 | 0.1175 | 19.95 | 0.2121 | 0.3271 | 0.003244 | PASS |
| biomd0000000791 | 5 | REFERENCE_FAILED (amici: SBMLException: Event vaccine_administration has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000792 | 6 | PASS | 1.806 | 0.03627 | 18.97 | 0.06536 | 0.306 | 0.001451 | PASS |
| biomd0000000793 | 2 | PASS | 1.53 | 0.00584 | 19.26 | 0.01119 | 0.2342 | 0.001558 | PASS |
| biomd0000000794 | 17 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000795 | 2 | PASS | 1.375 | 0.003289 | 19.31 | 0.006215 | 0.2391 | 0.0006663 | PASS |
| biomd0000000796 | 5 | PASS | 1.593 | 0.01863 | 19.42 | 0.04524 | 0.3012 | 0.001088 | PASS |
| biomd0000000797 | 4 | PASS | 1.647 | 0.02504 | 19.66 | 0.05799 | 0.3031 | 0.001602 | PASS |
| biomd0000000798 | 5 | PASS | 1.412 | 0.01464 | 20.84 | 0.04048 | 0.2711 | 0.001307 | PASS |
| biomd0000000799 | 2 | PASS | 1.489 | 0.004499 | 19.7 | 0.008073 | 0.2316 | 0.001254 | PASS |
| biomd0000000800 | 3 | PASS | 1.841 | 0.009483 | 21.6 | 0.01836 | 0.2964 | 0.0009202 | PASS |
| biomd0000000801 | 4 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for this model: it branches on a rate-law condition wh) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000802 | 4 | PASS | 1.873 | 0.008287 | 20.78 | 0.02521 | 0.285 | 0.001077 | PASS |
| biomd0000000804 | 3 | PASS | 1.821 | 0.006935 | 20.63 | 0.007662 | 0.3199 | 0.001048 | PASS |
| biomd0000000805 | 4 | PASS | 1.759 | 0.009721 | 23.87 | 0.01345 | 0.3765 | 0.001426 | PASS |
| biomd0000000806 | 6 | PASS | 2.705 | 0.08171 | 24.17 | 0.1152 | 0.5252 | 0.004114 | PASS |
| biomd0000000807 | 3 | PASS | 1.734 | 0.01014 | 21.23 | 0.0329 | 0.3451 | 0.0008488 | PASS |
| biomd0000000808 | 6 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000809 | 4 | PASS | 1.852 | 0.01186 | 24.17 | 0.01809 | 0.3542 | 0.001152 | PASS |
| biomd0000000810 | 14 | DIFF: bngsim wrong (tight tolerance (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000811 | 6 | PASS | 3.193 | 0.08568 | 22.77 | 0.1095 | 0.3371 | 0.001504 | PASS |
| biomd0000000812 | 6 | PASS | 1.727 | 0.004806 | 21.85 | 0.007192 | 0.3098 | 0.000785 | PASS |
| biomd0000000813 | 3 | PASS | 1.497 | 0.01138 | 19.55 | 0.04308 | 0.2526 | 0.001138 | PASS |
| biomd0000000814 | 3 | REFERENCE_FAILED (amici: AttributeError: 'And' object has no attribute 'evalf') |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000815 | 2 | PASS |  |  |  |  | 0.2717 | 0.002042 | PASS |
| biomd0000000816 | 8 | DIFF: unattributed (checks disagree: third engine roadrunner (trajectories) -> bngsim; third engine copasi (trajectories) -> amici; third engine fd_roadrunner (sensitivities) -> bngsim) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000817 | 8 | DIFF: unattributed (checks disagree: third engine roadrunner (trajectories) -> bngsim; third engine copasi (trajectories) -> amici; third engine fd_roadrunner (sensitivities) -> bngsim) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000818 | 11 | PASS | 1.725 | 0.07531 | 28.67 | 0.09142 | 0.2846 | 0.005557 | PASS |
| biomd0000000819 | 11 | PASS | 4.048 | 0.1766 | 22.47 | 0.154 | 0.4728 | 0.003014 | PASS |
| biomd0000000820 | 7 | PASS | 2.031 | 0.01783 | 27.05 | 0.02111 | 0.3899 | 0.002735 | PASS |
| biomd0000000821 | 3 | PASS | 1.778 | 0.01022 | 20.62 | 0.01748 | 0.2877 | 0.001211 | PASS |
| biomd0000000822 | 8 | REFERENCE_FAILED (amici: AttributeError: 'And' object has no attribute 'evalf') |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000823 | 16 | PASS | 2.178 | 1.088 | 25.03 | 1.2 | 0.2833 | 0.01239 | PASS |
| biomd0000000824 | 2 | PASS | 1.667 | 0.005868 | 22.97 | 0.009643 | 0.3016 | 0.001001 | PASS |
| biomd0000000825 | 3 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'treatment' has a sta) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000826 | 13 | PASS | 4.237 | 1.05 | 23.56 | 1.201 | 0.4311 | 0.01002 | PASS |
| biomd0000000827 | 10 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -43) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000828 | 6 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000829 | 13 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000830 | 7 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000831 | 3 | PASS | 1.736 | 0.02085 | 25.97 | 0.02251 | 0.2811 | 0.002339 | PASS |
| biomd0000000832 | 20 | PASS | 2.846 | 0.6212 | 21.48 | 1.607 | 0.3532 | 0.00791 | PASS |
| biomd0000000833 | 61 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -43) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000834 | 75 | PASS | 8.973 | 1.851 | 30.32 | 2.26 | 1.672 | 0.02175 | PASS |
| biomd0000000835 | 55 | PASS | 40.58 | 14.82 | 71.69 | 2.092 | 13.44 | 0.0157 | PASS |
| biomd0000000836 | 2 | PASS | 1.413 | 0.002428 | 19.37 | 0.00365 | 0.2322 | 0.0005934 | PASS |
| biomd0000000837 | 8 | PASS | 2.587 | 0.05129 | 29.8 | 0.05366 | 0.3243 | 0.002269 | PASS |
| biomd0000000838 | 3 | PASS | 1.437 | 0.007526 | 19.49 | 0.01855 | 0.2792 | 0.0009597 | PASS |
| biomd0000000839 | 8 | PASS | 2.024 | 0.122 | 21.66 | 0.2452 | 0.3758 | 0.006442 | PASS |
| biomd0000000840 | 5 | PASS | 1.418 | 0.008864 | 20.28 | 0.02471 | 0.2745 | 0.0011 | PASS |
| biomd0000000842 | 21 | PASS | 2.35 | 0.04263 | 24.6 | 0.05796 | 0.323 | 0.001423 | PASS |
| biomd0000000843 | 10 | PASS | 2.056 | 0.03018 | 21.03 | 0.05329 | 0.3624 | 0.001672 | PASS |
| biomd0000000844 | 9 | PASS | 4.93 | 11.97 | 23.23 | 3.863 | 0.5004 | 0.04597 | PASS |
| biomd0000000845 | 3 | PASS | 1.381 | 0.05626 | 20.78 | 0.115 | 0.2619 | 0.008106 | PASS |
| biomd0000000846 | 3 | PASS | 1.445 | 0.00548 | 22.45 | 0.009953 | 0.257 | 0.000982 | PASS |
| biomd0000000848 | 9 | PASS | 1.928 | 0.04966 | 20.14 | 0.07317 | 0.3736 | 0.001686 | PASS |
| biomd0000000849 | 23 | BAD_TEST (amici, bngsim: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000850 | 3 | PASS | 1.518 | 0.004507 | 20.52 | 0.0119 | 0.2475 | 0.0009486 | PASS |
| biomd0000000851 | 5 | PASS | 1.518 | 0.004353 | 21.24 | 0.005855 | 0.2525 | 0.001226 | PASS |
| biomd0000000852 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -3) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000853 | 9 | PASS | 2.138 | 0.03679 | 25.63 | 0.06476 | 0.4008 | 0.002573 | PASS |
| biomd0000000854 | 4 | PASS | 1.649 | 0.004439 | 22.03 | 0.01348 | 0.3103 | 0.0009599 | PASS |
| biomd0000000855 | 4 | PASS | 2.791 | 0.0412 | 22.89 | 0.07598 | 0.29 | 0.001355 | PASS |
| biomd0000000856 | 26 | REFERENCE_FAILED (amici: RuntimeError: UNSUPPORTED: the harness cannot compare TM's amount from AMICI with BNGsim's concentration: its compartmen) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000857 | 10 | PASS | 2.106 | 0.3314 | 26.44 | 0.5106 | 0.3921 | 0.007265 | PASS |
| biomd0000000858 | 10 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000859 | 13 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000860 | 4 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000861 | 26 | PASS | 3.152 | 0.1347 | 27.57 | 0.4293 | 0.3999 | 0.002939 | PASS |
| biomd0000000862 | 9 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000863 | 6 | PASS | 3.718 | 0.01785 | 25.79 | 0.02499 | 0.3458 | 0.0008839 | PASS |
| biomd0000000864 | 7 | PASS | 1.63 | 0.0103 | 28.96 | 0.01426 | 0.3005 | 0.001626 | PASS |
| biomd0000000867 | 10 | PASS | 2.73 | 0.1101 | 22.12 | 0.1442 | 0.2922 | 0.0021 | PASS |
| biomd0000000872 | 7 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000873 | 42 | BAD_TEST (amici, bngsim: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000874 | 4 | PASS | 1.505 | 0.007817 | 21.5 | 0.01787 | 0.3078 | 0.0009171 | PASS |
| biomd0000000875 | 4 | PASS | 1.393 | 0.003191 | 19.45 | 0.005864 | 0.2639 | 0.0006121 | PASS |
| biomd0000000876 | 4 | PASS | 1.647 | 0.1609 | 20.12 | 0.2826 | 0.2557 | 0.01214 | PASS |
| biomd0000000877 | 4 | PASS | 1.578 | 0.01191 | 20.31 | 0.02666 | 0.2866 | 0.001198 | PASS |
| biomd0000000878 | 3 | PASS | 1.684 | 1.732 | 19.82 | 2.631 | 0.1755 | 0.09294 | PASS |
| biomd0000000879 | 3 | PASS | 1.837 | 0.07428 | 27.38 | 0.08364 | 0.3392 | 0.01098 | PASS |
| biomd0000000880 | 4 | PASS | 1.769 | 0.01171 | 19.97 | 0.02304 | 0.2873 | 0.001015 | PASS |
| biomd0000000882 | 3 | PASS | 1.521 | 0.002267 | 19.38 | 0.004143 | 0.2419 | 0.0005618 | PASS |
| biomd0000000883 | 75 | PASS | 4.688 | 3.188 | 30.98 | 3.731 | 0.9006 | 0.01775 | PASS |
| biomd0000000884 | 3 | PASS | 1.609 | 0.012 | 20.9 | 0.04205 | 0.2771 | 0.001561 | PASS |
| biomd0000000885 | 4 | PASS | 1.601 | 0.01071 | 21.27 | 0.02709 | 0.2964 | 0.001351 | PASS |
| biomd0000000886 | 5 | PASS | 1.621 | 0.03379 | 19.68 | 0.05929 | 0.296 | 0.001919 | PASS |
| biomd0000000887 | 4 | PASS | 1.492 | 0.007618 | 20.7 | 0.01863 | 0.2576 | 0.0009703 | PASS |
| biomd0000000888 | 4 | PASS | 1.778 | 0.02008 | 19.62 | 0.04535 | 0.307 | 0.001402 | PASS |
| biomd0000000889 | 12 | PASS | 6.002 | 0.3245 | 22.27 | 0.09578 | 0.4044 | 0.002146 | PASS |
| biomd0000000890 | 3 | PASS | 1.516 | 0.01852 | 19.17 | 0.02265 | 0.2501 | 0.001347 | PASS |
| biomd0000000891 | 3 | PASS | 1.574 | 0.008528 | 20.98 | 0.01405 | 0.2858 | 0.0008374 | PASS |
| biomd0000000892 | 4 | PASS | 1.826 | 0.007641 | 22.3 | 0.01275 | 0.321 | 0.0008207 | PASS |
| biomd0000000893 | 3 | PASS | 1.438 | 0.1832 | 19.32 | 0.3046 | 0.2259 | 0.02171 | PASS |
| biomd0000000894 | 3 | PASS | 1.696 | 0.007575 | 20.11 | 0.01097 | 0.2897 | 0.001038 | PASS |
| biomd0000000895 | 9 | PASS | 4.172 | 0.4414 | 21.39 | 0.3128 | 0.3766 | 0.003829 | PASS |
| biomd0000000896 | 9 | PASS | 1.617 | 0.03752 | 24.39 | 0.08103 | 0.3424 | 0.00314 | PASS |
| biomd0000000897 | 2 | PASS | 1.645 | 0.003918 | 19.49 | 0.007065 | 0.2647 | 0.0005456 | PASS |
| biomd0000000898 | 5 | PASS | 2.509 | 0.03597 | 22.82 | 0.04499 | 0.4161 | 0.001621 | PASS |
| biomd0000000899 | 12 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000900 | 3 | PASS | 1.81 | 0.1151 | 21.89 | 0.1979 | 0.2916 | 0.009957 | PASS |
| biomd0000000901 | 3 | REFERENCE_FAILED (amici: SBMLException: Event Fat_Removal has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000903 | 5 | PASS | 1.972 | 0.03083 | 19.78 | 0.05239 | 0.3152 | 0.001194 | PASS |
| biomd0000000904 | 4 | PASS | 2.125 | 0.02455 | 20.72 | 0.02948 | 0.3238 | 0.00127 | PASS |
| biomd0000000905 | 5 | PASS | 1.667 | 0.01087 | 21.01 | 0.01597 | 0.3218 | 0.0009349 | PASS |
| biomd0000000906 | 3 | PASS | 1.594 | 0.00548 | 20.47 | 0.009329 | 0.2773 | 0.0006782 | PASS |
| biomd0000000907 | 34 | PASS | 3.949 | 0.06244 | 24.6 | 0.0772 | 0.5859 | 0.001354 | PASS |
| biomd0000000908 | 7 | PASS | 2.749 | 0.04834 | 22.09 | 0.09367 | 0.4421 | 0.00162 | PASS |
| biomd0000000909 | 4 | PASS | 1.718 | 0.01455 | 19.97 | 0.02668 | 0.315 | 0.001068 | PASS |
| biomd0000000910 | 3 | PASS | 1.601 | 0.01101 | 19.4 | 0.01801 | 0.2589 | 0.0009505 | PASS |
| biomd0000000911 | 3 | PASS | 1.619 | 0.007961 | 20.84 | 0.0179 | 0.2501 | 0.0009906 | PASS |
| biomd0000000912 | 3 | PASS | 1.657 | 0.05995 | 19.7 | 0.119 | 0.2622 | 0.00479 | PASS |
| biomd0000000913 | 6 | PASS | 2.56 | 0.04025 | 22.75 | 0.05458 | 0.2675 | 0.001299 | PASS |
| biomd0000000914 | 5 | PASS | 1.904 | 0.0159 | 20.84 | 0.02173 | 0.289 | 0.001332 | PASS |
| biomd0000000915 | 10 | PASS | 1.537 | 0.003417 | 20.82 | 0.009495 | 0.2901 | 0.0008716 | PASS |
| biomd0000000916 | 5 | PASS | 1.313 | 0.003636 | 20.78 | 0.005756 | 0.2434 | 0.0008344 | PASS |
| biomd0000000917 | 3 | PASS | 2.096 | 0.08807 | 22.08 | 0.2165 | 0.2778 | 0.004831 | PASS |
| biomd0000000918 | 8 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000920 | 4 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000921 | 5 | PASS | 1.917 | 0.03171 | 20.49 | 0.05283 | 0.3499 | 0.001817 | PASS |
| biomd0000000922 | 3 | PASS | 1.459 | 0.005596 | 19.55 | 0.01517 | 0.2467 | 0.0008212 | PASS |
| biomd0000000923 | 4 | DIFF: bngsim wrong (tight tolerance (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000924 | 6 | PASS | 2.317 | 0.0491 | 20.91 | 0.08166 | 0.3626 | 0.001733 | PASS |
| biomd0000000925 | 16 | PASS | 3.088 | 0.09432 | 23.91 | 0.1423 | 0.3351 | 0.004612 | PASS |
| biomd0000000926 | 8 | PASS | 7.005 | 0.4302 | 24.63 | 0.3432 | 0.6235 | 0.002996 | PASS |
| biomd0000000928 | 4 | DIFF: unattributed (checks disagree: third engine roadrunner (trajectories) -> bngsim; third engine copasi (trajectories) -> amici; third engine fd_roadrunner (sensitivities) -> bngsim) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000929 | 5 | PASS | 3.101 | 0.101 | 23.67 | 0.09877 | 0.3376 | 0.001626 | PASS |
| biomd0000000930 | 4 | PASS | 1.699 | 0.007273 | 19.55 | 0.01584 | 0.3057 | 0.0007164 | PASS |
| biomd0000000931 | 3 | PASS | 3.018 | 0.08151 | 21.97 | 0.05996 | 0.2314 | 0.001425 | PASS |
| biomd0000000932 | 4 | PASS | 1.6 | 0.02608 | 19.94 | 0.05604 | 0.2637 | 0.003257 | PASS |
| biomd0000000933 | 3 | PASS | 1.429 | 0.0129 | 20.05 | 0.03011 | 0.2795 | 0.003658 | PASS |
| biomd0000000934 | 16 | PASS | 1.771 | 0.03432 | 20.9 | 0.04827 | 0.3784 | 0.001456 | PASS |
| biomd0000000935 | 2 | PASS | 1.9 | 0.02601 | 19.19 | 0.02097 | 0.2761 | 0.001239 | PASS |
| biomd0000000936 | 1 | PASS | 1.515 | 0.006385 | 19.55 | 0.00747 | 0.2269 | 0.0008916 | PASS |
| biomd0000000937 | 3 | PASS | 2.181 | 0.1297 | 20.54 | 0.07371 | 0.2902 | 0.003009 | PASS |
| biomd0000000938 | 5 | PASS | 1.863 | 0.04374 | 26.92 | 0.06084 | 0.298 | 0.002691 | PASS |
| biomd0000000939 | 60 | PASS | 6.015 | 3.015 | 23.1 | 4.02 | 0.8978 | 0.01082 | PASS |
| biomd0000000940 | 20 | PASS | 2.736 | 0.1657 | 21.02 | 0.2054 | 0.3876 | 0.003188 | PASS |
| biomd0000000941 | 8 | PASS | 1.796 | 0.2211 | 25.47 | 0.3184 | 0.3417 | 0.007443 | PASS |
| biomd0000000942 | 18 | PASS | 2.172 | 0.1623 | 26.56 | 0.1606 | 0.5057 | 0.003462 | PASS |
| biomd0000000943 | 52 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: first solve)) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000944 | 3 | PASS | 1.744 | 0.0754 | 22.03 | 0.1147 | 0.2782 | 0.00486 | PASS |
| biomd0000000945 | 5 | PASS | 1.628 | 0.008787 | 22.97 | 0.03318 | 0.3023 | 0.0008984 | PASS |
| biomd0000000946 | 7 | PASS | 1.765 | 0.01561 | 23.86 | 0.06815 | 0.3631 | 0.001016 | PASS |
| biomd0000000947 | 9 | PASS | 2.174 | 0.01531 | 25.2 | 0.01836 | 0.3873 | 0.001899 | PASS |
| biomd0000000948 | 6 | PASS | 1.705 | 0.01447 | 25.79 | 0.02177 | 0.2564 | 0.002371 | PASS |
| biomd0000000949 | 7 | PASS |  |  |  |  | 1.826 | 0.001178 | PASS |
| biomd0000000950 | 7 | PASS |  |  |  |  | 2.108 | 0.002478 | PASS |
| biomd0000000951 | 34 | DIFF: amici wrong (third engine roadrunner (trajectories), third engine copasi (trajectories), third engine fd_roadrunner (sensitivities), tight tolerance (trajectories), tight tolerance (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000952 | 15 | BAD_TEST (amici, bngsim: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000953 | 27 | PASS | 3.563 | 0.4102 | 26.79 | 0.4477 | 0.4668 | 0.006013 | PASS |
| biomd0000000954 | 25 | PASS | 4.257 | 0.4836 | 27.56 | 0.5066 | 0.6103 | 0.00794 | PASS |
| biomd0000000959 | 41 | PASS | 2.884 | 1.108 | 20.31 | 1.803 | 0.4774 | 0.008302 | PASS |
| biomd0000000965 | 5 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000966 | 7 | PASS | 1.416 | 0.007567 | 19.61 | 0.01545 | 0.2749 | 0.001086 | PASS |
| biomd0000000967 | 4 | PASS | 1.361 | 0.007279 | 19.57 | 0.0127 | 0.2731 | 0.0008911 | PASS |
| biomd0000000968 | 10 | PASS | 1.539 | 0.007245 | 25.23 | 0.00959 | 0.2871 | 0.0009337 | PASS |
| biomd0000000973 | 2 | PASS | 1.486 | 0.002944 | 20.58 | 0.004991 | 0.2445 | 0.0006368 | PASS |
| biomd0000000975 | 19 | PASS | 5.092 | 1.022 | 31.3 | 0.7204 | 0.6535 | 0.007693 | PASS |
| biomd0000000979 | 5 | PASS | 1.39 | 0.005415 | 26.31 | 0.01406 | 0.2573 | 0.0009365 | PASS |
| biomd0000000985 | 7 | PASS | 1.783 | 0.009592 | 22.59 | 0.01795 | 0.3318 | 0.001178 | PASS |
| biomd0000000986 | 8 | PASS | 1.582 | 0.005461 | 24.31 | 0.008895 | 0.2825 | 0.001497 | PASS |
| biomd0000000987 | 9 | PASS | 1.348 | 0.005831 | 18.95 | 0.01228 | 0.2572 | 0.0008001 | PASS |
| biomd0000000989 | 23 | PASS | 3.98 | 0.4246 | 22.98 | 0.5708 | 0.5719 | 0.005293 | PASS |
| biomd0000000990 | 23 | PASS | 4.123 | 0.4231 | 23.02 | 0.574 | 0.4797 | 0.005414 | PASS |
| biomd0000000994 | 23 | DIFF: unattributed (checks disagree: third engine roadrunner (trajectories) -> bngsim; third engine copasi (trajectories) -> amici; third engine fd_roadrunner (sensitivities) -> bngsim) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000995 | 23 | DIFF: unattributed (checks disagree: third engine roadrunner (trajectories) -> bngsim; third engine copasi (trajectories) -> amici; third engine fd_roadrunner (sensitivities) -> bngsim) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000996 | 23 | DIFF: unattributed (checks disagree: third engine roadrunner (trajectories) -> bngsim; third engine copasi (trajectories) -> amici; third engine fd_roadrunner (sensitivities) -> bngsim) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000997 | 23 | PASS | 4.154 | 0.2596 | 22.85 | 0.3207 | 0.4769 | 0.00357 | PASS |
| biomd0000000998 | 23 | PASS | 4.092 | 0.3732 | 23.8 | 0.4102 | 0.5494 | 0.004694 | PASS |
| biomd0000000999 | 23 | PASS | 4.215 | 0.3908 | 23.24 | 0.4791 | 0.4863 | 0.004728 | PASS |
| biomd0000001000 | 23 | PASS | 4.242 | 0.4332 | 23.33 | 0.4457 | 0.5026 | 0.006111 | PASS |
| biomd0000001001 | 23 | PASS | 4.165 | 0.4191 | 23.62 | 0.4571 | 0.4927 | 0.006146 | PASS |
| biomd0000001002 | 23 | PASS | 4.264 | 0.4023 | 22.94 | 0.4286 | 0.5619 | 0.005628 | PASS |
| biomd0000001003 | 23 | PASS | 4.243 | 0.4273 | 23.01 | 0.4398 | 0.484 | 0.005662 | PASS |
| biomd0000001004 | 10 | PASS | 1.242 | 0.02468 | 19.56 | 0.04654 | 0.3142 | 0.001749 | PASS |
| biomd0000001005 | 41 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001006 | 10 | UNSUPPORTED (amici, bngsim: SBMLException: Events with execution delays are currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000001007 | 4 | PASS | 2.923 | 0.2801 | 25.89 | 0.2113 | 0.3582 | 0.007967 | PASS |
| biomd0000001009 | 6 | PASS | 3.338 | 0.163 | 26.11 | 0.1523 | 0.3419 | 0.005225 | PASS |
| biomd0000001010 | 3 | PASS | 2.753 | 0.08738 | 25.01 | 0.07502 | 0.3821 | 0.004191 | PASS |
| biomd0000001011 | 3 | PASS | 1.583 | 0.008024 | 23.17 | 0.02011 | 0.2908 | 0.00158 | PASS |
| biomd0000001012 | 4 | PASS | 1.689 | 0.0311 | 22.79 | 0.07652 | 0.3123 | 0.003635 | PASS |
| biomd0000001013 | 2 | PASS | 1.546 | 0.005242 | 19.74 | 0.01273 | 0.2477 | 0.0008981 | PASS |
| biomd0000001014 | 5 | PASS | 1.695 | 0.02813 | 20.81 | 0.07069 | 0.2883 | 0.002324 | PASS |
| biomd0000001015 | 6 | PASS | 1.906 | 0.02746 | 21.48 | 0.05674 | 0.3309 | 0.001496 | PASS |
| biomd0000001016 | 8 | PASS | 1.459 | 0.02996 | 27.08 | 0.07426 | 0.3154 | 0.002261 | PASS |
| biomd0000001017 | 13 | PASS | 1.641 | 0.02558 | 25.32 | 0.06118 | 0.3265 | 0.001315 | PASS |
| biomd0000001018 | 22 | PASS | 2.093 | 0.06261 | 26.78 | 0.142 | 0.4783 | 0.002109 | PASS |
| biomd0000001019 | 3 | REFERENCE_FAILED (amici: SBMLException: Event event1 has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001020 | 3 | REFERENCE_FAILED (amici: SBMLException: Event event1 has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001021 | 7 | PASS | 1.646 | 0.0163 | 19.94 | 0.03044 | 0.2748 | 0.001559 | PASS |
| biomd0000001022 | 4 | PASS | 1.486 | 0.01603 | 19.54 | 0.03136 | 0.2846 | 0.001986 | PASS |
| biomd0000001023 | 3 | PASS | 1.545 | 0.007214 | 19.73 | 0.01146 | 0.2891 | 0.0006919 | PASS |
| biomd0000001024 | 2 | PASS | 1.382 | 0.0165 | 20.25 | 0.04118 | 0.2412 | 0.003189 | PASS |
| biomd0000001025 | 4 | PASS | 2.183 | 0.0282 | 28.99 | 0.03616 | 0.3305 | 0.003042 | PASS |
| biomd0000001026 | 1 | PASS | 1.538 | 0.004043 | 26.56 | 0.01332 | 0.2655 | 0.001288 | PASS |
| biomd0000001027 | 20 | PASS | 3.755 | 0.1415 | 31.45 | 0.2929 | 0.4517 | 0.005943 | PASS |
| biomd0000001028 | 21 | PASS | 4.179 | 0.1038 | 32.51 | 0.212 | 0.4881 | 0.005335 | PASS |
| biomd0000001029 | 21 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001030 | 3 | PASS | 1.646 | 0.004759 | 25.24 | 0.01454 | 0.412 | 0.001127 | PASS |
| biomd0000001031 | 3 | PASS | 1.538 | 0.00456 | 20.97 | 0.01136 | 0.2655 | 0.001174 | PASS |
| biomd0000001032 | 4 | PASS | 1.518 | 0.007673 | 22.42 | 0.01493 | 0.2948 | 0.002288 | PASS |
| biomd0000001033 | 6 | PASS | 2.04 | 0.1346 | 19.72 | 0.2091 | 0.3505 | 0.003196 | PASS |
| biomd0000001034 | 4 | PASS | 1.543 | 0.00914 | 20.98 | 0.02044 | 0.2857 | 0.0009614 | PASS |
| biomd0000001035 | 4 | PASS | 1.61 | 0.01232 | 19.52 | 0.02933 | 0.2744 | 0.001146 | PASS |
| biomd0000001036 | 3 | PASS | 1.637 | 0.01925 | 19.88 | 0.04943 | 0.2751 | 0.001602 | PASS |
| biomd0000001037 | 2 | PASS | 1.32 | 0.004724 | 20.91 | 0.006759 | 0.245 | 0.0009892 | PASS |
| biomd0000001038 | 3 | PASS | 1.498 | 0.01103 | 20.34 | 0.02491 | 0.2548 | 0.001108 | PASS |
| biomd0000001039 | 20 | PASS | 3.622 | 0.199 | 32.26 | 0.3868 | 0.4503 | 0.006427 | PASS |
| biomd0000001040 | 1 | PASS | 1.683 | 0.002333 | 26.9 | 0.007501 | 0.2861 | 0.000909 | PASS |
| biomd0000001041 | 4 | PASS | 1.866 | 0.01415 | 20.98 | 0.02619 | 0.3244 | 0.001375 | PASS |
| biomd0000001042 | 6 | PASS | 3.029 | 0.2211 | 22.51 | 0.1514 | 0.3425 | 0.002613 | PASS |
| biomd0000001043 | 4 | PASS | 1.49 | 0.01201 | 23.56 | 0.02521 | 0.2813 | 0.002702 | PASS |
| biomd0000001044 | 30 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001047 | 4 | PASS | 2.22 | 0.007825 | 21.65 | 0.01538 | 0.3386 | 0.0014 | PASS |
| biomd0000001048 | 3 | PASS | 1.549 | 0.009142 | 19.86 | 0.0223 | 0.2576 | 0.0009881 | PASS |
| biomd0000001052 | 3 | PASS | 1.614 | 0.007585 | 19.63 | 0.01088 | 0.3256 | 0.0006959 | PASS |
| biomd0000001053 | 6 | PASS | 1.498 | 0.03844 | 19.75 | 0.06791 | 0.2726 | 0.002867 | PASS |
| biomd0000001054 | 7 | PASS | 0.3752 | 0.01261 | 19.67 | 0.0353 | 0.293 | 0.001326 | PASS |
| biomd0000001055 | 19 | PASS | 2.523 | 0.04849 | 20.48 | 0.06892 | 0.4781 | 0.001913 | PASS |
| biomd0000001056 | 3 | PASS | 1.379 | 0.007948 | 22.03 | 0.01856 | 0.2459 | 0.001248 | PASS |
| biomd0000001057 | 2 | PASS | 1.375 | 0.008059 | 19.22 | 0.01703 | 0.2289 | 0.001086 | PASS |
| biomd0000001058 | 10 | PASS | 5.207 | 0.4775 | 23.98 | 0.4265 | 0.6965 | 0.007094 | PASS |
| biomd0000001059 | 10 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'cascade__1' has a st) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000001060 | 2 | PASS | 2.62 | 0.06065 | 23.79 | 0.0432 | 0.2076 | 0.001692 | PASS |
| biomd0000001065 | 148 | PASS | 37.12 | 31.77 | 73.18 | 3.932 | 6.978 | 0.04784 | PASS |
| biomd0000001072 | 6 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000001077 | 15 | PASS | 2.731 | 0.05109 | 27.83 | 0.1035 | 0.3635 | 0.001643 | PASS |

Structure not shown on 28 of 992 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

