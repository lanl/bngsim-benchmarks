## bngsim-bng3-sbml: BNGsim vs BioNetGen 3: ODE on BioModels SBML, through the network derived from it

992 of 992 models have a correctness result: BAD_TEST 26, DIFF 11, NOT_APPLICABLE 159, PASS 780, REFERENCE_FAILED 9, UNSUPPORTED 7.
DIFF attributions by the sweep's checks: attributed: bng3 6, attributed: both 1, unattributed 4.
bng3 refuted by other engines (REFERENCE_FAILED): 4.
Timed where both agreed: 780 models.
- other/bngsim per solve, bng3 reading the .net in every run (input included), geometric mean 57.7 (95% CI 54-61.7; 780 models)

| model | species | finding | bngsim pre-sim s | bngsim solve s | other pre-sim s | other solve s | timing |
|---|---:|---|---:|---:|---:|---:|---|
| biomd0000000001 | 12 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000002 | 13 | PASS | 0.09683 | 0.001796 |  | 0.05957 | PASS |
| biomd0000000003 | 3 | PASS | 0.0793 | 0.001172 |  | 0.07381 | PASS |
| biomd0000000004 | 5 | PASS | 0.07866 | 0.001331 |  | 0.1025 | PASS |
| biomd0000000005 | 9 | PASS | 0.07189 | 0.004431 |  | 0.05989 | PASS |
| biomd0000000006 | 4 | PASS | 0.04909 | 0.0009432 |  | 0.03307 | PASS |
| biomd0000000007 | 22 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000008 | 5 | PASS | 0.09344 | 0.001117 |  | 0.07582 | PASS |
| biomd0000000009 | 26 | PASS | 0.1307 | 0.002086 |  | 0.0831 | PASS |
| biomd0000000010 | 8 | PASS | 0.09176 | 0.005501 |  | 0.2836 | PASS |
| biomd0000000011 | 22 | PASS | 0.1243 | 0.001063 |  | 0.05605 | PASS |
| biomd0000000012 | 6 | PASS | 0.9553 | 0.0008713 |  | 0.08316 | PASS |
| biomd0000000013 | 27 | PASS | 0.3012 | 0.004439 |  | 0.6861 | PASS |
| biomd0000000014 | 86 | PASS | 0.4521 | 0.004516 |  | 0.4551 | PASS |
| biomd0000000015 | 18 | PASS | 0.2281 | 0.0008585 |  | 0.2826 | PASS |
| biomd0000000016 | 7 | PASS | 0.05205 | 0.001109 |  | 0.06216 | PASS |
| biomd0000000017 | 19 | PASS | 0.2245 | 0.002184 |  | 0.4919 | PASS |
| biomd0000000018 | 33 | PASS | 0.2386 | 0.001843 |  | 0.3499 | PASS |
| biomd0000000019 | 100 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000020 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000021 | 10 | PASS | 0.08823 | 0.001094 |  | 0.1307 | PASS |
| biomd0000000022 | 13 | PASS | 0.1692 | 0.001308 |  | 0.1637 | PASS |
| biomd0000000023 | 13 | PASS | 0.2131 | 0.0009468 |  | 0.2146 | PASS |
| biomd0000000026 | 11 | PASS | 0.0681 | 0.001501 |  | 0.03777 | PASS |
| biomd0000000027 | 5 | PASS | 0.0731 | 0.0008735 |  | 0.06632 | PASS |
| biomd0000000028 | 16 | PASS | 0.08369 | 0.002118 |  | 0.04955 | PASS |
| biomd0000000029 | 6 | PASS | 0.09604 | 0.0008395 |  | 0.1367 | PASS |
| biomd0000000030 | 18 | PASS | 0.09386 | 0.002168 |  | 0.05531 | PASS |
| biomd0000000031 | 6 | PASS | 0.05114 | 0.0008944 |  | 0.06358 | PASS |
| biomd0000000032 | 37 | PASS | 0.1982 | 0.006945 |  | 0.101 | PASS |
| biomd0000000033 | 32 | PASS | 0.151 | 0.003388 |  | 0.3672 | PASS |
| biomd0000000035 | 10 | PASS | 0.07671 | 0.003886 |  | 0.04914 | PASS |
| biomd0000000036 | 3 | PASS | 0.04466 | 0.001355 |  | 0.0459 | PASS |
| biomd0000000037 | 12 | PASS | 0.07602 | 0.001546 |  | 0.05133 | PASS |
| biomd0000000038 | 17 | PASS | 0.08452 | 0.00281 |  | 0.0682 | PASS |
| biomd0000000039 | 5 | PASS | 0.06561 | 0.001497 |  | 0.07018 | PASS |
| biomd0000000040 | 5 | PASS | 0.04866 | 0.001962 |  | 0.04213 | PASS |
| biomd0000000041 | 10 | PASS | 0.1423 | 0.001696 |  | 0.2781 | PASS |
| biomd0000000042 | 15 | PASS | 0.1245 | 0.01755 |  | 0.7417 | PASS |
| biomd0000000043 | 5 | PASS | 0.07322 | 0.006268 |  | 0.1675 | PASS |
| biomd0000000044 | 4 | PASS | 0.08433 | 0.003743 |  | 0.1075 | PASS |
| biomd0000000045 | 4 | PASS | 0.07582 | 0.001455 |  | 0.07351 | PASS |
| biomd0000000046 | 16 | PASS | 0.0543 | 0.001079 |  | 0.04523 | PASS |
| biomd0000000047 | 2 | PASS | 0.04516 | 0.0008538 |  | 0.05951 | PASS |
| biomd0000000048 | 23 | PASS | 0.1466 | 0.00163 |  | 0.08844 | PASS |
| biomd0000000049 | 99 | PASS | 0.3476 | 0.003223 |  | 0.4871 | PASS |
| biomd0000000050 | 14 | PASS | 0.07228 | 0.001134 |  | 0.04637 | PASS |
| biomd0000000051 | 18 | PASS | 0.2503 | 0.00418 |  | 1.095 | PASS |
| biomd0000000052 | 11 | PASS | 0.0603 | 0.001018 |  | 0.03731 | PASS |
| biomd0000000053 | 6 | PASS | 0.08847 | 0.000946 |  | 0.07587 | PASS |
| biomd0000000054 | 3 | PASS | 0.0651 | 0.0007564 |  | 0.07699 | PASS |
| biomd0000000055 | 13 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000056 | 54 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000057 | 6 | PASS | 0.06209 | 0.001097 |  | 0.1288 | PASS |
| biomd0000000058 | 4 | PASS | 0.1323 | 0.001092 |  | 0.125 | PASS |
| biomd0000000059 | 6 | PASS | 1.223 | 0.001338 |  | 0.5883 | PASS |
| biomd0000000060 | 4 | PASS | 0.05112 | 0.001466 |  | 0.04691 | PASS |
| biomd0000000061 | 25 | PASS | 0.191 | 0.004718 |  | 1.033 | PASS |
| biomd0000000062 | 4 | PASS | 0.07466 | 0.001323 |  | 0.08218 | PASS |
| biomd0000000063 | 9 | PASS | 0.3028 | 0.001483 |  | 0.4108 | PASS |
| biomd0000000064 | 26 | PASS | 0.2728 | 0.005838 |  | 2.281 | PASS |
| biomd0000000065 | 9 | PASS | 0.1106 | 0.001302 |  | 0.1355 | PASS |
| biomd0000000066 | 11 | PASS | 0.1856 | 0.001095 |  | 0.2401 | PASS |
| biomd0000000067 | 8 | PASS | 0.08699 | 0.00154 |  | 0.0631 | PASS |
| biomd0000000068 | 9 | PASS | 0.06671 | 0.0008202 |  | 0.04142 | PASS |
| biomd0000000069 | 10 | PASS | 0.08443 | 0.00103 |  | 0.1333 | PASS |
| biomd0000000070 | 45 | PASS | 0.3139 | 0.004548 |  | 1.731 | PASS |
| biomd0000000071 | 27 | PASS | 0.6233 | 0.002396 |  | 2.274 | PASS |
| biomd0000000072 | 7 | PASS | 0.04905 | 0.002707 |  | 0.03118 | PASS |
| biomd0000000073 | 16 | PASS | 0.2381 | 0.001408 |  | 0.2226 | PASS |
| biomd0000000074 | 19 | PASS | 0.2163 | 0.001184 |  | 0.2372 | PASS |
| biomd0000000075 | 13 | PASS | 1.418 | 0.002486 |  | 0.1719 | PASS |
| biomd0000000076 | 3 | PASS | 0.06078 | 0.0009697 |  | 0.04725 | PASS |
| biomd0000000077 | 8 | PASS | 0.06047 | 0.003482 |  | 0.04239 | PASS |
| biomd0000000078 | 16 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000079 | 3 | PASS | 0.06526 | 0.001314 |  | 0.05283 | PASS |
| biomd0000000080 | 10 | PASS | 0.05373 | 0.001453 |  | 0.03336 | PASS |
| biomd0000000081 | 23 | DIFF: bng3 wrong (third engine roadrunner, third engine copasi) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000082 | 10 | PASS | 0.05312 | 0.0009457 |  | 0.03327 | PASS |
| biomd0000000083 | 19 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000084 | 8 | PASS | 0.07829 | 0.0009659 |  | 0.06752 | PASS |
| biomd0000000085 | 17 | PASS | 0.1171 | 0.001773 |  | 0.06606 | PASS |
| biomd0000000086 | 17 | PASS | 0.09913 | 0.001823 |  | 0.07006 | PASS |
| biomd0000000087 | 55 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000088 | 105 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000089 | 16 | PASS | 0.2166 | 0.001979 |  | 0.1796 | PASS |
| biomd0000000090 | 26 | PASS | 0.1529 | 0.002071 |  | 0.1159 | PASS |
| biomd0000000091 | 16 | PASS | 0.102 | 0.002438 |  | 0.07188 | PASS |
| biomd0000000092 | 4 | PASS | 0.03679 | 0.0007403 |  | 0.02191 | PASS |
| biomd0000000093 | 34 | PASS | 0.2454 | 0.001202 |  | 0.3189 | PASS |
| biomd0000000094 | 34 | PASS | 0.1976 | 0.001375 |  | 0.313 | PASS |
| biomd0000000095 | 19 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000096 | 19 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000097 | 19 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000098 | 2 | PASS | 0.0607 | 0.005278 |  | 0.09713 | PASS |
| biomd0000000099 | 7 | PASS | 0.06188 | 0.001368 |  | 0.03059 | PASS |
| biomd0000000100 | 5 | PASS | 0.09908 | 0.00463 |  | 0.1676 | PASS |
| biomd0000000101 | 6 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000102 | 13 | PASS | 0.1275 | 0.001168 |  | 0.06804 | PASS |
| biomd0000000103 | 17 | PASS | 0.161 | 0.001366 |  | 0.1026 | PASS |
| biomd0000000104 | 6 | PASS | 0.04488 | 0.002258 |  | 0.03769 | PASS |
| biomd0000000105 | 39 | PASS | 0.2045 | 0.001016 |  | 0.1882 | PASS |
| biomd0000000106 | 25 | PASS | 0.1464 | 0.002991 |  | 0.3453 | PASS |
| biomd0000000107 | 14 | PASS | 0.151 | 0.001504 |  | 0.1452 | PASS |
| biomd0000000108 | 9 | PASS | 0.0901 | 0.001011 |  | 0.06786 | PASS |
| biomd0000000109 | 57 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000110 | 15 | PASS | 0.1108 | 0.001993 |  | 0.1248 | PASS |
| biomd0000000111 | 10 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000112 | 10 | PASS | 0.07951 | 0.001582 |  | 0.06596 | PASS |
| biomd0000000113 | 4 | PASS | 0.07904 | 0.005226 |  | 0.1209 | PASS |
| biomd0000000114 | 2 | PASS | 0.051 | 0.0009847 |  | 0.0383 | PASS |
| biomd0000000115 | 2 | PASS | 0.0547 | 0.001513 |  | 0.04754 | PASS |
| biomd0000000116 | 6 | PASS | 0.05249 | 0.0005546 |  | 0.06409 | PASS |
| biomd0000000117 | 2 | PASS | 0.05858 | 0.005012 |  | 0.09216 | PASS |
| biomd0000000118 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000119 | 1 | PASS | 0.09262 | 0.0008478 |  | 0.1 | PASS |
| biomd0000000120 | 5 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000121 | 6 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000122 | 14 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000123 | 14 | PASS | 0.07471 | 0.001388 |  | 0.1222 | PASS |
| biomd0000000124 | 2 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000125 | 5 | PASS | 0.04813 | 0.002515 |  | 0.02949 | PASS |
| biomd0000000126 | 9 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000127 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000128 | 3 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000129 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000130 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000131 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000132 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000133 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000134 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000135 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000136 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000137 | 21 | UNSUPPORTED (bngsim: ModelError: Model contains fast="true" reaction(s) [reaction:R12], a fast-equilibrium constraint bngsim cannot honor und) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000138 | 1 | PASS | 0.05743 | 0.0005977 |  | 0.07929 | PASS |
| biomd0000000139 | 24 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000140 | 24 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000141 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000142 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000143 | 20 | PASS | 0.1165 | 0.002219 |  | 0.1613 | PASS |
| biomd0000000144 | 18 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000145 | 7 | PASS | 0.1149 | 0.001538 |  | 0.09528 | PASS |
| biomd0000000146 | 36 | PASS | 0.2792 | 0.003259 |  | 0.4147 | PASS |
| biomd0000000147 | 24 | PASS | 0.1862 | 0.001132 |  | 0.06319 | PASS |
| biomd0000000148 | 7 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000149 | 28 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000150 | 4 | PASS | 0.04343 | 0.001011 |  | 0.02461 | PASS |
| biomd0000000151 | 68 | PASS | 0.2838 | 0.00148 |  | 0.1606 | PASS |
| biomd0000000152 | 64 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000153 | 75 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000154 | 2 | UNSUPPORTED (bngsim: ModelError: Failed to load SBML file /tmp/wish/bench-job-hhsnkug7/sbml/BIOMD0000000154_url.xml: Model contains construct) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000155 | 2 | UNSUPPORTED (bngsim: ModelError: Failed to load SBML file /tmp/wish/bench-job-e0ayhkk2/sbml/BIOMD0000000155_url.xml: Model contains construct) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000156 | 3 | PASS | 0.04187 | 0.001146 |  | 0.02321 | PASS |
| biomd0000000157 | 3 | PASS | 0.04903 | 0.002261 |  | 0.03203 | PASS |
| biomd0000000158 | 3 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000159 | 3 | PASS | 0.04362 | 0.0009313 |  | 0.02428 | PASS |
| biomd0000000160 | 25 | PASS | 0.1504 | 0.001637 |  | 0.108 | PASS |
| biomd0000000161 | 46 | PASS | 1.323 | 0.006187 |  | 0.7772 | PASS |
| biomd0000000162 | 32 | PASS | 0.897 | 0.009128 |  | 1.687 | PASS |
| biomd0000000163 | 16 | PASS | 0.1208 | 0.001553 |  | 0.1056 | PASS |
| biomd0000000164 | 26 | PASS | 1.349 | 0.00345 |  | 0.3751 | PASS |
| biomd0000000165 | 37 | PASS | 1.188 | 0.003335 |  | 0.3653 | PASS |
| biomd0000000166 | 3 | PASS | 0.08771 | 0.006488 |  | 0.1527 | PASS |
| biomd0000000167 | 9 | PASS | 0.9468 | 0.001998 |  | 0.1141 | PASS |
| biomd0000000168 | 7 | PASS | 0.08956 | 0.001186 |  | 0.08933 | PASS |
| biomd0000000169 | 11 | PASS | 0.1245 | 0.00087 |  | 0.1019 | PASS |
| biomd0000000170 | 7 | PASS | 0.1004 | 0.001312 |  | 0.06866 | PASS |
| biomd0000000171 | 12 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000172 | 25 | PASS | 0.222 | 0.003192 |  | 0.9657 | PASS |
| biomd0000000173 | 26 | PASS | 1.254 | 0.001826 |  | 0.1061 | PASS |
| biomd0000000174 | 4 | PASS | 0.07646 | 0.0006531 |  | 0.06074 | PASS |
| biomd0000000175 | 120 | PASS | 0.5747 | 0.01076 |  | 3.197 | PASS |
| biomd0000000176 | 25 | PASS | 0.2037 | 0.001364 |  | 0.5915 | PASS |
| biomd0000000177 | 28 | PASS | 0.2747 | 0.003255 |  | 0.9973 | PASS |
| biomd0000000178 | 6 | PASS | 0.04671 | 0.0009168 |  | 0.02406 | PASS |
| biomd0000000179 | 7 | PASS | 0.9439 | 0.002616 |  | 0.06216 | PASS |
| biomd0000000180 | 8 | PASS | 0.9523 | 0.002243 |  | 0.05586 | PASS |
| biomd0000000181 | 6 | PASS | 0.09959 | 0.001152 |  | 0.07648 | PASS |
| biomd0000000182 | 37 | PASS | 0.2717 | 0.002079 |  | 0.6172 | PASS |
| biomd0000000183 | 67 | PASS | 0.5053 | 0.01062 |  | 2.565 | PASS |
| biomd0000000184 | 3 | PASS | 0.07163 | 0.001503 |  | 0.07308 | PASS |
| biomd0000000185 | 8 | PASS | 0.09426 | 0.001198 |  | 0.09984 | PASS |
| biomd0000000186 | 11 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000187 | 11 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000188 | 20 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000189 | 18 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000190 | 11 | PASS | 0.1822 | 0.001256 |  | 0.2019 | PASS |
| biomd0000000191 | 3 | PASS | 0.07771 | 0.001008 |  | 0.07022 | PASS |
| biomd0000000192 | 13 | PASS | 0.083 | 0.00193 |  | 0.1079 | PASS |
| biomd0000000193 | 8 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000194 | 5 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000195 | 11 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000197 | 7 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000198 | 12 | PASS | 0.08001 | 0.00203 |  | 0.071 | PASS |
| biomd0000000199 | 15 | PASS | 0.07637 | 0.001759 |  | 0.08485 | PASS |
| biomd0000000200 | 22 | REFERENCE_FAILED (bng3: RuntimeError: Failed to parse expression: 1-((Yp^Hill)/((2.333*(SetYp^Hill))+(Yp^Hill)))) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000201 | 26 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000202 | 9 | PASS | 0.08862 | 0.001647 |  | 0.1309 | PASS |
| biomd0000000203 | 12 | PASS | 0.1074 | 0.0008675 |  | 0.07044 | PASS |
| biomd0000000204 | 12 | PASS | 0.08003 | 0.0008484 |  | 0.06662 | PASS |
| biomd0000000205 | 194 | PASS | 0.5526 | 0.01104 |  | 0.4332 | PASS |
| biomd0000000206 | 9 | PASS | 0.07974 | 0.03198 |  | 1.33 | PASS |
| biomd0000000207 | 6 | PASS | 0.08477 | 0.001118 |  | 0.07236 | PASS |
| biomd0000000208 | 6 | PASS | 0.9258 | 0.002098 |  | 0.05249 | PASS |
| biomd0000000209 | 20 | PASS | 0.1511 | 0.000883 |  | 0.08408 | PASS |
| biomd0000000210 | 18 | PASS | 0.07778 | 0.001212 |  | 0.1151 | PASS |
| biomd0000000211 | 27 | PASS | 0.2886 | 0.004558 |  | 1.044 | PASS |
| biomd0000000212 | 31 | PASS | 0.146 | 0.001487 |  | 0.198 | PASS |
| biomd0000000213 | 14 | PASS | 0.1135 | 0.000889 |  | 0.1261 | PASS |
| biomd0000000214 | 16 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000215 | 7 | PASS | 0.09869 | 0.001382 |  | 0.114 | PASS |
| biomd0000000216 | 6 | PASS | 0.1088 | 0.001236 |  | 0.07558 | PASS |
| biomd0000000217 | 22 | PASS | 0.4165 | 0.002439 |  | 1.041 | PASS |
| biomd0000000218 | 13 | REFERENCE_FAILED (bng3: RuntimeError: Could not parse .net species pattern: @comp1:ssa()) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000219 | 13 | REFERENCE_FAILED (bng3: RuntimeError: Could not parse .net species pattern: @comp1:ssa()) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000220 | 58 | PASS | 0.23 | 0.0009224 |  | 0.1653 | PASS |
| biomd0000000221 | 12 | PASS | 0.1802 | 0.001755 |  | 0.2434 | PASS |
| biomd0000000222 | 12 | PASS | 0.1846 | 0.00172 |  | 0.2362 | PASS |
| biomd0000000223 | 86 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000224 | 4 | PASS | 0.06563 | 0.001297 |  | 0.06337 | PASS |
| biomd0000000225 | 5 | PASS | 0.09025 | 0.001856 |  | 0.1205 | PASS |
| biomd0000000226 | 24 | PASS | 0.1405 | 0.0006176 |  | 0.07026 | PASS |
| biomd0000000227 | 60 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000228 | 9 | PASS | 0.1322 | 0.0006966 |  | 0.07116 | PASS |
| biomd0000000229 | 7 | PASS | 0.07263 | 0.001107 |  | 0.03678 | PASS |
| biomd0000000230 | 26 | PASS | 0.1891 | 0.0008266 |  | 0.08046 | PASS |
| biomd0000000231 | 6 | PASS | 0.05434 | 0.0009205 |  | 0.05593 | PASS |
| biomd0000000232 | 14 | PASS | 0.1045 | 0.001418 |  | 0.1046 | PASS |
| biomd0000000233 | 4 | PASS | 0.04255 | 0.001204 |  | 0.03029 | PASS |
| biomd0000000234 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000235 | 622 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000236 | 7 | PASS | 0.1328 | 0.001145 |  | 0.1304 | PASS |
| biomd0000000237 | 26 | PASS | 1.18 | 0.003093 |  | 0.1675 | PASS |
| biomd0000000238 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000239 | 59 | PASS | 0.4529 | 0.004076 |  | 3.458 | PASS |
| biomd0000000240 | 6 | PASS | 0.1032 | 0.0009001 |  | 0.08198 | PASS |
| biomd0000000241 | 5 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000242 | 6 | PASS | 0.1034 | 0.001087 |  | 0.09771 | PASS |
| biomd0000000243 | 23 | PASS | 0.1 | 0.002736 |  | 0.05631 | PASS |
| biomd0000000244 | 47 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000245 | 11 | PASS | 0.1848 | 0.001182 |  | 0.208 | PASS |
| biomd0000000246 | 29 | PASS | 1.25 | 0.008709 |  | 18.37 | PASS |
| biomd0000000247 | 31 | PASS | 0.4688 | 0.007265 |  | 2.516 | PASS |
| biomd0000000248 | 9 | PASS | 1.184 | 0.002971 |  | 0.3417 | PASS |
| biomd0000000249 | 9 | PASS | 0.1322 | 0.002837 |  | 0.2088 | PASS |
| biomd0000000250 | 49 | PASS | 0.2217 | 0.001258 |  | 0.5074 | PASS |
| biomd0000000251 | 10 | PASS | 0.09682 | 0.001054 |  | 0.0776 | PASS |
| biomd0000000252 | 4 | PASS | 0.0465 | 0.004811 |  | 0.06769 | PASS |
| biomd0000000253 | 6 | PASS | 0.1013 | 0.001126 |  | 0.1618 | PASS |
| biomd0000000254 | 4 | PASS | 0.04863 | 0.0008183 |  | 0.03267 | PASS |
| biomd0000000255 | 504 | PASS | 2.29 | 0.02568 |  | 2.999 | PASS |
| biomd0000000256 | 27 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000257 | 11 | PASS | 0.08398 | 0.001096 |  | 0.06258 | PASS |
| biomd0000000258 | 3 | PASS | 0.06345 | 0.001036 |  | 0.06334 | PASS |
| biomd0000000259 | 17 | PASS | 0.1195 | 0.001736 |  | 0.06009 | PASS |
| biomd0000000260 | 17 | PASS | 0.1172 | 0.001673 |  | 0.06185 | PASS |
| biomd0000000261 | 17 | PASS | 0.1249 | 0.001653 |  | 0.06002 | PASS |
| biomd0000000262 | 11 | PASS | 1.176 | 0.002043 |  | 0.06027 | PASS |
| biomd0000000263 | 11 | PASS | 1.217 | 0.001925 |  | 0.067 | PASS |
| biomd0000000264 | 14 | PASS | 1.225 | 0.002316 |  | 0.119 | PASS |
| biomd0000000265 | 23 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000266 | 8 | PASS | 0.1577 | 0.001139 |  | 0.1603 | PASS |
| biomd0000000267 | 4 | PASS | 0.04171 | 0.0008301 |  | 0.02101 | PASS |
| biomd0000000268 | 44 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000269 | 18 | PASS | 0.1225 | 0.001096 |  | 0.1041 | PASS |
| biomd0000000270 | 33 | PASS | 0.1783 | 0.004382 |  | 0.08047 | PASS |
| biomd0000000271 | 6 | PASS | 0.05784 | 0.0009593 |  | 0.02979 | PASS |
| biomd0000000272 | 6 | PASS | 0.05781 | 0.0008339 |  | 0.02928 | PASS |
| biomd0000000273 | 19 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000274 | 3 | PASS | 0.04564 | 0.0007647 |  | 0.03349 | PASS |
| biomd0000000275 | 5 | PASS | 0.08058 | 0.001615 |  | 0.06818 | PASS |
| biomd0000000276 | 3 | PASS | 1.178 | 0.001431 |  | 0.1233 | PASS |
| biomd0000000277 | 3 | PASS | 1.335 | 0.001437 |  | 0.1251 | PASS |
| biomd0000000278 | 3 | PASS | 0.9367 | 0.001829 |  | 0.06526 | PASS |
| biomd0000000279 | 3 | PASS | 0.07749 | 0.002947 |  | 0.07313 | PASS |
| biomd0000000280 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000281 | 32 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000282 | 6 | PASS | 0.04458 | 0.001344 |  | 0.03394 | PASS |
| biomd0000000283 | 4 | PASS | 0.04127 | 0.0011 |  | 0.03007 | PASS |
| biomd0000000284 | 9 | PASS | 0.08883 | 0.0009462 |  | 0.06409 | PASS |
| biomd0000000285 | 27 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000286 | 59 | PASS | 1.226 | 0.003335 |  | 0.1882 | PASS |
| biomd0000000287 | 23 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000288 | 19 | PASS | 0.1884 | 0.002494 |  | 0.2386 | PASS |
| biomd0000000289 | 5 | PASS | 0.0692 | 0.00123 |  | 0.04417 | PASS |
| biomd0000000290 | 5 | PASS | 0.07488 | 0.001224 |  | 0.05087 | PASS |
| biomd0000000291 | 10 | PASS | 0.05972 | 0.001249 |  | 0.06857 | PASS |
| biomd0000000292 | 6 | PASS | 0.06117 | 0.001029 |  | 0.04799 | PASS |
| biomd0000000293 | 136 | PASS | 0.4444 | 0.005404 |  | 0.8945 | PASS |
| biomd0000000294 | 11 | PASS | 0.1459 | 0.00287 |  | 0.2725 | PASS |
| biomd0000000295 | 5 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000296 | 7 | PASS | 0.08545 | 0.001043 |  | 0.08581 | PASS |
| biomd0000000297 | 19 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000298 | 10 | PASS | 0.105 | 0.0009802 |  | 0.07466 | PASS |
| biomd0000000299 | 3 | PASS | 0.04604 | 0.001177 |  | 0.03565 | PASS |
| biomd0000000300 | 16 | PASS | 0.2028 | 0.001291 |  | 0.2136 | PASS |
| biomd0000000301 | 8 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000302 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000303 | 42 | PASS | 0.2348 | 0.001373 |  | 0.2208 | PASS |
| biomd0000000304 | 5 | PASS | 0.1351 | 0.0005478 |  | 0.1312 | PASS |
| biomd0000000305 | 9 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000306 | 5 | PASS | 0.07957 | 0.0006387 |  | 0.1113 | PASS |
| biomd0000000307 | 5 | PASS | 0.07372 | 0.0006244 |  | 0.114 | PASS |
| biomd0000000308 | 6 | PASS | 0.05328 | 0.0008404 |  | 0.05601 | PASS |
| biomd0000000309 | 4 | PASS | 0.06699 | 0.001029 |  | 0.09913 | PASS |
| biomd0000000310 | 4 | PASS | 0.07434 | 0.000624 |  | 0.09846 | PASS |
| biomd0000000311 | 4 | PASS | 0.06766 | 0.0008638 |  | 0.1505 | PASS |
| biomd0000000312 | 3 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000313 | 16 | PASS | 0.09673 | 0.001251 |  | 0.06181 | PASS |
| biomd0000000314 | 12 | PASS | 0.07356 | 0.001498 |  | 0.05181 | PASS |
| biomd0000000315 | 20 | PASS | 0.1552 | 0.001954 |  | 0.059 | PASS |
| biomd0000000316 | 3 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000317 | 4 | PASS | 0.06281 | 0.004316 |  | 0.05876 | PASS |
| biomd0000000318 | 7 | PASS | 0.1175 | 0.002555 |  | 0.1004 | PASS |
| biomd0000000319 | 3 | PASS | 0.05963 | 0.0008255 |  | 0.04449 | PASS |
| biomd0000000320 | 9 | PASS | 0.1222 | 0.001302 |  | 0.1565 | PASS |
| biomd0000000321 | 3 | PASS | 0.07773 | 0.0009293 |  | 0.08938 | PASS |
| biomd0000000322 | 4 | PASS | 0.06438 | 0.001118 |  | 0.04082 | PASS |
| biomd0000000323 | 3 | PASS | 0.0679 | 0.001434 |  | 0.05555 | PASS |
| biomd0000000324 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000325 | 6 | PASS | 0.06741 | 0.0008572 |  | 0.04545 | PASS |
| biomd0000000326 | 71 | PASS | 1.382 | 0.005521 |  | 0.4916 | PASS |
| biomd0000000327 | 8 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000328 | 18 | PASS | 0.1371 | 0.001159 |  | 0.2201 | PASS |
| biomd0000000329 | 3 | PASS | 0.07144 | 0.002044 |  | 0.06938 | PASS |
| biomd0000000330 | 5 | PASS | 0.07029 | 0.001343 |  | 0.06467 | PASS |
| biomd0000000331 | 7 | PASS | 0.0715 | 0.003714 |  | 0.1256 | PASS |
| biomd0000000332 | 78 | PASS | 0.271 | 0.002798 |  | 0.809 | PASS |
| biomd0000000333 | 54 | PASS | 0.1856 | 0.002141 |  | 0.5413 | PASS |
| biomd0000000334 | 74 | PASS | 0.2255 | 0.003098 |  | 0.8679 | PASS |
| biomd0000000335 | 34 | PASS | 0.1442 | 0.001272 |  | 0.08071 | PASS |
| biomd0000000336 | 18 | PASS | 0.06715 | 0.003429 |  | 0.05736 | PASS |
| biomd0000000337 | 3 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000338 | 54 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000339 | 54 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000340 | 54 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000341 | 3 | PASS | 0.04157 | 0.0008614 |  | 0.02905 | PASS |
| biomd0000000342 | 21 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000343 | 26 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000344 | 54 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000345 | 13 | PASS | 0.1671 | 0.001102 |  | 0.2865 | PASS |
| biomd0000000346 | 2 | PASS | 0.03513 | 0.001247 |  | 0.02855 | PASS |
| biomd0000000347 | 26 | PASS | 0.1961 | 0.0018 |  | 0.2044 | PASS |
| biomd0000000348 | 7 | PASS | 0.2612 | 0.0007324 |  | 0.4066 | PASS |
| biomd0000000349 | 7 | PASS | 0.2503 | 0.0007432 |  | 0.3337 | PASS |
| biomd0000000350 | 14 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000351 | 6 | PASS | 0.951 | 0.001474 |  | 0.0948 | PASS |
| biomd0000000352 | 6 | PASS | 0.07989 | 0.0008491 |  | 0.1063 | PASS |
| biomd0000000353 | 28 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000354 | 6 | PASS | 0.1057 | 0.001104 |  | 0.08823 | PASS |
| biomd0000000355 | 9 | PASS | 0.137 | 0.001164 |  | 0.1277 | PASS |
| biomd0000000356 | 32 | PASS | 0.2704 | 0.001517 |  | 0.3399 | PASS |
| biomd0000000357 | 9 | PASS | 0.05474 | 0.001175 |  | 0.03091 | PASS |
| biomd0000000358 | 12 | PASS | 0.07672 | 0.002745 |  | 0.06852 | PASS |
| biomd0000000359 | 9 | PASS | 0.0518 | 0.00188 |  | 0.03847 | PASS |
| biomd0000000360 | 9 | PASS | 0.05872 | 0.001842 |  | 0.03807 | PASS |
| biomd0000000361 | 8 | PASS | 0.04741 | 0.001744 |  | 0.02986 | PASS |
| biomd0000000362 | 34 | PASS | 0.1005 | 0.001143 |  | 0.06524 | PASS |
| biomd0000000363 | 4 | PASS | 0.0359 | 0.0007537 |  | 0.02114 | PASS |
| biomd0000000364 | 14 | PASS | 0.06937 | 0.001405 |  | 0.04249 | PASS |
| biomd0000000365 | 30 | PASS | 0.08885 | 0.002058 |  | 0.06564 | PASS |
| biomd0000000366 | 12 | PASS | 0.07714 | 0.001352 |  | 0.06872 | PASS |
| biomd0000000367 | 3 | PASS | 0.04226 | 0.000905 |  | 0.03396 | PASS |
| biomd0000000368 | 8 | PASS | 0.0511 | 0.001046 |  | 0.04886 | PASS |
| biomd0000000369 | 7 | PASS | 0.05039 | 0.001616 |  | 0.05098 | PASS |
| biomd0000000370 | 32 | PASS | 0.1755 | 0.00348 |  | 0.3869 | PASS |
| biomd0000000371 | 3 | PASS | 0.04481 | 0.0007984 |  | 0.04938 | PASS |
| biomd0000000372 | 6 | PASS | 1.024 | 0.0008443 |  | 0.06606 | PASS |
| biomd0000000373 | 7 | DIFF: unattributed (no check decided) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000374 | 5 | DIFF: both wrong (tight tolerance) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000375 | 5 | DIFF: unattributed (no check decided) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000376 | 11 | DIFF: unattributed (no check decided) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000377 | 4 | PASS | 0.08434 | 0.02563 |  | 0.4305 | PASS |
| biomd0000000378 | 6 | PASS | 0.1043 | 0.02202 |  | 0.8878 | PASS |
| biomd0000000379 | 12 | PASS | 0.1323 | 0.000928 |  | 0.1232 | PASS |
| biomd0000000380 | 16 | PASS | 1.056 | 0.0008083 |  | 0.1414 | PASS |
| biomd0000000381 | 5 | PASS | 0.03624 | 0.001759 |  | 0.05754 | PASS |
| biomd0000000382 | 6 | PASS | 1.053 | 0.0008549 |  | 0.05243 | PASS |
| biomd0000000383 | 6 | PASS | 0.07889 | 0.001748 |  | 0.09518 | PASS |
| biomd0000000384 | 6 | PASS | 0.09627 | 0.001687 |  | 0.1117 | PASS |
| biomd0000000385 | 6 | PASS | 0.3613 | 0.03633 |  | 19.74 | PASS |
| biomd0000000386 | 6 | PASS | 0.3843 | 0.01156 |  | 2.073 | PASS |
| biomd0000000387 | 7 | PASS | 0.1793 | 0.003381 |  | 0.3429 | PASS |
| biomd0000000388 | 8 | PASS | 0.08693 | 0.001217 |  | 0.06613 | PASS |
| biomd0000000389 | 22 | PASS | 0.1065 | 0.001798 |  | 0.06888 | PASS |
| biomd0000000390 | 11 | PASS | 0.1194 | 0.001185 |  | 0.1454 | PASS |
| biomd0000000391 | 22 | PASS | 0.3213 | 0.007169 |  | 0.8975 | PASS |
| biomd0000000392 | 53 | PASS | 0.5856 | 0.007033 |  | 2.353 | PASS |
| biomd0000000393 | 58 | PASS | 0.4356 | 0.01064 |  | 2.406 | PASS |
| biomd0000000394 | 23 | PASS | 0.1643 | 0.001377 |  | 0.1314 | PASS |
| biomd0000000395 | 23 | PASS | 0.1297 | 0.001887 |  | 0.08157 | PASS |
| biomd0000000396 | 36 | PASS | 0.2249 | 0.001564 |  | 0.2842 | PASS |
| biomd0000000397 | 50 | PASS | 0.2536 | 0.00209 |  | 0.1037 | PASS |
| biomd0000000398 | 27 | PASS | 0.1457 | 0.001385 |  | 0.1476 | PASS |
| biomd0000000399 | 100 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000400 | 13 | PASS | 1.219 | 0.001743 |  | 0.1377 | PASS |
| biomd0000000401 | 3 | PASS | 0.07741 | 0.00228 |  | 0.07796 | PASS |
| biomd0000000402 | 4 | PASS | 0.9644 | 0.002684 |  | 0.143 | PASS |
| biomd0000000403 | 4 | PASS | 1.14 | 0.002805 |  | 0.1533 | PASS |
| biomd0000000404 | 29 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000405 | 6 | PASS | 0.05541 | 0.002593 |  | 0.03746 | PASS |
| biomd0000000406 | 49 | PASS | 0.3409 | 0.002745 |  | 1.013 | PASS |
| biomd0000000407 | 47 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000408 | 10 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000409 | 24 | PASS | 0.2304 | 0.001875 |  | 0.2391 | PASS |
| biomd0000000410 | 53 | PASS | 0.3515 | 0.001292 |  | 0.2599 | PASS |
| biomd0000000411 | 10 | PASS | 0.1672 | 0.003279 |  | 0.6316 | PASS |
| biomd0000000412 | 79 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000413 | 5 | PASS | 0.05226 | 0.0009576 |  | 0.03331 | PASS |
| biomd0000000414 | 1 | PASS | 0.0383 | 0.0007052 |  | 0.02397 | PASS |
| biomd0000000415 | 10 | PASS | 0.07208 | 0.0006875 |  | 0.09824 | PASS |
| biomd0000000416 | 32 | PASS | 0.2413 | 0.005153 |  | 0.7451 | PASS |
| biomd0000000417 | 1 | PASS | 0.06229 | 0.0007635 |  | 0.09 | PASS |
| biomd0000000418 | 1 | PASS | 0.08798 | 0.000531 |  | 0.06801 | PASS |
| biomd0000000419 | 3 | PASS | 0.149 | 0.0005494 |  | 0.1216 | PASS |
| biomd0000000420 | 2 | PASS | 0.09788 | 0.0005333 |  | 0.08345 | PASS |
| biomd0000000421 | 2 | PASS | 0.105 | 0.0005388 |  | 0.0894 | PASS |
| biomd0000000422 | 37 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000423 | 9 | PASS | 0.0635 | 0.001863 |  | 0.0747 | PASS |
| biomd0000000424 | 55 | UNSUPPORTED (bngsim: ModelError: Model contains fast="true" reaction(s) [reaction:R1, reaction:R2, reaction:R3, reaction:R4, reaction:R5, rea) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000425 | 1 | PASS | 0.04305 | 0.000871 |  | 0.02898 | PASS |
| biomd0000000426 | 34 | PASS | 0.3412 | 0.004336 |  | 1.699 | PASS |
| biomd0000000427 | 21 | PASS | 0.1525 | 0.002799 |  | 0.3242 | PASS |
| biomd0000000428 | 31 | PASS | 0.2328 | 0.004996 |  | 1.217 | PASS |
| biomd0000000429 | 15 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000430 | 27 | PASS | 0.1494 | 0.001907 |  | 0.07378 | PASS |
| biomd0000000431 | 27 | PASS | 0.1463 | 0.002306 |  | 0.07675 | PASS |
| biomd0000000432 | 11 | PASS | 0.1863 | 0.000846 |  | 0.1685 | PASS |
| biomd0000000433 | 11 | PASS | 0.2151 | 0.000821 |  | 0.1654 | PASS |
| biomd0000000434 | 34 | PASS | 0.2003 | 0.001665 |  | 0.1595 | PASS |
| biomd0000000435 | 4 | PASS | 0.0887 | 0.001418 |  | 0.06664 | PASS |
| biomd0000000436 | 13 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000437 | 61 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000438 | 10 | PASS | 0.06993 | 0.001543 |  | 0.08652 | PASS |
| biomd0000000439 | 20 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000440 | 11 | PASS | 0.1501 | 0.0007705 |  | 0.1204 | PASS |
| biomd0000000441 | 11 | PASS | 0.1504 | 0.0007834 |  | 0.118 | PASS |
| biomd0000000442 | 13 | PASS | 0.1703 | 0.0008453 |  | 0.1489 | PASS |
| biomd0000000443 | 19 | PASS | 0.2213 | 0.001248 |  | 0.1977 | PASS |
| biomd0000000444 | 18 | PASS | 0.1841 | 0.001217 |  | 0.1893 | PASS |
| biomd0000000445 | 32 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000446 | 27 | PASS | 1.155 | 0.006178 |  | 0.5146 | PASS |
| biomd0000000447 | 13 | PASS | 0.1281 | 0.0009995 |  | 0.05688 | PASS |
| biomd0000000448 | 27 | PASS | 0.1415 | 0.002811 |  | 0.1095 | PASS |
| biomd0000000449 | 27 | PASS | 0.1561 | 0.002976 |  | 0.1084 | PASS |
| biomd0000000450 | 53 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000451 | 94 | PASS | 0.4364 | 0.006376 |  | 1.514 | PASS |
| biomd0000000452 | 109 | PASS | 0.2979 | 0.003782 |  | 0.3586 | PASS |
| biomd0000000453 | 109 | PASS | 0.2186 | 0.003674 |  | 0.3761 | PASS |
| biomd0000000454 | 8 | PASS | 0.04663 | 0.000658 |  | 0.06522 | PASS |
| biomd0000000455 | 9 | PASS | 0.06574 | 0.0006603 |  | 0.06967 | PASS |
| biomd0000000456 | 11 | PASS | 0.05292 | 0.0006765 |  | 0.07235 | PASS |
| biomd0000000457 | 166 | REFERENCE_FAILED: bng3 refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000458 | 7 | PASS | 0.06694 | 0.001384 |  | 0.05612 | PASS |
| biomd0000000459 | 4 | PASS | 0.04749 | 0.001052 |  | 0.03554 | PASS |
| biomd0000000460 | 4 | PASS | 0.04755 | 0.001107 |  | 0.03478 | PASS |
| biomd0000000461 | 4 | PASS | 0.04867 | 0.001431 |  | 0.04275 | PASS |
| biomd0000000462 | 6 | PASS | 0.05882 | 0.0006839 |  | 0.04974 | PASS |
| biomd0000000463 | 39 | PASS | 0.2361 | 0.008523 |  | 0.9522 | PASS |
| biomd0000000464 | 14 | PASS | 0.1159 | 0.001102 |  | 0.1079 | PASS |
| biomd0000000465 | 16 | PASS | 0.121 | 0.001698 |  | 0.1304 | PASS |
| biomd0000000466 | 34 | PASS | 0.1869 | 0.005664 |  | 0.3261 | PASS |
| biomd0000000467 | 20 | PASS | 0.1171 | 0.001522 |  | 0.1112 | PASS |
| biomd0000000468 | 79 | PASS | 0.3476 | 0.02384 |  | 2.04 | PASS |
| biomd0000000469 | 786 | PASS | 9.697 | 0.08123 |  | 23.28 | PASS |
| biomd0000000470 | 786 | PASS | 9.675 | 0.0573 |  | 24.43 | PASS |
| biomd0000000471 | 657 | PASS | 7.4 | 0.05811 |  | 18.37 | PASS |
| biomd0000000472 | 657 | PASS | 7.327 | 0.04231 |  | 19.32 | PASS |
| biomd0000000473 | 713 | PASS | 7.941 | 0.04567 |  | 19.73 | PASS |
| biomd0000000474 | 133 | DIFF: bng3 wrong (third engine roadrunner) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000475 | 23 | PASS | 0.126 | 0.003405 |  | 0.06138 | PASS |
| biomd0000000476 | 16 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000477 | 43 | PASS | 0.215 | 0.002382 |  | 0.3033 | PASS |
| biomd0000000478 | 33 | PASS | 0.1355 | 0.004743 |  | 0.1438 | PASS |
| biomd0000000479 | 28 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000480 | 41 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000481 | 42 | PASS | 1.251 | 0.004518 |  | 0.461 | PASS |
| biomd0000000482 | 23 | PASS | 0.1809 | 0.002122 |  | 0.2102 | PASS |
| biomd0000000483 | 8 | PASS | 0.06455 | 0.0006267 |  | 0.05526 | PASS |
| biomd0000000484 | 2 | PASS | 0.03521 | 0.0007307 |  | 0.0229 | PASS |
| biomd0000000485 | 2 | PASS | 0.04958 | 0.0009711 |  | 0.04465 | PASS |
| biomd0000000486 | 2 | PASS | 0.03263 | 0.0005967 |  | 0.01856 | PASS |
| biomd0000000487 | 6 | PASS | 0.03579 | 0.0006169 |  | 0.02559 | PASS |
| biomd0000000488 | 69 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000489 | 53 | PASS | 0.2704 | 0.001068 |  | 0.1468 | PASS |
| biomd0000000490 | 33 | UNSUPPORTED (bngsim: ModelError: Model contains fast="true" reaction(s) [reaction:v1, reaction:v2, reaction:v3, reaction:v4, reaction:v5, rea) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000491 | 57 | PASS | 0.2351 | 0.001722 |  | 0.1596 | PASS |
| biomd0000000492 | 52 | PASS | 0.2296 | 0.001643 |  | 0.163 | PASS |
| biomd0000000493 | 3 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000494 | 80 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000495 | 11 | PASS | 0.1224 | 0.0006091 |  | 0.09831 | PASS |
| biomd0000000496 | 295 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000497 | 295 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000499 | 26 | PASS | 0.1982 | 0.002108 |  | 0.2025 | PASS |
| biomd0000000502 | 21 | PASS | 1 | 0.002172 |  | 0.2635 | PASS |
| biomd0000000503 | 76 | PASS | 0.3311 | 0.005636 |  | 2.177 | PASS |
| biomd0000000504 | 75 | PASS | 0.2991 | 0.001287 |  | 0.1758 | PASS |
| biomd0000000505 | 54 | PASS | 2.381 | 0.01689 |  | 11.44 | PASS |
| biomd0000000506 | 54 | PASS | 2.48 | 0.01677 |  | 10.94 | PASS |
| biomd0000000507 | 3 | PASS | 0.06233 | 0.001325 |  | 0.04187 | PASS |
| biomd0000000508 | 16 | PASS | 0.1204 | 0.002542 |  | 0.1303 | PASS |
| biomd0000000509 | 16 | PASS | 0.09617 | 0.003092 |  | 0.1541 | PASS |
| biomd0000000510 | 47 | PASS | 0.4625 | 0.007708 |  | 2.589 | PASS |
| biomd0000000511 | 46 | PASS | 0.4002 | 0.008517 |  | 2.812 | PASS |
| biomd0000000512 | 39 | UNSUPPORTED (bngsim: ModelError: Model contains fast="true" reaction(s) [reaction:vA_degr_b, reaction:vO_degr_b, reaction:vP_degr_b, reaction) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000513 | 31 | PASS | 0.285 | 0.005025 |  | 1.251 | PASS |
| biomd0000000514 | 46 | PASS | 0.3469 | 0.008346 |  | 2.724 | PASS |
| biomd0000000515 | 51 | PASS | 0.4459 | 0.008026 |  | 3.107 | PASS |
| biomd0000000516 | 50 | PASS | 0.4271 | 0.007929 |  | 3.039 | PASS |
| biomd0000000517 | 4 | PASS | 0.09595 | 0.0006336 |  | 0.0776 | PASS |
| biomd0000000518 | 4 | PASS | 0.09845 | 0.0006366 |  | 0.1136 | PASS |
| biomd0000000519 | 3 | PASS | 0.07238 | 0.0006122 |  | 0.07097 | PASS |
| biomd0000000520 | 3 | PASS | 0.06193 | 0.0006563 |  | 0.03748 | PASS |
| biomd0000000521 | 4 | PASS | 0.04911 | 0.0008505 |  | 0.03341 | PASS |
| biomd0000000522 | 16 | PASS | 0.1233 | 0.001533 |  | 0.09807 | PASS |
| biomd0000000523 | 18 | PASS | 0.1087 | 0.0008251 |  | 0.07503 | PASS |
| biomd0000000524 | 18 | PASS | 0.1077 | 0.001075 |  | 0.1107 | PASS |
| biomd0000000525 | 18 | PASS | 0.1286 | 0.0008262 |  | 0.08788 | PASS |
| biomd0000000526 | 18 | PASS | 0.1273 | 0.0007267 |  | 0.08471 | PASS |
| biomd0000000527 | 1 | PASS | 1.167 | 0.002908 |  | 0.03561 | PASS |
| biomd0000000528 | 13 | PASS | 1.042 | 0.0008771 |  | 0.2024 | PASS |
| biomd0000000529 | 13 | PASS | 1.176 | 0.001127 |  | 0.3437 | PASS |
| biomd0000000530 | 10 | PASS | 0.08716 | 0.001201 |  | 0.05187 | PASS |
| biomd0000000533 | 11 | PASS | 0.06418 | 0.001857 |  | 0.05788 | PASS |
| biomd0000000534 | 41 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000535 | 42 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000536 | 39 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000537 | 44 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000538 | 3 | PASS | 0.04437 | 0.001028 |  | 0.02636 | PASS |
| biomd0000000539 | 6 | PASS | 0.07348 | 0.01091 |  | 0.1014 | PASS |
| biomd0000000540 | 22 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000541 | 37 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000542 | 45 | PASS | 0.318 | 0.00509 |  | 1.141 | PASS |
| biomd0000000543 | 111 | PASS | 0.2498 | 0.003072 |  | 0.304 | PASS |
| biomd0000000544 | 108 | PASS | 0.2377 | 0.003013 |  | 0.2924 | PASS |
| biomd0000000545 | 14 | PASS | 0.09557 | 0.002108 |  | 0.06089 | PASS |
| biomd0000000546 | 3 | PASS | 0.1052 | 0.001751 |  | 0.01666 | PASS |
| biomd0000000547 | 12 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000548 | 3 | PASS | 0.04377 | 0.004808 |  | 0.05045 | PASS |
| biomd0000000549 | 2 | PASS | 0.05071 | 0.0009001 |  | 0.03171 | PASS |
| biomd0000000550 | 2 | PASS | 0.04347 | 0.0006249 |  | 0.02613 | PASS |
| biomd0000000551 | 2 | PASS | 1.171 | 0.002974 |  | 0.04674 | PASS |
| biomd0000000552 | 3 | PASS | 0.05241 | 0.00122 |  | 0.03504 | PASS |
| biomd0000000553 | 3 | PASS | 0.05295 | 0.001168 |  | 0.03278 | PASS |
| biomd0000000554 | 51 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000556 | 6 | PASS | 0.1365 | 0.001313 |  | 0.03814 | PASS |
| biomd0000000557 | 25 | PASS | 1.009 | 0.003407 |  | 0.3198 | PASS |
| biomd0000000558 | 2 | PASS | 0.8743 | 0.003641 |  | 0.06326 | PASS |
| biomd0000000559 | 90 | PASS | 0.197 | 0.004083 |  | 0.1213 | PASS |
| biomd0000000560 | 65 | PASS | 0.2748 | 0.001853 |  | 0.1854 | PASS |
| biomd0000000563 | 10 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000564 | 19 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000565 | 26 | PASS | 0.256 | 0.005402 |  | 1.13 | PASS |
| biomd0000000566 | 2 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000567 | 2 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000568 | 39 | PASS | 0.7384 | 0.02034 |  | 4.633 | PASS |
| biomd0000000569 | 21 | PASS | 0.2817 | 0.001412 |  | 0.3047 | PASS |
| biomd0000000570 | 20 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000571 | 76 | DIFF: bng3 wrong (third engine roadrunner, third engine copasi) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000572 | 26 | PASS | 0.3041 | 0.0168 |  | 4.207 | PASS |
| biomd0000000573 | 2 | PASS | 0.05794 | 0.002263 |  | 0.01763 | PASS |
| biomd0000000575 | 76 | PASS | 0.3928 | 0.003525 |  | 1.174 | PASS |
| biomd0000000576 | 42 | PASS | 0.2532 | 0.002817 |  | 0.1916 | PASS |
| biomd0000000577 | 32 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000578 | 76 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000579 | 240 | PASS | 0.5503 | 0.01968 |  | 6.296 | PASS |
| biomd0000000580 | 39 | PASS | 0.8726 | 0.003917 |  | 0.2002 | PASS |
| biomd0000000581 | 28 | PASS | 0.1517 | 0.001798 |  | 0.05706 | PASS |
| biomd0000000582 | 40 | PASS | 0.9958 | 0.004676 |  | 0.3508 | PASS |
| biomd0000000583 | 23 | PASS | 0.1322 | 0.003768 |  | 0.2606 | PASS |
| biomd0000000584 | 35 | PASS | 0.1266 | 0.002546 |  | 0.13 | PASS |
| biomd0000000585 | 23 | PASS | 0.05865 | 0.001457 |  | 0.06965 | PASS |
| biomd0000000586 | 10 | PASS | 0.08819 | 0.0009792 |  | 0.1124 | PASS |
| biomd0000000587 | 10 | PASS | 0.1481 | 0.0009509 |  | 0.1155 | PASS |
| biomd0000000588 | 76 | UNSUPPORTED (bngsim: ModelError: Model contains fast="true" reaction(s) [reaction:R1, reaction:R3, reaction:R4, reaction:R5, reaction:R6, rea) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000589 | 13 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000590 | 9 | PASS | 0.1643 | 0.001441 |  | 0.1543 | PASS |
| biomd0000000591 | 13 | PASS | 0.1071 | 0.001457 |  | 0.1202 | PASS |
| biomd0000000594 | 33 | PASS | 0.1793 | 0.001805 |  | 0.7443 | PASS |
| biomd0000000595 | 218 | PASS | 2.197 | 0.03097 |  | 8.221 | PASS |
| biomd0000000596 | 15 | PASS | 0.3735 | 0.001688 |  | 0.08367 | PASS |
| biomd0000000597 | 28 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000598 | 28 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000599 | 30 | PASS | 0.2541 | 0.002224 |  | 0.2286 | PASS |
| biomd0000000600 | 18 | PASS | 0.1661 | 0.0009346 |  | 0.08354 | PASS |
| biomd0000000602 | 56 | PASS | 0.3242 | 0.0007591 |  | 0.5964 | PASS |
| biomd0000000603 | 29 | PASS | 1.062 | 0.01535 |  | 2.577 | PASS |
| biomd0000000604 | 29 | PASS | 0.8115 | 0.01319 |  | 2.517 | PASS |
| biomd0000000605 | 29 | PASS | 0.9658 | 0.01369 |  | 2.279 | PASS |
| biomd0000000606 | 29 | PASS | 0.7939 | 0.01054 |  | 2.001 | PASS |
| biomd0000000607 | 29 | PASS | 0.9579 | 0.01259 |  | 2.297 | PASS |
| biomd0000000608 | 52 | REFERENCE_FAILED: bng3 refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000609 | 5 | PASS | 0.06469 | 0.001715 |  | 0.0353 | PASS |
| biomd0000000610 | 29 | PASS | 0.7718 | 0.004286 |  | 1.225 | PASS |
| biomd0000000611 | 66 | PASS | 0.245 | 0.002262 |  | 0.1569 | PASS |
| biomd0000000612 | 37 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000613 | 31 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000614 | 1 | PASS | 0.04809 | 0.0006093 |  | 0.02942 | PASS |
| biomd0000000615 | 4 | PASS | 1.408 | 0.0006415 |  | 0.0932 | PASS |
| biomd0000000616 | 4 | PASS | 1.009 | 0.002778 |  | 0.07435 | PASS |
| biomd0000000617 | 1 | PASS | 0.1121 | 0.0004468 |  | 0.1325 | PASS |
| biomd0000000618 | 52 | PASS | 0.2672 | 0.005472 |  | 0.4991 | PASS |
| biomd0000000620 | 35 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000621 | 35 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000622 | 11 | PASS | 0.116 | 0.001987 |  | 0.1286 | PASS |
| biomd0000000623 | 31 | PASS | 0.221 | 0.002911 |  | 0.3303 | PASS |
| biomd0000000624 | 7 | PASS | 0.05929 | 0.000843 |  | 0.04652 | PASS |
| biomd0000000625 | 19 | PASS | 0.204 | 0.001291 |  | 0.1134 | PASS |
| biomd0000000626 | 6 | PASS | 0.09459 | 0.001155 |  | 0.07749 | PASS |
| biomd0000000627 | 65 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000628 | 135 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000629 | 5 | PASS | 0.04212 | 0.0008151 |  | 0.02326 | PASS |
| biomd0000000630 | 6 | PASS | 0.0901 | 0.0008186 |  | 0.05095 | PASS |
| biomd0000000631 | 12 | PASS | 0.1702 | 0.00152 |  | 0.14 | PASS |
| biomd0000000632 | 9 | PASS | 0.1719 | 0.001466 |  | 0.0741 | PASS |
| biomd0000000634 | 69 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000635 | 80 | PASS | 0.3047 | 0.001821 |  | 0.4595 | PASS |
| biomd0000000636 | 78 | PASS | 1.089 | 0.003284 |  | 0.5163 | PASS |
| biomd0000000639 | 17 | PASS | 0.07457 | 0.0009296 |  | 0.07932 | PASS |
| biomd0000000640 | 45 | PASS | 1.012 | 0.003418 |  | 0.2663 | PASS |
| biomd0000000641 | 12 | PASS | 0.07111 | 0.001771 |  | 0.05738 | PASS |
| biomd0000000642 | 4 | PASS | 0.05146 | 0.00101 |  | 0.03951 | PASS |
| biomd0000000644 | 6 | PASS | 0.09982 | 0.002058 |  | 0.1001 | PASS |
| biomd0000000646 | 18 | PASS | 0.1685 | 0.002202 |  | 0.1515 | PASS |
| biomd0000000647 | 11 | PASS | 0.06888 | 0.002308 |  | 0.01773 | PASS |
| biomd0000000648 | 54 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000650 | 3 | PASS | 0.06253 | 0.004873 |  | 0.06767 | PASS |
| biomd0000000651 | 29 | PASS | 0.1298 | 0.004154 |  | 0.2926 | PASS |
| biomd0000000652 | 54 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000653 | 54 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000654 | 54 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000655 | 54 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000656 | 54 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000657 | 3 | PASS | 0.06075 | 0.01407 |  | 0.1765 | PASS |
| biomd0000000658 | 16 | PASS | 1.171 | 0.003196 |  | 0.1516 | PASS |
| biomd0000000659 | 7 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000660 | 20 | PASS | 0.2138 | 0.00735 |  | 0.304 | PASS |
| biomd0000000661 | 7 | PASS | 0.1216 | 0.003834 |  | 0.1223 | PASS |
| biomd0000000662 | 5 | PASS | 0.9477 | 0.001418 |  | 0.04316 | PASS |
| biomd0000000663 | 3 | PASS | 0.07682 | 0.001207 |  | 0.0257 | PASS |
| biomd0000000664 | 8 | PASS | 0.9587 | 0.003179 |  | 0.0562 | PASS |
| biomd0000000665 | 8 | PASS | 0.1131 | 0.002544 |  | 0.1004 | PASS |
| biomd0000000666 | 48 | PASS | 0.2936 | 0.01335 |  | 1.604 | PASS |
| biomd0000000667 | 103 | PASS | 0.4004 | 0.02715 |  | 0.2713 | PASS |
| biomd0000000668 | 14 | PASS | 0.1215 | 0.00121 |  | 0.07046 | PASS |
| biomd0000000669 | 7 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000670 | 3 | PASS | 0.05303 | 0.001203 |  | 0.02402 | PASS |
| biomd0000000671 | 7 | PASS | 0.9192 | 0.0009622 |  | 0.04471 | PASS |
| biomd0000000672 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000674 | 53 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000675 | 21 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000676 | 15 | PASS | 0.09788 | 0.001564 |  | 0.03525 | PASS |
| biomd0000000677 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000678 | 4 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000679 | 4 | PASS | 0.09124 | 0.001153 |  | 0.0256 | PASS |
| biomd0000000680 | 4 | PASS | 0.05874 | 0.001141 |  | 0.01807 | PASS |
| biomd0000000681 | 4 | PASS | 0.06578 | 0.002634 |  | 0.03856 | PASS |
| biomd0000000682 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000683 | 4 | PASS | 0.9756 | 0.005006 |  | 0.06824 | PASS |
| biomd0000000684 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000685 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000686 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000687 | 15 | PASS | 0.1354 | 0.003129 |  | 0.08581 | PASS |
| biomd0000000688 | 16 | PASS | 0.1439 | 0.002002 |  | 0.0706 | PASS |
| biomd0000000689 | 17 | PASS | 0.09314 | 0.001013 |  | 0.07234 | PASS |
| biomd0000000690 | 17 | PASS | 0.0889 | 0.001322 |  | 0.06608 | PASS |
| biomd0000000691 | 19 | REFERENCE_FAILED (bng3: RuntimeError: CVODE failed with flag -1 after reaching the internal step budget) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000692 | 8 | PASS | 0.0843 | 0.00129 |  | 0.07454 | PASS |
| biomd0000000693 | 27 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000695 | 12 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000696 | 9 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000697 | 16 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000698 | 7 | PASS | 1.003 | 0.003603 |  | 0.1577 | PASS |
| biomd0000000699 | 36 | PASS | 0.2644 | 0.004553 |  | 0.3267 | PASS |
| biomd0000000700 | 30 | PASS | 0.2394 | 0.008498 |  | 0.4754 | PASS |
| biomd0000000701 | 36 | PASS | 0.3082 | 0.004462 |  | 0.3283 | PASS |
| biomd0000000702 | 36 | PASS | 0.2658 | 0.005061 |  | 0.3974 | PASS |
| biomd0000000703 | 11 | PASS | 0.3219 | 0.002005 |  | 0.482 | PASS |
| biomd0000000704 | 17 | PASS | 0.1846 | 0.003492 |  | 0.178 | PASS |
| biomd0000000705 | 43 | PASS | 0.294 | 0.003015 |  | 0.5854 | PASS |
| biomd0000000706 | 57 | PASS | 0.5858 | 0.006379 |  | 1.538 | PASS |
| biomd0000000707 | 5 | PASS | 0.07257 | 0.005604 |  | 0.07947 | PASS |
| biomd0000000708 | 5 | PASS | 0.07316 | 0.0009068 |  | 0.04523 | PASS |
| biomd0000000709 | 5 | PASS | 0.07443 | 0.001446 |  | 0.05128 | PASS |
| biomd0000000710 | 7 | PASS | 0.07176 | 0.002171 |  | 0.04809 | PASS |
| biomd0000000711 | 11 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000712 | 4 | PASS | 0.06797 | 0.001967 |  | 0.02155 | PASS |
| biomd0000000713 | 3 | PASS | 0.07792 | 0.001297 |  | 0.0233 | PASS |
| biomd0000000714 | 4 | PASS | 0.1256 | 0.001463 |  | 0.04767 | PASS |
| biomd0000000715 | 5 | PASS | 0.07876 | 0.001348 |  | 0.0227 | PASS |
| biomd0000000716 | 4 | PASS | 0.1034 | 0.001779 |  | 0.09113 | PASS |
| biomd0000000717 | 4 | PASS | 0.1081 | 0.0006736 |  | 0.0665 | PASS |
| biomd0000000718 | 16 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000719 | 7 | PASS | 0.1095 | 0.002874 |  | 0.1193 | PASS |
| biomd0000000720 | 9 | PASS | 0.1517 | 0.007292 |  | 0.4208 | PASS |
| biomd0000000721 | 5 | PASS | 0.1018 | 0.001768 |  | 0.05544 | PASS |
| biomd0000000722 | 5 | PASS | 0.1307 | 0.003119 |  | 0.07024 | PASS |
| biomd0000000723 | 25 | PASS | 0.3773 | 0.02143 |  | 4.416 | PASS |
| biomd0000000724 | 39 | PASS | 0.2645 | 0.002454 |  | 0.1205 | PASS |
| biomd0000000725 | 51 | PASS | 0.244 | 0.003566 |  | 1.189 | PASS |
| biomd0000000726 | 8 | PASS | 0.1108 | 0.001431 |  | 0.04442 | PASS |
| biomd0000000727 | 30 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000728 | 2 | PASS | 0.03326 | 0.05417 |  | 0.5017 | PASS |
| biomd0000000729 | 3 | PASS | 0.08159 | 0.003412 |  | 0.08511 | PASS |
| biomd0000000730 | 45 | PASS | 0.2917 | 0.003242 |  | 1.215 | PASS |
| biomd0000000731 | 18 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000732 | 5 | PASS | 0.07298 | 0.00421 |  | 0.07708 | PASS |
| biomd0000000733 | 3 | PASS | 0.8662 | 0.001642 |  | 0.03042 | PASS |
| biomd0000000734 | 23 | PASS | 0.2971 | 0.004663 |  | 0.3111 | PASS |
| biomd0000000735 | 23 | PASS | 0.3063 | 0.004156 |  | 0.4868 | PASS |
| biomd0000000736 | 12 | DIFF: bng3 wrong (third engine roadrunner, third engine copasi) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000737 | 12 | PASS | 0.2046 | 0.001374 |  | 0.1124 | PASS |
| biomd0000000738 | 12 | PASS | 0.1814 | 0.001046 |  | 0.1024 | PASS |
| biomd0000000739 | 24 | PASS | 0.1411 | 0.002483 |  | 0.02471 | PASS |
| biomd0000000740 | 43 | PASS | 0.3238 | 0.002173 |  | 0.2324 | PASS |
| biomd0000000741 | 4 | PASS | 0.1007 | 0.000988 |  | 0.06071 | PASS |
| biomd0000000742 | 2 | PASS | 0.0633 | 0.0008378 |  | 0.03769 | PASS |
| biomd0000000743 | 4 | PASS | 0.1469 | 0.0009442 |  | 0.07821 | PASS |
| biomd0000000744 | 5 | PASS | 0.1338 | 0.000981 |  | 0.07298 | PASS |
| biomd0000000745 | 5 | PASS | 0.1084 | 0.0006503 |  | 0.0206 | PASS |
| biomd0000000746 | 3 | PASS | 0.07937 | 0.003375 |  | 0.05609 | PASS |
| biomd0000000747 | 33 | PASS | 0.1679 | 0.004886 |  | 0.1351 | PASS |
| biomd0000000748 | 4 | PASS | 0.09214 | 0.001703 |  | 0.0479 | PASS |
| biomd0000000749 | 4 | PASS | 0.1052 | 0.001066 |  | 0.0236 | PASS |
| biomd0000000750 | 8 | PASS | 0.1938 | 0.002206 |  | 0.1005 | PASS |
| biomd0000000751 | 2 | PASS | 0.06202 | 0.007888 |  | 0.08967 | PASS |
| biomd0000000752 | 3 | PASS | 0.07703 | 0.005489 |  | 0.1076 | PASS |
| biomd0000000753 | 2 | PASS | 0.07046 | 0.001029 |  | 0.02665 | PASS |
| biomd0000000754 | 3 | PASS | 0.07885 | 0.002504 |  | 0.06609 | PASS |
| biomd0000000755 | 9 | PASS | 0.05662 | 0.005708 |  | 0.01513 | PASS |
| biomd0000000756 | 4 | PASS | 0.1079 | 0.002488 |  | 0.08062 | PASS |
| biomd0000000757 | 10 | PASS | 0.1712 | 0.001944 |  | 0.1239 | PASS |
| biomd0000000758 | 2 | PASS | 0.05279 | 0.002057 |  | 0.01614 | PASS |
| biomd0000000759 | 6 | PASS | 0.1532 | 0.001878 |  | 0.07701 | PASS |
| biomd0000000760 | 2 | PASS | 0.05718 | 0.001259 |  | 0.01539 | PASS |
| biomd0000000761 | 6 | PASS | 0.0919 | 0.001945 |  | 0.04622 | PASS |
| biomd0000000762 | 2 | PASS | 0.06702 | 0.0009134 |  | 0.01502 | PASS |
| biomd0000000763 | 3 | PASS | 0.07601 | 0.003449 |  | 0.09274 | PASS |
| biomd0000000764 | 4 | PASS | 0.1128 | 0.001927 |  | 0.05554 | PASS |
| biomd0000000765 | 4 | PASS | 0.07887 | 0.001593 |  | 0.02777 | PASS |
| biomd0000000766 | 5 | PASS | 0.1027 | 0.002347 |  | 0.05734 | PASS |
| biomd0000000767 | 3 | PASS | 0.06657 | 0.0008989 |  | 0.01473 | PASS |
| biomd0000000768 | 5 | PASS | 0.1367 | 0.001511 |  | 0.04737 | PASS |
| biomd0000000769 | 5 | PASS | 0.09046 | 0.003452 |  | 0.1833 | PASS |
| biomd0000000770 | 4 | PASS | 0.1007 | 0.002827 |  | 0.1014 | PASS |
| biomd0000000771 | 3 | PASS | 0.06131 | 0.001735 |  | 0.02127 | PASS |
| biomd0000000773 | 3 | PASS | 0.1012 | 0.001004 |  | 0.08663 | PASS |
| biomd0000000774 | 2 | PASS | 0.07539 | 0.00153 |  | 0.06895 | PASS |
| biomd0000000775 | 4 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000776 | 2 | PASS | 1.031 | 0.001244 |  | 0.02073 | PASS |
| biomd0000000777 | 3 | PASS | 0.07017 | 0.0006476 |  | 0.01288 | PASS |
| biomd0000000778 | 3 | PASS | 0.08454 | 0.004394 |  | 0.06264 | PASS |
| biomd0000000779 | 6 | PASS | 0.193 | 0.001679 |  | 0.08109 | PASS |
| biomd0000000780 | 4 | PASS | 0.105 | 0.0008083 |  | 0.0725 | PASS |
| biomd0000000781 | 3 | PASS | 0.08377 | 0.001163 |  | 0.05544 | PASS |
| biomd0000000782 | 2 | PASS | 0.06409 | 0.0009886 |  | 0.03531 | PASS |
| biomd0000000783 | 3 | PASS | 0.06892 | 0.007142 |  | 0.1072 | PASS |
| biomd0000000784 | 3 | PASS | 0.1046 | 0.001023 |  | 0.03003 | PASS |
| biomd0000000785 | 2 | PASS | 0.05372 | 0.004313 |  | 0.06716 | PASS |
| biomd0000000786 | 16 | PASS | 0.2897 | 0.005597 |  | 0.1409 | PASS |
| biomd0000000787 | 2 | PASS | 0.06503 | 0.01218 |  | 0.1144 | PASS |
| biomd0000000788 | 8 | PASS | 0.1216 | 0.003606 |  | 0.1023 | PASS |
| biomd0000000789 | 4 | PASS | 0.8739 | 0.00234 |  | 0.05176 | PASS |
| biomd0000000790 | 4 | PASS | 0.1126 | 0.003091 |  | 0.1152 | PASS |
| biomd0000000791 | 5 | PASS | 0.1013 | 0.001809 |  | 0.03258 | PASS |
| biomd0000000792 | 6 | PASS | 0.108 | 0.001607 |  | 0.09341 | PASS |
| biomd0000000793 | 2 | PASS | 0.05833 | 0.0009186 |  | 0.01057 | PASS |
| biomd0000000794 | 17 | PASS | 0.2497 | 0.003699 |  | 0.1389 | PASS |
| biomd0000000795 | 2 | PASS | 0.06692 | 0.0009422 |  | 0.01331 | PASS |
| biomd0000000796 | 5 | PASS | 0.1129 | 0.001345 |  | 0.0605 | PASS |
| biomd0000000797 | 4 | PASS | 0.1008 | 0.002046 |  | 0.09001 | PASS |
| biomd0000000798 | 5 | PASS | 0.08272 | 0.001267 |  | 0.05168 | PASS |
| biomd0000000799 | 2 | PASS | 0.05339 | 0.001241 |  | 0.01358 | PASS |
| biomd0000000800 | 3 | PASS | 0.08756 | 0.001023 |  | 0.04918 | PASS |
| biomd0000000801 | 4 | PASS | 1.113 | 2.862 |  | 27.66 | PASS |
| biomd0000000802 | 4 | PASS | 0.08811 | 0.0009748 |  | 0.04632 | PASS |
| biomd0000000804 | 3 | PASS | 0.08953 | 0.0007525 |  | 0.01248 | PASS |
| biomd0000000805 | 4 | PASS | 1.137 | 0.002149 |  | 0.03713 | PASS |
| biomd0000000806 | 6 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000807 | 3 | PASS | 0.1213 | 0.0005965 |  | 0.0703 | PASS |
| biomd0000000808 | 6 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000809 | 4 | PASS | 0.09181 | 0.001137 |  | 0.02867 | PASS |
| biomd0000000810 | 14 | PASS | 1.06 | 0.006565 |  | 0.5502 | PASS |
| biomd0000000811 | 6 | PASS | 0.2161 | 0.0009418 |  | 0.1319 | PASS |
| biomd0000000812 | 6 | PASS | 0.08977 | 0.00115 |  | 0.02199 | PASS |
| biomd0000000813 | 3 | PASS | 0.07146 | 0.001309 |  | 0.05314 | PASS |
| biomd0000000814 | 3 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000815 | 2 | PASS | 0.07204 | 0.001163 |  | 0.05506 | PASS |
| biomd0000000816 | 8 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000817 | 8 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000818 | 11 | DIFF: bng3 wrong (third engine roadrunner, third engine copasi) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000819 | 11 | PASS | 1.06 | 0.002167 |  | 0.4492 | PASS |
| biomd0000000820 | 7 | PASS | 1.109 | 0.003877 |  | 0.08721 | PASS |
| biomd0000000821 | 3 | PASS | 0.9457 | 0.001325 |  | 0.05651 | PASS |
| biomd0000000822 | 8 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000823 | 16 | PASS | 0.1472 | 0.01154 |  | 0.6455 | PASS |
| biomd0000000824 | 2 | PASS | 0.05543 | 0.001785 |  | 0.01938 | PASS |
| biomd0000000825 | 3 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000826 | 13 | PASS | 0.2193 | 0.008977 |  | 1.032 | PASS |
| biomd0000000827 | 10 | REFERENCE_FAILED: bng3 refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000828 | 6 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000829 | 13 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000830 | 7 | PASS | 0.1322 | 0.0007857 |  | 0.02448 | PASS |
| biomd0000000831 | 3 | PASS | 0.07227 | 0.003696 |  | 0.04225 | PASS |
| biomd0000000832 | 20 | PASS | 0.2287 | 0.007197 |  | 0.97 | PASS |
| biomd0000000833 | 61 | PASS | 0.451 | 0.005872 |  | 1.387 | PASS |
| biomd0000000834 | 75 | PASS | 0.5642 | 0.02111 |  | 4.293 | PASS |
| biomd0000000835 | 55 | PASS | 1.602 | 0.01694 |  | 5.624 | PASS |
| biomd0000000836 | 2 | PASS | 0.03667 | 0.001538 |  | 0.01186 | PASS |
| biomd0000000837 | 8 | PASS | 0.1599 | 0.002269 |  | 0.1132 | PASS |
| biomd0000000838 | 3 | PASS | 0.06461 | 0.001132 |  | 0.03823 | PASS |
| biomd0000000839 | 8 | PASS | 0.1166 | 0.006015 |  | 0.3196 | PASS |
| biomd0000000840 | 5 | PASS | 0.06987 | 0.001345 |  | 0.03786 | PASS |
| biomd0000000842 | 21 | PASS | 0.1827 | 0.001413 |  | 0.1342 | PASS |
| biomd0000000843 | 10 | PASS | 0.08066 | 0.001316 |  | 0.09545 | PASS |
| biomd0000000844 | 9 | PASS | 0.2177 | 0.04507 |  | 2.146 | PASS |
| biomd0000000845 | 3 | PASS | 0.07109 | 0.007611 |  | 0.1597 | PASS |
| biomd0000000846 | 3 | PASS | 0.07599 | 0.001173 |  | 0.03579 | PASS |
| biomd0000000848 | 9 | PASS | 0.136 | 0.001215 |  | 0.09852 | PASS |
| biomd0000000849 | 23 | PASS | 0.1783 | 0.01002 |  | 1.43 | PASS |
| biomd0000000850 | 3 | PASS | 0.8473 | 0.00107 |  | 0.03082 | PASS |
| biomd0000000851 | 5 | PASS | 0.07175 | 0.001298 |  | 0.02187 | PASS |
| biomd0000000852 | 6 | PASS | 0.09432 | 0.002024 |  | 0.1513 | PASS |
| biomd0000000853 | 9 | PASS | 1.217 | 0.002393 |  | 0.1364 | PASS |
| biomd0000000854 | 4 | PASS | 0.07336 | 0.001098 |  | 0.05669 | PASS |
| biomd0000000855 | 4 | PASS | 0.1187 | 0.001065 |  | 0.1395 | PASS |
| biomd0000000856 | 26 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000857 | 10 | PASS | 0.1501 | 0.006922 |  | 0.2925 | PASS |
| biomd0000000858 | 10 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000859 | 13 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000860 | 4 | PASS | 0.04337 | 0.002255 |  | 0.03047 | PASS |
| biomd0000000861 | 26 | PASS | 0.1986 | 0.002264 |  | 0.2381 | PASS |
| biomd0000000862 | 9 | PASS | 0.09928 | 0.002746 |  | 0.1034 | PASS |
| biomd0000000863 | 6 | PASS | 0.2135 | 0.001271 |  | 0.07075 | PASS |
| biomd0000000864 | 7 | PASS | 0.08656 | 0.002328 |  | 0.06049 | PASS |
| biomd0000000867 | 10 | PASS | 0.1624 | 0.001511 |  | 0.139 | PASS |
| biomd0000000872 | 7 | PASS | 0.2478 | 0.001845 |  | 0.05995 | PASS |
| biomd0000000873 | 42 | PASS | 0.2326 | 0.003419 |  | 0.2609 | PASS |
| biomd0000000874 | 4 | PASS | 0.08295 | 0.001346 |  | 0.029 | PASS |
| biomd0000000875 | 4 | PASS | 0.07056 | 0.0008346 |  | 0.01454 | PASS |
| biomd0000000876 | 4 | PASS | 0.07363 | 0.01196 |  | 0.176 | PASS |
| biomd0000000877 | 4 | PASS | 0.05194 | 0.001419 |  | 0.06473 | PASS |
| biomd0000000878 | 3 | REFERENCE_FAILED (bng3: RuntimeError: CVODE failed with flag -1 after reaching the internal step budget) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000879 | 3 | DIFF: unattributed (checks disagree: third engine roadrunner -> bng3; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000880 | 4 | PASS | 0.08982 | 0.001126 |  | 0.06699 | PASS |
| biomd0000000882 | 3 | PASS | 0.06449 | 0.0008454 |  | 0.01371 | PASS |
| biomd0000000883 | 75 | PASS | 0.3162 | 0.01635 |  | 2.167 | PASS |
| biomd0000000884 | 3 | PASS | 0.08603 | 0.001436 |  | 0.07073 | PASS |
| biomd0000000885 | 4 | PASS | 0.07566 | 0.001648 |  | 0.07275 | PASS |
| biomd0000000886 | 5 | PASS | 0.0922 | 0.001841 |  | 0.08179 | PASS |
| biomd0000000887 | 4 | PASS | 0.07026 | 0.001091 |  | 0.04429 | PASS |
| biomd0000000888 | 4 | PASS | 0.07095 | 0.001433 |  | 0.03888 | PASS |
| biomd0000000889 | 12 | PASS | 1.082 | 0.001112 |  | 0.5029 | PASS |
| biomd0000000890 | 3 | PASS | 0.06321 | 0.001313 |  | 0.03576 | PASS |
| biomd0000000891 | 3 | PASS | 0.07338 | 0.001199 |  | 0.02232 | PASS |
| biomd0000000892 | 4 | PASS | 0.07967 | 0.001157 |  | 0.02709 | PASS |
| biomd0000000893 | 3 | PASS | 0.05941 | 0.02147 |  | 0.256 | PASS |
| biomd0000000894 | 3 | PASS | 0.07358 | 0.001491 |  | 0.02532 | PASS |
| biomd0000000895 | 9 | PASS | 0.179 | 0.002899 |  | 0.2307 | PASS |
| biomd0000000896 | 9 | PASS | 0.9415 | 0.004379 |  | 0.08777 | PASS |
| biomd0000000897 | 2 | PASS | 0.05782 | 0.0007761 |  | 0.01175 | PASS |
| biomd0000000898 | 5 | PASS | 0.1105 | 0.001329 |  | 0.09907 | PASS |
| biomd0000000899 | 12 | PASS | 0.182 | 0.001454 |  | 0.1219 | PASS |
| biomd0000000900 | 3 | PASS | 0.8633 | 0.009784 |  | 0.2291 | PASS |
| biomd0000000901 | 3 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000903 | 5 | PASS | 0.1141 | 0.0008881 |  | 0.07178 | PASS |
| biomd0000000904 | 4 | PASS | 0.09335 | 0.001294 |  | 0.07782 | PASS |
| biomd0000000905 | 5 | PASS | 0.08901 | 0.001385 |  | 0.03323 | PASS |
| biomd0000000906 | 3 | PASS | 0.06528 | 0.0009512 |  | 0.01644 | PASS |
| biomd0000000907 | 34 | PASS | 0.324 | 0.001371 |  | 0.1035 | PASS |
| biomd0000000908 | 7 | PASS | 0.1502 | 0.001131 |  | 0.09963 | PASS |
| biomd0000000909 | 4 | PASS | 0.08476 | 0.001177 |  | 0.07665 | PASS |
| biomd0000000910 | 3 | PASS | 1.02 | 0.001369 |  | 0.01997 | PASS |
| biomd0000000911 | 3 | PASS | 0.06698 | 0.001116 |  | 0.04942 | PASS |
| biomd0000000912 | 3 | PASS | 0.07598 | 0.004533 |  | 0.1019 | PASS |
| biomd0000000913 | 6 | PASS | 0.08416 | 0.001388 |  | 0.1338 | PASS |
| biomd0000000914 | 5 | PASS | 0.07609 | 0.001328 |  | 0.06425 | PASS |
| biomd0000000915 | 10 | PASS | 0.07672 | 0.0008383 |  | 0.1028 | PASS |
| biomd0000000916 | 5 | PASS | 0.05684 | 0.001194 |  | 0.01997 | PASS |
| biomd0000000917 | 3 | PASS | 0.07778 | 0.004403 |  | 0.1223 | PASS |
| biomd0000000918 | 8 | PASS | 0.1295 | 0.003086 |  | 0.09334 | PASS |
| biomd0000000920 | 4 | PASS | 0.07952 | 0.00103 |  | 0.02108 | PASS |
| biomd0000000921 | 5 | PASS | 0.09784 | 0.002312 |  | 0.1287 | PASS |
| biomd0000000922 | 3 | PASS | 0.05527 | 0.0009089 |  | 0.03682 | PASS |
| biomd0000000923 | 4 | PASS | 0.9686 | 0.006166 |  | 0.08601 | PASS |
| biomd0000000924 | 6 | PASS | 1.208 | 0.001802 |  | 0.06974 | PASS |
| biomd0000000925 | 16 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000926 | 8 | PASS | 0.2486 | 0.001829 |  | 0.4254 | PASS |
| biomd0000000928 | 4 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000929 | 5 | PASS | 0.1155 | 0.001129 |  | 0.1319 | PASS |
| biomd0000000930 | 4 | PASS | 0.09814 | 0.001012 |  | 0.02873 | PASS |
| biomd0000000931 | 3 | PASS | 0.09087 | 0.001102 |  | 0.07499 | PASS |
| biomd0000000932 | 4 | PASS | 0.062 | 0.005155 |  | 0.0701 | PASS |
| biomd0000000933 | 3 | PASS | 0.06664 | 0.005762 |  | 0.05778 | PASS |
| biomd0000000934 | 16 | PASS | 0.1341 | 0.002159 |  | 0.04973 | PASS |
| biomd0000000935 | 2 | PASS | 0.05801 | 0.001755 |  | 0.01581 | PASS |
| biomd0000000936 | 1 | PASS | 0.04371 | 0.001432 |  | 0.0125 | PASS |
| biomd0000000937 | 3 | PASS | 0.07053 | 0.004379 |  | 0.04368 | PASS |
| biomd0000000938 | 5 | PASS | 0.0854 | 0.004142 |  | 0.06476 | PASS |
| biomd0000000939 | 60 | PASS | 0.3179 | 0.009944 |  | 1.165 | PASS |
| biomd0000000940 | 20 | PASS | 0.2407 | 0.002103 |  | 0.2141 | PASS |
| biomd0000000941 | 8 | PASS | 0.08892 | 0.007076 |  | 0.24 | PASS |
| biomd0000000942 | 18 | PASS | 0.1576 | 0.003427 |  | 0.1412 | PASS |
| biomd0000000943 | 52 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000944 | 3 | PASS | 0.06236 | 0.00473 |  | 0.0882 | PASS |
| biomd0000000945 | 5 | PASS | 0.06281 | 0.0009867 |  | 0.04844 | PASS |
| biomd0000000946 | 7 | PASS | 0.07661 | 0.001121 |  | 0.07421 | PASS |
| biomd0000000947 | 9 | PASS | 1.205 | 0.002756 |  | 0.06842 | PASS |
| biomd0000000948 | 6 | PASS | 1.109 | 0.003386 |  | 0.05858 | PASS |
| biomd0000000949 | 7 | PASS | 0.1959 | 0.001093 |  | 0.2957 | PASS |
| biomd0000000950 | 7 | PASS | 0.1809 | 0.002386 |  | 0.2339 | PASS |
| biomd0000000951 | 34 | REFERENCE_FAILED: bng3 refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000952 | 15 | PASS | 0.1561 | 0.008725 |  | 0.2879 | PASS |
| biomd0000000953 | 27 | PASS | 0.2433 | 0.005313 |  | 0.4965 | PASS |
| biomd0000000954 | 25 | PASS | 0.2345 | 0.008075 |  | 0.702 | PASS |
| biomd0000000959 | 41 | PASS | 1.155 | 0.007313 |  | 0.5139 | PASS |
| biomd0000000965 | 5 | PASS | 0.1472 | 0.003151 |  | 0.1235 | PASS |
| biomd0000000966 | 7 | PASS | 0.09792 | 0.001431 |  | 0.03553 | PASS |
| biomd0000000967 | 4 | PASS | 0.09999 | 0.001313 |  | 0.02192 | PASS |
| biomd0000000968 | 10 | PASS | 0.07577 | 0.001379 |  | 0.01258 | PASS |
| biomd0000000973 | 2 | PASS | 0.06445 | 0.0009679 |  | 0.01274 | PASS |
| biomd0000000975 | 19 | PASS | 0.3058 | 0.007703 |  | 0.6185 | PASS |
| biomd0000000979 | 5 | PASS | 0.06042 | 0.001313 |  | 0.02026 | PASS |
| biomd0000000985 | 7 | PASS | 0.07636 | 0.001702 |  | 0.05948 | PASS |
| biomd0000000986 | 8 | PASS | 0.08028 | 0.002194 |  | 0.02666 | PASS |
| biomd0000000987 | 9 | PASS | 0.07421 | 0.001167 |  | 0.014 | PASS |
| biomd0000000989 | 23 | PASS | 0.2387 | 0.004306 |  | 0.616 | PASS |
| biomd0000000990 | 23 | PASS | 0.2252 | 0.004356 |  | 0.6149 | PASS |
| biomd0000000994 | 23 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000995 | 23 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000996 | 23 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000997 | 23 | PASS | 0.2871 | 0.003333 |  | 0.4084 | PASS |
| biomd0000000998 | 23 | PASS | 0.3109 | 0.003622 |  | 0.5504 | PASS |
| biomd0000000999 | 23 | PASS | 0.2925 | 0.003598 |  | 0.5812 | PASS |
| biomd0000001000 | 23 | PASS | 0.3079 | 0.005105 |  | 0.5303 | PASS |
| biomd0000001001 | 23 | PASS | 0.3072 | 0.00467 |  | 0.5376 | PASS |
| biomd0000001002 | 23 | PASS | 0.3047 | 0.004507 |  | 0.537 | PASS |
| biomd0000001003 | 23 | PASS | 0.3044 | 0.004537 |  | 0.5467 | PASS |
| biomd0000001004 | 10 | PASS | 0.09346 | 0.002321 |  | 0.03905 | PASS |
| biomd0000001005 | 41 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000001006 | 10 | PASS | 0.1524 | 0.005773 |  | 0.1782 | PASS |
| biomd0000001007 | 4 | PASS | 1.533 | 0.007838 |  | 0.1907 | PASS |
| biomd0000001009 | 6 | PASS | 1.602 | 0.005184 |  | 0.2306 | PASS |
| biomd0000001010 | 3 | PASS | 1.36 | 0.003928 |  | 0.136 | PASS |
| biomd0000001011 | 3 | PASS | 0.06342 | 0.001373 |  | 0.03675 | PASS |
| biomd0000001012 | 4 | PASS | 0.08296 | 0.003543 |  | 0.1019 | PASS |
| biomd0000001013 | 2 | PASS | 0.06048 | 0.001006 |  | 0.03948 | PASS |
| biomd0000001014 | 5 | PASS | 0.08554 | 0.00322 |  | 0.09802 | PASS |
| biomd0000001015 | 6 | PASS | 1.138 | 0.001787 |  | 0.1161 | PASS |
| biomd0000001016 | 8 | PASS | 0.07724 | 0.002062 |  | 0.06396 | PASS |
| biomd0000001017 | 13 | PASS | 0.1015 | 0.001491 |  | 0.08605 | PASS |
| biomd0000001018 | 22 | PASS | 0.1423 | 0.001563 |  | 0.1379 | PASS |
| biomd0000001019 | 3 | DIFF: bng3 wrong (third engine roadrunner, third engine copasi) |  |  |  |  | withheld: correctness DIFF |
| biomd0000001020 | 3 | PASS | 0.08484 | 0.003396 |  | 0.05292 | PASS |
| biomd0000001021 | 7 | PASS | 0.08508 | 0.002267 |  | 0.05131 | PASS |
| biomd0000001022 | 4 | PASS | 0.06494 | 0.002416 |  | 0.05689 | PASS |
| biomd0000001023 | 3 | PASS | 0.08026 | 0.001021 |  | 0.02264 | PASS |
| biomd0000001024 | 2 | PASS | 0.05186 | 0.004882 |  | 0.05308 | PASS |
| biomd0000001025 | 4 | PASS | 1.173 | 0.004368 |  | 0.06626 | PASS |
| biomd0000001026 | 1 | PASS | 0.05219 | 0.0009834 |  | 0.0399 | PASS |
| biomd0000001027 | 20 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000001028 | 21 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000001029 | 21 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000001030 | 3 | PASS | 0.8729 | 0.001414 |  | 0.04245 | PASS |
| biomd0000001031 | 3 | PASS | 0.05173 | 0.001388 |  | 0.03607 | PASS |
| biomd0000001032 | 4 | PASS | 0.069 | 0.002436 |  | 0.04806 | PASS |
| biomd0000001033 | 6 | PASS | 0.1346 | 0.002899 |  | 0.1408 | PASS |
| biomd0000001034 | 4 | PASS | 0.07558 | 0.001092 |  | 0.05584 | PASS |
| biomd0000001035 | 4 | PASS | 0.07813 | 0.001313 |  | 0.05595 | PASS |
| biomd0000001036 | 3 | PASS | 0.06896 | 0.002035 |  | 0.05194 | PASS |
| biomd0000001037 | 2 | PASS | 0.05177 | 0.0009574 |  | 0.01089 | PASS |
| biomd0000001038 | 3 | PASS | 0.06763 | 0.00129 |  | 0.04846 | PASS |
| biomd0000001039 | 20 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000001040 | 1 | PASS | 0.05395 | 0.0009704 |  | 0.03942 | PASS |
| biomd0000001041 | 4 | PASS | 1.067 | 0.001701 |  | 0.06245 | PASS |
| biomd0000001042 | 6 | PASS | 0.151 | 0.002166 |  | 0.1432 | PASS |
| biomd0000001043 | 4 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000001044 | 30 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000001047 | 4 | PASS | 0.05524 | 0.001435 |  | 0.08345 | PASS |
| biomd0000001048 | 3 | PASS | 0.06286 | 0.001126 |  | 0.05828 | PASS |
| biomd0000001052 | 3 | PASS | 0.1059 | 0.0009643 |  | 0.03181 | PASS |
| biomd0000001053 | 6 | PASS | 0.08195 | 0.004093 |  | 0.1517 | PASS |
| biomd0000001054 | 7 | PASS | 0.06679 | 0.001638 |  | 0.02987 | PASS |
| biomd0000001055 | 19 | PASS | 0.1792 | 0.001868 |  | 0.0632 | PASS |
| biomd0000001056 | 3 | PASS | 0.06611 | 0.001436 |  | 0.04338 | PASS |
| biomd0000001057 | 2 | PASS | 0.05402 | 0.001257 |  | 0.03274 | PASS |
| biomd0000001058 | 10 | PASS | 0.18 | 0.007064 |  | 0.5816 | PASS |
| biomd0000001059 | 10 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000001060 | 2 | PASS | 0.08594 | 0.001637 |  | 0.02735 | PASS |
| biomd0000001065 | 148 | PASS | 1.008 | 0.0431 |  | 10.6 | PASS |
| biomd0000001072 | 6 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000001077 | 15 | PASS | 0.1726 | 0.001528 |  | 0.1229 | PASS |

Structure not shown on 28 of 992 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

