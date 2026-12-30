"""Showcases (bench.showcase): the gradient-cost study of Froehlich_CellSystems2018 published
to showcases/ beside published/, from synthetic records whose numbers are worked by hand;
refusal of a study that is not complete and current; the generated files; and the results
page's pointer."""

from __future__ import annotations

import csv
import dataclasses
import datetime as dt
import getpass
import json
import os
import subprocess
from pathlib import Path

import pytest
from conftest import BNGSIM, REPO

from bench import cli, plots, showcase, showcase_gradient, specs, summary
from bench import jobs as jobs_mod
from bench.capabilities import sens_np, sens_np_shard
from bench.jobs import CORRECTNESS, TIMING, digest
from bench.publish import PublishError
from bench.results import _sha256, freshness_key, key_parts, write_result

PROBLEM = "pan_cancer_drug_response_froehlich2018"
NODE = "Some CPU @ 2.10GHz | x86_64 | Linux"
OTHER_NODE = "Other CPU @ 3.00GHz | x86_64 | Linux"
NOW = dt.datetime(2026, 12, 20, 12, 0, tzinfo=dt.UTC)
FPS = {CORRECTNESS: {"bngsim": BNGSIM.fingerprint},
       TIMING: {"bngsim": BNGSIM.fingerprint, "node_type": NODE}}
CONDITIONS = ["c1", "c2"]
OF_CONDITIONS = 9169
# Rounds a sharded group records: the first evaluation and the warm-up, then the
# measured rounds.
SKIPPED = 2
MEASURED = 3

def pages_text(idx, published=None) -> str:
    """Every generated Markdown page of an index as one text: the sections of the old
    results page are now spread over README.md, correctness.md, timing.md and
    status.md (``summary.pages``)."""
    return "\n".join(text for name, text in summary.pages(idx, published).items()
                     if name.endswith(".md"))



# The repository the records' harness commits must be on: a bare repository standing
# for lanl/bngsim-benchmarks (``showcase.UPSTREAM``) and a clone of it standing for the
# publishing checkout (``showcase.REPO``), so that no test reaches the network, made
# afresh for each test. Its main has two commits; the records name the first, an
# ancestor of main's tip.
_GIT_ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.org",
            "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.org",
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}


def _git(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True,
                          text=True, env={**os.environ, **_GIT_ENV}).stdout.strip()


def _commit(repo: Path, name: str) -> str:
    (repo / name).write_text(name + "\n", encoding="utf-8")
    _git(repo, "add", name)
    _git(repo, "commit", "-q", "-m", name)
    return _git(repo, "rev-parse", "HEAD")


@dataclasses.dataclass(frozen=True)
class Upstream:
    url: str      # the bare repository, as a file URL
    bare: Path
    repo: Path    # the publishing checkout, a clone of it
    base: str     # main's first commit, which the records name
    tip: str      # main's tip


@pytest.fixture
def upstream(tmp_path_factory) -> Upstream:
    root = tmp_path_factory.mktemp("upstream")
    repo, bare = root / "checkout", root / "remote.git"
    repo.mkdir()
    _git(repo, "init", "-q")
    _git(repo, "checkout", "-q", "-b", "main")
    base = _commit(repo, "a")
    tip = _commit(repo, "b")
    _git(root, "clone", "-q", "--bare", str(repo), str(bare))
    _git(repo, "remote", "add", "origin", bare.as_uri())
    _git(repo, "fetch", "-q", "origin")
    return Upstream(bare.as_uri(), bare, repo, base, tip)


HARNESS = {"commit": "0" * 40}


@pytest.fixture(autouse=True)
def _pushed_harness(upstream, monkeypatch):
    monkeypatch.setattr(showcase, "UPSTREAM", upstream.url)
    monkeypatch.setattr(showcase, "REPO", upstream.repo)
    monkeypatch.setitem(HARNESS, "commit", upstream.base)


def _environment(host: str = "cn123", node: str = NODE, version: str | None = None) -> dict:
    bngsim = dict(BNGSIM.fingerprint)
    if version:
        bngsim["version"] = version
    return {
        "bngsim": bngsim,
        "bionetgen": {"version": "2.9.3",
                      "bngpath": str(Path.home() / "x/BioNetGen-2.9.3")},
        "roadrunner": {"version": "2.11.0"},
        "copasi": {"version": "4.48.311"},
        "amici": {"version": "1.3.0"},
        "harness": {"bench": "0.1.0"},
        "harness_source": {"commit": HARNESS["commit"], "dirty": False},
        "host": {"hostname": host, "slurm_job_id": "4242", "cpu_model": "Some CPU",
                 "machine": "x86_64", "system": "Linux"},
        "node_type": node,
    }


# Each row's seconds over the conditions at a point: the forward rows grow with N_p, the
# adjoint does not. AMICI's adjoint (20 s) is cheaper than BNGsim's staggered row
# (0.5 N_p s) from N_p = 40 on and than AMICI's forward row (0.4 N_p s) from 50 on.
def _row_seconds(row: str, n_p: int) -> float:
    return {"bngsim_gradient": 0.5 * n_p, "bngsim_simultaneous_gradient": 0.6 * n_p,
            "amici_gradient": 0.4 * n_p, "amici_adjoint": 20.0}[row]


def _point(job) -> dict:
    n_p = sens_np.n_p_of(job.setting)
    once = sens_np.timed_once(n_p)
    rounds = 1 if once else 5
    summed = {row: {"seconds": _row_seconds(row, n_p), "rounds": rounds,
                    "ci_low": None if once else 0.9 * _row_seconds(row, n_p),
                    "ci_high": None if once else 1.1 * _row_seconds(row, n_p)}
              for row in sens_np.ROWS}
    return {"sweep": {
        "arm": sens_np.ARM, "n_p": n_p, "timing": "once" if once else "rounds",
        "conditions": CONDITIONS, "of_conditions": OF_CONDITIONS,
        "sum_of_condition_medians": summed,
        "whole_problem_seconds": {row: s["seconds"] * OF_CONDITIONS / len(CONDITIONS)
                                  for row, s in summed.items()},
        "agreement": {row: {"max_rel_difference": 1e-8 * (i + 1)}
                      for i, row in enumerate(sens_np.ROWS[1:])},
    }}


# A sharded group g of a core count C: each condition takes 100/C + 0.01 g seconds, so
# the last group is the slowest, and 50 core-seconds; AMICI's adjoint takes 10 + g
# seconds over the two conditions (half each), 10 core-seconds; the agreement is 1e-9 g.
def _wall(cores: int, group: int) -> float:
    return 100.0 / cores + 0.01 * group


def _group(job) -> dict:
    n_p, cores, group, groups = sens_np_shard.parse_setting(job.setting)
    w = _wall(cores, group)
    adj = 10.0 + group
    every = SKIPPED + MEASURED
    return {"sweep": {
        "arm": sens_np.ARM, "sharded": True, "n_p": n_p, "timing": "rounds",
        "conditions": CONDITIONS, "of_conditions": OF_CONDITIONS,
        "shards": {"cores": cores, "group": group, "groups": groups,
                   "all_sizes": sens_np_shard.layout(n_p, cores)},
        "rounds_skipped": SKIPPED,
        "per_condition_seconds": {
            sens_np_shard.ROW: [[w, w]] * every,
            sens_np_shard.ADJOINT: [[adj / 2, adj / 2]] * every},
        "per_condition_core_seconds": {
            sens_np_shard.ROW: [[50.0, 50.0]] * every,
            sens_np_shard.ADJOINT: [[5.0, 5.0]] * every},
        "sum_of_condition_medians": {
            sens_np_shard.ROW: {"seconds": 2 * w},
            sens_np_shard.ADJOINT: {"seconds": adj, "ci_low": adj - 1, "ci_high": adj + 1}},
        "core_seconds": {sens_np_shard.ADJOINT: {"seconds": 10.0}},
        "agreement": {sens_np_shard.ADJOINT: {"max_rel_difference": 1e-9 * group}},
    }}


