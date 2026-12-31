"""What the capabilities share: building a network from BNGL, exporting it to SBML,
reading BioNetGen output, running one engine in a fork under a wall budget, and
turning per-engine results into an outcome.

A capability (``ode``, ``ssa``, ...) compares BNGsim against reference engines on
the same generated network. These helpers are the parts of that pipeline that do
not depend on the method: they were written for, and first lived in, ``ode``,
which still exposes them under their old names. Nothing here enters a job
definition or a freshness key, so moving code between this module and a
capability never restales a result.
"""

from __future__ import annotations

import json
import math
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

from .. import env, fetch
from ..jobs import Job
from ..specs import Problem

# Actions BNG2.pl would execute; none may run before the appended netgen.
_ACTION_LINE_RE = re.compile(
    r"^(generate_network|simulate\w*|parameter_scan|bifurcate|readFile|setOption|"
    r"writeSBML|writeMfile|writeModel|writeXML|writeFile|writeNET|writeNetwork|"
    r"writeMexfile|visualize|setConcentration|addConcentration|saveConcentrations|"
    r"saveParameters|resetConcentrations|resetParameters|setParameter|quit)\b"
)
# A setOption that changes the generated network (the count-per-concentration
# unit) must survive, or BNG2.pl builds a different network.
_KEEP_SETOPTION_RE = re.compile(r'^\s*setOption\(\s*"NumberPerQuantityUnit"')
_ACTIONS_BLOCK_RE = re.compile(r"^\s*begin\s+actions\b.*?^\s*end\s+actions\b", re.DOTALL | re.MULTILINE | re.IGNORECASE)
_END_MODEL_RE = re.compile(r"^\s*end\s+model\b.*$", re.MULTILINE | re.IGNORECASE)


def progress(tag: str, msg: str) -> None:
    """One flushed line on stderr: the runner keeps the tail of a job's output in
    a TIMEOUT record, so this says where a stopped job was."""
    print(f"[{tag} {time.strftime('%H:%M:%S')}] {msg}", file=sys.stderr, flush=True)


# --------------------------------------------------------------------------- #
# Network generation and SBML export
# --------------------------------------------------------------------------- #
def netgen_bngl(text: str, netgen_call: str) -> str:
    """The model with every action removed and ``netgen_call`` appended."""
    text = _ACTIONS_BLOCK_RE.sub("", text)
    ends = list(_END_MODEL_RE.finditer(text))
    if ends:
        text = text[: ends[-1].end()]
    # Join backslash continuations so a multi-line action is removed whole. As
    # BNG2.pl joins them: the next line appended as it is, with no space put in
    # (a species graph continued after its "." must not be split by one), and
    # *one* line, never the blank line after it and whatever follows that. A
    # trailing backslash on a block's last statement is common ("...\", blank
    # line, "end functions"), and swallowing both newlines glued `end functions`
    # onto the statement -- BNG2.pl then said "begin block before end of previous
    # block functions", which we recorded as its network generation failing
    # (bench #283).
    text = re.sub(r"\\[^\S\n]*\n", "", text)
    kept = [
        ln for ln in text.splitlines()
        if not _ACTION_LINE_RE.match(ln.strip()) or _KEEP_SETOPTION_RE.match(ln)
    ]
    return "\n".join(kept).rstrip() + "\n" + netgen_call.strip() + "\n"


def bng2_failure(stderr: str, stdout: str) -> str:
    """What BNG2.pl said when it gave up, in its own words.

    BNG2.pl says why on an ``ABORT:`` or ``ERROR:`` line and *then* where, on a
    line of its own ("  at line 49"), so the last line alone -- which is what we
    kept -- is the location and never the reason (bench #270). The reason and
    everything after it is kept instead; with neither marker, the last two lines,
    which hold a location and whatever came before it."""
    lines = [ln.strip() for ln in (stderr.strip() or stdout.strip()).splitlines() if ln.strip()]
    said = [i for i, ln in enumerate(lines) if ln.startswith(("ABORT:", "ERROR:"))]
    kept = lines[said[-1]:] if said else lines[-2:]
    return " ".join(kept)


def run_tree(argv: list[str], *, timeout: float, **kw: Any) -> subprocess.CompletedProcess:
    """``subprocess.run(argv, capture_output=True, text=True, timeout=timeout, **kw)``,
    except that a timeout kills ``argv[0]``'s children too: BNG2.pl runs NFsim (and
    run_network) as children of its own, and ``subprocess.run`` would leave them running
    after it killed BNG2.pl (bench #329). The child stays in the caller's process group,
    so a worker killed as a group (bench.runner) still takes it with it. Raises
    ``subprocess.TimeoutExpired`` as ``subprocess.run`` does."""
    proc = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                            **kw)
    try:
        out, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        _kill_tree(proc.pid)  # stopped first, so nothing forks between collecting and killing
        out, err = proc.communicate()
        raise subprocess.TimeoutExpired(argv, timeout, output=out, stderr=err) from None
    return subprocess.CompletedProcess(argv, proc.returncode, out, err)


def generate_network(
    bngl_text: str, netgen_call: str, workdir: Path, *, timeout: float
) -> tuple[Path, float]:
    workdir.mkdir(parents=True, exist_ok=True)
    bngl = workdir / "model.bngl"
    net = workdir / "model.net"
    net.unlink(missing_ok=True)
    bngl.write_text(netgen_bngl(bngl_text, netgen_call), encoding="utf-8")
    t0 = time.perf_counter()
    proc = run_tree(["perl", str(env.bng2_pl()), str(bngl)], timeout=timeout, cwd=workdir)
    seconds = time.perf_counter() - t0
    if proc.returncode != 0 or not net.exists():
        raise RuntimeError("BNG2.pl network generation failed: "
                           f"{bng2_failure(proc.stderr, proc.stdout)[:400]}")
    return net, seconds


def network_size(net: Path) -> dict[str, int]:
    counts: dict[str, int] = {}
    block = None
    for line in net.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s.startswith("begin "):
            block = s.split()[1]
            counts.setdefault(block, 0)
        elif s.startswith("end "):
            block = None
        elif block and s and not s.startswith("#"):
            counts[block] += 1
    return {"species": counts.get("species", 0), "reactions": counts.get("reactions", 0)}


def export_sbml(net: Path, out: Path) -> tuple[Path, list[str], dict[str, str]]:
    """Write ``net`` to SBML and return the path, BNGsim's species order, and a
    species-name -> SBML-id map for the SBML-reading engines to align on.

    ``model.species_names`` is BNGsim's canonical column order (what ``.species``
    returns); the SBML carries each species' BNGsim name in its ``name`` attribute
    and a sanitised ``id``. The map lets an SBML engine request its columns in
    BNGsim's order by name, never by position.
    """
    import bngsim
    import libsbml
    from bngsim.convert import write_sbml

    model = bngsim.Model.from_net(str(net))
    species_names = list(model.species_names)
    sbml_text = write_sbml(model)
    out.write_text(sbml_text, encoding="utf-8")
    doc = libsbml.readSBMLFromString(sbml_text)
    sbml_model = doc.getModel()
    if sbml_model is None:
        raise RuntimeError("write_sbml produced a document libsbml cannot read")
    name_to_id = {
        sbml_model.getSpecies(i).getName(): sbml_model.getSpecies(i).getId()
        for i in range(sbml_model.getNumSpecies())
    }
    return out, species_names, name_to_id


