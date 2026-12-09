"""bench.amici_cache, the store of compiled AMICI models, and
tools/amici_cache_import.py, which puts a build made outside a job into it.

Builds here are stand-ins: a "compile" writes a package directory the way sbml2amici
does (``<outdir>/<module>/__init__.py``) and a "load" reads it back. Two tests, marked
integration, compile a real model with AMICI.
"""

from __future__ import annotations

import contextlib
import fcntl
import importlib.util
import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

import numpy as np
import pytest

from bench import amici_cache, env, gather, publish
from bench import jobs as jobs_mod
from bench.capabilities import sens_sbml

REPO = Path(__file__).resolve().parents[1]
SBML = "<sbml><model id='m'/></sbml>\n"
TOOLS = {"sympy": "1.14.0", "python-libsbml": "5.21.2", "swig": "SWIG Version 4.5.1",
         "cmake": "cmake version 4.4.5"}


@pytest.fixture(autouse=True)
def _fixed_identity(monkeypatch):
    """A fixed AMICI label, compiler and tools, so keys do not depend on the
    environment, and no build variable set."""
    monkeypatch.setattr(env, "amici_version", lambda: "1.2.0 + test")
    monkeypatch.setattr(amici_cache, "compiler_identity", lambda: "g++ (test) 14.2.0")
    monkeypatch.setattr(amici_cache, "tool_versions", lambda: dict(TOOLS))
    for k in (amici_cache.ENV_VAR, amici_cache.LOCK_ENV_VAR, amici_cache.STAGE_ENV_VAR,
              *amici_cache.BUILD_ENV):
        monkeypatch.delenv(k, raising=False)
    amici_cache.configure(None)
    amici_cache.timing_build(False)
    yield
    amici_cache.configure(None)
    amici_cache.timing_build(False)


@pytest.fixture
def sbml(tmp_path) -> Path:
    p = tmp_path / "job" / "model.xml"
    p.parent.mkdir(parents=True)
    p.write_text(SBML, encoding="utf-8")
    return p


class Compiler:
    """A stand-in for sbml2amici: writes the package (and what CMake leaves beside it),
    counts its calls."""

    def __init__(self, seconds: float = 0.0, fail: bool = False):
        self.calls = 0
        self.seconds, self.fail = seconds, fail

    def __call__(self, module: str, outdir: Path):
        self.calls += 1
        time.sleep(self.seconds)
        if self.fail:
            raise RuntimeError("compile failed")
        pkg = outdir / module
        (pkg / "lib64").mkdir(parents=True, exist_ok=True)
        (pkg / "__init__.py").write_text("", encoding="utf-8")
        (pkg / f"_{module}.cpython-312-x86_64-linux-gnu.so").write_bytes(b"\x7fELF")
        (pkg / "lib64" / f"lib{module}.a").write_bytes(b"x" * 10)
        (outdir / f"{module}.cpp").write_text("// source", encoding="utf-8")
        (outdir / "build_model_ext").mkdir(exist_ok=True)


class Loader:
    """A stand-in for the import: reads the package back; fails where told to."""

    def __init__(self, fail_in: Path | None = None):
        self.fail_in, self.calls = fail_in, []

    def __call__(self, module: str, directory: Path):
        self.calls.append(Path(directory))
        if self.fail_in is not None and Path(directory) == self.fail_in:
            raise ImportError("libscipy_openblas64_.so: cannot open shared object file")
        assert (Path(directory) / module / "__init__.py").is_file()
        return f"module {module} from {directory}"


def _build(sbml: Path, compiler, load=None, **kw):
    kw.setdefault("options", {"generate_sensitivity_code": False})
    return amici_cache.build(inputs={"sbml": sbml}, sbml=sbml,
                             module=kw.pop("module", "bench_model"),
                             outdir=sbml.parent / "amici_model", compile=compiler,
                             load=load or Loader(), **kw)


# --------------------------------------------------------------------------- #
# The key
# --------------------------------------------------------------------------- #
def test_the_key_moves_with_every_part_and_nothing_else(sbml, tmp_path):
    base = amici_cache.key_parts({"sbml": sbml}, {"generate_sensitivity_code": False})
    assert base["amici"] == "1.2.0 + test" and base["compiler"] == "g++ (test) 14.2.0"
    assert base["inputs"]["sbml"] == amici_cache.sha256_file(sbml)
    assert base["tools"] == TOOLS
    assert set(base["build_env"]) == set(amici_cache.BUILD_ENV)
    key = amici_cache.key_of(base)
    # The same inputs from another path give the same key.
    other = tmp_path / "elsewhere.xml"
    other.write_text(SBML, encoding="utf-8")
    assert amici_cache.key_of(amici_cache.key_parts(
        {"sbml": other}, {"generate_sensitivity_code": False})) == key
    changed = tmp_path / "changed.xml"
    changed.write_text(SBML + " ", encoding="utf-8")
    opts = {"generate_sensitivity_code": False}
    variants = [
        amici_cache.key_parts({"sbml": changed}, opts),
        amici_cache.key_parts({"sbml": sbml}, {"generate_sensitivity_code": True}),
        amici_cache.key_parts({"sbml": sbml}, {**opts, "compute_conservation_laws": False}),
        amici_cache.key_parts({"sbml": sbml}, opts, amici="1.2.0 + other"),
        amici_cache.key_parts({"sbml": sbml}, opts, compiler="g++ (test) 15.1.0"),
        amici_cache.key_parts({"sbml": sbml}, opts, abi=".cpython-313-x86_64-linux-gnu.so"),
        amici_cache.key_parts({"sbml": sbml}, opts, tools={**TOOLS, "sympy": "1.15.0"}),
        amici_cache.key_parts({"sbml": sbml}, opts, tools={**TOOLS, "swig": "SWIG Version 4.4"}),
    ]
    assert len({key, *(amici_cache.key_of(v) for v in variants)}) == 1 + len(variants)
    assert amici_cache.diff_parts(base, variants[3]) == [
        "amici: '1.2.0 + test' != '1.2.0 + other'"]


@pytest.mark.parametrize("name", amici_cache.BUILD_ENV)
def test_every_build_variable_set_or_unset_is_part_of_the_key(sbml, monkeypatch, name):
    plain = amici_cache.key_of(amici_cache.key_parts({"sbml": sbml}, {}))
    monkeypatch.setenv(name, "")  # set, even empty: GITHUB_ACTIONS counts by presence
    empty = amici_cache.key_of(amici_cache.key_parts({"sbml": sbml}, {}))
    monkeypatch.setenv(name, "1")
    one = amici_cache.key_of(amici_cache.key_parts({"sbml": sbml}, {}))
    assert len({plain, empty, one}) == 3


def test_the_key_covers_what_amici_reads_from_the_environment():
    """Each variable AMICI 1.2.0's importer or model build reads that changes what it
    makes is keyed (the list in its source: setup.template.py, cxxcodeprinter.py, the
    SBML importer's conservation-law switch, CMake's flags)."""
    assert {"ENABLE_AMICI_DEBUGGING", "ENABLE_GCOV_COVERAGE", "AMICI_EXTRACT_CSE",
            "AMICI_EXPERIMENTAL_SBML_NONCONST_CLS", "GITHUB_ACTIONS", "AMICI_CXXFLAGS",
            "AMICI_LDFLAGS", "CXXFLAGS", "CPPFLAGS", "LDFLAGS"} <= set(amici_cache.BUILD_ENV)
    assert set(amici_cache.TOOLS) == {"sympy", "python-libsbml", "swig", "cmake"}


def test_an_object_option_is_keyed_by_its_fields():
    class Channel:
        def __init__(self, formula):
            self.id, self.formula, self.sigma = "obs0", formula, 1.0

    a = amici_cache.plain({"observation_model": [Channel("1.0*A")]})
    assert a == {"observation_model": [{"type": "Channel", "formula": "1.0*A", "id": "obs0",
                                        "sigma": 1.0}]}
    assert a != amici_cache.plain({"observation_model": [Channel("2.0*A")]})


def test_a_build_named_by_nothing_is_not_stored(sbml):
    parts = amici_cache.key_parts({"sbml": sbml}, {}, amici="", compiler="g++")
    assert "AMICI build cannot be identified" in amici_cache.unusable(parts)
    parts = amici_cache.key_parts({"sbml": sbml}, {}, amici="1.2.0", compiler="")
    assert "compiler cannot be identified" in amici_cache.unusable(parts)