def _record(job, *, host: str = "cn123", node: str = NODE, version: str | None = None,
            outcome: str = "PASS", amici: str | None = None) -> dict:
    """A record of ``job`` as a run would write it; ``version`` and ``amici`` run it
    with another BNGsim build and another AMICI than this checkout's."""
    fps = FPS if version is None else {
        k: {**v, "bngsim": {**BNGSIM.fingerprint, "version": version}}
        for k, v in FPS.items()}
    fp = fps[job.kind] if job.kind == CORRECTNESS else {**fps[TIMING], "node_type": node}
    ran = job
    if amici is not None:
        versions = {**job.definition[showcase.VERSIONS], "amici": amici}
        ran = dataclasses.replace(job, definition={**job.definition,
                                                   showcase.VERSIONS: versions})
    rec = {"job_id": job.id, "problem": job.problem, "kind": job.kind, "outcome": outcome,
           "key": freshness_key(ran, fp), "key_parts": key_parts(ran, fp),
           "environment": _environment(host, node, version)}
    if amici is not None:
        rec["environment"]["amici"] = {"version": amici}
    if job.kind == CORRECTNESS:
        rec["measurements"] = {"network": {"species": 1396}}
    elif sens_np_shard.is_shard_setting(job.setting):
        rec["measurements"] = _group(job)
    else:
        rec["measurements"] = _point(job)
    return rec


def _problems_and_jobs():
    problems = specs.load_all(REPO / "problems")
    return problems, jobs_mod.jobs_for(problems)


def _study(problems, jobs):
    problem = next(p for p in problems if p.id == PROBLEM)
    return showcase_gradient.study_jobs(problem, jobs)


def _write_all(mine, results: Path, **kw) -> None:
    for job in mine:
        write_result(results, job, _record(job, **kw))


def _publish(tmp_path: Path) -> tuple[list, Path]:
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    _write_all(mine, tmp_path / "results")
    dest = showcase.publish(problems, jobs, PROBLEM, tmp_path / "results",
                            tmp_path / "showcases", root=tmp_path, now=NOW)
    return mine, dest


def _csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def test_the_study_is_the_correctness_job_the_six_points_and_the_81_sharded_jobs():
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    assert len(mine) == 88
    assert mine[0].kind == CORRECTNESS and mine[0].setting == "auto"
    assert sum(sens_np.is_sweep_setting(j.setting) for j in mine) == 6
    assert sum(sens_np_shard.is_shard_setting(j.setting) for j in mine) == 81
    # The problem's own auto timing job (the steady state) is not part of the study.
    assert not any(j.kind == TIMING and j.setting == "auto" for j in mine)
    problem = next(p for p in problems if p.id == PROBLEM)
    assert [s.name for s in showcase.studies_for(problem)] == [showcase_gradient.NAME]


def test_publishes_the_study_beside_published(tmp_path):
    mine, dest = _publish(tmp_path)
    assert dest == (tmp_path / "showcases" / PROBLEM / showcase_gradient.NAME
                    / BNGSIM.snapshot)
    manifest = json.loads((dest / "manifest.json").read_text())
    assert manifest["kind"] == "showcase"
    assert manifest["problem"]["id"] == PROBLEM
    assert manifest["study"]["name"] == showcase_gradient.NAME
    assert manifest["published"] == "2026-12-20T12:00:00Z"
    assert manifest["bngsim"] == {"version": BNGSIM.version,
                                  "build_commit": BNGSIM.build_commit}
    assert manifest["engines"]["amici"] == ["1.3.0"]
    assert manifest["node_type"] == NODE
    assert manifest["host"] == {"cpu_model": "Some CPU", "machine": "x86_64",
                                "system": "Linux"}
    assert len(manifest["jobs"]) == 88
    assert manifest["jobs"][0]["kind"] == CORRECTNESS
    assert manifest["protocol"]["points"] == [10, 30, 100, 300, 1000, 4088]
    assert manifest["protocol"]["output_times"] == 21
    assert manifest["tables"] == ["cores.csv", "gradient_cost.csv"]
    assert set(manifest["records"]) == {f"jobs/{j.id}.json" for j in mine}
    for name, meta in manifest["records"].items():
        assert _sha256(dest / name) == meta["sha256"]
    # The records are scrubbed of where they ran.
    rec = json.loads((dest / f"jobs/{mine[5].id}.json").read_text())
    assert "hostname" not in rec["environment"]["host"]
    assert "bngpath" not in rec["environment"]["bionetgen"]
    for name in ("README.md", "gradient_cost.csv", "cores.csv", "gradient-cost.svg",
                 "cores.svg"):
        assert (dest / name).is_file(), name
    assert (dest / "cores.svg").read_text().startswith("<?xml")
    # Nothing lands in published/.
    assert not (tmp_path / "published").exists()


def test_the_cost_table_holds_each_row_of_each_point(tmp_path):
    _, dest = _publish(tmp_path)
    rows = _csv(dest / "gradient_cost.csv")
    assert len(rows) == 6 * 4
    assert [int(r["n_p"]) for r in rows[::4]] == [10, 30, 100, 300, 1000, 4088]
    by = {(int(r["n_p"]), r["row"]): r for r in rows}
    r = by[(100, "bngsim_gradient")]
    assert (float(r["seconds"]), float(r["ci_low_s"]), float(r["ci_high_s"])) == (
        pytest.approx(50.0), pytest.approx(45.0), pytest.approx(55.0))
    assert (r["timing"], r["rounds"], r["conditions"], r["of_conditions"]) == (
        "rounds", "5", "2", "9169")
    assert float(r["whole_problem_s"]) == pytest.approx(50.0 * 9169 / 2)
    assert r["agreement"] == ""  # the row the others are compared with
    assert float(by[(100, "amici_adjoint")]["agreement"]) == pytest.approx(3e-8)
    once = by[(4088, "amici_gradient")]
    assert (once["timing"], once["rounds"], once["ci_low_s"]) == ("once", "1", "")


