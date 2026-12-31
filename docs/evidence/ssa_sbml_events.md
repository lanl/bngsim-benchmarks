# Events under exact SSA: ssa-sbml members 4 and 9

The bngsim 0.19.0 release run (harness d0a299e, 2026-12-05) read DIFF on two ssa-sbml members.
On member 4, Proctor 2017 (BIOMD0000000862 model 0), libRoadRunner disagrees with BNGsim and
COPASI agrees. On member 9, Proctor 2007 (BIOMD0000000087), libRoadRunner and COPASI both
disagree. Each DIFF comes from the reference's own event handling. An independent exact SSA,
written for this check, agrees with BNGsim on both models and refutes each reference on the
cells where it differs. Small models with exact answers isolate each reference's mechanism.

| member | reference | against BNGsim (release run) | against the independent SSA | why |
|---|---|---|---|---|
| 4 | libRoadRunner 2.11.0 | DIFF, p 0.0005, z_max 6.4 | DIFF, p 0.0005, z_max 9.2 | fires a time event at its next reaction after the trigger time |
| 4 | COPASI 4.49.312 | PASS, p 0.43 | PASS, p 0.91 | |
| 4 | BNGsim 0.19.0 | | PASS, p 0.14 | |
| 9 | libRoadRunner 2.11.0 | DIFF, p 0.0005, z_max 59.9 | DIFF, p 0.0005, z_max 99.5 | fires an event already true at t = 0 when the previous run ended with it false |
| 9 | COPASI 4.49.312 | DIFF, p 0.0005, z_max 86.4 | DIFF, p 0.0005, z_max 150.6 | fires an event when a count steps off a whole-number threshold on the false side |
| 9 | BNGsim 0.19.0 | | PASS, p 0.10 | |

Every verdict here is the harness's own test (`bench.stochastic.two_sample_verdict`: a
permutation max-T test on per-cell means and variances, alpha 0.001, 1999 relabellings).

## Our harness first

Before blaming a reference, we checked that every engine ran the same experiment.

- **The same file.** Each engine reads the pinned SBML as it is (`ssa_sbml.prepare` copies it
  into the job): BNGsim through `Model.from_sbml`, libRoadRunner through `RoadRunner(path)`,
  and COPASI through BASICO's `load_model`.
- **Amounts as molecule counts.** Every compartment has size 1, and both models declare
  their substance unit as `item`. Member 4's species have hasOnlySubstanceUnits false,
  which makes no difference at size 1. Member 9's species have it true. COPASI imported both
  in `#`, as each record shows ("quantity_unit": "# (imported as #)"). Every initial amount
  is a whole number, so no count is rounded.
- **Events.** Member 4 (SBML L2V3) has two time events, `time > 3600` and `time > 7200`, each
  with delay 0. Member 9 (SBML L2V1) has nine state events with no delay and no priority.
  SBML Level 2 has no initialValue or persistent; libsbml reads both as true. No event
  assignment reads a value that another simultaneous event changes, except at t = 0 under
  initialValue = false (below). The harness passes no event setting to any engine; none of
  the three has one for its SSA.
- **Protocol.** All three engines run the same grid (0 to 28800 and 0 to 43200, 100 steps)
  with a seed per trajectory, from their own seed blocks. Member 4's output row at t = 7200,
  the instant an event fires, is left out of every comparison (`rows_not_compared`); no
  output row falls at 3600. The compared species are the same SBML ids for every engine:
  8 of member 4's 9 and 53 of member 9's 55 (the constant `Sink`; and `Rad24` and `sink`,
  which nothing changes). The models' SED-ML files set nothing for a stochastic run.
- **libRoadRunner** runs each ensemble on one RoadRunner, with `resetAll()` and a new seed
  before each trajectory, gillespie at fixed output steps (`RoadRunnerSSASBML`). This is how
  libRoadRunner samples an ensemble. A new RoadRunner per trajectory gives the same wrong
  first-trajectory behavior (below), so no other way of driving it would be right.

## How each engine handles events, on small models with exact answers

[ssa_sbml_events.py](ssa_sbml_events.py) runs each model 1000 times per engine, as the harness
does:

    pixi run python docs/evidence/ssa_sbml_events.py 1000

Each event is SBML Level 3 with initialValue = true and persistent = true, and no delay. Y
counts how often it fired. Output from 2026-12-05 (libRoadRunner 2.11.0, COPASI 4.49.312,
bngsim 0.19.0, Intel Xeon E5-2695 v4, Linux):

