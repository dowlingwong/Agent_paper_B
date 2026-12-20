"""§4F owned-resource diagnostic, continuous occupancy monitor and foreign-occupancy rule
(compute/20261219-75 add. 115/116; Science ruling 20261220-4f-proof-2b-cotenant items 2-4). INACTIVE.

Nothing here is wired into the launcher, the binder, either containment path or the proof verdict.
Science items 2 and 3 forbid that: the diagnostic never turns a whole-card failure into a pass,
and the monitor never helps a path obtain a pass. This module therefore imports no containment code
and keeps its own read-only ``/proc`` readers. Wiring waits for the owner's isolation decision and
Local's review.

Attribution, per pid listed on the bound UUID by ``nvidia-smi --query-compute-apps``:

* ``own``: real and effective uid equal ours **and** the pid's cgroup v2 path is under one of our
  bound roots (lane scope, launcher scope), with a stable start identity across the read. A recorded
  start identity that does not match (pid reuse) is ``unknown``.
* ``foreign``: ``/proc/<pid>/status`` shows a real uid other than ours (positive evidence; observed
  readable on Ada 20 Dec 13:09Z: ``/proc`` is mounted without ``hidepid``).
* ``unknown``: anything else: pid absent from ``/proc`` (exited, other PID namespace, ``hidepid``),
  any unreadable or unstable field, our uid outside our bound roots (an escaped process of ours or
  another job of the same account cannot be told apart), memory reported as ``[N/A]``.

Unknown occupancy fails closed: it counts against "own resources released" and as unresolved
occupancy for the rule. Card memory above the idle baseline that no listed pid accounts for is
``unattributed`` and also fails closed beyond a fixed tolerance.

Privacy: foreign pids, uids, names, command lines and cgroup paths are never stored or returned;
only counts and memory sums. Our own pids are recorded.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable

SCHEMA_DIAG = "b4f_owned_resource_diagnostic/v1"
SCHEMA_MON = "b4f_occupancy_monitor/v1"
SCHEMA_RULE = "b4f_foreign_occupancy_rule/v1"
OWN, FOREIGN, UNKNOWN = "own", "foreign", "unknown"
MAX_CADENCE_S = 1.0                 # Science item 3: <= 1 s
GAP_SLACK_S = 0.5                   # gap when successive good samples are > cadence + slack apart
UNATTRIBUTED_TOLERANCE_MIB = 16     # candidate; card memory not explained by listed pids
_UUID = re.compile(r"GPU-[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
APPS_QUERY = ("nvidia-smi", "--query-compute-apps=gpu_uuid,pid,used_memory", "--format=csv,noheader,nounits")
# No process_name field is ever queried: foreign command names must not reach memory or disk.
_NA = ("[N/A]", "N/A", "[Not Supported]", "[Insufficient Permissions]")


class OccupancyError(ValueError):
    pass


# ------------------------------------------------------------------ parsing (nvidia-smi CSV, no names)

def parse_apps(text: str) -> list[tuple[str, int, int | None]]:
    """(uuid, pid, used MiB or None for [N/A]) rows of the compute-apps CSV; refuse on anything else."""
    rows = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s == "No running processes found":
            continue
        parts = [p.strip() for p in s.split(",")]
        if len(parts) != 3 or not _UUID.fullmatch(parts[0]) or not parts[1].isdigit():
            raise OccupancyError(f"compute-apps row malformed: {s!r}")
        if parts[2].isdigit():
            used = int(parts[2])
        elif parts[2] in _NA:
            used = None
        else:
            raise OccupancyError(f"compute-apps memory malformed: {s!r}")
        rows.append((parts[0], int(parts[1]), used))
    return rows


def parse_gpu(text: str, uuid: str) -> dict:
    """The bound card's row of ``--query-gpu=uuid,memory.used,utilization.gpu`` (csv, noheader, nounits)."""
    found = None
    for line in text.splitlines():
        if not line.strip():
            continue
        parts = [p.strip() for p in line.split(",")]
        if len(parts) != 3:
            raise OccupancyError(f"gpu row malformed: {line!r}")
        if parts[0] == uuid:
            if found is not None or not parts[1].isdigit() or not parts[2].isdigit():
                raise OccupancyError(f"gpu row for the bound card malformed or repeated: {line!r}")
            found = {"used_mib": int(parts[1]), "utilization": int(parts[2])}
    if found is None:
        raise OccupancyError("bound card not listed")
    return found


