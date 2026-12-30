# When a forward sensitivity has no value because the derivative does not exist

Two classes of BNGsim sensitivity failure in the 0.21.0 run look like a BNGsim defect
and are not. In both, the quantity asked for does not exist at the point it is asked
for, and BNGsim stops rather than return a number. BNGsim's own message allows for
exactly this: *"Usually the derivative exists and the emitted form lost it, which has
been a bngsim defect every time so far. But a derivative that genuinely…"*.

Checked 2026-12-21 on Darwin `scaling` nodes (Intel E5-2695 v4), bngsim 0.21.0.

## 1. The sensitivity right-hand side is not finite at t = 0 (five models)

`biomd0000000451`, `biomd0000000719`, `biomd0000000849`, `biomd0000000873` and
`biomd0000000952`, in `amici-sens-sbml` and `settings-sens-sbml`:

    SimulationError: CVODE integration failed at t=0.010000 with flag=-42
    (CV_FIRST_SRHSFUNC_ERR). The compiled sensitivity RHS returned a non-finite value
    at t=0. Every rate law and every species is finite there, so what is not is a
    derivative, in the sensitivity column for parameter 'parameter_1' (row s34). Its
    ∂f/∂p half is finite there, so the non-finite half is the Jacobian …

**AMICI fails the same way on four of the five.** From the same run's records
(`amici-sens-sbml/<model>/bngsim-vs-amici/auto/correctness.json`):

| model | BNGsim | AMICI |
|---|---|---|
| biomd0000000451 | `CV_FIRST_SRHSFUNC_ERR`, parameter_1, row s34 | `AMICI simulation failed with status -1` → `-42` |
| biomd0000000719 | `CV_FIRST_SRHSFUNC_ERR`, k_synth, row APC_C_active | `status -42` |
| biomd0000000873 | `CV_FIRST_SRHSFUNC_ERR` | `status -42` |
| biomd0000000952 | `CV_FIRST_SRHSFUNC_ERR`, k_synth, row APC_C_active | `status -42` |
| biomd0000000849 | `CV_FIRST_SRHSFUNC_ERR` | could not import: "SBML extensions are currently not supported" |

AMICI's `-42` **is** CVODE's `CV_FIRST_SRHSFUNC_ERR`. Two implementations, two code
generators, the same SBML, the same verdict: the forward-sensitivity right-hand side
has no finite value at the initial state. That is the model, not the engine, and
nothing goes upstream for it.

## 2. The output point is exactly a breakpoint the parameter sets (one model)

`biomd0000000527` in `settings-sens-sbml`:

    SimulationError: Forward sensitivity returned a non-finite value: 1 nan cell(s) at
    the first affected output point t=10 (index 1000 of 1001), in parameter column 't10'

The model is one species, no reactions, and a rate rule that is a **piecewise over time
windows** bounded by its parameters `t1=1`, `t3=3`, `t5=5`, `t10=10`, with **no
`otherwise` branch**. BNGsim says so when it loads the file:

    1 element has a piecewise with no otherwise: the rule of 'L'. SBML leaves its value
    undefined where none of its pieces holds, and bngsim reads NaN there

The protocol runs `[0, 10]` with 1001 output points, so its last output point is
exactly `t10`.

Probed with BNGsim alone (`bngsim.Simulator(method="ode",
sensitivity_params=["t1","t3","t5","t10"], sensitivity_method="staggered")`, atol/rtol
1e-10), one fresh Simulator per horizon:

| horizon | result |
|---|---|
| `t_span=(0, 9.999)` | every cell finite; **dL/dt10 = 0** at the last two points |
| `t_span=(0, 10.0)` | 1 NaN cell, column `t10`, last output point — the run's record |
| `t_span=(0, 10.01)` | `CV_FIRST_SRHSFUNC_ERR` at t=10, class 1's signature |

That is the whole mechanism. Before the breakpoint the solution does not depend on
`t10` at all, which is why its sensitivity is exactly zero there. At `time == t10` the
left derivative is 0 and there is no right derivative, because past the last piece the
model has no value at all. BNGsim is right to stop.

Note that *where* the run ends is the harness's choice, not the model's: a horizon of
9.999 differentiates the same model fine. Whether a sensitivity protocol should end on
a parameter-valued breakpoint is a question for the protocol, and is open in
[#285](https://github.com/lanl/bngsim-benchmarks/issues/285).

## What this means for the records

Both classes are recorded as EXCEPTION (`settings-sens-sbml`) or BAD_TEST
(`amici-sens-sbml`), which read as "BNGsim failed on a model that a reference simulator
ran". They are neither a failure of BNGsim nor a test that could not be prepared. #285
asks for a record that says the sensitivity has no value at the point asked for, and
why; until that lands, each row names this file and #285 through
`published/attributions.yaml`.
