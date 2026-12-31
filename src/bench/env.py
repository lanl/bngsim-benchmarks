"""What a job ran on: the bngsim build, the reference engines, and the machine.

Every result records ``environment()``. The parts that decide whether an old
result still stands (``fingerprint``) are a subset: the bngsim build, BioNetGen,
the harness, and for timing jobs the node type. A reference engine used by only
some capabilities (libRoadRunner, for the SBML engines) is recorded here but
kept out of the global fingerprint and keyed instead inside the job definition
of the capabilities that use it, so changing it cannot stale a result that never
touched it.
"""

from __future__ import annotations

import json
import os
import platform
import re
import shutil
import socket
import subprocess
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path
from typing import Any

from . import __version__
from .fetch import (
    FETCH_MARKER,
    GLIBC_MARKER,
    GLIBC_TAG,
    sha256_file,
)

# Set in every job's environment: a timing job measures one thread unless it
# measures parallelism on purpose (docs/DESIGN.md section 7).
SINGLE_THREAD_ENV = {
    "OMP_NUM_THREADS": "1",
    "OPENBLAS_NUM_THREADS": "1",
    "MKL_NUM_THREADS": "1",
    "VECLIB_MAXIMUM_THREADS": "1",
    "NUMEXPR_NUM_THREADS": "1",
}

# Forced in every job's environment, whatever the caller set. Without
# BNGSIM_CODEGEN_STRICT, a compiled-code build that fails falls back to the
# interpreter with only a warning, so a job could time or check the interpreter
# without knowing; with it, the job fails and says why (bngsim >= 0.17.1).
# BNGSIM_CODEGEN_JIT=cc keeps the compiled code bngsim's C compiler build: from
# 0.19.0, a toolchain that cannot build falls back to the in-process MIR JIT
# instead (bngsim issue #1852), which BNGSIM_CODEGEN_STRICT does not catch, so a
# broken compiler would silently change the backend a job measures.
HARNESS_ENV = {
    "BNGSIM_CODEGEN_STRICT": "1",
    "BNGSIM_CODEGEN_JIT": "cc",
}


def codegen_timeout_env(budget: float) -> dict[str, str]:
    """``BNGSIM_CODEGEN_TIMEOUT`` for a run under a wall of ``budget`` seconds.

    bngsim's codegen has a compile wall of its own (600 s by default), and the
    harness has one around the whole run: the per-engine budget of a correctness
    job, the worker's own timeout otherwise. Two nested walls stopped a build that
    the outer one would have allowed -- a 15.6 MB generated source compiles in about
    950 s on the one core a worker is pinned to, well inside the 1200 s per-engine
    budget, and bngsim stopped it at 600 s (#278). So the inner wall is set to the
    outer one: whoever is enforcing the budget stops the work, and a build that is
    genuinely too slow is reported as that budget running out, naming the stage.
    """
    return {"BNGSIM_CODEGEN_TIMEOUT": repr(float(budget))} if budget > 0 else {}


def _read(path: str) -> str | None:
    try:
        return Path(path).read_text(encoding="utf-8").strip()
    except OSError:
        return None


def _run(cmd: list[str]) -> str | None:
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=10, check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout.strip() if out.returncode == 0 else None


@lru_cache(maxsize=1)
def bngsim_identity() -> dict[str, Any]:
    """Version and compiled build commit of the installed bngsim.

    The version string alone cannot identify a build: a development build
    reports the version of the last release. The build commit can.
    """
    try:
        import bngsim
    except Exception as exc:  # noqa: BLE001 - any import failure means "absent"
        return {"version": None, "build_commit": None, "error": f"{type(exc).__name__}: {exc}"}
    ident: dict[str, Any] = {"version": getattr(bngsim, "__version__", None), "build_commit": None}
    try:
        from bngsim import _build_provenance

        summary = _build_provenance.summary()
        ident["build_commit"] = summary.get("commit")
        ident["stale"] = summary.get("stale")
    except Exception as exc:  # noqa: BLE001
        ident["error"] = f"build provenance unavailable: {type(exc).__name__}: {exc}"
    return ident


def _compiler_version(command: list[str]) -> str | None:
    """The first line ``<compiler> --version`` prints, or None."""
    out = _run([*command, "--version"])
    return out.splitlines()[0].strip() if out else None


@lru_cache(maxsize=1)
def bngsim_build_features() -> dict[str, Any]:
    """What the installed bngsim wheel was built with, for the record. ``features``: each of
    ``bngsim.capabilities()["features"]`` (``mir``, ``klu``, ``lapack_dense``, ...)
    and whether this install has it; ``codegen_compiler``: the C compiler bngsim's
    code generation builds with here (``CC``, else ``cc``), by its executable's
    name and the first line of its ``--version``. Each part is left out, with
    the reason under ``features_error`` / ``codegen_compiler_error``, when it
    cannot be read. Read once per process. Not itself part of a freshness key (the
    build commit names the build, ``bngsim_identity``), but the settings sweeps read
    ``features`` into their jobs' definitions (``bngsim_settings._features``): an
    alternative a build lacks is listed there as unavailable, so on a build without
    ``mir`` or ``klu`` those jobs' keys differ."""
    out: dict[str, Any] = {}
    try:
        import bngsim

        caps = bngsim.capabilities()
        out["features"] = {str(k): bool(v) for k, v in sorted((caps.get("features") or {}).items())}
    except Exception as exc:  # noqa: BLE001 - recorded, never required
        out["features_error"] = f"{type(exc).__name__}: {exc}"[:300]
    try:
        from bngsim import _codegen

        command = list(_codegen._find_c_compiler())
        out["codegen_compiler"] = {
            # The executable's name, not its path (which names this machine).
            "command": " ".join([Path(command[0]).name, *command[1:]]),
            "version": _compiler_version(command),
        }
    except Exception as exc:  # noqa: BLE001 - recorded, never required
        out["codegen_compiler_error"] = f"{type(exc).__name__}: {exc}"[:300]
    return out


