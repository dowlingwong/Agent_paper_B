"""§4F owned-resource diagnostic, continuous occupancy monitor and foreign-occupancy rule
(compute/20261219-75 add. 115/116, fixes of Local -80 add. 41 F1-F4, M1, M2 in add. 119;
Science ruling 20261220-4f-proof-2b-cotenant items 2-4). INACTIVE.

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

Sample instant (Local F1): the sampler reads ``/proc/uptime`` immediately before the compute-apps
query. A listed pid whose ``/proc`` start tick is not strictly before that instant's tick may be a
reuse of the listed pid and is ``unknown``, never ``own`` or ``foreign``. Without a sample instant no
pid can be ``own`` or ``foreign``.

Unknown occupancy fails closed: it counts against "own resources released" and as unresolved
occupancy for the rule. Card memory above the idle baseline that no listed pid accounts for is
``unattributed`` and also fails closed beyond a tolerance (16 MiB is a candidate, not approved).

Clocks (Local F3): cadence, gaps, spans and rule intervals use the monitor host's
``CLOCK_MONOTONIC`` (``time.monotonic()``, system-wide on Linux); every record also carries the wall
clock. The rule treats a change of the wall - monotonic offset above the slack as a clock step.

Privacy: foreign pids, uids, names, command lines and cgroup paths are never stored or returned;
only counts and memory sums. Our own pids are recorded.
"""
from __future__ import annotations

import copy
import json
import math
import os
import re
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable

SCHEMA_DIAG = "b4f_owned_resource_diagnostic/v2"
SCHEMA_MON = "b4f_occupancy_monitor/v2"
SCHEMA_RULE = "b4f_foreign_occupancy_rule/v2"
OWN, FOREIGN, UNKNOWN = "own", "foreign", "unknown"
MAX_CADENCE_S = 1.0                 # Science item 3: <= 1 s
GAP_SLACK_S = 0.5                   # gap when successive good samples are > cadence + slack apart
UNATTRIBUTED_TOLERANCE_MIB = 16     # candidate only (missing-data F6 is OPEN); never a rule default
FROZEN_FIELDS = ("uuid", "cadence_s", "tolerance_mib", "idle_memory_mib")
_UUID = re.compile(r"GPU-[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
APPS_QUERY = ("nvidia-smi", "--query-compute-apps=gpu_uuid,pid,used_memory", "--format=csv,noheader,nounits")
# No process_name field is ever queried: foreign command names must not reach memory or disk.
_NA = ("[N/A]", "N/A", "[Not Supported]", "[Insufficient Permissions]")


class OccupancyError(ValueError):
    pass


def _num(x) -> bool:
    return type(x) in (int, float) and math.isfinite(x)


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


def read_uptime(proc: Path = Path("/proc")) -> float | None:
    """Seconds since boot from ``<proc>/uptime`` (the clock of ``stat`` start ticks); None if unreadable."""
    try:
        f = (proc / "uptime").read_text().split()
        v = float(f[0])
    except (OSError, IndexError, ValueError):
        return None
    return v if math.isfinite(v) and v >= 0 else None


def _started_before(start: str, sample_uptime_s: float | None, clk_tck: int | None) -> bool:
    """True only if the pid's start tick is strictly before the tick of the sample instant (Local F1).

    ``/proc/uptime`` and the start tick are both truncated, so equal ticks are not "before"."""
    if not _num(sample_uptime_s):
        return False
    tck = clk_tck or os.sysconf("SC_CLK_TCK")
    return int(start.split(":", 1)[1]) < math.floor(sample_uptime_s * tck + 1e-6)


def classify(pid: int, owned: Owned, *, proc: Path = Path("/proc"),
             sample_uptime_s: float | None = None, clk_tck: int | None = None) -> str:
    """own / foreign / unknown for one pid (see the module docstring). Never signals or waits.

    ``sample_uptime_s`` is the ``/proc/uptime`` instant read immediately before the compute-apps
    query that listed the pid. A pid started at or after it (or with no instant) is ``unknown``."""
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
    if not _started_before(s1, sample_uptime_s, clk_tck):   # possibly a reuse after the listing
        return UNKNOWN
    if uids[0] != owned.uid:
        return FOREIGN
    if uids[1] != owned.uid or cg is None or not any(_under(cg, r) for r in owned.roots):
        return UNKNOWN
    return OWN


def attribute(uuid: str, apps: Iterable, card: dict, owned: Owned, *,
              idle_memory_mib: int, proc: Path = Path("/proc"),
              sample_uptime_s: float | None = None) -> dict:
    """Counts and memory per class on the bound UUID. Only our own pids are returned.

    The sample instant is ``sample_uptime_s`` or else the sampler's ``card["uptime_s"]``."""
    if not _UUID.fullmatch(uuid):
        raise OccupancyError("bound uuid malformed")
    up = sample_uptime_s if sample_uptime_s is not None else card.get("uptime_s")
    n = {OWN: 0, FOREIGN: 0, UNKNOWN: 0}
    mem = {OWN: 0, FOREIGN: 0, UNKNOWN: 0}
    own_pids: list[int] = []
    listed = 0
    seen: set[int] = set()
    for u, pid, used in apps:
        if u != uuid or pid in seen:
            continue
        seen.add(pid)
        c = classify(pid, owned, proc=proc, sample_uptime_s=up)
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
            "unattributed_mib": unattributed, "sample_instant_known": _num(up)}


