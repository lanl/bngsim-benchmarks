## bngsim-nfsim: BNGsim's NFsim (nf_reject) vs standalone NFsim, as BioNetGen runs it: network-free on BNG-XML

227 of 227 models have a correctness result: DIFF 1, PASS 211, TIMEOUT 15.
DIFF attributions by the sweep's checks: not_reproduced 1.
Timed where both agreed: 211 models.
- nfsim/nf_reject own solve per trajectory (start-up left out), geometric mean 1.74 (95% CI 1.58-1.92; 211 models)
- nfsim/nf_reject per trajectory, nfsim a fresh process each (start-up included), geometric mean 14.5 (95% CI 10.9-19.3; 211 models)

| model | species | finding | nf_reject pre-sim s | nf_reject solve s per trajectory | nfsim pre-sim s | nfsim solve s per trajectory | timing |
|---|---:|---|---:|---:|---:|---:|---|
| bngl_library.dn2015b_michaelis_menten |  | PASS | 0.5333 | 0.006262 |  | 0.5527 | PASS |
| bngl_library.gardner2000 |  | PASS | 0.4974 | 0.004359 |  | 0.5269 | PASS |
| bngl_library.hbf1998_semiconductor_exciton |  | PASS | 0.4806 | 0.06429 |  | 0.6027 | PASS |
| bngl_library.i1988_metabolic_pathway |  | PASS | 0.5613 | 0.06985 |  | 0.6283 | PASS |
| bngl_library.krishna2006 |  | PASS | 0.4819 | 0.2125 |  | 0.5554 | PASS |
| bngl_library.m01_exp_decay |  | PASS | 0.4666 | 0.001297 |  | 0.6262 | PASS |
| bngl_library.m02_logistic |  | PASS | 0.425 | 0.00253 |  | 0.5399 | PASS |
| bngl_library.m03_lotka_volterra |  | PASS | 0.4869 | 0.003778 |  | 0.5928 | PASS |
| bngl_library.m04_mass_action_branch |  | PASS | 0.6294 | 0.002326 |  | 0.5586 | PASS |
| bngl_library.m06_feedback |  | PASS | 0.4996 | 0.005813 |  | 0.6619 | PASS |
| bngl_library.m08_bertalanffy |  | PASS | 0.497 | 0.2063 |  | 0.4773 | PASS |
| bngl_library.m09_a_plus_b_to_c |  | PASS | 0.5355 | 0.003025 |  | 0.6414 | PASS |
| bngl_library.m11_monod_chemostat |  | PASS | 0.5134 | 0.08271 |  | 0.6166 | PASS |
| bngl_library.m12_toy_mass_action |  | PASS | 0.4701 | 0.004202 |  | 0.6396 | PASS |
| bngl_library.m14_michaelis_menten_prod_deg |  | PASS | 0.4803 | 0.00435 |  | 0.6216 | PASS |
| bngl_library.m15_tryptophan_operon |  | PASS | 0.5272 | 0.006022 |  | 0.5579 | PASS |
| bngl_library.m18_goodwin |  | PASS | 0.5624 | 0.00394 |  | 0.626 | PASS |
| bngl_library.m19_rm_predator_prey |  | PASS | 0.5471 | 0.004226 |  | 0.5781 | PASS |
| bngl_library.m20_briggs_haldane |  | PASS | 0.5037 | 0.004442 |  | 0.5801 | PASS |
| bngl_library.m22_brusselator |  | PASS | 0.5395 | 0.003826 |  | 0.5857 | PASS |
| bngl_library.m23_mwc |  | PASS | 0.9932 | 1.71 |  | 2.104 | PASS |
| bngl_library.mangan2003_coherentffl_and |  | PASS | 0.5444 | 0.005135 |  | 0.6037 | PASS |
| bngl_library.ms2007_mm_to_gma |  | PASS | 0.5059 | 0.02476 |  | 0.5543 | PASS |
| bngl_library.ozbudak2004_lacoperon_simplified |  | PASS | 0.4297 | 0.003548 |  | 0.5793 | PASS |
| bngl_library.p2011_linear_pathway_mm |  | PASS | 0.5232 | 0.00283 |  | 0.5596 | PASS |
| bngl_library.rosenfeld2002_negativeautoregulation_2d | 2 | DIFF: not reproduced (fresh draw) |  |  |  |  | withheld: correctness DIFF |
| bngl_library.s1987_a1_exponential |  | PASS | 0.5384 | 0.001701 |  | 0.5493 | PASS |
| bngl_library.s1987_a4_logistic |  | PASS | 0.4741 | 0.003622 |  | 0.6468 | PASS |
| bngl_library.s1987_b1_lotka_volterra |  | PASS | 0.4251 | 0.09346 |  | 0.3829 | PASS |
| bngl_library.s1987_b2_linear_chain |  | PASS | 0.4787 | 0.007155 |  | 0.599 | PASS |
| bngl_library.s1987_b3_nonlinear_chain |  | PASS | 0.5109 | 0.00333 |  | 0.5397 | PASS |
| bngl_library.s1987_c1_decay_chain |  | PASS | 0.5178 | 0.005218 |  | 0.6057 | PASS |
| bngl_library.s1987_c2_decay_chain2 |  | PASS | 0.5686 | 0.004981 |  | 0.5296 | PASS |
| bngl_library.s1987_c3_parabolic_pde |  | PASS | 0.5813 | 0.006859 |  | 0.5496 | PASS |
| bngl_library.s1988_monod_chemostat |  | PASS | 0.5447 | 0.003496 |  | 0.51 | PASS |
| bngl_library.selkov1968_glycolyticoscillator |  | PASS | 0.5054 | 0.002807 |  | 0.5989 | PASS |
| bngl_library.v1988b_gma_to_ssystem |  | PASS | 0.4423 | 0.002679 |  | 0.587 | PASS |
| bngl_models.my_models.nf.ba_mma_v1 |  | PASS | 1.219 | 2.545 |  | 3.312 | PASS |
| bngl_models.my_models.nf.blbr_immobilization_simple |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.nf.bsa_v10 |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.nf.bsa_v9 |  | PASS | 1.356 | 0.9515 |  | 1.243 | PASS |
| bngl_models.my_models.nf.demo |  | PASS | 1.051 | 0.05271 |  | 0.5906 | PASS |
| bngl_models.my_models.nf.egfr_oligo_v2 |  | PASS | 1.195 | 1.317 |  | 1.53 | PASS |
| bngl_models.my_models.nf.fcr |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.nf.gene_expr_func_2 |  | PASS | 0.4939 | 4.291 |  | 5.475 | PASS |
| bngl_models.my_models.nf.il7_carmen |  | TIMEOUT (nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.nf.immob_equiv_lig_sites |  | PASS | 1.19 | 4.114 |  | 3.837 | PASS |
| bngl_models.my_models.nf.local_func_bug |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.nf.mm_approx |  | PASS | 0.867 | 0.007208 |  | 0.6714 | PASS |
| bngl_models.my_models.nf.nlbr_v2 |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.nf.oscillator |  | PASS | 0.6452 | 0.4997 |  | 0.7941 | PASS |
| bngl_models.my_models.nf.probsp |  | PASS | 1.035 | 2.836 |  | 3.12 | PASS |
| bngl_models.my_models.nf.rab_01 |  | PASS | 0.8991 | 0.01225 |  | 0.5913 | PASS |
| bngl_models.my_models.nf.rag_ragulator_assembly |  | PASS | 0.5914 | 0.2495 |  | 0.5894 | PASS |
| bngl_models.my_models.nf.rings |  | PASS | 1.194 | 1.128 |  | 1.348 | PASS |
| bngl_models.my_models.nf.rings_v2_bnf_min |  | PASS | 1.022 | 4.689 |  | 4.92 | PASS |
| bngl_models.my_models.nf.simple_model_1 |  | PASS | 1.069 | 0.01625 |  | 0.5996 | PASS |
| bngl_models.my_models.nf.test_8 |  | PASS | 0.3973 | 0.004854 |  | 0.666 | PASS |
| bngl_models.my_models.nf.test_tfun_2 |  | PASS | 0.6202 | 0.3102 |  | 0.5953 | PASS |
| bngl_models.my_models.nf.testtlbr_v2 |  | PASS | 1.241 | 1.749 |  | 1.908 | PASS |
| bngl_models.my_models.nf.tlbr_8 |  | PASS | 0.4727 | 0.3341 |  | 0.5859 | PASS |
| bngl_models.my_models.nf.xlink_v4_1 |  | PASS | 1.157 | 7.867 |  | 8.816 | PASS |
| bngl_models.my_models.nf.zeroorderrxn |  | PASS | 0.5063 | 0.01449 |  | 0.6291 | PASS |
| bngl_models.my_models.ode.ad_3_state_free_expanding_nfs |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.ode.ampk_mtorc1_ulk1_v2 |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.ode.azd8055 |  | PASS | 0.5757 | 0.05261 |  | 0.5935 | PASS |
| bngl_models.my_models.ode.blbr_with_immobilization_2ndtest |  | PASS | 0.4609 | 1.739 |  | 2.025 | PASS |
| bngl_models.my_models.ode.bsa_v4 |  | PASS | 1.137 | 1.473 |  | 1.593 | PASS |
| bngl_models.my_models.ode.bsa_v6 |  | PASS | 1.367 | 3.159 |  | 4.223 | PASS |
| bngl_models.my_models.ode.cd3_cd28_bispecificab_v1 |  | PASS | 1.127 | 3.173 |  | 3.523 | PASS |
| bngl_models.my_models.ode.debug |  | PASS | 0.4386 | 1.826 |  | 2.157 | PASS |
| bngl_models.my_models.ode.debug_v3 |  | PASS | 0.5034 | 0.6327 |  | 0.9976 | PASS |
| bngl_models.my_models.ode.error |  | PASS | 1.062 | 0.091 |  | 0.3777 | PASS |
| bngl_models.my_models.ode.gw80_2 |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.ode.lengthdist |  | PASS | 0.5422 | 0.4275 |  | 0.7505 | PASS |
| bngl_models.my_models.ode.mtorc1_assembly_v3b |  | TIMEOUT (nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.ode.ode_vs_nf_discrepancy |  | PASS | 0.5222 | 0.007497 |  | 0.6573 | PASS |
| bngl_models.my_models.ode.overlap_rules2 |  | PASS | 0.5681 | 0.008186 |  | 0.6657 | PASS |
| bngl_models.my_models.ode.overlapping_rules |  | PASS | 1.048 | 0.5287 |  | 0.8092 | PASS |
| bngl_models.my_models.ode.population_scaling |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.ode.rab_v15.mlrules |  | PASS | 1.451 | 0.7595 |  | 1.019 | PASS |
| bngl_models.my_models.ode.scaffold |  | PASS | 0.437 | 0.05424 |  | 0.6684 | PASS |
| bngl_models.my_models.ode.scaling_example |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.ode.sir_3 |  | PASS | 0.5223 | 0.01631 |  | 0.6659 | PASS |
| bngl_models.my_models.ode.testrings_wsh |  | PASS | 0.5613 | 0.2618 |  | 0.5607 | PASS |
| bngl_models.my_models.ode.them_and_nm |  | PASS | 1.324 | 6.351 |  | 6.38 | PASS |
| bngl_models.my_models.ode.voodoo |  | PASS | 0.4909 | 7.134 |  | 7.629 | PASS |
| curated.creamer_2012 |  | PASS | 4.603 | 0.4762 |  | 2.088 | PASS |
| rulehub.bench_rulehub.example3_fit__patched |  | PASS | 0.9937 | 3.273 |  | 3.234 | PASS |
| rulehub.bench_rulehub.tcr_gen20ind9 |  | PASS | 1.876 | 6.483 |  | 7.49 | PASS |
| rulehub.bench_rulehub.tcr_iter28p4h2 |  | PASS | 1.799 | 7.979 |  | 7.873 | PASS |
| rulehub.bench_rulehub.tcr_iter9p44 |  | PASS | 2.039 | 5.931 |  | 6.968 | PASS |
| rulehub.published.goldstein1980.blbr_heterogeneity_goldstein1980 |  | PASS | 0.5833 | 0.2131 |  | 0.5405 | PASS |
| rulehub.published.macken1982.tlbr_solution_macken1982 |  | PASS | 0.4937 | 0.1165 |  | 0.4031 | PASS |
| rulehub.published.mitra2019.14-receptor-nf.fit_pso.receptor_nf_iter91p28 |  | PASS | 0.5492 | 0.02504 |  | 0.6516 | PASS |
| rulehub.published.mitra2019.26-tcr-sens.fit_ss.fit_edited |  | PASS | 0.6504 | 0.03329 |  | 0.6094 | PASS |
| rulehub.published.mitra2019.30-jobs.fit_ade.jobs_tofit_gen48ind13 |  | PASS | 0.5394 | 6.845 |  | 6.566 | PASS |
| rulehub.published.mitra2019.30-jobs.fit_de.jobs_tofit_gen34ind26 |  | PASS | 0.5116 | 6.75 |  | 6.448 | PASS |
| rulehub.published.mitra2019.30-jobs.fit_pso.jobs_tofit_iter44p17 |  | PASS | 0.511 | 6.021 |  | 6.309 | PASS |
| rulehub.published.mitra2019.30-jobs.jobs_ground |  | PASS | 0.5386 | 13.93 |  | 12.96 | PASS |
| rulehub.published.modelzap.model_zap |  | PASS | 2.486 | 9.1 |  | 9.601 | PASS |
| rulehub.published.posner1995.blbr_rings_posner1995 |  | PASS | 0.5082 | 7.973 |  | 7.338 | PASS |
| rulehub.published.posner2004.blbr_cooperativity_posner2004 |  | PASS | 1.264 | 0.957 |  | 1.163 | PASS |
| rulehub.published.thomas2016.example6_ground_truth |  | PASS | 0.4457 | 0.1326 |  | 0.4143 | PASS |
| rulehub.published.yang2008.tlbr_yang2008 |  | PASS | 0.486 | 0.2063 |  | 0.5021 | PASS |
| rulehub.tutorials.nativetutorials.blbr.blbr |  | PASS | 0.5017 | 1.645 |  | 1.489 | PASS |
| rulemonkey.testing.issue_05_timing_horizon.models.hbf1998_brusselator |  | PASS | 0.4915 | 0.05793 |  | 0.5978 | PASS |
| rulemonkey.testing.issue_05_timing_horizon.models.lipniacki2006 |  | PASS | 0.5009 | 0.03672 |  | 0.5756 | PASS |
| rulemonkey.testing.issue_05_timing_horizon.models.samoilov2005_futilecycle |  | PASS | 0.481 | 0.01008 |  | 0.5338 | PASS |
| rulemonkey.tests.models.corpus.a_plus_a |  | PASS | 0.408 | 0.01393 |  | 0.5145 | PASS |
| rulemonkey.tests.models.corpus.a_plus_a_mixed_1 |  | PASS | 0.4563 | 0.0755 |  | 0.5907 | PASS |
| rulemonkey.tests.models.corpus.a_plus_a_mixed_2 |  | PASS | 0.5228 | 0.003952 |  | 0.5425 | PASS |
| rulemonkey.tests.models.corpus.a_plus_b_rings |  | PASS | 0.6651 | 0.07487 |  | 0.5774 | PASS |
| rulemonkey.tests.models.corpus.anx_noactivity |  | PASS | 0.6024 | 0.1658 |  | 0.4556 | PASS |
| rulemonkey.tests.models.corpus.basictlbr |  | PASS | 1.101 | 0.0151 |  | 0.5426 | PASS |
| rulemonkey.tests.models.corpus.bench_blbr_cooperativity_posner2004 |  | PASS | 1.172 | 0.9629 |  | 1.152 | PASS |
| rulemonkey.tests.models.corpus.bench_blbr_cooperativity_posner2004_rings |  | PASS | 1.129 | 0.8611 |  | 1.068 | PASS |
| rulemonkey.tests.models.corpus.bench_blbr_dembo1978_monovalent_inhibitor |  | PASS | 0.6706 | 2.983 |  | 3.276 | PASS |
| rulemonkey.tests.models.corpus.bench_blbr_heterogeneity_goldstein1980 |  | PASS | 0.5499 | 0.2153 |  | 0.5293 | PASS |
| rulemonkey.tests.models.corpus.bench_blbr_rings_posner1995 |  | PASS | 0.5161 | 8.194 |  | 7.393 | PASS |
| rulemonkey.tests.models.corpus.blbr |  | PASS | 0.5295 | 1.653 |  | 1.451 | PASS |
| rulemonkey.tests.models.corpus.e1 |  | PASS | 0.6146 | 2.878 |  | 3.291 | PASS |
| rulemonkey.tests.models.corpus.e2 |  | PASS | 0.526 | 4.54 |  | 4.678 | PASS |
| rulemonkey.tests.models.corpus.e3 |  | PASS | 0.6141 | 5.862 |  | 5.965 | PASS |
| rulemonkey.tests.models.corpus.e4 |  | PASS | 0.5654 | 7.639 |  | 7.393 | PASS |
| rulemonkey.tests.models.corpus.e5 |  | PASS | 0.7597 | 8.553 |  | 8.557 | PASS |
| rulemonkey.tests.models.corpus.e6 |  | PASS | 0.614 | 10.12 |  | 10.12 | PASS |
| rulemonkey.tests.models.corpus.e7 |  | PASS | 0.6526 | 12.35 |  | 11.21 | PASS |
| rulemonkey.tests.models.corpus.e8 |  | PASS | 0.6334 | 13.25 |  | 13.36 | PASS |
| rulemonkey.tests.models.corpus.e9 |  | PASS | 0.591 | 14.99 |  | 14.6 | PASS |
| rulemonkey.tests.models.corpus.egfr_net |  | PASS | 0.6501 | 2.906 |  | 2.862 | PASS |
| rulemonkey.tests.models.corpus.egfr_nf_iter5p12h10 |  | PASS | 1.356 | 6.723 |  | 5.738 | PASS |
| rulemonkey.tests.models.corpus.example2_fit |  | PASS | 1.22 | 8.199 |  | 7.312 | PASS |
| rulemonkey.tests.models.corpus.example3_fit |  | PASS | 1.197 | 3.304 |  | 3.232 | PASS |
| rulemonkey.tests.models.corpus.fceri_ji |  | PASS | 0.5965 | 8.578 |  | 8.285 | PASS |
| rulemonkey.tests.models.corpus.gene_expr_func |  | PASS | 0.4292 | 0.004023 |  | 0.5467 | PASS |
| rulemonkey.tests.models.corpus.isingspin_localfcn |  | PASS | 0.5137 | 0.3436 |  | 0.5313 | PASS |
| rulemonkey.tests.models.corpus.mlnr |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 50 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| rulemonkey.tests.models.corpus.nfsim_aggregation_gelation |  | PASS | 0.5318 | 1.429 |  | 1.584 | PASS |
| rulemonkey.tests.models.corpus.nfsim_coarse_graining |  | PASS | 0.4757 | 0.01697 |  | 0.5601 | PASS |
| rulemonkey.tests.models.corpus.nfsim_dynamic_compartments |  | PASS | 0.4742 | 0.0161 |  | 0.5609 | PASS |
| rulemonkey.tests.models.corpus.nfsim_hybrid_particle_field |  | PASS | 0.5538 | 0.003453 |  | 0.5286 | PASS |
| rulemonkey.tests.models.corpus.nfsim_ring_closure_polymer |  | PASS | 0.4854 | 0.006747 |  | 0.6173 | PASS |
| rulemonkey.tests.models.corpus.oscsystem |  | PASS | 0.4985 | 0.5795 |  | 0.8994 | PASS |
| rulemonkey.tests.models.corpus.poly |  | PASS | 0.4309 | 0.1953 |  | 0.4638 | PASS |
| rulemonkey.tests.models.corpus.pushpull |  | PASS | 0.6327 | 4.704 |  | 5.121 | PASS |
| rulemonkey.tests.models.corpus.receptor_nf_iter36p0h3 |  | PASS | 0.4574 | 0.02773 |  | 0.5725 | PASS |
| rulemonkey.tests.models.corpus.rm_tlbr |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 50 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| rulemonkey.tests.models.corpus.simple_nfsim |  | PASS | 0.5444 | 0.9918 |  | 1.268 | PASS |
| rulemonkey.tests.models.corpus.st |  | PASS | 0.492 | 0.007376 |  | 0.5289 | PASS |
| rulemonkey.tests.models.corpus.st_multi_1 |  | PASS | 0.5028 | 0.05263 |  | 0.5733 | PASS |
| rulemonkey.tests.models.corpus.st_multi_2 |  | PASS | 0.4906 | 0.1082 |  | 0.3872 | PASS |
| rulemonkey.tests.models.corpus.stiff |  | PASS | 0.4103 | 0.5608 |  | 0.8411 | PASS |
| rulemonkey.tests.models.corpus.t3 |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 50 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| rulemonkey.tests.models.corpus.tcr |  | PASS | 1.808 | 11.21 |  | 10.95 | PASS |
| rulemonkey.tests.models.corpus.tcr_gen20ind9 |  | PASS | 1.842 | 0.7548 |  | 1.283 | PASS |
| rulemonkey.tests.models.corpus.tcr_gen27ind33 |  | PASS | 1.905 | 0.7918 |  | 1.322 | PASS |
| rulemonkey.tests.models.corpus.toy_jim |  | PASS | 0.5585 | 0.1113 |  | 0.3956 | PASS |
| rulemonkey.tests.models.corpus.tutorial_example |  | PASS | 0.6717 | 0.03225 |  | 0.5355 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_addbond_connected |  | PASS | 0.4378 | 0.006694 |  | 0.5326 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_localfcn_multisite |  | PASS | 0.4598 | 0.009932 |  | 0.5221 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_multimol_unimol |  | PASS | 0.5201 | 0.005895 |  | 0.5291 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_shorthand_embed |  | PASS | 0.4729 | 0.008529 |  | 0.5047 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_strict_product_plus |  | PASS | 0.5089 | 0.02472 |  | 0.5341 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_symmetric_rings |  | PASS | 0.5059 | 0.01337 |  | 0.5055 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_synth_degrade_equilibrium |  | PASS | 0.5042 | 0.00837 |  | 0.5169 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_branched_polymer |  | PASS | 0.5532 | 0.02136 |  | 0.5237 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_compound_op_swap |  | PASS | 0.5047 | 0.003686 |  | 0.5324 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_double_state_change |  | PASS | 0.4921 | 0.002171 |  | 0.5222 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_dynamic_rate_zero_obs |  | PASS | 0.4993 | 0.002386 |  | 0.5148 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_fixed_competition |  | PASS | 0.5043 | 0.003372 |  | 0.5265 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_homotrimer_binding |  | PASS | 0.485 | 0.004796 |  | 0.5881 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_multi_pattern_obs |  | PASS | 0.4887 | 0.00594 |  | 0.5138 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_oscillator |  | PASS | 0.5155 | 0.005341 |  | 0.5196 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_pattern_local_fcn |  | PASS | 0.5055 | 0.00667 |  | 0.52 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_ring_break_constraint |  | PASS | 0.5049 | 0.001785 |  | 0.5009 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_seeded_ring |  | PASS | 0.5517 | 0.002848 |  | 0.5464 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_self_dimerize |  | PASS | 0.5404 | 0.002291 |  | 0.5046 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_state_increment_chain |  | PASS | 0.4621 | 0.004175 |  | 0.5199 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_synth_bind_existing |  | PASS | 0.6356 | 0.002925 |  | 0.5713 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_synth_bonded_complex |  | PASS | 0.5079 | 0.003236 |  | 0.5284 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_three_mol_pattern |  | PASS | 0.4575 | 0.004627 |  | 0.5077 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_zero_rate_rule |  | PASS | 0.4491 | 0.002257 |  | 0.5259 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_blbr |  | PASS | 0.5044 | 0.01759 |  | 0.5294 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_bond_wildcards |  | PASS | 0.4719 | 0.004468 |  | 0.512 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_catalytic_unbinding |  | PASS | 0.4894 | 0.004622 |  | 0.5247 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_clamped_species |  | PASS | 0.4982 | 0.001776 |  | 0.4984 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_clamped_species_strict |  | PASS | 0.5318 | 0.004779 |  | 0.5174 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_competitive_binding |  | PASS | 0.45 | 0.004233 |  | 0.5081 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_complex_seed |  | PASS | 0.4427 | 0.005333 |  | 0.5782 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_conditional_rate |  | PASS | 0.5089 | 0.002384 |  | 0.5059 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_continue |  | PASS | 0.5388 | 0.01424 |  | 0.53 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_cooperative_binding |  | PASS | 0.5484 | 0.02935 |  | 0.5271 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_delete_molecules |  | PASS | 0.4958 | 0.002886 |  | 0.5331 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_energy_patterns |  | PASS | 0.4844 | 0.01185 |  | 0.5271 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_functional_rate |  | PASS | 0.4739 | 0.002122 |  | 0.5095 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_local_functions |  | PASS | 0.484 | 0.005534 |  | 0.5173 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_match_once |  | PASS | 0.4482 | 0.003794 |  | 0.5096 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_mm_ratelaw |  | PASS | 0.5007 | 0.002198 |  | 0.5192 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multi_op_rule |  | PASS | 0.5223 | 0.004405 |  | 0.5024 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multi_product |  | PASS | 0.5218 | 0.0035 |  | 0.51 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multi_site_binding |  | PASS | 0.5512 | 0.008076 |  | 0.5083 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multimol_pattern_sym_nonreacting |  | PASS | 0.5435 | 0.007989 |  | 0.4995 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multimol_sym_obs |  | PASS | 0.4783 | 0.1114 |  | 0.3769 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multimol_unimol_unbind_sym |  | PASS | 0.5064 | 0.004745 |  | 0.5097 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multisite_phospho |  | PASS | 0.5719 | 0.1004 |  | 0.3911 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multistate |  | PASS | 0.5353 | 0.00415 |  | 0.5709 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_perturbation |  | PASS | 0.482 | 0.00801 |  | 0.5259 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_population_map |  | PASS | 0.4861 | 0.005741 |  | 0.5078 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_push_pull |  | PASS | 0.4951 | 0.05185 |  | 0.5726 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_receptor_dimerization |  | PASS | 0.5257 | 0.05033 |  | 0.576 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_receptor_heterogeneity |  | PASS | 0.5107 | 0.004698 |  | 0.5017 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_ring_closure |  | PASS | 0.5041 | 0.004784 |  | 0.5472 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_signaling_cascade |  | PASS | 0.5036 | 0.008335 |  | 0.5297 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_species_vs_molecules |  | PASS | 0.5019 | 0.004316 |  | 0.5867 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_state_wildcards |  | PASS | 0.4783 | 0.002827 |  | 0.5239 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_stiff_system |  | PASS | 0.5451 | 0.06104 |  | 0.3344 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_synthesis_degradation |  | PASS | 0.4905 | 0.002035 |  | 0.5065 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_tlbr |  | PASS | 0.5505 | 0.02255 |  | 0.5506 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_total_rate |  | PASS | 0.4981 | 0.003095 |  | 0.5026 | PASS |
| rulemonkey.tests.models.feature_coverage.nf_branching_aggregate |  | PASS | 0.5073 | 0.03391 |  | 0.5191 | PASS |
| rulemonkey.tests.models.feature_coverage.nf_large_multivalent |  | PASS | 0.5068 | 0.01681 |  | 0.5293 | PASS |
| rulemonkey.tests.models.feature_coverage.nf_linear_polymer |  | PASS | 0.6425 | 0.008651 |  | 0.5274 | PASS |
| rulemonkey.tests.models.feature_coverage.ss_branching_aggregate |  | PASS | 0.5005 | 0.3193 |  | 0.5646 | PASS |
| rulemonkey.tests.models.feature_coverage.ss_long_polymer |  | PASS | 0.4768 | 0.2043 |  | 0.4572 | PASS |
| rulemonkey.tests.models.feature_coverage.ss_symmetric_homopoly |  | PASS | 0.4676 | 0.1534 |  | 0.4109 | PASS |
| rulemonkey.tests.models.feature_coverage.ss_tlbr_rings |  | PASS | 0.5467 | 0.1352 |  | 0.3923 | PASS |

Structure not shown on 1 of 227 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

