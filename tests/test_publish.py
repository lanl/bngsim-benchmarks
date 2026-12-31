"""bench publish: an all-or-nothing, scrubbed, machine-readable snapshot of a suite."""

from __future__ import annotations

import csv
import datetime as dt
import getpass
import json
from pathlib import Path

import pytest
from conftest import BNGSIM

from bench import jobs as jobs_mod
from bench import publish as publish_mod
from bench import specs
from bench.jobs import CORRECTNESS, TIMING
from bench.publish import PublishError, leaks, publish, scrub
from bench.results import freshness_key, key_parts, write_result

# Jobs run with the build the repository pins.
FPS = {CORRECTNESS: {"bngsim": BNGSIM.fingerprint},
       TIMING: {"bngsim": BNGSIM.fingerprint, "node_type": "LOGIN NODE"}}
NODE = "Some CPU @ 2.10GHz | x86_64 | Linux"
NOW = dt.datetime(2026, 11, 23, 12, 0, tzinfo=dt.UTC)


def _member(spec_data, i):
    d = dict(spec_data, id=f"model_{i:02d}", layer="core",
             verification={"kind": "equations", "evidence": f"models/m{i}/verify.ipynb"},
             suites={"ode-net": i})
    d["source"] = dict(spec_data["source"], path=f"models/m{i}/m{i}.bngl", sha256=f"{i:064x}")
    return d


@pytest.fixture
def suite(spec_data, write_spec, tmp_path):
    for i in range(1, specs.SUITE_SIZE + 1):
        write_spec(_member(spec_data, i))
    problems = specs.load_all(tmp_path / "problems")
    return problems, jobs_mod.jobs_for(problems)


def _env(host="cn123", job="4242"):
    return {
        "bngsim": BNGSIM.fingerprint,
        "bionetgen": {"version": "2.9.3", "bngpath": str(Path.home() / "x/BioNetGen-2.9.3")},
        "roadrunner": {"version": "2.11.0"}, "copasi": {"version": "4.48.311"},
        "amici": {"version": "1.1.0"},
        "harness": {"bench": "0.1.0"}, "harness_source": {"commit": "c" * 40, "dirty": False},
        "host": {"hostname": host, "slurm_job_id": job, "cpu_model": "Some CPU"},
        "node_type": NODE,
    }


def _write_all(jobs, results, *, skip=None, host="cn123"):
    for job in jobs:
        if job.id == skip:
            continue
        fp = {**FPS[job.kind], "node_type": NODE} if job.kind == TIMING else FPS[job.kind]
        rec = {"job_id": job.id, "problem": job.problem, "kind": job.kind,
               "outcome": "PASS", "key": freshness_key(job, fp),
               "key_parts": key_parts(job, fp), "environment": _env(host)}
        if job.kind == CORRECTNESS:
            rec["verdicts"] = {"roadrunner": {"passed": True, "max_err_over_peak": 1e-8,
                                              "max_rel": 0.0, "n_cells": 10}}
            rec["copasi_error"] = "TIMEOUT: no result within the 3600 s per-engine budget"
            rec["measurements"] = {"network": {"species": 9, "reactions": 14},
                                   "references": {"roadrunner": {"cold_seconds": 1.5}}}
        else:
            rec["measurements"] = {
                "network": {"species": 9, "reactions": 14},
                "times": {"bngsim": {"median_seconds": 0.5, "ci_low": 0.4, "ci_high": 0.6},
                          "roadrunner": {"median_seconds": 0.8, "ci_low": 0.7,
                                         "ci_high": 0.9}},
                "reproducibility": {"bngsim": {"passed": True}, "roadrunner": {"passed": True}},
                "repetitions": {"rounds": 5},
                "bngsim": {"codegen_seconds": 2.0, "load_seconds": 0.1},
                "netgen_seconds": 1.0,
                "references": {"roadrunner": {"load_seconds": 3.0,
                                              "command": f"/tmp/{getpass.getuser()}/bench-job-ab12/model.net"}},
                "first_solve": {"bngsim": {"seconds": 0.05, "source": "after build"},
                                "roadrunner": {"seconds": 0.1, "source": "after build"}},
                "engine_roles": {"bngsim": "warm, in-process (system under test)",
                                 "roadrunner": "warm, in-process"},
            }
        write_result(results, job, rec)


def test_a_complete_suite_publishes_manifest_csvs_and_scrubbed_jobs(suite, tmp_path):
    problems, jobs = suite
    results = tmp_path / "results"
    _write_all(jobs, results)
    dest = publish("ode-net", problems, jobs, results, tmp_path / "published", FPS,
                   root=tmp_path, now=NOW)
    assert dest == tmp_path / "published" / "ode-net" / BNGSIM.snapshot
    manifest = json.loads((dest / "manifest.json").read_text())
    assert manifest["suite"] == "ode-net" and manifest["published"] == "2026-11-23T12:00:00Z"
    assert [m["position"] for m in manifest["members"]] == list(range(1, 11))
    assert manifest["node_type"] == NODE
    assert manifest["partial"] is False
    assert manifest["harness"]["source_commits"] == ["c" * 40]
    assert manifest["engines"]["roadrunner"] == ["2.11.0"]
    assert len(manifest["jobs"]) == 20

    with open(dest / "correctness.csv", encoding="utf-8") as fh:
        corr = list(csv.DictReader(fh))
    assert len(corr) == 20  # 10 problems x (roadrunner ok + copasi timeout)
    first = [r for r in corr if r["problem"] == "model_01"]
    assert {r["engine"]: r["status"] for r in first} == {"roadrunner": "ok", "copasi": "timeout"}
    assert first[0]["agreement"] == "PARTIAL 1/2 (copasi: timeout)"

    with open(dest / "timing.csv", encoding="utf-8") as fh:
        timing = list(csv.DictReader(fh))
    row = next(r for r in timing if r["problem"] == "model_01" and r["engine"] == "bngsim")
    assert float(row["sim_median_seconds"]) == 0.5
    # BNGsim's own pre-sim (codegen + load); the network generation beside it.
    assert float(row["presim_seconds"]) == pytest.approx(2.1)
    assert float(row["netgen_seconds"]) == pytest.approx(1.0)

    # Each job's record is there in full, minus where it ran.
    job = next(j for j in jobs if j.kind == TIMING)
    rec = json.loads((dest / "jobs" / f"{job.id}.json").read_text())
    host = rec["environment"]["host"]
    assert "hostname" not in host and "slurm_job_id" not in host
    assert "bngpath" not in rec["environment"]["bionetgen"]
    cmd = rec["measurements"]["references"]["roadrunner"]["command"]
    assert getpass.getuser() not in cmd and cmd.startswith("$TMPDIR/bench-job")


