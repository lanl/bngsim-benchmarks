## amici-sens-net: BNGsim vs AMICI: full forward sensitivities on SBML exported from BNG .net

585 of 585 models have a correctness result: BAD_TEST 14, DIFF 2, PASS 470, REFERENCE_FAILED 79, TIMEOUT 1, UNSUPPORTED 19.
DIFF attributions by the sweep's checks: attributed: amici 1, attributed: bngsim 1.
amici refuted by other engines (REFERENCE_FAILED): 1.
Timed where both agreed: 466 models.
- other/bngsim warm solve, geometric mean 2.2 (95% CI 2.09-2.31; 466 models)
- other/bngsim pre-simulation, geometric mean 20.6 (95% CI 19.1-22.2; 461 models; 5 left out, whose compile came from a stored build, measured where it was built)
- other_ode/bngsim_ode warm solve, geometric mean 1.89 (95% CI 1.82-1.98; 466 models)

| model | species | finding | bngsim pre-sim s | bngsim solve s | other pre-sim s | other solve s | bngsim_ode pre-sim s | bngsim_ode solve s | timing |
|---|---:|---|---:|---:|---:|---:|---:|---:|---|
| bngl_models.my_models.nf.bug_states_break_rb_plotting | 6 | PASS | 1.448 | 0.003576 | 28.09 | 0.008356 | 0.2625 | 0.0007704 | PASS |
| bngl_models.my_models.ode.4var_model | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -12) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.4var_model_with_fdc | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.a_plus_b_2 | 9 | PASS | 1.381 | 0.004974 | 26.01 | 0.01017 | 0.1904 | 0.0009825 | PASS |
| bngl_models.my_models.ode.actcells_v11b | 11 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -3) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.after_bunching | 97 | PASS | 14.06 | 0.1156 | 50.58 | 0.4518 | 7.556 | 0.01452 | PASS |
| bngl_models.my_models.ode.after_decoupling | 6 | PASS | 1.545 | 0.003831 | 28.43 | 0.00843 | 0.3006 | 0.0007675 | PASS |
| bngl_models.my_models.ode.after_scaling_test | 21 | PASS | 2.065 | 0.01901 | 28.37 | 0.05927 | 0.4862 | 0.001671 | PASS |
| bngl_models.my_models.ode.air_travel_model | 6 | PASS | 0.356 | 0.007474 | 27.19 | 0.01338 | 0.2708 | 0.001138 | PASS |
| bngl_models.my_models.ode.all_data_v3_scatter_search | 9 | PASS | 2 | 0.05696 | 42.91 | 0.132 | 0.4089 | 0.004052 | PASS |
| bngl_models.my_models.ode.ampk_assembly_v1 | 47 | PASS | 3.309 | 0.027 | 29.28 | 0.06299 | 0.6573 | 0.002094 | PASS |
| bngl_models.my_models.ode.asymp | 3 | PASS | 1.537 | 0.007669 | 217 | 0.004129 | 0.2354 | 0.00261 | PASS |
| bngl_models.my_models.ode.atg_activation_v1 | 9 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.atg_activation_v2 | 14 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.atg_model_v12 | 9 | UNSUPPORTED (amici, bngsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| bngl_models.my_models.ode.atg_model_v14 | 9 | UNSUPPORTED (amici, bngsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| bngl_models.my_models.ode.atg_model_v16 | 4 | UNSUPPORTED (amici, bngsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| bngl_models.my_models.ode.atg_model_v2 | 185 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.atg_model_v7 | 4 | PASS | 3.902 | 0.06017 | 431.5 | 0.03146 | 0.2735 | 0.003902 | PASS |
| bngl_models.my_models.ode.atg_update_mtorc1_assembly_more_complete_scheme | 10 | PASS | 1.533 | 0.008593 | 27.53 | 0.01864 | 0.2962 | 0.0009662 | PASS |
| bngl_models.my_models.ode.atg_update_mtorc1_assembly_v1 | 14 | PASS | 1.871 | 0.01237 | 28.83 | 0.04656 | 0.3945 | 0.001702 | PASS |
| bngl_models.my_models.ode.avdyn | 4 | PASS | 1.417 | 0.006222 | 33.21 | 0.01216 | 0.2943 | 0.001037 | PASS |
| bngl_models.my_models.ode.avdyn2_ok | 5 | PASS | 1.689 | 0.009895 | 33.39 | 0.01892 | 0.3179 | 0.0007902 | PASS |
| bngl_models.my_models.ode.avdyn4 | 3 | PASS | 1.626 | 0.008141 | 29.86 | 0.01554 | 0.3454 | 0.0006233 | PASS |
| bngl_models.my_models.ode.avdyn6 | 3 | PASS | 1.665 | 0.007184 | 30.18 | 0.01246 | 0.2576 | 0.001139 | PASS |
| bngl_models.my_models.ode.basal_egfr_signaling_hela_s3 | 355 | PASS | 56.08 | 1.767 | 644.7 | 5.595 | 19.24 | 0.1837 | PASS |
| bngl_models.my_models.ode.basal_receptor_signaling | 355 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.before_bunching | 593 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.before_decoupling | 8 | PASS | 0.4782 | 0.003578 | 25.35 | 0.006535 | 0.232 | 0.0006289 | PASS |
| bngl_models.my_models.ode.before_scaling | 31 | PASS | 2.496 | 0.03123 | 28.36 | 0.1114 | 0.4763 | 0.002336 | PASS |
| bngl_models.my_models.ode.bergpurcell_v2 | 3 | PASS | 1.83 | 0.002495 | 27.65 | 0.005926 | 0.2982 | 0.0003839 | PASS |
| bngl_models.my_models.ode.bergpurcell_v3 | 4 | PASS | 2.009 | 0.003229 | 26.24 | 0.006085 | 0.3026 | 0.0004595 | PASS |
| bngl_models.my_models.ode.bergpurcell_v4 | 4 | PASS | 2.065 | 0.00362 | 27.72 | 0.007585 | 0.3292 | 0.0004835 | PASS |
| bngl_models.my_models.ode.bertalanffy | 2 | PASS | 1.687 | 0.003887 | 26.93 | 0.008333 | 0.2159 | 0.0008569 | PASS |
| bngl_models.my_models.ode.binding_dnp_bsa | 17 | PASS | 0.7704 | 0.005567 | 25.23 | 0.01631 | 0.4514 | 0.00154 | PASS |
| bngl_models.my_models.ode.bngl_book_testing | 3 | PASS | 0.2801 | 0.003331 | 26.75 | 0.006786 | 0.2581 | 0.001467 | PASS |
| bngl_models.my_models.ode.bogdan_1 | 1 | PASS | 0.7952 | 0.003904 | 29.4 | 0.007249 | 0.2567 | 0.000514 | PASS |
| bngl_models.my_models.ode.boris_model2_check_v1 | 1 | PASS | 1.569 | 0.001604 | 24.92 | 0.00924 | 0.2332 | 0.0003866 | PASS |
| bngl_models.my_models.ode.boris_model3_check_v1 | 2 | PASS |  |  |  |  | 0.368 | 0.0003142 | PASS |
| bngl_models.my_models.ode.bp | 8 | PASS | 2.426 | 0.005622 | 27.07 | 0.01129 | 0.3685 | 0.0006305 | PASS |
| bngl_models.my_models.ode.bp_dct | 6 | PASS | 1.748 | 0.003142 | 25.22 | 0.006292 | 0.2606 | 0.0004669 | PASS |
| bngl_models.my_models.ode.bp_theory_dct | 10 | PASS | 2.428 | 0.007306 | 33.31 | 0.01793 | 0.3603 | 0.000715 | PASS |
| bngl_models.my_models.ode.calcium2 | 3 | PASS | 1.834 | 0.01312 | 33.1 | 0.02675 | 0.278 | 0.001101 | PASS |
| bngl_models.my_models.ode.cam_ca_interaction_v1_1 | 3 | PASS | 1.701 | 0.01322 | 30.19 | 0.02741 | 0.2219 | 0.001479 | PASS |
| bngl_models.my_models.ode.cam_kras4b_pi3k_v1 | 10 | PASS | 1.555 | 0.00824 | 27.7 | 0.0158 | 0.4494 | 0.0007792 | PASS |
| bngl_models.my_models.ode.cam_kras4b_pi3k_v5 | 45 | PASS | 7.087 | 0.5535 | 34.66 | 1.386 | 0.881 | 0.01435 | PASS |
| bngl_models.my_models.ode.caoscillate_sat_2 | 4 | PASS | 1.707 | 0.02736 | 31.07 | 0.055 | 0.4009 | 0.002809 | PASS |
| bngl_models.my_models.ode.catalysis | 10 | UNSUPPORTED (amici, bngsim: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| bngl_models.my_models.ode.check_scaling | 10 | PASS | 1.773 | 0.01391 | 29.12 | 0.04209 | 0.3538 | 0.001415 | PASS |
| bngl_models.my_models.ode.compressed_model_hela | 577 | PASS | 61.34 | 0.5065 | 655.9 | 0.9591 | 12.27 | 0.04598 | PASS |
| bngl_models.my_models.ode.compression_v1 | 8 | PASS | 0.4244 | 0.007721 | 25.09 | 0.01572 | 0.2238 | 0.001011 | PASS |
| bngl_models.my_models.ode.continue | 5 | PASS | 0.4163 | 0.001349 | 32.25 | 0.00245 | 0.3093 | 0.000589 | PASS |
| bngl_models.my_models.ode.corrected_mapk | 34 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.db_3rd_order_energybngl_v1 | 10 | PASS | 2.319 | 0.01719 | 28.93 | 0.03005 | 0.3573 | 0.0008169 | PASS |
| bngl_models.my_models.ode.decay | 3 | PASS | 1.365 | 0.001837 | 28.48 | 0.003872 | 0.2791 | 0.0008061 | PASS |
| bngl_models.my_models.ode.degradation_test_2 | 11 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.detailed_balance | 5 | PASS | 1.959 | 0.01326 | 31.54 | 0.0387 | 0.3275 | 0.0008957 | PASS |
| bngl_models.my_models.ode.df3_assembly_surface | 13 | PASS | 1.79 | 0.07712 | 28.79 | 0.1951 | 0.3262 | 0.004577 | PASS |
| bngl_models.my_models.ode.df3_dissociation | 4 | PASS | 0.4315 | 0.01131 | 27.35 | 0.05651 | 0.3082 | 0.001124 | PASS |
| bngl_models.my_models.ode.dimer_phos2 | 16 | PASS | 1.784 | 0.0111 | 36.21 | 0.01495 | 0.4247 | 0.0009741 | PASS |
| bngl_models.my_models.ode.diversity | 8 | PASS | 1.535 | 0.03087 | 29.49 | 0.07068 | 0.2856 | 0.002813 | PASS |
| bngl_models.my_models.ode.double_exp | 4 | PASS | 1.419 | 0.002032 | 28.59 | 0.00473 | 0.2709 | 0.0004875 | PASS |
| bngl_models.my_models.ode.eff_val | 10 | PASS | 1.562 | 0.006518 | 28.33 | 0.01795 | 0.3027 | 0.0009265 | PASS |
| bngl_models.my_models.ode.eff_val_v4 | 15 | PASS | 3.082 | 0.01837 | 28.27 | 0.03553 | 0.3291 | 0.001168 | PASS |
| bngl_models.my_models.ode.egfr_net_6 | 356 | PASS | 37.84 | 3.801 | 284.8 | 7.514 | 19.46 | 0.1739 | PASS |
| bngl_models.my_models.ode.egfr_net_red_1 | 40 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.egfr_path | 18 | PASS | 0.6623 | 0.01642 | 26.02 | 0.01938 | 0.3345 | 0.0005471 | PASS |
| bngl_models.my_models.ode.egfr_path_1 | 18 | PASS | 0.7047 | 0.01622 | 24.6 | 0.01908 | 0.3472 | 0.0005406 | PASS |
| bngl_models.my_models.ode.eid_v2_current_code_params | 26 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.eid_vs_rbm_18feb2022 | 53 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.elephant_9 | 1 | PASS | 2.613 | 0.003509 | 28.39 | 0.01106 | 0.1966 | 0.0005363 | PASS |
| bngl_models.my_models.ode.erlang | 13 | PASS | 0.4358 | 0.003637 | 24.55 | 0.007273 | 0.3012 | 0.001424 | PASS |
| bngl_models.my_models.ode.errnofrees | 7 | PASS | 1.482 | 0.005153 | 28.47 | 0.02075 | 0.2813 | 0.0006912 | PASS |
| bngl_models.my_models.ode.error_with_too-much-nesting_5 | 2 | PASS | 1.232 | 0.00106 | 26.97 | 0.006156 | 0.2418 | 0.0003151 | PASS |
| bngl_models.my_models.ode.example | 19 | PASS | 1.935 | 0.01594 | 27.33 | 0.03716 | 0.4039 | 0.001666 | PASS |
| bngl_models.my_models.ode.examplemodel3 | 156 | PASS | 11.19 | 0.3848 | 62.03 | 1.197 | 8.934 | 0.02954 | PASS |
| bngl_models.my_models.ode.examplemodel4_v6 | 2 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.exclude_test | 3 | PASS | 0.3393 | 0.001768 | 31.56 | 0.007259 | 0.272 | 0.0005809 | PASS |
| bngl_models.my_models.ode.fceri_ji | 354 | PASS | 34.67 | 2.173 | 259.7 | 6.181 | 17.31 | 0.2956 | PASS |
| bngl_models.my_models.ode.fceri_ji_4 | 354 | PASS | 34.78 | 2.154 | 263.4 | 6.151 | 17.26 | 0.2924 | PASS |
| bngl_models.my_models.ode.fceri_ji_red_3 | 172 | PASS | 9.588 | 0.5248 | 75.33 | 1.359 | 11.21 | 0.05767 | PASS |
| bngl_models.my_models.ode.fdc_acd21_v1 | 19 | PASS | 2.582 | 0.03366 | 34.72 | 0.08725 | 0.4 | 0.00347 | PASS |
| bngl_models.my_models.ode.filamentation_blue_v1 | 24 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -99 (too much work: it used up its step budget for the whole run, AMIC) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.file | 8 | PASS | 0.4627 | 0.004878 | 24.79 | 0.01018 | 0.2309 | 0.0006842 | PASS |
| bngl_models.my_models.ode.fixedabundance | 15 | PASS | 1.562 | 0.005978 | 34.4 | 0.01352 | 0.3112 | 0.0006118 | PASS |
| bngl_models.my_models.ode.flu_dynamics_v1 | 14 | PASS | 1.448 | 0.01977 | 31.64 | 0.0684 | 0.3697 | 0.001415 | PASS |
| bngl_models.my_models.ode.forward_sens_anal | 4 | PASS | 1.446 | 0.002536 | 26.49 | 0.006556 | 0.2565 | 0.0005681 | PASS |
| bngl_models.my_models.ode.fqual_v1 | 1 | PASS | 0.8582 | 0.002248 | 26.69 | 0.003677 | 0.3014 | 0.0008696 | PASS |
| bngl_models.my_models.ode.full_model_v1 | 19 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.harmonicoscillator | 26 | PASS | 2.218 | 0.0128 | 28.93 | 0.03216 | 0.5587 | 0.001916 | PASS |
| bngl_models.my_models.ode.harmonicoscillator_redo_v1__patched | 27 | PASS | 2.452 | 0.01195 | 28.44 | 0.02708 | 0.3605 | 0.001392 | PASS |
| bngl_models.my_models.ode.haugh2b | 12 | PASS | 1.583 | 0.008272 | 28.04 | 0.01205 | 0.3501 | 0.0008667 | PASS |
| bngl_models.my_models.ode.haugh2b_1 | 12 | PASS | 1.707 | 0.008284 | 27.8 | 0.01202 | 0.3227 | 0.0008573 | PASS |
| bngl_models.my_models.ode.heise | 5 | PASS | 0.3591 | 0.005196 | 24.81 | 0.008126 | 0.2854 | 0.001276 | PASS |
| bngl_models.my_models.ode.hiv_v1 | 11 | PASS | 1.547 | 0.003414 | 26.22 | 0.006353 | 0.2646 | 0.0008725 | PASS |
| bngl_models.my_models.ode.hiv_v1_1 | 130 | PASS | 15.95 | 0.1412 | 65.79 | 0.5123 | 5.952 | 0.03036 | PASS |
| bngl_models.my_models.ode.hiv_v2 | 22 | PASS | 2.271 | 0.008623 | 29.07 | 0.02903 | 0.377 | 0.001689 | PASS |
| bngl_models.my_models.ode.homodimerization | 3 | PASS | 2.067 | 0.004462 | 28.68 | 0.01013 | 0.3138 | 0.001115 | PASS |
| bngl_models.my_models.ode.ige | 9 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.ige_v3_it_works | 63 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.ige_v3_naturalonly | 36 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.ige_v3_restructonly | 27 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.igf1r_model_v1 | 589 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.immob_compart_v1 | 58 | PASS | 3.645 | 0.1075 | 35.78 | 0.2841 | 0.4248 | 0.007374 | PASS |
| bngl_models.my_models.ode.immob_unavailr_v2 | 32 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.immob_unavailr_v4 | 62 | PASS | 3.895 | 0.1149 | 43.99 | 0.3403 | 0.4692 | 0.008223 | PASS |
| bngl_models.my_models.ode.immob_unavailr_v6 | 30 | PASS | 2.716 | 0.06673 | 35.48 | 0.1766 | 0.3033 | 0.005001 | PASS |
| bngl_models.my_models.ode.inhibitors | 2 | PASS | 1.276 | 0.0007112 | 26.38 | 0.001208 | 0.2256 | 0.0002327 | PASS |
| bngl_models.my_models.ode.inhibitors_1 | 13 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.inhibitors_v2 | 8 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.issue_198_short | 4 | PASS |  |  |  |  | 0.2763 | 0.0005562 | PASS |
| bngl_models.my_models.ode.italymodel_v7 | 29 | UNSUPPORTED (amici, bngsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| bngl_models.my_models.ode.junk | 30 | PASS | 4.03 | 0.04229 | 34.27 | 0.3105 | 0.3847 | 0.002823 | PASS |
| bngl_models.my_models.ode.junk_2 | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.kholodenko_2000 | 8 | PASS | 2.201 | 0.2145 | 28.73 | 0.2954 | 0.3821 | 0.00386 | PASS |
| bngl_models.my_models.ode.kholodenko_2000_wsh | 8 | PASS | 2.035 | 0.04194 | 28.09 | 0.1126 | 0.3703 | 0.001246 | PASS |
| bngl_models.my_models.ode.kinetics_mb1n | 5 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -12) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.kp | 38 | PASS | 2.93 | 0.0261 | 31.45 | 0.08388 | 0.5544 | 0.002148 | PASS |
| bngl_models.my_models.ode.l_plus_r_v2 | 6 | PASS | 1.347 | 0.009447 | 26.32 | 0.04629 | 0.2251 | 0.0009414 | PASS |
| bngl_models.my_models.ode.l_plus_r_v3b | 96 | PASS | 8.454 | 0.06741 | 35.72 | 0.2512 | 1.974 | 0.006194 | PASS |
| bngl_models.my_models.ode.length | 8 | PASS | 1.251 | 0.001614 | 26.22 | 0.003237 | 0.2106 | 0.0007555 | PASS |
| bngl_models.my_models.ode.lifetime | 5 | PASS | 1.361 | 0.007363 | 27.75 | 0.01737 | 0.2405 | 0.0014 | PASS |
| bngl_models.my_models.ode.line_continuation | 3 | PASS | 1.588 | 0.001941 | 29 | 0.004375 | 0.3112 | 0.0004422 | PASS |
| bngl_models.my_models.ode.linear | 1 | PASS | 0.2896 | 0.0004494 | 25.56 | 0.000345 | 0.2543 | 0.0002293 | PASS |
| bngl_models.my_models.ode.localfunc_2 | 3 | PASS | 1.346 | 0.001643 | 26.5 | 0.002324 | 0.2761 | 0.0004241 | PASS |
| bngl_models.my_models.ode.localfunc_3 | 6 | PASS | 1.394 | 0.00252 | 26.46 | 0.004616 | 0.322 | 0.0006471 | PASS |
| bngl_models.my_models.ode.lr_binding | 10 | PASS | 2.089 | 0.01688 | 28.82 | 0.07187 | 0.3525 | 0.00116 | PASS |
| bngl_models.my_models.ode.lv_1 | 2 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.m15 | 31 | PASS | 4.935 | 0.1784 | 35.05 | 0.1968 | 0.4035 | 0.005894 | PASS |
| bngl_models.my_models.ode.m_vs_p_v1 | 18 | BAD_TEST (amici, bngsim: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.macdonaldpike_29sep2010 | 6 | PASS | 1.497 | 0.004279 | 26.91 | 0.01145 | 0.2997 | 0.0004313 | PASS |
| bngl_models.my_models.ode.mapk_v1 | 298 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.mapk_v3 | 298 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.mcmillen_2002 | 4 | PASS | 1.467 | 0.06498 | 27.03 | 0.1283 | 0.2597 | 0.003374 | PASS |
| bngl_models.my_models.ode.meyer | 39 | PASS | 2.731 | 0.06166 | 32.36 | 0.1407 | 0.4969 | 0.002533 | PASS |
| bngl_models.my_models.ode.mi_2nd_demo_v1 | 19 | PASS | 1.971 | 0.02506 | 34.93 | 0.04339 | 0.561 | 0.001763 | PASS |
| bngl_models.my_models.ode.mi_2nd_demo_v2b | 21 | PASS | 2.274 | 0.07148 | 47.69 | 0.2505 | 0.7607 | 0.002378 | PASS |
| bngl_models.my_models.ode.mi_demo_v2 | 4 | PASS | 1.553 | 0.007283 | 32.23 | 0.01072 | 0.3043 | 0.0006678 | PASS |
| bngl_models.my_models.ode.michment | 5 | PASS | 1.527 | 0.003783 | 34.53 | 0.007604 | 0.2599 | 0.0007495 | PASS |
| bngl_models.my_models.ode.model | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.model1 | 9 | PASS | 1.525 | 0.006368 | 27.8 | 0.01762 | 0.2692 | 0.0006477 | PASS |
| bngl_models.my_models.ode.model_1 | 29 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.model_for_phase2_v12 | 32 | PASS | 2.843 | 0.1096 | 37.3 | 0.403 | 0.2885 | 0.005563 | PASS |
| bngl_models.my_models.ode.model_for_phase2_v2 | 58 | PASS | 3.968 | 0.1044 | 38.82 | 0.3109 | 0.4352 | 0.007456 | PASS |
| bngl_models.my_models.ode.model_nac_phase1_v6 | 8 | PASS | 4.18 | 0.05838 | 37.91 | 0.1613 | 0.2699 | 0.003807 | PASS |
| bngl_models.my_models.ode.model_phase1_svd_v1 | 7 | PASS | 2.272 | 0.03433 | 41.71 | 0.1024 | 0.392 | 0.003521 | PASS |
| bngl_models.my_models.ode.model_step1_v1 | 10 | PASS | 2.257 | 0.06829 | 36.13 | 0.208 | 0.2081 | 0.003596 | PASS |
| bngl_models.my_models.ode.model_step2_v1 | 38 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.model_v600e_braf_v4 | 29 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.model_v600e_braf_v5 | 55 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.model_with_activatedcells_pybnf_v8 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.models_b | 94 | PASS | 8.063 | 0.03454 | 33.67 | 0.08576 | 2.043 | 0.003268 | PASS |
| bngl_models.my_models.ode.models_c | 543 | PASS | 83.49 | 0.9058 | 1016 | 2.444 | 17.6 | 0.2063 | PASS |
| bngl_models.my_models.ode.models_c_smallest | 16 | PASS | 1.93 | 0.006607 | 29.81 | 0.01802 | 0.4336 | 0.0009457 | PASS |
| bngl_models.my_models.ode.models_f | 148 | PASS | 10.17 | 0.0702 | 49.52 | 0.1971 | 4.554 | 0.007044 | PASS |
| bngl_models.my_models.ode.models_n | 624 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.models_n_smallest | 10 | PASS | 1.684 | 0.007233 | 28.36 | 0.01769 | 0.3698 | 0.001097 | PASS |
| bngl_models.my_models.ode.modified_them_v1_1 | 25 | PASS | 3.006 | 0.0215 | 29.6 | 0.06781 | 0.296 | 0.001644 | PASS |
| bngl_models.my_models.ode.monobe_plusinh | 8 | PASS | 1.428 | 0.004342 | 32.03 | 0.008664 | 0.2454 | 0.0005541 | PASS |
| bngl_models.my_models.ode.motivating_example_2 | 78 | PASS | 5.984 | 0.4082 | 40.53 | 0.5457 | 1.943 | 0.009064 | PASS |
| bngl_models.my_models.ode.motivating_example_cbngl_2 | 78 | PASS | 3.494 | 0.3371 | 40.02 | 0.4512 | 1.895 | 0.008484 | PASS |
| bngl_models.my_models.ode.motor_1 | 4 | PASS | 1.691 | 0.003583 | 25.88 | 0.005813 | 0.2897 | 0.000541 | PASS |
| bngl_models.my_models.ode.mtorc1_assembly_v1 | 9 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.mtorc1_assembly_v2 | 9 | PASS | 1.951 | 0.01767 | 29.56 | 0.04457 | 0.35 | 0.001312 | PASS |
| bngl_models.my_models.ode.mtorc1_assembly_v3 | 330 | PASS | 50.31 | 1.315 | 719.9 | 7.775 | 10.8 | 0.1303 | PASS |
| bngl_models.my_models.ode.multi_bonds | 5 | PASS | 1.52 | 0.002594 | 28.65 | 0.006225 | 0.329 | 0.0005251 | PASS |
| bngl_models.my_models.ode.multiple_bonds_per_site | 5 | PASS | 1.398 | 0.002008 | 26.11 | 0.004935 | 0.2335 | 0.0005441 | PASS |
| bngl_models.my_models.ode.mwc | 22 | UNSUPPORTED (amici, bngsim: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| bngl_models.my_models.ode.mwc_v1 | 11 | PASS | 2.813 | 0.01779 | 28.36 | 0.04445 | 0.216 | 0.001576 | PASS |
| bngl_models.my_models.ode.normal | 2 | PASS | 1.529 | 0.001865 | 27.72 | 0.005245 | 0.2448 | 0.0004393 | PASS |
| bngl_models.my_models.ode.nsrr_no | 21 | PASS | 2.097 | 0.008464 | 27.02 | 0.04397 | 0.4623 | 0.002459 | PASS |
| bngl_models.my_models.ode.ode_model | 6 | PASS | 2.338 | 0.009134 | 29.25 | 0.01875 | 0.1729 | 0.0007563 | PASS |
| bngl_models.my_models.ode.oscillator_1 | 2 | PASS | 1.405 | 0.01786 | 28.82 | 0.0404 | 0.2278 | 0.003416 | PASS |
| bngl_models.my_models.ode.pattern_counting | 58 | PASS | 4.401 | 0.0111 | 30.68 | 0.05104 | 1.577 | 0.002362 | PASS |
| bngl_models.my_models.ode.pattern_test | 7 | PASS | 1.389 | 0.001149 | 30.28 | 0.0006591 | 0.2938 | 0.0005944 | PASS |
| bngl_models.my_models.ode.pbpk_v1 | 4 | PASS | 1.682 | 0.004349 | 29.88 | 0.007596 | 0.2346 | 0.0005652 | PASS |
| bngl_models.my_models.ode.pbpk_v2 | 7 | PASS | 1.916 | 0.03479 | 30.18 | 0.08449 | 0.2867 | 0.001999 | PASS |
| bngl_models.my_models.ode.person_v1 | 30 | PASS | 3.835 | 0.1903 | 32.35 | 0.2533 | 0.3981 | 0.006424 | PASS |
| bngl_models.my_models.ode.poly | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -9) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.poly_net_truncated | 10 | PASS | 1.716 | 0.005637 | 28.51 | 0.01654 | 0.3704 | 0.001002 | PASS |
| bngl_models.my_models.ode.post | 8 | PASS | 1.353 | 0.007951 | 25.74 | 0.03315 | 0.2888 | 0.001035 | PASS |
| bngl_models.my_models.ode.primary_infection_v4 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.primary_infection_withfdcs | 6 | PASS | 1.148 | 0.01872 | 32.42 | 0.06686 | 0.3462 | 0.002638 | PASS |
| bngl_models.my_models.ode.proliferation | 3 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.pt20485 | 46 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.pulses_demo_fixed | 2 | PASS | 1.474 | 0.002679 | 29.17 | 0.01267 | 0.2843 | 0.000404 | PASS |
| bngl_models.my_models.ode.rab_endosome_dynamics | 15 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.rab_v3 | 11 | PASS | 2.887 | 0.07407 | 31.87 | 0.1455 | 0.2214 | 0.004166 | PASS |
| bngl_models.my_models.ode.rab_v5_4 | 36 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.race | 49 | PASS | 1.933 | 0.01243 | 28.67 | 0.03376 | 0.3898 | 0.001657 | PASS |
| bngl_models.my_models.ode.raf_dimerization_only_v1 | 12 | PASS | 2.013 | 0.01122 | 33.99 | 0.01822 | 0.3978 | 0.001229 | PASS |
| bngl_models.my_models.ode.raf_v1 | 7 | PASS | 1.474 | 0.002488 | 26.99 | 0.005196 | 0.3126 | 0.0004423 | PASS |
| bngl_models.my_models.ode.raf_v2 | 16 | PASS | 1.637 | 0.007431 | 29.19 | 0.01634 | 0.3552 | 0.0006328 | PASS |
| bngl_models.my_models.ode.rafi_ground_1 | 6 | PASS | 2.072 | 0.01161 | 32.14 | 0.1933 | 0.3085 | 0.0008611 | PASS |
| bngl_models.my_models.ode.rag_ragulator_assembly_v2 | 15 | PASS | 1.57 | 0.01818 | 27.91 | 0.04494 | 0.3005 | 0.001135 | PASS |
| bngl_models.my_models.ode.rag_ragulator_assembly_v4 | 15 | PASS | 1.739 | 0.02873 | 29.95 | 0.05637 | 0.3502 | 0.001519 | PASS |
| bngl_models.my_models.ode.random_synthesis | 16 | PASS | 0.5008 | 0.004174 | 26.86 | 0.0163 | 0.3026 | 0.0008166 | PASS |
| bngl_models.my_models.ode.rapamycin_v1 | 4 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.ras_bistability_v2 | 31 | PASS | 2.84 | 0.04584 | 35.76 | 0.1016 | 0.5286 | 0.002395 | PASS |
| bngl_models.my_models.ode.ras_effectors_v1b | 21 | PASS | 1.982 | 0.006815 | 29.35 | 0.01407 | 0.3458 | 0.0004965 | PASS |
| bngl_models.my_models.ode.ras_effectors_v2 | 181 | PASS | 17.28 | 0.2893 | 48.09 | 0.8904 | 4.159 | 0.01286 | PASS |
| bngl_models.my_models.ode.ras_module | 12 | PASS | 2.802 | 0.01893 | 34.07 | 0.03277 | 0.2235 | 0.001002 | PASS |
| bngl_models.my_models.ode.ras_wt_in_vitro | 13 | PASS | 2.979 | 0.01523 | 33.09 | 0.02387 | 0.2859 | 0.001254 | PASS |
| bngl_models.my_models.ode.rasraf_cbngl_ebngl_v3 | 12 | PASS | 3.878 | 0.02354 | 29.24 | 0.03015 | 0.1848 | 0.00114 | PASS |
| bngl_models.my_models.ode.rasraf_stdbngl_v3 | 6 | PASS | 1.822 | 0.006049 | 27.45 | 0.01482 | 0.2657 | 0.0006043 | PASS |
| bngl_models.my_models.ode.rassosgdp_v2 | 27 | PASS | 4.148 | 0.03357 | 28.49 | 0.2798 | 0.394 | 0.00291 | PASS |
| bngl_models.my_models.ode.rassosgdp_v3_copy_fit11 | 27 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.rbm_covid_v2 | 114 | PASS | 4.226 | 0.1441 | 29.3 | 0.4087 | 1.866 | 0.0138 | PASS |
| bngl_models.my_models.ode.rbm_covid_v3 | 182 | PASS | 7.791 | 0.2862 | 40.3 | 0.7733 | 4.63 | 0.01904 | PASS |
| bngl_models.my_models.ode.reduced_igf1r_hela_cell_specific_model | 577 | PASS | 63.06 | 0.4592 | 767.9 | 0.9752 | 12.2 | 0.03699 | PASS |
| bngl_models.my_models.ode.repressilator_3 | 15 | PASS | 1.741 | 0.1038 | 26.51 | 0.2068 | 0.2983 | 0.008787 | PASS |
| bngl_models.my_models.ode.residence_time | 10 | PASS | 1.468 | 0.008763 | 27.91 | 0.01542 | 0.2664 | 0.001069 | PASS |
| bngl_models.my_models.ode.save_human_ige_fceri_binding | 4 | PASS | 2.449 | 0.003174 | 28.07 | 0.007497 | 0.2631 | 0.0006712 | PASS |
| bngl_models.my_models.ode.sayak | 2 | PASS | 1.313 | 0.001729 | 30.03 | 0.00707 | 0.2709 | 0.0004957 | PASS |
| bngl_models.my_models.ode.scaff_22_ground_1 | 85 | PASS | 4.542 | 0.09991 | 33.42 | 0.2702 | 2.302 | 0.01593 | PASS |
| bngl_models.my_models.ode.secant | 3 | PASS | 1.21 | 0.002237 | 24.94 | 0.005396 | 0.2119 | 0.0006119 | PASS |
| bngl_models.my_models.ode.secant2 | 3 | PASS | 1.827 | 0.00539 | 26.48 | 0.01353 | 0.2408 | 0.0008854 | PASS |
| bngl_models.my_models.ode.seiar_model_22jun2022 | 5 | PASS | 1.37 | 0.005114 | 28.98 | 0.01681 | 0.2434 | 0.001013 | PASS |
| bngl_models.my_models.ode.seir_ex_v21jun2022 | 4 | PASS | 1.417 | 0.004671 | 27.57 | 0.01373 | 0.2343 | 0.001217 | PASS |
| bngl_models.my_models.ode.sensitivity | 74 | PASS | 2.804 | 0.03803 | 30.01 | 0.1056 | 0.5426 | 0.002806 | PASS |
| bngl_models.my_models.ode.sensitivity_1 | 19 | PASS | 2.165 | 0.01644 | 27.82 | 0.06117 | 0.3316 | 0.001468 | PASS |
| bngl_models.my_models.ode.sensitivity_2ndtry_v0 | 9 | PASS | 1.344 | 0.007063 | 26.16 | 0.0178 | 0.2205 | 0.0008278 | PASS |
| bngl_models.my_models.ode.shp2_base_model_2 | 149 | PASS | 11.61 | 0.2246 | 54.83 | 0.3708 | 5.72 | 0.01425 | PASS |
| bngl_models.my_models.ode.simple1 | 14 | PASS | 3.732 | 0.0104 | 34.16 | 0.01382 | 0.1986 | 0.0008554 | PASS |
| bngl_models.my_models.ode.simple_1 | 5 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.simple_cbngl | 25 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -99 (too much work: it used up its step budget for the whole run, AMIC) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.simple_muliligand_model_ss_1 | 62 | PASS | 3.083 | 0.1451 | 37.09 | 0.427 | 1.984 | 0.007621 | PASS |
| bngl_models.my_models.ode.simple_syk_tuning_phos | 228 | PASS | 16.56 | 0.6417 | 61.32 | 2.209 | 6.308 | 0.01538 | PASS |
| bngl_models.my_models.ode.simplifications_v1 | 31 | PASS | 1.989 | 0.07971 | 27.85 | 0.1877 | 0.3658 | 0.003389 | PASS |
| bngl_models.my_models.ode.sir_2 | 3 | PASS | 1.211 | 0.002944 | 26.84 | 0.009018 | 0.2254 | 0.0008832 | PASS |
| bngl_models.my_models.ode.sir_v4 | 7 | UNSUPPORTED (amici, bngsim: RuntimeError: AMICI simulation failed with status -99) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| bngl_models.my_models.ode.sir_v5 | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.sos_with_4_prs_sites | 90 | PASS | 8.772 | 0.1136 | 49.44 | 0.4224 | 4.546 | 0.01479 | PASS |
| bngl_models.my_models.ode.specialconstants | 3 | PASS | 1.403 | 0.003531 | 33.26 | 0.01659 | 0.2879 | 0.00101 | PASS |
| bngl_models.my_models.ode.state_change | 3 | PASS | 0.2946 | 0.001214 | 24.65 | 0.002791 | 0.2573 | 0.0004938 | PASS |
| bngl_models.my_models.ode.steric_v1 | 7 | PASS | 1.553 | 0.004207 | 25.86 | 0.01206 | 0.2486 | 0.0005968 | PASS |
| bngl_models.my_models.ode.study | 46 | PASS | 2.634 | 0.02707 | 28.3 | 0.07045 | 0.4182 | 0.001901 | PASS |
| bngl_models.my_models.ode.susan | 195 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.synthesis | 3 | PASS | 1.575 | 0.002253 | 28.44 | 0.001997 | 0.2635 | 0.0004207 | PASS |
| bngl_models.my_models.ode.synthesis_v3 | 5 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.tace_module | 14 | PASS | 1.673 | 0.006606 | 28.68 | 0.01711 | 0.3308 | 0.0007425 | PASS |
| bngl_models.my_models.ode.tc | 1 | PASS | 1.229 | 0.001961 | 25.93 | 0.003519 | 0.2676 | 0.0007617 | PASS |
| bngl_models.my_models.ode.temp | 4 | PASS | 1.662 | 0.004218 | 27.17 | 0.01095 | 0.2915 | 0.0006001 | PASS |
| bngl_models.my_models.ode.test | 42 | PASS | 3.662 | 0.04169 | 30.44 | 0.129 | 0.7592 | 0.00389 | PASS |
| bngl_models.my_models.ode.test2 | 18 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.test_07feb2018 | 3 | PASS | 1.319 | 0.001109 | 27.34 | 0.003064 | 0.2111 | 0.0003411 | PASS |
| bngl_models.my_models.ode.test_2 | 4 | PASS | 1.432 | 0.003015 | 27.76 | 0.005494 | 0.2849 | 0.0005243 | PASS |
| bngl_models.my_models.ode.test_5 | 51 | PASS | 2.47 | 0.01237 | 27.76 | 0.02849 | 0.4265 | 0.001429 | PASS |
| bngl_models.my_models.ode.test_6 | 12 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.test_7 | 1 | PASS | 0.3035 | 0.001085 | 25.57 | 0.001713 | 0.2548 | 0.0004245 | PASS |
| bngl_models.my_models.ode.test_ang_synthesis_simple | 5 | PASS | 0.3517 | 0.0004734 | 31.03 | 0.0009084 | 0.2732 | 0.0002331 | PASS |
| bngl_models.my_models.ode.test_bw_reset | 3 | PASS | 1.314 | 0.001701 | 26.24 | 0.002995 | 0.2934 | 0.0004426 | PASS |
| bngl_models.my_models.ode.test_fixed | 3 | PASS | 0.3163 | 0.0009924 | 25.51 | 0.001481 | 0.2576 | 0.0005209 | PASS |
| bngl_models.my_models.ode.test_fixed_1 | 12 | PASS | 1.501 | 0.01104 | 31.94 | 0.02403 | 0.308 | 0.001146 | PASS |
| bngl_models.my_models.ode.test_func | 3 | PASS | 1.613 | 0.05094 | 26.5 | 0.06895 | 0.3045 | 0.007365 | PASS |
| bngl_models.my_models.ode.test_mm | 3 | PASS | 0.3437 | 0.001092 | 41.4 | 0.001731 | 0.2531 | 0.0003793 | PASS |
| bngl_models.my_models.ode.test_network_gen | 354 | PASS | 34.61 | 2.154 | 259.9 | 6.147 | 17.18 | 0.2915 | PASS |
| bngl_models.my_models.ode.test_paramname | 3 | PASS | 1.311 | 0.003436 | 22.92 | 0.004797 | 0.2677 | 0.0009089 | PASS |
| bngl_models.my_models.ode.test_synthesis_complex | 5 | PASS | 0.2906 | 0.0004856 | 31.52 | 0.0009105 | 0.2591 | 0.0002471 | PASS |
| bngl_models.my_models.ode.test_synthesis_complex_0_cbngl | 6 | PASS | 0.3496 | 0.000495 | 24.14 | 0.0009486 | 0.2739 | 0.000246 | PASS |
| bngl_models.my_models.ode.test_whitespace | 3 | PASS | 1.43 | 0.001632 | 28.01 | 0.003585 | 0.2238 | 0.0003615 | PASS |
| bngl_models.my_models.ode.them | 9 | PASS | 1.575 | 0.008527 | 29.64 | 0.01938 | 0.3123 | 0.001048 | PASS |
| bngl_models.my_models.ode.them_v1 | 9 | PASS | 1.592 | 0.006749 | 28.15 | 0.01591 | 0.2823 | 0.000686 | PASS |
| bngl_models.my_models.ode.tlmr | 5 | PASS | 0.433 | 0.003119 | 22.39 | 0.005085 | 0.3062 | 0.0005288 | PASS |
| bngl_models.my_models.ode.toy-jim | 25 | PASS | 1.283 | 0.01331 | 32.14 | 0.01784 | 0.6807 | 0.0009916 | PASS |
| bngl_models.my_models.ode.toy-jim_1 | 25 | PASS | 1.358 | 0.01328 | 31.6 | 0.01811 | 0.7262 | 0.001031 | PASS |
| bngl_models.my_models.ode.toy-jim_2 | 25 | PASS | 1.354 | 0.01335 | 31.68 | 0.01849 | 0.7375 | 0.001049 | PASS |
| bngl_models.my_models.ode.trafficking_v2 | 4 | PASS | 1.524 | 0.003526 | 26.72 | 0.009486 | 0.2444 | 0.000458 | PASS |
| bngl_models.my_models.ode.transport_v2 | 2 | PASS | 1.228 | 0.001596 | 26.34 | 0.004331 | 0.2328 | 0.0003254 | PASS |
| bngl_models.my_models.ode.transport_v3 | 3 | PASS | 1.597 | 0.00443 | 31.42 | 0.005172 | 0.2219 | 0.001113 | PASS |
| bngl_models.my_models.ode.triad_with_drugs | 12 | PASS | 1.519 | 0.01103 | 29.91 | 0.01906 | 0.24 | 0.0007018 | PASS |
| bngl_models.my_models.ode.v600e_braf_v1 | 11 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.vaccine_v01 | 30 | PASS | 2.46 | 0.07031 | 30.24 | 0.1245 | 0.4753 | 0.003687 | PASS |
| bngl_models.my_models.ode.vdyn | 2 | PASS | 0.3084 | 0.00188 | 24.82 | 0.002908 | 0.2616 | 0.0005421 | PASS |
| bngl_models.my_models.ode.waiting_time | 4 | PASS | 1.391 | 0.003439 | 26.59 | 0.01208 | 0.294 | 0.0006355 | PASS |
| bngl_models.my_models.ode.wofsy_goldstein | 6 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'celldens', read once at load for 'vol_EC', which ) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| bngl_models.my_models.ode.x3_2 | 31 | PASS | 2.257 | 0.002633 | 32.74 | 0.00566 | 0.3323 | 0.0003139 | PASS |
| rulehub.examples.biology.aktsignaling.akt-signaling | 20 | PASS | 0.6301 | 0.04803 | 32.48 | 0.07744 | 0.3233 | 0.002586 | PASS |
| rulehub.examples.biology.allostericactivation.allosteric-activation | 19 | PASS | 1.53 | 0.01723 | 26.09 | 0.04072 | 0.3841 | 0.001923 | PASS |
| rulehub.examples.biology.ampksignaling.ampk-signaling | 11 | PASS | 1.511 | 0.02693 | 31.74 | 0.05354 | 0.3033 | 0.001634 | PASS |
| rulehub.examples.biology.apoptosiscascade.apoptosis-cascade | 20 | PASS | 2.181 | 0.09033 | 31 | 0.1054 | 0.4046 | 0.002828 | PASS |
| rulehub.examples.biology.autoactivationloop.auto-activation-loop | 6 | PASS | 1.509 | 0.006057 | 32.85 | 0.01382 | 0.2641 | 0.0006139 | PASS |
| rulehub.examples.biology.autophagyregulation.autophagy-regulation | 11 | PASS | 1.488 | 0.03171 | 27.32 | 0.05312 | 0.2605 | 0.002174 | PASS |
| rulehub.examples.biology.bcrsignaling.bcr-signaling | 14 | PASS | 1.708 | 0.06035 | 26.2 | 0.07236 | 0.2733 | 0.00244 | PASS |
| rulehub.examples.biology.betaadrenergicresponse.beta-adrenergic-response | 19 | PASS | 2.018 | 0.003628 | 27.06 | 0.01081 | 0.3994 | 0.0003261 | PASS |
| rulehub.examples.biology.bistabletoggleswitch.bistable-toggle-switch | 12 | PASS | 1.426 | 0.01295 | 25.71 | 0.02508 | 0.2736 | 0.001355 | PASS |
| rulehub.examples.biology.bloodcoagulationthrombin.blood-coagulation-thrombin | 15 | PASS | 1.546 | 0.05833 | 32.66 | 0.08224 | 0.3338 | 0.002675 | PASS |
| rulehub.examples.biology.bmpsignaling.bmp-signaling | 19 | PASS | 1.647 | 0.1085 | 28.8 | 0.146 | 0.3143 | 0.004405 | PASS |
| rulehub.examples.biology.brusselatoroscillator.brusselator-oscillator | 4 | PASS | 1.294 | 0.009665 | 27.14 | 0.01798 | 0.229 | 0.0007894 | PASS |
| rulehub.examples.biology.calcineurinnfatpathway.calcineurin-nfat-pathway | 11 | PASS | 1.417 | 0.03805 | 31.87 | 0.06272 | 0.2665 | 0.001625 | PASS |
| rulehub.examples.biology.caspaseactivationloop.caspase-activation-loop | 11 | PASS | 1.881 | 0.06862 | 26.49 | 0.06512 | 0.2884 | 0.002413 | PASS |
| rulehub.examples.biology.cd40signaling.cd40-signaling | 14 | PASS | 1.53 | 0.06264 | 29.5 | 0.09914 | 0.3004 | 0.003151 | PASS |
| rulehub.examples.biology.cellcyclecheckpoint.cell-cycle-checkpoint | 20 | PASS | 2.905 | 0.2585 | 27.85 | 0.1643 | 0.3777 | 0.003556 | PASS |
| rulehub.examples.biology.checkpointkinasesignaling.checkpoint-kinase-signaling | 15 | PASS | 2.174 | 0.05913 | 26.31 | 0.06733 | 0.3163 | 0.002092 | PASS |
| rulehub.examples.biology.chemotaxissignaltransduction.chemotaxis-signal-transduction | 13 | PASS | 1.474 | 0.02252 | 29.29 | 0.0402 | 0.2927 | 0.001349 | PASS |
| rulehub.examples.biology.circadianoscillator.circadian-oscillator | 9 | PASS | 0.4404 | 0.05824 | 25.21 | 0.1043 | 0.2241 | 0.003306 | PASS |
| rulehub.examples.biology.clockbmal1genecircuit.clock-bmal1-gene-circuit | 9 | PASS | 1.568 | 0.02644 | 26.82 | 0.05387 | 0.3102 | 0.001428 | PASS |
| rulehub.examples.biology.competitiveenzymeinhibition.competitive-enzyme-inhibition | 8 | PASS | 0.4581 | 0.006954 | 24.54 | 0.01768 | 0.316 | 0.0007128 | PASS |
| rulehub.examples.biology.complementactivationcascade.complement-activation-cascade | 14 | PASS | 1.695 | 0.123 | 26.6 | 0.1382 | 0.259 | 0.005575 | PASS |
| rulehub.examples.biology.contactinhibitionhippoyap.contact-inhibition-hippo-yap | 13 | PASS | 1.503 | 0.02995 | 26.52 | 0.06552 | 0.2581 | 0.002064 | PASS |
| rulehub.examples.biology.cooperativebinding.cooperative-binding | 11 | PASS | 1.558 | 0.006945 | 27.18 | 0.01717 | 0.3401 | 0.0007694 | PASS |
| rulehub.examples.biology.dnadamagerepair.dna-damage-repair | 18 | PASS | 0.5456 | 0.06606 | 25.49 | 0.1014 | 0.2764 | 0.003392 | PASS |
| rulehub.examples.biology.dnamethylationdynamics.dna-methylation-dynamics | 7 | PASS | 1.576 | 0.02265 | 27.8 | 0.04765 | 0.2914 | 0.00173 | PASS |
| rulehub.examples.biology.dr5apoptosissignaling.dr5-apoptosis-signaling | 25 | PASS | 2.455 | 0.05854 | 25.47 | 0.1594 | 0.3999 | 0.002541 | PASS |
| rulehub.examples.biology.dualsitephosphorylation.dual-site-phosphorylation | 10 | PASS | 1.528 | 0.008104 | 32.75 | 0.01666 | 0.3201 | 0.0008733 | PASS |
| rulehub.examples.biology.e2frbcellcycleswitch.e2f-rb-cell-cycle-switch | 9 | PASS | 1.817 | 0.07756 | 32.86 | 0.09783 | 0.2715 | 0.003936 | PASS |
| rulehub.examples.biology.egfrsignalingpathway.egfr-signaling-pathway | 66 | PASS | 3.3 | 0.1391 | 31.76 | 0.2422 | 1.704 | 0.01128 | PASS |
| rulehub.examples.biology.eif2astressresponse.eif2a-stress-response | 9 | PASS | 0.4559 | 0.03167 | 25.22 | 0.04997 | 0.312 | 0.001891 | PASS |
| rulehub.examples.biology.endosomalsortingrab.endosomal-sorting-rab | 10 | PASS | 1.52 | 0.02958 | 28.52 | 0.05956 | 0.2976 | 0.002452 | PASS |
| rulehub.examples.biology.erknucleartranslocation.erk-nuclear-translocation | 13 | PASS | 1.69 | 0.03585 | 32.22 | 0.05635 | 0.3011 | 0.001999 | PASS |
| rulehub.examples.biology.erstressresponse.er-stress-response | 8 | PASS | 0.4532 | 0.009491 | 26 | 0.02018 | 0.3072 | 0.001416 | PASS |
| rulehub.examples.biology.fgfsignalingpathway.fgf-signaling-pathway | 86 | PASS | 4.581 | 0.1226 | 33.8 | 0.3262 | 2.517 | 0.009071 | PASS |
| rulehub.examples.biology.gas6axlsignaling.gas6-axl-signaling | 50 | PASS | 7.122 | 0.3968 | 32.18 | 0.8871 | 3.157 | 0.0154 | PASS |
| rulehub.examples.biology.geneexpressiontoggle.gene-expression-toggle | 4 | PASS | 0.3893 | 0.002518 | 24.63 | 0.006628 | 0.284 | 0.0005344 | PASS |
| rulehub.examples.biology.glioblastomaegfrviiisignaling.glioblastoma-egfrviii-signaling | 10 | PASS | 1.742 | 0.07481 | 29.23 | 0.09643 | 0.2991 | 0.003104 | PASS |
| rulehub.examples.biology.glycolysisbranchpoint.glycolysis-branch-point | 3 | PASS | 0.3392 | 0.003408 | 24.37 | 0.006917 | 0.2813 | 0.0007954 | PASS |
| rulehub.examples.biology.gpcrdesensitizationarrestin.gpcr-desensitization-arrestin | 14 | PASS | 1.57 | 0.04699 | 26.59 | 0.09295 | 0.3033 | 0.002518 | PASS |
| rulehub.examples.biology.hedgehogsignalingpathway.hedgehog-signaling-pathway | 14 | PASS | 1.491 | 0.03911 | 26.18 | 0.08222 | 0.3013 | 0.002242 | PASS |
| rulehub.examples.biology.hematopoieticgrowthfactor.hematopoietic-growth-factor | 9 | PASS | 0.3039 | 0.0009964 | 24.45 | 0.003483 | 0.208 | 0.0003227 | PASS |
| rulehub.examples.biology.hif1adegradationloop.hif1a_degradation_loop | 7 | PASS | 1.48 | 0.0263 | 26.28 | 0.04257 | 0.2407 | 0.00165 | PASS |
| rulehub.examples.biology.hypoxiaresponsesignaling.hypoxia-response-signaling | 5 | PASS | 0.3466 | 0.0041 | 26.02 | 0.01232 | 0.2036 | 0.0006186 | PASS |
| rulehub.examples.biology.il1bsignaling.il1b-signaling | 12 | PASS | 1.564 | 0.02407 | 28.55 | 0.05018 | 0.3164 | 0.001466 | PASS |
| rulehub.examples.biology.il6jakstatpathway.il6-jak-stat-pathway | 28 | PASS | 2.57 | 0.207 | 27.58 | 0.3079 | 0.5039 | 0.007704 | PASS |
| rulehub.examples.biology.immunesynapseformation.immune-synapse-formation | 8 | PASS | 0.3194 | 0.007118 | 23.67 | 0.01272 | 0.2566 | 0.001236 | PASS |
| rulehub.examples.biology.inflammasomeactivation.inflammasome-activation | 9 | PASS | 0.4408 | 0.006466 | 26.43 | 0.01284 | 0.2958 | 0.001033 | PASS |
| rulehub.examples.biology.inositolphosphatemetabolism.inositol-phosphate-metabolism | 6 | PASS | 1.477 | 0.01773 | 27.02 | 0.03464 | 0.2324 | 0.00134 | PASS |
| rulehub.examples.biology.insulinglucosehomeostasis.insulin-glucose-homeostasis | 9 | PASS | 0.4238 | 0.01522 | 26.03 | 0.03623 | 0.2322 | 0.0007681 | PASS |
| rulehub.examples.biology.interferonsignaling.interferon-signaling | 9 | PASS | 0.4388 | 0.0009279 | 25.69 | 0.003118 | 0.295 | 0.0003152 | PASS |
| rulehub.examples.biology.ire1axbp1erstress.ire1a-xbp1-er-stress | 10 | PASS | 1.775 | 0.05962 | 25.82 | 0.06573 | 0.3123 | 0.002643 | PASS |
| rulehub.examples.biology.jakstatcytokinesignaling.jak-stat-cytokine-signaling | 7 | PASS | 0.4389 | 0.008293 | 24.63 | 0.02114 | 0.2988 | 0.0008861 | PASS |
| rulehub.examples.biology.jnkmapksignaling.jnk-mapk-signaling | 21 | PASS | 2.994 | 0.06591 | 28.97 | 0.1023 | 0.6311 | 0.003323 | PASS |
| rulehub.examples.biology.kirchannelregulation.kir-channel-regulation | 10 | PASS | 1.765 | 0.01706 | 30.27 | 0.02726 | 0.3066 | 0.001761 | PASS |
| rulehub.examples.biology.lacoperonregulation.lac-operon-regulation | 9 | PASS | 1.415 | 0.003681 | 28.47 | 0.009048 | 0.2501 | 0.0005701 | PASS |
| rulehub.examples.biology.lipidmediatedpip3signaling.lipid-mediated-pip3-signaling | 9 | PASS | 0.431 | 0.006279 | 30.19 | 0.01246 | 0.2954 | 0.001057 | PASS |
| rulehub.examples.biology.ltypecalciumchanneldynamics.l-type-calcium-channel-dynamics | 10 | UNSUPPORTED (amici, bngsim: RuntimeError: AMICI simulation failed with status -99) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.examples.biology.mapksignalingcascade.mapk-signaling-cascade | 10 | PASS | 0.4331 | 0.0009732 | 24.8 | 0.003665 | 0.2321 | 0.000256 | PASS |
| rulehub.examples.biology.michaelismentenkinetics.michaelis-menten-kinetics | 4 | PASS | 0.3957 | 0.002775 | 26.46 | 0.004701 | 0.2806 | 0.0006037 | PASS |
| rulehub.examples.biology.mtorc2signaling.mtorc2-signaling | 15 | PASS | 2.093 | 0.05357 | 28.32 | 0.08358 | 0.3603 | 0.002576 | PASS |
| rulehub.examples.biology.mtorsignaling.mtor-signaling | 8 | PASS | 0.4144 | 0.008259 | 25.34 | 0.01676 | 0.2553 | 0.001321 | PASS |
| rulehub.examples.biology.myogenicdifferentiation.myogenic-differentiation | 6 | PASS | 0.4222 | 0.004481 | 24.03 | 0.009086 | 0.2919 | 0.0007035 | PASS |
| rulehub.examples.biology.negativefeedbackloop.negative-feedback-loop | 4 | PASS | 0.3822 | 0.004202 | 26.02 | 0.009665 | 0.2923 | 0.0007145 | PASS |
| rulehub.examples.biology.neurotransmitterrelease.neurotransmitter-release | 8 | PASS | 0.4472 | 0.006418 | 25.77 | 0.01308 | 0.304 | 0.0009123 | PASS |
| rulehub.examples.biology.nfkbfeedback.nfkb-feedback | 7 | PASS | 1.558 | 0.07376 | 27.57 | 0.1429 | 0.291 | 0.004707 | PASS |
| rulehub.examples.biology.nocgmpsignaling.no-cgmp-signaling | 6 | PASS | 1.312 | 0.01001 | 26.34 | 0.02243 | 0.2327 | 0.0007459 | PASS |
| rulehub.examples.biology.notchdeltalateralinhibition.notch-delta-lateral-inhibition | 4 | PASS | 0.3674 | 0.002688 | 24.72 | 0.007372 | 0.2155 | 0.000543 | PASS |
| rulehub.examples.biology.oxidativestressresponse.oxidative-stress-response | 8 | PASS | 0.4038 | 0.006119 | 26.25 | 0.01184 | 0.2317 | 0.0009155 | PASS |
| rulehub.examples.biology.p38mapksignaling.p38-mapk-signaling | 8 | PASS | 1.415 | 0.009694 | 26.38 | 0.02534 | 0.2415 | 0.0007096 | PASS |
| rulehub.examples.biology.p53mdm2oscillator.p53-mdm2-oscillator | 2 | PASS | 0.3121 | 0.002861 | 25.87 | 0.007455 | 0.256 | 0.000572 | PASS |
| rulehub.examples.biology.parp1mediateddnarepair.parp1-mediated-dna-repair | 7 | PASS | 1.502 | 0.02765 | 28.39 | 0.05739 | 0.3284 | 0.002338 | PASS |
| rulehub.examples.biology.phosphorelaychain.phosphorelay-chain | 6 | PASS | 0.2654 | 0.004984 | 25.68 | 0.01054 | 0.2216 | 0.0009987 | PASS |
| rulehub.examples.biology.plateletactivation.platelet-activation | 10 | PASS | 1.396 | 0.007031 | 27.13 | 0.0142 | 0.2523 | 0.0009881 | PASS |
| rulehub.examples.biology.predatorpreydynamics.predator-prey-dynamics | 2 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.examples.biology.quorumsensingcircuit.quorum-sensing-circuit | 5 | PASS | 0.3867 | 0.006346 | 25.32 | 0.0138 | 0.2981 | 0.0008886 | PASS |
| rulehub.examples.biology.rabgtpasecycle.rab-gtpase-cycle | 8 | PASS | 0.4097 | 0.003842 | 25.98 | 0.008523 | 0.228 | 0.0007486 | PASS |
| rulehub.examples.biology.ranklranksignaling.rankl-rank-signaling | 10 | PASS | 1.794 | 0.02185 | 29.68 | 0.03335 | 0.3257 | 0.001116 | PASS |
| rulehub.examples.biology.rasgefgapcycle.ras-gef-gap-cycle | 7 | PASS | 1.462 | 0.008313 | 25.7 | 0.01341 | 0.2327 | 0.0008089 | PASS |
| rulehub.examples.biology.repressilatoroscillator.repressilator-oscillator | 12 | PASS | 0.349 | 0.008305 | 26.03 | 0.01761 | 0.2624 | 0.001069 | PASS |
| rulehub.examples.biology.retinoicacidsignaling.retinoic-acid-signaling | 8 | PASS | 0.3874 | 0.006284 | 24.82 | 0.01105 | 0.221 | 0.001122 | PASS |
| rulehub.examples.biology.rhogtpaseactincytoskeleton.rho-gtpase-actin-cytoskeleton | 10 | PASS | 1.421 | 0.02604 | 27.56 | 0.04279 | 0.2643 | 0.001459 | PASS |
| rulehub.examples.biology.shp2phosphataseregulation.shp2-phosphatase-regulation | 7 | PASS | 1.401 | 0.009965 | 27.3 | 0.01978 | 0.2447 | 0.001179 | PASS |
| rulehub.examples.biology.signalamplificationcascade.signal-amplification-cascade | 6 | PASS | 0.4355 | 0.004292 | 32.41 | 0.009496 | 0.3085 | 0.0006783 | PASS |
| rulehub.examples.biology.simpledimerization.simple-dimerization | 3 | PASS | 0.3655 | 0.00163 | 25.68 | 0.003754 | 0.27 | 0.000554 | PASS |
| rulehub.examples.biology.sirepidemicmodel.sir-epidemic-model | 3 | PASS | 0.3553 | 0.004461 | 24.94 | 0.01454 | 0.2736 | 0.0007982 | PASS |
| rulehub.examples.biology.smadtgfbetasignaling.smad-tgf-beta-signaling | 8 | PASS | 0.4053 | 0.006262 | 24.67 | 0.01454 | 0.2285 | 0.0009382 | PASS |
| rulehub.examples.biology.sonichedgehoggradient.sonic-hedgehog-gradient | 4 | PASS | 1.402 | 0.003109 | 27.72 | 0.006721 | 0.2429 | 0.0005583 | PASS |
| rulehub.examples.biology.stat3mediatedtranscription.stat3-mediated-transcription | 43 | PASS | 2.355 | 0.06622 | 28.5 | 0.1259 | 0.6479 | 0.003701 | PASS |
| rulehub.examples.biology.stressresponseadaptation.stress-response-adaptation | 4 | PASS | 0.3826 | 0.002331 | 24.69 | 0.005768 | 0.2759 | 0.000574 | PASS |
| rulehub.examples.biology.synapticplasticityltp.synaptic-plasticity-ltp | 10 | PASS | 0.4393 | 0.01866 | 31.94 | 0.03263 | 0.2364 | 0.001217 | PASS |
| rulehub.examples.biology.tcellactivation.t-cell-activation | 4 | PASS | 0.3302 | 0.002378 | 30.46 | 0.005846 | 0.2772 | 0.0005471 | PASS |
| rulehub.examples.biology.tlr3dsrnasensing.tlr3-dsrna-sensing | 33 | PASS | 3.302 | 0.1469 | 28.2 | 0.3442 | 0.8963 | 0.005166 | PASS |
| rulehub.examples.biology.tnfinducedapoptosis.tnf-induced-apoptosis | 10 | PASS | 0.45 | 0.009427 | 25.15 | 0.01895 | 0.3055 | 0.001341 | PASS |
| rulehub.examples.biology.twocomponentsystem.two-component-system | 5 | PASS | 0.3317 | 0.004228 | 24.16 | 0.0107 | 0.2755 | 0.0007693 | PASS |
| rulehub.examples.biology.vegfangiogenesis.vegf-angiogenesis | 21 | PASS | 2.333 | 0.07503 | 26.04 | 0.1158 | 0.323 | 0.003582 | PASS |
| rulehub.examples.biology.viralsensinginnateimmunity.viral-sensing-innate-immunity | 10 | PASS | 0.4484 | 0.006711 | 25.89 | 0.01456 | 0.3024 | 0.001066 | PASS |
| rulehub.examples.biology.wntbetacateninsignaling.wnt-beta-catenin-signaling | 32 | PASS | 0.9381 | 0.1642 | 27.34 | 0.2091 | 0.4481 | 0.006119 | PASS |
| rulehub.examples.biology.woundhealingpdgfsignaling.wound-healing-pdgf-signaling | 8 | PASS | 0.369 | 0.006161 | 26.56 | 0.01314 | 0.3009 | 0.0009975 | PASS |
| rulehub.examples.compartments.compartmentendocytosis.compartment_endocytosis | 5 | PASS | 0.2758 | 0.004365 | 25.33 | 0.009866 | 0.1978 | 0.0006186 | PASS |
| rulehub.examples.compartments.compartmentmembranebound.compartment_membrane_bound | 3 | PASS | 0.3449 | 0.001854 | 24.91 | 0.004162 | 0.2693 | 0.0004788 | PASS |
| rulehub.examples.compartments.compartmentnestedtransport.compartment_nested_transport | 3 | PASS | 0.385 | 0.003048 | 27.02 | 0.007114 | 0.2838 | 0.0006258 | PASS |
| rulehub.examples.compartments.compartmentnucleartransport.compartment_nuclear_transport | 2 | PASS | 0.3152 | 0.001445 | 25.87 | 0.003107 | 0.2644 | 0.000454 | PASS |
| rulehub.examples.compartments.compartmentorganelleexchange.compartment_organelle_exchange | 3 | PASS | 0.3336 | 0.003577 | 24.14 | 0.009609 | 0.2676 | 0.0008057 | PASS |
| rulehub.examples.cs.csdiffiehellman.cs_diffie_hellman | 6 | PASS | 1.413 | 0.00556 | 36.13 | 0.007197 | 0.3344 | 0.001124 | PASS |
| rulehub.examples.cs.cshashfunction.cs_hash_function | 9 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for this model: it has no analytic sensitivity right-h) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.examples.cs.cshuffman.cs_huffman | 7 | PASS | 0.3836 | 0.00484 | 25.47 | 0.01282 | 0.2875 | 0.0008274 | PASS |
| rulehub.examples.cs.csmontecarlopi.cs_monte_carlo_pi | 2 | PASS | 1.378 | 0.001102 | 27.71 | 0.002981 | 0.2686 | 0.0004582 | PASS |
| rulehub.examples.cs.cspagerank.cs_pagerank | 4 | PASS | 1.331 | 0.003516 | 26.21 | 0.008483 | 0.2027 | 0.000629 | PASS |
| rulehub.examples.cs.cspidcontroller.cs_pid_controller | 5 | PASS | 1.809 | 9.439 | 37.21 | 0.02427 | 0.2197 | 0.001408 | PASS |
| rulehub.examples.ecology.ecocoevolutionhostparasite.eco_coevolution_host_parasite | 6 | DIFF: bngsim wrong (third engine run_network_fd (sensitivities), tight tolerance (trajectories), tight tolerance (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| rulehub.examples.ecology.ecolotkavolterragrid.eco_lotka_volterra_grid | 4 | PASS | 0.3561 | 0.01203 | 24.1 | 0.024 | 0.2831 | 0.001887 | PASS |
| rulehub.examples.ecology.ecorockpaperscissorsspatial.eco_rock_paper_scissors_spatial | 3 | PASS | 0.3103 | 0.0005296 | 26 | 0.001467 | 0.2675 | 0.0002428 | PASS |
| rulehub.examples.energy.energyallosterymwc.energy_allostery_mwc | 7 | PASS | 1.872 | 0.01012 | 28.47 | 0.02335 | 0.2601 | 0.001106 | PASS |
| rulehub.examples.energy.energycatalysismm.energy_catalysis_mm | 4 | PASS | 1.449 | 0.01073 | 27.06 | 0.0225 | 0.2154 | 0.001115 | PASS |
| rulehub.examples.energy.energycooperativityadh.energy_cooperativity_adh | 4 | PASS | 1.658 | 0.004515 | 29.77 | 0.008512 | 0.2727 | 0.0007228 | PASS |
| rulehub.examples.energy.energylinearchain.energy_linear_chain | 3 | PASS | 1.52 | 0.002832 | 27.23 | 0.006966 | 0.2213 | 0.0005888 | PASS |
| rulehub.examples.energy.energytransportpump.energy_transport_pump | 6 | PASS | 1.647 | 0.005915 | 33.22 | 0.01443 | 0.2536 | 0.0005718 | PASS |
| rulehub.examples.feature-demos.featurefunctionalratesvolume.feature_functional_rates_volume | 3 | PASS | 0.329 | 0.00305 | 24.91 | 0.007716 | 0.2665 | 0.0009899 | PASS |
| rulehub.examples.feature-demos.featureglobalfunctionsscan.feature_global_functions_scan | 2 | PASS | 1.244 | 0.003472 | 26.35 | 0.009088 | 0.1994 | 0.000703 | PASS |
| rulehub.examples.feature-demos.featuresymmetryfactorscyclic.feature_symmetry_factors_cyclic | 3 | PASS | 0.3412 | 0.001563 | 25.01 | 0.003326 | 0.2221 | 0.0004159 | PASS |
| rulehub.examples.feature-demos.featuresynthesisdegradationss.feature_synthesis_degradation_ss | 1 | PASS | 0.3041 | 0.001019 | 24.19 | 0.002437 | 0.2559 | 0.0003646 | PASS |
| rulehub.examples.generative.gmraymarcher.gm_ray_marcher | 12 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| rulehub.examples.genetics.geneticbistabilityenergy.genetic_bistability_energy | 12 | PASS | 2.414 | 0.01491 | 27.98 | 0.03668 | 0.3069 | 0.001494 | PASS |
| rulehub.examples.genetics.geneticdnareplicationstochastic.genetic_dna_replication_stochastic | 3 | PASS | 0.3261 | 0.004452 | 25.04 | 0.01033 | 0.2638 | 0.001217 | PASS |
| rulehub.examples.genetics.geneticgoodwinoscillator.genetic_goodwin_oscillator | 5 | PASS | 0.4096 | 0.009097 | 25.85 | 0.02103 | 0.2882 | 0.001097 | PASS |
| rulehub.examples.genetics.genetictranslationkinetics.genetic_translation_kinetics | 6 | PASS | 0.412 | 0.006246 | 27.16 | 0.01165 | 0.2931 | 0.000806 | PASS |
| rulehub.examples.genetics.geneticturingpattern1d.genetic_turing_pattern_1d | 8 | PASS | 1.52 | 0.02626 | 26.88 | 0.05596 | 0.2974 | 0.001613 | PASS |
| rulehub.examples.meta.metaformalgametheory.meta_formal_game_theory | 2 | PASS | 1.382 | 0.001917 | 25.69 | 0.00389 | 0.2554 | 0.0004888 | PASS |
| rulehub.examples.meta.metaformalmolecularclock.meta_formal_molecular_clock | 4 | PASS | 0.3774 | 0.00368 | 26.45 | 0.01228 | 0.2857 | 0.0008035 | PASS |
| rulehub.examples.meta.metaformalpetrinet.meta_formal_petri_net | 4 | PASS | 0.313 | 0.002821 | 24.93 | 0.007352 | 0.2638 | 0.0009021 | PASS |
| rulehub.examples.meta.mtarithmeticcompiler.mt_arithmetic_compiler | 5 | PASS | 1.534 | 0.006969 | 38.14 | 0.007504 | 0.4261 | 0.001634 | PASS |
| rulehub.examples.meta.mtbnglinterpreter.mt_bngl_interpreter | 3 | PASS | 1.374 | 0.0013 | 31.38 | 0.002677 | 0.2869 | 0.0005216 | PASS |
| rulehub.examples.meta.mtmusicsequencer.mt_music_sequencer | 9 | UNSUPPORTED (amici, bngsim: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.examples.meta.mtpascaltriangle.mt_pascal_triangle | 15 | PASS | 0.4845 | 0.002227 | 31.99 | 0.004973 | 0.2718 | 0.0009199 | PASS |
| rulehub.examples.meta.mtquine.mt_quine | 4 | PASS | 1.297 | 0.001571 | 30.81 | 0.003335 | 0.276 | 0.000386 | PASS |
| rulehub.examples.ml.mlgradientdescent.ml_gradient_descent | 5 | TIMEOUT (bngsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: first solve)) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| rulehub.examples.ml.mlhopfield.ml_hopfield | 3 | PASS | 2.655 | 0.01082 | 35.12 | 0.00945 | 0.3018 | 0.001079 | PASS |
| rulehub.examples.ml.mlkmeans.ml_kmeans | 4 | PASS | 15.96 | 0.01594 | 30.86 | 0.001739 | 8.594 | 0.0009145 | PASS |
| rulehub.examples.ml.mlqlearning.ml_q_learning | 5 | UNSUPPORTED (amici, bngsim: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.examples.ml.mlsvm.ml_svm | 3 | PASS | 3.903 | 0.00638 | 36.34 | 0.001233 | 1.305 | 0.0007933 | PASS |
| rulehub.examples.ml.nnxor.nn_xor | 15 | UNSUPPORTED (amici, bngsim: RuntimeError: AMICI simulation failed with status -99) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.examples.physics.phlorenzattractor.ph_lorenz_attractor | 3 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.examples.physics.phnbodygravity.ph_nbody_gravity | 6 | PASS | 2.042 | 0.02183 | 38.33 | 0.02985 | 0.3997 | 0.002687 | PASS |
| rulehub.examples.physics.phschrodinger.ph_schrodinger | 10 | PASS | 2.932 | 0.0364 | 35.43 | 0.0623 | 0.4544 | 0.00786 | PASS |
| rulehub.examples.physics.phwaveequation.ph_wave_equation__patched | 10 | DIFF: amici wrong (third engine run_network (trajectories), third engine run_network_fd (sensitivities)) |  |  |  |  |  |  | withheld: correctness DIFF |
| rulehub.examples.processes.processautophagyflux.process_autophagy_flux | 5 | PASS | 1.284 | 0.003573 | 25.42 | 0.01155 | 0.2125 | 0.0006091 | PASS |
| rulehub.examples.processes.processcelladhesionstrength.process_cell_adhesion_strength | 6 | PASS | 0.447 | 0.004805 | 27.11 | 0.008664 | 0.2587 | 0.0008745 | PASS |
| rulehub.examples.processes.processkineticproofreadingtcr.process_kinetic_proofreading_tcr | 9 | PASS | 0.457 | 0.007262 | 26.77 | 0.01625 | 0.2376 | 0.001067 | PASS |
| rulehub.examples.processes.processquorumsensingswitch.process_quorum_sensing_switch | 7 | PASS | 0.3076 | 0.009017 | 25.92 | 0.02035 | 0.2544 | 0.0009245 | PASS |
| rulehub.examples.signal-processing.spfouriersynthesizer.sp_fourier_synthesizer | 7 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| rulehub.examples.signal-processing.spimageconvolution.sp_image_convolution | 35 | PASS | 1.335 | 0.00433 | 31.7 | 0.003032 | 0.3667 | 0.001143 | PASS |
| rulehub.examples.signal-processing.spkalmanfilter.sp_kalman_filter | 6 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for this model: it has no analytic sensitivity right-h) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.examples.synbio.synbiobandpassfilter.synbio_band_pass_filter | 4 | PASS | 0.3658 | 0.004695 | 33.82 | 0.0103 | 0.3052 | 0.0006028 | PASS |
| rulehub.examples.synbio.synbiocountermolecular.synbio_counter_molecular | 5 | PASS | 0.3639 | 0.001516 | 25.23 | 0.00489 | 0.2858 | 0.0005902 | PASS |
| rulehub.examples.synbio.synbioedgedetector.synbio_edge_detector | 3 | PASS | 0.3744 | 0.001029 | 31.18 | 0.002168 | 0.2789 | 0.0004245 | PASS |
| rulehub.examples.synbio.synbiologicgatesenzymatic.synbio_logic_gates_enzymatic | 7 | PASS | 0.3961 | 0.002145 | 30.87 | 0.008269 | 0.2452 | 0.0005825 | PASS |
| rulehub.examples.synbio.synbiooscillatorsynchronization.synbio_oscillator_synchronization | 5 | PASS | 0.4158 | 0.003809 | 26.07 | 0.01089 | 0.2986 | 0.0005761 | PASS |
| rulehub.examples.wacky.wackyalchemystone.wacky_alchemy_stone | 3 | PASS | 0.3119 | 0.001971 | 26.9 | 0.004598 | 0.2196 | 0.0005379 | PASS |
| rulehub.examples.wacky.wackyblackhole.wacky_black_hole | 2 | PASS | 1.462 | 0.00373 | 27.64 | 0.008833 | 0.3179 | 0.0008504 | PASS |
| rulehub.examples.wacky.wackybouncingball.wacky_bouncing_ball | 4 | PASS | 0.3785 | 0.002912 | 26.04 | 0.00792 | 0.231 | 0.0005684 | PASS |
| rulehub.examples.wacky.wackytrafficjamasep.wacky_traffic_jam_asep | 32 | PASS | 0.5826 | 0.009567 | 25.58 | 0.01773 | 0.3487 | 0.001892 | PASS |
| rulehub.examples.wacky.wackyzombieinfection.wacky_zombie_infection | 3 | PASS | 0.3535 | 0.004695 | 24.89 | 0.01179 | 0.275 | 0.0007485 | PASS |
| rulehub.published.an2009.an_2009 | 76 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.barua2007.barua_2007 | 149 | PASS | 12.26 | 0.2059 | 54.03 | 0.2975 | 5.601 | 0.01341 | PASS |
| rulehub.published.barua2009.barua_2009__patched | 11 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -99 (too much work: it used up its step budget for the whole run, AMIC) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.barua2013.barua_2013__patched | 409 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.baruabcr2012.baruabcr_2012 | 1122 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.blinov2006.blinov_2006 | 356 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.cheemalavagujakstat.cheemalavagu_jak_stat | 53 | PASS | 1.573 | 0.1281 | 32.44 | 0.1769 | 0.5551 | 0.002633 | PASS |
| rulehub.published.dreisigmeyer2008.lac_operon_dreisigmeyer2008 | 3 | PASS | 2.198 | 0.01213 | 28.85 | 0.02128 | 0.3127 | 0.0006734 | PASS |
| rulehub.published.fcerifyn.fceri_fyn | 1281 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + sensitivity code generation + C++ comp) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.gardner2000.genetic_switch_gardner2000 | 2 | PASS | 1.483 | 0.007699 | 27.48 | 0.01729 | 0.2388 | 0.001062 | PASS |
| rulehub.published.harmon2017.antigen_pulses_harmon2017 | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.hat2016.hat_2016 | 53 | PASS | 4.119 | 0.1749 | 35.15 | 0.2941 | 0.5625 | 0.007799 | PASS |
| rulehub.published.hlavacek1999.steric_effects_hlavacek1999 | 20 | PASS | 5.34 | 0.07968 | 31.88 | 0.141 | 1.066 | 0.001409 | PASS |
| rulehub.published.hlavacek2001.kinetic_proofreading_hlavacek2001 | 9 | PASS | 1.348 | 0.005695 | 27.47 | 0.01726 | 0.248 | 0.0008258 | PASS |
| rulehub.published.hlavacek2018egg.egg | 1 | PASS | 1.455 | 0.001658 | 26.68 | 0.004237 | 0.2556 | 0.0006326 | PASS |
| rulehub.published.hlavacek2018elephant.elephant_efa | 1 | PASS | 3.002 | 0.00327 | 29.16 | 0.009237 | 0.2102 | 0.0005355 | PASS |
| rulehub.published.hlavacek2018elephant.elephant_fit | 1 | PASS | 2.675 | 0.003487 | 28.76 | 0.01096 | 0.3541 | 0.0005476 | PASS |
| rulehub.published.hlavacek2018restructuration.after_scaling | 21 | PASS | 1.953 | 0.01756 | 26.67 | 0.05881 | 0.4851 | 0.001656 | PASS |
| rulehub.published.jaruszewiczblonska2023.jaruszewicz-blonska_2023 | 6 | PASS | 1.523 | 0.002992 | 26.52 | 0.008412 | 0.2793 | 0.0005467 | PASS |
| rulehub.published.kocieniewski2012.kocieniewski_2012 | 85 | PASS | 4.467 | 0.09125 | 34.37 | 0.2193 | 2.377 | 0.01361 | PASS |
| rulehub.published.korwek2023.korwek_2023 | 53 | PASS | 3.004 | 0.4802 | 34.96 | 1.304 | 0.4476 | 0.005478 | PASS |
| rulehub.published.lang2024.lang_2024 | 73 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.linerk2019.lin_erk_2019 | 34 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.lintcr2019.lin_tcr_2019 | 37 | PASS | 2.507 | 0.08638 | 27.31 | 0.2456 | 0.3855 | 0.004307 | PASS |
| rulehub.published.mitra2019.02-egfr.egfr_ground | 356 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.05-threestep.fit_ade.m1_gen95ind15 | 4 | PASS | 1.266 | 0.001447 | 25.23 | 0.003145 | 0.2746 | 0.0004996 | PASS |
| rulehub.published.mitra2019.05-threestep.fit_de.m1_gen97ind4 | 4 | PASS | 1.335 | 0.00131 | 26.19 | 0.002543 | 0.282 | 0.0004106 | PASS |
| rulehub.published.mitra2019.05-threestep.fit_pso.m1_iter95p18 | 4 | PASS | 1.279 | 0.003548 | 25.85 | 0.006442 | 0.2702 | 0.00109 | PASS |
| rulehub.published.mitra2019.05-threestep.fit_ss.m1_iter74p0h2 | 4 | PASS | 1.263 | 0.001406 | 26.83 | 0.002703 | 0.2771 | 0.0004482 | PASS |
| rulehub.published.mitra2019.05-threestep.m1_ground | 4 | PASS | 0.3909 | 0.003184 | 25.05 | 0.005997 | 0.2899 | 0.00104 | PASS |
| rulehub.published.mitra2019.06-degranulation.fit_ade.model_tofit_gen157ind72 | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.06-degranulation.fit_de.model_tofit_gen212ind104 | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.06-degranulation.fit_ss.model_tofit_iter137p1h5 | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.06-degranulation.output_mcmc.model_tofit_iter120596run2 | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.06-degranulation.output_pt.model_tofit_iter176262run23 | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.07-egg.fit_ade.egg_gen99ind23 | 1 | PASS | 1.437 | 0.001708 | 26.22 | 0.004514 | 0.2265 | 0.0006403 | PASS |
| rulehub.published.mitra2019.07-egg.fit_de.egg_gen99ind7 | 1 | PASS | 1.761 | 0.0006438 | 25.91 | 0.001621 | 0.2854 | 0.0002492 | PASS |
| rulehub.published.mitra2019.07-egg.fit_pso.egg_iter94p25 | 1 | PASS | 1.387 | 0.001636 | 25.32 | 0.004339 | 0.1921 | 0.0006149 | PASS |
| rulehub.published.mitra2019.07-egg.fit_ss.egg_iter99p7h0 | 1 | PASS | 1.286 | 0.001621 | 25.67 | 0.004277 | 0.1926 | 0.000617 | PASS |
| rulehub.published.mitra2019.13-receptor.example5_starting_point | 15 | PASS | 2.131 | 0.008966 | 26.51 | 0.01583 | 0.4472 | 0.0009061 | PASS |
| rulehub.published.mitra2019.15-igf1r.fit_ade.igf1r_fit_all_gen20ind12 | 27 | PASS | 3.82 | 0.01506 | 29.07 | 0.03564 | 0.4 | 0.001435 | PASS |
| rulehub.published.mitra2019.15-igf1r.fit_de.igf1r_fit_all_gen19ind47 | 27 | PASS | 3.823 | 0.0146 | 28.81 | 0.03315 | 0.3601 | 0.001595 | PASS |
| rulehub.published.mitra2019.15-igf1r.fit_pso.igf1r_fit_all_iter16p0 | 27 | PASS | 3.742 | 0.01643 | 26.75 | 0.04233 | 0.3668 | 0.001348 | PASS |
| rulehub.published.mitra2019.15-igf1r.fit_ss.igf1r_fit_all_iter6p1h4 | 27 | PASS | 3.581 | 0.01541 | 27.75 | 0.03611 | 0.3642 | 0.001365 | PASS |
| rulehub.published.mitra2019.18-mapk.fit_ade.scaff-22_tofit_gen25ind40 | 85 | PASS | 5.901 | 0.09719 | 34.04 | 0.247 | 2.317 | 0.01515 | PASS |
| rulehub.published.mitra2019.18-mapk.fit_de.scaff-22_tofit_gen11ind20 | 85 | PASS | 5.937 | 0.1 | 36.03 | 0.2354 | 2.318 | 0.01544 | PASS |
| rulehub.published.mitra2019.18-mapk.fit_pso.scaff-22_tofit_iter17p14 | 85 | PASS | 5.911 | 0.09522 | 35.67 | 0.2474 | 2.404 | 0.01539 | PASS |
| rulehub.published.mitra2019.18-mapk.fit_ss.scaff-22_tofit_iter28p2h5 | 85 | PASS | 6.034 | 0.1017 | 36.27 | 0.2447 | 2.317 | 0.0149 | PASS |
| rulehub.published.mitra2019.18-mapk.scaff-22_ground | 85 | PASS | 4.413 | 0.09696 | 33.4 | 0.2627 | 2.323 | 0.01533 | PASS |
| rulehub.published.mitra2019.19-raf-constraint.fit_ade.rafi_gen1ind9 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.19-raf-constraint.fit_de.rafi_gen3ind25 | 6 | PASS | 2.163 | 0.01187 | 33.09 | 0.1553 | 0.2593 | 0.0008956 | PASS |
| rulehub.published.mitra2019.19-raf-constraint.fit_pso.rafi_iter1p15 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.19-raf-constraint.fit_ss.rafi_iter2p5h1 | 6 | PASS | 1.955 | 0.01166 | 31.63 | 0.1619 | 0.2699 | 0.0009362 | PASS |
| rulehub.published.mitra2019.20-raf-constraint4.fit_ade.rafi_gen7ind22 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.20-raf-constraint4.fit_de.rafi_gen0ind36 | 6 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.20-raf-constraint4.fit_pso.rafi_iter4p27 | 6 | PASS | 2.026 | 0.01613 | 30.5 | 0.0783 | 0.2342 | 0.001412 | PASS |
| rulehub.published.mitra2019.20-raf-constraint4.fit_ss.rafi_iter2p0h1 | 6 | PASS | 2.045 | 0.01601 | 31.76 | 0.1212 | 0.2777 | 0.001228 | PASS |
| rulehub.published.mitra2019.24-jnk.fit_ade.jnkmodel_180724_bnf_gen22ind34 | 66 | PASS | 15.58 | 1.956 | 35.84 | 1.818 | 65.91 | 0.01388 | PASS |
| rulehub.published.mitra2019.24-jnk.fit_de.jnkmodel_180724_bnf_gen43ind6 | 66 | PASS | 15.22 | 1.494 | 35.68 | 1.449 | 66.12 | 0.01208 | PASS |
| rulehub.published.mitra2019.24-jnk.fit_pso.jnkmodel_180724_bnf_iter127p71 | 66 | PASS | 15.31 | 1.632 | 34.56 | 1.645 | 66.2 | 0.01436 | PASS |
| rulehub.published.mitra2019.24-jnk.fit_ss.jnkmodel_180724_bnf_iter29p0h4 | 66 | PASS | 15.52 | 1.297 | 33.82 | 1.324 | 66.1 | 0.01165 | PASS |
| rulehub.published.mitra2019.31-elephant.fit_ade.elephant_simplex_iter29_pt43-2 | 1 | PASS | 2.548 | 0.003369 | 27.92 | 0.01106 | 0.1958 | 0.0005379 | PASS |
| rulehub.published.mitra2019.31-elephant.fit_de.elephant_simplex_iter2_pt53-2 | 1 | PASS | 2.772 | 0.00338 | 29.43 | 0.01105 | 0.2422 | 0.0005457 | PASS |
| rulehub.published.mitra2019.31-elephant.fit_pso.elephant_simplex_init0 | 1 | PASS | 2.683 | 0.0033 | 28.19 | 0.0109 | 0.3515 | 0.0005326 | PASS |
| rulehub.published.mitra2019.31-elephant.fit_ss.elephant_simplex_init0 | 1 | PASS | 2.594 | 0.003387 | 28.24 | 0.01136 | 0.2052 | 0.0005565 | PASS |
| rulehub.published.mitra2019likelihood.model_ground | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019rab.rab_mon1ccz1_ox | 38 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019rab.rab_rab5_ox | 38 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019rab.rab_rab7_ox | 38 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019rab.rab_wt | 38 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mukhopadhyay2013.mukhopadhyay_2013 | 53 | PASS | 1.531 | 0.01878 | 27.74 | 0.0463 | 0.5213 | 0.001205 | PASS |
| rulehub.published.ordyan2020.mcamkiicaspike.mcamkii_ca_spike | 375 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| rulehub.published.pekalski2013.pekalski_2013 | 30 | PASS | 1.898 | 0.2155 | 33.29 | 0.5019 | 0.3822 | 0.002572 | PASS |
| rulehub.published.pybionetgen.core.model.model | 23 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.pybionetgen.core.parabolaground.parabola_ground | 1 | PASS | 1.233 | 0.00106 | 25.07 | 0.00616 | 0.2687 | 0.0003371 | PASS |
| rulehub.published.pybionetgen.core.polynomialground.polynomial_ground | 1 | PASS | 1.291 | 0.0011 | 25.11 | 0.007531 | 0.1965 | 0.0003123 | PASS |
| rulehub.published.pybionetgen.core.rafiground.rafi_ground | 6 | PASS | 2.019 | 0.01198 | 30.07 | 0.192 | 0.2437 | 0.0008577 | PASS |
| rulehub.published.pybionetgen.tests.errnofrees.errnofrees | 7 | PASS | 1.672 | 0.005119 | 28.83 | 0.02135 | 0.2949 | 0.0006811 | PASS |
| rulehub.published.pybionetgen.tests.nofrees.no_frees | 1 | PASS | 1.28 | 0.001086 | 27.04 | 0.001004 | 0.2642 | 0.0005405 | PASS |
| rulehub.published.pybionetgen.tests.parabola_bngl_files_special_cases_model_check.parabola | 1 | PASS | 1.253 | 0.0004414 | 25.56 | 0.0004216 | 0.2647 | 0.0002272 | PASS |
| rulehub.published.pybionetgen.tests.simpleaddactions.simple_addactions | 7 | PASS | 1.432 | 0.01144 | 26.22 | 0.03499 | 0.2437 | 0.001274 | PASS |
| rulehub.published.pybionetgen.tests.simpleanswer.simple_answer | 7 | PASS | 1.554 | 0.007326 | 26.52 | 0.0286 | 0.2571 | 0.0007388 | PASS |
| rulehub.published.pybionetgen.tests.simplegenonly.simple_genonly | 7 | PASS | 1.543 | 0.01279 | 26.85 | 0.0536 | 0.2769 | 0.001247 | PASS |
| rulehub.published.rulebasedegfrtutorial.rule_based_egfr_tutorial | 106 | PASS | 7.015 | 0.1896 | 45.05 | 0.4017 | 4.008 | 0.02046 | PASS |
| rulehub.published.salazar-cavazos2019.190127_cho_egfr_best-fit | 75 | PASS | 12.82 | 0.2382 | 46.86 | 1.61 | 5.206 | 0.009673 | PASS |
| rulehub.published.salazar-cavazos2019.190127_cho_egfr_epigen | 75 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.salazar-cavazos2019.190127_cho_egfr_sensitivity | 75 | PASS | 15.74 | 0.3813 | 47.05 | 2.102 | 5.217 | 0.009399 | PASS |
| rulehub.published.salazar-cavazos2019.190127_cho_ha_egfr_l858r | 75 | PASS | 13.22 | 0.3082 | 47.62 | 2.344 | 5.29 | 0.01091 | PASS |
| rulehub.published.salazar-cavazos2019.190127_hela | 75 | PASS | 12.95 | 0.2395 | 47 | 0.9423 | 5.279 | 0.00917 | PASS |
| rulehub.published.salazar-cavazos2019.190127_hmec | 75 | PASS | 12.92 | 0.2554 | 47.27 | 0.9068 | 5.212 | 0.009582 | PASS |
| rulehub.published.salazar-cavazos2019.190127_mcf10a | 75 | PASS | 12.86 | 0.251 | 48.16 | 0.899 | 5.238 | 0.009348 | PASS |
| rulehub.published.vilar2002b.vilar_2002b | 10 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.vilar2002c.vilar_2002c | 12 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.zhang2021.zhang_2021 | 150 | PASS | 6.993 | 0.82 | 46.88 | 1.222 | 3.136 | 0.006198 | PASS |
| rulehub.tutorials.caoscillatefunc.caoscillate_func | 4 | PASS | 1.585 | 0.02728 | 31.19 | 0.05622 | 0.2633 | 0.002764 | PASS |
| rulehub.tutorials.caoscillatesat.caoscillate_sat | 4 | PASS | 1.581 | 0.02776 | 32.67 | 0.05733 | 0.3151 | 0.002774 | PASS |
| rulehub.tutorials.egfrnet.egfr_net | 356 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.tutorials.egfrnetred.egfr_net_red | 40 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.tutorials.energyexample1.energy_example1 | 11 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'PI', read once at load for 'vol_CP', which is rea) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.tutorials.example1.example1 | 14 | PASS | 0.5118 | 0.00896 | 25.09 | 0.01282 | 0.3214 | 0.0008955 | PASS |
| rulehub.tutorials.general.quasiequilibrium.quasi_equilibrium | 3 | PASS | 0.3471 | 0.003327 | 25.51 | 0.0109 | 0.2729 | 0.0007941 | PASS |
| rulehub.tutorials.localfunc.localfunc | 7 | PASS | 1.409 | 0.002703 | 31.89 | 0.006308 | 0.2636 | 0.001169 | PASS |
| rulehub.tutorials.motivatingexample.motivating_example | 78 | PASS | 5.644 | 0.3978 | 40.11 | 0.5445 | 1.867 | 0.008341 | PASS |
| rulehub.tutorials.motivatingexamplecbngl.motivating_example_cbngl | 78 | PASS | 3.514 | 0.3343 | 41.1 | 0.4542 | 1.896 | 0.008418 | PASS |
| rulehub.tutorials.mwc.mwc | 22 | UNSUPPORTED (amici, bngsim: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.tutorials.nativetutorials.ab.ab | 3 | PASS | 0.3648 | 0.003365 | 26.09 | 0.008483 | 0.2825 | 0.000847 | PASS |
| rulehub.tutorials.nativetutorials.abc.abc | 3 | PASS | 0.2624 | 0.003401 | 23.83 | 0.009132 | 0.1992 | 0.001128 | PASS |
| rulehub.tutorials.nativetutorials.abcscan.abc_scan | 3 | PASS | 0.3228 | 0.001667 | 25.98 | 0.002419 | 0.2602 | 0.0004336 | PASS |
| rulehub.tutorials.nativetutorials.abp.abp | 4 | PASS | 1.401 | 0.004808 | 28.18 | 0.01516 | 0.2429 | 0.000969 | PASS |
| rulehub.tutorials.nativetutorials.abpapprox.abp_approx | 3 | PASS | 1.321 | 0.002703 | 30.92 | 0.01471 | 0.2261 | 0.0005385 | PASS |
| rulehub.tutorials.nativetutorials.bab.bab | 4 | PASS | 0.3978 | 0.002389 | 24.73 | 0.005834 | 0.2917 | 0.0004984 | PASS |
| rulehub.tutorials.nativetutorials.babcoop.bab_coop | 4 | PASS | 1.327 | 0.00286 | 27.06 | 0.007422 | 0.2848 | 0.0005321 | PASS |
| rulehub.tutorials.nativetutorials.babscan.bab_scan | 4 | PASS | 0.4045 | 0.002419 | 25.45 | 0.003515 | 0.2961 | 0.0005251 | PASS |
| rulehub.tutorials.nativetutorials.birthdeath.birth-death | 1 | PASS | 0.3042 | 0.001288 | 24.7 | 0.004283 | 0.2582 | 0.0004468 | PASS |
| rulehub.tutorials.nativetutorials.complexdegradation.complexdegradation | 6 | PASS | 0.4214 | 0.002989 | 20.95 | 0.004789 | 0.2937 | 0.0006324 | PASS |
| rulehub.tutorials.nativetutorials.egfrsimple.egfr_simple | 22 | PASS | 2.398 | 0.007743 | 28.9 | 0.0124 | 0.3496 | 0.00103 | PASS |
| rulehub.tutorials.nativetutorials.fceriji.fceri_ji | 354 | PASS | 34.53 | 0.9966 | 246 | 3.141 | 16.78 | 0.1283 | PASS |
| rulehub.tutorials.nativetutorials.fceriviz.fceri_viz | 257 | PASS | 27.07 | 0.9618 | 236.6 | 2.768 | 12.2 | 0.06922 | PASS |
| rulehub.tutorials.nativetutorials.gk.gk | 2 | PASS | 1.318 | 0.002647 | 27.36 | 0.005499 | 0.214 | 0.0005449 | PASS |
| rulehub.tutorials.nativetutorials.lisman.lisman | 4 | PASS | 1.03 | 0.002767 | 24.4 | 0.006702 | 0.2079 | 0.000557 | PASS |
| rulehub.tutorials.nativetutorials.lismanbifurcate.lisman_bifurcate | 4 | PASS | 0.3818 | 0.002575 | 24.21 | 0.003701 | 0.2804 | 0.0005583 | PASS |
| rulehub.tutorials.nativetutorials.lr.lr | 3 | PASS | 1.433 | 0.002196 | 28.27 | 0.00754 | 0.2929 | 0.0004296 | PASS |
| rulehub.tutorials.nativetutorials.lrcomp.lr_comp | 3 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'Vcell', read once at load for 'Vec', which is rea) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.tutorials.nativetutorials.lrr.lrr | 4 | PASS | 1.271 | 0.004626 | 27.07 | 0.01172 | 0.2574 | 0.0005945 | PASS |
| rulehub.tutorials.nativetutorials.lrrcomp.lrr_comp | 4 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'Vcell', read once at load for 'Vec', which is rea) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.tutorials.nativetutorials.lv.lv | 2 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.tutorials.nativetutorials.lvcomp.lv_comp | 2 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.tutorials.nativetutorials.organelletransport.organelle_transport | 11 | PASS | 1.421 | 0.009987 | 26.24 | 0.02201 | 0.248 | 0.00108 | PASS |
| rulehub.tutorials.nativetutorials.organelletransportstruct.organelle_transport_struct | 11 | PASS | 1.416 | 0.009972 | 25.46 | 0.02242 | 0.2269 | 0.001063 | PASS |
| rulehub.tutorials.nativetutorials.sir.sir | 3 | PASS | 1.359 | 0.002783 | 27.79 | 0.005337 | 0.2835 | 0.0006191 | PASS |
| rulehub.tutorials.nativetutorials.toggle.toggle | 2 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.tutorials.nativetutorials.visualize.visualize | 15 | PASS | 0.6138 | 0.01376 | 21.43 | 0.01835 | 0.3357 | 0.001641 | PASS |
| rulehub.tutorials.nfkb.nfkb | 22 | PASS |  |  |  |  | 0.4667 | 0.006797 | PASS |
| rulehub.tutorials.nfkbillustratingprotocols.nfkb_illustrating_protocols | 22 | PASS |  |  |  |  | 0.4623 | 0.002493 | PASS |
| rulehub.tutorials.simplesystem.simple_system | 4 | PASS | 0.37 | 0.005572 | 25.32 | 0.009526 | 0.2921 | 0.001259 | PASS |
| rulehub.tutorials.testangsynthesissimple.test_ang_synthesis_simple | 5 | PASS | 0.35 | 0.001196 | 30.25 | 0.002237 | 0.2728 | 0.0005748 | PASS |
| rulehub.tutorials.testmratio.test_mratio | 3 | BAD_TEST |  |  |  |  |  |  | withheld: correctness BAD_TEST |
| rulehub.tutorials.testsat.test_sat | 3 | PASS | 1.188 | 0.001806 | 30.56 | 0.003077 | 0.285 | 0.000552 | PASS |
| rulehub.tutorials.testsynthesiscbnglsimple.test_synthesis_cbngl_simple | 6 | PASS | 0.3719 | 0.001244 | 30.07 | 0.002381 | 0.2774 | 0.0006064 | PASS |
| rulehub.tutorials.testsynthesiscomplexsourcecbngl.test_synthesis_complex_source_cbngl | 8 | PASS | 0.3886 | 0.001347 | 30.32 | 0.002466 | 0.2859 | 0.0006318 | PASS |
| rulehub.tutorials.univsynth.univ_synth | 9 | UNSUPPORTED (bngsim: SensitivityUnsupportedError: Forward sensitivity is not supported for 'volEC', read once at load for the volume factor B) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulemonkey.tests.cpp.negative_rate_clamp_model | 2 | PASS | 1.281 | 0.001555 | 25.8 | 0.003047 | 0.2664 | 0.0005523 | PASS |
| rulemonkey.tests.models.nfsim_basicmodels.v29 | 1 | PASS | 0.3086 | 0.001012 | 25.34 | 0.001787 | 0.261 | 0.0003866 | PASS |
| rulemonkey.tests.models.nfsim_basicmodels.v30 | 2 | PASS | 0.2662 | 0.002981 | 29.67 | 0.005421 | 0.2457 | 0.001109 | PASS |
| rulemonkey.tests.models.nfsim_basicmodels.v32 | 3 | PASS | 0.3515 | 0.00376 | 29.94 | 0.007959 | 0.2671 | 0.001507 | PASS |

Structure not shown on 18 of 585 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

