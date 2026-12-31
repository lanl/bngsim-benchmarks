## amici-ode-sbml: BNGsim vs AMICI: plain ODE on BioModels SBML

992 of 992 models have a correctness result: BAD_TEST 26, DIFF 13, PASS 865, REFERENCE_FAILED 81, UNSUPPORTED 7.
DIFF attributions by the sweep's checks: attributed: amici 1, attributed: both 2, unattributed 10.
amici refuted by other engines (REFERENCE_FAILED): 16.
Timed where both agreed: 865 models.
- other/bngsim warm solve, geometric mean 2.69 (95% CI 2.58-2.79; 865 models)
- other/bngsim pre-simulation, geometric mean 45.1 (95% CI 43-47.3; 865 models)

| model | species | finding | bngsim pre-sim s | bngsim solve s | other pre-sim s | other solve s | timing |
|---|---:|---|---:|---:|---:|---:|---|
| biomd0000000001 | 12 | PASS | 0.4944 | 0.001958 | 27.57 | 0.007226 | PASS |
| biomd0000000002 | 13 | PASS | 0.3968 | 0.001428 | 26.01 | 0.004403 | PASS |
| biomd0000000003 | 3 | PASS | 0.3185 | 0.002681 | 26.68 | 0.009438 | PASS |
| biomd0000000004 | 5 | PASS | 0.3533 | 0.002827 | 26.92 | 0.009522 | PASS |
| biomd0000000005 | 9 | PASS | 0.316 | 0.003185 | 31.21 | 0.007341 | PASS |
| biomd0000000006 | 4 | PASS | 0.2562 | 0.0008862 | 32.02 | 0.003279 | PASS |
| biomd0000000007 | 22 | REFERENCE_FAILED (amici: SBMLException: Events with execution delays are currently not supported in AMICI.) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000008 | 5 | PASS | 0.344 | 0.0015 | 27.4 | 0.005451 | PASS |
| biomd0000000009 | 26 | PASS | 0.4555 | 0.003945 | 28.13 | 0.0116 | PASS |
| biomd0000000010 | 8 | PASS | 0.4 | 0.005802 | 25.95 | 0.01143 | PASS |
| biomd0000000011 | 22 | PASS | 0.4224 | 0.001358 | 26.28 | 0.004735 | PASS |
| biomd0000000012 | 6 | PASS | 1.299 | 0.001209 | 26.51 | 0.004227 | PASS |
| biomd0000000013 | 27 | PASS | 1.047 | 0.007205 | 34.16 | 0.02053 | PASS |
| biomd0000000014 | 86 | PASS | 2.722 | 0.00491 | 31.31 | 0.0175 | PASS |
| biomd0000000015 | 18 | PASS | 1.064 | 0.001636 | 33.81 | 0.01703 | PASS |
| biomd0000000016 | 7 | PASS | 0.3872 | 0.002813 | 30.54 | 0.009728 | PASS |
| biomd0000000017 | 19 | PASS | 1.001 | 0.002498 | 34.1 | 0.006723 | PASS |
| biomd0000000018 | 33 | PASS | 1.223 | 0.002155 | 33.28 | 0.007361 | PASS |
| biomd0000000019 | 100 | PASS | 3.061 | 0.02327 | 35.55 | 0.04208 | PASS |
| biomd0000000020 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000021 | 10 | PASS | 0.4804 | 0.002226 | 24.99 | 0.007946 | PASS |
| biomd0000000022 | 13 | PASS | 0.6121 | 0.001606 | 32.11 | 0.005368 | PASS |
| biomd0000000023 | 13 | PASS | 0.7929 | 0.003021 | 34.99 | 0.01138 | PASS |
| biomd0000000026 | 11 | PASS | 0.3023 | 0.00135 | 25.48 | 0.004436 | PASS |
| biomd0000000027 | 5 | PASS | 0.3216 | 0.002082 | 31.13 | 0.008938 | PASS |
| biomd0000000028 | 16 | PASS | 0.3667 | 0.002913 | 25.56 | 0.008597 | PASS |
| biomd0000000029 | 6 | PASS | 0.5316 | 0.002058 | 31.12 | 0.009483 | PASS |
| biomd0000000030 | 18 | PASS | 0.3857 | 0.001883 | 26.34 | 0.005166 | PASS |
| biomd0000000031 | 6 | PASS | 0.3596 | 0.002115 | 31.87 | 0.008778 | PASS |
| biomd0000000032 | 37 | PASS | 0.5483 | 0.01247 | 32 | 0.02285 | PASS |
| biomd0000000033 | 32 | PASS | 0.6234 | 0.003831 | 32.48 | 0.009116 | PASS |
| biomd0000000035 | 10 | PASS | 0.3127 | 0.002678 | 29.81 | 0.005791 | PASS |
| biomd0000000036 | 3 | PASS | 0.3509 | 0.002946 | 30.12 | 0.00936 | PASS |
| biomd0000000037 | 12 | PASS | 0.3557 | 0.001952 | 31 | 0.006848 | PASS |
| biomd0000000038 | 17 | PASS | 0.3813 | 0.002146 | 32.19 | 0.004858 | PASS |
| biomd0000000039 | 5 | PASS | 0.3872 | 0.001778 | 25.51 | 0.005559 | PASS |
| biomd0000000040 | 5 | REFERENCE_FAILED (amici: SBMLException: StoichiometryMath is currently not supported for species references.) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000041 | 10 | PASS | 0.5077 | 0.003239 | 25.79 | 0.008126 | PASS |
| biomd0000000042 | 15 | PASS | 0.492 | 0.02627 | 25.76 | 0.02952 | PASS |
| biomd0000000043 | 5 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000044 | 4 | PASS | 0.4054 | 0.003964 | 24.56 | 0.01082 | PASS |
| biomd0000000045 | 4 | PASS | 0.3573 | 0.001201 | 24.83 | 0.003787 | PASS |
| biomd0000000046 | 16 | PASS | 0.3465 | 0.000965 | 31 | 0.003975 | PASS |
| biomd0000000047 | 2 | PASS | 0.314 | 0.001148 | 26.69 | 0.004054 | PASS |
| biomd0000000048 | 23 | PASS | 0.5296 | 0.001896 | 26.58 | 0.005693 | PASS |
| biomd0000000049 | 99 | PASS | 2.101 | 0.00524 | 34.88 | 0.02368 | PASS |
| biomd0000000050 | 14 | PASS | 0.2814 | 0.001039 | 25.7 | 0.004183 | PASS |
| biomd0000000051 | 18 | PASS | 1.608 | 0.004491 | 30.96 | 0.01423 | PASS |
| biomd0000000052 | 11 | PASS | 0.2431 | 0.0009083 | 26.03 | 0.003666 | PASS |
| biomd0000000053 | 6 | PASS | 0.3345 | 0.002139 | 25.29 | 0.01075 | PASS |
| biomd0000000054 | 3 | PASS | 0.4265 | 0.002362 | 26.28 | 0.009469 | PASS |
| biomd0000000055 | 13 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000056 | 54 | PASS | 3.173 | 0.00751 | 31.55 | 0.009058 | PASS |
| biomd0000000057 | 6 | PASS | 0.3783 | 0.001419 | 26.9 | 0.004579 | PASS |
| biomd0000000058 | 4 | PASS | 0.4225 | 0.001413 | 26.46 | 0.005071 | PASS |
| biomd0000000059 | 6 | PASS | 2.979 | 0.00164 | 29.3 | 0.006302 | PASS |
| biomd0000000060 | 4 | PASS | 0.305 | 0.002943 | 25.49 | 0.01465 | PASS |
| biomd0000000061 | 25 | PASS | 0.8791 | 0.007904 | 32.39 | 0.021 | PASS |
| biomd0000000062 | 4 | PASS | 0.3185 | 0.001908 | 26.16 | 0.006209 | PASS |
| biomd0000000063 | 9 | PASS | 1.571 | 0.001732 | 37.62 | 0.005323 | PASS |
| biomd0000000064 | 26 | PASS | 2.146 | 0.006202 | 32.71 | 0.01238 | PASS |
| biomd0000000065 | 9 | PASS | 0.422 | 0.00125 | 30.54 | 0.004423 | PASS |
| biomd0000000066 | 11 | PASS | 0.7334 | 0.00132 | 26.79 | 0.004811 | PASS |
| biomd0000000067 | 8 | PASS | 0.366 | 0.003158 | 31 | 0.008839 | PASS |
| biomd0000000068 | 9 | PASS | 0.3544 | 0.001501 | 30.96 | 0.007095 | PASS |
| biomd0000000069 | 10 | PASS | 0.3722 | 0.002288 | 26.49 | 0.009861 | PASS |
| biomd0000000070 | 45 | PASS | 1.94 | 0.004913 | 35.13 | 0.01252 | PASS |
| biomd0000000071 | 27 | PASS | 3.527 | 0.004452 | 36.19 | 0.009373 | PASS |
| biomd0000000072 | 7 | PASS | 0.3251 | 0.002446 | 24.58 | 0.00534 | PASS |
| biomd0000000073 | 16 | PASS | 0.625 | 0.002638 | 24.97 | 0.008942 | PASS |
| biomd0000000074 | 19 | PASS | 0.7148 | 0.001431 | 25.39 | 0.004823 | PASS |
| biomd0000000075 | 13 | PASS | 1.47 | 0.001928 | 31.35 | 0.005301 | PASS |
| biomd0000000076 | 3 | PASS | 0.4145 | 0.001468 | 30.13 | 0.005614 | PASS |
| biomd0000000077 | 8 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000078 | 16 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000079 | 3 | PASS | 0.3018 | 0.001897 | 24.16 | 0.00581 | PASS |
| biomd0000000080 | 10 | PASS | 0.2835 | 0.002977 | 24.51 | 0.009108 | PASS |
| biomd0000000081 | 23 | PASS | 0.6607 | 0.005907 | 35.2 | 0.01217 | PASS |
| biomd0000000082 | 10 | PASS | 0.2852 | 0.0008525 | 25.83 | 0.003629 | PASS |
| biomd0000000083 | 19 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000084 | 8 | PASS | 0.3437 | 0.001151 | 25.22 | 0.004069 | PASS |
| biomd0000000085 | 17 | PASS | 0.4264 | 0.002024 | 26.01 | 0.006037 | PASS |
| biomd0000000086 | 17 | PASS | 0.5056 | 0.001675 | 25.52 | 0.004837 | PASS |
| biomd0000000087 | 55 | PASS | 1.041 | 0.002923 | 35.47 | 0.007051 | PASS |
| biomd0000000088 | 105 | PASS | 1.78 | 0.006751 | 37.07 | 0.01836 | PASS |
| biomd0000000089 | 16 | PASS | 0.6813 | 0.002258 | 26.73 | 0.007439 | PASS |
| biomd0000000090 | 26 | PASS | 0.5247 | 0.003459 | 31.28 | 0.01324 | PASS |
| biomd0000000091 | 16 | PASS | 0.4113 | 0.002006 | 30.01 | 0.005158 | PASS |
| biomd0000000092 | 4 | PASS | 0.2415 | 0.00174 | 24.54 | 0.008611 | PASS |
| biomd0000000093 | 34 | PASS | 0.8013 | 0.001588 | 33.35 | 0.006306 | PASS |
| biomd0000000094 | 34 | PASS | 0.779 | 0.003042 | 33.88 | 0.01209 | PASS |
| biomd0000000095 | 19 | PASS | 0.7727 | 0.002496 | 28.48 | 0.0187 | PASS |
| biomd0000000096 | 19 | PASS | 0.7858 | 0.002584 | 28.49 | 0.01482 | PASS |
| biomd0000000097 | 19 | PASS | 0.7637 | 0.002255 | 28.52 | 0.01042 | PASS |
| biomd0000000098 | 2 | PASS | 0.338 | 0.003631 | 24.06 | 0.007657 | PASS |
| biomd0000000099 | 7 | PASS | 0.282 | 0.001987 | 24.99 | 0.006897 | PASS |
| biomd0000000100 | 5 | PASS | 0.4922 | 0.005006 | 30.56 | 0.01399 | PASS |
| biomd0000000101 | 6 | PASS | 0.3056 | 0.00242 | 26.91 | 0.009288 | PASS |
| biomd0000000102 | 13 | PASS | 0.4317 | 0.002533 | 25.67 | 0.01042 | PASS |
| biomd0000000103 | 17 | PASS | 0.6205 | 0.002747 | 24.14 | 0.01177 | PASS |
| biomd0000000104 | 6 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000105 | 39 | PASS | 1.204 | 0.00138 | 32.54 | 0.006118 | PASS |
| biomd0000000106 | 25 | PASS | 0.8321 | 0.003292 | 33.52 | 0.008147 | PASS |
| biomd0000000107 | 14 | PASS | 0.4881 | 0.002056 | 26.68 | 0.006054 | PASS |
| biomd0000000108 | 9 | PASS | 0.36 | 0.001119 | 31.12 | 0.004303 | PASS |
| biomd0000000109 | 57 | PASS | 1.204 | 0.002875 | 30.16 | 0.007777 | PASS |
| biomd0000000110 | 15 | PASS | 0.4705 | 0.005669 | 30.96 | 0.01528 | PASS |
| biomd0000000111 | 10 | PASS | 2.359 | 0.008831 | 33.59 | 0.006568 | PASS |
| biomd0000000112 | 10 | PASS | 0.3371 | 0.003226 | 23.69 | 0.01084 | PASS |
| biomd0000000113 | 4 | PASS | 0.4018 | 0.005532 | 32 | 0.01098 | PASS |
| biomd0000000114 | 2 | PASS | 0.2694 | 0.001338 | 25.8 | 0.005731 | PASS |
| biomd0000000115 | 2 | PASS | 0.3318 | 0.001245 | 27.22 | 0.00426 | PASS |
| biomd0000000116 | 6 | PASS | 0.384 | 0.000748 | 24.63 | 0.00351 | PASS |
| biomd0000000117 | 2 | PASS | 0.339 | 0.003539 | 27.42 | 0.00769 | PASS |
| biomd0000000118 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000119 | 1 | PASS | 0.5759 | 0.001016 | 28.79 | 0.004549 | PASS |
| biomd0000000120 | 5 | PASS | 0.3038 | 0.002374 | 26.92 | 0.008743 | PASS |
| biomd0000000121 | 6 | PASS | 1.294 | 0.003865 | 28.15 | 0.01222 | PASS |
| biomd0000000122 | 14 | PASS | 0.4176 | 0.001424 | 28.72 | 0.004915 | PASS |
| biomd0000000123 | 14 | PASS | 0.4205 | 0.001952 | 24.59 | 0.007551 | PASS |
| biomd0000000124 | 2 | PASS | 0.6526 | 0.002429 | 31.12 | 0.01177 | PASS |
| biomd0000000125 | 5 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000126 | 9 | PASS | 1.451 | 0.001973 | 28.9 | 0.006294 | PASS |
| biomd0000000127 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000128 | 3 | PASS | 1.465 | 0.002559 | 28.75 | 0.01256 | PASS |
| biomd0000000129 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000130 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000131 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000132 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000133 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000134 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000135 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000136 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000137 | 21 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000138 | 1 | PASS | 1.339 | 0.001885 | 26.9 | 0.009473 | PASS |
| biomd0000000139 | 24 | PASS | 0.608 | 0.001728 | 30.62 | 0.005706 | PASS |
| biomd0000000140 | 24 | PASS | 0.6067 | 0.001761 | 30.19 | 0.005746 | PASS |
| biomd0000000141 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000142 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000143 | 20 | PASS | 0.4359 | 0.002459 | 26.41 | 0.007349 | PASS |
| biomd0000000144 | 18 | PASS | 0.8116 | 0.004867 | 29.91 | 0.005938 | PASS |
| biomd0000000145 | 7 | PASS | 0.4702 | 0.004553 | 27.07 | 0.01359 | PASS |
| biomd0000000146 | 36 | PASS | 0.8906 | 0.003507 | 35.17 | 0.008207 | PASS |
| biomd0000000147 | 24 | PASS | 0.5134 | 0.001289 | 26.22 | 0.004801 | PASS |
| biomd0000000148 | 7 | PASS | 0.3719 | 0.005154 | 34.74 | 0.0127 | PASS |
| biomd0000000149 | 28 | PASS | 0.5783 | 0.003448 | 28.13 | 0.01333 | PASS |
| biomd0000000150 | 4 | PASS | 0.2717 | 0.002218 | 26.32 | 0.008953 | PASS |
| biomd0000000151 | 68 | PASS | 1.023 | 0.001776 | 34.33 | 0.00817 | PASS |
| biomd0000000152 | 64 | PASS | 1.056 | 0.002523 | 34.4 | 0.008579 | PASS |
| biomd0000000153 | 75 | PASS | 1.324 | 0.002779 | 35.13 | 0.009512 | PASS |
| biomd0000000154 | 2 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "delay" of type "<class 'sbmlmath.cfunction.Delay'>" as part of a : "d) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000155 | 2 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "delay" of type "<class 'sbmlmath.cfunction.Delay'>" as part of a : "d) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000156 | 3 | PASS | 0.2457 | 0.002438 | 25.96 | 0.00853 | PASS |
| biomd0000000157 | 3 | PASS | 0.2659 | 0.004388 | 25.72 | 0.01153 | PASS |
| biomd0000000158 | 3 | PASS | 0.2782 | 0.004995 | 29 | 0.008111 | PASS |
| biomd0000000159 | 3 | PASS | 0.2401 | 0.0008202 | 24.75 | 0.003105 | PASS |
| biomd0000000160 | 25 | PASS | 0.5252 | 0.003413 | 33.83 | 0.01056 | PASS |
| biomd0000000161 | 46 | PASS | 2.061 | 0.004662 | 35.38 | 0.01124 | PASS |
| biomd0000000162 | 32 | PASS | 2.594 | 0.004647 | 34.18 | 0.01643 | PASS |
| biomd0000000163 | 16 | PASS | 0.3998 | 0.003355 | 26.17 | 0.009849 | PASS |
| biomd0000000164 | 26 | PASS | 1.681 | 0.002303 | 33.03 | 0.006537 | PASS |
| biomd0000000165 | 37 | PASS | 1.967 | 0.002206 | 35.4 | 0.007141 | PASS |
| biomd0000000166 | 3 | PASS | 0.3741 | 0.006879 | 26.79 | 0.01575 | PASS |
| biomd0000000167 | 9 | PASS | 1.419 | 0.001786 | 31.83 | 0.007199 | PASS |
| biomd0000000168 | 7 | PASS | 0.3678 | 0.00124 | 26.07 | 0.005246 | PASS |
| biomd0000000169 | 11 | PASS | 0.4268 | 0.001743 | 24.58 | 0.007013 | PASS |
| biomd0000000170 | 7 | PASS | 0.357 | 0.002782 | 26.15 | 0.01096 | PASS |
| biomd0000000171 | 12 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000172 | 25 | PASS | 1.098 | 0.003434 | 35.49 | 0.00839 | PASS |
| biomd0000000173 | 26 | PASS | 1.642 | 0.001554 | 33.92 | 0.008428 | PASS |
| biomd0000000174 | 4 | PASS | 0.3604 | 0.002018 | 26.12 | 0.009815 | PASS |
| biomd0000000175 | 120 | PASS | 3.735 | 0.01176 | 35.07 | 0.06568 | PASS |
| biomd0000000176 | 25 | PASS | 1.13 | 0.00162 | 33.47 | 0.006972 | PASS |
| biomd0000000177 | 28 | PASS | 1.227 | 0.003507 | 36.18 | 0.008126 | PASS |
| biomd0000000178 | 6 | PASS | 0.2621 | 0.0008643 | 26.43 | 0.003287 | PASS |
| biomd0000000179 | 7 | PASS | 1.269 | 0.001175 | 27.11 | 0.004834 | PASS |
| biomd0000000180 | 8 | PASS | 1.361 | 0.002855 | 28.58 | 0.01234 | PASS |
| biomd0000000181 | 6 | PASS | 0.4578 | 0.001559 | 24.57 | 0.005927 | PASS |
| biomd0000000182 | 37 | PASS | 1.018 | 0.002359 | 35.65 | 0.007928 | PASS |
| biomd0000000183 | 67 | PASS | 3.501 | 0.02047 | 45.21 | 0.01215 | PASS |
| biomd0000000184 | 3 | PASS | 0.39 | 0.001264 | 25.02 | 0.004598 | PASS |
| biomd0000000185 | 8 | PASS | 0.4479 | 0.002126 | 25.99 | 0.007118 | PASS |
| biomd0000000186 | 11 | PASS | 0.3817 | 0.001931 | 26.4 | 0.007115 | PASS |
| biomd0000000187 | 11 | PASS | 0.3632 | 0.002643 | 27.89 | 0.0098 | PASS |
| biomd0000000188 | 20 | PASS | 0.3369 | 0.001136 | 31.39 | 0.004387 | PASS |
| biomd0000000189 | 18 | PASS | 0.363 | 0.001141 | 34.01 | 0.003972 | PASS |
| biomd0000000190 | 11 | PASS | 0.6876 | 0.0037 | 34.67 | 0.01231 | PASS |
| biomd0000000191 | 3 | PASS | 0.3556 | 0.001035 | 30.74 | 0.003766 | PASS |
| biomd0000000192 | 13 | PASS | 0.3727 | 0.00407 | 31.71 | 0.01131 | PASS |
| biomd0000000193 | 8 | PASS | 0.3305 | 0.002371 | 27.12 | 0.009442 | PASS |
| biomd0000000194 | 5 | PASS | 0.271 | 0.0008775 | 27.41 | 0.003447 | PASS |
| biomd0000000195 | 11 | PASS | 1.278 | 0.004038 | 31.24 | 0.004746 | PASS |
| biomd0000000197 | 7 | PASS | 0.311 | 0.00272 | 24.36 | 0.009952 | PASS |
| biomd0000000198 | 12 | PASS | 0.3624 | 0.0041 | 30.55 | 0.01144 | PASS |
| biomd0000000199 | 15 | PASS | 0.4169 | 0.001477 | 32.16 | 0.004182 | PASS |
| biomd0000000200 | 22 | PASS | 0.5224 | 0.001692 | 32.8 | 0.005297 | PASS |
| biomd0000000201 | 26 | PASS | 0.7238 | 0.002593 | 32.92 | 0.006358 | PASS |
| biomd0000000202 | 9 | PASS | 0.5561 | 0.003538 | 27.91 | 0.01041 | PASS |
| biomd0000000203 | 12 | PASS | 0.4128 | 0.002742 | 31.31 | 0.01088 | PASS |
| biomd0000000204 | 12 | PASS | 0.3894 | 0.002731 | 30.11 | 0.01107 | PASS |
| biomd0000000205 | 194 | PASS | 2.581 | 0.01048 | 37.39 | 0.05084 | PASS |
| biomd0000000206 | 9 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000207 | 6 | PASS | 0.4022 | 0.001029 | 27.01 | 0.005179 | PASS |
| biomd0000000208 | 6 | PASS | 1.306 | 0.001065 | 27.42 | 0.003898 | PASS |
| biomd0000000209 | 20 | PASS | 0.5187 | 0.002853 | 30.87 | 0.01194 | PASS |
| biomd0000000210 | 18 | PASS | 0.4907 | 0.001179 | 32.37 | 0.005233 | PASS |
| biomd0000000211 | 27 | PASS | 1.005 | 0.008137 | 33.1 | 0.01453 | PASS |
| biomd0000000212 | 31 | PASS | 0.7559 | 0.00181 | 34.76 | 0.007032 | PASS |
| biomd0000000213 | 14 | PASS | 0.4749 | 0.001193 | 30.72 | 0.004582 | PASS |
| biomd0000000214 | 16 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000215 | 7 | PASS | 0.3384 | 0.0031 | 27.11 | 0.0103 | PASS |
| biomd0000000216 | 6 | PASS | 0.4213 | 0.002742 | 25.36 | 0.009374 | PASS |
| biomd0000000217 | 22 | PASS | 1.813 | 0.002845 | 42.52 | 0.01435 | PASS |
| biomd0000000218 | 13 | PASS | 0.6911 | 0.002829 | 32.86 | 0.009018 | PASS |
| biomd0000000219 | 13 | PASS | 0.7226 | 0.002223 | 33.82 | 0.005865 | PASS |
| biomd0000000220 | 58 | PASS | 0.7484 | 0.001817 | 28.81 | 0.009732 | PASS |
| biomd0000000221 | 12 | PASS | 0.5845 | 0.002107 | 33.13 | 0.005916 | PASS |
| biomd0000000222 | 12 | PASS | 0.5661 | 0.004757 | 30.74 | 0.0135 | PASS |
| biomd0000000223 | 86 | PASS | 2.136 | 0.003368 | 35.97 | 0.01217 | PASS |
| biomd0000000224 | 4 | PASS | 0.3129 | 0.002714 | 25.92 | 0.01095 | PASS |
| biomd0000000225 | 5 | PASS | 1.576 | 0.00322 | 30.02 | 0.009701 | PASS |
| biomd0000000226 | 24 | PASS | 0.3846 | 0.001266 | 30 | 0.007305 | PASS |
| biomd0000000227 | 60 | PASS | 0.8173 | 0.001342 | 34.02 | 0.007488 | PASS |
| biomd0000000228 | 9 | PASS | 0.4426 | 0.002183 | 26.36 | 0.009926 | PASS |
| biomd0000000229 | 7 | PASS | 0.2855 | 0.001504 | 24.19 | 0.005799 | PASS |
| biomd0000000230 | 26 | PASS | 0.5573 | 0.002479 | 32.27 | 0.0126 | PASS |
| biomd0000000231 | 6 | PASS | 0.3165 | 0.0008645 | 30.44 | 0.003464 | PASS |
| biomd0000000232 | 14 | PASS | 0.5211 | 0.00165 | 30.83 | 0.004596 | PASS |
| biomd0000000233 | 4 | PASS | 0.2548 | 0.00257 | 30.95 | 0.008953 | PASS |
| biomd0000000234 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000235 | 622 | PASS | 12.27 | 0.05244 | 107.9 | 1.126 | PASS |
| biomd0000000236 | 7 | PASS | 1.526 | 0.002927 | 31.39 | 0.009234 | PASS |
| biomd0000000237 | 26 | PASS | 1.864 | 0.002 | 34.8 | 0.009985 | PASS |
| biomd0000000238 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000239 | 59 | PASS | 4.335 | 0.007021 | 34.4 | 0.01453 | PASS |
| biomd0000000240 | 6 | PASS | 0.3502 | 0.002081 | 26.93 | 0.01304 | PASS |
| biomd0000000241 | 5 | PASS | 0.2839 | 0.005261 | 27.53 | 0.01248 | PASS |
| biomd0000000242 | 6 | PASS | 0.4198 | 0.001763 | 25.82 | 0.006782 | PASS |
| biomd0000000243 | 23 | PASS | 0.3598 | 0.00208 | 26.04 | 0.005673 | PASS |
| biomd0000000244 | 47 | PASS | 2.78 | 0.002497 | 36.02 | 0.02551 | PASS |
| biomd0000000245 | 11 | PASS | 0.7377 | 0.00357 | 35.96 | 0.01276 | PASS |
| biomd0000000246 | 29 | PASS | 2.134 | 0.01379 | 67.18 | 0.01862 | PASS |
| biomd0000000247 | 31 | PASS | 2.416 | 0.007424 | 42.35 | 0.01031 | PASS |
| biomd0000000248 | 9 | PASS | 1.75 | 0.002008 | 33.48 | 0.006545 | PASS |
| biomd0000000249 | 9 | PASS | 0.4001 | 0.003134 | 30.91 | 0.007545 | PASS |
| biomd0000000250 | 49 | PASS | 1.242 | 0.001621 | 34.12 | 0.008652 | PASS |
| biomd0000000251 | 10 | PASS | 0.4275 | 0.001953 | 25.99 | 0.006501 | PASS |
| biomd0000000252 | 4 | PASS | 0.273 | 0.005515 | 23.18 | 0.01214 | PASS |
| biomd0000000253 | 6 | PASS | 0.416 | 0.001481 | 30.93 | 0.003964 | PASS |
| biomd0000000254 | 4 | PASS | 0.2756 | 0.0007734 | 24.22 | 0.003121 | PASS |
| biomd0000000255 | 504 | PASS | 28.45 | 0.01698 | 93.74 | 0.0709 | PASS |
| biomd0000000256 | 27 | PASS | 1.945 | 0.003469 | 30.68 | 0.006893 | PASS |
| biomd0000000257 | 11 | PASS | 0.3665 | 0.003315 | 30.74 | 0.01109 | PASS |
| biomd0000000258 | 3 | PASS | 0.3289 | 0.002274 | 26 | 0.009781 | PASS |
| biomd0000000259 | 17 | PASS | 0.3526 | 0.001504 | 25.86 | 0.004796 | PASS |
| biomd0000000260 | 17 | PASS | 0.356 | 0.003514 | 26.16 | 0.01175 | PASS |
| biomd0000000261 | 17 | PASS | 0.3757 | 0.001455 | 25.52 | 0.004901 | PASS |
| biomd0000000262 | 11 | PASS | 1.476 | 0.00281 | 32.77 | 0.01117 | PASS |
| biomd0000000263 | 11 | PASS | 1.382 | 0.00148 | 32.17 | 0.005895 | PASS |
| biomd0000000264 | 14 | PASS | 1.442 | 0.001401 | 33.35 | 0.004485 | PASS |
| biomd0000000265 | 23 | PASS | 0.8695 | 0.02419 | 31.49 | 0.01524 | PASS |
| biomd0000000266 | 8 | PASS | 2.001 | 0.001998 | 33.59 | 0.01969 | PASS |
| biomd0000000267 | 4 | PASS | 0.2599 | 0.001908 | 25.6 | 0.008772 | PASS |
| biomd0000000268 | 44 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000269 | 18 | PASS | 0.4956 | 0.00153 | 30.89 | 0.00481 | PASS |
| biomd0000000270 | 33 | PASS | 0.4503 | 0.003044 | 32.11 | 0.008234 | PASS |
| biomd0000000271 | 6 | PASS | 0.2543 | 0.0009577 | 24.78 | 0.003887 | PASS |
| biomd0000000272 | 6 | PASS | 0.2602 | 0.001925 | 25.9 | 0.008983 | PASS |
| biomd0000000273 | 19 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000274 | 3 | PASS | 0.2483 | 0.001121 | 22.59 | 0.005052 | PASS |
| biomd0000000275 | 5 | PASS | 0.3352 | 0.001498 | 27.08 | 0.003965 | PASS |
| biomd0000000276 | 3 | PASS | 1.577 | 0.001801 | 27.4 | 0.006358 | PASS |
| biomd0000000277 | 3 | PASS | 1.649 | 0.001158 | 27.21 | 0.00377 | PASS |
| biomd0000000278 | 3 | PASS | 1.24 | 0.001172 | 28.82 | 0.003733 | PASS |
| biomd0000000279 | 3 | PASS | 1.374 | 0.001042 | 28.42 | 0.004375 | PASS |
| biomd0000000280 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000281 | 32 | PASS | 0.4908 | 0.002091 | 29.97 | 0.007965 | PASS |
| biomd0000000282 | 6 | PASS | 0.2662 | 0.001133 | 30.84 | 0.003784 | PASS |
| biomd0000000283 | 4 | PASS | 0.2781 | 0.001583 | 25.76 | 0.006547 | PASS |
| biomd0000000284 | 9 | PASS | 0.3823 | 0.001893 | 31.56 | 0.00643 | PASS |
| biomd0000000285 | 27 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000286 | 59 | PASS | 1.953 | 0.00256 | 34.12 | 0.008616 | PASS |
| biomd0000000287 | 23 | PASS | 0.4269 | 0.002383 | 32.94 | 0.01188 | PASS |
| biomd0000000288 | 19 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -10) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000289 | 5 | PASS | 0.3021 | 0.001029 | 31.41 | 0.003745 | PASS |
| biomd0000000290 | 5 | PASS | 0.3225 | 0.002527 | 30.87 | 0.00997 | PASS |
| biomd0000000291 | 10 | PASS | 0.4961 | 0.002198 | 33.22 | 0.007321 | PASS |
| biomd0000000292 | 6 | PASS | 0.2874 | 0.0009675 | 31.38 | 0.003307 | PASS |
| biomd0000000293 | 136 | PASS | 3.631 | 0.005448 | 46.29 | 0.02463 | PASS |
| biomd0000000294 | 11 | PASS | 0.5281 | 0.003143 | 31.88 | 0.00736 | PASS |
| biomd0000000295 | 5 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000296 | 7 | PASS | 0.524 | 0.002338 | 32.96 | 0.009159 | PASS |
| biomd0000000297 | 19 | PASS | 0.7156 | 0.02152 | 30.18 | 0.009895 | PASS |
| biomd0000000298 | 10 | PASS | 0.4151 | 0.001215 | 25.78 | 0.004317 | PASS |
| biomd0000000299 | 3 | PASS | 0.278 | 0.002578 | 25.89 | 0.01028 | PASS |
| biomd0000000300 | 16 | PASS | 0.7451 | 0.003247 | 31.97 | 0.01097 | PASS |
| biomd0000000301 | 8 | PASS | 1.411 | 0.002199 | 29.12 | 0.005907 | PASS |
| biomd0000000302 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000303 | 42 | PASS | 0.8303 | 0.001737 | 33.35 | 0.007047 | PASS |
| biomd0000000304 | 5 | PASS | 0.5213 | 0.001809 | 29.42 | 0.01033 | PASS |
| biomd0000000305 | 9 | PASS | 0.4456 | 0.00446 | 31.53 | 0.01031 | PASS |
| biomd0000000306 | 5 | PASS | 0.3232 | 0.002143 | 29.77 | 0.008092 | PASS |
| biomd0000000307 | 5 | PASS | 0.3751 | 0.002124 | 30.7 | 0.00862 | PASS |
| biomd0000000308 | 6 | PASS | 0.3 | 0.0008123 | 29.61 | 0.00313 | PASS |
| biomd0000000309 | 4 | PASS | 0.316 | 0.001251 | 29.44 | 0.003606 | PASS |
| biomd0000000310 | 4 | PASS | 0.3366 | 0.001925 | 30.6 | 0.006948 | PASS |
| biomd0000000311 | 4 | PASS | 0.3416 | 0.00212 | 30.76 | 0.007559 | PASS |
| biomd0000000312 | 3 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000313 | 16 | PASS | 0.359 | 0.00168 | 30.88 | 0.00455 | PASS |
| biomd0000000314 | 12 | PASS | 0.3317 | 0.001854 | 31.4 | 0.006155 | PASS |
| biomd0000000315 | 20 | PASS | 0.4927 | 0.002002 | 30.96 | 0.005521 | PASS |
| biomd0000000316 | 3 | PASS | 1.308 | 0.003052 | 27.01 | 0.00376 | PASS |
| biomd0000000317 | 4 | PASS | 1.237 | 0.007088 | 26.96 | 0.01111 | PASS |
| biomd0000000318 | 7 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000319 | 3 | PASS | 0.3252 | 0.001285 | 27.13 | 0.003712 | PASS |
| biomd0000000320 | 9 | PASS | 0.391 | 0.00154 | 26.01 | 0.004074 | PASS |
| biomd0000000321 | 3 | PASS | 0.3207 | 0.002883 | 26.46 | 0.00899 | PASS |
| biomd0000000322 | 4 | PASS | 0.3203 | 0.001589 | 26.38 | 0.006599 | PASS |
| biomd0000000323 | 3 | PASS | 0.3427 | 0.00131 | 24.48 | 0.00403 | PASS |
| biomd0000000324 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000325 | 6 | PASS | 0.306 | 0.0008234 | 30.99 | 0.003564 | PASS |
| biomd0000000326 | 71 | PASS | 2.352 | 0.002544 | 32.47 | 0.009521 | PASS |
| biomd0000000327 | 8 | REFERENCE_FAILED (amici: CalledProcessError: Command '['/vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.22.0/.pixi/envs/default/) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000328 | 18 | PASS | 0.5707 | 0.001483 | 26.52 | 0.004866 | PASS |
| biomd0000000329 | 3 | PASS | 0.3014 | 0.005714 | 25.55 | 0.01452 | PASS |
| biomd0000000330 | 5 | PASS | 0.3381 | 0.001236 | 23.88 | 0.004534 | PASS |
| biomd0000000331 | 7 | PASS | 0.4117 | 0.002622 | 25.04 | 0.007387 | PASS |
| biomd0000000332 | 78 | PASS | 1.476 | 0.004492 | 33.69 | 0.01523 | PASS |
| biomd0000000333 | 54 | PASS | 0.945 | 0.002541 | 26.87 | 0.008334 | PASS |
| biomd0000000334 | 74 | PASS | 1.392 | 0.003376 | 33.04 | 0.01024 | PASS |
| biomd0000000335 | 34 | PASS | 0.5056 | 0.001524 | 25.61 | 0.00681 | PASS |
| biomd0000000336 | 18 | PASS | 1.337 | 0.005527 | 24.98 | 0.008669 | PASS |
| biomd0000000337 | 3 | PASS | 0.2512 | 0.0007415 | 26.2 | 0.002938 | PASS |
| biomd0000000338 | 54 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000339 | 54 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000340 | 54 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000341 | 3 | PASS | 0.2666 | 0.001074 | 23.56 | 0.005127 | PASS |
| biomd0000000342 | 21 | PASS | 1.449 | 0.00221 | 29.62 | 0.005995 | PASS |
| biomd0000000343 | 26 | PASS | 0.3489 | 0.006118 | 26.95 | 0.01506 | PASS |
| biomd0000000344 | 54 | PASS | 1.474 | 0.003589 | 34.75 | 0.009277 | PASS |
| biomd0000000345 | 13 | PASS | 0.4524 | 0.00325 | 31.75 | 0.01055 | PASS |
| biomd0000000346 | 2 | PASS | 0.238 | 0.002674 | 22.7 | 0.009691 | PASS |
| biomd0000000347 | 26 | PASS | 0.5939 | 0.005055 | 31.76 | 0.01207 | PASS |
| biomd0000000348 | 7 | PASS | 1.271 | 0.002228 | 31.71 | 0.0171 | PASS |
| biomd0000000349 | 7 | PASS | 1.077 | 0.0009434 | 31.56 | 0.007182 | PASS |
| biomd0000000350 | 14 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000351 | 6 | PASS | 1.475 | 0.001303 | 26.3 | 0.004172 | PASS |
| biomd0000000352 | 6 | PASS | 1.268 | 0.001094 | 26.23 | 0.00529 | PASS |
| biomd0000000353 | 28 | REFERENCE_FAILED (amici: CalledProcessError: Command '['/vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.22.0/.pixi/envs/default/) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000354 | 6 | PASS | 0.4256 | 0.001348 | 30.38 | 0.005224 | PASS |
| biomd0000000355 | 9 | PASS | 0.4854 | 0.001505 | 30.52 | 0.006167 | PASS |
| biomd0000000356 | 32 | PASS | 2.498 | 0.00251 | 30.31 | 0.01001 | PASS |
| biomd0000000357 | 9 | PASS | 0.2754 | 0.001006 | 24.2 | 0.003797 | PASS |
| biomd0000000358 | 12 | PASS | 0.335 | 0.00303 | 30.14 | 0.006566 | PASS |
| biomd0000000359 | 9 | PASS | 0.3097 | 0.001478 | 25.79 | 0.004703 | PASS |
| biomd0000000360 | 9 | PASS | 0.2991 | 0.001456 | 24.82 | 0.006256 | PASS |
| biomd0000000361 | 8 | PASS | 0.3545 | 0.003476 | 25.67 | 0.01071 | PASS |
| biomd0000000362 | 34 | PASS | 0.5294 | 0.003125 | 27.31 | 0.0126 | PASS |
| biomd0000000363 | 4 | PASS | 0.2558 | 0.001745 | 25.7 | 0.008263 | PASS |
| biomd0000000364 | 14 | PASS | 0.3727 | 0.001171 | 29.75 | 0.004417 | PASS |
| biomd0000000365 | 30 | PASS | 0.5375 | 0.001977 | 26.5 | 0.005139 | PASS |
| biomd0000000366 | 12 | PASS | 0.3314 | 0.002931 | 30.71 | 0.01048 | PASS |
| biomd0000000367 | 3 | PASS | 0.2445 | 0.002005 | 23.32 | 0.008256 | PASS |
| biomd0000000368 | 8 | PASS | 0.2963 | 0.001841 | 24.54 | 0.01081 | PASS |
| biomd0000000369 | 7 | PASS | 0.3247 | 0.003326 | 24.69 | 0.01007 | PASS |
| biomd0000000370 | 32 | REFERENCE_FAILED (amici: CalledProcessError: Command '['/vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.22.0/.pixi/envs/default/) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000371 | 3 | PASS | 0.2982 | 0.0007285 | 27.77 | 0.003408 | PASS |
| biomd0000000372 | 6 | PASS | 1.42 | 0.001943 | 25.32 | 0.01055 | PASS |
| biomd0000000373 | 7 | DIFF: unattributed (no check decided) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000374 | 5 | DIFF: both wrong (tight tolerance) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000375 | 5 | DIFF: both wrong (tight tolerance) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000376 | 11 | DIFF: unattributed (no check decided) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000377 | 4 | PASS | 0.3609 | 0.02688 | 27.78 | 0.03779 | PASS |
| biomd0000000378 | 6 | PASS | 0.5913 | 0.02237 | 29.13 | 0.03799 | PASS |
| biomd0000000379 | 12 | PASS | 2.323 | 0.001637 | 28.2 | 0.006315 | PASS |
| biomd0000000380 | 16 | PASS | 1.546 | 0.002576 | 31.75 | 0.01253 | PASS |
| biomd0000000381 | 5 | PASS | 0.3188 | 0.003697 | 24.71 | 0.01181 | PASS |
| biomd0000000382 | 6 | PASS | 1.457 | 0.0007811 | 25.13 | 0.003746 | PASS |
| biomd0000000383 | 6 | PASS | 1.562 | 0.001298 | 30.34 | 0.003903 | PASS |
| biomd0000000384 | 6 | PASS | 1.509 | 0.002737 | 30.55 | 0.008708 | PASS |
| biomd0000000385 | 6 | PASS | 1.796 | 0.002765 | 222.2 | 0.004095 | PASS |
| biomd0000000386 | 6 | PASS | 1.561 | 0.002012 | 36.54 | 0.005471 | PASS |
| biomd0000000387 | 7 | PASS | 2.277 | 0.002365 | 30.6 | 0.006548 | PASS |
| biomd0000000388 | 8 | PASS | 0.3609 | 0.003503 | 30.72 | 0.01057 | PASS |
| biomd0000000389 | 22 | PASS | 0.4224 | 0.001625 | 31.42 | 0.004911 | PASS |
| biomd0000000390 | 11 | PASS | 0.5205 | 0.001437 | 30.43 | 0.003882 | PASS |
| biomd0000000391 | 22 | PASS | 1.953 | 0.007595 | 33.15 | 0.01026 | PASS |
| biomd0000000392 | 53 | PASS | 3.343 | 0.007732 | 37.48 | 0.01097 | PASS |
| biomd0000000393 | 58 | PASS | 6.028 | 0.01126 | 38.62 | 0.01305 | PASS |
| biomd0000000394 | 23 | PASS | 0.5439 | 0.001731 | 33.08 | 0.005681 | PASS |
| biomd0000000395 | 23 | PASS | 0.5213 | 0.001677 | 32.12 | 0.005274 | PASS |
| biomd0000000396 | 36 | PASS | 0.8179 | 0.002617 | 35.71 | 0.01655 | PASS |
| biomd0000000397 | 50 | PASS | 0.7058 | 0.003531 | 35.24 | 0.01156 | PASS |
| biomd0000000398 | 27 | PASS | 0.5853 | 0.001869 | 32.72 | 0.006198 | PASS |
| biomd0000000399 | 100 | PASS | 3.234 | 0.02046 | 35.17 | 0.03482 | PASS |
| biomd0000000400 | 13 | PASS | 1.491 | 0.002414 | 28.73 | 0.01142 | PASS |
| biomd0000000401 | 3 | PASS | 1.378 | 0.003755 | 28.76 | 0.01136 | PASS |
| biomd0000000402 | 4 | PASS | 1.731 | 0.00257 | 29.79 | 0.007964 | PASS |
| biomd0000000403 | 4 | PASS | 1.862 | 0.001754 | 30.81 | 0.004871 | PASS |
| biomd0000000404 | 29 | PASS | 0.7667 | 0.00308 | 35 | 0.005852 | PASS |
| biomd0000000405 | 6 | PASS | 0.2768 | 0.002047 | 28.78 | 0.005219 | PASS |
| biomd0000000406 | 49 | PASS | 2.257 | 0.003081 | 36.37 | 0.01093 | PASS |
| biomd0000000407 | 47 | PASS | 0.7854 | 0.001696 | 27.68 | 0.009591 | PASS |
| biomd0000000408 | 10 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000409 | 24 | PASS | 0.6355 | 0.005221 | 30.73 | 0.01152 | PASS |
| biomd0000000410 | 53 | PASS | 1.184 | 0.002417 | 28.97 | 0.0125 | PASS |
| biomd0000000411 | 10 | PASS | 1.661 | 0.003502 | 30.23 | 0.007639 | PASS |
| biomd0000000412 | 79 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000413 | 5 | PASS | 0.261 | 0.001816 | 24.79 | 0.007819 | PASS |
| biomd0000000414 | 1 | PASS | 0.2484 | 0.001255 | 25.38 | 0.005846 | PASS |
| biomd0000000415 | 10 | PASS | 0.3275 | 0.0008949 | 25.82 | 0.003644 | PASS |
| biomd0000000416 | 32 | PASS | 0.794 | 0.009645 | 27.87 | 0.01132 | PASS |
| biomd0000000417 | 1 | PASS | 0.2535 | 0.001806 | 25.53 | 0.007929 | PASS |
| biomd0000000418 | 1 | PASS | 0.5423 | 0.001807 | 27.62 | 0.008263 | PASS |
| biomd0000000419 | 3 | PASS | 1.438 | 0.0007572 | 27.94 | 0.00341 | PASS |
| biomd0000000420 | 2 | PASS | 0.6552 | 0.001175 | 27.16 | 0.005827 | PASS |
| biomd0000000421 | 2 | PASS | 0.73 | 0.001108 | 27.15 | 0.005646 | PASS |
| biomd0000000422 | 37 | PASS | 0.5505 | 0.002544 | 34.11 | 0.007627 | PASS |
| biomd0000000423 | 9 | PASS | 0.3396 | 0.003864 | 26.53 | 0.01138 | PASS |
| biomd0000000424 | 55 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000425 | 1 | PASS | 0.3659 | 0.001226 | 25.58 | 0.005078 | PASS |
| biomd0000000426 | 34 | PASS | 1.885 | 0.004575 | 39.63 | 0.01164 | PASS |
| biomd0000000427 | 21 | PASS | 0.7143 | 0.003116 | 32.31 | 0.007948 | PASS |
| biomd0000000428 | 31 | PASS | 1.178 | 0.005333 | 35.6 | 0.01008 | PASS |
| biomd0000000429 | 15 | PASS | 2.34 | 0.003259 | 148.7 | 0.006688 | PASS |
| biomd0000000430 | 27 | PASS | 0.4671 | 0.001566 | 26.18 | 0.005308 | PASS |
| biomd0000000431 | 27 | PASS | 0.4767 | 0.003309 | 26.1 | 0.01188 | PASS |
| biomd0000000432 | 11 | PASS | 0.7128 | 0.00114 | 31.36 | 0.004317 | PASS |
| biomd0000000433 | 11 | PASS | 0.6993 | 0.001619 | 31.14 | 0.006554 | PASS |
| biomd0000000434 | 34 | PASS | 0.5918 | 0.001981 | 32.72 | 0.007577 | PASS |
| biomd0000000435 | 4 | PASS | 0.4379 | 0.001825 | 25.17 | 0.007994 | PASS |
| biomd0000000436 | 13 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000437 | 61 | REFERENCE_FAILED (amici: SBMLException: AMICI does not support SBML elements or measurement channels with ID `time`. This can be fixed by renamin) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000438 | 10 | PASS | 0.362 | 0.002529 | 26.18 | 0.008126 | PASS |
| biomd0000000439 | 20 | PASS | 0.344 | 0.003763 | 28.31 | 0.006553 | PASS |
| biomd0000000440 | 11 | PASS | 0.4931 | 0.00252 | 32.34 | 0.01015 | PASS |
| biomd0000000441 | 11 | PASS | 0.4963 | 0.001479 | 30.98 | 0.006383 | PASS |
| biomd0000000442 | 13 | PASS | 0.5273 | 0.001066 | 31.22 | 0.004137 | PASS |
| biomd0000000443 | 19 | PASS | 0.6256 | 0.001606 | 32.17 | 0.006019 | PASS |
| biomd0000000444 | 18 | PASS | 0.6076 | 0.001522 | 31.9 | 0.005518 | PASS |
| biomd0000000445 | 32 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000446 | 27 | PASS | 1.9 | 0.009702 | 30.63 | 0.009374 | PASS |
| biomd0000000447 | 13 | PASS | 0.4215 | 0.001034 | 26.14 | 0.004459 | PASS |
| biomd0000000448 | 27 | PASS | 0.4767 | 0.002993 | 27.32 | 0.009183 | PASS |
| biomd0000000449 | 27 | PASS | 0.4946 | 0.005223 | 26.74 | 0.01194 | PASS |
| biomd0000000450 | 53 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000451 | 94 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -4) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000452 | 109 | PASS | 1.622 | 0.004207 | 32.99 | 0.01217 | PASS |
| biomd0000000453 | 109 | PASS | 1.717 | 0.004021 | 32.69 | 0.01199 | PASS |
| biomd0000000454 | 8 | PASS | 0.3706 | 0.001721 | 31.51 | 0.008145 | PASS |
| biomd0000000455 | 9 | PASS | 0.356 | 0.0009778 | 30.17 | 0.004912 | PASS |
| biomd0000000456 | 11 | PASS | 0.4058 | 0.001735 | 32.13 | 0.008421 | PASS |
| biomd0000000457 | 166 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000458 | 7 | PASS | 0.3291 | 0.002905 | 30.26 | 0.01017 | PASS |
| biomd0000000459 | 4 | PASS | 0.2703 | 0.002327 | 30.54 | 0.008974 | PASS |
| biomd0000000460 | 4 | PASS | 0.2569 | 0.001547 | 30.99 | 0.005726 | PASS |
| biomd0000000461 | 4 | PASS | 0.2754 | 0.001193 | 30 | 0.00377 | PASS |
| biomd0000000462 | 6 | PASS | 0.2745 | 0.00176 | 29.87 | 0.008985 | PASS |
| biomd0000000463 | 39 | PASS | 0.8137 | 0.009524 | 28.3 | 0.01636 | PASS |
| biomd0000000464 | 14 | PASS | 0.4653 | 0.003237 | 31.9 | 0.01296 | PASS |
| biomd0000000465 | 16 | PASS | 0.3694 | 0.003178 | 31.67 | 0.01197 | PASS |
| biomd0000000466 | 34 | PASS | 0.5148 | 0.005812 | 31.13 | 0.008218 | PASS |
| biomd0000000467 | 20 | PASS | 0.49 | 0.001852 | 32.02 | 0.006874 | PASS |
| biomd0000000468 | 79 | PASS | 0.9678 | 0.02398 | 30.49 | 0.03398 | PASS |
| biomd0000000469 | 786 | PASS | 92.16 | 0.01993 | 319.3 | 0.1551 | PASS |
| biomd0000000470 | 786 | PASS | 38.37 | 0.01387 | 391.2 | 0.124 | PASS |
| biomd0000000471 | 657 | PASS | 62.96 | 0.01327 | 179.1 | 2.096 | PASS |
| biomd0000000472 | 657 | PASS | 28.17 | 0.01195 | 246.7 | 2.079 | PASS |
| biomd0000000473 | 713 | PASS | 29.62 | 0.01424 | 263.6 | 2.45 | PASS |
| biomd0000000474 | 133 | DIFF: amici wrong (third engine roadrunner) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000475 | 23 | PASS | 0.3935 | 0.002776 | 25.67 | 0.006013 | PASS |
| biomd0000000476 | 16 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000477 | 43 | PASS | 0.6992 | 0.002735 | 27.68 | 0.005579 | PASS |
| biomd0000000478 | 33 | PASS | 0.4651 | 0.005311 | 32.72 | 0.01314 | PASS |
| biomd0000000479 | 28 | PASS | 0.4904 | 0.005371 | 27.97 | 0.008109 | PASS |
| biomd0000000480 | 41 | PASS | 2.059 | 0.01433 | 38.69 | 0.02512 | PASS |
| biomd0000000481 | 42 | PASS | 1.878 | 0.003178 | 35.8 | 0.01163 | PASS |
| biomd0000000482 | 23 | PASS | 0.5518 | 0.0024 | 26.21 | 0.008978 | PASS |
| biomd0000000483 | 8 | PASS | 0.2885 | 0.00155 | 25.19 | 0.008248 | PASS |
| biomd0000000484 | 2 | PASS | 0.2596 | 0.000709 | 24.8 | 0.00312 | PASS |
| biomd0000000485 | 2 | PASS | 0.2808 | 0.001026 | 24.94 | 0.003681 | PASS |
| biomd0000000486 | 2 | PASS | 0.2418 | 0.001407 | 26.37 | 0.007043 | PASS |
| biomd0000000487 | 6 | PASS | 0.2445 | 0.0009336 | 25.39 | 0.004821 | PASS |
| biomd0000000488 | 69 | PASS | 1.123 | 0.002332 | 36.3 | 0.00993 | PASS |
| biomd0000000489 | 53 | PASS | 0.8375 | 0.001338 | 33.2 | 0.00731 | PASS |
| biomd0000000490 | 33 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000491 | 57 | PASS | 0.9446 | 0.001987 | 27.32 | 0.007727 | PASS |
| biomd0000000492 | 52 | PASS | 0.925 | 0.001879 | 28.37 | 0.007947 | PASS |
| biomd0000000493 | 3 | REFERENCE_FAILED (amici: SBMLException: Events with execution delays are currently not supported in AMICI.) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000494 | 80 | PASS | 1.418 | 0.004041 | 37.09 | 0.02117 | PASS |
| biomd0000000495 | 11 | PASS | 0.4268 | 0.001005 | 31.93 | 0.005132 | PASS |
| biomd0000000496 | 295 | PASS | 32.21 | 0.02783 | 165.7 | 0.1724 | PASS |
| biomd0000000497 | 295 | PASS | 32.44 | 0.04336 | 169.2 | 0.4677 | PASS |
| biomd0000000499 | 26 | PASS | 0.5846 | 0.00242 | 32.61 | 0.006916 | PASS |
| biomd0000000502 | 21 | PASS | 1.902 | 0.001885 | 34.11 | 0.005752 | PASS |
| biomd0000000503 | 76 | PASS | 2.021 | 0.006572 | 38.72 | 0.03212 | PASS |
| biomd0000000504 | 75 | PASS | 1.012 | 0.001557 | 33.46 | 0.008994 | PASS |
| biomd0000000505 | 54 | PASS | 19.34 | 0.01759 | 63.97 | 0.02966 | PASS |
| biomd0000000506 | 54 | PASS | 19.4 | 0.01695 | 63.79 | 0.06847 | PASS |
| biomd0000000507 | 3 | PASS | 0.3028 | 0.001134 | 29.56 | 0.003841 | PASS |
| biomd0000000508 | 16 | PASS | 1.954 | 0.002749 | 29.41 | 0.005699 | PASS |
| biomd0000000509 | 16 | PASS | 1.815 | 0.005008 | 28.18 | 0.01098 | PASS |
| biomd0000000510 | 47 | PASS | 1.659 | 0.007847 | 36.41 | 0.01496 | PASS |
| biomd0000000511 | 46 | PASS | 1.868 | 0.008359 | 35.92 | 0.01476 | PASS |
| biomd0000000512 | 39 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000513 | 31 | PASS | 1.289 | 0.009215 | 34.49 | 0.01621 | PASS |
| biomd0000000514 | 46 | PASS | 1.946 | 0.008435 | 39.28 | 0.01489 | PASS |
| biomd0000000515 | 51 | PASS | 2.218 | 0.008225 | 36.5 | 0.01585 | PASS |
| biomd0000000516 | 50 | PASS | 1.969 | 0.008415 | 36.7 | 0.0223 | PASS |
| biomd0000000517 | 4 | PASS | 0.4133 | 0.00211 | 27.06 | 0.009025 | PASS |
| biomd0000000518 | 4 | PASS | 0.3611 | 0.001 | 26.98 | 0.006155 | PASS |
| biomd0000000519 | 3 | PASS | 0.2818 | 0.001467 | 26.91 | 0.007796 | PASS |
| biomd0000000520 | 3 | PASS | 0.2889 | 0.001613 | 25.92 | 0.007856 | PASS |
| biomd0000000521 | 4 | PASS | 0.2632 | 0.001997 | 26.87 | 0.008417 | PASS |
| biomd0000000522 | 16 | PASS | 0.492 | 0.001794 | 29.91 | 0.008158 | PASS |
| biomd0000000523 | 18 | PASS | 0.43 | 0.002645 | 30.76 | 0.01079 | PASS |
| biomd0000000524 | 18 | PASS | 0.4121 | 0.002462 | 31.72 | 0.01088 | PASS |
| biomd0000000525 | 18 | PASS | 0.4522 | 0.002671 | 30.78 | 0.01125 | PASS |
| biomd0000000526 | 18 | PASS | 0.4514 | 0.001507 | 31.84 | 0.006963 | PASS |
| biomd0000000527 | 1 | PASS | 1.33 | 0.002354 | 24.37 | 0.009099 | PASS |
| biomd0000000528 | 13 | PASS | 1.467 | 0.001365 | 30.77 | 0.005095 | PASS |
| biomd0000000529 | 13 | PASS | 1.432 | 0.002587 | 30.4 | 0.009961 | PASS |
| biomd0000000530 | 10 | PASS | 0.3205 | 0.001156 | 31.36 | 0.004318 | PASS |
| biomd0000000533 | 11 | PASS | 0.3256 | 0.001521 | 25.41 | 0.003979 | PASS |
| biomd0000000534 | 41 | PASS | 1.076 | 0.004672 | 32.36 | 0.006814 | PASS |
| biomd0000000535 | 42 | PASS | 1.122 | 0.008425 | 33.95 | 0.01123 | PASS |
| biomd0000000536 | 39 | PASS | 1.056 | 0.003315 | 33.4 | 0.00767 | PASS |
| biomd0000000537 | 44 | PASS | 1.118 | 0.007666 | 31.99 | 0.01455 | PASS |
| biomd0000000538 | 3 | PASS | 0.2713 | 0.002301 | 24.52 | 0.008455 | PASS |
| biomd0000000539 | 6 | PASS | 0.3014 | 0.01119 | 24.21 | 0.01884 | PASS |
| biomd0000000540 | 22 | PASS | 0.4175 | 0.002683 | 32.77 | 0.004965 | PASS |
| biomd0000000541 | 37 | PASS | 0.6752 | 0.004309 | 36.21 | 0.008762 | PASS |
| biomd0000000542 | 45 | PASS | 1.232 | 0.008014 | 29.67 | 0.01863 | PASS |
| biomd0000000543 | 111 | PASS | 1.728 | 0.003407 | 36.52 | 0.01277 | PASS |
| biomd0000000544 | 108 | PASS | 1.724 | 0.00334 | 36.3 | 0.0121 | PASS |
| biomd0000000545 | 14 | PASS | 0.3798 | 0.003412 | 32.13 | 0.006662 | PASS |
| biomd0000000546 | 3 | PASS | 0.2742 | 0.003129 | 24.17 | 0.004171 | PASS |
| biomd0000000547 | 12 | REFERENCE_FAILED (amici: CalledProcessError: Command '['/vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.22.0/.pixi/envs/default/) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000548 | 3 | PASS | 0.2632 | 0.003257 | 24.34 | 0.0075 | PASS |
| biomd0000000549 | 2 | PASS | 0.2871 | 0.001426 | 25.39 | 0.005855 | PASS |
| biomd0000000550 | 2 | PASS | 0.2772 | 0.001546 | 24.52 | 0.007319 | PASS |
| biomd0000000551 | 2 | PASS | 1.277 | 0.001337 | 26.39 | 0.004261 | PASS |
| biomd0000000552 | 3 | PASS | 0.2512 | 0.002591 | 24.08 | 0.008466 | PASS |
| biomd0000000553 | 3 | PASS | 0.2617 | 0.00259 | 24.69 | 0.00846 | PASS |
| biomd0000000554 | 51 | PASS | 4.13 | 0.01199 | 39.3 | 0.01517 | PASS |
| biomd0000000556 | 6 | PASS | 0.4493 | 0.002683 | 28.29 | 0.002077 | PASS |
| biomd0000000557 | 25 | PASS | 1.576 | 0.002871 | 28.64 | 0.005888 | PASS |
| biomd0000000558 | 2 | PASS | 1.104 | 0.001704 | 27.9 | 0.005831 | PASS |
| biomd0000000559 | 90 | PASS | 1.349 | 0.004384 | 30.9 | 0.01397 | PASS |
| biomd0000000560 | 65 | PASS | 0.966 | 0.002104 | 32.97 | 0.008921 | PASS |
| biomd0000000563 | 10 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000564 | 19 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000565 | 26 | PASS | 1.307 | 0.005627 | 28.86 | 0.01189 | PASS |
| biomd0000000566 | 2 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000567 | 2 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000568 | 39 | PASS | 3.161 | 0.01717 | 31.12 | 0.01802 | PASS |
| biomd0000000569 | 21 | PASS | 0.7426 | 0.001644 | 28.58 | 0.006147 | PASS |
| biomd0000000570 | 20 | DIFF: unattributed (checks disagree: third engine roadrunner -> bngsim; third engine copasi -> amici) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000571 | 76 | PASS | 1.318 | 0.01643 | 34.23 | 0.01797 | PASS |
| biomd0000000572 | 26 | PASS | 1.527 | 0.01718 | 30.2 | 0.02326 | PASS |
| biomd0000000573 | 2 | PASS | 0.2852 | 0.004153 | 24.28 | 0.005805 | PASS |
| biomd0000000575 | 76 | PASS | 1.807 | 0.003626 | 32.39 | 0.01318 | PASS |
| biomd0000000576 | 42 | PASS | 0.7796 | 0.003128 | 31.29 | 0.008188 | PASS |
| biomd0000000577 | 32 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000578 | 76 | PASS | 2.273 | 0.002153 | 33.71 | 0.009682 | PASS |
| biomd0000000579 | 240 | PASS | 2.475 | 0.02024 | 47.02 | 0.09704 | PASS |
| biomd0000000580 | 39 | PASS | 1.455 | 0.005376 | 28.72 | 0.008632 | PASS |
| biomd0000000581 | 28 | PASS | 0.4501 | 0.003616 | 32.56 | 0.01081 | PASS |
| biomd0000000582 | 40 | PASS | 1.734 | 0.007339 | 29.8 | 0.01221 | PASS |
| biomd0000000583 | 23 | PASS | 0.6121 | 0.004018 | 32.81 | 0.006663 | PASS |
| biomd0000000584 | 35 | PASS | 0.3956 | 0.00456 | 30.57 | 0.01053 | PASS |
| biomd0000000585 | 23 | PASS | 0.3758 | 0.004397 | 26.06 | 0.01126 | PASS |
| biomd0000000586 | 10 | PASS | 1.715 | 0.001294 | 32.29 | 0.004986 | PASS |
| biomd0000000587 | 10 | PASS | 1.466 | 0.001275 | 31.06 | 0.007273 | PASS |
| biomd0000000588 | 76 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000589 | 13 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000590 | 9 | PASS | 0.4634 | 0.003352 | 26.1 | 0.00889 | PASS |
| biomd0000000591 | 13 | PASS | 0.4039 | 0.001747 | 25.42 | 0.004528 | PASS |
| biomd0000000594 | 33 | PASS | 1.491 | 0.00232 | 30.23 | 0.004992 | PASS |
| biomd0000000595 | 218 | PASS | 18.87 | 0.03738 | 102.7 | 0.08526 | PASS |
| biomd0000000596 | 15 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000597 | 28 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000598 | 28 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000599 | 30 | PASS | 0.6609 | 0.002412 | 26.21 | 0.002955 | PASS |
| biomd0000000600 | 18 | PASS | 0.4576 | 0.001677 | 30.47 | 0.007179 | PASS |
| biomd0000000602 | 56 | PASS | 1.675 | 0.001321 | 33.57 | 0.01227 | PASS |
| biomd0000000603 | 29 | PASS | 3.701 | 0.01686 | 30.52 | 0.02045 | PASS |
| biomd0000000604 | 29 | PASS | 3.531 | 0.0131 | 30.56 | 0.01985 | PASS |
| biomd0000000605 | 29 | PASS | 3.662 | 0.01499 | 31.16 | 0.01967 | PASS |
| biomd0000000606 | 29 | PASS | 3.51 | 0.01052 | 30.93 | 0.01604 | PASS |
| biomd0000000607 | 29 | PASS | 3.726 | 0.01888 | 32 | 0.0298 | PASS |
| biomd0000000608 | 52 | PASS | 3.586 | 0.002383 | 38.92 | 0.00841 | PASS |
| biomd0000000609 | 5 | PASS | 0.262 | 0.001928 | 25 | 0.004547 | PASS |
| biomd0000000610 | 29 | PASS | 3.833 | 0.002713 | 31.23 | 0.008299 | PASS |
| biomd0000000611 | 66 | PASS | 0.875 | 0.002864 | 33.4 | 0.007522 | PASS |
| biomd0000000612 | 37 | PASS | 0.7355 | 0.002308 | 32.94 | 0.009615 | PASS |
| biomd0000000613 | 31 | PASS | 4.012 | 0.008283 | 51 | 0.0315 | PASS |
| biomd0000000614 | 1 | PASS | 0.2434 | 0.001299 | 24.6 | 0.006684 | PASS |
| biomd0000000615 | 4 | PASS | 1.397 | 0.001216 | 23.79 | 0.006347 | PASS |
| biomd0000000616 | 4 | PASS | 1.226 | 0.001129 | 25.43 | 0.003987 | PASS |
| biomd0000000617 | 1 | PASS | 0.3774 | 0.0006485 | 24.38 | 0.005339 | PASS |
| biomd0000000618 | 52 | PASS | 1.367 | 0.008874 | 32.8 | 0.01833 | PASS |
| biomd0000000620 | 35 | PASS | 1.959 | 0.01678 | 36.07 | 0.03089 | PASS |
| biomd0000000621 | 35 | PASS | 2.05 | 0.0162 | 35.67 | 0.02763 | PASS |
| biomd0000000622 | 11 | PASS | 0.3811 | 0.004071 | 24.53 | 0.01234 | PASS |
| biomd0000000623 | 31 | PASS | 0.6269 | 0.004886 | 25.94 | 0.009821 | PASS |
| biomd0000000624 | 7 | PASS | 0.2945 | 0.001994 | 29.9 | 0.008985 | PASS |
| biomd0000000625 | 19 | PASS | 0.5395 | 0.001565 | 31.94 | 0.005582 | PASS |
| biomd0000000626 | 6 | PASS | 0.3484 | 0.002542 | 25.53 | 0.01044 | PASS |
| biomd0000000627 | 65 | PASS | 3.685 | 0.008009 | 36.54 | 0.02111 | PASS |
| biomd0000000628 | 135 | PASS | 8.796 | 0.05657 | 77.13 | 0.04279 | PASS |
| biomd0000000629 | 5 | PASS | 0.2321 | 0.0007513 | 25.81 | 0.003412 | PASS |
| biomd0000000630 | 6 | PASS | 0.3628 | 0.001937 | 32.17 | 0.009177 | PASS |
| biomd0000000631 | 12 | PASS | 0.4827 | 0.003206 | 25.12 | 0.01073 | PASS |
| biomd0000000632 | 9 | PASS | 0.4704 | 0.001881 | 29.58 | 0.006042 | PASS |
| biomd0000000634 | 69 | PASS | 1.198 | 0.002354 | 34.8 | 0.008819 | PASS |
| biomd0000000635 | 80 | PASS | 1.59 | 0.001994 | 35.13 | 0.009949 | PASS |
| biomd0000000636 | 78 | PASS | 2.702 | 0.002199 | 36.8 | 0.009315 | PASS |
| biomd0000000639 | 17 | PASS | 0.3477 | 0.002276 | 31.55 | 0.01019 | PASS |
| biomd0000000640 | 45 | PASS | 1.566 | 0.003268 | 29.87 | 0.005847 | PASS |
| biomd0000000641 | 12 | PASS | 0.3183 | 0.002423 | 31.2 | 0.008373 | PASS |
| biomd0000000642 | 4 | PASS | 0.3176 | 0.002201 | 31.57 | 0.01173 | PASS |
| biomd0000000644 | 6 | PASS | 0.4242 | 0.004166 | 29.12 | 0.01027 | PASS |
| biomd0000000646 | 18 | PASS | 0.5052 | 0.002735 | 25.9 | 0.005343 | PASS |
| biomd0000000647 | 11 | PASS | 0.3043 | 0.002556 | 24.9 | 0.003534 | PASS |
| biomd0000000648 | 54 | PASS | 1.27 | 0.007143 | 27.73 | 0.00796 | PASS |
| biomd0000000650 | 3 | PASS | 0.312 | 0.002174 | 24.82 | 0.005182 | PASS |
| biomd0000000651 | 29 | PASS | 0.4574 | 0.007509 | 26.22 | 0.01484 | PASS |
| biomd0000000652 | 54 | PASS | 1.25 | 0.0023 | 32.56 | 0.008439 | PASS |
| biomd0000000653 | 54 | PASS | 1.208 | 0.002362 | 32.31 | 0.008092 | PASS |
| biomd0000000654 | 54 | PASS | 1.254 | 0.002319 | 31.17 | 0.00756 | PASS |
| biomd0000000655 | 54 | PASS | 1.239 | 0.002273 | 32.51 | 0.008222 | PASS |
| biomd0000000656 | 54 | PASS | 1.224 | 0.002255 | 32.73 | 0.008619 | PASS |
| biomd0000000657 | 3 | PASS | 0.4136 | 0.01433 | 25.47 | 0.02081 | PASS |
| biomd0000000658 | 16 | PASS | 1.569 | 0.003747 | 29.19 | 0.01345 | PASS |
| biomd0000000659 | 7 | PASS | 0.4554 | 0.006103 | 29.12 | 0.009253 | PASS |
| biomd0000000660 | 20 | PASS | 1.571 | 0.009387 | 27.14 | 0.01158 | PASS |
| biomd0000000661 | 7 | PASS | 0.4182 | 0.004329 | 25.27 | 0.006002 | PASS |
| biomd0000000662 | 5 | PASS | 1.318 | 0.001163 | 24.59 | 0.002381 | PASS |
| biomd0000000663 | 3 | PASS | 0.2758 | 0.0022 | 25.62 | 0.003749 | PASS |
| biomd0000000664 | 8 | PASS | 1.287 | 0.00386 | 27.33 | 0.004556 | PASS |
| biomd0000000665 | 8 | PASS | 1.534 | 0.003359 | 29.58 | 0.004434 | PASS |
| biomd0000000666 | 48 | PASS | 0.9171 | 0.01368 | 26.81 | 0.02528 | PASS |
| biomd0000000667 | 103 | PASS | 1.903 | 0.02795 | 31.13 | 0.03339 | PASS |
| biomd0000000668 | 14 | PASS | 0.3572 | 0.002856 | 27.93 | 0.009101 | PASS |
| biomd0000000669 | 7 | PASS | 1.974 | 0.001907 | 31.77 | 0.004281 | PASS |
| biomd0000000670 | 3 | PASS | 0.3137 | 0.002495 | 24.09 | 0.00546 | PASS |
| biomd0000000671 | 7 | PASS | 1.395 | 0.001545 | 23.58 | 0.006433 | PASS |
| biomd0000000672 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000674 | 53 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000675 | 21 | PASS | 2.567 | 0.01626 | 34.13 | 0.00816 | PASS |
| biomd0000000676 | 15 | PASS | 0.3897 | 0.003109 | 25.15 | 0.003453 | PASS |
| biomd0000000677 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000678 | 4 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000679 | 4 | PASS | 0.3129 | 0.002429 | 27.87 | 0.00362 | PASS |
| biomd0000000680 | 4 | PASS | 0.2725 | 0.002414 | 27.52 | 0.003473 | PASS |
| biomd0000000681 | 4 | PASS | 0.3108 | 0.001961 | 28.54 | 0.003655 | PASS |
| biomd0000000682 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000683 | 4 | PASS | 1.418 | 0.002242 | 26.89 | 0.004189 | PASS |
| biomd0000000684 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000685 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000686 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000687 | 15 | PASS | 1.563 | 0.005305 | 25.14 | 0.01218 | PASS |
| biomd0000000688 | 16 | PASS | 1.525 | 0.003302 | 25.59 | 0.008297 | PASS |
| biomd0000000689 | 17 | PASS | 0.3328 | 0.001466 | 24.38 | 0.00476 | PASS |
| biomd0000000690 | 17 | PASS | 0.4072 | 0.003842 | 24.68 | 0.01158 | PASS |
| biomd0000000691 | 19 | PASS | 0.4468 | 0.2324 | 26.38 | 0.2391 | PASS |
| biomd0000000692 | 8 | PASS | 0.3428 | 0.002629 | 25.53 | 0.006705 | PASS |
| biomd0000000693 | 27 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000695 | 12 | REFERENCE_FAILED (amici: AttributeError: 'And' object has no attribute 'evalf') |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000696 | 9 | PASS | 1.543 | 0.0129 | 26.73 | 0.006201 | PASS |
| biomd0000000697 | 16 | PASS | 1.63 | 0.01033 | 28.21 | 0.01336 | PASS |
| biomd0000000698 | 7 | PASS | 1.503 | 0.002327 | 28.09 | 0.005764 | PASS |
| biomd0000000699 | 36 | PASS | 0.9489 | 0.007083 | 30.99 | 0.004497 | PASS |
| biomd0000000700 | 30 | PASS | 1.728 | 0.01052 | 26.56 | 0.007489 | PASS |
| biomd0000000701 | 36 | PASS | 1.026 | 0.0039 | 30.55 | 0.002815 | PASS |
| biomd0000000702 | 36 | PASS | 0.9645 | 0.006296 | 32.09 | 0.006205 | PASS |
| biomd0000000703 | 11 | PASS | 0.9656 | 0.003263 | 28.68 | 0.008558 | PASS |
| biomd0000000704 | 17 | PASS | 0.4513 | 0.00381 | 26.24 | 0.00699 | PASS |
| biomd0000000705 | 43 | PASS | 0.9365 | 0.003803 | 27.98 | 0.006782 | PASS |
| biomd0000000706 | 57 | PASS | 1.557 | 0.005158 | 31.69 | 0.005866 | PASS |
| biomd0000000707 | 5 | PASS | 0.2879 | 0.003834 | 24.1 | 0.006033 | PASS |
| biomd0000000708 | 5 | PASS | 0.2881 | 0.002086 | 25.51 | 0.00912 | PASS |
| biomd0000000709 | 5 | PASS | 0.2989 | 0.001202 | 25.01 | 0.003878 | PASS |
| biomd0000000710 | 7 | PASS | 0.3516 | 0.002412 | 26.75 | 0.002973 | PASS |
| biomd0000000711 | 11 | PASS | 0.4745 | 0.009351 | 28.8 | 0.01065 | PASS |
| biomd0000000712 | 4 | PASS | 1.342 | 0.003711 | 25.89 | 0.004898 | PASS |
| biomd0000000713 | 3 | PASS | 0.3093 | 0.001065 | 25.81 | 0.001367 | PASS |
| biomd0000000714 | 4 | PASS | 0.409 | 0.002916 | 26.51 | 0.004288 | PASS |
| biomd0000000715 | 5 | PASS | 0.3189 | 0.002674 | 25.11 | 0.002906 | PASS |
| biomd0000000716 | 4 | PASS | 0.3456 | 0.002037 | 26.75 | 0.005372 | PASS |
| biomd0000000717 | 4 | PASS | 0.3687 | 0.0008755 | 26.01 | 0.003518 | PASS |
| biomd0000000718 | 16 | PASS | 0.6512 | 0.005449 | 28.93 | 0.01253 | PASS |
| biomd0000000719 | 7 | PASS | 0.3205 | 0.003409 | 24.88 | 0.00803 | PASS |
| biomd0000000720 | 9 | PASS | 0.436 | 0.007697 | 24.86 | 0.008814 | PASS |
| biomd0000000721 | 5 | PASS | 0.3796 | 0.003484 | 24.74 | 0.004679 | PASS |
| biomd0000000722 | 5 | PASS | 1.523 | 0.00803 | 28.26 | 0.00571 | PASS |
| biomd0000000723 | 25 | PASS | 1.917 | 0.03017 | 31.88 | 0.03271 | PASS |
| biomd0000000724 | 39 | PASS | 0.6807 | 0.00263 | 28.82 | 0.002927 | PASS |
| biomd0000000725 | 51 | PASS | 1.161 | 0.003868 | 34.78 | 0.008783 | PASS |
| biomd0000000726 | 8 | PASS | 0.3217 | 0.002877 | 24.55 | 0.003702 | PASS |
| biomd0000000727 | 30 | PASS | 1.225 | 0.002339 | 30.2 | 0.0145 | PASS |
| biomd0000000728 | 2 | PASS | 0.2942 | 0.05398 | 26.61 | 0.07873 | PASS |
| biomd0000000729 | 3 | PASS | 0.3136 | 0.003672 | 25.6 | 0.008057 | PASS |
| biomd0000000730 | 45 | PASS | 1.632 | 0.00348 | 28.52 | 0.008725 | PASS |
| biomd0000000731 | 18 | PASS | 1.739 | 0.004752 | 26.58 | 0.009673 | PASS |
| biomd0000000732 | 5 | PASS | 0.318 | 0.00294 | 26.37 | 0.008347 | PASS |
| biomd0000000733 | 3 | PASS | 1.16 | 0.00315 | 24.51 | 0.003868 | PASS |
| biomd0000000734 | 23 | PASS | 1.008 | 0.005831 | 33.08 | 0.004141 | PASS |
| biomd0000000735 | 23 | PASS | 0.9623 | 0.004974 | 31.71 | 0.009041 | PASS |
| biomd0000000736 | 12 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000737 | 12 | PASS | 0.518 | 0.003923 | 27.76 | 0.008146 | PASS |
| biomd0000000738 | 12 | PASS | 0.5286 | 0.001255 | 27 | 0.002351 | PASS |
| biomd0000000739 | 24 | PASS | 0.4578 | 0.001854 | 28.23 | 0.001042 | PASS |
| biomd0000000740 | 43 | PASS | 1.623 | 0.002503 | 31.97 | 0.002481 | PASS |
| biomd0000000741 | 4 | PASS | 0.3138 | 0.002234 | 26.14 | 0.009135 | PASS |
| biomd0000000742 | 2 | PASS | 0.2674 | 0.001647 | 26.61 | 0.007125 | PASS |
| biomd0000000743 | 4 | PASS | 0.4076 | 0.002114 | 24.28 | 0.005797 | PASS |
| biomd0000000744 | 5 | PASS | 0.3792 | 0.00198 | 24.17 | 0.005424 | PASS |
| biomd0000000745 | 5 | PASS | 0.4116 | 0.001456 | 26.52 | 0.001519 | PASS |
| biomd0000000746 | 3 | PASS | 0.3126 | 0.004956 | 24.99 | 0.007746 | PASS |
| biomd0000000747 | 33 | PASS | 0.4811 | 0.005244 | 27.18 | 0.0107 | PASS |
| biomd0000000748 | 4 | PASS | 0.3485 | 0.002471 | 26.16 | 0.004712 | PASS |
| biomd0000000749 | 4 | PASS | 1.194 | 0.0008684 | 24.82 | 0.00117 | PASS |
| biomd0000000750 | 8 | PASS | 0.4668 | 0.001684 | 26.41 | 0.00171 | PASS |
| biomd0000000751 | 2 | PASS | 0.2839 | 0.005121 | 25.32 | 0.01093 | PASS |
| biomd0000000752 | 3 | PASS | 0.3276 | 0.00374 | 25.67 | 0.008712 | PASS |
| biomd0000000753 | 2 | PASS | 0.3156 | 0.002202 | 26.9 | 0.004876 | PASS |
| biomd0000000754 | 3 | PASS | 0.3239 | 0.002825 | 25.81 | 0.007715 | PASS |
| biomd0000000755 | 9 | PASS | 0.2722 | 0.002326 | 26.83 | 0.001129 | PASS |
| biomd0000000756 | 4 | PASS | 0.4034 | 0.004722 | 26.21 | 0.01034 | PASS |
| biomd0000000757 | 10 | PASS | 0.4267 | 0.002416 | 26.9 | 0.004537 | PASS |
| biomd0000000758 | 2 | PASS | 0.2642 | 0.001565 | 25.55 | 0.001922 | PASS |
| biomd0000000759 | 6 | PASS | 1.402 | 0.001557 | 24.9 | 0.002116 | PASS |
| biomd0000000760 | 2 | PASS | 0.2853 | 0.002462 | 26.1 | 0.003486 | PASS |
| biomd0000000761 | 6 | PASS | 0.4069 | 0.001498 | 25.22 | 0.00159 | PASS |
| biomd0000000762 | 2 | PASS | 0.2936 | 0.001945 | 24.34 | 0.002556 | PASS |
| biomd0000000763 | 3 | PASS | 0.3334 | 0.002551 | 25.55 | 0.0071 | PASS |
| biomd0000000764 | 4 | PASS | 0.3632 | 0.003761 | 26.52 | 0.005037 | PASS |
| biomd0000000765 | 4 | PASS | 0.2843 | 0.001265 | 27.63 | 0.001487 | PASS |
| biomd0000000766 | 5 | PASS | 0.3607 | 0.006589 | 26.72 | 0.008271 | PASS |
| biomd0000000767 | 3 | PASS | 0.3272 | 0.0008061 | 25.58 | 0.001356 | PASS |
| biomd0000000768 | 5 | PASS | 0.422 | 0.003068 | 26.57 | 0.003701 | PASS |
| biomd0000000769 | 5 | PASS | 0.4247 | 0.003666 | 25.75 | 0.00896 | PASS |
| biomd0000000770 | 4 | PASS | 0.3495 | 0.003062 | 25 | 0.006366 | PASS |
| biomd0000000771 | 3 | PASS | 0.2913 | 0.0008164 | 25.81 | 0.001318 | PASS |
| biomd0000000773 | 3 | PASS | 0.4553 | 0.003109 | 27.71 | 0.01224 | PASS |
| biomd0000000774 | 2 | PASS | 0.3493 | 0.003062 | 26.52 | 0.01265 | PASS |
| biomd0000000775 | 4 | PASS | 1.338 | 0.007237 | 26.88 | 0.002912 | PASS |
| biomd0000000776 | 2 | PASS | 1.263 | 0.002456 | 25.9 | 0.003301 | PASS |
| biomd0000000777 | 3 | PASS | 0.295 | 0.001452 | 24.13 | 0.001906 | PASS |
| biomd0000000778 | 3 | PASS | 0.3206 | 0.003122 | 24.83 | 0.004984 | PASS |
| biomd0000000779 | 6 | PASS | 0.5502 | 0.003125 | 27.91 | 0.003618 | PASS |
| biomd0000000780 | 4 | PASS | 0.3542 | 0.001118 | 26.48 | 0.004007 | PASS |
| biomd0000000781 | 3 | PASS | 0.2925 | 0.002502 | 25.47 | 0.009661 | PASS |
| biomd0000000782 | 2 | PASS | 0.2811 | 0.002112 | 24.9 | 0.00894 | PASS |
| biomd0000000783 | 3 | PASS | 0.299 | 0.01189 | 24.87 | 0.02103 | PASS |
| biomd0000000784 | 3 | PASS | 0.4311 | 0.0008695 | 27.43 | 0.001233 | PASS |
| biomd0000000785 | 2 | PASS | 0.2858 | 0.003033 | 25.75 | 0.008015 | PASS |
| biomd0000000786 | 16 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000787 | 2 | PASS | 1.282 | 0.01406 | 26.36 | 0.01479 | PASS |
| biomd0000000788 | 8 | PASS | 0.3763 | 0.006612 | 25.98 | 0.00835 | PASS |
| biomd0000000789 | 4 | REFERENCE_FAILED (amici: SBMLException: Event virus_treatment_1 has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000790 | 4 | PASS | 0.4123 | 0.003322 | 25.74 | 0.008067 | PASS |
| biomd0000000791 | 5 | REFERENCE_FAILED (amici: SBMLException: Event vaccine_administration has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000792 | 6 | PASS | 0.3534 | 0.003321 | 25.68 | 0.01084 | PASS |
| biomd0000000793 | 2 | PASS | 0.2952 | 0.00186 | 25.15 | 0.002317 | PASS |
| biomd0000000794 | 17 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000795 | 2 | PASS | 0.3013 | 0.001934 | 24.67 | 0.002779 | PASS |
| biomd0000000796 | 5 | PASS | 0.3142 | 0.002846 | 25.29 | 0.007425 | PASS |
| biomd0000000797 | 4 | PASS | 0.3168 | 0.001671 | 25.69 | 0.005093 | PASS |
| biomd0000000798 | 5 | PASS | 0.3134 | 0.001089 | 26.81 | 0.003409 | PASS |
| biomd0000000799 | 2 | PASS | 0.291 | 0.001068 | 27.39 | 0.001317 | PASS |
| biomd0000000800 | 3 | PASS | 0.3692 | 0.002098 | 25.55 | 0.007974 | PASS |
| biomd0000000801 | 4 | PASS | 1.402 | 1.131 | 26.93 | 2.543 | PASS |
| biomd0000000802 | 4 | PASS | 0.3398 | 0.00117 | 26.82 | 0.003638 | PASS |
| biomd0000000804 | 3 | PASS | 0.3534 | 0.001535 | 25.92 | 0.001937 | PASS |
| biomd0000000805 | 4 | PASS | 1.459 | 0.001981 | 26.6 | 0.001532 | PASS |
| biomd0000000806 | 6 | PASS | 0.4771 | 0.002795 | 27.95 | 0.003785 | PASS |
| biomd0000000807 | 3 | PASS | 0.3757 | 0.0007728 | 25.61 | 0.003351 | PASS |
| biomd0000000808 | 6 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000809 | 4 | PASS | 0.3122 | 0.002283 | 26.27 | 0.003098 | PASS |
| biomd0000000810 | 14 | PASS | 1.775 | 0.006738 | 25.95 | 0.006129 | PASS |
| biomd0000000811 | 6 | PASS | 0.5822 | 0.002955 | 26.27 | 0.01033 | PASS |
| biomd0000000812 | 6 | PASS | 0.3452 | 0.002414 | 26.48 | 0.002599 | PASS |
| biomd0000000813 | 3 | PASS | 0.3122 | 0.001117 | 24.44 | 0.003647 | PASS |
| biomd0000000814 | 3 | REFERENCE_FAILED (amici: AttributeError: 'And' object has no attribute 'evalf') |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000815 | 2 | PASS | 0.2829 | 0.001005 | 26.82 | 0.003234 | PASS |
| biomd0000000816 | 8 | DIFF: unattributed (checks disagree: third engine roadrunner -> bngsim; third engine copasi -> amici) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000817 | 8 | DIFF: unattributed (checks disagree: third engine roadrunner -> bngsim; third engine copasi -> amici) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000818 | 11 | PASS | 0.331 | 0.006347 | 27.57 | 0.007031 | PASS |
| biomd0000000819 | 11 | PASS | 1.811 | 0.002507 | 26.51 | 0.00817 | PASS |
| biomd0000000820 | 7 | PASS | 1.557 | 0.002573 | 28.37 | 0.006831 | PASS |
| biomd0000000821 | 3 | PASS | 1.351 | 0.002877 | 24.49 | 0.01094 | PASS |
| biomd0000000822 | 8 | REFERENCE_FAILED (amici: AttributeError: 'And' object has no attribute 'evalf') |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000823 | 16 | PASS | 0.4726 | 0.02019 | 25.32 | 0.02636 | PASS |
| biomd0000000824 | 2 | PASS | 0.3101 | 0.002164 | 24.91 | 0.002447 | PASS |
| biomd0000000825 | 3 | PASS | 0.28 | 0.006698 | 26.87 | 0.01084 | PASS |
| biomd0000000826 | 13 | PASS | 0.7131 | 0.009029 | 25.87 | 0.01128 | PASS |
| biomd0000000827 | 10 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -10) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000828 | 6 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000829 | 13 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000830 | 7 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000831 | 3 | PASS | 1.393 | 0.004898 | 27.39 | 0.002564 | PASS |
| biomd0000000832 | 20 | PASS | 0.5894 | 0.007332 | 27.77 | 0.01239 | PASS |
| biomd0000000833 | 61 | PASS | 1.784 | 0.006037 | 34.01 | 0.007194 | PASS |
| biomd0000000834 | 75 | PASS | 2.373 | 0.0293 | 35.37 | 0.04719 | PASS |
| biomd0000000835 | 55 | PASS | 15.22 | 0.01698 | 45.13 | 0.01183 | PASS |
| biomd0000000836 | 2 | PASS | 0.2097 | 0.0007934 | 23.59 | 0.001047 | PASS |
| biomd0000000837 | 8 | PASS | 1.498 | 0.002185 | 26.81 | 0.00438 | PASS |
| biomd0000000838 | 3 | PASS | 0.3056 | 0.001389 | 25.18 | 0.005594 | PASS |
| biomd0000000839 | 8 | PASS | 0.3973 | 0.006504 | 26.74 | 0.01338 | PASS |
| biomd0000000840 | 5 | PASS | 1.414 | 0.00209 | 25.58 | 0.007633 | PASS |
| biomd0000000842 | 21 | PASS | 0.5176 | 0.001624 | 26.01 | 0.001842 | PASS |
| biomd0000000843 | 10 | PASS | 0.5238 | 0.002889 | 26.17 | 0.008999 | PASS |
| biomd0000000844 | 9 | PASS | 2.351 | 0.0459 | 27.54 | 0.05789 | PASS |
| biomd0000000845 | 3 | PASS | 0.2815 | 0.007868 | 26.13 | 0.01501 | PASS |
| biomd0000000846 | 3 | PASS | 0.2886 | 0.002474 | 26.08 | 0.005867 | PASS |
| biomd0000000848 | 9 | PASS | 0.4479 | 0.001556 | 26.94 | 0.004838 | PASS |
| biomd0000000849 | 23 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000850 | 3 | PASS | 1.377 | 0.002399 | 26.29 | 0.009321 | PASS |
| biomd0000000851 | 5 | PASS | 0.2866 | 0.0016 | 27.28 | 0.001211 | PASS |
| biomd0000000852 | 6 | PASS | 0.3812 | 0.001803 | 27.53 | 0.004723 | PASS |
| biomd0000000853 | 9 | PASS | 1.419 | 0.003722 | 26.94 | 0.01196 | PASS |
| biomd0000000854 | 4 | PASS | 0.2964 | 0.001922 | 26.57 | 0.007571 | PASS |
| biomd0000000855 | 4 | PASS | 0.4866 | 0.001299 | 27.43 | 0.003873 | PASS |
| biomd0000000856 | 26 | REFERENCE_FAILED (amici: RuntimeError: UNSUPPORTED: the harness cannot read TM's concentration from AMICI's amount: its compartment tV changes si) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000857 | 10 | PASS | 0.4423 | 0.0073 | 25.8 | 0.01171 | PASS |
| biomd0000000858 | 10 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000859 | 13 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000860 | 4 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000861 | 26 | PASS | 0.6493 | 0.003766 | 26.69 | 0.009431 | PASS |
| biomd0000000862 | 9 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000863 | 6 | PASS | 0.6021 | 0.002596 | 28.49 | 0.003404 | PASS |
| biomd0000000864 | 7 | PASS | 0.3227 | 0.002299 | 27.51 | 0.002518 | PASS |
| biomd0000000867 | 10 | PASS | 0.4603 | 0.002819 | 26.79 | 0.008486 | PASS |
| biomd0000000872 | 7 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000873 | 42 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -4) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000874 | 4 | PASS | 0.3168 | 0.001052 | 25.24 | 0.001701 | PASS |
| biomd0000000875 | 4 | PASS | 1.351 | 0.000719 | 24.04 | 0.0009471 | PASS |
| biomd0000000876 | 4 | PASS | 1.462 | 0.01237 | 25.32 | 0.02108 | PASS |
| biomd0000000877 | 4 | PASS | 0.316 | 0.00121 | 26.41 | 0.003882 | PASS |
| biomd0000000878 | 3 | PASS | 0.3106 | 0.09431 | 24.86 | 0.1238 | PASS |
| biomd0000000879 | 3 | PASS | 1.46 | 0.007054 | 29.34 | 0.01231 | PASS |
| biomd0000000880 | 4 | PASS | 0.3176 | 0.000982 | 25.76 | 0.003444 | PASS |
| biomd0000000882 | 3 | PASS | 0.3702 | 0.001533 | 25.33 | 0.001733 | PASS |
| biomd0000000883 | 75 | PASS | 2.533 | 0.01813 | 31.11 | 0.02073 | PASS |
| biomd0000000884 | 3 | PASS | 0.325 | 0.003339 | 26.22 | 0.009986 | PASS |
| biomd0000000885 | 4 | PASS | 0.3251 | 0.00247 | 25.01 | 0.007978 | PASS |
| biomd0000000886 | 5 | PASS | 0.3262 | 0.004047 | 24.93 | 0.0114 | PASS |
| biomd0000000887 | 4 | PASS | 1.119 | 0.001533 | 24.4 | 0.006303 | PASS |
| biomd0000000888 | 4 | PASS | 0.3556 | 0.001695 | 26 | 0.002207 | PASS |
| biomd0000000889 | 12 | PASS | 1.383 | 0.001637 | 26.56 | 0.005201 | PASS |
| biomd0000000890 | 3 | PASS | 0.3061 | 0.001926 | 25.8 | 0.00697 | PASS |
| biomd0000000891 | 3 | PASS | 0.3175 | 0.0009952 | 25.8 | 0.001208 | PASS |
| biomd0000000892 | 4 | PASS | 0.3058 | 0.002302 | 24.72 | 0.002995 | PASS |
| biomd0000000893 | 3 | PASS | 0.3656 | 0.02115 | 26.13 | 0.03719 | PASS |
| biomd0000000894 | 3 | PASS | 0.3043 | 0.001798 | 25.39 | 0.002198 | PASS |
| biomd0000000895 | 9 | PASS | 0.608 | 0.003171 | 24.32 | 0.008921 | PASS |
| biomd0000000896 | 9 | PASS | 1.449 | 0.002104 | 27.22 | 0.005838 | PASS |
| biomd0000000897 | 2 | PASS | 0.2771 | 0.0006769 | 24.76 | 0.0009593 | PASS |
| biomd0000000898 | 5 | PASS | 0.4561 | 0.001523 | 26.63 | 0.00424 | PASS |
| biomd0000000899 | 12 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000900 | 3 | PASS | 1.242 | 0.01001 | 25.11 | 0.01668 | PASS |
| biomd0000000901 | 3 | REFERENCE_FAILED (amici: SBMLException: Event Fat_Removal has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000903 | 5 | PASS | 0.3884 | 0.002785 | 26.13 | 0.009361 | PASS |
| biomd0000000904 | 4 | PASS | 0.4552 | 0.001634 | 24.8 | 0.006281 | PASS |
| biomd0000000905 | 5 | PASS | 0.3319 | 0.002681 | 24.31 | 0.00341 | PASS |
| biomd0000000906 | 3 | PASS | 0.2966 | 0.0008227 | 24.82 | 0.0009795 | PASS |
| biomd0000000907 | 34 | PASS | 0.9735 | 0.003029 | 28.94 | 0.003536 | PASS |
| biomd0000000908 | 7 | PASS | 0.4557 | 0.002627 | 26.38 | 0.00932 | PASS |
| biomd0000000909 | 4 | PASS | 0.3575 | 0.001727 | 25.4 | 0.006721 | PASS |
| biomd0000000910 | 3 | PASS | 1.319 | 0.002792 | 24.94 | 0.003893 | PASS |
| biomd0000000911 | 3 | PASS | 0.2747 | 0.002414 | 24.54 | 0.00946 | PASS |
| biomd0000000912 | 3 | PASS | 0.2878 | 0.00487 | 24.72 | 0.01025 | PASS |
| biomd0000000913 | 6 | PASS | 0.477 | 0.001179 | 26.42 | 0.004146 | PASS |
| biomd0000000914 | 5 | PASS | 0.3007 | 0.002729 | 25.89 | 0.01062 | PASS |
| biomd0000000915 | 10 | PASS | 0.3269 | 0.00205 | 25.87 | 0.00928 | PASS |
| biomd0000000916 | 5 | PASS | 0.2895 | 0.002392 | 25.33 | 0.003212 | PASS |
| biomd0000000917 | 3 | PASS | 1.328 | 0.007469 | 24.68 | 0.01455 | PASS |
| biomd0000000918 | 8 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000920 | 4 | PASS | 0.3592 | 0.001513 | 26.39 | 0.002053 | PASS |
| biomd0000000921 | 5 | PASS | 0.3738 | 0.002644 | 24.64 | 0.007319 | PASS |
| biomd0000000922 | 3 | PASS | 0.2685 | 0.002059 | 26.49 | 0.008478 | PASS |
| biomd0000000923 | 4 | PASS | 1.399 | 0.01056 | 26.34 | 0.01181 | PASS |
| biomd0000000924 | 6 | PASS | 1.342 | 0.01099 | 26.27 | 0.006769 | PASS |
| biomd0000000925 | 16 | PASS | 1.528 | 0.004744 | 27.49 | 0.008097 | PASS |
| biomd0000000926 | 8 | PASS | 3.772 | 0.00197 | 27.5 | 0.006036 | PASS |
| biomd0000000928 | 4 | DIFF: unattributed (checks disagree: third engine roadrunner -> bngsim; third engine copasi -> amici) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000929 | 5 | PASS | 0.5313 | 0.002596 | 25.99 | 0.008814 | PASS |
| biomd0000000930 | 4 | PASS | 0.3542 | 0.002086 | 24.77 | 0.003023 | PASS |
| biomd0000000931 | 3 | PASS | 0.4094 | 0.002424 | 26.96 | 0.008419 | PASS |
| biomd0000000932 | 4 | PASS | 0.3092 | 0.006594 | 26.19 | 0.01054 | PASS |
| biomd0000000933 | 3 | PASS | 0.279 | 0.003687 | 25.77 | 0.004385 | PASS |
| biomd0000000934 | 16 | PASS | 0.3744 | 0.004162 | 24.32 | 0.004653 | PASS |
| biomd0000000935 | 2 | PASS | 0.3173 | 0.003334 | 25.97 | 0.004687 | PASS |
| biomd0000000936 | 1 | PASS | 0.2781 | 0.0006856 | 26.61 | 0.0008031 | PASS |
| biomd0000000937 | 3 | PASS | 0.3482 | 0.003133 | 24.83 | 0.003978 | PASS |
| biomd0000000938 | 5 | PASS | 0.348 | 0.00567 | 26.38 | 0.00673 | PASS |
| biomd0000000939 | 60 | PASS | 1.492 | 0.01091 | 29.53 | 0.02239 | PASS |
| biomd0000000940 | 20 | PASS | 0.5596 | 0.002475 | 26.68 | 0.006183 | PASS |
| biomd0000000941 | 8 | PASS | 0.4028 | 0.00742 | 25.62 | 0.01243 | PASS |
| biomd0000000942 | 18 | PASS | 0.4623 | 0.00375 | 26.29 | 0.003971 | PASS |
| biomd0000000943 | 52 | PASS | 1.158 | 0.02141 | 31.8 | 0.0316 | PASS |
| biomd0000000944 | 3 | PASS | 0.3007 | 0.008775 | 25.81 | 0.0107 | PASS |
| biomd0000000945 | 5 | PASS | 0.2914 | 0.002228 | 25.27 | 0.009162 | PASS |
| biomd0000000946 | 7 | PASS | 0.3411 | 0.001004 | 26.41 | 0.003951 | PASS |
| biomd0000000947 | 9 | PASS | 1.45 | 0.00229 | 25.38 | 0.003896 | PASS |
| biomd0000000948 | 6 | PASS | 1.118 | 0.00377 | 26.48 | 0.01104 | PASS |
| biomd0000000949 | 7 | PASS | 1.959 | 0.003406 | 27.94 | 0.01255 | PASS |
| biomd0000000950 | 7 | PASS | 2.071 | 0.002832 | 29.29 | 0.007854 | PASS |
| biomd0000000951 | 34 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000952 | 15 | PASS | 0.4086 | 0.009886 | 27.26 | 0.01255 | PASS |
| biomd0000000953 | 27 | PASS | 0.7485 | 0.00579 | 27.54 | 0.009156 | PASS |
| biomd0000000954 | 25 | PASS | 1.001 | 0.00996 | 26.75 | 0.0086 | PASS |
| biomd0000000959 | 41 | PASS | 1.579 | 0.007388 | 27.07 | 0.01694 | PASS |
| biomd0000000965 | 5 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000966 | 7 | PASS | 0.2869 | 0.002655 | 25.55 | 0.005631 | PASS |
| biomd0000000967 | 4 | PASS | 0.3553 | 0.001723 | 24.99 | 0.002103 | PASS |
| biomd0000000968 | 10 | PASS | 0.2892 | 0.002796 | 25.58 | 0.002493 | PASS |
| biomd0000000973 | 2 | PASS | 0.2858 | 0.0008055 | 26.61 | 0.0009429 | PASS |
| biomd0000000975 | 19 | PASS | 1.123 | 0.007816 | 31.23 | 0.008095 | PASS |
| biomd0000000979 | 5 | PASS | 0.2742 | 0.00165 | 26.77 | 0.003542 | PASS |
| biomd0000000985 | 7 | PASS | 0.3426 | 0.001418 | 26.21 | 0.001949 | PASS |
| biomd0000000986 | 8 | PASS | 0.2958 | 0.002866 | 26.37 | 0.004582 | PASS |
| biomd0000000987 | 9 | PASS | 0.31 | 0.002341 | 26.7 | 0.003639 | PASS |
| biomd0000000989 | 23 | PASS | 0.7564 | 0.004691 | 25.34 | 0.01033 | PASS |
| biomd0000000990 | 23 | PASS | 0.7589 | 0.00459 | 27.58 | 0.01069 | PASS |
| biomd0000000994 | 23 | DIFF: unattributed (checks disagree: third engine roadrunner -> bngsim; third engine copasi -> amici) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000995 | 23 | DIFF: unattributed (checks disagree: third engine roadrunner -> bngsim; third engine copasi -> amici) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000996 | 23 | DIFF: unattributed (checks disagree: third engine roadrunner -> bngsim; third engine copasi -> amici) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000997 | 23 | PASS | 0.7675 | 0.003587 | 25.68 | 0.006057 | PASS |
| biomd0000000998 | 23 | PASS | 0.7527 | 0.003905 | 25.48 | 0.009528 | PASS |
| biomd0000000999 | 23 | PASS | 0.7565 | 0.003829 | 26.79 | 0.009411 | PASS |
| biomd0000001000 | 23 | PASS | 0.7719 | 0.005328 | 27.11 | 0.01243 | PASS |
| biomd0000001001 | 23 | PASS | 0.7679 | 0.004789 | 24.77 | 0.008832 | PASS |
| biomd0000001002 | 23 | PASS | 0.7722 | 0.004792 | 27.11 | 0.008583 | PASS |
| biomd0000001003 | 23 | PASS | 0.7622 | 0.004907 | 26.69 | 0.009169 | PASS |
| biomd0000001004 | 10 | PASS | 0.301 | 0.003631 | 24.97 | 0.007948 | PASS |
| biomd0000001005 | 41 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001006 | 10 | REFERENCE_FAILED (amici: SBMLException: Events with execution delays are currently not supported in AMICI.) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001007 | 4 | PASS | 1.494 | 0.009204 | 28.62 | 0.01881 | PASS |
| biomd0000001009 | 6 | PASS | 1.578 | 0.00346 | 28.12 | 0.009566 | PASS |
| biomd0000001010 | 3 | PASS | 1.314 | 0.002642 | 27.82 | 0.00691 | PASS |
| biomd0000001011 | 3 | PASS | 0.26 | 0.00124 | 26.93 | 0.003188 | PASS |
| biomd0000001012 | 4 | PASS | 0.3085 | 0.005621 | 27.17 | 0.01353 | PASS |
| biomd0000001013 | 2 | PASS | 0.3275 | 0.002245 | 25.12 | 0.00842 | PASS |
| biomd0000001014 | 5 | PASS | 0.3436 | 0.002413 | 27.09 | 0.00651 | PASS |
| biomd0000001015 | 6 | PASS | 1.378 | 0.00143 | 26.41 | 0.00437 | PASS |
| biomd0000001016 | 8 | PASS | 0.3072 | 0.001741 | 30.38 | 0.005242 | PASS |
| biomd0000001017 | 13 | PASS | 0.3319 | 0.001259 | 31.39 | 0.004155 | PASS |
| biomd0000001018 | 22 | PASS | 0.5402 | 0.002833 | 34.27 | 0.01331 | PASS |
| biomd0000001019 | 3 | REFERENCE_FAILED (amici: SBMLException: Event event1 has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001020 | 3 | REFERENCE_FAILED (amici: SBMLException: Event event1 has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001021 | 7 | PASS | 0.3051 | 0.004316 | 24.34 | 0.007548 | PASS |
| biomd0000001022 | 4 | PASS | 0.3109 | 0.004731 | 24.3 | 0.01342 | PASS |
| biomd0000001023 | 3 | PASS | 0.3234 | 0.002201 | 24.61 | 0.00285 | PASS |
| biomd0000001024 | 2 | PASS | 0.2495 | 0.003218 | 25.42 | 0.007545 | PASS |
| biomd0000001025 | 4 | PASS | 1.379 | 0.001936 | 28.24 | 0.005213 | PASS |
| biomd0000001026 | 1 | PASS | 0.2419 | 0.0008861 | 26.23 | 0.003487 | PASS |
| biomd0000001027 | 20 | PASS | 1.634 | 0.004012 | 33.34 | 0.00847 | PASS |
| biomd0000001028 | 21 | PASS | 1.597 | 0.005159 | 35.91 | 0.0115 | PASS |
| biomd0000001029 | 21 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001030 | 3 | PASS | 1.327 | 0.001921 | 27.48 | 0.008164 | PASS |
| biomd0000001031 | 3 | PASS | 0.2816 | 0.002893 | 25.71 | 0.009991 | PASS |
| biomd0000001032 | 4 | PASS | 0.3129 | 0.001496 | 27.03 | 0.004132 | PASS |
| biomd0000001033 | 6 | PASS | 0.4751 | 0.003196 | 25.56 | 0.007238 | PASS |
| biomd0000001034 | 4 | PASS | 0.3186 | 0.001401 | 26.83 | 0.005876 | PASS |
| biomd0000001035 | 4 | PASS | 0.2866 | 0.002771 | 25.68 | 0.01031 | PASS |
| biomd0000001036 | 3 | PASS | 0.3092 | 0.004047 | 25.27 | 0.01011 | PASS |
| biomd0000001037 | 2 | PASS | 0.285 | 0.001882 | 25.53 | 0.002447 | PASS |
| biomd0000001038 | 3 | PASS | 0.3055 | 0.002749 | 26.69 | 0.01024 | PASS |
| biomd0000001039 | 20 | PASS | 1.624 | 0.004278 | 33.83 | 0.009379 | PASS |
| biomd0000001040 | 1 | PASS | 0.2469 | 0.00217 | 26.1 | 0.009194 | PASS |
| biomd0000001041 | 4 | PASS | 1.324 | 0.00344 | 26.08 | 0.01088 | PASS |
| biomd0000001042 | 6 | PASS | 0.5376 | 0.002755 | 27.38 | 0.00566 | PASS |
| biomd0000001043 | 4 | PASS | 0.3007 | 0.003013 | 27.25 | 0.008448 | PASS |
| biomd0000001044 | 30 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001047 | 4 | PASS | 0.3356 | 0.001232 | 25.01 | 0.003705 | PASS |
| biomd0000001048 | 3 | PASS | 0.3019 | 0.002466 | 27.48 | 0.00975 | PASS |
| biomd0000001052 | 3 | PASS | 0.3768 | 0.0008354 | 25.79 | 0.0009349 | PASS |
| biomd0000001053 | 6 | PASS | 0.3007 | 0.002955 | 25.33 | 0.008374 | PASS |
| biomd0000001054 | 7 | PASS | 0.3171 | 0.001322 | 26.02 | 0.004327 | PASS |
| biomd0000001055 | 19 | PASS | 0.5228 | 0.005014 | 26.32 | 0.006767 | PASS |
| biomd0000001056 | 3 | PASS | 0.2802 | 0.002973 | 26.69 | 0.01074 | PASS |
| biomd0000001057 | 2 | PASS | 0.3013 | 0.001073 | 23.84 | 0.003697 | PASS |
| biomd0000001058 | 10 | PASS | 1.181 | 0.00717 | 28.08 | 0.007179 | PASS |
| biomd0000001059 | 10 | DIFF: unattributed (checks disagree: third engine roadrunner -> bngsim; third engine copasi -> amici) |  |  |  |  | withheld: correctness DIFF |
| biomd0000001060 | 2 | PASS | 0.3309 | 0.0013 | 25.76 | 0.001555 | PASS |
| biomd0000001065 | 148 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -10) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001072 | 6 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001077 | 15 | PASS | 0.5216 | 0.004444 | 27.3 | 0.007169 | PASS |

Structure not shown on 28 of 992 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

