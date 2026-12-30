"""The gradient-cost study of a showcase (issue #67's time-course arm), for
``bench.showcase``: the N_p sweep's points (``sens_np``) and its sharded points
(``sens_np_shard``), with the correctness job they require.

Two tables, each generated from the job records:

    gradient_cost.csv   one row per (N_p, row): each row's seconds over the arm's
                        conditions (the sum of per-condition medians, with its 95%
                        interval), the whole problem's seconds derived from it, and its
                        gradient's agreement with ``bngsim_gradient``'s
    cores.csv           one row per (N_p, core count) of the sharded points: the groups
                        combined as ``bench gather`` combines them
                        (``sens_np_shard.combined``), beside AMICI's adjoint and the
                        point's own 1-core time (``bngsim_gradient`` at that N_p);
                        where a node was slow (``SLOW_NODE``), which, and the time of
                        the others

The README and the two figures are generated from the manifest and these tables.
"""

from __future__ import annotations

import math
import statistics
from typing import Any

from . import plots, specs, summary
from .capabilities import sens, sens_np, sens_np_shard
from .jobs import CORRECTNESS, TIMING, Job
from .showcase import Study

NAME = "gradient-time-course"
TITLE = "Cost of a gradient over a time course"
COST_CSV = "gradient_cost.csv"
CORES_CSV = "cores.csv"
COST_FIGURE = "gradient-cost.svg"
CORES_FIGURE = "cores.svg"
COST_TITLE = "Cost of a gradient against the number of parameters"
CORES_TITLE = "BNGsim's gradient with its parameters split over many cores"

COST_COLUMNS = [
    "n_p", "row", "timing", "rounds", "conditions", "of_conditions",
    "seconds", "ci_low_s", "ci_high_s", "whole_problem_s", "agreement",
    "outcome", "error", "job_id",
]
CORES_COLUMNS = [
    "n_p", "cores", "groups", "parameters_min", "parameters_max", "conditions", "rounds",
    "sharded_s", "sharded_ci_low_s", "sharded_ci_high_s", "sharded_core_s",
    "one_core_s", "speedup_vs_one_core",
    "adjoint_s", "adjoint_min_s", "adjoint_max_s", "adjoint_core_s", "adjoint_groups",
    "sharded_over_adjoint", "agreement", "agreement_groups",
    "parallel_cores", "parallel_sharded_s", "parallel_adjoint_cores", "parallel_adjoint_s",
    "slow_groups", "others_min_s", "others_max_s", "others_s",
    "not_combined",
]
# A node whose group took more than this many times the median node's time is slow, and
# the page names it: a time on several nodes is the slowest node's, so one slow node sets
# it. In the study of bngsim 0.20.0 one node of 5 took 1.33 times the median, and no
# other core count had one past 1.09.
SLOW_NODE = 1.2
# The fewest nodes that say which one is slow: of two, either may be the odd one.
SLOW_NODE_MIN_GROUPS = 3
# How the README and figures name each row.
ROW_NAMES = {
    "bngsim_gradient": "BNGsim, forward (staggered)",
    "bngsim_simultaneous_gradient": "BNGsim, forward (simultaneous)",
    "amici_gradient": "AMICI, forward",
    "amici_adjoint": "AMICI, adjoint",
}
# How a sentence names the rows the adjoint is compared with.
IN_SENTENCE = {
    "bngsim_gradient": "BNGsim's forward method (staggered)",
    "bngsim_simultaneous_gradient": "BNGsim's forward method (simultaneous)",
    "amici_gradient": "AMICI's forward method",
    "amici_adjoint": "AMICI's adjoint method",
}


# --------------------------------------------------------------------------- #
# Jobs and protocol
# --------------------------------------------------------------------------- #
def applies(problem: specs.Problem) -> bool:
    return sens.CAPABILITY in problem.showcase and sens_np.sweep_spec(problem) is not None


def _point(job: Job) -> bool:
    return (job.capability == sens.CAPABILITY and job.kind == TIMING
            and (sens_np.is_sweep_setting(job.setting)
                 or sens_np_shard.is_shard_setting(job.setting)))


def optional(problem: specs.Problem, job: Job) -> bool:
    """The sweep's points the cores table does not need, whose 1-core times are the
    sharded points': the study can be published without them (``showcase.publish``)."""
    shard = sens_np_shard.shard_spec(problem)
    return (shard is not None and sens_np.is_sweep_setting(job.setting)
            and sens_np.n_p_of(job.setting) not in shard.get("points", ()))


def study_jobs(problem: specs.Problem, jobs: list[Job]) -> list[Job]:
    """The sweep's points and sharded points, and the correctness job they require."""
    points = [j for j in jobs if j.problem == problem.id and _point(j)]
    required = {j.requires for j in points if j.requires}
    return [j for j in jobs if j.id in required] + points


