"""The settings sweeps (bench.capabilities.bngsim_settings): BNGsim against itself, one
setting changed at a time, every alternative judged against the default's answer and
timed against its time."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from bench import sweeps
from bench.capabilities import bngsim_settings as bs


def _corpus(tmp_path: Path, name: str, models: list[dict]) -> Path:
    root = tmp_path / "sweeps"
    (root / "corpora").mkdir(parents=True, exist_ok=True)
    (root / "corpora" / f"{name}.json").write_text(json.dumps(
        {"corpus": name, "schema": 1, "models": models, "excluded": []}), encoding="utf-8")
    return root


def _entry(i: int) -> dict:
    return {"id": f"biomd{i:010d}", "model": f"BIOMD{i:010d}",
            "source": {"repo": "sys-bio/temp-biomodels", "commit": "a" * 40,
                       "path": f"final/BIOMD{i:010d}/m.xml", "sha256": f"{i:064x}",
                       "format": "sbml"},
            "class": "peer_reviewed", "protocol": {"t_start": 0.0, "t_end": 10.0, "n_steps": 10},
            "size": {"species": 3, "reactions": 4}}


def test_each_ode_setting_changes_one_thing_against_the_default(monkeypatch):
    monkeypatch.setattr(bs, "klu_ordering_option", lambda: None)
    monkeypatch.setattr(bs, "_features", lambda: {"mir": True, "klu": True})
    vs = bs.variants("ode")
    assert list(vs)[0] == bs.DEFAULT and vs[bs.DEFAULT]["setting"] is None
    assert bs.settings_of("ode") == {
        "backend": ["exprtk", "cc", "mir"],
        "linear_solver": ["dense", "lapack_dense", "klu"],
        "jacobian": ["fd"], "klu_ordering": ["klu_amd", "klu_colamd"]}
    assert vs["mir"]["env"] == {"BNGSIM_CODEGEN_JIT": "mir"}
    assert vs["fd"]["sim"] == {"jacobian": "fd"}
    assert vs["lapack_dense"]["sim"] == {"force_dense_linear_solver": True}
    assert vs["lapack_dense"]["env"] == {"BNGSIM_LAPACK_DENSE": "1"}
    assert "no lapack_dense" in vs["lapack_dense"]["unavailable"]
    # No ordering option in the build: the variants are named, and unavailable.
    assert "2176" in vs["klu_amd"]["unavailable"]
    monkeypatch.setattr(bs, "klu_ordering_option", lambda: "klu_ordering")
    vs = bs.variants("ode")
    assert vs["klu_colamd"]["sim"] == {"force_sparse_linear_solver": True,
                                       "klu_ordering": "colamd"}
    assert bs.settings_of("sens") == {"sensitivity_corrector": ["simultaneous"]}


def test_a_build_without_mir_marks_that_variant_unavailable(monkeypatch):
    monkeypatch.setattr(bs, "klu_ordering_option", lambda: None)
    monkeypatch.setattr(bs, "_features", lambda: {"mir": False, "klu": True})
    assert "no mir" in bs.variants("ode")["mir"]["unavailable"]


def test_the_builds_own_features_decide_what_is_unavailable(monkeypatch):
    # bngsim_identity carries no features; bngsim_build_features does. A build without
    # MIR or KLU lists those alternatives as unavailable instead of running them.
    from bench import env

    monkeypatch.setattr(bs, "klu_ordering_option", lambda: "klu_ordering")
    monkeypatch.setattr(env, "bngsim_identity",
                        lambda: {"version": "0.19.0", "build_commit": "a8bc81b4e217"})
    monkeypatch.setattr(env, "bngsim_build_features", lambda: {
        "features": {"codegen": True, "mir": False, "klu": False, "lapack_dense": False}})
    vs = bs.variants("ode")
    assert "no mir" in vs["mir"]["unavailable"]
    assert all("no klu" in vs[n]["unavailable"] for n in ("klu", "klu_amd", "klu_colamd"))
    assert "no lapack_dense" in vs["lapack_dense"]["unavailable"]
    assert not any("unavailable" in vs[n] for n in ("default", "exprtk", "cc", "dense", "fd"))
    # A build with all three runs them all; one whose features cannot be read tries them.
    monkeypatch.setattr(env, "bngsim_build_features",
                        lambda: {"features": {"mir": True, "klu": True,
                                              "lapack_dense": True}})
    assert not any("unavailable" in v for v in bs.variants("ode").values())
    monkeypatch.setattr(env, "bngsim_build_features", lambda: {"features_error": "x"})
    assert not any("unavailable" in v for v in bs.variants("ode").values())


def test_settings_jobs_time_wherever_the_default_ran(tmp_path, monkeypatch):
    monkeypatch.setattr(bs, "klu_ordering_option", lambda: None)
    root = _corpus(tmp_path, "biomodels", [_entry(1)])
    for name in ("settings-ode-sbml", "settings-sens-sbml"):
        _, (c, t) = sweeps.jobs(sweeps.SWEEPS[name], root)
        assert c.id == f"{name}/biomd0000000001/bngsim-settings/auto/correctness"
        assert t.requires == c.id and t.requires_outcomes == bs.TIMED_AFTER
        assert bs.DEFAULT in c.definition["variants"]
        assert c.definition["protocol"]["rtol"] == sweeps.ODE_TOLERANCES["rtol"]
    assert sweeps.SWEEPS["settings-sens-net"].solve == "sens"
    assert set(sweeps.SETTINGS) == {"settings-ode-sbml", "settings-ode-net",
                                    "settings-sens-sbml", "settings-sens-net"}
    assert "settings-ode-sbml" not in sweeps.PAIRWISE


def test_simulator_options_and_environment_are_scoped(monkeypatch):
    import types

    seen = []
    fake = types.SimpleNamespace(Simulator=lambda model, *a, **kw: seen.append(kw) or kw)
    monkeypatch.setitem(__import__("sys").modules, "bngsim", fake)
    with bs.simulator_options(jacobian="fd"), bs.environment({"BENCH_TEST_X": "1"}):
        fake.Simulator("m", method="ode")
        import os

        assert os.environ["BENCH_TEST_X"] == "1"
    fake.Simulator("m", method="ode")
    assert seen == [{"method": "ode", "jacobian": "fd"}, {"method": "ode"}]
    import os

    assert "BENCH_TEST_X" not in os.environ


def test_a_variants_environment_stays_on_for_its_warm_runs(monkeypatch):
    """A warm run is the same variant as the first: its environment is not only
    the build's (BNGSIM_LAPACK_DENSE is read again by the solver on re-entry)."""
    import os

    seen = []

    class Engine:
        def run(self):
            seen.append(os.environ.get("BENCH_TEST_VARIANT_ENV"))
            return "ran"

        def warm(self):
            seen.append(os.environ.get("BENCH_TEST_VARIANT_ENV"))
            return "warm"

    monkeypatch.delenv("BENCH_TEST_VARIANT_ENV", raising=False)
    v = object.__new__(bs.Variant)
    v.kind, v.spec, v.engine = "ode", {"env": {"BENCH_TEST_VARIANT_ENV": "1"}}, Engine()
    assert v.warm() == "warm"
    assert v.run() == "ran"
    assert v.first() == "ran"
    assert seen == ["1", "1", "1"]
    assert "BENCH_TEST_VARIANT_ENV" not in os.environ


