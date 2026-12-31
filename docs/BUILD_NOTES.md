# Build notes

How to get each engine onto a platform the suite does not have a prebuilt
artifact for. The default environment (`pixi.toml` + `pixi.lock`) covers
**linux-64** and **osx-arm64** out of the box: every dependency resolves to a
conda package or a PyPI wheel, and `pixi install` is all you need. These notes
are for the cases that fall outside that — chiefly **linux-aarch64 (ARM)**,
which the cross-platform timing gate of `docs/DESIGN.md` section 9.1 needs and
which PyPI/conda do not fully cover.

Nothing here changes the x86-64 path. The wheels the suite runs on today are
untouched; this is additive.

> **The one rule that governs every native build here — ABI consistency.** Build
> each engine's compiled core with the **same conda-forge toolchain that provides
> the `libstdc++` it will run against** — never the cluster's system `gcc`/`g++`.
> A C++ object built against one `libstdc++` and run against another is undefined
> behaviour, and the usual symptom is a **segfault at runtime, not a link error at
> build time** — so it passes every build step and then crashes in use. The sharp
> edge is `std::filesystem::path`, whose internal layout changed at the **GCC 9
> ABI break**: a core built with a system GCC 8 but run against a conda-forge
> GCC ≥ 9 `libstdc++` corrupts the heap the first time it handles a path (e.g. a
> `.net` filename) and crashes with no traceback. The suite's run environments are
> conda-forge (GCC 13-era `libstdc++`), so **every engine core here is built with
> the conda-forge compiler**, matching the x86 wheels' own toolchain. `bench
> doctor` now actively guards this: it loads a trivial model in a child process
> and reports the ABI mismatch by name if the core crashes, rather than letting a
> run reach a compute node and die silently.

> **Cluster specifics.** The commands below use placeholders — `<arm-partition>`,
> `<account>`, `<qos>` — for Slurm identifiers. Fill them from your site's
> allocation (on Darwin these live in the git-ignored `slurm.yaml` and `dev/`,
> never in a tracked file). Replace `$USER` as needed.

## Per-engine build matrix (aarch64)

| Engine | aarch64 availability | Build effort | Needs LLVM? |
| --- | --- | --- | --- |
| **BNGsim** (system under test) | PyPI wheels for x86-64 and, since 0.17.3, aarch64 (`manylinux_2_28`; not yet tried here); **aarch64 builds from the `v0.19.0` git checkout** | moderate CMake (SUNDIALS vendored) | no |
| **run_network** (BioNetGen) | no aarch64 prebuilt; **build from 2.9.3 source** | moderate CMake | no |
| **AMICI** | no wheels anywhere; **built from source** on every platform: the environment pins the 1.3.0 release's PyPI sdist (x86-64 and aarch64 alike) | moderate (SUNDIALS vendored); needs a C/C++ toolchain | no |
| **BioNetGen 3** (BNG3) | **prebuilt `manylinux_2_28` wheels on x86-64 _and_ aarch64** (`bionetgen==3.0.0a1` on PyPI; not yet tried on aarch64 here) | none | no |
| **Catalyst.jl** | Julia's official binaries for x86-64 _and_ aarch64, and packages that are Julia source (not yet tried on aarch64 here) | `pixi run fetch-catalyst` compiles them, several minutes | no (Julia brings its own) |
| **COPASI** (via BASICO) | **prebuilt `manylinux_2_28` wheels on x86-64 _and_ aarch64** (`python-copasi`); `copasi-basico` is pure Python | none — no build on any platform | no |
| **libRoadRunner** | **no aarch64 wheel and no sdist on PyPI**; **built from source (done)** | moderate CMake | yes — satisfied by a prebuilt conda-forge LLVM |

libRoadRunner is the only engine that needs LLVM, but LLVM does **not** have to
be built from source: conda-forge ships a prebuilt `llvmdev` for linux-aarch64
at the exact version libRoadRunner wants (13.0.x), and RoadRunner's
`FindLLVM.cmake` discovers it through `llvm-config`. Installing that prebuilt
LLVM turns what used to be a multi-hour build into an ordinary ~6-minute CMake
build. run_network builds from source with no LLVM dependency; AMICI compiles
from source (no LLVM) on both platforms, from the PyPI sdist `pixi.toml` pins — on an
out-of-tree env, install it without build isolation, after `swig==4.5.1`,
`setuptools`, `numpy`, `cmake-build-extension==0.6.0` and (Linux)
`scipy-openblas64==0.3.30.0.1`, so its core's SWIG is the env's (`uv pip install
--no-build-isolation amici==1.3.0`; see the AMICI section below); COPASI needs no
build at all — its aarch64 wheel installs like any other.

## aarch64 cluster tooling

Verified on a ThunderX2 node (2026-11-13): aarch64, RHEL 8.10, glibc 2.28 (the
same floor as the x86 side), system gcc 8.5 with gcc up to 13.1 via Lmod; cmake,
ninja and git present; **no LLVM module** (only `llvm-compat-libs` runtime).

Grab an interactive ARM node:

```sh
srun -p <arm-partition> -A <account> -q <qos> -N1 -n1 -c 16 -t 00:25:00 bash -lc '...'
```

Two gotchas that will waste an afternoon if you hit them cold:

- **The `pixi`/`uv` on `PATH` are x86-64 binaries.** `~/.pixi/bin/pixi` and
  `~/.local/bin/uv` are x86-64 ELF and die with `Exec format error` on aarch64.
  Install a **native aarch64 pixi** to a separate prefix — e.g.
  `$HOME/.pixi-aarch64/bin/pixi` — and call it by full path on ARM. (Verified
  with pixi 0.84.2, static build.)

- **x86 user-site packages leak into the ARM env.** `~/.local/lib/python3.12`
  holds x86-64 numpy that Python picks up via user-site, so an ARM interpreter
  tries to load `_multiarray_umath.cpython-312-x86_64-linux-gnu.so` and fails
  with an `ImportError` about an incompatible C-extension. Always neutralize
  user-site on ARM:

  ```sh
  unset PYTHONPATH
  export PYTHONNOUSERSITE=1
  ```

- **`/tmp` is node-local tmpfs and does not persist across allocations.** Put
  scratch builds and caches under `$HOME/.cache` (NFS, shared across
  architectures and allocations) so a second `srun` can still see them.

## BNGsim on aarch64 (from the git checkout, conda-forge toolchain)

Through 0.17.2 PyPI had no Linux aarch64 wheel for BNGsim, so on aarch64 the native
core is built locally. Since 0.17.3 PyPI also has `manylinux_2_28` aarch64 wheels; none
has been tried with this harness, so this build stays the recipe. Two non-obvious
requirements — miss either and the build "succeeds" but the result is unusable:

1. **Build from the `v0.19.0` git checkout, not the PyPI sdist.** BNGsim's CMake
   bakes the build commit from `git rev-parse` into the compiled core, and that
   commit gates `bench doctor` READY, gates `bench submit`, and is part of the
   result freshness key. A PyPI sdist has no `.git`, so an sdist build reports a
   null commit — which both fails `doctor` and gives the ARM result a different
   fingerprint than the x86 wheel, defeating the "same build, two platforms"
   premise of the `docs/DESIGN.md` section 9.1 timing gate. Clone with
   `--recurse-submodules` at the tag so the commit matches the x86 wheel exactly.

2. **Build with the conda-forge compiler, never the node's system `g++`** (the
   ABI rule at the top of this file). A `uv pip install <path>` / `pip install
   <path>` picks up whatever `g++` is first on `PATH`, which on a RHEL 8 ARM node
   is the system **GCC 8.5** — a `std::filesystem` ABI that predates the GCC 9
   break. Run against the env's conda-forge `libstdc++` (GCC 13), that core
   segfaults the first time `Model.from_net` touches the `.net` path, with no
   traceback. Build inside the **same conda-forge toolchain** as the other
   engines and the ABI matches.

Pinned toolchain (native aarch64 pixi; mirrors the roadrunner one). The
`c-compiler`/`cxx-compiler` metapackages install the activation scripts that
export `$CC`/`$CXX`; `pip` must be present (scikit-build-core drives the build
through it):

```
channels = ["conda-forge"], platforms = ["linux-aarch64"]
python=3.12  pip  numpy  c-compiler  cxx-compiler  gcc=13.*  gxx=13.*
make  cmake>=3.18  ninja  pkg-config  scikit-build-core>=0.10  pybind11>=2.13
```

Build a wheel, then install **that wheel** (not a `{ path = <src> }` entry,
which would rebuild with the wrong compiler at install time):

```bash
git clone --branch v0.19.0 --recurse-submodules \
  https://github.com/lanl/bngsim.git <bngsim-src>

