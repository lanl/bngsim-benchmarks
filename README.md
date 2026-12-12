# bngsim-benchmarks

Benchmarks and cross-engine correctness checks for
[BNGsim](https://github.com/lanl/bngsim), the embeddable simulation library for
BioNetGen rule-based models.

This repository is new and still being set up. It will hold the harnesses that
measure BNGsim's cost and check its results against other simulators on
published models, so that anyone can re-run them. The comparisons are against
BioNetGen (`run_network`, NFsim), libRoadRunner, AMICI, COPASI and PyBNF.

What runs today: the job machinery, and one capability, ODE simulation, of BNGL
and of SBML models. It compares BNGsim against a registry of reference engines:
BioNetGen's `run_network`, libRoadRunner, COPASI and AMICI. The models are two core
suites of 10 published, verified models each, in [`problems/core/`](problems/core/)
(see [docs/core_suites.md](docs/core_suites.md)), plus one provisional pilot model in
[`problems/pilot/`](problems/pilot/):

- `ode-net`, published BNGL. Each reference reads the same generated network:
  run_network directly, the others via SBML exported from it.
- `ode-sbml`, curated BioModels SBML. BNGsim, libRoadRunner, COPASI and AMICI read the
  pinned SBML itself; run_network reads a network derived from it, where the SBML has
  a faithful BNGL form.

The correctness job passes only when BNGsim agrees with every reference. The timing
job interleaves all the engines in one run and reports each engine's absolute time.
PyBNF is on the roadmap as a further engine.

A second capability, exact stochastic simulation (SSA), compares ensembles of
BNGsim trajectories with ensembles from `run_network`, libRoadRunner and COPASI on
the same generated network, and with exact moments where a model has them. Its
verdict is a statistical test with a stated false-alarm rate, from fixed seeds, so
it is reproducible (see [docs/DESIGN.md](docs/DESIGN.md) §5.3). It runs on two
provisional pilot models for now; its core suite is still to be chosen.

A third, partial scaling (PSA), runs BNGsim's approximate stochastic method at a grid
of critical population sizes N_c. At each N_c it must sample the same law as
`run_network`'s PSA, and where nothing scales, the law of exact SSA. Its departure
from exact SSA, the approximation's error, is measured and reported per N_c, and
flagged where PSA should be accurate; so is its speed-up over exact SSA (see
[docs/DESIGN.md](docs/DESIGN.md) §5.4). It also runs on two provisional pilot models.
A fourth, network-free simulation, runs BNGsim's two network-free engines (`nf_reject`,
embedded NFsim, and `nf_exact`, embedded RuleMonkey) as two settings on the BNG-XML
BNG2.pl writes, against standalone NFsim driven by BNG2.pl through the protocol's own
actions, `rm_driver` (RuleMonkey's own command-line driver for the code BNGsim runs as
`nf_exact`, a same-lineage cross-check), and, where a model's network is finite, exact SSA on it. Its verdict is
the SSA capability's (see [docs/DESIGN.md](docs/DESIGN.md) §5.5). It runs on two
provisional pilot models for now. RuleMonkey is meant to be used inside BNGsim and has no binary release: `pixi
run bench fetch-rulemonkey` downloads its pinned source and builds `rm_driver` with the
environment's compiler (on a cluster, `--download-only` on a node with the network,
then the build on a compute node).

A fifth, forward sensitivities, compares BNGsim's CVODES sensitivities `dx/dp`, with
both of its correctors, against three references: AMICI's forward sensitivities on
SBML exported from the `.net`, central finite differences from `run_network`, and
COPASI's sensitivity task. Its verdict is each semi-scaled sensitivity column's error
as a fraction of its peak, within 1e-3. A reference that disagrees with BNGsim where
another reference agrees with BNGsim is refuted, its own failure, rather than counted
against BNGsim (see [docs/DESIGN.md](docs/DESIGN.md) §5.6). A problem names its
parameter convention (`independent`, `rate_constants` or `fitted`), and its fitted
set also runs as a setting of its own; a protocol is an ordered list of finite
phases (pre-equilibrate, reset a species, stimulate), its sensitivities carried
across each boundary. Its core suite is `sens-net`: ten published BNGL models,
7 to 356 species and 11 to 158 parameters ([docs/core_suites.md](docs/core_suites.md)).

## Goals

- **Runnable by anyone**, from a pinned, documented software environment.
- **One job at a time.** A job is one model × engine × method, so a single
  comparison can be run or re-run on its own.
