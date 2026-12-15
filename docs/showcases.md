# Showcase demonstrations

A **showcase** is a verified problem whose full protocol is worth keeping, but too
expensive for a routine suite refresh. It is not a separate suite. The spec lists the
capability under `showcase:` and has no suite membership for that capability, so:

- suite selection (`bench run ss-net`, `bench submit ss-net`, release runs) leaves the
  showcase jobs out;
- a run of every job (`bench run`, `bench submit`, `bench plan` with no pattern) leaves
  them out too, while a pattern naming the problem or capability takes them;
- `bench publish`, the staleness check and release publication do not wait for them;
- the jobs remain defined and reproducible, and an explicit pattern runs them;
- `specs.validate` refuses to put a showcase capability back into a routine suite.

A problem may be routine in one capability and a showcase in another. KSR1 is the
example: its 22-minute ODE job is member 10 of `ode-net`, while its 20-dose steady-state
protocol is a showcase.

## KSR1-RAF-MEK inhibitor response (Imoto 2026)

`problems/core/ksr1_raf_mek_inhibitor_response_imoto2026.yaml` keeps the complete
steady-state protocol: 20 doses, each a full relaxation of a 2709-species /
27,457-reaction network, with a 6 h per-engine budget and a 48 h allocation ceiling.
The standard correctness/timing pair took 27 h 50 m in the 0.19.0 run; the AMICI
direct pair is the other long job. This is why it is not in `ss-net`.

Run it explicitly, on a long allocation:

```sh
bench run steady_state/ksr1_raf_mek_inhibitor_response_imoto2026 --kind correctness
bench run steady_state/ksr1_raf_mek_inhibitor_response_imoto2026 --kind timing
# or submit it with a long Slurm config:
bench submit steady_state/ksr1_raf_mek_inhibitor_response_imoto2026 \
    --config slurm.correctness-long.yaml
```

The correctness job solves and judges all 20 doses. Timing solves the four
`timing_points` (RAFi1_0 = 0, 1.2, 5 and 50), not all 20. Results stay under
`results/steady_state/ksr1_raf_mek_inhibitor_response_imoto2026/` and can be gathered
with `bench gather steady_state/ksr1_raf_mek_inhibitor_response_imoto2026`.

The clamped-drug conservation-check finding from the 0.19.0 run is in
[evidence/imoto2026_clamped_drug.md](evidence/imoto2026_clamped_drug.md).

## Pan-cancer drug response (Froehlich 2018)

`problems/core/pan_cancer_drug_response_froehlich2018.yaml` is the PEtab
Froehlich_CellSystems2018 problem: 9,169 conditions and 4,088 sensitivity parameters.
Its full sensitivity calculation is far beyond a routine suite. It is a showcase for
issues #64 and #67, not a `sens-sbml` member.

Run the automatic jobs explicitly:

```sh
bench run sens/pan_cancer_drug_response_froehlich2018
```

The `np_sweep` points are additionally opt-in, because each is a timing job of hours;
name one with its `course-np=` text, for example:

```sh
bench run course-np=10/
```

The sweep's sharded points are opt-in as well, by their `course-shard-np=` text. Each
needs a node's CPUs to itself (see the README):

```sh
bench run course-shard-np=4088-cores=64-
```

## Adding a showcase

1. Keep the problem in `problems/core/` with its pinned source, verification and full
   protocol.
2. Add `showcase: [<capability>]`.
3. Remove that capability's suite membership. If the problem is routine in another
   capability, keep that membership.
4. Document the scientific purpose, expected cost and explicit run command here.
5. Run the ordinary unit tests. `specs.validate` will reject a showcase capability that
   is also a member of a routine suite.