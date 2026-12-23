## amici-sens-antimony: BNGsim vs AMICI: full forward sensitivities on the Antimony models of lanl/ssys

117 of 117 models have a correctness result: PASS 116, REFERENCE_FAILED 1.
Timed where both agreed: 76 models.
- other/bngsim warm solve, geometric mean 1.99 (95% CI 1.86-2.13; 76 models)
- other/bngsim pre-simulation, geometric mean 12.9 (95% CI 12.4-13.4; 76 models)
- other_ode/bngsim_ode warm solve, geometric mean 2.46 (95% CI 2.36-2.56; 76 models)

| model | species | finding | bngsim pre-sim s | bngsim solve s | other pre-sim s | other solve s | bngsim_ode pre-sim s | bngsim_ode solve s | timing |
|---|---:|---|---:|---:|---:|---:|---:|---:|---|
| ssys.test_models1.m01_exp_decay | 1 | PASS | 1.48 | 0.003104 | 19.41 | 0.006543 | 0.294 | 0.00129 | PASS |
| ssys.test_models1.m02_logistic | 1 | PASS | 1.257 | 0.002387 | 19.2 | 0.005001 | 0.3014 | 0.000752 | PASS |
| ssys.test_models1.m03_lotka_volterra | 2 | PASS | 1.392 | 0.005202 | 19.25 | 0.01197 | 0.3145 | 0.0009039 | PASS |
| ssys.test_models1.m04_mass_action_branch | 4 | PASS | 1.805 | 0.00217 | 21.1 | 0.005911 | 0.3269 | 0.0005879 | PASS |
| ssys.test_models1.m05_three_term_sum | 1 | PASS | 1.276 | 0.003703 | 18.69 | 0.008012 | 0.2532 | 0.001079 | PASS |
| ssys.test_models1.m06_feedback | 2 | PASS | 1.377 | 0.003398 | 19.66 | 0.008035 | 0.229 | 0.000897 | PASS |
| ssys.test_models1.m07_sir | 3 | PASS | 1.644 | 0.003185 | 20.57 | 0.009233 | 0.3607 | 0.0009906 | PASS |
| ssys.test_models1.m08_bertalanffy | 1 | PASS | 1.73 | 0.004676 | 21.25 | 0.01034 | 0.2455 | 0.001458 | PASS |
| ssys.test_models1.m09_a_plus_b_to_c | 3 | PASS | 1.256 | 0.002281 | 20.9 | 0.00727 | 0.2864 | 0.001006 | PASS |
| ssys.test_models1.m10_van_der_pol | 2 | PASS | 1.572 | 0.004957 | 22.23 | 0.01227 | 0.3281 | 0.001727 | PASS |
| ssys.test_models1.m11_monod_chemostat | 2 | PASS | 1.376 | 0.002161 | 17.79 | 0.004542 | 0.2346 | 0.0006622 | PASS |
| ssys.test_models1.m12_toy_mass_action | 2 | PASS | 1.32 | 0.00226 | 18.38 | 0.00575 | 0.279 | 0.0005404 | PASS |
| ssys.test_models1.m13_composite_func_decomp | 1 | PASS | 1.291 | 0.001671 | 17.96 | 0.003323 | 0.3017 | 0.0005642 | PASS |
| ssys.test_models1.m14_michaelis_menten_prod_deg | 1 | PASS | 1.414 | 0.002958 | 18.84 | 0.006697 | 0.2302 | 0.0007805 | PASS |
| ssys.test_models1.m15_tryptophan_operon | 3 | PASS | 1.706 | 0.003389 | 18.81 | 0.007472 | 0.2671 | 0.0006125 | PASS |
| ssys.test_models1.m16_normal_dens | 2 | PASS |  |  |  |  | 0.2247 | 0.0006296 | PASS |
| ssys.test_models1.m17_central_t | 2 | PASS | 1.603 | 0.00343 | 19.16 | 0.007042 | 0.2624 | 0.001244 | PASS |
| ssys.test_models1.m18_goodwin | 3 | PASS | 1.574 | 0.007897 | 19.02 | 0.01384 | 0.2638 | 0.0008222 | PASS |
| ssys.test_models1.m19_rm_predator_prey | 2 | PASS | 1.569 | 0.004184 | 18.74 | 0.00997 | 0.2603 | 0.0007572 | PASS |
| ssys.test_models1.m20_briggs_haldane | 3 | PASS | 1.309 | 0.002896 | 18.91 | 0.004998 | 0.256 | 0.0006822 | PASS |
| ssys.test_models1.m21_haldane_chemostat | 2 | PASS | 1.293 | 0.004224 | 21.81 | 0.01011 | 0.2357 | 0.0007059 | PASS |
| ssys.test_models1.m22_brusselator | 2 | PASS | 1.353 | 0.004856 | 18.55 | 0.01023 | 0.3224 | 0.001224 | PASS |
| ssys.test_models1.m23_mwc | 11 | PASS | 2.369 | 0.004293 | 22.94 | 0.01254 | 0.2886 | 0.0008741 | PASS |
| ssys.test_models1.m24_scalarexplog | 1 | PASS | 1.575 | 0.001478 | 18.87 | 0.002789 | 0.243 | 0.0005984 | PASS |
| ssys.test_models1.m25_cstr | 2 | PASS | 1.356 | 0.003917 | 19.8 | 0.008491 | 0.2529 | 0.0006163 | PASS |
| ssys.test_models1.m26_cos_growth | 2 | PASS |  |  |  |  | 1.162 | 0.002364 | PASS |
| ssys.test_models1.m27_spiral | 2 | PASS |  |  |  |  | 0.2635 | 0.001151 | PASS |
| ssys.test_models1.m28_torus | 3 | PASS |  |  |  |  | 0.3007 | 0.001322 | PASS |
| ssys.test_models1.m29_time_varying_beta | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| ssys.test_models2.s1987_4c_exp_composition | 1 | PASS | 1.489 | 0.0009733 | 18.98 | 0.002234 | 0.241 | 0.0004142 | PASS |
| ssys.test_models2.s1987_4d_sum_reduction | 1 | PASS |  |  |  |  | 0.2809 | 0.0006721 | PASS |
| ssys.test_models2.s1987_5_cstr | 2 | PASS | 1.552 | 0.003888 | 19.34 | 0.006805 | 0.2473 | 0.0007594 | PASS |
| ssys.test_models2.s1987_a1_exponential | 1 | PASS |  |  |  |  | 0.2362 | 0.0006482 | PASS |
| ssys.test_models2.s1987_a2_riccati | 1 | PASS |  |  |  |  | 0.248 | 0.001576 | PASS |
| ssys.test_models2.s1987_a3_cos_growth | 1 | PASS |  |  |  |  | 1.179 | 0.002364 | PASS |
| ssys.test_models2.s1987_a4_logistic | 1 | PASS |  |  |  |  | 0.2292 | 0.0009976 | PASS |
| ssys.test_models2.s1987_a5_spiral | 1 | PASS |  |  |  |  | 0.2438 | 0.0005589 | PASS |
| ssys.test_models2.s1987_b1_lotka_volterra | 2 | PASS |  |  |  |  | 0.2547 | 0.003518 | PASS |
| ssys.test_models2.s1987_b2_linear_chain | 3 | PASS |  |  |  |  | 0.2671 | 0.001436 | PASS |
| ssys.test_models2.s1987_b3_nonlinear_chain | 3 | PASS |  |  |  |  | 0.2669 | 0.001802 | PASS |
| ssys.test_models2.s1987_b4_torus | 3 | PASS |  |  |  |  | 0.3123 | 0.001505 | PASS |
| ssys.test_models2.s1987_b5_rigid_body | 3 | PASS |  |  |  |  | 0.2435 | 0.002624 | PASS |
| ssys.test_models2.s1987_b_binary | 3 | PASS |  |  |  |  | 0.2668 | 0.0009662 | PASS |
| ssys.test_models2.s1987_c1_decay_chain | 10 | PASS |  |  |  |  | 0.3006 | 0.002013 | PASS |
| ssys.test_models2.s1987_c2_decay_chain2 | 10 | PASS |  |  |  |  | 0.2694 | 0.001157 | PASS |
| ssys.test_models2.s1987_c3_parabolic_pde | 10 | PASS |  |  |  |  | 0.3409 | 0.0007673 | PASS |
| ssys.test_models2.s1987_c_implicit_de | 2 | PASS | 1.227 | 0.002218 | 17.64 | 0.006036 | 0.2962 | 0.0009283 | PASS |
| ssys.test_models2.s1987_d1_orbit_e0.1 | 4 | PASS | 1.467 | 0.00466 | 17.85 | 0.008852 | 0.3126 | 0.001201 | PASS |
| ssys.test_models2.s1987_d2_orbit_e0.3 | 4 | PASS | 1.828 | 0.005522 | 18.63 | 0.008696 | 0.4323 | 0.001484 | PASS |
| ssys.test_models2.s1987_d3_orbit_e0.5 | 4 | PASS | 1.776 | 0.006176 | 18.37 | 0.009973 | 0.3151 | 0.001661 | PASS |
| ssys.test_models2.s1987_d4_orbit_e0.7 | 4 | PASS | 1.434 | 0.004226 | 17.29 | 0.006445 | 0.29 | 0.001256 | PASS |
| ssys.test_models2.s1987_d5_orbit_e0.9 | 4 | PASS | 1.457 | 0.005236 | 18.58 | 0.007578 | 0.2931 | 0.001573 | PASS |
| ssys.test_models2.s1987_e1_bessel | 2 | PASS |  |  |  |  | 0.2275 | 0.001711 | PASS |
| ssys.test_models2.s1987_e2_van_der_pol | 2 | PASS |  |  |  |  | 0.2718 | 0.00401 | PASS |
| ssys.test_models2.s1987_e3_duffing | 2 | PASS |  |  |  |  | 1.191 | 0.002393 | PASS |
| ssys.test_models2.s1987_e4_falling_body | 2 | PASS |  |  |  |  | 0.2707 | 0.00119 | PASS |
| ssys.test_models2.s1987_e5_implicit | 2 | PASS |  |  |  |  | 0.2162 | 0.000488 | PASS |
| ssys.test_models3.a2013_power_system_2machine | 4 | PASS |  |  |  |  | 1.169 | 0.001208 | PASS |
| ssys.test_models3.a2013_power_system_3machine | 4 | PASS |  |  |  |  | 1.256 | 0.003804 | PASS |
| ssys.test_models3.a2017_gompertz_recasting | 1 | PASS |  |  |  |  | 1.205 | 0.001504 | PASS |
| ssys.test_models3.dn2015_planetary_motion | 2 | PASS |  |  |  |  | 0.2394 | 0.0005442 | PASS |
| ssys.test_models3.dn2015b_michaelis_menten | 1 | PASS |  |  |  |  | 0.2282 | 0.001642 | PASS |
| ssys.test_models3.dn2015b_sinx_recasting | 1 | PASS |  |  |  |  | 1.128 | 0.001489 | PASS |
| ssys.test_models3.hbf1998_brusselator | 2 | PASS | 1.375 | 0.004753 | 19.12 | 0.01215 | 0.3224 | 0.001318 | PASS |
| ssys.test_models3.hbf1998_morse_oscillator | 2 | PASS |  |  |  |  | 0.2556 | 0.003076 | PASS |
| ssys.test_models3.hbf1998_semiconductor_exciton | 2 | PASS | 1.808 | 0.003451 | 19.42 | 0.006489 | 0.3465 | 0.0006438 | PASS |
| ssys.test_models3.hbf1998_three_wave | 3 | PASS |  |  |  |  | 0.3068 | 0.001417 | PASS |
| ssys.test_models3.i1988_metabolic_pathway | 9 | PASS | 1.969 | 0.02457 | 19.85 | 0.0503 | 0.33 | 0.0009602 | PASS |
| ssys.test_models3.kpw2024_exponential_lifting | 1 | PASS |  |  |  |  | 0.2439 | 0.0005429 | PASS |
| ssys.test_models3.ms2007_fermentation_yeast | 5 | PASS | 2.161 | 0.05715 | 20.32 | 0.02052 | 0.3655 | 0.00182 | PASS |
| ssys.test_models3.ms2007_mm_to_gma | 1 | PASS | 1.505 | 0.003429 | 18.54 | 0.007473 | 0.3097 | 0.0009241 | PASS |
| ssys.test_models3.ms2007_tryptophan_operon | 3 | PASS | 1.587 | 0.002974 | 23.02 | 0.007455 | 0.3091 | 0.0006802 | PASS |
| ssys.test_models3.p2011_branched_sc | 4 | PASS | 1.732 | 0.00423 | 22.31 | 0.004718 | 0.3543 | 0.0005316 | PASS |
| ssys.test_models3.p2011_linear_pathway_mm | 2 | PASS |  |  |  |  | 0.2688 | 0.0005838 | PASS |
| ssys.test_models3.pp2005_cstr_arrhenius | 2 | PASS | 1.456 | 0.003596 | 21.42 | 0.006762 | 0.2782 | 0.0005287 | PASS |
| ssys.test_models3.pp2005_exponential_exact | 1 | PASS |  |  |  |  | 0.2533 | 0.001451 | PASS |
| ssys.test_models3.rv1990_central_chisquared | 3 | PASS | 1.67 | 0.002707 | 19.03 | 0.006461 | 0.3307 | 0.001036 | PASS |
| ssys.test_models3.rv1990_central_f | 3 | PASS | 1.579 | 0.002098 | 18.75 | 0.004277 | 0.2789 | 0.0006916 | PASS |
| ssys.test_models3.rv1990_central_t_density | 3 | PASS | 1.413 | 0.001487 | 18.96 | 0.002736 | 0.2478 | 0.0005349 | PASS |
| ssys.test_models3.s1988_monod_chemostat | 2 | PASS | 1.386 | 0.002739 | 18.07 | 0.006212 | 0.3192 | 0.0006477 | PASS |
| ssys.test_models3.s1993_mixed_terms | 2 | PASS |  |  |  |  | 0.2782 | 0.001449 | PASS |
| ssys.test_models3.s1993_sum_radical | 1 | PASS |  |  |  |  | 0.2403 | 0.0005508 | PASS |
| ssys.test_models3.v1988a_endemic_infection | 3 | PASS | 1.447 | 0.002225 | 18.69 | 0.004453 | 0.2585 | 0.0005065 | PASS |
| ssys.test_models3.v1988a_sin_exp_system | 2 | PASS |  |  |  |  | 1.211 | 0.0005574 | PASS |
| ssys.test_models3.v1988a_weibull_growth | 1 | PASS | 1.463 | 0.004826 | 20.78 | 0.00931 | 0.2787 | 0.0008639 | PASS |
| ssys.test_models3.v1988b_exponential_ode | 1 | PASS |  |  |  |  | 0.232 | 0.001633 | PASS |
| ssys.test_models3.v1988b_gma_to_ssystem | 3 | PASS | 1.266 | 0.001531 | 23.38 | 0.003313 | 0.3074 | 0.000496 | PASS |
| ssys.test_models3.v1990_cooke_endemic | 3 | PASS | 1.494 | 0.002385 | 18.63 | 0.004435 | 0.2447 | 0.0005439 | PASS |
| ssys.test_models3.v1990_endemic_exp_infection | 2 | PASS | 2.013 | 0.0072 | 19.4 | 0.01066 | 0.2848 | 0.0006896 | PASS |
| ssys.test_models3.v1990_kemper_endemic | 3 | PASS | 1.653 | 0.002159 | 21.63 | 0.006311 | 0.2656 | 0.0005261 | PASS |
| ssys.test_models3.v1992_blasius_equation | 3 | PASS | 1.218 | 0.004683 | 18.29 | 0.01081 | 0.3084 | 0.001681 | PASS |
| ssys.test_models3.v1992_log_ode | 3 | PASS |  |  |  |  | 1.331 | 0.0007881 | PASS |
| ssys.test_models3.v1993_blue_sky | 2 | PASS | 1.363 | 0.003684 | 19.02 | 0.007652 | 0.2928 | 0.001342 | PASS |
| ssys.test_models3.v1993_forced_oscillator | 2 | PASS | 1.378 | 0.002653 | 17.3 | 0.007052 | 0.3206 | 0.000986 | PASS |
| ssys.test_models3.v1993_rossler_band | 3 | PASS | 1.579 | 0.002278 | 19.6 | 0.004745 | 0.3302 | 0.0006674 | PASS |
| ssys.test_models3.v2005_bistable_gene | 4 | PASS | 1.673 | 0.00828 | 21.12 | 0.01031 | 0.2813 | 0.001245 | PASS |
| ssys.test_models3.z2022_pll_converter | 2 | PASS | 1.403 | 0.002869 | 19.51 | 0.007342 | 0.2473 | 0.0007327 | PASS |
| ssys.test_models4.bergman1989 | 3 | PASS | 1.417 | 0.002333 | 27.18 | 0.005254 | 0.2488 | 0.0005243 | PASS |
| ssys.test_models4.de_young1992 | 4 | PASS | 2.075 | 0.01099 | 22.53 | 0.0289 | 0.2961 | 0.0008434 | PASS |
| ssys.test_models4.dreisigmeyer2008 | 3 | PASS | 2.114 | 0.00717 | 18.11 | 0.01037 | 0.322 | 0.0005962 | PASS |
| ssys.test_models4.fink2000 | 3 | PASS | 1.766 | 0.01811 | 23.55 | 0.03644 | 0.3024 | 0.00112 | PASS |
| ssys.test_models4.gardner2000 | 2 | PASS | 1.508 | 0.005734 | 17.43 | 0.007862 | 0.2435 | 0.0008424 | PASS |
| ssys.test_models4.goldbeter1996 | 3 | PASS | 1.402 | 0.03697 | 23.07 | 0.07475 | 0.2613 | 0.002698 | PASS |
| ssys.test_models4.kholodenko2000 | 8 | PASS | 2.313 | 0.01868 | 23.41 | 0.0342 | 0.3853 | 0.0007347 | PASS |
| ssys.test_models4.krishna2006 | 3 | PASS | 1.293 | 0.01908 | 18.5 | 0.03499 | 0.2659 | 0.00307 | PASS |
| ssys.test_models4.lander2009 | 3 | PASS | 1.37 | 0.004137 | 23.43 | 0.01059 | 0.2747 | 0.0007066 | PASS |
| ssys.test_models4.lev_bar-or2000 | 5 | PASS | 1.821 | 0.04344 | 24.09 | 0.06157 | 0.2889 | 0.001701 | PASS |
| ssys.test_models4.lipniacki2006 | 2 | PASS | 1.333 | 0.002225 | 18.64 | 0.005999 | 0.3175 | 0.000634 | PASS |
| ssys.test_models4.mangan2003 | 2 | PASS | 2.31 | 0.01053 | 19.75 | 0.01251 | 0.2734 | 0.001039 | PASS |
| ssys.test_models4.mcmillen2002 | 4 | PASS | 1.311 | 0.01066 | 22.83 | 0.01877 | 0.2843 | 0.0008244 | PASS |
| ssys.test_models4.mueller2006 | 6 | PASS | 2.541 | 0.0107 | 23.26 | 0.01267 | 0.2478 | 0.0007999 | PASS |
| ssys.test_models4.ozbudak2004 | 2 | PASS | 1.454 | 0.003009 | 23.82 | 0.006758 | 0.2617 | 0.0008581 | PASS |
| ssys.test_models4.rosenfeld2002 | 2 | PASS | 1.527 | 0.003143 | 19.04 | 0.007464 | 0.317 | 0.0007137 | PASS |
| ssys.test_models4.samoilov2005 | 6 | PASS | 1.421 | 0.003869 | 20.69 | 0.00592 | 0.2516 | 0.0007631 | PASS |
| ssys.test_models4.selkov1968 | 2 | PASS | 1.396 | 0.003116 | 17.82 | 0.006941 | 0.3224 | 0.0008424 | PASS |
| ssys.test_models4.weber2018 | 4 | PASS | 2.06 | 0.03114 | 22.22 | 0.05889 | 0.2963 | 0.002843 | PASS |
| ssys.test_models4.xiong2018 | 3 | PASS | 1.342 | 0.005022 | 18.65 | 0.0103 | 0.2476 | 0.0009827 | PASS |

