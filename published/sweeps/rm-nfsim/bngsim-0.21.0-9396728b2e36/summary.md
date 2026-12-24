## rm-nfsim: RuleMonkey vs NFsim: BNGsim's two network-free engines (nf_exact vs nf_reject), standalone NFsim the tiebreaker and timed beside them

227 of 227 models have a correctness result: PASS 208, TIMEOUT 18, UNSUPPORTED 1.
Timed where both agreed: 206 models.
- nf_reject/nf_exact warm solve, geometric mean 1.19 (95% CI 1.09-1.3; 206 models)
- nf_reject/nf_exact own solve per trajectory (start-up left out), geometric mean 0.715 (95% CI 0.662-0.773; 206 models)
- nf_reject/nf_exact pre-simulation, geometric mean 0.97 (95% CI 0.965-0.974; 206 models)
- nfsim/nf_exact own solve per trajectory (start-up left out), geometric mean 1.41 (95% CI 1.26-1.59; 206 models)
- nfsim/nf_exact per trajectory, nfsim a fresh process each (start-up included), geometric mean 20.3 (95% CI 14.6-28.3; 206 models)
- nfsim/nf_reject own solve per trajectory (start-up left out), geometric mean 1.97 (95% CI 1.78-2.19; 206 models)
- nfsim/nf_reject per trajectory, nfsim a fresh process each (start-up included), geometric mean 17 (95% CI 12.8-22.7; 206 models)