def test_a_unique_module_name_comes_from_the_other_parts(sbml, tmp_path):
    amici_cache.configure(tmp_path / "cache")
    a = _build(sbml, Compiler(), module="bench_sens_model_", unique_module=True)
    b = _build(sbml, Compiler(), module="bench_sens_model_", unique_module=True,
               options={"generate_sensitivity_code": True})
    prefix = "bench_sens_model_"
    assert a.module.startswith(prefix) and len(a.module) == len(prefix) + 10
    assert a.module != b.module
    assert _build(sbml, Compiler(), module=prefix, unique_module=True).module == a.module


# --------------------------------------------------------------------------- #
# Hit and miss
# --------------------------------------------------------------------------- #
def test_a_miss_compiles_stores_and_imports_and_the_next_job_imports_the_stored_one(sbml,
                                                                                tmp_path):
    amici_cache.configure(tmp_path / "cache")
    first, load = Compiler(seconds=0.05), Loader()
    miss = _build(sbml, first, load)
    assert first.calls == 1 and not miss.hit and miss.source == "measured"
    assert miss.module_dir == sbml.parent / "amici_model"
    assert load.calls == [sbml.parent / "amici_model"]  # imported from the job's scratch
    assert miss.loaded.startswith("module bench_model") and miss.load_seconds >= 0
    assert miss.compile_seconds >= 0.05
    info = miss.fields()["codegen_build"]
    assert info["stored"] is True and info["store_seconds"] >= 0
    assert miss.harness_seconds >= info["store_seconds"]
    entry = tmp_path / "cache" / amici_cache.SUBDIR / info["key"]
    rec = json.loads((entry / "BUILD.json").read_text())
    assert rec["compile_seconds"] == miss.compile_seconds and rec["module"] == "bench_model"
    assert rec["key_parts"]["options"] == {"generate_sensitivity_code": False,
                                           "module": "bench_model"}
    assert set(rec["parallelism"]) == {"amici_parallel_compile", "amici_import_nprocs",
                                       "usable_cpus", "logical_cpus", "pinned_cpu"}
    assert (entry / "model.xml").read_text() == SBML
    # Only what importing needs: the package, without its static library or sources.
    stored = sorted(str(p.relative_to(entry)) for p in entry.rglob("*"))
    assert stored == ["BUILD.json", "amici_model", "amici_model/bench_model",
                      "amici_model/bench_model/__init__.py",
                      "amici_model/bench_model/_bench_model.cpython-312-x86_64-linux-gnu.so",
                      "model.xml"]

    again, load2 = Compiler(), Loader()
    hit = _build(sbml, again, load2)
    assert again.calls == 0 and hit.hit and hit.source == "cache"
    assert hit.module_dir == entry / "amici_model" and load2.calls == [entry / "amici_model"]
    f = hit.fields()
    assert f["codegen_cache_hit"] is True and f["codegen_seconds_source"] == "cache"
    assert f["codegen_seconds"] == rec["compile_seconds"]  # the measured cold compile
    assert f["codegen_build"]["built"] == rec["built"]
    assert f["codegen_build"]["cpu_model"] == rec["cpu_model"]
    assert f["codegen_build"]["parallelism"] == rec["parallelism"]
    # The key is the store's only cost to a hit.
    assert hit.harness_seconds == pytest.approx(f["codegen_build"]["key_seconds"])


def test_without_a_store_every_job_compiles(sbml):
    c = Compiler()
    for _ in range(2):
        b = _build(sbml, c)
        assert not b.hit and b.fields()["codegen_build"]["stored"] is False
        assert b.fields()["codegen_build"]["not_stored"] == "no store configured"
        assert b.loaded
    assert c.calls == 2


def test_the_environment_names_or_turns_off_the_store(sbml, tmp_path, monkeypatch):
    amici_cache.configure(tmp_path / "configured")
    monkeypatch.setenv(amici_cache.ENV_VAR, str(tmp_path / "elsewhere"))
    assert amici_cache.root() == tmp_path / "elsewhere"
    _build(sbml, Compiler())
    assert list((tmp_path / "elsewhere").iterdir()) and not (tmp_path / "configured").exists()
    monkeypatch.setenv(amici_cache.ENV_VAR, "off")
    assert amici_cache.root() is None


def test_an_unidentified_amici_compiles_and_stores_nothing(sbml, tmp_path, monkeypatch):
    amici_cache.configure(tmp_path / "cache")
    monkeypatch.setattr(env, "amici_version", lambda: None)
    b = _build(sbml, Compiler())
    assert not b.hit and "cannot be identified" in b.fields()["codegen_build"]["not_stored"]
    assert not (tmp_path / "cache").exists()


def test_a_failed_compile_leaves_no_entry(sbml, tmp_path):
    amici_cache.configure(tmp_path / "cache")
    with pytest.raises(RuntimeError, match="compile failed"):
        _build(sbml, Compiler(fail=True))
    store = tmp_path / "cache" / amici_cache.SUBDIR
    assert [p.name for p in store.iterdir() if not p.name.endswith(".lock")] == []


def test_an_incomplete_entry_is_no_hit_and_a_stale_copy_is_cleared(sbml, tmp_path):
    amici_cache.configure(tmp_path / "cache")
    parts = amici_cache.key_parts({"sbml": sbml}, {"generate_sensitivity_code": False})
    parts["options"]["module"] = "bench_model"
    key = amici_cache.key_of(parts)
    store = tmp_path / "cache" / amici_cache.SUBDIR
    stale = store / f".tmp-{key}-123-dead"  # a builder killed mid-copy
    (stale / "amici_model").mkdir(parents=True)
    c = Compiler()
    b = _build(sbml, c)
    assert c.calls == 1 and not b.hit and b.info["key"] == key
    assert not stale.exists()
    # An entry without its BUILD.json (none is ever renamed in so) is not complete.
    (store / key / "BUILD.json").unlink()
    assert amici_cache.read_build(store / key) is None


def test_a_stored_build_that_no_longer_imports_is_built_again_and_replaced(sbml, tmp_path):
    amici_cache.configure(tmp_path / "cache")
    first = _build(sbml, Compiler())
    entry = tmp_path / "cache" / amici_cache.SUBDIR / first.info["key"]
    old_built = json.loads((entry / "BUILD.json").read_text())
    time.sleep(1.1)  # a later "built" stamp
    c, load = Compiler(), Loader(fail_in=entry / "amici_model")
    b = _build(sbml, c, load)
    assert c.calls == 1 and not b.hit and b.source == "measured"
    assert load.calls == [entry / "amici_model", sbml.parent / "amici_model"]
    info = b.fields()["codegen_build"]
    assert "cannot open shared object" in info["broken_entry"]
    assert info["replaced_broken_entry"] is True and info["stored"] is True
    new = json.loads((entry / "BUILD.json").read_text())
    assert new["built"] != old_built["built"]
    store = tmp_path / "cache" / amici_cache.SUBDIR
    assert sorted(p.name for p in store.iterdir()) == sorted([entry.name, f"{entry.name}.lock"])
    # The next job imports the new build.
    assert _build(sbml, Compiler()).hit


def test_storing_a_key_another_job_stored_first_keeps_theirs(sbml, tmp_path):
    store = tmp_path / "store"
    built = tmp_path / "built"
    Compiler()("bench_model", built)
    parts = {"options": {"module": "bench_model"}}
    first = amici_cache.store(store, "k", parts, built, sbml, module="bench_model",
                              compile_seconds=1.0)
    again = amici_cache.store(store, "k", parts, built, sbml, module="bench_model",
                              compile_seconds=2.0)
    assert first == again
    assert json.loads((first / "BUILD.json").read_text())["compile_seconds"] == 1.0
    assert [p.name for p in store.iterdir()] == ["k"]  # no temporary copy left


