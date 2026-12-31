"""tools/release_run.py, the release re-run driver, with sbatch, squeue, sacct and bench
faked: each test answers the commands the driver runs instead of running them (git runs
for real, on a scratch repository)."""

from __future__ import annotations

import argparse
import base64
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml
from conftest import REPO

from bench import attribution, jobs, results, slurm, specs, staleness

_spec = importlib.util.spec_from_file_location("release_run", REPO / "tools" / "release_run.py")
rr = importlib.util.module_from_spec(_spec)
sys.modules["release_run"] = rr  # dataclasses look their module up while it loads
_spec.loader.exec_module(rr)


class FakeShell(rr.Shell):
    """Answers the driver's commands: ``handlers`` are (match, answer) pairs, tried in
    order; git runs for real; anything else fails the test."""

    def __init__(self):
        self.calls: list[list[str]] = []
        self.handlers: list = []
        self.real = rr.Shell()

    def on(self, match, answer):
        self.handlers.append((match, answer))
        return self

    def run(self, argv, **kw):
        argv = [str(a) for a in argv]
        self.calls.append(argv)
        for match, answer in self.handlers:
            if match(argv):
                done = answer(argv, kw)
                if kw.get("check", True) and done.returncode != 0:
                    raise rr.DriverError(f"{argv[0]} failed: {done.err}")
                return done
        if argv[0] == "git":
            return self.real.run(argv, **kw)
        raise AssertionError(f"unexpected command: {argv}")

    def called(self, prefix: list[str]) -> list[list[str]]:
        return [c for c in self.calls if c[:len(prefix)] == prefix]



@pytest.fixture(autouse=True)
def _git_identity(monkeypatch):
    """The driver commits with the user's own git identity; a CI runner has none,
    so every test here gets one through git's environment variables."""
    for var, value in (("GIT_AUTHOR_NAME", "t"), ("GIT_AUTHOR_EMAIL", "t@x"),
                       ("GIT_COMMITTER_NAME", "t"), ("GIT_COMMITTER_EMAIL", "t@x")):
        monkeypatch.setenv(var, value)


@pytest.fixture
def shell(monkeypatch):
    fake = FakeShell()
    monkeypatch.setattr(rr, "SHELL", fake)
    monkeypatch.delenv("SLURM_JOB_ID", raising=False)
    return fake


# --- what the repository says ----------------------------------------------------


def test_suite_names_are_the_harness_suites():
    assert rr.suite_names(REPO) == list(specs.SUITES)


def test_releases_are_read_as_the_harness_reads_them():
    data = {"releases": {"0.9.0": [{"yanked": False}], "0.18.0": [{"yanked": False}],
                         "0.18.10": [{}], "0.19.0rc1": [{}], "0.17.10": [{"yanked": True}],
                         "0.17.0": []}}
    assert rr.final_releases(data) == staleness.final_releases(data) == ["0.9.0", "0.18.0",
                                                                         "0.18.10"]
    for v in ("0.19.0", "0.19.0rc1", "1", None, "v0.19.0"):
        assert rr.release_key(v) == staleness.release_key(v)


def test_set_pin_changes_the_bngsim_line_only():
    text = (REPO / "pixi.toml").read_text(encoding="utf-8")
    pin = rr.pinned_bngsim(text)
    assert pin == staleness.pins(REPO)["bngsim"]
    new = rr.set_pin(text, "9.9.9")
    assert rr.pinned_bngsim(new) == "9.9.9"
    changed = [(a, b) for a, b in zip(text.splitlines(), new.splitlines()) if a != b]
    assert changed == [(f'bngsim = "=={pin}"', 'bngsim = "==9.9.9"')]
    with pytest.raises(rr.DriverError, match="found 0"):
        rr.set_pin("[pypi-dependencies]\namici = \"==1.1.0\"\n", "9.9.9")
    with pytest.raises(rr.DriverError, match="found 2"):
        rr.set_pin('bngsim = "==1"\nbngsim = "==2"\n', "3")


def test_published_versions_reads_each_suites_latest_snapshot():
    index = json.dumps({"suites": [{"suite": "ode-net", "snapshot": "ode-net/bngsim-0.18.0-abc"},
                                   {"suite": "ss-net", "snapshot": None}]})
    assert rr.published_versions(index) == {"ode-net": "0.18.0", "ss-net": None}


def test_the_committed_correctness_template_is_a_valid_submit_config():
    data = yaml.safe_load((REPO / "slurm.correctness.example.yaml").read_text())
    cfg = slurm.validate_config(data)
    assert cfg.node_type is None and cfg.constraint is None


def test_lock_changes_name_the_package_files():
    perl = "    - conda: https://c/perl-5.32.tar.bz2\n"
    old = "    - pypi: https://x/bngsim-0.18.0-cp312.whl\n" + perl
    new = "    - pypi: https://x/bngsim-0.19.0-cp312.whl\n" + perl
    assert rr.lock_changes(old, new) == ["- bngsim-0.18.0-cp312.whl", "+ bngsim-0.19.0-cp312.whl"]


def test_clean_env_drops_another_environment_and_the_allocation(monkeypatch):
    monkeypatch.setenv("PATH", "/home/u/.pixi/bin:/r/.pixi/envs/default/bin:/usr/bin")
    for k in ("PIXI_PROJECT_ROOT", "CONDA_PREFIX", "SLURM_JOB_ID", "BNGPATH", "CC"):
        monkeypatch.setenv(k, "x")
    monkeypatch.setenv("PIXI_HOME", "/home/u/.pixi")
    env = rr.clean_env({"EXTRA": "1"})
    assert env["PATH"] == "/home/u/.pixi/bin:/usr/bin"
    assert not {"PIXI_PROJECT_ROOT", "CONDA_PREFIX", "SLURM_JOB_ID", "BNGPATH", "CC"} & set(env)
    assert env["PIXI_HOME"] == "/home/u/.pixi" and env["EXTRA"] == "1"
    assert env["PYTHONNOUSERSITE"] == "1"


def test_array_sizes_from_sacct_ids():
    assert [rr._array_size(i) for i in ("123", "123_4", "123_[0-4]", "123_[1,3,5-7%2]")] == [
        1, 1, 5, 5]


def test_parse_submit_reads_what_bench_submit_prints():
    text = ("not submitted: 3 timing jobs whose correctness result is missing or not current "
            "(`bench plan` lists them as waiting)\n"
            "12 jobs in 2 array tasks of 44 CPUs; longest estimate 8.10 h of a 10.00 h time limit\n"
            "wrote /r/slurm/timing/20261205T000000Z\n"
            "submitted Slurm job 4242; logs in /r/slurm/timing/20261205T000000Z/logs\n")
    assert rr.parse_submit(text) == {"directory": "/r/slurm/timing/20261205T000000Z",
                                     "job_id": "4242", "waiting": 3, "too_long": 0}
    assert rr.parse_submit("nothing to run: every selected job has a current result\n") == {
        "directory": None, "job_id": None, "waiting": 0, "too_long": 0}
    assert rr.parse_submit("nothing to run: every selected job has a current result (2 too "
                           "long for one allocation, skipped)\n")["too_long"] == 2


# --- check -------------------------------------------------------------------------

PIXI = """[workspace]
name = "x"

[pypi-dependencies]
bngsim = "==0.18.0"
amici = "==1.3.0"
"""
SPECS = 'SUITES = {\n    "ode-net": ("ode", ("bngl",)),\n    "ssa-net": ("ssa", ("bngl",)),\n}\n'


def make_repo(root: Path, *, pin: str = "0.18.0", index: dict | None = None,
              skipped: dict | None = None) -> Path:
    """A scratch repository shaped like this one where the driver reads it."""
    repo = root / "repo"
    (repo / "src" / "bench").mkdir(parents=True)
    (repo / "src" / "bench" / "specs.py").write_text(SPECS)
    (repo / "src" / "bench" / "cli.py").write_text('p.add_argument("--estimates")\n')
    (repo / "src" / "bench" / "fetch.py").write_text('BIONETGEN_VERSION = "2.9.7"\n')
    (repo / "pixi.toml").write_text(PIXI.replace("0.18.0", pin))
    (repo / "pixi.lock").write_text(f"    - pypi: https://x/bngsim-{pin}-cp312.whl\n")
    (repo / "published").mkdir()
    (repo / "published" / "skipped-releases.json").write_text(json.dumps(skipped or {}))
    (repo / "published" / "index.json").write_text(json.dumps(index or {"suites": []}))
    (repo / ".gitignore").write_text(".cache\nslurm.yaml\nslurm.*.yaml\nslurm/\n/RUN.json\n"
                                     "/release-run/\n/SWEEPS.json\n/sweeps-run/\nresults/\n")
    (repo / ".cache").mkdir()
    # The drivers a run worktree carries; go reads the node-plan protocol of its copy.
    (repo / "tools").mkdir()
    for tool in ("release_run.py", "sweeps_run.py"):
        (repo / "tools" / tool).write_text(f"NODE_PLAN = {rr.NODE_PLAN}\n")
    for argv in (["init", "-q", "-b", "main"], ["add", "-A"],
                 ["-c", "user.name=t", "-c", "user.email=t@x", "commit", "-q", "-m", "init"]):
        subprocess.run(["git", "-C", str(repo), *argv], check=True)
    return repo


def check(repo: Path, releases, *extra, fetch=None) -> int:
    args = argparse.Namespace(
        repo=str(repo), remote="origin", branch="main", no_fetch=True, quiet="--quiet" in extra,
        no_engines=fetch is None)
    return rr.cmd_check(args, releases=releases, fetch=fetch)


@pytest.fixture
def local_main(monkeypatch):
    """`origin/main` read as the scratch repository's own main (no remote)."""
    real = rr.git_show
    monkeypatch.setattr(rr, "git_show", lambda repo, ref, path: real(
        repo, ref.replace("origin/main", "main"), path))


def test_check_says_when_a_release_waits(tmp_path, shell, local_main, capsys):
    repo = make_repo(tmp_path, index={"suites": [
        {"suite": "ode-net", "snapshot": "ode-net/bngsim-0.18.0-abc"}]})
    assert check(repo, ["0.17.2", "0.18.0"]) == rr.NOTHING_TO_DO
    assert "nothing to do: main pins bngsim 0.18.0, the newest" in capsys.readouterr().out
    assert check(repo, ["0.18.0"], "--quiet") == rr.NOTHING_TO_DO
    assert capsys.readouterr().out == ""
    assert check(repo, ["0.18.0", "0.18.1", "0.19.0"]) == rr.RELEASE_WAITING
    assert "bngsim 0.19.0 is on PyPI; main pins 0.18.0" in capsys.readouterr().out
    assert check(repo, []) == rr.ERROR


def test_check_honours_releases_skipped_on_purpose(tmp_path, shell, local_main, capsys):
    repo = make_repo(tmp_path, skipped={"0.19.0": "skipped by decision"},
                     index={"suites": [{"suite": "ode-net",
                                        "snapshot": "ode-net/bngsim-0.18.0-abc"}]})
    assert check(repo, ["0.18.0", "0.19.0"]) == rr.NOTHING_TO_DO
    assert "bngsim 0.19.0 is skipped on purpose: skipped by decision" in capsys.readouterr().out


def test_check_names_a_partial_suite_and_a_provisional_release(tmp_path, shell, local_main,
                                                               capsys):
    why = "produced by a rehearsal; to be replaced"
    repo = make_repo(tmp_path, index={"provisional_releases": {"0.18.0": why}, "suites": [
        {"suite": "ode-net", "snapshot": "ode-net/bngsim-0.18.0-abc", "partial": True},
        {"suite": "ssa-net", "snapshot": "ssa-net/bngsim-0.18.0-abc", "partial": False}]})
    assert check(repo, ["0.18.0"]) == rr.NOTHING_TO_DO
    out = capsys.readouterr().out
    assert "partial (jobs pending; publish again when they finish): ode-net\n" in out
    assert f"bngsim 0.18.0's results are provisional: {why}" in out
    assert rr.published_marks(None) == ([], {})


def test_check_says_when_the_pin_was_never_measured(tmp_path, shell, local_main, capsys):
    repo = make_repo(tmp_path, pin="0.19.0", index={"suites": [
        {"suite": "ode-net", "snapshot": "ode-net/bngsim-0.18.0-abc"}]})
    assert check(repo, ["0.18.0", "0.19.0"]) == rr.RUN_WAITING
    assert "launch 0.19.0" in capsys.readouterr().out


# --- launch, chain, collect --------------------------------------------------------

TIMING_CFG = {"time_limit": "10:00:00", "cpus_per_task": 44, "partition": "timing-nodes",
              "account": "acct", "qos": "normal", "constraint": "cpu_model:X",
              "node_type": "X | x86_64 | Linux", "setup": ["export TMPDIR=/tmp/u"],
              "pool_partitions": ["timing-nodes", "other-nodes"]}
# sinfo -N -o "%P|%N|%t|%f|%c|%X|%Y" over the pool partitions: model X has one idle node,
# Y two (o3 does not answer, o4 is drained), Z none; W is in no pool partition.
SINFO_X = "timing-nodes|t1|idle|cpu_vendor:intel,cpu_model:X|88|2|22\n" \
          "timing-nodes|t2|alloc|cpu_model:X|88|2|22\n"
SINFO = SINFO_X + ("other-nodes*|o1|idle|cpu_model:Y,ib:none|48|2|12\n"
                   "other-nodes*|o2|idle|cpu_model:Y|24|2|12\n"
                   "other-nodes*|o3|idle*|cpu_model:Y|24|2|12\n"
                   "other-nodes*|o4|drain|cpu_model:Y|24|2|12\n"
                   "other-nodes*|o5|mix|cpu_model:Z|64|2|16\n"
                   "elsewhere|e1|idle|cpu_model:W|8|1|8\n")


def fake_sinfo(shell, text: str = SINFO_X):
    shell.on(lambda a: a[0] == "sinfo", lambda a, kw: rr.Done(0, text))


def fake_sacct(shell, text: str = ""):
    """sacct: the run's tasks and their states (none: every job has ended)."""
    shell.on(lambda a: a[0] == "sacct", lambda a, kw: rr.Done(0, text))


def fake_probe(shell, name: str = "Fake CPU Y @ 1.00GHz"):
    """srun of the node-type probe: a node's model name line, uname -m, uname -s."""
    shell.on(lambda a: a[0] == "srun" and a[-1] == rr._PROBE,
             lambda a, kw: rr.Done(0, f"model name\t: {name}\nx86_64\nLinux\n"))
CORR_CFG = {"time_limit": "10:00:00", "cpus_per_task": 36, "partition": "any-nodes",
            "account": "acct", "qos": "normal", "setup": ["export PATH=$HOME/.pixi/bin:$PATH"]}


def make_configs(root: Path, *, long: bool = True) -> Path:
    d = root / "configs"
    d.mkdir()
    (d / rr.TIMING_CONFIG).write_text(yaml.safe_dump(TIMING_CFG))
    (d / rr.CORRECTNESS_CONFIG).write_text(yaml.safe_dump(CORR_CFG))
    if long:
        (d / rr.CORRECTNESS_LONG_CONFIG).write_text(
            yaml.safe_dump({**CORR_CFG, "qos": "long", "time_limit": "2-00:00:00"}))
        (d / rr.TIMING_LONG_CONFIG).write_text(
            yaml.safe_dump({**TIMING_CFG, "qos": "long", "time_limit": "2-00:00:00"}))
    return d


SWEEP_NAMES = ["rr-sbml", "structure-biomodels", "rm-nfsim"]
SC = "rr-sbml/m{}/bngsim-vs-roadrunner/auto/correctness"


class FakeBench:
    """``bench submit`` and friends: a submission packs ``tasks[kind]`` (job ids per
    task) less any job not selected, and sets ``long[kind]`` aside for a config that is
    not long, as bench submit --skip-long does. ``bench sweep`` the same way, from
    ``sweep_tasks`` (recorded in ``sweep_submits``); ``sweep plan`` answers
    ``sweep_plan``. sacctmgr answers ``qos`` (no limits by default) and ``squeue -u``
    answers ``queue`` (nothing else of the user's running)."""

    def __init__(self, shell: FakeShell, *, tasks: dict, long: dict | None = None,
                 sweep_tasks: dict | None = None):
        self.tasks, self.long = tasks, long or {}
        self.sweep_tasks = sweep_tasks if sweep_tasks is not None else {
            "correctness": [[SC.format(1)]]}
        self.next_id = 7000
        self.too_long_everywhere: dict = {}  # kind -> job ids too long for a long config too
        self.submits: list[dict] = []
        self.sweep_submits: list[dict] = []
        self.sweep_plan = ""
        self.qos, self.queue = "", ""
        shell.on(lambda a: a[0] == "fakebench", self)
        shell.on(lambda a: a[0] == "sbatch", self.sbatch)
        shell.on(lambda a: a[0] == "sacctmgr", lambda a, kw: rr.Done(0, self.qos))
        shell.on(lambda a: a[0] == "squeue" and "-u" in a, lambda a, kw: rr.Done(0, self.queue))
        fake_sinfo(shell)

    def sweep(self, argv, kw):
        sub = argv[2]
        if sub == "list":
            return rr.Done(0, "\n".join(SWEEP_NAMES) + "\n", "WARN pixi says something\n")
        if sub == "plan":
            return rr.Done(0, self.sweep_plan)
        if sub != "submit":
            return rr.Done(0, f"{sub} done\n")
        opts, i = {}, 3
        while i < len(argv):
            if argv[i] in ("--dry-run", "--skip-long", "--assume-pass"):
                opts[argv[i]] = True
                i += 1
            elif argv[i].startswith("--"):
                opts[argv[i]] = argv[i + 1]
                i += 2
            else:
                i += 1
        kind, config = opts["--kind"], Path(opts["--config"])
        tasks = [] if "long" in config.name else list(self.sweep_tasks.get(kind, []))
        self.sweep_submits.append({"kind": kind, "config": config, "dry": "--dry-run" in opts})
        if not tasks:
            return rr.Done(0, "nothing to run: every selected job has a current result\n")
        out = Path(opts["--out"]) / f"2026120{len(self.sweep_submits)}T000000Z"
        out.mkdir(parents=True)
        (out / "submit.sbatch").write_text("#!/bin/bash\n")
        (out / "plan.json").write_text(json.dumps({
            "config": yaml.safe_load(config.read_text()), "long": [],
            "tasks": [{"index": i, "est_seconds": 3600.0, "jobs": t}
                      for i, t in enumerate(tasks)]}))
        text = f"{sum(map(len, tasks))} jobs in {len(tasks)} array tasks\nwrote {out}\n"
        if "--dry-run" not in opts:
            self.next_id += 1
            text += f"submitted Slurm job {self.next_id}; logs in {out / 'logs'}\n"
        return rr.Done(0, text)

    def __call__(self, argv, kw):
        cmd = argv[1]
        if cmd == "doctor":
            return rr.Done(0, "{}\nOK   bngsim\nREADY\n")
        if cmd == "sweep":
            return self.sweep(argv, kw)
        if cmd != "submit":
            return rr.Done(0, f"{cmd} done\n")
        opts, pats, i = {}, [], 2
        flags = {"--dry-run", "--skip-long"}
        while i < len(argv):
            if argv[i] in flags:
                opts[argv[i]] = True
                i += 1
            elif argv[i].startswith("--"):
                opts[argv[i]] = argv[i + 1]
                i += 2
            else:
                pats.append(argv[i])
                i += 1
        kind, config = opts["--kind"], Path(opts["--config"]).name
        is_long = "long" in config
        chosen = lambda t: any(p in t.split("#")[0] or p in ("ode-net", "ssa-net")  # noqa: E731
                               for p in pats)
        long_units = [[t for t in u if chosen(t)] for u in self.long.get(kind, [])]
        long_units = [u for u in long_units if u]
        tasks = [[t for t in task if chosen(t)] for task in self.tasks.get(kind, [])]
        if is_long:  # the units too long for the normal config, and the jobs sent here
            worst = set(self.too_long_everywhere.get(kind, []))
            packed = [t for u in long_units + tasks for t in u if t.split("#")[0] not in worst]
            tasks = [packed] if packed else []
            long_units = [u for u in long_units if any(t.split("#")[0] in worst for t in u)]
        tasks = [t for t in tasks if t]
        if long_units and "--skip-long" not in opts:  # as bench submit refuses them
            cfg = yaml.safe_load(Path(opts["--config"]).read_text())
            return rr.Done(2, "", f"bench submit: {len(long_units)} problems are estimated to "
                                  "take longer than one allocation (1 s of "
                                  f"{cfg['time_limit']}):\n"
                           + "".join(f"  {' + '.join(u)}\n" for u in long_units)
                           + "Run them on a checked-out node with `bench run`, or pass "
                             "--skip-long to submit the rest.\n")
        est = (json.loads(Path(opts["--estimates"]).read_text())
               if "--estimates" in opts else None)
        self.submits.append({"kind": kind, "config": config, "patterns": pats,
                             "dry": "--dry-run" in opts, "tasks": tasks, "long": long_units,
                             "estimates": est})
        if not tasks:
            return rr.Done(0, "nothing to run: every selected job has a current result" + (
                f" ({len(long_units)} too long for one allocation, skipped)" if long_units
                else "") + "\n")
        out = Path(opts["--out"]) / f"2026120{len(self.submits)}T000000Z"
        out.mkdir(parents=True)
        (out / "submit.sbatch").write_text("#!/bin/bash\n")
        (out / "tasks").mkdir()
        (out / "logs").mkdir()
        for i, t in enumerate(tasks):
            (out / "tasks" / f"{i:04d}.txt").write_text("".join(f"{x}\n" for x in t))
        cfg = yaml.safe_load(Path(opts["--config"]).read_text())
        (out / "plan.json").write_text(json.dumps({
            "config": cfg, "tasks": [{"index": i, "est_seconds": 3600.0 * (i + 1), "jobs": t}
                                     for i, t in enumerate(tasks)],
            "long": long_units, "kind": kind, "waiting": [], "slurm_job_id": None}))
        text = f"{sum(map(len, tasks))} jobs in {len(tasks)} array tasks\nwrote {out}\n"
        if "--dry-run" not in opts:
            self.next_id += 1
            text += f"submitted Slurm job {self.next_id}; logs in {out / 'logs'}\n"
        return rr.Done(0, text)

    def sbatch(self, argv, kw):
        if "--test-only" in argv:
            return rr.Done(0, "", "sbatch: Job 1 to start at 2026-12-05T01:00:00 using 4 "
                                  "processors on nodes cn1 in partition any-nodes\n")
        self.next_id += 1
        return rr.Done(0, f"{self.next_id}\n")


C = "ode/m{}/bngsim-vs-run_network/auto/correctness"
T = "ode/m{}/bngsim-vs-run_network/auto/timing"


def launch_args(repo: Path, configs: Path, home: Path, *extra: str):
    argv = ["launch", "0.19.0", "--repo", str(repo), "--configs", str(configs), "--home",
            str(home), "--no-fetch", "--commit", "main", "--no-install", "--bench", "fakebench",
            "--python", "fakepython", "--no-mail", "--here", *extra]
    return argv


def test_launch_freezes_the_code_and_submits_correctness_then_the_chain(tmp_path, shell):
    repo = make_repo(tmp_path, pin="0.19.0")
    configs = make_configs(tmp_path)
    bench = FakeBench(shell, tasks={"correctness": [[C.format(1), C.format(2)], [C.format(3)]]},
                      long={"correctness": [[C.format(9) + "#bngsim"]]})
    assert rr.main(launch_args(repo, configs, tmp_path / "home")) == 0
    run = tmp_path / "home" / "run-bngsim-0.19.0"
    head = subprocess.run(["git", "-C", str(repo), "rev-parse", "main"], capture_output=True,
                          text=True, check=True).stdout.strip()
    m = json.loads((run / "RUN.json").read_text())
    assert m["commit"] == head and m["version"] == "0.19.0" and m["suites"] == ["ode-net",
                                                                               "ssa-net"]
    assert m["standards"] == ["dsmts", "discontinuity"]
    assert m["extra_standards"] == ["sbml-semantic", "sens-conformance"]
    assert m["sharding"] is True
    assert (run / ".cache").resolve() == (repo / ".cache").resolve()
    assert sorted(m["configs"]) == sorted(rr.CONFIGS)
    # The timing pool is model X (the only one in sinfo here), as the config names it.
    run_cfg = yaml.safe_load((run / rr.TIMING_CONFIG).read_text())
    assert run_cfg == {k: v for k, v in TIMING_CFG.items() if k != "pool_partitions"}
    assert m["timing_pool"]["constraint"] == "cpu_model:X"
    assert (configs / rr.TIMING_CONFIG).read_text() == yaml.safe_dump(TIMING_CFG)
    # Correctness only, never timing; the job whose part is too long goes to the long
    # array whole and is left out of the first.
    assert {s["kind"] for s in bench.submits} == {"correctness"}
    plan, normal, long = bench.submits
    assert plan["dry"] and plan["patterns"] == ["ode-net", "ssa-net", "dsmts/",
                                                   "discontinuity/", "sens_shard/"]
    assert not normal["dry"] and normal["config"] == rr.CORRECTNESS_CONFIG
    assert normal["patterns"] == [C.format(i) for i in (1, 2, 3)]
    assert long["config"] == rr.CORRECTNESS_LONG_CONFIG and long["patterns"] == [C.format(9)]
    roles = [(s["role"], s["job_id"]) for s in m["submissions"]]
    assert roles == [("correctness", "7001"), ("correctness-long", "7002"), ("chain", "7003")]
    chain_call = shell.called(["sbatch", "--parsable"])[-1]
    assert chain_call[2] == "--dependency=afterany:7001:7002"
    script = (run / m["submissions"][-1]["script"]).read_text()
    assert "#SBATCH --partition=any-nodes" in script and "#SBATCH --qos=normal" in script
    assert f"fakepython tools/release_run.py chain --run {run}" in script
    assert "--mail-type" not in script  # --no-mail
    assert "export PATH=$HOME/.pixi/bin:$PATH" in script
    assert subprocess.run(["bash", "-n", str(run / m["submissions"][-1]["script"])]).returncode == 0
    assert m["submissions"][0]["est_node_hours"] == 3.0  # 1 h + 2 h tasks
    assert m["cannot_fit"] == []
    # A second launch refuses; --resume submits what is left, as round 2.
    fake_sacct(shell, "7001_0|bngsim-corr|COMPLETED|0:0|01:00:00\n")
    assert rr.main(launch_args(repo, configs, tmp_path / "home")) == rr.ERROR
    assert rr.main(launch_args(repo, configs, tmp_path / "home", "--resume")) == 0
    m = json.loads((run / "RUN.json").read_text())
    assert m["round"] == 2 and m["submissions"][-1]["role"] == "chain"
    assert m["submissions"][-1]["round"] == 2


def test_an_old_run_does_not_gain_the_new_artifacts(tmp_path):
    """A run launched before #202 keeps its original scope on resume and publish."""
    run = rr.Run(tmp_path, manifest={"standards": ["dsmts", "discontinuity"]})
    assert run.extra_standards == []
    assert run.sharding is False