def test_correctness_names_an_alternative_that_changes_the_answer(monkeypatch, tmp_path):
    from types import SimpleNamespace

    t = np.linspace(0.0, 10.0, 11)
    good = np.stack([np.exp(-t), 1 - np.exp(-t)], axis=1)
    prep = {"format": "sbml", "species_ids": ["A", "B"], "info": {},
            "proto": {"t_start": 0.0, "output_start": 0.0, "t_end": 10.0, "n_steps": 10,
                      "rtol": 1e-9, "atol": 1e-12}}
    monkeypatch.setattr(bs, "prepare", lambda kind, problem, ctx: prep)
    answers = {"default": good, "exprtk": good, "fd": good * 1.2, "dense": None}

    def run_isolated(fn, budget, workdir):
        name = workdir.name
        if answers.get(name) is None:
            return {"error": "TIMEOUT: build", "seconds": 1.0}
        cfg = {"codegen_backend": "exprtk", "linear_solver": "dense", "jacobian": "analytical"}
        return {"trajectory": answers[name], "config": cfg, "seconds": 0.1}
    monkeypatch.setattr(bs, "run_isolated", run_isolated)
    job = SimpleNamespace(definition={"variants": {
        "default": {"setting": None}, "exprtk": {"setting": "backend"},
        "fd": {"setting": "jacobian"}, "dense": {"setting": "linear_solver"},
        "klu_amd": {"setting": "klu_ordering", "unavailable": "no option"}}})
    rec = bs.run_correctness(job, None, {"workdir": tmp_path},
                             SimpleNamespace(pair="ode"))
    assert rec["outcome"] == "DIFF" and rec["disagree"] == ["fd"] and rec["failed"] == ["dense"]
    v = rec["variants"]
    assert v["exprtk"]["status"] == "ok" and v["exprtk"]["same_as_default"] is True
    assert v["fd"]["status"] == "disagrees" and v["klu_amd"]["status"] == "unavailable"
    # The default failing is BNGsim's failure, whatever the alternatives did.
    answers["default"] = None
    rec = bs.run_correctness(job, None, {"workdir": tmp_path}, SimpleNamespace(pair="ode"))
    assert rec["outcome"] == "TIMEOUT"


