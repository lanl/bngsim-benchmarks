"""What a job records beside its measurements, and the columns that publish it:
each engine's first solve, its solver counters and settings, its version, the
ensemble sizes, points and parameter counts of a row, PSA's diagnostics and the
bngsim wheel's build features."""

from __future__ import annotations

import csv
import io
import sys
import types
from types import SimpleNamespace

import numpy as np
import pytest

from bench import gather, publish, summary
from bench.capabilities import _common
from bench.jobs import CORRECTNESS, TIMING
from bench.timing import round_robin_interleaved

from test_publish import suite  # noqa: F401 - the fixture

ENV = {"bngsim": {"version": "0.19.0", "build_commit": "abc"},
       "bionetgen": {"version": "2.9.5"}, "roadrunner": {"version": "2.11.0"},
       "copasi": {"version": "4.49", "basico": "0.93"},
       "amici": {"version": "1.2.0", "label": "1.2.0 + backported fixes (fork, f9f0dfe3)"}}


def _member(suite):
    return publish._Member("m", {suite: 3}, None)


def _timing(measurements, **rec):
    return {"kind": TIMING, "outcome": "PASS", "setting": "auto", "environment": ENV,
            "measurements": measurements, **rec}


def _times(*engines):
    return {e: {"median_seconds": 1.0, "ci_low": 0.9, "ci_high": 1.1} for e in engines}


def _by_engine(rows):
    return {r["engine"]: r for r in rows}


# --------------------------------------------------------------------------- #
# Recording
# --------------------------------------------------------------------------- #
def test_the_interleave_keeps_each_engines_warmup_times_out_of_its_statistics():
    ticks = iter(np.arange(0.0, 1000.0, 1.0))
    reps = round_robin_interleaved({"a": lambda: None, "b": lambda: None}, warmup_rounds=2,
                                   min_rounds=3, max_rounds=3, clock=lambda: next(ticks))
    for name in ("a", "b"):
        assert len(reps["engines"][name]["warmup_seconds"]) == 2
        assert len(reps["engines"][name]["seconds"]) == 3


def test_a_first_solve_is_the_timed_one_after_the_build_else_the_first_warmup():
    reps = {"engines": {"bngsim": {"seconds": [1.0], "warmup_seconds": [0.9]},
                        "roadrunner": {"seconds": [2.0], "warmup_seconds": [2.5]},
                        "run_network": {"seconds": [3.0], "warmup_seconds": [3.5]},
                        "copasi": {"seconds": [4.0]}}}
    roles = {"run_network": "fresh subprocess per solve (load included)"}
    out = _common.first_solves({"bngsim": 1.7}, reps, roles)
    assert out["bngsim"] == {"seconds": 1.7, "source": _common.AFTER_BUILD,
                             "warmup_round": False}
    assert out["roadrunner"] == {"seconds": 2.5, "source": _common.AFTER_TRIAL,
                                 "warmup_round": True}
    assert out["run_network"]["source"] == _common.FRESH_SUBPROCESS
    assert "copasi" not in out  # no warm-up round recorded: nothing is invented
    steady = _common.first_solves({}, reps, {}, warmup_source=_common.AFTER_BUILD)
    assert steady["roadrunner"]["source"] == _common.AFTER_BUILD


def test_a_fresh_process_engines_first_solve_is_fresh_whether_or_not_timed_explicitly():
    # run_network's first solve: its warm-up round on a .net, the timed trial on an
    # SBML model (#106); both are a new process, and say so.
    reps = {"engines": {"run_network": {"seconds": [3.0], "warmup_seconds": [3.5]},
                        "amici": {"seconds": [2.0], "warmup_seconds": [2.2]}}}
    roles = {"run_network": _common.engine_role("run_network"),
             "amici": _common.engine_role("amici")}
    net = _common.first_solves({}, reps, roles)
    sbml = _common.first_solves({"run_network": 3.2, "amici": 2.4}, reps, roles)
    assert net["run_network"]["source"] == sbml["run_network"]["source"] == \
        _common.FRESH_SUBPROCESS
    assert sbml["run_network"] == {"seconds": 3.2, "source": _common.FRESH_SUBPROCESS,
                                   "warmup_round": False}
    assert sbml["amici"]["source"] == _common.AFTER_BUILD


