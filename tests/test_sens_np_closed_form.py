"""Tests of the N_p sweep (bench.capabilities.sens_np, issue #67) against a closed form,
apart from tests/test_sens_np.py.

The problem here has a closed-form solution, so the gradient the sweep's rows compute
has an oracle that goes through none of the code under test:

    dA/dt = k0 * dose - k1 * A,  A(0) = 1
    A(t)  = a + (1 - a) * exp(-k1 * t),  a = k0 * dose / k1
    y(t)  = scale * A(t) + k3        (obs_A; ``scale`` is the condition's own
                                      observableParameter1_obs_A)

Three conditions (dose and scale differ in each), of which the arm samples two that are
NOT the first two of the table, and N_p = 2 of 4 parameters: the small problem of
tests/test_sens_np.py samples every condition it has, so nothing there tells a sampled
condition's rows, overrides or ExpData from another's.
"""
from __future__ import annotations

import copy
import hashlib
import math
from pathlib import Path

import numpy as np
import pytest
import yaml

from bench import specs
from bench.capabilities import sens_np, sens_sbml

SBML = """<?xml version="1.0" encoding="UTF-8"?>
<sbml xmlns="http://www.sbml.org/sbml/level2/version4" level="2" version="4">
  <model id="decay">
    <listOfCompartments>
      <compartment id="cell" size="1"/>
    </listOfCompartments>
    <listOfSpecies>
      <species id="A" compartment="cell" initialConcentration="1"/>
      <species id="B" compartment="cell" initialConcentration="0"/>
      <species id="C" compartment="cell" initialConcentration="0"/>
    </listOfSpecies>
    <listOfParameters>
      <parameter id="k0" value="1"/>
      <parameter id="k1" value="1"/>
      <parameter id="k2" value="1"/>
      <parameter id="k3" value="1"/>
      <parameter id="dose" value="1"/>
    </listOfParameters>
    <listOfReactions>
      <reaction id="r0" reversible="false">
        <listOfProducts><speciesReference species="A"/></listOfProducts>
        <kineticLaw><math xmlns="http://www.w3.org/1998/Math/MathML">
          <apply><times/><ci>cell</ci><ci>k0</ci><ci>dose</ci></apply>
        </math></kineticLaw>
      </reaction>
      <reaction id="r1" reversible="false">
        <listOfReactants><speciesReference species="A"/></listOfReactants>
        <listOfProducts><speciesReference species="B"/></listOfProducts>
        <kineticLaw><math xmlns="http://www.w3.org/1998/Math/MathML">
          <apply><times/><ci>cell</ci><ci>k1</ci><ci>A</ci></apply>
        </math></kineticLaw>
      </reaction>
      <reaction id="r2" reversible="false">
        <listOfReactants><speciesReference species="B"/></listOfReactants>
        <listOfProducts><speciesReference species="C"/></listOfProducts>
        <kineticLaw><math xmlns="http://www.w3.org/1998/Math/MathML">
          <apply><times/><ci>cell</ci><ci>k2</ci><ci>B</ci></apply>
        </math></kineticLaw>
      </reaction>
      <reaction id="r3" reversible="false">
        <listOfReactants><speciesReference species="C"/></listOfReactants>
        <kineticLaw><math xmlns="http://www.w3.org/1998/Math/MathML">
          <apply><times/><ci>cell</ci><ci>k3</ci><ci>C</ci></apply>
        </math></kineticLaw>
      </reaction>
    </listOfReactions>
  </model>
</sbml>
"""
# Nominal values (linear scale), and each condition's (dose, scale of obs_A).
K = {"k0": 0.5, "k1": 2.0, "k2": 0.7, "k3": 0.3}
COND = {"low": (1.0, 5.0), "mid": (2.0, 2.0), "high": (3.0, 3.0)}
TABLES = {
    # k0 and k1 on a log10 scale (as every Froehlich parameter is), k2 and k3 linear.
    "parameters": "parameterId\tparameterScale\tlowerBound\tupperBound\tnominalValue\testimate\n"
                  "k0\tlog10\t0.01\t100\t0.5\t1\nk1\tlog10\t0.01\t100\t2\t1\n"
                  "k2\tlin\t0.01\t100\t0.7\t1\nk3\tlin\t0.01\t100\t0.3\t1\n",
    "conditions": "conditionId\tdose\nlow\t1\nmid\t2\nhigh\t3\n",
    # One measurement a condition, at its steady state, as Froehlich's are.
    "measurements": "observableId\tsimulationConditionId\tmeasurement\ttime\t"
                    "observableParameters\tnoiseParameters\n"
                    "obs_A\tlow\t1.5\tinf\t5\t0.1\n"
                    "obs_A\tmid\t1.3\tinf\t2\t0.1\n"
                    "obs_A\thigh\t2.5\tinf\t3\t0.1\n",
    "observables": "observableId\tobservableFormula\tnoiseFormula\tobservableTransformation\t"
                   "noiseDistribution\n"
                   "obs_A\tobservableParameter1_obs_A * A + k3\tnoiseParameter1_obs_A\tlin\t"
                   "normal\n",
}
# The same problem with obs_A log-transformed and Laplace-distributed: the other branch
# of the likelihood, which no measurement of Froehlich's or of that small problem takes.
TABLES_LOG_LAPLACE = {**TABLES, "observables": TABLES["observables"].replace(
    "\tlin\tnormal\n", "\tlog\tlaplace\n")}
