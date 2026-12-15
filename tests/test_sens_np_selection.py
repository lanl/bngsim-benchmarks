"""Tests of the N_p sweep's job selection and report (issue #67), apart from
tests/test_sens_np.py: the opt-in points through ``bench submit`` and its task files,
the crossover gather reports from stored results, the AMICI solver settings a point's
key must hold, and the arm's condition limit. Each oracle is stated at its test and
does not come from the code it checks."""
from __future__ import annotations

import datetime
import math
from argparse import Namespace
from pathlib import Path
from types import SimpleNamespace

import pytest

from bench import cli, gather, jobs as jobs_mod, results, slurm, specs
from bench.capabilities import sens_np, sens_sbml

REPO = Path(__file__).resolve().parents[1]
FROEHLICH = REPO / "problems" / "core" / "pan_cancer_drug_response_froehlich2018.yaml"
PROBLEM = "pan_cancer_drug_response_froehlich2018"
# The ids spelled out, as `bench list` prints them.
CORRECTNESS = f"sens/{PROBLEM}/bngsim-vs-amici-fd_roadrunner/auto/correctness"
AUTO_TIMING = f"sens/{PROBLEM}/bngsim-vs-amici-fd_roadrunner/auto/timing"
POINT = f"sens/{PROBLEM}/bngsim-vs-amici/course-np={{}}/timing"
# A made-up environment: the tests need one that is equal or unequal, not a real one.
HERE = {"correctness": {"build": "a"}, "timing": {"build": "a", "node_type": "n1"}}


def _edited(tmp_path, edit):
    import yaml

    data = yaml.safe_load(FROEHLICH.read_text(encoding="utf-8"))
    edit(data["protocol"]["sens"])
    d = tmp_path / "edited"
    d.mkdir(exist_ok=True)
    path = d / FROEHLICH.name
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return specs.load(path)


# --------------------------------------------------------------------------- #
# The opt-in points through bench submit, end to end
# --------------------------------------------------------------------------- #
@pytest.fixture
def froehlich_alone(tmp_path, monkeypatch):
    """A problems directory holding Froehlich's spec only, an empty results directory,
    and ``bench submit --dry-run`` cut off from this machine (no bngsim, no model
    download)."""
    d = tmp_path / "problems"
    d.mkdir()
    (d / FROEHLICH.name).write_text(FROEHLICH.read_text(encoding="utf-8"), encoding="utf-8")
    monkeypatch.setattr(results, "fingerprints_now", lambda: HERE)
    monkeypatch.setattr(slurm, "preflight", lambda problems, cache: None)
    # datetime.UTC is Python 3.11's name for timezone.utc: the same object there, and
    # given here so the test also runs on an older interpreter.
    monkeypatch.setattr(datetime, "UTC", datetime.timezone.utc, raising=False)
    n = iter(range(1000))

    def submit(*argv, config=REPO / "slurm.example.yaml"):
        out = tmp_path / f"slurm-{next(n)}"
        code = cli.main(["submit", "--dry-run", "--config", str(config), "--problems", str(d),
                         "--results", str(tmp_path / "results"), "--cache",
                         str(tmp_path / "cache"), "--out", str(out), *argv])
        files = sorted(out.glob("*/tasks/*.txt"))
        return code, [f.read_text(encoding="utf-8").split() for f in files], files
    return SimpleNamespace(problems=d, results=tmp_path / "results", submit=submit,
                           tmp=tmp_path)


def _correctness_passed(env):
    job = next(j for j in jobs_mod.jobs_for(specs.load_all(env.problems))
               if j.id == CORRECTNESS)
    results.write_result(env.results, job, {
        "key": results.freshness_key(job, HERE["correctness"]), "outcome": "PASS",
        "measurements": {}})


@pytest.mark.parametrize("limit", ["10:00:00", "1-00:00:00", "2-00:00:00"])
@pytest.mark.parametrize("patterns", [(), (PROBLEM,), (f"sens/{PROBLEM}/",), ("timing",)])
def test_a_plain_submit_is_accepted_and_lists_no_point(froehlich_alone, limit, patterns):
    # Oracle: the opt-in rule. Without it, with correctness due, the points and the auto
    # timing job pack with the correctness job as one unit of about 48 h, and this submit
    # fails (exit 2) at 10 h, 1 day and 2 days; with correctness current, each packs on
    # its own and is listed, or refused (exit 2) if longer than the limit, as the 1000
    # point is at 10 h. A submit that names no point must be accepted and list none.
    config = froehlich_alone.tmp / "slurm.yaml"
    config.write_text(f'time_limit: "{limit}"\ncpus_per_task: 64\n', encoding="utf-8")
    for due in ("correctness due", "correctness current"):
        code, tasks, _ = froehlich_alone.submit(*patterns, config=config)
        assert code == 0, due
        listed = [line for task in tasks for line in task]
        if not patterns:
            # A run of every job leaves this showcase out.
            assert not listed, due
            _correctness_passed(froehlich_alone)
            continue
        assert listed and not [line for line in listed if "course-np=" in line], due
        if due == "correctness current":
            assert tasks == [[AUTO_TIMING]]
        _correctness_passed(froehlich_alone)