| model | quantity | exact | libRoadRunner | COPASI | BNGsim |
|---|---|--:|--:|--:|--:|
| time event, b = 0.01 | mean X(200) | 100 | 25.077 +- 1.095 | 99.983 +- 0.313 | 99.605 +- 0.310 |
| time event, b = 0 | mean X(200) | 100 | 0.000 | 0.000 | 100.422 +- 0.312 |
| true at t = 0: X <= 1 | firings | 0 | 1.000 | 0.000 | 0.000 |
| turns false: X > 5 | firings | 0 | 1.000 | 1.000 | 0.000 |
| turns false: X > 5.5 | firings | 0 | 1.000 | 0.000 | 0.000 |
| crosses up: X > 5 | firings | 1 | 1.000 | 1.000 | 1.000 |
| X == 3 | firings | 1 | 1.000 | 6.013 +- 0.158 | 1.000 |
| X < 2 | firings | 0 | 1.000 | 1.000 | 0.000 |

- libRoadRunner on 'true at t = 0: X <= 1': in 954 of its 1000 runs that fire, Y first changes in the output row where X goes 0 -> 1
- libRoadRunner on 'turns false: X > 5': in 959 of its 1000 runs that fire, Y first changes in the output row where X goes 10 -> 9
- COPASI on 'turns false: X > 5': in 957 of its 1000 runs that fire, Y first changes in the output row where X goes 5 -> 4
- libRoadRunner on 'turns false: X > 5.5': in 959 of its 1000 runs that fire, Y first changes in the output row where X goes 10 -> 9
- libRoadRunner on 'X < 2': in 954 of its 1000 runs that fire, Y first changes in the output row where X goes 0 -> 1
- COPASI on 'X < 2': in 893 of its 1000 runs that fire, Y first changes in the output row where X goes 2 -> 3

```
X <= 1 on one RoadRunner, run after run (exact: Y = 0 always):
  first run after loading, to t = 20: X = 9, Y = 1
  next run, to t = 20 (the last one ended at X > 1, the trigger false): X = 18, Y = 1
  next run, to t = 1, seed 3: X = 1, Y = 1 (it ends with the trigger true)
  next run, to t = 20, the same seed as the second run: X = 18, Y = 0
```

In the time-event model, X is made at rate S, an event sets S from 0 to 1 when time > 100,
and a clock reaction 0 -> Z runs at rate b. X(200) is Poisson with mean 100 whatever b is.

- **BNGsim** gets every exact answer.
- **libRoadRunner** checks events only after a reaction fires (`GillespieIntegrator::integrate`
  at v2.11.0). So a time event fires at the next reaction after its time, and never if no
  reaction can happen before it (b = 0). With a new RoadRunner per run, its mean X(200) at
  b = 0.01 is 37.8, and X(200) = 0 in 37.1% of runs. Firing at the next clock reaction
  predicts 36.8 and e^-1 = 36.8% (the kit upstream/roadrunner/gillespie-time-event-late).
  On one RoadRunner, as in the table, it is lower still (25.1). A run with no clock reaction
  before t = 100 starts the interval with the trigger state from the previous run, which
  ended true, so it never sees the trigger turn true (next point).
- **libRoadRunner** also keeps each trigger's last value from the previous run.
  `previousEventStatus` is set to false only when the model is loaded, and `resetAll()` does
  not reset it. So an event whose trigger is true at t = 0 fires at the run's first reaction
  if the previous run ended with it false, or if the run is the first one. The same seed
  then gives Y = 1 or Y = 0, depending only on the run before. Its default integrator
  (cvode) does not fire that event.
- **COPASI** fires an event when a count sits exactly on a whole-number threshold and then
  steps to the false side. X > 5 fires as X goes 5 -> 4, X < 2 as X goes 2 -> 3, and X == 3
  about six times. Moving the threshold to 5.5, which leaves the trigger the same for whole
  counts, stops it. A time event never fires under COPASI when no reaction can happen before
  it (b = 0). No benchmark model has that case, and it is not in the kit.

## Member 4: Proctor 2017 (BIOMD0000000862)

An event sets Signal = 100 at time > 3600, and TF1_mRNA is made at rate 0.01*Signal. Before
the event, the total propensity is about 0.8 per second (miR synthesis and decay), so
libRoadRunner fires the event about a second late. Its release-run DIFF is one cell, the mean
of TF1_mRNA at t = 3744, the first output after the event. The deficit then fades
(t = 4032, z 3.6).