- **In parallel on a cluster**, as well as serially on a laptop.
- **Published results**, linked from [lanl/bngsim](https://github.com/lanl/bngsim).

The design, and the decisions behind it, are in [docs/DESIGN.md](docs/DESIGN.md).
Building an engine on a platform without a prebuilt artifact (chiefly
linux-aarch64) is covered in [docs/BUILD_NOTES.md](docs/BUILD_NOTES.md).

## Running it

Install [pixi](https://pixi.sh), then, from a checkout of this repository:

```bash
pixi install
```

```bash
pixi run fetch-bionetgen
```

```bash
pixi run fetch-models
```

```bash
pixi run doctor
```

`pixi install` builds the pinned environment, including the bngsim release under
test, and compiles AMICI from a git tag of a fork: AMICI 1.2.0 plus backported upstream
fixes, which every result names as such (see
[docs/BUILD_NOTES.md](docs/BUILD_NOTES.md)). `fetch-bionetgen` downloads BioNetGen
2.9.5 (which bundles NFsim 2.0.1) and checks its sha256.
`fetch-models` downloads every model file the problem specs pin, each from its
repository at a pinned commit, into the git-ignored `.cache/models/`, and checks its
sha256. After that no job needs the network. The step is optional: a job downloads
its own model the first time it needs it. `doctor` prints what every result will
record about the environment, and says READY when nothing is missing.

Then run any part of the suite. A job is one problem, capability, set of engines,
setting and kind (`correctness` or `timing`). Its id reads like
`ode/kinetic_proofreading_hlavacek2001/bngsim-vs-run_network-roadrunner/auto/correctness`,
and any part of an id selects jobs. An opt-in job (marked in `bench list`) runs only when
a pattern names it: the N_p sweep's points need `course-np=` in the pattern.

| command | does |
|---|---|
| `pixi run bench list` | every problem and job |
| `pixi run bench plan` | which jobs have a current result, and which would run |
| `pixi run bench run kinetic_proofreading` | the jobs whose id contains the text, one at a time |
| `pixi run bench run --workers 8` | every job without a current result, correctness jobs 8 at a time |
| `pixi run bench run --budget 9h30m` | stop starting jobs that would not finish within 9.5 hours |
| `pixi run bench run --until slurm` | the same, up to the end of the current Slurm allocation |
| `pixi run bench rescore` | re-score stored correctness results after the verdict changes, without re-simulating |
| `pixi run bench gather` | collect results into `reports/`, with a readable `reports/summary.md` |
| `pixi run bench publish SUITE` | write a complete suite's results, scrubbed of where they ran, to `published/` for committing, with a README for people and the index [`published/README.md`](published/README.md); format in [docs/published_format.md](docs/published_format.md) |
| `pixi run bench publish --index` | regenerate every published README and the index from the committed data |
| `pixi run bench staleness` | which published snapshots are out of date (a newer bngsim on PyPI, or changed members, models, protocols, verdicts, harness or engine pins), and why |
| `pixi run bench sweep list` | the sweeps, kept apart from the suites: BNGsim against one other engine over a whole public corpus, and BNGsim against its own defaults, one setting at a time; see [docs/sweeps.md](docs/sweeps.md) |

Each job writes one file under `results/`, named after its id. A correctness job also
stores the trajectories it compared beside it, as a `.npz`. A result stays
current until something it depends on changes: the model file, the protocol, the
harness, the bngsim build, BioNetGen, the libRoadRunner version, or, for a timing
result, the node type. A correctness result that is out of date only because the
verdict changed is re-scored from its trajectories by `bench rescore`. Run it before
`bench run` or `bench submit`, which would otherwise simulate it again.
Running again runs only what is missing or out of date, so an interrupted run
loses only the jobs in flight. Timing jobs run one at a time unless
`--timing-workers` says otherwise, and only after their correctness job passed.

`pixi run test` runs the unit tests in seconds. `pixi run test-integration`
runs one real pilot problem end to end.

## Running unattended on Slurm

`bench submit` takes the same job selection as `bench run` and submits the jobs
without a current result as one Slurm job array. Jobs are packed into array
tasks that fit the time limit, and each task runs `bench run` on its node until
the end of its allocation.

```bash
cp slurm.example.yaml slurm.yaml
```

Fill in `slurm.yaml` (time limit, CPUs per task, partition, account, ...), and
never commit it: it names local infrastructure, so it is git-ignored. Then, on a
login node:

| command | does |
|---|---|
| `pixi run bench submit --dry-run` | write the job array to `slurm/<time>/` without submitting it |
| `pixi run bench submit` | the same, then submit it with `sbatch` |
| `pixi run bench submit --kind correctness` | correctness jobs only, for nodes that need not be the timing node type |
| `pixi run bench submit --kind timing` | timing jobs only, those whose correctness result is current and lets them run |

Before submitting, `bench submit` downloads and checks every model the array
needs, so compute nodes need no network once `pixi install` has run on the login
node. A job that does not finish within its task's allocation leaves no result;
`bench plan` shows what is left, and the next `bench submit` picks it up.

Measuring a new bngsim release (bump the pin, run every suite and every sweep, collect,
publish) is [docs/release_run.md](docs/release_run.md), driven by `tools/release_run.py`:
`tools/release_run.py go VERSION` does it up to the submitted run.

## Surveying a cluster

Before the first run on a new cluster, describe it with
[`tools/survey_cluster.sh`](tools/survey_cluster.sh). Run it once on a login node
and once on a compute node, inside an allocation:

```bash
bash tools/survey_cluster.sh
```

The script is read-only and takes about a minute. Each run writes a report to
`$HOME/bngsim-cluster-survey-<host>-<timestamp>.txt`, covering:

- CPUs, memory, scratch space and glibc;
- Slurm partitions, limits and accounts;
- containers and toolchains;
- network reachability.

The reports describe local infrastructure, so they stay outside the repository.
Don't commit them.

## License

MIT. See [LICENSE](LICENSE) for the full text and the Triad/LANL copyright notice.

© 2026. Triad National Security, LLC. All rights reserved. This is a Los Alamos National
Laboratory open-source release; LANL software release reference **O5098**.
