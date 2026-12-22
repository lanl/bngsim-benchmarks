"""How often each BNGsim setting agrees with the default, over a run's settings sweeps.

    pixi run python docs/evidence/settings_agreement.py RESULTS_SWEEPS_DIR

RESULTS_SWEEPS_DIR is a run's ``results/sweeps`` (e.g.
``/.../run-bngsim-0.21.0/results/sweeps``). Reads the stored ``correctness.json`` of
every ``settings-*`` sweep: no engine is run.

A settings sweep compares BNGsim with one setting changed against BNGsim's default, so
no third engine can adjudicate a disagreement and every DIFF needs a person. This script
is the first thing to run when triaging them, because the agreement rate separates the two
explanations: a setting that is broken fails on the models its code path touches, while a
model whose solution is not reproducible fails under *every* setting at once.

Prints the per-setting agreement rate, then the models that disagree and which settings
disagree on each, then -- for the ODE sweeps -- whether BNGsim's own vendored verdict
agreed, which distinguishes "the trajectories really differ" from "we compared noise".
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path


def main(argv: list[str]) -> int:
    root = Path(argv[0])
    sweeps = sorted(p for p in root.glob("settings-*") if p.is_dir())
    if not sweeps:
        print(f"no settings-* sweeps under {root}")
        return 1

    status: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    by_model: dict[tuple[str, str], list[str]] = collections.defaultdict(list)
    vendored: list[tuple[str, str, str, bool | None, float | None]] = []
    n_records = 0
    for sw in sweeps:
        for q in sw.rglob("correctness.json"):
            try:
                rec = json.loads(q.read_text(encoding="utf-8"))
            except Exception:                                   # noqa: BLE001
                continue
            n_records += 1
            problem = rec.get("problem") or q.relative_to(sw).parts[0]
            for name, v in (rec.get("variants") or {}).items():
                if v.get("status") is not None:
                    status[name][v["status"]] += 1
            for name in rec.get("disagree") or []:
                by_model[(sw.name, str(problem))].append(name)
                ver = ((rec.get("variants") or {}).get(name) or {}).get("verdict") or {}
                if "vendored_passed" in ver:
                    w = ver.get("worst") or {}
                    vendored.append((sw.name, str(problem), name,
                                     ver.get("vendored_passed"), w.get("peak")))

    total = sum(sum(c.values()) for c in status.values())
    print(f"{len(sweeps)} settings sweeps, {n_records} records, "
          f"{total} setting-against-default comparisons\n")
    print(f"{'setting':24s} {'agrees':>8s} {'disagrees':>10s} {'rate':>8s}   other")
    for name in sorted(status):
        c = status[name]
        ok, bad = c.get("ok", 0), c.get("disagrees", 0)
        other = {k: n for k, n in c.items() if k not in ("ok", "disagrees")}
        rate = f"{bad / (ok + bad):.2%}" if ok + bad else "-"
        print(f"{name:24s} {ok:8d} {bad:10d} {rate:>8s}   {other or ''}")

    print(f"\n{sum(len(v) for v in by_model.values())} disagreements on "
          f"{len(by_model)} (sweep, model) pairs:")
    for (sw, problem), names in sorted(by_model.items()):
        print(f"  {sw:20s} {problem[:46]:48s} {', '.join(sorted(names))}")

    models = collections.Counter(p for _, p in by_model)
    multi = {p: n for p, n in models.items() if n > 1}
    if multi:
        print("\nmodels that disagree in more than one sweep "
              "(a model's own doing, not one setting's):")
        for p, n in sorted(multi.items(), key=lambda kv: -kv[1]):
            print(f"  {p[:60]:62s} {n} sweeps")

    if vendored:
        print("\nBNGsim's own vendored verdict on each ODE disagreement "
              "(True = it agreed, so only our per-species check failed):")
        for sw, problem, name, vp, peak in sorted(vendored):
            tag = "  <-- our check alone" if vp else ""
            pk = f"{peak:.3g}" if isinstance(peak, (int, float)) else "?"
            print(f"  {sw:20s} {problem[:34]:36s} {name:8s} "
                  f"vendored_passed={str(vp):5s} worst peak {pk}{tag}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
