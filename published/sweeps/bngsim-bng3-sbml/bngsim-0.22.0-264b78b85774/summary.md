## bngsim-bng3-sbml: BNGsim vs BioNetGen 3: ODE on BioModels SBML, through the network derived from it

992 of 992 models have a correctness result: BAD_TEST 26, DIFF 11, NOT_APPLICABLE 158, PASS 782, REFERENCE_FAILED 8, UNSUPPORTED 7.
DIFF attributions by the sweep's checks: attributed: bng3 6, attributed: both 1, unattributed 4.
bng3 refuted by other engines (REFERENCE_FAILED): 3.
Timed where both agreed: 782 models.
- other/bngsim per solve, bng3 reading the .net in every run (input included), geometric mean 52.9 (95% CI 49.3-56.7; 782 models)

| model | species | finding | bngsim pre-sim s | bngsim solve s | other pre-sim s | other solve s | timing |
|---|---:|---|---:|---:|---:|---:|---|
| biomd0000000001 | 12 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000002 | 13 | PASS | 0.07974 | 0.002053 |  | 0.059 | PASS |
| biomd0000000003 | 3 | PASS | 0.07696 | 0.00149 |  | 0.07295 | PASS |
| biomd0000000004 | 5 | PASS | 0.07344 | 0.001153 |  | 0.05996 | PASS |
| biomd0000000005 | 9 | PASS | 0.06995 | 0.004785 |  | 0.05939 | PASS |
| biomd0000000006 | 4 | PASS | 0.04905 | 0.001266 |  | 0.03273 | PASS |
| biomd0000000007 | 22 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000008 | 5 | PASS | 0.08861 | 0.001411 |  | 0.08044 | PASS |
| biomd0000000009 | 26 | PASS | 0.1298 | 0.001714 |  | 0.05965 | PASS |
| biomd0000000010 | 8 | PASS | 0.09155 | 0.005757 |  | 0.2807 | PASS |
| biomd0000000011 | 22 | PASS | 0.1247 | 0.001808 |  | 0.07728 | PASS |
| biomd0000000012 | 6 | PASS | 0.9966 | 0.001081 |  | 0.08208 | PASS |
| biomd0000000013 | 27 | PASS | 0.1954 | 0.004718 |  | 0.6822 | PASS |
| biomd0000000014 | 86 | PASS | 0.4946 | 0.005049 |  | 0.4725 | PASS |
| biomd0000000015 | 18 | PASS | 0.183 | 0.001135 |  | 0.2838 | PASS |
| biomd0000000016 | 7 | PASS | 0.08468 | 0.001153 |  | 0.05978 | PASS |
| biomd0000000017 | 19 | PASS | 0.1868 | 0.002448 |  | 0.4915 | PASS |
| biomd0000000018 | 33 | PASS | 0.2477 | 0.002143 |  | 0.3499 | PASS |
| biomd0000000019 | 100 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000020 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000021 | 10 | PASS | 0.1372 | 0.001373 |  | 0.1289 | PASS |
| biomd0000000022 | 13 | PASS | 0.1223 | 0.001498 |  | 0.1621 | PASS |
| biomd0000000023 | 13 | PASS | 0.1689 | 0.001198 |  | 0.216 | PASS |
| biomd0000000026 | 11 | PASS | 0.06574 | 0.001745 |  | 0.03752 | PASS |
| biomd0000000027 | 5 | PASS | 0.07373 | 0.00118 |  | 0.06753 | PASS |
| biomd0000000028 | 16 | PASS | 0.09153 | 0.002378 |  | 0.04729 | PASS |
| biomd0000000029 | 6 | PASS | 0.1079 | 0.001178 |  | 0.1364 | PASS |
| biomd0000000030 | 18 | PASS | 0.06811 | 0.002478 |  | 0.05425 | PASS |
| biomd0000000031 | 6 | PASS | 0.06912 | 0.001213 |  | 0.06455 | PASS |
| biomd0000000032 | 37 | PASS | 0.1708 | 0.007279 |  | 0.1016 | PASS |
| biomd0000000033 | 32 | PASS | 0.1729 | 0.003745 |  | 0.3656 | PASS |
| biomd0000000035 | 10 | PASS | 0.06575 | 0.004121 |  | 0.04832 | PASS |
| biomd0000000036 | 3 | PASS | 0.06435 | 0.001678 |  | 0.04695 | PASS |
| biomd0000000037 | 12 | PASS | 0.07229 | 0.001856 |  | 0.05195 | PASS |
| biomd0000000038 | 17 | PASS | 0.0825 | 0.003098 |  | 0.07005 | PASS |
| biomd0000000039 | 5 | PASS | 0.07482 | 0.001747 |  | 0.07164 | PASS |
| biomd0000000040 | 5 | PASS | 0.04848 | 0.002268 |  | 0.04355 | PASS |
| biomd0000000041 | 10 | PASS | 0.1161 | 0.001921 |  | 0.2742 | PASS |
| biomd0000000042 | 15 | PASS | 0.1355 | 0.01584 |  | 0.7462 | PASS |
| biomd0000000043 | 5 | PASS | 0.06992 | 0.006339 |  | 0.1671 | PASS |
| biomd0000000044 | 4 | PASS | 0.06425 | 0.003865 |  | 0.1077 | PASS |
| biomd0000000045 | 4 | PASS | 0.0753 | 0.001719 |  | 0.08302 | PASS |
| biomd0000000046 | 16 | PASS | 0.08044 | 0.001368 |  | 0.0469 | PASS |
| biomd0000000047 | 2 | PASS | 0.06391 | 0.001515 |  | 0.07644 | PASS |
| biomd0000000048 | 23 | PASS | 0.1354 | 0.001869 |  | 0.08938 | PASS |
| biomd0000000049 | 99 | PASS | 0.3442 | 0.003555 |  | 0.4966 | PASS |
| biomd0000000050 | 14 | PASS | 0.07189 | 0.001374 |  | 0.04631 | PASS |
| biomd0000000051 | 18 | PASS | 0.4172 | 0.004612 |  | 1.073 | PASS |
| biomd0000000052 | 11 | PASS | 0.0577 | 0.001312 |  | 0.03738 | PASS |
| biomd0000000053 | 6 | PASS | 0.08936 | 0.001243 |  | 0.07612 | PASS |
| biomd0000000054 | 3 | PASS | 0.07871 | 0.0009666 |  | 0.08951 | PASS |
| biomd0000000055 | 13 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000056 | 54 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000057 | 6 | PASS | 0.1037 | 0.001299 |  | 0.1295 | PASS |
| biomd0000000058 | 4 | PASS | 0.1063 | 0.001314 |  | 0.1255 | PASS |
| biomd0000000059 | 6 | PASS | 0.5984 | 0.001515 |  | 0.5877 | PASS |
| biomd0000000060 | 4 | PASS | 0.05127 | 0.001723 |  | 0.04742 | PASS |
| biomd0000000061 | 25 | PASS | 0.2309 | 0.004915 |  | 1.026 | PASS |
| biomd0000000062 | 4 | PASS | 0.07545 | 0.001314 |  | 0.06535 | PASS |
| biomd0000000063 | 9 | PASS | 0.2816 | 0.001752 |  | 0.4133 | PASS |
| biomd0000000064 | 26 | PASS | 0.4241 | 0.00625 |  | 2.295 | PASS |
| biomd0000000065 | 9 | PASS | 0.1089 | 0.001629 |  | 0.1346 | PASS |
| biomd0000000066 | 11 | PASS | 0.135 | 0.001314 |  | 0.239 | PASS |
| biomd0000000067 | 8 | PASS | 0.08678 | 0.002543 |  | 0.09473 | PASS |
| biomd0000000068 | 9 | PASS | 0.06634 | 0.001118 |  | 0.04174 | PASS |
| biomd0000000069 | 10 | PASS | 0.07388 | 0.0009187 |  | 0.08557 | PASS |
| biomd0000000070 | 45 | PASS | 0.3627 | 0.004683 |  | 1.727 | PASS |
| biomd0000000071 | 27 | PASS | 0.6727 | 0.002674 |  | 2.283 | PASS |
| biomd0000000072 | 7 | PASS | 0.04704 | 0.00296 |  | 0.02993 | PASS |
| biomd0000000073 | 16 | PASS | 0.2269 | 0.00166 |  | 0.2202 | PASS |
| biomd0000000074 | 19 | PASS | 0.2172 | 0.001428 |  | 0.2393 | PASS |
| biomd0000000075 | 13 | PASS | 0.1374 | 0.001833 |  | 0.1688 | PASS |
| biomd0000000076 | 3 | PASS | 0.06208 | 0.001274 |  | 0.0485 | PASS |
| biomd0000000077 | 8 | PASS | 0.06069 | 0.002453 |  | 0.04238 | PASS |
| biomd0000000078 | 16 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000079 | 3 | PASS | 0.06427 | 0.001601 |  | 0.05272 | PASS |
| biomd0000000080 | 10 | PASS | 0.05187 | 0.00172 |  | 0.03434 | PASS |
| biomd0000000081 | 23 | DIFF: bng3 wrong (third engine roadrunner, third engine copasi) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000082 | 10 | PASS | 0.05164 | 0.001227 |  | 0.03351 | PASS |
| biomd0000000083 | 19 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000084 | 8 | PASS | 0.07625 | 0.001713 |  | 0.1001 | PASS |
| biomd0000000085 | 17 | PASS | 0.1093 | 0.002038 |  | 0.06049 | PASS |
| biomd0000000086 | 17 | PASS | 0.09288 | 0.00224 |  | 0.07654 | PASS |
| biomd0000000087 | 55 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000088 | 105 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000089 | 16 | PASS | 0.2028 | 0.002197 |  | 0.1792 | PASS |
| biomd0000000090 | 26 | PASS | 0.1308 | 0.002381 |  | 0.116 | PASS |
| biomd0000000091 | 16 | PASS | 0.09615 | 0.002813 |  | 0.08337 | PASS |
| biomd0000000092 | 4 | PASS | 0.03595 | 0.0009908 |  | 0.02219 | PASS |
| biomd0000000093 | 34 | PASS | 0.2188 | 0.001469 |  | 0.3198 | PASS |
| biomd0000000094 | 34 | PASS | 0.1773 | 0.001607 |  | 0.3098 | PASS |
| biomd0000000095 | 19 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000096 | 19 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000097 | 19 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000098 | 2 | PASS | 0.05784 | 0.00551 |  | 0.09623 | PASS |
| biomd0000000099 | 7 | PASS | 0.06084 | 0.001598 |  | 0.03239 | PASS |
| biomd0000000100 | 5 | PASS | 0.09629 | 0.004973 |  | 0.1737 | PASS |
| biomd0000000101 | 6 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000102 | 13 | PASS | 0.09878 | 0.001451 |  | 0.0678 | PASS |
| biomd0000000103 | 17 | PASS | 0.1615 | 0.001637 |  | 0.1024 | PASS |
| biomd0000000104 | 6 | PASS | 0.0444 | 0.001643 |  | 0.03707 | PASS |
| biomd0000000105 | 39 | PASS | 0.289 | 0.001287 |  | 0.1913 | PASS |
| biomd0000000106 | 25 | PASS | 0.1491 | 0.00323 |  | 0.3439 | PASS |
| biomd0000000107 | 14 | PASS | 0.1139 | 0.001754 |  | 0.1452 | PASS |
| biomd0000000108 | 9 | PASS | 0.0881 | 0.00129 |  | 0.0679 | PASS |
| biomd0000000109 | 57 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000110 | 15 | PASS | 0.1297 | 0.002184 |  | 0.1203 | PASS |
| biomd0000000111 | 10 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000112 | 10 | PASS | 0.06154 | 0.001903 |  | 0.06538 | PASS |
| biomd0000000113 | 4 | PASS | 0.07701 | 0.00544 |  | 0.1206 | PASS |
| biomd0000000114 | 2 | PASS | 0.05064 | 0.001257 |  | 0.03895 | PASS |
| biomd0000000115 | 2 | PASS | 0.05398 | 0.001785 |  | 0.05043 | PASS |
| biomd0000000116 | 6 | PASS | 0.08369 | 0.001076 |  | 0.09676 | PASS |
| biomd0000000117 | 2 | PASS | 0.05821 | 0.003587 |  | 0.08919 | PASS |
| biomd0000000118 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000119 | 1 | PASS | 0.1276 | 0.001006 |  | 0.1004 | PASS |
| biomd0000000120 | 5 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000121 | 6 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000122 | 14 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000123 | 14 | PASS | 0.1058 | 0.001157 |  | 0.0802 | PASS |
| biomd0000000124 | 2 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000125 | 5 | PASS | 0.04648 | 0.001659 |  | 0.02866 | PASS |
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
| biomd0000000138 | 1 | PASS | 0.09348 | 0.001072 |  | 0.1215 | PASS |
| biomd0000000139 | 24 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000140 | 24 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000141 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000142 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000143 | 20 | PASS | 0.07943 | 0.002437 |  | 0.1616 | PASS |
| biomd0000000144 | 18 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000145 | 7 | PASS | 0.08338 | 0.001765 |  | 0.08993 | PASS |
| biomd0000000146 | 36 | PASS | 0.2293 | 0.003536 |  | 0.4095 | PASS |
| biomd0000000147 | 24 | PASS | 0.1934 | 0.001305 |  | 0.0641 | PASS |
| biomd0000000148 | 7 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000149 | 28 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000150 | 4 | PASS | 0.04288 | 0.001275 |  | 0.02532 | PASS |
| biomd0000000151 | 68 | PASS | 0.2409 | 0.001753 |  | 0.1611 | PASS |
| biomd0000000152 | 64 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000153 | 75 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000154 | 2 | UNSUPPORTED (bngsim: ModelError: Failed to load SBML file /tmp/wish/bench-job-360_gtcb/sbml/BIOMD0000000154_url.xml: Model contains construct) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000155 | 2 | UNSUPPORTED (bngsim: ModelError: Failed to load SBML file /tmp/wish/bench-job-f9ac5_1t/sbml/BIOMD0000000155_url.xml: Model contains construct) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000156 | 3 | PASS | 0.04228 | 0.001398 |  | 0.02342 | PASS |
| biomd0000000157 | 3 | PASS | 0.0482 | 0.002511 |  | 0.03388 | PASS |
| biomd0000000158 | 3 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000159 | 3 | PASS | 0.042 | 0.00117 |  | 0.02363 | PASS |
| biomd0000000160 | 25 | PASS | 0.1634 | 0.001892 |  | 0.1073 | PASS |
| biomd0000000161 | 46 | PASS | 0.2425 | 0.004896 |  | 0.7774 | PASS |
| biomd0000000162 | 32 | PASS | 0.3034 | 0.004762 |  | 1.697 | PASS |
| biomd0000000163 | 16 | PASS | 0.112 | 0.001575 |  | 0.09701 | PASS |
| biomd0000000164 | 26 | PASS | 0.234 | 0.002524 |  | 0.3785 | PASS |
| biomd0000000165 | 37 | PASS | 0.2286 | 0.002104 |  | 0.3687 | PASS |
| biomd0000000166 | 3 | PASS | 0.08463 | 0.006634 |  | 0.1534 | PASS |
| biomd0000000167 | 9 | PASS | 0.09061 | 0.00103 |  | 0.07313 | PASS |
| biomd0000000168 | 7 | PASS | 0.08748 | 0.001526 |  | 0.08885 | PASS |
| biomd0000000169 | 11 | PASS | 0.1266 | 0.001657 |  | 0.1531 | PASS |
| biomd0000000170 | 7 | PASS | 0.09702 | 0.001566 |  | 0.0692 | PASS |
| biomd0000000171 | 12 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000172 | 25 | PASS | 0.1421 | 0.003375 |  | 0.9687 | PASS |
| biomd0000000173 | 26 | PASS | 0.1504 | 0.001313 |  | 0.105 | PASS |
| biomd0000000174 | 4 | PASS | 0.06899 | 0.000837 |  | 0.05973 | PASS |
| biomd0000000175 | 120 | PASS | 0.4349 | 0.01144 |  | 3.21 | PASS |
| biomd0000000176 | 25 | PASS | 0.2899 | 0.001626 |  | 0.5936 | PASS |
| biomd0000000177 | 28 | PASS | 0.2761 | 0.003467 |  | 1.007 | PASS |
| biomd0000000178 | 6 | PASS | 0.04636 | 0.001228 |  | 0.0252 | PASS |
| biomd0000000179 | 7 | PASS | 0.08844 | 0.001435 |  | 0.06168 | PASS |
| biomd0000000180 | 8 | PASS | 0.1007 | 0.001654 |  | 0.0817 | PASS |
| biomd0000000181 | 6 | PASS | 0.06428 | 0.001449 |  | 0.07851 | PASS |
| biomd0000000182 | 37 | PASS | 0.2501 | 0.002346 |  | 0.6172 | PASS |
| biomd0000000183 | 67 | PASS | 0.5443 | 0.02042 |  | 2.566 | PASS |
| biomd0000000184 | 3 | PASS | 0.06497 | 0.001761 |  | 0.072 | PASS |
| biomd0000000185 | 8 | PASS | 0.1165 | 0.001406 |  | 0.08677 | PASS |
| biomd0000000186 | 11 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000187 | 11 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000188 | 20 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000189 | 18 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000190 | 11 | PASS | 0.1917 | 0.001486 |  | 0.2002 | PASS |
| biomd0000000191 | 3 | PASS | 0.08508 | 0.001312 |  | 0.07244 | PASS |
| biomd0000000192 | 13 | PASS | 0.08075 | 0.001553 |  | 0.07022 | PASS |
| biomd0000000193 | 8 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000194 | 5 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000195 | 11 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000197 | 7 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000198 | 12 | PASS | 0.07912 | 0.002344 |  | 0.07136 | PASS |
| biomd0000000199 | 15 | PASS | 0.07392 | 0.002068 |  | 0.07836 | PASS |
| biomd0000000200 | 22 | REFERENCE_FAILED (bng3: RuntimeError: Failed to parse expression: 1-((Yp^Hill)/((2.333*(SetYp^Hill))+(Yp^Hill)))) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000201 | 26 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000202 | 9 | PASS | 0.1367 | 0.001916 |  | 0.1277 | PASS |
| biomd0000000203 | 12 | PASS | 0.1047 | 0.001116 |  | 0.08258 | PASS |
| biomd0000000204 | 12 | PASS | 0.07723 | 0.001101 |  | 0.06534 | PASS |
| biomd0000000205 | 194 | PASS | 0.3427 | 0.01069 |  | 0.4272 | PASS |
| biomd0000000206 | 9 | PASS | 0.06695 | 0.03178 |  | 1.321 | PASS |
| biomd0000000207 | 6 | PASS | 0.0927 | 0.001475 |  | 0.07947 | PASS |
| biomd0000000208 | 6 | PASS | 0.07706 | 0.001505 |  | 0.04957 | PASS |
| biomd0000000209 | 20 | PASS | 0.1318 | 0.001133 |  | 0.08347 | PASS |
| biomd0000000210 | 18 | PASS | 0.07769 | 0.001103 |  | 0.07526 | PASS |
| biomd0000000211 | 27 | PASS | 0.2883 | 0.004784 |  | 1.043 | PASS |
| biomd0000000212 | 31 | PASS | 0.1988 | 0.001731 |  | 0.1985 | PASS |
| biomd0000000213 | 14 | PASS | 0.1137 | 0.001129 |  | 0.1283 | PASS |
| biomd0000000214 | 16 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000215 | 7 | PASS | 0.101 | 0.00177 |  | 0.1136 | PASS |
| biomd0000000216 | 6 | PASS | 0.1057 | 0.001301 |  | 0.06402 | PASS |
| biomd0000000217 | 22 | PASS | 0.4923 | 0.002663 |  | 1.036 | PASS |
| biomd0000000218 | 13 | REFERENCE_FAILED (bng3: RuntimeError: Could not parse .net species pattern: @comp1:ssa()) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000219 | 13 | REFERENCE_FAILED (bng3: RuntimeError: Could not parse .net species pattern: @comp1:ssa()) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000220 | 58 | PASS | 0.2785 | 0.001157 |  | 0.1657 | PASS |
| biomd0000000221 | 12 | PASS | 0.1578 | 0.002002 |  | 0.2431 | PASS |
| biomd0000000222 | 12 | PASS | 0.1551 | 0.001974 |  | 0.2367 | PASS |
| biomd0000000223 | 86 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000224 | 4 | PASS | 0.06408 | 0.001573 |  | 0.06251 | PASS |
| biomd0000000225 | 5 | PASS | 0.08779 | 0.001423 |  | 0.07821 | PASS |
| biomd0000000226 | 24 | PASS | 0.09699 | 0.0008608 |  | 0.07096 | PASS |
| biomd0000000227 | 60 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000228 | 9 | PASS | 0.1269 | 0.001294 |  | 0.1062 | PASS |
| biomd0000000229 | 7 | PASS | 0.06326 | 0.001368 |  | 0.03864 | PASS |
| biomd0000000230 | 26 | PASS | 0.1451 | 0.001035 |  | 0.08076 | PASS |
| biomd0000000231 | 6 | PASS | 0.05437 | 0.001236 |  | 0.05648 | PASS |
| biomd0000000232 | 14 | PASS | 0.1413 | 0.001626 |  | 0.1044 | PASS |
| biomd0000000233 | 4 | PASS | 0.04204 | 0.001484 |  | 0.02906 | PASS |
| biomd0000000234 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000235 | 622 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000236 | 7 | PASS | 0.1146 | 0.001366 |  | 0.1293 | PASS |
| biomd0000000237 | 26 | PASS | 0.112 | 0.002016 |  | 0.1669 | PASS |
| biomd0000000238 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000239 | 59 | PASS | 0.5531 | 0.004447 |  | 3.47 | PASS |
| biomd0000000240 | 6 | PASS | 0.1015 | 0.0008579 |  | 0.05728 | PASS |
| biomd0000000241 | 5 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000242 | 6 | PASS | 0.08951 | 0.001396 |  | 0.1001 | PASS |
| biomd0000000243 | 23 | PASS | 0.08275 | 0.003013 |  | 0.05471 | PASS |
| biomd0000000244 | 47 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000245 | 11 | PASS | 0.2012 | 0.001429 |  | 0.2066 | PASS |
| biomd0000000246 | 29 | PASS | 1.249 | 0.008817 |  | 18.41 | PASS |
| biomd0000000247 | 31 | PASS | 0.4116 | 0.007626 |  | 2.508 | PASS |
| biomd0000000248 | 9 | PASS | 0.1653 | 0.001926 |  | 0.34 | PASS |
| biomd0000000249 | 9 | PASS | 0.1265 | 0.00316 |  | 0.2001 | PASS |
| biomd0000000250 | 49 | PASS | 0.3089 | 0.001537 |  | 0.5085 | PASS |
| biomd0000000251 | 10 | PASS | 0.09526 | 0.001337 |  | 0.0795 | PASS |
| biomd0000000252 | 4 | PASS | 0.04539 | 0.004633 |  | 0.06873 | PASS |
| biomd0000000253 | 6 | PASS | 0.1121 | 0.001388 |  | 0.1625 | PASS |
| biomd0000000254 | 4 | PASS | 0.04724 | 0.001117 |  | 0.03394 | PASS |
| biomd0000000255 | 504 | PASS | 1.765 | 0.01615 |  | 3.003 | PASS |
| biomd0000000256 | 27 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000257 | 11 | PASS | 0.08339 | 0.001908 |  | 0.09324 | PASS |
| biomd0000000258 | 3 | PASS | 0.06186 | 0.001259 |  | 0.06075 | PASS |
| biomd0000000259 | 17 | PASS | 0.124 | 0.002024 |  | 0.05939 | PASS |
| biomd0000000260 | 17 | PASS | 0.1239 | 0.002012 |  | 0.06022 | PASS |
| biomd0000000261 | 17 | PASS | 0.124 | 0.001966 |  | 0.05845 | PASS |
| biomd0000000262 | 11 | PASS | 0.09121 | 0.001565 |  | 0.06692 | PASS |
| biomd0000000263 | 11 | PASS | 0.08997 | 0.001416 |  | 0.06568 | PASS |
| biomd0000000264 | 14 | PASS | 0.1046 | 0.00123 |  | 0.07712 | PASS |
| biomd0000000265 | 23 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000266 | 8 | PASS | 0.114 | 0.00137 |  | 0.156 | PASS |
| biomd0000000267 | 4 | PASS | 0.04201 | 0.001117 |  | 0.02238 | PASS |
| biomd0000000268 | 44 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000269 | 18 | PASS | 0.1519 | 0.001381 |  | 0.1033 | PASS |
| biomd0000000270 | 33 | PASS | 0.1215 | 0.004813 |  | 0.08069 | PASS |
| biomd0000000271 | 6 | PASS | 0.057 | 0.001242 |  | 0.03109 | PASS |
| biomd0000000272 | 6 | PASS | 0.05652 | 0.001118 |  | 0.02989 | PASS |
| biomd0000000273 | 19 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000274 | 3 | PASS | 0.04394 | 0.001057 |  | 0.03353 | PASS |
| biomd0000000275 | 5 | PASS | 0.06794 | 0.001803 |  | 0.06774 | PASS |
| biomd0000000276 | 3 | PASS | 0.07983 | 0.001159 |  | 0.124 | PASS |
| biomd0000000277 | 3 | PASS | 0.06352 | 0.001147 |  | 0.1242 | PASS |
| biomd0000000278 | 3 | PASS | 0.07393 | 0.00115 |  | 0.06283 | PASS |
| biomd0000000279 | 3 | PASS | 0.06984 | 0.001034 |  | 0.07143 | PASS |
| biomd0000000280 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000281 | 32 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000282 | 6 | PASS | 0.04419 | 0.001614 |  | 0.03271 | PASS |
| biomd0000000283 | 4 | PASS | 0.03849 | 0.001359 |  | 0.02967 | PASS |
| biomd0000000284 | 9 | PASS | 0.08188 | 0.001201 |  | 0.07285 | PASS |
| biomd0000000285 | 27 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000286 | 59 | PASS | 0.3137 | 0.002508 |  | 0.1918 | PASS |
| biomd0000000287 | 23 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000288 | 19 | PASS | 0.1843 | 0.002716 |  | 0.2384 | PASS |
| biomd0000000289 | 5 | PASS | 0.06719 | 0.001477 |  | 0.04394 | PASS |
| biomd0000000290 | 5 | PASS | 0.0734 | 0.001531 |  | 0.05126 | PASS |
| biomd0000000291 | 10 | PASS | 0.07856 | 0.00157 |  | 0.07254 | PASS |
| biomd0000000292 | 6 | PASS | 0.06094 | 0.001366 |  | 0.04949 | PASS |
| biomd0000000293 | 136 | PASS | 0.5312 | 0.005829 |  | 0.9054 | PASS |
| biomd0000000294 | 11 | PASS | 0.1503 | 0.003086 |  | 0.2624 | PASS |
| biomd0000000295 | 5 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000296 | 7 | PASS | 0.08783 | 0.001323 |  | 0.08538 | PASS |
| biomd0000000297 | 19 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000298 | 10 | PASS | 0.1032 | 0.001744 |  | 0.1127 | PASS |
| biomd0000000299 | 3 | PASS | 0.0444 | 0.001455 |  | 0.03582 | PASS |
| biomd0000000300 | 16 | PASS | 0.1912 | 0.001562 |  | 0.2153 | PASS |
| biomd0000000301 | 8 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000302 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000303 | 42 | PASS | 0.212 | 0.001627 |  | 0.2195 | PASS |
| biomd0000000304 | 5 | PASS | 0.1386 | 0.0007278 |  | 0.1334 | PASS |
| biomd0000000305 | 9 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000306 | 5 | PASS | 0.07827 | 0.0008478 |  | 0.1103 | PASS |
| biomd0000000307 | 5 | PASS | 0.06942 | 0.0008554 |  | 0.1139 | PASS |
| biomd0000000308 | 6 | PASS | 0.06864 | 0.001134 |  | 0.05427 | PASS |
| biomd0000000309 | 4 | PASS | 0.06886 | 0.001243 |  | 0.0992 | PASS |
| biomd0000000310 | 4 | PASS | 0.07381 | 0.0008602 |  | 0.1004 | PASS |
| biomd0000000311 | 4 | PASS | 0.06686 | 0.0008368 |  | 0.09787 | PASS |
| biomd0000000312 | 3 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000313 | 16 | PASS | 0.06094 | 0.001533 |  | 0.06131 | PASS |
| biomd0000000314 | 12 | PASS | 0.07292 | 0.001773 |  | 0.05193 | PASS |
| biomd0000000315 | 20 | PASS | 0.141 | 0.002657 |  | 0.07212 | PASS |
| biomd0000000316 | 3 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000317 | 4 | PASS | 0.05165 | 0.004253 |  | 0.05718 | PASS |
| biomd0000000318 | 7 | PASS | 0.09469 | 0.001692 |  | 0.09803 | PASS |
| biomd0000000319 | 3 | PASS | 0.05976 | 0.001101 |  | 0.04467 | PASS |
| biomd0000000320 | 9 | PASS | 0.1207 | 0.001502 |  | 0.1547 | PASS |
| biomd0000000321 | 3 | PASS | 0.07235 | 0.001124 |  | 0.09072 | PASS |
| biomd0000000322 | 4 | PASS | 0.06566 | 0.001387 |  | 0.04037 | PASS |
| biomd0000000323 | 3 | PASS | 0.0603 | 0.001725 |  | 0.05587 | PASS |
| biomd0000000324 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000325 | 6 | PASS | 0.06565 | 0.001157 |  | 0.04349 | PASS |
| biomd0000000326 | 71 | PASS | 0.2775 | 0.002506 |  | 0.4887 | PASS |
| biomd0000000327 | 8 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000328 | 18 | PASS | 0.1407 | 0.001404 |  | 0.2209 | PASS |
| biomd0000000329 | 3 | PASS | 0.06912 | 0.002488 |  | 0.06529 | PASS |
| biomd0000000330 | 5 | PASS | 0.05579 | 0.00165 |  | 0.06519 | PASS |
| biomd0000000331 | 7 | PASS | 0.07979 | 0.002648 |  | 0.08252 | PASS |
| biomd0000000332 | 78 | PASS | 0.1467 | 0.003053 |  | 0.8088 | PASS |
| biomd0000000333 | 54 | PASS | 0.1783 | 0.002403 |  | 0.5441 | PASS |
| biomd0000000334 | 74 | PASS | 0.1427 | 0.003369 |  | 0.873 | PASS |
| biomd0000000335 | 34 | PASS | 0.1415 | 0.001138 |  | 0.05164 | PASS |
| biomd0000000336 | 18 | PASS | 0.08691 | 0.003989 |  | 0.05755 | PASS |
| biomd0000000337 | 3 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000338 | 54 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000339 | 54 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000340 | 54 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000341 | 3 | PASS | 0.03911 | 0.001141 |  | 0.03006 | PASS |
| biomd0000000342 | 21 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000343 | 26 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000344 | 54 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000345 | 13 | PASS | 0.1628 | 0.001357 |  | 0.2899 | PASS |
| biomd0000000346 | 2 | PASS | 0.03412 | 0.001533 |  | 0.02927 | PASS |
| biomd0000000347 | 26 | PASS | 0.1283 | 0.002044 |  | 0.2061 | PASS |
| biomd0000000348 | 7 | PASS | 0.2711 | 0.0008994 |  | 0.4111 | PASS |
| biomd0000000349 | 7 | PASS | 0.2886 | 0.0008941 |  | 0.3371 | PASS |
| biomd0000000350 | 14 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000351 | 6 | PASS | 0.07001 | 0.001101 |  | 0.09248 | PASS |
| biomd0000000352 | 6 | PASS | 0.1078 | 0.001087 |  | 0.1056 | PASS |
| biomd0000000353 | 28 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000354 | 6 | PASS | 0.09861 | 0.001295 |  | 0.08673 | PASS |
| biomd0000000355 | 9 | PASS | 0.1323 | 0.001417 |  | 0.1177 | PASS |
| biomd0000000356 | 32 | PASS | 0.2672 | 0.001692 |  | 0.341 | PASS |
| biomd0000000357 | 9 | PASS | 0.05066 | 0.001463 |  | 0.03211 | PASS |
| biomd0000000358 | 12 | PASS | 0.07592 | 0.003136 |  | 0.07041 | PASS |
| biomd0000000359 | 9 | PASS | 0.05893 | 0.002198 |  | 0.03888 | PASS |
| biomd0000000360 | 9 | PASS | 0.05819 | 0.002095 |  | 0.0359 | PASS |
| biomd0000000361 | 8 | PASS | 0.04696 | 0.002047 |  | 0.03154 | PASS |
| biomd0000000362 | 34 | PASS | 0.1552 | 0.001882 |  | 0.07981 | PASS |
| biomd0000000363 | 4 | PASS | 0.03421 | 0.001016 |  | 0.0215 | PASS |
| biomd0000000364 | 14 | PASS | 0.07752 | 0.001691 |  | 0.04215 | PASS |
| biomd0000000365 | 30 | PASS | 0.1238 | 0.002479 |  | 0.06867 | PASS |
| biomd0000000366 | 12 | PASS | 0.06826 | 0.001618 |  | 0.06775 | PASS |
| biomd0000000367 | 3 | PASS | 0.03991 | 0.001178 |  | 0.0322 | PASS |
| biomd0000000368 | 8 | PASS | 0.05479 | 0.001353 |  | 0.05008 | PASS |
| biomd0000000369 | 7 | PASS | 0.051 | 0.001902 |  | 0.05096 | PASS |
| biomd0000000370 | 32 | PASS | 0.2268 | 0.00393 |  | 0.3831 | PASS |
| biomd0000000371 | 3 | PASS | 0.0626 | 0.001035 |  | 0.04912 | PASS |
| biomd0000000372 | 6 | PASS | 1.028 | 0.00113 |  | 0.06736 | PASS |
| biomd0000000373 | 7 | DIFF: unattributed (no check decided) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000374 | 5 | DIFF: both wrong (tight tolerance) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000375 | 5 | DIFF: unattributed (no check decided) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000376 | 11 | DIFF: unattributed (no check decided) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000377 | 4 | PASS | 0.07918 | 0.0253 |  | 0.429 | PASS |
| biomd0000000378 | 6 | PASS | 0.1617 | 0.02286 |  | 0.8969 | PASS |
| biomd0000000379 | 12 | PASS | 0.09333 | 0.001109 |  | 0.1252 | PASS |
| biomd0000000380 | 16 | PASS | 1.078 | 0.00104 |  | 0.1381 | PASS |
| biomd0000000381 | 5 | PASS | 0.05656 | 0.002159 |  | 0.0572 | PASS |
| biomd0000000382 | 6 | PASS | 1.083 | 0.001124 |  | 0.05443 | PASS |
| biomd0000000383 | 6 | PASS | 0.07817 | 0.001118 |  | 0.09605 | PASS |
| biomd0000000384 | 6 | PASS | 0.09358 | 0.001131 |  | 0.1096 | PASS |
| biomd0000000385 | 6 | PASS | 1.534 | 0.002877 |  | 19.75 | PASS |
| biomd0000000386 | 6 | PASS | 1.167 | 0.001301 |  | 2.055 | PASS |
| biomd0000000387 | 7 | PASS | 0.08449 | 0.001281 |  | 0.3433 | PASS |
| biomd0000000388 | 8 | PASS | 0.08426 | 0.002072 |  | 0.1013 | PASS |
| biomd0000000389 | 22 | PASS | 0.1043 | 0.00218 |  | 0.06899 | PASS |
| biomd0000000390 | 11 | PASS | 0.1001 | 0.001432 |  | 0.1451 | PASS |
| biomd0000000391 | 22 | PASS | 0.3599 | 0.007761 |  | 0.8911 | PASS |
| biomd0000000392 | 53 | PASS | 0.4603 | 0.007649 |  | 2.357 | PASS |
| biomd0000000393 | 58 | PASS | 0.5936 | 0.01146 |  | 2.409 | PASS |
| biomd0000000394 | 23 | PASS | 0.1447 | 0.001647 |  | 0.1316 | PASS |
| biomd0000000395 | 23 | PASS | 0.1227 | 0.002224 |  | 0.07974 | PASS |
| biomd0000000396 | 36 | PASS | 0.1498 | 0.0018 |  | 0.2839 | PASS |
| biomd0000000397 | 50 | PASS | 0.1632 | 0.002297 |  | 0.1034 | PASS |
| biomd0000000398 | 27 | PASS | 0.1315 | 0.001676 |  | 0.1439 | PASS |
| biomd0000000399 | 100 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000400 | 13 | PASS | 0.1467 | 0.0009793 |  | 0.1365 | PASS |
| biomd0000000401 | 3 | PASS | 0.05549 | 0.00149 |  | 0.07703 | PASS |
| biomd0000000402 | 4 | PASS | 0.8261 | 0.001569 |  | 0.1411 | PASS |
| biomd0000000403 | 4 | PASS | 1.034 | 0.00179 |  | 0.1529 | PASS |
| biomd0000000404 | 29 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000405 | 6 | PASS | 0.05364 | 0.002874 |  | 0.03683 | PASS |
| biomd0000000406 | 49 | PASS | 0.3292 | 0.002963 |  | 1.022 | PASS |
| biomd0000000407 | 47 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000408 | 10 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000409 | 24 | PASS | 0.1686 | 0.002142 |  | 0.2396 | PASS |
| biomd0000000410 | 53 | PASS | 0.2238 | 0.001573 |  | 0.2588 | PASS |
| biomd0000000411 | 10 | PASS | 0.16 | 0.003521 |  | 0.6299 | PASS |
| biomd0000000412 | 79 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000413 | 5 | PASS | 0.04971 | 0.001223 |  | 0.03228 | PASS |
| biomd0000000414 | 1 | PASS | 0.03879 | 0.0009757 |  | 0.02417 | PASS |
| biomd0000000415 | 10 | PASS | 0.07147 | 0.0009193 |  | 0.09966 | PASS |
| biomd0000000416 | 32 | PASS | 0.2348 | 0.005451 |  | 0.744 | PASS |
| biomd0000000417 | 1 | PASS | 0.06211 | 0.0007255 |  | 0.06112 | PASS |
| biomd0000000418 | 1 | PASS | 0.0585 | 0.0007665 |  | 0.0647 | PASS |
| biomd0000000419 | 3 | PASS | 0.06127 | 0.000761 |  | 0.1212 | PASS |
| biomd0000000420 | 2 | PASS | 0.09961 | 0.001033 |  | 0.1284 | PASS |
| biomd0000000421 | 2 | PASS | 0.1079 | 0.0007582 |  | 0.09002 | PASS |
| biomd0000000422 | 37 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000423 | 9 | PASS | 0.07629 | 0.002133 |  | 0.07333 | PASS |
| biomd0000000424 | 55 | UNSUPPORTED (bngsim: ModelError: Model contains fast="true" reaction(s) [reaction:R1, reaction:R2, reaction:R3, reaction:R4, reaction:R5, rea) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000425 | 1 | PASS | 0.04246 | 0.001145 |  | 0.02838 | PASS |
| biomd0000000426 | 34 | PASS | 0.4808 | 0.004675 |  | 1.695 | PASS |
| biomd0000000427 | 21 | PASS | 0.1706 | 0.003107 |  | 0.3221 | PASS |
| biomd0000000428 | 31 | PASS | 0.1795 | 0.005245 |  | 1.206 | PASS |
| biomd0000000429 | 15 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000430 | 27 | PASS | 0.1465 | 0.002167 |  | 0.07397 | PASS |
| biomd0000000431 | 27 | PASS | 0.09973 | 0.002464 |  | 0.07602 | PASS |
| biomd0000000432 | 11 | PASS | 0.1605 | 0.001031 |  | 0.1654 | PASS |
| biomd0000000433 | 11 | PASS | 0.1958 | 0.001057 |  | 0.1654 | PASS |
| biomd0000000434 | 34 | PASS | 0.1465 | 0.001966 |  | 0.1607 | PASS |
| biomd0000000435 | 4 | PASS | 0.07138 | 0.00169 |  | 0.06676 | PASS |
| biomd0000000436 | 13 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000437 | 61 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000438 | 10 | PASS | 0.07139 | 0.001834 |  | 0.08668 | PASS |
| biomd0000000439 | 20 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000440 | 11 | PASS | 0.1339 | 0.001 |  | 0.1215 | PASS |
| biomd0000000441 | 11 | PASS | 0.1319 | 0.001014 |  | 0.1189 | PASS |
| biomd0000000442 | 13 | PASS | 0.1117 | 0.001073 |  | 0.1491 | PASS |
| biomd0000000443 | 19 | PASS | 0.191 | 0.001495 |  | 0.1925 | PASS |
| biomd0000000444 | 18 | PASS | 0.1593 | 0.001463 |  | 0.1895 | PASS |
| biomd0000000445 | 32 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000446 | 27 | PASS | 1.604 | 0.009625 |  | 0.5178 | PASS |
| biomd0000000447 | 13 | PASS | 0.1259 | 0.001319 |  | 0.05699 | PASS |
| biomd0000000448 | 27 | PASS | 0.1566 | 0.003095 |  | 0.109 | PASS |
| biomd0000000449 | 27 | PASS | 0.1324 | 0.003234 |  | 0.1082 | PASS |
| biomd0000000450 | 53 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000451 | 94 | PASS | 0.4491 | 0.006947 |  | 1.513 | PASS |
| biomd0000000452 | 109 | PASS | 0.2853 | 0.004191 |  | 0.3634 | PASS |
| biomd0000000453 | 109 | PASS | 0.2215 | 0.004199 |  | 0.3769 | PASS |
| biomd0000000454 | 8 | PASS | 0.0759 | 0.0009632 |  | 0.06538 | PASS |
| biomd0000000455 | 9 | PASS | 0.08135 | 0.0009801 |  | 0.07094 | PASS |
| biomd0000000456 | 11 | PASS | 0.08584 | 0.001014 |  | 0.07516 | PASS |
| biomd0000000457 | 166 | REFERENCE_FAILED: bng3 refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000458 | 7 | PASS | 0.06683 | 0.001671 |  | 0.05745 | PASS |
| biomd0000000459 | 4 | PASS | 0.04633 | 0.001334 |  | 0.0343 | PASS |
| biomd0000000460 | 4 | PASS | 0.04645 | 0.001415 |  | 0.03448 | PASS |
| biomd0000000461 | 4 | PASS | 0.02991 | 0.001716 |  | 0.04277 | PASS |
| biomd0000000462 | 6 | PASS | 0.03812 | 0.0009803 |  | 0.04831 | PASS |
| biomd0000000463 | 39 | PASS | 0.2399 | 0.008828 |  | 0.9494 | PASS |
| biomd0000000464 | 14 | PASS | 0.106 | 0.00129 |  | 0.1057 | PASS |
| biomd0000000465 | 16 | PASS | 0.119 | 0.001359 |  | 0.08521 | PASS |
| biomd0000000466 | 34 | PASS | 0.1911 | 0.005795 |  | 0.3294 | PASS |
| biomd0000000467 | 20 | PASS | 0.143 | 0.001285 |  | 0.07265 | PASS |
| biomd0000000468 | 79 | PASS | 0.3776 | 0.02413 |  | 2.017 | PASS |
| biomd0000000469 | 786 | PASS | 7.503 | 0.01954 |  | 23.44 | PASS |
| biomd0000000470 | 786 | PASS | 7.239 | 0.01377 |  | 24.24 | PASS |
| biomd0000000471 | 657 | PASS | 5.961 | 0.01235 |  | 18.32 | PASS |
| biomd0000000472 | 657 | PASS | 5.355 | 0.01143 |  | 19.32 | PASS |
| biomd0000000473 | 713 | PASS | 6.113 | 0.01386 |  | 19.74 | PASS |
| biomd0000000474 | 133 | DIFF: bng3 wrong (third engine roadrunner) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000475 | 23 | PASS | 0.1245 | 0.003783 |  | 0.06387 | PASS |
| biomd0000000476 | 16 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000477 | 43 | PASS | 0.2453 | 0.002648 |  | 0.3015 | PASS |
| biomd0000000478 | 33 | PASS | 0.1537 | 0.003504 |  | 0.09414 | PASS |
| biomd0000000479 | 28 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000480 | 41 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000481 | 42 | PASS | 0.2428 | 0.003145 |  | 0.4824 | PASS |
| biomd0000000482 | 23 | PASS | 0.1237 | 0.002423 |  | 0.2089 | PASS |
| biomd0000000483 | 8 | PASS | 0.06302 | 0.0008828 |  | 0.05462 | PASS |
| biomd0000000484 | 2 | PASS | 0.0345 | 0.0009938 |  | 0.02304 | PASS |
| biomd0000000485 | 2 | PASS | 0.04947 | 0.001245 |  | 0.04573 | PASS |
| biomd0000000486 | 2 | PASS | 0.03012 | 0.0008432 |  | 0.01932 | PASS |
| biomd0000000487 | 6 | PASS | 0.04662 | 0.0008684 |  | 0.02629 | PASS |
| biomd0000000488 | 69 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000489 | 53 | PASS | 0.2408 | 0.001355 |  | 0.1477 | PASS |
| biomd0000000490 | 33 | UNSUPPORTED (bngsim: ModelError: Model contains fast="true" reaction(s) [reaction:v1, reaction:v2, reaction:v3, reaction:v4, reaction:v5, rea) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000491 | 57 | PASS | 0.2844 | 0.00192 |  | 0.1598 | PASS |
| biomd0000000492 | 52 | PASS | 0.2779 | 0.001958 |  | 0.1637 | PASS |
| biomd0000000493 | 3 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000494 | 80 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000495 | 11 | PASS | 0.07375 | 0.0008382 |  | 0.09777 | PASS |
| biomd0000000496 | 295 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000497 | 295 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000499 | 26 | PASS | 0.1687 | 0.00234 |  | 0.2001 | PASS |
| biomd0000000502 | 21 | PASS | 0.2068 | 0.001706 |  | 0.2586 | PASS |
| biomd0000000503 | 76 | PASS | 0.3346 | 0.005872 |  | 2.192 | PASS |
| biomd0000000504 | 75 | PASS | 0.2974 | 0.001597 |  | 0.1728 | PASS |
| biomd0000000505 | 54 | PASS | 2.471 | 0.01748 |  | 11.51 | PASS |
| biomd0000000506 | 54 | PASS | 2.461 | 0.01739 |  | 11.07 | PASS |
| biomd0000000507 | 3 | PASS | 0.06172 | 0.001616 |  | 0.04015 | PASS |
| biomd0000000508 | 16 | PASS | 0.0844 | 0.002752 |  | 0.131 | PASS |
| biomd0000000509 | 16 | PASS | 0.1053 | 0.00328 |  | 0.1526 | PASS |
| biomd0000000510 | 47 | PASS | 0.4182 | 0.00793 |  | 2.584 | PASS |
| biomd0000000511 | 46 | PASS | 0.377 | 0.008184 |  | 2.8 | PASS |
| biomd0000000512 | 39 | UNSUPPORTED (bngsim: ModelError: Model contains fast="true" reaction(s) [reaction:vA_degr_b, reaction:vO_degr_b, reaction:vP_degr_b, reaction) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000513 | 31 | PASS | 0.3008 | 0.00523 |  | 1.253 | PASS |
| biomd0000000514 | 46 | PASS | 0.3677 | 0.008554 |  | 2.728 | PASS |
| biomd0000000515 | 51 | PASS | 0.3609 | 0.008222 |  | 3.097 | PASS |
| biomd0000000516 | 50 | PASS | 0.3751 | 0.008113 |  | 3.058 | PASS |
| biomd0000000517 | 4 | PASS | 0.0889 | 0.0008478 |  | 0.07766 | PASS |
| biomd0000000518 | 4 | PASS | 0.09437 | 0.0006552 |  | 0.07462 | PASS |
| biomd0000000519 | 3 | PASS | 0.07133 | 0.0008923 |  | 0.07056 | PASS |
| biomd0000000520 | 3 | PASS | 0.05925 | 0.0009307 |  | 0.0359 | PASS |
| biomd0000000521 | 4 | PASS | 0.04083 | 0.001158 |  | 0.03485 | PASS |
| biomd0000000522 | 16 | PASS | 0.1201 | 0.001785 |  | 0.09749 | PASS |
| biomd0000000523 | 18 | PASS | 0.07675 | 0.001144 |  | 0.07515 | PASS |
| biomd0000000524 | 18 | PASS | 0.1064 | 0.0009723 |  | 0.07311 | PASS |
| biomd0000000525 | 18 | PASS | 0.1269 | 0.001064 |  | 0.08762 | PASS |
| biomd0000000526 | 18 | PASS | 0.1265 | 0.0009585 |  | 0.08458 | PASS |
| biomd0000000527 | 1 | PASS | 0.04609 | 0.001337 |  | 0.03483 | PASS |
| biomd0000000528 | 13 | PASS | 1.123 | 0.001173 |  | 0.2009 | PASS |
| biomd0000000529 | 13 | PASS | 1.129 | 0.001543 |  | 0.3317 | PASS |
| biomd0000000530 | 10 | PASS | 0.06769 | 0.00152 |  | 0.05045 | PASS |
| biomd0000000533 | 11 | PASS | 0.0643 | 0.002154 |  | 0.0584 | PASS |
| biomd0000000534 | 41 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000535 | 42 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000536 | 39 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000537 | 44 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000538 | 3 | PASS | 0.03955 | 0.001308 |  | 0.02541 | PASS |
| biomd0000000539 | 6 | PASS | 0.07115 | 0.01097 |  | 0.1028 | PASS |
| biomd0000000540 | 22 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000541 | 37 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000542 | 45 | PASS | 0.1849 | 0.005248 |  | 1.136 | PASS |
| biomd0000000543 | 111 | PASS | 0.2987 | 0.00344 |  | 0.3036 | PASS |
| biomd0000000544 | 108 | PASS | 0.375 | 0.003333 |  | 0.2979 | PASS |
| biomd0000000545 | 14 | PASS | 0.08755 | 0.002344 |  | 0.06021 | PASS |
| biomd0000000546 | 3 | PASS | 0.1038 | 0.001826 |  | 0.01683 | PASS |
| biomd0000000547 | 12 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000548 | 3 | PASS | 0.03831 | 0.00498 |  | 0.0501 | PASS |
| biomd0000000549 | 2 | PASS | 0.04902 | 0.00115 |  | 0.03157 | PASS |
| biomd0000000550 | 2 | PASS | 0.04172 | 0.0008969 |  | 0.02521 | PASS |
| biomd0000000551 | 2 | PASS | 0.05891 | 0.001909 |  | 0.04644 | PASS |
| biomd0000000552 | 3 | PASS | 0.05158 | 0.001475 |  | 0.03375 | PASS |
| biomd0000000553 | 3 | PASS | 0.05276 | 0.001486 |  | 0.03332 | PASS |
| biomd0000000554 | 51 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000556 | 6 | PASS | 0.1049 | 0.001542 |  | 0.03835 | PASS |
| biomd0000000557 | 25 | PASS | 0.1503 | 0.002626 |  | 0.3159 | PASS |
| biomd0000000558 | 2 | PASS | 0.06167 | 0.002268 |  | 0.06306 | PASS |
| biomd0000000559 | 90 | PASS | 0.3149 | 0.004315 |  | 0.1215 | PASS |
| biomd0000000560 | 65 | PASS | 0.2793 | 0.002166 |  | 0.1871 | PASS |
| biomd0000000563 | 10 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000564 | 19 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000565 | 26 | PASS | 0.2844 | 0.005637 |  | 1.121 | PASS |
| biomd0000000566 | 2 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000567 | 2 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000568 | 39 | PASS | 0.3169 | 0.01716 |  | 4.598 | PASS |
| biomd0000000569 | 21 | PASS | 0.2715 | 0.001646 |  | 0.3064 | PASS |
| biomd0000000570 | 20 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000571 | 76 | DIFF: bng3 wrong (third engine roadrunner, third engine copasi) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000572 | 26 | PASS | 0.2803 | 0.01752 |  | 4.222 | PASS |
| biomd0000000573 | 2 | PASS | 0.0569 | 0.002444 |  | 0.0184 | PASS |
| biomd0000000575 | 76 | PASS | 0.3678 | 0.003786 |  | 1.172 | PASS |
| biomd0000000576 | 42 | PASS | 0.1976 | 0.003047 |  | 0.1956 | PASS |
| biomd0000000577 | 32 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000578 | 76 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000579 | 240 | PASS | 0.5142 | 0.02007 |  | 6.327 | PASS |
| biomd0000000580 | 39 | PASS | 0.193 | 0.003112 |  | 0.1988 | PASS |
| biomd0000000581 | 28 | PASS | 0.1499 | 0.002082 |  | 0.05687 | PASS |
| biomd0000000582 | 40 | PASS | 0.2478 | 0.003317 |  | 0.3469 | PASS |
| biomd0000000583 | 23 | PASS | 0.1785 | 0.004024 |  | 0.2561 | PASS |
| biomd0000000584 | 35 | PASS | 0.1057 | 0.002828 |  | 0.1307 | PASS |
| biomd0000000585 | 23 | PASS | 0.05643 | 0.001735 |  | 0.07091 | PASS |
| biomd0000000586 | 10 | PASS | 0.08687 | 0.001177 |  | 0.1121 | PASS |
| biomd0000000587 | 10 | PASS | 0.1449 | 0.001146 |  | 0.1133 | PASS |
| biomd0000000588 | 76 | UNSUPPORTED (bngsim: ModelError: Model contains fast="true" reaction(s) [reaction:R1, reaction:R3, reaction:R4, reaction:R5, reaction:R6, rea) |  |  |  |  | withheld: correctness UNSUPPORTED |
| biomd0000000589 | 13 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000590 | 9 | PASS | 0.153 | 0.001647 |  | 0.1544 | PASS |
| biomd0000000591 | 13 | PASS | 0.06452 | 0.001694 |  | 0.1195 | PASS |
| biomd0000000594 | 33 | PASS | 0.3115 | 0.00211 |  | 0.7341 | PASS |
| biomd0000000595 | 218 | PASS | 2.043 | 0.03189 |  | 8.25 | PASS |
| biomd0000000596 | 15 | PASS | 0.3859 | 0.0019 |  | 0.08352 | PASS |
| biomd0000000597 | 28 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000598 | 28 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000599 | 30 | PASS | 0.2198 | 0.002393 |  | 0.2277 | PASS |
| biomd0000000600 | 18 | PASS | 0.1689 | 0.001688 |  | 0.1239 | PASS |
| biomd0000000602 | 56 | PASS | 0.2665 | 0.001049 |  | 0.5981 | PASS |
| biomd0000000603 | 29 | PASS | 0.244 | 0.01547 |  | 2.565 | PASS |
| biomd0000000604 | 29 | PASS | 0.3193 | 0.01277 |  | 2.563 | PASS |
| biomd0000000605 | 29 | PASS | 0.3989 | 0.01421 |  | 2.287 | PASS |
| biomd0000000606 | 29 | PASS | 0.2392 | 0.009951 |  | 2.018 | PASS |
| biomd0000000607 | 29 | PASS | 0.3607 | 0.01191 |  | 2.299 | PASS |
| biomd0000000608 | 52 | PASS | 1.497 | 0.002433 |  | 1.181 | PASS |
| biomd0000000609 | 5 | PASS | 0.06357 | 0.001946 |  | 0.03432 | PASS |
| biomd0000000610 | 29 | PASS | 0.3119 | 0.002718 |  | 1.229 | PASS |
| biomd0000000611 | 66 | PASS | 0.2913 | 0.002477 |  | 0.1575 | PASS |
| biomd0000000612 | 37 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000613 | 31 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000614 | 1 | PASS | 0.0473 | 0.0008858 |  | 0.02952 | PASS |
| biomd0000000615 | 4 | PASS | 1.206 | 0.0006812 |  | 0.07454 | PASS |
| biomd0000000616 | 4 | PASS | 0.09294 | 0.001625 |  | 0.07437 | PASS |
| biomd0000000617 | 1 | PASS | 0.09131 | 0.0006332 |  | 0.1354 | PASS |
| biomd0000000618 | 52 | PASS | 0.2676 | 0.005797 |  | 0.5052 | PASS |
| biomd0000000620 | 35 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000621 | 35 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000622 | 11 | PASS | 0.08499 | 0.001592 |  | 0.08144 | PASS |
| biomd0000000623 | 31 | PASS | 0.2261 | 0.003158 |  | 0.3158 | PASS |
| biomd0000000624 | 7 | PASS | 0.05902 | 0.001159 |  | 0.04629 | PASS |
| biomd0000000625 | 19 | PASS | 0.1505 | 0.002212 |  | 0.1739 | PASS |
| biomd0000000626 | 6 | PASS | 0.09573 | 0.001459 |  | 0.0785 | PASS |
| biomd0000000627 | 65 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000628 | 135 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000629 | 5 | PASS | 0.03947 | 0.001053 |  | 0.02265 | PASS |
| biomd0000000630 | 6 | PASS | 0.08711 | 0.001117 |  | 0.05227 | PASS |
| biomd0000000631 | 12 | PASS | 0.1318 | 0.001292 |  | 0.09201 | PASS |
| biomd0000000632 | 9 | PASS | 0.1676 | 0.001152 |  | 0.07166 | PASS |
| biomd0000000634 | 69 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000635 | 80 | PASS | 0.2227 | 0.002084 |  | 0.4586 | PASS |
| biomd0000000636 | 78 | PASS | 0.8572 | 0.002321 |  | 0.5145 | PASS |
| biomd0000000639 | 17 | PASS | 0.08427 | 0.001257 |  | 0.07048 | PASS |
| biomd0000000640 | 45 | PASS | 0.2174 | 0.00268 |  | 0.2698 | PASS |
| biomd0000000641 | 12 | PASS | 0.05797 | 0.002176 |  | 0.0566 | PASS |
| biomd0000000642 | 4 | PASS | 0.04948 | 0.001301 |  | 0.04061 | PASS |
| biomd0000000644 | 6 | PASS | 0.08903 | 0.002362 |  | 0.09778 | PASS |
| biomd0000000646 | 18 | PASS | 0.1802 | 0.002428 |  | 0.1533 | PASS |
| biomd0000000647 | 11 | PASS | 0.06658 | 0.001478 |  | 0.01007 | PASS |
| biomd0000000648 | 54 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000650 | 3 | PASS | 0.05413 | 0.003212 |  | 0.06547 | PASS |
| biomd0000000651 | 29 | PASS | 0.1533 | 0.004386 |  | 0.292 | PASS |
| biomd0000000652 | 54 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000653 | 54 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000654 | 54 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000655 | 54 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000656 | 54 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000657 | 3 | PASS | 0.06015 | 0.01401 |  | 0.1776 | PASS |
| biomd0000000658 | 16 | PASS | 0.1423 | 0.002509 |  | 0.1508 | PASS |
| biomd0000000659 | 7 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000660 | 20 | PASS | 0.187 | 0.009193 |  | 0.2995 | PASS |
| biomd0000000661 | 7 | PASS | 0.1192 | 0.004067 |  | 0.1223 | PASS |
| biomd0000000662 | 5 | PASS | 0.9719 | 0.001667 |  | 0.04289 | PASS |
| biomd0000000663 | 3 | PASS | 0.07499 | 0.001443 |  | 0.02569 | PASS |
| biomd0000000664 | 8 | PASS | 0.1131 | 0.002208 |  | 0.05599 | PASS |
| biomd0000000665 | 8 | PASS | 0.125 | 0.003442 |  | 0.1001 | PASS |
| biomd0000000666 | 48 | PASS | 0.2391 | 0.01365 |  | 1.603 | PASS |
| biomd0000000667 | 103 | PASS | 0.2441 | 0.02731 |  | 0.2766 | PASS |
| biomd0000000668 | 14 | PASS | 0.1196 | 0.001469 |  | 0.05936 | PASS |
| biomd0000000669 | 7 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000670 | 3 | PASS | 0.05158 | 0.00143 |  | 0.02341 | PASS |
| biomd0000000671 | 7 | PASS | 1.046 | 0.001255 |  | 0.04306 | PASS |
| biomd0000000672 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000674 | 53 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000675 | 21 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000676 | 15 | PASS | 0.06285 | 0.001762 |  | 0.03514 | PASS |
| biomd0000000677 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000678 | 4 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000679 | 4 | PASS | 0.08844 | 0.001438 |  | 0.02239 | PASS |
| biomd0000000680 | 4 | PASS | 0.03254 | 0.001365 |  | 0.01679 | PASS |
| biomd0000000681 | 4 | PASS | 0.06325 | 0.001919 |  | 0.0374 | PASS |
| biomd0000000682 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000683 | 4 | PASS | 0.9751 | 0.003208 |  | 0.06954 | PASS |
| biomd0000000684 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000685 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000686 |  | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| biomd0000000687 | 15 | PASS | 0.1343 | 0.003407 |  | 0.09031 | PASS |
| biomd0000000688 | 16 | PASS | 0.09177 | 0.003283 |  | 0.09828 | PASS |
| biomd0000000689 | 17 | PASS | 0.09231 | 0.001764 |  | 0.07493 | PASS |
| biomd0000000690 | 17 | PASS | 0.09118 | 0.002205 |  | 0.09544 | PASS |
| biomd0000000691 | 19 | REFERENCE_FAILED (bng3: RuntimeError: CVODE failed with flag -1 after reaching the internal step budget) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000692 | 8 | PASS | 0.08386 | 0.001556 |  | 0.07602 | PASS |
| biomd0000000693 | 27 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000695 | 12 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000696 | 9 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000697 | 16 | PASS | 0.1957 | 0.006376 |  | 0.2578 | PASS |
| biomd0000000698 | 7 | PASS | 0.1113 | 0.002207 |  | 0.1565 | PASS |
| biomd0000000699 | 36 | PASS | 0.2741 | 0.003593 |  | 0.3202 | PASS |
| biomd0000000700 | 30 | PASS | 0.2707 | 0.01027 |  | 0.4766 | PASS |
| biomd0000000701 | 36 | PASS | 0.2717 | 0.003605 |  | 0.3253 | PASS |
| biomd0000000702 | 36 | PASS | 0.2735 | 0.004025 |  | 0.3988 | PASS |
| biomd0000000703 | 11 | PASS | 0.2868 | 0.002267 |  | 0.4789 | PASS |
| biomd0000000704 | 17 | PASS | 0.1838 | 0.003803 |  | 0.1775 | PASS |
| biomd0000000705 | 43 | PASS | 0.259 | 0.003407 |  | 0.5848 | PASS |
| biomd0000000706 | 57 | PASS | 0.3556 | 0.005071 |  | 1.545 | PASS |
| biomd0000000707 | 5 | PASS | 0.07039 | 0.003831 |  | 0.05388 | PASS |
| biomd0000000708 | 5 | PASS | 0.07196 | 0.001187 |  | 0.04413 | PASS |
| biomd0000000709 | 5 | PASS | 0.06343 | 0.001723 |  | 0.05131 | PASS |
| biomd0000000710 | 7 | PASS | 0.1012 | 0.002358 |  | 0.04823 | PASS |
| biomd0000000711 | 11 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000712 | 4 | PASS | 0.06662 | 0.002103 |  | 0.02127 | PASS |
| biomd0000000713 | 3 | PASS | 0.07486 | 0.001497 |  | 0.02336 | PASS |
| biomd0000000714 | 4 | PASS | 0.1236 | 0.00166 |  | 0.04778 | PASS |
| biomd0000000715 | 5 | PASS | 0.07701 | 0.001537 |  | 0.02362 | PASS |
| biomd0000000716 | 4 | PASS | 0.09786 | 0.001957 |  | 0.08872 | PASS |
| biomd0000000717 | 4 | PASS | 0.098 | 0.0008989 |  | 0.06495 | PASS |
| biomd0000000718 | 16 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000719 | 7 | PASS | 0.1088 | 0.003244 |  | 0.1194 | PASS |
| biomd0000000720 | 9 | PASS | 0.09287 | 0.007522 |  | 0.4221 | PASS |
| biomd0000000721 | 5 | PASS | 0.09488 | 0.00195 |  | 0.05588 | PASS |
| biomd0000000722 | 5 | PASS | 0.1086 | 0.004626 |  | 0.07019 | PASS |
| biomd0000000723 | 25 | PASS | 0.3349 | 0.02161 |  | 4.387 | PASS |
| biomd0000000724 | 39 | PASS | 0.2347 | 0.002658 |  | 0.1202 | PASS |
| biomd0000000725 | 51 | PASS | 0.2479 | 0.003899 |  | 1.193 | PASS |
| biomd0000000726 | 8 | PASS | 0.08407 | 0.001653 |  | 0.04433 | PASS |
| biomd0000000727 | 30 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000728 | 2 | PASS | 0.05429 | 0.05376 |  | 0.5018 | PASS |
| biomd0000000729 | 3 | PASS | 0.08002 | 0.003532 |  | 0.08627 | PASS |
| biomd0000000730 | 45 | PASS | 0.4199 | 0.003655 |  | 1.216 | PASS |
| biomd0000000731 | 18 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000732 | 5 | PASS | 0.07229 | 0.00298 |  | 0.06095 | PASS |
| biomd0000000733 | 3 | PASS | 1.114 | 0.001883 |  | 0.03135 | PASS |
| biomd0000000734 | 23 | PASS | 0.1556 | 0.003565 |  | 0.3059 | PASS |
| biomd0000000735 | 23 | PASS | 0.3046 | 0.00312 |  | 0.4795 | PASS |
| biomd0000000736 | 12 | DIFF: bng3 wrong (third engine roadrunner, third engine copasi) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000737 | 12 | PASS | 0.1753 | 0.001586 |  | 0.111 | PASS |
| biomd0000000738 | 12 | PASS | 0.1229 | 0.001253 |  | 0.1008 | PASS |
| biomd0000000739 | 24 | PASS | 0.1454 | 0.002862 |  | 0.02418 | PASS |
| biomd0000000740 | 43 | PASS | 0.1953 | 0.002337 |  | 0.2312 | PASS |
| biomd0000000741 | 4 | PASS | 0.09866 | 0.001292 |  | 0.06177 | PASS |
| biomd0000000742 | 2 | PASS | 0.06205 | 0.00111 |  | 0.03596 | PASS |
| biomd0000000743 | 4 | PASS | 0.1424 | 0.001182 |  | 0.07782 | PASS |
| biomd0000000744 | 5 | PASS | 0.1333 | 0.001708 |  | 0.1127 | PASS |
| biomd0000000745 | 5 | PASS | 0.1067 | 0.0008617 |  | 0.02076 | PASS |
| biomd0000000746 | 3 | PASS | 0.07816 | 0.00359 |  | 0.05674 | PASS |
| biomd0000000747 | 33 | PASS | 0.1484 | 0.005178 |  | 0.1353 | PASS |
| biomd0000000748 | 4 | PASS | 0.09054 | 0.001961 |  | 0.04858 | PASS |
| biomd0000000749 | 4 | PASS | 0.09886 | 0.00124 |  | 0.02358 | PASS |
| biomd0000000750 | 8 | PASS | 0.1842 | 0.001703 |  | 0.06502 | PASS |
| biomd0000000751 | 2 | PASS | 0.06068 | 0.00818 |  | 0.09089 | PASS |
| biomd0000000752 | 3 | PASS | 0.07469 | 0.003718 |  | 0.07145 | PASS |
| biomd0000000753 | 2 | PASS | 0.06911 | 0.001246 |  | 0.02536 | PASS |
| biomd0000000754 | 3 | PASS | 0.06338 | 0.002808 |  | 0.06695 | PASS |
| biomd0000000755 | 9 | PASS | 0.05358 | 0.003497 |  | 0.009012 | PASS |
| biomd0000000756 | 4 | PASS | 0.1094 | 0.002692 |  | 0.07334 | PASS |
| biomd0000000757 | 10 | PASS | 0.1546 | 0.002245 |  | 0.1221 | PASS |
| biomd0000000758 | 2 | PASS | 0.05256 | 0.002244 |  | 0.01601 | PASS |
| biomd0000000759 | 6 | PASS | 0.1449 | 0.002081 |  | 0.07699 | PASS |
| biomd0000000760 | 2 | PASS | 0.0609 | 0.001441 |  | 0.01558 | PASS |
| biomd0000000761 | 6 | PASS | 0.1073 | 0.00212 |  | 0.04625 | PASS |
| biomd0000000762 | 2 | PASS | 0.06522 | 0.001128 |  | 0.0148 | PASS |
| biomd0000000763 | 3 | PASS | 0.07569 | 0.002508 |  | 0.06764 | PASS |
| biomd0000000764 | 4 | PASS | 0.08554 | 0.002152 |  | 0.05501 | PASS |
| biomd0000000765 | 4 | PASS | 0.0785 | 0.001778 |  | 0.0273 | PASS |
| biomd0000000766 | 5 | PASS | 0.1034 | 0.003763 |  | 0.08689 | PASS |
| biomd0000000767 | 3 | PASS | 0.06734 | 0.001195 |  | 0.01483 | PASS |
| biomd0000000768 | 5 | PASS | 0.1354 | 0.001752 |  | 0.04723 | PASS |
| biomd0000000769 | 5 | PASS | 0.1429 | 0.003638 |  | 0.1813 | PASS |
| biomd0000000770 | 4 | PASS | 0.1017 | 0.003086 |  | 0.1016 | PASS |
| biomd0000000771 | 3 | PASS | 0.05939 | 0.001175 |  | 0.01205 | PASS |
| biomd0000000773 | 3 | PASS | 0.1091 | 0.001215 |  | 0.08796 | PASS |
| biomd0000000774 | 2 | PASS | 0.07439 | 0.001443 |  | 0.05051 | PASS |
| biomd0000000775 | 4 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000776 | 2 | PASS | 1.077 | 0.001458 |  | 0.02075 | PASS |
| biomd0000000777 | 3 | PASS | 0.06921 | 0.0008711 |  | 0.01331 | PASS |
| biomd0000000778 | 3 | PASS | 0.08128 | 0.004739 |  | 0.06282 | PASS |
| biomd0000000779 | 6 | PASS | 0.165 | 0.001777 |  | 0.08035 | PASS |
| biomd0000000780 | 4 | PASS | 0.1086 | 0.001438 |  | 0.09023 | PASS |
| biomd0000000781 | 3 | PASS | 0.08286 | 0.001411 |  | 0.05511 | PASS |
| biomd0000000782 | 2 | PASS | 0.06275 | 0.001277 |  | 0.03551 | PASS |
| biomd0000000783 | 3 | PASS | 0.06715 | 0.007328 |  | 0.1066 | PASS |
| biomd0000000784 | 3 | PASS | 0.06657 | 0.001243 |  | 0.02737 | PASS |
| biomd0000000785 | 2 | PASS | 0.05373 | 0.00458 |  | 0.06975 | PASS |
| biomd0000000786 | 16 | PASS | 0.2465 | 0.004264 |  | 0.1392 | PASS |
| biomd0000000787 | 2 | PASS | 0.0557 | 0.01399 |  | 0.07333 | PASS |
| biomd0000000788 | 8 | PASS | 0.1193 | 0.003808 |  | 0.1011 | PASS |
| biomd0000000789 | 4 | PASS | 1.03 | 0.001552 |  | 0.05072 | PASS |
| biomd0000000790 | 4 | PASS | 0.1081 | 0.003294 |  | 0.1149 | PASS |
| biomd0000000791 | 5 | PASS | 0.09875 | 0.001304 |  | 0.0329 | PASS |
| biomd0000000792 | 6 | PASS | 0.1069 | 0.00192 |  | 0.09098 | PASS |
| biomd0000000793 | 2 | PASS | 0.05806 | 0.001109 |  | 0.01042 | PASS |
| biomd0000000794 | 17 | PASS | 0.2429 | 0.002775 |  | 0.1362 | PASS |
| biomd0000000795 | 2 | PASS | 0.06606 | 0.001127 |  | 0.01378 | PASS |
| biomd0000000796 | 5 | PASS | 0.1127 | 0.001607 |  | 0.06003 | PASS |
| biomd0000000797 | 4 | PASS | 0.08085 | 0.002278 |  | 0.09222 | PASS |
| biomd0000000798 | 5 | PASS | 0.0805 | 0.001545 |  | 0.05243 | PASS |
| biomd0000000799 | 2 | PASS | 0.05419 | 0.001575 |  | 0.01327 | PASS |
| biomd0000000800 | 3 | PASS | 0.08718 | 0.001309 |  | 0.04973 | PASS |
| biomd0000000801 | 4 | PASS | 0.1162 | 1.11 |  | 27.44 | PASS |
| biomd0000000802 | 4 | PASS | 0.08655 | 0.001704 |  | 0.06936 | PASS |
| biomd0000000804 | 3 | PASS | 0.09112 | 0.001702 |  | 0.02116 | PASS |
| biomd0000000805 | 4 | PASS | 1.062 | 0.002876 |  | 0.03726 | PASS |
| biomd0000000806 | 6 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000807 | 3 | PASS | 0.1326 | 0.001099 |  | 0.08416 | PASS |
| biomd0000000808 | 6 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000809 | 4 | PASS | 0.09114 | 0.001321 |  | 0.02903 | PASS |
| biomd0000000810 | 14 | PASS | 1.182 | 0.006733 |  | 0.5522 | PASS |
| biomd0000000811 | 6 | PASS | 0.2089 | 0.00118 |  | 0.1305 | PASS |
| biomd0000000812 | 6 | PASS | 0.07214 | 0.001394 |  | 0.02198 | PASS |
| biomd0000000813 | 3 | PASS | 0.06982 | 0.001579 |  | 0.05106 | PASS |
| biomd0000000814 | 3 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000815 | 2 | PASS | 0.06981 | 0.001441 |  | 0.05662 | PASS |
| biomd0000000816 | 8 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000817 | 8 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000818 | 11 | DIFF: bng3 wrong (third engine roadrunner, third engine copasi) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000819 | 11 | PASS | 1.015 | 0.002391 |  | 0.4398 | PASS |
| biomd0000000820 | 7 | PASS | 1.033 | 0.002355 |  | 0.07506 | PASS |
| biomd0000000821 | 3 | PASS | 0.9561 | 0.001623 |  | 0.05676 | PASS |
| biomd0000000822 | 8 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000823 | 16 | PASS | 0.1384 | 0.01213 |  | 0.6596 | PASS |
| biomd0000000824 | 2 | PASS | 0.05526 | 0.002259 |  | 0.01899 | PASS |
| biomd0000000825 | 3 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000826 | 13 | PASS | 0.2296 | 0.008929 |  | 1.031 | PASS |
| biomd0000000827 | 10 | REFERENCE_FAILED: bng3 refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000828 | 6 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000829 | 13 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000830 | 7 | PASS | 0.1286 | 0.001003 |  | 0.02437 | PASS |
| biomd0000000831 | 3 | PASS | 0.071 | 0.007518 |  | 0.0425 | PASS |
| biomd0000000832 | 20 | PASS | 0.1864 | 0.007385 |  | 0.9658 | PASS |
| biomd0000000833 | 61 | PASS | 0.4008 | 0.006088 |  | 1.387 | PASS |
| biomd0000000834 | 75 | PASS | 0.4764 | 0.01729 |  | 4.275 | PASS |
| biomd0000000835 | 55 | PASS | 1.654 | 0.01674 |  | 5.566 | PASS |
| biomd0000000836 | 2 | PASS | 0.03425 | 0.001892 |  | 0.01174 | PASS |
| biomd0000000837 | 8 | PASS | 0.1456 | 0.002199 |  | 0.1141 | PASS |
| biomd0000000838 | 3 | PASS | 0.06493 | 0.001374 |  | 0.03888 | PASS |
| biomd0000000839 | 8 | PASS | 0.1369 | 0.006149 |  | 0.316 | PASS |
| biomd0000000840 | 5 | PASS | 0.06736 | 0.001574 |  | 0.03723 | PASS |
| biomd0000000842 | 21 | PASS | 0.2032 | 0.001593 |  | 0.1339 | PASS |
| biomd0000000843 | 10 | PASS | 0.1227 | 0.001521 |  | 0.09565 | PASS |
| biomd0000000844 | 9 | PASS | 0.2269 | 0.04563 |  | 2.139 | PASS |
| biomd0000000845 | 3 | PASS | 0.07008 | 0.007967 |  | 0.1612 | PASS |
| biomd0000000846 | 3 | PASS | 0.07478 | 0.001426 |  | 0.03583 | PASS |
| biomd0000000848 | 9 | PASS | 0.1406 | 0.001431 |  | 0.09688 | PASS |
| biomd0000000849 | 23 | PASS | 0.3277 | 0.01187 |  | 1.435 | PASS |
| biomd0000000850 | 3 | PASS | 1.021 | 0.001366 |  | 0.03233 | PASS |
| biomd0000000851 | 5 | PASS | 0.0722 | 0.0009497 |  | 0.0124 | PASS |
| biomd0000000852 | 6 | PASS | 0.1394 | 0.00164 |  | 0.09882 | PASS |
| biomd0000000853 | 9 | PASS | 0.1414 | 0.001462 |  | 0.1344 | PASS |
| biomd0000000854 | 4 | PASS | 0.07266 | 0.001352 |  | 0.0556 | PASS |
| biomd0000000855 | 4 | PASS | 0.1434 | 0.001279 |  | 0.1396 | PASS |
| biomd0000000856 | 26 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000857 | 10 | PASS | 0.1321 | 0.007208 |  | 0.2917 | PASS |
| biomd0000000858 | 10 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000859 | 13 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000860 | 4 | PASS | 0.04288 | 0.001494 |  | 0.03042 | PASS |
| biomd0000000861 | 26 | PASS | 0.1627 | 0.00247 |  | 0.2377 | PASS |
| biomd0000000862 | 9 | PASS | 0.0713 | 0.002043 |  | 0.103 | PASS |
| biomd0000000863 | 6 | PASS | 0.1874 | 0.001046 |  | 0.04813 | PASS |
| biomd0000000864 | 7 | PASS | 0.08373 | 0.001745 |  | 0.05966 | PASS |
| biomd0000000867 | 10 | PASS | 0.127 | 0.001768 |  | 0.1392 | PASS |
| biomd0000000872 | 7 | PASS | 0.1985 | 0.002036 |  | 0.05986 | PASS |
| biomd0000000873 | 42 | PASS | 0.2714 | 0.003534 |  | 0.259 | PASS |
| biomd0000000874 | 4 | PASS | 0.08085 | 0.001494 |  | 0.02835 | PASS |
| biomd0000000875 | 4 | PASS | 0.0668 | 0.001044 |  | 0.01572 | PASS |
| biomd0000000876 | 4 | PASS | 0.0552 | 0.01208 |  | 0.1735 | PASS |
| biomd0000000877 | 4 | PASS | 0.07816 | 0.00172 |  | 0.0679 | PASS |
| biomd0000000878 | 3 | REFERENCE_FAILED (bng3: RuntimeError: CVODE failed with flag -1 after reaching the internal step budget) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000879 | 3 | DIFF: unattributed (checks disagree: third engine roadrunner -> bng3; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| biomd0000000880 | 4 | PASS | 0.08801 | 0.001429 |  | 0.07026 | PASS |
| biomd0000000882 | 3 | PASS | 0.06333 | 0.001032 |  | 0.01264 | PASS |
| biomd0000000883 | 75 | PASS | 0.2942 | 0.01858 |  | 2.178 | PASS |
| biomd0000000884 | 3 | PASS | 0.07345 | 0.001639 |  | 0.07051 | PASS |
| biomd0000000885 | 4 | PASS | 0.07381 | 0.001855 |  | 0.07184 | PASS |
| biomd0000000886 | 5 | PASS | 0.09094 | 0.002828 |  | 0.1175 | PASS |
| biomd0000000887 | 4 | PASS | 0.06806 | 0.001364 |  | 0.04379 | PASS |
| biomd0000000888 | 4 | PASS | 0.09522 | 0.001644 |  | 0.03853 | PASS |
| biomd0000000889 | 12 | PASS | 1.111 | 0.001524 |  | 0.3453 | PASS |
| biomd0000000890 | 3 | PASS | 0.06194 | 0.001596 |  | 0.0375 | PASS |
| biomd0000000891 | 3 | PASS | 0.0726 | 0.001441 |  | 0.02229 | PASS |
| biomd0000000892 | 4 | PASS | 0.07802 | 0.001347 |  | 0.02636 | PASS |
| biomd0000000893 | 3 | PASS | 0.0627 | 0.02108 |  | 0.2567 | PASS |
| biomd0000000894 | 3 | PASS | 0.07303 | 0.001627 |  | 0.02512 | PASS |
| biomd0000000895 | 9 | PASS | 0.194 | 0.003121 |  | 0.2312 | PASS |
| biomd0000000896 | 9 | PASS | 0.1032 | 0.002138 |  | 0.0744 | PASS |
| biomd0000000897 | 2 | PASS | 0.0586 | 0.001017 |  | 0.0124 | PASS |
| biomd0000000898 | 5 | PASS | 0.09061 | 0.001537 |  | 0.1005 | PASS |
| biomd0000000899 | 12 | PASS | 0.1913 | 0.001653 |  | 0.1225 | PASS |
| biomd0000000900 | 3 | PASS | 0.9558 | 0.01003 |  | 0.2232 | PASS |
| biomd0000000901 | 3 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000903 | 5 | PASS | 0.1056 | 0.001141 |  | 0.07256 | PASS |
| biomd0000000904 | 4 | PASS | 0.0905 | 0.001491 |  | 0.07527 | PASS |
| biomd0000000905 | 5 | PASS | 0.08561 | 0.001563 |  | 0.03353 | PASS |
| biomd0000000906 | 3 | PASS | 0.06452 | 0.001165 |  | 0.01628 | PASS |
| biomd0000000907 | 34 | PASS | 0.3183 | 0.001554 |  | 0.09973 | PASS |
| biomd0000000908 | 7 | PASS | 0.1446 | 0.001327 |  | 0.09875 | PASS |
| biomd0000000909 | 4 | PASS | 0.08696 | 0.001212 |  | 0.05997 | PASS |
| biomd0000000910 | 3 | PASS | 1.115 | 0.001573 |  | 0.01992 | PASS |
| biomd0000000911 | 3 | PASS | 0.06533 | 0.001382 |  | 0.04845 | PASS |
| biomd0000000912 | 3 | PASS | 0.05485 | 0.00475 |  | 0.1005 | PASS |
| biomd0000000913 | 6 | PASS | 0.1319 | 0.001181 |  | 0.08682 | PASS |
| biomd0000000914 | 5 | PASS | 0.04319 | 0.001612 |  | 0.06377 | PASS |
| biomd0000000915 | 10 | PASS | 0.07312 | 0.0008295 |  | 0.06618 | PASS |
| biomd0000000916 | 5 | PASS | 0.05731 | 0.001371 |  | 0.02027 | PASS |
| biomd0000000917 | 3 | PASS | 0.08289 | 0.00454 |  | 0.1072 | PASS |
| biomd0000000918 | 8 | PASS | 0.1288 | 0.002407 |  | 0.09119 | PASS |
| biomd0000000920 | 4 | PASS | 0.08003 | 0.001238 |  | 0.01933 | PASS |
| biomd0000000921 | 5 | PASS | 0.09198 | 0.001786 |  | 0.08383 | PASS |
| biomd0000000922 | 3 | PASS | 0.05395 | 0.001186 |  | 0.03674 | PASS |
| biomd0000000923 | 4 | PASS | 1.104 | 0.01049 |  | 0.08562 | PASS |
| biomd0000000924 | 6 | PASS | 1.151 | 0.00641 |  | 0.09356 | PASS |
| biomd0000000925 | 16 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000926 | 8 | PASS | 0.1693 | 0.001865 |  | 0.4192 | PASS |
| biomd0000000928 | 4 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000929 | 5 | PASS | 0.1219 | 0.001349 |  | 0.1297 | PASS |
| biomd0000000930 | 4 | PASS | 0.0975 | 0.001203 |  | 0.02829 | PASS |
| biomd0000000931 | 3 | PASS | 0.08894 | 0.001276 |  | 0.07513 | PASS |
| biomd0000000932 | 4 | PASS | 0.06103 | 0.005018 |  | 0.06892 | PASS |
| biomd0000000933 | 3 | PASS | 0.06631 | 0.005884 |  | 0.05711 | PASS |
| biomd0000000934 | 16 | PASS | 0.1266 | 0.002379 |  | 0.04889 | PASS |
| biomd0000000935 | 2 | PASS | 0.03839 | 0.002001 |  | 0.01622 | PASS |
| biomd0000000936 | 1 | PASS | 0.0434 | 0.001761 |  | 0.01238 | PASS |
| biomd0000000937 | 3 | PASS | 0.05947 | 0.004516 |  | 0.04613 | PASS |
| biomd0000000938 | 5 | PASS | 0.08467 | 0.004387 |  | 0.06529 | PASS |
| biomd0000000939 | 60 | PASS | 0.4566 | 0.01053 |  | 1.177 | PASS |
| biomd0000000940 | 20 | PASS | 0.2075 | 0.002383 |  | 0.2142 | PASS |
| biomd0000000941 | 8 | PASS | 0.1052 | 0.007408 |  | 0.2398 | PASS |
| biomd0000000942 | 18 | PASS | 0.1237 | 0.003743 |  | 0.1416 | PASS |
| biomd0000000943 | 52 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000944 | 3 | PASS | 0.08135 | 0.007746 |  | 0.1346 | PASS |
| biomd0000000945 | 5 | PASS | 0.0602 | 0.001276 |  | 0.04931 | PASS |
| biomd0000000946 | 7 | PASS | 0.08308 | 0.001412 |  | 0.07475 | PASS |
| biomd0000000947 | 9 | PASS | 0.09154 | 0.001777 |  | 0.06803 | PASS |
| biomd0000000948 | 6 | PASS | 0.06484 | 0.002139 |  | 0.05759 | PASS |
| biomd0000000949 | 7 | PASS | 0.2315 | 0.001316 |  | 0.2922 | PASS |
| biomd0000000950 | 7 | PASS | 0.1705 | 0.002734 |  | 0.2353 | PASS |
| biomd0000000951 | 34 | REFERENCE_FAILED: bng3 refuted by copasi, roadrunner |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| biomd0000000952 | 15 | PASS | 0.1405 | 0.009121 |  | 0.2874 | PASS |
| biomd0000000953 | 27 | PASS | 0.2597 | 0.005527 |  | 0.4965 | PASS |
| biomd0000000954 | 25 | PASS | 0.3304 | 0.008255 |  | 0.6986 | PASS |
| biomd0000000959 | 41 | PASS | 1.111 | 0.007294 |  | 0.5156 | PASS |
| biomd0000000965 | 5 | PASS | 0.1208 | 0.003389 |  | 0.1239 | PASS |
| biomd0000000966 | 7 | PASS | 0.0976 | 0.001671 |  | 0.03434 | PASS |
| biomd0000000967 | 4 | PASS | 0.09582 | 0.001515 |  | 0.02159 | PASS |
| biomd0000000968 | 10 | PASS | 0.07266 | 0.001616 |  | 0.01254 | PASS |
| biomd0000000973 | 2 | PASS | 0.06431 | 0.001216 |  | 0.01381 | PASS |
| biomd0000000975 | 19 | PASS | 0.3137 | 0.007944 |  | 0.6123 | PASS |
| biomd0000000979 | 5 | PASS | 0.05928 | 0.001507 |  | 0.0198 | PASS |
| biomd0000000985 | 7 | PASS | 0.05498 | 0.001925 |  | 0.05965 | PASS |
| biomd0000000986 | 8 | PASS | 0.07764 | 0.00167 |  | 0.02607 | PASS |
| biomd0000000987 | 9 | PASS | 0.07235 | 0.001334 |  | 0.01382 | PASS |
| biomd0000000989 | 23 | PASS | 0.286 | 0.004559 |  | 0.6091 | PASS |
| biomd0000000990 | 23 | PASS | 0.3226 | 0.004929 |  | 0.607 | PASS |
| biomd0000000994 | 23 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000995 | 23 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000996 | 23 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000000997 | 23 | PASS | 0.238 | 0.003495 |  | 0.4154 | PASS |
| biomd0000000998 | 23 | PASS | 0.3112 | 0.004086 |  | 0.5499 | PASS |
| biomd0000000999 | 23 | PASS | 0.2858 | 0.003773 |  | 0.5689 | PASS |
| biomd0000001000 | 23 | PASS | 0.2829 | 0.005698 |  | 0.5304 | PASS |
| biomd0000001001 | 23 | PASS | 0.2332 | 0.004849 |  | 0.5383 | PASS |
| biomd0000001002 | 23 | PASS | 0.3141 | 0.004744 |  | 0.5403 | PASS |
| biomd0000001003 | 23 | PASS | 0.2838 | 0.004843 |  | 0.5457 | PASS |
| biomd0000001004 | 10 | PASS | 0.08975 | 0.002594 |  | 0.03927 | PASS |
| biomd0000001005 | 41 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000001006 | 10 | PASS | 0.1526 | 0.004373 |  | 0.1735 | PASS |
| biomd0000001007 | 4 | PASS | 0.1064 | 0.005642 |  | 0.1897 | PASS |
| biomd0000001009 | 6 | PASS | 0.1666 | 0.003386 |  | 0.2315 | PASS |
| biomd0000001010 | 3 | PASS | 0.1198 | 0.002631 |  | 0.1392 | PASS |
| biomd0000001011 | 3 | PASS | 0.06323 | 0.001623 |  | 0.03553 | PASS |
| biomd0000001012 | 4 | PASS | 0.08031 | 0.003581 |  | 0.1025 | PASS |
| biomd0000001013 | 2 | PASS | 0.05987 | 0.001288 |  | 0.03859 | PASS |
| biomd0000001014 | 5 | PASS | 0.08463 | 0.002385 |  | 0.06361 | PASS |
| biomd0000001015 | 6 | PASS | 1.059 | 0.001421 |  | 0.07578 | PASS |
| biomd0000001016 | 8 | PASS | 0.07489 | 0.00234 |  | 0.06587 | PASS |
| biomd0000001017 | 13 | PASS | 0.1048 | 0.001288 |  | 0.06713 | PASS |
| biomd0000001018 | 22 | PASS | 0.1753 | 0.001856 |  | 0.1372 | PASS |
| biomd0000001019 | 3 | DIFF: bng3 wrong (third engine roadrunner, third engine copasi) |  |  |  |  | withheld: correctness DIFF |
| biomd0000001020 | 3 | PASS | 0.08228 | 0.002734 |  | 0.05165 | PASS |
| biomd0000001021 | 7 | PASS | 0.08348 | 0.002443 |  | 0.05155 | PASS |
| biomd0000001022 | 4 | PASS | 0.06382 | 0.002686 |  | 0.05459 | PASS |
| biomd0000001023 | 3 | PASS | 0.08078 | 0.001201 |  | 0.02182 | PASS |
| biomd0000001024 | 2 | PASS | 0.05053 | 0.004881 |  | 0.05269 | PASS |
| biomd0000001025 | 4 | PASS | 1.124 | 0.002776 |  | 0.06606 | PASS |
| biomd0000001026 | 1 | PASS | 0.0511 | 0.001244 |  | 0.04262 | PASS |
| biomd0000001027 | 20 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000001028 | 21 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000001029 | 21 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000001030 | 3 | PASS | 0.06226 | 0.001106 |  | 0.04098 | PASS |
| biomd0000001031 | 3 | PASS | 0.05198 | 0.001653 |  | 0.0351 | PASS |
| biomd0000001032 | 4 | PASS | 0.06714 | 0.002167 |  | 0.07252 | PASS |
| biomd0000001033 | 6 | PASS | 0.1313 | 0.003161 |  | 0.1421 | PASS |
| biomd0000001034 | 4 | PASS | 0.07382 | 0.001367 |  | 0.05466 | PASS |
| biomd0000001035 | 4 | PASS | 0.07679 | 0.001591 |  | 0.0558 | PASS |
| biomd0000001036 | 3 | PASS | 0.06821 | 0.002295 |  | 0.05147 | PASS |
| biomd0000001037 | 2 | PASS | 0.05217 | 0.001194 |  | 0.01097 | PASS |
| biomd0000001038 | 3 | PASS | 0.06676 | 0.001585 |  | 0.04861 | PASS |
| biomd0000001039 | 20 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000001040 | 1 | PASS | 0.05231 | 0.001268 |  | 0.04133 | PASS |
| biomd0000001041 | 4 | PASS | 1.124 | 0.002001 |  | 0.06019 | PASS |
| biomd0000001042 | 6 | PASS | 0.1518 | 0.00246 |  | 0.1427 | PASS |
| biomd0000001043 | 4 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000001044 | 30 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000001047 | 4 | PASS | 0.08129 | 0.001728 |  | 0.08414 | PASS |
| biomd0000001048 | 3 | PASS | 0.07127 | 0.001402 |  | 0.05896 | PASS |
| biomd0000001052 | 3 | PASS | 0.1056 | 0.001183 |  | 0.03215 | PASS |
| biomd0000001053 | 6 | PASS | 0.06058 | 0.004323 |  | 0.1528 | PASS |
| biomd0000001054 | 7 | PASS | 0.06515 | 0.001892 |  | 0.03014 | PASS |
| biomd0000001055 | 19 | PASS | 0.1528 | 0.002051 |  | 0.06143 | PASS |
| biomd0000001056 | 3 | PASS | 0.06629 | 0.001707 |  | 0.04324 | PASS |
| biomd0000001057 | 2 | PASS | 0.05406 | 0.001543 |  | 0.03459 | PASS |
| biomd0000001058 | 10 | PASS | 0.2661 | 0.007088 |  | 0.5679 | PASS |
| biomd0000001059 | 10 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000001060 | 2 | PASS | 0.0852 | 0.001844 |  | 0.02705 | PASS |
| biomd0000001065 | 148 | PASS | 1.203 | 0.04384 |  | 10.67 | PASS |
| biomd0000001072 | 6 | NOT_APPLICABLE |  |  |  |  | withheld: correctness NOT_APPLICABLE |
| biomd0000001077 | 15 | PASS | 0.1362 | 0.001742 |  | 0.1205 | PASS |

Structure not shown on 28 of 992 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