def roadrunner_source_path() -> Path | None:
    """A source-built libRoadRunner to use instead of an installed wheel, or ``None``.

    ``$BENCH_ROADRUNNER_PATH`` names the ``site-packages`` directory of a
    from-source build (the ``roadrunner`` package plus its synthesized
    ``libroadrunner-*.dist-info``). On a platform PyPI covers (linux-64,
    osx-arm64) the wheel is pinned in ``pixi.toml`` and this is unset; on
    linux-aarch64, where there is no wheel or sdist, the suite is pointed at a
    build (see ``docs/BUILD_NOTES.md``). This mirrors how ``BNGPATH`` names the
    external run_network build and ``BENCH_GLIBC_ROOT`` the loader tree: the
    tracked environment stays portable, and the one unprovided artifact is
    located by an env var. ``None`` when the var is unset or names nothing
    importable.
    """
    value = os.environ.get("BENCH_ROADRUNNER_PATH")
    if not value:
        return None
    root = Path(value)
    return root if (root / "roadrunner").is_dir() else None


def _ensure_roadrunner_on_path() -> None:
    """Put the ``$BENCH_ROADRUNNER_PATH`` build at the front of ``sys.path``.

    Idempotent, and in-process only: it edits this interpreter's ``sys.path``,
    never the environment the run_network subprocess inherits. Using ``sys.path``
    rather than ``$PYTHONPATH`` is deliberate -- on the ARM fleet the build notes
    require ``$PYTHONPATH`` to stay empty (x86 user-site numpy leaks onto the ARM
    interpreter through it), so the injection cannot ride on that variable.
    Prepended, not appended, so the build wins over any same-named package.
    """
    root = roadrunner_source_path()
    if root is None:
        return
    import sys

    s = str(root)
    if s not in sys.path:
        sys.path.insert(0, s)


@lru_cache(maxsize=1)
def roadrunner_identity() -> dict[str, Any]:
    """Version of the installed libRoadRunner, a reference ODE engine.

    The version is read from package metadata, so it does not pay the import.
    ``{version: None, error}`` when the package is absent -- the environment is
    pinned to install it, so that is a broken environment, reported as such.
    ``source`` is recorded when a ``$BENCH_ROADRUNNER_PATH`` build supplies it, so
    a result from a source build is never mistaken for one from the wheel.
    """
    _ensure_roadrunner_on_path()
    source = roadrunner_source_path()
    try:
        from importlib.metadata import version

        ident: dict[str, Any] = {"version": version("libroadrunner")}
    except Exception as exc:  # noqa: BLE001 - any failure means "absent/unreadable"
        ident = {"version": None, "error": f"{type(exc).__name__}: {exc}"}
    if source is not None:
        ident["source"] = str(source)
    return ident


@lru_cache(maxsize=1)
def copasi_identity() -> dict[str, Any]:
    """Versions of COPASI, a reference ODE engine driven through BASICO.

    ``version`` is COPASI itself (the ``python-copasi`` SWIG package that carries
    the native engine); ``basico`` is the pure-Python wrapper the adapter calls.
    Both read from package metadata without paying an import. ``{version: None,
    error}`` when absent -- the environment is pinned to install it, so that is a
    broken environment, reported as such.
    """
    try:
        from importlib.metadata import version

        ident: dict[str, Any] = {"version": version("python-copasi"),
                                 "basico": version("copasi-basico")}
    except Exception as exc:  # noqa: BLE001 - any failure means "absent/unreadable"
        ident = {"version": None, "error": f"{type(exc).__name__}: {exc}"}
    return ident


@lru_cache(maxsize=1)
def scipy_identity() -> dict[str, Any]:
    """The installed SciPy, the other engine of the SciPy sweeps
    (``capabilities/scipy_ode.py``), from package metadata without paying an import.
    ``{version: None, error}`` when absent -- the environment is pinned to install
    it, so that is a broken environment, reported as such."""
    try:
        from importlib.metadata import version

        return {"version": version("scipy")}
    except Exception as exc:  # noqa: BLE001 - any failure means "absent/unreadable"
        return {"version": None, "error": f"{type(exc).__name__}: {exc}"}


# AMICI builds the environment may pin that are not releases: a tag of a fork that is
# an AMICI release plus upstream fixes and nothing else, by the commit the tag names ->
# the upstream pull requests it backports. Such a build keeps the release's
# version.txt, so ``amici.__version__`` cannot tell it from the release; where it was
# installed from can (``amici_identity``). Empty while the environment pins a release
# (AMICI 1.3.0, from PyPI: see pixi.toml). Its last entry was wshlavacek/AMICI
# v1.2.0-bench.2 (f9f0dfe3), AMICI 1.2.0 plus AMICI-dev/AMICI#3566, #3615 and #3627,
# all three of which 1.3.0 carries; results keyed on that build keep its label.
AMICI_BACKPORTS: dict[str, tuple[str, ...]] = {}


def _direct_url(dist) -> dict[str, Any] | None:
    """An installed distribution's PEP 610 ``direct_url.json``, which the installer
    writes for a git, URL or local-directory install and not for one from a package
    index; ``None`` when there is none or it cannot be read."""
    try:
        text = dist.read_text("direct_url.json")
    except Exception:  # noqa: BLE001 - unreadable metadata means "not recorded"
        return None
    try:
        info = json.loads(text) if text else None
    except ValueError:
        return None
    return info if isinstance(info, dict) and info.get("url") else None


def _direct_url_source(info: dict[str, Any]) -> dict[str, Any]:
    """Where a ``direct_url.json`` says the distribution came from: for a git
    install, the repository, the tag (or other revision) asked for, the commit it
    resolved to, and the subdirectory built -- what a reader needs to build the same
    thing again."""
    out: dict[str, Any] = {"url": info["url"]}
    vcs = info.get("vcs_info")
    if isinstance(vcs, dict):
        out["vcs"] = vcs.get("vcs")
        out["tag"] = vcs.get("requested_revision")
        out["commit"] = vcs.get("commit_id")
    elif isinstance(info.get("dir_info"), dict):
        out["editable"] = bool(info["dir_info"].get("editable", False))
    elif isinstance(info.get("archive_info"), dict) and info["archive_info"].get("hash"):
        out["hash"] = info["archive_info"]["hash"]
    if info.get("subdirectory"):
        out["subdirectory"] = info["subdirectory"]
    return out