assert TABLES_LOG_LAPLACE["observables"] != TABLES["observables"]
SEED = 106
# What sens_sbml.sampled's documented rule (the first k ranked by sha256 of
# "<seed>:<name>", kept in the list's own order) gives for seed 106, worked out apart
# from the harness: the conditions skip the table's first, and the two parameters are
# k1 (log10 scale, in the exponent) and k3 (read by the observable formula itself).
SAMPLED_CONDITIONS = ["mid", "high"]
SUBSETS = {2: ["k1", "k3"], 4: ["k0", "k1", "k2", "k3"]}
GRID = [10.0 ** (-1.0 + i / 2.0) for i in range(5)]  # 0.1 .. 10, two points a decade
ATOL = 1e-12
SPEC = {
    "id": "decay_closed_form",
    "layer": "core",
    "title": "Test problem: one decaying species with a closed form",
    "source": {"repo": "owner/models", "commit": "a" * 40,
               "path": "Benchmark-Models/R/model.xml", "sha256": "b" * 64, "format": "sbml"},
    "petab": {role: {"path": f"Benchmark-Models/R/{role}.tsv", "sha256": "c" * 64}
              for role in TABLES},
    "publications": [{"citation": "Author A (2000). A toy. J Toys 1:1.", "doi": "10.0/toy"}],
    "verification": {"kind": "author_file", "evidence": "a test problem"},
    "capabilities": ["sens"],
    "protocol": {"sens": {
        "rtol": 1e-10, "atol": ATOL, "parameters": ["k0", "k1", "k2", "k3"],
        "np_sweep": {"seed": SEED, "points": [2, 4],
                     "course": {"conditions": 2,
                                "times": {"first": 0.1, "last": 10.0, "per_decade": 2}}}}},
    "size": {"species": 3, "reactions": 4, "conditions": 3, "steady_state_conditions": 3},
}


def build_problem(root: Path, tables: dict[str, str] = TABLES
                  ) -> tuple[specs.Problem, dict[str, Path]]:
    """The test problem's spec and files under ``root``."""
    d = Path(root) / "decay"
    d.mkdir(parents=True, exist_ok=True)
    files = {"sbml": d / "model.xml"}
    files["sbml"].write_text(SBML, encoding="utf-8")
    for role, text in tables.items():
        files[role] = d / f"{role}.tsv"
        files[role].write_text(text, encoding="utf-8")
    pdir = Path(root) / "problems"
    pdir.mkdir(parents=True, exist_ok=True)
    path = pdir / "decay_closed_form.yaml"
    path.write_text(yaml.safe_dump(copy.deepcopy(SPEC), sort_keys=False), encoding="utf-8")
    return specs.load(path), files


@pytest.fixture
def decay(tmp_path, monkeypatch):
    problem, files = build_problem(tmp_path)
    monkeypatch.setattr(sens_sbml, "_fetch_petab", lambda *_: files)
    return problem


@pytest.fixture
def decay_log_laplace(tmp_path, monkeypatch):
    problem, files = build_problem(tmp_path, TABLES_LOG_LAPLACE)
    monkeypatch.setattr(sens_sbml, "_fetch_petab", lambda *_: files)
    return problem


# --------------------------------------------------------------------------- #
# The oracle: closed form, by hand
# --------------------------------------------------------------------------- #
def exact_course(dose: float, names: list[str]) -> tuple[np.ndarray, np.ndarray]:
    """A(t) on GRID and dA/dp for ``names`` (linear scale), from the closed form."""
    k0, k1 = K["k0"], K["k1"]
    a = k0 * dose / k1
    t = np.array(GRID)
    e = np.exp(-k1 * t)
    d = {"k0": (dose / k1) * (1.0 - e),
         "k1": -(a / k1) * (1.0 - e) - (1.0 - a) * t * e,
         "k2": np.zeros_like(t), "k3": np.zeros_like(t)}
    da = np.stack([d[p] for p in names], axis=1) if names else np.zeros((t.size, 0))
    return a + (1.0 - a) * e, da


