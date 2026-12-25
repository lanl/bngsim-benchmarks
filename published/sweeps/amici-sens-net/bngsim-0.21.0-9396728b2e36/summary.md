## amici-sens-net: BNGsim vs AMICI: full forward sensitivities on SBML exported from BNG .net

585 of 585 models have a correctness result: BAD_TEST 14, DIFF 2, PASS 470, REFERENCE_FAILED 79, TIMEOUT 1, UNSUPPORTED 19.
DIFF attributions by the sweep's checks: attributed: amici 1, attributed: bngsim 1.
Timed where both agreed: 466 models.
- other/bngsim warm solve, geometric mean 2.15 (95% CI 2.04-2.26; 466 models)
- other/bngsim pre-simulation, geometric mean 20.5 (95% CI 19-22.1; 461 models; 5 left out, whose compile came from a stored build, measured where it was built)
- other_ode/bngsim_ode warm solve, geometric mean 1.71 (95% CI 1.64-1.78; 466 models)

| model | species | finding | bngsim pre-sim s | bngsim solve s | other pre-sim s | other solve s | bngsim_ode pre-sim s | bngsim_ode solve s | timing |
|---|---:|---|---:|---:|---:|---:|---:|---:|---|
| bngl_models.my_models.nf.bug_states_break_rb_plotting | 6 | PASS | 1.487 | 0.005091 | 25.3 | 0.008152 | 0.3125 | 0.001035 | PASS |
| bngl_models.my_models.ode.4var_model | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -12) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.4var_model_with_fdc | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.a_plus_b_2 | 9 | PASS | 1.44 | 0.005107 | 29.23 | 0.01001 | 0.2913 | 0.001153 | PASS |
| bngl_models.my_models.ode.actcells_v11b | 11 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -3) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.after_bunching | 97 | PASS | 14.27 | 0.123 | 50.7 | 0.464 | 7.637 | 0.01528 | PASS |
| bngl_models.my_models.ode.after_decoupling | 6 | PASS | 1.608 | 0.002424 | 28.37 | 0.004895 | 0.2741 | 0.0005202 | PASS |
| bngl_models.my_models.ode.after_scaling_test | 21 | PASS | 2.112 | 0.01899 | 29.57 | 0.05937 | 0.5676 | 0.001837 | PASS |
| bngl_models.my_models.ode.air_travel_model | 6 | PASS | 0.4194 | 0.007503 | 24.45 | 0.01381 | 0.2894 | 0.001208 | PASS |
| bngl_models.my_models.ode.all_data_v3_scatter_search | 9 | PASS | 2.344 | 0.05719 | 44.06 | 0.1307 | 0.3665 | 0.004209 | PASS |
| bngl_models.my_models.ode.ampk_assembly_v1 | 47 | PASS | 3.248 | 0.027 | 31.01 | 0.06258 | 0.6239 | 0.002222 | PASS |
| bngl_models.my_models.ode.asymp | 3 | PASS | 1.613 | 0.01219 | 217.2 | 0.006123 | 0.233 | 0.004062 | PASS |
| bngl_models.my_models.ode.atg_activation_v1 | 9 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.atg_activation_v2 | 14 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.atg_model_v12 | 9 | UNSUPPORTED (amici, bngsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| bngl_models.my_models.ode.atg_model_v14 | 9 | UNSUPPORTED (amici, bngsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| bngl_models.my_models.ode.atg_model_v16 | 4 | UNSUPPORTED (amici, bngsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| bngl_models.my_models.ode.atg_model_v2 | 185 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.atg_model_v7 | 4 | PASS | 4.225 | 0.06034 | 423.3 | 0.02846 | 0.3113 | 0.003896 | PASS |
| bngl_models.my_models.ode.atg_update_mtorc1_assembly_more_complete_scheme | 10 | PASS | 1.924 | 0.008771 | 29.19 | 0.01824 | 0.3165 | 0.001109 | PASS |
| bngl_models.my_models.ode.atg_update_mtorc1_assembly_v1 | 14 | PASS | 1.987 | 0.01137 | 30.58 | 0.04924 | 0.4268 | 0.001976 | PASS |
| bngl_models.my_models.ode.avdyn | 4 | PASS | 1.425 | 0.006287 | 34.65 | 0.01234 | 0.2743 | 0.0011 | PASS |
| bngl_models.my_models.ode.avdyn2_ok | 5 | PASS | 1.665 | 0.009852 | 32.57 | 0.01864 | 0.2852 | 0.000824 | PASS |
| bngl_models.my_models.ode.avdyn4 | 3 | PASS | 1.691 | 0.01242 | 29.76 | 0.02337 | 0.3209 | 0.001007 | PASS |
| bngl_models.my_models.ode.avdyn6 | 3 | PASS | 1.562 | 0.007291 | 30.09 | 0.0123 | 0.2448 | 0.00119 | PASS |
| bngl_models.my_models.ode.basal_egfr_signaling_hela_s3 | 355 | PASS | 55.99 | 1.751 | 644.7 | 5.599 | 19.13 | 0.183 | PASS |
| bngl_models.my_models.ode.basal_receptor_signaling | 355 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.before_bunching | 593 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.before_decoupling | 8 | PASS | 0.509 | 0.00377 | 28.07 | 0.006565 | 0.3363 | 0.0007131 | PASS |
| bngl_models.my_models.ode.before_scaling | 31 | PASS | 2.418 | 0.03047 | 28.9 | 0.1135 | 0.4081 | 0.002682 | PASS |
| bngl_models.my_models.ode.bergpurcell_v2 | 3 | PASS | 1.884 | 0.00254 | 29.03 | 0.006207 | 0.2994 | 0.0004771 | PASS |
| bngl_models.my_models.ode.bergpurcell_v3 | 4 | PASS | 2.117 | 0.003182 | 28.54 | 0.005665 | 0.358 | 0.0004935 | PASS |
| bngl_models.my_models.ode.bergpurcell_v4 | 4 | PASS | 2.048 | 0.003589 | 29.11 | 0.007033 | 0.3567 | 0.0005396 | PASS |
| bngl_models.my_models.ode.bertalanffy | 2 | PASS | 1.869 | 0.004082 | 28.93 | 0.006451 | 0.3362 | 0.001186 | PASS |
| bngl_models.my_models.ode.binding_dnp_bsa | 17 | PASS | 1.013 | 0.008871 | 30.61 | 0.02515 | 0.5845 | 0.002515 | PASS |
| bngl_models.my_models.ode.bngl_book_testing | 3 | PASS | 0.3681 | 0.005188 | 26.08 | 0.01062 | 0.2741 | 0.002508 | PASS |
| bngl_models.my_models.ode.bogdan_1 | 1 | PASS | 0.8011 | 0.002161 | 28.7 | 0.003952 | 0.2876 | 0.0004094 | PASS |
| bngl_models.my_models.ode.boris_model2_check_v1 | 1 | PASS | 2.378 | 0.001663 | 28.34 | 0.009172 | 0.3639 | 0.0004404 | PASS |
| bngl_models.my_models.ode.boris_model3_check_v1 | 2 | PASS |  |  |  |  | 0.3587 | 0.0008087 | PASS |
| bngl_models.my_models.ode.bp | 8 | PASS | 2.234 | 0.005623 | 25.07 | 0.01039 | 0.1741 | 0.0006956 | PASS |
| bngl_models.my_models.ode.bp_dct | 6 | PASS | 1.918 | 0.004783 | 28.71 | 0.009658 | 0.2883 | 0.0007885 | PASS |
| bngl_models.my_models.ode.bp_theory_dct | 10 | PASS | 2.361 | 0.007518 | 31.12 | 0.01834 | 0.3293 | 0.0008342 | PASS |
| bngl_models.my_models.ode.calcium2 | 3 | PASS | 1.834 | 0.01285 | 33.4 | 0.02654 | 0.2819 | 0.001183 | PASS |
| bngl_models.my_models.ode.cam_ca_interaction_v1_1 | 3 | PASS | 1.78 | 0.01341 | 32 | 0.02767 | 0.2466 | 0.001559 | PASS |
| bngl_models.my_models.ode.cam_kras4b_pi3k_v1 | 10 | PASS | 1.616 | 0.008327 | 29.63 | 0.01517 | 0.3059 | 0.0008923 | PASS |
| bngl_models.my_models.ode.cam_kras4b_pi3k_v5 | 45 | PASS | 7.242 | 0.551 | 34.58 | 1.38 | 0.8903 | 0.0149 | PASS |
| bngl_models.my_models.ode.caoscillate_sat_2 | 4 | PASS | 1.623 | 0.02746 | 32.86 | 0.05802 | 0.2831 | 0.002815 | PASS |
| bngl_models.my_models.ode.catalysis | 10 | UNSUPPORTED (amici, bngsim: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| bngl_models.my_models.ode.check_scaling | 10 | PASS | 1.649 | 0.009025 | 28.51 | 0.02658 | 0.3594 | 0.001122 | PASS |
| bngl_models.my_models.ode.compressed_model_hela | 577 | PASS | 61.35 | 0.5084 | 655.9 | 0.9732 | 12.15 | 0.04392 | PASS |
| bngl_models.my_models.ode.compression_v1 | 8 | PASS | 0.4674 | 0.005055 | 27.23 | 0.009977 | 0.3222 | 0.0007582 | PASS |
| bngl_models.my_models.ode.continue | 5 | PASS | 0.3941 | 0.001048 | 31.51 | 0.001639 | 0.2951 | 0.0005379 | PASS |
| bngl_models.my_models.ode.corrected_mapk | 34 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.db_3rd_order_energybngl_v1 | 10 | PASS | 2.157 | 0.01754 | 26.32 | 0.02855 | 0.2499 | 0.0009228 | PASS |
| bngl_models.my_models.ode.decay | 3 | PASS | 1.015 | 0.002024 | 25.3 | 0.00375 | 0.2483 | 0.000995 | PASS |
| bngl_models.my_models.ode.degradation_test_2 | 11 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.detailed_balance | 5 | PASS | 2.228 | 0.01358 | 32.07 | 0.04054 | 0.2863 | 0.0009921 | PASS |
| bngl_models.my_models.ode.df3_assembly_surface | 13 | PASS | 1.857 | 0.07592 | 29.03 | 0.1923 | 0.3621 | 0.004474 | PASS |
| bngl_models.my_models.ode.df3_dissociation | 4 | PASS | 0.4049 | 0.01149 | 27.02 | 0.05567 | 0.2383 | 0.001193 | PASS |
| bngl_models.my_models.ode.dimer_phos2 | 16 | PASS | 1.729 | 0.01163 | 34.85 | 0.01571 | 0.3627 | 0.001119 | PASS |
| bngl_models.my_models.ode.diversity | 8 | PASS | 1.454 | 0.03084 | 30.23 | 0.07074 | 0.2646 | 0.002821 | PASS |
| bngl_models.my_models.ode.double_exp | 4 | PASS | 1.329 | 0.005789 | 28.31 | 0.01298 | 0.2198 | 0.001526 | PASS |
| bngl_models.my_models.ode.eff_val | 10 | PASS | 1.472 | 0.006442 | 29.26 | 0.01687 | 0.2971 | 0.001012 | PASS |
| bngl_models.my_models.ode.eff_val_v4 | 15 | PASS | 2.827 | 0.01891 | 29.05 | 0.0356 | 0.2254 | 0.001356 | PASS |
| bngl_models.my_models.ode.egfr_net_6 | 356 | PASS | 38.06 | 3.827 | 286.9 | 7.51 | 19.54 | 0.1738 | PASS |
| bngl_models.my_models.ode.egfr_net_red_1 | 40 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.egfr_path | 18 | PASS | 0.6641 | 0.01639 | 29.32 | 0.01898 | 0.3738 | 0.0006467 | PASS |
| bngl_models.my_models.ode.egfr_path_1 | 18 | PASS | 0.7695 | 0.01639 | 28.12 | 0.01916 | 0.3617 | 0.000651 | PASS |
| bngl_models.my_models.ode.eid_v2_current_code_params | 26 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.eid_vs_rbm_18feb2022 | 53 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.elephant_9 | 1 | PASS | 2.44 | 0.003411 | 24.47 | 0.01096 | 0.1809 | 0.0006044 | PASS |
| bngl_models.my_models.ode.erlang | 13 | PASS | 0.3943 | 0.002378 | 25.31 | 0.004509 | 0.2206 | 0.001032 | PASS |
| bngl_models.my_models.ode.errnofrees | 7 | PASS | 1.281 | 0.005348 | 24.99 | 0.02105 | 0.2154 | 0.0007809 | PASS |
| bngl_models.my_models.ode.error_with_too-much-nesting_5 | 2 | PASS | 1.717 | 0.001782 | 28.3 | 0.009736 | 0.3265 | 0.000697 | PASS |
| bngl_models.my_models.ode.example | 19 | PASS | 1.844 | 0.01609 | 25.37 | 0.03712 | 0.3316 | 0.001997 | PASS |
| bngl_models.my_models.ode.examplemodel3 | 156 | PASS | 11.21 | 0.3896 | 62.41 | 1.205 | 8.963 | 0.02974 | PASS |
| bngl_models.my_models.ode.examplemodel4_v6 | 2 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.exclude_test | 3 | PASS | 0.2523 | 0.001894 | 31.33 | 0.007096 | 0.2247 | 0.0006771 | PASS |
| bngl_models.my_models.ode.fceri_ji | 354 | PASS | 34.73 | 2.142 | 264.1 | 6.24 | 17.35 | 0.295 | PASS |
| bngl_models.my_models.ode.fceri_ji_4 | 354 | PASS | 34.52 | 2.155 | 260.4 | 6.208 | 17.2 | 0.2938 | PASS |
| bngl_models.my_models.ode.fceri_ji_red_3 | 172 | PASS | 9.713 | 0.515 | 77.36 | 1.385 | 11.2 | 0.05719 | PASS |
| bngl_models.my_models.ode.fdc_acd21_v1 | 19 | PASS | 2.574 | 0.03371 | 34.95 | 0.08483 | 0.3971 | 0.003536 | PASS |
| bngl_models.my_models.ode.filamentation_blue_v1 | 24 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -99 (too much work: it used up its step budget for the whole run, AMIC) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.file | 8 | PASS | 0.4659 | 0.004973 | 27.3 | 0.01051 | 0.261 | 0.0007689 | PASS |
| bngl_models.my_models.ode.fixedabundance | 15 | PASS | 1.426 | 0.006182 | 33.23 | 0.01365 | 0.2779 | 0.0007255 | PASS |
| bngl_models.my_models.ode.flu_dynamics_v1 | 14 | PASS | 1.518 | 0.01959 | 31.14 | 0.06907 | 0.2718 | 0.001575 | PASS |
| bngl_models.my_models.ode.forward_sens_anal | 4 | PASS | 1.485 | 0.00387 | 28.31 | 0.01221 | 0.2629 | 0.001185 | PASS |
| bngl_models.my_models.ode.fqual_v1 | 1 | PASS | 0.8589 | 0.001408 | 27.52 | 0.002197 | 0.3658 | 0.0006275 | PASS |
| bngl_models.my_models.ode.full_model_v1 | 19 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.harmonicoscillator | 26 | PASS | 2.096 | 0.01289 | 27.61 | 0.03216 | 0.562 | 0.001711 | PASS |
| bngl_models.my_models.ode.harmonicoscillator_redo_v1__patched | 27 | PASS | 2.63 | 0.01211 | 27.91 | 0.02733 | 0.3573 | 0.001656 | PASS |
| bngl_models.my_models.ode.haugh2b | 12 | PASS | 1.558 | 0.008393 | 27.85 | 0.012 | 0.3469 | 0.0009891 | PASS |
| bngl_models.my_models.ode.haugh2b_1 | 12 | PASS | 1.579 | 0.00847 | 27.34 | 0.01251 | 0.3379 | 0.001077 | PASS |
| bngl_models.my_models.ode.heise | 5 | PASS | 0.377 | 0.005325 | 26.24 | 0.008353 | 0.2276 | 0.001417 | PASS |
| bngl_models.my_models.ode.hiv_v1 | 11 | PASS | 1.581 | 0.003572 | 24.97 | 0.006218 | 0.2482 | 0.0009624 | PASS |
| bngl_models.my_models.ode.hiv_v1_1 | 130 | PASS | 16 | 0.1429 | 66.57 | 0.5129 | 6.076 | 0.03113 | PASS |
| bngl_models.my_models.ode.hiv_v2 | 22 | PASS | 2.219 | 0.008795 | 29.27 | 0.02866 | 0.3835 | 0.001802 | PASS |
| bngl_models.my_models.ode.homodimerization | 3 | PASS | 1.784 | 0.001738 | 26.49 | 0.004289 | 0.2191 | 0.0005144 | PASS |
| bngl_models.my_models.ode.ige | 9 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.ige_v3_it_works | 63 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.ige_v3_naturalonly | 36 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.ige_v3_restructonly | 27 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.igf1r_model_v1 | 589 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.immob_compart_v1 | 58 | PASS | 3.947 | 0.1071 | 38.59 | 0.2775 | 0.4372 | 0.007449 | PASS |
| bngl_models.my_models.ode.immob_unavailr_v2 | 32 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.immob_unavailr_v4 | 62 | PASS | 4.068 | 0.1166 | 44.68 | 0.3382 | 0.4656 | 0.008204 | PASS |
| bngl_models.my_models.ode.immob_unavailr_v6 | 30 | PASS | 2.881 | 0.0646 | 37.19 | 0.1762 | 0.3115 | 0.005119 | PASS |
| bngl_models.my_models.ode.inhibitors | 2 | PASS | 1.468 | 0.002055 | 26.26 | 0.003236 | 0.2862 | 0.0007844 | PASS |
| bngl_models.my_models.ode.inhibitors_1 | 13 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.inhibitors_v2 | 8 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.issue_198_short | 4 | PASS |  |  |  |  | 0.2901 | 0.001411 | PASS |
| bngl_models.my_models.ode.italymodel_v7 | 29 | UNSUPPORTED (amici, bngsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| bngl_models.my_models.ode.junk | 30 | PASS | 4.387 | 0.04202 | 34.74 | 0.3089 | 0.3921 | 0.002953 | PASS |
| bngl_models.my_models.ode.junk_2 | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.kholodenko_2000 | 8 | PASS | 1.992 | 0.2149 | 25.45 | 0.2975 | 0.2941 | 0.003953 | PASS |
| bngl_models.my_models.ode.kholodenko_2000_wsh | 8 | PASS | 2.291 | 0.04218 | 29.18 | 0.1123 | 0.3821 | 0.001376 | PASS |
| bngl_models.my_models.ode.kinetics_mb1n | 5 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -12) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.kp | 38 | PASS | 2.852 | 0.0262 | 29.97 | 0.08252 | 0.5514 | 0.002342 | PASS |
| bngl_models.my_models.ode.l_plus_r_v2 | 6 | PASS | 1.517 | 0.006514 | 27.69 | 0.03236 | 0.2507 | 0.0008228 | PASS |
| bngl_models.my_models.ode.l_plus_r_v3b | 96 | PASS | 8.54 | 0.06792 | 36.37 | 0.2474 | 2.001 | 0.005982 | PASS |
| bngl_models.my_models.ode.length | 8 | PASS | 1.375 | 0.001138 | 27.6 | 0.001963 | 0.2348 | 0.0005901 | PASS |
| bngl_models.my_models.ode.lifetime | 5 | PASS | 1.364 | 0.002804 | 29.29 | 0.006453 | 0.2468 | 0.0006125 | PASS |
| bngl_models.my_models.ode.line_continuation | 3 | PASS | 1.415 | 0.003966 | 28.5 | 0.01002 | 0.2898 | 0.001111 | PASS |
| bngl_models.my_models.ode.linear | 1 | PASS | 0.3322 | 0.0005069 | 26.38 | 0.0003452 | 0.2592 | 0.0002916 | PASS |
| bngl_models.my_models.ode.localfunc_2 | 3 | PASS | 1.28 | 0.001095 | 27.99 | 0.001966 | 0.2802 | 0.0003914 | PASS |
| bngl_models.my_models.ode.localfunc_3 | 6 | PASS | 1.421 | 0.003914 | 28.1 | 0.007292 | 0.2584 | 0.001021 | PASS |
| bngl_models.my_models.ode.lr_binding | 10 | PASS | 2.079 | 0.01715 | 28.5 | 0.07184 | 0.3588 | 0.001375 | PASS |
| bngl_models.my_models.ode.lv_1 | 2 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.m15 | 31 | PASS | 4.797 | 0.1792 | 33.57 | 0.1952 | 0.4029 | 0.005903 | PASS |
| bngl_models.my_models.ode.m_vs_p_v1 | 18 | BAD_TEST (amici, bngsim: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.macdonaldpike_29sep2010 | 6 | PASS | 1.448 | 0.004228 | 29.98 | 0.01133 | 0.2925 | 0.0004947 | PASS |
| bngl_models.my_models.ode.mapk_v1 | 298 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.mapk_v3 | 298 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.mcmillen_2002 | 4 | PASS | 1.539 | 0.06397 | 26.65 | 0.1269 | 0.2889 | 0.003462 | PASS |
| bngl_models.my_models.ode.meyer | 39 | PASS | 2.702 | 0.0624 | 31.59 | 0.1417 | 0.4987 | 0.002587 | PASS |
| bngl_models.my_models.ode.mi_2nd_demo_v1 | 19 | PASS | 1.852 | 0.02418 | 33.97 | 0.04408 | 0.534 | 0.001798 | PASS |
| bngl_models.my_models.ode.mi_2nd_demo_v2b | 21 | PASS | 2.352 | 0.07146 | 47.52 | 0.2503 | 0.7035 | 0.002427 | PASS |
| bngl_models.my_models.ode.mi_demo_v2 | 4 | PASS | 1.691 | 0.007306 | 32.44 | 0.01024 | 0.3684 | 0.0007458 | PASS |
| bngl_models.my_models.ode.michment | 5 | PASS | 1.231 | 0.002836 | 32.47 | 0.007162 | 0.2379 | 0.0007055 | PASS |
| bngl_models.my_models.ode.model | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.model1 | 9 | PASS | 1.663 | 0.01002 | 28.74 | 0.02734 | 0.2876 | 0.001112 | PASS |
| bngl_models.my_models.ode.model_1 | 29 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.model_for_phase2_v12 | 32 | PASS | 2.851 | 0.1092 | 37.67 | 0.4068 | 0.2823 | 0.00567 | PASS |
| bngl_models.my_models.ode.model_for_phase2_v2 | 58 | PASS | 4.311 | 0.104 | 38.82 | 0.3113 | 0.4473 | 0.007622 | PASS |
| bngl_models.my_models.ode.model_nac_phase1_v6 | 8 | PASS | 4.138 | 0.06033 | 39.08 | 0.1589 | 0.2571 | 0.00386 | PASS |
| bngl_models.my_models.ode.model_phase1_svd_v1 | 7 | PASS | 2.377 | 0.03413 | 39.7 | 0.1019 | 0.3364 | 0.00357 | PASS |
| bngl_models.my_models.ode.model_step1_v1 | 10 | PASS | 2.119 | 0.06762 | 35.11 | 0.1999 | 0.2057 | 0.003638 | PASS |
| bngl_models.my_models.ode.model_step2_v1 | 38 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.model_v600e_braf_v4 | 29 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.model_v600e_braf_v5 | 55 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.model_with_activatedcells_pybnf_v8 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.models_b | 94 | PASS | 8.111 | 0.03481 | 36.11 | 0.08532 | 2.034 | 0.003238 | PASS |
| bngl_models.my_models.ode.models_c | 543 | PASS | 82.78 | 0.9019 | 1016 | 2.427 | 17.55 | 0.2085 | PASS |
| bngl_models.my_models.ode.models_c_smallest | 16 | PASS | 2.104 | 0.006508 | 29.52 | 0.0174 | 0.4428 | 0.001066 | PASS |
| bngl_models.my_models.ode.models_f | 148 | PASS | 9.986 | 0.06919 | 49.43 | 0.1958 | 4.559 | 0.006793 | PASS |
| bngl_models.my_models.ode.models_n | 624 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.models_n_smallest | 10 | PASS | 1.733 | 0.007406 | 28.77 | 0.01725 | 0.3529 | 0.001214 | PASS |
| bngl_models.my_models.ode.modified_them_v1_1 | 25 | PASS | 3.117 | 0.0216 | 29.06 | 0.06466 | 0.2923 | 0.001788 | PASS |
| bngl_models.my_models.ode.monobe_plusinh | 8 | PASS | 1.481 | 0.004401 | 33.35 | 0.009339 | 0.2237 | 0.0006366 | PASS |
| bngl_models.my_models.ode.motivating_example_2 | 78 | PASS | 5.748 | 0.4039 | 40.12 | 0.5377 | 1.879 | 0.009463 | PASS |
| bngl_models.my_models.ode.motivating_example_cbngl_2 | 78 | PASS | 3.575 | 0.331 | 39.37 | 0.4543 | 1.898 | 0.008514 | PASS |
| bngl_models.my_models.ode.motor_1 | 4 | PASS | 1.868 | 0.005904 | 29.34 | 0.009185 | 0.299 | 0.0008992 | PASS |
| bngl_models.my_models.ode.mtorc1_assembly_v1 | 9 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.mtorc1_assembly_v2 | 9 | PASS | 1.747 | 0.01121 | 26.59 | 0.02972 | 0.2668 | 0.001134 | PASS |
| bngl_models.my_models.ode.mtorc1_assembly_v3 | 330 | PASS | 50.46 | 1.305 | 719.9 | 7.673 | 10.8 | 0.1319 | PASS |
| bngl_models.my_models.ode.multi_bonds | 5 | PASS | 1.49 | 0.004324 | 27.93 | 0.01062 | 0.2464 | 0.0009072 | PASS |
| bngl_models.my_models.ode.multiple_bonds_per_site | 5 | PASS | 1.477 | 0.002012 | 28.18 | 0.004428 | 0.2714 | 0.0005846 | PASS |
| bngl_models.my_models.ode.mwc | 22 | UNSUPPORTED (amici, bngsim: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| bngl_models.my_models.ode.mwc_v1 | 11 | PASS | 2.81 | 0.01777 | 29.95 | 0.04406 | 0.2181 | 0.001742 | PASS |
| bngl_models.my_models.ode.normal | 2 | PASS | 1.503 | 0.001947 | 27.77 | 0.00542 | 0.2352 | 0.0005138 | PASS |
| bngl_models.my_models.ode.nsrr_no | 21 | PASS | 2.185 | 0.007054 | 29.11 | 0.03028 | 0.4958 | 0.002083 | PASS |
| bngl_models.my_models.ode.ode_model | 6 | PASS | 2.398 | 0.009419 | 30.51 | 0.0189 | 0.2959 | 0.0008148 | PASS |
| bngl_models.my_models.ode.oscillator_1 | 2 | PASS | 1.426 | 0.01776 | 28.11 | 0.04028 | 0.242 | 0.00346 | PASS |
| bngl_models.my_models.ode.pattern_counting | 58 | PASS | 4.815 | 0.01162 | 30.95 | 0.05014 | 1.564 | 0.00254 | PASS |
| bngl_models.my_models.ode.pattern_test | 7 | PASS | 1.388 | 0.001299 | 29.68 | 0.0006614 | 0.2962 | 0.0007571 | PASS |
| bngl_models.my_models.ode.pbpk_v1 | 4 | PASS | 1.424 | 0.003172 | 27.86 | 0.007181 | 0.2001 | 0.0004707 | PASS |
| bngl_models.my_models.ode.pbpk_v2 | 7 | PASS | 1.859 | 0.03487 | 31.05 | 0.08467 | 0.2948 | 0.002077 | PASS |
| bngl_models.my_models.ode.person_v1 | 30 | PASS | 4.286 | 0.1889 | 34.32 | 0.2507 | 0.4092 | 0.006451 | PASS |
| bngl_models.my_models.ode.poly | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -9) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.poly_net_truncated | 10 | PASS | 1.699 | 0.005871 | 28.11 | 0.01611 | 0.3526 | 0.001138 | PASS |
| bngl_models.my_models.ode.post | 8 | PASS | 1.304 | 0.008107 | 26.91 | 0.03242 | 0.2478 | 0.001135 | PASS |
| bngl_models.my_models.ode.primary_infection_v4 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.primary_infection_withfdcs | 6 | PASS | 1.131 | 0.01858 | 33.71 | 0.06528 | 0.3679 | 0.002674 | PASS |
| bngl_models.my_models.ode.proliferation | 3 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.pt20485 | 46 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.pulses_demo_fixed | 2 | PASS | 1.427 | 0.004396 | 28.63 | 0.01929 | 0.2092 | 0.0007118 | PASS |
| bngl_models.my_models.ode.rab_endosome_dynamics | 15 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.rab_v3 | 11 | PASS | 3.036 | 0.07352 | 32.05 | 0.1435 | 0.2173 | 0.003881 | PASS |
| bngl_models.my_models.ode.rab_v5_4 | 36 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.race | 49 | PASS | 1.817 | 0.01257 | 25.6 | 0.03312 | 0.3678 | 0.0018 | PASS |
| bngl_models.my_models.ode.raf_dimerization_only_v1 | 12 | PASS | 1.589 | 0.007425 | 32.57 | 0.01151 | 0.2775 | 0.0009271 | PASS |
| bngl_models.my_models.ode.raf_v1 | 7 | PASS | 1.569 | 0.002517 | 29.99 | 0.005256 | 0.2849 | 0.0005124 | PASS |
| bngl_models.my_models.ode.raf_v2 | 16 | PASS | 1.755 | 0.0113 | 29.05 | 0.02465 | 0.357 | 0.001051 | PASS |
| bngl_models.my_models.ode.rafi_ground_1 | 6 | PASS | 2.257 | 0.01173 | 31.88 | 0.2365 | 0.295 | 0.0009443 | PASS |
| bngl_models.my_models.ode.rag_ragulator_assembly_v2 | 15 | PASS | 1.634 | 0.01846 | 27.7 | 0.04419 | 0.3464 | 0.001286 | PASS |
| bngl_models.my_models.ode.rag_ragulator_assembly_v4 | 15 | PASS | 1.45 | 0.02779 | 27 | 0.04777 | 0.2689 | 0.001669 | PASS |
| bngl_models.my_models.ode.random_synthesis | 16 | PASS | 0.4396 | 0.004272 | 27.18 | 0.01641 | 0.313 | 0.0009244 | PASS |
| bngl_models.my_models.ode.rapamycin_v1 | 4 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.ras_bistability_v2 | 31 | PASS | 2.875 | 0.0468 | 35.69 | 0.1018 | 0.5131 | 0.002695 | PASS |
| bngl_models.my_models.ode.ras_effectors_v1b | 21 | PASS | 1.94 | 0.006883 | 28.92 | 0.01352 | 0.3684 | 0.0006009 | PASS |
| bngl_models.my_models.ode.ras_effectors_v2 | 181 | PASS | 17.28 | 0.2884 | 49.22 | 0.9098 | 4.147 | 0.01246 | PASS |
| bngl_models.my_models.ode.ras_module | 12 | PASS | 2.781 | 0.01915 | 33.95 | 0.03258 | 0.2213 | 0.001108 | PASS |
| bngl_models.my_models.ode.ras_wt_in_vitro | 13 | PASS | 1.646 | 0.009958 | 29.24 | 0.01535 | 0.2941 | 0.000937 | PASS |
| bngl_models.my_models.ode.rasraf_cbngl_ebngl_v3 | 12 | PASS | 3.905 | 0.01559 | 29.79 | 0.01971 | 0.182 | 0.0009342 | PASS |
| bngl_models.my_models.ode.rasraf_stdbngl_v3 | 6 | PASS | 2.008 | 0.006094 | 29.01 | 0.01519 | 0.2823 | 0.0006539 | PASS |
| bngl_models.my_models.ode.rassosgdp_v2 | 27 | PASS | 3.948 | 0.03476 | 29.13 | 0.2808 | 0.3901 | 0.002646 | PASS |
| bngl_models.my_models.ode.rassosgdp_v3_copy_fit11 | 27 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.rbm_covid_v2 | 114 | PASS | 4.437 | 0.14 | 29.76 | 0.3939 | 1.881 | 0.01281 | PASS |
| bngl_models.my_models.ode.rbm_covid_v3 | 182 | PASS | 7.789 | 0.2874 | 41.41 | 0.7762 | 4.566 | 0.01886 | PASS |
| bngl_models.my_models.ode.reduced_igf1r_hela_cell_specific_model | 577 | PASS | 62.44 | 0.4558 | 767.8 | 0.9903 | 12.07 | 0.03628 | PASS |
| bngl_models.my_models.ode.repressilator_3 | 15 | PASS | 1.848 | 0.1039 | 26.58 | 0.1975 | 0.2636 | 0.008071 | PASS |
| bngl_models.my_models.ode.residence_time | 10 | PASS | 1.353 | 0.008874 | 28.07 | 0.01567 | 0.2576 | 0.001227 | PASS |
| bngl_models.my_models.ode.save_human_ige_fceri_binding | 4 | PASS | 2.488 | 0.001517 | 28.17 | 0.002805 | 0.2588 | 0.0003805 | PASS |
| bngl_models.my_models.ode.sayak | 2 | PASS | 1.178 | 0.001809 | 31.65 | 0.0072 | 0.2248 | 0.0005792 | PASS |
| bngl_models.my_models.ode.scaff_22_ground_1 | 85 | PASS | 4.545 | 0.09775 | 34.65 | 0.2635 | 2.33 | 0.01537 | PASS |
| bngl_models.my_models.ode.secant | 3 | PASS | 1.29 | 0.00228 | 26.69 | 0.005178 | 0.2414 | 0.0006597 | PASS |
| bngl_models.my_models.ode.secant2 | 3 | PASS | 1.987 | 0.005729 | 28.11 | 0.01531 | 0.2719 | 0.001063 | PASS |
| bngl_models.my_models.ode.seiar_model_22jun2022 | 5 | PASS | 1.41 | 0.004895 | 28.18 | 0.01707 | 0.2524 | 0.001037 | PASS |
| bngl_models.my_models.ode.seir_ex_v21jun2022 | 4 | PASS | 1.81 | 0.004409 | 30.02 | 0.01399 | 0.319 | 0.001221 | PASS |
| bngl_models.my_models.ode.sensitivity | 74 | PASS | 3.026 | 0.03796 | 28.17 | 0.1059 | 0.5107 | 0.002853 | PASS |
| bngl_models.my_models.ode.sensitivity_1 | 19 | PASS | 2.044 | 0.01662 | 28.67 | 0.06097 | 0.4352 | 0.001595 | PASS |
| bngl_models.my_models.ode.sensitivity_2ndtry_v0 | 9 | PASS | 1.489 | 0.007332 | 29.26 | 0.01782 | 0.2603 | 0.0009522 | PASS |
| bngl_models.my_models.ode.shp2_base_model_2 | 149 | PASS | 11.69 | 0.2266 | 53.03 | 0.3673 | 5.685 | 0.01449 | PASS |
| bngl_models.my_models.ode.simple1 | 14 | PASS | 3.722 | 0.01046 | 31.32 | 0.01392 | 0.3639 | 0.001002 | PASS |
| bngl_models.my_models.ode.simple_1 | 5 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.simple_cbngl | 25 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -99 (too much work: it used up its step budget for the whole run, AMIC) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.simple_muliligand_model_ss_1 | 62 | PASS | 3.083 | 0.1407 | 36.25 | 0.4222 | 1.944 | 0.00794 | PASS |
| bngl_models.my_models.ode.simple_syk_tuning_phos | 228 | PASS | 16.69 | 0.6283 | 60.76 | 2.192 | 6.346 | 0.01569 | PASS |
| bngl_models.my_models.ode.simplifications_v1 | 31 | PASS | 1.868 | 0.07761 | 29.03 | 0.188 | 0.3755 | 0.003507 | PASS |
| bngl_models.my_models.ode.sir_2 | 3 | PASS | 1.464 | 0.002968 | 29.33 | 0.008896 | 0.2974 | 0.0008898 | PASS |
| bngl_models.my_models.ode.sir_v4 | 7 | UNSUPPORTED (amici, bngsim: RuntimeError: AMICI simulation failed with status -99) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| bngl_models.my_models.ode.sir_v5 | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.sos_with_4_prs_sites | 90 | PASS | 8.501 | 0.1142 | 49.95 | 0.424 | 4.539 | 0.01465 | PASS |
| bngl_models.my_models.ode.specialconstants | 3 | PASS | 1.378 | 0.001392 | 33.8 | 0.006409 | 0.2046 | 0.0004602 | PASS |
| bngl_models.my_models.ode.state_change | 3 | PASS | 0.3242 | 0.001124 | 26.19 | 0.002617 | 0.2805 | 0.0004776 | PASS |
| bngl_models.my_models.ode.steric_v1 | 7 | PASS | 1.75 | 0.004192 | 28.93 | 0.01123 | 0.298 | 0.0006545 | PASS |
| bngl_models.my_models.ode.study | 46 | PASS | 2.51 | 0.02774 | 27.57 | 0.07099 | 0.4146 | 0.002144 | PASS |
| bngl_models.my_models.ode.susan | 195 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.synthesis | 3 | PASS | 1.678 | 0.004668 | 28.66 | 0.00404 | 0.3133 | 0.0009192 | PASS |
| bngl_models.my_models.ode.synthesis_v3 | 5 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.tace_module | 14 | PASS | 1.777 | 0.006701 | 30.19 | 0.01711 | 0.3558 | 0.0008461 | PASS |
| bngl_models.my_models.ode.tc | 1 | PASS | 1.309 | 0.001102 | 27.94 | 0.001631 | 0.281 | 0.0004598 | PASS |
| bngl_models.my_models.ode.temp | 4 | PASS | 1.582 | 0.004336 | 28.51 | 0.01136 | 0.2851 | 0.0006869 | PASS |
| bngl_models.my_models.ode.test | 42 | PASS | 3.583 | 0.04197 | 30.55 | 0.1273 | 0.7516 | 0.003677 | PASS |
| bngl_models.my_models.ode.test2 | 18 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.test_07feb2018 | 3 | PASS | 1.464 | 0.003148 | 28.28 | 0.008041 | 0.2882 | 0.001053 | PASS |
| bngl_models.my_models.ode.test_2 | 4 | PASS | 1.321 | 0.003203 | 26.23 | 0.005904 | 0.272 | 0.0006106 | PASS |
| bngl_models.my_models.ode.test_5 | 51 | PASS | 2.346 | 0.01234 | 28 | 0.02843 | 0.4152 | 0.001574 | PASS |
| bngl_models.my_models.ode.test_6 | 12 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.test_7 | 1 | PASS | 0.373 | 0.001956 | 26.86 | 0.002925 | 0.3019 | 0.000882 | PASS |
| bngl_models.my_models.ode.test_ang_synthesis_simple | 5 | PASS | 0.3696 | 0.001357 | 33.47 | 0.002341 | 0.2862 | 0.0007666 | PASS |
| bngl_models.my_models.ode.test_bw_reset | 3 | PASS | 1.262 | 0.001655 | 26.58 | 0.002782 | 0.2438 | 0.0004803 | PASS |
| bngl_models.my_models.ode.test_fixed | 3 | PASS | 0.3584 | 0.0009667 | 27 | 0.001281 | 0.2759 | 0.0004873 | PASS |
| bngl_models.my_models.ode.test_fixed_1 | 12 | PASS | 1.362 | 0.01109 | 31.31 | 0.02329 | 0.2858 | 0.001229 | PASS |
| bngl_models.my_models.ode.test_func | 3 | PASS | 1.464 | 0.05121 | 28.65 | 0.07139 | 0.2509 | 0.00738 | PASS |
| bngl_models.my_models.ode.test_mm | 3 | PASS | 0.4389 | 0.001234 | 39.28 | 0.001842 | 0.2445 | 0.000512 | PASS |
| bngl_models.my_models.ode.test_network_gen | 354 | PASS | 34.42 | 2.157 | 261.6 | 6.28 | 17.31 | 0.2895 | PASS |
| bngl_models.my_models.ode.test_paramname | 3 | PASS | 1.379 | 0.003435 | 22.95 | 0.00484 | 0.3124 | 0.001065 | PASS |
| bngl_models.my_models.ode.test_synthesis_complex | 5 | PASS | 0.2919 | 0.001427 | 33.23 | 0.002353 | 0.2789 | 0.0007848 | PASS |
| bngl_models.my_models.ode.test_synthesis_complex_0_cbngl | 6 | PASS | 0.3517 | 0.001337 | 27.27 | 0.00222 | 0.2925 | 0.0007181 | PASS |
| bngl_models.my_models.ode.test_whitespace | 3 | PASS | 1.453 | 0.001754 | 28.36 | 0.003881 | 0.2364 | 0.0004573 | PASS |
| bngl_models.my_models.ode.them | 9 | PASS | 1.603 | 0.005718 | 28.6 | 0.01222 | 0.2543 | 0.0008075 | PASS |
| bngl_models.my_models.ode.them_v1 | 9 | PASS | 2.305 | 0.00684 | 28.8 | 0.01563 | 0.3729 | 0.0008053 | PASS |
| bngl_models.my_models.ode.tlmr | 5 | PASS | 0.3531 | 0.003251 | 19.71 | 0.005074 | 0.2857 | 0.0006145 | PASS |
| bngl_models.my_models.ode.toy-jim | 25 | PASS | 1.37 | 0.0134 | 32.29 | 0.01919 | 0.7091 | 0.001252 | PASS |
| bngl_models.my_models.ode.toy-jim_1 | 25 | PASS | 1.289 | 0.01327 | 31.7 | 0.01886 | 0.6938 | 0.001247 | PASS |
| bngl_models.my_models.ode.toy-jim_2 | 25 | PASS | 1.34 | 0.01337 | 32.19 | 0.01841 | 0.7699 | 0.001103 | PASS |
| bngl_models.my_models.ode.trafficking_v2 | 4 | PASS | 1.482 | 0.005782 | 26.31 | 0.0154 | 0.2725 | 0.0008151 | PASS |
| bngl_models.my_models.ode.transport_v2 | 2 | PASS | 1.515 | 0.002881 | 28.75 | 0.006473 | 0.3094 | 0.0006206 | PASS |
| bngl_models.my_models.ode.transport_v3 | 3 | PASS | 1.612 | 0.004502 | 30.95 | 0.005008 | 0.2255 | 0.00117 | PASS |
| bngl_models.my_models.ode.triad_with_drugs | 12 | PASS | 1.526 | 0.01121 | 32.3 | 0.01877 | 0.2386 | 0.0008184 | PASS |
| bngl_models.my_models.ode.v600e_braf_v1 | 11 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.vaccine_v01 | 30 | PASS | 2.476 | 0.06879 | 32.06 | 0.1244 | 0.3026 | 0.003736 | PASS |
| bngl_models.my_models.ode.vdyn | 2 | PASS | 0.2994 | 0.003228 | 26.04 | 0.004402 | 0.2708 | 0.001025 | PASS |
| bngl_models.my_models.ode.waiting_time | 4 | PASS | 1.203 | 0.00356 | 24.47 | 0.01213 | 0.1917 | 0.0007227 | PASS |
| bngl_models.my_models.ode.wofsy_goldstein | 6 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'celldens', read once at load for 'vol_EC', which ) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| bngl_models.my_models.ode.x3_2 | 31 | PASS | 2.79 | 0.002882 | 38.55 | 0.005865 | 0.6766 | 0.0004363 | PASS |
| rulehub.examples.biology.aktsignaling.akt-signaling | 20 | PASS | 0.6278 | 0.04727 | 32.5 | 0.07646 | 0.3302 | 0.002641 | PASS |
| rulehub.examples.biology.allostericactivation.allosteric-activation | 19 | PASS | 1.581 | 0.01707 | 24.62 | 0.03814 | 0.3186 | 0.002099 | PASS |
| rulehub.examples.biology.ampksignaling.ampk-signaling | 11 | PASS | 1.439 | 0.02679 | 32.08 | 0.05291 | 0.2865 | 0.001817 | PASS |
| rulehub.examples.biology.apoptosiscascade.apoptosis-cascade | 20 | PASS | 1.932 | 0.09203 | 31.91 | 0.1057 | 0.3808 | 0.00286 | PASS |
| rulehub.examples.biology.autoactivationloop.auto-activation-loop | 6 | PASS | 1.408 | 0.006039 | 32.37 | 0.01354 | 0.2488 | 0.0006851 | PASS |
| rulehub.examples.biology.autophagyregulation.autophagy-regulation | 11 | PASS | 1.091 | 0.03131 | 25.04 | 0.05234 | 0.224 | 0.002316 | PASS |
| rulehub.examples.biology.bcrsignaling.bcr-signaling | 14 | PASS | 1.765 | 0.0601 | 28.44 | 0.07131 | 0.2826 | 0.002612 | PASS |
| rulehub.examples.biology.betaadrenergicresponse.beta-adrenergic-response | 19 | PASS | 2.1 | 0.005525 | 28.95 | 0.01562 | 0.5734 | 0.0005719 | PASS |
| rulehub.examples.biology.bistabletoggleswitch.bistable-toggle-switch | 12 | PASS | 1.358 | 0.01306 | 25.57 | 0.02258 | 0.2816 | 0.001544 | PASS |
| rulehub.examples.biology.bloodcoagulationthrombin.blood-coagulation-thrombin | 15 | PASS | 1.607 | 0.059 | 32.29 | 0.08127 | 0.32 | 0.003006 | PASS |
| rulehub.examples.biology.bmpsignaling.bmp-signaling | 19 | PASS | 1.68 | 0.1056 | 28.27 | 0.1448 | 0.3187 | 0.004146 | PASS |
| rulehub.examples.biology.brusselatoroscillator.brusselator-oscillator | 4 | PASS | 1.554 | 0.009798 | 28.5 | 0.0181 | 0.2294 | 0.0008544 | PASS |
| rulehub.examples.biology.calcineurinnfatpathway.calcineurin-nfat-pathway | 11 | PASS | 1.463 | 0.03896 | 29.65 | 0.06251 | 0.2819 | 0.001808 | PASS |
| rulehub.examples.biology.caspaseactivationloop.caspase-activation-loop | 11 | PASS | 1.94 | 0.06834 | 28.6 | 0.06269 | 0.3092 | 0.002526 | PASS |
| rulehub.examples.biology.cd40signaling.cd40-signaling | 14 | PASS | 1.529 | 0.06282 | 28.13 | 0.09778 | 0.3043 | 0.003265 | PASS |
| rulehub.examples.biology.cellcyclecheckpoint.cell-cycle-checkpoint | 20 | PASS | 2.994 | 0.2564 | 28.53 | 0.165 | 0.3604 | 0.003469 | PASS |
| rulehub.examples.biology.checkpointkinasesignaling.checkpoint-kinase-signaling | 15 | PASS | 2.294 | 0.05906 | 29.2 | 0.06817 | 0.3716 | 0.002194 | PASS |
| rulehub.examples.biology.chemotaxissignaltransduction.chemotaxis-signal-transduction | 13 | PASS | 1.381 | 0.0225 | 24.9 | 0.03951 | 0.2343 | 0.001488 | PASS |
| rulehub.examples.biology.circadianoscillator.circadian-oscillator | 9 | PASS | 0.4289 | 0.05825 | 27.57 | 0.1073 | 0.3626 | 0.003384 | PASS |
| rulehub.examples.biology.clockbmal1genecircuit.clock-bmal1-gene-circuit | 9 | PASS | 1.677 | 0.02636 | 29.05 | 0.05269 | 0.3339 | 0.001649 | PASS |
| rulehub.examples.biology.competitiveenzymeinhibition.competitive-enzyme-inhibition | 8 | PASS | 0.4248 | 0.007052 | 25.04 | 0.01775 | 0.2308 | 0.0007756 | PASS |
| rulehub.examples.biology.complementactivationcascade.complement-activation-cascade | 14 | PASS | 1.767 | 0.1238 | 28.98 | 0.1387 | 0.287 | 0.005336 | PASS |
| rulehub.examples.biology.contactinhibitionhippoyap.contact-inhibition-hippo-yap | 13 | PASS | 1.425 | 0.02992 | 25.21 | 0.06529 | 0.2341 | 0.00219 | PASS |
| rulehub.examples.biology.cooperativebinding.cooperative-binding | 11 | PASS | 1.57 | 0.007221 | 29.33 | 0.0167 | 0.3261 | 0.0009156 | PASS |
| rulehub.examples.biology.dnadamagerepair.dna-damage-repair | 18 | PASS | 0.5661 | 0.06554 | 26.35 | 0.1019 | 0.3245 | 0.003393 | PASS |
| rulehub.examples.biology.dnamethylationdynamics.dna-methylation-dynamics | 7 | PASS | 1.605 | 0.03542 | 33.01 | 0.07348 | 0.2926 | 0.002828 | PASS |
| rulehub.examples.biology.dr5apoptosissignaling.dr5-apoptosis-signaling | 25 | PASS | 2.381 | 0.05919 | 25.89 | 0.1568 | 0.5275 | 0.002463 | PASS |
| rulehub.examples.biology.dualsitephosphorylation.dual-site-phosphorylation | 10 | PASS | 1.374 | 0.008075 | 31.34 | 0.01628 | 0.3243 | 0.001017 | PASS |
| rulehub.examples.biology.e2frbcellcycleswitch.e2f-rb-cell-cycle-switch | 9 | PASS | 1.824 | 0.07637 | 32.21 | 0.09876 | 0.2637 | 0.003866 | PASS |
| rulehub.examples.biology.egfrsignalingpathway.egfr-signaling-pathway | 66 | PASS | 3.324 | 0.1416 | 34.12 | 0.2411 | 1.715 | 0.01118 | PASS |
| rulehub.examples.biology.eif2astressresponse.eif2a-stress-response | 9 | PASS | 0.4547 | 0.03199 | 28.15 | 0.04948 | 0.2553 | 0.00209 | PASS |
| rulehub.examples.biology.endosomalsortingrab.endosomal-sorting-rab | 10 | PASS | 1.362 | 0.01893 | 25.1 | 0.03747 | 0.2396 | 0.001692 | PASS |
| rulehub.examples.biology.erknucleartranslocation.erk-nuclear-translocation | 13 | PASS | 1.693 | 0.03622 | 31.81 | 0.05463 | 0.2902 | 0.002274 | PASS |
| rulehub.examples.biology.erstressresponse.er-stress-response | 8 | PASS | 0.4521 | 0.00612 | 26.19 | 0.01278 | 0.3126 | 0.0009874 | PASS |
| rulehub.examples.biology.fgfsignalingpathway.fgf-signaling-pathway | 86 | PASS | 4.592 | 0.1222 | 36.72 | 0.3276 | 2.528 | 0.009311 | PASS |
| rulehub.examples.biology.gas6axlsignaling.gas6-axl-signaling | 50 | PASS | 7.194 | 0.4029 | 35.04 | 0.8947 | 3.27 | 0.01621 | PASS |
| rulehub.examples.biology.geneexpressiontoggle.gene-expression-toggle | 4 | PASS | 0.3967 | 0.002584 | 26.12 | 0.006284 | 0.287 | 0.0005609 | PASS |
| rulehub.examples.biology.glioblastomaegfrviiisignaling.glioblastoma-egfrviii-signaling | 10 | PASS | 1.701 | 0.07406 | 25.06 | 0.09639 | 0.2611 | 0.003244 | PASS |
| rulehub.examples.biology.glycolysisbranchpoint.glycolysis-branch-point | 3 | PASS | 0.3736 | 0.003592 | 26.47 | 0.007316 | 0.2857 | 0.000888 | PASS |
| rulehub.examples.biology.gpcrdesensitizationarrestin.gpcr-desensitization-arrestin | 14 | PASS | 2.163 | 0.04738 | 31.91 | 0.09278 | 0.4397 | 0.002813 | PASS |
| rulehub.examples.biology.hedgehogsignalingpathway.hedgehog-signaling-pathway | 14 | PASS | 1.8 | 0.03893 | 29.3 | 0.08149 | 0.3295 | 0.00238 | PASS |
| rulehub.examples.biology.hematopoieticgrowthfactor.hematopoietic-growth-factor | 9 | PASS | 0.4129 | 0.002467 | 27.07 | 0.007823 | 0.2073 | 0.0008476 | PASS |
| rulehub.examples.biology.hif1adegradationloop.hif1a_degradation_loop | 7 | PASS | 1.45 | 0.02687 | 26.23 | 0.04281 | 0.2353 | 0.001764 | PASS |
| rulehub.examples.biology.hypoxiaresponsesignaling.hypoxia-response-signaling | 5 | PASS | 0.4634 | 0.004167 | 27.55 | 0.01209 | 0.3598 | 0.0006859 | PASS |
| rulehub.examples.biology.il1bsignaling.il1b-signaling | 12 | PASS | 1.588 | 0.02424 | 27.76 | 0.04976 | 0.2977 | 0.001567 | PASS |
| rulehub.examples.biology.il6jakstatpathway.il6-jak-stat-pathway | 28 | PASS | 2.387 | 0.2022 | 27.78 | 0.3063 | 0.5059 | 0.007726 | PASS |
| rulehub.examples.biology.immunesynapseformation.immune-synapse-formation | 8 | PASS | 0.3868 | 0.006956 | 27.07 | 0.01296 | 0.2071 | 0.001263 | PASS |
| rulehub.examples.biology.inflammasomeactivation.inflammasome-activation | 9 | PASS | 0.4231 | 0.006547 | 26.87 | 0.01277 | 0.3057 | 0.001168 | PASS |
| rulehub.examples.biology.inositolphosphatemetabolism.inositol-phosphate-metabolism | 6 | PASS | 1.563 | 0.01754 | 29.18 | 0.03527 | 0.2399 | 0.001411 | PASS |
| rulehub.examples.biology.insulinglucosehomeostasis.insulin-glucose-homeostasis | 9 | PASS | 0.4916 | 0.02368 | 28.61 | 0.05436 | 0.3254 | 0.001356 | PASS |
| rulehub.examples.biology.interferonsignaling.interferon-signaling | 9 | PASS | 0.4442 | 0.002335 | 27.05 | 0.007284 | 0.3045 | 0.0008534 | PASS |
| rulehub.examples.biology.ire1axbp1erstress.ire1a-xbp1-er-stress | 10 | PASS | 1.883 | 0.05996 | 28.81 | 0.06543 | 0.3597 | 0.002818 | PASS |
| rulehub.examples.biology.jakstatcytokinesignaling.jak-stat-cytokine-signaling | 7 | PASS | 0.4115 | 0.008263 | 26.6 | 0.02067 | 0.2191 | 0.0009547 | PASS |
| rulehub.examples.biology.jnkmapksignaling.jnk-mapk-signaling | 21 | PASS | 2.716 | 0.06544 | 27.83 | 0.1015 | 0.6307 | 0.003335 | PASS |
| rulehub.examples.biology.kirchannelregulation.kir-channel-regulation | 10 | PASS | 1.746 | 0.01732 | 30.79 | 0.02789 | 0.366 | 0.001931 | PASS |
| rulehub.examples.biology.lacoperonregulation.lac-operon-regulation | 9 | PASS | 1.455 | 0.003833 | 27.99 | 0.008121 | 0.3199 | 0.0006235 | PASS |
| rulehub.examples.biology.lipidmediatedpip3signaling.lipid-mediated-pip3-signaling | 9 | PASS | 0.4225 | 0.009938 | 32.82 | 0.0194 | 0.2927 | 0.001762 | PASS |
| rulehub.examples.biology.ltypecalciumchanneldynamics.l-type-calcium-channel-dynamics | 10 | UNSUPPORTED (amici, bngsim: RuntimeError: AMICI simulation failed with status -99) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.examples.biology.mapksignalingcascade.mapk-signaling-cascade | 10 | PASS | 0.4218 | 0.002314 | 25.76 | 0.007774 | 0.245 | 0.0007108 | PASS |
| rulehub.examples.biology.michaelismentenkinetics.michaelis-menten-kinetics | 4 | PASS | 0.4294 | 0.002699 | 26.77 | 0.004315 | 0.3402 | 0.0006289 | PASS |
| rulehub.examples.biology.mtorc2signaling.mtorc2-signaling | 15 | PASS | 1.98 | 0.05422 | 28.74 | 0.08251 | 0.421 | 0.002691 | PASS |
| rulehub.examples.biology.mtorsignaling.mtor-signaling | 8 | PASS | 0.4138 | 0.005335 | 26.14 | 0.01027 | 0.2562 | 0.0009153 | PASS |
| rulehub.examples.biology.myogenicdifferentiation.myogenic-differentiation | 6 | PASS | 0.3949 | 0.004689 | 26.01 | 0.00921 | 0.2361 | 0.0007461 | PASS |
| rulehub.examples.biology.negativefeedbackloop.negative-feedback-loop | 4 | PASS | 0.41 | 0.00664 | 26.76 | 0.01446 | 0.3019 | 0.001128 | PASS |
| rulehub.examples.biology.neurotransmitterrelease.neurotransmitter-release | 8 | PASS | 0.4256 | 0.00649 | 26.14 | 0.01242 | 0.2516 | 0.0009798 | PASS |
| rulehub.examples.biology.nfkbfeedback.nfkb-feedback | 7 | PASS | 1.543 | 0.07436 | 28.61 | 0.1412 | 0.2463 | 0.004708 | PASS |
| rulehub.examples.biology.nocgmpsignaling.no-cgmp-signaling | 6 | PASS | 1.537 | 0.009943 | 29.12 | 0.02239 | 0.2726 | 0.000823 | PASS |
| rulehub.examples.biology.notchdeltalateralinhibition.notch-delta-lateral-inhibition | 4 | PASS | 0.417 | 0.002799 | 26.05 | 0.007727 | 0.2929 | 0.000648 | PASS |
| rulehub.examples.biology.oxidativestressresponse.oxidative-stress-response | 8 | PASS | 0.4339 | 0.00613 | 25.3 | 0.01187 | 0.2288 | 0.0009529 | PASS |
| rulehub.examples.biology.p38mapksignaling.p38-mapk-signaling | 8 | PASS | 1.582 | 0.009707 | 27.69 | 0.02618 | 0.2943 | 0.0007743 | PASS |
| rulehub.examples.biology.p53mdm2oscillator.p53-mdm2-oscillator | 2 | PASS | 0.3836 | 0.002917 | 26.62 | 0.007382 | 0.2786 | 0.0006399 | PASS |
| rulehub.examples.biology.parp1mediateddnarepair.parp1-mediated-dna-repair | 7 | PASS | 1.413 | 0.02777 | 24.91 | 0.05908 | 0.2221 | 0.002413 | PASS |
| rulehub.examples.biology.phosphorelaychain.phosphorelay-chain | 6 | PASS | 0.4159 | 0.007864 | 26.15 | 0.01594 | 0.3019 | 0.001643 | PASS |
| rulehub.examples.biology.plateletactivation.platelet-activation | 10 | PASS | 1.438 | 0.007321 | 27.31 | 0.01466 | 0.3337 | 0.00113 | PASS |
| rulehub.examples.biology.predatorpreydynamics.predator-prey-dynamics | 2 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.examples.biology.quorumsensingcircuit.quorum-sensing-circuit | 5 | PASS | 0.4322 | 0.006449 | 28.39 | 0.01356 | 0.4585 | 0.0009551 | PASS |
| rulehub.examples.biology.rabgtpasecycle.rab-gtpase-cycle | 8 | PASS | 0.45 | 0.004138 | 26.86 | 0.009285 | 0.3117 | 0.0008777 | PASS |
| rulehub.examples.biology.ranklranksignaling.rankl-rank-signaling | 10 | PASS | 1.817 | 0.02139 | 28.65 | 0.03297 | 0.3351 | 0.001214 | PASS |
| rulehub.examples.biology.rasgefgapcycle.ras-gef-gap-cycle | 7 | PASS | 1.523 | 0.008396 | 26.9 | 0.01405 | 0.2727 | 0.0008841 | PASS |
| rulehub.examples.biology.repressilatoroscillator.repressilator-oscillator | 12 | PASS | 0.4607 | 0.008336 | 27.19 | 0.01698 | 0.2623 | 0.001217 | PASS |
| rulehub.examples.biology.retinoicacidsignaling.retinoic-acid-signaling | 8 | PASS | 0.4384 | 0.006408 | 26.22 | 0.01149 | 0.3055 | 0.001202 | PASS |
| rulehub.examples.biology.rhogtpaseactincytoskeleton.rho-gtpase-actin-cytoskeleton | 10 | PASS | 1.399 | 0.02656 | 27.91 | 0.04254 | 0.2516 | 0.001638 | PASS |
| rulehub.examples.biology.shp2phosphataseregulation.shp2-phosphatase-regulation | 7 | PASS | 1.731 | 0.01563 | 27.8 | 0.03024 | 0.3453 | 0.001957 | PASS |
| rulehub.examples.biology.signalamplificationcascade.signal-amplification-cascade | 6 | PASS | 0.4599 | 0.004357 | 31.19 | 0.009945 | 0.2932 | 0.0007413 | PASS |
| rulehub.examples.biology.simpledimerization.simple-dimerization | 3 | PASS | 0.3711 | 0.001758 | 24.67 | 0.003768 | 0.2739 | 0.0006514 | PASS |
| rulehub.examples.biology.sirepidemicmodel.sir-epidemic-model | 3 | PASS | 0.3748 | 0.004557 | 25.74 | 0.01464 | 0.2766 | 0.0008587 | PASS |
| rulehub.examples.biology.smadtgfbetasignaling.smad-tgf-beta-signaling | 8 | PASS | 0.4096 | 0.006237 | 26.43 | 0.01456 | 0.2371 | 0.001007 | PASS |
| rulehub.examples.biology.sonichedgehoggradient.sonic-hedgehog-gradient | 4 | PASS | 1.452 | 0.004665 | 28.25 | 0.009672 | 0.2544 | 0.0008609 | PASS |
| rulehub.examples.biology.stat3mediatedtranscription.stat3-mediated-transcription | 43 | PASS | 2.103 | 0.06627 | 27.36 | 0.1253 | 0.4074 | 0.003554 | PASS |
| rulehub.examples.biology.stressresponseadaptation.stress-response-adaptation | 4 | PASS | 0.3658 | 0.002213 | 26.21 | 0.005188 | 0.2198 | 0.0005804 | PASS |
| rulehub.examples.biology.synapticplasticityltp.synaptic-plasticity-ltp | 10 | PASS | 0.4521 | 0.01886 | 31.74 | 0.03237 | 0.2244 | 0.001381 | PASS |
| rulehub.examples.biology.tcellactivation.t-cell-activation | 4 | PASS | 0.4183 | 0.005997 | 32.37 | 0.01353 | 0.3103 | 0.001402 | PASS |
| rulehub.examples.biology.tlr3dsrnasensing.tlr3-dsrna-sensing | 33 | PASS | 3.315 | 0.1473 | 27.09 | 0.3456 | 0.8984 | 0.005303 | PASS |
| rulehub.examples.biology.tnfinducedapoptosis.tnf-induced-apoptosis | 10 | PASS | 0.4713 | 0.009474 | 26.18 | 0.01876 | 0.3185 | 0.001532 | PASS |
| rulehub.examples.biology.twocomponentsystem.two-component-system | 5 | PASS | 0.3854 | 0.004241 | 25.99 | 0.01032 | 0.2419 | 0.0008334 | PASS |
| rulehub.examples.biology.vegfangiogenesis.vegf-angiogenesis | 21 | PASS | 2.335 | 0.07526 | 28.23 | 0.1177 | 0.3221 | 0.003624 | PASS |
| rulehub.examples.biology.viralsensinginnateimmunity.viral-sensing-innate-immunity | 10 | PASS | 0.4696 | 0.006853 | 27.42 | 0.01423 | 0.324 | 0.001202 | PASS |
| rulehub.examples.biology.wntbetacateninsignaling.wnt-beta-catenin-signaling | 32 | PASS | 0.9727 | 0.1627 | 27.51 | 0.2082 | 0.4442 | 0.005807 | PASS |
| rulehub.examples.biology.woundhealingpdgfsignaling.wound-healing-pdgf-signaling | 8 | PASS | 0.4389 | 0.006395 | 26.36 | 0.01408 | 0.3032 | 0.001099 | PASS |
| rulehub.examples.compartments.compartmentendocytosis.compartment_endocytosis | 5 | PASS | 0.4097 | 0.004526 | 27.11 | 0.009786 | 0.2964 | 0.0007077 | PASS |
| rulehub.examples.compartments.compartmentmembranebound.compartment_membrane_bound | 3 | PASS | 0.3745 | 0.001853 | 26.57 | 0.003895 | 0.2844 | 0.0005114 | PASS |
| rulehub.examples.compartments.compartmentnestedtransport.compartment_nested_transport | 3 | PASS | 0.3251 | 0.003081 | 26.06 | 0.007332 | 0.2754 | 0.000686 | PASS |
| rulehub.examples.compartments.compartmentnucleartransport.compartment_nuclear_transport | 2 | PASS | 0.3106 | 0.003742 | 25.86 | 0.007067 | 0.2679 | 0.001234 | PASS |
| rulehub.examples.compartments.compartmentorganelleexchange.compartment_organelle_exchange | 3 | PASS | 0.3661 | 0.002134 | 26.19 | 0.005288 | 0.2784 | 0.0005176 | PASS |
| rulehub.examples.cs.csdiffiehellman.cs_diffie_hellman | 6 | PASS | 1.397 | 0.006466 | 36.05 | 0.008295 | 0.3127 | 0.001277 | PASS |
| rulehub.examples.cs.cshashfunction.cs_hash_function | 9 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for this model: it has no analytic sensitivity right-h) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.examples.cs.cshuffman.cs_huffman | 7 | PASS | 0.4087 | 0.005002 | 26.51 | 0.01239 | 0.2938 | 0.0008895 | PASS |
| rulehub.examples.cs.csmontecarlopi.cs_monte_carlo_pi | 2 | PASS | 1.407 | 0.0006677 | 28 | 0.001561 | 0.2853 | 0.0003247 | PASS |
| rulehub.examples.cs.cspagerank.cs_pagerank | 4 | PASS | 1.435 | 0.002397 | 27.46 | 0.005397 | 0.231 | 0.0005038 | PASS |
| rulehub.examples.cs.cspidcontroller.cs_pid_controller | 5 | PASS | 1.543 | 9.256 | 34.76 | 0.02435 | 0.2138 | 0.001458 | PASS |
| rulehub.examples.ecology.ecocoevolutionhostparasite.eco_coevolution_host_parasite | 6 | DIFF: bngsim wrong (third engine run_network_fd (sensitivities), tight tolerance (trajectories), tight tolerance (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| rulehub.examples.ecology.ecolotkavolterragrid.eco_lotka_volterra_grid | 4 | PASS | 0.3565 | 0.01806 | 27.02 | 0.03828 | 0.2332 | 0.002977 | PASS |
| rulehub.examples.ecology.ecorockpaperscissorsspatial.eco_rock_paper_scissors_spatial | 3 | PASS | 0.3801 | 0.001588 | 30.56 | 0.004131 | 0.2912 | 0.000809 | PASS |
| rulehub.examples.energy.energyallosterymwc.energy_allostery_mwc | 7 | PASS | 2.236 | 0.01582 | 33.11 | 0.03564 | 0.3318 | 0.00184 | PASS |
| rulehub.examples.energy.energycatalysismm.energy_catalysis_mm | 4 | PASS | 2.003 | 0.01669 | 30.92 | 0.03564 | 0.3507 | 0.001824 | PASS |
| rulehub.examples.energy.energycooperativityadh.energy_cooperativity_adh | 4 | PASS | 1.572 | 0.004626 | 29.81 | 0.008741 | 0.2328 | 0.0007835 | PASS |
| rulehub.examples.energy.energylinearchain.energy_linear_chain | 3 | PASS | 1.374 | 0.001819 | 25.78 | 0.004102 | 0.2334 | 0.0004548 | PASS |
| rulehub.examples.energy.energytransportpump.energy_transport_pump | 6 | PASS | 1.626 | 0.005982 | 32.77 | 0.01333 | 0.237 | 0.0006163 | PASS |
| rulehub.examples.feature-demos.featurefunctionalratesvolume.feature_functional_rates_volume | 3 | PASS | 0.3575 | 0.003688 | 25.43 | 0.008269 | 0.277 | 0.001329 | PASS |
| rulehub.examples.feature-demos.featureglobalfunctionsscan.feature_global_functions_scan | 2 | PASS | 1.365 | 0.002578 | 26.78 | 0.007673 | 0.2442 | 0.0005651 | PASS |
| rulehub.examples.feature-demos.featuresymmetryfactorscyclic.feature_symmetry_factors_cyclic | 3 | PASS | 0.402 | 0.004385 | 25.29 | 0.008769 | 0.2914 | 0.001276 | PASS |
| rulehub.examples.feature-demos.featuresynthesisdegradationss.feature_synthesis_degradation_ss | 1 | PASS | 0.4007 | 0.00106 | 26.33 | 0.002303 | 0.2766 | 0.0004204 | PASS |
| rulehub.examples.generative.gmraymarcher.gm_ray_marcher | 12 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| rulehub.examples.genetics.geneticbistabilityenergy.genetic_bistability_energy | 12 | PASS | 2.347 | 0.01504 | 28.08 | 0.03665 | 0.189 | 0.001672 | PASS |
| rulehub.examples.genetics.geneticdnareplicationstochastic.genetic_dna_replication_stochastic | 3 | PASS | 0.3654 | 0.004649 | 25.07 | 0.01004 | 0.2762 | 0.001342 | PASS |
| rulehub.examples.genetics.geneticgoodwinoscillator.genetic_goodwin_oscillator | 5 | PASS | 0.433 | 0.009243 | 26.43 | 0.02074 | 0.3081 | 0.0012 | PASS |
| rulehub.examples.genetics.genetictranslationkinetics.genetic_translation_kinetics | 6 | PASS | 0.4162 | 0.00994 | 27.25 | 0.01837 | 0.297 | 0.001352 | PASS |
| rulehub.examples.genetics.geneticturingpattern1d.genetic_turing_pattern_1d | 8 | PASS | 1.296 | 0.02581 | 25.08 | 0.0553 | 0.245 | 0.001681 | PASS |
| rulehub.examples.meta.metaformalgametheory.meta_formal_game_theory | 2 | PASS | 1.582 | 0.001107 | 29.2 | 0.002096 | 0.3062 | 0.0003431 | PASS |
| rulehub.examples.meta.metaformalmolecularclock.meta_formal_molecular_clock | 4 | PASS | 0.3092 | 0.00372 | 24.17 | 0.01298 | 0.2345 | 0.0008552 | PASS |
| rulehub.examples.meta.metaformalpetrinet.meta_formal_petri_net | 4 | PASS | 0.3359 | 0.002841 | 26.6 | 0.007014 | 0.2828 | 0.0009276 | PASS |
| rulehub.examples.meta.mtarithmeticcompiler.mt_arithmetic_compiler | 5 | PASS | 1.534 | 0.003469 | 40.43 | 0.003938 | 0.3198 | 0.0008815 | PASS |
| rulehub.examples.meta.mtbnglinterpreter.mt_bngl_interpreter | 3 | PASS | 1.262 | 0.001355 | 31.57 | 0.002672 | 0.289 | 0.0006028 | PASS |
| rulehub.examples.meta.mtmusicsequencer.mt_music_sequencer | 9 | UNSUPPORTED (amici, bngsim: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.examples.meta.mtpascaltriangle.mt_pascal_triangle | 15 | PASS | 0.403 | 0.003765 | 31.44 | 0.00794 | 0.2524 | 0.00205 | PASS |
| rulehub.examples.meta.mtquine.mt_quine | 4 | PASS | 1.658 | 0.001601 | 32.98 | 0.003306 | 0.3039 | 0.0004494 | PASS |
| rulehub.examples.ml.mlgradientdescent.ml_gradient_descent | 5 | TIMEOUT (bngsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: first solve)) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| rulehub.examples.ml.mlhopfield.ml_hopfield | 3 | PASS | 2.656 | 0.01661 | 32.84 | 0.01579 | 0.4599 | 0.001738 | PASS |
| rulehub.examples.ml.mlkmeans.ml_kmeans | 4 | PASS | 16 | 0.01576 | 31.18 | 0.001564 | 8.696 | 0.0009686 | PASS |
| rulehub.examples.ml.mlqlearning.ml_q_learning | 5 | UNSUPPORTED (amici, bngsim: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.examples.ml.mlsvm.ml_svm | 3 | PASS | 3.858 | 0.005386 | 34.91 | 0.0009176 | 1.297 | 0.0006506 | PASS |
| rulehub.examples.ml.nnxor.nn_xor | 15 | UNSUPPORTED (amici, bngsim: RuntimeError: AMICI simulation failed with status -99) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.examples.physics.phlorenzattractor.ph_lorenz_attractor | 3 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.examples.physics.phnbodygravity.ph_nbody_gravity | 6 | PASS | 1.925 | 0.02157 | 36.19 | 0.02808 | 0.3786 | 0.002743 | PASS |
| rulehub.examples.physics.phschrodinger.ph_schrodinger | 10 | PASS | 2.869 | 0.03691 | 35.86 | 0.06382 | 0.4273 | 0.007571 | PASS |
| rulehub.examples.physics.phwaveequation.ph_wave_equation__patched | 10 | DIFF: amici wrong (third engine run_network (trajectories), third engine run_network_fd (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| rulehub.examples.processes.processautophagyflux.process_autophagy_flux | 5 | PASS | 1.416 | 0.00362 | 29.4 | 0.01131 | 0.319 | 0.0006783 | PASS |
| rulehub.examples.processes.processcelladhesionstrength.process_cell_adhesion_strength | 6 | PASS | 0.5145 | 0.004888 | 27.68 | 0.008149 | 0.3424 | 0.0009744 | PASS |
| rulehub.examples.processes.processkineticproofreadingtcr.process_kinetic_proofreading_tcr | 9 | PASS | 0.4552 | 0.007262 | 23.4 | 0.01544 | 0.2148 | 0.001169 | PASS |
| rulehub.examples.processes.processquorumsensingswitch.process_quorum_sensing_switch | 7 | PASS | 0.4385 | 0.009306 | 25.95 | 0.02004 | 0.2324 | 0.0009971 | PASS |
| rulehub.examples.signal-processing.spfouriersynthesizer.sp_fourier_synthesizer | 7 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| rulehub.examples.signal-processing.spimageconvolution.sp_image_convolution | 35 | PASS | 1.716 | 0.009084 | 33.32 | 0.006275 | 0.3766 | 0.002742 | PASS |
| rulehub.examples.signal-processing.spkalmanfilter.sp_kalman_filter | 6 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for this model: it has no analytic sensitivity right-h) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.examples.synbio.synbiobandpassfilter.synbio_band_pass_filter | 4 | PASS | 0.3712 | 0.004866 | 33.28 | 0.01026 | 0.1859 | 0.0006878 | PASS |
| rulehub.examples.synbio.synbiocountermolecular.synbio_counter_molecular | 5 | PASS | 0.405 | 0.001699 | 24.89 | 0.004699 | 0.2918 | 0.0007654 | PASS |
| rulehub.examples.synbio.synbioedgedetector.synbio_edge_detector | 3 | PASS | 0.3129 | 0.001034 | 31.52 | 0.001708 | 0.2713 | 0.0005026 | PASS |
| rulehub.examples.synbio.synbiologicgatesenzymatic.synbio_logic_gates_enzymatic | 7 | PASS | 0.4132 | 0.001019 | 27.9 | 0.003572 | 0.2963 | 0.0003685 | PASS |
| rulehub.examples.synbio.synbiooscillatorsynchronization.synbio_oscillator_synchronization | 5 | PASS | 0.3493 | 0.006033 | 26.43 | 0.01682 | 0.2903 | 0.0009553 | PASS |
| rulehub.examples.wacky.wackyalchemystone.wacky_alchemy_stone | 3 | PASS | 0.2791 | 0.003352 | 27.04 | 0.009644 | 0.2601 | 0.001241 | PASS |
| rulehub.examples.wacky.wackyblackhole.wacky_black_hole | 2 | PASS | 1.518 | 0.005936 | 28.89 | 0.01298 | 0.3469 | 0.001375 | PASS |
| rulehub.examples.wacky.wackybouncingball.wacky_bouncing_ball | 4 | PASS | 0.4133 | 0.00298 | 27.63 | 0.008021 | 0.3063 | 0.0006373 | PASS |
| rulehub.examples.wacky.wackytrafficjamasep.wacky_traffic_jam_asep | 32 | PASS | 0.6778 | 0.009328 | 27.67 | 0.01747 | 0.3872 | 0.001892 | PASS |
| rulehub.examples.wacky.wackyzombieinfection.wacky_zombie_infection | 3 | PASS | 0.423 | 0.007558 | 31.22 | 0.01798 | 0.3675 | 0.00127 | PASS |
| rulehub.published.an2009.an_2009 | 76 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.barua2007.barua_2007 | 149 | PASS | 12.17 | 0.207 | 55.09 | 0.3014 | 5.615 | 0.01282 | PASS |
| rulehub.published.barua2009.barua_2009__patched | 11 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -99 (too much work: it used up its step budget for the whole run, AMIC) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.barua2013.barua_2013__patched | 409 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.baruabcr2012.baruabcr_2012 | 1122 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.blinov2006.blinov_2006 | 356 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.cheemalavagujakstat.cheemalavagu_jak_stat | 53 | PASS | 1.532 | 0.1267 | 32.32 | 0.1763 | 0.5452 | 0.002643 | PASS |
| rulehub.published.dreisigmeyer2008.lac_operon_dreisigmeyer2008 | 3 | PASS | 2.291 | 0.0127 | 28.77 | 0.02147 | 0.3645 | 0.0007482 | PASS |
| rulehub.published.fcerifyn.fceri_fyn | 1281 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.gardner2000.genetic_switch_gardner2000 | 2 | PASS | 1.498 | 0.00503 | 26.78 | 0.01028 | 0.2533 | 0.0007627 | PASS |
| rulehub.published.harmon2017.antigen_pulses_harmon2017 | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.hat2016.hat_2016 | 53 | PASS | 4.223 | 0.1762 | 37.63 | 0.2946 | 0.5604 | 0.007039 | PASS |
| rulehub.published.hlavacek1999.steric_effects_hlavacek1999 | 20 | PASS | 5.27 | 0.07946 | 26.43 | 0.1406 | 1.027 | 0.001552 | PASS |
| rulehub.published.hlavacek2001.kinetic_proofreading_hlavacek2001 | 9 | PASS | 1.439 | 0.005868 | 27.15 | 0.01747 | 0.2753 | 0.0009474 | PASS |
| rulehub.published.hlavacek2018egg.egg | 1 | PASS | 1.221 | 0.001302 | 24.94 | 0.002833 | 0.187 | 0.0004541 | PASS |
| rulehub.published.hlavacek2018elephant.elephant_efa | 1 | PASS | 3 | 0.003428 | 28.58 | 0.009542 | 0.205 | 0.0006005 | PASS |
| rulehub.published.hlavacek2018elephant.elephant_fit | 1 | PASS | 2.699 | 0.003399 | 28.76 | 0.01074 | 0.2757 | 0.0006136 | PASS |
| rulehub.published.hlavacek2018restructuration.after_scaling | 21 | PASS | 1.75 | 0.0175 | 25.61 | 0.05763 | 0.4504 | 0.001787 | PASS |
| rulehub.published.jaruszewiczblonska2023.jaruszewicz-blonska_2023 | 6 | PASS | 1.518 | 0.003033 | 27.49 | 0.009598 | 0.2828 | 0.0005807 | PASS |
| rulehub.published.kocieniewski2012.kocieniewski_2012 | 85 | PASS | 4.456 | 0.09233 | 37.33 | 0.2199 | 2.451 | 0.01263 | PASS |
| rulehub.published.korwek2023.korwek_2023 | 53 | PASS | 2.861 | 0.4839 | 38.02 | 1.317 | 0.437 | 0.005394 | PASS |
| rulehub.published.lang2024.lang_2024 | 73 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.linerk2019.lin_erk_2019 | 34 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.lintcr2019.lin_tcr_2019 | 37 | PASS | 2.627 | 0.08968 | 28.62 | 0.2485 | 0.3866 | 0.004519 | PASS |
| rulehub.published.mitra2019.02-egfr.egfr_ground | 356 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.05-threestep.fit_ade.m1_gen95ind15 | 4 | PASS | 1.358 | 0.001487 | 26.71 | 0.003012 | 0.2849 | 0.0005938 | PASS |
| rulehub.published.mitra2019.05-threestep.fit_de.m1_gen97ind4 | 4 | PASS | 1.332 | 0.003662 | 27.62 | 0.006678 | 0.2828 | 0.001246 | PASS |
| rulehub.published.mitra2019.05-threestep.fit_pso.m1_iter95p18 | 4 | PASS | 1.752 | 0.003843 | 28.69 | 0.006433 | 0.2911 | 0.001304 | PASS |
| rulehub.published.mitra2019.05-threestep.fit_ss.m1_iter74p0h2 | 4 | PASS | 1.389 | 0.003727 | 28.13 | 0.006711 | 0.3 | 0.00125 | PASS |
| rulehub.published.mitra2019.05-threestep.m1_ground | 4 | PASS | 0.3904 | 0.003798 | 29.46 | 0.006299 | 0.2878 | 0.001308 | PASS |
| rulehub.published.mitra2019.06-degranulation.fit_ade.model_tofit_gen157ind72 | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.06-degranulation.fit_de.model_tofit_gen212ind104 | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.06-degranulation.fit_ss.model_tofit_iter137p1h5 | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.06-degranulation.output_mcmc.model_tofit_iter120596run2 | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.06-degranulation.output_pt.model_tofit_iter176262run23 | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.07-egg.fit_ade.egg_gen99ind23 | 1 | PASS | 1.769 | 0.0007088 | 27.59 | 0.001633 | 0.2869 | 0.000312 | PASS |
| rulehub.published.mitra2019.07-egg.fit_de.egg_gen99ind7 | 1 | PASS | 1.808 | 0.0006991 | 30.79 | 0.001657 | 0.2905 | 0.000306 | PASS |
| rulehub.published.mitra2019.07-egg.fit_pso.egg_iter94p25 | 1 | PASS | 1.405 | 0.0006896 | 26.78 | 0.001603 | 0.2146 | 0.0003026 | PASS |
| rulehub.published.mitra2019.07-egg.fit_ss.egg_iter99p7h0 | 1 | PASS | 1.267 | 0.001888 | 26.89 | 0.004317 | 0.2311 | 0.0008128 | PASS |
| rulehub.published.mitra2019.13-receptor.example5_starting_point | 15 | PASS | 2.145 | 0.009039 | 27.78 | 0.01541 | 0.4415 | 0.001039 | PASS |
| rulehub.published.mitra2019.15-igf1r.fit_ade.igf1r_fit_all_gen20ind12 | 27 | PASS | 3.644 | 0.01546 | 27.86 | 0.0361 | 0.3601 | 0.00158 | PASS |
| rulehub.published.mitra2019.15-igf1r.fit_de.igf1r_fit_all_gen19ind47 | 27 | PASS | 3.715 | 0.01486 | 28.47 | 0.03441 | 0.3636 | 0.001627 | PASS |
| rulehub.published.mitra2019.15-igf1r.fit_pso.igf1r_fit_all_iter16p0 | 27 | PASS | 3.939 | 0.01648 | 28.7 | 0.04227 | 0.3725 | 0.001473 | PASS |
| rulehub.published.mitra2019.15-igf1r.fit_ss.igf1r_fit_all_iter6p1h4 | 27 | PASS | 3.555 | 0.01609 | 27.76 | 0.03604 | 0.364 | 0.00173 | PASS |
| rulehub.published.mitra2019.18-mapk.fit_ade.scaff-22_tofit_gen25ind40 | 85 | PASS | 6.023 | 0.09785 | 36.51 | 0.2434 | 2.334 | 0.0152 | PASS |
| rulehub.published.mitra2019.18-mapk.fit_de.scaff-22_tofit_gen11ind20 | 85 | PASS | 6.001 | 0.09993 | 36.42 | 0.2375 | 2.324 | 0.01479 | PASS |
| rulehub.published.mitra2019.18-mapk.fit_pso.scaff-22_tofit_iter17p14 | 85 | PASS | 5.902 | 0.09612 | 35.86 | 0.2472 | 2.404 | 0.01617 | PASS |
| rulehub.published.mitra2019.18-mapk.fit_ss.scaff-22_tofit_iter28p2h5 | 85 | PASS | 5.74 | 0.1024 | 35.16 | 0.2439 | 2.405 | 0.01549 | PASS |
| rulehub.published.mitra2019.18-mapk.scaff-22_ground | 85 | PASS | 4.52 | 0.09797 | 37.58 | 0.2645 | 2.315 | 0.01556 | PASS |
| rulehub.published.mitra2019.19-raf-constraint.fit_ade.rafi_gen1ind9 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.19-raf-constraint.fit_de.rafi_gen3ind25 | 6 | PASS | 2.064 | 0.01195 | 32.05 | 0.1538 | 0.2745 | 0.0009636 | PASS |
| rulehub.published.mitra2019.19-raf-constraint.fit_pso.rafi_iter1p15 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.19-raf-constraint.fit_ss.rafi_iter2p5h1 | 6 | PASS | 2.019 | 0.01184 | 31.56 | 0.1597 | 0.2826 | 0.0009796 | PASS |
| rulehub.published.mitra2019.20-raf-constraint4.fit_ade.rafi_gen7ind22 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.20-raf-constraint4.fit_de.rafi_gen0ind36 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.20-raf-constraint4.fit_pso.rafi_iter4p27 | 6 | PASS | 2.054 | 0.0168 | 31.75 | 0.08015 | 0.2618 | 0.001596 | PASS |
| rulehub.published.mitra2019.20-raf-constraint4.fit_ss.rafi_iter2p0h1 | 6 | PASS | 2.051 | 0.01596 | 30.8 | 0.1228 | 0.2541 | 0.001312 | PASS |
| rulehub.published.mitra2019.24-jnk.fit_ade.jnkmodel_180724_bnf_gen22ind34 | 66 | PASS | 15.44 | 1.948 | 34.87 | 1.734 | 65.67 | 0.01431 | PASS |
| rulehub.published.mitra2019.24-jnk.fit_de.jnkmodel_180724_bnf_gen43ind6 | 66 | PASS | 15.63 | 1.501 | 34.91 | 1.444 | 65.67 | 0.01256 | PASS |
| rulehub.published.mitra2019.24-jnk.fit_pso.jnkmodel_180724_bnf_iter127p71 | 66 | PASS | 15.51 | 1.886 | 35.15 | 1.646 | 65.88 | 0.01456 | PASS |
| rulehub.published.mitra2019.24-jnk.fit_ss.jnkmodel_180724_bnf_iter29p0h4 | 66 | PASS | 15.33 | 1.277 | 35.62 | 1.31 | 65.46 | 0.01162 | PASS |
| rulehub.published.mitra2019.31-elephant.fit_ade.elephant_simplex_iter29_pt43-2 | 1 | PASS | 2.345 | 0.003401 | 24.58 | 0.01112 | 0.1778 | 0.0005918 | PASS |
| rulehub.published.mitra2019.31-elephant.fit_de.elephant_simplex_iter2_pt53-2 | 1 | PASS | 2.548 | 0.005182 | 30.23 | 0.01714 | 0.2124 | 0.0009321 | PASS |
| rulehub.published.mitra2019.31-elephant.fit_pso.elephant_simplex_init0 | 1 | PASS | 2.586 | 0.00536 | 27.31 | 0.01631 | 0.206 | 0.0009212 | PASS |
| rulehub.published.mitra2019.31-elephant.fit_ss.elephant_simplex_init0 | 1 | PASS | 2.97 | 0.003413 | 28.02 | 0.011 | 0.375 | 0.0005978 | PASS |
| rulehub.published.mitra2019likelihood.model_ground | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019rab.rab_mon1ccz1_ox | 38 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019rab.rab_rab5_ox | 38 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019rab.rab_rab7_ox | 38 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019rab.rab_wt | 38 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mukhopadhyay2013.mukhopadhyay_2013 | 53 | PASS | 1.429 | 0.01875 | 28.01 | 0.05478 | 0.5787 | 0.001355 | PASS |
| rulehub.published.ordyan2020.mcamkiicaspike.mcamkii_ca_spike | 375 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| rulehub.published.pekalski2013.pekalski_2013 | 30 | PASS | 1.845 | 0.2211 | 32.78 | 0.5062 | 0.3595 | 0.002828 | PASS |
| rulehub.published.pybionetgen.core.model.model | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.pybionetgen.core.parabolaground.parabola_ground | 1 | PASS | 1.322 | 0.001092 | 27.35 | 0.006152 | 0.2854 | 0.0003628 | PASS |
| rulehub.published.pybionetgen.core.polynomialground.polynomial_ground | 1 | PASS | 1.371 | 0.001171 | 27.52 | 0.007396 | 0.2847 | 0.0003748 | PASS |
| rulehub.published.pybionetgen.core.rafiground.rafi_ground | 6 | PASS | 1.981 | 0.01182 | 31.33 | 0.1907 | 0.2421 | 0.0009636 | PASS |
| rulehub.published.pybionetgen.tests.errnofrees.errnofrees | 7 | PASS | 1.308 | 0.00522 | 25.47 | 0.02051 | 0.2159 | 0.0007697 | PASS |
| rulehub.published.pybionetgen.tests.nofrees.no_frees | 1 | PASS | 1.331 | 0.001207 | 27.27 | 0.0009452 | 0.2781 | 0.0006843 | PASS |
| rulehub.published.pybionetgen.tests.parabola_bngl_files_special_cases_model_check.parabola | 1 | PASS | 1.378 | 0.0008024 | 28.82 | 0.0006355 | 0.3024 | 0.0004621 | PASS |
| rulehub.published.pybionetgen.tests.simpleaddactions.simple_addactions | 7 | PASS | 1.128 | 0.01162 | 25.98 | 0.03547 | 0.2168 | 0.001359 | PASS |
| rulehub.published.pybionetgen.tests.simpleanswer.simple_answer | 7 | PASS | 1.348 | 0.007353 | 25.05 | 0.02869 | 0.2238 | 0.0008018 | PASS |
| rulehub.published.pybionetgen.tests.simplegenonly.simple_genonly | 7 | PASS | 1.533 | 0.01273 | 28.04 | 0.05412 | 0.2922 | 0.001321 | PASS |
| rulehub.published.rulebasedegfrtutorial.rule_based_egfr_tutorial | 106 | PASS | 6.988 | 0.1873 | 43.37 | 0.4117 | 4.028 | 0.01933 | PASS |
| rulehub.published.salazar-cavazos2019.190127_cho_egfr_best-fit | 75 | PASS | 12.8 | 0.2431 | 47 | 1.596 | 5.211 | 0.01011 | PASS |
| rulehub.published.salazar-cavazos2019.190127_cho_egfr_epigen | 75 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.salazar-cavazos2019.190127_cho_egfr_sensitivity | 75 | PASS | 15.82 | 0.3786 | 46.73 | 2.112 | 5.213 | 0.009841 | PASS |
| rulehub.published.salazar-cavazos2019.190127_cho_ha_egfr_l858r | 75 | PASS | 12.83 | 0.3097 | 46.29 | 2.375 | 5.193 | 0.01168 | PASS |
| rulehub.published.salazar-cavazos2019.190127_hela | 75 | PASS | 12.81 | 0.2338 | 45.7 | 0.9422 | 5.286 | 0.009432 | PASS |
| rulehub.published.salazar-cavazos2019.190127_hmec | 75 | PASS | 13.06 | 0.2627 | 48.04 | 0.8874 | 5.29 | 0.01019 | PASS |
| rulehub.published.salazar-cavazos2019.190127_mcf10a | 75 | PASS | 12.66 | 0.2455 | 44.15 | 0.8992 | 5.207 | 0.009734 | PASS |
| rulehub.published.vilar2002b.vilar_2002b | 10 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.vilar2002c.vilar_2002c | 12 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.zhang2021.zhang_2021 | 150 | PASS | 6.222 | 0.8269 | 47.68 | 1.228 | 3.145 | 0.006572 | PASS |
| rulehub.tutorials.caoscillatefunc.caoscillate_func | 4 | PASS | 1.724 | 0.02718 | 31.77 | 0.05553 | 0.2867 | 0.002845 | PASS |
| rulehub.tutorials.caoscillatesat.caoscillate_sat | 4 | PASS | 1.554 | 0.02736 | 30.43 | 0.05834 | 0.2885 | 0.002869 | PASS |
| rulehub.tutorials.egfrnet.egfr_net | 356 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.tutorials.egfrnetred.egfr_net_red | 40 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.tutorials.energyexample1.energy_example1 | 11 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'PI', read once at load for 'vol_CP', which is rea) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.tutorials.example1.example1 | 14 | PASS | 0.6669 | 0.009068 | 26.15 | 0.01272 | 0.3384 | 0.001026 | PASS |
| rulehub.tutorials.general.quasiequilibrium.quasi_equilibrium | 3 | PASS | 0.3765 | 0.00347 | 27.31 | 0.01036 | 0.2848 | 0.0008798 | PASS |
| rulehub.tutorials.localfunc.localfunc | 7 | PASS | 1.406 | 0.002628 | 30.99 | 0.004323 | 0.2601 | 0.0006859 | PASS |
| rulehub.tutorials.motivatingexample.motivating_example | 78 | PASS | 5.774 | 0.4066 | 40.21 | 0.5354 | 1.939 | 0.008506 | PASS |
| rulehub.tutorials.motivatingexamplecbngl.motivating_example_cbngl | 78 | PASS | 3.567 | 0.33 | 45.21 | 0.4544 | 2.071 | 0.008459 | PASS |
| rulehub.tutorials.mwc.mwc | 22 | UNSUPPORTED (amici, bngsim: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.tutorials.nativetutorials.ab.ab | 3 | PASS | 0.3817 | 0.0018 | 27.36 | 0.004033 | 0.2864 | 0.0004984 | PASS |
| rulehub.tutorials.nativetutorials.abc.abc | 3 | PASS | 0.3656 | 0.003532 | 24.62 | 0.008571 | 0.2749 | 0.001219 | PASS |
| rulehub.tutorials.nativetutorials.abcscan.abc_scan | 3 | PASS | 0.3693 | 0.001772 | 26.93 | 0.002571 | 0.2883 | 0.000538 | PASS |
| rulehub.tutorials.nativetutorials.abp.abp | 4 | PASS | 1.375 | 0.007552 | 30.44 | 0.02423 | 0.2967 | 0.001605 | PASS |
| rulehub.tutorials.nativetutorials.abpapprox.abp_approx | 3 | PASS | 1.446 | 0.002775 | 32.2 | 0.01421 | 0.2054 | 0.0006178 | PASS |
| rulehub.tutorials.nativetutorials.bab.bab | 4 | PASS | 0.4182 | 0.004039 | 27.67 | 0.00976 | 0.31 | 0.0009371 | PASS |
| rulehub.tutorials.nativetutorials.babcoop.bab_coop | 4 | PASS | 1.365 | 0.002837 | 27.45 | 0.007465 | 0.2944 | 0.0006269 | PASS |
| rulehub.tutorials.nativetutorials.babscan.bab_scan | 4 | PASS | 0.3408 | 0.006409 | 27.69 | 0.008753 | 0.23 | 0.001452 | PASS |
| rulehub.tutorials.nativetutorials.birthdeath.birth-death | 1 | PASS | 0.3375 | 0.001389 | 25.51 | 0.004608 | 0.2606 | 0.0005343 | PASS |
| rulehub.tutorials.nativetutorials.complexdegradation.complexdegradation | 6 | PASS | 0.3056 | 0.00815 | 20.04 | 0.01286 | 0.2627 | 0.001833 | PASS |
| rulehub.tutorials.nativetutorials.egfrsimple.egfr_simple | 22 | PASS | 2.464 | 0.007864 | 27.73 | 0.01231 | 0.3488 | 0.001102 | PASS |
| rulehub.tutorials.nativetutorials.fceriji.fceri_ji | 354 | PASS | 34.48 | 1.007 | 248.8 | 3.177 | 17.09 | 0.1288 | PASS |
| rulehub.tutorials.nativetutorials.fceriviz.fceri_viz | 257 | PASS | 26.08 | 0.9823 | 245.5 | 2.771 | 12.12 | 0.07057 | PASS |
| rulehub.tutorials.nativetutorials.gk.gk | 2 | PASS | 1.475 | 0.004309 | 28.91 | 0.01213 | 0.3064 | 0.001491 | PASS |
| rulehub.tutorials.nativetutorials.lisman.lisman | 4 | PASS | 1.738 | 0.004578 | 27.35 | 0.01104 | 0.3214 | 0.001007 | PASS |
| rulehub.tutorials.nativetutorials.lismanbifurcate.lisman_bifurcate | 4 | PASS | 0.4058 | 0.002565 | 26.14 | 0.00377 | 0.2936 | 0.0006207 | PASS |
| rulehub.tutorials.nativetutorials.lr.lr | 3 | PASS | 1.379 | 0.002279 | 28.11 | 0.007326 | 0.2848 | 0.0004851 | PASS |
| rulehub.tutorials.nativetutorials.lrcomp.lr_comp | 3 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'Vcell', read once at load for 'Vec', which is rea) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.tutorials.nativetutorials.lrr.lrr | 4 | PASS | 1.473 | 0.0048 | 27.63 | 0.01216 | 0.2273 | 0.0006881 | PASS |
| rulehub.tutorials.nativetutorials.lrrcomp.lrr_comp | 4 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'Vcell', read once at load for 'Vec', which is rea) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.tutorials.nativetutorials.lv.lv | 2 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.tutorials.nativetutorials.lvcomp.lv_comp | 2 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.tutorials.nativetutorials.organelletransport.organelle_transport | 11 | PASS | 1.469 | 0.01004 | 26.92 | 0.02219 | 0.2633 | 0.001197 | PASS |
| rulehub.tutorials.nativetutorials.organelletransportstruct.organelle_transport_struct | 11 | PASS | 1.391 | 0.009961 | 27.27 | 0.02191 | 0.2507 | 0.001191 | PASS |
| rulehub.tutorials.nativetutorials.sir.sir | 3 | PASS | 1.403 | 0.004395 | 32.24 | 0.008516 | 0.2925 | 0.00107 | PASS |
| rulehub.tutorials.nativetutorials.toggle.toggle | 2 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.tutorials.nativetutorials.visualize.visualize | 15 | PASS | 0.5715 | 0.01361 | 19.93 | 0.01836 | 0.2814 | 0.001682 | PASS |
| rulehub.tutorials.nfkb.nfkb | 22 | PASS |  |  |  |  | 0.5618 | 0.004592 | PASS |
| rulehub.tutorials.nfkbillustratingprotocols.nfkb_illustrating_protocols | 22 | PASS |  |  |  |  | 0.4933 | 0.002641 | PASS |
| rulehub.tutorials.simplesystem.simple_system | 4 | PASS | 0.5172 | 0.005426 | 28.96 | 0.01032 | 0.3988 | 0.001317 | PASS |
| rulehub.tutorials.testangsynthesissimple.test_ang_synthesis_simple | 5 | PASS | 0.3761 | 0.001209 | 32.18 | 0.001676 | 0.3018 | 0.0006668 | PASS |
| rulehub.tutorials.testmratio.test_mratio | 3 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| rulehub.tutorials.testsat.test_sat | 3 | PASS | 1.396 | 0.005067 | 31.78 | 0.008106 | 0.2947 | 0.001586 | PASS |
| rulehub.tutorials.testsynthesiscbnglsimple.test_synthesis_cbngl_simple | 6 | PASS | 0.3732 | 0.001421 | 31.85 | 0.002436 | 0.2799 | 0.0007737 | PASS |
| rulehub.tutorials.testsynthesiscomplexsourcecbngl.test_synthesis_complex_source_cbngl | 8 | PASS | 0.3749 | 0.001516 | 31.58 | 0.002523 | 0.2924 | 0.0008144 | PASS |
| rulehub.tutorials.univsynth.univ_synth | 9 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'volEC', read once at load for the volume factor B) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulemonkey.tests.cpp.negative_rate_clamp_model | 2 | PASS | 1.353 | 0.001676 | 27.32 | 0.003308 | 0.2985 | 0.0006643 | PASS |
| rulemonkey.tests.models.nfsim_basicmodels.v29 | 1 | PASS | 0.329 | 0.001715 | 26.76 | 0.002913 | 0.2729 | 0.0006922 | PASS |
| rulemonkey.tests.models.nfsim_basicmodels.v30 | 2 | PASS | 0.2309 | 0.001286 | 28.32 | 0.002198 | 0.2036 | 0.0005631 | PASS |
| rulemonkey.tests.models.nfsim_basicmodels.v32 | 3 | PASS | 0.3532 | 0.001555 | 32.9 | 0.003213 | 0.2729 | 0.0006743 | PASS |

Structure not shown on 18 of 585 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