# Inside the conda-forge toolchain env, so $CC/$CXX point at the conda gcc 13.
# The build FetchContents SUNDIALS 7.2.1; pre-download it and name it with an
# absolute path so the build needs no network (its sha256 is checked against
# third_party/sundials/VENDOR.json):
export BNGSIM_SUNDIALS_ARCHIVE=<abs>/sundials-7.2.1.tar.gz
export BNGSIM_ENABLE_KLU=ON BNGSIM_REQUIRE_KLU=ON
export CMAKE_ARGS="-DCMAKE_C_COMPILER=$CC -DCMAKE_CXX_COMPILER=$CXX"
python -m pip wheel <bngsim-src> --no-deps --no-build-isolation -w <wheel-out>
```

Confirm the result before trusting it:

- `readelf -p .comment _bngsim_core*.so` names the **conda-forge gcc**, not the
  system GCC 8.
- `bench doctor` prints `OK bngsim core loads a model (from_net)` (the native
  load self-test) and the baked `build_commit` matches the x86 wheel's.

## run_network on aarch64 (BioNetGen 2.9.3 from source)

The x86-64 harness now pins BioNetGen 2.9.7; the recipe below was verified on 2.9.3's
tag and has not yet been re-run on 2.9.4's through 2.9.7's (2.9.4's run_network changes
`if()`, bionetgen #342, and the writing of `(-2)^k`, #341).

The BioNetGen 2.9.3 **release tarball is x86-only and ships no source**, so the
source has to come from the tagged commit in the repository. The build vendors
its own solvers (CVODE 2.6.0 + muparser via `bng2/libsource`) — there is no
external SUNDIALS, no network access at build time, and no LLVM.

```sh
# 1. Source from the tag (NOT the release tarball).
curl -fsSL https://github.com/RuleWorld/bionetgen/archive/refs/tags/BioNetGen-2.9.3.tar.gz \
  | tar xz
cd bionetgen-BioNetGen-2.9.3/bng2/Network3