def diagnostic(uuid: str, apps, card: dict, owned: Owned, *, idle_memory_mib: int,
               whole_card: dict | None = None, proc: Path = Path("/proc"),
               tolerance_mib: int = UNATTRIBUTED_TOLERANCE_MIB,
               sample_uptime_s: float | None = None) -> dict:
    """Science item 2: positive reconciliation of ownership on the bound UUID. DIAGNOSTIC ONLY.

    ``own_resources_released`` is true only with no own and no unknown process, no own memory and
    unattributed memory within tolerance. ``whole_card`` (the binding drain/idle row) is carried as a
    deep copy, unchanged. There is no pass field; no verdict is read or altered."""
    a = attribute(uuid, apps, card, owned, idle_memory_mib=idle_memory_mib, proc=proc,
                  sample_uptime_s=sample_uptime_s)
    unresolved = a["processes"][UNKNOWN] > 0 or a["unattributed_mib"] > tolerance_mib
    return {"schema": SCHEMA_DIAG, "diagnostic_only": True, "binding_whole_card": copy.deepcopy(whole_card),
            **a,
            "ownership_reconciled": not unresolved,
            "own_resources_released": (not unresolved and a["processes"][OWN] == 0
                                       and a["memory_mib"][OWN] == 0),
            "foreign_present": a["processes"][FOREIGN] > 0, "tolerance_mib": tolerance_mib}


# ------------------------------------------------------------------ continuous monitor (item 3)

def nvidia_smi_sampler(uuid: str, *, timeout_s: float = 0.9, run=subprocess.run, proc: Path = Path("/proc")):
    """Two read-only nvidia-smi queries per tick; no process names; non-zero exit or timeout raises.

    ``/proc/uptime`` is read immediately before the compute-apps query and returned as
    ``card["uptime_s"]`` (None if unreadable: then no listed pid can be own or foreign)."""
    gpu_q = ("nvidia-smi", "--query-gpu=uuid,memory.used,utilization.gpu", "--format=csv,noheader,nounits",
             f"--id={uuid}")
    env = {"PATH": "/usr/bin:/bin", "LC_ALL": "C"}

    def sample():
        g = run(gpu_q, capture_output=True, text=True, timeout=timeout_s, env=env, check=True)
        up = read_uptime(proc)
        a = run(APPS_QUERY, capture_output=True, text=True, timeout=timeout_s, env=env, check=True)
        card = parse_gpu(g.stdout, uuid)
        card["uptime_s"] = up
        return card, parse_apps(a.stdout)
    return sample


