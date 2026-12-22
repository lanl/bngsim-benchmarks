"""The scan sweeps (``capabilities.pair_scan``): BNGsim and SciPy over a series of
parameter sets, the parameters changed before every solve; which parameters vary, what
each set's result does to the outcome, and what is timed."""

from __future__ import annotations

import json
import time
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from bench import netfile, sweep_report, sweeps
from bench.capabilities import ode, pair_ode, pair_scan, scipy_ode
from test_sweeps_scipy import _corpus

SCANS = {"scipy-scan-net": "scipy", "scipy-bngsim-rhs-scan-net": "scipy_bngsim_rhs"}
RULE = {"version": 1, "sets": 4, "factor": 2.0, "seed": 1}
PROTO = {"t_start": 0.0, "t_end": 4.0, "n_steps": 20, "rtol": 1e-9, "atol": 1e-12,
         "netgen": "generate_network()", "series": RULE}
# A -> B at k, from a0: A(t) = a0 exp(-k t). ``zero`` and ``spare`` change nothing.
DECAY = """begin parameters
    1 k 0.5
    2 a0 10
    3 zero 0
    4 spare 3
    5 kz 2*zero
end parameters
begin species
    1 A() a0
    2 B() 0
end species
begin reactions
    1 1 2 k
    2 2 1 kz
end reactions
begin groups
    1 Atot 1
end groups
"""


def _prepared(tmp_path: Path, text: str = DECAY, **proto):
    """Stands in for ``pair_ode.prepare``: a network that needs no BNG2.pl."""
    def prepare(problem, ctx):
        from bench.capabilities._common import export_sbml

        net = tmp_path / "m.net"
        net.write_text(text, encoding="utf-8")
        sbml, names, name_to_id = export_sbml(net, tmp_path / "m.xml")
        return {"net": net, "sbml": sbml, "species_names": names, "name_to_id": name_to_id,
                "info": {"network": {"species": 2, "reactions": 2}},
                "proto": {**PROTO, **proto}}
    return prepare


def _in_process(fn, budget, workdir, **_):
    """Stands in for ``run_isolated``: the child's work in this process."""
    try:
        trajectory, config = fn(lambda stage: None)
    except Exception as exc:  # noqa: BLE001
        return {"error": f"{type(exc).__name__}: {exc}", "seconds": 0.0}
    return {"trajectory": trajectory, "config": json.loads(json.dumps(config, default=str)),
            "seconds": 0.0}


@pytest.fixture
def run(monkeypatch, tmp_path):
    """Runs a scan sweep's correctness job, then its timing job, on a small network."""
    def go(sweep: str, text: str = DECAY, *, timing: bool = False, isolated=_in_process,
           **proto):
        monkeypatch.setattr(pair_ode, "prepare", _prepared(tmp_path, text, **proto))
        monkeypatch.setattr(pair_scan, "run_isolated", isolated)
        sw = sweeps.SWEEPS[sweep]
        problem = SimpleNamespace(id="m1")
        ctx = {"workdir": str(tmp_path / "work"), "subprocess_timeout": 60,
               "engine_budget_seconds": 60, "results_dir": str(tmp_path / "results")}
        rec = pair_scan.run(SimpleNamespace(kind="correctness"), problem, ctx, sw)
        if not timing:
            return rec
        path = tmp_path / "results" / "c.json"
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps({k: v for k, v in rec.items() if k != "_trajectories"}),
                        encoding="utf-8")
        job = SimpleNamespace(kind="timing", requires="c", definition={"timing": {
            "warmup_rounds": 1, "min_rounds": 2, "max_rounds": 3, "budget_seconds": 5.0}})
        return rec, pair_scan.run(job, problem, ctx, sw)
    return go


# ---------------------------------------------------------------- the sweeps

def test_the_scan_sweeps_are_one_off_studies_beside_the_warm_solve_ones():
    for name, pair in SCANS.items():
        sw, warm = sweeps.SWEEPS[name], sweeps.SWEEPS[name.replace("-scan", "")]
        assert (sw.kind, sw.pair, sw.once) == ("scan", pair, True)
        assert (sw.pair, sw.corpus, sw.arbiters) == (warm.pair, warm.corpus, warm.arbiters)
        assert name not in sweeps.release_names() and name in sweeps.PAIRWISE
        assert sweeps.module(sw) is pair_scan


