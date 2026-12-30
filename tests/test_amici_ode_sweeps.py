"""The plain-ODE AMICI sweeps, beside the full-forward-sensitivity AMICI sweeps.

Each corpus AMICI reads has both: ``amici-ode-*`` runs the ordinary ODE pair (no
sensitivity parameters, one trajectory verdict), while ``amici-sens-*`` runs the
full forward sensitivities (trajectories plus every parameter's). The names stay
distinct so neither can reuse the other's results.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from bench import sweeps


def _corpus(tmp_path: Path, name: str, entry: dict) -> Path:
    root = tmp_path / "sweeps"
    (root / "corpora").mkdir(parents=True, exist_ok=True)
    (root / "corpora" / f"{name}.json").write_text(json.dumps(
        {"corpus": name, "schema": 1, "models": [entry], "excluded": []}),
        encoding="utf-8")
    return root


def _entry(fmt: str) -> dict:
    source = {"repo": "r", "commit": "a" * 40, "path": "m", "sha256": "b" * 64,
              "format": fmt}
    protocol = {"t_start": 0.0, "t_end": 10.0, "n_steps": 100}
    if fmt == "bngl":
        protocol["netgen"] = "generate_network()"
    return {"id": "m", "model": "m", "source": source, "class": "test",
            "protocol": protocol, "size": {"species": 3, "reactions": 4}}


@pytest.mark.parametrize("plain, sens, corpus, fmt", [
    ("amici-ode-sbml", "amici-sens-sbml", "biomodels", "sbml"),
    ("amici-ode-net", "amici-sens-net", "bngl-ode", "bngl"),
    ("amici-ode-antimony", "amici-sens-antimony", "ssys", "antimony"),
])
def test_each_amici_corpus_has_a_plain_ode_sweep_and_a_sensitivity_sweep(
        tmp_path, plain, sens, corpus, fmt):
    from bench import sweep_report
    from bench.capabilities import pair_ode, pair_sens

    root = _corpus(tmp_path, corpus, _entry(fmt))
    ps, ss = sweeps.SWEEPS[plain], sweeps.SWEEPS[sens]
    assert plain in sweeps.PAIRWISE and sens in sweeps.PAIRWISE
    assert (ps.kind, ps.pair, ps.corpus) == ("ode", "amici", corpus)
    assert (ss.kind, ss.pair, ss.corpus) == ("sens", "amici", corpus)
    assert sweeps.module(ps) is pair_ode and sweeps.module(ss) is pair_sens

    _, pjobs = sweeps.jobs(ps, root)
    _, sjobs = sweeps.jobs(ss, root)
    assert not {j.id for j in pjobs} & {j.id for j in sjobs}
    pc, pt = pjobs
    sc, st = sjobs
    assert pc.id.startswith(f"{plain}/") and sc.id.startswith(f"{sens}/")
    # The plain sweep asks for no sensitivities at all.
    assert "parameters" not in pc.definition["protocol"]
    assert pc.definition["setting"] == {"solver": "auto", "codegen": "auto"}
    assert pc.definition["pair"] == "amici"
    # The original names remain the full forward-sensitivity sweeps.
    assert sc.definition["protocol"]["parameters"] == {
        "rule": "every_parameter", "max": sweeps.SENS_MAX_PARAMETERS,
        "cell_budget": sweeps.SENS_CELL_BUDGET}
    assert sc.definition["setting"]["parameter_rule"] == \
        pair_sens.PARAMETER_RULE_VERSION[fmt]

    # Plain rows have one pair of timed solves and one ratio; sensitivity rows also
    # carry the plain solves timed beside the sensitivity solves.
    assert sweep_report.timed(ps) == (("bngsim", "bngsim"), ("amici", "other"))
    assert sweep_report.ratios(ps) == (("other", "bngsim"),)
    assert sweep_report.ratios(ss) == (("other", "bngsim"),
                                       ("other_ode", "bngsim_ode"))
    pcols = sweep_report.columns(ps)
    assert "other_solve_s" in pcols and "ratio_other_over_bngsim" in pcols
    assert "plain_checked" not in pcols and "other_ode_solve_s" not in pcols
    assert "plain_checked" in sweep_report.columns(ss)
    assert pt.requires == pc.id and st.requires == sc.id
    assert pt.requires_outcomes == st.requires_outcomes == ("PASS",)


def test_plain_amici_sweeps_use_independent_ode_arbiters():
    assert sweeps.SWEEPS["amici-ode-sbml"].arbiters == ("roadrunner", "copasi")
    assert sweeps.SWEEPS["amici-ode-net"].arbiters == ("run_network", "copasi")
    assert sweeps.SWEEPS["amici-ode-antimony"].arbiters == ("roadrunner", "copasi")
    # The sensitivity sweeps keep their finite-difference arbiter, and check a
    # trajectory disagreement against the same two ODE engines as the plain ones (#308).
    assert sweeps.SWEEPS["amici-sens-sbml"].arbiters == ("roadrunner", "copasi",
                                                         "fd_roadrunner")
    assert sweeps.SWEEPS["amici-sens-net"].arbiters == ("run_network", "copasi",
                                                        "run_network_fd")
    assert sweeps.SWEEPS["amici-sens-antimony"].arbiters == ("roadrunner", "copasi",
                                                             "fd_roadrunner")
    from bench.capabilities import pair_sens

    for fmt, sens_sweep in (("sbml", "amici-sens-sbml"), ("bngl", "amici-sens-net"),
                            ("antimony", "amici-sens-antimony")):
        assert sweeps.SWEEPS[sens_sweep].arbiters[:2] == pair_sens.TRAJECTORY_ARBITERS[fmt]


def test_plain_amici_jobs_plan_for_amicis_compile(tmp_path):
    from bench.capabilities import pair_ode

    entry = _entry("sbml")
    root = _corpus(tmp_path, "biomodels", entry)
    prob = sweeps.problem(sweeps.SWEEPS["amici-ode-sbml"], entry)
    generic = pair_ode.planning_seconds(prob)
    _, (c, t) = sweeps.jobs(sweeps.SWEEPS["amici-ode-sbml"], root)
    # AMICI compiles on every correctness and timing job: the generic two-engine
    # estimate would pack too many of a full sweep's jobs into one allocation.
    assert c.est_seconds > 30.0 and c.est_seconds >= generic[0]
    assert t.est_seconds >= c.est_seconds and t.est_seconds >= generic[1]


def test_plain_amici_jobs_key_the_same_sedml_step_budget(tmp_path):
    from bench.capabilities._common import AMICI_STEP_BUDGET

    entry = _entry("sbml")
    entry["protocol"]["max_steps"] = 10000
    root = _corpus(tmp_path, "biomodels", entry)
    for name in ("amici-ode-sbml", "amici-sens-sbml"):
        _, (c, t) = sweeps.jobs(sweeps.SWEEPS[name], root)
        assert c.definition["amici_step_budget"] == AMICI_STEP_BUDGET
        # Timing runs only after a PASS, which already respected the budget.
        assert "amici_step_budget" not in t.definition