def test_nothing_to_compare_is_not_applicable_not_a_bad_test(monkeypatch, tmp_path):
    # The settings under test are sensitivity settings and this model has no parameter
    # to differentiate: the AMICI sens sweeps fall back to comparing trajectories
    # against AMICI, two settings of BNGsim have nothing to fall back to. That is "no
    # comparison exists", not "the model could not be prepared" (#267).
    from types import SimpleNamespace

    from bench.capabilities import pair_sens

    job = SimpleNamespace(definition={"variants": {"default": {"setting": None}}})

    def raises(exc):
        def prepare(kind, problem, ctx):
            raise exc
        monkeypatch.setattr(bs, "prepare", prepare)

    raises(pair_sens.NoParameters("no rate parameter to differentiate (left out: {})"))
    rec = bs.run_correctness(job, None, {"workdir": tmp_path}, SimpleNamespace(pair="sens"))
    assert rec["outcome"] == "NOT_APPLICABLE" and "differentiate" in rec["error"]

    # The harness's own hold-back on a shifted clock, likewise ours and not the model's.
    raises(ValueError(pair_sens.HARNESS_T0.format(what="the model reads the clock")))
    rec = bs.run_correctness(job, None, {"workdir": tmp_path}, SimpleNamespace(pair="sens"))
    assert rec["outcome"] == "NOT_APPLICABLE"

    # A model that genuinely could not be prepared is still BAD_TEST.
    raises(RuntimeError("BNG2.pl network generation failed"))
    rec = bs.run_correctness(job, None, {"workdir": tmp_path}, SimpleNamespace(pair="sens"))
    assert rec["outcome"] == "BAD_TEST"


def test_a_build_wall_inside_bngsim_is_a_timeout_for_the_settings_sweeps(monkeypatch,
                                                                         tmp_path):
    # The default's codegen hitting bngsim's own compile wall is a budget running out,
    # which the sweeps publish as "BNGsim too slow", not as "BNGsim error" (#267).
    from types import SimpleNamespace

    monkeypatch.setattr(bs, "prepare", lambda kind, problem, ctx: {
        "format": "sbml", "species_ids": ["A"], "info": {},
        "proto": {"t_start": 0.0, "output_start": 0.0, "t_end": 10.0, "n_steps": 10,
                  "rtol": 1e-9, "atol": 1e-12}})
    monkeypatch.setattr(bs, "run_isolated", lambda fn, budget, w: {
        "error": "CodegenBuildError: Failed to build the compiled right-hand side "
                 "forward sensitivity requires (CodegenBuildError: Codegen compilation "
                 "timed out after 600 s (81.8 MB C source at -O0).)",
        "seconds": 600.0})
    job = SimpleNamespace(definition={"variants": {"default": {"setting": None}}})
    rec = bs.run_correctness(job, None, {"workdir": tmp_path}, SimpleNamespace(pair="sens"))
    assert rec["outcome"] == "TIMEOUT"


def test_a_setting_summary_counts_where_the_default_is_right():
    from bench import settings_report as sr

    rows = [
        {"model": "a", "counted": True, "default_solve_s": 1.0, "ratio_cc": 0.5,
         "cc_status": "ok", "ratio_mir": 0.95, "mir_status": "ok"},
        {"model": "b", "counted": True, "default_solve_s": 1.0, "ratio_cc": 0.95,
         "cc_status": "ok", "ratio_mir": None, "mir_status": "disagrees"},
        {"model": "c", "counted": False, "default_solve_s": None},
    ]
    table = sr.setting_rows(rows, "default", ["cc", "mir"])
    assert [t["model"] for t in table] == ["a", "b"]
    assert table[0]["fastest"] == "cc" and not table[0]["default_within_10pct"]
    assert table[1]["fastest"] == "cc" and table[1]["default_within_10pct"]
    lines = "\n".join(sr.render_setting("backend", "default", ["cc", "mir"], table, rows))
    assert "BNGsim's default against cc, mir: timed on 2 models" in lines
    assert "fastest or within 10% of it on 1 (50%)" in lines
    assert "changed the answer on 1" in lines
    assert "| a |" in lines and "| b |" not in lines