def test_bngsims_counters_sum_over_solves_and_keep_the_linear_solver():
    a = {"n_steps": 10, "n_rhs_evals": 12, "linear_solver": 3, "steady_state_reached": 0}
    b = SimpleNamespace(solver_stats={"n_steps": 5, "n_rhs_evals": 6, "linear_solver": 3})
    out = _common.solver_stats([a, b, None, SimpleNamespace(solver_stats=None)])
    assert out == {"n_steps": 15, "n_rhs_evals": 18, "linear_solver": 3,
                   "steady_state_reached": 0, "solves": 2}
    assert _common.solver_stats([None]) is None


@pytest.mark.parametrize("ordering", [-1, 0, 1, 2])
def test_klus_ordering_is_a_code_kept_and_never_summed(ordering):
    # bngsim 0.22.0 reports the ordering KLU factored in: 0 AMD, 1 COLAMD, 2 natural, -1
    # with no KLU. Summed over three phases, COLAMD would read 3 and no KLU -3.
    phase = {"n_steps": 10, "klu_ordering": ordering}
    out = _common.solver_stats([phase] * 3)
    assert out == {"n_steps": 30, "klu_ordering": ordering, "solves": 3}
    assert _common.merge_solver_stats(out, out)["klu_ordering"] == ordering


def test_amicis_counters_are_each_runs_last_output_time_summed_under_bngsims_names():
    rd1 = SimpleNamespace(numsteps=[0, 81, 105], num_rhs_evals=[0, 90, 120],
                          num_err_test_fails=[0, 1, 2], num_non_lin_solv_conv_fails=[0, 0, 0],
                          numsteps_b=[40, 7, 0])
    rd2 = SimpleNamespace(numsteps=np.array([0, 10]), num_rhs_evals=[0, 11],
                          num_err_test_fails=[0, 0], num_non_lin_solv_conv_fails=[0, 0])
    out = _common.amici_solver_stats([rd1, rd2])
    assert out == {"n_steps": 115, "n_rhs_evals": 131, "n_err_test_fails": 2,
                   "n_nonlin_conv_fails": 0, "solves": 2}
    back = _common.amici_solver_stats([rd1], backward=True)
    assert back["n_steps_backward"] == 40
    assert _common.amici_solver_stats([SimpleNamespace()]) is None
    merged = _common.merge_solver_stats(out, {"n_steps": 5, "solves": 1})
    assert (merged["n_steps"], merged["solves"]) == (120, 3)
    assert _common.merge_solver_stats(None, {"n_steps": 1}) == {"n_steps": 1}


def test_amicis_integrations_to_a_steady_state_are_counted_apart_from_its_forward_problem():
    # AMICI 1.2 on a pre-equilibrated condition: numsteps covers the time course only;
    # the pre-equilibration's [Newton, simulation, Newton] steps are in preeq_numsteps
    # (a t = inf condition's in posteq_numsteps), and a status of 0 is "not run".
    pre = SimpleNamespace(numsteps=[0, 310], num_rhs_evals=[0, 400],
                          preeq_numsteps=np.array([2, 474, 1]), preeq_status=[1, 1, 0],
                          preeq_numsteps_b=30.0, posteq_numsteps=[0, 0, 0],
                          posteq_status=[0, 0, 0])
    inf = SimpleNamespace(numsteps=[0], preeq_numsteps=[0, 0, 0], preeq_status=[0, 0, 0],
                          posteq_numsteps=[0, 200, 0], posteq_status=[0, 1, 0])
    plain = SimpleNamespace(numsteps=[0, 50], preeq_numsteps=[0, 0, 0], preeq_status=[0, 0, 0],
                            posteq_numsteps=[0, 0, 0], posteq_status=[0, 0, 0])
    assert _common.amici_solver_stats([pre])["n_steps"] == 310
    assert _common.amici_steady_stats([pre, inf, plain]) == {
        "n_steps": 674, "n_newton_steps": 3, "solves": 2}
    assert _common.amici_steady_stats([pre], backward=True)["n_steps_backward"] == 30
    assert _common.amici_steady_stats([plain]) is None
    assert _common.amici_steady_stats([SimpleNamespace(numsteps=[0, 5])]) is None
    # A condition measured at t = inf alone has no time course: not a forward solve,
    # as BNGsim counts none for it.
    inf.ts, plain.ts = np.array([np.inf]), np.array([0.0, 1.0])
    assert _common.amici_solver_stats([inf, plain])["solves"] == 1