[exact_ssa.py](exact_ssa.py) is a plain-Python direct method that uses libsbml only to read
the file. It fires `time > c` at exactly t = c. We ran it for 10^5 trajectories on the
record's species and grid:

    pixi run python docs/evidence/exact_ssa.py mirna_positive_feedback_osteoarthritis_proctor2017 \
        results/ssa/mirna_positive_feedback_osteoarthritis_proctor2017/bngsim-vs-run_network-roadrunner-copasi/auto/correctness.npz \
        -n 100000 --cells TF1_mRNA@3744,TF1_mRNA@4032,TF1@3744

```
mirna_positive_feedback_osteoarthritis_proctor2017: 100000 independent trajectories; reactions per trajectory: mean 15578, max 20739; events fired per trajectory: ActivateSignal 1, DeactivateSignal 1
  TF1_mRNA at t = 3744: independent 133.2505 +- 0.0365; bngsim 133.1882 +- 0.1149; roadrunner 132.1388 +- 0.1163; copasi 133.1021 +- 0.1146
  TF1_mRNA at t = 4032: independent 344.5104 +- 0.0591; bngsim 344.4901 +- 0.1868; roadrunner 343.5431 +- 0.1866; copasi 344.4159 +- 0.1870
  TF1 at t = 3744: independent 2.9545 +- 0.0055; bngsim 2.9611 +- 0.0174; roadrunner 2.8939 +- 0.0173; copasi 2.9441 +- 0.0175
  bngsim (10000) vs independent: PASS, p = 0.1418, z_max = 3.52 (worst: TF1 variance at t = 6624.0; cells flagged: 0)
  roadrunner (10000) vs independent: DIFF, p = 0.0005, z_max = 9.17 (worst: TF1_mRNA mean at t = 3744.0; cells flagged: {'mean': 1, 'variance': 0})
  copasi (10000) vs independent: PASS, p = 0.9091, z_max = 2.59 (worst: miR_gene mean at t = 25632.0; cells flagged: 0)
```

The independent SSA makes 15578 reactions per trajectory, and BNGsim's record says 15574.
BNGsim and COPASI agree with it, and libRoadRunner does not, in the one cell its late event
touches.

## Member 9: Proctor 2007 (BIOMD0000000087)

Nine events drive the cell cycle and the DNA-damage checkpoint, each on a molecule count.
Among them are G1cyclin > 100 (G1CdkA = 1); ssDNAremoval, Mec1RPAssDNA + RPAssDNA + ssDNA <= 1
(recovery = 1 and the damage counts to 0); SphaseRecoveryCompleted, Rad17Utelo == 0
(recovery = 0); and G2MRecoveryCompleted, G2 == 1 && Rad17Utelo == 0. ssDNAremoval and
SphaseRecoveryCompleted are both true at t = 0. As SBML Level 2 is read (libsbml: initialValue
= true), neither fires then. If both fired at t = 0, their assignments to recovery would
conflict, and SBML leaves the order of simultaneous events open.

    pixi run python docs/evidence/exact_ssa.py telomere_uncapping_checkpoint_proctor2007 \
        results/ssa/telomere_uncapping_checkpoint_proctor2007/bngsim-vs-run_network-roadrunner-copasi/auto/correctness.npz \
        -n 20000 --save independent.npz --cells recovery@432,recovery@864,budscar@43200,G1CdkA@2160,Mec1RPAssDNA@864

