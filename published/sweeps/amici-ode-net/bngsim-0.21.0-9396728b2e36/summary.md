## amici-ode-net: BNGsim vs AMICI: plain ODE on BNG .net networks (AMICI reads the exported SBML)

585 of 585 models have a correctness result: BAD_TEST 13, DIFF 26, PASS 507, REFERENCE_FAILED 38, UNSUPPORTED 1.
DIFF attributions by the sweep's checks: attributed: amici 10, attributed: both 1, unattributed 15.
amici refuted by other engines (REFERENCE_FAILED): 8.
Timed where both agreed: 507 models.
- other/bngsim warm solve, geometric mean 1.94 (95% CI 1.85-2.04; 507 models)
- other/bngsim pre-simulation, geometric mean 57.8 (95% CI 54.3-61.4; 502 models; 5 left out, whose compile came from a stored build, measured where it was built)

| model | species | finding | bngsim pre-sim s | bngsim solve s | other pre-sim s | other solve s | timing |
|---|---:|---|---:|---:|---:|---:|---|
| bngl_models.my_models.nf.bug_states_break_rb_plotting | 6 | PASS | 0.314 | 0.001268 | 25.68 | 0.00145 | PASS |
| bngl_models.my_models.ode.4var_model | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -12) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.4var_model_with_fdc | 6 | PASS | 0.5414 | 0.002028 | 35.37 | 0.0136 | PASS |
| bngl_models.my_models.ode.a_plus_b_2 | 9 | PASS | 0.2886 | 0.0004065 | 29.41 | 0.0008339 | PASS |
| bngl_models.my_models.ode.actcells_v11b | 11 | PASS | 1.632 | 0.007599 | 256.5 | 0.01409 | PASS |
| bngl_models.my_models.ode.after_bunching | 97 | PASS | 7.901 | 0.02208 | 52.72 | 0.04898 | PASS |
| bngl_models.my_models.ode.after_decoupling | 6 | PASS | 0.2738 | 0.0004734 | 24.83 | 0.0009229 | PASS |
| bngl_models.my_models.ode.after_scaling_test | 21 | PASS | 0.5701 | 0.003413 | 28.4 | 0.005686 | PASS |
| bngl_models.my_models.ode.air_travel_model | 6 | PASS | 0.2757 | 0.003112 | 23.3 | 0.004525 | PASS |
| bngl_models.my_models.ode.all_data_v3_scatter_search | 9 | PASS | 1.358 | 0.004101 | 252.8 | 0.008149 | PASS |
| bngl_models.my_models.ode.ampk_assembly_v1 | 47 | PASS | 0.9752 | 0.005022 | 29.33 | 0.01203 | PASS |
| bngl_models.my_models.ode.asymp | 3 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.atg_activation_v1 | 9 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.atg_activation_v2 | 14 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.atg_model_v12 | 9 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.atg_model_v14 | 9 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.atg_model_v16 | 4 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.atg_model_v2 | 185 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.atg_model_v7 | 4 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.atg_update_mtorc1_assembly_more_complete_scheme | 10 | PASS | 0.357 | 0.002638 | 27.13 | 0.00429 | PASS |
| bngl_models.my_models.ode.atg_update_mtorc1_assembly_v1 | 14 | PASS | 0.4951 | 0.001653 | 27.82 | 0.004318 | PASS |
| bngl_models.my_models.ode.avdyn | 4 | PASS | 1.294 | 0.002816 | 31.08 | 0.004546 | PASS |
| bngl_models.my_models.ode.avdyn2_ok | 5 | PASS | 3.621 | 0.002041 | 38.62 | 0.005748 | PASS |
| bngl_models.my_models.ode.avdyn4 | 3 | PASS | 1.195 | 0.00158 | 25.32 | 0.004263 | PASS |
| bngl_models.my_models.ode.avdyn6 | 3 | PASS | 1.463 | 0.003009 | 27.14 | 0.004491 | PASS |
| bngl_models.my_models.ode.basal_egfr_signaling_hela_s3 | 355 | PASS | 19.02 | 0.1848 | 661.2 | 0.6237 | PASS |
| bngl_models.my_models.ode.basal_receptor_signaling | 355 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.before_bunching | 593 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.before_decoupling | 8 | PASS | 0.3353 | 0.00158 | 23.88 | 0.002637 | PASS |
| bngl_models.my_models.ode.before_scaling | 31 | PASS | 0.7963 | 0.004172 | 30.58 | 0.006375 | PASS |
| bngl_models.my_models.ode.bergpurcell_v2 | 3 | PASS | 0.2683 | 0.0005696 | 24.98 | 0.00119 | PASS |
| bngl_models.my_models.ode.bergpurcell_v3 | 4 | PASS | 0.3258 | 0.001123 | 25.35 | 0.002092 | PASS |
| bngl_models.my_models.ode.bergpurcell_v4 | 4 | PASS | 0.3453 | 0.001228 | 26.68 | 0.002645 | PASS |
| bngl_models.my_models.ode.bertalanffy | 2 | PASS | 0.2677 | 0.0006934 | 24.4 | 0.001449 | PASS |
| bngl_models.my_models.ode.binding_dnp_bsa | 17 | PASS | 0.6201 | 0.004183 | 27.56 | 0.006608 | PASS |
| bngl_models.my_models.ode.bngl_book_testing | 3 | PASS | 0.2382 | 0.002206 | 23.95 | 0.003677 | PASS |
| bngl_models.my_models.ode.bogdan_1 | 1 | PASS | 0.355 | 0.0007182 | 25.09 | 0.001375 | PASS |
| bngl_models.my_models.ode.boris_model2_check_v1 | 1 | PASS | 0.3305 | 0.0007562 | 28.35 | 0.007536 | PASS |
| bngl_models.my_models.ode.boris_model3_check_v1 | 2 | PASS | 0.3469 | 0.0003071 | 28.83 | 0.002862 | PASS |
| bngl_models.my_models.ode.bp | 8 | PASS | 0.426 | 0.0009402 | 24.99 | 0.002428 | PASS |
| bngl_models.my_models.ode.bp_dct | 6 | PASS | 0.3316 | 0.001116 | 24.88 | 0.003487 | PASS |
| bngl_models.my_models.ode.bp_theory_dct | 10 | PASS | 0.3692 | 0.001903 | 31.9 | 0.005126 | PASS |
| bngl_models.my_models.ode.calcium2 | 3 | PASS | 0.3183 | 0.002067 | 32.16 | 0.004826 | PASS |
| bngl_models.my_models.ode.cam_ca_interaction_v1_1 | 3 | PASS | 1.432 | 0.001571 | 27.61 | 0.003231 | PASS |
| bngl_models.my_models.ode.cam_kras4b_pi3k_v1 | 10 | PASS | 0.392 | 0.002142 | 28.76 | 0.003618 | PASS |
| bngl_models.my_models.ode.cam_kras4b_pi3k_v5 | 45 | PASS | 2.769 | 0.01403 | 30.94 | 0.02267 | PASS |
| bngl_models.my_models.ode.caoscillate_sat_2 | 4 | PASS | 0.3578 | 0.002657 | 31.99 | 0.004255 | PASS |
| bngl_models.my_models.ode.catalysis | 10 | PASS | 0.394 | 0.002869 | 33.87 | 0.00454 | PASS |
| bngl_models.my_models.ode.check_scaling | 10 | PASS | 0.3803 | 0.002642 | 28.37 | 0.004724 | PASS |
| bngl_models.my_models.ode.compressed_model_hela | 577 | PASS | 12.38 | 0.04504 | 704.2 | 0.0552 | PASS |
| bngl_models.my_models.ode.compression_v1 | 8 | PASS | 0.2982 | 0.0006885 | 24.23 | 0.001213 | PASS |
| bngl_models.my_models.ode.continue | 5 | PASS | 0.2966 | 0.0006201 | 31.13 | 0.001005 | PASS |
| bngl_models.my_models.ode.corrected_mapk | 34 | PASS | 0.5082 | 0.007273 | 29.73 | 0.021 | PASS |
| bngl_models.my_models.ode.db_3rd_order_energybngl_v1 | 10 | PASS | 0.3366 | 0.0008324 | 25.4 | 0.001783 | PASS |
| bngl_models.my_models.ode.decay | 3 | PASS | 0.2672 | 0.0003417 | 26.21 | 0.0005751 | PASS |
| bngl_models.my_models.ode.degradation_test_2 | 11 | PASS | 0.3425 | 0.0009348 | 32.01 | 0.001385 | PASS |
| bngl_models.my_models.ode.detailed_balance | 5 | PASS | 0.3542 | 0.0009072 | 27.95 | 0.005072 | PASS |
| bngl_models.my_models.ode.df3_assembly_surface | 13 | PASS | 0.4107 | 0.00451 | 25.2 | 0.01562 | PASS |
| bngl_models.my_models.ode.df3_dissociation | 4 | PASS | 0.2609 | 0.00175 | 24.2 | 0.01848 | PASS |
| bngl_models.my_models.ode.dimer_phos2 | 16 | PASS | 0.4545 | 0.002698 | 33.8 | 0.00307 | PASS |
| bngl_models.my_models.ode.diversity | 8 | PASS | 1.36 | 0.005681 | 29.04 | 0.01119 | PASS |
| bngl_models.my_models.ode.double_exp | 4 | PASS | 0.3239 | 0.0004949 | 26.05 | 0.0009892 | PASS |
| bngl_models.my_models.ode.eff_val | 10 | PASS | 0.3437 | 0.002166 | 27.2 | 0.003527 | PASS |
| bngl_models.my_models.ode.eff_val_v4 | 15 | PASS | 0.4417 | 0.001917 | 28.77 | 0.003447 | PASS |
| bngl_models.my_models.ode.egfr_net_6 | 356 | PASS | 19.35 | 0.1724 | 273.4 | 0.5968 | PASS |
| bngl_models.my_models.ode.egfr_net_red_1 | 40 | PASS | 0.9301 | 0.01104 | 31.35 | 0.00898 | PASS |
| bngl_models.my_models.ode.egfr_path | 18 | PASS | 0.3839 | 0.0006071 | 24.93 | 0.0005714 | PASS |
| bngl_models.my_models.ode.egfr_path_1 | 18 | PASS | 0.3766 | 0.0005788 | 24.95 | 0.0005465 | PASS |
| bngl_models.my_models.ode.eid_v2_current_code_params | 26 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.eid_vs_rbm_18feb2022 | 53 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.elephant_9 | 1 | PASS | 0.3857 | 0.000277 | 27.43 | 0.002766 | PASS |
| bngl_models.my_models.ode.erlang | 13 | PASS | 0.2995 | 0.0009159 | 24.16 | 0.001284 | PASS |
| bngl_models.my_models.ode.errnofrees | 7 | PASS | 0.2335 | 0.00179 | 26.14 | 0.002425 | PASS |
| bngl_models.my_models.ode.error_with_too-much-nesting_5 | 2 | PASS | 0.3182 | 0.0008127 | 27.86 | 0.007222 | PASS |
| bngl_models.my_models.ode.example | 19 | PASS | 0.4535 | 0.003967 | 26.54 | 0.0101 | PASS |
| bngl_models.my_models.ode.examplemodel3 | 156 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.examplemodel4_v6 | 2 | PASS | 0.2718 | 0.001286 | 27 | 0.001405 | PASS |
| bngl_models.my_models.ode.exclude_test | 3 | PASS | 0.2986 | 0.001488 | 32.88 | 0.008295 | PASS |
| bngl_models.my_models.ode.fceri_ji | 354 | PASS | 17.13 | 0.292 | 248.2 | 0.3081 | PASS |
| bngl_models.my_models.ode.fceri_ji_4 | 354 | PASS | 17.37 | 0.2924 | 255.9 | 0.3066 | PASS |
| bngl_models.my_models.ode.fceri_ji_red_3 | 172 | PASS | 11.71 | 0.0557 | 78 | 0.08611 | PASS |
| bngl_models.my_models.ode.fdc_acd21_v1 | 19 | PASS | 1.321 | 0.003449 | 31.03 | 0.005154 | PASS |
| bngl_models.my_models.ode.filamentation_blue_v1 | 24 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -99 (too much work: it used up its step budget for the whole run, AMIC) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.file | 8 | PASS | 0.3315 | 0.00192 | 26.6 | 0.003292 | PASS |
| bngl_models.my_models.ode.fixedabundance | 15 | PASS | 0.2789 | 0.001623 | 32.12 | 0.004967 | PASS |
| bngl_models.my_models.ode.flu_dynamics_v1 | 14 | DIFF: amici wrong (third engine run_network) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.forward_sens_anal | 4 | PASS | 0.3283 | 0.0005011 | 26.2 | 0.001159 | PASS |
| bngl_models.my_models.ode.fqual_v1 | 1 | PASS | 0.4416 | 0.0007767 | 26.15 | 0.001508 | PASS |
| bngl_models.my_models.ode.full_model_v1 | 19 | PASS | 0.3971 | 0.005865 | 28.52 | 0.01319 | PASS |
| bngl_models.my_models.ode.harmonicoscillator | 26 | PASS | 0.4928 | 0.001565 | 29.02 | 0.001625 | PASS |
| bngl_models.my_models.ode.harmonicoscillator_redo_v1__patched | 27 | PASS | 0.6567 | 0.003575 | 27.41 | 0.003536 | PASS |
| bngl_models.my_models.ode.haugh2b | 12 | PASS | 0.3925 | 0.002358 | 27.74 | 0.002394 | PASS |
| bngl_models.my_models.ode.haugh2b_1 | 12 | PASS | 0.4493 | 0.000869 | 28.39 | 0.0009244 | PASS |
| bngl_models.my_models.ode.heise | 5 | PASS | 0.2979 | 0.001291 | 23.7 | 0.001491 | PASS |
| bngl_models.my_models.ode.hiv_v1 | 11 | PASS | 0.2701 | 0.002282 | 27.13 | 0.002457 | PASS |
| bngl_models.my_models.ode.hiv_v1_1 | 130 | PASS | 5.943 | 0.03073 | 74.25 | 0.02815 | PASS |
| bngl_models.my_models.ode.hiv_v2 | 22 | PASS | 0.4468 | 0.002974 | 27.28 | 0.005803 | PASS |
| bngl_models.my_models.ode.homodimerization | 3 | PASS | 0.3121 | 0.0006655 | 28.25 | 0.00129 | PASS |
| bngl_models.my_models.ode.ige | 9 | PASS | 0.3868 | 0.002827 | 30.5 | 0.007377 | PASS |
| bngl_models.my_models.ode.ige_v3_it_works | 63 | PASS | 2.464 | 0.01198 | 42.85 | 0.02423 | PASS |
| bngl_models.my_models.ode.ige_v3_naturalonly | 36 | PASS | 1.204 | 0.003673 | 30.18 | 0.008085 | PASS |
| bngl_models.my_models.ode.ige_v3_restructonly | 27 | PASS | 1.042 | 0.002481 | 31.43 | 0.007264 | PASS |
| bngl_models.my_models.ode.igf1r_model_v1 | 589 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.immob_compart_v1 | 58 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.immob_unavailr_v2 | 32 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.immob_unavailr_v4 | 62 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.immob_unavailr_v6 | 30 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.inhibitors | 2 | PASS | 0.2299 | 0.0006144 | 24.13 | 0.001388 | PASS |
| bngl_models.my_models.ode.inhibitors_1 | 13 | PASS | 0.3275 | 0.002104 | 47.56 | 0.002546 | PASS |
| bngl_models.my_models.ode.inhibitors_v2 | 8 | PASS | 1.208 | 0.0016 | 41.07 | 0.001988 | PASS |
| bngl_models.my_models.ode.issue_198_short | 4 | PASS | 0.251 | 0.001383 | 23.89 | 0.00154 | PASS |
| bngl_models.my_models.ode.italymodel_v7 | 29 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.junk | 30 | PASS | 0.5826 | 0.00544 | 33.74 | 0.007409 | PASS |
| bngl_models.my_models.ode.junk_2 | 4 | PASS | 1.162 | 0.004293 | 34.2 | 0.004312 | PASS |
| bngl_models.my_models.ode.kholodenko_2000 | 8 | PASS | 0.4112 | 0.008437 | 25.79 | 0.01127 | PASS |
| bngl_models.my_models.ode.kholodenko_2000_wsh | 8 | PASS | 0.4544 | 0.001031 | 26.23 | 0.007712 | PASS |
| bngl_models.my_models.ode.kinetics_mb1n | 5 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -12) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.kp | 38 | PASS | 0.9195 | 0.005219 | 29.07 | 0.01321 | PASS |
| bngl_models.my_models.ode.l_plus_r_v2 | 6 | PASS | 0.2308 | 0.0006992 | 24.63 | 0.006799 | PASS |
| bngl_models.my_models.ode.l_plus_r_v3b | 96 | PASS | 2.466 | 0.006084 | 39.77 | 0.01264 | PASS |
| bngl_models.my_models.ode.length | 8 | PASS | 0.2844 | 0.00083 | 24.29 | 0.001595 | PASS |
| bngl_models.my_models.ode.lifetime | 5 | PASS | 0.304 | 0.001411 | 27.35 | 0.003001 | PASS |
| bngl_models.my_models.ode.line_continuation | 3 | PASS | 0.2708 | 0.001213 | 27.07 | 0.002319 | PASS |
| bngl_models.my_models.ode.linear | 1 | PASS | 0.262 | 0.0006036 | 25.11 | 0.0006109 | PASS |
| bngl_models.my_models.ode.localfunc_2 | 3 | PASS | 0.2681 | 0.0003302 | 26 | 0.0005922 | PASS |
| bngl_models.my_models.ode.localfunc_3 | 6 | PASS | 0.3413 | 0.001605 | 27.26 | 0.002421 | PASS |
| bngl_models.my_models.ode.lr_binding | 10 | PASS | 0.4782 | 0.003054 | 28.36 | 0.01377 | PASS |
| bngl_models.my_models.ode.lv_1 | 2 | PASS | 0.2854 | 0.00406 | 27.91 | 0.009421 | PASS |
| bngl_models.my_models.ode.m15 | 31 | PASS | 1.875 | 0.005366 | 32.21 | 0.005855 | PASS |
| bngl_models.my_models.ode.m_vs_p_v1 | 18 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.macdonaldpike_29sep2010 | 6 | PASS | 0.3133 | 0.001105 | 25.52 | 0.002895 | PASS |
| bngl_models.my_models.ode.mapk_v1 | 298 | PASS | 10.81 | 0.03871 | 105.5 | 0.06647 | PASS |
| bngl_models.my_models.ode.mapk_v3 | 298 | PASS | 10.57 | 0.03636 | 126.9 | 0.05948 | PASS |
| bngl_models.my_models.ode.mcmillen_2002 | 4 | PASS | 0.335 | 0.003393 | 26.14 | 0.006942 | PASS |
| bngl_models.my_models.ode.meyer | 39 | PASS | 0.8043 | 0.00239 | 33.7 | 0.007466 | PASS |
| bngl_models.my_models.ode.mi_2nd_demo_v1 | 19 | PASS | 0.6564 | 0.001632 | 33.64 | 0.002064 | PASS |
| bngl_models.my_models.ode.mi_2nd_demo_v2b | 21 | PASS | 0.7301 | 0.006499 | 45.51 | 0.01037 | PASS |
| bngl_models.my_models.ode.mi_demo_v2 | 4 | PASS | 0.4141 | 0.001739 | 31.12 | 0.003723 | PASS |
| bngl_models.my_models.ode.michment | 5 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.model | 23 | PASS | 0.6498 | 0.004083 | 35.32 | 0.01491 | PASS |
| bngl_models.my_models.ode.model1 | 9 | PASS | 0.3174 | 0.001744 | 26.11 | 0.006888 | PASS |
| bngl_models.my_models.ode.model_1 | 29 | PASS | 0.5943 | 0.01661 | 32.93 | 0.01198 | PASS |
| bngl_models.my_models.ode.model_for_phase2_v12 | 32 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.model_for_phase2_v2 | 58 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.model_nac_phase1_v6 | 8 | PASS | 0.4383 | 0.00373 | 62.22 | 0.0073 | PASS |
| bngl_models.my_models.ode.model_phase1_svd_v1 | 7 | PASS | 1.199 | 0.006083 | 51.8 | 0.01139 | PASS |
| bngl_models.my_models.ode.model_step1_v1 | 10 | PASS | 0.3454 | 0.003831 | 40.37 | 0.006638 | PASS |
| bngl_models.my_models.ode.model_step2_v1 | 38 | PASS | 0.5526 | 0.01649 | 1052 | 0.02887 | PASS |
| bngl_models.my_models.ode.model_v600e_braf_v4 | 29 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.model_v600e_braf_v5 | 55 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.model_with_activatedcells_pybnf_v8 | 6 | PASS | 1.183 | 0.006415 | 34.33 | 0.01289 | PASS |
| bngl_models.my_models.ode.models_b | 94 | PASS | 2.512 | 0.005059 | 38.78 | 0.01156 | PASS |
| bngl_models.my_models.ode.models_c | 543 | PASS | 17.51 | 0.2069 | 1075 | 0.5808 | PASS |
| bngl_models.my_models.ode.models_c_smallest | 16 | PASS | 0.4599 | 0.00254 | 27.5 | 0.003558 | PASS |
| bngl_models.my_models.ode.models_f | 148 | PASS | 5.004 | 0.01092 | 59.67 | 0.02484 | PASS |
| bngl_models.my_models.ode.models_n | 624 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.models_n_smallest | 10 | PASS | 0.3951 | 0.001528 | 27.82 | 0.002393 | PASS |
| bngl_models.my_models.ode.modified_them_v1_1 | 25 | DIFF: amici wrong (third engine run_network) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.monobe_plusinh | 8 | PASS | 0.3014 | 0.00146 | 30.13 | 0.002485 | PASS |
| bngl_models.my_models.ode.motivating_example_2 | 78 | PASS | 2.244 | 0.008628 | 41.76 | 0.01141 | PASS |
| bngl_models.my_models.ode.motivating_example_cbngl_2 | 78 | PASS | 2.295 | 0.008435 | 41.88 | 0.01328 | PASS |
| bngl_models.my_models.ode.motor_1 | 4 | PASS | 0.3353 | 0.001371 | 27.47 | 0.001795 | PASS |
| bngl_models.my_models.ode.mtorc1_assembly_v1 | 9 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.mtorc1_assembly_v2 | 9 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.mtorc1_assembly_v3 | 330 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.multi_bonds | 5 | PASS | 0.3226 | 0.001329 | 26.35 | 0.002717 | PASS |
| bngl_models.my_models.ode.multiple_bonds_per_site | 5 | PASS | 0.3132 | 0.0005296 | 25.81 | 0.0009953 | PASS |
| bngl_models.my_models.ode.mwc | 22 | PASS | 0.4808 | 0.001953 | 28.81 | 0.003362 | PASS |
| bngl_models.my_models.ode.mwc_v1 | 11 | PASS | 0.4023 | 0.003696 | 28.11 | 0.01252 | PASS |
| bngl_models.my_models.ode.normal | 2 | PASS | 0.2995 | 0.0011 | 26.97 | 0.003042 | PASS |
| bngl_models.my_models.ode.nsrr_no | 21 | PASS | 0.5281 | 0.002026 | 27.55 | 0.004421 | PASS |
| bngl_models.my_models.ode.ode_model | 6 | PASS | 0.3372 | 0.001915 | 28.3 | 0.004534 | PASS |
| bngl_models.my_models.ode.oscillator_1 | 2 | PASS | 0.2685 | 0.005435 | 26.33 | 0.01117 | PASS |
| bngl_models.my_models.ode.pattern_counting | 58 | PASS | 1.558 | 0.005791 | 31.93 | 0.008593 | PASS |
| bngl_models.my_models.ode.pattern_test | 7 | PASS | 0.2855 | 0.0002533 | 30.54 | 0.0002251 | PASS |
| bngl_models.my_models.ode.pbpk_v1 | 4 | DIFF: amici wrong (third engine run_network) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.pbpk_v2 | 7 | DIFF: amici wrong (third engine run_network) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.person_v1 | 30 | PASS | 1.789 | 0.006339 | 29.22 | 0.006217 | PASS |
| bngl_models.my_models.ode.poly | 4 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -9) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.poly_net_truncated | 10 | PASS | 0.3493 | 0.002731 | 27.08 | 0.004468 | PASS |
| bngl_models.my_models.ode.post | 8 | PASS | 0.2996 | 0.001035 | 26.43 | 0.004954 | PASS |
| bngl_models.my_models.ode.primary_infection_v4 | 6 | PASS | 1.081 | 0.007765 | 39.15 | 0.01365 | PASS |
| bngl_models.my_models.ode.primary_infection_withfdcs | 6 | PASS | 0.4258 | 0.00277 | 31.67 | 0.005533 | PASS |
| bngl_models.my_models.ode.proliferation | 3 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.pt20485 | 46 | PASS | 0.7048 | 0.01091 | 30.27 | 0.01977 | PASS |
| bngl_models.my_models.ode.pulses_demo_fixed | 2 | DIFF: amici wrong (third engine run_network) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.rab_endosome_dynamics | 15 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.rab_v3 | 11 | PASS | 0.4895 | 0.01003 | 35.08 | 0.0124 | PASS |
| bngl_models.my_models.ode.rab_v5_4 | 36 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.race | 49 | PASS | 0.471 | 0.00168 | 29.13 | 0.003679 | PASS |
| bngl_models.my_models.ode.raf_dimerization_only_v1 | 12 | PASS | 0.346 | 0.002121 | 32.57 | 0.003764 | PASS |
| bngl_models.my_models.ode.raf_v1 | 7 | PASS | 0.2537 | 0.001194 | 27.47 | 0.00236 | PASS |
| bngl_models.my_models.ode.raf_v2 | 16 | PASS | 0.3535 | 0.001708 | 27.33 | 0.003391 | PASS |
| bngl_models.my_models.ode.rafi_ground_1 | 6 | PASS | 0.3635 | 0.0008682 | 28.82 | 0.001388 | PASS |
| bngl_models.my_models.ode.rag_ragulator_assembly_v2 | 15 | PASS | 0.4086 | 0.001185 | 29.43 | 0.002416 | PASS |
| bngl_models.my_models.ode.rag_ragulator_assembly_v4 | 15 | PASS | 0.3982 | 0.004169 | 27.69 | 0.0055 | PASS |
| bngl_models.my_models.ode.random_synthesis | 16 | PASS | 0.3673 | 0.0008879 | 24.7 | 0.007149 | PASS |
| bngl_models.my_models.ode.rapamycin_v1 | 4 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.ras_bistability_v2 | 31 | REFERENCE_FAILED: amici refuted by copasi, run_network |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.ras_effectors_v1b | 21 | PASS | 0.3671 | 0.001329 | 29.75 | 0.00312 | PASS |
| bngl_models.my_models.ode.ras_effectors_v2 | 181 | PASS | 4.178 | 0.02013 | 56.89 | 0.02549 | PASS |
| bngl_models.my_models.ode.ras_module | 12 | DIFF: amici wrong (third engine run_network) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.ras_wt_in_vitro | 13 | PASS | 0.3495 | 0.002254 | 27.88 | 0.003125 | PASS |
| bngl_models.my_models.ode.rasraf_cbngl_ebngl_v3 | 12 | DIFF: amici wrong (third engine run_network) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.rasraf_stdbngl_v3 | 6 | DIFF: amici wrong (third engine run_network) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.rassosgdp_v2 | 27 | PASS | 0.6789 | 0.004378 | 28.74 | 0.007376 | PASS |
| bngl_models.my_models.ode.rassosgdp_v3_copy_fit11 | 27 | PASS | 0.668 | 0.002862 | 30.31 | 0.006324 | PASS |
| bngl_models.my_models.ode.rbm_covid_v2 | 114 | PASS | 2.339 | 0.01417 | 34.23 | 0.02841 | PASS |
| bngl_models.my_models.ode.rbm_covid_v3 | 182 | PASS | 5.091 | 0.0193 | 42.53 | 0.03894 | PASS |
| bngl_models.my_models.ode.reduced_igf1r_hela_cell_specific_model | 577 | PASS | 12.16 | 0.05424 | 756.7 | 0.07218 | PASS |
| bngl_models.my_models.ode.repressilator_3 | 15 | PASS | 0.3996 | 0.008636 | 28.71 | 0.01029 | PASS |
| bngl_models.my_models.ode.residence_time | 10 | PASS | 0.3167 | 0.002915 | 24.91 | 0.005861 | PASS |
| bngl_models.my_models.ode.save_human_ige_fceri_binding | 4 | PASS | 0.3158 | 0.0008249 | 28.9 | 0.001584 | PASS |
| bngl_models.my_models.ode.sayak | 2 | PASS | 0.2344 | 0.0009957 | 30 | 0.005674 | PASS |
| bngl_models.my_models.ode.scaff_22_ground_1 | 85 | PASS | 2.757 | 0.0155 | 35.27 | 0.01283 | PASS |
| bngl_models.my_models.ode.secant | 3 | PASS | 0.2475 | 0.001511 | 25.08 | 0.002938 | PASS |
| bngl_models.my_models.ode.secant2 | 3 | PASS | 0.3719 | 0.0008678 | 26.61 | 0.003433 | PASS |
| bngl_models.my_models.ode.seiar_model_22jun2022 | 5 | PASS | 0.3124 | 0.001035 | 26.96 | 0.00338 | PASS |
| bngl_models.my_models.ode.seir_ex_v21jun2022 | 4 | PASS | 0.2948 | 0.003161 | 26.09 | 0.01003 | PASS |
| bngl_models.my_models.ode.sensitivity | 74 | PASS | 0.7925 | 0.002831 | 30.51 | 0.005834 | PASS |
| bngl_models.my_models.ode.sensitivity_1 | 19 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.sensitivity_2ndtry_v0 | 9 | PASS | 0.2949 | 0.002186 | 25.3 | 0.004972 | PASS |
| bngl_models.my_models.ode.shp2_base_model_2 | 149 | PASS | 6.1 | 0.02321 | 59.27 | 0.03157 | PASS |
| bngl_models.my_models.ode.simple1 | 14 | PASS | 0.388 | 0.0008713 | 32.41 | 0.0008662 | PASS |
| bngl_models.my_models.ode.simple_1 | 5 | PASS | 1.224 | 0.00769 | 32.67 | 0.01036 | PASS |
| bngl_models.my_models.ode.simple_cbngl | 25 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.simple_muliligand_model_ss_1 | 62 | PASS | 1.98 | 0.008061 | 39.43 | 0.01648 | PASS |
| bngl_models.my_models.ode.simple_syk_tuning_phos | 228 | PASS | 6.832 | 0.02053 | 70.7 | 0.07245 | PASS |
| bngl_models.my_models.ode.simplifications_v1 | 31 | PASS | 0.4603 | 0.003534 | 28.54 | 0.006509 | PASS |
| bngl_models.my_models.ode.sir_2 | 3 | PASS | 0.2917 | 0.002192 | 27.34 | 0.005279 | PASS |
| bngl_models.my_models.ode.sir_v4 | 7 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -99) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.sir_v5 | 4 | PASS | 2.611 | 0.00652 | 31 | 0.01416 | PASS |
| bngl_models.my_models.ode.sos_with_4_prs_sites | 90 | PASS | 4.966 | 0.0156 | 52.24 | 0.02368 | PASS |
| bngl_models.my_models.ode.specialconstants | 3 | PASS | 0.2864 | 0.0003116 | 31.23 | 0.003071 | PASS |
| bngl_models.my_models.ode.state_change | 3 | PASS | 0.2519 | 0.001135 | 24.12 | 0.002654 | PASS |
| bngl_models.my_models.ode.steric_v1 | 7 | PASS | 0.3307 | 0.001151 | 24.45 | 0.002315 | PASS |
| bngl_models.my_models.ode.study | 46 | PASS | 0.7379 | 0.004805 | 29.29 | 0.008347 | PASS |
| bngl_models.my_models.ode.susan | 195 | PASS | 11.18 | 0.02838 | 95.66 | 0.0696 | PASS |
| bngl_models.my_models.ode.synthesis | 3 | PASS | 1.233 | 0.0003213 | 24.42 | 0.0005655 | PASS |
| bngl_models.my_models.ode.synthesis_v3 | 5 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.tace_module | 14 | PASS | 0.395 | 0.0005244 | 30.82 | 0.000936 | PASS |
| bngl_models.my_models.ode.tc | 1 | PASS | 0.2093 | 0.001024 | 25.96 | 0.001374 | PASS |
| bngl_models.my_models.ode.temp | 4 | PASS | 0.2755 | 0.0005859 | 26.4 | 0.001988 | PASS |
| bngl_models.my_models.ode.test | 42 | PASS | 1.167 | 0.003619 | 29.73 | 0.006191 | PASS |
| bngl_models.my_models.ode.test2 | 18 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.test_07feb2018 | 3 | PASS | 0.2523 | 0.0009032 | 25.29 | 0.001681 | PASS |
| bngl_models.my_models.ode.test_2 | 4 | PASS | 0.2869 | 0.001364 | 25.35 | 0.002258 | PASS |
| bngl_models.my_models.ode.test_5 | 51 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.test_6 | 12 | PASS | 0.418 | 0.001534 | 26.08 | 0.009047 | PASS |
| bngl_models.my_models.ode.test_7 | 1 | PASS | 0.2276 | 0.0007374 | 23.73 | 0.001348 | PASS |
| bngl_models.my_models.ode.test_ang_synthesis_simple | 5 | PASS | 0.2882 | 0.0005801 | 31.52 | 0.00122 | PASS |
| bngl_models.my_models.ode.test_bw_reset | 3 | PASS | 0.2623 | 0.00102 | 27.15 | 0.001924 | PASS |
| bngl_models.my_models.ode.test_fixed | 3 | PASS | 0.2713 | 0.001135 | 30.69 | 0.001375 | PASS |
| bngl_models.my_models.ode.test_fixed_1 | 12 | PASS | 0.3962 | 0.001117 | 32.04 | 0.002375 | PASS |
| bngl_models.my_models.ode.test_func | 3 | PASS | 0.3177 | 0.007154 | 26.48 | 0.009641 | PASS |
| bngl_models.my_models.ode.test_mm | 3 | PASS | 0.3176 | 0.001021 | 34.48 | 0.001508 | PASS |
| bngl_models.my_models.ode.test_network_gen | 354 | PASS | 17.23 | 0.2963 | 250.4 | 0.3052 | PASS |
| bngl_models.my_models.ode.test_paramname | 3 | PASS | 0.2531 | 0.0003602 | 25.01 | 0.0004258 | PASS |
| bngl_models.my_models.ode.test_synthesis_complex | 5 | PASS | 0.2871 | 0.0006496 | 31.31 | 0.001311 | PASS |
| bngl_models.my_models.ode.test_synthesis_complex_0_cbngl | 6 | PASS | 0.2456 | 0.0006616 | 24.7 | 0.001317 | PASS |
| bngl_models.my_models.ode.test_whitespace | 3 | PASS | 0.2734 | 0.0003741 | 26.77 | 0.0007999 | PASS |
| bngl_models.my_models.ode.them | 9 | PASS | 0.3277 | 0.001847 | 27.54 | 0.004062 | PASS |
| bngl_models.my_models.ode.them_v1 | 9 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.tlmr | 5 | PASS | 0.2931 | 0.000543 | 24.16 | 0.0006149 | PASS |
| bngl_models.my_models.ode.toy-jim | 25 | PASS | 0.6649 | 0.001129 | 31.81 | 0.001133 | PASS |
| bngl_models.my_models.ode.toy-jim_1 | 25 | PASS | 0.6813 | 0.002349 | 30.98 | 0.002801 | PASS |
| bngl_models.my_models.ode.toy-jim_2 | 25 | PASS | 0.8018 | 0.003009 | 31.78 | 0.003017 | PASS |
| bngl_models.my_models.ode.trafficking_v2 | 4 | PASS | 0.2984 | 0.0004542 | 26.01 | 0.001222 | PASS |
| bngl_models.my_models.ode.transport_v2 | 2 | PASS | 0.2927 | 0.000305 | 25.62 | 0.000943 | PASS |
| bngl_models.my_models.ode.transport_v3 | 3 | DIFF: amici wrong (third engine run_network) |  |  |  |  | withheld: correctness DIFF |
| bngl_models.my_models.ode.triad_with_drugs | 12 | PASS | 0.3441 | 0.001964 | 32.15 | 0.003212 | PASS |
| bngl_models.my_models.ode.v600e_braf_v1 | 11 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| bngl_models.my_models.ode.vaccine_v01 | 30 | PASS | 1.444 | 0.00368 | 29.12 | 0.004783 | PASS |
| bngl_models.my_models.ode.vdyn | 2 | PASS | 0.2332 | 0.0003367 | 24.03 | 0.0004737 | PASS |
| bngl_models.my_models.ode.waiting_time | 4 | PASS | 0.2948 | 0.0006917 | 25.9 | 0.004617 | PASS |
| bngl_models.my_models.ode.wofsy_goldstein | 6 | PASS | 0.3675 | 0.001139 | 26.84 | 0.001636 | PASS |
| bngl_models.my_models.ode.x3_2 | 31 | PASS | 0.556 | 0.0003075 | 30.63 | 0.0005617 | PASS |
| rulehub.examples.biology.aktsignaling.akt-signaling | 20 | PASS | 0.4161 | 0.004037 | 33.26 | 0.00609 | PASS |
| rulehub.examples.biology.allostericactivation.allosteric-activation | 19 | PASS | 0.3467 | 0.005057 | 27.49 | 0.00684 | PASS |
| rulehub.examples.biology.ampksignaling.ampk-signaling | 11 | PASS | 0.3861 | 0.003306 | 31.99 | 0.006129 | PASS |
| rulehub.examples.biology.apoptosiscascade.apoptosis-cascade | 20 | PASS | 0.4717 | 0.007465 | 33.77 | 0.01134 | PASS |
| rulehub.examples.biology.autoactivationloop.auto-activation-loop | 6 | DIFF: unattributed (checks disagree: third engine run_network -> amici; third engine copasi -> bngsim) |  |  |  |  | withheld: correctness DIFF |
| rulehub.examples.biology.autophagyregulation.autophagy-regulation | 11 | PASS | 0.3535 | 0.002176 | 28.41 | 0.002949 | PASS |
| rulehub.examples.biology.bcrsignaling.bcr-signaling | 14 | PASS | 0.3978 | 0.004868 | 26.97 | 0.005972 | PASS |
| rulehub.examples.biology.betaadrenergicresponse.beta-adrenergic-response | 19 | PASS | 0.4758 | 0.0007701 | 29.11 | 0.002622 | PASS |
| rulehub.examples.biology.bistabletoggleswitch.bistable-toggle-switch | 12 | PASS | 0.3506 | 0.003556 | 26.29 | 0.00493 | PASS |
| rulehub.examples.biology.bloodcoagulationthrombin.blood-coagulation-thrombin | 15 | PASS | 0.4937 | 0.002811 | 32.42 | 0.004022 | PASS |
| rulehub.examples.biology.bmpsignaling.bmp-signaling | 19 | PASS | 0.4756 | 0.004365 | 29.36 | 0.00562 | PASS |
| rulehub.examples.biology.brusselatoroscillator.brusselator-oscillator | 4 | PASS | 0.3358 | 0.002139 | 25.87 | 0.004113 | PASS |
| rulehub.examples.biology.calcineurinnfatpathway.calcineurin-nfat-pathway | 11 | PASS | 0.3166 | 0.004342 | 32.37 | 0.00601 | PASS |
| rulehub.examples.biology.caspaseactivationloop.caspase-activation-loop | 11 | PASS | 0.4276 | 0.006271 | 27.19 | 0.009619 | PASS |
| rulehub.examples.biology.cd40signaling.cd40-signaling | 14 | PASS | 0.3935 | 0.003092 | 29.29 | 0.005166 | PASS |
| rulehub.examples.biology.cellcyclecheckpoint.cell-cycle-checkpoint | 20 | PASS | 0.6586 | 0.006505 | 28.18 | 0.01128 | PASS |
| rulehub.examples.biology.checkpointkinasesignaling.checkpoint-kinase-signaling | 15 | PASS | 0.4109 | 0.002139 | 26.28 | 0.003638 | PASS |
| rulehub.examples.biology.chemotaxissignaltransduction.chemotaxis-signal-transduction | 13 | PASS | 0.3846 | 0.003446 | 25.93 | 0.007899 | PASS |
| rulehub.examples.biology.circadianoscillator.circadian-oscillator | 9 | PASS | 0.3083 | 0.003303 | 23.11 | 0.006906 | PASS |
| rulehub.examples.biology.clockbmal1genecircuit.clock-bmal1-gene-circuit | 9 | PASS | 0.4388 | 0.001407 | 28.21 | 0.002884 | PASS |
| rulehub.examples.biology.competitiveenzymeinhibition.competitive-enzyme-inhibition | 8 | PASS | 0.3069 | 0.001909 | 23.87 | 0.004878 | PASS |
| rulehub.examples.biology.complementactivationcascade.complement-activation-cascade | 14 | PASS | 0.3585 | 0.005551 | 26.92 | 0.006655 | PASS |
| rulehub.examples.biology.contactinhibitionhippoyap.contact-inhibition-hippo-yap | 13 | PASS | 0.376 | 0.005427 | 27.89 | 0.009505 | PASS |
| rulehub.examples.biology.cooperativebinding.cooperative-binding | 11 | PASS | 0.4132 | 0.0008068 | 26.72 | 0.001659 | PASS |
| rulehub.examples.biology.dnadamagerepair.dna-damage-repair | 18 | PASS | 0.3806 | 0.003495 | 25.17 | 0.004326 | PASS |
| rulehub.examples.biology.dnamethylationdynamics.dna-methylation-dynamics | 7 | PASS | 0.3746 | 0.004704 | 28.06 | 0.006884 | PASS |
| rulehub.examples.biology.dr5apoptosissignaling.dr5-apoptosis-signaling | 25 | PASS | 0.5599 | 0.002566 | 26.56 | 0.00616 | PASS |
| rulehub.examples.biology.dualsitephosphorylation.dual-site-phosphorylation | 10 | PASS | 0.3365 | 0.00235 | 32.48 | 0.005201 | PASS |
| rulehub.examples.biology.e2frbcellcycleswitch.e2f-rb-cell-cycle-switch | 9 | PASS | 0.3624 | 0.003731 | 29.88 | 0.005573 | PASS |
| rulehub.examples.biology.egfrsignalingpathway.egfr-signaling-pathway | 66 | PASS | 2.109 | 0.01106 | 33.17 | 0.01379 | PASS |
| rulehub.examples.biology.eif2astressresponse.eif2a-stress-response | 9 | PASS | 0.3253 | 0.002973 | 24.2 | 0.004627 | PASS |
| rulehub.examples.biology.endosomalsortingrab.endosomal-sorting-rab | 10 | PASS | 0.3639 | 0.004119 | 28.15 | 0.007335 | PASS |
| rulehub.examples.biology.erknucleartranslocation.erk-nuclear-translocation | 13 | PASS | 0.388 | 0.004366 | 32.24 | 0.00587 | PASS |
| rulehub.examples.biology.erstressresponse.er-stress-response | 8 | PASS | 0.3061 | 0.002523 | 23.27 | 0.005525 | PASS |
| rulehub.examples.biology.fgfsignalingpathway.fgf-signaling-pathway | 86 | PASS | 3.06 | 0.00963 | 36.97 | 0.01243 | PASS |
| rulehub.examples.biology.gas6axlsignaling.gas6-axl-signaling | 50 | PASS | 3.594 | 0.01589 | 30.46 | 0.03676 | PASS |
| rulehub.examples.biology.geneexpressiontoggle.gene-expression-toggle | 4 | PASS | 0.2782 | 0.001333 | 24.06 | 0.003481 | PASS |
| rulehub.examples.biology.glioblastomaegfrviiisignaling.glioblastoma-egfrviii-signaling | 10 | PASS | 0.4171 | 0.006514 | 27.19 | 0.01 | PASS |
| rulehub.examples.biology.glycolysisbranchpoint.glycolysis-branch-point | 3 | PASS | 0.2579 | 0.0008109 | 25.15 | 0.001464 | PASS |
| rulehub.examples.biology.gpcrdesensitizationarrestin.gpcr-desensitization-arrestin | 14 | PASS | 0.3917 | 0.002601 | 27.51 | 0.00475 | PASS |
| rulehub.examples.biology.hedgehogsignalingpathway.hedgehog-signaling-pathway | 14 | PASS | 0.3919 | 0.005898 | 25.93 | 0.01097 | PASS |
| rulehub.examples.biology.hematopoieticgrowthfactor.hematopoietic-growth-factor | 9 | PASS | 0.3013 | 0.0002626 | 23.15 | 0.0008634 | PASS |
| rulehub.examples.biology.hif1adegradationloop.hif1a_degradation_loop | 7 | PASS | 0.3286 | 0.001745 | 25.49 | 0.002484 | PASS |
| rulehub.examples.biology.hypoxiaresponsesignaling.hypoxia-response-signaling | 5 | PASS | 0.2808 | 0.00167 | 24.05 | 0.003708 | PASS |
| rulehub.examples.biology.il1bsignaling.il1b-signaling | 12 | PASS | 0.3821 | 0.001569 | 25.34 | 0.006076 | PASS |
| rulehub.examples.biology.il6jakstatpathway.il6-jak-stat-pathway | 28 | PASS | 0.7892 | 0.007863 | 28.4 | 0.01109 | PASS |
| rulehub.examples.biology.immunesynapseformation.immune-synapse-formation | 8 | PASS | 0.2971 | 0.001205 | 24.42 | 0.001805 | PASS |
| rulehub.examples.biology.inflammasomeactivation.inflammasome-activation | 9 | PASS | 0.2484 | 0.001073 | 23.76 | 0.001868 | PASS |
| rulehub.examples.biology.inositolphosphatemetabolism.inositol-phosphate-metabolism | 6 | PASS | 0.2736 | 0.001341 | 26.8 | 0.002912 | PASS |
| rulehub.examples.biology.insulinglucosehomeostasis.insulin-glucose-homeostasis | 9 | PASS | 0.2302 | 0.002128 | 26.33 | 0.005194 | PASS |
| rulehub.examples.biology.interferonsignaling.interferon-signaling | 9 | PASS | 0.3011 | 0.0006618 | 24.28 | 0.002238 | PASS |
| rulehub.examples.biology.ire1axbp1erstress.ire1a-xbp1-er-stress | 10 | PASS | 0.4186 | 0.002662 | 28.48 | 0.004522 | PASS |
| rulehub.examples.biology.jakstatcytokinesignaling.jak-stat-cytokine-signaling | 7 | PASS | 0.3061 | 0.00243 | 24.13 | 0.005502 | PASS |
| rulehub.examples.biology.jnkmapksignaling.jnk-mapk-signaling | 21 | PASS | 0.9729 | 0.008195 | 29.74 | 0.009753 | PASS |
| rulehub.examples.biology.kirchannelregulation.kir-channel-regulation | 10 | PASS | 1.448 | 0.004488 | 28.41 | 0.008306 | PASS |
| rulehub.examples.biology.lacoperonregulation.lac-operon-regulation | 9 | PASS | 0.3034 | 0.001408 | 24.37 | 0.003615 | PASS |
| rulehub.examples.biology.lipidmediatedpip3signaling.lipid-mediated-pip3-signaling | 9 | PASS | 0.3622 | 0.002866 | 31.95 | 0.004718 | PASS |
| rulehub.examples.biology.ltypecalciumchanneldynamics.l-type-calcium-channel-dynamics | 10 | UNSUPPORTED (bngsim: SimulationError: Simulation failed: At t=18.5 the state has come to rest on the surface of a state-dependent rate-law sw) |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulehub.examples.biology.mapksignalingcascade.mapk-signaling-cascade | 10 | PASS | 0.313 | 0.0006722 | 23.06 | 0.002214 | PASS |
| rulehub.examples.biology.michaelismentenkinetics.michaelis-menten-kinetics | 4 | PASS | 0.28 | 0.001471 | 24.53 | 0.002225 | PASS |
| rulehub.examples.biology.mtorc2signaling.mtorc2-signaling | 15 | PASS | 0.4409 | 0.002595 | 28.79 | 0.004387 | PASS |
| rulehub.examples.biology.mtorsignaling.mtor-signaling | 8 | PASS | 0.319 | 0.002311 | 24.5 | 0.004248 | PASS |
| rulehub.examples.biology.myogenicdifferentiation.myogenic-differentiation | 6 | PASS | 0.2945 | 0.001818 | 23.51 | 0.003515 | PASS |
| rulehub.examples.biology.negativefeedbackloop.negative-feedback-loop | 4 | PASS | 0.252 | 0.001245 | 23.58 | 0.002889 | PASS |
| rulehub.examples.biology.neurotransmitterrelease.neurotransmitter-release | 8 | PASS | 0.272 | 0.002485 | 24.27 | 0.004593 | PASS |
| rulehub.examples.biology.nfkbfeedback.nfkb-feedback | 7 | PASS | 0.3291 | 0.004683 | 27.08 | 0.006718 | PASS |
| rulehub.examples.biology.nocgmpsignaling.no-cgmp-signaling | 6 | PASS | 0.2882 | 0.002013 | 25.52 | 0.004693 | PASS |
| rulehub.examples.biology.notchdeltalateralinhibition.notch-delta-lateral-inhibition | 4 | PASS | 0.2882 | 0.001248 | 24.57 | 0.003301 | PASS |
| rulehub.examples.biology.oxidativestressresponse.oxidative-stress-response | 8 | PASS | 0.2656 | 0.002384 | 23.89 | 0.004188 | PASS |
| rulehub.examples.biology.p38mapksignaling.p38-mapk-signaling | 8 | PASS | 0.3563 | 0.0006839 | 26.18 | 0.001771 | PASS |
| rulehub.examples.biology.p53mdm2oscillator.p53-mdm2-oscillator | 2 | PASS | 0.2487 | 0.0015 | 23.86 | 0.003874 | PASS |
| rulehub.examples.biology.parp1mediateddnarepair.parp1-mediated-dna-repair | 7 | PASS | 0.3608 | 0.006171 | 25.78 | 0.01008 | PASS |
| rulehub.examples.biology.phosphorelaychain.phosphorelay-chain | 6 | PASS | 0.2841 | 0.002688 | 25.28 | 0.005326 | PASS |
| rulehub.examples.biology.plateletactivation.platelet-activation | 10 | PASS | 0.3189 | 0.001531 | 26 | 0.002837 | PASS |
| rulehub.examples.biology.predatorpreydynamics.predator-prey-dynamics | 2 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.examples.biology.quorumsensingcircuit.quorum-sensing-circuit | 5 | PASS | 0.2819 | 0.002257 | 23.32 | 0.004857 | PASS |
| rulehub.examples.biology.rabgtpasecycle.rab-gtpase-cycle | 8 | PASS | 0.2999 | 0.002044 | 24.06 | 0.003825 | PASS |
| rulehub.examples.biology.ranklranksignaling.rankl-rank-signaling | 10 | PASS | 0.3989 | 0.001094 | 27.29 | 0.003014 | PASS |
| rulehub.examples.biology.rasgefgapcycle.ras-gef-gap-cycle | 7 | PASS | 0.292 | 0.001703 | 24.97 | 0.002982 | PASS |
| rulehub.examples.biology.repressilatoroscillator.repressilator-oscillator | 12 | PASS | 0.3351 | 0.002904 | 25.72 | 0.006867 | PASS |
| rulehub.examples.biology.retinoicacidsignaling.retinoic-acid-signaling | 8 | PASS | 0.3031 | 0.00112 | 24.03 | 0.001836 | PASS |
| rulehub.examples.biology.rhogtpaseactincytoskeleton.rho-gtpase-actin-cytoskeleton | 10 | PASS | 0.3304 | 0.003129 | 25.08 | 0.006356 | PASS |
| rulehub.examples.biology.shp2phosphataseregulation.shp2-phosphatase-regulation | 7 | PASS | 0.3374 | 0.001191 | 26.51 | 0.002135 | PASS |
| rulehub.examples.biology.signalamplificationcascade.signal-amplification-cascade | 6 | PASS | 0.2987 | 0.001778 | 31.15 | 0.004085 | PASS |
| rulehub.examples.biology.simpledimerization.simple-dimerization | 3 | PASS | 0.2578 | 0.000535 | 23.99 | 0.001107 | PASS |
| rulehub.examples.biology.sirepidemicmodel.sir-epidemic-model | 3 | PASS | 0.2516 | 0.002139 | 23.87 | 0.00533 | PASS |
| rulehub.examples.biology.smadtgfbetasignaling.smad-tgf-beta-signaling | 8 | PASS | 0.2225 | 0.002587 | 24.07 | 0.005348 | PASS |
| rulehub.examples.biology.sonichedgehoggradient.sonic-hedgehog-gradient | 4 | PASS | 0.3234 | 0.001259 | 27.09 | 0.002186 | PASS |
| rulehub.examples.biology.stat3mediatedtranscription.stat3-mediated-transcription | 43 | PASS | 0.6176 | 0.00595 | 29.67 | 0.01175 | PASS |
| rulehub.examples.biology.stressresponseadaptation.stress-response-adaptation | 4 | PASS | 0.2782 | 0.0005219 | 24.02 | 0.001238 | PASS |
| rulehub.examples.biology.synapticplasticityltp.synaptic-plasticity-ltp | 10 | PASS | 0.3323 | 0.002158 | 32.18 | 0.003783 | PASS |
| rulehub.examples.biology.tcellactivation.t-cell-activation | 4 | PASS | 0.3066 | 0.001106 | 31.59 | 0.003277 | PASS |
| rulehub.examples.biology.tlr3dsrnasensing.tlr3-dsrna-sensing | 33 | PASS | 1.413 | 0.005392 | 30.12 | 0.01068 | PASS |
| rulehub.examples.biology.tnfinducedapoptosis.tnf-induced-apoptosis | 10 | PASS | 0.3085 | 0.003997 | 23.31 | 0.006389 | PASS |
| rulehub.examples.biology.twocomponentsystem.two-component-system | 5 | PASS | 0.2887 | 0.002076 | 24.22 | 0.004514 | PASS |
| rulehub.examples.biology.vegfangiogenesis.vegf-angiogenesis | 21 | PASS | 0.5431 | 0.009442 | 26.7 | 0.01165 | PASS |
| rulehub.examples.biology.viralsensinginnateimmunity.viral-sensing-innate-immunity | 10 | PASS | 0.3274 | 0.002915 | 24.88 | 0.005481 | PASS |
| rulehub.examples.biology.wntbetacateninsignaling.wnt-beta-catenin-signaling | 32 | PASS | 0.509 | 0.006011 | 26.67 | 0.006503 | PASS |
| rulehub.examples.biology.woundhealingpdgfsignaling.wound-healing-pdgf-signaling | 8 | PASS | 0.2966 | 0.001043 | 24.03 | 0.001901 | PASS |
| rulehub.examples.compartments.compartmentendocytosis.compartment_endocytosis | 5 | PASS | 0.2926 | 0.001661 | 24.06 | 0.003796 | PASS |
| rulehub.examples.compartments.compartmentmembranebound.compartment_membrane_bound | 3 | PASS | 0.2433 | 0.0004714 | 23.98 | 0.001141 | PASS |
| rulehub.examples.compartments.compartmentnestedtransport.compartment_nested_transport | 3 | PASS | 0.2232 | 0.001582 | 24.11 | 0.003445 | PASS |
| rulehub.examples.compartments.compartmentnucleartransport.compartment_nuclear_transport | 2 | PASS | 0.2631 | 0.001041 | 24.32 | 0.001865 | PASS |
| rulehub.examples.compartments.compartmentorganelleexchange.compartment_organelle_exchange | 3 | PASS | 0.2557 | 0.001288 | 23.66 | 0.002843 | PASS |
| rulehub.examples.cs.csdiffiehellman.cs_diffie_hellman | 6 | PASS | 1.566 | 0.001921 | 33.11 | 0.002397 | PASS |
| rulehub.examples.cs.cshashfunction.cs_hash_function | 9 | PASS | 2.542 | 0.00643 | 35.47 | 0.001713 | PASS |
| rulehub.examples.cs.cshuffman.cs_huffman | 7 | PASS | 0.2898 | 0.001749 | 23.75 | 0.004275 | PASS |
| rulehub.examples.cs.csmontecarlopi.cs_monte_carlo_pi | 2 | PASS | 0.2028 | 0.0006741 | 26.29 | 0.00191 | PASS |
| rulehub.examples.cs.cspagerank.cs_pagerank | 4 | PASS | 0.2839 | 0.000674 | 25.55 | 0.00124 | PASS |
| rulehub.examples.cs.cspidcontroller.cs_pid_controller | 5 | PASS | 1.356 | 0.003826 | 32.35 | 0.007217 | PASS |
| rulehub.examples.ecology.ecocoevolutionhostparasite.eco_coevolution_host_parasite | 6 | DIFF: both wrong (tight tolerance, capped step) |  |  |  |  | withheld: correctness DIFF |
| rulehub.examples.ecology.ecolotkavolterragrid.eco_lotka_volterra_grid | 4 | PASS | 0.2724 | 0.004785 | 23.7 | 0.008604 | PASS |
| rulehub.examples.ecology.ecorockpaperscissorsspatial.eco_rock_paper_scissors_spatial | 3 | PASS | 0.2425 | 0.0005888 | 23.93 | 0.001867 | PASS |
| rulehub.examples.energy.energyallosterymwc.energy_allostery_mwc | 7 | PASS | 0.3276 | 0.001183 | 25.26 | 0.002563 | PASS |
| rulehub.examples.energy.energycatalysismm.energy_catalysis_mm | 4 | PASS | 0.2949 | 0.001187 | 25.9 | 0.002296 | PASS |
| rulehub.examples.energy.energycooperativityadh.energy_cooperativity_adh | 4 | PASS | 0.2918 | 0.001996 | 27.16 | 0.003116 | PASS |
| rulehub.examples.energy.energylinearchain.energy_linear_chain | 3 | PASS | 0.2811 | 0.001004 | 27.7 | 0.002508 | PASS |
| rulehub.examples.energy.energytransportpump.energy_transport_pump | 6 | PASS | 0.2175 | 0.001394 | 30.52 | 0.003134 | PASS |
| rulehub.examples.feature-demos.featurefunctionalratesvolume.feature_functional_rates_volume | 3 | PASS | 0.2882 | 0.001192 | 25.36 | 0.002736 | PASS |
| rulehub.examples.feature-demos.featureglobalfunctionsscan.feature_global_functions_scan | 2 | PASS | 1.279 | 0.0007912 | 25.4 | 0.003433 | PASS |
| rulehub.examples.feature-demos.featuresymmetryfactorscyclic.feature_symmetry_factors_cyclic | 3 | PASS | 0.2833 | 0.0004515 | 24.56 | 0.0007886 | PASS |
| rulehub.examples.feature-demos.featuresynthesisdegradationss.feature_synthesis_degradation_ss | 1 | PASS | 0.2346 | 0.0003876 | 23.38 | 0.001015 | PASS |
| rulehub.examples.generative.gmraymarcher.gm_ray_marcher | 12 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| rulehub.examples.genetics.geneticbistabilityenergy.genetic_bistability_energy | 12 | PASS | 0.3608 | 0.004026 | 26.51 | 0.008545 | PASS |
| rulehub.examples.genetics.geneticdnareplicationstochastic.genetic_dna_replication_stochastic | 3 | PASS | 0.2524 | 0.001559 | 24.12 | 0.003117 | PASS |
| rulehub.examples.genetics.geneticgoodwinoscillator.genetic_goodwin_oscillator | 5 | PASS | 0.2969 | 0.001152 | 24.2 | 0.002874 | PASS |
| rulehub.examples.genetics.genetictranslationkinetics.genetic_translation_kinetics | 6 | PASS | 0.2938 | 0.001458 | 24.14 | 0.002811 | PASS |
| rulehub.examples.genetics.geneticturingpattern1d.genetic_turing_pattern_1d | 8 | PASS | 0.3759 | 0.004312 | 26.88 | 0.00699 | PASS |
| rulehub.examples.meta.metaformalgametheory.meta_formal_game_theory | 2 | PASS | 0.287 | 0.0002818 | 25.39 | 0.000553 | PASS |
| rulehub.examples.meta.metaformalmolecularclock.meta_formal_molecular_clock | 4 | PASS | 0.2662 | 0.002108 | 24.15 | 0.01004 | PASS |
| rulehub.examples.meta.metaformalpetrinet.meta_formal_petri_net | 4 | PASS | 0.2258 | 0.002312 | 25.06 | 0.004751 | PASS |
| rulehub.examples.meta.mtarithmeticcompiler.mt_arithmetic_compiler | 5 | PASS | 1.316 | 0.000842 | 33.74 | 0.000992 | PASS |
| rulehub.examples.meta.mtbnglinterpreter.mt_bngl_interpreter | 3 | PASS | 0.2829 | 0.001439 | 30.27 | 0.002575 | PASS |
| rulehub.examples.meta.mtmusicsequencer.mt_music_sequencer | 9 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -99 (too much work: it used up its step budget for the whole run, AMIC) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.examples.meta.mtpascaltriangle.mt_pascal_triangle | 15 | PASS | 0.329 | 0.002545 | 31.54 | 0.003239 | PASS |
| rulehub.examples.meta.mtquine.mt_quine | 4 | PASS | 0.28 | 0.0003997 | 31.39 | 0.0007396 | PASS |
| rulehub.examples.ml.mlgradientdescent.ml_gradient_descent | 5 | PASS | 1.522 | 0.004364 | 28.62 | 0.003025 | PASS |
| rulehub.examples.ml.mlhopfield.ml_hopfield | 3 | PASS | 1.704 | 0.00288 | 28.34 | 0.002835 | PASS |
| rulehub.examples.ml.mlkmeans.ml_kmeans | 4 | PASS | 15.39 | 0.002494 | 67.15 | 0.0007571 | PASS |
| rulehub.examples.ml.mlqlearning.ml_q_learning | 5 | PASS | 1.706 | 0.1854 | 30.76 | 0.005131 | PASS |
| rulehub.examples.ml.mlsvm.ml_svm | 3 | PASS | 3.712 | 0.00134 | 58.13 | 0.0007201 | PASS |
| rulehub.examples.ml.nnxor.nn_xor | 15 | REFERENCE_FAILED: amici refuted by copasi, run_network |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.examples.physics.phlorenzattractor.ph_lorenz_attractor | 3 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.examples.physics.phnbodygravity.ph_nbody_gravity | 6 | PASS | 1.532 | 0.002745 | 32.98 | 0.00744 | PASS |
| rulehub.examples.physics.phschrodinger.ph_schrodinger | 10 | PASS | 1.974 | 0.007777 | 32.08 | 0.006146 | PASS |
| rulehub.examples.physics.phwaveequation.ph_wave_equation__patched | 10 | DIFF: amici wrong (third engine run_network) |  |  |  |  | withheld: correctness DIFF |
| rulehub.examples.processes.processautophagyflux.process_autophagy_flux | 5 | PASS | 0.2914 | 0.001568 | 24.87 | 0.003425 | PASS |
| rulehub.examples.processes.processcelladhesionstrength.process_cell_adhesion_strength | 6 | PASS | 0.3145 | 0.0008727 | 24.77 | 0.001311 | PASS |
| rulehub.examples.processes.processkineticproofreadingtcr.process_kinetic_proofreading_tcr | 9 | PASS | 0.3297 | 0.003017 | 25.34 | 0.005861 | PASS |
| rulehub.examples.processes.processquorumsensingswitch.process_quorum_sensing_switch | 7 | PASS | 0.2923 | 0.000924 | 23.63 | 0.001783 | PASS |
| rulehub.examples.signal-processing.spfouriersynthesizer.sp_fourier_synthesizer | 7 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| rulehub.examples.signal-processing.spimageconvolution.sp_image_convolution | 35 | PASS | 1.311 | 0.001092 | 33.21 | 0.0009353 | PASS |
| rulehub.examples.signal-processing.spkalmanfilter.sp_kalman_filter | 6 | PASS | 1.833 | 0.003077 | 29.89 | 0.004966 | PASS |
| rulehub.examples.synbio.synbiobandpassfilter.synbio_band_pass_filter | 4 | PASS | 0.2847 | 0.001645 | 30.16 | 0.003508 | PASS |
| rulehub.examples.synbio.synbiocountermolecular.synbio_counter_molecular | 5 | PASS | 0.2914 | 0.0005514 | 23.99 | 0.001622 | PASS |
| rulehub.examples.synbio.synbioedgedetector.synbio_edge_detector | 3 | PASS | 0.2583 | 0.0005672 | 31.58 | 0.001072 | PASS |
| rulehub.examples.synbio.synbiologicgatesenzymatic.synbio_logic_gates_enzymatic | 7 | PASS | 0.2867 | 0.0006354 | 29.67 | 0.00221 | PASS |
| rulehub.examples.synbio.synbiooscillatorsynchronization.synbio_oscillator_synchronization | 5 | PASS | 0.2695 | 0.001479 | 23.67 | 0.005399 | PASS |
| rulehub.examples.wacky.wackyalchemystone.wacky_alchemy_stone | 3 | PASS | 0.1854 | 0.001356 | 23.86 | 0.003507 | PASS |
| rulehub.examples.wacky.wackyblackhole.wacky_black_hole | 2 | PASS | 0.2398 | 0.001365 | 25.79 | 0.002464 | PASS |
| rulehub.examples.wacky.wackybouncingball.wacky_bouncing_ball | 4 | PASS | 0.2639 | 0.001426 | 23.94 | 0.003079 | PASS |
| rulehub.examples.wacky.wackytrafficjamasep.wacky_traffic_jam_asep | 32 | PASS | 0.465 | 0.00453 | 28.47 | 0.006283 | PASS |
| rulehub.examples.wacky.wackyzombieinfection.wacky_zombie_infection | 3 | PASS | 0.276 | 0.0007542 | 25.59 | 0.00183 | PASS |
| rulehub.published.an2009.an_2009 | 76 | PASS | 1.364 | 0.04344 | 28.5 | 0.06643 | PASS |
| rulehub.published.barua2007.barua_2007 | 149 | PASS | 5.988 | 0.01366 | 58.77 | 0.01485 | PASS |
| rulehub.published.barua2009.barua_2009__patched | 11 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -99 (too much work: it used up its step budget for the whole run, AMIC) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.barua2013.barua_2013__patched | 409 | PASS | 11.41 | 0.1876 | 234.3 | 0.1873 | PASS |
| rulehub.published.baruabcr2012.baruabcr_2012 | 1122 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.blinov2006.blinov_2006 | 356 | PASS | 19.56 | 0.2339 | 273 | 1.236 | PASS |
| rulehub.published.cheemalavagujakstat.cheemalavagu_jak_stat | 53 | PASS | 0.887 | 0.006358 | 33.7 | 0.008903 | PASS |
| rulehub.published.dreisigmeyer2008.lac_operon_dreisigmeyer2008 | 3 | PASS | 0.4022 | 0.001603 | 24.55 | 0.00317 | PASS |
| rulehub.published.fcerifyn.fceri_fyn | 1281 | REFERENCE_FAILED (amici: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: SBML import + C++ compile)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.gardner2000.genetic_switch_gardner2000 | 2 | PASS | 0.2659 | 0.0006832 | 24.8 | 0.001436 | PASS |
| rulehub.published.harmon2017.antigen_pulses_harmon2017 | 23 | PASS | 0.5784 | 0.004047 | 32.72 | 0.01529 | PASS |
| rulehub.published.hat2016.hat_2016 | 53 | PASS | 0.9061 | 0.006758 | 41.13 | 0.009648 | PASS |
| rulehub.published.hlavacek1999.steric_effects_hlavacek1999 | 20 | PASS | 1.58 | 0.003212 | 31.28 | 0.01728 | PASS |
| rulehub.published.hlavacek2001.kinetic_proofreading_hlavacek2001 | 9 | PASS | 0.3572 | 0.002268 | 26.13 | 0.003301 | PASS |
| rulehub.published.hlavacek2018egg.egg | 1 | PASS | 0.2748 | 0.0006324 | 25.67 | 0.002 | PASS |
| rulehub.published.hlavacek2018elephant.elephant_efa | 1 | PASS | 0.357 | 0.0007065 | 25.68 | 0.006945 | PASS |
| rulehub.published.hlavacek2018elephant.elephant_fit | 1 | PASS | 0.3838 | 0.0006604 | 28.99 | 0.006692 | PASS |
| rulehub.published.hlavacek2018restructuration.after_scaling | 21 | PASS | 0.4491 | 0.004402 | 27.31 | 0.007401 | PASS |
| rulehub.published.jaruszewiczblonska2023.jaruszewicz-blonska_2023 | 6 | PASS | 0.3038 | 0.0005572 | 25.16 | 0.001691 | PASS |
| rulehub.published.kocieniewski2012.kocieniewski_2012 | 85 | PASS | 2.75 | 0.01304 | 35.75 | 0.01026 | PASS |
| rulehub.published.korwek2023.korwek_2023 | 53 | PASS | 0.6957 | 0.004874 | 38.9 | 0.01132 | PASS |
| rulehub.published.lang2024.lang_2024 | 73 | PASS | 2.041 | 0.01892 | 38.94 | 0.04506 | PASS |
| rulehub.published.linerk2019.lin_erk_2019 | 34 | PASS | 0.541 | 0.006148 | 28.79 | 0.01767 | PASS |
| rulehub.published.lintcr2019.lin_tcr_2019 | 37 | PASS | 0.6492 | 0.004223 | 27.82 | 0.01789 | PASS |
| rulehub.published.mitra2019.02-egfr.egfr_ground | 356 | PASS | 19.41 | 0.2299 | 269.4 | 0.2881 | PASS |
| rulehub.published.mitra2019.05-threestep.fit_ade.m1_gen95ind15 | 4 | PASS | 0.2823 | 0.001217 | 25.9 | 0.001636 | PASS |
| rulehub.published.mitra2019.05-threestep.fit_de.m1_gen97ind4 | 4 | PASS | 0.2335 | 0.0004332 | 24.42 | 0.0006087 | PASS |
| rulehub.published.mitra2019.05-threestep.fit_pso.m1_iter95p18 | 4 | PASS | 0.2867 | 0.001125 | 26.49 | 0.001649 | PASS |
| rulehub.published.mitra2019.05-threestep.fit_ss.m1_iter74p0h2 | 4 | PASS | 0.2872 | 0.0007723 | 26.77 | 0.001106 | PASS |
| rulehub.published.mitra2019.05-threestep.m1_ground | 4 | PASS | 0.2807 | 0.0004401 | 24.21 | 0.000675 | PASS |
| rulehub.published.mitra2019.06-degranulation.fit_ade.model_tofit_gen157ind72 | 23 | PASS | 0.5608 | 0.004439 | 33.27 | 0.01437 | PASS |
| rulehub.published.mitra2019.06-degranulation.fit_de.model_tofit_gen212ind104 | 23 | PASS | 0.6448 | 0.005261 | 33.12 | 0.0146 | PASS |
| rulehub.published.mitra2019.06-degranulation.fit_ss.model_tofit_iter137p1h5 | 23 | PASS | 0.6823 | 0.004791 | 34.61 | 0.01528 | PASS |
| rulehub.published.mitra2019.06-degranulation.output_mcmc.model_tofit_iter120596run2 | 23 | PASS | 0.6644 | 0.004561 | 32.7 | 0.01584 | PASS |
| rulehub.published.mitra2019.06-degranulation.output_pt.model_tofit_iter176262run23 | 23 | PASS | 0.6386 | 0.004035 | 29.81 | 0.01458 | PASS |
| rulehub.published.mitra2019.07-egg.fit_ade.egg_gen99ind23 | 1 | PASS | 0.271 | 0.0006073 | 24.94 | 0.001918 | PASS |
| rulehub.published.mitra2019.07-egg.fit_de.egg_gen99ind7 | 1 | PASS | 0.2495 | 0.000592 | 24.94 | 0.001875 | PASS |
| rulehub.published.mitra2019.07-egg.fit_pso.egg_iter94p25 | 1 | PASS | 0.2974 | 0.0006456 | 26.68 | 0.001929 | PASS |
| rulehub.published.mitra2019.07-egg.fit_ss.egg_iter99p7h0 | 1 | PASS | 0.2409 | 0.0002518 | 24.83 | 0.0007137 | PASS |
| rulehub.published.mitra2019.13-receptor.example5_starting_point | 15 | PASS | 0.5399 | 0.002474 | 28.49 | 0.002737 | PASS |
| rulehub.published.mitra2019.15-igf1r.fit_ade.igf1r_fit_all_gen20ind12 | 27 | PASS | 0.6365 | 0.002675 | 28.98 | 0.002691 | PASS |
| rulehub.published.mitra2019.15-igf1r.fit_de.igf1r_fit_all_gen19ind47 | 27 | PASS | 0.6199 | 0.001336 | 29.2 | 0.001374 | PASS |
| rulehub.published.mitra2019.15-igf1r.fit_pso.igf1r_fit_all_iter16p0 | 27 | PASS | 0.5696 | 0.003613 | 29.13 | 0.003761 | PASS |
| rulehub.published.mitra2019.15-igf1r.fit_ss.igf1r_fit_all_iter6p1h4 | 27 | PASS | 0.5489 | 0.0041 | 28.11 | 0.003744 | PASS |
| rulehub.published.mitra2019.18-mapk.fit_ade.scaff-22_tofit_gen25ind40 | 85 | PASS | 2.751 | 0.01478 | 38.39 | 0.01357 | PASS |
| rulehub.published.mitra2019.18-mapk.fit_de.scaff-22_tofit_gen11ind20 | 85 | PASS | 2.719 | 0.01502 | 36.81 | 0.01334 | PASS |
| rulehub.published.mitra2019.18-mapk.fit_pso.scaff-22_tofit_iter17p14 | 85 | PASS | 2.75 | 0.0158 | 37.9 | 0.01283 | PASS |
| rulehub.published.mitra2019.18-mapk.fit_ss.scaff-22_tofit_iter28p2h5 | 85 | PASS | 2.786 | 0.01545 | 38.6 | 0.0134 | PASS |
| rulehub.published.mitra2019.18-mapk.scaff-22_ground | 85 | PASS | 2.735 | 0.01577 | 36.1 | 0.01257 | PASS |
| rulehub.published.mitra2019.19-raf-constraint.fit_ade.rafi_gen1ind9 | 6 | PASS | 0.3336 | 0.001527 | 28.18 | 0.002464 | PASS |
| rulehub.published.mitra2019.19-raf-constraint.fit_de.rafi_gen3ind25 | 6 | PASS | 0.363 | 0.000909 | 29.41 | 0.001472 | PASS |
| rulehub.published.mitra2019.19-raf-constraint.fit_pso.rafi_iter1p15 | 6 | PASS | 0.3594 | 0.002314 | 29.3 | 0.003744 | PASS |
| rulehub.published.mitra2019.19-raf-constraint.fit_ss.rafi_iter2p5h1 | 6 | PASS | 0.3278 | 0.002549 | 28.89 | 0.004105 | PASS |
| rulehub.published.mitra2019.20-raf-constraint4.fit_ade.rafi_gen7ind22 | 6 | PASS | 0.3594 | 0.003528 | 27.8 | 0.005314 | PASS |
| rulehub.published.mitra2019.20-raf-constraint4.fit_de.rafi_gen0ind36 | 6 | PASS | 0.3587 | 0.0009212 | 29.61 | 0.001463 | PASS |
| rulehub.published.mitra2019.20-raf-constraint4.fit_pso.rafi_iter4p27 | 6 | PASS | 0.3433 | 0.003901 | 27.36 | 0.006044 | PASS |
| rulehub.published.mitra2019.20-raf-constraint4.fit_ss.rafi_iter2p0h1 | 6 | PASS | 0.3642 | 0.003333 | 29.76 | 0.00532 | PASS |
| rulehub.published.mitra2019.24-jnk.fit_ade.jnkmodel_180724_bnf_gen22ind34 | 66 | REFERENCE_FAILED: amici refuted by copasi, run_network |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.24-jnk.fit_de.jnkmodel_180724_bnf_gen43ind6 | 66 | REFERENCE_FAILED: amici refuted by copasi, run_network |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.24-jnk.fit_pso.jnkmodel_180724_bnf_iter127p71 | 66 | REFERENCE_FAILED: amici refuted by copasi, run_network |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.24-jnk.fit_ss.jnkmodel_180724_bnf_iter29p0h4 | 66 | REFERENCE_FAILED: amici refuted by copasi, run_network |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.mitra2019.31-elephant.fit_ade.elephant_simplex_iter29_pt43-2 | 1 | PASS | 0.3489 | 0.0003572 | 26.35 | 0.003726 | PASS |
| rulehub.published.mitra2019.31-elephant.fit_de.elephant_simplex_iter2_pt53-2 | 1 | PASS | 0.4003 | 0.0002751 | 26.61 | 0.002719 | PASS |
| rulehub.published.mitra2019.31-elephant.fit_pso.elephant_simplex_init0 | 1 | PASS | 0.2971 | 0.0004819 | 25.89 | 0.006538 | PASS |
| rulehub.published.mitra2019.31-elephant.fit_ss.elephant_simplex_init0 | 1 | PASS | 0.2886 | 0.0006994 | 27.17 | 0.007183 | PASS |
| rulehub.published.mitra2019likelihood.model_ground | 23 | PASS | 0.6539 | 0.005317 | 31.72 | 0.006021 | PASS |
| rulehub.published.mitra2019rab.rab_mon1ccz1_ox | 38 | PASS | 1.016 | 0.01133 | 31.32 | 0.01299 | PASS |
| rulehub.published.mitra2019rab.rab_rab5_ox | 38 | PASS | 1.031 | 0.01085 | 31.15 | 0.01316 | PASS |
| rulehub.published.mitra2019rab.rab_rab7_ox | 38 | PASS | 0.9963 | 0.01046 | 28.36 | 0.01316 | PASS |
| rulehub.published.mitra2019rab.rab_wt | 38 | PASS | 1.021 | 0.006846 | 32.22 | 0.008195 | PASS |
| rulehub.published.mukhopadhyay2013.mukhopadhyay_2013 | 53 | PASS | 0.8072 | 0.00119 | 29.02 | 0.002495 | PASS |
| rulehub.published.ordyan2020.mcamkiicaspike.mcamkii_ca_spike | 375 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| rulehub.published.pekalski2013.pekalski_2013 | 30 | PASS | 0.4028 | 0.002041 | 34.38 | 0.01059 | PASS |
| rulehub.published.pybionetgen.core.model.model | 23 | PASS | 0.6552 | 0.004016 | 33.69 | 0.01496 | PASS |
| rulehub.published.pybionetgen.core.parabolaground.parabola_ground | 1 | PASS | 0.2317 | 0.0003056 | 24.77 | 0.002756 | PASS |
| rulehub.published.pybionetgen.core.polynomialground.polynomial_ground | 1 | PASS | 0.2693 | 0.0007892 | 25.91 | 0.008926 | PASS |
| rulehub.published.pybionetgen.core.rafiground.rafi_ground | 6 | PASS | 0.3364 | 0.002366 | 29.29 | 0.003861 | PASS |
| rulehub.published.pybionetgen.tests.errnofrees.errnofrees | 7 | PASS | 0.3191 | 0.00191 | 25.17 | 0.002495 | PASS |
| rulehub.published.pybionetgen.tests.nofrees.no_frees | 1 | REFERENCE_FAILED: amici refuted by copasi, run_network |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.pybionetgen.tests.parabola_bngl_files_special_cases_model_check.parabola | 1 | REFERENCE_FAILED: amici refuted by copasi, run_network |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.pybionetgen.tests.simpleaddactions.simple_addactions | 7 | PASS | 0.3176 | 0.002698 | 25.94 | 0.002846 | PASS |
| rulehub.published.pybionetgen.tests.simpleanswer.simple_answer | 7 | PASS | 0.317 | 0.002032 | 25.14 | 0.002709 | PASS |
| rulehub.published.pybionetgen.tests.simplegenonly.simple_genonly | 7 | PASS | 0.3138 | 0.003351 | 25.28 | 0.00497 | PASS |
| rulehub.published.rulebasedegfrtutorial.rule_based_egfr_tutorial | 106 | PASS | 4.396 | 0.01924 | 46.99 | 0.0266 | PASS |
| rulehub.published.salazar-cavazos2019.190127_cho_egfr_best-fit | 75 | PASS | 5.587 | 0.01506 | 52.58 | 0.01547 | PASS |
| rulehub.published.salazar-cavazos2019.190127_cho_egfr_epigen | 75 | PASS | 5.64 | 0.01118 | 52 | 0.03764 | PASS |
| rulehub.published.salazar-cavazos2019.190127_cho_egfr_sensitivity | 75 | PASS | 5.574 | 0.01076 | 51 | 0.009751 | PASS |
| rulehub.published.salazar-cavazos2019.190127_cho_ha_egfr_l858r | 75 | PASS | 5.59 | 0.01581 | 50.49 | 0.03158 | PASS |
| rulehub.published.salazar-cavazos2019.190127_hela | 75 | PASS | 5.623 | 0.01477 | 50.7 | 0.05789 | PASS |
| rulehub.published.salazar-cavazos2019.190127_hmec | 75 | PASS | 5.744 | 0.01504 | 51.3 | 0.0299 | PASS |
| rulehub.published.salazar-cavazos2019.190127_mcf10a | 75 | PASS | 5.66 | 0.01488 | 50.9 | 0.05958 | PASS |
| rulehub.published.vilar2002b.vilar_2002b | 10 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.vilar2002c.vilar_2002c | 12 | REFERENCE_FAILED (amici: RuntimeError: AMICI simulation failed with status -1 (too much work: it used up its step budget for the whole run, AMICI) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.zhang2021.zhang_2021 | 150 | PASS | 3.671 | 0.006057 | 53.55 | 0.01218 | PASS |
| rulehub.tutorials.caoscillatefunc.caoscillate_func | 4 | PASS | 0.3356 | 0.006212 | 32.83 | 0.009621 | PASS |
| rulehub.tutorials.caoscillatesat.caoscillate_sat | 4 | PASS | 0.387 | 0.00758 | 29.72 | 0.01207 | PASS |
| rulehub.tutorials.egfrnet.egfr_net | 356 | PASS | 19.6 | 0.2015 | 284.4 | 0.3566 | PASS |
| rulehub.tutorials.egfrnetred.egfr_net_red | 40 | PASS | 0.976 | 0.00456 | 29.48 | 0.003615 | PASS |
| rulehub.tutorials.energyexample1.energy_example1 | 11 | PASS | 0.3969 | 0.00246 | 28.48 | 0.0135 | PASS |
| rulehub.tutorials.example1.example1 | 14 | PASS | 0.3541 | 0.001935 | 23.95 | 0.002312 | PASS |
| rulehub.tutorials.general.quasiequilibrium.quasi_equilibrium | 3 | PASS | 0.25 | 0.001238 | 25.47 | 0.005052 | PASS |
| rulehub.tutorials.localfunc.localfunc | 7 | PASS | 0.3424 | 0.001712 | 31.5 | 0.002389 | PASS |
| rulehub.tutorials.motivatingexample.motivating_example | 78 | PASS | 2.246 | 0.008284 | 41.21 | 0.01132 | PASS |
| rulehub.tutorials.motivatingexamplecbngl.motivating_example_cbngl | 78 | PASS | 2.281 | 0.00833 | 41.56 | 0.01302 | PASS |
| rulehub.tutorials.mwc.mwc | 22 | PASS | 0.5043 | 0.005779 | 28.71 | 0.009128 | PASS |
| rulehub.tutorials.nativetutorials.ab.ab | 3 | PASS | 0.2632 | 0.001175 | 25.07 | 0.00305 | PASS |
| rulehub.tutorials.nativetutorials.abc.abc | 3 | PASS | 0.2763 | 0.0008713 | 24.1 | 0.001823 | PASS |
| rulehub.tutorials.nativetutorials.abcscan.abc_scan | 3 | PASS | 0.2514 | 0.001149 | 24.31 | 0.001565 | PASS |
| rulehub.tutorials.nativetutorials.abp.abp | 4 | PASS | 0.2846 | 0.002651 | 27.46 | 0.01021 | PASS |
| rulehub.tutorials.nativetutorials.abpapprox.abp_approx | 3 | PASS | 0.3067 | 0.0005405 | 30.78 | 0.003189 | PASS |
| rulehub.tutorials.nativetutorials.bab.bab | 4 | PASS | 0.3102 | 0.001328 | 23.7 | 0.003023 | PASS |
| rulehub.tutorials.nativetutorials.babcoop.bab_coop | 4 | PASS | 0.2707 | 0.0005224 | 25.36 | 0.001182 | PASS |
| rulehub.tutorials.nativetutorials.babscan.bab_scan | 4 | PASS | 0.2893 | 0.001351 | 24.52 | 0.001828 | PASS |
| rulehub.tutorials.nativetutorials.birthdeath.birth-death | 1 | PASS | 0.2486 | 0.0007167 | 23.58 | 0.002788 | PASS |
| rulehub.tutorials.nativetutorials.complexdegradation.complexdegradation | 6 | PASS | 0.2793 | 0.001401 | 24.13 | 0.002037 | PASS |
| rulehub.tutorials.nativetutorials.egfrsimple.egfr_simple | 22 | PASS | 0.5954 | 0.0008935 | 28.2 | 0.001019 | PASS |
| rulehub.tutorials.nativetutorials.fceriji.fceri_ji | 354 | PASS | 16.91 | 0.1281 | 237.2 | 0.3439 | PASS |
| rulehub.tutorials.nativetutorials.fceriviz.fceri_viz | 257 | PASS | 12.21 | 0.07012 | 237.4 | 0.2769 | PASS |
| rulehub.tutorials.nativetutorials.gk.gk | 2 | PASS | 0.3005 | 0.001437 | 27.12 | 0.003193 | PASS |
| rulehub.tutorials.nativetutorials.lisman.lisman | 4 | PASS | 0.3128 | 0.001586 | 27.77 | 0.003425 | PASS |
| rulehub.tutorials.nativetutorials.lismanbifurcate.lisman_bifurcate | 4 | PASS | 0.3106 | 0.001467 | 26.88 | 0.001729 | PASS |
| rulehub.tutorials.nativetutorials.lr.lr | 3 | PASS | 0.1926 | 0.001035 | 27.3 | 0.004474 | PASS |
| rulehub.tutorials.nativetutorials.lrcomp.lr_comp | 3 | PASS | 0.2817 | 0.0009063 | 27.38 | 0.003923 | PASS |
| rulehub.tutorials.nativetutorials.lrr.lrr | 4 | PASS | 0.2494 | 0.001593 | 25.33 | 0.005215 | PASS |
| rulehub.tutorials.nativetutorials.lrrcomp.lrr_comp | 4 | PASS | 0.2959 | 0.001544 | 25.74 | 0.005462 | PASS |
| rulehub.tutorials.nativetutorials.lv.lv | 2 | PASS | 0.255 | 0.004093 | 25.01 | 0.01122 | PASS |
| rulehub.tutorials.nativetutorials.lvcomp.lv_comp | 2 | PASS | 0.2351 | 0.004083 | 25.39 | 0.009824 | PASS |
| rulehub.tutorials.nativetutorials.organelletransport.organelle_transport | 11 | PASS | 0.3329 | 0.002803 | 27.28 | 0.01099 | PASS |
| rulehub.tutorials.nativetutorials.organelletransportstruct.organelle_transport_struct | 11 | PASS | 0.3266 | 0.001055 | 26.04 | 0.004126 | PASS |
| rulehub.tutorials.nativetutorials.sir.sir | 3 | PASS | 0.2625 | 0.001676 | 27.07 | 0.003535 | PASS |
| rulehub.tutorials.nativetutorials.toggle.toggle | 2 | PASS | 0.3223 | 0.001094 | 27.81 | 0.001237 | PASS |
| rulehub.tutorials.nativetutorials.visualize.visualize | 15 | PASS | 0.3812 | 0.001507 | 23.81 | 0.002052 | PASS |
| rulehub.tutorials.nfkb.nfkb | 22 | PASS | 0.473 | 0.007029 | 33.11 | 0.01044 | PASS |
| rulehub.tutorials.nfkbillustratingprotocols.nfkb_illustrating_protocols | 22 | PASS | 0.4836 | 0.006934 | 34.12 | 0.01042 | PASS |
| rulehub.tutorials.simplesystem.simple_system | 4 | PASS | 0.2045 | 0.00078 | 23.55 | 0.001063 | PASS |
| rulehub.tutorials.testangsynthesissimple.test_ang_synthesis_simple | 5 | PASS | 0.2857 | 0.0005894 | 31.34 | 0.001233 | PASS |
| rulehub.tutorials.testmratio.test_mratio | 3 | BAD_TEST |  |  |  |  | withheld: correctness BAD_TEST |
| rulehub.tutorials.testsat.test_sat | 3 | PASS | 0.3023 | 0.001523 | 30.11 | 0.001828 | PASS |
| rulehub.tutorials.testsynthesiscbnglsimple.test_synthesis_cbngl_simple | 6 | PASS | 0.2725 | 0.000251 | 29.83 | 0.0005165 | PASS |
| rulehub.tutorials.testsynthesiscomplexsourcecbngl.test_synthesis_complex_source_cbngl | 8 | PASS | 0.2794 | 0.000646 | 30.77 | 0.001382 | PASS |
| rulehub.tutorials.univsynth.univ_synth | 9 | PASS | 0.2937 | 0.0007955 | 29.91 | 0.0009824 | PASS |
| rulemonkey.tests.cpp.negative_rate_clamp_model | 2 | PASS | 0.2541 | 0.0005693 | 25.15 | 0.001088 | PASS |
| rulemonkey.tests.models.nfsim_basicmodels.v29 | 1 | PASS | 0.2344 | 0.0004034 | 23.62 | 0.0006785 | PASS |
| rulemonkey.tests.models.nfsim_basicmodels.v30 | 2 | PASS | 0.2315 | 0.0012 | 31.12 | 0.001986 | PASS |
| rulemonkey.tests.models.nfsim_basicmodels.v32 | 3 | PASS | 0.2776 | 0.000991 | 29.6 | 0.001627 | PASS |

Structure not shown on 18 of 585 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