def _repo_name(url: str) -> str:
    """``https://github.com/wshlavacek/AMICI.git`` -> ``wshlavacek/AMICI``."""
    from urllib.parse import urlparse

    path = urlparse(url).path.strip("/")
    return path[:-4] if path.endswith(".git") else (path or url)


def amici_label(version: str, url: str, tag: str | None, commit: str) -> str:
    """What a result names an AMICI built from git: the release it is, what it adds,
    and where it came from, e.g. ``1.2.0 + backported fixes (wshlavacek/AMICI
    v1.2.0-bench.2, f9f0dfe3)`` (the fork the environment pinned before AMICI 1.3.0).
    "Backported fixes" for a commit in AMICI_BACKPORTS, "unreleased changes" for any
    other. Shared by ``amici_identity`` (from the install) and
    ``bench.staleness.pins`` (from pixi.toml and pixi.lock), so the two agree on what
    the environment pins."""
    what = "backported fixes" if commit in AMICI_BACKPORTS else "unreleased changes"
    where = " ".join(x for x in (_repo_name(url), tag) if x)
    return f"{version} + {what} ({where}, {commit[:8]})"


@lru_cache(maxsize=1)
def amici_identity() -> dict[str, Any]:
    """The installed AMICI, a reference ODE engine (CVODES): its version and, for a
    build that is not a release, what it is and where it came from.

    Read from package metadata without paying the import (which pulls in the
    compiled SWIG core). ``{version: None, error}`` when absent -- the environment
    is pinned to install it, so that is a broken environment, reported as such.

    The environment installs a release (AMICI 1.3.0, from PyPI: see ``pixi.toml``),
    which its version names. A build from git keeps the version of the release it
    started from, so the version alone would read as that release (as the fork the
    environment pinned before 1.3.0, 1.2.0 plus backported fixes, would have read as
    stock 1.2.0). For an install from git, ``source`` records the repository,
    tag, commit and subdirectory (from the distribution's ``direct_url.json``),
    ``patched`` is True, ``backports`` names the upstream pull requests the commit
    carries (AMICI_BACKPORTS; None for a commit the harness does not know) and
    ``label`` is what results name and are keyed on (``amici_version``). An install
    from git that does not record its commit cannot be identified: ``label`` is None
    and ``error`` says why. An install from a package index records its version
    only, which names it.
    """
    try:
        from importlib.metadata import distribution

        dist = distribution("amici")
        ident: dict[str, Any] = {"version": dist.version}
    except Exception as exc:  # noqa: BLE001 - any failure means "absent/unreadable"
        return {"version": None, "error": f"{type(exc).__name__}: {exc}"}
    info = _direct_url(dist)
    if info is None:
        return ident
    source = _direct_url_source(info)
    ident["source"] = source
    if source.get("vcs") == "git":
        ident["patched"] = True
        if not source.get("commit"):
            ident["label"] = None
            ident["error"] = ("installed from git, but its direct_url.json records no "
                              "commit, so the build cannot be identified")
            return ident
        backports = AMICI_BACKPORTS.get(source["commit"])
        ident["backports"] = list(backports) if backports else None
        ident["label"] = amici_label(ident["version"], source["url"], source.get("tag"),
                                     source["commit"])
    else:
        # A local directory or an archive: not a release, and no commit to name it by.
        ident["label"] = f"{ident['version']} (built from {source['url']})"
    return ident


def amici_version() -> str | None:
    """The AMICI a result names and is keyed on (a job's ``reference_versions``, an
    engine's ``config``): ``amici_identity``'s ``label`` for a build that is not a
    release (None when it cannot be identified), else its version."""
    ident = amici_identity()
    return ident["label"] if "label" in ident else ident.get("version")


# BioNetGen 3's PyPI distribution and import name: PyBioNetGen's, at a 3.x version.
BNG3_DIST = "bionetgen"


@lru_cache(maxsize=1)
def bng3_identity() -> dict[str, Any]:
    """Version of BioNetGen 3 (RuleWorld/BNG3), a reference ODE engine.

    Its PyPI package is ``bionetgen``, the name PyBioNetGen (BNG2's Python wrapper)
    has below 3.0, so a 2.x or 0.x ``bionetgen`` is not BNG3: reported as an error,
    as a missing package is. Read from package metadata, without the import (the
    adapter imports it where it runs). ``{version: None, error}`` when absent -- the
    environment is pinned to install it, so that is a broken environment.
    """
    try:
        from importlib.metadata import version

        v = version(BNG3_DIST)
    except Exception as exc:  # noqa: BLE001 - any failure means "absent/unreadable"
        return {"version": None, "error": f"{type(exc).__name__}: {exc}"}
    if not re.match(r"\s*([3-9]|\d{2,})\.", v):
        return {"version": None,
                "error": f"`{BNG3_DIST}` {v} is PyBioNetGen, not BioNetGen 3 (3.x)"}
    return {"version": v}


def bng3_version() -> str | None:
    """The BNG3 a result names and is keyed on (a job's ``reference_versions``)."""
    return bng3_identity().get("version")


def import_bng3():
    """Import and return BioNetGen 3's ``bionetgen`` module, refusing PyBioNetGen
    (which shares the import name) so it can never stand in for BNG3."""
    ident = bng3_identity()
    if not ident.get("version"):
        raise RuntimeError(f"BioNetGen 3 is not installed: {ident.get('error')}")
    import bionetgen

    return bionetgen


def catalyst_identity() -> dict[str, Any]:
    """Catalyst.jl as this checkout pins it (``juliaenv.pinned``): its version, Julia's,
    each package the project names (the solvers among them) and the lock file's sha256;
    ``error`` where the pinned copy is not installed."""
    from . import juliaenv

    ident = dict(juliaenv.pinned())
    problem = juliaenv.installed()
    return {**ident, "error": problem} if problem else ident


def catalyst_versions(project: Path | None = None) -> dict[str, str]:
    """What a job that runs Catalyst.jl is keyed on (its ``reference_versions``): its
    version, and the lock file that fixes the solvers it runs with and Julia itself.
    Read from ``project``'s lock file, this checkout's by default."""
    from . import juliaenv

    pinned = juliaenv.pinned(project or juliaenv.PROJECT)
    return {"catalyst": pinned["version"], "catalyst_environment": pinned["environment"]}