def test_an_incomplete_suite_is_refused_naming_the_gap(suite, tmp_path):
    problems, jobs = suite
    results = tmp_path / "results"
    gap = jobs[3].id
    _write_all(jobs, results, skip=gap)
    with pytest.raises(PublishError, match="no result") as err:
        publish("ode-net", problems, jobs, results, tmp_path / "published", FPS, root=tmp_path)
    assert gap in str(err.value)
    assert not (tmp_path / "published").exists()


def test_a_stale_result_is_refused(suite, tmp_path):
    problems, jobs = suite
    results = tmp_path / "results"
    _write_all(jobs, results)
    newer = {k: {**v, "bngsim": {"version": BNGSIM.version, "build_commit": "f" * 12}}
             for k, v in FPS.items()}
    with pytest.raises(PublishError, match="stale"):
        publish("ode-net", problems, jobs, results, tmp_path / "published", newer, root=tmp_path)


def test_a_members_jobs_of_another_capability_are_not_the_suites(spec_data, write_spec,
                                                                 tmp_path):
    # Member 1 also has a steady-state protocol (another suite's capability): ode-net
    # publishes without its steady-state results, and leaves them out.
    for i in range(1, specs.SUITE_SIZE + 1):
        d = _member(spec_data, i)
        if i == 1:
            d["capabilities"] = ["ode", "steady_state"]
            d["protocol"] = {**d["protocol"], "steady_state": {
                "netgen": "generate_network({overwrite=>1})", "t_end": 100,
                "rtol": 1.0e-8, "atol": 1.0e-8}}
        write_spec(d)
    problems = specs.load_all(tmp_path / "problems")
    jobs = jobs_mod.jobs_for(problems)
    assert {j.capability for j in jobs} == {"ode", "steady_state"}
    results = tmp_path / "results"
    _write_all([j for j in jobs if j.capability == "ode"], results)
    dest = publish("ode-net", problems, jobs, results, tmp_path / "published", FPS,
                   root=tmp_path, now=NOW)
    manifest = json.loads((dest / "manifest.json").read_text())
    assert manifest["capabilities"] == ["ode"]


def test_a_host_name_that_survives_the_scrub_refuses_publishing(suite, tmp_path):
    problems, jobs = suite
    results = tmp_path / "results"
    _write_all(jobs, results)
    # An error message that names the node it ran on is not something we can rewrite.
    job = next(j for j in jobs if j.kind == CORRECTNESS)
    path = results / f"{job.id}.json"
    rec = json.loads(path.read_text())
    rec["copasi_error"] = "RuntimeError: license server unreachable from cn123"
    path.write_text(json.dumps(rec))
    with pytest.raises(PublishError, match="cn123"):
        publish("ode-net", problems, jobs, results, tmp_path / "published", FPS, root=tmp_path)


def test_the_checkout_the_results_were_made_in_is_scrubbed_as_the_repository(suite, tmp_path):
    """Publishing a release run's results/ from another checkout rewrites the run's
    paths to ``.``, as publishing from the run's worktree does; a home path the scrub
    would leave home-relative (``~/...``) refuses publishing."""
    problems, jobs = suite
    run = Path.home() / "bench-scrub-test-run"  # never created: only its name is used
    results = tmp_path / "run" / "results"
    (tmp_path / "run" / "src" / "bench").mkdir(parents=True)
    (tmp_path / "run" / "problems").mkdir()
    _write_all(jobs, results)
    job = next(j for j in jobs if j.kind == TIMING)
    nfsim = f"{tmp_path / 'run'}/.cache/bionetgen/bin/NFsim"
    _edit(results, job, environment={**_env(), "nfsim": {"path": nfsim}})
    out = tmp_path / "published"
    dest = publish("ode-net", problems, jobs, results, out, FPS, root=tmp_path / "code",
                   now=NOW)
    rec = json.loads((dest / "jobs" / f"{job.id}.json").read_text())
    assert rec["environment"]["nfsim"]["path"] == "./.cache/bionetgen/bin/NFsim"
    # Elsewhere under home, the path would read ~/...: refused, not published.
    _edit(results, job, environment={**_env(), "nfsim": {"path": f"{run}/.cache/NFsim"}})
    with pytest.raises(PublishError, match="home-relative path"):
        publish("ode-net", problems, jobs, results, tmp_path / "out2", FPS,
                root=tmp_path / "code", now=NOW)
    assert publish_mod.results_checkout(tmp_path / "elsewhere" / "results") == []