def test_amicis_solver_settings_are_read_by_name():
    pytest.importorskip("amici")
    solver = SimpleNamespace(get_linear_solver=lambda: 9,
                             get_non_linear_solver_iteration=lambda: 2,
                             get_linear_multistep_method=lambda: 2,
                             get_max_steps=lambda: 10000)
    out = _common.amici_solver_settings(solver)
    assert out["linear_solver"] == "KLU" and out["linear_multistep_method"] == "BDF"
    assert out["max_steps"] == 10000
    assert _common.amici_solver_settings(SimpleNamespace()) == {}


def test_the_environment_records_the_wheels_features_and_codegen_compiler(monkeypatch):
    from bench import env

    fake = types.ModuleType("bngsim")
    fake.capabilities = lambda: {"features": {"mir": False, "klu": True}}
    codegen = types.ModuleType("bngsim._codegen")
    codegen._find_c_compiler = lambda: ["/opt/x/bin/gcc", "-m64"]
    fake._codegen = codegen
    monkeypatch.setitem(sys.modules, "bngsim", fake)
    monkeypatch.setitem(sys.modules, "bngsim._codegen", codegen)
    monkeypatch.setattr(env, "_run", lambda cmd: "gcc (conda-forge gcc 15.3.0-7) 15.3.0\nmore")
    out = env.bngsim_build_features.__wrapped__()
    assert out["features"] == {"klu": True, "mir": False}
    # The compiler by its name, never its path (which names the machine).
    assert out["codegen_compiler"] == {"command": "gcc -m64",
                                       "version": "gcc (conda-forge gcc 15.3.0-7) 15.3.0"}
    fake.capabilities = lambda: 1 / 0
    assert "features_error" in env.bngsim_build_features.__wrapped__()


# --------------------------------------------------------------------------- #
# timing.csv
# --------------------------------------------------------------------------- #
def test_an_ode_timing_row_has_its_version_solver_and_first_solve():
    m = {"times": _times("bngsim", "amici", "run_network", "roadrunner"),
         "bngsim": {"codegen_backend": "cc", "linear_solver": "KLU", "jacobian": "analytical"},
         "references": {
             "amici": {"integrator": "CVODES BDF", "integrator_settings": {"linear_solver": "KLU"}},
             "run_network": {"solver": "sparse (-b)"}, "roadrunner": {"integrator": "cvode"}},
         "first_solve": {"bngsim": {"seconds": 0.3, "source": "after build"},
                         "run_network": {"seconds": 2.0, "source": "fresh subprocess"}}}
    rows = _by_engine(publish.timing_rows("ode-net", _member("ode-net"), _timing(m)))
    b = rows["bngsim"]
    assert (b["engine_version"], b["backend"], b["linear_solver"], b["jacobian"]) == (
        "0.19.0", "cc", "KLU", "analytical")
    assert (b["first_solve_seconds"], b["first_solve_from"]) == (0.3, "after build")
    a = rows["amici"]
    assert a["engine_version"].startswith("1.2.0 + backported fixes")
    assert (a["integrator"], a["linear_solver"]) == ("CVODES BDF", "KLU")
    assert a["first_solve_seconds"] is None  # not recorded: left blank
    assert rows["run_network"]["linear_solver"] == "sparse (-b)"
    assert rows["run_network"]["engine_version"] == "2.9.5"
    assert rows["run_network"]["first_solve_from"] == "fresh subprocess"
    assert rows["roadrunner"]["integrator"] == "cvode"