class Monitor:
    """Samples the bound UUID at <= 1 s cadence until the wall-clock deadline ``until``, writes one
    JSON line per tick to a file it creates itself (``O_EXCL``: one run per file) and records every
    gap on the monotonic clock. Independent of both containment paths: it holds no lease, starts or
    stops nothing, and nothing in the proof or production verdict reads its file."""

    def __init__(self, uuid: str, owned: Owned, out: Path, *, sampler: Callable, idle_memory_mib: int,
                 cadence_s: float = 0.5, proc: Path = Path("/proc"), clock=time.time, mono=time.monotonic,
                 sleep=time.sleep, on_event: Callable[[dict], None] | None = None,
                 tolerance_mib: int = UNATTRIBUTED_TOLERANCE_MIB):
        if not 0 < cadence_s <= MAX_CADENCE_S:
            raise OccupancyError(f"cadence must be in (0, {MAX_CADENCE_S}] s")
        if not _UUID.fullmatch(uuid):
            raise OccupancyError("bound uuid malformed")
        self.uuid, self.owned, self.out = uuid, owned, Path(out)
        self.sampler, self.idle, self.cadence, self.tol = sampler, idle_memory_mib, cadence_s, tolerance_mib
        self.proc, self.clock, self.mono, self.sleep, self.on_event = proc, clock, mono, sleep, on_event
        self.gaps: list[dict] = []
        self.last_good: float | None = None      # monotonic
        self.failing = False
        self.ticks = 0
        self._created = False

    def _write(self, rec: dict) -> None:
        flags = os.O_WRONLY | os.O_APPEND
        if not self._created:
            flags |= os.O_CREAT | os.O_EXCL      # Local F2: never append to another run's log
        try:
            fd = os.open(self.out, flags, 0o600)
        except FileExistsError:
            raise OccupancyError("monitor log exists already; each run writes a new file") from None
        self._created = True
        try:
            os.write(fd, (json.dumps(rec, sort_keys=True) + "\n").encode())
        finally:
            os.close(fd)

    def _gap(self, frm: float, to: float, reason: str) -> None:
        g = {"kind": "gap", "clock": "monotonic", "from": frm, "to": to, "seconds": round(to - frm, 3),
             "reason": reason}
        self.gaps.append(g)
        self._write(g)
        if self.on_event:
            self.on_event(g)

    def tick(self) -> dict:
        t0, m0 = self.clock(), self.mono()
        try:
            card, apps = self.sampler()
            a = attribute(self.uuid, apps, card, self.owned, idle_memory_mib=self.idle, proc=self.proc)
            ok, why = True, None
        except Exception as exc:  # noqa: BLE001 - any sampler failure is a monitoring gap, never a pass
            a, ok, why = None, False, type(exc).__name__
        t1, m1 = self.clock(), self.mono()
        if ok:
            if self.last_good is not None and self.failing:
                self._gap(self.last_good, m1, "failed samples")
            elif self.last_good is not None and m1 - self.last_good > self.cadence + GAP_SLACK_S:
                self._gap(self.last_good, m1, "late")
            self.last_good, self.failing = m1, False
        else:
            self.failing = True
        rec = {"kind": "sample", "t0": t0, "t1": t1, "m0": m0, "m1": m1, "ok": ok, "error": why,
               "attribution": a}
        self._write(rec)
        self.ticks += 1
        if ok and self.on_event and (a["processes"][FOREIGN] or a["processes"][UNKNOWN]
                                     or a["unattributed_mib"] > self.tol):
            self.on_event({"kind": "occupancy", "t": t1, "m": m1, "foreign": a["processes"][FOREIGN],
                           "unknown": a["processes"][UNKNOWN], "unattributed_mib": a["unattributed_mib"]})
        return rec

    def run(self, until: float) -> dict:
        start, start_m = self.clock(), self.mono()
        self._write({"kind": "start", "schema": SCHEMA_MON, "uuid": self.uuid, "at": start, "at_mono": start_m,
                     "until": until, "cadence_s": self.cadence, "gap_slack_s": GAP_SLACK_S,
                     "roots": list(self.owned.roots), "tolerance_mib": self.tol, "idle_memory_mib": self.idle,
                     "clock": "monotonic (CLOCK_MONOTONIC) for cadence, gaps and intervals; wall beside"})
        self.last_good = start_m
        while self.clock() < until:
            nxt = self.mono() + self.cadence
            self.tick()
            rest = nxt - self.mono()
            if rest > 0:
                self.sleep(rest)
        end, end_m = self.clock(), self.mono()
        if self.failing:
            self._gap(self.last_good, end_m, "failed samples before end")
        elif end_m - self.last_good > self.cadence + GAP_SLACK_S:
            self._gap(self.last_good, end_m, "no good sample before end")
        summary = {"kind": "end", "at": end, "at_mono": end_m, "ticks": self.ticks, "gaps": len(self.gaps),
                   "gap_seconds": round(sum(g["seconds"] for g in self.gaps), 3)}
        self._write(summary)
        return summary


# ------------------------------------------------------------------ foreign-occupancy rule (item 4)

