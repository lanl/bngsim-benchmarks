## settings-ode-net: BNGsim's ODE settings against its defaults on BNG .net networks

585 of 585 models have a correctness result: BAD_TEST 13, DIFF 3, PASS 568, UNSUPPORTED 1.
Timed: 571.

### backend

BNGsim's default against exprtk, cc, mir: timed on 571 models; it is the fastest on 499 and the fastest or within 10% of it on 564 (99%).
- `exprtk`: timed on 571; time over the default's, geometric mean 1.32 (95% CI 1.29-1.34); failed on 1.
- `cc`: timed on 0 where it is not the default's configuration; ran as the default on 571 (left out); failed on 1.
- `mir`: timed on 571; time over the default's, geometric mean 1.05 (95% CI 1.04-1.05); failed on 1.

Where the default is not within 10% of the fastest:

| model | species | fastest | its time over the default's |
|---|---:|---|---:|
| rulehub.examples.synbio.synbiologicgatesenzymatic.synbio_logic_gates_enzymatic | 7 | exprtk | 0.832 |
| bngl_models.my_models.ode.harmonicoscillator_redo_v1__patched | 27 | mir | 0.857 |
| rulehub.examples.wacky.wackyblackhole.wacky_black_hole | 2 | exprtk | 0.871 |
| bngl_models.my_models.ode.l_plus_r_v3b | 96 | mir | 0.902 |
| bngl_models.my_models.ode.meyer | 39 | mir | 0.906 |
| bngl_models.my_models.ode.junk | 30 | mir | 0.907 |
| rulehub.published.pybionetgen.core.model.model | 23 | mir | 0.908 |

### linear_solver

BNGsim's default against dense, lapack_dense, klu: timed on 569 models; it is the fastest on 250 and the fastest or within 10% of it on 449 (79%). On 2 more timed models no alternative was timed in a configuration of its own; they are left out.
- `dense`: timed on 89 where it is not the default's configuration; time over the default's, geometric mean 2.11 (95% CI 1.83-2.43); ran as the default on 482 (left out); failed on 1.
- `lapack_dense`: timed on 0; not available in this bngsim build.
- `klu`: timed on 480 where it is not the default's configuration; time over the default's, geometric mean 0.952 (95% CI 0.941-0.963); ran as the default on 89 (left out); **changed the answer on 2**; failed on 1.

Where the default is not within 10% of the fastest:

| model | species | fastest | its time over the default's |
|---|---:|---|---:|
| bngl_models.my_models.ode.fceri_ji_red_3 | 172 | klu | 0.578 |
| rulehub.examples.ml.nnxor.nn_xor | 15 | klu | 0.582 |
| rulehub.examples.biology.fgfsignalingpathway.fgf-signaling-pathway | 86 | klu | 0.598 |
| rulehub.published.rulebasedegfrtutorial.rule_based_egfr_tutorial | 106 | klu | 0.618 |
| bngl_models.my_models.ode.person_v1 | 30 | klu | 0.645 |
| rulehub.tutorials.motivatingexample.motivating_example | 78 | klu | 0.672 |
| rulehub.examples.biology.egfrsignalingpathway.egfr-signaling-pathway | 66 | klu | 0.681 |
| rulehub.examples.biology.vegfangiogenesis.vegf-angiogenesis | 21 | klu | 0.692 |
| rulehub.examples.biology.aktsignaling.akt-signaling | 20 | klu | 0.711 |
| bngl_models.my_models.ode.test2 | 18 | klu | 0.716 |
| rulehub.tutorials.motivatingexamplecbngl.motivating_example_cbngl | 78 | klu | 0.719 |
| bngl_models.my_models.ode.motivating_example_cbngl_2 | 78 | klu | 0.726 |
| bngl_models.my_models.ode.motivating_example_2 | 78 | klu | 0.73 |
| rulehub.examples.biology.bmpsignaling.bmp-signaling | 19 | klu | 0.735 |
| bngl_models.my_models.ode.harmonicoscillator | 26 | klu | 0.745 |
| rulehub.published.mitra2019.18-mapk.fit_ss.scaff-22_tofit_iter28p2h5 | 85 | klu | 0.746 |
| rulehub.published.mitra2019.18-mapk.fit_ade.scaff-22_tofit_gen25ind40 | 85 | klu | 0.746 |
| rulehub.examples.biology.dnadamagerepair.dna-damage-repair | 18 | klu | 0.748 |
| bngl_models.my_models.ode.egfr_net_red_1 | 40 | klu | 0.751 |
| rulehub.examples.wacky.wackytrafficjamasep.wacky_traffic_jam_asep | 32 | klu | 0.758 |
| bngl_models.my_models.ode.repressilator_3 | 15 | klu | 0.761 |
| bngl_models.my_models.ode.italymodel_v7 | 29 | klu | 0.762 |
| rulehub.published.mitra2019.18-mapk.fit_de.scaff-22_tofit_gen11ind20 | 85 | klu | 0.765 |
| bngl_models.my_models.ode.simple_muliligand_model_ss_1 | 62 | klu | 0.77 |
| bngl_models.my_models.ode.df3_assembly_surface | 13 | klu | 0.771 |
| rulehub.examples.biology.allostericactivation.allosteric-activation | 19 | klu | 0.775 |
| rulehub.published.mitra2019rab.rab_wt | 38 | klu | 0.779 |
| bngl_models.my_models.ode.rassosgdp_v2 | 27 | klu | 0.782 |
| rulehub.published.mitra2019.18-mapk.fit_pso.scaff-22_tofit_iter17p14 | 85 | klu | 0.782 |
| bngl_models.my_models.ode.after_bunching | 97 | klu | 0.783 |
| bngl_models.my_models.ode.mi_2nd_demo_v2b | 21 | klu | 0.786 |
| bngl_models.my_models.ode.scaff_22_ground_1 | 85 | klu | 0.788 |
| bngl_models.my_models.ode.test | 42 | klu | 0.792 |
| rulehub.published.mitra2019.15-igf1r.fit_ss.igf1r_fit_all_iter6p1h4 | 27 | klu | 0.794 |
| bngl_models.my_models.ode.rag_ragulator_assembly_v2 | 15 | klu | 0.797 |
| rulehub.published.kocieniewski2012.kocieniewski_2012 | 85 | klu | 0.797 |
| bngl_models.my_models.ode.pbpk_v2 | 7 | klu | 0.797 |
| rulehub.published.mitra2019.18-mapk.scaff-22_ground | 85 | klu | 0.799 |
| rulehub.examples.biology.erknucleartranslocation.erk-nuclear-translocation | 13 | klu | 0.8 |
| rulehub.published.mitra2019.15-igf1r.fit_de.igf1r_fit_all_gen19ind47 | 27 | klu | 0.802 |
| bngl_models.my_models.ode.mi_2nd_demo_v1 | 19 | klu | 0.803 |
| rulehub.examples.biology.bcrsignaling.bcr-signaling | 14 | klu | 0.804 |
| rulehub.published.lintcr2019.lin_tcr_2019 | 37 | klu | 0.804 |
| rulehub.examples.biology.complementactivationcascade.complement-activation-cascade | 14 | klu | 0.806 |
| bngl_models.my_models.ode.harmonicoscillator_redo_v1__patched | 27 | klu | 0.806 |
| rulehub.published.mitra2019.15-igf1r.fit_pso.igf1r_fit_all_iter16p0 | 27 | klu | 0.81 |
| bngl_models.my_models.ode.rag_ragulator_assembly_v4 | 15 | klu | 0.816 |
| rulehub.examples.biology.cd40signaling.cd40-signaling | 14 | klu | 0.816 |
| bngl_models.my_models.ode.simple_cbngl | 25 | klu | 0.816 |
| bngl_models.my_models.ode.sensitivity_1 | 19 | klu | 0.819 |
| rulehub.examples.biology.bloodcoagulationthrombin.blood-coagulation-thrombin | 15 | klu | 0.819 |
| bngl_models.my_models.ode.nsrr_no | 21 | klu | 0.822 |
| bngl_models.my_models.ode.cam_kras4b_pi3k_v5 | 45 | klu | 0.824 |
| rulehub.examples.biology.hedgehogsignalingpathway.hedgehog-signaling-pathway | 14 | klu | 0.826 |
| bngl_models.my_models.ode.pattern_counting | 58 | klu | 0.831 |
| bngl_models.my_models.ode.dimer_phos2 | 16 | klu | 0.832 |
| bngl_models.my_models.ode.junk | 30 | klu | 0.834 |
| rulehub.examples.biology.cellcyclecheckpoint.cell-cycle-checkpoint | 20 | klu | 0.834 |
| rulehub.examples.biology.repressilatoroscillator.repressilator-oscillator | 12 | klu | 0.834 |
| rulehub.published.vilar2002c.vilar_2002c | 12 | klu | 0.837 |
| bngl_models.my_models.ode.sos_with_4_prs_sites | 90 | klu | 0.837 |
| rulehub.examples.biology.mtorc2signaling.mtorc2-signaling | 15 | klu | 0.837 |
| rulehub.tutorials.nativetutorials.visualize.visualize | 15 | klu | 0.839 |
| rulehub.examples.genetics.geneticbistabilityenergy.genetic_bistability_energy | 12 | klu | 0.839 |
| rulehub.examples.biology.chemotaxissignaltransduction.chemotaxis-signal-transduction | 13 | klu | 0.842 |
| rulehub.examples.biology.gpcrdesensitizationarrestin.gpcr-desensitization-arrestin | 14 | klu | 0.843 |
| bngl_models.my_models.ode.binding_dnp_bsa | 17 | klu | 0.843 |
| rulehub.examples.biology.wntbetacateninsignaling.wnt-beta-catenin-signaling | 32 | klu | 0.846 |
| bngl_models.my_models.ode.test_6 | 12 | klu | 0.85 |
| bngl_models.my_models.ode.eff_val_v4 | 15 | klu | 0.85 |
| rulehub.examples.biology.autophagyregulation.autophagy-regulation | 11 | klu | 0.851 |
| rulehub.published.mitra2019rab.rab_rab5_ox | 38 | klu | 0.853 |
| rulehub.examples.synbio.synbiologicgatesenzymatic.synbio_logic_gates_enzymatic | 7 | klu | 0.853 |
| bngl_models.my_models.ode.flu_dynamics_v1 | 14 | klu | 0.854 |
| bngl_models.my_models.ode.inhibitors_1 | 13 | klu | 0.856 |
| rulehub.examples.biology.bistabletoggleswitch.bistable-toggle-switch | 12 | klu | 0.858 |
| rulehub.examples.biology.circadianoscillator.circadian-oscillator | 9 | klu | 0.859 |
| rulehub.published.mitra2019rab.rab_mon1ccz1_ox | 38 | klu | 0.859 |
| bngl_models.my_models.ode.kp | 38 | klu | 0.861 |
| rulehub.tutorials.egfrnetred.egfr_net_red | 40 | klu | 0.861 |
| bngl_models.my_models.ode.example | 19 | klu | 0.861 |
| bngl_models.my_models.ode.models_c_smallest | 16 | klu | 0.862 |
| rulehub.examples.biology.dnamethylationdynamics.dna-methylation-dynamics | 7 | klu | 0.863 |
| rulehub.tutorials.example1.example1 | 14 | klu | 0.869 |
| rulehub.published.mitra2019.15-igf1r.fit_ade.igf1r_fit_all_gen20ind12 | 27 | klu | 0.872 |
| rulehub.published.vilar2002b.vilar_2002b | 10 | klu | 0.873 |
| rulehub.examples.biology.calcineurinnfatpathway.calcineurin-nfat-pathway | 11 | klu | 0.873 |
| bngl_models.my_models.ode.ras_wt_in_vitro | 13 | klu | 0.874 |
| rulehub.published.mitra2019.06-degranulation.fit_de.model_tofit_gen212ind104 | 23 | klu | 0.875 |
| bngl_models.my_models.ode.raf_dimerization_only_v1 | 12 | klu | 0.875 |
| bngl_models.my_models.ode.rasraf_cbngl_ebngl_v3 | 12 | klu | 0.877 |
| bngl_models.my_models.ode.rab_v3 | 11 | klu | 0.877 |
| rulehub.tutorials.nativetutorials.organelletransport.organelle_transport | 11 | klu | 0.879 |
| rulehub.published.pybionetgen.tests.errnofrees.errnofrees | 7 | klu | 0.881 |
| rulehub.examples.biology.ampksignaling.ampk-signaling | 11 | klu | 0.885 |
| bngl_models.my_models.ode.ige_v3_it_works | 63 | klu | 0.885 |
| rulehub.published.salazar-cavazos2019.190127_mcf10a | 75 | klu | 0.886 |
| rulehub.examples.biology.ire1axbp1erstress.ire1a-xbp1-er-stress | 10 | klu | 0.886 |
| bngl_models.my_models.ode.residence_time | 10 | klu | 0.888 |
| rulehub.examples.biology.rhogtpaseactincytoskeleton.rho-gtpase-actin-cytoskeleton | 10 | klu | 0.888 |
| rulehub.published.mitra2019likelihood.model_ground | 23 | klu | 0.891 |
| bngl_models.my_models.ode.vaccine_v01 | 30 | klu | 0.891 |
| rulehub.examples.biology.plateletactivation.platelet-activation | 10 | klu | 0.891 |
| rulehub.published.salazar-cavazos2019.190127_cho_egfr_best-fit | 75 | klu | 0.891 |
| rulehub.examples.biology.caspaseactivationloop.caspase-activation-loop | 11 | klu | 0.892 |
| rulehub.tutorials.nativetutorials.organelletransportstruct.organelle_transport_struct | 11 | klu | 0.892 |
| bngl_models.my_models.ode.atg_update_mtorc1_assembly_v1 | 14 | klu | 0.896 |
| bngl_models.my_models.ode.simple1 | 14 | klu | 0.896 |
| bngl_models.my_models.ode.check_scaling | 10 | klu | 0.897 |
| rulehub.published.hlavacek2001.kinetic_proofreading_hlavacek2001 | 9 | klu | 0.897 |
| rulehub.published.pybionetgen.core.model.model | 23 | klu | 0.898 |
| rulehub.examples.biology.synapticplasticityltp.synaptic-plasticity-ltp | 10 | klu | 0.9 |
| bngl_models.my_models.ode.ras_module | 12 | klu | 0.9 |
| bngl_models.my_models.ode.test_fixed_1 | 12 | klu | 0.901 |
| bngl_models.my_models.ode.model_step1_v1 | 10 | klu | 0.903 |
| bngl_models.my_models.ode.eff_val | 10 | klu | 0.904 |
| rulehub.examples.biology.tnfinducedapoptosis.tnf-induced-apoptosis | 10 | klu | 0.904 |
| rulehub.published.salazar-cavazos2019.190127_cho_egfr_epigen | 75 | klu | 0.904 |
| bngl_models.my_models.ode.lr_binding | 10 | klu | 0.905 |
| bngl_models.my_models.ode.haugh2b | 12 | klu | 0.906 |

### jacobian

BNGsim's default against fd: timed on 565 models; it is the fastest on 372 and the fastest or within 10% of it on 560 (99%). On 6 more timed models no alternative was timed in a configuration of its own; they are left out.
- `fd`: timed on 565 where it is not the default's configuration; time over the default's, geometric mean 1.14 (95% CI 1.11-1.17); ran as the default on 5 (left out); **changed the answer on 1**; failed on 1.

Where the default is not within 10% of the fastest:

| model | species | fastest | its time over the default's |
|---|---:|---|---:|
| rulehub.examples.ml.nnxor.nn_xor | 15 | fd | 0.689 |
| rulehub.published.pybionetgen.core.model.model | 23 | fd | 0.867 |
| bngl_models.my_models.ode.italymodel_v7 | 29 | fd | 0.872 |
| rulehub.examples.synbio.synbiologicgatesenzymatic.synbio_logic_gates_enzymatic | 7 | fd | 0.895 |
| bngl_models.my_models.ode.lv_1 | 2 | fd | 0.908 |

### klu_ordering

klu_amd, klu_colamd: not available in this bngsim build, so no comparison (the variants are recorded as unavailable).

Structure not shown on 18 of 585 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