def test_the_cores_table_combines_each_core_counts_groups(tmp_path):
    _, dest = _publish(tmp_path)
    rows = _csv(dest / "cores.csv")
    assert [int(r["cores"]) for r in rows] == [2, 4, 8, 16, 32, 64, 128, 256, 512, 1024]
    assert [int(r["groups"]) for r in rows] == [1, 1, 1, 1, 2, 3, 5, 10, 19, 38]
    r = next(r for r in rows if r["cores"] == "32")
    # Two groups: in each round and condition the slower, group 2 (3.145 s); summed
    # over the two conditions, 6.29 s. Core-seconds: 50 a condition a group, 200.
    assert float(r["sharded_s"]) == pytest.approx(2 * (100 / 32 + 0.02))
    assert float(r["sharded_core_s"]) == pytest.approx(200.0)
    assert (r["parameters_min"], r["parameters_max"], r["rounds"]) == ("127", "128", "3")
    # The point course-np=4088's staggered row is the 1-core time: 0.5 x 4088 s.
    assert float(r["one_core_s"]) == pytest.approx(2044.0)
    assert float(r["speedup_vs_one_core"]) == pytest.approx(2044.0 / 6.29)
    # The adjoint: the groups' 11 and 12 s, their median and range.
    assert (float(r["adjoint_s"]), float(r["adjoint_min_s"]), float(r["adjoint_max_s"])) \
        == (11.5, 11.0, 12.0)
    assert float(r["sharded_over_adjoint"]) == pytest.approx(6.29 / 11.5)
    assert float(r["agreement"]) == pytest.approx(2e-9)
    # With the conditions in parallel too: 64 cores, a round's time its slowest
    # condition's (3.145 s); the adjoint on 2 cores, the median of 5.5 and 6 s.
    assert (r["parallel_cores"], r["parallel_adjoint_cores"]) == ("64", "2")
    assert float(r["parallel_sharded_s"]) == pytest.approx(3.145)
    assert float(r["parallel_adjoint_s"]) == pytest.approx(5.75)
    assert r["not_combined"] == ""


def test_the_readme_reports_the_crossovers_and_both_tables(tmp_path):
    _, dest = _publish(tmp_path)
    text = (dest / "README.md").read_text()
    assert text.startswith(f"# {showcase_gradient.TITLE}\n")
    assert "Fröhlich et al. (2018)" in text
    assert "1,396 species and 2,686 reactions" in text
    assert "bngsim " + BNGSIM.version in text and "AMICI 1.3.0" in text
    assert "Some CPU @ 2.10GHz, x86_64, Linux" in text
    assert "had the outcome PASS" in text
    # 20 s against 0.5 N_p s crosses at N_p = 40, and against 0.4 N_p s at 50, both
    # between the measured points 30 and 100.
    assert ("AMICI's adjoint method was faster than BNGsim's forward method (staggered) "
            "from about N<sub>p</sub> = 40 on, and faster than AMICI's forward method from "
            "about N<sub>p</sub> = 50 on. We interpolated these values between the measured "
            "points 30 and 100 on logarithmic scales.") in text
    assert ("We compared each gradient with that of BNGsim's forward method (staggered). "
            "The largest difference") in text
    assert ("in Table 1. That time is from one run of each condition, while the times on "
            "more cores are medians of rounds, so the speedup over 1 core compares one run "
            "with medians.") in text
    assert "| 2 | 1 | 2,044 | 100.0 | 20.4× |" in text
    assert "[Fröhlich et al. (2018)](https://doi.org/10.1016/j.cels.2018.10.013)" in text
    assert "## Cost against the number of parameters" in text
    assert "## Splitting the parameters over many cores" in text
    assert "| 4,088 | 2,044 | 2,453 | 1,635 | 20.00 | 3.0e-08 | 1 |" in text
    # On 1,024 cores: 38 groups, each condition 100/1024 + 0.38 s.
    top = 2 * (100 / 1024 + 0.38)
    assert f"On 1,024 cores, BNGsim took {top:.4g} s" in text
    assert "![" in text and "(gradient-cost.svg)" in text and "(cores.svg)" in text
    assert "## Files" in text


def _slow_down(dest: Path, cores: int, group: int, factor: float) -> None:
    """Make one group's node slower in a published snapshot, in every round."""
    (path,) = [p for p in (dest / "jobs").rglob("*.json")
               if f"-cores={cores}-group={group}of" in str(p)]
    rec = json.loads(path.read_text())
    per = rec["measurements"]["sweep"]["per_condition_seconds"]
    per[sens_np_shard.ROW] = [[s * factor for s in r] for r in per[sens_np_shard.ROW]]
    path.write_text(json.dumps(rec))


def _cores_row(files: dict[Path, str], dest: Path, cores: int) -> dict[str, str]:
    rows = csv.DictReader(files[dest / "cores.csv"].splitlines())
    return next(r for r in rows if r["cores"] == str(cores))


def test_the_page_names_a_slow_node_and_gives_the_others_time(tmp_path):
    # The time on several nodes is the slowest node's: in the study of bngsim 0.20.0 one
    # node of 5 took 1.33 times the median and made 128 cores look out of line.
    _, dest = _publish(tmp_path)
    before = showcase.snapshot_files(dest)
    assert _cores_row(before, dest, 128)["slow_groups"] == ""
    assert "On 128 cores" not in before[dest / "README.md"]
    _slow_down(dest, 128, 1, 1.5)
    files = showcase.snapshot_files(dest)
    r = _cores_row(files, dest, 128)
    # Group g takes 2 (100/128 + 0.01 g) s: 1.5825 s for group 1, now 2.37375 s, and
    # 1.6025 to 1.6625 s for groups 2 to 5, whose slowest is their time combined.
    assert r["slow_groups"] == "1"
    assert float(r["sharded_s"]) == pytest.approx(2.37375)
    assert (float(r["others_min_s"]), float(r["others_max_s"]), float(r["others_s"])) == (
        pytest.approx(1.6025), pytest.approx(1.6625), pytest.approx(1.6625))
    assert ("On 128 cores, one of the 5 nodes (group 1) took more than 1.2 times as long as "
            "the median node, which makes that time high. The other nodes took ") \
        in files[dest / "README.md"]
    # 2,044 s on 1 core over 1.6625 s.
    assert "s combined in the same way (1,229× over 1 core)." in files[dest / "README.md"]


def test_a_slow_node_is_named_only_where_the_others_show_it(tmp_path):
    _, dest = _publish(tmp_path)
    _slow_down(dest, 32, 2, 3.0)  # of two nodes, either may be the odd one
    _slow_down(dest, 64, 3, 1.15)  # within 1.2 times the median
    files = showcase.snapshot_files(dest)
    for cores in (32, 64):
        assert _cores_row(files, dest, cores)["slow_groups"] == ""
        assert f"On {cores} cores" not in files[dest / "README.md"]
    # Several are named together: on 512 cores group g takes 2 (100/512 + 0.01 g) s, past
    # 1.2 times the median (group 10's) from group 16 on.
    assert _cores_row(files, dest, 512)["slow_groups"] == "16 17 18 19"
    assert "On 512 cores, 4 of the 19 nodes (groups 16, 17, 18 and 19) took more than" \
        in files[dest / "README.md"]


@pytest.mark.parametrize(("usable", "noted"), [(None, False), ([1], True),
                                               ([1, 28], True), ([28], False)])
def test_the_readme_says_what_usable_cpus_counts_in_records_read_after_the_pin(
        tmp_path, usable, noted):
    # Records made before the worker noted its CPUs before the pin give usable_cpus 1
    # (the pinned CPU); the page says so, and where a sharded job's CPUs are, also
    # when later records (28) are beside them. Hosts that count more CPUs, or none,
    # are not such records.
    _, dest = _publish(tmp_path)
    manifest = json.loads((dest / "manifest.json").read_text())
    host = {k: v for k, v in manifest["host"].items() if k != "usable_cpus"}
    manifest["hosts"] = ([host] if usable is None
                         else [{**host, "usable_cpus": n} for n in usable])
    (dest / "manifest.json").write_text(json.dumps(manifest))
    text = showcase.snapshot_files(dest)[dest / "README.md"]
    note = ("A record that gives `environment.host.usable_cpus` as 1 may have been made "
            "before the harness read it ahead of the pin: there it was read after the "
            "job's worker had pinned itself to one CPU (`pinned_cpu`)")
    assert (note in text) is noted
    assert ("`measurements.sweep.shards.cpus_available`" in text) is noted


