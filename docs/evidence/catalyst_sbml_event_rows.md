# Catalyst.jl reports the state from before an SBML event at the event's output time

ode-sbml member 8, Nishio 2008 (BIOMD0000000571, glucose uptake through the
phosphotransferase system in *E. coli*), has one SBML event: when `time >= 500` it sets
`Glucose` to 2e-9, the glucose depletion of the paper's Fig. 3A. The output grid is
t = 0, 1, ..., 1000, so t = 500 is an output time. In the bngsim 0.22.0 release run
(harness f198ac8, 2026-12-31) Catalyst.jl 17.2.1, the new reference, read DIFF there with
both of its configurations (its default solver and FBDF), while every other reference agrees
with BNGsim. Ratios are of a species' peak, `err / peak`, over the rows each verdict compares:

| engine | worst error / peak | species check |
|---|---:|---|
| libRoadRunner 2.12.0 | 5.4e-6 | pass |
| COPASI 4.49.313 | 6.4e-6 | pass |
| AMICI 1.3.0 | 1.1e-5 | pass |
| run_network (BioNetGen 2.9.7, on the derived network) | 7.5e-4 | pass |
| BioNetGen 3 3.0.0a1 (on the derived network) | 1.4e-4 | pass |
| Catalyst.jl 17.2.1 | 1.0 | Glucose fails |
| Catalyst.jl 17.2.1, FBDF | 1.0 | Glucose fails |

(run_network and BioNetGen 3 run the network derived from the SBML, where the event becomes a
boundary between two run_network phases. Both report Glucose at t = 500 as 0.2, the state
before the event, and the harness leaves that row out of their verdicts: for a derived network,
which side of a phase boundary the row shows is the conversion's convention
([docs/core_suites.md](../core_suites.md)).)

## What the DIFF is

One cell. In both Catalyst configurations, `Glucose` at t = 500 is 0.2, the value from before
the event, where BNGsim, libRoadRunner, COPASI and AMICI give the assigned 2e-9. At every
other output time Catalyst's `Glucose` agrees with BNGsim's (to 1.2e-13 of its peak with the
default solver, 4.7e-11 with FBDF), and every other species is within 7.6e-6 (default) and
1.0e-5 (FBDF) of its peak, as close as AMICI. Read from the run's record
(`results/ode/glucose_phosphotransferase_system_nishio2008/bngsim-vs-run_network-roadrunner-copasi-amici-bng3-catalyst-catalyst_fbdf/auto/correctness.npz`):

| t | BNGsim | libRoadRunner | COPASI | AMICI | Catalyst | Catalyst FBDF |
|---:|---:|---:|---:|---:|---:|---:|
| 499 | 0.2 | 0.2 | 0.2 | 0.2 | 0.2 | 0.2 |
| 500 | 2e-9 | 2e-9 | 2e-9 | 2e-9 | **0.2** | **0.2** |
| 501 | 2e-9 | 2e-9 | 2e-9 | 2e-9 | 2e-9 | 2e-9 |

## Why it is Catalyst's, not a convention

SBML executes the assignments of an event with no delay at the instant its trigger becomes
true; which side of that instant an output row taken exactly there shows, the spec does not
say. The ssa-sbml suite leaves such rows out of every comparison as a convention
([docs/DESIGN.md](../DESIGN.md), `bench.capabilities.ssa_sbml`), because there the references
differ for reasons of their own (libRoadRunner's gillespie fires a time event at its next
reaction). ode-sbml compares the row for every engine that reads the SBML, and on it BNGsim,
libRoadRunner, COPASI and AMICI all report the state after the event.

Catalyst's row is not a convention of its solver either. SciML's documentation of callbacks
says that "for discontinuous changes like a modification to u to be handled correctly
(without error), one should set save_positions=(true,true)", which is the `DiscreteCallback`
default; SBMLImporter overrides it with `(false, false)` (below). With the state after the
assignment saved, Catalyst gives the post-event row like the other SBML readers, and the
harness reads it (below), so this is the importer's choice of what to save, measured the way
every engine is.

## Our harness first

The harness's Catalyst worker (`src/bench/julia/worker.jl`) solves with `saveat` = the output
grid and the importer's own callbacks, and reads each output time's row as the *last* saved
point at that time (`rows`: "the last one there, so after any event at it"). So if Catalyst
saved the state after the event at t = 500, the harness would report it. It does not save one.
The worker passes the importer's callbacks as they are.

## Catalyst alone

