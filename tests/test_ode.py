"""The ODE capability's own logic: the engine registry and job generation,
preparing the netgen model, SBML export and column alignment, the run_network
command, reading BioNetGen output, and turning engine results into an outcome."""

from __future__ import annotations

import os
import signal
import sys
import types
from pathlib import Path

import numpy as np
import pytest

from conftest import fake_amici_sbml_importer

from bench import jobs, specs
from bench.capabilities import _common, ode

MODEL = r"""setOption("NumberPerQuantityUnit",6.0221e23)
begin model
begin parameters
  k1 1.0
end parameters
begin species
  A() 100
  B() 0
end species
begin reaction rules
  A() -> B() k1
end reaction rules
end model

begin actions
  generate_network({overwrite=>1})
  saveConcentrations()
  setParameter("k1",2.0)
  simulate({method=>"ode",t_end=>10,\
    n_steps=>100})
end actions
simulate_ode({t_end=>5,n_steps=>10})
"""

OLD_STYLE = r"""begin parameters
  k1 1.0
end parameters
begin species
  A() 100
end species
begin reaction rules
  A() -> 0 k1
end reaction rules
generate_network({overwrite=>1,\
  max_iter=>3})
simulate_ode({t_end=>10,n_steps=>100})
writeSBML()
"""

NETGEN = "generate_network({overwrite=>1,max_stoich=>{A=>2}})"


# --------------------------------------------------------------------------- #
# Registry and job generation
# --------------------------------------------------------------------------- #
def test_engines_id_names_bngsim_against_every_reference():
    # The id segment is derived from the populated registry, so adding a reference
    # engine re-ids and re-runs the jobs.
    assert ode.engines_id() == "bngsim-vs-" + "-".join(ode.REFERENCE_ENGINES)
    assert "run_network" in ode.REFERENCE_ENGINES and "roadrunner" in ode.REFERENCE_ENGINES


def test_registry_emits_one_correctness_and_one_timing_job(spec_data, write_spec):
    problem = specs.load(write_spec(spec_data))
    emitted = ode.jobs(problem)
    assert [j.kind for j in emitted] == ["correctness", "timing"]
    correctness, timing = emitted
    assert timing.requires == correctness.id
    assert all(ode.engines_id() in j.id for j in emitted)
    # The job timeout is a backstop behind the per-engine budgets, never tighter.
    budget = ode.engine_budget_seconds(problem)
    assert correctness.timeout_seconds >= (len(ode.REFERENCE_ENGINES) + 2) * budget


def test_reference_versions_are_part_of_the_ode_freshness_key(spec_data, write_spec, monkeypatch):
    # Each SBML-reading reference engine's version keys only this capability's
    # freshness (it is in the job definition, hence canonical()), never the global
    # per-kind fingerprint, so a roadrunner/copasi/amici change restales ode
    # results alone. run_network's version rides the global fingerprint, not here.
    monkeypatch.setattr(ode.env, "roadrunner_identity", lambda: {"version": "9.9.9"})
    monkeypatch.setattr(ode.env, "copasi_identity", lambda: {"version": "4.48.311"})
    monkeypatch.setattr(ode.env, "amici_identity", lambda: {"version": "1.1.0"})
    monkeypatch.setattr(ode.env, "bng3_identity", lambda: {"version": "3.0.0a1"})
    monkeypatch.setattr(ode.env, "catalyst_versions", lambda: {
        "catalyst": "17.2.1", "catalyst_environment": "abc"})
    problem = specs.load(write_spec(spec_data))
    correctness, _ = ode.jobs(problem)
    assert correctness.definition["reference_versions"] == {
        "roadrunner": "9.9.9", "copasi": "4.48.311", "amici": "1.1.0", "bng3": "3.0.0a1",
        "catalyst": "17.2.1", "catalyst_environment": "abc",
    }
    assert "reference_versions" in correctness.canonical()


def test_the_patched_amici_keys_apart_from_the_release_it_reports(spec_data, write_spec,
                                                                  monkeypatch):
    # The fork's build reports the release's version, 1.2.0: it is keyed on its label,
    # so a result from it can never be taken for one from stock 1.2.0, or vice versa.
    label = "1.2.0 + backported fixes (wshlavacek/AMICI v1.2.0-bench.2, f9f0dfe3)"
    problem = specs.load(write_spec(spec_data))
    keys = {}
    for name, ident in (("stock", {"version": "1.2.0"}),
                        ("patched", {"version": "1.2.0", "patched": True, "label": label})):
        monkeypatch.setattr(ode.env, "amici_identity", lambda ident=ident: ident)
        correctness, _ = ode.jobs(problem)
        keys[name] = correctness.definition["reference_versions"]["amici"]
    assert keys == {"stock": "1.2.0", "patched": label}


def test_a_net_source_gets_no_jobs(spec_data, write_spec):
    spec_data["source"]["format"] = "net"
    assert ode.jobs(specs.load(write_spec(spec_data))) == []


# --------------------------------------------------------------------------- #
# Netgen rewrite
# --------------------------------------------------------------------------- #
def test_netgen_model_keeps_the_model_and_drops_every_action():
    out = ode.netgen_bngl(MODEL, NETGEN)
    for kept in ("begin model", "A() -> B() k1", "end model",
                 'setOption("NumberPerQuantityUnit",6.0221e23)'):
        assert kept in out
    for dropped in ("simulate", "setParameter", "saveConcentrations", "begin actions",
                    "n_steps", "overwrite=>1})\n"):
        assert dropped not in out
    # The spec's call is the only netgen, and it comes last.
    assert out.count("generate_network") == 1
    assert out.rstrip().endswith(NETGEN)


def test_netgen_model_handles_top_level_actions_with_continuations():
    out = ode.netgen_bngl(OLD_STYLE, NETGEN)
    assert "max_iter" not in out  # the continuation line went with its action
    assert "simulate" not in out and "writeSBML" not in out
    assert "A() -> 0 k1" in out
    assert out.count("generate_network") == 1


def test_other_setoptions_are_dropped():
    out = ode.netgen_bngl('setOption("SpeciesLabel","HNauty")\n' + MODEL, NETGEN)
    assert "SpeciesLabel" not in out


# --------------------------------------------------------------------------- #
# run_network command and output
# --------------------------------------------------------------------------- #
@pytest.fixture
def fake_bin(monkeypatch):
    monkeypatch.setattr(ode.env, "run_network_bin", lambda: Path("/bng/bin/run_network"))
    # These tests pin the native flags BNG2.pl runs; isolate them from any glibc
    # tree in the real cache that would otherwise prepend a loader prefix.
    monkeypatch.setattr(ode.env, "run_network_launch", lambda: [])


def test_run_network_command_matches_what_bng2pl_runs(fake_bin):
    proto = {"t_start": 0, "t_end": 600, "n_steps": 300, "rtol": 1e-8, "atol": 1e-6,
             "sparse": False}
    cmd = ode.run_network_command(Path("m.net"), proto, Path("out/rn"))
    # step size = (600 - 0) / 300 = 2.0
    assert cmd == ["/bng/bin/run_network", "-o", "out/rn", "-p", "cvode", "-a", "1e-06",
                   "-r", "1e-08", "--cdat", "1", "--fdat", "0", "-g", "m.net", "m.net",
                   "2.0", "300"]


def test_sparse_and_start_time_flags(fake_bin):
    proto = {"t_start": 10, "t_end": 30, "n_steps": 4, "rtol": 1e-8, "atol": 1e-8,
             "sparse": True}
    cmd = ode.run_network_command(Path("m.net"), proto, Path("rn"))
    assert "-b" in cmd  # BNG2.pl passes -b for sparse=>1
    assert cmd[cmd.index("-i") + 1] == "10.0"
    assert cmd[-2:] == ["5.0", "4"]  # (30 - 10) / 4 = 5.0


def test_read_dat_parses_header_time_and_values(tmp_path):
    p = tmp_path / "x.cdat"
    p.write_text("#        time    S1    S2\n 0.0  1.0  2.0\n 0.5  1.5  2.5\n")
    t, v, names = ode.read_dat(p)
    np.testing.assert_array_equal(t, [0.0, 0.5])  # parsed decimal literals, exact
    np.testing.assert_array_equal(v, [[1.0, 2.0], [1.5, 2.5]])
    assert names == ["S1", "S2"]


def test_read_dat_reads_a_non_ascii_header_as_utf8(tmp_path):
    # A column name with a non-ASCII byte (an em dash). Read as UTF-8 whatever the
    # locale, so it does not raise under an ASCII locale (issue #9).
    p = tmp_path / "x.cdat"
    p.write_bytes("#  time  S—1\n 0.0  1.0\n".encode("utf-8"))
    _, v, names = ode.read_dat(p)
    np.testing.assert_array_equal(v, [[1.0]])
    assert names == ["S—1"]


def test_netgen_model_keeps_a_non_ascii_comment(tmp_path):
    # An em dash in a comment must survive the netgen rewrite and write out as UTF-8.
    text = "# rate — see paper\n" + MODEL
    out = ode.netgen_bngl(text, NETGEN)
    assert "—" in out
    p = tmp_path / "m.bngl"
    p.write_text(out, encoding="utf-8")
    assert p.read_text(encoding="utf-8") == out