def test_the_showcases_index_lists_the_study(tmp_path):
    _, dest = _publish(tmp_path)
    out = tmp_path / "showcases"
    idx = json.loads((out / "index.json").read_text())
    [entry] = idx["showcases"]
    assert entry["snapshot"] == f"{PROBLEM}/{showcase_gradient.NAME}/{BNGSIM.snapshot}"
    assert entry["model"] == "Fröhlich 2018"
    text = (out / "README.md").read_text()
    assert text.startswith("# Showcase demonstrations\n")
    assert f"[Fröhlich 2018]({entry['readme']})" in text
    assert "../published/README.md" in text


def test_the_generated_files_match_and_the_index_command_restores_them(tmp_path, capsys):
    _, dest = _publish(tmp_path)
    out = tmp_path / "showcases"
    assert showcase.differing(showcase.generated(out)) == []
    (dest / "README.md").write_text("edited by hand\n")
    (dest / "cores.csv").unlink()
    assert cli.main(["showcase", "index", "--out", str(out)]) == 0
    assert showcase.differing(showcase.generated(out)) == []
    assert "wrote" in capsys.readouterr().out


def test_a_new_build_replaces_the_old_snapshot(tmp_path):
    _, dest = _publish(tmp_path)
    old = dest.parent / "bngsim-0.0.1-000000000000"
    old.mkdir()
    (old / "manifest.json").write_text("{}")
    _publish(tmp_path)
    assert not old.exists()


def test_a_missing_result_is_refused(tmp_path):
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    _write_all(mine, tmp_path / "results")
    (tmp_path / "results" / f"{mine[7].id}.json").unlink()
    with pytest.raises(PublishError, match="no result") as err:
        showcase.publish(problems, jobs, PROBLEM, tmp_path / "results",
                         tmp_path / "showcases", root=tmp_path, now=NOW)
    assert mine[7].id in str(err.value)
    assert not (tmp_path / "showcases").exists()


def test_a_study_keeps_the_environment_it_was_run_in(tmp_path):
    # A demonstration is run once: another BNGsim build and another AMICI than this
    # checkout's publish, and the page names them.
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    _write_all(mine, tmp_path / "results", version="0.19.0", amici="1.2.0")
    dest = showcase.publish(problems, jobs, PROBLEM, tmp_path / "results",
                            tmp_path / "showcases", root=tmp_path, now=NOW)
    assert dest.name.startswith("bngsim-0.19.0-")
    manifest = json.loads((dest / "manifest.json").read_text())
    assert manifest["bngsim"]["version"] == "0.19.0"
    assert "1.2.0" in json.dumps(manifest["engines"])
    assert "AMICI 1.2.0" in (dest / "README.md").read_text()


def test_a_record_of_another_definition_of_its_job_is_refused(tmp_path):
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    _write_all(mine, tmp_path / "results")
    point = next(j for j in mine if j.setting.endswith("course-np=4088"))
    # Run with another output-time grid: its own key is consistent, but not the job's.
    rec = _record(point)
    rec["key_parts"]["job"]["definition"]["times"]["per_decade"] = 3
    rec["key"] = digest(rec["key_parts"])
    write_result(tmp_path / "results", point, rec)
    # A record whose key does not match how it says it was run.
    group = next(j for j in mine if j.setting.endswith("cores=64-group=2of3"))
    broken = _record(group)
    broken["key"] = "0" * 64
    write_result(tmp_path / "results", group, broken)
    with pytest.raises(PublishError, match="another definition of the job") as err:
        showcase.publish(problems, jobs, PROBLEM, tmp_path / "results",
                         tmp_path / "showcases", root=tmp_path, now=NOW)
    assert point.id in str(err.value) and group.id in str(err.value)
    assert not (tmp_path / "showcases").exists()


def test_results_from_two_versions_of_amici_are_refused(tmp_path):
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    _write_all(mine, tmp_path / "results", amici="1.2.0")
    write_result(tmp_path / "results", mine[-1], _record(mine[-1], amici="1.3.0"))
    with pytest.raises(PublishError, match="more than one version of amici"):
        showcase.publish(problems, jobs, PROBLEM, tmp_path / "results",
                         tmp_path / "showcases", root=tmp_path, now=NOW)


def test_timings_from_two_node_types_are_refused(tmp_path):
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    _write_all(mine, tmp_path / "results")
    write_result(tmp_path / "results", mine[-1], _record(mine[-1], node=OTHER_NODE))
    with pytest.raises(PublishError, match="more than one node type"):
        showcase.publish(problems, jobs, PROBLEM, tmp_path / "results",
                         tmp_path / "showcases", root=tmp_path, now=NOW)


def test_a_correctness_result_that_blocks_the_timings_is_refused(tmp_path):
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    _write_all(mine, tmp_path / "results")
    write_result(tmp_path / "results", mine[0], _record(mine[0], outcome="DIFF"))
    with pytest.raises(PublishError, match="correctness DIFF"):
        showcase.publish(problems, jobs, PROBLEM, tmp_path / "results",
                         tmp_path / "showcases", root=tmp_path, now=NOW)


def test_results_from_two_bngsim_builds_are_refused(tmp_path):
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    _write_all(mine, tmp_path / "results")
    write_result(tmp_path / "results", mine[-1], _record(mine[-1], version="9.9.9"))
    with pytest.raises(PublishError, match="2 BNGsim builds"):
        showcase.publish(problems, jobs, PROBLEM, tmp_path / "results",
                         tmp_path / "showcases", root=tmp_path, now=NOW)


def test_a_host_name_that_survives_the_scrub_refuses_publishing(tmp_path):
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    _write_all(mine, tmp_path / "results")
    rec = _record(mine[4])
    rec["bngsim_simultaneous_gradient_error"] = "worker on cn123 died"
    write_result(tmp_path / "results", mine[4], rec)
    with pytest.raises(PublishError, match="cn123"):
        showcase.publish(problems, jobs, PROBLEM, tmp_path / "results",
                         tmp_path / "showcases", root=tmp_path, now=NOW)


def test_a_failed_timing_is_refused_and_writes_nothing(tmp_path):
    # A study is measured once: a failed group or point is run again, not published.
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    _write_all(mine, tmp_path / "results")
    group = next(j for j in mine if j.setting.endswith("cores=64-group=2of3"))
    point = next(j for j in mine if j.setting.endswith("course-np=4088"))
    for job, outcome in ((group, "NOT_REPRODUCIBLE"), (point, "TIMEOUT")):
        write_result(tmp_path / "results", job, _record(job, outcome=outcome))
    with pytest.raises(PublishError, match="did not pass") as exc:
        showcase.publish(problems, jobs, PROBLEM, tmp_path / "results",
                         tmp_path / "showcases", root=tmp_path, now=NOW)
    assert f"{group.id}: NOT_REPRODUCIBLE" in str(exc.value)
    assert f"{point.id}: TIMEOUT" in str(exc.value)
    assert not (tmp_path / "showcases").exists()