```
telomere_uncapping_checkpoint_proctor2007: 20000 independent trajectories; reactions per trajectory: mean 70039, max 1648768; events fired per trajectory: Rad9KinaseActivation 0, ssDNAremoval 32, G2MRecoveryCompleted 7.81, SphaseRecoveryCompleted 0.194, G1CdkActivation 24.8, SCdkActivation 23.9, G2CdkActivation 18.2, MCdkActivation 22.9, CellDeath 0
  recovery at t = 432: independent 0.0650 +- 0.0017; bngsim 0.0640 +- 0.0039; roadrunner 0.7180 +- 0.0071; copasi 0.2612 +- 0.0069
  recovery at t = 864: independent 0.2893 +- 0.0032; bngsim 0.2833 +- 0.0071; roadrunner 0.7785 +- 0.0066; copasi 0.5385 +- 0.0079
  budscar at t = 43200: independent 7.7672 +- 0.0031; bngsim 7.7605 +- 0.0069; roadrunner 7.7710 +- 0.0068; copasi 13.1080 +- 0.0153
  G1CdkA at t = 2160: independent 0.0063 +- 0.0006; bngsim 0.0067 +- 0.0013; roadrunner 0.0067 +- 0.0013; copasi 0.8462 +- 0.0057
  Mec1RPAssDNA at t = 864: independent 0.2372 +- 0.0031; bngsim 0.2315 +- 0.0068; roadrunner 0.2445 +- 0.0069; copasi 0.0000 +- 0.0000
  bngsim (4000) vs independent: PASS, p = 0.101, z_max = 4.29 (worst: RPAssDNA2 mean at t = 19008.0; cells flagged: 0)
  roadrunner (4000) vs independent: DIFF, p = 0.0005, z_max = 99.46 (worst: recovery mean at t = 432.0; cells flagged: {'mean': 5, 'variance': 0})
  copasi (4000) vs independent: DIFF, p = 0.0005, z_max = 150.56 (worst: budscar mean at t = 39744.0; cells flagged: {'mean': 3081, 'variance': 1233})
```

BNGsim agrees with the independent SSA on all 53 species at every output time. In the
release run, libRoadRunner disagrees with BNGsim only on `recovery` at t <= 2160 (5 cells),
and agrees with it on every other species (|z| <= 3.6). COPASI disagrees almost everywhere.
Its budscar, the count of divisions, is 13.1 at t = 43200, where the independent SSA,
BNGsim and libRoadRunner give 7.77, 7.76 and 7.77, and the curators' Fig. 5 shows 8.
COPASI's Mec1RPAssDNA and ssDNA are 0 at every output, and its G1CdkA stays at about 0.85
after the G1 -> S step, where the other engines' falls to 0.

[proctor2007_checks.py](proctor2007_checks.py) takes each reference's DIFF apart:

    pixi run python docs/evidence/proctor2007_checks.py \
        results/ssa/telomere_uncapping_checkpoint_proctor2007/bngsim-vs-run_network-roadrunner-copasi/auto/correctness.npz \
        independent.npz 2000

```
1. recovery at t = 432, by how the trajectory before ended (independent SSA: 0.0650)
| engine | before: ssDNAremoval trigger | before: SphaseRecoveryCompleted trigger | trajectories | P(recovery = 1 at t = 432) |
|---|---|---|--:|--:|
| roadrunner | true | true | 927 | 0.0680 |
| roadrunner | false | true | 2532 | 0.9968 |
| roadrunner | false | false | 540 | 0.5259 |
| roadrunner | (first trajectory) | | 1 | 1 |
| bngsim | true | true | 924 | 0.0714 |
| bngsim | false | true | 2537 | 0.0619 |
| bngsim | false | false | 538 | 0.0613 |
| bngsim | (first trajectory) | | 1 | 0 |
| copasi | true | true | 3999 | 0.2613 |
| copasi | (first trajectory) | | 1 | 0 |

libRoadRunner, the 927 trajectories after one that ended with the ssDNAremoval trigger true:
  vs the independent SSA: PASS, p = 0.9524, z_max = 3.60 (worst: SG2on mean at t = 28944.0)
  vs BNGsim:              PASS, p = 0.6897, z_max = 3.52 (worst: SG2on mean at t = 28944.0)
libRoadRunner, the other 3073, vs the independent SSA: DIFF, p = 0.0005, z_max = 114.52 (worst: recovery mean at t = 432.0)

2. COPASI with every trigger's threshold moved by one half:
  Rad9KinaseActivation: Mec1RPAssDNA >= 800 -> Mec1RPAssDNA > 799.5
  ssDNAremoval: (Mec1RPAssDNA + RPAssDNA + ssDNA) <= 1 -> Mec1RPAssDNA + RPAssDNA + ssDNA < 1.5
  G2MRecoveryCompleted: (G2 == 1) && (Rad17Utelo == 0) -> G2 > 0.5 && Rad17Utelo < 0.5
  SphaseRecoveryCompleted: Rad17Utelo == 0 -> Rad17Utelo < 0.5
  G1CdkActivation: G1cyclin > 100 -> G1cyclin > 100.5
  SCdkActivation: Scyclin > 100 -> Scyclin > 100.5
  G2CdkActivation: G2cyclin > 100 -> G2cyclin > 100.5
  MCdkActivation: Mcyclin > 100 -> Mcyclin > 100.5
  CellDeath: (Mec1RPAssDNA + RPAssDNA + ssDNA) >= 2000 -> Mec1RPAssDNA + RPAssDNA + ssDNA > 1999.5
  budscar at t = 43200: COPASI as published 13.1080, COPASI half-integer 7.7715, independent 7.7672, BNGsim 7.7605
  G1CdkA at t = 2160: COPASI as published 0.8462, COPASI half-integer 0.0115, independent 0.0063, BNGsim 0.0067
  recovery at t = 432: COPASI as published 0.2612, COPASI half-integer 0.0710, independent 0.0650, BNGsim 0.0640
  Mec1RPAssDNA at t = 864: COPASI as published 0.0000, COPASI half-integer 0.2345, independent 0.2372, BNGsim 0.2315
  COPASI half-integer (2000) vs the independent SSA: PASS, p = 0.5882, z_max = 3.84 (worst: SG2on mean at t = 23760.0)
  COPASI half-integer (2000) vs BNGsim:              PASS, p = 0.4878, z_max = 3.65 (worst: ExoXA mean at t = 22896.0)
```