def test_netgen_joins_a_continued_line_as_bng2pl_does():
    # A species graph continued after its "." must come out whole: BNG2.pl appends
    # the next line as it is, and a space put in would split the graph in two.
    text = MODEL.replace("end model", "begin seed species\n  A(b!1).\\\nB(a!1) 10\n"
                         "end seed species\nend model")
    out = ode.netgen_bngl(text, NETGEN)
    assert "A(b!1).B(a!1) 10" in out


def test_netgen_joins_one_line_so_a_blocks_end_survives_a_trailing_backslash():
    # A block's last statement ending in a backslash, then a blank line, then the
    # block's end -- common in fitted models written by a generator. Joining the
    # backslash with *everything* that followed glued `end functions` onto the
    # statement, and BNG2.pl then refused the model ("begin block before end of
    # previous block functions") on four rulehub models we recorded as its own
    # network generation failing (#283).
    text = MODEL.replace("end model",
                         "begin functions\n  f() = 1\\\n+2\\\n\nend functions\n"
                         "begin observables\n  Molecules A A()\nend observables\n"
                         "end model")
    out = ode.netgen_bngl(text, NETGEN)
    assert "f() = 1+2" in out
    assert "\nend functions\n" in out and "2end functions" not in out
    assert "begin observables" in out


def test_a_bng2pl_failure_is_reported_by_what_it_said_not_where():
    # BNG2.pl prints the reason and then the location on a line of its own, so the
    # last line alone is "  at line 49" and says nothing (#270).
    from bench.capabilities._common import bng2_failure

    out = ("BioNetGen version 2.9.5\nRead 5 parameters.\n"
           "ABORT: Syntax error (invalid trailing characters) in  0 Ray1() 0\n"
           "  at line 49\n")
    said = bng2_failure("", out)
    assert said.startswith("ABORT: Syntax error") and said.endswith("at line 49")
    # An ERROR line counts too, and the newest one wins.
    assert bng2_failure("ERROR: first\nERROR: second\n  at line 2\n", "") == \
        "ERROR: second at line 2"
    # With neither marker, the last two lines: a location and what came before it.
    assert bng2_failure("", "something broke\n  at line 7\n") == "something broke at line 7"
    assert bng2_failure("", "") == ""


def test_read_dat_without_header_names_columns(tmp_path):
    p = tmp_path / "x.cdat"
    p.write_text("0 1 2 3\n")
    _, v, names = ode.read_dat(p)
    assert v.shape == (1, 3) and names == ["S1", "S2", "S3"]


def test_network_size_counts_entries_not_comments(tmp_path):
    p = tmp_path / "m.net"
    p.write_text(
        "begin parameters\n 1 k1 1.0\nend parameters\n"
        "begin species\n 1 A() 100\n # a comment\n 2 B() 0\nend species\n"
        "begin reactions\n 1 1 2 k1\nend reactions\n"
    )
    assert ode.network_size(p) == {"species": 2, "reactions": 1}


# --------------------------------------------------------------------------- #
# Outcome
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize(
    "bn_error, ref_errors, passed, outcome",
    [
        (None, {}, True, "PASS"),
        (None, {}, False, "DIFF"),
        ("boom", {}, None, "EXCEPTION"),
        (None, {"run_network": "boom"}, None, "REFERENCE_FAILED"),
        # BNGsim failed and so did every reference -> the model, not an engine.
        ("boom", {"run_network": "boom", "roadrunner": "boom"}, None, "BAD_TEST"),
        # BNGsim failed but only one of two references did -> still BNGsim's fault.
        ("boom", {"run_network": "boom"}, None, "EXCEPTION"),
        # A reference failed and the one that ran agrees -> the reference's failure.
        (None, {"run_network": "boom"}, True, "REFERENCE_FAILED"),
        # A reference failed and the one that ran disagrees -> a wrong answer, which
        # no failure elsewhere may hide (Winter 2017: AMICI crashed, roadrunner and
        # COPASI disagree).
        (None, {"run_network": "boom"}, False, "DIFF"),
        # Every reference failed: nothing disagreed, whatever ``passed`` says.
        (None, {"run_network": "boom", "roadrunner": "boom"}, False, "REFERENCE_FAILED"),
    ],
)
def test_outcome_attributes_failure_to_the_right_engine(bn_error, ref_errors, passed, outcome):
    assert ode._outcome(bn_error, ref_errors, n_refs=2, passed=passed) == outcome


HELD_REFUSAL = ("NotSupportedError: UNSUPPORTED: held.not_supported: The held engine, the "
                "default for ODE runs, cannot run this model")


@pytest.mark.parametrize("ref_errors", [
    {}, {"run_network": "boom"}, {"run_network": "boom", "roadrunner": "boom"}])
@pytest.mark.parametrize("bn_error, alone, with_all", [
    # Refused by name (bngsim 0.22.0's default engine), or a construct it never ran.
    (HELD_REFUSAL, "UNSUPPORTED", "UNSUPPORTED"),
    ("ModelError: Model contains constructs bngsim cannot faithfully simulate under ODE: delay",
     "UNSUPPORTED", "UNSUPPORTED"),
    ("TIMEOUT: no result within the 1200 s per-engine budget (stopped in: first solve)",
     "TIMEOUT", "BAD_TEST"),
    # A solver that gave up failed, and did not decline.
    ("SimulationError: CVODE failed with flag -4", "EXCEPTION", "BAD_TEST"),
])
def test_an_ode_suite_records_a_model_bngsim_refuses_as_unsupported(
        ref_errors, bn_error, alone, with_all):
    # The sweeps and the sensitivity suites did; an ODE suite called a refusal a crash.
    registry = ("run_network", "roadrunner")
    _, outcome = ode._score(None, {}, {}, {"atol": 1e-8}, species=None, bn_error=bn_error,
                            ref_errors=ref_errors, not_applicable={}, registry=registry)
    assert outcome == (with_all if len(ref_errors) == len(registry) else alone)


# --------------------------------------------------------------------------- #
# Verdict and closeness
# --------------------------------------------------------------------------- #
def _decay(n_t=101, scale=1.0):
    t = np.linspace(0, 10, n_t)[:, None]
    return np.hstack([100 * np.exp(-t), 100 * (1 - np.exp(-t))]) * scale


def test_identical_trajectories_pass():
    v = ode._verdict(_decay(), _decay(), atol=1e-8)
    assert v["passed"] is True
    assert v["n_cells"] == 101 * 2


def test_a_ten_percent_error_fails():
    # The verdict measures error against each species' peak. A 10% error over the
    # whole trajectory reaches 10% of the peak, past the relative tolerance (1e-4)
    # and the hard ceiling (5% of peak), so no budget can forgive it.
    bad = _decay()
    bad[:, 0] *= 1.10
    assert ode._verdict(bad, _decay(), atol=1e-8)["passed"] is False


def test_error_where_a_species_has_decayed_is_judged_against_its_peak():
    # 10% of a value below 1% of the peak is under 0.1% of the peak: the verdict
    # forgives it by design (bngsim's differ), and the wrapper must not undo that.
    small = _decay()
    small[60:, 0] *= 1.10  # t >= 6: 100 e^-6 = 0.25, i.e. 0.25% of the peak of 100
    assert ode._verdict(small, _decay(), atol=1e-8)["passed"] is True


def test_a_species_with_no_signal_above_the_floor_is_not_judged():
    # bench #293: the species' whole range is at the floor, so one engine holding zero
    # where the other holds noise is not a disagreement. biomd0000000480's s6 to scale:
    # err 1.662e-11 against a peak of 1.663e-11 and a floor of 1e-11.
    atol = 1e-12
    floor = atol * ode.SPECIES_ATOL_FACTOR
    a, b = _decay(), _decay()
    a[:, 1] = 0.0
    b[:, 1] = 1.663 * floor                     # 1.66 floors: under SPECIES_FLOOR_SIGNAL
    check = ode.species_check(a, b, atol)
    assert check["passed"] is True
    assert check["n_fail"] == 0
    assert check["n_judged"] == 1               # the decaying species, not this one
    assert check["n_species"] == 2
    # The worst cell names a species the check actually decided, not the skipped one.
    assert check["worst"]["species"] == "#0"


def test_a_model_whose_every_species_is_at_the_floor_does_not_pass_vacuously():
    # Found in review of bench #293: with the floor as the only rule, two engines differing
    # by the full amplitude of *every* species judged nothing and so "passed". Such a model
    # is one whose protocol does not resolve it; when no species clears the floor, every
    # species is judged.
    atol = 1e-12
    a, b = np.zeros((5, 2)), np.full((5, 2), 2e-11)
    check = ode.species_check(a, b, atol)
    assert check["passed"] is False
    assert check["n_judged"] == 2


def test_a_model_at_the_floor_is_judged_on_every_species_not_only_its_largest():
    # Review round 4 of bench #293: judging only the largest species of a model that nothing
    # lifts off the floor passed a full-amplitude disagreement on a smaller one (species 1,
    # zero against 2.4 floors, beside an agreeing species at 2.5 floors).
    atol = 1e-12
    floor = atol * ode.SPECIES_ATOL_FACTOR
    a, b = np.zeros((5, 2)), np.zeros((5, 2))
    a[:, 0] = b[:, 0] = 2.5 * floor
    b[:, 1] = 2.4 * floor
    check = ode.species_check(a, b, atol)
    assert check["passed"] is False
    assert check["n_judged"] == 2 and check["failing"] == ["#1"]