def test_an_alternative_that_ran_as_the_default_neither_counts_nor_wins():
    # exprtk ran the default's own configuration on a and b (the default interprets
    # there), and differs only on c: its mean is c's ratio alone, and on a it does not
    # beat the default with a ratio of the default to itself.
    from bench import settings_report as sr

    def r(model, exprtk, same, cc, cc_same=False):
        return {"model": model, "counted": True, "default_solve_s": 1.0,
                "ratio_exprtk": exprtk, "exprtk_status": "ok", "exprtk_same_as_default": same,
                "ratio_cc": cc, "cc_status": "ok", "cc_same_as_default": cc_same}

    rows = [r("a", 0.97, True, 1.2), r("b", 1.03, True, 0.6), r("c", 0.8, False, 1.0, True)]
    table = sr.setting_rows(rows, "default", ["exprtk", "cc"])
    assert [t["fastest"] for t in table] == ["default", "cc", "exprtk"]
    assert [t["default_within_10pct"] for t in table] == [True, False, False]
    lines = sr.render_setting("backend", "default", ["exprtk", "cc"], table, rows)
    text = "\n".join(lines)
    assert "it is the fastest on 1 and" in text
    exprtk = next(ln for ln in lines if ln.startswith("- `exprtk`"))
    assert exprtk == ("- `exprtk`: timed on 1 where it is not the default's configuration; "
                      "time over the default's 0.8, on 1 model; ran as the default on 2 "
                      "(left out).")
    cc = next(ln for ln in lines if ln.startswith("- `cc`"))
    assert "timed on 2 where it is not" in cc and "geometric mean 0.849" in cc
    # The table of models where the default is not within 10% names the real winners.
    assert "| b |  | cc | 0.6 |" in text and "| c |  | exprtk | 0.8 |" in text


def test_a_model_no_alternative_was_timed_against_is_no_win_for_the_default():
    # fd ran as the default on b (the default fell back to finite differences there)
    # and disagreed on c: neither is a comparison, so neither counts for the default.
    # An untimed model where fd ran as the default is not among those left out.
    from bench import settings_report as sr

    rows = [{"model": "a", "counted": True, "default_solve_s": 1.0, "ratio_fd": 1.5,
             "fd_status": "ok", "fd_same_as_default": False},
            {"model": "b", "counted": True, "default_solve_s": 1.0, "ratio_fd": 1.01,
             "fd_status": "ok", "fd_same_as_default": True},
            {"model": "c", "counted": True, "default_solve_s": 1.0, "ratio_fd": None,
             "fd_status": "disagrees"},
            {"model": "d", "counted": False, "default_solve_s": None, "fd_status": "ok",
             "fd_same_as_default": True}]
    table = sr.setting_rows(rows, "default", ["fd"])
    assert [t["contested"] for t in table] == [True, False, False]
    text = "\n".join(sr.render_setting("jacobian", "default", ["fd"], table, rows))
    assert ("BNGsim's default against fd: timed on 1 model; it is the fastest on 1 and the "
            "fastest or within 10% of it on 1 (100%). On 2 more timed models no alternative "
            "was timed in a configuration of its own; they are left out.") in text
    assert ("- `fd`: timed on 1 where it is not the default's configuration; time over the "
            "default's 1.5, on 1 model; ran as the default on 1 (left out); **changed the "
            "answer on 1**.") in text


def test_a_klu_ordering_variant_is_not_the_default_where_the_default_uses_klu(monkeypatch):
    # bngsim's config does not report the KLU ordering; the harness records the one a
    # variant ran, so klu_amd on a model the default solves with KLU (COLAMD) is a
    # configuration of its own, and klu_colamd there is the default's.
    import sys
    import types

    def Simulator(model, *, method="ode", klu_ordering="colamd"):  # noqa: N802
        pass

    monkeypatch.setitem(sys.modules, "bngsim", types.SimpleNamespace(Simulator=Simulator))
    monkeypatch.setattr(bs, "klu_ordering_option", lambda: "klu_ordering")
    monkeypatch.setattr(bs, "_features", lambda: {"mir": True, "klu": True})
    vs = bs.variants("ode")
    klu = {"codegen_backend": "cc", "linear_solver": "KLU", "jacobian": "analytical"}
    ran = {n: bs.klu_ordering_ran(vs[n], klu) for n in ("default", "klu", "klu_amd",
                                                          "klu_colamd")}
    assert ran == {"default": "colamd", "klu": "colamd", "klu_amd": "amd",
                   "klu_colamd": "colamd"}
    base = bs.effect({**klu, "klu_ordering": ran["default"]})
    assert bs.effect({**klu, "klu_ordering": ran["klu_amd"]}) != base
    assert bs.effect({**klu, "klu_ordering": ran["klu_colamd"]}) == base
    # The cold build records it in the variant's config.
    class Variant:
        def __init__(self, kind, name, spec, prep):
            pass

        def first(self):
            return None

        def output(self, raw):
            return np.zeros(1)

        def config(self, raw):
            return dict(klu)

    monkeypatch.setattr(bs, "Variant", Variant)
    _, cfg = bs._cold("ode", "klu_amd", vs["klu_amd"], {})(lambda msg: None)
    assert cfg["klu_ordering"] == "amd"
    # Not on KLU, or a build without the keyword: nothing recorded, configs as before.
    assert bs.klu_ordering_ran(vs["dense"], {**klu, "linear_solver": "dense"}) is None
    monkeypatch.setattr(bs, "klu_ordering_option", lambda: None)
    assert bs.klu_ordering_ran(vs["klu"], klu) is None