- **libRoadRunner** ran its 4000 trajectories in order on one RoadRunner, so each one
  started from the trigger state the one before it left behind. After a run that ended with
  ssDNAremoval's trigger false, the event fires at the next run's first reaction, and
  recovery is 1 at t = 432 in 99.7% of runs. When SphaseRecoveryCompleted's trigger also
  ended false, both events fire, and recovery is 1 in about half the runs. After a run that
  ended with ssDNAremoval's trigger true, it does not fire, and recovery is 1 in 6.8% of
  runs, as in the independent SSA (6.5%). BNGsim and COPASI show no such dependence. The 927
  libRoadRunner runs of that last kind agree with the independent SSA and with BNGsim on
  every cell. So libRoadRunner's whole DIFF is the stale trigger state.
- **COPASI**, given the same model with each trigger's threshold moved by one half, agrees
  with the independent SSA and with BNGsim. Every count in the model is a whole number, so
  `G1cyclin > 100.5` is the same trigger as `G1cyclin > 100`, and `Rad17Utelo < 0.5` the same
  as `Rad17Utelo == 0`. G2 is 0 or 1, since exactly one of G1, S, G2 and M is 1, so `G2 > 0.5`
  is the same as `G2 == 1`. So COPASI's whole DIFF is how it handles a whole-number threshold.

## Re-check on the bngsim 0.20.0 run

The bngsim 0.20.0 release run (harness 318bcce, 2026-12-15) ran libRoadRunner 2.12.0 and
COPASI 4.49.313. The attributions above name 2.11.0 and 4.49.312, so they no longer applied,
and both members read DIFF again. [same_ensembles.py](same_ensembles.py) compares the two
published snapshots, with no new run:

    python3 docs/evidence/same_ensembles.py published/ssa-sbml/bngsim-0.19.0-a8bc81b4e217 \
        published/ssa-sbml/bngsim-0.20.0-ffa0ddc5ec43 mirna_positive_feedback_osteoarthritis_proctor2017
    python3 docs/evidence/same_ensembles.py published/ssa-sbml/bngsim-0.19.0-a8bc81b4e217 \
        published/ssa-sbml/bngsim-0.20.0-ffa0ddc5ec43 telomere_uncapping_checkpoint_proctor2007

