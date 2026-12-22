# A sensitivity with respect to the time a term switches on

The bngsim 0.21.0 release run (harness de8bcaa, 2026-12-22) read DIFF on two
`amici-sens-sbml` models whose failing sensitivities are all with respect to a parameter
that sets *when* something happens: BIOMD0000000117, where `tstim` is an event trigger
time, and BIOMD0000000075, where each `tau` is the switching time of a `<piecewise>`.
They look like one finding and are two.

| model | the parameter | what the evidence says |
|---|---|---|
| BIOMD0000000117 | `tstim`, an event trigger (`time > tstim`, value 4) | a **convention**: the derivative is discontinuous at t = tstim, BNGsim reports the left limit and AMICI the right, and only that one output row of 1001 differs |
| BIOMD0000000075 | `tauPIPsyn_PIPSyn`, `tau0_PLCact`, `tauPIP2syn_PIP2Syn`, each a `<piecewise>` switch time | **AMICI's own error**: the stored central finite differences agree with BNGsim to 1e-4 and give AMICI the opposite sign |

Both are established from the records the run already wrote, with no engine re-run:

    pixi run python docs/evidence/sensitivity_at_a_switch_time.py \
        results/sweeps/amici-sens-sbml/biomd0000000075/bngsim-vs-amici/auto/ 0.05
    pixi run python docs/evidence/sensitivity_at_a_switch_time.py \
        results/sweeps/amici-sens-sbml/biomd0000000117/bngsim-vs-amici/auto/ 4

## Reading the stored arrays

Each sweep job stores every engine's sensitivities, and for a DIFF the arbitration's
finite differences beside them. The layout is not labelled, so it is derived and checked:
**the last column of each engine's array is the trajectory and the ones before it are the
sensitivities, in `params` order.** On BIOMD0000000117 the last column's bngsim-vs-amici
difference is 5.9739e-07, which is exactly the trajectory `err` the record reports, and
the column's range is [0.1, 1.2772] against the record's `peak` of 1.277224675. Reading
column 0 as the trajectory instead makes all three engines appear to agree, which is the
trap.

The arbiter carries libRoadRunner's own, longer parameter list (44 columns against the
judged 22 on BIOMD0000000075). Its columns line up positionally with the judged ones --
the script checks this and reports **22 of 22** -- and its trajectory agrees with BNGsim
to 2.2e-09, so it is the same solution of the same model.

## BIOMD0000000117: a left limit against a right limit

`tstim` is "stimulation time", value 4, used as an event trigger (`time > tstim`, assigning
`flag`) and again in an assignment rule as `exp(-0.2 * (time - tstim))`. The **trajectories
pass outright**: worst error 5.97e-07 against an allowed 0.0128, and species `y`'s
sensitivities agree everywhere. Of 1001 output rows, `dz/dtstim` differs on **one**:

```
   t        bngsim        amici
3.98             0            0
3.99             0            0
4.00             0       -7.008      <- t = tstim
4.01      -5.38601     -5.38601
4.02      -3.98142     -3.98142
4.03       -2.9136      -2.9136
```

The derivative is discontinuous there: zero on the left, and on the right the values decay
-5.39, -3.98, -2.91, -2.16, ... which extrapolate back to about -7.3 at t = 4+. **BNGsim
reports the left limit and AMICI the right.** Neither is wrong, because there is no single
value to report, and nothing in SBML says which side to take.

This is why the arbitration recorded "fd_roadrunner did not give a comparable result": a
*central* difference straddling a jump returns the mean of the two one-sided values, and it
gives -3.34, about halfway between 0 and -7.008. A finite difference cannot adjudicate a
value at a discontinuity.

