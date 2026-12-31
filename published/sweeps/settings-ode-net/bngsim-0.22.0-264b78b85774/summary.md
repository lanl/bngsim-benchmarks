## settings-ode-net: BNGsim's ODE settings against its defaults on BNG .net networks

585 of 585 models have a correctness result: BAD_TEST 4, DIFF 2, PASS 578, UNSUPPORTED 1.
Timed: 580.

### backend

BNGsim's default against exprtk, cc, mir: timed on 580 models; it is the fastest on 531 and the fastest or within 10% of it on 576 (99%).
- `exprtk`: timed on 580; time over the default's, geometric mean 1.26 (95% CI 1.24-1.28); failed on 1.
- `cc`: timed on 0 where it is not the default's configuration; ran as the default on 580 (left out); failed on 1.
- `mir`: timed on 580; time over the default's, geometric mean 1.04 (95% CI 1.04-1.05); failed on 1.

Where the default is not within 10% of the fastest:

| model | species | fastest | its time over the default's |
|---|---:|---|---:|
| bngl_models.my_models.ode.bertalanffy | 2 | mir | 0.832 |
| rulehub.examples.biology.bmpsignaling.bmp-signaling | 19 | mir | 0.884 |
| rulehub.examples.biology.stressresponseadaptation.stress-response-adaptation | 4 | mir | 0.895 |
| rulehub.examples.biology.tlr3dsrnasensing.tlr3-dsrna-sensing | 33 | mir | 0.904 |

### linear_solver

BNGsim's default against dense, lapack_dense, klu: timed on 579 models; it is the fastest on 233 and the fastest or within 10% of it on 472 (82%). On 1 more timed model no alternative was timed in a configuration of its own; it is left out.
- `dense`: timed on 92 where it is not the default's configuration; time over the default's, geometric mean 2.02 (95% CI 1.75-2.33); ran as the default on 488 (left out); failed on 1.
- `lapack_dense`: timed on 0; not available in this bngsim build.
- `klu`: timed on 487 where it is not the default's configuration; time over the default's, geometric mean 0.956 (95% CI 0.945-0.966); ran as the default on 92 (left out); **changed the answer on 1**; failed on 1.

Where the default is not within 10% of the fastest:

| model | species | fastest | its time over the default's |
|---|---:|---|---:|
| bngl_models.my_models.ode.fceri_ji_red_3 | 172 | klu | 0.589 |
| rulehub.examples.biology.fgfsignalingpathway.fgf-signaling-pathway | 86 | klu | 0.603 |
| rulehub.published.rulebasedegfrtutorial.rule_based_egfr_tutorial | 106 | klu | 0.611 |
| rulehub.tutorials.motivatingexample.motivating_example | 78 | klu | 0.676 |
| bngl_models.my_models.ode.rab_v5_4 | 36 | klu | 0.707 |
| rulehub.published.lintcr2019.lin_tcr_2019 | 37 | klu | 0.71 |
| bngl_models.my_models.ode.rassosgdp_v3_copy_fit11 | 27 | klu | 0.718 |
| bngl_models.my_models.ode.rassosgdp_v2 | 27 | klu | 0.719 |
| rulehub.examples.biology.bmpsignaling.bmp-signaling | 19 | klu | 0.723 |
| rulehub.examples.biology.vegfangiogenesis.vegf-angiogenesis | 21 | klu | 0.724 |
| rulehub.tutorials.motivatingexamplecbngl.motivating_example_cbngl | 78 | klu | 0.729 |
| rulehub.examples.biology.aktsignaling.akt-signaling | 20 | klu | 0.73 |
| rulehub.tutorials.egfrnetred.egfr_net_red | 40 | klu | 0.731 |
| bngl_models.my_models.ode.repressilator_3 | 15 | klu | 0.731 |
| rulehub.examples.wacky.wackytrafficjamasep.wacky_traffic_jam_asep | 32 | klu | 0.734 |
| bngl_models.my_models.ode.motivating_example_2 | 78 | klu | 0.734 |
| bngl_models.my_models.ode.motivating_example_cbngl_2 | 78 | klu | 0.74 |
| bngl_models.my_models.ode.test2 | 18 | klu | 0.744 |
| rulehub.examples.biology.wntbetacateninsignaling.wnt-beta-catenin-signaling | 32 | klu | 0.748 |
| rulehub.examples.biology.egfrsignalingpathway.egfr-signaling-pathway | 66 | klu | 0.75 |
| bngl_models.my_models.ode.test | 42 | klu | 0.751 |
| rulehub.examples.biology.dnadamagerepair.dna-damage-repair | 18 | klu | 0.752 |
| rulehub.published.mitra2019likelihood.model_ground | 23 | klu | 0.757 |
| bngl_models.my_models.ode.rag_ragulator_assembly_v4 | 15 | klu | 0.757 |
| bngl_models.my_models.ode.scaff_22_ground_1 | 85 | klu | 0.758 |
| rulehub.published.mitra2019.18-mapk.scaff-22_ground | 85 | klu | 0.772 |
| bngl_models.my_models.ode.pattern_counting | 58 | klu | 0.776 |
| rulehub.published.mitra2019.18-mapk.fit_ade.scaff-22_tofit_gen25ind40 | 85 | klu | 0.776 |
| rulehub.published.kocieniewski2012.kocieniewski_2012 | 85 | klu | 0.778 |
| rulehub.published.mitra2019.18-mapk.fit_ss.scaff-22_tofit_iter28p2h5 | 85 | klu | 0.779 |
| rulehub.examples.biology.allostericactivation.allosteric-activation | 19 | klu | 0.779 |
| rulehub.published.mitra2019.18-mapk.fit_pso.scaff-22_tofit_iter17p14 | 85 | klu | 0.783 |
| rulehub.published.mitra2019.18-mapk.fit_de.scaff-22_tofit_gen11ind20 | 85 | klu | 0.788 |
| bngl_models.my_models.ode.harmonicoscillator | 26 | klu | 0.789 |
| bngl_models.my_models.ode.simple_muliligand_model_ss_1 | 62 | klu | 0.794 |
| bngl_models.my_models.ode.after_bunching | 97 | klu | 0.796 |
| bngl_models.my_models.ode.bertalanffy | 2 | klu | 0.802 |
| rulehub.published.mitra2019.15-igf1r.fit_ade.igf1r_fit_all_gen20ind12 | 27 | klu | 0.807 |
| rulehub.published.mitra2019.15-igf1r.fit_ss.igf1r_fit_all_iter6p1h4 | 27 | klu | 0.813 |
| rulehub.examples.biology.bcrsignaling.bcr-signaling | 14 | klu | 0.819 |
| rulehub.examples.biology.complementactivationcascade.complement-activation-cascade | 14 | klu | 0.819 |
| rulehub.published.salazar-cavazos2019.190127_hela | 75 | klu | 0.82 |
| bngl_models.my_models.ode.vaccine_v01 | 30 | klu | 0.822 |
| rulehub.published.mitra2019.15-igf1r.fit_de.igf1r_fit_all_gen19ind47 | 27 | klu | 0.823 |
| bngl_models.my_models.ode.simple_cbngl | 25 | klu | 0.824 |
| bngl_models.my_models.ode.rag_ragulator_assembly_v2 | 15 | klu | 0.826 |
| bngl_models.my_models.ode.sos_with_4_prs_sites | 90 | klu | 0.828 |
| rulehub.examples.biology.bloodcoagulationthrombin.blood-coagulation-thrombin | 15 | klu | 0.829 |
| bngl_models.my_models.ode.sensitivity_1 | 19 | klu | 0.829 |
| rulehub.published.salazar-cavazos2019.190127_cho_egfr_best-fit | 75 | klu | 0.832 |
| bngl_models.my_models.ode.harmonicoscillator_redo_v1__patched | 27 | klu | 0.836 |
| bngl_models.my_models.ode.person_v1 | 30 | klu | 0.836 |
| rulehub.examples.biology.erknucleartranslocation.erk-nuclear-translocation | 13 | klu | 0.837 |
| rulehub.published.vilar2002c.vilar_2002c | 12 | klu | 0.84 |
| rulehub.published.harmon2017.antigen_pulses_harmon2017 | 23 | klu | 0.841 |
| bngl_models.my_models.ode.df3_assembly_surface | 13 | klu | 0.845 |
| rulehub.published.salazar-cavazos2019.190127_cho_egfr_epigen | 75 | klu | 0.85 |
| rulehub.examples.biology.hedgehogsignalingpathway.hedgehog-signaling-pathway | 14 | klu | 0.85 |
| rulehub.examples.biology.mtorc2signaling.mtorc2-signaling | 15 | klu | 0.856 |
| rulehub.examples.biology.bistabletoggleswitch.bistable-toggle-switch | 12 | klu | 0.858 |
| rulehub.published.vilar2002b.vilar_2002b | 10 | klu | 0.86 |
| rulehub.examples.biology.autophagyregulation.autophagy-regulation | 11 | klu | 0.861 |
| rulehub.tutorials.nativetutorials.visualize.visualize | 15 | klu | 0.861 |
| bngl_models.my_models.ode.example | 19 | klu | 0.862 |
| bngl_models.my_models.ode.rab_v3 | 11 | klu | 0.863 |
| rulehub.published.mitra2019rab.rab_mon1ccz1_ox | 38 | klu | 0.864 |
| rulehub.examples.biology.gpcrdesensitizationarrestin.gpcr-desensitization-arrestin | 14 | klu | 0.864 |
| rulehub.examples.biology.circadianoscillator.circadian-oscillator | 9 | klu | 0.865 |
| rulehub.examples.genetics.geneticbistabilityenergy.genetic_bistability_energy | 12 | klu | 0.865 |
| rulehub.published.mitra2019rab.rab_wt | 38 | klu | 0.869 |
| rulehub.published.mitra2019.06-degranulation.fit_de.model_tofit_gen212ind104 | 23 | klu | 0.869 |
| bngl_models.my_models.ode.nsrr_no | 21 | klu | 0.87 |
| rulehub.examples.biology.stressresponseadaptation.stress-response-adaptation | 4 | klu | 0.871 |
| bngl_models.my_models.ode.rab_endosome_dynamics | 15 | klu | 0.871 |
| bngl_models.my_models.ode.egfr_net_red_1 | 40 | klu | 0.872 |
| rulehub.examples.biology.retinoicacidsignaling.retinoic-acid-signaling | 8 | klu | 0.872 |
| bngl_models.my_models.ode.models_c_smallest | 16 | klu | 0.872 |
| rulehub.examples.biology.chemotaxissignaltransduction.chemotaxis-signal-transduction | 13 | klu | 0.874 |
| rulehub.examples.biology.repressilatoroscillator.repressilator-oscillator | 12 | klu | 0.875 |
| bngl_models.my_models.ode.inhibitors_1 | 13 | klu | 0.876 |
| bngl_models.my_models.ode.eff_val_v4 | 15 | klu | 0.878 |
| rulehub.examples.biology.cd40signaling.cd40-signaling | 14 | klu | 0.88 |
| bngl_models.my_models.ode.binding_dnp_bsa | 17 | klu | 0.881 |
| bngl_models.my_models.ode.atg_activation_v2 | 14 | klu | 0.881 |
| rulehub.published.mitra2019rab.rab_rab5_ox | 38 | klu | 0.884 |
| rulehub.examples.biology.cellcyclecheckpoint.cell-cycle-checkpoint | 20 | klu | 0.885 |
| bngl_models.my_models.ode.flu_dynamics_v1 | 14 | klu | 0.886 |
| rulehub.tutorials.example1.example1 | 14 | klu | 0.889 |
| bngl_models.my_models.ode.v600e_braf_v1 | 11 | klu | 0.89 |
| bngl_models.my_models.ode.rasraf_cbngl_ebngl_v3 | 12 | klu | 0.891 |
| bngl_models.my_models.ode.model | 23 | klu | 0.891 |
| rulehub.examples.biology.plateletactivation.platelet-activation | 10 | klu | 0.891 |
| bngl_models.my_models.ode.ras_wt_in_vitro | 13 | klu | 0.895 |
| bngl_models.my_models.ode.before_scaling | 31 | klu | 0.897 |
| rulehub.published.salazar-cavazos2019.190127_mcf10a | 75 | klu | 0.897 |
| bngl_models.my_models.ode.eff_val | 10 | klu | 0.898 |
| rulehub.published.pybionetgen.tests.simpleaddactions.simple_addactions | 7 | klu | 0.9 |
| bngl_models.my_models.ode.actcells_v11b | 11 | klu | 0.901 |
| bngl_models.my_models.ode.raf_dimerization_only_v1 | 12 | klu | 0.902 |
| rulehub.examples.biology.ampksignaling.ampk-signaling | 11 | klu | 0.902 |
| bngl_models.my_models.ode.test_fixed_1 | 12 | klu | 0.903 |
| bngl_models.my_models.ode.residence_time | 10 | klu | 0.904 |
| rulehub.tutorials.nativetutorials.organelletransport.organelle_transport | 11 | klu | 0.906 |
| bngl_models.my_models.ode.hiv_v1 | 11 | klu | 0.907 |
| rulehub.published.hlavacek2001.kinetic_proofreading_hlavacek2001 | 9 | klu | 0.907 |
| rulehub.examples.biology.caspaseactivationloop.caspase-activation-loop | 11 | klu | 0.909 |
| bngl_models.my_models.ode.mwc | 22 | klu | 0.909 |

