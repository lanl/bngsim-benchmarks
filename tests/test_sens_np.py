"""The N_p sweep of issue #67 (bench.capabilities.sens_np): its jobs and keys, its spec,
how its points pack, the time-course arm it derives from a PEtab problem, its statistic
and report, and (integration) its four gradients on a small problem."""
from __future__ import annotations

import copy
import dataclasses
import math
from pathlib import Path

import numpy as np
import pytest

from bench import attribution, gather, jobs as jobs_mod, slurm, specs
from bench.capabilities import sens, sens_np, sens_sbml
from bench.petab_problem import PetabError

REPO = Path(__file__).resolve().parents[1]
FROEHLICH = REPO / "problems" / "core" / "pan_cancer_drug_response_froehlich2018.yaml"


def _froehlich() -> specs.Problem:
    return specs.load(FROEHLICH)


@pytest.fixture
def froehlich_with(tmp_path):
    """Froehlich's spec with its sens protocol changed by ``edit``."""
    import yaml

    def load(edit):
        data = yaml.safe_load(FROEHLICH.read_text(encoding="utf-8"))
        edit(data["protocol"]["sens"])
        d = tmp_path / "problems"
        d.mkdir(exist_ok=True)
        path = d / FROEHLICH.name
        path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
        return specs.load(path)
    return load


# --------------------------------------------------------------------------- #
# Jobs and keys
# --------------------------------------------------------------------------- #
def test_froehlich_gets_one_timing_job_per_point_after_its_auto_jobs():
    p = _froehlich()
    every = sens.jobs(p)
    auto = sens_sbml.jobs(p)
    assert len(auto) == 2 and every[:2] == auto
    sweep = every[2:8]
    assert [j.setting for j in sweep] == [f"course-np={n}" for n in (10, 30, 100, 300, 1000,
                                                                       4088)]
    # Then the sharded jobs (tests/test_sens_np_shard.py).
    assert [j.id for j in every[8:]] == SHARDED
    assert len({j.id for j in sweep}) == 6
    assert {(j.kind, j.engines, j.requires) for j in sweep} == {
        (jobs_mod.TIMING, "bngsim-vs-amici", auto[0].id)}
    assert sweep[2].id == ("sens/pan_cancer_drug_response_froehlich2018/bngsim-vs-amici/"
                           "course-np=100/timing")


def test_the_sweep_block_leaves_the_auto_jobs_keys_as_they_were(froehlich_with):
    with_block = sens_sbml.jobs(_froehlich())
    without = sens_sbml.jobs(froehlich_with(lambda s: s.pop("np_sweep")))
    assert [jobs_mod.digest(j.definition) for j in with_block] == \
        [jobs_mod.digest(j.definition) for j in without]
    assert "np_sweep" not in with_block[0].definition["protocol"]
    assert sens_np.jobs(froehlich_with(lambda s: s.pop("np_sweep"))) == []


def _keys(problem):
    return {j.setting: jobs_mod.digest(j.definition) for j in sens_np.jobs(problem)}


def test_a_points_key_changes_with_its_own_inputs_only(froehlich_with):
    base = _keys(_froehlich())
    # Another point beside them, or one taken away: every other point keeps its key.
    more = _keys(froehlich_with(lambda s: s["np_sweep"].update(points=[10, 20, 30, 100, 300,
                                                                        1000, 4088])))
    fewer = _keys(froehlich_with(lambda s: s["np_sweep"].update(points=[10, 4088])))
    assert {k: more[k] for k in base} == base
    assert fewer == {k: base[k] for k in fewer}
    # The subsets' seed, the arm's conditions or grid, or the tolerances restale every point.
    for edit in (lambda s: s["np_sweep"].update(seed=68),
                 lambda s: s["np_sweep"]["course"].update(conditions=11),
                 lambda s: s["np_sweep"]["course"]["times"].update(last=1.0e+07),
                 lambda s: s.update(rtol=1e-7),
                 # AMICI's step budget: the AMICI rows' solver reads it.
                 lambda s: s.update(max_steps=1_000_000),
                 lambda s: s["sample"].update(seed=65)):
        changed = _keys(froehlich_with(edit))
        assert all(changed[k] != base[k] for k in base)
    # The verdict's other sample settings and the finite differences are not the sweep's.
    for edit in (lambda s: s["sample"].update(fd_parameters=21),
                 lambda s: s.update(fd_step=2e-3)):
        assert _keys(froehlich_with(edit)) == base