def test_an_older_record_of_run_networks_explicit_trial_is_published_as_fresh():
    # Recorded before first_solves named a fresh-process engine's explicit trial so
    # (ode-sbml's run_network): published as the fresh-process solve it was.
    m = {"times": _times("bngsim", "run_network", "copasi"),
         "engine_roles": {"bngsim": _common.engine_role("bngsim"),
                          "run_network": _common.engine_role("run_network"),
                          "copasi": _common.engine_role("copasi")},
         "first_solve": {"bngsim": {"seconds": 0.3, "source": "after build"},
                         "run_network": {"seconds": 0.31, "source": "after build"},
                         "copasi": {"seconds": 0.5, "source": "after build"}}}
    rows = _by_engine(publish.timing_rows("ode-sbml", _member("ode-sbml"), _timing(m)))
    assert rows["run_network"]["first_solve_from"] == "fresh subprocess"
    assert rows["bngsim"]["first_solve_from"] == rows["copasi"]["first_solve_from"] == \
        "after build"


def test_a_stochastic_timing_row_has_its_ensemble_size():
    m = {"times": _times("bngsim", "bngsim@nc=30"), "timing_replicates": 100,
         "bngsim": {"method": "ssa", "propensity_backend": "cc"},
         "references": {"bngsim@nc=30": {"method": "psa"}}}
    rows = _by_engine(publish.timing_rows("psa-net", _member("psa-net"), _timing(m)))
    assert rows["bngsim"]["trajectories"] == rows["bngsim@nc=30"]["trajectories"] == 100
    assert (rows["bngsim"]["integrator"], rows["bngsim"]["backend"]) == ("ssa", "cc")
    assert rows["bngsim@nc=30"]["integrator"] == "psa"
    assert rows["bngsim@nc=30"]["backend"] is None  # its config names none here
    m["references"]["bngsim@nc=30"]["propensity_backend"] = "cc"
    rows = _by_engine(publish.timing_rows("psa-net", _member("psa-net"), _timing(m)))
    assert rows["bngsim@nc=30"]["backend"] == "cc"


def test_a_steady_state_timing_row_has_the_points_it_timed_of_the_protocols():
    m = {"times": _times("bngsim"), "n_points": 4, "points": [{}] * 4,
         "timing_points": {"indices": [0, 5, 10, 19], "of": 20},
         "bngsim": {"method": "newton", "jacobian": "analytical", "linear_solver": "dense"}}
    (row,) = publish.timing_rows("ss-sbml", _member("ss-sbml"), _timing(m, setting="newton"))
    assert (row["points_timed"], row["points"]) == (4, 20)
    assert (row["jacobian"], row["linear_solver"]) == ("analytical", "dense")
    whole = {"times": _times("bngsim"), "n_points": 20, "points": [{}] * 20}
    (row,) = publish.timing_rows("ss-sbml", _member("ss-sbml"), _timing(whole))
    assert (row["points_timed"], row["points"]) == (20, 20)


def _sens(m, fitted=("k1", "k2")):
    return _timing(m, key_parts={"job": {"definition": {"protocol": {"fitted": list(fitted)}}}})


