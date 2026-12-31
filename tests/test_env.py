"""Locating a source-built libRoadRunner via ``$BENCH_ROADRUNNER_PATH``.

On linux-aarch64 there is no libRoadRunner wheel or sdist, so the suite is
pointed at a from-source build with this variable (docs/BUILD_NOTES.md). The
logic mirrors the ``BENCH_GLIBC_ROOT`` tree lookup in ``test_fetch.py``: an env
var names an external artifact, and an absent or malformed one reads as "use the
pinned wheel" without error.
"""

from __future__ import annotations

import json
import sys

import pytest

from bench import env


def _mk_build(root, *, dist_info=True):
    """A minimal source-build layout: the package dir, optionally the dist-info."""
    (root / "roadrunner").mkdir(parents=True)
    (root / "roadrunner" / "__init__.py").write_text("", encoding="utf-8")
    if dist_info:
        d = root / "libroadrunner-2.11.0.dist-info"
        d.mkdir()
        (d / "METADATA").write_text(
            "Metadata-Version: 2.1\nName: libroadrunner\nVersion: 2.11.0\n", encoding="utf-8"
        )
    return root


def test_source_path_is_none_without_the_var(tmp_path, monkeypatch):
    monkeypatch.delenv("BENCH_ROADRUNNER_PATH", raising=False)
    assert env.roadrunner_source_path() is None


def test_source_path_is_none_when_the_var_names_no_package(tmp_path, monkeypatch):
    # A directory that exists but holds no ``roadrunner`` package is not a build;
    # treated as unset so a typo falls back to the pinned wheel, not a hard error.
    monkeypatch.setenv("BENCH_ROADRUNNER_PATH", str(tmp_path))
    assert env.roadrunner_source_path() is None


def test_source_path_resolves_a_real_build(tmp_path, monkeypatch):
    root = _mk_build(tmp_path / "site-packages")
    monkeypatch.setenv("BENCH_ROADRUNNER_PATH", str(root))
    assert env.roadrunner_source_path() == root


def test_ensure_on_path_prepends_once(tmp_path, monkeypatch):
    root = _mk_build(tmp_path / "site-packages")
    monkeypatch.setenv("BENCH_ROADRUNNER_PATH", str(root))
    monkeypatch.setattr(sys, "path", list(sys.path))  # isolate the edit
    env._ensure_roadrunner_on_path()
    env._ensure_roadrunner_on_path()  # idempotent
    assert sys.path.count(str(root)) == 1
    assert sys.path[0] == str(root)  # prepended, so the build wins


def test_ensure_on_path_is_a_noop_without_the_var(monkeypatch):
    monkeypatch.delenv("BENCH_ROADRUNNER_PATH", raising=False)
    before = list(sys.path)
    monkeypatch.setattr(sys, "path", list(sys.path))
    env._ensure_roadrunner_on_path()
    assert sys.path == before


def test_identity_records_the_source_when_set(tmp_path, monkeypatch):
    # The version still comes from importlib.metadata (the real libroadrunner the
    # test env has, or absent -> error); the point here is that ``source`` is
    # recorded so a source-built result is never mistaken for a wheel one.
    root = _mk_build(tmp_path / "site-packages")
    monkeypatch.setenv("BENCH_ROADRUNNER_PATH", str(root))
    monkeypatch.setattr(sys, "path", list(sys.path))
    env.roadrunner_identity.cache_clear()
    try:
        ident = env.roadrunner_identity()
    finally:
        env.roadrunner_identity.cache_clear()
    assert ident["source"] == str(root)


def test_identity_omits_source_when_unset(monkeypatch):
    monkeypatch.delenv("BENCH_ROADRUNNER_PATH", raising=False)
    env.roadrunner_identity.cache_clear()
    try:
        ident = env.roadrunner_identity()
    finally:
        env.roadrunner_identity.cache_clear()
    assert "source" not in ident