def protocol(problem: specs.Problem) -> dict[str, Any]:
    """What the points measure, from the spec and the capability's constants."""
    proto = problem.protocol_for(sens.CAPABILITY)
    sweep = proto["np_sweep"]
    return {
        "capability": sens.CAPABILITY, "arm": sens_np.ARM,
        "rows": list(sens_np.ROWS), "sharded_rows": list(sens_np_shard.ROWS),
        "sensitivity_set": len(proto["parameters"]),
        "seed": sweep["seed"], "points": list(sweep["points"]),
        "course": sweep["course"],
        "output_times": len(sens_np.grid(sweep["course"]["times"])),
        "shard": sweep.get("shard"),
        "tolerances": {"rtol": proto["rtol"], "atol": proto["atol"]},
        "objective": {"data_factor": sens.GRADIENT_DATA_FACTOR,
                      "sigma_fraction_of_peak": sens.GRADIENT_SIGMA_FRACTION,
                      "sigma_floor_atols": sens_np.SIGMA_FLOOR_ATOLS},
        "timing": dict(sens.TIMING_PROTOCOL),
        "rounds_max_n_p": sens_np.ROUNDS_MAX_NP,
        "timed_once": dict(sens_np.TIMED_ONCE),
    }


# --------------------------------------------------------------------------- #
# Tables
# --------------------------------------------------------------------------- #
def _number(value: Any) -> float | None:
    if isinstance(value, bool) or value in (None, ""):
        return None
    try:
        x = float(value)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def _error(rec: dict[str, Any], row: str | None = None) -> str | None:
    if row and rec.get(f"{row}_error"):
        return str(rec[f"{row}_error"])
    return rec.get("error")