def test_every_sensitivity_row_has_n_p_and_k_fit():
    m = {"times": _times("bngsim", "bngsim_ode", "amici_adjoint", "bngsim_gradient"),
         "parameters": {"n": 7},
         "bngsim": {"codegen_backend": "cc", "linear_solver": "dense", "jacobian": "analytical"},
         "configurations": {"bngsim_ode": {"codegen_backend": "exprtk", "linear_solver": "KLU"}},
         "references": {"amici_adjoint": {"shared_build": "amici",
                                          "integrator_settings": {"linear_solver": "KLU"}}},
         "fd_baselines": {"bngsim_ode": {"parameters": 7, "central_seconds": 14.0}}}
    rows = _by_engine(publish.timing_rows("sens-net", _member("sens-net"), _sens(m)))
    assert {(r["parameters"], r["k_fit"]) for r in rows.values()} == {(7, 2)}
    assert rows["bngsim_ode"]["linear_solver"] == "KLU"
    assert rows["bngsim_gradient"]["jacobian"] == "analytical"  # BNGsim's own build
    assert rows["amici_adjoint"]["linear_solver"] == "KLU"
    fd = rows["bngsim_ode_central_fd"]
    assert (fd["engine_version"], fd["linear_solver"]) == ("0.19.0", "KLU")
    # The record's own k_fit wins; a problem with no fitted set has none.
    m["parameters"]["k_fit"] = 5
    rows = publish.timing_rows("sens-net", _member("sens-net"), _sens(m, fitted=()))
    assert {r["k_fit"] for r in rows} == {5}
    del m["parameters"]["k_fit"]
    rows = publish.timing_rows("sens-net", _member("sens-net"), _sens(m, fitted=()))
    assert {r["k_fit"] for r in rows} == {None}


def test_an_engine_that_was_not_timed_still_names_its_version():
    m = {"times": _times("bngsim"), "bngsim": {}}
    rec = _timing(m, copasi_error="RuntimeError: boom")
    rows = _by_engine(publish.timing_rows("ode-net", _member("ode-net"), rec))
    assert rows["copasi"]["engine_version"] == "4.49 (BASICO 0.93)"
    assert rows["copasi"].get("first_solve_seconds") is None


# --------------------------------------------------------------------------- #
# correctness.csv
# --------------------------------------------------------------------------- #
def _correctness(verdicts, measurements, **rec):
    return {"kind": CORRECTNESS, "outcome": "PASS", "setting": "auto", "environment": ENV,
            "verdicts": verdicts, "measurements": measurements, **rec}


def test_a_stochastic_correctness_row_has_both_ensemble_sizes():
    rec = _correctness(
        {"run_network": {"passed": True, "replicates": [10000, 2000]},
         "analytic": {"passed": True, "replicates": 10000}},
        {"ensembles": {"bngsim": {"replicates": 10000}},
         "references": {"run_network": {"integrator": "ssa (direct method)"}}},
        roadrunner_error="crash: boom")
    rows = _by_engine(publish.correctness_rows("ssa-net", _member("ssa-net"), rec))
    rn = rows["run_network"]
    assert (rn["trajectories"], rn["reference_trajectories"]) == (10000, 2000)
    assert rn["integrator"] == "ssa (direct method)"
    assert (rows["analytic"]["trajectories"], rows["analytic"]["reference_trajectories"]) == (
        10000, None)
    # A reference that did not run compared no ensemble.
    assert rows["roadrunner"]["trajectories"] is None


def test_steady_state_and_sensitivity_correctness_rows_have_points_and_parameters():
    rec = _correctness({"roadrunner": {"passed": True}}, {"points": [{}] * 20})
    (row,) = publish.correctness_rows("ss-sbml", _member("ss-sbml"), rec)
    assert row["points"] == 20 and row.get("parameters") is None
    rec = _correctness({"amici": {"passed": True}},
                       {"parameters": {"n": 21}, "references": {"amici": {
                           "integrator": "CVODES BDF, forward sensitivities"}}},
                       key_parts={"job": {"definition": {"protocol": {"fitted": ["a"] * 4}}}})
    (row,) = publish.correctness_rows("sens-net", _member("sens-net"), rec)
    assert (row["parameters"], row["k_fit"], row.get("points")) == (21, 4, None)
    assert row["integrator"] == "CVODES BDF, forward sensitivities"


