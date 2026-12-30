# Cost of a gradient over a time course

We measured how the cost of computing a gradient grows with the number of parameters, N<sub>p</sub>, in a large model: the model of [Fröhlich et al. (2018)](https://doi.org/10.1016/j.cels.2018.10.013), which has 1,396 species and 2,686 reactions. A gradient is the vector of derivatives of an objective function with respect to the parameters, and a fit of a model to data computes one at every step. BNGsim computes a gradient by the forward method, which solves an extra set of equations for each parameter, so its cost grows with N<sub>p</sub>. AMICI can also use the adjoint method, which solves one extra set of equations backward in time, whatever N<sub>p</sub> is.

The objective function is a log-likelihood of synthetic data for the model's observables. At 10 of the problem's 9,169 experimental conditions, chosen at random with a fixed seed, we integrated the model from time 0 and compared its observables at 21 times from 10<sup>-2</sup> to 10<sup>8</sup>, spaced evenly on a logarithmic scale, with data set to 0.9 times BNGsim's own values. The noise scale is 10% of each observable's largest value. We computed the gradient with respect to N<sub>p</sub> of the 4,088 parameters of the model that the problem estimates, for N<sub>p</sub> from 10 to 4,088. Each set of parameters includes the smaller ones, and the other parameters stay at their nominal values.

We measured these results with bngsim 0.20.0 (build `ffa0ddc5ec43`) and AMICI 1.2.0 + backported fixes (wshlavacek/AMICI v1.2.0-bench.2, f9f0dfe3) on one type of computer (Intel(R) Xeon(R) Gold 6132 CPU @ 2.60GHz, x86_64, Linux), and we published them on 2026-12-21. The problem's correctness test, which checks BNGsim's steady-state sensitivities against AMICI and finite differences, had the outcome PASS ([its record](jobs/sens/pan_cancer_drug_response_froehlich2018/bngsim-vs-amici-fd_roadrunner/auto/correctness.json)). It does not cover the sensitivities over a time course that we timed here, so below we compare each gradient with that of BNGsim's forward method.

## Cost against the number of parameters

We timed BNGsim's forward method in two variants, which differ in how the solver corrects the sensitivities at each step (staggered and simultaneous), and AMICI's forward and adjoint methods. Each time includes computing the objective function and its gradient from the solution. Up to 1,000 parameters, each time is the sum over the conditions of the median of the condition's times in 5 rounds of measurement, which followed 1 warm-up round. Above 1,000 parameters, one round takes many hours, so each condition was run once by each method, and these times have no interval.

AMICI's adjoint method was faster than BNGsim's forward method (staggered) from about N<sub>p</sub> = 104 on, and faster than AMICI's forward method from about N<sub>p</sub> = 98 on. We interpolated these values on logarithmic scales, between the measured points 100 and 300 for the first and between 30 and 100 for the second. We compared each gradient with that of BNGsim's forward method (staggered). The largest difference, taken with respect to the logarithms of the parameters and divided by the gradient's largest component, was 1.9e-08. For all 9,169 conditions of the problem, each time would be about 917 times as large. We derived these times (the column whole_problem_s of [gradient_cost.csv](gradient_cost.csv)) and did not measure them.

![Cost of a gradient against the number of parameters](gradient-cost.svg)

Table 1. Seconds to compute the gradient over the 10 conditions. The largest difference is that of the other gradients from the gradient of BNGsim's forward method (staggered), as above. Rounds is the number of rounds of measurement. [gradient_cost.csv](gradient_cost.csv) gives each time's 95% confidence interval.

| N<sub>p</sub> | BNGsim, forward (staggered) (s) | BNGsim, forward (simultaneous) (s) | AMICI, forward (s) | AMICI, adjoint (s) | largest difference | rounds |
|--:|--:|--:|--:|--:|--:|--:|
| 10 | 15.22 | 15.34 | 26.40 | 149.5 | 1.6e-08 | 5 |
| 30 | 39.67 | 40.47 | 49.03 | 143.4 | 1.1e-08 | 5 |
| 100 | 140.2 | 143.4 | 149.2 | 146.5 | 1.0e-08 | 5 |
| 300 | 470.0 | 473.2 | 475.4 | 148.3 | 1.9e-08 | 5 |
| 1,000 | 1,708 | 1,677 | 1,727 | 152.8 | 1.7e-08 | 5 |
| 4,088 | 7,577 | 7,428 | 7,495 | 168.4 | 9.3e-09 | 1 |

## Splitting the parameters over many cores

BNGsim can also split the parameters into groups, which we call shards, and compute each shard's part of the gradient on a core of its own. At N<sub>p</sub> = 4,088, we split the parameters over 2 to 1,024 cores, one shard per core and at most 27 shards on one computer (a node of a cluster). Each node's shards ran as a job of their own, so a time on several nodes is the slowest node's, taken condition by condition in each round. The time on 1 core is that of BNGsim's forward method (staggered) in Table 1. That time is from one run of each condition, while the times on more cores are medians of rounds, so the speedup over 1 core compares one run with medians. AMICI's adjoint method was not split: it gets the whole gradient from one backward solution of each condition, which splitting the parameters would not shorten. Each job timed it on one core, as a reference, and Table 2 gives the median of these times.

On 1,024 cores, BNGsim took 12.82 s, 591 times as fast as on 1 core and 13.1 times as fast as AMICI's adjoint method (168.5 s). BNGsim was faster than AMICI's adjoint method from 64 cores on. The CPU time summed over the cores was between 6,972 and 10,732 core-seconds, against 7,577 seconds on 1 core. If the 10 conditions were also run at the same time, 10,240 cores would take about 1.467 s, against 19.96 s for AMICI's adjoint method on 10 cores. We derived these two times from the same measurements and did not run them that way.

![BNGsim's gradient with its parameters split over many cores](cores.svg)

Table 2. Seconds to compute the gradient over the conditions, with BNGsim's parameters split over many cores. The ratio is BNGsim's time over AMICI's (below 1, BNGsim was faster). The largest difference is that of BNGsim's gradient from AMICI's adjoint gradient, as in Table 1. [cores.csv](cores.csv) gives the 95% confidence intervals and the range of AMICI's times.

| cores | nodes | parameters per shard | BNGsim (s) | speedup over 1 core | AMICI, adjoint (s) | ratio | CPU time (core-s) | largest difference |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1 | 1 | 4,088 | 7,577 |  | 168.4 | 45 |  |  |
| 2 | 1 | 2,044 | 3,734 | 2.03× | 168.1 | 22.2 | 7,318 | 1.6e-08 |
| 4 | 1 | 1,022 | 1,883 | 4.02× | 168.3 | 11.2 | 7,011 | 7.4e-09 |
| 8 | 1 | 511 | 936.1 | 8.09× | 168.1 | 5.57 | 7,004 | 9.1e-09 |
| 16 | 1 | 255–256 | 521.2 | 14.5× | 169.4 | 3.08 | 7,574 | 9.3e-09 |
| 32 | 2 | 127–128 | 250.2 | 30.3× | 168.3 | 1.49 | 7,000 | 1.3e-08 |
| 64 | 3 | 63–64 | 129.0 | 58.8× | 168.6 | 0.765 | 7,042 | 1.5e-08 |
| 128 | 5 | 31–32 | 84.57 | 89.6× | 169.1 | 0.5 | 7,572 | 1.3e-08 |
| 256 | 10 | 15–16 | 32.72 | 232× | 168.6 | 0.194 | 6,972 | 1.4e-08 |
| 512 | 19 | 7–8 | 19.64 | 386× | 168.8 | 0.116 | 8,163 | 1.6e-08 |
| 1,024 | 38 | 3–4 | 12.82 | 591× | 168.5 | 0.0761 | 10,732 | 1.3e-08 |

On 128 cores, one of the 5 nodes (group 1) took more than 1.2 times as long as the median node, which makes that time high. The other nodes took 61.18 to 64.15 s each, and 65.06 s combined in the same way (116× over 1 core).

A record that gives `environment.host.usable_cpus` as 1 may have been made before the harness read it ahead of the pin: there it was read after the job's worker had pinned itself to one CPU (`pinned_cpu`), so it counts that CPU, not the CPUs the job could use. A sharded job's shards ran on the node's other CPUs, and `measurements.sweep.shards.cpus_available` in its record gives how many they had.

## Files

The tables are in [gradient_cost.csv](gradient_cost.csv) and [cores.csv](cores.csv), and every job's full record, without the names of the computers it ran on, is in [jobs/](jobs/). [manifest.json](manifest.json) names the builds, the protocol and the jobs, with each record's SHA-256 checksum. [docs/showcases.md](../../../../docs/showcases.md) describes the showcases and how to run them.

We made the records with this repository at two commits: `c4cdd27df9e3` (1 correctness record) and `579a627af0dc` (87 timing records). Each commit's `pixi.lock` is the environment its records were run in: `git checkout` the commit and `pixi install` rebuild it.