@lru_cache(maxsize=1)
def antimony_identity() -> dict[str, Any]:
    """Version of libantimony (the ``antimony`` package), which converts an
    ode-antimony member to Antimony at job time and back to SBML for the engines
    that read only SBML. Read from package metadata, without the import.
    ``{version: None, error}`` when absent."""
    try:
        from importlib.metadata import version

        ident: dict[str, Any] = {"version": version("antimony")}
    except Exception as exc:  # noqa: BLE001 - any failure means "absent/unreadable"
        ident = {"version": None, "error": f"{type(exc).__name__}: {exc}"}
    return ident


def _preload_libpython() -> None:
    """Make this interpreter's ``libpython`` findable by extensions that need it.

    libRoadRunner's wheel ships ``_roadrunner.so`` with ``NEEDED
    libpython3.x.so.1.0`` and a RUNPATH (``$ORIGIN:$ORIGIN/../lib64``) that does
    not point at the conda env's ``lib/``. conda's ``python`` is statically
    linked, so libpython is not already in the process, and the env's copy is not
    on the loader's search path -- the import then succeeds only on a host that
    happens to have a *system* libpython3.x (e.g. a developer box), and fails on a
    clean runner. Loading the env's own libpython with ``RTLD_GLOBAL`` puts its
    symbols in the global namespace and satisfies the dependency by soname,
    independent of the host. In-process, so it never touches the environment the
    ``run_network`` subprocess inherits. A no-op if the library is not found.
    """
    import ctypes
    import glob
    import sys
    import sysconfig

    libdir = sysconfig.get_config_var("LIBDIR")
    if not libdir:
        return
    ver = f"{sys.version_info.major}.{sys.version_info.minor}"
    # Prefer the versioned soname (``libpython3.12.so.1.0``) over the dev symlink.
    cands = sorted(glob.glob(os.path.join(libdir, f"libpython{ver}.so*")),
                   key=lambda p: (".so." not in p, p))
    for cand in cands:
        try:
            ctypes.CDLL(cand, mode=ctypes.RTLD_GLOBAL)
            return
        except OSError:
            continue


def import_roadrunner():
    """Import and return the ``roadrunner`` module, preloading libpython first.

    The single entry point every caller uses, so the libpython workaround and
    the ``$BENCH_ROADRUNNER_PATH`` injection both live in one place. See
    :func:`_preload_libpython` and :func:`_ensure_roadrunner_on_path`.
    """
    _ensure_roadrunner_on_path()
    _preload_libpython()
    import roadrunner

    return roadrunner


def bngpath() -> Path | None:
    value = os.environ.get("BNGPATH")
    return Path(value) if value else None


@lru_cache(maxsize=1)
def bionetgen_identity() -> dict[str, Any]:
    """Which BioNetGen distribution BNGPATH names, and whether it is the fetched one."""
    root = bngpath()
    if root is None:
        return {"bngpath": None, "error": "BNGPATH is not set"}
    ident: dict[str, Any] = {"bngpath": str(root)}
    if not (root / "BNG2.pl").exists():
        ident["error"] = f"no BNG2.pl under {root}"
        return ident
    marker = root / FETCH_MARKER
    if marker.exists():
        try:
            m = json.loads(marker.read_text(encoding="utf-8"))
            ident.update(version=m.get("version"), sha256=m.get("sha256"), fetched=True)
        except (OSError, ValueError):
            ident["fetched"] = False
    else:
        # Found, but not installed by `bench fetch-bionetgen`: usable, recorded as
        # unverified, and never the same fingerprint as the pinned copy.
        ident["fetched"] = False
        ident["version"] = _read(str(root / "VERSION"))
    return ident


def bng2_pl() -> Path:
    root = bngpath()
    if root is None:
        raise RuntimeError("BNGPATH is not set; run `pixi run fetch-bionetgen` and use `pixi run`")
    return root / "BNG2.pl"


def run_network_bin() -> Path:
    if _staged is not None:
        return _staged["bin"]
    root = bngpath()
    if root is None:
        raise RuntimeError("BNGPATH is not set; run `pixi run fetch-bionetgen` and use `pixi run`")
    return root / "bin" / "run_network"


# From BioNetGen 2.9.7, run_network's ssa and psa ask about a species no reaction
# consumes (``edgepop``, on stdout) and wait for the reply on stdin only when given
# ``--on-the-fly`` (bionetgen#394). BNG2.pl's simulate passes it for ssa and psa when
# the model has seed species and reaction rules (BNGAction.pm), as every BNGL the
# harness generates a network from has. Earlier run_networks always asked, and
# refuse the flag as an unknown long option.
RUN_NETWORK_ON_THE_FLY_SINCE = (2, 9, 7)


def _version_tuple(version: Any) -> tuple[int, ...] | None:
    m = re.match(r"\s*(\d+)\.(\d+)(?:\.(\d+))?", str(version or ""))
    return tuple(int(p or 0) for p in m.groups()) if m else None


def run_network_on_the_fly() -> list[str]:
    """``["--on-the-fly"]`` where BNGPATH's run_network takes the flag BNG2.pl passes
    a stochastic simulation of a rule-based model, else ``[]`` (an older or unknown
    distribution: run without it, as before)."""
    version = _version_tuple(bionetgen_identity().get("version"))
    return ["--on-the-fly"] if version and version >= RUN_NETWORK_ON_THE_FLY_SINCE else []


def glibc_root() -> Path | None:
    """The fetched newer-glibc tree, if one is configured and present.

    ``$BENCH_GLIBC_ROOT`` overrides; otherwise it is derived from BNGPATH, whose
    grandparent is the cache dir (``.cache/bionetgen/BioNetGen-x`` ->
    ``.cache/glibc/<tag>``). ``None`` when no such tree exists, which is the
    normal case on a machine whose own glibc loads run_network.
    """
    override = os.environ.get("BENCH_GLIBC_ROOT")
    if override:
        root = Path(override)
        return root if (root / GLIBC_MARKER).exists() else None
    bng = bngpath()
    if bng is None:
        return None
    root = bng.parent.parent / "glibc" / GLIBC_TAG
    return root if (root / GLIBC_MARKER).exists() else None