def test_a_read_only_build_is_stored_writable(sbml, tmp_path):
    built = tmp_path / "built"
    Compiler()("bench_model", built)
    for p in sorted(built.rglob("*"), reverse=True):
        p.chmod(0o555 if p.is_dir() else 0o444)
    built.chmod(0o555)
    try:
        e = amici_cache.store(tmp_path / "store", "k", {}, built, sbml, module="bench_model",
                              compile_seconds=1.0)
        assert (e / "amici_model" / "bench_model").stat().st_mode & 0o200
    finally:
        for p in [built, *built.rglob("*")]:
            p.chmod(0o755)


def test_a_store_it_cannot_write_still_builds_and_names_no_path(sbml, tmp_path):
    store = tmp_path / "cache" / amici_cache.SUBDIR
    store.mkdir(parents=True)
    store.chmod(0o555)
    try:
        amici_cache.configure(tmp_path / "cache")
        b = _build(sbml, Compiler())
        assert not b.hit and b.fields()["codegen_build"]["stored"] is False
        why = b.fields()["codegen_build"]["not_stored"]
        assert "PermissionError" in why and str(tmp_path) not in why
    finally:
        store.chmod(0o755)


# --------------------------------------------------------------------------- #
# The lock
# --------------------------------------------------------------------------- #
def test_a_job_waits_for_the_one_building_its_key_then_imports_it(sbml, tmp_path):
    amici_cache.configure(tmp_path / "cache")
    builder = Compiler(seconds=0.5)
    out: dict = {}
    t = threading.Thread(target=lambda: out.setdefault("first", _build(sbml, builder)))
    t.start()
    time.sleep(0.2)  # the first job holds the lock, compiling
    second = Compiler()
    b = _build(sbml, second)
    t.join()
    assert builder.calls == 1 and second.calls == 0
    assert not out["first"].hit and b.hit
    assert b.info["lock_waited_seconds"] > 0.1
    assert b.harness_seconds == pytest.approx(b.info["lock_waited_seconds"]
                                              + b.info["key_seconds"])


def test_the_wait_for_a_lock_is_bounded_then_it_builds_without_it(sbml, tmp_path, monkeypatch):
    amici_cache.configure(tmp_path / "cache")
    monkeypatch.setenv(amici_cache.LOCK_ENV_VAR, "0.5")
    parts = amici_cache.key_parts({"sbml": sbml}, {"generate_sensitivity_code": False})
    parts["options"]["module"] = "bench_model"
    lock = tmp_path / "cache" / amici_cache.SUBDIR / f"{amici_cache.key_of(parts)}.lock"
    lock.parent.mkdir(parents=True)
    with open(lock, "a+") as held:  # a holder that never lets go (a node that died)
        fcntl.flock(held, fcntl.LOCK_EX)
        t0 = time.perf_counter()
        b = _build(sbml, Compiler())
        assert time.perf_counter() - t0 < 5
    info = b.fields()["codegen_build"]
    assert not b.hit and info["stored"] is True
    assert "held the lock past 0.5 s" in info["lock"]
    assert 0.5 <= info["lock_waited_seconds"] < 2
    assert b.harness_seconds >= info["lock_waited_seconds"]


def test_another_process_holding_the_lock_makes_a_job_wait_then_hit(sbml, tmp_path):
    """Two processes, as two jobs on two nodes: the first holds the lock while it
    "builds", then stores the build; the second waits and imports it."""
    amici_cache.configure(tmp_path / "cache")
    parts = amici_cache.key_parts({"sbml": sbml}, {"generate_sensitivity_code": False})
    parts["options"]["module"] = "bench_model"
    key = amici_cache.key_of(parts)
    store = tmp_path / "cache" / amici_cache.SUBDIR
    built = tmp_path / "other-job"
    Compiler()("bench_model", built)
    script = (
        "import fcntl, json, sys, time\n"
        "from pathlib import Path\n"
        "sys.path.insert(0, sys.argv[1])\n"
        "from bench import amici_cache\n"
        "store, built, sbml = Path(sys.argv[2]), Path(sys.argv[4]), Path(sys.argv[5])\n"
        "key = sys.argv[3]\n"
        "parts = json.loads(sys.argv[6])\n"
        "store.mkdir(parents=True, exist_ok=True)\n"
        "with open(store / f'{key}.lock', 'a+') as f:\n"
        "    fcntl.flock(f, fcntl.LOCK_EX)\n"
        "    print('locked', flush=True)\n"
        "    time.sleep(1.0)\n"
        "    amici_cache.store(store, key, parts, built, sbml, module='bench_model',\n"
        "                      compile_seconds=42.0)\n")
    proc = subprocess.Popen([sys.executable, "-c", script, str(REPO / "src"), str(store), key,
                             str(built), str(sbml), json.dumps(parts)],
                            stdout=subprocess.PIPE, text=True)
    try:
        assert proc.stdout.readline().strip() == "locked"
        c = Compiler()
        b = _build(sbml, c)
    finally:
        proc.wait(timeout=60)
    assert proc.returncode == 0
    assert c.calls == 0 and b.hit and b.compile_seconds == 42.0
    assert b.info["lock_waited_seconds"] > 0.3


def _key(sbml: Path) -> str:
    parts = amici_cache.key_parts({"sbml": sbml}, {"generate_sensitivity_code": False})
    parts["options"]["module"] = "bench_model"
    return amici_cache.key_of(parts)


def test_a_dead_holder_is_given_up_on_once_it_stops_touching_its_lock(sbml, tmp_path,
                                                                     monkeypatch):
    # A holder that never touches its lock (a node that died) is taken for dead after
    # LOCK_STALE_SECONDS, however long the job could wait for a live one.
    monkeypatch.setattr(amici_cache, "LOCK_STALE_SECONDS", 0.5)
    amici_cache.configure(tmp_path / "cache")
    lock = tmp_path / "cache" / amici_cache.SUBDIR / f"{_key(sbml)}.lock"
    lock.parent.mkdir(parents=True)
    with open(lock, "a+") as held:
        fcntl.flock(held, fcntl.LOCK_EX)
        b = _build(sbml, Compiler())
    info = b.fields()["codegen_build"]
    assert not b.hit and info["stored"] is True
    assert "had not touched it for 0.5 s" in info["lock"]
    assert 0.5 <= info["lock_waited_seconds"] < 2


def test_a_live_holder_is_waited_for_however_long_it_builds(sbml, tmp_path, monkeypatch):
    # The holder touches its lock while it builds, so a waiter waits past the stale
    # bound, for as long as that takes, and then imports its build.
    monkeypatch.setattr(amici_cache, "LOCK_STALE_SECONDS", 0.5)
    monkeypatch.setattr(amici_cache, "LOCK_HEARTBEAT_SECONDS", 0.1)
    amici_cache.configure(tmp_path / "cache")
    builder = Compiler(seconds=1.5)
    out: dict = {}
    t = threading.Thread(target=lambda: out.setdefault("first", _build(sbml, builder)))
    t.start()
    time.sleep(0.2)
    second = Compiler()
    b = _build(sbml, second)
    t.join()
    assert builder.calls == 1 and second.calls == 0 and b.hit
    assert b.info["lock_waited_seconds"] > 1.0 and "lock" not in b.info


def test_a_holder_inside_a_long_call_that_holds_the_gil_still_touches_its_lock(
        sbml, tmp_path, monkeypatch):
    # libsbml's validation of a large model holds the GIL for a minute: a heartbeat
    # thread would stop, and a waiter would take the live holder for dead. The
    # heartbeat is a process of its own, so the waiter waits and imports the build.
    monkeypatch.setattr(amici_cache, "LOCK_STALE_SECONDS", 1.0)
    monkeypatch.setattr(amici_cache, "LOCK_HEARTBEAT_SECONDS", 0.1)
    amici_cache.configure(tmp_path / "cache")
    parts = amici_cache.key_parts({"sbml": sbml}, {"generate_sensitivity_code": False})
    parts["options"]["module"] = "bench_model"
    key = amici_cache.key_of(parts)
    store = tmp_path / "cache" / amici_cache.SUBDIR
    built = tmp_path / "other-job"
    Compiler()("bench_model", built)
    script = (
        "import json, sys, time\n"
        "from pathlib import Path\n"
        "sys.path.insert(0, sys.argv[1])\n"
        "from bench import amici_cache\n"
        "store, built, sbml = Path(sys.argv[2]), Path(sys.argv[4]), Path(sys.argv[5])\n"
        "key, parts = sys.argv[3], json.loads(sys.argv[6])\n"
        "amici_cache.LOCK_HEARTBEAT_SECONDS = 0.1\n"
        "t = time.perf_counter(); sum(range(10**7)); per = time.perf_counter() - t\n"
        "with amici_cache.locked(store / f'{key}.lock'):\n"
        "    print('locked', flush=True)\n"
        "    sum(range(int(10**7 * 3.0 / per)))  # one C call holding the GIL, ~3 s\n"
        "    amici_cache.store(store, key, parts, built, sbml, module='bench_model',\n"
        "                      compile_seconds=42.0)\n")
    proc = subprocess.Popen([sys.executable, "-c", script, str(REPO / "src"), str(store), key,
                             str(built), str(sbml), json.dumps(parts)],
                            stdout=subprocess.PIPE, text=True)
    try:
        assert proc.stdout.readline().strip() == "locked"
        c = Compiler()
        b = _build(sbml, c)
    finally:
        proc.wait(timeout=120)
    assert proc.returncode == 0
    assert c.calls == 0 and b.hit and b.compile_seconds == 42.0
    assert b.info["lock_waited_seconds"] > 1.5 and "lock" not in b.info