def test_the_network_free_method_setting_reads_rm_nfsims_rows():
    from bench import settings_report as sr

    rows = [{"model": "m", "counted": True, "nf_reject_solve_s": 0.2, "nf_exact_solve_s": 0.1},
            {"model": "n", "counted": True, "nf_reject_solve_s": 0.2, "nf_exact_solve_s": 0.3},
            {"model": "o", "counted": False, "nf_reject_solve_s": None}]
    table = sr.nf_method_rows(rows)
    assert [t["nf_exact_ratio"] for t in table] == [pytest.approx(0.5), pytest.approx(1.5)]
    assert [t["default_within_10pct"] for t in table] == [False, True]


def test_a_setting_the_build_cannot_run_says_so_and_counts_nothing():
    from bench import settings_report as sr

    rows = [{"model": "a", "counted": True, "default_solve_s": 1.0, "klu_amd_status":
             "unavailable", "klu_colamd_status": "unavailable"}]
    table = sr.setting_rows(rows, "default", ["klu_amd", "klu_colamd"])
    lines = "\n".join(sr.render_setting("klu_ordering", "default", ["klu_amd", "klu_colamd"],
                                        table, rows))
    assert "not available in this bngsim build, so no comparison" in lines
    assert "fastest" not in lines
# --------------------------------------------------------------------------- #
# Structure
# --------------------------------------------------------------------------- #
def test_stiffness_indicator_leaves_out_the_conservation_laws_zero_modes():
    from bench.capabilities import structure

    J = np.diag([-1000.0, -1.0, 0.0])  # one fast mode, one slow, one conserved
    st = structure.stiffness(J, span=10.0)
    assert st["stiffness_span"] == pytest.approx(1e4)
    assert st["stiffness_ratio"] == pytest.approx(1000.0)
    assert structure.stiffness(np.zeros((2, 2)), 1.0)["stiffness_span"] in (0.0, None)


def test_every_corpus_has_a_structure_job_and_rows_read_it(tmp_path):
    from bench import sweep_report
    from bench.results import freshness_key, key_parts, result_path

    root = _corpus(tmp_path, "biomodels", [_entry(1)])
    sw = sweeps.SWEEPS["structure-biomodels"]
    _, js = sweeps.jobs(sw, root)
    assert [j.id for j in js] == [sweeps.structure_job_id("biomodels", "biomd0000000001")]
    assert all(j.kind == "correctness" for j in js)
    fps = {"correctness": {"x": 1}, "timing": {"x": 1}}
    path = result_path(tmp_path / "r", js[0])
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"outcome": "PASS", "key": freshness_key(js[0], fps["correctness"]),
                                "measurements": {"structure": {
                                    "jacobian_nnz": 7, "jacobian_density": 0.2,
                                    "conservation_laws": 1, "stiffness_span": 3e4}}}),
                    encoding="utf-8")
    probs, _ = sweeps.jobs(sweeps.SWEEPS["rr-sbml"], root)
    cells = sweep_report.structure_cells(sweeps.SWEEPS["rr-sbml"], probs[0], tmp_path / "r",
                                         fps["correctness"])
    assert cells["structure_jacobian_nnz"] == 7 and cells["structure_conservation_laws"] == 1
    assert cells["structure_outcome"] == "PASS"
    assert "structure_stiffness_span" in sweep_report.columns(sweeps.SWEEPS["amici-sens-sbml"])
    assert "structure_reaction_rules" in sweep_report.columns(sweeps.SWEEPS["rm-nfsim"])


