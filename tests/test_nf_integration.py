"""The network-free engines for real, on the CaMKII pilot: BNG2.pl writes the XML, and
BNGsim's two sessions and BNG2.pl's NFsim each draw a couple of trajectories on the
protocol's grid. Needs bngsim, BioNetGen (`pixi run fetch-bionetgen`, plus `fetch-glibc`
on an old-glibc host) and the model file (cached, or the network)."""

from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pytest
from conftest import REPO

from bench import env, specs
from bench.capabilities import nf

pytestmark = pytest.mark.integration

PROBLEM = "camkii_holoenzyme_activation_michalski2012_nfsim"


@pytest.fixture(scope="module")
def prep(tmp_path_factory):
    root = os.environ.get("BNGPATH")
    if not (root and (Path(root) / "BNG2.pl").exists()):
        pytest.skip("BioNetGen not installed; run `pixi run fetch-bionetgen`")
    pytest.importorskip("bngsim")
    problem = next(p for p in specs.load_all(REPO / "problems") if p.id == PROBLEM)
    work = tmp_path_factory.mktemp("nf")
    ctx = {"cache_dir": str(REPO / ".cache"), "workdir": str(work), "subprocess_timeout": 300}
    return nf._prepare(problem, ctx), work


def test_the_protocol_is_the_files_own_and_the_xml_names_its_observables(prep):
    p, _ = prep
    assert p["nf"].single and p["nf"].phases[0].n_points == 61
    assert p["names"] == ["Obs_Tot_CaMKII", "Obs_U", "Obs_C", "Obs_P"]


def test_every_engine_starts_from_whole_holoenzyme_counts(prep):
    # The file seeds its holoenzymes at a fractional count (NFsim 2.0.1 truncated it,
    # BNGsim rounded it, and libRoadRunner reads it as written); BNG2.pl's
    # setConcentration makes it whole for every engine.
    p, _ = prep
    rounded = p["info"]["model_preparation"]["rounded"]
    assert rounded and all(r["to"] == int(r["from"] + 0.5) for r in rounded)
    assert all(x == int(x) for _, x in nf.seed_counts(p["xml"]))
    assert p["seed_sets"].count("setConcentration(") == len(rounded)


@pytest.mark.parametrize("setting", nf.SETTINGS)
def test_bngsims_sessions_conserve_the_subunits_on_the_grid(prep, setting):
    p, _ = prep
    stack = nf.BngsimNF(setting, p["xml"], p["nf"], p["names"]).ensemble(2, 11)
    assert stack.shape == (2, 61, 4)
    assert np.all(stack[:, :, 0] == stack[0, 0, 0])  # Obs_Tot_CaMKII is conserved
    assert np.allclose(stack[:, :, 1:].sum(axis=2), stack[:, :, 0])


def test_bng2pls_nfsim_runs_under_the_harness_and_writes_the_same_xml(prep):
    p, work = prep
    ref = nf.NfsimBNG2(p, work / "nfsim", timeout=300)
    stack = ref.ensemble(2, 11)
    assert stack.shape == (2, 61, 4) and np.isfinite(stack).all()
    cfg = ref.config()
    # The NFsim the fetched BioNetGen bundles (2.9.7: NFsim 2.0.3).
    want = env.NFSIM_VERSION[env.bionetgen_identity()["version"]]
    assert cfg["version"] == want and cfg["xml_matches_harness"] is True
    assert "-cb" in cfg["nfsim_command"].split()
