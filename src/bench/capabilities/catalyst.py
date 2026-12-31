"""Catalyst.jl as a reference engine of the ODE and SSA suites.

Catalyst.jl builds a model's equations in Julia, and other packages of the SciML
family read the files and solve them: ReactionNetworkImporters.jl reads the ``.net``
(the file BNGsim and run_network read), SBMLImporter.jl the SBML, OrdinaryDiffEq
integrates and JumpProcesses.jl samples. What runs is the set of versions
``bench.juliaenv`` pins.

**Two ODE engines, one SSA engine.** ``catalyst`` is what a user gets without choosing:
``solve(problem)`` with no solver named, at the protocol's tolerances. It is the one to
compare BNGsim's own defaults with. ``catalyst_fbdf`` is one documented expert setting,
FBDF with a sparse symbolic Jacobian and the KLU linear solver, which is closest to what
BNGsim does by itself. For SSA no method is named either, and JumpProcesses picks one
by the network's size.

**A process of its own.** libRoadRunner and Julia each carry their own LLVM, and Julia
takes over signal handling, so Julia never loads into a process with the other engines:
``Process`` runs ``src/bench/julia/worker.jl`` and sends it one request a line. A solve
is timed inside Julia, around the solve alone (``timing.SelfTimed``), so no message to
or from the process is in a time. Nor is starting Julia and loading its packages,
which is recorded apart (``startup_seconds``); building the model is ``load_seconds``.
Julia compiles a model's code when it first runs, so the first solve
(``first_solve_seconds``) is where most of Catalyst's one-time cost is.

**Models are read as they are.** No file is edited to suit an importer. A model an
importer cannot read is Catalyst's failure, recorded with the importer's message.

Species are found by name (the ``.net`` importer renames them and keeps a map) or SBML
id. SBMLImporter holds some species as amounts and some as concentrations; the ODE path
reports concentrations, as every engine does there, and the SSA path amounts.
"""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
import weakref
from pathlib import Path
from typing import Any

import numpy as np

from .. import juliaenv
from ..timing import SelfTimed

STDERR_LINES = 6
# Planning only, never in a freshness key: what one engine costs before its first result,
# which is starting Julia, loading the model and compiling its code. Measured at 75 to
# 125 s on a busy laptop; a large network compiles for longer.
COLD_SECONDS = 120.0


class CatalystError(RuntimeError):
    """What Catalyst's process answered to a request it could not carry out."""


def _stop(proc: subprocess.Popen, owner: int) -> None:
    # Never from a forked child, which holds a copy of its parent's engines.
    if os.getpid() == owner and proc.poll() is None:
        proc.kill()
        proc.wait()


class Process:
    """One Julia process: started here, asked one thing at a time, and stopped with
    the object. It writes only under ``scratch``."""

    def __init__(self, scratch: Path):
        problem = juliaenv.installed()
        if problem:
            raise CatalystError(f"Catalyst.jl: {problem}")
        root = juliaenv.home()
        scratch.mkdir(parents=True, exist_ok=True)
        self.dir = Path(tempfile.mkdtemp(prefix="catalyst-", dir=scratch))
        self.log = self.dir / "stderr.txt"
        with open(self.log, "wb") as err:
            self.proc = subprocess.Popen(
                juliaenv.command(root), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=err, env=juliaenv.environment(root, self.dir / "depot"),
                cwd=self.dir, text=True, encoding="utf-8")
        self._finalizer = weakref.finalize(self, _stop, self.proc, os.getpid())
        ready = self._answer()
        self.startup_seconds = float(ready["startup_seconds"])
        want = juliaenv.pinned()
        got = (ready["julia"], ready["catalyst"])
        if got != (want["julia"], want["version"]):
            raise CatalystError(f"Catalyst.jl's process runs Julia {got[0]} and Catalyst "
                                f"{got[1]}, not the pinned {want['julia']} and {want['version']}")

    def _answer(self) -> dict[str, Any]:
        line = self.proc.stdout.readline()
        if not line:
            code = self.proc.wait()
            tail = self.log.read_text(encoding="utf-8", errors="replace").splitlines()
            raise CatalystError(f"Catalyst.jl's process ended (exit status {code}): "
                                + " | ".join(tail[-STDERR_LINES:])[-600:])
        return json.loads(line)

    def ask(self, do: str, **request: Any) -> dict[str, Any]:
        try:
            self.proc.stdin.write(json.dumps({"do": do, **request}) + "\n")
            self.proc.stdin.flush()
        except BrokenPipeError:
            pass  # it has ended: _answer says how
        answer = self._answer()
        if not answer.get("ok"):
            raise CatalystError(str(answer.get("error")))
        return answer

    def array(self, do: str) -> np.ndarray:
        """What ``do`` writes: Float64 values in C order, of the shape it answers."""
        path = self.dir / "values.bin"
        try:
            shape = self.ask(do, out=str(path))["shape"]
            return np.fromfile(path, dtype=np.float64).reshape(shape)
        finally:
            path.unlink(missing_ok=True)

    def close(self) -> None:
        self._finalizer()


