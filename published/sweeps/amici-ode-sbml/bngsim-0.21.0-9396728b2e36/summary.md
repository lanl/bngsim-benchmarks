## amici-ode-sbml: BNGsim vs AMICI: plain ODE on BioModels SBML

992 of 992 models have a correctness result: BAD_TEST 26, DIFF 13, PASS 861, REFERENCE_FAILED 85, UNSUPPORTED 7.
DIFF attributions by the sweep's checks: attributed: amici 1, attributed: both 2, unattributed 10.
amici refuted by other engines (REFERENCE_FAILED): 15.
Timed where both agreed: 861 models.
- other/bngsim warm solve, geometric mean 2.83 (95% CI 2.71-2.94; 861 models)
- other/bngsim pre-simulation, geometric mean 44.3 (95% CI 42.2-46.5; 861 models)

| model | species | finding | bngsim pre-sim s | bngsim solve s | other pre-sim s | other solve s | timing |
|---|---:|---|---:|---:|---:|---:|---|
| biomd0000000001 | 12 | PASS | 0.4114 | 0.004964 | 25.76 | 0.01226 | PASS |
| biomd0000000002 | 13 | PASS | 0.4295 | 0.001215 | 26.02 | 0.00421 | PASS |
| biomd0000000003 | 3 | PASS | 0.3133 | 0.002144 | 26.68 | 0.00924 | PASS |
| biomd0000000004 | 5 | PASS | 0.3833 | 0.001404 | 27.01 | 0.005815 | PASS |
| biomd0000000005 | 9 | PASS | 0.3299 | 0.004641 | 30.9 | 0.01172 | PASS |
| biomd0000000006 | 4 | PASS | 0.314 | 0.00162 | 33.06 | 0.008403 | PASS |
| biomd0000000007 | 22 | REFERENCE_FAILED (amici: SBMLException: Events with execution delays are currently not supported in AMICI.) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000008 | 5 | PASS | 0.3291 | 0.0007961 | 27.01 | 0.003587 | PASS |
| biomd0000000009 | 26 | PASS | 0.4479 | 0.003525 | 28.74 | 0.01129 | PASS |
| biomd0000000010 | 8 | PASS | 0.4458 | 0.0091 | 25.77 | 0.01783 | PASS |
| biomd0000000011 | 22 | PASS | 0.4518 | 0.002504 | 26.59 | 0.01131 | PASS |
| biomd0000000012 | 6 | PASS | 1.29 | 0.002217 | 27.74 | 0.01073 | PASS |
| biomd0000000013 | 27 | PASS | 1.007 | 0.004369 | 33 | 0.0129 | PASS |
| biomd0000000014 | 86 | PASS | 2.634 | 0.004345 | 31.9 | 0.01725 | PASS |
| biomd0000000015 | 18 | PASS | 1 | 0.0008926 | 32.11 | 0.01114 | PASS |
| biomd0000000016 | 7 | PASS | 0.3892 | 0.002231 | 30.47 | 0.009958 | PASS |
| biomd0000000017 | 19 | PASS | 1.007 | 0.002207 | 32.41 | 0.006448 | PASS |
| biomd0000000018 | 33 | PASS | 1.205 | 0.002023 | 32.09 | 0.00774 | PASS |
| biomd0000000019 | 100 | PASS | 3.232 | 0.03312 | 37.32 | 0.05194 | PASS |
| biomd0000000020 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000021 | 10 | PASS | 0.5379 | 0.001116 | 25.4 | 0.005603 | PASS |
| biomd0000000022 | 13 | PASS | 0.5997 | 0.001246 | 31.38 | 0.005016 | PASS |
| biomd0000000023 | 13 | PASS | 0.7113 | 0.0009531 | 33.04 | 0.004424 | PASS |
| biomd0000000026 | 11 | PASS | 0.3336 | 0.002518 | 25.75 | 0.01072 | PASS |
| biomd0000000027 | 5 | PASS | 0.3721 | 0.001548 | 29.7 | 0.00884 | PASS |
| biomd0000000028 | 16 | PASS | 0.3597 | 0.003713 | 26.36 | 0.01182 | PASS |
| biomd0000000029 | 6 | PASS | 0.4973 | 0.0006014 | 31.82 | 0.003568 | PASS |
| biomd0000000030 | 18 | PASS | 0.429 | 0.00269 | 27.14 | 0.008511 | PASS |
| biomd0000000031 | 6 | PASS | 0.3508 | 0.0007381 | 30.94 | 0.003604 | PASS |
| biomd0000000032 | 37 | PASS | 0.5906 | 0.006822 | 30.78 | 0.015 | PASS |
| biomd0000000033 | 32 | PASS | 0.571 | 0.003441 | 32.13 | 0.009308 | PASS |
| biomd0000000035 | 10 | PASS | 0.323 | 0.002498 | 29.51 | 0.00598 | PASS |
| biomd0000000036 | 3 | PASS | 0.3293 | 0.002345 | 29.32 | 0.009507 | PASS |
| biomd0000000037 | 12 | PASS | 0.3063 | 0.002734 | 31.31 | 0.01122 | PASS |
| biomd0000000038 | 17 | PASS | 0.4771 | 0.004919 | 30.59 | 0.01293 | PASS |
| biomd0000000039 | 5 | PASS | 0.3794 | 0.003834 | 25.47 | 0.01388 | PASS |
| biomd0000000040 | 5 | REFERENCE_FAILED (amici: SBMLException: StoichiometryMath is currently not supported for species references.) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000041 | 10 | PASS | 0.5311 | 0.001769 | 26.91 | 0.005004 | PASS |
| biomd0000000042 | 15 | PASS | 0.4813 | 0.01552 | 25.33 | 0.01909 | PASS |
| biomd0000000043 | 5 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000044 | 4 | PASS | 0.3906 | 0.003709 | 24.91 | 0.01123 | PASS |
| biomd0000000045 | 4 | PASS | 0.3228 | 0.001008 | 25.8 | 0.003929 | PASS |
| biomd0000000046 | 16 | PASS | 0.3876 | 0.001791 | 31.97 | 0.01059 | PASS |
| biomd0000000047 | 2 | PASS | 0.3543 | 0.002142 | 26.52 | 0.0103 | PASS |
| biomd0000000048 | 23 | PASS | 0.4946 | 0.001657 | 25.27 | 0.00559 | PASS |
| biomd0000000049 | 99 | PASS | 2.049 | 0.003208 | 36.74 | 0.01616 | PASS |
| biomd0000000050 | 14 | PASS | 0.3065 | 0.001968 | 27.52 | 0.009864 | PASS |
| biomd0000000051 | 18 | PASS | 1.696 | 0.004109 | 27.82 | 0.01425 | PASS |
| biomd0000000052 | 11 | PASS | 0.3151 | 0.0007617 | 25.83 | 0.003761 | PASS |
| biomd0000000053 | 6 | PASS | 0.3333 | 0.0006495 | 24.83 | 0.003869 | PASS |
| biomd0000000054 | 3 | PASS | 0.442 | 0.001829 | 27.16 | 0.009717 | PASS |
| biomd0000000055 | 13 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000056 | 54 | PASS | 3.216 | 0.008246 | 31.6 | 0.009425 | PASS |
| biomd0000000057 | 6 | PASS | 0.3653 | 0.002046 | 26.16 | 0.008367 | PASS |
| biomd0000000058 | 4 | PASS | 0.4673 | 0.002202 | 26.37 | 0.009953 | PASS |
| biomd0000000059 | 6 | PASS | 2.92 | 0.001508 | 29.47 | 0.006186 | PASS |
| biomd0000000060 | 4 | PASS | 0.3041 | 0.001838 | 26.98 | 0.01078 | PASS |
| biomd0000000061 | 25 | PASS | 0.8215 | 0.004661 | 32.51 | 0.01381 | PASS |
| biomd0000000062 | 4 | PASS | 0.3812 | 0.002357 | 27.34 | 0.009821 | PASS |
| biomd0000000063 | 9 | PASS | 1.532 | 0.003847 | 36.25 | 0.01433 | PASS |
| biomd0000000064 | 26 | PASS | 2.365 | 0.01027 | 34.21 | 0.0191 | PASS |
| biomd0000000065 | 9 | PASS | 0.4293 | 0.001814 | 30.58 | 0.008886 | PASS |
| biomd0000000066 | 11 | PASS | 0.7754 | 0.001096 | 28.62 | 0.004822 | PASS |
| biomd0000000067 | 8 | PASS | 0.3777 | 0.001892 | 29.73 | 0.007173 | PASS |
| biomd0000000068 | 9 | PASS | 0.3331 | 0.001362 | 31.94 | 0.009279 | PASS |
| biomd0000000069 | 10 | PASS | 0.3567 | 0.001836 | 26.11 | 0.009734 | PASS |
| biomd0000000070 | 45 | PASS | 1.955 | 0.004567 | 36.68 | 0.01237 | PASS |
| biomd0000000071 | 27 | PASS | 3.564 | 0.002482 | 35.5 | 0.005922 | PASS |
| biomd0000000072 | 7 | PASS | 0.2933 | 0.0044 | 26.76 | 0.01312 | PASS |
| biomd0000000073 | 16 | PASS | 0.6409 | 0.001411 | 26.03 | 0.005475 | PASS |
| biomd0000000074 | 19 | PASS | 0.7088 | 0.001623 | 25.36 | 0.006472 | PASS |
| biomd0000000075 | 13 | PASS | 1.498 | 0.002621 | 30.48 | 0.005348 | PASS |
| biomd0000000076 | 3 | PASS | 0.3268 | 0.001689 | 31.74 | 0.008631 | PASS |
| biomd0000000077 | 8 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000078 | 16 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000079 | 3 | PASS | 0.3156 | 0.002284 | 26.48 | 0.008919 | PASS |
| biomd0000000080 | 10 | PASS | 0.2819 | 0.002477 | 26.34 | 0.009383 | PASS |
| biomd0000000081 | 23 | PASS | 0.6306 | 0.004837 | 32.63 | 0.007177 | PASS |
| biomd0000000082 | 10 | PASS | 0.2593 | 0.001165 | 23.99 | 0.006727 | PASS |
| biomd0000000083 | 19 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000084 | 8 | PASS | 0.3329 | 0.002358 | 28.71 | 0.01067 | PASS |
| biomd0000000085 | 17 | PASS | 0.4205 | 0.001788 | 26.4 | 0.006715 | PASS |
| biomd0000000086 | 17 | PASS | 0.477 | 0.001356 | 25.75 | 0.004696 | PASS |
| biomd0000000087 | 55 | PASS | 1.028 | 0.008333 | 32.74 | 0.00994 | PASS |
| biomd0000000088 | 105 | PASS | 1.842 | 0.009598 | 37 | 0.01863 | PASS |
| biomd0000000089 | 16 | PASS | 0.6868 | 0.00198 | 26.9 | 0.007558 | PASS |
| biomd0000000090 | 26 | PASS | 0.5328 | 0.002037 | 31.81 | 0.008494 | PASS |
| biomd0000000091 | 16 | PASS | 0.4276 | 0.001798 | 30.63 | 0.005178 | PASS |
| biomd0000000092 | 4 | PASS | 0.2575 | 0.0008376 | 25.16 | 0.005783 | PASS |
| biomd0000000093 | 34 | PASS | 0.7943 | 0.003071 | 32.69 | 0.01383 | PASS |
| biomd0000000094 | 34 | PASS | 0.7544 | 0.003068 | 32.38 | 0.01274 | PASS |
| biomd0000000095 | 19 | PASS | 0.7734 | 0.004305 | 27.53 | 0.01209 | PASS |
| biomd0000000096 | 19 | PASS | 0.8106 | 0.004925 | 27.4 | 0.009661 | PASS |
| biomd0000000097 | 19 | PASS | 0.7963 | 0.008447 | 30.04 | 0.01599 | PASS |
| biomd0000000098 | 2 | PASS | 0.3118 | 0.009127 | 26.08 | 0.02079 | PASS |
| biomd0000000099 | 7 | PASS | 0.2984 | 0.002378 | 26.98 | 0.009752 | PASS |
| biomd0000000100 | 5 | PASS | 0.4901 | 0.004965 | 29.2 | 0.01408 | PASS |
| biomd0000000101 | 6 | PASS | 0.326 | 0.001521 | 27.41 | 0.004149 | PASS |
| biomd0000000102 | 13 | PASS | 0.4754 | 0.0007903 | 26.43 | 0.004139 | PASS |
| biomd0000000103 | 17 | PASS | 0.5302 | 0.0009327 | 26.03 | 0.004689 | PASS |
| biomd0000000104 | 6 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000105 | 39 | PASS | 1.167 | 0.001105 | 33.13 | 0.006406 | PASS |
| biomd0000000106 | 25 | PASS | 0.785 | 0.002968 | 32.21 | 0.008222 | PASS |
| biomd0000000107 | 14 | PASS | 0.496 | 0.001508 | 26.63 | 0.006271 | PASS |
| biomd0000000108 | 9 | PASS | 0.3989 | 0.001764 | 30.13 | 0.009646 | PASS |
| biomd0000000109 | 57 | PASS | 1.21 | 0.003872 | 29.56 | 0.008103 | PASS |
| biomd0000000110 | 15 | PASS | 0.4611 | 0.001993 | 28.57 | 0.00583 | PASS |
| biomd0000000111 | 10 | PASS | 2.295 | 0.006332 | 31.48 | 0.007338 | PASS |
| biomd0000000112 | 10 | PASS | 0.3536 | 0.001155 | 25.57 | 0.004389 | PASS |
| biomd0000000113 | 4 | PASS | 0.464 | 0.008536 | 31.4 | 0.01694 | PASS |
| biomd0000000114 | 2 | PASS | 0.3062 | 0.001754 | 27.12 | 0.009618 | PASS |
| biomd0000000115 | 2 | PASS | 0.3426 | 0.002643 | 25.88 | 0.01135 | PASS |
| biomd0000000116 | 6 | PASS | 0.3621 | 0.0005508 | 24.43 | 0.003339 | PASS |
| biomd0000000117 | 2 | PASS | 0.3171 | 0.005181 | 28.31 | 0.008609 | PASS |
| biomd0000000118 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000119 | 1 | PASS | 0.5754 | 0.001492 | 29.55 | 0.008641 | PASS |
| biomd0000000120 | 5 | PASS | 0.3613 | 0.002505 | 27.29 | 0.005723 | PASS |
| biomd0000000121 | 6 | PASS | 1.541 | 0.003234 | 29.09 | 0.007219 | PASS |
| biomd0000000122 | 14 | PASS | 0.4795 | 0.002825 | 27.68 | 0.005228 | PASS |
| biomd0000000123 | 14 | PASS | 0.5094 | 0.002403 | 26.35 | 0.01107 | PASS |
| biomd0000000124 | 2 | PASS | 0.5181 | 0.001714 | 28.89 | 0.004592 | PASS |
| biomd0000000125 | 5 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000126 | 9 | PASS | 1.483 | 0.003191 | 29.61 | 0.006079 | PASS |
| biomd0000000127 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000128 | 3 | PASS | 1.46 | 0.00198 | 29.75 | 0.005939 | PASS |
| biomd0000000129 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000130 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000131 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000132 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000133 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000134 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000135 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000136 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000137 | 21 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000138 | 1 | PASS | 1.453 | 0.000607 | 28.22 | 0.003733 | PASS |
| biomd0000000139 | 24 | PASS | 0.6145 | 0.005602 | 29.98 | 0.01241 | PASS |
| biomd0000000140 | 24 | PASS | 0.6062 | 0.004217 | 29.42 | 0.009203 | PASS |
| biomd0000000141 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000142 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000143 | 20 | PASS | 0.5233 | 0.002494 | 26.3 | 0.007592 | PASS |
| biomd0000000144 | 18 | PASS | 0.777 | 0.004497 | 28.68 | 0.006261 | PASS |
| biomd0000000145 | 7 | PASS | 0.4551 | 0.001625 | 27.15 | 0.005397 | PASS |
| biomd0000000146 | 36 | PASS | 0.9038 | 0.00334 | 34.39 | 0.008054 | PASS |
| biomd0000000147 | 24 | PASS | 0.559 | 0.001557 | 26.43 | 0.007777 | PASS |
| biomd0000000148 | 7 | PASS | 0.3122 | 0.00501 | 32 | 0.007782 | PASS |
| biomd0000000149 | 28 | PASS | 0.5901 | 0.003888 | 28.9 | 0.008204 | PASS |
| biomd0000000150 | 4 | PASS | 0.2304 | 0.001757 | 23.7 | 0.008304 | PASS |
| biomd0000000151 | 68 | PASS | 1.024 | 0.001483 | 34.82 | 0.00777 | PASS |
| biomd0000000152 | 64 | PASS | 1.063 | 0.01117 | 34.92 | 0.01374 | PASS |
| biomd0000000153 | 75 | PASS | 1.333 | 0.007024 | 35.56 | 0.009674 | PASS |
| biomd0000000154 | 2 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "delay" of type "<class 'sbmlmath.cfunction.Delay'>" as part of a : "d) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000155 | 2 | UNSUPPORTED (amici, bngsim: SBMLException: Encountered unsupported expression "delay" of type "<class 'sbmlmath.cfunction.Delay'>" as part of a : "d) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000156 | 3 | PASS | 0.2301 | 0.0007913 | 23.43 | 0.003221 | PASS |
| biomd0000000157 | 3 | PASS | 0.4635 | 0.003307 | 26.43 | 0.009642 | PASS |
| biomd0000000158 | 3 | PASS | 0.3102 | 0.002467 | 29.35 | 0.004928 | PASS |
| biomd0000000159 | 3 | PASS | 0.2507 | 0.001432 | 24.38 | 0.007039 | PASS |
| biomd0000000160 | 25 | PASS | 0.5213 | 0.00174 | 31.36 | 0.006185 | PASS |
| biomd0000000161 | 46 | PASS | 2.195 | 0.006211 | 34.01 | 0.01113 | PASS |
| biomd0000000162 | 32 | PASS | 2.662 | 0.008421 | 33.62 | 0.01618 | PASS |
| biomd0000000163 | 16 | PASS | 0.4011 | 0.001409 | 25.32 | 0.004706 | PASS |
| biomd0000000164 | 26 | PASS | 1.847 | 0.003766 | 32.76 | 0.007271 | PASS |
| biomd0000000165 | 37 | PASS | 1.979 | 0.00575 | 34.47 | 0.009967 | PASS |
| biomd0000000166 | 3 | PASS | 0.4028 | 0.006503 | 25.61 | 0.01553 | PASS |
| biomd0000000167 | 9 | PASS | 1.357 | 0.002403 | 32.16 | 0.007153 | PASS |
| biomd0000000168 | 7 | PASS | 0.325 | 0.001124 | 27.19 | 0.006534 | PASS |
| biomd0000000169 | 11 | PASS | 0.4339 | 0.000883 | 24.6 | 0.004118 | PASS |
| biomd0000000170 | 7 | PASS | 0.3686 | 0.0009761 | 25.95 | 0.004597 | PASS |
| biomd0000000171 | 12 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000172 | 25 | PASS | 1.091 | 0.005068 | 34.74 | 0.01255 | PASS |
| biomd0000000173 | 26 | PASS | 1.622 | 0.001821 | 33.19 | 0.0083 | PASS |
| biomd0000000174 | 4 | PASS | 0.3467 | 0.0008938 | 25.59 | 0.005366 | PASS |
| biomd0000000175 | 120 | PASS | 3.436 | 0.01115 | 33.91 | 0.06556 | PASS |
| biomd0000000176 | 25 | PASS | 1.15 | 0.001416 | 33.06 | 0.007605 | PASS |
| biomd0000000177 | 28 | PASS | 1.212 | 0.003218 | 33.42 | 0.008279 | PASS |
| biomd0000000178 | 6 | PASS | 0.2706 | 0.0006278 | 27.63 | 0.003178 | PASS |
| biomd0000000179 | 7 | PASS | 1.236 | 0.00195 | 26.02 | 0.004326 | PASS |
| biomd0000000180 | 8 | PASS | 1.362 | 0.00576 | 27.91 | 0.01325 | PASS |
| biomd0000000181 | 6 | PASS | 0.4908 | 0.002047 | 27.08 | 0.01027 | PASS |
| biomd0000000182 | 37 | PASS | 1.015 | 0.003814 | 33.99 | 0.01539 | PASS |
| biomd0000000183 | 67 | PASS | 3.579 | 0.01011 | 43.97 | 0.01196 | PASS |
| biomd0000000184 | 3 | PASS | 0.4104 | 0.00266 | 27.71 | 0.01202 | PASS |
| biomd0000000185 | 8 | PASS | 0.3936 | 0.001286 | 26.95 | 0.005039 | PASS |
| biomd0000000186 | 11 | PASS | 0.4122 | 0.002379 | 28.07 | 0.006176 | PASS |
| biomd0000000187 | 11 | PASS | 0.3461 | 0.001763 | 25.2 | 0.004453 | PASS |
| biomd0000000188 | 20 | PASS | 0.3672 | 0.001764 | 34 | 0.004536 | PASS |
| biomd0000000189 | 18 | PASS | 0.3635 | 0.001675 | 32.49 | 0.004146 | PASS |
| biomd0000000190 | 11 | PASS | 0.6895 | 0.001809 | 33.99 | 0.007715 | PASS |
| biomd0000000191 | 3 | PASS | 0.4689 | 0.0018 | 31.37 | 0.009284 | PASS |
| biomd0000000192 | 13 | PASS | 0.3572 | 0.003365 | 31.71 | 0.01098 | PASS |
| biomd0000000193 | 8 | PASS | 0.3253 | 0.001443 | 27.01 | 0.003998 | PASS |
| biomd0000000194 | 5 | PASS | 0.3001 | 0.001771 | 26.59 | 0.005513 | PASS |
| biomd0000000195 | 11 | PASS | 1.261 | 0.004773 | 31.37 | 0.007739 | PASS |
| biomd0000000197 | 7 | PASS | 0.3453 | 0.0008481 | 25.82 | 0.003586 | PASS |
| biomd0000000198 | 12 | PASS | 0.34 | 0.002834 | 32.65 | 0.009636 | PASS |
| biomd0000000199 | 15 | PASS | 0.4523 | 0.001384 | 31.58 | 0.004774 | PASS |
| biomd0000000200 | 22 | PASS | 0.549 | 0.001516 | 33.11 | 0.006256 | PASS |
| biomd0000000201 | 26 | PASS | 0.7185 | 0.002184 | 32.63 | 0.006095 | PASS |
| biomd0000000202 | 9 | PASS | 0.5905 | 0.001782 | 29.75 | 0.005563 | PASS |
| biomd0000000203 | 12 | PASS | 0.4057 | 0.002177 | 31.71 | 0.0107 | PASS |
| biomd0000000204 | 12 | PASS | 0.4171 | 0.002066 | 32.52 | 0.01091 | PASS |
| biomd0000000205 | 194 | PASS | 2.695 | 0.01027 | 39.88 | 0.05053 | PASS |
| biomd0000000206 | 9 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000207 | 6 | PASS | 0.4252 | 0.0008096 | 27.61 | 0.004892 | PASS |
| biomd0000000208 | 6 | PASS | 1.193 | 0.00372 | 27.07 | 0.011 | PASS |
| biomd0000000209 | 20 | PASS | 0.4997 | 0.0008955 | 31.44 | 0.004709 | PASS |
| biomd0000000210 | 18 | PASS | 0.4776 | 0.0009259 | 28.88 | 0.005123 | PASS |
| biomd0000000211 | 27 | PASS | 1.08 | 0.004534 | 33.26 | 0.01019 | PASS |
| biomd0000000212 | 31 | PASS | 0.7825 | 0.001428 | 33.8 | 0.006672 | PASS |
| biomd0000000213 | 14 | PASS | 0.4737 | 0.002234 | 32.11 | 0.01063 | PASS |
| biomd0000000214 | 16 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000215 | 7 | PASS | 0.364 | 0.001479 | 25.6 | 0.00665 | PASS |
| biomd0000000216 | 6 | PASS | 0.4269 | 0.002137 | 26.48 | 0.009003 | PASS |
| biomd0000000217 | 22 | PASS | 1.835 | 0.00249 | 40.2 | 0.01406 | PASS |
| biomd0000000218 | 13 | PASS | 0.6977 | 0.001739 | 33.41 | 0.005559 | PASS |
| biomd0000000219 | 13 | PASS | 0.6965 | 0.001987 | 32.95 | 0.006052 | PASS |
| biomd0000000220 | 58 | PASS | 0.7732 | 0.001004 | 31.82 | 0.006311 | PASS |
| biomd0000000221 | 12 | PASS | 0.5725 | 0.001813 | 30.94 | 0.005897 | PASS |
| biomd0000000222 | 12 | PASS | 0.5935 | 0.001783 | 31.95 | 0.005674 | PASS |
| biomd0000000223 | 86 | PASS | 2.089 | 0.003068 | 38.56 | 0.01187 | PASS |
| biomd0000000224 | 4 | PASS | 0.3168 | 0.002298 | 26.07 | 0.01064 | PASS |
| biomd0000000225 | 5 | PASS | 1.614 | 0.002987 | 30.92 | 0.01093 | PASS |
| biomd0000000226 | 24 | PASS | 0.4632 | 0.0007024 | 30.92 | 0.005066 | PASS |
| biomd0000000227 | 60 | PASS | 0.8133 | 0.002777 | 32.07 | 0.008139 | PASS |
| biomd0000000228 | 9 | PASS | 0.4562 | 0.001066 | 25.2 | 0.006337 | PASS |
| biomd0000000229 | 7 | PASS | 0.3862 | 0.001923 | 26.05 | 0.009303 | PASS |
| biomd0000000230 | 26 | PASS | 0.5466 | 0.002005 | 31.35 | 0.01345 | PASS |
| biomd0000000231 | 6 | PASS | 0.313 | 0.0007807 | 28.48 | 0.003871 | PASS |
| biomd0000000232 | 14 | PASS | 0.5392 | 0.003602 | 31.51 | 0.01114 | PASS |
| biomd0000000233 | 4 | PASS | 0.2861 | 0.002156 | 31.73 | 0.009039 | PASS |
| biomd0000000234 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000235 | 622 | PASS | 12.42 | 0.08801 | 106.6 | 1.145 | PASS |
| biomd0000000236 | 7 | PASS | 1.613 | 0.002833 | 30.07 | 0.01114 | PASS |
| biomd0000000237 | 26 | PASS | 1.764 | 0.004982 | 33.54 | 0.01461 | PASS |
| biomd0000000238 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000239 | 59 | PASS | 4.205 | 0.004053 | 33.95 | 0.009525 | PASS |
| biomd0000000240 | 6 | PASS | 0.3596 | 0.001484 | 28.51 | 0.0123 | PASS |
| biomd0000000241 | 5 | PASS | 0.2682 | 0.00352 | 27.36 | 0.006745 | PASS |
| biomd0000000242 | 6 | PASS | 0.4679 | 0.001477 | 25.56 | 0.006806 | PASS |
| biomd0000000243 | 23 | PASS | 0.382 | 0.001925 | 27.29 | 0.005827 | PASS |
| biomd0000000244 | 47 | PASS | 2.802 | 0.008023 | 35.08 | 0.02514 | PASS |
| biomd0000000245 | 11 | PASS | 0.6955 | 0.002896 | 35.95 | 0.01283 | PASS |
| biomd0000000246 | 29 | PASS | 1.839 | 0.008437 | 65.33 | 0.01242 | PASS |
| biomd0000000247 | 31 | PASS | 2.515 | 0.01221 | 45.35 | 0.01639 | PASS |
| biomd0000000248 | 9 | PASS | 2.111 | 0.003151 | 35.07 | 0.0066 | PASS |
| biomd0000000249 | 9 | PASS | 0.4673 | 0.004572 | 30.67 | 0.0116 | PASS |
| biomd0000000250 | 49 | PASS | 1.266 | 0.0018 | 34.67 | 0.01303 | PASS |
| biomd0000000251 | 10 | PASS | 0.4071 | 0.002357 | 27.43 | 0.009249 | PASS |
| biomd0000000252 | 4 | PASS | 0.2567 | 0.002982 | 22.46 | 0.006726 | PASS |
| biomd0000000253 | 6 | PASS | 0.4275 | 0.001708 | 32.59 | 0.005847 | PASS |
| biomd0000000254 | 4 | PASS | 0.2799 | 0.001499 | 24.28 | 0.008698 | PASS |
| biomd0000000255 | 504 | PASS | 29.66 | 0.02673 | 92.61 | 0.07026 | PASS |
| biomd0000000256 | 27 | PASS | 1.723 | 0.005451 | 29.38 | 0.01036 | PASS |
| biomd0000000257 | 11 | PASS | 0.3829 | 0.001192 | 31.88 | 0.004743 | PASS |
| biomd0000000258 | 3 | PASS | 0.3366 | 0.001681 | 25.93 | 0.008557 | PASS |
| biomd0000000259 | 17 | PASS | 0.3732 | 0.001258 | 26.5 | 0.004683 | PASS |
| biomd0000000260 | 17 | PASS | 0.3846 | 0.001249 | 25.73 | 0.004803 | PASS |
| biomd0000000261 | 17 | PASS | 0.3964 | 0.002207 | 25.25 | 0.008952 | PASS |
| biomd0000000262 | 11 | PASS | 1.595 | 0.001582 | 31.39 | 0.004343 | PASS |
| biomd0000000263 | 11 | PASS | 1.484 | 0.002136 | 33.25 | 0.006493 | PASS |
| biomd0000000264 | 14 | PASS | 1.61 | 0.0024 | 32.99 | 0.006586 | PASS |
| biomd0000000265 | 23 | PASS | 0.8469 | 0.0146 | 29.14 | 0.01574 | PASS |
| biomd0000000266 | 8 | PASS | 1.857 | 0.00174 | 31.81 | 0.02024 | PASS |
| biomd0000000267 | 4 | PASS | 0.2798 | 0.001213 | 26.57 | 0.007057 | PASS |
| biomd0000000268 | 44 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000269 | 18 | PASS | 0.4799 | 0.002723 | 30.7 | 0.01143 | PASS |
| biomd0000000270 | 33 | PASS | 0.4997 | 0.00273 | 32.73 | 0.00837 | PASS |
| biomd0000000271 | 6 | PASS | 0.3639 | 0.001666 | 25.5 | 0.00901 | PASS |
| biomd0000000272 | 6 | PASS | 0.2454 | 0.001438 | 25.07 | 0.008719 | PASS |
| biomd0000000273 | 19 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000274 | 3 | PASS | 0.2474 | 0.0005364 | 22.39 | 0.003196 | PASS |
| biomd0000000275 | 5 | PASS | 0.3154 | 0.001054 | 26.22 | 0.003626 | PASS |
| biomd0000000276 | 3 | PASS | 1.525 | 0.001626 | 26.57 | 0.004154 | PASS |
| biomd0000000277 | 3 | PASS | 1.6 | 0.001501 | 26.81 | 0.00381 | PASS |
| biomd0000000278 | 3 | PASS | 1.382 | 0.004644 | 29.87 | 0.01003 | PASS |
| biomd0000000279 | 3 | PASS | 1.389 | 0.002727 | 28.76 | 0.004526 | PASS |
| biomd0000000280 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000281 | 32 | PASS | 0.512 | 0.003408 | 30.37 | 0.007984 | PASS |
| biomd0000000282 | 6 | PASS | 0.274 | 0.002342 | 31.14 | 0.009735 | PASS |
| biomd0000000283 | 4 | PASS | 0.2389 | 0.0007578 | 24.02 | 0.003555 | PASS |
| biomd0000000284 | 9 | PASS | 0.46 | 0.0009365 | 31.4 | 0.003707 | PASS |
| biomd0000000285 | 27 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000286 | 59 | PASS | 1.931 | 0.00492 | 32.77 | 0.0121 | PASS |
| biomd0000000287 | 23 | PASS | 0.3909 | 0.001808 | 32.44 | 0.00515 | PASS |
| biomd0000000288 | 19 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -10) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000289 | 5 | PASS | 0.2792 | 0.001604 | 31.17 | 0.0079 | PASS |
| biomd0000000290 | 5 | PASS | 0.3229 | 0.002055 | 31.08 | 0.009652 | PASS |
| biomd0000000291 | 10 | PASS | 0.461 | 0.002161 | 32.13 | 0.009105 | PASS |
| biomd0000000292 | 6 | PASS | 0.3072 | 0.0007449 | 31.45 | 0.003214 | PASS |
| biomd0000000293 | 136 | PASS | 3.717 | 0.005214 | 42.52 | 0.02443 | PASS |
| biomd0000000294 | 11 | PASS | 0.552 | 0.00296 | 30.99 | 0.006888 | PASS |
| biomd0000000295 | 5 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000296 | 7 | PASS | 0.3671 | 0.0008133 | 31.35 | 0.003788 | PASS |
| biomd0000000297 | 19 | PASS | 0.7636 | 0.01191 | 28.96 | 0.01035 | PASS |
| biomd0000000298 | 10 | PASS | 0.4282 | 0.002449 | 27.71 | 0.01123 | PASS |
| biomd0000000299 | 3 | PASS | 0.315 | 0.002098 | 26.76 | 0.009048 | PASS |
| biomd0000000300 | 16 | PASS | 0.7523 | 0.003189 | 35.07 | 0.01236 | PASS |
| biomd0000000301 | 8 | PASS | 1.31 | 0.006994 | 29.79 | 0.01084 | PASS |
| biomd0000000302 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000303 | 42 | PASS | 0.8233 | 0.00138 | 31.39 | 0.006339 | PASS |
| biomd0000000304 | 5 | PASS | 0.5044 | 0.001384 | 28.87 | 0.01072 | PASS |
| biomd0000000305 | 9 | PASS | 0.4058 | 0.0009111 | 33.3 | 0.004265 | PASS |
| biomd0000000306 | 5 | PASS | 0.3535 | 0.0006248 | 31.77 | 0.003031 | PASS |
| biomd0000000307 | 5 | PASS | 0.32 | 0.001574 | 29.47 | 0.008074 | PASS |
| biomd0000000308 | 6 | PASS | 0.3112 | 0.001455 | 30.16 | 0.007919 | PASS |
| biomd0000000309 | 4 | PASS | 0.333 | 0.002536 | 32.28 | 0.00933 | PASS |
| biomd0000000310 | 4 | PASS | 0.3379 | 0.000715 | 30.82 | 0.002953 | PASS |
| biomd0000000311 | 4 | PASS | 0.3437 | 0.001505 | 30.5 | 0.007501 | PASS |
| biomd0000000312 | 3 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000313 | 16 | PASS | 0.3454 | 0.001855 | 32.19 | 0.006456 | PASS |
| biomd0000000314 | 12 | PASS | 0.326 | 0.001025 | 31.79 | 0.003831 | PASS |
| biomd0000000315 | 20 | PASS | 0.4816 | 0.003167 | 30.83 | 0.01012 | PASS |
| biomd0000000316 | 3 | PASS | 1.274 | 0.003453 | 25.34 | 0.003827 | PASS |
| biomd0000000317 | 4 | PASS | 1.201 | 0.004404 | 28.56 | 0.007088 | PASS |
| biomd0000000318 | 7 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000319 | 3 | PASS | 0.2908 | 0.001486 | 25.3 | 0.008377 | PASS |
| biomd0000000320 | 9 | PASS | 0.3939 | 0.002132 | 27.19 | 0.007057 | PASS |
| biomd0000000321 | 3 | PASS | 0.3365 | 0.002281 | 28.55 | 0.009011 | PASS |
| biomd0000000322 | 4 | PASS | 0.3324 | 0.000769 | 25.97 | 0.003858 | PASS |
| biomd0000000323 | 3 | PASS | 0.3317 | 0.002529 | 25.68 | 0.01033 | PASS |
| biomd0000000324 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000325 | 6 | PASS | 0.3376 | 0.001466 | 31.89 | 0.009086 | PASS |
| biomd0000000326 | 71 | PASS | 2.493 | 0.005832 | 33.02 | 0.009326 | PASS |
| biomd0000000327 | 8 | REFERENCE_FAILED (amici: CalledProcessError: Command '['/vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.21.0/.pixi/envs/default/) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000328 | 18 | PASS | 0.549 | 0.001228 | 27.87 | 0.004867 | PASS |
| biomd0000000329 | 3 | PASS | 0.3324 | 0.002038 | 25.62 | 0.005307 | PASS |
| biomd0000000330 | 5 | PASS | 0.3476 | 0.0009604 | 21.4 | 0.004241 | PASS |
| biomd0000000331 | 7 | PASS | 0.4019 | 0.003795 | 24.89 | 0.01184 | PASS |
| biomd0000000332 | 78 | PASS | 1.488 | 0.003017 | 33.9 | 0.01059 | PASS |
| biomd0000000333 | 54 | PASS | 0.9717 | 0.002169 | 28.4 | 0.008141 | PASS |
| biomd0000000334 | 74 | PASS | 1.363 | 0.003245 | 33.59 | 0.01043 | PASS |
| biomd0000000335 | 34 | PASS | 0.5351 | 0.002078 | 26.7 | 0.01209 | PASS |
| biomd0000000336 | 18 | PASS | 1.574 | 0.004916 | 25.97 | 0.009158 | PASS |
| biomd0000000337 | 3 | PASS | 0.2716 | 0.001209 | 26.03 | 0.003528 | PASS |
| biomd0000000338 | 54 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000339 | 54 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000340 | 54 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000341 | 3 | PASS | 0.2475 | 0.001019 | 22.96 | 0.005761 | PASS |
| biomd0000000342 | 21 | PASS | 1.574 | 0.003731 | 29.8 | 0.006923 | PASS |
| biomd0000000343 | 26 | PASS | 0.3476 | 0.003822 | 26.78 | 0.005634 | PASS |
| biomd0000000344 | 54 | PASS | 1.488 | 0.005673 | 34.71 | 0.008002 | PASS |
| biomd0000000345 | 13 | PASS | 0.4913 | 0.00276 | 32.95 | 0.01058 | PASS |
| biomd0000000346 | 2 | PASS | 0.2312 | 0.0009696 | 22.08 | 0.003879 | PASS |
| biomd0000000347 | 26 | PASS | 0.5946 | 0.001803 | 30.83 | 0.004613 | PASS |
| biomd0000000348 | 7 | PASS | 1.303 | 0.0007786 | 29.94 | 0.007364 | PASS |
| biomd0000000349 | 7 | PASS | 1.058 | 0.0007555 | 29.78 | 0.007011 | PASS |
| biomd0000000350 | 14 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000351 | 6 | PASS | 1.385 | 0.002561 | 28.97 | 0.006693 | PASS |
| biomd0000000352 | 6 | PASS | 1.381 | 0.000875 | 26.4 | 0.004971 | PASS |
| biomd0000000353 | 28 | REFERENCE_FAILED (amici: CalledProcessError: Command '['/vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.21.0/.pixi/envs/default/) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000354 | 6 | PASS | 0.4664 | 0.001551 | 31.05 | 0.007662 | PASS |
| biomd0000000355 | 9 | PASS | 0.5074 | 0.001715 | 30.87 | 0.009252 | PASS |
| biomd0000000356 | 32 | PASS | 2.566 | 0.001607 | 30.11 | 0.006849 | PASS |
| biomd0000000357 | 9 | PASS | 0.3094 | 0.0009351 | 26.95 | 0.004159 | PASS |
| biomd0000000358 | 12 | PASS | 0.3385 | 0.002611 | 32.01 | 0.006227 | PASS |
| biomd0000000359 | 9 | PASS | 0.3615 | 0.003359 | 26.33 | 0.01249 | PASS |
| biomd0000000360 | 9 | PASS | 0.3145 | 0.003244 | 27.3 | 0.0166 | PASS |
| biomd0000000361 | 8 | PASS | 0.2598 | 0.002826 | 24.98 | 0.009579 | PASS |
| biomd0000000362 | 34 | PASS | 0.5482 | 0.001096 | 27.03 | 0.00522 | PASS |
| biomd0000000363 | 4 | PASS | 0.2539 | 0.001298 | 26.13 | 0.008496 | PASS |
| biomd0000000364 | 14 | PASS | 0.3469 | 0.002385 | 30.5 | 0.01048 | PASS |
| biomd0000000365 | 30 | PASS | 0.5408 | 0.001579 | 25.81 | 0.004788 | PASS |
| biomd0000000366 | 12 | PASS | 0.341 | 0.002368 | 31.07 | 0.01022 | PASS |
| biomd0000000367 | 3 | PASS | 0.247 | 0.0006275 | 22.6 | 0.003177 | PASS |
| biomd0000000368 | 8 | PASS | 0.3026 | 0.0007981 | 23.87 | 0.005357 | PASS |
| biomd0000000369 | 7 | PASS | 0.3257 | 0.002815 | 24.52 | 0.009959 | PASS |
| biomd0000000370 | 32 | REFERENCE_FAILED (amici: CalledProcessError: Command '['/vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.21.0/.pixi/envs/default/) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000371 | 3 | PASS | 0.3332 | 0.001454 | 28.89 | 0.00894 | PASS |
| biomd0000000372 | 6 | PASS | 1.377 | 0.0006093 | 25.83 | 0.003909 | PASS |
| biomd0000000373 | 7 | DIFF: unattributed (no check decided) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000374 | 5 | DIFF: both wrong (tight tolerance) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000375 | 5 | DIFF: both wrong (tight tolerance) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000376 | 11 | DIFF: unattributed (no check decided) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000377 | 4 | PASS | 0.3634 | 0.02589 | 28.17 | 0.03743 | PASS |
| biomd0000000378 | 6 | PASS | 0.5832 | 0.02234 | 29.95 | 0.03669 | PASS |
| biomd0000000379 | 12 | PASS | 2.127 | 0.001712 | 28.45 | 0.007601 | PASS |
| biomd0000000380 | 16 | PASS | 1.524 | 0.0008861 | 31.42 | 0.005691 | PASS |
| biomd0000000381 | 5 | PASS | 0.324 | 0.003257 | 24.7 | 0.01201 | PASS |
| biomd0000000382 | 6 | PASS | 1.194 | 0.0006039 | 24.63 | 0.00375 | PASS |
| biomd0000000383 | 6 | PASS | 1.665 | 0.00192 | 32.38 | 0.003749 | PASS |
| biomd0000000384 | 6 | PASS | 1.616 | 0.004387 | 30.69 | 0.009293 | PASS |
| biomd0000000385 | 6 | PASS | 2.519 | 0.03706 | 219.2 | 0.003644 | PASS |
| biomd0000000386 | 6 | PASS | 5.812 | 0.01098 | 35.23 | 0.003477 | PASS |
| biomd0000000387 | 7 | PASS | 2.535 | 0.0039 | 30.86 | 0.00382 | PASS |
| biomd0000000388 | 8 | PASS | 0.4041 | 0.002537 | 32.77 | 0.008753 | PASS |
| biomd0000000389 | 22 | PASS | 0.4404 | 0.003242 | 32.31 | 0.01221 | PASS |
| biomd0000000390 | 11 | PASS | 0.5886 | 0.002985 | 31.96 | 0.0105 | PASS |
| biomd0000000391 | 22 | PASS | 1.977 | 0.007116 | 32.3 | 0.01078 | PASS |
| biomd0000000392 | 53 | PASS | 3.363 | 0.007002 | 37.12 | 0.01089 | PASS |
| biomd0000000393 | 58 | PASS | 6.331 | 0.01112 | 35.2 | 0.01293 | PASS |
| biomd0000000394 | 23 | PASS | 0.6758 | 0.001384 | 32.82 | 0.005145 | PASS |
| biomd0000000395 | 23 | PASS | 0.3817 | 0.001356 | 29.89 | 0.005287 | PASS |
| biomd0000000396 | 36 | PASS | 0.8838 | 0.002274 | 34.29 | 0.01593 | PASS |
| biomd0000000397 | 50 | PASS | 0.6839 | 0.002097 | 33.59 | 0.007813 | PASS |
| biomd0000000398 | 27 | PASS | 0.597 | 0.003125 | 32.38 | 0.01212 | PASS |
| biomd0000000399 | 100 | PASS | 3.348 | 0.02287 | 35.56 | 0.03463 | PASS |
| biomd0000000400 | 13 | PASS | 1.785 | 0.001723 | 29.21 | 0.00459 | PASS |
| biomd0000000401 | 3 | PASS | 1.456 | 0.002609 | 29.58 | 0.00468 | PASS |
| biomd0000000402 | 4 | PASS | 1.546 | 0.002821 | 27.97 | 0.004581 | PASS |
| biomd0000000403 | 4 | PASS | 1.493 | 0.003037 | 30.13 | 0.005084 | PASS |
| biomd0000000404 | 29 | PASS | 0.7763 | 0.004606 | 33.44 | 0.006271 | PASS |
| biomd0000000405 | 6 | PASS | 0.3062 | 0.001784 | 30.62 | 0.004866 | PASS |
| biomd0000000406 | 49 | PASS | 2.045 | 0.002775 | 34.84 | 0.01082 | PASS |
| biomd0000000407 | 47 | PASS | 0.7948 | 0.001353 | 28.81 | 0.009509 | PASS |
| biomd0000000408 | 10 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000409 | 24 | PASS | 0.6939 | 0.001902 | 31.54 | 0.004417 | PASS |
| biomd0000000410 | 53 | PASS | 1.195 | 0.001293 | 28.39 | 0.00812 | PASS |
| biomd0000000411 | 10 | PASS | 1.742 | 0.005041 | 30.49 | 0.01219 | PASS |
| biomd0000000412 | 79 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000413 | 5 | PASS | 0.2822 | 0.001221 | 25.82 | 0.006737 | PASS |
| biomd0000000414 | 1 | PASS | 0.25 | 0.001205 | 26.07 | 0.007803 | PASS |
| biomd0000000415 | 10 | PASS | 0.3608 | 0.001675 | 27.48 | 0.00933 | PASS |
| biomd0000000416 | 32 | PASS | 0.9021 | 0.005374 | 29.86 | 0.007446 | PASS |
| biomd0000000417 | 1 | PASS | 0.3124 | 0.001325 | 26.75 | 0.008212 | PASS |
| biomd0000000418 | 1 | PASS | 0.5085 | 0.00133 | 27.15 | 0.008543 | PASS |
| biomd0000000419 | 3 | PASS | 1.387 | 0.001377 | 26.1 | 0.008878 | PASS |
| biomd0000000420 | 2 | PASS | 0.688 | 0.00132 | 27.29 | 0.008395 | PASS |
| biomd0000000421 | 2 | PASS | 0.7146 | 0.001334 | 26.15 | 0.008665 | PASS |
| biomd0000000422 | 37 | PASS | 0.5414 | 0.003741 | 32.21 | 0.007748 | PASS |
| biomd0000000423 | 9 | PASS | 0.4325 | 0.001352 | 26.34 | 0.004508 | PASS |
| biomd0000000424 | 55 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000425 | 1 | PASS | 0.2811 | 0.001529 | 25.72 | 0.007907 | PASS |
| biomd0000000426 | 34 | PASS | 2.207 | 0.006726 | 39.87 | 0.01852 | PASS |
| biomd0000000427 | 21 | PASS | 0.8182 | 0.002914 | 31.75 | 0.007801 | PASS |
| biomd0000000428 | 31 | PASS | 1.25 | 0.004951 | 35.31 | 0.009895 | PASS |
| biomd0000000429 | 15 | REFERENCE_FAILED (amici: RuntimeError: UNSUPPORTED: the harness cannot read species_13's concentration from AMICI's amount: its compartment compa) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000430 | 27 | PASS | 0.4908 | 0.001913 | 26.93 | 0.008486 | PASS |
| biomd0000000431 | 27 | PASS | 0.4685 | 0.001606 | 27.52 | 0.006223 | PASS |
| biomd0000000432 | 11 | PASS | 0.7351 | 0.00117 | 32 | 0.005675 | PASS |
| biomd0000000433 | 11 | PASS | 0.7559 | 0.002056 | 33.25 | 0.01041 | PASS |
| biomd0000000434 | 34 | PASS | 0.5952 | 0.001678 | 32.15 | 0.006532 | PASS |
| biomd0000000435 | 4 | PASS | 0.4353 | 0.002536 | 25.73 | 0.01246 | PASS |
| biomd0000000436 | 13 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000437 | 61 | REFERENCE_FAILED (amici: SBMLException: AMICI does not support SBML elements or measurement channels with ID `time`. This can be fixed by renamin) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000438 | 10 | PASS | 0.3974 | 0.001667 | 26.58 | 0.006412 | PASS |
| biomd0000000439 | 20 | PASS | 0.3548 | 0.004923 | 26.62 | 0.006751 | PASS |
| biomd0000000440 | 11 | PASS | 0.5157 | 0.0008394 | 31.95 | 0.004249 | PASS |
| biomd0000000441 | 11 | PASS | 0.4931 | 0.001983 | 32.31 | 0.01028 | PASS |
| biomd0000000442 | 13 | PASS | 0.5523 | 0.002054 | 32.15 | 0.01071 | PASS |
| biomd0000000443 | 19 | PASS | 0.6323 | 0.002712 | 32.65 | 0.01188 | PASS |
| biomd0000000444 | 18 | PASS | 0.6493 | 0.0013 | 32.52 | 0.005632 | PASS |
| biomd0000000445 | 32 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000446 | 27 | PASS | 1.777 | 0.01037 | 30.76 | 0.01555 | PASS |
| biomd0000000447 | 13 | PASS | 0.4461 | 0.0007015 | 26.83 | 0.003955 | PASS |
| biomd0000000448 | 27 | PASS | 0.552 | 0.002792 | 25.49 | 0.00921 | PASS |
| biomd0000000449 | 27 | PASS | 0.5779 | 0.00295 | 27.19 | 0.008063 | PASS |
| biomd0000000450 | 53 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000451 | 94 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -4) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000452 | 109 | PASS | 1.658 | 0.003502 | 33.02 | 0.0123 | PASS |
| biomd0000000453 | 109 | PASS | 1.669 | 0.005377 | 32.87 | 0.01778 | PASS |
| biomd0000000454 | 8 | PASS | 0.5034 | 0.001174 | 32.36 | 0.007888 | PASS |
| biomd0000000455 | 9 | PASS | 0.4141 | 0.0009086 | 33.58 | 0.006563 | PASS |
| biomd0000000456 | 11 | PASS | 0.3383 | 0.0004892 | 31.42 | 0.003208 | PASS |
| biomd0000000457 | 166 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000458 | 7 | PASS | 0.3665 | 0.002478 | 32.71 | 0.01008 | PASS |
| biomd0000000459 | 4 | PASS | 0.3165 | 0.001853 | 31.47 | 0.009025 | PASS |
| biomd0000000460 | 4 | PASS | 0.2889 | 0.0007769 | 30.98 | 0.00334 | PASS |
| biomd0000000461 | 4 | PASS | 0.3306 | 0.002506 | 30.92 | 0.0098 | PASS |
| biomd0000000462 | 6 | PASS | 0.3434 | 0.0004943 | 30.78 | 0.003367 | PASS |
| biomd0000000463 | 39 | PASS | 0.822 | 0.01365 | 29.17 | 0.02589 | PASS |
| biomd0000000464 | 14 | PASS | 0.4321 | 0.001699 | 31.73 | 0.008501 | PASS |
| biomd0000000465 | 16 | PASS | 0.3947 | 0.00294 | 30.99 | 0.01221 | PASS |
| biomd0000000466 | 34 | PASS | 0.5642 | 0.008489 | 30.85 | 0.01289 | PASS |
| biomd0000000467 | 20 | PASS | 0.4954 | 0.001119 | 33.96 | 0.004644 | PASS |
| biomd0000000468 | 79 | PASS | 0.9413 | 0.02387 | 30.42 | 0.03424 | PASS |
| biomd0000000469 | 786 | PASS | 50.31 | 0.08476 | 321.7 | 0.155 | PASS |
| biomd0000000470 | 786 | PASS | 53.13 | 0.05827 | 399.1 | 0.1252 | PASS |
| biomd0000000471 | 657 | PASS | 51.25 | 0.05834 | 178.7 | 2.055 | PASS |
| biomd0000000472 | 657 | PASS | 37.17 | 0.04188 | 244.4 | 2.069 | PASS |
| biomd0000000473 | 713 | PASS | 38.98 | 0.04655 | 259.6 | 2.457 | PASS |
| biomd0000000474 | 133 | DIFF: amici wrong (third engine roadrunner) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000475 | 23 | PASS | 0.4559 | 0.00249 | 28.12 | 0.005993 | PASS |
| biomd0000000476 | 16 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000477 | 43 | PASS | 0.6957 | 0.002632 | 27.29 | 0.005608 | PASS |
| biomd0000000478 | 33 | PASS | 0.4983 | 0.004747 | 32.6 | 0.01334 | PASS |
| biomd0000000479 | 28 | PASS | 0.5231 | 0.006824 | 25.99 | 0.008134 | PASS |
| biomd0000000480 | 41 | PASS | 2.02 | 0.01158 | 39.92 | 0.01674 | PASS |
| biomd0000000481 | 42 | PASS | 2.02 | 0.004575 | 33.9 | 0.01224 | PASS |
| biomd0000000482 | 23 | PASS | 0.5807 | 0.003172 | 27.32 | 0.0135 | PASS |
| biomd0000000483 | 8 | PASS | 0.2774 | 0.0005353 | 23.53 | 0.003585 | PASS |
| biomd0000000484 | 2 | PASS | 0.23 | 0.001251 | 23.68 | 0.008195 | PASS |
| biomd0000000485 | 2 | PASS | 0.2776 | 0.00125 | 24.77 | 0.006476 | PASS |
| biomd0000000486 | 2 | PASS | 0.1909 | 0.0004133 | 23.21 | 0.002804 | PASS |
| biomd0000000487 | 6 | PASS | 0.2446 | 0.001054 | 24.88 | 0.007885 | PASS |
| biomd0000000488 | 69 | PASS | 1.203 | 0.003942 | 36.13 | 0.009199 | PASS |
| biomd0000000489 | 53 | PASS | 0.8233 | 0.001546 | 33.77 | 0.01128 | PASS |
| biomd0000000490 | 33 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000491 | 57 | PASS | 0.9773 | 0.001693 | 28.96 | 0.007769 | PASS |
| biomd0000000492 | 52 | PASS | 0.9595 | 0.001619 | 28.88 | 0.0086 | PASS |
| biomd0000000493 | 3 | REFERENCE_FAILED (amici: SBMLException: Events with execution delays are currently not supported in AMICI.) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000494 | 80 | PASS | 1.856 | 0.008962 | 37.16 | 0.0216 | PASS |
| biomd0000000495 | 11 | PASS | 0.4322 | 0.0009076 | 32.05 | 0.005877 | PASS |
| biomd0000000496 | 295 | PASS | 36.14 | 0.06309 | 164.5 | 0.1715 | PASS |
| biomd0000000497 | 295 | PASS | 36.05 | 0.07483 | 164.5 | 0.4601 | PASS |
| biomd0000000499 | 26 | PASS | 0.6026 | 0.002133 | 34.21 | 0.006898 | PASS |
| biomd0000000502 | 21 | PASS | 1.812 | 0.002173 | 32.62 | 0.005195 | PASS |
| biomd0000000503 | 76 | PASS | 2.264 | 0.009088 | 41.96 | 0.04155 | PASS |
| biomd0000000504 | 75 | PASS | 1.056 | 0.001336 | 32.52 | 0.009142 | PASS |
| biomd0000000505 | 54 | PASS | 19.01 | 0.0162 | 62.6 | 0.02997 | PASS |
| biomd0000000506 | 54 | PASS | 18.93 | 0.01608 | 63.01 | 0.06864 | PASS |
| biomd0000000507 | 3 | PASS | 0.3437 | 0.001607 | 31.63 | 0.007218 | PASS |
| biomd0000000508 | 16 | PASS | 1.69 | 0.00254 | 27.21 | 0.005826 | PASS |
| biomd0000000509 | 16 | PASS | 1.676 | 0.003153 | 27.37 | 0.006787 | PASS |
| biomd0000000510 | 47 | PASS | 1.861 | 0.00764 | 38.55 | 0.01489 | PASS |
| biomd0000000511 | 46 | PASS | 1.859 | 0.007929 | 37.09 | 0.01489 | PASS |
| biomd0000000512 | 39 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000513 | 31 | PASS | 1.267 | 0.00491 | 34.84 | 0.01026 | PASS |
| biomd0000000514 | 46 | PASS | 1.772 | 0.008074 | 37.09 | 0.01484 | PASS |
| biomd0000000515 | 51 | PASS | 2.111 | 0.008135 | 36.03 | 0.01538 | PASS |
| biomd0000000516 | 50 | PASS | 2.145 | 0.007868 | 37.67 | 0.0231 | PASS |
| biomd0000000517 | 4 | PASS | 0.3901 | 0.0008903 | 25.6 | 0.005131 | PASS |
| biomd0000000518 | 4 | PASS | 0.3758 | 0.00112 | 27.51 | 0.008189 | PASS |
| biomd0000000519 | 3 | PASS | 0.2939 | 0.001103 | 28.75 | 0.007842 | PASS |
| biomd0000000520 | 3 | PASS | 0.2572 | 0.0007986 | 24.32 | 0.006795 | PASS |
| biomd0000000521 | 4 | PASS | 0.2942 | 0.001541 | 26.9 | 0.00869 | PASS |
| biomd0000000522 | 16 | PASS | 0.46 | 0.001542 | 29.95 | 0.008372 | PASS |
| biomd0000000523 | 18 | PASS | 0.4115 | 0.0009222 | 31.47 | 0.00479 | PASS |
| biomd0000000524 | 18 | PASS | 0.3748 | 0.001784 | 31.57 | 0.01074 | PASS |
| biomd0000000525 | 18 | PASS | 0.4445 | 0.000894 | 31.78 | 0.004488 | PASS |
| biomd0000000526 | 18 | PASS | 0.4628 | 0.001068 | 30.13 | 0.006634 | PASS |
| biomd0000000527 | 1 | PASS | 1.453 | 0.005019 | 23.92 | 0.009606 | PASS |
| biomd0000000528 | 13 | PASS | 1.319 | 0.0009735 | 29.13 | 0.005233 | PASS |
| biomd0000000529 | 13 | PASS | 1.471 | 0.001233 | 30.96 | 0.005818 | PASS |
| biomd0000000530 | 10 | PASS | 0.3456 | 0.0008381 | 30.79 | 0.003831 | PASS |
| biomd0000000533 | 11 | PASS | 0.3172 | 0.003212 | 25.79 | 0.0104 | PASS |
| biomd0000000534 | 41 | PASS | 1.077 | 0.009247 | 30.6 | 0.00892 | PASS |
| biomd0000000535 | 42 | PASS | 1.084 | 0.01129 | 29.37 | 0.01115 | PASS |
| biomd0000000536 | 39 | PASS | 1.014 | 0.004126 | 33.33 | 0.005422 | PASS |
| biomd0000000537 | 44 | PASS | 1.125 | 0.01044 | 29.35 | 0.01506 | PASS |
| biomd0000000538 | 3 | PASS | 0.2896 | 0.001744 | 23.96 | 0.008372 | PASS |
| biomd0000000539 | 6 | PASS | 0.2839 | 0.01094 | 26.08 | 0.01865 | PASS |
| biomd0000000540 | 22 | PASS | 0.3969 | 0.003113 | 31.46 | 0.005153 | PASS |
| biomd0000000541 | 37 | PASS | 0.5822 | 0.005336 | 34.43 | 0.009062 | PASS |
| biomd0000000542 | 45 | PASS | 1.192 | 0.004918 | 28.99 | 0.01214 | PASS |
| biomd0000000543 | 111 | PASS | 1.774 | 0.003119 | 36.7 | 0.01259 | PASS |
| biomd0000000544 | 108 | PASS | 1.646 | 0.003044 | 36.26 | 0.01158 | PASS |
| biomd0000000545 | 14 | PASS | 0.4139 | 0.005236 | 30.77 | 0.01165 | PASS |
| biomd0000000546 | 3 | PASS | 0.2684 | 0.001887 | 24.38 | 0.002748 | PASS |
| biomd0000000547 | 12 | REFERENCE_FAILED (amici: CalledProcessError: Command '['/vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.21.0/.pixi/envs/default/) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000548 | 3 | PASS | 0.2632 | 0.003153 | 24.74 | 0.007426 | PASS |
| biomd0000000549 | 2 | PASS | 0.2935 | 0.00124 | 25.16 | 0.006937 | PASS |
| biomd0000000550 | 2 | PASS | 0.2619 | 0.0004469 | 22.02 | 0.002729 | PASS |
| biomd0000000551 | 2 | PASS | 1.548 | 0.002128 | 24.74 | 0.00441 | PASS |
| biomd0000000552 | 3 | PASS | 0.26 | 0.002118 | 23.88 | 0.008292 | PASS |
| biomd0000000553 | 3 | PASS | 0.2599 | 0.001712 | 25.12 | 0.007206 | PASS |
| biomd0000000554 | 51 | PASS | 4.489 | 0.01505 | 37.41 | 0.01519 | PASS |
| biomd0000000556 | 6 | PASS | 0.4486 | 0.0008689 | 27.36 | 0.0008058 | PASS |
| biomd0000000557 | 25 | PASS | 1.906 | 0.00566 | 30 | 0.01006 | PASS |
| biomd0000000558 | 2 | PASS | 1.383 | 0.002583 | 27.73 | 0.005699 | PASS |
| biomd0000000559 | 90 | PASS | 1.382 | 0.004312 | 30.86 | 0.01468 | PASS |
| biomd0000000560 | 65 | PASS | 0.9661 | 0.001855 | 33.51 | 0.008945 | PASS |
| biomd0000000563 | 10 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000564 | 19 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000565 | 26 | PASS | 1.325 | 0.005406 | 28.05 | 0.01142 | PASS |
| biomd0000000566 | 2 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000567 | 2 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000568 | 39 | PASS | 3.261 | 0.03209 | 31.45 | 0.02789 | PASS |
| biomd0000000569 | 21 | PASS | 0.7541 | 0.001564 | 28.18 | 0.006308 | PASS |
| biomd0000000570 | 20 | DIFF: unattributed (checks disagree: third engine roadrunner -> bngsim; third engine copasi -> amici) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000571 | 76 | PASS | 1.285 | 0.02077 | 31.37 | 0.01795 | PASS |
| biomd0000000572 | 26 | PASS | 1.568 | 0.01703 | 31.29 | 0.02286 | PASS |
| biomd0000000573 | 2 | PASS | 0.2755 | 0.003982 | 25.62 | 0.005881 | PASS |
| biomd0000000575 | 76 | PASS | 2.014 | 0.005086 | 33.3 | 0.02015 | PASS |
| biomd0000000576 | 42 | PASS | 0.7711 | 0.002823 | 31.82 | 0.007818 | PASS |
| biomd0000000577 | 32 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000578 | 76 | PASS | 2.538 | 0.005323 | 33.3 | 0.009045 | PASS |
| biomd0000000579 | 240 | PASS | 2.485 | 0.02005 | 44.71 | 0.09725 | PASS |
| biomd0000000580 | 39 | PASS | 1.551 | 0.004439 | 29.1 | 0.005817 | PASS |
| biomd0000000581 | 28 | PASS | 0.4267 | 0.002608 | 31.31 | 0.009353 | PASS |
| biomd0000000582 | 40 | PASS | 1.68 | 0.005047 | 27.92 | 0.006147 | PASS |
| biomd0000000583 | 23 | PASS | 0.5769 | 0.005767 | 32.38 | 0.01046 | PASS |
| biomd0000000584 | 35 | PASS | 0.4502 | 0.004721 | 33.93 | 0.01227 | PASS |
| biomd0000000585 | 23 | PASS | 0.3849 | 0.001672 | 24.59 | 0.004369 | PASS |
| biomd0000000586 | 10 | PASS | 1.425 | 0.001044 | 31.8 | 0.004596 | PASS |
| biomd0000000587 | 10 | PASS | 1.299 | 0.001378 | 31.94 | 0.01113 | PASS |
| biomd0000000588 | 76 | UNSUPPORTED (amici, bngsim: SBMLException: Fast reactions are currently not supported!) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000589 | 13 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000590 | 9 | PASS | 0.4708 | 0.003462 | 24.7 | 0.01091 | PASS |
| biomd0000000591 | 13 | PASS | 0.4118 | 0.003645 | 28.34 | 0.01234 | PASS |
| biomd0000000594 | 33 | PASS | 1.45 | 0.002879 | 29.48 | 0.007587 | PASS |
| biomd0000000595 | 218 | PASS | 18.9 | 0.03948 | 101.7 | 0.08527 | PASS |
| biomd0000000596 | 15 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000597 | 28 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000598 | 28 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000599 | 30 | PASS | 0.7852 | 0.005044 | 28.08 | 0.007836 | PASS |
| biomd0000000600 | 18 | PASS | 0.4827 | 0.0009607 | 29.31 | 0.004943 | PASS |
| biomd0000000602 | 56 | PASS | 1.675 | 0.00101 | 33.84 | 0.01187 | PASS |
| biomd0000000603 | 29 | PASS | 3.757 | 0.01518 | 31.92 | 0.02017 | PASS |
| biomd0000000604 | 29 | PASS | 3.718 | 0.01925 | 32.02 | 0.03093 | PASS |
| biomd0000000605 | 29 | PASS | 3.743 | 0.01397 | 32.12 | 0.01957 | PASS |
| biomd0000000606 | 29 | PASS | 3.554 | 0.01066 | 32.56 | 0.0153 | PASS |
| biomd0000000607 | 29 | PASS | 3.548 | 0.01265 | 31.02 | 0.01975 | PASS |
| biomd0000000608 | 52 | PASS | 3.691 | 0.003045 | 38.27 | 0.01328 | PASS |
| biomd0000000609 | 5 | PASS | 0.28 | 0.002975 | 24.67 | 0.008509 | PASS |
| biomd0000000610 | 29 | PASS | 3.732 | 0.004552 | 29.75 | 0.00847 | PASS |
| biomd0000000611 | 66 | PASS | 0.9097 | 0.002293 | 34.02 | 0.007981 | PASS |
| biomd0000000612 | 37 | PASS | 0.7521 | 0.002907 | 33.41 | 0.006382 | PASS |
| biomd0000000613 | 31 | PASS | 4.034 | 0.02283 | 49.38 | 0.03166 | PASS |
| biomd0000000614 | 1 | PASS | 0.262 | 0.0007884 | 23.99 | 0.005916 | PASS |
| biomd0000000615 | 4 | PASS | 1.503 | 0.001128 | 25.52 | 0.008324 | PASS |
| biomd0000000616 | 4 | PASS | 1.887 | 0.001918 | 25.61 | 0.003815 | PASS |
| biomd0000000617 | 1 | PASS | 0.4055 | 0.0005416 | 25.55 | 0.005616 | PASS |
| biomd0000000618 | 52 | PASS | 1.388 | 0.005592 | 31.29 | 0.01182 | PASS |
| biomd0000000620 | 35 | PASS | 2.195 | 0.02605 | 37.13 | 0.02976 | PASS |
| biomd0000000621 | 35 | PASS | 2.153 | 0.03886 | 37.37 | 0.04202 | PASS |
| biomd0000000622 | 11 | PASS | 0.3974 | 0.003506 | 27.51 | 0.01216 | PASS |
| biomd0000000623 | 31 | PASS | 0.6349 | 0.004106 | 27.89 | 0.009453 | PASS |
| biomd0000000624 | 7 | PASS | 0.3478 | 0.001457 | 30.47 | 0.008947 | PASS |
| biomd0000000625 | 19 | PASS | 0.5157 | 0.001346 | 31.98 | 0.005094 | PASS |
| biomd0000000626 | 6 | PASS | 0.3682 | 0.0008093 | 25.42 | 0.003831 | PASS |
| biomd0000000627 | 65 | PASS | 4.037 | 0.01254 | 38.71 | 0.02044 | PASS |
| biomd0000000628 | 135 | PASS | 5.233 | 0.07392 | 77.37 | 0.04178 | PASS |
| biomd0000000629 | 5 | PASS | 0.2477 | 0.0009806 | 25.53 | 0.00505 | PASS |
| biomd0000000630 | 6 | PASS | 0.3161 | 0.0009768 | 31.58 | 0.006356 | PASS |
| biomd0000000631 | 12 | PASS | 0.4932 | 0.002655 | 26.15 | 0.01056 | PASS |
| biomd0000000632 | 9 | PASS | 0.452 | 0.001452 | 28.87 | 0.00365 | PASS |
| biomd0000000634 | 69 | PASS | 1.19 | 0.005975 | 36.17 | 0.01304 | PASS |
| biomd0000000635 | 80 | PASS | 1.724 | 0.001703 | 36.09 | 0.009938 | PASS |
| biomd0000000636 | 78 | PASS | 2.903 | 0.003228 | 38.42 | 0.009166 | PASS |
| biomd0000000639 | 17 | PASS | 0.3774 | 0.00169 | 31.76 | 0.01037 | PASS |
| biomd0000000640 | 45 | PASS | 1.597 | 0.003729 | 29.21 | 0.005557 | PASS |
| biomd0000000641 | 12 | PASS | 0.3324 | 0.001261 | 32.02 | 0.005071 | PASS |
| biomd0000000642 | 4 | PASS | 0.3005 | 0.001224 | 29 | 0.00817 | PASS |
| biomd0000000644 | 6 | PASS | 0.4043 | 0.003444 | 28.69 | 0.0101 | PASS |
| biomd0000000646 | 18 | PASS | 0.5606 | 0.002203 | 28.42 | 0.005034 | PASS |
| biomd0000000647 | 11 | PASS | 0.332 | 0.002063 | 26.37 | 0.003144 | PASS |
| biomd0000000648 | 54 | PASS | 1.279 | 0.00729 | 28.9 | 0.007838 | PASS |
| biomd0000000650 | 3 | PASS | 0.3015 | 0.005333 | 24.73 | 0.008732 | PASS |
| biomd0000000651 | 29 | PASS | 0.4926 | 0.004112 | 25.53 | 0.009701 | PASS |
| biomd0000000652 | 54 | PASS | 1.26 | 0.002061 | 31.7 | 0.008157 | PASS |
| biomd0000000653 | 54 | PASS | 1.202 | 0.001954 | 32.55 | 0.00736 | PASS |
| biomd0000000654 | 54 | PASS | 1.25 | 0.003558 | 33.59 | 0.01423 | PASS |
| biomd0000000655 | 54 | PASS | 1.258 | 0.001962 | 31.32 | 0.008129 | PASS |
| biomd0000000656 | 54 | PASS | 1.268 | 0.002021 | 34.09 | 0.008539 | PASS |
| biomd0000000657 | 3 | PASS | 0.4225 | 0.014 | 26.17 | 0.02085 | PASS |
| biomd0000000658 | 16 | PASS | 1.48 | 0.003251 | 28.22 | 0.008203 | PASS |
| biomd0000000659 | 7 | PASS | 0.4371 | 0.00524 | 28.73 | 0.009396 | PASS |
| biomd0000000660 | 20 | PASS | 1.641 | 0.007711 | 28.5 | 0.01167 | PASS |
| biomd0000000661 | 7 | PASS | 0.4378 | 0.003946 | 24.68 | 0.005925 | PASS |
| biomd0000000662 | 5 | PASS | 1.194 | 0.0009753 | 25.01 | 0.002448 | PASS |
| biomd0000000663 | 3 | PASS | 0.2939 | 0.002144 | 26.02 | 0.004326 | PASS |
| biomd0000000664 | 8 | PASS | 1.415 | 0.00573 | 27.89 | 0.00462 | PASS |
| biomd0000000665 | 8 | PASS | 1.471 | 0.006264 | 29.17 | 0.01162 | PASS |
| biomd0000000666 | 48 | PASS | 0.963 | 0.01311 | 28.01 | 0.02531 | PASS |
| biomd0000000667 | 103 | PASS | 2.013 | 0.02806 | 31.8 | 0.03397 | PASS |
| biomd0000000668 | 14 | PASS | 0.4345 | 0.002099 | 28.19 | 0.007816 | PASS |
| biomd0000000669 | 7 | PASS | 2.32 | 0.008843 | 30.71 | 0.007437 | PASS |
| biomd0000000670 | 3 | PASS | 0.2927 | 0.0008289 | 23.4 | 0.002059 | PASS |
| biomd0000000671 | 7 | PASS | 1.314 | 0.001121 | 22.4 | 0.006506 | PASS |
| biomd0000000672 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000674 | 53 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000675 | 21 | PASS | 2.422 | 0.02191 | 35.17 | 0.01211 | PASS |
| biomd0000000676 | 15 | PASS | 0.3882 | 0.002714 | 25.96 | 0.003332 | PASS |
| biomd0000000677 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000678 | 4 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000679 | 4 | PASS | 0.3103 | 0.002005 | 27.31 | 0.003486 | PASS |
| biomd0000000680 | 4 | PASS | 0.3103 | 0.002044 | 27.1 | 0.003474 | PASS |
| biomd0000000681 | 4 | PASS | 0.34 | 0.004677 | 28.2 | 0.0066 | PASS |
| biomd0000000682 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000683 | 4 | PASS | 1.28 | 0.009088 | 28.92 | 0.01115 | PASS |
| biomd0000000684 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000685 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000686 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000687 | 15 | PASS | 1.359 | 0.003392 | 25.58 | 0.008176 | PASS |
| biomd0000000688 | 16 | PASS | 1.384 | 0.002128 | 25.3 | 0.005856 | PASS |
| biomd0000000689 | 17 | PASS | 0.4006 | 0.001412 | 27.6 | 0.006122 | PASS |
| biomd0000000690 | 17 | PASS | 0.376 | 0.003299 | 26.11 | 0.01147 | PASS |
| biomd0000000691 | 19 | PASS | 0.4583 | 0.2139 | 25.95 | 0.2384 | PASS |
| biomd0000000692 | 8 | PASS | 0.3851 | 0.002293 | 26.51 | 0.006835 | PASS |
| biomd0000000693 | 27 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000695 | 12 | REFERENCE_FAILED (amici: AttributeError: 'And' object has no attribute 'evalf') |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000696 | 9 | PASS | 1.461 | 0.01504 | 26.49 | 0.006259 | PASS |
| biomd0000000697 | 16 | PASS | 1.733 | 0.004893 | 28.33 | 0.009142 | PASS |
| biomd0000000698 | 7 | PASS | 1.383 | 0.003667 | 25.97 | 0.005744 | PASS |
| biomd0000000699 | 36 | PASS | 0.9607 | 0.004564 | 30.2 | 0.002631 | PASS |
| biomd0000000700 | 30 | PASS | 1.836 | 0.008422 | 28.38 | 0.00761 | PASS |
| biomd0000000701 | 36 | PASS | 1.001 | 0.004579 | 30.99 | 0.002848 | PASS |
| biomd0000000702 | 36 | PASS | 0.9656 | 0.008204 | 30.01 | 0.00649 | PASS |
| biomd0000000703 | 11 | PASS | 0.9631 | 0.005236 | 27.34 | 0.01451 | PASS |
| biomd0000000704 | 17 | PASS | 0.4543 | 0.003583 | 23.93 | 0.007138 | PASS |
| biomd0000000705 | 43 | PASS | 0.9228 | 0.003302 | 29.42 | 0.006259 | PASS |
| biomd0000000706 | 57 | PASS | 2.004 | 0.006487 | 30.78 | 0.005914 | PASS |
| biomd0000000707 | 5 | PASS | 0.2905 | 0.003661 | 24.78 | 0.005812 | PASS |
| biomd0000000708 | 5 | PASS | 0.2977 | 0.001617 | 26.07 | 0.009422 | PASS |
| biomd0000000709 | 5 | PASS | 0.2926 | 0.001002 | 25.78 | 0.003769 | PASS |
| biomd0000000710 | 7 | PASS | 0.33 | 0.003788 | 25.29 | 0.00508 | PASS |
| biomd0000000711 | 11 | PASS | 0.5263 | 0.01322 | 28.18 | 0.01112 | PASS |
| biomd0000000712 | 4 | PASS | 1.305 | 0.001356 | 24.81 | 0.001879 | PASS |
| biomd0000000713 | 3 | PASS | 0.3191 | 0.002223 | 24.9 | 0.003302 | PASS |
| biomd0000000714 | 4 | PASS | 0.4229 | 0.002083 | 25.97 | 0.003577 | PASS |
| biomd0000000715 | 5 | PASS | 0.329 | 0.002275 | 25.51 | 0.002861 | PASS |
| biomd0000000716 | 4 | PASS | 0.298 | 0.004532 | 25.34 | 0.01326 | PASS |
| biomd0000000717 | 4 | PASS | 0.3283 | 0.0006698 | 26.61 | 0.003504 | PASS |
| biomd0000000718 | 16 | PASS | 0.6648 | 0.004104 | 29.76 | 0.01243 | PASS |
| biomd0000000719 | 7 | PASS | 0.3563 | 0.003114 | 24.73 | 0.007928 | PASS |
| biomd0000000720 | 9 | PASS | 0.4445 | 0.007434 | 25.32 | 0.008705 | PASS |
| biomd0000000721 | 5 | PASS | 0.4731 | 0.00304 | 27.68 | 0.004652 | PASS |
| biomd0000000722 | 5 | PASS | 1.381 | 0.00393 | 27.41 | 0.00394 | PASS |
| biomd0000000723 | 25 | PASS | 1.918 | 0.02143 | 31.5 | 0.02545 | PASS |
| biomd0000000724 | 39 | PASS | 0.678 | 0.002513 | 27.74 | 0.002909 | PASS |
| biomd0000000725 | 51 | PASS | 1.182 | 0.003609 | 34.68 | 0.009284 | PASS |
| biomd0000000726 | 8 | PASS | 0.3667 | 0.002496 | 26.48 | 0.003643 | PASS |
| biomd0000000727 | 30 | PASS | 1.212 | 0.004385 | 29.55 | 0.01455 | PASS |
| biomd0000000728 | 2 | PASS | 0.2677 | 0.05402 | 24.52 | 0.07816 | PASS |
| biomd0000000729 | 3 | PASS | 0.3337 | 0.003395 | 26.46 | 0.008139 | PASS |
| biomd0000000730 | 45 | PASS | 1.77 | 0.003162 | 27.9 | 0.008652 | PASS |
| biomd0000000731 | 18 | PASS | 1.821 | 0.001166 | 27.37 | 0.005922 | PASS |
| biomd0000000732 | 5 | PASS | 0.3242 | 0.002838 | 25.56 | 0.008428 | PASS |
| biomd0000000733 | 3 | PASS | 1.278 | 0.002934 | 25.49 | 0.004149 | PASS |
| biomd0000000734 | 23 | PASS | 0.9432 | 0.004783 | 30.87 | 0.002821 | PASS |
| biomd0000000735 | 23 | PASS | 0.9605 | 0.006612 | 31.56 | 0.008195 | PASS |
| biomd0000000736 | 12 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000737 | 12 | PASS | 0.5191 | 0.003435 | 27.26 | 0.00862 | PASS |
| biomd0000000738 | 12 | PASS | 0.5203 | 0.002177 | 27.97 | 0.005188 | PASS |
| biomd0000000739 | 24 | PASS | 0.4811 | 0.004286 | 27.89 | 0.002631 | PASS |
| biomd0000000740 | 43 | PASS | 1.532 | 0.005672 | 31.72 | 0.006172 | PASS |
| biomd0000000741 | 4 | PASS | 0.3288 | 0.001732 | 26.08 | 0.009169 | PASS |
| biomd0000000742 | 2 | PASS | 0.2791 | 0.001487 | 25.37 | 0.008693 | PASS |
| biomd0000000743 | 4 | PASS | 0.4665 | 0.001656 | 27.11 | 0.005636 | PASS |
| biomd0000000744 | 5 | PASS | 0.3905 | 0.002457 | 24.53 | 0.009757 | PASS |
| biomd0000000745 | 5 | PASS | 0.3747 | 0.0007389 | 25.79 | 0.001032 | PASS |
| biomd0000000746 | 3 | PASS | 0.332 | 0.005892 | 25.7 | 0.009505 | PASS |
| biomd0000000747 | 33 | PASS | 0.5167 | 0.004882 | 28.15 | 0.01071 | PASS |
| biomd0000000748 | 4 | PASS | 0.3864 | 0.002986 | 26.73 | 0.005661 | PASS |
| biomd0000000749 | 4 | PASS | 1.405 | 0.0007548 | 24.96 | 0.001151 | PASS |
| biomd0000000750 | 8 | PASS | 0.4882 | 0.001509 | 26.82 | 0.001706 | PASS |
| biomd0000000751 | 2 | PASS | 0.3499 | 0.00521 | 25.09 | 0.01145 | PASS |
| biomd0000000752 | 3 | PASS | 0.3006 | 0.005431 | 26.87 | 0.01366 | PASS |
| biomd0000000753 | 2 | PASS | 0.2853 | 0.0009867 | 25.01 | 0.002711 | PASS |
| biomd0000000754 | 3 | PASS | 0.347 | 0.001675 | 25.42 | 0.00447 | PASS |
| biomd0000000755 | 9 | PASS | 0.3898 | 0.005754 | 27.12 | 0.002872 | PASS |
| biomd0000000756 | 4 | PASS | 0.419 | 0.003868 | 26.92 | 0.009089 | PASS |
| biomd0000000757 | 10 | PASS | 0.4261 | 0.002068 | 26.94 | 0.004636 | PASS |
| biomd0000000758 | 2 | PASS | 0.2729 | 0.003585 | 25.35 | 0.005126 | PASS |
| biomd0000000759 | 6 | PASS | 1.482 | 0.002233 | 26.4 | 0.003682 | PASS |
| biomd0000000760 | 2 | PASS | 0.3055 | 0.002137 | 25.69 | 0.003231 | PASS |
| biomd0000000761 | 6 | PASS | 0.4515 | 0.003312 | 26.56 | 0.004557 | PASS |
| biomd0000000762 | 2 | PASS | 0.3329 | 0.001588 | 25.33 | 0.002655 | PASS |
| biomd0000000763 | 3 | PASS | 0.3371 | 0.002302 | 26.87 | 0.007214 | PASS |
| biomd0000000764 | 4 | PASS | 0.37 | 0.002233 | 24.99 | 0.003293 | PASS |
| biomd0000000765 | 4 | PASS | 0.3223 | 0.002769 | 25.69 | 0.003964 | PASS |
| biomd0000000766 | 5 | PASS | 0.3692 | 0.005901 | 25.37 | 0.008236 | PASS |
| biomd0000000767 | 3 | PASS | 0.3013 | 0.00156 | 27.13 | 0.003431 | PASS |
| biomd0000000768 | 5 | PASS | 0.414 | 0.00267 | 25.75 | 0.003892 | PASS |
| biomd0000000769 | 5 | PASS | 0.4492 | 0.003418 | 25.17 | 0.008665 | PASS |
| biomd0000000770 | 4 | PASS | 0.4129 | 0.00723 | 26.78 | 0.01583 | PASS |
| biomd0000000771 | 3 | PASS | 0.3105 | 0.0006736 | 26.6 | 0.001268 | PASS |
| biomd0000000773 | 3 | PASS | 0.4467 | 0.002548 | 25.94 | 0.0124 | PASS |
| biomd0000000774 | 2 | PASS | 0.3452 | 0.002561 | 26.37 | 0.01199 | PASS |
| biomd0000000775 | 4 | PASS | 1.374 | 0.00206 | 28.81 | 0.001115 | PASS |
| biomd0000000776 | 2 | PASS | 1.35 | 0.002149 | 26.3 | 0.003418 | PASS |
| biomd0000000777 | 3 | PASS | 0.3145 | 0.001084 | 27.12 | 0.001793 | PASS |
| biomd0000000778 | 3 | PASS | 0.316 | 0.002919 | 25.34 | 0.004998 | PASS |
| biomd0000000779 | 6 | PASS | 0.5758 | 0.002386 | 27.16 | 0.002977 | PASS |
| biomd0000000780 | 4 | PASS | 0.3524 | 0.002018 | 27.51 | 0.009722 | PASS |
| biomd0000000781 | 3 | PASS | 0.3082 | 0.001957 | 26.27 | 0.01007 | PASS |
| biomd0000000782 | 2 | PASS | 0.2489 | 0.001044 | 24.99 | 0.005419 | PASS |
| biomd0000000783 | 3 | PASS | 0.3522 | 0.007154 | 25.55 | 0.01369 | PASS |
| biomd0000000784 | 3 | PASS | 0.4063 | 0.001747 | 26.16 | 0.003113 | PASS |
| biomd0000000785 | 2 | PASS | 0.306 | 0.002795 | 25.87 | 0.007767 | PASS |
| biomd0000000786 | 16 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000787 | 2 | PASS | 1.339 | 0.01164 | 27.68 | 0.02304 | PASS |
| biomd0000000788 | 8 | PASS | 0.4287 | 0.005302 | 26.38 | 0.007054 | PASS |
| biomd0000000789 | 4 | REFERENCE_FAILED (amici: SBMLException: Event virus_treatment_1 has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000790 | 4 | PASS | 0.3491 | 0.003148 | 26.23 | 0.007719 | PASS |
| biomd0000000791 | 5 | REFERENCE_FAILED (amici: SBMLException: Event vaccine_administration has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000792 | 6 | PASS | 0.5177 | 0.001207 | 26.36 | 0.004228 | PASS |
| biomd0000000793 | 2 | PASS | 0.2531 | 0.0006247 | 23.79 | 0.000907 | PASS |
| biomd0000000794 | 17 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000795 | 2 | PASS | 0.3034 | 0.001225 | 26.59 | 0.002105 | PASS |
| biomd0000000796 | 5 | PASS | 0.3638 | 0.002321 | 26.33 | 0.007272 | PASS |
| biomd0000000797 | 4 | PASS | 0.3628 | 0.001377 | 26.01 | 0.004747 | PASS |
| biomd0000000798 | 5 | PASS | 0.3198 | 0.00221 | 28.32 | 0.008673 | PASS |
| biomd0000000799 | 2 | PASS | 0.2853 | 0.0008769 | 25.81 | 0.001156 | PASS |
| biomd0000000800 | 3 | PASS | 0.3694 | 0.001729 | 25.53 | 0.008411 | PASS |
| biomd0000000801 | 4 | PASS | 1.412 | 2.707 | 28.4 | 2.666 | PASS |
| biomd0000000802 | 4 | PASS | 0.3224 | 0.002408 | 26.51 | 0.009497 | PASS |
| biomd0000000804 | 3 | PASS | 0.3772 | 0.00126 | 27.77 | 0.002126 | PASS |
| biomd0000000805 | 4 | PASS | 1.319 | 0.001485 | 26.03 | 0.001636 | PASS |
| biomd0000000806 | 6 | PASS | 0.4767 | 0.006544 | 26.98 | 0.006105 | PASS |
| biomd0000000807 | 3 | PASS | 0.3811 | 0.001453 | 26.68 | 0.008885 | PASS |
| biomd0000000808 | 6 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000809 | 4 | PASS | 0.3536 | 0.001909 | 26.36 | 0.002943 | PASS |
| biomd0000000810 | 14 | PASS | 1.837 | 0.01105 | 25.51 | 0.00958 | PASS |
| biomd0000000811 | 6 | PASS | 0.5558 | 0.0009507 | 28.63 | 0.004123 | PASS |
| biomd0000000812 | 6 | PASS | 0.4578 | 0.001996 | 27.11 | 0.002767 | PASS |
| biomd0000000813 | 3 | PASS | 0.3388 | 0.00194 | 25.99 | 0.007741 | PASS |
| biomd0000000814 | 3 | REFERENCE_FAILED (amici: AttributeError: 'And' object has no attribute 'evalf') |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000815 | 2 | PASS | 0.2562 | 0.0008176 | 25.19 | 0.003052 | PASS |
| biomd0000000816 | 8 | DIFF: unattributed (checks disagree: third engine roadrunner -> bngsim; third engine copasi -> amici) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000817 | 8 | DIFF: unattributed (checks disagree: third engine roadrunner -> bngsim; third engine copasi -> amici) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000818 | 11 | PASS | 0.3716 | 0.005655 | 27.02 | 0.004445 | PASS |
| biomd0000000819 | 11 | PASS | 1.868 | 0.003462 | 28.38 | 0.01444 | PASS |
| biomd0000000820 | 7 | PASS | 1.301 | 0.007097 | 27.55 | 0.01184 | PASS |
| biomd0000000821 | 3 | PASS | 1.359 | 0.0009911 | 24.95 | 0.004255 | PASS |
| biomd0000000822 | 8 | REFERENCE_FAILED (amici: AttributeError: 'And' object has no attribute 'evalf') |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000823 | 16 | PASS | 0.5308 | 0.01184 | 26.48 | 0.01745 | PASS |
| biomd0000000824 | 2 | PASS | 0.2702 | 0.001758 | 26.11 | 0.002484 | PASS |
| biomd0000000825 | 3 | PASS | 0.3026 | 0.005512 | 26.39 | 0.0113 | PASS |
| biomd0000000826 | 13 | PASS | 0.7324 | 0.008924 | 27.48 | 0.01163 | PASS |
| biomd0000000827 | 10 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -10) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000828 | 6 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000829 | 13 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000830 | 7 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000831 | 3 | PASS | 1.36 | 0.006261 | 28.1 | 0.007135 | PASS |
| biomd0000000832 | 20 | PASS | 0.6286 | 0.006979 | 29.21 | 0.01223 | PASS |
| biomd0000000833 | 61 | PASS | 1.914 | 0.005873 | 34.56 | 0.007348 | PASS |
| biomd0000000834 | 75 | PASS | 2.414 | 0.02106 | 34.61 | 0.02839 | PASS |
| biomd0000000835 | 55 | PASS | 15.36 | 0.01526 | 46.91 | 0.01191 | PASS |
| biomd0000000836 | 2 | PASS | 0.2245 | 0.0006478 | 23.73 | 0.001031 | PASS |
| biomd0000000837 | 8 | PASS | 1.478 | 0.003086 | 28.89 | 0.007007 | PASS |
| biomd0000000838 | 3 | PASS | 0.2579 | 0.0008495 | 23.66 | 0.003788 | PASS |
| biomd0000000839 | 8 | PASS | 0.5363 | 0.006061 | 27 | 0.01274 | PASS |
| biomd0000000840 | 5 | PASS | 1.14 | 0.0009807 | 23.92 | 0.004173 | PASS |
| biomd0000000842 | 21 | PASS | 0.5311 | 0.001491 | 26.33 | 0.001999 | PASS |
| biomd0000000843 | 10 | PASS | 0.4464 | 0.001395 | 27.57 | 0.004909 | PASS |
| biomd0000000844 | 9 | PASS | 2.394 | 0.04575 | 29.03 | 0.05785 | PASS |
| biomd0000000845 | 3 | PASS | 0.2636 | 0.01296 | 26.28 | 0.02294 | PASS |
| biomd0000000846 | 3 | PASS | 0.2804 | 0.0008333 | 27.03 | 0.002212 | PASS |
| biomd0000000848 | 9 | PASS | 0.4299 | 0.003063 | 26.34 | 0.01254 | PASS |
| biomd0000000849 | 23 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000850 | 3 | PASS | 1.277 | 0.001861 | 25.27 | 0.009302 | PASS |
| biomd0000000851 | 5 | PASS | 0.2828 | 0.001277 | 26.88 | 0.001212 | PASS |
| biomd0000000852 | 6 | PASS | 0.4023 | 0.003541 | 27.67 | 0.01163 | PASS |
| biomd0000000853 | 9 | PASS | 1.525 | 0.002411 | 27.02 | 0.004626 | PASS |
| biomd0000000854 | 4 | PASS | 0.2876 | 0.000761 | 26.82 | 0.003567 | PASS |
| biomd0000000855 | 4 | PASS | 0.5051 | 0.001076 | 26.8 | 0.003935 | PASS |
| biomd0000000856 | 26 | REFERENCE_FAILED (amici: RuntimeError: UNSUPPORTED: the harness cannot read TM's concentration from AMICI's amount: its compartment tV changes si) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000857 | 10 | PASS | 0.4178 | 0.006885 | 25.74 | 0.01181 | PASS |
| biomd0000000858 | 10 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000859 | 13 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000860 | 4 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000861 | 26 | PASS | 0.66 | 0.003407 | 26.75 | 0.009691 | PASS |
| biomd0000000862 | 9 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000863 | 6 | PASS | 0.6043 | 0.002193 | 29.35 | 0.003343 | PASS |
| biomd0000000864 | 7 | PASS | 0.3305 | 0.001843 | 26.98 | 0.00141 | PASS |
| biomd0000000867 | 10 | PASS | 0.479 | 0.00243 | 26.19 | 0.008593 | PASS |
| biomd0000000872 | 7 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000873 | 42 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -4) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000874 | 4 | PASS | 0.3472 | 0.002281 | 27.47 | 0.004398 | PASS |
| biomd0000000875 | 4 | PASS | 1.685 | 0.001464 | 25.7 | 0.002422 | PASS |
| biomd0000000876 | 4 | PASS | 1.166 | 0.01213 | 22.96 | 0.021 | PASS |
| biomd0000000877 | 4 | PASS | 0.3093 | 0.002441 | 25.66 | 0.01004 | PASS |
| biomd0000000878 | 3 | PASS | 0.3188 | 0.09102 | 25.81 | 0.1259 | PASS |
| biomd0000000879 | 3 | PASS | 1.402 | 0.01061 | 30.15 | 0.008046 | PASS |
| biomd0000000880 | 4 | PASS | 0.3697 | 0.001973 | 28.16 | 0.008945 | PASS |
| biomd0000000882 | 3 | PASS | 0.3037 | 0.001446 | 25.26 | 0.001946 | PASS |
| biomd0000000883 | 75 | PASS | 2.632 | 0.01673 | 31.3 | 0.02004 | PASS |
| biomd0000000884 | 3 | PASS | 0.3451 | 0.002162 | 26.84 | 0.007325 | PASS |
| biomd0000000885 | 4 | PASS | 0.3267 | 0.001545 | 25.79 | 0.005923 | PASS |
| biomd0000000886 | 5 | PASS | 0.3664 | 0.0026 | 26.87 | 0.008222 | PASS |
| biomd0000000887 | 4 | PASS | 1.284 | 0.001946 | 25.3 | 0.01021 | PASS |
| biomd0000000888 | 4 | PASS | 0.3892 | 0.002399 | 26.17 | 0.003693 | PASS |
| biomd0000000889 | 12 | PASS | 1.473 | 0.001132 | 26.38 | 0.005204 | PASS |
| biomd0000000890 | 3 | PASS | 0.3081 | 0.00143 | 24.58 | 0.006032 | PASS |
| biomd0000000891 | 3 | PASS | 0.3297 | 0.0008501 | 26.41 | 0.001202 | PASS |
| biomd0000000892 | 4 | PASS | 0.3518 | 0.00202 | 24.73 | 0.003329 | PASS |
| biomd0000000893 | 3 | PASS | 0.2992 | 0.02119 | 24.14 | 0.03804 | PASS |
| biomd0000000894 | 3 | PASS | 0.3407 | 0.002504 | 25.93 | 0.003417 | PASS |
| biomd0000000895 | 9 | PASS | 0.629 | 0.002925 | 27.98 | 0.008683 | PASS |
| biomd0000000896 | 9 | PASS | 1.471 | 0.008017 | 27.93 | 0.01508 | PASS |
| biomd0000000897 | 2 | PASS | 0.3902 | 0.0007843 | 25.39 | 0.001384 | PASS |
| biomd0000000898 | 5 | PASS | 0.467 | 0.001392 | 26.94 | 0.004426 | PASS |
| biomd0000000899 | 12 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000900 | 3 | PASS | 1.063 | 0.009835 | 26.36 | 0.01683 | PASS |
| biomd0000000901 | 3 | REFERENCE_FAILED (amici: SBMLException: Event Fat_Removal has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000903 | 5 | PASS | 0.4082 | 0.0009015 | 26.81 | 0.003644 | PASS |
| biomd0000000904 | 4 | PASS | 0.4406 | 0.002188 | 26.47 | 0.0101 | PASS |
| biomd0000000905 | 5 | PASS | 0.388 | 0.002306 | 26.37 | 0.003329 | PASS |
| biomd0000000906 | 3 | PASS | 0.2848 | 0.001644 | 26.67 | 0.00247 | PASS |
| biomd0000000907 | 34 | PASS | 0.9785 | 0.003454 | 29.47 | 0.004249 | PASS |
| biomd0000000908 | 7 | PASS | 0.4355 | 0.001178 | 25.52 | 0.004834 | PASS |
| biomd0000000909 | 4 | PASS | 0.3877 | 0.002023 | 27.49 | 0.009523 | PASS |
| biomd0000000910 | 3 | PASS | 1.3 | 0.002372 | 24.88 | 0.003553 | PASS |
| biomd0000000911 | 3 | PASS | 0.304 | 0.001865 | 25.95 | 0.009071 | PASS |
| biomd0000000912 | 3 | PASS | 0.3183 | 0.004626 | 24.72 | 0.01083 | PASS |
| biomd0000000913 | 6 | PASS | 0.4439 | 0.001599 | 26.19 | 0.007436 | PASS |
| biomd0000000914 | 5 | PASS | 0.3435 | 0.001373 | 26.35 | 0.006299 | PASS |
| biomd0000000915 | 10 | PASS | 0.3265 | 0.0005959 | 24.79 | 0.003612 | PASS |
| biomd0000000916 | 5 | PASS | 0.2704 | 0.002073 | 24.67 | 0.00309 | PASS |
| biomd0000000917 | 3 | PASS | 1.348 | 0.004465 | 26.44 | 0.009368 | PASS |
| biomd0000000918 | 8 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000920 | 4 | PASS | 0.3374 | 0.001828 | 24.87 | 0.002958 | PASS |
| biomd0000000921 | 5 | PASS | 0.3918 | 0.003658 | 25.56 | 0.01082 | PASS |
| biomd0000000922 | 3 | PASS | 0.2916 | 0.0006353 | 25.18 | 0.003146 | PASS |
| biomd0000000923 | 4 | PASS | 1.355 | 0.006392 | 25.8 | 0.01186 | PASS |
| biomd0000000924 | 6 | PASS | 1.416 | 0.004595 | 28.15 | 0.006977 | PASS |
| biomd0000000925 | 16 | PASS | 1.472 | 0.004488 | 26.37 | 0.008402 | PASS |
| biomd0000000926 | 8 | PASS | 3.92 | 0.001931 | 28.48 | 0.006598 | PASS |
| biomd0000000928 | 4 | DIFF: unattributed (checks disagree: third engine roadrunner -> bngsim; third engine copasi -> amici) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000929 | 5 | PASS | 0.6141 | 0.002011 | 26.58 | 0.007963 | PASS |
| biomd0000000930 | 4 | PASS | 0.357 | 0.001614 | 24.78 | 0.002826 | PASS |
| biomd0000000931 | 3 | PASS | 0.4513 | 0.002848 | 28.51 | 0.01104 | PASS |
| biomd0000000932 | 4 | PASS | 0.2745 | 0.003276 | 27.04 | 0.005075 | PASS |
| biomd0000000933 | 3 | PASS | 0.3177 | 0.003675 | 26.26 | 0.004417 | PASS |
| biomd0000000934 | 16 | PASS | 0.4676 | 0.003731 | 27.97 | 0.004611 | PASS |
| biomd0000000935 | 2 | PASS | 0.316 | 0.001213 | 23.39 | 0.001557 | PASS |
| biomd0000000936 | 1 | PASS | 0.2723 | 0.001388 | 24.09 | 0.002003 | PASS |
| biomd0000000937 | 3 | PASS | 0.342 | 0.002911 | 25.03 | 0.003979 | PASS |
| biomd0000000938 | 5 | PASS | 0.416 | 0.007207 | 28.35 | 0.008903 | PASS |
| biomd0000000939 | 60 | PASS | 1.416 | 0.01039 | 29.83 | 0.02217 | PASS |
| biomd0000000940 | 20 | PASS | 0.5681 | 0.002242 | 26.46 | 0.006484 | PASS |
| biomd0000000941 | 8 | PASS | 0.4188 | 0.01167 | 26.35 | 0.01916 | PASS |
| biomd0000000942 | 18 | PASS | 0.4937 | 0.006843 | 26.57 | 0.007685 | PASS |
| biomd0000000943 | 52 | PASS | 1.161 | 0.02689 | 31.06 | 0.03283 | PASS |
| biomd0000000944 | 3 | PASS | 0.3612 | 0.008116 | 26.16 | 0.009434 | PASS |
| biomd0000000945 | 5 | PASS | 0.3347 | 0.001762 | 27.15 | 0.009167 | PASS |
| biomd0000000946 | 7 | PASS | 0.3498 | 0.002032 | 25.55 | 0.01068 | PASS |
| biomd0000000947 | 9 | PASS | 1.72 | 0.003507 | 27.59 | 0.003932 | PASS |
| biomd0000000948 | 6 | PASS | 1.58 | 0.005984 | 28.76 | 0.0114 | PASS |
| biomd0000000949 | 7 | PASS | 2.08 | 0.001163 | 29.14 | 0.005085 | PASS |
| biomd0000000950 | 7 | PASS | 2.151 | 0.00484 | 28.39 | 0.01521 | PASS |
| biomd0000000951 | 34 | REFERENCE_FAILED: amici refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000952 | 15 | PASS | 0.4028 | 0.008633 | 26.88 | 0.01265 | PASS |
| biomd0000000953 | 27 | PASS | 0.7361 | 0.005492 | 26.68 | 0.009209 | PASS |
| biomd0000000954 | 25 | PASS | 0.9949 | 0.008279 | 26.22 | 0.006208 | PASS |
| biomd0000000959 | 41 | PASS | 1.647 | 0.007176 | 25.57 | 0.01682 | PASS |
| biomd0000000965 | 5 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000966 | 7 | PASS | 0.3339 | 0.002445 | 25.53 | 0.005934 | PASS |
| biomd0000000967 | 4 | PASS | 0.3403 | 0.002294 | 27.34 | 0.002968 | PASS |
| biomd0000000968 | 10 | PASS | 0.2847 | 0.002414 | 26 | 0.002493 | PASS |
| biomd0000000973 | 2 | PASS | 0.2827 | 0.0006608 | 26.02 | 0.0008761 | PASS |
| biomd0000000975 | 19 | PASS | 1.093 | 0.007812 | 30.5 | 0.008393 | PASS |
| biomd0000000979 | 5 | PASS | 0.275 | 0.002193 | 27.06 | 0.005801 | PASS |
| biomd0000000985 | 7 | PASS | 0.3369 | 0.001205 | 26.63 | 0.002052 | PASS |
| biomd0000000986 | 8 | PASS | 0.3554 | 0.001624 | 26.4 | 0.001997 | PASS |
| biomd0000000987 | 9 | PASS | 0.3254 | 0.001985 | 24.9 | 0.003545 | PASS |
| biomd0000000989 | 23 | PASS | 0.7703 | 0.004377 | 26.73 | 0.01057 | PASS |
| biomd0000000990 | 23 | PASS | 0.76 | 0.004318 | 26.82 | 0.01028 | PASS |
| biomd0000000994 | 23 | DIFF: unattributed (checks disagree: third engine roadrunner -> bngsim; third engine copasi -> amici) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000995 | 23 | DIFF: unattributed (checks disagree: third engine roadrunner -> bngsim; third engine copasi -> amici) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000996 | 23 | DIFF: unattributed (checks disagree: third engine roadrunner -> bngsim; third engine copasi -> amici) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000997 | 23 | PASS | 0.7699 | 0.003502 | 27.09 | 0.006217 | PASS |
| biomd0000000998 | 23 | PASS | 0.7816 | 0.003677 | 26.72 | 0.009429 | PASS |
| biomd0000000999 | 23 | PASS | 0.8063 | 0.003538 | 26.09 | 0.00928 | PASS |
| biomd0000001000 | 23 | PASS | 0.7785 | 0.005038 | 26.82 | 0.01165 | PASS |
| biomd0000001001 | 23 | PASS | 0.7594 | 0.004631 | 26.43 | 0.00927 | PASS |
| biomd0000001002 | 23 | PASS | 0.7895 | 0.004571 | 27.24 | 0.00838 | PASS |
| biomd0000001003 | 23 | PASS | 0.7597 | 0.004751 | 25.33 | 0.00906 | PASS |
| biomd0000001004 | 10 | PASS | 0.3016 | 0.003476 | 25.58 | 0.008499 | PASS |
| biomd0000001005 | 41 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001006 | 10 | REFERENCE_FAILED (amici: SBMLException: Events with execution delays are currently not supported in AMICI.) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001007 | 4 | PASS | 1.857 | 0.007708 | 29.44 | 0.01222 | PASS |
| biomd0000001009 | 6 | PASS | 2.107 | 0.005478 | 28.59 | 0.009865 | PASS |
| biomd0000001010 | 3 | PASS | 1.716 | 0.007414 | 29.23 | 0.01287 | PASS |
| biomd0000001011 | 3 | PASS | 0.3106 | 0.001792 | 28.39 | 0.005835 | PASS |
| biomd0000001012 | 4 | PASS | 0.334 | 0.003409 | 25.79 | 0.008525 | PASS |
| biomd0000001013 | 2 | PASS | 0.2901 | 0.001776 | 25.49 | 0.008872 | PASS |
| biomd0000001014 | 5 | PASS | 0.3079 | 0.002202 | 26.88 | 0.006401 | PASS |
| biomd0000001015 | 6 | PASS | 1.31 | 0.001238 | 26.62 | 0.004492 | PASS |
| biomd0000001016 | 8 | PASS | 0.331 | 0.002369 | 30.79 | 0.008229 | PASS |
| biomd0000001017 | 13 | PASS | 0.3746 | 0.002534 | 30.31 | 0.01157 | PASS |
| biomd0000001018 | 22 | PASS | 0.4873 | 0.00165 | 31.87 | 0.008145 | PASS |
| biomd0000001019 | 3 | REFERENCE_FAILED (amici: SBMLException: Event event1 has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001020 | 3 | REFERENCE_FAILED (amici: SBMLException: Event event1 has a non-persistent trigger.This is currently not supported in AMICI.) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001021 | 7 | PASS | 0.3432 | 0.003836 | 27.37 | 0.007698 | PASS |
| biomd0000001022 | 4 | PASS | 0.3389 | 0.003589 | 26.96 | 0.01098 | PASS |
| biomd0000001023 | 3 | PASS | 0.3308 | 0.000713 | 25.2 | 0.000991 | PASS |
| biomd0000001024 | 2 | PASS | 0.2691 | 0.003024 | 25.29 | 0.008003 | PASS |
| biomd0000001025 | 4 | PASS | 1.485 | 0.002979 | 29.78 | 0.005139 | PASS |
| biomd0000001026 | 1 | PASS | 0.2638 | 0.001702 | 25.1 | 0.009042 | PASS |
| biomd0000001027 | 20 | REFERENCE_FAILED (amici: RuntimeError: UNSUPPORTED: the harness cannot read mLiver's concentration from AMICI's amount: its compartment Liver cha) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001028 | 21 | REFERENCE_FAILED (amici: RuntimeError: UNSUPPORTED: the harness cannot read mLiver's concentration from AMICI's amount: its compartment Liver cha) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001029 | 21 | REFERENCE_FAILED (amici: RuntimeError: UNSUPPORTED: the harness cannot read mLiver's concentration from AMICI's amount: its compartment Liver cha) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001030 | 3 | PASS | 1.38 | 0.002466 | 26.73 | 0.008204 | PASS |
| biomd0000001031 | 3 | PASS | 0.3152 | 0.001787 | 26.55 | 0.007207 | PASS |
| biomd0000001032 | 4 | PASS | 0.3155 | 0.00354 | 26.25 | 0.007031 | PASS |
| biomd0000001033 | 6 | PASS | 0.4079 | 0.002977 | 26.4 | 0.007146 | PASS |
| biomd0000001034 | 4 | PASS | 0.3172 | 0.001949 | 27.26 | 0.009065 | PASS |
| biomd0000001035 | 4 | PASS | 0.3323 | 0.001702 | 25.51 | 0.00793 | PASS |
| biomd0000001036 | 3 | PASS | 0.2981 | 0.003566 | 25.86 | 0.01031 | PASS |
| biomd0000001037 | 2 | PASS | 0.2727 | 0.0006778 | 25.01 | 0.0009877 | PASS |
| biomd0000001038 | 3 | PASS | 0.3302 | 0.001253 | 25.78 | 0.005302 | PASS |
| biomd0000001039 | 20 | REFERENCE_FAILED (amici: RuntimeError: UNSUPPORTED: the harness cannot read mLiver's concentration from AMICI's amount: its compartment Liver cha) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001040 | 1 | PASS | 0.2526 | 0.001221 | 24.76 | 0.006848 | PASS |
| biomd0000001041 | 4 | PASS | 1.351 | 0.002931 | 24.91 | 0.01119 | PASS |
| biomd0000001042 | 6 | PASS | 0.5212 | 0.002246 | 26.15 | 0.005792 | PASS |
| biomd0000001043 | 4 | PASS | 0.3146 | 0.00266 | 26.38 | 0.005058 | PASS |
| biomd0000001044 | 30 | REFERENCE_FAILED (amici: SBMLException: SBML extensions are currently not supported!) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001047 | 4 | PASS | 0.368 | 0.002544 | 25.13 | 0.009934 | PASS |
| biomd0000001048 | 3 | PASS | 0.2842 | 0.001186 | 23.52 | 0.006868 | PASS |
| biomd0000001052 | 3 | PASS | 0.4114 | 0.00163 | 25.96 | 0.002378 | PASS |
| biomd0000001053 | 6 | PASS | 0.2903 | 0.00526 | 23.74 | 0.01604 | PASS |
| biomd0000001054 | 7 | PASS | 0.2735 | 0.00122 | 25.14 | 0.004542 | PASS |
| biomd0000001055 | 19 | PASS | 0.4797 | 0.002833 | 24.59 | 0.003975 | PASS |
| biomd0000001056 | 3 | PASS | 0.3087 | 0.001084 | 25.29 | 0.004209 | PASS |
| biomd0000001057 | 2 | PASS | 0.245 | 0.0009853 | 23.97 | 0.003853 | PASS |
| biomd0000001058 | 10 | PASS | 1.208 | 0.006909 | 28.75 | 0.007168 | PASS |
| biomd0000001059 | 10 | DIFF: unattributed (checks disagree: third engine roadrunner -> bngsim; third engine copasi -> amici) |  |  |  |  | withheld: correctness DIFF |
| biomd0000001060 | 2 | PASS | 0.3378 | 0.002832 | 25.3 | 0.004061 | PASS |
| biomd0000001065 | 148 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -10) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001072 | 6 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "ceiling" of type "<class 'sympy.core.function.FunctionClass'>" as par) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000001077 | 15 | PASS | 0.5178 | 0.003056 | 26.13 | 0.005434 | PASS |

Structure not shown on 28 of 992 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