# --------------------------------------------------------------------------- #
# solver_stats.csv and psa.csv
# --------------------------------------------------------------------------- #
def test_solver_stats_rows_carry_counters_or_say_why_there_are_none():
    stats = {"n_steps": 100, "n_rhs_evals": 130, "n_jac_evals": 4, "linear_solver": 3,
             "solves": 2}
    m = {"bngsim": {"codegen_backend": "cc", "linear_solver": "KLU", "jacobian": "analytical",
                    "solver_stats": stats},
         "references": {"amici": {"integrator": "CVODES BDF",
                                  "solver_stats": {"n_steps": 90, "solves": 1},
                                  "integrator_settings": {"linear_solver": "KLU"}},
                        "roadrunner": {"integrator": "cvode"}, "copasi": {},
                        "run_network": {"solver": "dense"}, "old": {}}}
    rows = _by_engine(publish.solver_stats_rows("ode-net", _member("ode-net"),
                                                _correctness({}, m)))
    b = rows["bngsim"]
    assert (b["kind"], b["solves"], b["n_steps"], b["n_jac_evals"], b["backend"]) == (
        CORRECTNESS, 2, 100, 4, "cc")
    assert "linear_solver" in b and b["linear_solver"] == "KLU"  # the name, not the code
    assert (rows["amici"]["n_steps"], rows["amici"]["linear_solver"]) == (90, "KLU")
    assert rows["roadrunner"]["note"] == "libRoadRunner exposes no solver counters"
    assert rows["copasi"]["note"] == "COPASI exposes no solver counters"
    assert rows["run_network"]["note"] == "run_network's counters are not read"
    assert rows["old"]["note"] == publish.NOT_RECORDED
    text = publish.csv_text(publish.SOLVER_STATS_COLUMNS, list(rows.values()))
    assert next(csv.DictReader(io.StringIO(text)))["n_steps"] == "100"


def test_a_sensitivity_correctness_job_reads_its_configurations_configs_not_verdicts():
    m = {"bngsim": {"solver_stats": {"n_steps": 3, "solves": 1}},
         "configurations": {"bngsim_simultaneous": {"passed": True}},
         "configuration_configs": {"bngsim_simultaneous": {
             "solver_stats": {"n_steps": 4, "solves": 1}}}}
    rows = _by_engine(publish.solver_stats_rows("sens-net", _member("sens-net"),
                                                _correctness({}, m)))
    assert rows["bngsim_simultaneous"]["n_steps"] == 4
    # An older record held five counters of the last measured phase, and no count.
    old = {"bngsim": {"solver_stats": {"n_steps": 3, "n_rhs_evals": 4}}}
    (row,) = publish.solver_stats_rows("sens-net", _member("sens-net"), _correctness({}, old))
    assert row["n_steps"] == 3 and row["solves"] is None and "last measured phase" in row["note"]


def test_integrations_to_a_steady_state_have_columns_of_their_own():
    m = {"bngsim": {"solver_stats": {"n_steps": 460, "n_rhs_evals": 900, "solves": 1},
                    "steady_solver_stats": {"n_steps": 324, "n_rhs_evals": 700, "solves": 1},
                    "preequilibration": [{"condition": "c0", "steady_state_reached": True}]},
         "references": {"amici": {"solver_stats": {"n_steps": 324, "solves": 1},
                                  "steady_solver_stats": {"n_steps": 474, "n_newton_steps": 3,
                                                          "solves": 1}}}}
    rows = _by_engine(publish.solver_stats_rows("sens-sbml", _member("sens-sbml"),
                                                _correctness({}, m)))
    b, a = rows["bngsim"], rows["amici"]
    assert (b["n_steps"], b["steady_solves"], b["steady_n_steps"], b["steady_n_rhs_evals"]) \
        == (460, 1, 324, 700)
    assert (a["n_steps"], a["steady_n_steps"], a["steady_n_newton_steps"]) == (324, 474, 3)
    assert b.get("note") is None and a.get("note") is None
    text = publish.csv_text(publish.SOLVER_STATS_COLUMNS, list(rows.values()))
    assert next(csv.DictReader(io.StringIO(text)))["steady_n_steps"] == "324"