def test_a_definition_names_its_subset_and_how_it_is_timed():
    p = _froehlich()
    defs = {j.setting: j.definition for j in sens_np.jobs(p)}
    d = defs["course-np=100"]
    names = sens_np.subset(p.protocol_for("sens")["parameters"], 100, 67)
    assert d["parameters"]["n"] == 100 and d["parameters"]["of"] == 4088
    assert d["parameters"]["names_sha256"] == \
        __import__("hashlib").sha256("\n".join(names).encode()).hexdigest()
    assert d["conditions"] == {"seed": 64, "k": 10}
    assert d["timing"] == sens.TIMING_PROTOCOL and d["timing_check"] == sens.REPRO_CHECK_VERSION
    assert defs["course-np=1000"]["timing"] == sens.TIMING_PROTOCOL
    assert defs["course-np=4088"]["timing"] == sens_np.TIMED_ONCE
    assert "points" not in str(d) and "fd_step" not in str(d) and "roadrunner" not in str(d)


def test_the_subsets_nest_and_the_last_is_the_whole_set():
    names = _froehlich().protocol_for("sens")["parameters"]
    previous: set[str] = set()
    for n in (10, 30, 100, 300, 1000):
        got = sens_np.subset(names, n, 67)
        assert len(got) == n and previous <= set(got)
        assert got == [x for x in names if x in set(got)]  # the set's own order
        previous = set(got)
    assert sens_np.subset(names, 4088, 67) == list(names)


def test_the_arms_conditions_lie_inside_the_verdicts_sample():
    ids = [f"c{i}" for i in range(9169)]
    ten, fifty = sens_sbml.sampled(ids, 10, 64), sens_sbml.sampled(ids, 50, 64)
    assert set(ten) <= set(fifty)


def test_the_grid_is_two_points_a_decade_from_1e_minus_2_to_1e8():
    t = sens_np.grid({"first": 1e-2, "last": 1e8, "per_decade": 2})
    assert t.size == 21 and t[0] == 1e-2 and t[-1] == 1e8
    np.testing.assert_allclose(np.diff(np.log10(t)), 0.5)


def test_every_row_is_a_likelihood_gradient_of_amicis_family_or_bngsims():
    for row in sens_np.ROWS:
        assert gather.timing_quantity("sens", row) == gather.LLH_GRADIENT
    assert attribution.family("amici_gradient") == "amici"
    assert attribution.family("amici_adjoint") == "amici"
    assert attribution.family("bngsim_simultaneous_gradient") == "bngsim"


def test_the_presim_of_the_adjoint_is_its_forward_builds():
    m = {"engine_roles": {n: n for n in sens_np.ROWS},
         "bngsim": {"codegen_seconds": 5.0, "load_seconds": 1.0},
         "configurations": {"bngsim_simultaneous_gradient": {"codegen_seconds": 6.0,
                                                             "load_seconds": 1.0}},
         "references": {"amici_gradient": {"codegen_seconds": 40.0, "load_seconds": 2.0,
                                           "codegen_seconds_source": "measured"},
                        "amici_adjoint": {"shared_build": "amici_gradient"}}}
    pre = gather._sens_presim(m)
    assert pre["bngsim_gradient"]["codegen_seconds"] == 5.0
    assert pre["bngsim_simultaneous_gradient"]["codegen_seconds"] == 6.0
    assert pre["amici_adjoint"]["codegen_seconds"] == 40.0
    assert pre["amici_adjoint"]["role"] == "amici_adjoint"


def test_the_sweeps_settings_go_to_its_own_run(monkeypatch):
    p = _froehlich()
    calls = []
    monkeypatch.setattr(sens_np, "run", lambda job, problem, ctx: calls.append("np") or {})
    monkeypatch.setattr(sens_sbml, "run", lambda job, problem, ctx: calls.append("sbml") or {})
    for j in sens.jobs(p)[1:3]:
        sens.run(j, p, {})
    assert calls == ["sbml", "np"]
    assert sens_np.n_p_of("course-np=300") == 300
    with pytest.raises(ValueError):
        sens_np.n_p_of("auto")


# --------------------------------------------------------------------------- #
# The spec
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("edit, message", [
    (lambda s: s["np_sweep"].update(points=[30, 10]), "points: must increase"),
    (lambda s: s["np_sweep"].update(points=[10, 5000]), "more than the 4088 parameters"),
    (lambda s: s["np_sweep"].update(points=[]), "a non-empty list of positive integers"),
    (lambda s: s["np_sweep"].update(extra=1), "unknown key 'extra'"),
    (lambda s: s["np_sweep"].pop("seed"), "missing 'seed'"),
    (lambda s: s["np_sweep"]["course"]["times"].update(last=3.0e+07),
     "last is not on the grid"),
    (lambda s: s["np_sweep"]["course"]["times"].update(first=1.0e+09),
     "last after first"),
    (lambda s: s["np_sweep"]["course"].update(conditions=0), "a positive integer"),
    # The arm's conditions lie inside the verdict's sample of 50.
    (lambda s: s["np_sweep"]["course"].update(conditions=51),
     "course.conditions: 51 is more than the 50 conditions"),
])
def test_a_bad_sweep_is_refused(froehlich_with, edit, message):
    with pytest.raises(specs.SpecError, match=message):
        froehlich_with(edit)