def test_an_error_while_making_the_page_leaves_no_partial_snapshot(tmp_path, monkeypatch):
    problems, jobs = _problems_and_jobs()
    _write_all(_study(problems, jobs), tmp_path / "results")
    dest = showcase.publish(problems, jobs, PROBLEM, tmp_path / "results",
                            tmp_path / "showcases", root=tmp_path, now=NOW)
    before = {p: p.read_bytes() for p in sorted(dest.rglob("*")) if p.is_file()}

    def broken(*_args, **_kw):
        raise ValueError("no figure")

    monkeypatch.setattr(plots, "cores_figure", broken)
    with pytest.raises(ValueError, match="no figure"):
        showcase.publish(problems, jobs, PROBLEM, tmp_path / "results",
                         tmp_path / "showcases", root=tmp_path, now=NOW)
    assert {p: p.read_bytes() for p in sorted(dest.rglob("*")) if p.is_file()} == before


def test_a_failed_group_leaves_its_core_count_uncombined(tmp_path):
    # Publishing refuses it, but the tables still say why a core count has no numbers.
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    group = next(j for j in mine if j.setting.endswith("cores=64-group=2of3"))
    records = {j.id: _record(j) for j in mine}
    records[group.id] = _record(group, outcome="NOT_REPRODUCIBLE")
    entries = showcase._job_entries(mine, records)
    cost = showcase_gradient.cost_rows(entries, records)
    rows = showcase_gradient.cores_rows(entries, records, cost)
    row = next(r for r in rows if r["cores"] == 64)
    assert row["not_combined"] == "group 2 of 3: NOT_REPRODUCIBLE"
    assert row.get("sharded_s") is None


def test_a_problem_without_a_study_is_refused():
    problems, jobs = _problems_and_jobs()
    with pytest.raises(PublishError, match="not a showcase"):
        showcase.choose(problems, "kinetic_proofreading_hlavacek2001")
    with pytest.raises(PublishError, match="no problem"):
        showcase.choose(problems, "no_such_problem")
    ksr1 = next(p for p in problems if p.showcase and p.id != PROBLEM)
    with pytest.raises(PublishError, match="defines no showcase study"):
        showcase.choose(problems, ksr1.id)
    with pytest.raises(PublishError, match="no showcase study is named"):
        showcase.choose(problems, PROBLEM, "fit")


def test_the_publish_command_reports_a_refusal(tmp_path, capsys):
    assert cli.main(["showcase", "publish", "no_such_problem",
                     "--results", str(tmp_path / "results"),
                     "--out", str(tmp_path / "showcases")]) == 1
    assert "no problem has the id" in capsys.readouterr().err


def test_the_results_page_points_to_the_showcases(tmp_path):
    _publish(tmp_path)
    entries = showcase.index(tmp_path / "showcases")
    idx = {"suites": [], "bngsim_release": {}, "showcases": entries}
    text = pages_text(idx)
    assert "## Showcases" in text
    assert (f"[Fröhlich 2018: {showcase_gradient.TITLE}](../showcases/{entries[0]['readme']})"
            in text)
    assert "## Showcases" not in pages_text({**idx, "showcases": []})


def test_the_results_page_index_lists_the_showcases_beside_published(tmp_path):
    _publish(tmp_path)
    problems, jobs = _problems_and_jobs()
    published = tmp_path / "published"
    published.mkdir()
    idx = summary.index(published, problems, jobs, release=None, root=REPO)
    assert [e["problem"] for e in idx["showcases"]] == [PROBLEM]


def test_every_committed_showcase_file_is_what_the_committed_records_generate():
    """The guard, as for published/: a change to the code or a snapshot that changes a
    generated showcase file fails here until `bench showcase index` is run."""
    stale = [str(p.relative_to(REPO))
             for p in showcase.differing(showcase.generated(REPO / showcase.DIR))]
    assert not stale, ("these generated files do not match the committed data; run "
                       "`pixi run bench showcase index` and commit them: " + ", ".join(stale))


def _cost(seconds: dict[str, list[float]], n_ps=(10, 100, 1000)) -> list[dict[str, str]]:
    return [{"n_p": str(n), "row": row, "outcome": "PASS", "seconds": str(values[i])}
            for i, n in enumerate(n_ps) for row, values in seconds.items()]


def test_the_crossover_sentences_say_when_there_is_none_in_range():
    always = _cost({"amici_adjoint": [1, 1, 1], "bngsim_gradient": [2, 20, 200],
                    "amici_gradient": [5, 50, 500]})
    assert showcase_gradient._crossover_sentences(always) == [
        "AMICI's adjoint method was faster than BNGsim's forward method (staggered) at "
        "every number of parameters we measured.",
        "AMICI's adjoint method was faster than AMICI's forward method at every number "
        "of parameters we measured."]
    never = _cost({"amici_adjoint": [900, 900, 900], "bngsim_gradient": [2, 20, 200],
                   "amici_gradient": [1, 10, 100]})
    assert showcase_gradient._crossover_sentences(never)[0] == (
        "AMICI's adjoint method was not faster than BNGsim's forward method (staggered) "
        "at any number of parameters we measured (up to 1,000).")
    # One crossing between 10 and 100, the other between 100 and 1,000.
    mixed = _cost({"amici_adjoint": [50, 50, 50], "bngsim_gradient": [10, 100, 1000],
                   "amici_gradient": [1, 10, 100]})
    assert showcase_gradient._crossover_sentences(mixed) == [
        "AMICI's adjoint method was faster than BNGsim's forward method (staggered) from "
        "about N<sub>p</sub> = 50 on, and faster than AMICI's forward method from about "
        "N<sub>p</sub> = 500 on. We interpolated these values on logarithmic scales, between "
        "the measured points 10 and 100 for the first and between 100 and 1,000 for the "
        "second."]


def test_a_row_a_point_dropped_keeps_its_error_and_no_numbers(tmp_path):
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    _write_all(mine, tmp_path / "results")
    point = next(j for j in mine if j.setting == "course-np=30")
    rec = _record(point)
    sweep = rec["measurements"]["sweep"]
    for key in ("sum_of_condition_medians", "whole_problem_seconds", "agreement"):
        sweep[key].pop("amici_adjoint")
    rec["amici_adjoint_error"] = "RuntimeError: AMICI_TOO_MUCH_WORK"
    write_result(tmp_path / "results", point, rec)
    dest = showcase.publish(problems, jobs, PROBLEM, tmp_path / "results",
                            tmp_path / "showcases", root=tmp_path, now=NOW)
    by = {r["row"]: r for r in _csv(dest / "gradient_cost.csv") if r["n_p"] == "30"}
    assert by["amici_adjoint"]["error"] == "RuntimeError: AMICI_TOO_MUCH_WORK"
    assert by["amici_adjoint"]["seconds"] == ""
    assert by["bngsim_gradient"]["error"] == "" and by["bngsim_gradient"]["seconds"] == "15.0"
    text = (dest / "README.md").read_text()
    assert ("At N<sub>p</sub> = 30, AMICI's adjoint method did not run: "
            "`RuntimeError: AMICI_TOO_MUCH_WORK`.") in text
    assert "| 30 | 15.00 | 18.00 | 12.00 |  | 2.0e-08 | 5 |" in text


