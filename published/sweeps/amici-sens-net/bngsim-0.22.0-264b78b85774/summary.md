## amici-sens-net: BNGsim vs AMICI: full forward sensitivities on SBML exported from BNG .net

585 of 585 models have a correctness result: BAD_TEST 4, DIFF 3, PASS 472, REFERENCE_FAILED 97, UNSUPPORTED 9.
DIFF attributions by the sweep's checks: attributed: amici 2, attributed: bngsim 1.
Timed where both agreed: 468 models.
- other/bngsim warm solve, geometric mean 2.17 (95% CI 2.09-2.26; 468 models)
- other/bngsim pre-simulation, geometric mean 20.6 (95% CI 19-22.3; 463 models; 5 left out, whose compile came from a stored build, measured where it was built)
- other_ode/bngsim_ode warm solve, geometric mean 1.44 (95% CI 1.38-1.51; 468 models)

| model | species | finding | bngsim pre-sim s | bngsim solve s | other pre-sim s | other solve s | bngsim_ode pre-sim s | bngsim_ode solve s | timing |
|---|---:|---|---:|---:|---:|---:|---:|---:|---|
| bngl_models.my_models.nf.bug_states_break_rb_plotting | 6 | PASS | 1.383 | 0.002669 | 27.4 | 0.004063 | 0.3024 | 0.0006602 | PASS |
| bngl_models.my_models.ode.4var_model | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -12) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.4var_model_with_fdc | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.a_plus_b_2 | 9 | PASS | 1.36 | 0.00518 | 28.25 | 0.009897 | 0.2718 | 0.001481 | PASS |
| bngl_models.my_models.ode.actcells_v11b | 11 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -3) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.after_bunching | 97 | PASS | 14.29 | 0.1109 | 51.67 | 0.4513 | 7.613 | 0.01425 | PASS |
| bngl_models.my_models.ode.after_decoupling | 6 | PASS | 1.488 | 0.004007 | 26.56 | 0.007613 | 0.2246 | 0.001013 | PASS |
| bngl_models.my_models.ode.after_scaling_test | 21 | PASS | 1.975 | 0.01807 | 27.58 | 0.0584 | 0.4767 | 0.001918 | PASS |
| bngl_models.my_models.ode.air_travel_model | 6 | PASS | 0.4357 | 0.007586 | 27.09 | 0.01389 | 0.318 | 0.001319 | PASS |
| bngl_models.my_models.ode.all_data_v3_scatter_search | 9 | PASS | 2.029 | 0.0558 | 43.12 | 0.1348 | 0.4518 | 0.005767 | PASS |
| bngl_models.my_models.ode.ampk_assembly_v1 | 47 | PASS | 3.153 | 0.02667 | 29.34 | 0.06076 | 0.6358 | 0.00232 | PASS |
| bngl_models.my_models.ode.asymp | 3 | PASS | 1.444 | 0.001183 | 218.3 | 0.003766 | 0.2624 | 0.000633 | PASS |
| bngl_models.my_models.ode.atg_activation_v1 | 9 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.atg_activation_v2 | 14 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.atg_model_v12 | 9 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.atg_model_v14 | 9 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.atg_model_v16 | 4 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.atg_model_v2 | 185 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.atg_model_v7 | 4 | PASS | 3.793 | 0.01608 | 422.2 | 0.03436 | 0.3817 | 0.0008707 | PASS |
| bngl_models.my_models.ode.atg_update_mtorc1_assembly_more_complete_scheme | 10 | PASS | 1.601 | 0.008874 | 28.95 | 0.01807 | 0.3235 | 0.00121 | PASS |
| bngl_models.my_models.ode.atg_update_mtorc1_assembly_v1 | 14 | PASS | 1.815 | 0.01142 | 27.36 | 0.04117 | 0.4281 | 0.002 | PASS |
| bngl_models.my_models.ode.avdyn | 4 | PASS | 1.472 | 0.005432 | 32.37 | 0.01163 | 0.2449 | 0.000842 | PASS |
| bngl_models.my_models.ode.avdyn2_ok | 5 | PASS | 1.512 | 0.008842 | 31.78 | 0.01892 | 0.2909 | 0.0009419 | PASS |
| bngl_models.my_models.ode.avdyn4 | 3 | PASS | 1.574 | 0.007282 | 28.21 | 0.01474 | 0.2834 | 0.0008003 | PASS |
| bngl_models.my_models.ode.avdyn6 | 3 | PASS | 1.563 | 0.005313 | 30.83 | 0.01265 | 0.2725 | 0.000885 | PASS |
| bngl_models.my_models.ode.basal_egfr_signaling_hela_s3 | 355 | PASS | 55.68 | 1.762 | 644.7 | 5.625 | 19.13 | 0.1829 | PASS |
| bngl_models.my_models.ode.basal_receptor_signaling | 355 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.before_bunching | 593 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.before_decoupling | 8 | PASS | 0.4684 | 0.003778 | 26.42 | 0.006375 | 0.2645 | 0.0008335 | PASS |
| bngl_models.my_models.ode.before_scaling | 31 | PASS | 2.38 | 0.0288 | 29.1 | 0.1081 | 0.4118 | 0.002688 | PASS |
| bngl_models.my_models.ode.bergpurcell_v2 | 3 | PASS | 1.755 | 0.002462 | 26.38 | 0.005579 | 0.2602 | 0.0005422 | PASS |
| bngl_models.my_models.ode.bergpurcell_v3 | 4 | PASS | 2.042 | 0.003406 | 26.72 | 0.006149 | 0.3398 | 0.0006559 | PASS |
| bngl_models.my_models.ode.bergpurcell_v4 | 4 | PASS | 2.017 | 0.005799 | 28.25 | 0.01186 | 0.3824 | 0.001031 | PASS |
| bngl_models.my_models.ode.bertalanffy | 2 | PASS | 1.761 | 0.00528 | 28.42 | 0.01025 | 0.2748 | 0.001595 | PASS |
| bngl_models.my_models.ode.binding_dnp_bsa | 17 | PASS | 0.9797 | 0.005803 | 27.95 | 0.01514 | 0.7351 | 0.001823 | PASS |
| bngl_models.my_models.ode.bngl_book_testing | 3 | PASS | 0.3108 | 0.002005 | 24.79 | 0.003748 | 0.2673 | 0.00105 | PASS |
| bngl_models.my_models.ode.bogdan_1 | 1 | PASS | 0.8736 | 0.005378 | 28.06 | 0.009709 | 0.2668 | 0.001131 | PASS |
| bngl_models.my_models.ode.boris_model2_check_v1 | 1 | PASS | 1.681 | 0.002612 | 28.76 | 0.01513 | 0.2545 | 0.0009487 | PASS |
| bngl_models.my_models.ode.boris_model3_check_v1 | 2 | PASS |  |  |  |  | 0.3654 | 0.001297 | PASS |
| bngl_models.my_models.ode.bp | 8 | PASS | 2.42 | 0.005684 | 27.72 | 0.01049 | 0.3289 | 0.0008378 | PASS |
| bngl_models.my_models.ode.bp_dct | 6 | PASS | 1.884 | 0.003246 | 28.12 | 0.006279 | 0.3084 | 0.0007102 | PASS |
| bngl_models.my_models.ode.bp_theory_dct | 10 | PASS | 2.379 | 0.007287 | 32.66 | 0.01854 | 0.341 | 0.001011 | PASS |
| bngl_models.my_models.ode.calcium2 | 3 | PASS | 1.797 | 0.01643 | 33.04 | 0.03664 | 0.2776 | 0.001717 | PASS |
| bngl_models.my_models.ode.cam_ca_interaction_v1_1 | 3 | PASS | 1.607 | 0.012 | 31.3 | 0.02809 | 0.3001 | 0.001235 | PASS |
| bngl_models.my_models.ode.cam_kras4b_pi3k_v1 | 10 | PASS | 1.484 | 0.008324 | 26.83 | 0.01501 | 0.2825 | 0.001018 | PASS |
| bngl_models.my_models.ode.cam_kras4b_pi3k_v5 | 45 | PASS | 6.795 | 0.5286 | 32.51 | 1.34 | 0.8731 | 0.01229 | PASS |
| bngl_models.my_models.ode.caoscillate_sat_2 | 4 | PASS | 1.491 | 0.02661 | 31.05 | 0.05479 | 0.2899 | 0.003021 | PASS |
| bngl_models.my_models.ode.catalysis | 10 | UNSUPPORTED (amici, bngsim: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| bngl_models.my_models.ode.check_scaling | 10 | PASS | 1.513 | 0.009146 | 27.84 | 0.0264 | 0.3168 | 0.001232 | PASS |
| bngl_models.my_models.ode.compressed_model_hela | 577 | PASS | 61.94 | 0.5091 | 655.9 | 0.9824 | 12.32 | 0.04393 | PASS |
| bngl_models.my_models.ode.compression_v1 | 8 | PASS | 0.438 | 0.005097 | 25.75 | 0.01016 | 0.3106 | 0.0008616 | PASS |
| bngl_models.my_models.ode.continue | 5 | PASS | 0.3675 | 0.001329 | 30.47 | 0.001599 | 0.2897 | 0.0007902 | PASS |
| bngl_models.my_models.ode.corrected_mapk | 34 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.db_3rd_order_energybngl_v1 | 10 | PASS | 2.282 | 0.01721 | 28.5 | 0.02913 | 0.3477 | 0.001083 | PASS |
| bngl_models.my_models.ode.decay | 3 | PASS | 1.314 | 0.002339 | 27.07 | 0.003756 | 0.2576 | 0.001335 | PASS |
| bngl_models.my_models.ode.degradation_test_2 | 11 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.detailed_balance | 5 | PASS | 2.101 | 0.01575 | 30.23 | 0.03985 | 0.2929 | 0.002571 | PASS |
| bngl_models.my_models.ode.df3_assembly_surface | 13 | PASS | 1.71 | 0.07499 | 27.21 | 0.1962 | 0.2966 | 0.004823 | PASS |
| bngl_models.my_models.ode.df3_dissociation | 4 | PASS | 0.3634 | 0.01139 | 26 | 0.05541 | 0.223 | 0.001548 | PASS |
| bngl_models.my_models.ode.dimer_phos2 | 16 | PASS | 1.903 | 0.0125 | 36.61 | 0.01534 | 0.4133 | 0.002582 | PASS |
| bngl_models.my_models.ode.diversity | 8 | PASS | 1.585 | 0.02778 | 30.68 | 0.07095 | 0.2528 | 0.00226 | PASS |
| bngl_models.my_models.ode.double_exp | 4 | PASS | 1.527 | 0.004255 | 28.59 | 0.00983 | 0.3135 | 0.001356 | PASS |
| bngl_models.my_models.ode.eff_val | 10 | PASS | 1.602 | 0.006419 | 28.23 | 0.01699 | 0.3025 | 0.001167 | PASS |
| bngl_models.my_models.ode.eff_val_v4 | 15 | PASS | 2.632 | 0.01799 | 27.76 | 0.03577 | 0.2251 | 0.001459 | PASS |
| bngl_models.my_models.ode.egfr_net_6 | 356 | PASS | 37.9 | 3.928 | 283.7 | 7.447 | 19.32 | 0.1761 | PASS |
| bngl_models.my_models.ode.egfr_net_red_1 | 40 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.egfr_path | 18 | PASS | 0.7108 | 0.01617 | 27.33 | 0.01905 | 0.3812 | 0.0007762 | PASS |
| bngl_models.my_models.ode.egfr_path_1 | 18 | PASS | 0.6708 | 0.0162 | 28.3 | 0.01928 | 0.376 | 0.0007723 | PASS |
| bngl_models.my_models.ode.eid_v2_current_code_params | 26 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.eid_vs_rbm_18feb2022 | 53 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.elephant_9 | 1 | PASS | 2.646 | 0.003203 | 27.99 | 0.01065 | 0.3709 | 0.0007734 | PASS |
| bngl_models.my_models.ode.erlang | 13 | PASS | 0.382 | 0.003944 | 24.35 | 0.007704 | 0.2221 | 0.001806 | PASS |
| bngl_models.my_models.ode.errnofrees | 7 | PASS | 1.683 | 0.008179 | 27.66 | 0.03238 | 0.3462 | 0.001346 | PASS |
| bngl_models.my_models.ode.error_with_too-much-nesting_5 | 2 | PASS | 1.305 | 0.003174 | 26.24 | 0.0154 | 0.2733 | 0.00149 | PASS |
| bngl_models.my_models.ode.example | 19 | PASS | 1.982 | 0.01656 | 27.89 | 0.03637 | 0.3965 | 0.00198 | PASS |
| bngl_models.my_models.ode.examplemodel3 | 156 | PASS | 11.32 | 0.3783 | 63.1 | 1.203 | 9.069 | 0.02935 | PASS |
| bngl_models.my_models.ode.examplemodel4_v6 | 2 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.exclude_test | 3 | PASS | 0.3263 | 0.001926 | 31.2 | 0.006855 | 0.2776 | 0.0008475 | PASS |
| bngl_models.my_models.ode.fceri_ji | 354 | PASS | 34.65 | 2.164 | 261.5 | 6.219 | 17.28 | 0.2931 | PASS |
| bngl_models.my_models.ode.fceri_ji_4 | 354 | PASS | 34.51 | 2.147 | 261.2 | 6.231 | 17.1 | 0.2881 | PASS |
| bngl_models.my_models.ode.fceri_ji_red_3 | 172 | PASS | 9.347 | 0.5209 | 75.94 | 1.358 | 11.23 | 0.05803 | PASS |
| bngl_models.my_models.ode.fdc_acd21_v1 | 19 | PASS | 2.462 | 0.03775 | 33.81 | 0.08489 | 0.4721 | 0.007023 | PASS |
| bngl_models.my_models.ode.filamentation_blue_v1 | 24 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -99 (too much work: it used up its step budget for the whole run, AMIC) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.file | 8 | PASS | 0.4307 | 0.005034 | 25.64 | 0.01064 | 0.2428 | 0.0008775 | PASS |
| bngl_models.my_models.ode.fixedabundance | 15 | PASS | 1.555 | 0.006164 | 33.59 | 0.0135 | 0.3022 | 0.0008701 | PASS |
| bngl_models.my_models.ode.flu_dynamics_v1 | 14 | PASS | 1.5 | 0.01942 | 30.66 | 0.06884 | 0.2687 | 0.001741 | PASS |
| bngl_models.my_models.ode.forward_sens_anal | 4 | PASS | 1.474 | 0.00244 | 26.77 | 0.005965 | 0.2452 | 0.0006868 | PASS |
| bngl_models.my_models.ode.fqual_v1 | 1 | PASS | 0.8852 | 0.001106 | 27.52 | 0.001542 | 0.3639 | 0.0006098 | PASS |
| bngl_models.my_models.ode.full_model_v1 | 19 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.harmonicoscillator | 26 | PASS | 2.269 | 0.01299 | 29.68 | 0.03219 | 0.5493 | 0.002069 | PASS |
| bngl_models.my_models.ode.harmonicoscillator_redo_v1__patched | 27 | PASS | 2.446 | 0.0112 | 28.13 | 0.02633 | 0.3622 | 0.001468 | PASS |
| bngl_models.my_models.ode.haugh2b | 12 | PASS | 1.624 | 0.01318 | 27.44 | 0.01972 | 0.3652 | 0.001573 | PASS |
| bngl_models.my_models.ode.haugh2b_1 | 12 | PASS | 1.914 | 0.00853 | 28.91 | 0.01223 | 0.4503 | 0.001077 | PASS |
| bngl_models.my_models.ode.heise | 5 | PASS | 0.2724 | 0.002202 | 25.44 | 0.003138 | 0.2319 | 0.0007458 | PASS |
| bngl_models.my_models.ode.hiv_v1 | 11 | PASS | 1.576 | 0.009393 | 26.88 | 0.01639 | 0.2876 | 0.002751 | PASS |
| bngl_models.my_models.ode.hiv_v1_1 | 130 | PASS | 15.96 | 0.1405 | 66.97 | 0.5079 | 5.972 | 0.02995 | PASS |
| bngl_models.my_models.ode.hiv_v2 | 22 | PASS | 2.253 | 0.005529 | 26.96 | 0.01837 | 0.3637 | 0.001324 | PASS |
| bngl_models.my_models.ode.homodimerization | 3 | PASS | 1.861 | 0.003616 | 27.5 | 0.009587 | 0.229 | 0.001097 | PASS |
| bngl_models.my_models.ode.ige | 9 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.ige_v3_it_works | 63 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.ige_v3_naturalonly | 36 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.ige_v3_restructonly | 27 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.igf1r_model_v1 | 589 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.immob_compart_v1 | 58 | PASS | 3.767 | 0.1136 | 37.59 | 0.271 | 0.4806 | 0.01502 | PASS |
| bngl_models.my_models.ode.immob_unavailr_v2 | 32 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.immob_unavailr_v4 | 62 | PASS | 4.128 | 0.116 | 42.98 | 0.3316 | 0.5063 | 0.01274 | PASS |
| bngl_models.my_models.ode.immob_unavailr_v6 | 30 | PASS | 2.856 | 0.06819 | 36.66 | 0.1732 | 0.3484 | 0.01021 | PASS |
| bngl_models.my_models.ode.inhibitors | 2 | PASS | 1.212 | 0.0009221 | 25.16 | 0.00122 | 0.2202 | 0.0004404 | PASS |
| bngl_models.my_models.ode.inhibitors_1 | 13 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.inhibitors_v2 | 8 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.issue_198_short | 4 | PASS |  |  |  |  | 0.2505 | 0.001193 | PASS |
| bngl_models.my_models.ode.italymodel_v7 | 29 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.junk | 30 | PASS | 4.122 | 0.04157 | 36.47 | 0.3083 | 0.4105 | 0.003393 | PASS |
| bngl_models.my_models.ode.junk_2 | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.kholodenko_2000 | 8 | PASS | 2.085 | 0.2142 | 28.11 | 0.2946 | 0.3223 | 0.004052 | PASS |
| bngl_models.my_models.ode.kholodenko_2000_wsh | 8 | PASS | 2.058 | 0.04184 | 27.1 | 0.1112 | 0.3336 | 0.001633 | PASS |
| bngl_models.my_models.ode.kinetics_mb1n | 5 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -12) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.kp | 38 | PASS | 2.902 | 0.02391 | 29.6 | 0.08155 | 0.5582 | 0.00253 | PASS |
| bngl_models.my_models.ode.l_plus_r_v2 | 6 | PASS | 1.39 | 0.006485 | 26.82 | 0.03234 | 0.2507 | 0.001048 | PASS |
| bngl_models.my_models.ode.l_plus_r_v3b | 96 | PASS | 8.628 | 0.06762 | 35.59 | 0.2497 | 1.994 | 0.005907 | PASS |
| bngl_models.my_models.ode.length | 8 | PASS | 1.365 | 0.0008471 | 26.69 | 0.001226 | 0.2875 | 0.0004951 | PASS |
| bngl_models.my_models.ode.lifetime | 5 | PASS | 1.266 | 0.002876 | 27.06 | 0.006721 | 0.2391 | 0.000732 | PASS |
| bngl_models.my_models.ode.line_continuation | 3 | PASS | 1.332 | 0.004496 | 27.04 | 0.01192 | 0.2427 | 0.001361 | PASS |
| bngl_models.my_models.ode.linear | 1 | PASS | 0.3121 | 0.0006513 | 27.58 | 0.000338 | 0.2719 | 0.000414 | PASS |
| bngl_models.my_models.ode.localfunc_2 | 3 | PASS | 1.283 | 0.001261 | 27.57 | 0.001837 | 0.2308 | 0.000548 | PASS |
| bngl_models.my_models.ode.localfunc_3 | 6 | PASS | 1.503 | 0.004212 | 28.07 | 0.009759 | 0.2575 | 0.001691 | PASS |
| bngl_models.my_models.ode.lr_binding | 10 | PASS | 2.116 | 0.017 | 28.47 | 0.07149 | 0.3208 | 0.001507 | PASS |
| bngl_models.my_models.ode.lv_1 | 2 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.m15 | 31 | PASS | 5.363 | 0.08651 | 36.85 | 0.187 | 0.4309 | 0.002836 | PASS |
| bngl_models.my_models.ode.m_vs_p_v1 | 18 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.macdonaldpike_29sep2010 | 6 | PASS | 1.558 | 0.004331 | 28.87 | 0.01174 | 0.307 | 0.0006419 | PASS |
| bngl_models.my_models.ode.mapk_v1 | 298 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.mapk_v3 | 298 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.mcmillen_2002 | 4 | PASS | 1.466 | 0.06111 | 25.9 | 0.1268 | 0.2534 | 0.003603 | PASS |
| bngl_models.my_models.ode.meyer | 39 | PASS | 2.985 | 0.06038 | 33.38 | 0.1396 | 0.8168 | 0.002821 | PASS |
| bngl_models.my_models.ode.mi_2nd_demo_v1 | 19 | PASS | 2.075 | 0.02436 | 34.78 | 0.04289 | 0.5844 | 0.006285 | PASS |
| bngl_models.my_models.ode.mi_2nd_demo_v2b | 21 | PASS | 2.449 | 0.07065 | 47.88 | 0.2523 | 0.7745 | 0.02274 | PASS |
| bngl_models.my_models.ode.mi_demo_v2 | 4 | PASS | 1.552 | 0.006967 | 32.1 | 0.01048 | 0.3619 | 0.002837 | PASS |
| bngl_models.my_models.ode.michment | 5 | PASS | 1.507 | 0.004213 | 32.87 | 0.00885 | 0.2565 | 0.001351 | PASS |
| bngl_models.my_models.ode.model | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.model1 | 9 | PASS | 1.561 | 0.006566 | 27.74 | 0.01731 | 0.287 | 0.0009301 | PASS |
| bngl_models.my_models.ode.model_1 | 29 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.model_for_phase2_v12 | 32 | PASS | 2.93 | 0.1034 | 34.67 | 0.3916 | 0.342 | 0.01335 | PASS |
| bngl_models.my_models.ode.model_for_phase2_v2 | 58 | PASS | 4.048 | 0.1095 | 37.84 | 0.3066 | 0.5095 | 0.01162 | PASS |
| bngl_models.my_models.ode.model_nac_phase1_v6 | 8 | PASS | 3.773 | 0.05377 | 38.61 | 0.1584 | 0.3736 | 0.004266 | PASS |
| bngl_models.my_models.ode.model_phase1_svd_v1 | 7 | PASS | 2.09 | 0.02926 | 37.75 | 0.1037 | 0.4426 | 0.00405 | PASS |
| bngl_models.my_models.ode.model_step1_v1 | 10 | PASS | 2.024 | 0.06373 | 34.73 | 0.2021 | 0.2641 | 0.004341 | PASS |
| bngl_models.my_models.ode.model_step2_v1 | 38 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.model_v600e_braf_v4 | 29 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.model_v600e_braf_v5 | 55 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.model_with_activatedcells_pybnf_v8 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.models_b | 94 | PASS | 8.329 | 0.03489 | 36.42 | 0.08589 | 2.033 | 0.003386 | PASS |
| bngl_models.my_models.ode.models_c | 543 | PASS | 83.6 | 0.9117 | 1016 | 2.435 | 17.8 | 0.2063 | PASS |
| bngl_models.my_models.ode.models_c_smallest | 16 | PASS | 2.025 | 0.006436 | 28.49 | 0.01704 | 0.4125 | 0.001155 | PASS |
| bngl_models.my_models.ode.models_f | 148 | PASS | 10.15 | 0.06755 | 48.96 | 0.1985 | 4.547 | 0.007232 | PASS |
| bngl_models.my_models.ode.models_n | 624 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.models_n_smallest | 10 | PASS | 1.692 | 0.004947 | 27.67 | 0.01101 | 0.382 | 0.0009693 | PASS |
| bngl_models.my_models.ode.modified_them_v1_1 | 25 | PASS | 3.044 | 0.02076 | 29.92 | 0.06454 | 0.4971 | 0.001917 | PASS |
| bngl_models.my_models.ode.monobe_plusinh | 8 | PASS | 1.353 | 0.009078 | 31.53 | 0.01628 | 0.2309 | 0.001486 | PASS |
| bngl_models.my_models.ode.motivating_example_2 | 78 | PASS | 5.797 | 0.3901 | 41.11 | 0.5395 | 1.864 | 0.008521 | PASS |
| bngl_models.my_models.ode.motivating_example_cbngl_2 | 78 | PASS | 3.538 | 0.3103 | 40.59 | 0.4599 | 1.912 | 0.008857 | PASS |
| bngl_models.my_models.ode.motor_1 | 4 | PASS | 1.754 | 0.003752 | 25.91 | 0.005563 | 0.2718 | 0.000685 | PASS |
| bngl_models.my_models.ode.mtorc1_assembly_v1 | 9 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.mtorc1_assembly_v2 | 9 | PASS | 1.871 | 0.01131 | 28.3 | 0.03019 | 0.3146 | 0.001312 | PASS |
| bngl_models.my_models.ode.mtorc1_assembly_v3 | 330 | PASS | 50.97 | 1.295 | 719.9 | 7.731 | 10.93 | 0.1302 | PASS |
| bngl_models.my_models.ode.multi_bonds | 5 | PASS | 1.424 | 0.004259 | 28.28 | 0.01081 | 0.2964 | 0.001139 | PASS |
| bngl_models.my_models.ode.multiple_bonds_per_site | 5 | PASS | 1.409 | 0.002246 | 26.3 | 0.004756 | 0.2204 | 0.0007588 | PASS |
| bngl_models.my_models.ode.mwc | 22 | UNSUPPORTED (amici, bngsim: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| bngl_models.my_models.ode.mwc_v1 | 11 | PASS | 2.62 | 0.01802 | 27.83 | 0.04327 | 0.2168 | 0.001876 | PASS |
| bngl_models.my_models.ode.normal | 2 | PASS | 1.575 | 0.002223 | 26.74 | 0.005697 | 0.2574 | 0.0007164 | PASS |
| bngl_models.my_models.ode.nsrr_no | 21 | PASS | 2.133 | 0.006937 | 28.36 | 0.03157 | 0.4468 | 0.002223 | PASS |
| bngl_models.my_models.ode.ode_model | 6 | PASS | 2.273 | 0.009567 | 29.36 | 0.01839 | 0.2809 | 0.001633 | PASS |
| bngl_models.my_models.ode.oscillator_1 | 2 | PASS | 1.462 | 0.01736 | 27.66 | 0.04021 | 0.2222 | 0.003611 | PASS |
| bngl_models.my_models.ode.pattern_counting | 58 | PASS | 4.438 | 0.01106 | 29.57 | 0.04967 | 1.566 | 0.002616 | PASS |
| bngl_models.my_models.ode.pattern_test | 7 | PASS | 1.15 | 0.001677 | 28.05 | 0.0006785 | 0.2416 | 0.001123 | PASS |
| bngl_models.my_models.ode.pbpk_v1 | 4 | PASS | 1.672 | 0.00418 | 29.51 | 0.009107 | 0.2425 | 0.001127 | PASS |
| bngl_models.my_models.ode.pbpk_v2 | 7 | PASS | 1.699 | 0.04218 | 30.2 | 0.08176 | 0.2569 | 0.004838 | PASS |
| bngl_models.my_models.ode.person_v1 | 30 | PASS | 4.511 | 0.1588 | 36.49 | 0.2412 | 0.6723 | 0.003799 | PASS |
| bngl_models.my_models.ode.poly | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -9) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.poly_net_truncated | 10 | PASS | 1.697 | 0.005795 | 28.25 | 0.01611 | 0.3598 | 0.001265 | PASS |
| bngl_models.my_models.ode.post | 8 | PASS | 1.377 | 0.008114 | 27.33 | 0.03232 | 0.2397 | 0.001327 | PASS |
| bngl_models.my_models.ode.primary_infection_v4 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.primary_infection_withfdcs | 6 | PASS | 1.109 | 0.01488 | 33.19 | 0.06808 | 0.3249 | 0.001439 | PASS |
| bngl_models.my_models.ode.proliferation | 3 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.pt20485 | 46 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.pulses_demo_fixed | 2 | PASS | 1.462 | 0.003004 | 28.29 | 0.01267 | 0.2674 | 0.0006696 | PASS |
| bngl_models.my_models.ode.rab_endosome_dynamics | 15 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.rab_v3 | 11 | PASS | 3.026 | 0.07097 | 31.33 | 0.1483 | 0.2297 | 0.004045 | PASS |
| bngl_models.my_models.ode.rab_v5_4 | 36 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.race | 49 | PASS | 1.911 | 0.01237 | 27.84 | 0.03363 | 0.4 | 0.002031 | PASS |
| bngl_models.my_models.ode.raf_dimerization_only_v1 | 12 | PASS | 1.698 | 0.007527 | 33.85 | 0.01161 | 0.3236 | 0.001089 | PASS |
| bngl_models.my_models.ode.raf_v1 | 7 | PASS | 1.4 | 0.002869 | 28.43 | 0.005884 | 0.3024 | 0.0006967 | PASS |
| bngl_models.my_models.ode.raf_v2 | 16 | PASS | 1.65 | 0.006969 | 27.55 | 0.01573 | 0.2864 | 0.0008361 | PASS |
| bngl_models.my_models.ode.rafi_ground_1 | 6 | PASS | 1.889 | 0.01161 | 29.79 | 0.1926 | 0.2748 | 0.001069 | PASS |
| bngl_models.my_models.ode.rag_ragulator_assembly_v2 | 15 | PASS | 1.67 | 0.01793 | 27.62 | 0.04426 | 0.3607 | 0.001389 | PASS |
| bngl_models.my_models.ode.rag_ragulator_assembly_v4 | 15 | PASS | 1.844 | 0.02622 | 27.33 | 0.04917 | 0.3913 | 0.001795 | PASS |
| bngl_models.my_models.ode.random_synthesis | 16 | PASS | 0.405 | 0.004375 | 26.33 | 0.01601 | 0.2906 | 0.001118 | PASS |
| bngl_models.my_models.ode.rapamycin_v1 | 4 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.ras_bistability_v2 | 31 | PASS | 2.753 | 0.04211 | 33.68 | 0.1 | 0.5121 | 0.002927 | PASS |
| bngl_models.my_models.ode.ras_effectors_v1b | 21 | PASS | 1.997 | 0.00719 | 29.07 | 0.01332 | 0.387 | 0.0007313 | PASS |
| bngl_models.my_models.ode.ras_effectors_v2 | 181 | PASS | 17.17 | 0.2806 | 49.66 | 0.8636 | 4.309 | 0.01268 | PASS |
| bngl_models.my_models.ode.ras_module | 12 | PASS | 2.651 | 0.01822 | 32.73 | 0.03271 | 0.2196 | 0.001288 | PASS |
| bngl_models.my_models.ode.ras_wt_in_vitro | 13 | PASS | 1.64 | 0.009764 | 28.32 | 0.01539 | 0.2793 | 0.00109 | PASS |
| bngl_models.my_models.ode.rasraf_cbngl_ebngl_v3 | 12 | PASS | 3.874 | 0.01545 | 28.24 | 0.02012 | 0.215 | 0.001038 | PASS |
| bngl_models.my_models.ode.rasraf_stdbngl_v3 | 6 | PASS | 1.87 | 0.006052 | 26.92 | 0.01473 | 0.2783 | 0.0007793 | PASS |
| bngl_models.my_models.ode.rassosgdp_v2 | 27 | PASS | 3.972 | 0.03295 | 29.16 | 0.2774 | 0.3927 | 0.003011 | PASS |
| bngl_models.my_models.ode.rassosgdp_v3_copy_fit11 | 27 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.rbm_covid_v2 | 114 | PASS | 4.229 | 0.1389 | 27.82 | 0.3966 | 1.877 | 0.01295 | PASS |
| bngl_models.my_models.ode.rbm_covid_v3 | 182 | PASS | 8.086 | 0.3081 | 40.46 | 0.7673 | 4.619 | 0.02965 | PASS |
| bngl_models.my_models.ode.reduced_igf1r_hela_cell_specific_model | 577 | PASS | 63.16 | 0.4603 | 767.9 | 0.9664 | 12.19 | 0.03712 | PASS |
| bngl_models.my_models.ode.repressilator_3 | 15 | PASS | 1.857 | 0.09443 | 27.87 | 0.1931 | 0.2743 | 0.008057 | PASS |
| bngl_models.my_models.ode.residence_time | 10 | PASS | 1.41 | 0.008675 | 28.26 | 0.01534 | 0.2352 | 0.001363 | PASS |
| bngl_models.my_models.ode.save_human_ige_fceri_binding | 4 | PASS | 2.449 | 0.00183 | 27.27 | 0.003239 | 0.2857 | 0.0005731 | PASS |
| bngl_models.my_models.ode.sayak | 2 | PASS | 1.278 | 0.001846 | 31.35 | 0.007135 | 0.2371 | 0.0007486 | PASS |
| bngl_models.my_models.ode.scaff_22_ground_1 | 85 | PASS | 4.457 | 0.09454 | 34.47 | 0.2637 | 2.386 | 0.01525 | PASS |
| bngl_models.my_models.ode.secant | 3 | PASS | 1.327 | 0.002276 | 25.74 | 0.004904 | 0.246 | 0.0007527 | PASS |
| bngl_models.my_models.ode.secant2 | 3 | PASS | 1.997 | 0.003729 | 28.57 | 0.01009 | 0.2917 | 0.0008345 | PASS |
| bngl_models.my_models.ode.seiar_model_22jun2022 | 5 | PASS | 1.381 | 0.005257 | 27.05 | 0.01732 | 0.2293 | 0.001226 | PASS |
| bngl_models.my_models.ode.seir_ex_v21jun2022 | 4 | PASS | 1.568 | 0.007004 | 28.58 | 0.02202 | 0.3083 | 0.002152 | PASS |
| bngl_models.my_models.ode.sensitivity | 74 | PASS | 2.789 | 0.0383 | 29.18 | 0.1058 | 0.5261 | 0.002976 | PASS |
| bngl_models.my_models.ode.sensitivity_1 | 19 | PASS | 2.117 | 0.01605 | 28.48 | 0.06161 | 0.3812 | 0.001734 | PASS |
| bngl_models.my_models.ode.sensitivity_2ndtry_v0 | 9 | PASS | 1.515 | 0.01138 | 28.8 | 0.02905 | 0.2704 | 0.001574 | PASS |
| bngl_models.my_models.ode.shp2_base_model_2 | 149 | PASS | 11.3 | 0.2226 | 53.86 | 0.371 | 5.676 | 0.01419 | PASS |
| bngl_models.my_models.ode.simple1 | 14 | PASS | 3.563 | 0.01014 | 32.09 | 0.01358 | 0.1918 | 0.001119 | PASS |
| bngl_models.my_models.ode.simple_1 | 5 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.simple_cbngl | 25 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -99 (too much work: it used up its step budget for the whole run, AMIC) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.simple_muliligand_model_ss_1 | 62 | PASS | 3.073 | 0.1385 | 39.11 | 0.4295 | 1.941 | 0.008269 | PASS |
| bngl_models.my_models.ode.simple_syk_tuning_phos | 228 | PASS | 16.66 | 0.6171 | 62.06 | 2.141 | 6.381 | 0.01571 | PASS |
| bngl_models.my_models.ode.simplifications_v1 | 31 | PASS | 1.9 | 0.07445 | 26.95 | 0.1826 | 0.3727 | 0.0036 | PASS |
| bngl_models.my_models.ode.sir_2 | 3 | PASS | 1.292 | 0.003911 | 26.16 | 0.009091 | 0.2195 | 0.00137 | PASS |
| bngl_models.my_models.ode.sir_v4 | 7 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -99) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.sir_v5 | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.sos_with_4_prs_sites | 90 | PASS | 9.836 | 0.115 | 48.84 | 0.4288 | 4.571 | 0.01441 | PASS |
| bngl_models.my_models.ode.specialconstants | 3 | PASS | 1.362 | 0.003928 | 31.99 | 0.01703 | 0.2797 | 0.001701 | PASS |
| bngl_models.my_models.ode.state_change | 3 | PASS | 0.3275 | 0.001406 | 25.1 | 0.002692 | 0.2698 | 0.0006971 | PASS |
| bngl_models.my_models.ode.steric_v1 | 7 | PASS | 1.698 | 0.004324 | 28.94 | 0.01156 | 0.3229 | 0.0007646 | PASS |
| bngl_models.my_models.ode.study | 46 | PASS | 2.477 | 0.02688 | 28.06 | 0.0683 | 0.4236 | 0.002155 | PASS |
| bngl_models.my_models.ode.susan | 195 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.synthesis | 3 | PASS | 1.531 | 0.002317 | 28.11 | 0.001741 | 0.3184 | 0.0005834 | PASS |
| bngl_models.my_models.ode.synthesis_v3 | 5 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.tace_module | 14 | PASS | 1.714 | 0.004447 | 27.6 | 0.0105 | 0.3431 | 0.0007247 | PASS |
| bngl_models.my_models.ode.tc | 1 | PASS | 1.186 | 0.001196 | 26.6 | 0.001637 | 0.2349 | 0.0005486 | PASS |
| bngl_models.my_models.ode.temp | 4 | PASS | 1.684 | 0.00435 | 28.27 | 0.01128 | 0.3181 | 0.0008039 | PASS |
| bngl_models.my_models.ode.test | 42 | PASS | 3.814 | 0.03994 | 31.01 | 0.1251 | 0.7554 | 0.003879 | PASS |
| bngl_models.my_models.ode.test2 | 18 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.test_07feb2018 | 3 | PASS | 1.351 | 0.001297 | 29.48 | 0.002901 | 0.2665 | 0.0005356 | PASS |
| bngl_models.my_models.ode.test_2 | 4 | PASS | 1.441 | 0.006484 | 27.4 | 0.01134 | 0.2299 | 0.001424 | PASS |
| bngl_models.my_models.ode.test_5 | 51 | PASS | 2.448 | 0.0124 | 27.34 | 0.02807 | 0.4182 | 0.001687 | PASS |
| bngl_models.my_models.ode.test_6 | 12 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.test_7 | 1 | PASS | 0.2697 | 0.002218 | 25.3 | 0.002875 | 0.2571 | 0.001147 | PASS |
| bngl_models.my_models.ode.test_ang_synthesis_simple | 5 | PASS | 0.3181 | 0.001781 | 31.04 | 0.002266 | 0.2715 | 0.001132 | PASS |
| bngl_models.my_models.ode.test_bw_reset | 3 | PASS | 1.242 | 0.001928 | 26.48 | 0.003069 | 0.2828 | 0.0006965 | PASS |
| bngl_models.my_models.ode.test_fixed | 3 | PASS | 0.3484 | 0.001111 | 27.4 | 0.001275 | 0.2784 | 0.0006313 | PASS |
| bngl_models.my_models.ode.test_fixed_1 | 12 | PASS | 1.397 | 0.01129 | 30.48 | 0.02335 | 0.2933 | 0.001417 | PASS |
| bngl_models.my_models.ode.test_func | 3 | PASS | 1.567 | 0.04964 | 28.5 | 0.07127 | 0.2456 | 0.007547 | PASS |
| bngl_models.my_models.ode.test_mm | 3 | PASS | 0.3942 | 0.001233 | 39 | 0.001715 | 0.2239 | 0.0005707 | PASS |
| bngl_models.my_models.ode.test_network_gen | 354 | PASS | 34.43 | 2.2 | 260.5 | 6.26 | 17.19 | 0.2913 | PASS |
| bngl_models.my_models.ode.test_paramname | 3 | PASS | 1.267 | 0.001829 | 22.1 | 0.002375 | 0.2135 | 0.0006882 | PASS |
| bngl_models.my_models.ode.test_synthesis_complex | 5 | PASS | 0.3377 | 0.0007086 | 30.77 | 0.0008858 | 0.2768 | 0.0004514 | PASS |
| bngl_models.my_models.ode.test_synthesis_complex_0_cbngl | 6 | PASS | 0.2615 | 0.001186 | 26.35 | 0.00154 | 0.2633 | 0.0007382 | PASS |
| bngl_models.my_models.ode.test_whitespace | 3 | PASS | 1.363 | 0.001888 | 28.13 | 0.003529 | 0.235 | 0.000639 | PASS |
| bngl_models.my_models.ode.them | 9 | PASS | 1.454 | 0.005725 | 27.25 | 0.01232 | 0.303 | 0.000943 | PASS |
| bngl_models.my_models.ode.them_v1 | 9 | PASS | 1.689 | 0.006991 | 27.61 | 0.01552 | 0.3341 | 0.0009442 | PASS |
| bngl_models.my_models.ode.tlmr | 5 | PASS | 0.3137 | 0.003415 | 21.81 | 0.00517 | 0.2691 | 0.0007696 | PASS |
| bngl_models.my_models.ode.toy-jim | 25 | PASS | 1.362 | 0.0131 | 33.27 | 0.01777 | 0.7009 | 0.001355 | PASS |
| bngl_models.my_models.ode.toy-jim_1 | 25 | PASS | 1.418 | 0.013 | 31.74 | 0.01805 | 0.7043 | 0.001376 | PASS |
| bngl_models.my_models.ode.toy-jim_2 | 25 | PASS | 1.364 | 0.01252 | 32.12 | 0.01792 | 0.7038 | 0.001354 | PASS |
| bngl_models.my_models.ode.trafficking_v2 | 4 | PASS | 1.55 | 0.003799 | 25.9 | 0.009314 | 0.2249 | 0.0006964 | PASS |
| bngl_models.my_models.ode.transport_v2 | 2 | PASS | 1.491 | 0.002195 | 27.05 | 0.004171 | 0.2661 | 0.0006315 | PASS |
| bngl_models.my_models.ode.transport_v3 | 3 | PASS | 1.422 | 0.001875 | 31.32 | 0.005486 | 0.2214 | 0.0006011 | PASS |
| bngl_models.my_models.ode.triad_with_drugs | 12 | PASS | 1.727 | 0.01067 | 32.17 | 0.01837 | 0.2482 | 0.0009755 | PASS |
| bngl_models.my_models.ode.v600e_braf_v1 | 11 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.vaccine_v01 | 30 | PASS | 2.477 | 0.07207 | 29.62 | 0.1185 | 0.3051 | 0.004727 | PASS |
| bngl_models.my_models.ode.vdyn | 2 | PASS | 0.3421 | 0.001423 | 26.3 | 0.001816 | 0.2744 | 0.000577 | PASS |
| bngl_models.my_models.ode.waiting_time | 4 | PASS | 1.5 | 0.005721 | 27.21 | 0.01886 | 0.2339 | 0.001372 | PASS |
| bngl_models.my_models.ode.wofsy_goldstein | 6 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'celldens', read once at load for 'vol_EC', which ) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| bngl_models.my_models.ode.x3_2 | 31 | PASS | 2.289 | 0.002918 | 33.11 | 0.005491 | 0.6065 | 0.0005647 | PASS |
| rulehub.examples.biology.aktsignaling.akt-signaling | 20 | PASS | 0.6602 | 0.04792 | 32.9 | 0.07578 | 0.3378 | 0.002714 | PASS |
| rulehub.examples.biology.allostericactivation.allosteric-activation | 19 | PASS | 1.71 | 0.01685 | 27.72 | 0.03846 | 0.3779 | 0.002211 | PASS |
| rulehub.examples.biology.ampksignaling.ampk-signaling | 11 | PASS | 1.446 | 0.02598 | 31.75 | 0.05277 | 0.2778 | 0.001985 | PASS |
| rulehub.examples.biology.apoptosiscascade.apoptosis-cascade | 20 | PASS | 1.978 | 0.0871 | 31.05 | 0.1007 | 0.3412 | 0.003035 | PASS |
| rulehub.examples.biology.autoactivationloop.auto-activation-loop | 6 | PASS | 1.386 | 0.00625 | 30.59 | 0.01334 | 0.2432 | 0.0008298 | PASS |
| rulehub.examples.biology.autophagyregulation.autophagy-regulation | 11 | PASS | 1.566 | 0.03102 | 27.44 | 0.05152 | 0.2892 | 0.00246 | PASS |
| rulehub.examples.biology.bcrsignaling.bcr-signaling | 14 | PASS | 1.913 | 0.05932 | 28.45 | 0.06998 | 0.3118 | 0.002721 | PASS |
| rulehub.examples.biology.betaadrenergicresponse.beta-adrenergic-response | 19 | PASS | 1.984 | 0.003714 | 26.5 | 0.01041 | 0.385 | 0.0005846 | PASS |
| rulehub.examples.biology.bistabletoggleswitch.bistable-toggle-switch | 12 | PASS | 1.441 | 0.01252 | 25.68 | 0.02233 | 0.2666 | 0.001668 | PASS |
| rulehub.examples.biology.bloodcoagulationthrombin.blood-coagulation-thrombin | 15 | PASS | 1.666 | 0.05583 | 30.9 | 0.08069 | 0.3426 | 0.003034 | PASS |
| rulehub.examples.biology.bmpsignaling.bmp-signaling | 19 | PASS | 1.635 | 0.1009 | 28.96 | 0.1437 | 0.3174 | 0.004362 | PASS |
| rulehub.examples.biology.brusselatoroscillator.brusselator-oscillator | 4 | PASS | 1.532 | 0.009934 | 27.68 | 0.01832 | 0.3171 | 0.001009 | PASS |
| rulehub.examples.biology.calcineurinnfatpathway.calcineurin-nfat-pathway | 11 | PASS | 1.423 | 0.037 | 31.74 | 0.06122 | 0.2542 | 0.001976 | PASS |
| rulehub.examples.biology.caspaseactivationloop.caspase-activation-loop | 11 | PASS | 2.146 | 0.06697 | 27.74 | 0.06228 | 0.4054 | 0.002691 | PASS |
| rulehub.examples.biology.cd40signaling.cd40-signaling | 14 | PASS | 1.531 | 0.05953 | 28.38 | 0.09695 | 0.2656 | 0.003417 | PASS |
| rulehub.examples.biology.cellcyclecheckpoint.cell-cycle-checkpoint | 20 | PASS | 2.908 | 0.2431 | 26.67 | 0.1606 | 0.365 | 0.003514 | PASS |
| rulehub.examples.biology.checkpointkinasesignaling.checkpoint-kinase-signaling | 15 | PASS | 2.298 | 0.05806 | 27.45 | 0.06676 | 0.3601 | 0.002308 | PASS |
| rulehub.examples.biology.chemotaxissignaltransduction.chemotaxis-signal-transduction | 13 | PASS | 1.601 | 0.02189 | 28.44 | 0.03939 | 0.2879 | 0.001636 | PASS |
| rulehub.examples.biology.circadianoscillator.circadian-oscillator | 9 | PASS | 0.4569 | 0.05642 | 26.73 | 0.1047 | 0.2568 | 0.003529 | PASS |
| rulehub.examples.biology.clockbmal1genecircuit.clock-bmal1-gene-circuit | 9 | PASS | 1.571 | 0.02523 | 27.5 | 0.05226 | 0.3205 | 0.001708 | PASS |
| rulehub.examples.biology.competitiveenzymeinhibition.competitive-enzyme-inhibition | 8 | PASS | 0.418 | 0.007025 | 26.37 | 0.01754 | 0.3102 | 0.000882 | PASS |
| rulehub.examples.biology.complementactivationcascade.complement-activation-cascade | 14 | PASS | 1.798 | 0.1172 | 29.23 | 0.1355 | 0.2755 | 0.00543 | PASS |
| rulehub.examples.biology.contactinhibitionhippoyap.contact-inhibition-hippo-yap | 13 | PASS | 1.489 | 0.02971 | 26.88 | 0.06463 | 0.3063 | 0.002283 | PASS |
| rulehub.examples.biology.cooperativebinding.cooperative-binding | 11 | PASS | 1.49 | 0.007184 | 28.05 | 0.01695 | 0.3199 | 0.001042 | PASS |
| rulehub.examples.biology.dnadamagerepair.dna-damage-repair | 18 | PASS | 0.4499 | 0.06451 | 25.93 | 0.1007 | 0.2948 | 0.003511 | PASS |
| rulehub.examples.biology.dnamethylationdynamics.dna-methylation-dynamics | 7 | PASS | 1.603 | 0.02249 | 28.27 | 0.04692 | 0.2627 | 0.00194 | PASS |
| rulehub.examples.biology.dr5apoptosissignaling.dr5-apoptosis-signaling | 25 | PASS | 2.282 | 0.05463 | 28.39 | 0.1525 | 0.5518 | 0.002591 | PASS |
| rulehub.examples.biology.dualsitephosphorylation.dual-site-phosphorylation | 10 | PASS | 1.604 | 0.008291 | 31.01 | 0.016 | 0.3115 | 0.001167 | PASS |
| rulehub.examples.biology.e2frbcellcycleswitch.e2f-rb-cell-cycle-switch | 9 | PASS | 1.615 | 0.07512 | 31.54 | 0.09842 | 0.2488 | 0.004044 | PASS |
| rulehub.examples.biology.egfrsignalingpathway.egfr-signaling-pathway | 66 | PASS | 3.23 | 0.1319 | 30.19 | 0.2432 | 1.718 | 0.01116 | PASS |
| rulehub.examples.biology.eif2astressresponse.eif2a-stress-response | 9 | PASS | 0.4273 | 0.03097 | 26.43 | 0.04971 | 0.2484 | 0.0022 | PASS |
| rulehub.examples.biology.endosomalsortingrab.endosomal-sorting-rab | 10 | PASS | 1.651 | 0.019 | 27.51 | 0.03732 | 0.2619 | 0.001851 | PASS |
| rulehub.examples.biology.erknucleartranslocation.erk-nuclear-translocation | 13 | PASS | 1.733 | 0.03439 | 32.85 | 0.05471 | 0.3394 | 0.002338 | PASS |
| rulehub.examples.biology.erstressresponse.er-stress-response | 8 | PASS | 0.4048 | 0.006219 | 28.22 | 0.01306 | 0.2447 | 0.001131 | PASS |
| rulehub.examples.biology.fgfsignalingpathway.fgf-signaling-pathway | 86 | PASS | 4.632 | 0.1169 | 35.22 | 0.3245 | 2.598 | 0.009383 | PASS |
| rulehub.examples.biology.gas6axlsignaling.gas6-axl-signaling | 50 | PASS | 6.899 | 0.4006 | 29.14 | 0.8874 | 3.153 | 0.01579 | PASS |
| rulehub.examples.biology.geneexpressiontoggle.gene-expression-toggle | 4 | PASS | 0.3904 | 0.007194 | 26.69 | 0.01683 | 0.3026 | 0.001846 | PASS |
| rulehub.examples.biology.glioblastomaegfrviiisignaling.glioblastoma-egfrviii-signaling | 10 | PASS | 1.906 | 0.07364 | 27.98 | 0.09631 | 0.3051 | 0.003372 | PASS |
| rulehub.examples.biology.glycolysisbranchpoint.glycolysis-branch-point | 3 | PASS | 0.3439 | 0.003637 | 26.26 | 0.007267 | 0.2813 | 0.001021 | PASS |
| rulehub.examples.biology.gpcrdesensitizationarrestin.gpcr-desensitization-arrestin | 14 | PASS | 1.536 | 0.04468 | 26.99 | 0.09048 | 0.3299 | 0.002823 | PASS |
| rulehub.examples.biology.hedgehogsignalingpathway.hedgehog-signaling-pathway | 14 | PASS | 1.552 | 0.03713 | 27.25 | 0.07918 | 0.3216 | 0.002529 | PASS |
| rulehub.examples.biology.hematopoieticgrowthfactor.hematopoietic-growth-factor | 9 | PASS | 0.422 | 0.001121 | 25.18 | 0.003058 | 0.2976 | 0.0004738 | PASS |
| rulehub.examples.biology.hif1adegradationloop.hif1a_degradation_loop | 7 | PASS | 1.306 | 0.02572 | 27.57 | 0.04167 | 0.2416 | 0.001844 | PASS |
| rulehub.examples.biology.hypoxiaresponsesignaling.hypoxia-response-signaling | 5 | PASS | 0.3916 | 0.004276 | 25.18 | 0.01192 | 0.2935 | 0.0008151 | PASS |
| rulehub.examples.biology.il1bsignaling.il1b-signaling | 12 | PASS | 1.645 | 0.02341 | 27.39 | 0.04958 | 0.2753 | 0.001758 | PASS |
| rulehub.examples.biology.il6jakstatpathway.il6-jak-stat-pathway | 28 | PASS | 2.48 | 0.1851 | 27.15 | 0.2941 | 0.5042 | 0.007973 | PASS |
| rulehub.examples.biology.immunesynapseformation.immune-synapse-formation | 8 | PASS | 0.3212 | 0.007003 | 26.22 | 0.01271 | 0.292 | 0.001416 | PASS |
| rulehub.examples.biology.inflammasomeactivation.inflammasome-activation | 9 | PASS | 0.4246 | 0.01024 | 25.21 | 0.02 | 0.3029 | 0.001902 | PASS |
| rulehub.examples.biology.inositolphosphatemetabolism.inositol-phosphate-metabolism | 6 | PASS | 1.498 | 0.01759 | 28.62 | 0.03523 | 0.2841 | 0.001563 | PASS |
| rulehub.examples.biology.insulinglucosehomeostasis.insulin-glucose-homeostasis | 9 | PASS | 0.3812 | 0.01547 | 25.04 | 0.03505 | 0.2319 | 0.001037 | PASS |
| rulehub.examples.biology.interferonsignaling.interferon-signaling | 9 | PASS | 0.3929 | 0.001199 | 25.93 | 0.003064 | 0.2254 | 0.0005593 | PASS |
| rulehub.examples.biology.ire1axbp1erstress.ire1a-xbp1-er-stress | 10 | PASS | 2.074 | 0.05986 | 27.63 | 0.06382 | 0.4816 | 0.00294 | PASS |
| rulehub.examples.biology.jakstatcytokinesignaling.jak-stat-cytokine-signaling | 7 | PASS | 0.3978 | 0.008519 | 24.6 | 0.02129 | 0.2815 | 0.001091 | PASS |
| rulehub.examples.biology.jnkmapksignaling.jnk-mapk-signaling | 21 | PASS | 2.682 | 0.06019 | 28.09 | 0.09766 | 0.6261 | 0.003447 | PASS |
| rulehub.examples.biology.kirchannelregulation.kir-channel-regulation | 10 | PASS | 1.818 | 0.01807 | 29.91 | 0.02757 | 0.324 | 0.002865 | PASS |
| rulehub.examples.biology.lacoperonregulation.lac-operon-regulation | 9 | PASS | 1.499 | 0.003946 | 27.47 | 0.008406 | 0.2531 | 0.000799 | PASS |
| rulehub.examples.biology.lipidmediatedpip3signaling.lipid-mediated-pip3-signaling | 9 | PASS | 0.3924 | 0.006524 | 30.45 | 0.01185 | 0.2951 | 0.001344 | PASS |
| rulehub.examples.biology.ltypecalciumchanneldynamics.l-type-calcium-channel-dynamics | 10 | UNSUPPORTED (amici, bngsim: RuntimeError: AMICI simulation failed with status -99) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.examples.biology.mapksignalingcascade.mapk-signaling-cascade | 10 | PASS | 0.4158 | 0.001259 | 26.79 | 0.003697 | 0.2545 | 0.0004813 | PASS |
| rulehub.examples.biology.michaelismentenkinetics.michaelis-menten-kinetics | 4 | PASS | 0.3651 | 0.002896 | 26.49 | 0.004591 | 0.2819 | 0.0008046 | PASS |
| rulehub.examples.biology.mtorc2signaling.mtorc2-signaling | 15 | PASS | 2.035 | 0.05185 | 27.48 | 0.08079 | 0.3315 | 0.002827 | PASS |
| rulehub.examples.biology.mtorsignaling.mtor-signaling | 8 | PASS | 0.4211 | 0.005332 | 25.37 | 0.01058 | 0.3062 | 0.001038 | PASS |
| rulehub.examples.biology.myogenicdifferentiation.myogenic-differentiation | 6 | PASS | 0.3975 | 0.007227 | 26.94 | 0.01466 | 0.2425 | 0.001325 | PASS |
| rulehub.examples.biology.negativefeedbackloop.negative-feedback-loop | 4 | PASS | 0.4012 | 0.004363 | 26.27 | 0.009679 | 0.3059 | 0.0008887 | PASS |
| rulehub.examples.biology.neurotransmitterrelease.neurotransmitter-release | 8 | PASS | 0.3954 | 0.006633 | 25.22 | 0.01295 | 0.2002 | 0.001107 | PASS |
| rulehub.examples.biology.nfkbfeedback.nfkb-feedback | 7 | PASS | 1.496 | 0.0725 | 27.55 | 0.1402 | 0.269 | 0.004716 | PASS |
| rulehub.examples.biology.nocgmpsignaling.no-cgmp-signaling | 6 | PASS | 1.49 | 0.009976 | 28.22 | 0.02223 | 0.3087 | 0.0009762 | PASS |
| rulehub.examples.biology.notchdeltalateralinhibition.notch-delta-lateral-inhibition | 4 | PASS | 0.4103 | 0.002842 | 27.59 | 0.007605 | 0.3076 | 0.0007362 | PASS |
| rulehub.examples.biology.oxidativestressresponse.oxidative-stress-response | 8 | PASS | 0.3138 | 0.006117 | 24.37 | 0.01175 | 0.2652 | 0.001094 | PASS |
| rulehub.examples.biology.p38mapksignaling.p38-mapk-signaling | 8 | PASS | 1.572 | 0.009593 | 29 | 0.02456 | 0.2616 | 0.0009072 | PASS |
| rulehub.examples.biology.p53mdm2oscillator.p53-mdm2-oscillator | 2 | PASS | 0.3634 | 0.00461 | 26.47 | 0.01123 | 0.2871 | 0.001137 | PASS |
| rulehub.examples.biology.parp1mediateddnarepair.parp1-mediated-dna-repair | 7 | PASS | 1.516 | 0.02703 | 28.58 | 0.05692 | 0.2946 | 0.002579 | PASS |
| rulehub.examples.biology.phosphorelaychain.phosphorelay-chain | 6 | PASS | 0.3839 | 0.005122 | 25.11 | 0.01018 | 0.2894 | 0.001207 | PASS |
| rulehub.examples.biology.plateletactivation.platelet-activation | 10 | PASS | 1.374 | 0.006707 | 28.4 | 0.01409 | 0.3053 | 0.001241 | PASS |
| rulehub.examples.biology.predatorpreydynamics.predator-prey-dynamics | 2 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.examples.biology.quorumsensingcircuit.quorum-sensing-circuit | 5 | PASS | 0.4002 | 0.006404 | 26.6 | 0.01315 | 0.2966 | 0.001078 | PASS |
| rulehub.examples.biology.rabgtpasecycle.rab-gtpase-cycle | 8 | PASS | 0.3767 | 0.004041 | 25.89 | 0.009076 | 0.2215 | 0.0009495 | PASS |
| rulehub.examples.biology.ranklranksignaling.rankl-rank-signaling | 10 | PASS | 1.797 | 0.02144 | 26.62 | 0.03272 | 0.2883 | 0.001356 | PASS |
| rulehub.examples.biology.rasgefgapcycle.ras-gef-gap-cycle | 7 | PASS | 1.465 | 0.008272 | 25.9 | 0.01348 | 0.2378 | 0.001031 | PASS |
| rulehub.examples.biology.repressilatoroscillator.repressilator-oscillator | 12 | PASS | 0.4199 | 0.008488 | 26.06 | 0.01738 | 0.2379 | 0.001344 | PASS |
| rulehub.examples.biology.retinoicacidsignaling.retinoic-acid-signaling | 8 | PASS | 0.3911 | 0.006448 | 25.72 | 0.01083 | 0.2451 | 0.001318 | PASS |
| rulehub.examples.biology.rhogtpaseactincytoskeleton.rho-gtpase-actin-cytoskeleton | 10 | PASS | 1.524 | 0.025 | 27.36 | 0.04188 | 0.2655 | 0.001758 | PASS |
| rulehub.examples.biology.shp2phosphataseregulation.shp2-phosphatase-regulation | 7 | PASS | 1.478 | 0.0155 | 29.09 | 0.02969 | 0.2609 | 0.002126 | PASS |
| rulehub.examples.biology.signalamplificationcascade.signal-amplification-cascade | 6 | PASS | 0.3907 | 0.006948 | 30.28 | 0.0157 | 0.2913 | 0.001363 | PASS |
| rulehub.examples.biology.simpledimerization.simple-dimerization | 3 | PASS | 0.3613 | 0.004568 | 26.67 | 0.009109 | 0.288 | 0.001905 | PASS |
| rulehub.examples.biology.sirepidemicmodel.sir-epidemic-model | 3 | PASS | 0.357 | 0.004565 | 25.27 | 0.01501 | 0.2812 | 0.0009979 | PASS |
| rulehub.examples.biology.smadtgfbetasignaling.smad-tgf-beta-signaling | 8 | PASS | 0.4559 | 0.006338 | 26.87 | 0.01611 | 0.3364 | 0.001142 | PASS |
| rulehub.examples.biology.sonichedgehoggradient.sonic-hedgehog-gradient | 4 | PASS | 1.421 | 0.005396 | 25.95 | 0.01019 | 0.2213 | 0.00121 | PASS |
| rulehub.examples.biology.stat3mediatedtranscription.stat3-mediated-transcription | 43 | PASS | 2.312 | 0.0635 | 29.58 | 0.1209 | 0.4104 | 0.003651 | PASS |
| rulehub.examples.biology.stressresponseadaptation.stress-response-adaptation | 4 | PASS | 0.3791 | 0.002313 | 26.15 | 0.005214 | 0.2967 | 0.0007241 | PASS |
| rulehub.examples.biology.synapticplasticityltp.synaptic-plasticity-ltp | 10 | PASS | 0.4165 | 0.01926 | 32.19 | 0.03418 | 0.2634 | 0.001536 | PASS |
| rulehub.examples.biology.tcellactivation.t-cell-activation | 4 | PASS | 0.3773 | 0.002565 | 31.1 | 0.005632 | 0.2863 | 0.0007484 | PASS |
| rulehub.examples.biology.tlr3dsrnasensing.tlr3-dsrna-sensing | 33 | PASS | 3.328 | 0.1456 | 29.17 | 0.3337 | 0.9221 | 0.005627 | PASS |
| rulehub.examples.biology.tnfinducedapoptosis.tnf-induced-apoptosis | 10 | PASS | 0.4586 | 0.00956 | 26.42 | 0.01887 | 0.3251 | 0.001658 | PASS |
| rulehub.examples.biology.twocomponentsystem.two-component-system | 5 | PASS | 0.3697 | 0.004397 | 28.07 | 0.01113 | 0.2995 | 0.001001 | PASS |
| rulehub.examples.biology.vegfangiogenesis.vegf-angiogenesis | 21 | PASS | 2.408 | 0.06977 | 25.93 | 0.1139 | 0.4313 | 0.003769 | PASS |
| rulehub.examples.biology.viralsensinginnateimmunity.viral-sensing-innate-immunity | 10 | PASS | 0.4068 | 0.006987 | 25.16 | 0.01405 | 0.221 | 0.001343 | PASS |
| rulehub.examples.biology.wntbetacateninsignaling.wnt-beta-catenin-signaling | 32 | PASS | 0.8111 | 0.1453 | 26.29 | 0.2052 | 0.4043 | 0.005876 | PASS |
| rulehub.examples.biology.woundhealingpdgfsignaling.wound-healing-pdgf-signaling | 8 | PASS | 0.423 | 0.006294 | 26.02 | 0.01354 | 0.305 | 0.001202 | PASS |
| rulehub.examples.compartments.compartmentendocytosis.compartment_endocytosis | 5 | PASS | 0.2832 | 0.00452 | 24.97 | 0.009374 | 0.2007 | 0.0008287 | PASS |
| rulehub.examples.compartments.compartmentmembranebound.compartment_membrane_bound | 3 | PASS | 0.2914 | 0.003187 | 25.43 | 0.007673 | 0.2528 | 0.00139 | PASS |
| rulehub.examples.compartments.compartmentnestedtransport.compartment_nested_transport | 3 | PASS | 0.349 | 0.004891 | 26.55 | 0.01157 | 0.2841 | 0.001189 | PASS |
| rulehub.examples.compartments.compartmentnucleartransport.compartment_nuclear_transport | 2 | PASS | 0.3513 | 0.003928 | 27.85 | 0.006997 | 0.2821 | 0.00152 | PASS |
| rulehub.examples.compartments.compartmentorganelleexchange.compartment_organelle_exchange | 3 | PASS | 0.3474 | 0.00362 | 27.3 | 0.0102 | 0.2881 | 0.001443 | PASS |
| rulehub.examples.cs.csdiffiehellman.cs_diffie_hellman | 6 | PASS | 1.507 | 0.005675 | 36.91 | 0.01123 | 0.274 | 0.002455 | PASS |
| rulehub.examples.cs.cshashfunction.cs_hash_function | 9 | DIFF: amici wrong (third engine run_network_fd (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| rulehub.examples.cs.cshuffman.cs_huffman | 7 | PASS | 0.3838 | 0.005061 | 26.26 | 0.0126 | 0.2906 | 0.001105 | PASS |
| rulehub.examples.cs.csmontecarlopi.cs_monte_carlo_pi | 2 | PASS | 1.359 | 0.0009954 | 26.38 | 0.001946 | 0.2725 | 0.00058 | PASS |
| rulehub.examples.cs.cspagerank.cs_pagerank | 4 | PASS | 1.41 | 0.006464 | 27.62 | 0.01287 | 0.2808 | 0.001523 | PASS |
| rulehub.examples.cs.cspidcontroller.cs_pid_controller | 5 | PASS | 1.761 | 0.01998 | 36.04 | 0.03632 | 0.3556 | 0.003942 | PASS |
| rulehub.examples.ecology.ecocoevolutionhostparasite.eco_coevolution_host_parasite | 6 | DIFF: bngsim wrong (third engine run_network_fd (sensitivities), tight tolerance (trajectories), tight tolerance (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| rulehub.examples.ecology.ecolotkavolterragrid.eco_lotka_volterra_grid | 4 | PASS | 0.3175 | 0.01167 | 26.23 | 0.0244 | 0.3286 | 0.002036 | PASS |
| rulehub.examples.ecology.ecorockpaperscissorsspatial.eco_rock_paper_scissors_spatial | 3 | PASS | 0.3286 | 0.001859 | 24.68 | 0.003705 | 0.2759 | 0.00108 | PASS |
| rulehub.examples.energy.energyallosterymwc.energy_allostery_mwc | 7 | PASS | 1.746 | 0.01024 | 27.08 | 0.02219 | 0.2645 | 0.001309 | PASS |
| rulehub.examples.energy.energycatalysismm.energy_catalysis_mm | 4 | PASS | 1.49 | 0.01059 | 27.43 | 0.0225 | 0.2192 | 0.001334 | PASS |
| rulehub.examples.energy.energycooperativityadh.energy_cooperativity_adh | 4 | PASS | 1.542 | 0.00467 | 27.48 | 0.008507 | 0.2383 | 0.0009533 | PASS |
| rulehub.examples.energy.energylinearchain.energy_linear_chain | 3 | PASS | 1.41 | 0.004242 | 27.63 | 0.008848 | 0.2304 | 0.001219 | PASS |
| rulehub.examples.energy.energytransportpump.energy_transport_pump | 6 | PASS | 1.56 | 0.005941 | 32.36 | 0.01325 | 0.2603 | 0.0007434 | PASS |
| rulehub.examples.feature-demos.featurefunctionalratesvolume.feature_functional_rates_volume | 3 | PASS | 0.3624 | 0.003925 | 27.45 | 0.008179 | 0.2877 | 0.00166 | PASS |
| rulehub.examples.feature-demos.featureglobalfunctionsscan.feature_global_functions_scan | 2 | PASS | 1.302 | 0.00266 | 26.79 | 0.007423 | 0.2309 | 0.0007095 | PASS |
| rulehub.examples.feature-demos.featuresymmetryfactorscyclic.feature_symmetry_factors_cyclic | 3 | PASS | 0.3817 | 0.003692 | 26.22 | 0.008704 | 0.2985 | 0.001346 | PASS |
| rulehub.examples.feature-demos.featuresynthesisdegradationss.feature_synthesis_degradation_ss | 1 | PASS | 0.3131 | 0.001314 | 26.12 | 0.002666 | 0.2627 | 0.00063 | PASS |
| rulehub.examples.generative.gmraymarcher.gm_ray_marcher | 12 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| rulehub.examples.genetics.geneticbistabilityenergy.genetic_bistability_energy | 12 | PASS | 2.113 | 0.01459 | 26.97 | 0.03627 | 0.3189 | 0.001751 | PASS |
| rulehub.examples.genetics.geneticdnareplicationstochastic.genetic_dna_replication_stochastic | 3 | PASS | 0.3291 | 0.002459 | 26.21 | 0.005208 | 0.2768 | 0.0008988 | PASS |
| rulehub.examples.genetics.geneticgoodwinoscillator.genetic_goodwin_oscillator | 5 | PASS | 0.4191 | 0.009125 | 27.85 | 0.02088 | 0.3078 | 0.001315 | PASS |
| rulehub.examples.genetics.genetictranslationkinetics.genetic_translation_kinetics | 6 | PASS | 0.3922 | 0.006356 | 25.42 | 0.01244 | 0.2941 | 0.001018 | PASS |
| rulehub.examples.genetics.geneticturingpattern1d.genetic_turing_pattern_1d | 8 | PASS | 1.483 | 0.02589 | 25.83 | 0.05622 | 0.2889 | 0.001778 | PASS |
| rulehub.examples.meta.metaformalgametheory.meta_formal_game_theory | 2 | PASS | 1.529 | 0.003089 | 27.86 | 0.005386 | 0.2578 | 0.001175 | PASS |
| rulehub.examples.meta.metaformalmolecularclock.meta_formal_molecular_clock | 4 | PASS | 0.3686 | 0.003744 | 26.95 | 0.01203 | 0.2933 | 0.001023 | PASS |
| rulehub.examples.meta.metaformalpetrinet.meta_formal_petri_net | 4 | PASS | 0.3035 | 0.00366 | 26.11 | 0.008098 | 0.2648 | 0.001128 | PASS |
| rulehub.examples.meta.mtarithmeticcompiler.mt_arithmetic_compiler | 5 | PASS | 1.521 | 0.004681 | 37.41 | 0.005989 | 0.3413 | 0.002542 | PASS |
| rulehub.examples.meta.mtbnglinterpreter.mt_bngl_interpreter | 3 | PASS | 1.283 | 0.001452 | 31.39 | 0.002688 | 0.2365 | 0.0007417 | PASS |
| rulehub.examples.meta.mtmusicsequencer.mt_music_sequencer | 9 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.examples.meta.mtpascaltriangle.mt_pascal_triangle | 15 | PASS | 0.4242 | 0.002511 | 31.07 | 0.005089 | 0.2367 | 0.00123 | PASS |
| rulehub.examples.meta.mtquine.mt_quine | 4 | PASS | 1.242 | 0.004469 | 31.45 | 0.0089 | 0.2402 | 0.001495 | PASS |
| rulehub.examples.ml.mlgradientdescent.ml_gradient_descent | 5 | PASS | 2.233 | 0.0242 | 31.35 | 0.08192 | 0.4344 | 0.00737 | PASS |
| rulehub.examples.ml.mlhopfield.ml_hopfield | 3 | PASS | 2.493 | 0.008417 | 34.84 | 0.009178 | 0.456 | 0.002663 | PASS |
| rulehub.examples.ml.mlkmeans.ml_kmeans | 4 | PASS | 44.1 | 0.002158 | 29.2 | 0.00155 | 0.6896 | 0.0008152 | PASS |
| rulehub.examples.ml.mlqlearning.ml_q_learning | 5 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.examples.ml.mlsvm.ml_svm | 3 | PASS | 24.04 | 0.003861 | 37.16 | 0.0007967 | 4.465 | 0.0006074 | PASS |
| rulehub.examples.ml.nnxor.nn_xor | 15 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -99) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.examples.physics.phlorenzattractor.ph_lorenz_attractor | 3 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.examples.physics.phnbodygravity.ph_nbody_gravity | 6 | PASS | 2.018 | 0.01765 | 37.33 | 0.02811 | 0.4368 | 0.005927 | PASS |
| rulehub.examples.physics.phschrodinger.ph_schrodinger | 10 | PASS | 2.667 | 0.0341 | 36.52 | 0.05722 | 0.6292 | 0.01529 | PASS |
| rulehub.examples.physics.phwaveequation.ph_wave_equation__patched | 10 | DIFF: amici wrong (third engine run_network (trajectories), third engine run_network_fd (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| rulehub.examples.processes.processautophagyflux.process_autophagy_flux | 5 | PASS | 1.367 | 0.003689 | 27.49 | 0.01105 | 0.2479 | 0.0008394 | PASS |
| rulehub.examples.processes.processcelladhesionstrength.process_cell_adhesion_strength | 6 | PASS | 0.3912 | 0.004942 | 25.65 | 0.007942 | 0.2769 | 0.001123 | PASS |
| rulehub.examples.processes.processkineticproofreadingtcr.process_kinetic_proofreading_tcr | 9 | PASS | 0.4222 | 0.01149 | 26.83 | 0.02473 | 0.2285 | 0.001952 | PASS |
| rulehub.examples.processes.processquorumsensingswitch.process_quorum_sensing_switch | 7 | PASS | 0.3877 | 0.009216 | 27.14 | 0.02082 | 0.2183 | 0.00111 | PASS |
| rulehub.examples.signal-processing.spfouriersynthesizer.sp_fourier_synthesizer | 7 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| rulehub.examples.signal-processing.spimageconvolution.sp_image_convolution | 35 | PASS | 1.461 | 0.005434 | 31.64 | 0.007233 | 0.3473 | 0.0023 | PASS |
| rulehub.examples.signal-processing.spkalmanfilter.sp_kalman_filter | 6 | PASS | 2.848 | 0.02055 | 35.45 | 0.02935 | 0.5332 | 0.006132 | PASS |
| rulehub.examples.synbio.synbiobandpassfilter.synbio_band_pass_filter | 4 | PASS | 0.3456 | 0.004965 | 32.63 | 0.01036 | 0.2883 | 0.0008474 | PASS |
| rulehub.examples.synbio.synbiocountermolecular.synbio_counter_molecular | 5 | PASS | 0.4033 | 0.00214 | 26.93 | 0.004556 | 0.4278 | 0.001187 | PASS |
| rulehub.examples.synbio.synbioedgedetector.synbio_edge_detector | 3 | PASS | 0.2834 | 0.00184 | 30.49 | 0.002949 | 0.2051 | 0.001027 | PASS |
| rulehub.examples.synbio.synbiologicgatesenzymatic.synbio_logic_gates_enzymatic | 7 | PASS | 0.3711 | 0.002762 | 29.45 | 0.008322 | 0.2983 | 0.001165 | PASS |
| rulehub.examples.synbio.synbiooscillatorsynchronization.synbio_oscillator_synchronization | 5 | PASS | 0.3989 | 0.004007 | 26.71 | 0.0113 | 0.2481 | 0.0008021 | PASS |
| rulehub.examples.wacky.wackyalchemystone.wacky_alchemy_stone | 3 | PASS | 0.3106 | 0.002281 | 25.13 | 0.004854 | 0.2725 | 0.0007479 | PASS |
| rulehub.examples.wacky.wackyblackhole.wacky_black_hole | 2 | PASS | 1.315 | 0.003852 | 26.85 | 0.008017 | 0.2616 | 0.001085 | PASS |
| rulehub.examples.wacky.wackybouncingball.wacky_bouncing_ball | 4 | PASS | 0.3837 | 0.003268 | 26.91 | 0.008236 | 0.2405 | 0.0008093 | PASS |
| rulehub.examples.wacky.wackytrafficjamasep.wacky_traffic_jam_asep | 32 | PASS | 0.6907 | 0.009416 | 25.94 | 0.01735 | 0.3705 | 0.002076 | PASS |
| rulehub.examples.wacky.wackyzombieinfection.wacky_zombie_infection | 3 | PASS | 0.2488 | 0.004788 | 24.65 | 0.01168 | 0.2217 | 0.0009357 | PASS |
| rulehub.published.an2009.an_2009 | 76 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.barua2007.barua_2007 | 149 | PASS | 12.21 | 0.2014 | 54.8 | 0.2962 | 5.673 | 0.01334 | PASS |
| rulehub.published.barua2009.barua_2009__patched | 11 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -99 (too much work: it used up its step budget for the whole run, AMIC) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.barua2013.barua_2013__patched | 409 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.baruabcr2012.baruabcr_2012 | 1122 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.blinov2006.blinov_2006 | 356 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.cheemalavagujakstat.cheemalavagu_jak_stat | 53 | PASS | 1.568 | 0.1313 | 32.82 | 0.1749 | 0.5584 | 0.002641 | PASS |
| rulehub.published.dreisigmeyer2008.lac_operon_dreisigmeyer2008 | 3 | PASS | 2.436 | 0.01211 | 28.2 | 0.02103 | 0.322 | 0.0008833 | PASS |
| rulehub.published.fcerifyn.fceri_fyn | 1281 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.gardner2000.genetic_switch_gardner2000 | 2 | PASS | 1.361 | 0.005015 | 26.16 | 0.01023 | 0.2203 | 0.000885 | PASS |
| rulehub.published.harmon2017.antigen_pulses_harmon2017 | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.hat2016.hat_2016 | 53 | PASS | 4.359 | 0.1726 | 35.26 | 0.291 | 0.5877 | 0.007082 | PASS |
| rulehub.published.hlavacek1999.steric_effects_hlavacek1999 | 20 | PASS | 5.243 | 0.07512 | 27.33 | 0.1414 | 1.074 | 0.001703 | PASS |
| rulehub.published.hlavacek2001.kinetic_proofreading_hlavacek2001 | 9 | PASS | 1.486 | 0.009064 | 29.35 | 0.02782 | 0.276 | 0.001547 | PASS |
| rulehub.published.hlavacek2018egg.egg | 1 | PASS | 1.697 | 0.002096 | 27.06 | 0.004291 | 0.3022 | 0.001167 | PASS |
| rulehub.published.hlavacek2018elephant.elephant_efa | 1 | PASS | 2.765 | 0.003422 | 27.3 | 0.009549 | 0.2298 | 0.00082 | PASS |
| rulehub.published.hlavacek2018elephant.elephant_fit | 1 | PASS | 2.628 | 0.003198 | 27.58 | 0.01088 | 0.3855 | 0.0007726 | PASS |
| rulehub.published.hlavacek2018restructuration.after_scaling | 21 | PASS | 2.065 | 0.01721 | 25.71 | 0.0561 | 0.4862 | 0.001884 | PASS |
| rulehub.published.jaruszewiczblonska2023.jaruszewicz-blonska_2023 | 6 | PASS | 1.635 | 0.003208 | 26.31 | 0.00879 | 0.2933 | 0.0008161 | PASS |
| rulehub.published.kocieniewski2012.kocieniewski_2012 | 85 | PASS | 4.544 | 0.08811 | 36.56 | 0.2199 | 2.374 | 0.01316 | PASS |
| rulehub.published.korwek2023.korwek_2023 | 53 | PASS | 3.08 | 0.4688 | 37.03 | 1.294 | 0.4593 | 0.005624 | PASS |
| rulehub.published.lang2024.lang_2024 | 73 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.linerk2019.lin_erk_2019 | 34 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.lintcr2019.lin_tcr_2019 | 37 | PASS | 2.464 | 0.08109 | 27.21 | 0.2356 | 0.3929 | 0.004622 | PASS |
| rulehub.published.mitra2019.02-egfr.egfr_ground | 356 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.05-threestep.fit_ade.m1_gen95ind15 | 4 | PASS | 1.388 | 0.004142 | 27.55 | 0.00735 | 0.2299 | 0.001692 | PASS |
| rulehub.published.mitra2019.05-threestep.fit_de.m1_gen97ind4 | 4 | PASS | 1.255 | 0.004054 | 26.01 | 0.006499 | 0.2309 | 0.001591 | PASS |
| rulehub.published.mitra2019.05-threestep.fit_pso.m1_iter95p18 | 4 | PASS | 1.241 | 0.003957 | 25.87 | 0.006406 | 0.2304 | 0.001571 | PASS |
| rulehub.published.mitra2019.05-threestep.fit_ss.m1_iter74p0h2 | 4 | PASS | 1.237 | 0.001631 | 25.91 | 0.002644 | 0.2352 | 0.0006929 | PASS |
| rulehub.published.mitra2019.05-threestep.m1_ground | 4 | PASS | 0.3647 | 0.003651 | 26.31 | 0.006 | 0.2848 | 0.001546 | PASS |
| rulehub.published.mitra2019.06-degranulation.fit_ade.model_tofit_gen157ind72 | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.06-degranulation.fit_de.model_tofit_gen212ind104 | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.06-degranulation.fit_ss.model_tofit_iter137p1h5 | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.06-degranulation.output_mcmc.model_tofit_iter120596run2 | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.06-degranulation.output_pt.model_tofit_iter176262run23 | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.07-egg.fit_ade.egg_gen99ind23 | 1 | PASS | 1.44 | 0.0008071 | 26.76 | 0.001684 | 0.2505 | 0.0004558 | PASS |
| rulehub.published.mitra2019.07-egg.fit_de.egg_gen99ind7 | 1 | PASS | 1.412 | 0.0008039 | 27.4 | 0.001625 | 0.2293 | 0.0004546 | PASS |
| rulehub.published.mitra2019.07-egg.fit_pso.egg_iter94p25 | 1 | PASS | 1.438 | 0.0008131 | 27 | 0.001583 | 0.2176 | 0.0004602 | PASS |
| rulehub.published.mitra2019.07-egg.fit_ss.egg_iter99p7h0 | 1 | PASS | 1.447 | 0.00106 | 26.74 | 0.002146 | 0.2231 | 0.0006049 | PASS |
| rulehub.published.mitra2019.13-receptor.example5_starting_point | 15 | PASS | 2.397 | 0.008899 | 28.46 | 0.01537 | 0.4656 | 0.001161 | PASS |
| rulehub.published.mitra2019.15-igf1r.fit_ade.igf1r_fit_all_gen20ind12 | 27 | PASS | 3.759 | 0.01367 | 27.22 | 0.03563 | 0.3658 | 0.001964 | PASS |
| rulehub.published.mitra2019.15-igf1r.fit_de.igf1r_fit_all_gen19ind47 | 27 | PASS | 3.658 | 0.01503 | 26.86 | 0.03252 | 0.3656 | 0.001894 | PASS |
| rulehub.published.mitra2019.15-igf1r.fit_pso.igf1r_fit_all_iter16p0 | 27 | PASS | 3.667 | 0.01582 | 27.05 | 0.04153 | 0.3606 | 0.001815 | PASS |
| rulehub.published.mitra2019.15-igf1r.fit_ss.igf1r_fit_all_iter6p1h4 | 27 | PASS | 3.715 | 0.01524 | 28.38 | 0.03559 | 0.3625 | 0.001719 | PASS |
| rulehub.published.mitra2019.18-mapk.fit_ade.scaff-22_tofit_gen25ind40 | 85 | PASS | 6.063 | 0.09569 | 35.45 | 0.2419 | 2.365 | 0.01566 | PASS |
| rulehub.published.mitra2019.18-mapk.fit_de.scaff-22_tofit_gen11ind20 | 85 | PASS | 6.431 | 0.09504 | 37.82 | 0.2379 | 2.342 | 0.01538 | PASS |
| rulehub.published.mitra2019.18-mapk.fit_pso.scaff-22_tofit_iter17p14 | 85 | PASS | 6.53 | 0.09373 | 35.94 | 0.2551 | 2.394 | 0.0157 | PASS |
| rulehub.published.mitra2019.18-mapk.fit_ss.scaff-22_tofit_iter28p2h5 | 85 | PASS | 6.175 | 0.1018 | 36.33 | 0.2415 | 2.346 | 0.01523 | PASS |
| rulehub.published.mitra2019.18-mapk.scaff-22_ground | 85 | PASS | 4.489 | 0.09404 | 33.54 | 0.2646 | 2.335 | 0.01529 | PASS |
| rulehub.published.mitra2019.19-raf-constraint.fit_ade.rafi_gen1ind9 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.19-raf-constraint.fit_de.rafi_gen3ind25 | 6 | PASS | 1.977 | 0.01185 | 29.56 | 0.1499 | 0.2835 | 0.001102 | PASS |
| rulehub.published.mitra2019.19-raf-constraint.fit_pso.rafi_iter1p15 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.19-raf-constraint.fit_ss.rafi_iter2p5h1 | 6 | PASS | 1.842 | 0.01165 | 29.9 | 0.1606 | 0.2691 | 0.001118 | PASS |
| rulehub.published.mitra2019.20-raf-constraint4.fit_ade.rafi_gen7ind22 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.20-raf-constraint4.fit_de.rafi_gen0ind36 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.20-raf-constraint4.fit_pso.rafi_iter4p27 | 6 | PASS | 1.754 | 0.01667 | 31.1 | 0.07877 | 0.2679 | 0.00159 | PASS |
| rulehub.published.mitra2019.20-raf-constraint4.fit_ss.rafi_iter2p0h1 | 6 | PASS | 1.786 | 0.01597 | 29.71 | 0.1207 | 0.2572 | 0.001429 | PASS |
| rulehub.published.mitra2019.24-jnk.fit_ade.jnkmodel_180724_bnf_gen22ind34 | 66 | PASS | 15.51 | 1.887 | 35.74 | 1.793 | 65.92 | 0.01521 | PASS |
| rulehub.published.mitra2019.24-jnk.fit_de.jnkmodel_180724_bnf_gen43ind6 | 66 | PASS | 15.42 | 1.482 | 36.06 | 1.439 | 66.12 | 0.01222 | PASS |
| rulehub.published.mitra2019.24-jnk.fit_pso.jnkmodel_180724_bnf_iter127p71 | 66 | PASS | 15.58 | 1.796 | 35.32 | 1.641 | 66.16 | 0.01467 | PASS |
| rulehub.published.mitra2019.24-jnk.fit_ss.jnkmodel_180724_bnf_iter29p0h4 | 66 | PASS | 15.25 | 1.376 | 33.62 | 1.308 | 65.8 | 0.01154 | PASS |
| rulehub.published.mitra2019.31-elephant.fit_ade.elephant_simplex_iter29_pt43-2 | 1 | PASS | 2.382 | 0.00341 | 26.35 | 0.01131 | 0.213 | 0.0007846 | PASS |
| rulehub.published.mitra2019.31-elephant.fit_de.elephant_simplex_iter2_pt53-2 | 1 | PASS | 2.9 | 0.003241 | 27.66 | 0.01086 | 0.3769 | 0.0007792 | PASS |
| rulehub.published.mitra2019.31-elephant.fit_pso.elephant_simplex_init0 | 1 | PASS | 2.56 | 0.003227 | 27.77 | 0.01056 | 0.3548 | 0.0007687 | PASS |
| rulehub.published.mitra2019.31-elephant.fit_ss.elephant_simplex_init0 | 1 | PASS | 2.631 | 0.005173 | 27.08 | 0.01712 | 0.3527 | 0.00123 | PASS |
| rulehub.published.mitra2019likelihood.model_ground | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019rab.rab_mon1ccz1_ox | 38 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019rab.rab_rab5_ox | 38 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019rab.rab_rab7_ox | 38 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019rab.rab_wt | 38 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mukhopadhyay2013.mukhopadhyay_2013 | 53 | PASS | 1.377 | 0.01861 | 26.8 | 0.04489 | 0.5016 | 0.001439 | PASS |
| rulehub.published.ordyan2020.mcamkiicaspike.mcamkii_ca_spike | 375 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| rulehub.published.pekalski2013.pekalski_2013 | 30 | PASS | 1.866 | 0.2108 | 33.56 | 0.4912 | 0.3815 | 0.003088 | PASS |
| rulehub.published.pybionetgen.core.model.model | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.pybionetgen.core.parabolaground.parabola_ground | 1 | PASS | 1.173 | 0.001349 | 26.88 | 0.006186 | 0.2304 | 0.0007092 | PASS |
| rulehub.published.pybionetgen.core.polynomialground.polynomial_ground | 1 | PASS | 1.318 | 0.003352 | 26.66 | 0.01853 | 0.2121 | 0.001465 | PASS |
| rulehub.published.pybionetgen.core.rafiground.rafi_ground | 6 | PASS | 1.823 | 0.01192 | 29.32 | 0.1916 | 0.3028 | 0.001071 | PASS |
| rulehub.published.pybionetgen.tests.errnofrees.errnofrees | 7 | PASS | 1.445 | 0.005296 | 27.71 | 0.02132 | 0.2695 | 0.0008759 | PASS |
| rulehub.published.pybionetgen.tests.nofrees.no_frees | 1 | PASS | 1.338 | 0.0006518 | 25.93 | 0.0003962 | 0.2785 | 0.0004374 | PASS |
| rulehub.published.pybionetgen.tests.parabola_bngl_files_special_cases_model_check.parabola | 1 | PASS | 1.249 | 0.001438 | 25.94 | 0.0008649 | 0.2356 | 0.0009667 | PASS |
| rulehub.published.pybionetgen.tests.simpleaddactions.simple_addactions | 7 | PASS | 1.426 | 0.01179 | 27.01 | 0.03889 | 0.2631 | 0.001446 | PASS |
| rulehub.published.pybionetgen.tests.simpleanswer.simple_answer | 7 | PASS | 1.488 | 0.007573 | 26.92 | 0.02898 | 0.2702 | 0.0009193 | PASS |
| rulehub.published.pybionetgen.tests.simplegenonly.simple_genonly | 7 | PASS | 1.458 | 0.0128 | 27.86 | 0.05374 | 0.2576 | 0.001446 | PASS |
| rulehub.published.rulebasedegfrtutorial.rule_based_egfr_tutorial | 106 | PASS | 6.97 | 0.1916 | 43.66 | 0.4102 | 4.04 | 0.01867 | PASS |
| rulehub.published.salazar-cavazos2019.190127_cho_egfr_best-fit | 75 | PASS | 12.94 | 0.243 | 47.07 | 1.62 | 5.333 | 0.009666 | PASS |
| rulehub.published.salazar-cavazos2019.190127_cho_egfr_epigen | 75 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.salazar-cavazos2019.190127_cho_egfr_sensitivity | 75 | PASS | 16.03 | 0.3658 | 47.37 | 2.092 | 5.239 | 0.009573 | PASS |
| rulehub.published.salazar-cavazos2019.190127_cho_ha_egfr_l858r | 75 | PASS | 12.86 | 0.3081 | 47.07 | 2.342 | 5.218 | 0.01021 | PASS |
| rulehub.published.salazar-cavazos2019.190127_hela | 75 | PASS | 12.94 | 0.2261 | 46.83 | 0.9321 | 5.223 | 0.009393 | PASS |
| rulehub.published.salazar-cavazos2019.190127_hmec | 75 | PASS | 12.92 | 0.2509 | 46.13 | 0.8878 | 5.231 | 0.009832 | PASS |
| rulehub.published.salazar-cavazos2019.190127_mcf10a | 75 | PASS | 12.79 | 0.2448 | 46.85 | 0.8982 | 5.251 | 0.009496 | PASS |
| rulehub.published.vilar2002b.vilar_2002b | 10 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.vilar2002c.vilar_2002c | 12 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.zhang2021.zhang_2021 | 150 | PASS | 6.948 | 0.8145 | 48.44 | 1.215 | 3.18 | 0.006442 | PASS |
| rulehub.tutorials.caoscillatefunc.caoscillate_func | 4 | PASS | 1.573 | 0.02706 | 31.99 | 0.05508 | 0.2797 | 0.002982 | PASS |
| rulehub.tutorials.caoscillatesat.caoscillate_sat | 4 | PASS | 1.611 | 0.0274 | 31.3 | 0.0547 | 0.2704 | 0.003032 | PASS |
| rulehub.tutorials.egfrnet.egfr_net | 356 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.tutorials.egfrnetred.egfr_net_red | 40 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.tutorials.energyexample1.energy_example1 | 11 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'PI', read once at load for 'vol_CP', which is rea) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.tutorials.example1.example1 | 14 | PASS | 0.6494 | 0.009037 | 25.57 | 0.01279 | 0.3443 | 0.001146 | PASS |
| rulehub.tutorials.general.quasiequilibrium.quasi_equilibrium | 3 | PASS | 0.3065 | 0.002286 | 26.44 | 0.007101 | 0.2757 | 0.0007424 | PASS |
| rulehub.tutorials.localfunc.localfunc | 7 | PASS | 1.378 | 0.006251 | 33.31 | 0.01139 | 0.3125 | 0.001861 | PASS |
| rulehub.tutorials.motivatingexample.motivating_example | 78 | PASS | 5.941 | 0.3853 | 39.8 | 0.5505 | 1.86 | 0.008533 | PASS |
| rulehub.tutorials.motivatingexamplecbngl.motivating_example_cbngl | 78 | PASS | 3.558 | 0.3107 | 40.94 | 0.4465 | 1.926 | 0.008651 | PASS |
| rulehub.tutorials.mwc.mwc | 22 | UNSUPPORTED (amici, bngsim: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.tutorials.nativetutorials.ab.ab | 3 | PASS | 0.3492 | 0.002088 | 25.09 | 0.004372 | 0.2722 | 0.0006952 | PASS |
| rulehub.tutorials.nativetutorials.abc.abc | 3 | PASS | 0.3471 | 0.00157 | 24.9 | 0.003455 | 0.2734 | 0.0006781 | PASS |
| rulehub.tutorials.nativetutorials.abcscan.abc_scan | 3 | PASS | 0.3129 | 0.003781 | 26.29 | 0.006492 | 0.2711 | 0.001511 | PASS |
| rulehub.tutorials.nativetutorials.abp.abp | 4 | PASS | 1.394 | 0.005095 | 27.77 | 0.01491 | 0.2894 | 0.001219 | PASS |
| rulehub.tutorials.nativetutorials.abpapprox.abp_approx | 3 | PASS | 1.382 | 0.002957 | 32.22 | 0.014 | 0.2955 | 0.0008248 | PASS |
| rulehub.tutorials.nativetutorials.bab.bab | 4 | PASS | 0.349 | 0.004091 | 27.8 | 0.009633 | 0.2977 | 0.001112 | PASS |
| rulehub.tutorials.nativetutorials.babcoop.bab_coop | 4 | PASS | 1.395 | 0.004693 | 28.04 | 0.0115 | 0.2723 | 0.001156 | PASS |
| rulehub.tutorials.nativetutorials.babscan.bab_scan | 4 | PASS | 0.3772 | 0.00246 | 26.15 | 0.003225 | 0.242 | 0.0006778 | PASS |
| rulehub.tutorials.nativetutorials.birthdeath.birth-death | 1 | PASS | 0.33 | 0.002824 | 26.38 | 0.008226 | 0.2753 | 0.001217 | PASS |
| rulehub.tutorials.nativetutorials.complexdegradation.complexdegradation | 6 | PASS | 0.3367 | 0.003084 | 22.18 | 0.004824 | 0.2963 | 0.000799 | PASS |
| rulehub.tutorials.nativetutorials.egfrsimple.egfr_simple | 22 | PASS | 2.422 | 0.007702 | 26.69 | 0.0118 | 0.3431 | 0.00121 | PASS |
| rulehub.tutorials.nativetutorials.fceriji.fceri_ji | 354 | PASS | 34.43 | 0.9743 | 248.6 | 3.154 | 16.92 | 0.128 | PASS |
| rulehub.tutorials.nativetutorials.fceriviz.fceri_viz | 257 | PASS | 26.78 | 0.9258 | 238.6 | 2.781 | 12.33 | 0.07096 | PASS |
| rulehub.tutorials.nativetutorials.gk.gk | 2 | PASS | 1.691 | 0.002745 | 28.2 | 0.005372 | 0.3112 | 0.0007381 | PASS |
| rulehub.tutorials.nativetutorials.lisman.lisman | 4 | PASS | 1.374 | 0.003239 | 26.09 | 0.007352 | 0.2363 | 0.0008557 | PASS |
| rulehub.tutorials.nativetutorials.lismanbifurcate.lisman_bifurcate | 4 | PASS | 0.3853 | 0.002706 | 25.54 | 0.003905 | 0.2904 | 0.0007688 | PASS |
| rulehub.tutorials.nativetutorials.lr.lr | 3 | PASS | 1.426 | 0.002325 | 27.73 | 0.006602 | 0.2819 | 0.0006163 | PASS |
| rulehub.tutorials.nativetutorials.lrcomp.lr_comp | 3 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'Vcell', read once at load for 'Vec', which is rea) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.tutorials.nativetutorials.lrr.lrr | 4 | PASS | 1.433 | 0.00746 | 28.62 | 0.01819 | 0.2613 | 0.001228 | PASS |
| rulehub.tutorials.nativetutorials.lrrcomp.lrr_comp | 4 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'Vcell', read once at load for 'Vec', which is rea) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.tutorials.nativetutorials.lv.lv | 2 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.tutorials.nativetutorials.lvcomp.lv_comp | 2 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.tutorials.nativetutorials.organelletransport.organelle_transport | 11 | PASS | 1.442 | 0.009808 | 27.17 | 0.02148 | 0.2465 | 0.001383 | PASS |
| rulehub.tutorials.nativetutorials.organelletransportstruct.organelle_transport_struct | 11 | PASS | 1.463 | 0.009833 | 26.04 | 0.02147 | 0.2348 | 0.001377 | PASS |
| rulehub.tutorials.nativetutorials.sir.sir | 3 | PASS | 1.267 | 0.003028 | 27.08 | 0.005551 | 0.242 | 0.0008886 | PASS |
| rulehub.tutorials.nativetutorials.toggle.toggle | 2 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.tutorials.nativetutorials.visualize.visualize | 15 | PASS | 0.6131 | 0.01326 | 20.77 | 0.01828 | 0.319 | 0.001815 | PASS |
| rulehub.tutorials.nfkb.nfkb | 22 | PASS |  |  |  |  | 0.4961 | 0.002691 | PASS |
| rulehub.tutorials.nfkbillustratingprotocols.nfkb_illustrating_protocols | 22 | PASS |  |  |  |  | 0.4739 | 0.002682 | PASS |
| rulehub.tutorials.simplesystem.simple_system | 4 | PASS | 0.3853 | 0.00356 | 24.9 | 0.006037 | 0.2925 | 0.0009628 | PASS |
| rulehub.tutorials.testangsynthesissimple.test_ang_synthesis_simple | 5 | PASS | 0.3107 | 0.0007143 | 30.01 | 0.0008856 | 0.2732 | 0.0004609 | PASS |
| rulehub.tutorials.testmratio.test_mratio | 3 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| rulehub.tutorials.testsat.test_sat | 3 | PASS | 1.337 | 0.005343 | 31.48 | 0.008319 | 0.2916 | 0.002078 | PASS |
| rulehub.tutorials.testsynthesiscbnglsimple.test_synthesis_cbngl_simple | 6 | PASS | 0.3494 | 0.001786 | 32.09 | 0.002339 | 0.2763 | 0.00113 | PASS |
| rulehub.tutorials.testsynthesiscomplexsourcecbngl.test_synthesis_complex_source_cbngl | 8 | PASS | 0.3657 | 0.0007346 | 31.39 | 0.0009673 | 0.2834 | 0.00045 | PASS |
| rulehub.tutorials.univsynth.univ_synth | 9 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'volEC', read once at load for the volume factor B) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulemonkey.tests.cpp.negative_rate_clamp_model | 2 | PASS | 1.377 | 0.002825 | 26.78 | 0.005091 | 0.2756 | 0.001243 | PASS |
| rulemonkey.tests.models.nfsim_basicmodels.v29 | 1 | PASS | 0.3277 | 0.002114 | 25.79 | 0.003381 | 0.2763 | 0.001019 | PASS |
| rulemonkey.tests.models.nfsim_basicmodels.v30 | 2 | PASS | 0.3239 | 0.001384 | 29.9 | 0.00226 | 0.2574 | 0.0007093 | PASS |
| rulemonkey.tests.models.nfsim_basicmodels.v32 | 3 | PASS | 0.3234 | 0.001565 | 31.38 | 0.002972 | 0.2664 | 0.0007995 | PASS |

Structure not shown on 9 of 585 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