def test_a_scan_job_names_its_series_and_is_apart_from_the_warm_solves_job(tmp_path):
    root = _corpus(tmp_path)
    for name, pair in SCANS.items():
        _, (c, t) = sweeps.jobs(sweeps.SWEEPS[name], root)
        assert c.id == f"{name}/m1/bngsim-vs-{pair}/auto/correctness"
        assert t.requires == c.id and t.requires_outcomes == ("PASS",)
        for job in (c, t):
            assert job.definition["protocol"]["series"] == sweeps.SCAN_SERIES
            assert job.definition["harness"].startswith(
                f"pair_scan/{pair_scan.HARNESS_VERSION}/pair_ode/")
        assert t.definition["timing"]["ratios"] == [[pair, "bngsim"]]
    _, (c, _) = sweeps.jobs(sweeps.SWEEPS["scipy-net"], root)
    assert "series" not in c.definition["protocol"]
    assert c.definition["harness"].startswith("pair_ode/")


def test_a_scan_asks_for_at_most_100_output_intervals():
    entry = {"protocol": {"netgen": "g", "t_start": 0, "t_end": 1.0, "n_steps": 100000}}
    scan, warm = sweeps.SWEEPS["scipy-scan-net"], sweeps.SWEEPS["scipy-net"]
    assert sweeps._protocol(scan, entry)["n_steps"] == 100
    assert sweeps._protocol(warm, entry)["n_steps"] == 100000
    entry["protocol"]["n_steps"] = 12
    assert sweeps._protocol(scan, entry)["n_steps"] == 12


# ---------------------------------------------------------------- the series

def test_only_a_written_nonzero_parameter_that_changes_something_varies(tmp_path):
    net = tmp_path / "m.net"
    net.write_text(DECAY, encoding="utf-8")
    assert pair_scan.varied(net) == {"k": 0.5, "a0": 10.0}


def test_a_parameter_bngsim_calls_frozen_does_not_vary(monkeypatch, tmp_path):
    import bngsim

    net = tmp_path / "m.net"
    net.write_text(DECAY, encoding="utf-8")
    monkeypatch.setattr(bngsim, "Model", SimpleNamespace(
        from_net=lambda path: SimpleNamespace(frozen_params=["a0"])))
    assert pair_scan.varied(net) == {"k": 0.5}


def test_the_series_is_the_network_as_written_then_draws_within_the_factor():
    written = {"k": 0.5, "a": -10.0}
    sets = pair_scan.series(written, "m1", {**RULE, "sets": 200})
    assert len(sets) == 200 and sets[0] == written
    ratios = np.array([[s[n] / written[n] for n in written] for s in sets[1:]])
    assert ratios.min() >= 0.5 and ratios.max() <= 2.0
    assert ratios.min() < 0.55 and ratios.max() > 1.9  # the whole range is used
    assert not np.allclose(ratios[:, 0], ratios[:, 1])  # each parameter has its own draw


def test_the_series_is_the_same_every_time_and_differs_between_models():
    written = {"k": 0.5}
    first = pair_scan.series(written, "m1", RULE)
    assert first == pair_scan.series(written, "m1", RULE)
    assert first[1:] != pair_scan.series(written, "m2", RULE)[1:]
    assert first[1:] != pair_scan.series(written, "m1", {**RULE, "seed": 2})[1:]
    # The draws themselves: a change of them changes every stored result.
    assert first[1]["k"] == pytest.approx(0.33701677927592, rel=1e-12)


# ---------------------------------------------------------------- the engines

@pytest.mark.parametrize("engine", ["bngsim", "scipy", "scipy_bngsim_rhs"])
def test_an_engine_solves_each_set_from_the_amounts_it_implies(engine, tmp_path):
    net = tmp_path / "m.net"
    net.write_text(DECAY, encoding="utf-8")
    prep = {"net": net, "proto": {**PROTO, "vary": ["k", "a0"]}}
    e = pair_scan._builders(prep, engine if engine != "bngsim" else "scipy", tmp_path, 60)[
        engine]()
    t = np.linspace(0, 4, 21)
    for k, a0 in ((0.5, 10.0), (1.0, 7.0), (0.25, 20.0), (0.5, 10.0)):
        e.set_parameters({"k": k, "a0": a0})
        np.testing.assert_allclose(e.trajectory(e.run())[:, 0], a0 * np.exp(-k * t), atol=5e-7)