# A checkout's path is rewritten to ``.`` where its name ends. Where the name goes on
# (``repo-c4``, as a release worktree is named), the path is another directory's: it
# reads ``${CHECKOUT}-c4``, not ``.-c4``. Expected strings written by hand.
@pytest.mark.parametrize(("text", "expected"), [
    ("/w/repo/f", "./f"),
    ("/w/repo", "."),
    ("cwd /w/repo.", "cwd .."),
    ("/w/repo:/x", ".:/x"),
    ('"/w/repo"', '"."'),
    ("/w/repo /w/repo/g", ". ./g"),
    ("/w/repo-c4/f", "${CHECKOUT}-c4/f"),
    ("/w/repo@c4/f", "${CHECKOUT}@c4/f"),
    ("/w/repo+np/f", "${CHECKOUT}+np/f"),
    ("/w/repo.bak/f", "${CHECKOUT}.bak/f"),
    ("/w/repo~/f", "${CHECKOUT}~/f"),
    ("/w/repo_x/f", "${CHECKOUT}_x/f"),
    ("/w/repo2/f", "${CHECKOUT}2/f"),
    ("/w/repo-c4/f /w/repo/g", "${CHECKOUT}-c4/f ./g"),
    # Whatever comes before the path: an option, an escape, a colour code.
    ("cc -I/w/repo-c4/include -isystem/w/repo/inc", "cc -I${CHECKOUT}-c4/include -isystem./inc"),
    ("a\\n/w/repo-c4/x", "a\\n${CHECKOUT}-c4/x"),
    ("\x1b[K/w/repo-c4/m.c:1:1: error", "\x1b[K${CHECKOUT}-c4/m.c:1:1: error"),
    # A path that is not under a checkout's name is left as it is.
    ("/w/rep/f /w/other/g", "/w/rep/f /w/other/g"),
])
def test_scrub_rewrites_a_checkout_by_where_its_name_ends(text, expected):
    assert scrub({"s": text}, Path("/w/repo"))["s"] == expected


def test_scrub_rewrites_a_sibling_checkout_named_beside_the_root():
    rec = {"a": "/w/repo/x/NFsim", "b": "/w/repo-c4/x/NFsim", "c": "/w/repo-c4-np/x",
           "d": "/w/repo-c5/x"}
    expected = {"a": "./x/NFsim", "b": "./x/NFsim", "c": "${CHECKOUT}-np/x",
                "d": "${CHECKOUT}-c5/x"}
    # In either order: the longer name is rewritten first.
    assert scrub(rec, Path("/w/repo"), Path("/w/repo-c4")) == expected
    assert scrub(rec, Path("/w/repo-c4"), Path("/w/repo")) == expected


def test_scrub_leaves_what_it_wrote_as_it_is():
    # A record scrubbed again (a manifest that holds one) reads the same, for a
    # checkout directly under / too.
    for root in (Path("/w/repo"), Path("/app")):
        once = scrub({"s": f"{root}/f {root}-c4/x"}, root)
        assert once == {"s": "./f ${CHECKOUT}-c4/x"}
        assert scrub(once, root) == once


def test_what_follows_a_checkouts_name_is_still_checked():
    # A sibling named as the checkout plus a job id, a host, a user or "~", with nothing
    # between: what the scrub writes before it must not hide it from the checks.
    root = Path("/w/repo")
    for tail in ("4567890", "node123", "someone"):
        out = scrub({"p": f"/w/repo{tail}/x"}, root)
        assert leaks(out, ["4567890", "node123", "someone"]) == [f".p: {tail!r}"]
    assert len(publish_mod.home_paths(scrub({"p": "/w/repo~/x"}, root))) == 1


def test_scrub_rewrites_a_checkout_as_named_and_as_it_resolves(tmp_path):
    # The records may hold the path as it was named, a symlink here, or as it resolves.
    real, link = tmp_path / "real", tmp_path / "link"
    real.mkdir()
    link.symlink_to(real)
    rec = {"a": f"{link}/x", "b": f"{real.resolve()}/x", "c": f"{link}-c4/x"}
    expected = {"a": "./x", "b": "./x", "c": "${CHECKOUT}-c4/x"}
    assert scrub(rec, link) == expected
    assert scrub(rec, Path("/w/repo"), link) == expected


def test_scrub_refuses_no_less_under_home(tmp_path, monkeypatch):
    # A sibling's path under home holds no home path once rewritten; any other path
    # under home still reads ~/..., which publishing refuses.
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
    out = scrub({"p": f"{home}/repo-c4/x", "q": f"{home}/other/x"}, home / "repo")
    assert out == {"p": "${CHECKOUT}-c4/x", "q": "~/other/x"}
    assert publish_mod.home_paths(out, "j") == ["j.q: home-relative path '~/other/x'"]


def test_scrub_rewrites_local_paths_and_leaks_finds_whole_words_only(tmp_path):
    rec = {"environment": _env(), "note": f"read {tmp_path}/problems/x.yaml",
           "home": str(Path.home() / "wt/scratch")}
    out = scrub(rec, tmp_path)
    assert out["note"] == "read ./problems/x.yaml" and out["home"] == "~/wt/scratch"
    assert leaks({"a": "ran on cn123."}, ["cn123"]) == [".a: 'cn123'"]
    assert leaks({"a": "cn1234 and xcn123"}, ["cn123"]) == []


def _edit(results, job, **fields):
    path = results / f"{job.id}.json"
    rec = json.loads(path.read_text())
    rec.update(fields)
    path.write_text(json.dumps(rec))


def test_a_reference_that_does_not_apply_gets_a_row_saying_why(suite, tmp_path):
    problems, jobs = suite
    results = tmp_path / "results"
    _write_all(jobs, results)
    why = "no faithful BNGL form: bngsim.convert.sbml_to_bngl refuses it (an assignment rule)"
    for job in jobs:
        if job.problem == "model_01":
            _edit(results, job, not_applicable={"run_network": why})
    dest = publish("ode-net", problems, jobs, results, tmp_path / "published", FPS,
                   root=tmp_path, now=NOW)
    for name in ("correctness.csv", "timing.csv"):
        with open(dest / name, encoding="utf-8") as fh:
            rows = [r for r in csv.DictReader(fh) if r["problem"] == "model_01"]
        [rn] = [r for r in rows if r["engine"] == "run_network"]
        assert rn["status"] == "not_applicable" and rn["error"] == why
        assert all(r["engine"] != "run_network" for r in rows if r is not rn)
    with open(dest / "correctness.csv", encoding="utf-8") as fh:
        corr = [r for r in csv.DictReader(fh) if r["problem"] == "model_01"]
    assert {r["engine"]: r["status"] for r in corr} == {
        "roadrunner": "ok", "copasi": "timeout", "run_network": "not_applicable"}
    assert corr[0]["agreement"] == "PARTIAL 1/2 (copasi: timeout, run_network: n/a)"
    assert corr[2]["passed"] == ""


