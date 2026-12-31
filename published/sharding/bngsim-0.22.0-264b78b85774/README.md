# Parameter sharding: bngsim 0.22.0 (264b78b85774)

BNGsim's `compute_all_sensitivities` partitions one forward-sensitivity solve into parameter chunks, integrates each on a clone of the model and stitches the tensors. Each configuration is checked against the coupled serial solve (the correctness oracle) and timed against it; the plain solve is the floor every shard repeats. This is a BNGsim-only study, not a core suite.

- BNGsim: 0.22.0, build 264b78b85774
- Timing node: Intel(R) Xeon(R) CPU E5-2695 v4 @ 2.10GHz | x86_64 | Linux
- Published: 2026-12-31 23:26 UTC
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
| nfkb_reduced_onoff_jaruszewiczblonska2023 | auto | 3 | 5 | 3 | 0.03463 | 0.02103 | 0.05022 | 1.6× |
| igf1r_ligand_binding_erickson2019 | auto | 3 | 4 | 3 | 0.02616 | 0.01931 | 0.03485 | 1.4× |
| igf1r_ligand_binding_erickson2019 | fitted | 2 | 4 | 2 | 0.01470 | 0.01464 | 0.02265 | 1.0× |
| multisite_egfr_phosphorylation_salazarcavazos2020 | auto | 6 | 4 | 6 | 0.3118 | 0.1621 | 0.6820 | 1.9× |
| multisite_egfr_phosphorylation_salazarcavazos2020 | fitted | 1 | 6 | 1 | 0.1457 | 0.08812 | 0.08764 | 1.7× |
| shp2_regulation_and_function_barua2007 | auto | 6 | 4 | 6 | 0.2000 | 0.09640 | 0.3931 | 2.1× |
| cell_cycle_oscillator_lang2024 | auto | 6 | 27 | 6 | 8.662 | 1.946 | 10.57 | 4.5× |
| combinatorial_egfr_signaling_blinov2006 | auto | 6 | 8 | 6 | 5.827 | 1.883 | 9.038 | 3.1× |

## Every shard configuration

`requested` lists every worker count that maps to the measured `(chunk_size, chunks)`; `best` marks the fastest configuration of its member and setting.