def _structure_record(tmp_path, job, key, *, outcome="PASS", build="b1", nnz=7):
    from bench.results import result_path

    path = result_path(tmp_path / "r", job)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({
        "outcome": outcome, "key": key,
        "environment": {"bngsim": {"version": "0.19.0", "build_commit": build}},
        "measurements": {"structure": {"jacobian_nnz": nnz, "conservation_laws": 1}}}),
        encoding="utf-8")


def test_a_rows_structure_comes_only_from_a_current_structure_record(tmp_path):
    """A structure record of another model file or another BNGsim build is not this
    model's structure: its fields stay empty, and the row says why."""
    from bench import sweep_report
    from bench.results import freshness_key

    fp = {"x": 1}
    root = _corpus(tmp_path, "biomodels", [_entry(1)])
    (sjob,) = sweeps.jobs(sweeps.SWEEPS["structure-biomodels"], root)[1]
    sw = sweeps.SWEEPS["rr-sbml"]
    probs, _ = sweeps.jobs(sw, root)

    def cells():
        return sweep_report.structure_cells(sw, probs[0], tmp_path / "r", fp)

    assert cells()["structure_outcome"] == "missing"
    assert cells()["structure_jacobian_nnz"] is None
    # Measured by another build (another fingerprint), or for another file of the
    # model (the corpus re-pinned: another sha256 in the job's definition).
    _structure_record(tmp_path, sjob, freshness_key(sjob, {"x": 2}), nnz=999)
    assert cells()["structure_outcome"] == "not current"
    assert cells()["structure_jacobian_nnz"] is None
    entry = _entry(1)
    entry["source"]["sha256"] = "f" * 64
    old_root = _corpus(tmp_path / "old", "biomodels", [entry])
    (old_job,) = sweeps.jobs(sweeps.SWEEPS["structure-biomodels"], old_root)[1]
    assert old_job.id == sjob.id
    _structure_record(tmp_path, old_job, freshness_key(old_job, fp), nnz=999)
    assert cells()["structure_outcome"] == "not current"
    assert cells()["structure_jacobian_nnz"] is None
    # The current record: its fields, and its outcome where it did not pass.
    _structure_record(tmp_path, sjob, freshness_key(sjob, fp), nnz=7)
    assert cells()["structure_outcome"] == "PASS" and cells()["structure_jacobian_nnz"] == 7
    _structure_record(tmp_path, sjob, freshness_key(sjob, fp), outcome="BAD_TEST")
    assert cells()["structure_outcome"] == "BAD_TEST"
    assert cells()["structure_jacobian_nnz"] is None
    assert "structure_outcome" in sweep_report.columns(sw)


def test_a_section_refuses_structure_records_of_another_build(tmp_path):
    """The structure a published section shows is part of it: one build, as its own
    records are."""
    import argparse

    from bench import sweep_cli, sweep_report
    from bench.results import freshness_key, result_path

    fp = {"x": 1}
    fps = {"correctness": fp, "timing": fp}
    root = _corpus(tmp_path, "biomodels", [_entry(1)])
    (sjob,) = sweeps.jobs(sweeps.SWEEPS["structure-biomodels"], root)[1]
    _, js = sweeps.jobs(sweeps.SWEEPS["rr-sbml"], root)
    c = next(j for j in js if j.kind == "correctness")
    path = result_path(tmp_path / "r", c)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"outcome": "DIFF", "key": freshness_key(c, fp),
                                "environment": {"bngsim": {"version": "0.19.0",
                                                           "build_commit": "b1"}}}),
                    encoding="utf-8")
    args = argparse.Namespace(names=["rr-sbml"], root=root, results=tmp_path / "r",
                              sample=None, match=[], jobs_from=None, out=tmp_path / "pub")
    _structure_record(tmp_path, sjob, freshness_key(sjob, fp), build="b2")
    with pytest.raises(sweep_report.PublishError, match="from 2 builds"):
        sweep_report.publish("rr-sbml", sweep_cli.load, args, fps)
    _structure_record(tmp_path, sjob, freshness_key(sjob, fp), build="b1")
    out = sweep_report.publish("rr-sbml", sweep_cli.load, args, fps)
    prov = json.loads((out / "provenance.json").read_text())
    assert prov["bngsim"]["build_commit"] == "b1" and prov["structure_not_shown"] == 0
    assert "Structure not shown" not in (out / "summary.md").read_text()
    # A structure record that is not current: the section says how many rows lack it.
    _structure_record(tmp_path, sjob, freshness_key(sjob, {"x": 2}), build="b1")
    out = sweep_report.publish("rr-sbml", sweep_cli.load, args, fps)
    assert json.loads((out / "provenance.json").read_text())["structure_not_shown"] == 1
    assert "Structure not shown on 1 of 1 rows" in (out / "summary.md").read_text()