def closed_form(conditions: list[str], names: list[str], kind: str = "lin-normal"
                ) -> tuple[float, np.ndarray, dict[str, float]]:
    """The D7 objective on obs_A at ``conditions`` and its gradient over ``names``: data
    m = 0.9 y, sigma 10% of the condition's peak (held fixed), with dy/dp = scale dA/dp
    (+ 1 for k3).

    ``lin-normal``: sigma from the peak of |y|;
        llh = sum -1/2 log(2 pi sigma^2) - 1/2 ((y - m) / sigma)^2,
        dllh/dp = sum -(y - m) / sigma^2 * dy/dp.
    ``log-laplace`` (PEtab's, the Jacobian term of the log included): sigma from the peak
    of |log y|; the residual log y - log m = -log 0.9 is positive at every point, so
        llh = sum -log(2 sigma m) - (log y - log m) / sigma,
        dllh/dp = sum -1 / (sigma y) * dy/dp."""
    llh, grad, sigmas = 0.0, np.zeros(len(names)), {}
    for c in conditions:
        dose, scale = COND[c]
        a_t, da = exact_course(dose, names)
        y = scale * a_t + K["k3"]
        m = 0.9 * y
        dy = scale * da
        if "k3" in names:
            dy[:, names.index("k3")] += 1.0
        if kind == "lin-normal":
            sigma = max(0.1 * float(np.max(np.abs(y))), 100.0 * ATOL)
            llh += float(np.sum(-0.5 * np.log(2.0 * math.pi * sigma ** 2)
                                - 0.5 * ((y - m) / sigma) ** 2))
            grad += -((y - m) / sigma ** 2) @ dy
        else:
            sigma = max(0.1 * float(np.max(np.abs(np.log(y)))), 100.0 * ATOL)
            llh += float(np.sum(-np.log(2.0 * sigma * m) - (np.log(y) - np.log(m)) / sigma))
            grad += -(1.0 / (sigma * y)) @ dy
        sigmas[c] = sigma
    return llh, grad, sigmas


def test_the_test_problems_samples_are_the_documented_rules():
    """The literals above, re-derived here with hashlib alone (not sens_sbml.sampled)."""
    def first(names, k):
        rank = sorted(names, key=lambda n: hashlib.sha256(f"{SEED}:{n}".encode()).hexdigest())
        return [n for n in names if n in set(rank[:k])]
    assert first(["low", "mid", "high"], 2) == SAMPLED_CONDITIONS
    assert first(["k0", "k1", "k2", "k3"], 2) == SUBSETS[2]


# --------------------------------------------------------------------------- #
# The arm, where the sample is not the table's first conditions (no simulator)
# --------------------------------------------------------------------------- #
def test_the_arm_keeps_each_sampled_conditions_own_rows_and_values(decay, tmp_path):
    prep = sens_sbml.prepare(decay, {"workdir": str(tmp_path)})
    arm = sens_np.course_arm(prep, decay, 2)
    conds = arm["petab"].conditions
    assert [c.id for c in conds] == SAMPLED_CONDITIONS
    assert arm["picked"] == [1, 2] and arm["n_all_conditions"] == 3
    assert [c.parameters["dose"] for c in conds] == [2.0, 3.0]
    assert arm["params"] == SUBSETS[2]
    assert arm["values"].tolist() == [K["k1"], K["k3"]]
    np.testing.assert_allclose(arm["grid"], GRID, rtol=1e-14)
    rows = arm["petab"].rows
    assert len(rows) == 2 * len(GRID) and arm["rows_of"] == [list(range(5)), list(range(5, 10))]
    # Each synthetic row has its own condition's override: 2 at mid, 3 at high (low's is 5).
    assert [r.observable_parameters for r in rows] == [[2.0]] * 5 + [[3.0]] * 5
    assert [r.condition for r in rows] == [0] * 5 + [1] * 5
    assert [r.time_index for r in rows] == list(range(5)) * 2
    # ... and the output model reads it: at A = 1, y = scale * 1 + k3.
    ones = [np.ones((5, 3)), np.ones((5, 3))]
    y = arm["plain_output_model"].evaluate(ones, [np.zeros((5, 3, 0))] * 2)["y"]
    np.testing.assert_allclose(y, [2.3] * 5 + [3.3] * 5, rtol=1e-14)