def test_discontinuity_publish_skips_amici_on_a_case_whose_build_did_not_finish(
        tmp_path, monkeypatch):
    """0.21.0's discontinuity set was not published: AMICI's build of one case timed
    out, so AMICI had no points for it and the publisher refused the run. Such a
    case is left out on AMICI alone -- only a build that ran out of time, in this
    run, of a case of the run's own suite."""
    run = rr.Run(tmp_path / "run", manifest={"bench": "fakebench"})
    cover = run.path / ".cache" / "discontinuity" / "coverage"
    cover.mkdir(parents=True)
    rows = run.path / "results" / "standards" / "discontinuity" / "rows" / "amici"
    rows.mkdir(parents=True)
    problems = run.path / "problems" / "standards"
    problems.mkdir(parents=True)
    timeout = {"in": None, "why": "the build did not finish: {'timeout': 'build x'}"}
    cases = {
        "many_switches_3000": timeout,  # skipped
        "floor_state": {"in": False, "why": "floor"},  # AMICI cannot be given it
        "abs_pow": {"in": True, "build_seconds": 37.3},
        # A crashed or erroring build is null too: the publisher should refuse it.
        "crashed": {"in": None, "why": "the build did not finish: {'crashed': 'SIGSEGV'}"},
        # Another run's timeout in the shared cache, where this run has AMICI's rows.
        "built_here": timeout,
        # A case the run's suite no longer has.
        "gone": timeout,
    }
    for case, entry in cases.items():
        (cover / f"{case}.json").write_text(json.dumps(entry))
        if case != "gone":
            (problems / f"discontinuity_{case}.yaml").write_text("id: x\n")
    (cover / "torn.json").write_text("{")
    (rows / "built_here.jsonl").write_text("{}\n")
    assert rr.discontinuity_unbuilt(run.path, run.path / "results") == ["many_switches_3000"]
    calls = []

    class Fake:
        def __init__(self, done):
            self.done = done

        def run(self, argv, **kw):
            calls.append(argv)
            return self.done

    crash = rr.Done(1, "", "WARN pixi\nwarning: something first\n"
                           "Traceback (most recent call last):\n"
                           '  File "x", line 1, in <module>\n'
                           "RuntimeError: the run is incomplete")
    monkeypatch.setattr(rr, "SHELL", Fake(crash))
    pub = tmp_path / "pub"
    pub.mkdir()
    ok, why = rr._publish_discontinuity(run, pub)
    argv = calls[0]
    assert argv[argv.index("--skip") + 1] == "many_switches_3000:amici"
    assert argv[argv.index("--exclude-reason") + 1] == rr.DISCONTINUITY_UNBUILT_REASON
    # A crash is reported by its exception, wherever its traceback starts.
    assert (ok, why) == (False, "RuntimeError: the run is incomplete")

    def wrote(argv, kw):
        dest = Path(argv[argv.index("--out") + 1]) / "standards" / "discontinuity" / "snap"
        dest.mkdir(parents=True)
        return rr.Done(0, "published\n")

    class Publishes:
        def run(self, argv, **kw):
            calls.append(argv)
            return wrote(argv, kw)

    monkeypatch.setattr(rr, "SHELL", Publishes())
    ok, info = rr._publish_discontinuity(run, pub)
    assert ok and "AMICI left out of many_switches_3000" in info
    (cover / "many_switches_3000.json").write_text(json.dumps({"in": True}))
    calls.clear()
    monkeypatch.setattr(rr, "SHELL", Fake(crash))
    rr._publish_discontinuity(run, pub)
    assert "--skip" not in calls[0] and "--exclude-reason" not in calls[0]


def test_extra_results_are_complete_only_with_every_payload(tmp_path):
    run = rr.Run(tmp_path, manifest={})
    for name, files in (("sbml-semantic", ("record.json", "sbml_test_suite_results.json",
                                           "score_results.json")),
                        ("sens-conformance", ("record.json", "oracle.json", "fixtures.json",
                                              "arbitration.json"))):
        dest = tmp_path / "results" / "standards" / name
        dest.mkdir(parents=True)
        assert not rr._extra_complete(run, name)
        for i, f in enumerate(files):
            (dest / f).write_text("{}")
            assert rr._extra_complete(run, name) == (i == len(files) - 1)


def test_extra_standard_commands_must_write_their_payloads(tmp_path, monkeypatch):
    """A zero exit is not enough: the publish step needs every result file."""
    monkeypatch.setattr(rr, "SBML_SHARDS", 1)
    run = rr.Run(tmp_path, manifest={"bench": "fakebench"})
    calls = []

    def no_output(argv, **kw):
        calls.append(argv)
        return rr.Done(0, "", "")

    monkeypatch.setattr(run, "run_bench", no_output)
    ok, info = rr._run_extra_standard(run, "sbml-semantic")
    assert not ok and "incomplete" in info
    assert [c[:2] for c in calls] == [
        ["standards", "fetch"], ["standards", "run"], ["standards", "merge"],
        ["standards", "score"]]
    assert all("--cache" in c and "--results" in c for c in calls
               if c[1] in ("run", "score"))

    calls.clear()
    run.results = tmp_path / "results"

    def write_payloads(argv, **kw):
        calls.append(argv)
        if argv[:2] == ["standards", "score"]:
            dest = rr._extra_results(run, "sbml-semantic")
            dest.mkdir(parents=True, exist_ok=True)
            for name in rr.EXTRA_FILES["sbml-semantic"]:
                (dest / name).write_text("{}")
        return rr.Done(0, "", "")

    monkeypatch.setattr(run, "run_bench", write_payloads)
    assert rr._run_extra_standard(run, "sbml-semantic") == (
        True, "commands finished; results written")
    assert [c[:2] for c in calls] == [
        ["standards", "fetch"], ["standards", "run"], ["standards", "merge"],
        ["standards", "score"]]


def test_extra_standard_states_are_missing_stale_or_fresh(tmp_path, monkeypatch):
    from bench import sens_conformance, standards

    run = rr.Run(tmp_path, manifest={})
    assert rr._extra_state(run, "sbml-semantic")["states"] == {"missing": 1}

    dest = rr._extra_results(run, "sbml-semantic")
    dest.mkdir(parents=True)
    (dest / "record.json").write_text("{}")
    for name in rr.EXTRA_FILES["sbml-semantic"][1:]:
        (dest / name).write_text("{}")
    assert rr._extra_state(run, "sbml-semantic")["states"] == {"stale": 1}

    fair, official = dest / "sbml_test_suite_results.json", dest / "score_results.json"
    record = {
        "name": standards.NAME, "conventions": standards.CONVENTIONS,
        "engines": list(standards.ALL_RUN_ENGINES),
        "selection": rr.SBML_SELECTION,
        "files": {"fair": {"sha256": standards.sha256_file(fair)},
                  "official": {"sha256": standards.sha256_file(official)}},
    }
    (dest / "record.json").write_text(json.dumps(record))
    monkeypatch.setattr(standards, "_current", lambda rec: True)
    assert rr._extra_state(run, "sbml-semantic") == {
        "jobs": 1, "states": {"fresh": 1}, "complete": True, "open": []}

    dest = rr._extra_results(run, "sens-conformance")
    dest.mkdir(parents=True)
    for name in rr.EXTRA_FILES["sens-conformance"]:
        (dest / name).write_text("{}")
    (dest / "record.json").write_text(json.dumps({
        "name": sens_conformance.NAME, "selection": rr.SENS_SELECTION}))
    assert rr._extra_state(run, "sens-conformance")["states"] == {"stale": 1}
    monkeypatch.setattr(sens_conformance, "current", lambda rec: True)
    assert rr._extra_state(run, "sens-conformance")["complete"]


def test_prepare_extra_standards_runs_only_what_is_not_current(tmp_path, monkeypatch):
    run = rr.Run(tmp_path, manifest={"extra_standards": list(rr.EXTRA_STANDARDS)})
    before = {
        "sbml-semantic": {"complete": True, "open": []},
        "sens-conformance": {"complete": False, "open": [
            {"reason": "record.json is stale"}]},
    }
    after = {
        "sbml-semantic": {"complete": True, "open": []},
        "sens-conformance": {"complete": True, "open": []},
    }
    answers = iter((before, after))
    calls = []
    monkeypatch.setattr(rr, "_extra_states_for_publish", lambda run: next(answers))
    monkeypatch.setattr(rr, "_run_extra_standard",
                        lambda run, name, force=False: calls.append((name, force)) or (
                            True, "commands finished; results written"))
    prepared = rr._prepare_extra_standards(run)
    assert calls == [("sens-conformance", True)]
    assert prepared["sbml-semantic"] == (True, "results already complete and current")
    assert prepared["sens-conformance"] == (True, "results written and current")


def test_a_run_remembers_its_results_directory(tmp_path):
    results_dir = tmp_path / "elsewhere" / "results"
    (tmp_path / rr.MANIFEST).write_text(json.dumps({"results": str(results_dir)}))
    assert rr.Run(tmp_path).load().results == results_dir


def test_sweeps_driver_reenters_the_environment_with_yaml(monkeypatch):
    """sweeps_run.py re-execs on a compute node with a clean environment, which hides
    a user-site PyYAML; it must re-enter the pixi environment as release_run does."""
    sr = rr._sweeps_run()
    seen = []
    monkeypatch.setattr(rr, "_in_an_environment_with_yaml", lambda *a: seen.append(a))
    monkeypatch.setattr(sr, "cmd_launch", lambda args: 0)
    assert sr.main(["launch", "0.19.0"]) == 0
    assert seen == [(Path(sr.__file__).resolve(), ["launch", "0.19.0"])]


def test_prepare_env_provisions_pybnf_for_fit_net_only(tmp_path, shell):
    """A fresh run worktree has no .venv-pybnf; launch must create it before doctor,
    or fit-net's submission fails (the 0.20.0 re-run's first launch did)."""
    run = rr.Run(tmp_path / "run", manifest={
        "suites": ["fit-net"], "bench": "fakebench", "python": "fakepython"})
    run.path.mkdir()
    (run.state / "logs").mkdir(parents=True)
    (run.path / rr.CORRECTNESS_CONFIG).write_text(yaml.safe_dump(CORR_CFG))
    calls = []
    shell.on(lambda a: a[0] == "fakepython",
             lambda a, kw: calls.append(a) or rr.Done(0, "provisioned\n"))
    shell.on(lambda a: a[0] == "fakebench", lambda a, kw: rr.Done(0, "READY\n"))
    args = argparse.Namespace(no_install=True, allow_not_ready=False)

    rr._prepare_env(run, args)
    assert calls == [["fakepython", "tools/provision_pybnf.py"]]

    # A resume with the environment installed reuses the interpreter it made.
    py = run.path / ".venv-pybnf" / "bin" / "python"
    py.parent.mkdir(parents=True)
    py.write_text("", encoding="utf-8")
    calls.clear()
    rr._prepare_env(run, args, install=False)
    assert calls == []

    # The other suites need no PyBNF interpreter.
    run.manifest["suites"] = ["ode-net"]
    calls.clear()
    rr._prepare_env(run, args)
    assert calls == []


def test_launch_refuses_a_commit_that_does_not_pin_the_release(tmp_path, shell, capsys):
    repo = make_repo(tmp_path, pin="0.18.0")
    FakeBench(shell, tasks={})
    assert rr.main(launch_args(repo, make_configs(tmp_path), tmp_path / "home")) == rr.ERROR
    assert "pins bngsim 0.18.0, not 0.19.0: merge the bump first" in capsys.readouterr().err
    assert not (tmp_path / "home" / "run-bngsim-0.19.0").exists()


def test_launch_without_a_long_config_records_what_cannot_fit(tmp_path, shell):
    repo = make_repo(tmp_path, pin="0.19.0")
    FakeBench(shell, tasks={"correctness": [[C.format(1)]]},
              long={"correctness": [[C.format(9)]]})
    assert rr.main(launch_args(repo, make_configs(tmp_path, long=False), tmp_path / "home")) == 0
    m = json.loads((tmp_path / "home" / "run-bngsim-0.19.0" / "RUN.json").read_text())
    assert [s["role"] for s in m["submissions"]] == ["correctness", "chain"]
    assert m["cannot_fit"][0]["units"] == [[C.format(9)]]


def test_dry_launch_submits_nothing_and_asks_sbatch_about_every_script(tmp_path, shell,
                                                                        monkeypatch):
    repo = make_repo(tmp_path, pin="0.19.0")
    bench = FakeBench(shell, tasks={"correctness": [[C.format(1)]]})
    monkeypatch.setenv("SLURM_JOB_ID", "555")  # the allocation the dry run runs in
    assert rr.main(launch_args(repo, make_configs(tmp_path), tmp_path / "home",
                               "--dry-run", "--test-only")) == 0
    assert all(s["dry"] for s in bench.submits)
    assert shell.called(["sbatch", "--parsable"]) == []
    tests = [c for c in shell.called(["sbatch", "--test-only"]) if c[-1].endswith(".sbatch")]
    assert len(tests) == 2 and tests[1][2] == "--dependency=afterany:555"
    m = json.loads((tmp_path / "home" / "run-bngsim-0.19.0" / "RUN.json").read_text())
    assert m["dry_run"] and all(s["job_id"] is None for s in m["submissions"])
    assert all(s["test_only"].startswith("accepted: ") for s in m["submissions"])


def test_chain_submits_timing_then_collect_after_it(tmp_path, shell):
    repo = make_repo(tmp_path, pin="0.19.0")
    configs = make_configs(tmp_path)
    bench = FakeBench(shell, tasks={"correctness": [[C.format(1)]],
                                    "timing": [[T.format(1), T.format(2)]]},
                      long={"timing": [[T.format(8)]]})
    assert rr.main(launch_args(repo, configs, tmp_path / "home")) == 0
    run = tmp_path / "home" / "run-bngsim-0.19.0"
    assert rr.main(["chain", "--run", str(run)]) == 0
    m = json.loads((run / "RUN.json").read_text())
    timing = [s for s in bench.submits if s["kind"] == "timing"]
    assert [s["config"] for s in timing] == [rr.TIMING_CONFIG, rr.TIMING_CONFIG,
                                             rr.TIMING_LONG_CONFIG]
    # The plan selects the sharding jobs by pattern; the submissions then name the
    # selected job ids (the fake has no sens_shard tasks).
    assert timing[0]["patterns"] == ["ode-net", "ssa-net", "sens_shard/"]
    assert shell.called(["fakebench", "rescore"])
    roles = [(s["role"], s["job_id"]) for s in m["submissions"]]
    assert roles[-3:] == [("timing", "7003"), ("timing-long", "7004"), ("collect", "7005")]
    assert shell.called(["sbatch", "--parsable"])[-1][2] == "--dependency=afterany:7003:7004"
    script = (run / m["submissions"][-1]["script"]).read_text()
    assert f"fakepython tools/release_run.py collect --run {run}" in script


def test_an_engine_that_passes_now_puts_an_earlier_timing_out_of_date():
    history = {"job_id": T.format(1), "wall_seconds": 7874.0, "bngsim_error": "",
               "copasi_error": "TIMEOUT in the correctness job, so not timed (...)",
               "amici_error": "TIMEOUT in the correctness job, so not timed (...)",
               "roadrunner_error": "crashed in its trial", "nfsim_error": "crashed"}
    current = {"verdicts": {"copasi": {"passed": True}, "roadrunner": {"passed": False,
                                                                       "refuted_by": ["x"]},
                            "run_network": {"passed": True}},
               "amici_error": "TIMEOUT: no result within the 3600 s per-engine budget"}
    # COPASI passed: new. AMICI failed again, libRoadRunner was refuted, NFsim has no
    # verdict; run_network was timed before. None of those is new.
    assert rr.newly_timed(history, current) == ["copasi"]
    assert rr.newly_timed(history, {**current, "copasi_error": "crashed"}) == []
    assert rr.newly_timed({"job_id": T.format(1)}, current) == []
    assert rr.cold_seconds({"measurements": {"references": {"copasi": {"cold_seconds": 3454.5}}},
                            "wall_seconds": 9190.0}, "copasi") == 3454.5
    # The PSA harness records its engines under measurements.engines. Its five
    # run_network variants must not each be priced at the whole correctness job.
    assert rr.cold_seconds({"measurements": {"engines": {
        "run_network@nc=10": {"cold_seconds": 171.3}}}, "wall_seconds": 4366.1},
        "run_network@nc=10") == 171.3
    assert rr.cold_seconds({"wall_seconds": 9190.0}, "copasi") == 9190.0  # holds it


def write_imoto_like(history: Path | None, results: Path | None, n: int = 1) -> None:
    """A timing record that left COPASI out (it timed out in that run's correctness
    job), and this run's correctness record, in which COPASI passed."""
    if history is not None:
        write_record(history, T.format(n), 7874.0, "2026-12-05T11:49:13+00:00",
                     copasi_error="TIMEOUT in the correctness job, so not timed (TIMEOUT: ...)")
    if results is None:
        return
    write_record(results, C.format(n), 9190.0, "2026-12-07T04:29:40+00:00",
                 verdicts={"copasi": {"passed": True}, "run_network": {"passed": True}},
                 measurements={"references": {"copasi": {"cold_seconds": 3454.0}}})


def test_a_timing_job_whose_estimate_is_out_of_date_goes_to_the_long_config(tmp_path, shell):
    repo = make_repo(tmp_path, pin="0.19.0")
    configs, home = make_configs(tmp_path), tmp_path / "home"
    old = home / "run-bngsim-0.18.0" / "results"
    write_record(old, T.format(2), 60.0, "2026-12-05T00:00:00+00:00")
    bench = FakeBench(shell, tasks={"correctness": [[C.format(1), C.format(2)]],
                                    "timing": [[T.format(1), T.format(2)]]})
    write_imoto_like(old, None)
    assert rr.main(launch_args(repo, configs, home)) == 0
    run = home / "run-bngsim-0.19.0"
    # The correctness arrays ran: COPASI passed on m1 this time.
    write_imoto_like(None, run / "results")
    write_record(run / "results", C.format(2), 30.0, "2026-12-07T00:00:00+00:00",
                 verdicts={"run_network": {"passed": True}})
    assert rr.main(["chain", "--run", str(run)]) == 0
    m = json.loads((run / "RUN.json").read_text())
    timing = [s for s in bench.submits if s["kind"] == "timing" and not s["dry"]]
    assert [(s["config"], s["patterns"]) for s in timing] == [
        (rr.TIMING_CONFIG, [T.format(2)]), (rr.TIMING_LONG_CONFIG, [T.format(1)])]
    est = timing[1]["estimates"]
    # 1.25 x its earlier 7874 s, and 1.25 x 8 x COPASI's 3454 s cold run: 12.3 h.
    assert est[T.format(1)]["seconds"] == round(1.25 * 7874.0 + 1.25 * 8 * 3454.0, 1)
    assert est[T.format(1)]["out_of_date"] == {"engines": ["copasi"],
                                               "cold_seconds": {"copasi": 3454.0},
                                               "mostly_new": True}
    assert "out_of_date" not in est[T.format(2)] and est[T.format(2)]["seconds"] == 75.0
    why = {e["job"]: e["why"] for e in m["sent_long"]}
    assert why == {T.format(1): "copasi passed this run's correctness job but was not timed "
                                "in the run its estimate is from (cold copasi 3454 s)"}
    assert any("1 jobs whose estimate is out of date go to slurm.timing-long.yaml" in e["what"]
               for e in m["events"])


def test_a_new_engine_that_adds_little_stays_on_the_normal_config(tmp_path, shell):
    # Froehlich 2023's case: AMICI, from the build store, now passes (cold 5.7 s) on a
    # job its earlier run timed in hours without it. Planned at more, not sent long.
    repo = make_repo(tmp_path, pin="0.19.0")
    configs, home = make_configs(tmp_path), tmp_path / "home"
    old = home / "run-bngsim-0.18.0" / "results"
    write_record(old, T.format(1), 4000.0, "2026-12-05T00:00:00+00:00",
                 amici_error="TIMEOUT in the correctness job, so not timed (TIMEOUT: ...)")
    bench = FakeBench(shell, tasks={"correctness": [[C.format(1)]], "timing": [[T.format(1)]]})
    assert rr.main(launch_args(repo, configs, home)) == 0
    run = home / "run-bngsim-0.19.0"
    write_record(run / "results", C.format(1), 2400.0, "2026-12-07T00:00:00+00:00",
                 verdicts={"amici": {"passed": True}, "run_network": {"passed": True}},
                 measurements={"references": {"amici": {"cold_seconds": 5.7}}})
    assert rr.main(["chain", "--run", str(run)]) == 0
    timing = [s for s in bench.submits if s["kind"] == "timing" and not s["dry"]]
    assert [s["config"] for s in timing] == [rr.TIMING_CONFIG]
    e = timing[0]["estimates"][T.format(1)]
    assert e["seconds"] == round(1.25 * 4000.0 + 1.25 * 8 * 5.7, 1)
    assert e["out_of_date"] == {"engines": ["amici"], "cold_seconds": {"amici": 5.7},
                                "mostly_new": False}
    assert not json.loads((run / "RUN.json").read_text()).get("sent_long")


def test_a_short_job_whose_new_engine_is_most_of_it_stays_on_the_normal_config(
        tmp_path, shell):
    # Pappalardo 2016's case: COPASI crashed in the earlier timing's own trial (72 s
    # without it), and passes this run's correctness job (cold 4.5 s). Mostly new, but
    # a couple of minutes: no reason to wait on the long QOS.
    repo = make_repo(tmp_path, pin="0.19.0")
    configs, home = make_configs(tmp_path), tmp_path / "home"
    write_record(home / "run-bngsim-0.18.0" / "results", T.format(1), 72.0,
                 "2026-12-05T00:00:00+00:00", copasi_error="crashed: killed by signal 11")
    bench = FakeBench(shell, tasks={"correctness": [[C.format(1)]], "timing": [[T.format(1)]]})
    assert rr.main(launch_args(repo, configs, home)) == 0
    run = home / "run-bngsim-0.19.0"
    write_record(run / "results", C.format(1), 40.0, "2026-12-07T00:00:00+00:00",
                 verdicts={"copasi": {"passed": True}},
                 measurements={"references": {"copasi": {"cold_seconds": 4.5}}})
    assert rr.main(["chain", "--run", str(run)]) == 0
    timing = [s for s in bench.submits if s["kind"] == "timing" and not s["dry"]]
    assert [s["config"] for s in timing] == [rr.TIMING_CONFIG]
    e = timing[0]["estimates"][T.format(1)]
    assert e["seconds"] == 135.0 and e["out_of_date"]["mostly_new"] is True
    assert not json.loads((run / "RUN.json").read_text()).get("sent_long")


def test_an_out_of_date_estimate_without_a_long_config_stays_on_the_normal_one(
        tmp_path, shell):
    repo = make_repo(tmp_path, pin="0.19.0")
    home = tmp_path / "home"
    bench = FakeBench(shell, tasks={"correctness": [[C.format(1)]], "timing": [[T.format(1)]]})
    write_imoto_like(home / "run-bngsim-0.18.0" / "results", None)
    assert rr.main(launch_args(repo, make_configs(tmp_path, long=False), home)) == 0
    run = home / "run-bngsim-0.19.0"
    write_imoto_like(None, run / "results")
    assert rr.main(["chain", "--run", str(run)]) == 0
    timing = [s for s in bench.submits if s["kind"] == "timing" and not s["dry"]]
    assert [s["config"] for s in timing] == [rr.TIMING_CONFIG]
    assert timing[0]["estimates"][T.format(1)]["out_of_date"]["engines"] == ["copasi"]
    assert not json.loads((run / "RUN.json").read_text()).get("sent_long")


def test_a_failed_timing_submission_still_ends_in_a_report(tmp_path, shell):
    repo = make_repo(tmp_path, pin="0.19.0")
    FakeBench(shell, tasks={"correctness": [[C.format(1)]]})
    assert rr.main(launch_args(repo, make_configs(tmp_path), tmp_path / "home")) == 0
    run = tmp_path / "home" / "run-bngsim-0.19.0"
    shell.handlers.insert(0, (lambda a: a[:2] == ["fakebench", "submit"],
                              lambda a, kw: rr.Done(2, "", "bench submit: sbatch failed")))
    assert rr.main(["chain", "--run", str(run)]) == 1
    m = json.loads((run / "RUN.json").read_text())
    assert m["submissions"][-1]["role"] == "collect" and m["submissions"][-1]["dependency"] is None
    assert any("chain: DriverError" in e["what"] for e in m["events"])


def test_status_tabulates_the_runs_jobs(tmp_path, shell, capsys):
    repo = make_repo(tmp_path, pin="0.19.0")
    FakeBench(shell, tasks={"correctness": [[C.format(1)], [C.format(2)]]})
    assert rr.main(launch_args(repo, make_configs(tmp_path), tmp_path / "home")) == 0
    shell.on(lambda a: a[0] == "sacct", lambda a, kw: rr.Done(0, (
        "7001_0|bngsim-corr|COMPLETED|0:0|01:00:00\n7001_1|bngsim-corr|TIMEOUT|0:0|10:00:00\n"
        "7002|bngsim-0.19.0-chain|PENDING|0:0|00:00:00\n")))
    shell.on(lambda a: a[0] == "squeue", lambda a, kw: rr.Done(0, "7002|PENDING|Dependency\n"))
    assert rr.main(["status", "0.19.0", "--home", str(tmp_path / "home"), "--plan", "none"]) == 0
    out = capsys.readouterr().out
    assert re.search(r"correctness\s+7001\s+2\s+3\.0\s+COMPLETED 1, TIMEOUT 1", out)
    assert re.search(r"chain\s+7002 .*PENDING 1 \(Dependency\)", out)


# --- the report, with the real harness on the real suites ---------------------------

FPS = {jobs.CORRECTNESS: {"bngsim": {"version": "0.19.0", "build_commit": "abc"}},
       jobs.TIMING: {"bngsim": {"version": "0.19.0", "build_commit": "abc"},
                     "node_type": TIMING_CFG["node_type"]}}


@pytest.fixture
def report_run(tmp_path, monkeypatch, shell):
    """A run of the real problems and published/ against a scratch results directory."""
    run = tmp_path / "run"
    run.mkdir()
    for name in ("problems", "published", "src"):
        (run / name).symlink_to(REPO / name)
    (run / rr.TIMING_CONFIG).write_text(yaml.safe_dump(TIMING_CFG))
    (run / "RUN.json").write_text(json.dumps({"version": "0.19.0", "commit": "f" * 40,
                                              "suites": ["ode-net"], "submissions": []}))
    monkeypatch.setattr(results, "fingerprints_now", lambda: FPS)
    shell.on(lambda a: a[0] == "sacct", lambda a, kw: rr.Done(0, ""))
    members = specs.suite_members(specs.load_all(REPO / "problems"))["ode-net"]
    ode = [j for j in jobs.jobs_for(members) if j.capability == "ode"]
    return rr.Run(run, results=tmp_path / "results").load(), ode


def put(res: Path, job, rec: dict) -> None:
    fp = FPS[job.kind]
    results.write_result(res, job, {"outcome": "PASS", **rec,
                                    "key": results.freshness_key(job, fp),
                                    "key_parts": results.key_parts(job, fp)})


def test_an_empty_run_is_incomplete_everywhere(report_run):
    run, ode = report_run
    states = rr.suite_states(run)["ode-net"]
    assert not states["complete"] and states["jobs"] == len(ode)
    assert states["states"] == {"missing": sum(j.kind == jobs.CORRECTNESS for j in ode),
                                "waiting": sum(j.kind == jobs.TIMING for j in ode)}


def test_sharding_is_complete_only_when_every_job_is_fresh(report_run):
    run, _ = report_run
    run.manifest["sharding"] = True
    problems = specs.load_all(REPO / "problems")
    shard = [j for j in jobs.jobs_for(problems) if j.id.startswith(rr.SHARDING_PATTERN)]
    assert len(shard) == 16

    state = rr.suite_states(run)["sens_shard"]
    assert state["jobs"] == 16 and not state["complete"]
    assert state["states"] == {"missing": 8, "waiting": 8}

    for job in shard:
        put(run.results, job, {"outcome": "PASS"})
    state = rr.suite_states(run)["sens_shard"]
    assert state["complete"] and not state["open"]

    # A correctness DIFF blocks its whole-node timing, and sharding.publish refuses
    # the snapshot: unlike a suite, blocked is not complete.
    corr = next(j for j in shard if j.kind == jobs.CORRECTNESS)
    timing = next(j for j in shard if j.kind == jobs.TIMING and j.requires == corr.id)
    put(run.results, corr, {"outcome": "DIFF"})
    results.result_path(run.results, timing).unlink()
    state = rr.suite_states(run)["sens_shard"]
    assert not state["complete"]
    assert any(o["job"] == timing.id and o["state"] == "blocked" for o in state["open"])