# ------------------------------------------------------------------ ownership (read-only /proc)

@dataclass(frozen=True)
class Owned:
    """What we own: our uid, the cgroup v2 roots bound for the lane, recorded start identities."""
    uid: int
    roots: tuple[str, ...]                                  # cgroup v2 paths as in /proc/<pid>/cgroup "0::"
    starts: dict = field(default_factory=dict)              # pid -> recorded start identity ("proc:<ticks>")

    def __post_init__(self):
        if type(self.uid) is not int or self.uid < 0:
            raise OccupancyError("owned uid must be a non-negative int")
        if not self.roots or any(type(r) is not str or not r.startswith("/") or r != r.rstrip("/")
                                 or r.count("/") < 4 or not r.endswith(".scope") for r in self.roots):
            raise OccupancyError("owned roots must be specific absolute .scope cgroup paths (depth >= 4)")


def _read(proc: Path, pid: int, name: str) -> str | None:
    try:
        return (proc / str(pid) / name).read_text(errors="replace")
    except OSError:
        return None


def _start(proc: Path, pid: int) -> str | None:
    raw = _read(proc, pid, "stat")
    if raw is None or ")" not in raw:
        return None
    f = raw[raw.rindex(")") + 2:].split()
    return ("proc:" + f[19]) if len(f) > 19 and f[19].isdigit() else None


def _uids(proc: Path, pid: int) -> tuple[int, int] | None:
    raw = _read(proc, pid, "status")
    if raw is None:
        return None
    for line in raw.splitlines():
        if line.startswith("Uid:"):
            f = line.split()[1:]
            if len(f) >= 2 and f[0].isdigit() and f[1].isdigit():
                return int(f[0]), int(f[1])
    return None


def _cgroup(proc: Path, pid: int) -> str | None:
    raw = _read(proc, pid, "cgroup")
    if raw is None:
        return None
    for line in raw.splitlines():
        if line.startswith("0::"):
            rel = line[3:].strip()
            return rel if rel.startswith("/") and not rel.endswith("(deleted)") else None
    return None


def _under(path: str, root: str) -> bool:
    root = root.rstrip("/")
    return path == root or path.startswith(root + "/")


def classify(pid: int, owned: Owned, *, proc: Path = Path("/proc")) -> str:
    """own / foreign / unknown for one pid (see the module docstring). Never signals or waits."""
    s1 = _start(proc, pid)
    if s1 is None:
        return UNKNOWN
    uids = _uids(proc, pid)
    cg = _cgroup(proc, pid)
    s2 = _start(proc, pid)
    if s2 != s1 or uids is None:
        return UNKNOWN
    rec = owned.starts.get(pid)
    if rec is not None and rec != s1:      # a recorded pid of ours now reused: never "foreign"
        return UNKNOWN
    if uids[0] != owned.uid:
        return FOREIGN
    if uids[1] != owned.uid or cg is None or not any(_under(cg, r) for r in owned.roots):
        return UNKNOWN
    return OWN


def attribute(uuid: str, apps: Iterable, card: dict, owned: Owned, *,
              idle_memory_mib: int, proc: Path = Path("/proc")) -> dict:
    """Counts and memory per class on the bound UUID. Only our own pids are returned."""
    if not _UUID.fullmatch(uuid):
        raise OccupancyError("bound uuid malformed")
    n = {OWN: 0, FOREIGN: 0, UNKNOWN: 0}
    mem = {OWN: 0, FOREIGN: 0, UNKNOWN: 0}
    own_pids: list[int] = []
    listed = 0
    seen: set[int] = set()
    for u, pid, used in apps:
        if u != uuid or pid in seen:
            continue
        seen.add(pid)
        c = classify(pid, owned, proc=proc)
        if used is None and c == OWN:      # our memory not observable: cannot reconcile it
            c = UNKNOWN
        n[c] += 1
        mem[c] += used or 0
        listed += used or 0
        if c == OWN:
            own_pids.append(pid)
    unattributed = max(0, max(0, card["used_mib"] - idle_memory_mib) - listed)
    return {"uuid": uuid, "processes": n, "memory_mib": mem, "own_pids": sorted(own_pids),
            "card_used_mib": card["used_mib"], "card_utilization": card["utilization"],
            "unattributed_mib": unattributed}