```
mirna_positive_feedback_osteoarthritis_proctor2017
  bngsim 0.19.0 -> 0.20.0: final means and variances the same
  copasi 4.49.312 -> 4.49.313: final means and variances the same
  roadrunner 2.11.0 -> 2.12.0: final means and variances the same
  copasi vs bngsim:
    old: PASS, worst miR_gene_TF1 mean at t = 4320.0, z 3.002299890495274, flagged 0 mean / 0 variance, p 0.43478260869565216
    new: PASS, worst miR_gene_TF1 mean at t = 4320.0, z 3.002299890495274, flagged 0 mean / 0 variance, p 0.43478260869565216  (the same)
  roadrunner vs bngsim:
    old: DIFF, worst TF1_mRNA mean at t = 3744.0, z 6.411461357402222, flagged 1 mean / 0 variance, p 0.0005
    new: DIFF, worst TF1_mRNA mean at t = 3744.0, z 6.411461357402222, flagged 1 mean / 0 variance, p 0.0005  (the same)
telomere_uncapping_checkpoint_proctor2007
  bngsim 0.19.0 -> 0.20.0: final means and variances the same
  copasi 4.49.312 -> 4.49.313: final means and variances the same
  roadrunner 2.11.0 -> 2.12.0: final means and variances DIFFERENT
  copasi vs bngsim:
    old: DIFF, worst budscar mean at t = 39744.0, z 86.42974643176315, flagged 2990 mean / 1266 variance, p 0.0005
    new: DIFF, worst budscar mean at t = 39744.0, z 86.42974643176315, flagged 2990 mean / 1266 variance, p 0.0005  (the same)
  roadrunner vs bngsim:
    old: DIFF, worst recovery mean at t = 432.0, z 59.93335311760549, flagged 5 mean / 0 variance, p 0.0005
    new: DIFF, worst recovery mean at t = 432.0, z 59.9723188393577, flagged 5 mean / 0 variance, p 0.0005
```

- **BNGsim 0.20.0 ran the same ensembles as 0.19.0**, from the same seeds. Its final means
  and variances match to the last digit on both members. COPASI's ensembles did not change
  either, and its verdicts against BNGsim, which test every cell, also match to the last
  digit. So BNGsim's ensemble did not change in any tested cell, and the independent exact
  SSA's agreement with BNGsim 0.19.0 (p 0.14 and 0.10) holds for 0.20.0. The independent SSA
  was not run again.
- **libRoadRunner 2.12.0, member 4**: its ensemble and its verdict are 2.11.0's. It still
  fires the 3600 s event late.
