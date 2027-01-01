## amici-ode-net: BNGsim vs AMICI: plain ODE on BNG .net networks (AMICI reads the exported SBML)

585 of 585 models have a correctness result: BAD_TEST 4, DIFF 26, PASS 507, REFERENCE_FAILED 47, UNSUPPORTED 1.
DIFF attributions by the sweep's checks: attributed: amici 10, attributed: both 1, unattributed 15.
amici refuted by other engines (REFERENCE_FAILED): 8.
Timed where both agreed: 507 models.
- other/bngsim warm solve, geometric mean 1.64 (95% CI 1.57-1.71; 507 models)
- other/bngsim pre-simulation, geometric mean 59.9 (95% CI 56.2-63.8; 502 models; 5 left out, whose compile came from a stored build, measured where it was built)

| model | species | finding | bngsim pre-sim s | bngsim solve s | other pre-sim s | other solve s | timing |
|---|---:|---|---:|---:|---:|---:|---|
| bngl_models.my_models.nf.bug_states_break_rb_plotting | 6 | PASS | 0.327 | 0.001584 | 26.96 | 0.001425 | PASS |
| bngl_models.my_models.ode.4var_model | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -12) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.4var_model_with_fdc | 6 | PASS | 0.4912 | 0.003528 | 41.5 | 0.02088 | PASS |
| bngl_models.my_models.ode.a_plus_b_2 | 9 | PASS | 0.3039 | 0.0005079 | 26.63 | 0.0007984 | PASS |
| bngl_models.my_models.ode.actcells_v11b | 11 | PASS | 1.484 | 0.01155 | 260.2 | 0.01489 | PASS |
| bngl_models.my_models.ode.after_bunching | 97 | PASS | 8.028 | 0.01605 | 52.56 | 0.03238 | PASS |
| bngl_models.my_models.ode.after_decoupling | 6 | PASS | 0.2938 | 0.001478 | 27.3 | 0.002203 | PASS |
| bngl_models.my_models.ode.after_scaling_test | 21 | PASS | 0.598 | 0.00455 | 32.8 | 0.007423 | PASS |
| bngl_models.my_models.ode.air_travel_model | 6 | PASS | 0.3001 | 0.00127 | 25.43 | 0.001773 | PASS |
| bngl_models.my_models.ode.all_data_v3_scatter_search | 9 | PASS | 0.3688 | 0.005619 | 255.8 | 0.007691 | PASS |
| bngl_models.my_models.ode.ampk_assembly_v1 | 47 | PASS | 0.9983 | 0.005569 | 31.91 | 0.01052 | PASS |
| bngl_models.my_models.ode.asymp | 3 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.atg_activation_v1 | 9 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.atg_activation_v2 | 14 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.atg_model_v12 | 9 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.atg_model_v14 | 9 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.atg_model_v16 | 4 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.atg_model_v2 | 185 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.atg_model_v7 | 4 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.atg_update_mtorc1_assembly_more_complete_scheme | 10 | PASS | 0.3989 | 0.001105 | 27.75 | 0.001656 | PASS |
| bngl_models.my_models.ode.atg_update_mtorc1_assembly_v1 | 14 | PASS | 0.4577 | 0.002793 | 26.98 | 0.006686 | PASS |
| bngl_models.my_models.ode.avdyn | 4 | PASS | 1.461 | 0.0007796 | 31.22 | 0.00171 | PASS |
| bngl_models.my_models.ode.avdyn2_ok | 5 | PASS | 1.344 | 0.002377 | 32.01 | 0.005409 | PASS |
| bngl_models.my_models.ode.avdyn4 | 3 | PASS | 1.257 | 0.000733 | 25.85 | 0.00162 | PASS |
| bngl_models.my_models.ode.avdyn6 | 3 | PASS | 1.321 | 0.00217 | 27.78 | 0.004535 | PASS |
| bngl_models.my_models.ode.basal_egfr_signaling_hela_s3 | 355 | PASS | 19.27 | 0.1819 | 661.2 | 0.6232 | PASS |
| bngl_models.my_models.ode.basal_receptor_signaling | 355 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.before_bunching | 593 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.before_decoupling | 8 | PASS | 0.3314 | 0.001947 | 23.76 | 0.002705 | PASS |
| bngl_models.my_models.ode.before_scaling | 31 | PASS | 0.636 | 0.002747 | 31.31 | 0.003999 | PASS |
| bngl_models.my_models.ode.bergpurcell_v2 | 3 | PASS | 0.3219 | 0.0004792 | 26.78 | 0.0007161 | PASS |
| bngl_models.my_models.ode.bergpurcell_v3 | 4 | PASS | 0.3838 | 0.001408 | 24.32 | 0.001972 | PASS |
| bngl_models.my_models.ode.bergpurcell_v4 | 4 | PASS | 0.2786 | 0.001547 | 26.08 | 0.002466 | PASS |
| bngl_models.my_models.ode.bertalanffy | 2 | PASS | 0.3185 | 0.0005652 | 24.95 | 0.0008456 | PASS |
| bngl_models.my_models.ode.binding_dnp_bsa | 17 | PASS | 0.5394 | 0.004481 | 27.1 | 0.006651 | PASS |
| bngl_models.my_models.ode.bngl_book_testing | 3 | PASS | 0.2131 | 0.002607 | 25.48 | 0.003768 | PASS |
| bngl_models.my_models.ode.bogdan_1 | 1 | PASS | 0.3426 | 0.0004681 | 25.92 | 0.0006066 | PASS |
| bngl_models.my_models.ode.boris_model2_check_v1 | 1 | PASS | 0.3409 | 0.0007844 | 28.17 | 0.004612 | PASS |
| bngl_models.my_models.ode.boris_model3_check_v1 | 2 | PASS | 0.3093 | 0.001261 | 29.31 | 0.007496 | PASS |
| bngl_models.my_models.ode.bp | 8 | PASS | 0.3284 | 0.002024 | 28.39 | 0.00439 | PASS |
| bngl_models.my_models.ode.bp_dct | 6 | PASS | 0.3648 | 0.0005921 | 26.03 | 0.001336 | PASS |
| bngl_models.my_models.ode.bp_theory_dct | 10 | PASS | 0.8251 | 0.002419 | 35.81 | 0.005085 | PASS |
| bngl_models.my_models.ode.calcium2 | 3 | PASS | 0.3338 | 0.001875 | 31.77 | 0.003417 | PASS |
| bngl_models.my_models.ode.cam_ca_interaction_v1_1 | 3 | PASS | 1.441 | 0.001509 | 28.6 | 0.004217 | PASS |
| bngl_models.my_models.ode.cam_kras4b_pi3k_v1 | 10 | PASS | 0.3552 | 0.002388 | 27.5 | 0.003655 | PASS |
| bngl_models.my_models.ode.cam_kras4b_pi3k_v5 | 45 | PASS | 2.501 | 0.01222 | 31.37 | 0.02216 | PASS |
| bngl_models.my_models.ode.caoscillate_sat_2 | 4 | PASS | 0.265 | 0.004527 | 30.71 | 0.006609 | PASS |
| bngl_models.my_models.ode.catalysis | 10 | PASS | 0.3649 | 0.001237 | 30.64 | 0.001735 | PASS |
| bngl_models.my_models.ode.check_scaling | 10 | PASS | 0.3853 | 0.001098 | 27.18 | 0.001816 | PASS |
| bngl_models.my_models.ode.compressed_model_hela | 577 | PASS | 12.19 | 0.04574 | 704.2 | 0.05565 | PASS |
| bngl_models.my_models.ode.compression_v1 | 8 | PASS | 0.2993 | 0.0007982 | 25.01 | 0.001201 | PASS |
| bngl_models.my_models.ode.continue | 5 | PASS | 0.296 | 0.0009282 | 30.94 | 0.001025 | PASS |
| bngl_models.my_models.ode.corrected_mapk | 34 | PASS | 0.4465 | 0.00727 | 29.4 | 0.0205 | PASS |
| bngl_models.my_models.ode.db_3rd_order_energybngl_v1 | 10 | PASS | 0.353 | 0.002543 | 27.93 | 0.004845 | PASS |
| bngl_models.my_models.ode.decay | 3 | PASS | 0.2691 | 0.001136 | 25.54 | 0.001406 | PASS |
| bngl_models.my_models.ode.degradation_test_2 | 11 | PASS | 0.3744 | 0.00297 | 30.29 | 0.003642 | PASS |
| bngl_models.my_models.ode.detailed_balance | 5 | PASS | 0.3579 | 0.00655 | 27.74 | 0.0116 | PASS |
| bngl_models.my_models.ode.df3_assembly_surface | 13 | PASS | 0.3657 | 0.00471 | 28.35 | 0.0164 | PASS |
| bngl_models.my_models.ode.df3_dissociation | 4 | PASS | 0.2826 | 0.00143 | 24.03 | 0.01168 | PASS |
| bngl_models.my_models.ode.dimer_phos2 | 16 | PASS | 0.5619 | 0.006618 | 42.13 | 0.003061 | PASS |
| bngl_models.my_models.ode.diversity | 8 | PASS | 1.289 | 0.004624 | 27.54 | 0.01176 | PASS |
| bngl_models.my_models.ode.double_exp | 4 | PASS | 0.2608 | 0.001628 | 25.89 | 0.002457 | PASS |
| bngl_models.my_models.ode.eff_val | 10 | PASS | 0.3401 | 0.002693 | 27.37 | 0.003844 | PASS |
| bngl_models.my_models.ode.eff_val_v4 | 15 | PASS | 0.4231 | 0.002657 | 28.21 | 0.004571 | PASS |
| bngl_models.my_models.ode.egfr_net_6 | 356 | PASS | 19.3 | 0.1723 | 268.6 | 0.5907 | PASS |
| bngl_models.my_models.ode.egfr_net_red_1 | 40 | PASS | 0.8352 | 0.004637 | 29.36 | 0.003556 | PASS |
| bngl_models.my_models.ode.egfr_path | 18 | PASS | 0.4207 | 0.001816 | 26.66 | 0.001362 | PASS |
| bngl_models.my_models.ode.egfr_path_1 | 18 | PASS | 0.3906 | 0.001437 | 27.17 | 0.001096 | PASS |
| bngl_models.my_models.ode.eid_v2_current_code_params | 26 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.eid_vs_rbm_18feb2022 | 53 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.elephant_9 | 1 | PASS | 0.3087 | 0.001202 | 29.14 | 0.0072 | PASS |
| bngl_models.my_models.ode.erlang | 13 | PASS | 0.3034 | 0.001048 | 25.97 | 0.001615 | PASS |
| bngl_models.my_models.ode.errnofrees | 7 | PASS | 0.3301 | 0.001826 | 27.55 | 0.002123 | PASS |
| bngl_models.my_models.ode.error_with_too-much-nesting_5 | 2 | PASS | 0.2601 | 0.001253 | 24.93 | 0.006498 | PASS |
| bngl_models.my_models.ode.example | 19 | PASS | 0.4503 | 0.004589 | 27.67 | 0.01034 | PASS |
| bngl_models.my_models.ode.examplemodel3 | 156 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.examplemodel4_v6 | 2 | PASS | 0.3139 | 0.001563 | 27.31 | 0.001373 | PASS |
| bngl_models.my_models.ode.exclude_test | 3 | PASS | 0.2797 | 0.001161 | 30.53 | 0.004942 | PASS |
| bngl_models.my_models.ode.fceri_ji | 354 | PASS | 17.03 | 0.2933 | 250.1 | 0.3071 | PASS |
| bngl_models.my_models.ode.fceri_ji_4 | 354 | PASS | 17.1 | 0.2949 | 248.2 | 0.3062 | PASS |
| bngl_models.my_models.ode.fceri_ji_red_3 | 172 | PASS | 11.25 | 0.05643 | 77.89 | 0.08529 | PASS |
| bngl_models.my_models.ode.fdc_acd21_v1 | 19 | PASS | 0.3799 | 0.006792 | 29.82 | 0.004958 | PASS |
| bngl_models.my_models.ode.filamentation_blue_v1 | 24 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -99 (too much work: it used up its step budget for the whole run, AMIC) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.file | 8 | PASS | 0.3356 | 0.0008163 | 25.39 | 0.001278 | PASS |
| bngl_models.my_models.ode.fixedabundance | 15 | PASS | 0.3593 | 0.001974 | 32.71 | 0.004902 | PASS |
| bngl_models.my_models.ode.flu_dynamics_v1 | 14 | DIFF: amici wrong (third engine run_network) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.forward_sens_anal | 4 | PASS | 0.3253 | 0.001345 | 27.21 | 0.002478 | PASS |
| bngl_models.my_models.ode.fqual_v1 | 1 | PASS | 0.4664 | 0.0009929 | 26.97 | 0.001479 | PASS |
| bngl_models.my_models.ode.full_model_v1 | 19 | PASS | 0.3947 | 0.005866 | 27.86 | 0.01363 | PASS |
| bngl_models.my_models.ode.harmonicoscillator | 26 | PASS | 0.5685 | 0.004766 | 28.73 | 0.00425 | PASS |
| bngl_models.my_models.ode.harmonicoscillator_redo_v1__patched | 27 | PASS | 0.5861 | 0.002913 | 27.59 | 0.002323 | PASS |
| bngl_models.my_models.ode.haugh2b | 12 | PASS | 0.4186 | 0.002604 | 27.31 | 0.002367 | PASS |
| bngl_models.my_models.ode.haugh2b_1 | 12 | PASS | 0.413 | 0.0009707 | 26.82 | 0.0008823 | PASS |
| bngl_models.my_models.ode.heise | 5 | PASS | 0.3111 | 0.001062 | 25.4 | 0.00101 | PASS |
| bngl_models.my_models.ode.hiv_v1 | 11 | PASS | 0.363 | 0.0009417 | 27.02 | 0.0009386 | PASS |
| bngl_models.my_models.ode.hiv_v1_1 | 130 | PASS | 5.931 | 0.03102 | 71.08 | 0.02843 | PASS |
| bngl_models.my_models.ode.hiv_v2 | 22 | PASS | 0.4291 | 0.003184 | 28.57 | 0.005805 | PASS |
| bngl_models.my_models.ode.homodimerization | 3 | PASS | 0.3205 | 0.00138 | 28.5 | 0.002105 | PASS |
| bngl_models.my_models.ode.ige | 9 | PASS | 0.3272 | 0.001237 | 31.51 | 0.003398 | PASS |
| bngl_models.my_models.ode.ige_v3_it_works | 63 | PASS | 2.385 | 0.01097 | 38.01 | 0.0154 | PASS |
| bngl_models.my_models.ode.ige_v3_naturalonly | 36 | PASS | 1.376 | 0.005787 | 33.52 | 0.01253 | PASS |
| bngl_models.my_models.ode.ige_v3_restructonly | 27 | PASS | 1.071 | 0.004687 | 33.12 | 0.007629 | PASS |
| bngl_models.my_models.ode.igf1r_model_v1 | 589 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.immob_compart_v1 | 58 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.immob_unavailr_v2 | 32 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.immob_unavailr_v4 | 62 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.immob_unavailr_v6 | 30 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.inhibitors | 2 | PASS | 0.2909 | 0.0009299 | 26.98 | 0.001334 | PASS |
| bngl_models.my_models.ode.inhibitors_1 | 13 | PASS | 0.2661 | 0.001822 | 43.98 | 0.001898 | PASS |
| bngl_models.my_models.ode.inhibitors_v2 | 8 | PASS | 0.261 | 0.001947 | 33.3 | 0.002011 | PASS |
| bngl_models.my_models.ode.issue_198_short | 4 | PASS | 0.3617 | 0.000655 | 25.62 | 0.0005956 | PASS |
| bngl_models.my_models.ode.italymodel_v7 | 29 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.junk | 30 | PASS | 0.6448 | 0.007842 | 34.28 | 0.01063 | PASS |
| bngl_models.my_models.ode.junk_2 | 4 | PASS | 0.3162 | 0.008004 | 40.19 | 0.006454 | PASS |
| bngl_models.my_models.ode.kholodenko_2000 | 8 | PASS | 0.4187 | 0.01029 | 28.31 | 0.0143 | PASS |
| bngl_models.my_models.ode.kholodenko_2000_wsh | 8 | PASS | 0.3917 | 0.001241 | 25.83 | 0.007189 | PASS |
| bngl_models.my_models.ode.kinetics_mb1n | 5 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -12) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.kp | 38 | PASS | 0.863 | 0.00522 | 31.93 | 0.01255 | PASS |
| bngl_models.my_models.ode.l_plus_r_v2 | 6 | PASS | 0.3031 | 0.002484 | 26.3 | 0.01757 | PASS |
| bngl_models.my_models.ode.l_plus_r_v3b | 96 | PASS | 2.495 | 0.006171 | 38.95 | 0.01262 | PASS |
| bngl_models.my_models.ode.length | 8 | PASS | 0.2586 | 0.001105 | 24.49 | 0.001492 | PASS |
| bngl_models.my_models.ode.lifetime | 5 | PASS | 0.3018 | 0.001752 | 26.52 | 0.002984 | PASS |
| bngl_models.my_models.ode.line_continuation | 3 | PASS | 0.21 | 0.001536 | 26.27 | 0.002332 | PASS |
| bngl_models.my_models.ode.linear | 1 | PASS | 0.2775 | 0.0008968 | 26.32 | 0.0005883 | PASS |
| bngl_models.my_models.ode.localfunc_2 | 3 | PASS | 0.2666 | 0.00126 | 26.66 | 0.001498 | PASS |
| bngl_models.my_models.ode.localfunc_3 | 6 | PASS | 0.3376 | 0.0007156 | 25.8 | 0.0008612 | PASS |
| bngl_models.my_models.ode.lr_binding | 10 | PASS | 0.3554 | 0.003318 | 27.72 | 0.01323 | PASS |
| bngl_models.my_models.ode.lv_1 | 2 | PASS | 0.3048 | 0.006705 | 27.03 | 0.01443 | PASS |
| bngl_models.my_models.ode.m15 | 31 | PASS | 1.537 | 0.006486 | 31.92 | 0.01465 | PASS |
| bngl_models.my_models.ode.m_vs_p_v1 | 18 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.macdonaldpike_29sep2010 | 6 | PASS | 0.3431 | 0.001174 | 27.45 | 0.002242 | PASS |
| bngl_models.my_models.ode.mapk_v1 | 298 | PASS | 10.5 | 0.02621 | 101.7 | 0.0439 | PASS |
| bngl_models.my_models.ode.mapk_v3 | 298 | PASS | 10.61 | 0.02344 | 122.7 | 0.03928 | PASS |
| bngl_models.my_models.ode.mcmillen_2002 | 4 | PASS | 0.3264 | 0.003505 | 25.92 | 0.00661 | PASS |
| bngl_models.my_models.ode.meyer | 39 | PASS | 0.7342 | 0.004314 | 32.18 | 0.01344 | PASS |
| bngl_models.my_models.ode.mi_2nd_demo_v1 | 19 | PASS | 0.5521 | 0.0167 | 31.75 | 0.005545 | PASS |
| bngl_models.my_models.ode.mi_2nd_demo_v2b | 21 | PASS | 0.6984 | 0.02575 | 42.69 | 0.003798 | PASS |
| bngl_models.my_models.ode.mi_demo_v2 | 4 | PASS | 0.3821 | 0.004053 | 29.15 | 0.002362 | PASS |
| bngl_models.my_models.ode.michment | 5 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.model | 23 | PASS | 0.6604 | 0.004437 | 32.81 | 0.01396 | PASS |
| bngl_models.my_models.ode.model1 | 9 | PASS | 0.3873 | 0.0008126 | 27.6 | 0.002603 | PASS |
| bngl_models.my_models.ode.model_1 | 29 | PASS | 0.4822 | 0.01505 | 32.36 | 0.0119 | PASS |
| bngl_models.my_models.ode.model_for_phase2_v12 | 32 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.model_for_phase2_v2 | 58 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.model_nac_phase1_v6 | 8 | PASS | 0.4257 | 0.00408 | 64.95 | 0.00718 | PASS |
| bngl_models.my_models.ode.model_phase1_svd_v1 | 7 | PASS | 0.2968 | 0.003882 | 51.4 | 0.006244 | PASS |
| bngl_models.my_models.ode.model_step1_v1 | 10 | PASS | 0.2984 | 0.004248 | 40.28 | 0.006507 | PASS |
| bngl_models.my_models.ode.model_step2_v1 | 38 | PASS | 0.5415 | 0.03225 | 1052 | 0.02847 | PASS |
| bngl_models.my_models.ode.model_v600e_braf_v4 | 29 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.model_v600e_braf_v5 | 55 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.model_with_activatedcells_pybnf_v8 | 6 | PASS | 0.2598 | 0.004442 | 37.54 | 0.01137 | PASS |
| bngl_models.my_models.ode.models_b | 94 | PASS | 2.472 | 0.00336 | 38.74 | 0.007802 | PASS |
| bngl_models.my_models.ode.models_c | 543 | PASS | 17.48 | 0.2078 | 1075 | 0.5855 | PASS |
| bngl_models.my_models.ode.models_c_smallest | 16 | PASS | 0.4508 | 0.002721 | 27.32 | 0.003578 | PASS |
| bngl_models.my_models.ode.models_f | 148 | PASS | 4.997 | 0.007187 | 54.35 | 0.01631 | PASS |
| bngl_models.my_models.ode.models_n | 624 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.models_n_smallest | 10 | PASS | 0.4158 | 0.0008194 | 26.76 | 0.001101 | PASS |
| bngl_models.my_models.ode.modified_them_v1_1 | 25 | DIFF: amici wrong (third engine run_network) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.monobe_plusinh | 8 | PASS | 0.2973 | 0.001788 | 31 | 0.002496 | PASS |
| bngl_models.my_models.ode.motivating_example_2 | 78 | PASS | 2.311 | 0.00827 | 43.03 | 0.01124 | PASS |
| bngl_models.my_models.ode.motivating_example_cbngl_2 | 78 | PASS | 2.375 | 0.008476 | 42.33 | 0.01334 | PASS |
| bngl_models.my_models.ode.motor_1 | 4 | PASS | 0.3785 | 0.001634 | 27.7 | 0.001806 | PASS |
| bngl_models.my_models.ode.mtorc1_assembly_v1 | 9 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.mtorc1_assembly_v2 | 9 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.mtorc1_assembly_v3 | 330 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.multi_bonds | 5 | PASS | 0.3271 | 0.001616 | 26.7 | 0.002532 | PASS |
| bngl_models.my_models.ode.multiple_bonds_per_site | 5 | PASS | 0.3156 | 0.001676 | 26.68 | 0.002476 | PASS |
| bngl_models.my_models.ode.mwc | 22 | PASS | 0.4984 | 0.006371 | 29.48 | 0.009276 | PASS |
| bngl_models.my_models.ode.mwc_v1 | 11 | PASS | 0.3182 | 0.001503 | 28.02 | 0.004366 | PASS |
| bngl_models.my_models.ode.normal | 2 | PASS | 0.2333 | 0.0005875 | 25.22 | 0.001176 | PASS |
| bngl_models.my_models.ode.nsrr_no | 21 | PASS | 0.4998 | 0.002077 | 27.78 | 0.004058 | PASS |
| bngl_models.my_models.ode.ode_model | 6 | PASS | 0.3185 | 0.003011 | 28.56 | 0.003214 | PASS |
| bngl_models.my_models.ode.oscillator_1 | 2 | PASS | 0.2633 | 0.003594 | 26.73 | 0.006519 | PASS |
| bngl_models.my_models.ode.pattern_counting | 58 | PASS | 1.562 | 0.006156 | 33.37 | 0.008848 | PASS |
| bngl_models.my_models.ode.pattern_test | 7 | PASS | 0.3332 | 0.0009623 | 30.94 | 0.0005054 | PASS |
| bngl_models.my_models.ode.pbpk_v1 | 4 | DIFF: amici wrong (third engine run_network) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.pbpk_v2 | 7 | DIFF: amici wrong (third engine run_network) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.person_v1 | 30 | PASS | 1.747 | 0.003787 | 32.27 | 0.006224 | PASS |
| bngl_models.my_models.ode.poly | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -9) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.poly_net_truncated | 10 | PASS | 0.3481 | 0.00303 | 26.9 | 0.004358 | PASS |
| bngl_models.my_models.ode.post | 8 | PASS | 0.3082 | 0.002418 | 27.24 | 0.008588 | PASS |
| bngl_models.my_models.ode.primary_infection_v4 | 6 | PASS | 0.3293 | 0.003564 | 40.37 | 0.00523 | PASS |
| bngl_models.my_models.ode.primary_infection_withfdcs | 6 | PASS | 0.3003 | 0.003276 | 34.34 | 0.01308 | PASS |
| bngl_models.my_models.ode.proliferation | 3 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.pt20485 | 46 | PASS | 0.6407 | 0.01118 | 30.76 | 0.01952 | PASS |
| bngl_models.my_models.ode.pulses_demo_fixed | 2 | DIFF: amici wrong (third engine run_network) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.rab_endosome_dynamics | 15 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.rab_v3 | 11 | PASS | 0.4207 | 0.004083 | 32.41 | 0.004579 | PASS |
| bngl_models.my_models.ode.rab_v5_4 | 36 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.race | 49 | PASS | 0.4116 | 0.004675 | 30.97 | 0.009839 | PASS |
| bngl_models.my_models.ode.raf_dimerization_only_v1 | 12 | PASS | 0.3594 | 0.0009573 | 31.17 | 0.001444 | PASS |
| bngl_models.my_models.ode.raf_v1 | 7 | PASS | 0.3144 | 0.000568 | 27.59 | 0.0009031 | PASS |
| bngl_models.my_models.ode.raf_v2 | 16 | PASS | 0.271 | 0.001298 | 27.59 | 0.002125 | PASS |
| bngl_models.my_models.ode.rafi_ground_1 | 6 | PASS | 0.2593 | 0.002682 | 27.68 | 0.003775 | PASS |
| bngl_models.my_models.ode.rag_ragulator_assembly_v2 | 15 | PASS | 0.3746 | 0.002469 | 25.15 | 0.004396 | PASS |
| bngl_models.my_models.ode.rag_ragulator_assembly_v4 | 15 | PASS | 0.4136 | 0.00326 | 27.37 | 0.004362 | PASS |
| bngl_models.my_models.ode.random_synthesis | 16 | PASS | 0.352 | 0.0009912 | 26.98 | 0.007184 | PASS |
| bngl_models.my_models.ode.rapamycin_v1 | 4 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.ras_bistability_v2 | 31 | REFERENCE_FAILED: amici refuted by copasi, run_network |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.ras_effectors_v1b | 21 | PASS | 0.2908 | 0.0006204 | 28.42 | 0.001097 | PASS |
| bngl_models.my_models.ode.ras_effectors_v2 | 181 | PASS | 4.327 | 0.01301 | 56.62 | 0.01651 | PASS |
| bngl_models.my_models.ode.ras_module | 12 | DIFF: amici wrong (third engine run_network) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.ras_wt_in_vitro | 13 | PASS | 0.4025 | 0.0009321 | 27.83 | 0.00119 | PASS |
| bngl_models.my_models.ode.rasraf_cbngl_ebngl_v3 | 12 | DIFF: amici wrong (third engine run_network) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.rasraf_stdbngl_v3 | 6 | DIFF: amici wrong (third engine run_network) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.rassosgdp_v2 | 27 | PASS | 0.6423 | 0.002834 | 27.53 | 0.00479 | PASS |
| bngl_models.my_models.ode.rassosgdp_v3_copy_fit11 | 27 | PASS | 0.6512 | 0.003556 | 27.17 | 0.006112 | PASS |
| bngl_models.my_models.ode.rbm_covid_v2 | 114 | PASS | 2.36 | 0.01379 | 33.19 | 0.0283 | PASS |
| bngl_models.my_models.ode.rbm_covid_v3 | 182 | PASS | 5.015 | 0.04689 | 44.51 | 0.05776 | PASS |
| bngl_models.my_models.ode.reduced_igf1r_hela_cell_specific_model | 577 | PASS | 12.08 | 0.03731 | 756.7 | 0.0477 | PASS |
| bngl_models.my_models.ode.repressilator_3 | 15 | PASS | 0.3614 | 0.01334 | 27.86 | 0.01552 | PASS |
| bngl_models.my_models.ode.residence_time | 10 | PASS | 0.3387 | 0.002259 | 25.98 | 0.004004 | PASS |
| bngl_models.my_models.ode.save_human_ige_fceri_binding | 4 | PASS | 0.2086 | 0.0004445 | 26.55 | 0.0005721 | PASS |
| bngl_models.my_models.ode.sayak | 2 | PASS | 0.2682 | 0.001107 | 29.78 | 0.004593 | PASS |
| bngl_models.my_models.ode.scaff_22_ground_1 | 85 | PASS | 2.845 | 0.01558 | 35.48 | 0.01255 | PASS |
| bngl_models.my_models.ode.secant | 3 | PASS | 0.2986 | 0.001785 | 25.31 | 0.002844 | PASS |
| bngl_models.my_models.ode.secant2 | 3 | PASS | 0.3816 | 0.0006743 | 26.62 | 0.002046 | PASS |
| bngl_models.my_models.ode.seiar_model_22jun2022 | 5 | PASS | 0.309 | 0.00291 | 26.87 | 0.008475 | PASS |
| bngl_models.my_models.ode.seir_ex_v21jun2022 | 4 | PASS | 0.3047 | 0.001398 | 25.55 | 0.003876 | PASS |
| bngl_models.my_models.ode.sensitivity | 74 | PASS | 0.8026 | 0.007265 | 31.6 | 0.01433 | PASS |
| bngl_models.my_models.ode.sensitivity_1 | 19 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.sensitivity_2ndtry_v0 | 9 | PASS | 0.3283 | 0.002612 | 25.52 | 0.004925 | PASS |
| bngl_models.my_models.ode.shp2_base_model_2 | 149 | PASS | 6.04 | 0.023 | 58.16 | 0.03224 | PASS |
| bngl_models.my_models.ode.simple1 | 14 | PASS | 0.4252 | 0.002664 | 30.68 | 0.002212 | PASS |
| bngl_models.my_models.ode.simple_1 | 5 | PASS | 0.2704 | 0.009431 | 33.09 | 0.01 | PASS |
| bngl_models.my_models.ode.simple_cbngl | 25 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.simple_muliligand_model_ss_1 | 62 | PASS | 1.953 | 0.008294 | 36.55 | 0.01672 | PASS |
| bngl_models.my_models.ode.simple_syk_tuning_phos | 228 | PASS | 6.727 | 0.0152 | 68.91 | 0.04946 | PASS |
| bngl_models.my_models.ode.simplifications_v1 | 31 | PASS | 0.3557 | 0.003507 | 29.15 | 0.006363 | PASS |
| bngl_models.my_models.ode.sir_2 | 3 | PASS | 0.301 | 0.002631 | 27.5 | 0.005331 | PASS |
| bngl_models.my_models.ode.sir_v4 | 7 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -99) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.sir_v5 | 4 | PASS | 2.563 | 0.005817 | 31.49 | 0.01461 | PASS |
| bngl_models.my_models.ode.sos_with_4_prs_sites | 90 | PASS | 4.893 | 0.0227 | 52.46 | 0.03643 | PASS |
| bngl_models.my_models.ode.specialconstants | 3 | PASS | 0.2439 | 0.001353 | 30.5 | 0.00805 | PASS |
| bngl_models.my_models.ode.state_change | 3 | PASS | 0.2864 | 0.0005609 | 26 | 0.0009658 | PASS |
| bngl_models.my_models.ode.steric_v1 | 7 | PASS | 0.3633 | 0.0007175 | 27.57 | 0.001143 | PASS |
| bngl_models.my_models.ode.study | 46 | PASS | 0.6333 | 0.004731 | 29.86 | 0.008187 | PASS |
| bngl_models.my_models.ode.susan | 195 | PASS | 11.14 | 0.0181 | 91.77 | 0.04539 | PASS |
| bngl_models.my_models.ode.synthesis | 3 | PASS | 1.246 | 0.0007024 | 24.97 | 0.0009595 | PASS |
| bngl_models.my_models.ode.synthesis_v3 | 5 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.tace_module | 14 | PASS | 0.3976 | 0.00154 | 26.89 | 0.002218 | PASS |
| bngl_models.my_models.ode.tc | 1 | PASS | 0.2391 | 0.0005124 | 25.21 | 0.0004969 | PASS |
| bngl_models.my_models.ode.temp | 4 | PASS | 0.3562 | 0.000709 | 28.19 | 0.001864 | PASS |
| bngl_models.my_models.ode.test | 42 | PASS | 1.228 | 0.004119 | 30.75 | 0.006236 | PASS |
| bngl_models.my_models.ode.test2 | 18 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.test_07feb2018 | 3 | PASS | 0.2919 | 0.0004843 | 25.21 | 0.000619 | PASS |
| bngl_models.my_models.ode.test_2 | 4 | PASS | 0.2999 | 0.001063 | 27.99 | 0.001444 | PASS |
| bngl_models.my_models.ode.test_5 | 51 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.test_6 | 12 | PASS | 0.4347 | 0.001727 | 27.4 | 0.008209 | PASS |
| bngl_models.my_models.ode.test_7 | 1 | PASS | 0.25 | 0.0004075 | 24.22 | 0.0005279 | PASS |
| bngl_models.my_models.ode.test_ang_synthesis_simple | 5 | PASS | 0.2204 | 0.0003975 | 31.43 | 0.0005499 | PASS |
| bngl_models.my_models.ode.test_bw_reset | 3 | PASS | 0.2675 | 0.001447 | 26.3 | 0.001951 | PASS |
| bngl_models.my_models.ode.test_fixed | 3 | PASS | 0.251 | 0.000571 | 31.02 | 0.0005535 | PASS |
| bngl_models.my_models.ode.test_fixed_1 | 12 | PASS | 0.3638 | 0.003498 | 30.86 | 0.006168 | PASS |
| bngl_models.my_models.ode.test_func | 3 | PASS | 0.3197 | 0.00749 | 25.12 | 0.009485 | PASS |
| bngl_models.my_models.ode.test_mm | 3 | PASS | 0.3142 | 0.001333 | 36.34 | 0.001499 | PASS |
| bngl_models.my_models.ode.test_network_gen | 354 | PASS | 17.06 | 0.2955 | 251.1 | 0.3066 | PASS |
| bngl_models.my_models.ode.test_paramname | 3 | PASS | 0.2654 | 0.001217 | 25.33 | 0.001022 | PASS |
| bngl_models.my_models.ode.test_synthesis_complex | 5 | PASS | 0.2741 | 0.0004026 | 30.81 | 0.0005111 | PASS |
| bngl_models.my_models.ode.test_synthesis_complex_0_cbngl | 6 | PASS | 0.287 | 0.0009123 | 25.98 | 0.001181 | PASS |
| bngl_models.my_models.ode.test_whitespace | 3 | PASS | 0.3029 | 0.001104 | 27.14 | 0.00186 | PASS |
| bngl_models.my_models.ode.them | 9 | PASS | 0.3422 | 0.002144 | 27.73 | 0.003842 | PASS |
| bngl_models.my_models.ode.them_v1 | 9 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.tlmr | 5 | PASS | 0.3097 | 0.001641 | 26.46 | 0.0016 | PASS |
| bngl_models.my_models.ode.toy-jim | 25 | PASS | 0.744 | 0.002954 | 32.99 | 0.002981 | PASS |
| bngl_models.my_models.ode.toy-jim_1 | 25 | PASS | 0.7939 | 0.003234 | 32.37 | 0.002975 | PASS |
| bngl_models.my_models.ode.toy-jim_2 | 25 | PASS | 0.7304 | 0.003106 | 32.32 | 0.002981 | PASS |
| bngl_models.my_models.ode.trafficking_v2 | 4 | PASS | 0.2668 | 0.001601 | 26.51 | 0.003222 | PASS |
| bngl_models.my_models.ode.transport_v2 | 2 | PASS | 0.2933 | 0.0007082 | 28.4 | 0.00154 | PASS |
| bngl_models.my_models.ode.transport_v3 | 3 | DIFF: amici wrong (third engine run_network) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.triad_with_drugs | 12 | PASS | 0.3275 | 0.002223 | 29.69 | 0.002824 | PASS |
| bngl_models.my_models.ode.v600e_braf_v1 | 11 | REFERENCE_FAILED (amici: SBMLException: Encountered unsupported expression "floor" of type "<class 'sympy.core.function.FunctionClass'>" as part ) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.vaccine_v01 | 30 | PASS | 1.576 | 0.004642 | 28.08 | 0.004848 | PASS |
| bngl_models.my_models.ode.vdyn | 2 | PASS | 0.2751 | 0.0004625 | 27.04 | 0.0004807 | PASS |
| bngl_models.my_models.ode.waiting_time | 4 | PASS | 0.2171 | 0.002155 | 26.65 | 0.008663 | PASS |
| bngl_models.my_models.ode.wofsy_goldstein | 6 | PASS | 0.2896 | 0.001476 | 26.92 | 0.001677 | PASS |
| bngl_models.my_models.ode.x3_2 | 31 | PASS | 0.5203 | 0.001147 | 34.53 | 0.001431 | PASS |
| rulehub.examples.biology.aktsignaling.akt-signaling | 20 | PASS | 0.4174 | 0.002679 | 30.43 | 0.003674 | PASS |
| rulehub.examples.biology.allostericactivation.allosteric-activation | 19 | PASS | 0.4266 | 0.005305 | 27.75 | 0.006812 | PASS |
| rulehub.examples.biology.ampksignaling.ampk-signaling | 11 | PASS | 0.3946 | 0.003504 | 31.55 | 0.005954 | PASS |
| rulehub.examples.biology.apoptosiscascade.apoptosis-cascade | 20 | PASS | 0.4585 | 0.00752 | 30.72 | 0.01109 | PASS |
| rulehub.examples.biology.autoactivationloop.auto-activation-loop | 6 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| rulehub.examples.biology.autophagyregulation.autophagy-regulation | 11 | PASS | 0.366 | 0.004208 | 27.79 | 0.005206 | PASS |
| rulehub.examples.biology.bcrsignaling.bcr-signaling | 14 | PASS | 0.4145 | 0.006742 | 27.75 | 0.007848 | PASS |
| rulehub.examples.biology.betaadrenergicresponse.beta-adrenergic-response | 19 | PASS | 0.4512 | 0.000441 | 27.82 | 0.0009923 | PASS |
| rulehub.examples.biology.bistabletoggleswitch.bistable-toggle-switch | 12 | PASS | 0.3444 | 0.003818 | 28.06 | 0.004657 | PASS |
| rulehub.examples.biology.bloodcoagulationthrombin.blood-coagulation-thrombin | 15 | PASS | 0.3944 | 0.002943 | 30.03 | 0.004058 | PASS |
| rulehub.examples.biology.bmpsignaling.bmp-signaling | 19 | PASS | 0.4198 | 0.004511 | 25.96 | 0.005462 | PASS |
| rulehub.examples.biology.brusselatoroscillator.brusselator-oscillator | 4 | PASS | 0.3071 | 0.001795 | 27.99 | 0.002899 | PASS |
| rulehub.examples.biology.calcineurinnfatpathway.calcineurin-nfat-pathway | 11 | PASS | 0.3388 | 0.001875 | 30.52 | 0.002456 | PASS |
| rulehub.examples.biology.caspaseactivationloop.caspase-activation-loop | 11 | PASS | 0.3945 | 0.006572 | 28.48 | 0.009512 | PASS |
| rulehub.examples.biology.cd40signaling.cd40-signaling | 14 | PASS | 0.3536 | 0.003328 | 26.88 | 0.005067 | PASS |
| rulehub.examples.biology.cellcyclecheckpoint.cell-cycle-checkpoint | 20 | PASS | 0.6676 | 0.008781 | 28.1 | 0.01185 | PASS |
| rulehub.examples.biology.checkpointkinasesignaling.checkpoint-kinase-signaling | 15 | PASS | 0.413 | 0.002167 | 26.8 | 0.003214 | PASS |
| rulehub.examples.biology.chemotaxissignaltransduction.chemotaxis-signal-transduction | 13 | PASS | 0.3728 | 0.00144 | 26.22 | 0.002938 | PASS |
| rulehub.examples.biology.circadianoscillator.circadian-oscillator | 9 | PASS | 0.3014 | 0.003492 | 25.71 | 0.006645 | PASS |
| rulehub.examples.biology.clockbmal1genecircuit.clock-bmal1-gene-circuit | 9 | PASS | 0.4352 | 0.002459 | 28.18 | 0.004694 | PASS |
| rulehub.examples.biology.competitiveenzymeinhibition.competitive-enzyme-inhibition | 8 | PASS | 0.3019 | 0.001463 | 24.76 | 0.003049 | PASS |
| rulehub.examples.biology.complementactivationcascade.complement-activation-cascade | 14 | PASS | 0.4131 | 0.00554 | 27.95 | 0.006748 | PASS |
| rulehub.examples.biology.contactinhibitionhippoyap.contact-inhibition-hippo-yap | 13 | PASS | 0.3724 | 0.002134 | 27.18 | 0.003494 | PASS |
| rulehub.examples.biology.cooperativebinding.cooperative-binding | 11 | PASS | 0.3667 | 0.001368 | 26.59 | 0.002272 | PASS |
| rulehub.examples.biology.dnadamagerepair.dna-damage-repair | 18 | PASS | 0.3902 | 0.009229 | 26.18 | 0.01014 | PASS |
| rulehub.examples.biology.dnamethylationdynamics.dna-methylation-dynamics | 7 | PASS | 0.3525 | 0.004756 | 25.9 | 0.006604 | PASS |
| rulehub.examples.biology.dr5apoptosissignaling.dr5-apoptosis-signaling | 25 | PASS | 0.6453 | 0.00269 | 27.77 | 0.005916 | PASS |
| rulehub.examples.biology.dualsitephosphorylation.dual-site-phosphorylation | 10 | PASS | 0.3661 | 0.002799 | 30.07 | 0.005124 | PASS |
| rulehub.examples.biology.e2frbcellcycleswitch.e2f-rb-cell-cycle-switch | 9 | PASS | 0.373 | 0.003991 | 31.37 | 0.005531 | PASS |
| rulehub.examples.biology.egfrsignalingpathway.egfr-signaling-pathway | 66 | PASS | 2.124 | 0.01113 | 32.32 | 0.01389 | PASS |
| rulehub.examples.biology.eif2astressresponse.eif2a-stress-response | 9 | PASS | 0.3179 | 0.002056 | 25.19 | 0.002944 | PASS |
| rulehub.examples.biology.endosomalsortingrab.endosomal-sorting-rab | 10 | PASS | 0.3964 | 0.003828 | 27.39 | 0.006181 | PASS |
| rulehub.examples.biology.erknucleartranslocation.erk-nuclear-translocation | 13 | PASS | 0.3688 | 0.005699 | 31.67 | 0.007405 | PASS |
| rulehub.examples.biology.erstressresponse.er-stress-response | 8 | PASS | 0.3042 | 0.002541 | 25.96 | 0.00491 | PASS |
| rulehub.examples.biology.fgfsignalingpathway.fgf-signaling-pathway | 86 | PASS | 2.904 | 0.009576 | 38.24 | 0.01221 | PASS |
| rulehub.examples.biology.gas6axlsignaling.gas6-axl-signaling | 50 | PASS | 3.587 | 0.01622 | 29.37 | 0.03656 | PASS |
| rulehub.examples.biology.geneexpressiontoggle.gene-expression-toggle | 4 | PASS | 0.2884 | 0.001574 | 25.34 | 0.003283 | PASS |
| rulehub.examples.biology.glioblastomaegfrviiisignaling.glioblastoma-egfrviii-signaling | 10 | PASS | 0.4152 | 0.004952 | 27.51 | 0.007519 | PASS |
| rulehub.examples.biology.glycolysisbranchpoint.glycolysis-branch-point | 3 | PASS | 0.2907 | 0.002524 | 26.28 | 0.003629 | PASS |
| rulehub.examples.biology.gpcrdesensitizationarrestin.gpcr-desensitization-arrestin | 14 | PASS | 0.3995 | 0.006859 | 27.32 | 0.01126 | PASS |
| rulehub.examples.biology.hedgehogsignalingpathway.hedgehog-signaling-pathway | 14 | PASS | 0.4119 | 0.002368 | 27.31 | 0.004122 | PASS |
| rulehub.examples.biology.hematopoieticgrowthfactor.hematopoietic-growth-factor | 9 | PASS | 0.3202 | 0.0003917 | 25.83 | 0.0008383 | PASS |
| rulehub.examples.biology.hif1adegradationloop.hif1a_degradation_loop | 7 | PASS | 0.3345 | 0.004663 | 26.34 | 0.006299 | PASS |
| rulehub.examples.biology.hypoxiaresponsesignaling.hypoxia-response-signaling | 5 | PASS | 0.2939 | 0.0007396 | 24.83 | 0.001428 | PASS |
| rulehub.examples.biology.il1bsignaling.il1b-signaling | 12 | PASS | 0.3887 | 0.003622 | 27.53 | 0.007592 | PASS |
| rulehub.examples.biology.il6jakstatpathway.il6-jak-stat-pathway | 28 | PASS | 0.7859 | 0.007783 | 27.87 | 0.01104 | PASS |
| rulehub.examples.biology.immunesynapseformation.immune-synapse-formation | 8 | PASS | 0.3153 | 0.001334 | 28.6 | 0.001928 | PASS |
| rulehub.examples.biology.inflammasomeactivation.inflammasome-activation | 9 | PASS | 0.2994 | 0.003136 | 25.53 | 0.004938 | PASS |
| rulehub.examples.biology.inositolphosphatemetabolism.inositol-phosphate-metabolism | 6 | PASS | 0.3082 | 0.003988 | 27.12 | 0.007256 | PASS |
| rulehub.examples.biology.insulinglucosehomeostasis.insulin-glucose-homeostasis | 9 | PASS | 0.3305 | 0.001614 | 25.24 | 0.003363 | PASS |
| rulehub.examples.biology.interferonsignaling.interferon-signaling | 9 | PASS | 0.3556 | 0.001006 | 26.12 | 0.002138 | PASS |
| rulehub.examples.biology.ire1axbp1erstress.ire1a-xbp1-er-stress | 10 | PASS | 0.4276 | 0.007471 | 27.09 | 0.01144 | PASS |
| rulehub.examples.biology.jakstatcytokinesignaling.jak-stat-cytokine-signaling | 7 | PASS | 0.3189 | 0.002773 | 25.5 | 0.005539 | PASS |
| rulehub.examples.biology.jnkmapksignaling.jnk-mapk-signaling | 21 | PASS | 1.022 | 0.003624 | 27.36 | 0.004355 | PASS |
| rulehub.examples.biology.kirchannelregulation.kir-channel-regulation | 10 | PASS | 1.366 | 0.004525 | 27.8 | 0.005373 | PASS |
| rulehub.examples.biology.lacoperonregulation.lac-operon-regulation | 9 | PASS | 0.3161 | 0.001476 | 26.17 | 0.002845 | PASS |
| rulehub.examples.biology.lipidmediatedpip3signaling.lipid-mediated-pip3-signaling | 9 | PASS | 0.2985 | 0.003164 | 30.34 | 0.00461 | PASS |
| rulehub.examples.biology.ltypecalciumchanneldynamics.l-type-calcium-channel-dynamics | 10 | UNSUPPORTED (bngsim: SimulationError: Simulation failed: At t=27.398215073093127 the state has come to rest on the surface of a state-depende) |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.examples.biology.mapksignalingcascade.mapk-signaling-cascade | 10 | PASS | 0.3396 | 0.000406 | 26.6 | 0.0008612 | PASS |
| rulehub.examples.biology.michaelismentenkinetics.michaelis-menten-kinetics | 4 | PASS | 0.2998 | 0.001833 | 27.26 | 0.002393 | PASS |
| rulehub.examples.biology.mtorc2signaling.mtorc2-signaling | 15 | PASS | 0.4632 | 0.00266 | 26.78 | 0.004132 | PASS |
| rulehub.examples.biology.mtorsignaling.mtor-signaling | 8 | PASS | 0.2366 | 0.002653 | 27.39 | 0.004249 | PASS |
| rulehub.examples.biology.myogenicdifferentiation.myogenic-differentiation | 6 | PASS | 0.2915 | 0.002193 | 26.49 | 0.003522 | PASS |
| rulehub.examples.biology.negativefeedbackloop.negative-feedback-loop | 4 | PASS | 0.3102 | 0.001348 | 26.59 | 0.00256 | PASS |
| rulehub.examples.biology.neurotransmitterrelease.neurotransmitter-release | 8 | PASS | 0.2955 | 0.002804 | 24.53 | 0.004503 | PASS |
| rulehub.examples.biology.nfkbfeedback.nfkb-feedback | 7 | PASS | 0.3417 | 0.004747 | 25.56 | 0.006784 | PASS |
| rulehub.examples.biology.nocgmpsignaling.no-cgmp-signaling | 6 | PASS | 0.3527 | 0.002326 | 25.54 | 0.00439 | PASS |
| rulehub.examples.biology.notchdeltalateralinhibition.notch-delta-lateral-inhibition | 4 | PASS | 0.3068 | 0.0006814 | 26.63 | 0.001431 | PASS |
| rulehub.examples.biology.oxidativestressresponse.oxidative-stress-response | 8 | PASS | 0.3147 | 0.002763 | 25.02 | 0.004347 | PASS |
| rulehub.examples.biology.p38mapksignaling.p38-mapk-signaling | 8 | PASS | 0.355 | 0.002226 | 27.77 | 0.00451 | PASS |
| rulehub.examples.biology.p53mdm2oscillator.p53-mdm2-oscillator | 2 | PASS | 0.2914 | 0.001842 | 26.87 | 0.003916 | PASS |
| rulehub.examples.biology.parp1mediateddnarepair.parp1-mediated-dna-repair | 7 | PASS | 0.3535 | 0.002564 | 26.31 | 0.003984 | PASS |
| rulehub.examples.biology.phosphorelaychain.phosphorelay-chain | 6 | PASS | 0.3002 | 0.001138 | 25.01 | 0.002002 | PASS |
| rulehub.examples.biology.plateletactivation.platelet-activation | 10 | PASS | 0.3246 | 0.003033 | 27.29 | 0.004923 | PASS |
| rulehub.examples.biology.predatorpreydynamics.predator-prey-dynamics | 2 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.examples.biology.quorumsensingcircuit.quorum-sensing-circuit | 5 | PASS | 0.2895 | 0.002418 | 24.16 | 0.004555 | PASS |
| rulehub.examples.biology.rabgtpasecycle.rab-gtpase-cycle | 8 | PASS | 0.3056 | 0.0008869 | 24.61 | 0.00147 | PASS |
| rulehub.examples.biology.ranklranksignaling.rankl-rank-signaling | 10 | PASS | 0.3974 | 0.001179 | 26.4 | 0.002735 | PASS |
| rulehub.examples.biology.rasgefgapcycle.ras-gef-gap-cycle | 7 | PASS | 0.3227 | 0.00247 | 24.98 | 0.003738 | PASS |
| rulehub.examples.biology.repressilatoroscillator.repressilator-oscillator | 12 | PASS | 0.3283 | 0.002408 | 25.97 | 0.005468 | PASS |
| rulehub.examples.biology.retinoicacidsignaling.retinoic-acid-signaling | 8 | PASS | 0.3256 | 0.003421 | 26.53 | 0.004867 | PASS |
| rulehub.examples.biology.rhogtpaseactincytoskeleton.rho-gtpase-actin-cytoskeleton | 10 | PASS | 0.3264 | 0.001619 | 27.22 | 0.002921 | PASS |
| rulehub.examples.biology.shp2phosphataseregulation.shp2-phosphatase-regulation | 7 | PASS | 0.3495 | 0.003461 | 28.32 | 0.005576 | PASS |
| rulehub.examples.biology.signalamplificationcascade.signal-amplification-cascade | 6 | PASS | 0.2994 | 0.002148 | 30.12 | 0.004149 | PASS |
| rulehub.examples.biology.simpledimerization.simple-dimerization | 3 | PASS | 0.2781 | 0.001762 | 25.55 | 0.003068 | PASS |
| rulehub.examples.biology.sirepidemicmodel.sir-epidemic-model | 3 | PASS | 0.2706 | 0.002498 | 25.33 | 0.005355 | PASS |
| rulehub.examples.biology.smadtgfbetasignaling.smad-tgf-beta-signaling | 8 | PASS | 0.3568 | 0.001081 | 26.56 | 0.002052 | PASS |
| rulehub.examples.biology.sonichedgehoggradient.sonic-hedgehog-gradient | 4 | PASS | 0.3058 | 0.001575 | 27.52 | 0.002192 | PASS |
| rulehub.examples.biology.stat3mediatedtranscription.stat3-mediated-transcription | 43 | PASS | 0.6585 | 0.0065 | 31.5 | 0.01193 | PASS |
| rulehub.examples.biology.stressresponseadaptation.stress-response-adaptation | 4 | PASS | 0.2807 | 0.0006525 | 24.83 | 0.001257 | PASS |
| rulehub.examples.biology.synapticplasticityltp.synaptic-plasticity-ltp | 10 | PASS | 0.3115 | 0.001511 | 31.12 | 0.003015 | PASS |
| rulehub.examples.biology.tcellactivation.t-cell-activation | 4 | PASS | 0.2287 | 0.001511 | 31.13 | 0.003539 | PASS |
| rulehub.examples.biology.tlr3dsrnasensing.tlr3-dsrna-sensing | 33 | PASS | 1.346 | 0.005553 | 30.27 | 0.011 | PASS |
| rulehub.examples.biology.tnfinducedapoptosis.tnf-induced-apoptosis | 10 | PASS | 0.3151 | 0.003989 | 23.95 | 0.00631 | PASS |
| rulehub.examples.biology.twocomponentsystem.two-component-system | 5 | PASS | 0.3015 | 0.0009105 | 25.84 | 0.001705 | PASS |
| rulehub.examples.biology.vegfangiogenesis.vegf-angiogenesis | 21 | PASS | 0.5455 | 0.003778 | 27.61 | 0.004415 | PASS |
| rulehub.examples.biology.viralsensinginnateimmunity.viral-sensing-innate-immunity | 10 | PASS | 0.3105 | 0.003293 | 26.11 | 0.005606 | PASS |
| rulehub.examples.biology.wntbetacateninsignaling.wnt-beta-catenin-signaling | 32 | PASS | 0.5256 | 0.006246 | 26.13 | 0.006272 | PASS |
| rulehub.examples.biology.woundhealingpdgfsignaling.wound-healing-pdgf-signaling | 8 | PASS | 0.3014 | 0.002865 | 24.34 | 0.004758 | PASS |
| rulehub.examples.compartments.compartmentendocytosis.compartment_endocytosis | 5 | PASS | 0.3092 | 0.001275 | 26.81 | 0.002422 | PASS |
| rulehub.examples.compartments.compartmentmembranebound.compartment_membrane_bound | 3 | PASS | 0.2671 | 0.001534 | 26.77 | 0.00291 | PASS |
| rulehub.examples.compartments.compartmentnestedtransport.compartment_nested_transport | 3 | PASS | 0.28 | 0.0007284 | 25.42 | 0.001348 | PASS |
| rulehub.examples.compartments.compartmentnucleartransport.compartment_nuclear_transport | 2 | PASS | 0.2723 | 0.001161 | 26.06 | 0.001589 | PASS |
| rulehub.examples.compartments.compartmentorganelleexchange.compartment_organelle_exchange | 3 | PASS | 0.2937 | 0.001551 | 25.93 | 0.002819 | PASS |
| rulehub.examples.cs.csdiffiehellman.cs_diffie_hellman | 6 | PASS | 1.136 | 0.001116 | 31.22 | 0.0009579 | PASS |
| rulehub.examples.cs.cshashfunction.cs_hash_function | 9 | PASS | 2.336 | 0.005902 | 37.88 | 0.001644 | PASS |
| rulehub.examples.cs.cshuffman.cs_huffman | 7 | PASS | 0.2951 | 0.002628 | 24.32 | 0.006693 | PASS |
| rulehub.examples.cs.csmontecarlopi.cs_monte_carlo_pi | 2 | PASS | 0.2594 | 0.001057 | 26.95 | 0.001933 | PASS |
| rulehub.examples.cs.cspagerank.cs_pagerank | 4 | PASS | 0.2875 | 0.001367 | 27.97 | 0.001893 | PASS |
| rulehub.examples.cs.cspidcontroller.cs_pid_controller | 5 | PASS | 1.317 | 0.006136 | 31.94 | 0.006781 | PASS |
| rulehub.examples.ecology.ecocoevolutionhostparasite.eco_coevolution_host_parasite | 6 | DIFF: both wrong (tight tolerance, capped step) |  |  |  |  | withheld: correctness DIFF |
| rulehub.examples.ecology.ecolotkavolterragrid.eco_lotka_volterra_grid | 4 | PASS | 0.3195 | 0.002955 | 25.57 | 0.005139 | PASS |
| rulehub.examples.ecology.ecorockpaperscissorsspatial.eco_rock_paper_scissors_spatial | 3 | PASS | 0.2522 | 0.0009541 | 24.73 | 0.001925 | PASS |
| rulehub.examples.energy.energyallosterymwc.energy_allostery_mwc | 7 | PASS | 0.3551 | 0.003274 | 28.27 | 0.006202 | PASS |
| rulehub.examples.energy.energycatalysismm.energy_catalysis_mm | 4 | PASS | 0.2929 | 0.003315 | 28.08 | 0.005513 | PASS |
| rulehub.examples.energy.energycooperativityadh.energy_cooperativity_adh | 4 | PASS | 0.2514 | 0.002222 | 27.5 | 0.003077 | PASS |
| rulehub.examples.energy.energylinearchain.energy_linear_chain | 3 | PASS | 0.2868 | 0.0005108 | 27.2 | 0.00096 | PASS |
| rulehub.examples.energy.energytransportpump.energy_transport_pump | 6 | PASS | 0.3142 | 0.001805 | 30.39 | 0.003211 | PASS |
| rulehub.examples.feature-demos.featurefunctionalratesvolume.feature_functional_rates_volume | 3 | PASS | 0.2686 | 0.001427 | 23.96 | 0.00268 | PASS |
| rulehub.examples.feature-demos.featureglobalfunctionsscan.feature_global_functions_scan | 2 | PASS | 1.249 | 0.001032 | 25.66 | 0.003166 | PASS |
| rulehub.examples.feature-demos.featuresymmetryfactorscyclic.feature_symmetry_factors_cyclic | 3 | PASS | 0.2433 | 0.001492 | 27.01 | 0.00199 | PASS |
| rulehub.examples.feature-demos.featuresynthesisdegradationss.feature_synthesis_degradation_ss | 1 | PASS | 0.2509 | 0.001064 | 24.56 | 0.002229 | PASS |
| rulehub.examples.generative.gmraymarcher.gm_ray_marcher | 12 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| rulehub.examples.genetics.geneticbistabilityenergy.genetic_bistability_energy | 12 | PASS | 0.2984 | 0.004262 | 25.94 | 0.00826 | PASS |
| rulehub.examples.genetics.geneticdnareplicationstochastic.genetic_dna_replication_stochastic | 3 | PASS | 0.289 | 0.001101 | 26.82 | 0.001945 | PASS |
| rulehub.examples.genetics.geneticgoodwinoscillator.genetic_goodwin_oscillator | 5 | PASS | 0.287 | 0.003417 | 26.46 | 0.007806 | PASS |
| rulehub.examples.genetics.genetictranslationkinetics.genetic_translation_kinetics | 6 | PASS | 0.2899 | 0.0009481 | 25.61 | 0.001592 | PASS |
| rulehub.examples.genetics.geneticturingpattern1d.genetic_turing_pattern_1d | 8 | PASS | 0.3486 | 0.004594 | 27.1 | 0.006978 | PASS |
| rulehub.examples.meta.metaformalgametheory.meta_formal_game_theory | 2 | PASS | 0.2935 | 0.001001 | 26.52 | 0.001345 | PASS |
| rulehub.examples.meta.metaformalmolecularclock.meta_formal_molecular_clock | 4 | PASS | 0.3005 | 0.0009815 | 25.82 | 0.003768 | PASS |
| rulehub.examples.meta.metaformalpetrinet.meta_formal_petri_net | 4 | PASS | 0.2868 | 0.001017 | 25.58 | 0.001794 | PASS |
| rulehub.examples.meta.mtarithmeticcompiler.mt_arithmetic_compiler | 5 | PASS | 1.338 | 0.003714 | 31.17 | 0.002388 | PASS |
| rulehub.examples.meta.mtbnglinterpreter.mt_bngl_interpreter | 3 | PASS | 0.2792 | 0.001807 | 30.74 | 0.002489 | PASS |
| rulehub.examples.meta.mtmusicsequencer.mt_music_sequencer | 9 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -99 (too much work: it used up its step budget for the whole run, AMIC) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.examples.meta.mtpascaltriangle.mt_pascal_triangle | 15 | PASS | 0.3171 | 0.002891 | 30.75 | 0.003296 | PASS |
| rulehub.examples.meta.mtquine.mt_quine | 4 | PASS | 0.2714 | 0.0005348 | 31.4 | 0.0007228 | PASS |
| rulehub.examples.ml.mlgradientdescent.ml_gradient_descent | 5 | PASS | 1.611 | 0.007433 | 29.52 | 0.003054 | PASS |
| rulehub.examples.ml.mlhopfield.ml_hopfield | 3 | PASS | 1.473 | 0.002697 | 27.42 | 0.001071 | PASS |
| rulehub.examples.ml.mlkmeans.ml_kmeans | 4 | PASS | 21.44 | 0.002045 | 66.1 | 0.0007999 | PASS |
| rulehub.examples.ml.mlqlearning.ml_q_learning | 5 | PASS | 1.78 | 0.006481 | 31.37 | 0.007538 | PASS |
| rulehub.examples.ml.mlsvm.ml_svm | 3 | PASS | 9.198 | 0.0005574 | 60.22 | 0.000276 | PASS |
| rulehub.examples.ml.nnxor.nn_xor | 15 | REFERENCE_FAILED: amici refuted by copasi, run_network |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.examples.physics.phlorenzattractor.ph_lorenz_attractor | 3 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.examples.physics.phnbodygravity.ph_nbody_gravity | 6 | PASS | 1.441 | 0.003738 | 31.43 | 0.004637 | PASS |
| rulehub.examples.physics.phschrodinger.ph_schrodinger | 10 | PASS | 1.564 | 0.0166 | 30.88 | 0.005938 | PASS |
| rulehub.examples.physics.phwaveequation.ph_wave_equation__patched | 10 | DIFF: amici wrong (third engine run_network) |  |  |  |  | withheld: correctness DIFF |
| rulehub.examples.processes.processautophagyflux.process_autophagy_flux | 5 | PASS | 0.2886 | 0.001359 | 27.4 | 0.00233 | PASS |
| rulehub.examples.processes.processcelladhesionstrength.process_cell_adhesion_strength | 6 | PASS | 0.3318 | 0.002504 | 24.94 | 0.003265 | PASS |
| rulehub.examples.processes.processkineticproofreadingtcr.process_kinetic_proofreading_tcr | 9 | PASS | 0.3495 | 0.00326 | 26.32 | 0.005913 | PASS |
| rulehub.examples.processes.processquorumsensingswitch.process_quorum_sensing_switch | 7 | PASS | 0.3145 | 0.002808 | 25.49 | 0.004793 | PASS |
| rulehub.examples.signal-processing.spfouriersynthesizer.sp_fourier_synthesizer | 7 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| rulehub.examples.signal-processing.spimageconvolution.sp_image_convolution | 35 | PASS | 1.28 | 0.001942 | 32.55 | 0.002222 | PASS |
| rulehub.examples.signal-processing.spkalmanfilter.sp_kalman_filter | 6 | PASS | 1.684 | 0.01651 | 29.27 | 0.01238 | PASS |
| rulehub.examples.synbio.synbiobandpassfilter.synbio_band_pass_filter | 4 | PASS | 0.2744 | 0.001916 | 30.5 | 0.003297 | PASS |
| rulehub.examples.synbio.synbiocountermolecular.synbio_counter_molecular | 5 | PASS | 0.3112 | 0.0007125 | 26.98 | 0.001491 | PASS |
| rulehub.examples.synbio.synbioedgedetector.synbio_edge_detector | 3 | PASS | 0.2136 | 0.0003817 | 29.82 | 0.0004607 | PASS |
| rulehub.examples.synbio.synbiologicgatesenzymatic.synbio_logic_gates_enzymatic | 7 | PASS | 0.3074 | 0.001022 | 29.1 | 0.002163 | PASS |
| rulehub.examples.synbio.synbiooscillatorsynchronization.synbio_oscillator_synchronization | 5 | PASS | 0.3013 | 0.0007059 | 25.81 | 0.002042 | PASS |
| rulehub.examples.wacky.wackyalchemystone.wacky_alchemy_stone | 3 | PASS | 0.2739 | 0.001441 | 26.37 | 0.003168 | PASS |
| rulehub.examples.wacky.wackyblackhole.wacky_black_hole | 2 | PASS | 0.2897 | 0.0009663 | 27.03 | 0.001404 | PASS |
| rulehub.examples.wacky.wackybouncingball.wacky_bouncing_ball | 4 | PASS | 0.3029 | 0.001851 | 26.13 | 0.003195 | PASS |
| rulehub.examples.wacky.wackytrafficjamasep.wacky_traffic_jam_asep | 32 | PASS | 0.4403 | 0.001997 | 26.01 | 0.002386 | PASS |
| rulehub.examples.wacky.wackyzombieinfection.wacky_zombie_infection | 3 | PASS | 0.2802 | 0.000891 | 25.13 | 0.001775 | PASS |
| rulehub.published.an2009.an_2009 | 76 | PASS | 1.376 | 0.02828 | 31.35 | 0.04356 | PASS |
| rulehub.published.barua2007.barua_2007 | 149 | PASS | 6.027 | 0.02048 | 58 | 0.02283 | PASS |
| rulehub.published.barua2009.barua_2009__patched | 11 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -99 (too much work: it used up its step budget for the whole run, AMIC) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.barua2013.barua_2013__patched | 409 | PASS | 11.35 | 0.1886 | 223.2 | 0.1887 | PASS |
| rulehub.published.baruabcr2012.baruabcr_2012 | 1122 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.blinov2006.blinov_2006 | 356 | PASS | 19.39 | 0.2336 | 276.5 | 1.241 | PASS |
| rulehub.published.cheemalavagujakstat.cheemalavagu_jak_stat | 53 | PASS | 0.9122 | 0.002775 | 34.41 | 0.003369 | PASS |
| rulehub.published.dreisigmeyer2008.lac_operon_dreisigmeyer2008 | 3 | PASS | 0.4061 | 0.001639 | 26.37 | 0.002807 | PASS |
| rulehub.published.fcerifyn.fceri_fyn | 1281 | REFERENCE_FAILED (amici: crashed: unreadable result (JSONDecodeError: Expecting value: line 1 column 1 (char 0); stopped in: SBML import + C++ co) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.gardner2000.genetic_switch_gardner2000 | 2 | PASS | 0.306 | 0.001643 | 26.37 | 0.002948 | PASS |
| rulehub.published.harmon2017.antigen_pulses_harmon2017 | 23 | PASS | 0.5749 | 0.004488 | 33.49 | 0.01492 | PASS |
| rulehub.published.hat2016.hat_2016 | 53 | PASS | 0.8787 | 0.006775 | 40.22 | 0.009171 | PASS |
| rulehub.published.hlavacek1999.steric_effects_hlavacek1999 | 20 | PASS | 1.555 | 0.001483 | 30.06 | 0.007628 | PASS |
| rulehub.published.hlavacek2001.kinetic_proofreading_hlavacek2001 | 9 | PASS | 0.3588 | 0.002524 | 26.88 | 0.003203 | PASS |
| rulehub.published.hlavacek2018egg.egg | 1 | PASS | 0.2501 | 0.0004097 | 26.21 | 0.0007445 | PASS |
| rulehub.published.hlavacek2018elephant.elephant_efa | 1 | PASS | 0.3691 | 0.0004579 | 26.62 | 0.002608 | PASS |
| rulehub.published.hlavacek2018elephant.elephant_fit | 1 | PASS | 0.3098 | 0.001194 | 28.36 | 0.0073 | PASS |
| rulehub.published.hlavacek2018restructuration.after_scaling | 21 | PASS | 0.4654 | 0.004714 | 26.9 | 0.0072 | PASS |
| rulehub.published.jaruszewiczblonska2023.jaruszewicz-blonska_2023 | 6 | PASS | 0.2541 | 0.0004092 | 26.74 | 0.0008198 | PASS |
| rulehub.published.kocieniewski2012.kocieniewski_2012 | 85 | PASS | 2.748 | 0.01338 | 36.04 | 0.009875 | PASS |
| rulehub.published.korwek2023.korwek_2023 | 53 | PASS | 0.6965 | 0.005117 | 36.36 | 0.01143 | PASS |
| rulehub.published.lang2024.lang_2024 | 73 | PASS | 1.974 | 0.01997 | 40.93 | 0.04489 | PASS |
| rulehub.published.linerk2019.lin_erk_2019 | 34 | PASS | 0.4141 | 0.005909 | 27.4 | 0.01728 | PASS |
| rulehub.published.lintcr2019.lin_tcr_2019 | 37 | PASS | 0.5924 | 0.004882 | 28.78 | 0.01703 | PASS |
| rulehub.published.mitra2019.02-egfr.egfr_ground | 356 | PASS | 19.53 | 0.2279 | 274.1 | 0.2899 | PASS |
| rulehub.published.mitra2019.05-threestep.fit_ade.m1_gen95ind15 | 4 | PASS | 0.2858 | 0.0005819 | 26.42 | 0.0006234 | PASS |
| rulehub.published.mitra2019.05-threestep.fit_de.m1_gen97ind4 | 4 | PASS | 0.2862 | 0.001443 | 27.32 | 0.001616 | PASS |
| rulehub.published.mitra2019.05-threestep.fit_pso.m1_iter95p18 | 4 | PASS | 0.2116 | 0.001421 | 25.5 | 0.001554 | PASS |
| rulehub.published.mitra2019.05-threestep.fit_ss.m1_iter74p0h2 | 4 | PASS | 0.2796 | 0.001459 | 25.69 | 0.001567 | PASS |
| rulehub.published.mitra2019.05-threestep.m1_ground | 4 | PASS | 0.3005 | 0.001409 | 25.69 | 0.001539 | PASS |
| rulehub.published.mitra2019.06-degranulation.fit_ade.model_tofit_gen157ind72 | 23 | PASS | 0.5751 | 0.00421 | 33.42 | 0.01449 | PASS |
| rulehub.published.mitra2019.06-degranulation.fit_de.model_tofit_gen212ind104 | 23 | PASS | 0.5726 | 0.005463 | 33.24 | 0.014 | PASS |
| rulehub.published.mitra2019.06-degranulation.fit_ss.model_tofit_iter137p1h5 | 23 | PASS | 0.6696 | 0.004818 | 34.11 | 0.01497 | PASS |
| rulehub.published.mitra2019.06-degranulation.output_mcmc.model_tofit_iter120596run2 | 23 | PASS | 0.6713 | 0.007519 | 35.12 | 0.02294 | PASS |
| rulehub.published.mitra2019.06-degranulation.output_pt.model_tofit_iter176262run23 | 23 | PASS | 0.6269 | 0.004256 | 33.93 | 0.01432 | PASS |
| rulehub.published.mitra2019.07-egg.fit_ade.egg_gen99ind23 | 1 | PASS | 0.2996 | 0.0004026 | 26.01 | 0.0007402 | PASS |
| rulehub.published.mitra2019.07-egg.fit_de.egg_gen99ind7 | 1 | PASS | 0.261 | 0.0003959 | 26.01 | 0.0007166 | PASS |
| rulehub.published.mitra2019.07-egg.fit_pso.egg_iter94p25 | 1 | PASS | 0.2958 | 0.00041 | 25.73 | 0.0007279 | PASS |
| rulehub.published.mitra2019.07-egg.fit_ss.egg_iter99p7h0 | 1 | PASS | 0.2657 | 0.00104 | 26.49 | 0.00189 | PASS |
| rulehub.published.mitra2019.13-receptor.example5_starting_point | 15 | PASS | 0.5284 | 0.002191 | 26.38 | 0.002077 | PASS |
| rulehub.published.mitra2019.15-igf1r.fit_ade.igf1r_fit_all_gen20ind12 | 27 | PASS | 0.5444 | 0.001595 | 28.03 | 0.001446 | PASS |
| rulehub.published.mitra2019.15-igf1r.fit_de.igf1r_fit_all_gen19ind47 | 27 | PASS | 0.5496 | 0.004156 | 27.68 | 0.003674 | PASS |
| rulehub.published.mitra2019.15-igf1r.fit_pso.igf1r_fit_all_iter16p0 | 27 | PASS | 0.5917 | 0.003734 | 27.73 | 0.003672 | PASS |
| rulehub.published.mitra2019.15-igf1r.fit_ss.igf1r_fit_all_iter6p1h4 | 27 | PASS | 0.6208 | 0.004348 | 26.9 | 0.00369 | PASS |
| rulehub.published.mitra2019.18-mapk.fit_ade.scaff-22_tofit_gen25ind40 | 85 | PASS | 2.806 | 0.01559 | 38.58 | 0.0137 | PASS |
| rulehub.published.mitra2019.18-mapk.fit_de.scaff-22_tofit_gen11ind20 | 85 | PASS | 2.763 | 0.02386 | 39.52 | 0.02033 | PASS |
| rulehub.published.mitra2019.18-mapk.fit_pso.scaff-22_tofit_iter17p14 | 85 | PASS | 2.765 | 0.01596 | 37.9 | 0.01308 | PASS |
| rulehub.published.mitra2019.18-mapk.fit_ss.scaff-22_tofit_iter28p2h5 | 85 | PASS | 2.703 | 0.01604 | 38.92 | 0.01342 | PASS |
| rulehub.published.mitra2019.18-mapk.scaff-22_ground | 85 | PASS | 2.711 | 0.01561 | 37.96 | 0.01314 | PASS |
| rulehub.published.mitra2019.19-raf-constraint.fit_ade.rafi_gen1ind9 | 6 | PASS | 0.3314 | 0.002723 | 27.92 | 0.004027 | PASS |
| rulehub.published.mitra2019.19-raf-constraint.fit_de.rafi_gen3ind25 | 6 | PASS | 0.3502 | 0.002695 | 28.31 | 0.003941 | PASS |
| rulehub.published.mitra2019.19-raf-constraint.fit_pso.rafi_iter1p15 | 6 | PASS | 0.3328 | 0.00257 | 27.32 | 0.003728 | PASS |
| rulehub.published.mitra2019.19-raf-constraint.fit_ss.rafi_iter2p5h1 | 6 | PASS | 0.2411 | 0.001783 | 27.99 | 0.002508 | PASS |
| rulehub.published.mitra2019.20-raf-constraint4.fit_ade.rafi_gen7ind22 | 6 | PASS | 0.3349 | 0.00421 | 27.91 | 0.006199 | PASS |
| rulehub.published.mitra2019.20-raf-constraint4.fit_de.rafi_gen0ind36 | 6 | PASS | 0.2513 | 0.001033 | 28.2 | 0.001541 | PASS |
| rulehub.published.mitra2019.20-raf-constraint4.fit_pso.rafi_iter4p27 | 6 | PASS | 0.2409 | 0.004111 | 27.68 | 0.005972 | PASS |
| rulehub.published.mitra2019.20-raf-constraint4.fit_ss.rafi_iter2p0h1 | 6 | PASS | 0.2826 | 0.003636 | 28.33 | 0.005248 | PASS |
| rulehub.published.mitra2019.24-jnk.fit_ade.jnkmodel_180724_bnf_gen22ind34 | 66 | REFERENCE_FAILED: amici refuted by copasi, run_network |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.24-jnk.fit_de.jnkmodel_180724_bnf_gen43ind6 | 66 | REFERENCE_FAILED: amici refuted by copasi, run_network |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.24-jnk.fit_pso.jnkmodel_180724_bnf_iter127p71 | 66 | REFERENCE_FAILED: amici refuted by copasi, run_network |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.24-jnk.fit_ss.jnkmodel_180724_bnf_iter29p0h4 | 66 | REFERENCE_FAILED: amici refuted by copasi, run_network |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.31-elephant.fit_ade.elephant_simplex_iter29_pt43-2 | 1 | PASS | 0.2831 | 0.001155 | 26.3 | 0.007169 | PASS |
| rulehub.published.mitra2019.31-elephant.fit_de.elephant_simplex_iter2_pt53-2 | 1 | PASS | 0.2986 | 0.001183 | 26.13 | 0.00723 | PASS |
| rulehub.published.mitra2019.31-elephant.fit_pso.elephant_simplex_init0 | 1 | PASS | 0.2986 | 0.001161 | 25.91 | 0.007136 | PASS |
| rulehub.published.mitra2019.31-elephant.fit_ss.elephant_simplex_init0 | 1 | PASS | 0.3233 | 0.001175 | 27.47 | 0.007395 | PASS |
| rulehub.published.mitra2019likelihood.model_ground | 23 | PASS | 0.5652 | 0.004781 | 32.88 | 0.005831 | PASS |
| rulehub.published.mitra2019rab.rab_mon1ccz1_ox | 38 | PASS | 1.02 | 0.01263 | 31.52 | 0.013 | PASS |
| rulehub.published.mitra2019rab.rab_rab5_ox | 38 | PASS | 1.03 | 0.0109 | 31.09 | 0.01354 | PASS |
| rulehub.published.mitra2019rab.rab_rab7_ox | 38 | PASS | 1.019 | 0.01676 | 31.3 | 0.0203 | PASS |
| rulehub.published.mitra2019rab.rab_wt | 38 | PASS | 1.04 | 0.01248 | 31.4 | 0.01302 | PASS |
| rulehub.published.mukhopadhyay2013.mukhopadhyay_2013 | 53 | PASS | 0.7848 | 0.001295 | 28.23 | 0.002525 | PASS |
| rulehub.published.ordyan2020.mcamkiicaspike.mcamkii_ca_spike | 375 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| rulehub.published.pekalski2013.pekalski_2013 | 30 | PASS | 0.4248 | 0.00241 | 33.44 | 0.009822 | PASS |
| rulehub.published.pybionetgen.core.model.model | 23 | PASS | 0.581 | 0.006901 | 33.1 | 0.02197 | PASS |
| rulehub.published.pybionetgen.core.parabolaground.parabola_ground | 1 | PASS | 0.2637 | 0.001312 | 25.72 | 0.007074 | PASS |
| rulehub.published.pybionetgen.core.polynomialground.polynomial_ground | 1 | PASS | 0.2977 | 0.001297 | 25.47 | 0.008809 | PASS |
| rulehub.published.pybionetgen.core.rafiground.rafi_ground | 6 | PASS | 0.2505 | 0.002636 | 26.97 | 0.003713 | PASS |
| rulehub.published.pybionetgen.tests.errnofrees.errnofrees | 7 | PASS | 0.3136 | 0.002165 | 28.07 | 0.002489 | PASS |
| rulehub.published.pybionetgen.tests.nofrees.no_frees | 1 | REFERENCE_FAILED: amici refuted by copasi, run_network |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.pybionetgen.tests.parabola_bngl_files_special_cases_model_check.parabola | 1 | REFERENCE_FAILED: amici refuted by copasi, run_network |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.pybionetgen.tests.simpleaddactions.simple_addactions | 7 | PASS | 0.3023 | 0.001389 | 26.14 | 0.001358 | PASS |
| rulehub.published.pybionetgen.tests.simpleanswer.simple_answer | 7 | PASS | 0.3155 | 0.001508 | 26.19 | 0.001769 | PASS |
| rulehub.published.pybionetgen.tests.simplegenonly.simple_genonly | 7 | PASS | 0.3211 | 0.001388 | 25.63 | 0.001922 | PASS |
| rulehub.published.rulebasedegfrtutorial.rule_based_egfr_tutorial | 106 | PASS | 4.419 | 0.03038 | 47.12 | 0.04082 | PASS |
| rulehub.published.salazar-cavazos2019.190127_cho_egfr_best-fit | 75 | PASS | 5.687 | 0.01009 | 52.82 | 0.0103 | PASS |
| rulehub.published.salazar-cavazos2019.190127_cho_egfr_epigen | 75 | PASS | 5.566 | 0.01791 | 51.01 | 0.05824 | PASS |
| rulehub.published.salazar-cavazos2019.190127_cho_egfr_sensitivity | 75 | PASS | 5.675 | 0.01513 | 51.98 | 0.01496 | PASS |
| rulehub.published.salazar-cavazos2019.190127_cho_ha_egfr_l858r | 75 | PASS | 5.67 | 0.01632 | 51.14 | 0.03194 | PASS |
| rulehub.published.salazar-cavazos2019.190127_hela | 75 | PASS | 5.624 | 0.01422 | 50.98 | 0.05916 | PASS |
| rulehub.published.salazar-cavazos2019.190127_hmec | 75 | PASS | 5.593 | 0.01 | 51.52 | 0.01939 | PASS |
| rulehub.published.salazar-cavazos2019.190127_mcf10a | 75 | PASS | 5.652 | 0.009461 | 50.88 | 0.03795 | PASS |
| rulehub.published.vilar2002b.vilar_2002b | 10 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.vilar2002c.vilar_2002c | 12 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.zhang2021.zhang_2021 | 150 | PASS | 3.162 | 0.005902 | 53.71 | 0.01195 | PASS |
| rulehub.tutorials.caoscillatefunc.caoscillate_func | 4 | PASS | 0.333 | 0.005578 | 31.16 | 0.008347 | PASS |
| rulehub.tutorials.caoscillatesat.caoscillate_sat | 4 | PASS | 0.3268 | 0.002944 | 31.51 | 0.004399 | PASS |
| rulehub.tutorials.egfrnet.egfr_net | 356 | PASS | 19.52 | 0.2044 | 275.2 | 0.3566 | PASS |
| rulehub.tutorials.egfrnetred.egfr_net_red | 40 | PASS | 0.8398 | 0.007503 | 29.98 | 0.005387 | PASS |
| rulehub.tutorials.energyexample1.energy_example1 | 11 | PASS | 0.2946 | 0.001126 | 27.21 | 0.005243 | PASS |
| rulehub.tutorials.example1.example1 | 14 | PASS | 0.4432 | 0.002767 | 24.73 | 0.002738 | PASS |
| rulehub.tutorials.general.quasiequilibrium.quasi_equilibrium | 3 | PASS | 0.2778 | 0.001642 | 26.92 | 0.004938 | PASS |
| rulehub.tutorials.localfunc.localfunc | 7 | PASS | 0.3366 | 0.001899 | 31.54 | 0.002253 | PASS |
| rulehub.tutorials.motivatingexample.motivating_example | 78 | PASS | 2.437 | 0.008302 | 42.2 | 0.01129 | PASS |
| rulehub.tutorials.motivatingexamplecbngl.motivating_example_cbngl | 78 | PASS | 2.31 | 0.01397 | 41.1 | 0.01996 | PASS |
| rulehub.tutorials.mwc.mwc | 22 | PASS | 0.4758 | 0.004385 | 28.38 | 0.006737 | PASS |
| rulehub.tutorials.nativetutorials.ab.ab | 3 | PASS | 0.2889 | 0.001466 | 26.37 | 0.002907 | PASS |
| rulehub.tutorials.nativetutorials.abc.abc | 3 | PASS | 0.2933 | 0.001471 | 25.73 | 0.002952 | PASS |
| rulehub.tutorials.nativetutorials.abcscan.abc_scan | 3 | PASS | 0.2898 | 0.00139 | 25.96 | 0.001686 | PASS |
| rulehub.tutorials.nativetutorials.abp.abp | 4 | PASS | 0.2753 | 0.003026 | 26.72 | 0.009933 | PASS |
| rulehub.tutorials.nativetutorials.abpapprox.abp_approx | 3 | PASS | 0.2974 | 0.001879 | 31.55 | 0.008076 | PASS |
| rulehub.tutorials.nativetutorials.bab.bab | 4 | PASS | 0.3468 | 0.0006396 | 26.61 | 0.001207 | PASS |
| rulehub.tutorials.nativetutorials.babcoop.bab_coop | 4 | PASS | 0.2954 | 0.001613 | 25.34 | 0.002958 | PASS |
| rulehub.tutorials.nativetutorials.babscan.bab_scan | 4 | PASS | 0.2587 | 0.001563 | 27.36 | 0.001775 | PASS |
| rulehub.tutorials.nativetutorials.birthdeath.birth-death | 1 | PASS | 0.2636 | 0.0005603 | 26.23 | 0.001672 | PASS |
| rulehub.tutorials.nativetutorials.complexdegradation.complexdegradation | 6 | PASS | 0.2676 | 0.001357 | 26.19 | 0.001745 | PASS |
| rulehub.tutorials.nativetutorials.egfrsimple.egfr_simple | 22 | PASS | 0.6171 | 0.002919 | 28.48 | 0.002599 | PASS |
| rulehub.tutorials.nativetutorials.fceriji.fceri_ji | 354 | PASS | 16.88 | 0.128 | 239.3 | 0.3471 | PASS |
| rulehub.tutorials.nativetutorials.fceriviz.fceri_viz | 257 | PASS | 12.2 | 0.0674 | 240.4 | 0.2636 | PASS |
| rulehub.tutorials.nativetutorials.gk.gk | 2 | PASS | 0.2673 | 0.001238 | 26.18 | 0.002068 | PASS |
| rulehub.tutorials.nativetutorials.lisman.lisman | 4 | PASS | 0.2977 | 0.001872 | 24.34 | 0.003289 | PASS |
| rulehub.tutorials.nativetutorials.lismanbifurcate.lisman_bifurcate | 4 | PASS | 0.2911 | 0.0006803 | 24.2 | 0.0006274 | PASS |
| rulehub.tutorials.nativetutorials.lr.lr | 3 | PASS | 0.2854 | 0.001017 | 26.97 | 0.003229 | PASS |
| rulehub.tutorials.nativetutorials.lrcomp.lr_comp | 3 | PASS | 0.2226 | 0.00148 | 27.14 | 0.004551 | PASS |
| rulehub.tutorials.nativetutorials.lrr.lrr | 4 | PASS | 0.3168 | 0.001953 | 26.11 | 0.005099 | PASS |
| rulehub.tutorials.nativetutorials.lrrcomp.lrr_comp | 4 | PASS | 0.2889 | 0.0007718 | 27.01 | 0.002057 | PASS |
| rulehub.tutorials.nativetutorials.lv.lv | 2 | PASS | 0.2663 | 0.004288 | 25.72 | 0.009719 | PASS |
| rulehub.tutorials.nativetutorials.lvcomp.lv_comp | 2 | PASS | 0.2798 | 0.006968 | 25.3 | 0.01482 | PASS |
| rulehub.tutorials.nativetutorials.organelletransport.organelle_transport | 11 | PASS | 0.3315 | 0.001224 | 26.77 | 0.004031 | PASS |
| rulehub.tutorials.nativetutorials.organelletransportstruct.organelle_transport_struct | 11 | PASS | 0.247 | 0.001954 | 27.99 | 0.006334 | PASS |
| rulehub.tutorials.nativetutorials.sir.sir | 3 | PASS | 0.2603 | 0.0007666 | 26.39 | 0.001311 | PASS |
| rulehub.tutorials.nativetutorials.toggle.toggle | 2 | PASS | 0.2672 | 0.001594 | 26.91 | 0.001392 | PASS |
| rulehub.tutorials.nativetutorials.visualize.visualize | 15 | PASS | 0.4165 | 0.003234 | 24.39 | 0.003997 | PASS |
| rulehub.tutorials.nfkb.nfkb | 22 | PASS | 0.4513 | 0.007345 | 33.47 | 0.01044 | PASS |
| rulehub.tutorials.nfkbillustratingprotocols.nfkb_illustrating_protocols | 22 | PASS | 0.4985 | 0.007388 | 33.7 | 0.01046 | PASS |
| rulehub.tutorials.simplesystem.simple_system | 4 | PASS | 0.207 | 0.002289 | 25.94 | 0.002655 | PASS |
| rulehub.tutorials.testangsynthesissimple.test_ang_synthesis_simple | 5 | PASS | 0.2475 | 0.0008739 | 30.36 | 0.001099 | PASS |
| rulehub.tutorials.testmratio.test_mratio | 3 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| rulehub.tutorials.testsat.test_sat | 3 | PASS | 0.3021 | 0.001831 | 31.12 | 0.001774 | PASS |
| rulehub.tutorials.testsynthesiscbnglsimple.test_synthesis_cbngl_simple | 6 | PASS | 0.2652 | 0.0009894 | 30.7 | 0.001313 | PASS |
| rulehub.tutorials.testsynthesiscomplexsourcecbngl.test_synthesis_complex_source_cbngl | 8 | PASS | 0.2577 | 0.0004043 | 32.18 | 0.0005294 | PASS |
| rulehub.tutorials.univsynth.univ_synth | 9 | PASS | 0.2883 | 0.0004443 | 30.23 | 0.0003925 | PASS |
| rulemonkey.tests.cpp.negative_rate_clamp_model | 2 | PASS | 0.2695 | 0.001818 | 27.11 | 0.002328 | PASS |
| rulemonkey.tests.models.nfsim_basicmodels.v29 | 1 | PASS | 0.2622 | 0.0008004 | 25.6 | 0.001055 | PASS |
| rulemonkey.tests.models.nfsim_basicmodels.v30 | 2 | PASS | 0.2546 | 0.0009175 | 29.2 | 0.001179 | PASS |
| rulemonkey.tests.models.nfsim_basicmodels.v32 | 3 | PASS | 0.2464 | 0.0007399 | 30.79 | 0.0009719 | PASS |

Structure not shown on 9 of 585 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

