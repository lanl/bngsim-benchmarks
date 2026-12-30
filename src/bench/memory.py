"""Each job's peak memory, and how many jobs a node runs at once by memory as well as cores.

A worker records its job's peak memory beside its wall time: ``peak_rss_bytes``, the
largest resident set of the worker or of any process it waited for (``getrusage``), and
``memory.scratch_bytes``, what the job's scratch directory held when it ended (node
memory, where TMPDIR is a RAM file system).

The runner (``bench.runner``) starts a job beside others only when the peaks expected of
the jobs running and its own fit the node's memory budget (``MEMORY_FRACTION`` of the
node's memory), and the node has that much available now with ``FLOOR_FRACTION`` to
spare. A job's expected peak (``expected_peak``: its largest process's, and its scratch)
is what its own earlier record measured, or what ``--peaks`` gives (``bench submit``
writes it from the history the release driver reads), else ``DEFAULT_PEAK_BYTES``. A job that does not fit waits for running jobs to end; the jobs
behind it start where they leave it room, or where they end before it could start
anyway, so the jobs known to be heavy run with fewer neighbors.

A job broken by a node out of memory -- a worker that could not map a shared library or
import NumPy, one the kernel killed, or an engine that ran out of memory beside other
jobs -- is the harness's failure, not the model's (``harness_failure``). Its worker
writes no record (a part removes what it stored) and exits with ``HARNESS_EXIT``; the
runner runs it again once, alone, after the other jobs of its phase. What a job with no
other beside it records is its own, memory errors included.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from typing import Any

# A worker's exit status when its job met a harness failure (no record written).
HARNESS_EXIT = 75
# A job's expected peak when nothing measured it: well above a worker's own footprint.
DEFAULT_PEAK_BYTES = float(1 << 30)
# The share of the node's memory the expected peaks of the jobs running at once may
# take (resident sets count shared pages once per process, so a sum of them is high).
MEMORY_FRACTION = 0.8
# The share of the node's memory left available when a job starts beside others. The
# expected peaks are what a job's last run measured, and a job that grows past them
# takes the room from whatever starts next: in the 0.21.0 run 18 jobs met the node's
# limit at 12-14 GiB of 125 GiB still available, which a tenth let a new job start into
# (bench #279). A fifth leaves 25 GiB, which binds only while the node is filling up.
FLOOR_FRACTION = 0.2

# What a worker or an engine says when the node ran out of memory under it.
SIGNATURES = re.compile(
    r"failed to map segment from shared object|error while loading shared libraries|"
    r"Importing the numpy C-extensions failed|\bMemoryError\b|std::bad_alloc|"
    r"Cannot allocate memory|\[Errno 12\]|"
    # An engine's forked child the kernel killed (the harness stops one over its budget
    # itself, and says TIMEOUT): the out-of-memory killer.
    r"crashed: killed by signal 9\b")


def harness_failure(value: Any, *, limit: int = 20000) -> str | None:
    """The line of the first harness-failure signature (``SIGNATURES``) in ``value``: a
    worker's output, or a job's result body (its strings, breadth first, so an error
    beside large arrays is seen; at most ``limit`` values, and no list of numbers
    element by element); None when there is none."""
    from collections import deque

    queue = deque([value])
    seen = 0
    while queue and seen < limit:
        v = queue.popleft()
        seen += 1
        if isinstance(v, str):
            m = SIGNATURES.search(v)
            if m:
                start = v.rfind("\n", 0, m.start()) + 1
                end = v.find("\n", m.end())
                return v[start:end if end >= 0 else None].strip()[:300]
        elif isinstance(v, dict):
            queue.extend(v.values())
        elif isinstance(v, (list, tuple)):
            if v and isinstance(v[0], (int, float)) and not isinstance(v[0], bool):
                continue  # numbers: no message in them
            queue.extend(v)
    return None


def peak_rss() -> dict[str, int | None]:
    """This process's peak resident set and its largest waited-for child's, in bytes."""
    try:
        import resource
    except ImportError:  # pragma: no cover - not a POSIX system
        return {"self": None, "children": None}
    unit = 1 if sys.platform == "darwin" else 1024  # ru_maxrss: bytes on macOS, else KiB
    return {"self": int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) * unit,
            "children": int(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss) * unit}


def tree_bytes(path: Path | str) -> int:
    """The bytes the files under ``path`` occupy (their allocated blocks)."""
    total = 0
    for root, _, files in os.walk(path):
        for name in files:
            try:
                st = os.lstat(os.path.join(root, name))
            except OSError:
                continue
            total += getattr(st, "st_blocks", 0) * 512 or st.st_size
    return total


def job_memory(scratch_bytes: int | None = None) -> dict[str, Any]:
    """What a worker records of its job's memory: ``peak_rss_bytes``, the larger of its
    own peak resident set and its largest waited-for child's, and those two and what
    its scratch directory held at the end under ``memory``."""
    rss = peak_rss()
    peak = max([v for v in rss.values() if v is not None] or [0]) or None
    out: dict[str, Any] = {"peak_rss_bytes": peak,
                           "memory": {"rss_self_bytes": rss["self"],
                                      "rss_children_bytes": rss["children"]}}
    if scratch_bytes is not None:
        out["memory"]["scratch_bytes"] = int(scratch_bytes)
    return out


def _bytes(v: Any) -> float:
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0 else 0.0


# A run stopped before it finished its work measured only the part that ran, so its
# peak is a lower bound on the job's, not the job's. A sensitivity build killed by
# bngsim's 600 s compile wall recorded 1.4 GiB; left to finish, the same kind of build
# peaks at 17 GiB -- a factor of 12 -- and dozens of them were packed onto one node by
# that 1.4 GiB and ran it out of memory. Such a record is read as this many times what
# it measured, and never below the default (bench #279). The factor is the one ratio
# we have measured rather than a round guess; it costs node time only for the few
# records that were cut short, and the alternative cost is a node out of memory.
# A solve stopped by its budget is not such a record (``_SOLVING``).
TRUNCATED_FACTOR = 12.0

# The stages (``_common.run_isolated``) in which an engine is integrating or sampling,
# its model loaded and its code built. A budget that runs out there stopped a run that
# already held its memory: more time takes more steps, not more memory. BIOMD0000000496
# and 497, stopped in their first solve at 18-19 GiB, were planned at 272-480 GiB, more
# than a node has, so each ran with every other job held back (bench #316). In any other
# stage (a load, an import, code generation, a compile), and where the record does not
# say, the run may not have reached its peak.
_SOLVING = re.compile(
    r"\bstopped in: (?:first (?:\w+ )?(?:solve|evaluation)\b|solve\b|perturbed solves\b|"
    r"run_network solve\b|ensemble of\b|parameter set\b|steady state at\b)")

# What a record says about *its own* work being cut short. A reference engine's error
# copied into the record is not one of these: a timing job carries forward the
# references that timed out in its correctness job ("TIMEOUT in the correctness job,
# so not timed"), and a reference killed at the same budget next time measures the
# same peak again -- so a job that ran to completion must not be planned at
# ``TRUNCATED_FACTOR`` times what it really held.
_OWN_ERROR_KEYS = ("bngsim_error", "error")


def truncated(record: dict[str, Any]) -> bool:
    """Whether the run a record describes was stopped before it reached its peak: the
    node ran out of memory under it, or a budget ran out (its outcome, or a budget expiry
    in an error of its own) anywhere but in a solve (``_SOLVING``)."""
    from .capabilities._common import budget_expired

    if harness_failure(record) is not None:
        return True
    own = [record[k] for k in _OWN_ERROR_KEYS
           if isinstance(record.get(k), str) and budget_expired(record[k])]
    if str(record.get("outcome") or "") == "TIMEOUT" and not own:
        # Another engine of the job ran out of its budget, or the job out of its wall.
        own = [v for k, v in record.items() if k.endswith("_error") and isinstance(v, str)
               and budget_expired(v)] or [""]
    return any(not _SOLVING.search(e) for e in own)


def measured_peak(record: dict[str, Any] | None) -> float | None:
    """What the run a record describes held at once, as it measured it, or None: its
    largest process's peak (``peak_rss_bytes``) and its scratch. The worker's own peak and
    its largest child's are not added: they need not coincide, and a forked child's
    resident set counts what it inherited from the worker, so the sum came to 122 GiB for
    a job that held 71 (bench #316), and to the same 115 GiB twice for another (#282). A
    measurement, never read into: what a run that was cut short *would* have held is
    ``expected_peak``."""
    if not isinstance(record, dict) or not _bytes(record.get("peak_rss_bytes")):
        return None
    m = record.get("memory") if isinstance(record.get("memory"), dict) else {}
    return _bytes(record.get("peak_rss_bytes")) + _bytes(m.get("scratch_bytes"))


def expected_peak(record: dict[str, Any] | None) -> float | None:
    """The memory a job's record says it may hold at once, or None: what it measured
    (``measured_peak``), and where the run was cut short (``truncated``) that figure is
    a lower bound, so the job is expected at ``TRUNCATED_FACTOR`` times it, or the
    default where that is more."""
    peak = measured_peak(record)
    if peak is None:
        return None
    return max(TRUNCATED_FACTOR * peak, DEFAULT_PEAK_BYTES) \
        if truncated(record) else peak


def meminfo(path: str = "/proc/meminfo") -> dict[str, int]:
    """``MemTotal`` and ``MemAvailable`` in bytes, where the system has /proc/meminfo."""
    out: dict[str, int] = {}
    try:
        with open(path, encoding="ascii") as fh:
            for ln in fh:
                key, _, rest = ln.partition(":")
                if key in ("MemTotal", "MemAvailable"):
                    out[key] = int(rest.split()[0]) * 1024
    except (OSError, ValueError, IndexError):
        pass
    return out


def node_memory() -> float | None:
    """The memory this run may use: the node's, or Slurm's allocation when less."""
    total = meminfo().get("MemTotal")
    slurm = os.environ.get("SLURM_MEM_PER_NODE", "")
    if slurm.isdigit() and int(slurm) > 0:  # megabytes
        total = min(total or float("inf"), int(slurm) * 1024 * 1024)
    return float(total) if total else None


def available() -> float | None:
    v = meminfo().get("MemAvailable")
    return float(v) if v is not None else None


def read_peaks(path: Path | str) -> dict[str, float]:
    """A peaks file: a JSON object of job id to bytes, or to an object whose
    ``peak_bytes`` is that (an ``--estimates`` file)."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    out: dict[str, float] = {}
    if not isinstance(data, dict):
        raise ValueError(f"{path}: not an object of job id to bytes")
    for jid, v in data.items():
        b = v.get("peak_bytes") if isinstance(v, dict) else v
        if isinstance(b, (int, float)) and not isinstance(b, bool) and b > 0:
            out[jid] = float(b)
    return out


def gib(n: float | None) -> str:
    return "?" if n is None else f"{n / (1 << 30):.1f} GiB"