def test_the_report_tallies_bngsim_and_lists_what_needs_a_human(report_run):
    run, ode = report_run
    res = run.results
    corr = [j for j in ode if j.kind == jobs.CORRECTNESS]
    # A member no reviewed attribution covers, and a COPASI crash the ledger does not list.
    attributed = {d.problem for d in attribution.load(REPO / "published").diffs}
    known = rr._known_failures(REPO / "published")
    diff = next(j for j in corr if j.problem not in attributed)
    crash = next(j for j in corr if j is not diff
                 and ("ode-net", j.problem, "copasi", "crash") not in known)
    rest = [j for j in corr if j not in (diff, crash)]
    put(res, diff, {"outcome": "DIFF", "verdicts": {
        "roadrunner": {"passed": False, "max_err_over_peak": 0.25},
        "run_network": {"passed": True}}})
    put(res, crash, {"outcome": "REFERENCE_FAILED", "verdicts": {"run_network": {"passed": True}},
                     "copasi_error": "RuntimeError: a reference crash nobody has seen"})
    for j in rest:
        put(res, j, {"verdicts": {"run_network": {"passed": True}}})
    for j in ode:
        if j.kind == jobs.TIMING and j.requires != diff.id:
            put(res, j, {})
    rep = rr.build_report(run)
    s = rep["suites"]["ode-net"]
    assert s["complete"], s["open"]  # the DIFF's timing is blocked, not missing
    assert s["bngsim"] == {"jobs": len(corr), "correct": len(corr) - 1, "wrong": 1,
                           "declines": 0, "not_judged": 0, "no_result": 0}
    assert [x["job"] for x in rep["needs_human"]] == [diff.id]
    assert "roadrunner (max error / peak 0.25" in rep["needs_human"][0]["diffs"][0]
    assert [(x["engine"], x["kind"]) for x in rep["new_reference_failures"]] == [
        ("copasi", "crash")]
    md = rr.report_markdown(rep)
    assert "## Disagreements that stand: a human needs to look (1)" in md
    assert "| ode-net | " in md and "release_run.py publish 0.19.0" in md


def test_the_report_judges_findings_by_the_publications_attributions(report_run, shell):
    """#302: the run worktree stays at the run's commit, so an attribution merged on main
    after the launch reaches the report the way it reaches the publication: through the
    commit the publication renders with. Where that commit's attributions cannot be read,
    publish would fail on them too, or apply none: the report says so, and that stops the
    release."""
    run, ode = report_run
    corr = [j for j in ode if j.kind == jobs.CORRECTNESS]
    attributed = {d.problem for d in attribution.load(REPO / "published").diffs}
    diff = next(j for j in corr if j.problem not in attributed)
    put(run.results, diff, {"outcome": "DIFF",
                            "environment": {"roadrunner": {"version": "9.9.9"}},
                            "verdicts": {"roadrunner": {"passed": False, "max_err_over_peak": 0.25},
                                         "run_network": {"passed": True}}})
    later = yaml.safe_load((REPO / "published" / attribution.FILE).read_text())
    later["diffs"].append({"suite": "ode-net", "problem": diff.problem, "setting": diff.setting,
                           "engine": "roadrunner", "version": "9.9.9", "wrong": "reference",
                           "reason": "established after the launch",
                           "evidence": "https://example.org/evidence"})
    pin, broken, absent = "a" * 40, "b" * 40, "c" * 40
    tree = {(pin, f"published/{attribution.FILE}"): yaml.safe_dump(later),
            (broken, f"published/{attribution.FILE}"): "schema: 99\n"}

    def show(a, kw):
        ref, _, path = a[4].partition(":")
        text = tree.get((ref, path))
        return rr.Done(0, text) if text is not None else rr.Done(128, "", f"fatal: {a[4]}")

    shell.on(lambda a: a[:2] == ["git", "-C"] and a[3:4] == ["show"], show)

    rep = rr.build_report(run)
    assert [x["job"] for x in rep["needs_human"]] == [diff.id]
    assert rep["attributions"] == "the run's own commit ffffffffffff"
    assert rep["attributions_problem"] is None
    # The DIFF blocks its timing.
    timed = sum(j.kind == jobs.TIMING and j.requires == diff.id for j in ode)
    assert timed and rep["suites"]["ode-net"]["states"].get("blocked") == timed
    assert "withheld" not in rep["suites"]["ode-net"]["states"]
    assert not shell.called(["git", "-C", str(run.path), "show"])

    run.manifest["publish_commit"] = pin
    rep = rr.build_report(run)
    assert rep["needs_human"] == [] and rep["attributions_problem"] is None
    assert rep["attributions"] == "the commit the publication renders with, aaaaaaaaaaaa"
    assert ("Findings judged by the attributions of the commit the publication renders "
            "with, aaaaaaaaaaaa.") in rr.report_markdown(rep)
    # Attributed after the launch, the DIFF's timing never ran: publish withholds it.
    assert rep["suites"]["ode-net"]["states"].get("withheld") == timed
    assert "blocked" not in rep["suites"]["ode-net"]["states"]

    for ref, why in ((absent, "is not readable at cccccccccccc"),
                     (broken, "the attributions of bbbbbbbbbbbb do not parse with this run's "
                              "harness: AttributionError")):
        run.manifest["publish_commit"] = ref
        rep = rr.build_report(run)
        assert [x["job"] for x in rep["needs_human"]] == [diff.id], ref
        assert rep["attributions"] == "the run's own commit ffffffffffff, not the publication's"
        assert why in rep["attributions_problem"], rep["attributions_problem"]
        assert "publish would fail on them, or apply none" in rr.report_markdown(rep)


def test_estimate_and_the_assumed_pass_records_the_chain_dry_run_reads(tmp_path, monkeypatch,
                                                                       capsys):
    monkeypatch.setattr(results, "fingerprints_now", lambda: FPS)
    configs = make_configs(tmp_path)
    dest = tmp_path / "assumed"
    assert rr.main(["estimate", "--root", str(REPO), "--configs", str(configs),
                    "--assume-pass", str(dest)]) == 0
    out = capsys.readouterr().out
    assert re.search(r"^correctness\s+any-nodes\s+normal\s+10:00:00\s+\d+", out, re.M)
    assert re.search(r"^timing\s+timing-nodes\s+normal\s+10:00:00\s+\d+", out, re.M)
    assert "longest unit: " in out
    # With every correctness job recorded as passed, a timing-only submission packs every
    # suite's timing jobs and no correctness job.
    problems = specs.load_all(REPO / "problems")
    all_jobs = jobs.jobs_for(problems)
    members = specs.suite_members(problems)
    chosen = [j for s, ms in members.items() for j in all_jobs
              if j.problem in {p.id for p in ms} and j.capability == specs.SUITES[s][0]]
    recs = [json.loads(p.read_text()) for p in dest.rglob("*.json")]
    assert recs and all(r["outcome"] == "PASS" and r["synthetic"] for r in recs)
    # A new run also plans parameter sharding, which is not a suite.
    shard = [j for j in all_jobs if j.id.startswith(rr.SHARDING_PATTERN)]
    assert shard and {j.id for j in shard if j.kind == jobs.CORRECTNESS} <= {
        r["job_id"] for r in recs}
    todo = slurm.to_run(chosen, dest, FPS, kind=jobs.TIMING)
    assert {j.id for j in todo} == {j.id for j in chosen if j.kind == jobs.TIMING}


# --- bump --------------------------------------------------------------------------


def fake_bump_node(shell: FakeShell, *, ready: bool = True, tests_rc: int = 0) -> None:
    """The bump's compute-node steps: pixi lock moves bngsim in pixi.lock, doctor and the
    tests write their outputs, and publish --index records the release in the index."""
    def node(argv, kw):
        cwd = Path(argv[argv.index("_") + 1])
        cmd = argv[argv.index("_") + 2:]
        state = cwd / rr.STATE
        if cmd[0] == "bash":  # bump-node.sh on a correctness node
            pin = rr.pinned_bngsim((cwd / "pixi.toml").read_text())
            (cwd / "pixi.lock").write_text(f"    - pypi: https://x/bngsim-{pin}-cp312.whl\n")
            (state / "pixi-version.txt").write_text("pixi 0.84.2")
            (state / f"doctor-{CORR_CFG['partition']}.txt").write_text(
                "READY\n" if ready else "NOT READY\n")
            (state / "tests.txt").write_text("10 passed in 1.0s\n")
            (state / "tests.rc").write_text(f"{tests_rc}\n")
            (cwd / "published" / "index.json").write_text(json.dumps(
                {"suites": [], "bngsim_release": {"version": pin}}))
            return rr.Done(0, "")
        assert cmd[-1] == "doctor", cmd  # doctor on a timing node
        return rr.Done(0, "READY\n")
    shell.on(lambda a: a[0] == "srun", node)


def bump(repo: Path, tmp_path: Path, releases=("0.18.0", "0.19.0")) -> int:
    args = argparse.Namespace(version="0.19.0", repo=str(repo), configs=str(
        make_configs(tmp_path)), no_fetch=True, remote="origin", base="main",
        home=str(tmp_path / "home"), no_vendor=True, no_timing_doctor=False)
    return rr.cmd_bump(args, releases=list(releases))


def test_bump_pins_locks_doctors_and_commits_on_a_new_branch(tmp_path, shell, capsys):
    repo = make_repo(tmp_path)
    fake_bump_node(shell)
    assert bump(repo, tmp_path) == 0
    wt = tmp_path / "home" / "bump-bngsim-0.19.0"
    log = subprocess.run(["git", "-C", str(wt), "log", "--format=%s", "main..HEAD"],
                         capture_output=True, text=True, check=True).stdout.splitlines()
    assert log == ["Record bngsim 0.19.0 as the newest release in the published index",
                   "Move to bngsim 0.19.0"]
    branch = subprocess.run(["git", "-C", str(wt), "branch", "--show-current"],
                            capture_output=True, text=True, check=True).stdout.strip()
    assert branch == "bump-bngsim-0.19.0"
    toml = (wt / "pixi.toml").read_text()
    assert 'bngsim = "==0.19.0"' in toml and 'amici = "==1.3.0"' in toml
    body = subprocess.run(["git", "-C", str(wt), "log", "-1", "--format=%b", "HEAD~1"],
                          capture_output=True, text=True, check=True).stdout
    assert "from 0.18.0 to 0.19.0" in body and "Only bngsim's entries change." in body
    assert f"READY on a {CORR_CFG['partition']} node, READY on a " \
           f"{TIMING_CFG['partition']} node" in body
    assert "Unit tests: 10 passed in 1.0s (exit 0)" in body
    assert subprocess.run(["git", "-C", str(wt), "status", "--porcelain"], capture_output=True,
                          text=True, check=True).stdout == ""  # logs are git-ignored
    out = capsys.readouterr().out
    assert f"git -C {wt} push -u origin bump-bngsim-0.19.0" in out
    assert "gh pr create --repo lanl/bngsim-benchmarks --base main --head bump-bngsim-0.19.0" in out
    nodes = [c for c in shell.calls if c[0] == "srun"]
    assert any(f"--partition={CORR_CFG['partition']}" in c for c in nodes)
    assert any(f"--constraint={TIMING_CFG['constraint']}" in c for c in nodes)


def _bump_with_suites(tmp_path, shell, monkeypatch, *, upstream: bytes, fail: str = ""):
    """A bump that vendors, in a repository holding the suites' v0.17.0 copies and one
    adapted grader whose upstream file at the tag is ``upstream``."""
    repo = make_repo(tmp_path)
    disc, core = repo / rr.DISCONTINUITY[2], repo / rr.PARITY_CORE[2]
    grader = repo / rr.GRADERS
    for path in (disc, grader):
        path.parent.mkdir(parents=True)
    core.write_text(json.dumps({"ref": "v0.18.0", "commit": "c" * 40}))
    disc.write_text(json.dumps({"ref": "v0.17.0", "commit": "a" * 40,
                                "files": {"_judge.py": "1", "_case.py": "2", "_old.py": "3"}}))
    grader.write_text(json.dumps({"source": "lanl/bngsim", "ref": "v0.17.0", "files": {
        "fair.py": {"upstream": "benchmarks/run.py",
                    "upstream_sha256": hashlib.sha256(b"as copied").hexdigest()}}}))
    spec = repo / rr.SPECS_DIR / "discontinuity_x.yaml"
    spec.parent.mkdir(parents=True)
    spec.write_text("points: 1\n")
    (repo / "docs").mkdir()
    (repo / "docs" / "standards.md").write_text("vendored at v0.17.0\n")
    for argv in (["add", "-A"], ["commit", "-q", "-m", "suites"]):
        subprocess.run(["git", "-C", str(repo), *argv], check=True)
    fake_bump_node(shell)

    def tool(argv, kw):
        assert argv[2:] == ["--ref", "v0.19.0"]
        if argv[1] == fail:
            return rr.Done(1, "", "no such tag")
        if argv[1] == rr.PARITY_CORE[1]:
            (kw["cwd"] / rr.PARITY_CORE[2]).write_text(json.dumps(
                {"ref": "v0.19.0", "commit": "d" * 40}))
        else:
            (kw["cwd"] / rr.DISCONTINUITY[2]).write_text(json.dumps(
                {"ref": "v0.19.0", "commit": "b" * 40,
                 "files": {"_judge.py": "1", "_case.py": "9", "_new.py": "4"}}))
        return rr.Done(0, "")
    shell.on(lambda a: a[0] == sys.executable, tool)
    asked = []

    def fetch(url):
        asked.append(url)
        return {"content": base64.b64encode(upstream).decode()}
    monkeypatch.setattr(rr, "fetch_json", fetch)
    args = argparse.Namespace(version="0.19.0", repo=str(repo), configs=str(
        make_configs(tmp_path)), no_fetch=True, remote="origin", base="main",
        home=str(tmp_path / "home"), no_vendor=False, no_timing_doctor=True)
    rc = rr.cmd_bump(args, releases=["0.18.0", "0.19.0"])
    return rc, tmp_path / "home" / "bump-bngsim-0.19.0", asked


def test_bump_brings_the_discontinuity_suite_and_its_specs_to_the_release(
        tmp_path, shell, monkeypatch):
    # bump re-vendored the comparison core alone, so 0.21.0 was judged on 0.20.0's cases.
    rc, wt, asked = _bump_with_suites(tmp_path, shell, monkeypatch, upstream=b"changed")
    assert rc == 0
    script = (wt / rr.STATE / "bump-node.sh").read_text()
    # The specs are rebuilt in the new environment, before the index and the tests.
    order = [script.index(s) for s in ("pixi install", rr.BUILD_SPECS, "publish --index",
                                       "--frozen test")]
    assert order == sorted(order)
    show = subprocess.run(["git", "-C", str(wt), "show", "--name-only", "--format=%b", "HEAD~1"],
                          capture_output=True, text=True, check=True).stdout
    assert rr.DISCONTINUITY[2] in show and rr.PARITY_CORE[2] in show
    # Of the old and new files, one changed, one left and one came.
    assert "discontinuity suite at v0.19.0 (was v0.17.0): 3 of its 3 files differ." in show
    # The core's own list does not count the suite's files.
    assert "No copied file differs." in show
    # The graders are adapted copies: compared at the tag, and named for a person.
    assert asked == ["https://api.github.com/repos/lanl/bngsim/contents/benchmarks/run.py"
                     "?ref=v0.19.0"]
    assert "changed since: benchmarks/run.py. Not carried over here." in show
    pr = (wt / rr.STATE / "PR.md").read_text()
    assert "Still naming v0.17.0" in pr and "- docs/standards.md:1" in pr


def test_bump_says_nothing_of_graders_that_did_not_change(tmp_path, shell, monkeypatch):
    rc, wt, asked = _bump_with_suites(tmp_path, shell, monkeypatch, upstream=b"as copied")
    assert rc == 0 and asked
    assert "graders" not in (wt / rr.STATE / "PR.md").read_text()


def test_bump_stops_when_a_suite_is_not_at_the_tag(tmp_path, shell, monkeypatch):
    with pytest.raises(rr.DriverError, match="could not vendor the discontinuity suite"):
        _bump_with_suites(tmp_path, shell, monkeypatch, upstream=b"", fail=rr.DISCONTINUITY[1])


def test_bump_without_vendoring_builds_no_specs():
    assert rr.BUILD_SPECS not in rr._bump_script("p")
    assert rr.BUILD_SPECS in rr._bump_script("p", specs=True)


def test_bump_says_when_the_environment_is_not_ready(tmp_path, shell, capsys):
    repo = make_repo(tmp_path)
    fake_bump_node(shell, ready=False, tests_rc=1)
    assert bump(repo, tmp_path) == 1
    assert "WARNING: not clean" in capsys.readouterr().out


@pytest.mark.parametrize("releases, message", [
    (("0.18.0",), "not a final release on PyPI yet"),
])
def test_bump_refuses_a_release_pypi_does_not_have(tmp_path, shell, releases, message):
    repo = make_repo(tmp_path)
    with pytest.raises(rr.DriverError, match=message):
        bump(repo, tmp_path, releases)
    assert not (tmp_path / "home").exists()


def test_bump_refuses_a_skipped_or_older_release(tmp_path, shell):
    repo = make_repo(tmp_path, skipped={"0.19.0": "broken wheel"})
    with pytest.raises(rr.DriverError, match="skipped on purpose: broken wheel"):
        bump(repo, tmp_path)
    repo2 = make_repo(tmp_path / "b", pin="0.20.0")
    with pytest.raises(rr.DriverError, match="not newer than the pin"):
        bump(repo2, tmp_path / "b")


# --- publish ------------------------------------------------------------------------


def test_publish_commits_the_complete_suites_and_lists_the_rest(tmp_path, shell, capsys):
    repo = make_repo(tmp_path, pin="0.19.0")
    FakeBench(shell, tasks={"correctness": [[C.format(1)]]})
    assert rr.main(launch_args(repo, make_configs(tmp_path), tmp_path / "home")) == 0

    def publish(argv, kw):
        out = Path(argv[argv.index("--out") + 1])
        suite = argv[2]
        if suite == "--index":
            (out / "README.md").write_text("index\n")
            return rr.Done(0, "wrote README.md\n")
        if suite == "ssa-net":
            return rr.Done(1, "", "suite 'ssa-net' is not complete and current:\n  x: no result")
        snap = out / suite / "bngsim-0.19.0-abc"
        snap.mkdir(parents=True)
        (snap / "manifest.json").write_text("{}\n")
        return rr.Done(0, f"published {suite} -> {snap}\n")
    shell.handlers.insert(0, (lambda a: a[:2] == ["fakebench", "publish"], publish))
    fake_extra_states(shell)
    # What the run cost: its correctness task (one job, of ode-net) and its chain job.
    run = tmp_path / "home" / "run-bngsim-0.19.0"
    m = json.loads((run / "RUN.json").read_text())
    (run / m["submissions"][0]["dir"] / "logs" / "7001_0.out").write_text(
        f"[1/1] PASS             {C.format(1)} (100.0s)\n")
    (run / "problems").mkdir()
    (run / "problems" / "m1.yaml").write_text("id: m1\nsuites:\n  ode-net: 1\n")
    fake_sacct(shell, COSTS)
    assert rr.main(["publish", "0.19.0", "--home", str(tmp_path / "home"), "--here"]) == 0
    pub = tmp_path / "home" / "publish-bngsim-0.19.0"
    snap = json.loads((pub / "published" / "ode-net" / "bngsim-0.19.0-abc" / "manifest.json")
                      .read_text())
    cost = snap["release_run_cost"]
    assert cost["this_suite"] == {"node_hours": 1.0, "cpu_hours_allocated": 72.0,
                                  "cpu_hours_used": 10.0}
    assert cost["all_suites"]["total"] == {"node_hours": 1.02, "cpu_hours_allocated": 73.2,
                                           "cpu_hours_used": 10.01, "allocations": 2}
    assert cost["allocations_not_ended"] == 0 and "sacct" in cost["how"]
    assert json.loads((run / "RUN.json").read_text())["cost"]["total"] == \
        cost["all_suites"]["total"]  # recorded in the manifest too: every job has ended
    show = subprocess.run(["git", "-C", str(pub), "show", "--stat", "--format=%s%n%b", "HEAD"],
                          capture_output=True, text=True, check=True).stdout
    assert show.startswith("Publish the bngsim 0.19.0 results of 1 suite\n")
    assert "- ode-net" in show and "- ssa-net: suite 'ssa-net' is not complete" in show
    assert "published/ode-net/bngsim-0.19.0-abc/manifest.json" in show
    assert "ssa-net/" not in show.split(rr.LEFT_OUT_HEAD)[0] and rr.LEFT_OUT_HEAD in show
    publishes = shell.called(["fakebench", "publish"])
    assert [c[2] for c in publishes] == ["ode-net", "ssa-net", "--index"]
    out = capsys.readouterr().out
    assert f"git -C {pub} push -u origin publish-bngsim-0.19.0" in out


# sacct's accounting (no -X: each allocation, then its steps) of a one-node correctness
# task of 1 h on 72 CPUs whose batch step used 10 CPU-hours, and a chain job of 60 s.
COSTS = ("7001_0|bngsim-corr|COMPLETED|1|72|3600|259200|00:00:00\n"
         "7001_0.batch|batch|COMPLETED|1|72|3600|259200|10:00:00\n"
         "7001_0.extern|extern|COMPLETED|1|72|3600|259200|00:00:00\n"
         "7002|bngsim-0.19.0-chain|COMPLETED|1|72|60|4320|00:00:00\n"
         "7002.batch|batch|COMPLETED|1|72|60|4320|00:30.000\n")


def test_mail_goes_where_launch_says(tmp_path, shell):
    repo = make_repo(tmp_path, pin="0.19.0")
    FakeBench(shell, tasks={"correctness": [[C.format(1)]]})
    argv = [a for a in launch_args(repo, make_configs(tmp_path), tmp_path / "home")
            if a != "--no-mail"]
    assert rr.main([*argv, "--mail-user", "someone@example.org"]) == 0
    run = tmp_path / "home" / "run-bngsim-0.19.0"
    script = (run / rr.STATE / "chain-r1.sbatch").read_text().splitlines()
    assert "#SBATCH --mail-type=FAIL" in script
    assert "#SBATCH --mail-user=someone@example.org" in script


# --- the timing pool ---------------------------------------------------------------


def parsed(text: str = SINFO) -> list[dict]:
    shell = FakeShell()
    fake_sinfo(shell, text)
    real, rr.SHELL = rr.SHELL, shell
    try:
        return rr.sinfo_nodes(["timing-nodes", "other-nodes"])
    finally:
        rr.SHELL = real


def test_the_pool_is_the_cpu_model_with_the_most_idle_nodes():
    nodes = parsed()
    assert nodes[0] == {"partition": "timing-nodes", "node": "t1", "state": "idle",
                        "cpu_model": "X", "cpus": 88, "cores": 44}
    rows = rr.pool_candidates(nodes, ["timing-nodes", "other-nodes"])
    assert [(r["cpu_model"], r["partition"], r["idle"], r["up"], r["cpus_per_task"])
            for r in rows] == [("Y", "other-nodes", 2, 2, 24), ("X", "timing-nodes", 1, 2, 44),
                               ("Z", "other-nodes", 0, 1, 32)]
    assert rr.choose_pool(rows)["cpu_model"] == "Y"
    assert rr.choose_pool(rows, "X")["partition"] == "timing-nodes"
    with pytest.raises(rr.DriverError, match="no node with the feature cpu_model:W"):
        rr.choose_pool(rows, "W")  # its partition is not a pool partition
    with pytest.raises(rr.DriverError, match="--timing-pool configured"):
        rr.choose_pool([])


def test_node_types_come_from_the_configs_a_probe_or_this_node(tmp_path, monkeypatch):
    assert rr.known_node_types(tmp_path, [TIMING_CFG, {"constraint": "cpu_model:V"}]) == {
        "X": "X | x86_64 | Linux"}
    assert rr.node_type_from("model name\t: Example(R) CPU Q-1234 v5 @ 2.10GHz\n"
                             "x86_64\nLinux\n") == (
        "Example(R) CPU Q-1234 v5 @ 2.10GHz | x86_64 | Linux")
    assert rr.node_type_from("x86_64\nLinux\n") is None
    monkeypatch.setattr(rr.socket, "gethostname", lambda: "o1.cluster")
    from bench import env
    assert rr.local_node_type({"node_names": ["o1"]}) == env.node_type()
    assert rr.local_node_type({"node_names": ["o2"]}) is None


def test_this_node_s_type_is_read_from_sysctl_on_macos(monkeypatch, shell):
    # macOS has no /proc/cpuinfo: the CPU model is read from sysctl, as bench.env reads
    # it there. The OS is faked, so a run on Linux checks that path too.
    from types import SimpleNamespace

    monkeypatch.setattr(rr.socket, "gethostname", lambda: "o1")
    monkeypatch.setattr(rr.os, "uname",
                        lambda: SimpleNamespace(sysname="Darwin", machine="arm64"))
    shell.on(lambda a: a == ["sysctl", "-n", "machdep.cpu.brand_string"],
             lambda a, kw: rr.Done(0, "Apple M4 Max\n"))
    assert rr.local_node_type({"node_names": ["o1"]}) == "Apple M4 Max | arm64 | Darwin"
    # A sysctl that fails gives no type, so the node type is probed instead.
    shell.handlers.clear()
    shell.on(lambda a: a[0] == "sysctl", lambda a, kw: rr.Done(1, "", "unknown oid"))
    assert rr.local_node_type({"node_names": ["o1"]}) is None


def test_a_probed_node_type_is_kept_for_later_runs(tmp_path, shell):
    fake_probe(shell)
    nt = rr.probe_node_type("Y", "other-nodes", TIMING_CFG, tmp_path)
    assert nt == "Fake CPU Y @ 1.00GHz | x86_64 | Linux"
    probe = shell.called(["srun"])[0]
    assert "--constraint=cpu_model:Y" in probe and "--partition=other-nodes" in probe
    assert "--account=acct" in probe and "--qos=normal" in probe
    assert rr.known_node_types(tmp_path, [])["Y"] == nt
    shell.handlers.insert(0, (lambda a: a[0] == "srun", lambda a, kw: rr.Done(1, "", "no")))
    with pytest.raises(rr.DriverError, match="could not read the node type of cpu_model:Z"):
        rr.probe_node_type("Z", "other-nodes", TIMING_CFG, tmp_path)


def test_launch_times_the_run_on_the_pool_with_the_most_idle_nodes(tmp_path, shell):
    repo = make_repo(tmp_path, pin="0.19.0")
    configs = make_configs(tmp_path)
    bench = FakeBench(shell, tasks={"correctness": [[C.format(1)]], "timing": [[T.format(1)]]})
    shell.handlers.insert(0, (lambda a: a[0] == "sinfo", lambda a, kw: rr.Done(0, SINFO)))
    fake_probe(shell)
    home = tmp_path / "home"
    assert rr.main(launch_args(repo, configs, home)) == 0
    run = home / "run-bngsim-0.19.0"
    nt = "Fake CPU Y @ 1.00GHz | x86_64 | Linux"
    for name in (rr.TIMING_CONFIG, rr.TIMING_LONG_CONFIG):
        text = (run / name).read_text()
        assert text.startswith("# Written by tools/release_run.py launch")
        cfg = slurm.validate_config(yaml.safe_load(text))  # bench submit reads it as it is
        assert (cfg.partition, cfg.constraint, cfg.node_type, cfg.cpus_per_task) == (
            "other-nodes", "cpu_model:Y", nt, 24)
        assert cfg.account == "acct" and cfg.setup == ("export TMPDIR=/tmp/u",)
    assert yaml.safe_load((run / rr.TIMING_LONG_CONFIG).read_text())["time_limit"] == "2-00:00:00"
    assert yaml.safe_load((configs / rr.TIMING_CONFIG).read_text()) == TIMING_CFG  # untouched
    m = json.loads((run / "RUN.json").read_text())
    pool = m["timing_pool"]
    assert (pool["constraint"], pool["partition"], pool["node_type"], pool["idle"]) == (
        "cpu_model:Y", "other-nodes", nt, 2)
    assert [c["cpu_model"] for c in pool["candidates"]] == ["Y", "X", "Z"]
    assert any("timing pool: cpu_model:Y on other-nodes" in e["what"] for e in m["events"])
    # The chain times on that pool (bench submit reads the run's copy of the configs);
    # a resumed run keeps it, and refuses another.
    assert rr.main(["chain", "--run", str(run)]) == 0
    timing = [s for s in bench.submits if s["kind"] == "timing"]
    assert timing and all(s["config"] == rr.TIMING_CONFIG for s in timing)
    fake_sacct(shell)
    assert rr.main(launch_args(repo, configs, home, "--resume", "--timing-pool",
                               "cpu_model:X")) == rr.ERROR
    probes = len(shell.called(["srun"]))
    assert rr.main(launch_args(repo, configs, home, "--resume")) == 0
    assert json.loads((run / "RUN.json").read_text())["timing_pool"] == pool
    assert len(shell.called(["srun"])) == probes and len(shell.called(["sinfo"])) == 1