def _versions() -> dict[str, Any]:
    pinned = juliaenv.pinned()
    return {"version": pinned["version"], "julia": pinned["julia"]}


class _Catalyst:
    """What the ODE and SSA engines share: the process, the loaded model, the record."""

    def _open(self, scratch: Path, **request: Any) -> None:
        self.process = Process(scratch)
        self.startup_seconds = self.process.startup_seconds
        self.loaded = self.process.ask("load", **request)
        self.load_seconds = float(self.loaded["load_seconds"])

    def _record(self) -> dict[str, Any]:
        out = {**_versions(), "startup_seconds": self.startup_seconds,
               "load_seconds": self.load_seconds,
               "network": {k: self.loaded[k] for k in ("species", "reactions")}}
        if self.loaded.get("amount_over_size"):
            out["amount_over_size"] = self.loaded["amount_over_size"]
        if self.loaded.get("copied_each_solve"):
            out["reset"] = "a fresh copy of the problem per solve (events change it), not timed"
        return out


# --------------------------------------------------------------------------- #
# ODE
# --------------------------------------------------------------------------- #
CATALYST_SEDML = {
    "max_step": "dtmax",
    "max_steps": "maxiters: the protocol's per output interval, times the intervals",
    "reduced_model": "not applied: Catalyst integrates every species",
}


def step_budget(proto: dict[str, Any]) -> int | None:
    """``maxiters`` for the protocol: SciML counts the steps of the whole run, where the
    protocol's ``max_steps`` is per output interval. None leaves SciML's default."""
    if proto.get("max_steps") is None:
        return None
    from .ode import _leading_rows, output_times

    return int(proto["max_steps"]) * max(1, output_times(proto).size - 1 + _leading_rows(proto))


class CatalystODE(_Catalyst):
    """Catalyst.jl with the solver Julia picks by itself, reading the ``.net``."""

    NAME = "catalyst"
    INPUT = "net"
    SOLVER = "default"

    def __init__(self, net: Path, proto: dict[str, Any], out_prefix: Path, *,
                 sparse: bool, timeout: float):
        from .ode import net_species

        with open(net, encoding="utf-8") as fh:
            names = [name for _, name in net_species(fh.readlines())]
        self._load(net, "net", names, proto, Path(out_prefix).parent, output="amount")

    def _load(self, path: Path, fmt: str, species: list[str], proto: dict[str, Any],
              scratch: Path, *, output: str) -> None:
        from .ode import output_times

        self.proto = proto
        self.solves = 0
        self._open(scratch, kind="ode", format=fmt, path=str(Path(path).resolve()),
                   species=list(species), solver=self.SOLVER, output=output,
                   t_start=float(proto["t_start"]), t_end=float(proto["t_end"]),
                   times=output_times(proto).tolist(), rtol=float(proto["rtol"]),
                   atol=float(proto["atol"]), max_steps=step_budget(proto),
                   max_step=proto.get("max_step"))

    def run(self) -> SelfTimed:
        """One solve. Its value names it, since the process keeps only the last."""
        seconds = self.process.ask("solve")["seconds"]
        self.solves += 1
        return SelfTimed(float(seconds), self.solves)

    # Every solve starts from the problem's own initial state.
    warm = run

    def trajectory(self, result) -> np.ndarray:
        solve = result.value if isinstance(result, SelfTimed) else result
        if solve != self.solves:
            raise RuntimeError(f"solve {solve} is gone: Catalyst's process keeps the last "
                               f"({self.solves})")
        return self.process.array("trajectory")

    def config(self) -> dict[str, Any]:
        from .ode import sedml_settings

        did = self.process.ask("describe") if self.solves else {}
        return {**self._solver(did.get("methods_used")), **self._record(),
                **({"solver_stats": {**did["solver_stats"], "solves": 1}}
                   if did.get("solver_stats") else {}),
                **sedml_settings(self.proto, CATALYST_SEDML)}

    def _solver(self, used: list[str] | None) -> dict[str, Any]:
        return {"integrator": "chosen by solve()" + (f": {', '.join(used)}" if used else ""),
                "linear_solver": "chosen by LinearSolve.jl",
                "jacobian": "finite differences"}