- **libRoadRunner 2.12.0, member 9**: its ensemble moved slightly. 16 of 53 species
  differ at t = 43200, each by less than 0.05 in its mean. Its DIFF is the one attributed:
  5 mean cells flagged, the worst recovery at t = 432, **z 59.76 in the snapshot that
  shipped** (2.11.0's was 59.93). The transcript above is the publication cut of 2026-12-15,
  which recorded 59.97; the publication was re-cut on 12-16 after this job ran again, on the
  same 5 cells, with BNGsim's and COPASI's ensembles the same in both cuts. Quote 59.76 for
  this snapshot: 59.97 is the number that got copied into the attribution entry and had to be
  corrected a release later. The 0.21.0 re-check below gives a third value at this one
  version, which is the point of it.
- **COPASI 4.49.313, member 9**: its ensemble and its verdict are 4.49.312's. It still fires
  on whole-number thresholds.

Each DIFF is attributed again for the new reference version in
[published/attributions.yaml](../../published/attributions.yaml), and the member 9 entries
name BNGsim 0.20.0.

## Re-check on the bngsim 0.21.0 run

The bngsim 0.21.0 release run (harness de8bcaa, 2026-12-22) ran the same references as
0.20.0, libRoadRunner 2.12.0 and COPASI 4.49.313, and both members read DIFF again. Member 9
is the run's one `needs_human`: every reference that runs there disagrees with BNGsim, so the
member 9 entries hold only for the BNGsim versions they name. `same_ensembles.py` answers
whether 0.21.0 is one of them, from the published snapshot and the run's own records, with no
new run:

    python3 docs/evidence/same_ensembles.py published/ssa-sbml/bngsim-0.20.0-ffa0ddc5ec43 \
        /vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.21.0 \
        mirna_positive_feedback_osteoarthritis_proctor2017
    python3 docs/evidence/same_ensembles.py published/ssa-sbml/bngsim-0.20.0-ffa0ddc5ec43 \
        /vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.21.0 \
        telomere_uncapping_checkpoint_proctor2007

```
mirna_positive_feedback_osteoarthritis_proctor2017
  bngsim 0.20.0 -> 0.21.0: final means and variances the same
  copasi 4.49.313 -> 4.49.313: final means and variances the same
  roadrunner 2.12.0 -> 2.12.0: final means and variances the same
  copasi vs bngsim:
    old: PASS, worst miR_gene_TF1 mean at t = 4320.0, z 3.002299890495274, flagged 0 mean / 0 variance, p 0.43478260869565216
    new: PASS, worst miR_gene_TF1 mean at t = 4320.0, z 3.002299890495274, flagged 0 mean / 0 variance, p 0.43478260869565216  (the same)
  roadrunner vs bngsim:
    old: DIFF, worst TF1_mRNA mean at t = 3744.0, z 6.411461357402222, flagged 1 mean / 0 variance, p 0.0005
    new: DIFF, worst TF1_mRNA mean at t = 3744.0, z 6.411461357402222, flagged 1 mean / 0 variance, p 0.0005  (the same)
telomere_uncapping_checkpoint_proctor2007
  bngsim 0.20.0 -> 0.21.0: final means and variances the same
  copasi 4.49.313 -> 4.49.313: final means and variances the same
  roadrunner 2.12.0 -> 2.12.0: final means and variances DIFFERENT
  copasi vs bngsim:
    old: DIFF, worst budscar mean at t = 39744.0, z 86.42974643176315, flagged 2990 mean / 1266 variance, p 0.0005
    new: DIFF, worst budscar mean at t = 39744.0, z 86.42974643176315, flagged 2990 mean / 1266 variance, p 0.0005  (the same)
  roadrunner vs bngsim:
    old: DIFF, worst recovery mean at t = 432.0, z 59.75810105373661, flagged 5 mean / 0 variance, p 0.0005
    new: DIFF, worst recovery mean at t = 432.0, z 59.83597200362681, flagged 5 mean / 0 variance, p 0.0005
```

- **BNGsim 0.21.0 ran 0.20.0's ensembles**, on both members: final means and variances the
  same to the last digit, from the same seeds. 0.21.0 changed BNGsim's codegen defaults, and
  its SSA sampling on these two models is unchanged by them. So the independent exact SSA's
  agreement with BNGsim (p 0.14 on member 4, p 0.10 on member 9) holds for 0.21.0, and
  nothing here needs the SSA run again.
- **COPASI 4.49.313, member 9**: its ensemble did not change, and its verdict against BNGsim
  reproduces to the last digit -- budscar at t = 39744, z 86.42974643176315, 2990 of 4284
  tested mean cells flagged. A verdict identical over that many cells is the strongest
  statement available without a new reference run that neither its ensemble nor BNGsim's
  moved anywhere the test looks. It still fires on whole-number thresholds, and budscar, the
  division count, is still 13.1 where the independent SSA gives 7.77, BNGsim 7.76 and
  libRoadRunner 7.77, against the curators' 8.
- **libRoadRunner 2.12.0, member 9**: its ensemble moved again, at a version that did not.
  The DIFF is the attributed one -- 5 mean cells flagged, the worst `recovery` at t = 432 --
  and its z is now the third value this one version has given on these seeds: 59.97 (the
  publication cut of 2026-12-15), 59.76 (the 0.20.0 snapshot that shipped, re-cut 12-16 after
  the job ran again) and 59.84 (this run). BNGsim's and COPASI's ensembles are identical
  across all three. An ensemble that moves when the model, the seeds, the engine version and
  the harness all stay put is reading something outside them, which is what the attribution
  says it reads: `resetAll()` does not clear a trigger's last value, so each trajectory starts
  from the state the one before it left behind and the ensemble depends on the order its
  trajectories ran in. This run is evidence for the cause, not just a re-check of it.
- **libRoadRunner 2.12.0, member 4**: ensemble and verdict unchanged from the published
  0.20.0 snapshot (TF1_mRNA at t = 3744, z 6.411461357402222, one cell). It still fires the
  3600 s event late. COPASI agrees with BNGsim there (p 0.43, unchanged), so that member's
  entry stands on its own whatever BNGsim returns.

The member 9 entries in [published/attributions.yaml](../../published/attributions.yaml) name
BNGsim 0.21.0 alongside 0.20.0 on the strength of the first point above. No upstream filing
is new: both causes were filed from the 0.19.0 run.

## Re-check on the bngsim 0.22.0 run

The bngsim 0.22.0 release run (harness f198ac8, 2026-12-31) ran the same two references
again, libRoadRunner 2.12.0 and COPASI 4.49.313, and added Catalyst.jl 17.2.1. Member 9 is
again the run's `needs_human` for this suite: Catalyst does not run it (SBMLImporter refuses
its gated triggers, "Events with gated triggers (if, and, xor) are not supported", a crash
on the reference-failure ledger), so every reference that does run there disagrees with
BNGsim, and the member 9 entries hold only for the BNGsim versions they name. The same
check, from the two runs' own records, with no new run:

    python3 docs/evidence/same_ensembles.py \
        /vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.21.0 \
        /vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.22.0 \
        mirna_positive_feedback_osteoarthritis_proctor2017
    python3 docs/evidence/same_ensembles.py \
        /vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.21.0 \
        /vast/projects/antigenaut/users/wish/bngsim-release/run-bngsim-0.22.0 \
        telomere_uncapping_checkpoint_proctor2007