def _store_trajectories(jobs, results):
    """Give every correctness job stored trajectories, as the worker does."""
    import numpy as np

    from bench.results import write_trajectories

    for job in jobs:
        if job.kind == CORRECTNESS:
            t = np.linspace(0.0, 1.0, 11)
            meta = write_trajectories(results, job, {
                "time": t, "species": np.array(["A", "B"]),
                "bngsim": np.column_stack([np.exp(-t), 1 - np.exp(-t)]),
                "roadrunner": np.column_stack([np.exp(-t), 1 - np.exp(-t)]) * (1 + 1e-9)})
            _edit(results, job, trajectories=meta)


def test_small_trajectories_are_in_the_snapshot_beside_their_records(suite, tmp_path):
    from bench.results import _sha256

    problems, jobs = suite
    results = tmp_path / "results"
    _write_all(jobs, results)
    _store_trajectories(jobs, results)
    dest = publish("ode-net", problems, jobs, results, tmp_path / "published", FPS,
                   root=tmp_path, now=NOW)
    manifest = json.loads((dest / "manifest.json").read_text())
    assert manifest["trajectories"]["in_snapshot"] is True
    assert manifest["trajectories"]["files"] == 10
    corr = [j for j in jobs if j.kind == CORRECTNESS]
    for job in corr:
        rec = json.loads((dest / "jobs" / f"{job.id}.json").read_text())
        meta = rec["trajectories"]
        assert meta["in_snapshot"] is True and "note" not in meta
        npz = (dest / "jobs" / f"{job.id}.json").with_name(meta["file"])
        assert npz.exists() and _sha256(npz) == meta["sha256"]
    entry = next(e for e in manifest["jobs"] if e["job_id"] == corr[0].id)
    assert entry["trajectories"]["file"] == f"jobs/{corr[0].id}.npz"
    assert manifest["trajectories"]["total_bytes"] == sum(
        json.loads((dest / "jobs" / f"{j.id}.json").read_text())["trajectories"]["bytes"]
        for j in corr)


def test_trajectories_over_the_limit_are_named_and_marked_not_in_the_snapshot(
        suite, tmp_path, monkeypatch):
    from bench import publish as pub

    problems, jobs = suite
    results = tmp_path / "results"
    _write_all(jobs, results)
    _store_trajectories(jobs, results)
    monkeypatch.setattr(pub, "TRAJECTORIES_LIMIT_BYTES", 1000)
    dest = publish("ode-net", problems, jobs, results, tmp_path / "published", FPS,
                   root=tmp_path, now=NOW)
    assert not list(dest.rglob("*.npz"))
    manifest = json.loads((dest / "manifest.json").read_text())
    assert manifest["trajectories"]["in_snapshot"] is False
    assert manifest["trajectories"]["limit_bytes"] == 1000
    job = next(j for j in jobs if j.kind == CORRECTNESS)
    meta = json.loads((dest / "jobs" / f"{job.id}.json").read_text())["trajectories"]
    assert meta["in_snapshot"] is False and meta["note"].startswith("not in this snapshot")
    assert len(meta["sha256"]) == 64 and meta["bytes"] > 0
    entry = next(e for e in manifest["jobs"] if e["job_id"] == job.id)
    assert entry["trajectories"]["in_snapshot"] is False
    assert entry["trajectories"]["sha256"] == meta["sha256"]


def test_trajectories_that_do_not_match_their_record_refuse_publishing(suite, tmp_path):
    from bench.results import trajectories_path

    problems, jobs = suite
    results = tmp_path / "results"
    _write_all(jobs, results)
    _store_trajectories(jobs, results)
    job = next(j for j in jobs if j.kind == CORRECTNESS)
    trajectories_path(results, job).write_bytes(b"not the stored file")
    with pytest.raises(PublishError, match="not the file its record names") as err:
        publish("ode-net", problems, jobs, results, tmp_path / "published", FPS, root=tmp_path)
    assert job.id in str(err.value)
    assert not (tmp_path / "published").exists()


@pytest.mark.parametrize("vendored, species, half", [
    (True, False, "species"), (False, True, "vendored"), (False, False, "both"),
    (True, True, ""), (None, None, ""),
])
def test_a_diff_names_the_half_of_the_ode_gate_that_failed(suite, tmp_path,
                                                           vendored, species, half):
    problems, jobs = suite
    results = tmp_path / "results"
    _write_all(jobs, results)
    verdict = {"passed": bool(vendored and species), "max_err_over_peak": 0.3,
               "max_rel": 0.0, "n_cells": 10}
    if vendored is not None:
        verdict.update(vendored_passed=vendored, species_check={"passed": species})
    job = next(j for j in jobs if j.kind == CORRECTNESS and j.problem == "model_01")
    _edit(results, job, outcome="PASS" if verdict["passed"] else "DIFF",
          verdicts={"roadrunner": verdict})
    dest = publish("ode-net", problems, jobs, results, tmp_path / "published", FPS,
                   root=tmp_path, now=NOW)
    with open(dest / "correctness.csv", encoding="utf-8") as fh:
        rows = {(r["problem"], r["engine"]): r for r in csv.DictReader(fh)}
    row = rows[("model_01", "roadrunner")]
    assert row["status"] == ("ok" if verdict["passed"] else "DIFF")
    assert row["failed_check"] == half
    assert rows[("model_01", "copasi")]["failed_check"] == ""  # timed out: no verdict


