# Imoto 2026 (ss-net): the conservation check read a clamped drug as a consumed one

ss-net's member 10, Imoto 2026 (KSR1-RAF-MEK inhibitor response, 2709 species, 27457
reactions), scans the type II RAF inhibitor's dose `RAFi1_0` over 20 points from 0 to 50 nM.
In the bngsim 0.19.0 run its correctness job ended DIFF after 23 h: AMICI, COPASI and
libRoadRunner ran out of their 6-h budgets, run_network had not settled at point 19
(RAFi1_0 = 50), and BNGsim's state failed one of the harness's engine-free checks,
conservation, by 0.7% of a law's scale at point 1 growing to 4.6% at point 19, while it
passed the residual check (5e-12). The DIFF is our harness's, not BNGsim's: the check read
the clamped drug as a species the reactions consume.

## The drug is clamped

The model seeds the three drugs as fixed species, held at their doses:

    $RAFi1(raf)@cell                               RAFi1_0        # nM

BioNetGen writes a compartment's fixed species with the `$` after the compartment prefix.
In the network BNG2.pl (BioNetGen 2.9.5; re-checked on 2.9.6 and 2.9.7, which
generate the same 2709 species and 27457 reactions) generates from the pinned model:

    9 @cell::$RAFi1(raf) RAFi1_0
   10 @cell::$RAFi2(raf) RAFi2_0
   11 @cell::$Cobimetinib(mek) Cobimetinib_0

The harness's `.net` reader (`bench.netfile.parse`) marks a species fixed only when its
name starts with `$`, so it read all three as free species. A fixed species' row of the
stoichiometry is zero; read as free, the drug's row is not, and the conservation laws the
check derives from it include the drug's total, free plus bound. Clamped, the free drug
stays at its dose and the drug that binds RAF comes from the reservoir, so that total grows
by everything bound. At RAFi1_0 = 0 nothing binds, and point 0 passes (4e-13).

## The check on BNGsim's states, both ways

[imoto2026_clamped_drug.py](imoto2026_clamped_drug.py) runs the harness's own checks
(`steady.network_checks`, `steady.engine_free`) on BNGsim's 20 states from the published
record, as the harness read the `.net` in the run and as the reader reads it now, with
`@compartment::$Species` fixed (issue #131):

    pixi run python docs/evidence/imoto2026_clamped_drug.py MODEL.net RECORD.json

Its output (2026-12-06, bngsim 0.19.0's states, BioNetGen 2.9.5's network):

| reading | species read as fixed | conservation, worst over 20 points | residual |
|---|---|--:|--:|
| as the harness read it in the run | none | 0.04617250117 at point 19: FAIL | 5.3e-12: PASS |
| as the reader reads it now | RAFi1, RAFi2, Cobimetinib | 8.9e-13: PASS | 5.3e-12: PASS |

As the run read it, the script reproduces the run's verdict to every digit
(0.046172501173637456 at point 19, 0.0074 at point 1).

and, at each dose, the free and the bound drug in BNGsim's state (bound: each species'
amount times the RAFi1 molecules in it):

| RAFi1_0 (nM) | free RAFi1 | bound RAFi1 |
|--:|--:|--:|
| 0 | 0 | 0 |
| 0.2 | 0.2 | 20.3 |
| 1 | 1 | 52.3 |
| 5 | 5 | 83.1 |
| 50 | 50 | 97.6 |

The free drug is at its dose at every point, as a clamp holds it. At 0.2 nM, 20.3 nM is
bound, a hundred times the dose: no state reached from the seed species could have that if
the drug were conserved.

The script runs the BLAS on one thread, as the run's job did. With more threads the SVD of
the stoichiometry may return another orthonormal basis of the 11 laws (with 8 it gives 0.072
for the first reading, 7.0e-13 for the second): the check scales each law's defect by its own
coefficients, so a failing law's number depends on the basis. Any basis fails here, since the
drug's total is among the laws; read as fixed, every basis passes.

## Not BNGsim's

- run_network's own state failed the same check by the same amount in the run: 0.046172501076
  at point 19, against BNGsim's 0.046172501174 (the record's `reference_checks.run_network`).
  Two engines' states, one defect: the check's, not either engine's.
- Read as fixed, BNGsim's states conserve every law to under 1e-12 at all 20 points, so they
  show no drift of a conserved total.

With every reference failed, the job has no reference verdict, so published/attributions.yaml
counts it as not judged (our harness), not as BNGsim correct. The reader takes a `$` after a
compartment prefix since issue #131's fix, so a later run judges it. Of the BNGL members of
the suites, only Imoto 2026 and Fröhlich 2023 (ode-net, ode-antimony, where no check reads
the fixed species) seed a fixed species in a compartment, and every other ss-net and ss-sbml
job of the run passed both engine-free checks.
