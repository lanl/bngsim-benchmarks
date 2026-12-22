"""Whether two runs of a stochastic job ran the same ensembles.

    python3 docs/evidence/same_ensembles.py OLD NEW PROBLEM [SETTING]

Each of OLD and NEW is a published snapshot, a release run's worktree, or a results
directory. Reads each one's ``ssa/PROBLEM/*/SETTING/correctness.json`` and prints, for each
engine, its version in both and whether its ensemble's final means and variances are the
same to the last digit, then each reference's verdict against BNGsim in both (its worst
cell, z, cells flagged and p). A verdict that is the same to the last digit, beside a
reference whose ensemble did not change, says BNGsim's ensemble did not change in any cell
the verdict tested. A DIFF attributed on the old snapshot is then the same DIFF on the new
one, and evidence for BNGsim checked against the old one holds for the new one.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def record(snapshot: Path, problem: str, setting: str) -> dict:
    """The job's record, under a published snapshot (``jobs/``), a release run's worktree
    (``results/``), or a results directory itself."""
    for root in (snapshot / "jobs", snapshot / "results", snapshot):
        found = sorted((root / "ssa" / problem).glob(f"*/{setting}/correctness.json"))
        if len(found) > 1:
            raise SystemExit(f"{len(found)} records match ssa/{problem}/*/{setting} under "
                             f"{snapshot}; name one setting, not a pattern:\n  "
                             + "\n  ".join(str(p) for p in found))
        if found:
            return json.loads(found[0].read_text(encoding="utf-8"))
    raise SystemExit(f"no ssa/{problem}/*/{setting}/correctness.json under {snapshot}")


def version(rec: dict, engine: str) -> str:
    return str(((rec.get("environment") or {}).get(engine) or {}).get("version"))


def verdict(v: dict) -> str:
    w = v.get("worst") or {}
    flagged = v.get("n_flagged") or {"mean": 0, "variance": 0}
    return (f"{'PASS' if v.get('passed') else 'DIFF'}, worst {w.get('species')} "
            f"{w.get('statistic')} at t = {w.get('time')}, z {w.get('z')!r}, "
            f"flagged {flagged.get('mean', 0)} mean / {flagged.get('variance', 0)} variance, "
            f"p {v.get('p_value')!r}")


def main(argv: list[str]) -> int:
    old_dir, new_dir, problem = Path(argv[0]), Path(argv[1]), argv[2]
    setting = argv[3] if len(argv) > 3 else "auto"
    old, new = record(old_dir, problem, setting), record(new_dir, problem, setting)
    print(problem)
    ens_old, ens_new = old["measurements"]["ensembles"], new["measurements"]["ensembles"]
    for engine in sorted(ens_new):
        same = ens_old.get(engine) == ens_new[engine]
        print(f"  {engine} {version(old, engine)} -> {version(new, engine)}: final means and "
              f"variances {'the same' if same else 'DIFFERENT'}")
    for engine in sorted(new.get("verdicts") or {}):
        a, b = (old.get("verdicts") or {}).get(engine), new["verdicts"][engine]
        print(f"  {engine} vs bngsim:")
        print(f"    old: {verdict(a) if a else '(none)'}")
        print(f"    new: {verdict(b)}{'  (the same)' if a == b else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