def test_a_reviewed_attribution_reaches_the_csv_beside_the_raw_verdict(suite, tmp_path):
    from bench import summary

    problems, jobs = suite
    results = tmp_path / "results"
    _write_all(jobs, results)
    job = next(j for j in jobs if j.kind == CORRECTNESS and j.problem == "model_01")
    _edit(results, job, outcome="DIFF", verdicts={"roadrunner": {
        "passed": False, "max_err_over_peak": 0.13, "max_rel": 0.1, "n_cells": 10}})
    out = tmp_path / "published"
    out.mkdir()
    # No other reference agrees with BNGsim here, so the entry names the BNGsim it was
    # established on (attribution.sole_evidence).
    (out / "attributions.yaml").write_text(
        "schema: 1\n"
        "diffs:\n"
        "  - {suite: ode-net, problem: model_01, setting: auto, engine: roadrunner,\n"
        "     version: '2.11.0', wrong: reference, reason: steps over the stimulus,\n"
        f"     evidence: 'https://example.org/note', bngsim: ['{BNGSIM.version}']}}\n"
        "issues:\n"
        "  - {url: 'https://example.org/copasi/1', summary: s, about: copasi,\n"
        "     error: 'TIMEOUT'}\n")
    dest = publish("ode-net", problems, jobs, results, out, FPS, root=tmp_path, now=NOW)
    with open(dest / "correctness.csv", encoding="utf-8") as fh:
        rows = {(r["problem"], r["engine"]): r for r in csv.DictReader(fh)}
    rr = rows[("model_01", "roadrunner")]
    # The raw verdict stays; the attribution is beside it, with the version it ran.
    assert (rr["outcome"], rr["status"], rr["passed"]) == ("DIFF", "DIFF", "False")
    assert (rr["engine_version"], rr["attributed_to"], rr["evidence"]) == (
        "2.11.0", "reference", "https://example.org/note")
    assert rows[("model_01", "copasi")]["issue"] == "https://example.org/copasi/1"
    assert rows[("model_02", "roadrunner")]["attributed_to"] == ""
    # The CSVs are regenerated from the snapshot and the reviewed file alone.
    from bench.publish import CORRECTNESS_COLUMNS, csv_text, snapshot_tables

    corr, _ = snapshot_tables(dest)
    assert csv_text(CORRECTNESS_COLUMNS, corr) == (dest / "correctness.csv").read_text()
    # Without the file, the same rows say nothing of it.
    (out / "attributions.yaml").unlink()
    corr, _ = snapshot_tables(dest)
    assert not any(r.get("attributed_to") for r in corr)
    assert summary  # the README reads the CSV (bench.summary)


# --------------------------------------------------------------------------- #
# A timing its member's correctness does not let run is withheld, not demanded
# --------------------------------------------------------------------------- #
def _member_jobs(jobs, problem="model_01"):
    corr = next(j for j in jobs if j.kind == CORRECTNESS and j.problem == problem)
    tim = next(j for j in jobs if j.kind == TIMING and j.problem == problem)
    return corr, tim


@pytest.mark.parametrize("outcome", ["DIFF", "EXCEPTION", "BAD_TEST", "TIMEOUT"])
def test_a_timing_beside_a_blocking_correctness_is_published_as_withheld(suite, tmp_path,
                                                                         outcome):
    problems, jobs = suite
    results = tmp_path / "results"
    _write_all(jobs, results)
    corr, tim = _member_jobs(jobs)
    _edit(results, corr, outcome=outcome)
    # A timing left from before the correctness became DIFF -- even one measured on
    # another node -- is neither shipped nor allowed to block the snapshot.
    _edit(results, tim, environment={**_env(), "node_type": "Another CPU | x86_64 | Linux"})
    dest = publish("ode-net", problems, jobs, results, tmp_path / "published", FPS,
                   root=tmp_path, now=NOW)
    with open(dest / "timing.csv", encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if r["problem"] == "model_01"]
    (row,) = rows
    assert (row["outcome"], row["status"], row["error"]) == (
        "WITHHELD", "withheld", f"correctness {outcome}")
    assert row["engine"] == "" and row["sim_median_seconds"] == "" and row["species"] == "9"
    assert not (dest / "jobs" / f"{tim.id}.json").exists()
    assert (dest / "jobs" / f"{corr.id}.json").exists()
    manifest = json.loads((dest / "manifest.json").read_text())
    entry = next(e for e in manifest["jobs"] if e["job_id"] == tim.id)
    assert entry == {"job_id": tim.id, "problem": "model_01", "kind": TIMING,
                     "outcome": "WITHHELD", "withheld": f"correctness {outcome}",
                     "requires": corr.id}
    assert manifest["node_type"] == NODE
    with open(dest / "correctness.csv", encoding="utf-8") as fh:
        assert {r["outcome"] for r in csv.DictReader(fh) if r["problem"] == "model_01"} \
            == {outcome}


def test_a_diff_member_needs_no_timing_result_but_a_passing_one_does(suite, tmp_path):
    problems, jobs = suite
    results = tmp_path / "results"
    corr, tim = _member_jobs(jobs)
    _write_all(jobs, results, skip=tim.id)
    with pytest.raises(PublishError, match="no result"):
        publish("ode-net", problems, jobs, results, tmp_path / "published", FPS, root=tmp_path)
    _edit(results, corr, outcome="DIFF")
    dest = publish("ode-net", problems, jobs, results, tmp_path / "published", FPS,
                   root=tmp_path, now=NOW)
    with open(dest / "timing.csv", encoding="utf-8") as fh:
        (row,) = [r for r in csv.DictReader(fh) if r["problem"] == "model_01"]
    assert row["status"] == "withheld" and row["error"] == "correctness DIFF"


# --------------------------------------------------------------------------- #
# A partial snapshot: published before the suite's last jobs finish
# --------------------------------------------------------------------------- #
def _rows(path, problem):
    with open(path, encoding="utf-8") as fh:
        return [r for r in csv.DictReader(fh) if r["problem"] == problem]