# A stochastic engine samples whole molecules, and the engines read a count that is
# not whole in different ways: BNGsim and run_network round it half up; NFsim through
# 2.0.1 truncated it (RuleWorld/nfsim#160, lanl/bngsim#1954), while 2.0.2 and 2.0.3
# round it half up too (probed on 1806.64 -> 1807); libRoadRunner starts from it as
# written. So every non-integer initial count is rounded half up, as BNGsim and
# run_network do, before any engine reads the model (``round_counts``): float
# noise from evaluating the file's expression (Munsky 2012's m_avg_reg,
# 24.999999999999996 -> 25) and a fraction the file itself makes (Rohrs 2018's LCK,
# 19.703 -> 20) alike. Every engine then starts from the same integer state, and each
# rounding is recorded (``model_preparation``). Decided 2026-12-04; until then only
# float noise was rounded (``/1``).
# Names that preparation in a stochastic job's definition, so a change to it restales them.
COUNT_ROUNDING = "every non-integer initial count rounded half up to a whole number, " \
    "for every engine/2"


def round_half_up(x: float) -> int:
    """``x`` to the nearest whole number, a half up: run_network's and BNGsim's rule."""
    return int(math.floor(x + 0.5))


def non_integer_counts(species: list[str], initial: list[float]) -> list[dict[str, Any]]:
    """The species whose initial count is not a whole number: its (1-based) index,
    name, the count as the model gives it and the whole number every engine gets."""
    return [{"index": i + 1, "species": name, "from": x, "to": round_half_up(x)}
            for i, (name, x) in enumerate(zip(species, initial))
            if math.isfinite(x) and x != math.floor(x)]


def round_counts(net: Path, out: Path) -> tuple[Path, dict[str, Any]]:
    """``net`` with every non-integer initial count (``non_integer_counts``) written as
    its whole number, every other byte unchanged, at ``out``; ``net`` itself when there
    is none. Returns the network every engine then reads and what was done, for the
    record (``model_preparation``). A network the harness cannot evaluate is left as
    it is, with the reason."""
    from .. import netfile

    record: dict[str, Any] = {"rule": COUNT_ROUNDING, "rounded": []}
    text = net.read_text(encoding="utf-8")
    try:
        network = netfile.parse(text)
    except (netfile.NetFileError, ValueError, ArithmeticError) as exc:
        record["not_checked"] = f"{type(exc).__name__}: {exc}"[:400]
        return net, record
    rounded = non_integer_counts(network.species, network.initial)
    if not rounded:
        return net, record
    amounts: list[float | None] = [None] * len(network.species)
    for entry in rounded:
        amounts[entry["index"] - 1] = float(entry["to"])
    out.write_text(netfile.with_initial_amounts(text, amounts), encoding="utf-8")
    record["rounded"] = rounded
    return out, record


def prepare_network(problem: Problem, ctx: dict[str, Any], netgen_call: str, *,
                    whole_counts: bool = False) -> dict[str, Any]:
    """Fetch the problem's BNGL, build its network with ``netgen_call`` and export
    the network to SBML, once per job and charged to no engine. With ``whole_counts``
    (the stochastic capabilities), every non-integer initial count is first rounded
    half up to whole molecules (``round_counts``), so every engine, the SBML-reading
    ones included, starts from the same integer state; ``info["model_preparation"]``
    records it.

    Returns the ``.net`` and SBML paths, BNGsim's species order, the species-name
    -> SBML-id map the SBML engines align on, and ``info`` (netgen time, the
    generated size, and any disagreement with the size the spec records).
    """
    model = fetch.model_file(problem.source, ctx["cache_dir"])
    workdir = Path(ctx["workdir"])
    net, netgen_seconds = generate_network(
        model.read_text(encoding="utf-8"), netgen_call, workdir / "netgen",
        timeout=ctx["subprocess_timeout"],
    )
    preparation = None
    if whole_counts:
        net, preparation = round_counts(net, net.with_name("model.prepared.net"))
    size = network_size(net)
    sbml, species_names, name_to_id = export_sbml(net, workdir / "model.xml")
    info: dict[str, Any] = {"netgen_seconds": netgen_seconds, "network": size}
    if preparation is not None:
        info["model_preparation"] = preparation
    if problem.size and any(problem.size.get(k) not in (None, v) for k, v in size.items()):
        info["size_mismatch"] = {"spec": problem.size, "generated": size}
    return {"net": net, "sbml": sbml, "species_names": species_names,
            "name_to_id": name_to_id, "info": info}


# --------------------------------------------------------------------------- #
# BNGsim's names of SBML ids
# --------------------------------------------------------------------------- #
def bngsim_names(model, ids, known, kind: str = "species") -> dict[str, str]:
    """BNGsim's name for each SBML id of ``ids``: the id itself where ``known``
    (BNGsim's names) holds it. Otherwise the name BNGsim gave the id in its place:
    from bngsim 0.20.0 an id that its expression evaluator keeps for itself
    (``null``, ``time``, ``t``, ``In``, ``IF``, ...) is held as ``_ant_<id>``, in
    ``species_names``, ``param_names``, a result's columns and its
    ``sensitivity_params``, and ``describe(limit=None)`` gives each such ``kind``
    entry (``species`` or ``parameters``) its ``id`` in the file. ``describe`` is
    read only when an id is not known. An entry with no ``id`` (one not renamed, or
    an older bngsim) leaves its name as the id, as does a model without
    ``describe``, and an id found nowhere is its own name, for the caller to report
    as missing."""
    ids = list(ids)
    if all(i in known for i in ids):
        return {i: i for i in ids}
    describe = getattr(model, "describe", None)
    entries = (describe(limit=None).get(kind) or []) if describe is not None else []
    renamed = {e["id"]: e["name"] for e in entries
               if e.get("id") is not None and e.get("name") is not None}
    return {i: i if i in known else renamed.get(i, i) for i in ids}


# --------------------------------------------------------------------------- #
# BioNetGen output
# --------------------------------------------------------------------------- #
def recorded_command(cmd: list[str]) -> list[str]:
    """The run_network flags to record: from the binary on, minus any loader
    prefix prepended by ``env.run_network_launch`` and the binary path itself."""
    rn = str(env.run_network_bin())
    i = cmd.index(rn) if rn in cmd else 0
    return cmd[i + 1:]


def read_dat(path: Path) -> tuple[np.ndarray, np.ndarray, list[str]]:
    """A BNG ``.cdat``/``.gdat``: a ``#`` header of column names, time first."""
    names: list[str] = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            s = line.strip()
            if s:
                if s.startswith("#"):
                    names = s.lstrip("#").split()[1:]
                break
    data = np.loadtxt(path, comments="#", ndmin=2, encoding="utf-8")
    if not names:
        names = [f"S{i + 1}" for i in range(data.shape[1] - 1)]
    return data[:, 0].copy(), data[:, 1:], names


# The role of an engine timed in-process that reads its input again in every run
# (BNG3, by BNGL actions: ``ode.Bng3ODE``), so its load is inside every timed rep.
READS_INPUT_EACH_RUN = "in-process, reads the .net in every run"


def engine_role(name: str) -> str:
    """How an engine is timed, for the human-readable timing record (``gather``
    reads it). Derived from the engine name so it never drifts from a registry:
    run_network is a fresh subprocess per run; BNG3 runs in-process but reads the
    ``.net`` in every run; Catalyst.jl is timed warm inside its own Julia process;
    every other reference (and BNGsim) is an in-process library timed warm."""
    if name == "bngsim":
        return "warm, in-process (system under test)"
    if name == "run_network":
        return "fresh subprocess"
    if name == "bng3":
        return READS_INPUT_EACH_RUN
    if name.startswith("catalyst"):
        return "warm, in its own Julia process"
    return "warm, in-process"


