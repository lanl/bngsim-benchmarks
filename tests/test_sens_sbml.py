"""The sens capability's SBML path (the sens-sbml suite): a PEtab problem read and
applied by the harness (bench.petab_problem), its spec, its jobs, and the committed
members' sensitivity sets re-derived from their pinned tables."""

from __future__ import annotations

import dataclasses
import json
import math
import re
import sys
import types
from pathlib import Path

import numpy as np
import pytest

from bench import fetch, gather, jobs as jobs_mod, slurm, specs
from bench.capabilities import sens, sens_sbml
from bench.petab_problem import Condition, PetabError, PetabProblem, state_species

REPO = Path(__file__).resolve().parents[1]

SBML = """<?xml version="1.0" encoding="UTF-8"?>
<sbml xmlns="http://www.sbml.org/sbml/level2/version4" level="2" version="4">
  <model id="toy">
    <listOfCompartments>
      <compartment id="cell" size="2"/>
    </listOfCompartments>
    <listOfSpecies>
      <species id="A" compartment="cell" initialConcentration="1"/>
      <species id="B" compartment="cell" initialConcentration="0"/>
      <species id="Btot" compartment="cell" initialConcentration="0"/>
      <species id="N" compartment="cell" initialAmount="4" hasOnlySubstanceUnits="true"/>
    </listOfSpecies>
    <listOfParameters>
      <parameter id="k1" value="1"/>
      <parameter id="k2" value="1"/>
      <parameter id="kz" value="1"/>
      <parameter id="A0" value="1"/>
      <parameter id="f" value="1"/>
    </listOfParameters>
    <listOfInitialAssignments>
      <initialAssignment symbol="A">
        <math xmlns="http://www.w3.org/1998/Math/MathML">
          <apply><times/><ci>A0</ci><ci>f</ci></apply>
        </math>
      </initialAssignment>
    </listOfInitialAssignments>
    <listOfRules>
      <assignmentRule variable="Btot">
        <math xmlns="http://www.w3.org/1998/Math/MathML">
          <apply><plus/><ci>B</ci><ci>A</ci></apply>
        </math>
      </assignmentRule>
    </listOfRules>
    <listOfReactions>
      <reaction id="r1" reversible="false">
        <listOfReactants><speciesReference species="A"/></listOfReactants>
        <listOfProducts><speciesReference species="B"/></listOfProducts>
        <kineticLaw><math xmlns="http://www.w3.org/1998/Math/MathML">
          <apply><times/><ci>cell</ci><ci>k1</ci><ci>A</ci></apply>
        </math></kineticLaw>
      </reaction>
      <reaction id="r2" reversible="false">
        <listOfReactants><speciesReference species="B"/></listOfReactants>
        <kineticLaw><math xmlns="http://www.w3.org/1998/Math/MathML">
          <apply><times/><ci>cell</ci><ci>k2</ci><ci>kz</ci><ci>B</ci></apply>
        </math></kineticLaw>
      </reaction>
    </listOfReactions>
  </model>
</sbml>
"""

PARAMETERS = """parameterId\tparameterScale\tlowerBound\tupperBound\tnominalValue\testimate
k1\tlog10\t0.001\t10\t0.5\t1
k2\tlin\t0.001\t10\t0.2\t1
kz\tlin\t0\t10\t0\t1
A0\tlin\t0\t10\t3\t0
scale_obs\tlog10\t0.1\t10\t2\t1
sd\tlog10\t0.01\t10\t0.1\t1
"""
CONDITIONS = """conditionId\tconditionName\tf\tB
c1\t\t1\t
c2\t\tA0\t0.5
"""
MEASUREMENTS = """observableId\tpreequilibrationConditionId\tsimulationConditionId\tmeasurement\ttime\tobservableParameters\tnoiseParameters
obs_B\t\tc1\t0.3\t2\tscale_obs\tsd
obs_B\t\tc1\t0.2\t1\tscale_obs\tsd
obs_B\t\tc1\t0.25\t1\tscale_obs\tsd
obs_A\t\tc2\t1.5\t2\t2.0\t0.2
obs_tot\tc1\tc2\t2.0\t1\t\t0.5
"""
OBSERVABLES = """observableId\tobservableFormula\tnoiseFormula\tobservableTransformation\tnoiseDistribution
obs_B\tobservableParameter1_obs_B * B\tnoiseParameter1_obs_B\tlin\tnormal
obs_A\tA * observableParameter1_obs_A\tnoiseParameter1_obs_A\tlog10\tnormal
obs_tot\tBtot^2 + k2\tnoiseParameter1_obs_tot\tlin\tlaplace
"""


@pytest.fixture
def toy(tmp_path):
    files = {}
    for name, text in (("model.xml", SBML), ("parameters.tsv", PARAMETERS),
                       ("conditions.tsv", CONDITIONS), ("measurements.tsv", MEASUREMENTS),
                       ("observables.tsv", OBSERVABLES)):
        files[name] = tmp_path / name
        files[name].write_text(text, encoding="utf-8")
    return PetabProblem(files["model.xml"], files["conditions.tsv"], files["measurements.tsv"],
                        files["observables.tsv"], files["parameters.tsv"])


RATE_RULE_SBML = """<?xml version="1.0" encoding="UTF-8"?>
<sbml xmlns="http://www.sbml.org/sbml/level3/version1/core" level="3" version="1">
  <model id="rate_rules">
    <listOfCompartments>
      <compartment id="c" size="1" constant="true"/>
    </listOfCompartments>
    <listOfSpecies>
      <species id="A" compartment="c" initialConcentration="1" hasOnlySubstanceUnits="false"
               boundaryCondition="false" constant="false"/>
      <species id="u" compartment="c" initialConcentration="0" hasOnlySubstanceUnits="false"
               boundaryCondition="true" constant="false"/>
      <species id="z" compartment="c" initialConcentration="0" hasOnlySubstanceUnits="false"
               boundaryCondition="true" constant="false"/>
      <species id="held" compartment="c" initialConcentration="2" hasOnlySubstanceUnits="false"
               boundaryCondition="true" constant="true"/>
    </listOfSpecies>
    <listOfRules>
      <rateRule variable="u">
        <math xmlns="http://www.w3.org/1998/Math/MathML"><cn> 1 </cn></math>
      </rateRule>
      <assignmentRule variable="z">
        <math xmlns="http://www.w3.org/1998/Math/MathML"><ci> u </ci></math>
      </assignmentRule>
    </listOfRules>
  </model>
</sbml>
"""


def test_a_species_a_rate_rule_integrates_is_state(tmp_path):
    # BIOMD6's shape: every species is boundaryCondition="true", two of them driven by
    # rate rules. Those are integrated state -- the ODE sweeps compare them and PASS --
    # but this path dropped every rule target, so 101 models had "no state species to
    # compare" and came out BAD_TEST (#269).
    from bench.petab_problem import read_sbml

    sbml = tmp_path / "rates.xml"
    sbml.write_text(RATE_RULE_SBML, encoding="utf-8")
    info = read_sbml(sbml)
    assert info["rate_rule_targets"] == {"u"}
    assert info["rule_targets"] == {"u", "z"}
    # A: a plain species. u: boundary, but a rate rule integrates it.
    # z: an assignment rule determines it. held: constant.
    assert state_species(info) == ["A", "u"]


def test_the_sensitivity_set_is_the_estimated_sbml_parameters_that_reach_the_state(toy):
    params, excluded = toy.sensitivity_parameters()
    assert params == ["k1", "k2"]
    assert set(excluded) == {"kz", "scale_obs", "sd"}
    assert "zero" in excluded["kz"] and "not an SBML parameter" in excluded["sd"]
    assert state_species(toy.model) == ["A", "B", "N"]


def test_conditions_are_the_measurement_tables_pairs_with_their_overrides(toy):
    ids = [c.id for c in toy.conditions]
    assert ids == ["c1", "c2", "c1:c2"]
    c1, c2, pre = toy.conditions
    # The table's nominal values override the SBML's; a condition cell may name a
    # parameter-table id, which stands for its nominal value.
    assert c1.parameters == {"k1": 0.5, "k2": 0.2, "kz": 0.0, "A0": 3.0, "f": 1.0}
    assert c2.parameters["f"] == 3.0
    assert c1.species == {} and c2.species == {"B": 0.5}
    assert c1.times.tolist() == [1.0, 2.0]
    assert pre.preeq == "c1" and pre.preeq_parameters["f"] == 1.0 and pre.parameters["f"] == 3.0
    assert [r.time_index for r in toy.rows[:3]] == [1, 0, 0]


def test_a_species_cell_that_names_a_parameter_is_recorded_with_it(tmp_path, toy):
    # B starts at k2's nominal value in c2, so it moves with k2; a number moves with none.
    c = tmp_path / "conditions_named.tsv"
    c.write_text("conditionId\tconditionName\tf\tB\tN\nc1\t\t1\t\t2\nc2\t\tA0\tk2\t\n",
                 encoding="utf-8")
    pp = PetabProblem(toy.sbml, c, tmp_path / "measurements.tsv", tmp_path / "observables.tsv",
                      tmp_path / "parameters.tsv")
    c1, c2, pre = pp.conditions
    assert (c1.species, c1.species_parameters) == ({"N": 2.0}, {})
    assert (c2.species, c2.species_parameters) == ({"B": 0.2}, {"B": "k2"})
    # A pre-equilibration's species are recorded apart from the simulation condition's.
    assert (pre.preeq_species, pre.preeq_species_parameters) == ({"N": 2.0}, {})
    assert pre.species_parameters == {"B": "k2"}


def test_observables_and_the_likelihood_follow_petab(toy):
    params = ["k1", "k2"]
    om = toy.output_model(["A", "B", "N"], params)
    rng = np.random.default_rng(1)
    X = [rng.uniform(0.5, 2.0, (c.times.size, 3)) for c in toy.conditions]
    S = [rng.normal(size=(c.times.size, 3, 2)) for c in toy.conditions]
    out = om.evaluate(X, S)
    # obs_B = scale * B, scale from the parameter table (nominal 2).
    assert out["y"][0] == pytest.approx(2.0 * X[0][1, 1])
    assert out["sy"][0] == pytest.approx(2.0 * S[0][1, 1])
    assert out["sigma"][0] == pytest.approx(0.1) and np.all(out["ssigma"][0] == 0)
    # obs_A reads a numeric override; obs_tot expands the rule Btot = B + A and reads
    # k2 itself, so its sensitivity has an explicit term in k2.
    assert out["y"][3] == pytest.approx(2.0 * X[1][0, 0])
    btot = X[2][0, 0] + X[2][0, 1]
    assert out["y"][4] == pytest.approx(btot ** 2 + 0.2)
    dbtot = S[2][0, 0] + S[2][0, 1]
    assert out["sy"][4] == pytest.approx(2 * btot * dbtot + np.array([0.0, 1.0]))
    lik = om.likelihood(out)
    want, want_amici = 0.0, 0.0
    for j, (m, sg) in enumerate(((0.3, 0.1), (0.2, 0.1), (0.25, 0.1))):
        r = (out["y"][j] - m) / sg
        want += -0.5 * math.log(2 * math.pi * sg ** 2) - 0.5 * r ** 2
    want_amici = want
    m, sg, s = 1.5, 0.2, out["y"][3]
    r = (math.log10(s) - math.log10(m)) / sg
    base = -0.5 * math.log(2 * math.pi * sg ** 2) - 0.5 * r ** 2
    want += base - math.log(m * math.log(10))
    want_amici += base
    m, sg, s = 2.0, 0.5, out["y"][4]
    lap = -math.log(2 * sg) - abs(s - m) / sg
    want += lap
    want_amici += lap
    assert lik["llh"] == pytest.approx(want)
    assert lik["llh_without_log_jacobian"] == pytest.approx(want_amici)
    # The gradient is the chain rule through each row's value (sigma is constant here).
    grad = sum(-(out["y"][j] - m) / sg ** 2 * out["sy"][j]
               for j, (m, sg) in enumerate(((0.3, 0.1), (0.2, 0.1), (0.25, 0.1))))
    r = (math.log10(out["y"][3]) - math.log10(1.5)) / 0.2
    grad = grad - r / 0.2 / (out["y"][3] * math.log(10)) * out["sy"][3]
    grad = grad - math.copysign(1.0, out["y"][4] - 2.0) / 0.5 * out["sy"][4]
    assert lik["gradient"] == pytest.approx(grad)
    assert np.all(lik["gradient_magnitude"] >= np.abs(lik["gradient"]) - 1e-12)


def test_a_condition_table_column_that_is_no_model_entity_is_refused(tmp_path, toy):
    bad = tmp_path / "conditions_bad.tsv"
    bad.write_text("conditionId\tnosuch\nc1\t1\nc2\t2\n", encoding="utf-8")
    with pytest.raises(PetabError, match="nosuch"):
        PetabProblem(toy.sbml, bad, tmp_path / "measurements.tsv", tmp_path / "observables.tsv",
                     tmp_path / "parameters.tsv")


def test_an_estimated_condition_column_is_not_differentiated(tmp_path, toy):
    p = tmp_path / "parameters2.tsv"
    p.write_text(PARAMETERS + "f\tlin\t0\t10\t1\t1\n", encoding="utf-8")
    pp = PetabProblem(toy.sbml, tmp_path / "conditions.tsv", tmp_path / "measurements.tsv",
                      tmp_path / "observables.tsv", p)
    params, excluded = pp.sensitivity_parameters()
    assert params == ["k1", "k2"] and "condition-table column" in excluded["f"]


MEASUREMENT_HEADER = MEASUREMENTS.splitlines()[0]


def _with_measurements(tmp_path, toy, rows: str) -> PetabProblem:
    m = tmp_path / "measurements_other.tsv"
    m.write_text(MEASUREMENT_HEADER + "\n" + rows, encoding="utf-8")
    return PetabProblem(toy.sbml, tmp_path / "conditions.tsv", m, tmp_path / "observables.tsv",
                        tmp_path / "parameters.tsv")


def test_a_condition_measured_at_t_inf_is_read_as_a_steady_state(tmp_path, toy):
    pp = _with_measurements(tmp_path, toy, "obs_B\t\tc1\t0.3\tinf\tscale_obs\tsd\n"
                                           "obs_B\t\tc1\t0.2\tinf\tscale_obs\tsd\n"
                                           "obs_A\t\tc2\t1.5\t2\t2.0\t0.2\n")
    c1, c2 = pp.conditions
    assert c1.steady_state and c1.times.tolist() == [math.inf]
    assert not c2.steady_state and c2.times.tolist() == [2.0]
    assert [r.time_index for r in pp.rows] == [0, 0, 0]


@pytest.mark.parametrize("rows, message", [
    ("obs_B\t\tc1\t0.3\tinf\tscale_obs\tsd\nobs_B\t\tc1\t0.2\t1\tscale_obs\tsd\n",
     "beside finite times"),
    ("obs_B\t\tc1\t0.3\tnan\tscale_obs\tsd\n", "not a number"),
    ("obs_B\t\tc1\t0.3\t-inf\tscale_obs\tsd\n", "before t = 0"),
])
def test_a_measurement_time_the_harness_cannot_take_is_refused(tmp_path, toy, rows, message):
    with pytest.raises(PetabError, match=message):
        _with_measurements(tmp_path, toy, rows)


def test_the_outputs_and_the_likelihood_of_some_rows_only(toy):
    """An engine that ran some conditions only (the finite differences on a sample)."""
    om = toy.output_model(["A", "B", "N"], ["k1", "k2"])
    rng = np.random.default_rng(2)
    X = [rng.uniform(0.5, 2.0, (c.times.size, 3)) for c in toy.conditions]
    S = [rng.normal(size=(c.times.size, 3, 2)) for c in toy.conditions]
    full = om.evaluate(X, S)
    rows = [3, 4]  # the rows of c2 and c1:c2
    part = om.evaluate([None, X[1], X[2]], [None, S[1], S[2]], rows=rows)
    assert np.isnan(part["y"][:3]).all() and np.isnan(part["sy"][:3]).all()
    for key in ("y", "sy", "sigma", "ssigma"):
        assert part[key][rows] == pytest.approx(full[key][rows])
    some, rest = om.likelihood(part, rows=rows), om.likelihood(full, rows=[0, 1, 2])
    whole = om.likelihood(full)
    assert some["llh"] + rest["llh"] == pytest.approx(whole["llh"])
    assert some["gradient"] + rest["gradient"] == pytest.approx(whole["gradient"])