def test_the_heartbeat_ends_with_its_holder(tmp_path):
    lock = tmp_path / "k.lock"
    lock.write_text("")
    with amici_cache._heartbeat(lock, 0.05) as beat:
        time.sleep(0.3)
        assert beat.poll() is None
    assert beat.poll() is not None


def test_a_waiting_job_names_the_wait_as_its_stage(sbml, tmp_path, monkeypatch):
    # In run_isolated's child the stage file is named in the environment; while a job
    # waits for another's lock its stage says so (a TIMEOUT then names the wait), and
    # after it the stage is what it was.
    amici_cache.configure(tmp_path / "cache")
    stage = tmp_path / "stage"
    stage.write_text("SBML import + C++ compile", encoding="utf-8")
    monkeypatch.setenv(amici_cache.STAGE_ENV_VAR, str(stage))
    lock = tmp_path / "cache" / amici_cache.SUBDIR / f"{_key(sbml)}.lock"
    lock.parent.mkdir(parents=True)
    seen: list[str] = []
    with open(lock, "a+") as held:
        fcntl.flock(held, fcntl.LOCK_EX)
        t = threading.Thread(target=lambda: _build(sbml, Compiler()))
        t.start()
        time.sleep(0.5)
        seen.append(stage.read_text(encoding="utf-8"))
        fcntl.flock(held, fcntl.LOCK_UN)
        t.join()
    assert seen == [amici_cache.WAIT_STAGE]
    assert stage.read_text(encoding="utf-8") == "SBML import + C++ compile"


def test_an_isolated_child_names_its_stage_file_for_the_store(tmp_path):
    from bench.capabilities._common import run_isolated

    def fn(stage):
        return np.zeros(1), {"stage_file": os.environ.get(amici_cache.STAGE_ENV_VAR)}

    out = run_isolated(fn, 60.0, tmp_path / "child")
    assert out["config"]["stage_file"] == str(tmp_path / "child" / "stage")
    assert amici_cache.STAGE_ENV_VAR not in os.environ  # the caller's is untouched


def test_computing_the_key_is_the_stores_cost_not_amicis(sbml, tmp_path, monkeypatch):
    # The key runs subprocesses (SWIG's and CMake's --version) and hashes the inputs: a
    # second and more, on a build whose own import takes about one. It is harness time.
    def slow_tools():
        time.sleep(0.3)
        return dict(TOOLS)

    monkeypatch.setattr(amici_cache, "tool_versions", slow_tools)
    amici_cache.configure(tmp_path / "cache")

    class Engine:
        pass

    for _ in range(2):  # a miss, then a hit
        t0 = time.perf_counter()
        eng = Engine()
        eng.build = _build(sbml, Compiler())
        assert eng.build.info["key_seconds"] >= 0.3
        assert eng.build.harness_seconds >= eng.build.info["key_seconds"]
        assert amici_cache.cold_seconds(t0, eng) < 0.2
    assert eng.build.hit


def test_an_incomplete_entry_is_replaced_by_the_next_build(sbml, tmp_path):
    # An entry without its BUILD.json (an interrupted copy or removal) would refuse
    # every later store ("Directory not empty") and so block its key for good.
    amici_cache.configure(tmp_path / "cache")
    first = _build(sbml, Compiler())
    entry = tmp_path / "cache" / amici_cache.SUBDIR / first.info["key"]
    (entry / "BUILD.json").unlink()
    c = Compiler()
    b = _build(sbml, c)
    info = b.fields()["codegen_build"]
    assert c.calls == 1 and not b.hit
    assert info["stored"] is True and info["replaced_incomplete_entry"] is True
    assert amici_cache.read_build(entry) is not None
    assert _build(sbml, Compiler()).hit
    # So is one whose package is gone.
    import shutil

    shutil.rmtree(entry / "amici_model")
    b = _build(sbml, Compiler())
    assert b.info["replaced_incomplete_entry"] is True and _build(sbml, Compiler()).hit


def test_a_broken_entry_another_job_rebuilt_meanwhile_is_imported(sbml, tmp_path):
    # Two jobs find one broken entry; the first to get the lock rebuilds it. The other
    # imports that rebuild once it has the lock, instead of compiling a third time.
    amici_cache.configure(tmp_path / "cache")
    first = _build(sbml, Compiler())
    key = first.info["key"]
    store = tmp_path / "cache" / amici_cache.SUBDIR
    entry = store / key
    built = tmp_path / "rebuilt"
    Compiler()("bench_model", built)
    parts = json.loads((entry / "BUILD.json").read_text())["key_parts"]

    class FailsOnceThenRebuilt(Loader):
        def __call__(self, module, directory):
            if not self.calls:  # the broken import; meanwhile another job rebuilds it
                self.calls.append(Path(directory))
                # The same BUILD.json date, as tools/amici_cache_import.py keeps an
                # imported record's: the entry is a new directory all the same.
                amici_cache.store(store, key, parts, built, sbml, module="bench_model",
                                  compile_seconds=7.0, record={"built": stamp},
                                  replace=True)
                raise ImportError("cannot open shared object file")
            return super().__call__(module, directory)

    stamp = json.loads((entry / "BUILD.json").read_text())["built"]
    c, load = Compiler(), FailsOnceThenRebuilt()
    b = _build(sbml, c, load)
    assert c.calls == 0 and b.hit and b.compile_seconds == 7.0
    assert load.calls == [entry / "amici_model"] * 2
    # The record says the first import failed and a rebuild was imported, not that the
    # entry it used is broken.
    assert "broken_entry" not in b.info
    assert "cannot open shared object" in b.info["broken_entry_then_rebuilt"]


class PidCompiler(Compiler):
    """A Compiler that notes which process compiled (a forked child counts too)."""

    def __init__(self, log: Path, **kw):
        super().__init__(**kw)
        self.log = log

    def __call__(self, module: str, outdir: Path):
        with open(self.log, "a") as f:
            f.write(f"{os.getpid()}\n")
        super().__call__(module, outdir)

    def pids(self) -> list[int]:
        return [int(x) for x in self.log.read_text().split()] if self.log.exists() else []


def test_a_timing_jobs_timed_build_compiles_on_its_own_node(sbml, tmp_path, monkeypatch):
    # A stored build's compile was measured on another node, under another load: the
    # timing job's own build compiles it again, in a forked child (so a crash there
    # cannot take the timing job), unless that compile is too long to repeat; a trial
    # in a forked child still imports the stored build.
    from bench.capabilities._common import run_isolated

    amici_cache.configure(tmp_path / "cache")
    stored = _build(sbml, Compiler())
    entry = tmp_path / "cache" / amici_cache.SUBDIR / stored.info["key"]
    amici_cache.timing_build()
    c, load = PidCompiler(tmp_path / "pids"), Loader()
    b = _build(sbml, c, load)
    info = b.fields()["codegen_build"]
    pids = c.pids()
    assert len(pids) == 1 and pids[0] != os.getpid()  # compiled once, in a child
    assert not b.hit and b.source == "measured" and b.compile_seconds >= 0
    assert load.calls == [sbml.parent / "amici_model"]  # this node's compile, imported
    assert "stored" not in info and "not_stored" not in info
    rec = info["compiled_for_timing"]
    assert rec["stored_build_not_used"]["compile_seconds"] == stored.compile_seconds
    assert rec["budget_seconds"] == amici_cache.TIMING_COMPILE_BUDGET_SECONDS[0]

    def trial(stage):
        return np.zeros(1), {"hit": _build(sbml, Compiler()).hit}

    assert run_isolated(trial, 60.0, tmp_path / "trial")["config"]["hit"] is True
    # A build whose stored compile is longer than the bound is imported, labelled.
    monkeypatch.setattr(amici_cache, "TIMING_RECOMPILE_SECONDS", -1.0)
    c = Compiler()
    b = _build(sbml, c)
    assert c.calls == 0 and b.hit and b.module_dir == entry / "amici_model"
    amici_cache.timing_build(False)
    assert _build(sbml, Compiler()).hit