def diagnostic(uuid: str, apps, card: dict, owned: Owned, *, idle_memory_mib: int,
               whole_card: dict | None = None, proc: Path = Path("/proc"),
               tolerance_mib: int = UNATTRIBUTED_TOLERANCE_MIB) -> dict:
    """Science item 2: positive reconciliation of ownership on the bound UUID. DIAGNOSTIC ONLY.

    ``own_resources_released`` is true only with no own and no unknown process, no own memory and
    unattributed memory within tolerance. ``whole_card`` (the binding drain/idle row) is copied
    unchanged. There is no pass field; no verdict is read or altered."""
    a = attribute(uuid, apps, card, owned, idle_memory_mib=idle_memory_mib, proc=proc)
    unresolved = a["processes"][UNKNOWN] > 0 or a["unattributed_mib"] > tolerance_mib
    return {"schema": SCHEMA_DIAG, "diagnostic_only": True, "binding_whole_card": whole_card, **a,
            "ownership_reconciled": not unresolved,
            "own_resources_released": (not unresolved and a["processes"][OWN] == 0
                                       and a["memory_mib"][OWN] == 0),
            "foreign_present": a["processes"][FOREIGN] > 0, "tolerance_mib": tolerance_mib}


# ------------------------------------------------------------------ continuous monitor (item 3)

def nvidia_smi_sampler(uuid: str, *, timeout_s: float = 0.9, run=subprocess.run):
    """Two read-only nvidia-smi queries per tick; no process names; non-zero exit or timeout raises."""
    gpu_q = ("nvidia-smi", "--query-gpu=uuid,memory.used,utilization.gpu", "--format=csv,noheader,nounits",
             f"--id={uuid}")
    env = {"PATH": "/usr/bin:/bin", "LC_ALL": "C"}

    def sample():
        g = run(gpu_q, capture_output=True, text=True, timeout=timeout_s, env=env, check=True)
        a = run(APPS_QUERY, capture_output=True, text=True, timeout=timeout_s, env=env, check=True)
        return parse_gpu(g.stdout, uuid), parse_apps(a.stdout)
    return sample


