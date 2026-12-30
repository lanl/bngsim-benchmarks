# Parameter sharding: bngsim 0.21.0 (9396728b2e36)

BNGsim's `compute_all_sensitivities` partitions one forward-sensitivity solve into parameter chunks, integrates each on a clone of the model and stitches the tensors. Each configuration is checked against the coupled serial solve (the correctness oracle) and timed against it; the plain solve is the floor every shard repeats. This is a BNGsim-only study, not a core suite.

- BNGsim: 0.21.0, build 9396728b2e36
- Timing node: Intel(R) Xeon(R) CPU E5-2695 v4 @ 2.10GHz | x86_64 | Linux
- Published: 2026-12-25 09:21 UTC
- Jobs: 16 (8 correctness, 8 timing) on 6 problems; 42 shard configurations
- Shard grid: requested workers [1, 2, 3, 4, 5, 6], `chunk_size = ceil(N_p/requested)`, `n_workers = n_chunks`; duplicate configurations are measured once with their requested counts as aliases

`serial` is the coupled forward-sensitivity solve, `base` the same solve without sensitivities, and `band` is serial minus base. Wall and CPU are medians over the interleaved rounds; CPU includes every worker thread. A configuration is timed only where its stitched tensor reproduced the serial tensor; speedup is serial wall over the configuration's wall.

**Wall-clock and CPU time of parameter sharding where it pays** (members with a wall-clock speedup of at least 1.5× on two or more workers)

![Wall-clock and CPU time of parameter sharding where it pays](../figures/benefit.svg)

**Speedup and parallel efficiency of parameter sharding** (every member)

![Speedup and parallel efficiency of parameter sharding](../figures/speedup.svg)

## Best wall configuration per member

| problem | setting | chunks | chunk size | workers | serial s | best wall s | CPU s | speedup |
|---|---|--:|--:|--:|--:|--:|--:|--:|
| nfkb_reduced_onoff_jaruszewiczblonska2023 | auto | 3 | 5 | 3 | 0.04091 | 0.03263 | 0.06630 | 1.3× |
| igf1r_ligand_binding_erickson2019 | auto | 3 | 4 | 3 | 0.02917 | 0.01878 | 0.03656 | 1.6× |
| igf1r_ligand_binding_erickson2019 | fitted | 2 | 4 | 2 | 0.01567 | 0.01369 | 0.02235 | 1.1× |
| multisite_egfr_phosphorylation_salazarcavazos2020 | auto | 6 | 4 | 6 | 0.3275 | 0.1641 | 0.6887 | 2.0× |
| multisite_egfr_phosphorylation_salazarcavazos2020 | fitted | 1 | 6 | 1 | 0.1511 | 0.08963 | 0.08918 | 1.7× |
| shp2_regulation_and_function_barua2007 | auto | 6 | 4 | 6 | 0.2041 | 0.09271 | 0.3902 | 2.2× |
| cell_cycle_oscillator_lang2024 | auto | 6 | 27 | 6 | 8.617 | 1.962 | 10.45 | 4.4× |
| combinatorial_egfr_signaling_blinov2006 | auto | 6 | 8 | 6 | 5.771 | 1.787 | 8.561 | 3.2× |

## Every shard configuration

`requested` lists every worker count that maps to the measured `(chunk_size, chunks)`; `best` marks the fastest configuration of its member and setting.