# --------------------------------------------------------------------------- #
# Per-engine isolation
# --------------------------------------------------------------------------- #
def threads() -> int | str:
    """OS threads in this process (fork is only safe from a single-threaded one)."""
    try:
        return len(os.listdir("/proc/self/task"))
    except OSError:
        return "?"


def _parent_pids() -> list[tuple[int, int]]:
    """``(pid, parent pid)`` of every live process: from ``/proc``, or from ``ps`` where
    there is no ``/proc`` (macOS); empty where neither can be read."""
    try:
        entries = [d for d in os.listdir("/proc") if d.isdigit()]
    except OSError:
        entries = None
    out: list[tuple[int, int]] = []
    if entries is not None:
        for d in entries:
            try:
                with open(f"/proc/{d}/stat", encoding="utf-8", errors="replace") as fh:
                    out.append((int(d), int(fh.read().rsplit(")", 1)[1].split()[1])))
            except (OSError, IndexError, ValueError):
                continue
        return out
    try:
        ps = subprocess.run(["ps", "-A", "-o", "pid=", "-o", "ppid="], capture_output=True,
                            text=True, timeout=30, check=False)
    except (OSError, subprocess.SubprocessError):
        return []
    for line in ps.stdout.splitlines():
        parts = line.split()
        if len(parts) == 2 and all(p.isdigit() for p in parts):
            out.append((int(parts[0]), int(parts[1])))
    return out


def _descendants(pid: int) -> list[int]:
    """Every live descendant of ``pid`` (``_parent_pids``); empty where there is none."""
    children: dict[int, list[int]] = {}
    for child, ppid in _parent_pids():
        children.setdefault(ppid, []).append(child)
    out: list[int] = []
    stack = [pid]
    while stack:
        for child in children.get(stack.pop(), []):
            out.append(child)
            stack.append(child)
    return out


def _kill_tree(pid: int) -> None:
    """SIGKILL ``pid`` and everything under it (an AMICI build's compilers too).
    Stop the tree first, so nothing forks between collecting and killing it."""
    tree = [pid, *_descendants(pid)]
    for sig in (signal.SIGSTOP, signal.SIGKILL):
        if sig == signal.SIGKILL:
            tree = list(dict.fromkeys([*tree, *_descendants(pid)]))
        for p in tree:
            try:
                os.kill(p, sig)
            except OSError:
                pass