def test_the_signal_cut_is_strictly_above_three_floors():
    # Beside a species with signal, one whose peak is exactly SPECIES_FLOOR_SIGNAL floors is
    # not judged; one just past it is.
    atol = 1e-12
    floor = atol * ode.SPECIES_ATOL_FACTOR
    assert ode.SPECIES_FLOOR_SIGNAL == 3.0
    for level, judged in ((ode.SPECIES_FLOOR_SIGNAL, 1), (1.01 * ode.SPECIES_FLOOR_SIGNAL, 2)):
        a, b = np.zeros((5, 2)), np.zeros((5, 2))
        a[:, 0] = b[:, 0] = 100 * floor
        b[:, 1] = level * floor
        check = ode.species_check(a, b, atol)
        assert check["n_judged"] == judged, level
        assert check["passed"] is (judged == 1), level


def test_the_artifact_is_skipped_beside_any_species_with_signal():
    # A relative second axis was tried and failed here: 1e-3 of the model's largest species
    # stops excluding anything once that species is under ~3000 floors, so the artifact came
    # back on any model without three decades of range. The floor must stay absolute: the
    # artifact is skipped however little its neighbour clears the floor by.
    atol = 1e-12
    floor = atol * ode.SPECIES_ATOL_FACTOR
    for model_max in (1e6, 1e3, 1e2, 1e1, 3.01):
        a, b = np.zeros((5, 2)), np.zeros((5, 2))
        a[:, 0] = b[:, 0] = model_max * floor      # a real species, both engines agree
        b[:, 1] = 1.663 * floor                    # the artifact: 1.66 floors, zero vs noise
        check = ode.species_check(a, b, atol)
        assert check["passed"] is True, model_max
        assert check["n_judged"] == 1, model_max


def test_two_engines_that_both_returned_no_number_have_not_agreed():
    # nan against nan is a zero difference and contributes no peak, so without a guard the
    # comparison passes on an empty judgment. Found in review of bench #293.
    nan = np.full((5, 2), np.nan)
    check = ode.species_check(nan, nan.copy(), 1e-9)
    assert check["passed"] is False
    assert check["n_judged"] == 2              # nothing clears the floor, so all are judged
    assert "number" in check["reason"]
    # but two engines that both hold every species at zero HAVE agreed
    zero = ode.species_check(np.zeros((5, 2)), np.zeros((5, 2)), 1e-9)
    assert zero["passed"] is True


def test_a_species_far_above_the_floor_is_judged_however_small_beside_its_neighbours():
    # The floor is absolute: 1e-6 against an atol of 1e-12 is 1e5 floors and is judged, even
    # though it is 1e-18 of the model's largest species.
    atol = 1e-12
    a, b = np.zeros((5, 2)), np.zeros((5, 2))
    a[:, 0] = b[:, 0] = 1e12
    b[:, 1] = 1e-6
    check = ode.species_check(a, b, atol)
    assert check["passed"] is False
    assert check["n_judged"] == 2


def test_a_non_finite_value_is_judged_whatever_its_peak():
    # The floor-signal rule must not swallow the rule above it: `peak` is built from the
    # finite values alone, so a species the reference reports as nan contributes nothing to
    # its own peak and would be skipped as "at the floor". It has no magnitude to be at the
    # floor with. Found in review of bench #293.
    atol = 1e-12
    for bad in (np.nan, np.inf):
        a, b = _decay(), _decay()
        a[:, 1] = 0.0
        b[:, 1] = bad
        check = ode.species_check(a, b, atol)
        assert check["passed"] is False, bad
        assert check["n_fail"] == 1, bad
        assert check["worst"]["species"] == "#1", bad


def test_a_species_just_above_the_floor_is_still_judged():
    # The rule must not swallow a species with real signal: the nearest real failure in
    # the 0.21.0 run sits at 49.6 floors, so an order of magnitude above the cut must fail.
    atol = 1e-12
    floor = atol * ode.SPECIES_ATOL_FACTOR
    a, b = _decay(), _decay()
    a[:, 1] = 0.0
    b[:, 1] = 50.0 * floor
    check = ode.species_check(a, b, atol)
    assert check["passed"] is False
    assert check["n_fail"] == 1
    assert check["n_judged"] == 2


def test_extra_trailing_row_is_ignored_not_misaligned():
    longer = np.vstack([_decay(), _decay()[-1:]])
    v = ode._verdict(longer, _decay(), atol=1e-8)
    assert v["passed"] is True
    assert v["shapes"] == {"bngsim": [102, 2], "reference": [101, 2]}


# --------------------------------------------------------------------------- #
# SBML export and column alignment
# --------------------------------------------------------------------------- #
def test_roadrunner_engine_refuses_an_unalignable_species():
    # A BNGsim species with no SBML id is an alignment failure, caught loudly
    # before any simulation -- the one real correctness risk.
    with pytest.raises(RuntimeError, match="cannot align"):
        ode.RoadRunnerODE(Path("unused.xml"), ["A()", "B()"], {"A()": "A"},
                          {"t_start": 0, "t_end": 1, "n_steps": 1, "rtol": 1e-8, "atol": 1e-8})


def test_copasi_engine_refuses_an_unalignable_species():
    # Same alignment guard as roadrunner: no basico import happens before it.
    with pytest.raises(RuntimeError, match="cannot align"):
        ode.CopasiODE(Path("unused.xml"), ["A()", "B()"], {"A()": "A"},
                      {"t_start": 0, "t_end": 1, "n_steps": 1, "rtol": 1e-8, "atol": 1e-8})


class _FakeBasico:
    """Stands in for the ``basico`` module: records the run_time_course call and
    returns a DataFrame whose columns are SBML ids in an arbitrary order, so the
    adapter's reorder-by-id is what makes the output BNGsim-ordered."""

    def __init__(self):
        self.load_calls = []
        self.run_calls = []

    def load_model(self, path):
        self.load_calls.append(path)
        return f"datamodel:{path}"

    def run_time_course(self, *args, **kwargs):
        import pandas as pd

        self.run_calls.append((args, kwargs))
        # Columns deliberately NOT in BNGsim order (B before A); the adapter must
        # reindex to its `selections`.
        df = pd.DataFrame({"idB": [0.0, 1.0, 2.0], "idA": [9.0, 8.0, 7.0]})
        df.index.name = "Time"
        return df


@pytest.fixture
def fake_basico(monkeypatch):
    fake = _FakeBasico()
    monkeypatch.setitem(sys.modules, "basico", fake)
    return fake


def test_copasi_run_selects_amount_columns_in_bngsim_order(fake_basico):
    # Species A() then B(); their SBML ids are idA, idB. The engine must return the
    # idA column first (BNGsim order), not the DataFrame's native order.
    eng = ode.CopasiODE(Path("m.xml"), ["A()", "B()"], {"A()": "idA", "B()": "idB"},
                        {"t_start": 0, "t_end": 10, "n_steps": 2, "rtol": 1e-8, "atol": 1e-8})
    out = eng.trajectory(eng.run())
    assert out.shape == (3, 2)
    # Column 0 is idA (9,8,7), column 1 is idB (0,1,2) -- reordered to BNGsim order.
    assert list(out[:, 0]) == [9.0, 8.0, 7.0]
    assert list(out[:, 1]) == [0.0, 1.0, 2.0]


def test_copasi_run_asks_for_concentrations_not_particle_numbers(fake_basico):
    # The correctness-critical choice: concentration matches a unit-compartment
    # BNG SBML; use_numbers would be off by Avogadro. Also deterministic LSODA, the
    # fixed interval count, SBML-id columns, and duration = t_end - t_start.
    eng = ode.CopasiODE(Path("m.xml"), ["A()"], {"A()": "idA"},
                        {"t_start": 2, "t_end": 12, "n_steps": 5, "rtol": 1e-7, "atol": 1e-9})
    eng.run()
    (args, kwargs) = fake_basico.run_calls[0]
    assert args == (2.0, 10.0, 5)  # (start, duration, intervals); duration = 12 - 2
    assert kwargs["method"] == "deterministic"
    assert kwargs["use_concentrations"] is True
    assert "use_numbers" not in kwargs
    assert kwargs["use_sbml_id"] is True
    assert kwargs["automatic"] is False
    assert kwargs["r_tol"] == 1e-7 and kwargs["a_tol"] == 1e-9


def test_copasi_warm_is_a_fresh_run(fake_basico):
    # BASICO resets to initial state each call, so warm == run (no reset step of
    # our own); both issue a run_time_course.
    eng = ode.CopasiODE(Path("m.xml"), ["A()"], {"A()": "idA"},
                        {"t_start": 0, "t_end": 1, "n_steps": 1, "rtol": 1e-8, "atol": 1e-8})
    eng.warm()
    eng.warm()
    assert len(fake_basico.run_calls) == 2


def test_copasi_config_reports_amount_output(fake_basico, monkeypatch):
    monkeypatch.setattr(ode.env, "copasi_identity", lambda: {"version": "4.48.311"})
    eng = ode.CopasiODE(Path("m.xml"), ["A()"], {"A()": "idA"},
                        {"t_start": 0, "t_end": 1, "n_steps": 1, "rtol": 1e-8, "atol": 1e-8})
    cfg = eng.config()
    assert cfg["output"] == "amount"
    assert cfg["version"] == "4.48.311"
    assert "load_seconds" in cfg


