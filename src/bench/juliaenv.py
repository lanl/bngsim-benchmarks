"""The Julia that runs Catalyst.jl: which version, which packages, and where they are.

Catalyst.jl is not a Python package, so pixi does not install it. ``pixi run
fetch-catalyst`` does (``bench.fetch.fetch_catalyst``): one Julia release, pinned here
by the sha256 of its official tarball, and the packages ``src/bench/julia/Manifest.toml``
locks, each by the hash of its source tree. Jobs run that copy and no other, from
``$BENCH_JULIA_HOME`` (``.cache/julia``, set in pixi.toml).

What a result is keyed on is read from the lock file itself, not from the installed
copy, so ``bench plan`` needs no Julia; the engine's process then checks that what it
loaded is what the lock says (``capabilities.catalyst``).
"""

from __future__ import annotations

import functools
import hashlib
import json
import os
import platform
import tomllib
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parent / "julia"
WORKER = PROJECT / "worker.jl"
HOME_ENV_VAR = "BENCH_JULIA_HOME"
# Written once everything is installed and compiled; names what was installed.
MARKER = ".bench-fetch.json"

JULIA_VERSION = "1.13.6"
_BASE = "https://julialang-s3.julialang.org/bin"
# (system, machine) -> the official tarball's URL and sha256, from
# https://julialang-s3.julialang.org/bin/versions.json (read 2026-12-30).
JULIA_BUILDS = {
    ("Linux", "x86_64"): (
        f"{_BASE}/linux/x64/1.13/julia-1.13.6-linux-x86_64.tar.gz",
        "5c923112d17f34613af246c216112d613d57d089a0bf7d36675b2b0af18b794d"),
    ("Linux", "aarch64"): (
        f"{_BASE}/linux/aarch64/1.13/julia-1.13.6-linux-aarch64.tar.gz",
        "f440d9e04dfce9d2126e0332009d91ea9ac7f079b8712b022a2e07b0cdb28e94"),
    ("Darwin", "arm64"): (
        f"{_BASE}/mac/aarch64/1.13/julia-1.13.6-macaarch64.tar.gz",
        "558aedc261c9311fd79bea23794e0874c0c79a95b776207d1b0ef3ffc287d0f8"),
    ("Darwin", "x86_64"): (
        f"{_BASE}/mac/x64/1.13/julia-1.13.6-mac64.tar.gz",
        "6c096cfadfe33687c7b5ebaf805b98d4f42c6facacbea12da179dcd0f17f7314"),
}
# The CPUs the packages are compiled for, on Linux: the sets Julia's own releases are
# built for, so one copy on a shared filesystem fits every node type and no job
# compiles packages. (A model's own solver code is compiled in each job, for its CPU.)
CPU_TARGETS = {
    "x86_64": "generic;sandybridge,-xsaveopt,clone_all;haswell,-rdrnd,base(1);"
              "x86-64-v4,-rdrnd,base(1)",
    "aarch64": "generic;cortex-a57;thunderx2t99;carmel,clone_all;apple-m1,base(3);"
               "neoverse-512tvb,base(3)",
}


def build() -> tuple[str, str]:
    """This machine's Julia tarball: its URL and sha256."""
    key = (platform.system(), platform.machine())
    if key not in JULIA_BUILDS:
        raise SystemExit(f"no pinned Julia for {key[0]} {key[1]}, so Catalyst.jl cannot run here")
    return JULIA_BUILDS[key]


@functools.lru_cache(maxsize=4)
def pinned(project: Path = PROJECT) -> dict[str, Any]:
    """What the lock file pins: Catalyst's version, Julia's, the version of each
    package the project names itself, and the lock file's sha256 (every package's
    exact source), whose first 12 digits are ``environment``."""
    raw = (Path(project) / "Manifest.toml").read_bytes()
    lock = tomllib.loads(raw.decode("utf-8"))
    direct = tomllib.loads((Path(project) / "Project.toml").read_text(encoding="utf-8"))["deps"]
    packages = {name: lock["deps"][name][0].get("version") for name in sorted(direct)}
    digest = hashlib.sha256(raw).hexdigest()
    return {"version": packages["Catalyst"], "julia": lock["julia_version"],
            "packages": {k: v for k, v in packages.items() if v},
            "manifest_sha256": digest, "environment": digest[:12]}


def home() -> Path | None:
    """Where Julia and its packages are installed: ``$BENCH_JULIA_HOME``."""
    value = os.environ.get(HOME_ENV_VAR)
    return Path(value) if value else None


def julia_bin(root: Path) -> Path:
    return Path(root) / f"julia-{JULIA_VERSION}" / "bin" / "julia"


def depot(root: Path) -> Path:
    return Path(root) / "depot"


def installed(root: Path | None = None) -> str | None:
    """None when the pinned Julia and packages are installed under ``root``
    (``home()`` by default), else what is wrong, with the command that fixes it."""
    fix = "run `pixi run fetch-catalyst`"
    root = home() if root is None else Path(root)
    if root is None:
        return f"${HOME_ENV_VAR} is not set ({fix} inside the pixi environment)"
    try:
        got = json.loads((root / MARKER).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return f"not installed under {root} ({fix})"
    want = pinned()
    if (got.get("julia"), got.get("manifest_sha256")) != (JULIA_VERSION, want["manifest_sha256"]):
        return f"the copy under {root} is not the one this checkout pins ({fix})"
    if not julia_bin(root).exists():
        return f"no Julia under {root} ({fix})"
    return None


def environment(root: Path, scratch: Path) -> dict[str, str]:
    """The environment a job's Julia runs in. What Julia writes goes to ``scratch``,
    the job's own; the installed packages are only read, so jobs that share them never
    meet. The caller's own Julia settings are dropped, and no package server is asked."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("JULIA_")}
    return {**env,
            # The trailing separator adds Julia's own bundled packages.
            "JULIA_DEPOT_PATH": f"{scratch}{os.pathsep}{depot(root)}{os.pathsep}",
            "JULIA_LOAD_PATH": f"@{os.pathsep}@stdlib",
            "JULIA_PROJECT": str(PROJECT),
            "JULIA_NUM_THREADS": "1,0", "JULIA_NUM_GC_THREADS": "1",
            "JULIA_PKG_OFFLINE": "true", "JULIA_PKG_PRECOMPILE_AUTO": "0"}


def command(root: Path) -> list[str]:
    """Catalyst's process. ``strict``: packages load as ``fetch-catalyst`` compiled
    them; one with no compiled copy for this CPU is an error, not minutes of compiling
    inside a job."""
    return [str(julia_bin(root)), "--startup-file=no", "--history-file=no", "--color=no",
            "--compiled-modules=strict", "--pkgimages=existing", str(WORKER)]