def test_copasi_identity_reports_both_versions(monkeypatch):
    # COPASI's version string is the python-copasi package (the native engine);
    # basico is the pure-Python wrapper the adapter calls. Both from metadata.
    import importlib.metadata as md

    versions = {"python-copasi": "4.48.311", "copasi-basico": "0.92"}
    monkeypatch.setattr(md, "version", lambda name: versions[name])
    env.copasi_identity.cache_clear()
    try:
        ident = env.copasi_identity()
    finally:
        env.copasi_identity.cache_clear()
    assert ident == {"version": "4.48.311", "basico": "0.92"}


def test_copasi_identity_reports_absence_as_an_error(monkeypatch):
    # A missing package is a broken environment (it is pinned); identity records
    # version=None plus the error, which the doctor turns into a FAIL.
    import importlib.metadata as md

    def _absent(name):
        raise md.PackageNotFoundError(name)

    monkeypatch.setattr(md, "version", _absent)
    env.copasi_identity.cache_clear()
    try:
        ident = env.copasi_identity()
    finally:
        env.copasi_identity.cache_clear()
    assert ident["version"] is None
    assert "PackageNotFoundError" in ident["error"]


class _FakeDist:
    """An installed distribution, as importlib.metadata.distribution returns it."""

    def __init__(self, version, files=None):
        self.version = version
        self._files = files or {}

    def read_text(self, name):
        return self._files.get(name)


def _amici_identity_of(monkeypatch, dist):
    import importlib.metadata as md

    def _distribution(name):
        if name != "amici":
            raise md.PackageNotFoundError(name)
        return dist

    monkeypatch.setattr(md, "distribution", _distribution)
    env.amici_identity.cache_clear()
    try:
        return env.amici_identity()
    finally:
        env.amici_identity.cache_clear()


# What uv/pixi write for the pinned git dependency (PEP 610).
_PATCHED_COMMIT = "f9f0dfe35e1299145da0379797f565e71eed5e5d"


def _git_direct_url(commit=_PATCHED_COMMIT, tag="v1.2.0-bench.2"):
    vcs = {"vcs": "git", "requested_revision": tag}
    if commit:
        vcs["commit_id"] = commit
    return json.dumps({"url": "https://github.com/wshlavacek/AMICI.git", "vcs_info": vcs,
                       "subdirectory": "python/sdist"})


def test_amici_from_pypi_is_named_by_its_version(monkeypatch):
    # An install from a package index (the environment's: AMICI 1.3.0) writes no
    # direct_url.json: the version names it.
    ident = _amici_identity_of(monkeypatch, _FakeDist("1.3.0"))
    assert ident == {"version": "1.3.0"}
    monkeypatch.setattr(env, "amici_identity", lambda: ident)
    assert env.amici_version() == "1.3.0"


_BACKPORTS = ("AMICI-dev/AMICI#3566", "AMICI-dev/AMICI#3615", "AMICI-dev/AMICI#3627")


def test_the_environment_pins_no_patched_amici_build():
    # 1.3.0 carries every fix the fork backported: no fork commit is named any more.
    assert env.AMICI_BACKPORTS == {}


def test_a_patched_amici_is_named_by_its_git_source_never_as_the_release(monkeypatch):
    # A fork's tag (as the environment pinned before 1.3.0) keeps the release's
    # version.txt, so the version reads 1.2.0; the install's direct_url.json says it
    # is 1.2.0 plus backported fixes, from where.
    monkeypatch.setitem(env.AMICI_BACKPORTS, _PATCHED_COMMIT, _BACKPORTS)
    ident = _amici_identity_of(monkeypatch, _FakeDist(
        "1.2.0", {"direct_url.json": _git_direct_url()}))
    label = "1.2.0 + backported fixes (wshlavacek/AMICI v1.2.0-bench.2, f9f0dfe3)"
    assert ident == {
        "version": "1.2.0",
        "source": {"url": "https://github.com/wshlavacek/AMICI.git", "vcs": "git",
                   "tag": "v1.2.0-bench.2", "commit": _PATCHED_COMMIT,
                   "subdirectory": "python/sdist"},
        "patched": True,
        "backports": ["AMICI-dev/AMICI#3566", "AMICI-dev/AMICI#3615",
                      "AMICI-dev/AMICI#3627"],
        "label": label,
    }
    monkeypatch.setattr(env, "amici_identity", lambda: ident)
    assert env.amici_version() == label