def test_a_structure_sweep_shows_the_models_reaction_count_beside_bngsims(tmp_path):
    """BNGsim counts a reversible SBML reaction twice; the structure rows show that
    count as bngsim_reactions, beside the model's own, which every other row shows."""
    import argparse

    from bench import sweep_cli, sweep_report
    from bench.results import fingerprints_now, freshness_key, result_path

    root = _corpus(tmp_path, "biomodels", [_entry(1)])
    (sjob,) = sweeps.jobs(sweeps.SWEEPS["structure-biomodels"], root)[1]
    fp = fingerprints_now()["correctness"]
    path = result_path(tmp_path / "r", sjob)
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"outcome": "PASS", "key": freshness_key(sjob, fp),
                                "measurements": {"structure": {"species": 5, "reactions": 7}}}),
                    encoding="utf-8")
    args = argparse.Namespace(names=["structure-biomodels"], root=root, results=tmp_path / "r",
                              sample=None, match=[], jobs_from=None)
    (r,) = sweep_report.structure_rows("structure-biomodels", sweep_cli.load, args)
    assert (r["reactions"], r["bngsim_reactions"]) == (4, 7)
    # Species likewise (BNGsim counts a rule-set parameter as one).
    assert (r["species"], r["bngsim_species"]) == (3, 5)
    sw = sweeps.SWEEPS["structure-biomodels"]
    assert {"bngsim_species", "bngsim_reactions"} <= set(sweep_report.structure_columns(sw))
    summary = sweep_report.render_structure(sw, [r])
    assert any(ln.startswith("- bngsim_reactions: median 7") for ln in summary)
    assert any(ln.startswith("- bngsim_species: median 5") for ln in summary)


def test_a_rows_counts_fall_back_to_the_corpus_where_its_record_has_none(tmp_path):
    # pair_sens records the network's species but not its reactions: the row keeps the
    # corpus's count instead of leaving it blank.
    from bench import sweep_report
    from bench.results import freshness_key, result_path

    fp = {"x": 1}
    root = _corpus(tmp_path, "biomodels", [_entry(1)])
    sw = sweeps.SWEEPS["amici-sens-sbml"]
    probs, js = sweeps.jobs(sw, root)
    c, t = (next(j for j in js if j.kind == k) for k in ("correctness", "timing"))
    path = result_path(tmp_path / "r", c)
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"outcome": "PASS", "key": freshness_key(c, fp),
                                "measurements": {"network": {"species": 12, "events": 1}}}),
                    encoding="utf-8")
    r = sweep_report.row(sw, c, t, tmp_path / "r", {"correctness": fp, "timing": fp},
                         {c.id: c, t.id: t}, probs[0])
    assert (r["species"], r["reactions"]) == (12, 4)


def test_a_settings_row_shows_a_current_structure_record(tmp_path):
    import argparse

    from bench import settings_report, sweep_cli
    from bench.results import freshness_key

    fp = {"x": 1}
    root = _corpus(tmp_path, "biomodels", [_entry(1)])
    (sjob,) = sweeps.jobs(sweeps.SWEEPS["structure-biomodels"], root)[1]
    _structure_record(tmp_path, sjob, freshness_key(sjob, fp), nnz=7)
    args = argparse.Namespace(names=["settings-ode-sbml"], root=root, results=tmp_path / "r",
                              sample=None, match=[], jobs_from=None)
    (r,), _, _ = settings_report.rows_for("settings-ode-sbml", sweep_cli.load, args,
                                          {"correctness": fp, "timing": fp})
    assert r["structure_outcome"] == "PASS" and r["structure_jacobian_nnz"] == 7
    assert (r["species"], r["reactions"]) == (3, 4)  # no record: the corpus's counts
    assert "structure_outcome" in settings_report.columns(sweeps.SWEEPS["settings-ode-sbml"])


def test_a_structure_sweep_publishes_its_section(tmp_path):
    """A structure sweep's rows have no timing: its section says none is timed."""
    import argparse

    from bench import sweep_cli, sweep_report
    from bench.results import fingerprints_now, freshness_key, result_path

    root = _corpus(tmp_path, "biomodels", [_entry(1), _entry(2)])
    _, js = sweeps.jobs(sweeps.SWEEPS["structure-biomodels"], root)
    fp = fingerprints_now()["correctness"]
    for j in js:
        path = result_path(tmp_path / "r", j)
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps({"outcome": "PASS", "key": freshness_key(j, fp),
                                    "measurements": {"structure": {"jacobian_nnz": 7}}}),
                        encoding="utf-8")
    args = argparse.Namespace(names=["structure-biomodels"], root=root, results=tmp_path / "r",
                              sample=None, match=[], jobs_from=None, out=tmp_path / "pub")
    out = sweep_report.publish("structure-biomodels", sweep_cli.load, args, {"correctness": fp})
    prov = json.loads((out / "provenance.json").read_text(encoding="utf-8"))
    assert prov["rows"] == 2 and prov["timed"] == 0 and not prov["partial"]
    assert (out / "rows.csv").read_text(encoding="utf-8").count("\n") == 3