def test_the_arm_may_take_the_whole_sample(froehlich_with):
    p = froehlich_with(lambda s: s["np_sweep"]["course"].update(conditions=50))
    assert sens_np.sweep_spec(p)["course"]["conditions"] == 50


# --------------------------------------------------------------------------- #
# Packing
# --------------------------------------------------------------------------- #
def _sweep_and_auto_timing():
    p = _froehlich()
    return sens_sbml.jobs(p)[1], sens_np.jobs(p)


def test_the_six_points_pack_into_one_task_of_a_3_day_allocation():
    # Its correctness job current, the auto timing job and the sweep's points are each a
    # unit of their own (slurm.units), and together they fit one 3-day task.
    timing, sweep = _sweep_and_auto_timing()
    assert sum(j.est_seconds for j in sweep) < 48 * 3600
    packing = slurm.pack([timing, *sweep], slurm.validate_config(
        {"time_limit": "3-00:00:00", "cpus_per_task": 36}))
    assert not packing.long and len(packing.tasks) == 1
    assert {j.id for j in packing.tasks[0].jobs} == {timing.id, *(j.id for j in sweep)}


FROEHLICH_AUTO = ["sens/pan_cancer_drug_response_froehlich2018/bngsim-vs-amici-fd_roadrunner/"
                  f"auto/{kind}" for kind in ("correctness", "timing")]
POINT = "sens/pan_cancer_drug_response_froehlich2018/bngsim-vs-amici/course-np={}/timing"
# The sharded jobs (bench.capabilities.sens_np_shard), opt-in by their own text, in
# the spec's order; bench lists jobs by kind, then id (bench.jobs.jobs_for), where
# cores=1024 comes before cores=2 and group=10of38 before group=1of38: sorted(SHARDED).
SHARDED = ["sens/pan_cancer_drug_response_froehlich2018/bngsim-vs-amici/"
           f"course-shard-np=4088-cores={c}-group={g}of{n}/timing"
           for c, n in ((2, 1), (4, 1), (8, 1), (16, 1), (32, 2), (64, 3), (128, 5), (256, 10),
                        (512, 19), (1024, 38)) for g in range(1, n + 1)]


def test_the_points_are_opt_in_only_a_pattern_with_course_np_runs_them():
    every = jobs_mod.jobs_for([_froehlich()])

    def ids(patterns, **kw):
        return [j.id for j in jobs_mod.select(every, patterns, **kw)]
    # The ids spelled out, not derived from the code under test.
    assert ids(None, every=True) == [*FROEHLICH_AUTO, *(POINT.format(n) for n in
                                                        (10, 100, 1000, 30, 300, 4088)),
                                     *sorted(SHARDED)]
    # No pattern leaves the showcase out; naming the problem takes its auto jobs.
    assert ids(None) == []
    assert ids(["froehlich2018"]) == FROEHLICH_AUTO
    # One point, by its setting and a slash; the correctness job it requires comes along.
    assert ids(["course-np=10/"]) == [FROEHLICH_AUTO[0], POINT.format(10)]
    # Without the slash a pattern is a substring: 10, 100 and 1000.
    assert ids(["course-np=10"]) == [FROEHLICH_AUTO[0],
                                     *(POINT.format(n) for n in (10, 100, 1000))]
    # ``every`` (bench gather, bench list) takes them with the problem's id too.
    assert len(ids(["froehlich2018"], every=True)) == 2 + 6 + 81