class _ExactEngine:
    """Stands in for sens_sbml.BngsimPetab: the closed-form states and sensitivities of
    the condition it is given (A exact; B and C, which obs_A does not read, zero)."""

    def __init__(self, prep, *, sensitivity_method=None):
        self.prep = prep
        self.params = list(prep["params"]) if sensitivity_method else []

    def _condition(self, cond):
        return cond

    def tensor(self, cond):
        a_t, da = exact_course(cond.parameters["dose"], self.params)
        x = np.zeros((len(GRID), 3))
        s = np.zeros((len(GRID), 3, len(self.params)))
        x[:, 0], s[:, 0, :] = a_t, da
        return x, s


@pytest.mark.parametrize("kind, n_p", [("lin-normal", 2), ("lin-normal", 4),
                                       ("log-laplace", 2), ("log-laplace", 4)])
def test_bngsims_row_on_exact_states_gives_the_closed_form_gradient(request, tmp_path,
                                                                     monkeypatch, kind, n_p):
    """The harness's side of ``bngsim_gradient`` (the arm, the objective, the output step
    and the likelihood), given exact states in place of BNGsim's: the closed-form
    log-likelihood and gradient. Tolerance 1e-12: both sides are a few dozen floating-point
    operations on the same formula, with no solver between them."""
    decay = request.getfixturevalue("decay" if kind == "lin-normal" else "decay_log_laplace")
    monkeypatch.setattr(sens_sbml, "BngsimPetab", _ExactEngine)
    prep = sens_sbml.prepare(decay, {"workdir": str(tmp_path)})
    arm = sens_np.course_arm(prep, decay, n_p)
    # The objective as sens_np.run fills it: from a plain run's nominal observables.
    plain = _ExactEngine(arm)
    X, S = zip(*(plain.tensor(c) for c in arm["petab"].conditions))
    kept = sens_np.fill_objective(arm, arm["plain_output_model"].evaluate(list(X), list(S))["y"])
    row = sens_np.BngsimRow(arm, "staggered")
    state = row.start()
    for k in range(len(arm["petab"].conditions)):
        row.condition(state, k)
    grad, llh = row.finish(state)

    want_llh, want_grad, want_sigma = closed_form(SAMPLED_CONDITIONS, SUBSETS[n_p], kind)
    assert arm["params"] == SUBSETS[n_p]
    assert kept["sigma"] == pytest.approx({f"{c}/obs_A": s for c, s in want_sigma.items()},
                                          rel=1e-12)
    assert llh == pytest.approx(want_llh, rel=1e-12)
    np.testing.assert_allclose(grad, want_grad, rtol=1e-12, atol=1e-12 * np.abs(want_grad).max())
    # The oracle is not degenerate: every component but k2's (which A never reads) is
    # far from zero, and the two conditions do not cancel.
    assert all(abs(g) > 1e-2 for p, g in zip(SUBSETS[n_p], want_grad) if p != "k2")


# --------------------------------------------------------------------------- #
# The statistic and the crossover, on numbers worked by hand
# --------------------------------------------------------------------------- #
def test_the_statistic_is_the_sum_of_medians_not_the_median_of_sums():
    # Per-condition medians 2 and 2: their sum is 4. The rounds' sums are 10, 4, 10
    # (median 10), so the two statistics cannot be mistaken for each other here.
    a = np.array([[1.0, 9.0], [2.0, 2.0], [9.0, 1.0]])
    assert sens_np.sum_of_medians({"a": a})["a"]["seconds"] == 4.0


def test_the_interval_resamples_whole_rounds_not_each_condition_apart():
    # Two rounds, [1, 30] and [3, 10]. A resample of whole rounds is one of
    # (r1, r1), (r1, r2), (r2, r1), (r2, r2), each with probability 1/4, with sums of
    # per-condition medians 31, 22, 22, 13: the 2.5% and 97.5% quantiles of any large
    # number of draws are 13 and 31. Resampling each condition apart would also reach
    # 1 + 10 = 11 and 3 + 30 = 33 (probability 1/16 each), and give [11, 33].
    a = np.array([[1.0, 30.0], [3.0, 10.0]])
    got = sens_np.sum_of_medians({"a": a, "b": a[::-1]})
    assert got["a"]["seconds"] == 22.0 and got["a"]["rounds"] == 2
    assert (got["a"]["ci_low"], got["a"]["ci_high"]) == (13.0, 31.0)
    # The same rounds in another order: the same statistic and interval.
    assert (got["b"]["seconds"], got["b"]["ci_low"], got["b"]["ci_high"]) == (22.0, 13.0, 31.0)