# --------------------------------------------------------------------------- #
# Specs and jobs
# --------------------------------------------------------------------------- #
@pytest.fixture
def petab_spec(spec_data):
    spec_data["layer"] = "core"
    spec_data["source"] = dict(spec_data["source"], path="Benchmark-Models/T/model.xml",
                               format="sbml")
    spec_data["petab"] = {role: {"path": f"Benchmark-Models/T/{role}.tsv", "sha256": "c" * 64}
                          for role in ("conditions", "measurements", "observables",
                                       "parameters")}
    spec_data["verification"] = {"kind": "author_file", "evidence": "the PEtab collection"}
    spec_data["capabilities"] = ["sens"]
    spec_data["protocol"] = {"sens": {"rtol": 1e-8, "atol": 1e-10, "parameters": ["k1", "k2"],
                                      "llh_reference": -1.5}}
    spec_data["size"] = {"species": 3, "reactions": 2, "conditions": 3}
    return spec_data


def test_a_petab_sens_spec_loads(petab_spec, write_spec):
    p = specs.load(write_spec(petab_spec))
    assert p.petab["conditions"]["path"].endswith("conditions.tsv")
    assert p.protocol_for("sens")["parameters"] == ["k1", "k2"]


@pytest.mark.parametrize("change, message", [
    (lambda d: d.pop("petab"), "PEtab problem"),
    (lambda d: d["petab"].pop("measurements"), "missing the measurements table"),
    (lambda d: d["petab"].update(extra={"path": "x.tsv", "sha256": "c" * 64}), "unknown table"),
    (lambda d: d["petab"]["conditions"].update(sha256="nothex"), "sha256"),
    (lambda d: d["protocol"]["sens"].update(t_end=10), "unknown key 't_end'"),
    (lambda d: d["protocol"]["sens"].pop("parameters"), "missing 'parameters'"),
    (lambda d: d["protocol"]["sens"].update(fd_rtol=1e-6), "fd_rtol"),
    (lambda d: d["protocol"]["sens"].update(sample=[1, 2]), "sample: must be a mapping"),
    (lambda d: d["protocol"]["sens"].update(sample={"conditions": 2}), "missing 'seed'"),
    (lambda d: d["protocol"]["sens"].update(sample={"seed": -1, "conditions": 2}), "seed"),
    (lambda d: d["protocol"]["sens"].update(sample={"seed": 1}), "samples nothing"),
    (lambda d: d["protocol"]["sens"].update(sample={"seed": 1, "conditions": 0}),
     "conditions: a positive integer"),
    (lambda d: d["protocol"]["sens"].update(sample={"seed": 1, "fd_parameters": True}),
     "fd_parameters: a positive integer"),
    (lambda d: d["protocol"]["sens"].update(sample={"seed": 1, "parameters": 2}),
     "unknown key 'parameters'"),
    (lambda d: d["protocol"]["sens"].update(sample={"seed": 1, "conditions": 2,
                                                    "gradient": "some"}),
     "gradient: one of all, sample"),
    (lambda d: d["protocol"]["sens"].update(sample={"seed": 1, "fd_parameters": 2,
                                                    "gradient": "sample"}),
     "'sample' needs a sample of conditions"),
])
def test_a_bad_petab_sens_spec_is_refused(petab_spec, write_spec, change, message):
    change(petab_spec)
    with pytest.raises(specs.SpecError, match=message):
        specs.load(write_spec(petab_spec))


def test_a_petab_block_needs_an_sbml_source(petab_spec, write_spec):
    petab_spec["source"]["format"] = "bngl"
    petab_spec["protocol"] = {"sens": {"netgen": "generate_network({overwrite=>1})",
                                       "t_end": 1, "n_steps": 2, "rtol": 1e-8, "atol": 1e-8,
                                       "parameters": "independent"}}
    with pytest.raises(specs.SpecError, match="only an SBML source"):
        specs.load(write_spec(petab_spec))


def test_sens_sbml_is_a_registered_suite_of_sbml_models():
    assert specs.SUITES["sens-sbml"] == ("sens", ("sbml",))


def test_a_petab_problem_gets_the_sbml_paths_jobs(petab_spec, write_spec):
    p = specs.load(write_spec(petab_spec))
    js = sens.jobs(p)
    assert [j.kind for j in js] == ["correctness", "timing"]
    assert {j.engines for j in js} == {"bngsim-vs-amici-fd_roadrunner"}
    c, t = js
    assert t.requires == c.id
    assert c.definition["input"]["format"] == "sbml"
    assert set(c.definition["petab_sha256"]) == {"conditions", "measurements", "observables",
                                                  "parameters"}
    assert c.definition["protocol"]["fd_atol"] == pytest.approx(1e-12)
    assert "verdict" in c.definition and "timing" in t.definition
    assert c.definition["verdict"]["gradient_tol"] == sens_sbml.VERDICT["gradient_tol"]


def test_a_sample_is_part_of_the_job_definition_only_where_a_spec_sets_one(petab_spec,
                                                                           write_spec):
    whole, _ = sens.jobs(specs.load(write_spec(petab_spec)))
    assert "sample" not in whole.definition["protocol"]
    petab_spec["protocol"]["sens"]["sample"] = {"seed": 4, "conditions": 1}
    part, _ = sens.jobs(specs.load(write_spec(petab_spec)))
    assert part.definition["protocol"]["sample"] == {"seed": 4, "conditions": 1}
    assert part.id == whole.id and jobs_mod.digest(part.definition) != \
        jobs_mod.digest(whole.definition)


def test_the_plan_counts_only_the_sampled_finite_differences(petab_spec, write_spec):
    whole = sens_sbml.engine_seconds(specs.load(write_spec(petab_spec)))
    petab_spec["protocol"]["sens"]["sample"] = {"seed": 1, "conditions": 1, "fd_parameters": 1}
    part = sens_sbml.engine_seconds(specs.load(write_spec(petab_spec)))
    # The spec: 2 reactions, 3 conditions, 2 parameters; one of each sampled.
    per_condition = 0.003 + 2e-5 * 2 ** 1.5
    load = 2.0 + 1.6e-2 * 2
    assert whole["fd_roadrunner"] == pytest.approx(load + 9 * 3.0 * 3 * per_condition)
    assert part["fd_roadrunner"] == pytest.approx(load + 5 * 3.0 * 1 * per_condition)
    # BNGsim and AMICI still run every condition and parameter (the gradient check).
    assert {k: v for k, v in part.items() if k != "fd_roadrunner"} == \
        {k: v for k, v in whole.items() if k != "fd_roadrunner"}


def test_a_sample_is_drawn_by_rank_nested_and_in_the_lists_own_order():
    names = [f"p{i}" for i in range(40)]
    s5, s10 = sens_sbml.sampled(names, 5, 64), sens_sbml.sampled(names, 10, 64)
    assert len(s5) == 5 and len(s10) == 10 and set(s5) <= set(s10)
    assert s10 == [n for n in names if n in s10]
    # The draw does not depend on how the list is ordered, only on the seed.
    assert sens_sbml.sampled(names[::-1], 5, 64) == s5[::-1]
    assert sens_sbml.sampled(names, 5, 65) != s5
    assert sens_sbml.sampled(names, None, 64) == names == sens_sbml.sampled(names, 40, 64)
    # The rule itself, pinned: changing it would change every recorded sample.
    assert sens_sbml.sampled(list("abcde"), 2, 64) == ["b", "c"]


@pytest.fixture
def toy_prep(tmp_path, petab_spec, write_spec, monkeypatch):
    """``sens_sbml.prepare`` on the toy problem, its files in place of the pinned ones."""
    def make(sample=None, measurements=MEASUREMENTS):
        d = tmp_path / "toy"
        d.mkdir(exist_ok=True)
        files = {}
        for role, name, text in (("sbml", "model.xml", SBML),
                                 ("parameters", "parameters.tsv", PARAMETERS),
                                 ("conditions", "conditions.tsv", CONDITIONS),
                                 ("measurements", "measurements.tsv", measurements),
                                 ("observables", "observables.tsv", OBSERVABLES)):
            files[role] = d / name
            files[role].write_text(text, encoding="utf-8")
        data = {**petab_spec, "protocol": {"sens": dict(petab_spec["protocol"]["sens"])}}
        if sample:
            data["protocol"]["sens"]["sample"] = sample
        problem = specs.load(write_spec(data))
        monkeypatch.setattr(sens_sbml, "_fetch_petab", lambda *_: files)
        return sens_sbml.prepare(problem, {"workdir": str(tmp_path)})
    return make


def test_a_condition_measured_at_t_inf_is_prepared_as_a_steady_state(toy_prep):
    rows = (MEASUREMENT_HEADER + "\nobs_B\t\tc1\t0.3\tinf\tscale_obs\tsd\n"
            "obs_A\t\tc2\t1.5\t2\t2.0\t0.2\n")
    prep = toy_prep(measurements=rows)
    assert prep["steady"] == [True, False] and not prep["all_steady"]
    assert prep["info"]["steady_state_conditions"] == 1
    # One output time per steady state, at t = inf, on the time axis of the verdict.
    assert [t.tolist() for t in prep["times"]] == [[math.inf], [2.0]]
    assert prep["cond_rows"] == [[0], [1]]
    only = toy_prep(measurements=MEASUREMENT_HEADER + "\nobs_B\t\tc1\t0.3\tinf\tscale_obs\tsd\n")
    assert only["all_steady"]


def test_a_steady_state_after_a_pre_equilibration_is_refused(toy_prep):
    rows = MEASUREMENT_HEADER + "\nobs_tot\tc1\tc2\t2.0\tinf\t\t0.5\n"
    with pytest.raises(PetabError, match=r"1 condition\(s\) measured at t = inf after a "
                                         r"pre-equilibration \(e.g. c1:c2\)"):
        toy_prep(measurements=rows)


def test_an_amount_set_in_a_compartment_an_initial_assignment_sizes_is_refused(
        tmp_path, petab_spec, write_spec, monkeypatch):
    # BNGsim is given an amount-only species as its amount over the compartment's SBML
    # size, with the size held in its sensitivity row: a size an initial assignment
    # sets is neither that size nor held.
    def prepare(sbml=SBML, conditions=CONDITIONS):
        d = tmp_path / "sized"
        d.mkdir(exist_ok=True)
        files = {}
        for role, name, text in (("sbml", "model.xml", sbml),
                                 ("parameters", "parameters.tsv", PARAMETERS),
                                 ("conditions", "conditions.tsv", conditions),
                                 ("measurements", "measurements.tsv", MEASUREMENTS),
                                 ("observables", "observables.tsv", OBSERVABLES)):
            files[role] = d / name
            files[role].write_text(text, encoding="utf-8")
        monkeypatch.setattr(sens_sbml, "_fetch_petab", lambda *_: files)
        return sens_sbml.prepare(specs.load(write_spec(petab_spec)), {"workdir": str(tmp_path)})

    sized = SBML.replace("<listOfInitialAssignments>", """<listOfInitialAssignments>
      <initialAssignment symbol="cell">
        <math xmlns="http://www.w3.org/1998/Math/MathML">
          <apply><times/><cn>2</cn><ci>f</ci></apply>
        </math>
      </initialAssignment>""")
    amount = "conditionId\tconditionName\tf\tN\nc1\t\t1\t\nc2\t\tA0\t3\n"
    with pytest.raises(PetabError, match=r"amount-only species \['N'\] in a compartment "
                                         r"whose size an SBML rule or initial assignment"):
        prepare(sbml=sized, conditions=amount)
    # A concentration needs no size, and an amount in a compartment of constant size
    # is converted by it.
    prepare(sbml=sized)
    prepare(conditions=amount)


def test_a_worst_column_at_a_steady_state_is_labelled_inf(toy_prep):
    rows = MEASUREMENT_HEADER + "\nobs_B\t\tc1\t0.3\tinf\tscale_obs\tsd\n"
    prep = toy_prep(measurements=rows)
    rng = np.random.default_rng(5)
    X = [rng.uniform(0.5, 2.0, (1, 3))]
    S = [rng.normal(size=(1, 3, 2))]
    out = prep["output_model"].evaluate(X, S)
    sig, y = sens_sbml.output_tensors(prep, X, S, out["y"], out["sy"])
    a = sens_sbml.Run(sig, y, np.ones(2, bool))
    b = sens_sbml.Run(sig * 1.5, y, np.ones(2, bool))
    s = sens_sbml.summary(sens_sbml.judge(a, b, atol=1e-10), prep, a, b)
    assert s["worst"]["time"] == "inf" and s["worst"]["condition"] == "c1"
    json.dumps(s, allow_nan=False)


def _steady_problem(petab_spec, write_spec, conditions=9169, steady=9169, n_p=4088,
                    gradient=None, refused=None):
    petab_spec["size"] = {"species": 1396, "reactions": 2686, "conditions": conditions,
                          "steady_state_conditions": steady}
    if refused is not None:
        petab_spec["size"]["steady_state_sensitivities_refused"] = refused
    petab_spec["protocol"]["sens"]["parameters"] = [f"p{i}" for i in range(n_p)]
    petab_spec["protocol"]["sens"]["sample"] = {"seed": 64, "conditions": 50,
                                                "fd_parameters": 20}
    if gradient is not None:
        petab_spec["protocol"]["sens"]["sample"]["gradient"] = gradient
    return specs.load(write_spec(petab_spec))


# A plain steady-state solve and one with the 4,088 sensitivities, on 2,686 reactions:
# BNGsim's, and AMICI's integration of the state and the sensitivities.
_SS_SOLVE = (0.003 + 2e-5 * 2686 ** 1.5) / 5
_SS_SENS = _SS_SOLVE + 0.8e-6 * 4088 * 2686
_AMICI_SS_SENS = 0.42 * 4089 * _SS_SOLVE


def test_a_large_steady_state_problem_is_split_into_parts_of_each_engine(petab_spec,
                                                                        write_spec):
    problem = _steady_problem(petab_spec, write_spec)
    # Every condition a steady state: BNGsim's default configuration only.
    assert sens_sbml.engine_names(problem) == ["bngsim", "amici", "fd_roadrunner"]
    counts = sens_sbml.part_counts(problem)
    per = sens_sbml.engine_seconds(problem)
    assert set(counts) == {"bngsim", "amici", "fd_roadrunner"}
    for name in ("bngsim", "fd_roadrunner"):
        k = counts[name]
        assert per[name] / k <= sens_sbml.PART_SECONDS < per[name] / (k - 1)
    # AMICI integrates each steady state's sensitivities, some 16 min apiece: one to a part.
    assert counts["amici"] == 9169
    # About 9 s a condition for BNGsim at 4,088 parameters with the analytic
    # right-hand side, as the pilot measured.
    assert 8 * 9169 < per["bngsim"] < 11 * 9169
    # libRoadRunner: 81 integrations to preeq_max_time at each of the 50 sampled
    # conditions, 11.6 s each on average in the pilot, after a 45 s load.
    fd_build = sens_sbml.engine_build_seconds(problem)["fd_roadrunner"]
    assert fd_build == pytest.approx(45.0, abs=1.0)
    assert (per["fd_roadrunner"] - fd_build) / (81 * 50) == pytest.approx(11.6, rel=0.02)
    corr, timing = sens_sbml.jobs(problem)
    assert corr.definition["parts"] == counts and "parts" not in timing.definition
    assert len(corr.parts) == sum(counts.values())
    assert sorted(corr.parts)[:2] == ["amici-000", "amici-001"]
    # Every part repeats its engine's build.
    build = sens_sbml.engine_build_seconds(problem)
    assert sum(corr.parts.values()) == pytest.approx(
        sum(per[n] + (k - 1) * build[n] for n, k in counts.items()))
    assert corr.est_seconds == pytest.approx(30.0 + sum(corr.parts.values()))
    # The same conditions as time courses: both configurations, and far more parts.
    course = _steady_problem(petab_spec, write_spec, steady=0)
    assert "bngsim_simultaneous" in sens_sbml.engine_names(course)
    assert sens_sbml.part_counts(course)["bngsim"] > 100 * counts["bngsim"]