def test_timing_pool_on_the_command_line(tmp_path, shell):
    repo = make_repo(tmp_path, pin="0.19.0")
    configs = make_configs(tmp_path)
    FakeBench(shell, tasks={"correctness": [[C.format(1)]]})
    shell.handlers.insert(0, (lambda a: a[0] == "sinfo", lambda a, kw: rr.Done(0, SINFO)))
    assert rr.main(launch_args(repo, configs, tmp_path / "h1", "--timing-pool",
                               "cpu_model:X")) == 0
    m = json.loads((tmp_path / "h1" / "run-bngsim-0.19.0" / "RUN.json").read_text())
    assert m["timing_pool"]["partition"] == "timing-nodes" and shell.called(["srun"]) == []
    assert rr.main(launch_args(repo, configs, tmp_path / "h2", "--timing-pool",
                               "configured")) == 0
    run = tmp_path / "h2" / "run-bngsim-0.19.0"
    # As it is, less the driver's own key, which an older harness would refuse.
    assert yaml.safe_load((run / rr.TIMING_CONFIG).read_text()) == {
        k: v for k, v in TIMING_CFG.items() if k != "pool_partitions"}
    assert json.loads((run / "RUN.json").read_text())["timing_pool"]["constraint"] == \
        "cpu_model:X"
    assert rr.main(launch_args(repo, configs, tmp_path / "h3", "--timing-pool", "X")) == rr.ERROR


# --- planning from measured wall times ----------------------------------------------


def write_record(res: Path, jid: str, wall: float, started: str, **extra) -> None:
    path = res / f"{jid}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"job_id": jid, "wall_seconds": wall, "started": started,
                                **extra}))


def test_the_newest_measured_wall_time_of_any_version_plans_a_job(tmp_path):
    old, new = tmp_path / "run-0.18.0" / "results", tmp_path / "run-0.19.0" / "results"
    write_record(old, C.format(1), 100.0, "2026-11-01T00:00:00+00:00")
    write_record(new, C.format(1), 200.0, "2026-12-01T00:00:00+00:00")
    write_record(old, C.format(2), 50.0, "2026-11-01T00:00:00+00:00")
    write_record(new, T.format(2), 10.0, "2026-12-01T00:00:00+00:00")
    write_record(new, C.format(3), 7.0, "2026-12-01T00:00:00+00:00", synthetic="assumed")
    write_record(new, C.format(4), None, "2026-12-01T00:00:00+00:00")
    (new / "ode" / "broken").mkdir(parents=True)
    (new / "ode" / "broken" / "correctness.json").write_text("{")
    got = rr.measured_seconds([old, new, tmp_path / "missing"])
    assert {j: m["seconds"] for j, m in got.items()} == {C.format(1): 200.0, C.format(2): 50.0,
                                                         T.format(2): 10.0}
    est = rr.planning_estimates(got)
    assert est[C.format(1)]["seconds"] == 250.0 and est[C.format(1)]["measured_seconds"] == 200.0
    assert est[C.format(1)]["record"].startswith(str(new))


def test_the_newest_measured_peak_memory_plans_a_jobs_neighbors(tmp_path):
    old, new = tmp_path / "run-0.18.0" / "results", tmp_path / "run-0.19.0" / "results"
    write_record(old, C.format(1), 100.0, "2026-11-01T00:00:00+00:00",
                 peak_rss_bytes=4e9, memory={"scratch_bytes": 1e9})
    write_record(new, C.format(1), 200.0, "2026-12-01T00:00:00+00:00")  # before peaks
    write_record(new, C.format(2), 50.0, "2026-12-01T00:00:00+00:00", peak_rss_bytes=2e9)
    got = rr.measured_seconds([old, new])
    assert got[C.format(1)]["seconds"] == 200.0 and got[C.format(1)]["peak_bytes"] == 5e9
    est = rr.planning_estimates(got)
    assert est[C.format(1)]["peak_bytes"] == round(1.25 * 5e9)
    assert est[C.format(2)]["measured_peak_bytes"] == 2e9
    assert est[C.format(2)]["peak_bytes"] == 2.5e9
    write_record(new, C.format(3), 9.0, "2026-12-01T00:00:00+00:00")
    assert "peak_bytes" not in rr.planning_estimates(rr.measured_seconds([new]))[C.format(3)]
    # The largest process and the scratch: the worker's own and its child's are not added.
    write_record(new, C.format(4), 9.0, "2026-12-01T00:00:00+00:00", peak_rss_bytes=3e9,
                 memory={"rss_self_bytes": 3e9, "rss_children_bytes": 2e9,
                         "scratch_bytes": 1e8})
    assert rr.measured_seconds([new])[C.format(4)]["peak_bytes"] == 3.1e9
    # The run report names the jobs a node out of memory broke.
    assert rr.LOG_MARKERS.search("[3/9] HARNESS-FAILED x: harness failure, again when run alone")


def test_a_run_that_was_cut_short_plans_high_and_still_reports_what_it_measured(tmp_path):
    # The bound belongs to the plan; ``measured_peak_bytes`` is the measurement, or the
    # field published beside a plan would not be one (#279).
    from bench import memory

    res = tmp_path / "run-0.21.0" / "results"
    write_record(res, C.format(1), 300.0, "2026-12-01T00:00:00+00:00",
                 peak_rss_bytes=2e9, outcome="TIMEOUT")
    got = rr.measured_seconds([res])
    assert got[C.format(1)]["peak_bytes"] == memory.TRUNCATED_FACTOR * 2e9
    assert got[C.format(1)]["measured_peak_bytes"] == 2e9
    est = rr.planning_estimates(got)
    assert est[C.format(1)]["measured_peak_bytes"] == 2e9
    assert est[C.format(1)]["peak_bytes"] == round(1.25 * memory.TRUNCATED_FACTOR * 2e9)
    # A reference engine that ran out of its budget does not make the job's own run
    # one that was cut short.
    write_record(res, C.format(2), 300.0, "2026-12-01T00:00:00+00:00", peak_rss_bytes=2e9,
                 outcome="REFERENCE_FAILED",
                 copasi_error="TIMEOUT: no result within the 1200 s per-engine budget")
    assert rr.measured_seconds([res])[C.format(2)]["peak_bytes"] == 2e9
    assert rr.LOG_MARKERS.search("[3/9] HARNESS-FAILURE x (2.0s): MemoryError; it runs again")


def test_launch_plans_with_earlier_runs_wall_times(tmp_path, shell):
    repo = make_repo(tmp_path, pin="0.19.0")
    home = tmp_path / "home"
    write_record(home / "run-bngsim-0.18.0" / "results", C.format(1), 8 * 3600.0,
                 "2026-11-01T00:00:00+00:00")
    write_record(repo / "results", T.format(1), 60.0, "2026-11-02T00:00:00+00:00")
    bench = FakeBench(shell, tasks={"correctness": [[C.format(1)]], "timing": [[T.format(1)]]})
    assert rr.main(launch_args(repo, make_configs(tmp_path), home)) == 0
    run = home / "run-bngsim-0.19.0"
    m = json.loads((run / "RUN.json").read_text())
    assert m["history"] == [str((home / "run-bngsim-0.18.0" / "results").resolve()),
                            str((run / "results").resolve()), str((repo / "results").resolve())]
    plan, normal = bench.submits
    assert plan["estimates"] == normal["estimates"]
    assert plan["estimates"][C.format(1)]["seconds"] == 36000.0  # 1.25 x 8 h
    assert T.format(1) not in plan["estimates"]  # each kind gets its own
    assert (run / rr.STATE / "estimates-correctness-r1.json").exists()
    assert rr.main(["chain", "--run", str(run)]) == 0
    timing = [s for s in bench.submits if s["kind"] == "timing"]
    assert list(timing[0]["estimates"]) == [T.format(1)]
    assert timing[0]["estimates"][T.format(1)]["seconds"] == 75.0  # 1.25 x 60 s


def test_a_run_frozen_before_estimates_plans_without_them(tmp_path, shell):
    repo = make_repo(tmp_path, pin="0.19.0")
    (repo / "src" / "bench" / "cli.py").write_text("# no estimates here\n")
    subprocess.run(["git", "-C", str(repo), "commit", "-qam", "old harness"], check=True)
    write_record(tmp_path / "home" / "run-bngsim-0.18.0" / "results", C.format(1), 99.0,
                 "2026-11-01T00:00:00+00:00")
    bench = FakeBench(shell, tasks={"correctness": [[C.format(1)]]})
    assert rr.main(launch_args(repo, make_configs(tmp_path), tmp_path / "home")) == 0
    assert all(s["estimates"] is None for s in bench.submits)


def test_resume_sends_what_an_earlier_round_left_without_a_result_to_the_long_config(
        tmp_path, shell):
    """The case: a correctness job estimated well inside the allocation ran past it and
    was cut at the deadline; the resumed round runs it on the long config, by itself."""
    repo = make_repo(tmp_path, pin="0.19.0")
    configs = make_configs(tmp_path)
    cut = "steady_state/m5/bngsim-vs-run_network/newton/correctness"
    bench = FakeBench(shell, tasks={"correctness": [[C.format(1), cut, C.format(2)]]})
    home = tmp_path / "home"
    assert rr.main(launch_args(repo, configs, home)) == 0
    run = home / "run-bngsim-0.19.0"
    m = json.loads((run / "RUN.json").read_text())
    first = run / m["submissions"][0]["dir"]
    (first / "logs" / "7001_0.out").write_text(
        "[1/3] PASS             " + C.format(1) + " (63.3s)\n"
        f"[2/3] CUT (deadline) {cut} -- last: [steady_state 01:54:30] roadrunner: start\n"
        "stopped 1 jobs at the deadline; they run again next time\n")
    # What is left to run in round 2: the cut job, and C2 (its task ended without it).
    bench.tasks = {"correctness": [[cut, C.format(2)]]}
    fake_sacct(shell, "7001_0|bngsim-corr|COMPLETED|0:0|10:00:00\n")
    assert rr.main(launch_args(repo, configs, home, "--resume")) == 0
    m = json.loads((run / "RUN.json").read_text())
    r2 = [s for s in bench.submits if not s["dry"]][-1]
    assert r2["config"] == rr.CORRECTNESS_LONG_CONFIG
    assert sorted(r2["patterns"]) == sorted([cut, C.format(2)])
    assert [s["role"] for s in m["submissions"] if s.get("round") == 2] == [
        "correctness-long", "chain"]
    why = {e["job"]: e["why"] for e in m["sent_long"]}
    assert why[cut].startswith("cut at the deadline in round 1 (correctness, job 7001)")
    assert why[C.format(2)].startswith("ran in round 1")


# --- the reference engines ------------------------------------------------------------


def fake_fetch(*, amici_has=(3566,), fail=(), latest=None):
    latest = {"libroadrunner": "2.12.0", "python-copasi": "4.49.313", "copasi-basico": "0.93",
              "antimony": "3.3.0", "petab": "0.11.0", "python-libsbml": "5.22.0",
              "amici": "1.3.0", **(latest or {})}
    calls = []

    def fetch(url):
        calls.append(url)
        if any(f in url for f in fail):
            raise OSError("network is unreachable")
        if url.startswith("https://pypi.org/pypi/"):
            pkg = url.split("/")[4]
            return {"releases": {latest[pkg]: [{}], "0.0.1": [{}], "99.0.0rc1": [{}]}}
        if url.endswith("/repos/RuleWorld/bionetgen/releases/latest"):
            return {"tag_name": f"BioNetGen-{latest.get('bionetgen', '2.9.7')}"}
        m = re.search(r"/repos/AMICI-dev/AMICI/pulls/(\d+)$", url)
        if m:
            return {"merged_at": "2026-11-23T00:00:00Z", "merge_commit_sha": f"sha{m.group(1)}"}
        m = re.search(r"/compare/sha(\d+)\.\.\.v1\.3\.0$", url)  # any pull request
        if m:
            return {"status": "ahead" if int(m.group(1)) in amici_has else "diverged"}
        raise AssertionError(url)
    fetch.calls = calls
    return fetch


def test_engine_pins_read_the_checkouts_own_files():
    pins = rr.engine_pins((REPO / "pixi.toml").read_text(), (REPO / "pixi.lock").read_text(),
                          (REPO / "src/bench/fetch.py").read_text(),
                          julia_project=(REPO / "src/bench/julia/Project.toml").read_text())
    from bench import fetch as bench_fetch
    from bench import juliaenv
    assert pins["catalyst"]["version"] == juliaenv.pinned()["version"]
    assert pins["bionetgen"]["version"] == bench_fetch.BIONETGEN_VERSION
    assert pins["amici"] == {"engine": "AMICI", "version": "1.3.0", "how": "pinned in pixi.toml"}
    assert pins["python-libsbml"]["how"] == "pinned in pixi.toml"
    assert rr.release_key(pins["python-libsbml"]["version"])
    manifest = tomllib_loads((REPO / "pixi.toml").read_text())
    toml = {**manifest["pypi-dependencies"],
            **(manifest.get("target", {}).get("linux-64", {})
               .get("pypi-dependencies", {}))}
    assert pins["libroadrunner"]["version"] == "2.12.0"  # the Linux target's pin
    for pkg in ("libroadrunner", "python-copasi", "copasi-basico", "antimony", "petab",
                "python-libsbml"):
        assert toml[pkg] == f"=={pins[pkg]['version']}", pkg


def tomllib_loads(text):
    import tomllib
    return tomllib.loads(text)


PINS = {"libroadrunner": {"engine": "libRoadRunner", "version": "2.12.0", "how": "pinned"},
        "python-copasi": {"engine": "COPASI", "version": "4.49.313", "how": "pinned"},
        # As AMICI was pinned before 1.3.0: a fork's patched build (engine_pins gives
        # such a pin the fixes it backports).
        "amici": {"engine": "AMICI", "version": "1.2.0", "how": "fork tag v1.2.0-bench.2",
                  "fixes": [3566, 3615]},
        "bionetgen": {"engine": "BioNetGen (with NFsim)", "version": "2.9.7", "how": "fetch.py"}}


def test_engine_report_says_who_is_behind_and_keeps_amici_on_its_patches():
    rows = {r["package"]: r for r in rr.engine_report(
        PINS, fake_fetch(latest={"libroadrunner": "2.13.0", "bionetgen": "2.9.8"}))}
    assert rows["libroadrunner"]["behind"] and rows["libroadrunner"]["latest"] == "2.13.0"
    assert not rows["python-copasi"]["behind"]
    assert rows["bionetgen"]["behind"] and rows["bionetgen"]["latest"] == "2.9.8"
    # AMICI 1.3.0 carries #3566 but not #3615: the patched 1.2.0 stays.
    assert rows["amici"]["fixes"] == {"#3566": True, "#3615": False}
    assert not rows["amici"]["behind"] and "keep the patched build" in rows["amici"]["note"]
    rows = {r["package"]: r for r in rr.engine_report(PINS, fake_fetch(amici_has=(3566, 3615)))}
    assert rows["amici"]["behind"] and "move to it" in rows["amici"]["note"]
    rows = {r["package"]: r for r in rr.engine_report(
        PINS, fake_fetch(latest={"libroadrunner": "2.13.0"}, fail=("bionetgen",)))}
    assert rows["bionetgen"]["error"].startswith("OSError") and not rows["bionetgen"]["behind"]
    lines = rr.engine_lines(list(rows.values()))
    assert "libRoadRunner 2.13.0 is out; the suite runs 2.12.0 (pinned)" in lines
    assert any(ln.startswith("BioNetGen (with NFsim): could not check (OSError") for ln in lines)
    assert any(ln.startswith("AMICI 1.2.0 (fork tag v1.2.0-bench.2): the pin is a patched")
               for ln in lines)


def test_an_amici_release_pin_is_behind_only_when_a_newer_release_is_out():
    # Pinned to a release (as now, 1.3.0), AMICI is checked as any engine is: no
    # backported fixes to look up, and nothing to say while it is the newest.
    pins = {"amici": {"engine": "AMICI", "version": "1.3.0", "how": "pinned in pixi.toml"}}
    fetch = fake_fetch()
    row = rr.engine_report(pins, fetch)[0]
    assert row["latest"] == "1.3.0" and not row["behind"] and row["note"] == ""
    assert "fixes" not in row and not any("/pulls/" in u for u in fetch.calls)
    assert rr.engine_lines([row]) == []
    row = rr.engine_report(pins, fake_fetch(latest={"amici": "1.4.0"}))[0]
    assert row["behind"]
    assert rr.engine_lines([row]) == ["AMICI 1.4.0 is out; the suite runs 1.3.0 "
                                      "(pinned in pixi.toml)"]


def test_check_exits_12_when_only_engines_are_behind(tmp_path, shell, local_main, capsys):
    repo = make_repo(tmp_path, index={"suites": [
        {"suite": "ode-net", "snapshot": "ode-net/bngsim-0.18.0-abc"}]})
    newer_bng = fake_fetch(latest={"bionetgen": "2.9.8"})
    assert check(repo, ["0.18.0"], fetch=newer_bng) == rr.ENGINES_BEHIND
    out = capsys.readouterr().out
    assert "reference engines behind their newest release: BioNetGen (with NFsim)" in out
    assert "BioNetGen (with NFsim) 2.9.8 is out; the suite runs 2.9.7" in out
    # A waiting bngsim release keeps exit 10, and still lists the engines.
    assert check(repo, ["0.18.0", "0.19.0"], fetch=newer_bng) == rr.RELEASE_WAITING
    assert "BioNetGen (with NFsim) 2.9.8 is out" in capsys.readouterr().out
    # A lookup that fails is reported, and is not a reason to act.
    assert check(repo, ["0.18.0"], fetch=fake_fetch(fail=("api.github",))) == rr.NOTHING_TO_DO
    assert "could not check (OSError" in capsys.readouterr().out


# --- go ------------------------------------------------------------------------------


def with_origin(repo: Path, tmp_path: Path) -> Path:
    """A bare repository as the scratch repository's origin, so pushes and
    origin/main are real."""
    bare = tmp_path / "origin.git"
    subprocess.run(["git", "clone", "-q", "--bare", str(repo), str(bare)], check=True)
    subprocess.run(["git", "-C", str(repo), "remote", "add", "origin", str(bare)], check=True)
    subprocess.run(["git", "-C", str(repo), "fetch", "-q", "origin"], check=True)
    subprocess.run(["git", "-C", str(repo), "branch", "-q", "-u", "origin/main"], check=True)
    return bare


class FakeGitHub:
    """gh pr list/create/view/checks/merge on lanl/bngsim-benchmarks: go's pull request
    (``pr``, one at most), and ``others`` listed beside it under the same head name (a
    fork's, a closed one); ``checks`` is what each look at its checks answers, in turn
    (the last repeats), and ``on_look`` runs before each look. The head is the bare
    origin's branch, as pushed. A merge pushes the head to the bare origin's main, and
    refuses when ``--match-head-commit`` is not the head."""

    def __init__(self, shell: FakeShell, bare: Path, checks: list | None = None):
        self.pr: dict | None = None
        self.others: list[dict] = []
        self.bare = bare
        self.checks = checks or [[{"name": "tests", "state": "SUCCESS", "bucket": "pass",
                                   "link": "u"}]]
        self.looks = 0
        self.on_look = None
        self.merges: list[list[str]] = []
        shell.on(lambda a: a[:2] == ["gh", "pr"], self)

    def head(self) -> str:
        if self.pr and self.pr["state"] == "OPEN":  # the branch's head, as pushed
            self.pr["headRefOid"] = subprocess.run(
                ["git", "-C", str(self.bare), "rev-parse", self.pr["branch"]],
                capture_output=True, text=True, check=True).stdout.strip()
        return self.pr["headRefOid"]

    def __call__(self, argv, kw):
        cmd = argv[2]
        if cmd == "list":
            if self.pr:
                self.head()
            return rr.Done(0, json.dumps(self.others + ([self.pr] if self.pr else [])))
        if cmd == "create":
            branch = argv[argv.index("--head") + 1]
            sha = subprocess.run(["git", "-C", str(self.bare), "rev-parse", branch],
                                 capture_output=True, text=True, check=True).stdout.strip()
            self.pr = {"number": 90, "state": "OPEN", "headRefOid": sha,
                       "isCrossRepository": False,
                       "url": "https://github.com/lanl/bngsim-benchmarks/pull/90",
                       "branch": branch, "title": argv[argv.index("--title") + 1]}
            return rr.Done(0, self.pr["url"] + "\n")
        if cmd == "view":
            assert argv[3] == "90"
            return rr.Done(0, json.dumps({"headRefOid": self.head()}))
        if cmd == "checks":
            if self.on_look:
                self.on_look(self.looks)
            answer = self.checks[min(self.looks, len(self.checks) - 1)]
            self.looks += 1
            if answer is None:
                return rr.Done(1, "", "no checks reported on the 'x' branch")
            return rr.Done(0, json.dumps(answer))
        if cmd == "merge":
            assert argv[3] == "90" and "--merge" in argv
            self.merges.append(argv)
            sha = self.head()
            if "--match-head-commit" in argv and argv[argv.index("--match-head-commit") + 1] != sha:
                return rr.Done(1, "", "GraphQL: Head branch was modified. Review and try the "
                                      "merge again.")
            subprocess.run(["git", "-C", str(self.bare), "update-ref", "refs/heads/main", sha],
                           check=True)
            self.pr["state"] = "MERGED"
            return rr.Done(0, "merged\n")
        raise AssertionError(argv)


def go_args(repo: Path, tmp_path: Path, *extra: str) -> list[str]:
    return ["go", "0.19.0", "--repo", str(repo), "--configs", str(tmp_path / "configs"),
            "--home", str(tmp_path / "home"), "--no-vendor", "--no-engines", "--ci-poll", "0",
            "--no-install", "--bench", "fakebench", "--python", "fakepython",
            *extra]


@pytest.fixture
def go_world(tmp_path, shell, monkeypatch):
    repo = make_repo(tmp_path)
    subprocess.run(["git", "-C", str(repo), "config", "user.email", "me@example.org"], check=True)
    bare = with_origin(repo, tmp_path)
    make_configs(tmp_path)
    fake_bump_node(shell)
    bench = FakeBench(shell, tasks={"correctness": [[C.format(1)]]})
    shell.on(lambda a: a[0] in ("sacct", "squeue"), lambda a, kw: rr.Done(0, ""))
    gh = FakeGitHub(shell, bare)
    monkeypatch.setattr(rr, "pypi_releases", lambda url=rr.PYPI_URL: ["0.18.0", "0.19.0"])
    monkeypatch.setenv("SLURM_JOB_ID", "555")  # launch runs here, as inside an allocation
    return repo, bare, bench, gh


def test_go_stops_at_the_pull_request_without_merge_on_green(tmp_path, go_world, capsys):
    repo, bare, bench, gh = go_world
    assert rr.main(go_args(repo, tmp_path)) == 0
    out = capsys.readouterr().out
    assert gh.pr["title"] == "Move to bngsim 0.19.0" and gh.looks == 0
    assert "go: stopped at the pull request" in out and "go 0.19.0 --merge-on-green" in out
    pushed = subprocess.run(["git", "-C", str(bare), "log", "--format=%s", "bump-bngsim-0.19.0"],
                            capture_output=True, text=True, check=True).stdout
    assert pushed.startswith("Record bngsim 0.19.0 as the newest release")
    assert not (tmp_path / "home" / "run-bngsim-0.19.0").exists()
    # Again, after a person merged it: go launches.
    gh.pr["state"] = "MERGED"
    subprocess.run(["git", "-C", str(bare), "update-ref", "refs/heads/main",
                    gh.pr["headRefOid"]], check=True)
    assert rr.main(go_args(repo, tmp_path)) == 0
    run = tmp_path / "home" / "run-bngsim-0.19.0"
    m = json.loads((run / "RUN.json").read_text())
    assert m["mail_user"] == "me@example.org" and m["commit"] == gh.pr["headRefOid"]
    out = capsys.readouterr().out
    assert "== launch 0.19.0" in out and '"timing_pool"' in out  # status, then RUN.json
    assert len(shell_calls(bench, "correctness")) == 2  # the plan, then the array
    # And again: the run is launched, so go only shows it.
    assert rr.main(go_args(repo, tmp_path)) == 0
    assert "the bngsim 0.19.0 run is launched" in capsys.readouterr().out
    assert len(shell_calls(bench, "correctness")) == 2


def shell_calls(bench: FakeBench, kind: str) -> list:
    return [s for s in bench.submits if s["kind"] == kind]


def test_go_merge_on_green_waits_for_ci_merges_and_launches(tmp_path, go_world, capsys):
    repo, bare, bench, gh = go_world
    ok = {"name": "tests", "state": "SUCCESS", "bucket": "pass", "link": "u"}
    gh.checks = [None, [{**ok, "bucket": "pending"}], [ok], [ok]]
    assert rr.main(go_args(repo, tmp_path, "--merge-on-green")) == 0
    assert gh.pr["state"] == "MERGED" and gh.looks == 4
    assert gh.merges[-1][-2:] == ["--match-head-commit", gh.pr["headRefOid"]]
    out = capsys.readouterr().out
    assert f"CI passed at {gh.pr['headRefOid'][:12]}: tests" in out
    # The checkout is not pulled: its environment is shared with what runs from it, and
    # launch runs origin/main in a worktree of its own.
    head = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True,
                          text=True, check=True).stdout.strip()
    assert head != gh.pr["headRefOid"] and "is not pulled" in out
    m = json.loads((tmp_path / "home" / "run-bngsim-0.19.0" / "RUN.json").read_text())
    assert m["version"] == "0.19.0" and m["submissions"][-1]["role"] == "chain"


def test_go_stops_and_names_the_check_that_failed(tmp_path, go_world, shell, capsys):
    repo, bare, bench, gh = go_world
    gh.checks = [[{"name": "tests", "state": "FAILURE", "bucket": "fail", "link": "L"},
                  {"name": "lint", "state": "SUCCESS", "bucket": "pass", "link": "M"}]]
    assert rr.main(go_args(repo, tmp_path, "--merge-on-green")) == rr.CI_FAILED
    assert "go: stopped: CI failed: tests (FAILURE, L)" in capsys.readouterr().out
    assert gh.pr["state"] == "OPEN" and not (tmp_path / "home" / "run-bngsim-0.19.0").exists()
    # Fixed and green: go picks up at the open pull request (no second bump or PR).
    gh.checks = [[{"name": "tests", "state": "SUCCESS", "bucket": "pass", "link": "L"}]]
    gh.looks = 0
    assert rr.main(go_args(repo, tmp_path, "--merge-on-green")) == 0
    assert gh.pr["state"] == "MERGED"
    assert len([c for c in shell.calls if c[:3] == ["gh", "pr", "create"]]) == 1


def test_go_will_not_open_the_pr_of_a_bump_that_is_not_clean(tmp_path, shell, monkeypatch,
                                                              capsys):
    repo = make_repo(tmp_path)
    with_origin(repo, tmp_path)
    make_configs(tmp_path)
    fake_bump_node(shell, tests_rc=1)
    FakeGitHub(shell, tmp_path / "origin.git")
    monkeypatch.setattr(rr, "pypi_releases", lambda url=rr.PYPI_URL: ["0.18.0", "0.19.0"])
    assert rr.main(go_args(repo, tmp_path)) == 1
    assert "go: stopped: the bump is not clean: the unit tests" in capsys.readouterr().out
    assert [c for c in shell.calls if c[:3] == ["gh", "pr", "create"]] == []