class CatalystFbdfODE(CatalystODE):
    """The same with one expert setting: FBDF, a sparse symbolic Jacobian and KLU."""

    NAME = "catalyst_fbdf"
    SOLVER = "fbdf"

    def _solver(self, used: list[str] | None) -> dict[str, Any]:
        return {"integrator": "FBDF", "linear_solver": "KLU", "jacobian": "symbolic, sparse"}


class CatalystSBML(CatalystODE):
    """Catalyst.jl with the solver Julia picks by itself, reading the pinned SBML."""

    INPUT = "sbml"

    def __init__(self, sbml: Path, species_ids: list[str], proto: dict[str, Any]):
        self._load(sbml, "sbml", species_ids, proto, Path(sbml).parent, output="concentration")

    def times(self, result) -> np.ndarray:
        """The protocol's: the process refuses a solution without a row at each."""
        from .ode import output_times

        return output_times(self.proto)


class CatalystFbdfSBML(CatalystSBML):
    """The expert setting on the pinned SBML."""

    NAME = CatalystFbdfODE.NAME
    SOLVER = CatalystFbdfODE.SOLVER
    _solver = CatalystFbdfODE._solver


# --------------------------------------------------------------------------- #
# SSA
# --------------------------------------------------------------------------- #
class CatalystSSA(_Catalyst):
    """JumpProcesses.jl's exact stochastic simulation of Catalyst's network, with the
    method it picks for the network's size, reading the ``.net``."""

    NAME = "catalyst"
    INPUT = "net"

    def __init__(self, net: Path, proto: dict[str, Any], out_prefix: Path, *, timeout: float):
        from .ode import net_species

        with open(net, encoding="utf-8") as fh:
            names = [name for _, name in net_species(fh.readlines())]
        self._load(net, "net", names, proto, Path(out_prefix).parent)

    def _load(self, path: Path, fmt: str, species: list[str], proto: dict[str, Any],
              scratch: Path) -> None:
        from .ssa import times

        self.proto = proto
        self._open(scratch, kind="ssa", format=fmt, path=str(Path(path).resolve()),
                   species=list(species), output="amount", t_start=0.0,
                   t_end=float(proto["t_end"]), times=times(proto).tolist())

    def timed_ensemble(self, n: int, seed: int) -> SelfTimed:
        """The ensemble, and the seconds it took in Julia."""
        seconds = self.process.ask("ensemble", n=int(n), seed=int(seed))["seconds"]
        return SelfTimed(float(seconds), self.process.array("trajectories"))

    def ensemble(self, n: int, seed: int) -> np.ndarray:
        return self.timed_ensemble(n, seed).value

    def config(self) -> dict[str, Any]:
        return {"method": f"{self.loaded['method']} (chosen by JumpProcesses.jl)",
                "output": "amount", **self._record()}


class CatalystSSASBML(CatalystSSA):
    """The same reading the pinned SBML."""

    INPUT = "sbml"

    def __init__(self, sbml: Path, species: list[str], proto: dict[str, Any]):
        self._load(sbml, "sbml", species, proto, Path(sbml).parent)
