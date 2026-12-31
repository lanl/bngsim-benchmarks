#!/usr/bin/env python3
"""Re-run every suite, sweep, standards conformance set and parameter sharding for
a new bngsim release: check, bump, launch, status, publish.

    release_run.py check                is a bngsim release waiting? (exit 0: no; 10: a release
                                        to bump to; 11: the pinned release is measured nowhere
                                        yet; 12: only reference engines are behind a release)
    release_run.py go VERSION           every step up to a submitted run, picking up where it
                                        stopped: bump, push, PR, (CI, merge), launch, and
                                        the sweeps' launch (tools/sweeps_run.py)
    release_run.py bump VERSION         pin it on a new branch: lock, install, doctor, commit
    release_run.py launch VERSION       once the bump is merged: freeze the code and submit the run
    release_run.py status VERSION       where the run's Slurm jobs, suites, sweeps, standards
                                        and parameter sharding stand
    release_run.py publish VERSION      publish every complete suite, sweep, standards set and
                                        parameter-sharding snapshot on a new branch
    release_run.py estimate             what a run costs, from the jobs' estimates

A run is correctness on any node, then timing on the timing nodes, then a report:

    launch    -> correctness arrays (slurm.correctness.yaml; units too long for it in a
                 second array, slurm.correctness-long.yaml), the suites, the opt-in
                 standards jobs and parameter sharding
              -> chain job, after the correctness arrays (afterany)
    chain     -> timing arrays (slurm.yaml; slurm.timing-long.yaml for units too long)
              -> collect job, after the timing arrays (afterany)
    collect   -> bench rescore, bench gather, and the run report (release-run/REPORT.md)

Every array runs in the run worktree, a checkout of one main commit with its own
environment, so a merge to main during the run cannot change what a later array task
runs. Every Slurm job id goes in the run manifest, RUN.json, in that worktree. bump and
publish commit on a new branch and print the push and PR commands; only ``go`` pushes,
opens the bump's pull request and (``--merge-on-green``) merges it.

The timing arrays run on one CPU model, chosen at launch: the one with the most idle
nodes in the partitions the timing config allows (``pool_partitions``). The run gets
its own copy of the timing configs naming it. Every job is planned at its spec's
estimate, or at 1.25 times the wall time an earlier run measured for it when that is
more; a job planned longer than one allocation, or one an earlier round ran without
leaving a result, goes to the long config.

The sweeps (docs/sweeps.md) run in the same run worktree, from their own manifest,
SWEEPS.json, by tools/sweeps_run.py; ``go`` launches them right after the suites, and
``status`` and ``publish`` cover both. A run's arrays hold at most each QOS's per-user
node limit at once, less what the user's other jobs hold, shared by the suites and the
sweeps (``go --help``).

docs/release_run.md says when to run each step and what a human reviews. ``chain``,
``collect``, ``report`` and ``suites`` are internal: the run's own jobs (and ``status``
and ``publish``) run them.

The driver needs Python 3.11 and PyYAML (any python3 that has it, or the environment's:
``pixi run python tools/release_run.py``). ``estimate``, ``report`` and ``suites`` import
the harness, so they run in the environment; the other steps call it through ``pixi``.
On a login node, the steps that install or import the engines run on a compute node
(srun); inside an allocation they run where they are.
"""

from __future__ import annotations

import argparse
import ast
import base64
import contextlib
import datetime as dt
import fcntl
import getpass
import hashlib
import importlib.util
import json
import math
import os
import re
import shlex
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import tomllib
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]
SCHEMA = 1

# Exit codes of `check` (a scheduler mails on any other than 0).
NOTHING_TO_DO, RELEASE_WAITING, RUN_WAITING, ENGINES_BEHIND, ERROR = 0, 10, 11, 12, 2
# Exit code of `go` when the bump's CI fails or does not finish in time.
CI_FAILED = 3

# The local Slurm settings, in the configs directory (git-ignored: they name local
# infrastructure). Each is a `bench submit --config` file (slurm.example.yaml,
# slurm.correctness.example.yaml); the two long ones are optional.
TIMING_CONFIG = "slurm.yaml"
TIMING_LONG_CONFIG = "slurm.timing-long.yaml"
CORRECTNESS_CONFIG = "slurm.correctness.yaml"
CORRECTNESS_LONG_CONFIG = "slurm.correctness-long.yaml"
CONFIGS = (TIMING_CONFIG, TIMING_LONG_CONFIG, CORRECTNESS_CONFIG, CORRECTNESS_LONG_CONFIG)

MANIFEST = "RUN.json"  # in the run worktree, beside the driver's own directory:
STATE = "release-run"  # scripts, logs, doctor output and the report (git-ignored)
# The heading of the list of what publish could not include, in the commit and the
# pull request body; the autopilot reads it (autopilot.left_out).
LEFT_OUT_HEAD = "Not published, not complete and current:"
# Conformance sets outside the core suites that a release runs and publishes too.
# Their jobs are opt-in, so each is named by its pattern (bench submit 'dsmts/',
# bench submit 'discontinuity/').
STANDARDS = ("dsmts", "discontinuity")
# The other published artifacts a release covers. The first two are standalone
# commands, not bench submit patterns: publish runs them on a compute node when
# their results are missing or stale. sens_shard's are ordinary jobs selected by
# pattern, so launch submits them with the suites and the chain times them.
EXTRA_STANDARDS = ("sbml-semantic", "sens-conformance")
SHARDING_PATTERN = "sens_shard/"
# The SBML Test Suite's AMICI builds dominate its runtime; run the case list in
# parallel shards and merge them, rather than one ~10 h process.
SBML_SHARDS = 4
# The sweeps' manifest (tools/sweeps_run.py), in the same run worktree, or in a worktree of
# their own (<home>/sweeps-bngsim-VERSION) when they were launched without a release run.
SWEEPS_MANIFEST = "SWEEPS.json"

PYPI_URL = "https://pypi.org/pypi/bngsim/json"
PYPI_JSON = "https://pypi.org/pypi/{}/json"
GITHUB_API = "https://api.github.com"
USER_AGENT = "bngsim-benchmarks-release-run"
PR_REPO = "lanl/bngsim-benchmarks"

# The reference engines `check` compares with their newest release: (name, the PyPI
# package pixi.toml pins, or pixi.lock locks when pixi.toml does not pin it).
PYPI_ENGINES = (("libRoadRunner", "libroadrunner"), ("COPASI", "python-copasi"),
                ("BASICO", "copasi-basico"), ("Antimony", "antimony"), ("PEtab", "petab"),
                ("libSBML", "python-libsbml"))
BIONETGEN_REPO = "RuleWorld/bionetgen"  # its releases bundle NFsim
# The engines released on GitHub and not on PyPI, by their pin's name.
GITHUB_ENGINES = {"bionetgen": BIONETGEN_REPO, "catalyst": "SciML/Catalyst.jl"}
# AMICI pinned to a patched release on a fork (as it was, before 1.3.0) moves to an
# upstream release only once that release carries every fix the patched build
# backports (bench.env.AMICI_BACKPORTS; these at least). Pinned to a release (as now,
# 1.3.0), it is behind when a newer one is out, as any engine is.
AMICI_REPO = "AMICI-dev/AMICI"
AMICI_FIXES = (3566, 3615)

# The partitions a run's timing pool is chosen from when the timing config names none
# (``pool_partitions``): the ones this repository's runs have used.
DEFAULT_POOL_PARTITIONS = ("scaling", "general", "skylake-gold")
POOL_CONFIGURED = "configured"  # --timing-pool: the timing config as it is
NODE_TYPES = "node-types.json"  # in the runs home: each CPU model's node type, once probed
PROBE_MINUTES = 5
# A job is planned at no less than this many times the newest wall time measured for it.
HISTORY_FACTOR = 1.25
# A timing job's earlier wall time is out of date when this run's correctness job lets it
# time an engine the record of that time did not (``newly_timed``): the record holds none
# of that engine's time, which can be most of the job's. COPASI on Imoto 2026 (then a
# routine ss-net member, now a showcase) is the case: it timed out in bngsim 0.19.0's
# correctness job, so that run timed the model without it, in 2.2 h; once it passes,
# it takes about an hour a solve, and the job no longer fits a 10 h allocation. Such a job goes to the long timing config, whatever its
# estimate. It is planned there at its earlier estimate plus HISTORY_FACTOR times this
# many of each new engine's cold build and first solve in this run's correctness job:
# the timing's trial, its timed build, a warm-up round and five measured rounds (the
# suites' timing protocol), each at about that cold run. That figure only packs the long
# array: a warm solve is not always quicker than a cold one (COPASI's on Imoto is not).
NEW_ENGINE_RUNS = 8
# An out-of-date timing job goes to the long config only where its new engines are more
# than this share of the seconds it is planned at (there the estimate is mostly a guess
# from cold runs), and it is planned at more than STALE_LONG_FILL of one allocation of
# the normal config. Otherwise it stays on the normal config at the larger figure:
# Froehlich 2023's AMICI, from the build store, adds about a minute to a run of hours, and
# Pappalardo 2016's COPASI, which crashes in some timing trials, a minute to a minute.
STALE_LONG_SHARE = 0.25
STALE_LONG_FILL = 0.5
# A model whose correctness is planned longer than this (hours) gets a node of its own,
# in an array the run's chain job does not wait for, so it cannot hold the run (go
# --model-budget); 0 turns it off.
MODEL_BUDGET_HOURS = 6.0
# go: how long to wait for the bump's CI, and how often to look.
CI_TIMEOUT_SECONDS = 2 * 3600
CI_POLL_SECONDS = 60
DEFAULT_BENCH = "pixi run --frozen bench"
DEFAULT_PYTHON = "pixi run --frozen python"

# Minutes for the short steps the driver runs on a compute node (srun), and for the
# chain and collect jobs (sbatch).
INSTALL_MINUTES = 120
DOCTOR_MINUTES = 20
STEP_MINUTES = 60
# Publishing may first run the standalone standards on the compute node.
PUBLISH_MINUTES = 360
CHAIN_TIME = "1:00:00"
COLLECT_TIME = "4:00:00"

# What a runner's log says about a job that left no result (bench.runner), and what
# Slurm writes when it ends a task itself.
LOG_MARKERS = re.compile(
    r"WORKER-FAILED|PART-FAILED|LAUNCH-ERROR|HARNESS-FAILURE|HARNESS-FAILED|"
    r"CUT \(deadline\)|\] CUT |\] TIMEOUT |"
    r"deferred \d+ jobs|stopped \d+ jobs at the deadline|DUE TO TIME LIMIT|CANCELLED AT|"
    r"oom[-_ ]kill|Out Of Memory|Traceback \(most recent call last\)")


class DriverError(RuntimeError):
    pass


def now() -> str:
    return dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def say(msg: str = "") -> None:
    print(msg, flush=True)


# --------------------------------------------------------------------------- #
# Running commands
# --------------------------------------------------------------------------- #
@dataclass
class Done:
    returncode: int
    out: str = ""
    err: str = ""


class Shell:
    """Runs commands. The tests put a fake in its place (``SHELL``), which answers
    each command instead of running it."""

    def run(self, argv: list[str], *, cwd: Path | None = None, env: dict[str, str] | None = None,
            check: bool = True, timeout: float | None = None, log: Path | None = None,
            input: str | None = None) -> Done:
        try:
            p = subprocess.run([str(a) for a in argv], cwd=cwd, env=env, capture_output=True,
                               text=True, timeout=timeout, check=False, input=input)
        except FileNotFoundError as exc:
            raise DriverError(f"{argv[0]}: not found ({exc})") from exc
        done = Done(p.returncode, p.stdout, p.stderr)
        if log is not None:
            log.parent.mkdir(parents=True, exist_ok=True)
            log.write_text(f"$ {shlex.join(str(a) for a in argv)}\n{p.stdout}{p.stderr}",
                           encoding="utf-8")
        if check and p.returncode != 0:
            tail = "\n".join((p.stdout + p.stderr).strip().splitlines()[-15:])
            raise DriverError(f"`{shlex.join(str(a) for a in argv)}` failed "
                              f"({p.returncode}):\n{tail}")
        return done


SHELL = Shell()


def clean_env(extra: dict[str, str] | None = None, *, slurm: bool = False) -> dict[str, str]:
    """This process's environment without another pixi environment's activation or (unless
    ``slurm``) a Slurm allocation's variables, so a ``pixi run`` in another worktree, or an
    sbatch or srun from inside an allocation, starts clean."""
    keep = {"PIXI_HOME", "PIXI_CACHE_DIR"}
    drop = {"BNGPATH", "CC", "CXX", "PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV"}
    allocation = () if slurm else ("SLURM_", "SBATCH_", "SRUN_")
    env = {k: v for k, v in os.environ.items()
           if k not in drop and not k.startswith(("CONDA_", *allocation))
           and not (k.startswith("PIXI_") and k not in keep)}
    env["PATH"] = os.pathsep.join(p for p in env.get("PATH", "").split(os.pathsep)
                                  if "/.pixi/envs/" not in p)
    env["PYTHONNOUSERSITE"] = "1"
    env.update(extra or {})
    return env


def in_allocation() -> bool:
    return bool(os.environ.get("SLURM_JOB_ID"))


def srun_options(cfg: dict[str, Any], minutes: int) -> list[str]:
    """srun options for one short step on the nodes ``cfg`` (a slurm config) names."""
    opts = ["--nodes=1", "--ntasks=1", f"--time={minutes}", "--unbuffered"]
    for key in ("account", "partition", "qos", "constraint"):
        if cfg.get(key):
            opts.append(f"--{key}={cfg[key]}")
    return opts


def on_node(argv: list[str], cwd: Path, cfg: dict[str, Any], minutes: int) -> list[str]:
    """``argv``, run in ``cwd`` on a compute node of ``cfg``'s partition."""
    return ["srun", *srun_options(cfg, minutes), "bash", "-c",
            'cd "$1" && shift && exec "$@"', "_", str(cwd), *argv]


# The command line this process was given (main's argv), to run it again elsewhere.
_ARGV: list[str] = []


def reexec_on_node(args: argparse.Namespace, cfg: dict[str, Any], minutes: int) -> int:
    """Run this command again, unchanged, on a compute node (with ``--here``)."""
    argv = [sys.executable, str(Path(__file__).resolve()), *_ARGV, "--here"]
    say(f"on a login node: running this step on a compute node ({cfg.get('partition')})")
    p = subprocess.run(on_node(argv, Path.cwd(), cfg, minutes), env=clean_env(), check=False)
    return p.returncode


# --------------------------------------------------------------------------- #
# What the repository says
# --------------------------------------------------------------------------- #
def suite_names(root: Path) -> list[str]:
    """The suites ``bench.specs.SUITES`` defines, in order, read from the source (the
    driver does not import the harness)."""
    tree = ast.parse((root / "src" / "bench" / "specs.py").read_text(encoding="utf-8"))
    for node in tree.body:
        target = node.target if isinstance(node, ast.AnnAssign) else (
            node.targets[0] if isinstance(node, ast.Assign) and len(node.targets) == 1 else None)
        if isinstance(target, ast.Name) and target.id == "SUITES" and node.value is not None:
            return list(ast.literal_eval(node.value))
    raise DriverError(f"no SUITES in {root / 'src/bench/specs.py'}")


def pinned_bngsim(pixi_toml: str) -> str | None:
    """The bngsim version pixi.toml pins exactly (``bngsim = "==X"``), or None."""
    spec = (tomllib.loads(pixi_toml).get("pypi-dependencies") or {}).get("bngsim")
    if isinstance(spec, dict):
        spec = spec.get("version")
    m = re.fullmatch(r"\s*==\s*([^\s,;]+)\s*", spec or "")
    return m.group(1) if m else None


_PIN_LINE = re.compile(r'^(bngsim\s*=\s*")==([^"]+)(")', re.M)


PYBNF_REQUIREMENTS = Path("fitting") / "pybnf-requirements.txt"
_REQ_PIN = re.compile(r"^(bngsim\s*==\s*)([^\s#]+)", re.M)


def set_requirement_pin(text: str, version: str) -> str:
    """A requirements file with its bngsim pin, and only that line, set to ``==version``."""
    if len(_REQ_PIN.findall(text)) != 1:
        raise DriverError(f"{PYBNF_REQUIREMENTS} does not pin bngsim on exactly one line")
    return _REQ_PIN.sub(rf"\g<1>{version}", text)


def set_pin(pixi_toml: str, version: str) -> str:
    """pixi.toml with its bngsim pin, and only that line, set to ``==version``."""
    found = _PIN_LINE.findall(pixi_toml)
    if len(found) != 1:
        raise DriverError("expected one `bngsim = \"==...\"` line in pixi.toml, "
                          f"found {len(found)}")
    return _PIN_LINE.sub(rf"\g<1>=={version}\g<3>", pixi_toml)


def release_key(version: Any) -> tuple[int, ...] | None:
    """A final release as numbers (``0.19.0`` -> (0, 19, 0)); None for anything else.
    The same rule as ``bench.staleness.release_key``."""
    if not isinstance(version, str) or not re.fullmatch(r"\d+(\.\d+)*", version):
        return None
    return tuple(int(p) for p in version.split("."))


def final_releases(data: dict[str, Any]) -> list[str]:
    """Every final release in PyPI's JSON with a file not yanked, oldest first (as
    ``bench.staleness.final_releases``)."""
    found = [v for v, files in (data.get("releases") or {}).items()
             if release_key(v) is not None and any(not f.get("yanked") for f in files or [])]
    return sorted(found, key=release_key)