def test_where_the_gradient_covers_the_sample_only_its_conditions_get_sensitivities(
        petab_spec, write_spec):
    whole = sens_sbml.engine_seconds(_steady_problem(petab_spec, write_spec))
    problem = _steady_problem(petab_spec, write_spec, gradient="sample")
    per, build = sens_sbml.engine_seconds(problem), sens_sbml.engine_build_seconds(problem)
    # The sample's 50 conditions with the sensitivities, the other 9,119 without.
    assert per["bngsim"] - build["bngsim"] == pytest.approx(50 * _SS_SENS + 9119 * _SS_SOLVE)
    assert per["amici"] - build["amici"] == pytest.approx(50 * _AMICI_SS_SENS
                                                          + 9119 * _SS_SOLVE)
    assert per["fd_roadrunner"] == whole["fd_roadrunner"]
    assert per["bngsim"] < whole["bngsim"] / 10
    # The timing job solves the sample's alone, all with the sensitivities.
    timed = sens_sbml.engine_seconds(problem, timed=True)
    assert timed["bngsim"] - build["bngsim"] == pytest.approx(50 * _SS_SENS)


def test_planned_refusals_take_the_time_course_and_are_dealt_one_to_a_part(petab_spec,
                                                                           write_spec):
    base = _steady_problem(petab_spec, write_spec, gradient="sample")
    problem = _steady_problem(petab_spec, write_spec, gradient="sample", refused=12)
    course = sens_sbml.steady_state_course_seconds(problem)
    # Some 30 min a condition with the 4,088 sensitivities: the pilot's 1,735-1,813 s.
    assert 1700 < course < 1900
    per, before = sens_sbml.engine_seconds(problem), sens_sbml.engine_seconds(base)
    assert per["bngsim"] - before["bngsim"] == pytest.approx(12 * (course - _SS_SENS))
    assert per["amici"] == before["amici"]
    # Split by time alone, BNGsim's parts would hold three or four sampled conditions
    # each, and two time courses would pass a part's budget. One to a part instead.
    counts = sens_sbml.part_counts(problem)
    assert math.ceil(per["bngsim"] / sens_sbml.PART_SECONDS) < 50 == counts["bngsim"]
    assert sens_sbml.part_counts(base)["bngsim"] < 50
    build = sens_sbml.engine_build_seconds(problem)["bngsim"]
    worst = build + course + 9119 / 50 * _SS_SOLVE
    assert worst < sens_sbml.engine_budget_seconds(problem) < worst + course
    parts = sens_sbml.part_seconds(problem)
    ours = [v for k, v in parts.items() if k.startswith("bngsim-")]
    assert len(ours) == 50
    assert ours == pytest.approx([build + (per["bngsim"] - build) / 50] * 50)
    # The deal: one of the sample's conditions in each part.
    verdict = list(range(0, 9169, 183))[:50]
    prep = {"verdict": verdict, "petab": types.SimpleNamespace(conditions=[None] * 9169)}
    chunks = sens_sbml.engine_chunks(prep, "bngsim", counts["bngsim"])
    assert [len(set(c) & set(verdict)) for c in chunks] == [1] * 50


def test_the_timing_plan_repeats_the_timed_conditions_in_every_round(petab_spec, write_spec):
    # 40 parameters: AMICI's integrations of the 50 timed steady states fit its trial's budget.
    problem = _steady_problem(petab_spec, write_spec, gradient="sample", n_p=40)
    build = sens_sbml.engine_build_seconds(problem)
    timed = sens_sbml.engine_seconds(problem, timed=True)
    assert timed["amici"] < sens_sbml.engine_budget_seconds(problem)
    runs = sum(timed[n] - build[n] for n in ("bngsim", "amici"))
    p = sens_sbml.TIMING_PROTOCOL
    _, timing = sens_sbml.planning_seconds(problem)
    # AMICI's trial in a forked child (isolated_trial) builds it once more and runs the
    # timed conditions once more.
    assert timing == pytest.approx(60.0 + build["bngsim"] + build["amici"]
                                   + (1 + p["warmup_rounds"] + p["min_rounds"]) * runs
                                   + timed["amici"])
    assert set(sens_sbml.refused_seconds(problem, timed=True).values()) == {0.0}


def test_the_timing_plan_runs_the_planned_time_courses_once(petab_spec, write_spec):
    problem = _steady_problem(petab_spec, write_spec, gradient="sample", refused=12)
    build = sens_sbml.engine_build_seconds(problem)
    timed = sens_sbml.engine_seconds(problem, timed=True)
    once = sens_sbml.refused_seconds(problem, timed=True)
    course = sens_sbml.steady_state_course_seconds(problem)
    # BNGsim's 12 time courses, some 6 h, and AMICI's integrations at those conditions.
    assert once["bngsim"] == pytest.approx(12 * course)
    assert 5.5 * 3600 < once["bngsim"] < 6.5 * 3600
    assert once["amici"] == pytest.approx(12 * _AMICI_SS_SENS)
    # The rounds repeat the other 38 sampled conditions.
    runs = timed["bngsim"] - build["bngsim"] - once["bngsim"]
    assert runs == pytest.approx(38 * _SS_SENS)
    # AMICI's trial, its build and its integrations of those 38 (some 10 h), runs under the
    # engine budget and is stopped there, so AMICI is not timed: the plan holds the trial
    # at the budget, and none of AMICI's runs.
    trial = timed["amici"] - once["amici"]
    assert 38 * 800 < trial - build["amici"] < 38 * 1000
    budget = sens_sbml.engine_budget_seconds(problem)
    assert trial > budget
    p = sens_sbml.TIMING_PROTOCOL
    rounds = 1 + p["warmup_rounds"] + p["min_rounds"]
    _, timing = sens_sbml.planning_seconds(problem)
    assert timing == pytest.approx(60.0 + build["bngsim"] + once["bngsim"] + rounds * runs
                                   + budget)
    assert timing < 8 * 3600
    # Where every timed condition is planned on the time course, the rounds repeat them all.
    every = _steady_problem(petab_spec, write_spec, gradient="sample", refused=50)
    timed = sens_sbml.engine_seconds(every, timed=True)
    assert timed["amici"] > budget
    assert sens_sbml.planning_seconds(every)[1] == pytest.approx(
        60.0 + build["bngsim"] + rounds * (timed["bngsim"] - build["bngsim"]) + budget)


def test_froehlich_deals_its_sampled_conditions_one_to_a_bngsim_part():
    problem = specs.load(REPO / "problems" / "core" /
                         "pan_cancer_drug_response_froehlich2018.yaml")
    sample = problem.protocol_for("sens")["sample"]
    assert sample["gradient"] == "sample"
    assert problem.size["steady_state_sensitivities_refused"] > 0
    assert sens_sbml.part_counts(problem)["bngsim"] >= sample["conditions"]


def _froehlich():
    return specs.load(REPO / "problems" / "core" / "pan_cancer_drug_response_froehlich2018.yaml")


def test_froehlichs_amici_steady_states_are_planned_at_their_integration():
    problem = _froehlich()
    # Issue #67's pilots on one CPU: 797 s at SHP77 with AMICI 1.2.0, and 801-936 s at four
    # conditions with 1.1.0 (the linear system at the steady state took some 2.7 s).
    integration = sens_sbml.amici_steady_state_seconds(problem)
    assert 936 < integration < 1000
    steady = sens_sbml._steady_seconds(problem)
    assert steady["amici"] == integration
    # The correctness job integrates the 50 sampled conditions and solves the other 9,119
    # without the sensitivities.
    per, build = sens_sbml.engine_seconds(problem), sens_sbml.engine_build_seconds(problem)
    assert per["amici"] - build["amici"] == pytest.approx(50 * integration
                                                          + 9119 * steady["plain"])
    # AMICI's share at the 12 conditions where BNGsim's time course is planned.
    assert sens_sbml.refused_seconds(problem)["amici"] == pytest.approx(12 * integration)


def test_froehlichs_amici_parts_hold_one_integration_each_and_fit_the_engine_budget():
    problem = _froehlich()
    counts, per = sens_sbml.part_counts(problem), sens_sbml.engine_seconds(problem)
    # Split by time alone, AMICI's 50 integrations would go into 31 parts, most with two.
    assert math.ceil(per["amici"] / sens_sbml.PART_SECONDS) < 50 == counts["amici"]
    budget = sens_sbml.engine_budget_seconds(problem)
    assert budget == sens.ENGINE_BUDGET_CAP_SECONDS
    ours = [v for k, v in sens_sbml.part_seconds(problem).items() if k.startswith("amici-")]
    assert len(ours) == 50 and max(ours) < budget
    # A part: AMICI's build (416-461 s in the pilots; the plan's is longer), one
    # integration and 182-183 solves without the sensitivities. It fits the budget with the
    # plan's build even at 1.5 times the slowest integration measured.
    build = sens_sbml.engine_build_seconds(problem)["amici"]
    assert build + 1.5 * 936 + 183 * sens_sbml._steady_seconds(problem)["plain"] < budget
    # The deal: one of the sample's conditions in each part.
    verdict = list(range(0, 9169, 183))[:50]
    prep = {"verdict": verdict, "petab": types.SimpleNamespace(conditions=[None] * 9169)}
    chunks = sens_sbml.engine_chunks(prep, "amici", counts["amici"])
    assert [len(set(c) & set(verdict)) for c in chunks] == [1] * 50
    assert {len(c) for c in chunks} == {183, 184}
    # The split is in the correctness job's key, so parts stored under the old one are stale.
    assert sens_sbml.jobs(problem)[0].definition["parts"]["amici"] == 50


def test_slow_steady_states_put_each_condition_with_sensitivities_in_a_part_of_its_own(
        petab_spec, write_spec, monkeypatch):
    # 1,000 of 9,169 conditions at t = inf: some 5 of the 50 sampled. The deal does not know
    # which, so AMICI gets one part for each of the 50 it solves with the sensitivities.
    problem = _steady_problem(petab_spec, write_spec, steady=1000, gradient="sample")
    assert sens_sbml.amici_steady_state_seconds(problem) > sens_sbml.PART_SECONDS / 2
    # Engines short enough that time alone would not split them.
    monkeypatch.setattr(sens_sbml, "engine_seconds",
                        lambda problem, timed=False: dict.fromkeys(
                            ["bngsim", "bngsim_simultaneous", "amici", "fd_roadrunner"], 100.0))
    assert sens_sbml.part_counts(problem) == {"amici": 50}
    # Without a steady state AMICI integrates none, and stays whole.
    assert sens_sbml.part_counts(_steady_problem(petab_spec, write_spec, steady=0,
                                                 gradient="sample")) == {}


@pytest.mark.parametrize("time_limit", ["10:00:00", "2-00:00:00"])
def test_froehlichs_parts_and_timing_job_all_go_into_tasks(time_limit):
    # The timing job goes into a unit with the longest part (slurm.split_unit), AMICI's
    # now: planned with every AMICI round, it would be too long for any allocation, and
    # that part would never run. AMICI's trial is planned cut at the engine budget instead.
    corr, timing = sens_sbml.jobs(_froehlich())
    assert timing.est_seconds < 8 * 3600
    packing = slurm.pack([corr, timing], slurm.validate_config(
        {"time_limit": time_limit, "cpus_per_task": 36}))
    assert not packing.long
    packed = {j.task_id for t in packing.tasks for j in t.jobs}
    assert packed == {corr.as_part(p).task_id for p in corr.parts} | {timing.id}


def test_amici_integrates_its_steady_states_by_its_defaults_with_no_newton_solve():
    ss = pytest.importorskip("amici.sim.sundials")
    assert sens_sbml.AMICI_STEADY_STATE == {"tolerance_factor": 1e-3,
                                            "computation_mode": "integrationOnly",
                                            "sensitivity_mode": "integrationOnly"}
    got = {}
    model = types.SimpleNamespace(
        set_steady_state_computation_mode=lambda m: got.__setitem__("computation", m),
        set_steady_state_sensitivity_mode=lambda m: got.__setitem__("sensitivity", m),
        create_solver=ss.CVodeSolver)
    sens_sbml._set_amici_steady_state(model, ss)
    assert got == {"computation": ss.SteadyStateComputationMode.integrationOnly,
                   "sensitivity": ss.SteadyStateSensitivityMode.integrationOnly}
    # Each solver: the state's check at 1e-3 of the run's tolerances, the sensitivities'
    # at AMICI's default factor, and no Newton steps.
    eng = sens_sbml.AmiciPetab.__new__(sens_sbml.AmiciPetab)
    eng._ss, eng.model, eng.steady_state = ss, model, True
    eng.proto = {"rtol": 1e-8, "atol": 1e-10}
    solver = eng._solver(ss.SensitivityMethod.forward)
    assert solver.get_steady_state_tolerance_factor() == 1e-3
    assert solver.get_steady_state_sensi_tolerance_factor() == 100.0
    assert solver.get_newton_max_steps() == 0


def test_a_small_problem_has_no_parts_and_an_unchanged_definition(petab_spec, write_spec):
    corr, _ = sens_sbml.jobs(specs.load(write_spec(petab_spec)))
    assert corr.parts == {} and "parts" not in corr.definition


def test_the_committed_sens_sbml_members_have_no_parts():
    for m in _members():
        corr = sens_sbml.jobs(m)[0]
        assert corr.parts == {} and "parts" not in corr.definition, m.id


def test_an_engines_conditions_are_dealt_round_robin(toy_prep):
    prep = toy_prep({"seed": 7, "conditions": 2, "fd_parameters": 1})
    assert sens_sbml.engine_chunks(prep, "bngsim", 2) == [[0, 2], [1]]
    assert sens_sbml.engine_chunks(prep, "amici", 1) == [[0, 1, 2]]
    # The finite differences solve the verdict's conditions only.
    assert sens_sbml.engine_chunks(prep, "fd_roadrunner", 2) == [[0], [1]]


def _fake_chunks(prep, name, k, seed=3, plain_outside=False):
    """Chunks as ``_chunk_*`` store them, from one set of made-up engine outputs
    (with ``plain_outside``, NaN sensitivities outside the verdict's conditions)."""
    pp, om = prep["petab"], prep["output_model"]
    rng = np.random.default_rng(seed)
    X = [rng.uniform(0.5, 2.0, (c.times.size, 3)) for c in pp.conditions]
    S = [rng.normal(size=(c.times.size, 3, 2)) for c in pp.conditions]
    verdict = set(prep["verdict"])
    if plain_outside:
        S = [s if k in verdict else np.full_like(s, np.nan) for k, s in enumerate(S)]
    chunks = []
    for conds in sens_sbml.engine_chunks(prep, name, k):
        rows = sens_sbml._rows_of(prep, conds)
        out = om.evaluate(X, S, rows=rows)
        s_conds = [c for c in conds if c in verdict]
        a = {"conditions": np.array(conds), "rows": np.array(rows, int),
             "x": np.concatenate([X[c] for c in (s_conds if name == "amici" else conds)]),
             "s": np.concatenate([S[c] for c in s_conds]) if s_conds else np.zeros((0, 3, 2)),
             "s_conditions": np.array(s_conds, int)}
        if name == "amici":
            vrows = sens_sbml._rows_of(prep, s_conds)
            a.update(y=out["y"][vrows], sy=out["sy"][vrows], rows=np.array(vrows, int),
                     x=np.concatenate([X[c] for c in s_conds]),
                     llh_conditions=np.array([om.likelihood(out, rows=prep["cond_rows"][c])
                                              ["llh"] for c in conds]),
                     gradient=om.likelihood(out, rows=rows)["gradient"])
            config = {"llh": om.likelihood(out, rows=rows)["llh"], "covered": [True, True],
                      "solve_seconds": 1.0, "cold_seconds": 2.0}
        elif name == "fd_roadrunner":
            a.update({f: out[f][rows] for f in out}, s_coarse=a["s"], sy_coarse=out["sy"][rows])
            config = {"covered": [False, True], "cold_seconds": 2.0}
        else:
            a.update({f: out[f][rows] for f in out})
            config = {"solve_seconds": 1.0, "cold_seconds": 2.0}
        chunks.append({"arrays": a, "config": config})
    return chunks