# --------------------------------------------------------------------------- #
# AmiciODE (fake amici; the real engine compiles a C++ model, exercised by the
# doctor self-test and the integration smoke, not here)
# --------------------------------------------------------------------------- #
class _FakeSolver:
    def __init__(self):
        self.rtol = self.atol = None
        self.sensi = self.lmm = None

    def set_relative_tolerance(self, x):
        self.rtol = x

    def set_absolute_tolerance(self, x):
        self.atol = x

    def set_sensitivity_order(self, s):
        self.sensi = s

    def set_linear_multistep_method(self, m):
        self.lmm = m


class _FakeModel:
    def __init__(self, state_ids, x):
        self._state_ids = state_ids
        self._x = x
        self.timepoints = None
        self.solvers = []

    def set_timepoints(self, ts):
        self.timepoints = list(ts)

    def get_state_ids(self):
        return list(self._state_ids)

    def get_state_ids_solver(self):  # must NOT be used for rdata.x columns
        raise AssertionError("adapter must use get_state_ids(), not get_state_ids_solver()")

    def create_solver(self):
        s = _FakeSolver()
        self.solvers.append(s)
        return s


class _FakeRData:
    def __init__(self, x, status=0, ts=None):
        self.x = x
        self.status = status
        # The output times, as AMICI's ReturnData carries them.
        self.ts = np.arange(len(x), dtype=float) if ts is None else np.asarray(ts, float)


class _FakeAmici(types.ModuleType):
    """A fake top-level ``amici`` module plus its ``amici.sim.sundials`` submodule,
    wired into ``sys.modules`` so the adapter's imports resolve to it. ``rdata.x``
    columns follow ``get_state_ids()`` in a deliberately non-BNGsim order, so the
    adapter's reorder-by-id is what aligns the output."""

    def __init__(self, *, state_ids, x, status=0):
        super().__init__("amici")
        self._state_ids = state_ids
        self._x = np.asarray(x, dtype=float)
        self._status = status
        self.sbml2amici_calls = []
        self.run_calls = []
        self._model = _FakeModel(state_ids, self._x)

        outer = self

        class _Importer:
            def __init__(self, path):
                self.path = path

            def sbml2amici(self, name, outdir, **kwargs):
                outer.sbml2amici_calls.append((name, outdir, kwargs))

        self._sbml_importer = _Importer

        class _Module:
            def get_model(self):
                return outer._model

        self.import_model_module = lambda name, outdir: _Module()

        # The amici.sim.sundials submodule the adapter's run() imports from.
        sundials = types.ModuleType("amici.sim.sundials")
        sundials.SensitivityOrder = types.SimpleNamespace(none="none")
        sundials.LinearMultistepMethod = types.SimpleNamespace(BDF="BDF")

        def _run_simulation(model, solver):
            outer.run_calls.append((model, solver))
            ts = model.timepoints if model.timepoints is not None and \
                len(model.timepoints) == len(outer._x) else None
            return _FakeRData(outer._x, status=outer._status, ts=ts)

        sundials.run_simulation = _run_simulation
        self._sundials = sundials


@pytest.fixture
def fake_amici(monkeypatch):
    # state ids B,A (NOT BNGsim order A,B); x columns follow that: col0=B, col1=A.
    x = np.array([[0.0, 9.0], [1.0, 8.0], [2.0, 7.0]])
    fake = _FakeAmici(state_ids=["B", "A"], x=x)
    monkeypatch.setitem(sys.modules, "amici", fake)
    monkeypatch.setitem(sys.modules, "amici.sim", types.ModuleType("amici.sim"))
    monkeypatch.setitem(sys.modules, "amici.sim.sundials", fake._sundials)
    fake_amici_sbml_importer(monkeypatch, fake._sbml_importer)
    return fake


def test_amici_engine_refuses_an_unalignable_species(fake_amici):
    # A BNGsim species with no SBML id fails before any compile, like roadrunner.
    with pytest.raises(RuntimeError, match="cannot align"):
        ode.AmiciODE(Path("m.xml"), ["A()", "B()"], {"A()": "A"},
                     {"t_start": 0, "t_end": 1, "n_steps": 1, "rtol": 1e-8, "atol": 1e-8})


def test_amici_run_selects_state_columns_in_bngsim_order(fake_amici):
    # BNGsim order A() then B() -> ids A, B. rdata.x columns are [B, A], so the
    # adapter must return column 1 (A: 9,8,7) first, then column 0 (B: 0,1,2).
    eng = ode.AmiciODE(Path("m.xml"), ["A()", "B()"], {"A()": "A", "B()": "B"},
                       {"t_start": 0, "t_end": 10, "n_steps": 2, "rtol": 1e-8, "atol": 1e-8})
    out = eng.run()
    assert out.shape == (3, 2)
    assert list(out[:, 0]) == [9.0, 8.0, 7.0]
    assert list(out[:, 1]) == [0.0, 1.0, 2.0]


def test_amici_compiles_without_sensitivity_code_and_sets_timepoints(fake_amici):
    ode.AmiciODE(Path("m.xml"), ["A()"], {"A()": "A"},
                 {"t_start": 0, "t_end": 10, "n_steps": 2, "rtol": 1e-8, "atol": 1e-8})
    (name, outdir, kwargs) = fake_amici.sbml2amici_calls[0]
    assert kwargs["generate_sensitivity_code"] is False
    # n_steps+1 output points, including both ends.
    assert fake_amici._model.timepoints == [0.0, 5.0, 10.0]


def test_amici_run_uses_a_fresh_solver_configured_for_deterministic_bdf(fake_amici):
    eng = ode.AmiciODE(Path("m.xml"), ["A()"], {"A()": "A"},
                       {"t_start": 0, "t_end": 1, "n_steps": 1, "rtol": 1e-7, "atol": 1e-9})
    eng.run()
    eng.run()
    # A new solver per run (no carried CVODES state -- the hazard of the 1.2.0
    # release, AMICI-dev/AMICI#3512).
    assert len(fake_amici._model.solvers) == 2
    s = fake_amici._model.solvers[0]
    assert s.rtol == 1e-7 and s.atol == 1e-9
    assert s.sensi == "none"
    assert s.lmm == "BDF"


def test_amici_run_rejects_a_nonzero_status(monkeypatch):
    x = np.array([[1.0, 0.0], [0.5, 0.5]])
    _install_fake_amici(monkeypatch, _FakeAmici(state_ids=["A", "B"], x=x, status=1))
    eng = ode.AmiciODE(Path("m.xml"), ["A()"], {"A()": "A"},
                       {"t_start": 0, "t_end": 1, "n_steps": 1, "rtol": 1e-8, "atol": 1e-8})
    with pytest.raises(RuntimeError, match="status 1"):
        eng.run()


def _install_fake_amici(monkeypatch, fake):
    monkeypatch.setitem(sys.modules, "amici", fake)
    monkeypatch.setitem(sys.modules, "amici.sim", types.ModuleType("amici.sim"))
    monkeypatch.setitem(sys.modules, "amici.sim.sundials", fake._sundials)
    fake_amici_sbml_importer(monkeypatch, fake._sbml_importer)


@pytest.mark.parametrize("bad", [np.nan, np.inf, -np.inf])
def test_amici_run_rejects_nan_with_success_status(monkeypatch, bad):
    # AMICI-dev/AMICI#3513 (open): status 0 but a NaN row. A silent NaN would slip
    # past the verdict's NaN-skipping metric, so the adapter must reject it -- in a
    # species no comparison reads (B) too, and an infinity as a NaN.
    x = np.array([[1.0, 0.0], [0.5, bad]])
    _install_fake_amici(monkeypatch, _FakeAmici(state_ids=["A", "B"], x=x, status=0))
    eng = ode.AmiciODE(Path("m.xml"), ["A()"], {"A()": "A"},
                       {"t_start": 0, "t_end": 1, "n_steps": 1, "rtol": 1e-8, "atol": 1e-8})
    with pytest.raises(_common.AmiciNonFiniteOutput,
                       match=r"non-finite output with status success \(AMICI-dev/AMICI#3513\)"
                             r": 1 of 4 values of rdata.x, first at t = 1.0"):
        eng.run()


def test_an_amici_nan_with_success_status_is_amicis_failure_not_a_diff(monkeypatch, tmp_path):
    # The whole correctness job, with the real AmiciODE adapter on a stand-in AMICI
    # that returns a row of NaN with status 0 (#3513) at one output time: AMICI is
    # recorded as failed, with the reason; it is never scored, so its NaN can
    # neither pass nor turn into a DIFF of BNGsim, and BNGsim is still judged
    # against the reference that ran.
    x = _decay()
    x[37] = np.nan
    _install_fake_amici(monkeypatch, _FakeAmici(state_ids=["idB", "idA"], x=x, status=0))
    monkeypatch.setattr(ode, "_prepare", lambda problem, ctx: _correctness_prep())
    monkeypatch.setattr(ode, "BngsimODE", _fake_bngsim())
    monkeypatch.setattr(ode, "REFERENCE_ENGINES", {
        "good": _fake_reference(), "amici": ode.AmiciODE})
    rec = ode.run_correctness(job=None, problem=None, ctx={
        "workdir": str(tmp_path), "subprocess_timeout": 60, "engine_budget_seconds": 30.0})
    assert rec["outcome"] == "REFERENCE_FAILED"
    assert rec["amici_error"].startswith(
        "AmiciNonFiniteOutput: non-finite output with status success (AMICI-dev/AMICI#3513)")
    assert "first at t = 3.7" in rec["amici_error"]
    assert "amici" not in rec["verdicts"]
    assert rec["verdicts"]["good"]["passed"] is True