def test_a_solve_past_its_time_limit_is_a_timeout_for_either_kind_of_engine(tmp_path):
    from bench.capabilities._common import budget_expired

    class Slow:
        def run(self):
            while True:
                time.sleep(0.001)

    with pytest.raises(TimeoutError) as err:
        pair_scan._limited(Slow(), 0.05)
    assert budget_expired(f"TimeoutError: {err.value}")
    # A solve in time turns the alarm off again: nothing rings later.
    assert pair_scan._limited(SimpleNamespace(run=lambda: "done"), 60.0) == "done"
    assert pair_scan.signal.getitimer(pair_scan.signal.ITIMER_REAL) == (0.0, 0.0)

    import bngsim

    e = pair_scan.BngsimScan.__new__(pair_scan.BngsimScan)

    def run(timeout):
        raise bngsim.SimulationTimeout("limit")

    e.run = run
    with pytest.raises(TimeoutError) as err:
        pair_scan._limited(e, 0.05)
    assert budget_expired(f"TimeoutError: {err.value}")


# ---------------------------------------------------------------- the outcome

class _Judge:
    """Two trajectories agree where they are equal; the score is how far apart."""

    @staticmethod
    def verdict(a, b):
        off = float(np.abs(a - b).max())
        return {"passed": off == 0, "species_check": {"worst": {"score": off}}}


def _judged(bn, ref):
    """``judge_series`` on one number a set; None is a set not solved."""
    def side(values, name):
        return (np.array([[[0.0 if v is None else v]] for v in values]),
                [f"{name} {k}" if v is None else None for k, v in enumerate(values)])
    (a, ea), (b, eb) = side(bn, "bn"), side(ref, "ref")
    return pair_scan.judge_series(_Judge, a, b, ea, eb)


@pytest.mark.parametrize("bn, ref, outcome", [
    ([1, 2, 3], [1, 2, 3], "PASS"),
    ([1, 2, 3], [1, 5, 3], "DIFF"),
    ([1, None, 3], [1, None, 3], "PASS"),            # neither solved it: no evidence
    ([1, 2, 3], [1, None, 3], "REFERENCE_FAILED"),
    ([1, None, 3], [1, 2, 3], "EXCEPTION"),
    ([1, None, 3], [1, 2, 9], "EXCEPTION"),          # BNGsim's failure comes first
    ([1, 2, 3], [None, 2, 9], "DIFF"),               # then a disagreement
    ([None, None], [None, None], "BAD_TEST"),
    ([None, 1], [None, None], "REFERENCE_FAILED"),
])
def test_each_sets_result_and_the_models_outcome(bn, ref, outcome):
    found = _judged(bn, ref)
    assert pair_scan.pair_outcome(found["bngsim_error"], found["other_error"], found["passed"],
                                  refused=pair_scan.bngsim_refused) == outcome


def test_the_worst_set_leads_and_a_differing_one_before_any_that_agrees():
    found = _judged([1, 2, 3, None], [1, 4, 9, None])
    assert found["order"] == [2, 1, 0] and found["differ"] == [2, 1]
    assert found["solved"] == [0, 1, 2] and found["unsolved"] == [3]


# ---------------------------------------------------------------- the jobs

@pytest.mark.parametrize("sweep", SCANS)
def test_a_scan_compares_every_set_then_times_a_pass_over_them(run, sweep):
    pair = SCANS[sweep]
    c, t = run(sweep, timing=True)
    s = c["measurements"]["series"]
    assert c["outcome"] == "PASS", c
    assert s["parameters"] == ["k", "a0"] and s["solved"] == [0, 1, 2, 3]
    assert c["verdicts"][pair]["sets_compared"] == 4 and c["verdicts"][pair]["passed"]
    stored = c["_trajectories"]
    assert list(stored["parameter_names"]) == ["k", "a0"]
    np.testing.assert_array_equal(stored["parameter_values"][0], [0.5, 10.0])
    assert stored["parameter_values"].shape == (4, 2) and "bngsim" not in stored

    m = t["measurements"]
    assert t["outcome"] == "PASS", t
    assert m["series"]["timed"] == [0, 1, 2, 3] and m["solves_per_pass"] == 4
    for name in ("bngsim", pair):
        assert m["times_per_solve"][name]["median_seconds"] == pytest.approx(
            m["times"][name]["median_seconds"] / 4)
        assert m["first_solve"][name]["seconds"] > 0
        assert m["presim"][name]["total_seconds"] > 0
    assert {r["passed"] for r in m["reproducibility"].values()} == {True}


def test_a_network_with_no_parameter_to_vary_is_not_applicable(run):
    def never(*a, **k):
        raise AssertionError("no engine runs")

    rec = run("scipy-scan-net", DECAY.replace("k 0.5", "k 0").replace("a0 10", "a0 0"),
              isolated=never)
    assert rec["outcome"] == "NOT_APPLICABLE"
    assert "no parameter to vary" in rec["not_applicable"]["scipy"]