def test_waiting_for_checks_needs_two_green_looks_and_gives_up_in_time(monkeypatch, shell):
    ok = {"name": "a", "bucket": "pass"}
    looks = iter([[ok], [ok, {"name": "b", "bucket": "pending"}], [ok, {**ok, "name": "b"}],
                  [ok, {**ok, "name": "b"}]])
    monkeypatch.setattr(rr, "pr_checks", lambda n: next(looks))
    monkeypatch.setattr(rr, "pr_head_commit", lambda n: "abc")
    assert rr.wait_for_checks(1, poll=0, sleep=lambda s: None)[:3:2] == ("pass", "abc")
    clock = iter(range(0, 10_000, 600))
    monkeypatch.setattr(rr, "pr_checks", lambda n: [{"name": "a", "bucket": "pending"}])
    verdict, checks, _ = rr.wait_for_checks(1, timeout=3600, sleep=lambda s: None,
                                            clock=lambda: next(clock))
    assert verdict == "timeout" and checks[0]["bucket"] == "pending"


def test_a_pool_that_cannot_be_chosen_leaves_no_run_behind(tmp_path, shell):
    repo = make_repo(tmp_path, pin="0.19.0")
    FakeBench(shell, tasks={"correctness": [[C.format(1)]]})
    shell.handlers.insert(0, (lambda a: a[0] == "sinfo", lambda a, kw: rr.Done(1, "", "down")))
    assert rr.main(launch_args(repo, make_configs(tmp_path), tmp_path / "home")) == rr.ERROR
    assert not (tmp_path / "home" / "run-bngsim-0.19.0").exists()


def test_pool_partitions_come_from_the_config_then_the_default(monkeypatch):
    assert rr.pool_partitions(TIMING_CFG) == ["timing-nodes", "other-nodes"]
    assert rr.pool_partitions({"partition": "p"}) == list(rr.DEFAULT_POOL_PARTITIONS)
    monkeypatch.setattr(rr, "DEFAULT_POOL_PARTITIONS", ())
    assert rr.pool_partitions({"partition": "p,q"}) == ["p", "q"]
    with pytest.raises(rr.DriverError, match="no partition to choose a timing pool from"):
        rr.pool_partitions({})


# --- what a first review found ---------------------------------------------------------


def test_bump_keeps_both_doctors_when_one_partition_serves_both(tmp_path, shell):
    """One partition for correctness and timing: the timing doctor (here not run) must
    not replace the correctness doctor's READY, or go would stop at every bump."""
    repo = make_repo(tmp_path)
    fake_bump_node(shell)
    configs = make_configs(tmp_path)
    (configs / rr.TIMING_CONFIG).write_text(yaml.safe_dump(
        {**TIMING_CFG, "partition": CORR_CFG["partition"]}))
    args = argparse.Namespace(version="0.19.0", repo=str(repo), configs=str(configs),
                              no_fetch=True, remote="origin", base="main",
                              home=str(tmp_path / "home"), no_vendor=True, no_timing_doctor=True)
    assert rr.cmd_bump(args, releases=["0.18.0", "0.19.0"]) == 0
    wt = tmp_path / "home" / "bump-bngsim-0.19.0"
    assert rr._bump_clean(wt, CORR_CFG) == []
    state = wt / rr.STATE
    assert (state / f"doctor-{CORR_CFG['partition']}.txt").read_text() == "READY\n"
    assert (state / f"doctor-{CORR_CFG['partition']}-timing.txt").read_text().startswith(
        "not run")
    body = subprocess.run(["git", "-C", str(wt), "log", "-1", "--format=%b", "HEAD~1"],
                          capture_output=True, text=True, check=True).stdout
    assert (f"READY on a {CORR_CFG['partition']} node, not run (--no-timing-doctor) on a "
            f"{CORR_CFG['partition']} (timing) node") in body


def test_a_phase_left_with_only_long_units_goes_to_the_long_config(tmp_path, shell):
    repo = make_repo(tmp_path, pin="0.19.0")
    configs = make_configs(tmp_path)
    bench = FakeBench(shell, tasks={"correctness": [[C.format(1)]]},
                      long={"correctness": [[C.format(9)]]})
    assert rr.main(launch_args(repo, configs, tmp_path / "home")) == 0
    run = tmp_path / "home" / "run-bngsim-0.19.0"
    bench.tasks = {"correctness": []}  # C1 is done; only the long one is left
    fake_sacct(shell, "7001_0|bngsim-corr|COMPLETED|0:0|01:00:00\n")
    assert rr.main(launch_args(repo, configs, tmp_path / "home", "--resume")) == 0
    m = json.loads((run / "RUN.json").read_text())
    r2 = [s for s in m["submissions"] if s.get("round") == 2]
    assert [s["role"] for s in r2] == ["correctness-long", "chain"]
    assert bench.submits[-1]["config"] == rr.CORRECTNESS_LONG_CONFIG
    # Without a long config it is recorded as not fitting, not dropped.
    repo2 = make_repo(tmp_path / "b", pin="0.19.0")
    bench2 = FakeBench(shell, tasks={"correctness": []}, long={"correctness": [[C.format(9)]]})
    shell.handlers.insert(0, (lambda a: a[0] == "fakebench", bench2))
    assert rr.main(launch_args(repo2, make_configs(tmp_path / "b", long=False),
                               tmp_path / "b" / "home")) == 0
    m = json.loads((tmp_path / "b" / "home" / "run-bngsim-0.19.0" / "RUN.json").read_text())
    assert m["cannot_fit"] and m["cannot_fit"][0]["role"] == "correctness"


def test_resume_waits_for_the_runs_arrays_to_end(tmp_path, shell):
    repo = make_repo(tmp_path, pin="0.19.0")
    configs = make_configs(tmp_path)
    bench = FakeBench(shell, tasks={"correctness": [[C.format(1), C.format(2)]]})
    home = tmp_path / "home"
    assert rr.main(launch_args(repo, configs, home)) == 0
    fake_sacct(shell, "7001_0|bngsim-corr|RUNNING|0:0|01:00:00\n"
                      "7002|bngsim-0.19.0-chain|PENDING|0:0|00:00:00\n")
    assert rr.main(launch_args(repo, configs, home, "--resume")) == rr.ERROR
    m = json.loads((home / "run-bngsim-0.19.0" / "RUN.json").read_text())
    assert m["round"] == 1
    # With --allow-running it submits alongside, and a job of the running array is not
    # taken for one that ran and left no result.
    assert rr.main(launch_args(repo, configs, home, "--resume", "--allow-running")) == 0
    assert bench.submits[-1]["config"] == rr.CORRECTNESS_CONFIG
    m = json.loads((home / "run-bngsim-0.19.0" / "RUN.json").read_text())
    assert not m.get("sent_long")


def test_go_finishes_a_launch_that_submitted_nothing_and_refuses_a_dry_run(tmp_path, go_world,
                                                                            shell, capsys):
    repo, bare, bench, gh = go_world
    gh.pr = None
    subprocess.run(["git", "-C", str(repo), "commit", "-q", "--allow-empty", "-m", "x"],
                   check=True)
    (repo / "pixi.toml").write_text(PIXI.replace("0.18.0", "0.19.0"))
    subprocess.run(["git", "-C", str(repo), "commit", "-qam", "pin 0.19.0"], check=True)
    subprocess.run(["git", "-C", str(repo), "push", "-q", "origin", "main"], check=True)
    # A launch that failed after writing RUN.json (here: doctor NOT READY).
    shell.handlers.insert(0, (lambda a: a[:2] == ["fakebench", "doctor"],
                              lambda a, kw: rr.Done(0, "NOT READY\n")))
    assert rr.main(go_args(repo, tmp_path)) == rr.ERROR
    run = tmp_path / "home" / "run-bngsim-0.19.0"
    assert (run / "RUN.json").exists() and not json.loads(
        (run / "RUN.json").read_text())["submissions"]
    shell.handlers.pop(0)
    assert rr.main(go_args(repo, tmp_path)) == 0
    assert "submitted nothing (its RUN.json events say why); trying again" in \
        capsys.readouterr().out
    m = json.loads((run / "RUN.json").read_text())
    assert m["round"] == 2 and any(s.get("job_id") for s in m["submissions"])
    m["dry_run"] = True
    (run / "RUN.json").write_text(json.dumps(m))
    assert rr.main(go_args(repo, tmp_path)) == rr.ERROR
    assert "holds a dry run" in capsys.readouterr().err


def test_go_leaves_a_pull_request_that_is_ahead_of_the_bump(tmp_path, go_world, shell, capsys):
    repo, bare, bench, gh = go_world
    assert rr.main(go_args(repo, tmp_path)) == 0  # bump, push, PR
    # A reviewer commits on the PR's branch.
    other = tmp_path / "reviewer"
    subprocess.run(["git", "clone", "-q", "-b", "bump-bngsim-0.19.0", str(bare), str(other)],
                   check=True)
    subprocess.run(["git", "-C", str(other), "commit", "-q", "--allow-empty", "-m", "review"],
                   check=True)
    subprocess.run(["git", "-C", str(other), "push", "-q", "origin", "HEAD"], check=True)
    gh.pr["headRefOid"] = subprocess.run(["git", "-C", str(other), "rev-parse", "HEAD"],
                                         capture_output=True, text=True, check=True).stdout.strip()
    pushes = len([c for c in shell.calls if c[:1] == ["git"] and "push" in c])
    assert rr.main(go_args(repo, tmp_path, "--merge-on-green")) == 0
    assert "the pull request has commits" in capsys.readouterr().out
    assert len([c for c in shell.calls if c[:1] == ["git"] and "push" in c]) == pushes
    assert gh.pr["state"] == "MERGED"


def test_go_will_not_push_an_interrupted_bump(tmp_path, go_world, capsys):
    repo, bare, bench, gh = go_world
    gh.pr = None
    wt = tmp_path / "home" / "bump-bngsim-0.19.0"
    subprocess.run(["git", "-C", str(repo), "worktree", "add", "-q", "-b", "bump-bngsim-0.19.0",
                    str(wt), "origin/main"], check=True)
    assert rr.main(go_args(repo, tmp_path)) == rr.ERROR
    assert "holds no bump commit (an interrupted bump?)" in capsys.readouterr().err


def test_a_pool_slurm_refuses_gives_way_to_the_next(tmp_path, shell):
    repo = make_repo(tmp_path, pin="0.19.0")
    configs = make_configs(tmp_path)
    FakeBench(shell, tasks={"correctness": [[C.format(1)]]})
    shell.handlers.insert(0, (lambda a: a[0] == "sinfo", lambda a, kw: rr.Done(0, SINFO)))
    shell.handlers.insert(0, (lambda a: a[:2] == ["sbatch", "--test-only"]
                              and "--constraint=cpu_model:Y" in a and "--qos=long" in a,
                              lambda a, kw: rr.Done(1, "", "sbatch: error: Invalid qos")))
    assert rr.main(launch_args(repo, configs, tmp_path / "home")) == 0
    pool = json.loads((tmp_path / "home" / "run-bngsim-0.19.0" / "RUN.json").read_text())[
        "timing_pool"]
    assert pool["cpu_model"] == "X" and "Invalid qos" in pool["refused"][0]


def test_a_dry_run_does_not_probe_a_node(tmp_path, shell):
    repo = make_repo(tmp_path, pin="0.19.0")
    FakeBench(shell, tasks={"correctness": [[C.format(1)]]})
    shell.handlers.insert(0, (lambda a: a[0] == "sinfo", lambda a, kw: rr.Done(0, SINFO)))
    assert rr.main(launch_args(repo, make_configs(tmp_path), tmp_path / "home",
                               "--dry-run")) == 0
    pool = json.loads((tmp_path / "home" / "run-bngsim-0.19.0" / "RUN.json").read_text())[
        "timing_pool"]
    assert pool["node_type"] == "(not read in a dry run: cpu_model:Y)"
    assert shell.called(["srun"]) == [] and not (tmp_path / "home" / rr.NODE_TYPES).exists()


def test_amici_is_judged_on_every_fix_its_build_backports():
    env_py = (REPO / "src" / "bench" / "env.py").read_text()
    from bench import env
    want = sorted({int(r.split("#")[1]) for v in env.AMICI_BACKPORTS.values() for r in v})
    assert list(rr.amici_backports(env_py)) == sorted(set(want) | set(rr.AMICI_FIXES))
    assert rr.amici_backports("x = 1\n") == rr.AMICI_FIXES
    pins = {"amici": {**PINS["amici"], "fixes": [3566, 3615, 3627]}}
    fetch = fake_fetch(amici_has=(3566, 3615))
    row = rr.engine_report(pins, fetch)[0]
    assert row["fixes"] == {"#3566": True, "#3615": True, "#3627": False}
    assert not row["behind"]  # a release without #3627 would lose a fix the pin has


def test_go_pushes_a_bump_that_moved_on_and_reads_ci_for_its_new_head(tmp_path, go_world,
                                                                     shell, capsys):
    repo, bare, bench, gh = go_world
    assert rr.main(go_args(repo, tmp_path)) == 0  # bump, push, PR
    wt = tmp_path / "home" / "bump-bngsim-0.19.0"
    (wt / "NOTES").write_text("a fix the reviewer asked for\n")
    subprocess.run(["git", "-C", str(wt), "add", "NOTES"], check=True)
    subprocess.run(["git", "-C", str(wt), "commit", "-qm", "fix"], check=True)
    new = subprocess.run(["git", "-C", str(wt), "rev-parse", "HEAD"], capture_output=True,
                         text=True, check=True).stdout.strip()
    assert rr.main(go_args(repo, tmp_path, "--merge-on-green")) == 0
    assert "== push bump-bngsim-0.19.0" in capsys.readouterr().out
    assert gh.pr["state"] == "MERGED" and gh.pr["headRefOid"] == new


# --- nodes at once: each QOS's per-user limit, shared by the suites and the sweeps ------

QOS = "normal|node=16|\nlong|cpu=900,node=8|\nscaling|node=72|8\ndebug||\n"
QUEUE = ("100|normal|1|RUNNING|None\n"                # another job of the user's, running
         "101_3|normal|1|PENDING|Priority\n"          # pending for nodes only: it will take one
         "102_4|normal|1|PENDING|JobArrayTaskLimit\n"  # its array's throttle: it holds none
         "103|long|1|PENDING|Dependency\n"            # waits on another job: none
         "104|long|2|RUNNING|None\n"
         "7001_0|normal|1|RUNNING|None\n")            # the track's own


def test_a_tracks_nodes_are_what_is_free_of_the_qos_limit(shell):
    shell.on(lambda a: a[0] == "sacctmgr", lambda a, kw: rr.Done(0, QOS))
    shell.on(lambda a: a[0] == "squeue", lambda a, kw: rr.Done(0, QUEUE))
    assert rr.qos_limits(["normal", "long", "scaling", "debug", "nosuch"]) == {
        "normal": 16, "long": 8, "scaling": 8, "debug": None, "nosuch": None}
    assert rr.nodes_held({"7001"}) == {"normal": 2, "long": 2}
    # The limit, less the other jobs, less one node kept free, less the other track's.
    plan = rr.plan_nodes(["normal", "long", "debug"], exclude={"7001"}, reserved={"normal": 3})
    assert {q: e["nodes"] for q, e in plan.items()} == {"normal": 10, "long": 5, "debug": None}
    assert {k: plan["normal"][k] for k in ("limit", "others", "headroom", "reserved")} == {
        "limit": 16, "others": 2, "headroom": 1, "reserved": 3}
    assert ("normal 10 (limit 16, your other jobs 2, 1 kept free, the other track's 3)"
            in rr.nodes_line(plan))
    # Half of it, the sweeps to follow; the run's total caps what is free.
    assert rr.plan_nodes(["normal"], exclude={"7001"}, half=True)["normal"]["nodes"] == 7
    assert rr.plan_nodes(["normal"], exclude={"7001"}, total={"normal": 4})["normal"][
        "nodes"] == 4
    assert rr.plan_nodes(["normal"], exclude={"7001"}, total={"normal": 4},
                         half=True)["normal"]["nodes"] == 2
    # --nodes names a share exactly; a track always gets one node at least.
    plan = rr.plan_nodes(["normal", "long"], given={"long": 2}, reserved={"normal": 20})
    assert {q: e["nodes"] for q, e in plan.items()} == {"normal": 1, "long": 2}
    assert plan["long"]["fixed"] and "long 2 (--nodes)" in rr.nodes_line(plan)
    assert rr.parse_nodes(["normal=4,long=2", "debug=1"]) == {"normal": 4, "long": 2, "debug": 1}
    for bad in ("normal", "normal=0", "=3", "normal=x"):
        with pytest.raises(rr.DriverError, match="give QOS=N"):
            rr.parse_nodes([bad])


def test_without_sacctmgr_or_squeue_nothing_is_limited(shell):
    shell.on(lambda a: a[0] == "sacctmgr", lambda a, kw: rr.Done(1, "", "no slurmdbd"))
    assert rr.plan_nodes(["normal"])["normal"]["nodes"] is None
    shell.handlers.insert(0, (lambda a: a[0] == "sacctmgr", lambda a, kw: rr.Done(0, QOS)))
    shell.on(lambda a: a[0] == "squeue", lambda a, kw: rr.Done(1, "", "slurm_load_jobs"))
    plan = rr.plan_nodes(["normal"])
    assert plan["normal"]["nodes"] == 15 and "(squeue could not tell)" in rr.nodes_line(plan)


def test_a_long_config_on_the_same_qos_gets_a_quarter_of_the_share():
    configs = {rr.CORRECTNESS_CONFIG: {"qos": "normal"},
               rr.CORRECTNESS_LONG_CONFIG: {"qos": "normal"},
               rr.TIMING_CONFIG: {"qos": "normal", "max_concurrent": 3},
               rr.TIMING_LONG_CONFIG: {"qos": "long"}}
    plan = {"normal": {"nodes": 8}, "long": {"nodes": 4}}
    assert rr.config_limits(configs, plan) == {
        rr.CORRECTNESS_CONFIG: 6, rr.CORRECTNESS_LONG_CONFIG: 2,  # their arrays run at once
        rr.TIMING_CONFIG: 3,  # its own max_concurrent is less
        rr.TIMING_LONG_CONFIG: 4}
    assert rr.config_limits(configs, {"normal": {"nodes": None}})[rr.CORRECTNESS_CONFIG] is None


def test_launch_holds_the_suites_arrays_to_their_share(tmp_path, shell):
    repo = make_repo(tmp_path, pin="0.19.0")
    configs = make_configs(tmp_path)
    timing = yaml.safe_load((configs / rr.TIMING_CONFIG).read_text())
    (configs / rr.TIMING_CONFIG).write_text(yaml.safe_dump({**timing, "max_concurrent": 5}))
    bench = FakeBench(shell, tasks={"correctness": [[C.format(1)]]},
                      long={"correctness": [[C.format(9)]]})
    bench.qos, bench.queue = QOS, "100|normal|3|RUNNING|None\n"
    home = tmp_path / "home"
    assert rr.main(launch_args(repo, configs, home)) == 0
    run = home / "run-bngsim-0.19.0"
    m = json.loads((run / "RUN.json").read_text())
    assert {q: e["nodes"] for q, e in m["nodes"].items()} == {"normal": 12, "long": 7}
    state = run / rr.STATE
    assert limit(state / rr.CORRECTNESS_CONFIG) == 12 and limit(state / rr.TIMING_CONFIG) == 5
    assert limit(state / rr.CORRECTNESS_LONG_CONFIG) == limit(state / rr.TIMING_LONG_CONFIG) == 7
    # The worktree's copies, which the sweeps start from, are the configs as they were.
    assert limit(run / rr.CORRECTNESS_CONFIG) is None
    used = [c[c.index("--config") + 1] for c in shell.called(["fakebench", "submit"])]
    assert used and all(u.startswith(str(state)) for u in used)
    assert any("nodes at once for the suites' arrays: normal 12 (limit 16, your other jobs 3, "
               "1 kept free)" in e["what"] for e in m["events"])
    # A new round plans again; --nodes fixes a share, which later rounds keep.
    fake_sacct(shell, "7001_0|bngsim-corr|COMPLETED|0:0|01:00:00\n")
    bench.queue = ""
    assert rr.main(launch_args(repo, configs, home, "--resume", "--nodes", "normal=2")) == 0
    assert limit(state / rr.CORRECTNESS_CONFIG) == 2
    assert limit(state / rr.CORRECTNESS_LONG_CONFIG) == 7
    assert rr.main(launch_args(repo, configs, home, "--resume")) == 0
    assert limit(state / rr.CORRECTNESS_CONFIG) == 2
    assert rr.main(launch_args(repo, configs, home, "--resume", "--nodes", "normal")) == rr.ERROR


def limit(path: Path):
    return yaml.safe_load(path.read_text()).get("max_concurrent")


def all_pending(shell, done=()):
    """sacct: every job asked about is pending, but those in ``done``, which completed."""
    def answer(argv, kw):
        ids = argv[argv.index("-j") + 1].split(",")
        return rr.Done(0, "".join(f"{i}|x|{'COMPLETED' if i in done else 'PENDING'}|0:0|0:00\n"
                                  for i in ids))
    shell.handlers.insert(0, (lambda a: a[0] == "sacct", answer))


def test_the_chain_plans_the_timing_shares_again(tmp_path, shell):
    repo = make_repo(tmp_path, pin="0.19.0")
    configs = make_configs(tmp_path)
    bench = FakeBench(shell, tasks={"correctness": [[C.format(1)]], "timing": [[T.format(1)]]})
    bench.qos, bench.queue = QOS, "100|normal|9|RUNNING|None\n"
    home = tmp_path / "home"
    assert rr.main(launch_args(repo, configs, home)) == 0
    run = home / "run-bngsim-0.19.0"
    assert limit(run / rr.STATE / rr.CORRECTNESS_CONFIG) == 6  # 16 - 9 - 1
    # By the chain, the other job has ended, and the sweeps hold 5 nodes of normal.
    bench.queue = "9000_0|normal|1|RUNNING|None\n"
    (run / "SWEEPS.json").write_text(json.dumps({
        "version": "0.19.0", "nodes": {"normal": {"nodes": 5}},
        "submissions": [{"role": "sweeps-correctness", "job_id": "9000"}]}))
    all_pending(shell)
    assert rr.main(["chain", "--run", str(run)]) == 0
    timing = [c for c in shell.called(["fakebench", "submit"]) if "timing" in c][-1]
    cfg = Path(timing[timing.index("--config") + 1])
    assert cfg == run / rr.STATE / rr.TIMING_CONFIG and limit(cfg) == 10  # 16 - 0 - 1 - 5
    m = json.loads((run / "RUN.json").read_text())
    assert m["nodes"]["normal"]["nodes"] == 10 and m["nodes"]["normal"]["reserved"] == 5
    assert any(e["what"].startswith("chain (round 1): nodes at once for the suites' timing "
                                    "arrays: normal 10") for e in m["events"])
    # A limit that cannot be read now keeps the share it had.
    shell.handlers.insert(0, (lambda a: a[0] == "sacctmgr", lambda a, kw: rr.Done(1, "", "x")))
    assert rr.main(["chain", "--run", str(run)]) == 0
    assert limit(run / rr.STATE / rr.TIMING_CONFIG) == 10


def merged(repo: Path, bare: Path, gh: "FakeGitHub") -> None:
    """The bump's pull request, merged by a person."""
    gh.pr["state"] = "MERGED"
    subprocess.run(["git", "-C", str(bare), "update-ref", "refs/heads/main",
                    gh.pr["headRefOid"]], check=True)


def test_go_launches_the_sweeps_after_the_suites_on_half_the_nodes(tmp_path, go_world, shell,
                                                                    capsys):
    repo, bare, bench, gh = go_world
    bench.qos, bench.queue = QOS, "100|normal|2|RUNNING|None\n"  # this session, say
    all_pending(shell)  # what go submits waits in the queue
    assert rr.main(go_args(repo, tmp_path)) == 0  # stops at the PR
    merged(repo, bare, gh)
    assert rr.main(go_args(repo, tmp_path)) == 0
    out = capsys.readouterr().out
    assert out.index("== launch 0.19.0") < out.index("== launch the sweeps")
    assert ("nodes at once for the suites' arrays: normal 7 (limit 16, your other jobs 2, "
            "1 kept free, half of that, the sweeps to follow), long 4") in out
    assert ("nodes at once for the sweeps' arrays: normal 6 (limit 16, your other jobs 2, "
            "1 kept free, the other track's 7), long 3") in out
    run = tmp_path / "home" / "run-bngsim-0.19.0"
    m = json.loads((run / "RUN.json").read_text())
    sw = json.loads((run / "SWEEPS.json").read_text())
    assert sw["joined_release_run"] and sw["commit"] == m["commit"]
    assert sw["sweeps"] == ["structure-biomodels", "rr-sbml", "rm-nfsim"]
    assert sw["mail_user"] == "me@example.org" and sw["bench"] == "fakebench"
    assert limit(run / rr.STATE / rr.CORRECTNESS_CONFIG) == 7
    assert limit(run / "sweeps-run" / rr.CORRECTNESS_CONFIG) == 6
    # The suites' correctness array is submitted before any of the sweeps'.
    first = lambda pre: next(i for i, c in enumerate(shell.calls)  # noqa: E731
                             if c[:len(pre)] == pre and "--dry-run" not in c)
    assert first(["fakebench", "submit"]) < first(["fakebench", "sweep", "submit"])
    assert [s["role"] for s in sw["submissions"]] == ["sweeps-correctness", "chain"]
    assert sw["submissions"][0]["job_id"] and sw["submissions"][1]["job_id"]
    # And again: both are launched, so go only shows them.
    n = len(bench.sweep_submits)
    assert rr.main(go_args(repo, tmp_path)) == 0
    out = capsys.readouterr().out
    assert f"the sweeps of bngsim 0.19.0 are launched ({run}); `tools/sweeps_run.py launch " \
           f"0.19.0 --run {run} --resume`" in out and "sweeps-correctness" in out
    assert len(bench.sweep_submits) == n


def test_go_without_the_sweeps_then_with_them(tmp_path, go_world, shell, capsys):
    repo, bare, bench, gh = go_world
    bench.qos, bench.queue = QOS, "100|normal|2|RUNNING|None\n"
    bench.sweep_tasks["timing"] = [["rr-sbml/m1/bngsim-vs-roadrunner/auto/timing"]]
    assert rr.main(go_args(repo, tmp_path)) == 0
    merged(repo, bare, gh)
    assert rr.main(go_args(repo, tmp_path, "--no-sweeps")) == 0
    assert "--no-sweeps: the sweeps are not launched" in capsys.readouterr().out
    run = tmp_path / "home" / "run-bngsim-0.19.0"
    assert not (run / "SWEEPS.json").exists() and bench.sweep_submits == []
    m = json.loads((run / "RUN.json").read_text())
    assert {q: e["nodes"] for q, e in m["nodes"].items()} == {"normal": 13, "long": 7}
    assert rr.main(go_args(repo, tmp_path, "--dry-run")) == 0
    assert "next would be the sweeps' launch" in capsys.readouterr().out
    assert not (run / "SWEEPS.json").exists()
    # The suites' arrays still run: the sweeps take what the suites leave, one node.
    all_pending(shell)
    assert rr.main(go_args(repo, tmp_path, "--sweeps", "rr-sbml")) == 0
    sw = json.loads((run / "SWEEPS.json").read_text())
    assert sw["sweeps"] == ["rr-sbml"]
    assert {q: e["nodes"] for q, e in sw["nodes"].items()} == {"normal": 1, "long": 1}
    # Once the suites have ended, the sweeps' chain gives their timing all that is free.
    all_pending(shell, done=set(rr.manifest_ids(m)))
    sr = rr._sweeps_run()
    assert sr.main(["chain", "--run", str(run)]) == 0
    assert limit(run / "sweeps-run" / rr.TIMING_CONFIG) == 13