The ssa-sbml suite already has the convention this calls for: it leaves out the output row
at the instant an event fires (`rows_not_compared`, see
[ssa_sbml_events.md](ssa_sbml_events.md)). The sensitivity sweeps do not, which is
[issue #295](https://github.com/lanl/bngsim-benchmarks/issues/295).

## BIOMD0000000075: the finite differences back BNGsim

Each tau guards a `<piecewise>` -- the piece's condition is `time > tauPIP2syn_PIP2Syn` and
its active branch is `exp(-(time - tau)/decay)` -- so tau appears both in the condition and
in the expression. All 14 failing pairs are tau columns, and on the nine the finite
differences can adjudicate they back BNGsim decisively:

| species / parameter | BNGsim vs fd | AMICI vs fd |
|---|--:|--:|
| DAG_PM / tauPIPsyn_PIPSyn | 0.0001 | 1.8307 |
| IP3_Cyt / tauPIPsyn_PIPSyn | 0.0001 | 1.7930 |
| PIP2_PM / tauPIPsyn_PIPSyn | 0.0001 | 1.7766 |
| PIP2_PM / tau0_PLCact | 0.0001 | 1.0025 |
| IP3_Cyt / tau0_PLCact | 0.0001 | 0.9835 |
| DAG_PM / tau0_PLCact | 0.0001 | 0.9384 |
| PIP_PM / tau0_PLCact | 0.0009 | 1.0792 |
| DAG_PM / tauPIP2syn_PIP2Syn | 0.0002 | 0.6705 |
| IP3_Cyt / tauPIP2syn_PIP2Syn | 0.0002 | 0.6478 |

AMICI does not merely differ in size, it differs in **sign**: on `DAG_PM`/`tauPIPsyn_PIPSyn`
BNGsim ranges [-354.2, 0] and the finite differences [-354.2, 0], while AMICI gives
[0, +426.4]. Checking the sign by hand points the other way -- AMICI's positive values look
like the straightforward chain rule on `exp(-(t - tau)/decay)` -- so the finite differences,
not the algebra, are what settle it.

This is the same class as the standing entry in
[published/attributions.yaml](../../published/attributions.yaml) for four conditional-rate
`.net` models ("AMICI is the outlier ... run_network's trajectories and its central finite
differences independently agree with BNGsim"), now with an SBML case and a quantified
margin.

### Why the refutation did not fire by itself

`pair_sens.refutes` asks `sensitivity.refuted`, which is a conjunction: **every** failing
pair must be vouched for (`np.all(vouched[failing])`). Five of the fourteen are not, and
both reasons are artifacts of how we compare rather than disagreements:

- **Four sit on the output row at t = 0.05, the switch time itself**, where the central
  difference returns half of BNGsim's value -- `bn-vs-fd` reads exactly **0.5000**, and
  `PIP2_PM`/`tauPIP2syn_PIP2Syn` shows it plainly: BNGsim -2628.44, AMICI 0, fd -1314.2.
  Dropping that one row of 1001 takes all four to **0.0000**, exact agreement.
- **One, `PI_PM`/`tau0_PLCact`, is two near-zero series compared relatively**: BNGsim 7e-13,
  the finite difference -0.05, AMICI 2714. `PI_PM` is the model's *largest* species
  (1.4e5), so BNGsim's and the finite difference's values both mean zero there and AMICI's
  does not -- but the voucher normalises by the larger of the two series it is comparing, so
  two agreeing zeros read as a mismatch of 1.0.

So: **9 of 14 vouched as stored, 13 of 14 with the switch row dropped, and 14 of 14 would
make this REFERENCE_FAILED against AMICI**, which is what `refutes()` exists to produce.
Both artifacts are [issue #295](https://github.com/lanl/bngsim-benchmarks/issues/295); the
near-zero one is [#293](https://github.com/lanl/bngsim-benchmarks/issues/293) in the species
check.

## Upstream

Nothing is filed. BIOMD0000000075 belongs with the conditional-rate class whose
`attributions.yaml` entry already carries a `check:` status for minimising the mechanism
and filing it; this file is part of that evidence. BIOMD0000000117 is a convention, so
there is nothing to file for it.