def run_isolated(fn, budget: float, workdir: Path, *, poll: float = 0.2) -> dict[str, Any]:
    """Run ``fn(stage)`` in a forked child under a wall budget.

    ``fn`` returns ``(trajectory, config)`` and calls ``stage(text)`` as it moves
    through its work. Returns ``{"trajectory", "config"}`` on success, or
    ``{"error"}`` -- ``"TIMEOUT: ..."`` naming the stage when the budget ran out
    (the child's whole process tree is killed), the child's exception when it
    raised, or the signal when it died outright. The child shares nothing back but
    files in ``workdir``, so a crash or a leak in it cannot touch the caller.
    """
    workdir.mkdir(parents=True, exist_ok=True)
    stage_file, traj_file, rec_file = (workdir / "stage", workdir / "trajectory.npy",
                                       workdir / "result.json")
    for f in (stage_file, traj_file, rec_file):
        f.unlink(missing_ok=True)
    sys.stdout.flush()
    sys.stderr.flush()
    pid = os.fork()
    if pid == 0:  # child: never return into the caller's stack
        code = 0
        try:
            def stage(text: str) -> None:
                stage_file.write_text(text, encoding="utf-8")

            # Where a library the child calls can name its own stage too: the store of
            # compiled AMICI models, while it waits for another job's build.
            from .. import amici_cache

            os.environ[amici_cache.STAGE_ENV_VAR] = str(stage_file)
            # This budget is the wall now: an engine's own compile wall inside it
            # would stop a build this one allows (env.codegen_timeout_env, #278).
            os.environ.update(env.codegen_timeout_env(budget))

            trajectory, config = fn(stage)
            np.save(traj_file, np.asarray(trajectory))
            rec_file.write_text(json.dumps({"config": config}, default=str), encoding="utf-8")
        except BaseException as exc:  # noqa: BLE001 - every failure is reported
            try:
                rec_file.write_text(json.dumps({"error": exception_text(exc)}),
                                    encoding="utf-8")
            except BaseException:  # noqa: BLE001
                code = 1
        finally:
            os._exit(code)

    deadline = time.monotonic() + budget
    t0 = time.perf_counter()
    status = None
    while status is None:
        done, st = os.waitpid(pid, os.WNOHANG)
        if done:
            status = st
            break
        if time.monotonic() >= deadline:
            where = stage_file.read_text(encoding="utf-8") if stage_file.exists() else "start"
            _kill_tree(pid)
            os.waitpid(pid, 0)
            return {"error": f"TIMEOUT: no result within the {budget:g} s per-engine budget "
                             f"(stopped in: {where})",
                    "seconds": time.perf_counter() - t0}
        time.sleep(poll)
    seconds = time.perf_counter() - t0
    if os.WIFSIGNALED(status):
        return {"error": f"crashed: killed by signal {os.WTERMSIG(status)}", "seconds": seconds}
    if not rec_file.exists():
        return {"error": f"crashed: exit status {os.WEXITSTATUS(status)}, no result",
                "seconds": seconds}
    try:
        rec = json.loads(rec_file.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        # The child died while writing its result (an out-of-memory kill can leave
        # a truncated JSON file). The caller still needs an engine error, not a
        # harness exception that would hide which engine failed.
        where = stage_file.read_text(encoding="utf-8") if stage_file.exists() else "start"
        return {"error": f"crashed: unreadable result ({type(exc).__name__}: {exc}; "
                         f"stopped in: {where})", "seconds": seconds}
    if "error" in rec:
        return {"error": rec["error"], "seconds": seconds}
    return {"trajectory": np.load(traj_file), "config": rec["config"], "seconds": seconds}


def isolated_trial(trial, budget: float, workdir: Path) -> tuple[str | None, dict[str, Any]]:
    """A timing job's trial of one reference, in a forked child (``run_isolated``).

    ``trial()`` builds the reference and runs it once, as the timing job is about
    to do in its own process, and raises if the run is unusable; it may return a
    JSON-able dict of what it found. The child is forked at that point, so it holds
    every engine the job has already built and meets what an in-process build would
    meet; a reference that raises, crashes the process outright (a segfault in a
    library) or runs past ``budget`` is reported here, and the timing job records
    it as ``<name>_error`` and times the rest, as the correctness job would.
    Returns ``(None, found)`` when the trial ran, else ``(error, {})``. The child's
    engine is discarded: the job then builds its own."""
    def fn(stage):
        stage("build + trial run")
        return np.zeros(0), (trial() or {})

    out = run_isolated(fn, budget, workdir)
    return out.get("error"), (out.get("config") or {})


# --------------------------------------------------------------------------- #
# AMICI's output
# --------------------------------------------------------------------------- #
# AMICI-dev/AMICI#3513: an output time within rounding of a previous output time or
# of an event time came back as a row of NaN while the run reported AMICI_SUCCESS
# (status 0). Closed as completed on 2026-12-15, after a maintainer re-checked it on
# AMICI 1.3.0, the release the environment pins; the guard stays, as a defence.
# A NaN with a success status is a wrong answer AMICI does not report, and the
# comparisons cannot be trusted to catch it (the vendored verdict skips NaN cells,
# a gradient or likelihood check skips a non-finite reference value), so every
# AMICI adapter checks what it reads from AMICI and raises this: the job records
# it as AMICI's failure (``amici_error``, REFERENCE_FAILED), never a pass and
# never a DIFF of BNGsim.
AMICI_NONFINITE = "non-finite output with status success (AMICI-dev/AMICI#3513)"


class AmiciNonFiniteOutput(RuntimeError):
    """AMICI reported success but returned a NaN or an infinity (see AMICI_NONFINITE)."""


def require_finite_amici(what: str, values, *, times=None, where: str = "") -> None:
    """Raise ``AmiciNonFiniteOutput`` unless every value AMICI returned in ``values``
    is finite. ``what`` names the output (``rdata.x``, ``llh``, ...) and ``where``
    the run (a point, a condition); ``times``, the output times along ``values``'
    first axis, puts the first non-finite one in the message (how #3513 shows: an
    output time within rounding of another). ``None`` -- AMICI's ReturnData gives an
    empty field as None -- holds no value to check (and would read as a NaN)."""
    if values is None:
        return
    a = np.asarray(values, dtype=float)
    finite = np.isfinite(a)
    if finite.all():
        return
    detail = f"{int(a.size - finite.sum())} of {a.size} values of {what}"
    if times is not None and a.ndim >= 1:
        t = np.asarray(times, dtype=float).ravel()
        rows = np.flatnonzero(~finite.reshape(a.shape[0], -1).all(axis=1))
        if rows.size and rows[0] < t.size:
            detail += f", first at t = {float(t[rows[0]])!r}"
    raise AmiciNonFiniteOutput(f"{AMICI_NONFINITE}: {detail}{where}")


# AMICI's step budget. AMICI's ``max_steps`` counts over the whole run, not per output
# interval: before each output time, ``Solver::run`` gives CVODES what is left of it
# (``apply_max_num_steps``: mxstep = max_steps - steps taken so far; AMICI 1.1.0 and
# 1.2.0), and it is 10,000 by default. A SED-ML's ``max_steps`` (KISAO:0000415) counts
# per output interval, as BNGsim's, libRoadRunner's and COPASI's do. So where a
# protocol sets it, AMICI gets its whole-run equivalent, the per-interval count times
# the run's output intervals; where none does, AMICI keeps its own default, as its
# users run it, and a run that uses that up fails with AMICI's limit named
# (``amici_failure``), never hidden. ``AMICI_STEP_BUDGET`` names that rule in the
# definition of a job whose protocol sets ``max_steps`` (``amici_budget_key``), so only
# those jobs' results go stale with it.
AMICI_TOO_MUCH_WORK = -1
AMICI_ERROR = -99
AMICI_STEP_BUDGET = "1: the protocol's max_steps per output interval x the output intervals"


def amici_output_intervals(model) -> int:
    """The output intervals of an AMICI run as its model is set up: the output times
    after its start (``t0``), each the end of one CVODES call."""
    t0 = float(model.t0())
    return sum(1 for t in model.get_timepoints() if float(t) > t0)


def amici_budget_key(proto: dict[str, Any]) -> dict[str, Any]:
    """The part of a job's definition that says how AMICI's step budget follows from
    its protocol: present only where the protocol sets ``max_steps``."""
    return {"amici_step_budget": AMICI_STEP_BUDGET} if proto.get("max_steps") is not None \
        else {}


def _amici_max_steps(solver) -> int | str:
    """The solver's step budget, as AMICI reports it ("?" from one that does not)."""
    fn = getattr(solver, "get_max_steps", None)
    return int(fn()) if fn is not None else "?"


def set_amici_max_steps(solver, model, proto: dict[str, Any]) -> str:
    """Give ``solver`` its step budget for ``model``'s run under ``proto``: the
    protocol's ``max_steps`` per output interval times the output intervals, or
    AMICI's default where the protocol sets none. Returns the budget and where it
    comes from, for the record (``sedml_settings``) and a failure's message."""
    if proto.get("max_steps") is None:
        return f"AMICI's default of {_amici_max_steps(solver)} steps"
    per, n = int(proto["max_steps"]), max(1, amici_output_intervals(model))
    solver.set_max_steps(per * n)
    return (f"{per * n} steps (the protocol's max_steps of {per} per output interval "
            f"times its {n} output intervals)")


def _amici_log(rdata) -> list[tuple[str, str]]:
    """AMICI's log of a run (``ReturnData.messages``): (identifier, message) pairs."""
    return [(str(getattr(m, "identifier", "")), str(getattr(m, "message", "")))
            for m in (getattr(rdata, "messages", None) or ())]


def _amici_counts(rdata, name: str) -> np.ndarray:
    """One of a run's counters (``numsteps``, ``posteq_status``, ...), flat."""
    v = getattr(rdata, name, None)
    return np.asarray(v if v is not None else [], dtype=float).ravel()


def amici_budget_used(rdata, solver) -> str:
    """Which of its step budgets a failed AMICI run used up: "forward", "backward"
    (an adjoint's backward pass), "steady state" (the simulation to a steady state at
    t = inf) or "" (none: another failure, or a success).

    AMICI reports a used-up budget two ways (1.1.0 and 1.2.0). CVODES stops inside an
    output interval with too much work, status -1 (``AMICI_TOO_MUCH_WORK``), forward
    or backward (its log then has ``BACKWARD_FAILURE``). AMICI's own check before an
    output time (``Solver::apply_max_num_steps``: "Reached maximum number of steps"),
    and the simulation to a steady state (``ForwardProblem``: "exceeded maximum
    number of integration steps", ``posteq_status`` -2), throw instead, which AMICI
    returns as status -99 (``AMICI_ERROR``), the status of any other exception too:
    so a -99 is the budget only where the log or the run's step counters say so."""
    status = int(rdata.status)
    if status not in (AMICI_TOO_MUCH_WORK, AMICI_ERROR):
        return ""
    log = _amici_log(rdata)
    text = " ".join(m for _, m in log)
    if status == AMICI_TOO_MUCH_WORK:
        backward = any(i == "BACKWARD_FAILURE" or ":CVodeB:" in i for i, _ in log)
        return "backward" if backward else "forward"
    if "Reached maximum number of steps" in text:
        return "backward" if "in backward problem" in text else "forward"
    if "exceeded maximum number of integration steps" in text:
        return "steady state"
    # Without a log (a stand-in, or another AMICI): the run's own counters. A log
    # that names neither is another failure (a Newton step on a singular Jacobian
    # after a run that happened to take its whole budget, say).
    most = _amici_max_steps(solver)
    if log or not isinstance(most, int):
        return ""
    for phase in ("posteq", "preeq"):
        # The second entry is the simulation's (Newton, simulation, Newton again);
        # -2 is its failed convergence.
        st, n = _amici_counts(rdata, f"{phase}_status"), _amici_counts(rdata, f"{phase}_numsteps")
        if st.size > 1 and n.size > 1 and st[1] == -2 and n[1] >= most:
            return "steady state"
    steps = _amici_counts(rdata, "numsteps")
    steps = steps[np.isfinite(steps)]
    return "forward" if steps.size and steps.max() >= most else ""


def _amici_backward_budget(solver) -> str:
    """The adjoint's backward step budget: AMICI's default is 100 times the forward
    budget (``Solver::apply_max_num_steps_B``, where it is left at 0)."""
    get = getattr(solver, "get_max_steps_backward_problem", None)
    own = int(get()) if get is not None else 0
    if own:
        return f"{own} steps"
    forward = _amici_max_steps(solver)
    if not isinstance(forward, int):
        return "AMICI's default, 100 times the forward budget"
    return f"AMICI's default of {100 * forward} steps (100 times the forward budget)"


def amici_budget_note(rdata, solver, budget: str | None = None) -> str:
    """On a run that used up a step budget (``amici_budget_used``), what it used up:
    the budget and where that comes from (``set_amici_max_steps``); empty on any other
    failure. With AMICI's default, the failure is AMICI's own limit as its users meet
    it, and the record says so."""
    used = amici_budget_used(rdata, solver)
    if not used:
        return ""
    budget = budget or f"{_amici_max_steps(solver)} steps"
    t = getattr(rdata, "t_last", None)
    t = float(t) if t is not None else float("nan")
    if used == "backward":
        at = f", at t = {t:.6g}" if np.isfinite(t) else ""
        return ("too much work in the adjoint's backward pass: it used up the backward "
                f"step budget, {_amici_backward_budget(solver)}{at}")
    if used == "steady state":
        at = f", at t = {t:.6g}" if np.isfinite(t) else ""
        return ("too much work: the simulation to a steady state used up its step budget, "
                f"{budget}{at}")
    # CVODES stops inside an interval (-1); AMICI's own check stops at the output time
    # it reached (-99).
    word = "at" if int(rdata.status) == AMICI_ERROR else "before"
    at = f", {word} t = {t:.6g}" if np.isfinite(t) else ""
    return f"too much work: it used up its step budget for the whole run, {budget}{at}"


def amici_failure(rdata, solver, budget: str | None = None, what: str = "simulation") -> str:
    """The message of an AMICI run that ended with a status other than success,
    with ``amici_budget_note`` where the run used up a step budget."""
    msg = f"AMICI {what} failed with status {int(rdata.status)}"
    note = amici_budget_note(rdata, solver, budget)
    return f"{msg} ({note})" if note else msg


# --------------------------------------------------------------------------- #
# Closeness, reproducibility and outcome
# --------------------------------------------------------------------------- #
def max_err_over_peak(a: np.ndarray, b: np.ndarray) -> float | None:
    """The worst disagreement, as a fraction of each species' peak in ``b``.

    Reported beside the verdict for every comparison, passing or not: the
    verdict's own ``max_rel`` counts only failing cells and so reads 0 on a pass,
    which says nothing about how close two passing runs are. Species that are
    zero throughout ``b`` are left out (no scale to measure against); None when
    every species is.
    """
    peak = np.nanmax(np.abs(b), axis=0)
    moving = peak > 0
    if not np.any(moving):
        return None
    err = np.nanmax(np.abs(a[:, moving] - b[:, moving]), axis=0)
    return float(np.max(err / peak[moving]))


def reproducibility(anchor: np.ndarray, others: list[np.ndarray], tol: float) -> dict[str, Any]:
    """Whether every repetition in ``others`` reproduces ``anchor``.

    Each timed repetition must solve the same problem the first run did; one that
    does not makes the ratio compare an engine with a run of something else (issue
    #8). The disagreement of each repetition is ``max_err_over_peak`` against the
    anchor (full trajectory, so a wrong transient that reconverges to the same
    final state is still caught); a species that never moves off zero contributes
    nothing (None reads as 0.0). ``passed`` is true when every repetition is within
    ``tol``; with nothing to compare (a single repetition) it is vacuously true.
    """
    per_rep: list[float] = []
    for other in others:
        n_t = min(anchor.shape[0], other.shape[0])
        n_sp = min(anchor.shape[1], other.shape[1])
        err = max_err_over_peak(other[:n_t, :n_sp], anchor[:n_t, :n_sp])
        per_rep.append(0.0 if err is None else float(err))
    worst = max(per_rep) if per_rep else 0.0
    return {
        "passed": worst <= tol,
        "tol": tol,
        "n_reps": len(others),
        "max_err_over_peak": worst,
        "worst_rep": int(np.argmax(per_rep)) if per_rep else None,
        "per_rep": per_rep,
    }


# --------------------------------------------------------------------------- #
# What a job records beside its measurements: first solves and solver counters
# --------------------------------------------------------------------------- #
# Where an engine's first solve in a timing job (``first_solves``) was measured:
# AFTER_BUILD, its first solve after its cold build, nothing else run by it between;
# AFTER_TRIAL, the first run of its timed unit, in the interleave's warm-up round,
# after a smaller trial run (a stochastic reference's one-trajectory trial);
# FRESH_SUBPROCESS, its first run of the timed unit (the warm-up round): every solve
# is a new process, so each is a cold one, load included.
AFTER_BUILD = "after build"
AFTER_TRIAL = "after trial"
FRESH_SUBPROCESS = "fresh subprocess"


def first_solves(explicit: dict[str, float], reps: dict[str, Any], roles: dict[str, str], *,
                 warmup_source: str = AFTER_TRIAL) -> dict[str, dict[str, Any]]:
    """Each timed engine's first solve in this timing job, apart from its pre-sim
    (code generation + load) and from the warm median: ``{"seconds", "source",
    "warmup_round"}``. ``explicit`` holds the engines whose first solve the job timed
    itself, right after the engine's cold build (BNGsim's cold run, an in-process
    reference's trial run); every other engine's is its first warm-up round of the
    interleave (``bench.timing``: the first run of its timed unit). Its source is
    FRESH_SUBPROCESS for an engine timed as a fresh subprocess, either way (every one
    of its solves is a new process: run_network's trial on an SBML model as much as
    its warm-up round on a ``.net``), else AFTER_BUILD for an explicit one and
    ``warmup_source`` for a warm-up round. Recorded only: nothing here is timed
    differently."""
    out: dict[str, dict[str, Any]] = {}
    for name, entry in (reps.get("engines") or {}).items():
        fresh = str(roles.get(name) or "").startswith(FRESH_SUBPROCESS)
        if name in explicit:
            out[name] = {"seconds": float(explicit[name]),
                         "source": FRESH_SUBPROCESS if fresh else AFTER_BUILD,
                         "warmup_round": False}
            continue
        warm = (entry or {}).get("warmup_seconds") or []
        if not warm:
            continue
        out[name] = {"seconds": float(warm[0]),
                     "source": FRESH_SUBPROCESS if fresh else warmup_source,
                     "warmup_round": True}
    return out


# BNGsim's Result.solver_stats keys that are not counters: kept from the last solve
# when several are summed (``solver_stats``). ``klu_ordering`` (bngsim 0.22.0) is a code:
# 0 AMD, 1 COLAMD, 2 natural, -1 where KLU did not run.
_NOT_COUNTERS = ("linear_solver", "klu_ordering", "steady_state_reached")


def solver_stats(results) -> dict[str, Any] | None:
    """BNGsim's solver statistics (``Result.solver_stats``: CVODE's ``n_steps``,
    ``n_rhs_evals``, ``n_jac_evals``, ``n_err_test_fails``, ``n_nonlin_iters``, ...)
    over one solve or several (the phases of a protocol, the conditions of a PEtab
    problem), given as Results or as their ``solver_stats`` dicts: each counter
    summed, ``solves`` the number of solves summed. None when no result carries any."""
    stats = [dict((r if isinstance(r, dict) else getattr(r, "solver_stats", None)) or {})
             for r in results if r is not None]
    stats = [st for st in stats if st]
    if not stats:
        return None
    out: dict[str, Any] = {}
    for st in stats:
        for k, v in st.items():
            if k in _NOT_COUNTERS:
                out[k] = v
            elif isinstance(v, (bool, int, float, np.integer, np.floating)):
                out[k] = out.get(k, 0) + int(v)
    out["solves"] = len(stats)
    return out


def merge_solver_stats(a: dict[str, Any] | None, b: dict[str, Any] | None
                       ) -> dict[str, Any] | None:
    """Two counter dicts (``solver_stats``, ``amici_solver_stats``) as one: each
    counter summed, ``solves`` too; a non-counter kept from ``b``."""
    if not a or not b:
        return dict(b or a) if (a or b) else None
    out = dict(a)
    for k, v in b.items():
        if k in _NOT_COUNTERS or not isinstance(v, (int, float)) or isinstance(v, bool):
            out[k] = v
        else:
            out[k] = out.get(k, 0) + v
    return out


# AMICI's forward-problem counters (ReturnData), by the names BNGsim's solver_stats
# gives the same CVODES counters; the first name each is read by is AMICI 1.2's, the
# second an older AMICI's.
AMICI_COUNTERS = {"n_steps": ("numsteps",),
                  "n_rhs_evals": ("num_rhs_evals", "numrhsevals"),
                  "n_err_test_fails": ("num_err_test_fails", "numerrtestfails"),
                  "n_nonlin_conv_fails": ("num_non_lin_solv_conv_fails",
                                          "numnonlinsolvconvfails")}
# Its backward-problem (adjoint) counters, by the same names with ``_backward``.
AMICI_BACKWARD_COUNTERS = {"n_steps_backward": ("numsteps_b", "numstepsB"),
                           "n_rhs_evals_backward": ("num_rhs_evals_b", "numrhsevalsB"),
                           "n_err_test_fails_backward": ("num_err_test_fails_b",
                                                         "numerrtestfailsB"),
                           "n_nonlin_conv_fails_backward": ("num_non_lin_solv_conv_fails_b",
                                                            "numnonlinsolvconvfailsB")}


def _last_count(values) -> int | None:
    """An AMICI counter's value at the end of its run: its arrays hold the counter
    at each output time, cumulative, so the largest is the run's total."""
    if values is None:
        return None
    a = np.asarray(values, dtype=float).ravel()
    a = a[np.isfinite(a)]
    return int(a.max()) if a.size else None


def amici_solver_stats(rdatas, *, backward: bool = False) -> dict[str, Any] | None:
    """AMICI's CVODES counters over one or more ``ReturnData`` (the phases of a
    chained protocol, the conditions of a PEtab problem): each run's count at its
    last output time, summed over the runs, under BNGsim's names (``AMICI_COUNTERS``;
    AMICI has no Jacobian or nonlinear-iteration count there); with ``backward``,
    the adjoint's too. ``solves`` the number of runs with a time course: a run
    measured at t = inf alone has none (its post-equilibration is counted apart,
    ``amici_steady_stats``). None when no run carries any."""
    names = dict(AMICI_COUNTERS, **(AMICI_BACKWARD_COUNTERS if backward else {}))
    out: dict[str, Any] = {}
    n = 0
    for rd in rdatas:
        ts = getattr(rd, "ts", None)
        if ts is not None:
            t = np.asarray(ts, dtype=float).ravel()
            if t.size and not np.isfinite(t).any():
                # Measured at t = inf alone: no time course to count (its
                # post-equilibration is amici_steady_stats'), as BNGsim counts none.
                continue
        seen = False
        for key, attrs in names.items():
            for attr in attrs:
                v = _last_count(getattr(rd, attr, None))
                if v is not None:
                    out[key] = out.get(key, 0) + v
                    seen = True
                    break
        n += int(seen)
    if not n:
        return None
    out["solves"] = n
    return out


# AMICI's integrations to a steady state, which its forward-problem counters
# (``AMICI_COUNTERS``) leave out: a PEtab pre-equilibration (``preeq_*``) and a
# condition measured at t = inf (``posteq_*``). Each reports its steps as [Newton,
# simulation, Newton]; the simulation's are CVODES steps, the others Newton steps.
# (A presimulation, ``ExpData.t_presim``, is in the forward counters already.)
AMICI_STEADY_COUNTERS = (("preeq_numsteps", "preeq_numsteps_b", "preeq_status"),
                         ("posteq_numsteps", "posteq_numsteps_b", "posteq_status"))


def _ran(status) -> bool:
    """Whether an AMICI steady-state problem ran: any of its [Newton, simulation,
    Newton] statuses set (0 is AMICI's "not run")."""
    if status is None:
        return False
    try:
        return any(int(s) != 0 for s in np.asarray(status, dtype=object).ravel())
    except (TypeError, ValueError):
        return False


def _counts(values) -> np.ndarray:
    """An AMICI step count (a number or AMICI's [Newton, simulation, Newton]) as a
    flat array, a missing or non-finite entry as 0."""
    if values is None:
        return np.zeros(0)
    a = np.asarray(values, dtype=float).ravel()
    return np.where(np.isfinite(a), a, 0.0)


def amici_steady_stats(rdatas, *, backward: bool = False) -> dict[str, Any] | None:
    """AMICI's counters of its integrations to a steady state over one or more
    ``ReturnData``, apart from its forward problem's (``amici_solver_stats``): the
    pre-equilibrations and post-equilibrations that ran, ``solves`` of them, their
    simulation steps (``n_steps``) and Newton steps (``n_newton_steps``); with
    ``backward``, the adjoint's steps there too (``n_steps_backward``). None when none
    ran. AMICI reports no right-hand-side count for them."""
    out: dict[str, Any] = {}
    n = 0
    for rd in rdatas:
        for steps, steps_b, status in AMICI_STEADY_COUNTERS:
            if not _ran(getattr(rd, status, None)):
                continue
            a = _counts(getattr(rd, steps, None))
            if a.size >= 3:
                out["n_steps"] = out.get("n_steps", 0) + int(a[1])
                out["n_newton_steps"] = out.get("n_newton_steps", 0) + int(a[0] + a[2])
            if backward:
                b = _counts(getattr(rd, steps_b, None))
                out["n_steps_backward"] = out.get("n_steps_backward", 0) + int(b.sum())
            n += 1
    if not n:
        return None
    out["solves"] = n
    return out


def _enum_name(module, enum: str, value) -> Any:
    """The name of AMICI enum ``enum``'s ``value`` (``LinearSolver`` 9 -> ``KLU``), or
    the value itself when the module does not name it."""
    cls = getattr(module, enum, None)
    if cls is not None:
        try:
            return cls(value).name
        except (TypeError, ValueError, AttributeError):
            names = [k for k, v in vars(cls).items()
                     if not k.startswith("_") and isinstance(v, int) and v == int(value)]
            if names:
                return names[0]
    return int(value) if isinstance(value, (int, np.integer)) else str(value)


def amici_solver_settings(solver) -> dict[str, Any]:
    """The settings of an AMICI solver that a reader compares with BNGsim's: its
    linear solver, nonlinear iteration and multistep method, and its step limit.
    Read from a solver as the adapter configures it; recorded, never set here."""
    try:
        from amici.sim import sundials as ss
    except ImportError:  # an older AMICI: the enums are top-level
        import amici as ss
    out: dict[str, Any] = {}
    for key, getter, enum in (
            ("linear_solver", "get_linear_solver", "LinearSolver"),
            ("nonlinear_solver_iteration", "get_non_linear_solver_iteration",
             "NonlinearSolverIteration"),
            ("linear_multistep_method", "get_linear_multistep_method",
             "LinearMultistepMethod")):
        fn = getattr(solver, getter, None)
        if fn is not None:
            try:
                out[key] = _enum_name(ss, enum, fn())
            except Exception:  # noqa: BLE001 - a setting AMICI does not report
                pass
    fn = getattr(solver, "get_max_steps", None)
    if fn is not None:
        try:
            out["max_steps"] = int(fn())
        except Exception:  # noqa: BLE001
            pass
    return out


# libRoadRunner's integrator settings worth a reader's comparison (it exposes no step
# counters): ``integrator.getValue`` of each, as the adapter left them.
ROADRUNNER_SETTINGS = ("relative_tolerance", "absolute_tolerance", "stiff",
                       "maximum_bdf_order", "maximum_adams_order", "maximum_num_steps",
                       "maximum_time_step", "minimum_time_step", "initial_time_step",
                       "multiple_steps", "variable_step_size")


def _plain(value) -> Any:
    """A setting as JSON holds it."""
    if isinstance(value, (bool, np.bool_)):
        return bool(value)
    if isinstance(value, (int, np.integer)):
        return int(value)
    if isinstance(value, (float, np.floating)):
        return float(value)
    return value if isinstance(value, str) or value is None else str(value)


def roadrunner_settings(rr) -> dict[str, Any]:
    """libRoadRunner's current integrator, by name, with ``ROADRUNNER_SETTINGS``."""
    out: dict[str, Any] = {}
    try:
        integrator = rr.getIntegrator()
        out["name"] = str(integrator.getName())
        names = set(integrator.getSettings())
    except Exception:  # noqa: BLE001 - recorded where it can be read, never required
        return out
    for key in ROADRUNNER_SETTINGS:
        if key in names:
            try:
                out[key] = _plain(integrator.getValue(key))
            except Exception:  # noqa: BLE001
                pass
    return out


def copasi_settings(dm, task: str = "Time-Course") -> dict[str, Any]:
    """COPASI's method for ``task`` and its parameters (LSODA's tolerances, its
    internal step limit, ...), as BASICO reports them after the run (it exposes no
    step counters)."""
    try:
        import basico

        method = (basico.get_task_settings(task, model=dm) or {}).get("method") or {}
    except Exception:  # noqa: BLE001 - recorded where it can be read, never required
        return {}
    return {str(k): _plain(v) for k, v in method.items()}


# The rule ``outcome`` applies. It is part of how stored trajectories score, so it
# is in the correctness definition's ``verdict`` wherever it decides an outcome
# (the ode verdict version, the ssa verdict and nf's copy of it): a change restales
# those results and ``bench rescore`` re-scores them. steady and psa decide DIFF
# before they call ``outcome``, so it does not change how they score.
# 2: a disagreement is DIFF even when another reference failed (it was
#    REFERENCE_FAILED, so a wrong answer could be timed).
# 3: a budget running out is TIMEOUT wherever the budget is (``budget_expired``):
#    an engine's own build wall counts as one, not as a crash. A state BNGsim
#    declines (``BNGSIM_STATE_REFUSALS``) is UNSUPPORTED, as a construct it
#    declines already was (#267).
OUTCOME_RULE = 3

# BNGsim refusing a model or a protocol in its own words is its result,
# UNSUPPORTED, never EXCEPTION: it declined and said why, which is not a failure
# (docs/DESIGN.md §5.2). These are the refusals every capability shares -- the
# constructs bngsim will not simulate faithfully under ODE (``delay``,
# ``AlgebraicRule``, ``fast="true"``: a hard ModelError with
# ``BNGSIM_ALLOW_UNSUPPORTED_CONSTRUCTS=1`` to get the old silent approximation
# back, which RoadRunner refuses too). A capability adds its own beside them
# (``nf.BNGSIM_REFUSALS``, ``pair_sens.BNGSIM_REFUSALS``).
#
# Matched on the message's opening words, not on the env var it names or on
# bngsim's ``code="model.unsupported_construct"``: ``run_isolated`` reports a
# child's exception as a 400-character string, which drops both (#264).
BNGSIM_CONSTRUCT_REFUSALS = (
    'Model contains fast="true" reaction(s)',
    "Model contains constructs bngsim cannot faithfully simulate under ODE",
    "Model contains an empty AlgebraicRule",
)

# The same refusal about a *state* rather than a construct: the model loaded, and at
# this point of the trajectory bngsim says it has no faithful answer -- a rate law at
# a branch point, where the Jacobian has no value (a comparison, ``if()``, ``abs()``,
# ``min()`` or ``max()``), a difference quotient the step itself decides, or a state
# that came to rest on such a switch's surface. Kept apart from the constructs because
# what is refused is where the model is, not what is in it; both are UNSUPPORTED,
# never EXCEPTION (#267).
#
# Matched by the sentence bngsim opens the refusal with, not by the branch it names
# after it: ``Model.jacobian()`` raises two of these ("a rate law changes branch here"
# on a one-sided evaluation, "it sits where a rate law changes branch" on a tie), and
# a tail match would read one of them as a crash.
BNGSIM_STATE_REFUSALS = (
    "Model.jacobian() has no value at this state",
    "Model.jacobian() does not return this difference quotient",
    "come to rest on the surface of a state-dependent rate-law switch",
)


# BNGsim's refusals by error code: what its ODE engine says of a model whose rate laws or
# events switch, where it has no answer it can stand behind. That engine is the default
# from bngsim 0.22.0 (lanl/bngsim#2060); 0.21.0 runs it only for ``switches="held"``. The
# codes are the ones bngsim's own checks count as refusals and not as crashes (its
# parity_checks/differential/_held_check.py). The messages name the model's own switches
# and are worded case by case, so ``exception_text`` marks the error with its code while
# the exception is at hand, and ``bngsim_refused`` reads the mark.
BNGSIM_REFUSAL_CODES = frozenset({
    "held.not_supported",
    "held.slide",
    "solver.branch_not_finite",
    "solver.branch_not_unique",
    "solver.branches_not_settled",
    "solver.chattering",
    "solver.slide_not_unique",
})


def exception_text(exc: BaseException, limit: int = 400) -> str:
    """An exception as a record keeps it: its type and message, cut at ``limit``. One of
    BNGsim's refusals by code (``BNGSIM_REFUSAL_CODES``) is marked as an adapter marks its
    own, ``NotSupportedError: UNSUPPORTED: held.slide: ...``, ahead of the message, so the
    cut cannot drop it."""
    code = getattr(exc, "code", None)
    mark = (f"UNSUPPORTED: {code}: " if isinstance(code, str) and code in BNGSIM_REFUSAL_CODES
            else "")
    return f"{type(exc).__name__}: {mark}{exc}"[:limit]


def bngsim_refused(error: str | None, extra: tuple[str, ...] = ()) -> bool:
    """Whether BNGsim's error is its own refusal of the model or the protocol --
    a construct it will not simulate (``BNGSIM_CONSTRUCT_REFUSALS``), a state it
    will not answer at (``BNGSIM_STATE_REFUSALS``), one of ``extra`` (the
    capability's own), or an error marked UNSUPPORTED (by its adapter, or by
    ``exception_text`` for its code) -- rather than a failure."""
    text = str(error or "")
    if not text:
        return False
    return (any(part.strip() == "UNSUPPORTED" for part in text.split(":")[:2])
            or any(s in text for s in BNGSIM_CONSTRUCT_REFUSALS)
            or any(s in text for s in BNGSIM_STATE_REFUSALS)
            or any(s in text for s in extra))


# A budget running out, in the words of whoever ran out of it. Two write it: the
# harness's own per-engine budget, which ``run_isolated`` reports as ``TIMEOUT: no
# result within the 1200 s per-engine budget (stopped in: ...)``, and a build wall
# inside an engine -- bngsim's codegen compile wall, which raises
# ``CodegenBuildError: ... (CodegenBuildError: Codegen compilation timed out after
# 600 s (56.2 MB C source at -O0) ...)``, nested, so neither its opening words nor
# its type says "timeout". Both mean the same thing: it did not finish in the time
# allowed, which is TIMEOUT -- "too slow" -- and never EXCEPTION, a crash (#267).
# ``TIMEOUT`` opening the message or a part of it (an adapter that re-raises one says
# ``RuntimeError: TIMEOUT: ...``), and the compile wall's words wherever they are
# nested. A third writer is Python itself: an adapter that lets ``subprocess.run``'s
# ``timeout`` raise records ``TimeoutExpired: Command '[...]' timed out after 24320.0
# seconds`` (BNG2.pl driving NFsim, run_network), which is the same budget running
# out; its opening words are enough, since a sweep row's finding can cut the long
# command short before "timed out". That is rule 3 as written, not a new rule: in the bngsim 0.21.0 run only
# references said it (5 of 24,469 records), and a reference's failure scores
# REFERENCE_FAILED whether it was a crash or a timeout, so no outcome moved; what
# moved is the pages calling those references' time limits crashes.
_BUDGET_EXPIRED = re.compile(r"(?:\A|:\s*)TIMEOUT\b|\bcompilation timed out after\b"
                             r"|\bTimeoutExpired: Command '")


def budget_expired(error: str | None) -> bool:
    """Whether ``error`` is a budget running out rather than a failure."""
    return bool(_BUDGET_EXPIRED.search(str(error or "")))


# An engine, or the harness's code for running it, saying it cannot run the model
# faithfully: "UNSUPPORTED: ..." as an adapter raises it, bare or behind the exception's
# type, as a forked engine's error is recorded ("RuntimeError: UNSUPPORTED: ...").
_DECLINED = re.compile(r"\A(?:[A-Za-z_]\w*: )?UNSUPPORTED\b")


def declined(error: str | None) -> bool:
    """Whether ``error`` is a refusal to run the model faithfully (README: the
    simulator, or our code for running it, cannot), not a failure. BNGsim's own
    refusals (``SensitivityUnsupportedError: ...``) are read by each capability's
    ``bngsim_refused``."""
    return bool(_DECLINED.match(str(error or "")))


def all_passed(verdicts: dict[str, Any]) -> bool | None:
    """Whether BNGsim agrees with every reference it was compared with: None when
    it was compared with none, so ``outcome`` can tell "nothing to compare" from
    "a reference disagrees"."""
    if not verdicts:
        return None
    return all(v.get("passed") for v in verdicts.values())


def outcome(bn_error: str | None, ref_errors: dict[str, str], n_refs: int,
             passed: bool | None) -> str:
    """The outcome, attributing a failure to BNGsim or the references.

    BAD_TEST when BNGsim failed and so did every reference (the model, not an
    engine, is the problem); EXCEPTION when only BNGsim failed. When BNGsim ran:
    DIFF when a reference that ran disagrees with it, whatever else failed (the
    failed references are still recorded, as ``<name>_error``), so a wrong answer
    is never hidden behind a reference failure and never timed (docs/DESIGN.md
    §5.2); REFERENCE_FAILED when some reference failed and every one that ran
    agrees (or none ran); PASS when every reference ran and agreed.

    ``passed`` is ``all_passed`` of the verdicts: True when BNGsim agrees with
    every reference that ran, False when one disagrees, None when none ran.
    ``n_refs`` counts the references that apply to the model: one that does not
    (run_network on an SBML model with no faithful network) is neither a failure
    nor an agreement.
    """
    if bn_error and len(ref_errors) == n_refs:
        return "BAD_TEST"
    if bn_error:
        return "EXCEPTION"
    if passed is False and len(ref_errors) < n_refs:
        return "DIFF"
    if ref_errors:
        return "REFERENCE_FAILED"
    return "PASS" if passed else "DIFF"


def pair_outcome(bn_error: str | None, other_error: str | None, passed: bool | None, *,
                 refused=None, other_is_bngsim: bool = False) -> str:
    """A sweep's outcome (BNGsim against one other engine): ``outcome`` with one
    reference, except that BNGsim's failure is never put on the model. One other
    engine failing beside it is no evidence that the model is the problem, so a
    BNGsim that ran out of its budget is TIMEOUT, and one that refused the protocol in
    its own words (``refused``, the capability's test) UNSUPPORTED, whatever the
    other engine did; ``outcome``'s BAD_TEST stays for a BNGsim error beside the
    other engine's. Where the other side is BNGsim's too (rm-nfsim: ``nf_exact``
    against ``nf_reject``), every failure is BNGsim's: UNSUPPORTED, TIMEOUT or
    EXCEPTION, never BAD_TEST or REFERENCE_FAILED."""
    errors = [e for e in (bn_error, other_error if other_is_bngsim else None) if e]
    if errors:
        if refused is not None and any(refused(e) for e in errors):
            return "UNSUPPORTED"
        if any(budget_expired(e) for e in errors):
            return "TIMEOUT"
        if other_is_bngsim:
            return "EXCEPTION"
    return outcome(bn_error, {"other": other_error} if other_error else {}, 1, passed)


def correctness_timeouts(job: Job, ctx: dict[str, Any], names) -> dict[str, str]:
    """The references in ``names`` recorded as timed out by this timing job's
    correctness job."""
    from ..results import result_path

    requires, results_dir = getattr(job, "requires", None), ctx.get("results_dir")
    if not requires or not results_dir:
        return {}
    try:
        rec = json.loads(result_path(results_dir, requires).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {name: str(rec[f"{name}_error"]) for name in names
            if budget_expired(rec.get(f"{name}_error"))}


def correctness_failures(job: Job, ctx: dict[str, Any], names) -> dict[str, str]:
    """The references in ``names`` this timing job's correctness job recorded as
    failed (any ``<name>_error``: a crash, a timeout, output it refused), refuted
    (``refuted_by``), or blamed by a reviewed attribution of its disagreement
    (``publish.blamed_references``, read beside ``ctx["problems_dir"]``). Such a
    reference gave no answer worth timing, and building it again in the timing
    process only risks the timing of the rest: COPASI's SBML load segfaults about
    half the time on Koo 2013's Antimony on a Gold 6152 node, in a process that
    already holds libRoadRunner, where the correctness job had recorded its
    off-grid output."""
    from ..results import result_path

    requires, results_dir = getattr(job, "requires", None), ctx.get("results_dir")
    if not requires or not results_dir:
        return {}
    try:
        rec = json.loads(result_path(results_dir, requires).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    out = {name: str(rec[f"{name}_error"]) for name in names if rec.get(f"{name}_error")}
    # A reference whose answer the correctness job rejected is not timed either: one
    # refuted by the others, or one a reviewed attribution puts its disagreement on.
    from ..gather import refuters

    for name, by in refuters(rec).items():
        if name in names and name not in out:
            out[name] = f"refuted by {', '.join(by)}"
    if ctx.get("problems_dir") and rec.get("outcome") == "DIFF":
        from .. import attribution
        from ..publish import blamed_references

        notes = attribution.beside(ctx["problems_dir"])
        for name in sorted(blamed_references(job, rec, notes)):
            if name in names and name not in out:
                out[name] = ("its disagreement with BNGsim is attributed to it "
                             "(published/attributions.yaml)")
    return out