def test_a_partial_snapshot_lists_each_job_with_no_result_as_pending(suite, tmp_path):
    problems, jobs = suite
    results = tmp_path / "results"
    corr, tim = _member_jobs(jobs, "model_07")
    # The member's correctness has no result yet; a timing an earlier run left beside
    # it is not shown either.
    _write_all(jobs, results, skip=corr.id)
    assert (results / f"{tim.id}.json").exists()
    with pytest.raises(PublishError, match="no result"):
        publish("ode-net", problems, jobs, results, tmp_path / "published", FPS, root=tmp_path)
    dest = publish("ode-net", problems, jobs, results, tmp_path / "published", FPS,
                   root=tmp_path, now=NOW, allow_partial=True)
    manifest = json.loads((dest / "manifest.json").read_text())
    assert manifest["partial"] is True and len(manifest["jobs"]) == 20
    entries = {e["job_id"]: e for e in manifest["jobs"]}
    for job in (corr, tim):
        assert entries[job.id] == {"job_id": job.id, "problem": "model_07", "kind": job.kind,
                                   "outcome": "PENDING",
                                   "pending": publish_mod.NO_RESULT_YET}
        assert not (dest / "jobs" / f"{job.id}.json").exists()
    assert len(list((dest / "jobs").rglob("*.json"))) == 18
    # One row each, no engine and no numbers, sized from the member's spec.
    for name in ("correctness.csv", "timing.csv"):
        (row,) = _rows(dest / name, "model_07")
        assert (row["outcome"], row["status"], row["engine"], row["error"]) == (
            "PENDING", "pending", "", publish_mod.NO_RESULT_YET)
        assert (row["position"], row["setting"], row["species"], row["reactions"]) == (
            "7", "auto", "9", "14")
    assert all(r["outcome"] == "PASS" for r in _rows(dest / "correctness.csv", "model_01"))
    # The CSVs rebuild from the snapshot alone, pending rows too (bench publish --index).
    corr_rows, time_rows = publish_mod.snapshot_tables(dest)
    assert publish_mod.csv_text(publish_mod.CORRECTNESS_COLUMNS, corr_rows) == \
        (dest / "correctness.csv").read_text()
    assert publish_mod.csv_text(publish_mod.TIMING_COLUMNS, time_rows) == \
        (dest / "timing.csv").read_text()
    extra = publish_mod.snapshot_extra_tables(dest)[publish_mod.SOLVER_STATS_CSV]
    assert "model_07" not in {r["problem"] for r in extra}


def test_a_partial_snapshot_still_refuses_a_stale_result(suite, tmp_path):
    problems, jobs = suite
    results = tmp_path / "results"
    corr, _ = _member_jobs(jobs, "model_07")
    _write_all(jobs, results, skip=corr.id)
    other, _ = _member_jobs(jobs, "model_02")
    _edit(results, other, key="0" * 64)
    with pytest.raises(PublishError, match="stale") as err:
        publish("ode-net", problems, jobs, results, tmp_path / "published", FPS,
                root=tmp_path, allow_partial=True)
    assert other.id in str(err.value) and corr.id not in str(err.value)
    assert not (tmp_path / "published").exists()


def test_a_partial_snapshot_needs_one_result(suite, tmp_path):
    problems, jobs = suite
    with pytest.raises(PublishError, match="no result to publish"):
        publish("ode-net", problems, jobs, tmp_path / "results", tmp_path / "published", FPS,
                root=tmp_path, allow_partial=True)


def test_bench_publish_allow_partial(suite, tmp_path, monkeypatch, capsys):
    from bench import cli, results as results_mod

    problems, jobs = suite
    results = tmp_path / "results"
    corr, _ = _member_jobs(jobs, "model_07")
    _write_all(jobs, results, skip=corr.id)
    monkeypatch.setattr(results_mod, "fingerprints_now", lambda: FPS)
    argv = ["publish", "ode-net", "--offline", "--problems", str(tmp_path / "problems"),
            "--results", str(results), "--out", str(tmp_path / "published")]
    assert cli.main(argv) == 1
    assert f"{corr.id}: no result" in capsys.readouterr().err
    assert cli.main([*argv, "--allow-partial"]) == 0
    dest = tmp_path / "published" / "ode-net" / BNGSIM.snapshot
    assert json.loads((dest / "manifest.json").read_text())["partial"] is True
    assert "- Pending: 1 " in (dest / "README.md").read_text()


# The only reference with a verdict disagrees (COPASI timed out), so the entry names the
# BNGsim it was established on (attribution.sole_evidence).
ATTRIBUTED = ("schema: 1\n"
              "diffs:\n"
              "  - {suite: ode-net, problem: model_01, setting: auto, engine: roadrunner,\n"
              "     version: '2.11.0', wrong: reference, reason: steps over the stimulus,\n"
              f"     evidence: 'https://example.org/note', bngsim: ['{BNGSIM.version}']}}\n")


def _attributed_diff(results, corr, tmp_path):
    _edit(results, corr, outcome="DIFF", verdicts={"roadrunner": {
        "passed": False, "max_err_over_peak": 0.13, "max_rel": 0.1, "n_cells": 10}})
    out = tmp_path / "published"
    out.mkdir(exist_ok=True)
    (out / "attributions.yaml").write_text(ATTRIBUTED)
    return out


def _model_01_timing(dest):
    with open(dest / "timing.csv", encoding="utf-8") as fh:
        return [r for r in csv.DictReader(fh) if r["problem"] == "model_01"]


def test_a_timing_beside_an_attributed_diff_is_shown(suite, tmp_path):
    # BNGsim is counted correct where every disagreement is the reference's, so the
    # timing a run left is published, numbers and all.
    problems, jobs = suite
    results = tmp_path / "results"
    _write_all(jobs, results)
    corr, tim = _member_jobs(jobs)
    out = _attributed_diff(results, corr, tmp_path)
    dest = publish("ode-net", problems, jobs, results, out, FPS, root=tmp_path, now=NOW)
    rows = {r["engine"]: r for r in _model_01_timing(dest)}
    assert rows["bngsim"]["status"] == "timed" and rows["bngsim"]["sim_median_seconds"] == "0.5"
    assert (dest / "jobs" / f"{tim.id}.json").exists()
    readme = (dest / "README.md").read_text()
    assert ("| 1 | model_01 | 5 | netgen 1.00 | bngsim | 2.10 | 0.0500 | 3.15 | 0.500 | "
            "0.400–0.600 |") in readme
    # Without the attribution, the same DIFF withholds it.
    (out / "attributions.yaml").unlink()
    dest = publish("ode-net", problems, jobs, results, out, FPS, root=tmp_path, now=NOW)
    assert [r["status"] for r in _model_01_timing(dest)] == ["withheld"]