def test_go_passes_the_runs_total_when_it_tries_a_launch_again(tmp_path, go_world, shell,
                                                               capsys):
    repo, bare, bench, gh = go_world
    bench.qos = QOS
    assert rr.main(go_args(repo, tmp_path)) == 0
    merged(repo, bare, gh)
    shell.handlers.insert(0, (lambda a: a[:2] == ["fakebench", "doctor"],
                              lambda a, kw: rr.Done(0, "NOT READY\n")))
    assert rr.main(go_args(repo, tmp_path)) == rr.ERROR  # RUN.json, nothing submitted
    run = tmp_path / "home" / "run-bngsim-0.19.0"
    assert json.loads((run / "RUN.json").read_text())["nodes"]["normal"]["nodes"] == 8
    shell.handlers.pop(0)
    all_pending(shell)
    assert rr.main(go_args(repo, tmp_path, "--nodes", "normal=4")) == 0
    m, sw = (json.loads((run / f).read_text()) for f in ("RUN.json", "SWEEPS.json"))
    assert m["round"] == 2 and m["nodes"]["normal"]["nodes"] == 2  # half of 4
    assert sw["nodes"]["normal"]["nodes"] == 2  # 4, less the suites' 2
    assert rr.main(go_args(repo, tmp_path, "--nodes", "nromal=4")) == rr.ERROR
    assert "--nodes names nromal, which no config uses" in capsys.readouterr().err


def test_go_does_not_launch_the_sweeps_into_a_run_that_predates_them(tmp_path, go_world,
                                                                     shell, capsys):
    repo, bare, bench, gh = go_world
    assert rr.main(go_args(repo, tmp_path)) == 0
    merged(repo, bare, gh)
    assert rr.main(go_args(repo, tmp_path, "--no-sweeps")) == 0
    run = tmp_path / "home" / "run-bngsim-0.19.0"
    (run / "tools" / "sweeps_run.py").write_text("# a driver from before node shares\n")
    capsys.readouterr()
    assert rr.main(go_args(repo, tmp_path)) == 1
    out = capsys.readouterr().out
    assert "not launching the sweeps: the run worktree" in out and "--no-sweeps" in out
    (run / "tools" / "sweeps_run.py").unlink()
    assert rr.main(go_args(repo, tmp_path)) == 1
    assert "which it does not have" in capsys.readouterr().out
    assert rr.main(go_args(repo, tmp_path, "--no-sweeps")) == 0
    assert not (run / "SWEEPS.json").exists() and bench.sweep_submits == []


def test_go_tries_again_a_sweeps_launch_that_submitted_nothing(tmp_path, go_world, shell,
                                                               capsys):
    repo, bare, bench, gh = go_world
    assert rr.main(go_args(repo, tmp_path)) == 0
    merged(repo, bare, gh)
    fail = (lambda a: a[:3] == ["fakebench", "sweep", "submit"] and "--dry-run" not in a,
            lambda a, kw: rr.Done(2, "", "bench sweep submit: sbatch failed"))
    shell.handlers.insert(0, fail)
    assert rr.main(go_args(repo, tmp_path)) != 0
    run = tmp_path / "home" / "run-bngsim-0.19.0"
    sw = json.loads((run / "SWEEPS.json").read_text())
    assert not rr.manifest_ids(sw)
    shell.handlers.remove(fail)
    assert rr.main(go_args(repo, tmp_path, "--sweeps", "rr-sbml")) == 0
    out = capsys.readouterr().out
    assert "--sweeps is not used: the sweeps' manifest names them already" in out
    assert "--resume" in out.split("== launch the sweeps")[-1].splitlines()[0]
    sw = json.loads((run / "SWEEPS.json").read_text())
    assert sw["round"] == 2 and rr.manifest_ids(sw) and len(sw["sweeps"]) == 3
    # A dry run of the sweeps in the run worktree stops go.
    sw["submissions"], sw["dry_run"] = [], True
    (run / "SWEEPS.json").write_text(json.dumps(sw))
    assert rr.main(go_args(repo, tmp_path)) == rr.ERROR
    assert "holds a dry run of the sweeps" in capsys.readouterr().err


def test_a_failed_sweeps_launch_leaves_the_suites_run_as_it_is(tmp_path, go_world, shell,
                                                               capsys):
    repo, bare, bench, gh = go_world
    assert rr.main(go_args(repo, tmp_path)) == 0
    merged(repo, bare, gh)
    assert rr.main(go_args(repo, tmp_path, "--sweeps", "rr-sbml,nosuch")) == 1
    out, err = capsys.readouterr()
    assert "no sweep nosuch" in err and "the suites' run is not affected" in out
    run = tmp_path / "home" / "run-bngsim-0.19.0"
    m = json.loads((run / "RUN.json").read_text())
    assert m["submissions"][-1]["role"] == "chain" and m["submissions"][-1]["job_id"]
    assert not (run / "SWEEPS.json").exists()
    assert rr.main(go_args(repo, tmp_path)) == 0  # go again: the sweeps' launch
    assert json.loads((run / "SWEEPS.json").read_text())["submissions"]
    assert len(shell_calls(bench, "correctness")) == 2  # the suites were not launched again


def launch_both(tmp_path: Path, shell) -> tuple[Path, FakeBench]:
    """A launched run, its sweeps joined to it."""
    repo = make_repo(tmp_path, pin="0.19.0")
    bench = FakeBench(shell, tasks={"correctness": [[C.format(1)]]})
    home = tmp_path / "home"
    assert rr.main(launch_args(repo, make_configs(tmp_path), home)) == 0
    sr = rr._sweeps_run()
    assert sr.main(["launch", "0.19.0", "--home", str(home), "--here", "--no-mail"]) == 0
    return home / "run-bngsim-0.19.0", bench


PLAN = ("fresh    rr-sbml/m1/bngsim-vs-roadrunner/auto/correctness  PASS\n"
        "fresh    rr-sbml/m1/bngsim-vs-roadrunner/auto/timing  PASS\n"
        "blocked  rr-sbml/m2/bngsim-vs-roadrunner/auto/timing\n"
        "fresh    rr-sbml/m2/bngsim-vs-roadrunner/auto/correctness  DIFF\n"
        "fresh    structure-biomodels/m1/bngsim/auto/correctness  PASS\n"
        "missing  rm-nfsim/m1/nf-exact-vs-nf-reject/auto/correctness\n"
        "missing  rm-nfsim/m2/nf-exact-vs-nf-reject/auto/correctness\n"
        "waiting  rm-nfsim/m1/nf-exact-vs-nf-reject/auto/timing\n"
        "blocked 2, fresh 4, missing 2, waiting 1; to run: 3 jobs, roughly 1.0 h serially\n")


def test_status_shows_the_suites_and_the_sweeps_from_one_node(tmp_path, shell, capsys):
    run, bench = launch_both(tmp_path, shell)
    bench.sweep_plan = PLAN
    shell.on(lambda a: a[0] in ("sacct", "squeue"), lambda a, kw: rr.Done(0, ""))
    suites = {"ode-net": {"jobs": 2, "states": {"fresh": 2}, "complete": True, "open": []}}
    srun = []

    def on_node(argv, kw):  # one srun runs both steps, each in its own directory
        srun.append(argv)
        script = argv[-1]
        assert f"cd {run} && fakepython tools/release_run.py suites --run {run}" in script
        assert "fakebench sweep plan --results" in script
        return rr.Done(0, f"{json.dumps(suites)}\n\n{rr._STEP_END} 0\n{PLAN}\n{rr._STEP_END} 0\n")
    shell.handlers.insert(0, (lambda a: a[0] == "srun", on_node))
    assert rr.main(["status", "0.19.0", "--home", str(tmp_path / "home")]) == 0
    out = capsys.readouterr().out
    assert len(srun) == 1
    assert re.search(r"^1\s+correctness\s+7001 ", out, re.M)
    assert re.search(r"^1\s+sweeps-correctness\s+7003 ", out, re.M)
    assert re.search(r"^1\s+sweeps-chain\s+7004 ", out, re.M)
    assert re.search(r"^ode-net\s+2\s+2\s+0 .* yes$", out, re.M)
    assert re.search(r"^rr-sbml\s+4\s+3\s+0\s+0\s+0\s+1\s+yes$", out, re.M)
    assert re.search(r"^rm-nfsim\s+3\s+0\s+2\s+0\s+1\s+0\s+no$", out, re.M)


def fake_extra_states(shell):
    """The frozen run's answer to `suites`: both standalone standards are current."""
    def extra_states(argv, kw):
        return rr.Done(0, json.dumps({
            name: {"jobs": 1, "states": {"fresh": 1}, "complete": True, "open": []}
            for name in rr.EXTRA_STANDARDS}) + "\n")

    shell.handlers.insert(0, (lambda a: a[0] == "fakepython" and "suites" in a,
                              extra_states))


def fake_publishers(shell, *, broken=("structure-biomodels",), rows=None):
    """bench publish (ode-net complete, ssa-net not) and bench sweep publish (each sweep
    gets a section with a provenance and its ``rows`` (a dict a test may change; a
    one-row csv by default); ``broken`` refuse); sacct's accounting, nothing."""
    rows = {} if rows is None else rows
    shell.on(lambda a: a[0] == "sacct", lambda a, kw: rr.Done(0, ""))
    def publish(argv, kw):
        out = Path(argv[argv.index("--out") + 1])
        suite = argv[2]
        if suite == "--index":
            (out / "README.md").write_text("index\n")
            return rr.Done(0, "wrote README.md\n")
        if suite == "ssa-net":
            return rr.Done(1, "", "suite 'ssa-net' is not complete and current:\n  x: no result")
        snap = out / suite / "bngsim-0.19.0-abc"
        snap.mkdir(parents=True)
        (snap / "manifest.json").write_text("{}\n")
        return rr.Done(0, f"published {suite} -> {snap}\n")

    def sweep_publish(argv, kw):
        name = argv[-1]
        assert "--results" in argv and "--slurm-config" in argv
        if name in broken:
            return rr.Done(1, "", f"WARN x\n{name}: results from 2 builds and 1 node types; a "
                                  "published section is one build on one node type")
        sec = Path(argv[argv.index("--out") + 1]) / name / "bngsim-0.19.0-abc"
        sec.mkdir(parents=True, exist_ok=True)
        (sec / "provenance.json").write_text(json.dumps({"rows": 2, "timed": 1, "partial": False,
                                                         "created": len(shell.calls)}))
        (sec / "rows.csv").write_text(rows.get(name, "model\nm1\n"))
        return rr.Done(0, f"published {name} -> {sec}\n")

    def dsmts_publish(argv, kw):
        out = Path(argv[argv.index("--out") + 1])
        dest = out / "standards" / "dsmts" / "bngsim-0.19.0-abc-dsmts-test"
        dest.mkdir(parents=True)
        (dest / "record.json").write_text("{}\n")
        return rr.Done(0, f"published dsmts -> {dest}\n")

    def discontinuity_publish(argv, kw):
        out = Path(argv[argv.index("--out") + 1])
        dest = out / "standards" / "discontinuity" / "bngsim-0.19.0-abc-disc-test"
        dest.mkdir(parents=True)
        (dest / "record.json").write_text("{}\n")
        return rr.Done(0, f"published discontinuity -> {dest}\n")

    def extra_standard_publish(name):
        def publish_extra(argv, kw):
            out = Path(argv[argv.index("--out") + 1])
            dest = out / "standards" / name / "bngsim-0.19.0-abc"
            dest.mkdir(parents=True)
            (dest / "record.json").write_text("{}\n")
            return rr.Done(0, f"published {name} -> {dest}\n")
        return publish_extra

    def sharding_publish(argv, kw):
        out = Path(argv[argv.index("--out") + 1])
        dest = out / "sharding" / "bngsim-0.19.0-abc"
        dest.mkdir(parents=True)
        (dest / "sharding.csv").write_text("problem\n")
        return rr.Done(0, f"published parameter sharding -> {dest}\n")

    fake_extra_states(shell)
    shell.handlers.insert(0, (lambda a: a[:2] == ["fakebench", "publish"], publish))
    shell.handlers.insert(0, (lambda a: a[:3] == ["fakebench", "sweep", "publish"], sweep_publish))
    shell.handlers.insert(0, (lambda a: a[:3] == ["fakebench", "standards", "dsmts"],
                             dsmts_publish))
    shell.handlers.insert(0, (lambda a: a[:2] == ["fakebench", "discontinuity"],
                             discontinuity_publish))
    shell.handlers.insert(0, (lambda a: a[:3] == ["fakebench", "standards", "publish"],
                             extra_standard_publish("sbml-semantic")))
    shell.handlers.insert(0, (lambda a: len(a) > 2 and a[:2] == ["fakebench", "sens-conformance"]
                             and a[2] == "publish",
                             extra_standard_publish("sens-conformance")))
    shell.handlers.insert(0, (lambda a: a[:2] == ["fakebench", "sharding"],
                             sharding_publish))


def log_of(repo: Path, ref: str) -> str:
    return subprocess.run(["git", "-C", str(repo), "show", "--stat", "--format=%s%n%b", ref],
                          capture_output=True, text=True, check=True).stdout


def test_the_status_says_what_the_publication_will_render_with(tmp_path):
    # A publication is cut at the run's own commit, so a presentation fix that lands
    # after the launch reaches it only through publish-commit. The line status prints
    # says so where a person looks, rather than leaving it to whoever remembers
    # cmd_publish (#280). Built from a bare git repository and a manifest: the line is
    # about commits, so it needs no launch, no Slurm and no bench.
    repo = tmp_path / "repo"
    repo.mkdir()

    def git_in_repo(*argv):
        return subprocess.run(["git", "-C", str(repo), *argv],
                              capture_output=True, text=True, check=True).stdout.strip()

    git_in_repo("init", "-q", "-b", "main")
    git_in_repo("config", "user.email", "t@example.org")
    git_in_repo("config", "user.name", "t")
    git_in_repo("commit", "-q", "--allow-empty", "-m", "the run's commit")
    commit = git_in_repo("rev-parse", "HEAD")
    (repo / rr.MANIFEST).write_text(json.dumps(
        {"schema": rr.SCHEMA, "version": "0.19.0", "commit": commit,
         "worktree": str(repo), "submissions": [], "events": []}), encoding="utf-8")
    run = rr.Run(repo)

    def lines(**kw):
        return rr.publication_lines(run.load(), argparse.Namespace(**kw))

    # Nothing pinned and no origin/main: nothing to say.
    assert lines(remote="origin") == []

    git_in_repo("commit", "-q", "--allow-empty", "-m", "a later presentation fix")
    git_in_repo("update-ref", "refs/remotes/origin/main", "HEAD")
    later = git_in_repo("rev-parse", "HEAD")

    [moved] = lines(remote="origin")
    assert "origin/main is 1 commit(s) past the run's commit" in moved
    assert f"publish-commit 0.19.0 {later[:12]}" in moved
    assert "stales the results" in moved

    # `go` prints the status at the end with a Namespace of its own, which carries no
    # `remote`: the line says what it can there instead of raising (CI caught this).
    assert lines() == [moved]

    # Pinned: it says what it renders with, and stops naming that commit as one to
    # consider, because it is already in force.
    assert rr.main(["publish-commit", "0.19.0", later, "--run", str(repo)]) == 0
    [pinned] = lines(remote="origin")
    assert f"rendered with {later[:12]}" in pinned and "publish-commit 0.19.0" in pinned
    assert "past" not in pinned
    # Taken back, the advice comes back.
    assert rr.main(["publish-commit", "0.19.0", "--run", str(repo)]) == 0
    assert "past the run's commit" in lines(remote="origin")[0]


def test_publish_can_render_the_results_with_a_later_commit(tmp_path, shell, capsys):
    # A presentation fix that landed after the run began: the results stay the run's,
    # only the code that presents them is newer (bench #280). The publication says so.
    run, _bench = launch_both(tmp_path, shell)
    fake_publishers(shell)
    home = tmp_path / "home"
    repo = Path(json.loads((run / "RUN.json").read_text())["worktree"])
    repo = Path(subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "--path-format=absolute", "--git-common-dir"],
        capture_output=True, text=True, check=True).stdout.strip()).parent
    ran_at = json.loads((run / "RUN.json").read_text())["commit"]
    subprocess.run(["git", "-C", str(repo), "commit", "-q", "--allow-empty",
                    "-m", "a later presentation fix"], check=True)
    later = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                           capture_output=True, text=True, check=True).stdout.strip()

    assert rr.main(["publish", "0.19.0", "--home", str(home), "--here",
                    "--commit", later]) == 0
    pub = home / "publish-bngsim-0.19.0"
    # The branch starts at the later commit, not at the run's.
    assert later != ran_at
    assert subprocess.run(["git", "-C", str(pub), "merge-base", "--is-ancestor", later, "HEAD"],
                          capture_output=True).returncode == 0
    assert subprocess.run(["git", "-C", str(pub), "merge-base", "--is-ancestor", ran_at, "HEAD"],
                          capture_output=True).returncode == 0  # it is ran_at's descendant
    body = (run / rr.STATE / "PUBLISH-PR.md").read_text()
    assert ran_at[:12] in body and later[:12] in body
    assert "only how a result is presented differs" in body
    assert f"measured at {ran_at[:12]} with the code of {later[:12]}" in capsys.readouterr().out


def test_the_commit_that_renders_a_publication_is_kept_in_the_manifest(tmp_path, shell, capsys):
    # The autopilot runs publish with no arguments of its own, so an unattended release
    # is told through the manifest (bench #280).
    run, _bench = launch_both(tmp_path, shell)
    home = tmp_path / "home"
    args = ["publish-commit", "0.19.0", "--home", str(home)]
    assert rr.main([*args, "HEAD"]) == 0
    kept = json.loads((run / "RUN.json").read_text())["publish_commit"]
    repo = Path(json.loads((run / "RUN.json").read_text())["worktree"])
    repo = Path(subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "--path-format=absolute", "--git-common-dir"],
        capture_output=True, text=True, check=True).stdout.strip()).parent
    assert kept == subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                                  capture_output=True, text=True, check=True).stdout.strip()
    # publish with nothing of its own reads it.
    fake_publishers(shell)
    assert rr.main(["publish", "0.19.0", "--home", str(home), "--here"]) == 0
    assert f"with the code of {kept[:12]}" in capsys.readouterr().out
    # And it can be taken back.
    assert rr.main(args) == 0
    assert "publish_commit" not in json.loads((run / "RUN.json").read_text())
    assert rr.main([*args, "nope"]) == rr.ERROR


def test_publish_commits_the_complete_sweeps_after_the_suites(tmp_path, shell, capsys):
    run, bench = launch_both(tmp_path, shell)
    bench.sweep_plan = PLAN
    fake_publishers(shell)
    home = tmp_path / "home"
    assert rr.main(["publish", "0.19.0", "--home", str(home), "--here"]) == 0
    pub = home / "publish-bngsim-0.19.0"
    suites, sweeps = log_of(pub, "HEAD~1"), log_of(pub, "HEAD")
    assert suites.startswith("Publish the bngsim 0.19.0 results of 1 suite\n")
    assert "- dsmts: 1 snapshot" in suites
    assert (pub / "published" / "standards" / "dsmts"
            / "bngsim-0.19.0-abc-dsmts-test" / "record.json").is_file()
    assert "- discontinuity: 1 snapshot" in suites
    assert (pub / "published" / "standards" / "discontinuity"
            / "bngsim-0.19.0-abc-disc-test" / "record.json").is_file()
    assert "- sbml-semantic: 1 snapshot" in suites
    assert (pub / "published" / "standards" / "sbml-semantic"
            / "bngsim-0.19.0-abc" / "record.json").is_file()
    assert "- sens-conformance: 1 snapshot" in suites
    assert (pub / "published" / "standards" / "sens-conformance"
            / "bngsim-0.19.0-abc" / "record.json").is_file()
    assert "- parameter sharding: 1 snapshot" in suites
    assert (pub / "published" / "sharding" / "bngsim-0.19.0-abc"
            / "sharding.csv").is_file()
    assert sweeps.startswith("Publish the bngsim 0.19.0 results of 1 sweep\n")
    assert "- rr-sbml: 2 models, 1 timed" in sweeps
    assert "published/sweeps/rr-sbml/bngsim-0.19.0-abc/provenance.json" in sweeps
    assert "- rm-nfsim: 3 of 3 jobs without a current result (missing 2, waiting 1)" in sweeps
    assert "- structure-biomodels: structure-biomodels: results from 2 builds" in sweeps
    assert "rm-nfsim" not in [c[-1] for c in shell.called(["fakebench", "sweep", "publish"])]
    # The index is regenerated with the suites, and again with the sweeps.
    assert sum("--index" in c for c in shell.called(["fakebench", "publish"])) == 2
    assert "then bench publish --index." in sweeps
    out = capsys.readouterr().out
    assert "sweeps not published yet: structure-biomodels, rm-nfsim" in out
    assert "publish 0.19.0 --sweeps-only" in out
    body = (run / rr.STATE / "PUBLISH-PR.md").read_text()
    assert "- ode-net" in body and "- rr-sbml: 2 models, 1 timed" in body
    # Later, once rm-nfsim is complete: the sweeps alone, on a branch of their own.
    bench.sweep_plan = PLAN.replace("missing  rm-nfsim", "fresh  rm-nfsim").replace(
        "waiting  rm-nfsim", "fresh  rm-nfsim")
    n_suites = len(shell.called(["fakebench", "publish"]))
    assert rr.main(["publish", "0.19.0", "--home", str(home), "--here", "--sweeps-only",
                    "--sweeps", "rm-nfsim"]) == 0
    log = log_of(home / "publish-sweeps-bngsim-0.19.0", "HEAD")
    assert log.startswith("Publish the bngsim 0.19.0 results of 1 sweep\n") and "rm-nfsim" in log
    # No suite is published again; only the index, regenerated with the sweeps.
    assert [c for c in shell.called(["fakebench", "publish"])[n_suites:]
            if "--index" not in c] == []
    assert rr.main(["publish", "0.19.0", "--home", str(home), "--here", "--sweeps",
                    "nosuch"]) == rr.ERROR


def test_a_second_publication_takes_the_branch_once_main_has_merged_the_first(tmp_path, shell,
                                                                             capsys):
    run, bench = launch_both(tmp_path, shell)
    bench.sweep_plan = PLAN
    fake_publishers(shell)
    home = tmp_path / "home"
    repo = tmp_path / "repo"
    argv = ["publish", "0.19.0", "--home", str(home), "--here", "--sweeps-only"]
    assert rr.main([*argv, "--sweeps", "rr-sbml"]) == 0
    pub = home / "publish-sweeps-bngsim-0.19.0"
    subprocess.run(["git", "-C", str(repo), "worktree", "remove", "--force", str(pub)], check=True)
    capsys.readouterr()
    assert rr.main([*argv, "--sweeps", "structure-biomodels"]) == rr.ERROR
    assert "origin/main has not merged it" in capsys.readouterr().err
    subprocess.run(["git", "-C", str(repo), "update-ref", "refs/remotes/origin/main",
                    "refs/heads/publish-sweeps-bngsim-0.19.0"], check=True)
    bench.sweep_plan = PLAN.replace("missing  rm-nfsim", "fresh  rm-nfsim").replace(
        "waiting  rm-nfsim", "fresh  rm-nfsim")
    assert rr.main([*argv, "--no-fetch", "--sweeps", "rm-nfsim"]) == 0
    assert "deleted the local branch publish-sweeps-bngsim-0.19.0" in capsys.readouterr().out
    assert "rm-nfsim" in log_of(pub, "HEAD") and "rr-sbml" not in log_of(pub, "HEAD")


def test_a_pilot_of_the_sweeps_is_shown_as_one_and_never_published(tmp_path, shell, capsys):
    run, bench = launch_both(tmp_path, shell)
    sw = json.loads((run / "SWEEPS.json").read_text())
    (run / "SWEEPS.json").write_text(json.dumps({**sw, "sample": 5}))
    bench.sweep_plan = PLAN
    shell.on(lambda a: a[0] in ("sacct", "squeue"), lambda a, kw: rr.Done(0, ""))
    shell.on(lambda a: a[0] == "fakepython", lambda a, kw: rr.Done(0, json.dumps(
        {"ode-net": {"jobs": 2, "states": {"fresh": 2}, "complete": True, "open": []}})))
    fake_publishers(shell)
    home = tmp_path / "home"
    assert rr.main(["status", "0.19.0", "--home", str(home), "--plan", "here"]) == 0
    out = capsys.readouterr().out
    assert "a pilot of 5 models a sweep" in out
    assert re.search(r"^rr-sbml\s+4\s+3\s+0\s+0\s+0\s+1\s+yes \(a pilot\)$", out, re.M)
    plan = [c for c in shell.called(["fakebench", "sweep", "plan"])][-1]
    assert plan[plan.index("--sample") + 1] == "5"
    assert rr.main(["publish", "0.19.0", "--home", str(home), "--here"]) == 0  # the suites
    out = capsys.readouterr().out
    assert "NOT published, the sweeps" in out and "a pilot of 5 models a sweep" in out
    assert "--sweeps-only" not in out
    assert shell.called(["fakebench", "sweep", "publish"]) == []
    # A name that is not one of the run's sweeps stops publish before it goes to a node.
    assert rr.main(["publish", "0.19.0", "--home", str(home), "--no-fetch",
                    "--sweeps", "nosuch"]) == rr.ERROR
    assert shell.called(["srun"]) == []


def test_sweeps_launched_alone_are_shown_and_published_alone(tmp_path, shell, capsys):
    repo = make_repo(tmp_path, pin="0.19.0")
    configs = make_configs(tmp_path)
    bench = FakeBench(shell, tasks={})
    shell.on(lambda a: a[0] in ("sacct", "squeue"), lambda a, kw: rr.Done(0, ""))
    home = tmp_path / "home"
    sr = rr._sweeps_run()
    assert sr.main(["launch", "0.19.0", "--home", str(home), "--repo", str(repo), "--configs",
                    str(configs), "--commit", "main", "--no-fetch", "--no-install", "--bench",
                    "fakebench", "--python", "fakepython", "--here", "--no-mail"]) == 0
    own = home / "sweeps-bngsim-0.19.0"
    assert (own / "SWEEPS.json").exists() and not (home / "run-bngsim-0.19.0").exists()
    bench.sweep_plan = PLAN.replace("fresh    rr-sbml/m1/bngsim-vs-roadrunner/auto/timing",
                                    "missing  rr-sbml/m1/bngsim-vs-roadrunner/auto/timing")
    capsys.readouterr()
    assert rr.main(["status", "0.19.0", "--home", str(home), "--plan", "here"]) == 0
    out = capsys.readouterr().out
    assert f"sweeps of bngsim 0.19.0 at" in out and str(own) in out
    assert re.search(r"^rr-sbml\s+4\s+2\s+1\s+0\s+0\s+1\s+no$", out, re.M)
    assert rr.main(["publish", "0.19.0", "--home", str(home), "--here"]) == rr.ERROR
    assert "no RUN.json in" in capsys.readouterr().err
    # Nothing complete: nothing is committed, and the branch is not left behind.
    bench.sweep_plan = "missing  rr-sbml/m1/bngsim-vs-roadrunner/auto/correctness\n"
    assert rr.main(["publish", "0.19.0", "--home", str(home), "--here", "--sweeps-only"]) == 1
    assert not (home / "publish-sweeps-bngsim-0.19.0").exists()
    assert "publish-sweeps-bngsim-0.19.0" not in subprocess.run(
        ["git", "-C", str(repo), "branch"], capture_output=True, text=True).stdout
    bench.sweep_plan = PLAN
    fake_publishers(shell)
    assert rr.main(["publish", "0.19.0", "--home", str(home), "--here", "--sweeps-only"]) == 0
    pub = home / "publish-sweeps-bngsim-0.19.0"
    sw = json.loads((own / "SWEEPS.json").read_text())
    base = subprocess.run(["git", "-C", str(pub), "rev-parse", "HEAD~1"], capture_output=True,
                          text=True, check=True).stdout.strip()
    assert base == sw["commit"]
    assert log_of(pub, "HEAD").startswith("Publish the bngsim 0.19.0 results of 1 sweep\n")
    assert (own / "sweeps-run" / "PUBLISH-SWEEPS-PR.md").exists()