def test_the_crossover_sentences_claim_only_what_every_point_shows():
    # Faster at the first point only: not "at every number", and not "from ... on".
    first = _cost({"amici_adjoint": [1, 50, 5000], "bngsim_gradient": [2, 20, 200]})
    assert showcase_gradient._crossover_sentences(first) == [
        "AMICI's adjoint method was faster than BNGsim's forward method (staggered) at "
        "N<sub>p</sub> = 10, but not at the other numbers of parameters we measured."]
    # Faster at 10 and 1,000, slower at 100 between them.
    gap = _cost({"amici_adjoint": [1, 50, 50], "bngsim_gradient": [2, 20, 200]})
    assert showcase_gradient._crossover_sentences(gap) == [
        "AMICI's adjoint method was faster than BNGsim's forward method (staggered) at "
        "N<sub>p</sub> = 10 and 1,000, but not at the other numbers of parameters we "
        "measured."]
    # Faster at 100, slower again at 1,000: no crossover to interpolate.
    back = _cost({"amici_adjoint": [50, 5, 500], "bngsim_gradient": [10, 10, 10]})
    assert showcase_gradient._crossover_sentences(back) == [
        "AMICI's adjoint method was faster than BNGsim's forward method (staggered) at "
        "N<sub>p</sub> = 100, but not at the other numbers of parameters we measured."]


def _smaller_points(mine):
    return sorted((j for j in mine if sens_np.is_sweep_setting(j.setting)
                   and sens_np.n_p_of(j.setting) != 4088),
                  key=lambda j: sens_np.n_p_of(j.setting))


def test_the_smaller_points_are_optional(tmp_path, capsys):
    # The correctness job, the 4,088 point (the cores table's 1-core time) and the
    # sharded jobs are enough: the page is about the one point and the cores.
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    smaller = _smaller_points(mine)
    assert [sens_np.n_p_of(j.setting) for j in smaller] == [10, 30, 100, 300, 1000]
    for job in mine:
        if job not in smaller:
            write_result(tmp_path / "results", job, _record(job))
    assert cli.main(["showcase", "publish", PROBLEM, "--results", str(tmp_path / "results"),
                     "--out", str(tmp_path / "showcases"), "--root", str(tmp_path),
                     "--remote", showcase.UPSTREAM, "--repo", str(showcase.REPO)]) == 0
    err = capsys.readouterr().err
    assert f"left out (optional): {smaller[0].id}: no result" in err
    dest = showcase.snapshots(tmp_path / "showcases")[0]
    manifest = json.loads((dest / "manifest.json").read_text())
    assert len(manifest["jobs"]) == len(mine) - 5 == 83
    assert sorted(e["job_id"] for e in manifest["left_out"]) == sorted(j.id for j in smaller)
    assert {e["reason"] for e in manifest["left_out"]} == {"no result"}
    assert not (dest / "gradient-cost.svg").exists() and (dest / "cores.svg").exists()
    text = (dest / "README.md").read_text()
    assert "## Cost of the gradient\n" in text and "gradient-cost.svg" not in text
    assert ("This snapshot leaves out the study's points at N<sub>p</sub> = 10, 30, 100, "
            "300 and 1,000 ([manifest.json](manifest.json) says why).") in text
    assert ("At N<sub>p</sub> = 4,088, AMICI's adjoint method was faster than BNGsim's "
            "forward method (staggered) and AMICI's forward method.") in text
    assert "We computed the gradient with respect to all 4,088 parameters" in text
    assert "| 1 | 1 | 4,088 | 2,044 |" in text
    assert [int(r["n_p"]) for r in _csv(dest / "gradient_cost.csv")] == [4088] * 4
    assert showcase.differing(showcase.generated(tmp_path / "showcases")) == []


def test_an_optional_point_of_another_run_is_left_out(tmp_path):
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    _write_all(mine, tmp_path / "results")
    p10, p30, p100, p300, p1000 = _smaller_points(mine)
    for job, rec in ((p10, _record(p10, node=OTHER_NODE)),
                     (p30, _record(p30, version="0.19.0")),
                     (p100, _record(p100, amici="1.2.0")),
                     (p300, _record(p300, outcome="TIMEOUT"))):
        write_result(tmp_path / "results", job, rec)
    dest = showcase.publish(problems, jobs, PROBLEM, tmp_path / "results",
                            tmp_path / "showcases", root=tmp_path, now=NOW)
    manifest = json.loads((dest / "manifest.json").read_text())
    assert {e["job_id"]: e["reason"] for e in manifest["left_out"]} == {
        p10.id: "another node type", p30.id: "another BNGsim build (0.19.0)",
        p100.id: "another version of amici", p300.id: "TIMEOUT"}
    kept = {e["job_id"] for e in manifest["jobs"]}
    assert p1000.id in kept and not kept & {p10.id, p30.id, p100.id, p300.id}
    assert not any(p.id in f for f in manifest["records"] for p in (p10, p30, p100, p300))
    # Two points left: the cost against N_p, with its figure.
    text = (dest / "README.md").read_text()
    assert "## Cost against the number of parameters" in text
    assert (dest / "gradient-cost.svg").exists()
    assert "leaves out the study's points at N<sub>p</sub> = 10, 30, 100 and 300" in text


def test_a_job_the_study_needs_is_not_optional(tmp_path):
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    problem = next(p for p in problems if p.id == PROBLEM)
    needed = [j for j in mine if not showcase_gradient.optional(problem, j)]
    assert len(needed) == 83
    for job in mine:
        if job.id != needed[-1].id:
            write_result(tmp_path / "results", job, _record(job))
    with pytest.raises(PublishError, match="not complete"):
        showcase.publish(problems, jobs, PROBLEM, tmp_path / "results",
                         tmp_path / "showcases", root=tmp_path, now=NOW)


# --------------------------------------------------------------------------- #
# Where the records were made: the checkouts (--made-in), the harness commits
# (on a branch or tag of the repository) and the README's environment paragraph.
def _with_source(job, **source) -> dict:
    rec = _record(job)
    rec["environment"]["harness_source"] = source
    return rec


def _refused(tmp_path, match: str, **kw):
    problems, jobs = _problems_and_jobs()
    with pytest.raises(PublishError, match=match) as exc:
        showcase.publish(problems, jobs, PROBLEM, tmp_path / "results",
                         tmp_path / "showcases", root=tmp_path, now=NOW, **kw)
    assert not (tmp_path / "showcases").exists()
    return str(exc.value)


def _publishes(tmp_path, **kw) -> Path:
    problems, jobs = _problems_and_jobs()
    return showcase.publish(problems, jobs, PROBLEM, tmp_path / "results",
                            tmp_path / "showcases", root=tmp_path, now=NOW, **kw)


def test_made_in_names_another_checkout_the_records_were_made_in(tmp_path):
    # Two sibling checkouts whose names extend one another, as a cluster's worktrees
    # are named. Until the longer one is named, a path under it reads ${CHECKOUT}-c4/...,
    # not ./... as if it were under the shorter one; named, it reads ./... too.
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    _write_all(mine, tmp_path / "results")
    shared = Path("/projects/shared/bench/bngsim-benchmarks")
    sibling = Path(f"{shared}-c4")
    rec = _record(mine[0])
    rec["environment"]["nfsim"] = {"path": f"{sibling}/.cache/bin/NFsim"}
    write_result(tmp_path / "results", mine[0], rec)

    def published(made_in):
        dest = _publishes(tmp_path, made_in=made_in)
        assert not [p for p in dest.rglob("*") if p.is_file()
                    and b"/projects/shared" in p.read_bytes()]
        rec = json.loads((dest / f"jobs/{mine[0].id}.json").read_text())
        return rec["environment"]["nfsim"]["path"]

    assert published([shared]) == "${CHECKOUT}-c4/.cache/bin/NFsim"
    assert published([shared, sibling]) == "./.cache/bin/NFsim"


