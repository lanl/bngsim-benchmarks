# Re-running the suites for a new bngsim release

Every bngsim release is measured the same way: bump the pin, run every suite, every
sweep, the standards conformance sets (DSMTS, discontinuity, SBML semantic and
sensitivity conformance) and parameter sharding, collect the results, publish them.
`tools/release_run.py` does each step (the sweeps' own steps are
`tools/sweeps_run.py`'s, which it calls). A person starts each one with a single command
and reviews what needs judgment: two pull requests (the bump, then the results) and any
disagreement the run finds that no one has explained yet.

| step | command | needs a person for |
|---|---|---|
| 1. notice | `tools/release_run.py check` (daily) | nothing; it exits 10 when a release waits |
| 2. bump | `tools/release_run.py bump 0.19.0` | the bump PR: lock, verdict code, doctor, tests |
| 3. run | `tools/release_run.py launch 0.19.0` (after the bump is merged), then `tools/sweeps_run.py launch 0.19.0` | nothing; each mails its report. The suites' launch also submits the opt-in DSMTS and discontinuity jobs and the parameter-sharding jobs. |
| 4. watch | `tools/release_run.py status 0.19.0` | nothing |
| 5. review | read the run report, the sweeps' report, `reports/dsmts-correctness.json` and `reports/discontinuity-correctness.json` | each disagreement that stands, each new reference failure |
| 6. publish | `tools/release_run.py publish 0.19.0` | the results PR (suites, sweeps, standards sets and sharding). Publish runs the SBML semantic and sensitivity-conformance commands on a compute node first when their results are missing or stale. |

A publication is cut at the run's own commit, so it presents the results with the code
that measured them. When a *presentation* fix lands after the run began -- a column's
wording, a heading, what a row is called -- `publish 0.19.0 --commit <ref>` renders the
same results with that commit's code instead, and the pull request's body says which
commit measured and which presented. For an unattended release, record it in the run
first (`publish-commit 0.19.0 origin/main`): the autopilot runs `publish` with no
arguments of its own and reads it from `RUN.json`; `publish-commit 0.19.0` with no
commit takes it back. It is not a way to re-judge results: code that changes a verdict
or a job's definition stales them, and `bench publish` then refuses them as not
current.

`tools/release_run.py go 0.19.0` does steps 2 and 3 in one command: it bumps, pushes the
branch, opens the bump PR, and once the PR is merged launches the run (the suites and
standards sets), then the sweeps (with `--merge-on-green`, it waits for the PR's CI and merges it
itself). Otherwise
nothing is pushed for you: `bump` and `publish` commit on a new branch and print the `git
push` and `gh pr create` lines.

## Autopilot: the whole release, unattended

```
tools/release_run.py autopilot 0.21.0           # start it; safe to run again
tools/release_run.py next 0.21.0                # what it would do now, in one line
tools/release_run.py autopilot 0.21.0 --stop    # stop it
```

`autopilot` submits one small Slurm job, the *tick*. A tick queues the next tick first
(to start 30 minutes after it ends, whatever becomes of it), then takes the one step the
release needs now, then ends. So the release goes on through disconnects and the end of
the session that started it, and no one manages its jobs. Each tick decides afresh from
what the driver's own steps leave behind: origin/main's pin, the pull requests, RUN.json
and SWEEPS.json, Slurm's accounting and the run's report.

`next` prints that one step and exits with its kind:

| line | exit | what the tick does |
|---|---|---|
| `RUN: <step>` | 0 | runs it: `go VERSION --merge-on-green` (bump, pull request, merge on green CI, launch, sweeps), `collect`, `launch --resume` and the sweeps' `--resume` (up to 4 rounds), `publish`, push and open the results pull request, merge it on green CI |
| `WAIT: <why>` | 10 | nothing: jobs or CI are still running |
| `PERSON: <what>` | 20 | mails you once, then looks again every 2 hours; it goes on once what the line names is settled (for a finding in a core suite: attribute it on main and pin that commit with `publish-commit`, or file it, then `tools/release_run.py report --run <run>`) |
| `DONE: <what>` | 30 | mails you the sweeps' report and stops ticking |

It stops for a person only for what a person must decide: a reference engine behind its
newest release before the launch (a release is measured against the newest engines, so
bump the engine on main first, and the autopilot goes on at its next tick; or write
`<home>/autopilot-bngsim-VERSION/ENGINES-OK` to run on the pins as they are; AMICI counts
as behind only by `check`'s backport rule; an engine whose newest release cannot be looked
up is not known to be current, so the tick waits and looks again; a run worktree made but
never launched is judged by its own pins, since go resumes it at its commit), a bump that
is not clean, CI
that fails, a pull request closed by hand, a disagreement that stands in a core suite
(`needs_human` in the run report), BNGsim wrong there otherwise, jobs still without a
result after 4 rounds, a launch that keeps submitting nothing, a results pull request
that leaves out a suite, standards set or sweep, and any step or check that errs (each
mailed once). Publish lists what it could not include under "Not published" in the pull
request's body; the pages show only the shown release, so a section left out would drop
off them. Publish it into the pull request and take its line out of the body (the tick
then merges on green), or merge the pull request by hand as it is. This covers a sweep
still without a result after 4 rounds. A sweep's findings do not stop it: each sweep is
published with them (its row on the results page says how many models were left out, and
why), and the mail at DONE lists them, with any units that fit no allocation. New
reference failures do not stop it either; they are results
(published/reference-failures.md).

The tick job is small (2 CPUs, never requeued, one at a time by a lock in its
directory). A step that installs an environment or imports the engines runs without the
tick's Slurm variables, so the driver puts it on a compute node of its own size, as it
does from a login node. `autopilot --stop` cancels the queued tick and lets a running one
finish its step.

Its files are in `<home>/autopilot-bngsim-VERSION/`: `log.jsonl` (every decision and
step, with its exit code), `steps/` (each step's full output), `tick-<job>.log` (each
tick job's output), `mailed.json` (the PERSON lines already mailed), and `STOP` and
`DONE` markers. It needs, on the compute nodes, access to GitHub (`gh` logged in) and
PyPI, and `mail`; the tick job runs on the correctness config's partition, account and
QOS. Slurm's `scrontab` is not used, since some clusters disable it.

### The watch: start the autopilot when a release comes out

```
tools/release_run.py watch                  # start it; safe to run again
tools/release_run.py watch-tick --dry-run   # what it would do now, in one line
tools/release_run.py watch --stop           # stop it
```

The autopilot takes a release once someone starts it. The watch starts it. `watch`
submits one small Slurm job that queues its successor (6 hours later, whatever becomes
of it) and then looks once, as `check` does (step 1):

| it sees | it does |
|---|---|
| a bngsim release on PyPI newer than main's pin, not skipped on purpose | starts that release's autopilot (`autopilot VERSION`) and mails you once |
| main pins a release no published suite has measured | the same |
| that release's autopilot already ticking | nothing |
| another release's autopilot ticking | mails you once and waits: one release at a time (a second `go` would bump the same pin and launch a second run) |
| that release's autopilot stopped by hand (its `STOP` file) or DONE | mails you once and leaves it |
| a bump or run of that release under `<home>` that no autopilot made (a person's) | mails you once and leaves it; `autopilot VERSION` hands it over |
| no release waiting, but the staleness workflow's issue is open (a change merged since left published suites out of date) | runs `refresh` for the pinned release (below), unless any release's autopilot is ticking |
| a reference engine behind its newest release | mails you once for each engine release, beside whatever it does about bngsim |
| nothing waiting | nothing |

Run the watch from a checkout of its own, which the autopilots it starts then run from
too: a linked worktree, with your checkout's `.cache` (its BioNetGen: the fingerprint
reads BioNetGen from the checkout's `.cache`, and bump and run worktrees link theirs to
it):

```
git -C <your checkout> worktree add --detach <home>/driver origin/main
ln -s <your checkout>/.cache <home>/driver/.cache
python3 <home>/driver/tools/release_run.py watch --repo <home>/driver \
  --configs <your checkout> --home <home>      # the slurm configs are local files
```
 Each look first fast-forwards that
checkout to `origin/main` (never a main checkout: only a linked worktree), so a driver fix merged there takes effect with no one pulling:
only when it is `main` or a detached HEAD that `origin/main` is ahead of, with no local
changes to tracked files, and no release's autopilot is ticking (a release in flight
keeps the driver it started with). Never run anything else from it: a checkout that test
jobs or worktree environments run from must not move under them, and a `pixi.lock` that
changes reinstalls its environment. A checkout it cannot move (another branch, local
changes) is mailed once; `watch-tick --dry-run` only says what it would move.

A release whose autopilot chain died (no tick queued, no `DONE`, no `STOP`) is started
again at the next look. The watch sees only runs under its own `<home>`: a run made by
hand elsewhere (another `--home`, a `--run` outside it) looks like none, so stop the
watch while you run a release that way. An error is mailed once, and again after a look
that goes all the way through; a look job that never got as far as reporting (no python,
an import or syntax error, an option the checkout no longer has) is mailed each time. The look job is as small as a tick (2 CPUs, an hour's limit,
never requeued, one at a time by a lock) and runs on the correctness config's partition,
account and QOS. Its files are in `<home>/watch/`: `log.jsonl` (every look), `mailed.json`,
`tick-<job>.log`, `watch.sbatch` and `STOP`. It needs what the autopilot needs on the
compute nodes: `gh` logged in, PyPI, and `mail`.

### Refresh: a published release after a change that only re-scores it

```
tools/release_run.py refresh 0.21.0             # one step per call; the watch calls it
tools/release_run.py refresh 0.21.0 --no-push   # commit it, look before it is pushed
```

A release's autopilot ends when its results merge. A change merged after that can leave
the published suites out of date without anything having been measured differently: a
new verdict version (`ode.VERDICT_VERSION`) or new vendored verdict code. Their stored
trajectories only need scoring again. `refresh` does it, one step per call:

1. A refresh pull request (branch `refresh-bngsim-VERSION`) already open: it waits up to
   45 minutes for CI and merges it on green (at the head CI passed). A failure, or one
   closed by hand, is an error for a person.
2. A refresh committed but not pushed: it pushes it and opens the pull request.
3. Otherwise, on a compute node, `bench staleness --offline --json` in the driver
   checkout (which must be `origin/main`, clean: the watch keeps it there) says which suites are out of date and
   why. If every reason is `verdict changed` or `vendored verdict code is now ...`, and
   every snapshot is of VERSION, it runs `bench rescore` on those suites in the run's
   results (`<home>/run-bngsim-VERSION/results`, or `--results`), publishes them into a
   new worktree `<home>/refresh-bngsim-VERSION` at main, keeps each manifest's
   `release_run_cost` (re-scoring costs the run nothing), regenerates `upstream/PLAN.md`,
   commits, and pushes. Any other reason (a model, a protocol, an engine, a member) needs
   the suite measured again: `refresh` stops and names it, and the watch mails it once.

The sweeps are not refreshed: they cannot be re-scored (docs/DESIGN.md 6.2), and the
staleness check does not look at them, so they keep their verdicts until the next run.

The sections below are the steps it takes, for a person who wants to take one by hand.

## Before the first run

The driver needs Python 3.11 and PyYAML: any `python3` that has it, or the
environment's (`pixi run python tools/release_run.py ...`). It reads the local Slurm
settings from the checkout it is run from (`--configs` names another directory). These
files are git-ignored, because they name local infrastructure:

| file | used for | template |
|---|---|---|
| `slurm.yaml` | timing arrays, on the one node type timing is published for | `slurm.example.yaml` |
| `slurm.correctness.yaml` | correctness arrays, on any nodes | `slurm.correctness.example.yaml` |
| `slurm.correctness-long.yaml` (optional) | correctness units longer than one allocation of the above | the same, with a longer QOS and `time_limit` |
| `slurm.timing-long.yaml` (optional) | timing units longer than one allocation of `slurm.yaml` | `slurm.yaml`, with a longer QOS and `time_limit` |

`slurm.yaml` must set `node_type` (and the `constraint` that selects it), so every timing
result is judged on the node type it ran on. Without a long config, a unit too long for
the normal one is recorded in the run manifest as not fitting and is not submitted.

Unless `launch --timing-pool configured` says otherwise, launch replaces the partition,
constraint, node type and CPUs per task of `slurm.yaml` (and `slurm.timing-long.yaml`)
with a timing pool it chooses (section 3), in the run's own copies of the files; the
checkout's files are never changed. `pool_partitions` in `slurm.yaml` lists the
partitions it may choose from (the default is the three this repository's runs have
used: `scaling`, `general`, `skylake-gold`). Each CPU model's node type is read once, on
one of its nodes, and kept in `node-types.json` in `$BENCH_RELEASE_HOME`; a model that a
timing config already pairs with its `node_type` is not read again.

The bump, run and publish worktrees go in the **runs home**: `--home`, else
`$BENCH_RELEASE_HOME`, else `../bngsim-release` beside the checkout. A worktree gets a
`.cache` symlink to the checkout's, so the downloaded models and BioNetGen
are shared. Each run worktree holds an environment of its own (about 2 GB) and every raw
record and stored trajectory of its suites and sweeps, so on a cluster whose home
directories have a small quota, put the runs home on project storage. Set it in the shell
profile, so that every step finds the same runs (a run's jobs are given its worktree's
path, and need nothing else):

```
export BENCH_RELEASE_HOME=/path/to/project/storage/bngsim-release
```

The checkout can stay where it is: a run worktree is a git worktree of it, and the
runs home can be on another file system. Planning reads the wall times of every run in
the runs home and, when that is not the default one, of the runs in the default one
too, so runs made before the home moved still plan the next (section 3).

On a login node, every step that installs the environment or imports the engines runs
on a compute node, through `srun` on the correctness config's partition. Inside an
allocation, it runs where it is.

## 0. Everything at once: `go VERSION`

```
tools/release_run.py go 0.19.0                    # stops at the open bump PR
tools/release_run.py go 0.19.0 --merge-on-green   # waits for its CI, merges, launches
```

runs the steps below in order, each only if it has not happened yet, so running `go`
again picks up where it stopped:

1. `check` (printed, for the record: bngsim and the reference engines);
2. `bump VERSION`, unless `<home>/bump-bngsim-VERSION` exists (then its commits are used).
   go stops if the bump is not clean (doctor not READY on the correctness node, or the
   unit tests failed; `--allow-unclean-bump` opens the PR anyway). The bump's doctor on a
   timing node is skipped (`--timing-doctor` runs it), since launch chooses the pool;
3. pushes `bump-bngsim-VERSION` and opens its pull request (`gh pr create`, the bump's
   `release-run/PR.md` as the body), unless one is open already;
4. without `--merge-on-green`, stops there and says so: review and merge the PR, then
   run `go VERSION` again. With it, polls the PR's checks (`gh pr checks`, every minute,
   for at most two hours: `--ci-poll`, `--ci-timeout`); when one fails it stops and names
   it (exit 3); when every check has passed or been skipped, and at least one passed, on
   two looks in a row at the same head commit, it merges that commit (`gh pr merge
   --merge --match-head-commit`, so a push after the last look is not merged untested).
   When every check was skipped (nothing ran), it stops (exit 3) for a person to merge.
   It fetches main but does not pull it into the checkout: the checkout's environment is
   shared with what runs from it, and launch runs `origin/main` in its own worktree;
