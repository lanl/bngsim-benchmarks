## rm-nfsim: RuleMonkey vs NFsim: BNGsim's two network-free engines (nf_exact vs nf_reject), standalone NFsim the tiebreaker and timed beside them

227 of 227 models have a correctness result: PASS 211, TIMEOUT 15, UNSUPPORTED 1.
Timed where both agreed: 211 models.
- nf_reject/nf_exact warm solve, geometric mean 1.6 (95% CI 1.45-1.76; 211 models)
- nf_reject/nf_exact own solve per trajectory (start-up left out), geometric mean 0.96 (95% CI 0.862-1.07; 211 models)
- nf_reject/nf_exact pre-simulation, geometric mean 0.987 (95% CI 0.986-0.988; 211 models)
- nfsim/nf_exact own solve per trajectory (start-up left out), geometric mean 1.7 (95% CI 1.52-1.9; 211 models)
- nfsim/nf_exact per trajectory, nfsim a fresh process each (start-up included), geometric mean 23.4 (95% CI 17.1-31.9; 211 models)
- nfsim/nf_reject own solve per trajectory (start-up left out), geometric mean 1.77 (95% CI 1.6-1.96; 211 models)
- nfsim/nf_reject per trajectory, nfsim a fresh process each (start-up included), geometric mean 14.6 (95% CI 11-19.4; 211 models)