| problem | setting | requested | chunk size | chunks | workers | wall s | CPU s | speedup | best | correctness |
|---|---|--:|--:|--:|--:|--:|--:|--:|---|---|
| nfkb_reduced_onoff_jaruszewiczblonska2023 | auto | 1 | 13 | 1 | 1 | 0.03681 | 0.03647 | 0.94× |  | PASS |
| nfkb_reduced_onoff_jaruszewiczblonska2023 | auto | 2 | 7 | 2 | 2 | 0.02447 | 0.04375 | 1.4× |  | PASS |
| nfkb_reduced_onoff_jaruszewiczblonska2023 | auto | 3 | 5 | 3 | 3 | 0.02103 | 0.05022 | 1.6× | best | PASS |
| nfkb_reduced_onoff_jaruszewiczblonska2023 | auto | 4 | 4 | 4 | 4 | 0.02162 | 0.05755 | 1.6× |  | PASS |
| nfkb_reduced_onoff_jaruszewiczblonska2023 | auto | 5 6 | 3 | 5 | 5 | 0.02221 | 0.06600 | 1.6× |  | PASS |
| igf1r_ligand_binding_erickson2019 | auto | 1 | 11 | 1 | 1 | 0.02774 | 0.02751 | 0.94× |  | PASS |
| igf1r_ligand_binding_erickson2019 | auto | 2 | 6 | 2 | 2 | 0.01989 | 0.03014 | 1.3× |  | PASS |
| igf1r_ligand_binding_erickson2019 | auto | 3 | 4 | 3 | 3 | 0.01931 | 0.03485 | 1.4× | best | PASS |
| igf1r_ligand_binding_erickson2019 | auto | 4 5 | 3 | 4 | 4 | 0.02057 | 0.03938 | 1.3× |  | PASS |
| igf1r_ligand_binding_erickson2019 | auto | 6 | 2 | 6 | 6 | 0.02475 | 0.04962 | 1.1× |  | PASS |
| igf1r_ligand_binding_erickson2019 | fitted | 1 | 7 | 1 | 1 | 0.01676 | 0.01660 | 0.88× |  | PASS |
| igf1r_ligand_binding_erickson2019 | fitted | 2 | 4 | 2 | 2 | 0.01464 | 0.02265 | 1.0× | best | PASS |
| igf1r_ligand_binding_erickson2019 | fitted | 3 | 3 | 3 | 3 | 0.01470 | 0.02823 | 1.0× |  | PASS |
| igf1r_ligand_binding_erickson2019 | fitted | 4 5 6 | 2 | 4 | 4 | 0.01721 | 0.03375 | 0.85× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | auto | 1 | 24 | 1 | 1 | 0.2823 | 0.2810 | 1.1× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | auto | 2 | 12 | 2 | 2 | 0.2454 | 0.4711 | 1.3× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | auto | 3 | 8 | 3 | 3 | 0.2035 | 0.5273 | 1.5× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | auto | 4 | 6 | 4 | 4 | 0.1890 | 0.5959 | 1.6× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | auto | 5 | 5 | 5 | 5 | 0.1695 | 0.6357 | 1.8× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | auto | 6 | 4 | 6 | 6 | 0.1621 | 0.6820 | 1.9× | best | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | fitted | 1 | 6 | 1 | 1 | 0.08812 | 0.08764 | 1.7× | best | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | fitted | 2 | 3 | 2 | 2 | 0.09944 | 0.1842 | 1.5× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | fitted | 3 4 5 | 2 | 3 | 3 | 0.09830 | 0.2410 | 1.5× |  | PASS |
| multisite_egfr_phosphorylation_salazarcavazos2020 | fitted | 6 | 1 | 6 | 6 | 0.09052 | 0.3735 | 1.6× |  | PASS |
| shp2_regulation_and_function_barua2007 | auto | 1 | 22 | 1 | 1 | 0.1467 | 0.1460 | 1.4× |  | PASS |
| shp2_regulation_and_function_barua2007 | auto | 2 | 11 | 2 | 2 | 0.1508 | 0.2802 | 1.3× |  | PASS |
| shp2_regulation_and_function_barua2007 | auto | 3 | 8 | 3 | 3 | 0.1257 | 0.3031 | 1.6× |  | PASS |
| shp2_regulation_and_function_barua2007 | auto | 4 | 6 | 4 | 4 | 0.1065 | 0.3318 | 1.9× |  | PASS |
| shp2_regulation_and_function_barua2007 | auto | 5 | 5 | 5 | 5 | 0.09887 | 0.3591 | 2.0× |  | PASS |
| shp2_regulation_and_function_barua2007 | auto | 6 | 4 | 6 | 6 | 0.09640 | 0.3931 | 2.1× | best | PASS |
| cell_cycle_oscillator_lang2024 | auto | 1 | 158 | 1 | 1 | 8.538 | 8.508 | 1.0× |  | PASS |
| cell_cycle_oscillator_lang2024 | auto | 2 | 79 | 2 | 2 | 4.769 | 9.213 | 1.8× |  | PASS |
| cell_cycle_oscillator_lang2024 | auto | 3 | 53 | 3 | 3 | 3.316 | 9.431 | 2.6× |  | PASS |
| cell_cycle_oscillator_lang2024 | auto | 4 | 40 | 4 | 4 | 2.590 | 9.617 | 3.3× |  | PASS |
| cell_cycle_oscillator_lang2024 | auto | 5 | 32 | 5 | 5 | 2.235 | 10.12 | 3.9× |  | PASS |
| cell_cycle_oscillator_lang2024 | auto | 6 | 27 | 6 | 6 | 1.946 | 10.57 | 4.5× | best | PASS |
| combinatorial_egfr_signaling_blinov2006 | auto | 1 | 43 | 1 | 1 | 5.813 | 5.791 | 1.0× |  | PASS |
| combinatorial_egfr_signaling_blinov2006 | auto | 2 | 22 | 2 | 2 | 3.415 | 6.298 | 1.7× |  | PASS |
| combinatorial_egfr_signaling_blinov2006 | auto | 3 | 15 | 3 | 3 | 2.746 | 7.043 | 2.1× |  | PASS |
| combinatorial_egfr_signaling_blinov2006 | auto | 4 | 11 | 4 | 4 | 2.218 | 7.963 | 2.6× |  | PASS |
| combinatorial_egfr_signaling_blinov2006 | auto | 5 | 9 | 5 | 5 | 1.903 | 8.318 | 3.1× |  | PASS |
| combinatorial_egfr_signaling_blinov2006 | auto | 6 | 8 | 6 | 6 | 1.883 | 9.038 | 3.1× | best | PASS |

The full scrubbed job records are in `jobs/`; the machine-readable rows are `sharding.csv`, and `manifest.json` names the build, host, protocol and every file's SHA-256.