@pytest.mark.parametrize("sample", [None, {"seed": 7, "conditions": 2, "fd_parameters": 1}])
@pytest.mark.parametrize("name", ["bngsim", "amici", "fd_roadrunner"])
def test_an_engine_in_parts_gives_what_it_gives_whole(toy_prep, sample, name):
    prep = toy_prep(sample)
    whole = sens_sbml.assemble(prep, name, _fake_chunks(prep, name, 1))
    split = sens_sbml.assemble(prep, name, _fake_chunks(prep, name, 2))
    np.testing.assert_allclose(split["trajectory"], whole["trajectory"], rtol=1e-12)
    for key in ("llh", "llh_sampled", "gradient", "gradient_magnitude"):
        if key in whole["config"]:
            np.testing.assert_allclose(split["config"][key], whole["config"][key], rtol=1e-12)
    assert split["config"]["parts"] == 2 and "parts" not in whole["config"]
    assert split["config"]["cold_seconds"] == 2 * whole["config"]["cold_seconds"]


def test_bngsims_assembled_likelihood_is_the_harness_one(toy_prep):
    prep = toy_prep()
    om = prep["output_model"]
    rng = np.random.default_rng(3)
    X = [rng.uniform(0.5, 2.0, (c.times.size, 3)) for c in prep["petab"].conditions]
    S = [rng.normal(size=(c.times.size, 3, 2)) for c in prep["petab"].conditions]
    lik = om.likelihood(om.evaluate(X, S))
    got = sens_sbml.assemble(prep, "bngsim", _fake_chunks(prep, "bngsim", 3))["config"]
    assert got["llh"] == pytest.approx(lik["llh"])
    np.testing.assert_allclose(got["gradient"], lik["gradient"])


def test_a_steady_state_bngsim_refuses_is_its_refusal_with_the_count(toy_prep):
    prep = toy_prep(measurements=MEASUREMENT_HEADER + "\nobs_B\t\tc1\t0.3\tinf\tscale_obs\tsd\n"
                    "obs_A\t\tc2\t1.5\tinf\t2.0\t0.2\n")
    chunks = _fake_chunks(prep, "bngsim", 2)
    chunks[0]["config"]["steady_state_conditions"] = [
        {"condition": "c1", "converged": True, "method_used": "integration", "n_steps": 10}]
    chunks[1]["config"]["steady_state_conditions"] = [
        {"condition": "c2", "refused": "SimulationError: no dY_ss/dp here"}]
    out = sens_sbml.assemble(prep, "bngsim", chunks)
    assert out["error"].startswith("UNSUPPORTED: bngsim's steady_state refused 1 of 2 "
                                   "steady-state condition(s) (first, c2: SimulationError")
    summary = out["config"]["steady_state"]
    assert summary["conditions"] == 2 and summary["solved"] == 1 and summary["refused"] == 1
    assert summary["refusals"] == [{"condition": "c2",
                                    "reason": "SimulationError: no dY_ss/dp here"}]
    assert summary["method_used"] == {"integration": 1}


def test_a_split_job_reads_its_stored_parts_and_runs_the_rest(toy_prep, tmp_path, monkeypatch,
                                                              petab_spec, write_spec):
    from bench import results

    prep = toy_prep()
    job = sens_sbml.jobs(specs.load(write_spec(petab_spec)))[0]
    job = dataclasses.replace(job, definition={**job.definition, "parts": {"bngsim": 2}},
                              parts={"bngsim-000": 1.0, "bngsim-001": 1.0})
    chunks = _fake_chunks(prep, "bngsim", 2)
    ctx = {"workdir": str(tmp_path / "w"), "results_dir": str(tmp_path / "r"), "key": "k1"}
    sens_sbml.store_part(job, "bngsim-000", {**chunks[0], "seconds": 5.0}, ctx)
    ran = []

    def run_chunk(prep_, name, label, conds, budget, workdir):
        ran.append((label, conds))
        return {**chunks[int(label.rpartition("-")[2])], "seconds": 1.0}
    monkeypatch.setattr(sens_sbml, "_run_chunk", run_chunk)
    out = sens_sbml.engine_output(prep, "bngsim", job, ctx, 60.0)
    assert ran == [("bngsim-001", [1])] and out["config"]["from_parts"] == 1
    whole = sens_sbml.assemble(prep, "bngsim", _fake_chunks(prep, "bngsim", 1))
    np.testing.assert_allclose(out["trajectory"], whole["trajectory"])
    # A part stored under another key (the job has changed since) is run again.
    ran.clear()
    sens_sbml.engine_output(prep, "bngsim", job, {**ctx, "key": "k2"}, 60.0)
    assert [label for label, _ in ran] == ["bngsim-000", "bngsim-001"]
    assert results.read_part(ctx["results_dir"], job, "bngsim-000", "k1") is not None


def test_a_split_engine_error_leads_with_its_own_words(toy_prep, tmp_path, monkeypatch,
                                                       petab_spec, write_spec):
    """A part's refusal or TIMEOUT leads the engine's error, as it does for an engine run
    whole, so the job's outcome reads UNSUPPORTED (not EXCEPTION) and the timing job's
    correctness_timeouts reads the reference's TIMEOUT."""
    from bench import results
    from bench.capabilities._common import correctness_timeouts

    prep = toy_prep()
    problem = specs.load(write_spec(petab_spec))
    correctness, timing = sens_sbml.jobs(problem)
    job = dataclasses.replace(
        correctness, definition={**correctness.definition, "parts": {"bngsim": 2, "amici": 2}},
        parts={"bngsim-000": 1.0, "bngsim-001": 1.0, "amici-000": 1.0, "amici-001": 1.0})
    refusal = ("RuntimeError: UNSUPPORTED: bngsim did not reach a steady state in the "
               "pre-equilibration")
    timeout = "TIMEOUT: no result within the 60 s per-engine budget"
    errors = {"bngsim-001": refusal, "amici-000": timeout}
    chunks = _fake_chunks(prep, "bngsim", 2)

    def run_chunk(prep_, name, label, conds, budget, workdir):
        if label in errors:
            return {"error": errors[label], "seconds": 1.0}
        return {**chunks[int(label.rpartition("-")[2])], "seconds": 1.0}
    monkeypatch.setattr(sens_sbml, "_run_chunk", run_chunk)
    ctx = {"workdir": str(tmp_path / "w"), "results_dir": str(tmp_path / "r"), "key": "k"}
    bn = sens_sbml.engine_output(prep, "bngsim", job, ctx, 60.0)["error"]
    assert bn == f"{refusal} (part bngsim-001)"
    # run_correctness's test for BNGsim's refusal: the error's first two fields.
    assert "UNSUPPORTED" in [f.strip() for f in bn.split(":")[:2]]
    am = sens_sbml.engine_output(prep, "amici", job, ctx, 60.0)["error"]
    assert am == f"{timeout} (part amici-000)"
    path = results.result_path(ctx["results_dir"], timing.requires)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"amici_error": am}), encoding="utf-8")
    assert correctness_timeouts(timing, ctx, sens_sbml.REFERENCES) == {"amici": am}


def test_a_part_run_stores_its_chunk_and_no_result(toy_prep, tmp_path, monkeypatch,
                                                   petab_spec, write_spec):
    from bench import results

    problem = specs.load(write_spec(petab_spec))
    job = sens_sbml.jobs(problem)[0]
    job = dataclasses.replace(job, definition={**job.definition, "parts": {"amici": 2}},
                              parts={"amici-000": 1.0, "amici-001": 1.0})
    prep = toy_prep()
    monkeypatch.setattr(sens_sbml, "prepare", lambda problem, ctx: prep)
    chunks = _fake_chunks(prep, "amici", 2)
    seen = []

    def run_chunk(prep_, name, label, conds, budget, workdir):
        seen.append((name, label, conds))
        return {**chunks[1], "seconds": 3.0}
    monkeypatch.setattr(sens_sbml, "_run_chunk", run_chunk)
    ctx = {"workdir": str(tmp_path / "w"), "results_dir": str(tmp_path / "r"), "key": "k",
           "part": "amici-001", "engine_budget_seconds": 60}
    assert sens_sbml.run(job.as_part("amici-001"), problem, ctx) == {"outcome": "PART_STORED"}
    assert seen == [("amici", "amici-001", [1])]
    rec, arrays = results.read_part(ctx["results_dir"], job, "amici-001", "k")
    assert rec["seconds"] == 3.0 and "harness_source" in rec
    np.testing.assert_allclose(arrays["gradient"], chunks[1]["arrays"]["gradient"])


def test_a_steady_state_summary_counts_and_keeps_the_first_refusals():
    notes = [{"condition": f"c{i}", "converged": True, "method_used": "integration",
              "residual": 1e-12 * i, "n_steps": 100 + i, "sens_dfdp_source": "codegen"}
             for i in range(4)]
    notes += [{"condition": f"r{i}", "refused": "x" * 2000} for i in range(7)]
    s = sens_sbml.steady_summary(notes)
    assert (s["conditions"], s["solved"], s["refused"]) == (11, 4, 7)
    assert [r["condition"] for r in s["refusals"]] == ["r0", "r1", "r2", "r3", "r4"]
    assert len(s["refusals"][0]["reason"]) == 1200
    assert s["max_residual"] == pytest.approx(3e-12)
    assert s["n_steps"] == {"median": 101.5, "max": 103}
    assert s["sens_dfdp_source"] == {"codegen": 4}


GRADIENT_SAMPLE = {"seed": 7, "conditions": 2, "fd_parameters": 1, "gradient": "sample"}


def test_a_sample_can_cover_the_gradient_too(toy_prep):
    prep = toy_prep(GRADIENT_SAMPLE)
    assert prep["gradient_sampled"] and prep["verdict"] == [0, 1]
    assert prep["info"]["sample"]["gradient"] == "the sampled conditions"
    assert sens_sbml.sensitivity_conditions(prep) == {0, 1}
    assert sens_sbml.sensitivity_conditions(toy_prep()) is None
    # A sample of every condition samples nothing: the gradient covers them all.
    every = toy_prep({**GRADIENT_SAMPLE, "conditions": 3})
    assert not every["gradient_sampled"] and every["info"]["sample"]["gradient"] == \
        "every condition"


def test_the_verdicts_conditions_are_dealt_first_so_each_part_gets_its_share():
    prep = {"verdict": [3, 7], "petab": types.SimpleNamespace(conditions=list(range(8)))}
    assert sens_sbml.engine_conditions(prep, "bngsim") == [3, 7, 0, 1, 2, 4, 5, 6]
    assert sens_sbml.engine_chunks(prep, "amici", 2) == [[3, 0, 2, 5], [7, 1, 4, 6]]
    assert sens_sbml.engine_chunks(prep, "fd_roadrunner", 2) == [[3], [7]]


def test_with_a_sampled_gradient_bngsim_differentiates_only_the_sample(toy_prep):
    prep = toy_prep(GRADIENT_SAMPLE)
    om = prep["output_model"]
    chunks = _fake_chunks(prep, "bngsim", 2, plain_outside=True)
    got = sens_sbml.assemble(prep, "bngsim", chunks)["config"]
    rng = np.random.default_rng(3)
    X = [rng.uniform(0.5, 2.0, (c.times.size, 3)) for c in prep["petab"].conditions]
    S = [rng.normal(size=(c.times.size, 3, 2)) for c in prep["petab"].conditions]
    out = om.evaluate(X, S)
    # The likelihood covers every condition, the gradient the sample's rows.
    assert got["llh"] == pytest.approx(om.likelihood(out)["llh"])
    rows = prep["verdict_rows"]
    np.testing.assert_allclose(got["gradient"], om.likelihood(out, rows=rows)["gradient"])
    assert np.all(np.isfinite(got["gradient"]))
    assert got["llh_sampled"] == pytest.approx(om.likelihood(out, rows=rows)["llh"])
    assert got["gradient_of"] == "the sampled conditions' measurements"


def test_with_a_sampled_gradient_amici_solves_the_rest_without_sensitivities(toy_prep,
                                                                           monkeypatch,
                                                                           tmp_path):
    prep = toy_prep(GRADIENT_SAMPLE)
    calls = []
    n_rows = len(prep["petab"].rows)

    class FakeAmici:
        covered = np.ones(2, bool)

        def __init__(self, prep_, workdir, conditions):
            self.conds = conditions

        def run(self, batch, *, full=True, sensitivities=True):
            calls.append((list(batch), full, sensitivities))
            return {"harness_conditions": list(batch), "sens": sensitivities}

        def likelihood(self, res):
            return {"llh": 1.0, "gradient": np.ones(2) if res["sens"] else np.full(2, np.nan)}

        def condition_llh(self, res):
            return {k: 0.5 for k in res["harness_conditions"]}

        def tensors(self, res):
            return ([np.ones((1, 3)) for _ in res["harness_conditions"]],
                    [np.ones((1, 3, 2)) for _ in res["harness_conditions"]])

        def observables(self, res):
            return np.ones(n_rows), np.ones((n_rows, 2))

        def config(self):
            return {}
    monkeypatch.setattr(sens_sbml, "AmiciPetab", FakeAmici)
    arrays = tmp_path / "arrays.npz"
    sens_sbml._chunk_amici(prep, [0, 1, 2], tmp_path, arrays)(lambda msg: None)
    assert calls == [([0, 1], True, True), ([2], False, False)]
    with np.load(arrays) as a:
        np.testing.assert_array_equal(a["gradient"], np.ones(2))
        assert a["s_conditions"].tolist() == [0, 1]


class _Refusal(Exception):
    pass


# bngsim 0.18.0's words where steady_state refuses the sensitivities and names the time
# course as the route left (an isolated-root check), and where it names none (a branch point).
_ROUTE_REFUSAL = ("does not return dY_ss/dp for this model at this steady state. Take the "
                  "columns from a time course with forward sensitivities run to the steady "
                  "state, Simulator(model, sensitivity_params=[...]).run(...), reading "
                  "result.sensitivities at the last time point.")
_BRANCH_REFUSAL = ("steady_state(sensitivity_params=...) does not return dY_ss/dp for this "
                   "model at this steady state: the state sits where a rate law changes "
                   "branch, and the derivative there depends on the side it is approached "
                   "from.")


