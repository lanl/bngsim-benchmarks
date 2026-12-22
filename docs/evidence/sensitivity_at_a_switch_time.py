"""Who is right about a sensitivity with respect to the time a term switches on.

    pixi run python docs/evidence/sensitivity_at_a_switch_time.py RECORD_DIR [SWITCH_TIME]

RECORD_DIR holds a sweep job's ``correctness.json`` and ``correctness.npz`` (e.g.
``results/sweeps/amici-sens-sbml/biomd0000000075/bngsim-vs-amici/auto/``). Reads only
those two files: no engine is run.

Array layout, derived from the data and checked against the record: in each engine's
array the LAST column is the trajectory and the ones before it are the sensitivities in
``params`` order. (On BIOMD0000000117 the last column's bngsim-vs-amici difference is
5.9739e-07, which is exactly the record's trajectory ``err``.) The arbiter carries
libRoadRunner's own, longer parameter list; its columns line up positionally with the
judged ones, which this script verifies before trusting any single column.

Prints, for every failing (species, parameter) pair: how the stored central finite
differences compare with each engine, whether they vouch for BNGsim, and what changes
when the output row that lands exactly on SWITCH_TIME is left out.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

VOUCH = 0.01       # agreeing with the finite differences this closely vouches for an engine


def rel(a: np.ndarray, b: np.ndarray, mask: np.ndarray | None = None) -> float:
    """|a - b| at its largest, over the larger of the two series' own scale."""
    if mask is not None:
        a, b = a[mask], b[mask]
    return float(np.abs(a - b).max() / max(np.abs(a).max(), np.abs(b).max(), 1e-30))


def main(argv: list[str]) -> int:
    d = Path(argv[0])
    switch = float(argv[1]) if len(argv) > 1 else None
    z = np.load(d / "correctness.npz", allow_pickle=False)
    rec = json.loads((d / "correctness.json").read_text(encoding="utf-8"))
    params = [str(p) for p in z["params"]]
    species = [str(s) for s in z["species"]]
    t = z["time"]
    bn, am = z["bngsim"], z["amici"]
    arb = next((k for k in z.files if k.startswith("arbiter_")), None)
    print(f"{d}\n{len(species)} species, {len(params)} judged parameters, "
          f"{len(t)} output rows from {t[0]:g} to {t[-1]:g}")
    print(f"outcome {rec.get('outcome')}; arbiter array: {arb}")

    nb = bn.shape[2] - 1
    print("\ntrajectories (the last column), max |diff| over time:")
    print(f"  bngsim vs amici   {max(rel(bn[:, i, nb], am[:, i, nb]) for i in range(len(species))):.4e}")
    if arb is None:
        print("\nno finite-difference arbiter stored: nothing to adjudicate with.")
        return 1
    ar = z[arb]
    na = ar.shape[2] - 1
    print(f"  bngsim vs {arb[len('arbiter_'):]}  "
          f"{max(rel(bn[:, i, nb], ar[:, i, na]) for i in range(len(species))):.4e}")

    positional = sum(1 for j in range(min(nb, na)) if rel(bn[:, 0, j], ar[:, 0, j]) < 0.5)
    print(f"\ncolumn alignment: {positional} of {min(nb, na)} judged columns match the "
          f"arbiter column of the same index within 0.5 relative")
    if positional < min(nb, na):
        print("  (alignment is not positional everywhere; read the per-pair rows with care)")

    failed = (((rec.get("verdicts") or {}).get("amici") or {}).get("sensitivity") or {}
              ).get("failed") or []
    if not failed:
        print("\nno failing (species, parameter) pairs in the record.")
        return 0
    keep = None if switch is None else np.abs(t - switch) > 1e-12
    print(f"\n{len(failed)} failing pairs"
          + (f"; dropping {int(np.sum(~keep))} output row(s) at t = {switch:g}" if keep is not None else ""))
    head = f"{'species':20s} {'parameter':22s} {'bn-vs-fd':>9s} {'am-vs-fd':>9s}"
    print(head + (f" {'bn-vs-fd kept':>14s}" if keep is not None else "") + "  vouched?")
    n_all = n_kept = 0
    for s, p, _ratio in failed:
        i, j = species.index(s), params.index(p)
        b, a, r = bn[:, i, j], am[:, i, j], ar[:, i, j]
        bf, af = rel(b, r), rel(a, r)
        ok = bf < VOUCH <= af
        n_all += ok
        line = f"{s:20s} {p:22s} {bf:9.4f} {af:9.4f}"
        if keep is not None:
            bfk, afk = rel(b, r, keep), rel(a, r, keep)
            ok_k = bfk < VOUCH <= afk
            n_kept += ok_k
            line += f" {bfk:14.4f}"
            ok = ok_k
        print(line + f"  {'YES' if ok else 'no'}")
    total = len(failed)
    print(f"\nvouched as stored: {n_all} of {total}")
    if keep is not None:
        print(f"vouched with the switch row dropped: {n_kept} of {total}")
    print("sensitivity.refuted needs every failing pair vouched (sensitivity.py, "
          "np.all(vouched[failing])), so any pair the finite differences cannot "
          "adjudicate suppresses the refutation of all the others.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