| model | species | finding | nf_exact pre-sim s | nf_exact solve s per trajectory | nf_reject pre-sim s | nf_reject solve s per trajectory | nfsim pre-sim s | nfsim solve s per trajectory | timing |
|---|---:|---|---:|---:|---:|---:|---:|---:|---|
| bngl_library.dn2015b_michaelis_menten |  | PASS | 0.4957 | 0.004504 | 0.4884 | 0.006667 |  | 0.5113 | PASS |
| bngl_library.gardner2000 |  | PASS | 0.4784 | 0.006245 | 0.4716 | 0.004947 |  | 0.5317 | PASS |
| bngl_library.hbf1998_semiconductor_exciton |  | PASS | 0.51 | 0.02604 | 0.5013 | 0.04742 |  | 0.3392 | PASS |
| bngl_library.i1988_metabolic_pathway |  | PASS | 0.521 | 0.1319 | 0.5144 | 0.04556 |  | 0.3546 | PASS |
| bngl_library.krishna2006 |  | PASS | 0.5266 | 0.4744 | 0.5164 | 0.207 |  | 0.5544 | PASS |
| bngl_library.m01_exp_decay |  | PASS | 0.4714 | 0.0005099 | 0.4641 | 0.001103 |  | 0.5366 | PASS |
| bngl_library.m02_logistic |  | PASS | 0.4765 | 0.001176 | 0.4693 | 0.00217 |  | 0.5809 | PASS |
| bngl_library.m03_lotka_volterra |  | PASS | 0.5581 | 0.002037 | 0.5505 | 0.004259 |  | 0.6413 | PASS |
| bngl_library.m04_mass_action_branch |  | PASS | 0.5141 | 0.0006207 | 0.5072 | 0.002044 |  | 0.5411 | PASS |
| bngl_library.m06_feedback |  | PASS | 0.4405 | 0.005594 | 0.4343 | 0.004758 |  | 0.5641 | PASS |
| bngl_library.m08_bertalanffy |  | PASS | 0.5069 | 0.3824 | 0.4973 | 0.2068 |  | 0.4773 | PASS |
| bngl_library.m09_a_plus_b_to_c |  | PASS | 0.5073 | 0.001261 | 0.5001 | 0.003289 |  | 0.5714 | PASS |
| bngl_library.m11_monod_chemostat |  | PASS | 0.5652 | 0.1449 | 0.5543 | 0.05419 |  | 0.3513 | PASS |
| bngl_library.m12_toy_mass_action |  | PASS | 0.5079 | 0.001112 | 0.5013 | 0.003121 |  | 0.5292 | PASS |
| bngl_library.m14_michaelis_menten_prod_deg |  | PASS | 0.5038 | 0.00458 | 0.497 | 0.003865 |  | 0.5219 | PASS |
| bngl_library.m15_tryptophan_operon |  | PASS | 0.5239 | 0.003109 | 0.5176 | 0.006152 |  | 0.5455 | PASS |
| bngl_library.m18_goodwin |  | PASS | 0.5205 | 0.002285 | 0.5143 | 0.003913 |  | 0.5863 | PASS |
| bngl_library.m19_rm_predator_prey |  | PASS | 0.4928 | 0.001082 | 0.4865 | 0.003868 |  | 0.6075 | PASS |
| bngl_library.m20_briggs_haldane |  | PASS | 0.4899 | 0.003058 | 0.4838 | 0.004214 |  | 0.5598 | PASS |
| bngl_library.m22_brusselator |  | PASS | 0.5223 | 0.001659 | 0.5155 | 0.003308 |  | 0.5778 | PASS |
| bngl_library.m23_mwc |  | PASS | 1.218 | 5.161 | 1.198 | 1.724 |  | 2.104 | PASS |
| bngl_library.mangan2003_coherentffl_and |  | PASS | 0.4941 | 0.001391 | 0.4876 | 0.004391 |  | 0.5846 | PASS |
| bngl_library.ms2007_mm_to_gma |  | PASS | 0.5077 | 0.04551 | 0.4992 | 0.02217 |  | 0.5534 | PASS |
| bngl_library.ozbudak2004_lacoperon_simplified |  | PASS | 0.5112 | 0.001502 | 0.5038 | 0.004035 |  | 0.6054 | PASS |
| bngl_library.p2011_linear_pathway_mm |  | PASS | 0.4917 | 0.001217 | 0.4855 | 0.00299 |  | 0.5375 | PASS |
| bngl_library.rosenfeld2002_negativeautoregulation_2d |  | PASS | 0.5363 | 0.002119 | 0.5292 | 0.003229 |  | 0.5684 | PASS |
| bngl_library.s1987_a1_exponential |  | PASS | 0.4907 | 0.0005632 | 0.4829 | 0.001224 |  | 0.5493 | PASS |
| bngl_library.s1987_a4_logistic |  | PASS | 0.5012 | 0.002093 | 0.4944 | 0.002994 |  | 0.5269 | PASS |
| bngl_library.s1987_b1_lotka_volterra |  | PASS | 0.5191 | 0.09495 | 0.5102 | 0.0911 |  | 0.3869 | PASS |
| bngl_library.s1987_b2_linear_chain |  | PASS | 0.4781 | 0.009212 | 0.4719 | 0.006406 |  | 0.573 | PASS |
| bngl_library.s1987_b3_nonlinear_chain |  | PASS | 0.5176 | 0.001534 | 0.5116 | 0.003093 |  | 0.5113 | PASS |
| bngl_library.s1987_c1_decay_chain |  | PASS | 0.5224 | 0.00318 | 0.5172 | 0.004683 |  | 0.5227 | PASS |
| bngl_library.s1987_c2_decay_chain2 |  | PASS | 0.5408 | 0.00163 | 0.5378 | 0.004337 |  | 0.5446 | PASS |
| bngl_library.s1987_c3_parabolic_pde |  | PASS | 0.548 | 0.003315 | 0.5464 | 0.006436 |  | 0.5648 | PASS |
| bngl_library.s1988_monod_chemostat |  | PASS | 0.549 | 0.002114 | 0.5418 | 0.00413 |  | 0.6287 | PASS |
| bngl_library.selkov1968_glycolyticoscillator |  | PASS | 0.5058 | 0.001361 | 0.4987 | 0.003215 |  | 0.6413 | PASS |
| bngl_library.v1988b_gma_to_ssystem |  | PASS | 0.4777 | 0.001137 | 0.4714 | 0.003092 |  | 0.5861 | PASS |
| bngl_models.my_models.nf.ba_mma_v1 |  | PASS | 1.233 | 1.426 | 1.218 | 2.513 |  | 3.266 | PASS |
| bngl_models.my_models.nf.blbr_immobilization_simple |  | TIMEOUT (nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.nf.bsa_v10 |  | TIMEOUT (nf_exact, nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_exact))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.nf.bsa_v9 |  | PASS | 1.365 | 0.1042 | 1.35 | 0.9613 |  | 1.23 | PASS |
| bngl_models.my_models.nf.demo |  | PASS | 0.8555 | 0.03958 | 0.8484 | 0.05279 |  | 0.5588 | PASS |
| bngl_models.my_models.nf.egfr_oligo_v2 |  | PASS | 1.086 | 1.258 | 1.074 | 1.308 |  | 1.539 | PASS |
| bngl_models.my_models.nf.fcr |  | TIMEOUT (nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.nf.gene_expr_func_2 |  | PASS | 0.5271 | 8.472 | 0.5152 | 4.092 |  | 5.55 | PASS |
| bngl_models.my_models.nf.il7_carmen |  | PASS | 0.6286 | 3.289 | 0.6108 | 8.73 |  | 10.02 | PASS |
| bngl_models.my_models.nf.immob_equiv_lig_sites |  | PASS | 1.268 | 2.324 | 1.261 | 3.957 |  | 3.838 | PASS |
| bngl_models.my_models.nf.local_func_bug |  | TIMEOUT (nf_exact, nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_exact))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.nf.mm_approx |  | PASS | 1.091 | 0.004465 | 1.073 | 0.006754 |  | 0.646 | PASS |
| bngl_models.my_models.nf.nlbr_v2 |  | TIMEOUT (nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.nf.oscillator |  | PASS | 0.5104 | 1.118 | 0.4979 | 0.5103 |  | 0.8005 | PASS |
| bngl_models.my_models.nf.probsp |  | PASS | 0.9853 | 1.713 | 0.9719 | 2.829 |  | 3.147 | PASS |
| bngl_models.my_models.nf.rab_01 |  | PASS | 1.022 | 0.008051 | 1.016 | 0.01087 |  | 0.5609 | PASS |
| bngl_models.my_models.nf.rag_ragulator_assembly |  | PASS | 0.5532 | 0.4066 | 0.5275 | 0.2587 |  | 0.5823 | PASS |
| bngl_models.my_models.nf.rings |  | PASS | 0.8644 | 0.4767 | 0.8565 | 1.023 |  | 1.363 | PASS |
| bngl_models.my_models.nf.rings_v2_bnf_min |  | PASS | 1.212 | 0.8689 | 1.193 | 5.013 |  | 4.926 | PASS |
| bngl_models.my_models.nf.simple_model_1 |  | PASS | 1.346 | 0.009463 | 1.339 | 0.01755 |  | 0.5906 | PASS |
| bngl_models.my_models.nf.test_8 |  | PASS | 0.5234 | 0.003996 | 0.5169 | 0.004795 |  | 0.6521 | PASS |
| bngl_models.my_models.nf.test_tfun_2 |  | PASS | 0.4944 | 0.1606 | 0.4771 | 0.2999 |  | 0.5973 | PASS |
| bngl_models.my_models.nf.testtlbr_v2 |  | PASS | 1.127 | 0.1528 | 1.109 | 1.781 |  | 1.92 | PASS |
| bngl_models.my_models.nf.tlbr_8 |  | PASS | 0.5364 | 0.05886 | 0.5275 | 0.3332 |  | 0.585 | PASS |
| bngl_models.my_models.nf.xlink_v4_1 |  | TIMEOUT (nf_exact: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_exact))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.nf.zeroorderrxn |  | PASS | 0.4772 | 0.0255 | 0.4697 | 0.012 |  | 0.5768 | PASS |
| bngl_models.my_models.ode.ad_3_state_free_expanding_nfs |  | TIMEOUT (nf_exact, nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_exact))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.ode.ampk_mtorc1_ulk1_v2 |  | TIMEOUT (nf_exact, nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_exact))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.ode.azd8055 |  | PASS | 0.4796 | 0.0445 | 0.4695 | 0.03701 |  | 0.3345 | PASS |
| bngl_models.my_models.ode.blbr_with_immobilization_2ndtest |  | PASS | 0.5055 | 5.374 | 0.494 | 1.822 |  | 2.139 | PASS |
| bngl_models.my_models.ode.bsa_v4 |  | PASS | 1.065 | 0.1711 | 1.051 | 1.475 |  | 1.591 | PASS |
| bngl_models.my_models.ode.bsa_v6 |  | PASS | 1.408 | 0.466 | 1.398 | 3.925 |  | 4.206 | PASS |
| bngl_models.my_models.ode.cd3_cd28_bispecificab_v1 |  | PASS | 1.142 | 4.628 | 1.129 | 3.375 |  | 3.562 | PASS |
| bngl_models.my_models.ode.debug |  | PASS | 0.4582 | 2.775 | 0.4477 | 1.829 |  | 2.113 | PASS |
| bngl_models.my_models.ode.debug_v3 |  | PASS | 0.4617 | 0.734 | 0.4513 | 0.6251 |  | 0.9781 | PASS |
| bngl_models.my_models.ode.error |  | PASS | 0.9488 | 0.07759 | 0.938 | 0.0838 |  | 0.3665 | PASS |
| bngl_models.my_models.ode.gw80_2 |  | PASS | 1.042 | 5.493 | 1.028 | 9.605 |  | 9.66 | PASS |
| bngl_models.my_models.ode.lengthdist |  | PASS | 0.5987 | 3.457 | 0.5916 | 0.4442 |  | 0.7787 | PASS |
| bngl_models.my_models.ode.mtorc1_assembly_v3b |  | TIMEOUT (nf_exact, nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_exact))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.ode.ode_vs_nf_discrepancy |  | PASS | 0.5247 | 0.003218 | 0.5186 | 0.007287 |  | 0.6753 | PASS |
| bngl_models.my_models.ode.overlap_rules2 |  | PASS | 0.5044 | 0.004802 | 0.5001 | 0.00787 |  | 0.6442 | PASS |
| bngl_models.my_models.ode.overlapping_rules |  | PASS | 1.067 | 0.4086 | 1.06 | 0.5372 |  | 0.8077 | PASS |
| bngl_models.my_models.ode.population_scaling |  | TIMEOUT (nf_exact, nf_reject: crashed: unreadable result (JSONDecodeError: Expecting value: line 1 column 1 (char 0); stopped in: ensemble of 100 (nf_) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.ode.rab_v15.mlrules |  | PASS | 1.199 | 0.8359 | 1.185 | 0.736 |  | 1.018 | PASS |
| bngl_models.my_models.ode.scaffold |  | PASS | 0.4972 | 0.01478 | 0.4915 | 0.04902 |  | 0.5614 | PASS |
| bngl_models.my_models.ode.scaling_example |  | TIMEOUT (nf_exact, nf_reject: MemoryError: std::bad_alloc) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.ode.sir_3 |  | PASS | 0.5797 | 0.007952 | 0.5723 | 0.01207 |  | 0.5883 | PASS |
| bngl_models.my_models.ode.testrings_wsh |  | PASS | 0.5997 | 0.2705 | 0.582 | 0.282 |  | 0.5632 | PASS |
| bngl_models.my_models.ode.them_and_nm |  | PASS | 1.458 | 1.105 | 1.441 | 6.167 |  | 6.492 | PASS |
| bngl_models.my_models.ode.voodoo |  | TIMEOUT (nf_exact: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_exact))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| curated.creamer_2012 |  | PASS | 4.414 | 0.3045 | 4.661 | 0.4773 |  | 2.072 | PASS |
| rulehub.bench_rulehub.example3_fit__patched |  | PASS | 1.058 | 0.2671 | 1.048 | 3.319 |  | 3.261 | PASS |
| rulehub.bench_rulehub.tcr_gen20ind9 |  | PASS | 1.7 | 4.426 | 1.683 | 7.829 |  | 7.411 | PASS |
| rulehub.bench_rulehub.tcr_iter28p4h2 |  | PASS | 1.814 | 4.1 | 1.798 | 7.841 |  | 7.999 | PASS |
| rulehub.bench_rulehub.tcr_iter9p44 |  | PASS | 1.707 | 3.62 | 1.688 | 6.862 |  | 6.87 | PASS |
| rulehub.published.goldstein1980.blbr_heterogeneity_goldstein1980 |  | PASS | 0.684 | 0.1765 | 0.6695 | 0.2157 |  | 0.5469 | PASS |
| rulehub.published.macken1982.tlbr_solution_macken1982 |  | PASS | 0.5818 | 0.0591 | 0.5711 | 0.1144 |  | 0.4062 | PASS |
| rulehub.published.mitra2019.14-receptor-nf.fit_pso.receptor_nf_iter91p28 |  | PASS | 0.5492 | 0.01938 | 0.5378 | 0.02641 |  | 0.585 | PASS |
| rulehub.published.mitra2019.26-tcr-sens.fit_ss.fit_edited |  | PASS | 0.6401 | 0.01155 | 0.6529 | 0.033 |  | 0.6049 | PASS |
| rulehub.published.mitra2019.30-jobs.fit_ade.jobs_tofit_gen48ind13 |  | PASS | 0.4654 | 7.67 | 0.4557 | 6.369 |  | 6.525 | PASS |
| rulehub.published.mitra2019.30-jobs.fit_de.jobs_tofit_gen34ind26 |  | PASS | 0.6977 | 8.026 | 0.6808 | 6.911 |  | 6.646 | PASS |
| rulehub.published.mitra2019.30-jobs.fit_pso.jobs_tofit_iter44p17 |  | PASS | 0.4908 | 7.214 | 0.4842 | 5.943 |  | 6.445 | PASS |
| rulehub.published.mitra2019.30-jobs.jobs_ground |  | PASS | 0.5625 | 14.96 | 0.5553 | 12.49 |  | 12.9 | PASS |
| rulehub.published.modelzap.model_zap |  | PASS | 2.517 | 3.62 | 2.553 | 9.557 |  | 9.616 | PASS |
| rulehub.published.posner1995.blbr_rings_posner1995 |  | PASS | 0.5439 | 3.939 | 0.5307 | 8.187 |  | 7.532 | PASS |
| rulehub.published.posner2004.blbr_cooperativity_posner2004 |  | PASS | 1.173 | 0.6138 | 1.165 | 0.9602 |  | 1.177 | PASS |
| rulehub.published.thomas2016.example6_ground_truth |  | PASS | 0.4471 | 0.06783 | 0.4416 | 0.1354 |  | 0.4074 | PASS |
| rulehub.published.yang2008.tlbr_yang2008 |  | PASS | 0.4939 | 0.09008 | 0.4857 | 0.2086 |  | 0.4933 | PASS |
| rulehub.tutorials.nativetutorials.blbr.blbr |  | PASS | 0.4875 | 0.3643 | 0.4777 | 1.612 |  | 1.496 | PASS |
| rulemonkey.testing.issue_05_timing_horizon.models.hbf1998_brusselator |  | PASS | 0.5415 | 0.0569 | 0.5315 | 0.03754 |  | 0.3333 | PASS |
| rulemonkey.testing.issue_05_timing_horizon.models.lipniacki2006 |  | PASS | 0.4875 | 0.07073 | 0.4813 | 0.02233 |  | 0.3199 | PASS |
| rulemonkey.testing.issue_05_timing_horizon.models.samoilov2005_futilecycle |  | PASS | 0.4883 | 0.006574 | 0.4823 | 0.01069 |  | 0.5313 | PASS |
| rulemonkey.tests.models.corpus.a_plus_a |  | PASS | 0.5168 | 0.01625 | 0.5102 | 0.01198 |  | 0.5121 | PASS |
| rulemonkey.tests.models.corpus.a_plus_a_mixed_1 |  | PASS | 0.4837 | 0.06959 | 0.4763 | 0.04852 |  | 0.3243 | PASS |
| rulemonkey.tests.models.corpus.a_plus_a_mixed_2 |  | PASS | 0.4785 | 0.00105 | 0.4752 | 0.003562 |  | 0.5043 | PASS |
| rulemonkey.tests.models.corpus.a_plus_b_rings |  | PASS | 0.4564 | 0.08261 | 0.4501 | 0.07706 |  | 0.5738 | PASS |
| rulemonkey.tests.models.corpus.anx_noactivity |  | PASS | 0.5594 | 0.06689 | 0.5496 | 0.1671 |  | 0.4496 | PASS |
| rulemonkey.tests.models.corpus.basictlbr |  | PASS | 0.9993 | 0.004242 | 0.9913 | 0.0146 |  | 0.5346 | PASS |
| rulemonkey.tests.models.corpus.bench_blbr_cooperativity_posner2004 |  | PASS | 1.118 | 0.6169 | 1.108 | 0.9621 |  | 1.184 | PASS |
| rulemonkey.tests.models.corpus.bench_blbr_cooperativity_posner2004_rings |  | PASS | 1.033 | 0.5628 | 1.026 | 0.8428 |  | 1.069 | PASS |
| rulemonkey.tests.models.corpus.bench_blbr_dembo1978_monovalent_inhibitor |  | PASS | 0.44 | 2.37 | 0.431 | 2.934 |  | 3.26 | PASS |
| rulemonkey.tests.models.corpus.bench_blbr_heterogeneity_goldstein1980 |  | PASS | 0.6509 | 0.1747 | 0.6406 | 0.2134 |  | 0.5263 | PASS |
| rulemonkey.tests.models.corpus.bench_blbr_rings_posner1995 |  | PASS | 0.5925 | 3.955 | 0.5773 | 8.163 |  | 7.442 | PASS |
| rulemonkey.tests.models.corpus.blbr |  | PASS | 0.4865 | 0.277 | 0.4768 | 1.608 |  | 1.434 | PASS |
| rulemonkey.tests.models.corpus.e1 |  | PASS | 0.5006 | 4.392 | 0.4901 | 2.739 |  | 3.297 | PASS |
| rulemonkey.tests.models.corpus.e2 |  | PASS | 0.5067 | 4.962 | 0.4964 | 4.47 |  | 4.685 | PASS |
| rulemonkey.tests.models.corpus.e3 |  | PASS | 0.6076 | 5.634 | 0.5922 | 5.782 |  | 5.956 | PASS |
| rulemonkey.tests.models.corpus.e4 |  | PASS | 0.5724 | 6.501 | 0.557 | 7.617 |  | 7.256 | PASS |
| rulemonkey.tests.models.corpus.e5 |  | PASS | 0.4692 | 7.236 | 0.4619 | 9.163 |  | 8.498 | PASS |
| rulemonkey.tests.models.corpus.e6 |  | PASS | 0.5681 | 7.939 | 0.5528 | 10.06 |  | 10.36 | PASS |
| rulemonkey.tests.models.corpus.e7 |  | PASS | 0.5996 | 8.132 | 0.584 | 11.65 |  | 11.73 | PASS |
| rulemonkey.tests.models.corpus.e8 |  | PASS | 0.6228 | 8.783 | 0.621 | 13.3 |  | 12.93 | PASS |
| rulemonkey.tests.models.corpus.e9 |  | PASS | 0.6313 | 9.297 | 0.6241 | 15.11 |  | 14.54 | PASS |
| rulemonkey.tests.models.corpus.egfr_net |  | PASS | 0.6331 | 2.326 | 0.6193 | 2.91 |  | 2.844 | PASS |
| rulemonkey.tests.models.corpus.egfr_nf_iter5p12h10 |  | PASS | 1.163 | 2.109 | 1.147 | 6.583 |  | 5.746 | PASS |
| rulemonkey.tests.models.corpus.example2_fit |  | PASS | 1.192 | 2.295 | 1.18 | 8.629 |  | 7.217 | PASS |
| rulemonkey.tests.models.corpus.example3_fit |  | PASS | 1.165 | 0.2816 | 1.156 | 3.254 |  | 3.194 | PASS |
| rulemonkey.tests.models.corpus.fceri_ji |  | PASS | 0.6318 | 5.561 | 0.6118 | 8.861 |  | 8.728 | PASS |
| rulemonkey.tests.models.corpus.gene_expr_func |  | PASS | 0.4942 | 0.0008737 | 0.4875 | 0.003249 |  | 0.507 | PASS |
| rulemonkey.tests.models.corpus.isingspin_localfcn |  | PASS | 0.5379 | 0.05749 | 0.5304 | 0.3303 |  | 0.5235 | PASS |
| rulemonkey.tests.models.corpus.mlnr |  | TIMEOUT (nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 50 (nf_reject))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| rulemonkey.tests.models.corpus.nfsim_aggregation_gelation |  | PASS | 0.4699 | 1.613 | 0.4607 | 1.428 |  | 1.595 | PASS |
| rulemonkey.tests.models.corpus.nfsim_coarse_graining |  | PASS | 0.488 | 0.00837 | 0.4839 | 0.01211 |  | 0.5303 | PASS |
| rulemonkey.tests.models.corpus.nfsim_dynamic_compartments |  | PASS | 0.4793 | 0.01643 | 0.4737 | 0.01105 |  | 0.5216 | PASS |
| rulemonkey.tests.models.corpus.nfsim_hybrid_particle_field |  | PASS | 0.5245 | 0.0005137 | 0.5194 | 0.002892 |  | 0.5145 | PASS |
| rulemonkey.tests.models.corpus.nfsim_ring_closure_polymer |  | PASS | 0.5189 | 0.00304 | 0.5142 | 0.005754 |  | 0.6092 | PASS |
| rulemonkey.tests.models.corpus.oscsystem |  | PASS | 0.5181 | 2.118 | 0.5063 | 0.6005 |  | 0.9171 | PASS |
| rulemonkey.tests.models.corpus.poly |  | PASS | 0.45 | 0.01837 | 0.4439 | 0.1969 |  | 0.4544 | PASS |
| rulemonkey.tests.models.corpus.pushpull |  | PASS | 0.525 | 6.343 | 0.5137 | 4.517 |  | 5.149 | PASS |
| rulemonkey.tests.models.corpus.receptor_nf_iter36p0h3 |  | PASS | 0.5479 | 0.01861 | 0.5372 | 0.02723 |  | 0.5709 | PASS |
| rulemonkey.tests.models.corpus.rm_tlbr |  | TIMEOUT (nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 50 (nf_reject))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| rulemonkey.tests.models.corpus.simple_nfsim |  | PASS | 0.5192 | 1.256 | 0.5084 | 1 |  | 1.299 | PASS |
| rulemonkey.tests.models.corpus.st |  | PASS | 0.4927 | 0.008973 | 0.4864 | 0.006942 |  | 0.5283 | PASS |
| rulemonkey.tests.models.corpus.st_multi_1 |  | PASS | 0.4831 | 0.05544 | 0.4754 | 0.04608 |  | 0.5692 | PASS |
| rulemonkey.tests.models.corpus.st_multi_2 |  | PASS | 0.5202 | 0.167 | 0.5091 | 0.1038 |  | 0.3929 | PASS |
| rulemonkey.tests.models.corpus.stiff |  | PASS | 0.483 | 0.5475 | 0.4737 | 0.544 |  | 0.8602 | PASS |
| rulemonkey.tests.models.corpus.t3 |  | TIMEOUT (nf_exact: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 50 (nf_exact))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| rulemonkey.tests.models.corpus.tcr |  | PASS | 1.627 | 6.028 | 1.617 | 9.617 |  | 11.14 | PASS |
| rulemonkey.tests.models.corpus.tcr_gen20ind9 |  | PASS | 1.762 | 0.5011 | 1.744 | 0.7968 |  | 1.273 | PASS |
| rulemonkey.tests.models.corpus.tcr_gen27ind33 |  | PASS | 1.822 | 0.5454 | 1.804 | 0.8678 |  | 1.321 | PASS |
| rulemonkey.tests.models.corpus.toy_jim |  | PASS | 0.6061 | 0.1724 | 0.5972 | 0.1082 |  | 0.4043 | PASS |
| rulemonkey.tests.models.corpus.tutorial_example |  | PASS | 0.5394 | 0.02258 | 0.5314 | 0.03192 |  | 0.5783 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_addbond_connected |  | PASS | 0.4796 | 0.006791 | 0.4741 | 0.007374 |  | 0.5804 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_localfcn_multisite |  | PASS | 0.5194 | 0.007848 | 0.5157 | 0.01044 |  | 0.5971 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_multimol_unimol |  | PASS | 0.4212 | 0.005927 | 0.4176 | 0.00804 |  | 0.6052 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_shorthand_embed |  | PASS | 0.4902 | 0.004698 | 0.485 | 0.009104 |  | 0.5465 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_strict_product_plus |  | PASS | 0.5281 | 0.03354 | 0.5204 | 0.02342 |  | 0.5465 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_symmetric_rings |  | PASS | 0.4902 | 0.007055 | 0.4847 | 0.01411 |  | 0.5362 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_synth_degrade_equilibrium |  | PASS | 0.4851 | 0.009773 | 0.4795 | 0.008448 |  | 0.5844 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_branched_polymer |  | PASS | 0.5113 | 0.003677 | 0.5055 | 0.02182 |  | 0.5504 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_compound_op_swap |  | PASS | 0.4831 | 0.001051 | 0.4778 | 0.003934 |  | 0.5868 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_double_state_change |  | PASS | 0.4827 | 0.001022 | 0.4776 | 0.002781 |  | 0.6377 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_dynamic_rate_zero_obs |  | PASS | 0.5213 | 0.001292 | 0.5151 | 0.003008 |  | 0.6552 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_fixed_competition |  | PASS | 0.499 | 0.001021 | 0.4936 | 0.00377 |  | 0.6332 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_homotrimer_binding |  | PASS | 0.4804 | 0.002261 | 0.4753 | 0.005248 |  | 0.5554 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_multi_pattern_obs |  | PASS | 0.4262 | 0.002791 | 0.4232 | 0.00571 |  | 0.5601 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_oscillator |  | PASS | 0.4915 | 0.006026 | 0.4861 | 0.007148 |  | 0.5866 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_pattern_local_fcn |  | PASS | 0.4731 | 0.003894 | 0.4677 | 0.007883 |  | 0.6211 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_ring_break_constraint |  | PASS | 0.4844 | 0.0007857 | 0.479 | 0.002509 |  | 0.6522 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_seeded_ring |  | PASS | 0.5086 | 0.001022 | 0.5032 | 0.003429 |  | 0.6604 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_self_dimerize |  | PASS | 0.4965 | 0.001645 | 0.4916 | 0.003724 |  | 0.6611 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_state_increment_chain |  | PASS | 0.4858 | 0.002593 | 0.4816 | 0.00568 |  | 0.6745 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_synth_bind_existing |  | PASS | 0.4313 | 0.001294 | 0.4257 | 0.002892 |  | 0.6549 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_synth_bonded_complex |  | PASS | 0.4349 | 0.001856 | 0.4303 | 0.003689 |  | 0.6261 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_three_mol_pattern |  | PASS | 0.4955 | 0.003304 | 0.4926 | 0.006471 |  | 0.6734 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_zero_rate_rule |  | PASS | 0.5197 | 0.000828 | 0.5137 | 0.002625 |  | 0.647 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_blbr |  | PASS | 0.4304 | 0.01072 | 0.4259 | 0.01768 |  | 0.5452 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_bond_wildcards |  | PASS | 0.4289 | 0.004669 | 0.4242 | 0.005674 |  | 0.6561 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_catalytic_unbinding |  | PASS | 0.4881 | 0.002677 | 0.4844 | 0.005379 |  | 0.6014 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_clamped_species |  | PASS | 0.4245 | 0.0008667 | 0.4188 | 0.002389 |  | 0.6499 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_clamped_species_strict |  | PASS | 0.4791 | 0.003025 | 0.4725 | 0.005508 |  | 0.6537 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_competitive_binding |  | PASS | 0.4806 | 0.003769 | 0.4755 | 0.006097 |  | 0.669 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_complex_seed |  | PASS | 0.478 | 0.005784 | 0.4727 | 0.006534 |  | 0.647 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_conditional_rate |  | PASS | 0.4816 | 0.00228 | 0.4751 | 0.002942 |  | 0.6577 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_continue |  | PASS | 0.4782 | 0.0203 | 0.4726 | 0.01147 |  | 0.5461 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_cooperative_binding |  | PASS | 0.4488 | 0.03019 | 0.4452 | 0.02824 |  | 0.5507 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_delete_molecules |  | PASS | 0.484 | 0.001342 | 0.4784 | 0.003491 |  | 0.6385 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_energy_patterns |  | PASS | 0.5126 | 0.003453 | 0.5074 | 0.0105 |  | 0.5303 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_functional_rate |  | PASS | 0.4797 | 0.001646 | 0.4732 | 0.002868 |  | 0.6341 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_local_functions |  | PASS | 0.4863 | 0.002076 | 0.4814 | 0.006359 |  | 0.6619 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_match_once |  | PASS | 0.5231 | 0.00177 | 0.5165 | 0.004748 |  | 0.6515 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_mm_ratelaw |  | PASS | 0.4732 | 0.001161 | 0.4667 | 0.002707 |  | 0.6475 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multi_op_rule |  | PASS | 0.4793 | 0.002175 | 0.4743 | 0.005012 |  | 0.5876 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multi_product |  | PASS | 0.5236 | 0.00275 | 0.5182 | 0.004648 |  | 0.5896 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multi_site_binding |  | PASS | 0.5171 | 0.007687 | 0.5115 | 0.01009 |  | 0.5409 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multimol_pattern_sym_nonreacting |  | PASS | 0.524 | 0.009375 | 0.5182 | 0.01196 |  | 0.5597 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multimol_sym_obs |  | PASS | 0.5358 | 0.1353 | 0.528 | 0.1083 |  | 0.3744 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multimol_unimol_unbind_sym |  | PASS | 0.5149 | 0.003741 | 0.5092 | 0.005312 |  | 0.6605 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multisite_phospho |  | PASS | 0.5917 | 0.07441 | 0.5866 | 0.1003 |  | 0.3978 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multistate |  | PASS | 0.5139 | 0.002165 | 0.5096 | 0.005195 |  | 0.6687 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_perturbation |  | PASS | 0.4869 | 0.01082 | 0.4811 | 0.008979 |  | 0.586 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_population_map |  | PASS | 0.4906 | 0.005175 | 0.4851 | 0.006597 |  | 0.6025 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_push_pull |  | PASS | 0.5431 | 0.04529 | 0.5351 | 0.03298 |  | 0.3183 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_receptor_dimerization |  | PASS | 0.515 | 0.04225 | 0.5067 | 0.0501 |  | 0.5803 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_receptor_heterogeneity |  | PASS | 0.4898 | 0.003666 | 0.4853 | 0.006182 |  | 0.5813 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_ring_closure |  | PASS | 0.4787 | 0.005284 | 0.4733 | 0.005796 |  | 0.6633 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_signaling_cascade |  | PASS | 0.4544 | 0.005456 | 0.4523 | 0.009695 |  | 0.5588 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_species_vs_molecules |  | PASS | 0.4299 | 0.003469 | 0.4248 | 0.004332 |  | 0.6609 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_state_wildcards |  | PASS | 0.5145 | 0.001492 | 0.5089 | 0.003524 |  | 0.6605 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_stiff_system |  | PASS | 0.4774 | 0.07961 | 0.4704 | 0.05716 |  | 0.3376 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_synthesis_degradation |  | PASS | 0.4992 | 0.001955 | 0.4923 | 0.002306 |  | 0.5654 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_tlbr |  | PASS | 0.4919 | 0.008672 | 0.4864 | 0.02317 |  | 0.5276 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_total_rate |  | UNSUPPORTED (nf_exact: ModelError: RuleMonkey cannot honor this BNG XML: RateLaw@totalrate: Rule 'RR1' (_R1) uses the TotalRate keyword, and it) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulemonkey.tests.models.feature_coverage.nf_branching_aggregate |  | PASS | 0.4953 | 0.01284 | 0.4897 | 0.03375 |  | 0.5413 | PASS |
| rulemonkey.tests.models.feature_coverage.nf_large_multivalent |  | PASS | 0.4725 | 0.01164 | 0.467 | 0.01529 |  | 0.5983 | PASS |
| rulemonkey.tests.models.feature_coverage.nf_linear_polymer |  | PASS | 0.4826 | 0.00546 | 0.4773 | 0.008143 |  | 0.5364 | PASS |
| rulemonkey.tests.models.feature_coverage.ss_branching_aggregate |  | PASS | 0.5534 | 0.07055 | 0.5449 | 0.3314 |  | 0.5772 | PASS |
| rulemonkey.tests.models.feature_coverage.ss_long_polymer |  | PASS | 0.4708 | 0.1282 | 0.4637 | 0.201 |  | 0.4607 | PASS |
| rulemonkey.tests.models.feature_coverage.ss_symmetric_homopoly |  | PASS | 0.487 | 0.06275 | 0.4799 | 0.1527 |  | 0.4169 | PASS |
| rulemonkey.tests.models.feature_coverage.ss_tlbr_rings |  | PASS | 0.4836 | 0.02932 | 0.4768 | 0.137 |  | 0.3973 | PASS |

## BNGsim's network-free method (from rm-nfsim)

### network_free_method

The default, nf_reject, against nf_exact: timed on 211 models; it is the fastest on 51 and the fastest or within 10% of it on 57 (27%).
- `nf_exact`: timed on 211; time over the default's, geometric mean 0.625 (95% CI 0.568-0.689).

Where the default is not within 10% of the fastest:

| model | species | fastest | its time over the default's |
|---|---:|---|---:|
| rulehub.bench_rulehub.example3_fit__patched |  | nf_exact | 0.0805 |
| bngl_models.my_models.nf.testtlbr_v2 |  | nf_exact | 0.0858 |
| rulemonkey.tests.models.corpus.example3_fit |  | nf_exact | 0.0865 |
| rulemonkey.tests.models.corpus.poly |  | nf_exact | 0.0933 |
| bngl_models.my_models.nf.bsa_v9 |  | nf_exact | 0.108 |
| bngl_models.my_models.ode.bsa_v4 |  | nf_exact | 0.116 |
| bngl_models.my_models.ode.bsa_v6 |  | nf_exact | 0.119 |
| rulemonkey.tests.models.feature_coverage.edg_branched_polymer |  | nf_exact | 0.169 |
| rulemonkey.tests.models.corpus.blbr |  | nf_exact | 0.172 |
| bngl_models.my_models.nf.rings_v2_bnf_min |  | nf_exact | 0.173 |
| rulemonkey.tests.models.corpus.isingspin_localfcn |  | nf_exact | 0.174 |
| bngl_models.my_models.nf.tlbr_8 |  | nf_exact | 0.177 |
| rulemonkey.tests.models.corpus.nfsim_hybrid_particle_field |  | nf_exact | 0.178 |
| bngl_models.my_models.ode.them_and_nm |  | nf_exact | 0.179 |
| rulemonkey.tests.models.feature_coverage.ss_branching_aggregate |  | nf_exact | 0.213 |
| rulemonkey.tests.models.feature_coverage.ss_tlbr_rings |  | nf_exact | 0.214 |
| rulehub.tutorials.nativetutorials.blbr.blbr |  | nf_exact | 0.226 |
| rulemonkey.tests.models.corpus.example2_fit |  | nf_exact | 0.266 |
| rulemonkey.tests.models.feature_coverage.edg_compound_op_swap |  | nf_exact | 0.267 |
| rulemonkey.tests.models.corpus.gene_expr_func |  | nf_exact | 0.269 |
| rulemonkey.tests.models.feature_coverage.edg_fixed_competition |  | nf_exact | 0.271 |
| bngl_library.m19_rm_predator_prey |  | nf_exact | 0.28 |
| rulemonkey.tests.models.corpus.basictlbr |  | nf_exact | 0.291 |
| rulemonkey.tests.models.corpus.a_plus_a_mixed_2 |  | nf_exact | 0.295 |
| rulemonkey.tests.models.feature_coverage.edg_seeded_ring |  | nf_exact | 0.298 |
| bngl_models.my_models.ode.scaffold |  | nf_exact | 0.302 |
| bngl_library.m04_mass_action_branch |  | nf_exact | 0.304 |
| rulemonkey.tests.models.feature_coverage.edg_ring_break_constraint |  | nf_exact | 0.313 |
| rulemonkey.tests.models.feature_coverage.edg_zero_rate_rule |  | nf_exact | 0.315 |
| bngl_library.mangan2003_coherentffl_and |  | nf_exact | 0.317 |
| rulemonkey.tests.models.corpus.egfr_nf_iter5p12h10 |  | nf_exact | 0.32 |
| rulemonkey.tests.models.feature_coverage.ft_local_functions |  | nf_exact | 0.326 |
| rulemonkey.tests.models.feature_coverage.ft_energy_patterns |  | nf_exact | 0.329 |
| rulehub.published.mitra2019.26-tcr-sens.fit_ss.fit_edited |  | nf_exact | 0.35 |
| bngl_library.m12_toy_mass_action |  | nf_exact | 0.356 |
| rulemonkey.tests.models.feature_coverage.ft_clamped_species |  | nf_exact | 0.363 |
| rulemonkey.tests.models.feature_coverage.edg_double_state_change |  | nf_exact | 0.367 |
| bngl_library.v1988b_gma_to_ssystem |  | nf_exact | 0.368 |
| bngl_library.ozbudak2004_lacoperon_simplified |  | nf_exact | 0.372 |
| rulemonkey.tests.models.feature_coverage.ft_match_once |  | nf_exact | 0.373 |
| rulemonkey.tests.models.feature_coverage.ft_tlbr |  | nf_exact | 0.374 |
| bngl_library.s1987_c2_decay_chain2 |  | nf_exact | 0.376 |
| bngl_models.my_models.nf.il7_carmen |  | nf_exact | 0.377 |
| rulehub.published.modelzap.model_zap |  | nf_exact | 0.379 |
| rulemonkey.tests.models.feature_coverage.nf_branching_aggregate |  | nf_exact | 0.38 |
| bngl_library.m09_a_plus_b_to_c |  | nf_exact | 0.383 |
| rulemonkey.tests.models.feature_coverage.ft_delete_molecules |  | nf_exact | 0.384 |
| rulemonkey.tests.models.corpus.anx_noactivity |  | nf_exact | 0.4 |
| bngl_library.p2011_linear_pathway_mm |  | nf_exact | 0.407 |
| rulemonkey.tests.models.feature_coverage.ss_symmetric_homopoly |  | nf_exact | 0.411 |
| rulemonkey.tests.models.feature_coverage.ft_multistate |  | nf_exact | 0.417 |
| rulemonkey.tests.models.feature_coverage.ft_state_wildcards |  | nf_exact | 0.423 |
| bngl_library.selkov1968_glycolyticoscillator |  | nf_exact | 0.423 |
| rulemonkey.tests.models.feature_coverage.ft_mm_ratelaw |  | nf_exact | 0.429 |
| rulemonkey.tests.models.feature_coverage.edg_dynamic_rate_zero_obs |  | nf_exact | 0.429 |
| rulemonkey.tests.models.feature_coverage.edg_homotrimer_binding |  | nf_exact | 0.431 |
| rulehub.published.yang2008.tlbr_yang2008 |  | nf_exact | 0.432 |
| rulemonkey.tests.models.feature_coverage.ft_multi_op_rule |  | nf_exact | 0.434 |
| bngl_models.my_models.ode.ode_vs_nf_discrepancy |  | nf_exact | 0.442 |
| rulemonkey.tests.models.feature_coverage.edg_self_dimerize |  | nf_exact | 0.442 |
| rulemonkey.tests.models.feature_coverage.edg_synth_bind_existing |  | nf_exact | 0.448 |
| rulemonkey.tests.models.feature_coverage.edg_state_increment_chain |  | nf_exact | 0.457 |
| bngl_library.s1987_a1_exponential |  | nf_exact | 0.46 |
| bngl_library.m01_exp_decay |  | nf_exact | 0.462 |
| bngl_models.my_models.nf.rings |  | nf_exact | 0.466 |
| bngl_library.m03_lotka_volterra |  | nf_exact | 0.478 |
| rulehub.published.posner1995.blbr_rings_posner1995 |  | nf_exact | 0.481 |
| rulemonkey.tests.models.corpus.bench_blbr_rings_posner1995 |  | nf_exact | 0.485 |
| rulemonkey.tests.models.feature_coverage.edg_multi_pattern_obs |  | nf_exact | 0.489 |
| rulemonkey.tests.models.feature_coverage.edg_pattern_local_fcn |  | nf_exact | 0.494 |
| bngl_library.s1987_b3_nonlinear_chain |  | nf_exact | 0.496 |
| rulemonkey.tests.models.feature_coverage.ft_catalytic_unbinding |  | nf_exact | 0.498 |
| rulemonkey.tests.models.feature_coverage.combo_symmetric_rings |  | nf_exact | 0.5 |
| rulehub.published.thomas2016.example6_ground_truth |  | nf_exact | 0.501 |
| bngl_library.m22_brusselator |  | nf_exact | 0.502 |
| rulemonkey.tests.models.feature_coverage.edg_synth_bonded_complex |  | nf_exact | 0.503 |
| bngl_library.m15_tryptophan_operon |  | nf_exact | 0.505 |
| rulemonkey.tests.models.feature_coverage.edg_three_mol_pattern |  | nf_exact | 0.511 |
| bngl_library.s1988_monod_chemostat |  | nf_exact | 0.512 |
| bngl_library.s1987_c3_parabolic_pde |  | nf_exact | 0.515 |
| rulemonkey.tests.models.feature_coverage.combo_shorthand_embed |  | nf_exact | 0.516 |
| rulehub.published.macken1982.tlbr_solution_macken1982 |  | nf_exact | 0.516 |
| rulehub.bench_rulehub.tcr_iter28p4h2 |  | nf_exact | 0.523 |
| rulehub.bench_rulehub.tcr_iter9p44 |  | nf_exact | 0.527 |
| rulemonkey.tests.models.corpus.nfsim_ring_closure_polymer |  | nf_exact | 0.528 |
| bngl_models.my_models.nf.test_tfun_2 |  | nf_exact | 0.536 |
| bngl_models.my_models.nf.simple_model_1 |  | nf_exact | 0.539 |
| bngl_library.m02_logistic |  | nf_exact | 0.542 |
| bngl_library.hbf1998_semiconductor_exciton |  | nf_exact | 0.549 |
| rulemonkey.tests.models.feature_coverage.ft_clamped_species_strict |  | nf_exact | 0.549 |
| rulemonkey.tests.models.feature_coverage.ft_signaling_cascade |  | nf_exact | 0.563 |
| rulehub.bench_rulehub.tcr_gen20ind9 |  | nf_exact | 0.565 |
| bngl_models.my_models.nf.ba_mma_v1 |  | nf_exact | 0.567 |
| bngl_models.my_models.ode.gw80_2 |  | nf_exact | 0.572 |
| rulemonkey.tests.models.feature_coverage.ft_functional_rate |  | nf_exact | 0.574 |
| bngl_library.m18_goodwin |  | nf_exact | 0.584 |
| bngl_models.my_models.nf.immob_equiv_lig_sites |  | nf_exact | 0.587 |
| rulemonkey.tests.models.feature_coverage.ft_multi_product |  | nf_exact | 0.592 |
| rulemonkey.tests.models.feature_coverage.ft_receptor_heterogeneity |  | nf_exact | 0.593 |
| bngl_models.my_models.nf.probsp |  | nf_exact | 0.606 |
| rulemonkey.tests.models.feature_coverage.ft_blbr |  | nf_exact | 0.606 |
| bngl_models.my_models.ode.overlap_rules2 |  | nf_exact | 0.61 |
| rulemonkey.tests.models.corpus.e9 |  | nf_exact | 0.615 |
| rulemonkey.testing.issue_05_timing_horizon.models.samoilov2005_futilecycle |  | nf_exact | 0.615 |
| rulemonkey.tests.models.feature_coverage.ft_competitive_binding |  | nf_exact | 0.618 |
| rulemonkey.tests.models.corpus.tcr |  | nf_exact | 0.627 |
| rulemonkey.tests.models.corpus.fceri_ji |  | nf_exact | 0.628 |
| rulemonkey.tests.models.corpus.tcr_gen27ind33 |  | nf_exact | 0.629 |
| rulemonkey.tests.models.corpus.tcr_gen20ind9 |  | nf_exact | 0.629 |
| rulemonkey.tests.models.feature_coverage.ss_long_polymer |  | nf_exact | 0.638 |
| curated.creamer_2012 |  | nf_exact | 0.638 |
| rulehub.published.posner2004.blbr_cooperativity_posner2004 |  | nf_exact | 0.639 |
| rulemonkey.tests.models.corpus.bench_blbr_cooperativity_posner2004 |  | nf_exact | 0.641 |
| bngl_library.rosenfeld2002_negativeautoregulation_2d |  | nf_exact | 0.656 |
| bngl_models.my_models.ode.sir_3 |  | nf_exact | 0.659 |
| rulemonkey.tests.models.corpus.e8 |  | nf_exact | 0.661 |
| bngl_models.my_models.nf.mm_approx |  | nf_exact | 0.661 |
| rulemonkey.tests.models.corpus.bench_blbr_cooperativity_posner2004_rings |  | nf_exact | 0.668 |
| rulemonkey.tests.models.feature_coverage.nf_linear_polymer |  | nf_exact | 0.67 |
| bngl_library.dn2015b_michaelis_menten |  | nf_exact | 0.675 |
| bngl_library.s1987_c1_decay_chain |  | nf_exact | 0.679 |
| rulemonkey.tests.models.corpus.receptor_nf_iter36p0h3 |  | nf_exact | 0.684 |
| rulemonkey.tests.models.corpus.nfsim_coarse_graining |  | nf_exact | 0.691 |
| rulemonkey.tests.models.corpus.e7 |  | nf_exact | 0.698 |
| bngl_library.s1987_a4_logistic |  | nf_exact | 0.699 |
| rulemonkey.tests.models.feature_coverage.ft_multimol_unimol_unbind_sym |  | nf_exact | 0.704 |
| rulemonkey.tests.models.corpus.tutorial_example |  | nf_exact | 0.707 |
| bngl_library.m20_briggs_haldane |  | nf_exact | 0.726 |
| rulehub.published.mitra2019.14-receptor-nf.fit_pso.receptor_nf_iter91p28 |  | nf_exact | 0.734 |
| rulemonkey.tests.models.feature_coverage.combo_multimol_unimol |  | nf_exact | 0.737 |
| bngl_models.my_models.nf.rab_01 |  | nf_exact | 0.74 |
| rulemonkey.tests.models.feature_coverage.ft_multisite_phospho |  | nf_exact | 0.742 |
| bngl_models.my_models.nf.demo |  | nf_exact | 0.75 |
| rulemonkey.tests.models.feature_coverage.combo_localfcn_multisite |  | nf_exact | 0.752 |
| bngl_models.my_models.ode.overlapping_rules |  | nf_exact | 0.761 |
| rulemonkey.tests.models.feature_coverage.nf_large_multivalent |  | nf_exact | 0.761 |
| rulemonkey.tests.models.feature_coverage.ft_multi_site_binding |  | nf_exact | 0.762 |
| rulemonkey.tests.models.feature_coverage.ft_conditional_rate |  | nf_exact | 0.775 |
| rulemonkey.tests.models.feature_coverage.ft_multimol_pattern_sym_nonreacting |  | nf_exact | 0.783 |
| rulemonkey.tests.models.feature_coverage.ft_population_map |  | nf_exact | 0.784 |
| rulemonkey.tests.models.corpus.e6 |  | nf_exact | 0.789 |
| rulemonkey.tests.models.corpus.e5 |  | nf_exact | 0.79 |
| rulemonkey.tests.models.corpus.egfr_net |  | nf_exact | 0.799 |
| rulemonkey.tests.models.feature_coverage.ft_species_vs_molecules |  | nf_exact | 0.801 |
| rulemonkey.tests.models.corpus.bench_blbr_dembo1978_monovalent_inhibitor |  | nf_exact | 0.808 |
| rulemonkey.tests.models.corpus.bench_blbr_heterogeneity_goldstein1980 |  | nf_exact | 0.819 |
| rulehub.published.goldstein1980.blbr_heterogeneity_goldstein1980 |  | nf_exact | 0.819 |
| rulemonkey.tests.models.feature_coverage.ft_bond_wildcards |  | nf_exact | 0.823 |
| bngl_models.my_models.nf.test_8 |  | nf_exact | 0.833 |
| rulemonkey.tests.models.feature_coverage.edg_oscillator |  | nf_exact | 0.843 |
| rulemonkey.tests.models.feature_coverage.ft_receptor_dimerization |  | nf_exact | 0.843 |
| rulemonkey.tests.models.feature_coverage.ft_synthesis_degradation |  | nf_exact | 0.848 |
| rulemonkey.tests.models.corpus.e4 |  | nf_exact | 0.853 |
| rulemonkey.tests.models.feature_coverage.ft_complex_seed |  | nf_exact | 0.885 |

Structure not shown on 1 of 227 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