def _fake_bngsim(steady_reached=True, run_refuses=False, refusal=_ROUTE_REFUSAL):
    """A BngsimPetab on a made-up simulator whose ``steady_state`` refuses
    sensitivities: what the harness asks of BNGsim, and in what order."""
    calls = []

    class Model:
        def set_param(self, p, v):
            calls.append(("set_param", p, v))

        def reset(self):
            calls.append(("reset",))

    class Sim:
        def steady_state(self, **kw):
            calls.append(("steady_state", "sensitivity_params" in kw))
            if "sensitivity_params" in kw:
                raise _Refusal(refusal)
            return types.SimpleNamespace(converged=True, residual=1e-16,
                                         concentrations=np.array([1.0, 2.0, 3.0]))

        def run(self, **kw):
            calls.append(("run", kw["t_span"], kw["steady_state"]))
            if run_refuses:
                raise _Refusal("the time course failed")
            return types.SimpleNamespace(
                time=np.array([0.0, 1e6]), species=np.array([[0.0] * 3, [1.0, 2.0, 3.0]]),
                sensitivities=np.arange(12.0).reshape(2, 3, 2), sensitivity_params=["k1", "k2"],
                solver_stats={"steady_state_reached": steady_reached})

    eng = sens_sbml.BngsimPetab.__new__(sens_sbml.BngsimPetab)
    eng.__dict__.update(
        prep={"petab": types.SimpleNamespace(model={})}, proto={"preeq_max_time": 1e6},
        params=["k1", "k2"], model=Model(),
        sim=Sim(), rtol=1e-8, atol=1e-10, columns=[0, 1, 2], factor=np.ones(3), stats={},
        preeq=[], steady=[], _refusal=_Refusal, _no_sensitivities=None)
    cond = types.SimpleNamespace(id="c1", parameters={"k1": 2.0}, species={},
                                 steady_state=True)
    return eng, cond, calls


def test_a_refused_steady_state_takes_the_time_course_its_refusal_names():
    eng, cond, calls = _fake_bngsim()
    x, s = eng.tensor(eng._condition(cond))
    # The refusal, then the condition set again and run until BNGsim marks it steady.
    assert [c[0] for c in calls] == ["set_param", "reset", "steady_state", "set_param",
                                     "reset", "run"]
    assert calls[-1] == ("run", (0.0, 1e6), True)
    np.testing.assert_array_equal(x, [[1.0, 2.0, 3.0]])
    np.testing.assert_array_equal(s[0], np.arange(6.0, 12.0).reshape(3, 2))
    note = eng.steady[0]
    assert note["sensitivities"] == "time_course" and note["time_course_t_end"] == 1e6
    assert note["steady_state_refused"].startswith("_Refusal: does not return dY_ss/dp")
    assert "refused" not in note


def test_a_refusal_that_names_no_time_course_is_bngsims_refusal():
    # A steady state on a branch point has no derivative: no time course is tried.
    assert sens_sbml.TIME_COURSE_ROUTE in _ROUTE_REFUSAL
    assert sens_sbml.TIME_COURSE_ROUTE not in _BRANCH_REFUSAL
    eng, cond, calls = _fake_bngsim(refusal=_BRANCH_REFUSAL)
    raw = eng._condition(cond)
    assert not any(c[0] == "run" for c in calls)
    assert raw.refused == f"_Refusal: {_BRANCH_REFUSAL}"
    x, s = eng.tensor(raw)
    assert np.isnan(x).all() and np.isnan(s).all()
    note = eng.steady[0]
    assert note["refused"] == raw.refused and "steady_state_refused" not in note
    summary = sens_sbml.steady_summary(eng.steady)
    assert summary["refused"] == 1 and "steady_state_sensitivities_refused" not in summary


@pytest.mark.parametrize("kw, ending", [
    ({"steady_reached": False},
     "-- and the time course with forward sensitivities was not steady at t = 1e+06"),
    ({"run_refuses": True},
     "-- and the time course to the steady state: _Refusal: the time course failed"),
])
def test_a_time_course_that_does_not_reach_the_steady_state_is_bngsims_refusal(kw, ending):
    eng, cond, _ = _fake_bngsim(**kw)
    raw = eng._condition(cond)
    assert raw.refused.startswith("_Refusal: does not return dY_ss/dp")
    assert raw.refused.endswith(ending)
    x, s = eng.tensor(raw)
    assert np.isnan(x).all() and np.isnan(s).all()
    assert eng.steady[0]["refused"] == raw.refused


def test_the_derivation_budget_is_lifted_only_while_the_simulator_is_built(monkeypatch):
    (key, value), = sens_sbml.SENS_DERIV_BUDGET.items()
    assert value == "inf"
    monkeypatch.delenv(key, raising=False)
    with sens_sbml._env(sens_sbml.SENS_DERIV_BUDGET):
        assert sens_sbml.os.environ[key] == "inf"
    assert key not in sens_sbml.os.environ
    # A value the caller set is put back as it was.
    monkeypatch.setenv(key, "30")
    with sens_sbml._env(sens_sbml.SENS_DERIV_BUDGET):
        assert sens_sbml.os.environ[key] == "inf"
    assert sens_sbml.os.environ[key] == "30"


def test_a_steady_state_outside_the_sample_is_solved_without_sensitivities():
    eng, cond, calls = _fake_bngsim()
    x, s = eng.tensor(eng._condition(cond, sens=False))
    assert ("steady_state", False) in calls and not any(c[0] == "run" for c in calls)
    np.testing.assert_array_equal(x, [[1.0, 2.0, 3.0]])
    assert s.shape == (1, 3, 2) and np.isnan(s).all() and not s.flags.writeable
    # One NaN block, shared by every such condition.
    assert eng.tensor(eng._condition(cond, sens=False))[1] is s
    assert eng.steady[0]["sensitivities"] == "none"


# --------------------------------------------------------------------------- #
# The species a condition writes: their sensitivity rows
# --------------------------------------------------------------------------- #
# bngsim 0.19.0's refusal to carry sensitivities across a species written after a run,
# and the error later bngsim raises where a written species' row is not given
# (lanl/bngsim#1950).
NO_SEED_0_19 = ("Simulation failed: carry_sensitivities=True, but no matching "
                "forward-sensitivity seed from a prior phase is available.")
ROW_UNKNOWN = ("run(carry_sensitivities=True), but the carried dx/d\u03b8 row of 'N' is not "
               "known (NaN), as set_concentration() leaves the row of a species it writes "
               "after a sensitivity run.")
# A species in concentration and one in amount, in a compartment of size 2.
WRITTEN_MODEL = {"species": {"A": {"compartment": "cell", "hosu": False},
                             "N": {"compartment": "cell", "hosu": True}},
                 "compartments": {"cell": {"size": 2.0}}}


class _UsageError(Exception):
    pass


def _writing_bngsim(refusal=None, params=("k1", "k2")):
    """A BngsimPetab on a made-up model and simulator that record what the harness
    asks of them, in order; a carried run raises ``refusal`` where one is given."""
    calls = []

    class Model:
        def set_param(self, p, v):
            calls.append(("set_param", p, v))

        def reset(self):
            calls.append(("reset",))

        def set_concentration(self, name, value):
            calls.append(("conc", name, value))

        def declare_ic_sensitivity(self, rows):
            calls.append(("ic", rows))

    class Sim:
        def run(self, **kw):
            steady, carried = bool(kw.get("steady_state")), bool(kw.get("carry_sensitivities"))
            calls.append(("run", steady, carried))
            if carried and refusal is not None:
                raise refusal
            t = [0.0, 1e6] if steady else list(kw["sample_times"])
            return types.SimpleNamespace(
                time=np.array(t), species=np.ones((len(t), 2)),
                sensitivities=np.zeros((len(t), 2, len(params))),
                sensitivity_params=list(params), solver_stats={"steady_state_reached": 1})

    eng = sens_sbml.BngsimPetab.__new__(sens_sbml.BngsimPetab)
    eng.__dict__.update(
        prep={"petab": types.SimpleNamespace(model=WRITTEN_MODEL)},
        proto={"preeq_max_time": 1e6}, params=list(params), model=Model(), sim=Sim(),
        rtol=1e-8, atol=1e-10, columns=[0, 1], factor=np.array([1.0, 2.0]), stats={},
        preeq=[], steady=[], run_stats=[], steady_stats=[], _refusal=_Refusal,
        _no_sensitivities=None, species_index={"A": 0, "N": 1},
        param_name={p: p for p in params})
    return eng, calls


# After a pre-equilibration, c2 sets A to a number and N (an amount) to k2's value.
RESET = Condition(sim="c2", preeq="c1", times=np.array([1.0, 2.0]), parameters={"k1": 3.0},
                  preeq_parameters={"k1": 1.0}, species={"A": 3.0, "N": 0.5},
                  preeq_species={}, species_parameters={"N": "k2"})


def test_a_species_reset_after_a_pre_equilibration_gets_its_row_before_the_carried_run():
    eng, calls = _writing_bngsim()
    eng._condition(RESET)
    i = calls.index(("run", True, False))  # the pre-equilibration
    # The simulation condition's parameters, its species, each written species' new row
    # (a number's zero, and 1 over the compartment's size for an amount set to k2:
    # bngsim's state is its concentration), then the run carried from the
    # pre-equilibration.
    assert calls[i + 1:] == [("set_param", "k1", 3.0), ("conc", "A", 3.0), ("conc", "N", 0.25),
                             ("ic", {"A": {}, "N": {"k2": 0.5}}), ("run", False, True)]


def test_a_species_set_after_reset_gets_its_initial_row():
    # Without a pre-equilibration the row is the written species' initial condition:
    # bngsim reads a value set by hand as a number, whatever parameter it came from.
    eng, calls = _writing_bngsim()
    fresh = dataclasses.replace(RESET, preeq=None, preeq_parameters=None,
                                species={"A": 0.5, "N": 4.0},
                                species_parameters={"A": "k2", "N": "A0"})
    eng._condition(fresh)
    # A parameter outside the sensitivity set (A0) is no column: its row is zero.
    assert calls == [("set_param", "k1", 3.0), ("reset",), ("conc", "A", 0.5), ("conc", "N", 2.0),
                     ("ic", {"A": {"k2": 1.0}, "N": {}}), ("run", False, False)]
    # A plain solve has no row to give.
    eng, calls = _writing_bngsim(params=())
    eng._condition(fresh)
    assert not [c for c in calls if c[0] == "ic"]


def test_bngsim_0_19_refusing_to_carry_across_a_reset_is_unsupported_in_its_own_words():
    eng, calls = _writing_bngsim(refusal=_Refusal(NO_SEED_0_19))
    with pytest.raises(RuntimeError) as err:
        eng._condition(RESET)
    assert str(err.value) == (
        f"UNSUPPORTED: bngsim will not carry forward sensitivities across the species reset "
        f"of the simulation condition 'c2' (['A', 'N']) after its pre-equilibration 'c1': "
        f"{NO_SEED_0_19}")
    assert isinstance(err.value.__cause__, _Refusal)
    assert ("ic", {"A": {}, "N": {"k2": 0.5}}) in calls


@pytest.mark.parametrize("refusal", [_UsageError(ROW_UNKNOWN), _Refusal("the run failed")])
def test_any_other_failure_of_the_carried_run_is_not_unsupported(refusal):
    # Later bngsim raises ROW_UNKNOWN only where the harness gave no row: a harness
    # mistake, which must not be published as a BNGsim gap.
    eng, _ = _writing_bngsim(refusal=refusal)
    with pytest.raises(type(refusal)) as err:
        eng._condition(RESET)
    assert err.value is refusal


def _renaming_bngsim(monkeypatch, ids=True):
    """A BngsimPetab built on a made-up bngsim 0.20.0 that renamed the SBML species
    ``null`` and parameter ``time`` (``_ant_null``, ``_ant_time``: words its expression
    evaluator keeps for itself), as species_names, param_names and a result's
    sensitivity_params report them; describe(limit=None) gives each its SBML id
    (``ids`` False: an older bngsim, which gives none). It records the calls."""
    calls = []

    class Model:
        species_names = ["A", "_ant_null"]
        param_names = ["k1", "_ant_time", "cell"]

        def describe(self, *, limit=50):
            assert limit is None
            calls.append(("describe",))

            def entry(name, sid):
                return {"name": name, "id": sid} if ids else {"name": name}

            return {"species": [{"name": "A"}, entry("_ant_null", "null")],
                    "parameters": [{"name": "k1"}, entry("_ant_time", "time")]}

        def set_param(self, p, v):
            calls.append(("set_param", p, v))

        def reset(self):
            calls.append(("reset",))

        def set_concentration(self, name, value):
            calls.append(("conc", name, value))

        def declare_ic_sensitivity(self, rows):
            calls.append(("ic", rows))

    class Simulator:
        def __init__(self, model, method, **kw):
            self.params = kw.get("sensitivity_params", [])

        def run(self, **kw):
            t = list(kw["sample_times"])
            return types.SimpleNamespace(
                time=np.array(t), species=np.ones((len(t), 2)),
                sensitivities=np.zeros((len(t), 2, 2)), sensitivity_params=["k1", "_ant_time"],
                solver_stats={})

    # No ExactAtol: BNGsim is given a plain float atol (sens.bngsim_atol).
    mod = types.ModuleType("bngsim")
    mod.Model = types.SimpleNamespace(from_sbml=lambda path: Model())
    mod.Simulator = Simulator
    monkeypatch.setitem(sys.modules, "bngsim", mod)
    model = {"species": {"A": {"compartment": "cell", "hosu": False},
                         "null": {"compartment": "cell", "hosu": False}},
             "compartments": {"cell": {"size": 1.0}}}
    prep = {"proto": {"rtol": 1e-8, "atol": 1e-10, "preeq_max_time": 1e6},
            "params": ["k1", "time"], "files": {"sbml": Path("model.xml")},
            "states": ["A", "null"], "amount_factor": np.ones(2),
            "petab": types.SimpleNamespace(model=model)}
    return sens_sbml.BngsimPetab(prep), calls


def test_bngsim_addresses_a_species_and_parameter_it_renamed_by_their_new_names(monkeypatch):
    eng, calls = _renaming_bngsim(monkeypatch)
    assert eng.columns == [0, 1]
    assert eng.param_name == {"k1": "k1", "time": "_ant_time"}
    cond = Condition(sim="c1", preeq=None, times=np.array([1.0, 2.0]),
                     parameters={"time": 0.5}, preeq_parameters=None, species={"null": 2.0},
                     preeq_species={}, species_parameters={"null": "time"})
    x, s = eng.tensor(eng._condition(cond))
    # set_param and set_concentration read the SBML id; declare_ic_sensitivity reads
    # BNGsim's names alone; the result's sensitivity_params are its names.
    assert [c for c in calls if c[0] != "describe"] == [
        ("set_param", "time", 0.5), ("reset",), ("conc", "null", 2.0),
        ("ic", {"_ant_null": {"_ant_time": 1.0}})]
    assert x.shape == (2, 2) and s.shape == (2, 2, 2)


def test_bngsim_takes_atol_as_its_own_per_species_float_on_the_sbml(monkeypatch):
    # As on the plain SBML path: ExactAtol(1e-12) let BNGsim miss a 1.4e-9 species of
    # BIOMD0000000362 by 1% of its peak in the amici-sens-sbml sweep (sens 4).
    eng, _ = _renaming_bngsim(monkeypatch)
    assert type(eng.atol) is float and eng.atol == 1e-10
    seen, run = [], eng.sim.run
    eng.sim.run = lambda **kw: seen.append(kw) or run(**kw)
    cond = Condition(sim="c1", preeq=None, times=np.array([1.0, 2.0]), parameters={},
                     preeq_parameters=None, species={}, preeq_species={},
                     species_parameters={})
    eng.tensor(eng._condition(cond))
    assert seen and all(type(kw["atol"]) is float and kw["atol"] == 1e-10 for kw in seen)
    eng.sim.has_analytic_sens_rhs, eng.sim.sens_rhs_decline_reason = True, None
    assert eng.config()["atol"] == sens.ATOL_FLOAT == "float (per-species ceiling)"


def test_an_older_bngsim_that_names_no_ids_reports_the_state_species_missing(monkeypatch):
    with pytest.raises(RuntimeError, match=r"BNGsim reports no species for 1 state species "
                                           r"\(e.g. \['null'\]\)"):
        _renaming_bngsim(monkeypatch, ids=False)