def test_amici_config_reports_cvodes_bdf_amounts(fake_amici, monkeypatch):
    # The patched build reports the release's version; the config names it by its label.
    label = "1.2.0 + backported fixes (wshlavacek/AMICI v1.2.0-bench.2, f9f0dfe3)"
    monkeypatch.setattr(ode.env, "amici_identity",
                        lambda: {"version": "1.2.0", "patched": True, "label": label})
    eng = ode.AmiciODE(Path("m.xml"), ["A()"], {"A()": "A"},
                       {"t_start": 0, "t_end": 1, "n_steps": 1, "rtol": 1e-8, "atol": 1e-8})
    cfg = eng.config()
    assert cfg["integrator"] == "CVODES BDF"
    assert cfg["output"] == "amount"
    assert cfg["sensitivities"] == "none"
    assert cfg["version"] == label
    assert "load_seconds" in cfg and "codegen_seconds" in cfg


@pytest.mark.integration
def test_export_sbml_round_trips_bngsim_species_order(tmp_path):
    # BNGsim's column order, the SBML name attribute, and the SBML id line up, so a
    # name map lets a reader request columns in BNGsim order (needs bngsim/libsbml).
    pytest.importorskip("bngsim")
    pytest.importorskip("libsbml")
    net = tmp_path / "m.net"
    net.write_text(
        "begin parameters\n 1 k1 1.0\nend parameters\n"
        "begin species\n 1 Zed() 50\n 2 Apple() 100\n 3 Mid() 0\nend species\n"
        "begin reactions\n 1 2 3 k1\nend reactions\nbegin groups\nend groups\n"
    )
    sbml, species_names, name_to_id = ode.export_sbml(net, tmp_path / "m.xml")
    assert sbml.exists()
    assert species_names == ["Zed()", "Apple()", "Mid()"]
    # Every BNGsim species maps to an SBML id, so the engine can align by name.
    assert all(n in name_to_id for n in species_names)
    assert len(set(name_to_id[n] for n in species_names)) == len(species_names)


# A predator-prey oscillator whose AMICI run takes about 17,000 CVODES steps over
# 0-300 at rtol = atol = 1e-10: under 10,000 in every one of its 10 output intervals,
# over AMICI's default budget of 10,000 for the whole run.
LOTKA_VOLTERRA_NET = """begin parameters
    1 k1    1  # Constant
    2 k2    0.01  # Constant
    3 k3    1  # Constant
end parameters
begin species
    1 X() 100
    2 Y() 50
end species
begin reactions
    1 1 1,1 k1 #birth
    2 1,2 2,2 k2 #predation
    3 2 0 k3 #death
end reactions
"""


@pytest.mark.integration
def test_amicis_step_budget_is_for_the_whole_run(tmp_path, monkeypatch):
    # A SED-ML's max_steps counts per output interval; AMICI's counts over the whole
    # run, so the harness gives AMICI the count times the intervals. With AMICI's own
    # default the run stops partway, and the failure names that limit.
    pytest.importorskip("amici")
    pytest.importorskip("bngsim")
    from bench import amici_cache
    from bench.capabilities._common import run_isolated

    monkeypatch.setenv(amici_cache.ENV_VAR, "off")  # compiled here, stored nowhere
    net = tmp_path / "lv.net"
    net.write_text(LOTKA_VOLTERRA_NET)
    sbml, names, name_to_id = ode.export_sbml(net, tmp_path / "lv.xml")
    proto = {"t_start": 0, "t_end": 300.0, "n_steps": 10, "rtol": 1e-10, "atol": 1e-10}

    def both(stage):
        out = {}
        for key, p in (("default", proto), ("sedml", {**proto, "max_steps": 10000})):
            eng = ode.AmiciODE(sbml, names, name_to_id, p)
            try:
                eng.run()
                rdata, solver = eng._last
                out[key] = {"steps": int(np.asarray(rdata.numsteps)[-1]),
                            "budget": int(solver.get_max_steps())}
            except RuntimeError as exc:
                out[key] = {"error": str(exc)}
        return np.zeros(1), out

    res = run_isolated(both, 1800.0, tmp_path / "amici_child")
    assert "error" not in res, res.get("error")
    out = res["config"]
    assert out["default"]["error"].startswith(
        "AMICI simulation failed with status -1 (too much work: it used up its step budget "
        "for the whole run, AMICI's default of 10000 steps, before t = ")
    assert out["sedml"]["budget"] == 100000
    assert 10000 < out["sedml"]["steps"] < 100000


# A -> B at 1, B -> A at 0.5: smooth, so it soon settles to about one step per output
# interval, and a small budget runs out at AMICI's own check before an output time.
_REVERSIBLE_SBML = """<?xml version="1.0" encoding="UTF-8"?>
<sbml xmlns="http://www.sbml.org/sbml/level3/version2/core" level="3" version="2">
 <model id="rev"><listOfCompartments><compartment id="c" size="1" constant="true"/>
 </listOfCompartments><listOfSpecies>
 <species id="A" compartment="c" initialAmount="100" hasOnlySubstanceUnits="true"
  boundaryCondition="false" constant="false"/>
 <species id="B" compartment="c" initialAmount="0" hasOnlySubstanceUnits="true"
  boundaryCondition="false" constant="false"/></listOfSpecies>
 <listOfParameters><parameter id="k" value="1" constant="true"/>
 <parameter id="kb" value="0.5" constant="true"/></listOfParameters><listOfReactions>
 <reaction id="r1" reversible="false"><listOfReactants><speciesReference species="A"
  stoichiometry="1" constant="true"/></listOfReactants><listOfProducts><speciesReference
  species="B" stoichiometry="1" constant="true"/></listOfProducts><kineticLaw><math
  xmlns="http://www.w3.org/1998/Math/MathML"><apply><times/><ci>k</ci><ci>A</ci></apply>
 </math></kineticLaw></reaction>
 <reaction id="r2" reversible="false"><listOfReactants><speciesReference species="B"
  stoichiometry="1" constant="true"/></listOfReactants><listOfProducts><speciesReference
  species="A" stoichiometry="1" constant="true"/></listOfProducts><kineticLaw><math
  xmlns="http://www.w3.org/1998/Math/MathML"><apply><times/><ci>kb</ci><ci>B</ci></apply>
 </math></kineticLaw></reaction></listOfReactions></model></sbml>
"""


@pytest.mark.integration
def test_amici_names_every_way_it_reports_a_used_up_budget(tmp_path):
    # With the real AMICI: a forward run whose budget runs out at an output time
    # (status -99), an adjoint's backward pass, and a simulation to a steady state
    # (-99, posteq_status -2) each name the budget they used up.
    pytest.importorskip("amici")
    from bench.capabilities._common import amici_failure, run_isolated

    xml = tmp_path / "rev.xml"
    xml.write_text(_REVERSIBLE_SBML)

    def runs(stage):
        import amici
        from amici.importers.sbml import SbmlImporter
        from amici.sim import sundials as ss

        SbmlImporter(str(xml)).sbml2amici("rev", str(tmp_path / "rev"), verbose=False)
        model = amici.import_model_module("rev", str(tmp_path / "rev")).get_model()
        out = {}

        def solver(max_steps, adjoint=False, backward=0):
            s = model.create_solver()
            s.set_relative_tolerance(1e-6)
            s.set_absolute_tolerance(1e-6)
            s.set_max_steps(max_steps)
            if backward:
                s.set_max_steps_backward_problem(backward)
            if adjoint:
                s.set_sensitivity_order(ss.SensitivityOrder.first)
                s.set_sensitivity_method(ss.SensitivityMethod.adjoint)
            return s

        model.set_timepoints(np.linspace(0, 100, 1001).tolist())
        out["forward"] = []
        for budget in range(40, 200, 10):
            s = solver(budget)
            r = ss.run_simulation(model, s)
            out["forward"].append((budget, int(r.status), amici_failure(r, s)))
        edata = ss.ExpData(model)
        edata.set_measurements(np.ones(1001 * model.ny).tolist())
        edata.set_noise_scales(np.ones(1001 * model.ny).tolist())
        s = solver(100000, adjoint=True, backward=30)
        r = ss.run_simulation(model, s, edata)
        out["backward"] = (int(r.status), amici_failure(r, s, None, "adjoint simulation"))
        model.set_timepoints([np.inf])
        model.set_steady_state_computation_mode(ss.SteadyStateComputationMode_integrationOnly)
        s = solver(5)
        r = ss.run_simulation(model, s)
        out["steady"] = (int(r.status), amici_failure(r, s),
                         [int(v) for v in np.asarray(r.posteq_status).ravel()])
        return np.zeros(1), out

    res = run_isolated(runs, 1800.0, tmp_path / "amici_child")
    assert "error" not in res, res.get("error")
    out = res["config"]
    # Whether a budget runs out inside an interval (-1) or at an output time (-99)
    # depends on where its last step lands; here, with few steps per interval, -99.
    assert -99 in {status for _, status, _ in out["forward"]}, out["forward"]
    for budget, status, msg in out["forward"]:
        word = "at" if status == -99 else "before"
        assert msg.startswith(f"AMICI simulation failed with status {status} (too much work: it "
                              f"used up its step budget for the whole run, {budget} steps, "
                              f"{word} t = "), msg
    status, msg = out["backward"]
    assert status in (-1, -99), out
    assert (f"AMICI adjoint simulation failed with status {status} (too much work in the "
            "adjoint's backward pass: it used up the backward step budget, 30 steps, at t = "
            ) in msg, msg
    status, msg, posteq = out["steady"]
    assert (status, posteq[1]) == (-99, -2), out
    assert msg.startswith("AMICI simulation failed with status -99 (too much work: the "
                          "simulation to a steady state used up its step budget, 5 steps, "
                          "at t = "), msg