def test_a_timing_beside_an_attributed_diff_that_was_not_run_says_so(suite, tmp_path):
    problems, jobs = suite
    results = tmp_path / "results"
    corr, tim = _member_jobs(jobs)
    _write_all(jobs, results, skip=tim.id)
    out = _attributed_diff(results, corr, tmp_path)
    dest = publish("ode-net", problems, jobs, results, out, FPS, root=tmp_path, now=NOW)
    (row,) = _model_01_timing(dest)
    assert (row["status"], row["error"]) == (
        "withheld", "correctness DIFF, attributed to the reference; no timing was run")
    # One left that is not current is withheld too, and does not block the snapshot.
    _write_all(jobs, results)
    _attributed_diff(results, corr, tmp_path)
    _edit(results, tim, key="an earlier run's key",
          environment={**_env(), "node_type": "Another CPU | x86_64 | Linux"})
    dest = publish("ode-net", problems, jobs, results, out, FPS, root=tmp_path, now=NOW)
    (row,) = _model_01_timing(dest)
    assert row["error"] == "correctness DIFF, attributed to the reference; its timing is " \
        "not current"


def test_every_row_names_its_jobs_setting(suite, tmp_path):
    # A member has one job per setting where a capability runs several (network-free
    # nf_exact and nf_reject), so a row is only identified with its setting.
    problems, jobs = suite
    results = tmp_path / "results"
    _write_all(jobs, results)
    corr, _ = _member_jobs(jobs)
    _edit(results, corr, outcome="DIFF")
    dest = publish("ode-net", problems, jobs, results, tmp_path / "published", FPS,
                   root=tmp_path, now=NOW)
    for name in ("correctness.csv", "timing.csv"):
        with open(dest / name, encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        assert rows and {r["setting"] for r in rows} == {"auto"}
    with open(dest / "timing.csv", encoding="utf-8") as fh:
        (row,) = [r for r in csv.DictReader(fh) if r["problem"] == "model_01"]
    assert (row["status"], row["setting"]) == ("withheld", "auto")


def test_the_manifest_names_every_engine_the_suite_uses():
    from bench.publish import engine_versions

    env = {"bionetgen": {"version": "2.9.3"}, "roadrunner": {"version": "2.11.0"},
           "nfsim": {"version": "1.14.3"}}
    nf = {"job_id": "nf/m/bngsim-vs-nfsim/nf_exact/correctness", "environment": env,
          "key_parts": {"job": {"definition": {}}}}
    ode = {"job_id": "ode/m/bngsim-vs-run_network-roadrunner/auto/correctness",
           "environment": env, "key_parts": {"job": {"definition": {
               "reference_versions": {"roadrunner": "2.11.0", "petab": "0.10.0"},
               "input": {"format": "antimony", "antimony": "3.3.0"}}}}}
    assert engine_versions([nf]) == {"bionetgen": ["2.9.3"], "roadrunner": ["2.11.0"],
                                     "copasi": [], "amici": [], "nfsim": ["1.14.3"]}
    assert engine_versions([ode]) == {"bionetgen": ["2.9.3"], "roadrunner": ["2.11.0"],
                                      "copasi": [], "amici": [], "antimony": ["3.3.0"],
                                      "petab": ["0.10.0"]}


@pytest.mark.parametrize("suite", ["nf-xml-signaling", "nf-xml-aggregation"])
def test_a_retired_engines_rows_are_left_out_of_an_older_snapshots_tables(suite):
    # The harness no longer runs a standalone RuleMonkey. The job records of the network-free
    # snapshots published before that still carry it; their tables must not.
    from bench import attribution
    from conftest import REPO

    (snap,) = (REPO / "published" / suite).glob("bngsim-*")
    carried = [p for p in (snap / "jobs").rglob("*.json")
               if "rulemonkey" in p.read_text(encoding="utf-8")]
    assert carried, "the snapshot's own job records are left as they were run"
    corr, timing = publish_mod.snapshot_tables(snap)
    assert corr and timing
    engines = {r["engine"] for r in corr + timing}
    assert not {e for e in engines if attribution.family(e) in attribution.RETIRED}
    assert "nfsim" in engines


def test_the_manifest_names_the_patched_amici_by_its_label_never_its_version():
    # The patched build reports the release's version (1.2.0); a manifest, and the
    # README line made from it, must name it as the build it is.
    from bench.publish import engine_versions

    label = "1.2.0 + backported fixes (wshlavacek/AMICI v1.2.0-bench.2, f9f0dfe3)"
    patched = {"environment": {"amici": {"version": "1.2.0", "patched": True,
                                         "label": label}}}
    unknown = {"environment": {"amici": {"version": "1.2.0", "patched": True,
                                         "label": None, "error": "no commit"}}}
    stock = {"environment": {"amici": {"version": "1.1.0"}}}
    assert engine_versions([patched, unknown, stock])["amici"] == [label, "1.1.0"]


def test_the_committed_manifests_name_the_engines_their_suites_use():
    from conftest import REPO

    for man in (REPO / "published").glob("*/*/manifest.json"):
        m = json.loads(man.read_text())
        # The sharding study sits beside the suite snapshots but is not a
        # suite: it has no `engines` list (its manifest names `jobs`).
        if m.get("kind") == "sharding":
            continue
        extra = set(m["engines"]) - {"bionetgen", "roadrunner", "copasi", "amici"}
        want = {"nfsim"} if m["suite"].startswith("nf-") else \
            {"petab"} if m["suite"] == "sens-sbml" else \
            {"antimony"} if m["suite"] == "ode-antimony" else set()
        if "bng3" in extra:
            # BNG3 joined the ODE references in 0.20.0; older snapshots predate it.
            assert m["suite"] in {"ode-net", "ode-sbml"}, m["suite"]
            want = want | {"bng3"}
        if "catalyst" in extra:
            # Catalyst.jl joined the ODE and SSA references in 0.21.0.
            assert m["suite"] in {"ode-net", "ode-sbml", "ssa-net", "ssa-sbml"}, m["suite"]
            want = want | {"catalyst"}
        if "rulemonkey" in extra:
            # The harness no longer runs a standalone RuleMonkey; the network-free
            # snapshots published before that still name the one they ran.
            assert m["suite"].startswith("nf-"), m["suite"]
            want = want | {"rulemonkey"}
        assert extra == want, m["suite"]


# --------------------------------------------------------------------------- #
# The runner's side: an attributed DIFF lets its timing run, and the timing job does
# not time a reference the correctness job refuted or an attribution blames
# --------------------------------------------------------------------------- #
def test_an_attributed_diff_lets_its_timing_run(suite, tmp_path):
    from bench import attribution
    from bench.results import status, unmet_requirement

    problems, jobs = suite
    results = tmp_path / "results"
    _write_all(jobs, results)
    corr, tim = _member_jobs(jobs)
    _attributed_diff(results, corr, tmp_path)
    by_id = {j.id: j for j in jobs}
    # Without the attributions (what publish and gather ask), the DIFF blocks it ...
    assert unmet_requirement(tim, results, FPS, by_id) == ("blocked", "correctness DIFF")
    # ... and with them (what bench run, bench submit and bench plan ask), it runs.
    notes = attribution.beside(tmp_path / "problems")
    assert notes.diffs
    assert unmet_requirement(tim, results, FPS, by_id, attributions=notes) is None
    (results / f"{tim.id}.json").unlink()
    assert status(tim, results, FPS, by_id, attributions=notes).state == "missing"
    assert status(tim, results, FPS, by_id).state == "blocked"
    # A DIFF nothing attributes still blocks it.
    other_corr, other_tim = _member_jobs(jobs, "model_02")
    _edit(results, other_corr, outcome="DIFF", verdicts={"roadrunner": {
        "passed": False, "max_err_over_peak": 0.13, "max_rel": 0.1, "n_cells": 10}})
    assert unmet_requirement(other_tim, results, FPS, by_id, attributions=notes) == (
        "blocked", "correctness DIFF")


def test_an_attribution_that_is_the_only_evidence_holds_for_its_bngsim_alone(suite, tmp_path):
    # The DIFF is the only verdict (COPASI timed out), so the attribution is all that
    # says BNGsim is right: it holds for the BNGsim it names and no other one.
    from bench import attribution
    from bench.results import unmet_requirement

    problems, jobs = suite
    results = tmp_path / "results"
    _write_all(jobs, results)
    corr, tim = _member_jobs(jobs)
    _attributed_diff(results, corr, tmp_path)
    by_id = {j.id: j for j in jobs}
    notes = attribution.beside(tmp_path / "problems")
    rec = json.loads((results / f"{corr.id}.json").read_text())
    assert publish_mod.attributed_job(corr, rec, notes)
    later = {**rec, "environment": {**rec["environment"], "bngsim": {
        **rec["environment"]["bngsim"], "version": "99.0.0"}}}
    assert not publish_mod.attributed_job(corr, later, notes)
    (results / f"{corr.id}.json").write_text(json.dumps(later))
    assert unmet_requirement(tim, results, FPS, by_id, attributions=notes) == (
        "blocked", "correctness DIFF")


def test_the_timing_job_skips_a_reference_correctness_refuted_or_blamed(suite, tmp_path):
    from bench.capabilities._common import correctness_failures

    problems, jobs = suite
    results = tmp_path / "results"
    _write_all(jobs, results)
    corr, tim = _member_jobs(jobs)
    _attributed_diff(results, corr, tmp_path)
    ctx = {"results_dir": results, "problems_dir": tmp_path / "problems"}
    failed = correctness_failures(tim, ctx, ("roadrunner", "copasi", "amici"))
    assert failed["copasi"].startswith("TIMEOUT")  # recorded as failed, as before
    assert failed["roadrunner"] == ("its disagreement with BNGsim is attributed to it "
                                    "(published/attributions.yaml)")
    assert "amici" not in failed
    # A reference two others refuted is not timed either.
    corr2, tim2 = _member_jobs(jobs, "model_02")
    _edit(results, corr2, outcome="REFERENCE_FAILED", verdicts={
        "roadrunner": {"passed": True}, "run_network": {"passed": True},
        "amici": {"passed": False, "refuted_by": ["roadrunner", "run_network"]}})
    failed = correctness_failures(tim2, ctx, ("roadrunner", "run_network", "amici"))
    assert failed == {"amici": "refuted by roadrunner, run_network"}


def test_forbidden_tokens_skip_plain_word_scheduler_names_but_keep_distinctive_ones(tmp_path):
    # A partition or QOS named by a plain word is ordinary text in records (PSA's
    # "scaling" method, a citation's "normal"), so it must not block publishing;
    # the account and a distinctive partition or constraint stay forbidden.
    cfg = tmp_path / "slurm.yaml"
    cfg.write_text("account: y2020-bf\npartition: scaling\nqos: normal\n"
                   "constraint: cpu_model:E5-2695_v4\n", encoding="utf-8")
    tokens = publish_mod.forbidden_tokens([], cfg)
    assert "y2020-bf" in tokens and "cpu_model:E5-2695_v4" in tokens
    assert "scaling" not in tokens and "normal" not in tokens
    assert publish_mod.leaks({"method": "scaling", "citation": "normal growth"}, tokens) == []
    cfg.write_text("partition: skylake-gold\nqos: long\n", encoding="utf-8")
    tokens = publish_mod.forbidden_tokens([], cfg)
    assert "skylake-gold" in tokens and "long" not in tokens


def test_publishing_replaces_the_snapshot_before_it(tmp_path):
    """published/ holds one snapshot per suite: the one just written replaces every
    other beside it, and nothing else in the suite's directory is touched."""
    from bench.publish import replace_older

    suite = tmp_path / "ode-net"
    old, older, new = (suite / f"bngsim-{v}" for v in ("0.19.0-a", "0.17.2-b", "0.20.0-c"))
    for d in (old, older, new):
        (d / "jobs").mkdir(parents=True)
        (d / "manifest.json").write_text("{}")
    (suite / "notes.txt").write_text("kept")
    assert replace_older(new) == [older, old]
    assert sorted(p.name for p in suite.iterdir()) == ["bngsim-0.20.0-c", "notes.txt"]
    assert (new / "manifest.json").is_file()
    assert replace_older(new) == []