def test_amici_from_another_commit_is_not_called_the_backported_fixes(monkeypatch):
    ident = _amici_identity_of(monkeypatch, _FakeDist(
        "1.2.0", {"direct_url.json": _git_direct_url(commit="0123456789ab" * 3, tag="main")}))
    assert ident["patched"] is True and ident["backports"] is None
    assert ident["label"] == "1.2.0 + unreleased changes (wshlavacek/AMICI main, 01234567)"


def test_amici_from_git_without_a_commit_cannot_be_identified(monkeypatch):
    # Such a build must never be keyed or shown as the release it reports.
    ident = _amici_identity_of(monkeypatch, _FakeDist(
        "1.2.0", {"direct_url.json": _git_direct_url(commit=None)}))
    assert ident["label"] is None and "records no commit" in ident["error"]
    monkeypatch.setattr(env, "amici_identity", lambda: ident)
    assert env.amici_version() is None


def test_amici_built_from_a_local_directory_says_so(monkeypatch):
    ident = _amici_identity_of(monkeypatch, _FakeDist("1.2.0", {"direct_url.json": json.dumps(
        {"url": "file:///src/AMICI/python/sdist", "dir_info": {"editable": True}})}))
    assert ident["source"] == {"url": "file:///src/AMICI/python/sdist", "editable": True}
    assert ident["label"] == "1.2.0 (built from file:///src/AMICI/python/sdist)"


@pytest.mark.parametrize("text", ["", "not json", "[1, 2]", json.dumps({"vcs_info": {}})])
def test_amici_identity_ignores_an_unreadable_direct_url(monkeypatch, text):
    ident = _amici_identity_of(monkeypatch, _FakeDist("1.2.0", {"direct_url.json": text}))
    assert ident == {"version": "1.2.0"}


def test_the_label_names_a_git_build_by_what_it_carries(monkeypatch):
    def label():
        return env.amici_label("1.2.0", "https://github.com/wshlavacek/AMICI.git",
                               "v1.2.0-bench.2", _PATCHED_COMMIT)

    # The fork the environment pinned before 1.3.0 is no longer a known commit.
    assert label() == "1.2.0 + unreleased changes (wshlavacek/AMICI v1.2.0-bench.2, f9f0dfe3)"
    monkeypatch.setitem(env.AMICI_BACKPORTS, _PATCHED_COMMIT, _BACKPORTS)
    assert label() == "1.2.0 + backported fixes (wshlavacek/AMICI v1.2.0-bench.2, f9f0dfe3)"


def test_amici_identity_reports_absence_as_an_error(monkeypatch):
    import importlib.metadata as md

    def _absent(name):
        raise md.PackageNotFoundError(name)

    monkeypatch.setattr(md, "distribution", _absent)
    env.amici_identity.cache_clear()
    try:
        ident = env.amici_identity()
    finally:
        env.amici_identity.cache_clear()
    assert ident["version"] is None
    assert "PackageNotFoundError" in ident["error"]


# --------------------------------------------------------------------------- #
# The network-free reference: NFsim through BNG2.pl
# --------------------------------------------------------------------------- #
def _bng_dist(root):
    """A BioNetGen layout: BNG2.pl, Perl2/, a marker, and the two launched binaries."""
    (root / "bin").mkdir(parents=True)
    (root / "Perl2").mkdir()
    (root / "BNG2.pl").write_text("#!/usr/bin/perl\n")
    (root / ".bench-fetch.json").write_text('{"version": "2.9.3"}')
    for name in ("NFsim", "run_network", "sundials-config"):
        (root / "bin" / name).write_text("binary")
    return root