def test_a_named_point_is_submitted_alone_and_its_task_file_runs_it(froehlich_alone):
    # Oracle: the ids spelled out. With correctness current, `bench submit course-np=10/`
    # at the example config's 10 h is one task of that one point (not 100 or 1000, not
    # the auto timing job), and the task file, read back as an array task reads it
    # (`bench run --jobs-from`), is that point and the correctness job that judges it.
    _correctness_passed(froehlich_alone)
    code, tasks, files = froehlich_alone.submit("course-np=10/")
    assert code == 0 and tasks == [[POINT.format(10)]]
    args = Namespace(problems=froehlich_alone.problems, patterns=[], jobs_from=files[0])
    assert [j.id for j in cli._load_jobs(args)] == [CORRECTNESS, POINT.format(10)]
    # The problem's id beside a point's pattern: the auto timing job and that point.
    code, tasks, _ = froehlich_alone.submit(PROBLEM, "course-np=30/")
    assert code == 0
    assert sorted(line for task in tasks for line in task) == sorted(
        [AUTO_TIMING, POINT.format(30)])


# --------------------------------------------------------------------------- #
# The crossover gather reports, from stored results
# --------------------------------------------------------------------------- #
def _store_point(results_dir, job, forward, adjoint, environment):
    n = int(job.setting.split("=")[1])
    medians = {"bngsim_gradient": {"seconds": forward, "ci_low": forward, "ci_high": forward},
               "amici_adjoint": {"seconds": adjoint, "ci_low": adjoint, "ci_high": adjoint}}
    results.write_result(results_dir, job, {
        "key": results.freshness_key(job, environment), "outcome": "PASS",
        "measurements": {"sweep": {"n_p": n, "timing": "rounds", "conditions": ["c"],
                                   "sum_of_condition_medians": medians, "agreement": {},
                                   "whole_problem_seconds": {}}}})


def test_a_stale_point_between_two_current_ones_does_not_move_the_crossover(tmp_path):
    # Oracle, by hand. Forward costs N_p seconds and the adjoint 50 s on this build: on
    # log-log axes the forward line is straight, so the interpolated crossover between
    # the current points 10 and 1000 is exactly N_p = 50. The 100 point is from an older
    # build where forward cost 20 s there: taken in, the first sign change would be
    # between 100 and 1000, at 100 * 10 ** (ln 2.5 / ln 50) = 171.5.
    assert math.isclose(100 * 10 ** (math.log(2.5) / math.log(50)), 171.5, rel_tol=1e-3)
    every = jobs_mod.select(jobs_mod.jobs_for([specs.load(FROEHLICH)]), None, every=True)
    by_id = {j.id: j for j in every}
    res = tmp_path / "results"
    results.write_result(res, by_id[CORRECTNESS], {
        "key": results.freshness_key(by_id[CORRECTNESS], HERE["correctness"]),
        "outcome": "PASS", "measurements": {}})
    older = {"build": "older", "node_type": "n1"}
    _store_point(res, by_id[POINT.format(10)], 10.0, 50.0, HERE["timing"])
    _store_point(res, by_id[POINT.format(100)], 20.0, 50.0, older)
    _store_point(res, by_id[POINT.format(1000)], 1000.0, 50.0, HERE["timing"])
    reports = gather.gather(every, res, tmp_path / "reports", HERE)
    assert {r["setting"]: r["current"] for r in reports["sens-timing"]} == {
        "course-np=10": True, "course-np=100": False, "course-np=1000": True}
    text = (tmp_path / "reports" / "summary.md").read_text(encoding="utf-8")
    line = next(ln for ln in text.splitlines()
                if ln.startswith("amici_adjoint cheaper than bngsim_gradient:"))
    # The current points' crossover comes first; the number over every point follows,
    # labelled with the point that is not current, and 171 appears nowhere else.
    label = "; over every point, N_p 100 not current among them: "
    first, labelled, rest = line.partition(label)
    assert labelled and first == ("amici_adjoint cheaper than bngsim_gradient: N_p ~ 50 "
                                  "(interpolated in log cost against log N_p)")
    assert rest.startswith("N_p ~ 171 (") and text.count("171") == 1
    # The stale point's numbers are still shown, marked.
    row = next(ln for ln in text.splitlines() if ln.startswith("| 100 | rounds | 20 "))
    assert row.rstrip().endswith("| no |")