# --------------------------------------------------------------------------- #
# sparse_check: run_network's authors' setting, judged against its dense run
# --------------------------------------------------------------------------- #
class _FakeRunNetwork:
    """Stands in for ``RunNetworkODE`` in sparse_check: records the sparse flag it
    was built with and returns fixed values (or raises)."""

    calls: list[bool] = []
    values = None
    error = None

    def __init__(self, net, proto, out_prefix, *, sparse, timeout):
        type(self).calls.append(sparse)
        self._sparse = sparse

    def run(self):
        if type(self).error:
            raise RuntimeError(type(self).error)
        return type(self).values

    @staticmethod
    def trajectory(values):
        return np.array(values)


@pytest.fixture
def fake_run_network(monkeypatch):
    _FakeRunNetwork.calls = []
    _FakeRunNetwork.values = _decay()
    _FakeRunNetwork.error = None
    monkeypatch.setattr(ode, "RunNetworkODE", _FakeRunNetwork)
    return _FakeRunNetwork


def test_sparse_check_skipped_when_the_model_does_not_ask_for_sparse(fake_run_network):
    assert ode.sparse_check(Path("m.net"), {"sparse": False, "atol": 1e-8}, Path("."),
                            _decay(), 60) is None
    assert fake_run_network.calls == []


def test_sparse_run_that_matches_dense_is_trusted(fake_run_network):
    check = ode.sparse_check(Path("m.net"), {"sparse": True, "atol": 1e-8}, Path("."),
                             _decay(), 60)
    assert fake_run_network.calls == [True]  # the authors' setting, -b
    assert check["agrees_with_dense"] is True


def test_sparse_run_that_leaves_the_dense_solution_is_not_trusted(fake_run_network):
    wrong = _decay()
    wrong[:, 1] *= 1.10  # 10% of peak on a moving species: well past the 5% ceiling
    fake_run_network.values = wrong
    check = ode.sparse_check(Path("m.net"), {"sparse": True, "atol": 1e-8}, Path("."),
                             _decay(), 60)
    assert check["agrees_with_dense"] is False


def test_sparse_run_that_fails_is_not_trusted(fake_run_network):
    fake_run_network.error = "CVSpgmr failed"
    check = ode.sparse_check(Path("m.net"), {"sparse": True, "atol": 1e-8}, Path("."),
                             _decay(), 60)
    assert check["agrees_with_dense"] is False and "CVSpgmr" in check["error"]


# --------------------------------------------------------------------------- #
# Timing prep failure
# --------------------------------------------------------------------------- #
def test_timing_prep_failure_is_a_bad_test_row_not_an_exception(monkeypatch):
    # A model that cannot be read/built must be a labelled BAD_TEST row (as in the
    # correctness job), not the worker's generic EXCEPTION or a missing row (issue
    # #9). The failure happens in _prepare, before any engine runs.
    def boom(problem, ctx):
        raise UnicodeDecodeError("ascii", b"\xe2", 0, 1, "ordinal not in range(128)")

    monkeypatch.setattr(ode, "_prepare", boom)
    rec = ode.run_timing(job=None, problem=None, ctx={})
    assert rec["outcome"] == "BAD_TEST"
    assert "UnicodeDecodeError" in rec["error"]


def _timing_job(min_rounds=2, max_rounds=2):
    # A stand-in Job carrying only what run_timing reads: the timing protocol.
    return types.SimpleNamespace(definition={"timing": {
        "warmup_rounds": 1, "min_rounds": min_rounds, "max_rounds": max_rounds,
        "budget_seconds": 0.0}})


def _fake_bngsim():
    class FakeBngsim:
        def __init__(self, net, proto):
            pass

        def run(self):
            return _decay()

        warm = run

        @staticmethod
        def trajectory(values):
            return np.asarray(values)

        def config(self, result=None):
            return {"codegen_backend": "fake", "linear_solver": "dense"}

    return FakeBngsim


def _fake_reference(error=None):
    # An SBML-reading reference like roadrunner/copasi: constructs from prep and
    # runs to a fixed trajectory, or raises in run()/warm() to model a crasher.
    class FakeRef:
        INPUT = "sbml"

        def __init__(self, sbml, species_names, name_to_id, proto):
            pass

        def run(self):
            if error:
                raise RuntimeError(error)
            return _decay()

        warm = run

        @staticmethod
        def trajectory(values):
            return np.asarray(values)

        def config(self):
            return {"engine": "fake"}

    return FakeRef


def test_timing_drops_a_crashing_reference_and_times_the_rest(monkeypatch, tmp_path):
    # The 5-engine shakedown case: one reference (like COPASI on beta_catenin)
    # raises inside run(), not __init__. It must be recorded and dropped from the
    # timed set while BNGsim and the surviving references are still timed -- never
    # crash the whole timing job (as it would without per-engine fault isolation).
    proto = {"t_start": 0, "t_end": 10, "n_steps": 100, "rtol": 1e-8, "atol": 1e-6,
             "sparse": False}
    prep = {"net": Path("m.net"), "sbml": Path("m.xml"), "proto": proto, "info": {},
            "species_names": ["A()", "B()"], "name_to_id": {"A()": "idA", "B()": "idB"}}
    monkeypatch.setattr(ode, "_prepare", lambda problem, ctx: prep)
    monkeypatch.setattr(ode, "BngsimODE", _fake_bngsim())
    monkeypatch.setattr(ode, "REFERENCE_ENGINES", {
        "good": _fake_reference(),
        "bad": _fake_reference(error="KeyError: \"['I'] not in index\""),
    })

    rec = ode.run_timing(job=_timing_job(), problem=None,
                         ctx={"workdir": str(tmp_path), "subprocess_timeout": 60,
                              "engine_budget_seconds": 60})

    m = rec["measurements"]
    # BNGsim and the surviving reference are timed; the crasher is not.
    assert set(m["times"]) == {"bngsim", "good"}
    assert "bad" not in m["references"] and "good" in m["references"]
    # The failure is recorded and attributed, exactly as the correctness job does.
    assert rec["bad_error"].startswith("RuntimeError") and "['I']" in rec["bad_error"]
    assert "bad_error" not in m and "good_error" not in rec
    # engine_roles is derived from the surviving engines, so it never lists a
    # dropped engine (nor drifts from the registry).
    assert set(m["engine_roles"]) == {"bngsim", "good"}
    # A dropped reference does not fail the row; the survivors reproduced.
    assert rec["outcome"] == "PASS"
    assert m["reproducibility"]["good"]["passed"] is True
    assert "bad" not in m["reproducibility"]


def _segfault():
    """Kill this process as a library's segfault would, without a traceback or a core
    file (in a forked child: run_isolated's)."""
    import faulthandler
    import resource
    faulthandler.disable()
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    os.kill(os.getpid(), signal.SIGSEGV)


def _segfaulting_reference():
    # A reference whose library kills the process outright in its trial run, as
    # COPASI did in its build + trial on Koo 2013's Antimony (worker exit -11).
    class SegfaultRef(_fake_reference()):
        def run(self):
            _segfault()

        warm = run

    return SegfaultRef


def test_timing_drops_a_reference_that_kills_its_process_and_times_the_rest(
        monkeypatch, tmp_path):
    # The trial runs in a forked child first, so a segfault there is recorded and the
    # reference dropped; without that it would take this process (the worker) down.
    proto = {"t_start": 0, "t_end": 10, "n_steps": 100, "rtol": 1e-8, "atol": 1e-6,
             "sparse": False}
    prep = {"net": Path("m.net"), "sbml": Path("m.xml"), "proto": proto, "info": {},
            "species_names": ["A()", "B()"], "name_to_id": {"A()": "idA", "B()": "idB"}}
    monkeypatch.setattr(ode, "_prepare", lambda problem, ctx: prep)
    monkeypatch.setattr(ode, "BngsimODE", _fake_bngsim())
    monkeypatch.setattr(ode, "REFERENCE_ENGINES", {
        "good": _fake_reference(), "segv": _segfaulting_reference()})

    rec = ode.run_timing(job=_timing_job(), problem=None,
                         ctx={"workdir": str(tmp_path), "subprocess_timeout": 60,
                              "engine_budget_seconds": 60})

    m = rec["measurements"]
    assert set(m["times"]) == {"bngsim", "good"}
    assert rec["segv_error"] == f"crashed: killed by signal {int(signal.SIGSEGV)}"
    assert "segv" not in m["references"]
    assert rec["outcome"] == "PASS"