class PathFailCompiler(Compiler):
    """Fails as a compiler does, naming its scratch path."""

    def __call__(self, module: str, outdir: Path):
        raise RuntimeError(f"compile failed: see {outdir}/build_model_ext/CMakeError.log")


def test_a_timing_compile_that_fails_imports_the_stored_build(sbml, tmp_path):
    amici_cache.configure(tmp_path / "cache")
    stored = _build(sbml, Compiler())
    amici_cache.timing_build()
    b = _build(sbml, PathFailCompiler())
    assert b.hit and b.compile_seconds == stored.compile_seconds and b.source == "cache"
    failed = b.info["timing_compile_failed"]
    assert "compile failed" in failed["error"]
    assert "/" not in failed["error"]  # the record is published: no local paths
    assert failed["stored_build_not_used"]["compile_seconds"] == stored.compile_seconds


class SpawningCompiler(Compiler):
    """A compile that starts a long child process (as CMake starts the compiler) and
    waits on it, writing the child's pid first."""

    def __init__(self, pidfile: Path):
        super().__init__()
        self.pidfile = pidfile

    def __call__(self, module: str, outdir: Path):
        child = subprocess.Popen(["sleep", "777"])
        self.pidfile.write_text(str(child.pid), encoding="utf-8")
        child.wait()


def _gone(pid: int, within: float) -> bool:
    deadline = time.monotonic() + within
    while time.monotonic() < deadline:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        # A child of ours that has exited but is not reaped is gone too.
        with contextlib.suppress(OSError):
            if Path(f"/proc/{pid}/stat").read_text().split(") ")[1].startswith("Z"):
                return True
        time.sleep(0.05)
    return False


def test_a_timing_compile_past_its_budget_stops_what_it_started(sbml, tmp_path, monkeypatch):
    # A compile that overruns its bound is stopped with every process it started (the
    # compiler would otherwise run on beside the timed solves), and the job imports
    # the stored build.
    amici_cache.configure(tmp_path / "cache")
    stored = _build(sbml, Compiler())
    amici_cache.timing_build()
    monkeypatch.setattr(amici_cache, "TIMING_COMPILE_BUDGET_SECONDS", (1.0, 0.0, 1.0))
    pidfile = tmp_path / "sleep.pid"
    t0 = time.monotonic()
    b = _build(sbml, SpawningCompiler(pidfile))
    assert time.monotonic() - t0 < 30
    assert b.hit and b.compile_seconds == stored.compile_seconds
    assert "timing_compile_failed" in b.info
    assert _gone(int(pidfile.read_text()), 10.0)


def test_a_child_past_its_budget_is_stopped_with_its_children_where_there_is_no_proc(
        tmp_path, monkeypatch):
    # macOS has no /proc, so the process tree is read from ps there. /proc is hidden
    # here, so a run on Linux checks that path too.
    from bench.capabilities import _common

    listdir = os.listdir

    def no_proc(path="."):
        if str(path) == "/proc":
            raise FileNotFoundError(2, "No such file or directory", str(path))
        return listdir(path)

    monkeypatch.setattr(_common.os, "listdir", no_proc)
    pidfile = tmp_path / "sleep.pid"

    def fn(stage):
        SpawningCompiler(pidfile)("m", tmp_path)

    out = _common.run_isolated(fn, 1.0, tmp_path / "child")
    assert out["error"].startswith("TIMEOUT")
    assert _gone(int(pidfile.read_text()), 10.0)


def test_a_timing_job_that_finds_the_entry_after_its_lock_wait_imports_it(sbml, tmp_path):
    # The entry was stored while this timing job waited for the key's lock: it imports
    # it, labelled, rather than compile for up to its bound with every other job
    # waiting on that lock held up behind it.
    amici_cache.configure(tmp_path / "cache")
    amici_cache.timing_build()
    lock = tmp_path / "cache" / amici_cache.SUBDIR / f"{_key(sbml)}.lock"
    lock.parent.mkdir(parents=True)
    other = tmp_path / "other" / "m.xml"
    other.parent.mkdir()
    other.write_text(SBML, encoding="utf-8")
    result: dict = {}
    c = Compiler()
    with open(lock, "a+") as held:
        fcntl.flock(held, fcntl.LOCK_EX)
        t = threading.Thread(target=lambda: result.update(b=_build(sbml, c)))
        t.start()
        time.sleep(0.3)
        # Another job's build, stored under the lock it holds (as `build` stores).
        amici_cache.timing_build(False)
        made = tmp_path / "other" / "amici_model"
        Compiler()("bench_model", made)
        key = _key(sbml)
        parts = amici_cache.key_parts({"sbml": sbml}, {"generate_sensitivity_code": False})
        parts["options"]["module"] = "bench_model"
        amici_cache.store(tmp_path / "cache" / amici_cache.SUBDIR, key, parts, made, other,
                          module="bench_model", compile_seconds=3.0, label="test")
        amici_cache.timing_build()
        fcntl.flock(held, fcntl.LOCK_UN)
        t.join(30)
    b = result["b"]
    assert c.calls == 0 and b.hit and b.compile_seconds == 3.0
    assert "timing_compile_skipped" in b.info and "compiled_for_timing" not in b.info
    amici_cache.timing_build(False)


def test_the_heartbeat_ends_when_its_holder_is_killed(tmp_path):
    # A holder killed with SIGKILL runs no cleanup: its heartbeat sees it gone and
    # stops touching the lock, so a waiter can take the holder for dead.
    lock = tmp_path / "k.lock"
    lock.write_text("")
    pidfile = tmp_path / "beat.pid"
    holder = subprocess.Popen([sys.executable, "-c", (
        "import sys, time, pathlib\n"
        "from bench import amici_cache\n"
        "with amici_cache._heartbeat(pathlib.Path(sys.argv[1]), 0.05) as beat:\n"
        "    pathlib.Path(sys.argv[2]).write_text(str(beat.pid))\n"
        "    time.sleep(600)\n"), str(lock), str(pidfile)],
        env={**os.environ, "PYTHONPATH": str(Path(amici_cache.__file__).parents[1])})
    try:
        deadline = time.monotonic() + 30
        while not pidfile.exists() or not pidfile.read_text():
            assert time.monotonic() < deadline and holder.poll() is None
            time.sleep(0.05)
        beat = int(pidfile.read_text())
        assert not _gone(beat, 0.3)  # alive while its holder is
        holder.kill()
        holder.wait()
        assert _gone(beat, 5.0)
    finally:
        if holder.poll() is None:
            holder.kill()


def test_a_build_this_timing_jobs_trial_stored_is_its_own_compile(sbml, tmp_path):
    # On a miss the trial (a forked child) compiles and stores the build; the timed
    # build then takes that compile, made in this job on this node, as its own, and
    # does not compile it a second time.
    from bench.capabilities._common import run_isolated

    amici_cache.configure(tmp_path / "cache")
    amici_cache.timing_build()
    c = PidCompiler(tmp_path / "pids", seconds=0.05)

    def trial(stage):
        return np.zeros(1), {"hit": _build(sbml, c).hit}

    assert run_isolated(trial, 60.0, tmp_path / "trial")["config"]["hit"] is False
    b = _build(sbml, c)
    assert len(c.pids()) == 1 and b.hit and b.source == "measured"
    assert b.info["compiled_in_this_job"] is True and b.compile_seconds >= 0.05
    assert gather.codegen_from(b.fields()) == {"codegen_from": "compiled"}
    # Another timing job, or a correctness job, does not take it as its own.
    amici_cache.timing_build(False)
    other = _build(sbml, Compiler())
    assert other.source == "cache" and "compiled_in_this_job" not in other.info