# 2. Unpack the bundled solver sources in place.
tar xzf ../libsource/cvode-2.6.0.tar.gz -C .
tar xzf ../libsource/muparser_v2_2_4.tar.gz -C .
```

**The one real gotcha.** CVODE 2.6.0 and muparser ship an autotools
`config.guess` too old to recognize aarch64, so `configure` aborts with
`configure: error: cannot guess build type`. The fix is to pass an explicit
`--build` triple (configure skips `config.guess` when `--build` is given). The
`Network3` Makefile **re-extracts cvode on every run** (`rm -rf … && tar -xzf …`),
so patch the two `./configure` invocations in the **Makefile**, not in the
extracted tree:

```
./configure  →  ./configure --build=aarch64-unknown-linux-gnu
```

Then build:

```sh
cp Makefile.cmake Makefile    # the aarch64-ready driver Makefile
make -j16                      # binary lands at bng2/bin/run_network
```

Notes:

- The `auto_ptr` line in the output is a benign C++17 deprecation warning, not a
  build error.
- **Verified numerically** on aarch64: a decay model integrates to
  `100·e⁻¹ = 36.78794` to seven digits, the solver reports
  `cvode using dense LU`, and the binary identifies as `run_network 3.0`.
- Unlike the x86-64 prebuilt binary, this native build **needs no glibc loader
  swap** — it links against the node's own glibc 2.28. (The loader swap in
  `pixi run fetch-glibc` exists only because the *prebuilt* 2.9.3 binary wants
  glibc ≥ 2.34; see the freshness note in `docs/DESIGN.md` section 6.)

## libRoadRunner on aarch64 (built from source)

No `linux-aarch64` wheel and no sdist exist on PyPI for 2.12.0, so it is built
from `sys-bio/roadrunner` at tag `v2.12.0`. This does not block the x86-64 suite,
which uses the published wheel.

The one piece that looks heavy — LLVM — does **not** need to be built from
source. conda-forge publishes a prebuilt `llvmdev` for linux-aarch64 at the
version RoadRunner wants, and RoadRunner finds it via `llvm-config`. With that,
the whole thing is two ordinary CMake builds and finishes in minutes, not hours.

### Pins (verified against roadrunner v2.12.0's own CI, `.github/workflows/main.yml`)

- **roadrunner** `v2.12.0`.
- **libroadrunner-deps** `v2.4.3` — must match the roadrunner tag. RoadRunner
  checks the SUNDIALS version it finds, so a mismatched deps revision fails the
  configure (upstream issue #1403). The deps repo vendors everything it needs as
  git submodules (libSBML 5.22.0, SUNDIALS, POCO, CLAPACK, nleq1/2, rr-libstruct,
  expat, zlib, bzip2, NuML, libSEDML, SBMLNetwork), so a `--recurse-submodules`
  clone is self-contained — no per-dependency hunting.
- **LLVM 23.1.x** — RoadRunner 2.12.0 is an LLVM-23 codebase (MCJIT/OrcJIT). Use
  conda-forge `llvmdev=23.1.4` for linux-aarch64 (prebuilt, PIC- and
  RTTI-enabled, so its static archives link into the Python extension). This is
  the step that would otherwise be an LLVM-from-source compile.
- **SWIG 4.x** for the Python bindings (the docs say "3.0.0" but that is stale;
  CI uses 4.x). **C++17.** **No Fortran compiler** anywhere — nleq1/2 and CLAPACK
  are f2c-translated C, and SuiteSparse/KLU is not part of deps `v2.4.3`.

### Toolchain (one env, for ABI consistency)

Build libroadrunner-deps *and* roadrunner with a single conda-forge aarch64
toolchain — the same family that built `llvmdev` — so libstdc++ ABI is
consistent across LLVM, the deps, and the final `.so`. Use the
**`c-compiler` / `cxx-compiler` metapackages**, not bare `gcc`/`gxx`: only the
metapackages install the conda activation scripts that export `$CC`/`$CXX`.
Without them CMake fails immediately with "No CMAKE_C_COMPILER could be found".
A pinned env (native aarch64 pixi) that works:

```
channels   = ["conda-forge"], platforms = ["linux-aarch64"]
python=3.12  c-compiler  cxx-compiler  gcc=13.*  make  cmake>=3.18  ninja
pkg-config  swig>=4.0.2  llvmdev=23.1.4.*  zlib  ncurses  libxml2  numpy
```

### Build

```bash
# 1. deps (self-contained; vendors libSBML/SUNDIALS/POCO/CLAPACK/nleq/... as submodules)
git clone --branch v2.4.3 --recurse-submodules \
  https://github.com/sys-bio/libroadrunner-deps.git
cmake -S libroadrunner-deps -B libroadrunner-deps/build -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=<deps-install> \
  -DCMAKE_POSITION_INDEPENDENT_CODE=ON
cmake --build libroadrunner-deps/build --target install

# 2. roadrunner against the deps tree + the conda-forge LLVM
git clone --branch v2.12.0 https://github.com/sys-bio/roadrunner.git
cmake -S roadrunner -B roadrunner/build -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=<rr-install> \
  -DRR_DEPENDENCIES_INSTALL_PREFIX=<deps-install> \
  -DLLVM_INSTALL_PREFIX=<conda-env-prefix> \
  -DCMAKE_POSITION_INDEPENDENT_CODE=ON \
  -DBUILD_PYTHON=ON -DPython_ROOT_DIR=<conda-env-prefix> \
  -DSWIG_EXECUTABLE=<conda-env-prefix>/bin/swig \
  -DBUILD_TESTS=OFF -DBUILD_RR_PLUGINS=OFF -DBUILD_EXAMPLES=OFF