def _glibc_launch(root: Path | None = None) -> tuple[list[str], dict[str, Any]] | None:
    """The swapped-loader launch prefix and the marker it came from, or ``None``
    (of the tree at ``root``; by default the configured one, ``glibc_root``).

    The single source of truth for "is a usable loader swap configured": both the
    launch prefix (``run_network_launch``) and the recorded identity
    (``glibc_identity``) derive from it, so a result can never be labelled
    ``swapped`` while the binary in fact ran natively. ``None`` means no tree, an
    unreadable/incomplete marker, or a loader file that no longer exists -- every
    case in which no prefix can be built and the native loader is used.
    """
    root = glibc_root() if root is None else root
    if root is None:
        return None
    try:
        m = json.loads((root / GLIBC_MARKER).read_text(encoding="utf-8"))
        ld_so = root / m["ld_so"]
        libpath = os.pathsep.join(str(root / d) for d in m["library_path"])
    except (OSError, ValueError, KeyError):
        return None
    if not ld_so.exists():
        return None
    return [str(ld_so), "--library-path", libpath], m


@lru_cache(maxsize=1)
def glibc_identity() -> dict[str, Any]:
    """Whether run_network is launched under a swapped loader, and which one.

    ``swapped`` is true only when a prefix can actually be built, so it agrees
    with ``run_network_launch`` by construction.
    """
    launch = _glibc_launch()
    if launch is None:
        return {"swapped": False}
    m = launch[1]
    return {
        "swapped": True,
        "tag": m.get("tag"),
        "glibc_version": m.get("glibc_version"),
        "libstdcxx_version": m.get("libstdcxx_version"),
        "rpms": [r.get("sha256") for r in m.get("rpms", [])],
    }


def run_network_launch() -> list[str]:
    """Argv prefix that runs run_network under the fetched loader, or ``[]``.

    ``[]`` means run the binary directly -- the normal case, and always so off
    Linux. When a glibc tree is present the prefix is
    ``[<ld.so>, "--library-path", <dirs>]``, which is identical and constant for
    every call, so it does not bias the paired timing (it is a real part of
    launching a fresh run_network process, which is what the reference measures).
    While ``run_network_staged`` is open, the copy's.
    """
    if _staged is not None:
        return list(_staged["launch"])
    return list(_configured_launch())


@lru_cache(maxsize=1)
def _configured_launch() -> tuple[str, ...]:
    launch = _glibc_launch()
    return tuple(launch[0]) if launch is not None else ()


# The prefix of the configured tree is cached; clear it as before.
run_network_launch.cache_clear = _configured_launch.cache_clear  # type: ignore[attr-defined]


# run_network launched from a copy on node-local scratch (``run_network_staged``): its
# binary and launch prefix while a timing job's context is open, else None.
_staged: dict[str, Any] | None = None


def filesystem_type(path: Path | str) -> str | None:
    """The type of the file system ``path`` is on (``nfs``, ``tmpfs``, ``ext4``, ...),
    from ``/proc/mounts``; None where that cannot be read (macOS, say)."""
    try:
        mounts = Path("/proc/mounts").read_text(encoding="utf-8").splitlines()
    except OSError:
        return None
    target = os.path.realpath(str(path))
    best, kind = "", None
    for line in mounts:
        parts = line.split()
        if len(parts) < 3:
            continue
        point = parts[1].replace("\\040", " ")
        inside = target == point or target.startswith(point.rstrip("/") + "/")
        if inside and len(point) >= len(best):
            best, kind = point, parts[2]
    return kind


# The dynamic loader's ways of saying a binary did not load (as `bench doctor` reads them).
LOAD_FAILURES = ("error while loading shared libraries", "not found (required by",
                 "symbol lookup error", "undefined symbol")


def _launch_failure(cmd: list[str]) -> str | None:
    """Why ``cmd`` (run_network with no arguments, which prints its version,
    "run_network 3.0", and exits 1) does not load, or None when it does: a loader's
    message, a signal, or no version line."""
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30, check=False)
    except (OSError, subprocess.SubprocessError) as exc:
        return f"{type(exc).__name__}: {exc}"
    out = (proc.stdout + proc.stderr).strip()
    last = out.splitlines()[-1][:200] if out else ""
    hit = next((s for s in LOAD_FAILURES if s in out), None)
    if hit:
        return last or hit
    if proc.returncode < 0:
        return f"killed by signal {-proc.returncode}"
    if "run_network" not in out:
        return f"exit status {proc.returncode} without run_network's version line" + (
            f": {last}" if last else ", and no output")
    return None


@contextmanager
def run_network_staged(dest: Path):
    """Launch run_network from a copy in ``dest`` while the context is open: its
    binary, and the glibc loader tree it runs under where one is in use (8.6 MB for
    rocky-9.5). A timing job passes its node-local scratch, so a fresh run_network
    process is not launched from the repository's ``.cache``, which may sit on
    network storage: on the cluster's compute nodes, a launch from the NFS copy took
    about 1.8 ms longer per process than from a local one. Yields what a timing
    record keeps of where run_network ran (``run_network_launch``): whether it ran
    from a copy, and the file system of the copy and of its source. A copy that
    fails, or does not launch (a scratch mounted noexec, say), leaves run_network
    where it is, and says why; the sweeps' reports do not count such a timing."""
    global _staged
    loader = _glibc_launch()
    where: dict[str, Any] = {"copied_to_scratch": False}
    staged = None
    try:
        src = run_network_bin()
        where["source_filesystem"] = filesystem_type(src)
        (dest / "bin").mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest / "bin" / src.name)
        prefix: list[str] = []
        if loader is not None:
            tree = glibc_root()
            shutil.copytree(tree, dest / "glibc" / tree.name, symlinks=True)
            copied = _glibc_launch(dest / "glibc" / tree.name)
            if copied is None:
                raise OSError("the copied glibc loader tree is incomplete")
            prefix = copied[0]
        failed = _launch_failure([*prefix, str(dest / "bin" / src.name)])
        if failed:
            raise OSError(f"the copy does not launch: {failed}")
        staged = {"bin": dest / "bin" / src.name, "launch": prefix}
        where.update(copied_to_scratch=True, filesystem=filesystem_type(dest),
                     glibc_loader=loader is not None)
    except (OSError, RuntimeError) as exc:  # no copy: run_network runs where it is
        where["error"] = f"{type(exc).__name__}: {exc}"[:300]
    previous, _staged = _staged, (staged or _staged)
    try:
        yield where
    finally:
        _staged = previous


