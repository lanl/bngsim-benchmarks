## amici-sens-sbml: BNGsim vs AMICI: full forward sensitivities on BioModels SBML

992 of 992 models have a correctness result: BAD_TEST 33, DIFF 20, PASS 801, REFERENCE_FAILED 93, TIMEOUT 6, UNSUPPORTED 39.
DIFF attributions by the sweep's checks: attributed: amici 5, attributed: bngsim 3, unattributed 12.
amici refuted by other engines (REFERENCE_FAILED): 10.
Timed where both agreed: 792 models.
- other/bngsim warm solve, geometric mean 1.52 (95% CI 1.46-1.59; 792 models)
- other/bngsim pre-simulation, geometric mean 9.7 (95% CI 9.33-10.1; 792 models)
- other_ode/bngsim_ode warm solve, geometric mean 2.09 (95% CI 2.03-2.14; 791 models)

| model | species | finding | bngsim pre-sim s | bngsim solve s | other pre-sim s | other solve s | bngsim_ode pre-sim s | bngsim_ode solve s | timing |
|---|---:|---|---:|---:|---:|---:|---:|---:|---|
| biomd0000000001 | 12 | PASS | 1.804 | 0.03613 | 25.93 | 0.108 | 0.3855 | 0.001747 | PASS |
| biomd0000000002 | 13 | PASS | 0.6235 | 0.04204 | 21.9 | 0.07521 | 0.4021 | 0.001703 | PASS |
| biomd0000000003 | 3 | PASS | 1.796 | 0.0116 | 22.92 | 0.02283 | 0.322 | 0.001288 | PASS |
| biomd0000000004 | 5 | PASS | 1.685 | 0.01198 | 22.12 | 0.02677 | 0.3079 | 0.001344 | PASS |
| biomd0000000005 | 9 | PASS | 1.523 | 0.03196 | 26.47 | 0.06555 | 0.2864 | 0.003356 | PASS |
| biomd0000000006 | 4 | PASS | 1.562 | 0.005376 | 28.56 | 0.02364 | 0.2446 | 0.001524 | PASS |
| biomd0000000007 | 22 | UNSUPPORTED (amici, bngsim: SBMLException: Events with execution delays are currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000008 | 5 | PASS | 1.861 | 0.01665 | 20.79 | 0.03411 | 0.329 | 0.001241 | PASS |
| biomd0000000009 | 26 | PASS | 1.74 | 0.05406 | 21.21 | 0.0835 | 0.3867 | 0.002114 | PASS |
| biomd0000000010 | 8 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000011 | 22 | PASS | 2.254 | 0.04214 | 20.7 | 0.08117 | 0.4165 | 0.001673 | PASS |
| biomd0000000012 | 6 | PASS | 2.734 | 0.01668 | 22.46 | 0.02372 | 0.2406 | 0.001485 | PASS |
| biomd0000000013 | 27 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000014 | 86 | PASS | 11.19 | 2.031 | 25.67 | 2.51 | 2.283 | 0.005941 | PASS |
| biomd0000000015 | 18 | PASS | 5.89 | 1.773 | 27.16 | 0.3939 | 0.6252 | 0.005201 | PASS |
| biomd0000000016 | 7 | PASS | 2.14 | 0.02341 | 25.55 | 0.03287 | 0.3076 | 0.001467 | PASS |
| biomd0000000017 | 19 | PASS | 5.726 | 0.4064 | 29.37 | 0.2959 | 0.627 | 0.003508 | PASS |
| biomd0000000018 | 33 | PASS | 5.181 | 0.493 | 31.76 | 0.4792 | 0.7285 | 0.002939 | PASS |
| biomd0000000019 | 100 | PASS | 8.844 | 2.85 | 32.76 | 5.237 | 1.703 | 0.01932 | PASS |
| biomd0000000020 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000021 | 10 | PASS | 3.061 | 0.1007 | 21.05 | 0.1 | 0.2908 | 0.002228 | PASS |
| biomd0000000022 | 13 | PASS | 3.988 | 0.2465 | 27.57 | 0.1412 | 0.4724 | 0.002565 | PASS |
| biomd0000000023 | 13 | PASS | 3.96 | 0.09402 | 33.32 | 0.1082 | 0.4131 | 0.001901 | PASS |
| biomd0000000026 | 11 | PASS | 1.58 | 0.01818 | 21.3 | 0.04124 | 0.3241 | 0.001455 | PASS |
| biomd0000000027 | 5 | PASS | 1.829 | 0.007318 | 25.91 | 0.01653 | 0.4189 | 0.001053 | PASS |
| biomd0000000028 | 16 | PASS | 0.6725 | 0.04693 | 20.9 | 0.08297 | 0.3855 | 0.001955 | PASS |
| biomd0000000029 | 6 | PASS | 2.964 | 0.01552 | 27.94 | 0.02569 | 0.3834 | 0.001074 | PASS |
| biomd0000000030 | 18 | PASS | 0.6711 | 0.05741 | 21.31 | 0.1072 | 0.4063 | 0.002075 | PASS |
| biomd0000000031 | 6 | PASS | 1.984 | 0.01088 | 27.02 | 0.02603 | 0.3427 | 0.001542 | PASS |
| biomd0000000032 | 37 | PASS | 1.941 | 0.5259 | 26.28 | 0.8801 | 0.3396 | 0.007789 | PASS |
| biomd0000000033 | 32 | PASS | 3.081 | 0.2602 | 26.28 | 0.4838 | 0.3647 | 0.004804 | PASS |
| biomd0000000035 | 10 | PASS | 1.858 | 0.04624 | 25.21 | 0.09238 | 0.3153 | 0.002881 | PASS |
| biomd0000000036 | 3 | PASS | 1.867 | 0.01782 | 24.62 | 0.02518 | 0.2966 | 0.001462 | PASS |
| biomd0000000037 | 12 | PASS | 1.509 | 0.01493 | 26.13 | 0.0399 | 0.3012 | 0.001519 | PASS |
| biomd0000000038 | 17 | PASS | 1.871 | 0.04413 | 26.47 | 0.06393 | 0.3377 | 0.002369 | PASS |
| biomd0000000039 | 5 | PASS | 1.911 | 0.03026 | 22.32 | 0.07037 | 0.3975 | 0.00189 | PASS |
| biomd0000000040 | 5 | REFERENCE_FAILED (amici: SBMLException: StoichiometryMath is currently not supported for species references.) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000041 | 10 | PASS | 2.983 | 0.06417 | 20.3 | 0.08841 | 0.2963 | 0.002382 | PASS |
| biomd0000000042 | 15 | PASS | 2.452 | 1.048 | 20.52 | 1.23 | 0.298 | 0.01605 | PASS |
| biomd0000000043 | 5 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000044 | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000045 | 4 | PASS | 1.947 | 0.01351 | 21.36 | 0.03408 | 0.4365 | 0.001405 | PASS |
| biomd0000000046 | 16 | PASS | 1.546 | 0.01402 | 25.51 | 0.03787 | 0.3343 | 0.001205 | PASS |
| biomd0000000047 | 2 | PASS | 2.223 | 0.01214 | 25.05 | 0.02336 | 0.3971 | 0.001275 | PASS |
| biomd0000000048 | 23 | PASS | 2.003 | 0.1195 | 19.9 | 0.1976 | 0.46 | 0.002501 | PASS |
| biomd0000000049 | 99 | PASS | 5.132 | 2.288 | 28.38 | 2.583 | 1.551 | 0.005138 | PASS |
| biomd0000000050 | 14 | PASS | 1.793 | 0.01806 | 21.32 | 0.04715 | 0.3072 | 0.001653 | PASS |
| biomd0000000051 | 18 | PASS | 9.162 | 3.37 | 28.04 | 0.7298 | 1.074 | 0.00675 | PASS |
| biomd0000000052 | 11 | PASS | 1.695 | 0.008185 | 21.56 | 0.02329 | 0.3091 | 0.001105 | PASS |
| biomd0000000053 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000054 | 3 | PASS | 2.441 | 0.01814 | 22.17 | 0.01747 | 0.3892 | 0.001435 | PASS |
| biomd0000000055 | 13 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000056 | 54 | PASS | 14.36 | 1.746 | 29.11 | 1.081 | 1.719 | 0.008565 | PASS |
| biomd0000000057 | 6 | PASS | 2.129 | 0.02831 | 22.12 | 0.05414 | 0.3606 | 0.001562 | PASS |
| biomd0000000058 | 4 | PASS | 2.766 | 0.03447 | 22.81 | 0.08352 | 0.2733 | 0.001614 | PASS |
| biomd0000000059 | 6 | PASS | 9.867 | 0.1854 | 26.68 | 0.1146 | 0.8938 | 0.002001 | PASS |
| biomd0000000060 | 4 | PASS | 1.729 | 0.01654 | 21.92 | 0.03231 | 0.3015 | 0.001889 | PASS |
| biomd0000000061 | 25 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000062 | 4 | PASS | 2.132 | 0.01507 | 21.75 | 0.023 | 0.2988 | 0.001309 | PASS |
| biomd0000000063 | 9 | PASS | 11.27 | 0.8777 | 52.16 | 0.1537 | 1.015 | 0.003696 | PASS |
| biomd0000000064 | 26 | PASS | 12.18 | 1.231 | 34.53 | 0.8963 | 1.769 | 0.007021 | PASS |
| biomd0000000065 | 9 | PASS | 2.352 | 0.03039 | 28.16 | 0.04687 | 0.4095 | 0.001535 | PASS |
| biomd0000000066 | 11 | PASS | 4.635 | 0.2706 | 21.83 | 0.1256 | 0.4474 | 0.002075 | PASS |
| biomd0000000067 | 8 | PASS | 2.383 | 0.04531 | 26.45 | 0.06085 | 0.3665 | 0.002048 | PASS |
| biomd0000000068 | 9 | PASS | 1.874 | 0.007904 | 25.83 | 0.01253 | 0.2901 | 0.001107 | PASS |
| biomd0000000069 | 10 | PASS | 1.746 | 0.01318 | 22.18 | 0.03025 | 0.3274 | 0.001209 | PASS |
| biomd0000000070 | 45 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000071 | 27 | PASS | 14.35 | 0.6914 | 30.83 | 0.3957 | 2.62 | 0.003332 | PASS |
| biomd0000000072 | 7 | PASS | 0.3651 | 0.01511 | 20.55 | 0.03896 | 0.3232 | 0.002119 | PASS |
| biomd0000000073 | 16 | PASS | 4.173 | 0.3159 | 21 | 0.2259 | 0.4107 | 0.003008 | PASS |
| biomd0000000074 | 19 | PASS | 4.481 | 0.3539 | 19.88 | 0.2669 | 0.4522 | 0.002785 | PASS |
| biomd0000000075 | 13 | DIFF: unattributed (no check decided) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000076 | 3 | PASS | 1.95 | 0.009476 | 25.77 | 0.02353 | 0.2662 | 0.001096 | PASS |
| biomd0000000077 | 8 | REFERENCE_FAILED: amici refuted by copasi, roadrunner, fd_roadrunner |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000078 | 16 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000079 | 3 | PASS | 1.77 | 0.0136 | 21.51 | 0.02839 | 0.2898 | 0.0013 | PASS |
| biomd0000000080 | 10 | PASS | 0.3889 | 0.01072 | 21.91 | 0.01867 | 0.2914 | 0.001391 | PASS |
| biomd0000000081 | 23 | PASS | 3.107 | 0.1161 | 29.39 | 0.178 | 0.3884 | 0.00389 | PASS |
| biomd0000000082 | 10 | PASS | 0.4299 | 0.01032 | 21.7 | 0.03065 | 0.3576 | 0.001498 | PASS |
| biomd0000000083 | 19 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000084 | 8 | PASS | 2.137 | 0.01937 | 21.04 | 0.03975 | 0.3494 | 0.001398 | PASS |
| biomd0000000085 | 17 | PASS | 1.857 | 0.04328 | 21.44 | 0.08018 | 0.4127 | 0.001916 | PASS |
| biomd0000000086 | 17 | PASS | 2.041 | 0.06543 | 21.23 | 0.1199 | 0.4983 | 0.002031 | PASS |
| biomd0000000087 | 55 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'G2MRecoveryCompleted) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000088 | 105 | PASS | 5.415 | 3.078 | 33.23 | 4.091 | 1.313 | 0.008483 | PASS |
| biomd0000000089 | 16 | PASS | 4.46 | 0.546 | 22.06 | 0.2441 | 0.4222 | 0.004153 | PASS |
| biomd0000000090 | 26 | PASS | 2.712 | 0.18 | 25.7 | 0.0894 | 0.3178 | 0.002877 | PASS |
| biomd0000000091 | 16 | PASS | 2.194 | 0.0451 | 25.03 | 0.1043 | 0.3864 | 0.00235 | PASS |
| biomd0000000092 | 4 | PASS | 0.3361 | 0.002295 | 21.47 | 0.01031 | 0.3121 | 0.0008791 | PASS |
| biomd0000000093 | 34 | PASS | 3.256 | 0.203 | 26.2 | 0.3148 | 0.4989 | 0.002649 | PASS |
| biomd0000000094 | 34 | PASS | 3.393 | 0.1881 | 26.72 | 0.3036 | 0.4875 | 0.002753 | PASS |
| biomd0000000095 | 19 | PASS | 4.422 | 0.7825 | 26.53 | 0.289 | 0.4997 | 0.004256 | PASS |
| biomd0000000096 | 19 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_0000002' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000097 | 19 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_0000002' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000098 | 2 | PASS | 2.43 | 0.2333 | 21.7 | 0.1244 | 0.3338 | 0.003875 | PASS |
| biomd0000000099 | 7 | PASS | 0.4265 | 0.01687 | 22.49 | 0.02874 | 0.3002 | 0.001276 | PASS |
| biomd0000000100 | 5 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000101 | 6 | PASS | 1.565 | 0.006381 | 24.32 | 0.01504 | 0.3071 | 0.001164 | PASS |
| biomd0000000102 | 13 | PASS | 1.773 | 0.03885 | 20.89 | 0.08871 | 0.4234 | 0.001442 | PASS |
| biomd0000000103 | 17 | PASS | 2.606 | 0.05993 | 22.6 | 0.1291 | 0.5462 | 0.001818 | PASS |
| biomd0000000104 | 6 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000105 | 39 | PASS | 4.748 | 0.04157 | 25.85 | 0.08087 | 0.7774 | 0.002087 | PASS |
| biomd0000000106 | 25 | PASS | 3.978 | 0.2743 | 29.21 | 0.361 | 0.4746 | 0.004131 | PASS |
| biomd0000000107 | 14 | PASS | 2.556 | 0.06195 | 21.8 | 0.0726 | 0.4534 | 0.002202 | PASS |
| biomd0000000108 | 9 | PASS | 1.535 | 0.01098 | 26.3 | 0.03564 | 0.3182 | 0.001291 | PASS |
| biomd0000000109 | 57 | PASS | 3.107 | 0.2612 | 26.5 | 0.4219 | 0.7918 | 0.003895 | PASS |
| biomd0000000110 | 15 | PASS | 1.952 | 0.08621 | 24.96 | 0.1257 | 0.3964 | 0.002534 | PASS |
| biomd0000000111 | 10 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_0000001' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000112 | 10 | PASS | 1.906 | 0.01759 | 21.23 | 0.03777 | 0.3394 | 0.00155 | PASS |
| biomd0000000113 | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000114 | 2 | PASS | 1.802 | 0.01839 | 22.51 | 0.02285 | 0.2722 | 0.00176 | PASS |
| biomd0000000115 | 2 | PASS | 1.883 | 0.02076 | 21.42 | 0.02333 | 0.2974 | 0.00159 | PASS |
| biomd0000000116 | 6 | PASS | 2.03 | 0.01682 | 20.95 | 0.03343 | 0.3582 | 0.001017 | PASS |
| biomd0000000117 | 2 | DIFF: unattributed (no check decided) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000118 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000119 | 1 | PASS | 3.774 | 0.1179 | 26.75 | 0.08881 | 0.3486 | 0.001935 | PASS |
| biomd0000000120 | 5 | PASS | 1.742 | 0.009695 | 24.76 | 0.02503 | 0.3288 | 0.001674 | PASS |
| biomd0000000121 | 6 | PASS | 2.148 | 0.0108 | 27.06 | 0.01278 | 0.4109 | 0.001666 | PASS |
| biomd0000000122 | 14 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_0000001' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000123 | 14 | PASS | 1.853 | 0.02572 | 19.84 | 0.0501 | 0.395 | 0.001479 | PASS |
| biomd0000000124 | 2 | PASS | 2.937 | 0.03967 | 27.68 | 0.04768 | 0.3325 | 0.001439 | PASS |
| biomd0000000125 | 5 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000126 | 9 | PASS |  |  |  |  | 1.727 | 0.001825 | PASS |
| biomd0000000127 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000128 | 3 | PASS | 2.709 | 0.02594 | 28.65 | 0.05049 | 0.4822 | 0.001376 | PASS |
| biomd0000000129 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000130 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000131 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000132 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000133 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000134 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000135 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000136 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000137 | 21 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000138 | 1 | PASS | 2.318 | 0.01882 | 24.73 | 0.03237 | 0.3905 | 0.001081 | PASS |
| biomd0000000139 | 24 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_0000001' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000140 | 24 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_0000001' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000141 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000142 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000143 | 20 | PASS | 2.182 | 0.07245 | 21.44 | 0.1211 | 0.41 | 0.002891 | PASS |
| biomd0000000144 | 18 | PASS | 3.725 | 0.1637 | 28.13 | 0.1659 | 0.4942 | 0.005173 | PASS |
| biomd0000000145 | 7 | PASS | 2.855 | 0.07569 | 21.89 | 0.04753 | 0.2791 | 0.0019 | PASS |
| biomd0000000146 | 36 | PASS | 3.836 | 0.3882 | 27.2 | 0.4797 | 0.5478 | 0.004848 | PASS |
| biomd0000000147 | 24 | PASS | 2.131 | 0.118 | 19.71 | 0.232 | 0.5076 | 0.002029 | PASS |
| biomd0000000148 | 7 | PASS | 2.837 | 0.02172 | 35.69 | 0.02192 | 0.2201 | 0.00229 | PASS |
| biomd0000000149 | 28 | PASS | 2.806 | 0.1712 | 23.45 | 0.2895 | 0.3676 | 0.002606 | PASS |
| biomd0000000150 | 4 | PASS | 1.439 | 0.005373 | 20.27 | 0.01575 | 0.3356 | 0.001586 | PASS |
| biomd0000000151 | 68 | PASS | 3.273 | 0.4988 | 26.52 | 0.68 | 0.6713 | 0.003027 | PASS |
| biomd0000000152 | 64 | PASS | 2.834 | 0.5555 | 35.69 | 0.741 | 0.713 | 0.003661 | PASS |
| biomd0000000153 | 75 | PASS | 3.253 | 0.8138 | 36.46 | 1.09 | 0.9065 | 0.003932 | PASS |
| biomd0000000154 | 2 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "delay" of type "<class 'sbmlmath.cfunction.Delay'>" as part of a : "d) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000155 | 2 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "delay" of type "<class 'sbmlmath.cfunction.Delay'>" as part of a : "d) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000156 | 3 | PASS | 1.488 | 0.005805 | 21.55 | 0.01535 | 0.3189 | 0.001157 | PASS |
| biomd0000000157 | 3 | PASS | 1.603 | 0.012 | 21.31 | 0.03002 | 0.2675 | 0.002463 | PASS |
| biomd0000000158 | 3 | PASS | 1.59 | 0.01572 | 26.81 | 0.02774 | 0.2923 | 0.002996 | PASS |
| biomd0000000159 | 3 | PASS | 1.512 | 0.004264 | 20.24 | 0.01278 | 0.3248 | 0.001007 | PASS |
| biomd0000000160 | 25 | PASS | 2.592 | 0.2228 | 25.78 | 0.2499 | 0.3273 | 0.003063 | PASS |
| biomd0000000161 | 46 | DIFF: unattributed (no check decided) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000162 | 32 | PASS | 8.74 | 1.86 | 39.8 | 2.068 | 1.156 | 0.006351 | PASS |
| biomd0000000163 | 16 | PASS | 2.05 | 0.02826 | 21.92 | 0.0494 | 0.4041 | 0.00185 | PASS |
| biomd0000000164 | 26 | PASS | 3.605 | 0.1521 | 31.05 | 0.1864 | 0.4807 | 0.003445 | PASS |
| biomd0000000165 | 37 | PASS | 2.86 | 0.1745 | 32.96 | 0.244 | 0.462 | 0.00341 | PASS |
| biomd0000000166 | 3 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000167 | 9 | PASS | 1.986 | 0.009415 | 29.47 | 0.02531 | 0.4021 | 0.001166 | PASS |
| biomd0000000168 | 7 | PASS | 1.81 | 0.01695 | 21.09 | 0.02957 | 0.3195 | 0.001264 | PASS |
| biomd0000000169 | 11 | PASS | 2.538 | 0.03827 | 21.57 | 0.06897 | 0.2681 | 0.001783 | PASS |
| biomd0000000170 | 7 | PASS | 2.065 | 0.04921 | 21.22 | 0.04345 | 0.3867 | 0.001565 | PASS |
| biomd0000000171 | 12 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000172 | 25 | PASS | 5.967 | 0.8906 | 34.26 | 0.896 | 0.6625 | 0.004538 | PASS |
| biomd0000000173 | 26 | PASS | 1.754 | 0.01716 | 28.37 | 0.05649 | 0.4834 | 0.001526 | PASS |
| biomd0000000174 | 4 | PASS | 2.4 | 0.01973 | 21.76 | 0.02609 | 0.3558 | 0.001174 | PASS |
| biomd0000000175 | 120 | PASS | 10.56 | 4.119 | 26.03 | 5.109 | 3.067 | 0.0121 | PASS |
| biomd0000000176 | 25 | PASS | 6.72 | 0.5247 | 34.82 | 0.567 | 0.6913 | 0.002821 | PASS |
| biomd0000000177 | 28 | PASS | 6.842 | 0.6619 | 36.31 | 0.7354 | 0.7379 | 0.004632 | PASS |
| biomd0000000178 | 6 | PASS | 1.467 | 0.004631 | 21.41 | 0.01711 | 0.3407 | 0.001456 | PASS |
| biomd0000000179 | 7 | PASS | 2.228 | 0.02766 | 23.94 | 0.02981 | 0.3271 | 0.00153 | PASS |
| biomd0000000180 | 8 | PASS | 2.671 | 0.04203 | 26.37 | 0.03647 | 0.277 | 0.001803 | PASS |
| biomd0000000181 | 6 | PASS | 3.37 | 0.05767 | 21.87 | 0.04651 | 0.2783 | 0.001436 | PASS |
| biomd0000000182 | 37 | PASS | 4.564 | 0.2153 | 27.46 | 0.3011 | 0.6378 | 0.003721 | PASS |
| biomd0000000183 | 67 | PASS | 11.21 | 0.3707 | 31.83 | 0.3503 | 3.311 | 0.02478 | PASS |
| biomd0000000184 | 3 | PASS | 2.821 | 0.09106 | 20.85 | 0.03689 | 0.2346 | 0.001846 | PASS |
| biomd0000000185 | 8 | PASS | 2.621 | 0.04095 | 22.56 | 0.0426 | 0.406 | 0.001968 | PASS |
| biomd0000000186 | 11 | PASS | 1.926 | 0.02105 | 24.81 | 0.0401 | 0.4264 | 0.001888 | PASS |
| biomd0000000187 | 11 | PASS | 1.764 | 0.01488 | 24.78 | 0.02731 | 0.385 | 0.00135 | PASS |
| biomd0000000188 | 20 | PASS | 1.909 | 0.02148 | 29.61 | 0.04903 | 0.3617 | 0.001396 | PASS |
| biomd0000000189 | 18 | PASS | 1.729 | 0.01543 | 30 | 0.0362 | 0.3219 | 0.001333 | PASS |
| biomd0000000190 | 11 | PASS | 3.497 | 0.1187 | 29.26 | 0.1311 | 0.4189 | 0.002319 | PASS |
| biomd0000000191 | 3 | PASS | 2.133 | 0.01301 | 25.54 | 0.0268 | 0.315 | 0.001148 | PASS |
| biomd0000000192 | 13 | PASS | 1.556 | 0.02475 | 24.83 | 0.03975 | 0.336 | 0.001838 | PASS |
| biomd0000000193 | 8 | PASS | 1.63 | 0.0077 | 25.36 | 0.01802 | 0.3429 | 0.001184 | PASS |
| biomd0000000194 | 5 | PASS | 1.433 | 0.004098 | 24.26 | 0.011 | 0.2795 | 0.001077 | PASS |
| biomd0000000195 | 11 | PASS | 6.127 | 0.1794 | 27.28 | 0.1361 | 0.7978 | 0.004151 | PASS |
| biomd0000000197 | 7 | PASS | 1.846 | 0.009378 | 20.65 | 0.02159 | 0.3373 | 0.001258 | PASS |
| biomd0000000198 | 12 | PASS | 1.518 | 0.01813 | 25.44 | 0.03385 | 0.3022 | 0.001818 | PASS |
| biomd0000000199 | 15 | PASS | 1.529 | 0.01576 | 26.52 | 0.0297 | 0.2867 | 0.001655 | PASS |
| biomd0000000200 | 22 | PASS | 1.838 | 0.1054 | 26.41 | 0.1464 | 0.5018 | 0.002408 | PASS |
| biomd0000000201 | 26 | PASS | 4.216 | 0.4304 | 26.97 | 0.3544 | 0.4512 | 0.003534 | PASS |
| biomd0000000202 | 9 | PASS | 3.406 | 0.1351 | 26.23 | 0.1222 | 0.3428 | 0.002195 | PASS |
| biomd0000000203 | 12 | PASS | 3.016 | 0.03027 | 26.78 | 0.05689 | 0.4081 | 0.001399 | PASS |
| biomd0000000204 | 12 | PASS | 2.65 | 0.03005 | 28.92 | 0.0551 | 0.4342 | 0.001384 | PASS |
| biomd0000000205 | 194 | PASS | 3.413 | 7.749 | 23.8 | 7.852 | 2.25 | 0.01226 | PASS |
| biomd0000000206 | 9 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000207 | 6 | PASS | 2.384 | 0.0243 | 23.55 | 0.04732 | 0.346 | 0.001296 | PASS |
| biomd0000000208 | 6 | PASS | 1.924 | 0.0189 | 26.33 | 0.0459 | 0.3098 | 0.001816 | PASS |
| biomd0000000209 | 20 | PASS | 2.766 | 0.06695 | 26.78 | 0.1366 | 0.2979 | 0.001749 | PASS |
| biomd0000000210 | 18 | PASS | 2.673 | 0.04004 | 25.49 | 0.0674 | 0.408 | 0.001551 | PASS |
| biomd0000000211 | 27 | PASS | 4.841 | 1.041 | 28.86 | 0.9865 | 0.6139 | 0.006285 | PASS |
| biomd0000000212 | 31 | PASS | 4.49 | 0.2725 | 28.06 | 0.1701 | 0.4664 | 0.002777 | PASS |
| biomd0000000213 | 14 | PASS | 2.685 | 0.07207 | 24.99 | 0.08113 | 0.2801 | 0.001654 | PASS |
| biomd0000000214 | 16 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000215 | 7 | PASS | 2.397 | 0.01743 | 23.16 | 0.03612 | 0.5246 | 0.00139 | PASS |
| biomd0000000216 | 6 | PASS | 2.203 | 0.01718 | 21.03 | 0.02545 | 0.3903 | 0.001318 | PASS |
| biomd0000000217 | 22 | PASS | 14.03 | 1.85 | 64.14 | 1.005 | 1.389 | 0.004034 | PASS |
| biomd0000000218 | 13 | PASS | 4.014 | 0.2074 | 29.34 | 0.2846 | 0.4244 | 0.002743 | PASS |
| biomd0000000219 | 13 | PASS | 4 | 0.2732 | 26.89 | 0.2467 | 0.427 | 0.003003 | PASS |
| biomd0000000220 | 58 | PASS | 2.5 | 0.2306 | 22.92 | 0.3978 | 0.481 | 0.00239 | PASS |
| biomd0000000221 | 12 | PASS | 3.635 | 0.1428 | 28.67 | 0.194 | 0.3528 | 0.002594 | PASS |
| biomd0000000222 | 12 | PASS | 3.278 | 0.1514 | 27.73 | 0.1762 | 0.3543 | 0.002622 | PASS |
| biomd0000000223 | 86 | PASS | 6.816 | 1.536 | 27.31 | 1.574 | 1.607 | 0.005669 | PASS |
| biomd0000000224 | 4 | PASS | 1.919 | 0.01224 | 20.95 | 0.02833 | 0.3254 | 0.00131 | PASS |
| biomd0000000225 | 5 | PASS | 3.481 | 0.06896 | 28.9 | 0.03513 | 0.2629 | 0.001567 | PASS |
| biomd0000000226 | 24 | PASS | 2.06 | 0.02788 | 24.85 | 0.06355 | 0.4023 | 0.001336 | PASS |
| biomd0000000227 | 60 | PASS | 3.672 | 0.2802 | 28.04 | 0.3887 | 0.5395 | 0.002771 | PASS |
| biomd0000000228 | 9 | PASS | 2.5 | 0.03398 | 21.45 | 0.07127 | 0.4312 | 0.001307 | PASS |
| biomd0000000229 | 7 | PASS | 1.61 | 0.01344 | 21.06 | 0.02612 | 0.2956 | 0.001129 | PASS |
| biomd0000000230 | 26 | PASS | 2.929 | 0.09137 | 26.73 | 0.201 | 0.3845 | 0.001807 | PASS |
| biomd0000000231 | 6 | PASS | 1.748 | 0.006169 | 25.72 | 0.01687 | 0.3211 | 0.001074 | PASS |
| biomd0000000232 | 14 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000233 | 4 | PASS | 1.444 | 0.00454 | 26.16 | 0.01137 | 0.2509 | 0.001228 | PASS |
| biomd0000000234 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000235 | 622 | PASS |  |  |  |  |  |  | EXCEPTION |
| biomd0000000236 | 7 | PASS | 3.665 | 0.09887 | 30.17 | 0.04813 | 0.3088 | 0.001507 | PASS |
| biomd0000000237 | 26 | PASS | 2.413 | 0.1166 | 30.47 | 0.1836 | 0.3623 | 0.002742 | PASS |
| biomd0000000238 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000239 | 59 | PASS | 16.24 | 4.576 | 37.53 | 4.9 | 2.48 | 0.006203 | PASS |
| biomd0000000240 | 6 | PASS | 2.143 | 0.01072 | 22.67 | 0.02838 | 0.3254 | 0.001072 | PASS |
| biomd0000000241 | 5 | PASS | 1.5 | 0.02214 | 27.77 | 0.04027 | 0.2633 | 0.002872 | PASS |
| biomd0000000242 | 6 | PASS | 2.139 | 0.01984 | 21.84 | 0.0375 | 0.344 | 0.00123 | PASS |
| biomd0000000243 | 23 | PASS | 0.5473 | 0.04126 | 20.34 | 0.08149 | 0.3494 | 0.002363 | PASS |
| biomd0000000244 | 47 | PASS | 22.06 | 6.202 | 40.36 | 1.546 | 2.409 | 0.006989 | PASS |
| biomd0000000245 | 11 | PASS | 3.253 | 0.07251 | 31.64 | 0.09167 | 0.416 | 0.001831 | PASS |
| biomd0000000246 | 29 | TIMEOUT (amici, bngsim: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| biomd0000000247 | 31 | PASS | 19.44 | 3.194 | 78.96 | 1.36 | 2.01 | 0.01016 | PASS |
| biomd0000000248 | 9 | PASS | 6.046 | 0.2124 | 35.36 | 0.1677 | 0.4756 | 0.002582 | PASS |
| biomd0000000249 | 9 | PASS | 2.41 | 0.04148 | 25.89 | 0.07267 | 0.4237 | 0.003506 | PASS |
| biomd0000000250 | 49 | PASS | 4.956 | 1.045 | 27.1 | 0.7473 | 0.8533 | 0.003783 | PASS |
| biomd0000000251 | 10 | PASS | 2.282 | 0.04873 | 23.73 | 0.0545 | 0.3511 | 0.002264 | PASS |
| biomd0000000252 | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -99 (too much work: it used up its step budget for the whole run, AMIC) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000253 | 6 | PASS | 2.73 | 0.02994 | 25.24 | 0.04522 | 0.2435 | 0.001521 | PASS |
| biomd0000000254 | 4 | PASS | 1.683 | 0.006041 | 20.55 | 0.01622 | 0.2825 | 0.001443 | PASS |
| biomd0000000255 | 504 | PASS | 30.25 | 4.627 | 85.13 | 11.24 | 26.58 | 0.02077 | PASS |
| biomd0000000256 | 27 | PASS | 2.868 | 0.1977 | 26.71 | 0.2664 | 0.5562 | 0.004428 | PASS |
| biomd0000000257 | 11 | PASS | 1.772 | 0.02209 | 25.47 | 0.04394 | 0.333 | 0.001603 | PASS |
| biomd0000000258 | 3 | PASS | 1.949 | 0.01099 | 21.13 | 0.02622 | 0.3145 | 0.001558 | PASS |
| biomd0000000259 | 17 | PASS | 1.955 | 0.04585 | 20.85 | 0.08751 | 0.3371 | 0.001815 | PASS |
| biomd0000000260 | 17 | PASS | 1.93 | 0.04264 | 21.3 | 0.09242 | 0.3411 | 0.001727 | PASS |
| biomd0000000261 | 17 | PASS | 1.942 | 0.0407 | 22.08 | 0.08541 | 0.3375 | 0.001728 | PASS |
| biomd0000000262 | 11 | PASS | 1.58 | 0.01341 | 30.27 | 0.03237 | 0.3449 | 0.001249 | PASS |
| biomd0000000263 | 11 | PASS | 1.506 | 0.01069 | 29.99 | 0.0316 | 0.3485 | 0.001171 | PASS |
| biomd0000000264 | 14 | PASS | 1.882 | 0.0203 | 29.48 | 0.04288 | 0.3691 | 0.001454 | PASS |
| biomd0000000265 | 23 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'divisionEvent' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000266 | 8 | PASS |  |  |  |  | 2.02 | 0.001999 | PASS |
| biomd0000000267 | 4 | PASS | 1.369 | 0.002542 | 20.23 | 0.009236 | 0.3202 | 0.0009498 | PASS |
| biomd0000000268 | 44 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000269 | 18 | PASS | 2.301 | 0.05551 | 26.13 | 0.06918 | 0.4192 | 0.002066 | PASS |
| biomd0000000270 | 33 | PASS | 1.74 | 0.09442 | 25.91 | 0.197 | 0.4677 | 0.003647 | PASS |
| biomd0000000271 | 6 | PASS | 1.624 | 0.005375 | 21.59 | 0.01688 | 0.2781 | 0.001042 | PASS |
| biomd0000000272 | 6 | PASS | 1.953 | 0.004188 | 21.91 | 0.01494 | 0.2914 | 0.0009636 | PASS |
| biomd0000000273 | 19 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000274 | 3 | PASS | 1.608 | 0.005383 | 19.11 | 0.02445 | 0.2843 | 0.0009166 | PASS |
| biomd0000000275 | 5 | PASS | 2.127 | 0.02377 | 21.5 | 0.03488 | 0.3324 | 0.001423 | PASS |
| biomd0000000276 | 3 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000277 | 3 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000278 | 3 | PASS | 2.502 | 0.0151 | 27.66 | 0.03756 | 0.3384 | 0.001388 | PASS |
| biomd0000000279 | 3 | PASS | 2.798 | 0.01927 | 34.33 | 0.01967 | 0.2027 | 0.001488 | PASS |
| biomd0000000280 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000281 | 32 | PASS | 2.049 | 0.04558 | 25.48 | 0.07615 | 0.5085 | 0.002367 | PASS |
| biomd0000000282 | 6 | PASS | 1.409 | 0.004422 | 25.09 | 0.01259 | 0.2719 | 0.001314 | PASS |
| biomd0000000283 | 4 | PASS | 1.484 | 0.002599 | 21.43 | 0.008269 | 0.2535 | 0.001168 | PASS |
| biomd0000000284 | 9 | PASS |  |  |  |  | 0.3968 | 0.00114 | PASS |
| biomd0000000285 | 27 | UNSUPPORTED (bngsim: SensitivityRefusedForParametersError: Forward sensitivity is refused at t = 1.9766592110100249e-26 for the columns of ka) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000286 | 59 | PASS | 4.625 | 0.219 | 28.87 | 0.3706 | 0.7168 | 0.003483 | PASS |
| biomd0000000287 | 23 | PASS | 2.327 | 0.04107 | 30.53 | 0.1024 | 0.3874 | 0.001645 | PASS |
| biomd0000000288 | 19 | PASS | 3.829 | 0.197 |  |  | 0.4196 | 0.003271 | PASS (amici not timed: RuntimeError: AMICI simulation failed with status -10) |
| biomd0000000289 | 5 | PASS | 1.577 | 0.009014 | 24.96 | 0.02563 | 0.2814 | 0.001225 | PASS |
| biomd0000000290 | 5 | PASS | 1.767 | 0.01042 | 26.06 | 0.02824 | 0.2752 | 0.001235 | PASS |
| biomd0000000291 | 10 | PASS | 2.044 | 0.0127 | 27.39 | 0.02179 | 0.3867 | 0.001244 | PASS |
| biomd0000000292 | 6 | PASS | 1.488 | 0.005317 | 26.75 | 0.01305 | 0.2552 | 0.001114 | PASS |
| biomd0000000293 | 136 | PASS | 14.56 | 1.147 | 31.44 | 1.737 | 3.497 | 0.007787 | PASS |
| biomd0000000294 | 11 | PASS | 2.636 | 0.06605 | 25.78 | 0.09401 | 0.3196 | 0.003555 | PASS |
| biomd0000000295 | 5 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000296 | 7 | PASS | 1.706 | 0.009473 | 25.5 | 0.02029 | 0.3429 | 0.001175 | PASS |
| biomd0000000297 | 19 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_0000004' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000298 | 10 | PASS | 2.917 | 0.06954 | 22.11 | 0.07563 | 0.2716 | 0.001826 | PASS |
| biomd0000000299 | 3 | PASS | 1.542 | 0.0131 | 20.38 | 0.0172 | 0.2521 | 0.001333 | PASS |
| biomd0000000300 | 16 | PASS | 3.368 | 0.01358 | 26.08 | 0.01903 | 0.4351 | 0.001707 | PASS |
| biomd0000000301 | 8 | PASS | 2.272 | 0.04482 | 30.06 | 0.05003 | 0.5819 | 0.002625 | PASS |
| biomd0000000302 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000303 | 42 | PASS | 2.959 | 0.2639 | 25.13 | 0.4054 | 0.5176 | 0.002859 | PASS |
| biomd0000000304 | 5 | PASS | 2.76 | 0.02112 | 24.37 | 0.02509 | 0.3112 | 0.001106 | PASS |
| biomd0000000305 | 9 | PASS | 2.808 | 0.01493 | 27.95 | 0.0237 | 0.2693 | 0.00239 | PASS |
| biomd0000000306 | 5 | PASS | 1.893 | 0.007972 | 25.65 | 0.02488 | 0.3148 | 0.001443 | PASS |
| biomd0000000307 | 5 | PASS | 1.983 | 0.00498 | 26.52 | 0.01455 | 0.3162 | 0.001003 | PASS |
| biomd0000000308 | 6 | PASS | 1.771 | 0.005758 | 26.19 | 0.01679 | 0.316 | 0.0009674 | PASS |
| biomd0000000309 | 4 | PASS | 1.904 | 0.03808 | 24.97 | 0.01765 | 0.2776 | 0.001386 | PASS |
| biomd0000000310 | 4 | PASS | 1.918 | 0.004097 | 24.96 | 0.01213 | 0.3006 | 0.0009869 | PASS |
| biomd0000000311 | 4 | PASS | 1.993 | 0.004055 | 26.31 | 0.01198 | 0.2887 | 0.0009799 | PASS |
| biomd0000000312 | 3 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000313 | 16 | PASS | 2.094 | 0.02347 | 26.76 | 0.0575 | 0.3658 | 0.001667 | PASS |
| biomd0000000314 | 12 | PASS | 1.541 | 0.01462 | 26.49 | 0.02987 | 0.3137 | 0.001741 | PASS |
| biomd0000000315 | 20 | PASS | 1.965 | 0.0977 | 25.74 | 0.1533 | 0.4801 | 0.002467 | PASS |
| biomd0000000316 | 3 | PASS | 1.49 | 0.007246 | 26.65 | 0.01058 | 0.2604 | 0.003115 | PASS |
| biomd0000000317 | 4 | PASS | 1.626 | 0.01491 | 28.08 | 0.02283 | 0.2882 | 0.004462 | PASS |
| biomd0000000318 | 7 | REFERENCE_FAILED: amici refuted by copasi, roadrunner, fd_roadrunner |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000319 | 3 | PASS | 1.729 | 0.005314 | 22.07 | 0.01841 | 0.2965 | 0.0009602 | PASS |
| biomd0000000320 | 9 | PASS | 2.117 | 0.03203 | 22.45 | 0.05922 | 0.3427 | 0.001895 | PASS |
| biomd0000000321 | 3 | PASS | 1.651 | 0.008843 | 22.54 | 0.01771 | 0.2905 | 0.001347 | PASS |
| biomd0000000322 | 4 | PASS | 1.987 | 0.0182 | 21.6 | 0.02183 | 0.3039 | 0.001371 | PASS |
| biomd0000000323 | 3 | PASS | 2.184 | 0.01941 | 21.58 | 0.01819 | 0.297 | 0.001698 | PASS |
| biomd0000000324 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000325 | 6 | PASS | 1.37 | 0.007632 | 25.36 | 0.02592 | 0.2739 | 0.00102 | PASS |
| biomd0000000326 | 71 | PASS | 5.471 | 0.4155 | 28.12 | 0.5066 | 0.8684 | 0.004655 | PASS |
| biomd0000000327 | 8 | UNSUPPORTED (amici, bngsim: CalledProcessError: Command '['/vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.22.0/.pixi/envs/default/) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000328 | 18 | PASS | 2.97 | 0.06489 | 19.34 | 0.1026 | 0.3303 | 0.00215 | PASS |
| biomd0000000329 | 3 | PASS | 1.713 | 0.02981 | 21.44 | 0.05857 | 0.3176 | 0.002368 | PASS |
| biomd0000000330 | 5 | PASS | 2.056 | 0.01807 | 20.48 | 0.04013 | 0.3902 | 0.001337 | PASS |
| biomd0000000331 | 7 | PASS | 2.474 | 0.1116 | 19.25 | 0.154 | 0.3748 | 0.002952 | PASS |
| biomd0000000332 | 78 | PASS | 5.788 | 1.02 | 25.15 | 1.305 | 0.9511 | 0.00468 | PASS |
| biomd0000000333 | 54 | PASS | 3.874 | 0.4776 | 21.35 | 0.55 | 0.6335 | 0.003848 | PASS |
| biomd0000000334 | 74 | PASS | 5.679 | 0.9991 | 26.96 | 1.272 | 0.9026 | 0.00493 | PASS |
| biomd0000000335 | 34 | PASS | 1.826 | 0.076 | 20.78 | 0.1314 | 0.4791 | 0.001936 | PASS |
| biomd0000000336 | 18 | PASS | 1.865 | 0.04082 | 24.79 | 0.04625 | 0.4234 | 0.002932 | PASS |
| biomd0000000337 | 3 | PASS | 1.603 | 0.003971 | 24.66 | 0.008226 | 0.2598 | 0.0009368 | PASS |
| biomd0000000338 | 54 | DIFF: amici wrong (third engine roadrunner (trajectories), third engine copasi (trajectories)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000339 | 54 | DIFF: amici wrong (third engine roadrunner (trajectories), third engine copasi (trajectories)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000340 | 54 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000341 | 3 | PASS | 1.657 | 0.00607 | 20.27 | 0.01586 | 0.3818 | 0.000998 | PASS |
| biomd0000000342 | 21 | PASS | 2.431 | 0.06139 | 32.46 | 0.1108 | 0.5806 | 0.002611 | PASS |
| biomd0000000343 | 26 | PASS | 1.719 | 0.04235 | 25.16 | 0.05699 | 0.36 | 0.002745 | PASS |
| biomd0000000344 | 54 | PASS | 7.808 | 0.3655 | 32.39 | 0.5588 | 1.008 | 0.005581 | PASS |
| biomd0000000345 | 13 | PASS | 2.209 | 0.01942 | 28.04 | 0.06062 | 0.4704 | 0.001514 | PASS |
| biomd0000000346 | 2 | PASS | 1.526 | 0.005385 | 19.36 | 0.01206 | 0.2287 | 0.00122 | PASS |
| biomd0000000347 | 26 | PASS | 3.074 | 0.1115 | 27.86 | 0.1273 | 0.3821 | 0.002798 | PASS |
| biomd0000000348 | 7 | PASS | 8.913 | 0.3516 | 26.87 | 0.1292 | 0.8019 | 0.002035 | PASS |
| biomd0000000349 | 7 | PASS | 6.622 | 0.1891 | 26.88 | 0.1353 | 0.6346 | 0.002074 | PASS |
| biomd0000000350 | 14 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000351 | 6 | PASS | 2.492 | 0.02035 | 26.42 | 0.04635 | 0.4142 | 0.001278 | PASS |
| biomd0000000352 | 6 | PASS | 2.471 | 0.02067 | 22.01 | 0.03477 | 0.3449 | 0.001281 | PASS |
| biomd0000000353 | 28 | REFERENCE_FAILED (amici: CalledProcessError: Command '['/vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.22.0/.pixi/envs/default/) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000354 | 6 | PASS | 2.194 | 0.02853 | 25.27 | 0.06056 | 0.3828 | 0.001517 | PASS |
| biomd0000000355 | 9 | PASS | 2.656 | 0.04216 | 25.44 | 0.07813 | 0.3023 | 0.001705 | PASS |
| biomd0000000356 | 32 | PASS | 4.721 | 0.4454 | 24.84 | 0.4731 | 0.6353 | 0.003021 | PASS |
| biomd0000000357 | 9 | PASS | 0.4451 | 0.009221 | 21.96 | 0.02467 | 0.3725 | 0.001182 | PASS |
| biomd0000000358 | 12 | PASS | 1.532 | 0.04099 | 25.64 | 0.07641 | 0.3056 | 0.003144 | PASS |
| biomd0000000359 | 9 | PASS | 0.4759 | 0.01644 | 21.95 | 0.05049 | 0.3364 | 0.001661 | PASS |
| biomd0000000360 | 9 | PASS | 0.4663 | 0.01416 | 21.51 | 0.03719 | 0.38 | 0.001625 | PASS |
| biomd0000000361 | 8 | PASS | 0.4755 | 0.01228 | 21.44 | 0.03381 | 0.3567 | 0.001562 | PASS |
| biomd0000000362 | 34 | PASS | 1.94 | 0.08581 | 21.1 | 0.1451 | 0.5248 | 0.002084 | PASS |
| biomd0000000363 | 4 | PASS | 0.3142 | 0.00242 | 21.59 | 0.0101 | 0.2916 | 0.0008764 | PASS |
| biomd0000000364 | 14 | PASS | 0.4521 | 0.0213 | 23.58 | 0.05341 | 0.3153 | 0.001431 | PASS |
| biomd0000000365 | 30 | PASS | 0.8857 | 0.02097 | 21 | 0.03737 | 0.4965 | 0.002024 | PASS |
| biomd0000000366 | 12 | PASS | 1.768 | 0.01502 | 26.6 | 0.03431 | 0.322 | 0.001767 | PASS |
| biomd0000000367 | 3 | PASS | 1.566 | 0.00509 | 20 | 0.01144 | 0.2729 | 0.001031 | PASS |
| biomd0000000368 | 8 | PASS | 1.589 | 0.008296 | 18.78 | 0.01851 | 0.3085 | 0.001144 | PASS |
| biomd0000000369 | 7 | PASS | 1.694 | 0.01994 | 18.89 | 0.03917 | 0.3077 | 0.00224 | PASS |
| biomd0000000370 | 32 | REFERENCE_FAILED (amici: CalledProcessError: Command '['/vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.22.0/.pixi/envs/default/) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000371 | 3 | PASS | 1.98 | 0.009973 | 25.8 | 0.02206 | 0.3299 | 0.001006 | PASS |
| biomd0000000372 | 6 | PASS | 2.632 | 0.01976 | 25.14 | 0.03138 | 0.3942 | 0.001117 | PASS |
| biomd0000000373 | 7 | DIFF: unattributed (no check decided) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000374 | 5 | DIFF: unattributed (no check decided) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000375 | 5 | DIFF: bngsim wrong (third engine copasi (trajectories), tight tolerance (trajectories)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000376 | 11 | DIFF: unattributed (no check decided) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000377 | 4 | PASS | 2.161 | 1.122 | 25.49 | 1.046 | 0.2242 | 0.02641 | PASS |
| biomd0000000378 | 6 | PASS | 3.851 | 3.052 | 25.39 | 1.619 | 0.3606 | 0.02298 | PASS |
| biomd0000000379 | 12 | PASS | 2.899 | 0.05542 | 24.27 | 0.07715 | 0.2995 | 0.001721 | PASS |
| biomd0000000380 | 16 | PASS | 3.687 | 0.1275 | 28.03 | 0.125 | 0.378 | 0.001859 | PASS |
| biomd0000000381 | 5 | PASS | 1.729 | 0.02023 | 24.46 | 0.05092 | 0.2845 | 0.001702 | PASS |
| biomd0000000382 | 6 | PASS | 2.115 | 0.009942 | 23.52 | 0.01629 | 0.3432 | 0.001108 | PASS |
| biomd0000000383 | 6 | PASS | 2.352 | 0.01312 | 27.73 | 0.01583 | 0.4724 | 0.001318 | PASS |
| biomd0000000384 | 6 | PASS | 2.17 | 0.01523 | 25.45 | 0.02779 | 0.3851 | 0.001839 | PASS |
| biomd0000000385 | 6 | TIMEOUT (bngsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: load + codegen (sensitivity RHS))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| biomd0000000386 | 6 | PASS | 31 | 0.01063 | 33.02 | 0.0175 | 0.4906 | 0.001439 | PASS |
| biomd0000000387 | 7 | PASS | 3.835 | 0.03213 | 25.85 | 0.01928 | 0.6063 | 0.001449 | PASS |
| biomd0000000388 | 8 | PASS | 1.996 | 0.02038 | 27.51 | 0.03472 | 0.3476 | 0.001591 | PASS |
| biomd0000000389 | 22 | PASS | 1.7 | 0.0315 | 26.27 | 0.05609 | 0.4033 | 0.001817 | PASS |
| biomd0000000390 | 11 | PASS | 3.122 | 0.0329 | 27.46 | 0.04436 | 0.3202 | 0.001572 | PASS |
| biomd0000000391 | 22 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000392 | 53 | PASS | 10.56 | 1.961 | 36.76 | 1.283 | 2.78 | 0.008737 | PASS |
| biomd0000000393 | 58 | PASS | 23.16 | 3.53 | 37.36 | 3.623 | 4.47 | 0.01287 | PASS |
| biomd0000000394 | 23 | PASS | 2.775 | 0.08587 | 26.25 | 0.1177 | 0.3207 | 0.00236 | PASS |
| biomd0000000395 | 23 | PASS | 1.932 | 0.05176 | 26.53 | 0.09317 | 0.3881 | 0.002017 | PASS |
| biomd0000000396 | 36 | PASS | 4.025 | 0.1836 | 28.02 | 0.2377 | 0.4929 | 0.002927 | PASS |
| biomd0000000397 | 50 | PASS | 2.806 | 0.2276 | 26.08 | 0.337 | 0.4353 | 0.003256 | PASS |
| biomd0000000398 | 27 | PASS | 3.519 | 0.08687 | 27.89 | 0.1217 | 0.3799 | 0.00253 | PASS |
| biomd0000000399 | 100 | PASS | 8.96 | 2.817 | 32.14 | 5.564 | 1.705 | 0.02129 | PASS |
| biomd0000000400 | 13 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000401 | 3 | PASS | 3.228 | 0.01771 | 34.76 | 0.01726 | 0.2053 | 0.001922 | PASS |
| biomd0000000402 | 4 | PASS | 4.441 | 0.03463 | 42.21 | 0.03084 | 0.2691 | 0.002051 | PASS |
| biomd0000000403 | 4 | PASS | 4.478 | 0.03644 | 43.21 | 0.02948 | 0.2821 | 0.002249 | PASS |
| biomd0000000404 | 29 | PASS | 2.662 | 0.2226 | 30.29 | 0.5955 | 0.5257 | 0.004235 | PASS |
| biomd0000000405 | 6 | PASS | 1.332 | 0.01328 | 23.8 | 0.02615 | 0.2474 | 0.002116 | PASS |
| biomd0000000406 | 49 | PASS | 10.01 | 0.7567 | 27.71 | 0.5611 | 1.269 | 0.004779 | PASS |
| biomd0000000407 | 47 | PASS | 4.208 | 0.306 | 21.58 | 0.46 | 0.5893 | 0.002272 | PASS |
| biomd0000000408 | 10 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000409 | 24 | PASS | 3.64 | 0.1554 | 26.85 | 0.1924 | 0.3999 | 0.002845 | PASS |
| biomd0000000410 | 53 | PASS | 3.778 | 0.6757 | 23.09 | 0.7679 | 0.7757 | 0.002996 | PASS |
| biomd0000000411 | 10 | PASS | 3.847 | 0.24 | 27.24 | 0.1955 | 0.3778 | 0.004159 | PASS |
| biomd0000000412 | 79 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000413 | 5 | PASS | 1.486 | 0.006394 | 20.49 | 0.01842 | 0.3011 | 0.001032 | PASS |
| biomd0000000414 | 1 | PASS | 1.513 | 0.00339 | 20.96 | 0.01373 | 0.2407 | 0.001231 | PASS |
| biomd0000000415 | 10 | PASS | 1.69 | 0.006644 | 22.69 | 0.01715 | 0.3498 | 0.001154 | PASS |
| biomd0000000416 | 32 | PASS | 4.596 | 0.4234 | 21.98 | 0.4583 | 0.5295 | 0.006264 | PASS |
| biomd0000000417 | 1 | PASS | 3.108 | 0.01903 | 20.32 | 0.01248 | 0.1726 | 0.001048 | PASS |
| biomd0000000418 | 1 | PASS | 3.68 | 0.02013 | 21.16 | 0.01264 | 0.2833 | 0.001037 | PASS |
| biomd0000000419 | 3 | PASS | 7.579 | 0.08109 | 23.59 | 0.01724 | 0.918 | 0.001144 | PASS |
| biomd0000000420 | 2 | PASS | 5.125 | 0.04202 | 22.95 | 0.01588 | 0.4056 | 0.001098 | PASS |
| biomd0000000421 | 2 | PASS | 5.067 | 0.04384 | 19.8 | 0.01538 | 0.4059 | 0.00109 | PASS |
| biomd0000000422 | 37 | PASS | 2.589 | 0.1536 | 30.2 | 0.2355 | 0.3268 | 0.003486 | PASS |
| biomd0000000423 | 9 | PASS | 1.854 | 0.02781 | 21.71 | 0.0543 | 0.3244 | 0.001732 | PASS |
| biomd0000000424 | 55 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000425 | 1 | PASS | 1.501 | 0.00344 | 20.51 | 0.01021 | 0.2653 | 0.0009997 | PASS |
| biomd0000000426 | 34 | PASS | 13.64 | 3.51 | 48.01 | 2.253 | 1.513 | 0.005588 | PASS |
| biomd0000000427 | 21 | PASS | 4.714 | 0.4879 | 27.04 | 0.4082 | 0.4469 | 0.005028 | PASS |
| biomd0000000428 | 31 | PASS | 6.335 | 1.171 | 30.91 | 1.118 | 0.7076 | 0.006777 | PASS |
| biomd0000000429 | 15 | UNSUPPORTED (amici, bngsim: RuntimeError: UNSUPPORTED: the harness cannot compare species_1's amount from AMICI with BNGsim's concentration: its com) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000430 | 27 | PASS | 0.815 | 0.0727 | 20.29 | 0.141 | 0.452 | 0.002169 | PASS |
| biomd0000000431 | 27 | PASS | 0.8296 | 0.1057 | 21.62 | 0.1923 | 0.4498 | 0.002487 | PASS |
| biomd0000000432 | 11 | PASS | 2.967 | 0.05175 | 26.99 | 0.05683 | 0.4262 | 0.001538 | PASS |
| biomd0000000433 | 11 | PASS | 3.567 | 0.04857 | 28.24 | 0.08577 | 0.4347 | 0.001452 | PASS |
| biomd0000000434 | 34 | PASS | 2.843 | 0.2133 | 25.96 | 0.213 | 0.3636 | 0.003205 | PASS |
| biomd0000000435 | 4 | PASS | 2.708 | 0.1249 | 21.16 | 0.04454 | 0.278 | 0.001767 | PASS |
| biomd0000000436 | 13 | REFERENCE_FAILED: amici refuted by copasi, roadrunner, fd_roadrunner |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000437 | 61 | UNSUPPORTED (amici, bngsim: SBMLException: AMICI does not support SBML elements or measurement channels with ID `time`. This can be fixed by renamin) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000438 | 10 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -43) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000439 | 20 | PASS | 0.461 | 0.06511 | 24.6 | 0.1163 | 0.3122 | 0.004021 | PASS |
| biomd0000000440 | 11 | PASS | 2.741 | 0.03061 | 26.83 | 0.05045 | 0.4537 | 0.001455 | PASS |
| biomd0000000441 | 11 | PASS | 2.751 | 0.02985 | 26.86 | 0.04526 | 0.4543 | 0.001413 | PASS |
| biomd0000000442 | 13 | PASS | 2.775 | 0.04307 | 27.91 | 0.06533 | 0.5686 | 0.001613 | PASS |
| biomd0000000443 | 19 | PASS | 3.704 | 0.1313 | 26.01 | 0.1462 | 0.3982 | 0.002554 | PASS |
| biomd0000000444 | 18 | PASS | 3.52 | 0.1223 | 27.66 | 0.1349 | 0.3879 | 0.002524 | PASS |
| biomd0000000445 | 32 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000446 | 27 | TIMEOUT (bngsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: first solve)) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| biomd0000000447 | 13 | PASS | 1.54 | 0.01837 | 19.95 | 0.04619 | 0.4102 | 0.001211 | PASS |
| biomd0000000448 | 27 | PASS | 3.236 | 0.3146 | 20.09 | 0.3407 | 0.3188 | 0.004123 | PASS |
| biomd0000000449 | 27 | PASS | 3.393 | 0.3053 | 22.05 | 0.3659 | 0.3281 | 0.004369 | PASS |
| biomd0000000450 | 53 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000451 | 94 | BAD_TEST (amici, bngsim: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000452 | 109 | PASS | 6.4 | 1.871 | 25.33 | 2.178 | 1.21 | 0.005078 | PASS |
| biomd0000000453 | 109 | PASS | 6.349 | 1.944 | 25.25 | 2.029 | 1.268 | 0.004918 | PASS |
| biomd0000000454 | 8 | PASS | 1.93 | 0.009371 | 25.55 | 0.0159 | 0.3237 | 0.0008978 | PASS |
| biomd0000000455 | 9 | PASS | 2.124 | 0.01065 | 26.45 | 0.01722 | 0.4274 | 0.0009132 | PASS |
| biomd0000000456 | 11 | PASS | 1.694 | 0.01142 | 24.85 | 0.02176 | 0.3241 | 0.0009954 | PASS |
| biomd0000000457 | 166 | PASS | 29.22 | 16.93 | 84.83 | 2.228 | 7.011 | 0.1924 | PASS |
| biomd0000000458 | 7 | PASS | 1.773 | 0.01248 | 25.3 | 0.02603 | 0.2982 | 0.001391 | PASS |
| biomd0000000459 | 4 | PASS | 1.217 | 0.006757 | 25.2 | 0.01779 | 0.2491 | 0.001137 | PASS |
| biomd0000000460 | 4 | PASS | 1.233 | 0.006783 | 26.34 | 0.01664 | 0.2491 | 0.001181 | PASS |
| biomd0000000461 | 4 | PASS | 1.59 | 0.00839 | 26.51 | 0.02822 | 0.3552 | 0.001399 | PASS |
| biomd0000000462 | 6 | PASS | 1.857 | 0.004404 | 27.6 | 0.01554 | 0.3723 | 0.0009096 | PASS |
| biomd0000000463 | 39 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000464 | 14 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000465 | 16 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000466 | 34 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000467 | 20 | PASS | 2.613 | 0.03825 | 26.89 | 0.06804 | 0.303 | 0.001634 | PASS |
| biomd0000000468 | 79 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000469 | 786 | REFERENCE_FAILED (amici: SBMLException: The SBML model contains features that are currently not supported by the AMICI SBML importer.) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000470 | 786 | TIMEOUT (amici, bngsim: SBMLException: The SBML model contains features that are currently not supported by the AMICI SBML importer.) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| biomd0000000471 | 657 | REFERENCE_FAILED (amici: SBMLException: The SBML model contains features that are currently not supported by the AMICI SBML importer.) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000472 | 657 | REFERENCE_FAILED (amici: SBMLException: The SBML model contains features that are currently not supported by the AMICI SBML importer.) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000473 | 713 | REFERENCE_FAILED (amici: SBMLException: The SBML model contains features that are currently not supported by the AMICI SBML importer.) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000474 | 133 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: first solve)) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000475 | 23 | PASS | 1.746 | 0.06305 | 21.01 | 0.1749 | 0.3965 | 0.003026 | PASS |
| biomd0000000476 | 16 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000477 | 43 | PASS | 4.599 | 0.3654 | 20.88 | 0.5681 | 0.4549 | 0.003465 | PASS |
| biomd0000000478 | 33 | PASS | 2.534 | 0.209 | 26.38 | 0.4442 | 0.4649 | 0.004218 | PASS |
| biomd0000000479 | 28 | PASS | 0.8585 | 0.2469 | 26.36 | 0.3169 | 0.4943 | 0.005828 | PASS |
| biomd0000000480 | 41 | PASS | 9.709 | 2.819 | 35.2 | 1.178 | 1.472 | 0.009903 | PASS |
| biomd0000000481 | 42 | PASS | 5.433 | 0.3542 | 34.84 | 0.4156 | 0.6445 | 0.004414 | PASS |
| biomd0000000482 | 23 | PASS | 3.237 | 0.1882 | 20.23 | 0.2937 | 0.3395 | 0.003221 | PASS |
| biomd0000000483 | 8 | PASS | 1.49 | 0.003904 | 19.78 | 0.01368 | 0.2868 | 0.0008435 | PASS |
| biomd0000000484 | 2 | PASS | 1.472 | 0.001964 | 20.25 | 0.006921 | 0.2247 | 0.0008749 | PASS |
| biomd0000000485 | 2 | PASS | 1.651 | 0.004795 | 21.21 | 0.01341 | 0.2734 | 0.00106 | PASS |
| biomd0000000486 | 2 | PASS | 1.525 | 0.002482 | 21.47 | 0.009294 | 0.299 | 0.001134 | PASS |
| biomd0000000487 | 6 | PASS | 1.493 | 0.003761 | 20.77 | 0.01766 | 0.3121 | 0.00113 | PASS |
| biomd0000000488 | 69 | PASS | 4.997 | 0.346 | 30.18 | 0.5521 | 0.7562 | 0.003523 | PASS |
| biomd0000000489 | 53 | PASS | 3.136 | 0.3013 | 26.98 | 0.6359 | 0.61 | 0.002512 | PASS |
| biomd0000000490 | 33 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000491 | 57 | PASS | 3.839 | 0.7651 | 21.44 | 1.037 | 0.6392 | 0.003011 | PASS |
| biomd0000000492 | 52 | PASS | 4.097 | 0.6997 | 22.74 | 1.003 | 0.6515 | 0.002863 | PASS |
| biomd0000000493 | 3 | UNSUPPORTED (amici, bngsim: SBMLException: Events with execution delays are currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000494 | 80 | PASS | 9.029 | 2.953 | 37.46 | 1.2 | 1.242 | 0.007706 | PASS |
| biomd0000000495 | 11 | PASS | 2.26 | 0.02944 | 25.53 | 0.06062 | 0.3655 | 0.001452 | PASS |
| biomd0000000496 | 295 | TIMEOUT (bngsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: first solve)) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| biomd0000000497 | 295 | TIMEOUT (bngsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: first solve)) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| biomd0000000499 | 26 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'parameter_2', read once at load for the initial v) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000502 | 21 | PASS | 4.066 | 0.1186 | 31.04 | 0.1334 | 0.5036 | 0.002297 | PASS |
| biomd0000000503 | 76 | PASS | 12.75 | 2.468 | 41.71 | 1.497 | 1.605 | 0.006959 | PASS |
| biomd0000000504 | 75 | PASS | 4.25 | 0.541 | 27.15 | 0.9235 | 0.6791 | 0.002759 | PASS |
| biomd0000000505 | 54 | PASS | 70.09 | 20.84 | 102.7 | 6.145 | 16.66 | 0.01993 | PASS |
| biomd0000000506 | 54 | PASS | 70.36 | 20.36 | 101.7 | 5.532 | 16.87 | 0.01844 | PASS |
| biomd0000000507 | 3 | PASS | 1.704 | 0.01087 | 24.71 | 0.01826 | 0.2702 | 0.001406 | PASS |
| biomd0000000508 | 16 | PASS | 3.486 | 0.1939 | 24.14 | 0.1859 | 0.318 | 0.003147 | PASS |
| biomd0000000509 | 16 | PASS | 3.546 | 0.3162 | 23.68 | 0.3126 | 0.3138 | 0.003816 | PASS |
| biomd0000000510 | 47 | PASS | 10.35 | 3.552 | 37.39 | 2.547 | 1.238 | 0.009444 | PASS |
| biomd0000000511 | 46 | PASS | 10.38 | 3.789 | 37.64 | 2.578 | 1.245 | 0.009894 | PASS |
| biomd0000000512 | 39 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000513 | 31 | PASS | 6.697 | 1.278 | 32.05 | 0.963 | 0.756 | 0.006504 | PASS |
| biomd0000000514 | 46 | PASS | 9.797 | 3.727 | 37.56 | 2.902 | 1.182 | 0.01016 | PASS |
| biomd0000000515 | 51 | PASS | 12.2 | 4.404 | 38.85 | 3.572 | 1.469 | 0.01016 | PASS |
| biomd0000000516 | 50 | PASS | 12.15 | 4.518 | 39.48 | 3.41 | 1.483 | 0.009827 | PASS |
| biomd0000000517 | 4 | PASS | 1.891 | 0.01187 | 22.03 | 0.02492 | 0.3525 | 0.0011 | PASS |
| biomd0000000518 | 4 | PASS | 1.883 | 0.01158 | 22.25 | 0.02524 | 0.3204 | 0.0009027 | PASS |
| biomd0000000519 | 3 | PASS | 1.695 | 0.005987 | 23.57 | 0.01532 | 0.2672 | 0.0008443 | PASS |
| biomd0000000520 | 3 | PASS | 1.764 | 0.008507 | 20.72 | 0.02517 | 0.3001 | 0.001225 | PASS |
| biomd0000000521 | 4 | PASS | 1.269 | 0.004711 | 21.46 | 0.01258 | 0.2643 | 0.001003 | PASS |
| biomd0000000522 | 16 | PASS | 3.049 | 0.1725 | 28.07 | 0.1325 | 0.2838 | 0.002763 | PASS |
| biomd0000000523 | 18 | PASS | 1.792 | 0.01353 | 26.37 | 0.03139 | 0.3631 | 0.001381 | PASS |
| biomd0000000524 | 18 | PASS | 1.99 | 0.01163 | 24.81 | 0.02938 | 0.39 | 0.001263 | PASS |
| biomd0000000525 | 18 | PASS | 1.984 | 0.01664 | 27.04 | 0.04072 | 0.418 | 0.001384 | PASS |
| biomd0000000526 | 18 | PASS | 2.039 | 0.01536 | 26.62 | 0.03762 | 0.4269 | 0.001299 | PASS |
| biomd0000000527 | 1 | UNSUPPORTED (bngsim: SimulationError: UNSUPPORTED: solver.branch_not_finite: Simulation failed: The right-hand side is not finite at t = 10 o) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000528 | 13 | PASS | 4.17 | 0.1016 | 25.68 | 0.09375 | 0.2791 | 0.002021 | PASS |
| biomd0000000529 | 13 | PASS | 6.53 | 0.3206 | 27 | 0.1265 | 0.3669 | 0.002633 | PASS |
| biomd0000000530 | 10 | PASS | 1.655 | 0.01647 | 26.5 | 0.03686 | 0.3423 | 0.001404 | PASS |
| biomd0000000533 | 11 | PASS | 1.929 | 0.01192 | 22.03 | 0.01779 | 0.3402 | 0.001722 | PASS |
| biomd0000000534 | 41 | PASS | 4.615 | 0.2727 | 26.81 | 0.2311 | 0.6919 | 0.004819 | PASS |
| biomd0000000535 | 42 | PASS | 4.168 | 0.2785 | 26.5 | 0.2692 | 0.6916 | 0.005673 | PASS |
| biomd0000000536 | 39 | PASS | 4.116 | 0.143 | 32.39 | 0.1625 | 0.6705 | 0.002834 | PASS |
| biomd0000000537 | 44 | PASS | 4.313 | 0.3795 | 26.32 | 0.4871 | 0.7152 | 0.008198 | PASS |
| biomd0000000538 | 3 | PASS | 1.406 | 0.002618 | 20.25 | 0.007932 | 0.2441 | 0.0011 | PASS |
| biomd0000000539 | 6 | PASS | 1.641 | 0.1633 | 21.54 | 0.2931 | 0.2639 | 0.01156 | PASS |
| biomd0000000540 | 22 | PASS | 2.529 | 0.02715 | 30.89 | 0.04435 | 0.4126 | 0.002841 | PASS |
| biomd0000000541 | 37 | PASS | 3.251 | 0.1274 | 31.12 | 0.161 | 0.378 | 0.003856 | PASS |
| biomd0000000542 | 45 | PASS | 4.895 | 1.129 | 27.97 | 1.434 | 0.7935 | 0.006998 | PASS |
| biomd0000000543 | 111 | PASS | 4.462 | 1.871 | 27.18 | 2.271 | 1.265 | 0.004589 | PASS |
| biomd0000000544 | 108 | PASS | 4.116 | 1.343 | 27.55 | 2.057 | 1.199 | 0.004494 | PASS |
| biomd0000000545 | 14 | PASS | 2.051 | 0.05298 | 24.34 | 0.09085 | 0.3435 | 0.002591 | PASS |
| biomd0000000546 | 3 | PASS | 1.555 | 0.005379 | 20.84 | 0.009288 | 0.2958 | 0.001254 | PASS |
| biomd0000000547 | 12 | UNSUPPORTED (amici, bngsim: CalledProcessError: Command '['/vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.22.0/.pixi/envs/default/) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000548 | 3 | PASS | 1.525 | 0.01886 | 18.76 | 0.03686 | 0.255 | 0.003411 | PASS |
| biomd0000000549 | 2 | PASS | 1.539 | 0.004502 | 22.33 | 0.01219 | 0.2825 | 0.0009976 | PASS |
| biomd0000000550 | 2 | PASS | 1.541 | 0.003471 | 19.12 | 0.009107 | 0.2487 | 0.0008292 | PASS |
| biomd0000000551 | 2 | PASS | 1.872 | 0.01419 | 25.43 | 0.03261 | 0.3016 | 0.001871 | PASS |
| biomd0000000552 | 3 | PASS | 1.473 | 0.006579 | 22.45 | 0.01539 | 0.2869 | 0.001744 | PASS |
| biomd0000000553 | 3 | PASS | 1.893 | 0.004298 | 20.36 | 0.01032 | 0.3205 | 0.001192 | PASS |
| biomd0000000554 | 51 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000556 | 6 | PASS | 2.628 | 0.008523 | 28.93 | 0.01015 | 0.2656 | 0.001024 | PASS |
| biomd0000000557 | 25 | PASS | 2.729 | 0.1303 | 23.75 | 0.211 | 0.3673 | 0.00329 | PASS |
| biomd0000000558 | 2 | PASS | 1.482 | 0.01045 | 26.29 | 0.05333 | 0.3137 | 0.001816 | PASS |
| biomd0000000559 | 90 | PASS | 3.906 | 0.1852 | 26.86 | 0.6723 | 0.9003 | 0.005611 | PASS |
| biomd0000000560 | 65 | PASS | 4.402 | 0.507 | 27.42 | 0.7861 | 0.6495 | 0.003406 | PASS |
| biomd0000000563 | 10 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000564 | 19 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000565 | 26 | PASS | 7.811 | 3.657 | 25.15 | 1.609 | 0.87 | 0.007838 | PASS |
| biomd0000000566 | 2 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000567 | 2 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000568 | 39 | PASS | 13.43 | 5.016 | 28.24 | 1.345 | 1.388 | 0.01704 | PASS |
| biomd0000000569 | 21 | PASS | 3.776 | 0.04107 | 23.12 | 0.05012 | 0.479 | 0.002209 | PASS |
| biomd0000000570 | 20 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'from_increase_to_sta) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000571 | 76 | PASS | 4.062 | 2.39 | 31.45 | 3.245 | 0.8438 | 0.01829 | PASS |
| biomd0000000572 | 26 | PASS | 8.019 | 6.185 | 29.36 | 4.214 | 0.9864 | 0.01836 | PASS |
| biomd0000000573 | 2 | PASS | 1.333 | 0.01295 | 19.58 | 0.02192 | 0.2533 | 0.001655 | PASS |
| biomd0000000575 | 76 | PASS | 10.2 | 3.647 | 32.63 | 1.586 | 1.47 | 0.006741 | PASS |
| biomd0000000576 | 42 | PASS | 3.094 | 0.299 | 26.63 | 0.3838 | 0.6168 | 0.004217 | PASS |
| biomd0000000577 | 32 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000578 | 76 | PASS | 7.365 | 0.5358 | 30.86 | 0.5894 | 1.065 | 0.004202 | PASS |
| biomd0000000579 | 240 | PASS | 8.947 | 9.581 | 30.92 | 11.01 | 2.19 | 0.02366 | PASS |
| biomd0000000580 | 39 | PASS | 2.238 | 0.1173 | 25.98 | 0.1338 | 0.5271 | 0.003795 | PASS |
| biomd0000000581 | 28 | PASS | 1.694 | 0.07749 | 25.99 | 0.1505 | 0.398 | 0.002598 | PASS |
| biomd0000000582 | 40 | PASS | 3.197 | 0.2192 | 24.99 | 0.1912 | 0.4264 | 0.004183 | PASS |
| biomd0000000583 | 23 | PASS | 2.488 | 0.2824 | 27.2 | 0.4974 | 0.3664 | 0.004939 | PASS |
| biomd0000000584 | 35 | PASS | 2.781 | 0.1061 | 25.66 | 0.08579 | 0.2579 | 0.003479 | PASS |
| biomd0000000585 | 23 | PASS | 1.94 | 0.0308 | 22.38 | 0.05461 | 0.353 | 0.002004 | PASS |
| biomd0000000586 | 10 | PASS | 1.822 | 0.01085 | 28.26 | 0.02864 | 0.4255 | 0.001556 | PASS |
| biomd0000000587 | 10 | PASS | 2.03 | 0.01023 | 29.16 | 0.02539 | 0.4077 | 0.00153 | PASS |
| biomd0000000588 | 76 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000589 | 13 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000590 | 9 | PASS | 2.803 | 0.05593 | 23.12 | 0.08196 | 0.4353 | 0.00223 | PASS |
| biomd0000000591 | 13 | PASS | 2.188 | 0.01452 | 27.35 | 0.02861 | 0.3973 | 0.001836 | PASS |
| biomd0000000594 | 33 | PASS | 7.146 | 0.06637 | 22.25 | 0.06218 | 0.9679 | 0.002746 | PASS |
| biomd0000000595 | 218 | PASS | 60.11 | 1.216 | 86.52 | 1.237 | 18.7 | 0.03277 | PASS |
| biomd0000000596 | 15 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000597 | 28 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000598 | 28 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000599 | 30 | PASS | 2.89 | 0.06314 | 20.87 | 0.1533 | 0.4222 | 0.002312 | PASS |
| biomd0000000600 | 18 | PASS | 2.096 | 0.04077 | 26.02 | 0.05848 | 0.4277 | 0.001745 | PASS |
| biomd0000000602 | 56 | PASS | 7.99 | 0.6767 | 30.55 | 0.3947 | 1.174 | 0.002657 | PASS |
| biomd0000000603 | 29 | PASS | 14.89 | 5.926 | 30.55 | 1.768 | 1.813 | 0.01791 | PASS |
| biomd0000000604 | 29 | PASS | 15.07 | 4.595 | 36.76 | 1.425 | 1.77 | 0.01514 | PASS |
| biomd0000000605 | 29 | PASS | 15.01 | 5.064 | 29.72 | 1.541 | 1.785 | 0.01639 | PASS |
| biomd0000000606 | 29 | PASS | 14.74 | 3.947 | 29.53 | 1.118 | 1.735 | 0.01219 | PASS |
| biomd0000000607 | 29 | PASS | 14.79 | 4.338 | 31.39 | 1.227 | 1.771 | 0.0147 | PASS |
| biomd0000000608 | 52 | PASS | 12.4 | 1.527 | 27.48 | 0.7737 | 3.748 | 0.005149 | PASS |
| biomd0000000609 | 5 | PASS | 1.602 | 0.01166 | 21 | 0.0327 | 0.3206 | 0.001505 | PASS |
| biomd0000000610 | 29 | PASS | 14.56 | 0.911 | 29.23 | 0.3808 | 1.806 | 0.005007 | PASS |
| biomd0000000611 | 66 | PASS | 3.867 | 0.5061 | 28.25 | 0.7403 | 0.5906 | 0.003517 | PASS |
| biomd0000000612 | 37 | PASS | 3.436 | 0.1671 | 30.82 | 0.2942 | 0.488 | 0.002562 | PASS |
| biomd0000000613 | 31 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'Pic0', read once at load for the initial value of) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000614 | 1 | PASS | 1.596 | 0.001964 | 20.62 | 0.007619 | 0.235 | 0.0008578 | PASS |
| biomd0000000615 | 4 | PASS | 2.126 | 0.005728 | 21.98 | 0.0141 | 0.3694 | 0.0009967 | PASS |
| biomd0000000616 | 4 | PASS | 1.717 | 0.01155 | 26.15 | 0.02511 | 0.3676 | 0.002053 | PASS |
| biomd0000000617 | 1 | PASS | 4.862 | 0.06652 | 20.22 | 0.01927 | 0.2326 | 0.002312 | PASS |
| biomd0000000618 | 52 | PASS | 5.3 | 0.2431 | 26.9 | 0.1714 | 0.8687 | 0.005804 | PASS |
| biomd0000000620 | 35 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'Anakinra_Administrat) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000621 | 35 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'Anakinra_Administrat) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000622 | 11 | PASS | 1.592 | 0.04319 | 25.72 | 0.1005 | 0.3703 | 0.001911 | PASS |
| biomd0000000623 | 31 | PASS | 2.805 | 0.26 | 26.91 | 0.3629 | 0.3862 | 0.003728 | PASS |
| biomd0000000624 | 7 | PASS | 1.616 | 0.005561 | 25.84 | 0.02649 | 0.2978 | 0.001007 | PASS |
| biomd0000000625 | 19 | PASS | 2.282 | 0.1216 | 25.19 | 0.1519 | 0.4736 | 0.002372 | PASS |
| biomd0000000626 | 6 | PASS | 1.836 | 0.02146 | 19.2 | 0.03975 | 0.3421 | 0.001252 | PASS |
| biomd0000000627 | 65 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000628 | 135 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_1' has a state) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000629 | 5 | PASS | 0.305 | 0.002784 | 19.91 | 0.01092 | 0.2722 | 0.0009283 | PASS |
| biomd0000000630 | 6 | PASS | 1.721 | 0.006543 | 26.7 | 0.01836 | 0.3487 | 0.001016 | PASS |
| biomd0000000631 | 12 | PASS | 2.961 | 0.06176 | 20.16 | 0.09693 | 0.3085 | 0.001893 | PASS |
| biomd0000000632 | 9 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'CycECdk2a_0', read once at load for the initial v) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000634 | 69 | PASS | 5.378 | 0.3701 | 32 | 0.5577 | 0.8461 | 0.003683 | PASS |
| biomd0000000635 | 80 | PASS | 4.867 | 1.194 | 30.43 | 1.65 | 1.146 | 0.003125 | PASS |
| biomd0000000636 | 78 | PASS | 5.63 | 1.207 | 35.12 | 2.262 | 1.268 | 0.003306 | PASS |
| biomd0000000639 | 17 | PASS | 1.788 | 0.01279 | 28.19 | 0.02611 | 0.3471 | 0.001159 | PASS |
| biomd0000000640 | 45 | PASS | 2.482 | 0.2138 | 23.87 | 0.242 | 0.4235 | 0.003522 | PASS |
| biomd0000000641 | 12 | PASS | 1.642 | 0.0136 | 26.88 | 0.02164 | 0.293 | 0.001715 | PASS |
| biomd0000000642 | 4 | PASS | 1.464 | 0.009109 | 24.04 | 0.02232 | 0.2562 | 0.001094 | PASS |
| biomd0000000644 | 6 | PASS | 2.671 | 0.007207 | 25.12 | 0.01814 | 0.2275 | 0.001809 | PASS |
| biomd0000000646 | 18 | PASS | 2.228 | 0.08062 | 20.66 | 0.1075 | 0.5971 | 0.002854 | PASS |
| biomd0000000647 | 11 | PASS | 0.3903 | 0.007647 | 20.33 | 0.01368 | 0.2629 | 0.001022 | PASS |
| biomd0000000648 | 54 | PASS | 6.917 | 0.9855 | 27.04 | 1.289 | 0.8101 | 0.007568 | PASS |
| biomd0000000650 | 3 | PASS | 1.672 | 0.01958 | 24.31 | 0.03362 | 0.3635 | 0.002326 | PASS |
| biomd0000000651 | 29 | PASS | 2.395 | 0.217 | 21.63 | 0.4186 | 0.3102 | 0.005137 | PASS |
| biomd0000000652 | 54 | PASS | 6.575 | 0.7352 | 26.59 | 0.5815 | 0.7992 | 0.004258 | PASS |
| biomd0000000653 | 54 | PASS | 6.464 | 0.713 | 27.24 | 0.6179 | 0.7759 | 0.004282 | PASS |
| biomd0000000654 | 54 | PASS | 6.542 | 0.7158 | 26.81 | 0.6106 | 0.8056 | 0.004358 | PASS |
| biomd0000000655 | 54 | PASS | 6.687 | 0.7225 | 27.33 | 0.6224 | 0.8038 | 0.00414 | PASS |
| biomd0000000656 | 54 | PASS | 6.601 | 0.7159 | 27.38 | 0.6194 | 0.7987 | 0.004127 | PASS |
| biomd0000000657 | 3 | PASS | 3.084 | 1.042 | 20.99 | 0.419 | 0.2559 | 0.01526 | PASS |
| biomd0000000658 | 16 | PASS | 2.077 | 0.086 | 23.66 | 0.1923 | 0.4891 | 0.002712 | PASS |
| biomd0000000659 | 7 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'Position_0' has a tr) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000660 | 20 | PASS | 2.72 | 0.2899 | 28.23 | 0.2897 | 0.4681 | 0.009998 | PASS |
| biomd0000000661 | 7 | PASS | 1.835 | 0.08918 | 21.8 | 0.225 | 0.3694 | 0.004105 | PASS |
| biomd0000000662 | 5 | PASS | 1.867 | 0.01042 | 26.66 | 0.02907 | 0.3491 | 0.001244 | PASS |
| biomd0000000663 | 3 | PASS | 1.591 | 0.005789 | 20.53 | 0.01186 | 0.3112 | 0.001012 | PASS |
| biomd0000000664 | 8 | PASS | 1.887 | 0.01972 | 25.42 | 0.02788 | 0.3821 | 0.001515 | PASS |
| biomd0000000665 | 8 | PASS | 2.025 | 0.02381 | 27.94 | 0.08709 | 0.4137 | 0.003469 | PASS |
| biomd0000000666 | 48 | PASS | 4.742 | 1.604 | 26.67 | 1.796 | 0.5802 | 0.0156 | PASS |
| biomd0000000667 | 103 | PASS | 4.385 | 4.253 | 29.93 | 7.384 | 1.474 | 0.02882 | PASS |
| biomd0000000668 | 14 | PASS | 2.97 | 0.01783 | 24.38 | 0.0313 | 0.4797 | 0.001619 | PASS |
| biomd0000000669 | 7 | PASS | 16.04 | 0.03656 | 31.33 | 0.03911 | 0.5066 | 0.001324 | PASS |
| biomd0000000670 | 3 | PASS | 1.479 | 0.005841 | 20.19 | 0.009201 | 0.3112 | 0.001087 | PASS |
| biomd0000000671 | 7 | PASS | 1.784 | 0.01976 | 19.2 | 0.03133 | 0.3145 | 0.001789 | PASS |
| biomd0000000672 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000674 | 53 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000675 | 21 | PASS | 6.195 | 0.8031 | 38.05 | 0.6575 | 0.9105 | 0.01618 | PASS |
| biomd0000000676 | 15 | PASS | 1.673 | 0.02237 | 26.39 | 0.02803 | 0.3741 | 0.001779 | PASS |
| biomd0000000677 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000678 | 4 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000679 | 4 | PASS | 1.683 | 0.006859 | 25.06 | 0.01364 | 0.3284 | 0.0009593 | PASS |
| biomd0000000680 | 4 | PASS | 1.619 | 0.007142 | 24.32 | 0.01286 | 0.3118 | 0.0009602 | PASS |
| biomd0000000681 | 4 | PASS | 1.66 | 0.01629 | 27.4 | 0.03146 | 0.3077 | 0.001997 | PASS |
| biomd0000000682 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000683 | 4 | PASS | 1.714 | 0.02247 | 25.7 | 0.04478 | 0.3287 | 0.002235 | PASS |
| biomd0000000684 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000685 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000686 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000687 | 15 | PASS | 1.831 | 0.07934 | 21.54 | 0.1799 | 0.3733 | 0.003521 | PASS |
| biomd0000000688 | 16 | PASS | 2.254 | 0.06034 | 20.98 | 0.1123 | 0.4723 | 0.002359 | PASS |
| biomd0000000689 | 17 | PASS | 1.621 | 0.01739 | 25.59 | 0.03074 | 0.35 | 0.001523 | PASS |
| biomd0000000690 | 17 | PASS | 1.572 | 0.02146 | 25.92 | 0.04273 | 0.3147 | 0.001809 | PASS |
| biomd0000000691 | 19 | PASS | 2.485 | 6.994 | 27.3 | 6.388 | 0.2919 | 0.2263 | PASS |
| biomd0000000692 | 8 | PASS | 1.686 | 0.009679 | 20.8 | 0.02831 | 0.3345 | 0.001223 | PASS |
| biomd0000000693 | 27 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000695 | 12 | UNSUPPORTED (amici, bngsim: AttributeError: 'And' object has no attribute 'evalf') |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000696 | 9 | PASS | 2.946 | 0.1123 | 23.28 | 0.1651 | 0.3253 | 0.01402 | PASS |
| biomd0000000697 | 16 | PASS | 3.306 | 0.4037 | 29.92 | 0.1745 | 0.4601 | 0.006718 | PASS |
| biomd0000000698 | 7 | PASS | 2.603 | 0.07344 | 29.93 | 0.1063 | 0.2888 | 0.002348 | PASS |
| biomd0000000699 | 36 | PASS | 3.627 | 0.07444 | 26.62 | 0.06056 | 0.6266 | 0.003538 | PASS |
| biomd0000000700 | 30 | PASS | 3.506 | 0.5785 | 25.38 | 0.4969 | 0.5598 | 0.01045 | PASS |
| biomd0000000701 | 36 | PASS | 3.622 | 0.07688 | 25.85 | 0.06497 | 0.6136 | 0.003517 | PASS |
| biomd0000000702 | 36 | PASS | 3.549 | 0.09159 | 25.68 | 0.0824 | 0.6024 | 0.003956 | PASS |
| biomd0000000703 | 11 | PASS | 6.048 | 0.6024 | 24.57 | 0.3867 | 0.5697 | 0.003273 | PASS |
| biomd0000000704 | 17 | PASS | 2.422 | 0.15 | 21.51 | 0.2302 | 0.4593 | 0.004519 | PASS |
| biomd0000000705 | 43 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, 10000) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000706 | 57 | PASS | 6.019 | 1.345 | 31.24 | 180.5 | 1.452 | 0.005467 | PASS |
| biomd0000000707 | 5 | PASS | 1.557 | 0.06479 | 21.71 | 0.09847 | 0.2866 | 0.003764 | PASS |
| biomd0000000708 | 5 | PASS | 1.774 | 0.006449 | 21.15 | 0.01803 | 0.2979 | 0.001031 | PASS |
| biomd0000000709 | 5 | PASS | 1.605 | 0.01352 | 21.63 | 0.05109 | 0.3135 | 0.001412 | PASS |
| biomd0000000710 | 7 | PASS | 1.752 | 0.01782 | 22.81 | 0.03175 | 0.3013 | 0.001568 | PASS |
| biomd0000000711 | 11 | PASS | 2.205 | 0.1599 | 27.62 | 0.2598 | 0.5103 | 0.009411 | PASS |
| biomd0000000712 | 4 | PASS | 1.716 | 0.01098 | 21.17 | 0.01653 | 0.2782 | 0.001454 | PASS |
| biomd0000000713 | 3 | PASS | 1.586 | 0.006434 | 20.85 | 0.01168 | 0.3064 | 0.001043 | PASS |
| biomd0000000714 | 4 | PASS | 2.277 | 0.01476 | 21.99 | 0.02841 | 0.3962 | 0.001146 | PASS |
| biomd0000000715 | 5 | PASS | 1.605 | 0.01071 | 21.68 | 0.01592 | 0.3518 | 0.0016 | PASS |
| biomd0000000716 | 4 | PASS |  |  |  |  | 0.3275 | 0.005098 | PASS |
| biomd0000000717 | 4 | PASS | 1.305 | 0.004237 | 25.91 | 0.01411 | 0.3137 | 0.001177 | PASS |
| biomd0000000718 | 16 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'Pelong_threshold' ha) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000719 | 7 | BAD_TEST (amici, bngsim: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000720 | 9 | PASS | 2.286 | 0.3575 | 26.62 | 0.4639 | 0.4271 | 0.007491 | PASS |
| biomd0000000721 | 5 | PASS | 2.465 | 0.04529 | 21.17 | 0.04226 | 0.25 | 0.00137 | PASS |
| biomd0000000722 | 5 | PASS | 2.276 | 0.04119 | 27.57 | 0.05352 | 0.4282 | 0.00296 | PASS |
| biomd0000000723 | 25 | PASS | 7.689 | 4.164 | 26.47 | 3.887 | 1.326 | 0.02388 | PASS |
| biomd0000000724 | 39 | PASS | 2.682 | 0.09183 | 22.7 | 0.17 | 0.4331 | 0.002673 | PASS |
| biomd0000000725 | 51 | PASS | 4.413 | 0.7895 | 28.4 | 0.8266 | 0.7038 | 0.005319 | PASS |
| biomd0000000726 | 8 | PASS | 1.764 | 0.01553 | 21.08 | 0.02749 | 0.3536 | 0.001136 | PASS |
| biomd0000000727 | 30 | PASS | 5.337 | 0.3496 | 36.3 | 0.3888 | 0.7919 | 0.003671 | PASS |
| biomd0000000728 | 2 | PASS | 1.594 | 0.3942 | 20.87 | 0.6707 | 0.2544 | 0.0539 | PASS |
| biomd0000000729 | 3 | PASS | 1.85 | 0.05487 | 21.91 | 0.1095 | 0.2844 | 0.00371 | PASS |
| biomd0000000730 | 45 | PASS | 6.545 | 2.165 | 27.67 | 1.654 | 1.153 | 0.005901 | PASS |
| biomd0000000731 | 18 | PASS | 4.195 | 0.2515 | 28.48 | 0.1129 | 0.5218 | 0.004039 | PASS |
| biomd0000000732 | 5 | PASS | 1.686 | 0.05225 | 25.52 | 0.09755 | 0.2775 | 0.003175 | PASS |
| biomd0000000733 | 3 | PASS | 1.868 | 0.009129 | 21.64 | 0.01861 | 0.3107 | 0.00126 | PASS |
| biomd0000000734 | 23 | PASS | 4.048 | 0.1063 | 33.74 | 0.2161 | 0.6172 | 0.003807 | PASS |
| biomd0000000735 | 23 | PASS | 4.16 | 0.1281 | 31.27 | 0.2045 | 0.6102 | 0.004084 | PASS |
| biomd0000000736 | 12 | DIFF: amici wrong (third engine roadrunner (trajectories), third engine copasi (trajectories), third engine fd_roadrunner (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000737 | 12 | PASS | 2.647 | 0.03151 | 27.72 | 0.06694 | 0.3279 | 0.001672 | PASS |
| biomd0000000738 | 12 | PASS | 2.818 | 0.03852 | 27.12 | 0.07912 | 0.3475 | 0.001967 | PASS |
| biomd0000000739 | 24 | PASS | 1.766 | 0.04195 | 24.39 | 0.01712 | 0.4611 | 0.002136 | PASS |
| biomd0000000740 | 43 | PASS | 6.443 | 0.1279 | 31.51 | 0.1393 | 0.8983 | 0.002455 | PASS |
| biomd0000000741 | 4 | PASS | 1.496 | 0.008761 | 22.21 | 0.02141 | 0.3174 | 0.00113 | PASS |
| biomd0000000742 | 2 | PASS | 1.626 | 0.003995 | 21.62 | 0.01197 | 0.2847 | 0.0009881 | PASS |
| biomd0000000743 | 4 | PASS | 2.57 | 0.01896 | 21.03 | 0.02682 | 0.4084 | 0.0009611 | PASS |
| biomd0000000744 | 5 | PASS | 2.076 | 0.03136 | 21.16 | 0.04388 | 0.3994 | 0.001491 | PASS |
| biomd0000000745 | 5 | PASS | 1.894 | 0.00309 | 21.82 | 0.00574 | 0.3556 | 0.0006338 | PASS |
| biomd0000000746 | 3 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, 20000) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000747 | 33 | PASS | 1.822 | 0.3178 | 21.19 | 0.5605 | 0.4567 | 0.005742 | PASS |
| biomd0000000748 | 4 | PASS | 1.51 | 0.01201 | 20.98 | 0.02077 | 0.3166 | 0.001347 | PASS |
| biomd0000000749 | 4 | PASS | 2.102 | 0.006392 | 21.97 | 0.007876 | 0.4092 | 0.0008469 | PASS |
| biomd0000000750 | 8 | PASS | 2.696 | 0.06536 | 22.81 | 0.09098 | 0.4756 | 0.001687 | PASS |
| biomd0000000751 | 2 | PASS | 1.546 | 0.04959 | 22.87 | 0.09357 | 0.2809 | 0.005442 | PASS |
| biomd0000000752 | 3 | PASS | 1.687 | 0.05564 | 22.46 | 0.11 | 0.2885 | 0.003882 | PASS |
| biomd0000000753 | 2 | PASS | 1.722 | 0.004972 | 21.42 | 0.009872 | 0.3023 | 0.0009563 | PASS |
| biomd0000000754 | 3 | PASS | 1.708 | 0.02723 | 21.55 | 0.05654 | 0.2765 | 0.00191 | PASS |
| biomd0000000755 | 9 | DIFF: amici wrong (third engine fd_roadrunner (sensitivities), tight tolerance (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000756 | 4 | PASS | 2.412 | 0.06633 | 21.64 | 0.1148 | 0.3491 | 0.002742 | PASS |
| biomd0000000757 | 10 | PASS | 2.353 | 0.05857 | 22.49 | 0.09464 | 0.4149 | 0.002499 | PASS |
| biomd0000000758 | 2 | PASS | 1.587 | 0.008565 | 21.31 | 0.01641 | 0.3447 | 0.001542 | PASS |
| biomd0000000759 | 6 | PASS | 2.249 | 0.02996 | 21.09 | 0.05314 | 0.4328 | 0.001474 | PASS |
| biomd0000000760 | 2 | PASS | 1.595 | 0.01364 | 22.42 | 0.01911 | 0.2903 | 0.001401 | PASS |
| biomd0000000761 | 6 | PASS | 2.1 | 0.02088 | 20.57 | 0.0252 | 0.4017 | 0.00148 | PASS |
| biomd0000000762 | 2 | PASS | 1.654 | 0.004469 | 22.16 | 0.008043 | 0.2917 | 0.0007815 | PASS |
| biomd0000000763 | 3 | PASS | 1.623 | 0.02997 | 19.94 | 0.06579 | 0.273 | 0.002676 | PASS |
| biomd0000000764 | 4 | PASS | 1.855 | 0.01495 | 22.18 | 0.02603 | 0.3217 | 0.001446 | PASS |
| biomd0000000765 | 4 | PASS | 1.719 | 0.008302 | 21.94 | 0.01652 | 0.2935 | 0.001796 | PASS |
| biomd0000000766 | 5 | PASS | 2.019 | 0.0407 | 22.09 | 0.06731 | 0.3527 | 0.002485 | PASS |
| biomd0000000767 | 3 | PASS | 1.612 | 0.004286 | 26.37 | 0.01036 | 0.3012 | 0.0008243 | PASS |
| biomd0000000768 | 5 | PASS | 2.002 | 0.02002 | 20.78 | 0.03921 | 0.3761 | 0.001483 | PASS |
| biomd0000000769 | 5 | PASS | 2.205 | 0.1717 | 21.06 | 0.5661 | 0.4317 | 0.003691 | PASS |
| biomd0000000770 | 4 | PASS | 1.877 | 3.003 | 21.92 | 21.59 | 0.2742 | 0.003042 | PASS |
| biomd0000000771 | 3 | PASS | 1.851 | 0.008419 | 21.16 | 0.0144 | 0.3228 | 0.001252 | PASS |
| biomd0000000773 | 3 | PASS | 2.872 | 0.03456 | 22.15 | 0.044 | 0.2718 | 0.001332 | PASS |
| biomd0000000774 | 2 | PASS | 2.15 | 0.01601 | 22.83 | 0.02699 | 0.3459 | 0.001294 | PASS |
| biomd0000000775 | 4 | PASS | 1.746 | 0.009131 | 25.17 | 0.009186 | 0.3562 | 0.00267 | PASS |
| biomd0000000776 | 2 | PASS | 1.808 | 0.005723 | 22.56 | 0.008131 | 0.3359 | 0.001066 | PASS |
| biomd0000000777 | 3 | PASS | 1.813 | 0.00221 | 21.01 | 0.004404 | 0.2992 | 0.0006122 | PASS |
| biomd0000000778 | 3 | PASS | 1.684 | 0.0441 | 21.64 | 0.08461 | 0.2921 | 0.002974 | PASS |
| biomd0000000779 | 6 | PASS | 3.043 | 0.03618 | 20.53 | 0.04806 | 0.3277 | 0.001278 | PASS |
| biomd0000000780 | 4 | PASS | 1.891 | 0.01249 | 22.46 | 0.02654 | 0.3498 | 0.001271 | PASS |
| biomd0000000781 | 3 | PASS | 1.797 | 0.01145 | 21.04 | 0.02842 | 0.3301 | 0.001776 | PASS |
| biomd0000000782 | 2 | PASS | 1.608 | 0.00752 | 21.75 | 0.02399 | 0.2995 | 0.001587 | PASS |
| biomd0000000783 | 3 | PASS | 1.529 | 0.1501 | 21.41 | 0.2491 | 0.2676 | 0.00752 | PASS |
| biomd0000000784 | 3 | PASS | 2.443 | 0.01716 | 21.4 | 0.009735 | 0.2535 | 0.0008737 | PASS |
| biomd0000000785 | 2 | PASS | 1.615 | 0.02039 | 21.07 | 0.04544 | 0.3314 | 0.003175 | PASS |
| biomd0000000786 | 16 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000787 | 2 | PASS | 1.582 | 0.05182 | 25.4 | 0.07129 | 0.2774 | 0.01397 | PASS |
| biomd0000000788 | 8 | PASS | 1.637 | 0.04129 | 20.03 | 0.06308 | 0.3258 | 0.002492 | PASS |
| biomd0000000789 | 4 | REFERENCE_FAILED (amici: SBMLException: Event virus_treatment_1 has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000790 | 4 | PASS | 1.975 | 0.1156 | 21.08 | 0.2104 | 0.3326 | 0.003502 | PASS |
| biomd0000000791 | 5 | REFERENCE_FAILED (amici: SBMLException: Event vaccine_administration has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000792 | 6 | PASS | 1.966 | 0.03303 | 21.62 | 0.06475 | 0.3841 | 0.001579 | PASS |
| biomd0000000793 | 2 | PASS | 1.558 | 0.003762 | 21.47 | 0.00799 | 0.2881 | 0.001192 | PASS |
| biomd0000000794 | 17 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000795 | 2 | PASS | 1.653 | 0.003352 | 20.82 | 0.006221 | 0.2778 | 0.000843 | PASS |
| biomd0000000796 | 5 | PASS | 1.834 | 0.02514 | 21.54 | 0.06551 | 0.341 | 0.001844 | PASS |
| biomd0000000797 | 4 | PASS | 1.968 | 0.02233 | 21.63 | 0.0537 | 0.3571 | 0.001798 | PASS |
| biomd0000000798 | 5 | PASS | 1.579 | 0.011 | 22.61 | 0.02796 | 0.2997 | 0.001292 | PASS |
| biomd0000000799 | 2 | PASS | 1.459 | 0.004679 | 21.66 | 0.007996 | 0.2728 | 0.001537 | PASS |
| biomd0000000800 | 3 | PASS | 1.994 | 0.009579 | 21.03 | 0.01922 | 0.3388 | 0.001126 | PASS |
| biomd0000000801 | 4 | PASS | 1.566 | 14.5 | 26.3 | 32.28 | 0.2689 | 1.132 | PASS |
| biomd0000000802 | 4 | PASS | 1.879 | 0.007874 | 22.85 | 0.02491 | 0.3371 | 0.001278 | PASS |
| biomd0000000804 | 3 | PASS | 2.085 | 0.006389 | 21.47 | 0.007455 | 0.3521 | 0.0009543 | PASS |
| biomd0000000805 | 4 | PASS | 1.828 | 0.008676 | 25.24 | 0.01327 | 0.4053 | 0.001949 | PASS |
| biomd0000000806 | 6 | PASS | 2.387 | 0.07354 | 24.47 | 0.1142 | 0.4771 | 0.002887 | PASS |
| biomd0000000807 | 3 | PASS | 1.939 | 0.00939 | 22.3 | 0.03168 | 0.488 | 0.001059 | PASS |
| biomd0000000808 | 6 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000809 | 4 | PASS | 1.677 | 0.006875 | 22.33 | 0.01046 | 0.3352 | 0.0009274 | PASS |
| biomd0000000810 | 14 | DIFF: bngsim wrong (tight tolerance (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000811 | 6 | PASS | 3.084 | 0.07775 | 21.15 | 0.1077 | 0.3372 | 0.001707 | PASS |
| biomd0000000812 | 6 | PASS | 1.635 | 0.006115 | 21.95 | 0.006846 | 0.314 | 0.001015 | PASS |
| biomd0000000813 | 3 | PASS | 2.099 | 0.01049 | 22 | 0.04133 | 0.3446 | 0.001318 | PASS |
| biomd0000000814 | 3 | REFERENCE_FAILED (amici: AttributeError: 'And' object has no attribute 'evalf') |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000815 | 2 | PASS |  |  |  |  | 0.2739 | 0.002491 | PASS |
| biomd0000000816 | 8 | DIFF: unattributed (checks disagree: third engine roadrunner (trajectories) -> bngsim; third engine copasi (trajectories) -> amici; third engine fd_roadrunner (sensitivities) -> bngsim) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000817 | 8 | DIFF: unattributed (checks disagree: third engine roadrunner (trajectories) -> bngsim; third engine copasi (trajectories) -> amici; third engine fd_roadrunner (sensitivities) -> bngsim) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000818 | 11 | PASS | 1.643 | 0.06601 | 29.65 | 0.08633 | 0.3134 | 0.003731 | PASS |
| biomd0000000819 | 11 | PASS | 4.498 | 0.1654 | 22.77 | 0.1507 | 0.4964 | 0.003149 | PASS |
| biomd0000000820 | 7 | PASS | 1.939 | 0.0165 | 26.25 | 0.02062 | 0.4208 | 0.002116 | PASS |
| biomd0000000821 | 3 | PASS | 1.92 | 0.009923 | 20.79 | 0.01737 | 0.3352 | 0.001455 | PASS |
| biomd0000000822 | 8 | REFERENCE_FAILED (amici: AttributeError: 'And' object has no attribute 'evalf') |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000823 | 16 | PASS | 2.449 | 1.042 | 26.83 | 1.187 | 0.3052 | 0.01254 | PASS |
| biomd0000000824 | 2 | PASS | 1.591 | 0.003949 | 21.33 | 0.006138 | 0.2555 | 0.0008605 | PASS |
| biomd0000000825 | 3 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'treatment' has a sta) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000826 | 13 | PASS | 4.266 | 1.034 | 23.64 | 1.193 | 0.4709 | 0.01007 | PASS |
| biomd0000000827 | 10 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -43) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000828 | 6 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000829 | 13 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000830 | 7 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000831 | 3 | PASS | 1.651 | 0.01823 | 26.42 | 0.02101 | 0.3162 | 0.004624 | PASS |
| biomd0000000832 | 20 | PASS | 3.048 | 0.5862 | 22.47 | 1.546 | 0.3806 | 0.008157 | PASS |
| biomd0000000833 | 61 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -43) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000834 | 75 | PASS | 8.425 | 1.799 | 29.53 | 2.267 | 1.776 | 0.01702 | PASS |
| biomd0000000835 | 55 | PASS | 41.38 | 14.95 | 70.81 | 2.111 | 13.78 | 0.01669 | PASS |
| biomd0000000836 | 2 | PASS | 1.534 | 0.00721 | 20.06 | 0.01007 | 0.2831 | 0.001859 | PASS |
| biomd0000000837 | 8 | PASS | 2.46 | 0.04676 | 30.87 | 0.05264 | 0.5303 | 0.002457 | PASS |
| biomd0000000838 | 3 | PASS | 1.67 | 0.01164 | 22.99 | 0.02831 | 0.3014 | 0.001702 | PASS |
| biomd0000000839 | 8 | PASS | 2.42 | 0.1267 | 21.91 | 0.2484 | 0.4021 | 0.006412 | PASS |
| biomd0000000840 | 5 | PASS | 1.651 | 0.01427 | 21.51 | 0.03921 | 0.3134 | 0.001893 | PASS |
| biomd0000000842 | 21 | PASS | 2.609 | 0.0437 | 25.73 | 0.05682 | 0.5171 | 0.001618 | PASS |
| biomd0000000843 | 10 | PASS | 2.303 | 0.03119 | 21.45 | 0.05658 | 0.375 | 0.001885 | PASS |
| biomd0000000844 | 9 | PASS | 4.889 | 11.81 | 24.26 | 3.709 | 0.5369 | 0.04658 | PASS |
| biomd0000000845 | 3 | PASS | 1.511 | 0.05752 | 22.39 | 0.1186 | 0.2988 | 0.008221 | PASS |
| biomd0000000846 | 3 | PASS | 1.429 | 0.005373 | 22.21 | 0.01024 | 0.3094 | 0.001097 | PASS |
| biomd0000000848 | 9 | PASS | 2.259 | 0.05 | 22.13 | 0.0746 | 0.3747 | 0.001898 | PASS |
| biomd0000000849 | 23 | BAD_TEST (amici, bngsim: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000850 | 3 | PASS | 1.671 | 0.004623 | 21.18 | 0.01124 | 0.28 | 0.001171 | PASS |
| biomd0000000851 | 5 | PASS | 1.72 | 0.004226 | 22.32 | 0.005675 | 0.299 | 0.001456 | PASS |
| biomd0000000852 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -3) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000853 | 9 | PASS | 2.083 | 0.03002 | 27.6 | 0.06238 | 0.4685 | 0.001868 | PASS |
| biomd0000000854 | 4 | PASS | 1.742 | 0.004452 | 21.53 | 0.01346 | 0.2624 | 0.001156 | PASS |
| biomd0000000855 | 4 | PASS | 2.728 | 0.04328 | 22.15 | 0.0769 | 0.2882 | 0.001621 | PASS |
| biomd0000000856 | 26 | REFERENCE_FAILED (amici: RuntimeError: UNSUPPORTED: the harness cannot compare TM's amount from AMICI with BNGsim's concentration: its compartmen) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000857 | 10 | PASS | 2.056 | 0.3441 | 26.11 | 0.5293 | 0.4034 | 0.007698 | PASS |
| biomd0000000858 | 10 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000859 | 13 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000860 | 4 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000861 | 26 | PASS | 3.12 | 0.1249 | 26.56 | 0.4123 | 0.4052 | 0.003305 | PASS |
| biomd0000000862 | 9 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000863 | 6 | PASS | 3.421 | 0.01725 | 24.74 | 0.02558 | 0.3514 | 0.001058 | PASS |
| biomd0000000864 | 7 | PASS | 1.838 | 0.008532 | 28.37 | 0.01268 | 0.3334 | 0.001185 | PASS |
| biomd0000000867 | 10 | PASS | 2.819 | 0.1107 | 23.41 | 0.1481 | 0.3179 | 0.00242 | PASS |
| biomd0000000872 | 7 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000873 | 42 | BAD_TEST (amici, bngsim: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000874 | 4 | PASS | 1.674 | 0.007404 | 20.59 | 0.01734 | 0.3474 | 0.001062 | PASS |
| biomd0000000875 | 4 | PASS | 1.74 | 0.004953 | 21.49 | 0.009532 | 0.2953 | 0.00118 | PASS |
| biomd0000000876 | 4 | PASS | 1.73 | 0.1614 | 21.7 | 0.2932 | 0.2835 | 0.0127 | PASS |
| biomd0000000877 | 4 | PASS | 1.799 | 0.01172 | 21.86 | 0.02533 | 0.3388 | 0.001406 | PASS |
| biomd0000000878 | 3 | PASS | 1.702 | 1.739 | 21.73 | 2.641 | 0.1926 | 0.09029 | PASS |
| biomd0000000879 | 3 | PASS | 2.001 | 0.04681 | 27.26 | 0.07888 | 0.3657 | 0.004589 | PASS |
| biomd0000000880 | 4 | PASS | 1.899 | 0.0168 | 22.13 | 0.03357 | 0.3375 | 0.001778 | PASS |
| biomd0000000882 | 3 | PASS | 1.637 | 0.002366 | 20.96 | 0.004331 | 0.2948 | 0.0006976 | PASS |
| biomd0000000883 | 75 | PASS | 4.865 | 2.925 | 34.44 | 3.306 | 0.9331 | 0.0195 | PASS |
| biomd0000000884 | 3 | PASS | 1.758 | 0.01171 | 23.11 | 0.04067 | 0.328 | 0.001761 | PASS |
| biomd0000000885 | 4 | PASS | 1.839 | 0.0099 | 20.65 | 0.02633 | 0.3211 | 0.00153 | PASS |
| biomd0000000886 | 5 | PASS | 1.991 | 0.03087 | 21.73 | 0.05684 | 0.3424 | 0.002159 | PASS |
| biomd0000000887 | 4 | PASS | 1.723 | 0.007594 | 20.77 | 0.01912 | 0.3084 | 0.001162 | PASS |
| biomd0000000888 | 4 | PASS | 2.009 | 0.01438 | 21.21 | 0.0307 | 0.3668 | 0.001144 | PASS |
| biomd0000000889 | 12 | PASS | 6.051 | 0.3292 | 22.11 | 0.09132 | 0.4074 | 0.002509 | PASS |
| biomd0000000890 | 3 | PASS | 1.89 | 0.01741 | 21.07 | 0.02238 | 0.2962 | 0.001443 | PASS |
| biomd0000000891 | 3 | PASS | 1.804 | 0.007876 | 20.23 | 0.0134 | 0.3353 | 0.0009761 | PASS |
| biomd0000000892 | 4 | PASS | 1.745 | 0.00699 | 20.95 | 0.01181 | 0.3038 | 0.0009385 | PASS |
| biomd0000000893 | 3 | PASS | 2.07 | 0.1877 | 21.76 | 0.3104 | 0.2625 | 0.0222 | PASS |
| biomd0000000894 | 3 | PASS | 1.746 | 0.00679 | 21.11 | 0.0103 | 0.3159 | 0.001125 | PASS |
| biomd0000000895 | 9 | PASS | 3.73 | 0.4452 | 21.93 | 0.313 | 0.3979 | 0.004162 | PASS |
| biomd0000000896 | 9 | PASS | 1.673 | 0.0316 | 26.08 | 0.07744 | 0.3873 | 0.002382 | PASS |
| biomd0000000897 | 2 | PASS | 1.767 | 0.005785 | 20.95 | 0.01107 | 0.2913 | 0.0009777 | PASS |
| biomd0000000898 | 5 | PASS | 2.507 | 0.03699 | 21.78 | 0.04745 | 0.4054 | 0.001799 | PASS |
| biomd0000000899 | 12 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000900 | 3 | PASS | 1.783 | 0.105 | 21.85 | 0.1891 | 0.2827 | 0.009864 | PASS |
| biomd0000000901 | 3 | REFERENCE_FAILED (amici: SBMLException: Event Fat_Removal has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000903 | 5 | PASS | 2.189 | 0.03163 | 22.08 | 0.05332 | 0.3619 | 0.001386 | PASS |
| biomd0000000904 | 4 | PASS | 2.275 | 0.02577 | 21.85 | 0.03123 | 0.4058 | 0.001423 | PASS |
| biomd0000000905 | 5 | PASS | 1.691 | 0.009713 | 20.65 | 0.01508 | 0.3191 | 0.001068 | PASS |
| biomd0000000906 | 3 | PASS | 1.606 | 0.005525 | 20.37 | 0.00955 | 0.2874 | 0.0008004 | PASS |
| biomd0000000907 | 34 | PASS | 3.978 | 0.06182 | 24.95 | 0.07676 | 0.644 | 0.001548 | PASS |
| biomd0000000908 | 7 | PASS | 2.624 | 0.04566 | 21.41 | 0.09082 | 0.2809 | 0.001797 | PASS |
| biomd0000000909 | 4 | PASS | 1.882 | 0.0136 | 21.31 | 0.02619 | 0.331 | 0.001238 | PASS |
| biomd0000000910 | 3 | PASS | 1.846 | 0.01674 | 22.07 | 0.02809 | 0.3345 | 0.001568 | PASS |
| biomd0000000911 | 3 | PASS | 1.679 | 0.01237 | 21.8 | 0.02858 | 0.3088 | 0.001709 | PASS |
| biomd0000000912 | 3 | PASS | 1.868 | 0.05534 | 21.22 | 0.1129 | 0.3065 | 0.004845 | PASS |
| biomd0000000913 | 6 | PASS | 2.676 | 0.03811 | 22.61 | 0.0527 | 0.4093 | 0.001502 | PASS |
| biomd0000000914 | 5 | PASS | 2.383 | 0.01542 | 21.49 | 0.02166 | 0.3776 | 0.001528 | PASS |
| biomd0000000915 | 10 | PASS | 1.668 | 0.005011 | 21.79 | 0.01367 | 0.3643 | 0.001685 | PASS |
| biomd0000000916 | 5 | PASS | 1.528 | 0.00379 | 20.93 | 0.006228 | 0.2893 | 0.001025 | PASS |
| biomd0000000917 | 3 | PASS | 1.981 | 0.08794 | 21.66 | 0.217 | 0.3108 | 0.004927 | PASS |
| biomd0000000918 | 8 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000920 | 4 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000921 | 5 | PASS | 2.097 | 0.03344 | 21.09 | 0.05499 | 0.3697 | 0.002034 | PASS |
| biomd0000000922 | 3 | PASS | 1.666 | 0.008736 | 22.85 | 0.02319 | 0.2914 | 0.001503 | PASS |
| biomd0000000923 | 4 | DIFF: bngsim wrong (tight tolerance (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000924 | 6 | PASS | 2.645 | 0.05548 | 21.3 | 0.08238 | 0.4194 | 0.004014 | PASS |
| biomd0000000925 | 16 | PASS | 2.983 | 0.09367 | 24.16 | 0.1422 | 0.3273 | 0.004837 | PASS |
| biomd0000000926 | 8 | PASS | 6.942 | 0.438 | 26.03 | 0.3618 | 0.5954 | 0.003118 | PASS |
| biomd0000000928 | 4 | DIFF: unattributed (checks disagree: third engine roadrunner (trajectories) -> bngsim; third engine copasi (trajectories) -> amici; third engine fd_roadrunner (sensitivities) -> bngsim) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000929 | 5 | PASS | 3.308 | 0.1007 | 23.86 | 0.09947 | 0.3449 | 0.001911 | PASS |
| biomd0000000930 | 4 | PASS | 1.758 | 0.00676 | 21.42 | 0.01549 | 0.3735 | 0.00085 | PASS |
| biomd0000000931 | 3 | PASS | 2.601 | 0.08035 | 21.48 | 0.05683 | 0.2506 | 0.001585 | PASS |
| biomd0000000932 | 4 | PASS | 1.685 | 0.02573 | 21.49 | 0.05477 | 0.2947 | 0.003483 | PASS |
| biomd0000000933 | 3 | PASS | 1.753 | 0.01394 | 21.78 | 0.03253 | 0.3061 | 0.004281 | PASS |
| biomd0000000934 | 16 | PASS | 1.993 | 0.03149 | 21.39 | 0.04799 | 0.4057 | 0.001614 | PASS |
| biomd0000000935 | 2 | PASS | 1.988 | 0.04047 | 20.69 | 0.03161 | 0.2961 | 0.002018 | PASS |
| biomd0000000936 | 1 | PASS | 1.695 | 0.004037 | 20.8 | 0.004521 | 0.2615 | 0.0007214 | PASS |
| biomd0000000937 | 3 | PASS | 2.361 | 0.1324 | 20.55 | 0.07562 | 0.3024 | 0.003094 | PASS |
| biomd0000000938 | 5 | PASS | 1.734 | 0.03908 | 26.43 | 0.05698 | 0.278 | 0.00279 | PASS |
| biomd0000000939 | 60 | PASS | 6.176 | 2.873 | 24.14 | 3.929 | 0.9431 | 0.01116 | PASS |
| biomd0000000940 | 20 | PASS | 2.821 | 0.155 | 21.76 | 0.198 | 0.3676 | 0.003448 | PASS |
| biomd0000000941 | 8 | PASS | 2.121 | 0.2366 | 25.33 | 0.3307 | 0.3344 | 0.007624 | PASS |
| biomd0000000942 | 18 | PASS | 2.053 | 0.1517 | 24.47 | 0.1621 | 0.4241 | 0.003647 | PASS |
| biomd0000000943 | 52 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: first solve)) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000944 | 3 | PASS | 1.767 | 0.06993 | 22.71 | 0.1157 | 0.2809 | 0.004939 | PASS |
| biomd0000000945 | 5 | PASS | 1.51 | 0.007969 | 23.15 | 0.03217 | 0.2997 | 0.001098 | PASS |
| biomd0000000946 | 7 | PASS | 1.789 | 0.01469 | 23.94 | 0.06607 | 0.3341 | 0.001229 | PASS |
| biomd0000000947 | 9 | PASS | 2.141 | 0.01147 | 24.83 | 0.01758 | 0.4113 | 0.001335 | PASS |
| biomd0000000948 | 6 | PASS | 1.654 | 0.01015 | 26.76 | 0.02191 | 0.3226 | 0.00162 | PASS |
| biomd0000000949 | 7 | PASS |  |  |  |  | 1.922 | 0.002376 | PASS |
| biomd0000000950 | 7 | PASS |  |  |  |  | 2.213 | 0.002852 | PASS |
| biomd0000000951 | 34 | DIFF: amici wrong (third engine roadrunner (trajectories), third engine copasi (trajectories), third engine fd_roadrunner (sensitivities), tight tolerance (trajectories), tight tolerance (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000952 | 15 | BAD_TEST (amici, bngsim: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000953 | 27 | PASS | 3.41 | 0.398 | 27.43 | 0.447 | 0.4598 | 0.00618 | PASS |
| biomd0000000954 | 25 | PASS | 4.545 | 0.4816 | 27.71 | 0.5066 | 0.6291 | 0.008366 | PASS |
| biomd0000000959 | 41 | PASS | 3.19 | 1.092 | 20.64 | 1.815 | 0.503 | 0.008823 | PASS |
| biomd0000000965 | 5 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000966 | 7 | PASS | 1.742 | 0.007845 | 21.14 | 0.01644 | 0.3265 | 0.001253 | PASS |
| biomd0000000967 | 4 | PASS | 1.672 | 0.01145 | 21.72 | 0.02095 | 0.332 | 0.001493 | PASS |
| biomd0000000968 | 10 | PASS | 1.548 | 0.007956 | 25.61 | 0.01017 | 0.3045 | 0.001079 | PASS |
| biomd0000000973 | 2 | PASS | 1.434 | 0.00303 | 21.44 | 0.005157 | 0.2627 | 0.00084 | PASS |
| biomd0000000975 | 19 | PASS | 4.948 | 0.9413 | 27.69 | 0.6924 | 0.6893 | 0.008015 | PASS |
| biomd0000000979 | 5 | PASS | 1.292 | 0.005365 | 26.2 | 0.0139 | 0.251 | 0.001147 | PASS |
| biomd0000000985 | 7 | PASS | 1.799 | 0.009127 | 21.5 | 0.01705 | 0.3051 | 0.001314 | PASS |
| biomd0000000986 | 8 | PASS | 1.668 | 0.00767 | 23.88 | 0.01512 | 0.3354 | 0.001686 | PASS |
| biomd0000000987 | 9 | PASS | 1.907 | 0.009408 | 21.2 | 0.0203 | 0.3807 | 0.001398 | PASS |
| biomd0000000989 | 23 | PASS | 4.199 | 0.4451 | 23.79 | 0.6114 | 0.5434 | 0.005926 | PASS |
| biomd0000000990 | 23 | PASS | 4.205 | 0.4307 | 23.54 | 0.588 | 0.5079 | 0.005897 | PASS |
| biomd0000000994 | 23 | DIFF: unattributed (checks disagree: third engine roadrunner (trajectories) -> bngsim; third engine copasi (trajectories) -> amici; third engine fd_roadrunner (sensitivities) -> bngsim) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000995 | 23 | DIFF: unattributed (checks disagree: third engine roadrunner (trajectories) -> bngsim; third engine copasi (trajectories) -> amici; third engine fd_roadrunner (sensitivities) -> bngsim) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000996 | 23 | DIFF: unattributed (checks disagree: third engine roadrunner (trajectories) -> bngsim; third engine copasi (trajectories) -> amici; third engine fd_roadrunner (sensitivities) -> bngsim) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000997 | 23 | PASS | 4.306 | 0.2705 | 23.43 | 0.341 | 0.5321 | 0.003989 | PASS |
| biomd0000000998 | 23 | PASS | 4.262 | 0.3803 | 21.37 | 0.4356 | 0.5139 | 0.005175 | PASS |
| biomd0000000999 | 23 | PASS | 4.41 | 0.393 | 23.52 | 0.4859 | 0.511 | 0.00503 | PASS |
| biomd0000001000 | 23 | PASS | 4.031 | 0.4354 | 22.21 | 0.4505 | 0.5091 | 0.006373 | PASS |
| biomd0000001001 | 23 | PASS | 4.566 | 0.4234 | 22.5 | 0.4607 | 0.5061 | 0.005975 | PASS |
| biomd0000001002 | 23 | PASS | 4.338 | 0.4113 | 23.94 | 0.4471 | 0.5255 | 0.00598 | PASS |
| biomd0000001003 | 23 | PASS | 4.469 | 0.4352 | 23.52 | 0.4627 | 0.5131 | 0.006059 | PASS |
| biomd0000001004 | 10 | PASS | 1.551 | 0.02663 | 21.39 | 0.0469 | 0.3076 | 0.001936 | PASS |
| biomd0000001005 | 41 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001006 | 10 | UNSUPPORTED (amici, bngsim: SBMLException: Events with execution delays are currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000001007 | 4 | PASS | 2.604 | 0.2592 | 26.49 | 0.2118 | 0.4365 | 0.005642 | PASS |
| biomd0000001009 | 6 | PASS | 2.882 | 0.1431 | 27.03 | 0.1518 | 0.3655 | 0.003543 | PASS |
| biomd0000001010 | 3 | PASS | 2.457 | 0.07442 | 28.25 | 0.07668 | 0.4137 | 0.002746 | PASS |
| biomd0000001011 | 3 | PASS | 1.459 | 0.005144 | 20.96 | 0.01367 | 0.2625 | 0.001244 | PASS |
| biomd0000001012 | 4 | PASS | 1.604 | 0.0288 | 22.04 | 0.07266 | 0.2921 | 0.003709 | PASS |
| biomd0000001013 | 2 | PASS | 1.643 | 0.005297 | 21.19 | 0.01269 | 0.3025 | 0.001122 | PASS |
| biomd0000001014 | 5 | PASS | 1.883 | 0.02663 | 21.19 | 0.07112 | 0.3018 | 0.002583 | PASS |
| biomd0000001015 | 6 | PASS | 1.927 | 0.02744 | 22.02 | 0.05691 | 0.3216 | 0.00166 | PASS |
| biomd0000001016 | 8 | PASS | 1.685 | 0.02003 | 27.06 | 0.05029 | 0.3197 | 0.001816 | PASS |
| biomd0000001017 | 13 | PASS | 1.528 | 0.02467 | 24.73 | 0.05939 | 0.3315 | 0.001548 | PASS |
| biomd0000001018 | 22 | PASS | 1.938 | 0.0676 | 25.49 | 0.1468 | 0.4625 | 0.002373 | PASS |
| biomd0000001019 | 3 | REFERENCE_FAILED (amici: SBMLException: Event event1 has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001020 | 3 | REFERENCE_FAILED (amici: SBMLException: Event event1 has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001021 | 7 | PASS | 1.657 | 0.01706 | 21.11 | 0.0313 | 0.3008 | 0.001705 | PASS |
| biomd0000001022 | 4 | PASS | 1.858 | 0.01619 | 20.49 | 0.03235 | 0.2815 | 0.002349 | PASS |
| biomd0000001023 | 3 | PASS | 1.913 | 0.006699 | 22.07 | 0.01128 | 0.3217 | 0.0008508 | PASS |
| biomd0000001024 | 2 | PASS | 1.524 | 0.01655 | 22.07 | 0.04204 | 0.2754 | 0.003417 | PASS |
| biomd0000001025 | 4 | PASS | 2.114 | 0.02592 | 28.32 | 0.03671 | 0.3526 | 0.002216 | PASS |
| biomd0000001026 | 1 | PASS | 1.548 | 0.002705 | 25.77 | 0.009008 | 0.2395 | 0.001093 | PASS |
| biomd0000001027 | 20 | PASS | 3.879 | 0.139 | 32.27 | 0.2897 | 0.4914 | 0.004636 | PASS |
| biomd0000001028 | 21 | PASS | 4.168 | 0.09491 | 32.1 | 0.2076 | 0.5239 | 0.004184 | PASS |
| biomd0000001029 | 21 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001030 | 3 | PASS | 1.546 | 0.005616 | 24.68 | 0.02289 | 0.3246 | 0.001356 | PASS |
| biomd0000001031 | 3 | PASS | 1.515 | 0.004685 | 21.04 | 0.0119 | 0.2551 | 0.001359 | PASS |
| biomd0000001032 | 4 | PASS | 1.504 | 0.007392 | 23.35 | 0.01418 | 0.2802 | 0.001782 | PASS |
| biomd0000001033 | 6 | PASS | 2.235 | 0.1361 | 21.42 | 0.2098 | 0.4084 | 0.003366 | PASS |
| biomd0000001034 | 4 | PASS | 1.65 | 0.008997 | 21.77 | 0.02054 | 0.2845 | 0.001169 | PASS |
| biomd0000001035 | 4 | PASS | 1.678 | 0.01167 | 20.92 | 0.0297 | 0.3296 | 0.001336 | PASS |
| biomd0000001036 | 3 | PASS | 1.749 | 0.01816 | 21.22 | 0.0483 | 0.338 | 0.00185 | PASS |
| biomd0000001037 | 2 | PASS | 1.65 | 0.005553 | 21.77 | 0.01043 | 0.2771 | 0.001194 | PASS |
| biomd0000001038 | 3 | PASS | 1.786 | 0.01395 | 21.82 | 0.03405 | 0.3058 | 0.001602 | PASS |
| biomd0000001039 | 20 | PASS | 3.825 | 0.1901 | 31.89 | 0.3915 | 0.4964 | 0.004966 | PASS |
| biomd0000001040 | 1 | PASS | 1.551 | 0.002423 | 27.06 | 0.007662 | 0.2488 | 0.001125 | PASS |
| biomd0000001041 | 4 | PASS | 1.973 | 0.02114 | 22.04 | 0.0387 | 0.3599 | 0.002235 | PASS |
| biomd0000001042 | 6 | PASS | 2.94 | 0.2235 | 23.47 | 0.1558 | 0.3184 | 0.002714 | PASS |
| biomd0000001043 | 4 | PASS | 1.566 | 0.01078 | 23.15 | 0.02381 | 0.313 | 0.002012 | PASS |
| biomd0000001044 | 30 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001047 | 4 | PASS | 2.279 | 0.007306 | 22.4 | 0.01543 | 0.3518 | 0.001504 | PASS |
| biomd0000001048 | 3 | PASS | 1.674 | 0.008295 | 22.16 | 0.02078 | 0.3177 | 0.001184 | PASS |
| biomd0000001052 | 3 | PASS | 1.881 | 0.007186 | 21.36 | 0.01062 | 0.3567 | 0.0008355 | PASS |
| biomd0000001053 | 6 | PASS | 1.719 | 0.03412 | 20.82 | 0.06753 | 0.3157 | 0.00303 | PASS |
| biomd0000001054 | 7 | PASS | 0.4356 | 0.01277 | 21.73 | 0.03577 | 0.3752 | 0.001479 | PASS |
| biomd0000001055 | 19 | PASS | 2.678 | 0.05299 | 20.64 | 0.07286 | 0.4913 | 0.002068 | PASS |
| biomd0000001056 | 3 | PASS | 1.693 | 0.007575 | 22.66 | 0.01843 | 0.2859 | 0.0014 | PASS |
| biomd0000001057 | 2 | PASS | 2.084 | 0.008187 | 21.98 | 0.01675 | 0.3773 | 0.00127 | PASS |
| biomd0000001058 | 10 | PASS | 5.248 | 0.4666 | 20.92 | 0.423 | 0.7035 | 0.007268 | PASS |
| biomd0000001059 | 10 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'cascade__1' has a st) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000001060 | 2 | PASS | 2.646 | 0.04011 | 21.95 | 0.02825 | 0.3305 | 0.001303 | PASS |
| biomd0000001065 | 148 | PASS | 34.45 | 31.61 | 70.38 | 3.92 | 6.968 | 0.04862 | PASS |
| biomd0000001072 | 6 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000001077 | 15 | PASS | 2.639 | 0.04991 | 27.63 | 0.1033 | 0.335 | 0.001821 | PASS |

Structure not shown on 28 of 992 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