def test_gather_and_list_take_the_points_and_a_run_of_every_job_does_not(tmp_path, monkeypatch,
                                                                         capsys):
    from argparse import Namespace

    from bench import cli, results

    d = tmp_path / "problems"
    d.mkdir()
    (d / FROEHLICH.name).write_text(FROEHLICH.read_text(encoding="utf-8"), encoding="utf-8")
    args = Namespace(problems=d, patterns=None, jobs_from=None, results=tmp_path / "results",
                     reports=tmp_path / "reports")
    # bench run, submit and plan read this: a run of every job leaves the showcase
    # out; naming the problem takes its auto jobs.
    assert [j.id for j in cli._load_jobs(args)] == []
    args.patterns = [FROEHLICH.stem]
    assert [j.id for j in cli._load_jobs(args)] == FROEHLICH_AUTO
    # bench gather reports every stored result, the points' too.
    seen: list[str] = []
    monkeypatch.setattr(gather, "gather", lambda jobs, *a: seen.extend(j.id for j in jobs) or {})
    monkeypatch.setattr(results, "fingerprints_now", lambda: {})
    assert cli.cmd_gather(args) == 0
    assert seen == [*FROEHLICH_AUTO, *(POINT.format(n) for n in (10, 100, 1000, 30, 300, 4088)),
                    *sorted(SHARDED)]
    # bench list shows them all, the points and the sharded jobs marked.
    assert cli.cmd_list(args) == 0
    out = capsys.readouterr().out
    assert "89 jobs:" in out and out.count("opt-in: a pattern with 'course-np='") == 6
    assert out.count("opt-in: a pattern with 'course-shard-np='") == 81


def test_a_pattern_that_matches_the_points_without_naming_them_says_so(tmp_path, capsys):
    from argparse import Namespace

    from bench import cli

    d = tmp_path / "problems"
    d.mkdir()
    (d / FROEHLICH.name).write_text(FROEHLICH.read_text(encoding="utf-8"), encoding="utf-8")

    def load(patterns):
        got = [j.id for j in cli._load_jobs(Namespace(problems=d, patterns=patterns,
                                                      jobs_from=None))]
        return got, capsys.readouterr().err
    note = ("opt-in jobs the patterns match are left out; a pattern with 'course-np=', "
            "'course-shard-np='")
    # The points' own engines: they alone match (and the sharded jobs), none is named.
    assert load(["froehlich2018/bngsim-vs-amici/"]) == ([], f"note: 87 {note} names them "
                                                         "(bench list marks them)\n")
    got, err = load(["froehlich2018"])
    assert got == FROEHLICH_AUTO and err.startswith(f"note: 87 {note}")
    # One point named and the 4088 point matched: one job left out.
    got, err = load(["course-np=10/", "np=4088/"])
    assert got == [FROEHLICH_AUTO[0], POINT.format(10)]
    assert err == ("note: 1 opt-in job the patterns match is left out; a pattern with "
                   "'course-np=' names it (bench list marks them)\n")
    # Named, or no pattern: no note. No pattern leaves the showcase out.
    assert load(["course-np=10/"]) == ([FROEHLICH_AUTO[0], POINT.format(10)], "")
    assert load(None) == ([], "")


def test_a_run_of_every_job_packs_froehlich_as_without_the_sweep_block(froehlich_with):
    # The oracle is the spec without the block: the same jobs and keys, and the same
    # tasks at the example config's 10 h, with correctness due and with it current.
    # Naming the showcase takes its auto jobs; the opt-in points stay out.
    cfg = slurm.validate_config({"time_limit": "10:00:00", "cpus_per_task": 36})
    with_block = jobs_mod.select(jobs_mod.jobs_for([_froehlich()]), [FROEHLICH.stem])
    without = jobs_mod.jobs_for([froehlich_with(lambda s: s.pop("np_sweep"))])
    assert [(j.id, jobs_mod.digest(j.definition)) for j in with_block] == \
        [(j.id, jobs_mod.digest(j.definition)) for j in without]
    for keep in (lambda j: True, lambda j: j.kind == jobs_mod.TIMING):
        got = slurm.pack([j for j in with_block if keep(j)], cfg)
        want = slurm.pack([j for j in without if keep(j)], cfg)
        assert not got.long and not want.long
        assert [[j.task_id for j in t.jobs] for t in got.tasks] == \
            [[j.task_id for j in t.jobs] for t in want.tasks]


def test_the_crossover_uses_the_current_points_only():
    def row(n, fwd, adj, current):
        m = {"sweep": {"n_p": n, "timing": "rounds", "conditions": ["a"],
                       "sum_of_condition_medians": {
                           "bngsim_gradient": {"seconds": fwd, "ci_low": fwd, "ci_high": fwd},
                           "amici_adjoint": {"seconds": adj, "ci_low": adj, "ci_high": adj}},
                       "agreement": {}, "whole_problem_seconds": {}}}
        return {"problem": "p", "outcome": "PASS", "current": current,
                **sens.report_fields("timing", m)}
    # Forward 1 s per parameter, adjoint 50 s: equal at N_p 50, between 10 and 100.
    both = [row(10, 10.0, 50.0, True), row(100, 100.0, 50.0, True)]
    text = "\n".join(sens.report_lines("timing", both))
    assert ("amici_adjoint cheaper than bngsim_gradient: N_p ~ 50 (interpolated in log cost "
            "against log N_p)\n") in text
    assert "not current" not in text and "over every point" not in text
    # The 100 point not current: no two current points bracket it, and the line over
    # every point names it beside its number.
    text = "\n".join(sens.report_lines("timing", [both[0], row(100, 100.0, 50.0, False)]))
    assert "| 100 | rounds |" in text and text.count(" | no |") == 1
    assert ("amici_adjoint cheaper than bngsim_gradient: none in range (N_p 10-10; not "
            "extrapolated); over every point, N_p 100 not current among them: N_p ~ 50 (") in text
    # A gather on another node type: no point current, so only the second line has one.
    text = "\n".join(sens.report_lines("timing", [row(10, 10.0, 50.0, False),
                                                  row(100, 100.0, 50.0, False)]))
    assert text.count(" | no |") == 2 and text.count("N_p ~ 50 (") == 1
    assert ("amici_adjoint cheaper than bngsim_gradient: no current point; over every point, "
            "N_p 10, 100 not current among them: N_p ~ 50 (") in text
    assert "a gather on another node type marks every point not current" in text