# --------------------------------------------------------------------------- #
# The network-free reference engine: NFsim (bundled with BioNetGen)
# --------------------------------------------------------------------------- #
# The NFsim a BioNetGen release bundles (2.9.7's banner: "starting NFsim v2.0.3";
# `bench doctor` runs it and checks). A BioNetGen release pins its NFsim, so the
# version follows from the distribution, whose sha256 is in every fingerprint.
# 2.9.6 through 2.9.3 (NFsim 1.14.3) are kept for comparison runs only.
NFSIM_VERSION = {"2.9.7": "2.0.3", "2.9.6": "2.0.2", "2.9.5": "2.0.1",
                 "2.9.4": "2.0.1", "2.9.3": "1.14.3"}
# The binaries BNG2.pl execs from ``$BNGPATH/bin``, which a loader swap must wrap.
LAUNCHED_BINARIES = ("NFsim", "run_network")


def nfsim_bin() -> Path:
    root = bngpath()
    if root is None:
        raise RuntimeError("BNGPATH is not set; run `pixi run fetch-bionetgen` and use `pixi run`")
    return root / "bin" / "NFsim"


@lru_cache(maxsize=1)
def nfsim_identity() -> dict[str, Any]:
    """The standalone NFsim: the binary BioNetGen bundles, its version and sha256."""
    root = bngpath()
    if root is None:
        return {"version": None, "error": "BNGPATH is not set"}
    exe = root / "bin" / "NFsim"
    if not exe.is_file():
        return {"version": None, "error": f"no NFsim under {root / 'bin'}"}
    bng = bionetgen_identity().get("version")
    return {"version": NFSIM_VERSION.get(str(bng)), "bundled_with": f"BioNetGen {bng}",
            "path": str(exe), "sha256": sha256_file(exe)}


def bng_launch_tree(dest: Path) -> Path:
    """A BNGPATH under which BNG2.pl runs its binaries the way the harness does.

    BNG2.pl execs ``$BNGPATH/bin/NFsim`` (and ``run_network``) itself, so the
    loader prefix of ``run_network_launch`` cannot be spliced into its command.
    Where a loader swap is configured, this builds at ``dest`` a mirror of the
    fetched distribution -- every entry a symlink to the original, except those
    two binaries, which are shell scripts that exec the unchanged binary under the
    swapped loader. Run BNG2.pl with ``BNGPATH=<the returned path>``. Where no swap
    is configured it returns the distribution itself and writes nothing. The
    mirror is rebuilt on every call, so it always follows the current loader tree.
    """
    import shlex

    root = bngpath()
    if root is None:
        raise RuntimeError("BNGPATH is not set; run `pixi run fetch-bionetgen` and use `pixi run`")
    prefix = run_network_launch()
    if not prefix:
        return root
    if dest.exists():
        shutil.rmtree(dest)
    (dest / "bin").mkdir(parents=True)
    for entry in sorted(root.iterdir()):
        if entry.name != "bin":
            (dest / entry.name).symlink_to(entry)
    for exe in sorted((root / "bin").iterdir()):
        target = dest / "bin" / exe.name
        if exe.name in LAUNCHED_BINARIES:
            cmd = " ".join(shlex.quote(a) for a in [*prefix, str(exe)])
            target.write_text(
                "#!/bin/sh\n"
                f"# {exe.name} from {root}, unchanged, under the loader swap (bench.env).\n"
                f'exec {cmd} "$@"\n', encoding="utf-8")
            target.chmod(0o755)
        else:
            target.symlink_to(exe)
    return dest


def _cpu_model() -> str | None:
    if platform.system() == "Darwin":
        return _run(["sysctl", "-n", "machdep.cpu.brand_string"])
    text = _read("/proc/cpuinfo") or ""
    m = re.search(r"^model name\s*:\s*(.+)$", text, re.MULTILINE)
    return m.group(1).strip() if m else None


def _microcode() -> str | None:
    text = _read("/proc/cpuinfo") or ""
    m = re.search(r"^microcode\s*:\s*(.+)$", text, re.MULTILINE)
    return m.group(1).strip() if m else None


# The CPUs the job could use before the worker pinned it to one (worker.main), or None
# where no worker pinned this process: ``usable_cpus`` counts these, not the one CPU
# the process is left with after the pin.
_JOB_CPUS: list[int] | None = None


def note_job_cpus(cpus: list[int] | None) -> None:
    """Record the CPUs the job could use, before the worker pins it to one of them."""
    global _JOB_CPUS
    _JOB_CPUS = None if cpus is None else list(cpus)
    host_identity.cache_clear()


@lru_cache(maxsize=1)
def host_identity() -> dict[str, Any]:
    """The machine, in enough detail to tell node types apart and to judge a timing.

    ``usable_cpus`` is how many CPUs the job could use: those the worker noted before
    it pinned the job to one (``note_job_cpus``; ``pinned_cpu`` in the record is that
    one), else the process's own affinity.
    """
    cpu = _cpu_model()
    ident: dict[str, Any] = {
        "hostname": socket.gethostname(),
        "system": platform.system(),
        "release": platform.release(),
        "machine": platform.machine(),
        "cpu_model": cpu,
        "logical_cpus": os.cpu_count(),
        "microcode": _microcode(),
        "governor": _read("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor"),
        "no_turbo": _read("/sys/devices/system/cpu/intel_pstate/no_turbo"),
        "boost": _read("/sys/devices/system/cpu/cpufreq/boost"),
        "slurm_job_id": os.environ.get("SLURM_JOB_ID"),
    }
    if _JOB_CPUS is not None:
        ident["usable_cpus"] = len(_JOB_CPUS)
    elif hasattr(os, "sched_getaffinity"):
        ident["usable_cpus"] = len(os.sched_getaffinity(0))
    return ident