| model | species | finding | nf_exact pre-sim s | nf_exact solve s per trajectory | nf_reject pre-sim s | nf_reject solve s per trajectory | nfsim pre-sim s | nfsim solve s per trajectory | timing |
|---|---:|---|---:|---:|---:|---:|---:|---:|---|
| bngl_library.dn2015b_michaelis_menten |  | PASS | 0.4657 | 0.003427 | 0.462 | 0.005317 |  | 0.4945 | PASS |
| bngl_library.gardner2000 |  | PASS | 0.5513 | 0.004792 | 0.5468 | 0.004196 |  | 0.5071 | PASS |
| bngl_library.hbf1998_semiconductor_exciton |  | PASS | 0.556 | 0.03707 | 0.5501 | 0.05378 |  | 0.5742 | PASS |
| bngl_library.i1988_metabolic_pathway |  | PASS | 0.564 | 0.1433 | 0.5145 | 0.04603 |  | 0.3545 | PASS |
| bngl_library.krishna2006 |  | PASS | 0.4716 | 0.4479 | 0.4651 | 0.2079 |  | 0.5516 | PASS |
| bngl_library.m01_exp_decay |  | PASS | 0.5272 | 0.000436 | 0.522 | 0.0008604 |  | 0.5298 | PASS |
| bngl_library.m02_logistic |  | PASS | 0.6321 | 0.001097 | 0.6261 | 0.001899 |  | 0.5006 | PASS |
| bngl_library.m03_lotka_volterra |  | PASS | 0.4982 | 0.001641 | 0.4935 | 0.003787 |  | 0.5871 | PASS |
| bngl_library.m04_mass_action_branch |  | PASS | 0.4953 | 0.0005799 | 0.491 | 0.001711 |  | 0.5515 | PASS |
| bngl_library.m06_feedback |  | PASS | 0.4726 | 0.003654 | 0.4676 | 0.003444 |  | 0.5268 | PASS |
| bngl_library.m08_bertalanffy |  | PASS | 0.6419 | 0.3774 | 0.6335 | 0.2018 |  | 0.4856 | PASS |
| bngl_library.m09_a_plus_b_to_c |  | PASS | 0.5495 | 0.0008964 | 0.5444 | 0.002121 |  | 0.5412 | PASS |
| bngl_library.m11_monod_chemostat |  | PASS | 0.513 | 0.1474 | 0.5058 | 0.05424 |  | 0.3503 | PASS |
| bngl_library.m12_toy_mass_action |  | PASS | 0.5061 | 0.001218 | 0.5028 | 0.003967 |  | 0.5782 | PASS |
| bngl_library.m14_michaelis_menten_prod_deg |  | PASS | 0.497 | 0.003677 | 0.4923 | 0.003727 |  | 0.5386 | PASS |
| bngl_library.m15_tryptophan_operon |  | PASS | 0.4889 | 0.002192 | 0.486 | 0.005301 |  | 0.5333 | PASS |
| bngl_library.m18_goodwin |  | PASS | 0.5147 | 0.001582 | 0.5091 | 0.003216 |  | 0.5427 | PASS |
| bngl_library.m19_rm_predator_prey |  | PASS | 0.5202 | 0.001559 | 0.5161 | 0.004322 |  | 0.5931 | PASS |
| bngl_library.m20_briggs_haldane |  | PASS | 0.5078 | 0.002466 | 0.5032 | 0.00346 |  | 0.5126 | PASS |
| bngl_library.m22_brusselator |  | PASS | 0.5461 | 0.001602 | 0.5414 | 0.003024 |  | 0.58 | PASS |
| bngl_library.m23_mwc |  | PASS | 1.045 | 5.513 | 0.9986 | 1.716 |  | 2.094 | PASS |
| bngl_library.mangan2003_coherentffl_and |  | PASS | 0.5179 | 0.001198 | 0.5137 | 0.00336 |  | 0.5011 | PASS |
| bngl_library.ms2007_mm_to_gma |  | PASS | 0.5307 | 0.04385 | 0.5268 | 0.02338 |  | 0.5473 | PASS |
| bngl_library.ozbudak2004_lacoperon_simplified |  | PASS | 0.5063 | 0.001047 | 0.5015 | 0.002756 |  | 0.6063 | PASS |
| bngl_library.p2011_linear_pathway_mm |  | PASS | 0.5492 | 0.001271 | 0.5448 | 0.003007 |  | 0.5279 | PASS |
| bngl_library.rosenfeld2002_negativeautoregulation_2d |  | PASS | 0.4991 | 0.001876 | 0.4939 | 0.002863 |  | 0.5509 | PASS |
| bngl_library.s1987_a1_exponential |  | PASS | 0.4697 | 0.0008591 | 0.4652 | 0.001635 |  | 0.6465 | PASS |
| bngl_library.s1987_a4_logistic |  | PASS | 0.5339 | 0.001616 | 0.5292 | 0.002312 |  | 0.5187 | PASS |
| bngl_library.s1987_b1_lotka_volterra |  | PASS | 0.408 | 0.09256 | 0.4039 | 0.09202 |  | 0.3878 | PASS |
| bngl_library.s1987_b2_linear_chain |  | PASS | 0.503 | 0.009613 | 0.4985 | 0.007458 |  | 0.604 | PASS |
| bngl_library.s1987_b3_nonlinear_chain |  | PASS | 0.4793 | 0.001376 | 0.4749 | 0.002719 |  | 0.5153 | PASS |
| bngl_library.s1987_c1_decay_chain |  | PASS | 0.5221 | 0.003035 | 0.5631 | 0.004709 |  | 0.5434 | PASS |
| bngl_library.s1987_c2_decay_chain2 |  | PASS | 0.5137 | 0.00155 | 0.4794 | 0.004654 |  | 0.526 | PASS |
| bngl_library.s1987_c3_parabolic_pde |  | PASS | 0.5733 | 0.003871 | 0.5261 | 0.006603 |  | 0.5524 | PASS |
| bngl_library.s1988_monod_chemostat |  | PASS | 0.4706 | 0.001815 | 0.4674 | 0.003416 |  | 0.5961 | PASS |
| bngl_library.selkov1968_glycolyticoscillator |  | PASS | 0.4802 | 0.001082 | 0.4769 | 0.002368 |  | 0.5622 | PASS |
| bngl_library.v1988b_gma_to_ssystem |  | PASS | 0.472 | 0.0009321 | 0.4682 | 0.002546 |  | 0.509 | PASS |
| bngl_models.my_models.nf.ba_mma_v1 |  | PASS | 1.211 | 2.308 | 1.171 | 2.539 |  | 3.37 | PASS |
| bngl_models.my_models.nf.blbr_immobilization_simple |  | TIMEOUT (nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.nf.bsa_v10 |  | TIMEOUT (nf_exact, nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_exact))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.nf.bsa_v9 |  | PASS | 1.41 | 0.3999 | 1.361 | 0.9659 |  | 1.232 | PASS |
| bngl_models.my_models.nf.demo |  | PASS | 0.9816 | 0.05634 | 0.9752 | 0.05117 |  | 0.5671 | PASS |
| bngl_models.my_models.nf.egfr_oligo_v2 |  | PASS | 1.053 | 1.982 | 0.9941 | 1.376 |  | 1.634 | PASS |
| bngl_models.my_models.nf.fcr |  | TIMEOUT (nf_exact, nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_exact))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.nf.gene_expr_func_2 |  | PASS | 0.6178 | 9.087 | 0.6078 | 4.6 |  | 5.432 | PASS |
| bngl_models.my_models.nf.il7_carmen |  | PASS | 0.5032 | 4.036 | 0.4612 | 8.696 |  | 9.657 | PASS |
| bngl_models.my_models.nf.immob_equiv_lig_sites |  | PASS | 1.353 | 3.204 | 1.306 | 3.866 |  | 14.97 | PASS |
| bngl_models.my_models.nf.local_func_bug |  | TIMEOUT (nf_exact: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_exact))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.nf.mm_approx |  | PASS | 1.025 | 0.004253 | 1.021 | 0.005924 |  | 0.5299 | PASS |
| bngl_models.my_models.nf.nlbr_v2 |  | TIMEOUT (nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.nf.oscillator |  | PASS | 0.708 | 1.35 | 0.6522 | 0.5269 |  | 0.9464 | PASS |
| bngl_models.my_models.nf.probsp |  | PASS | 0.9958 | 1.937 | 0.9894 | 2.907 |  | 3.19 | PASS |
| bngl_models.my_models.nf.rab_01 |  | PASS | 1.021 | 0.007336 | 1.017 | 0.008528 |  | 0.5127 | PASS |
| bngl_models.my_models.nf.rag_ragulator_assembly |  | PASS | 0.5819 | 0.5724 | 0.529 | 0.2574 |  | 0.5982 | PASS |
| bngl_models.my_models.nf.rings |  | PASS | 1.062 | 0.6458 | 1.011 | 1.143 |  | 1.378 | PASS |
| bngl_models.my_models.nf.rings_v2_bnf_min |  | PASS | 1.201 | 1.523 | 1.138 | 5.107 |  | 4.91 | PASS |
| bngl_models.my_models.nf.simple_model_1 |  | PASS | 0.9897 | 0.01169 | 0.9495 | 0.01676 |  | 0.5387 | PASS |
| bngl_models.my_models.nf.test_8 |  | PASS | 0.4203 | 0.004415 | 0.4171 | 0.004249 |  | 0.5402 | PASS |
| bngl_models.my_models.nf.test_tfun_2 |  | PASS | 0.49 | 0.1479 | 0.4837 | 0.2933 |  | 0.5992 | PASS |
| bngl_models.my_models.nf.testtlbr_v2 |  | PASS | 1.018 | 0.4636 | 0.9745 | 1.77 |  | 2.616 | PASS |
| bngl_models.my_models.nf.tlbr_8 |  | PASS | 0.5262 | 0.1289 | 0.4817 | 0.3341 |  | 0.9201 | PASS |
| bngl_models.my_models.nf.xlink_v4_1 |  | TIMEOUT (nf_exact: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_exact))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.nf.zeroorderrxn |  | PASS | 0.4656 | 0.02267 | 0.4605 | 0.0125 |  | 0.5628 | PASS |
| bngl_models.my_models.ode.ad_3_state_free_expanding_nfs |  | TIMEOUT (nf_exact, nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_exact))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.ode.ampk_mtorc1_ulk1_v2 |  | TIMEOUT (nf_exact, nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_exact))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.ode.azd8055 |  | PASS | 0.4902 | 0.04725 | 0.4841 | 0.03503 |  | 0.3186 | PASS |
| bngl_models.my_models.ode.blbr_with_immobilization_2ndtest |  | PASS | 0.5376 | 5.568 | 0.4951 | 1.823 |  | 2.073 | PASS |
| bngl_models.my_models.ode.bsa_v4 |  | PASS | 1.22 | 0.4238 | 1.18 | 1.475 |  | 9.992 | PASS |
| bngl_models.my_models.ode.bsa_v6 |  | PASS | 1.323 | 0.9218 | 1.28 | 3.952 |  | 4.153 | PASS |
| bngl_models.my_models.ode.cd3_cd28_bispecificab_v1 |  | PASS | 1.016 | 5.615 | 0.977 | 3.395 |  | 3.646 | PASS |
| bngl_models.my_models.ode.debug |  | PASS | 0.5811 | 4.109 | 0.5298 | 1.855 |  | 2.148 | PASS |
| bngl_models.my_models.ode.debug_v3 |  | PASS | 0.4199 | 0.912 | 0.4139 | 0.6422 |  | 1.049 | PASS |
| bngl_models.my_models.ode.error |  | PASS | 0.9293 | 0.07191 | 0.9258 | 0.08777 |  | 0.3644 | PASS |
| bngl_models.my_models.ode.gw80_2 |  | TIMEOUT (nf_exact, nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_exact))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.ode.lengthdist |  | PASS | 0.614 | 3.68 | 0.5746 | 0.4448 |  | 0.7665 | PASS |
| bngl_models.my_models.ode.mtorc1_assembly_v3b |  | TIMEOUT (nf_exact, nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_exact))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.ode.ode_vs_nf_discrepancy |  | PASS | 0.4755 | 0.003832 | 0.4728 | 0.00673 |  | 0.5397 | PASS |
| bngl_models.my_models.ode.overlap_rules2 |  | PASS | 0.4469 | 0.005409 | 0.4439 | 0.006343 |  | 0.5125 | PASS |
| bngl_models.my_models.ode.overlapping_rules |  | PASS | 0.9975 | 0.5676 | 0.9557 | 0.5329 |  | 0.8006 | PASS |
| bngl_models.my_models.ode.population_scaling |  | TIMEOUT (nf_exact, nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_exact))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.ode.rab_v15.mlrules |  | PASS | 1.164 | 1.278 | 1.122 | 0.7196 |  | 1.043 | PASS |
| bngl_models.my_models.ode.scaffold |  | PASS | 0.4942 | 0.01914 | 0.4853 | 0.04932 |  | 0.5467 | PASS |
| bngl_models.my_models.ode.scaling_example |  | TIMEOUT (nf_exact, nf_reject: MemoryError: std::bad_alloc) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.ode.sir_3 |  | PASS | 0.4756 | 0.006958 | 0.472 | 0.01123 |  | 0.5231 | PASS |
| bngl_models.my_models.ode.testrings_wsh |  | PASS | 0.7643 | 0.3371 | 0.7002 | 0.2862 |  | 0.5609 | PASS |
| bngl_models.my_models.ode.them_and_nm |  | PASS | 1.259 | 4.83 | 1.217 | 6.235 |  | 6.47 | PASS |
| bngl_models.my_models.ode.voodoo |  | TIMEOUT (nf_exact: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_exact))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| curated.creamer_2012 |  | PASS | 4.19 | 0.4978 | 4.423 | 0.4707 |  | 2.065 | PASS |
| rulehub.bench_rulehub.example3_fit__patched |  | PASS | 1.185 | 0.832 | 1.173 | 3.229 |  | 4.395 | PASS |
| rulehub.bench_rulehub.tcr_gen20ind9 |  | PASS | 1.92 | 10.58 | 1.877 | 7.589 |  | 7.441 | PASS |
| rulehub.bench_rulehub.tcr_iter28p4h2 |  | PASS | 1.828 | 10.76 | 1.785 | 8.269 |  | 7.817 | PASS |
| rulehub.bench_rulehub.tcr_iter9p44 |  | PASS | 1.817 | 9.087 | 1.776 | 7.121 |  | 6.788 | PASS |
| rulehub.published.goldstein1980.blbr_heterogeneity_goldstein1980 |  | PASS | 0.6368 | 0.2739 | 0.5995 | 0.2174 |  | 0.5928 | PASS |
| rulehub.published.macken1982.tlbr_solution_macken1982 |  | PASS | 0.4645 | 0.09483 | 0.4204 | 0.1153 |  | 0.4102 | PASS |
| rulehub.published.mitra2019.14-receptor-nf.fit_pso.receptor_nf_iter91p28 |  | PASS | 0.5837 | 0.02842 | 0.5322 | 0.02538 |  | 0.5462 | PASS |
| rulehub.published.mitra2019.26-tcr-sens.fit_ss.fit_edited |  | PASS | 0.6465 | 0.02167 | 0.6382 | 0.03184 |  | 0.5939 | PASS |
| rulehub.published.mitra2019.30-jobs.fit_ade.jobs_tofit_gen48ind13 |  | PASS | 0.5883 | 14.9 | 0.5336 | 6.358 |  | 17.99 | PASS |
| rulehub.published.mitra2019.30-jobs.fit_de.jobs_tofit_gen34ind26 |  | PASS | 0.6341 | 14.54 | 0.5752 | 6.192 |  | 17.85 | PASS |
| rulehub.published.mitra2019.30-jobs.fit_pso.jobs_tofit_iter44p17 |  | PASS | 0.5721 | 14.06 | 0.5215 | 6.015 |  | 17.7 | PASS |
| rulehub.published.mitra2019.30-jobs.jobs_ground |  | TIMEOUT (nf_exact: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 50 (nf_exact))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| rulehub.published.modelzap.model_zap |  | PASS |  |  |  |  |  |  | TIMEOUT |
| rulehub.published.posner1995.blbr_rings_posner1995 |  | PASS | 0.5842 | 5.482 | 0.5317 | 7.949 |  | 7.416 | PASS |
| rulehub.published.posner2004.blbr_cooperativity_posner2004 |  | PASS | 1.33 | 0.9837 | 1.285 | 0.9784 |  | 1.165 | PASS |
| rulehub.published.thomas2016.example6_ground_truth |  | PASS | 0.5454 | 0.1014 | 0.4942 | 0.1359 |  | 0.407 | PASS |
| rulehub.published.yang2008.tlbr_yang2008 |  | PASS | 0.4603 | 0.1407 | 0.454 | 0.211 |  | 0.5116 | PASS |
| rulehub.tutorials.nativetutorials.blbr.blbr |  | PASS | 0.5437 | 0.6345 | 0.5358 | 1.684 |  | 1.742 | PASS |
| rulemonkey.testing.issue_05_timing_horizon.models.hbf1998_brusselator |  | PASS | 0.5454 | 0.0497 | 0.5409 | 0.03943 |  | 0.3327 | PASS |
| rulemonkey.testing.issue_05_timing_horizon.models.lipniacki2006 |  | PASS | 0.5406 | 0.06921 | 0.5371 | 0.03601 |  | 0.5706 | PASS |
| rulemonkey.testing.issue_05_timing_horizon.models.samoilov2005_futilecycle |  | PASS | 0.552 | 0.006368 | 0.5454 | 0.009395 |  | 0.524 | PASS |
| rulemonkey.tests.models.corpus.a_plus_a |  | PASS | 0.4139 | 0.01874 | 0.4107 | 0.01178 |  | 0.517 | PASS |
| rulemonkey.tests.models.corpus.a_plus_a_mixed_1 |  | PASS | 0.5082 | 0.0859 | 0.5039 | 0.04875 |  | 0.3293 | PASS |
| rulemonkey.tests.models.corpus.a_plus_a_mixed_2 |  | PASS | 0.5613 | 0.001386 | 0.5161 | 0.003301 |  | 0.5351 | PASS |
| rulemonkey.tests.models.corpus.a_plus_b_rings |  | PASS | 0.485 | 0.1053 | 0.4799 | 0.07764 |  | 0.5767 | PASS |
| rulemonkey.tests.models.corpus.anx_noactivity |  | PASS | 0.5189 | 0.1481 | 0.4771 | 0.1677 |  | 0.5303 | PASS |
| rulemonkey.tests.models.corpus.basictlbr |  | PASS | 1.059 | 0.006274 | 1.056 | 0.01575 |  | 0.5411 | PASS |
| rulemonkey.tests.models.corpus.bench_blbr_cooperativity_posner2004 |  | PASS | 1.177 | 0.9929 | 1.128 | 0.9754 |  | 1.172 | PASS |
| rulemonkey.tests.models.corpus.bench_blbr_cooperativity_posner2004_rings |  | PASS | 1.126 | 0.9024 | 1.089 | 0.8538 |  | 1.074 | PASS |
| rulemonkey.tests.models.corpus.bench_blbr_dembo1978_monovalent_inhibitor |  | PASS | 0.5365 | 2.74 | 0.4929 | 2.986 |  | 3.561 | PASS |
| rulemonkey.tests.models.corpus.bench_blbr_heterogeneity_goldstein1980 |  | PASS | 0.7034 | 0.2728 | 0.6657 | 0.2154 |  | 0.5899 | PASS |
| rulemonkey.tests.models.corpus.bench_blbr_rings_posner1995 |  | PASS | 0.6037 | 5.772 | 0.5594 | 8.354 |  | 7.449 | PASS |
| rulemonkey.tests.models.corpus.blbr |  | PASS | 0.5168 | 0.5116 | 0.5023 | 1.683 |  | 1.684 | PASS |
| rulemonkey.tests.models.corpus.e1 |  | PASS | 0.6059 | 5.054 | 0.5511 | 2.787 |  | 3.315 | PASS |
| rulemonkey.tests.models.corpus.e2 |  | PASS | 0.7747 | 6.677 | 0.6582 | 4.611 |  | 4.694 | PASS |
| rulemonkey.tests.models.corpus.e3 |  | PASS | 0.5961 | 7.636 | 0.5382 | 5.812 |  | 5.98 | PASS |
| rulemonkey.tests.models.corpus.e4 |  | PASS | 0.5742 | 8.686 | 0.5194 | 7.499 |  | 7.274 | PASS |
| rulemonkey.tests.models.corpus.e5 |  | PASS | 0.6194 | 10.08 | 0.5641 | 8.875 |  | 8.57 | PASS |
| rulemonkey.tests.models.corpus.e6 |  | PASS | 0.5229 | 11.2 | 0.4819 | 10.84 |  | 9.92 | PASS |
| rulemonkey.tests.models.corpus.e7 |  | PASS | 0.8494 | 11.73 | 0.8063 | 12.06 |  | 11.48 | PASS |
| rulemonkey.tests.models.corpus.e8 |  | TIMEOUT (nf_exact: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 50 (nf_exact))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| rulemonkey.tests.models.corpus.e9 |  | PASS | 0.7687 | 13.56 | 0.7327 | 15.36 |  | 14.48 | PASS |
| rulemonkey.tests.models.corpus.egfr_net |  | PASS | 0.6624 | 3.969 | 0.6131 | 2.883 |  | 3.555 | PASS |
| rulemonkey.tests.models.corpus.egfr_nf_iter5p12h10 |  | PASS | 1.362 | 5.995 | 1.324 | 6.812 |  | 5.738 | PASS |
| rulemonkey.tests.models.corpus.example2_fit |  | PASS | 1.178 | 7.834 | 1.134 | 8.716 |  | 7.093 | PASS |
| rulemonkey.tests.models.corpus.example3_fit |  | PASS | 1.014 | 0.8194 | 1.006 | 3.199 |  | 4.387 | PASS |
| rulemonkey.tests.models.corpus.fceri_ji |  | PASS | 0.6866 | 15.69 | 0.6312 | 8.521 |  | 9.638 | PASS |
| rulemonkey.tests.models.corpus.gene_expr_func |  | PASS | 0.6742 | 0.0009827 | 0.6693 | 0.00348 |  | 0.5713 | PASS |
| rulemonkey.tests.models.corpus.isingspin_localfcn |  | PASS | 0.6094 | 0.0931 | 0.5524 | 0.3257 |  | 0.7345 | PASS |
| rulemonkey.tests.models.corpus.mlnr |  | TIMEOUT (nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 50 (nf_reject))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| rulemonkey.tests.models.corpus.nfsim_aggregation_gelation |  | PASS |  |  |  |  |  |  | TIMEOUT |
| rulemonkey.tests.models.corpus.nfsim_coarse_graining |  | PASS | 0.5529 | 0.009869 | 0.5505 | 0.01303 |  | 0.5764 | PASS |
| rulemonkey.tests.models.corpus.nfsim_dynamic_compartments |  | PASS | 0.5107 | 0.02356 | 0.507 | 0.01109 |  | 0.5917 | PASS |
| rulemonkey.tests.models.corpus.nfsim_hybrid_particle_field |  | PASS | 0.5124 | 0.0005885 | 0.5107 | 0.002931 |  | 0.5345 | PASS |
| rulemonkey.tests.models.corpus.nfsim_ring_closure_polymer |  | PASS | 0.4479 | 0.00389 | 0.445 | 0.004792 |  | 0.5881 | PASS |
| rulemonkey.tests.models.corpus.oscsystem |  | PASS | 0.583 | 2.419 | 0.5309 | 0.6279 |  | 0.9896 | PASS |
| rulemonkey.tests.models.corpus.poly |  | PASS | 0.5037 | 0.2615 | 0.4963 | 0.1884 |  | 0.7606 | PASS |
| rulemonkey.tests.models.corpus.pushpull |  | PASS | 0.5864 | 8.281 | 0.5333 | 4.65 |  | 5.321 | PASS |
| rulemonkey.tests.models.corpus.receptor_nf_iter36p0h3 |  | PASS | 0.551 | 0.02534 | 0.5088 | 0.02661 |  | 0.566 | PASS |
| rulemonkey.tests.models.corpus.rm_tlbr |  | TIMEOUT (nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 50 (nf_reject))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| rulemonkey.tests.models.corpus.simple_nfsim |  | PASS | 0.5134 | 1.642 | 0.5051 | 1.014 |  | 1.363 | PASS |
| rulemonkey.tests.models.corpus.st |  | PASS | 0.4673 | 0.008941 | 0.4637 | 0.007117 |  | 0.5597 | PASS |
| rulemonkey.tests.models.corpus.st_multi_1 |  | PASS | 0.5109 | 0.0581 | 0.5054 | 0.0374 |  | 0.3203 | PASS |
| rulemonkey.tests.models.corpus.st_multi_2 |  | PASS | 0.5054 | 0.221 | 0.4975 | 0.1051 |  | 0.3927 | PASS |
| rulemonkey.tests.models.corpus.stiff |  | PASS | 0.4783 | 0.6052 | 0.4718 | 0.5362 |  | 0.8558 | PASS |
| rulemonkey.tests.models.corpus.t3 |  | TIMEOUT (nf_exact, nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 50 (nf_exact))) |  |  |  |  |  |  | withheld: correctness TIMEOUT |
| rulemonkey.tests.models.corpus.tcr |  | PASS | 1.652 | 14.07 | 1.613 | 9.923 |  | 10.92 | PASS |
| rulemonkey.tests.models.corpus.tcr_gen20ind9 |  | PASS | 1.837 | 0.8341 | 1.796 | 0.798 |  | 1.279 | PASS |
| rulemonkey.tests.models.corpus.tcr_gen27ind33 |  | PASS | 1.699 | 0.8576 | 1.686 | 0.833 |  | 1.314 | PASS |
| rulemonkey.tests.models.corpus.toy_jim |  | PASS | 0.5947 | 0.2163 | 0.5399 | 0.1122 |  | 0.4291 | PASS |
| rulemonkey.tests.models.corpus.tutorial_example |  | PASS | 0.5798 | 0.03398 | 0.5329 | 0.03211 |  | 0.574 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_addbond_connected |  | PASS | 0.4442 | 0.007398 | 0.4409 | 0.005693 |  | 0.5352 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_localfcn_multisite |  | PASS | 0.5735 | 0.009098 | 0.5334 | 0.007925 |  | 0.5487 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_multimol_unimol |  | PASS | 0.5569 | 0.005733 | 0.5119 | 0.005515 |  | 0.5205 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_shorthand_embed |  | PASS | 0.5049 | 0.006021 | 0.502 | 0.006927 |  | 0.5205 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_strict_product_plus |  | PASS | 0.5941 | 0.03763 | 0.5417 | 0.02382 |  | 0.5391 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_symmetric_rings |  | PASS | 0.5208 | 0.007542 | 0.5167 | 0.01096 |  | 0.5274 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_synth_degrade_equilibrium |  | PASS | 0.5015 | 0.008757 | 0.4983 | 0.007919 |  | 0.5266 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_branched_polymer |  | PASS | 0.5115 | 0.005768 | 0.5083 | 0.02144 |  | 0.5331 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_compound_op_swap |  | PASS | 0.5062 | 0.0009074 | 0.5035 | 0.002995 |  | 0.5415 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_double_state_change |  | PASS | 0.6323 | 0.001177 | 0.627 | 0.002572 |  | 0.6372 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_dynamic_rate_zero_obs |  | PASS | 0.5037 | 0.0009619 | 0.4997 | 0.002192 |  | 0.5573 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_fixed_competition |  | PASS | 0.5165 | 0.001086 | 0.5129 | 0.003152 |  | 0.5516 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_homotrimer_binding |  | PASS | 0.5041 | 0.002948 | 0.5007 | 0.005001 |  | 0.5551 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_multi_pattern_obs |  | PASS | 0.5569 | 0.004083 | 0.5126 | 0.00523 |  | 0.5441 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_oscillator |  | PASS | 0.5162 | 0.004551 | 0.5131 | 0.004849 |  | 0.5237 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_pattern_local_fcn |  | PASS | 0.5079 | 0.005057 | 0.5042 | 0.006991 |  | 0.5559 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_ring_break_constraint |  | PASS | 0.538 | 0.0007035 | 0.5342 | 0.00201 |  | 0.5601 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_seeded_ring |  | PASS | 0.5372 | 0.001129 | 0.534 | 0.00264 |  | 0.5939 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_self_dimerize |  | PASS | 0.5076 | 0.001937 | 0.504 | 0.003514 |  | 0.6456 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_state_increment_chain |  | PASS | 0.6119 | 0.003395 | 0.6093 | 0.005445 |  | 0.6871 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_synth_bind_existing |  | PASS | 0.5506 | 0.001372 | 0.546 | 0.002821 |  | 0.6729 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_synth_bonded_complex |  | PASS | 0.5441 | 0.001828 | 0.5408 | 0.003487 |  | 0.68 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_three_mol_pattern |  | PASS | 0.6653 | 0.002929 | 0.6125 | 0.004695 |  | 0.575 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_zero_rate_rule |  | PASS | 0.4722 | 0.0005447 | 0.4688 | 0.0016 |  | 0.5425 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_blbr |  | PASS | 0.5076 | 0.01458 | 0.504 | 0.01727 |  | 0.5174 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_bond_wildcards |  | PASS | 0.5013 | 0.005079 | 0.498 | 0.004718 |  | 0.5084 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_catalytic_unbinding |  | PASS | 0.5688 | 0.002781 | 0.5234 | 0.00418 |  | 0.5146 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_clamped_species |  | PASS | 0.4469 | 0.0007128 | 0.4426 | 0.001609 |  | 0.5087 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_clamped_species_strict |  | PASS | 0.5008 | 0.00259 | 0.4957 | 0.004372 |  | 0.5176 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_competitive_binding |  | PASS | 0.4291 | 0.003361 | 0.4261 | 0.004361 |  | 0.5139 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_complex_seed |  | PASS | 0.4713 | 0.0052 | 0.4681 | 0.004908 |  | 0.5187 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_conditional_rate |  | PASS | 0.505 | 0.001377 | 0.5003 | 0.001755 |  | 0.502 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_continue |  | PASS | 0.5407 | 0.01893 | 0.5358 | 0.01059 |  | 0.5149 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_cooperative_binding |  | PASS | 0.48 | 0.04488 | 0.4751 | 0.02817 |  | 0.5504 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_delete_molecules |  | PASS | 0.5643 | 0.001485 | 0.5609 | 0.003337 |  | 0.5787 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_energy_patterns |  | PASS | 0.412 | 0.004982 | 0.4101 | 0.01075 |  | 0.5347 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_functional_rate |  | PASS | 0.508 | 0.001725 | 0.5036 | 0.002684 |  | 0.6222 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_local_functions |  | PASS | 0.5102 | 0.002406 | 0.5072 | 0.006053 |  | 0.6578 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_match_once |  | PASS | 0.5489 | 0.0019 | 0.5446 | 0.004639 |  | 0.5961 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_mm_ratelaw |  | PASS | 0.535 | 0.001086 | 0.5306 | 0.00254 |  | 0.6421 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multi_op_rule |  | PASS | 0.6395 | 0.002266 | 0.6361 | 0.004476 |  | 0.5992 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multi_product |  | PASS | 0.41 | 0.003379 | 0.407 | 0.004571 |  | 0.5903 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multi_site_binding |  | PASS | 0.4878 | 0.008888 | 0.4848 | 0.008519 |  | 0.5638 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multimol_pattern_sym_nonreacting |  | PASS | 0.5221 | 0.01005 | 0.5161 | 0.009496 |  | 0.5094 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multimol_sym_obs |  | PASS | 0.5532 | 0.2007 | 0.5018 | 0.1139 |  | 0.4361 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multimol_unimol_unbind_sym |  | PASS | 0.4176 | 0.005048 | 0.4147 | 0.004921 |  | 0.6049 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multisite_phospho |  | PASS | 0.5388 | 0.1114 | 0.5007 | 0.1015 |  | 0.3934 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multistate |  | PASS | 0.5246 | 0.002097 | 0.5209 | 0.003724 |  | 0.511 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_perturbation |  | PASS | 0.5441 | 0.01026 | 0.5397 | 0.006328 |  | 0.5037 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_population_map |  | PASS | 0.5167 | 0.005652 | 0.514 | 0.006406 |  | 0.5899 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_push_pull |  | PASS | 0.5827 | 0.05375 | 0.5197 | 0.03355 |  | 0.3198 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_receptor_dimerization |  | PASS | 0.5115 | 0.04259 | 0.4759 | 0.03359 |  | 0.3215 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_receptor_heterogeneity |  | PASS | 0.5192 | 0.003401 | 0.516 | 0.004501 |  | 0.5442 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_ring_closure |  | PASS | 0.4964 | 0.006598 | 0.4922 | 0.005579 |  | 0.666 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_signaling_cascade |  | PASS | 0.4689 | 0.006672 | 0.4338 | 0.008494 |  | 0.6389 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_species_vs_molecules |  | PASS | 0.406 | 0.003983 | 0.403 | 0.004189 |  | 0.6616 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_state_wildcards |  | PASS | 0.636 | 0.001581 | 0.6317 | 0.002968 |  | 0.5499 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_stiff_system |  | PASS | 0.4507 | 0.1087 | 0.4462 | 0.05729 |  | 0.346 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_synthesis_degradation |  | PASS | 0.4922 | 0.001646 | 0.4877 | 0.001929 |  | 0.5743 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_tlbr |  | PASS | 0.5 | 0.01386 | 0.4961 | 0.02062 |  | 0.5228 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_total_rate |  | UNSUPPORTED (nf_exact: ModelError: RuleMonkey cannot honor this BNG XML: RateLaw@totalrate: Rule 'RR1' (_R1) uses the TotalRate keyword, and it) |  |  |  |  |  |  | withheld: correctness UNSUPPORTED |
| rulemonkey.tests.models.feature_coverage.nf_branching_aggregate |  | PASS | 0.5154 | 0.01938 | 0.5117 | 0.03247 |  | 0.5352 | PASS |
| rulemonkey.tests.models.feature_coverage.nf_large_multivalent |  | PASS | 0.5052 | 0.01161 | 0.5014 | 0.01243 |  | 0.5201 | PASS |
| rulemonkey.tests.models.feature_coverage.nf_linear_polymer |  | PASS | 0.5265 | 0.009339 | 0.5229 | 0.008487 |  | 0.5147 | PASS |
| rulemonkey.tests.models.feature_coverage.ss_branching_aggregate |  | PASS | 0.4744 | 0.2231 | 0.4697 | 0.3325 |  | 1.035 | PASS |
| rulemonkey.tests.models.feature_coverage.ss_long_polymer |  | PASS | 0.4931 | 0.2458 | 0.4859 | 0.2008 |  | 0.4853 | PASS |
| rulemonkey.tests.models.feature_coverage.ss_symmetric_homopoly |  | PASS | 0.4932 | 0.1003 | 0.4875 | 0.1579 |  | 0.425 | PASS |
| rulemonkey.tests.models.feature_coverage.ss_tlbr_rings |  | PASS | 0.4973 | 0.09029 | 0.4916 | 0.1366 |  | 0.6622 | PASS |