def test_the_finite_differences_move_a_species_whose_cell_names_the_moved_parameter():
    # N starts at k2's value, so a step in k2 moves N's start too; a step in k1 does not.
    sets = []

    class RR(dict):
        def __setitem__(self, k, v):
            sets.append((k, v))
            super().__setitem__(k, v)

        def resetAll(self):
            sets.append("resetAll")

        def reset(self):
            sets.append("reset")

        def simulate(self, *a, times=None):
            return np.zeros((len(times) if times is not None else 2, 3))

    eng = sens_sbml.RoadRunnerPetab.__new__(sens_sbml.RoadRunnerPetab)
    eng.__dict__.update(prep={"petab": types.SimpleNamespace(model=WRITTEN_MODEL),
                              "proto": {"preeq_max_time": 1e6}},
                        rr=RR(), preeq_residual=[], steady_residual=[])
    eng._residual = lambda: 0.0
    eng.solve(RESET, {"k2": 0.6})
    # N is an amount (libRoadRunner's own unit for it), A a concentration.
    assert sets[sets.index("reset") + 1:] == [("k1", 3.0), ("k2", 0.6), ("[A]", 3.0), ("N", 0.6)]
    sets.clear()
    eng.solve(RESET, {"k1": 1.1})
    assert sets[-2:] == [("[A]", 3.0), ("N", 0.5)]
    sets.clear()
    fresh = dataclasses.replace(RESET, preeq=None, preeq_parameters=None)
    eng.solve(fresh, {"k2": 0.6})
    assert sets == ["resetAll", ("k1", 3.0), ("k2", 0.6), "reset", ("[A]", 3.0), ("N", 0.6)]


def test_a_steady_state_summary_counts_refusals_and_sensitivities():
    notes = [{"condition": "a", "sensitivities": "steady_state", "converged": True},
             {"condition": "b", "sensitivities": "steady_state",
              "refused": "SimulationError: no dY_ss/dp"},
             {"condition": "c", "sensitivities": "none", "converged": True}]
    s = sens_sbml.steady_summary(notes)
    assert (s["solved"], s["refused"]) == (2, 1)
    assert s["sensitivities"] == {"steady_state": 2, "none": 1}
    assert s["refusals"] == [{"condition": "b", "reason": "SimulationError: no dY_ss/dp"}]


def test_a_steady_state_summary_counts_where_the_sensitivities_came_from():
    notes = [{"condition": "a", "sensitivities": "steady_state", "converged": True},
             {"condition": "b", "sensitivities": "time_course", "time_course_t_end": 9.0,
              "steady_state_refused": "SimulationError: no dY_ss/dp"},
             {"condition": "c", "sensitivities": "none", "converged": True}]
    s = sens_sbml.steady_summary(notes)
    assert (s["solved"], s["refused"]) == (3, 0)
    assert s["sensitivities"] == {"steady_state": 1, "time_course": 1, "none": 1}
    assert s["steady_state_sensitivities_refused"] == 1
    assert s["steady_state_refusals"] == [{"condition": "b",
                                           "reason": "SimulationError: no dY_ss/dp"}]
    assert s["max_time_course_t_end"] == 9.0


def test_without_a_sample_the_verdict_reads_every_condition(toy_prep):
    prep = toy_prep()
    assert prep["verdict"] == [0, 1, 2] and prep["verdict_rows"] == [0, 1, 2, 3, 4]
    assert not prep["sampled_conditions"] and not prep["sampled_fd"]
    assert prep["fd_params"] == ["k1", "k2"] and "sample" not in prep["info"]


def test_a_sample_sets_the_verdicts_conditions_and_the_moved_parameters(toy_prep):
    # Seed 4 draws c1 of (c1, c2, c1:c2) and k2 of (k1, k2).
    prep = toy_prep({"seed": 4, "conditions": 1, "fd_parameters": 1})
    pp = prep["petab"]
    assert [pp.conditions[k].id for k in prep["verdict"]] == ["c1"]
    assert prep["fd_params"] == ["k2"] and prep["sampled_conditions"] and prep["sampled_fd"]
    assert prep["verdict_rows"] == [0, 1, 2]
    # The outputs' time axis is c1's alone, and only its rows have observable cells;
    # its replicate row (2, at t = 1 like row 1) is not read.
    assert [t.tolist() for t in prep["times"]] == [[1.0, 2.0]]
    assert prep["cells"] == [(0, 1, 0), (1, 0, 0)]
    assert prep["info"]["sample"] == {
        "seed": 4, "drawn": "the first k of each list ranked by sha256 of '<seed>:<id>'",
        "conditions": ["c1"], "of_conditions": 3, "fd_parameters": ["k2"], "of_parameters": 2,
        "gradient": "every condition"}
    assert not prep["gradient_sampled"]


def test_a_parameter_the_finite_differences_did_not_move_is_not_judged(toy_prep):
    # Seed 7 draws c1 and c2 of three conditions, and k2 of (k1, k2).
    prep = toy_prep({"seed": 7, "conditions": 2, "fd_parameters": 1})
    pp, om = prep["petab"], prep["output_model"]
    assert prep["verdict"] == [0, 1] and prep["fd_params"] == ["k2"]
    rng = np.random.default_rng(3)
    X = [rng.uniform(0.5, 2.0, (c.times.size, 3)) for c in pp.conditions]
    S = [rng.normal(size=(c.times.size, 3, 2)) for c in pp.conditions]
    out = om.evaluate(X, S)
    sig, y = sens_sbml.output_tensors(prep, X, S, out["y"], out["sy"])
    assert sig.shape == (3, 3 + len(prep["observables"]), 2)  # c1's two times, c2's one
    bn = sens_sbml.Run(sig, y, np.ones(2, bool))
    # The finite differences ran c1 and c2 only, and moved k2 only: k1's column is NaN.
    moved = np.array([False, True])
    Xf = [X[0], X[1], None]
    Sf = [np.where(moved, S[0], np.nan), np.where(moved, S[1], np.nan), None]
    of = om.evaluate(Xf, Sf, rows=prep["verdict_rows"])
    sig_f, y_f = sens_sbml.output_tensors(prep, Xf, Sf, of["y"], of["sy"])
    fd = sens_sbml.Run(sig_f, y_f, moved, np.zeros_like(sig_f))
    c = sens_sbml.judge(bn, fd, atol=1e-10)
    assert c.passed and not c.judged[:, 0].any() and c.judged[:, 1].any()
    s = sens_sbml.summary(c, prep, bn, fd)
    assert s["params_judged"] == ["k2"] and s["worst"]["condition"] in ("c1", "c2")


def test_libroadrunner_refutes_an_amici_likelihood_only_where_it_solved():
    refuted = sens_sbml.amici_llh_refuted
    assert refuted({"llh_vs_fd_roadrunner_nominal": {"passed": True}})
    assert not refuted({"llh_vs_fd_roadrunner_nominal": {"passed": False}})
    assert not refuted({"llh_vs_fd_roadrunner_nominal": {"passed": None}})
    assert not refuted({})
    # With a sample, libRoadRunner solved the sampled conditions only: AMICI must
    # disagree with BNGsim there, and agree on the rest, which no third engine solved.
    for sampled, rest, want in ((False, True, True), (True, True, False),
                                (False, False, False), (True, False, False)):
        assert refuted({"llh_vs_fd_roadrunner_nominal": {"passed": True},
                        "llh_vs_amici_sampled": {"passed": sampled},
                        "llh_vs_amici_unsampled": {"passed": rest}}) is want


@pytest.fixture
def toy_job(toy_prep, tmp_path, petab_spec, write_spec, monkeypatch):
    """``sens_sbml.run_correctness`` on the toy problem, every engine's output the same
    unless ``edit(outputs, prep)`` changes one."""
    def run(sample, edit=lambda outputs, prep: None):
        prep = toy_prep(sample)
        om = prep["output_model"]
        rng = np.random.default_rng(3)
        X = [rng.uniform(0.5, 2.0, (c.times.size, 3)) for c in prep["petab"].conditions]
        S = [rng.normal(size=(c.times.size, 3, 2)) for c in prep["petab"].conditions]
        out = om.evaluate(X, S)
        lik = om.likelihood(out)
        sig, y = sens_sbml.output_tensors(prep, X, S, out["y"], out["sy"])
        packed = np.concatenate([sig, y[:, :, None]], axis=2)
        part = om.likelihood(out, rows=prep["verdict_rows"])["llh"]
        moved = [p in prep["fd_params"] for p in prep["params"]]
        fd_sig = np.where(np.array(moved), sig, np.nan)

        def output(trajectory, **config):
            return {"trajectory": trajectory, "seconds": 0.0, "config": {
                "llh": lik["llh"], "llh_sampled": part, "gradient": lik["gradient"].tolist(),
                "gradient_magnitude": lik["gradient_magnitude"].tolist(), **config}}

        outputs = {name: output(packed.copy()) for name in sens_sbml.CONFIGURATIONS}
        outputs["amici"] = output(packed.copy(), covered=[True, True])
        outputs["fd_roadrunner"] = output(
            np.concatenate([fd_sig, fd_sig, y[:, :, None]], axis=2), covered=moved,
            llh=part if prep["sampled_conditions"] else lik["llh"])
        edit(outputs, prep)
        monkeypatch.setattr(sens_sbml, "engine_output",
                            lambda prep, name, job, ctx, budget: outputs[name])
        data = {**petab_spec, "protocol": {"sens": dict(petab_spec["protocol"]["sens"])}}
        if sample:
            data["protocol"]["sens"]["sample"] = sample
        problem = specs.load(write_spec(data))
        return sens_sbml.run_correctness(sens_sbml.jobs(problem)[0], problem,
                                         {"workdir": str(tmp_path), "engine_budget_seconds": 60})
    return run


ONE_CONDITION = {"seed": 4, "conditions": 1, "fd_parameters": 1}  # c1 and k2
ONE_FD_PARAMETER = {"seed": 4, "fd_parameters": 1}  # every condition, k2


def _amici_llh(whole, sampled):
    def edit(outputs, prep):
        outputs["amici"]["config"]["llh"] += whole
        outputs["amici"]["config"]["llh_sampled"] += sampled
    return edit


def _amici_k2_wrong(outputs, prep):
    """AMICI's k2 columns, which the finite differences vouch for BNGsim on."""
    outputs["amici"]["trajectory"][:, :, prep["params"].index("k2")] *= 1.5


def _gradient(outputs, prep, names, param):
    for name in names:
        config = outputs[name]["config"]
        config["gradient"][prep["params"].index(param)] += \
            50.0 * max(abs(x) for x in config["gradient_magnitude"])


def test_a_sampled_job_on_agreeing_engines_is_a_pass(toy_job):
    for sample in (None, ONE_CONDITION, ONE_FD_PARAMETER):
        assert toy_job(sample)["outcome"] == "PASS"


def test_a_likelihood_disagreement_outside_the_sample_is_not_refuted(toy_job):
    # The whole disagreement is AMICI's on the sampled rows: libRoadRunner refutes it.
    assert toy_job(ONE_CONDITION, _amici_llh(-0.01, -0.01))["outcome"] == "REFERENCE_FAILED"
    # 100 more on the rows libRoadRunner did not solve: nobody refutes that.
    rec = toy_job(ONE_CONDITION, _amici_llh(-100.01, -0.01))
    checks = rec["measurements"]["problem_checks"]
    assert rec["outcome"] == "DIFF" and checks["llh_vs_amici_unsampled"]["passed"] is False


def test_a_gradient_disagreement_with_sampled_conditions_is_not_excused(toy_job):
    def edit(outputs, prep):  # AMICI's own gradient in k2 goes with its columns
        _amici_k2_wrong(outputs, prep)
        _gradient(outputs, prep, ["amici"], "k2")
    rec = toy_job(ONE_CONDITION, edit)
    assert rec["verdicts"]["amici"]["refuted_by"] == ["fd_roadrunner"]
    assert rec["outcome"] == "DIFF"
    # The record says the disagreement is all in the refuted parameters' components.
    assert rec["measurements"]["problem_checks"][
        "gradient_vs_amici_unrefuted_parameters"]["passed"] is True


def test_with_every_condition_a_refutation_excuses_only_its_own_parameters_gradient(toy_job):
    def own(outputs, prep):
        _amici_k2_wrong(outputs, prep)
        _gradient(outputs, prep, ["amici"], "k2")
    assert toy_job(ONE_FD_PARAMETER, own)["outcome"] == "REFERENCE_FAILED"

    def other(outputs, prep):  # and BNGsim's gradient in k1, whose columns nobody refuted
        _amici_k2_wrong(outputs, prep)
        _gradient(outputs, prep, list(sens_sbml.CONFIGURATIONS), "k1")
    assert toy_job(ONE_FD_PARAMETER, other)["outcome"] == "DIFF"


def test_the_second_configurations_likelihood_and_gradient_are_checked_with_a_sample(toy_job):
    second = next(n for n in sens_sbml.CONFIGURATIONS
                  if n != sens_sbml.DEFAULT_CONFIGURATION)

    def llh(outputs, prep):
        outputs[second]["config"]["llh"] -= 100.0

    def gradient(outputs, prep):
        _gradient(outputs, prep, [second], "k1")
    for edit in (llh, gradient):
        assert toy_job(ONE_CONDITION, edit)["outcome"] == "DIFF"
        # With every condition compared the columns carry the check.
        assert toy_job(ONE_FD_PARAMETER, edit)["outcome"] == "PASS"
        assert toy_job(None, edit)["outcome"] == "PASS"


def test_a_published_row_says_its_verdict_was_sampled(toy_job, petab_spec, write_spec):
    job = sens_sbml.jobs(specs.load(write_spec(petab_spec)))[0]
    assert gather._row(job, toy_job(ONE_CONDITION), True)["sample"] == {
        "conditions": 1, "of_conditions": 3, "fd_parameters": 1, "of_parameters": 2}
    assert "sample" not in gather._row(job, toy_job(None), True)
    row = gather._row(job, toy_job({**ONE_CONDITION, "gradient": "sample"}), True)
    assert row["sample"]["gradient"] == "sample"

    # A DIFF of the second configuration's likelihood is named in its row.
    second = next(n for n in sens_sbml.CONFIGURATIONS
                  if n != sens_sbml.DEFAULT_CONFIGURATION)

    def llh(outputs, prep):
        outputs[second]["config"]["llh"] -= 100.0
    row = gather._row(job, toy_job(ONE_CONDITION, llh), True)
    assert row["outcome"] == "DIFF" and row["configurations"][second]["passed"] is False
    row = gather._row(job, toy_job(ONE_CONDITION), True)
    assert row["configurations"][second]["passed"] is True


def test_the_gradient_is_judged_against_its_own_size_not_a_cancelled_sum():
    scales = np.ones(2)
    # Near the fitted point the gradient is a small sum of large contributions; an
    # integration error far below the contributions is not a disagreement.
    bn, ref = np.array([1e-5, 2e-5]), np.array([1.2e-5, 2.1e-5])
    assert sens_sbml.gradient_check(bn, ref, scales, ["a", "b"])["passed"] is False
    ok = sens_sbml.gradient_check(bn, ref, scales, ["a", "b"], np.array([1.0, 0.5]))
    assert ok["passed"] is True and ok["semi_scaled_size"] == 1.0


# --------------------------------------------------------------------------- #
# The committed suite
# --------------------------------------------------------------------------- #
def _members():
    return specs.suite_members(specs.load_all(REPO / "problems")).get("sens-sbml", [])


def test_the_suite_has_ten_petab_members_at_the_pinned_commit():
    ms = _members()
    assert len(ms) == specs.SUITE_SIZE
    for m in ms:
        assert m.source["repo"] == "Benchmarking-Initiative/Benchmark-Models-PEtab"
        assert m.source["commit"] == "4d2085084b289f6215a95475b1ee639fd7d42283"
        assert set(m.petab) >= set(specs.PETAB_REQUIRED)
        assert all(f["path"].startswith(str(Path(m.source["path"]).parent))
                   for f in m.petab.values())


def _petab_problems():
    """Every sens spec on a PEtab problem: the suite's members and the core problems
    beside them (Isensee 2018, Froehlich 2018)."""
    return [p for p in specs.load_all(REPO / "problems")
            if p.petab and "sens" in (p.capabilities or [])]