def cost_rows(entries: list[dict[str, Any]],
              records: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """One row per (point, row), in N_p order. A row a point dropped (its trial or first
    evaluation failed) keeps its error and no numbers; a point that failed keeps one row
    per row with its outcome and error."""
    out = []
    points = [e for e in entries if sens_np.is_sweep_setting(e.get("setting"))]
    for e in sorted(points, key=lambda e: sens_np.n_p_of(e["setting"])):
        rec = records[e["job_id"]]
        m = rec.get("measurements") or {}
        sweep = m.get("sweep") or {}
        f = sens_np.report_fields(TIMING, m).get("sweep") or {}
        summed = sweep.get("sum_of_condition_medians") or {}
        for row in sens_np.ROWS:
            s = summed.get(row) or {}
            ci = (f.get("ci") or {}).get(row) or (None, None)
            out.append({
                "n_p": sens_np.n_p_of(e["setting"]), "row": row,
                "timing": f.get("timing"), "rounds": s.get("rounds"),
                "conditions": f.get("conditions"),
                "of_conditions": sweep.get("of_conditions"),
                "seconds": (f.get("seconds") or {}).get(row),
                "ci_low_s": ci[0], "ci_high_s": ci[1],
                "whole_problem_s": (f.get("whole_problem_seconds") or {}).get(row),
                "agreement": (f.get("agreement") or {}).get(row),
                "outcome": rec.get("outcome"),
                "error": None if row in summed else _error(rec, row),
                "job_id": e["job_id"],
            })
    return out


def _bngsim_seconds(rows: list[dict[str, Any]], n_p: int, row: str) -> float | None:
    """A point's seconds of ``row``, where the point passed."""
    for r in rows:
        if r["n_p"] == n_p and r["row"] == row and r["outcome"] == "PASS":
            return _number(r["seconds"])
    return None


def _slow_nodes(numbers: list[int], fields: list[dict[str, Any]]) -> dict[str, Any]:
    """The groups whose node was slow (``SLOW_NODE``), the range of the other groups'
    own times, and those groups' time combined (``others_s``); nothing where none was.
    A group's own time is the table's statistic on its rounds alone."""
    if len(fields) < SLOW_NODE_MIN_GROUPS:
        return {}
    own = [sens_np.sum_of_medians({"wall": sens_np_shard.combine([f["rounds"]])},
                                  n_boot=1)["wall"]["seconds"] for f in fields]
    limit = SLOW_NODE * statistics.median(own)
    slow = [g for g, s in zip(numbers, own, strict=True) if s > limit]
    if not slow:
        return {}
    others = [s for s in own if s <= limit]
    rest = [f for f, s in zip(fields, own, strict=True) if s <= limit]
    return {"slow_groups": " ".join(map(str, slow)),
            "others_min_s": min(others), "others_max_s": max(others),
            "others_s": sens_np_shard.combined(rest)["wall"]["seconds"]}


def cores_rows(entries: list[dict[str, Any]], records: dict[str, dict[str, Any]],
               cost: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """One row per (N_p, core count): its groups combined where every group passed and
    they timed the same conditions; else ``not_combined`` says why, and the row has no
    numbers."""
    groups: dict[tuple[int, int], list[tuple[int, int, dict[str, Any]]]] = {}
    for e in entries:
        if not sens_np_shard.is_shard_setting(e.get("setting")):
            continue
        n_p, cores, group, count = sens_np_shard.parse_setting(e["setting"])
        groups.setdefault((n_p, cores), []).append((group, count, records[e["job_id"]]))
    out = []
    for (n_p, cores), mine in sorted(groups.items()):
        mine.sort(key=lambda g: g[0])
        count = mine[0][1]
        sizes = sens_np_shard.layout(n_p, cores)
        one = _bngsim_seconds(cost, n_p, sens_np.REFERENCE_ROW)
        row: dict[str, Any] = {"n_p": n_p, "cores": cores, "groups": count,
                               "parameters_min": min(sizes), "parameters_max": max(sizes),
                               "one_core_s": one}
        failed = [f"group {g} of {count}: {rec.get('outcome')}" for g, _, rec in mine
                  if rec.get("outcome") != "PASS"]
        have = {g for g, _, _ in mine}
        absent = [f"group {g} of {count}: no record" for g in range(1, count + 1)
                  if g not in have]
        if failed or absent:
            out.append({**row, "not_combined": "; ".join(absent + failed)})
            continue
        fields = [sens_np_shard.report_fields(rec.get("measurements") or {})["shard"]
                  for _, _, rec in mine]
        conditions = sorted({len(f["rounds"][0]) if f["rounds"] else 0 for f in fields})
        if len(conditions) > 1:
            out.append({**row, "not_combined": "the groups timed different numbers of "
                        "conditions (" + ", ".join(map(str, conditions)) + ")"})
            continue
        try:
            c = sens_np_shard.combined(fields)
        except ValueError as exc:
            out.append({**row, "not_combined": str(exc)})
            continue
        wall = c["wall"]
        low, high = c["adjoint_range"] or (None, None)
        row.update({
            "conditions": conditions[0], "rounds": c["rounds"],
            "sharded_s": wall["seconds"], "sharded_ci_low_s": wall["ci_low"],
            "sharded_ci_high_s": wall["ci_high"], "sharded_core_s": c["core_seconds"],
            "speedup_vs_one_core": one / wall["seconds"] if one and wall["seconds"] else None,
            "adjoint_s": c["adjoint"], "adjoint_min_s": low, "adjoint_max_s": high,
            "adjoint_core_s": c["adjoint_core_seconds"], "adjoint_groups": c["adjoint_groups"],
            "sharded_over_adjoint": (wall["seconds"] / c["adjoint"]
                                     if wall["seconds"] and c["adjoint"] else None),
            "agreement": c["agreement"], "agreement_groups": c["agreement_groups"],
            "parallel_cores": cores * conditions[0],
            "parallel_sharded_s": c["parallel"]["wall"]["seconds"],
            "parallel_adjoint_cores": conditions[0],
            "parallel_adjoint_s": c["parallel"]["adjoint"],
            **_slow_nodes([g for g, _, _ in mine], fields),
        })
        out.append(row)
    return out


def tables(entries: list[dict[str, Any]], records: dict[str, dict[str, Any]]
           ) -> dict[str, tuple[list[str], list[dict[str, Any]]]]:
    cost = cost_rows(entries, records)
    return {COST_CSV: (COST_COLUMNS, cost),
            CORES_CSV: (CORES_COLUMNS, cores_rows(entries, records, cost))}


# --------------------------------------------------------------------------- #
# README
# --------------------------------------------------------------------------- #
def _n(value: Any) -> str:
    """A count, with thousands separators."""
    x = _number(value)
    return "" if x is None else f"{round(x):,}"


def _s(value: Any) -> str:
    """Seconds to four significant figures, with thousands separators from 1,000."""
    x = _number(value)
    if x is None:
        return ""
    if x >= 1000:
        return f"{round(x):,}"
    return summary._sig(x, 4)


def _ratio(value: Any) -> str:
    x = _number(value)
    if x is None:
        return ""
    return f"{round(x):,}" if x >= 100 else f"{x:.3g}"


def _e(value: Any) -> str:
    x = _number(value)
    return "" if x is None else f"{x:.1e}"


def _power(value: Any) -> str:
    """A time like 1e8 as 10<sup>8</sup>, where it is a power of ten."""
    x = float(value)
    k = math.log10(x)
    if abs(k - round(k)) < 1e-9:
        return f"10<sup>{round(k)}</sup>"
    return f"{x:g}"


def _cite(problem: dict[str, Any]) -> str:
    """``Fröhlich et al. (2018)``, from the first publication's citation."""
    for pub in problem.get("publications") or ():
        citation = str((pub or {}).get("citation") or "")
        m = summary._CITATION.match(citation)
        if m:
            many = citation.count(",") > 1 or " et al" in citation
            return f"{m.group(1)}{' et al.' if many else ''} ({m.group(2)})"
    return problem.get("title") or problem.get("id") or ""


def _doi(problem: dict[str, Any]) -> str:
    for pub in problem.get("publications") or ():
        if (pub or {}).get("doi"):
            return f"https://doi.org/{pub['doi']}"
    return ""


def _crossover(rows: list[dict[str, str]], other: str) -> dict[str, Any] | None:
    """Where AMICI's adjoint was faster than ``other``, from the points that passed and
    timed both: ``case`` is "none", "all", "from" (faster at every point from some point
    on, with the N_p interpolated by ``sens_np.crossover``) or "some" (faster at the
    points in ``faster`` only). None without such a point."""
    points = []
    for n_p in sorted({int(r["n_p"]) for r in rows}):
        a = _bngsim_seconds_str(rows, n_p, "amici_adjoint")
        b = _bngsim_seconds_str(rows, n_p, other)
        if a and b and a > 0 and b > 0:
            points.append((n_p, a, b))
    if not points:
        return None
    faster = [n for n, a, b in points if a < b]
    out = {"faster": faster, "points": [n for n, _, _ in points], "last": points[-1][0],
           "n_p": None}
    if not faster:
        return {**out, "case": "none"}
    if len(faster) == len(points):
        return {**out, "case": "all"}
    if faster == [n for n, _, _ in points[-len(faster):]]:
        c = sens_np.crossover(points)
        return {**out, "case": "from", "n_p": c["n_p"], "between": c["between"]}
    return {**out, "case": "some"}


def _one_point_sentence(cases: dict[str, dict[str, Any]]) -> str:
    """Whether AMICI's adjoint was faster than each forward method, at the one N_p that
    both were timed at."""
    n_p = next(iter(cases.values()))["last"]
    faster = [IN_SENTENCE[row] for row, c in cases.items() if c["faster"]]
    slower = [IN_SENTENCE[row] for row, c in cases.items() if not c["faster"]]
    out = f"At N<sub>p</sub> = {_n(n_p)}, AMICI's adjoint method was "
    if faster:
        out += "faster than " + summary._join(faster)
        if slower:
            out += ", and not faster than " + summary._join(slower)
    else:
        out += "not faster than " + summary._join(slower)
    return out + "."


def _crossover_sentences(rows: list[dict[str, str]]) -> list[str]:
    """When AMICI's adjoint became faster than BNGsim's forward method and than its own,
    in as few sentences as the cases allow."""
    found, other_cases = [], []
    cases = {row: _crossover(rows, row) for row in ("bngsim_gradient", "amici_gradient")}
    cases = {row: c for row, c in cases.items() if c is not None}
    if cases and all(len(c["points"]) == 1 for c in cases.values()) \
            and len({c["last"] for c in cases.values()}) == 1:
        return [_one_point_sentence(cases)]
    for row, c in cases.items():
        name = IN_SENTENCE[row]
        if c["case"] == "from":
            found.append((name, c))
        elif c["case"] == "all":
            other_cases.append(f"AMICI's adjoint method was faster than {name} at every "
                               "number of parameters we measured.")
        elif c["case"] == "some":
            at = summary._join([_n(n) for n in c["faster"]])
            other_cases.append(f"AMICI's adjoint method was faster than {name} at "
                               f"N<sub>p</sub> = {at}, but not at the other numbers of "
                               "parameters we measured.")
        else:
            other_cases.append(f"AMICI's adjoint method was not faster than {name} at any "
                               f"number of parameters we measured (up to {_n(c['last'])}).")
    out = []
    if found:
        clauses = [f"faster than {name} from about N<sub>p</sub> = {_n(c['n_p'])} on"
                   for name, c in found]
        spans = [f"{_n(c['between'][0])} and {_n(c['between'][1])}" for _, c in found]
        if len(set(spans)) == 1:
            how = (f"We interpolated {'this value' if len(found) == 1 else 'these values'} "
                   f"between the measured points {spans[0]} on logarithmic scales.")
        else:
            how = ("We interpolated these values on logarithmic scales, between the "
                   f"measured points {spans[0]} for the first and between {spans[1]} for "
                   "the second.")
        out.append("AMICI's adjoint method was " + ", and ".join(clauses) + ". " + how)
    return out + other_cases


def _bngsim_seconds_str(rows: list[dict[str, str]], n_p: int, row: str) -> float | None:
    for r in rows:
        if int(r["n_p"]) == n_p and r["row"] == row and r["outcome"] == "PASS":
            return _number(r["seconds"])
    return None


def _cost_section(m: dict[str, Any], rows: list[dict[str, str]]) -> list[str]:
    proto = m.get("protocol") or {}
    timing = proto.get("timing") or {}
    limit = proto.get("rounds_max_n_p")
    points = sorted({int(r["n_p"]) for r in rows})
    once = sorted({int(r["n_p"]) for r in rows if r["timing"] == "once"})
    rounds = sorted({int(float(r["rounds"])) for r in rows
                     if r["timing"] == "rounds" and _number(r["rounds"]) is not None})
    passed = [r for r in rows if r["outcome"] == "PASS"]
    conditions = next((int(float(r["conditions"])) for r in passed if r["conditions"]), None)
    of = next((int(float(r["of_conditions"])) for r in passed if r["of_conditions"]), None)

    how = ["We timed BNGsim's forward method in two variants, which differ in how the "
           "solver corrects the sensitivities at each step (staggered and simultaneous), "
           "and AMICI's forward and adjoint methods. Each time includes computing the "
           "objective function and its gradient from the solution."]
    if rounds:
        span = (f"{rounds[0]}" if len(rounds) == 1 else f"{rounds[0]} to {rounds[-1]}")
        how.append(f"Up to {_n(limit)} parameters, each time is the sum over the "
                   "conditions of the median of the condition's times in "
                   f"{span} rounds of measurement, which followed "
                   f"{_n(timing.get('warmup_rounds'))} warm-up round"
                   f"{'' if timing.get('warmup_rounds') == 1 else 's'}.")
    if once:
        how.append(f"Above {_n(limit)} parameters, one round takes many hours, so each "
                   "condition was run once by each method, and these times have no "
                   "interval.")
    left = sorted(sens_np.n_p_of(e["setting"]) for e in m.get("left_out") or []
                  if sens_np.is_sweep_setting(e.get("setting")))
    if left:
        how.append("This snapshot leaves out the study's "
                   + ("point" if len(left) == 1 else "points") + " at N<sub>p</sub> = "
                   + summary._join([_n(n) for n in left])
                   + " ([manifest.json](manifest.json) says why).")
    heading = ("## Cost against the number of parameters" if len(points) > 1
               else "## Cost of the gradient")
    lines = ["", heading, "", " ".join(how), ""]
    finding = _crossover_sentences(rows)
    agree = [_number(r["agreement"]) for r in passed if _number(r["agreement"]) is not None]
    if agree:
        finding.append(
            "We compared each gradient with that of BNGsim's forward method (staggered). "
            "The largest difference, taken with respect to the logarithms of the "
            "parameters and divided by the gradient's largest component, was "
            f"{_e(max(agree))}.")
    if conditions and of:
        finding.append(f"For all {_n(of)} conditions of the problem, each time would be "
                       f"about {_ratio(of / conditions)} times as large. We derived these "
                       f"times (the column whole_problem_s of [{COST_CSV}]({COST_CSV})) and "
                       "did not measure them.")
    lines += [" ".join(finding), ""]
    if _cost_figure(rows):
        lines += [f"![{COST_TITLE}]({COST_FIGURE})", ""]
    lines += [f"Table 1. Seconds to compute the gradient over the {_n(conditions)} "
              "conditions. The largest difference is that of the other gradients from "
              "the gradient of BNGsim's forward method (staggered), as above. Rounds is "
              "the number of rounds of measurement."
              + (f" [{COST_CSV}]({COST_CSV}) gives each time's 95% confidence interval."
                 if rounds else ""), ""]
    table = []
    notes = []
    for n_p in points:
        mine = {r["row"]: r for r in rows if int(r["n_p"]) == n_p}
        first = next(iter(mine.values()))
        if first["outcome"] != "PASS":
            notes.append(f"The point N<sub>p</sub> = {_n(n_p)} had the outcome "
                         f"{first['outcome']}"
                         + (f": {summary.one_line(first['error'])}." if first["error"]
                            else "."))
        cells = []
        for name in sens_np.ROWS:
            r = mine.get(name) or {}
            cells.append(_s(r.get("seconds")) if first["outcome"] == "PASS" else "")
            if first["outcome"] == "PASS" and r.get("error"):
                notes.append(f"At N<sub>p</sub> = {_n(n_p)}, {IN_SENTENCE[name]} did not "
                             f"run: {summary.one_line(r['error'])}.")
        worst = [_number(r.get("agreement")) for r in mine.values()
                 if _number(r.get("agreement")) is not None]
        table.append([_n(n_p), *cells, _e(max(worst)) if worst else "",
                      "1" if first["timing"] == "once" else
                      summary._cell(first["rounds"] or "")])
    lines += summary._table(["N<sub>p</sub>", *(f"{ROW_NAMES[r]} (s)" for r in sens_np.ROWS),
                             "largest difference", "rounds"], "rrrrrrr", table)
    if notes:
        lines += ["", " ".join(notes)]
    return lines


def _once_note(cost: list[dict[str, str]], n_ps: list[int]) -> str:
    """Where the 1-core time comes from one run of each condition, while the times on
    more cores are medians of rounds: say so, since the speedup compares the two."""
    once = [n for n in n_ps if any(int(r["n_p"]) == n and r["timing"] == "once"
                                   for r in cost)]
    if not once:
        return ""
    at = ("" if once == n_ps else
          f"At N<sub>p</sub> = {summary._join([_n(n) for n in once])}, ")
    return (f". {at}{'t' if at else 'T'}hat time is from one run of each condition, "
            "while the times on more cores are medians of rounds, so the speedup over 1 "
            "core compares one run with medians")


def _cores_section(m: dict[str, Any], rows: list[dict[str, str]],
                   cost: list[dict[str, str]]) -> list[str]:
    if not rows:
        return []
    shard = (m.get("protocol") or {}).get("shard") or {}
    n_ps = sorted({int(r["n_p"]) for r in rows})
    cores = sorted({int(r["cores"]) for r in rows})
    lines = ["", "## Splitting the parameters over many cores", "",
             "BNGsim can also split the parameters into groups, which we call shards, "
             "and compute each shard's part of the gradient on a core of its own. At "
             + " and ".join(f"N<sub>p</sub> = {_n(n)}" for n in n_ps)
             + f", we split the parameters over {_n(cores[0])} to {_n(cores[-1])} cores, "
             f"one shard per core and at most {_n(shard.get('node_cpus'))} shards on one "
             "computer (a node of a cluster). Each node's shards ran as a job of their "
             "own, so a time on several nodes is the slowest node's, taken condition by "
             "condition in each round. The time on 1 core is that of BNGsim's forward "
             "method (staggered) in Table 1"
             + _once_note(cost, n_ps) + ". AMICI's adjoint method was not split: it gets "
             "the whole gradient from one backward solution of each condition, which "
             "splitting the parameters would not shorten. Each job timed it on one core, "
             "as a reference, and Table 2 gives the median of these times.", ""]
    # The findings are for the largest N_p, as in the figure.
    done = [r for r in rows if int(r["n_p"]) == n_ps[-1] and not r["not_combined"]
            and _number(r["sharded_s"]) is not None]
    finding = [f"At N<sub>p</sub> = {_n(n_ps[-1])}:"] if len(n_ps) > 1 and done else []
    if done:
        top = max(done, key=lambda r: int(r["cores"]))
        ratio = _number(top["sharded_over_adjoint"])
        versus = ("" if ratio is None else
                  f"{_ratio(1 / ratio)} times as fast as" if ratio < 1 else
                  f"{_ratio(ratio)} times as long as")
        parts = []
        if _number(top["speedup_vs_one_core"]):
            parts.append(f"{_ratio(top['speedup_vs_one_core'])} times as fast as on 1 core")
        if versus:
            parts.append(f"{versus} AMICI's adjoint method ({_s(top['adjoint_s'])} s)")
        finding.append(f"On {_n(top['cores'])} cores, BNGsim took {_s(top['sharded_s'])} s"
                       + (", " + summary._join(parts) if parts else "") + ".")
        faster = [int(r["cores"]) for r in done
                  if (_number(r["sharded_over_adjoint"]) or math.inf) < 1]
        counted = [int(r["cores"]) for r in done]
        if faster and all(c in faster for c in counted if c >= faster[0]):
            finding.append(f"BNGsim was faster than AMICI's adjoint method from "
                           f"{_n(faster[0])} cores on.")
        elif faster:
            finding.append("BNGsim was faster than AMICI's adjoint method on "
                           + summary._join([_n(c) for c in faster]) + " cores.")
        else:
            finding.append("BNGsim was not faster than AMICI's adjoint method on any "
                           "number of cores we measured.")
        core_s = [_number(r["sharded_core_s"]) for r in done
                  if _number(r["sharded_core_s"]) is not None]
        one = _number(top["one_core_s"])
        if core_s:
            finding.append(f"The CPU time summed over the cores was between "
                           f"{_s(min(core_s))} and {_s(max(core_s))} core-seconds"
                           + (f", against {_s(one)} seconds on 1 core." if one else "."))
        if _number(top["parallel_sharded_s"]) is not None:
            finding.append(
                f"If the {_n(top['conditions'])} conditions were also run at the same "
                f"time, {_n(top['parallel_cores'])} cores would take about "
                f"{_s(top['parallel_sharded_s'])} s, against "
                f"{_s(top['parallel_adjoint_s'])} s for AMICI's adjoint method on "
                f"{_n(top['parallel_adjoint_cores'])} cores. We derived these two times "
                "from the same measurements and did not run them that way.")
    lines += [" ".join(finding), "", f"![{CORES_TITLE}]({CORES_FIGURE})", "",
              "Table 2. Seconds to compute the gradient over the conditions, with BNGsim's "
              "parameters split over many cores. The ratio is BNGsim's time over AMICI's "
              "(below 1, BNGsim was faster). The largest difference is that of BNGsim's "
              "gradient from AMICI's adjoint gradient, as in Table 1. "
              f"[{CORES_CSV}]({CORES_CSV}) gives the 95% confidence intervals and the "
              "range of AMICI's times.", ""]
    table = []
    notes = []
    for n_p in n_ps:
        one = _bngsim_seconds_str(cost, n_p, sens_np.REFERENCE_ROW)
        adj = _bngsim_seconds_str(cost, n_p, "amici_adjoint")
        if one is not None:
            table.append(["1", "1", _n(n_p), _s(one), "", _s(adj),
                          _ratio(one / adj) if adj else "", "", ""])
        for r in (r for r in rows if int(r["n_p"]) == n_p):
            per = (_n(r["parameters_min"]) if r["parameters_min"] == r["parameters_max"]
                   else f"{_n(r['parameters_min'])}–{_n(r['parameters_max'])}")
            if r["not_combined"]:
                notes.append(f"On {_n(r['cores'])} cores, the groups could not be "
                             f"combined: {r['not_combined']}.")
                table.append([_n(r["cores"]), _n(r["groups"]), per, *[""] * 6])
                continue
            table.append([_n(r["cores"]), _n(r["groups"]), per, _s(r["sharded_s"]),
                          f"{_ratio(r['speedup_vs_one_core'])}×"
                          if _number(r["speedup_vs_one_core"]) else "",
                          _s(r["adjoint_s"]), _ratio(r["sharded_over_adjoint"]),
                          _n(r["sharded_core_s"]), _e(r["agreement"])])
            groups = int(float(r["groups"]))
            notes += _slow_note(r, groups)
            for key, what in (("adjoint_groups", "AMICI's time"),
                              ("agreement_groups", "the largest difference")):
                have = _number(r[key])
                if have is not None and int(have) < groups:
                    notes.append(f"On {_n(r['cores'])} cores, {what} covers "
                                 f"{int(have)} of the {groups} nodes, because AMICI's "
                                 "adjoint method failed on the others.")
    lines += summary._table(
        ["cores", "nodes", "parameters per shard", "BNGsim (s)", "speedup over 1 core",
         "AMICI, adjoint (s)", "ratio", "CPU time (core-s)", "largest difference"],
        "rrrrrrrrr", table)
    if notes:
        lines += ["", " ".join(notes)]
    lines += _cpus_note(m)
    return lines


def _slow_note(r: dict[str, str], groups: int) -> list[str]:
    """What the page says under Table 2 of a core count with slow nodes: which they were,
    and the time of the others. These numbers do not say whether a node or its parameters
    made the time long, so the page says only that the node took longer."""
    slow = r["slow_groups"].split()
    if not slow:
        return []
    one = len(slow) == 1
    others_s, one_core = _number(r["others_s"]), _number(r["one_core_s"])
    return [f"On {_n(r['cores'])} cores, {'one' if one else len(slow)} of the {groups} "
            f"nodes ({'group' if one else 'groups'} {_and(slow)}) took more than "
            f"{SLOW_NODE:g} times as long as the median node, which makes that time high. "
            f"The other nodes took {_s(r['others_min_s'])} to {_s(r['others_max_s'])} s "
            f"each, and {_s(others_s)} s combined in the same way"
            + (f" ({_ratio(one_core / others_s)}× over 1 core)."
               if one_core and others_s else ".")]


def _cpus_note(m: dict[str, Any]) -> list[str]:
    """What ``usable_cpus`` counts in records made before the worker recorded the
    CPUs from before its pin, which give 1: said whenever a host the manifest lists
    gives 1, so a snapshot that mixes them with later records still says it."""
    hosts = [h for h in m.get("hosts") or [] if isinstance(h, dict)]
    if not any(h.get("usable_cpus") == 1 for h in hosts):
        return []
    return ["", "A record that gives `environment.host.usable_cpus` as 1 may have been made "
            "before the harness read it ahead of the pin: there it was read after the "
            "job's worker had pinned itself to one CPU (`pinned_cpu`), so it counts that "
            "CPU, not the CPUs the job could use. A sharded job's shards ran "
            "on the node's other CPUs, and `measurements.sweep.shards.cpus_available` in "
            "its record gives how many they had."]


def readme(m: dict[str, Any], tables: dict[str, list[dict[str, str]]]) -> str:
    """The study's page, from its manifest and its tables (as their CSVs hold them)."""
    problem = m.get("problem") or {}
    proto = m.get("protocol") or {}
    course = proto.get("course") or {}
    times = course.get("times") or {}
    objective = proto.get("objective") or {}
    cost = tables.get(COST_CSV) or []
    cores = tables.get(CORES_CSV) or []
    size = problem.get("size") or {}
    cite, doi = _cite(problem), _doi(problem)
    b = m.get("bngsim") or {}
    amici = ", ".join(str(v) for v in (m.get("engines") or {}).get("amici") or [])
    points = sorted({int(r["n_p"]) for r in cost})
    passed = [r for r in cost if r["outcome"] == "PASS"]
    conditions = next((int(float(r["conditions"])) for r in passed if r["conditions"]), None)
    of = next((int(float(r["of_conditions"])) for r in passed if r["of_conditions"]), None)

    model = ("the model of " + (f"[{cite}]({doi})" if doi else cite)
             + (f", which has {_n(size['species'])} species and {_n(size['reactions'])} "
                "reactions" if size.get("species") and size.get("reactions") else ""))
    what = ("how the cost of computing a gradient grows with the number of parameters, "
            "N<sub>p</sub>," if len(points) > 1 else
            "the cost of computing a gradient with respect to "
            f"N<sub>p</sub> = {_n(points[0]) if points else ''} parameters")
    intro = (
        f"We measured {what} in a large model: {model}. A gradient is the vector "
        "of derivatives of an objective function with respect to the parameters, and a "
        "fit of a model to data computes one at every step. BNGsim computes a gradient "
        "by the forward method, which solves an extra set of equations for each "
        "parameter, so its cost grows with N<sub>p</sub>. AMICI can also use the "
        "adjoint method, which solves one extra set of equations backward in time, "
        "whatever N<sub>p</sub> is.")
    setup = (
        "The objective function is a log-likelihood of synthetic data for the model's "
        f"observables. At {_n(conditions)} of the problem's {_n(of)} experimental "
        "conditions, chosen at random with a fixed seed, we integrated the model from "
        f"time 0 and compared its observables at {_n(proto.get('output_times'))} times "
        f"from {_power(times.get('first'))} to {_power(times.get('last'))}, spaced evenly "
        "on a logarithmic scale, with data set to "
        f"{objective.get('data_factor'):g} times BNGsim's own values. The noise scale is "
        f"{objective.get('sigma_fraction_of_peak', 0) * 100:g}% of each observable's "
        "largest value. " + _parameters_sentence(points, proto.get("sensitivity_set")))
    corr = next((j for j in m.get("jobs") or [] if j.get("kind") == CORRECTNESS), None)
    measured = (
        f"We measured these results with bngsim {b.get('version')} (build "
        f"`{str(b.get('build_commit'))[:12]}`)"
        + (f" and AMICI {amici}" if amici else "")
        + (f" on one type of computer ({_node(m.get('node_type'))})"
           if m.get("node_type") else "")
        + f", and we published them on {(m.get('published') or '')[:10]}.")
    if corr:
        measured += (
            " The problem's correctness test, which checks BNGsim's steady-state "
            "sensitivities against AMICI and finite differences, had the outcome "
            f"{corr.get('outcome')} ([its record]({corr.get('file')})). It does not "
            "cover the sensitivities over a time course that we timed here, so below we "
            "compare each gradient with that of BNGsim's forward method.")
    lines = [f"# {TITLE}", "", intro, "", setup, "", measured]
    lines += _cost_section(m, cost)
    lines += _cores_section(m, cores, cost)
    lines += ["", "## Files", "",
              f"The tables are in [{COST_CSV}]({COST_CSV}) and [{CORES_CSV}]({CORES_CSV}), "
              "and every job's full record, without the names of the computers it ran on, "
              "is in [jobs/](jobs/). [manifest.json](manifest.json) names the builds, the "
              "protocol and the jobs, with each record's SHA-256 checksum. "
              "[docs/showcases.md](../../../../docs/showcases.md) describes the showcases "
              "and how to run them."]
    lines += _environment_lines(m)
    return "\n".join(lines) + "\n"


_WORDS = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight",
          9: "nine"}


def _and(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def _environment_lines(m: dict[str, Any]) -> list[str]:
    """Which commits of this repository the records were made at, each with its
    pixi.lock as the environment (the manifest's ``harness.sources``)."""
    sources = (m.get("harness") or {}).get("sources") or []
    if not sources:
        return []

    def made(source: dict[str, Any]) -> str:
        kinds = source.get("kinds") or {}
        total = sum(kinds.values())
        return (_and([f"{_n(n)} {kind}" for kind, n in kinds.items()])
                + (" record" if total == 1 else " records"))

    if len(sources) == 1:
        c = str(sources[0]["commit"])[:12]
        text = (f"We made the records with this repository at commit `{c}` "
                f"({made(sources[0])}). Its `pixi.lock` is the environment they were run "
                f"in: `git checkout {c}` and `pixi install` rebuild it.")
    else:
        n = len(sources)
        listed = _and([f"`{str(s['commit'])[:12]}` ({made(s)})" for s in sources])
        text = (f"We made the records with this repository at {_WORDS.get(n, _n(n))} "
                f"commits: {listed}. Each commit's `pixi.lock` is the environment its "
                "records were run in: `git checkout` the commit and `pixi install` "
                "rebuild it.")
    return ["", text]


def _parameters_sentence(points: list[int], of: Any) -> str:
    """Which parameters the gradients are taken with respect to."""
    estimated = f"{_n(of)} parameters of the model that the problem estimates"
    if len(points) > 1:
        return (f"We computed the gradient with respect to N<sub>p</sub> of the {estimated}, "
                f"for N<sub>p</sub> from {_n(points[0])} to {_n(points[-1])}. Each set of "
                "parameters includes the smaller ones, and the other parameters stay at "
                "their nominal values.")
    if points and of is not None and points[0] == int(of):
        return f"We computed the gradient with respect to all {estimated}."
    return (f"We computed the gradient with respect to "
            f"{_n(points[0]) if points else ''} of the {estimated}, and the other "
            "parameters stay at their nominal values.")


def _node(text: str | None) -> str:
    return (text or "").replace(" | ", ", ")


def _label(m: dict[str, Any]) -> str:
    b = m.get("bngsim") or {}
    return (f"bngsim {b.get('version')} ({str(b.get('build_commit'))[:12]}), "
            f"{_node(m.get('node_type')) or 'no timing node'}")


def _cost_figure(cost: list[dict[str, str]]) -> bool:
    """Whether the cost table has the two points or more that its figure needs."""
    return len({int(r["n_p"]) for r in cost}) > 1


def figures(m: dict[str, Any], tables: dict[str, list[dict[str, str]]]) -> dict[str, str]:
    cost = tables.get(COST_CSV) or []
    out = ({COST_FIGURE: plots.gradient_cost_figure(cost, ROW_NAMES, label=_label(m))}
           if _cost_figure(cost) else {})
    if tables.get(CORES_CSV):
        out[CORES_FIGURE] = plots.cores_figure(tables[CORES_CSV], label=_label(m))
    return out


STUDY = Study(name=NAME, title=TITLE, applies=applies, jobs=study_jobs, protocol=protocol,
              tables=tables, readme=readme, figures=figures, optional=optional)