def test_a_network_free_models_structure_counts_its_xml(tmp_path):
    from bench.capabilities import structure

    xml = tmp_path / "m.xml"
    xml.write_text("""<?xml version="1.0"?>
<sbml xmlns="http://www.sbml.org/sbml/level2/version4"><model id="m">
 <ListOfMoleculeTypes><MoleculeType id="A"/><MoleculeType id="B"/></ListOfMoleculeTypes>
 <ListOfSpecies><Species id="S1"/></ListOfSpecies>
 <ListOfReactionRules><ReactionRule id="R1"/><ReactionRule id="R2"/><ReactionRule id="R3"/>
 </ListOfReactionRules></model></sbml>""", encoding="utf-8")
    assert structure.xml_structure(xml) == {"molecule_types": 2, "reaction_rules": 3,
                                            "seed_species": 1}


def test_a_structure_job_reads_bngsims_construct_refusal_as_unsupported(monkeypatch, tmp_path):
    # The structure job wrote EXCEPTION for any error from its child, including
    # bngsim refusing a construct it will not simulate faithfully (#264).
    from types import SimpleNamespace

    from bench.capabilities import pair_ode, structure

    monkeypatch.setattr(pair_ode, "prepare",
                        lambda p, ctx: {"sbml": tmp_path / "m.xml", "info": {}})
    refusal = ("ModelError: Failed to load SBML file /tmp/m.xml: Model contains "
               "constructs bngsim cannot faithfully simulate under ODE "
               "(no DDE/DAE solver):\n  - delay [reaction:R4]")
    monkeypatch.setattr(structure, "run_isolated", lambda fn, budget, w: {"error": refusal})
    job = SimpleNamespace(kind="correctness",
                          definition={"protocol": {"t_start": 0.0, "t_end": 10.0}})
    problem = SimpleNamespace(id="biomd0000000154", source={"format": "sbml"})
    rec = structure.run(job, problem, {"workdir": str(tmp_path)},
                        sweeps.SWEEPS["structure-biomodels"])
    assert rec["outcome"] == "UNSUPPORTED" and rec["bngsim_error"] == refusal

    # A crash in the same place is still a failure.
    monkeypatch.setattr(structure, "run_isolated",
                        lambda fn, budget, w: {"error": "LinAlgError: infs or NaNs"})
    rec = structure.run(job, problem, {"workdir": str(tmp_path)},
                        sweeps.SWEEPS["structure-biomodels"])
    assert rec["outcome"] == "EXCEPTION"


def test_a_settings_timing_that_is_not_current_is_shown_and_not_counted(tmp_path):
    # As in the pairwise sweeps: a timing measured under another key (an older harness,
    # another node type) is shown with its times, says what moved, and is not counted.
    from bench import settings_report
    from bench.results import freshness_key, key_parts, result_path

    sw = sweeps.SWEEPS["settings-ode-sbml"]
    root = _corpus(tmp_path, "biomodels", [_entry(1)])
    probs, js = sweeps.jobs(sw, root)
    c = next(j for j in js if j.kind == "correctness")
    t = next(j for j in js if j.kind == "timing" and j.requires == c.id)
    fps = {"correctness": {"x": 1}, "timing": {"x": 1, "node_type": "A"}}

    def rows(timing_fp):
        for job, fp, extra in ((c, fps["correctness"], {}), (t, timing_fp, {"measurements": {
                "times": {"default": {"median_seconds": 1.0}}}})):
            path = result_path(tmp_path / "r", job)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({"outcome": "PASS", "key": freshness_key(job, fp),
                                        "key_parts": key_parts(job, fp), **extra}),
                            encoding="utf-8")
        return settings_report.row(sw, c, t, tmp_path / "r", fps, {c.id: c, t.id: t},
                                   probs[0])

    r = rows(fps["timing"])
    assert r["current"] and r["counted"] and r["timing"] == "PASS"
    r = rows({**fps["timing"], "node_type": "B"})
    assert not r["current"] and not r["counted"] and r["default_solve_s"] == 1.0
    assert r["timing"] == "PASS (not current: node_type changed; not counted)"