cmake --build roadrunner/build --target install
```

The importable package lands at `<rr-install>/site-packages/roadrunner`; add
that `site-packages` to `PYTHONPATH`.

### Two things that trip up downstream use

- **dist-info.** The CMake install drops the `roadrunner` package but no
  `*.dist-info`, so `importlib.metadata.version("libroadrunner")` — how the suite
  reads the engine version — returns nothing. Write a minimal
  `libroadrunner-<ver>.dist-info/METADATA` (`Name: libroadrunner`,
  `Version: 2.12.0`) next to the package.
- **libpython.** The `_roadrunner.so` needs the env's `libpython3.12` at import;
  the suite already preloads it with `RTLD_GLOBAL` (`src/bench/env.py`). Outside
  the suite, ensure the conda env's `lib/` is reachable.

### Verified on aarch64 (ThunderX2, 2026-11-16; the then-pin 2.11.0)

`roadrunner.__version__ == 2.11.0`; `getVersionStr` reports
`JIT Compiler: LLVM-13.0`, `gcc 13.4.0`, `LibSBML Version: 5.21.2`; a first-order
decay integrates to `100·e⁻¹ = 36.78794` under CVODE. End-to-end build was
~6 minutes on 48 cores. The 2.12.0 pins above come from that release's
`scripts/versions.env` and CMake minimums; the ARM build has not been re-run here
at 2.12.0.

### Wiring the source build into the suite (`$BENCH_ROADRUNNER_PATH`)

The tracked environment pins `libroadrunner` as a wheel, which does not exist
for linux-aarch64, so on ARM the suite is pointed at the source build instead of
the (absent) wheel. Set **`BENCH_ROADRUNNER_PATH`** to the build's
`site-packages` directory — the one holding the `roadrunner` package and the
synthesized `libroadrunner-<ver>.dist-info`:

```sh
export BENCH_ROADRUNNER_PATH=<rr-install>/site-packages
```

The suite prepends it to `sys.path` in-process (`src/bench/env.py`), so it does
**not** go through `$PYTHONPATH` — on ARM that variable must stay empty (x86
user-site numpy leaks onto the ARM interpreter through it; see the tooling
gotchas above). `importlib.metadata.version("libroadrunner")` then resolves from
the synthesized dist-info, and `env.roadrunner_identity()` records a `source`
field so an ARM result is never confused with a wheel one. Two things make this
work without any `LD_LIBRARY_PATH` plumbing:

- The built `_roadrunner.so` carries an **absolute RPATH** into the build
  toolchain's `lib/`, so `libLLVM-23.so`, `libstdc++.so.6`, and
  `libpython3.12.so.1.0` all resolve from there automatically.
- Its `NEEDED libpython3.12.so.1.0` is satisfied by the run env's own
  Python 3.12 (the suite preloads libpython with `RTLD_GLOBAL`), so the run env
  and the build env share a Python minor version.

The run environment itself is an ordinary aarch64 conda/pixi env carrying what
the ODE capability needs — `python=3.12`, `perl`, `numpy`, `pyyaml`, and
`python-libsbml` (the SBML reader; it is on conda-forge for aarch64), plus the
locally built **BNGsim wheel** (see "BNGsim on aarch64" above — install the
prebuilt wheel, **not** a `{ path = <src> }` entry or the PyPI sdist, either of
which rebuilds the core with the wrong compiler and segfaults). Confirm it with
`bench doctor`, which now both imports roadrunner and runs the native load
self-test on BNGsim's core.

## COPASI and AMICI (prepared reference engines)

Both are drop-in `REFERENCE_ENGINES` entries per `docs/DESIGN.md` section 5.2.
The `CopasiODE` and `AmiciODE` adapters, their `pixi.toml` pins,
`env.copasi_identity()`/`env.amici_identity()`, and the `bench doctor` checks are
all in place; the registry entries (the one-line "flip" that re-ids and re-runs
the ODE corpus) are held back until the cross-platform timing leg finishes, so
the two platform legs stay comparable.

- **COPASI** needs **no build on any platform**. `python-copasi` (the SWIG
  bindings carrying the native engine) ships cp312 `manylinux_2_28` wheels for
  both x86-64 and aarch64, and `copasi-basico` (the `basico` wrapper the adapter
  drives) is pure Python. The aarch64 wheel's `manylinux_2_28` floor matches the
  cluster's glibc 2.28, so it installs on an ordinary aarch64 run environment
  with no compiler. Read **concentrations**, not particle numbers — BNG-derived SBML uses
  a unit compartment, so a species' concentration equals its amount numerically
  (what BNGsim reports), while COPASI's particle *number* is that amount times
  Avogadro.
- **AMICI** publishes no wheels, only a PyPI sdist, so it is built from source on
  every platform: pixi builds the pinned release's sdist (see the version note
  below), compiling the C++/SWIG core locally on x86-64 and aarch64 alike
  (SUNDIALS is vendored; no LLVM). It also
  compiles a fresh C++ module per model at runtime via `sbml2amici`, using
  `$CC`/`$CXX` — so the conda-toolchain ABI discipline that the BNGsim core needs
  (build against the env's own `libstdc++`, not the system GCC 8.5) applies to
  AMICI's compiler too, on both platforms.
  Four things make its `pixi install` reproducible, all encoded in the manifest
  rather than needing a manual step:
    - **The build toolchain is pinned as conda dependencies** (`c-compiler`,
      `cxx-compiler`, `swig`, `cmake`, `ninja`). Pixi activates the conda
      environment before building an sdist, so these — and the `libstdc++` they
      target — are what the compile sees, not the node's system packages.
    - **AMICI's core is built without build isolation, against one pinned SWIG**
      (`[pypi-options] no-build-isolation = ["amici"]`; `swig = "==4.5.1"` both as a
      conda and as a PyPI dependency). AMICI (since 1.2.0; 1.3.0 still) refuses to
      compile a model whose SWIG differs from the one its core was built with
      (`AmiciVersionError`, AMICI #3487).
      Isolated, the core's build drew whatever `swig` PyPI served at install time,
      while every model compiles with the env's own; built in the env, both are the
      pinned 4.5.1 (the core's CMake finds the env's `swig4.0`, each model takes its
      `swig`: both the PyPI `swig`'s, which replace the conda ones), so a rebuild can
      never split them. A build that is not isolated sees only what the env holds, so
      AMICI's build requirements are in it: setuptools, numpy, cmake-build-extension
      and swig (AMICI needs them at run time too), and its Linux BLAS,
      `scipy-openblas64==0.3.30.0.1`, the exact version its build-system requirements
      pin, as a linux-64 PyPI dependency (its library is copied into AMICI's own
      install; on macOS AMICI uses Accelerate).
    - **`CC`/`CXX` are pointed at the conda-forge GCC** via
      `[target.linux-64.activation.env]` (the fully-qualified
      `x86_64-conda-linux-gnu-gcc`/`g++`). The env ships no compiler
      `activate.d` script, so without this the build would fall back to
      `/usr/bin/gcc` (8.5 on the cluster) — the exact `std::filesystem` ABI trap
      above. It is linux-64-scoped because the triple is x86_64-specific: macOS
      uses its ABI-stable clang, and the out-of-tree aarch64 env uses the
      `aarch64-conda-linux-gnu` triple (see `dev/BUILD_NOTES.md`).
    - **`AMICI_TRY_ENABLE_HDF5 = "OFF"`** in `[activation.env]` (global, both
      platforms). AMICI uses HDF5 only to read/write simulation data as files; the
      suite drives it in-process through numpy and never touches that path. Left
      to its "ON if available" default, AMICI's CMake half-finds HDF5 — the C
      headers resolve but the C++ header `H5Cpp.h` does not — and the build fails
      compiling `hdf5.cpp`. OFF skips an unused native dependency and makes the
      build self-contained. It must hold both at install time and when each
      model's `sbml2amici` reconfigures, hence global rather than linux-64-only.
  - **Version: AMICI 1.3.0, the latest release** (2026-12-15), from PyPI. Until
    then the environment built 1.2.0 plus three upstream fixes 1.2.0 lacked (a
    solver-reuse regression, a stale stop time, and an import failure on one of its
    models), from the tag `v1.2.0-bench.2` of the fork `github.com/wshlavacek/AMICI`
    (commit `f9f0dfe3`). 1.3.0 carries all three: its release notes list them, and
    each merge commit is an ancestor of the `v1.3.0` tag. So the fork and its
    `env.AMICI_BACKPORTS` entry are gone. The fixes:
      - AMICI-dev/AMICI#3566, reactivate root functions when a solver is reused
        (fixes #3512: a reused `Solver` kept a root function that sat at zero
        through one simulation inactive in the next, so it missed an event in its
        first step, and a warm re-run differed from a fresh one);
      - #3615, clear a stale stop time when the solver is re-initialized (fixes
        #3569: a reused `Solver` failed after an aborted simulation);
      - #3627, SBML initial assignments that read an event-assigned parameter or
        compartment use its initial value, and one that reads a rate-ruled
        compartment imports (fixes #3620: Winter 2017, BIOMD0000000627, failed to
        import with `'Compartment' object has no attribute 'getValue'`).

    Installed from a package index, AMICI writes no `direct_url.json`, and
    `env.amici_identity()` names it by its version, `1.3.0`: that is what every
    result is keyed on (`reference_versions`) and what staleness reasons and the
    published environment line show. Every result keyed on the fork's label, `1.2.0
    + backported fixes (wshlavacek/AMICI v1.2.0-bench.2, f9f0dfe3)`, is out of date
    against it. A build from git still reports the version of the release it
    started from, so `env.amici_identity()` still names one by its source instead
    (URL, tag, commit and subdirectory, from `direct_url.json`; `patched: true`):
    `<version> + backported fixes (...)` for a commit in `env.AMICI_BACKPORTS`,
    which is empty now, `<version> + unreleased changes (...)` for any other, never
    the bare version. Such a build must keep the release's `version.txt` (a local
    version label such as `1.2.0+bench.1` breaks every model compile: AMICI writes
    the first three dot-fields of its version, `1.2.0+bench`, into each model's
    `find_package`, which CMake rejects). A git install that records no commit
    cannot be identified, and `bench doctor` FAILs it.

    AMICI-dev/AMICI#3513 (an output time within rounding of a previous output time
    or of an event time came back NaN with `rdata.status == 0`, a success status on
    wrong output) was closed as completed on 2026-12-15, after a maintainer
    re-checked it on 1.3.0. The guard stays, as a defence: every AMICI adapter (ode,
    steady, sens and their SBML paths) checks everything it reads from AMICI and
    raises `AmiciNonFiniteOutput` on a NaN or infinity ("non-finite output with
    status success (AMICI-dev/AMICI#3513)"), so such a run is recorded as AMICI's
    failure, never a pass or a DIFF of BNGsim. The adapters also build a fresh
    `create_solver()` per run, so #3512 could not reach them in any case.

    What else 1.3.0 changes, and how the harness meets it:
      - A model import now owns its output directory: it removes a previous import
        there and raises `FileExistsError` if the directory holds other top-level
        entries (a `.amici_model.json` marker records what AMICI wrote; a
        directory from an older AMICI is recognized by its `setup.py`, as one
        model's). No adapter writes anything else into one: the SBML sits beside
        it, and the store of compiled models (below) writes `model.xml` and
        `BUILD.json` beside its `amici_model/`, never in it. The ode, steady, sens
        and sens-sbml directories (`amici_model`, `amici_steady`,
        `amici_sens_model`, `amici_petab_model`) are in the job's scratch, made new
        for each job, and builds that share one (a sens-sbml engine's parts, a
        timing job's trial and timed builds) run one after another, the earlier one
        in a forked child that has exited, so clearing it costs nothing. The sens-conformance cases' SBML share one directory of the
        cache, which outlives a run, so each case compiles into its own
        (`amici_oracle_<case>`, as each fixture has `amici_<fixture>`): the single
        `amici_oracle` an older AMICI filled with every case's package would be
        refused. The store keeps only the model's package, not the marker, and
        `import_model_module` does not read the marker, so a stored build imports
        as before.
      - `amici.SbmlImporter` and `amici.MeasurementChannel` are deprecated, and so
        is reaching a submodule after a bare `import amici`: the adapters import
        `SbmlImporter` from `amici.importers.sbml` and `MeasurementChannel` from
        `amici.importers.utils` (the vendored `src/bench/standards/_vendor/` is
        left as it came).
      - PEtab support needs petab (libpetab-python) >= 0.11.0, and 1.3.0 needs
        sbmlmath >= 0.5.0 and NumPy >= 2.2: the lock already holds petab 0.11.0
        (pinned), sbmlmath 0.5.0/0.6.0 and NumPy 2.5.
      - AMICI's own test models (`amici/testing/models.py`, the sens-conformance
        fixtures' source) differ from the fork's only in their import lines;
        `sens_conformance.fixtures.FIXTURE_SOURCE` names v1.3.0's commit
        (`5dd7069c`) and that file's sha256.

    The core and every model are built with the env's one pinned `swig` (see the
    build-isolation note above), and `bench doctor`'s AMICI self-test (a compile and
    a run) checks that they still agree. pixi does not rebuild an installed AMICI
    when only its build options change, and uv reuses a cached wheel of the same
    version: to rebuild, uninstall it from the env (`uv pip uninstall --python
    .pixi/envs/default/bin/python amici`) and install with an empty cache
    (`PIXI_CACHE_DIR=<empty dir> pixi install --locked`), or clear
    `~/.cache/rattler/cache/uv-cache/{sdists,builds}-*` for amici (it keys the sdist
    build dir and can hold an old `CMakeCache`).

### Compiled AMICI models are stored and reused (`bench.amici_cache`)

AMICI's per-model compile (`sbml2amici`) costs seconds on a small model and about a
day on the largest `.net` exports (ode-net's Fröhlich 2023, 1612 species and 17516
reactions: 22.5 h, nearly all of it AMICI's code generation), far past a job's
per-engine budget. What it builds depends only on its inputs, so every job that
compiles an AMICI model stores the build, and every later job with the same inputs
imports it instead:

- **Where**: `<cache>/amici-builds/<key>/` beside the downloads (`bench run --cache`,
  `.cache` by default, which every worktree links to), or the directory
  `$BENCH_AMICI_BUILDS` names (`off` turns the store off). Each entry holds
  `amici_model/<module>/` (the model's package: its extension and Python wrapper,
  what importing it needs; not the generated sources, CMake's build tree or the
  static library installed beside the extension), `model.xml` (the SBML it was built
  from) and `BUILD.json` (the key's parts, the compile's seconds as measured when it
  was made, how it ran in parallel, the CPU it was made on, the date).
- **The key** is the sha256 of: each input file's bytes (the SBML; for a sens-sbml
  PEtab problem every PEtab table); the AMICI build (`env.amici_version()`: a
  release by its version, a build from git by its source and commit); every keyword the adapter gives the importer (the module
  name, `generate_sensitivity_code`, `compute_conservation_laws`, the observation
  model by its channels' fields, the fixed parameters; a test ties each adapter's
  keywords to its key); the compiler (`$CXX --version`'s first line, not its path,
  so another environment of the same lock shares builds); every environment variable
  AMICI reads that changes what it makes (1.2.0 and 1.3.0 alike), as set or unset (`AMICI_CXXFLAGS`,
  `AMICI_LDFLAGS`, `CXXFLAGS`, `CPPFLAGS`, `LDFLAGS`, `ENABLE_AMICI_DEBUGGING`,
  `ENABLE_GCOV_COVERAGE`, `AMICI_EXTRACT_CSE`, `AMICI_EXPERIMENTAL_SBML_NONCONST_CLS`,
  and `GITHUB_ACTIONS`, under which its SBML importer turns that last switch on);
  the versions of sympy and python-libsbml and of the SWIG and CMake it builds
  with (a lock update can move them without moving AMICI); and the Python ABI
  (`EXT_SUFFIX`). A new AMICI, compiler, tool or Python starts a new set of builds;
  old entries are never read again and can be deleted.
- **Stored atomically**: a job compiles in its node-local scratch as before (so its
  compile seconds are the compile's), copies the package to `.tmp-<key>-*` in the
  store and renames it to `<key>`; a reader sees no entry or a complete one.
  `<key>.lock` (`flock`, which the NFS client hands to the server's lock manager) is
  held from the check to the store, so a second job wanting the same build waits for
  the first and then imports it. While it holds the lock, a small process of the
  holder's touches the lock file every 15 s (a process, not a thread: libsbml's
  validation of Fröhlich 2023's SBML holds the holder's GIL for a minute), and a
  waiter, which reads the file's time through a fresh open so that an NFS client's
  attribute cache does not hide a touch, waits as long as the holder keeps touching it.
  The waiting job's own per-engine budget bounds the wait (its stage then reads
  "waiting for another job's build of this AMICI model", so a TIMEOUT there is named
  as the wait). The wait ends when the holder's build does, so it takes no longer
  than the waiter's own compile, unless the holder runs out of a shorter budget than
  the waiter's first (a sweep job's 1200 s against a suite job's 3600 s, on one
  model): the waiter then compiles after it, with that much less of its own budget
  left. A lock its holder has not touched for 300 s (a dead node's, which may never
  be released), or one held past `$BENCH_AMICI_LOCK_WAIT` seconds where that is set,
  is given up on: the job builds without the lock, which is safe, since only one
  rename wins (`codegen_build.lock`). A job running the harness from before the
  heartbeat never touches its lock, so while such jobs share the store with newer
  ones (a run launched from an older checkout, whose `.cache` is this one), a newer
  job gives up on a live older holder after 300 s, not 600 s, and both compile; no
  result changes. A builder killed mid-copy leaves a `.tmp-` directory that
  the next builder of that key removes. A stored build that no longer imports (its
  extension's run path names the environment it was built in, which may have been
  removed) is a miss: the job builds it again and puts its build in the entry's place,
  moving the broken one aside first (`codegen_build.broken_entry`,
  `replaced_broken_entry`); a job that found the same broken entry imports that
  rebuild once it has the lock (a new entry directory, whatever its `BUILD.json`
  date), and its record then says `broken_entry_then_rebuilt`. So is an entry left
  incomplete, without its
  `BUILD.json` or its package (an interrupted copy or removal), which would otherwise
  refuse every later store (`incomplete_entry`, `replaced_incomplete_entry`).
- **Timing jobs compile on their own node.** A stored build's compile was measured
  where and when it was made, on a correctness node under that node's load, so a
  timing job's timed AMICI build compiles the model again, on the timing node, in a
  forked child (so a crash in the compile cannot take the timing job with it) under
  three times the stored compile's seconds (at least 120 s, at most 1200 s), and
  imports it from the job's scratch, storing nothing
  (`codegen_build.compiled_for_timing` names the entry it did not use). It does not
  when the stored compile took over 600 s (`TIMING_RECOMPILE_SECONDS`, half the
  sweeps' per-engine budget: in the 0.19.0 sweeps, five builds of 718-1,167 s, and
  the day-long `.net` exports of the suites), nor when the compile here fails or
  overruns (`timing_compile_failed`): the stored build is then imported, its compile
  seconds stay in `codegen_seconds`, labelled `stored build`, and out of the
  timing's published `presim_seconds`. The timing job's trial, in a forked child,
  imports the stored build; where there was none, the trial compiles and stores it,
  and the timed build takes that compile, made in this job on this node, as its own
  (`compiled_in_this_job`). `bench submit` plans each timing job with the compile it
  will repeat, read from its correctness record (`slurm.with_amici_recompile`).
- **What a result says**: AMICI's `config` records `codegen_cache_hit`. On a hit,
  `codegen_seconds` is the cold compile's seconds from `BUILD.json`, with
  `codegen_seconds_source: "cache"` and `codegen_build` (the key, the CPU it was built
  on, the date, its parallelism: `AMICI_PARALLEL_COMPILE`, the CPUs the compile could
  use, the CPU a job pinned it to), and `load_seconds` the import measured in this
  job; so pre-sim still reports what the compile costs, and the published CSVs say
  where it came from (`codegen_from`, `codegen_built_on`: docs/published_format.md).
  On a miss it is measured (`codegen_seconds_source: "measured"`) and
  `codegen_build.stored` says whether the build went into the store. What the store
  cost the job (`codegen_build.key_seconds`, computing the key, which runs SWIG's and
  CMake's `--version` and hashes the inputs; `lock_waited_seconds`; `store_seconds`;
  together with a broken entry's failed import, `harness_seconds`) is not AMICI's work
  and is not in its `cold_seconds`. A correctness job's per-engine budget then covers
  what AMICI ran: the import and the solves on a hit (and any wait for another job's
  build of the same model).

A compile too long for any job is run on its own, with no budget, as the adapter
runs it, and then imported with `tools/amici_cache_import.py`. Its directory holds
`amici_model/` (the importer's output directory), `model.xml` (the SBML compiled) and
`BUILD.json` (`compile_seconds`, `sbml2amici` with its `model_name` and keywords,
`amici` the build's label, `host_cpu`, `built`, and optionally `parallelism`, `tools`,
`build_env`):

```
pixi run python tools/amici_cache_import.py <build dir> --problem <problem id> --capability ode \
    --parallelism '{"amici_parallel_compile": "", "amici_import_nprocs": "1", "pinned_cpu": null, "exclusive_node": true}'