| problem | setting | requested | chunk size | chunks | workers | wall s | CPU s | speedup | best | correctness |
|---|---|--:|--:|--:|--:|--:|--:|--:|---|---|
| nfkb_reduced_onoff_jaruszewiczblonska2023 | auto | 1 | 13 | 1 | 1 | 0.04205 | 0.04169 | 0.97× |  | PASS |
| nfkb_reduced_onoff_jaruszewiczblonska2023 | auto | 2 | 7 | 2 | 2 | 0.03296 | 0.05437 | 1.2× |  | PASS |
| nfkb_reduced_onoff_jaruszewiczblonska2023 | auto | 3 | 5 | 3 | 3 | 0.03263 | 0.06630 | 1.3× | best | PASS |
| nfkb_reduced_onoff_jaruszewiczblonska2023 | auto | 4 | 4 | 4 | 4 | 0.03502 | 0.07803 | 1.2× |  | PASS |
| nfkb_reduced_onoff_jaruszewiczblonska2023 | auto | 5 6 | 3 | 5 | 5 | 0.04166 | 0.09011 | 0.98× |  | PASS |
| igf1r_ligand_binding_erickson2019 | auto | 1 | 11 | 1 | 1 | 0.03009 | 0.02986 | 0.97× |  | PASS |
| igf1r_ligand_binding_erickson2019 | auto | 2 | 6 | 2 | 2 | 0.02059 | 0.03185 | 1.4× |  | PASS |
| igf1r_ligand_binding_erickson2019 | auto | 3 | 4 | 3 | 3 | 0.01878 | 0.03656 | 1.6× | best | PASS |
| igf1r_ligand_binding_erickson2019 | auto | 4 5 | 3 | 4 | 4 | 0.01919 | 0.04039 | 1.5× |  | PASS |
| igf1r_ligand_binding_erickson2019 | auto | 6 | 2 | 6 | 6 | 0.02319 | 0.05111 | 1.3× |  | PASS |
| igf1r_ligand_binding_erickson2019 | fitted | 1 | 7 | 1 | 1 | 0.01667 | 0.01651 | 0.94× |  | PASS |
| igf1r_ligand_binding_erickson2019 | fitted | 2 | 4 | 2 | 2 | 0.01369 | 0.02235 | 1.1× | best | PASS |
| igf1r_ligand_binding_erickson2019 | fitted | 3 | 3 | 3 | 3 | 0.01403 | 0.02816 | 1.1× |  | PASS |
| igf1r_ligand_binding_erickson2019 | fitted | 4 5 6 | 2 | 4 | 4 | 0.01547 | 0.03348 | 1.0× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | auto | 1 | 24 | 1 | 1 | 0.2883 | 0.2869 | 1.1× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | auto | 2 | 12 | 2 | 2 | 0.2438 | 0.4671 | 1.3× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | auto | 3 | 8 | 3 | 3 | 0.2102 | 0.5333 | 1.6× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | auto | 4 | 6 | 4 | 4 | 0.1823 | 0.5964 | 1.8× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | auto | 5 | 5 | 5 | 5 | 0.1688 | 0.6434 | 1.9× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | auto | 6 | 4 | 6 | 6 | 0.1641 | 0.6887 | 2.0× | best | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | fitted | 1 | 6 | 1 | 1 | 0.08963 | 0.08918 | 1.7× | best | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | fitted | 2 | 3 | 2 | 2 | 0.1018 | 0.1882 | 1.5× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | fitted | 3 4 5 | 2 | 3 | 3 | 0.1022 | 0.2454 | 1.5× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | fitted | 6 | 1 | 6 | 6 | 0.09196 | 0.3818 | 1.6× |  | PASS |
| shp2_regulation_and_function_barua2007 | auto | 1 | 22 | 1 | 1 | 0.1437 | 0.1431 | 1.4× |  | PASS |
| shp2_regulation_and_function_barua2007 | auto | 2 | 11 | 2 | 2 | 0.1467 | 0.2780 | 1.4× |  | PASS |
| shp2_regulation_and_function_barua2007 | auto | 3 | 8 | 3 | 3 | 0.1230 | 0.3034 | 1.7× |  | PASS |
| shp2_regulation_and_function_barua2007 | auto | 4 | 6 | 4 | 4 | 0.1046 | 0.3301 | 2.0× |  | PASS |
| shp2_regulation_and_function_barua2007 | auto | 5 | 5 | 5 | 5 | 0.09721 | 0.3579 | 2.1× |  | PASS |
| shp2_regulation_and_function_barua2007 | auto | 6 | 4 | 6 | 6 | 0.09271 | 0.3902 | 2.2× | best | PASS |
| cell_cycle_oscillator_lang2024 | auto | 1 | 158 | 1 | 1 | 8.492 | 8.463 | 1.0× |  | PASS |
| cell_cycle_oscillator_lang2024 | auto | 2 | 79 | 2 | 2 | 4.616 | 9.060 | 1.9× |  | PASS |
| cell_cycle_oscillator_lang2024 | auto | 3 | 53 | 3 | 3 | 3.557 | 9.496 | 2.4× |  | PASS |
| cell_cycle_oscillator_lang2024 | auto | 4 | 40 | 4 | 4 | 2.472 | 9.478 | 3.5× |  | PASS |
| cell_cycle_oscillator_lang2024 | auto | 5 | 32 | 5 | 5 | 2.297 | 10.23 | 3.8× |  | PASS |
| cell_cycle_oscillator_lang2024 | auto | 6 | 27 | 6 | 6 | 1.962 | 10.45 | 4.4× | best | PASS |
| combinatorial_egfr_signaling_blinov2006 | auto | 1 | 43 | 1 | 1 | 5.517 | 5.498 | 1.0× |  | PASS |
| combinatorial_egfr_signaling_blinov2006 | auto | 2 | 22 | 2 | 2 | 3.624 | 6.732 | 1.6× |  | PASS |
| combinatorial_egfr_signaling_blinov2006 | auto | 3 | 15 | 3 | 3 | 2.703 | 7.128 | 2.1× |  | PASS |
| combinatorial_egfr_signaling_blinov2006 | auto | 4 | 11 | 4 | 4 | 2.196 | 7.639 | 2.6× |  | PASS |
| combinatorial_egfr_signaling_blinov2006 | auto | 5 | 9 | 5 | 5 | 1.871 | 7.921 | 3.1× |  | PASS |
| combinatorial_egfr_signaling_blinov2006 | auto | 6 | 8 | 6 | 6 | 1.787 | 8.561 | 3.2× | best | PASS |

The full scrubbed job records are in `jobs/`; the machine-readable rows are `sharding.csv`, and `manifest.json` names the build, host, protocol and every file's SHA-256.