def test_a_set_one_engine_fails_at_costs_that_set_and_names_it(run, monkeypatch):
    solve = scipy_ode.SciPyODE.run

    def fails_at_the_second(self):
        self.calls = getattr(self, "calls", 0) + 1
        if self.calls == 2:
            raise RuntimeError("solve_ivp failed: no")
        return solve(self)

    monkeypatch.setattr(scipy_ode.SciPyODE, "run", fails_at_the_second)
    rec = run("scipy-scan-net")
    s = rec["measurements"]["series"]
    assert rec["outcome"] == "REFERENCE_FAILED"
    assert s["bngsim_alone"] == [1] and s["solved"] == [0, 2, 3]
    assert rec["scipy_error"].endswith("(parameter set 1)")
    assert s["errors"]["scipy"] == {"1": rec["scipy_error"]}


def test_a_bngsim_answer_that_is_not_finite_is_its_failure_at_that_set(run, monkeypatch):
    states, calls = pair_scan.BngsimScan.trajectory, []

    def trajectory(result):
        calls.append(1)
        return states(result) * (np.nan if len(calls) == 3 else 1.0)

    monkeypatch.setattr(pair_scan.BngsimScan, "trajectory", staticmethod(trajectory))
    rec = run("scipy-scan-net")
    assert rec["outcome"] == "EXCEPTION"
    assert "not finite numbers (parameter set 2)" in rec["bngsim_error"]
    assert rec["measurements"]["series"]["other_alone"] == [2]


def test_a_set_neither_engine_solves_is_counted_and_not_timed(run, monkeypatch):
    seen: dict[int, int] = {}

    def failing(cls):
        solve = cls.set_parameters

        def set_parameters(self, values):
            seen.setdefault(id(values), len(seen))
            solve(self, values)
            if abs(values["k"] - bad) < 1e-12:
                raise RuntimeError("no solution")
        monkeypatch.setattr(cls, "set_parameters", set_parameters)

    bad = pair_scan.series({"k": 0.5, "a0": 10.0}, "m1", RULE)[2]["k"]
    failing(pair_scan.BngsimScan), failing(scipy_ode.SciPyODE)
    c, t = run("scipy-scan-net", timing=True)
    assert c["outcome"] == "PASS" and c["measurements"]["series"]["unsolved"] == [2]
    assert t["measurements"]["series"]["timed"] == [0, 1, 3]
    assert t["measurements"]["solves_per_pass"] == 3


def test_an_engine_that_fails_outright_fails_at_every_set(run, monkeypatch):
    def broken(self, net, proto):
        raise RuntimeError("cannot load")

    monkeypatch.setattr(pair_scan.BngsimScan, "__init__", broken)
    rec = run("scipy-scan-net")
    assert rec["outcome"] == "EXCEPTION" and "cannot load" in rec["bngsim_error"]
    assert "verdicts" not in rec and "scipy_error" not in rec


def _wrong_from(monkeypatch, wrong):
    """SciPy's answers doubled at the sets ``wrong`` (by their value of ``k``)."""
    sets = pair_scan.series({"k": 0.5, "a0": 10.0}, "m1", RULE)
    solve, take = scipy_ode.SciPyODE.run, scipy_ode.SciPyODE.set_parameters

    def set_parameters(self, values):
        self.off = any(values == sets[k] for k in wrong)
        take(self, values)

    monkeypatch.setattr(scipy_ode.SciPyODE, "set_parameters", set_parameters)
    monkeypatch.setattr(scipy_ode.SciPyODE, "run",
                        lambda self: solve(self) * (2 if getattr(self, "off", False) else 1))
    return sets


def test_a_disagreement_is_arbitrated_on_the_network_with_that_sets_values(run, monkeypatch):
    sets = _wrong_from(monkeypatch, [3])
    asked = []

    def arbitrate(at, bn, ref, sweep, isolated, workdir, timeout, judge):
        asked.append(netfile.structure(at["net"].read_text()).primary())
        assert "series" not in at["proto"] and "vary" not in at["proto"]
        assert at["sbml"].exists()
        return {"status": "unattributed", "checks": []}, {}

    monkeypatch.setattr(pair_ode, "arbitrate", arbitrate)
    rec = run("scipy-scan-net")
    assert rec["outcome"] == "DIFF"
    assert rec["verdicts"]["scipy"]["parameter_set"] == 3
    assert rec["attribution"]["parameter_set"] == 3
    (at,) = asked
    assert (at["k"], at["a0"]) == (sets[3]["k"], sets[3]["a0"]) and at["spare"] == 3.0
    np.testing.assert_allclose(rec["_trajectories"]["scipy"],
                               2 * rec["_trajectories"]["bngsim"], atol=1e-5)


