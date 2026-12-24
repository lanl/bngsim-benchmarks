# Parameter sharding: bngsim 0.21.0 (9396728b2e36)

BNGsim's `compute_all_sensitivities` partitions one forward-sensitivity solve into parameter chunks, integrates each on a clone of the model and stitches the tensors. Each configuration is checked against the coupled serial solve (the correctness oracle) and timed against it; the plain solve is the floor every shard repeats. This is a BNGsim-only study, not a core suite.

- BNGsim: 0.21.0, build 9396728b2e36
- Timing node: Intel(R) Xeon(R) CPU E5-2695 v4 @ 2.10GHz | x86_64 | Linux
- Published: 2026-12-23 23:46 UTC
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
| nfkb_reduced_onoff_jaruszewiczblonska2023 | auto | 2 | 7 | 2 | 0.04054 | 0.03195 | 0.05305 | 1.3× |
| igf1r_ligand_binding_erickson2019 | auto | 3 | 4 | 3 | 0.02819 | 0.01868 | 0.03549 | 1.5× |
| igf1r_ligand_binding_erickson2019 | fitted | 2 | 4 | 2 | 0.01545 | 0.01360 | 0.02220 | 1.1× |
| multisite_egfr_phosphorylation_salazarcavazos2020 | auto | 6 | 4 | 6 | 0.3268 | 0.1623 | 0.6919 | 2.0× |
| multisite_egfr_phosphorylation_salazarcavazos2020 | fitted | 1 | 6 | 1 | 0.1512 | 0.08957 | 0.08916 | 1.7× |
| shp2_regulation_and_function_barua2007 | auto | 6 | 4 | 6 | 0.1929 | 0.09077 | 0.3828 | 2.1× |
| cell_cycle_oscillator_lang2024 | auto | 6 | 27 | 6 | 8.715 | 1.877 | 10.47 | 4.6× |
| combinatorial_egfr_signaling_blinov2006 | auto | 6 | 8 | 6 | 6.262 | 1.736 | 8.547 | 3.6× |

## Every shard configuration

`requested` lists every worker count that maps to the measured `(chunk_size, chunks)`; `best` marks the fastest configuration of its member and setting.