def node_type() -> str:
    """The node type a timing result is tied to: CPU model, architecture, OS.

    Two nodes of one type give comparable timings; anything else does not.
    """
    h = host_identity()
    return f"{h['cpu_model'] or 'unknown-cpu'} | {h['machine']} | {h['system']}"


def harness_identity() -> dict[str, Any]:
    from ._vendor import parity_core_identity

    return {"bench": __version__, "parity_core": parity_core_identity(), "forced_env": HARNESS_ENV}


def read_harness_source() -> dict[str, Any]:
    """The harness checkout as it is now: its git commit, whether its tracked
    files have local changes, and the sha256 of its Python source
    (``source_sha256``, see ``source_digest``), which names the code exactly even
    when they do. Empty outside a git checkout."""
    root = Path(__file__).resolve().parents[2]

    def git(*argv: str) -> str | None:
        try:
            out = subprocess.run(["git", "-C", str(root), *argv], capture_output=True,
                                 text=True, timeout=30, check=False)
        except (OSError, subprocess.SubprocessError):
            return None
        return out.stdout.strip() if out.returncode == 0 else None

    commit = git("rev-parse", "HEAD")
    if not commit:
        return {}
    status = git("status", "--porcelain", "--untracked-files=no")
    out: dict[str, Any] = {"commit": commit, "dirty": bool(status) if status is not None else None}
    try:
        out["source_sha256"] = source_digest()
    except OSError:
        pass
    return out


def source_digest() -> str:
    """sha256 of the harness's Python source: every ``.py`` file of the ``bench``
    package, by its path in the package and its bytes, in path order."""
    import hashlib

    pkg = Path(__file__).resolve().parent
    h = hashlib.sha256()
    for path in sorted(pkg.rglob("*.py")):
        data = path.read_bytes()
        h.update(f"{path.relative_to(pkg).as_posix()}\0{len(data)}\0".encode())
        h.update(data)
    return h.hexdigest()


# The harness source this process runs, once read (capture_harness_source).
_HARNESS_SOURCE: dict[str, Any] | None = None


def capture_harness_source() -> dict[str, Any]:
    """Read the harness checkout now and keep it as the code this process runs.

    A worker calls this as its job starts, before it loads the job's code
    (``bench.worker``), so its result names the code the job ran: a long job's
    result is written hours later, by which time the checkout may have moved on."""
    global _HARNESS_SOURCE
    _HARNESS_SOURCE = read_harness_source()
    return _HARNESS_SOURCE


def harness_source() -> dict[str, Any]:
    """The harness source this process runs: as captured when its job started
    (``capture_harness_source``), else read now, once, and kept. Provenance only:
    it is recorded, never part of a freshness key (``harness_identity`` is)."""
    if _HARNESS_SOURCE is None:
        capture_harness_source()
    return _HARNESS_SOURCE


# --------------------------------------------------------------------------- #
# Compiled bytecode: whether the engines' Python is imported from .pyc
# --------------------------------------------------------------------------- #
# The packages whose import a timed setup can pay for: each engine's Python layer
# and what it pulls in. BNGsim imports SymPy to derive a Jacobian, so a process
# that compiles SymPy from source spends about a second on it before any work.
BYTECODE_PACKAGES = ("bngsim", "sympy", "numpy", "scipy", "amici", "roadrunner",
                     "basico", "COPASI")


def _pyc_is_current(source: Path) -> bool:
    """Whether ``source`` has a compiled ``.pyc`` that an import would use.

    Looks where the import system looks (``importlib.util.cache_from_source``, so
    under ``sys.pycache_prefix`` when one is set) and reads the 16-byte header: the
    interpreter's magic number, then for a timestamp-checked file the source's
    mtime and size, which must match. A hash-based ``.pyc`` counts as current: its
    check is the import system's to make, and pip and compileall write timestamp
    ones unless ``SOURCE_DATE_EPOCH`` is set."""
    import importlib.util

    try:
        pyc = Path(importlib.util.cache_from_source(str(source)))
        with pyc.open("rb") as fh:
            head = fh.read(16)
        st = source.stat()
    except (OSError, NotImplementedError, ValueError):
        return False
    if len(head) < 16 or head[:4] != importlib.util.MAGIC_NUMBER:
        return False
    if int.from_bytes(head[4:8], "little") & 0b1:  # hash-based
        return True
    return (int.from_bytes(head[8:12], "little") == int(st.st_mtime) & 0xFFFFFFFF
            and int.from_bytes(head[12:16], "little") == st.st_size & 0xFFFFFFFF)


def _package_sources(name: str) -> list[Path] | None:
    """The ``.py`` files of top-level package or module ``name``, found without
    importing it; None when it is not installed."""
    import importlib.util

    try:
        spec = importlib.util.find_spec(name)
    except (ImportError, ValueError):
        return None
    if spec is None:
        return None
    if spec.submodule_search_locations:
        files: list[Path] = []
        for loc in spec.submodule_search_locations:
            files.extend(sorted(Path(loc).rglob("*.py")))
        return files
    if spec.origin and spec.origin.endswith(".py"):
        return [Path(spec.origin)]
    return []  # an extension module: nothing to compile


def bytecode_identity() -> dict[str, Any]:
    """Whether this interpreter imports the engines' Python from compiled bytecode.

    Provenance for a timing's setup, never part of a freshness key: the same source
    runs either way, so no result depends on it, only how long an import takes. A
    package with few modules compiled is compiled again at import by every process
    that cannot keep what it compiles (``PYTHONDONTWRITEBYTECODE``; the Claude
    desktop app sets it for the commands it runs), and once by one that can.
    ``bench precompile`` compiles the environment, which no setting then undoes."""
    import sys

    packages: dict[str, Any] = {}
    for name in BYTECODE_PACKAGES:
        sources = _package_sources(name)
        if sources is None:
            continue
        packages[name] = {"modules": len(sources),
                          "compiled": sum(1 for s in sources if _pyc_is_current(s))}
    return {"writes": not sys.dont_write_bytecode,
            "pycache_prefix": sys.pycache_prefix,
            "packages": packages}