def test_the_made_in_option_is_repeatable(tmp_path):
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    _write_all(mine, tmp_path / "results")
    user = getpass.getuser()
    one, two = Path(f"/scratch/{user}/one"), Path(f"/scratch/{user}/two")
    for job, where in ((mine[0], one), (mine[1], two)):
        rec = _record(job)
        rec["environment"]["rulemonkey"] = {"path": f"{where}/bin/RM"}
        write_result(tmp_path / "results", job, rec)
    assert cli.main(["showcase", "publish", PROBLEM, "--results", str(tmp_path / "results"),
                     "--out", str(tmp_path / "showcases"), "--root", str(tmp_path),
                     "--made-in", str(one), "--made-in", str(two)]) == 0
    dest = showcase.snapshots(tmp_path / "showcases")[0]
    for job in mine[:2]:
        rec = json.loads((dest / f"jobs/{job.id}.json").read_text())
        assert rec["environment"]["rulemonkey"]["path"] == "./bin/RM"


def test_a_commit_on_a_branch_or_a_tag_of_the_repository_publishes(tmp_path, upstream):
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    _write_all(mine, tmp_path / "results")          # main's first commit: an ancestor
    write_result(tmp_path / "results", mine[1],      # main's tip
                 _with_source(mine[1], commit=upstream.tip, dirty=False))
    # A commit on no branch, under an annotated tag only.
    _git(upstream.repo, "checkout", "-q", "--detach", upstream.base)
    tagged = _commit(upstream.repo, "tagged")
    _git(upstream.repo, "tag", "-a", "-m", "t", "showcase/t", tagged)
    _git(upstream.repo, "push", "-q", "origin", "refs/tags/showcase/t")
    _git(upstream.repo, "checkout", "-q", "main")
    write_result(tmp_path / "results", mine[2], _with_source(mine[2], commit=tagged,
                                                             dirty=False))
    dest = _publishes(tmp_path)
    assert (dest / "manifest.json").exists()


def test_a_commit_only_under_a_pull_request_ref_is_refused(tmp_path, upstream):
    # A remote lists pull requests' heads too; those are not branches or tags.
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    _write_all(mine, tmp_path / "results")
    _git(upstream.repo, "checkout", "-q", "--detach", upstream.base)
    pr = _commit(upstream.repo, "pr")
    _git(upstream.repo, "push", "-q", "origin", f"{pr}:refs/pull/1/head")
    _git(upstream.repo, "checkout", "-q", "main")
    write_result(tmp_path / "results", mine[3], _with_source(mine[3], commit=pr, dirty=False))
    text = _refused(tmp_path, "on no branch or tag")
    assert pr[:12] in text and mine[3].id in text and upstream.url in text


def test_a_commit_only_in_the_publishing_checkout_is_refused(tmp_path, upstream):
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    _write_all(mine, tmp_path / "results")
    _git(upstream.repo, "checkout", "-q", "--detach", upstream.base)
    local = _commit(upstream.repo, "local")
    _git(upstream.repo, "checkout", "-q", "main")
    for job in mine[:2]:
        write_result(tmp_path / "results", job, _with_source(job, commit=local, dirty=False))
    text = _refused(tmp_path, "on no branch or tag")
    assert f"harness commit {local[:12]} (2 records, e.g. {mine[0].id})" in text
    assert "push each to a branch or tag there" in text


def test_a_commit_the_checkout_does_not_have_is_refused_without_an_error(tmp_path):
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    _write_all(mine, tmp_path / "results")
    write_result(tmp_path / "results", mine[0],
                 _with_source(mine[0], commit="a" * 40, dirty=False))
    _refused(tmp_path, "on no branch or tag")


def test_a_branch_the_checkout_has_not_fetched_is_named_with_how_to_fetch_it(
        tmp_path, upstream):
    # Another clone pushes a branch the publishing checkout has not fetched; a record
    # made at a commit behind its tip is on that branch, which can only be shown once
    # the checkout has it.
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    _write_all(mine, tmp_path / "results")
    other = tmp_path / "other"
    _git(tmp_path, "clone", "-q", upstream.url, str(other))
    _git(other, "checkout", "-q", "-b", "side")
    behind = _commit(other, "behind")
    _commit(other, "side-tip")
    _git(other, "push", "-q", "origin", "side")
    write_result(tmp_path / "results", mine[0],
                 _with_source(mine[0], commit=behind, dirty=False))
    text = _refused(tmp_path, "on no branch or tag")
    assert "1 of the 2 branch and tag tips" in text
    advice = f"git fetch --tags {upstream.url} '+refs/heads/*:refs/remotes/upstream-check/*'"
    assert advice in text
    subprocess.run(advice, shell=True, cwd=upstream.repo, check=True, capture_output=True,
                   env={**os.environ, **_GIT_ENV})
    assert (_publishes(tmp_path) / "manifest.json").exists()


@pytest.mark.parametrize("source", [
    {"commit": "HEAD", "dirty": False},
    {"commit": "main", "dirty": False},
    {"commit": "c4cdd27d", "dirty": False},
    {"commit": "a" * 41, "dirty": False},
    {"commit": "A" * 40, "dirty": False},
    {"dirty": False},
    {},
])
def test_a_record_that_names_no_full_harness_commit_is_refused(tmp_path, source):
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    _write_all(mine, tmp_path / "results")
    write_result(tmp_path / "results", mine[0], _with_source(mine[0], **source))
    text = _refused(tmp_path, "name no harness commit")
    assert mine[0].id in text


@pytest.mark.parametrize(("dirty", "why"), [
    (True, "made with uncommitted changes"),
    # null: git status could not be read when the job started, which says nothing of
    # changes; the refusal says so rather than that there were changes.
    (None, "do not say whether the harness had uncommitted changes"),
    ("missing", "do not say whether the harness had uncommitted changes"),
    ("false", "do not say whether the harness had uncommitted changes"),
])
def test_a_record_not_known_to_be_clean_is_refused(tmp_path, upstream, dirty, why):
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    _write_all(mine, tmp_path / "results")
    source = {"commit": upstream.base}
    if dirty != "missing":
        source["dirty"] = dirty
    write_result(tmp_path / "results", mine[0], _with_source(mine[0], **source))
    text = _refused(tmp_path, why)
    assert mine[0].id in text
    if dirty is not True:
        assert "made with uncommitted changes" not in text


def test_a_shallow_checkout_is_told_to_fetch_its_history(tmp_path, upstream):
    # main is base - tip; the records name base, behind the tip. A clone of depth 1
    # has the tip but not base, so it cannot show base is on main: the refusal says
    # the checkout is shallow, not that the commit is on no branch or tag.
    problems, jobs = _problems_and_jobs()
    _write_all(_study(problems, jobs), tmp_path / "results")
    shallow = tmp_path / "shallow"
    _git(tmp_path, "clone", "-q", "--depth", "1", upstream.url, str(shallow))
    assert _git(shallow, "rev-parse", "--is-shallow-repository") == "true"
    text = _refused(tmp_path, "it is a shallow clone", repo=shallow)
    assert "fetch --unshallow" in text and "on no branch or tag" not in text
    _git(shallow, "fetch", "-q", "--unshallow")
    assert (_publishes(tmp_path, repo=shallow) / "manifest.json").exists()