```
mirna_positive_feedback_osteoarthritis_proctor2017
  bngsim 0.21.0 -> 0.22.0: final means and variances the same
  catalyst None -> 17.2.1: final means and variances DIFFERENT
  copasi 4.49.313 -> 4.49.313: final means and variances the same
  roadrunner 2.12.0 -> 2.12.0: final means and variances the same
  catalyst vs bngsim:
    old: (none)
    new: PASS, worst miR variance at t = 5472.0, z 3.972877309620153, flagged 0 mean / 0 variance, p 0.02197802197802198
  copasi vs bngsim:
    old: PASS, worst miR_gene_TF1 mean at t = 4320.0, z 3.002299890495274, flagged 0 mean / 0 variance, p 0.43478260869565216
    new: PASS, worst miR_gene_TF1 mean at t = 4320.0, z 3.002299890495274, flagged 0 mean / 0 variance, p 0.43478260869565216  (the same)
  roadrunner vs bngsim:
    old: DIFF, worst TF1_mRNA mean at t = 3744.0, z 6.411461357402222, flagged 1 mean / 0 variance, p 0.0005
    new: DIFF, worst TF1_mRNA mean at t = 3744.0, z 6.411461357402222, flagged 1 mean / 0 variance, p 0.0005  (the same)
telomere_uncapping_checkpoint_proctor2007
  bngsim 0.21.0 -> 0.22.0: final means and variances the same
  copasi 4.49.313 -> 4.49.313: final means and variances the same
  roadrunner 2.12.0 -> 2.12.0: final means and variances DIFFERENT
  copasi vs bngsim:
    old: DIFF, worst budscar mean at t = 39744.0, z 86.42974643176315, flagged 2990 mean / 1266 variance, p 0.0005
    new: DIFF, worst budscar mean at t = 39744.0, z 86.42974643176315, flagged 2990 mean / 1266 variance, p 0.0005  (the same)
  roadrunner vs bngsim:
    old: DIFF, worst recovery mean at t = 432.0, z 59.83597200362681, flagged 5 mean / 0 variance, p 0.0005
    new: DIFF, worst recovery mean at t = 432.0, z 59.874918774391666, flagged 5 mean / 0 variance, p 0.0005
```

- **BNGsim 0.22.0 ran 0.21.0's ensembles**, on both members: final means and variances the
  same to the last digit, from the same seeds. So the independent exact SSA's agreement with
  BNGsim (p 0.14 on member 4, p 0.10 on member 9) holds for 0.22.0 too.
- **COPASI 4.49.313, member 9**: ensemble unchanged, and its verdict against BNGsim is the
  same to the last digit for the third run running (budscar at t = 39744, z
  86.42974643176315, 2990 of 4284 tested mean cells flagged). It still fires on
  whole-number thresholds.
- **libRoadRunner 2.12.0, member 9**: its ensemble moved once more at the same version, to
  z 59.87 (after 59.97, 59.76 and 59.84), on the same 5 cells, the worst `recovery` at
  t = 432, while BNGsim's and COPASI's did not move: the trigger state `resetAll()` leaves
  behind, as attributed.
- **Member 4**: libRoadRunner's DIFF is unchanged to the last digit (TF1_mRNA at t = 3744, z
  6.411461357402222, one cell); COPASI still agrees with BNGsim (p 0.43, unchanged), and so
  does the new reference, Catalyst.jl's JumpProcesses ensemble (p 0.022, no cell flagged).

The member 9 entries in [published/attributions.yaml](../../published/attributions.yaml) name
BNGsim 0.22.0 alongside 0.20.0 and 0.21.0 on the strength of the first point. No upstream
filing is new.

## Upstream

- libRoadRunner, time events: [upstream/roadrunner/gillespie-time-event-late](../../upstream/roadrunner/gillespie-time-event-late/)
- libRoadRunner, trigger state across runs: [upstream/roadrunner/gillespie-event-trigger-state](../../upstream/roadrunner/gillespie-event-trigger-state/)
- COPASI, whole-number thresholds: [upstream/copasi/ssa-whole-number-trigger](../../upstream/copasi/ssa-whole-number-trigger/)
