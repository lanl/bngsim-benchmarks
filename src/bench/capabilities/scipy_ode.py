"""SciPy as the other engine of a sweep's ODE pair (the ``scipy-*`` sweeps).

SciPy has solvers and no models: it integrates whatever function it is given. What
it is given decides both what the comparison means and most of what it costs, so
there are two engines, one at each end:

- ``scipy`` (``scipy-net``) is what a Python user has without BNGsim: the network's
  right-hand side in NumPy, written by the harness from the ``.net`` with no BNGsim
  code in it (``bench.numpy_rhs``), given to ``scipy.integrate.solve_ivp`` with
  ``method="LSODA"`` and no Jacobian, so SciPy differences the right-hand side for
  one. It is an independent check of BNGsim.
- ``scipy_bngsim_rhs`` (``scipy-bngsim-rhs-net``) is the fastest of the ways of using
  SciPy tried on these networks (lanl/bngsim-benchmarks#292): BNGsim's own right-hand
  side and Jacobian (``Model.rhs``, ``Model.jacobian``: BNGsim's C++ evaluators, one
  Python call each), given to
  ``scipy.integrate.odeint``, whose loop over the steps is compiled. It compares the
  two integrators and the cost of calling through Python. It is **not** an
  independent check: a network BNGsim misread, both sides would misread.

The scan sweeps (``pair_scan``) pair the same two engines with BNGsim over a series of
parameter sets: ``set_parameters`` takes the next one, ``scipy`` with those parameters
left as inputs of its equations (the protocol's ``vary``), which are not written again.

Both integrate with LSODA, SciPy's own stiff solver that switches methods by itself
(ODEPACK's, which COPASI uses too), at the protocol's tolerances, and return the
state at the protocol's times in the ``.net``'s species order, which is BNGsim's.

SciPy reports success for a solve whose states are not numbers, so a trajectory that
is not finite is refused here (``_finite``). ``solve_ivp``'s LSODA does not return at
all from a solution that blows up; the correctness job's budget ends it.

Neither engine is in ``ode.REFERENCE_ENGINES``, whose names are part of every ODE
suite job's id: a sweep's pair can be built from ``ENGINES`` as well
(``ode._build_reference``).
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import numpy as np

from .. import env, numpy_rhs
from ._common import solver_stats
from .ode import output_times, sedml_settings

# odeint gives up after ``mxstep`` steps between two output times (500 by default),
# where BNGsim, run_network and solve_ivp go on; this is the most it takes.
MXSTEP = 2**31 - 1
SOLVE_IVP_SEDML = {
    "max_step": "max_step",
    "max_steps": "not applied: solve_ivp has no limit on the number of steps",
    "reduced_model": "not applied: SciPy integrates the equations it is given",
}
ODEINT_SEDML = {
    "max_step": "hmax",
    "max_steps": "mxstep",
    "reduced_model": "not applied: SciPy integrates the equations it is given",
}


def _finite(states: np.ndarray) -> np.ndarray:
    """The states, refused where any is not a finite number: SciPy calls such a
    solve a success."""
    bad = ~np.isfinite(states).all(axis=1)
    if bad.any():
        raise RuntimeError("SciPy reported success, but its states are not finite from output "
                           f"time {int(np.argmax(bad)) + 1} of {len(states)} on")
    return states


class _SciPy:
    """What the two engines share: a grid, a tolerance and a trajectory."""

    INPUT = "net"

    def __init__(self, net: Path, proto: dict[str, Any], out_prefix: Path, *,
                 sparse: bool, timeout: float):
        # Imported before the load is timed: an import is not the model's cost.
        import scipy.integrate  # noqa: F401

        self.proto = proto
        self.grid = output_times(proto)
        self.counters: dict[str, Any] | None = None
        t0 = time.perf_counter()
        self._load(Path(net))
        self.load_seconds = time.perf_counter() - t0

    def _load(self, net: Path) -> None:
        raise NotImplementedError

    def run(self) -> np.ndarray:
        raise NotImplementedError

    def warm(self) -> np.ndarray:
        # Nothing to reset: every solve is given the initial state.
        return self.run()

    @staticmethod
    def trajectory(states: np.ndarray) -> np.ndarray:
        return _finite(np.array(states))

    def _config(self) -> dict[str, Any]:
        return {"version": env.scipy_identity().get("version"),
                "numpy": np.__version__,
                "load_seconds": self.load_seconds,
                "linear_solver": "dense (LSODA)",
                "solver_stats": solver_stats([self.counters])}


class SciPyODE(_SciPy):
    """``solve_ivp``'s LSODA on the network's equations in NumPy."""

    NAME = "scipy"

    def _load(self, net: Path) -> None:
        # ``vary``: the parameters a scan sweep changes between solves (pair_scan).
        self.rhs = numpy_rhs.NumpyRHS.from_net(net, tuple(self.proto.get("vary") or ()))

    def set_parameters(self, values: dict[str, float]) -> None:
        self.rhs.set_parameters(values)

    def run(self) -> np.ndarray:
        from scipy.integrate import solve_ivp

        p = self.proto
        options = {} if p.get("max_step") is None else {"max_step": float(p["max_step"])}
        with np.errstate(all="ignore"):
            sol = solve_ivp(self.rhs, (float(p["t_start"]), float(p["t_end"])), self.rhs.initial,
                            method="LSODA", t_eval=self.grid, rtol=float(p["rtol"]),
                            atol=float(p["atol"]), **options)
        if not sol.success:
            raise RuntimeError(f"solve_ivp failed: {sol.message}")
        # Of LSODA's counters solve_ivp returns this one (its count of Jacobians is
        # always 0).
        self.counters = {"n_rhs_evals": int(sol.nfev)}
        return sol.y.T

    def config(self) -> dict[str, Any]:
        return {"integrator": "LSODA (scipy.integrate.solve_ivp)",
                "input": ".net, its equations written in NumPy by the harness",
                "equations": self.rhs.describe(),
                "jacobian": "finite differences (SciPy's)",
                **self._config(), **sedml_settings(self.proto, SOLVE_IVP_SEDML)}


class SciPyBngsimRhsODE(_SciPy):
    """``odeint`` on BNGsim's own right-hand side and Jacobian."""

    NAME = "scipy_bngsim_rhs"

    def _load(self, net: Path) -> None:
        import bngsim

        self.model = bngsim.Model.from_net(str(net))
        self.initial = np.array(self.model.get_state(), dtype=float)
        # The first Jacobian derives the closed form, which every later one reuses.
        t0 = float(self.proto["t_start"])
        self.jacobian_source = getattr(self.model.jacobian(self.initial, t0), "source", None)

    def set_parameters(self, values: dict[str, float]) -> None:
        self.model.set_params(values)
        self.model.reset()
        self.initial = np.array(self.model.get_state(), dtype=float)

    def run(self) -> np.ndarray:
        from scipy.integrate import odeint

        p = self.proto
        states, info = odeint(
            self.model.rhs, self.initial, self.grid, Dfun=self.model.jacobian,
            rtol=float(p["rtol"]), atol=float(p["atol"]), full_output=True,
            mxstep=int(p.get("max_steps") or MXSTEP), hmax=float(p.get("max_step") or 0.0))
        if info["message"] != "Integration successful.":
            raise RuntimeError(f"odeint failed: {info['message']}")
        # Each counter is cumulative over the output times.
        self.counters = {name: int(info[key][-1]) for name, key in
                         (("n_steps", "nst"), ("n_rhs_evals", "nfe"), ("n_jac_evals", "nje"))}
        return states

    def config(self) -> dict[str, Any]:
        return {"integrator": "LSODA (scipy.integrate.odeint)",
                "input": ".net, by BNGsim (Model.rhs, Model.jacobian)",
                "jacobian": f"BNGsim's ({self.jacobian_source})",
                **self._config(), **sedml_settings(self.proto, ODEINT_SEDML)}


ENGINES: dict[str, type] = {e.NAME: e for e in (SciPyODE, SciPyBngsimRhsODE)}
# The engine whose equations the harness writes, which it cannot do for every network.
WRITES_EQUATIONS = SciPyODE.NAME


def refusal(pair: str, prep: dict[str, Any]) -> str | None:
    """Why ``pair`` does not apply to a prepared network, or None where it does."""
    if pair != WRITES_EQUATIONS or prep.get("net") is None:
        return None
    why = numpy_rhs.refusal(prep["net"])
    return why and f"the harness does not write this network's equations in NumPy: {why}"