### jacobian

BNGsim's default against fd: timed on 577 models; it is the fastest on 358 and the fastest or within 10% of it on 572 (99%). On 3 more timed models no alternative was timed in a configuration of its own; they are left out.
- `fd`: timed on 577 where it is not the default's configuration; time over the default's, geometric mean 1.14 (95% CI 1.1-1.18); ran as the default on 1 (left out); **changed the answer on 2**; failed on 1.

Where the default is not within 10% of the fastest:

| model | species | fastest | its time over the default's |
|---|---:|---|---:|
| bngl_models.my_models.ode.bertalanffy | 2 | fd | 0.801 |
| rulehub.examples.biology.stressresponseadaptation.stress-response-adaptation | 4 | fd | 0.872 |
| bngl_models.my_models.ode.rassosgdp_v3_copy_fit11 | 27 | fd | 0.874 |
| rulehub.published.mitra2019.15-igf1r.fit_de.igf1r_fit_all_gen19ind47 | 27 | fd | 0.883 |
| bngl_models.my_models.ode.actcells_v11b | 11 | fd | 0.902 |

### klu_ordering

BNGsim's default against klu_amd, klu_colamd: timed on 579 models; it is the fastest on 158 and the fastest or within 10% of it on 467 (81%). On 1 more timed model no alternative was timed in a configuration of its own; it is left out.
- `klu_amd`: timed on 579; time over the default's, geometric mean 0.96 (95% CI 0.951-0.969); **changed the answer on 1**; failed on 1.
- `klu_colamd`: timed on 579; time over the default's, geometric mean 1.07 (95% CI 1.04-1.09); **changed the answer on 1**; failed on 1.