```

It prepares the problem as the capability does (for a `.net` model, BNG2.pl's network
and its SBML export) and refuses, naming the parts that differ, unless the SBML is
byte for byte the build's and the importer's keywords, module name, AMICI build,
compiler (the one the build's CMake cache names) and Python ABI are this
environment's. Two things it takes on trust: BUILD.json's `amici` label (the build
itself checks only AMICI's release number when it is imported), and, unless
BUILD.json gives them, the tools' versions and the build environment, which are
taken from the environment the import runs in and listed in the stored BUILD.json
under `assumed_from_import_environment`. It writes to the store jobs use (`--cache`'s
`amici-builds/`, or `$BENCH_AMICI_BUILDS`); `--dry-run` checks without copying. The
source directory is only read. ode-net's Fröhlich 2023 build (SBML sha256
`4acea4a978c5...`, `generate_sensitivity_code=False`, module `bench_model`; its
compile ran unpinned on an exclusive node with `AMICI_PARALLEL_COMPILE` empty, every
hardware thread) matched and was imported this way. For ode-net's Imoto 2026 build,
once its long compile ends:

```
pixi run python tools/amici_cache_import.py <long-compile dir>/ksr1_raf_mek_inhibitor_response_imoto2026 \
    --problem ksr1_raf_mek_inhibitor_response_imoto2026 --capability ode --dry-run \
    --parallelism '{"amici_parallel_compile": "", "amici_import_nprocs": "1", "pinned_cpu": null, "exclusive_node": true}'
