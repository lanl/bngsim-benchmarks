"""tools/sweeps_run.py, the sweeps' run driver, with sbatch and bench faked: each test
answers the commands the driver runs instead of running them."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml
from conftest import REPO

_spec = importlib.util.spec_from_file_location("sweeps_run", REPO / "tools" / "sweeps_run.py")
sr = importlib.util.module_from_spec(_spec)
sys.modules["sweeps_run"] = sr
_spec.loader.exec_module(sr)
rr = sr.rr

CORR = {"time_limit": "10:00:00", "cpus_per_task": 36, "partition": "any-nodes", "qos": "normal",
        "setup": ["export PATH=$HOME/.pixi/bin:$PATH"]}
TIMING = {**CORR, "cpus_per_task": 24, "node_type": "CPU X | x86_64 | Linux"}
NAMES = ["rr-sbml", "structure-biomodels", "rm-nfsim"]


def test_release_sweep_names_falls_back_to_a_harness_without_the_flag(monkeypatch):
    calls = []

    class OldHarness:
        def run(self, argv, **kw):
            calls.append(argv)
            if "--release" in argv:
                return rr.Done(2, "", "no such option: --release")
            return rr.Done(0, "rr-sbml\nstructure-biomodels\n")

    monkeypatch.setattr(rr, "SHELL", OldHarness())
    assert sr.sweep_names(REPO, ["fakebench"]) == ["structure-biomodels", "rr-sbml"]
    assert calls[0][-1] == "--release" and calls[1][-1] == "--names"


class Fake:
    """bench (``fakebench``) and sbatch: ``bench sweep submit`` packs ``tasks[kind]``
    and sets ``long[kind]`` aside for a config that is not long."""

    def __init__(self, monkeypatch, *, tasks, long=None):
        self.tasks, self.long = tasks, long or {}
        self.too_long_everywhere: dict = {}  # kind -> job ids too long for a long config too
        self.gather_rc = 0
        self.calls: list[list[str]] = []
        self.submits: list[dict] = []
        self.next_id = 7000
        self.answers: dict[str, str] = {}
        monkeypatch.setattr(rr, "SHELL", self)
        monkeypatch.delenv("SLURM_JOB_ID", raising=False)

    def run(self, argv, **kw):
        argv = [str(a) for a in argv]
        self.calls.append(argv)
        if argv[0] == "sbatch":
            if "--test-only" in argv:
                return rr.Done(0, "", "sbatch: Job 1 to start at 2026-12-06T01:00:00\n")
            self.next_id += 1
            return rr.Done(0, f"{self.next_id}\n")
        if argv[0] == "git":
            return rr.Shell().run(argv, **kw)
        if argv[0] in ("sacctmgr", "squeue", "sacct"):  # no limits, nothing else running
            key = "squeue -j" if argv[0] == "squeue" and "-j" in argv else argv[0]
            return rr.Done(0, self.answers.get(key, ""))
        assert argv[:2] == ["fakebench", "sweep"], argv
        sub = argv[2]
        if sub == "list":
            return rr.Done(0, "\n".join(NAMES) + "\n", "WARN something on stderr\n")
        if sub == "gather" and self.gather_rc:
            return rr.Done(self.gather_rc, "",
                           "Traceback (most recent call last):\nKeyError: 'x'\n")
        if sub != "submit":
            return rr.Done(0, f"{sub} done\n")
        opts, names, i = {}, [], 3
        while i < len(argv):
            if argv[i] in ("--dry-run", "--skip-long", "--assume-pass"):
                opts[argv[i]] = True
                i += 1
            elif argv[i].startswith("--"):
                opts[argv[i]] = argv[i + 1]
                i += 2
            else:
                names.append(argv[i])
                i += 1
        kind, config = opts["--kind"], Path(opts["--config"]).name
        tasks, long_units = list(self.tasks.get(kind, [])), list(self.long.get(kind, []))
        worst = set(self.too_long_everywhere.get(kind, []))
        ids = Path(opts["--jobs-from"]).read_text().split() if "--jobs-from" in opts else None
        if "long" in config:  # what was too long for the normal config, less the worst
            units = [[i] for i in ids] if ids is not None else long_units
            tasks = [[t for u in units for t in u if t not in worst]]
            long_units = [u for u in units if any(t in worst for t in u)]
        elif ids is not None:
            tasks, long_units = [ids], []
        tasks = [t for t in tasks if t]
        if long_units and "--skip-long" not in opts:  # as bench sweep submit refuses them
            return rr.Done(2, "", f"bench sweep submit: {len(long_units)} problems are estimated "
                                  "to take longer than one allocation (1 s of 10:00:00):\n"
                           + "".join(f"  {u[0]}\n" for u in long_units)
                           + "Run them on a checked-out node with `bench run`, or pass "
                             "--skip-long to submit the rest.\n")
        self.submits.append({"kind": kind, "config": config, "names": names,
                             "dry": "--dry-run" in opts, "results": opts.get("--results"),
                             "sample": opts.get("--sample"), "ids": ids,
                             "estimates": opts.get("--estimates")})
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
        cfg_file = Path(opts["--config"])
        (out / "plan.json").write_text(json.dumps({
            "config": (yaml.safe_load(cfg_file.read_text()) if cfg_file.is_file()
                       else TIMING if kind == "timing" else CORR),
            "tasks": [{"index": i, "est_seconds": 3600.0, "jobs": t} for i, t in enumerate(tasks)],
            "capacity_seconds": 35400.0, "long": long_units,
            "long_seconds": [36000.0] * len(long_units)}))
        text = f"{sum(map(len, tasks))} jobs in {len(tasks)} array tasks\nwrote {out}\n"
        if "--dry-run" not in opts:
            self.next_id += 1
            text += f"submitted Slurm job {self.next_id}; logs in {out / 'logs'}\n"
        return rr.Done(0, text)

    def called(self, prefix):
        return [c for c in self.calls if c[:len(prefix)] == prefix]


def release_worktree(tmp_path: Path, version="0.19.0") -> Path:
    """A release run's worktree, as release_run.py launch leaves it: a checkout (here a
    repository of its own) at the commit its RUN.json names."""
    run = tmp_path / "home" / f"run-bngsim-{version}"
    run.mkdir(parents=True)
    git = ["git", "-C", str(run), "-c", "user.name=t", "-c", "user.email=t@x"]
    subprocess.run([*git, "init", "-q"], check=True)
    subprocess.run([*git, "commit", "-q", "--allow-empty", "-m", "run"], check=True)
    commit = subprocess.run([*git, "rev-parse", "HEAD"], capture_output=True, text=True,
                            check=True).stdout.strip()
    (run / rr.MANIFEST).write_text(json.dumps({"version": version, "commit": commit,
                                               "bench": "fakebench", "python": "fakepython"}))
    (run / rr.CORRECTNESS_CONFIG).write_text(yaml.safe_dump(CORR))
    (run / rr.CORRECTNESS_LONG_CONFIG).write_text(yaml.safe_dump({**CORR, "qos": "long"}))
    (run / rr.TIMING_CONFIG).write_text(yaml.safe_dump(TIMING))
    (run / "tools").mkdir()  # the run's own driver, which the sweeps' chain job runs
    (run / "tools" / "sweeps_run.py").write_text(f"NODE_PLAN = {sr.NODE_PLAN}\n"
                                                 f"ROUND_PIN = {sr.ROUND_PIN}\n")
    return run


def launch(tmp_path, *extra):
    return sr.main(["launch", "0.19.0", "--home", str(tmp_path / "home"), "--here",
                    "--no-mail", *extra])


def test_launch_joins_the_release_run_and_chains_timing_after_correctness(tmp_path,
                                                                          monkeypatch):
    run = release_worktree(tmp_path)
    fake = Fake(monkeypatch, tasks={"correctness": [["a/c", "b/c"], ["c/c"]]},
                long={"correctness": [["z/c"]]})
    assert launch(tmp_path) == 0
    m = json.loads((run / sr.MANIFEST).read_text())
    assert m["joined_release_run"] and m["bench"] == "fakebench"
    assert m["commit"] == json.loads((run / rr.MANIFEST).read_text())["commit"]
    # Structure first, so every other sweep's rows find it; then the rest in order.
    assert m["sweeps"] == ["structure-biomodels", "rr-sbml", "rm-nfsim"]
    assert fake.called(["fakebench", "sweep", "fetch"])
    plan, normal, long = fake.submits
    assert plan["dry"] and not normal["dry"] and normal["kind"] == "correctness"
    assert normal["names"] == m["sweeps"] and normal["results"] == str(run / sr.RESULTS)
    assert long["config"] == rr.CORRECTNESS_LONG_CONFIG
    roles = [(s["role"], s["job_id"]) for s in m["submissions"]]
    assert roles == [("sweeps-correctness", "7001"), ("sweeps-correctness-long", "7002"),
                     ("chain", "7003")]
    chain = fake.called(["sbatch", "--parsable"])[-1]
    assert chain[2] == "--dependency=afterany:7001:7002"
    script = run / m["submissions"][-1]["script"]
    assert f"fakepython tools/sweeps_run.py chain --run {run}" in script.read_text()
    assert "# Written by tools/sweeps_run.py" in script.read_text()
    assert subprocess.run(["bash", "-n", str(script)]).returncode == 0
    # The release run's own manifest is the release driver's, untouched.
    assert json.loads((run / rr.MANIFEST).read_text())["bench"] == "fakebench"
    assert launch(tmp_path) == sr.ERROR  # a second launch refuses
    assert launch(tmp_path, "--resume") == 0
    assert json.loads((run / sr.MANIFEST).read_text())["round"] == 2


def test_chain_submits_timing_then_collect_and_collect_writes_the_report(tmp_path,
                                                                         monkeypatch):
    run = release_worktree(tmp_path)
    fake = Fake(monkeypatch, tasks={"correctness": [["a/c"]], "timing": [["a/t"]]})
    assert launch(tmp_path, "--sweeps", "rr-sbml", "--sample", "5") == 0
    assert sr.main(["chain", "--run", str(run)]) == 0
    m = json.loads((run / sr.MANIFEST).read_text())
    assert [s["role"] for s in m["submissions"]] == ["sweeps-correctness", "chain",
                                                     "sweeps-timing", "collect"]
    timing = [s for s in fake.submits if s["kind"] == "timing" and not s["dry"]][0]
    assert timing["config"] == rr.TIMING_CONFIG and timing["sample"] == "5"
    assert fake.called(["sbatch", "--parsable"])[-1][2] == "--dependency=afterany:7003"
    (run / sr.REPORTS).mkdir(parents=True)
    (run / sr.REPORTS / "summary.md").write_text("## rr-sbml\n")
    assert sr.main(["collect", "--run", str(run)]) == 0
    report = (run / sr.STATE / "REPORT.md").read_text()
    assert "# Sweeps of bngsim 0.19.0" in report and "## rr-sbml" in report
    gather = fake.called(["fakebench", "sweep", "gather"])[-1]
    assert "--slurm-config" in gather and str(run / rr.TIMING_CONFIG) in gather


def test_a_dry_launch_submits_nothing(tmp_path, monkeypatch):
    run = release_worktree(tmp_path)
    fake = Fake(monkeypatch, tasks={"correctness": [["a/c"]]})
    monkeypatch.setenv("SLURM_JOB_ID", "555")
    assert launch(tmp_path, "--dry-run", "--test-only") == 0
    assert fake.called(["sbatch", "--parsable"]) == []
    m = json.loads((run / sr.MANIFEST).read_text())
    assert m["dry_run"] and all(s["job_id"] is None for s in m["submissions"])
    assert fake.called(["sbatch", "--test-only"])[-1][2] == "--dependency=afterany:555"


def test_without_a_release_run_the_sweeps_get_a_worktree_of_their_own(tmp_path):
    args = type("A", (), {"run": None, "home": str(tmp_path / "home")})()
    assert sr.run_path(args, "0.19.0") == (tmp_path / "home" / "sweeps-bngsim-0.19.0").resolve()
    release_worktree(tmp_path)
    assert sr.run_path(args, "0.19.0").name == "run-bngsim-0.19.0"


def test_estimate_plans_correctness_and_timing_per_sweep(tmp_path, monkeypatch, capsys):
    cfgs = tmp_path / "cfg"
    cfgs.mkdir()
    (cfgs / rr.CORRECTNESS_CONFIG).write_text(yaml.safe_dump(CORR))
    (cfgs / rr.TIMING_CONFIG).write_text(yaml.safe_dump(TIMING))
    fake = Fake(monkeypatch, tasks={"correctness": [["a/c"]], "timing": [["a/t"], ["b/t"]]})
    assert sr.main(["estimate", "--configs", str(cfgs), "--bench", "fakebench", "--sweeps",
                    "rr-sbml", "--out", str(tmp_path / "est")]) == 0
    out = capsys.readouterr().out
    assert "| rr-sbml | correctness | 1 | 1 | 1.0 |" in out
    assert "| rr-sbml | timing | 2 | 2 | 2.0 |" in out
    timing = [c for c in fake.called(["fakebench", "sweep", "submit"]) if "timing" in c][0]
    assert "--assume-pass" in timing and "--dry-run" in timing


@pytest.mark.parametrize("helper", ["Shell", "Done", "clean_env", "load_yaml", "git",
                                    "measured_seconds", "planning_estimates", "HISTORY_FACTOR",
                                    "git_show", "pinned_bngsim", "configs_in",
                                    "parse_submit", "summarize_plan", "test_only",
                                    "in_allocation", "on_node", "_version", "_slurm_states",
                                    "_array_size", "DEFAULT_BENCH", "DEFAULT_PYTHON",
                                    "MANIFEST", "TIMING_CONFIG", "TIMING_LONG_CONFIG",
                                    "CORRECTNESS_CONFIG", "CORRECTNESS_LONG_CONFIG"])
def test_the_release_drivers_helpers_it_reads_are_there(helper):
    assert hasattr(rr, helper), f"tools/release_run.py no longer has {helper}"


def test_the_report_lists_every_disagreement_and_failure_no_review_explains(tmp_path):
    rows = [{"model": "a", "outcome": "DIFF", "attribution": "unattributed", "finding": "f",
             "worst": "w"},
            {"model": "b", "outcome": "DIFF", "attribution": "attributed",
             "attributed_wrong": "roadrunner", "finding": "DIFF: roadrunner wrong"},
            {"model": "c", "outcome": "DIFF", "attribution": "unattributed",
             "reviewed_attribution": "reference"},
            {"model": "d", "outcome": "PASS"},
            {"model": "e", "outcome": "DIFF", "attribution": "attributed",
             "attributed_wrong": "bngsim", "finding": "DIFF: bngsim wrong"},
            {"model": "f", "outcome": "EXCEPTION", "finding": "EXCEPTION (bngsim: boom)"},
            {"model": "g", "outcome": "TIMEOUT", "finding": "TIMEOUT"},
            {"model": "h", "outcome": "REFERENCE_FAILED", "finding": "REFERENCE_FAILED"}]
    (tmp_path / "rr-sbml.json").write_text(json.dumps(rows))
    # The network-free sweeps name BNGsim's side by its engines; "both" includes it.
    nf = [{"model": m, "outcome": "DIFF", "attribution": "attributed", "attributed_wrong": w,
           "finding": f"DIFF: {w} wrong"} for m, w in (("n1", "nf_reject"), ("n2", "nfsim"),
                                                      ("n3", "both"))]
    (tmp_path / "bngsim-nfsim.json").write_text(json.dumps(nf))
    lines = sr.needs_a_person(tmp_path, ["rr-sbml", "rr-net", "bngsim-nfsim"])
    listed = [ln for ln in lines if ln.startswith("- ")]
    assert listed == ["- rr-sbml a: f (w)", "- rr-sbml e: DIFF: bngsim wrong",
                      "- bngsim-nfsim n3: DIFF: both wrong",
                      "- bngsim-nfsim n1: DIFF: nf_reject wrong",
                      "- bngsim-nfsim n2: DIFF: nfsim wrong", "- rr-sbml b: DIFF: roadrunner wrong",
                      "- rr-sbml f: EXCEPTION (bngsim: boom)", "- rr-sbml g: TIMEOUT"]
    text = "\n".join(lines)
    for ours in ("bngsim", "both", "nf_reject"):
        assert f"attributed to {ours} (BNGsim's side: a BNGsim bug until" in text
    for theirs in ("roadrunner", "nfsim"):
        assert f"attributed to {theirs} (confirm, then file it upstream" in text
    assert "BNGsim failed (EXCEPTION, TIMEOUT)" in text and "None." not in text
    (tmp_path / "rr-sbml.json").write_text(json.dumps([rows[2], rows[3], rows[7]]))
    assert sr.needs_a_person(tmp_path, ["rr-sbml"])[2] == "None."


def test_a_failed_gather_is_reported_not_read_as_no_disagreement(tmp_path, monkeypatch):
    run = release_worktree(tmp_path)
    fake = Fake(monkeypatch, tasks={"correctness": [["a/c"]], "timing": [["a/t"]]})
    assert launch(tmp_path) == 0
    # An earlier round's rows are still there; a failed gather must not read them.
    (run / sr.REPORTS).mkdir(parents=True)
    (run / sr.REPORTS / "rr-sbml.json").write_text("[]")
    (run / sr.REPORTS / "summary.md").write_text("## an old summary\n")
    fake.gather_rc = 1
    assert sr.main(["collect", "--run", str(run)]) == 1
    report = (run / sr.STATE / "REPORT.md").read_text()
    assert "Not known: `bench sweep gather` failed (exit 1)" in report
    assert "KeyError: 'x'" in report and "None." not in report and "an old summary" not in report


def test_launch_plans_from_earlier_sweeps_wall_times(tmp_path, monkeypatch):
    run = release_worktree(tmp_path)
    old = tmp_path / "home" / "run-bngsim-0.18.0" / "results" / "sweeps" / "rr-sbml" / "m"
    old.mkdir(parents=True)
    (old / "correctness.json").write_text(json.dumps(
        {"job_id": "rr-sbml/m/bngsim-vs-roadrunner/auto/correctness", "wall_seconds": 100.0,
         "started": "2026-12-01T00:00:00Z"}))
    fake = Fake(monkeypatch, tasks={"correctness": [["a/c"]]})
    assert launch(tmp_path, "--sweeps", "rr-sbml") == 0
    est = [s["estimates"] for s in fake.submits]
    assert est[0] and est[0] == est[1]
    data = json.loads(Path(est[0]).read_text())
    assert data["rr-sbml/m/bngsim-vs-roadrunner/auto/correctness"]["seconds"] == pytest.approx(
        rr.HISTORY_FACTOR * 100.0)


def test_launch_refuses_a_sweep_there_is_not(tmp_path, monkeypatch, capsys):
    run = release_worktree(tmp_path)
    Fake(monkeypatch, tasks={"correctness": [["a/c"]]})
    assert launch(tmp_path, "--sweeps", "rr-sbml,nosuch") == sr.ERROR
    assert "no sweep nosuch (the sweeps: structure-biomodels, rr-sbml, rm-nfsim)" in \
        capsys.readouterr().err
    assert not (run / sr.MANIFEST).exists()


def test_the_sweeps_take_what_the_release_run_leaves(tmp_path, monkeypatch):
    run = release_worktree(tmp_path)
    m = json.loads((run / rr.MANIFEST).read_text())
    m.update(nodes={"normal": {"nodes": 10}}, submissions=[{"role": "timing", "job_id": "6000"}])
    (run / rr.MANIFEST).write_text(json.dumps(m))
    fake = Fake(monkeypatch, tasks={"correctness": [["a/c"]]})
    fake.answers = {"sacctmgr": "normal|node=16|\nlong|node=8|\n",
                    "squeue": "6000_1|normal|1|RUNNING|None\n6000_2|normal|1|RUNNING|None\n"
                              "100|normal|1|RUNNING|None\n",
                    "sacct": "6000_1|bngsim-bench|RUNNING|0:0|01:00:00\n"}
    assert launch(tmp_path) == 0
    sw = json.loads((run / sr.MANIFEST).read_text())
    # The release run's two tasks are its share's, not other jobs: 16 - 1 - 1 kept free - 10.
    assert {q: e["nodes"] for q, e in sw["nodes"].items()} == {"normal": 4, "long": 7}
    cfg = yaml.safe_load((run / sr.STATE / rr.CORRECTNESS_CONFIG).read_text())
    assert cfg["max_concurrent"] == 4 and cfg["partition"] == "any-nodes"
    assert "max_concurrent" not in yaml.safe_load((run / rr.CORRECTNESS_CONFIG).read_text())
    used = [c[c.index("--config") + 1] for c in fake.called(["fakebench", "sweep", "submit"])]
    assert all(u.startswith(str(run / sr.STATE)) for u in used)
    chain = (run / sw["submissions"][-1]["script"]).read_text()
    assert "#SBATCH --qos=normal" in chain
    # Once the release run has ended, its share is not held back for it.
    fake.answers["sacct"] = "6000_1|bngsim-bench|COMPLETED|0:0|01:00:00\n"
    fake.answers["squeue"] = "100|normal|1|RUNNING|None\n"
    run2 = release_worktree(tmp_path, "0.20.0")
    m["version"] = "0.20.0"
    (run2 / rr.MANIFEST).write_text(json.dumps(m))
    assert sr.main(["launch", "0.20.0", "--home", str(tmp_path / "home"), "--here",
                    "--no-mail"]) == 0
    sw = json.loads((run2 / sr.MANIFEST).read_text())
    assert sw["nodes"]["normal"]["nodes"] == 14  # 16 - the other job - 1 kept free


def test_the_sweeps_chain_plans_their_timing_share_again(tmp_path, monkeypatch):
    run = release_worktree(tmp_path)
    m = json.loads((run / rr.MANIFEST).read_text())
    m.update(nodes={"normal": {"nodes": 10}}, submissions=[{"role": "timing", "job_id": "6000"}])
    (run / rr.MANIFEST).write_text(json.dumps(m))
    fake = Fake(monkeypatch, tasks={"correctness": [["a/c"]], "timing": [["a/t"]]})
    fake.answers = {"sacctmgr": "normal|node=16|\n", "squeue": "",
                    "sacct": "6000_1|bngsim-bench|RUNNING|0:0|01:00:00\n"}
    assert launch(tmp_path) == 0
    assert yaml.safe_load((run / sr.STATE / rr.CORRECTNESS_CONFIG).read_text())[
        "max_concurrent"] == 5  # 16 - 1 kept free - the release run's 10
    fake.answers["sacct"] = "6000_1|bngsim-bench|COMPLETED|0:0|01:00:00\n"
    assert sr.main(["chain", "--run", str(run)]) == 0
    timing = [c for c in fake.called(["fakebench", "sweep", "submit"]) if "timing" in c][-1]
    cfg = Path(timing[timing.index("--config") + 1])
    assert cfg == run / sr.STATE / rr.TIMING_CONFIG
    assert yaml.safe_load(cfg.read_text())["max_concurrent"] == 15  # the release run is done
    sw = json.loads((run / sr.MANIFEST).read_text())
    assert any("nodes at once for the sweeps' timing arrays: normal 15" in e["what"]
               for e in sw["events"])


def test_the_sweeps_read_the_runs_homes_their_launch_recorded(tmp_path, monkeypatch):
    run = release_worktree(tmp_path)
    Fake(monkeypatch, tasks={"correctness": [["a/c"]]})
    old = tmp_path / "old-home"
    (old / "run-bngsim-0.18.0" / "results" / "sweeps").mkdir(parents=True)
    monkeypatch.setattr(rr, "default_home", lambda: old)
    assert launch(tmp_path) == 0
    sw = json.loads((run / sr.MANIFEST).read_text())
    assert sw["homes"] == [str((tmp_path / "home").resolve()), str(old)]
    # The chain job's own copy cannot tell the default home; the manifest can.
    monkeypatch.setattr(rr, "default_home", lambda: tmp_path / "elsewhere")
    run_ = sr.SweepRun(run).load()
    assert (old / "run-bngsim-0.18.0" / "results" / "sweeps").resolve() in sr.history_dirs(run_)


def test_the_plan_is_read_per_sweep():
    text = ("fresh    rr-sbml/m1/bngsim-vs-roadrunner/auto/correctness  PASS\n"
            "blocked  rr-sbml/m1/bngsim-vs-roadrunner/auto/timing\n"
            "stale    rm-nfsim/m1/nf/auto/correctness  PASS\n"
            "WARN this is not a job line\n"
            "blocked 1, fresh 1, stale 1; to run: 1 jobs, roughly 0.1 h serially\n")
    got = sr.parse_plan(text)
    assert got["rr-sbml"] == {"jobs": 2, "states": {"fresh": 1, "blocked": 1}, "open": 0,
                              "complete": True}
    assert got["rm-nfsim"]["open"] == 1 and not got["rm-nfsim"]["complete"]
    assert sr.parse_plan("") == {}


def test_the_sweeps_are_not_launched_into_a_run_whose_driver_predates_their_plan(tmp_path,
                                                                                monkeypatch,
                                                                                capsys):
    run = release_worktree(tmp_path)
    (run / "tools" / "sweeps_run.py").write_text("# from before node shares\n")
    Fake(monkeypatch, tasks={"correctness": [["a/c"]]})
    assert launch(tmp_path) == sr.ERROR
    assert "predates their node plan" in capsys.readouterr().err
    assert not (run / sr.MANIFEST).exists()


def test_a_release_run_that_squeue_still_lists_is_not_counted_as_other_jobs(tmp_path,
                                                                            monkeypatch):
    run = release_worktree(tmp_path)
    m = json.loads((run / rr.MANIFEST).read_text())
    m.update(nodes={"normal": {"nodes": 6}}, submissions=[{"role": "correctness",
                                                           "job_id": "6000"}])
    (run / rr.MANIFEST).write_text(json.dumps(m))
    fake = Fake(monkeypatch, tasks={"correctness": [["a/c"]]})
    # Just submitted: not in sacct's database yet, but squeue lists its pending tasks.
    fake.answers = {"sacctmgr": "normal|node=16|\n", "sacct": "",
                    "squeue": "6000_0|normal|1|PENDING|None\n6000_1|normal|1|PENDING|None\n",
                    "squeue -j": "6000_0\n6000_1\n"}
    assert launch(tmp_path) == 0
    sw = json.loads((run / sr.MANIFEST).read_text())
    assert sw["nodes"]["normal"]["nodes"] == 9  # 16 - 1 kept free - its 6; its tasks not others
    assert sw["nodes"]["normal"]["others"] == 0


def test_a_fixed_share_can_be_planned_again(tmp_path, monkeypatch):
    run = release_worktree(tmp_path)
    fake = Fake(monkeypatch, tasks={"correctness": [["a/c"]]})
    fake.answers = {"sacctmgr": "normal|node=16|\n"}
    assert launch(tmp_path, "--nodes", "normal=3") == 0
    assert json.loads((run / sr.MANIFEST).read_text())["nodes"]["normal"]["fixed"]
    assert launch(tmp_path, "--resume") == 0
    assert json.loads((run / sr.MANIFEST).read_text())["nodes"]["normal"]["nodes"] == 3
    assert launch(tmp_path, "--resume", "--nodes", "normal=auto") == 0
    e = json.loads((run / sr.MANIFEST).read_text())["nodes"]["normal"]
    assert e["nodes"] == 15 and not e.get("fixed")
    assert launch(tmp_path.parent / tmp_path.name, "--nodes", "normal=auto") == sr.ERROR


def test_a_dry_launch_is_never_resumed_as_a_real_one(tmp_path, monkeypatch, capsys):
    run = release_worktree(tmp_path)
    fake = Fake(monkeypatch, tasks={"correctness": [["a/c"]], "timing": [["a/t"]]})
    assert launch(tmp_path, "--dry-run") == 0
    for extra in ((), ("--resume",)):
        assert launch(tmp_path, *extra) == sr.ERROR
        assert "holds a dry run of the sweeps: remove it and" in capsys.readouterr().err
    assert fake.called(["sbatch", "--parsable"]) == []
    assert launch(tmp_path, "--resume", "--dry-run") == 0  # a dry run resumes dry
    # Nor is a real run resumed dry: that would move its round under its jobs.
    (run / sr.MANIFEST).unlink()
    assert launch(tmp_path) == 0
    assert launch(tmp_path, "--resume", "--dry-run") == sr.ERROR
    assert "holds a real run of the sweeps" in capsys.readouterr().err
    assert json.loads((run / sr.MANIFEST).read_text())["round"] == 1


def test_a_round_left_with_only_long_units_runs_them_on_the_long_config(tmp_path, monkeypatch):
    run = release_worktree(tmp_path)
    fake = Fake(monkeypatch, tasks={"correctness": []}, long={"correctness": [["z/c"], ["y/c"]]})
    fake.too_long_everywhere = {"correctness": ["y/c"]}
    assert launch(tmp_path) == 0
    m = json.loads((run / sr.MANIFEST).read_text())
    assert [(s["role"], s["job_id"]) for s in m["submissions"]] == [
        ("sweeps-correctness-long", "7001"), ("chain", "7002")]
    assert fake.submits[-1]["config"] == rr.CORRECTNESS_LONG_CONFIG
    why = f"longer than one allocation of {rr.CORRECTNESS_LONG_CONFIG}"
    assert m["cannot_fit"] == [{"role": "sweeps-correctness", "round": 1, "units": [["y/c"]],
                                "why": why}]
    # When the long config packs none of them either, they are named, not dropped.
    fake.long = {"correctness": [["y/c"]]}
    fake.answers["sacct"] = "7001_0|x|COMPLETED|0:0|01:00:00\n7002|x|COMPLETED|0:0|00:01:00\n"
    assert launch(tmp_path, "--resume") == 0
    m = json.loads((run / sr.MANIFEST).read_text())
    r2 = [s for s in m["submissions"] if s["round"] == 2]
    assert r2[0]["role"] == "sweeps-correctness-long" and r2[0]["nothing"]
    assert [c["units"] for c in m["cannot_fit"] if c["round"] == 2] == [[["y/c"]]]


def test_resume_waits_for_the_sweeps_jobs_and_runs_what_was_left_on_the_long_config(
        tmp_path, monkeypatch, capsys):
    run = release_worktree(tmp_path)
    fake = Fake(monkeypatch, tasks={"correctness": [["a/c", "b/c"]]})
    assert launch(tmp_path) == 0
    fake.answers["sacct"] = "7001_0|x|RUNNING|0:0|01:00:00\n7002|x|PENDING|0:0|00:00:00\n"
    assert launch(tmp_path, "--resume") == sr.ERROR
    assert "jobs of the sweeps are still pending or running (7001, 7002)" in \
        capsys.readouterr().err
    assert json.loads((run / sr.MANIFEST).read_text())["round"] == 1
    # The arrays end; b/c was cut at its task's deadline, and a/c left no result either.
    fake.answers["sacct"] = "7001_0|x|COMPLETED|0:0|10:00:00\n7002|x|COMPLETED|0:0|00:01:00\n"
    m = json.loads((run / sr.MANIFEST).read_text())
    (run / m["submissions"][0]["dir"] / "logs" / "7001_0.out").write_text(
        "[1/2] CUT (deadline) b/c -- last: ...\n")
    n = len(fake.submits)
    assert launch(tmp_path, "--resume") == 0
    m = json.loads((run / sr.MANIFEST).read_text())
    assert [s["role"] for s in m["submissions"] if s["round"] == 2] == [
        "sweeps-correctness-long", "chain"]
    real = [s for s in fake.submits[n:] if not s["dry"]]
    assert [(s["config"], s["ids"]) for s in real] == [(rr.CORRECTNESS_LONG_CONFIG, ["a/c", "b/c"])]
    why = {e["job"]: e["why"] for e in m["sent_long"]}
    assert why["b/c"].startswith("cut at the deadline in round 1")
    assert why["a/c"].startswith("ran in round 1")
    # A worktree no longer at the sweeps' commit is not resumed.
    subprocess.run(["git", "-C", str(run), "-c", "user.name=t", "-c", "user.email=t@x", "commit",
                    "-q", "--allow-empty", "-m", "moved"], check=True)
    assert launch(tmp_path, "--resume") == sr.ERROR
    assert "not the sweeps'" in capsys.readouterr().err


def test_a_chain_or_collect_of_a_replaced_round_does_nothing(tmp_path, monkeypatch):
    run = release_worktree(tmp_path)
    fake = Fake(monkeypatch, tasks={"correctness": [["a/c"]], "timing": [["a/t"]]})
    assert launch(tmp_path) == 0
    script = (run / json.loads((run / sr.MANIFEST).read_text())["submissions"][-1]["script"])
    assert f"chain --run {run} --round 1" in script.read_text()
    fake.answers["sacct"] = "7001_0|x|RUNNING|0:0|01:00:00\n"
    assert launch(tmp_path, "--resume", "--allow-running") == 0  # round 2, its own chain
    # Round 2's chain waits for round 1's correctness array, still running, too.
    assert fake.called(["sbatch", "--parsable"])[-1][2] == "--dependency=afterany:7003:7001"
    timing = len([s for s in fake.submits if s["kind"] == "timing"])
    assert sr.main(["chain", "--run", str(run), "--round", "1"]) == 0
    assert sr.main(["collect", "--run", str(run), "--round", "1"]) == 0
    assert len([s for s in fake.submits if s["kind"] == "timing"]) == timing
    m = json.loads((run / sr.MANIFEST).read_text())
    assert [s["role"] for s in m["submissions"]][-1] == "chain" and "collected" not in m
    assert any("chain of round 1: round 2 has replaced it" in e["what"] for e in m["events"])
    assert sr.main(["chain", "--run", str(run), "--round", "2"]) == 0
    assert json.loads((run / sr.MANIFEST).read_text())["submissions"][-1]["role"] == "collect"


def test_a_chain_or_collect_that_is_running_holds_off_even_allow_running(tmp_path, monkeypatch,
                                                                        capsys):
    run = release_worktree(tmp_path)
    fake = Fake(monkeypatch, tasks={"correctness": [["a/c"]], "timing": [["a/t"]]})
    assert launch(tmp_path) == 0
    fake.answers["sacct"] = "7002|bngsim-0.19.0-sweeps-chain|RUNNING|0:0|00:10:00\n"
    assert launch(tmp_path, "--resume", "--allow-running") == sr.ERROR
    assert "a chain or collect job of the sweeps is running (7002)" in capsys.readouterr().err
    assert json.loads((run / sr.MANIFEST).read_text())["round"] == 1
    # A chain of a round the manifest never reached says the manifest lost a round.
    assert sr.main(["chain", "--run", str(run), "--round", "3"]) == sr.ERROR
    assert "the manifest lost a round" in capsys.readouterr().err


def test_a_worktree_whose_driver_takes_no_round_gets_none(tmp_path, monkeypatch):
    run = release_worktree(tmp_path)
    (run / "tools" / "sweeps_run.py").write_text(f"NODE_PLAN = {sr.NODE_PLAN}\n")
    Fake(monkeypatch, tasks={"correctness": [["a/c"]]})
    assert launch(tmp_path) == 0
    m = json.loads((run / sr.MANIFEST).read_text())
    line = [ln for ln in (run / m["submissions"][-1]["script"]).read_text().splitlines()
            if "sweeps_run.py chain" in ln][0]
    assert line.endswith(f"chain --run {run}")  # as its own copy's parser takes it


def test_a_resumed_round_sends_only_the_left_jobs_long_and_the_rest_to_the_normal_config(
        tmp_path, monkeypatch):
    run = release_worktree(tmp_path)
    fake = Fake(monkeypatch, tasks={"correctness": [["a/c"]]})
    assert launch(tmp_path) == 0
    fake.answers["sacct"] = "7001_0|x|COMPLETED|0:0|10:00:00\n7002|x|COMPLETED|0:0|00:01:00\n"
    fake.tasks = {"correctness": [["a/c", "n/c"]]}  # a/c ran in round 1; n/c is new
    n = len(fake.submits)
    assert launch(tmp_path, "--resume") == 0
    real = [(s["config"], s["ids"]) for s in fake.submits[n:] if not s["dry"]]
    assert real == [(rr.CORRECTNESS_CONFIG, ["n/c"]), (rr.CORRECTNESS_LONG_CONFIG, ["a/c"])]
    m = json.loads((run / sr.MANIFEST).read_text())
    assert [s["role"] for s in m["submissions"] if s["round"] == 2] == [
        "sweeps-correctness", "sweeps-correctness-long", "chain"]


def test_a_dry_run_in_the_sweeps_own_worktree_says_to_remove_the_worktree(tmp_path, monkeypatch,
                                                                         capsys):
    run = release_worktree(tmp_path)
    Fake(monkeypatch, tasks={"correctness": [["a/c"]]})
    assert launch(tmp_path, "--dry-run") == 0
    m = json.loads((run / sr.MANIFEST).read_text())
    m["joined_release_run"] = False
    (run / sr.MANIFEST).write_text(json.dumps(m))
    assert launch(tmp_path) == sr.ERROR
    assert f"`git worktree remove --force {run}`" in capsys.readouterr().err


def _long_timing(run: Path, **over) -> None:
    (run / rr.TIMING_LONG_CONFIG).write_text(yaml.safe_dump(
        {**TIMING, "qos": "long", "time_limit": "2-00:00:00", **over}))
    # A harness that spreads its arrays, so the launch plans the timing too.
    (run / "src" / "bench").mkdir(parents=True, exist_ok=True)
    (run / "src" / "bench" / "cli.py").write_text('"--spread" "--assume-pass" "--task-seconds"\n')


def test_split_tasks_ends_both_arrays_about_together():
    tasks = [{"index": i, "est_seconds": s, "jobs": [f"m{i}/t"]}
             for i, s in enumerate([9, 8, 7, 6, 5, 4, 3, 3, 2, 2, 1, 1] * 4)]
    to_long = set(sr.split_tasks(tasks, (15, 7)))
    work = {False: 0.0, True: 0.0}
    for t in tasks:
        work[t["jobs"][0] in to_long] += t["est_seconds"]
    total = sum(work.values())
    # Each array's share of the work follows its nodes, so both end about together.
    assert work[True] / 7 == pytest.approx(total / 22, rel=0.1)
    assert work[False] / 15 == pytest.approx(total / 22, rel=0.1)
    assert sr.split_tasks(tasks, (15, 7)) == sr.split_tasks(tasks, (15, 7))
    assert sr.split_tasks([{"index": 0, "est_seconds": 5.0, "jobs": ["a/t#1"]}], (3, 1)) == []


def test_the_sweeps_timing_also_runs_on_the_long_qos_on_the_same_cpu_model(tmp_path,
                                                                           monkeypatch):
    run = release_worktree(tmp_path)
    _long_timing(run)
    timing = [[f"m{i}/t"] for i in range(44)]
    fake = Fake(monkeypatch, tasks={"correctness": [["a/c"]], "timing": timing})
    fake.answers = {"sacctmgr": "normal|node=16|\nlong|node=8|\n"}
    assert launch(tmp_path) == 0
    sw = json.loads((run / sr.MANIFEST).read_text())
    assert {q: e["nodes"] for q, e in sw["nodes"].items()} == {"normal": 15, "long": 7}
    # The plan up front shows both timing arrays, and the longer of the two.
    plan = sw["plans"][-1]
    assert plan["timing"]["qos"] == "normal" and plan["timing_long"]["qos"] == "long"
    assert plan["timing_hours"] == max(plan["timing"]["hours"], plan["timing_long"]["hours"])
    # And, for comparison, the same timing on the normal QOS alone, as before the split.
    alone = plan["timing_normal_alone"]
    assert alone["qos"] == "normal" and alone["tasks"] == 44
    n = len(fake.submits)
    assert sr.main(["chain", "--run", str(run)]) == 0
    real = [s for s in fake.submits[n:] if not s["dry"]]
    assert [s["config"] for s in real] == [rr.TIMING_CONFIG, rr.TIMING_LONG_CONFIG]
    normal, long = real[0]["ids"], real[1]["ids"]
    assert sorted(normal + long) == sorted(t[0] for t in timing) and not set(normal) & set(long)
    assert len(long) == 14  # 44 equal tasks over 15 + 7 nodes: 30 and 14
    # The dry plan that splits them packs the work finely: tasks of an hour at most.
    plan_call = [c for c in fake.called(["fakebench", "sweep", "submit"])
                 if "timing" in c and "--dry-run" in c and "--assume-pass" not in c][-1]
    assert plan_call[plan_call.index("--task-seconds") + 1] == str(sr.SPLIT_GRAIN_SECONDS)
    assert "--spread" not in plan_call
    sw = json.loads((run / sr.MANIFEST).read_text())
    split = sw["long_qos_split"][-1]
    assert split["nodes"] == {"normal": 15, "long": 7} and split["jobs_long"] == 14
    roles = [s["role"] for s in sw["submissions"] if s["round"] == 1]
    assert roles[-3:] == ["sweeps-timing", "sweeps-timing-long", "collect"]
    collect = fake.called(["sbatch", "--parsable"])[-1]
    a, b = [s["job_id"] for s in sw["submissions"] if s["role"].startswith("sweeps-timing")]
    assert collect[2] == f"--dependency=afterany:{a}:{b}"
    assert any("14 of 44 timing jobs go to slurm.timing-long.yaml" in e["what"]
               for e in sw["events"])
    # The long array's tasks are no longer than 3 h, so it runs in waves that a throttle
    # raised later (the hand-over) shortens, and packs around its long units; the normal
    # one is as before.
    calls = [c for c in fake.called(["fakebench", "sweep", "submit"])
             if "timing" in c and "--dry-run" not in c]
    assert [c[c.index("--task-seconds") + 1] if "--task-seconds" in c else None
            for c in calls] == [None, str(sr.LONG_TASK_SECONDS)]


def _ends(seconds, nodes):
    """When an array of tasks ends, each on the node free first, longest first."""
    import heapq

    free = [0.0] * nodes
    for e in sorted(seconds, reverse=True):
        heapq.heappush(free, heapq.heappop(free) + e)
    return max(free)


def test_the_split_counts_the_work_bound_for_the_long_config_already():
    # A resumed round: 88 equal 3 h tasks, 20 holding jobs an earlier round left without a
    # result, on 15 + 7 nodes. The long array takes those 20, and only as many more as end
    # both arrays about together.
    h = 3600.0
    tasks = [{"index": i, "est_seconds": 3 * h, "jobs": [f"m{i}/t"]} for i in range(88)]
    forced = {f"m{i}/t" for i in range(20)}
    to_long = set(sr.split_tasks(tasks, (15, 7), fixed=forced))
    assert forced <= to_long
    normal, long = 3 * h * (88 - len(to_long)), 3 * h * len(to_long)
    assert abs(_ends([3 * h] * (88 - len(to_long)), 15) - _ends([3 * h] * len(to_long), 7)) <= 3 * h
    assert normal / 15 == pytest.approx(long / 7, rel=0.2)
    # A unit too long for the normal config runs on a long node of its own; the others
    # of the long array's nodes still take their share around it.
    plan = {"tasks": tasks, "long": [["big/t"]], "long_seconds": [21 * h]}
    share = set(sr.long_share(plan, (15, 7), forced))
    assert "big/t" in share and forced <= share
    rest = [3 * h] * (len(share) - 1)
    assert _ends([21 * h] + rest, 7) == 21 * h  # the big unit sets the long array's end
    assert _ends([3 * h] * (88 - len(rest)), 15) <= 21 * h
    assert len(rest) > 20  # and the long array takes work beside it, not the forced alone


@pytest.mark.parametrize("over", [{"constraint": "cpu_model:Other"}, {"partition": "other"},
                                  {"node_type": "CPU Y | x86_64 | Linux"}, {"qos": "normal"},
                                  {"exclusive": False}, {"timing_workers": 2},
                                  {"cpus_per_task": 12}])
def test_no_split_onto_another_cpu_model_or_the_same_qos(tmp_path, monkeypatch, over):
    run = release_worktree(tmp_path)
    _long_timing(run, **over)
    fake = Fake(monkeypatch, tasks={"correctness": [["a/c"]],
                                    "timing": [[f"m{i}/t"] for i in range(10)]})
    fake.answers = {"sacctmgr": "normal|node=16|\nlong|node=8|\n"}
    assert launch(tmp_path) == 0
    assert json.loads((run / sr.MANIFEST).read_text())["plans"][-1]["timing_long"] is None
    n = len(fake.submits)
    assert sr.main(["chain", "--run", str(run)]) == 0
    real = [s for s in fake.submits[n:] if not s["dry"]]
    assert [s["config"] for s in real] == [rr.TIMING_CONFIG]
    assert "long_qos_split" not in json.loads((run / sr.MANIFEST).read_text())


def test_a_resumed_round_splits_the_rest_and_keeps_the_left_jobs_long(tmp_path, monkeypatch):
    run = release_worktree(tmp_path)
    _long_timing(run)
    fake = Fake(monkeypatch, tasks={"correctness": [["a/c"]],
                                    "timing": [[f"m{i}/t"] for i in range(22)]})
    fake.answers = {"sacctmgr": "normal|node=16|\nlong|node=8|\n"}
    assert launch(tmp_path) == 0
    assert sr.main(["chain", "--run", str(run)]) == 0
    sw = json.loads((run / sr.MANIFEST).read_text())
    first_normal = [s for s in sw["submissions"] if s["role"] == "sweeps-timing"][0]
    left = (run / first_normal["dir"] / "tasks" / "0000.txt").read_text().split()[0]
    fake.answers["sacct"] = "".join(f"{s['job_id']}|x|COMPLETED|0:0|01:00:00\n"
                                    for s in sw["submissions"] if s.get("job_id"))
    fake.tasks["timing"] = [[left]] + [[f"n{i}/t"] for i in range(21)]
    assert launch(tmp_path, "--resume") == 0
    n = len(fake.submits)
    assert sr.main(["chain", "--run", str(run)]) == 0
    real = [s for s in fake.submits[n:] if not s["dry"]]
    assert [s["config"] for s in real] == [rr.TIMING_CONFIG, rr.TIMING_LONG_CONFIG]
    assert left in real[1]["ids"] and left not in real[0]["ids"]
    assert sorted(real[0]["ids"] + real[1]["ids"]) == sorted(t[0] for t in fake.tasks["timing"])
    # The rest is split too, the left job counted: 22 equal tasks over 15 + 7 nodes.
    assert len(real[1]["ids"]) == 7


def test_a_unit_too_long_for_the_normal_config_counts_in_the_split(tmp_path, monkeypatch):
    # A 10 h unit too long for the normal config holds one long node: with 22 one-hour
    # tasks over 15 + 7 nodes, the long array takes 6 of them beside it, not 7.
    run = release_worktree(tmp_path)
    _long_timing(run)
    fake = Fake(monkeypatch, tasks={"correctness": [["a/c"]],
                                    "timing": [[f"m{i}/t"] for i in range(22)]},
                long={"timing": [["big/t"]]})
    fake.answers = {"sacctmgr": "normal|node=16|\nlong|node=8|\n"}
    assert launch(tmp_path) == 0
    n = len(fake.submits)
    assert sr.main(["chain", "--run", str(run)]) == 0
    real = [s for s in fake.submits[n:] if not s["dry"]]
    assert [s["config"] for s in real] == [rr.TIMING_CONFIG, rr.TIMING_LONG_CONFIG]
    assert "big/t" in real[1]["ids"] and len(real[1]["ids"]) == 1 + 6
    split = json.loads((run / sr.MANIFEST).read_text())["long_qos_split"][-1]
    assert split["jobs_long"] == 6 and split["est_seconds_long"] == 36000.0 + 6 * 3600.0


def test_a_unit_too_long_for_both_configs_is_named_when_the_split_is_on(tmp_path, monkeypatch):
    run = release_worktree(tmp_path)
    _long_timing(run)
    fake = Fake(monkeypatch, tasks={"correctness": [["a/c"]],
                                    "timing": [[f"m{i}/t"] for i in range(3)]},
                long={"timing": [["huge/t"]]})
    fake.too_long_everywhere = {"timing": ["huge/t"]}
    fake.answers = {"sacctmgr": "normal|node=16|\nlong|node=8|\n"}
    assert launch(tmp_path) == 0
    assert sr.main(["chain", "--run", str(run)]) == 0
    sw = json.loads((run / sr.MANIFEST).read_text())
    assert any(c["units"] == [["huge/t"]] for c in sw["cannot_fit"])
    assert not any("TypeError" in e["what"] for e in sw["events"])


def test_the_sweeps_manifest_goes_through_write_atomic(tmp_path, monkeypatch):
    # #341: SWEEPS.json is replaced in one step (it used one shared .json.tmp name).
    from types import SimpleNamespace

    seen = []
    real = sr.rr.write_atomic

    def spy(path, text):
        seen.append(Path(path).name)
        real(path, text)

    monkeypatch.setattr(sr.rr, "write_atomic", spy)
    sr.SweepRun.save(SimpleNamespace(path=tmp_path, manifest={"version": "0.0.0"}))
    assert seen == [sr.MANIFEST]
    assert json.loads((tmp_path / sr.MANIFEST).read_text()) == {"version": "0.0.0"}