def test_without_a_loader_swap_bng2pl_runs_the_distribution_itself(tmp_path, monkeypatch):
    root = _bng_dist(tmp_path / "BioNetGen-2.9.3")
    monkeypatch.setenv("BNGPATH", str(root))
    monkeypatch.setattr(env, "run_network_launch", lambda: [])
    assert env.bng_launch_tree(tmp_path / "tree") == root
    assert not (tmp_path / "tree").exists()


def test_the_launch_tree_wraps_nfsim_and_run_network_in_the_loader(tmp_path, monkeypatch):
    root = _bng_dist(tmp_path / "BioNetGen-2.9.3")
    monkeypatch.setenv("BNGPATH", str(root))
    monkeypatch.setattr(env, "run_network_launch",
                        lambda: ["/g/ld.so", "--library-path", "/g/lib64:/g/usr lib64"])
    tree = env.bng_launch_tree(tmp_path / "tree")
    assert tree == tmp_path / "tree"
    # Everything else is the distribution itself, through a symlink.
    for name in ("BNG2.pl", "Perl2", ".bench-fetch.json"):
        assert (tree / name).is_symlink() and (tree / name).resolve() == (root / name).resolve()
    assert (tree / "bin" / "sundials-config").resolve() == (root / "bin" / "sundials-config")
    for name in ("NFsim", "run_network"):
        wrapper = tree / "bin" / name
        assert not wrapper.is_symlink() and wrapper.stat().st_mode & 0o111
        text = wrapper.read_text()
        assert text.startswith("#!/bin/sh\n")
        assert f"exec /g/ld.so --library-path '/g/lib64:/g/usr lib64' {root / 'bin' / name} \"$@\"" \
            in text
    # The binaries themselves are untouched.
    assert (root / "bin" / "NFsim").read_text() == "binary"
    # Rebuilt on every call, so it follows the loader.
    monkeypatch.setattr(env, "run_network_launch", lambda: ["/h/ld.so", "--library-path", "/h"])
    env.bng_launch_tree(tree)
    assert "/h/ld.so" in (tree / "bin" / "NFsim").read_text()


@pytest.mark.parametrize("bng, nfsim", [("2.9.7", "2.0.3"), ("2.9.6", "2.0.2"),
                                   ("2.9.5", "2.0.1"), ("2.9.4", "2.0.1"), ("2.9.3", "1.14.3")])
def test_nfsim_identity_is_the_binary_bioNetGen_bundles(tmp_path, monkeypatch, bng, nfsim):
    # 2.9.7 is the pinned release (NFsim 2); older ones are for comparison runs.
    root = _bng_dist(tmp_path / f"BioNetGen-{bng}")
    monkeypatch.setenv("BNGPATH", str(root))
    monkeypatch.setattr(env, "bionetgen_identity", lambda: {"version": bng})
    env.nfsim_identity.cache_clear()
    try:
        ident = env.nfsim_identity()
        assert ident["version"] == nfsim and ident["bundled_with"] == f"BioNetGen {bng}"
        assert ident["path"] == str(root / "bin" / "NFsim") and len(ident["sha256"]) == 64
    finally:
        env.nfsim_identity.cache_clear()


@pytest.mark.parametrize("version, flag", [
    ("2.9.7", ["--on-the-fly"]), ("2.10.0", ["--on-the-fly"]), ("3.0", ["--on-the-fly"]),
    ("2.9.6", []), ("2.9.3", []), (None, []), ("unknown", [])])
def test_run_network_is_given_on_the_fly_only_where_it_takes_the_flag(monkeypatch, version,
                                                                        flag):
    # BioNetGen 2.9.7's run_network asks about edge species only with --on-the-fly, which
    # BNG2.pl passes (bionetgen#394); an older one refuses it as an unknown long option.
    monkeypatch.setattr(env, "bionetgen_identity", lambda: {"version": version})
    assert env.run_network_on_the_fly() == flag