## BNGsim's network-free method (from rm-nfsim)

### network_free_method

The default, nf_reject, against nf_exact: timed on 206 models; it is the fastest on 87 and the fastest or within 10% of it on 95 (46%).
- `nf_exact`: timed on 206; time over the default's, geometric mean 0.839 (95% CI 0.77-0.913).

Where the default is not within 10% of the fastest:

| model | species | fastest | its time over the default's |
|---|---:|---|---:|
| rulemonkey.tests.models.corpus.nfsim_hybrid_particle_field |  | nf_exact | 0.201 |
| bngl_models.my_models.ode.bsa_v6 |  | nf_exact | 0.233 |
| rulemonkey.tests.models.corpus.example3_fit |  | nf_exact | 0.256 |
| rulehub.bench_rulehub.example3_fit__patched |  | nf_exact | 0.258 |
| bngl_models.my_models.nf.testtlbr_v2 |  | nf_exact | 0.262 |
| rulemonkey.tests.models.feature_coverage.edg_branched_polymer |  | nf_exact | 0.269 |
| rulemonkey.tests.models.corpus.gene_expr_func |  | nf_exact | 0.282 |
| rulemonkey.tests.models.corpus.isingspin_localfcn |  | nf_exact | 0.286 |
| bngl_models.my_models.ode.bsa_v4 |  | nf_exact | 0.287 |
| bngl_models.my_models.nf.rings_v2_bnf_min |  | nf_exact | 0.298 |
| rulemonkey.tests.models.feature_coverage.edg_compound_op_swap |  | nf_exact | 0.303 |
| rulemonkey.tests.models.corpus.blbr |  | nf_exact | 0.304 |
| bngl_library.m12_toy_mass_action |  | nf_exact | 0.307 |
| bngl_library.s1987_c2_decay_chain2 |  | nf_exact | 0.333 |
| bngl_library.m04_mass_action_branch |  | nf_exact | 0.339 |
| rulemonkey.tests.models.feature_coverage.edg_zero_rate_rule |  | nf_exact | 0.341 |
| rulemonkey.tests.models.feature_coverage.edg_fixed_competition |  | nf_exact | 0.344 |
| rulemonkey.tests.models.feature_coverage.edg_ring_break_constraint |  | nf_exact | 0.35 |
| bngl_library.mangan2003_coherentffl_and |  | nf_exact | 0.357 |
| bngl_library.m19_rm_predator_prey |  | nf_exact | 0.361 |
| bngl_library.v1988b_gma_to_ssystem |  | nf_exact | 0.366 |
| rulehub.tutorials.nativetutorials.blbr.blbr |  | nf_exact | 0.377 |
| bngl_library.ozbudak2004_lacoperon_simplified |  | nf_exact | 0.38 |
| bngl_models.my_models.nf.tlbr_8 |  | nf_exact | 0.386 |
| bngl_models.my_models.ode.scaffold |  | nf_exact | 0.388 |
| rulemonkey.tests.models.feature_coverage.ft_local_functions |  | nf_exact | 0.398 |
| rulemonkey.tests.models.corpus.basictlbr |  | nf_exact | 0.398 |
| rulemonkey.tests.models.feature_coverage.ft_match_once |  | nf_exact | 0.41 |
| bngl_library.m15_tryptophan_operon |  | nf_exact | 0.413 |
| bngl_models.my_models.nf.bsa_v9 |  | nf_exact | 0.414 |
| rulemonkey.tests.models.corpus.a_plus_a_mixed_2 |  | nf_exact | 0.42 |
| bngl_library.p2011_linear_pathway_mm |  | nf_exact | 0.423 |
| bngl_library.m09_a_plus_b_to_c |  | nf_exact | 0.423 |
| rulemonkey.tests.models.feature_coverage.edg_seeded_ring |  | nf_exact | 0.428 |
| rulemonkey.tests.models.feature_coverage.ft_mm_ratelaw |  | nf_exact | 0.428 |
| bngl_library.m03_lotka_volterra |  | nf_exact | 0.433 |
| rulemonkey.tests.models.feature_coverage.edg_dynamic_rate_zero_obs |  | nf_exact | 0.439 |
| rulemonkey.tests.models.feature_coverage.ft_clamped_species |  | nf_exact | 0.443 |
| rulemonkey.tests.models.feature_coverage.ft_delete_molecules |  | nf_exact | 0.445 |
| bngl_library.selkov1968_glycolyticoscillator |  | nf_exact | 0.457 |
| rulemonkey.tests.models.feature_coverage.edg_double_state_change |  | nf_exact | 0.458 |
| rulemonkey.tests.models.feature_coverage.ft_energy_patterns |  | nf_exact | 0.464 |
| bngl_models.my_models.nf.il7_carmen |  | nf_exact | 0.464 |
| rulemonkey.tests.models.feature_coverage.edg_synth_bind_existing |  | nf_exact | 0.486 |
| bngl_library.m18_goodwin |  | nf_exact | 0.492 |
| bngl_models.my_models.nf.test_tfun_2 |  | nf_exact | 0.504 |
| rulemonkey.tests.models.feature_coverage.ft_multi_op_rule |  | nf_exact | 0.506 |
| bngl_library.s1987_b3_nonlinear_chain |  | nf_exact | 0.506 |
| bngl_library.m01_exp_decay |  | nf_exact | 0.507 |
| rulemonkey.tests.models.feature_coverage.edg_synth_bonded_complex |  | nf_exact | 0.524 |
| bngl_library.s1987_a1_exponential |  | nf_exact | 0.526 |
| bngl_library.m22_brusselator |  | nf_exact | 0.53 |
| bngl_library.s1988_monod_chemostat |  | nf_exact | 0.531 |
| rulemonkey.tests.models.feature_coverage.ft_state_wildcards |  | nf_exact | 0.533 |
| rulemonkey.tests.models.feature_coverage.edg_self_dimerize |  | nf_exact | 0.551 |
| rulemonkey.tests.models.feature_coverage.ft_multistate |  | nf_exact | 0.563 |
| bngl_models.my_models.nf.rings |  | nf_exact | 0.565 |
| bngl_models.my_models.ode.ode_vs_nf_discrepancy |  | nf_exact | 0.569 |
| bngl_library.m02_logistic |  | nf_exact | 0.578 |
| bngl_library.s1987_c3_parabolic_pde |  | nf_exact | 0.586 |
| rulemonkey.tests.models.feature_coverage.edg_homotrimer_binding |  | nf_exact | 0.589 |
| rulemonkey.tests.models.feature_coverage.ft_clamped_species_strict |  | nf_exact | 0.592 |
| rulemonkey.tests.models.feature_coverage.nf_branching_aggregate |  | nf_exact | 0.597 |
| bngl_models.my_models.ode.sir_3 |  | nf_exact | 0.62 |
| rulemonkey.tests.models.feature_coverage.edg_state_increment_chain |  | nf_exact | 0.623 |
| rulemonkey.tests.models.feature_coverage.edg_three_mol_pattern |  | nf_exact | 0.624 |
| rulemonkey.tests.models.feature_coverage.ss_symmetric_homopoly |  | nf_exact | 0.635 |
| rulemonkey.tests.models.feature_coverage.ft_functional_rate |  | nf_exact | 0.643 |
| bngl_library.dn2015b_michaelis_menten |  | nf_exact | 0.644 |
| bngl_library.s1987_c1_decay_chain |  | nf_exact | 0.645 |
| bngl_library.rosenfeld2002_negativeautoregulation_2d |  | nf_exact | 0.655 |
| rulemonkey.tests.models.feature_coverage.ss_tlbr_rings |  | nf_exact | 0.661 |
| rulemonkey.tests.models.feature_coverage.ft_catalytic_unbinding |  | nf_exact | 0.665 |
| bngl_models.my_models.nf.probsp |  | nf_exact | 0.666 |
| rulehub.published.yang2008.tlbr_yang2008 |  | nf_exact | 0.667 |
| rulemonkey.tests.models.feature_coverage.ss_branching_aggregate |  | nf_exact | 0.671 |
| rulemonkey.tests.models.feature_coverage.ft_tlbr |  | nf_exact | 0.672 |
| rulemonkey.testing.issue_05_timing_horizon.models.samoilov2005_futilecycle |  | nf_exact | 0.678 |
| rulehub.published.mitra2019.26-tcr-sens.fit_ss.fit_edited |  | nf_exact | 0.681 |
| rulemonkey.tests.models.feature_coverage.combo_symmetric_rings |  | nf_exact | 0.688 |
| bngl_library.hbf1998_semiconductor_exciton |  | nf_exact | 0.689 |
| rulehub.published.posner1995.blbr_rings_posner1995 |  | nf_exact | 0.69 |
| rulemonkey.tests.models.corpus.bench_blbr_rings_posner1995 |  | nf_exact | 0.691 |
| bngl_models.my_models.nf.simple_model_1 |  | nf_exact | 0.697 |
| bngl_library.s1987_a4_logistic |  | nf_exact | 0.699 |
| bngl_library.m20_briggs_haldane |  | nf_exact | 0.713 |
| bngl_models.my_models.nf.mm_approx |  | nf_exact | 0.718 |
| rulemonkey.tests.models.feature_coverage.edg_pattern_local_fcn |  | nf_exact | 0.723 |
| rulemonkey.tests.models.feature_coverage.ft_multi_product |  | nf_exact | 0.739 |
| rulehub.published.thomas2016.example6_ground_truth |  | nf_exact | 0.746 |
| rulemonkey.tests.models.feature_coverage.ft_receptor_heterogeneity |  | nf_exact | 0.756 |
| rulemonkey.tests.models.corpus.nfsim_coarse_graining |  | nf_exact | 0.757 |
| rulemonkey.tests.models.feature_coverage.ft_competitive_binding |  | nf_exact | 0.771 |
| bngl_models.my_models.ode.them_and_nm |  | nf_exact | 0.775 |
| rulemonkey.tests.models.feature_coverage.edg_multi_pattern_obs |  | nf_exact | 0.781 |
| rulemonkey.tests.models.feature_coverage.ft_conditional_rate |  | nf_exact | 0.784 |
| rulemonkey.tests.models.feature_coverage.ft_signaling_cascade |  | nf_exact | 0.785 |
| rulemonkey.tests.models.corpus.nfsim_ring_closure_polymer |  | nf_exact | 0.812 |
| bngl_models.my_models.ode.error |  | nf_exact | 0.819 |
| rulehub.published.macken1982.tlbr_solution_macken1982 |  | nf_exact | 0.823 |
| bngl_models.my_models.nf.immob_equiv_lig_sites |  | nf_exact | 0.829 |
| rulemonkey.tests.models.feature_coverage.ft_blbr |  | nf_exact | 0.845 |
| bngl_models.my_models.ode.overlap_rules2 |  | nf_exact | 0.853 |
| rulemonkey.tests.models.feature_coverage.ft_synthesis_degradation |  | nf_exact | 0.854 |
| bngl_models.my_models.nf.rab_01 |  | nf_exact | 0.86 |
| rulemonkey.tests.models.feature_coverage.combo_shorthand_embed |  | nf_exact | 0.869 |
| rulemonkey.tests.models.corpus.egfr_nf_iter5p12h10 |  | nf_exact | 0.88 |
| rulemonkey.tests.models.feature_coverage.ft_population_map |  | nf_exact | 0.882 |
| rulemonkey.tests.models.corpus.anx_noactivity |  | nf_exact | 0.883 |
| rulemonkey.tests.models.corpus.e9 |  | nf_exact | 0.883 |
| rulemonkey.tests.models.corpus.example2_fit |  | nf_exact | 0.899 |

Structure not shown on 1 of 227 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