```

(only a long compile that ran with `AMICI_IMPORT_NPROCS` unset or 1: one at more
processes is another model and is refused, below)

then the same without `--dry-run`, with its `--parallelism`. (The long compile's
output directory must first be laid out as above: its `work/amici_model/`, the
`model.xml` it compiled, and a `BUILD.json` with the measured `compile_seconds`.)

**AMICI's model import runs serially (`AMICI_IMPORT_NPROCS=1`).** AMICI can compute some of
a model's symbolic derivatives (`smart_jacobian`'s elements, `_parallel_applyfunc`) in a
pool of processes (`AMICI_IMPORT_NPROCS`, default 1). That would not cut the day-long
imports of the largest `.net` exports, whose time goes to a serial NumPy loop (the
recursion depth of `w`; `upstream/amici/large-network-import-slow/`), and it does not
make the same model, so every build the harness makes sets it to 1 for the import, whatever the
caller's environment says (`bench.amici_cache.serial_import`), and records that in
`BUILD.json`'s `parallelism` (`amici_import_nprocs`). `tools/amici_cache_import.py`
refuses a build whose `BUILD.json`, `--parallelism` or long compile `result.json` says its
import ran in parallel, and one for which none of them says how it ran.
The reason:
- AMICI patches sympy's derivative of a power (`_custom_pow_eval_derivative`, which
  keeps `d/dx (c*x)**n` as `n*c*(c*x)**(n-1)` instead of dividing by `x`). Its
  `_monkeypatch_sympy` sets that patch in the importing process only.
- The pool's workers (a forkserver pool, `amici._symbolic.sympy_utils._get_pool`)
  differentiate with sympy's own rule, which divides by the base.
- Checked on three small models from the store of compiled models, each built with
  AMICI 1.2.0 (the pinned fork build) at 1 and at 8 processes into the same path:
  - two (9 species, 14 reactions; 7 species, 17 reactions) gave byte-identical generated
    sources and extensions;
  - the third, a 22-species, 31-reaction `.net` export, gave other code for three
    entries of `dwdw.cpp`. The parallel build divides by an assignment-rule quantity
    that starts at 0, and its forward simulation fails (AMICI status -4), while the
    serial build's runs (status 0).
- In a pool worker, `d/dx (x/10**K)**(10**h)` comes out as `10**h*(x/10**K)**(10**h)/x`
  (infinite at `x = 0`). In the importing process it is
  `10**h*(x/10**K)**(10**h - 1)/10**K`.

AMICI's main branch had the same worker code (early December 2026). The same holds for a
build with sensitivities (`dwdp.cpp` and `dydp.cpp` differ as well). AMICI 1.3.0's pool
workers apply the patch too: `tests/amici_pool_derivative.py` finds them patched and
their derivative of the power no longer divides by `x` (on 1.2.0 they did not, and it
did). Builds still import serially: a parallel import could be used after the
three-model check passes on 1.3.0, which has not been run.

## BioNetGen 3 (BNG3)

A reference ODE engine on both ODE suites (`Bng3ODE` and `Bng3SBML` in
`bench.capabilities.ode`). It is installed from PyPI with no build: `pixi.toml` pins
`bionetgen==3.0.0a1`, whose wheels cover linux-64, osx-arm64 and linux-aarch64.

- **The package name is PyBioNetGen's.** RuleWorld publishes BNG3 as `bionetgen` 3.x;
  every version below 3 is PyBioNetGen, a different program. `env.bng3_identity()`
  reports anything below 3 as an error that names PyBioNetGen, and `bench doctor`
  prints it, so an out-of-tree environment that picked up PyBioNetGen fails there,
  not in a job.
- **It reads the `.net` through BNGL actions.** BNG3's Python `load()` parses BNGL
  only, so the adapter writes `readFile({file=>"model.net"})` and
  `simulate({method=>"ode", backend=>"native", ...})` and executes them. The
  actions are kept in the job's record. BNG3's `simulate` action ignores an option it
  does not read without an error, so the adapter names only options it reads
  (`tests/test_ode_bng3.py` holds the list).
- **Its own solvers, never BNGsim.** The wheel is built without BNG3's optional
  BNGsim backend, and the actions name `backend=>"native"`, so that
  `BIONETGEN_FINITE_BACKEND` cannot select it in a build that has it. Its native
  ODE path drives SUNDIALS CVODE as run_network does (BDF, Newton, CVODE's
  difference-quotient Jacobian), so on a dense solve the two take much the same
  steps.
- **It picks its own linear solver by size.** Below 500 species it is dense, as
  run_network is run; from 500 it is GMRES with no preconditioner, retried once
  dense when CVODE fails up to 2,000 species, and no `simulate` option makes it
  dense (3.0.0a1, `cpp/engine/OdeIntegrator.cpp`). The record names the one it
  picks (`ode.bng3_linear_solver`). Setting `BNG3_CVODE_STATS` makes BNG3 print
  CVODE's counters to stderr, linear iterations included, which tells the two
  apart.
- **No PSA reference.** BNG3's Python wrapper does not pass `seed` to its PSA or PLA
  methods in 3.0.0a1, so a run cannot be reproduced; it is not used as one.

## Catalyst.jl

A reference engine of the ODE and SSA core suites (`bench.capabilities.catalyst`). It is
a Julia package, so pixi does not install it: `pixi run fetch-catalyst` downloads the
Julia release `src/bench/juliaenv.py` pins by sha256, installs the packages
`src/bench/julia/Manifest.toml` locks, and compiles them, all under `.cache/julia`
(`$BENCH_JULIA_HOME`). Run it on a node with network access; jobs need none.

- **Its own process.** libRoadRunner and Julia each carry an LLVM, and Julia installs
  signal handlers, so Julia is never loaded into the Python process. Each engine runs
  `src/bench/julia/worker.jl` and sends it one request a line. A solve is timed inside
  Julia, so neither the messages nor the copying of results is in a time.
- **Compiled for every node type.** Julia's compiled packages are specific to a CPU, and
  one checkout serves several node types, so they are compiled for the CPU list Julia's
  own releases use. A job runs with `--compiled-modules=strict`: a package with no usable
  compiled copy is an error, not minutes of compiling inside a job. `bench doctor` starts
  the process on the node it runs on, which checks this.
- **Nothing shared is written.** A job's Julia writes to a depot in the job's scratch and
  only reads the installed one.
- **Most of its one-time cost is the first solve.** Julia compiles a model's code when it
  first runs, so a job spends a minute or two on Catalyst before its first result. The
  estimates `bench submit` packs tasks by allow for it (`catalyst.COLD_SECONDS`).
- **Species names and units.** The `.net` importer shortens species names; its own map
  gives the full ones. It turns a species BioNetGen holds fixed (`$`) into a parameter,
  which the worker reads as a constant column. SBMLImporter holds some species as amounts
  and others as concentrations, by what the file gives each one's initial value as; the
  ODE path divides an amount by its compartment's size.
- **An event that changes a parameter leaves it changed** in the problem the next solve
  starts from. The worker solves such a model from a fresh copy each time, and does not
  time the copying.
- **What the importers do not read**, at the pinned versions: a `.net` with an observable
  that matches no species (ReactionNetworkImporters 1.5.5 stops with a `BoundsError`), and
  an SBML event whose trigger combines conditions with *and* or *or* (SBMLImporter 4.4.1
  says so). Such a member records Catalyst.jl as failed, with that message.
- **An event delay is ignored without a warning** by SBMLImporter 4.4.1: the event fires
  when its trigger does. No core-suite member has a delay other than zero.

To move to newer packages, edit `[compat]` in `src/bench/julia/Project.toml`, resolve with
the pinned Julia, and commit both files. That re-runs the four suites.

## SciPy

The other engine of four one-off sweeps ([sweeps.md](sweeps.md), `scipy-net`,
`scipy-bngsim-rhs-net` and their `-scan-net` counterparts;
`bench.capabilities.scipy_ode`), and of no suite. It is installed
from PyPI with no build, at the exact version `pixi.toml` pins. What the adapter has to
work around, all on SciPy 2.0.0rc1:

- **A success may hold no answer.** Both `solve_ivp` and `odeint` report success when the
  right-hand side, and then the solution, is NaN. The adapter refuses a trajectory that
  is not finite.
- **A blow-up never returns.** On `y' = y**2` past its singularity, `solve_ivp`'s LSODA
  takes ever smaller steps and does not stop. The job's per-engine budget ends it; in a
  scan sweep, an alarm at that parameter set's own limit does.
