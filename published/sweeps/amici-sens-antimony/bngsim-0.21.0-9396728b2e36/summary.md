## amici-sens-antimony: BNGsim vs AMICI: full forward sensitivities on the Antimony models of lanl/ssys

117 of 117 models have a correctness result: PASS 116, REFERENCE_FAILED 1.
Timed where both agreed: 76 models.
- other/bngsim warm solve, geometric mean 1.9 (95% CI 1.78-2.03; 76 models)
- other/bngsim pre-simulation, geometric mean 13 (95% CI 12.6-13.5; 76 models)
- other_ode/bngsim_ode warm solve, geometric mean 2.19 (95% CI 2.1-2.28; 76 models)

| model | species | finding | bngsim pre-sim s | bngsim solve s | other pre-sim s | other solve s | bngsim_ode pre-sim s | bngsim_ode solve s | timing |
|---|---:|---|---:|---:|---:|---:|---:|---:|---|
| ssys.test_models1.m01_exp_decay | 1 | PASS | 2.34 | 0.003232 | 24.12 | 0.006481 | 0.2965 | 0.001457 | PASS |
| ssys.test_models1.m02_logistic | 1 | PASS | 1.22 | 0.00422 | 18.24 | 0.008131 | 0.2154 | 0.001445 | PASS |
| ssys.test_models1.m03_lotka_volterra | 2 | PASS | 1.359 | 0.005225 | 19.58 | 0.0115 | 0.3139 | 0.0009792 | PASS |
| ssys.test_models1.m04_mass_action_branch | 4 | PASS | 3.358 | 0.004595 | 26.81 | 0.01176 | 0.3326 | 0.00131 | PASS |
| ssys.test_models1.m05_three_term_sum | 1 | PASS | 1.471 | 0.004199 | 18.46 | 0.006475 | 0.3276 | 0.001437 | PASS |
| ssys.test_models1.m06_feedback | 2 | PASS | 1.392 | 0.002092 | 19.57 | 0.004814 | 0.2307 | 0.0006149 | PASS |
| ssys.test_models1.m07_sir | 3 | PASS | 1.418 | 0.003263 | 20.55 | 0.008981 | 0.2394 | 0.001042 | PASS |
| ssys.test_models1.m08_bertalanffy | 1 | PASS | 1.79 | 0.001708 | 21.6 | 0.003724 | 0.261 | 0.0006082 | PASS |
| ssys.test_models1.m09_a_plus_b_to_c | 3 | PASS | 1.398 | 0.001763 | 20.76 | 0.004449 | 0.29 | 0.0008013 | PASS |
| ssys.test_models1.m10_van_der_pol | 2 | PASS | 1.41 | 0.005108 | 20.06 | 0.01244 | 0.3239 | 0.001846 | PASS |
| ssys.test_models1.m11_monod_chemostat | 2 | PASS | 1.32 | 0.002255 | 18.38 | 0.004464 | 0.2318 | 0.0007433 | PASS |
| ssys.test_models1.m12_toy_mass_action | 2 | PASS | 1.323 | 0.002576 | 18.04 | 0.005712 | 0.2383 | 0.0006789 | PASS |
| ssys.test_models1.m13_composite_func_decomp | 1 | PASS | 1.187 | 0.002678 | 17.32 | 0.005792 | 0.2916 | 0.0009664 | PASS |
| ssys.test_models1.m14_michaelis_menten_prod_deg | 1 | PASS | 1.32 | 0.005195 | 19.28 | 0.01095 | 0.2958 | 0.001475 | PASS |
| ssys.test_models1.m15_tryptophan_operon | 3 | PASS | 1.44 | 0.003396 | 18.59 | 0.007286 | 0.2762 | 0.0006789 | PASS |
| ssys.test_models1.m16_normal_dens | 2 | PASS |  |  |  |  | 1.399 | 0.001586 | PASS |
| ssys.test_models1.m17_central_t | 2 | PASS | 1.355 | 0.001883 | 17.62 | 0.003654 | 0.3089 | 0.0007681 | PASS |
| ssys.test_models1.m18_goodwin | 3 | PASS | 1.448 | 0.007929 | 18.36 | 0.01308 | 0.2395 | 0.0008998 | PASS |
| ssys.test_models1.m19_rm_predator_prey | 2 | PASS | 1.497 | 0.004299 | 19.34 | 0.009758 | 0.2206 | 0.0008007 | PASS |
| ssys.test_models1.m20_briggs_haldane | 3 | PASS | 1.392 | 0.004186 | 19.24 | 0.008077 | 0.259 | 0.001115 | PASS |
| ssys.test_models1.m21_haldane_chemostat | 2 | PASS | 3.745 | 0.006831 | 29.45 | 0.01664 | 0.3651 | 0.001173 | PASS |
| ssys.test_models1.m22_brusselator | 2 | PASS | 1.287 | 0.004601 | 17.78 | 0.01003 | 0.2207 | 0.001235 | PASS |
| ssys.test_models1.m23_mwc | 11 | PASS | 2.791 | 0.006696 | 28.56 | 0.02123 | 0.2991 | 0.001387 | PASS |
| ssys.test_models1.m24_scalarexplog | 1 | PASS | 1.385 | 0.002445 | 19.55 | 0.004023 | 0.2102 | 0.000952 | PASS |
| ssys.test_models1.m25_cstr | 2 | PASS | 1.298 | 0.004069 | 18.28 | 0.008772 | 0.2544 | 0.0006896 | PASS |
| ssys.test_models1.m26_cos_growth | 2 | PASS |  |  |  |  | 1.548 | 0.001851 | PASS |
| ssys.test_models1.m27_spiral | 2 | PASS |  |  |  |  | 0.2688 | 0.001372 | PASS |
| ssys.test_models1.m28_torus | 3 | PASS |  |  |  |  | 0.3499 | 0.003574 | PASS |
| ssys.test_models1.m29_time_varying_beta | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| ssys.test_models2.s1987_4c_exp_composition | 1 | PASS | 1.494 | 0.001046 | 17.57 | 0.002259 | 0.3052 | 0.0004957 | PASS |
| ssys.test_models2.s1987_4d_sum_reduction | 1 | PASS |  |  |  |  | 0.2616 | 0.001603 | PASS |
| ssys.test_models2.s1987_5_cstr | 2 | PASS | 1.353 | 0.003932 | 19.27 | 0.006876 | 0.2517 | 0.0008145 | PASS |
| ssys.test_models2.s1987_a1_exponential | 1 | PASS |  |  |  |  | 0.2654 | 0.001607 | PASS |
| ssys.test_models2.s1987_a2_riccati | 1 | PASS |  |  |  |  | 0.2795 | 0.001678 | PASS |
| ssys.test_models2.s1987_a3_cos_growth | 1 | PASS |  |  |  |  | 1.265 | 0.001603 | PASS |
| ssys.test_models2.s1987_a4_logistic | 1 | PASS |  |  |  |  | 0.2979 | 0.001217 | PASS |
| ssys.test_models2.s1987_a5_spiral | 1 | PASS |  |  |  |  | 0.2833 | 0.001374 | PASS |
| ssys.test_models2.s1987_b1_lotka_volterra | 2 | PASS |  |  |  |  | 0.2631 | 0.003553 | PASS |
| ssys.test_models2.s1987_b2_linear_chain | 3 | PASS |  |  |  |  | 0.2838 | 0.001453 | PASS |
| ssys.test_models2.s1987_b3_nonlinear_chain | 3 | PASS |  |  |  |  | 0.3062 | 0.001831 | PASS |
| ssys.test_models2.s1987_b4_torus | 3 | PASS |  |  |  |  | 0.2769 | 0.0006113 | PASS |
| ssys.test_models2.s1987_b5_rigid_body | 3 | PASS |  |  |  |  | 0.2734 | 0.002688 | PASS |
| ssys.test_models2.s1987_b_binary | 3 | PASS |  |  |  |  | 0.3129 | 0.001296 | PASS |
| ssys.test_models2.s1987_c1_decay_chain | 10 | PASS |  |  |  |  | 1.471 | 0.002368 | PASS |
| ssys.test_models2.s1987_c2_decay_chain2 | 10 | PASS |  |  |  |  | 1.251 | 0.001841 | PASS |
| ssys.test_models2.s1987_c3_parabolic_pde | 10 | PASS |  |  |  |  | 0.2785 | 0.001951 | PASS |
| ssys.test_models2.s1987_c_implicit_de | 2 | PASS | 1.125 | 0.002272 | 16.89 | 0.005637 | 0.2879 | 0.001054 | PASS |
| ssys.test_models2.s1987_d1_orbit_e0.1 | 4 | PASS | 1.397 | 0.004736 | 16.96 | 0.008299 | 0.3171 | 0.00129 | PASS |
| ssys.test_models2.s1987_d2_orbit_e0.3 | 4 | PASS | 1.368 | 0.006179 | 17.22 | 0.008693 | 0.2976 | 0.001635 | PASS |
| ssys.test_models2.s1987_d3_orbit_e0.5 | 4 | PASS | 1.483 | 0.006366 | 16.93 | 0.009816 | 0.287 | 0.001757 | PASS |
| ssys.test_models2.s1987_d4_orbit_e0.7 | 4 | PASS | 1.341 | 0.004272 | 17.76 | 0.006253 | 0.2888 | 0.00131 | PASS |
| ssys.test_models2.s1987_d5_orbit_e0.9 | 4 | PASS | 1.324 | 0.005387 | 17.79 | 0.007862 | 0.2761 | 0.001647 | PASS |
| ssys.test_models2.s1987_e1_bessel | 2 | PASS |  |  |  |  | 0.2999 | 0.002147 | PASS |
| ssys.test_models2.s1987_e2_van_der_pol | 2 | PASS |  |  |  |  | 0.2735 | 0.001665 | PASS |
| ssys.test_models2.s1987_e3_duffing | 2 | PASS |  |  |  |  | 1.338 | 0.002926 | PASS |
| ssys.test_models2.s1987_e4_falling_body | 2 | PASS |  |  |  |  | 0.2719 | 0.001263 | PASS |
| ssys.test_models2.s1987_e5_implicit | 2 | PASS |  |  |  |  | 0.2877 | 0.001053 | PASS |
| ssys.test_models3.a2013_power_system_2machine | 4 | PASS |  |  |  |  | 1.783 | 0.002988 | PASS |
| ssys.test_models3.a2013_power_system_3machine | 4 | PASS |  |  |  |  | 1.427 | 0.003662 | PASS |
| ssys.test_models3.a2017_gompertz_recasting | 1 | PASS |  |  |  |  | 1.432 | 0.001508 | PASS |
| ssys.test_models3.dn2015_planetary_motion | 2 | PASS |  |  |  |  | 0.2605 | 0.0005668 | PASS |
| ssys.test_models3.dn2015b_michaelis_menten | 1 | PASS |  |  |  |  | 0.2558 | 0.001693 | PASS |
| ssys.test_models3.dn2015b_sinx_recasting | 1 | PASS |  |  |  |  | 1.286 | 0.0005956 | PASS |
| ssys.test_models3.hbf1998_brusselator | 2 | PASS | 1.267 | 0.009102 | 19.08 | 0.01917 | 0.3185 | 0.002488 | PASS |
| ssys.test_models3.hbf1998_morse_oscillator | 2 | PASS |  |  |  |  | 0.2931 | 0.003163 | PASS |
| ssys.test_models3.hbf1998_semiconductor_exciton | 2 | PASS | 1.457 | 0.00355 | 18.28 | 0.006459 | 0.2419 | 0.0006985 | PASS |
| ssys.test_models3.hbf1998_three_wave | 3 | PASS |  |  |  |  | 1.49 | 0.001415 | PASS |
| ssys.test_models3.i1988_metabolic_pathway | 9 | PASS | 1.818 | 0.02539 | 21.13 | 0.05098 | 0.3887 | 0.001063 | PASS |
| ssys.test_models3.kpw2024_exponential_lifting | 1 | PASS |  |  |  |  | 0.276 | 0.0008916 | PASS |
| ssys.test_models3.ms2007_fermentation_yeast | 5 | PASS | 2.293 | 0.05727 | 19.69 | 0.02036 | 0.3512 | 0.001895 | PASS |
| ssys.test_models3.ms2007_mm_to_gma | 1 | PASS | 1.389 | 0.001884 | 20.42 | 0.004209 | 0.2419 | 0.000617 | PASS |
| ssys.test_models3.ms2007_tryptophan_operon | 3 | PASS | 1.748 | 0.003018 | 20.98 | 0.007048 | 0.3166 | 0.0007131 | PASS |
| ssys.test_models3.p2011_branched_sc | 4 | PASS | 1.541 | 0.004125 | 19.82 | 0.004495 | 0.3308 | 0.0005803 | PASS |
| ssys.test_models3.p2011_linear_pathway_mm | 2 | PASS |  |  |  |  | 0.2945 | 0.0006858 | PASS |
| ssys.test_models3.pp2005_cstr_arrhenius | 2 | PASS | 1.594 | 0.005746 | 23.24 | 0.01023 | 0.2857 | 0.0008928 | PASS |
| ssys.test_models3.pp2005_exponential_exact | 1 | PASS |  |  |  |  | 0.2567 | 0.001441 | PASS |
| ssys.test_models3.rv1990_central_chisquared | 3 | PASS | 1.225 | 0.00358 | 17.71 | 0.006246 | 0.3065 | 0.001448 | PASS |
| ssys.test_models3.rv1990_central_f | 3 | PASS | 1.278 | 0.002164 | 17.56 | 0.004112 | 0.2189 | 0.0007496 | PASS |
| ssys.test_models3.rv1990_central_t_density | 3 | PASS | 1.314 | 0.001669 | 17.68 | 0.002959 | 0.2515 | 0.0006882 | PASS |
| ssys.test_models3.s1988_monod_chemostat | 2 | PASS | 1.303 | 0.00282 | 17.66 | 0.006078 | 0.2252 | 0.0006943 | PASS |
| ssys.test_models3.s1993_mixed_terms | 2 | PASS |  |  |  |  | 0.3918 | 0.001626 | PASS |
| ssys.test_models3.s1993_sum_radical | 1 | PASS |  |  |  |  | 0.3358 | 0.001352 | PASS |
| ssys.test_models3.v1988a_endemic_infection | 3 | PASS | 1.285 | 0.002303 | 17.75 | 0.004555 | 0.2416 | 0.0005662 | PASS |
| ssys.test_models3.v1988a_sin_exp_system | 2 | PASS |  |  |  |  | 1.383 | 0.000595 | PASS |
| ssys.test_models3.v1988a_weibull_growth | 1 | PASS | 1.333 | 0.003294 | 19.89 | 0.005951 | 0.2695 | 0.0006705 | PASS |
| ssys.test_models3.v1988b_exponential_ode | 1 | PASS |  |  |  |  | 0.2613 | 0.001698 | PASS |
| ssys.test_models3.v1988b_gma_to_ssystem | 3 | PASS | 1.428 | 0.004278 | 25.36 | 0.008667 | 0.2775 | 0.001427 | PASS |
| ssys.test_models3.v1990_cooke_endemic | 3 | PASS | 1.383 | 0.006399 | 19.65 | 0.01032 | 0.2468 | 0.001439 | PASS |
| ssys.test_models3.v1990_endemic_exp_infection | 2 | PASS | 1.557 | 0.007423 | 17.95 | 0.011 | 0.2623 | 0.0007567 | PASS |
| ssys.test_models3.v1990_kemper_endemic | 3 | PASS | 1.45 | 0.002078 | 21.39 | 0.005901 | 0.2827 | 0.0005625 | PASS |
| ssys.test_models3.v1992_blasius_equation | 3 | PASS | 1.146 | 0.001989 | 18.07 | 0.003938 | 0.2245 | 0.0008065 | PASS |
| ssys.test_models3.v1992_log_ode | 3 | PASS |  |  |  |  | 1.346 | 0.002002 | PASS |
| ssys.test_models3.v1993_blue_sky | 2 | PASS | 1.363 | 0.003807 | 17.56 | 0.007935 | 0.3158 | 0.001405 | PASS |
| ssys.test_models3.v1993_forced_oscillator | 2 | PASS | 1.089 | 0.002708 | 17.6 | 0.006455 | 0.2432 | 0.001038 | PASS |
| ssys.test_models3.v1993_rossler_band | 3 | PASS | 1.29 | 0.002389 | 17.56 | 0.004805 | 0.2154 | 0.0007401 | PASS |
| ssys.test_models3.v2005_bistable_gene | 4 | PASS | 1.836 | 0.005362 | 22.7 | 0.006261 | 0.3543 | 0.0008953 | PASS |
| ssys.test_models3.z2022_pll_converter | 2 | PASS | 1.086 | 0.002962 | 17.61 | 0.007623 | 0.2353 | 0.000806 | PASS |
| ssys.test_models4.bergman1989 | 3 | PASS | 1.525 | 0.002447 | 28.77 | 0.005325 | 0.3337 | 0.000637 | PASS |
| ssys.test_models4.de_young1992 | 4 | PASS | 2.02 | 0.01125 | 21.85 | 0.02878 | 0.3472 | 0.0009151 | PASS |
| ssys.test_models4.dreisigmeyer2008 | 3 | PASS | 1.979 | 0.007483 | 20.07 | 0.01028 | 0.3018 | 0.0006885 | PASS |
| ssys.test_models4.fink2000 | 3 | PASS | 1.981 | 0.01845 | 24.77 | 0.03677 | 0.4487 | 0.001184 | PASS |
| ssys.test_models4.gardner2000 | 2 | PASS | 1.607 | 0.005662 | 17.69 | 0.0082 | 0.2415 | 0.0008854 | PASS |
| ssys.test_models4.goldbeter1996 | 3 | PASS | 1.48 | 0.03601 | 23.39 | 0.07361 | 0.286 | 0.002769 | PASS |
| ssys.test_models4.kholodenko2000 | 8 | PASS | 2.387 | 0.01859 | 23.89 | 0.03415 | 0.3933 | 0.00081 | PASS |
| ssys.test_models4.krishna2006 | 3 | PASS | 1.358 | 0.019 | 17.37 | 0.03194 | 0.2392 | 0.003046 | PASS |
| ssys.test_models4.lander2009 | 3 | PASS | 1.593 | 0.004118 | 23.22 | 0.01047 | 0.3323 | 0.0007556 | PASS |
| ssys.test_models4.lev_bar-or2000 | 5 | PASS | 1.848 | 0.04426 | 24.76 | 0.06161 | 0.3081 | 0.001744 | PASS |
| ssys.test_models4.lipniacki2006 | 2 | PASS | 1.328 | 0.006032 | 17.32 | 0.01578 | 0.2191 | 0.001641 | PASS |
| ssys.test_models4.mangan2003 | 2 | PASS | 2.13 | 0.006588 | 17.97 | 0.007795 | 0.2556 | 0.0007453 | PASS |
| ssys.test_models4.mcmillen2002 | 4 | PASS | 1.627 | 0.009596 | 22.87 | 0.016 | 0.3081 | 0.0007893 | PASS |
| ssys.test_models4.mueller2006 | 6 | PASS | 2.717 | 0.01042 | 24.77 | 0.01253 | 0.2701 | 0.0008594 | PASS |
| ssys.test_models4.ozbudak2004 | 2 | PASS | 1.429 | 0.002099 | 24.31 | 0.004674 | 0.3641 | 0.0006573 | PASS |
| ssys.test_models4.rosenfeld2002 | 2 | PASS | 1.287 | 0.003208 | 17.24 | 0.007342 | 0.2154 | 0.0007653 | PASS |
| ssys.test_models4.samoilov2005 | 6 | PASS | 1.424 | 0.003837 | 19.5 | 0.005984 | 0.2478 | 0.0007905 | PASS |
| ssys.test_models4.selkov1968 | 2 | PASS | 1.313 | 0.003427 | 17.84 | 0.007066 | 0.3113 | 0.0009208 | PASS |
| ssys.test_models4.weber2018 | 4 | PASS | 1.987 | 0.03243 | 23.1 | 0.05791 | 0.3837 | 0.002981 | PASS |
| ssys.test_models4.xiong2018 | 3 | PASS | 1.351 | 0.003235 | 18.25 | 0.006517 | 0.2543 | 0.0007608 | PASS |