def test_a_timing_job_is_planned_with_the_compile_it_will_repeat(tmp_path):
    import dataclasses

    from bench import slurm
    from bench.results import write_result

    def record(seconds, source="measured"):
        return {"outcome": "PASS", "measurements": {"references": {"amici": {
            "codegen_seconds": seconds, "codegen_seconds_source": source}},
            "bngsim": {"codegen_seconds": 99.0}}}

    assert amici_cache.timing_compile_seconds(record(40.0)) == 40.0
    assert amici_cache.timing_compile_seconds(record(40.0, "cache")) == 40.0
    assert amici_cache.timing_compile_seconds(record(5000.0)) == 0.0  # imported instead
    assert amici_cache.timing_compile_seconds({"measurements": {"bngsim": {
        "codegen_seconds": 99.0}}}) == 0.0  # no AMICI, or a record from before the store
    assert amici_cache.timing_compile_seconds(None) == 0.0
    corr = jobs_mod.Job("ode", "m", "bngsim-vs-amici", "auto", jobs_mod.CORRECTNESS,
                        definition={}, est_seconds=10.0)
    timing = jobs_mod.Job("ode", "m", "bngsim-vs-amici", "auto", jobs_mod.TIMING,
                          definition={}, est_seconds=20.0, requires=corr.id)
    write_result(tmp_path, corr, record(40.0))
    planned = slurm.with_amici_recompile([corr, timing], tmp_path)
    assert [j.est_seconds for j in planned] == [10.0, 60.0]
    no_record = dataclasses.replace(timing, requires="ode/x/bngsim-vs-amici/auto/correctness")
    assert slurm.with_amici_recompile([no_record], tmp_path)[0].est_seconds == 20.0
    # An earlier run's wall time already holds the recompile where that run made one:
    # a timing job is planned at the larger of the two, not their sum.
    def plan(history):
        return slurm.planned([timing], tmp_path, {timing.id: history})[0].est_seconds

    assert plan(75.0) == 75.0 and plan(30.0) == 60.0


def test_cold_seconds_leave_out_what_the_store_cost(sbml, tmp_path):
    class Engine:
        build = amici_cache.Build(Path("."), "m", True, 1.0, "cache",
                                  info={"harness_seconds": 5.0})

    t0 = time.perf_counter() - 7.0
    assert amici_cache.cold_seconds(t0, Engine()) == pytest.approx(2.0, abs=0.1)
    assert amici_cache.cold_seconds(t0, object()) == pytest.approx(7.0, abs=0.1)


# --------------------------------------------------------------------------- #
# Every keyword an adapter gives AMICI's importer is keyed
# --------------------------------------------------------------------------- #
class _Captured(Exception):
    pass


@pytest.fixture
def capture(monkeypatch, tmp_path):
    """Run an adapter's constructor up to its build: record the options it keys and
    every keyword its compile passes to AMICI's importer, then stop."""
    amici = pytest.importorskip("amici")
    seen: dict = {}

    class Importer:
        def __init__(self, path):
            seen["sbml"] = path

        def sbml2amici(self, name, outdir, **kwargs):
            seen["kwargs"] = kwargs

    monkeypatch.setattr(amici, "SbmlImporter", Importer)

    def fake_build(**kw):
        seen["options"] = kw["options"]
        module = kw["module"] + ("x" * 10 if kw.get("unique_module") else "")
        kw["compile"](module, tmp_path / "out")
        raise _Captured

    monkeypatch.setattr(amici_cache, "build", fake_build)
    return seen


def _keyed(seen: dict, dropped: tuple[str, ...] = ("verbose",)) -> None:
    """Every keyword the importer was given is in the key, as given, and the key holds
    no keyword it was not given (besides the PEtab path's importer label)."""
    passed = {k: v for k, v in seen["kwargs"].items() if k not in dropped}
    keyed = {k: v for k, v in seen["options"].items() if k != "importer"}
    assert amici_cache.plain(passed) == amici_cache.plain(keyed), (
        "a keyword the importer is given is not keyed as given")


def test_ode_keys_every_keyword_it_gives_sbml2amici(capture, sbml):
    from bench.capabilities import ode

    with pytest.raises(_Captured):
        ode.AmiciODE(sbml, ["A"], {"A": "A"}, {"t_start": 0, "t_end": 1, "n_steps": 1})
    _keyed(capture)
    for reduced in (None, False):
        proto = {"t_start": 0, "t_end": 1, "n_steps": 1, "reduced_model": reduced}
        with pytest.raises(_Captured):
            ode.AmiciSBML(sbml, ["A"], proto)
        _keyed(capture)
    assert capture["kwargs"]["compute_conservation_laws"] is False


def test_steady_keys_every_keyword_it_gives_sbml2amici(capture, sbml):
    from bench.capabilities import steady, steady_sbml

    with pytest.raises(_Captured):
        steady.AmiciSteady(sbml, ["A"], {"A": "A"}, {}, [{}])
    _keyed(capture)
    with pytest.raises(_Captured):
        steady_sbml.AmiciSteadySBML(sbml, ["A"], {}, [{}], {})
    _keyed(capture)


@pytest.mark.parametrize("phases", [1, 2])
def test_sens_keys_every_keyword_it_gives_sbml2amici(capture, sbml, phases):
    from bench.capabilities import sens

    plan = [{"start": 0.0, "duration": 1.0, "n_steps": None if phases == 2 else 4,
             "resets": [], "reset_values": [], "values": {"k": 1.0}}]
    if phases == 2:
        plan.append({"start": 0.0, "duration": 1.0, "n_steps": 4, "resets": [],
                     "reset_values": [], "values": {"k": 2.0}})
    schedule = {"phases": plan, "switched": ["k"]}
    with pytest.raises(_Captured):
        sens.AmiciSens(sbml, ["A", "B"], {"A": "A", "B": "B"}, {"t_end": 1.0}, ["p"],
                       schedule=schedule, observables=(["obs"], np.array([[1.0, 2.0]])))
    _keyed(capture)
    assert {"observation_model", "fixed_parameters", "compute_conservation_laws",
            "generate_sensitivity_code"} <= set(capture["kwargs"])
    # The observation model is keyed by its channels' formulas: another weight, another key.
    assert "1.0*A + 2.0*B" in json.dumps(amici_cache.plain(capture["options"]))


def test_sens_sbml_keys_every_keyword_it_gives_the_petab_importer(capture, monkeypatch,
                                                                   tmp_path):
    pytest.importorskip("petab")
    import petab.v1 as petab
    from amici.importers.petab.v1 import _sbml_import

    seen = capture
    monkeypatch.setattr(petab.Problem, "from_files", staticmethod(lambda **kw: "problem"))

    def import_model_sbml(**kwargs):
        seen["kwargs"] = kwargs

    monkeypatch.setattr(_sbml_import, "import_model_sbml", import_model_sbml)
    files = {k: tmp_path / f"{k}.tsv" for k in ("sbml", "conditions", "measurements",
                                                "parameters", "observables")}
    with pytest.raises(_Captured):
        sens_sbml.AmiciPetab({"proto": {}, "files": files}, tmp_path)
    # The importer's own arguments (the problem, where and under what name) aside,
    # every keyword it is given is keyed.
    _keyed(seen, dropped=("petab_problem", "model_name", "output_dir"))
    assert seen["options"]["importer"] == sens_sbml.AMICI_PETAB_IMPORTER


