# Network-free disagreements against NFsim 1.14.3

The network-free snapshots published in November 2026 (bngsim 0.17.2) ran standalone NFsim
1.14.3, the NFsim BioNetGen 2.9.3 bundles. Nine of their DIFFs are NFsim's, or a
convention in which NFsim and RuleMonkey differ from BioNetGen's SSA and BNGsim. This note
records the checks, run on 2026-11-25 against NFsim 2.0.1 (BioNetGen 2.9.4) with the
harness's network-free capability, and with small probe models through BNG2.pl. The 0.20.0
release run used NFsim 2.0.1, where none of these applies, and every non-integer seed
rounded half up as model preparation. The 2.0.2 and 2.0.3 re-checks are at the end.

## Dolan 2015 (`p53_nhej_dolan2015`), both settings: NFsim 1.14.3 ignores the `$` clamp

The model clamps `$Sink`. NFsim 1.14.3 does not hold a `$`-fixed species fixed. On a probe
model with fixed species `Sink` and `X` (40 seeds, t = 2, BNG2.pl's `simulate_nf`):

| engine | Sink | X (fixed at 5) | Y | A |
|---|--:|--:|--:|--:|
| NFsim 1.14.3 (BioNetGen 2.9.3) | 867.70 | 0.78 | 4.22 | – |
| NFsim 2.0.1 (BioNetGen 2.9.4) | 0 | 5 | ~10 | ~135 |
| rm_driver 3.13.0, run_network 2.9.4 (SSA), BNGsim (both settings) | 0 | 5 | ~10 | ~135 |

(A's expected mean is 1000 e^-2 = 135.3.) NFsim 2.0.0's release notes list fixed (clamped)
species among its changes (#60). Against NFsim 2.0.1, Dolan 2015 passes in both settings
(p 0.37 and 0.80).

## Creamer 2012 (`erbb_receptor_signaling_creamer2012`) `nf_reject`: NFsim 1.14.3 does not enforce `+` and `.`

The protocol equilibrates 500 s without ligand, sets `lig` to 1 and runs 300 s. Mean
`AKT_T308` 60-300 s after the ligand:

| engine | trajectories | 60 s | 120 s | 180 s | 240 s | 300 s |
|---|--:|--:|--:|--:|--:|--:|
| NFsim 1.14.3 (the snapshot's) | 100 | 2.5 | 28.2 | 83.1 | 146.2 | 193.6 |
| NFsim 2.0.1 `-no-bscb` (`complex=>0`) | 40 | 2.3 | 28.2 | 80.8 | 143.4 | 191.2 |
| NFsim 2.0.1 | 201 | 1.3 | 18.3 | 57.1 | 108.7 | 154.4 |
| RuleMonkeySession, save, set, load | 150 | 1.5 | 17.5 | 57.0 | 106.9 | 154.1 |
| BNGsim 0.17.2 `nf_reject` (the snapshot's) | 100 | 1.3 | 17.8 | 56.5 | 106.9 | 155.3 |

NFsim 2.0.0 enforces BNGL's `+` and `.` in rules by default (#103, #51); `-no-bscb` restores
1.14.3's behaviour, and reproduces its faster response. NFsim 2.0.1 agrees with BNGsim
(`nf_reject` p 0.47 against it).

## Posner 2004, Mitra 2019, Rohrs 2018, both settings: the seed convention

Each seeds a non-integer count: Posner 2004's ligand 1806.64, Mitra 2019's EGFR 134.87,
Rohrs 2018's LCK 19.703. NFsim (1.14.3 and 2.0.1) and rm_driver 3.13.0 truncate it; BNGsim
(all three methods) and run_network's SSA round it half up. A probe model's seeds start at:

| seed | 1806.6 | 19.703 | 0.5 | 2.5 | 3.5 | 0.999 | 4.5 |
|---|--:|--:|--:|--:|--:|--:|--:|
| NFsim 1.14.3, NFsim 2.0.1, rm_driver 3.13.0 | 1806 | 19 | 0 | 2 | 3 | 0 | 4 |
| BNGsim, run_network 2.9.4 (SSA) | 1807 | 20 | 1 | 3 | 4 | 1 | 5 |

(NFsim's `NFinput.cpp` rounds down on purpose; RuleMonkey 3.13.0's `engine.cpp` truncates
"for NFsim parity".) Given the half-up-rounded seeds, NFsim 2.0.1 agrees with BNGsim in both
settings: Posner 2004 p 0.096 and 0.24, Mitra 2019 0.29 and 0.95, Rohrs 2018 0.32 and 0.17.
Reported as RuleWorld/nfsim#160 and lanl/bngsim#1954.

## Re-check on BioNetGen 2.9.6 / NFsim 2.0.2 (2026-12-20)

- **Seed counts changed.** The probe `A() 1806.64` starts at 1807 on NFsim 2.0.2,
  where 2.0.1 started it at 1806: 2.0.2 rounds half up, as BNGsim and run_network do.
  RuleWorld/nfsim#160's truncation therefore no longer reproduces. The harness still
  rounds every non-integer seed count half up for every engine before any of them reads
  the model, so its inputs are unchanged.
- **The `$` clamp still holds.** The fixed-species probe gives Sink 0 and X 5 at t = 2
  on both 2.9.5 / NFsim 2.0.1 and 2.9.6 / NFsim 2.0.2, with the same seeded trajectory.
  Two Dolan 2015 trajectories also complete with finite values on 2.0.2.
- **Arkin 1998's full circuit runs.** Two NFsim 2.0.2 trajectories complete all 210
  steps with finite values, and the XML BNG2.pl writes matches the harness's.
- **Creamer 2012's `+` / `.` behavior is unchanged.** NFsim 2.0.2's release notes keep
  both enforced by default (`-no-bscb` restores the old behavior). Two seeded trajectories
  on the harness's protocol give the same final `AKT_T308` value on 2.0.1 and 2.0.2.
- **von Dassow 2000's run_network failure is unchanged.** On the same 148-species,
  724-reaction derived network, 2.9.6 fails with CVODE error -4 as 2.9.5 did.

## Re-check on BioNetGen 2.9.7 / NFsim 2.0.3 (2026-12-25)

The same seeds give the same trajectories as on 2.0.2, byte for byte
([bionetgen_2.9.7.md](bionetgen_2.9.7.md)):

- **Seed counts.** The probe's 1806.64, 19.703, 0.5, 2.5, 3.5, 0.999 and 4.5 start at
  1807, 20, 1, 3, 4, 1 and 5, as on 2.0.2.
- **The `$` clamp holds.** The fixed-species probe gives Sink 0 and X 5 at t = 2, and the
  same output as 2.0.2 for each of five seeds.
- **Arkin 1998, Creamer 2012 and Dolan 2015.** Two seeded trajectories of each, on the
  harness's protocol, are identical to 2.0.2's; Arkin's complete all 210 steps.
- **von Dassow 2000's run_network failure is unchanged:** CVODE error -4 on the same
  148-species, 724-reaction derived network.