def test_on_a_1_day_allocation_the_points_fit_alone_but_not_with_their_correctness_job():
    # Together the auto timing job and the points take more than a day (asserted), each
    # alone less. Its correctness result current, each is a unit of its own, so on a
    # 1-day allocation they all fit, in two tasks or more; submitted with the correctness
    # job, they are one unit with its longest part (split_unit), too long for one day.
    p = _froehlich()
    corr = sens_sbml.jobs(p)[0]
    timing, sweep = _sweep_and_auto_timing()
    cfg = slurm.validate_config({"time_limit": "1-00:00:00", "cpus_per_task": 36})
    assert sum(j.est_seconds for j in [timing, *sweep]) > cfg.capacity_seconds
    alone = slurm.pack([timing, *sweep], cfg)
    assert not alone.long and len(alone.tasks) >= 2
    assert sorted(j.id for t in alone.tasks for j in t.jobs) == \
        sorted(j.id for j in [timing, *sweep])
    together = slurm.pack([corr, timing, *sweep], cfg)
    assert len(together.long) == 1
    assert {j.id for j in together.long[0]} >= {timing.id, *(j.id for j in sweep)}


# --------------------------------------------------------------------------- #
# The time-course arm on a small PEtab problem
# --------------------------------------------------------------------------- #
SBML = """<?xml version="1.0" encoding="UTF-8"?>
<sbml xmlns="http://www.sbml.org/sbml/level2/version4" level="2" version="4">
  <model id="chain">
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
TABLES = {
    "parameters": "parameterId\tparameterScale\tlowerBound\tupperBound\tnominalValue\testimate\n"
                  "k0\tlog10\t0.01\t100\t0.5\t1\nk1\tlog10\t0.01\t100\t2\t1\n"
                  "k2\tlin\t0.01\t100\t0.7\t1\nk3\tlin\t0.01\t100\t0.3\t1\n"
                  "scale_obs\tlog10\t0.1\t10\t2\t1\n",
    "conditions": "conditionId\tdose\nlow\t1\nhigh\t3\n",
    # Steady-state measurements, as Froehlich's are; the arm reads time courses instead.
    "measurements": "observableId\tsimulationConditionId\tmeasurement\ttime\t"
                    "observableParameters\tnoiseParameters\n"
                    "obs_B\tlow\t1.1\tinf\tscale_obs\t0.1\n"
                    "obs_C\tlow\t2.0\tinf\t\t0.2\n"
                    "obs_B\thigh\t3.2\tinf\tscale_obs\t0.1\n",
    "observables": "observableId\tobservableFormula\tnoiseFormula\tobservableTransformation\t"
                   "noiseDistribution\n"
                   "obs_B\tobservableParameter1_obs_B * B\tnoiseParameter1_obs_B\tlin\tnormal\n"
                   "obs_C\tC + k3\tnoiseParameter1_obs_C\tlog10\tnormal\n",
}


@pytest.fixture
def chain(tmp_path, spec_data, write_spec, monkeypatch):
    """A small PEtab problem with a sweep over its 4 parameters: points 1, 2 and 3."""
    d = tmp_path / "chain"
    d.mkdir()
    files = {"sbml": d / "model.xml"}
    files["sbml"].write_text(SBML, encoding="utf-8")
    for role, text in TABLES.items():
        files[role] = d / f"{role}.tsv"
        files[role].write_text(text, encoding="utf-8")
    spec_data["layer"] = "core"
    spec_data["source"] = dict(spec_data["source"], path="Benchmark-Models/C/model.xml",
                               format="sbml")
    spec_data["petab"] = {role: {"path": f"Benchmark-Models/C/{role}.tsv", "sha256": "c" * 64}
                          for role in TABLES}
    spec_data["verification"] = {"kind": "author_file", "evidence": "a test problem"}
    spec_data["capabilities"] = ["sens"]
    spec_data["protocol"] = {"sens": {
        "rtol": 1e-10, "atol": 1e-12, "parameters": ["k0", "k1", "k2", "k3"],
        "np_sweep": {"seed": 3, "points": [1, 2, 3],
                     "course": {"conditions": 2,
                                "times": {"first": 0.1, "last": 10.0, "per_decade": 1}}}}}
    spec_data["size"] = {"species": 3, "reactions": 4, "conditions": 2,
                         "steady_state_conditions": 2}
    monkeypatch.setattr(sens_sbml, "_fetch_petab", lambda *_: files)
    return specs.load(write_spec(spec_data))


def _arm(problem, tmp_path, n_p):
    prep = sens_sbml.prepare(problem, {"workdir": str(tmp_path)})
    return sens_np.course_arm(prep, problem, n_p)


def test_the_arm_runs_each_condition_on_the_grid_with_a_synthetic_row_per_time(chain,
                                                                               tmp_path):
    arm = _arm(chain, tmp_path, 2)
    conds = arm["petab"].conditions
    assert [c.id for c in conds] == ["low", "high"]
    assert all(c.times.tolist() == [0.1, 1.0, 10.0] and not c.steady_state for c in conds)
    assert arm["params"] == sens_np.subset(["k0", "k1", "k2", "k3"], 2, 3)
    assert arm["steady"] == [False, False] and not arm["all_steady"]
    rows = arm["petab"].rows
    # low measures obs_B and obs_C, high obs_B: 3 grid times each.
    assert [(r.condition, r.observable, r.time) for r in rows] == [
        (0, "obs_B", 0.1), (0, "obs_B", 1.0), (0, "obs_B", 10.0),
        (0, "obs_C", 0.1), (0, "obs_C", 1.0), (0, "obs_C", 10.0),
        (1, "obs_B", 0.1), (1, "obs_B", 1.0), (1, "obs_B", 10.0)]
    assert arm["rows_of"] == [[0, 1, 2, 3, 4, 5], [6, 7, 8]]
    assert rows[0].observable_parameters == [2.0] and rows[0].noise_parameters == [0.1]
    assert rows[3].observable_parameters == [] and rows[3].noise_parameters == [0.2]
    # The problem's own rows and conditions are untouched.
    prep = sens_sbml.prepare(chain, {"workdir": str(tmp_path)})
    assert prep["petab"].conditions[0].steady_state and len(prep["petab"].rows) == 3


def test_the_objective_is_d7s_on_each_observables_own_scale(chain, tmp_path):
    arm = _arm(chain, tmp_path, 4)
    nominal = np.array([1.0, 2.0, 4.0, 10.0, 100.0, 1000.0, 1e-20, 2e-20, 1e-20])
    got = sens_np.fill_objective(arm, nominal)
    rows = arm["petab"].rows
    assert [r.measurement for r in rows] == pytest.approx(0.9 * nominal)
    s = arm["sigma"]
    assert s[:3] == pytest.approx([0.4] * 3)          # lin: 10% of the peak, 4
    assert s[3:6] == pytest.approx([0.3] * 3)         # log10: 10% of log10(1000)
    assert s[6:] == pytest.approx([100 * 1e-12] * 3)  # floored at 100 atols
    assert got["observables"] == ["obs_B", "obs_C"] and got["rows"] == 9


def test_a_condition_whose_rows_disagree_on_their_parameters_is_refused(chain, tmp_path,
                                                                       monkeypatch):
    prep = sens_sbml.prepare(chain, {"workdir": str(tmp_path)})
    pp = copy.copy(prep["petab"])
    pp.rows = [dataclasses.replace(r) for r in pp.rows]
    extra = dataclasses.replace(pp.rows[0], noise_parameters=[0.5])
    pp.rows.append(extra)
    cond_rows = [list(r) for r in prep["cond_rows"]]
    cond_rows[0].append(len(pp.rows) - 1)
    with pytest.raises(PetabError, match="different observable or noise parameters"):
        sens_np.course_arm({**prep, "petab": pp, "cond_rows": cond_rows}, chain, 2)


def test_a_pre_equilibrated_condition_is_refused(chain, tmp_path):
    prep = sens_sbml.prepare(chain, {"workdir": str(tmp_path)})
    pp = copy.copy(prep["petab"])
    pp.conditions = [dataclasses.replace(pp.conditions[0], preeq="low"), pp.conditions[1]]
    with pytest.raises(PetabError, match="pre-equilibrated"):
        sens_np.course_arm({**prep, "petab": pp}, chain, 2)


def test_a_points_plan_grows_with_n_p_and_its_trial_budget_has_main_s_floor():
    p = _froehlich()
    est = [sens_np.planning_seconds(p, n) for n in (10, 30, 100, 300, 1000)]
    assert est == sorted(est)
    assert sens_np.planning_seconds(p, 4088) < sens_np.planning_seconds(p, 1000)  # once
    for row in sens_np.ROWS:
        assert sens_np.trial_budget(p, 10, row) == sens.MIN_TIMEOUT_SECONDS
    assert sens_np.trial_budget(p, 4088, "bngsim_gradient") == sens.ENGINE_BUDGET_CAP_SECONDS


# --------------------------------------------------------------------------- #
# The statistic and the report
# --------------------------------------------------------------------------- #
def test_the_time_is_the_sum_of_per_condition_medians_with_an_interval_of_that_sum():
    a = np.array([[1.0, 10.0], [3.0, 10.0], [2.0, 30.0]])  # 3 rounds, 2 conditions
    b = np.array([[1.0, 1.0], [1.0, 1.0], [1.0, 1.0]])
    got = sens_np.sum_of_medians({"a": a, "b": b})
    assert got["a"]["seconds"] == 12.0 and got["b"]["seconds"] == 2.0
    assert got["a"]["ci_low"] <= 12.0 <= got["a"]["ci_high"]
    assert got["b"]["ci_low"] == got["b"]["ci_high"] == 2.0
    once = sens_np.sum_of_medians({"a": a[:1]})
    assert once["a"] == {"seconds": 11.0, "rounds": 1, "ci_low": None, "ci_high": None,
                         "confidence": None}


def test_the_crossover_is_interpolated_between_measured_points_and_never_extrapolated():
    # The adjoint costs 100 s throughout; the forward row 10 s per 10 parameters.
    pts = [(n, 100.0, float(n)) for n in (10, 30, 100, 300, 1000)]
    c = sens_np.crossover(pts)
    assert c["between"] == [100, 300]  # equal at 100: the sign changes after it
    assert c["n_p"] == pytest.approx(100.0)
    assert sens_np.crossover([(10, 100.0, 1.0), (30, 100.0, 3.0)])["n_p"] is None
    assert "none in range" in sens_np.crossover([(10, 100.0, 1.0), (30, 100.0, 3.0)])["note"]
    assert "first point" in sens_np.crossover([(10, 1.0, 100.0)])["note"]


def test_gather_reports_the_sweep_table():
    def row(n, fwd, adj, timing="rounds"):
        m = {"sweep": {"n_p": n, "timing": timing, "conditions": ["a", "b"],
                       "sum_of_condition_medians": {
                           "bngsim_gradient": {"seconds": fwd, "ci_low": fwd * 0.9,
                                               "ci_high": fwd * 1.1},
                           "amici_gradient": {"seconds": fwd / 2, "ci_low": None,
                                              "ci_high": None},
                           "amici_adjoint": {"seconds": adj, "ci_low": adj, "ci_high": adj}},
                       "agreement": {"amici_adjoint": {"max_rel_difference": 1e-9}},
                       "whole_problem_seconds": {}}}
        return {"problem": "p", "outcome": "PASS", "current": True,
                **sens.report_fields("timing", m),
                "times": {n: {"median_seconds": 1.0} for n in sens_np.ROWS}}
    rows = [row(10, 10.0, 50.0), row(100, 100.0, 50.0), row(1000, 1000.0, 60.0, "once")]
    lines = sens.report_lines("timing", rows)
    # Not in the auto jobs' gradient table (decision D7's objective at the measurements).
    assert gather._gradient_table(rows) == []
    text = "\n".join(lines)
    assert "| 10 | rounds | 10 [9, 11] | " in text and "1.0e-09" in text
    assert "| 1000 | once | 1000 [900, 1100] |" in text
    assert text.count(" | yes |") == 3 and "not current" not in text
    assert "amici_adjoint cheaper than bngsim_gradient: N_p ~ 50" in text
    assert sens.report_fields("correctness", {"sweep": {}}) == {}
    assert sens.report_lines("correctness", []) == []


# --------------------------------------------------------------------------- #
# Integration: the four gradients on the small problem
# --------------------------------------------------------------------------- #
def _fd_gradient(arm, h=1e-4):
    """Central differences of the arm's log-likelihood, BNGsim plain solves, the data and
    noise scales held."""
    om = arm["plain_output_model"]

    def llh(over):
        pp = copy.copy(arm["petab"])
        pp.conditions = [dataclasses.replace(c, parameters={**c.parameters, **over})
                         for c in arm["petab"].conditions]
        a = {**arm, "petab": pp}
        eng = sens_sbml.BngsimPetab(a, sensitivity_method=None)
        X, S = eng.tensors(eng.run())
        o = pp.output_model(arm["states"], []).evaluate(X, S)
        o["sigma"][:] = arm["sigma"]
        return om.likelihood(o)["llh"]

    out = []
    for p, v in zip(arm["params"], arm["values"]):
        step = h * abs(v)
        out.append((llh({p: v + step}) - llh({p: v - step})) / (2 * step))
    return np.array(out)


@pytest.mark.integration
@pytest.mark.parametrize("n_p", [1, 2, 3])
def test_the_four_gradients_agree_and_equal_the_finite_differences(chain, tmp_path, n_p):
    pytest.importorskip("bngsim")
    pytest.importorskip("amici.sim.sundials")
    job = next(j for j in sens_np.jobs(chain) if j.setting == f"course-np={n_p}")
    rec = sens_np.run(job, chain, {"workdir": str(tmp_path), "engine_budget_seconds": 600})
    assert rec["outcome"] == "PASS", {k: v for k, v in rec.items() if k != "measurements"}
    m = rec["measurements"]
    sweep = m["sweep"]
    assert set(m["times"]) == set(sens_np.ROWS)
    assert m["parameters"]["names"] == sens_np.subset(["k0", "k1", "k2", "k3"], n_p, 3)
    for name, a in sweep["agreement"].items():
        assert a["max_rel_difference"] < 1e-6, (name, a)
    # AMICI differentiated exactly the subset: its gradient has N_p components.
    assert sweep["trials"]["amici_gradient"]["gradient_length"] == n_p
    assert sweep["trials"]["amici_adjoint"]["gradient_length"] == n_p
    assert all(len(g) == n_p for g in sweep["gradients"].values())
    # BNGsim's gradient is the finite differences' of the same objective (a missing
    # term or a wrong scale is off by order one; 1e-4 leaves room for the solver's
    # noise over a relative step of 1e-4).
    prep = sens_sbml.prepare(chain, {"workdir": str(tmp_path / "fd")})
    arm = sens_np.course_arm(prep, chain, n_p)
    plain = sens_sbml.BngsimPetab(arm, sensitivity_method=None)
    X, S = plain.tensors(plain.run())
    sens_np.fill_objective(arm, arm["plain_output_model"].evaluate(X, S)["y"])
    fd = _fd_gradient(arm)
    bn = np.array(sweep["gradients"]["bngsim_gradient"])
    scale = np.abs(arm["values"])
    assert np.max(np.abs((bn - fd) * scale)) <= 1e-4 * np.max(np.abs(bn * scale))
    assert sweep["llh"]["amici_gradient"] == pytest.approx(sweep["llh"]["bngsim_gradient"],
                                                           rel=1e-6)
    assert m["repetitions"]["rounds"] >= sens.TIMING_PROTOCOL["min_rounds"]
    assert all(r["passed"] for r in m["reproducibility"].values())
    per = sweep["per_condition_seconds"]["bngsim_gradient"]
    assert len(per) == 1 + m["repetitions"]["warmup_rounds"] + m["repetitions"]["rounds"]
    assert all(len(evaluation) == 2 for evaluation in per)
    assert math.isfinite(sweep["sum_of_condition_medians"]["amici_adjoint"]["seconds"])


@pytest.mark.integration
def test_above_the_rounds_limit_each_condition_is_timed_once(chain, tmp_path, monkeypatch):
    pytest.importorskip("bngsim")
    pytest.importorskip("amici.sim.sundials")
    monkeypatch.setattr(sens_np, "ROUNDS_MAX_NP", 2)
    job = next(j for j in sens_np.jobs(chain) if j.setting == "course-np=3")
    assert job.definition["timing"] == sens_np.TIMED_ONCE
    rec = sens_np.run(job, chain, {"workdir": str(tmp_path), "engine_budget_seconds": 600})
    assert rec["outcome"] == "PASS"
    m = rec["measurements"]
    assert "repetitions" not in m and m["sweep"]["timing"] == "once"
    assert m["sweep"]["timed_once"] == sens_np.TIMED_ONCE_NOTE
    for name in sens_np.ROWS:
        assert m["reproducibility"][name]["n_reps"] == 0
        (evaluation,) = m["sweep"]["per_condition_seconds"][name]
        assert len(evaluation) == 2
        s = m["sweep"]["sum_of_condition_medians"][name]
        assert s["ci_low"] is None and s["seconds"] == pytest.approx(sum(evaluation))
        assert m["first_solve"][name]["source"] == "after build"
