## bngsim-nfsim: BNGsim's NFsim (nf_reject) vs standalone NFsim, as BioNetGen runs it: network-free on BNG-XML

227 of 227 models have a correctness result: DIFF 1, EXCEPTION 1, PASS 206, REFERENCE_FAILED 6, TIMEOUT 13.
DIFF attributions by the sweep's checks: not_reproduced 1.
Timed where both agreed: 206 models.
- nfsim/nf_reject own solve per trajectory (start-up left out), geometric mean 1.92 (95% CI 1.74-2.11; 206 models)
- nfsim/nf_reject per trajectory, nfsim a fresh process each (start-up included), geometric mean 16.4 (95% CI 12.4-21.8; 206 models)

| model | species | finding | nf_reject pre-sim s | nf_reject solve s per trajectory | nfsim pre-sim s | nfsim solve s per trajectory | timing |
|---|---:|---|---:|---:|---:|---:|---|
| bngl_library.dn2015b_michaelis_menten |  | PASS | 0.4418 | 0.007186 |  | 0.6322 | PASS |
| bngl_library.gardner2000 |  | PASS | 0.4733 | 0.006176 |  | 0.6627 | PASS |
| bngl_library.hbf1998_semiconductor_exciton |  | PASS | 0.6624 | 0.06354 |  | 0.6228 | PASS |
| bngl_library.i1988_metabolic_pathway |  | PASS | 0.5925 | 0.07159 |  | 0.6497 | PASS |
| bngl_library.krishna2006 |  | PASS | 0.482 | 0.2106 |  | 0.5537 | PASS |
| bngl_library.m01_exp_decay |  | PASS | 0.4502 | 0.001158 |  | 0.6444 | PASS |
| bngl_library.m02_logistic |  | PASS | 0.5122 | 0.002154 |  | 0.593 | PASS |
| bngl_library.m03_lotka_volterra |  | PASS | 0.4721 | 0.004022 |  | 0.5832 | PASS |
| bngl_library.m04_mass_action_branch |  | PASS | 0.4774 | 0.002267 |  | 0.6624 | PASS |
| bngl_library.m06_feedback |  | PASS | 0.4942 | 0.005832 |  | 0.6819 | PASS |
| bngl_library.m08_bertalanffy |  | PASS | 0.5225 | 0.204 |  | 0.4765 | PASS |
| bngl_library.m09_a_plus_b_to_c |  | PASS | 0.6568 | 0.003358 |  | 0.6545 | PASS |
| bngl_library.m11_monod_chemostat |  | PASS | 0.5177 | 0.08401 |  | 0.6295 | PASS |
| bngl_library.m12_toy_mass_action |  | PASS | 0.4254 | 0.003987 |  | 0.6005 | PASS |
| bngl_library.m14_michaelis_menten_prod_deg |  | PASS | 0.4951 | 0.005028 |  | 0.6517 | PASS |
| bngl_library.m15_tryptophan_operon |  | PASS | 0.5528 | 0.006685 |  | 0.5779 | PASS |
| bngl_library.m18_goodwin |  | PASS | 0.5173 | 0.00438 |  | 0.6737 | PASS |
| bngl_library.m19_rm_predator_prey |  | PASS | 0.507 | 0.003909 |  | 0.6306 | PASS |
| bngl_library.m20_briggs_haldane |  | PASS | 0.5029 | 0.004719 |  | 0.5705 | PASS |
| bngl_library.m22_brusselator |  | PASS | 0.5018 | 0.003575 |  | 0.6004 | PASS |
| bngl_library.m23_mwc |  | PASS | 1.102 | 1.723 |  | 2.082 | PASS |
| bngl_library.mangan2003_coherentffl_and |  | PASS | 0.5686 | 0.004879 |  | 0.6503 | PASS |
| bngl_library.ms2007_mm_to_gma |  | PASS | 0.5059 | 0.02458 |  | 0.5684 | PASS |
| bngl_library.ozbudak2004_lacoperon_simplified |  | PASS | 0.3879 | 0.003778 |  | 0.6552 | PASS |
| bngl_library.p2011_linear_pathway_mm |  | PASS | 0.4796 | 0.003539 |  | 0.662 | PASS |
| bngl_library.rosenfeld2002_negativeautoregulation_2d | 2 | DIFF: not reproduced (fresh draw) |  |  |  |  | withheld: correctness DIFF |
| bngl_library.s1987_a1_exponential |  | PASS | 0.5073 | 0.001664 |  | 0.6479 | PASS |
| bngl_library.s1987_a4_logistic |  | PASS | 0.6457 | 0.003538 |  | 0.6916 | PASS |
| bngl_library.s1987_b1_lotka_volterra |  | PASS | 0.4715 | 0.09295 |  | 0.391 | PASS |
| bngl_library.s1987_b2_linear_chain |  | PASS | 0.5471 | 0.008742 |  | 0.6862 | PASS |
| bngl_library.s1987_b3_nonlinear_chain |  | PASS | 0.4426 | 0.003801 |  | 0.6065 | PASS |
| bngl_library.s1987_c1_decay_chain |  | PASS | 0.515 | 0.006033 |  | 0.5667 | PASS |
| bngl_library.s1987_c2_decay_chain2 |  | PASS | 0.5737 | 0.004829 |  | 0.5998 | PASS |
| bngl_library.s1987_c3_parabolic_pde |  | PASS | 0.6352 | 0.007129 |  | 0.5771 | PASS |
| bngl_library.s1988_monod_chemostat |  | PASS | 0.4735 | 0.004116 |  | 0.6658 | PASS |
| bngl_library.selkov1968_glycolyticoscillator |  | PASS | 0.6732 | 0.003063 |  | 0.6611 | PASS |
| bngl_library.v1988b_gma_to_ssystem |  | PASS | 0.4208 | 0.003353 |  | 0.6368 | PASS |
| bngl_models.my_models.nf.ba_mma_v1 |  | PASS | 1.17 | 2.505 |  | 3.355 | PASS |
| bngl_models.my_models.nf.blbr_immobilization_simple |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.nf.bsa_v10 |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.nf.bsa_v9 |  | PASS | 1.368 | 0.9657 |  | 1.237 | PASS |
| bngl_models.my_models.nf.demo |  | PASS | 1.033 | 0.05294 |  | 0.5898 | PASS |
| bngl_models.my_models.nf.egfr_oligo_v2 |  | PASS | 1.145 | 1.369 |  | 1.631 | PASS |
| bngl_models.my_models.nf.fcr |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.nf.gene_expr_func_2 |  | PASS | 0.4928 | 4.12 |  | 5.404 | PASS |
| bngl_models.my_models.nf.il7_carmen |  | PASS | 0.5055 | 8.592 |  | 9.631 | PASS |
| bngl_models.my_models.nf.immob_equiv_lig_sites |  | REFERENCE_FAILED (nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.nf.local_func_bug |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.nf.mm_approx |  | PASS | 0.9634 | 0.006434 |  | 0.5698 | PASS |
| bngl_models.my_models.nf.nlbr_v2 |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.nf.oscillator |  | PASS | 0.5841 | 0.5099 |  | 0.9409 | PASS |
| bngl_models.my_models.nf.probsp |  | PASS | 0.9958 | 2.891 |  | 3.177 | PASS |
| bngl_models.my_models.nf.rab_01 |  | PASS | 0.8622 | 0.01008 |  | 0.5307 | PASS |
| bngl_models.my_models.nf.rag_ragulator_assembly |  | PASS | 0.5881 | 0.2493 |  | 0.5881 | PASS |
| bngl_models.my_models.nf.rings |  | PASS | 1.056 | 1.128 |  | 1.359 | PASS |
| bngl_models.my_models.nf.rings_v2_bnf_min |  | PASS | 1.185 | 5.064 |  | 4.876 | PASS |
| bngl_models.my_models.nf.simple_model_1 |  | PASS | 1.008 | 0.01774 |  | 0.5282 | PASS |
| bngl_models.my_models.nf.test_8 |  | PASS | 0.4606 | 0.004467 |  | 0.6104 | PASS |
| bngl_models.my_models.nf.test_tfun_2 |  | PASS | 0.5424 | 0.2926 |  | 0.5941 | PASS |
| bngl_models.my_models.nf.testtlbr_v2 |  | PASS | 1.19 | 1.771 |  | 2.61 | PASS |
| bngl_models.my_models.nf.tlbr_8 |  | PASS | 0.5257 | 0.3318 |  | 0.9176 | PASS |
| bngl_models.my_models.nf.xlink_v4_1 |  | EXCEPTION (nf_reject: SimulationError: NFsim initialization failed: NfsimSimulator: Failed to load XML file: /tmp/wish/bench-job-dtc0xpye/xml.) |  |  |  |  | withheld: correctness EXCEPTION |
| bngl_models.my_models.nf.zeroorderrxn |  | PASS | 0.4621 | 0.01412 |  | 0.57 | PASS |
| bngl_models.my_models.ode.ad_3_state_free_expanding_nfs |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.ode.ampk_mtorc1_ulk1_v2 |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.ode.azd8055 |  | PASS | 0.4958 | 0.05215 |  | 0.5816 | PASS |
| bngl_models.my_models.ode.blbr_with_immobilization_2ndtest |  | PASS | 0.5786 | 1.822 |  | 2.093 | PASS |
| bngl_models.my_models.ode.bsa_v4 |  | REFERENCE_FAILED (nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.bsa_v6 |  | PASS | 1.378 | 3.904 |  | 4.16 | PASS |
| bngl_models.my_models.ode.cd3_cd28_bispecificab_v1 |  | REFERENCE_FAILED (nfsim: RuntimeError: BNG2.pl/NFsim failed: ABORT: /tmp/wish/bench-job-7vf7kcgg/nfsim/nfsim/bngpath/bin/NFsim -xml ./model_nfp0.) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| bngl_models.my_models.ode.debug |  | PASS | 0.5905 | 1.839 |  | 2.156 | PASS |
| bngl_models.my_models.ode.debug_v3 |  | PASS | 0.4441 | 0.6322 |  | 1.046 | PASS |
| bngl_models.my_models.ode.error |  | PASS | 1.045 | 0.09156 |  | 0.3643 | PASS |
| bngl_models.my_models.ode.gw80_2 |  | PASS | 1.024 | 9.6 |  | 9.647 | PASS |
| bngl_models.my_models.ode.lengthdist |  | PASS | 0.5954 | 0.4217 |  | 0.7572 | PASS |
| bngl_models.my_models.ode.mtorc1_assembly_v3b |  | TIMEOUT (nf_reject: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.ode.ode_vs_nf_discrepancy |  | PASS | 0.4738 | 0.006481 |  | 0.5832 | PASS |
| bngl_models.my_models.ode.overlap_rules2 |  | PASS | 0.4746 | 0.00766 |  | 0.6181 | PASS |
| bngl_models.my_models.ode.overlapping_rules |  | PASS | 1.035 | 0.5308 |  | 0.7981 | PASS |
| bngl_models.my_models.ode.population_scaling |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.ode.rab_v15.mlrules |  | PASS | 1.253 | 0.7567 |  | 1.033 | PASS |
| bngl_models.my_models.ode.scaffold |  | PASS | 0.5127 | 0.04999 |  | 0.5591 | PASS |
| bngl_models.my_models.ode.scaling_example |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 100 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| bngl_models.my_models.ode.sir_3 |  | PASS | 0.4754 | 0.01246 |  | 0.5261 | PASS |
| bngl_models.my_models.ode.testrings_wsh |  | PASS | 0.566 | 0.2647 |  | 0.5593 | PASS |
| bngl_models.my_models.ode.them_and_nm |  | PASS | 1.263 | 6.83 |  | 6.496 | PASS |
| bngl_models.my_models.ode.voodoo |  | PASS | 0.5202 | 6.978 |  | 7.852 | PASS |
| curated.creamer_2012 |  | PASS | 4.579 | 0.4554 |  | 2.069 | PASS |
| rulehub.bench_rulehub.example3_fit__patched |  | PASS | 1.122 | 3.17 |  | 4.371 | PASS |
| rulehub.bench_rulehub.tcr_gen20ind9 |  | PASS | 1.812 | 7.29 |  | 7.366 | PASS |
| rulehub.bench_rulehub.tcr_iter28p4h2 |  | PASS | 1.813 | 7.793 |  | 7.874 | PASS |
| rulehub.bench_rulehub.tcr_iter9p44 |  | PASS | 1.802 | 6.809 |  | 6.8 | PASS |
| rulehub.published.goldstein1980.blbr_heterogeneity_goldstein1980 |  | PASS | 0.7139 | 0.2141 |  | 0.5829 | PASS |
| rulehub.published.macken1982.tlbr_solution_macken1982 |  | PASS | 0.6078 | 0.1161 |  | 0.4219 | PASS |
| rulehub.published.mitra2019.14-receptor-nf.fit_pso.receptor_nf_iter91p28 |  | PASS | 0.5433 | 0.02604 |  | 0.5451 | PASS |
| rulehub.published.mitra2019.26-tcr-sens.fit_ss.fit_edited |  | PASS | 0.708 | 0.03262 |  | 0.6152 | PASS |
| rulehub.published.mitra2019.30-jobs.fit_ade.jobs_tofit_gen48ind13 |  | PASS | 0.6232 | 6.256 |  | 17.89 | PASS |
| rulehub.published.mitra2019.30-jobs.fit_de.jobs_tofit_gen34ind26 |  | PASS | 0.5735 | 6.202 |  | 17.79 | PASS |
| rulehub.published.mitra2019.30-jobs.fit_pso.jobs_tofit_iter44p17 |  | PASS | 0.4638 | 5.959 |  | 17.61 | PASS |
| rulehub.published.mitra2019.30-jobs.jobs_ground |  | REFERENCE_FAILED (nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 50)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.modelzap.model_zap |  | REFERENCE_FAILED (nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 50)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulehub.published.posner1995.blbr_rings_posner1995 |  | PASS | 0.523 | 7.873 |  | 7.387 | PASS |
| rulehub.published.posner2004.blbr_cooperativity_posner2004 |  | PASS | 1.134 | 0.9551 |  | 1.161 | PASS |
| rulehub.published.thomas2016.example6_ground_truth |  | PASS | 0.5381 | 0.1327 |  | 0.3963 | PASS |
| rulehub.published.yang2008.tlbr_yang2008 |  | PASS | 0.5617 | 0.2088 |  | 0.4986 | PASS |
| rulehub.tutorials.nativetutorials.blbr.blbr |  | PASS | 0.4689 | 1.646 |  | 1.712 | PASS |
| rulemonkey.testing.issue_05_timing_horizon.models.hbf1998_brusselator |  | PASS | 0.4095 | 0.05906 |  | 0.6129 | PASS |
| rulemonkey.testing.issue_05_timing_horizon.models.lipniacki2006 |  | PASS | 0.5091 | 0.03922 |  | 0.6073 | PASS |
| rulemonkey.testing.issue_05_timing_horizon.models.samoilov2005_futilecycle |  | PASS | 0.4842 | 0.01051 |  | 0.5569 | PASS |
| rulemonkey.tests.models.corpus.a_plus_a |  | PASS | 0.5038 | 0.01504 |  | 0.5417 | PASS |
| rulemonkey.tests.models.corpus.a_plus_a_mixed_1 |  | PASS | 0.5108 | 0.07423 |  | 0.5978 | PASS |
| rulemonkey.tests.models.corpus.a_plus_a_mixed_2 |  | PASS | 0.5578 | 0.003797 |  | 0.5178 | PASS |
| rulemonkey.tests.models.corpus.a_plus_b_rings |  | PASS | 0.5189 | 0.07711 |  | 0.5831 | PASS |
| rulemonkey.tests.models.corpus.anx_noactivity |  | PASS | 0.6401 | 0.1688 |  | 0.5359 | PASS |
| rulemonkey.tests.models.corpus.basictlbr |  | PASS | 1.058 | 0.0135 |  | 0.5395 | PASS |
| rulemonkey.tests.models.corpus.bench_blbr_cooperativity_posner2004 |  | PASS | 1.105 | 0.9419 |  | 1.167 | PASS |
| rulemonkey.tests.models.corpus.bench_blbr_cooperativity_posner2004_rings |  | PASS | 1.068 | 0.8611 |  | 1.073 | PASS |
| rulemonkey.tests.models.corpus.bench_blbr_dembo1978_monovalent_inhibitor |  | PASS | 0.5101 | 2.933 |  | 3.518 | PASS |
| rulemonkey.tests.models.corpus.bench_blbr_heterogeneity_goldstein1980 |  | PASS | 0.68 | 0.2204 |  | 0.5902 | PASS |
| rulemonkey.tests.models.corpus.bench_blbr_rings_posner1995 |  | PASS | 0.5913 | 8.341 |  | 7.576 | PASS |
| rulemonkey.tests.models.corpus.blbr |  | PASS | 0.5599 | 1.684 |  | 1.688 | PASS |
| rulemonkey.tests.models.corpus.e1 |  | PASS | 0.525 | 2.801 |  | 3.316 | PASS |
| rulemonkey.tests.models.corpus.e2 |  | PASS | 0.5804 | 4.643 |  | 4.699 | PASS |
| rulemonkey.tests.models.corpus.e3 |  | PASS | 0.596 | 6.073 |  | 5.96 | PASS |
| rulemonkey.tests.models.corpus.e4 |  | PASS | 0.6408 | 7.956 |  | 7.318 | PASS |
| rulemonkey.tests.models.corpus.e5 |  | PASS | 0.6501 | 8.843 |  | 8.63 | PASS |
| rulemonkey.tests.models.corpus.e6 |  | PASS | 0.6411 | 10.97 |  | 10.01 | PASS |
| rulemonkey.tests.models.corpus.e7 |  | PASS | 0.7134 | 12.44 |  | 11.37 | PASS |
| rulemonkey.tests.models.corpus.e8 |  | PASS | 0.8623 | 14.19 |  | 12.7 | PASS |
| rulemonkey.tests.models.corpus.e9 |  | PASS | 0.6875 | 15.97 |  | 14.44 | PASS |
| rulemonkey.tests.models.corpus.egfr_net |  | PASS | 0.5875 | 2.808 |  | 3.553 | PASS |
| rulemonkey.tests.models.corpus.egfr_nf_iter5p12h10 |  | PASS | 1.24 | 6.726 |  | 5.688 | PASS |
| rulemonkey.tests.models.corpus.example2_fit |  | PASS | 1.218 | 8.489 |  | 7.065 | PASS |
| rulemonkey.tests.models.corpus.example3_fit |  | PASS | 1.23 | 3.192 |  | 4.349 | PASS |
| rulemonkey.tests.models.corpus.fceri_ji |  | PASS | 0.6189 | 8.876 |  | 9.497 | PASS |
| rulemonkey.tests.models.corpus.gene_expr_func |  | PASS | 0.4005 | 0.003193 |  | 0.5324 | PASS |
| rulemonkey.tests.models.corpus.isingspin_localfcn |  | PASS | 0.5682 | 0.3289 |  | 0.732 | PASS |
| rulemonkey.tests.models.corpus.mlnr |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 50 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| rulemonkey.tests.models.corpus.nfsim_aggregation_gelation |  | REFERENCE_FAILED (nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 50)) |  |  |  |  | withheld: correctness REFERENCE_FAILED |
| rulemonkey.tests.models.corpus.nfsim_coarse_graining |  | PASS | 0.5107 | 0.01408 |  | 0.5428 | PASS |
| rulemonkey.tests.models.corpus.nfsim_dynamic_compartments |  | PASS | 0.5243 | 0.01296 |  | 0.5127 | PASS |
| rulemonkey.tests.models.corpus.nfsim_hybrid_particle_field |  | PASS | 0.4547 | 0.002313 |  | 0.5285 | PASS |
| rulemonkey.tests.models.corpus.nfsim_ring_closure_polymer |  | PASS | 0.556 | 0.004936 |  | 0.5199 | PASS |
| rulemonkey.tests.models.corpus.oscsystem |  | PASS | 0.63 | 0.5846 |  | 0.8885 | PASS |
| rulemonkey.tests.models.corpus.poly |  | PASS | 0.5045 | 0.1942 |  | 0.7585 | PASS |
| rulemonkey.tests.models.corpus.pushpull |  | PASS | 0.5353 | 4.813 |  | 5.199 | PASS |
| rulemonkey.tests.models.corpus.receptor_nf_iter36p0h3 |  | PASS | 0.574 | 0.0273 |  | 0.5637 | PASS |
| rulemonkey.tests.models.corpus.rm_tlbr |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 50 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| rulemonkey.tests.models.corpus.simple_nfsim |  | PASS | 0.5199 | 1.023 |  | 1.347 | PASS |
| rulemonkey.tests.models.corpus.st |  | PASS | 0.5421 | 0.007626 |  | 0.546 | PASS |
| rulemonkey.tests.models.corpus.st_multi_1 |  | PASS | 0.516 | 0.05358 |  | 0.5724 | PASS |
| rulemonkey.tests.models.corpus.st_multi_2 |  | PASS | 0.4741 | 0.1076 |  | 0.3976 | PASS |
| rulemonkey.tests.models.corpus.stiff |  | PASS | 0.476 | 0.5546 |  | 0.8503 | PASS |
| rulemonkey.tests.models.corpus.t3 |  | TIMEOUT (nf_reject, nfsim: TIMEOUT: no result within the 1200 s per-engine budget (stopped in: ensemble of 50 (nf_reject))) |  |  |  |  | withheld: correctness TIMEOUT |
| rulemonkey.tests.models.corpus.tcr |  | PASS | 1.8 | 9.879 |  | 11.03 | PASS |
| rulemonkey.tests.models.corpus.tcr_gen20ind9 |  | PASS | 1.824 | 0.7514 |  | 1.291 | PASS |
| rulemonkey.tests.models.corpus.tcr_gen27ind33 |  | PASS | 1.911 | 0.7902 |  | 1.315 | PASS |
| rulemonkey.tests.models.corpus.toy_jim |  | PASS | 0.7107 | 0.1139 |  | 0.4307 | PASS |
| rulemonkey.tests.models.corpus.tutorial_example |  | PASS | 0.5652 | 0.03124 |  | 0.5534 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_addbond_connected |  | PASS | 0.5236 | 0.006084 |  | 0.5202 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_localfcn_multisite |  | PASS | 0.5401 | 0.009799 |  | 0.5333 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_multimol_unimol |  | PASS | 0.5705 | 0.007408 |  | 0.5943 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_shorthand_embed |  | PASS | 0.504 | 0.01147 |  | 0.6109 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_strict_product_plus |  | PASS | 0.5727 | 0.02376 |  | 0.5537 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_symmetric_rings |  | PASS | 0.5371 | 0.0151 |  | 0.6202 | PASS |
| rulemonkey.tests.models.feature_coverage.combo_synth_degrade_equilibrium |  | PASS | 0.5461 | 0.008969 |  | 0.6127 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_branched_polymer |  | PASS | 0.4587 | 0.01782 |  | 0.5303 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_compound_op_swap |  | PASS | 0.5185 | 0.003035 |  | 0.5044 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_double_state_change |  | PASS | 0.4993 | 0.001967 |  | 0.5196 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_dynamic_rate_zero_obs |  | PASS | 0.5114 | 0.002503 |  | 0.6124 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_fixed_competition |  | PASS | 0.6423 | 0.002987 |  | 0.6187 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_homotrimer_binding |  | PASS | 0.5171 | 0.004703 |  | 0.5427 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_multi_pattern_obs |  | PASS | 0.5121 | 0.005251 |  | 0.5831 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_oscillator |  | PASS | 0.4818 | 0.005123 |  | 0.5441 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_pattern_local_fcn |  | PASS | 0.4683 | 0.005866 |  | 0.4998 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_ring_break_constraint |  | PASS | 0.3994 | 0.00234 |  | 0.5549 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_seeded_ring |  | PASS | 0.6315 | 0.00327 |  | 0.6417 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_self_dimerize |  | PASS | 0.5517 | 0.002828 |  | 0.568 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_state_increment_chain |  | PASS | 0.5459 | 0.003994 |  | 0.5158 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_synth_bind_existing |  | PASS | 0.5369 | 0.00205 |  | 0.4977 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_synth_bonded_complex |  | PASS | 0.5035 | 0.002867 |  | 0.5159 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_three_mol_pattern |  | PASS | 0.5646 | 0.004846 |  | 0.5769 | PASS |
| rulemonkey.tests.models.feature_coverage.edg_zero_rate_rule |  | PASS | 0.4613 | 0.002509 |  | 0.5961 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_blbr |  | PASS | 0.5105 | 0.02045 |  | 0.5443 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_bond_wildcards |  | PASS | 0.5348 | 0.006527 |  | 0.6691 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_catalytic_unbinding |  | PASS | 0.5997 | 0.004278 |  | 0.5532 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_clamped_species |  | PASS | 0.5044 | 0.00142 |  | 0.5249 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_clamped_species_strict |  | PASS | 0.4074 | 0.004273 |  | 0.5428 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_competitive_binding |  | PASS | 0.508 | 0.003824 |  | 0.5248 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_complex_seed |  | PASS | 0.4226 | 0.0055 |  | 0.5089 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_conditional_rate |  | PASS | 0.6285 | 0.002177 |  | 0.517 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_continue |  | PASS | 0.5482 | 0.01518 |  | 0.5185 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_cooperative_binding |  | PASS | 0.6703 | 0.02868 |  | 0.5428 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_delete_molecules |  | PASS | 0.495 | 0.002658 |  | 0.5268 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_energy_patterns |  | PASS | 0.5652 | 0.01223 |  | 0.5729 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_functional_rate |  | PASS | 0.4525 | 0.002418 |  | 0.5814 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_local_functions |  | PASS | 0.5462 | 0.004908 |  | 0.5347 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_match_once |  | PASS | 0.5099 | 0.003426 |  | 0.5274 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_mm_ratelaw |  | PASS | 0.5017 | 0.002004 |  | 0.5599 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multi_op_rule |  | PASS | 0.5478 | 0.004322 |  | 0.6217 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multi_product |  | PASS | 0.4853 | 0.003495 |  | 0.5198 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multi_site_binding |  | PASS | 0.548 | 0.01079 |  | 0.5661 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multimol_pattern_sym_nonreacting |  | PASS | 0.4122 | 0.01099 |  | 0.5158 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multimol_sym_obs |  | PASS | 0.5666 | 0.1181 |  | 0.4391 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multimol_unimol_unbind_sym |  | PASS | 0.5957 | 0.004743 |  | 0.5981 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multisite_phospho |  | PASS | 0.6123 | 0.1032 |  | 0.3934 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_multistate |  | PASS | 0.4955 | 0.003856 |  | 0.5039 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_perturbation |  | PASS | 0.5004 | 0.008469 |  | 0.5058 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_population_map |  | PASS | 0.4347 | 0.005755 |  | 0.5118 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_push_pull |  | PASS | 0.5277 | 0.05599 |  | 0.5899 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_receptor_dimerization |  | PASS | 0.5517 | 0.05503 |  | 0.5868 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_receptor_heterogeneity |  | PASS | 0.5155 | 0.004548 |  | 0.547 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_ring_closure |  | PASS | 0.5387 | 0.005276 |  | 0.5863 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_signaling_cascade |  | PASS | 0.5457 | 0.008251 |  | 0.5276 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_species_vs_molecules |  | PASS | 0.5102 | 0.003605 |  | 0.5511 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_state_wildcards |  | PASS | 0.552 | 0.002059 |  | 0.5281 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_stiff_system |  | PASS | 0.5556 | 0.09114 |  | 0.6163 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_synthesis_degradation |  | PASS | 0.4595 | 0.001757 |  | 0.5253 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_tlbr |  | PASS | 0.5497 | 0.02025 |  | 0.5133 | PASS |
| rulemonkey.tests.models.feature_coverage.ft_total_rate |  | PASS | 0.4301 | 0.003091 |  | 0.547 | PASS |
| rulemonkey.tests.models.feature_coverage.nf_branching_aggregate |  | PASS | 0.433 | 0.03243 |  | 0.5386 | PASS |
| rulemonkey.tests.models.feature_coverage.nf_large_multivalent |  | PASS | 0.4645 | 0.01549 |  | 0.5151 | PASS |
| rulemonkey.tests.models.feature_coverage.nf_linear_polymer |  | PASS | 0.5085 | 0.008098 |  | 0.5077 | PASS |
| rulemonkey.tests.models.feature_coverage.ss_branching_aggregate |  | PASS | 0.4786 | 0.3335 |  | 1.035 | PASS |
| rulemonkey.tests.models.feature_coverage.ss_long_polymer |  | PASS | 0.4538 | 0.2041 |  | 0.4806 | PASS |
| rulemonkey.tests.models.feature_coverage.ss_symmetric_homopoly |  | PASS | 0.4121 | 0.158 |  | 0.422 | PASS |
| rulemonkey.tests.models.feature_coverage.ss_tlbr_rings |  | PASS | 0.4607 | 0.139 |  | 0.6581 | PASS |

Structure not shown on 1 of 227 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