def test_the_core_petab_problems_are_checked_too():
    ids = {p.id for p in _petab_problems()}
    assert {m.id for m in _members()} < ids
    assert {"pka_rii_phosphorylation_camp_isensee2018",
            "pan_cancer_drug_response_froehlich2018"} <= ids


@pytest.mark.parametrize("member", [m.id for m in _petab_problems()])
def test_each_petab_specs_sensitivity_set_is_rederived_from_its_pinned_tables(member):
    """D12: the spec writes the sensitivity set down; the pinned tables decide it."""
    m = next(p for p in _petab_problems() if p.id == member)
    cache = REPO / ".cache"
    files = {"sbml": fetch.model_cache_path(m.source, cache)}
    for role, f in m.petab.items():
        files[role] = fetch.model_cache_path({**m.source, "path": f["path"],
                                              "sha256": f["sha256"]}, cache)
    if not all(p.exists() for p in files.values()):
        pytest.skip("the pinned PEtab files are not in the cache (bench fetch-models)")
    for role, p in files.items():
        want = m.source["sha256"] if role == "sbml" else m.petab[role]["sha256"]
        assert fetch.sha256_file(p) == want, role
    pp = PetabProblem(files["sbml"], files["conditions"], files["measurements"],
                      files["observables"], files["parameters"])
    params, _ = pp.sensitivity_parameters()
    assert m.protocol_for("sens")["parameters"] == params
    assert m.size["conditions"] == len(pp.conditions)
    assert m.size["measurements"] == len(pp.rows)


def test_every_sens_sbml_job_selects_by_suite_name():
    problems = specs.load_all(REPO / "problems")
    from bench import cli

    pats = cli._expand_suites(["sens-sbml"], problems)
    chosen = jobs_mod.select(jobs_mod.jobs_for(problems), pats)
    assert len([j for j in chosen if j.kind == "correctness"]) == specs.SUITE_SIZE
    assert all(j.engines == "bngsim-vs-amici-fd_roadrunner" for j in chosen)


# --------------------------------------------------------------------------- #
# Steady states with the real engines
# --------------------------------------------------------------------------- #
# Production of A (scaled by the condition's dose), A -> B, B -> nothing: at steady state
# A = dose k0 / k1 and B = dose k0 / k2, whatever the start.
STEADY_SBML = """<?xml version="1.0" encoding="UTF-8"?>
<sbml xmlns="http://www.sbml.org/sbml/level2/version4" level="2" version="4">
  <model id="steady">
    <listOfCompartments><compartment id="cell" size="1"/></listOfCompartments>
    <listOfSpecies>
      <species id="A" compartment="cell" initialConcentration="0"/>
      <species id="B" compartment="cell" initialConcentration="0"/>
    </listOfSpecies>
    <listOfParameters>
      <parameter id="k0" value="1"/>
      <parameter id="k1" value="1"/>
      <parameter id="k2" value="1"/>
      <parameter id="dose" value="1"/>
    </listOfParameters>
    <listOfReactions>
      <reaction id="r0" reversible="false">
        <listOfProducts><speciesReference species="A"/></listOfProducts>
        <kineticLaw><math xmlns="http://www.w3.org/1998/Math/MathML">
          <apply><times/><ci>cell</ci><ci>dose</ci><ci>k0</ci></apply>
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
        <kineticLaw><math xmlns="http://www.w3.org/1998/Math/MathML">
          <apply><times/><ci>cell</ci><ci>k2</ci><ci>B</ci></apply>
        </math></kineticLaw>
      </reaction>
    </listOfReactions>
  </model>
</sbml>
"""
STEADY_TABLES = {
    "parameters": "parameterId\tparameterScale\tlowerBound\tupperBound\tnominalValue\testimate\n"
                  "k0\tlog10\t0.01\t100\t2\t1\nk1\tlog10\t0.01\t100\t0.5\t1\n"
                  "k2\tlog10\t0.01\t100\t0.25\t1\nsd\tlin\t0.01\t10\t0.5\t0\n",
    "conditions": "conditionId\tdose\nlow\t1\nhigh\t2\ncourse\t0.5\n",
    # Two conditions at steady state, and one time course beside them.
    "measurements": "observableId\tsimulationConditionId\tmeasurement\ttime\tnoiseParameters\n"
                    "obs_A\tlow\t3.9\tinf\tsd\nobs_B\tlow\t8.3\tinf\tsd\n"
                    "obs_A\thigh\t8.2\tinf\tsd\nobs_B\tcourse\t0.4\t2\tsd\n"
                    "obs_A\tcourse\t0.7\t1\tsd\n",
    "observables": "observableId\tobservableFormula\tnoiseFormula\n"
                   "obs_A\tA\tnoiseParameter1_obs_A\nobs_B\tB\tnoiseParameter1_obs_B\n",
}


@pytest.fixture
def steady_problem(tmp_path, spec_data, write_spec, monkeypatch):
    d = tmp_path / "steady"
    d.mkdir()
    files = {"sbml": d / "model.xml"}
    files["sbml"].write_text(STEADY_SBML, encoding="utf-8")
    for role, text in STEADY_TABLES.items():
        files[role] = d / f"{role}.tsv"
        files[role].write_text(text, encoding="utf-8")
    spec_data["layer"] = "core"
    spec_data["source"] = dict(spec_data["source"], path="Benchmark-Models/S/model.xml",
                               format="sbml")
    spec_data["petab"] = {role: {"path": f"Benchmark-Models/S/{role}.tsv", "sha256": "c" * 64}
                          for role in STEADY_TABLES}
    spec_data["verification"] = {"kind": "author_file", "evidence": "closed form"}
    spec_data["capabilities"] = ["sens"]
    spec_data["protocol"] = {"sens": {"rtol": 1e-8, "atol": 1e-10,
                                      "parameters": ["k0", "k1", "k2"]}}
    spec_data["size"] = {"species": 2, "reactions": 3, "conditions": 3,
                         "steady_state_conditions": 2}
    monkeypatch.setattr(sens_sbml, "_fetch_petab", lambda *_: files)
    return specs.load(write_spec(spec_data))


@pytest.mark.integration
def test_bngsims_steady_state_sensitivities_are_the_closed_form(steady_problem, tmp_path):
    prep = sens_sbml.prepare(steady_problem, {"workdir": str(tmp_path)})
    assert prep["steady"] == [True, True, False]
    eng = sens_sbml.BngsimPetab(prep)
    got = {k: (x, s) for k, x, s in eng.stream([0, 1])}
    k0, k1, k2 = 2.0, 0.5, 0.25
    for k, dose in ((0, 1.0), (1, 2.0)):
        x, s = got[k]
        np.testing.assert_allclose(x, [[dose * k0 / k1, dose * k0 / k2]], rtol=1e-6)
        want = [[dose / k1, -dose * k0 / k1 ** 2, 0.0], [dose / k2, 0.0, -dose * k0 / k2 ** 2]]
        np.testing.assert_allclose(s[0], want, rtol=1e-6, atol=1e-9)
    notes = eng.config()["steady_state_conditions"]
    assert [n["condition"] for n in notes] == ["low", "high"]
    assert all(n["converged"] and "refused" not in n for n in notes)


@pytest.mark.integration
def test_a_problem_with_steady_states_passes_against_amici_and_the_finite_differences(
        steady_problem, tmp_path):
    corr = sens_sbml.jobs(steady_problem)[0]
    rec = sens_sbml.run(corr, steady_problem, {"workdir": str(tmp_path),
                                               "engine_budget_seconds": 900})
    assert rec["outcome"] == "PASS", json.dumps(rec, default=str)[:3000]
    m = rec["measurements"]
    # Both configurations ran: one condition is a time course.
    assert set(m["configurations"]) == {"bngsim_simultaneous"}
    for name in ("bngsim", "amici"):
        s = m["steady_state"][name]
        assert (s["conditions"], s["solved"], s["refused"]) == (2, 2, 0), name
    amici = m["references"]["amici"]
    # AMICI integrated both steady states, the state and the sensitivities, with no Newton
    # solve: its modes are integrationOnly, and each steady state's statuses name only its
    # integration.
    assert amici["steady_state_modes"] == {"computation": "integrationOnly",
                                           "sensitivity": "integrationOnly"}
    assert amici["steady_state_tolerance_factor"] == 1e-3
    assert amici["steady_state_sensi_tolerance_factor"] == 100.0
    assert m["steady_state"]["amici"]["method_used"] == {"integration": 2}
    assert m["references"]["fd_roadrunner"]["steady_state_max_scaled_rate"] < 1e-6
    # The counters cover the same work for both (#106): one time course, and the two
    # solves to a steady state apart (BNGsim's steady_state integrates by default).
    b, a = m["bngsim"], m["references"]["amici"]
    assert b["solver_stats"]["solves"] == a["solver_stats"]["solves"] == 1
    assert b["steady_solver_stats"]["solves"] == a["steady_solver_stats"]["solves"] == 2
    assert b["steady_solver_stats"]["n_steps"] > 0 and a["steady_solver_stats"]["n_steps"] > 0
    checks = m["problem_checks"]
    assert checks["llh_vs_amici"]["passed"] and checks["gradient_vs_amici"]["passed"]
    assert checks["llh_vs_fd_roadrunner_nominal"]["passed"]
    json.dumps(rec, allow_nan=False, default=str)


@pytest.mark.integration
def test_amici_takes_its_steady_state_settings_from_the_harness(steady_problem, tmp_path,
                                                                monkeypatch):
    # Settings other than AMICI's defaults come back from AMICI's model and solver as set.
    prep = sens_sbml.prepare(steady_problem, {"workdir": str(tmp_path)})
    monkeypatch.setattr(sens_sbml, "AMICI_STEADY_STATE", {
        "tolerance_factor": 1e-2, "computation_mode": "integrateIfNewtonFails",
        "sensitivity_mode": "newtonOnly"})
    eng = sens_sbml.AmiciPetab(prep, tmp_path / "amici")
    assert eng.steady_modes() == {"computation": "integrateIfNewtonFails",
                                  "sensitivity": "newtonOnly"}
    solver = eng._solver(eng._ss.SensitivityMethod.forward)
    assert solver.get_steady_state_tolerance_factor() == 1e-2


@pytest.mark.integration
def test_the_time_course_route_gives_the_steady_states_sensitivities(steady_problem, tmp_path):
    # The route the harness takes where steady_state refuses the sensitivities, taken
    # here where it does not: the same columns, from the closed form.
    prep = sens_sbml.prepare(steady_problem, {"workdir": str(tmp_path)})
    eng = sens_sbml.BngsimPetab(prep)
    cond = prep["petab"].conditions[1]
    x, s = eng.tensor(eng._time_course_to_steady(cond, {"condition": cond.id,
                                                         "steady_state_refused": "test"}))
    k0, k1, k2, dose = 2.0, 0.5, 0.25, 2.0
    np.testing.assert_allclose(x, [[dose * k0 / k1, dose * k0 / k2]], rtol=1e-5)
    want = [[dose / k1, -dose * k0 / k1 ** 2, 0.0], [dose / k2, 0.0, -dose * k0 / k2 ** 2]]
    np.testing.assert_allclose(s[0], want, rtol=1e-5, atol=1e-7)
    note = eng.steady[-1]
    assert note["sensitivities"] == "time_course" and note["steady_state_reached"]
    # Only the last output point is checked for the steady state, so the run ends there.
    assert note["time_course_t_end"] == prep["proto"]["preeq_max_time"]
    # Built with the derivation budget lifted, and the record says so.
    config = eng.config()
    assert config["sens_deriv_budget"] == sens_sbml.SENS_DERIV_BUDGET
    assert config["analytic_sensitivity_rhs"]


@pytest.mark.integration
def test_a_condition_on_the_time_course_route_is_timed_once(steady_problem, tmp_path,
                                                             monkeypatch):
    # BNGsim's steady_state made to refuse high's sensitivities, so its time course
    # gives them; high is then run once by each engine and the rounds repeat low and
    # course.
    real_steady, real_run = sens_sbml.BngsimPetab._steady_state, sens_sbml.BngsimPetab.run

    def refuse_high(self, cond, sens=True):
        if cond.id == "high" and sens and self.params:
            return self._time_course_to_steady(
                cond, {"condition": cond.id, "steady_state_refused": "refused for the test"})
        return real_steady(self, cond, sens)
    calls = []

    def run(self, conditions=None):
        calls.append((self.method, list(conditions)))
        return real_run(self, conditions)
    monkeypatch.setattr(sens_sbml.BngsimPetab, "_steady_state", refuse_high)
    monkeypatch.setattr(sens_sbml.BngsimPetab, "run", run)
    timing = sens_sbml.jobs(steady_problem)[1]
    timing = dataclasses.replace(timing, definition={**timing.definition, "timing": {
        "warmup_rounds": 1, "min_rounds": 2, "max_rounds": 2, "budget_seconds": 0.0}})
    rec = sens_sbml.run(timing, steady_problem, {"workdir": str(tmp_path)})
    assert rec["outcome"] == "PASS", json.dumps(rec, default=str)[:3000]
    m = rec["measurements"]
    once = m["timed_once"]
    assert once["conditions"] == ["high"] and once["method"] == sens_sbml.TIMED_ONCE
    assert {"bngsim", "bngsim_simultaneous", "bngsim_ode", "amici", "roadrunner"} <= set(m["times"])
    assert set(once["seconds"]) == set(m["times"])
    assert all(s > 0 for s in once["seconds"].values())
    # Each engine's time: its run of high, added to each of its rounds.
    for name, s in m["times"].items():
        rounds = m["repetitions"]["engines"][name]["seconds"]
        assert len(rounds) == 2
        assert s["median_seconds"] == pytest.approx(
            float(np.median([r + once["seconds"][name] for r in rounds])))
    assert m["bngsim"]["steady_state"]["sensitivities"] == {"steady_state": 1,
                                                           "time_course": 1}
    # The default configuration ran high only in its cold run (not through run()); the
    # second configuration and the plain solves ran it once each.
    assert all(ks in ([0, 2], [1]) for _, ks in calls)
    assert sorted(str(method) for method, ks in calls if ks == [1]) == ["None", "simultaneous"]
    assert gather._row(timing, rec, True)["timed_once"] == {
        "conditions": 1, "seconds": once["seconds"]}
    json.dumps(rec, allow_nan=False, default=str)


@pytest.mark.integration
def test_a_sampled_gradient_passes_against_amici(steady_problem, tmp_path):
    # Seed 7 samples low and course: high, a steady state, is solved without
    # sensitivities, and the gradient is that of low's and course's measurements.
    sample = {"seed": 7, "conditions": 2, "fd_parameters": 3, "gradient": "sample"}
    problem = dataclasses.replace(
        steady_problem, protocol={**steady_problem.protocol,
                                  "sens": {**steady_problem.protocol["sens"], "sample": sample}})
    corr = sens_sbml.jobs(problem)[0]
    rec = sens_sbml.run(corr, problem, {"workdir": str(tmp_path),
                                        "engine_budget_seconds": 900})
    assert rec["outcome"] == "PASS", json.dumps(rec, default=str)[:3000]
    m = rec["measurements"]
    assert m["sample"]["conditions"] == ["low", "course"]
    assert m["sample"]["gradient"] == "the sampled conditions"
    checks = m["problem_checks"]
    assert checks["gradient_vs_amici"]["passed"] and checks["llh_vs_amici"]["passed"]
    assert checks["gradient_vs_amici"]["of"] == "the sampled conditions' measurements"
    assert m["bngsim"]["gradient_of"] == m["references"]["amici"]["gradient_of"]
    assert m["steady_state"]["bngsim"]["sensitivities"] == {"steady_state": 1, "none": 1}


