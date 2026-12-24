## amici-sens-sbml: BNGsim vs AMICI: full forward sensitivities on BioModels SBML

992 of 992 models have a correctness result: BAD_TEST 34, DIFF 34, EXCEPTION 1, PASS 794, REFERENCE_FAILED 68, TIMEOUT 8, UNSUPPORTED 53.
DIFF attributions by the sweep's checks: attributed: amici 14, attributed: bngsim 15, attributed: both 2, unattributed 3.
amici refuted by other engines (REFERENCE_FAILED): 3.
Timed where both agreed: 785 models.
- other/bngsim warm solve, geometric mean 1.5 (95% CI 1.43-1.57; 785 models)
- other/bngsim pre-simulation, geometric mean 9.92 (95% CI 9.55-10.3; 785 models)
- other_ode/bngsim_ode warm solve, geometric mean 2.39 (95% CI 2.32-2.48; 785 models)

| model | species | finding | bngsim pre-sim s | bngsim solve s | other pre-sim s | other solve s | bngsim_ode pre-sim s | bngsim_ode solve s | timing |
|---|---:|---|---:|---:|---:|---:|---:|---:|---|
| biomd0000000001 | 12 | PASS | 1.732 | 0.03809 | 23.89 | 0.1114 | 0.3593 | 0.002167 | PASS |
| biomd0000000002 | 13 | PASS | 0.6135 | 0.02971 | 20.72 | 0.07391 | 0.364 | 0.001046 | PASS |
| biomd0000000003 | 3 | PASS | 1.669 | 0.0125 | 22.05 | 0.02431 | 0.296 | 0.001018 | PASS |
| biomd0000000004 | 5 | PASS | 1.719 | 0.01883 | 21.94 | 0.04131 | 0.3196 | 0.001564 | PASS |
| biomd0000000005 | 9 | PASS | 1.433 | 0.03123 | 25.37 | 0.06377 | 0.2663 | 0.002999 | PASS |
| biomd0000000006 | 4 | PASS | 1.393 | 0.003189 | 27.61 | 0.01451 | 0.2551 | 0.0007722 | PASS |
| biomd0000000007 | 22 | UNSUPPORTED (amici, bngsim: SBMLException: Events with execution delays are currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000008 | 5 | PASS | 1.792 | 0.01689 | 21.76 | 0.03366 | 0.332 | 0.0009615 | PASS |
| biomd0000000009 | 26 | PASS | 1.705 | 0.05491 | 21.95 | 0.0856 | 0.3813 | 0.00169 | PASS |
| biomd0000000010 | 8 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000011 | 22 | PASS | 2.642 | 0.04324 | 21.15 | 0.08138 | 0.5004 | 0.001319 | PASS |
| biomd0000000012 | 6 | PASS | 2.393 | 0.01765 | 20.83 | 0.02501 | 0.2224 | 0.001205 | PASS |
| biomd0000000013 | 27 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000014 | 86 | PASS | 11.35 | 2.149 | 25.94 | 2.513 | 2.139 | 0.005539 | PASS |
| biomd0000000015 | 18 | PASS | 5.894 | 1.809 | 26.87 | 0.3947 | 0.6157 | 0.004704 | PASS |
| biomd0000000016 | 7 | PASS | 2.063 | 0.02433 | 23.55 | 0.03358 | 0.3147 | 0.00117 | PASS |
| biomd0000000017 | 19 | PASS | 5.874 | 0.4106 | 30.26 | 0.2959 | 0.5829 | 0.003099 | PASS |
| biomd0000000018 | 33 | PASS | 5.29 | 0.5269 | 30.97 | 0.4808 | 0.7079 | 0.002411 | PASS |
| biomd0000000019 | 100 | PASS | 8.989 | 2.861 | 32.14 | 5.307 | 1.632 | 0.02256 | PASS |
| biomd0000000020 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000021 | 10 | PASS | 3.147 | 0.104 | 20.45 | 0.1023 | 0.4133 | 0.001799 | PASS |
| biomd0000000022 | 13 | PASS | 3.73 | 0.2501 | 26.29 | 0.1425 | 0.3663 | 0.002074 | PASS |
| biomd0000000023 | 13 | PASS | 3.926 | 0.09317 | 33.73 | 0.1074 | 0.4064 | 0.001521 | PASS |
| biomd0000000026 | 11 | PASS | 1.575 | 0.01702 | 21.57 | 0.03932 | 0.3422 | 0.001126 | PASS |
| biomd0000000027 | 5 | PASS | 1.825 | 0.00755 | 25.06 | 0.01769 | 0.2908 | 0.0007678 | PASS |
| biomd0000000028 | 16 | PASS | 0.5702 | 0.04689 | 21.37 | 0.08219 | 0.3575 | 0.00158 | PASS |
| biomd0000000029 | 6 | PASS | 2.738 | 0.01533 | 27.71 | 0.0268 | 0.2851 | 0.0007762 | PASS |
| biomd0000000030 | 18 | PASS | 0.6862 | 0.05815 | 22.13 | 0.106 | 0.4187 | 0.001697 | PASS |
| biomd0000000031 | 6 | PASS | 1.7 | 0.007328 | 24.63 | 0.01693 | 0.4065 | 0.0007902 | PASS |
| biomd0000000032 | 37 | PASS | 1.796 | 0.527 | 23.96 | 0.8818 | 0.329 | 0.008431 | PASS |
| biomd0000000033 | 32 | PASS | 2.957 | 0.2665 | 26.83 | 0.4866 | 0.3469 | 0.004564 | PASS |
| biomd0000000035 | 10 | PASS | 1.553 | 0.0459 | 24.47 | 0.09183 | 0.2878 | 0.002504 | PASS |
| biomd0000000036 | 3 | PASS | 1.857 | 0.0178 | 23.83 | 0.02694 | 0.2891 | 0.001171 | PASS |
| biomd0000000037 | 12 | PASS | 1.358 | 0.01473 | 25.49 | 0.03859 | 0.2742 | 0.001208 | PASS |
| biomd0000000038 | 17 | PASS | 1.673 | 0.04554 | 25.94 | 0.06471 | 0.3389 | 0.002004 | PASS |
| biomd0000000039 | 5 | PASS | 1.961 | 0.03283 | 19.82 | 0.07508 | 0.3741 | 0.001694 | PASS |
| biomd0000000040 | 5 | REFERENCE_FAILED (amici: SBMLException: StoichiometryMath is currently not supported for species references.) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000041 | 10 | PASS | 3.075 | 0.06169 | 21.05 | 0.08521 | 0.2866 | 0.00184 | PASS |
| biomd0000000042 | 15 | PASS | 2.521 | 1.009 | 21.62 | 1.182 | 0.2877 | 0.01567 | PASS |
| biomd0000000043 | 5 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000044 | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000045 | 4 | PASS | 1.82 | 0.01421 | 21.17 | 0.03401 | 0.3754 | 0.001125 | PASS |
| biomd0000000046 | 16 | PASS | 1.358 | 0.01415 | 24.51 | 0.03693 | 0.3235 | 0.0009231 | PASS |
| biomd0000000047 | 2 | PASS | 1.709 | 0.01243 | 23.43 | 0.02436 | 0.2868 | 0.0009923 | PASS |
| biomd0000000048 | 23 | PASS | 2.068 | 0.1202 | 20.96 | 0.1994 | 0.4776 | 0.002115 | PASS |
| biomd0000000049 | 99 | PASS | 5.236 | 2.432 | 28.34 | 2.554 | 1.564 | 0.004496 | PASS |
| biomd0000000050 | 14 | PASS | 1.512 | 0.01298 | 19.39 | 0.03199 | 0.2771 | 0.0009005 | PASS |
| biomd0000000051 | 18 | PASS | 9.125 | 3.466 | 27.66 | 0.7539 | 1.007 | 0.006434 | PASS |
| biomd0000000052 | 11 | PASS | 1.632 | 0.007962 | 20.78 | 0.02259 | 0.3226 | 0.0008434 | PASS |
| biomd0000000053 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000054 | 3 | PASS | 2.274 | 0.01845 | 20.87 | 0.01861 | 0.3734 | 0.001153 | PASS |
| biomd0000000055 | 13 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000056 | 54 | PASS | 14.15 | 1.962 | 30.02 | 1.214 | 1.67 | 0.009523 | PASS |
| biomd0000000057 | 6 | PASS | 2.028 | 0.02797 | 22.24 | 0.05356 | 0.3148 | 0.001294 | PASS |
| biomd0000000058 | 4 | PASS | 2.778 | 0.03604 | 21.07 | 0.08524 | 0.3765 | 0.001328 | PASS |
| biomd0000000059 | 6 | PASS | 9.295 | 0.2101 | 25.41 | 0.1196 | 0.9102 | 0.001781 | PASS |
| biomd0000000060 | 4 | PASS | 1.668 | 0.01976 | 20.85 | 0.03307 | 0.2864 | 0.001799 | PASS |
| biomd0000000061 | 25 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000062 | 4 | PASS | 2.244 | 0.01509 | 21.73 | 0.02368 | 0.3291 | 0.0009989 | PASS |
| biomd0000000063 | 9 | PASS | 11.16 | 0.9001 | 51.17 | 0.1577 | 0.9875 | 0.00327 | PASS |
| biomd0000000064 | 26 | PASS | 12.22 | 1.236 | 34.39 | 0.9016 | 1.649 | 0.007107 | PASS |
| biomd0000000065 | 9 | PASS | 2.26 | 0.03147 | 25.37 | 0.04761 | 0.4138 | 0.001215 | PASS |
| biomd0000000066 | 11 | PASS | 4.528 | 0.2718 | 22.87 | 0.1228 | 0.4242 | 0.001687 | PASS |
| biomd0000000067 | 8 | PASS | 2.164 | 0.04495 | 25.17 | 0.06004 | 0.3198 | 0.001721 | PASS |
| biomd0000000068 | 9 | PASS | 2.022 | 0.007804 | 24.6 | 0.01285 | 0.3033 | 0.0008264 | PASS |
| biomd0000000069 | 10 | PASS | 1.851 | 0.01354 | 22.7 | 0.0309 | 0.3695 | 0.0008916 | PASS |
| biomd0000000070 | 45 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000071 | 27 | PASS | 14.08 | 0.7104 | 31.94 | 0.3963 | 2.626 | 0.002721 | PASS |
| biomd0000000072 | 7 | PASS | 0.3428 | 0.01465 | 19.62 | 0.03772 | 0.3045 | 0.001908 | PASS |
| biomd0000000073 | 16 | PASS | 3.703 | 0.3374 | 20.32 | 0.2269 | 0.3821 | 0.002549 | PASS |
| biomd0000000074 | 19 | PASS | 4.499 | 0.3792 | 21.08 | 0.2749 | 0.4384 | 0.002319 | PASS |
| biomd0000000075 | 13 | DIFF: unattributed (no check decided) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000076 | 3 | PASS | 1.814 | 0.009675 | 26.51 | 0.02438 | 0.2666 | 0.000815 | PASS |
| biomd0000000077 | 8 | DIFF: amici wrong (third engine roadrunner (trajectories), third engine fd_roadrunner (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000078 | 16 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000079 | 3 | PASS | 1.677 | 0.01349 | 22.33 | 0.02811 | 0.3111 | 0.001058 | PASS |
| biomd0000000080 | 10 | PASS | 0.3682 | 0.005489 | 20.82 | 0.01804 | 0.2745 | 0.0006663 | PASS |
| biomd0000000081 | 23 | PASS | 3.146 | 0.1218 | 30.47 | 0.1815 | 0.375 | 0.005343 | PASS |
| biomd0000000082 | 10 | PASS | 0.3415 | 0.005301 | 20.39 | 0.02004 | 0.2899 | 0.0006198 | PASS |
| biomd0000000083 | 19 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000084 | 8 | PASS | 1.955 | 0.0198 | 19.94 | 0.04125 | 0.3066 | 0.001164 | PASS |
| biomd0000000085 | 17 | PASS | 1.862 | 0.02626 | 20.84 | 0.07971 | 0.3894 | 0.0009501 | PASS |
| biomd0000000086 | 17 | PASS | 1.968 | 0.04064 | 21.34 | 0.124 | 0.4851 | 0.001131 | PASS |
| biomd0000000087 | 55 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'G2MRecoveryCompleted) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000088 | 105 | PASS | 5.309 | 3.263 | 33.42 | 4.144 | 1.269 | 0.01135 | PASS |
| biomd0000000089 | 16 | PASS | 4.397 | 0.5666 | 20.8 | 0.2421 | 0.4139 | 0.003718 | PASS |
| biomd0000000090 | 26 | PASS | 2.609 | 0.1823 | 24.79 | 0.09241 | 0.3064 | 0.002384 | PASS |
| biomd0000000091 | 16 | PASS | 1.848 | 0.04823 | 25.05 | 0.1062 | 0.3802 | 0.001939 | PASS |
| biomd0000000092 | 4 | PASS | 0.3164 | 0.002106 | 21.04 | 0.01017 | 0.2893 | 0.000584 | PASS |
| biomd0000000093 | 34 | PASS | 3.107 | 0.2037 | 26.07 | 0.3192 | 0.484 | 0.002197 | PASS |
| biomd0000000094 | 34 | PASS | 3.438 | 0.2036 | 27.26 | 0.3063 | 0.5008 | 0.00232 | PASS |
| biomd0000000095 | 19 | PASS | 4.338 | 0.8301 | 23.75 | 0.295 | 0.5291 | 0.004829 | PASS |
| biomd0000000096 | 19 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_0000002' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000097 | 19 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_0000002' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000098 | 2 | PASS | 2.504 | 0.2341 | 22.03 | 0.1295 | 0.3215 | 0.003647 | PASS |
| biomd0000000099 | 7 | PASS | 0.3564 | 0.01656 | 20.19 | 0.02749 | 0.2993 | 0.001046 | PASS |
| biomd0000000100 | 5 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000101 | 6 | PASS | 1.508 | 0.006463 | 23.71 | 0.01632 | 0.2721 | 0.001478 | PASS |
| biomd0000000102 | 13 | PASS | 1.94 | 0.04071 | 20.42 | 0.08969 | 0.4428 | 0.001058 | PASS |
| biomd0000000103 | 17 | PASS | 2.681 | 0.06001 | 22.14 | 0.1299 | 0.5234 | 0.001353 | PASS |
| biomd0000000104 | 6 | DIFF: amici wrong (third engine roadrunner (trajectories)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000105 | 39 | PASS | 4.827 | 0.04471 | 26.93 | 0.08222 | 0.7346 | 0.001661 | PASS |
| biomd0000000106 | 25 | PASS | 3.655 | 0.273 | 28.74 | 0.3565 | 0.4715 | 0.003769 | PASS |
| biomd0000000107 | 14 | PASS | 2.507 | 0.06118 | 20.84 | 0.07064 | 0.446 | 0.001875 | PASS |
| biomd0000000108 | 9 | PASS | 1.32 | 0.009702 | 25.15 | 0.03402 | 0.2913 | 0.0007378 | PASS |
| biomd0000000109 | 57 | PASS | 3.303 | 0.2749 | 27.96 | 0.4251 | 0.7969 | 0.005001 | PASS |
| biomd0000000110 | 15 | PASS | 1.904 | 0.08608 | 25.11 | 0.1238 | 0.3829 | 0.002109 | PASS |
| biomd0000000111 | 10 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_0000001' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000112 | 10 | PASS | 1.936 | 0.0181 | 23.5 | 0.03911 | 0.4536 | 0.001229 | PASS |
| biomd0000000113 | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000114 | 2 | PASS | 1.85 | 0.01195 | 22.22 | 0.0156 | 0.2756 | 0.001064 | PASS |
| biomd0000000115 | 2 | PASS | 1.818 | 0.02073 | 22.27 | 0.02329 | 0.304 | 0.001317 | PASS |
| biomd0000000116 | 6 | PASS | 1.807 | 0.01715 | 20.59 | 0.03302 | 0.3089 | 0.0007281 | PASS |
| biomd0000000117 | 2 | DIFF: unattributed (no check decided) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000118 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000119 | 1 | PASS | 3.196 | 0.1254 | 23.91 | 0.09151 | 0.4632 | 0.001652 | PASS |
| biomd0000000120 | 5 | PASS | 1.694 | 0.006692 | 23.9 | 0.01614 | 0.2996 | 0.001728 | PASS |
| biomd0000000121 | 6 | PASS | 1.878 | 0.01203 | 25.2 | 0.01256 | 0.3859 | 0.002163 | PASS |
| biomd0000000122 | 14 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_0000001' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000123 | 14 | PASS | 1.966 | 0.02675 | 19.68 | 0.05125 | 0.3975 | 0.001063 | PASS |
| biomd0000000124 | 2 | PASS | 2.759 | 0.04041 | 28.99 | 0.04844 | 0.3118 | 0.00182 | PASS |
| biomd0000000125 | 5 | DIFF: amici wrong (third engine roadrunner (trajectories)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000126 | 9 | PASS |  |  |  |  | 1.373 | 0.003289 | PASS |
| biomd0000000127 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000128 | 3 | PASS | 2.361 | 0.02842 | 27.54 | 0.05318 | 0.2641 | 0.001867 | PASS |
| biomd0000000129 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000130 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000131 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000132 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000133 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000134 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000135 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000136 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000137 | 21 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000138 | 1 | PASS | 2.386 | 0.01938 | 24.26 | 0.03302 | 0.3478 | 0.0008537 | PASS |
| biomd0000000139 | 24 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_0000001' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000140 | 24 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_0000001' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000141 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000142 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000143 | 20 | PASS | 2.138 | 0.07487 | 20.98 | 0.1216 | 0.4186 | 0.002432 | PASS |
| biomd0000000144 | 18 | PASS | 3.757 | 0.1662 | 28.38 | 0.1678 | 0.4646 | 0.004731 | PASS |
| biomd0000000145 | 7 | PASS | 2.714 | 0.07765 | 20.34 | 0.04903 | 0.2644 | 0.001635 | PASS |
| biomd0000000146 | 36 | PASS | 3.743 | 0.416 | 27.44 | 0.4818 | 0.4979 | 0.004266 | PASS |
| biomd0000000147 | 24 | PASS | 2.244 | 0.1216 | 21.3 | 0.236 | 0.5473 | 0.001569 | PASS |
| biomd0000000148 | 7 | PASS | 2.765 | 0.02164 | 36.91 | 0.02161 | 0.2037 | 0.003328 | PASS |
| biomd0000000149 | 28 | PASS | 2.803 | 0.1895 | 23.56 | 0.2847 | 0.3424 | 0.003296 | PASS |
| biomd0000000150 | 4 | PASS | 1.417 | 0.002561 | 22.88 | 0.01033 | 0.2274 | 0.0006644 | PASS |
| biomd0000000151 | 68 | PASS | 2.95 | 0.554 | 27.6 | 0.6859 | 0.6652 | 0.002341 | PASS |
| biomd0000000152 | 64 | PASS | 2.867 | 0.5158 | 36.84 | 0.7484 | 0.6791 | 0.006856 | PASS |
| biomd0000000153 | 75 | PASS | 2.967 | 0.7512 | 36.45 | 1.084 | 0.86 | 0.00725 | PASS |
| biomd0000000154 | 2 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "delay" of type "<class 'sbmlmath.cfunction.Delay'>" as part of a : "d) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000155 | 2 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "delay" of type "<class 'sbmlmath.cfunction.Delay'>" as part of a : "d) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000156 | 3 | PASS | 1.341 | 0.008629 | 21.29 | 0.02536 | 0.3184 | 0.001319 | PASS |
| biomd0000000157 | 3 | PASS | 1.567 | 0.01146 | 21.96 | 0.02727 | 0.2675 | 0.001644 | PASS |
| biomd0000000158 | 3 | PASS | 1.592 | 0.0128 | 27.06 | 0.02796 | 0.2781 | 0.002402 | PASS |
| biomd0000000159 | 3 | PASS | 1.343 | 0.004109 | 19.58 | 0.01251 | 0.3094 | 0.0007527 | PASS |
| biomd0000000160 | 25 | PASS | 2.69 | 0.2272 | 27.21 | 0.266 | 0.3371 | 0.002671 | PASS |
| biomd0000000161 | 46 | UNSUPPORTED (bngsim: SensitivityRefusedForParametersError: Forward sensitivity: at t=0.000181789 the state is held within a few ulp of the su) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000162 | 32 | PASS | 8.756 | 2.108 | 40.06 | 2.036 | 1.097 | 0.009987 | PASS |
| biomd0000000163 | 16 | PASS | 1.982 | 0.03095 | 21.34 | 0.05206 | 0.3893 | 0.001493 | PASS |
| biomd0000000164 | 26 | PASS | 3.717 | 0.1628 | 30.15 | 0.1856 | 0.4721 | 0.004249 | PASS |
| biomd0000000165 | 37 | PASS | 3.284 | 0.19 | 34.06 | 0.248 | 0.4544 | 0.004435 | PASS |
| biomd0000000166 | 3 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000167 | 9 | PASS | 2.033 | 0.01162 | 29.87 | 0.02586 | 0.3999 | 0.001467 | PASS |
| biomd0000000168 | 7 | PASS | 1.848 | 0.02445 | 22.24 | 0.04341 | 0.33 | 0.001312 | PASS |
| biomd0000000169 | 11 | PASS | 2.545 | 0.04277 | 20.6 | 0.07235 | 0.3988 | 0.001435 | PASS |
| biomd0000000170 | 7 | PASS | 2.118 | 0.05093 | 20.53 | 0.04433 | 0.3168 | 0.001276 | PASS |
| biomd0000000171 | 12 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000172 | 25 | PASS | 6.123 | 0.927 | 34.11 | 0.9024 | 0.6285 | 0.004664 | PASS |
| biomd0000000173 | 26 | PASS | 2.335 | 0.02126 | 31.41 | 0.05802 | 0.5525 | 0.001974 | PASS |
| biomd0000000174 | 4 | PASS | 2.41 | 0.02044 | 20.95 | 0.0272 | 0.3311 | 0.0009468 | PASS |
| biomd0000000175 | 120 | PASS | 10.37 | 4.393 | 25.1 | 5.119 | 2.982 | 0.01214 | PASS |
| biomd0000000176 | 25 | PASS | 6.571 | 0.5281 | 34.88 | 0.5661 | 0.656 | 0.002278 | PASS |
| biomd0000000177 | 28 | PASS | 6.88 | 0.7091 | 34.76 | 0.7512 | 0.7378 | 0.004467 | PASS |
| biomd0000000178 | 6 | PASS | 1.284 | 0.004431 | 21.22 | 0.01717 | 0.3301 | 0.001052 | PASS |
| biomd0000000179 | 7 | PASS | 2.164 | 0.03049 | 23.78 | 0.03153 | 0.3183 | 0.001908 | PASS |
| biomd0000000180 | 8 | PASS | 2.424 | 0.04489 | 23.79 | 0.03731 | 0.3499 | 0.002305 | PASS |
| biomd0000000181 | 6 | PASS | 3.758 | 0.05954 | 22.15 | 0.04823 | 0.2733 | 0.001164 | PASS |
| biomd0000000182 | 37 | PASS | 4.418 | 0.2233 | 28.35 | 0.2997 | 0.6159 | 0.003158 | PASS |
| biomd0000000183 | 67 | PASS | 10.95 | 0.2537 | 31.49 | 0.3474 | 3.172 | 0.007698 | PASS |
| biomd0000000184 | 3 | PASS | 2.63 | 0.09133 | 21.12 | 0.0381 | 0.2175 | 0.001566 | PASS |
| biomd0000000185 | 8 | PASS | 2.443 | 0.0437 | 21.73 | 0.04527 | 0.3681 | 0.001713 | PASS |
| biomd0000000186 | 11 | PASS | 1.64 | 0.01425 | 22.08 | 0.02983 | 0.2994 | 0.001587 | PASS |
| biomd0000000187 | 11 | PASS | 1.594 | 0.01375 | 22.59 | 0.0298 | 0.3326 | 0.001555 | PASS |
| biomd0000000188 | 20 | PASS | 1.879 | 0.02197 | 29.94 | 0.05188 | 0.3346 | 0.001869 | PASS |
| biomd0000000189 | 18 | PASS | 1.656 | 0.01639 | 28.27 | 0.037 | 0.2743 | 0.001847 | PASS |
| biomd0000000190 | 11 | PASS | 3.688 | 0.1213 | 31.28 | 0.1304 | 0.3981 | 0.001835 | PASS |
| biomd0000000191 | 3 | PASS | 2.065 | 0.01313 | 26.25 | 0.02684 | 0.3191 | 0.0008727 | PASS |
| biomd0000000192 | 13 | PASS | 1.46 | 0.02506 | 24.74 | 0.03958 | 0.3146 | 0.001488 | PASS |
| biomd0000000193 | 8 | PASS | 1.594 | 0.007683 | 23.99 | 0.01953 | 0.2856 | 0.00134 | PASS |
| biomd0000000194 | 5 | PASS | 1.541 | 0.003792 | 24.66 | 0.01101 | 0.2747 | 0.001163 | PASS |
| biomd0000000195 | 11 | PASS | 6.203 | 0.1956 | 29.09 | 0.1382 | 0.7418 | 0.00344 | PASS |
| biomd0000000197 | 7 | PASS | 1.723 | 0.01005 | 20.83 | 0.02279 | 0.3069 | 0.0009667 | PASS |
| biomd0000000198 | 12 | PASS | 1.434 | 0.01715 | 26.6 | 0.03527 | 0.2975 | 0.001529 | PASS |
| biomd0000000199 | 15 | PASS | 1.509 | 0.01499 | 24.83 | 0.029 | 0.2667 | 0.001341 | PASS |
| biomd0000000200 | 22 | PASS | 1.947 | 0.08897 | 27.96 | 0.1467 | 0.5095 | 0.001593 | PASS |
| biomd0000000201 | 26 | PASS | 4.33 | 0.425 | 28.34 | 0.3571 | 0.4481 | 0.003039 | PASS |
| biomd0000000202 | 9 | PASS | 3.15 | 0.1347 | 23.66 | 0.1215 | 0.3395 | 0.001836 | PASS |
| biomd0000000203 | 12 | PASS | 2.39 | 0.03176 | 26.84 | 0.05969 | 0.2437 | 0.001093 | PASS |
| biomd0000000204 | 12 | PASS | 2.623 | 0.03249 | 28.96 | 0.05731 | 0.3697 | 0.001095 | PASS |
| biomd0000000205 | 194 | PASS | 3.886 | 7.93 | 25.72 | 8.124 | 2.134 | 0.01237 | PASS |
| biomd0000000206 | 9 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000207 | 6 | PASS | 2.185 | 0.02431 | 22.97 | 0.0459 | 0.3215 | 0.001065 | PASS |
| biomd0000000208 | 6 | PASS | 1.5 | 0.01281 | 22.78 | 0.03003 | 0.2514 | 0.001572 | PASS |
| biomd0000000209 | 20 | PASS | 2.664 | 0.06941 | 26.3 | 0.1343 | 0.2875 | 0.00136 | PASS |
| biomd0000000210 | 18 | PASS | 2.639 | 0.04099 | 25.85 | 0.06918 | 0.4084 | 0.001241 | PASS |
| biomd0000000211 | 27 | PASS | 5.053 | 1.058 | 30.25 | 0.9893 | 0.5837 | 0.006115 | PASS |
| biomd0000000212 | 31 | PASS | 4.438 | 0.2661 | 28.76 | 0.1705 | 0.4513 | 0.002262 | PASS |
| biomd0000000213 | 14 | PASS | 2.58 | 0.07463 | 24.41 | 0.0842 | 0.2724 | 0.001384 | PASS |
| biomd0000000214 | 16 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000215 | 7 | PASS | 1.759 | 0.01761 | 22.26 | 0.03819 | 0.3261 | 0.001043 | PASS |
| biomd0000000216 | 6 | PASS | 2.09 | 0.01787 | 20.89 | 0.02816 | 0.3947 | 0.001018 | PASS |
| biomd0000000217 | 22 | PASS | 13.93 | 1.874 | 61.3 | 1.012 | 1.297 | 0.003475 | PASS |
| biomd0000000218 | 13 | PASS | 3.925 | 0.2148 | 29.47 | 0.2916 | 0.4044 | 0.002231 | PASS |
| biomd0000000219 | 13 | PASS | 4 | 0.2856 | 27.29 | 0.2495 | 0.4144 | 0.002469 | PASS |
| biomd0000000220 | 58 | PASS | 2.581 | 0.2333 | 21.54 | 0.3873 | 0.4699 | 0.001913 | PASS |
| biomd0000000221 | 12 | PASS | 3.358 | 0.1537 | 28.22 | 0.2067 | 0.344 | 0.002161 | PASS |
| biomd0000000222 | 12 | PASS | 3.469 | 0.161 | 28.21 | 0.1812 | 0.3458 | 0.002172 | PASS |
| biomd0000000223 | 86 | PASS | 6.774 | 1.659 | 28.65 | 1.583 | 1.498 | 0.004933 | PASS |
| biomd0000000224 | 4 | PASS | 1.886 | 0.01289 | 21.35 | 0.03027 | 0.3192 | 0.00105 | PASS |
| biomd0000000225 | 5 | PASS | 3.622 | 0.07039 | 29.66 | 0.0369 | 0.2656 | 0.001248 | PASS |
| biomd0000000226 | 24 | PASS | 1.883 | 0.02782 | 24.68 | 0.06324 | 0.379 | 0.0009879 | PASS |
| biomd0000000227 | 60 | PASS | 3.624 | 0.2993 | 28.58 | 0.4 | 0.507 | 0.003563 | PASS |
| biomd0000000228 | 9 | PASS | 2.422 | 0.03559 | 21.83 | 0.07097 | 0.4172 | 0.001002 | PASS |
| biomd0000000229 | 7 | PASS | 1.572 | 0.01341 | 21.42 | 0.02574 | 0.2883 | 0.0008958 | PASS |
| biomd0000000230 | 26 | PASS | 2.756 | 0.09614 | 25.43 | 0.2078 | 0.3382 | 0.001431 | PASS |
| biomd0000000231 | 6 | PASS | 1.595 | 0.005997 | 23.86 | 0.01616 | 0.3282 | 0.0007919 | PASS |
| biomd0000000232 | 14 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000233 | 4 | PASS | 1.517 | 0.00453 | 26.16 | 0.01122 | 0.2308 | 0.0009472 | PASS |
| biomd0000000234 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000235 | 622 | PASS |  |  |  |  |  |  | EXCEPTION |
| biomd0000000236 | 7 | PASS | 3.591 | 0.09788 | 29.38 | 0.04731 | 0.2976 | 0.001186 | PASS |
| biomd0000000237 | 26 | PASS | 2.638 | 0.1247 | 31.07 | 0.1818 | 0.5502 | 0.003933 | PASS |
| biomd0000000238 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000239 | 59 | PASS | 16.37 | 4.048 | 37.03 | 4.918 | 2.327 | 0.005213 | PASS |
| biomd0000000240 | 6 | PASS | 2.09 | 0.01126 | 21.92 | 0.0294 | 0.3057 | 0.000798 | PASS |
| biomd0000000241 | 5 | PASS | 1.533 | 0.02183 | 26.52 | 0.0415 | 0.2502 | 0.003486 | PASS |
| biomd0000000242 | 6 | PASS | 2.043 | 0.01949 | 21.06 | 0.03698 | 0.3945 | 0.0009401 | PASS |
| biomd0000000243 | 23 | PASS | 0.5991 | 0.04044 | 21.27 | 0.08158 | 0.3928 | 0.00198 | PASS |
| biomd0000000244 | 47 | PASS | 22.23 | 6.371 | 39.63 | 1.561 | 2.249 | 0.008838 | PASS |
| biomd0000000245 | 11 | PASS | 3.339 | 0.07472 | 32.27 | 0.09225 | 0.4114 | 0.001498 | PASS |
| biomd0000000246 | 29 | TIMEOUT (amici, bngsim: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| biomd0000000247 | 31 | PASS | 19.18 | 3.28 | 79.28 | 1.389 | 1.913 | 0.0105 | PASS |
| biomd0000000248 | 9 | PASS | 5.337 | 0.2333 | 34.44 | 0.1765 | 0.4579 | 0.003181 | PASS |
| biomd0000000249 | 9 | PASS | 2.358 | 0.03953 | 26.57 | 0.07745 | 0.4119 | 0.002894 | PASS |
| biomd0000000250 | 49 | PASS | 5.245 | 1.22 | 29.14 | 0.7611 | 0.875 | 0.003201 | PASS |
| biomd0000000251 | 10 | PASS | 2.15 | 0.03838 | 22.17 | 0.03887 | 0.3303 | 0.001362 | PASS |
| biomd0000000252 | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -99 (too much work: it used up its step budget for the whole run, AMIC) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000253 | 6 | PASS | 2.669 | 0.03008 | 24.29 | 0.04465 | 0.2306 | 0.001223 | PASS |
| biomd0000000254 | 4 | PASS | 1.509 | 0.003754 | 20.63 | 0.01096 | 0.2843 | 0.0006993 | PASS |
| biomd0000000255 | 504 | PASS | 29.45 | 4.962 | 87.64 | 11.34 | 27.79 | 0.0263 | PASS |
| biomd0000000256 | 27 | PASS | 2.993 | 0.2207 | 29.06 | 0.2689 | 0.5661 | 0.004173 | PASS |
| biomd0000000257 | 11 | PASS | 1.562 | 0.02392 | 24.89 | 0.04582 | 0.3278 | 0.001294 | PASS |
| biomd0000000258 | 3 | PASS | 2.017 | 0.007339 | 21.65 | 0.01684 | 0.3045 | 0.000809 | PASS |
| biomd0000000259 | 17 | PASS | 1.935 | 0.0443 | 21.03 | 0.08747 | 0.3516 | 0.001382 | PASS |
| biomd0000000260 | 17 | PASS | 1.996 | 0.04246 | 21.14 | 0.09354 | 0.3367 | 0.001379 | PASS |
| biomd0000000261 | 17 | PASS | 2.253 | 0.04051 | 20.96 | 0.08537 | 0.3794 | 0.001341 | PASS |
| biomd0000000262 | 11 | PASS | 1.833 | 0.01505 | 29.52 | 0.03502 | 0.32 | 0.001523 | PASS |
| biomd0000000263 | 11 | PASS | 1.655 | 0.01609 | 28.32 | 0.03606 | 0.3181 | 0.001513 | PASS |
| biomd0000000264 | 14 | PASS | 1.79 | 0.02378 | 29.17 | 0.04459 | 0.3717 | 0.001743 | PASS |
| biomd0000000265 | 23 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'divisionEvent' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000266 | 8 | PASS |  |  |  |  | 2.004 | 0.001168 | PASS |
| biomd0000000267 | 4 | PASS | 1.254 | 0.002374 | 19.75 | 0.00899 | 0.2266 | 0.0006949 | PASS |
| biomd0000000268 | 44 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000269 | 18 | PASS | 2.168 | 0.05966 | 24.69 | 0.07281 | 0.388 | 0.001696 | PASS |
| biomd0000000270 | 33 | PASS | 1.547 | 0.1035 | 25.83 | 0.209 | 0.4363 | 0.003465 | PASS |
| biomd0000000271 | 6 | PASS | 1.558 | 0.004996 | 21.35 | 0.01606 | 0.326 | 0.0007757 | PASS |
| biomd0000000272 | 6 | PASS | 1.589 | 0.003792 | 21.15 | 0.01418 | 0.2843 | 0.0007054 | PASS |
| biomd0000000273 | 19 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000274 | 3 | PASS | 1.654 | 0.005404 | 20.52 | 0.02427 | 0.3482 | 0.0006558 | PASS |
| biomd0000000275 | 5 | PASS | 2.013 | 0.02551 | 21.28 | 0.035 | 0.305 | 0.001218 | PASS |
| biomd0000000276 | 3 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000277 | 3 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000278 | 3 | PASS | 2.615 | 0.01765 | 28.34 | 0.03827 | 0.3242 | 0.001948 | PASS |
| biomd0000000279 | 3 | PASS | 2.894 | 0.0274 | 34.1 | 0.0199 | 0.203 | 0.002923 | PASS |
| biomd0000000280 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000281 | 32 | PASS | 1.785 | 0.04392 | 24.03 | 0.07701 | 0.458 | 0.002714 | PASS |
| biomd0000000282 | 6 | PASS | 1.416 | 0.004127 | 26.56 | 0.012 | 0.2601 | 0.001041 | PASS |
| biomd0000000283 | 4 | PASS | 1.518 | 0.003644 | 22.71 | 0.01295 | 0.2603 | 0.001245 | PASS |
| biomd0000000284 | 9 | PASS |  |  |  |  | 0.3735 | 0.002346 | PASS |
| biomd0000000285 | 27 | UNSUPPORTED (bngsim: SensitivityRefusedDuringRunError: Forward sensitivity: event 'PIcellDeath' fires at t=2.74613e-27 where its trigger, whi) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000286 | 59 | PASS | 4.603 | 0.2642 | 29.57 | 0.3766 | 0.6745 | 0.004262 | PASS |
| biomd0000000287 | 23 | PASS | 2.302 | 0.03991 | 30.18 | 0.1002 | 0.3842 | 0.002149 | PASS |
| biomd0000000288 | 19 | PASS | 3.57 | 0.2001 |  |  | 0.3895 | 0.002791 | PASS (amici not timed: RuntimeError: AMICI simulation failed with status -10) |
| biomd0000000289 | 5 | PASS | 1.552 | 0.009694 | 25.11 | 0.02681 | 0.2424 | 0.0009386 | PASS |
| biomd0000000290 | 5 | PASS | 1.727 | 0.01021 | 24.83 | 0.02954 | 0.2533 | 0.0009477 | PASS |
| biomd0000000291 | 10 | PASS | 2.203 | 0.01936 | 28.91 | 0.03233 | 0.4318 | 0.001372 | PASS |
| biomd0000000292 | 6 | PASS | 1.178 | 0.005123 | 26.11 | 0.01288 | 0.2297 | 0.0008145 | PASS |
| biomd0000000293 | 136 | PASS | 14.46 | 1.281 | 32.62 | 1.775 | 3.404 | 0.007376 | PASS |
| biomd0000000294 | 11 | PASS | 2.62 | 0.05207 | 23.64 | 0.09244 | 0.2936 | 0.002911 | PASS |
| biomd0000000295 | 5 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000296 | 7 | PASS | 1.636 | 0.01024 | 24.66 | 0.02149 | 0.3245 | 0.0008819 | PASS |
| biomd0000000297 | 19 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_0000004' has a) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000298 | 10 | PASS | 2.752 | 0.07101 | 18.95 | 0.07611 | 0.2439 | 0.001508 | PASS |
| biomd0000000299 | 3 | PASS | 1.501 | 0.01278 | 20.19 | 0.01934 | 0.2461 | 0.001052 | PASS |
| biomd0000000300 | 16 | PASS | 3.513 | 0.01338 | 24.32 | 0.01942 | 0.4196 | 0.001376 | PASS |
| biomd0000000301 | 8 | PASS | 2.31 | 0.05159 | 29.86 | 0.05135 | 0.3496 | 0.00384 | PASS |
| biomd0000000302 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000303 | 42 | PASS | 2.634 | 0.2627 | 24.46 | 0.3994 | 0.5027 | 0.002334 | PASS |
| biomd0000000304 | 5 | PASS | 2.753 | 0.023 | 23.93 | 0.02782 | 0.4382 | 0.0008579 | PASS |
| biomd0000000305 | 9 | PASS | 2.888 | 0.01442 | 28.44 | 0.02431 | 0.2446 | 0.001133 | PASS |
| biomd0000000306 | 5 | PASS | 1.945 | 0.005225 | 24.51 | 0.01684 | 0.3065 | 0.0007363 | PASS |
| biomd0000000307 | 5 | PASS | 1.994 | 0.004899 | 24.36 | 0.01475 | 0.2964 | 0.0007185 | PASS |
| biomd0000000308 | 6 | PASS | 1.624 | 0.005945 | 25.97 | 0.01713 | 0.2807 | 0.0006814 | PASS |
| biomd0000000309 | 4 | PASS | 1.804 | 0.008236 | 24.59 | 0.01911 | 0.2806 | 0.001089 | PASS |
| biomd0000000310 | 4 | PASS | 1.834 | 0.004117 | 24.7 | 0.01252 | 0.2845 | 0.0007049 | PASS |
| biomd0000000311 | 4 | PASS | 1.784 | 0.004181 | 23.79 | 0.01197 | 0.2736 | 0.0006961 | PASS |
| biomd0000000312 | 3 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000313 | 16 | PASS | 1.686 | 0.02675 | 26.71 | 0.06325 | 0.3377 | 0.001349 | PASS |
| biomd0000000314 | 12 | PASS | 1.572 | 0.01294 | 26.22 | 0.02869 | 0.3191 | 0.001113 | PASS |
| biomd0000000315 | 20 | PASS | 1.737 | 0.1024 | 23.54 | 0.1564 | 0.4387 | 0.001983 | PASS |
| biomd0000000316 | 3 | PASS | 1.481 | 0.007821 | 26.49 | 0.01079 | 0.303 | 0.003363 | PASS |
| biomd0000000317 | 4 | PASS | 1.641 | 0.01211 | 27.78 | 0.01626 | 0.2791 | 0.002973 | PASS |
| biomd0000000318 | 7 | DIFF: amici wrong (third engine roadrunner (trajectories), third engine fd_roadrunner (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000319 | 3 | PASS | 1.653 | 0.005422 | 20.31 | 0.01822 | 0.2935 | 0.000688 | PASS |
| biomd0000000320 | 9 | PASS | 2.104 | 0.03067 | 21.44 | 0.0577 | 0.3532 | 0.001512 | PASS |
| biomd0000000321 | 3 | PASS | 1.72 | 0.008841 | 22.67 | 0.01772 | 0.272 | 0.001095 | PASS |
| biomd0000000322 | 4 | PASS | 1.969 | 0.01857 | 21.74 | 0.02346 | 0.3165 | 0.001127 | PASS |
| biomd0000000323 | 3 | PASS | 2.202 | 0.02973 | 20.46 | 0.02879 | 0.3374 | 0.001808 | PASS |
| biomd0000000324 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000325 | 6 | PASS | 1.478 | 0.007402 | 24.69 | 0.02624 | 0.2707 | 0.0007275 | PASS |
| biomd0000000326 | 71 | PASS | 5.584 | 0.4397 | 27.56 | 0.4455 | 0.8258 | 0.006797 | PASS |
| biomd0000000327 | 8 | UNSUPPORTED (amici, bngsim: CalledProcessError: Command '['/vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.21.0/.pixi/envs/default/) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000328 | 18 | PASS | 3.024 | 0.06878 | 22.35 | 0.1065 | 0.3209 | 0.001803 | PASS |
| biomd0000000329 | 3 | PASS | 1.675 | 0.03067 | 21.2 | 0.05931 | 0.2658 | 0.002134 | PASS |
| biomd0000000330 | 5 | PASS | 1.85 | 0.01779 | 19.86 | 0.03956 | 0.3783 | 0.001052 | PASS |
| biomd0000000331 | 7 | PASS | 2.457 | 0.1127 | 18.66 | 0.1536 | 0.236 | 0.002857 | PASS |
| biomd0000000332 | 78 | PASS | 5.615 | 1.119 | 26.4 | 1.303 | 0.9281 | 0.004267 | PASS |
| biomd0000000333 | 54 | PASS | 3.894 | 0.5183 | 20.39 | 0.5563 | 0.5868 | 0.003293 | PASS |
| biomd0000000334 | 74 | PASS | 5.435 | 1.115 | 25.36 | 1.249 | 0.8756 | 0.004548 | PASS |
| biomd0000000335 | 34 | PASS | 1.659 | 0.06628 | 21.33 | 0.1327 | 0.4598 | 0.001207 | PASS |
| biomd0000000336 | 18 | DIFF: bngsim wrong (third engine fd_roadrunner (sensitivities), tight tolerance (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000337 | 3 | PASS | 1.389 | 0.003908 | 23.18 | 0.008221 | 0.228 | 0.001057 | PASS |
| biomd0000000338 | 54 | DIFF: amici wrong (third engine roadrunner (trajectories)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000339 | 54 | DIFF: amici wrong (third engine roadrunner (trajectories)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000340 | 54 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000341 | 3 | PASS | 1.44 | 0.005962 | 19.67 | 0.01629 | 0.2606 | 0.0007173 | PASS |
| biomd0000000342 | 21 | PASS | 2.534 | 0.06806 | 31.77 | 0.1135 | 0.5585 | 0.00364 | PASS |
| biomd0000000343 | 26 | PASS | 1.84 | 0.04413 | 24.4 | 0.05892 | 0.3621 | 0.003606 | PASS |
| biomd0000000344 | 54 | PASS | 8.037 | 0.3929 | 32.03 | 0.5625 | 0.9828 | 0.006602 | PASS |
| biomd0000000345 | 13 | PASS | 2.113 | 0.02115 | 26.21 | 0.0633 | 0.4231 | 0.00127 | PASS |
| biomd0000000346 | 2 | PASS | 1.417 | 0.00812 | 19.19 | 0.01764 | 0.3146 | 0.001467 | PASS |
| biomd0000000347 | 26 | PASS | 2.948 | 0.102 | 26.45 | 0.1248 | 0.3835 | 0.002194 | PASS |
| biomd0000000348 | 7 | PASS | 8.886 | 0.3749 | 25.34 | 0.1304 | 0.8075 | 0.00175 | PASS |
| biomd0000000349 | 7 | PASS | 6.568 | 0.2036 | 27.09 | 0.1381 | 0.6036 | 0.001746 | PASS |
| biomd0000000350 | 14 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000351 | 6 | PASS | 2.225 | 0.02139 | 23.16 | 0.04603 | 0.361 | 0.001566 | PASS |
| biomd0000000352 | 6 | PASS | 2.346 | 0.02119 | 20.87 | 0.03589 | 0.3339 | 0.0009572 | PASS |
| biomd0000000353 | 28 | REFERENCE_FAILED (amici: CalledProcessError: Command '['/vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.21.0/.pixi/envs/default/) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000354 | 6 | PASS | 2.162 | 0.02762 | 23.68 | 0.05988 | 0.3763 | 0.001222 | PASS |
| biomd0000000355 | 9 | PASS | 2.633 | 0.0423 | 23.53 | 0.07946 | 0.2863 | 0.001352 | PASS |
| biomd0000000356 | 32 | PASS | 4.528 | 0.4695 | 25.65 | 0.4734 | 0.5914 | 0.002754 | PASS |
| biomd0000000357 | 9 | PASS | 0.4658 | 0.008523 | 21.75 | 0.02528 | 0.3464 | 0.0008571 | PASS |
| biomd0000000358 | 12 | PASS | 1.542 | 0.04093 | 25.7 | 0.07534 | 0.2969 | 0.002865 | PASS |
| biomd0000000359 | 9 | PASS | 0.4238 | 0.01599 | 21.26 | 0.05075 | 0.3228 | 0.001337 | PASS |
| biomd0000000360 | 9 | PASS | 0.438 | 0.01381 | 20.28 | 0.03648 | 0.3054 | 0.001393 | PASS |
| biomd0000000361 | 8 | PASS | 0.3657 | 0.0123 | 21.32 | 0.03211 | 0.3307 | 0.001361 | PASS |
| biomd0000000362 | 34 | DIFF: bngsim wrong (third engine roadrunner (trajectories), tight tolerance (trajectories)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000363 | 4 | PASS | 0.319 | 0.002303 | 21.32 | 0.00979 | 0.305 | 0.0006133 | PASS |
| biomd0000000364 | 14 | PASS | 0.4703 | 0.02033 | 23.2 | 0.05412 | 0.314 | 0.001057 | PASS |
| biomd0000000365 | 30 | PASS | 0.8639 | 0.01416 | 21.25 | 0.0375 | 0.5446 | 0.001019 | PASS |
| biomd0000000366 | 12 | PASS | 1.633 | 0.01448 | 27.5 | 0.03091 | 0.3115 | 0.001127 | PASS |
| biomd0000000367 | 3 | PASS | 1.415 | 0.004742 | 19.14 | 0.01186 | 0.2697 | 0.0007499 | PASS |
| biomd0000000368 | 8 | PASS | 1.61 | 0.008089 | 19.42 | 0.01867 | 0.297 | 0.0008496 | PASS |
| biomd0000000369 | 7 | PASS | 1.634 | 0.01237 | 20.63 | 0.02494 | 0.3077 | 0.001261 | PASS |
| biomd0000000370 | 32 | REFERENCE_FAILED (amici: CalledProcessError: Command '['/vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.21.0/.pixi/envs/default/) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000371 | 3 | PASS | 1.83 | 0.0105 | 23.37 | 0.02281 | 0.2619 | 0.0007711 | PASS |
| biomd0000000372 | 6 | PASS | 2.37 | 0.0204 | 21.87 | 0.03171 | 0.208 | 0.0008895 | PASS |
| biomd0000000373 | 7 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for this model: it has no analytic sensitivity right-h) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000374 | 5 | DIFF: both wrong (tight tolerance (trajectories)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000375 | 5 | DIFF: bngsim wrong (tight tolerance (trajectories)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000376 | 11 | DIFF: unattributed (no check decided) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000377 | 4 | PASS | 2.02 | 1.153 | 22.88 | 1.046 | 0.1988 | 0.02755 | PASS |
| biomd0000000378 | 6 | PASS | 3.465 | 3.091 | 24.34 | 1.643 | 0.3422 | 0.0228 | PASS |
| biomd0000000379 | 12 | PASS | 2.939 | 0.05783 | 24.93 | 0.07863 | 0.2842 | 0.001416 | PASS |
| biomd0000000380 | 16 | PASS | 3.721 | 0.1312 | 28.15 | 0.1275 | 0.3702 | 0.001483 | PASS |
| biomd0000000381 | 5 | PASS | 1.561 | 0.02089 | 22.47 | 0.05399 | 0.2915 | 0.001355 | PASS |
| biomd0000000382 | 6 | PASS | 2.243 | 0.009873 | 23.28 | 0.01635 | 0.3237 | 0.0008637 | PASS |
| biomd0000000383 | 6 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for this model: it has no analytic sensitivity right-h) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000384 | 6 | PASS | 1.883 | 0.07868 | 26.56 | 0.01916 | 0.3625 | 0.0018 | PASS |
| biomd0000000385 | 6 | PASS | 19.64 | 1.187 | 264.5 | 0.02824 | 0.5513 | 0.03511 | PASS |
| biomd0000000386 | 6 | PASS | 7.88 | 0.2593 | 32.91 | 0.01734 | 2.731 | 0.01152 | PASS |
| biomd0000000387 | 7 | PASS | 2.482 | 2.198 | 24.44 | 0.01956 | 0.54 | 0.003801 | PASS |
| biomd0000000388 | 8 | PASS | 1.913 | 0.02247 | 25.01 | 0.0364 | 0.3016 | 0.001335 | PASS |
| biomd0000000389 | 22 | PASS | 1.559 | 0.03262 | 25.77 | 0.05816 | 0.3648 | 0.001397 | PASS |
| biomd0000000390 | 11 | PASS | 2.958 | 0.03369 | 26.2 | 0.04497 | 0.3114 | 0.001281 | PASS |
| biomd0000000391 | 22 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000392 | 53 | PASS | 10.88 | 1.858 | 37.74 | 1.283 | 2.572 | 0.00783 | PASS |
| biomd0000000393 | 58 | TIMEOUT (bngsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: first solve)) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| biomd0000000394 | 23 | PASS | 2.909 | 0.09407 | 27.37 | 0.1252 | 0.3162 | 0.001894 | PASS |
| biomd0000000395 | 23 | PASS | 1.849 | 0.04702 | 24.27 | 0.08728 | 0.3545 | 0.001576 | PASS |
| biomd0000000396 | 36 | PASS | 3.885 | 0.2052 | 28.23 | 0.2527 | 0.4739 | 0.002369 | PASS |
| biomd0000000397 | 50 | PASS | 2.694 | 0.2286 | 25.45 | 0.3345 | 0.4121 | 0.002609 | PASS |
| biomd0000000398 | 27 | PASS | 3.482 | 0.08692 | 29.04 | 0.1198 | 0.3564 | 0.001977 | PASS |
| biomd0000000399 | 100 | PASS | 9.449 | 2.899 | 31.7 | 5.666 | 1.636 | 0.0247 | PASS |
| biomd0000000400 | 13 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000401 | 3 | PASS | 2.825 | 0.02318 | 33.53 | 0.01782 | 0.2081 | 0.00235 | PASS |
| biomd0000000402 | 4 | PASS | 3.8 | 0.04321 | 41.93 | 0.02969 | 0.2642 | 0.002778 | PASS |
| biomd0000000403 | 4 | PASS | 3.868 | 0.0462 | 45.09 | 0.03032 | 0.2747 | 0.002891 | PASS |
| biomd0000000404 | 29 | PASS | 2.587 | 0.1308 | 30.25 | 0.6052 | 0.4676 | 0.003588 | PASS |
| biomd0000000405 | 6 | PASS | 1.319 | 0.01259 | 23.87 | 0.02586 | 0.3455 | 0.001871 | PASS |
| biomd0000000406 | 49 | PASS | 10 | 0.801 | 28.07 | 0.5667 | 1.233 | 0.004204 | PASS |
| biomd0000000407 | 47 | DIFF: bngsim wrong (third engine fd_roadrunner (sensitivities), tight tolerance (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000408 | 10 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000409 | 24 | PASS | 3.623 | 0.162 | 26.16 | 0.1929 | 0.391 | 0.002281 | PASS |
| biomd0000000410 | 53 | PASS | 3.632 | 0.7661 | 21.52 | 0.7659 | 0.738 | 0.002437 | PASS |
| biomd0000000411 | 10 | PASS | 3.835 | 0.242 | 26.32 | 0.1886 | 0.3463 | 0.003677 | PASS |
| biomd0000000412 | 79 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000413 | 5 | PASS | 1.533 | 0.005855 | 21.18 | 0.01809 | 0.2571 | 0.0007734 | PASS |
| biomd0000000414 | 1 | PASS | 1.375 | 0.002083 | 21.29 | 0.008451 | 0.2925 | 0.0005884 | PASS |
| biomd0000000415 | 10 | PASS | 1.668 | 0.006179 | 22.17 | 0.01781 | 0.2916 | 0.0008284 | PASS |
| biomd0000000416 | 32 | PASS | 4.085 | 0.4251 | 22.37 | 0.4491 | 0.4656 | 0.005892 | PASS |
| biomd0000000417 | 1 | PASS | 3.12 | 0.01909 | 22.75 | 0.01341 | 0.1676 | 0.0007868 | PASS |
| biomd0000000418 | 1 | PASS | 3.843 | 0.02219 | 23.2 | 0.01254 | 0.2996 | 0.0007854 | PASS |
| biomd0000000419 | 3 | PASS | 7.296 | 0.09169 | 21.94 | 0.01735 | 0.8715 | 0.0008718 | PASS |
| biomd0000000420 | 2 | PASS | 5.033 | 0.04608 | 21.48 | 0.01769 | 0.3864 | 0.0009431 | PASS |
| biomd0000000421 | 2 | PASS | 5.125 | 0.05085 | 20.56 | 0.01669 | 0.4082 | 0.000824 | PASS |
| biomd0000000422 | 37 | PASS | 2.931 | 0.1562 | 30.11 | 0.2358 | 0.3034 | 0.004551 | PASS |
| biomd0000000423 | 9 | PASS | 1.865 | 0.02818 | 21.42 | 0.0554 | 0.3341 | 0.001423 | PASS |
| biomd0000000424 | 55 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000425 | 1 | PASS | 1.547 | 0.003242 | 22.8 | 0.01001 | 0.2572 | 0.0007044 | PASS |
| biomd0000000426 | 34 | PASS | 13.66 | 3.285 | 46.95 | 2.278 | 1.452 | 0.005094 | PASS |
| biomd0000000427 | 21 | PASS | 4.637 | 0.4969 | 26.25 | 0.4112 | 0.431 | 0.003958 | PASS |
| biomd0000000428 | 31 | PASS | 5.789 | 1.207 | 32.99 | 1.119 | 0.6844 | 0.00653 | PASS |
| biomd0000000429 | 15 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'parameter_1', read once at load for the initial v) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000430 | 27 | PASS | 0.8658 | 0.07151 | 23.63 | 0.141 | 0.4293 | 0.001782 | PASS |
| biomd0000000431 | 27 | PASS | 0.8197 | 0.1075 | 21.01 | 0.1903 | 0.4227 | 0.002086 | PASS |
| biomd0000000432 | 11 | PASS | 3.798 | 0.05226 | 29.34 | 0.05675 | 0.4328 | 0.001171 | PASS |
| biomd0000000433 | 11 | PASS | 3.588 | 0.05036 | 28.3 | 0.08554 | 0.5511 | 0.001135 | PASS |
| biomd0000000434 | 34 | PASS | 2.881 | 0.2308 | 26.22 | 0.2196 | 0.3591 | 0.002741 | PASS |
| biomd0000000435 | 4 | PASS | 2.69 | 0.1253 | 21.67 | 0.04425 | 0.2413 | 0.001641 | PASS |
| biomd0000000436 | 13 | DIFF: amici wrong (third engine roadrunner (trajectories), third engine fd_roadrunner (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000437 | 61 | UNSUPPORTED (amici, bngsim: SBMLException: AMICI does not support SBML elements or measurement channels with ID `time`. This can be fixed by renamin) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000438 | 10 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -43) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000439 | 20 | PASS | 0.6074 | 0.07121 | 24.92 | 0.1215 | 0.4273 | 0.005079 | PASS |
| biomd0000000440 | 11 | PASS | 2.874 | 0.03207 | 26.35 | 0.05139 | 0.4241 | 0.001094 | PASS |
| biomd0000000441 | 11 | PASS | 2.721 | 0.03202 | 28.23 | 0.04834 | 0.4438 | 0.001117 | PASS |
| biomd0000000442 | 13 | PASS | 2.788 | 0.04478 | 25.07 | 0.06476 | 0.3115 | 0.001262 | PASS |
| biomd0000000443 | 19 | PASS | 3.507 | 0.1367 | 26.38 | 0.1464 | 0.3815 | 0.002083 | PASS |
| biomd0000000444 | 18 | PASS | 3.619 | 0.1308 | 27.97 | 0.1389 | 0.3894 | 0.002001 | PASS |
| biomd0000000445 | 32 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000446 | 27 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for this model: it has no analytic sensitivity right-h) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000447 | 13 | PASS | 1.64 | 0.01905 | 20.68 | 0.04646 | 0.3524 | 0.00087 | PASS |
| biomd0000000448 | 27 | PASS | 3.453 | 0.3103 | 21.11 | 0.3335 | 0.3019 | 0.003724 | PASS |
| biomd0000000449 | 27 | PASS | 3.308 | 0.3062 | 21.99 | 0.3621 | 0.3102 | 0.004011 | PASS |
| biomd0000000450 | 53 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000451 | 94 | BAD_TEST (amici, bngsim: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000452 | 109 | PASS | 5.993 | 2.036 | 24.39 | 2.131 | 1.127 | 0.004273 | PASS |
| biomd0000000453 | 109 | PASS | 6.06 | 2.031 | 23.53 | 2.005 | 1.146 | 0.004297 | PASS |
| biomd0000000454 | 8 | PASS | 1.838 | 0.009793 | 25.29 | 0.01659 | 0.3187 | 0.0006229 | PASS |
| biomd0000000455 | 9 | PASS | 1.955 | 0.01719 | 26.85 | 0.02766 | 0.3793 | 0.0009097 | PASS |
| biomd0000000456 | 11 | PASS | 1.863 | 0.01246 | 26.78 | 0.02272 | 0.3547 | 0.0006882 | PASS |
| biomd0000000457 | 166 | DIFF: bngsim wrong (tight tolerance (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000458 | 7 | PASS | 1.627 | 0.01332 | 25.11 | 0.02701 | 0.2999 | 0.001129 | PASS |
| biomd0000000459 | 4 | PASS | 1.307 | 0.009668 | 24.62 | 0.02766 | 0.2492 | 0.001243 | PASS |
| biomd0000000460 | 4 | PASS | 1.238 | 0.006531 | 24.91 | 0.01632 | 0.2206 | 0.0008854 | PASS |
| biomd0000000461 | 4 | PASS | 1.555 | 0.008322 | 27.46 | 0.02889 | 0.2665 | 0.001162 | PASS |
| biomd0000000462 | 6 | PASS | 1.745 | 0.004454 | 25.62 | 0.0161 | 0.2973 | 0.0006292 | PASS |
| biomd0000000463 | 39 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000464 | 14 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000465 | 16 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000466 | 34 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000467 | 20 | PASS | 2.429 | 0.03994 | 26.68 | 0.0678 | 0.2906 | 0.001276 | PASS |
| biomd0000000468 | 79 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000469 | 786 | TIMEOUT (amici, bngsim: SBMLException: The SBML model contains features that are currently not supported by the AMICI SBML importer.) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| biomd0000000470 | 786 | BAD_TEST (amici, bngsim: SBMLException: The SBML model contains features that are currently not supported by the AMICI SBML importer.) |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000471 | 657 | TIMEOUT (amici, bngsim: SBMLException: The SBML model contains features that are currently not supported by the AMICI SBML importer.) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| biomd0000000472 | 657 | TIMEOUT (amici, bngsim: SBMLException: The SBML model contains features that are currently not supported by the AMICI SBML importer.) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| biomd0000000473 | 713 | TIMEOUT (amici, bngsim: SBMLException: The SBML model contains features that are currently not supported by the AMICI SBML importer.) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| biomd0000000474 | 133 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: first solve)) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000475 | 23 | PASS | 1.652 | 0.06203 | 23.63 | 0.17 | 0.376 | 0.002713 | PASS |
| biomd0000000476 | 16 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000477 | 43 | PASS | 4.121 | 0.3809 | 20.89 | 0.5717 | 0.419 | 0.003125 | PASS |
| biomd0000000478 | 33 | PASS | 2.387 | 0.2116 | 27.01 | 0.4314 | 0.2963 | 0.003744 | PASS |
| biomd0000000479 | 28 | PASS | 0.8395 | 0.2497 | 23.86 | 0.3165 | 0.4449 | 0.007509 | PASS |
| biomd0000000480 | 41 | PASS | 10.65 | 3.07 | 36.27 | 1.19 | 1.393 | 0.01287 | PASS |
| biomd0000000481 | 42 | PASS | 5.45 | 0.3874 | 33.37 | 0.4217 | 0.5767 | 0.005518 | PASS |
| biomd0000000482 | 23 | PASS | 3.292 | 0.1979 | 21.34 | 0.2956 | 0.3557 | 0.002869 | PASS |
| biomd0000000483 | 8 | PASS | 1.53 | 0.00401 | 20.99 | 0.01296 | 0.314 | 0.0005908 | PASS |
| biomd0000000484 | 2 | PASS | 1.407 | 0.00179 | 20.66 | 0.007275 | 0.2895 | 0.0006421 | PASS |
| biomd0000000485 | 2 | PASS | 1.552 | 0.007122 | 21.21 | 0.0212 | 0.3202 | 0.001159 | PASS |
| biomd0000000486 | 2 | PASS | 1.332 | 0.001333 | 20.61 | 0.006269 | 0.2873 | 0.0005214 | PASS |
| biomd0000000487 | 6 | PASS | 1.499 | 0.003661 | 21.79 | 0.01675 | 0.2494 | 0.0007959 | PASS |
| biomd0000000488 | 69 | PASS | 4.92 | 0.3918 | 30.86 | 0.5548 | 0.7148 | 0.00472 | PASS |
| biomd0000000489 | 53 | PASS | 2.873 | 0.3468 | 27.43 | 0.6604 | 0.5135 | 0.002068 | PASS |
| biomd0000000490 | 33 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000491 | 57 | PASS | 3.622 | 0.8994 | 20.68 | 1.041 | 0.6017 | 0.002518 | PASS |
| biomd0000000492 | 52 | PASS | 3.732 | 0.7368 | 21.13 | 1.003 | 0.5978 | 0.00232 | PASS |
| biomd0000000493 | 3 | UNSUPPORTED (amici, bngsim: SBMLException: Events with execution delays are currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000494 | 80 | PASS | 9.647 | 3.075 | 38.03 | 1.212 | 1.155 | 0.01013 | PASS |
| biomd0000000495 | 11 | PASS | 2.152 | 0.03203 | 23.96 | 0.06316 | 0.3461 | 0.001108 | PASS |
| biomd0000000496 | 295 | TIMEOUT (bngsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: first solve)) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| biomd0000000497 | 295 | TIMEOUT (bngsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: first solve)) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| biomd0000000499 | 26 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'parameter_2', read once at load for the initial v) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000502 | 21 | PASS | 4.101 | 0.1284 | 30.91 | 0.1329 | 0.4781 | 0.002681 | PASS |
| biomd0000000503 | 76 | PASS | 13.6 | 2.6 | 42.4 | 1.63 | 1.534 | 0.006917 | PASS |
| biomd0000000504 | 75 | PASS | 4.141 | 0.6115 | 27.07 | 0.921 | 0.6793 | 0.002195 | PASS |
| biomd0000000505 | 54 | PASS | 70.79 | 21.07 | 103.4 | 6.091 | 16.33 | 0.01852 | PASS |
| biomd0000000506 | 54 | PASS | 71.02 | 20.66 | 102.6 | 5.677 | 16.57 | 0.01714 | PASS |
| biomd0000000507 | 3 | PASS | 1.659 | 0.01108 | 24.6 | 0.0183 | 0.24 | 0.001136 | PASS |
| biomd0000000508 | 16 | PASS | 3.215 | 0.2051 | 24.35 | 0.1931 | 0.3031 | 0.002711 | PASS |
| biomd0000000509 | 16 | PASS | 3.401 | 0.3261 | 24.37 | 0.3236 | 0.2999 | 0.003285 | PASS |
| biomd0000000510 | 47 | PASS | 10.29 | 3.675 | 38.28 | 2.543 | 1.316 | 0.01033 | PASS |
| biomd0000000511 | 46 | PASS | 10.26 | 3.97 | 37.87 | 2.588 | 1.246 | 0.01089 | PASS |
| biomd0000000512 | 39 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000513 | 31 | PASS | 6.625 | 1.313 | 32.2 | 0.9706 | 0.7237 | 0.006532 | PASS |
| biomd0000000514 | 46 | PASS | 9.909 | 3.918 | 37.58 | 2.895 | 1.197 | 0.01101 | PASS |
| biomd0000000515 | 51 | PASS | 11.77 | 4.639 | 39.45 | 3.604 | 1.409 | 0.01096 | PASS |
| biomd0000000516 | 50 | PASS | 12.06 | 4.738 | 38.85 | 3.427 | 1.433 | 0.01017 | PASS |
| biomd0000000517 | 4 | PASS | 2.003 | 0.01232 | 22.14 | 0.02643 | 0.3626 | 0.0008169 | PASS |
| biomd0000000518 | 4 | PASS | 1.836 | 0.01173 | 21.29 | 0.02527 | 0.3317 | 0.0006319 | PASS |
| biomd0000000519 | 3 | PASS | 1.609 | 0.006066 | 21.05 | 0.01575 | 0.2536 | 0.000595 | PASS |
| biomd0000000520 | 3 | PASS | 2.019 | 0.005833 | 20.78 | 0.01736 | 0.348 | 0.0005821 | PASS |
| biomd0000000521 | 4 | PASS | 1.38 | 0.004596 | 21.54 | 0.01271 | 0.254 | 0.0007159 | PASS |
| biomd0000000522 | 16 | PASS | 3.075 | 0.1787 | 28.16 | 0.1368 | 0.2822 | 0.0023 | PASS |
| biomd0000000523 | 18 | PASS | 1.641 | 0.01372 | 24.85 | 0.03379 | 0.3424 | 0.001027 | PASS |
| biomd0000000524 | 18 | PASS | 1.764 | 0.015 | 25.5 | 0.04255 | 0.3699 | 0.00113 | PASS |
| biomd0000000525 | 18 | PASS | 1.902 | 0.01759 | 26.22 | 0.04307 | 0.4263 | 0.001049 | PASS |
| biomd0000000526 | 18 | PASS | 2.014 | 0.01483 | 25.23 | 0.03774 | 0.428 | 0.0009577 | PASS |
| biomd0000000527 | 1 | EXCEPTION (bngsim: SimulationError: Simulation failed: Forward sensitivity returned a non-finite value: 1 nan cell(s) at the first affected) |  |  |  |  |  |  | withheld: correctness EXCEPTION |
| biomd0000000528 | 13 | PASS | 3.606 | 0.09895 | 24.85 | 0.0924 | 0.2716 | 0.001569 | PASS |
| biomd0000000529 | 13 | PASS | 6.317 | 0.3007 | 26.18 | 0.1271 | 0.3193 | 0.002072 | PASS |
| biomd0000000530 | 10 | PASS | 1.612 | 0.01485 | 26.13 | 0.03555 | 0.314 | 0.001009 | PASS |
| biomd0000000533 | 11 | PASS | 1.715 | 0.01201 | 21.66 | 0.01829 | 0.3167 | 0.001437 | PASS |
| biomd0000000534 | 41 | PASS | 4.367 | 0.2741 | 29.51 | 0.243 | 0.6575 | 0.00693 | PASS |
| biomd0000000535 | 42 | PASS | 4.78 | 0.2975 | 28.21 | 0.2809 | 0.6836 | 0.007467 | PASS |
| biomd0000000536 | 39 | PASS | 4.179 | 0.1604 | 32.7 | 0.1749 | 0.6243 | 0.004326 | PASS |
| biomd0000000537 | 44 | PASS | 4.508 | 0.4176 | 28.49 | 0.5189 | 0.6963 | 0.01232 | PASS |
| biomd0000000538 | 3 | PASS | 1.492 | 0.002454 | 21.26 | 0.007138 | 0.2724 | 0.0008056 | PASS |
| biomd0000000539 | 6 | PASS | 1.472 | 0.1558 | 21.69 | 0.2853 | 0.282 | 0.01119 | PASS |
| biomd0000000540 | 22 | PASS | 2.447 | 0.02867 | 30.31 | 0.04476 | 0.2514 | 0.003328 | PASS |
| biomd0000000541 | 37 | PASS | 3.396 | 0.1313 | 32.72 | 0.1618 | 0.3623 | 0.004292 | PASS |
| biomd0000000542 | 45 | PASS | 4.773 | 1.162 | 30.05 | 1.429 | 0.7733 | 0.006431 | PASS |
| biomd0000000543 | 111 | PASS | 4.532 | 2.048 | 29.01 | 2.275 | 1.277 | 0.003918 | PASS |
| biomd0000000544 | 108 | PASS | 4.347 | 1.467 | 28.77 | 2.038 | 1.197 | 0.003869 | PASS |
| biomd0000000545 | 14 | PASS | 2.058 | 0.0545 | 25.66 | 0.09231 | 0.3109 | 0.002221 | PASS |
| biomd0000000546 | 3 | PASS | 1.612 | 0.005226 | 21.64 | 0.009829 | 0.3068 | 0.001059 | PASS |
| biomd0000000547 | 12 | UNSUPPORTED (amici, bngsim: CalledProcessError: Command '['/vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.21.0/.pixi/envs/default/) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000548 | 3 | PASS | 1.448 | 0.01823 | 19.11 | 0.0362 | 0.2488 | 0.003181 | PASS |
| biomd0000000549 | 2 | PASS | 1.565 | 0.004374 | 22.2 | 0.01257 | 0.2883 | 0.0007233 | PASS |
| biomd0000000550 | 2 | PASS | 1.285 | 0.003396 | 19.07 | 0.009509 | 0.2518 | 0.0005719 | PASS |
| biomd0000000551 | 2 | PASS | 2.021 | 0.0166 | 25.05 | 0.02694 | 0.2906 | 0.002081 | PASS |
| biomd0000000552 | 3 | PASS | 1.482 | 0.004095 | 20.68 | 0.009776 | 0.2647 | 0.0009013 | PASS |
| biomd0000000553 | 3 | PASS | 1.55 | 0.004026 | 20.84 | 0.009873 | 0.2584 | 0.0009074 | PASS |
| biomd0000000554 | 51 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000556 | 6 | PASS | 2.683 | 0.008587 | 29.1 | 0.01048 | 0.2614 | 0.0008287 | PASS |
| biomd0000000557 | 25 | PASS | 2.908 | 0.1347 | 26.3 | 0.2155 | 0.3469 | 0.004052 | PASS |
| biomd0000000558 | 2 | PASS | 1.439 | 0.01397 | 24.49 | 0.05621 | 0.2836 | 0.002559 | PASS |
| biomd0000000559 | 90 | PASS | 3.904 | 0.1896 | 28 | 0.6724 | 0.9028 | 0.005345 | PASS |
| biomd0000000560 | 65 | PASS | 4.412 | 0.5574 | 27.17 | 0.7948 | 0.6157 | 0.00286 | PASS |
| biomd0000000563 | 10 | DIFF: amici wrong (third engine roadrunner (trajectories)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000564 | 19 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000565 | 26 | PASS | 7.607 | 3.734 | 25.57 | 1.624 | 0.8048 | 0.007661 | PASS |
| biomd0000000566 | 2 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000567 | 2 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000568 | 39 | PASS | 12.16 | 5.301 | 27.92 | 1.343 | 1.224 | 0.0201 | PASS |
| biomd0000000569 | 21 | PASS | 3.692 | 0.03357 | 21.89 | 0.05057 | 0.4392 | 0.001455 | PASS |
| biomd0000000570 | 20 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'from_increase_to_sta) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000571 | 76 | DIFF: bngsim wrong (third engine fd_roadrunner (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000572 | 26 | PASS | 7.857 | 5.402 | 28.46 | 4.182 | 0.9468 | 0.01708 | PASS |
| biomd0000000573 | 2 | PASS | 1.547 | 0.02016 | 20.9 | 0.03366 | 0.2749 | 0.002172 | PASS |
| biomd0000000575 | 76 | PASS | 10.33 | 3.932 | 35.28 | 1.603 | 1.301 | 0.006302 | PASS |
| biomd0000000576 | 42 | PASS | 3.041 | 0.3313 | 27.85 | 0.397 | 0.5203 | 0.003988 | PASS |
| biomd0000000577 | 32 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000578 | 76 | PASS | 7.152 | 0.5631 | 32.27 | 0.5854 | 0.9515 | 0.00597 | PASS |
| biomd0000000579 | 240 | PASS | 9.964 | 9.965 | 31.1 | 10.93 | 2.155 | 0.02336 | PASS |
| biomd0000000580 | 39 | PASS | 2.12 | 0.1294 | 23.08 | 0.1394 | 0.4751 | 0.004681 | PASS |
| biomd0000000581 | 28 | PASS | 1.755 | 0.08364 | 26.81 | 0.1585 | 0.3959 | 0.002183 | PASS |
| biomd0000000582 | 40 | PASS | 2.881 | 0.2259 | 26.04 | 0.2028 | 0.3974 | 0.005784 | PASS |
| biomd0000000583 | 23 | PASS | 2.524 | 0.2863 | 25.13 | 0.4981 | 0.3561 | 0.004335 | PASS |
| biomd0000000584 | 35 | PASS | 2.457 | 0.1115 | 23.68 | 0.0869 | 0.2916 | 0.003063 | PASS |
| biomd0000000585 | 23 | PASS | 1.996 | 0.03212 | 23.79 | 0.05525 | 0.3666 | 0.001596 | PASS |
| biomd0000000586 | 10 | PASS | 1.956 | 0.01354 | 28.32 | 0.03079 | 0.4207 | 0.001263 | PASS |
| biomd0000000587 | 10 | PASS | 1.978 | 0.01318 | 28.66 | 0.02629 | 0.3866 | 0.001251 | PASS |
| biomd0000000588 | 76 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000589 | 13 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000590 | 9 | PASS | 2.7 | 0.05461 | 20.25 | 0.08286 | 0.2905 | 0.001796 | PASS |
| biomd0000000591 | 13 | PASS | 2.101 | 0.01479 | 26.74 | 0.0288 | 0.4296 | 0.001535 | PASS |
| biomd0000000594 | 33 | PASS | 7.232 | 0.07421 | 21.77 | 0.05975 | 0.9211 | 0.002257 | PASS |
| biomd0000000595 | 218 | PASS | 59.6 | 1.278 | 86.92 | 1.257 | 18.5 | 0.02676 | PASS |
| biomd0000000596 | 15 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000597 | 28 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000598 | 28 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000599 | 30 | PASS | 2.987 | 0.07022 | 19.65 | 0.159 | 0.4088 | 0.002074 | PASS |
| biomd0000000600 | 18 | PASS | 2.051 | 0.04087 | 24.88 | 0.05942 | 0.4186 | 0.001381 | PASS |
| biomd0000000602 | 56 | PASS | 7.979 | 0.7084 | 31.43 | 0.3988 | 1.07 | 0.002293 | PASS |
| biomd0000000603 | 29 | PASS | 10.53 | 6.598 | 30.22 | 1.759 | 1.528 | 0.01584 | PASS |
| biomd0000000604 | 29 | PASS | 10.72 | 5.162 | 35.65 | 1.458 | 1.616 | 0.0146 | PASS |
| biomd0000000605 | 29 | PASS | 10.67 | 5.618 | 31.24 | 1.567 | 1.555 | 0.01422 | PASS |
| biomd0000000606 | 29 | PASS | 10.5 | 4.549 | 29.85 | 1.135 | 1.494 | 0.0115 | PASS |
| biomd0000000607 | 29 | PASS | 10.46 | 4.771 | 29.06 | 1.251 | 1.601 | 0.01364 | PASS |
| biomd0000000608 | 52 | PASS | 12.9 | 1.793 | 27.31 | 0.798 | 3.284 | 0.004676 | PASS |
| biomd0000000609 | 5 | PASS | 1.594 | 0.005854 | 23.72 | 0.05163 | 0.3697 | 0.00082 | PASS |
| biomd0000000610 | 29 | PASS | 10.19 | 0.9772 | 29.37 | 0.3608 | 1.474 | 0.005388 | PASS |
| biomd0000000611 | 66 | PASS | 3.749 | 0.556 | 27.56 | 0.7431 | 0.5532 | 0.002993 | PASS |
| biomd0000000612 | 37 | PASS | 3.517 | 0.1742 | 31.48 | 0.2963 | 0.4623 | 0.003722 | PASS |
| biomd0000000613 | 31 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'Pic0', read once at load for the initial value of) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000614 | 1 | PASS | 1.443 | 0.002896 | 20.49 | 0.01138 | 0.2603 | 0.0008257 | PASS |
| biomd0000000615 | 4 | PASS | 2.042 | 0.005766 | 20.55 | 0.01433 | 0.4083 | 0.0007345 | PASS |
| biomd0000000616 | 4 | PASS | 1.831 | 0.01047 | 23.02 | 0.01629 | 0.3011 | 0.00204 | PASS |
| biomd0000000617 | 1 | PASS | 5.011 | 0.0669 | 22.46 | 0.01997 | 0.2286 | 0.002061 | PASS |
| biomd0000000618 | 52 | PASS | 5.436 | 0.2484 | 25.69 | 0.181 | 0.8239 | 0.005439 | PASS |
| biomd0000000620 | 35 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'Anakinra_Administrat) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000621 | 35 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'Anakinra_Administrat) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000622 | 11 | PASS | 1.645 | 0.04306 | 24.61 | 0.1004 | 0.3348 | 0.001545 | PASS |
| biomd0000000623 | 31 | PASS | 2.951 | 0.2846 | 26.58 | 0.3789 | 0.3837 | 0.003497 | PASS |
| biomd0000000624 | 7 | PASS | 1.506 | 0.005382 | 23.8 | 0.02641 | 0.2627 | 0.0007221 | PASS |
| biomd0000000625 | 19 | PASS | 2.047 | 0.1317 | 24.58 | 0.1574 | 0.4528 | 0.00192 | PASS |
| biomd0000000626 | 6 | PASS | 2.101 | 0.02186 | 21.82 | 0.03988 | 0.4974 | 0.0009634 | PASS |
| biomd0000000627 | 65 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000628 | 135 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'event_1' has a state) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000629 | 5 | PASS | 0.3412 | 0.002567 | 21.56 | 0.01031 | 0.3228 | 0.0006355 | PASS |
| biomd0000000630 | 6 | PASS | 1.551 | 0.006804 | 25.33 | 0.01824 | 0.3114 | 0.0007881 | PASS |
| biomd0000000631 | 12 | PASS | 2.968 | 0.06255 | 20.14 | 0.09309 | 0.2908 | 0.001463 | PASS |
| biomd0000000632 | 9 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'CycECdk2a_0', read once at load for the initial v) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000634 | 69 | PASS | 5.046 | 0.3957 | 30.53 | 0.5588 | 0.8384 | 0.004947 | PASS |
| biomd0000000635 | 80 | PASS | 4.895 | 1.227 | 29.02 | 1.668 | 1.121 | 0.002576 | PASS |
| biomd0000000636 | 78 | PASS | 5.862 | 1.305 | 34.34 | 2.286 | 1.249 | 0.004407 | PASS |
| biomd0000000639 | 17 | PASS | 1.521 | 0.0129 | 24.84 | 0.02873 | 0.3086 | 0.0008649 | PASS |
| biomd0000000640 | 45 | PASS | 2.551 | 0.2141 | 22.84 | 0.2481 | 0.3984 | 0.004361 | PASS |
| biomd0000000641 | 12 | PASS | 1.728 | 0.01399 | 28.43 | 0.02225 | 0.322 | 0.001436 | PASS |
| biomd0000000642 | 4 | PASS | 1.559 | 0.008754 | 25.42 | 0.02174 | 0.2645 | 0.0008135 | PASS |
| biomd0000000644 | 6 | PASS | 2.54 | 0.007142 | 22.76 | 0.01799 | 0.2115 | 0.001492 | PASS |
| biomd0000000646 | 18 | PASS | 2.31 | 0.08528 | 21.02 | 0.1131 | 0.4954 | 0.0024 | PASS |
| biomd0000000647 | 11 | PASS | 0.428 | 0.007366 | 22.32 | 0.0136 | 0.369 | 0.0008165 | PASS |
| biomd0000000648 | 54 | PASS | 7.275 | 1.006 | 27.98 | 1.284 | 0.8421 | 0.007291 | PASS |
| biomd0000000650 | 3 | PASS | 1.555 | 0.02199 | 21.9 | 0.03226 | 0.297 | 0.003389 | PASS |
| biomd0000000651 | 29 | PASS | 2.322 | 0.245 | 21.53 | 0.4449 | 0.4621 | 0.005227 | PASS |
| biomd0000000652 | 54 | PASS | 6.921 | 0.8526 | 27.1 | 0.596 | 0.7677 | 0.0037 | PASS |
| biomd0000000653 | 54 | PASS | 6.356 | 0.8223 | 27.07 | 0.6282 | 0.7454 | 0.003588 | PASS |
| biomd0000000654 | 54 | PASS | 6.47 | 0.8271 | 27.65 | 0.6242 | 0.7695 | 0.003554 | PASS |
| biomd0000000655 | 54 | PASS | 6.792 | 0.8402 | 28.58 | 0.6186 | 0.7736 | 0.003551 | PASS |
| biomd0000000656 | 54 | PASS | 6.632 | 0.8218 | 28.84 | 0.6357 | 0.7769 | 0.003519 | PASS |
| biomd0000000657 | 3 | PASS | 3.234 | 1.042 | 21.18 | 0.4221 | 0.2443 | 0.01529 | PASS |
| biomd0000000658 | 16 | PASS | 2.092 | 0.09342 | 25.43 | 0.1974 | 0.3985 | 0.00366 | PASS |
| biomd0000000659 | 7 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'Position_0' has a tr) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000660 | 20 | PASS | 2.74 | 0.3059 | 30.4 | 0.3008 | 0.3997 | 0.008272 | PASS |
| biomd0000000661 | 7 | PASS | 1.96 | 0.08776 | 22.62 | 0.2208 | 0.3583 | 0.003926 | PASS |
| biomd0000000662 | 5 | PASS | 1.631 | 0.01117 | 26.21 | 0.03031 | 0.2805 | 0.0009898 | PASS |
| biomd0000000663 | 3 | PASS | 1.484 | 0.005454 | 19.39 | 0.01146 | 0.2768 | 0.000819 | PASS |
| biomd0000000664 | 8 | PASS | 1.757 | 0.02434 | 23.77 | 0.02686 | 0.3313 | 0.002138 | PASS |
| biomd0000000665 | 8 | PASS | 1.661 | 0.02436 | 26.63 | 0.08893 | 0.3774 | 0.002524 | PASS |
| biomd0000000666 | 48 | PASS | 4.676 | 1.675 | 26.81 | 1.803 | 0.5647 | 0.01465 | PASS |
| biomd0000000667 | 103 | PASS | 4.402 | 4.191 | 29.83 | 7.482 | 1.464 | 0.02718 | PASS |
| biomd0000000668 | 14 | PASS | 2.535 | 0.01827 | 22.75 | 0.0318 | 0.3472 | 0.001412 | PASS |
| biomd0000000669 | 7 | PASS | 6.393 | 0.05085 | 32.32 | 0.03949 | 0.5318 | 0.003307 | PASS |
| biomd0000000670 | 3 | PASS | 1.435 | 0.005874 | 18.44 | 0.009661 | 0.288 | 0.000853 | PASS |
| biomd0000000671 | 7 | PASS | 1.855 | 0.02016 | 19.05 | 0.03122 | 0.2969 | 0.001409 | PASS |
| biomd0000000672 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000674 | 53 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000675 | 21 | PASS | 6.156 | 0.8431 | 39.58 | 0.6713 | 0.8677 | 0.01449 | PASS |
| biomd0000000676 | 15 | PASS | 1.777 | 0.01614 | 26.11 | 0.01958 | 0.3788 | 0.0009925 | PASS |
| biomd0000000677 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000678 | 4 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000679 | 4 | PASS | 1.688 | 0.007571 | 23.64 | 0.01493 | 0.3135 | 0.0007208 | PASS |
| biomd0000000680 | 4 | PASS | 1.565 | 0.007042 | 22.17 | 0.01323 | 0.2594 | 0.0006991 | PASS |
| biomd0000000681 | 4 | PASS | 1.387 | 0.01237 | 26.29 | 0.0216 | 0.2479 | 0.001766 | PASS |
| biomd0000000682 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000683 | 4 | PASS | 1.583 | 0.02791 | 23.53 | 0.0449 | 0.2785 | 0.003391 | PASS |
| biomd0000000684 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000685 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000686 |  | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000687 | 15 | PASS | 1.725 | 0.07954 | 19.2 | 0.1779 | 0.3405 | 0.003139 | PASS |
| biomd0000000688 | 16 | PASS | 1.952 | 0.05839 | 21.36 | 0.11 | 0.3933 | 0.002082 | PASS |
| biomd0000000689 | 17 | PASS | 1.677 | 0.01639 | 26.03 | 0.0334 | 0.3193 | 0.001096 | PASS |
| biomd0000000690 | 17 | PASS | 1.526 | 0.02063 | 24.84 | 0.0444 | 0.2989 | 0.001355 | PASS |
| biomd0000000691 | 19 | PASS | 2.469 | 6.779 | 28.6 | 6.53 | 0.2834 | 0.2364 | PASS |
| biomd0000000692 | 8 | PASS | 1.781 | 0.009133 | 21.72 | 0.02669 | 0.3338 | 0.0009771 | PASS |
| biomd0000000693 | 27 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000695 | 12 | UNSUPPORTED (amici, bngsim: AttributeError: 'And' object has no attribute 'evalf') |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000696 | 9 | PASS | 2.75 | 0.1354 | 22.58 | 0.1732 | 0.3096 | 0.01603 | PASS |
| biomd0000000697 | 16 | PASS | 3.251 | 0.4134 | 29.74 | 0.1746 | 0.4504 | 0.005009 | PASS |
| biomd0000000698 | 7 | PASS | 2.483 | 0.08309 | 29.54 | 0.106 | 0.4092 | 0.003636 | PASS |
| biomd0000000699 | 36 | PASS | 3.366 | 0.04232 | 23.9 | 0.06115 | 0.5767 | 0.003119 | PASS |
| biomd0000000700 | 30 | PASS | 3.383 | 0.6131 | 23.34 | 0.5173 | 0.5302 | 0.008488 | PASS |
| biomd0000000701 | 36 | PASS | 3.309 | 0.04343 | 24.75 | 0.06472 | 0.5744 | 0.003062 | PASS |
| biomd0000000702 | 36 | PASS | 3.365 | 0.05594 | 25.26 | 0.09269 | 0.5849 | 0.003455 | PASS |
| biomd0000000703 | 11 | PASS | 5.699 | 0.6159 | 23.43 | 0.3899 | 0.5434 | 0.002784 | PASS |
| biomd0000000704 | 17 | PASS | 2.191 | 0.1293 | 22.31 | 0.225 | 0.4423 | 0.003526 | PASS |
| biomd0000000705 | 43 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, 10000) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000706 | 57 | PASS | 5.532 | 1.404 | 32.52 | 182.3 | 1.32 | 0.007489 | PASS |
| biomd0000000707 | 5 | PASS | 1.623 | 0.05932 | 21.23 | 0.09435 | 0.2877 | 0.003634 | PASS |
| biomd0000000708 | 5 | PASS | 1.434 | 0.00621 | 20.84 | 0.01727 | 0.3099 | 0.0007696 | PASS |
| biomd0000000709 | 5 | PASS | 1.644 | 0.01886 | 22.83 | 0.07462 | 0.2933 | 0.001651 | PASS |
| biomd0000000710 | 7 | PASS | 1.574 | 0.02108 | 21.94 | 0.03581 | 0.3076 | 0.00145 | PASS |
| biomd0000000711 | 11 | PASS | 2.159 | 0.2469 | 25.66 | 0.2733 | 0.4304 | 0.014 | PASS |
| biomd0000000712 | 4 | PASS | 1.774 | 0.01197 | 22.09 | 0.0177 | 0.3042 | 0.001269 | PASS |
| biomd0000000713 | 3 | PASS | 1.683 | 0.006012 | 21.59 | 0.01144 | 0.3239 | 0.0008336 | PASS |
| biomd0000000714 | 4 | PASS | 2.135 | 0.01426 | 21.67 | 0.02808 | 0.3646 | 0.0009695 | PASS |
| biomd0000000715 | 5 | PASS | 1.602 | 0.006777 | 20.83 | 0.01006 | 0.3266 | 0.0008645 | PASS |
| biomd0000000716 | 4 | PASS |  |  |  |  | 0.3301 | 0.004337 | PASS |
| biomd0000000717 | 4 | PASS | 1.598 | 0.004015 | 25.64 | 0.0154 | 0.3133 | 0.000858 | PASS |
| biomd0000000718 | 16 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'Pelong_threshold' ha) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000719 | 7 | BAD_TEST (amici, bngsim: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000720 | 9 | PASS | 2.329 | 0.3842 | 26.56 | 0.4768 | 0.2664 | 0.007154 | PASS |
| biomd0000000721 | 5 | PASS | 2.562 | 0.04396 | 21.69 | 0.04233 | 0.3998 | 0.00117 | PASS |
| biomd0000000722 | 5 | PASS | 2.119 | 0.04525 | 24.09 | 0.05357 | 0.3786 | 0.002082 | PASS |
| biomd0000000723 | 25 | PASS | 7.741 | 4.27 | 25.29 | 3.908 | 1.219 | 0.02336 | PASS |
| biomd0000000724 | 39 | PASS | 2.635 | 0.09103 | 21.58 | 0.1655 | 0.4284 | 0.002403 | PASS |
| biomd0000000725 | 51 | PASS | 4.589 | 0.8724 | 29.05 | 0.8227 | 0.6767 | 0.005218 | PASS |
| biomd0000000726 | 8 | PASS | 1.632 | 0.01726 | 21.05 | 0.02904 | 0.3455 | 0.0009244 | PASS |
| biomd0000000727 | 30 | PASS | 4.941 | 0.4034 | 35.24 | 0.3955 | 0.7361 | 0.005215 | PASS |
| biomd0000000728 | 2 | PASS | 1.555 | 0.3871 | 19.74 | 0.6531 | 0.2241 | 0.05541 | PASS |
| biomd0000000729 | 3 | PASS | 1.661 | 0.05991 | 21.22 | 0.1138 | 0.2933 | 0.003534 | PASS |
| biomd0000000730 | 45 | PASS | 6.498 | 2.45 | 27.91 | 1.688 | 1.144 | 0.005645 | PASS |
| biomd0000000731 | 18 | PASS | 4.127 | 0.2354 | 28.5 | 0.1176 | 0.4752 | 0.002203 | PASS |
| biomd0000000732 | 5 | PASS | 1.536 | 0.04829 | 24.35 | 0.09393 | 0.2859 | 0.002869 | PASS |
| biomd0000000733 | 3 | PASS | 1.798 | 0.009634 | 21.07 | 0.01925 | 0.2975 | 0.001108 | PASS |
| biomd0000000734 | 23 | PASS | 4.026 | 0.06573 | 30.31 | 0.2272 | 0.5691 | 0.002528 | PASS |
| biomd0000000735 | 23 | PASS | 4.073 | 0.1006 | 31.34 | 0.2128 | 0.5827 | 0.003482 | PASS |
| biomd0000000736 | 12 | DIFF: amici wrong (third engine roadrunner (trajectories), third engine fd_roadrunner (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000737 | 12 | PASS | 2.68 | 0.02428 | 27.29 | 0.06753 | 0.3152 | 0.001169 | PASS |
| biomd0000000738 | 12 | PASS | 2.393 | 0.02063 | 23.96 | 0.05191 | 0.2989 | 0.0009401 | PASS |
| biomd0000000739 | 24 | PASS | 1.623 | 0.01398 | 22.42 | 0.01688 | 0.4639 | 0.0007621 | PASS |
| biomd0000000740 | 43 | PASS | 6.49 | 0.126 | 29.92 | 0.1397 | 0.8627 | 0.002083 | PASS |
| biomd0000000741 | 4 | PASS | 1.656 | 0.00942 | 22.55 | 0.02291 | 0.3263 | 0.0008635 | PASS |
| biomd0000000742 | 2 | PASS | 1.647 | 0.003961 | 21.5 | 0.01148 | 0.2704 | 0.000731 | PASS |
| biomd0000000743 | 4 | PASS | 2.557 | 0.01937 | 20.91 | 0.0269 | 0.3917 | 0.0007251 | PASS |
| biomd0000000744 | 5 | PASS | 2.204 | 0.02982 | 21.62 | 0.04285 | 0.3813 | 0.001201 | PASS |
| biomd0000000745 | 5 | PASS | 1.876 | 0.004974 | 21.5 | 0.01146 | 0.3633 | 0.0009465 | PASS |
| biomd0000000746 | 3 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, 20000) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000747 | 33 | PASS | 1.902 | 0.3151 | 21.47 | 0.5523 | 0.4556 | 0.006117 | PASS |
| biomd0000000748 | 4 | PASS | 1.555 | 0.01992 | 21.05 | 0.03338 | 0.2904 | 0.001685 | PASS |
| biomd0000000749 | 4 | PASS | 2.067 | 0.006283 | 20.68 | 0.007639 | 0.3429 | 0.0006603 | PASS |
| biomd0000000750 | 8 | PASS | 2.416 | 0.06473 | 22.67 | 0.08961 | 0.2903 | 0.001462 | PASS |
| biomd0000000751 | 2 | PASS | 1.431 | 0.05022 | 21.25 | 0.09851 | 0.2587 | 0.005036 | PASS |
| biomd0000000752 | 3 | PASS | 1.62 | 0.06116 | 22.18 | 0.1147 | 0.2773 | 0.003656 | PASS |
| biomd0000000753 | 2 | PASS | 1.706 | 0.004958 | 21.29 | 0.009871 | 0.2839 | 0.0007098 | PASS |
| biomd0000000754 | 3 | PASS | 1.801 | 0.03001 | 21.63 | 0.05901 | 0.3178 | 0.001799 | PASS |
| biomd0000000755 | 9 | DIFF: amici wrong (third engine fd_roadrunner (sensitivities), tight tolerance (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000756 | 4 | PASS | 2.061 | 0.06696 | 20.63 | 0.1168 | 0.3295 | 0.002465 | PASS |
| biomd0000000757 | 10 | PASS | 2.869 | 0.06376 | 23.23 | 0.09862 | 0.4591 | 0.002069 | PASS |
| biomd0000000758 | 2 | PASS | 1.494 | 0.008413 | 20.84 | 0.01604 | 0.3005 | 0.001355 | PASS |
| biomd0000000759 | 6 | PASS | 2.25 | 0.03221 | 21.1 | 0.05405 | 0.4136 | 0.001232 | PASS |
| biomd0000000760 | 2 | PASS | 1.613 | 0.008859 | 22.46 | 0.01216 | 0.2519 | 0.0007743 | PASS |
| biomd0000000761 | 6 | PASS | 2.152 | 0.03284 | 23.17 | 0.04064 | 0.3418 | 0.001863 | PASS |
| biomd0000000762 | 2 | PASS | 1.503 | 0.006783 | 20.11 | 0.01305 | 0.2686 | 0.0008416 | PASS |
| biomd0000000763 | 3 | PASS | 1.465 | 0.03014 | 20.31 | 0.06601 | 0.2865 | 0.002375 | PASS |
| biomd0000000764 | 4 | PASS | 1.834 | 0.02269 | 22.77 | 0.04116 | 0.3315 | 0.001833 | PASS |
| biomd0000000765 | 4 | PASS | 1.546 | 0.005277 | 22.88 | 0.01014 | 0.3941 | 0.001067 | PASS |
| biomd0000000766 | 5 | PASS | 2.017 | 0.04109 | 21.34 | 0.06855 | 0.3289 | 0.00229 | PASS |
| biomd0000000767 | 3 | PASS | 1.457 | 0.004151 | 25.3 | 0.01088 | 0.2653 | 0.0005772 | PASS |
| biomd0000000768 | 5 | PASS | 3.296 | 0.01596 | 26.04 | 0.03004 | 0.5713 | 0.0009913 | PASS |
| biomd0000000769 | 5 | PASS | 2.169 | 0.1662 | 25.11 | 0.5626 | 0.5281 | 0.003482 | PASS |
| biomd0000000770 | 4 | PASS | 1.94 | 3.012 | 21.68 | 21.48 | 0.2254 | 0.002847 | PASS |
| biomd0000000771 | 3 | PASS | 1.731 | 0.00492 | 21.44 | 0.008944 | 0.3038 | 0.0006425 | PASS |
| biomd0000000773 | 3 | PASS | 2.721 | 0.03503 | 21.83 | 0.04357 | 0.2771 | 0.001055 | PASS |
| biomd0000000774 | 2 | PASS | 2.092 | 0.01666 | 22.3 | 0.02835 | 0.3376 | 0.001036 | PASS |
| biomd0000000775 | 4 | PASS | 1.689 | 0.01092 | 23.75 | 0.009705 | 0.334 | 0.001987 | PASS |
| biomd0000000776 | 2 | PASS | 1.773 | 0.00451 | 22.21 | 0.008164 | 0.2839 | 0.0007849 | PASS |
| biomd0000000777 | 3 | PASS | 1.555 | 0.004338 | 20.56 | 0.01117 | 0.2852 | 0.0007918 | PASS |
| biomd0000000778 | 3 | PASS | 1.694 | 0.04428 | 21.9 | 0.08324 | 0.2931 | 0.002807 | PASS |
| biomd0000000779 | 6 | PASS | 2.863 | 0.03772 | 22.37 | 0.04836 | 0.3194 | 0.001109 | PASS |
| biomd0000000780 | 4 | PASS | 1.684 | 0.01257 | 21.77 | 0.02699 | 0.4034 | 0.0009984 | PASS |
| biomd0000000781 | 3 | PASS | 1.703 | 0.007923 | 21.01 | 0.01827 | 0.3117 | 0.0009424 | PASS |
| biomd0000000782 | 2 | PASS | 1.523 | 0.005035 | 21.44 | 0.01504 | 0.2592 | 0.000863 | PASS |
| biomd0000000783 | 3 | PASS | 1.68 | 0.1505 | 21.22 | 0.2461 | 0.2681 | 0.007411 | PASS |
| biomd0000000784 | 3 | PASS | 2.594 | 0.01696 | 22.44 | 0.009837 | 0.2487 | 0.0006572 | PASS |
| biomd0000000785 | 2 | PASS | 1.422 | 0.02013 | 20.17 | 0.0435 | 0.2553 | 0.002958 | PASS |
| biomd0000000786 | 16 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000787 | 2 | PASS | 1.666 | 0.04973 | 24.38 | 0.07785 | 0.274 | 0.007964 | PASS |
| biomd0000000788 | 8 | PASS | 1.989 | 0.04645 | 21.71 | 0.06637 | 0.4536 | 0.002291 | PASS |
| biomd0000000789 | 4 | REFERENCE_FAILED (amici: SBMLException: Event virus_treatment_1 has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000790 | 4 | PASS | 1.918 | 0.1177 | 20.91 | 0.2115 | 0.3368 | 0.003264 | PASS |
| biomd0000000791 | 5 | REFERENCE_FAILED (amici: SBMLException: Event vaccine_administration has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000792 | 6 | PASS | 1.921 | 0.03661 | 21.81 | 0.06717 | 0.336 | 0.001309 | PASS |
| biomd0000000793 | 2 | PASS | 1.616 | 0.004444 | 22.97 | 0.009164 | 0.2741 | 0.001143 | PASS |
| biomd0000000794 | 17 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000795 | 2 | PASS | 1.488 | 0.003279 | 20.62 | 0.006101 | 0.2796 | 0.0005792 | PASS |
| biomd0000000796 | 5 | PASS | 1.727 | 0.01882 | 21.72 | 0.04604 | 0.3234 | 0.001017 | PASS |
| biomd0000000797 | 4 | PASS | 1.864 | 0.02438 | 21.61 | 0.05619 | 0.3738 | 0.001572 | PASS |
| biomd0000000798 | 5 | PASS | 1.359 | 0.01368 | 20.69 | 0.0359 | 0.2742 | 0.00127 | PASS |
| biomd0000000799 | 2 | PASS | 1.808 | 0.004305 | 21.53 | 0.008056 | 0.264 | 0.00106 | PASS |
| biomd0000000800 | 3 | PASS | 2.032 | 0.009546 | 21.57 | 0.01805 | 0.3673 | 0.0008673 | PASS |
| biomd0000000801 | 4 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for this model: it branches on a rate-law condition wh) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000802 | 4 | PASS | 2.075 | 0.008766 | 23.51 | 0.02579 | 0.3853 | 0.001143 | PASS |
| biomd0000000804 | 3 | PASS | 2.049 | 0.004156 | 20.78 | 0.004811 | 0.3504 | 0.0004625 | PASS |
| biomd0000000805 | 4 | PASS | 1.652 | 0.009582 | 22.89 | 0.01319 | 0.3515 | 0.001348 | PASS |
| biomd0000000806 | 6 | PASS | 2.347 | 0.08042 | 23.33 | 0.1146 | 0.412 | 0.004051 | PASS |
| biomd0000000807 | 3 | PASS | 1.881 | 0.009373 | 21.33 | 0.03304 | 0.3809 | 0.0007138 | PASS |
| biomd0000000808 | 6 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000809 | 4 | PASS | 1.7 | 0.007294 | 22.19 | 0.01142 | 0.3302 | 0.0007142 | PASS |
| biomd0000000810 | 14 | DIFF: bngsim wrong (tight tolerance (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000811 | 6 | PASS | 3.164 | 0.08042 | 22.32 | 0.1083 | 0.3417 | 0.001426 | PASS |
| biomd0000000812 | 6 | PASS | 1.772 | 0.004883 | 21.24 | 0.007051 | 0.2961 | 0.0007118 | PASS |
| biomd0000000813 | 3 | PASS | 1.746 | 0.01033 | 20.56 | 0.04156 | 0.2817 | 0.001061 | PASS |
| biomd0000000814 | 3 | REFERENCE_FAILED (amici: AttributeError: 'And' object has no attribute 'evalf') |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000815 | 2 | PASS |  |  |  |  | 0.2793 | 0.002008 | PASS |
| biomd0000000816 | 8 | DIFF: bngsim wrong (third engine roadrunner (trajectories), third engine fd_roadrunner (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000817 | 8 | DIFF: bngsim wrong (third engine roadrunner (trajectories), third engine fd_roadrunner (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000818 | 11 | PASS | 1.833 | 0.07514 | 29.28 | 0.09374 | 0.2977 | 0.005471 | PASS |
| biomd0000000819 | 11 | PASS | 3.951 | 0.1768 | 21.55 | 0.1517 | 0.4668 | 0.002852 | PASS |
| biomd0000000820 | 7 | PASS | 1.919 | 0.01796 | 28.39 | 0.02025 | 0.3244 | 0.002647 | PASS |
| biomd0000000821 | 3 | PASS | 1.861 | 0.01031 | 21.33 | 0.01755 | 0.3237 | 0.001141 | PASS |
| biomd0000000822 | 8 | REFERENCE_FAILED (amici: AttributeError: 'And' object has no attribute 'evalf') |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000823 | 16 | PASS | 2.351 | 1.088 | 24.51 | 1.203 | 0.2741 | 0.01292 | PASS |
| biomd0000000824 | 2 | PASS | 1.495 | 0.003652 | 21.05 | 0.006158 | 0.2319 | 0.0006488 | PASS |
| biomd0000000825 | 3 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'treatment' has a sta) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000826 | 13 | PASS | 4.072 | 1.04 | 21.29 | 1.199 | 0.4522 | 0.01041 | PASS |
| biomd0000000827 | 10 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -43) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000828 | 6 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000829 | 13 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000830 | 7 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000831 | 3 | PASS | 1.43 | 0.02013 | 24.57 | 0.02256 | 0.26 | 0.002302 | PASS |
| biomd0000000832 | 20 | PASS | 3.191 | 0.622 | 21.73 | 1.605 | 0.3666 | 0.008023 | PASS |
| biomd0000000833 | 61 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -43) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000834 | 75 | PASS | 9.198 | 1.844 | 29.72 | 2.362 | 1.676 | 0.02056 | PASS |
| biomd0000000835 | 55 | PASS | 41.03 | 14.77 | 71.25 | 2.118 | 13.48 | 0.01553 | PASS |
| biomd0000000836 | 2 | PASS | 1.44 | 0.00472 | 18.34 | 0.006891 | 0.311 | 0.0009259 | PASS |
| biomd0000000837 | 8 | PASS | 2.76 | 0.05209 | 29.84 | 0.05417 | 0.3255 | 0.002188 | PASS |
| biomd0000000838 | 3 | PASS | 1.627 | 0.007373 | 23.16 | 0.01754 | 0.3135 | 0.0008978 | PASS |
| biomd0000000839 | 8 | PASS | 2.065 | 0.1186 | 22.09 | 0.2429 | 0.3717 | 0.006278 | PASS |
| biomd0000000840 | 5 | PASS | 1.448 | 0.008758 | 22.32 | 0.02428 | 0.2714 | 0.001033 | PASS |
| biomd0000000842 | 21 | PASS | 2.508 | 0.04273 | 26.01 | 0.05754 | 0.4698 | 0.001354 | PASS |
| biomd0000000843 | 10 | PASS | 2.261 | 0.02909 | 23.26 | 0.05389 | 0.3639 | 0.001617 | PASS |
| biomd0000000844 | 9 | PASS | 4.738 | 11.75 | 23.41 | 3.74 | 0.5004 | 0.04715 | PASS |
| biomd0000000845 | 3 | PASS | 1.432 | 0.05618 | 22.39 | 0.1141 | 0.2792 | 0.007856 | PASS |
| biomd0000000846 | 3 | PASS | 1.615 | 0.008141 | 24.17 | 0.01675 | 0.2736 | 0.001288 | PASS |
| biomd0000000848 | 9 | PASS | 2.096 | 0.04948 | 20.8 | 0.07373 | 0.3938 | 0.001545 | PASS |
| biomd0000000849 | 23 | BAD_TEST (amici, bngsim: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000850 | 3 | PASS | 1.626 | 0.004615 | 21.64 | 0.01181 | 0.2658 | 0.0008993 | PASS |
| biomd0000000851 | 5 | PASS | 1.415 | 0.004041 | 22.04 | 0.005621 | 0.2668 | 0.00103 | PASS |
| biomd0000000852 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -3) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000853 | 9 | PASS | 2.108 | 0.03746 | 25.29 | 0.06536 | 0.3789 | 0.002485 | PASS |
| biomd0000000854 | 4 | PASS | 1.493 | 0.004197 | 22.43 | 0.01317 | 0.278 | 0.0008999 | PASS |
| biomd0000000855 | 4 | PASS | 2.535 | 0.04163 | 22.06 | 0.07678 | 0.2756 | 0.001312 | PASS |
| biomd0000000856 | 26 | DIFF: bngsim wrong (third engine roadrunner (trajectories), third engine fd_roadrunner (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000857 | 10 | PASS | 2.104 | 0.3184 | 25.25 | 0.5171 | 0.3243 | 0.007131 | PASS |
| biomd0000000858 | 10 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000859 | 13 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000860 | 4 | DIFF: amici wrong (third engine roadrunner (trajectories)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000861 | 26 | PASS | 3.087 | 0.1247 | 27.07 | 0.435 | 0.4099 | 0.00265 | PASS |
| biomd0000000862 | 9 | DIFF: amici wrong (third engine roadrunner (trajectories)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000863 | 6 | PASS | 3.295 | 0.01817 | 25.69 | 0.02559 | 0.333 | 0.0008136 | PASS |
| biomd0000000864 | 7 | PASS | 1.607 | 0.01029 | 29.17 | 0.01392 | 0.3545 | 0.00155 | PASS |
| biomd0000000867 | 10 | PASS | 2.755 | 0.1112 | 22.15 | 0.1437 | 0.2923 | 0.001967 | PASS |
| biomd0000000872 | 7 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000873 | 42 | BAD_TEST (amici, bngsim: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000874 | 4 | PASS | 1.65 | 0.007921 | 20.92 | 0.01782 | 0.3184 | 0.0008563 | PASS |
| biomd0000000875 | 4 | PASS | 1.733 | 0.004744 | 21.47 | 0.009358 | 0.2837 | 0.0007653 | PASS |
| biomd0000000876 | 4 | PASS | 1.617 | 0.159 | 21.74 | 0.2904 | 0.2675 | 0.01217 | PASS |
| biomd0000000877 | 4 | PASS | 1.739 | 0.01094 | 21.38 | 0.02505 | 0.3189 | 0.001125 | PASS |
| biomd0000000878 | 3 | PASS | 1.483 | 1.747 | 19.73 | 2.608 | 0.1646 | 0.09259 | PASS |
| biomd0000000879 | 3 | PASS | 1.902 | 0.07446 | 27.62 | 0.08227 | 0.3343 | 0.01093 | PASS |
| biomd0000000880 | 4 | PASS | 1.625 | 0.01179 | 20.8 | 0.02267 | 0.3134 | 0.0009501 | PASS |
| biomd0000000882 | 3 | PASS | 1.647 | 0.005957 | 21.29 | 0.011 | 0.343 | 0.001307 | PASS |
| biomd0000000883 | 75 | PASS | 4.832 | 3.139 | 33.47 | 3.297 | 0.8796 | 0.01839 | PASS |
| biomd0000000884 | 3 | PASS | 1.671 | 0.01226 | 22.28 | 0.04148 | 0.3029 | 0.001526 | PASS |
| biomd0000000885 | 4 | PASS | 1.686 | 0.01085 | 20.36 | 0.02722 | 0.2996 | 0.001258 | PASS |
| biomd0000000886 | 5 | PASS | 1.667 | 0.03423 | 20.91 | 0.06 | 0.3306 | 0.00189 | PASS |
| biomd0000000887 | 4 | PASS | 1.723 | 0.007451 | 19.66 | 0.0189 | 0.2841 | 0.000906 | PASS |
| biomd0000000888 | 4 | PASS | 1.973 | 0.01435 | 21.37 | 0.03102 | 0.3695 | 0.0009342 | PASS |
| biomd0000000889 | 12 | PASS | 6.167 | 0.3143 | 20.86 | 0.09231 | 0.3433 | 0.001936 | PASS |
| biomd0000000890 | 3 | PASS | 1.665 | 0.01574 | 20.64 | 0.02173 | 0.321 | 0.00116 | PASS |
| biomd0000000891 | 3 | PASS | 2.113 | 0.007978 | 21.6 | 0.01333 | 0.3906 | 0.0008054 | PASS |
| biomd0000000892 | 4 | PASS | 1.825 | 0.00748 | 21.2 | 0.01213 | 0.3094 | 0.0007372 | PASS |
| biomd0000000893 | 3 | PASS | 1.523 | 0.1821 | 20.64 | 0.3098 | 0.2533 | 0.02147 | PASS |
| biomd0000000894 | 3 | PASS | 1.788 | 0.005694 | 21.7 | 0.01089 | 0.3256 | 0.000805 | PASS |
| biomd0000000895 | 9 | PASS | 4.169 | 0.4411 | 21.81 | 0.3138 | 0.3751 | 0.003593 | PASS |
| biomd0000000896 | 9 | PASS | 1.573 | 0.03664 | 24.45 | 0.08387 | 0.3386 | 0.002967 | PASS |
| biomd0000000897 | 2 | PASS | 1.568 | 0.003712 | 20.26 | 0.007075 | 0.2609 | 0.0005053 | PASS |
| biomd0000000898 | 5 | PASS | 2.648 | 0.0349 | 21.84 | 0.04513 | 0.3823 | 0.001479 | PASS |
| biomd0000000899 | 12 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000900 | 3 | PASS | 1.857 | 0.1119 | 21.67 | 0.194 | 0.2842 | 0.009868 | PASS |
| biomd0000000901 | 3 | REFERENCE_FAILED (amici: SBMLException: Event Fat_Removal has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000903 | 5 | PASS | 2.277 | 0.03122 | 20.58 | 0.05276 | 0.3481 | 0.001089 | PASS |
| biomd0000000904 | 4 | PASS | 2.143 | 0.02545 | 19.93 | 0.03097 | 0.348 | 0.001186 | PASS |
| biomd0000000905 | 5 | PASS | 1.736 | 0.0111 | 20.85 | 0.01666 | 0.3338 | 0.0008863 | PASS |
| biomd0000000906 | 3 | PASS | 1.619 | 0.00834 | 21.92 | 0.01507 | 0.3091 | 0.0008647 | PASS |
| biomd0000000907 | 34 | PASS | 3.859 | 0.05662 | 22.5 | 0.07745 | 0.554 | 0.001207 | PASS |
| biomd0000000908 | 7 | PASS | 2.665 | 0.04828 | 22.55 | 0.09577 | 0.2722 | 0.001536 | PASS |
| biomd0000000909 | 4 | PASS | 1.928 | 0.01445 | 21.16 | 0.02687 | 0.3516 | 0.001011 | PASS |
| biomd0000000910 | 3 | PASS | 1.712 | 0.01094 | 21.28 | 0.01793 | 0.3131 | 0.0008717 | PASS |
| biomd0000000911 | 3 | PASS | 1.759 | 0.007963 | 21.74 | 0.01806 | 0.2915 | 0.0009144 | PASS |
| biomd0000000912 | 3 | PASS | 1.784 | 0.05649 | 21.39 | 0.1153 | 0.2927 | 0.004734 | PASS |
| biomd0000000913 | 6 | PASS | 2.658 | 0.04006 | 20.84 | 0.05594 | 0.3874 | 0.001228 | PASS |
| biomd0000000914 | 5 | PASS | 1.893 | 0.01571 | 21.03 | 0.0218 | 0.372 | 0.001257 | PASS |
| biomd0000000915 | 10 | PASS | 1.562 | 0.003197 | 22.49 | 0.009491 | 0.2969 | 0.0008164 | PASS |
| biomd0000000916 | 5 | PASS | 1.529 | 0.005414 | 20.16 | 0.008984 | 0.2757 | 0.001087 | PASS |
| biomd0000000917 | 3 | PASS | 1.858 | 0.08817 | 21.76 | 0.2145 | 0.2931 | 0.00484 | PASS |
| biomd0000000918 | 8 | DIFF: amici wrong (third engine roadrunner (trajectories)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000920 | 4 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000921 | 5 | PASS | 2.088 | 0.03189 | 21.59 | 0.05351 | 0.3848 | 0.001756 | PASS |
| biomd0000000922 | 3 | PASS | 1.424 | 0.005664 | 20.82 | 0.01568 | 0.2782 | 0.0007677 | PASS |
| biomd0000000923 | 4 | DIFF: bngsim wrong (tight tolerance (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000924 | 6 | PASS | 2.471 | 0.04992 | 20.89 | 0.08195 | 0.3692 | 0.001719 | PASS |
| biomd0000000925 | 16 | PASS | 2.825 | 0.0942 | 22.62 | 0.1439 | 0.3245 | 0.004575 | PASS |
| biomd0000000926 | 8 | PASS | 6.949 | 0.4325 | 24.12 | 0.3501 | 0.6239 | 0.002865 | PASS |
| biomd0000000928 | 4 | DIFF: bngsim wrong (third engine roadrunner (trajectories), third engine fd_roadrunner (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000929 | 5 | PASS | 2.988 | 0.1032 | 22.71 | 0.09772 | 0.3155 | 0.001583 | PASS |
| biomd0000000930 | 4 | PASS | 1.792 | 0.007239 | 21.61 | 0.01594 | 0.3056 | 0.0006569 | PASS |
| biomd0000000931 | 3 | PASS | 2.741 | 0.0801 | 20.05 | 0.05786 | 0.2305 | 0.001376 | PASS |
| biomd0000000932 | 4 | PASS | 1.479 | 0.02639 | 21.41 | 0.05682 | 0.2812 | 0.003294 | PASS |
| biomd0000000933 | 3 | PASS | 1.601 | 0.01244 | 22.08 | 0.02943 | 0.278 | 0.003595 | PASS |
| biomd0000000934 | 16 | PASS | 1.966 | 0.0346 | 21.02 | 0.04912 | 0.4269 | 0.001415 | PASS |
| biomd0000000935 | 2 | PASS | 2.034 | 0.02595 | 20.77 | 0.021 | 0.2914 | 0.001181 | PASS |
| biomd0000000936 | 1 | PASS | 1.553 | 0.003962 | 20.67 | 0.00457 | 0.2384 | 0.00056 | PASS |
| biomd0000000937 | 3 | PASS | 2.271 | 0.13 | 19.86 | 0.07563 | 0.3017 | 0.002907 | PASS |
| biomd0000000938 | 5 | PASS | 1.698 | 0.0442 | 25.64 | 0.06042 | 0.2816 | 0.002658 | PASS |
| biomd0000000939 | 60 | PASS | 5.988 | 2.879 | 23.44 | 3.958 | 0.9015 | 0.01131 | PASS |
| biomd0000000940 | 20 | PASS | 2.643 | 0.1677 | 18.86 | 0.2035 | 0.3459 | 0.002995 | PASS |
| biomd0000000941 | 8 | PASS | 1.825 | 0.2169 | 25.91 | 0.3223 | 0.3315 | 0.007374 | PASS |
| biomd0000000942 | 18 | PASS | 2.218 | 0.1661 | 24.83 | 0.1642 | 0.4085 | 0.003402 | PASS |
| biomd0000000943 | 52 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: first solve)) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000944 | 3 | PASS | 2.003 | 0.07081 | 22.42 | 0.1144 | 0.4217 | 0.00474 | PASS |
| biomd0000000945 | 5 | PASS | 1.625 | 0.00825 | 22.89 | 0.03178 | 0.2845 | 0.0008202 | PASS |
| biomd0000000946 | 7 | PASS | 1.698 | 0.01555 | 21.67 | 0.06799 | 0.2913 | 0.0009591 | PASS |
| biomd0000000947 | 9 | PASS | 2.073 | 0.01541 | 23.91 | 0.01848 | 0.3915 | 0.001847 | PASS |
| biomd0000000948 | 6 | PASS | 1.583 | 0.01431 | 23.94 | 0.0218 | 0.2768 | 0.002301 | PASS |
| biomd0000000949 | 7 | PASS |  |  |  |  | 2.031 | 0.001167 | PASS |
| biomd0000000950 | 7 | PASS |  |  |  |  | 2.077 | 0.002561 | PASS |
| biomd0000000951 | 34 | DIFF: both wrong (tight tolerance (trajectories)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000952 | 15 | BAD_TEST (amici, bngsim: RuntimeError: AMICI simulation failed with status -42) |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000953 | 27 | PASS | 3.292 | 0.399 | 26.65 | 0.4455 | 0.4359 | 0.005397 | PASS |
| biomd0000000954 | 25 | PASS | 4.414 | 0.4987 | 26.85 | 0.5104 | 0.5919 | 0.007859 | PASS |
| biomd0000000959 | 41 | PASS | 3.171 | 1.135 | 20.56 | 1.818 | 0.4754 | 0.009687 | PASS |
| biomd0000000965 | 5 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000966 | 7 | PASS | 1.643 | 0.007401 | 20.71 | 0.01515 | 0.3287 | 0.0009887 | PASS |
| biomd0000000967 | 4 | PASS | 1.506 | 0.007252 | 21.07 | 0.01263 | 0.3193 | 0.0008282 | PASS |
| biomd0000000968 | 10 | PASS | 1.366 | 0.007248 | 24.4 | 0.009449 | 0.2701 | 0.0008672 | PASS |
| biomd0000000973 | 2 | PASS | 1.636 | 0.00469 | 24.09 | 0.007884 | 0.3396 | 0.000921 | PASS |
| biomd0000000975 | 19 | PASS | 4.69 | 0.9553 | 26.56 | 0.6866 | 0.6573 | 0.007575 | PASS |
| biomd0000000979 | 5 | PASS | 1.495 | 0.005468 | 26.12 | 0.01415 | 0.2591 | 0.000881 | PASS |
| biomd0000000985 | 7 | PASS | 1.883 | 0.009082 | 22.19 | 0.01703 | 0.35 | 0.001074 | PASS |
| biomd0000000986 | 8 | PASS | 1.546 | 0.005167 | 23.58 | 0.008724 | 0.2835 | 0.001458 | PASS |
| biomd0000000987 | 9 | PASS | 1.526 | 0.008659 | 20.32 | 0.01891 | 0.2664 | 0.001124 | PASS |
| biomd0000000989 | 23 | PASS | 4.039 | 0.4244 | 20.83 | 0.5735 | 0.4673 | 0.005381 | PASS |
| biomd0000000990 | 23 | PASS | 4.012 | 0.4221 | 21.18 | 0.5774 | 0.4637 | 0.005611 | PASS |
| biomd0000000994 | 23 | DIFF: bngsim wrong (third engine roadrunner (trajectories), third engine fd_roadrunner (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000995 | 23 | DIFF: bngsim wrong (third engine roadrunner (trajectories), third engine fd_roadrunner (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000996 | 23 | DIFF: bngsim wrong (third engine roadrunner (trajectories), third engine fd_roadrunner (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000000997 | 23 | PASS | 4.218 | 0.2578 | 20.4 | 0.3215 | 0.4815 | 0.003472 | PASS |
| biomd0000000998 | 23 | PASS | 3.945 | 0.3707 | 21.89 | 0.4187 | 0.472 | 0.004643 | PASS |
| biomd0000000999 | 23 | PASS | 4.155 | 0.3902 | 22.35 | 0.4748 | 0.4677 | 0.004414 | PASS |
| biomd0000001000 | 23 | PASS | 4.057 | 0.4381 | 21.4 | 0.4479 | 0.4707 | 0.006296 | PASS |
| biomd0000001001 | 23 | PASS | 4.217 | 0.4197 | 22.44 | 0.4529 | 0.4798 | 0.005431 | PASS |
| biomd0000001002 | 23 | PASS | 4.07 | 0.4053 | 21.05 | 0.4315 | 0.4776 | 0.005507 | PASS |
| biomd0000001003 | 23 | PASS | 4.16 | 0.4296 | 20.65 | 0.4431 | 0.476 | 0.00599 | PASS |
| biomd0000001004 | 10 | PASS | 1.445 | 0.0248 | 20.05 | 0.04533 | 0.3079 | 0.001629 | PASS |
| biomd0000001005 | 41 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001006 | 10 | UNSUPPORTED (amici, bngsim: SBMLException: Events with execution delays are currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000001007 | 4 | PASS | 2.866 | 0.2823 | 24.68 | 0.2122 | 0.296 | 0.007693 | PASS |
| biomd0000001009 | 6 | PASS | 3.044 | 0.1657 | 22.83 | 0.1512 | 0.3293 | 0.00519 | PASS |
| biomd0000001010 | 3 | PASS | 2.625 | 0.08615 | 24.36 | 0.07684 | 0.3613 | 0.003961 | PASS |
| biomd0000001011 | 3 | PASS | 1.37 | 0.005065 | 21.1 | 0.01295 | 0.2491 | 0.001014 | PASS |
| biomd0000001012 | 4 | PASS | 1.734 | 0.03101 | 21.85 | 0.07562 | 0.2962 | 0.003575 | PASS |
| biomd0000001013 | 2 | PASS | 1.605 | 0.005124 | 19.94 | 0.01306 | 0.2601 | 0.0008317 | PASS |
| biomd0000001014 | 5 | PASS | 1.693 | 0.02827 | 20.77 | 0.0756 | 0.3263 | 0.002275 | PASS |
| biomd0000001015 | 6 | PASS | 1.867 | 0.02831 | 22.86 | 0.05659 | 0.3372 | 0.001424 | PASS |
| biomd0000001016 | 8 | PASS | 1.531 | 0.01972 | 24.81 | 0.04906 | 0.2614 | 0.001471 | PASS |
| biomd0000001017 | 13 | PASS | 1.564 | 0.02577 | 24.32 | 0.06129 | 0.3147 | 0.001198 | PASS |
| biomd0000001018 | 22 | PASS | 2.012 | 0.06406 | 24.65 | 0.1435 | 0.4522 | 0.001971 | PASS |
| biomd0000001019 | 3 | REFERENCE_FAILED (amici: SBMLException: Event event1 has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001020 | 3 | REFERENCE_FAILED (amici: SBMLException: Event event1 has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001021 | 7 | PASS | 1.77 | 0.01584 | 21.61 | 0.03063 | 0.281 | 0.001484 | PASS |
| biomd0000001022 | 4 | PASS | 1.718 | 0.01579 | 21.15 | 0.03117 | 0.3074 | 0.001914 | PASS |
| biomd0000001023 | 3 | PASS | 1.802 | 0.01119 | 21.07 | 0.01852 | 0.3273 | 0.0009138 | PASS |
| biomd0000001024 | 2 | PASS | 1.549 | 0.01635 | 21.03 | 0.04169 | 0.26 | 0.003119 | PASS |
| biomd0000001025 | 4 | PASS | 1.98 | 0.02799 | 26.67 | 0.03674 | 0.3228 | 0.003001 | PASS |
| biomd0000001026 | 1 | PASS | 1.405 | 0.004139 | 25.52 | 0.01406 | 0.2237 | 0.001268 | PASS |
| biomd0000001027 | 20 | PASS | 4.216 | 0.1444 | 32.89 | 0.2956 | 0.4682 | 0.006 | PASS |
| biomd0000001028 | 21 | PASS | 4.342 | 0.1067 | 31.84 | 0.2176 | 0.4916 | 0.005357 | PASS |
| biomd0000001029 | 21 | DIFF: amici wrong (third engine roadrunner (trajectories)) |  |  |  |  |  |  | withheld: correctness DIFF |
| biomd0000001030 | 3 | PASS | 1.346 | 0.007215 | 24.27 | 0.02272 | 0.2952 | 0.001543 | PASS |
| biomd0000001031 | 3 | PASS | 1.544 | 0.004451 | 21.11 | 0.01231 | 0.2502 | 0.001072 | PASS |
| biomd0000001032 | 4 | PASS | 1.442 | 0.00783 | 22.7 | 0.01498 | 0.2774 | 0.002288 | PASS |
| biomd0000001033 | 6 | PASS | 2.216 | 0.09664 | 21.46 | 0.2072 | 0.4025 | 0.002504 | PASS |
| biomd0000001034 | 4 | PASS | 1.787 | 0.00878 | 22.54 | 0.02032 | 0.3236 | 0.0009187 | PASS |
| biomd0000001035 | 4 | PASS | 1.697 | 0.01104 | 20.5 | 0.02757 | 0.3269 | 0.001072 | PASS |
| biomd0000001036 | 3 | PASS | 1.69 | 0.0133 | 21.23 | 0.04707 | 0.2865 | 0.00132 | PASS |
| biomd0000001037 | 2 | PASS | 1.398 | 0.00585 | 20.34 | 0.01072 | 0.2721 | 0.001016 | PASS |
| biomd0000001038 | 3 | PASS | 1.858 | 0.0111 | 20.58 | 0.02416 | 0.3702 | 0.001087 | PASS |
| biomd0000001039 | 20 | PASS | 3.83 | 0.2005 | 32.28 | 0.3862 | 0.5006 | 0.006408 | PASS |
| biomd0000001040 | 1 | PASS | 1.273 | 0.002199 | 26.76 | 0.007826 | 0.2322 | 0.0008298 | PASS |
| biomd0000001041 | 4 | PASS | 1.69 | 0.01446 | 20.91 | 0.02648 | 0.3094 | 0.001297 | PASS |
| biomd0000001042 | 6 | PASS | 2.85 | 0.2243 | 22.29 | 0.1549 | 0.3011 | 0.002488 | PASS |
| biomd0000001043 | 4 | PASS | 1.451 | 0.01121 | 23.19 | 0.02324 | 0.273 | 0.002563 | PASS |
| biomd0000001044 | 30 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001047 | 4 | PASS | 2.133 | 0.007254 | 21.82 | 0.01601 | 0.313 | 0.001225 | PASS |
| biomd0000001048 | 3 | PASS | 1.732 | 0.008441 | 21.18 | 0.02102 | 0.3166 | 0.000928 | PASS |
| biomd0000001052 | 3 | PASS | 1.902 | 0.01135 | 22 | 0.01817 | 0.3457 | 0.0009083 | PASS |
| biomd0000001053 | 6 | PASS | 1.587 | 0.03531 | 21.54 | 0.06586 | 0.294 | 0.002858 | PASS |
| biomd0000001054 | 7 | PASS | 0.3802 | 0.01203 | 21.36 | 0.03619 | 0.3148 | 0.001223 | PASS |
| biomd0000001055 | 19 | PASS | 2.466 | 0.04865 | 21.36 | 0.06811 | 0.4843 | 0.0018 | PASS |
| biomd0000001056 | 3 | PASS | 1.572 | 0.007229 | 22.57 | 0.01803 | 0.2876 | 0.001128 | PASS |
| biomd0000001057 | 2 | PASS | 1.477 | 0.00847 | 19.56 | 0.01638 | 0.2918 | 0.001089 | PASS |
| biomd0000001058 | 10 | PASS | 5.113 | 0.4781 | 21.08 | 0.4203 | 0.6808 | 0.006916 | PASS |
| biomd0000001059 | 10 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Output sensitivities are not supported for this model's events: event 'cascade__1' has a st) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000001060 | 2 | PASS | 2.678 | 0.03887 | 22.39 | 0.02745 | 0.3105 | 0.001045 | PASS |
| biomd0000001065 | 148 | PASS | 33.74 | 26.37 | 66.13 | 3.967 | 7.17 | 0.04062 | PASS |
| biomd0000001072 | 6 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000001077 | 15 | PASS | 2.737 | 0.05071 | 27.96 | 0.1041 | 0.5008 | 0.001552 | PASS |

Structure not shown on 28 of 992 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