# --------------------------------------------------------------------------- #
# What results and reports say about it
# --------------------------------------------------------------------------- #
def test_chunks_of_one_build_count_its_compile_once():
    measured = {"codegen_seconds": 100.0, "codegen_cache_hit": False,
                "codegen_seconds_source": "measured", "load_seconds": 1.0}
    cached = {"codegen_seconds": 100.0, "codegen_cache_hit": True,
              "codegen_seconds_source": "cache", "load_seconds": 2.0}
    out = sens_sbml._first_config([measured, cached, cached])
    assert out["codegen_seconds"] == 100.0 and out["codegen_cache_hit"] is False
    assert out["codegen_seconds_source"] == "measured" and out["load_seconds"] == 5.0
    out = sens_sbml._first_config([cached, cached])
    assert out["codegen_seconds"] == 100.0 and out["codegen_cache_hit"] is True
    assert out["codegen_seconds_source"] == "cache"
    # Without the store's fields (every chunk compiled), the chunks' compiles add up.
    plain = {"codegen_seconds": 10.0, "load_seconds": 1.0}
    assert sens_sbml._first_config([plain, plain])["codegen_seconds"] == 20.0


def _amici_config(source: str | None) -> dict:
    cfg = {"codegen_seconds": 80000.0, "load_seconds": 2.0, "cold_seconds": 4.0}
    if source:
        cfg["codegen_seconds_source"] = source
        cfg["codegen_build"] = {"cpu_model": "Some CPU"} if source == "cache" else {}
    return cfg


def test_a_report_marks_a_stored_build():
    m = {"references": {"amici": _amici_config("cache"),
                        "roadrunner": {"codegen_seconds": 3.0, "load_seconds": 1.0}}}
    pre = gather._presim(m)
    assert pre["amici"]["codegen_from"] == "stored build"
    assert pre["amici"]["codegen_built_on"] == "Some CPU"
    assert "codegen_from" not in pre["roadrunner"]
    total, parts = gather._presim_cells(pre["amici"])
    # A stored build's compile was measured where it was made, its load here: the
    # parts are shown, labelled, and no total is made of them.
    assert "[stored build, built on Some CPU]" in parts and not total
    assert gather._presim_total(pre["amici"]) is None
    assert gather._presim_total(pre["roadrunner"]) == 4.0
    assert "[" not in gather._presim_cells(pre["roadrunner"])[1]
    compiled = gather._presim({"references": {"amici": _amici_config("measured")}})
    assert compiled["amici"]["codegen_from"] == "compiled"
    assert "[" not in gather._presim_cells(compiled["amici"])[1]
    assert gather._presim_total(compiled["amici"]) == 80002.0


def test_the_published_csvs_say_where_a_compile_came_from():
    assert {"codegen_from", "codegen_built_on"} <= set(publish.TIMING_COLUMNS)
    assert "codegen_from" in publish.CORRECTNESS_COLUMNS
    t = publish.TIMING_COLUMNS
    assert t.index("codegen_from") == t.index("codegen_seconds") + 1
    c = publish.CORRECTNESS_COLUMNS
    assert c.index("codegen_from") == c.index("cold_seconds") + 1
    assert gather.codegen_from(_amici_config("cache")) == {
        "codegen_from": "stored build", "codegen_built_on": "Some CPU"}
    assert gather.codegen_from(_amici_config("measured")) == {"codegen_from": "compiled"}
    assert gather.codegen_from(_amici_config(None)) == {}  # before December 2026


# --------------------------------------------------------------------------- #
# AMICI's import runs serially
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("before", [None, "8"])
def test_every_build_imports_serially_whatever_the_environment_says(sbml, tmp_path,
                                                                    monkeypatch, before):
    if before is None:
        monkeypatch.delenv(amici_cache.IMPORT_NPROCS_VAR, raising=False)
    else:
        monkeypatch.setenv(amici_cache.IMPORT_NPROCS_VAR, before)
    seen = []

    class Watching(Compiler):
        def __call__(self, module, outdir):
            seen.append(os.environ.get(amici_cache.IMPORT_NPROCS_VAR))
            super().__call__(module, outdir)

    amici_cache.configure(tmp_path / "cache")
    b = _build(sbml, Watching())
    assert seen == ["1"] and not b.hit
    assert os.environ.get(amici_cache.IMPORT_NPROCS_VAR) == before  # put back after it
    (entry,) = [p for p in (tmp_path / "cache" / amici_cache.SUBDIR).iterdir() if p.is_dir()]
    rec = json.loads((entry / "BUILD.json").read_text())
    assert rec["parallelism"]["amici_import_nprocs"] == "1"
    # Not a key part: the key is the one of a build with the variable unset.
    monkeypatch.delenv(amici_cache.IMPORT_NPROCS_VAR, raising=False)
    assert _build(sbml, Watching()).hit and seen == ["1"]
    # A build without a store imports serially too.
    amici_cache.configure(None)
    _build(sbml, Watching())
    assert seen == ["1", "1"]


@pytest.mark.parametrize("value, parallel", [(None, False), ("", False), ("1", False), (1, False),
                                             ("8", True), (36, True), ("all", True)])
def test_a_parallel_import_is_any_stated_number_but_one(value, parallel):
    assert amici_cache.parallel_import(value) is parallel


@pytest.mark.integration
def test_amicis_import_pool_does_not_differentiate_as_its_importer_does():
    """Why every build imports serially: AMICI's pool workers lack its Pow-derivative
    patch. If this fails, the pinned AMICI applies it there too: check that a parallel
    import makes the same builds (docs/BUILD_NOTES.md) before letting one run."""
    pytest.importorskip("amici")
    code = (REPO / "tests" / "amici_pool_derivative.py")
    out = subprocess.run([sys.executable, str(code)], capture_output=True, text=True,
                         timeout=600, check=True).stdout.strip().splitlines()[-1]
    assert json.loads(out) == {"importer_patched": True, "workers_patched": [False, False],
                               "worker_divides_by_x": True, "importer_divides_by_x": False}