| problem | setting | requested | chunk size | chunks | workers | wall s | CPU s | speedup | best | correctness |
|---|---|--:|--:|--:|--:|--:|--:|--:|---|---|
| nfkb_reduced_onoff_jaruszewiczblonska2023 | auto | 1 | 13 | 1 | 1 | 0.04208 | 0.04175 | 0.96× |  | PASS |
| nfkb_reduced_onoff_jaruszewiczblonska2023 | auto | 2 | 7 | 2 | 2 | 0.03195 | 0.05305 | 1.3× | best | PASS |
| nfkb_reduced_onoff_jaruszewiczblonska2023 | auto | 3 | 5 | 3 | 3 | 0.03205 | 0.06418 | 1.3× |  | PASS |
| nfkb_reduced_onoff_jaruszewiczblonska2023 | auto | 4 | 4 | 4 | 4 | 0.03483 | 0.07598 | 1.2× |  | PASS |
| nfkb_reduced_onoff_jaruszewiczblonska2023 | auto | 5 6 | 3 | 5 | 5 | 0.04348 | 0.08788 | 0.93× |  | PASS |
| igf1r_ligand_binding_erickson2019 | auto | 1 | 11 | 1 | 1 | 0.02988 | 0.02963 | 0.94× |  | PASS |
| igf1r_ligand_binding_erickson2019 | auto | 2 | 6 | 2 | 2 | 0.02024 | 0.03108 | 1.4× |  | PASS |
| igf1r_ligand_binding_erickson2019 | auto | 3 | 4 | 3 | 3 | 0.01868 | 0.03549 | 1.5× | best | PASS |
| igf1r_ligand_binding_erickson2019 | auto | 4 5 | 3 | 4 | 4 | 0.01912 | 0.03978 | 1.5× |  | PASS |
| igf1r_ligand_binding_erickson2019 | auto | 6 | 2 | 6 | 6 | 0.02280 | 0.05083 | 1.2× |  | PASS |
| igf1r_ligand_binding_erickson2019 | fitted | 1 | 7 | 1 | 1 | 0.01651 | 0.01636 | 0.94× |  | PASS |
| igf1r_ligand_binding_erickson2019 | fitted | 2 | 4 | 2 | 2 | 0.01360 | 0.02220 | 1.1× | best | PASS |
| igf1r_ligand_binding_erickson2019 | fitted | 3 | 3 | 3 | 3 | 0.01384 | 0.02788 | 1.1× |  | PASS |
| igf1r_ligand_binding_erickson2019 | fitted | 4 5 6 | 2 | 4 | 4 | 0.01546 | 0.03386 | 1.0× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | auto | 1 | 24 | 1 | 1 | 0.2950 | 0.2935 | 1.1× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | auto | 2 | 12 | 2 | 2 | 0.2431 | 0.4645 | 1.3× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | auto | 3 | 8 | 3 | 3 | 0.2172 | 0.5654 | 1.5× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | auto | 4 | 6 | 4 | 4 | 0.1883 | 0.6078 | 1.7× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | auto | 5 | 5 | 5 | 5 | 0.1722 | 0.6507 | 1.9× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | auto | 6 | 4 | 6 | 6 | 0.1623 | 0.6919 | 2.0× | best | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | fitted | 1 | 6 | 1 | 1 | 0.08957 | 0.08916 | 1.7× | best | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | fitted | 2 | 3 | 2 | 2 | 0.1023 | 0.1881 | 1.5× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | fitted | 3 4 5 | 2 | 3 | 3 | 0.1020 | 0.2420 | 1.5× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | fitted | 6 | 1 | 6 | 6 | 0.09273 | 0.3785 | 1.6× |  | PASS |
| shp2_regulation_and_function_barua2007 | auto | 1 | 22 | 1 | 1 | 0.1435 | 0.1428 | 1.3× |  | PASS |
| shp2_regulation_and_function_barua2007 | auto | 2 | 11 | 2 | 2 | 0.1445 | 0.2718 | 1.3× |  | PASS |
| shp2_regulation_and_function_barua2007 | auto | 3 | 8 | 3 | 3 | 0.1216 | 0.3005 | 1.6× |  | PASS |
| shp2_regulation_and_function_barua2007 | auto | 4 | 6 | 4 | 4 | 0.1022 | 0.3240 | 1.9× |  | PASS |
| shp2_regulation_and_function_barua2007 | auto | 5 | 5 | 5 | 5 | 0.09503 | 0.3531 | 2.0× |  | PASS |
| shp2_regulation_and_function_barua2007 | auto | 6 | 4 | 6 | 6 | 0.09077 | 0.3828 | 2.1× | best | PASS |
| cell_cycle_oscillator_lang2024 | auto | 1 | 158 | 1 | 1 | 8.532 | 8.505 | 1.0× |  | PASS |
| cell_cycle_oscillator_lang2024 | auto | 2 | 79 | 2 | 2 | 4.568 | 8.978 | 1.9× |  | PASS |
| cell_cycle_oscillator_lang2024 | auto | 3 | 53 | 3 | 3 | 3.339 | 9.445 | 2.6× |  | PASS |
| cell_cycle_oscillator_lang2024 | auto | 4 | 40 | 4 | 4 | 2.541 | 9.573 | 3.4× |  | PASS |
| cell_cycle_oscillator_lang2024 | auto | 5 | 32 | 5 | 5 | 2.361 | 10.28 | 3.7× |  | PASS |
| cell_cycle_oscillator_lang2024 | auto | 6 | 27 | 6 | 6 | 1.877 | 10.47 | 4.6× | best | PASS |
| combinatorial_egfr_signaling_blinov2006 | auto | 1 | 43 | 1 | 1 | 6.035 | 6.013 | 1.0× |  | PASS |
| combinatorial_egfr_signaling_blinov2006 | auto | 2 | 22 | 2 | 2 | 3.435 | 6.416 | 1.8× |  | PASS |
| combinatorial_egfr_signaling_blinov2006 | auto | 3 | 15 | 3 | 3 | 2.628 | 7.088 | 2.4× |  | PASS |
| combinatorial_egfr_signaling_blinov2006 | auto | 4 | 11 | 4 | 4 | 2.080 | 7.783 | 3.0× |  | PASS |
| combinatorial_egfr_signaling_blinov2006 | auto | 5 | 9 | 5 | 5 | 1.780 | 8.071 | 3.5× |  | PASS |
| combinatorial_egfr_signaling_blinov2006 | auto | 6 | 8 | 6 | 6 | 1.736 | 8.547 | 3.6× | best | PASS |

The full scrubbed job records are in `jobs/`; the machine-readable rows are `sharding.csv`, and `manifest.json` names the build, host, protocol and every file's SHA-256.