def bytecode_gaps(ident: dict[str, Any]) -> dict[str, tuple[int, int]]:
    """The packages of ``bytecode_identity`` with modules left uncompiled, as
    (compiled, modules)."""
    return {name: (p["compiled"], p["modules"])
            for name, p in ident.get("packages", {}).items()
            if p["compiled"] < p["modules"]}


def site_package_dirs() -> list[Path]:
    """The interpreter's own site-packages directories, purelib and platlib once each."""
    import sysconfig

    paths = sysconfig.get_paths()
    out: list[Path] = []
    for key in ("purelib", "platlib"):
        p = Path(paths[key]).resolve()
        if p.is_dir() and p not in out:
            out.append(p)
    return out


def precompile(dirs: list[Path] | None = None, *, workers: int = 0) -> list[str]:
    """Compile every ``.py`` under ``dirs`` (the environment's site-packages by
    default) to bytecode, as pip does when it installs a package; pixi does not for
    the PyPI packages it installs. Returns the files that would not compile (a
    package's test data written for another Python, say), which are left to compile
    at import as before. The source is unchanged, and an import checks each ``.pyc``
    against it, so a result cannot depend on this, only how long an import takes."""
    import compileall

    failed: list[str] = []
    for d in dirs if dirs is not None else site_package_dirs():
        # quiet=2: the workers print from their own processes, so their messages
        # cannot be captured here; what did not compile is read back instead.
        if not compileall.compile_dir(str(d), quiet=2, workers=workers):
            failed.extend(str(p) for p in sorted(Path(d).rglob("*.py"))
                          if not _pyc_is_current(p))
    return failed


def environment() -> dict[str, Any]:
    """Everything a result records about where it ran."""
    import locale

    return {
        "bngsim": {**bngsim_identity(), **bngsim_build_features()},
        "bionetgen": bionetgen_identity(),
        "roadrunner": roadrunner_identity(),
        "copasi": copasi_identity(),
        "amici": amici_identity(),
        "bng3": bng3_identity(),
        "catalyst": catalyst_identity(),
        "nfsim": nfsim_identity(),
        "scipy": scipy_identity(),
        "loader": glibc_identity(),
        "harness": harness_identity(),
        "harness_source": harness_source(),
        "host": host_identity(),
        "node_type": node_type(),
        "python": platform.python_version(),
        # Whether the engines' Python imports from compiled bytecode: a setup
        # timing pays to compile what is not. Recorded, not keyed on.
        "python_bytecode": bytecode_identity(),
        # The locale's text encoding, for provenance: the harness names UTF-8 at
        # each read, but a model read by BNGsim rides on this. Not in the
        # fingerprint -- PYTHONUTF8 makes it UTF-8 regardless, and it is recorded,
        # not keyed on.
        "text_encoding": locale.getpreferredencoding(False),
    }


def fingerprint(*, timing: bool) -> dict[str, Any]:
    """The parts of the environment a result's freshness depends on.

    A correctness verdict holds on any machine; a timing holds only on the node
    type it was measured on.
    """
    b = bngsim_identity()
    g = bionetgen_identity()
    fp: dict[str, Any] = {
        "bngsim": {"version": b.get("version"), "build_commit": b.get("build_commit")},
        "bionetgen": {"version": g.get("version"), "sha256": g.get("sha256")},
        "harness": harness_identity(),
    }
    if timing:
        fp["node_type"] = node_type()
        # The reference's absolute speed (and the launch cost folded into its
        # measurement) rides on the libc/libstdc++ it runs under; node_type pins
        # the hardware, this pins the loader. A correctness verdict does not
        # depend on it, so it is a timing-only part of the key.
        loader = glibc_identity()
        if loader.get("swapped"):
            fp["loader"] = {
                "tag": loader.get("tag"),
                "glibc_version": loader.get("glibc_version"),
                "libstdcxx_version": loader.get("libstdcxx_version"),
            }
    return fp


# --------------------------------------------------------------------------- #
# The separate PyBNF interpreter (the fit-net application suite)
# --------------------------------------------------------------------------- #
PYBNF_PROBE = (
    "import json,importlib.metadata as m,bngsim;"
    "from bngsim import _build_provenance as bp;"
    "print(json.dumps({'pybnf':m.version('pybnf'),"
    "'bngsim':bngsim.__version__,'bngsim_build':bp.gather().build_commit,"
    "'roadrunner':m.version('libroadrunner')}))"
)


def pybnf_python() -> Path:
    """The interpreter the fitting suite drives: ``$PYBNF_PYTHON``, else the
    repository's ``.venv-pybnf`` (``tools/provision_pybnf.py``)."""
    override = os.environ.get("PYBNF_PYTHON")
    if override:
        return Path(override)
    return Path(__file__).resolve().parents[2] / ".venv-pybnf" / "bin" / "python"


@lru_cache(maxsize=1)
def pybnf_identity() -> dict[str, Any]:
    """What the PyBNF interpreter has: PyBNF, bngsim (version and compiled build)
    and libRoadRunner. Empty/None fields when it is missing or cannot answer."""
    import subprocess
    import sys

    py = pybnf_python()
    if not py.exists():
        return {"python": str(py), "error": "not provisioned "
                "(run `python tools/provision_pybnf.py`)"}
    try:
        proc = subprocess.run([str(py), "-c", PYBNF_PROBE], capture_output=True,
                              text=True, timeout=180, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"python": str(py), "error": f"{type(exc).__name__}: {exc}"}
    if proc.returncode != 0:
        return {"python": str(py), "error": (proc.stderr or proc.stdout)[-500:]}
    try:
        return json.loads(proc.stdout.strip().splitlines()[-1])
    except ValueError:
        return {"python": str(py), "error": "unreadable probe output"}


def pybnf_fingerprint() -> dict[str, Any]:
    """The PyBNF interpreter identity as a job definition carries it (no path)."""
    ident = pybnf_identity()
    return {k: ident.get(k) for k in ("pybnf", "bngsim", "bngsim_build", "roadrunner")}