def test_sweeps_already_on_main_are_not_published_again(tmp_path):
    repo = make_repo(tmp_path)
    sec = repo / "published" / "sweeps" / "rr-sbml" / "bngsim-0.19.0-abc"
    sec.mkdir(parents=True)
    (sec / "rows.csv").write_text("model\n")
    old = repo / "published" / "sweeps" / "rm-nfsim" / "bngsim-0.18.0-abc"
    old.mkdir(parents=True)
    (old / "rows.csv").write_text("model\n")
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-qm", "published"], check=True)
    assert rr.sweeps_on_main(repo, "main", "0.19.0") == {"rr-sbml"}
    assert rr.sweeps_on_main(repo, "nosuch/main", "0.19.0") == set()


def test_a_rerun_publishes_again_only_the_sweeps_it_changed(tmp_path, shell, capsys):
    # A re-run of a release (bench #318): main has its sweeps' sections at the version
    # already. One the re-run left as it was is put back; one it changed replaces main's.
    run, bench = launch_both(tmp_path, shell)
    bench.sweep_plan = PLAN
    rows: dict[str, str] = {}
    fake_publishers(shell, rows=rows, broken=())
    home, repo = tmp_path / "home", tmp_path / "repo"
    pub = home / "publish-sweeps-bngsim-0.19.0"
    argv = ["publish", "0.19.0", "--home", str(home), "--here", "--sweeps-only", "--no-fetch",
            "--sweeps", "rr-sbml,structure-biomodels"]

    def show(*a):
        return subprocess.run(["git", "-C", str(pub), "show", *a], capture_output=True,
                              text=True, check=True).stdout

    def merge():  # main merges the publication; its worktree goes
        subprocess.run(["git", "-C", str(repo), "update-ref", "refs/remotes/origin/main",
                        "refs/heads/publish-sweeps-bngsim-0.19.0"], check=True)
        subprocess.run(["git", "-C", str(repo), "worktree", "remove", "--force", str(pub)],
                       check=True)
        return subprocess.run(["git", "-C", str(repo), "rev-parse", "origin/main"],
                              capture_output=True, text=True, check=True).stdout.strip()

    assert rr.main(argv) == 0
    # No main to fall behind here: the index is regenerated, in the sweeps' own commit.
    first = show("--name-only", "--format=%B", "HEAD")
    assert "then bench publish --index." in first and "published/README.md" in first
    main = merge()
    capsys.readouterr()
    # The same results again: written as main has them (but for the provenance), so
    # nothing is published.
    assert rr.main(argv) == 1
    out = capsys.readouterr().out
    assert ("already published at bngsim 0.19.0 on origin/main, unchanged, so left out: "
            "rr-sbml, structure-biomodels") in out
    assert "nothing is complete and new" in out and not pub.exists()
    # The re-run changed rr-sbml: published over main's section, from a branch that
    # holds main's copy; structure-biomodels, unchanged, is put back as main has it.
    rows["rr-sbml"] = "model\nm1\nm2\n"
    assert rr.main([*argv, "--commit", main]) == 0
    log = log_of(pub, "HEAD")
    assert ("- rr-sbml: 2 models, 1 timed (replaces the bngsim 0.19.0 section origin/main "
            "has)") in log
    assert ("Already published at bngsim 0.19.0 on origin/main, and unchanged: "
            "structure-biomodels") in log
    assert "then bench publish --index." in log
    files = show("--name-only", "--format=", "HEAD")
    assert "published/sweeps/rr-sbml/bngsim-0.19.0-abc/rows.csv" in files
    assert "structure-biomodels" not in files
    assert subprocess.run(["git", "-C", str(pub), "status", "--porcelain"], capture_output=True,
                          text=True, check=True).stdout == ""
    merge()
    # Changed again, but the branch starts at the run's commit, before main's copy: a merge
    # would conflict, so it is put back and listed for a person.
    rows["rr-sbml"] = "model\nm3\n"
    capsys.readouterr()
    assert rr.main(argv) == 1
    out = capsys.readouterr().out
    assert ("NOT published sweep rr-sbml: changed, but the branch starts before origin/main's "
            "copy of it: publish it from origin/main's commit (publish 0.19.0 --sweeps-only "
            "--sweeps rr-sbml --commit <its sha>)") in out


def test_a_sweep_main_has_that_is_not_complete_here_is_listed(tmp_path, shell):
    run, bench = launch_both(tmp_path, shell)
    bench.sweep_plan = PLAN
    fake_publishers(shell)
    sr = rr._sweeps_run()
    pub = tmp_path / "pub"
    subprocess.run(["git", "-C", str(tmp_path / "repo"), "worktree", "add", "-q", "-b", "p",
                    str(pub)], check=True)
    body, pending = rr._publish_sweeps(sr.SweepRun(run).load(), sr, pub, "0.19.0",
                                       ["rr-sbml", "rm-nfsim"], on_main={"rm-nfsim"})
    assert [n for n, _ in pending] == ["rm-nfsim"]
    assert pending[0][1].endswith("; origin/main keeps its bngsim 0.19.0 section")
    assert rr.LEFT_OUT_HEAD in body


def test_plans_read_the_runs_of_the_default_home_too(tmp_path, monkeypatch):
    default = tmp_path / "default"
    (default / "run-bngsim-0.18.0" / "results").mkdir(parents=True)
    monkeypatch.setattr(rr, "default_home", lambda: default)
    home = tmp_path / "project"
    (home / "run-bngsim-0.19.0" / "results").mkdir(parents=True)
    args = argparse.Namespace(history=None, home=str(home))
    dirs = rr.history_dirs(args, home / "run-bngsim-0.19.0" / "results", tmp_path / "repo")
    assert default / "run-bngsim-0.18.0" / "results" in dirs
    assert rr.homes_read(default) == [default]
    monkeypatch.setenv("BENCH_RELEASE_HOME", str(home))
    assert rr.runs_home(argparse.Namespace(home=None)) == home.resolve()


def test_go_help_says_what_the_run_occupies(capsys):
    with pytest.raises(SystemExit):
        rr.main(["go", "--help"])
    out = capsys.readouterr().out
    assert "What it occupies" in out and "MaxTRESPerUser" in out and "--no-sweeps" in out
    assert "--array=...%N" in out


def test_the_run_report_reads_its_own_arrays_logs_not_the_sweeps(tmp_path):
    run = rr.Run(tmp_path, manifest={"submissions": [
        {"role": "correctness", "dir": "slurm/correctness/T1", "job_id": "1"},
        {"role": "chain", "job_id": "2"}]})
    for d, line in (("correctness/T1", "[x] WORKER-FAILED suite job"),
                    ("sweeps-correctness/T2", "[x] WORKER-FAILED sweep job"),
                    ("plan/correctness/T0", "[x] WORKER-FAILED planned only")):
        (tmp_path / "slurm" / d / "logs").mkdir(parents=True)
        (tmp_path / "slurm" / d / "logs" / "0.out").write_text(line + "\n")
    assert rr._log_findings(run) == [
        "slurm/correctness/T1/logs/0.out: [x] WORKER-FAILED suite job"]


def test_one_track_plans_its_nodes_at_a_time(tmp_path):
    import fcntl

    with rr.node_plan_lock(tmp_path, "0.19.0"):
        with open(tmp_path / ".node-plan-bngsim-0.19.0.lock", "a") as fh:
            with pytest.raises(BlockingIOError):
                fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    with open(tmp_path / ".node-plan-bngsim-0.19.0.lock", "a") as fh:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)  # free again


def test_a_chain_records_its_new_share_before_it_submits_timing(tmp_path, shell):
    repo = make_repo(tmp_path, pin="0.19.0")
    bench = FakeBench(shell, tasks={"correctness": [[C.format(1)]], "timing": [[T.format(1)]]})
    bench.qos = QOS
    assert rr.main(launch_args(repo, make_configs(tmp_path), tmp_path / "home")) == 0
    run = tmp_path / "home" / "run-bngsim-0.19.0"
    seen = []

    def submit(argv, kw):  # what RUN.json says when the timing array is submitted
        seen.append(json.loads((run / "RUN.json").read_text())["nodes"]["normal"]["nodes"])
        return rr.Done(2, "", "bench submit: sbatch failed")
    bench.queue = "100|normal|5|RUNNING|None\n"
    shell.handlers.insert(0, (lambda a: a[:2] == ["fakebench", "submit"] and "timing" in a,
                              submit))
    assert rr.main(["chain", "--run", str(run)]) == 1
    assert seen == [10]  # 16 - 5 - 1, saved before the submission


# --- a release run in about 8 to 12 hours: spread arrays, a node of their own ------------

CLI_NOW = ('p.add_argument("--estimates")\np.add_argument("--spread")\n'
           'p.add_argument("--task-seconds")\np.add_argument("--set-aside-seconds")\n'
           'p.add_argument("--assume-pass")\n')


class PlanningBench(FakeBench):
    """``bench submit`` as this harness packs: ``units`` (unit prefix to its correctness
    and timing hours) are the jobs; ``--set-aside-seconds`` sets aside (and names) the
    units whose correctness is longer, ``--task-seconds 1`` packs one unit a task, and
    no ``--kind`` packs both kinds; a unit too long for the config's allocation is long.
    Timing jobs are packed only with ``--assume-pass``, or once in ``passed``."""

    def __init__(self, shell, units: dict[str, tuple[float, float]]):
        super().__init__(shell, tasks={})
        self.units, self.passed, self.split = units, set(), set()
        self.argvs: list[list[str]] = []

    def __call__(self, argv, kw):
        if argv[1] != "submit":
            return super().__call__(argv, kw)
        self.argvs.append(argv)
        opts, pats, i = {}, [], 2
        while i < len(argv):
            if argv[i] in ("--dry-run", "--skip-long", "--assume-pass"):
                opts[argv[i]] = True
                i += 1
            elif argv[i].startswith("--"):
                opts[argv[i]] = argv[i + 1]
                i += 2
            else:
                pats.append(argv[i])
                i += 1
        kind = opts.get("--kind")
        cfg = yaml.safe_load(Path(opts["--config"]).read_text())
        cap = rr._seconds(cfg["time_limit"]) - 600
        aside_s = float(opts["--set-aside-seconds"]) if "--set-aside-seconds" in opts else None
        chosen = [u for u in self.units if any(  # bench's select: a substring of a job id
            p in ("ode-net", "ssa-net") or p in u + "correctness" or p in u + "timing"
            for p in pats)]
        units, aside, long = [], [], []
        for u in chosen:
            c, t = self.units[u]
            corr = [u + "correctness#a", u + "correctness#b"] if u in self.split else \
                [u + "correctness"]
            jobs = (corr if kind in (None, "correctness") else []) + (
                [u + "timing"] if kind in (None, "timing") and ("--assume-pass" in opts
                                                                or kind is None
                                                                or u in self.passed) else [])
            secs = 3600 * ((c if kind in (None, "correctness") else 0)
                           + (t if kind in (None, "timing") else 0))
            if not jobs:
                continue
            if secs > cap:
                long.append(jobs)
            elif aside_s is not None and kind == "correctness" and secs > aside_s:
                aside.append(jobs)
            else:
                units.append((jobs, secs))
        one = opts.get("--task-seconds") == "1"
        tasks = [[u] for u in units] if one else ([units] if units else [])
        self.submits.append({"kind": kind, "config": Path(opts["--config"]).name,
                             "patterns": pats, "dry": "--dry-run" in opts,
                             "spread": opts.get("--spread"), "aside": aside, "long": long,
                             "tasks": [[j for u, _ in t for j in u] for t in tasks]})
        text = ""
        if aside:
            text += (f"set aside {len(aside)} units longer than {aside_s:g} s (each to an "
                     "array of its own):\n" + "".join(f"  {' + '.join(u)}\n" for u in aside))
        if long and aside_s is not None:
            text += (f"too long for one allocation ({len(long)}):\n"
                     + "".join(f"  {' + '.join(u)}\n" for u in long))
        if not tasks:
            return rr.Done(0, text + "nothing to run: every selected job has a current result"
                           + (f" ({len(long)} too long for one allocation, skipped)" if long
                              else "") + "\n")
        out = Path(opts["--out"]) / f"2026120{len(self.submits)}T000000Z"
        out.mkdir(parents=True)
        (out / "submit.sbatch").write_text("#!/bin/bash\n")
        (out / "tasks").mkdir()
        (out / "logs").mkdir()
        for k, t in enumerate(tasks):
            (out / "tasks" / f"{k:04d}.txt").write_text("".join(f"{j}\n" for u, _ in t
                                                                for j in u))
        (out / "plan.json").write_text(json.dumps({
            "config": cfg, "kind": kind, "waiting": [], "slurm_job_id": None,
            "tasks": [{"index": k, "est_seconds": sum(s for _, s in t),
                       "jobs": [j for u, _ in t for j in u]} for k, t in enumerate(tasks)],
            "long": long, "task_seconds": 1 if one else None}))
        text += f"{sum(len(u) for t in tasks for u, _ in t)} jobs in {len(tasks)} tasks\n"
        text += f"wrote {out}\n"
        if "--dry-run" not in opts:
            self.next_id += 1
            text += f"submitted Slurm job {self.next_id}; logs in {out / 'logs'}\n"
        return rr.Done(0, text)


U = "ode/m{}/bngsim-vs-run_network/auto/"
SLOW = "steady_state/m9/bngsim-vs-run_network/newton/"


def planning_world(tmp_path, shell):
    repo = make_repo(tmp_path, pin="0.19.0")
    (repo / "src" / "bench" / "cli.py").write_text(CLI_NOW)
    subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@x",
                    "commit", "-qam", "this harness"], check=True)
    # Two quick models, one past the 6 h budget, one too long for the 10 h allocation.
    bench = PlanningBench(shell, {U.format(1): (1.0, 0.5), U.format(2): (2.0, 1.0),
                                  U.format(3): (7.0, 1.0), SLOW: (30.0, 2.0)})
    bench.qos = "normal|node=16|\nlong|node=8|\n"
    fake_sacct(shell)
    return repo, bench


def test_launch_spreads_its_arrays_and_gives_slow_models_a_node_of_their_own(tmp_path, shell,
                                                                            capsys):
    repo, bench = planning_world(tmp_path, shell)
    home = tmp_path / "home"
    assert rr.main(launch_args(repo, make_configs(tmp_path), home)) == 0
    run = home / "run-bngsim-0.19.0"
    m = json.loads((run / "RUN.json").read_text())
    real = [s for s in bench.submits if not s["dry"]]
    corr, own, own_long = real
    # The quick models in one array, spread over its share of the nodes (15 of 16).
    assert corr["kind"] == "correctness" and corr["spread"] == "15"
    assert corr["patterns"] == [U.format(1) + "correctness", U.format(2) + "correctness"]
    # The slow ones on the timing nodes, both kinds, one model a task.
    assert own["config"] == "own-" + rr.TIMING_CONFIG and own["kind"] is None
    assert own["tasks"] == [[U.format(3) + "correctness", U.format(3) + "timing"]]
    assert own_long["config"] == "own-" + rr.TIMING_LONG_CONFIG and own_long["patterns"] == [SLOW]
    # Each such model has its node at once: no throttle of the track's share.
    own_cfg = yaml.safe_load((run / rr.STATE / ("own-" + rr.TIMING_CONFIG)).read_text())
    assert "max_concurrent" not in own_cfg and own_cfg["constraint"] == "cpu_model:X"
    assert [e["unit"] for e in m["own_node"]] == [U.format(3), SLOW]
    roles = [(e["role"], e["job_id"], e.get("dependency")) for e in m["submissions"]]
    assert roles == [("correctness", "7001", None), ("own", "7002", None),
                     ("own-long", "7003", None), ("chain", "7004", "afterany:7001"),
                     ("collect-own", "7005", "afterany:7002:7003")]
    # What it occupies and how long, said up front and recorded.
    plan = m["plans"][-1]
    assert plan["correctness"][0]["nodes"] == 15 and plan["correctness_hours"] == 3.0
    assert plan["timing"]["est_node_hours"] == 1.5 and plan["suites_hours"] == 4.5
    assert plan["own_node_hours"] == 32.0
    out = capsys.readouterr().out
    assert "the suites: about 4.5 h to the run report (correctness 3.0 h, then timing 1.5 h)" \
        in out and "the models with a node of their own end about 32.0 h in" in out
    # The chain times the quick models only: the others' tasks time them.
    bench.passed = {U.format(1), U.format(2), U.format(3)}
    assert rr.main(["chain", "--run", str(run)]) == 0
    timing = [s for s in bench.submits if s["kind"] == "timing" and not s["dry"]][-1]
    assert timing["patterns"] == [U.format(1) + "timing", U.format(2) + "timing"]
    assert timing["spread"] == "15"


def test_a_model_budget_of_zero_keeps_the_old_arrays(tmp_path, shell):
    repo, bench = planning_world(tmp_path, shell)
    home = tmp_path / "home"
    assert rr.main(launch_args(repo, make_configs(tmp_path), home, "--model-budget", "0")) == 0
    m = json.loads((home / "run-bngsim-0.19.0" / "RUN.json").read_text())
    assert [e["role"] for e in m["submissions"]] == ["correctness", "correctness-long", "chain"]
    assert not m.get("own_node") and m["model_budget_hours"] == 0


def test_an_arrays_wall_time_is_its_tasks_in_order_on_its_nodes():
    assert rr.array_wall([], 4) == 0
    assert rr.array_wall([3600] * 8, 4) == 7200
    assert rr.array_wall([3600] * 8, None) == 3600  # no limit: all at once
    assert rr.array_wall([10, 1, 1, 1], 2) == 10


def test_collect_keeps_what_another_job_wrote_meanwhile(tmp_path, shell, monkeypatch):
    repo, bench = planning_world(tmp_path, shell)
    home = tmp_path / "home"
    assert rr.main(launch_args(repo, make_configs(tmp_path), home)) == 0
    run = home / "run-bngsim-0.19.0"

    def report(r):  # while collect writes the report, a chain job records a submission
        m = json.loads((run / "RUN.json").read_text())
        m["submissions"].append({"role": "timing", "round": 1, "job_id": "7999"})
        (run / "RUN.json").write_text(json.dumps(m))
        return {"complete": 0, "suites": {}, "needs_human": []}
    monkeypatch.setattr(rr, "write_report", report)
    (run / rr.STATE / "REPORT.md").write_text("report\n")
    assert rr.main(["collect", "--run", str(run)]) == 0
    m = json.loads((run / "RUN.json").read_text())
    assert m["submissions"][-1]["job_id"] == "7999" and m["collected"]


def test_a_track_that_ends_hands_its_nodes_to_the_other_tracks_arrays(tmp_path, shell):
    run, bench = launch_both(tmp_path, shell)
    sw = json.loads((run / rr.SWEEPS_MANIFEST).read_text())
    sw["nodes"] = {"normal": {"nodes": 4, "limit": 16}}
    corr = next(e for e in sw["submissions"] if e["role"] == "sweeps-correctness")
    (run / rr.SWEEPS_MANIFEST).write_text(json.dumps(sw))
    bench.qos = "normal|node=16|\n"
    fake_sacct(shell, f"{corr['job_id']}_[0-3%4]|s|PENDING|1|72|0|0|00:00:00\n")
    shell.on(lambda a: a[0] == "scontrol", lambda a, kw: rr.Done(0, ""))
    (run / rr.STATE / "REPORT.md").parent.mkdir(exist_ok=True)
    assert rr.main(["collect", "--run", str(run)]) == 0
    raised = shell.called(["scontrol", "update"])
    assert raised == [["scontrol", "update", f"JobId={corr['job_id']}",
                       "ArrayTaskThrottle=15"]]  # 16 less one kept free; the suites are done
    m = json.loads((run / "RUN.json").read_text())
    assert any("the other track's arrays may hold more nodes now" in e["what"]
               for e in m["events"])


def test_models_too_long_for_the_timing_config_go_long_and_never_drop_out(tmp_path, shell):
    repo, bench = planning_world(tmp_path, shell)
    bench.units = {U.format(1): (1.0, 0.5), SLOW: (30.0, 2.0), U.format(8): (40.0, 20.0)}
    home = tmp_path / "home"
    assert rr.main(launch_args(repo, make_configs(tmp_path), home)) == 0
    m = json.loads((home / "run-bngsim-0.19.0" / "RUN.json").read_text())
    # No own model fits the 10 h timing config: they all go to the long one at once.
    long = next(s for s in bench.submits if not s["dry"] and "long" in s["config"])
    assert long["config"] == "own-" + rr.TIMING_LONG_CONFIG
    assert sorted(long["patterns"]) == sorted([SLOW, U.format(8)])
    # The 60 h one fits no allocation: said so, not dropped.
    assert [c["units"] for c in m["cannot_fit"]] == [[[U.format(8)]]]
    assert [e["role"] for e in m["submissions"]][-1] == "collect-own"


def test_a_resumed_round_sends_what_was_left_to_the_long_timing_config(tmp_path, shell):
    repo, bench = planning_world(tmp_path, shell)
    home, configs = tmp_path / "home", make_configs(tmp_path)
    assert rr.main(launch_args(repo, configs, home)) == 0
    run = home / "run-bngsim-0.19.0"
    m = json.loads((run / "RUN.json").read_text())
    corr, own = m["submissions"][0], m["submissions"][1]
    # Round 1: U2 cut in the spread array, U3 cut in its own task.
    (run / corr["dir"] / "logs" / "7001_0.out").write_text(
        f"[2/2] CUT (deadline) {U.format(2)}correctness -- last: ...\n")
    (run / own["dir"] / "logs" / "7002_0.out").write_text(
        f"[1/2] CUT (deadline) {U.format(3)}correctness -- last: ...\n")
    bench.units = {U.format(2): (2.0, 1.0), U.format(3): (7.0, 1.0)}
    fake_sacct(shell, "7001_0|c|COMPLETED|1|72|36000|0|00:00:00\n")
    assert rr.main(launch_args(repo, configs, home, "--resume")) == 0
    m = json.loads((run / "RUN.json").read_text())
    r2 = [s for s in bench.submits if not s["dry"]][-1]
    assert r2["config"] == "own-" + rr.TIMING_LONG_CONFIG
    assert sorted(r2["patterns"]) == [U.format(2), U.format(3)]
    why = {e["job"]: e["why"] for e in m["sent_long"]}
    assert why[U.format(3) + "correctness"].startswith("cut at the deadline in round 1 (own")
    assert {e["unit"] for e in m["own_node"] if e["round"] == 2} == {U.format(2), U.format(3)}


def test_a_split_model_keeps_its_parts_in_the_spread_array(tmp_path, shell):
    repo, bench = planning_world(tmp_path, shell)
    bench.split = {U.format(3)}
    home = tmp_path / "home"
    assert rr.main(launch_args(repo, make_configs(tmp_path), home)) == 0
    corr = [s for s in bench.submits if not s["dry"]][0]
    assert U.format(3) + "correctness" in corr["patterns"]
    m = json.loads((home / "run-bngsim-0.19.0" / "RUN.json").read_text())
    assert U.format(3) not in {e["unit"] for e in m["own_node"]}


def test_the_hand_over_raises_from_the_worktrees_configs_and_does_not_wait_for_own_models(
        tmp_path, shell):
    run, bench = launch_both(tmp_path, shell)
    # What a real sweeps launch writes: its copies throttled to its share, 4.
    rr.write_node_limits(run, run / "sweeps-run", rr.CONFIGS, {"normal": {"nodes": 4}},
                         writer="test")
    sw = json.loads((run / rr.SWEEPS_MANIFEST).read_text())
    sw["nodes"] = {"normal": {"nodes": 4, "limit": 16}}
    corr = next(e for e in sw["submissions"] if e["role"] == "sweeps-correctness")
    (run / rr.SWEEPS_MANIFEST).write_text(json.dumps(sw))
    m = json.loads((run / "RUN.json").read_text())
    m["submissions"].append({"role": "own-long", "round": 1, "job_id": "6990", "tasks": 1})
    (run / "RUN.json").write_text(json.dumps(m))
    bench.qos = "normal|node=16|\n"
    fake_sacct(shell, f"{corr['job_id']}_[0-3%4]|s|PENDING|1|72|0|0|00:00:00\n"
                      "6990_0|o|RUNNING|1|72|3600|0|00:00:00\n")
    shell.on(lambda a: a[0] == "scontrol", lambda a, kw: rr.Done(0, ""))
    assert rr.main(["collect", "--run", str(run)]) == 0
    assert shell.called(["scontrol", "update"]) == [
        ["scontrol", "update", f"JobId={corr['job_id']}", "ArrayTaskThrottle=15"]]


# --- what a run cost (Slurm accounting) ------------------------------------------------


def test_sacct_cpu_times_are_read_in_every_form():
    assert rr.cpu_seconds("3-01:45:47") == 3 * 86400 + 3600 + 45 * 60 + 47
    assert rr.cpu_seconds("01:02:03") == 3723
    assert rr.cpu_seconds("02:03.500") == 123.5
    assert rr.cpu_seconds("00:00:00") == 0 and rr.cpu_seconds("") == 0
    assert rr.cpu_seconds("INVALID") == 0


def test_a_tasks_cost_is_shared_by_its_jobs_wall_times(tmp_path, shell):
    """Two suites' jobs in one correctness task (one cut at the deadline, one in two
    parts), a timing task, a chain job, and a task still running."""
    run = tmp_path / "run"
    for d in ("slurm/c/logs", "slurm/t/logs", "problems"):
        (run / d).mkdir(parents=True)
    (run / "problems" / "m1.yaml").write_text("id: m1\nsuites:\n  ode-net: 1\n")
    (run / "problems" / "m2.yaml").write_text("id: m2\nsuites:\n  ssa-net: 2\n  ode-net: 3\n")
    (run / "src" / "bench").mkdir(parents=True)
    (run / "src" / "bench" / "specs.py").write_text(SPECS)
    s1, s2 = "ssa/m2/bngsim-vs-run_network/auto/correctness", C.format(1)
    (run / "slurm" / "c" / "logs" / "7001_0.out").write_text(
        "model name\t: X\ndeadline 2026-12-05T04:53:21 (margin 300 s)\n"
        f"[1/3] PART_STORED      {s1}#bngsim (600.0s)\n"
        f"[2/3] PASS             {s1} (600.0s)\n"
        f"[3/3] CUT (deadline) {s2} -- last: [ode 01:54:30] roadrunner: start\n"
        "ran 2 jobs: PASS 1, PART_STORED 1\n")
    (run / "slurm" / "t" / "logs" / "7003_0.out").write_text(
        f"[1/1] PASS             {T.format(1)} (50.0s)\n")
    manifest = {"submissions": [
        {"role": "correctness", "job_id": "7001", "dir": "slurm/c"},
        {"role": "chain", "job_id": "7002"},
        {"role": "timing-long", "job_id": "7003", "dir": "slurm/t"}]}
    fake_sacct(shell, "7001_0|c|COMPLETED|1|72|3600|259200|00:00:00\n"
                      "7001_0.batch|batch|COMPLETED|1|72|3600|259200|06:00:00\n"
                      "7001_1|c|RUNNING|1|72|1800|129600|00:00:00\n"
                      "7001_[2-3%2]|c|PENDING|1|72|0|0|00:00:00\n"
                      "7002|chain|COMPLETED|1|72|60|4320|00:00:00\n"
                      "7003_0|t|COMPLETED|1|72|7200|518400|00:00:00\n"
                      "7003_0.batch|batch|COMPLETED|1|72|7200|518400|01:00:00\n")
    cost = rr.track_cost(manifest, run, rr.suite_groups(run), by="suites")
    assert shell.called(["sacct"])[-1][-1] == "7001,7002,7003"
    assert cost["total"] == {"node_hours": 3.02, "cpu_hours_allocated": 217.2,
                             "cpu_hours_used": 7.0, "allocations": 3}
    assert cost["phases"]["correctness"]["allocations"] == 1
    assert cost["phases"]["timing"] == {"node_hours": 2.0, "cpu_hours_allocated": 144.0,
                                        "cpu_hours_used": 1.0, "allocations": 1}
    assert cost["active"] == ["7001_1", "7001_[2-3%2]"]  # a pending array's tasks too
    assert cost["active_so_far"]["node_hours"] == 0.5 and cost["not_in_sacct"] == []
    # The correctness task: s1 (ssa-net, 1200 s) and s2 (ode-net, cut: the task's 3600 s),
    # so ssa-net holds 1/4 of it and ode-net 3/4; m2's problem is in ode-net too, but s1
    # is an ssa job. The timing task is all ode-net's; the chain job the driver's.
    by = cost["suites"]
    assert by["ssa-net"] == {"node_hours": 0.25, "cpu_hours_allocated": 18.0,
                             "cpu_hours_used": 1.5}
    assert by["ode-net"] == {"node_hours": 2.75, "cpu_hours_allocated": 198.0,
                             "cpu_hours_used": 5.5}
    assert by[rr.DRIVER_JOBS]["cpu_hours_allocated"] == 1.2
    lines = rr.cost_lines(cost, "suites")
    assert cost["active"] == ["7001_1", "7001_[2-3%2]"] or cost["active"] == ["7001_1"]
    assert lines[-1] == "not counted: 3 allocations that have not ended (0.50 node-h held so far)"
    assert any(ln.startswith("correctness") and ln.endswith("8.3%") for ln in lines)


