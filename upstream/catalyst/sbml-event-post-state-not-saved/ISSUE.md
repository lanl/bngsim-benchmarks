# Event callback doesn't save the state after the assignment, so the output row at the event time has the pre-event value

When an SBML event fires at an output time, the solution saved at that time holds the state from *before* the event's assignments. `load_SBML` builds the event as a `DiscreteCallback` with `save_positions = (false, false)`. The integrator stops at the event time and applies the assignment there, but the only point saved at that time is the state on arriving, before the callback runs. With `saveat`, that is the row you get back. SBML executes an event's assignments at the instant its trigger becomes true; libRoadRunner, COPASI and AMICI all report the assigned state in that row.

SBMLImporter 4.4.1, Catalyst 17.2.1, OrdinaryDiffEqDefault 2.6.4, Julia 1.13.6, Linux x86_64.

## Repro

A two-species model: X -> Y at rate 0.01 X from X = 0.2, and an event `time >= 5` that sets X = 0. So X(5) = 0 exactly. The script also runs BIOMD0000000571 (Nishio 2008), where `time >= 500` sets Glucose from 0.2 to 2e-9. Both are solved with `saveat = 0:1:t_end` and the importer's callbacks, and the script also steps the integrator to the event time to show the assignment is applied there.

<!-- include repro.sh -->

```
SBMLImporter 4.4.1 (Catalyst 17.2.1, OrdinaryDiffEqDefault 2.6.4, Julia 1.13.6)

toy.xml: X -> Y at rate 0.01 X from X = 0.2; event time >= 5 sets X = 0 (exact: X(5) = 0)
  event callback: DiscreteCallback, save_positions = (false, false)
  integrator at t = 5.0 after its callbacks: X = 0.0
  saveat row t = 4.0: X = 0.19215788783046467
  saveat row t = 5.0: X = 0.19024588490014283
  saveat row t = 6.0: X = 0.0

BIOMD0000000571 (Nishio 2008): event time >= 500 sets Glucose = 2e-9 (from 0.2)
  event callback: DiscreteCallback, save_positions = (false, false)
  integrator at t = 500.0 after its callbacks: Glucose = 2.0e-9
  saveat row t = 499.0: Glucose = 0.19999999999998047
  saveat row t = 500.0: Glucose = 0.19999999999998044
  saveat row t = 501.0: Glucose = 1.9999999999999596e-9

REPRODUCED: the event is applied at its time (toy X = 0.0, Glucose = 2.0e-9 right after it), but the saved row at that time holds the state before it (toy X(5) = 0.19024588490014283, Glucose(500) = 0.19999999999998044)
```

## Expected

The solution should have the state after the assignment at the event time: X = 0 at t = 5, Glucose = 2e-9 at t = 500. That's the state the integrator holds right after the step that lands on the event time. The SciML callback docs say "for discontinuous changes like a modification to u to be handled correctly (without error), one should set save_positions=(true,true)", which is also the `DiscreteCallback` default. With the importer's callback rebuilt with `(false, true)` or `(true, true)` (same condition and affect), `saveat` keeps its pre-event row at t = 5 and adds a second point at t = 5 with X = 0 after it, so the last point at the event time is the post-event state.

<!-- kit notes (not part of the issue; `tools/upstream_kits.py file` leaves this out)
Ledger row (after the 0.22.0 snapshot is published): ode-sbml glucose_phosphotransferase_system_nishio2008 auto
catalyst (and catalyst_fbdf), DIFF (attributed). bngsim 0.22.0 release run 2026-12-31 (harness f198ac8): Catalyst's
Glucose is 0.2 at t = 500 where BNGsim, libRoadRunner 2.12.0, COPASI 4.49.313 and AMICI 1.3.0 give 2e-9; every
other cell within 1.1e-5 of a species' peak. Evidence: docs/evidence/catalyst_sbml_event_rows.md.
Settings: our worker src/bench/julia/worker.jl (load_SBML, mtkcompile(ode_model(rn)), saveat = the output grid,
callback = the importer's; each output row is the LAST saved point at that time, so a saved post-event point
would be used). A tstop at the event time changes nothing (the importer already sets one).
Searched for duplicates, 2026-12-31: gh search issues --repo sebapersson/SBMLImporter.jl "save_positions",
"saveat", "trigger", "callback", "event", "output" (30 issues in the repo in all): none about the saved state
at an event time. Closest: #168 (closed; ifelse_to_callback not working as intended).
Not filed: upstream filings are held until the bngsim 0.22.0 release run is published.
-->