class Monitor:
    """Samples the bound UUID at <= 1 s cadence until ``until``, appends one JSON line per tick to its
    own file and records every gap. Independent of both containment paths: it holds no lease, starts
    or stops nothing, and nothing in the proof or production verdict reads its file."""

    def __init__(self, uuid: str, owned: Owned, out: Path, *, sampler: Callable, idle_memory_mib: int,
                 cadence_s: float = 0.5, proc: Path = Path("/proc"), clock=time.time, sleep=time.sleep,
                 on_event: Callable[[dict], None] | None = None,
                 tolerance_mib: int = UNATTRIBUTED_TOLERANCE_MIB):
        if not 0 < cadence_s <= MAX_CADENCE_S:
            raise OccupancyError(f"cadence must be in (0, {MAX_CADENCE_S}] s")
        if not _UUID.fullmatch(uuid):
            raise OccupancyError("bound uuid malformed")
        self.uuid, self.owned, self.out = uuid, owned, Path(out)
        self.sampler, self.idle, self.cadence, self.tol = sampler, idle_memory_mib, cadence_s, tolerance_mib
        self.proc, self.clock, self.sleep, self.on_event = proc, clock, sleep, on_event
        self.gaps: list[dict] = []
        self.last_good: float | None = None
        self.ticks = 0

    def _write(self, rec: dict) -> None:
        fd = os.open(self.out, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        try:
            os.write(fd, (json.dumps(rec, sort_keys=True) + "\n").encode())
        finally:
            os.close(fd)

    def _gap(self, frm: float, to: float, reason: str) -> None:
        g = {"kind": "gap", "from": frm, "to": to, "seconds": round(to - frm, 3), "reason": reason}
        self.gaps.append(g)
        self._write(g)
        if self.on_event:
            self.on_event(g)

    def tick(self) -> dict:
        t0 = self.clock()
        try:
            card, apps = self.sampler()
            a = attribute(self.uuid, apps, card, self.owned, idle_memory_mib=self.idle, proc=self.proc)
            ok, why = True, None
        except Exception as exc:  # noqa: BLE001 - any sampler failure is a monitoring gap, never a pass
            a, ok, why = None, False, type(exc).__name__
        t1 = self.clock()
        if ok:
            if self.last_good is not None and t1 - self.last_good > self.cadence + GAP_SLACK_S:
                self._gap(self.last_good, t1, "late")
            self.last_good = t1
        rec = {"kind": "sample", "t0": t0, "t1": t1, "ok": ok, "error": why, "attribution": a}
        self._write(rec)
        self.ticks += 1
        if ok and self.on_event and (a["processes"][FOREIGN] or a["processes"][UNKNOWN]
                                     or a["unattributed_mib"] > self.tol):
            self.on_event({"kind": "occupancy", "t": t1, "foreign": a["processes"][FOREIGN],
                           "unknown": a["processes"][UNKNOWN], "unattributed_mib": a["unattributed_mib"]})
        return rec

    def run(self, until: float) -> dict:
        start = self.clock()
        self._write({"kind": "start", "schema": SCHEMA_MON, "uuid": self.uuid, "at": start,
                     "until": until, "cadence_s": self.cadence, "roots": list(self.owned.roots),
                     "tolerance_mib": self.tol})
        self.last_good = start
        while self.clock() < until:
            nxt = self.clock() + self.cadence
            self.tick()
            rest = nxt - self.clock()
            if rest > 0:
                self.sleep(rest)
        end = self.clock()
        if self.last_good is not None and end - self.last_good > self.cadence + GAP_SLACK_S:
            self._gap(self.last_good, end, "no good sample before end")
        summary = {"kind": "end", "at": end, "ticks": self.ticks, "gaps": len(self.gaps),
                   "gap_seconds": round(sum(g["seconds"] for g in self.gaps), 3)}
        self._write(summary)
        return summary


# ------------------------------------------------------------------ foreign-occupancy rule (item 4)

def read_log(path: Path) -> list[dict]:
    return [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]


def occupancy_rule(records: list[dict], interval: tuple[float, float], *,
                   tolerance_mib: int = UNATTRIBUTED_TOLERANCE_MIB) -> dict:
    """Decide one timing-relevant interval from a monitor log. Pure; it never signals anything.

    Invalid if the log does not cover the interval (start before it, end after it), a gap overlaps
    it, a sample in it failed, there is no sample in it, or a sample in it shows a foreign or unknown
    process or unattributed memory above tolerance. Invalid means: stop useful work, clean up only
    our own resources (bounded), keep the incident, record the comparison as missing under the
    prospectively fixed symmetric rule; no automatic replacement. Foreign work is never signalled
    or waited on."""
    a, b = interval
    if not a < b:
        raise OccupancyError("interval must be (start, end) with start < end")
    start = next((r for r in records if r.get("kind") == "start"), None)
    end = next((r for r in records if r.get("kind") == "end"), None)
    reasons = []
    if start is None or start["at"] > a:
        reasons.append("monitor did not cover the interval start")
    if end is None or end["at"] < b:
        reasons.append("monitor did not cover the interval end")
    gaps = [g for g in records if g.get("kind") == "gap" and g["from"] < b and g["to"] > a]
    if gaps:
        reasons.append(f"{len(gaps)} monitoring gap(s) overlap the interval")
    samples = [r for r in records if r.get("kind") == "sample" and r["t1"] >= a and r["t0"] <= b]
    failed = sum(1 for r in samples if not r["ok"])
    if failed:
        reasons.append(f"{failed} failed sample(s) in the interval")
    good = [r["attribution"] for r in samples if r["ok"]]
    foreign = sum(1 for x in good if x["processes"][FOREIGN])
    unknown = sum(1 for x in good if x["processes"][UNKNOWN] or x["unattributed_mib"] > tolerance_mib)
    if foreign:
        reasons.append(f"foreign occupancy in {foreign} sample(s)")
    if unknown:
        reasons.append(f"unresolved occupancy in {unknown} sample(s)")
    if not samples:
        reasons.append("no sample in the interval")
    invalid = bool(reasons)
    return {"schema": SCHEMA_RULE, "interval": [a, b], "timing_valid": not invalid,
            "stop_useful_work": invalid, "cleanup": "own resources only, bounded" if invalid else None,
            "signal_or_wait_on_foreign": False, "retain_incident": invalid,
            "missing_data_rule": "symmetric, prospectively fixed (Science)" if invalid else None,
            "automatic_replacement": False, "reasons": reasons,
            "samples": len(samples), "foreign_samples": foreign, "unresolved_samples": unknown}