def test_the_crossover_of_two_power_laws_is_where_they_meet():
    # adjoint 20 N^0.25, forward 0.2 N: equal at N = 100^(1/0.75) = 464.16, between the
    # measured 300 and 1000. Both are straight lines in log-log, so interpolating log
    # cost against log N_p is exact there (interpolating N_p itself gives 471).
    points = [(n, 20.0 * n ** 0.25, 0.2 * n) for n in (4088, 10, 300, 30, 1000, 100)]
    c = sens_np.crossover(points)
    assert c["between"] == [300, 1000]
    assert c["n_p"] == pytest.approx(100.0 ** (1.0 / 0.75), rel=1e-12)
    # A point where the adjoint did not run is skipped, not read as free: the bracket
    # is then the measured points around it.
    holed = [(n, None if n == 1000 else a, b) for n, a, b in points]
    c = sens_np.crossover(holed)
    assert c["between"] == [300, 4088]
    assert c["n_p"] == pytest.approx(100.0 ** (1.0 / 0.75), rel=1e-12)
    # The curves meet beyond the last measured point: no crossover is reported.
    assert sens_np.crossover([p for p in points if p[0] <= 300])["n_p"] is None


# --------------------------------------------------------------------------- #
# Integration: the four rows against the closed form
# --------------------------------------------------------------------------- #
@pytest.mark.integration
@pytest.mark.parametrize("kind, n_p", [("lin-normal", 2), ("lin-normal", 4), ("log-laplace", 2)])
def test_the_four_rows_equal_the_closed_form_gradient(request, tmp_path, kind, n_p):
    """Each row's gradient, as the job records it (linear scale), is the closed form's,
    at two sampled conditions that are not the table's first two.

    Tolerances. The solves run at rtol 1e-10 and the residual is a tenth of the
    observable, so a forward row's gradient is good to some 1e-8 of its largest
    component: 1e-6 leaves a factor of 100. AMICI's adjoint also integrates quadratures
    at AMICI's own default tolerances, not the protocol's: 1e-5 for that row. A wrong
    condition, override, parameter scale or sign is off by order one."""
    pytest.importorskip("bngsim")
    pytest.importorskip("amici.sim.sundials")
    decay = request.getfixturevalue("decay" if kind == "lin-normal" else "decay_log_laplace")
    job = next(j for j in sens_np.jobs(decay) if j.setting == f"course-np={n_p}")
    rec = sens_np.run(job, decay, {"workdir": str(tmp_path), "engine_budget_seconds": 600})
    assert rec["outcome"] == "PASS", {k: v for k, v in rec.items() if k != "measurements"}
    assert not [k for k in rec if k.endswith("_error")]
    m = rec["measurements"]
    sweep = m["sweep"]
    want_llh, want_grad, want_sigma = closed_form(SAMPLED_CONDITIONS, SUBSETS[n_p], kind)
    assert sweep["conditions"] == SAMPLED_CONDITIONS and sweep["of_conditions"] == 3
    assert m["parameters"]["names"] == SUBSETS[n_p]
    np.testing.assert_allclose(sweep["times"], GRID, rtol=1e-14)
    assert sweep["objective"]["sigma"] == pytest.approx(
        {f"{c}/obs_A": s for c, s in want_sigma.items()}, rel=1e-8)
    assert set(sweep["gradients"]) == set(sens_np.ROWS)
    scale = np.array([K[p] for p in SUBSETS[n_p]])
    peak = float(np.max(np.abs(want_grad * scale)))
    for name in sens_np.ROWS:
        got = np.array(sweep["gradients"][name])
        tol = 1e-5 if name == "amici_adjoint" else 1e-6
        worst = float(np.max(np.abs((got - want_grad) * scale)))
        assert worst <= tol * peak, (name, got.tolist(), want_grad.tolist())
        assert sweep["llh"][name] == pytest.approx(want_llh, rel=1e-6, abs=1e-6), name
    # The reported time is the sum over the two conditions of per-condition medians,
    # recomputed here from the recorded per-condition seconds of the measured rounds.
    skip = 1 + m["repetitions"]["warmup_rounds"]
    for name in sens_np.ROWS:
        per = np.array(sweep["per_condition_seconds"][name])
        assert per.shape == (skip + m["repetitions"]["rounds"], 2)
        assert sweep["sum_of_condition_medians"][name]["seconds"] == pytest.approx(
            float(np.median(per[skip:], axis=0).sum()), rel=1e-12)
        assert sweep["whole_problem_seconds"][name] == pytest.approx(
            1.5 * sweep["sum_of_condition_medians"][name]["seconds"], rel=1e-12)