# --------------------------------------------------------------------------- #
# tools/amici_cache_import.py
# --------------------------------------------------------------------------- #
def _tool():
    spec = importlib.util.spec_from_file_location("amici_cache_import",
                                                  REPO / "tools" / "amici_cache_import.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def long_build(tmp_path) -> Path:
    """A build made outside a job, as the long compiles leave one."""
    src = tmp_path / "long-build"
    Compiler()("bench_model", src / "amici_model")
    (src / "model.xml").write_text(SBML, encoding="utf-8")
    (src / "BUILD.json").write_text(json.dumps({
        "sbml2amici": {"model_name": "bench_model", "generate_sensitivity_code": False},
        "amici": "1.2.0 + test", "compile_seconds": 80872.7, "host_cpu": "Long CPU",
        "built": "2026-12-05T13:51:08-0700",
        "parallelism": {"amici_import_nprocs": "1"}}), encoding="utf-8")
    return src


def _point_tool_at(tool, monkeypatch, sbml: Path, options: dict):
    monkeypatch.setattr(tool, "wanted", lambda cap, problem, ctx: (sbml, "bench_model", options))
    monkeypatch.setattr(tool, "build_compiler", lambda src: "g++ (test) 14.2.0")
    monkeypatch.setattr(amici_cache, "python_abi", lambda: ".cpython-312-x86_64-linux-gnu.so")


def _args(long_build, cache, *extra):
    return [str(long_build), "--problem", "kinetic_proofreading_hlavacek2001",
            "--problems", str(REPO / "problems"), "--cache", str(cache), "--no-load", *extra]


def test_the_import_tool_stores_a_matching_long_build(long_build, sbml, tmp_path,
                                                      monkeypatch, capsys):
    tool = _tool()
    _point_tool_at(tool, monkeypatch, sbml, {"generate_sensitivity_code": False})
    cache = tmp_path / "cache"
    assert tool.main(_args(long_build, cache, "--dry-run")) == 0
    assert "would store it" in capsys.readouterr().out and not cache.exists()
    par = {"amici_parallel_compile": "", "pinned_cpu": None, "exclusive_node": True}
    rec = json.loads((long_build / "BUILD.json").read_text())
    rec.pop("parallelism")  # stated at import instead
    (long_build / "BUILD.json").write_text(json.dumps(rec))
    par["amici_import_nprocs"] = "1"
    assert tool.main(_args(long_build, cache, "--parallelism", json.dumps(par))) == 0
    (entry,) = [p for p in (cache / amici_cache.SUBDIR).iterdir() if p.is_dir()]
    rec = json.loads((entry / "BUILD.json").read_text())
    assert rec["compile_seconds"] == 80872.7 and rec["cpu_model"] == "Long CPU"
    assert rec["built"] == "2026-12-05T13:51:08-0700" and rec["imported_from"]["host_cpu"]
    assert rec["parallelism"] == {**par, "source": "stated at import"}
    assert rec["assumed_from_import_environment"] == ["tools", "build_env"]
    assert not (entry / "amici_model" / "bench_model" / "lib64").exists()
    assert not (entry / "amici_model" / "build_model_ext").exists()
    # A job with this SBML and these options now hits it, with the long compile's seconds.
    amici_cache.configure(cache)
    b = _build(sbml, Compiler())
    assert b.hit and b.compile_seconds == 80872.7 and b.module_dir == entry / "amici_model"
    assert b.fields()["codegen_build"]["parallelism"]["exclusive_node"] is True


def test_the_import_tool_replaces_an_incomplete_entry(long_build, sbml, tmp_path,
                                                      monkeypatch):
    tool = _tool()
    _point_tool_at(tool, monkeypatch, sbml, {"generate_sensitivity_code": False})
    cache = tmp_path / "cache"
    assert tool.main(_args(long_build, cache)) == 0
    (entry,) = [p for p in (cache / amici_cache.SUBDIR).iterdir() if p.is_dir()]
    (entry / "BUILD.json").unlink()  # an interrupted copy
    assert tool.main(_args(long_build, cache)) == 0
    assert amici_cache.read_build(entry)["compile_seconds"] == 80872.7


def test_the_import_tool_uses_the_store_jobs_use(long_build, sbml, tmp_path, monkeypatch):
    tool = _tool()
    _point_tool_at(tool, monkeypatch, sbml, {"generate_sensitivity_code": False})
    monkeypatch.setenv(amici_cache.ENV_VAR, str(tmp_path / "named"))
    assert tool.main(_args(long_build, tmp_path / "cache")) == 0
    assert any((tmp_path / "named").iterdir()) and not (tmp_path / "cache").exists()
    monkeypatch.setenv(amici_cache.ENV_VAR, "off")
    assert tool.main(_args(long_build, tmp_path / "cache")) == 1


@pytest.mark.parametrize("where", ["BUILD.json", "--parallelism", "settings", "result.json",
                                   "unstated", "disagree"])
def test_the_import_tool_refuses_a_build_whose_import_ran_in_parallel(long_build, sbml,
                                                                      tmp_path, monkeypatch,
                                                                      capsys, where):
    tool = _tool()
    _point_tool_at(tool, monkeypatch, sbml, {"generate_sensitivity_code": False})
    rec = json.loads((long_build / "BUILD.json").read_text())
    extra = []
    if where == "BUILD.json":
        rec["parallelism"] = {"amici_parallel_compile": "", "amici_import_nprocs": 36}
    elif where == "settings":
        rec["settings"] = {"AMICI_IMPORT_NPROCS": "36"}
    elif where == "result.json":  # a long compile's own record, beside the build
        (long_build / "result.json").write_text(json.dumps(
            {"settings": {"AMICI_IMPORT_NPROCS": "36"}}))
    elif where == "unstated":
        rec.pop("parallelism")
    elif where == "disagree":  # BUILD.json says serial, the import says parallel
        extra = ["--parallelism", json.dumps({"amici_import_nprocs": "36"})]
    else:
        rec.pop("parallelism")
        extra = ["--parallelism", json.dumps({"amici_import_nprocs": "36"})]
    (long_build / "BUILD.json").write_text(json.dumps(rec))
    assert tool.main(_args(long_build, tmp_path / "cache", *extra)) == 1
    err = capsys.readouterr().err
    assert ("nothing says how its import ran" if where == "unstated" else
            "its import ran in parallel (AMICI_IMPORT_NPROCS from") in err
    assert not (tmp_path / "cache").exists()
    # Stated serial everywhere, it is stored.
    rec.pop("settings", None)
    (long_build / "result.json").unlink(missing_ok=True)
    rec["parallelism"] = {"amici_parallel_compile": "", "amici_import_nprocs": "1"}
    (long_build / "BUILD.json").write_text(json.dumps(rec))
    assert tool.main(_args(long_build, tmp_path / "cache")) == 0


def test_the_import_tool_refuses_a_build_a_job_would_not_make(long_build, tmp_path,
                                                              monkeypatch, capsys):
    tool = _tool()
    other = tmp_path / "now.xml"
    other.write_text(SBML.replace("m", "n"), encoding="utf-8")
    _point_tool_at(tool, monkeypatch, other, {"generate_sensitivity_code": False,
                                              "compute_conservation_laws": False})
    rc = tool.main(_args(long_build, tmp_path / "cache"))
    err = capsys.readouterr().err
    assert rc == 1 and "refused" in err
    assert "inputs.sbml:" in err and "options.compute_conservation_laws: None != False" in err
    assert not (tmp_path / "cache").exists()


# --------------------------------------------------------------------------- #
# Real AMICI builds, stored and imported again
# --------------------------------------------------------------------------- #
def _selftest_sbml() -> str:
    from bench.cli import _AMICI_SELFTEST

    return _AMICI_SELFTEST.split('SBML = """', 1)[1].split('"""', 1)[0]


@pytest.mark.integration
def test_a_real_amici_build_is_reused(tmp_path, monkeypatch):
    pytest.importorskip("amici")
    monkeypatch.undo()  # this environment's own AMICI, compiler and tools
    from bench.capabilities import ode

    amici_cache.configure(tmp_path / "cache")
    proto = {"t_start": 0.0, "t_end": 1.0, "n_steps": 2, "rtol": 1e-8, "atol": 1e-10}
    runs = []
    for job in ("a", "b"):
        sbml = tmp_path / job / "model.xml"
        sbml.parent.mkdir()
        sbml.write_text(_selftest_sbml(), encoding="utf-8")
        eng = ode.AmiciODE(sbml, ["A", "B"], {"A": "A", "B": "B"}, proto)
        runs.append((eng.config(), eng.run()))
    (first, x1), (second, x2) = runs
    assert first["codegen_cache_hit"] is False and second["codegen_cache_hit"] is True
    assert second["codegen_seconds"] == first["codegen_seconds"]
    assert second["codegen_seconds_source"] == "cache"
    np.testing.assert_array_equal(x1, x2)
    # The entry holds the package alone, and imports in a fresh process too.
    entry = tmp_path / "cache" / amici_cache.SUBDIR / second["codegen_build"]["key"]
    pkg = entry / "amici_model" / "bench_model"
    assert sorted(p.name for p in (entry / "amici_model").iterdir()) == ["bench_model"]
    assert not (pkg / "lib64").exists() and any(pkg.glob("_bench_model*.so"))
    code = ("import sys, amici; m = amici.import_model_module('bench_model', sys.argv[1])"
            ".get_model(); print(m.nx_rdata)")
    out = subprocess.run([sys.executable, "-c", code, str(entry / "amici_model")],
                         capture_output=True, text=True, timeout=300, check=True)
    assert out.stdout.strip().splitlines()[-1] == "2"
    amici_cache.configure(None)


@pytest.mark.integration
def test_a_broken_real_build_is_rebuilt(tmp_path, monkeypatch):
    pytest.importorskip("amici")
    monkeypatch.undo()
    from bench.capabilities import ode

    amici_cache.configure(tmp_path / "cache")
    proto = {"t_start": 0.0, "t_end": 1.0, "n_steps": 2, "rtol": 1e-8, "atol": 1e-10}
    engines = []
    for job in ("a", "b"):
        sbml = tmp_path / job / "model.xml"
        sbml.parent.mkdir()
        sbml.write_text(_selftest_sbml(), encoding="utf-8")
        if job == "b":  # the stored extension is gone (as if its build env were removed)
            key = engines[0].config()["codegen_build"]["key"]
            pkg = tmp_path / "cache" / amici_cache.SUBDIR / key / "amici_model" / "bench_model"
            for so in pkg.glob("_bench_model*.so"):
                so.write_bytes(b"not an ELF")
        engines.append(ode.AmiciODE(sbml, ["A", "B"], {"A": "A", "B": "B"}, proto))
    cfg = engines[1].config()
    assert cfg["codegen_cache_hit"] is False and cfg["codegen_build"]["replaced_broken_entry"]
    assert np.isfinite(engines[1].run()).all()
    amici_cache.configure(None)