# --------------------------------------------------------------------------- #
# A species reset after a pre-equilibration, with the real engines
# --------------------------------------------------------------------------- #
# Production of A (scaled by the condition's dose), A -> B, B -> nothing, B an amount in
# a compartment of size 2: the pre-equilibration at dose 1 ends at A* = k0 / k1 and
# B* = 2 k0 / k2. Then dose 0, and B is set to k0 or to 1.5; A carries over. "fresh" has
# no pre-equilibration: dose 0 and A set to k1.
RESET_SBML = """<?xml version="1.0" encoding="UTF-8"?>
<sbml xmlns="http://www.sbml.org/sbml/level2/version4" level="2" version="4">
  <model id="reset">
    <listOfCompartments><compartment id="cell" size="2"/></listOfCompartments>
    <listOfSpecies>
      <species id="A" compartment="cell" initialConcentration="0"/>
      <species id="B" compartment="cell" initialAmount="0" hasOnlySubstanceUnits="true"/>
    </listOfSpecies>
    <listOfParameters>
      <parameter id="k0" value="1"/>
      <parameter id="k1" value="1"/>
      <parameter id="k2" value="1"/>
      <parameter id="dose" value="1"/>
    </listOfParameters>
    <listOfReactions>
      <reaction id="r0" reversible="false">
        <listOfProducts><speciesReference species="A"/></listOfProducts>
        <kineticLaw><math xmlns="http://www.w3.org/1998/Math/MathML">
          <apply><times/><ci>cell</ci><ci>dose</ci><ci>k0</ci></apply>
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
        <kineticLaw><math xmlns="http://www.w3.org/1998/Math/MathML">
          <apply><times/><ci>k2</ci><ci>B</ci></apply>
        </math></kineticLaw>
      </reaction>
    </listOfReactions>
  </model>
</sbml>
"""
RESET_TABLES = {
    "parameters": "parameterId\tparameterScale\tlowerBound\tupperBound\tnominalValue\testimate\n"
                  "k0\tlog10\t0.01\t100\t2\t1\nk1\tlog10\t0.01\t100\t0.5\t1\n"
                  "k2\tlog10\t0.01\t100\t0.25\t1\nsd\tlin\t0.01\t10\t0.5\t0\n",
    "conditions": "conditionId\tdose\tA\tB\npre\t1\t\t\npulse_k0\t0\t\tk0\n"
                  "pulse\t0\t\t1.5\nfresh\t0\tk1\t\n",
    "measurements": "observableId\tpreequilibrationConditionId\tsimulationConditionId\t"
                    "measurement\ttime\tnoiseParameters\n"
                    "obs_A\t\tfresh\t0.3\t1\tsd\nobs_B\t\tfresh\t0.1\t2\tsd\n"
                    "obs_A\tpre\tpulse_k0\t3\t0.5\tsd\nobs_B\tpre\tpulse_k0\t10\t1\tsd\n"
                    "obs_B\tpre\tpulse_k0\t8\t4\tsd\nobs_A\tpre\tpulse\t3\t0.5\tsd\n"
                    "obs_B\tpre\tpulse\t9\t2\tsd\n",
    "observables": "observableId\tobservableFormula\tnoiseFormula\n"
                   "obs_A\tA\tnoiseParameter1_obs_A\nobs_B\tB\tnoiseParameter1_obs_B\n",
}


@pytest.fixture
def reset_problem(tmp_path, spec_data, write_spec, monkeypatch):
    """The problem of RESET_TABLES, or of its measurement rows that ``keep`` accepts
    and the ``conditions`` table given."""
    spec_data["layer"] = "core"
    spec_data["source"] = dict(spec_data["source"], path="Benchmark-Models/R/model.xml",
                               format="sbml")
    spec_data["petab"] = {role: {"path": f"Benchmark-Models/R/{role}.tsv", "sha256": "c" * 64}
                          for role in RESET_TABLES}
    spec_data["verification"] = {"kind": "author_file", "evidence": "closed form"}
    spec_data["capabilities"] = ["sens"]
    spec_data["protocol"] = {"sens": {"rtol": 1e-10, "atol": 1e-12,
                                      "parameters": ["k0", "k1", "k2"]}}

    def make(keep=lambda row: True, conditions=RESET_TABLES["conditions"]):
        d = tmp_path / "reset"
        d.mkdir(exist_ok=True)
        head, *rows = RESET_TABLES["measurements"].splitlines()
        rows = [r for r in rows if keep(r)]
        tables = {**RESET_TABLES, "measurements": "\n".join([head] + rows) + "\n",
                  "conditions": conditions}
        files = {"sbml": d / "model.xml"}
        files["sbml"].write_text(RESET_SBML, encoding="utf-8")
        for role, text in tables.items():
            files[role] = d / f"{role}.tsv"
            files[role].write_text(text, encoding="utf-8")
        monkeypatch.setattr(sens_sbml, "_fetch_petab", lambda *_: files)
        n_conditions = len({tuple(r.split("\t")[1:3]) for r in rows})
        spec_data["size"] = {"species": 2, "reactions": 3, "conditions": n_conditions}
        return specs.load(write_spec(spec_data))
    return make


def _reset_exact(cid: str, t: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """RESET_SBML's states (A a concentration, B an amount) and their sensitivities to
    k0, k1, k2 at times ``t`` of condition ``cid``, in closed form."""
    k0, k1, k2, size = 2.0, 0.5, 0.25, 2.0
    e1, e2 = np.exp(-k1 * t), np.exp(-k2 * t)
    d = k2 - k1
    g = (e1 - e2) / d  # B's response to a unit pulse of A
    g1, g2 = (g - t * e1) / d, (t * e2 - g) / d  # its derivatives in k1 and k2
    zero = np.zeros_like(t)
    if cid == "fresh":  # A(0) = k1, B(0) = 0
        a, b = k1 * e1, size * k1 ** 2 * g
        da = [zero, e1 * (1 - k1 * t), zero]
        db = [zero, size * (2 * k1 * g + k1 ** 2 * g1), size * k1 ** 2 * g2]
    else:  # A(0) = A* = k0 / k1 carried; B(0) = B0, its row 1 in k0 where it is k0
        b0, db0 = (k0, 1.0) if cid == "pre:pulse_k0" else (1.5, 0.0)
        a = k0 / k1 * e1
        # B's inflow is size k1 A = size k0 e1, whatever k1.
        b = b0 * e2 + size * k0 * g
        da = [e1 / k1, -a * (1 / k1 + t), zero]
        db = [db0 * e2 + size * g, size * k0 * g1, -t * b0 * e2 + size * k0 * g2]
    return np.stack([a, b], axis=1), np.stack([np.stack(da, 1), np.stack(db, 1)], axis=1)


@pytest.mark.integration
def test_bngsim_carries_the_sensitivities_across_a_species_reset_after_a_pre_equilibration(
        reset_problem, tmp_path):
    pytest.importorskip("bngsim")
    prep = sens_sbml.prepare(reset_problem(), {"workdir": str(tmp_path)})
    ids = [c.id for c in prep["petab"].conditions]
    assert ids == ["fresh", "pre:pulse_k0", "pre:pulse"]
    eng = sens_sbml.BngsimPetab(prep)
    for k, cid in enumerate(ids):
        try:
            (x,), (s,) = eng.tensors(eng.run([k]))
        except RuntimeError as exc:
            # A bngsim without lanl/bngsim#1950 (0.19.0) refuses the reset in its own
            # words. Any other failure, such as later bngsim's error for a row the
            # harness did not give, fails the test, and so does a refusal of "fresh".
            if not (cid != "fresh" and re.match(
                    rf"UNSUPPORTED: bngsim will not carry .* {cid.split(':')[1]!r} .*"
                    r"no matching forward-sensitivity seed", str(exc), re.S)):
                raise
            continue
        want_x, want_s = _reset_exact(cid, prep["times"][k])
        np.testing.assert_allclose(x, want_x, rtol=1e-7, err_msg=cid)
        np.testing.assert_allclose(s, want_s, rtol=1e-6, atol=1e-8, err_msg=cid)


@pytest.mark.integration
def test_a_species_reset_after_a_pre_equilibration_is_judged_against_the_references(
        reset_problem, tmp_path):
    # B set to a number after the pre-equilibration. AMICI's importer refuses the other
    # two conditions with it: a condition table with an estimated initial value (B := k0)
    # and a pre-equilibration, and a measurement table that mixes rows with a
    # pre-equilibration and rows without one ("fresh"), which it reads as
    # time-point-specific noise parameters.
    problem = reset_problem(keep=lambda row: "\tpre\tpulse\t" in row,
                            conditions="conditionId\tdose\tB\npre\t1\t\npulse\t0\t1.5\n")
    corr = sens_sbml.jobs(problem)[0]
    rec = sens_sbml.run(corr, problem, {"workdir": str(tmp_path), "engine_budget_seconds": 900})
    if "no matching forward-sensitivity seed" in rec.get("bngsim_error", ""):
        # bngsim 0.19.0's refusal: BNGsim's result. The references still ran, and agree.
        assert rec["outcome"] == "UNSUPPORTED", json.dumps(rec, default=str)[:3000]
        assert rec["bngsim_error"].count("UNSUPPORTED:") == 1
        agreement = rec["measurements"]["references_agreement"]
        assert agreement["amici_vs_fd_roadrunner"]["passed"], agreement
    else:
        assert rec["outcome"] == "PASS", json.dumps(rec, default=str)[:3000]
    assert not [k for k in rec if k.endswith("_error") and k != "bngsim_error"]


# --------------------------------------------------------------------------- #
# Solver counters (solver_stats.csv): the same work counted for every engine
# --------------------------------------------------------------------------- #
def _counting_bngsim():
    """A BngsimPetab on a made-up simulator whose runs report solver counters: 300
    steps for an integration to a steady state, 100 for a time course."""
    class Model:
        def set_param(self, p, v):
            pass

        def reset(self):
            pass

    class Sim:
        has_analytic_sens_rhs, sens_rhs_decline_reason = True, None

        def run(self, **kw):
            steady = bool(kw.get("steady_state"))
            n = 300 if steady else 100
            t = [0.0, 1e6] if steady else list(kw["sample_times"])
            return types.SimpleNamespace(
                time=np.array(t), species=np.ones((len(t), 3)),
                sensitivities=np.zeros((len(t), 3, 2)), sensitivity_params=["k1", "k2"],
                solver_stats={"n_steps": n, "n_rhs_evals": 2 * n, "linear_solver": 0,
                              "steady_state_reached": int(steady)})

    eng = sens_sbml.BngsimPetab.__new__(sens_sbml.BngsimPetab)
    eng.__dict__.update(
        prep={"petab": types.SimpleNamespace(model={}, conditions=[])},
        proto={"preeq_max_time": 1e6}, params=["k1", "k2"], model=Model(), sim=Sim(),
        rtol=1e-8, atol=1e-10, columns=[0, 1, 2], factor=np.ones(3), stats={}, preeq=[],
        steady=[], _refusal=_Refusal, _no_sensitivities=None, input="sbml",
        method="staggered", load_seconds=0.0, codegen_seconds=0.0)
    return eng


def test_bngsims_pre_equilibration_is_counted_apart_from_its_time_course():
    # AMICI counts a PEtab pre-equilibration apart from the time course
    # (_common.amici_steady_stats), so BNGsim's is kept apart too (#106).
    eng = _counting_bngsim()
    pre = types.SimpleNamespace(id="c1", steady_state=False, times=np.array([1.0, 2.0]),
                                preeq="c0", preeq_parameters={"k1": 1.0}, preeq_species={},
                                parameters={"k1": 3.0}, species={})
    plain = types.SimpleNamespace(id="c2", steady_state=False, times=np.array([1.0, 2.0]),
                                  preeq=None, parameters={}, species={})
    eng.prep["petab"].conditions = [pre, plain]
    eng.run()
    cfg = eng.config()
    assert (cfg["solver_stats"]["n_steps"], cfg["solver_stats"]["solves"]) == (200, 2)
    assert cfg["steady_solver_stats"]["n_steps"] == 300
    assert cfg["steady_solver_stats"]["solves"] == 1
    assert cfg["preequilibration"][0]["condition"] == "c1"
    # A problem without one has none to count.
    eng.prep["petab"].conditions = [plain]
    eng.run()
    assert eng.config()["steady_solver_stats"] is None


def test_bngsims_time_course_to_a_steady_state_is_counted_with_the_steady_states():
    eng, cond, _ = _fake_bngsim()
    eng.sim.run = lambda **kw: types.SimpleNamespace(
        time=np.array([0.0, 1e6]), species=np.array([[0.0] * 3, [1.0, 2.0, 3.0]]),
        sensitivities=np.arange(12.0).reshape(2, 3, 2), sensitivity_params=["k1", "k2"],
        solver_stats={"n_steps": 300, "steady_state_reached": 1})
    eng.run_stats, eng.steady_stats = [], []
    eng._condition(cond)
    assert eng.run_stats == [] and eng.steady_stats[0]["n_steps"] == 300


def test_a_split_engines_counters_cover_every_part():
    # An engine split into parts (Froehlich 2018's 50 BNGsim parts): its counters are
    # every part's, summed, as an unsplit engine's cover every condition.
    configs = [{"solve_seconds": 1.0, "solver_stats": {"n_steps": n, "n_rhs_evals": 2 * n,
                                                       "linear_solver": 1, "solves": 10}}
               for n in (100, 200, 300)]
    configs[1]["steady_solver_stats"] = {"n_steps": 40, "solves": 1}
    configs[1]["preequilibration"] = [{"condition": "c4"}]
    configs[2]["preequilibration"] = [{"condition": "c9"}]
    out = sens_sbml._first_config(configs)
    assert out["solver_stats"] == {"n_steps": 600, "n_rhs_evals": 1200, "linear_solver": 1,
                                   "solves": 30}
    assert out["steady_solver_stats"] == {"n_steps": 40, "solves": 1}
    assert [p["condition"] for p in out["preequilibration"]] == ["c4", "c9"]
    assert out["parts"] == 3 and out["solve_seconds"] == 3.0
    # A config with no counters at all keeps none.
    assert "solver_stats" not in sens_sbml._first_config([{"solve_seconds": 1.0}] * 2)


@pytest.mark.parametrize("method, key", [("integration", "n_steps"), ("newton", "n_newton_steps")])
def test_bngsims_steady_state_at_t_inf_is_counted_with_the_steady_states(method, key):
    # bngsim's steady_state integrates by default; its steps count as AMICI's
    # post-equilibration does (a Newton solve's as Newton steps).
    eng, cond, _ = _fake_bngsim()
    eng.sim.steady_state = lambda **kw: types.SimpleNamespace(
        converged=True, residual=1e-16, concentrations=np.array([1.0, 2.0, 3.0]),
        method_used=method, n_steps=257, n_rhs_evals=301)
    eng.run_stats, eng.steady_stats = [], []
    eng._steady_state(cond, sens=False)
    eng._steady_state(cond, sens=False)
    assert eng.run_stats == []
    total = sens_sbml.solver_stats(eng.steady_stats)
    assert (total[key], total["n_rhs_evals"], total["solves"]) == (514, 602, 2)


def test_amicis_counters_sum_over_its_evaluations_with_its_steady_states_apart():
    eng = sens_sbml.AmiciPetab.__new__(sens_sbml.AmiciPetab)
    eng.adjoint = False

    def rd(steps, preeq, t):
        return types.SimpleNamespace(
            ts=np.asarray(t), numsteps=[0, steps], num_rhs_evals=[0, 2 * steps],
            preeq_numsteps=[0, preeq, 0], preeq_status=[0, int(preeq > 0), 0],
            posteq_numsteps=[0, 0, 0], posteq_status=[0, 0, 0])
    eng.add_stats({"rdatas": [rd(100, 400, [1.0, 2.0]), rd(50, 0, [1.0])]})
    eng.add_stats({"rdatas": [rd(100, 400, [1.0, 2.0])]})
    assert (eng.solver_stats["n_steps"], eng.solver_stats["solves"]) == (250, 3)
    assert eng.steady_solver_stats == {"n_steps": 800, "n_newton_steps": 0, "solves": 2}