# --- compiled bytecode (python_bytecode) --------------------------------------


def _bytecode_pkg(root, name="pkg_bc"):
    d = root / name
    d.mkdir(parents=True)
    (d / "__init__.py").write_text("X = 1\n", encoding="utf-8")
    (d / "mod.py").write_text("Y = 2\n", encoding="utf-8")
    return d


def test_bytecode_identity_counts_only_a_current_pyc(tmp_path, monkeypatch):
    d = _bytecode_pkg(tmp_path)
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.setattr(sys, "pycache_prefix", None)
    monkeypatch.setattr(env, "BYTECODE_PACKAGES", ("pkg_bc", "no_such_pkg_bc"))
    ident = env.bytecode_identity()
    # A package that is not installed is left out, not counted as uncompiled.
    assert ident["packages"] == {"pkg_bc": {"modules": 2, "compiled": 0}}
    assert env.bytecode_gaps(ident) == {"pkg_bc": (0, 2)}

    assert env.precompile([tmp_path], workers=1) == []
    ident = env.bytecode_identity()
    assert ident["packages"]["pkg_bc"] == {"modules": 2, "compiled": 2}
    assert env.bytecode_gaps(ident) == {}

    # An edited source leaves its .pyc stale: an import compiles it again, so it
    # does not count as compiled.
    (d / "mod.py").write_text("Y = 3  # edited\n", encoding="utf-8")
    assert env.bytecode_identity()["packages"]["pkg_bc"]["compiled"] == 1


def test_bytecode_identity_records_whether_this_process_writes_bytecode(monkeypatch):
    monkeypatch.setattr(env, "BYTECODE_PACKAGES", ())
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    assert env.bytecode_identity()["writes"] is False
    monkeypatch.setattr(sys, "dont_write_bytecode", False)
    assert env.bytecode_identity()["writes"] is True


def test_precompile_names_a_file_that_will_not_compile(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "pycache_prefix", None)
    _bytecode_pkg(tmp_path)
    bad = tmp_path / "pkg_bc" / "bad.py"
    bad.write_text("def (:\n", encoding="utf-8")
    assert env.precompile([tmp_path], workers=1) == [str(bad)]


def test_precompile_writes_where_imports_look(tmp_path, monkeypatch):
    """Under PYTHONPYCACHEPREFIX the bytecode goes to the prefix, where an import
    (and bytecode_identity) looks for it, and the package directory stays clean."""
    d = _bytecode_pkg(tmp_path / "site")
    monkeypatch.syspath_prepend(str(tmp_path / "site"))
    monkeypatch.setattr(sys, "pycache_prefix", str(tmp_path / "prefix"))
    monkeypatch.setattr(env, "BYTECODE_PACKAGES", ("pkg_bc",))
    assert env.precompile([tmp_path / "site"], workers=1) == []
    assert env.bytecode_identity()["packages"]["pkg_bc"] == {"modules": 2, "compiled": 2}
    assert not (d / "__pycache__").exists()


def test_cmd_precompile_reports_and_fails_on_what_is_left(tmp_path, monkeypatch, capsys):
    from bench import cli

    _bytecode_pkg(tmp_path)
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.setattr(sys, "pycache_prefix", None)
    monkeypatch.setattr(env, "BYTECODE_PACKAGES", ("pkg_bc",))
    monkeypatch.setattr(env, "site_package_dirs", lambda: [tmp_path])
    assert cli.cmd_precompile(None) == 0
    out = capsys.readouterr().out
    assert "pkg_bc: 2 of 2 modules compiled (was 0)" in out
    assert "OK   every engine package imports from bytecode" in out

    (tmp_path / "pkg_bc" / "bad.py").write_text("def (:\n", encoding="utf-8")
    assert cli.cmd_precompile(None) == 1
    out = capsys.readouterr().out
    assert "1 files would not compile" in out and "FAIL still uncompiled: pkg_bc 2/3" in out