def test_status_shows_the_cost_and_records_it_once_every_job_has_ended(tmp_path, shell, capsys):
    repo = make_repo(tmp_path, pin="0.19.0")
    FakeBench(shell, tasks={"correctness": [[C.format(1)]]})
    home = tmp_path / "home"
    assert rr.main(launch_args(repo, make_configs(tmp_path), home)) == 0
    run = home / "run-bngsim-0.19.0"
    shell.on(lambda a: a[0] == "squeue", lambda a, kw: rr.Done(0, ""))
    fake_sacct(shell, COSTS.replace("7002|bngsim-0.19.0-chain|COMPLETED", "7002|chain|RUNNING"))
    assert rr.main(["status", "0.19.0", "--home", str(home), "--plan", "none"]) == 0
    out = capsys.readouterr().out
    assert "cost of the suites (sacct" in out and "recorded in" not in out
    assert "not counted: 1 allocations that have not ended" in out
    assert "cost" not in json.loads((run / "RUN.json").read_text())  # a job still runs
    shell.handlers.insert(0, (lambda a: a[0] == "sacct", lambda a, kw: rr.Done(0, COSTS)))
    assert rr.main(["status", "0.19.0", "--home", str(home), "--plan", "none"]) == 0
    out = capsys.readouterr().out
    assert "recorded in RUN.json" in out
    assert json.loads((run / "RUN.json").read_text())["cost"]["total"]["cpu_hours_used"] == 10.01
    # A failed sacct says so, and status goes on.
    shell.handlers.insert(0, (lambda a: a[0] == "sacct", lambda a, kw: rr.Done(1, "", "down")))
    assert rr.main(["status", "0.19.0", "--home", str(home), "--plan", "none"]) == 0
    assert "cost of the suites: not read (sacct failed (1)" in capsys.readouterr().out


def test_publish_lists_what_a_half_that_published_nothing_left_out(tmp_path, shell):
    """No sweep publishes, so the sweeps' own commit, which lists them, is never made:
    the pull request body lists them, so the autopilot stops on them."""
    run, bench = launch_both(tmp_path, shell)
    bench.sweep_plan = PLAN
    fake_publishers(shell, broken=("structure-biomodels", "rr-sbml"))
    home = tmp_path / "home"
    assert rr.main(["publish", "0.19.0", "--home", str(home), "--here"]) == 0
    body = (run / rr.STATE / "PUBLISH-PR.md").read_text().splitlines()
    assert body.count(rr.LEFT_OUT_HEAD) == 2  # the suites' list, then the sweeps'
    tail = body[len(body) - 1 - body[::-1].index(rr.LEFT_OUT_HEAD):]
    assert {ln.split(": ", 1)[0] for ln in tail[1:]} == {
        "- structure-biomodels", "- rr-sbml", "- rm-nfsim"}


def test_publish_puts_each_sweeps_share_of_the_cost_in_its_provenance(tmp_path, shell):
    run, bench = launch_both(tmp_path, shell)
    bench.sweep_plan = PLAN
    fake_publishers(shell)
    sw = json.loads((run / rr.SWEEPS_MANIFEST).read_text())
    corr = next(e for e in sw["submissions"] if e["role"] == "sweeps-correctness")
    (run / corr["dir"] / "logs").mkdir(parents=True, exist_ok=True)
    (run / corr["dir"] / "logs" / f"{corr['job_id']}_0.out").write_text(
        "[1/2] PASS             rr-sbml/m1/bngsim-vs-roadrunner/auto/correctness (30.0s)\n"
        "[2/2] PASS             rm-nfsim/m1/nf-exact-vs-nf-reject/auto/correctness (90.0s)\n")
    jid = corr["job_id"]
    chain = next(e for e in sw["submissions"] if e["role"] == "chain")["job_id"]
    shell.handlers.insert(0, (lambda a: a[0] == "sacct" and jid in a[-1], lambda a, kw: rr.Done(
        0, f"{jid}_0|s|COMPLETED|1|72|3600|259200|00:00:00\n"
           f"{jid}_0.batch|batch|COMPLETED|1|72|3600|259200|04:00:00\n"
           f"{chain}|chain|COMPLETED|1|72|0|0|00:00:00\n")))
    assert rr.main(["publish", "0.19.0", "--home", str(tmp_path / "home"), "--here"]) == 0
    pub = tmp_path / "home" / "publish-bngsim-0.19.0"
    prov = json.loads((pub / "published" / "sweeps" / "rr-sbml" / "bngsim-0.19.0-abc"
                       / "provenance.json").read_text())
    cost = prov["release_run_cost"]
    assert cost["this_sweep"] == {"node_hours": 0.25, "cpu_hours_allocated": 18.0,
                                  "cpu_hours_used": 1.0}  # 30 s of the task's 120 s
    assert cost["all_sweeps"]["total"]["cpu_hours_used"] == 4.0
    assert prov["rows"] == 2  # what bench sweep publish wrote is kept
    assert json.loads((run / rr.SWEEPS_MANIFEST).read_text())["cost"]["sweeps"]["rm-nfsim"][
        "node_hours"] == 0.75


def test_a_cost_that_cannot_be_recorded_or_is_partial_is_said_not_recorded(tmp_path, shell,
                                                                          capsys):
    repo = make_repo(tmp_path, pin="0.19.0")
    FakeBench(shell, tasks={"correctness": [[C.format(1)]]})
    home = tmp_path / "home"
    assert rr.main(launch_args(repo, make_configs(tmp_path), home)) == 0
    run = home / "run-bngsim-0.19.0"
    shell.on(lambda a: a[0] == "squeue", lambda a, kw: rr.Done(0, ""))
    # sacct knows only the correctness task, not the chain job: nothing is recorded.
    fake_sacct(shell, COSTS.split("7002|")[0])
    assert rr.main(["status", "0.19.0", "--home", str(home), "--plan", "none"]) == 0
    assert "jobs sacct has no record of: 7002" in capsys.readouterr().out
    assert "cost" not in json.loads((run / "RUN.json").read_text())
    # A run worktree that cannot be written: status says so and goes on.
    shell.handlers.insert(0, (lambda a: a[0] == "sacct", lambda a, kw: rr.Done(0, COSTS)))
    run.chmod(0o555)
    try:
        assert rr.main(["status", "0.19.0", "--home", str(home), "--plan", "none"]) == 0
    finally:
        run.chmod(0o755)
    assert "the cost is not recorded in RUN.json" in capsys.readouterr().out
    assert rr.main(["status", "0.19.0", "--home", str(home), "--plan", "none"]) == 0
    assert json.loads((run / "RUN.json").read_text())["cost"]["total"]["allocations"] == 2
    # A later read that counts fewer allocations (sacct forgot some) does not replace it.
    m = json.loads((run / "RUN.json").read_text())
    cost = {**m["cost"], "total": {**m["cost"]["total"], "allocations": 1}}
    assert not rr.record_cost(run / "RUN.json", cost)


def test_a_job_cut_in_a_timing_task_ran_from_when_the_jobs_before_it_ended(tmp_path):
    log = tmp_path / "7003_0.out"
    log.write_text(f"[1/3] PASS             {T.format(1)} (5000.0s)\n"
                   f"[2/3] PASS             {T.format(2)} (3000.0s)\n"
                   f"[3/3] CUT (deadline) {T.format(3)} -- last: ...\n")
    assert rr.job_walls(log, 10000, serial=True)[T.format(3)] == 2000
    assert rr.job_walls(log, 10000)[T.format(3)] == 10000  # side by side: from the start


# --- go and launch: the right pull request, and no job that drops out or runs twice ----


def test_go_never_takes_a_forks_pull_request_or_a_closed_one_whose_branch_is_gone(
        tmp_path, go_world, shell, capsys):
    repo, bare, bench, gh = go_world
    fork = {"number": 69, "state": "OPEN", "headRefOid": "f" * 40, "isCrossRepository": True,
            "url": "https://github.com/lanl/bngsim-benchmarks/pull/69"}
    closed = {"number": 83, "state": "CLOSED", "headRefOid": "c" * 40,
              "isCrossRepository": False,
              "url": "https://github.com/lanl/bngsim-benchmarks/pull/83"}
    gh.others = [fork, closed]
    # A fork's open PR from a branch of the same name, and a closed PR of ours whose
    # branch was deleted: go bumps and opens its own, merges that one, and launches.
    assert rr.main(go_args(repo, tmp_path, "--merge-on-green")) == 0
    assert [c for c in shell.calls if c[:3] == ["gh", "pr", "create"]]
    assert gh.pr["state"] == "MERGED" and fork["state"] == "OPEN"
    assert all(m[3] == "90" for m in gh.merges)
    assert (tmp_path / "home" / "run-bngsim-0.19.0" / "RUN.json").exists()


def test_a_closed_pull_request_stops_go_only_while_the_bump_is_at_its_head(tmp_path, go_world,
                                                                          shell, capsys):
    repo, bare, bench, gh = go_world
    assert rr.main(go_args(repo, tmp_path)) == 0  # bump, push, PR
    gh.pr["state"] = "CLOSED"
    assert rr.main(go_args(repo, tmp_path)) == rr.ERROR
    assert "was closed without being merged" in capsys.readouterr().err
    # As the message says: the worktree and the branch go, here and on origin. GitHub
    # still lists the closed PR under the branch's name; it no longer stops go.
    wt = tmp_path / "home" / "bump-bngsim-0.19.0"
    subprocess.run(["git", "-C", str(repo), "worktree", "remove", "--force", str(wt)], check=True)
    subprocess.run(["git", "-C", str(repo), "branch", "-q", "-D", "bump-bngsim-0.19.0"], check=True)
    subprocess.run(["git", "-C", str(bare), "branch", "-q", "-D", "bump-bngsim-0.19.0"], check=True)
    gh.others, gh.pr = [gh.pr], None
    assert rr.main(go_args(repo, tmp_path)) == 0
    assert gh.pr["state"] == "OPEN" and wt.is_dir()
    assert "go: stopped at the pull request" in capsys.readouterr().out


def test_find_pr_reads_only_this_repositorys_branch(shell):
    prs = [{"number": 69, "state": "MERGED", "headRefOid": "a", "isCrossRepository": True},
           {"number": 83, "state": "CLOSED", "headRefOid": "b", "isCrossRepository": False},
           {"number": 12, "state": "MERGED", "headRefOid": "c", "isCrossRepository": False}]
    shell.on(lambda a: a[:3] == ["gh", "pr", "list"], lambda a, kw: rr.Done(0, json.dumps(prs)))
    assert rr.find_pr("bump-bngsim-0.18.0")["number"] == 12
    assert rr.find_pr("bump-bngsim-0.18.0", "b")["number"] == 83  # the bump is at its head
    assert "isCrossRepository" in shell.calls[-1][shell.calls[-1].index("--json") + 1]


def test_go_merges_only_the_head_whose_checks_passed(tmp_path, go_world, shell, capsys):
    repo, bare, bench, gh = go_world
    ok = {"name": "tests", "state": "SUCCESS", "bucket": "pass", "link": "u"}
    assert rr.main(go_args(repo, tmp_path)) == 0  # bump, push, PR
    first = gh.pr["headRefOid"]
    # A reviewer pushes to the PR between go's two green looks.
    other = tmp_path / "reviewer"
    subprocess.run(["git", "clone", "-q", "-b", "bump-bngsim-0.19.0", str(bare), str(other)],
                   check=True)

    def push(look):
        if look == 1:
            subprocess.run(["git", "-C", str(other), "commit", "-q", "--allow-empty", "-m", "r"],
                           check=True)
            subprocess.run(["git", "-C", str(other), "push", "-q", "origin", "HEAD"], check=True)
    gh.on_look, gh.checks, gh.looks = push, [[ok]], 0
    assert rr.main(go_args(repo, tmp_path, "--merge-on-green")) == 0
    new = gh.pr["headRefOid"]
    assert new != first and gh.pr["state"] == "MERGED"
    # Two looks at the first head would have been "green twice"; the push resets it.
    assert gh.looks == 4 and gh.merges[-1][-2:] == ["--match-head-commit", new]


def test_checks_that_were_all_skipped_are_not_a_pass(monkeypatch, shell):
    skipped = [{"name": "a", "bucket": "skipping"}]
    monkeypatch.setattr(rr, "pr_checks", lambda n: skipped)
    monkeypatch.setattr(rr, "pr_head_commit", lambda n: "abc")
    clock = iter(range(0, 10_000, 600))
    # Two steady looks at one head, every check skipped: nothing ran, so go stops.
    assert rr.wait_for_checks(1, timeout=3600, sleep=lambda s: None,
                              clock=lambda: next(clock)) == ("skipped", skipped, "abc")
    # Each look reads the head before and after the checks. A head that moves, during a
    # look or between two, gives no two green looks at one head.
    heads = iter(["a", "b", "c", "c", "d", "d", "d", "d"])
    monkeypatch.setattr(rr, "pr_checks", lambda n: [{"name": "a", "bucket": "pass"}])
    monkeypatch.setattr(rr, "pr_head_commit", lambda n: next(heads))
    assert rr.wait_for_checks(1, poll=0, sleep=lambda s: None) == (
        "pass", [{"name": "a", "bucket": "pass"}], "d")


def test_go_stops_when_github_does_not_show_its_push(tmp_path, go_world, shell, monkeypatch,
                                                     capsys):
    repo, bare, bench, gh = go_world
    assert rr.main(go_args(repo, tmp_path)) == 0  # bump, push, PR
    wt = tmp_path / "home" / "bump-bngsim-0.19.0"
    subprocess.run(["git", "-C", str(wt), "commit", "-q", "--allow-empty", "-m", "fix"],
                   check=True)
    stale = dict(gh.pr)
    monkeypatch.setattr(rr, "wait_for_head", lambda branch, sha: stale)
    assert rr.main(go_args(repo, tmp_path, "--merge-on-green")) == rr.ERROR
    assert "still shows" in capsys.readouterr().err and gh.merges == []


def test_a_unit_too_long_for_the_long_config_is_recorded_by_name(tmp_path, shell):
    repo = make_repo(tmp_path, pin="0.19.0")
    configs = make_configs(tmp_path)
    huge = C.format(9)
    bench = FakeBench(shell, tasks={"correctness": [[C.format(1)]]},
                      long={"correctness": [[huge]]})
    bench.too_long_everywhere = {"correctness": [huge]}
    assert rr.main(launch_args(repo, configs, tmp_path / "home")) == 0
    run = tmp_path / "home" / "run-bngsim-0.19.0"
    m = json.loads((run / "RUN.json").read_text())
    assert [s["role"] for s in m["submissions"]] == ["correctness", "correctness-long", "chain"]
    assert m["submissions"][1]["nothing"] and m["submissions"][1]["too_long"] == 1
    why = f"longer than one allocation of {rr.CORRECTNESS_LONG_CONFIG}"
    assert m["cannot_fit"] == [{"role": "correctness", "round": 1, "units": [[huge]],
                                "why": why}]
    # A round in which that unit is all that is left: it is recorded again, not dropped.
    bench.tasks = {"correctness": []}
    fake_sacct(shell, "7001_0|bngsim-corr|COMPLETED|0:0|01:00:00\n")
    assert rr.main(launch_args(repo, configs, tmp_path / "home", "--resume")) == 0
    m = json.loads((run / "RUN.json").read_text())
    assert [c["units"] for c in m["cannot_fit"] if c["round"] == 2] == [[[huge]]]
    report = rr.report_markdown({**{k: [] for k in (
        "needs_human", "bngsim_wrong", "bngsim_declines", "new_reference_failures", "timeouts",
        "slurm", "logs")}, "version": "0.19.0", "commit": "c", "generated": "g", "results": "r",
        "suites": {}, "complete": 0, "cannot_fit": m["cannot_fit"]})
    assert f"- correctness: {huge} (longer than one allocation of" in report


def test_a_failed_sacct_stops_a_resume_instead_of_running_jobs_twice(tmp_path, shell, capsys):
    repo = make_repo(tmp_path, pin="0.19.0")
    configs = make_configs(tmp_path)
    bench = FakeBench(shell, tasks={"correctness": [[C.format(1), C.format(2)]]})
    home = tmp_path / "home"
    assert rr.main(launch_args(repo, configs, home)) == 0
    shell.on(lambda a: a[0] == "sacct",
             lambda a, kw: rr.Done(1, "", "sacct: error: Problem talking to the database"))
    n = len(bench.submits)
    for extra in ((), ("--allow-running",)):
        assert rr.main(launch_args(repo, configs, home, "--resume", *extra)) == rr.ERROR
        assert "sacct failed (1)" in capsys.readouterr().err
    m = json.loads((home / "run-bngsim-0.19.0" / "RUN.json").read_text())
    assert m["round"] == 1 and len(bench.submits) == n and not m.get("sent_long")
    # status says so, rather than showing every job as ended.
    shell.on(lambda a: a[0] == "squeue", lambda a, kw: rr.Done(0, ""))
    assert rr.main(["status", "0.19.0", "--home", str(home), "--plan", "none"]) == 0
    assert "WARNING: sacct failed (1)" in capsys.readouterr().out


def test_resume_never_turns_a_dry_run_into_a_real_one(tmp_path, shell, monkeypatch, capsys):
    repo = make_repo(tmp_path, pin="0.19.0")
    configs = make_configs(tmp_path)
    FakeBench(shell, tasks={"correctness": [[C.format(1)]]})
    fake_sacct(shell)
    home = tmp_path / "home"
    assert rr.main(launch_args(repo, configs, home, "--dry-run")) == 0
    assert rr.main(launch_args(repo, configs, home, "--resume")) == rr.ERROR
    assert "holds a dry run" in capsys.readouterr().err
    assert shell.called(["sbatch", "--parsable"]) == []
    assert rr.main(launch_args(repo, configs, home, "--resume", "--dry-run")) == 0
    # Nor a real run into a dry one: that would move its round under its jobs.
    real = tmp_path / "real"
    assert rr.main(launch_args(repo, configs, real)) == 0
    assert rr.main(launch_args(repo, configs, real, "--resume", "--dry-run")) == rr.ERROR
    assert "holds a real run" in capsys.readouterr().err
    assert json.loads((real / "run-bngsim-0.19.0" / "RUN.json").read_text())["round"] == 1


def test_a_resumed_rounds_chain_submits_timing_although_sacct_fails(tmp_path, shell):
    """Which config a job goes to is all a resumed round asks sacct for once it is
    launched: a failure there must not drop the round's timing."""
    repo = make_repo(tmp_path, pin="0.19.0")
    configs = make_configs(tmp_path)
    bench = FakeBench(shell, tasks={"correctness": [[C.format(1)]], "timing": [[T.format(1)]]})
    home = tmp_path / "home"
    assert rr.main(launch_args(repo, configs, home)) == 0
    run = home / "run-bngsim-0.19.0"
    assert rr.main(["chain", "--run", str(run)]) == 0
    fake_sacct(shell, "7001_0|bngsim-corr|COMPLETED|0:0|01:00:00\n")
    assert rr.main(launch_args(repo, configs, home, "--resume")) == 0
    shell.handlers.insert(0, (lambda a: a[0] == "sacct",
                              lambda a, kw: rr.Done(1, "", "sacct: error: slurmdbd down")))
    shell.on(lambda a: a[0] == "squeue", lambda a, kw: rr.Done(0, ""))
    n = len([s for s in bench.submits if s["kind"] == "timing" and not s["dry"]])
    assert rr.main(["chain", "--run", str(run)]) == 0
    m = json.loads((run / "RUN.json").read_text())
    assert len([s for s in bench.submits if s["kind"] == "timing" and not s["dry"]]) == n + 1
    r2 = [s for s in m["submissions"] if s["round"] == 2]
    assert r2[-2]["role"].startswith("timing") and r2[-2]["job_id"] and r2[-1]["role"] == "collect"
    assert any("taken for ended" in e["what"] for e in m["events"])


def test_a_unit_too_long_is_named_by_its_own_task_ids(tmp_path, shell):
    run = rr.Run(tmp_path, manifest={"bench": "fakebench", "round": 1})
    shell.on(lambda a: a[:2] == ["fakebench", "submit"], lambda a, kw: rr.Done(
        2, "", "bench submit: 2 problems are estimated to take longer than one allocation "
               "(30 s of 0:40):\n  ode/m9/x/auto/timing\n  ode/m8/y/auto/correctness#a + "
               "ode/m8/y/auto/correctness#b\nRun them on a checked-out node with `bench "
               "run`, or pass --skip-long to submit the rest.\n"))
    assert rr.too_long_units(run, kind="timing", role="timing", config=tmp_path / "c.yaml",
                             patterns=["ode-net"]) == [
        ["ode/m9/x/auto/timing"], ["ode/m8/y/auto/correctness#a", "ode/m8/y/auto/correctness#b"]]


def test_the_bump_regenerates_the_published_index_before_its_unit_tests():
    # A new pin makes every published suite out of date, which changes the generated
    # pages; the guard test must see them as the bump commits them.
    script = rr._bump_script("scaling")
    assert script.index("bench publish --index") < script.index("pixi run --frozen test")


def test_the_bump_pins_pybnfs_bngsim_too():
    text = "pybnf==1.8.2\nbngsim==0.20.0\nlibroadrunner==2.12.0\n"
    assert rr.set_requirement_pin(text, "0.21.0") == \
        "pybnf==1.8.2\nbngsim==0.21.0\nlibroadrunner==2.12.0\n"
    with pytest.raises(rr.DriverError):
        rr.set_requirement_pin("pybnf==1.8.2\n", "0.21.0")


def test_pybnfs_bngsim_is_the_environments():
    # Launch refuses a PyBNF interpreter on another bngsim than the environment's.
    reqs = (REPO / "fitting" / "pybnf-requirements.txt").read_text()
    pin = re.search(r"^bngsim==(\S+)", reqs, re.M).group(1)
    assert pin == rr.pinned_bngsim((REPO / "pixi.toml").read_text())


def test_publish_regenerates_and_commits_the_upstream_plan(tmp_path, monkeypatch):
    pub = tmp_path / "pub"
    (pub / "tools").mkdir(parents=True)
    (pub / "upstream").mkdir()
    (pub / "tools" / "upstream_kits.py").write_text("")
    (pub / "upstream" / "PLAN.md").write_text("old\n")
    for argv in (["init", "-q"], ["add", "-A"], ["commit", "-q", "-m", "x"]):
        rr.git(pub, *argv)
    shell = FakeShell()

    def plan(argv, kw):
        (pub / "upstream" / "PLAN.md").write_text("new\n")
        return rr.Done(0, "", "")
    shell.on(lambda a: a[-2:] == [str(pub / "tools" / "upstream_kits.py"), "plan"], plan)
    monkeypatch.setattr(rr, "SHELL", shell)
    base = argparse.Namespace(python=["py"], path=tmp_path)
    rr.plan_upstream(base, pub)
    assert rr.git(pub, "log", "-1", "--format=%s") == \
        "Regenerate upstream/PLAN.md for the published results"
    assert rr.git(pub, "status", "--porcelain") == ""
    # Unchanged: nothing committed. A plan that fails is said, not fatal.
    rr.plan_upstream(base, pub)
    assert rr.git(pub, "rev-list", "--count", "HEAD") == "2"
    shell.handlers.insert(0, (lambda a: a[-1] == "plan", lambda a, kw: rr.Done(1, "", "bad")))
    rr.plan_upstream(base, pub)
    assert rr.git(pub, "rev-list", "--count", "HEAD") == "2"


# --------------------------------------------------------------------------- #
# State files are replaced in one step (#341)
# --------------------------------------------------------------------------- #
def test_write_atomic_replaces_a_longer_file_whole(tmp_path):
    # The 0.22.0 run's report.json: a shorter report written over a longer one must
    # not keep the old one's tail.
    path = tmp_path / "report.json"
    path.write_text(json.dumps({"rows": ["x" * 500] * 4}, indent=1) + "\n", encoding="utf-8")
    old = path.stat().st_ino
    rr.write_atomic(path, json.dumps({"rows": []}, indent=1) + "\n")
    assert json.loads(path.read_text(encoding="utf-8")) == {"rows": []}
    assert [p.name for p in tmp_path.iterdir()] == ["report.json"]
    # A new file renamed over the old one, never the old one rewritten in place.
    assert path.stat().st_ino != old


def test_write_atomic_leaves_the_old_file_when_the_write_fails(tmp_path, monkeypatch):
    path = tmp_path / "REPORT.md"
    path.write_text("old\n", encoding="utf-8")

    def refuse(src, dst):
        raise OSError(28, "No space left on device")

    monkeypatch.setattr(rr.os, "replace", refuse)
    with pytest.raises(OSError):
        rr.write_atomic(path, "new\n")
    assert path.read_text(encoding="utf-8") == "old\n"
    assert [p.name for p in tmp_path.iterdir()] == ["REPORT.md"]


def test_write_atomic_temp_files_are_the_writers_own(tmp_path, monkeypatch):
    # Two writers of one file (a job's collect and a person's `report`, on two nodes)
    # never write into the same temporary file.
    seen = []
    real = rr.os.replace

    def spy(src, dst):
        seen.append(Path(src).name)
        real(src, dst)

    monkeypatch.setattr(rr.os, "replace", spy)
    path = tmp_path / "RUN.json"
    rr.write_atomic(path, "{}\n")
    monkeypatch.setattr(rr.os, "getpid", lambda: 4242)
    monkeypatch.setattr(rr.socket, "gethostname", lambda: "cn338")
    rr.write_atomic(path, "{}\n")
    assert seen[0] != seen[1]
    assert seen[1] == ".RUN.json.cn338.4242.tmp"


def test_the_manifest_and_the_report_go_through_write_atomic(tmp_path, monkeypatch):
    # The call sites of #341: RUN.json, report.json and REPORT.md, which jobs, ticks and
    # people on other nodes read.
    from types import SimpleNamespace

    seen = []
    real = rr.write_atomic

    def spy(path, text):
        seen.append(Path(path).name)
        real(path, text)

    monkeypatch.setattr(rr, "write_atomic", spy)
    monkeypatch.setattr(rr, "build_report", lambda run: {"suites": {}})
    monkeypatch.setattr(rr, "report_markdown", lambda rep: "# report\n")
    run = SimpleNamespace(path=tmp_path, state=tmp_path / "release-run",
                          manifest={"version": "0.0.0"})
    rr.Run.save(run)
    rr.write_report(run)
    assert seen == ["RUN.json", "report.json", "REPORT.md"]
    assert json.loads((tmp_path / "release-run" / "report.json").read_text()) == {"suites": {}}