def test_correctness_prep_failure_is_a_bad_test_row(monkeypatch):
    def boom(problem, ctx):
        raise RuntimeError("BNG2.pl network generation failed")

    monkeypatch.setattr(ode, "_prepare", boom)
    rec = ode.run_correctness(job=None, problem=None, ctx={})
    assert rec["outcome"] == "BAD_TEST"
    assert "network generation failed" in rec["error"]


# --------------------------------------------------------------------------- #
# Closeness and reproducibility
# --------------------------------------------------------------------------- #
def test_max_error_over_peak_is_the_worst_species():
    ref = _decay()
    bad = ref.copy()
    bad[:, 0] *= 1.10  # |a - b| = 0.1 |b| everywhere, so the worst is 0.1 x peak
    bad[:, 1] += 2.0   # a constant offset of 2 on a species whose peak is ~100
    peak1 = np.max(np.abs(ref[:, 1]))
    assert ode.max_err_over_peak(bad, ref) == pytest.approx(max(0.10, 2.0 / peak1), rel=1e-12)


def test_max_error_over_peak_ignores_species_that_never_move_off_zero():
    ref = np.hstack([_decay(), np.zeros((101, 1))])
    assert ode.max_err_over_peak(ref, ref) == 0.0
    assert ode.max_err_over_peak(np.zeros((3, 2)), np.zeros((3, 2))) is None


def test_passing_verdict_still_reports_how_close_the_runs_are():
    near = _decay() * (1 + 1e-6)
    v = ode._verdict(near, _decay(), atol=1e-8)
    assert v["passed"] is True
    assert v["max_err_over_peak"] == pytest.approx(1e-6, rel=1e-6)


def test_reproducibility_passes_when_every_repetition_is_the_first_run():
    anchor = _decay()
    r = ode._reproducibility(anchor, [_decay(), _decay() * (1 + 1e-9)], ode.REPRO_TOL)
    assert r["passed"] is True
    assert r["n_reps"] == 2
    assert r["max_err_over_peak"] < ode.REPRO_TOL


def test_reproducibility_fails_the_repetition_that_solves_another_trajectory():
    # One repetition is off by 10% of a species' peak -- a reset that solved a
    # different problem (issue #8). It is the worst, and it trips the check.
    anchor = _decay()
    good = _decay()
    bad = _decay()
    bad[:, 0] *= 1.10
    r = ode._reproducibility(anchor, [good, bad], ode.REPRO_TOL)
    assert r["passed"] is False
    assert r["worst_rep"] == 1
    assert r["max_err_over_peak"] == pytest.approx(0.10, rel=1e-9)


def test_reproducibility_is_vacuously_true_with_nothing_to_compare():
    # A subprocess comparator with a single kept repetition has no second run to
    # disagree with; the check does not invent a failure.
    r = ode._reproducibility(_decay(), [], ode.REPRO_TOL)
    assert r["passed"] is True and r["n_reps"] == 0 and r["worst_rep"] is None


def test_reproducibility_forgives_a_species_that_never_moves_off_zero():
    anchor = np.hstack([_decay(), np.zeros((101, 1))])
    r = ode._reproducibility(anchor, [anchor.copy()], ode.REPRO_TOL)
    assert r["passed"] is True and r["per_rep"] == [0.0]


# --------------------------------------------------------------------------- #
# Per-engine isolation and wall budget (correctness job)
# --------------------------------------------------------------------------- #
needs_proc = pytest.mark.skipif(not Path("/proc/self/stat").exists(), reason="needs /proc")


def test_run_isolated_returns_the_childs_trajectory_and_config(tmp_path):
    def fn(stage):
        stage("solve")
        return _decay(), {"engine": "x", "cold_seconds": 0.1}

    out = ode.run_isolated(fn, 30, tmp_path / "x", poll=0.01)
    assert "error" not in out
    np.testing.assert_array_equal(out["trajectory"], _decay())
    assert out["config"] == {"engine": "x", "cold_seconds": 0.1}


def test_run_isolated_gives_the_child_its_budget_as_the_compile_wall(tmp_path,
                                                                     monkeypatch):
    # bngsim's codegen wall of its own stopped a build this budget allows (#278): the
    # child compiles under the budget it is being held to, and the caller's is untouched.
    monkeypatch.setenv("BNGSIM_CODEGEN_TIMEOUT", "600")

    def fn(stage):
        return _decay(), {"wall": os.environ.get("BNGSIM_CODEGEN_TIMEOUT")}

    out = ode.run_isolated(fn, 1200.0, tmp_path / "child", poll=0.01)
    assert out["config"]["wall"] == "1200.0"
    assert os.environ["BNGSIM_CODEGEN_TIMEOUT"] == "600"


def test_run_isolated_reports_the_childs_exception(tmp_path):
    def fn(stage):
        raise KeyError("['I'] not in index")

    out = ode.run_isolated(fn, 30, tmp_path / "x", poll=0.01)
    assert out["error"].startswith("KeyError") and "['I']" in out["error"]


def test_run_isolated_attributes_a_hard_crash(tmp_path):
    import os
    import signal

    def fn(stage):
        import faulthandler
        import resource
        faulthandler.disable()  # pytest's handler would dump a traceback first
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))  # and the kernel a core file
        os.kill(os.getpid(), signal.SIGSEGV)  # a segfault in a C++ engine

    out = ode.run_isolated(fn, 30, tmp_path / "x", poll=0.01)
    assert out["error"] == f"crashed: killed by signal {int(signal.SIGSEGV)}"


def test_run_isolated_reports_a_child_that_dies_writing_its_result(tmp_path):
    import os

    def fn(stage):
        stage("AMICI build")
        (tmp_path / "x" / "result.json").write_text('{"config":')
        os._exit(0)  # as an out-of-memory kill can: no wrapper, a truncated file

    out = ode.run_isolated(fn, 30, tmp_path / "x", poll=0.01)
    assert out["error"].startswith("crashed: unreadable result (JSONDecodeError")
    assert "stopped in: AMICI build" in out["error"]


@needs_proc
def test_run_isolated_times_out_naming_the_stage_and_kills_the_whole_tree(tmp_path):
    import os
    import subprocess
    import time

    pidfile = tmp_path / "grandchild.pid"

    def fn(stage):
        stage("SBML import + C++ compile")
        # A compiler the engine started, like AMICI's build.
        proc = subprocess.Popen(["sleep", "300"])
        pidfile.write_text(str(proc.pid))
        time.sleep(300)

    out = ode.run_isolated(fn, 1.0, tmp_path / "x", poll=0.05)
    assert out["error"].startswith("TIMEOUT")
    assert "1 s per-engine budget" in out["error"]
    assert "SBML import + C++ compile" in out["error"]
    assert out["seconds"] < 30
    grandchild = int(pidfile.read_text())
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        try:
            state = Path(f"/proc/{grandchild}/stat").read_text().rsplit(")", 1)[1].split()[0]
        except OSError:
            break  # gone
        if state == "Z":
            break  # killed, awaiting its reaper
        time.sleep(0.05)
    else:
        os.kill(grandchild, 9)
        pytest.fail("the engine's subprocess outlived the budget")


def _correctness_prep():
    proto = {"t_start": 0, "t_end": 10, "n_steps": 100, "rtol": 1e-8, "atol": 1e-6,
             "sparse": False}
    return {"net": Path("m.net"), "sbml": Path("m.xml"), "proto": proto, "info": {},
            "species_names": ["A()", "B()"], "name_to_id": {"A()": "idA", "B()": "idB"}}


def _slow_reference(seconds=300):
    base = _fake_reference()

    class SlowRef(base):
        def run(self):
            import time
            time.sleep(seconds)
            return _decay()

        warm = run

    return SlowRef


def test_a_disagreement_is_a_diff_even_when_another_reference_failed(monkeypatch, tmp_path):
    # Smith 2013: one reference disagrees, one agrees, one crashed. The outcome is
    # DIFF (so the timing job never times it), the crash is still recorded, and
    # every verdict says who agreed.
    class WrongRef(_fake_reference()):
        def run(self):
            return _decay(scale=1.2)

        warm = run

    monkeypatch.setattr(ode, "_prepare", lambda problem, ctx: _correctness_prep())
    monkeypatch.setattr(ode, "BngsimODE", _fake_bngsim())
    monkeypatch.setattr(ode, "REFERENCE_ENGINES", {
        "good": _fake_reference(), "wrong": WrongRef, "crash": _fake_reference(error="boom")})
    rec = ode.run_correctness(job=None, problem=None, ctx={
        "workdir": str(tmp_path), "subprocess_timeout": 60, "engine_budget_seconds": 30.0})
    assert rec["outcome"] == "DIFF"
    assert "boom" in rec["crash_error"]
    assert rec["verdicts"]["good"]["passed"] is True
    assert rec["verdicts"]["wrong"]["passed"] is False
    # Re-scored from what it stored, the same outcome.
    job = types.SimpleNamespace(definition={"protocol": _correctness_prep()["proto"]})
    record = {k: v for k, v in rec.items() if k != "_trajectories"}
    assert ode.rescore(job, record, rec["_trajectories"])["outcome"] == "DIFF"


def _scaled_reference(scale):
    class Ref(_fake_reference()):
        def run(self):
            return _decay(scale=scale)

        warm = run

    return Ref