def test_an_older_record_with_a_pre_equilibration_says_its_counters_differ():
    # Recorded before the solves to a steady state were counted apart: BNGsim's
    # counters hold its pre-equilibration, AMICI's leave AMICI's out. Read off the
    # problem (measurements.petab), not off BNGsim's config.
    m = {"petab": {"conditions": 1, "with_preequilibration": 1},
         "bngsim": {"solver_stats": {"n_steps": 784, "solves": 2}},
         "references": {"amici": {"solver_stats": {"n_steps": 324, "solves": 1}},
                        "fd_roadrunner": {}}}
    rows = _by_engine(publish.solver_stats_rows("sens-sbml", _member("sens-sbml"),
                                                _correctness({}, m)))
    tail = f" ({publish.STEADY_RECORDED_BEFORE})"
    assert rows["bngsim"]["note"] == "its counters include its pre-equilibrations" + tail
    assert rows["amici"]["note"] == "its counters leave out its pre-equilibrations" + tail
    assert rows["bngsim"].get("steady_n_steps") is None
    # BNGsim with no config (it failed): AMICI's row still says so.
    m["bngsim"] = {}
    rows = _by_engine(publish.solver_stats_rows("sens-sbml", _member("sens-sbml"),
                                                _correctness({}, m)))
    assert rows["amici"]["note"] == "its counters leave out its pre-equilibrations" + tail
    # Without a pre-equilibration or a steady-state condition, nothing differs.
    m["petab"] = {"conditions": 1, "with_preequilibration": 0}
    m["bngsim"] = {"solver_stats": {"n_steps": 784, "solves": 2}}
    rows = _by_engine(publish.solver_stats_rows("sens-sbml", _member("sens-sbml"),
                                                _correctness({}, m)))
    assert rows["bngsim"].get("note") is None and rows["amici"].get("note") is None


def test_an_older_record_with_steady_states_at_t_inf_says_what_its_counters_hold():
    m = {"petab": {"conditions": 3, "with_preequilibration": 0}, "steady_state_conditions": 2,
         "bngsim": {"solver_stats": {"n_steps": 100, "solves": 1}},
         "references": {"amici": {"solver_stats": {"n_steps": 90, "solves": 3}}}}
    rows = _by_engine(publish.solver_stats_rows("sens-sbml", _member("sens-sbml"),
                                                _correctness({}, m)))
    assert rows["bngsim"]["note"].startswith(
        "its counters leave out its steady states at t = inf, but for a time course run to one")
    assert rows["amici"]["note"].startswith(
        "its counters leave out its post-equilibrations, and its solves count the t = inf")
    # A new record (with its steady counters) needs no note.
    m["bngsim"]["steady_solver_stats"] = {"n_steps": 514, "solves": 2}
    m["references"]["amici"]["steady_solver_stats"] = {"n_steps": 791, "solves": 2}
    rows = _by_engine(publish.solver_stats_rows("sens-sbml", _member("sens-sbml"),
                                                _correctness({}, m)))
    assert rows["bngsim"].get("note") is None and rows["amici"].get("note") is None
    assert (rows["bngsim"]["steady_solves"], rows["amici"]["steady_solves"]) == (2, 2)


def test_psa_rows_give_each_variants_diagnostics_by_poplevel():
    def diag(n):
        return {"regime": "scaled", "scaled_fraction": 0.5, "crossed_fraction": 0.6,
                "speedup": {"mean": 1.5, "median": 1.4, "min": 1.0, "max": 2.0},
                "mbar_max": {"reaction": 4, "value": 7.5}, "scaled_reactions": [4, 6],
                "peak_population": 900.0, "trajectories": n}

    corr = _correctness({}, {"engines": {"bngsim@nc=100": {"poplevel": 100.0, "psa": diag(10)},
                                         "bngsim@nc=30": {"poplevel": 30.0, "psa": diag(10)},
                                         "run_network": {}},
                             "psa": {"accuracy": {"nc=300": {"poplevel": 300,
                                                             "bngsim_psa": diag(10)}}}})
    rows = publish.psa_rows("psa-net", _member("psa-net"), corr)
    assert [r["engine"] for r in rows] == ["bngsim@nc=30", "bngsim@nc=100", "bngsim@nc=300"]
    r = rows[0]
    assert (r["kind"], r["poplevel"], r["trajectories"], r["speedup_median"], r["mbar_max"],
            r["mbar_max_reaction"], r["scaled_reactions"]) == (
        CORRECTNESS, 30.0, 10, 1.4, 7.5, 4, "4 6")
    timing = _timing({"references": {"bngsim@nc=30": {"poplevel": 30.0, "psa": diag(100)}}})
    (r,) = publish.psa_rows("psa-net", _member("psa-net"), timing)
    assert (r["kind"], r["trajectories"]) == (TIMING, 100)