Where the default is not within 10% of the fastest:

| model | species | fastest | its time over the default's |
|---|---:|---|---:|
| bngl_models.my_models.ode.fceri_ji_red_3 | 172 | klu_amd | 0.598 |
| rulehub.published.rulebasedegfrtutorial.rule_based_egfr_tutorial | 106 | klu_amd | 0.608 |
| rulehub.examples.biology.fgfsignalingpathway.fgf-signaling-pathway | 86 | klu_amd | 0.623 |
| rulehub.tutorials.motivatingexample.motivating_example | 78 | klu_amd | 0.672 |
| rulehub.tutorials.egfrnetred.egfr_net_red | 40 | klu_amd | 0.702 |
| bngl_models.my_models.ode.rassosgdp_v3_copy_fit11 | 27 | klu_amd | 0.702 |
| bngl_models.my_models.ode.rab_v5_4 | 36 | klu_amd | 0.703 |
| rulehub.published.lintcr2019.lin_tcr_2019 | 37 | klu_amd | 0.71 |
| rulehub.examples.biology.vegfangiogenesis.vegf-angiogenesis | 21 | klu_amd | 0.713 |
| rulehub.examples.biology.aktsignaling.akt-signaling | 20 | klu_amd | 0.72 |
| bngl_models.my_models.ode.rassosgdp_v2 | 27 | klu_amd | 0.722 |
| rulehub.examples.biology.bmpsignaling.bmp-signaling | 19 | klu_amd | 0.723 |
| rulehub.examples.biology.dnadamagerepair.dna-damage-repair | 18 | klu_colamd | 0.726 |
| bngl_models.my_models.ode.person_v1 | 30 | klu_colamd | 0.727 |
| bngl_models.my_models.ode.test2 | 18 | klu_amd | 0.727 |
| bngl_models.my_models.ode.motivating_example_cbngl_2 | 78 | klu_amd | 0.73 |
| rulehub.examples.wacky.wackytrafficjamasep.wacky_traffic_jam_asep | 32 | klu_colamd | 0.731 |
| bngl_models.my_models.ode.test | 42 | klu_amd | 0.738 |
| bngl_models.my_models.ode.repressilator_3 | 15 | klu_amd | 0.739 |
| rulehub.examples.biology.wntbetacateninsignaling.wnt-beta-catenin-signaling | 32 | klu_amd | 0.739 |
| rulehub.tutorials.motivatingexamplecbngl.motivating_example_cbngl | 78 | klu_amd | 0.74 |
| rulehub.published.mitra2019.18-mapk.fit_ss.scaff-22_tofit_iter28p2h5 | 85 | klu_amd | 0.744 |
| bngl_models.my_models.ode.motivating_example_2 | 78 | klu_amd | 0.745 |
| rulehub.examples.biology.egfrsignalingpathway.egfr-signaling-pathway | 66 | klu_amd | 0.749 |
| bngl_models.my_models.ode.egfr_net_red_1 | 40 | klu_amd | 0.755 |
| bngl_models.my_models.ode.scaff_22_ground_1 | 85 | klu_amd | 0.761 |
| rulehub.published.mitra2019.18-mapk.fit_ade.scaff-22_tofit_gen25ind40 | 85 | klu_amd | 0.764 |
| bngl_models.my_models.ode.rag_ragulator_assembly_v4 | 15 | klu_colamd | 0.765 |
| bngl_models.my_models.ode.pattern_counting | 58 | klu_amd | 0.766 |
| rulehub.published.mitra2019.18-mapk.scaff-22_ground | 85 | klu_amd | 0.768 |
| rulehub.published.kocieniewski2012.kocieniewski_2012 | 85 | klu_amd | 0.77 |
| rulehub.examples.biology.allostericactivation.allosteric-activation | 19 | klu_amd | 0.771 |
| bngl_models.my_models.ode.simple_muliligand_model_ss_1 | 62 | klu_amd | 0.775 |
| rulehub.published.mitra2019.18-mapk.fit_pso.scaff-22_tofit_iter17p14 | 85 | klu_amd | 0.776 |
| bngl_models.my_models.ode.harmonicoscillator | 26 | klu_amd | 0.78 |
| rulehub.published.mitra2019.18-mapk.fit_de.scaff-22_tofit_gen11ind20 | 85 | klu_amd | 0.787 |
| bngl_models.my_models.ode.bertalanffy | 2 | klu_colamd | 0.792 |
| bngl_models.my_models.ode.kp | 38 | klu_amd | 0.799 |
| rulehub.published.mitra2019.15-igf1r.fit_ade.igf1r_fit_all_gen20ind12 | 27 | klu_amd | 0.801 |
| bngl_models.my_models.ode.sos_with_4_prs_sites | 90 | klu_amd | 0.805 |
| rulehub.published.mitra2019.15-igf1r.fit_ss.igf1r_fit_all_iter6p1h4 | 27 | klu_amd | 0.809 |
| rulehub.published.salazar-cavazos2019.190127_cho_egfr_best-fit | 75 | klu_amd | 0.809 |
| rulehub.examples.biology.complementactivationcascade.complement-activation-cascade | 14 | klu_colamd | 0.813 |
| bngl_models.my_models.ode.rab_v3 | 11 | klu_colamd | 0.818 |
| rulehub.published.mitra2019.15-igf1r.fit_de.igf1r_fit_all_gen19ind47 | 27 | klu_amd | 0.819 |
| rulehub.examples.biology.bcrsignaling.bcr-signaling | 14 | klu_amd | 0.819 |
| bngl_models.my_models.ode.simple_cbngl | 25 | klu_amd | 0.82 |
| rulehub.published.mitra2019likelihood.model_ground | 23 | klu_amd | 0.822 |
| bngl_models.my_models.ode.sensitivity_1 | 19 | klu_amd | 0.827 |
| bngl_models.my_models.ode.rag_ragulator_assembly_v2 | 15 | klu_amd | 0.827 |
| bngl_models.my_models.ode.harmonicoscillator_redo_v1__patched | 27 | klu_amd | 0.827 |
| rulehub.published.vilar2002c.vilar_2002c | 12 | klu_amd | 0.827 |
| rulehub.examples.biology.bloodcoagulationthrombin.blood-coagulation-thrombin | 15 | klu_amd | 0.83 |
| rulehub.published.harmon2017.antigen_pulses_harmon2017 | 23 | klu_amd | 0.831 |
| rulehub.examples.biology.erknucleartranslocation.erk-nuclear-translocation | 13 | klu_amd | 0.837 |
| rulehub.published.vilar2002b.vilar_2002b | 10 | klu_colamd | 0.842 |
| rulehub.examples.biology.hedgehogsignalingpathway.hedgehog-signaling-pathway | 14 | klu_amd | 0.844 |
| rulehub.tutorials.nativetutorials.visualize.visualize | 15 | klu_amd | 0.85 |
| rulehub.published.mitra2019rab.rab_wt | 38 | klu_amd | 0.851 |
| rulehub.examples.biology.stressresponseadaptation.stress-response-adaptation | 4 | klu_amd | 0.853 |
| bngl_models.my_models.ode.example | 19 | klu_amd | 0.853 |
| bngl_models.my_models.ode.after_bunching | 97 | klu_amd | 0.853 |
| bngl_models.my_models.ode.df3_assembly_surface | 13 | klu_amd | 0.854 |
| rulehub.examples.biology.bistabletoggleswitch.bistable-toggle-switch | 12 | klu_amd | 0.859 |
| rulehub.examples.biology.autophagyregulation.autophagy-regulation | 11 | klu_amd | 0.859 |
| rulehub.examples.biology.mtorc2signaling.mtorc2-signaling | 15 | klu_amd | 0.86 |
| rulehub.examples.biology.gpcrdesensitizationarrestin.gpcr-desensitization-arrestin | 14 | klu_amd | 0.861 |
| rulehub.published.salazar-cavazos2019.190127_cho_egfr_epigen | 75 | klu_amd | 0.862 |
| rulehub.published.mitra2019rab.rab_mon1ccz1_ox | 38 | klu_amd | 0.863 |
| rulehub.examples.biology.circadianoscillator.circadian-oscillator | 9 | klu_amd | 0.865 |
| rulehub.examples.genetics.geneticbistabilityenergy.genetic_bistability_energy | 12 | klu_amd | 0.866 |
| rulehub.published.salazar-cavazos2019.190127_mcf10a | 75 | klu_amd | 0.867 |
| rulehub.published.mitra2019rab.rab_rab5_ox | 38 | klu_amd | 0.867 |
| bngl_models.my_models.ode.models_c_smallest | 16 | klu_amd | 0.867 |
| rulehub.examples.biology.repressilatoroscillator.repressilator-oscillator | 12 | klu_colamd | 0.867 |
| bngl_models.my_models.ode.nsrr_no | 21 | klu_amd | 0.868 |
| bngl_models.my_models.ode.rab_endosome_dynamics | 15 | klu_amd | 0.872 |
| bngl_models.my_models.ode.eff_val_v4 | 15 | klu_amd | 0.872 |
| rulehub.published.mitra2019.06-degranulation.fit_de.model_tofit_gen212ind104 | 23 | klu_amd | 0.873 |
| rulehub.examples.biology.retinoicacidsignaling.retinoic-acid-signaling | 8 | klu_colamd | 0.873 |
| bngl_models.my_models.ode.binding_dnp_bsa | 17 | klu_amd | 0.875 |
| bngl_models.my_models.ode.actcells_v11b | 11 | klu_colamd | 0.877 |
| bngl_models.my_models.ode.inhibitors_1 | 13 | klu_amd | 0.878 |
| rulehub.examples.biology.cd40signaling.cd40-signaling | 14 | klu_amd | 0.878 |
| rulehub.examples.biology.chemotaxissignaltransduction.chemotaxis-signal-transduction | 13 | klu_amd | 0.88 |
| rulehub.examples.biology.cellcyclecheckpoint.cell-cycle-checkpoint | 20 | klu_amd | 0.883 |
| bngl_models.my_models.ode.atg_activation_v2 | 14 | klu_amd | 0.884 |
| rulehub.tutorials.example1.example1 | 14 | klu_amd | 0.884 |
| rulehub.examples.biology.glioblastomaegfrviiisignaling.glioblastoma-egfrviii-signaling | 10 | klu_colamd | 0.884 |
| bngl_models.my_models.ode.flu_dynamics_v1 | 14 | klu_amd | 0.885 |
| bngl_models.my_models.ode.model | 23 | klu_amd | 0.886 |
| rulehub.examples.biology.nfkbfeedback.nfkb-feedback | 7 | klu_amd | 0.89 |
| rulehub.examples.biology.plateletactivation.platelet-activation | 10 | klu_colamd | 0.891 |
| bngl_models.my_models.ode.v600e_braf_v1 | 11 | klu_amd | 0.891 |
| rulehub.published.salazar-cavazos2019.190127_hela | 75 | klu_amd | 0.893 |
| bngl_models.my_models.ode.ras_wt_in_vitro | 13 | klu_amd | 0.893 |
| bngl_models.my_models.ode.before_scaling | 31 | klu_amd | 0.893 |
| rulehub.tutorials.nativetutorials.organelletransport.organelle_transport | 11 | klu_amd | 0.894 |
| bngl_models.my_models.ode.simple1 | 14 | klu_colamd | 0.895 |
| bngl_models.my_models.ode.eff_val | 10 | klu_amd | 0.896 |
| rulehub.published.pybionetgen.core.model.model | 23 | klu_amd | 0.897 |
| rulehub.examples.biology.ampksignaling.ampk-signaling | 11 | klu_colamd | 0.897 |
| bngl_models.my_models.ode.rasraf_cbngl_ebngl_v3 | 12 | klu_amd | 0.898 |
| rulehub.published.salazar-cavazos2019.190127_hmec | 75 | klu_amd | 0.898 |
| bngl_models.my_models.ode.test_fixed_1 | 12 | klu_amd | 0.899 |
| rulehub.tutorials.nativetutorials.organelletransportstruct.organelle_transport_struct | 11 | klu_amd | 0.9 |
| bngl_models.my_models.ode.atg_update_mtorc1_assembly_v1 | 14 | klu_amd | 0.901 |
| rulehub.examples.biology.il1bsignaling.il1b-signaling | 12 | klu_colamd | 0.904 |
| rulehub.published.pybionetgen.tests.simpleaddactions.simple_addactions | 7 | klu_amd | 0.905 |
| bngl_models.my_models.ode.residence_time | 10 | klu_amd | 0.905 |
| rulehub.examples.biology.caspaseactivationloop.caspase-activation-loop | 11 | klu_colamd | 0.908 |
| rulehub.examples.biology.oxidativestressresponse.oxidative-stress-response | 8 | klu_amd | 0.908 |

Structure not shown on 9 of 585 rows (the model's structure record missing, not current or not a PASS: `structure_outcome`).