def test_a_shallow_checkout_still_refuses_a_commit_on_no_branch(tmp_path, upstream):
    # A commit pushed only under a pull request's ref, checked from a shallow clone:
    # refused either way (the advice is to fetch the history first).
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    _write_all(mine, tmp_path / "results")
    _git(upstream.repo, "checkout", "-q", "-b", "pr")
    pr = _commit(upstream.repo, "pr")
    _git(upstream.repo, "push", "-q", "origin", f"{pr}:refs/pull/1/head")
    shallow = tmp_path / "shallow"
    _git(tmp_path, "clone", "-q", "--depth", "1", upstream.url, str(shallow))
    write_result(tmp_path / "results", mine[0], _with_source(mine[0], commit=pr, dirty=False))
    _refused(tmp_path, "shallow clone", repo=shallow)
    _git(shallow, "fetch", "-q", "--unshallow")
    _refused(tmp_path, "on no branch or tag", repo=shallow)


def test_the_publishing_checkout_defaults_to_the_directory_at_publish_time(
        tmp_path, upstream, monkeypatch):
    # Not the directory the module was imported in.
    problems, jobs = _problems_and_jobs()
    _write_all(_study(problems, jobs), tmp_path / "results")
    monkeypatch.setattr(showcase, "REPO", None)
    monkeypatch.chdir(tmp_path)                       # not a git repository
    _refused(tmp_path, "not in")
    monkeypatch.chdir(upstream.repo)
    assert (_publishes(tmp_path) / "manifest.json").exists()


def test_a_record_without_a_kind_is_counted_not_a_crash(tmp_path, upstream):
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    recs = [_record(job) for job in mine]
    del recs[0]["kind"]
    assert showcase._sources(recs)[0]["kinds"]["unknown"] == 1


def test_a_repository_that_cannot_be_listed_is_refused(tmp_path):
    problems, jobs = _problems_and_jobs()
    _write_all(_study(problems, jobs), tmp_path / "results")
    gone = (tmp_path / "no-such-remote.git").as_uri()
    _refused(tmp_path, "could not list the branches and tags of", remote=gone)


def test_the_checked_url_is_printed_without_credentials():
    assert showcase.shown_url("https://user:tok@github.com/o/r.git", Path(".")) == \
        "https://github.com/o/r.git"
    assert showcase.shown_url("https://github.com/o/r.git", Path(".")) == \
        "https://github.com/o/r.git"


def test_a_remote_named_by_its_name_is_shown_by_its_url(upstream):
    assert showcase.shown_url("origin", upstream.repo) == upstream.url


def test_the_readme_names_the_commit_and_its_environment(tmp_path, upstream):
    _, dest = _publish(tmp_path)
    manifest = json.loads((dest / "manifest.json").read_text())
    assert manifest["harness"]["sources"] == [
        {"commit": upstream.base, "jobs": 88, "kinds": {"correctness": 1, "timing": 87}}]
    text = (dest / "README.md").read_text()
    c = upstream.base[:12]
    assert (f"We made the records with this repository at commit `{c}` (1 correctness "
            "and 87 timing records). Its `pixi.lock` is the environment they were run in: "
            f"`git checkout {c}` and `pixi install` rebuild it.") in text


def test_the_readme_names_each_commit_the_records_were_made_at(tmp_path, upstream):
    problems, jobs = _problems_and_jobs()
    mine = _study(problems, jobs)
    _write_all(mine, tmp_path / "results")
    for job in mine:
        if job.kind == TIMING:
            write_result(tmp_path / "results", job,
                         _with_source(job, commit=upstream.tip, dirty=False))
    dest = _publishes(tmp_path)
    manifest = json.loads((dest / "manifest.json").read_text())
    assert manifest["harness"]["sources"] == [
        {"commit": upstream.base, "jobs": 1, "kinds": {"correctness": 1}},
        {"commit": upstream.tip, "jobs": 87, "kinds": {"timing": 87}}]
    assert manifest["harness"]["source_commits"] == [upstream.base, upstream.tip]
    text = (dest / "README.md").read_text()
    a, b = upstream.base[:12], upstream.tip[:12]
    assert (f"We made the records with this repository at two commits: `{a}` "
            f"(1 correctness record) and `{b}` (87 timing records). Each commit's "
            "`pixi.lock` is the environment its records were run in: `git checkout` the "
            "commit and `pixi install` rebuild it.") in text


# --------------------------------------------------------------------------- #
# The records' text: each list of values on one line. Expected text written by hand;
# the standard writer (indent=1) is the oracle for what a record holds.
def test_compact_json_writes_a_list_of_values_on_one_line():
    obj = {"b": [1, 2.5, "x", None, True], "a": {"c": [], "d": {}},
           "e": [{"f": [0.123456789012, -1e-300]}, [1, 2]], "g": "h"}
    assert showcase.compact_json(obj) == (
        '{\n'
        ' "a": {\n'
        '  "c": [],\n'
        '  "d": {}\n'
        ' },\n'
        ' "b": [1, 2.5, "x", null, true],\n'
        ' "e": [\n'
        '  {\n'
        '   "f": [0.123456789012, -1e-300]\n'
        '  },\n'
        '  [1, 2]\n'
        ' ],\n'
        ' "g": "h"\n'
        '}')


@pytest.mark.parametrize("obj", [
    {"x": [float("nan"), float("inf"), 1.0]},
    {"x": [0.1234567890123456789, 1e-320, 123456789012345678901234567890]},
    {"u": ["é", "☃", "a\"b\\c\n"], "n": {"m": [[1, [2]], {"k": []}]}},
    [], {}, [[]], 3, "s", None,
])
def test_compact_json_holds_what_the_standard_writer_holds(obj):
    def std(o):
        return json.dumps(o, indent=1, sort_keys=True)
    assert std(json.loads(showcase.compact_json(obj))) == std(obj)


def test_compact_json_writes_keys_that_are_not_strings_as_the_standard_writer():
    # Expected text written by hand: json.dumps writes 1 as "1", True as "true".
    assert showcase.compact_json({1: "a", 2: [1, 2]}) == '{\n "1": "a",\n "2": [1, 2]\n}'
    assert showcase.compact_json({True: 1}) == '{\n "true": 1\n}'
    with pytest.raises(TypeError):
        showcase.compact_json({(1, 2): "a"})


def test_the_published_records_write_each_list_on_one_line(tmp_path):
    mine, dest = _publish(tmp_path)
    job = next(j for j in mine if sens_np_shard.is_shard_setting(j.setting))
    path = dest / f"jobs/{job.id}.json"
    text = path.read_text()
    rec = json.loads(text)
    assert text == showcase.compact_json(rec) + "\n"
    sizes = rec["measurements"]["sweep"]["shards"]["all_sizes"]
    assert len(sizes) > 1 and json.dumps(sizes) in text
    assert len(text) < len(json.dumps(rec, indent=1, sort_keys=True) + "\n")
