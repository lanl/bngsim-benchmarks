# Models whose solution no engine reproduces, and the DIFFs they cause every release

Eight models account for nearly every sweep DIFF that no automatic check can settle. They
are bursting oscillators, a chaotic attractor and a switching system, and on them a
disagreement is not evidence about any engine: a difference in the last bits of a
trajectory becomes a phase shift, and a per-cell comparison then reads a full-amplitude
error. The same eight will do the same thing in 0.22.0, so this file is the part worth
keeping.

Written from the bngsim 0.21.0 release run (harness de8bcaa, 2026-12-22); every number
below comes from the records that run wrote, with no engine re-run.

## The eight

| model | what it is | where it disagrees |
|---|---|---|
| biomd0000000373 | Bertram 2004 pancreatic beta cell (model B), bursting with glycolytic oscillations | settings-ode-sbml, amici-ode-sbml, bngsim-bng3-sbml, rr-sbml |
| biomd0000000376 | Bertram 2007 islet cell oscillations | settings-ode-sbml, settings-sens-sbml, amici-ode-sbml, amici-sens-sbml, bngsim-bng3-sbml, rr-sbml |
| biomd0000000374, 375 | the same calcium-oscillator family | settings-ode-sbml, settings-sens-sbml, bngsim-bng3-sbml, rr-sbml |
| `ph_lorenz_attractor` | the Lorenz attractor | settings-ode-net, settings-sens-net, bngsim-bng3-net, bngsim-run_network, rr-net |
| `eco_coevolution_host_parasite` | host-parasite coevolution cycles | settings-ode-net, settings-sens-net |
| `ml_q_learning` | Q-learning, switching dynamics | settings-ode-net |
| biomd0000000457 | long, tight steady state; a known problem child | settings-sens-sbml, rr-sbml |

## Why this is the models and not the settings

A settings sweep runs BNGsim against BNGsim with one setting changed, so no third engine
can adjudicate and every DIFF needs a person. The agreement rate is what separates the two
explanations, and it is one command:

    pixi run python docs/evidence/settings_agreement.py <run>/results/sweeps

On the 0.21.0 run: **13,810 setting-against-default comparisons actually ran** (another
4,614 are settings this build does not have), of which 13,556 agreed, 228 failed outright
and **26 disagreed**.

| setting | agrees | disagrees | rate |
|---|--:|--:|--:|
| `cc`, `mir`, `dense` | 1530 each | **0** | 0 |
| `exprtk` | 1529 | 1 | 0.07 % |
| `fd` (finite-difference Jacobian) | 1524 | 6 | 0.39 % |
| `klu` | 1524 | 6 | 0.39 % |
| `simultaneous` (sensitivity corrector) | 1423 | 13 | 0.91 % |

Two things follow, and the second is the one that settles it:

1. **Every setting agrees with the default on over 99 % of models**, and three of them --
   the `cc` and `mir` backends and the dense linear solver -- agree on *every* model.
2. **Unrelated settings fail together on the same models.** On biomd0000000373, 374 and 375
   both `klu` and `fd` disagree; on 376 `klu`, `fd` and `exprtk`. These share no code path:
   one changes the linear solver, one how the Jacobian is formed, one how expressions are
   evaluated. A fault in KLU would fail on models whose sparsity structure it touches, not
   on exactly the models where the other two also fail. The script prints this directly as
   "models that disagree in more than one sweep".

The worst cell is also always late and always the oscillating variable: on 373-376 it is
**`n`, the delayed-rectifier gate**, at t = 310,100 s (klu) and 611,100 s (fd) -- hundreds
of bursts in. 374 and 375 drift slowly (err/peak 0.03-0.07) while 373 and 376 are fully out
of phase (0.99-1.0). A solver fault would not sort itself by burst period.

## The corpus says so too, from a tighter experiment

Found after the above, so it is a cross-check rather than its source. `bngsim_adjudication`
in each sweep corpus entry (from bngsim's `ode_jobs.json`) already records:

- **biomd0000000373** (`no_ground_truth`): "Bertram2004 pancreatic beta cell (model B), 7
  rate rules, bursting with glycolytic oscillations ... **Neither engine agrees with itself
  at any tolerance it accepts**: bngsim's runs at rtol 1e-14 and 1e-15 (atol 1e-20) DIFF
  (err/movement 0.69)".
- **biomd0000000376** (`no_ground_truth`): "Bertram2007 islet cell oscillations, 11 rate
  rules ... Neither engine agrees with itself at any tolerance it accepts."
- **biomd0000000374, 375, 827, 876, 951** (`tol`): "Tolerance artifact (both engines
  converge when tightened)." 374's entry names the species this analysis found on its own:
  "the **calcium oscillator's** `n`/`V_membrane` diverge ~9 % peak-relative".

For 373 and 376 that is stronger than anything here: **one engine does not reproduce
itself** at two tolerances it accepts. No comparison on those models can mean anything.

**These adjudications are deliberately not applied.** `docs/sweeps.md`: they are "carried in
each entry as `bngsim_adjudication`, for triage, and **not applied**: every model runs the
sweep's one protocol, and a DIFF is attributed by the sweep's own checks." Nothing in
`src/bench` reads the field. So these DIFFs are meant to appear and be triaged each release;
making the sweep honour the field would be a change to that design, not a bug fix.

## The same models defeat the cross-engine arbitration

The cross-engine sweeps adjudicate a DIFF with a third engine. On 16 of them the third
engine could not: `basis: []`, across six different sweeps. They land on these same models
(373 x3, 376 x4, 375 x2, the Lorenz attractor x3, 480, and biomd0000000075, 117, 829), and
the recorded reasons are the experiments this file argues for, already tried by the
machinery itself:

- "the disagreement persists at tight tolerances" (12)
- "the disagreement persists with a capped step" (11)
- "copasi agrees with neither" (12), "roadrunner agrees with neither" (8)
- "the re-runs at tight tolerances did not both converge" (4)

An arbiter that agrees with neither side is what "no engine reproduces itself here" looks
like from the outside.

## The one exception: biomd0000000480

`settings-ode-sbml`, `fd`, species `s6`: err 1.662e-11 against an allowed 1e-11, with the
peak itself 1.663e-11. The species is numerically zero in both runs and the relative test
has no meaning there. It is the **only** one of the 13 ODE settings disagreements where
BNGsim's own vendored verdict **passes** (`vendored_passed: true`), which is the clean
separator between "the trajectories really differ" and "we compared noise" --
`settings_agreement.py` prints that column for exactly this reason. Filed as
[issue #293](https://github.com/lanl/bngsim-benchmarks/issues/293); it is ours, not BNGsim's.

## What to do with them each release

1. Run `settings_agreement.py` first. If the per-setting rates are near zero and the
   disagreements concentrate on these models, there is nothing new.
2. Check `vendored_passed`. A disagreement where it is **true** is our comparison, not the
   trajectories -- treat it as #293's class.
3. Only a *setting* with a rate out of line with the others, or a model outside this list,
   is a lead worth pursuing.
4. Do not re-derive the oscillator story. Add to the table above instead.