def test_each_capability_has_its_extra_csvs():
    assert publish.extra_csvs("ode") == ["solver_stats.csv"]
    assert publish.extra_csvs("sens") == ["solver_stats.csv"]
    assert publish.extra_csvs("psa") == ["psa.csv"]
    assert publish.extra_csvs("ssa") == publish.extra_csvs("nf") == []


# --------------------------------------------------------------------------- #
# The manifest and README, and gather
# --------------------------------------------------------------------------- #
def test_the_manifest_records_the_wheels_build_and_the_readme_shows_it():
    feats = {"klu": True, "lapack_dense": False, "mir": False}
    cc = {"command": "gcc", "version": "gcc (conda-forge gcc 15.3.0-7) 15.3.0"}
    recs = [{"environment": {"bngsim": {"features": feats, "codegen_compiler": cc}}}] * 2
    assert publish.build_features(recs) == {"features": feats, "codegen_compiler": cc}
    assert publish.build_features([{"environment": {"bngsim": {}}}]) == {}
    text = summary._build_text({"features": feats, "codegen_compiler": cc})
    assert text == ("; built with klu (without lapack_dense, mir); code generation: "
                    "gcc (conda-forge gcc 15.3.0-7) 15.3.0")
    assert summary._build_text({"version": "0.17.2"}) == ""


def test_a_published_ode_suite_writes_solver_stats_and_lists_it(suite, tmp_path):  # noqa: F811
    import json

    from test_publish import FPS, NOW, _write_all

    problems, jobs = suite
    results = tmp_path / "results"
    _write_all(jobs, results)
    dest = publish.publish("ode-net", problems, jobs, results, tmp_path / "published", FPS,
                           root=tmp_path, now=NOW)
    manifest = json.loads((dest / "manifest.json").read_text())
    assert manifest["files"]["solver_stats"] == "solver_stats.csv"
    assert "psa" not in manifest["files"]
    with open(dest / "solver_stats.csv", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    # Each job's BNGsim (timing) and its roadrunner reference (both jobs).
    assert {(r["kind"], r["engine"]) for r in rows} == {
        (TIMING, "bngsim"), (CORRECTNESS, "roadrunner"), (TIMING, "roadrunner")}
    # Rebuilt from the snapshot alone, as bench publish --index does for every one.
    rebuilt = publish.snapshot_extra_tables(dest)
    assert publish.csv_text(publish.SOLVER_STATS_COLUMNS, rebuilt["solver_stats.csv"]) == (
        dest / "solver_stats.csv").read_text(encoding="utf-8")


def test_gathers_timing_row_carries_the_first_solves():
    job = SimpleNamespace(id="ode/m/x/auto/timing", problem="m", setting="auto", kind=TIMING,
                          capability="ode")
    first = {"bngsim": {"seconds": 0.2, "source": "after build", "warmup_round": False}}
    row = gather._row(job, {"outcome": "PASS", "measurements": {"first_solve": first}}, True)
    assert row["first_solve"] == first
    assert gather._row(job, {"outcome": "PASS", "measurements": {}}, True)["first_solve"] == {}



def test_an_amici_steady_modes_method_is_its_integrator_column():
    from bench.publish import solver_columns

    assert solver_columns({"mode": "integrationOnly (simulation to steady state)"},
                          "amici")["integrator"].startswith("integrationOnly")
    assert solver_columns({"mode": "newtonOnly (damped Newton, no integration fallback)"},
                          "amici_newton_only")["integrator"].startswith("newtonOnly")