def test_points_gathered_on_another_node_type_keep_their_crossover_labelled(tmp_path):
    # Oracle, by hand, as above: three points of one build and node type, forward N_p
    # seconds and adjoint 50 s, cross at exactly 50. Gathered on another node type none
    # is current: the line must say so (not that no point has both costs), and give 50
    # only as the number over every point, naming all three as not current.
    every = jobs_mod.select(jobs_mod.jobs_for([specs.load(FROEHLICH)]), None, every=True)
    by_id = {j.id: j for j in every}
    res = tmp_path / "results"
    results.write_result(res, by_id[CORRECTNESS], {
        "key": results.freshness_key(by_id[CORRECTNESS], HERE["correctness"]),
        "outcome": "PASS", "measurements": {}})
    for n in (10, 100, 1000):
        _store_point(res, by_id[POINT.format(n)], float(n), 50.0, HERE["timing"])
    login = {**HERE, "timing": {**HERE["timing"], "node_type": "login"}}
    gather.gather(every, res, tmp_path / "reports", login)
    text = (tmp_path / "reports" / "summary.md").read_text(encoding="utf-8")
    line = next(ln for ln in text.splitlines()
                if ln.startswith("amici_adjoint cheaper than bngsim_gradient:"))
    assert line == ("amici_adjoint cheaper than bngsim_gradient: no current point; over every "
                    "point, N_p 10, 100, 1000 not current among them: N_p ~ 50 "
                    "(interpolated in log cost against log N_p)")
    assert "bngsim_gradient: no point has both" not in text
    # On the measuring node type the same results give 50 unlabelled.
    gather.gather(every, res, tmp_path / "reports", HERE)
    text = (tmp_path / "reports" / "summary.md").read_text(encoding="utf-8")
    assert ("amici_adjoint cheaper than bngsim_gradient: N_p ~ 50 (interpolated in log cost "
            "against log N_p)\n") in text and "not current" not in text.split("Gradient cost")[1]


# --------------------------------------------------------------------------- #
# What the AMICI rows' solver takes from the protocol is in a point's key
# --------------------------------------------------------------------------- #
class _Recorder:
    """A stand-in for AMICI's solver that records every setter call."""

    def __init__(self):
        self.calls: dict[str, object] = {}

    def __getattr__(self, name):
        if not name.startswith("set_"):
            raise AttributeError(name)
        return lambda value: self.calls.__setitem__(name, value)


def _solver_settings(problem) -> dict[str, object]:
    """What ``AmiciPetab._solver`` sets on a solver for ``problem``, as the sweep's AMICI
    rows call it (likelihood-only reporting), read off a recording stand-in."""
    made: list[_Recorder] = []
    ss = SimpleNamespace(SensitivityOrder=SimpleNamespace(first="first", none="none"),
                         RDataReporting=SimpleNamespace(likelihood="likelihood"))
    stand_in = SimpleNamespace(
        _ss=ss, proto=sens_sbml.protocol(problem), steady_state=False,
        model=SimpleNamespace(create_solver=lambda: made.append(_Recorder()) or made[-1]))
    sens_sbml.AmiciPetab._solver(stand_in, "adjoint", full=False)
    return dict(made[-1].calls)


@pytest.mark.parametrize("field, value", [("max_steps", 250_000), ("max_steps", 100_001),
                                          ("rtol", 1e-7), ("atol", 1e-13)])
def test_a_protocol_value_the_amici_solver_reads_is_in_every_points_key(tmp_path, field, value):
    # Oracle: the consumer. The solver the AMICI rows are run with is asked what it was
    # set to; a protocol edit that changes that must change every point's key, or a
    # stored point would pass as current after its computation changed.
    base = specs.load(FROEHLICH)
    changed = _edited(tmp_path, lambda s: s.update({field: value}))
    assert _solver_settings(base) != _solver_settings(changed)
    keys = [{j.setting: jobs_mod.digest(j.definition) for j in sens_np.jobs(p)}
            for p in (base, changed)]
    assert len(keys[0]) == 6 and all(keys[0][k] != keys[1][k] for k in keys[0])


# --------------------------------------------------------------------------- #
# The arm's conditions and the sample's
# --------------------------------------------------------------------------- #
def test_the_arms_condition_limit_is_the_samples_own_size(tmp_path):
    # Oracle: the draw itself (sens_sbml.sampled, which both the verdict's sample and the
    # arm use with the sample's seed). k conditions lie inside a sample of n exactly when
    # k <= n; here on 30 made-up condition ids, for the sample size 12.
    ids = [f"condition_{i}" for i in range(30)]
    sample = set(sens_sbml.sampled(ids, 12, 64))
    assert set(sens_sbml.sampled(ids, 12, 64)) <= sample
    assert not set(sens_sbml.sampled(ids, 13, 64)) <= sample
    # So with a sample of 12 the spec takes an arm of 12 and refuses one of 13 (well
    # below Froehlich's own 50: the limit is the spec's sample, not a constant).

    def arm(k):
        def edit(s):
            s["sample"]["conditions"] = 12
            s["np_sweep"]["course"]["conditions"] = k
        return _edited(tmp_path, edit)
    assert sens_np.sweep_spec(arm(12))["course"]["conditions"] == 12
    with pytest.raises(specs.SpecError, match="course.conditions: 13 is more than the 12"):
        arm(13)