5. once `origin/main` pins VERSION: `launch VERSION`, with `--mail-user` from `git config
   user.email` (`--mail-user`, `--no-mail`, `--timing-pool` and `--history` are passed on);
6. once the suites' arrays are submitted, the sweeps: `tools/sweeps_run.py launch VERSION`
   in the same run worktree (its commit, environment and timing pool; [the
   sweeps](#the-sweeps-toolssweeps_runpy)), with the same mail settings. `--sweeps a,b`
   launches some, `--no-sweeps` none. A sweeps launch that fails does not touch the
   suites' run: go says so and exits non-zero, and go again launches the sweeps;
7. prints `status` and the run manifest. When the run is already launched, go only
   launches the sweeps, if they are not launched yet (here, or in a worktree of their
   own in the runs home), and does this (`launch VERSION --resume` submits what is left).

The suites' launch and the sweeps' each plan how many nodes they hold at once (below),
and print it.

go's pull request is the newest one from `bump-bngsim-VERSION` of this repository; a
fork's branch of the same name never counts. One closed without being merged stops go
while the bump worktree is at its head; once that worktree is removed (and the branch
deleted here and on origin), go bumps again and opens a new one. A bump worktree with no
commit (an interrupted bump: remove it and its branch) stops go too. go pushes the bump only when it
is ahead of the pull request; a PR a reviewer has added commits to is used as it is.
A launch that wrote RUN.json but submitted nothing is retried (`launch --resume`, which
installs the environment if it was never ready); a dry run at the run's path stops go,
as does a dry run of the sweeps there (SWEEPS.json). `go --dry-run` says which step it
would take next and does nothing.

**Nodes at once.** Every array task is a one-node job, and a cluster limits how many
nodes one user's jobs hold at once on each QOS (for example 16 on a 10-hour QOS and 8 on
a 2-day one). Slurm enforces the limit; the plan keeps within it, so that what is queued
can run and the user's other work keeps its nodes. For each QOS the configs name, a
track (the suites, or the sweeps) holds at most what is free: the QOS's per-user limit
(`sacctmgr`: the node count of MaxTRESPerUser, or MaxJobsPerUser, whichever is less),
less the nodes the user's other jobs hold (`squeue`: running, or pending only for nodes),
less one node kept free for the user's own steps (`status` and `publish` run an `srun`),
less the other track's share while that track has a job that has not ended. go plans
the suites' launch at half of that, rounded up, since the sweeps follow; the sweeps then
take the rest. Each track's share is `max_concurrent` (`sbatch --array=...%N`) in its
own copies of the configs (`release-run/` and `sweeps-run/` in the run worktree; the
worktree's own copies, which the sweeps start from, stay as they were). A long config
that names the same QOS as its normal one, whose arrays run at once, gets a quarter of
the share and the normal one the rest. Every track gets at least one node, so even a
total of one gives each track one.

The shares are planned again, from what is free then, at each phase boundary: when a
track's chain job submits its timing arrays (its correctness arrays have ended) and when
a launch resumes. So nodes the other track no longer holds, or the user's other jobs
held at launch, go to a track at its next phase boundary; an array already running
keeps the share it was submitted with (to raise it by hand, `scontrol update
JobId=<array job id> ArrayTaskThrottle=N`). One track plans at a time (a lock file in the
runs home), and each records its share as soon as it is planned, so two chain jobs that
plan at once do not both take the same free nodes. A QOS whose limit cannot be read then
keeps its share. A chain or collect job (at most 1 h and 4 h, on the correctness
config's QOS) takes one node of its track's share, when that track's arrays have ended.
With those limits and nothing else of the user's running, go's run holds 8 + 7 nodes of
the 10-hour QOS and 4 + 3 of the 2-day one.

`go --nodes QOS=N` caps the run's total for a QOS (`--no-sweeps` gives the suites all of
it). `launch --nodes QOS=N` (and `tools/sweeps_run.py launch --nodes`) sets a track's
share exactly, for the whole run; `--resume --nodes QOS=auto` plans it again from then
on. A QOS sacctmgr shows no limit for, and a config that names no QOS, are not limited.
RUN.json and SWEEPS.json record each share (`nodes`) and how it was reached; `go --help`
says what a run occupies.

A run worktree checked out before this planning existed has drivers whose chain jobs do
not plan again (or, before the sweeps' driver, no sweeps at all). go does not launch the
sweeps into such a run: it says so and exits 1 (`--no-sweeps` leaves them out), and
`tools/sweeps_run.py launch` refuses such a worktree too.

## 0.1 Smoke test: setup and submission, no evals

A full release run is expensive, and a setup mistake should not be found by a failed
array. To validate everything up to submission without running a correctness or timing
job, launch into a **scratch run path** with `--dry-run --test-only`:

```
tools/release_run.py launch 0.20.0 --run /path/to/smoke-run-bngsim-0.20.0 \
    --dry-run --test-only
tools/sweeps_run.py launch 0.20.0 --run /path/to/smoke-run-bngsim-0.20.0 \
    --dry-run --test-only
```

This creates a scratch worktree at `origin/main`, installs its locked environment,
provisions PyBNF, fetches the models and sweep corpora, runs doctor, writes every
submission and chain script, and asks Slurm about each with `sbatch --test-only`. It
submits nothing and writes no result. The scratch path must not be the real run's:
`--run` keeps the dry run's `RUN.json` and `SWEEPS.json` away from
`<home>/run-bngsim-VERSION`, which a later real launch needs empty. Remove the scratch
worktree when it has served its purpose. For an execution smoke test of a few real jobs
(worker, result writing, rescore and gather), use `bench run` and `bench sweep run
--sample 1` in a scratch worktree, not a release run.

## 1. Notice a release: `check`

`check` compares the newest final bngsim release on PyPI with what `origin/main` pins
(`pixi.toml`) and with `published/skipped-releases.json`, the releases skipped on
purpose. It exits

- 0: nothing to do (`--quiet` then prints nothing);
- 10: a release is waiting; it names the `bump` to run;
- 11: main pins a release no published suite has measured yet (the bump is merged, the
  run is not published); it names the `launch` to run;
- 12: no bngsim step waits, but a reference engine is behind its newest release (below);
- 2: it could not tell (no network, no `origin/main`).

It also compares each reference engine `origin/main` runs with its newest release:
libRoadRunner, COPASI (`python-copasi`), BASICO (`copasi-basico`), Antimony, PEtab and
libSBML (`python-libsbml`) on PyPI, each as `pixi.toml` pins it (libSBML is not pinned
there; the version `pixi.lock` locks is used), and BioNetGen, which bundles NFsim, from
the GitHub releases of RuleWorld/bionetgen against `BIONETGEN_VERSION` in
`src/bench/fetch.py`. AMICI is the exception: the pin is AMICI 1.2.0 with upstream fixes
backported, from a tag of a fork (`pixi.toml` says why). check reports AMICI's newest
upstream release and whether it includes AMICI-dev/AMICI#3566 and #3615, and every other
fix the pinned build backports (`AMICI_BACKPORTS` in `src/bench/env.py`), by comparing
each pull request's merge commit with the release tag; AMICI counts as behind only once
a newer release carries them all. A lookup that fails is printed and does not count.
`--no-engines` skips this part. GitHub is asked through `gh api` when gh is installed
(anonymous requests are rate-limited).

The weekly staleness workflow (`.github/workflows/staleness.yml`) already opens an issue
when a published suite goes out of date, a new release included; `check` is the local,
daily version, and the watch (above) runs it every 6 hours and acts on it. Without the
watch, to run it daily under Slurm's cron and be mailed when there is
something to do (a non-zero exit fails the job, and Slurm mails on failure; add
`--no-engines` to be mailed about bngsim only),
`scrontab -e` and add:

```
#SCRON --time=0:10:00 --mail-type=FAIL
17 7 * * * python3 /path/to/bngsim-benchmarks/tools/release_run.py check --quiet
```

with `#SCRON --account=... --partition=...` as the cluster needs. Some clusters disable
`scrontab` (it prints `scrontab is disabled on this cluster`). Then use `crontab -e` on a
login node, where cron mails whatever the job prints (with `--quiet`, only when there is
something to do):

```
MAILTO=you@example.org
17 7 * * * cd /path/to/bngsim-benchmarks && python3 tools/release_run.py check --quiet
```

or a job that submits itself again a day later:

```
sbatch --begin=now+1day --time=0:10:00 --mail-type=FAIL --output=/dev/null \
  --wrap 'python3 tools/release_run.py check --quiet; rc=$?; sbatch --begin=now+1day ... ; exit $rc'
```

## 2. Bump: `bump VERSION`

```
tools/release_run.py bump 0.19.0
```

refuses a version that is not a final release on PyPI, not newer than the pin, or skipped
on purpose. Then, in a new worktree `<home>/bump-bngsim-VERSION` on a new branch of the
same name, from `origin/main`, it

1. sets the `bngsim = "==VERSION"` line of `pixi.toml`, and no other;
2. re-vendors the parity comparison core at the release tag (`tools/vendor_parity_core.py
   --ref vVERSION`, docs/DESIGN.md section 10), since the verdict code moves with the
   release, and the discontinuity suite (`tools/vendor_discontinuity.py`), whose cases and
   known failures do too (`--no-vendor` skips both). It compares the SBML semantic set's
   graders with the tag as well: those are adapted copies, so a change upstream is named
   in the commit for a person to carry over;
3. on a correctness node: `pixi lock`, `pixi install --locked`, `bench precompile`,
   `bench fetch-bionetgen`, `bench fetch-catalyst`, the discontinuity suite's problem specs
   (`tools/build_discontinuity_specs.py`), `bench doctor`, the unit tests, and
   `bench publish --index`, which records the PyPI lookup that finds the release as the
   newest (falling back to `--offline`);
4. on a timing node: `bench doctor` again (`--no-timing-doctor` skips it when that
   partition has no node free soon; the commit then says it was not run);
5. commits `pixi.toml`, `pixi.lock`, the vendored core and suite and the regenerated
   specs ("Move to bngsim VERSION"), then the regenerated index ("Record bngsim VERSION as
   the newest release in the published index"), each with a body that says what changed in
   the lock (by package file), which vendored files differ, and what doctor and the tests
   said;
6. writes the PR body (`release-run/PR.md` in the worktree), which also lists the
   tracked files that still name the old version, for the reviewer to update where they
   describe the pin.

doctor's output for each node type, the test log and the step logs stay in the
worktree's `release-run/` (git-ignored: they name hosts). The exit status is 1 when
doctor was not READY on either node or the tests failed; the commits are made anyway, so
the PR shows what happened.

The reviewer checks: that the lock changes only bngsim (any other package that moved is
named in the commit), what the vendored verdict code changed (a change makes every
correctness result stale, as a new build does anyway), any grader the commit names as
changed upstream, doctor READY on both node types, and the tests. A test fails when the
discontinuity suite gains or loses a case: the set is published as 102 cases, so change
`N_CASES` (`src/bench/discontinuity/specs.py`) and the docs that say so. Its number of
points moves without failing a test: docs/standards.md gives that too.

The pixi that writes the lock must be at least `requires-pixi` in `pixi.toml`; CI uses the
latest pixi, which reads an older pixi's lock (not the other way round).

Once the bump is merged, `git worktree remove <home>/bump-bngsim-VERSION`: it holds an
environment of its own.

## 3. Run: `launch VERSION`

Once the bump is merged:

```
tools/release_run.py launch 0.19.0
```

refuses unless `origin/main` pins VERSION (`--commit` names another commit). Then:

1. **Freeze the code.** It makes the run worktree `<home>/run-bngsim-VERSION`, a detached
   checkout of that exact commit, with its own environment (`pixi install --locked` on a
   compute node) and the local configs copied in (the timing ones naming the run's
   timing pool, below). Every array task, the chain job and the collect job `cd` there
   and run its environment, so a merge to main during the run cannot change what a
   later task runs. The results go in its `results/`; `status`,
   `publish` and `bench` itself find them there.
2. `bench fetch-bionetgen`, `bench fetch-catalyst`, then `tools/provision_pybnf.py` when `fit-net` is selected
   (its separate `.venv-pybnf`, without which `bench submit` refuses a fit-net job), and
   `bench fetch-models` for every suite, then `bench doctor`, which must say READY (its
   output: `release-run/doctor-<partition>.txt`).
3. **Correctness, on any node.** `bench submit --kind correctness` with
   `slurm.correctness.yaml`, for every suite, the standards conformance sets (the
   `dsmts/` and `discontinuity/` patterns, which name their opt-in jobs) and the
   parameter-sharding jobs (`sens_shard/`). `--kind correctness` packs no timing
   job (a plain `bench submit` puts a correctness job and the timing jobs that need it in
   one array task, which would put correctness on the timing nodes too). A job one of
   whose units is too long for that config goes, whole, to a second array on
   `slurm.correctness-long.yaml`; so does a job split into parts, so no part runs twice.
4. **The chain job**, after every correctness array ends (`--dependency=afterany`): it
   runs `bench rescore`, then `bench submit --kind timing` with `slurm.yaml`, including
   the `sens_shard/` timing jobs, which packs only the timing jobs whose correctness
   result is current and lets them run (PASS,
   REFERENCE_FAILED, or a DIFF attributed to the reference): never a correctness job,
   and never one whose correctness result is missing (its task ran out of time or
   crashed); those stay waiting. A timing job behind a DIFF, EXCEPTION, TIMEOUT, BAD_TEST
   or UNSUPPORTED stays blocked. Units too long for `slurm.yaml` go to
   `slurm.timing-long.yaml`. Then it submits the collect job, after the timing arrays,
   even when a step before it failed, so the run always ends in a report.
5. **The collect job**: `bench rescore`, `bench gather` (into the worktree's `reports/`),
   and the run report, `release-run/REPORT.md` and `report.json`, mailed to whoever
   launched the run (`--mail-user` names another address, `--no-mail` turns mail off).
   Slurm also mails if the chain job fails, and when the collect job ends.

Every Slurm job id, each submission's directory, task count and estimated node-hours,
and every unit that could not fit go in the run manifest, `RUN.json` in the run
worktree. Submission directories are under its `slurm/<role>/`, each with its
`plan.json`, task files and logs.

**The timing pool.** Every timing job of a run runs on one CPU model, chosen at launch.
From `sinfo`, over the partitions `pool_partitions` allows, launch finds the CPU model
(node feature `cpu_model:X`) with the most idle nodes that can take a task (one CPU per
physical core), in the partition where it has the most. The run's `slurm.yaml` and
`slurm.timing-long.yaml` are the checkout's with that partition, `constraint:
cpu_model:X`, that model's node type (as `bench doctor` prints it, from the
`/proc/cpuinfo` model name) and `cpus_per_task` set to its physical cores. RUN.json's
`timing_pool` records the choice and the candidates it was chosen from.
Before it is taken, a pool must pass `sbatch --test-only` with each timing config's
account, QOS and time limit; one Slurm refuses gives way to the next (RUN.json says
why). A dry run reads no node type it does not know (it names the model instead).
`--timing-pool cpu_model:X` chooses that model instead; `--timing-pool configured` keeps
`slurm.yaml` as it is. `--resume` keeps the run's pool, and refuses another.

**Planning from measured wall times.** Each job is planned at its spec's estimate, or at
1.25 times the newest wall time recorded for it in an earlier result, whichever is more.
The results are read from every run's `results/` in `$BENCH_RELEASE_HOME` (the run's own
too) and the checkout's (`--history DIR` names others; RUN.json's `history` lists them),
of any bngsim version, since a job's id names the job, not the build. The planning
estimates of each round are in `release-run/estimates-<role>-rN.json`, passed to `bench
submit --estimates`; each submission's `plan.json` lists the jobs they raised. A unit
planned past one allocation of the normal config goes to the long config, as any long
unit does.

A timing job's earlier wall time is out of date when this run's correctness job lets it
time an engine the record of that time did not: one the record left out (its
`<engine>_error`, a failure in that run's correctness job or in the timing's own trial)
whose verdict passed this time. The record holds none of that engine's time, which can be
most of the job's: COPASI timed out on Imoto 2026 in bngsim 0.19.0's correctness job, when
its steady-state protocol was still an ss-net member (it is now a showcase), so that run
timed the model without it, in 2.2 h; once COPASI passes, it takes about an hour a solve
and the job no longer fits a 10 h allocation. Such a job is planned at its
earlier estimate plus 1.25 x 8 times each new engine's cold build and first solve in this
run's correctness job (the timing's trial, its timed build, a warm-up round and five
measured rounds), and the estimates file marks it (`out_of_date`). Where the new engines
are more than a quarter of that figure and it is more than half of a normal allocation,
the estimate is mostly a guess and too near the limit to trust, and the chain sends the
job to the long timing config whatever its estimate (RUN.json's `sent_long` says which
engines). Otherwise it stays on the normal config at the larger figure: AMICI on
Froehlich 2023, from the build store, adds about a minute to hours, and COPASI on
Pappalardo 2016 (it crashes in some timing trials) a minute to a minute. A job planned
past one allocation of the normal config goes long as any long unit does. `release_run.py
estimate` plans timing from history alone, so it cannot show this.

**Workers by memory as well as cores.** Every result records its job's peak memory
beside its wall time (`peak_rss_bytes`: the largest resident set of the worker or of
any process it waited for; under `memory`, the worker's own and its largest child's,
and `scratch_bytes`, what its scratch directory held, node memory where `TMPDIR` is a
RAM file system). A job is expected to hold the worker's peak and its child's together
(a compiler or an engine's child can run while the worker holds its own) and its
scratch. The planning estimates carry 1.25 times the newest peak a record measured
(`peak_bytes`), `bench submit` writes them beside an array's tasks (`peaks.json`), and
each task's `bench run --peaks` starts a job beside others only when the expected peaks
of the jobs running and its own fit 80% of the node's memory, and the node has that much
available then with a tenth of its memory to spare (`bench.memory`; a job's own earlier
record gives its peak too, and one never measured is taken at 1 GiB). A job that does
not fit waits for running jobs to end. A job behind it starts where it fits beside the
room the waiting one needs, or where it fits now and is planned to end before the first
running job is, so the jobs known to be heavy run with fewer neighbors and are never
passed over for good; a job that would overrun the deadline is set aside first and holds
no room. A task's correctness jobs run with each suite's or sweep's spread evenly among
the others', each from a point of its own (a task lists them together, and one sweep's
jobs often need alike memory: in the 0.19.0 sweeps, 28 of the 34 jobs running when the
node ran out were `settings-sens-sbml`'s; and the sweeps of one corpus list its models
in one order, so one model's jobs would otherwise meet). A job a node out of memory
broke anyway is the harness's failure, not the model's: a worker that could not map a
shared library or import NumPy, one the kernel killed, or a job whose engines ran out
of memory (`MemoryError`, `std::bad_alloc`, `Cannot allocate memory`) writes no record
(a part of a split job removes what it stored), says `HARNESS-FAILURE` in the array log,
and runs again once, alone, after the other jobs of its phase. A job that ran with no
other beside it (then, or in a phase of one worker, as timing jobs are) records what it
met, a memory error included (`memory.ran_alone`); a worker that fails alone too leaves
no result (`HARNESS-FAILED`), so a later round runs it again, and after three such in a
row the phase's other reruns are given up (a broken environment, not a full node). A
part of a split job is planned from the peak its own stored part recorded, never from
its job's record, which the run that scores the job writes. Expected peaks count a
forked engine child's pages beside its parent's, so they err high, by at most about
twice.
`bench run --memory-gb` sets the budget by hand, in GiB (0: none). Records written
before this, which the node's memory broke, are current still: run them again with
`--force` and fewer workers.

**Short arrays, slow models on their own, and a plan up front.** A run is planned to end
in hours, not days:
- *Spread.* Every array is packed over the nodes it may hold at once (`bench submit
  --spread N`, N its share): each task is filled to the least estimated length that still
  fits the jobs into N tasks (no less than the longest unit), instead of filling few tasks
  to the allocation's limit. The tasks all run at once and end about together; each keeps
  the allocation's time limit, so one that runs past its estimate is not cut early. Tasks
  start longest first.
- *A node of its own.* A model whose correctness is planned past the per-model budget
  (`--model-budget HOURS`, 6 by default; 0 turns it off), one too long for the normal
  allocation, or one an earlier round left without a result, gets a node of its own: an
  array on the timing configs (one model a task, with no throttle; the long timing config
  for one too long for the normal one) whose task runs the model's correctness and then,
  on the same node, its timing (`bench submit --set-aside-seconds`, `--task-seconds 1`).
  RUN.json's `own_node` lists them and why. The chain job does not wait for these arrays,
  so a slow model cannot hold the run: the run report comes when the other models are
  timed, with these among the jobs without a current result (resume once their arrays
  end); a second collect job (`collect-own`) writes the report again then. The chain's
  timing leaves them out. A model with a job split into parts keeps the old way (its parts
  side by side, the long config whole), so no part runs twice; one an earlier round ran
  without a result goes to the long timing config. These arrays hold one node a model,
  beside the track's share; the other track's plan sets them aside too (Slurm's per-user
  limit still holds: past it, a task waits).
- *The plan.* launch prints what the round will occupy and roughly how long it takes, and
  records it (RUN.json's and SWEEPS.json's `plans`): each array's tasks, nodes at once,
  estimated node-hours and hours (its tasks in index order on its nodes, from the planning
  estimates; no wait for a node is counted), the models with a node of their own, and the
  timing as if every correctness job passed (`bench submit --assume-pass`). go prints the
  suites' plan and the sweeps'.
- *Handing nodes over.* When a track's main jobs end (its collect job, with none of its
  other jobs pending or running but the models with a node of their own), the other
  track's arrays that are waiting may take its nodes: their throttles are raised, never
  lowered, to the share planned again then from the worktree's configs (`scontrol update
  JobId=... ArrayTaskThrottle=N`).

`launch VERSION --resume` submits what is left of the run as a new round (correctness
jobs without a current result, then a new chain): for jobs a task's deadline cut, a
crashed task, or a timing job that now may run because a disagreement was attributed.
A job an earlier round submitted, in an array that has ended, that still has no current
result (cut at the deadline, `CUT` in its array log, or missing after its task ended) goes
to the long config, whatever its estimate (RUN.json's `sent_long` says why). When every
unit left is too long for the normal config, they all go to the long one; a unit too
long for the long config as well is recorded in RUN.json's `cannot_fit` and the report,
by name. `--resume` refuses while any of the run's jobs is still pending or running (it
would submit their jobs again), and when `sacct` fails, since it then cannot tell;
`--allow-running` submits alongside jobs still running anyway (but not past a failed
`sacct`). It also refuses to resume a dry run as a
real one, or a real run as a dry one. This is the case of a correctness job
estimated at 7.7 h that ran past 10 h and was cut: the next round runs it on the long
QOS, with no hand-made submission.

`launch --dry-run` writes every submission and the chain script and submits nothing;
with `--test-only`, `sbatch --test-only` checks each script (the chain's dependency
against the allocation the dry run runs in). `estimate` prints what each phase would
cost from the jobs' estimates (tasks, node-hours, the longest unit, what cannot fit);
`estimate --assume-pass DIR` also writes synthetic PASS records for every correctness
job (marked `synthetic`, never a measurement) so `chain --dry-run --results DIR` shows
the timing arrays a run would submit. `estimate --history DIR` plans from the wall times
measured in DIR, as launch does.

## 4. Watch: `status VERSION`

The run's timing pool and node shares, one table of the run's Slurm jobs (`sacct`, with
`squeue`'s reason for one pending), then the same for its sweeps (their roles prefixed
`sweeps-`); then one table of the suites: how many jobs are fresh, missing, stale,
waiting, blocked or withheld, and whether the suite is complete (`bench plan`'s states,
timing judged on `slurm.yaml`'s node type), and one of the sweeps: each sweep's jobs by
`bench sweep plan`'s states and whether it is complete (none missing, stale or waiting).
The same table has a row for parameter sharding (`sens_shard`), which is complete only
when every one of its 16 jobs is fresh (its publisher is all-or-nothing), and for each
standalone standard in `RUN.json`'s `extra_standards`, whose one artifact is missing,
stale or fresh as `record.json` and its payloads match the frozen run. On a login node
both tables are made in one `srun` (`--plan here` makes them where it runs; `--plan none`
skips them). Sweeps launched without a release run, in `<home>/sweeps-bngsim-VERSION`,
are shown alone.

**What it cost.** `status` also reads Slurm accounting (`sacct`) for every job the
suites' and the sweeps' manifests record, and prints, per phase (correctness, timing,
the chain and collect jobs), in total, and per suite or sweep: node-hours and
CPU-hours allocated (NNodes and AllocCPUS times ElapsedRaw) and CPU-hours used (the
TotalCPU of each job's steps). A suite's or sweep's share of an array task is its jobs'
share of the wall time the task's log gives them; an allocation that has not ended is
not counted (the line under the table says how much it holds so far), and neither is a
job sacct no longer has a record of (it says which). CPU-hours used are a lower bound for
a task Slurm ended itself (a time limit, a node failure): TotalCPU then misses what its
processes had used. Once none of a manifest's jobs is active and sacct knows all of
them, the cost is recorded in it (`cost` in RUN.json, SWEEPS.json; never over a
recorded cost that counted more allocations; a manifest that cannot be written is said),
and `publish` records it in every section it writes (`release_run_cost` in a snapshot's
`manifest.json` and a sweep's `provenance.json`; docs/published_format.md). For scale,
the 0.19.0 suites:

| phase | node-h | CPU-h allocated | CPU-h used | used |
|---|--:|--:|--:|--:|
| correctness (3 tasks) | 17.42 | 1254.6 | 262.3 | 20.9% |
| timing (5 tasks) | 28.52 | 2053.5 | 28.1 | 1.4% |
| chain and collect | 0.01 | 0.7 | 0.0 | |
| total | 45.96 | 3308.8 | 290.5 | 8.8% |

Timing uses little of what it holds by design: one timing job per node.

## 5. Review the report

`release-run/REPORT.md`, per suite, then what needs a person:

- **Suites**: whether each is complete (every correctness job current; every timing job
  current, or withheld because its correctness result blocks it), and BNGsim's tally as
  the published summaries count it: correct, wrong, declines, not judged.
- **Disagreements that stand**: every DIFF not refuted by other references and not
  attributed in `published/attributions.yaml`, with the reference, its error over its
  peak, which check failed, and the record. Each needs BNGsim-independent evidence
  (docs/DESIGN.md section 4.1), then either an attribution (a PR to
  `published/attributions.yaml`) or a lanl/bngsim issue.
  The attributions are the publication's: those of the commit it renders with
  (`publish-commit`) when one is pinned, else the run's own commit's, and the report's
  first lines say which. The run worktree stays at the run's commit, so an attribution
  merged after the launch reaches the report the way it reaches the publication: pin a
  commit that has it (`tools/release_run.py publish-commit VERSION <sha>`), then run
  `report --run`. Do not edit the run worktree's copy: a modified tracked file marks every
  record written meanwhile as dirty. If the pinned commit's attributions cannot be read
  with the run's harness (`bench publish` parses them with it too, so it would fail on them,
  or apply none if the file is missing), the report says so at the top and the autopilot
  stops for a person. A DIFF attributed after
  the launch does not get its timing run (the run's own `bench submit` never saw the
  attribution): the publication withholds that timing, and the report counts it so. This
  holds for runs launched with this driver; a run's collect uses the driver of the run's
  own commit.
- BNGsim's errors and timeouts, and what it declines (UNSUPPORTED), with its message.
- **New reference failures**: a reference that crashed, timed out, returned no output or
  was refuted, on a model where `published/reference-failures.json` lists no such failure.
- Jobs that timed out (their own budget), array tasks that did not complete (`sacct`:
  TIMEOUT, FAILED, NODE_FAIL, OUT_OF_MEMORY, CANCELLED), the lines of the array logs that
  say a job left no result (cut at the deadline, a worker that crashed) or that a node out
  of memory broke it (`HARNESS-FAILURE`, run again alone; `HARNESS-FAILED`, alone too),
  units that could not fit, and every job still without a current result.

A reference engine that fails is a result to record, not something to patch in its
adapter.

## 6. Publish: `publish VERSION`

```
tools/release_run.py publish 0.19.0
```

makes `<home>/publish-bngsim-VERSION`, a new branch of that name at the run's commit,
and runs, from the run worktree (whose results and code made the snapshots), `bench
publish SUITE --out <publish worktree>/published` for every suite, then `bench publish
--index`. `bench publish` refuses a suite that is not complete and current, so a suite
still incomplete is listed in the commit and the PR body, never published (to publish
one before its last jobs finish, run `bench publish SUITE --allow-partial` from the run
worktree: the snapshot is marked partial and lists each job with no result yet as
pending; a stale result still refuses it). When the run includes the standards
conformance sets (`RUN.json`'s `standards`), it also runs `bench standards dsmts
publish` and `bench discontinuity publish` into the same worktree before the index,
so `published/index.json` carries the standards array; a missing or incomplete set is
listed and does not hold up the suites. A discontinuity case whose AMICI build did not
finish (its AMICI coverage entry is `"in": null`) is left out on AMICI alone (`--skip
case:amici`, named on the page), so bngsim's points for it still publish. For `RUN.json`'s `extra_standards`, publish
asks the frozen run's `suites` command whether each artifact is complete and current
(a full default selection, its payloads, and its record's key for this bngsim/AMICI),
and on the compute node runs `bench standards run`/`score` (SBML semantic) and `bench
sens-conformance prepare`/`run` first when one is missing or stale. This happens before
the publication worktree is created, so an interrupted run of a standard leaves no
branch behind. When `sharding` is set, it publishes the `sens_shard` snapshot too;
that publisher requires every sharding job to be current. All of it goes into the
same worktree before the index. It commits the snapshots. A `RUN.json` written before
these artifacts were part of a release has neither field, so resuming or publishing
it does not add work.

Then the sweeps, in a second commit: each sweep the run launched that is complete
(`bench sweep plan` shows none of its jobs missing, stale or waiting) is published with
`bench sweep publish SWEEP --out <publish worktree>/published/sweeps` (its section,
`published/sweeps/<sweep>/bngsim-VERSION-<build>/`: rows, summary and provenance;
[sweeps.md](sweeps.md) section 3), which refuses one whose results come from more than
one build or node type. A sweep not complete, or refused, is listed with why, in the
commit, the PR body and what publish prints; so is a sweeps run that was a pilot
(`--sample`) or a dry run, which publish never publishes. A sweep `origin/main` already
holds a section of VERSION for is published again and compared with main's: written
just as main has it (every file but `provenance.json`, whose creation time and cost
differ on every publish), it is put back and named unchanged; changed, as by a re-run
of the release, it replaces main's section and the body says so, when the branch
started with main's copy of that sweep (else the merge would conflict, or keep both
builds' sections: it is put back and listed, to publish again with `--commit` at
main's commit). One not
complete here is listed like any other, main keeping its section. The same commit carries `bench publish --index`, run
again after the sweeps so the pages show them, unless the branch starts before
`origin/main` (the index would then leave main's publication out; the body says to
rebase and regenerate). Then publish prints the push and PR lines.
If nothing was complete, it commits nothing and removes the branch it made.

The sweeps usually finish after the suites, and not all at once. Publish the suites
when they are complete; as sweeps complete, `publish VERSION --sweeps-only` publishes
them alone, on the branch `publish-sweeps-bngsim-VERSION` (it also publishes sweeps
launched without a release run). Once main has merged a publication, publish deletes its
local branch for the next one (it stops when main has not merged it). `--no-sweeps`
publishes the suites alone; `--sweeps a,b` names some sweeps. If main has moved past the
run's commit and the PR conflicts in `published/`, rebase it and run `bench publish
--index` again.

A release whose results stand in only until a later run replaces them (one measured by
a rehearsal of this process) is listed, with why, in
`published/provisional-releases.json`; `bench publish --index` marks its snapshots
provisional in `index.json` and the READMEs. A partial snapshot is out of date until it
is published again, complete, and `check` names it, and each provisional release.

Keep the run worktree: its `results/` holds every raw record and stored trajectory (a
snapshot commits a scrubbed copy of the records, and the trajectories only under its size
limit), and its environment is the one they were measured in. The publish worktree can
go once its PR is merged.

## The sweeps: `tools/sweeps_run.py`

The sweeps ([sweeps.md](sweeps.md)) compare BNGsim with libRoadRunner, AMICI and its own
second network-free engine over whole corpora, and with itself under each alternative
of its settings; they are run for each release beside the suites, on demand, by a
driver of their own:

| step | command | needs a person for |
|---|---|---|
| estimate | `tools/sweeps_run.py estimate` | nothing; the planned tasks and node-hours of every sweep |
| run | `tools/release_run.py go 0.19.0` launches them; by hand, `tools/sweeps_run.py launch 0.19.0` (after the release run's `launch`) | nothing; it mails its report |
| watch | `tools/release_run.py status 0.19.0` (or `tools/sweeps_run.py status 0.19.0`, the sweeps alone) | nothing |
| review | `sweeps-run/REPORT.md` in the run worktree | each DIFF no review explains (attributed by the sweep's checks or not), each BNGsim failure |
| publish | `tools/release_run.py publish 0.19.0` (section 6), or `--sweeps-only` once the suites are published | the results PR |

`launch` joins the release run: it finds `<home>/run-bngsim-VERSION` (`--run` names
another), the worktree `release_run.py launch` froze, and uses its commit, its
environment, its Slurm configs and so its timing node type, so every timing job of the
release, suite or sweep, runs on one CPU model. The sweeps keep their own manifest,
`SWEEPS.json`, and their own state directory, `sweeps-run/`, beside the release run's
`RUN.json` and `release-run/`; their results go to the worktree's `results/sweeps/`. With
no release run there, `launch` makes `<home>/sweeps-bngsim-VERSION` itself, the way
`release_run.py launch` makes a run worktree (a detached checkout of the commit that
pins VERSION, `pixi install --locked`, `bench precompile`, the local configs copied in,
`bench doctor`).

Then, as for the suites:

1. `bench sweep fetch` for every sweep's corpus;
2. **correctness**, on any node: `bench sweep submit --kind correctness` with
   `slurm.correctness.yaml`, every sweep in one array (the structure sweeps first, so
   each model's structure is there for every other sweep's rows), the units too long
   for it in a second array on `slurm.correctness-long.yaml`;
3. **the chain job**, after the correctness arrays: `bench sweep submit --kind timing`
   with `slurm.yaml` (and `slurm.timing-long.yaml`), which packs only the timing jobs
   whose correctness result lets them run -- for a pairwise sweep, a current PASS; for
   a settings sweep, any outcome where BNGsim's default ran -- then the collect job.
   When `slurm.timing-long.yaml` names another QOS than `slurm.yaml`, the sweeps have a
   share of both, and the two run on one CPU model (the same partition, constraint and
   node type, as the run's timing pool sets them, and the same node use, set-up and
   harness command), the timing
   jobs are split between an array on each so both end about together: the units too
   long for the normal config and the jobs an earlier round left without a result go to
   the long one, then the rest, in tasks of an hour, each to the array whose node is
   free first. The long array's tasks are no longer than 3 hours (but a unit longer than
   that, alone), so it packs around its long units, runs in waves, and the hand-over's
   raised throttle shortens it (`SWEEPS.json`'s
   `long_qos_split` records each split; the launch plan shows both arrays, and beside
   them the timing without the split). Otherwise the long config takes only the units
   too long for the normal one;
4. **the collect job**: `bench sweep gather` (into `reports/sweeps/`, timing judged on
   `slurm.yaml`'s node type), `bench sweep cost`, and `sweeps-run/REPORT.md`, mailed
   like the release run's. The report lists what needs a person, unless a reviewed
   attribution in `published/attributions.yaml` explains it: each DIFF no check
   attributed; each DIFF the sweep's own checks attributed, by the engine they blame
   (one blamed on BNGsim's side -- `bngsim`, its network-free engines `nf_exact` and
   `nf_reject`, `both`, or any side of a settings sweep -- is a release bug until
   BNGsim-independent evidence says otherwise; one blamed on a reference gets an
   upstream issue); and each model BNGsim
   failed on (EXCEPTION, TIMEOUT). When `bench sweep gather` fails, the report says so
   instead of a list, and the collect job exits non-zero.

Each submission is planned as the suites' are, from measured wall times: every job at
1.25 times its newest wall time in any run's `results/sweeps/` in the runs home (and
`--history DIR`), where that is more than its own estimate (`bench sweep submit
--estimates`), so a unit an earlier run measured past one allocation goes to the long
config. When nothing fits the normal config, whatever is too long for it is all that is
left, and goes to the long config; a unit too long for that as well is recorded in
`SWEEPS.json`'s `cannot_fit` and the report, by name.

`--sweeps a,b` runs a subset (a name that is not a sweep stops the launch), `--sample N`
N models of each (a pilot), `--dry-run` writes every submission and script and submits
nothing (`--test-only` asks sbatch about each), and `--resume` submits what is left as a
new round. As the release run's does, `--resume` refuses while a job of the sweeps is
pending or running (`--allow-running` submits alongside them), or when the worktree is
no longer at the sweeps' commit; it sends a job an earlier round
ran that still has no result to the long config (`SWEEPS.json`'s `sent_long` says why);
and a chain or collect job of a round a later `--resume` replaced does nothing (a launch
passes it its round when the worktree's own copy of the driver takes one). With
`--allow-running`, the new round's chain job waits for the earlier rounds' correctness
arrays still running too, and a chain or collect job that is running holds the resume
off, since it rewrites `SWEEPS.json`. A dry run's `SWEEPS.json` is never resumed as a
real run: remove it and `sweeps-run/` (or, in a sweeps worktree of their own, the
worktree), then launch. `--nodes QOS=N` sets the sweeps' share of the nodes (section 0, "Nodes at
once"); by default they take what is free (the QOS's per-user limit less the user's
other jobs, one node kept free, and the release run's share while it runs), planned
again when their chain job submits the timing arrays. `status` shows the sweeps' Slurm
jobs and each sweep's jobs by `bench sweep plan`'s states (a pilot's marked as one). `estimate` packs every sweep's jobs as a
launch would (`bench sweep submit --dry-run`; the timing jobs planned as if every
correctness job had passed, `--assume-pass`) and prints the tasks and estimated
node-hours per sweep and kind; `bench sweep cost` gives the cost from measured wall
times once a pilot or a run has some.

## Where the ARM leg would go

The cross-platform check of docs/DESIGN.md section 9.1 is not part of a release run yet.
It would be a third array beside the x86 timing arrays: submitted by the chain job, after
correctness (a timing job needs its correctness result), from a second run worktree at
the same commit with its own linux-aarch64 environment (libRoadRunner built from source
and found through `$BENCH_ROADRUNNER_PATH`; AMICI built from the fork tag `pixi.toml`
pins, never installed from PyPI; see the AMICI section of docs/BUILD_NOTES.md), with its own
`slurm.timing-arm.yaml` naming the ARM node type, and its own results directory, since
a timing job's record is named by its id and would replace the x86 one. Its correctness
results would be copied in from the x86 run, which holds on any machine, so only timing
runs on ARM. The collect job would then report both platforms' absolute times side by side.