def read_log(path: Path) -> list[dict]:
    return [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]


def _contaminated(att, tol) -> tuple[bool, bool]:
    """(foreign, unresolved) for one good sample's attribution; a malformed one is unresolved."""
    try:
        p = att["processes"]
        return bool(p[FOREIGN]), bool(p[UNKNOWN]) or not _num(att["unattributed_mib"]) or att["unattributed_mib"] > tol
    except (KeyError, TypeError):
        return False, True


def occupancy_rule(records: list[dict], interval: tuple[float, float], *, uuid: str | None = None,
                   cadence_s: float | None = None, tolerance_mib: int | None = None,
                   idle_memory_mib: int | None = None, gap_slack_s: float = GAP_SLACK_S) -> dict:
    """Decide one timing-relevant interval from one monitor run's log. Pure; it never signals anything.

    ``interval`` is on the monitor host's monotonic clock. The frozen values (UUID, cadence, tolerance,
    idle baseline) must be supplied and equal the log's start record. The log must hold exactly one
    start (first) and one end (last) record. Coverage is recomputed from the samples (Local F2), on the
    monotonic clock (F3), over the interval **and its bracketing samples** (the last sample wholly
    before ``a`` and the first wholly after ``b``; F4). Recorded gaps remain a further reason.

    Invalid on: an unsupplied or different frozen value; a missing, repeated or misplaced start/end;
    records without both clocks or out of time order; a wall-clock step against the monotonic clock;
    no coverage of ``a`` or ``b``; a missing or failed bracketing sample; a failed sample, a recomputed
    or recorded gap, foreign or unresolved occupancy anywhere in the bracketed window; no sample in the
    interval; an occupied sample anywhere else in the log (before: no verified clean reset is
    shown; after: late detection needs independent onset evidence). Invalid means: stop useful work, clean up only our own resources (bounded), keep the
    incident, record the comparison as missing under the prospectively fixed symmetric rule; no
    automatic replacement. Foreign work is never signalled or waited on. A clean log never establishes
    isolation (``establishes_isolation`` is always False)."""
    a, b = interval
    if not (_num(a) and _num(b)) or not a < b:
        raise OccupancyError("interval must be (start, end) with start < end")
    reasons: list[str] = []
    frozen = {"uuid": uuid, "cadence_s": cadence_s, "tolerance_mib": tolerance_mib,
              "idle_memory_mib": idle_memory_mib}
    unset = [k for k in FROZEN_FIELDS if frozen[k] is None]
    if unset:
        reasons.append("frozen value(s) not supplied: " + ", ".join(unset))
    kinds = [r.get("kind") if isinstance(r, dict) else None for r in records]
    start = records[0] if kinds and kinds[0] == "start" and kinds.count("start") == 1 else None
    end = records[-1] if kinds and kinds[-1] == "end" and kinds.count("end") == 1 else None
    if start is None:
        reasons.append("log must hold exactly one start record, first")
    if end is None:
        reasons.append("log must hold exactly one end record, last")
    if start is not None:
        if start.get("schema") != SCHEMA_MON:
            reasons.append("start record schema differs")
        for k in FROZEN_FIELDS:
            if frozen[k] is not None and start.get(k) != frozen[k]:
                reasons.append(f"start record {k} differs from the frozen value")
    thr = (cadence_s if _num(cadence_s) and 0 < cadence_s <= MAX_CADENCE_S else MAX_CADENCE_S) + gap_slack_s
    tol = tolerance_mib if _num(tolerance_mib) else 0
    samples = [r for r, k in zip(records, kinds) if k == "sample"]
    out = {"schema": SCHEMA_RULE, "interval": [a, b], "clock": "monotonic", "samples": 0,
           "foreign_samples": 0, "unresolved_samples": 0, "bracketing": {"before": False, "after": False},
           "contaminated_samples_outside_window": {"before": 0, "after": 0}}

    timed = (start is not None and end is not None
             and all(_num(x.get(k)) for x in (start, end) for k in ("at", "at_mono"))
             and all(_num(s.get(k)) for s in samples for k in ("t0", "t1", "m0", "m1")))
    if not timed:
        reasons.append("records without both wall and monotonic time")
        return _verdict(out, reasons)
    if any(s["m0"] > s["m1"] for s in samples) or any(p["m1"] > q["m0"] for p, q in zip(samples, samples[1:])) \
            or (samples and (samples[0]["m0"] < start["at_mono"] or samples[-1]["m1"] > end["at_mono"])):
        reasons.append("samples out of monotonic time order")
    offs = [start["at"] - start["at_mono"], end["at"] - end["at_mono"]]
    offs += [s["t0"] - s["m0"] for s in samples] + [s["t1"] - s["m1"] for s in samples]
    if max(offs) - min(offs) > gap_slack_s:
        reasons.append("wall-clock step against the monotonic clock (clock_step)")
    if start["at_mono"] > a:
        reasons.append("monitor did not cover the interval start")
    if end["at_mono"] < b:
        reasons.append("monitor did not cover the interval end")

    before = [i for i, s in enumerate(samples) if s["m1"] < a]
    after = [i for i, s in enumerate(samples) if s["m0"] > b]
    i0 = before[-1] if before else None
    i1 = after[0] if after else None
    out["bracketing"] = {"before": i0 is not None, "after": i1 is not None}
    if i0 is None:
        reasons.append("no sample wholly before the interval start: edge uncovered")
    if i1 is None:
        reasons.append("no sample wholly after the interval end: edge uncovered")
    lo = i0 if i0 is not None else 0
    hi = i1 if i1 is not None else len(samples) - 1
    window = samples[lo:hi + 1]
    inside = [s for s in samples if s["m1"] >= a and s["m0"] <= b]
    out["samples"] = len(inside)

    failed = sum(1 for s in window if not s.get("ok"))
    if failed:
        reasons.append(f"{failed} failed sample(s) in the interval or its bracketing samples")
    pts = [s["m1"] for s in window if s.get("ok")]
    if i0 is None:
        pts = [start["at_mono"]] + pts
    if i1 is None:
        pts = pts + [end["at_mono"]]
    holes = sum(1 for x, y in zip(pts, pts[1:]) if y - x > thr)
    if holes:
        reasons.append(f"{holes} monitoring gap(s) recomputed from the samples in the bracketed window")
    w_lo = min(a, window[0]["m0"]) if window else a
    w_hi = max(b, window[-1]["m1"]) if window else b
    rec_gaps = [g for g, k in zip(records, kinds) if k == "gap"
                and (not (_num(g.get("from")) and _num(g.get("to"))) or (g["from"] < w_hi and g["to"] > w_lo))]
    if rec_gaps:
        reasons.append(f"{len(rec_gaps)} recorded monitoring gap(s) overlap the bracketed window")

    flags = [_contaminated(s.get("attribution"), tol) for s in window if s.get("ok")]
    foreign = sum(1 for f, _ in flags if f)
    unresolved = sum(1 for _, u in flags if u)
    out["foreign_samples"], out["unresolved_samples"] = foreign, unresolved
    if foreign:
        reasons.append(f"foreign occupancy in {foreign} sample(s) of the bracketed window")
    if unresolved:
        reasons.append(f"unresolved occupancy in {unresolved} sample(s) of the bracketed window")
    if not inside:
        reasons.append("no sample in the interval")

    def dirty(s):                      # occupancy only; gaps outside the window do not overlap the span
        return bool(s.get("ok")) and any(_contaminated(s.get("attribution"), tol))
    outside = {"before": sum(1 for s in samples[:lo] if dirty(s)) if i0 is not None else 0,
               "after": sum(1 for s in samples[hi + 1:] if dirty(s)) if i1 is not None else 0}
    out["contaminated_samples_outside_window"] = outside
    if outside["after"]:
        reasons.append(f"{outside['after']} occupied sample(s) after the interval: late detection "
                       "needs independent onset evidence, which a poll log cannot supply (missing-data item 4)")
    if outside["before"]:
        reasons.append(f"{outside['before']} occupied sample(s) before the interval: no verified "
                       "clean reset is established by this log (missing-data item 2)")
    return _verdict(out, reasons)


def _verdict(out: dict, reasons: list[str]) -> dict:
    invalid = bool(reasons)
    out.update({"occupancy_invalidates": invalid, "timing_valid": not invalid, "establishes_isolation": False,
                "stop_useful_work": invalid, "cleanup": "own resources only, bounded" if invalid else None,
                "signal_or_wait_on_foreign": False, "retain_incident": invalid,
                "missing_data_rule": "symmetric, prospectively fixed (Science)" if invalid else None,
                "automatic_replacement": False, "reasons": reasons})
    return out
