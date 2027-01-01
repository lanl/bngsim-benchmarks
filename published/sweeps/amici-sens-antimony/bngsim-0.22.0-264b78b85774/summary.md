## amici-sens-antimony: BNGsim vs AMICI: full forward sensitivities on the Antimony models of lanl/ssys

117 of 117 models have a correctness result: PASS 116, REFERENCE_FAILED 1.
Timed where both agreed: 76 models.
- other/bngsim warm solve, geometric mean 1.84 (95% CI 1.72-1.96; 76 models)
- other/bngsim pre-simulation, geometric mean 12.6 (95% CI 12.2-13.1; 76 models)
- other_ode/bngsim_ode warm solve, geometric mean 1.77 (95% CI 1.71-1.84; 76 models)

| model | species | finding | bngsim pre-sim s | bngsim solve s | other pre-sim s | other solve s | bngsim_ode pre-sim s | bngsim_ode solve s | timing |
|---|---:|---|---:|---:|---:|---:|---:|---:|---|
| ssys.test_models1.m01_exp_decay | 1 | PASS | 1.552 | 0.002999 | 20.18 | 0.005127 | 0.3061 | 0.001551 | PASS |
| ssys.test_models1.m02_logistic | 1 | PASS | 1.34 | 0.001827 | 18.67 | 0.003195 | 0.2227 | 0.0007959 | PASS |
| ssys.test_models1.m03_lotka_volterra | 2 | PASS | 1.725 | 0.0056 | 19.74 | 0.01123 | 0.3271 | 0.001141 | PASS |
| ssys.test_models1.m04_mass_action_branch | 4 | PASS | 1.443 | 0.003638 | 20.47 | 0.008805 | 0.2553 | 0.001255 | PASS |
| ssys.test_models1.m05_three_term_sum | 1 | PASS | 1.747 | 0.005208 | 19.25 | 0.007899 | 0.2905 | 0.001921 | PASS |
| ssys.test_models1.m06_feedback | 2 | PASS | 1.457 | 0.003912 | 19.88 | 0.007986 | 0.2526 | 0.001274 | PASS |
| ssys.test_models1.m07_sir | 3 | PASS | 1.652 | 0.003406 | 21.65 | 0.008911 | 0.258 | 0.001217 | PASS |
| ssys.test_models1.m08_bertalanffy | 1 | PASS | 1.529 | 0.002049 | 20.46 | 0.006219 | 0.2548 | 0.001681 | PASS |
| ssys.test_models1.m09_a_plus_b_to_c | 3 | PASS | 1.386 | 0.001296 | 21.17 | 0.002662 | 0.3172 | 0.000713 | PASS |
| ssys.test_models1.m10_van_der_pol | 2 | PASS | 1.696 | 0.007878 | 21.95 | 0.01871 | 0.3403 | 0.002941 | PASS |
| ssys.test_models1.m11_monod_chemostat | 2 | PASS | 1.438 | 0.002732 | 18.9 | 0.0051 | 0.2681 | 0.001046 | PASS |
| ssys.test_models1.m12_toy_mass_action | 2 | PASS | 1.78 | 0.003932 | 19.46 | 0.008796 | 0.2724 | 0.001251 | PASS |
| ssys.test_models1.m13_composite_func_decomp | 1 | PASS | 1.26 | 0.003687 | 19.06 | 0.006596 | 0.3246 | 0.001836 | PASS |
| ssys.test_models1.m14_michaelis_menten_prod_deg | 1 | PASS | 1.684 | 0.004214 | 19.52 | 0.008532 | 0.3286 | 0.00154 | PASS |
| ssys.test_models1.m15_tryptophan_operon | 3 | PASS | 1.688 | 0.003547 | 19.84 | 0.007721 | 0.3131 | 0.0008579 | PASS |
| ssys.test_models1.m16_normal_dens | 2 | PASS |  |  |  |  | 0.2534 | 0.002035 | PASS |
| ssys.test_models1.m17_central_t | 2 | PASS | 1.685 | 0.005184 | 19.25 | 0.008968 | 0.3489 | 0.002334 | PASS |
| ssys.test_models1.m18_goodwin | 3 | PASS | 1.643 | 0.008237 | 19.58 | 0.01287 | 0.2727 | 0.001081 | PASS |
| ssys.test_models1.m19_rm_predator_prey | 2 | PASS | 1.739 | 0.004441 | 19.51 | 0.009444 | 0.2808 | 0.0009779 | PASS |
| ssys.test_models1.m20_briggs_haldane | 3 | PASS | 1.428 | 0.002643 | 19.16 | 0.004577 | 0.2719 | 0.0008592 | PASS |
| ssys.test_models1.m21_haldane_chemostat | 2 | PASS | 1.302 | 0.004368 | 23.53 | 0.01034 | 0.2562 | 0.0009348 | PASS |
| ssys.test_models1.m22_brusselator | 2 | PASS | 1.605 | 0.004834 | 19.31 | 0.009567 | 0.3359 | 0.001395 | PASS |
| ssys.test_models1.m23_mwc | 11 | PASS | 2.38 | 0.004549 | 21.27 | 0.01249 | 0.257 | 0.001115 | PASS |
| ssys.test_models1.m24_scalarexplog | 1 | PASS | 1.541 | 0.001481 | 19.19 | 0.002334 | 0.3271 | 0.0007261 | PASS |
| ssys.test_models1.m25_cstr | 2 | PASS | 1.802 | 0.00418 | 20.07 | 0.008412 | 0.2975 | 0.0008248 | PASS |
| ssys.test_models1.m26_cos_growth | 2 | PASS |  |  |  |  | 1.297 | 0.001149 | PASS |
| ssys.test_models1.m27_spiral | 2 | PASS |  |  |  |  | 0.2509 | 0.001805 | PASS |
| ssys.test_models1.m28_torus | 3 | PASS |  |  |  |  | 0.3659 | 0.002414 | PASS |
| ssys.test_models1.m29_time_varying_beta | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| ssys.test_models2.s1987_4c_exp_composition | 1 | PASS | 1.782 | 0.003022 | 19.06 | 0.005514 | 0.327 | 0.001589 | PASS |
| ssys.test_models2.s1987_4d_sum_reduction | 1 | PASS |  |  |  |  | 0.2272 | 0.001939 | PASS |
| ssys.test_models2.s1987_5_cstr | 2 | PASS | 1.763 | 0.006138 | 19.65 | 0.01055 | 0.2909 | 0.001433 | PASS |
| ssys.test_models2.s1987_a1_exponential | 1 | PASS |  |  |  |  | 0.2646 | 0.001921 | PASS |
| ssys.test_models2.s1987_a2_riccati | 1 | PASS |  |  |  |  | 0.2463 | 0.001948 | PASS |
| ssys.test_models2.s1987_a3_cos_growth | 1 | PASS |  |  |  |  | 1.035 | 0.002706 | PASS |
| ssys.test_models2.s1987_a4_logistic | 1 | PASS |  |  |  |  | 0.2734 | 0.001578 | PASS |
| ssys.test_models2.s1987_a5_spiral | 1 | PASS |  |  |  |  | 0.3453 | 0.001722 | PASS |
| ssys.test_models2.s1987_b1_lotka_volterra | 2 | PASS |  |  |  |  | 0.2566 | 0.003922 | PASS |
| ssys.test_models2.s1987_b2_linear_chain | 3 | PASS |  |  |  |  | 0.2577 | 0.0007293 | PASS |
| ssys.test_models2.s1987_b3_nonlinear_chain | 3 | PASS |  |  |  |  | 0.2749 | 0.002226 | PASS |
| ssys.test_models2.s1987_b4_torus | 3 | PASS |  |  |  |  | 0.2966 | 0.001811 | PASS |
| ssys.test_models2.s1987_b5_rigid_body | 3 | PASS |  |  |  |  | 0.2541 | 0.003054 | PASS |
| ssys.test_models2.s1987_b_binary | 3 | PASS |  |  |  |  | 0.5856 | 0.001392 | PASS |
| ssys.test_models2.s1987_c1_decay_chain | 10 | PASS |  |  |  |  | 0.2694 | 0.001059 | PASS |
| ssys.test_models2.s1987_c2_decay_chain2 | 10 | PASS |  |  |  |  | 0.3031 | 0.0008964 | PASS |
| ssys.test_models2.s1987_c3_parabolic_pde | 10 | PASS |  |  |  |  | 0.3344 | 0.0009106 | PASS |
| ssys.test_models2.s1987_c_implicit_de | 2 | PASS | 1.286 | 0.00264 | 18.43 | 0.005542 | 0.3095 | 0.001499 | PASS |
| ssys.test_models2.s1987_d1_orbit_e0.1 | 4 | PASS | 1.77 | 0.004905 | 17.63 | 0.00871 | 0.3205 | 0.001441 | PASS |
| ssys.test_models2.s1987_d2_orbit_e0.3 | 4 | PASS | 1.845 | 0.005593 | 18.29 | 0.008911 | 0.4694 | 0.001707 | PASS |
| ssys.test_models2.s1987_d3_orbit_e0.5 | 4 | PASS | 1.501 | 0.00632 | 20.02 | 0.009456 | 0.3563 | 0.001896 | PASS |
| ssys.test_models2.s1987_d4_orbit_e0.7 | 4 | PASS | 1.583 | 0.004291 | 18.78 | 0.006007 | 0.3423 | 0.001483 | PASS |
| ssys.test_models2.s1987_d5_orbit_e0.9 | 4 | PASS | 1.487 | 0.008379 | 18.3 | 0.01232 | 0.2831 | 0.002661 | PASS |
| ssys.test_models2.s1987_e1_bessel | 2 | PASS |  |  |  |  | 0.2551 | 0.002499 | PASS |
| ssys.test_models2.s1987_e2_van_der_pol | 2 | PASS |  |  |  |  | 0.2421 | 0.001743 | PASS |
| ssys.test_models2.s1987_e3_duffing | 2 | PASS |  |  |  |  | 1.27 | 0.003507 | PASS |
| ssys.test_models2.s1987_e4_falling_body | 2 | PASS |  |  |  |  | 0.2893 | 0.001632 | PASS |
| ssys.test_models2.s1987_e5_implicit | 2 | PASS |  |  |  |  | 0.2612 | 0.0006339 | PASS |
| ssys.test_models3.a2013_power_system_2machine | 4 | PASS |  |  |  |  | 1.309 | 0.003371 | PASS |
| ssys.test_models3.a2013_power_system_3machine | 4 | PASS |  |  |  |  | 1.334 | 0.004218 | PASS |
| ssys.test_models3.a2017_gompertz_recasting | 1 | PASS |  |  |  |  | 1.282 | 0.001271 | PASS |
| ssys.test_models3.dn2015_planetary_motion | 2 | PASS |  |  |  |  | 0.2533 | 0.001752 | PASS |
| ssys.test_models3.dn2015b_michaelis_menten | 1 | PASS |  |  |  |  | 0.2611 | 0.002042 | PASS |
| ssys.test_models3.dn2015b_sinx_recasting | 1 | PASS |  |  |  |  | 1.19 | 0.001789 | PASS |
| ssys.test_models3.hbf1998_brusselator | 2 | PASS | 1.498 | 0.005083 | 19.73 | 0.01133 | 0.3388 | 0.001587 | PASS |
| ssys.test_models3.hbf1998_morse_oscillator | 2 | PASS |  |  |  |  | 0.27 | 0.003452 | PASS |
| ssys.test_models3.hbf1998_semiconductor_exciton | 2 | PASS | 1.601 | 0.005647 | 19.84 | 0.01042 | 0.2444 | 0.001253 | PASS |
| ssys.test_models3.hbf1998_three_wave | 3 | PASS |  |  |  |  | 0.4128 | 0.001829 | PASS |
| ssys.test_models3.i1988_metabolic_pathway | 9 | PASS | 1.911 | 0.02524 | 20.02 | 0.05063 | 0.3752 | 0.001187 | PASS |
| ssys.test_models3.kpw2024_exponential_lifting | 1 | PASS |  |  |  |  | 0.2832 | 0.001706 | PASS |
| ssys.test_models3.ms2007_fermentation_yeast | 5 | PASS | 2.439 | 0.05756 | 22.63 | 0.02072 | 0.3949 | 0.002034 | PASS |
| ssys.test_models3.ms2007_mm_to_gma | 1 | PASS | 1.368 | 0.00341 | 19.34 | 0.006469 | 0.2331 | 0.00122 | PASS |
| ssys.test_models3.ms2007_tryptophan_operon | 3 | PASS | 1.659 | 0.003046 | 21.57 | 0.006918 | 0.3195 | 0.0009121 | PASS |
| ssys.test_models3.p2011_branched_sc | 4 | PASS | 1.779 | 0.006603 | 20.9 | 0.00743 | 0.344 | 0.001065 | PASS |
| ssys.test_models3.p2011_linear_pathway_mm | 2 | PASS |  |  |  |  | 0.3501 | 0.001138 | PASS |
| ssys.test_models3.pp2005_cstr_arrhenius | 2 | PASS | 1.941 | 0.003568 | 24.22 | 0.006525 | 0.3811 | 0.000746 | PASS |
| ssys.test_models3.pp2005_exponential_exact | 1 | PASS |  |  |  |  | 0.2498 | 0.001826 | PASS |
| ssys.test_models3.rv1990_central_chisquared | 3 | PASS | 1.436 | 0.003995 | 19.36 | 0.006002 | 0.2523 | 0.001919 | PASS |
| ssys.test_models3.rv1990_central_f | 3 | PASS | 1.525 | 0.004281 | 19.77 | 0.007419 | 0.278 | 0.001701 | PASS |
| ssys.test_models3.rv1990_central_t_density | 3 | PASS | 1.386 | 0.001654 | 20.2 | 0.002478 | 0.3452 | 0.0008066 | PASS |
| ssys.test_models3.s1988_monod_chemostat | 2 | PASS | 1.408 | 0.004818 | 18.8 | 0.009658 | 0.282 | 0.001322 | PASS |
| ssys.test_models3.s1993_mixed_terms | 2 | PASS |  |  |  |  | 0.3536 | 0.001953 | PASS |
| ssys.test_models3.s1993_sum_radical | 1 | PASS |  |  |  |  | 0.2876 | 0.001745 | PASS |
| ssys.test_models3.v1988a_endemic_infection | 3 | PASS | 1.531 | 0.002459 | 19.2 | 0.004509 | 0.2756 | 0.0007347 | PASS |
| ssys.test_models3.v1988a_sin_exp_system | 2 | PASS |  |  |  |  | 1.319 | 0.00166 | PASS |
| ssys.test_models3.v1988a_weibull_growth | 1 | PASS | 1.613 | 0.003517 | 19.51 | 0.005692 | 0.2251 | 0.0008469 | PASS |
| ssys.test_models3.v1988b_exponential_ode | 1 | PASS |  |  |  |  | 0.2787 | 0.001954 | PASS |
| ssys.test_models3.v1988b_gma_to_ssystem | 3 | PASS | 1.274 | 0.001729 | 23.74 | 0.003365 | 0.2316 | 0.0007445 | PASS |
| ssys.test_models3.v1990_cooke_endemic | 3 | PASS | 1.482 | 0.002428 | 19.98 | 0.004016 | 0.2753 | 0.0007263 | PASS |
| ssys.test_models3.v1990_endemic_exp_infection | 2 | PASS | 1.453 | 0.007435 | 19.69 | 0.01055 | 0.2815 | 0.0008942 | PASS |
| ssys.test_models3.v1990_kemper_endemic | 3 | PASS | 1.307 | 0.002315 | 19.47 | 0.009459 | 0.293 | 0.001024 | PASS |
| ssys.test_models3.v1992_blasius_equation | 3 | PASS | 1.253 | 0.005123 | 19.43 | 0.009948 | 0.3115 | 0.00225 | PASS |
| ssys.test_models3.v1992_log_ode | 3 | PASS |  |  |  |  | 1.42 | 0.002381 | PASS |
| ssys.test_models3.v1993_blue_sky | 2 | PASS | 1.48 | 0.003817 | 19.28 | 0.007483 | 0.3424 | 0.001607 | PASS |
| ssys.test_models3.v1993_forced_oscillator | 2 | PASS | 1.524 | 0.002859 | 19.38 | 0.006664 | 0.3299 | 0.001199 | PASS |
| ssys.test_models3.v1993_rossler_band | 3 | PASS | 1.479 | 0.002524 | 18.89 | 0.004912 | 0.3308 | 0.0009283 | PASS |
| ssys.test_models3.v2005_bistable_gene | 4 | PASS | 1.892 | 0.005371 | 22.94 | 0.006271 | 0.3147 | 0.001066 | PASS |
| ssys.test_models3.z2022_pll_converter | 2 | PASS | 1.526 | 0.003295 | 20.81 | 0.007229 | 0.2707 | 0.0009704 | PASS |
| ssys.test_models4.bergman1989 | 3 | PASS | 1.303 | 0.004078 | 27.13 | 0.008181 | 0.2548 | 0.001182 | PASS |
| ssys.test_models4.de_young1992 | 4 | PASS | 2.001 | 0.01137 | 21.8 | 0.02918 | 0.3564 | 0.001058 | PASS |
| ssys.test_models4.dreisigmeyer2008 | 3 | PASS | 2.233 | 0.01127 | 20.06 | 0.01691 | 0.3524 | 0.00114 | PASS |
| ssys.test_models4.fink2000 | 3 | PASS | 1.955 | 0.01803 | 25.58 | 0.03679 | 0.335 | 0.001362 | PASS |
| ssys.test_models4.gardner2000 | 2 | PASS | 1.54 | 0.005793 | 19.14 | 0.007801 | 0.2485 | 0.001051 | PASS |
| ssys.test_models4.goldbeter1996 | 3 | PASS | 1.547 | 0.03534 | 23.26 | 0.07178 | 0.2794 | 0.002937 | PASS |
| ssys.test_models4.kholodenko2000 | 8 | PASS | 2.373 | 0.01875 | 23.24 | 0.0342 | 0.3988 | 0.000977 | PASS |
| ssys.test_models4.krishna2006 | 3 | PASS | 1.609 | 0.01908 | 19.44 | 0.03377 | 0.2785 | 0.00322 | PASS |
| ssys.test_models4.lander2009 | 3 | PASS | 1.464 | 0.004139 | 24.5 | 0.01088 | 0.2875 | 0.0009212 | PASS |
| ssys.test_models4.lev_bar-or2000 | 5 | PASS | 1.957 | 0.04326 | 24.27 | 0.06174 | 0.3435 | 0.001878 | PASS |
| ssys.test_models4.lipniacki2006 | 2 | PASS | 1.545 | 0.00247 | 19.27 | 0.00585 | 0.3313 | 0.0008605 | PASS |
| ssys.test_models4.mangan2003 | 2 | PASS | 2.248 | 0.006979 | 20.09 | 0.007906 | 0.2961 | 0.000921 | PASS |
| ssys.test_models4.mcmillen2002 | 4 | PASS | 1.434 | 0.008952 | 23.56 | 0.01595 | 0.3322 | 0.0009239 | PASS |
| ssys.test_models4.mueller2006 | 6 | PASS | 2.582 | 0.01049 | 22.86 | 0.01273 | 0.2674 | 0.001024 | PASS |
| ssys.test_models4.ozbudak2004 | 2 | PASS | 1.456 | 0.002248 | 24.43 | 0.004566 | 0.3197 | 0.0008625 | PASS |
| ssys.test_models4.rosenfeld2002 | 2 | PASS | 1.524 | 0.003364 | 20.11 | 0.007351 | 0.2637 | 0.0009288 | PASS |
| ssys.test_models4.samoilov2005 | 6 | PASS | 1.597 | 0.003984 | 20.88 | 0.006123 | 0.2887 | 0.0009725 | PASS |
| ssys.test_models4.selkov1968 | 2 | PASS | 1.422 | 0.005157 | 19.27 | 0.0111 | 0.3407 | 0.001537 | PASS |
| ssys.test_models4.weber2018 | 4 | PASS | 2.079 | 0.03056 | 23.08 | 0.05632 | 0.389 | 0.002727 | PASS |
| ssys.test_models4.xiong2018 | 3 | PASS | 1.563 | 0.005097 | 19.96 | 0.01041 | 0.2486 | 0.001315 | PASS |