def _run_with(monkeypatch, tmp_path, references):
    monkeypatch.setattr(ode, "_prepare", lambda problem, ctx: _correctness_prep())
    monkeypatch.setattr(ode, "BngsimODE", _fake_bngsim())
    monkeypatch.setattr(ode, "REFERENCE_ENGINES", references)
    return ode.run_correctness(job=None, problem=None, ctx={
        "workdir": str(tmp_path), "subprocess_timeout": 60, "engine_budget_seconds": 30.0})


def _rescored(rec):
    job = types.SimpleNamespace(definition={"protocol": _correctness_prep()["proto"]})
    record = {k: v for k, v in rec.items() if k != "_trajectories"}
    return ode.rescore(job, record, rec["_trajectories"])


def test_a_disagreement_two_other_references_refute_is_the_references_own(monkeypatch,
                                                                         tmp_path):
    # Smith 2013: AMICI is far off, libRoadRunner and run_network agree with BNGsim
    # and disagree with AMICI, and COPASI crashed. AMICI failed, as COPASI did.
    rec = _run_with(monkeypatch, tmp_path, {
        "rn": _fake_reference(), "rr": _fake_reference(), "am": _scaled_reference(1e3),
        "cp": _fake_reference(error="KeyError")})
    assert rec["outcome"] == "REFERENCE_FAILED"
    am = rec["verdicts"]["am"]
    assert am["passed"] is False and am["refuted_by"] == ["rn", "rr"]
    assert set(am["vs_refuters"]) == {"rn", "rr"}
    assert all(not x["passed"] for x in am["vs_refuters"].values())
    assert "refuted_by" not in rec["verdicts"]["rr"]
    # The raw verdict is kept; re-scored from what it stored, the same outcome.
    again = _rescored(rec)
    assert again["outcome"] == "REFERENCE_FAILED"
    assert again["verdicts"]["am"]["refuted_by"] == ["rn", "rr"]


def test_one_reference_beside_a_disagreement_does_not_refute_it(monkeypatch, tmp_path):
    rec = _run_with(monkeypatch, tmp_path, {
        "good": _fake_reference(), "wrong": _scaled_reference(1.2),
        "crash": _fake_reference(error="boom")})
    assert rec["outcome"] == "DIFF"
    assert "refuted_by" not in rec["verdicts"]["wrong"]


def test_a_disagreement_another_reference_shares_is_not_refuted(monkeypatch, tmp_path):
    # Two references agree with BNGsim, but two others agree with each other against
    # it: no reference is refuted, and BNGsim's disagreement stands.
    rec = _run_with(monkeypatch, tmp_path, {
        "a": _fake_reference(), "b": _fake_reference(),
        "c": _scaled_reference(1.2), "d": _scaled_reference(1.2)})
    assert rec["outcome"] == "DIFF"
    assert not any("refuted_by" in v for v in rec["verdicts"].values())


def test_two_set_ups_of_one_simulator_count_as_one(monkeypatch, tmp_path):
    # Catalyst.jl's two set-ups read a file with the same importer. Both wrong together,
    # they are still refuted by two others; both right, they are one refuter, not two.
    good, bad = _fake_reference(), _scaled_reference(1.2)
    rec = _run_with(monkeypatch, tmp_path, {"rn": good, "rr": good,
                                            "catalyst": bad, "catalyst_fbdf": bad})
    assert rec["outcome"] == "REFERENCE_FAILED"
    assert rec["verdicts"]["catalyst"]["refuted_by"] == ["rn", "rr"]
    rec = _run_with(monkeypatch, tmp_path, {"am": bad, "catalyst": good, "catalyst_fbdf": good})
    assert rec["outcome"] == "DIFF"
    assert "refuted_by" not in rec["verdicts"]["am"]


def test_a_verdict_scored_before_refutation_is_rescored_to_reference_failed(monkeypatch,
                                                                          tmp_path):
    # A record of verdict 2 had no refutation: the same trajectories, re-scored, are.
    rec = _run_with(monkeypatch, tmp_path, {
        "rn": _fake_reference(), "rr": _fake_reference(), "am": _scaled_reference(1e3)})
    old = {**rec, "outcome": "DIFF",
           "verdicts": {n: {k: x for k, x in v.items() if k not in ("refuted_by", "vs_refuters")}
                        for n, v in rec["verdicts"].items()}}
    assert _rescored(old)["outcome"] == "REFERENCE_FAILED"
    assert ode.VERDICT_VERSION == 5


def test_correctness_records_a_reference_timeout_and_scores_the_rest(monkeypatch, tmp_path):
    monkeypatch.setattr(ode, "_prepare", lambda problem, ctx: _correctness_prep())
    monkeypatch.setattr(ode, "BngsimODE", _fake_bngsim())
    monkeypatch.setattr(ode, "REFERENCE_ENGINES", {
        "good": _fake_reference(), "slow": _slow_reference()})
    rec = ode.run_correctness(job=None, problem=None, ctx={
        "workdir": str(tmp_path), "subprocess_timeout": 60, "engine_budget_seconds": 1.0})
    # A reference out of time is a reference failure, never a BNGsim one ...
    assert rec["outcome"] == "REFERENCE_FAILED"
    assert rec["slow_error"].startswith("TIMEOUT") and "first solve" in rec["slow_error"]
    # ... and costs nothing else: BNGsim is still scored against the survivor.
    assert rec["verdicts"]["good"]["passed"] is True
    assert "slow" not in rec["verdicts"]
    assert rec["measurements"]["engine_budget_seconds"] == 1.0
    assert "cold_seconds" in rec["measurements"]["references"]["good"]


def test_correctness_bngsim_out_of_time_is_a_timeout(monkeypatch, tmp_path):
    fake = _fake_bngsim()

    class SlowBngsim(fake):
        def run(self):
            import time
            time.sleep(300)

    monkeypatch.setattr(ode, "_prepare", lambda problem, ctx: _correctness_prep())
    monkeypatch.setattr(ode, "BngsimODE", SlowBngsim)
    monkeypatch.setattr(ode, "REFERENCE_ENGINES", {"good": _fake_reference()})
    rec = ode.run_correctness(job=None, problem=None, ctx={
        "workdir": str(tmp_path), "subprocess_timeout": 60, "engine_budget_seconds": 1.0})
    assert rec["outcome"] == "TIMEOUT"
    assert rec["bngsim_error"].startswith("TIMEOUT")


def test_timing_does_not_retry_a_reference_that_timed_out_in_correctness(monkeypatch, tmp_path):
    import json

    from bench.results import result_path

    corr_id = "ode/m/bngsim-vs-good-slow/auto/correctness"
    path = result_path(tmp_path, corr_id)
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"outcome": "REFERENCE_FAILED",
                                "slow_error": "TIMEOUT: no result within the 3600 s budget"}))
    monkeypatch.setattr(ode, "_prepare", lambda problem, ctx: _correctness_prep())
    monkeypatch.setattr(ode, "BngsimODE", _fake_bngsim())
    monkeypatch.setattr(ode, "REFERENCE_ENGINES", {
        "good": _fake_reference(), "slow": _slow_reference()})
    job = _timing_job()
    job.requires = corr_id
    rec = ode.run_timing(job=job, problem=None, ctx={
        "workdir": str(tmp_path), "subprocess_timeout": 60, "results_dir": str(tmp_path),
        "engine_budget_seconds": 60})
    assert set(rec["measurements"]["times"]) == {"bngsim", "good"}
    assert rec["slow_error"].startswith("TIMEOUT in the correctness job")
    assert rec["outcome"] == "PASS"


def test_timing_does_not_build_a_reference_that_failed_in_correctness(monkeypatch, tmp_path):
    # Koo 2013's Antimony: the correctness job recorded COPASI's off-grid output, and
    # building COPASI again in the timing process segfaulted it on a Gold 6152 node.
    # A reference that gave no accepted answer is recorded, not built, and the rest timed.
    import json

    from bench.results import result_path

    corr_id = "ode/m/bngsim-vs-good-bad/auto/correctness"
    path = result_path(tmp_path, corr_id)
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"outcome": "REFERENCE_FAILED",
                                "bad_error": "RuntimeError: output is not at the protocol's times"}))
    built = []

    class Bad(_segfaulting_reference()):
        def __init__(self, *args):
            built.append(1)

    monkeypatch.setattr(ode, "_prepare", lambda problem, ctx: _correctness_prep())
    monkeypatch.setattr(ode, "BngsimODE", _fake_bngsim())
    monkeypatch.setattr(ode, "REFERENCE_ENGINES", {"good": _fake_reference(), "bad": Bad})
    job = _timing_job()
    job.requires = corr_id
    rec = ode.run_timing(job=job, problem=None, ctx={
        "workdir": str(tmp_path), "subprocess_timeout": 60, "results_dir": str(tmp_path),
        "engine_budget_seconds": 60})
    assert set(rec["measurements"]["times"]) == {"bngsim", "good"}
    assert rec["bad_error"].startswith("failed in the correctness job, so not timed")
    assert "not at the protocol's times" in rec["bad_error"]
    assert not built
    assert rec["outcome"] == "PASS"


def test_engine_budget_is_capped_and_the_job_timeout_leaves_room_for_every_engine():
    huge = types.SimpleNamespace(size={"reactions": 27457})
    small = types.SimpleNamespace(size={"reactions": 50})
    assert ode.engine_budget_seconds(huge) == ode.ENGINE_BUDGET_CAP_SECONDS
    assert ode.engine_budget_seconds(small) == ode.MIN_TIMEOUT_SECONDS