def pypi_releases(url: str = PYPI_URL) -> list[str]:
    req = urllib.request.Request(url, headers={"User-Agent": "bngsim-benchmarks-release-run",
                                               "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return final_releases(json.loads(r.read().decode("utf-8")))


def _version(text: str) -> str:
    if release_key(text) is None:
        raise DriverError(f"not a final release version: {text!r}")
    return text


def git(repo: Path, *argv: str, check: bool = True) -> str:
    return SHELL.run(["git", "-C", str(repo), *argv], env=clean_env(), check=check).out.strip()


def git_show(repo: Path, ref: str, path: str) -> str | None:
    done = SHELL.run(["git", "-C", str(repo), "show", f"{ref}:{path}"], env=clean_env(),
                     check=False)
    return done.out if done.returncode == 0 else None


def published_marks(index_json: str | None) -> tuple[list[str], dict[str, str]]:
    """The suites whose latest snapshot is partial (some jobs pending), and the bngsim
    releases whose published results are provisional, each with why, from
    published/index.json."""
    if not index_json:
        return [], {}
    idx = json.loads(index_json)
    return ([e["suite"] for e in idx.get("suites") or [] if e.get("partial")],
            dict(idx.get("provisional_releases") or {}))


def published_versions(index_json: str | None) -> dict[str, str | None]:
    """Each suite's latest published bngsim version, from published/index.json
    (``<suite>/bngsim-<version>-<commit>``); None for a suite not published."""
    if not index_json:
        return {}
    out: dict[str, str | None] = {}
    for e in json.loads(index_json).get("suites") or []:
        m = re.search(r"/bngsim-([^-/]+)-[^/]*$", e.get("snapshot") or "")
        out[e["suite"]] = m.group(1) if m else None
    return out


# --------------------------------------------------------------------------- #
# Local configs and the run
# --------------------------------------------------------------------------- #
def _in_an_environment_with_yaml(script: Path | None = None,
                                 argv: list[str] | None = None) -> None:
    """Every step but ``check`` reads YAML. A Python without PyYAML runs this script again
    in the environment of the checkout it belongs to (``pixi run --as-is``, which never
    installs), keeping the allocation's variables, so it runs where it was going to.

    ``script`` and ``argv`` let another driver (sweeps_run.py) re-enter through itself:
    its compute-node re-exec uses a clean environment, which hides a PyYAML installed in
    the user's site, so it must re-enter the pixi environment exactly as this one does.
    """
    try:
        import yaml  # noqa: F401
        return
    except ImportError:
        pass
    if os.environ.get("RELEASE_RUN_IN_ENV") or not (REPO / ".pixi").is_dir():
        return  # load_yaml says what is missing
    script = Path(__file__).resolve() if script is None else Path(script)
    args = _ARGV if argv is None else argv
    argv = ["pixi", "run", "--manifest-path", str(REPO / "pixi.toml"), "--as-is", "python",
            str(script), *args]
    os.execvpe("pixi", argv, clean_env({"RELEASE_RUN_IN_ENV": "1"}, slurm=True))


def load_yaml(path: Path) -> dict[str, Any]:
    try:
        import yaml
    except ImportError as exc:  # pragma: no cover - depends on the interpreter
        raise DriverError("PyYAML is needed: run with `pixi run --as-is python "
                          "tools/release_run.py`, or a python3 that has it") from exc
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise DriverError(f"{path}: not a mapping of settings")
    return data


def configs_in(directory: Path, *, require: tuple[str, ...] = (TIMING_CONFIG, CORRECTNESS_CONFIG)
               ) -> dict[str, Path]:
    """The local configs present in ``directory``, by file name; the required ones must be."""
    found = {name: directory / name for name in CONFIGS if (directory / name).is_file()}
    missing = [n for n in require if n not in found]
    if missing:
        raise DriverError(
            f"missing in {directory}: {', '.join(missing)} (copy slurm.example.yaml / "
            "slurm.correctness.example.yaml and fill them in; see docs/release_run.md)")
    for name, path in found.items():
        cfg = load_yaml(path)
        if not isinstance(cfg.get("time_limit"), str) or not cfg.get("cpus_per_task"):
            raise DriverError(f"{path}: needs a quoted time_limit and cpus_per_task")
        if name.startswith("slurm.timing") or name == TIMING_CONFIG:
            if not cfg.get("node_type"):
                raise DriverError(f"{path}: a timing config must name its node_type, so every "
                                  "timing result is judged on the node type it runs on")
    return found


# --------------------------------------------------------------------------- #
# The timing pool: one CPU model for every timing job of a run
# --------------------------------------------------------------------------- #
_USABLE = {"idle", "alloc", "mix", "comp", "plnd", "resv"}


def sinfo_nodes(partitions: list[str]) -> list[dict[str, Any]]:
    """Every node of ``partitions`` (once per partition), from sinfo: its state, CPU model
    (the ``cpu_model:X`` node feature; None without one), CPUs and physical cores."""
    done = SHELL.run(["sinfo", "-h", "-N", "-p", ",".join(partitions), "-o",
                      "%P|%N|%t|%f|%c|%X|%Y"], env=clean_env(), check=False)
    if done.returncode != 0:
        raise DriverError(f"sinfo failed ({done.returncode}): {(done.err or done.out).strip()}")
    out = []
    for ln in done.out.splitlines():
        parts = ln.strip().split("|")
        if len(parts) != 7:
            continue
        part, node, state, feats, cpus, sockets, cores = parts
        model = next((f.split(":", 1)[1] for f in feats.split(",")
                      if f.startswith("cpu_model:")), None)
        try:
            n_cpus, n_cores = int(cpus), int(sockets) * int(cores)
        except ValueError:
            continue
        out.append({"partition": part.rstrip("*"), "node": node, "state": state,
                    "cpu_model": model, "cpus": n_cpus, "cores": n_cores})
    return out


def pool_candidates(nodes: list[dict[str, Any]], allow: list[str]) -> list[dict[str, Any]]:
    """One row per CPU model and partition, best first: the most idle nodes (state idle,
    with the CPUs a task asks for: one per physical core), then the most nodes up."""
    groups: dict[tuple[str, str], list[dict]] = {}
    for n in nodes:
        if n["cpu_model"] and n["partition"] in allow:
            groups.setdefault((n["cpu_model"], n["partition"]), []).append(n)
    rows = []
    for (model, part), ns in groups.items():
        up = [n for n in ns if n["state"] in _USABLE]
        cores = min(n["cores"] for n in (up or ns))
        idle = [n for n in ns if n["state"] == "idle" and n["cpus"] >= cores]
        rows.append({"cpu_model": model, "partition": part, "nodes": len(ns), "up": len(up),
                     "idle": len(idle), "cpus_per_task": cores,
                     "node_names": sorted(n["node"] for n in ns)})
    rows.sort(key=lambda r: (-r["idle"], -r["up"], allow.index(r["partition"]), r["cpu_model"]))
    return rows


def choose_pool(rows: list[dict[str, Any]], model: str | None = None) -> dict[str, Any]:
    """The best row (``model``'s, when given)."""
    if model is not None:
        rows = [r for r in rows if r["cpu_model"] == model]
        if not rows:
            raise DriverError(f"no node with the feature cpu_model:{model} in the pool partitions")
    if not rows:
        raise DriverError("sinfo shows no node with a cpu_model:X feature in the pool partitions "
                          f"(--timing-pool {POOL_CONFIGURED} keeps the timing config as it is)")
    return rows[0]


def pool_partitions(cfg: dict[str, Any]) -> list[str]:
    """The partitions the pool is chosen from: the timing config's ``pool_partitions``,
    else DEFAULT_POOL_PARTITIONS, else the timing config's own partition."""
    allow = cfg.get("pool_partitions") or DEFAULT_POOL_PARTITIONS
    if not allow and cfg.get("partition"):
        allow = str(cfg["partition"]).split(",")
    if not allow:
        raise DriverError(f"no partition to choose a timing pool from: set pool_partitions in "
                          f"{TIMING_CONFIG}, or --timing-pool {POOL_CONFIGURED}")
    return list(allow)


def _constraint_model(constraint: Any) -> str | None:
    m = re.fullmatch(r"cpu_model:([A-Za-z0-9_.+-]+)", str(constraint or ""))
    return m.group(1) if m else None


def known_node_types(home: Path, cfgs: list[dict[str, Any]]) -> dict[str, str]:
    """Each CPU model's node type that is already known: probed before (NODE_TYPES in the
    runs home), or named beside its constraint in a timing config."""
    known: dict[str, str] = {}
    for cfg in cfgs:
        model = _constraint_model(cfg.get("constraint"))
        if model and cfg.get("node_type"):
            known[model] = str(cfg["node_type"])
    try:
        saved = json.loads((home / NODE_TYPES).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        saved = {}
    for model, e in saved.items():
        if isinstance(e, dict) and e.get("node_type"):
            known[model] = e["node_type"]
    return known


def node_type_from(text: str) -> str | None:
    """The node type (as bench.env.node_type writes it) from a node's ``model name``
    line of /proc/cpuinfo, then ``uname -m`` and ``uname -s``."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    name = next((ln.split(":", 1)[1].strip() for ln in lines
                 if re.match(r"model name\s*:", ln)), None)
    rest = [ln for ln in lines if not re.match(r"model name\s*:", ln)]
    if not name or len(rest) < 2:
        return None
    return f"{name} | {rest[-2]} | {rest[-1]}"


_PROBE = 'grep -m1 "^model name" /proc/cpuinfo; uname -m; uname -s'


def local_node_type(row: dict[str, Any]) -> str | None:
    """The node type read here, when this node is one of ``row``'s nodes. The CPU model
    is read where bench.env reads it (the driver does not import the harness): from
    /proc/cpuinfo, or on macOS, which has no /proc, from sysctl."""
    if socket.gethostname().split(".")[0] not in row.get("node_names", []):
        return None
    u = os.uname()
    if u.sysname == "Darwin":
        try:
            done = SHELL.run(["sysctl", "-n", "machdep.cpu.brand_string"], check=False,
                             timeout=10)
        except (DriverError, OSError, subprocess.SubprocessError):
            return None
        line = f"model name\t: {done.out.strip()}" if done.returncode == 0 else ""
    else:
        try:
            cpuinfo = Path("/proc/cpuinfo").read_text(encoding="utf-8", errors="replace")
        except OSError:
            return None
        line = next((ln for ln in cpuinfo.splitlines() if re.match(r"model name\s*:", ln)),
                    "")
    return node_type_from(f"{line}\n{u.machine}\n{u.sysname}")


def probe_node_type(model: str, partition: str, cfg: dict[str, Any], home: Path) -> str:
    """The node type of ``model``'s nodes: read on one of them (a short srun), then kept in
    NODE_TYPES so it is read once."""
    opts = srun_options({**{k: cfg.get(k) for k in ("account", "qos")}, "partition": partition,
                         "constraint": f"cpu_model:{model}"}, PROBE_MINUTES)
    done = SHELL.run(["srun", *opts, "bash", "-c", _PROBE], env=clean_env(), check=False,
                     timeout=3600)
    nt = node_type_from(done.out)
    if done.returncode != 0 or nt is None:
        raise DriverError(f"could not read the node type of cpu_model:{model} on {partition} "
                          f"(srun exit {done.returncode}): {(done.err or done.out).strip()[-300:]}"
                          f"; give it in {NODE_TYPES} in {home}, or --timing-pool")
    path = home / NODE_TYPES
    try:
        saved = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        saved = {}
    saved[model] = {"node_type": nt, "partition": partition, "read": now()}
    home.mkdir(parents=True, exist_ok=True)
    write_atomic(path, json.dumps(saved, indent=2, sort_keys=True) + "\n")
    return nt


def pool_config_text(src: Path, pool: dict[str, Any]) -> str:
    """A timing config for the run: ``src``'s settings, with the pool's partition,
    constraint, node type and CPUs per task (one per physical core)."""
    data = load_yaml(src)
    data.pop("pool_partitions", None)
    data.update({"partition": pool["partition"], "constraint": pool["constraint"],
                 "node_type": pool["node_type"], "cpus_per_task": pool["cpus_per_task"]})
    import yaml

    head = [f"# Written by tools/release_run.py launch at {now()}: {src.name} with this run's",
            f"# timing pool, {pool['constraint']} on {pool['partition']} "
            f"({pool.get('idle', '?')} idle of {pool.get('nodes', '?')} nodes when chosen).",
            "# partition, constraint, node_type and cpus_per_task are the pool's; the rest is",
            f"# {src.name}'s. RUN.json's timing_pool records the choice.", ""]
    return "\n".join(head) + yaml.safe_dump(data, sort_keys=False)


def choose_timing_pool(args: argparse.Namespace, configs: dict[str, Path],
                       home: Path) -> dict[str, Any]:
    """The run's timing pool (``--timing-pool``, else the CPU model with the most idle
    nodes), as RUN.json's ``timing_pool`` records it. Chosen before the run worktree is
    made, so a survey or probe that fails leaves no run behind."""
    tcfg = load_yaml(configs[TIMING_CONFIG])
    want = getattr(args, "timing_pool", None)
    if want == POOL_CONFIGURED:
        return {"how": "the timing config as it is (--timing-pool configured)",
                "partition": tcfg.get("partition"), "constraint": tcfg.get("constraint"),
                "node_type": tcfg.get("node_type"), "cpus_per_task": tcfg.get("cpus_per_task"),
                "chosen": now()}
    model = None
    if want:
        model = _constraint_model(want)
        if model is None:
            raise DriverError(f"--timing-pool {want!r}: give cpu_model:X, or {POOL_CONFIGURED}")
    allow = pool_partitions(tcfg)
    rows = pool_candidates(sinfo_nodes(allow), allow)
    cfgs = [load_yaml(p) for n, p in configs.items() if n in (TIMING_CONFIG, TIMING_LONG_CONFIG)]
    # The best pool Slurm would take the timing arrays on (sbatch --test-only).
    refused = []
    for row in ([r for r in rows if r["cpu_model"] == model] if model else rows)[:5]:
        why = pool_refused(row, cfgs)
        if why is None:
            best = row
            break
        refused.append(f"cpu_model:{row['cpu_model']} on {row['partition']}: {why}")
    else:
        choose_pool(rows, model)  # says why when there is no candidate at all
        raise DriverError("sbatch --test-only refused every timing pool it was asked about: "
                          + "; ".join(refused))
    model = best["cpu_model"]
    nt = known_node_types(home, cfgs).get(model) or local_node_type(best)
    if nt is None and getattr(args, "dry_run", False):
        nt = f"(not read in a dry run: cpu_model:{model})"
    elif nt is None:
        nt = probe_node_type(model, best["partition"], tcfg, home)
    return {"how": f"--timing-pool cpu_model:{model}" if want else
            "the CPU model with the most idle nodes (sinfo)",
            "refused": refused,
            "cpu_model": model, "constraint": f"cpu_model:{model}",
            "partition": best["partition"], "node_type": nt,
            "cpus_per_task": best["cpus_per_task"], "idle": best["idle"],
            "nodes": best["nodes"], "partitions": allow, "chosen": now(),
            "candidates": [{k: r[k] for k in ("cpu_model", "partition", "idle", "up", "nodes",
                                               "cpus_per_task")} for r in rows[:8]]}


def pool_refused(row: dict[str, Any], cfgs: list[dict[str, Any]]) -> str | None:
    """Why sbatch --test-only refuses a one-node job on ``row``'s pool with each timing
    config's account, QOS and time limit; None when it takes them all."""
    for cfg in cfgs:
        argv = ["sbatch", "--test-only", f"--partition={row['partition']}",
                f"--constraint=cpu_model:{row['cpu_model']}", "--nodes=1", "--ntasks=1",
                f"--cpus-per-task={row['cpus_per_task']}", f"--time={cfg['time_limit']}",
                *[f"--{k}={cfg[k]}" for k in ("account", "qos") if cfg.get(k)],
                *(["--exclusive"] if cfg.get("exclusive") else []), "--wrap", "true"]
        done = SHELL.run(argv, env=clean_env(), check=False, timeout=120)
        if done.returncode != 0:
            text = (done.err or done.out).strip()
            return text.splitlines()[-1][:200] if text else f"exit {done.returncode}"
    return None


def apply_timing_pool(run: "Run", pool: dict[str, Any], configs: dict[str, Path]) -> None:
    """Write the run's timing configs for ``pool`` (unless it keeps them as they are)
    and record it in the manifest."""
    if "cpu_model" in pool:
        for name in (TIMING_CONFIG, TIMING_LONG_CONFIG):
            if name in configs:
                (run.path / name).write_text(pool_config_text(configs[name], pool),
                                             encoding="utf-8")
        run.event(f"timing pool: {pool['constraint']} on {pool['partition']}, {pool['idle']} "
                  f"idle of {pool['nodes']} nodes, {pool['cpus_per_task']} CPUs per task "
                  f"({pool['how']}); node type {pool['node_type']}")
    else:
        # As they are, less the driver's own key (a harness older than it refuses it).
        for name in (TIMING_CONFIG, TIMING_LONG_CONFIG):
            if name in configs and "pool_partitions" in load_yaml(configs[name]):
                import yaml

                data = {k: v for k, v in load_yaml(configs[name]).items()
                        if k != "pool_partitions"}
                (run.path / name).write_text(yaml.safe_dump(data, sort_keys=False),
                                             encoding="utf-8")
        run.event(f"timing pool: {pool['constraint'] or 'no constraint'} on "
                  f"{pool['partition']}, as {TIMING_CONFIG} says")
    run.manifest["timing_pool"] = pool


# --------------------------------------------------------------------------- #
# Nodes at once: each QOS's per-user limit, shared by the suites and the sweeps
# --------------------------------------------------------------------------- #
# squeue states of a job that holds its nodes, and the reasons a pending job waits for
# nodes alone (it starts as soon as there are some). One pending for anything else (a
# dependency, a hold, its array's own throttle, a limit it is already over) holds none.
_HOLDING = {"RUNNING", "CONFIGURING", "COMPLETING", "SUSPENDED", "STAGE_OUT", "SIGNALING",
            "RESIZING"}
_FOR_NODES = {"Priority", "Resources", "None"}


def parse_nodes(values: list[str] | None, *, auto: bool = False) -> dict[str, int | None]:
    """``--nodes QOS=N`` (repeatable, or comma-separated) as ``{QOS: N}``; with ``auto``,
    ``QOS=auto`` too, as ``{QOS: None}`` (plan that share, as if never given)."""
    out: dict[str, int | None] = {}
    for value in values or []:
        for part in value.split(","):
            q, sep, n = part.strip().partition("=")
            if not part.strip():
                continue
            if auto and sep and q.strip() and n.strip() == "auto":
                out[q.strip()] = None
                continue
            if not sep or not q.strip() or not n.strip().isdigit() or int(n) < 1:
                raise DriverError(f"--nodes {part.strip()!r}: give QOS=N, with N at least 1"
                                  + (", or QOS=auto" if auto else ""))
            out[q.strip()] = int(n)
    return out


def qos_limits(qoses: list[str]) -> dict[str, int | None]:
    """Each QOS's per-user limit on nodes at once, from sacctmgr: the node count of its
    MaxTRESPerUser, or its MaxJobsPerUser (every array task of a run is a one-node job),
    whichever is less; None when it sets neither, or sacctmgr cannot tell."""
    try:
        done = SHELL.run(["sacctmgr", "-n", "-P", "show", "qos", "format=Name,MaxTRESPU,MaxJobsPU"],
                         env=clean_env(), check=False, timeout=120)
    except (DriverError, subprocess.TimeoutExpired):
        return {q: None for q in qoses}
    found: dict[str, int | None] = {}
    for ln in done.out.splitlines() if done.returncode == 0 else []:
        parts = ln.strip().split("|")
        if len(parts) < 3:
            continue
        caps = [int(m.group(1)) for m in [re.search(r"(?:^|,)node=(\d+)", parts[1])] if m]
        caps += [int(parts[2])] if parts[2].strip().isdigit() else []
        found[parts[0]] = min(caps) if caps else None
    return {q: found.get(q) for q in qoses}


def nodes_held(exclude: set[str]) -> dict[str, int] | None:
    """The nodes the user's jobs hold now, by QOS (squeue, one line per array task):
    every running job's, and every pending one's that waits only for nodes. The jobs
    ``exclude`` names (job or array ids) are left out. None when squeue cannot tell."""
    user = os.environ.get("USER") or getpass.getuser()
    try:
        done = SHELL.run(["squeue", "-h", "-r", "-u", user, "-o", "%i|%q|%D|%T|%r"],
                         env=clean_env(), check=False, timeout=120)
    except (DriverError, subprocess.TimeoutExpired):
        return None
    if done.returncode != 0:
        return None
    held: dict[str, int] = {}
    for ln in done.out.splitlines():
        parts = ln.strip().split("|")
        if len(parts) != 5 or not parts[2].strip().isdigit():
            continue
        jid, qos, n, state, reason = parts
        if jid.split("_", 1)[0].split(".", 1)[0] in exclude:
            continue
        if state in _HOLDING or (state == "PENDING" and reason in _FOR_NODES):
            held[qos] = held.get(qos, 0) + int(n)
    return held


def config_qoses(paths: list[Path]) -> list[str]:
    """The QOSes the configs at ``paths`` name, in order (a config naming none runs on
    the account's default QOS, which the plan cannot see: it is not limited)."""
    out: list[str] = []
    for p in paths:
        q = load_yaml(p).get("qos")
        if q and str(q) not in out:
            out.append(str(q))
    return out


def plan_nodes(qoses: list[str], *, given: dict[str, int] | None = None,
               total: dict[str, int] | None = None, exclude: set[str] = frozenset(),
               reserved: dict[str, int] | None = None, half: bool = False
               ) -> dict[str, dict[str, Any]]:
    """How many nodes of each QOS a track (the suites, or the sweeps) may hold at once.
    ``given`` (a track's own ``--nodes``) names a share exactly, kept for the whole run.
    Otherwise it is what is free: the QOS's per-user limit less the nodes the user's
    other jobs hold now (``exclude`` names the track's own jobs and the other track's)
    and less NODE_HEADROOM, kept free for the user's own steps; at most ``total`` (go's
    ``--nodes``, the run's total); less ``reserved``, the other track's share while it
    runs; and half of that with ``half`` (the suites' launch, with the sweeps to follow).
    At least one, so a track always moves; None where the QOS sets no limit and no
    total is given. The entries say how each was reached, so a later phase plans again
    the same way (``replan_nodes``)."""
    given, total, reserved = given or {}, total or {}, reserved or {}
    want = [q for q in qoses if q not in given]
    limits = qos_limits(want) if want else {}
    held = nodes_held(set(exclude)) if any(v is not None for v in limits.values()) else {}
    out: dict[str, dict[str, Any]] = {}
    for q in qoses:
        if q in given:
            out[q] = {"nodes": given[q], "fixed": True, "how": "--nodes"}
            continue
        limit = limits.get(q)
        if limit is None and q not in total:
            out[q] = {"nodes": None, "how": "no per-user node limit found (sacctmgr)"}
            continue
        others = (held or {}).get(q, 0) if limit is not None else 0
        free = limit - others - NODE_HEADROOM if limit is not None else total[q]
        if q in total:
            free = min(free, total[q])
        res = reserved.get(q, 0)
        n = free - res
        out[q] = {"nodes": max(1, math.ceil(n / 2) if half else n), "limit": limit,
                  "others": others, "headroom": NODE_HEADROOM if limit is not None else 0,
                  "total": total.get(q), "reserved": res, "half": half,
                  "others_known": held is not None}
    return out


def nodes_line(plan: dict[str, dict[str, Any]]) -> str:
    """One line for a plan: ``normal 7 (limit 16, your other jobs 2, 1 kept free, ...)``."""
    parts = []
    for q, e in plan.items():
        if e.get("nodes") is None:
            parts.append(f"{q} not limited ({e.get('how')})")
            continue
        if e.get("fixed"):
            parts.append(f"{q} {e['nodes']} (--nodes)")
            continue
        why = []
        if e.get("limit") is not None:
            why += [f"limit {e['limit']}", f"your other jobs {e['others']}"
                    + ("" if e.get("others_known", True) else " (squeue could not tell)"),
                    f"{e['headroom']} kept free"]
        if e.get("total") is not None:
            why.append(f"the run's total {e['total']}")
        if e.get("reserved"):
            why.append(f"the other track's {e['reserved']}")
        if e.get("half"):
            why.append("half of that, the sweeps to follow")
        parts.append(f"{q} {e['nodes']} ({', '.join(why)})")
    return ", ".join(parts) or "no QOS named in the configs"


def nodes_argv(values: dict[str, int], flag: str = "--nodes") -> list[str]:
    return [flag, ",".join(f"{q}={n}" for q, n in values.items())] if values else []


# A long config's array runs beside its normal one's (same phase): when both name the
# same QOS, the long one gets this fraction of the track's share, the normal one the rest.
_PHASES = ((CORRECTNESS_CONFIG, CORRECTNESS_LONG_CONFIG), (TIMING_CONFIG, TIMING_LONG_CONFIG))
LONG_SHARE = 0.25


def config_limits(configs: dict[str, dict[str, Any]], plan: dict[str, dict[str, Any]]
                  ) -> dict[str, int | None]:
    """Each config's max_concurrent under ``plan``: its QOS's share, split between a
    normal config and its long one when they name the same QOS (their arrays run at
    once); never more than the config's own max_concurrent."""
    out: dict[str, int | None] = {}
    for name, data in configs.items():
        out[name] = (plan.get(str(data.get("qos"))) or {}).get("nodes")
    for normal, long in _PHASES:
        if normal in configs and long in configs and out[normal] is not None and \
                configs[normal].get("qos") == configs[long].get("qos"):
            n = out[normal]
            out[long] = max(1, int(n * LONG_SHARE))
            out[normal] = max(1, n - out[long])
    for name, data in configs.items():
        own = data.get("max_concurrent")
        if own and out[name] is not None:
            out[name] = min(int(own), out[name])
    return out


def write_node_limits(src: Path, dst: Path, names: tuple[str, ...],
                      plan: dict[str, dict[str, Any]], *, writer: str) -> list[str]:
    """Copies of the configs ``names`` in ``src``, in ``dst``, each with ``max_concurrent``
    (sbatch --array=...%N) from ``plan`` (``config_limits``); the names written. Nothing
    is written when no share applies (then ``src``'s configs are used as they are)."""
    import yaml

    configs = {name: load_yaml(src / name) for name in names if (src / name).is_file()}
    limits = config_limits(configs, plan)
    if not any(n is not None for n in limits.values()):
        return []
    dst.mkdir(parents=True, exist_ok=True)
    for name, data in configs.items():
        if limits[name] is not None:
            data["max_concurrent"] = limits[name]
        head = [f"# Written by {writer} at {now()}: {name} of the run worktree, with",
                f"# max_concurrent from this track's share of QOS {data.get('qos')} "
                f"({limits[name] if limits[name] is not None else 'not limited'}).", ""]
        write_atomic(dst / name, "\n".join(head) + yaml.safe_dump(data, sort_keys=False))
    return list(configs)


def manifest_ids(manifest: dict[str, Any] | None) -> list[str]:
    """The Slurm job ids a manifest (RUN.json, SWEEPS.json) records, in order."""
    out: list[str] = []
    for e in (manifest or {}).get("submissions") or []:
        if e.get("job_id") and str(e["job_id"]) not in out:
            out.append(str(e["job_id"]))
    return out


def active_ids(manifest: dict[str, Any] | None) -> list[str]:
    """The Slurm jobs of a manifest (any round) with a task that has not ended, by sacct."""
    ids = manifest_ids(manifest)
    active = set()
    for r in _slurm_states(ids):
        if r["state"].split()[0] in ACTIVE_STATES:
            active.add(r["id"].split("_", 1)[0].split(".", 1)[0])
    return [i for i in ids if i in active]


def squeue_lists(ids: list[str]) -> bool:
    """Whether squeue lists any of the jobs ``ids`` (from the controller: a job just
    submitted may not be in sacct's database yet)."""
    if not ids:
        return False
    try:
        done = SHELL.run(["squeue", "-h", "-j", ",".join(ids), "-o", "%i"], env=clean_env(),
                         check=False, timeout=120)
    except (DriverError, subprocess.TimeoutExpired):
        return False
    return done.returncode == 0 and bool(done.out.strip())


def other_track(manifest: dict[str, Any] | None) -> tuple[set[str], dict[str, int]]:
    """What the run's other track takes from a plan, when it recorded a share: its jobs,
    never counted as other jobs, and its share (reserved) while it has a job that has
    not ended (sacct, or squeue still lists one). Nothing for a track that recorded no
    share: its jobs then count as other jobs."""
    shares = {q: e["nodes"] + int(e.get("own_nodes") or 0)
              for q, e in ((manifest or {}).get("nodes") or {}).items()
              if isinstance(e, dict) and e.get("nodes")}
    if not shares:
        return set(), {}
    ids = manifest_ids(manifest)
    try:
        active = bool(active_ids(manifest))
    except DriverError:
        active = True  # sacct cannot tell: the other track's share stays set aside
    return set(ids), (shares if active or squeue_lists(ids) else {})


def track_nodes(manifest: dict[str, Any], other: dict[str, Any] | None, paths: list[Path], *,
                given: dict[str, int] | None = None, total: dict[str, int] | None = None,
                half: bool = False) -> dict[str, dict[str, Any]]:
    """``plan_nodes`` for a track: ``manifest`` is its own (its jobs are not other
    jobs), ``other`` the other track's, ``paths`` its configs."""
    qoses = config_qoses(paths)
    unknown = sorted((set(given or {}) | set(total or {})) - set(qoses))
    if unknown:
        say(f"note: --nodes names {', '.join(unknown)}, which no config of the run uses "
            f"(they use {', '.join(qoses) or 'no QOS'})")
    exclude, reserved = other_track(other)
    return plan_nodes(qoses, given={q: n for q, n in (given or {}).items() if n},
                      total=total, half=half, exclude=exclude | set(manifest_ids(manifest)),
                      reserved=reserved)


def replan_nodes(manifest: dict[str, Any], other: dict[str, Any] | None, paths: list[Path], *,
                 total: dict[str, int] | None = None, half: bool = False,
                 given: dict[str, int | None] | None = None
                 ) -> dict[str, dict[str, Any]] | None:
    """A track's shares planned again at a phase boundary (the chain job, before the
    timing arrays; a resumed launch), the way they were first planned, from what is free
    now: a share ``--nodes`` fixed stays, unless ``given`` changes it (None: plan it
    again, ``--nodes QOS=auto``); ``total`` (else the one recorded) caps the run's; a
    QOS whose limit cannot be read now keeps its share. None for a track launched
    without a plan (a run from before node shares)."""
    old = manifest.get("nodes")
    if not isinstance(old, dict):
        return None
    fixed = {q: e["nodes"] for q, e in old.items() if e.get("fixed") and e.get("nodes")}
    for q, n in (given or {}).items():
        if n is None:
            fixed.pop(q, None)
        else:
            fixed[q] = n
    given = fixed
    if total is None:
        total = {q: e["total"] for q, e in old.items() if e.get("total")}
    new = track_nodes(manifest, other, paths, given=given, total=total, half=half)
    for q, e in new.items():
        if e.get("nodes") is None and (old.get(q) or {}).get("nodes"):
            new[q] = {**old[q], "kept": "its limit could not be read now"}
    return new


# The node-plan protocol a driver's chain job keeps (it plans each phase's share again):
# go launches the sweeps only into a run worktree whose own tools/sweeps_run.py has it.
NODE_PLAN = 1
NODE_HEADROOM = 1  # nodes of each limited QOS a plan leaves free, for the user's own steps


def node_plan_of(text: str | None) -> int:
    """The NODE_PLAN a driver's source declares (0: none)."""
    m = re.search(r"^NODE_PLAN = (\d+)", text or "", re.M)
    return int(m.group(1)) if m else 0


def frozen_node_plan(worktree: Path, tool: str) -> int:
    """The NODE_PLAN of a run worktree's own copy of ``tool`` (0: none, or no copy)."""
    try:
        return node_plan_of((worktree / "tools" / tool).read_text(encoding="utf-8"))
    except OSError:
        return 0


@contextlib.contextmanager
def node_plan_lock(home: Path, version: str | None):
    """One track of a release plans its nodes at a time (the suites' and the sweeps'
    launches and chain jobs, each of which reads the other's share and saves its own):
    a lock file in the runs home. Planning goes on without it if the file system will
    not lock."""
    home.mkdir(parents=True, exist_ok=True)
    with open(home / f".node-plan-bngsim-{version}.lock", "a", encoding="utf-8") as fh:
        try:
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        except OSError:
            pass
        try:
            yield
        finally:
            with contextlib.suppress(OSError):
                fcntl.flock(fh.fileno(), fcntl.LOCK_UN)

@dataclass
class Run:
    """One release run: its worktree, its manifest and how it calls the harness."""
    path: Path
    manifest: dict[str, Any] = field(default_factory=dict)
    dry: bool = False
    test_only: bool = False
    results: Path | None = None  # a results directory other than the worktree's own

    @property
    def state(self) -> Path:
        return self.path / STATE

    @property
    def bench(self) -> list[str]:
        return shlex.split(self.manifest.get("bench") or DEFAULT_BENCH)

    @property
    def python(self) -> list[str]:
        return shlex.split(self.manifest.get("python") or DEFAULT_PYTHON)

    @property
    def suites(self) -> list[str]:
        return list(self.manifest.get("suites") or suite_names(self.path))

    @property
    def standards(self) -> list[str]:
        """The conformance sets this run includes (empty for a run made before they
        were part of a release, so a resume does not add work to it)."""
        return list(self.manifest.get("standards") or [])

    @property
    def extra_standards(self) -> list[str]:
        """Standalone standards artifacts this run publishes (empty for an older run)."""
        return list(self.manifest.get("extra_standards") or [])

    @property
    def sharding(self) -> bool:
        """Whether this run includes the sens_shard jobs (false for an older run)."""
        return bool(self.manifest.get("sharding"))

    @property
    def round(self) -> int:
        return int(self.manifest.get("round") or 1)

    def config(self, name: str) -> Path | None:
        """The run's copy of a local config: the one in its state directory, which
        holds the suites' node limits (``write_node_limits``), else the worktree's."""
        for p in (self.state / name, self.path / name):
            if p.is_file():
                return p
        return None

    def load(self) -> "Run":
        path = self.path / MANIFEST
        if not path.is_file():
            raise DriverError(f"no {MANIFEST} in {self.path}: launch the run first")
        self.manifest = json.loads(path.read_text(encoding="utf-8"))
        # A run launched with --results records it; status and publish must use that
        # directory, not silently fall back to the worktree's results/. The default
        # needs no override (and keeps the commands' usual shape).
        recorded = self.manifest.get("results")
        if self.results is None and recorded and Path(recorded) != self.path / "results":
            self.results = Path(recorded)
        return self

    def save(self) -> None:
        write_atomic(self.path / MANIFEST, json.dumps(self.manifest, indent=2) + "\n")

    def event(self, what: str) -> None:
        self.manifest.setdefault("events", []).append({"at": now(), "what": what})
        say(what)

    def run_bench(self, argv: list[str], *, check: bool = True, log: str | None = None,
                  timeout: float | None = None) -> Done:
        if self.results is not None and argv and argv[0] in ("submit", "rescore", "gather",
                                                             "plan", "publish"):
            argv = [argv[0], "--results", str(self.results), *argv[1:]]
        return SHELL.run([*self.bench, *argv], cwd=self.path, env=clean_env(), check=check,
                         timeout=timeout, log=self.state / "logs" / log if log else None)


def default_home() -> Path:
    """The runs home without --home or $BENCH_RELEASE_HOME: beside the checkout."""
    return (REPO.parent / "bngsim-release").resolve()


def runs_home(args: argparse.Namespace) -> Path:
    return Path(getattr(args, "home", None) or os.environ.get("BENCH_RELEASE_HOME")
                or default_home()).expanduser().resolve()


def run_path(args: argparse.Namespace, version: str) -> Path:
    return Path(args.run).resolve() if getattr(args, "run", None) else \
        runs_home(args) / f"run-bngsim-{version}"


def homes_read(home: Path) -> list[Path]:
    """The runs homes whose results plan a run: ``home``, and the default one beside the
    checkout when ``home`` is another (runs made before the home moved)."""
    return [home] + ([default_home()] if default_home() != home else [])


def sweeps_path(args: argparse.Namespace, version: str) -> Path | None:
    """Where the sweeps of ``version`` are: the run worktree, when it holds their
    manifest, else a worktree of their own in the runs home; None when neither does."""
    for p in (run_path(args, version), runs_home(args) / f"sweeps-bngsim-{version}"):
        if (p / SWEEPS_MANIFEST).is_file():
            return p
    return None


def read_json(path: Path) -> dict[str, Any] | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def write_atomic(path: Path, text: str) -> None:
    """Replace ``path`` with ``text`` in one step, so a reader on any node sees the old
    file or the new one and never part of either. A run's state files are written by
    jobs on one node and read by jobs, ticks and people on others, on a shared
    filesystem; rewritten in place, a reader can catch one half written, and the
    bngsim 0.22.0 run's report.json was found as its new report followed by the tail of
    the older, longer one (#341). The text goes to a file of this writer's own beside
    it (host and pid, so two writers never share one), which is renamed over it."""
    tmp = path.with_name(f".{path.name}.{socket.gethostname()}.{os.getpid()}.tmp")
    try:
        tmp.write_text(text, encoding="utf-8")
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def _sweeps_run():
    """tools/sweeps_run.py as a module whose helpers are this one's (one SHELL, one
    DriverError)."""
    me = sys.modules[__name__]
    sys.modules.setdefault("release_run", me)
    mod = sys.modules.get("sweeps_run")
    if mod is not None and getattr(mod, "rr", None) is sys.modules["release_run"]:
        return mod
    spec = importlib.util.spec_from_file_location(
        "sweeps_run", Path(__file__).resolve().with_name("sweeps_run.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["sweeps_run"] = mod  # its dataclasses look the module up while it loads
    spec.loader.exec_module(mod)
    return mod


def no_run(path: Path, args: argparse.Namespace) -> DriverError:
    return DriverError(f"no {MANIFEST} in {path}: launch the run first, or name its runs home "
                       f"(--home or $BENCH_RELEASE_HOME; this one is {runs_home(args)})")


# --------------------------------------------------------------------------- #
# The reference engines' releases (check)
# --------------------------------------------------------------------------- #
def fetch_json(url: str) -> Any:
    """GET ``url`` as JSON (PyPI, or GitHub's API: through ``gh api`` when gh is logged
    in, which is not rate-limited as an anonymous client is)."""
    if url.startswith(GITHUB_API + "/") and shutil.which("gh"):
        done = SHELL.run(["gh", "api", url[len(GITHUB_API) + 1:]], env=clean_env(), check=False,
                         timeout=60)
        if done.returncode == 0:
            return json.loads(done.out)
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if url.startswith(GITHUB_API):
        headers["Accept"] = "application/vnd.github+json"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def _norm(name: str) -> str:
    return re.sub(r"[-_.]+", "_", name).lower()


def amici_backports(env_py: str) -> tuple[int, ...]:
    """The upstream AMICI pull requests the pinned build backports, from
    ``bench.env.AMICI_BACKPORTS`` (read from the source); AMICI_FIXES without it."""
    try:
        tree = ast.parse(env_py)
    except SyntaxError:
        return AMICI_FIXES
    for node in tree.body:
        target = node.target if isinstance(node, ast.AnnAssign) else (
            node.targets[0] if isinstance(node, ast.Assign) and len(node.targets) == 1 else None)
        if isinstance(target, ast.Name) and target.id == "AMICI_BACKPORTS" and node.value:
            try:
                refs = {r for v in ast.literal_eval(node.value).values() for r in v}
            except ValueError:
                return AMICI_FIXES
            nums = sorted({int(m.group(1)) for r in refs
                           if (m := re.fullmatch(rf"{re.escape(AMICI_REPO)}#(\d+)", r))})
            return tuple(sorted(set(nums) | set(AMICI_FIXES)))
    return AMICI_FIXES


def engine_pins(pixi_toml: str, pixi_lock: str, fetch_py: str,
                env_py: str = "", julia_project: str = "") -> dict[str, Any]:
    """What the checkout runs of each reference engine ``check`` follows: the exact pin
    in pixi.toml (or, for a package it does not pin, the version pixi.lock locks), the
    AMICI fork tag and the fixes it backports (src/bench/env.py), BioNetGen's
    version (src/bench/fetch.py) and Catalyst.jl's (src/bench/julia/Project.toml). A target's pypi-dependencies override the common
    ones, so a platform can take a different build where its wheels require it."""
    manifest = tomllib.loads(pixi_toml)
    deps = dict(manifest.get("pypi-dependencies") or {})
    target = "linux-64" if sys.platform.startswith("linux") else "osx-arm64"
    deps.update((manifest.get("target") or {}).get(target, {}).get("pypi-dependencies") or {})
    out: dict[str, Any] = {}
    for name, pkg in PYPI_ENGINES:
        spec = deps.get(pkg)
        spec = spec.get("version") if isinstance(spec, dict) else spec
        m = re.fullmatch(r"\s*==\s*([^\s,;]+)\s*", spec or "")
        if m:
            out[pkg] = {"engine": name, "version": m.group(1), "how": "pinned in pixi.toml"}
            continue
        found = sorted({v for v in re.findall(
            rf"/{re.escape(_norm(pkg))}-(\d+(?:\.\d+)*)[-.]", pixi_lock, re.I)},
            key=lambda v: release_key(v) or ())
        out[pkg] = {"engine": name, "version": found[-1] if found else None,
                    "how": "locked in pixi.lock, not pinned"}
    amici = deps.get("amici")
    if isinstance(amici, dict) and amici.get("tag"):
        m = re.match(r"v?(\d+(?:\.\d+)*)", amici["tag"])
        out["amici"] = {"engine": "AMICI", "version": m.group(1) if m else None,
                        "how": f"fork tag {amici['tag']} of {amici.get('git', '?')}",
                        "fixes": list(amici_backports(env_py))}
    elif isinstance(amici, str):
        m = re.fullmatch(r"\s*==\s*([^\s,;]+)\s*", amici)
        out["amici"] = {"engine": "AMICI", "version": m.group(1) if m else None,
                        "how": "pinned in pixi.toml"}
    m = re.search(r'^BIONETGEN_VERSION\s*=\s*"([^"]+)"', fetch_py, re.M)
    out["bionetgen"] = {"engine": "BioNetGen (with NFsim)", "version": m.group(1) if m else None,
                        "how": "src/bench/fetch.py"}
    if julia_project:
        pin = (tomllib.loads(julia_project).get("compat") or {}).get("Catalyst") or ""
        out["catalyst"] = {"engine": "Catalyst.jl", "version": pin.lstrip("= ") or None,
                           "how": "src/bench/julia/Project.toml"}
    return out


def _includes(fetch, repo: str, pr: int, tag: str) -> bool | None:
    """Whether release ``tag`` of ``repo`` contains pull request ``pr``'s merge (None: the
    pull request is not merged)."""
    info = fetch(f"{GITHUB_API}/repos/{repo}/pulls/{pr}")
    sha = info.get("merge_commit_sha") if info.get("merged_at") else None
    if not sha:
        return None
    cmp = fetch(f"{GITHUB_API}/repos/{repo}/compare/{sha}...{tag}")
    return cmp.get("status") in ("ahead", "identical")


def engine_report(pins: dict[str, Any], fetch=None) -> list[dict[str, Any]]:
    """Each reference engine against its newest release: ``behind`` when a newer one
    is out (for AMICI pinned to a fork's patched build, only once that release carries
    every fix the build backports). A lookup that fails says so in ``error`` and is not
    behind."""
    fetch = fetch or fetch_json
    rows = []
    for pkg, pin in pins.items():
        row = {"package": pkg, **pin, "latest": None, "behind": False, "note": "",
               "error": None}
        try:
            if pkg in GITHUB_ENGINES:
                repo = GITHUB_ENGINES[pkg]
                tag = fetch(f"{GITHUB_API}/repos/{repo}/releases/latest")["tag_name"]
                m = re.search(r"(\d+(?:\.\d+)+)", tag)
                row["latest"] = m.group(1) if m else tag
                row["note"] = f"GitHub release {tag} of {repo}"
            else:
                found = final_releases(fetch(PYPI_JSON.format(pkg)))
                row["latest"] = found[-1] if found else None
            newer = (release_key(row["latest"]) is not None and release_key(pin["version"])
                     is not None and release_key(row["latest"]) > release_key(pin["version"]))
            if pkg == "amici" and row["latest"] and "fixes" in pin:
                tag = f"v{row['latest']}"
                have = {pr: _includes(fetch, AMICI_REPO, pr, tag)
                        for pr in pin.get("fixes") or AMICI_FIXES}
                row["fixes"] = {f"#{pr}": v for pr, v in have.items()}
                says = ", ".join(f"{AMICI_REPO}#{pr} {'yes' if v else 'no'}"
                                 for pr, v in have.items())
                row["behind"] = newer and all(have.values())
                row["note"] = (f"the pin is a patched release; newest upstream {row['latest']} "
                               f"carries {says}: " + (
                                   "move to it" if row["behind"] else "keep the patched build"))
            else:
                row["behind"] = newer
        except Exception as exc:  # noqa: BLE001 - one engine's lookup never stops check
            row["error"] = f"{type(exc).__name__}: {exc}"[:300]
        rows.append(row)
    return rows


def engine_lines(rows: list[dict[str, Any]]) -> list[str]:
    out = []
    for r in rows:
        if r["error"]:
            out.append(f"{r['engine']}: could not check ({r['error']})")
        elif r["behind"]:
            out.append(f"{r['engine']} {r['latest']} is out; the suite runs {r['version']} "
                       f"({r['how']})" + (f"; {r['note']}" if r["note"] else ""))
        elif r["package"] == "amici" and r["note"]:
            out.append(f"{r['engine']} {r['version']} ({r['how']}): {r['note']}")
    return out


# --------------------------------------------------------------------------- #
# check
# --------------------------------------------------------------------------- #
def bngsim_step(pin: str | None, skipped: dict[str, Any], found: list[str],
                index_json: Callable[[], str | None]) -> tuple[int, str | None, list[str]]:
    """What check says of bngsim, from main's pin, the releases skipped on purpose and
    PyPI's final releases (``found``, oldest first): RELEASE_WAITING and the release to
    bump; RUN_WAITING and the pinned release no published suite measured; or
    NOTHING_TO_DO and no release. ``index_json`` reads main's published/index.json (only
    when no release waits). The lines are what check prints."""
    lines: list[str] = []
    newer = [v for v in found if pin is None or release_key(v) > release_key(pin)]
    waiting = [v for v in newer if v not in skipped]
    for v in newer:
        if v in skipped:
            lines.append(f"bngsim {v} is skipped on purpose: {skipped[v]}")
    if waiting:
        target = waiting[-1]
        lines.insert(0, f"bngsim {target} is on PyPI; main pins {pin}. Next: "
                        f"`tools/release_run.py bump {target}` (docs/release_run.md)")
        return RELEASE_WAITING, target, lines
    index = index_json()
    measured = published_versions(index)
    partial, provisional = published_marks(index)
    at_pin = sorted(s for s, v in measured.items() if v == pin)
    if pin is not None and not at_pin:
        lines.insert(0, f"main pins bngsim {pin}, but no published suite measured it. "
                        f"Next: `tools/release_run.py launch {pin}` (docs/release_run.md)")
        return RUN_WAITING, pin, lines
    behind = sorted(s for s, v in measured.items() if v != pin)
    lines.insert(0, f"nothing to do: main pins bngsim {pin}, the newest release on "
                    f"PyPI ({found[-1]})" if pin == found[-1] else
                 f"nothing to do: main pins bngsim {pin}; PyPI's newest is {found[-1]}")
    if behind:
        lines.append(f"not published at {pin}: {', '.join(behind)}")
    if partial:
        lines.append(f"partial (jobs pending; publish again when they finish): "
                     f"{', '.join(partial)}")
    for version, why in provisional.items():
        lines.append(f"bngsim {version}'s results are provisional: {why}")
    return NOTHING_TO_DO, None, lines


def cmd_check(args: argparse.Namespace, releases=None, fetch=None) -> int:
    """Whether a bngsim release is waiting: on PyPI, newer than main's pin and not
    skipped on purpose (10); or pinned on main but in no published snapshot (11). Then
    the reference engines: one behind its newest release is reported, and when nothing
    else waits, the exit is 12."""
    repo = Path(args.repo).resolve()
    lines: list[str] = []
    try:
        if not args.no_fetch:
            git(repo, "fetch", "--quiet", args.remote)
        ref = f"{args.remote}/{args.branch}"
        toml = git_show(repo, ref, "pixi.toml")
        if toml is None:
            raise DriverError(f"no pixi.toml at {ref} in {repo}")
        pin = pinned_bngsim(toml)
        skipped = json.loads(git_show(repo, ref, "published/skipped-releases.json") or "{}")
        found = releases if releases is not None else pypi_releases()
    except (DriverError, OSError, ValueError) as exc:
        print(f"release_run check: {exc}", file=sys.stderr)
        return ERROR
    engines: list[dict[str, Any]] = []
    if not getattr(args, "no_engines", False):
        try:
            pins = engine_pins(toml, git_show(repo, ref, "pixi.lock") or "",
                               git_show(repo, ref, "src/bench/fetch.py") or "",
                               git_show(repo, ref, "src/bench/env.py") or "",
                               git_show(repo, ref, "src/bench/julia/Project.toml") or "")
        except ValueError as exc:
            pins = {}
            print(f"release_run check: could not read the engine pins: {exc}", file=sys.stderr)
        engines = engine_report(pins, fetch)
    if not found:
        print("release_run check: PyPI lists no final bngsim release", file=sys.stderr)
        return ERROR
    code, _, found_lines = bngsim_step(pin, skipped, found,
                                       lambda: git_show(repo, ref, "published/index.json"))
    lines = found_lines + lines
    late = [r for r in engines if r["behind"]]
    if late:
        lines.append(f"reference engines behind their newest release: "
                     f"{', '.join(r['engine'] for r in late)} (bump them in pixi.toml / "
                     "src/bench/fetch.py; docs/release_run.md)")
        if code == NOTHING_TO_DO:
            code = ENGINES_BEHIND
    lines += engine_lines(engines)
    if code != NOTHING_TO_DO or not args.quiet:
        for ln in lines:
            say(ln)
    return code


# --------------------------------------------------------------------------- #
# bump
# --------------------------------------------------------------------------- #
def lock_changes(old: str, new: str) -> list[str]:
    """The package files pixi.lock gains and loses, by file name: ``+ name`` / ``- name``."""
    def files(text: str) -> set[str]:
        return {m.group(1).rsplit("/", 1)[-1]
                for m in re.finditer(r"^\s*- (?:pypi|conda): (\S+)$", text, re.M)}
    a, b = files(old), files(new)
    return [f"- {n}" for n in sorted(a - b)] + [f"+ {n}" for n in sorted(b - a)]


def mentions(root: Path, text: str) -> list[str]:
    """Tracked files outside the generated ones that still name ``text`` (the old pin),
    as ``path:line``, for the bump's reviewer."""
    done = SHELL.run(["git", "-C", str(root), "grep", "-n", "-F", "-e", text, "--",
                      ".", ":!pixi.lock", ":!published", ":!src/bench/_vendor", ":!tests"],
                     env=clean_env(), check=False)
    return [ln.split(":", 2)[0] + ":" + ln.split(":", 2)[1] for ln in done.out.splitlines()
            if ln.count(":") >= 2]


# What bump copies from bngsim at the release tag: (what it is, the tool, its record).
PARITY_CORE = ("parity_core", "tools/vendor_parity_core.py", "src/bench/_vendor/VENDOR.json")
DISCONTINUITY = ("the discontinuity suite", "tools/vendor_discontinuity.py",
                 "src/bench/_vendor/discontinuity/VENDOR.json")
# The suite's problem specs, which name its commit and count its points.
BUILD_SPECS = "tools/build_discontinuity_specs.py"
SPECS_DIR = "problems/standards"
# The SBML semantic set's graders: adapted copies, so no tool can refresh them.
GRADERS = "src/bench/standards/_vendor/VENDOR.json"


def vendor(wt: Path, version: str, what: tuple[str, str, str], log: Path) -> dict[str, Any]:
    """Copy one of bngsim's suites into the bump worktree at the release tag; return its
    record (VENDOR.json)."""
    name, tool, record = what
    done = SHELL.run([sys.executable, tool, "--ref", f"v{version}"], cwd=wt, env=clean_env(),
                     log=log, check=False)
    if done.returncode != 0:
        raise DriverError(f"could not vendor {name} at v{version} (see {log}); is the tag on "
                          f"lanl/bngsim? `git worktree remove {wt}`, then retry, or bump with "
                          "--no-vendor")
    got = json.loads((wt / record).read_text(encoding="utf-8"))
    say(f"re-vendored {name} at v{version} ({got.get('commit', '')[:12]})")
    return got


def graders_changed(wt: Path, version: str) -> tuple[str, list[str]] | None:
    """The ref the SBML graders were copied at, and the upstream files of theirs that
    differ at the release tag, for a person to carry over; None when there are none here
    or the tag's could not be read (said)."""
    path = wt / GRADERS
    if not path.is_file():
        return None
    rec = json.loads(path.read_text(encoding="utf-8"))
    changed = []
    try:
        for f in rec["files"].values():
            got = fetch_json(f"{GITHUB_API}/repos/{rec['source']}/contents/{f['upstream']}"
                             f"?ref=v{version}")
            body = base64.b64decode(got["content"])
            if hashlib.sha256(body).hexdigest() != f["upstream_sha256"]:
                changed.append(f["upstream"])
    except (DriverError, OSError, ValueError, KeyError, TypeError) as exc:
        say(f"could not compare the SBML graders with v{version}: {exc}")
        return None
    return rec["ref"], sorted(changed)


def _bump_script(partition: str, *, specs: bool = False) -> str:
    return "\n".join([
        "set -uo pipefail",
        f"S={STATE}",
        "pixi --version > $S/pixi-version.txt",
        'echo "== pixi lock"; pixi lock || exit 3',
        'echo "== pixi install"; pixi install --locked || exit 4',
        'echo "== precompile"; pixi run --frozen bench precompile > $S/precompile.txt 2>&1',
        'echo "== fetch-bionetgen"; pixi run --frozen bench fetch-bionetgen || exit 5',
        'echo "== fetch-catalyst"; pixi run --frozen bench fetch-catalyst || exit 5',
        # The re-vendored suite's specs, before anything reads them.
        *([f'echo "== discontinuity specs"; pixi run --frozen python {BUILD_SPECS} || exit 6']
          if specs else []),
        f'echo "== doctor ({partition})"',
        f"pixi run --frozen bench doctor > $S/doctor-{partition}.txt 2>&1",
        # The published index first: the new pin makes every published suite out of
        # date, so the pages the guard test checks (index.json, status.md) change with
        # the bump, and the tests must see them as the bump commits them.
        'echo "== published index"',
        "pixi run --frozen bench publish --index > $S/publish-index.txt 2>&1 || "
        "pixi run --frozen bench publish --index --offline >> $S/publish-index.txt 2>&1",
        'echo "== unit tests"',
        "pixi run --frozen test > $S/tests.txt 2>&1; echo $? > $S/tests.rc",
        "exit 0", ""])


def timing_doctor_file(cpart: str, tpart: str) -> str:
    """Where bump keeps doctor's output on a timing node: ``doctor-<partition>.txt``,
    unless the correctness doctor already writes that name (one partition for both)."""
    return f"doctor-{tpart}.txt" if tpart != cpart else f"doctor-{tpart}-timing.txt"


def cmd_bump(args: argparse.Namespace, releases=None) -> int:
    version = _version(args.version)
    repo = Path(args.repo).resolve()
    configs = configs_in(Path(args.configs or repo).resolve())
    ccfg, tcfg = load_yaml(configs[CORRECTNESS_CONFIG]), load_yaml(configs[TIMING_CONFIG])
    if not args.no_fetch:
        git(repo, "fetch", "--quiet", args.remote)
    base = args.base or f"{args.remote}/main"
    old_toml = git_show(repo, base, "pixi.toml") or ""
    pin = pinned_bngsim(old_toml)
    if pin == version:
        say(f"{base} already pins bngsim {version}: nothing to bump")
        return 0
    if pin is not None and release_key(version) <= release_key(pin):
        raise DriverError(f"{version} is not newer than the pin, {pin}")
    skipped = json.loads(git_show(repo, base, "published/skipped-releases.json") or "{}")
    if version in skipped:
        raise DriverError(f"bngsim {version} is skipped on purpose: {skipped[version]}")
    found = releases if releases is not None else pypi_releases()
    if version not in found:
        raise DriverError(f"bngsim {version} is not a final release on PyPI yet "
                          f"(newest: {found[-1] if found else 'none'})")

    home = runs_home(args)
    wt, branch = home / f"bump-bngsim-{version}", f"bump-bngsim-{version}"
    if wt.exists():
        raise DriverError(f"{wt} exists: finish or remove that bump first")
    git(repo, "worktree", "add", "--quiet", "-b", branch, str(wt), base)
    (wt / ".cache").symlink_to((repo / ".cache").resolve())
    state = wt / STATE
    (state / "logs").mkdir(parents=True, exist_ok=True)
    old_lock = (wt / "pixi.lock").read_text(encoding="utf-8")
    (wt / "pixi.toml").write_text(set_pin(old_toml, version), encoding="utf-8")
    say(f"pinned bngsim {version} in {wt / 'pixi.toml'} (was {pin})")
    # fit-net's PyBNF interpreter pins its own bngsim, which must be the environment's:
    # launch refuses a PyBNF on another bngsim.
    reqs = wt / PYBNF_REQUIREMENTS
    if reqs.is_file():
        reqs.write_text(set_requirement_pin(reqs.read_text(encoding="utf-8"), version),
                        encoding="utf-8")
        say(f"pinned bngsim {version} in {reqs}")

    vendored = suite = graders = None
    old_suite: dict[str, Any] = {}
    if not args.no_vendor:
        if (wt / DISCONTINUITY[2]).is_file():
            old_suite = json.loads((wt / DISCONTINUITY[2]).read_text(encoding="utf-8"))
        vendored = vendor(wt, version, PARITY_CORE, state / "logs" / "vendor.txt")
        suite = vendor(wt, version, DISCONTINUITY, state / "logs" / "vendor-discontinuity.txt")
        graders = graders_changed(wt, version)

    # Lock, install, doctor and the unit tests on a correctness node; doctor again on a
    # timing node. The outputs stay in the bump worktree's release-run/ (git-ignored).
    script = state / "bump-node.sh"
    script.write_text(_bump_script(ccfg.get("partition") or "correctness",
                                   specs=suite is not None), encoding="utf-8")
    SHELL.run(on_node(["bash", str(script)], wt, ccfg, INSTALL_MINUTES), cwd=wt,
              env=clean_env(), log=state / "logs" / "bump-node.txt", check=False)
    doctor = ["pixi", "run", "--frozen", "bench", "doctor"]
    cpart = ccfg.get("partition") or "correctness"
    tpart = tcfg.get("partition") or "timing"
    tfile = state / timing_doctor_file(cpart, tpart)
    if args.no_timing_doctor:
        tfile.write_text("not run (--no-timing-doctor)\n", encoding="utf-8")
    else:
        tdoc = SHELL.run(on_node(doctor, wt, tcfg, DOCTOR_MINUTES), cwd=wt, env=clean_env(),
                         check=False)
        tfile.write_text(tdoc.out + tdoc.err, encoding="utf-8")

    new_lock = (wt / "pixi.lock").read_text(encoding="utf-8")
    changes = lock_changes(old_lock, new_lock)
    ready = {}
    for part, p in ((cpart, state / f"doctor-{cpart}.txt"), (tpart, tfile)):
        text = p.read_text(encoding="utf-8") if p.exists() else ""
        key = part if part not in ready else f"{part} (timing)"
        ready[key] = ("READY" if re.search(r"^READY$", text, re.M) else
                      text.strip() if text.startswith("not run") else "NOT READY")
    rc_file = state / "tests.rc"
    tests_rc = rc_file.read_text().strip() if rc_file.exists() else "not run"
    tests_tail = ((state / "tests.txt").read_text(encoding="utf-8").strip().splitlines()[-1:]
                  if (state / "tests.txt").exists() else ["not run"])
    if new_lock == old_lock:
        raise DriverError(f"pixi lock did not change pixi.lock; see {state / 'logs/bump-node.txt'}")

    others = [c for c in changes if not re.search(r"[-+] bngsim-", c)]
    pixi_v = (state / "pixi-version.txt").read_text().strip() if (
        state / "pixi-version.txt").exists() else "pixi"
    body = [f"Bump the pinned build under test from {pin} to {version} and regenerate the",
            f"lock with `pixi lock` ({pixi_v}). " + (
                "Only bngsim's entries change." if not others else
                f"Besides bngsim, {len(others)} package files change: "
                + ", ".join(others[:8]) + (" ..." if len(others) > 8 else "") + "."), ""]
    paths = ["pixi.toml", "pixi.lock",
             *([str(PYBNF_REQUIREMENTS)] if (wt / PYBNF_REQUIREMENTS).is_file() else [])]
    if vendored is not None:
        changed = git(wt, "status", "--porcelain", "--", "src/bench/_vendor",
                      ":!src/bench/_vendor/discontinuity").splitlines()
        names = sorted({Path(ln[3:]).name for ln in changed} - {"VENDOR.json"})
        body += [f"Re-vendor the parity comparison core at the release tag v{version} (commit",
                 f"{vendored.get('commit', '')[:12]}). " + (
                     "No copied file differs." if not names else
                     "Copied files that differ: " + ", ".join(names) + "."), ""]
        paths.append("src/bench/_vendor")
    if suite is not None:
        old, new = old_suite.get("files") or {}, suite.get("files") or {}
        n = sum(old.get(k) != new.get(k) for k in {*old, *new})
        body += [f"Re-vendor the discontinuity suite at v{version} (was "
                 f"{old_suite.get('ref', 'not vendored')}): {n} of its {len(new)} files differ.",
                 f"Its problem specs are regenerated ({BUILD_SPECS}).", ""]
        paths.append(SPECS_DIR)
    if graders is not None and graders[1]:
        body += [f"The SBML semantic set's graders are adapted copies from {graders[0]}, and "
                 "upstream",
                 f"changed since: {', '.join(graders[1])}. Not carried over here.", ""]
    body += [f"bench doctor: {', '.join(f'{v} on a {k} node' for k, v in ready.items())}.",
             f"Unit tests: {tests_tail[0] if tests_tail else '?'} (exit {tests_rc})."]
    git(wt, "add", "--", *paths)
    staged = git(wt, "diff", "--cached", "--stat")
    say(staged)
    _commit(wt, f"Move to bngsim {version}", body)
    git(wt, "add", "--", "published")
    if git(wt, "diff", "--cached", "--name-only"):
        _commit(wt, f"Record bngsim {version} as the newest release in the published index", [
            "Regenerate published/README.md and index.json with bench publish --index, so",
            f"the index records the PyPI lookup that finds {version}. Every snapshot now also",
            f"gives bngsim {version} as a reason it is out of date, until the release run",
            "publishes it (docs/release_run.md)."])
    review = mentions(wt, pin) if pin else []
    was = str(old_suite.get("ref") or "")
    stale_refs = mentions(wt, was) if was and was not in (f"v{pin}", f"v{version}") else []
    pr = state / "PR.md"
    pr.write_text("\n".join([
        f"Move the build under test to bngsim {version}.", "", *body, "",
        "After merge: `tools/release_run.py launch " + version + "` (docs/release_run.md).",
        *(["", f"Still naming {pin} (review; change those that describe the pin):",
           *[f"- {r}" for r in review]] if review else []),
        *(["", f"Still naming {was}, the discontinuity suite's old tag (the same):",
           *[f"- {r}" for r in stale_refs]] if stale_refs else []), ""]), encoding="utf-8")
    say("")
    say(f"bump-bngsim-{version} committed in {wt}. Review, then:")
    say(f"  git -C {wt} push -u origin {branch}")
    say(f"  gh pr create --repo {PR_REPO} --base main --head {branch} "
        f"--title 'Move to bngsim {version}' --body-file {pr}")
    bad = ([f"doctor on {k}" for k, v in ready.items() if v == "NOT READY"]
           + (["tests"] if tests_rc != "0" else []))
    if bad:
        say(f"WARNING: not clean: {', '.join(bad)}; see {state}")
        return 1
    return 0


def _commit(wt: Path, subject: str, body: list[str]) -> None:
    msg = subject + "\n\n" + "\n".join(body).strip() + "\n"
    SHELL.run(["git", "-C", str(wt), "commit", "--quiet", "-F", "-"], env=clean_env(), input=msg)


# --------------------------------------------------------------------------- #
# Submitting the arrays
# --------------------------------------------------------------------------- #
def history_dirs(args: argparse.Namespace, own_results: Path, repo: Path) -> list[Path]:
    """Where earlier wall times are read (``--history``; by default every run's results
    in the runs home, this run's own too, and the checkout's)."""
    if getattr(args, "history", None):
        dirs = [Path(h).expanduser().resolve() for h in args.history]
    else:
        dirs = [d for h in homes_read(runs_home(args))
                for d in sorted(h.glob("run-bngsim-*/results"))]
        dirs += [own_results, repo / "results"]
    seen: list[Path] = []
    for d in dirs:
        if d.resolve() not in seen:
            seen.append(d.resolve())
    return seen


def record_peak(rec: dict[str, Any]) -> float | None:
    """A record's peak memory in bytes, by the one rule the runner plans with
    (``bench.memory.expected_peak``): its largest process's peak resident set and what
    its scratch directory held, with a run that was cut short before it reached its peak
    read as the lower bound it is. None for a record without a peak."""
    from bench import memory

    return memory.expected_peak(rec)


def record_peak_measured(rec: dict[str, Any]) -> float | None:
    """What the record's run actually held, with nothing read into it
    (``bench.memory.measured_peak``). A run that was cut short is reported by this and
    planned by ``record_peak``, so ``measured_peak_bytes`` stays a measurement."""
    from bench import memory

    return memory.measured_peak(rec)


def measured_seconds(dirs: list[Path]) -> dict[str, dict[str, Any]]:
    """Each job's newest measured wall time in the result records under ``dirs``, of any
    bngsim version (a record's job id names the job, not the build): ``{job id:
    {seconds, started, record}}``, with ``peak_bytes``, the peak memory of the newest
    record that measured it, where one did. Synthetic records (``estimate
    --assume-pass``) and records without a wall time are left out."""
    best: dict[str, dict[str, Any]] = {}
    peaks: dict[str, tuple[str, float, float | None]] = {}
    for d in dirs:
        if not d.is_dir():
            continue
        for kind in ("correctness", "timing"):
            for path in d.rglob(f"{kind}.json"):
                try:
                    rec = json.loads(path.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    continue
                if not isinstance(rec, dict):
                    continue
                jid, wall = rec.get("job_id"), rec.get("wall_seconds")
                if (not isinstance(jid, str) or rec.get("synthetic") or isinstance(wall, bool)
                        or not isinstance(wall, (int, float)) or wall <= 0):
                    continue
                when = rec.get("started") or dt.datetime.fromtimestamp(
                    path.stat().st_mtime, dt.UTC).isoformat()
                if jid not in best or str(when) > str(best[jid]["started"]):
                    best[jid] = {"seconds": float(wall), "started": str(when),
                                 "record": str(path)}
                peak = record_peak(rec)
                if peak is not None and (jid not in peaks or str(when) > peaks[jid][0]):
                    peaks[jid] = (str(when), peak, record_peak_measured(rec))
    for jid, (_, peak, held) in peaks.items():
        best[jid]["peak_bytes"] = peak
        # What that record measured, where it is not what the job is planned at: a run
        # that was cut short is planned at a multiple of it (``memory.truncated``).
        if held is not None and held != peak:
            best[jid]["measured_peak_bytes"] = held
    return best


def planning_estimates(measured: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """What ``bench submit --estimates`` reads: each measured job at HISTORY_FACTOR times
    its newest wall time (bench plans the larger of that and its spec's estimate), and
    at HISTORY_FACTOR times the memory its record expects it to hold (each array task's
    ``bench run`` bounds its workers by it, ``bench.memory``). ``measured_peak_bytes``
    is what that record measured, which for a run that was cut short is less than what
    the job is planned at (``memory.truncated``)."""
    return {jid: {"seconds": round(HISTORY_FACTOR * m["seconds"], 1),
                  "measured_seconds": round(m["seconds"], 1), "started": m["started"],
                  "record": m["record"],
                  **({"peak_bytes": round(HISTORY_FACTOR * m["peak_bytes"]),
                      "measured_peak_bytes": round(m.get("measured_peak_bytes")
                                                   or m["peak_bytes"])}
                     if m.get("peak_bytes") else {})}
            for jid, m in sorted(measured.items())}


def newly_timed(history: dict[str, Any], current: dict[str, Any]) -> list[str]:
    """The engines a timing job will time that ``history``, the timing record its
    estimate is from, did not: each one that record left out (``<name>_error``: it failed
    in that run's correctness job, or in the timing's own trial) whose verdict in
    ``current``, this run's record of the timing job's correctness job, passed with no
    error beside it."""
    verdicts = current.get("verdicts")
    verdicts = verdicts if isinstance(verdicts, dict) else {}
    left = {k[:-len("_error")] for k, v in history.items()
            if k.endswith("_error") and k != "bngsim_error" and v}
    return sorted(e for e in left if isinstance(verdicts.get(e), dict)
                  and verdicts[e].get("passed") is True and not current.get(f"{e}_error"))


def _seconds_of(v: Any) -> float | None:
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0 \
        else None


def cold_seconds(current: dict[str, Any], engine: str) -> float:
    """An engine's cold build and first solve in a correctness record
    (``measurements.references``, or the PSA harness's ``measurements.engines``), or,
    where the record has none for it, the whole job's wall time, which holds it."""
    m = current.get("measurements")
    for field in ("references", "engines"):
        engines = m.get(field) if isinstance(m, dict) else None
        rec = engines.get(engine) if isinstance(engines, dict) else None
        seconds = _seconds_of(rec.get("cold_seconds")) if isinstance(rec, dict) else None
        if seconds is not None:
            return seconds
    return _seconds_of(current.get("wall_seconds")) or 0.0


def out_of_date(est: dict[str, dict[str, Any]], results: Path) -> dict[str, dict[str, Any]]:
    """The timing jobs among ``est`` (``planning_estimates``) whose estimate is out of
    date by this run's correctness records, in ``results``: each with the engines it will
    time that the record of its estimate did not (``newly_timed``), their cold seconds in
    this run's correctness job, the seconds it is planned at instead
    (``NEW_ENGINE_RUNS``), and whether the new engines are most of that
    (``mostly_new``: more than STALE_LONG_SHARE of it)."""
    out: dict[str, dict[str, Any]] = {}
    for jid, e in est.items():
        if not jid.endswith("/timing") or not e.get("record"):
            continue
        history = read_json(Path(e["record"]))
        current = read_json(results / f"{jid[:-len('timing')]}correctness.json")
        new = newly_timed(history, current) if history and current else []
        if new:
            cold = {n: round(cold_seconds(current, n), 1) for n in new}
            added = HISTORY_FACTOR * NEW_ENGINE_RUNS * sum(cold.values())
            seconds = float(e["seconds"]) + added
            out[jid] = {"engines": new, "cold_seconds": cold, "seconds": round(seconds, 1),
                        "mostly_new": added > STALE_LONG_SHARE * seconds}
    return out


def stale_why(entry: dict[str, Any]) -> str:
    """Why an estimate is out of date, from its ``out_of_date`` entry."""
    names = entry.get("engines") or []
    cold = entry.get("cold_seconds") or {}
    return (f"{' and '.join(names)} passed this run's correctness job but "
            f"{'were' if len(names) > 1 else 'was'} not timed in the run its estimate is "
            "from (cold " + ", ".join(f"{n} {cold.get(n, 0):g} s" for n in names) + ")")


def _bench_reads_estimates(root: Path) -> bool:
    """Whether the harness at ``root`` has ``bench submit --estimates`` (a run frozen at a
    commit from before it does not)."""
    try:
        return '"--estimates"' in (root / "src" / "bench" / "cli.py").read_text(encoding="utf-8")
    except OSError:
        return False


def _bench_takes(root: Path, flag: str) -> bool:
    """Whether the harness at ``root`` has ``bench submit``'s option ``flag`` (a run
    frozen at an older commit may not)."""
    try:
        return f'"{flag}"' in (root / "src" / "bench" / "cli.py").read_text(encoding="utf-8")
    except OSError:
        return False


def share_of(config: Path | None) -> int | None:
    """The nodes an array on ``config`` may hold at once: its max_concurrent (the
    track's share, ``write_node_limits``), or None."""
    if config is None:
        return None
    n = load_yaml(config).get("max_concurrent")
    return int(n) if isinstance(n, int) and n > 0 else None


def spread_argv(run: "Run", config: Path | None) -> list[str]:
    """``--spread N`` for an array on ``config``: its tasks as short as packing them
    into the nodes it may hold at once allows (when the harness has it)."""
    n = share_of(config)
    return ["--spread", str(n)] if n and n > 1 and _bench_takes(run.path, "--spread") else []


_SET_ASIDE = re.compile(r"^set aside \d+ units longer than [^\n]*:\n((?:  \S.*\n?)+)", re.M)


def set_aside_units(text: str) -> list[list[str]]:
    """The units ``bench submit --set-aside-seconds`` names (``a + b``, one a line)."""
    m = _SET_ASIDE.search(text or "")
    return [ln.strip().split(" + ") for ln in m.group(1).splitlines() if ln.strip()] if m else []


_TOO_LONG_NAMED = re.compile(r"^too long for one allocation \(\d+\):\n((?:  \S.*\n?)+)", re.M)


def too_long_named(text: str) -> list[list[str]]:
    """The units ``bench submit --skip-long`` names as too long for one allocation."""
    m = _TOO_LONG_NAMED.search(text or "")
    return [ln.strip().split(" + ") for ln in m.group(1).splitlines() if ln.strip()] if m else []


def unit_prefix(task_id: str) -> str:
    """What selects a unit's jobs, of either kind: ``capability/problem/engines/setting/``."""
    return task_id.split("#", 1)[0].rsplit("/", 1)[0] + "/"


def estimates_file(run: "Run", role: str, kind: str) -> Path | None:
    """This round's planning estimates for ``kind`` (release-run/estimates-<role>-rN.json),
    from the run's history directories; None when there is none to give, or the run's
    harness cannot read them."""
    if not _bench_reads_estimates(run.path):
        return None
    dirs = [Path(d) for d in run.manifest.get("history") or []]
    est = {j: e for j, e in planning_estimates(measured_seconds(dirs)).items()
           if kind is None or j.endswith("/" + kind)}
    if not est:
        return None
    # A timing estimate this run's correctness results put out of date: planned at more,
    # and marked, so that a job whose new engines are most of it goes to the long config
    # (``submit_phase``).
    for jid, why in out_of_date(est, run.results or run.path / "results").items():
        est[jid] = {**est[jid], "seconds": why["seconds"],
                    "out_of_date": {k: why[k] for k in ("engines", "cold_seconds",
                                                        "mostly_new")}}
    path = run.state / f"estimates-{role}-r{run.round}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    write_atomic(path, json.dumps(est, indent=1) + "\n")
    return path


# sacct states of a job that has not ended.
ACTIVE_STATES = {"PENDING", "RUNNING", "REQUEUED", "REQUEUE_HOLD", "REQUEUE_FED", "SUSPENDED",
                 "CONFIGURING", "COMPLETING", "RESIZING", "SIGNALING", "STAGE_OUT", "STOPPED"}


def active_submissions(run: "Run") -> list[str]:
    """The run's Slurm jobs (any round) with a task that has not ended, by sacct."""
    return active_ids(run.manifest)


def ran_before(run: "Run", role: str) -> dict[str, str]:
    """The jobs an earlier round of this run submitted for ``role`` (or its long config)
    in an array that has ended, by job id, each with what happened (cut at the
    deadline, as the array log says, or only listed): a job among them with no current
    result goes to the long config. An array still pending or running is left out: its
    jobs may yet store their results."""
    out: dict[str, str] = {}
    try:
        active = set(active_submissions(run))
    except DriverError as exc:
        # This only routes jobs to the long config, and every one is submitted either
        # way: a resume refused while arrays were active, so the earlier rounds'
        # arrays are taken for ended, rather than losing the round's submission.
        run.event(f"{exc}; the earlier rounds' arrays are taken for ended")
        active = set()
    # A model with a node of its own ran in the "own" arrays: one that left no result
    # there is escalated as one the correctness arrays left.
    roles = (role, f"{role}-long", *(("own", "own-long") if role == "correctness" else ()))
    for e in run.manifest.get("submissions") or []:
        if (e.get("role") not in roles or not e.get("job_id")
                or e["job_id"] in active or not e.get("dir")
                or int(e.get("round") or 1) >= run.round):
            continue
        d = Path(e["dir"]) if Path(e["dir"]).is_absolute() else run.path / e["dir"]
        for t in sorted((d / "tasks").glob("*.txt")):
            for ln in t.read_text(encoding="utf-8").splitlines():
                if ln.strip():
                    out.setdefault(ln.strip().split("#", 1)[0],
                                   f"ran in round {e.get('round', 1)} ({e['role']}, job "
                                   f"{e['job_id']}) and left no result")
        for log in sorted((d / "logs").glob("*.out")):
            for ln in log.read_text(encoding="utf-8", errors="replace").splitlines():
                m = re.search(r"\] CUT (?:\(deadline\) )?(\S+)", ln)
                if m:
                    out[m.group(1).split("#", 1)[0]] = (
                        f"cut at the deadline in round {e.get('round', 1)} ({e['role']}, job "
                        f"{e['job_id']})")
    return out


def parse_submit(text: str) -> dict[str, Any]:
    """What `bench submit` printed: the submission directory it wrote, the Slurm job id,
    and how many timing jobs it left waiting."""
    out: dict[str, Any] = {"directory": None, "job_id": None, "waiting": 0, "too_long": 0}
    for ln in text.splitlines():
        if m := re.match(r"^wrote (\S+)$", ln):
            out["directory"] = m.group(1)
        elif m := re.match(r"^submitted Slurm job (\S+);", ln):
            out["job_id"] = m.group(1)
        elif m := re.match(r"^not submitted: (\d+) timing jobs", ln):
            out["waiting"] = int(m.group(1))
        elif m := re.match(r"^nothing to run: .*\((\d+) too long for one allocation", ln):
            out["too_long"] = int(m.group(1))
    return out


def _seconds(limit: str) -> int:
    m = re.fullmatch(r"(?:(\d+)-)?(\d+)(?::(\d+))?(?::(\d+))?", limit.strip())
    if not m:
        raise DriverError(f"not a Slurm time limit: {limit!r}")
    d, a, b, c = m.groups()
    if d is not None:
        return int(d) * 86400 + int(a) * 3600 + int(b or 0) * 60 + int(c or 0)
    if c is not None:
        return int(a) * 3600 + int(b) * 60 + int(c)
    return int(a) * 60 + int(b or 0)


def summarize_plan(sub_dir: Path) -> dict[str, Any]:
    plan = json.loads((sub_dir / "plan.json").read_text(encoding="utf-8"))
    cfg = plan.get("config") or {}
    est = [t["est_seconds"] for t in plan["tasks"]]
    listed = [tid for t in plan["tasks"] for tid in t["jobs"]]
    return {"tasks": len(est), "jobs": len({tid.split("#", 1)[0] for tid in listed}),
            "entries": len(listed),
            "est_node_hours": round(sum(est) / 3600, 2),
            "alloc_node_hours": round(len(est) * _seconds(cfg.get("time_limit", "0")) / 3600, 2),
            "longest_task_hours": round(max(est) / 3600, 2) if est else 0.0,
            "partition": cfg.get("partition"), "qos": cfg.get("qos"),
            "time_limit": cfg.get("time_limit"), "long": plan.get("long") or [],
            "waiting": len(plan.get("waiting") or [])}


def test_only(script: Path, extra: list[str] | None = None) -> str:
    """sbatch's verdict on ``script`` without submitting it: its first line of output
    (``Job N to start at ...``), or the error, and the options it was given."""
    done = SHELL.run(["sbatch", "--test-only", *(extra or []), str(script)], env=clean_env(),
                     check=False)
    text = (done.err + done.out).strip().splitlines()
    first = (text[0] if text else "") + (f" [{' '.join(extra)}]" if extra else "")
    return ("accepted: " if done.returncode == 0 else f"REFUSED ({done.returncode}): ") + first


def _submit(run: Run, *, kind: str | None, role: str, config: Path, patterns: list[str],
            estimates: Path | None = None, extra: list[str] | None = None) -> dict:
    out = run.path / "slurm" / role
    argv = ["submit", *(["--kind", kind] if kind else []), "--skip-long", "--config",
            str(config), "--out", str(out), *(extra or []),
            *(["--estimates", str(estimates)] if estimates else []), *patterns]
    if run.dry:
        argv.insert(1, "--dry-run")
    done = run.run_bench(argv, log=f"submit-{role}-r{run.round}.txt")
    got = parse_submit(done.out)
    entry: dict[str, Any] = {"role": role, "round": run.round, "kind": kind or "both",
                             "config": config.name, "submitted": now(),
                             "job_id": got["job_id"], "waiting": got["waiting"]}
    if got["directory"] is None:
        entry["nothing"] = True
        if got["too_long"]:
            entry["too_long"] = got["too_long"]  # every unit left was too long for it
        return entry
    sub_dir = Path(got["directory"])
    entry["dir"] = str(sub_dir.relative_to(run.path)) if sub_dir.is_relative_to(run.path) \
        else str(sub_dir)
    entry.update(summarize_plan(sub_dir))
    if run.dry:
        entry["job_id"] = None
        if run.test_only:
            entry["test_only"] = test_only(sub_dir / "submit.sbatch")
    return entry


_TOO_LONG = re.compile(r"problems are estimated to take longer than one allocation "
                       r"\([^)]*\):\n((?:  \S.*\n?)+)")


def too_long_units(run: Run, *, kind: str, role: str, config: Path, patterns: list[str],
                   estimates: Path | None = None) -> list[list[str]]:
    """The units of ``patterns`` too long for one allocation of ``config``, by name
    ([] when they cannot be read): bench submit without --skip-long refuses them and
    names each (by its task ids, ``a + b``; a harness from before that names a unit by
    its first job, or the correctness job a timing unit waits on), and a dry run
    writes nothing."""
    done = run.run_bench(["submit", "--kind", kind, "--dry-run", "--config", str(config),
                          "--out", str(run.path / "slurm" / "plan" / f"{role}-too-long"),
                          *(["--estimates", str(estimates)] if estimates else []), *patterns],
                         check=False, log=f"too-long-{role}-{config.stem}-r{run.round}.txt")
    m = _TOO_LONG.search(done.err + done.out)
    return [ln.strip().split(" + ") for ln in m.group(1).splitlines() if ln.strip()] if m else []


def submit_phase(run: Run, *, kind: str, role: str, config: Path, long_config: Path | None,
                 patterns: list[str], budget: float | None = None,
                 own_configs: tuple[Path | None, Path | None] | None = None,
                 exclude: tuple[str, ...] = ()) -> list[dict]:
    """Submit one kind of job: one array on ``config``, and the units too long for it in
    a second array on ``long_config`` (a job split into parts goes there whole, so no
    part of it runs twice). Units too long for both are recorded in ``cannot_fit``.

    Every job is planned at its spec's estimate or at HISTORY_FACTOR times the newest
    wall time measured for it (``estimates_file``), whichever is more, so a job that
    took longer than its estimate before is planned as long. On a resumed round, a job
    an earlier round ran that still has no current result (cut at the deadline, or its
    task ended without it) goes to ``long_config`` too, whatever its estimate. Each
    submission is in the manifest (saved) as soon as it is made.

    Each array is packed over the nodes it may hold at once (``spread_argv``), so its
    tasks are as short as that allows. With ``budget`` (seconds; correctness), a unit
    planned longer -- or too long for ``config``, or one an earlier round left without
    a result -- is a model with a node of its own (``submit_own``): an array on
    ``own_configs`` (the timing configs) whose task runs its correctness and then its
    timing, which the chain job does not wait for. ``exclude`` names units (their
    ``unit_prefix``) to leave out (the chain: the models with a node of their own)."""
    est = estimates_file(run, role, kind)
    plan_out = run.path / "slurm" / "plan" / role
    own_on = bool(budget) and own_configs is not None and own_configs[0] is not None and \
        _bench_takes(run.path, "--set-aside-seconds")
    aside_argv = ["--set-aside-seconds", f"{budget:g}"] if own_on else []
    done = run.run_bench(["submit", "--kind", kind, "--dry-run", "--skip-long", "--config",
                          str(config), "--out", str(plan_out), *aside_argv,
                          *(["--estimates", str(est)] if est else []), *patterns],
                         log=f"plan-{role}-r{run.round}.txt")
    got = parse_submit(done.out)
    aside = set_aside_units(done.out) if own_on else []
    entries: list[dict] = []

    def add(e: dict) -> None:
        entries.append(e)
        run.manifest.setdefault("submissions", []).append(e)
        run.save()
        what = "nothing to run" if e.get("nothing") else (
            f"{e['jobs']} jobs ({e['entries']} task entries) in {e['tasks']} tasks, "
            f"est {e['est_node_hours']} node-h "
            f"({e['partition']}, qos {e['qos']}), job {e['job_id'] or 'not submitted'}")
        run.event(f"{e['role']} (round {run.round}): {what}")

    def cannot_fit(units: list, limit: Path) -> None:
        run.manifest.setdefault("cannot_fit", []).append(
            {"role": role, "round": run.round, "units": units,
             "why": f"longer than one allocation of {limit.name}"})
        run.save()

    def too_long(n: int, cfg: Path, sent: list[str]) -> None:
        """``n`` units of ``sent`` too long for ``cfg``, which packed none of them (bench
        submit then only counts them): named by a dry run without --skip-long."""
        units = too_long_units(run, kind=kind, role=role, config=cfg, patterns=sent,
                               estimates=est)
        cannot_fit(units or [[f"{n} unit{'s' if n != 1 else ''} (bench submit names them "
                              "without --skip-long)"]], cfg)

    def long_left(e: dict, sent: list[str]) -> None:
        """What the long config could not take: listed in its plan when it packed
        something; when it packed nothing, every unit left."""
        if e.get("long"):
            cannot_fit(e["long"], long_config)
        elif e.get("nothing") and e.get("too_long"):
            too_long(e["too_long"], long_config, sent)

    if got["directory"] is None and own_on and (aside or got["too_long"]):
        # Every unit left has a node of its own (a split one too: nothing else is left).
        for e in submit_own(run, aside + too_long_named(done.out), own_configs,
                            estimates_file(run, "own", None)):
            add(e)
        return entries
    if got["directory"] is None:
        # Nothing fits the normal config. Whatever is too long for it is all that is left.
        if got["too_long"] and long_config is not None:
            e = _submit(run, kind=kind, role=f"{role}-long", config=long_config,
                        patterns=patterns, estimates=est)
            add(e)
            long_left(e, patterns)
        else:
            if got["too_long"]:
                too_long(got["too_long"], config, patterns)
            add({"role": role, "round": run.round, "kind": kind, "config": config.name,
                 "nothing": True, "waiting": got["waiting"], "submitted": now()})
        return entries
    plan = json.loads((Path(got["directory"]) / "plan.json").read_text(encoding="utf-8"))
    raised = plan.get("estimates") or {}
    if raised:
        run.event(f"{role} (round {run.round}): {len(raised)} jobs planned at "
                  f"{HISTORY_FACTOR:g} x an earlier run's wall time, more than their estimate")
    long_units = plan.get("long") or []
    long_ids = sorted({t.split("#", 1)[0] for u in long_units for t in u})
    planned = sorted({t.split("#", 1)[0] for task in plan["tasks"] for t in task["jobs"]})
    if exclude:
        planned = [j for j in planned if not j.startswith(exclude)]
        long_ids = [j for j in long_ids if not j.startswith(exclude)]
        long_units = [u for u in long_units if not u[0].startswith(exclude)]
    again = ran_before(run, role) if run.round > 1 and long_config is not None else {}
    # The set-aside units too: a model cut in its own task goes long as well.
    forced = sorted(j for j in {*planned, *(t.split("#", 1)[0] for u in aside for t in u)}
                    if j in again)
    if forced:
        long_ids = sorted(set(long_ids) | set(forced))
        run.manifest.setdefault("sent_long", []).extend(
            {"role": role, "round": run.round, "job": j, "why": again[j]} for j in forced)
        run.event(f"{role} (round {run.round}): {len(forced)} jobs an earlier round ran without "
                  "a result go to " + ("a node of their own on the long timing config"
                                       if own_on else long_config.name) + ": " + "; ".join(
                      f"{j} ({again[j]})" for j in forced))
    # A timing job whose estimate this run's correctness results put out of date, whose
    # new engines are most of it, and which is planned at more than STALE_LONG_FILL of a
    # normal allocation (``out_of_date``), goes to the long config too, whatever its
    # estimate says: the estimate is mostly a guess, and too near the limit to trust.
    fill = STALE_LONG_FILL * _seconds(str(load_yaml(config).get("time_limit") or "0")) \
        if est and long_config is not None else 0.0
    stale = {j: e["out_of_date"] for j, e in (read_json(est) or {}).items()
             if (e.get("out_of_date") or {}).get("mostly_new") and j in planned
             and j not in again and float(e.get("seconds") or 0) > fill} \
        if est and long_config is not None else {}
    if stale:
        long_ids = sorted(set(long_ids) | set(stale))
        why = {j: stale_why(w) for j, w in stale.items()}
        run.manifest.setdefault("sent_long", []).extend(
            {"role": role, "round": run.round, "job": j, "why": why[j]} for j in sorted(stale))
        run.event(f"{role} (round {run.round}): {len(stale)} jobs whose estimate is out of "
                  f"date go to {long_config.name}: "
                  + "; ".join(f"{j} ({why[j]})" for j in sorted(stale)))
    if own_on and (aside or long_ids):
        # The models planned past the budget, too long for the normal config, or left
        # without a result: each with a node of its own (correctness, then timing). A
        # model whose job is split into parts keeps the old way (its parts side by side
        # in the arrays, the long config whole), so no part runs twice.
        def split(u: list[str]) -> bool:
            return any("#" in t for t in u)
        parted = {t.split("#", 1)[0] for task in plan["tasks"] for t in task["jobs"] if "#" in t}
        parted |= {t.split("#", 1)[0] for u in aside + long_units if split(u) for t in u}
        # One an earlier round left without a result goes long, wherever it ran.
        long_forced = sorted(j for j in forced if j not in parted)
        own = [u for u in aside + long_units if not split(u)
               and u[0].split("#", 1)[0] not in set(long_forced)]
        keep_long = sorted({t.split("#", 1)[0] for u in long_units if split(u) for t in u}
                           | {j for j in forced if j in parted})
        own_ids = {t.split("#", 1)[0] for u in own for t in u} | set(long_forced) | set(keep_long)
        normal = [j for j in planned if j not in own_ids]
        normal += sorted({t.split("#", 1)[0] for u in aside if split(u) for t in u})
        if normal:
            add(_submit(run, kind=kind, role=role, config=config, patterns=normal,
                        estimates=est, extra=spread_argv(run, config)))
        if keep_long and long_config is not None:
            add(_submit(run, kind=kind, role=f"{role}-long", config=long_config,
                        patterns=keep_long, estimates=est, extra=spread_argv(run, long_config)))
        both = estimates_file(run, "own", None)
        for e in submit_own(run, own, own_configs, both, long_first=[[j] for j in long_forced]):
            add(e)
        return entries
    normal = patterns if not long_ids and not exclude else \
        [j for j in planned if j not in set(long_ids)]
    if normal:
        add(_submit(run, kind=kind, role=role, config=config, patterns=normal, estimates=est,
                    extra=spread_argv(run, config)))
    if long_ids and long_config is not None:
        e = _submit(run, kind=kind, role=f"{role}-long", config=long_config, patterns=long_ids,
                    estimates=est, extra=spread_argv(run, long_config))
        add(e)
        long_left(e, long_ids)
    elif long_units:
        cannot_fit(long_units, config)
    return entries


def own_config(run: Run, config: Path) -> Path:
    """``config`` for the models with a node of their own: without max_concurrent, so
    each model has its node at once (beside the track's share; Slurm's per-user limit
    still holds, and a task past it waits)."""
    import yaml

    data = {k: v for k, v in load_yaml(config).items() if k != "max_concurrent"}
    path = run.state / f"own-{config.name}"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"# Written by tools/release_run.py: {config.name} with no max_concurrent, "
                    "for the models with a node of their own.\n"
                    + yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return path


def submit_own(run: Run, units: list[list[str]], configs: tuple[Path | None, Path | None],
               estimates: Path | None, long_first: list[list[str]] | None = None
               ) -> list[dict]:
    """The models with a node of their own: one array (each unit's correctness and
    timing jobs, one unit a task, on the timing nodes: ``configs`` are the timing
    configs), and the units too long for it in a second one on the long timing config.
    A task times its model as soon as its correctness has passed; the chain job does
    not wait for these arrays (the run report says they are still running), and a
    collect job writes the report again once they end (``_submit_own_collect``). Each
    model and why is in RUN.json's ``own_node``."""
    normal, long = configs
    prefixes = sorted({unit_prefix(u[0]) for u in units})
    # Jobs an earlier round ran without a result: straight to the long config.
    first = sorted({unit_prefix(u[0]) for u in long_first or []} - set(prefixes))
    if not prefixes and not first:
        return []
    budget = run.manifest.get("model_budget_hours", MODEL_BUDGET_HOURS)
    run.manifest.setdefault("own_node", []).extend(
        [{"round": run.round, "unit": p, "why": f"planned past the per-model budget of "
          f"{budget:g} h, or too long for one allocation"} for p in prefixes]
        + [{"round": run.round, "unit": p, "why": "an earlier round ran it without a result"}
           for p in first])
    run.event(f"own node (round {run.round}): {len(prefixes) + len(first)} models with a node "
              "of their own: " + ", ".join(p.rstrip("/") for p in prefixes + first))
    one = ["--task-seconds", "1"] if _bench_takes(run.path, "--task-seconds") else []
    entries = []
    left: list[str] = list(first)
    if prefixes:
        e = _submit(run, kind=None, role="own", config=own_config(run, normal),
                    patterns=prefixes, estimates=estimates, extra=one)
        entries.append(e)
        # Packed nothing: every model was too long for it (none has a current result).
        left += prefixes if e.get("nothing") else sorted(
            {unit_prefix(u[0]) for u in e.get("long") or []})
    fit_none = []
    if left and long is not None:
        e = _submit(run, kind=None, role="own-long", config=own_config(run, long),
                    patterns=sorted(set(left)), estimates=estimates, extra=one)
        entries.append(e)
        fit_none = sorted(set(left)) if e.get("nothing") else sorted(
            {unit_prefix(u[0]) for u in e.get("long") or []})
    elif left:
        fit_none = sorted(set(left))
    if fit_none:
        run.manifest.setdefault("cannot_fit", []).append(
            {"role": "own", "round": run.round, "units": [[p] for p in fit_none],
             "why": f"longer than one allocation of {(long or normal).name}"})
    # The other track sets these nodes aside too (``other_track``).
    for e in entries:
        q = (load_yaml(normal if e["role"] == "own" else long) or {}).get("qos")
        share = (run.manifest.get("nodes") or {}).get(str(q))
        if isinstance(share, dict) and e.get("tasks"):
            share["own_nodes"] = int(share.get("own_nodes") or 0) + int(e["tasks"])
    return entries


def job_script(path: Path, *, name: str, cfg: dict[str, Any], time_limit: str, log: Path,
               lines: list[str], mail: str | None, what: str,
               mail_user: str | None = None) -> Path:
    """A small sbatch script (the chain or collect job) on ``cfg``'s nodes."""
    sb = [f"--job-name={name}", f"--time={time_limit}", "--nodes=1", "--ntasks=1",
          "--cpus-per-task=4", f"--output={log}"]
    for key in ("partition", "account", "qos", "constraint"):
        if cfg.get(key):
            sb.append(f"--{key}={cfg[key]}")
    if mail:
        sb.append(f"--mail-type={mail}")
        if mail_user:
            sb.append(f"--mail-user={mail_user}")
    body = ["#!/bin/bash", *(f"#SBATCH {x}" for x in sb), f"# {what}",
            f"# Written by tools/release_run.py at {now()}.", "set -euo pipefail",
            *[str(x) for x in cfg.get("setup") or []], *lines, ""]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(body), encoding="utf-8")
    return path


def sbatch(run: Run, script: Path, depends: list[str], role: str) -> dict[str, Any]:
    """Submit (or, dry, only check) a chain or collect job, after ``depends``."""
    dep = [f"--dependency=afterany:{':'.join(depends)}"] if depends else []
    entry: dict[str, Any] = {"role": role, "round": run.round, "script": str(
        script.relative_to(run.path)), "dependency": dep[0].split("=", 1)[1] if dep else None,
        "submitted": now(), "job_id": None}
    if run.dry:
        if run.test_only:
            # A dry run has no arrays to depend on; this allocation stands in for them.
            stand_in = os.environ.get("SLURM_JOB_ID")
            entry["test_only"] = test_only(script, [f"--dependency=afterany:{stand_in}"]
                                           if depends and stand_in else [])
    else:
        done = SHELL.run(["sbatch", "--parsable", *dep, str(script)], env=clean_env())
        m = re.match(r"^(\d+)", done.out.strip())
        if not m:
            raise DriverError(f"could not read a job id from sbatch: {done.out!r}")
        entry["job_id"] = m.group(1)
    run.manifest.setdefault("submissions", []).append(entry)
    run.event(f"{role} (round {run.round}): job {entry['job_id'] or 'not submitted'}"
              + (f", after {entry['dependency']}" if dep else ""))
    return entry


def _ids(run: Run, roles: tuple[str, ...], round_: int | None = None) -> list[str]:
    """The Slurm job ids of ``roles``' submissions (of round ``round_``); in a dry run,
    ``DRY`` for each that would have been submitted."""
    out = []
    for e in run.manifest.get("submissions") or []:
        if e["role"] not in roles or (round_ is not None and e.get("round") != round_):
            continue
        if e.get("job_id"):
            out.append(e["job_id"])
        elif run.dry and e.get("dir"):
            out.append("DRY")
    return out


def _driver(run: Run, *argv: str) -> list[str]:
    cmd = [*run.python, "tools/release_run.py", *argv, "--run", str(run.path)]
    if run.results is not None:
        cmd += ["--results", str(run.results)]
    return cmd


# --------------------------------------------------------------------------- #
# launch
# --------------------------------------------------------------------------- #
def cmd_launch(args: argparse.Namespace) -> int:
    version = _version(args.version)
    repo = Path(args.repo).resolve()
    configs = configs_in(Path(args.configs or repo).resolve())
    parse_nodes(args.nodes, auto=args.resume), parse_nodes(args.total)  # a bad one stops here
    if not in_allocation() and not args.here:
        return reexec_on_node(args, load_yaml(configs[CORRECTNESS_CONFIG]), INSTALL_MINUTES)
    run = Run(run_path(args, version), dry=args.dry_run, test_only=args.test_only,
              results=Path(args.results).resolve() if args.results else None)
    if (run.path / MANIFEST).exists():
        if not args.resume:
            raise DriverError(f"{run.path / MANIFEST} exists: `launch {version} --resume` submits "
                              "what is left of that run")
        run.load()
        if bool(run.manifest.get("dry_run")) != run.dry:
            raise DriverError(
                f"{run.path / MANIFEST} holds a dry run: `git worktree remove --force "
                f"{run.path}`, then launch {version} (a dry run belongs in `launch --dry-run "
                "--run DIR`)" if run.manifest.get("dry_run") else
                f"{run.path / MANIFEST} holds a real run: a dry --resume would move its round "
                "under its jobs; `launch --dry-run --run DIR` makes a dry run elsewhere")
        head = git(run.path, "rev-parse", "HEAD")
        if head != run.manifest["commit"]:
            raise DriverError(f"{run.path} is at {head}, not the run's {run.manifest['commit']}")
        kept = (run.manifest.get("timing_pool") or {}).get("constraint")
        if args.timing_pool and args.timing_pool not in (kept, POOL_CONFIGURED):
            raise DriverError(f"the run's timing pool is {kept or 'its timing config'}: every "
                              "timing job of a run runs on one CPU model, so --resume keeps it")
        if not run.dry:
            active = active_submissions(run)
            if active and not args.allow_running:
                raise DriverError(
                    f"jobs of this run are still pending or running ({', '.join(active)}): "
                    "resume once they end (`status` shows them), or give --allow-running to "
                    "submit what has no result yet alongside them (it may then run twice)")
        run.manifest["round"] = run.round + 1
        run.event(f"resume: round {run.round}")
        plan_run_nodes(run, args, again=True)
        # A launch that stopped before its environment was ready installs it now.
        ready = run.manifest.get("prepared") or any(
            e.get("job_id") for e in run.manifest.get("submissions") or [])
        _prepare_env(run, args, install=not ready)
        run.manifest["prepared"] = run.manifest.get("prepared") or now()
    else:
        if args.resume:
            raise DriverError(f"no run to resume at {run.path}")
        if not args.no_fetch:
            git(repo, "fetch", "--quiet", args.remote)
        ref = args.commit or f"{args.remote}/main"
        commit = git(repo, "rev-parse", "--verify", f"{ref}^{{commit}}")
        pin = pinned_bngsim(git_show(repo, commit, "pixi.toml") or "")
        if pin != version and not args.any_pin:
            raise DriverError(f"{commit[:12]} pins bngsim {pin}, not {version}: merge the bump "
                              "first (or give --commit)")
        if run.path.exists():
            raise DriverError(f"{run.path} exists but holds no {MANIFEST}; move it away")
        pool = choose_timing_pool(args, configs, runs_home(args))
        git(repo, "worktree", "add", "--quiet", "--detach", str(run.path), commit)
        (run.path / ".cache").symlink_to((repo / ".cache").resolve())
        for name, src in configs.items():
            shutil.copyfile(src, run.path / name)
        run.manifest = {
            "schema": SCHEMA, "version": version, "commit": commit, "worktree": str(run.path),
            "results": str(run.results or run.path / "results"), "created": now(),
            "dry_run": run.dry, "round": 1, "suites": suite_names(run.path),
            "standards": list(STANDARDS), "extra_standards": list(EXTRA_STANDARDS),
            "sharding": True,
            "configs": sorted(configs), "bench": args.bench or DEFAULT_BENCH,
            "python": args.python or DEFAULT_PYTHON, "mail": not args.no_mail,
            "mail_user": args.mail_user,
            "history": [str(d) for d in history_dirs(args, run.results or run.path / "results",
                                                     repo)],
            "submissions": [], "cannot_fit": [], "events": []}
        run.state.mkdir(parents=True, exist_ok=True)
        run.save()
        run.event(f"run worktree {run.path} at {commit[:12]} (bngsim {version})")
        apply_timing_pool(run, pool, configs)
        plan_run_nodes(run, args)
        run.save()
        _prepare_env(run, args)
        run.manifest["prepared"] = now()
    run.save()
    if getattr(args, "model_budget", None) is not None:
        run.manifest["model_budget_hours"] = args.model_budget
    budget = float(run.manifest.get("model_budget_hours", MODEL_BUDGET_HOURS) or 0) * 3600
    try:
        submit_phase(run, kind="correctness", role="correctness",
                     config=run.config(CORRECTNESS_CONFIG),
                     long_config=run.config(CORRECTNESS_LONG_CONFIG),
                     patterns=[*run.suites, *(f"{s}/" for s in run.standards),
                              *([SHARDING_PATTERN] if run.sharding else [])],
                     budget=budget or None,
                     own_configs=(run.config(TIMING_CONFIG), run.config(TIMING_LONG_CONFIG)))
        _submit_chain(run)
        _submit_own_collect(run)
        run.manifest.setdefault("plans", []).append(launch_plan(run, args))
    finally:
        run.save()
    _print_launch(run)
    return 0


def sweeps_manifest(run_path: Path, home: Path, version: str | None) -> dict[str, Any] | None:
    """The sweeps' manifest of a release: in its run worktree, else in theirs."""
    return (read_json(run_path / SWEEPS_MANIFEST)
            or read_json(home / f"sweeps-bngsim-{version}" / SWEEPS_MANIFEST))


def plan_run_nodes(run: Run, args: argparse.Namespace, *, again: bool = False) -> None:
    """The suites' nodes at once, by QOS (``plan_nodes``): ``--nodes``, else what is free
    (the QOS's per-user limit less the user's other jobs, and less the sweeps' share
    while they run; half of it when the sweeps follow, ``--half``). ``again`` (a resumed
    launch) plans a run's shares again the way they were first planned. The run's configs
    in release-run/ carry them as max_concurrent; the worktree's own copies, which the
    sweeps start from, are left as they are."""
    paths = [run.path / n for n in CONFIGS if (run.path / n).is_file()]
    given = parse_nodes(args.nodes, auto=again)
    total, half = parse_nodes(getattr(args, "total", None)), bool(getattr(args, "half", False))
    version = run.manifest.get("version")
    with node_plan_lock(run.path.parent, version):
        sweeps = sweeps_manifest(run.path, run.path.parent, version)
        plan = (replan_nodes(run.manifest, sweeps, paths, total=total or None, half=half,
                             given=given) if again else None)
        if plan is None:
            if again and not any(given.values()):
                return  # a run launched before node shares: as it was
            plan = track_nodes(run.manifest, sweeps, paths, given=given, total=total,
                               half=half)
        written = write_node_limits(run.path, run.state, CONFIGS, plan,
                                    writer="tools/release_run.py launch")
        run.manifest["nodes"] = plan
        run.event(f"nodes at once for the suites' arrays: {nodes_line(plan)}"
                  + (f" (max_concurrent in {STATE}/)" if written else ""))
        run.save()
    if any(given.values()) and frozen_node_plan(run.path, "release_run.py") < NODE_PLAN:
        say(f"note: {run.path} predates node shares: its chain job will submit the timing "
            "arrays without them")


def replan_for_timing(run, *, other, writer: str, what: str) -> None:
    """In a chain job, before its timing arrays: the track's shares planned again from
    what is free now (``replan_nodes``), with ``other()`` the other track's manifest,
    read under the plan lock. A plan that fails keeps the shares it had."""
    paths = [run.path / n for n in CONFIGS if (run.path / n).is_file()]
    try:
        with node_plan_lock(run.path.parent, run.manifest.get("version")):
            plan = replan_nodes(run.manifest, other(), paths)
            if plan is None:
                return
            for q, e in (run.manifest.get("nodes") or {}).items():  # still held, if running
                if isinstance(e, dict) and e.get("own_nodes") and q in plan:
                    plan[q]["own_nodes"] = e["own_nodes"]
            write_node_limits(run.path, run.state, CONFIGS, plan, writer=writer)
            run.manifest["nodes"] = plan
            run.event(f"chain (round {run.round}): nodes at once for {what}: "
                      f"{nodes_line(plan)}")
            run.save()
    except Exception as exc:  # noqa: BLE001 - the timing arrays go on with the old shares
        run.event(f"chain (round {run.round}): could not plan the nodes again "
                  f"({type(exc).__name__}: {exc}); the shares stay")


def _provision_pybnf(run: Run, *, install: bool) -> None:
    """The fit-net suite's separate PyBNF interpreter, in the run worktree.

    A fresh run worktree has no ``.venv-pybnf`` (``tools/provision_pybnf.py``
    creates it), and ``bench submit`` refuses a fit-net job without one. The
    old launch path only warned in doctor and then failed at submission, so
    provision it here, before doctor, whenever fit-net is selected. A resume
    with the environment already installed reuses the interpreter; a missing
    one is provisioned even then.
    """
    if "fit-net" not in run.suites:
        return
    py = run.path / ".venv-pybnf" / "bin" / "python"
    if not install and py.exists():
        return
    run.event("PyBNF: provisioning its interpreter")
    SHELL.run([*run.python, "tools/provision_pybnf.py"], cwd=run.path, env=clean_env(),
              log=run.state / "logs" / "provision-pybnf.txt")
    run.event("PyBNF: interpreter provisioned")


def _prepare_env(run: Run, args: argparse.Namespace, *, install: bool = True) -> None:
    """The run worktree's own environment, from its lock (``install``), and the downloads
    every job reads; then bench doctor, which must say READY."""
    part = (os.environ.get("SLURM_JOB_PARTITION")
            or load_yaml(run.config(CORRECTNESS_CONFIG)).get("partition") or "node")
    if not install:
        pass
    elif args.no_install:
        run.event("environment: not installed (--no-install); using " + " ".join(run.bench))
    else:
        SHELL.run(["pixi", "install", "--locked"], cwd=run.path, env=clean_env(),
                  log=run.state / "logs" / "install.txt")
        run.event("environment: pixi install --locked")
        # pixi installs PyPI packages without their bytecode; compiled now, no job's
        # timed setup pays to compile SymPy and the rest at import. Not fatal: doctor
        # warns of what is left.
        pre = run.run_bench(["precompile"], log="precompile.txt", check=False)
        run.event("environment: bench precompile "
                  + ("done" if pre.returncode == 0 else "left modules uncompiled"))
    _provision_pybnf(run, install=install)
    run.run_bench(["fetch-bionetgen"], log="fetch-bionetgen.txt")
    run.run_bench(["fetch-catalyst"], log="fetch-catalyst.txt")
    run.run_bench(["fetch-models", *run.suites], log="fetch-models.txt")
    doc = run.run_bench(["doctor"], check=False)
    (run.state / f"doctor-{part}.txt").write_text(doc.out + doc.err, encoding="utf-8")
    ready = bool(re.search(r"^READY$", doc.out, re.M))
    run.event(f"bench doctor on {part}: {'READY' if ready else 'NOT READY'}")
    if not ready and not args.allow_not_ready:
        raise DriverError(f"bench doctor is NOT READY; see {run.state / f'doctor-{part}.txt'}")


def _submit_chain(run: Run) -> None:
    cfg = load_yaml(run.config(CORRECTNESS_CONFIG))
    script = job_script(
        run.state / f"chain-r{run.round}.sbatch", name=f"bngsim-{run.manifest['version']}-chain",
        cfg=cfg, time_limit=CHAIN_TIME, log=run.state / "logs" / "chain-%j.out",
        lines=[f"cd {shlex.quote(str(run.path))}", shlex.join(_driver(run, "chain"))],
        mail="FAIL" if run.manifest.get("mail") else None,
        mail_user=run.manifest.get("mail_user"),
        what="After the correctness arrays: submit the timing arrays, then the collect job.")
    sbatch(run, script, _ids(run, ("correctness", "correctness-long"), run.round), "chain")


def array_wall(bounds: list[float], nodes: int | None) -> float:
    """How long an array's tasks take, by their estimates, on at most ``nodes`` at
    once: each task starts, in index order (as Slurm starts them), on the first node
    free (no wait for a node, which the plan cannot know)."""
    import heapq

    if not bounds:
        return 0.0
    free = [0.0] * max(1, min(nodes or len(bounds), len(bounds)))
    end = 0.0
    for b in bounds:
        t = heapq.heappop(free)
        heapq.heappush(free, t + b)
        end = max(end, t + b)
    return end


def array_plan(run: Any, e: dict[str, Any]) -> dict[str, Any] | None:
    """One submission's plan: its tasks, the nodes it may hold at once, its estimated
    node-hours and how long it takes (``array_wall``), from its plan.json."""
    if not e.get("dir"):
        return None
    d = Path(e["dir"]) if Path(e["dir"]).is_absolute() else run.path / e["dir"]
    plan = read_json(d / "plan.json")
    if not plan:
        return None
    bounds = [float(t["est_seconds"]) for t in plan.get("tasks") or []]
    nodes = (plan.get("config") or {}).get("max_concurrent")
    longest = max(plan.get("tasks") or [{}], key=lambda t: t.get("est_seconds", 0))
    return {"role": e["role"], "tasks": len(bounds), "nodes": nodes,
            "qos": (plan.get("config") or {}).get("qos"),
            "est_node_hours": round(sum(bounds) / 3600, 2),
            "hours": round(array_wall(bounds, nodes) / 3600, 2),
            "longest_task": (longest.get("jobs") or [""])[0].split("#", 1)[0],
            "task_seconds": plan.get("task_seconds")}


def plan_line(a: dict[str, Any], what: str) -> str:
    return (f"{what}: {a['tasks']} tasks on at most {a['nodes'] or a['tasks']} nodes "
            f"(qos {a['qos']}), est {a['est_node_hours']} node-h, about {a['hours']:.1f} h")


def launch_plan(run: Run, args: argparse.Namespace) -> dict[str, Any]:
    """What this round of the suites will occupy and roughly how long it takes, printed
    and recorded (RUN.json ``plans``): each correctness array, the models with a node
    of their own, and the timing as if every correctness job passed (a dry ``bench
    submit --assume-pass``), all from the jobs' planning estimates, with no wait for a
    node counted."""
    mine = [e for e in run.manifest.get("submissions") or [] if e.get("round") == run.round]
    arrays = [a for a in (array_plan(run, e) for e in mine) if a]
    corr = [a for a in arrays if a["role"] in ("correctness", "correctness-long")]
    own = [a for a in arrays if a["role"] in ("own", "own-long")]
    timing = None
    tcfg = run.config(TIMING_CONFIG)
    if tcfg is not None and _bench_takes(run.path, "--assume-pass"):
        est = estimates_file(run, "timing", "timing")

        def assumed(patterns: list[str], n: int) -> dict[str, Any]:
            out = run.path / "slurm" / "plan" / f"timing-assumed-r{run.round}-{n}"
            done = run.run_bench(["submit", "--kind", "timing", "--dry-run", "--assume-pass",
                                  "--skip-long", "--config", str(tcfg), "--out", str(out),
                                  *spread_argv(run, tcfg),
                                  *(["--estimates", str(est)] if est else []), *patterns],
                                 check=False, log=f"plan-timing-assumed-r{run.round}-{n}.txt")
            return parse_submit(done.out)

        got = assumed([*run.suites, *([SHARDING_PATTERN] if run.sharding else [])], 1)
        own_units = own_prefixes(run)
        if got["directory"] and own_units:
            # The models with a node of their own are timed in their own tasks.
            planned = read_json(Path(got["directory"]) / "plan.json") or {}
            ids = sorted({t.split("#", 1)[0] for task in planned.get("tasks") or []
                          for t in task["jobs"] if not t.startswith(own_units)})
            got = assumed(ids, 2) if ids else {"directory": None}
        if got["directory"]:
            timing = array_plan(run, {"role": "timing (if every correctness job passed)",
                                      "dir": got["directory"]})
    c_hours = max([a["hours"] for a in corr] or [0.0])
    t_hours = timing["hours"] if timing else None
    plan = {"round": run.round, "made": now(), "correctness": corr, "own_node": own,
            "timing": timing, "correctness_hours": c_hours, "timing_hours": t_hours,
            "suites_hours": round(c_hours + (t_hours or 0.0), 2) if t_hours is not None else None,
            "own_node_hours": max([a["hours"] for a in own] or [0.0]),
            "how": "the jobs' planning estimates (1.25 x an earlier run's wall time where "
                   "that is more), each array's tasks in index order on the nodes it may "
                   "hold at once; no wait for a node is counted"}
    say("")
    say(f"plan (round {run.round}; estimates, no wait for a node counted):")
    for a in corr:
        say("  " + plan_line(a, a["role"]))
    for a in own:
        what = "models with a node of their own" + (
            " (long QOS)" if a["role"] == "own-long" else "")
        say("  " + plan_line(a, what) + f", the longest {a['longest_task']}")
    if timing:
        say("  " + plan_line(timing, "timing, if every correctness job passed (nodes as now; "
                                     "planned again when the chain job runs)"))
    if plan["suites_hours"] is not None:
        say(f"  the suites: about {plan['suites_hours']:.1f} h to the run report (correctness "
            f"{c_hours:.1f} h, then timing {t_hours:.1f} h)" + (
                f"; the models with a node of their own end about {plan['own_node_hours']:.1f} h "
                "in, each timed as its correctness ends" if own else ""))
    return plan


def _submit_own_collect(run: Run) -> None:
    """After this round's arrays of the models with a node of their own: a collect job
    (the run report again, now with them), when there are any."""
    ids = _ids(run, ("own", "own-long"), run.round)
    if not ids:
        return
    cfg = load_yaml(run.config(CORRECTNESS_CONFIG))
    script = job_script(
        run.state / f"collect-own-r{run.round}.sbatch",
        name=f"bngsim-{run.manifest['version']}-collect", cfg=cfg, time_limit=COLLECT_TIME,
        log=run.state / "logs" / "collect-%j.out",
        lines=[f"cd {shlex.quote(str(run.path))}", shlex.join(_driver(run, "collect"))],
        mail="END,FAIL" if run.manifest.get("mail") else None,
        mail_user=run.manifest.get("mail_user"),
        what="After the models with a node of their own: the run report again.")
    sbatch(run, script, ids, "collect-own")


def active_rest(run: Any) -> list[str]:
    """The track's jobs that have not ended, besides the one running this (a collect)
    and the models with a node of their own (they keep theirs; the other track's plan
    counts them as held)."""
    mine = os.environ.get("SLURM_JOB_ID")
    own = {str(e.get("job_id")) for e in run.manifest.get("submissions") or []
           if e.get("role") in ("own", "own-long", "collect-own")}
    try:
        return [j for j in active_ids(run.manifest) if j != mine and j not in own]
    except DriverError:
        return ["(sacct cannot tell)"]


def own_prefixes(run: Run, round_: int | None = None) -> tuple[str, ...]:
    """The units (``unit_prefix``) of the round's models with a node of their own:
    their tasks time them, so the chain's timing leaves them out."""
    r = run.round if round_ is None else round_
    return tuple(sorted({e["unit"] for e in run.manifest.get("own_node") or []
                         if e.get("round") == r and e.get("unit")}))


def _print_launch(run: Run) -> None:
    say("")
    say(f"run manifest: {run.path / MANIFEST}")
    for c in run.manifest.get("cannot_fit") or []:
        if c.get("round") == run.round:
            say(f"CANNOT FIT ({c['role']}, {c['why']}): " + "; ".join(
                " + ".join(u) for u in c["units"]))
    say(f"status:  tools/release_run.py status {run.manifest['version']} --run {run.path}")


# --------------------------------------------------------------------------- #
# chain and collect (the run's own jobs)
# --------------------------------------------------------------------------- #
def _attach(args: argparse.Namespace) -> Run:
    run = Run(Path(args.run).resolve(), results=Path(args.results).resolve()
              if getattr(args, "results", None) else None).load()
    run.dry = bool(run.manifest.get("dry_run")) or bool(getattr(args, "dry_run", False))
    run.test_only = bool(getattr(args, "test_only", False))
    return run


def cmd_chain(args: argparse.Namespace) -> int:
    """After the correctness arrays: rescore, submit the timing arrays on the timing
    nodes, then the collect job after them. The collect job is submitted even when a
    step before it fails, so the run always ends in a report."""
    run = _attach(args)
    ok = True
    try:
        run.run_bench(["rescore", *run.suites,
                       *([SHARDING_PATTERN] if run.sharding else [])],
                      log=f"rescore-chain-r{run.round}.txt")
        replan_for_timing(run, other=lambda: sweeps_manifest(run.path, run.path.parent,
                                                             run.manifest.get("version")),
                          writer="tools/release_run.py chain", what="the suites' timing arrays")
        submit_phase(run, kind="timing", role="timing", config=run.config(TIMING_CONFIG),
                     long_config=run.config(TIMING_LONG_CONFIG),
                     patterns=[*run.suites,
                              *([SHARDING_PATTERN] if run.sharding else [])],
                     exclude=own_prefixes(run))
    except Exception as exc:  # noqa: BLE001 - recorded, then the report still runs
        ok = False
        run.event(f"chain: {type(exc).__name__}: {exc}")
    finally:
        cfg = load_yaml(run.config(CORRECTNESS_CONFIG))
        script = job_script(
            run.state / f"collect-r{run.round}.sbatch",
            name=f"bngsim-{run.manifest['version']}-collect", cfg=cfg, time_limit=COLLECT_TIME,
            log=run.state / "logs" / "collect-%j.out",
            lines=[f"cd {shlex.quote(str(run.path))}", shlex.join(_driver(run, "collect"))],
            mail="END,FAIL" if run.manifest.get("mail") else None,
            mail_user=run.manifest.get("mail_user"),
            what="After the timing arrays: rescore, gather and write the run report.")
        sbatch(run, script, _ids(run, ("timing", "timing-long"), run.round), "collect")
        run.save()
    return 0 if ok else 1


def hand_over(track: Any, other: Any, *, what: str) -> None:
    """When a track's last jobs end (its collect job), the other track's arrays that are
    still waiting for nodes may take them: each has its throttle (``--array=...%N``)
    raised to the share planned again now (``replan_nodes``, this track's share no
    longer set aside), with ``scontrol update``. Nothing when the other track has no
    plan, or ``other`` is None; a failure is recorded, not raised."""
    if other is None or not isinstance(other.manifest.get("nodes"), dict) or track.dry:
        return
    try:
        paths = [other.path / n for n in CONFIGS if (other.path / n).is_file()]
        plan = replan_nodes(other.manifest, None, paths)
        if plan is None:
            return
        # From the worktree's configs (the track's copies carry the old throttle), and
        # only ever up.
        configs = {n: load_yaml(other.path / n) for n in CONFIGS if (other.path / n).is_file()}
        limits = config_limits(configs, plan)
        now_at = {n: (load_yaml(other.config(n)) or {}).get("max_concurrent") for n in configs}
        active = set(active_ids(other.manifest))
        raised = []
        for e in other.manifest.get("submissions") or []:
            name = str(e.get("config") or "")
            n = limits.get(name)
            if n and now_at.get(name) and n <= int(now_at[name]):
                continue
            if e.get("job_id") in active and e.get("tasks") and n:
                SHELL.run(["scontrol", "update", f"JobId={e['job_id']}",
                           f"ArrayTaskThrottle={n}"], env=clean_env(), check=True, timeout=120)
                raised.append(f"{e['job_id']} ({e['role']}) to {n}")
        if raised:
            track.event(f"{what}: the other track's arrays may hold more nodes now: "
                        + ", ".join(raised))
    except Exception as exc:  # noqa: BLE001 - the report is what matters here
        track.event(f"{what}: could not hand the nodes over ({type(exc).__name__}: {exc})")


def cmd_collect(args: argparse.Namespace) -> int:
    run = _attach(args)
    run.run_bench(["rescore", *run.suites,
                   *([SHARDING_PATTERN] if run.sharding else [])],
                  log=f"rescore-collect-r{run.round}.txt", check=False)
    run.run_bench(["gather", "--reports", str(run.path / "reports")],
                  log=f"gather-r{run.round}.txt", check=False)
    report = write_report(run)
    events = []
    if not active_rest(run):
        sm = sweeps_manifest(run.path, run.path.parent, run.manifest.get("version"))
        if sm is not None:
            sr = _sweeps_run()
            spath = run.path if (run.path / SWEEPS_MANIFEST).is_file() else \
                run.path.parent / f"sweeps-bngsim-{run.manifest.get('version')}"
            n = len(run.manifest.get("events") or [])
            hand_over(run, sr.SweepRun(spath, manifest=sm), what=f"collect (round {run.round})")
            events = (run.manifest.get("events") or [])[n:]
    # The models with a node of their own, and their collect job, run beside the
    # chain: take RUN.json as it is now and save at once, so nothing another job wrote
    # is lost.
    fresh = read_json(run.path / MANIFEST)
    if fresh is not None:
        run.manifest = fresh
    run.manifest.setdefault("events", []).extend(events)
    run.manifest["collected"] = now()
    run.event(f"collect (round {run.round}): report {run.state / 'REPORT.md'}")
    run.save()
    if run.manifest.get("mail") and not run.dry and shutil.which("mail"):
        subject = (f"bngsim {run.manifest['version']} release run: "
                   f"{report['complete']} of {len(report['suites'])} suites complete, "
                   f"{len(report['needs_human'])} disagreements to review")
        with open(run.state / "REPORT.md", encoding="utf-8") as f:
            subprocess.run(["mail", "-s", subject,
                            run.manifest.get("mail_user") or os.environ.get("USER", "")], stdin=f,
                           check=False)
    say((run.state / "REPORT.md").read_text(encoding="utf-8"))
    return 0


# --------------------------------------------------------------------------- #
# The run report (imports the harness: run in the environment)
# --------------------------------------------------------------------------- #
def _harness(run_root: Path):
    src = str(run_root / "src")
    if src not in sys.path:
        sys.path.insert(0, src)
    from bench import attribution, jobs, publish, results, slurm, specs, summary

    return attribution, jobs, publish, results, slurm, specs, summary


def run_attributions(run: Run, attribution) -> tuple[Any, str, str | None]:
    """The attributions the run's report judges its findings by, whose they are, and
    why the publication's could not be read (None when they could).

    They are the publication's: those of the commit it renders with (``publish_commit``)
    when one is pinned, else those of the run's own commit. The run worktree stays at
    the run's commit, so an attribution that lands on main after the launch never
    reaches its ``published/attributions.yaml``; read there, a settled finding would
    stand in the report and stop the autopilot (#302). Pinning a commit that carries it
    is how it reaches the publication, so that is where the report looks too. They
    never change a verdict or a job's definition, so reading them from a later commit
    cannot stale a result. (They do decide whether a DIFF's timing may run: one
    attributed after the launch is withheld by the publication, since the run's own
    ``bench submit`` never saw the attribution, and ``suite_states`` counts it so.)

    The pinned files are parsed by the run's harness, which is also what ``bench
    publish`` parses them with. When they cannot be read here, publish would fail on
    them too (the commit is not in the repository, or the file does not parse) or apply
    none (the commit has no such file): the run's own attributions stand in for the
    states and the tallies, and the reason is returned so that the report can stop the
    release for a person."""
    own = str(run.manifest.get("commit") or "")
    pinned = str(run.manifest.get("publish_commit") or "")
    if not pinned or pinned == own:
        return (attribution.beside(run.path / "problems"), f"the run's own commit {own[:12]}",
                None)
    upstream = importlib.import_module(f"{attribution.__package__}.upstream")
    mine = f"published/{attribution.FILE}"
    files = {rel: git_show(run.path, pinned, rel)
             for rel in (mine, f"{upstream.DIR}/{upstream.FILED}")}
    why = f"{mine} is not readable at {pinned[:12]}"
    if files[mine] is not None:
        with tempfile.TemporaryDirectory() as tmp:
            for rel, text in files.items():
                if text is not None:
                    (Path(tmp) / rel).parent.mkdir(parents=True, exist_ok=True)
                    (Path(tmp) / rel).write_text(text, encoding="utf-8")
            try:
                return (attribution.load(Path(tmp) / "published"),
                        f"the commit the publication renders with, {pinned[:12]}", None)
            except Exception as exc:  # noqa: BLE001 - a person must look; publish would fail
                why = (f"the attributions of {pinned[:12]} do not parse with this run's "
                       f"harness: {type(exc).__name__}: {exc}")
    return (attribution.beside(run.path / "problems"),
            f"the run's own commit {own[:12]}, not the publication's", why)


def suite_states(run: Run) -> dict[str, Any]:
    """Each suite's jobs by state (``bench plan``'s states, timing judged on the timing
    config's node type), whether it is complete, and its jobs without a current result."""
    attribution, jobs_mod, publish, results, slurm, specs, _ = _harness(run.path)
    problems = specs.load_all(run.path / "problems")
    all_jobs = jobs_mod.jobs_for(problems)
    by_id = {j.id: j for j in all_jobs}
    fps = results.fingerprints_now()
    tcfg = run.config(TIMING_CONFIG)
    if tcfg is not None:
        nt = slurm.load_config(tcfg).node_type
        if nt:
            fps = {**fps, jobs_mod.TIMING: {**fps[jobs_mod.TIMING], "node_type": nt}}
    res = run.results or run.path / "results"
    notes, _, _ = run_attributions(run, attribution)
    members = specs.suite_members(problems)
    out: dict[str, Any] = {}
    for suite in run.suites:
        cap = specs.SUITES[suite][0]
        ids = {p.id: p for p in members.get(suite, [])}
        sj = [j for j in all_jobs if j.problem in ids and j.capability == cap]
        counts: dict[str, int] = {}
        open_jobs = []
        for j in sj:
            st = results.status(j, res, fps, by_id, attributions=notes)
            state = st.state
            if j.kind == jobs_mod.TIMING and state in ("missing", "stale"):
                req = by_id[j.requires]
                if publish.attributed_diff(suite, ids[j.problem], results.read_result(res, req),
                                           req.setting, notes):
                    state = "withheld"  # publish withholds it, saying so
            counts[state] = counts.get(state, 0) + 1
            if state not in ("fresh", "blocked", "withheld"):
                open_jobs.append({"job": j.id, "state": state, "reason": st.reason})
        out[suite] = {"jobs": len(sj), "states": counts, "complete": not open_jobs,
                      "open": open_jobs}
    if run.sharding:
        sj = [j for j in all_jobs if j.id.startswith(SHARDING_PATTERN)]
        counts = {}
        states = []
        open_jobs = []
        for j in sj:
            st = results.status(j, res, fps, by_id, attributions=notes)
            counts[st.state] = counts.get(st.state, 0) + 1
            states.append(st.state)
            # sharding.publish is all-or-nothing: every job must be fresh. A timing
            # blocked by a correctness DIFF is not publishable, unlike a suite's.
            if st.state != "fresh":
                open_jobs.append({"job": j.id, "state": st.state, "reason": st.reason})
        out["sens_shard"] = {"jobs": len(sj), "states": counts,
                             "complete": bool(sj) and all(s == "fresh" for s in states),
                             "open": open_jobs}
    for name in run.extra_standards:
        out[name] = _extra_state(run, name)
    return out


def _known_failures(published: Path) -> set[tuple]:
    try:
        led = json.loads((published / "reference-failures.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return set()
    return {(e.get("suite"), e.get("problem"), e.get("engine"), e.get("kind"))
            for e in (led.get("published") or []) + (led.get("screening") or [])}


def _slurm_states(ids: list[str]) -> list[dict[str, str]]:
    """sacct's record of every task of the jobs ``ids``: id, state, exit code, elapsed.
    A DriverError when sacct fails, so a failure never reads as "nothing is active"."""
    if not ids:
        return []
    try:
        done = SHELL.run(["sacct", "-X", "-n", "-P",
                          "--format=JobID,JobName,State,ExitCode,Elapsed", "-j", ",".join(ids)],
                         env=clean_env(), check=False, timeout=300)
    except subprocess.TimeoutExpired as exc:
        raise DriverError("sacct did not answer in 300 s: cannot tell which of the run's jobs "
                          "are still pending or running") from exc
    if done.returncode != 0:
        raise DriverError(f"sacct failed ({done.returncode}): "
                          f"{(done.err or done.out).strip()[-300:]}: cannot tell which of the "
                          "run's jobs are still pending or running")
    rows = []
    for ln in done.out.splitlines():
        parts = ln.split("|")
        if len(parts) >= 5:
            rows.append(dict(zip(("id", "name", "state", "exit", "elapsed"), parts)))
    return rows


def _log_findings(run: Run) -> list[str]:
    """The lines of the run's arrays' logs that say a job left no result, or a task
    died (its own arrays': the sweeps' sit beside them in slurm/, with their own report)."""
    out, dirs = [], []
    for e in run.manifest.get("submissions") or []:
        if e.get("dir"):
            d = Path(e["dir"]) if Path(e["dir"]).is_absolute() else run.path / e["dir"]
            if d not in dirs:
                dirs.append(d)
    for log in [x for d in dirs for x in sorted((d / "logs").glob("*.out"))]:
        for ln in log.read_text(encoding="utf-8", errors="replace").splitlines():
            if LOG_MARKERS.search(ln):
                where = log.relative_to(run.path) if log.is_relative_to(run.path) else log
                out.append(f"{where}: {ln.strip()[:300]}")
    return out


def build_report(run: Run) -> dict[str, Any]:
    attribution, jobs_mod, publish, results, slurm, specs, summary = _harness(run.path)
    problems = specs.load_all(run.path / "problems")
    all_jobs = jobs_mod.jobs_for(problems)
    members = specs.suite_members(problems)
    res = run.results or run.path / "results"
    notes, notes_from, notes_problem = run_attributions(run, attribution)
    known = _known_failures(run.path / "published")
    states = suite_states(run)
    rep: dict[str, Any] = {"version": run.manifest.get("version"),
                           "commit": run.manifest.get("commit"), "generated": now(),
                           "attributions": notes_from, "attributions_problem": notes_problem,
                           "results": str(res), "suites": {}, "needs_human": [],
                           "bngsim_wrong": [], "bngsim_declines": [], "new_reference_failures": [],
                           "timeouts": [], "slurm": [], "logs": []}
    for suite in run.suites:
        cap = specs.SUITES[suite][0]
        by_problem = {p.id: p for p in members.get(suite, [])}
        tally = {"jobs": 0, "correct": 0, "wrong": 0, "declines": 0, "not_judged": 0,
                 "no_result": 0}
        for j in all_jobs:
            if j.problem not in by_problem or j.capability != cap or j.kind != jobs_mod.CORRECTNESS:
                continue
            p = by_problem[j.problem]
            where = f"{suite} #{p.suites[suite]} {p.id} ({j.setting})"
            tally["jobs"] += 1
            rec = results.read_result(res, j)
            not_current = any(o["job"] == j.id for o in states[suite]["open"])
            if rec is None or not_current:
                tally["no_result"] += 1
                continue
            rows = publish.correctness_rows(suite, p, rec, j.setting, notes)
            word, how = summary.bngsim_result(rows, [cap])
            tally[word if word != summary.NOT_JUDGED else "not_judged"] += 1
            path = str(results.result_path(res, j))
            if rec.get("outcome") == "TIMEOUT" or any(r.get("status") == "timeout" for r in rows):
                rep["timeouts"].append({"where": where, "job": j.id, "outcome": rec.get("outcome"),
                                        "engines": [r["engine"] for r in rows
                                                    if r.get("status") == "timeout"]})
            if word == summary.WRONG and how == "DIFF":
                standing = [r for r in rows if summary._standing(r)]
                rep["needs_human"].append({
                    "where": where, "job": j.id, "record": path,
                    "diffs": [summary._diff_detail(r) for r in standing] or [
                        "BNGsim's own checks (no reference row stands; see the record)"]})
            elif word == summary.WRONG:
                rep["bngsim_wrong"].append({"where": where, "job": j.id, "outcome": how,
                                            "error": summary.one_line(
                                                str(rec.get("error") or rec.get("bngsim_error")
                                                    or ""))})
            elif word == summary.DECLINES:
                rep["bngsim_declines"].append({"where": where, "job": j.id,
                                               "error": summary.one_line(
                                                   str(rec.get("bngsim_error") or rec.get("error")
                                                       or ""))})
            for f in summary.collapse(summary.reference_failures(rows)):
                key = (suite, p.id, attribution.family(f["engine"]), f["kind"])
                if key not in known:
                    rep["new_reference_failures"].append({
                        "where": where, "engine": f["engine"],
                        "version": f.get("engine_version"), "kind": f["kind"],
                        "symptom": f.get("symptom"), "record": path})
        rep["suites"][suite] = {**states[suite], "bngsim": tally}
    rep["complete"] = sum(1 for s in rep["suites"].values() if s["complete"])
    ids = [e["job_id"] for e in run.manifest.get("submissions") or [] if e.get("job_id")]
    try:
        rep["slurm"] = [r for r in _slurm_states(ids)
                        if r["state"] not in ("COMPLETED", "PENDING", "RUNNING")]
    except DriverError as exc:
        rep["slurm"] = [{"id": "-", "name": "sacct", "state": f"not read: {exc}", "exit": "-",
                         "elapsed": "-"}]
    rep["logs"] = _log_findings(run)
    rep["cannot_fit"] = run.manifest.get("cannot_fit") or []
    return rep


def report_markdown(rep: dict[str, Any]) -> str:
    v = rep["version"]
    L = [f"# bngsim {v} release run", "",
         f"Commit {str(rep['commit'])[:12]}, results in `{rep['results']}`, report written "
         f"{rep['generated']}.", ""]
    if rep.get("attributions"):
        L += [f"Findings judged by the attributions of {rep['attributions']}.", ""]
    if rep.get("attributions_problem"):
        L += [f"**The publication's attributions cannot be read: publish would fail on them, "
              f"or apply none**: {rep['attributions_problem']}. Fix the file or the pin "
              "(`publish-commit`), then run `report --run` again.", ""]
    L += ["## Suites", "",
          "| suite | jobs | complete | BNGsim correct | wrong | declines | not judged | "
          "no result | open jobs |", "|---|---:|---|---:|---:|---:|---:|---:|---|"]
    for name, s in rep["suites"].items():
        t = s["bngsim"]
        open_states = ", ".join(f"{k} {n}" for k, n in sorted(s["states"].items())
                                if k not in ("fresh", "blocked", "withheld"))
        L.append(f"| {name} | {s['jobs']} | {'yes' if s['complete'] else '**no**'} | "
                 f"{t['correct']} of {t['jobs']} | {t['wrong']} | {t['declines']} | "
                 f"{t['not_judged']} | {t['no_result']} | {open_states or '-'} |")
    L += ["", f"{rep['complete']} of {len(rep['suites'])} suites complete: "
          f"`tools/release_run.py publish {v}` publishes those."]

    def section(title: str, items: list, fmt) -> None:
        L.extend(["", f"## {title} ({len(items)})", ""])
        L.extend([fmt(x) for x in items] or ["None."])

    section("Disagreements that stand: a human needs to look", rep["needs_human"],
            lambda x: f"- {x['where']}: " + "; ".join(x["diffs"]) + f" (`{x['record']}`)")
    if rep["needs_human"]:
        L += ["", "For each: get BNGsim-independent evidence (docs/DESIGN.md section 4.1), then "
              "attribute it in published/attributions.yaml or file it against lanl/bngsim."]
    section("BNGsim wrong otherwise (error, timeout)", rep["bngsim_wrong"],
            lambda x: f"- {x['where']}: {x['outcome']} {x['error']}".rstrip())
    section("BNGsim declines", rep["bngsim_declines"],
            lambda x: f"- {x['where']}: {x['error'] or 'unsupported'}")
    section("New reference failures (not in published/reference-failures.json)",
            rep["new_reference_failures"],
            lambda x: f"- {x['where']}: {x['engine']} {x['version'] or ''} {x['kind']}: "
                      f"{x['symptom']} (`{x['record']}`)")
    section("Timed out (a job's own budget)", rep["timeouts"],
            lambda x: f"- {x['where']}: {x['outcome']}" + (
                f"; reference timeouts: {', '.join(x['engines'])}" if x["engines"] else ""))
    section("Slurm tasks that did not complete", rep["slurm"],
            lambda x: f"- {x['id']} {x['name']}: {x['state']} (exit {x['exit']}, {x['elapsed']})")
    section("Jobs that left no result, from the array logs", rep["logs"], lambda x: f"- {x}")
    section("Units that cannot fit any allocation (not submitted)", rep["cannot_fit"],
            lambda x: f"- {x['role']}: " + "; ".join(" + ".join(u) for u in x["units"])
                      + f" ({x['why']})")
    open_jobs = [(n, o) for n, s in rep["suites"].items() for o in s["open"]]
    section("Jobs without a current result", open_jobs,
            lambda x: f"- {x[0]}: {x[1]['state']} {x[1]['job']}"
                      + (f" ({x[1]['reason']})" if x[1]["reason"] else ""))
    if open_jobs:
        L += ["", f"`tools/release_run.py launch {v} --resume` submits what is left."]
    return "\n".join(L) + "\n"


def write_report(run: Run) -> dict[str, Any]:
    rep = build_report(run)
    run.state.mkdir(parents=True, exist_ok=True)
    write_atomic(run.state / "report.json", json.dumps(rep, indent=1) + "\n")
    write_atomic(run.state / "REPORT.md", report_markdown(rep))
    return rep


def cmd_report(args: argparse.Namespace) -> int:
    run = _attach(args)
    write_report(run)
    say((run.state / "REPORT.md").read_text(encoding="utf-8"))
    return 0


def cmd_suites(args: argparse.Namespace) -> int:
    print(json.dumps(suite_states(_attach(args))))
    return 0


# --------------------------------------------------------------------------- #
# What a run cost, from Slurm accounting (status, publish)
# --------------------------------------------------------------------------- #
COST_HOW = ("sacct, for every Slurm job the manifest records: node-hours and CPU-hours "
            "allocated (NNodes and AllocCPUS times ElapsedRaw) and CPU-hours used (TotalCPU "
            "of the job's steps), of allocations that have ended. A suite's or sweep's "
            "share of an array task is its jobs' share of the wall time the task's log "
            "gives its jobs; the chain and collect jobs are the driver's.")
COST_FIELDS = ("node_hours", "cpu_hours_allocated", "cpu_hours_used")
DRIVER_JOBS = "(the driver's chain and collect jobs)"
UNATTRIBUTED = "(not attributed to a job)"


def cpu_seconds(text: str) -> float:
    """sacct's TotalCPU (``[D-][HH:]MM:SS[.mmm]``) in seconds; 0 for anything else."""
    m = re.fullmatch(r"(?:(\d+)-)?(?:(\d+):)?(\d+):(\d+(?:\.\d+)?)", (text or "").strip())
    if not m:
        return 0.0
    d, h, mi, sec = m.groups()
    return int(d or 0) * 86400 + int(h or 0) * 3600 + int(mi) * 60 + float(sec)


def slurm_costs(ids: list[str]) -> dict[str, dict[str, Any]]:
    """sacct's accounting of every allocation of the jobs ``ids`` (each array task is
    one), by its id: state, nodes, CPUs, elapsed seconds, allocated CPU-seconds
    (CPUTimeRAW) and the CPU-seconds its steps used (TotalCPU, summed; the
    allocation's own line has none). A DriverError when sacct fails."""
    if not ids:
        return {}
    try:
        done = SHELL.run(["sacct", "-n", "-P", "--format=JobID,JobName,State,NNodes,AllocCPUS,"
                          "ElapsedRaw,CPUTimeRAW,TotalCPU", "-j", ",".join(ids)],
                         env=clean_env(), check=False, timeout=300)
    except subprocess.TimeoutExpired as exc:
        raise DriverError("sacct did not answer in 300 s: no cost read") from exc
    if done.returncode != 0:
        raise DriverError(f"sacct failed ({done.returncode}): "
                          f"{(done.err or done.out).strip()[-300:]}: no cost read")
    out: dict[str, dict[str, Any]] = {}
    steps: dict[str, float] = {}
    for ln in done.out.splitlines():
        parts = ln.strip().split("|")
        if len(parts) < 8:
            continue
        jid, name, state, nodes, cpus, elapsed, cputime, total = parts[:8]
        if "[" in jid:  # an array's tasks still pending: they hold nothing yet, but have
            # not ended (one line for them all)
            out[jid] = {"name": name, "state": state.split()[0] if state else "PENDING",
                        "nodes": 0, "cpus": 0, "elapsed_seconds": 0, "cpu_seconds_allocated": 0,
                        "cpu_seconds_used": 0.0, "pending_tasks": _array_size(jid)}
            continue
        alloc, _, step = jid.partition(".")
        if step:
            steps[alloc] = steps.get(alloc, 0.0) + cpu_seconds(total)
            continue
        try:
            out[alloc] = {"name": name, "state": state.split()[0] if state else "",
                          "nodes": int(nodes or 0), "cpus": int(cpus or 0),
                          "elapsed_seconds": int(elapsed or 0),
                          "cpu_seconds_allocated": int(cputime or 0),
                          "cpu_seconds_used": cpu_seconds(total)}
        except ValueError:
            continue
    for alloc, used in steps.items():
        if alloc in out:
            out[alloc]["cpu_seconds_used"] = max(out[alloc]["cpu_seconds_used"], used)
    return out


_WALL = re.compile(r"^\[\d+/\d+\] [A-Z_]+\s+(\S+) \((\d+(?:\.\d+)?)s\)")
_CUT_AT_DEADLINE = re.compile(r"^\[\d+/\d+\] CUT \(deadline\) (\S+)")


def job_walls(log: Path, elapsed: float, *, serial: bool = False) -> dict[str, float]:
    """Each job's wall seconds in an array task, from its log (the runner's ``[i/n]
    OUTCOME job (Ws)`` lines; a part's under its job). A job cut at the task's deadline
    ran until it: from the task's start (``elapsed``, the task's own), or, in a task
    that runs one job at a time (``serial``: timing), from when the jobs before it
    ended (``elapsed`` less theirs)."""
    out: dict[str, float] = {}
    try:
        lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return out
    cut: list[str] = []
    for ln in lines:
        ln = ln.strip()
        if m := _CUT_AT_DEADLINE.match(ln):
            cut.append(m.group(1).split("#", 1)[0])
            continue
        if m := _WALL.match(ln):
            jid = m.group(1).split("#", 1)[0]
            out[jid] = out.get(jid, 0.0) + float(m.group(2))
    rest = max(0.0, float(elapsed) - sum(out.values())) if serial else float(elapsed)
    for jid in cut:
        out[jid] = out.get(jid, 0.0) + rest / (len(cut) if serial else 1)
    return out


def suite_groups(root: Path) -> Callable[[str], list[str]]:
    """A job id's suites (``capability/problem/...``): the suites of its capability
    (bench.specs.SUITES, read from the source) its problem's spec names."""
    tree = ast.parse((root / "src" / "bench" / "specs.py").read_text(encoding="utf-8"))
    caps: dict[str, str] = {}
    for node in tree.body:
        target = node.target if isinstance(node, ast.AnnAssign) else (
            node.targets[0] if isinstance(node, ast.Assign) and len(node.targets) == 1 else None)
        if isinstance(target, ast.Name) and target.id == "SUITES" and node.value is not None:
            caps = {k: v[0] for k, v in ast.literal_eval(node.value).items()}
    import yaml

    member: dict[str, list[str]] = {}
    for spec in sorted((root / "problems").rglob("*.yaml")):
        try:
            data = yaml.safe_load(spec.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError):
            continue
        if isinstance(data, dict) and data.get("id") and isinstance(data.get("suites"), dict):
            member[str(data["id"])] = list(data["suites"])

    def of(job_id: str) -> list[str]:
        parts = job_id.split("/")
        if len(parts) < 2:
            return []
        return [s for s in member.get(parts[1], []) if caps.get(s) == parts[0]]
    return of


def sweep_groups(job_id: str) -> list[str]:
    """A sweep job's sweep: its id's first part (``rr-sbml/<model>/...``)."""
    return [job_id.split("/", 1)[0]] if "/" in job_id else []


def _zero() -> dict[str, float]:
    return {k: 0.0 for k in COST_FIELDS}


def _add(into: dict[str, float], a: dict[str, Any], share: float = 1.0) -> None:
    into["node_hours"] += share * a["nodes"] * a["elapsed_seconds"] / 3600
    into["cpu_hours_allocated"] += share * a["cpu_seconds_allocated"] / 3600
    into["cpu_hours_used"] += share * a["cpu_seconds_used"] / 3600


def _rounded(b: dict[str, float]) -> dict[str, float]:
    return {k: round(v, 2) for k, v in b.items()}


def track_cost(manifest: dict[str, Any], path: Path, groups: Callable[[str], list[str]], *,
               by: str) -> dict[str, Any]:
    """What a track (RUN.json's suites, SWEEPS.json's sweeps) cost so far, from sacct:
    in total, per phase (the submissions' roles, a long config's with its normal one's),
    and per group (``by``: "suites" or "sweeps"; ``groups`` names a job's), each in
    node-hours and CPU-hours allocated and used. Allocations that have not ended are
    counted apart (``active``), since their cost is not final."""
    allocs = slurm_costs(manifest_ids(manifest))
    entries = {str(e["job_id"]): e for e in manifest.get("submissions") or []
               if e.get("job_id")}
    total, phases, grouped, running = _zero(), {}, {}, _zero()
    active = []
    seen = {a.split("_", 1)[0] for a in allocs}
    for alloc, a in sorted(allocs.items()):
        e = entries.get(alloc.split("_", 1)[0])
        if e is None:
            continue
        if a["state"] in ACTIVE_STATES:
            active.append(alloc)
            _add(running, a)
            continue
        if a.get("pending_tasks"):  # never ran (cancelled while pending): held nothing
            continue
        role = str(e.get("role") or "?")
        phase = re.sub(r"^sweeps-", "", role).removesuffix("-long")
        ph = phases.setdefault(phase, {**_zero(), "allocations": 0})
        ph["allocations"] += 1
        _add(ph, a)
        _add(total, a)
        if not e.get("dir"):
            _add(grouped.setdefault(DRIVER_JOBS, _zero()), a)
            continue
        d = Path(e["dir"]) if Path(e["dir"]).is_absolute() else path / e["dir"]
        plan = read_json(d / "plan.json") or {}
        serial = plan.get("kind") == "timing" and int(
            (plan.get("config") or {}).get("timing_workers") or 1) == 1
        walls = job_walls(d / "logs" / f"{alloc}.out", a["elapsed_seconds"], serial=serial)
        spent = sum(walls.values())
        if spent <= 0:
            _add(grouped.setdefault(UNATTRIBUTED, _zero()), a)
            continue
        for jid, sec in walls.items():
            names = groups(jid) or [UNATTRIBUTED]
            for g in names:
                _add(grouped.setdefault(g, _zero()), a, sec / spent / len(names))
    return {"read": now(), "how": COST_HOW,
            "total": {**_rounded(total), "allocations": sum(p["allocations"]
                                                         for p in phases.values())},
            "phases": {k: {**_rounded({f: v[f] for f in COST_FIELDS}),
                           "allocations": v["allocations"]} for k, v in sorted(phases.items())},
            by: {k: _rounded(v) for k, v in sorted(grouped.items())},
            "active": active, "active_so_far": _rounded(running),
            # Jobs sacct has no record of (it forgets old ones): their cost is not here.
            "not_in_sacct": [j for j in manifest_ids(manifest) if j not in seen]}


def read_any(cost: dict[str, Any]) -> bool:
    """Whether sacct gave any allocation of the track (it forgets old jobs)."""
    return bool(cost["total"]["allocations"] or cost.get("active"))


def record_cost(manifest_path: Path, cost: dict[str, Any]) -> bool:
    """Put ``cost`` in the manifest at ``manifest_path`` (RUN.json, SWEEPS.json), read
    again just before, when none of its jobs is still active (then nothing else writes
    it) and sacct knows every one of them, and never over a recorded cost that counted
    more allocations; True when it did. A manifest that cannot be written is said, not
    an error: the cost is only a record."""
    if cost.get("active") or cost.get("not_in_sacct"):
        return False
    data = read_json(manifest_path)
    if data is None:
        return False
    old = ((data.get("cost") or {}).get("total") or {}).get("allocations") or 0
    if old > cost["total"]["allocations"]:
        return False
    data["cost"] = cost
    import tempfile

    try:
        fd, tmp = tempfile.mkstemp(prefix=f".{manifest_path.name}.", suffix=".tmp",
                                   dir=manifest_path.parent)
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(data, indent=2) + "\n")
        os.replace(tmp, manifest_path)
    except OSError as exc:
        say(f"the cost is not recorded in {manifest_path.name}: {exc.strerror or exc}")
        with contextlib.suppress(OSError, UnboundLocalError):
            os.unlink(tmp)
        return False
    return True


def cost_lines(cost: dict[str, Any], by: str) -> list[str]:
    """``status``'s table of a track's cost."""
    def row(name: str, b: dict[str, Any]) -> str:
        held, used = b["cpu_hours_allocated"], b["cpu_hours_used"]
        pct = f"{100 * used / held:.1f}%" if held else "-"
        return f"{name:<44}{b['node_hours']:>9.2f}{held:>12.1f}{used:>12.1f}{pct:>8}"
    out = [f"{'':<44}{'node-h':>9}{'CPU-h held':>12}{'CPU-h used':>12}{'used':>8}"]
    out += [row(k, v) for k, v in cost["phases"].items()]
    out.append(row("total", cost["total"]))
    if cost[by]:
        out.append(f"by {by[:-1]}:")
        out += [row(f"  {k}", v) for k, v in cost[by].items()]
    if cost.get("active"):
        so_far = cost.get("active_so_far") or {}
        out.append(f"not counted: {sum(_array_size(a) for a in cost['active'])} allocations "
                   "that have not ended "
                   f"({so_far.get('node_hours', 0):.2f} node-h held so far)")
    if cost.get("not_in_sacct"):
        out.append(f"not counted: jobs sacct has no record of: {', '.join(cost['not_in_sacct'])}")
    return out


def show_cost(manifest_path: Path, groups: Callable[[str], list[str]], *, by: str,
              what: str) -> dict[str, Any] | None:
    """Read a track's cost, print it, and record it in its manifest once its jobs have
    ended; None when sacct cannot be read (said so)."""
    manifest = read_json(manifest_path)
    if not manifest or not manifest_ids(manifest):
        return None
    try:
        cost = track_cost(manifest, manifest_path.parent, groups, by=by)
    except DriverError as exc:
        say(f"\ncost of {what}: not read ({exc})")
        return None
    if not read_any(cost):
        say(f"\ncost of {what}: sacct has no record of its jobs")
        return None
    recorded = record_cost(manifest_path, cost)
    say(f"\ncost of {what} (sacct; {by} by their jobs' share of each array task's wall "
        f"time){', recorded in ' + manifest_path.name if recorded else ''}:")
    for ln in cost_lines(cost, by):
        say(ln)
    return cost


# --------------------------------------------------------------------------- #
# status
# --------------------------------------------------------------------------- #
def _array_size(jid: str) -> int:
    """How many array tasks one sacct line stands for: ``123_[0-4%2]`` is five."""
    m = re.search(r"_\[([^\]]+)\]$", jid)
    if not m:
        return 1
    n = 0
    for part in m.group(1).split("%")[0].split(","):
        a, _, b = part.partition("-")
        n += (int(b) - int(a) + 1) if b else 1
    return n


def run_steps(steps: list[tuple[Path, list[str]]],
              node_cfg: dict[str, Any] | None = None) -> list[Done]:
    """Each step's output, a step being a command and the directory it runs in: run
    here, or, given ``node_cfg``, all in one srun on a compute node of its partition."""
    if node_cfg is None or not steps:
        return [SHELL.run(argv, cwd=cwd, env=clean_env(), check=False) for cwd, argv in steps]
    script = "\n".join(f"(cd {shlex.quote(str(cwd))} && {shlex.join(str(a) for a in argv)}); "
                       f'rc=$?; echo; echo "{_STEP_END} $rc"' for cwd, argv in steps)
    done = SHELL.run(["srun", *srun_options(node_cfg, STEP_MINUTES), "bash", "-c", script],
                     env=clean_env(), check=False)
    outs, rest = [], "\n" + done.out
    for _ in steps:
        head, sep, rest = rest.partition(f"\n{_STEP_END} ")
        code, _, rest = rest.partition("\n")
        ok = sep and code.strip().isdigit()
        outs.append(Done(int(code) if ok else (done.returncode or 1), head.lstrip("\n"),
                         done.err))
    return outs


_STEP_END = "@@ release_run.py: step exited"


def _status_jobs(run: Run) -> None:
    """The run's timing pool, node shares and one table of its Slurm jobs."""
    m = run.manifest
    pool = m.get("timing_pool")
    if pool:
        say(f"timing pool: {pool.get('constraint') or 'no constraint'} on "
            f"{pool.get('partition')}, node type {pool.get('node_type')}"
            + (f" ({pool['idle']} idle of {pool['nodes']} nodes when chosen)"
               if pool.get("nodes") else ""))
    if m.get("nodes"):
        say(f"nodes at once for the suites' arrays: {nodes_line(m['nodes'])}")
    for e in m.get("sent_long") or []:
        if e.get("round") == run.round:
            say(f"sent to the long config: {e['job']} ({e['why']})")
    ids = [e["job_id"] for e in m.get("submissions") or [] if e.get("job_id")]
    states: dict[str, dict[str, int]] = {}
    try:
        rows = _slurm_states(ids)
    except DriverError as exc:
        rows = []
        say(f"WARNING: {exc}")
    for r in rows:
        parent = r["id"].split("_", 1)[0].split(".", 1)[0]
        states.setdefault(parent, {})
        states[parent][r["state"]] = states[parent].get(r["state"], 0) + _array_size(r["id"])
    pending = {}
    if ids:
        q = SHELL.run(["squeue", "-h", "-j", ",".join(ids), "-o", "%i|%T|%r"], env=clean_env(),
                      check=False)
        for ln in q.out.splitlines():
            parts = ln.split("|")
            if len(parts) == 3 and parts[1] == "PENDING":
                pending[parts[0].split("_", 1)[0]] = parts[2]
    say("")
    say(f"{'round':<6}{'role':<17}{'job':<10}{'tasks':>6}{'est node-h':>12}  state")
    for e in m.get("submissions") or []:
        jid = e.get("job_id") or "-"
        st = ", ".join(f"{k} {n}" for k, n in sorted(states.get(jid, {}).items())) or (
            "nothing to run" if e.get("nothing") else "not submitted" if jid == "-" else "?")
        if jid in pending:
            st += f" ({pending[jid]})"
        say(f"{e.get('round', 1):<6}{e['role']:<17}{jid:<10}{e.get('tasks', ''):>6}"
            f"{e.get('est_node_hours', ''):>12}  {st}")


def _status_suites(done: Done) -> int:
    try:
        suites = json.loads(done.out.strip().splitlines()[-1])
    except (ValueError, IndexError):
        say(f"\nbench plan: could not read the suites' states:\n{(done.out + done.err)[-800:]}")
        return 1
    say("")
    order = ("fresh", "missing", "stale", "waiting", "blocked", "withheld")
    say(f"{'suite':<20}{'jobs':>5}  " + "".join(f"{k:>9}" for k in order) + "  complete")
    for name, s in suites.items():
        say(f"{name:<20}{s['jobs']:>5}  " + "".join(f"{s['states'].get(k, 0):>9}" for k in order)
            + f"  {'yes' if s['complete'] else 'no'}")
    return 0


def publication_lines(run: Run, args: argparse.Namespace) -> list[str]:
    """What the publication of this run will render with, said where a person looks.

    A publication is cut at the run's own commit, so a presentation fix that landed
    after the launch reaches it only through ``publish-commit`` (#280 was missed that
    way once). ``status`` says which commit is in force and whether the remote's main
    has moved past it, so the choice is in front of whoever reads it instead of in
    whoever remembers ``cmd_publish``. Nothing is fetched for this: it reads the
    remote-tracking branch as it is."""
    commit = run.manifest["commit"]
    pinned = run.manifest.get("publish_commit")
    try:
        repo = Path(git(run.path, "rev-parse", "--path-format=absolute",
                        "--git-common-dir")).parent
        # ``go`` prints the status at the end with a Namespace of its own, which carries
        # no ``remote``: this says what it can rather than raising there.
        remote = getattr(args, "remote", None) or "origin"
        main = git(repo, "rev-parse", "--verify", f"{remote}/main", check=False)
    except (DriverError, OSError):
        return []
    rendering = pinned or commit
    out = []
    if pinned:
        out.append(f"publication: the results are the run's, rendered with {pinned[:12]} "
                   f"(`publish-commit {run.manifest['version']}` takes that back)")
    if not main or main == rendering:
        return out
    ahead = git(repo, "rev-list", "--count", f"{rendering}..{main}", check=False)
    if not ahead or ahead == "0":
        return out
    which = "the commit it renders with" if pinned else "the run's commit"
    out.append(f"publication: {remote}/main is {ahead} commit(s) past {which} "
               f"({rendering[:12]}); a presentation fix among them reaches this release only "
               f"through `publish-commit {run.manifest['version']} {main[:12]}` (a change to a "
               "verdict or a job's definition must not be pinned: it stales the results)")
    return out


def cmd_status(args: argparse.Namespace) -> int:
    """The run's Slurm jobs and suites, then its sweeps' (tools/sweeps_run.py), when it
    has them; the sweeps alone when they were launched without a release run."""
    version = _version(args.version)
    path = run_path(args, version)
    spath = sweeps_path(args, version)
    if not (path / MANIFEST).is_file() and spath is None:
        raise no_run(path, args)
    run = Run(path).load() if (path / MANIFEST).is_file() else None
    sr = _sweeps_run() if spath is not None else None
    sweeps = sr.SweepRun(spath).load() if sr is not None else None
    if run is not None:
        m = run.manifest
        say(f"bngsim {m['version']} run at {m['commit'][:12]} in {run.path} "
            f"(round {run.round}{', dry run' if m.get('dry_run') else ''})")
        for line in publication_lines(run, args):
            say(line)
        _status_jobs(run)
    if sweeps is not None:
        say("")
        sr.print_jobs(sweeps)
    elif run is not None:
        say(f"\nno sweeps for bngsim {version} ({SWEEPS_MANIFEST}): `go {version}` or "
            f"`tools/sweeps_run.py launch {version}` launches them")
    if run is not None:
        show_cost(run.path / MANIFEST, suite_groups(run.path), by="suites", what="the suites")
    if sweeps is not None:
        show_cost(sweeps.path / SWEEPS_MANIFEST, sweep_groups, by="sweeps", what="the sweeps")
    if args.plan == "none":
        return 0
    steps = ([(run.path, _driver(run, "suites"))] if run is not None else []) + (
        [(sweeps.path, sr.plan_argv(sweeps))] if sweeps is not None else [])
    node_cfg = None
    if not in_allocation() and args.plan == "node":
        node_cfg = load_yaml((run or sweeps).config(CORRECTNESS_CONFIG))
    outs = run_steps(steps, node_cfg)
    rc = _status_suites(outs[0]) if run is not None else 0
    if sweeps is not None:
        rc |= sr.print_states(sweeps, outs[-1])
    return rc


# --------------------------------------------------------------------------- #
# publish
# --------------------------------------------------------------------------- #
_PUBLISHED = re.compile(r"^published (\S+) -> (.+)$", re.M)


def published_cost(cost: dict[str, Any] | None, name: str, by: str) -> dict[str, Any] | None:
    """What a published section's provenance says the release run cost: ``name``'s
    share (a suite's or a sweep's) and the whole track's, by phase, as read from sacct
    at publication (``track_cost``)."""
    if not cost:
        return None
    return {"read": cost["read"], "how": cost["how"],
            f"this_{by[:-1]}": (cost.get(by) or {}).get(name) or _rounded(_zero()),
            f"all_{by}": {"total": cost["total"], "phases": cost["phases"]},
            "allocations_not_ended": sum(_array_size(a) for a in cost.get("active") or []),
            "jobs_not_in_sacct": len(cost.get("not_in_sacct") or [])}


def add_cost(out: str, file: str, cost: dict[str, Any] | None, by: str) -> None:
    """Put the release run's cost in the provenance (``file``) of the section ``bench
    publish`` (or ``bench sweep publish``) says it wrote."""
    m = _PUBLISHED.search(out or "")
    if not m or not cost:
        return
    path = Path(m.group(2).strip()) / file
    data = read_json(path)
    if data is None:
        return
    data["release_run_cost"] = published_cost(cost, m.group(1), by)
    try:
        path.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    except OSError as exc:
        say(f"the cost is not in {path.parent.name}/{file}: {exc.strerror or exc}")


def read_cost(manifest_path: Path, groups: Callable[[str], list[str]], *, by: str
              ) -> dict[str, Any] | None:
    """A track's cost for publish (recorded in its manifest once its jobs have
    ended); None, said so, when sacct cannot be read."""
    manifest = read_json(manifest_path)
    if not manifest or not manifest_ids(manifest):
        return None
    try:
        cost = track_cost(manifest, manifest_path.parent, groups, by=by)
    except DriverError as exc:
        say(f"the cost is not published: {exc}")
        return None
    if not read_any(cost):
        say(f"the cost is not published: sacct has no record of the jobs of {manifest_path}")
        return None
    record_cost(manifest_path, cost)
    return cost


def _publish_dsmts(run: Run, pub: Path) -> tuple[bool, str]:
    """Publish the DSMTS snapshot into the publication worktree, through a temporary
    directory so a failed or partial publish leaves no files behind."""
    tmp = pub / ".dsmts-publish"
    if tmp.exists():
        shutil.rmtree(tmp)
    results = run.results or run.path / "results"
    r = run.run_bench(
        ["standards", "dsmts", "publish", "--problems", str(run.path / "problems"),
         "--results", str(results), "--out", str(tmp), "--root", str(run.path)],
        check=False, log="publish-dsmts.txt")
    if r.returncode != 0:
        shutil.rmtree(tmp, ignore_errors=True)
        return False, _failure_text(r)
    src = tmp / "standards" / "dsmts"
    if not src.is_dir():
        shutil.rmtree(tmp, ignore_errors=True)
        return False, "the publish command wrote no DSMTS snapshot"
    dest = pub / "published" / "standards" / "dsmts"
    if dest.exists():
        shutil.rmtree(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src, dest)
    shutil.rmtree(tmp)
    return True, f"{len(list(dest.iterdir()))} snapshot"


DISCONTINUITY_UNBUILT_REASON = (
    "AMICI's build did not finish within its build budget, so AMICI has no points "
    "there; bngsim's points are included")


def discontinuity_unbuilt(run_path: Path, results: Path) -> list[str]:
    """The discontinuity cases to leave out on AMICI alone: those whose AMICI build
    ran out of its build budget in this run. Each must hold on three counts, so the
    skip cannot hide a broken AMICI or drop rows the run has:

    - the AMICI coverage cache (``bench discontinuity``'s, one JSON per case) says
      the build did not finish (``"in": null``) because the build budget ran out (its
      why holds the watcher's ``'timeout':`` key) -- a crashed or erroring build is
      ``null`` too, and the publisher should refuse that run;
    - this run has no AMICI rows for the case (the cache is shared with every other
      checkout, so its entry alone may be another run's);
    - the case is one of the run's own discontinuity problems."""
    cache = run_path / ".cache" / "discontinuity" / "coverage"
    rows = results / "standards" / "discontinuity" / "rows" / "amici"
    out = []
    for path in sorted(cache.glob("*.json")):
        case = path.stem
        try:
            entry = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not (isinstance(entry, dict) and "in" in entry and entry["in"] is None
                and "'timeout':" in str(entry.get("why") or "")):
            continue
        if (rows / f"{case}.jsonl").exists():
            continue
        if not (run_path / "problems" / "standards" / f"discontinuity_{case}.yaml").is_file():
            continue
        out.append(case)
    return out


def _publish_discontinuity(run: Run, pub: Path) -> tuple[bool, str]:
    """Publish the discontinuity snapshot into the publication worktree, through a
    temporary directory so a failed or partial publish leaves no files behind.

    A case whose AMICI build did not finish has no AMICI points, and the publisher
    refuses a run with points missing, so such a case is left out on AMICI alone
    (``--skip case:amici``, named on the page): bngsim's points for it still publish.
    The 0.20.0 snapshot was published that way by hand."""
    tmp = pub / ".discontinuity-publish"
    if tmp.exists():
        shutil.rmtree(tmp)
    results = run.results or run.path / "results"
    cache = run.path / ".cache"
    unbuilt = discontinuity_unbuilt(run.path, results)
    selection = (["--skip", ",".join(f"{c}:amici" for c in unbuilt),
                  "--exclude-reason", DISCONTINUITY_UNBUILT_REASON] if unbuilt else [])
    r = run.run_bench(
        ["discontinuity", "publish", "--problems", str(run.path / "problems"),
         "--results", str(results / "standards" / "discontinuity"),
         "--jobs-results", str(results), "--cache", str(cache),
         "--out", str(tmp), "--root", str(run.path), *selection],
        check=False, log="publish-discontinuity.txt")
    if r.returncode != 0:
        shutil.rmtree(tmp, ignore_errors=True)
        return False, _failure_text(r)
    src = tmp / "standards" / "discontinuity"
    if not src.is_dir():
        shutil.rmtree(tmp, ignore_errors=True)
        return False, "the publish command wrote no discontinuity snapshot"
    dest = pub / "published" / "standards" / "discontinuity"
    if dest.exists():
        shutil.rmtree(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src, dest)
    shutil.rmtree(tmp)
    info = f"{len(list(dest.iterdir()))} snapshot"
    if unbuilt:
        info += (f"; AMICI left out of {', '.join(unbuilt)}: its build did not finish "
                 "within the build budget")
    return True, info


EXTRA_FILES = {
    "sbml-semantic": ("record.json", "sbml_test_suite_results.json",
                      "score_results.json"),
    "sens-conformance": ("record.json", "oracle.json", "fixtures.json",
                         "arbitration.json"),
}
SBML_SELECTION = {"effort": "high", "quick": 0, "case": "", "tag_prefix": ""}
SENS_SELECTION = {"kind": "all", "case": ""}


def _extra_results(run: Run, name: str) -> Path:
    return (run.results or run.path / "results") / "standards" / name


def _extra_complete(run: Run, name: str) -> bool:
    """Whether a standalone standard's result payloads are all present."""
    files = EXTRA_FILES.get(name, ())
    return bool(files) and all((_extra_results(run, name) / f).is_file() for f in files)


def _extra_current(run: Run, name: str) -> tuple[bool, str]:
    """Whether a standalone standard is complete and current for this run's frozen
    harness, and, when it is not, why. Runs in the run's environment (``suite_states``)."""
    files = EXTRA_FILES.get(name, ())
    if not files:
        return False, f"unknown standard {name}"
    missing = [f for f in files if not (_extra_results(run, name) / f).is_file()]
    if missing:
        return False, "missing " + ", ".join(missing)
    record = read_json(_extra_results(run, name) / "record.json")
    if record is None:
        return False, "record.json is unreadable"
    try:
        from bench import sens_conformance, standards
    except Exception as exc:  # noqa: BLE001 - a missing harness is not current
        return False, f"cannot import the run's harness: {type(exc).__name__}: {exc}"
    if name == "sbml-semantic":
        if record.get("name") != standards.NAME:
            return False, f"record.json is for {record.get('name')}, not {standards.NAME}"
        if record.get("conventions") != standards.CONVENTIONS:
            return False, "record.json used different SBML conventions"
        if record.get("shard"):
            return False, "record.json is one shard, not the merged SBML semantic run"
        if list(record.get("engines") or []) != list(standards.ALL_RUN_ENGINES):
            return False, ("record.json does not have all four engines and "
                           "BNGsim's two conventions")
        if record.get("selection") != SBML_SELECTION:
            return False, "record.json is a subset, not the full SBML semantic selection"
        for key, filename in (("fair", "sbml_test_suite_results.json"),
                              ("official", "score_results.json")):
            entry = (record.get("files") or {}).get(key) or {}
            payload = _extra_results(run, name) / filename
            if not entry.get("sha256") or standards.sha256_file(payload) != entry["sha256"]:
                return False, f"{filename} does not match record.json"
        if not standards._current(record):
            return False, "record.json is stale for this run's bngsim and SBML suite"
        return True, "complete and current"
    if record.get("name") != sens_conformance.NAME:
        return False, f"record.json is for {record.get('name')}, not {sens_conformance.NAME}"
    if record.get("selection") != SENS_SELECTION:
        return False, "record.json is a subset, not the full sensitivity conformance selection"
    if not sens_conformance.current(record):
        return False, "record.json is stale for this run's bngsim and AMICI"
    return True, "complete and current"


def _extra_state(run: Run, name: str) -> dict[str, Any]:
    """One standalone standard as a status row: one artifact, missing/stale/fresh."""
    ok, why = _extra_current(run, name)
    state = "fresh" if ok else ("missing" if why.startswith("missing ") else "stale")
    return {"jobs": 1, "states": {state: 1}, "complete": ok,
            "open": [] if ok else [{"job": name, "state": state, "reason": why}]}


def _extra_states_for_publish(run: Run) -> dict[str, Any] | None:
    """The standalone standards' states from the frozen run environment, or None when
    the run's ``suites`` command could not answer (an old harness, a failed step)."""
    if not run.extra_standards:
        return {}
    done = SHELL.run(_driver(run, "suites"), cwd=run.path, env=clean_env(), check=False,
                     log=run.state / "logs" / "suites-publish.txt")
    if done.returncode != 0:
        return None
    try:
        data = json.loads(done.out.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return None
    return {name: data.get(name) for name in run.extra_standards}


def _failure_text(r) -> str:
    """Why a bench command failed, in one line: what it said (pixi's own WARN lines
    left out), or for a crash the exception, the traceback's last line."""
    why = [ln for ln in (r.err or r.out).strip().splitlines()
           if ln.strip() and not ln.lstrip().startswith("WARN ")]
    if any(ln.startswith("Traceback (most recent call last)") for ln in why):
        why = why[-1:]
    return " ".join(why[:2])[:300] or f"exit {r.returncode}"


def _run_extra_standard(run: Run, name: str, *, force: bool = False) -> tuple[bool, str]:
    """Run a standalone standard on the compute node when its results are missing or
    stale. These two standards are commands, not ``bench submit`` patterns.
    Publishing runs on a compute node, so it can produce them in the frozen run
    worktree before it publishes them; a complete result is reused unless ``force``
    is set, and a dry run never executes them.
    """
    if not force and _extra_complete(run, name):
        return True, "results already complete"
    if run.manifest.get("dry_run"):
        return False, "a dry run has no results"
    cache = run.path / ".cache"
    results = _extra_results(run, name)
    shard_dirs: list[Path] = []
    if name == "sbml-semantic":
        fetched = run.run_bench(["standards", "fetch", "--cache", str(cache)],
                                check=False, log=f"{name}-fetch.txt")
        if fetched.returncode != 0:
            return False, _failure_text(fetched)
        # AMICI compiles each case's model; the case list is sharded across
        # parallel processes so a release does not need one ~10 h allocation.
        from concurrent.futures import ThreadPoolExecutor

        def run_shard(i: int):
            return run.run_bench(
                ["standards", "run", "--engines", "all", "--shard",
                 f"{i}/{SBML_SHARDS}", "--cache", str(cache), "--results",
                 str(results.parent / f"{results.name}-shard-{i}")],
                check=False, log=f"{name}-run-{i}.txt")

        with ThreadPoolExecutor(max_workers=SBML_SHARDS) as pool:
            runs = list(pool.map(run_shard, range(1, SBML_SHARDS + 1)))
        bad = next((r for r in runs if r.returncode != 0), None)
        if bad is not None:
            return False, _failure_text(bad)
        shard_dirs = [results.parent / f"{results.name}-shard-{i}"
                      for i in range(1, SBML_SHARDS + 1)]
        merged = run.run_bench(
            ["standards", "merge", "--shards", *(str(d) for d in shard_dirs),
             "--out", str(results)], check=False, log=f"{name}-merge.txt")
        if merged.returncode != 0:
            return False, _failure_text(merged)
        commands = [
            ["standards", "score", "--cache", str(cache), "--results", str(results)],
        ]
    elif name == "sens-conformance":
        commands = [
            ["sens-conformance", "prepare", "--cache", str(cache)],
            ["sens-conformance", "run", "--cache", str(cache),
             "--results", str(results)],
        ]
    else:
        return False, f"unknown standard {name}"
    for i, argv in enumerate(commands, 1):
        r = run.run_bench(argv, check=False, log=f"{name}-{i}.txt")
        if r.returncode != 0:
            return False, _failure_text(r)
    for directory in shard_dirs:
        shutil.rmtree(directory, ignore_errors=True)
    missing = [f for f in EXTRA_FILES[name]
               if not (_extra_results(run, name) / f).is_file()]
    if missing:
        return False, ("the commands finished but results are incomplete: missing "
                       + ", ".join(missing))
    if read_json(_extra_results(run, name) / "record.json") is None:
        return False, "the commands finished but record.json is unreadable"
    return True, "commands finished; results written"


def _prepare_extra_standards(run: Run) -> dict[str, tuple[bool, str]]:
    """Run the standalone standards whose results are missing or stale, on the
    compute node, before the publication worktree exists. Returns each one's
    publishability and why. The states come from the frozen run environment; if it
    cannot answer, a complete result is reused and a missing one is run."""
    if not run.extra_standards:
        return {}
    states = _extra_states_for_publish(run)
    prepared: dict[str, list[Any]] = {}
    ran = []
    for name in run.extra_standards:
        state = (states or {}).get(name)
        if state is not None and state.get("complete"):
            prepared[name] = [True, "results already complete and current"]
            continue
        ok, info = _run_extra_standard(run, name, force=state is not None)
        prepared[name] = [ok, info]
        if ok:
            ran.append(name)
    if ran:
        after = _extra_states_for_publish(run)
        if after is not None:
            for name in ran:
                state = after.get(name)
                if state is None:
                    prepared[name] = [False, "could not check the results after running"]
                elif not state.get("complete"):
                    why = "; ".join(str(o.get("reason") or o.get("state"))
                                    for o in state.get("open") or []) or "not current"
                    prepared[name] = [False, f"results written but not current: {why}"]
                else:
                    prepared[name] = [True, "results written and current"]
    return {name: (bool(ok), str(info)) for name, (ok, info) in prepared.items()}


def _publish_extra_standard(run: Run, pub: Path, name: str) -> tuple[bool, str]:
    """Publish one standalone standard into the publication worktree."""
    tmp = pub / f".{name}-publish"
    if tmp.exists():
        shutil.rmtree(tmp)
    results = _extra_results(run, name)
    command = "standards" if name == "sbml-semantic" else name
    r = run.run_bench(
        [command, "publish", "--results", str(results), "--out", str(tmp),
         "--root", str(run.path)],
        check=False, log=f"publish-{name}.txt")
    if r.returncode != 0:
        shutil.rmtree(tmp, ignore_errors=True)
        return False, _failure_text(r)
    src = tmp / "standards" / name
    if not src.is_dir():
        shutil.rmtree(tmp, ignore_errors=True)
        return False, f"the publish command wrote no {name} snapshot"
    dest = pub / "published" / "standards" / name
    if dest.exists():
        shutil.rmtree(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src, dest)
    shutil.rmtree(tmp)
    return True, f"{len(list(dest.iterdir()))} snapshot"


def _publish_sharding(run: Run, pub: Path) -> tuple[bool, str]:
    """Publish the sens_shard snapshot into the publication worktree."""
    tmp = pub / ".sharding-publish"
    if tmp.exists():
        shutil.rmtree(tmp)
    results = run.results or run.path / "results"
    r = run.run_bench(
        ["sharding", "publish", "--problems", str(run.path / "problems"),
         "--results", str(results), "--out", str(tmp), "--root", str(run.path)],
        check=False, log="publish-sharding.txt")
    if r.returncode != 0:
        shutil.rmtree(tmp, ignore_errors=True)
        return False, _failure_text(r)
    src = tmp / "sharding"
    if not src.is_dir():
        shutil.rmtree(tmp, ignore_errors=True)
        return False, "the publish command wrote no sharding snapshot"
    dest = pub / "published" / "sharding"
    if dest.exists():
        shutil.rmtree(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src, dest)
    shutil.rmtree(tmp)
    return True, f"{len(list(dest.iterdir()))} snapshot"


def _publish_suites(run: Run, pub: Path, version: str,
                    prepared: dict[str, tuple[bool, str]] | None = None
                    ) -> tuple[list[str] | None, list[tuple[str, str]]]:
    """``bench publish`` of every suite, the standards sets and parameter sharding
    into the publication worktree, then the index, and one commit; its body (None
    when nothing is complete) and what it could not publish, each with why. Each
    suite snapshot's manifest.json says what the release run cost
    (``release_run_cost``). ``prepared`` is the standalone standards' state from
    ``_prepare_extra_standards``."""
    done, skipped = [], []
    if prepared is None:
        prepared = _prepare_extra_standards(run)
    cost = read_cost(run.path / MANIFEST, suite_groups(run.path), by="suites")
    for suite in run.suites:
        r = run.run_bench(["publish", suite, "--offline", "--out", str(pub / "published")],
                          check=False, log=f"publish-{suite}.txt")
        if r.returncode == 0:
            add_cost(r.out, "manifest.json", cost, "suites")
            done.append(suite)
            say(f"published {suite}")
        else:
            # pixi prints its own WARN lines first; the reason is what bench said.
            skipped.append((suite, _failure_text(r)))
            say(f"NOT published {suite}: {skipped[-1][1]}")
    standards_done = []
    for name, publisher in (("dsmts", _publish_dsmts),
                            ("discontinuity", _publish_discontinuity)):
        if name not in run.standards:
            continue
        ok, info = publisher(run, pub)
        if ok:
            standards_done.append((name, info))
            say(f"published {name} ({info})")
        else:
            skipped.append((name, info))
            say(f"NOT published {name}: {info}")
    for name in run.extra_standards:
        ok, info = prepared.get(name, (False, "not prepared"))
        if not ok:
            skipped.append((name, info))
            say(f"NOT published {name}: {info}")
            continue
        ok, info = _publish_extra_standard(run, pub, name)
        if ok:
            standards_done.append((name, info))
            say(f"published {name} ({info})")
        else:
            skipped.append((name, info))
            say(f"NOT published {name}: {info}")
    sharding_done = []
    if run.sharding:
        ok, info = _publish_sharding(run, pub)
        if ok:
            sharding_done.append(("parameter sharding", info))
            say(f"published parameter sharding ({info})")
        else:
            skipped.append(("parameter sharding", info))
            say(f"NOT published parameter sharding: {info}")
    if not done and not standards_done and not sharding_done:
        say("no suite, standard or sharding result is complete: nothing published")
        return None, skipped
    run.run_bench(["publish", "--index", "--out", str(pub / "published")], log="publish-index.txt")
    rep = {}
    if (run.state / "report.json").exists():
        rep = json.loads((run.state / "report.json").read_text(encoding="utf-8"))
        rep = rep.get("suites") or {}
    git(pub, "add", "--", "published")

    def tally(s: str) -> str:
        t = (rep.get(s) or {}).get("bngsim")
        return (f": BNGsim correct {t['correct']} of {t['jobs']}, wrong {t['wrong']}, "
                f"declines {t['declines']}" if t else "")
    body = [f"bench publish on the results of the bngsim {version} release run (commit",
            f"{run.manifest['commit'][:12]}; docs/release_run.md), then bench publish --index.", "",
            *[f"- {s}{tally(s)}" for s in done],
            *[f"- {s}: {what}" for s, what in standards_done],
            *[f"- {s}: {what}" for s, what in sharding_done]]
    if skipped:
        body += ["", LEFT_OUT_HEAD,
                 *[f"- {s}: {w}" for s, w in skipped]]
    _commit(pub, f"Publish the bngsim {version} results of {len(done)} "
                 f"suite{'s' if len(done) != 1 else ''}", body)
    return body, skipped


def _sweep_published(out: str) -> str:
    """What ``bench sweep publish`` published, from the section's provenance: the models
    it holds and how many of them are timed."""
    m = re.search(r"^published \S+ -> (.+)$", out, re.M)
    prov = read_json(Path(m.group(1).strip()) / "provenance.json") if m else None
    if not prov:
        return "published"
    return f"{prov.get('rows')} models, {prov.get('timed')} timed" + (
        " (partial)" if prov.get("partial") else "")


def sweeps_on_main(repo: Path, ref: str, version: str) -> set[str]:
    """The sweeps ``ref`` (the remote's main) already holds a published section of
    ``version`` for (``published/sweeps/<sweep>/bngsim-<version>-<build>/``)."""
    done = SHELL.run(["git", "-C", str(repo), "ls-tree", "-r", "-d", "--name-only", ref, "--",
                      "published/sweeps"], env=clean_env(), check=False)
    pat = re.compile(rf"^published/sweeps/([^/]+)/bngsim-{re.escape(version)}-[^/]+$")
    return {m.group(1) for ln in done.out.splitlines() if (m := pat.match(ln.strip()))}


def _unchanged_on(pub: Path, ref: str, name: str) -> bool:
    """Whether ``bench sweep publish`` just wrote ``name``'s sweep directory exactly as
    ``ref`` holds it, every file but each section's provenance.json (its creation time
    and cost share differ on every publish)."""
    where = f"published/sweeps/{name}"
    git(pub, "add", "-A", "--", where)
    return SHELL.run(["git", "-C", str(pub), "diff", "--cached", "--quiet", ref, "--", where,
                      f":(exclude,glob){where}/**/provenance.json"],
                     env=clean_env(), check=False).returncode == 0


def _starts_with_mains(pub: Path, ref: str, name: str) -> bool:
    """Whether the branch started with ``ref``'s copy of ``name``'s sweep directory, so
    a section published over it replaces main's when merged (else the merge conflicts,
    or keeps both builds' sections)."""
    return SHELL.run(["git", "-C", str(pub), "diff", "--quiet", "HEAD", ref, "--",
                      f"published/sweeps/{name}"], env=clean_env(), check=False).returncode == 0


def _put_back(pub: Path, name: str) -> None:
    """``name``'s sweep directory as the branch had it before ``bench sweep publish``."""
    where = f"published/sweeps/{name}"
    git(pub, "reset", "--quiet", "--", where)
    git(pub, "checkout", "--quiet", "HEAD", "--", where, check=False)  # absent at HEAD: none
    git(pub, "clean", "-fdq", "--", where)


def _publish_sweeps(sweeps, sr, pub: Path, version: str, names: list[str], *,
                    on_main: set[str] = frozenset(), remote: str = "origin",
                    index: Callable[[], Any] | None = None
                    ) -> tuple[list[str] | None, list[tuple[str, str]]]:
    """``bench sweep publish`` of every complete sweep of ``names`` (``bench sweep plan``
    shows none of its jobs missing, stale or waiting) into the publication worktree's
    published/sweeps/, then ``index`` (``bench publish --index``) unless the branch starts
    before the remote's main (whose publication the index would leave out), and one
    commit; its body (None when none is published), and the sweeps not published, each
    with why.

    A sweep ``on_main`` (main has a section of ``version``) is published again and
    compared: written just as main has it, it is put back and named unchanged; a re-run
    of the release that changed it publishes it over main's section, when the branch
    started with main's copy of it (else it is put back and listed: rebase, publish
    again). One whose results here are not complete is listed, as any other, with main
    keeping its section."""
    m = sweeps.manifest
    whole = ("a dry run: nothing was submitted" if m.get("dry_run") else
             f"a pilot of {m['sample']} models a sweep (bench sweep publish --allow-partial "
             "publishes one by hand)" if m.get("sample") else None)
    if whole:
        say(f"NOT published, the sweeps ({sweeps.path / sr.MANIFEST}): {whole}")
        return None, [(n, whole) for n in names]
    main = f"{remote}/main"
    plan = SHELL.run(sr.plan_argv(sweeps), cwd=sweeps.path, env=clean_env(), check=False,
                     log=sweeps.state / "logs" / "plan-publish.txt")
    states = sr.parse_plan(plan.out)
    published, pending, unchanged = [], [], []
    cost = read_cost(sweeps.path / sr.MANIFEST, sweep_groups, by="sweeps")
    for name in names:
        st = states.get(name)
        if not st:
            tail = " ".join((plan.err or plan.out).strip().splitlines()[-2:])[:300]
            pending.append((name, "bench sweep plan lists no job of it"
                            + (f" (exit {plan.returncode}: {tail})" if plan.returncode else "")))
        elif not st["complete"]:
            pending.append((name, f"{st['open']} of {st['jobs']} jobs without a current result ("
                            + ", ".join(f"{k} {st['states'][k]}" for k in sr.OPEN_STATES
                                        if st["states"].get(k)) + ")"
                            + (f"; {main} keeps its bngsim {version} section"
                               if name in on_main else "")))
        else:
            tcfg = sweeps.config(TIMING_CONFIG)
            r = sweeps.sweep(["publish", "--out", str(pub / "published" / "sweeps"),
                              *(["--slurm-config", str(tcfg)] if tcfg else []), name],
                             check=False, log=f"publish-{name}.txt")
            if r.returncode == 0:
                add_cost(r.out, "provenance.json", cost, "sweeps")
                if name in on_main and _unchanged_on(pub, main, name):
                    _put_back(pub, name)
                    unchanged.append(name)
                    continue
                if name in on_main and not _starts_with_mains(pub, main, name):
                    _put_back(pub, name)
                    pending.append((name, f"changed, but the branch starts before {main}'s copy "
                                    f"of it: publish it from {main}'s commit (publish {version} "
                                    f"--sweeps-only --sweeps {name} --commit <its sha>)"))
                    say(f"NOT published sweep {name}: {pending[-1][1]}")
                    continue
                what = _sweep_published(r.out)
                if name in on_main:
                    what += f" (replaces the bngsim {version} section {main} has)"
                published.append((name, what))
                say(f"published sweep {name}")
                continue
            pending.append((name, _failure_text(r)))
        say(f"NOT published sweep {pending[-1][0]}: {pending[-1][1]}")
    if unchanged:
        say(f"already published at bngsim {version} on {main}, unchanged, so left out: "
            + ", ".join(unchanged))
    if not published:
        return None, pending
    stale_index = None
    if index is not None:
        has_main = SHELL.run(["git", "-C", str(pub), "rev-parse", "--verify", "--quiet",
                              f"{main}^{{commit}}"], env=clean_env(), check=False)
        behind = has_main.returncode == 0 and not _is_ancestor(pub, main, "HEAD")
        if not behind:
            index()
        else:
            stale_index = (f"The index (bench publish --index) is not regenerated for these "
                           f"sweeps: the branch starts before {main}, whose publication it "
                           "would leave out. Rebase on it, then run bench publish --index.")
            say(stale_index)
    git(pub, "add", "-A", "--", "published")
    body = [f"bench sweep publish on the results of the bngsim {version} sweeps (commit",
            f"{m['commit'][:12]}; docs/sweeps.md), into published/sweeps/"
            + (", then bench publish --index." if index is not None and not stale_index
               else "."), "",
            *[f"- {n}: {what}" for n, what in published]]
    if unchanged:
        body += ["", f"Already published at bngsim {version} on {main}, and unchanged: "
                     + ", ".join(unchanged)]
    if stale_index:
        body += ["", stale_index]
    if pending:
        body += ["", LEFT_OUT_HEAD,
                 *[f"- {n}: {w}" for n, w in pending]]
    _commit(pub, f"Publish the bngsim {version} results of {len(published)} "
                 f"sweep{'s' if len(published) != 1 else ''}", body)
    return body, pending


def free_branch(repo: Path, branch: str, main: str) -> None:
    """Make way for a new publication branch: an old local one that ``main`` has merged
    is deleted (a second publication of the same release, say the sweeps after the
    suites); one it has not merged stops publish."""
    if SHELL.run(["git", "-C", str(repo), "rev-parse", "--verify", "--quiet",
                  f"refs/heads/{branch}"], env=clean_env(), check=False).returncode != 0:
        return
    if not _is_ancestor(repo, f"refs/heads/{branch}", main):
        raise DriverError(f"a branch {branch} is there already, and {main} has not merged it: "
                          f"finish that publication, or `git -C {repo} branch -D {branch}`")
    git(repo, "branch", "-D", branch)
    say(f"deleted the local branch {branch}, which {main} has merged")


def cmd_publish_commit(args: argparse.Namespace) -> int:
    """Record (or clear) the commit whose code renders this run's publication. The
    autopilot runs ``publish`` with no arguments of its own, so this is how an
    unattended release is told to present its results with newer code."""
    version = _version(args.version)
    path = run_path(args, version)
    if not (path / MANIFEST).is_file():
        raise no_run(path, args)
    run = Run(path).load()
    commit = run.manifest["commit"]
    if not args.commit:
        if run.manifest.pop("publish_commit", None) is None:
            say(f"the publication of bngsim {version} already renders with the run's own commit "
                f"{commit[:12]}")
            return 0
        run.save()
        run.event(f"publish renders with the run's own commit {commit[:12]} again")
        say(f"the publication of bngsim {version} renders with the run's own commit "
            f"{commit[:12]} again")
        return 0
    repo = Path(git(path, "rev-parse", "--path-format=absolute", "--git-common-dir")).parent
    rendered = git(repo, "rev-parse", "--verify", f"{args.commit}^{{commit}}", check=False)
    if not rendered:
        raise DriverError(f"{args.commit}: no such commit in {repo}")
    run.manifest["publish_commit"] = rendered
    run.save()
    run.event(f"publish renders with {rendered[:12]} ({args.commit}), not the run's "
              f"{commit[:12]}")
    say(f"the publication of bngsim {version} will render the results measured at "
        f"{commit[:12]} with the code of {rendered[:12]} ({args.commit})")
    if git(repo, "merge-base", commit, rendered, check=False) != commit:
        say(f"note: {rendered[:12]} does not have {commit[:12]} in its history")
    return 0


def publish_commit(repo: Path, base: Any, args: argparse.Namespace) -> str:
    """The commit whose code renders the publication: the run's own, unless another is
    asked for with ``--commit`` or carried in the run's manifest (``publish_commit``,
    set by ``publish-commit``, which is what the autopilot reads since it runs publish
    with no arguments of its own).

    The results are the run's whatever this is -- a publication worktree holds the
    run's records and only the code that presents them -- so this is for a presentation
    fix that landed after the run began. It is not a way to re-judge: newer code that
    changes a verdict or a job's definition stales the run's results, and `bench
    publish` then refuses them as not current, which is the right answer and says so.
    """
    commit = base.manifest["commit"]
    ref = getattr(args, "commit", None) or base.manifest.get("publish_commit")
    if not ref:
        return commit
    rendered = git(repo, "rev-parse", "--verify", f"{ref}^{{commit}}", check=False)
    if not rendered:
        raise DriverError(f"--commit {ref}: no such commit in {repo}")
    if rendered == commit:
        return commit
    if git(repo, "merge-base", commit, rendered, check=False) != commit:
        say(f"note: {rendered[:12]} ({ref}) does not have the run's commit {commit[:12]} in its "
            "history: the code publishing these results is not a later version of the code that "
            "measured them")
    say(f"publishing the results measured at {commit[:12]} with the code of {rendered[:12]} "
        f"({ref}); if a suite is refused as not current, that code judges it differently and the "
        "override is the wrong tool for it")
    return rendered


def plan_upstream(base: Any, pub: Path) -> None:
    """Regenerate upstream/PLAN.md for what the publication adds to the reference-failure
    ledger, and commit it: CI fails a stale one (tests/test_upstream_kits.py), and a
    results pull request must not wait on a person for a derived file. Run in the run's
    environment on the publication's own script, which writes its own checkout's plan.
    A plan that cannot be made is said, not fatal: CI then says what is wrong."""
    script = pub / "tools" / "upstream_kits.py"
    if not script.is_file():
        return
    done = SHELL.run([*base.python, str(script), "plan"], cwd=base.path, env=clean_env(),
                     check=False)
    if done.returncode != 0:
        say(f"upstream/PLAN.md not regenerated ({done.returncode}): "
            f"{(done.err or done.out).strip()[-300:]}")
        return
    if git(pub, "status", "--porcelain", "--", "upstream", check=False):
        git(pub, "add", "--", "upstream")
        git(pub, "commit", "--quiet", "-m", "Regenerate upstream/PLAN.md for the published results")
        say("upstream/PLAN.md regenerated and committed")


def cmd_publish(args: argparse.Namespace) -> int:
    """Every complete suite (``bench publish``), the standards sets, parameter
    sharding and every complete sweep (``bench sweep publish``), on a new branch,
    one commit each; what is not complete is listed. The standalone standards are
    run on the compute node first when their results are missing or stale."""
    version = _version(args.version)
    if args.sweeps_only and args.no_sweeps:
        raise DriverError("--sweeps-only and --no-sweeps leave nothing to publish")
    path = run_path(args, version)
    spath = None if args.no_sweeps else sweeps_path(args, version)
    if args.sweeps_only and spath is None:
        raise DriverError(f"no sweeps of bngsim {version}: no {SWEEPS_MANIFEST} in {path} or "
                          f"{runs_home(args) / f'sweeps-bngsim-{version}'}")
    if not args.sweeps_only and not (path / MANIFEST).is_file():
        raise no_run(path, args)
    run = None if args.sweeps_only else Run(path).load()
    sr = _sweeps_run() if spath is not None else None
    sweeps = sr.SweepRun(spath).load() if sr is not None else None
    base = run or sweeps
    names = list(sweeps.sweeps) if sweeps is not None else []
    if args.sweeps:
        want = [n.strip() for n in args.sweeps.split(",") if n.strip()]
        bad = [n for n in want if n not in names]
        if bad:
            raise DriverError(f"not a sweep of this run: {', '.join(bad)} "
                              f"(its sweeps: {', '.join(names) or 'none'})")
        names = want
    home = runs_home(args)
    branch = f"publish-{'sweeps-' if args.sweeps_only else ''}bngsim-{version}"
    pub = home / branch
    if pub.exists():
        raise DriverError(f"{pub} exists: finish or remove that publication first")
    repo = Path(git(base.path, "rev-parse", "--path-format=absolute", "--git-common-dir")).parent
    if not args.no_fetch and not args.here:
        # Before going to a compute node: what the remote's main has merged and publishes.
        git(repo, "fetch", "--quiet", args.remote, check=False)
    if not in_allocation() and not args.here:
        return reexec_on_node(args, load_yaml(base.config(CORRECTNESS_CONFIG)), PUBLISH_MINUTES)
    # Before the publication worktree exists: the standalone standards may need to
    # run, and an interrupted publish must not leave a worktree the next one refuses.
    prepared = _prepare_extra_standards(run) if run is not None else {}
    free_branch(repo, branch, f"{args.remote}/main")
    commit = base.manifest["commit"]
    if run is not None and sweeps is not None and sweeps.manifest.get("commit") != commit:
        say(f"note: the sweeps ran at {str(sweeps.manifest.get('commit'))[:12]}, the suites at "
            f"{commit[:12]}; the branch starts at the suites'")
    rendered = publish_commit(repo, base, args)
    on_main = sweeps_on_main(repo, f"{args.remote}/main", version) if sweeps is not None else set()
    git(repo, "worktree", "add", "--quiet", "-b", branch, str(pub), rendered)
    body: list[str] = []
    if rendered != commit:
        body += [f"The results are the run's, measured at `{commit[:12]}`. This publication is "
                 f"rendered with `{rendered[:12]}`, which the run predates: only how a result is "
                 "presented differs, never what was measured. Every suite and sweep published "
                 "here was still judged complete and current under that code.", ""]
    # What a half that published nothing could not include: its own commit, which lists
    # it, was never made, so the body lists it (the autopilot stops on the list).
    left: list[tuple[str, str]] = []
    if run is not None:
        sbody, skipped = _publish_suites(run, pub, version, prepared)
        body += sbody or []
        if not sbody:
            left += skipped
    pending: list[tuple[str, str]] = []
    if sweeps is not None:
        def index() -> None:
            out = ["publish", "--index", "--out", str(pub / "published")]
            if run is not None:
                run.run_bench(out, log="publish-index-sweeps.txt")
            else:
                SHELL.run([*sr.bench_cmd(sweeps.manifest), *out], cwd=sweeps.path,
                          env=clean_env(), log=sweeps.state / "logs" / "publish-index.txt")

        sbody, pending = _publish_sweeps(sweeps, sr, pub, version, names, on_main=on_main,
                                         remote=args.remote, index=index)
        body += ([""] if body and sbody else []) + (sbody or [])
        if not sbody and not (sweeps.manifest.get("dry_run") or sweeps.manifest.get("sample")):
            left += pending
    elif run is not None and not args.no_sweeps:
        say(f"no sweeps for bngsim {version} ({SWEEPS_MANIFEST}): none published")
    waiting = f"sweeps not published yet: {', '.join(n for n, _ in pending)}"
    if not body:
        git(repo, "worktree", "remove", "--force", str(pub))
        git(repo, "branch", "-D", branch)
        say("nothing is complete and new: nothing published (the publication branch is "
            "removed)")
        if pending:
            say(waiting)
        return 1
    plan_upstream(base, pub)
    if left:
        body += ["", LEFT_OUT_HEAD, *[f"- {n}: {w}" for n, w in left]]
    pr = base.state / ("PUBLISH-SWEEPS-PR.md" if args.sweeps_only else "PUBLISH-PR.md")
    pr.parent.mkdir(parents=True, exist_ok=True)
    pr.write_text("\n".join(body) + "\n", encoding="utf-8")
    title = f"Publish the bngsim {version} {'sweeps' if args.sweeps_only else 'results'}"
    say("")
    say(f"{branch} committed in {pub}. Review, then:")
    say(f"  git -C {pub} push -u origin {branch}")
    say(f"  gh pr create --repo {PR_REPO} --base main --head {branch} "
        f"--title '{title}' --body-file {pr}")
    if pending and not (sweeps.manifest.get("dry_run") or sweeps.manifest.get("sample")):
        say(f"{waiting}; once they are complete and this branch is merged, "
            f"`tools/release_run.py publish {version} --sweeps-only`")
    main_now = git(repo, "rev-parse", "origin/main", check=False)
    if main_now and main_now != commit:
        say(f"note: origin/main has moved past the run's commit; if the PR conflicts in "
            f"published/, rebase it and run `bench publish --index` again there")
    return 0


# --------------------------------------------------------------------------- #
# go: every step up to a submitted run
# --------------------------------------------------------------------------- #
def find_pr(branch: str, local: str | None = None) -> dict[str, Any] | None:
    """The newest pull request on PR_REPO from ``branch`` of PR_REPO itself, or None. A
    fork's branch of the same name is not this release's bump, so it never counts. A
    closed one counts only while its head is ``local`` (the bump worktree's HEAD):
    GitHub keeps listing a closed pull request under its head name after the branch is
    deleted, and that one must not stop a new bump."""
    done = SHELL.run(["gh", "pr", "list", "--repo", PR_REPO, "--head", branch, "--state", "all",
                      "--json", "number,state,url,headRefOid,isCrossRepository", "--limit", "20"],
                     env=clean_env())
    prs = [p for p in json.loads(done.out or "[]") if not p.get("isCrossRepository")
           and (p.get("state") != "CLOSED" or (local is not None and p.get("headRefOid") == local))]
    return max(prs, key=lambda p: p["number"]) if prs else None


def pr_head_commit(number: int) -> str | None:
    """The head commit GitHub shows for the pull request now."""
    done = SHELL.run(["gh", "pr", "view", str(number), "--repo", PR_REPO, "--json", "headRefOid"],
                     env=clean_env(), check=False)
    if done.returncode != 0:
        raise DriverError(f"gh pr view {number} failed ({done.returncode}): "
                          f"{(done.err or done.out).strip()}")
    return json.loads(done.out or "{}").get("headRefOid")


def pr_checks(number: int) -> list[dict[str, Any]]:
    """The pull request's checks (name, state, bucket, link); [] while none is reported."""
    done = SHELL.run(["gh", "pr", "checks", str(number), "--repo", PR_REPO, "--json",
                      "name,state,bucket,link"], env=clean_env(), check=False)
    text = done.out.strip()
    if text.startswith("["):
        return json.loads(text)
    if "no checks reported" in (done.err + done.out):
        return []
    raise DriverError(f"gh pr checks {number} failed ({done.returncode}): "
                      f"{(done.err or done.out).strip()}")


def wait_for_checks(number: int, *, timeout: float = CI_TIMEOUT_SECONDS,
                    poll: float = CI_POLL_SECONDS, sleep=time.sleep,
                    clock=time.monotonic) -> tuple[str, list[dict[str, Any]], str | None]:
    """Poll the pull request's checks until they have all ended, with the head commit
    they are of: ("pass", checks, head) when every one passed or was skipped, and at
    least one passed, on two looks in a row at the same head, so a check that registers
    late, or a push between the looks, is not missed; ("skipped", checks, head) when
    every one was skipped on two such looks (nothing ran: not a pass); ("fail", the
    failed ones, head) as soon as one fails or is cancelled; ("timeout", checks, head)
    after ``timeout`` seconds. The caller merges only that head (``gh pr merge
    --match-head-commit``)."""
    start, passed_once, skipped_once = clock(), None, None
    while True:
        head = pr_head_commit(number)
        checks = pr_checks(number)
        steady = pr_head_commit(number) == head  # no push while the checks were read
        failed = [c for c in checks if c.get("bucket") in ("fail", "cancel")]
        if failed and steady:
            return "fail", failed, head
        look = (head, sorted(c.get("name", "") for c in checks))
        ended = (steady and head and checks
                 and all(c.get("bucket") in ("pass", "skipping") for c in checks))
        if ended and any(c.get("bucket") == "pass" for c in checks):
            if passed_once == look:
                return "pass", checks, head
            passed_once, skipped_once = look, None
        elif ended:
            if skipped_once == look:
                return "skipped", checks, head
            passed_once, skipped_once = None, look
        else:
            passed_once = skipped_once = None
        if clock() - start >= timeout:
            return "timeout", checks, head
        sleep(poll)


def _bump_clean(wt: Path, ccfg: dict[str, Any]) -> list[str]:
    """What the bump worktree's records say was not clean (doctor, tests)."""
    state = wt / STATE
    bad = []
    part = ccfg.get("partition") or "correctness"
    doc = state / f"doctor-{part}.txt"
    if not (doc.exists() and re.search(r"^READY$", doc.read_text(encoding="utf-8"), re.M)):
        bad.append(f"bench doctor on {part} ({doc})")
    rc = state / "tests.rc"
    if not (rc.exists() and rc.read_text().strip() == "0"):
        bad.append(f"the unit tests ({state / 'tests.txt'})")
    return bad


def _is_ancestor(repo: Path, a: str, b: str) -> bool:
    return SHELL.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", a, b],
                     env=clean_env(), check=False).returncode == 0


def push_bump(wt: Path, remote: str, branch: str, pr_head: str | None) -> bool:
    """Push the bump branch when the worktree is ahead of the pull request (or there is
    none yet). True when it pushed. A PR ahead of the worktree (a reviewer's commit) is
    left as it is; one that has diverged from it stops go."""
    local = git(wt, "rev-parse", "HEAD")
    if pr_head == local:
        return False
    if pr_head is not None:
        git(wt, "fetch", "--quiet", remote, branch, check=False)
        if _is_ancestor(wt, local, pr_head):
            say(f"the pull request has commits {wt} lacks; its head ({pr_head[:12]}) is used")
            return False
        if not _is_ancestor(wt, pr_head, local):
            raise DriverError(f"{branch} in {wt} and the pull request's head ({pr_head[:12]}) "
                              "have diverged: bring them together by hand, then go again")
    say(f"== push {branch}")
    git(wt, "push", "--quiet", "-u", remote, branch)
    return True


def wait_for_head(branch: str, sha: str, *, timeout: float = 300, poll: float = 10,
                  sleep=time.sleep, clock=time.monotonic) -> dict[str, Any] | None:
    """The pull request once GitHub shows ``sha`` as its head (right after a push it may
    still show the previous one, and that commit's checks)."""
    start = clock()
    while True:
        pr = find_pr(branch, sha)
        if pr is not None and pr.get("headRefOid") == sha:
            return pr
        if clock() - start >= timeout:
            return pr
        sleep(poll)


def _mail_user(args: argparse.Namespace, repo: Path) -> str | None:
    if args.mail_user:
        return args.mail_user
    done = SHELL.run(["git", "-C", str(repo), "config", "user.email"], env=clean_env(),
                     check=False)
    return done.out.strip() or None


def _fetch_main(repo: Path, remote: str) -> None:
    """Fetch the merge; the checkout itself is left where it is. Its environment is
    shared (jobs, worktrees and other runs use it), and its next ``pixi run --frozen``
    would install the bump's lock into it under them. Launch runs ``remote/main`` in a
    worktree of its own, so it needs no pull."""
    git(repo, "fetch", "--quiet", remote)
    say(f"fetched {remote}/main; {repo} is not pulled (its environment is shared with what "
        f"runs from it): `git -C {repo} pull --ff-only {remote} main` once nothing does")


def _go_launch(args: argparse.Namespace, version: str, repo: Path, *,
               resume: bool = False, half: bool = False) -> int:
    argv = ["launch", version, "--repo", str(repo), "--remote", args.remote,
            "--home", str(runs_home(args)), "--no-fetch", *(["--resume"] if resume else []),
            *nodes_argv(parse_nodes(args.nodes), "--total"), *(["--half"] if half else [])]
    if args.configs:
        argv += ["--configs", args.configs]
    mail = _mail_user(args, repo)
    if args.no_mail:
        argv.append("--no-mail")
    elif mail:
        argv += ["--mail-user", mail]
    if args.timing_pool:
        argv += ["--timing-pool", args.timing_pool]
    if args.model_budget is not None:
        argv += ["--model-budget", f"{args.model_budget:g}"]
    for h in args.history or []:
        argv += ["--history", h]
    if args.no_install:
        argv.append("--no-install")
    for opt in ("bench", "python"):
        if getattr(args, opt):
            argv += [f"--{opt}", getattr(args, opt)]
    say(f"go: release_run.py {shlex.join(argv)}")
    return main(argv)  # on a login node, launch runs itself on a compute node


def _go_check_nodes(args: argparse.Namespace, repo: Path) -> None:
    """``--nodes`` names QOSes the configs use, or go stops before it bumps anything."""
    given = parse_nodes(args.nodes)
    if not given:
        return
    qoses = config_qoses(list(configs_in(Path(args.configs or repo).resolve()).values()))
    unknown = sorted(set(given) - set(qoses))
    if unknown:
        raise DriverError(f"--nodes names {', '.join(unknown)}, which no config uses "
                          f"(they use {', '.join(qoses) or 'no QOS'})")


def _sweeps_follow(args: argparse.Namespace, version: str) -> bool:
    """Whether go launches the sweeps after the suites: not with --no-sweeps, and not
    when they run already in a worktree of their own."""
    own = read_json(runs_home(args) / f"sweeps-bngsim-{version}" / SWEEPS_MANIFEST)
    return not args.no_sweeps and not manifest_ids(own)


def _go_sweeps(args: argparse.Namespace, version: str, repo: Path, run: Path) -> int:
    """Launch the sweeps of ``version`` in the run worktree (tools/sweeps_run.py launch,
    which joins the run: its commit, environment and timing pool), unless they are
    launched already, there or in a worktree of their own in the runs home. Their
    failure leaves the suites' run as it is."""
    if args.no_sweeps:
        say(f"go: --no-sweeps: the sweeps are not launched (`go {version}` without it "
            "launches them)")
        return 0
    sr = _sweeps_run()
    home = runs_home(args)
    resume = False
    for where in (run, home / f"sweeps-bngsim-{version}"):
        m = read_json(where / SWEEPS_MANIFEST)
        if m is None:
            continue
        if manifest_ids(m):
            say(f"go: the sweeps of bngsim {version} are launched ({where}); "
                f"`tools/sweeps_run.py launch {version} --run {where} --resume` submits what "
                "is left of them")
            return 0
        if where == run:
            if m.get("dry_run"):
                raise DriverError(f"{where / SWEEPS_MANIFEST} holds a dry run of the sweeps: "
                                  f"remove it and {where / sr.STATE}/, then go again")
            resume = True  # a launch that submitted nothing: try again
    if frozen_node_plan(run, "sweeps_run.py") < sr.NODE_PLAN:
        commit = str((read_json(run / MANIFEST) or {}).get("commit") or "")[:12]
        say(f"go: not launching the sweeps: the run worktree ({commit}) predates go's sweeps, "
            "and their chain job would run its own tools/sweeps_run.py, which "
            + ("it does not have" if not (run / "tools" / "sweeps_run.py").is_file() else
               "does not keep their share of the nodes")
            + f". A run of a newer commit runs them; `go {version} --no-sweeps` leaves them out")
        return 1
    if args.dry_run:
        say(f"go --dry-run: next would be the sweeps' launch in {run}")
        return 0
    if resume and args.sweeps:
        say("go: --sweeps is not used: the sweeps' manifest names them already")
    argv = ["launch", version, "--home", str(home), "--run", str(run), "--repo", str(repo),
            "--remote", args.remote, "--no-fetch", *(["--resume"] if resume else []),
            *(["--sweeps", args.sweeps] if args.sweeps and not resume else []),
            *nodes_argv(parse_nodes(args.nodes), "--total")]
    mail = _mail_user(args, repo)
    if args.no_mail:
        argv.append("--no-mail")
    elif mail:
        argv += ["--mail-user", mail]
    say(f"== launch the sweeps: sweeps_run.py {shlex.join(argv)}")
    rc = sr.main(argv)  # on a login node, it runs itself on a compute node
    if rc != 0:
        say(f"go: the sweeps' launch exited {rc}; the suites' run is not affected. "
            f"`go {version}` again launches the sweeps (or `--no-sweeps` leaves them out)")
    return rc


def _go_show(args: argparse.Namespace, version: str, run: Path) -> None:
    ns = argparse.Namespace(version=version, run=str(run), home=args.home, plan="none")
    cmd_status(ns)
    say("")
    say(f"{run / MANIFEST}:")
    say((run / MANIFEST).read_text(encoding="utf-8"))


def cmd_go(args: argparse.Namespace, releases=None, fetch=None) -> int:
    """check -> bump -> push -> PR -> (CI -> merge, with --merge-on-green) -> launch ->
    the sweeps' launch -> status. Each step looks at what is there first, so running go
    again picks up where it stopped: a run already launched is shown, not launched again
    (its sweeps are launched if they are not yet)."""
    version = _version(args.version)
    repo = Path(args.repo).resolve()
    home = runs_home(args)
    branch, wt = f"bump-bngsim-{version}", home / f"bump-bngsim-{version}"
    run = home / f"run-bngsim-{version}"
    _go_check_nodes(args, repo)
    if (run / MANIFEST).exists():
        m = json.loads((run / MANIFEST).read_text(encoding="utf-8"))
        if m.get("dry_run"):
            raise DriverError(f"{run} holds a dry run: `git worktree remove --force {run}`, then "
                              "go again (a dry run belongs in `launch --dry-run --run DIR`)")
        if any(e.get("job_id") for e in m.get("submissions") or []):
            say(f"go: the bngsim {version} run is launched ({run}); "
                f"`launch {version} --resume` submits what is left of it")
            rc = _go_sweeps(args, version, repo, run)
            _go_show(args, version, run)
            return rc
        if args.dry_run:
            say(f"go --dry-run: the launch at {run} submitted nothing; next would be "
                f"`launch {version} --resume`" + ("" if args.no_sweeps else
                                                  ", then the sweeps' launch"))
            return 0
        say(f"go: the launch at {run} submitted nothing (its RUN.json events say why); "
            "trying again")
        rc = _go_launch(args, version, repo, resume=True, half=_sweeps_follow(args, version))
        if rc != 0:
            say(f"go: launch exited {rc}")
            return rc
        rc = _go_sweeps(args, version, repo, run)
        _go_show(args, version, run)
        return rc
    if not args.no_fetch:
        git(repo, "fetch", "--quiet", args.remote)
    main_ref = f"{args.remote}/main"
    if pinned_bngsim(git_show(repo, main_ref, "pixi.toml") or "") != version:
        local = git(wt, "rev-parse", "HEAD", check=False) if wt.exists() else None
        pr = find_pr(branch, local or None)
        if pr is not None and pr["state"] == "CLOSED":
            raise DriverError(f"{pr['url']} was closed without being merged: reopen it (or, to "
                              f"bump again, `git worktree remove {wt}` and delete the branch "
                              f"{branch} here and on {args.remote})")
        if args.dry_run and pr is not None and pr["state"] == "MERGED":
            say(f"go --dry-run: {pr['url']} is merged; next would be fetching main, then "
                f"`launch {version}`")
            return 0
        if pr is None or pr["state"] == "OPEN":
            if args.dry_run:
                say("go --dry-run: next would be " + (
                    f"the bump of bngsim {version} ({wt})" if pr is None and not wt.exists()
                    else f"the pull request of {branch}" if pr is None
                    else f"waiting for {pr['url']}"))
                return 0
            if pr is None:
                say("== check")
                cmd_check(argparse.Namespace(repo=str(repo), remote=args.remote, branch="main",
                                             no_fetch=True, quiet=False,
                                             no_engines=args.no_engines),
                          releases=releases, fetch=fetch)
                ccfg = load_yaml(configs_in(Path(args.configs or repo).resolve())[
                    CORRECTNESS_CONFIG])
                if wt.exists():
                    ahead = git(wt, "rev-list", "--count", f"{main_ref}..HEAD", check=False)
                    if ahead in ("", "0"):
                        raise DriverError(
                            f"{wt} holds no bump commit (an interrupted bump?): "
                            f"`git worktree remove --force {wt}` and `git branch -D {branch}`, "
                            "then go again")
                    say(f"== bump: {wt} exists; using its commits")
                else:
                    say(f"== bump {version}")
                    cmd_bump(argparse.Namespace(
                        version=version, repo=str(repo), configs=args.configs, remote=args.remote,
                        no_fetch=True, home=args.home, base=None, no_vendor=args.no_vendor,
                        no_timing_doctor=not args.timing_doctor), releases=releases)
                bad = _bump_clean(wt, ccfg)
                if bad and not args.allow_unclean_bump:
                    say(f"go: stopped: the bump is not clean: {'; '.join(bad)}. Fix the cause, "
                        f"then bump again (`git worktree remove --force {wt}`, `git branch -D "
                        f"{branch}`, go), or go again with --allow-unclean-bump to open the PR "
                        "as it is")
                    return 1
                push_bump(wt, args.remote, branch, None)
                say("== pull request")
                body = wt / STATE / "PR.md"
                SHELL.run(["gh", "pr", "create", "--repo", PR_REPO, "--base", "main", "--head",
                           branch, "--title", f"Move to bngsim {version}", "--body-file",
                           str(body)], env=clean_env())
                pr = find_pr(branch, git(wt, "rev-parse", "HEAD"))
                if pr is None:
                    raise DriverError(f"gh pr create made no pull request for {branch}")
            elif wt.exists() and push_bump(wt, args.remote, branch, pr["headRefOid"]):
                pushed = git(wt, "rev-parse", "HEAD")
                pr = wait_for_head(branch, pushed) or pr
                if pr.get("headRefOid") != pushed:
                    raise DriverError(f"pushed {pushed[:12]} to {branch}, but {pr['url']} still "
                                      f"shows {str(pr.get('headRefOid'))[:12]} as its head: go "
                                      "again once GitHub shows the push")
            say(f"pull request: {pr['url']}")
            if not args.merge_on_green:
                say(f"go: stopped at the pull request. Next: review and merge {pr['url']}, then "
                    f"`tools/release_run.py go {version}` launches the run (or "
                    f"`go {version} --merge-on-green` waits for its CI and merges it)")
                return 0
            say(f"== CI of {pr['url']} (polling every {args.ci_poll:g} s, for at most "
                f"{args.ci_timeout / 3600:g} h)")
            verdict, checks, head = wait_for_checks(pr["number"], timeout=args.ci_timeout,
                                                    poll=args.ci_poll)
            if verdict == "fail":
                say("go: stopped: CI failed: " + "; ".join(
                    f"{c.get('name')} ({c.get('state')}, {c.get('link')})" for c in checks))
                return CI_FAILED
            if verdict == "skipped":
                say(f"go: stopped: every check of {pr['url']} was skipped, so none ran: "
                    "review and merge it by hand, then go again")
                return CI_FAILED
            if verdict == "timeout":
                pend = [c.get("name") for c in checks if c.get("bucket") not in ("pass",
                                                                                  "skipping")]
                say(f"go: stopped: CI did not finish in {args.ci_timeout / 3600:g} h"
                    + (f" (still running: {', '.join(pend)})" if pend else
                       " (every check had ended, but not yet on two looks at one head)"
                       if checks else " (no check reported)")
                    + ". Run go again to keep waiting.")
                return CI_FAILED
            say(f"CI passed at {head[:12]}: {', '.join(c.get('name', '?') for c in checks)}")
            say(f"== merge {pr['url']} at {head[:12]}")
            SHELL.run(["gh", "pr", "merge", str(pr["number"]), "--repo", PR_REPO, "--merge",
                       "--match-head-commit", head], env=clean_env())
        _fetch_main(repo, args.remote)
        if pinned_bngsim(git_show(repo, main_ref, "pixi.toml") or "") != version:
            raise DriverError(f"{main_ref} does not pin bngsim {version} after the merge of "
                              f"{branch}")
    if args.dry_run:
        say(f"go --dry-run: {main_ref} pins bngsim {version}; next would be "
            f"`launch {version}`" + ("" if args.no_sweeps else ", then the sweeps' launch")
            + f" (try `launch {version} --dry-run --test-only --run DIR`)")
        return 0
    say(f"== launch {version}")
    rc = _go_launch(args, version, repo, half=_sweeps_follow(args, version))
    if rc != 0 or not (run / MANIFEST).exists():
        say(f"go: launch exited {rc}")
        return rc or ERROR
    rc = _go_sweeps(args, version, repo, run)
    _go_show(args, version, run)
    return rc


# --------------------------------------------------------------------------- #
# estimate (imports the harness: run in the environment)
# --------------------------------------------------------------------------- #
def cmd_estimate(args: argparse.Namespace) -> int:
    """What a run would submit: each phase's tasks, node-hours and longest unit, from the
    jobs' estimates, against ``--results`` (none: everything runs). Timing is packed as
    the chain packs it once every correctness job passed. Units too long for a phase's
    config go to its long config whole, as ``submit_phase`` sends them. A timing estimate
    is from history alone here: one this run's correctness results would put out of date
    (``out_of_date``), and the chain would plan at more or send long, is not known yet.
    ``--assume-pass DIR`` also writes that assumption as records, for a dry run of the
    chain."""
    root = Path(args.root).resolve()
    attribution, jobs_mod, publish, results, slurm, specs, _ = _harness(root)
    configs = configs_in(Path(args.configs or root).resolve())
    problems = specs.load_all(root / "problems")
    all_jobs = jobs_mod.jobs_for(problems)
    members = specs.suite_members(problems)
    chosen: dict[str, Any] = {}
    for suite in suite_names(root):
        cap = specs.SUITES[suite][0]
        ids = {p.id for p in members.get(suite, [])}
        chosen.update({j.id: j for j in all_jobs if j.problem in ids and j.capability == cap})
    # A new release run also submits parameter sharding; its jobs are not a suite.
    chosen.update({j.id: j for j in all_jobs if j.id.startswith(SHARDING_PATTERN)})
    fps = results.fingerprints_now()
    if args.results:
        corr = slurm.to_run(list(chosen.values()), Path(args.results).resolve(), fps,
                            attribution.beside(root / "problems"), kind=jobs_mod.CORRECTNESS)
    else:
        corr = [j for j in chosen.values() if j.kind == jobs_mod.CORRECTNESS]
    timing = [j for j in chosen.values() if j.kind == jobs_mod.TIMING]
    if args.history:
        est = {j: e["seconds"] for j, e in planning_estimates(measured_seconds(
            [Path(h).resolve() for h in args.history])).items()}
        spec = {j.id: j.est_seconds for j in corr + timing}
        corr, timing = slurm.with_estimates(corr, est), slurm.with_estimates(timing, est)
        chosen.update({j.id: j for j in corr + timing})
        raised = [j for j in corr + timing if j.est_seconds > spec[j.id]]
        say(f"{sum(1 for j in corr + timing if j.id in est)} jobs measured before; {len(raised)} "
            f"planned at {HISTORY_FACTOR:g} x their newest wall time, more than their estimate")
        for j in sorted(raised, key=lambda j: -j.est_seconds)[:10]:
            say(f"  {j.id}: {spec[j.id] / 3600:.2f} h -> {j.est_seconds / 3600:.2f} h")

    def bound(unit, cfg) -> float:
        return slurm.Task().bound_with(unit, cfg)

    def longest_unit(js, cfg):
        units = []
        for u in slurm.units(js):
            split = (slurm.split_unit(u) if bound(u, cfg) > slurm.SPLIT_FRACTION
                     * cfg.capacity_seconds else None)
            units.extend(split or [u])
        return max(units, key=lambda u: bound(u, cfg)) if units else []

    say(f"{'phase':<17}{'partition':<14}{'qos':<8}{'limit':<12}{'jobs':>5}{'serial h':>10}"
        f"{'tasks':>7}{'est node-h':>12}{'alloc node-h':>14}{'longest unit h':>16}")

    def show(label: str, cfg, js) -> Any:
        p = slurm.pack(js, cfg)
        lu = longest_unit(js, cfg)
        est = sum(t.bound(cfg) for t in p.tasks) / 3600
        say(f"{label:<17}{str(cfg.partition):<14}{str(cfg.qos):<8}{cfg.time_limit:<12}"
            f"{len(js):>5}{sum(j.est_seconds for j in js) / 3600:>10.1f}{len(p.tasks):>7}"
            f"{est:>12.1f}{len(p.tasks) * cfg.time_limit_seconds / 3600:>14.1f}"
            f"{(bound(lu, cfg) / 3600 if lu else 0):>16.2f}")
        if lu:
            say(f"{'':<17}longest unit: {' + '.join(j.task_id for j in lu)}")
        for u in p.long:
            say(f"{'':<17}too long for {cfg.time_limit}: {u[0].task_id} "
                f"({bound(u, cfg) / 3600:.2f} h)")
        return p

    for label, js, name, long_name in (
            ("correctness", corr, CORRECTNESS_CONFIG, CORRECTNESS_LONG_CONFIG),
            ("timing", timing, TIMING_CONFIG, TIMING_LONG_CONFIG)):
        cfg = slurm.load_config(configs[name])
        p = slurm.pack(js, cfg)
        long_ids = {t.task_id.split(jobs_mod.PART_SEP, 1)[0] for u in p.long for t in u}
        show(label, cfg, [j for j in js if j.id not in long_ids])
        if not long_ids:
            continue
        whole = [chosen[i] for i in sorted(long_ids)]
        if long_name not in configs:
            say(f"{label + '-long':<17}no {long_name}: CANNOT FIT {len(whole)} jobs: "
                + ", ".join(sorted(long_ids)))
            continue
        lp = show(f"{label}-long", slurm.load_config(configs[long_name]), whole)
        for u in lp.long:
            say(f"{'':<17}CANNOT FIT any allocation: {u[0].task_id}")
    if args.assume_pass:
        dest = Path(args.assume_pass).resolve()
        fp = fps[jobs_mod.CORRECTNESS]
        for j in chosen.values():
            if j.kind == jobs_mod.CORRECTNESS:
                results.write_result(dest, j, {
                    "schema": 1, "job_id": j.id, "kind": j.kind, "outcome": "PASS",
                    "key": results.freshness_key(j, fp), "key_parts": results.key_parts(j, fp),
                    "synthetic": "release_run.py estimate --assume-pass: not a measurement"})
        say(f"wrote synthetic PASS records for every correctness job to {dest}")
    return 0


# --------------------------------------------------------------------------- #
# The command line
# --------------------------------------------------------------------------- #
GO_HELP = """\
Every step up to a submitted run, from where it stopped: check, bump, push, the bump's
pull request, (its CI and merge, with --merge-on-green), launch, and the sweeps' launch
(tools/sweeps_run.py, in the same run worktree; --no-sweeps leaves them out, --sweeps
a,b picks some). The sweeps are launched once the suites' arrays are submitted: if
their launch fails, the suites' run is not affected, and go again launches them.

What it occupies. Every array task is a one-node job. For each QOS the configs name,
the run's arrays hold at most, at once, the QOS's per-user node limit (sacctmgr:
MaxTRESPerUser node=N, or MaxJobsPerUser) less the nodes your other jobs hold or wait
for (squeue), less one node kept free for your own steps (status, publish): half of
it, rounded up, for the suites' arrays, the rest for the sweeps', at least one each.
Each share is max_concurrent (sbatch --array=...%N) in the track's own copies of the
configs. It is planned again, from what is free then, when a track's chain job submits
its timing arrays (after its correctness arrays have ended) and when a launch resumes;
the other track's share is set aside while that track has jobs that have not ended,
so a track that ends leaves its nodes to the other at the other's next phase boundary
(an array already running keeps its share). A long config that names the same
QOS as its normal one gets a quarter of the share. A chain or collect job (1 h and 4 h
at most, on the correctness config's QOS) takes one node of its track's share, when
that track's arrays have ended. With limits of 16 nodes on the 10-hour QOS and 8 on the
2-day one and nothing else of yours running, the suites hold 8 and the sweeps 7 of the
first, and 4 and 3 of the second. --nodes QOS=N caps the run's total on a QOS;
--no-sweeps gives the suites all of it. A config naming no QOS is not limited.
"""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="release_run.py", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p, *, home=True, configs=False):
        p.add_argument("--repo", default=str(REPO),
                       help="the checkout to release from (default: this script's)")
        p.add_argument("--remote", default="origin")
        p.add_argument("--no-fetch", action="store_true", help="do not git fetch first")
        if home:
            p.add_argument("--home", help="where the bump, run and publish worktrees go "
                                          "(default: $BENCH_RELEASE_HOME, else ../bngsim-release)")
        if configs:
            p.add_argument("--configs", help="the directory holding the local slurm configs "
                                             "(default: the repo)")

    p = sub.add_parser("check", help="is a bngsim release waiting?")
    common(p, home=False)
    p.add_argument("--branch", default="main")
    p.add_argument("--quiet", action="store_true", help="print only when there is something to do")
    p.add_argument("--no-engines", action="store_true",
                   help="do not compare the reference engines with their newest releases")
    p.set_defaults(fn=cmd_check)

    p = sub.add_parser("go", help="every step up to a submitted run, from where it stopped",
                       description=GO_HELP, formatter_class=argparse.RawDescriptionHelpFormatter)
    common(p, configs=True)
    p.add_argument("version")
    p.add_argument("--no-sweeps", action="store_true",
                   help="launch the suites only (go again without it launches the sweeps)")
    p.add_argument("--sweeps", help="comma-separated sweeps to launch (default: every one)")
    p.add_argument("--nodes", action="append", metavar="QOS=N",
                   help="at most N nodes at once on QOS for the whole run, suites and sweeps "
                        "together (repeatable, or QOS=N,QOS=M). Default: the QOS's per-user "
                        "limit less what your other jobs hold and one node kept free")
    p.add_argument("--merge-on-green", action="store_true",
                   help="wait for the bump PR's CI and merge it when every check passed (without "
                        "it, go stops at the open PR; run it again once the PR is merged)")
    p.add_argument("--ci-timeout", type=float, default=CI_TIMEOUT_SECONDS,
                   help=f"seconds to wait for CI (default {CI_TIMEOUT_SECONDS})")
    p.add_argument("--ci-poll", type=float, default=CI_POLL_SECONDS,
                   help=f"seconds between looks at CI (default {CI_POLL_SECONDS})")
    p.add_argument("--allow-unclean-bump", action="store_true",
                   help="open the PR of a bump whose doctor or tests failed")
    p.add_argument("--no-vendor", action="store_true", help="as bump --no-vendor")
    p.add_argument("--no-install", action="store_true", help="as launch --no-install")
    p.add_argument("--bench", help="as launch --bench")
    p.add_argument("--python", help="as launch --python")
    p.add_argument("--timing-doctor", action="store_true",
                   help="run the bump's bench doctor on a timing node too (srun on slurm.yaml's "
                        "partition; off by default, since launch chooses the timing pool)")
    p.add_argument("--timing-pool", help="as launch --timing-pool")
    p.add_argument("--model-budget", type=float, metavar="HOURS", help="as launch --model-budget")
    p.add_argument("--history", action="append", help="as launch --history")
    p.add_argument("--mail-user", help="where the run's mail goes (default: git config "
                                       "user.email)")
    p.add_argument("--no-mail", action="store_true")
    p.add_argument("--no-engines", action="store_true",
                   help="skip the reference engines' release check")
    p.add_argument("--dry-run", action="store_true",
                   help="say what the next step would be, and do nothing")
    p.set_defaults(fn=cmd_go)

    p = sub.add_parser("bump", help="pin a new bngsim on a new branch")
    common(p, configs=True)
    p.add_argument("version")
    p.add_argument("--base", help="the commit to branch from (default: origin/main)")
    p.add_argument("--no-vendor", action="store_true",
                   help="do not re-vendor parity_core and the discontinuity suite at the "
                        "release tag")
    p.add_argument("--no-timing-doctor", action="store_true",
                   help="skip bench doctor on a timing node (when that partition has no "
                        "node free soon); the commit and PR body say it was not run")
    p.set_defaults(fn=cmd_bump)

    p = sub.add_parser("launch", help="freeze the code and submit the run")
    common(p, configs=True)
    p.add_argument("version")
    p.add_argument("--run", help="the run worktree (default: <home>/run-bngsim-VERSION)")
    p.add_argument("--commit", help="the commit to run (default: origin/main)")
    p.add_argument("--resume", action="store_true",
                   help="submit what is left of an existing run (a new round)")
    p.add_argument("--dry-run", action="store_true",
                   help="write every submission, submit nothing")
    p.add_argument("--test-only", action="store_true",
                   help="with --dry-run: ask sbatch --test-only about every script")
    p.add_argument("--results", help="a results directory other than the run worktree's")
    p.add_argument("--no-install", action="store_true",
                   help="do not pixi install (with --bench naming an environment)")
    p.add_argument("--bench", help=f"how to call bench in the run worktree ({DEFAULT_BENCH!r})")
    p.add_argument("--python", help=f"how the run's jobs call this script ({DEFAULT_PYTHON!r})")
    p.add_argument("--any-pin", action="store_true",
                   help="run a commit whose pin is not VERSION (dry runs)")
    p.add_argument("--allow-not-ready", action="store_true")
    p.add_argument("--no-mail", action="store_true", help="no Slurm mail, no mailed report")
    p.add_argument("--mail-user", help="where Slurm mail and the report go (default: the "
                                       "submitting user, as Slurm resolves it)")
    p.add_argument("--timing-pool",
                   help="cpu_model:X: time on that CPU model (in the pool partition with the "
                        f"most idle nodes of it); {POOL_CONFIGURED}: on slurm.yaml's nodes as "
                        "it says. Default: the CPU model with the most idle nodes. A resumed "
                        "run keeps its pool")
    p.add_argument("--history", action="append",
                   help="a results directory whose wall times plan the jobs (repeatable; "
                        "default: every run's in the runs home, and the checkout's)")
    p.add_argument("--allow-running", action="store_true",
                   help="with --resume: submit even while some of the run's jobs are still "
                        "pending or running")
    p.add_argument("--nodes", action="append", metavar="QOS=N",
                   help="the most array tasks (one node each) the suites hold at once on QOS, "
                        "for the whole run (repeatable, or QOS=N,QOS=M). Without it, each "
                        "phase plans the share from what is free: the QOS's per-user limit "
                        "(sacctmgr) less what your other jobs hold, one node kept free, and "
                        "the sweeps' share while they run")
    # go's: the run's total on a QOS, and planning half, with the sweeps to follow.
    p.add_argument("--model-budget", type=float, metavar="HOURS",
                   help="a model whose correctness is planned longer than this gets a node of "
                        "its own, whose task times it right after, in an array the chain job "
                        f"does not wait for (default {MODEL_BUDGET_HOURS:g}; 0 turns it off)")
    p.add_argument("--total", action="append", help=argparse.SUPPRESS)
    p.add_argument("--half", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--here", action="store_true", help=argparse.SUPPRESS)
    p.set_defaults(fn=cmd_launch)

    for name, fn, helptext in (("chain", cmd_chain, "the chain job: submit timing, then collect"),
                               ("collect", cmd_collect, "the collect job: rescore, gather, report"),
                               ("report", cmd_report, "write the run report again"),
                               ("suites", cmd_suites, "each suite's jobs by state, as JSON")):
        p = sub.add_parser(name, help=helptext)
        p.add_argument("--run", required=True)
        p.add_argument("--results")
        if name == "chain":
            p.add_argument("--dry-run", action="store_true")
            p.add_argument("--test-only", action="store_true")
        p.set_defaults(fn=fn)

    p = sub.add_parser("status", help="the run's Slurm jobs, suites and sweeps")
    common(p)
    p.add_argument("version")
    p.add_argument("--run")
    p.add_argument("--plan", choices=("node", "here", "none"), default="node",
                   help="where to judge the suites' and sweeps' jobs: a compute node (one "
                        "srun, the default on a login node), here, or not at all")
    p.set_defaults(fn=cmd_status)

    p = sub.add_parser(
        "publish", help="publish every complete suite, sweep, standards set and sharding "
                        "snapshot on a new branch")
    common(p)
    p.add_argument("version")
    p.add_argument("--run")
    p.add_argument("--no-sweeps", action="store_true", help="publish the suites only")
    p.add_argument("--sweeps-only", action="store_true",
                   help="publish the sweeps only (branch publish-sweeps-bngsim-VERSION), e.g. "
                        "once they are complete after the suites were published")
    p.add_argument("--sweeps", help="comma-separated sweeps to publish (default: every one "
                                    "the run launched)")
    p.add_argument("--commit", help="render the publication with this commit's code instead of "
                                    "the run's (the results are the run's either way): for a "
                                    "presentation fix that landed after the run began. A suite "
                                    "that code judges differently is refused as not current")
    p.add_argument("--here", action="store_true", help=argparse.SUPPRESS)
    p.set_defaults(fn=cmd_publish)

    p = sub.add_parser(
        "publish-commit", help="record the commit whose code is to render this run's publication "
                               "(what publish --commit takes, kept in RUN.json so the autopilot's "
                               "publish uses it too)")
    common(p)
    p.add_argument("version")
    p.add_argument("commit", nargs="?", help="a commit or ref; omit to go back to the run's own")
    p.add_argument("--run")
    p.set_defaults(fn=cmd_publish_commit)

    p = sub.add_parser("estimate", help="what a run costs, from the jobs' estimates")
    p.add_argument("--root", default=str(REPO), help="the checkout whose jobs to estimate")
    p.add_argument("--configs", help="the local slurm configs (default: the root)")
    p.add_argument("--results", help="judge against these results (default: none)")
    p.add_argument("--assume-pass", help="write synthetic PASS correctness records here")
    p.add_argument("--history", action="append",
                   help="plan with the wall times measured in this results directory "
                        "(repeatable), as launch does")
    p.set_defaults(fn=cmd_estimate)

    # The autopilot (tools/autopilot.py): next, tick and autopilot; and the watch
    # (tools/watch.py) that starts it. Each imports this
    # module by name, so it must be this one (one SHELL, one DriverError).
    sys.modules.setdefault("release_run", sys.modules[__name__])
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import autopilot
    import refresh
    import watch

    autopilot.add_parsers(sub, common)
    watch.add_parsers(sub, common)
    refresh.add_parsers(sub, common)

    args = ap.parse_args(argv)
    _ARGV[:] = sys.argv[1:] if argv is None else list(argv)
    if args.cmd != "check":
        _in_an_environment_with_yaml()
    try:
        return args.fn(args)
    except DriverError as exc:
        print(f"release_run {args.cmd}: {exc}", file=sys.stderr)
        return ERROR


if __name__ == "__main__":
    sys.exit(main())