- **`odeint` stops at 500 steps** between two output times by default (`mxstep`), where
  `solve_ivp` and BNGsim go on. The adapter raises it to the largest value it takes.
- **`solve_ivp` returns one counter.** Its LSODA reports right-hand-side evaluations and
  always 0 Jacobians. `odeint` reports steps, evaluations and Jacobians.

## Network-free reference: standalone NFsim

The network-free capability (`docs/DESIGN.md` section 5.5) runs one standalone
engine beside BNGsim's embedded copies. It is not in the pinned environment.

### NFsim: the binary BioNetGen bundles, under the loader swap

BioNetGen 2.9.7's `bin/NFsim` is NFsim 2.0.3 (2.9.6's was 2.0.2, 2.9.5's and 2.9.4's
2.0.1; 2.9.4 is the first BioNetGen release to bundle NFsim 2; 2.9.3's, NFsim 1.14.3, is kept for
comparison runs only, by pointing `BNGPATH` at an unpacked 2.9.3). Like `run_network` it
needs glibc ≥ 2.34 and `GLIBCXX_3.4.29` (2.9.3's through 2.9.7's binaries alike); on an
older host (RHEL 8, glibc 2.28) it fails to start with `GLIBC_2.34 not found`. It is
run, unchanged, under the same newer loader `pixi run fetch-glibc` installs for
`run_network` (section "run_network" above). The twist is that the capability runs NFsim
through BNG2.pl, which execs `$BNGPATH/bin/NFsim` itself, so the loader prefix cannot be
put on its command line. Each job therefore builds, in its own scratch directory, a
mirror of the fetched distribution (`env.bng_launch_tree`): every entry a symlink to the
original, except `bin/NFsim` and `bin/run_network`, which are two-line shell scripts that
`exec` the unchanged binary under the loader. BNG2.pl is run with `BNGPATH` naming the
mirror. The binaries' bytes, and so BioNetGen's sha256 in every fingerprint, are
untouched. Where no loader swap is configured (a host whose glibc is new enough, macOS),
the distribution is used as it is. On macOS, `fetch-bionetgen` clears
`com.apple.quarantine` after unpacking, so Gatekeeper does not stop NFsim or
`run_network`. Nothing to install beyond `fetch-bionetgen` and `fetch-glibc`;
`bench doctor` launches NFsim and checks that its banner reports the version the
distribution bundles (v2.0.3 for 2.9.7). The 2.9.7 / 2.0.3 validation (run_network's
`--on-the-fly`, the corpus generation check and the reference-failure re-checks) is in
[evidence/bionetgen_2.9.7.md](evidence/bionetgen_2.9.7.md); the 2.9.6 / 2.0.2 one, with
the NFsim seed-rounding change, in [evidence/bionetgen_2.9.6.md](evidence/bionetgen_2.9.6.md).

### RuleMonkey: not built

Through harness version 3 the harness also built RuleMonkey's own command-line driver,
`rm_driver` (v3.13.0), with `bench fetch-rulemonkey`, and ran it beside `nf_exact`. It
was removed in December 2026. `nf_exact` is the RuleMonkey the BNGsim wheel embeds, so
the driver was the same code only while the two versions matched: bngsim 0.20.0 embeds
v3.14.2, and the pinned driver had stayed at v3.13.0, so the time ratio between them
measured the version gap and the driver's start-up, not BNGsim. The harness now builds
and runs no RuleMonkey, and neither `fetch-rulemonkey` nor `$BENCH_RULEMONKEY_PATH`
exists. The version `nf_exact` embeds is whatever the wheel carries (BNGsim's
`third_party/rulemonkey/VENDOR.json` names it).