[catalyst_sbml_event_rows.jl](catalyst_sbml_event_rows.jl) builds the problem the way the
worker does (`load_SBML`, `mtkcompile`, `saveat` = the grid, the importer's callbacks) and
prints the importer's event callback and the saved points around the event, then solves again
with that callback rebuilt to save the state after its assignment (`save_positions = (false,
true)`, the condition and the assignment unchanged), for Nishio 2008
at member 8's protocol (rtol 1e-6, atol 1e-15) and for a two-species model with an exact
answer, [catalyst_sbml_event_rows_toy.xml](catalyst_sbml_event_rows_toy.xml): X -> Y at rate
0.01 X from X = 0.2, and an event `time >= 5` that sets X = 0, so X(5) = 0 and X(4) = 0.2
e^(-0.04) = 0.19216. It runs on the harness's pinned Julia and packages (`pixi run
fetch-catalyst` installs them under `.cache/julia`), from a checkout:

    J=.cache/julia; scratch=$(mktemp -d)   # what Julia writes goes outside the checkout
    JULIA_DEPOT_PATH="$scratch:$J/depot:" JULIA_PROJECT=src/bench/julia \
      JULIA_PKG_OFFLINE=true $J/julia-1.13.6/bin/julia --startup-file=no \
      docs/evidence/catalyst_sbml_event_rows.jl \
      .cache/models/9410de3b8aff1ec7826b0fd9ff5cbc16647d9709aa5097ddc3a5b14ebeaf5cf5/BIOMD0000000571_url.xml

Its output (cn122, 2026-12-31):

```
Catalyst 17.2.1
SBMLImporter 4.4.1
OrdinaryDiffEqDefault 2.6.4
SciMLBase 3.64.0

== BIOMD0000000571_url.xml: the event (time >= 500.0) assigns Glucose
  event callback: DiscreteCallback, save_positions = (false, false)
  the integrator after the step 371.9976130972942 -> 500.0, its callbacks applied: Glucose = 2.0e-9
  saveat = the output grid, as the benchmark solves it (Success, 1001 saved points for 1001 output times):
    t = 499.0                 Glucose = 0.19999999999998047
    t = 500.0                 Glucose = 0.19999999999998044
    t = 501.0                 Glucose = 1.9999999999999596e-9
    t = 502.0                 Glucose = 1.9999999999999563e-9
  every step saved (Success):
    t = 371.9976130972942     Glucose = 0.19999999999998047
    t = 500.0                 Glucose = 0.19999999999998044
    t = 500.0004432682195     Glucose = 2.0e-9
    t = 500.00044398423864    Glucose = 2.0e-9
  saveat = the output grid, tstops = [500.0] (Success):
    t = 499.0                 Glucose = 0.19999999999998047
    t = 500.0                 Glucose = 0.19999999999998044
    t = 501.0                 Glucose = 1.9999999999999596e-9
    t = 502.0                 Glucose = 1.9999999999999563e-9
  saveat = the output grid, the callback with save_positions = (false, true) (Success, 1003 saved points):
    t = 499.0                 Glucose = 0.19999999999998047
    t = 500.0                 Glucose = 0.19999999999998044
    t = 500.0                 Glucose = 2.0e-9
    t = 501.0                 Glucose = 1.9999999999999596e-9
    t = 502.0                 Glucose = 1.9999999999999563e-9
    the harness's row at t = 500.0 (the last saved point there): Glucose = 2.0e-9

== catalyst_sbml_event_rows_toy.xml: the event (time >= 5.0) assigns X
  event callback: DiscreteCallback, save_positions = (false, false)
  the integrator after the step 2.5 -> 5.0, its callbacks applied: X = 0.0
  saveat = the output grid, as the benchmark solves it (Success, 11 saved points for 11 output times):
    t = 4.0                   X = 0.19215788783046467
    t = 5.0                   X = 0.19024588490014283
    t = 6.0                   X = 0.0
    t = 7.0                   X = 0.0
  every step saved (Success):
    t = 2.5                   X = 0.19506198240566655
    t = 5.0                   X = 0.19024588490014283
    t = 10.0                  X = 0.0
  saveat = the output grid, tstops = [5.0] (Success):
    t = 4.0                   X = 0.19215788783046467
    t = 5.0                   X = 0.19024588490014283
    t = 6.0                   X = 0.0
    t = 7.0                   X = 0.0
  saveat = the output grid, the callback with save_positions = (false, true) (Success, 13 saved points):
    t = 4.0                   X = 0.19215788783046467
    t = 5.0                   X = 0.19024588490014283
    t = 5.0                   X = 0.0
    t = 6.0                   X = 0.0
    t = 7.0                   X = 0.0
    the harness's row at t = 5.0 (the last saved point there): X = 0.0
```

- **The event fires at the right time.** The importer sets a stop at t = 500, so a step ends
  exactly there, and right after that step, its callbacks applied, the integrator holds
  Glucose at 2e-9 (`init` and `step!`): the assignment is applied at t = 500, not a step late.
- **The state after it is never saved.** SBMLImporter 4.4.1 builds the event as a
  `DiscreteCallback` with `save_positions = (false, false)`, so neither the state before nor
  the state after the assignment is saved by the callback; the one point saved at t = 500 is
  the integrator's state on arriving there, before the callback runs. With `saveat`, that is
  the output row. Giving t = 500 as a `tstop` changes nothing.
- **The toy model has the same row.** X at t = 5 is 0.19025 (0.2 e^(-0.05), the value just
  before the assignment), where the exact answer is 0; from t = 6 on it is 0.
- **Saving the state after the assignment gives the post-event row.** With the callback rebuilt
  with `save_positions = (false, true)`, a second point is saved at the event time, after the
  assignment (Glucose 2e-9 at t = 500, X = 0 at t = 5), and it is the last point there, the one
  the harness reads: Catalyst would agree with BNGsim on this member.

So the t = 500 row is Catalyst's own output, read the way the harness reads every engine, and
the DIFF is Catalyst's. It is attributed to Catalyst.jl 17.2.1 (both configurations) in
[published/attributions.yaml](../../published/attributions.yaml); libRoadRunner, COPASI and
AMICI agree with BNGsim on this member, at t = 500 too, so the entries need no BNGsim
version.

## Upstream

[upstream/catalyst/sbml-event-post-state-not-saved](../../upstream/catalyst/sbml-event-post-state-not-saved/),
for sebapersson/SBMLImporter.jl: a kit whose repro runs the two-species model and Nishio 2008
with SBMLImporter alone and reproduces it (2026-12-31); not filed yet (upstream filings are
held until the release run is published).