@pytest.mark.parametrize("refuted, outcome", [
    ([True, True], "REFERENCE_FAILED"),  # at every set where the two differ
    ([True, False], "DIFF"), ([False], "DIFF")])
def test_a_disagreement_is_the_other_engines_only_where_every_set_says_so(
        run, monkeypatch, refuted, outcome):
    _wrong_from(monkeypatch, [1, 3])
    monkeypatch.setattr(pair_ode, "arbitrate", lambda *a: ({"status": "x"}, {}))
    answers, sets = iter(refuted), []

    def refute(verdicts, pair, bn, ref, extra, info, attribution, at):
        sets.append(attribution["parameter_set"])
        return next(answers)

    monkeypatch.setattr(pair_ode, "refute_pair", refute)
    rec = run("scipy-scan-net")
    assert rec["outcome"] == outcome and len(sets) == len(refuted)
    # The row shows the last set asked: the one that decided it.
    assert rec["verdicts"]["scipy"]["parameter_set"] == sets[-1]
    assert rec["verdicts"]["scipy"]["sets_differing"] == 2


# ---------------------------------------------------------------- the timed pass

def test_a_pass_over_a_slow_model_is_of_its_first_sets():
    solved = [0, 1, 3, 4, 5, 6]
    fast = {"bngsim": [0.1] * 7, "scipy": [0.5] * 7}
    assert pair_scan.timed_sets(solved, fast) == solved
    slow = {"bngsim": [0.1] * 7, "scipy": [5.0] * 7}
    assert pair_scan.timed_sets(solved, slow) == [0, 1, 3, 4]  # 20 s of the slower engine
    slower = {"bngsim": [0.1] * 7, "scipy": [40.0] * 7}
    assert pair_scan.timed_sets(solved, slower) == [0, 1, 3]   # and never fewer than 3


def test_a_pass_keeps_every_solves_species_and_checks_them(tmp_path):
    """BNGsim's species may be a buffer its next solve overwrites; a SciPy solve that is
    not finite is refused where the pass is checked."""
    e = pair_scan.BngsimScan.__new__(pair_scan.BngsimScan)
    buffer = np.zeros((21, 2))

    def set_parameters(values):
        buffer[:] = values["k"]

    e.set_parameters, e.run = set_parameters, lambda: SimpleNamespace(species=buffer)
    states = pair_scan.one_pass(e, [{"k": 1.0}, {"k": 2.0}])
    assert [s[0, 0] for s in states] == [1.0, 2.0]
    kept = pair_scan._kept(e, states)
    assert kept.shape == (pair_scan.KEPT_ROWS, 4)

    class Bad(scipy_ode._SciPy):
        def __init__(self):
            pass

    with pytest.raises(RuntimeError, match="not finite"):
        pair_scan._kept(Bad(), [np.full((21, 2), np.nan)])


# ---------------------------------------------------------------- the reports

def test_a_scans_row_is_per_solve():
    sw = sweeps.SWEEPS["scipy-scan-net"]
    assert "parameters changed" in sweep_report.ratio_label(sw, "other", "bngsim")
    per = {"median_seconds": 0.5, "ci_low": 0.4, "ci_high": 0.6}
    trec = {"measurements": {
        "times": {"scipy": {"median_seconds": 10.0}}, "times_per_solve": {"scipy": per},
        "first_solve": {"scipy": {"seconds": 0.7}}}}
    cells = sweep_report.engine_cells(trec, "scipy", "other", False)
    assert cells["other_solve_s"] == 0.5 and cells["other_first_solve_s"] == 0.7
    assert cells["other_solve_ci_low"] == 0.4


def test_the_current_rule_reads_a_scans_errors_as_the_job_did():
    sw = sweeps.SWEEPS["scipy-scan-net"]
    for error, outcome in (("RuntimeError: x (parameter set 3)", "EXCEPTION"),
                           ("TimeoutError: TIMEOUT: y (parameter set 3)", "TIMEOUT")):
        assert sweep_report.outcome_now(sw, {"bngsim_error": error}) == outcome
    assert sweep_report.outcome_now(sw, {"scipy_error": "x"}) is None


def test_the_suites_bngsim_solve_is_as_it_was(tmp_path):
    """``BngsimODE.run`` takes further options for a scan and passes none itself."""
    seen = {}
    e = ode.BngsimODE.__new__(ode.BngsimODE)
    e.proto, e.atol = PROTO, 1e-12
    e.sim = type("Sim", (), {"run": lambda self, **kw: seen.update(kw)})()
    e.run()
    assert "timeout" not in seen and seen["n_points"] == 21
