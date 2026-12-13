"""Independent host-counter charge source for the batch monitor.

The unit's own ``status.json`` charge is an estimate written by the wrapper.
For an independent reconciliation the monitor asks the *host* that ran the unit
for process accounting: ``ps`` elapsed/CPU seconds for the admitted child's
session, and ``nvidia-smi`` compute-app membership for the admitted card.  This
is a host counter, not a scheduler invoice; a backend with a real scheduler
report should inject that instead.

The GPU counter is device time for the whole unit process session/process
group, not just the driver's direct child: a trainer or llama server is usually
a grandchild.  Each observation adds the interval only when the session is
observed on the admitted card at both ends, so the accumulated figure stays a
conservative lower bound on the final charge.  The monitor keeps the last
per-attempt sample and, at collect time, accepts a terminal wrapper charge at or
above it (the residual is the sampling gap) and freezes only when the terminal
charge is below the observed lower bound.  See
``receipts.reconcile_charge_lower_bound``.
"""
from __future__ import annotations

import time
from typing import Any, Callable

from .util import iso


def _parse_ps(stdout: str) -> tuple[float, float, int | None, int | None] | None:
    lines = stdout.strip().splitlines()
    if not lines:
        return None
    parts = lines[-1].split()
    if len(parts) < 2:
        return None
    try:
        elapsed_s, cpu_s = float(parts[0]), float(parts[1])
        pgid = int(parts[2]) if len(parts) >= 3 else None
        sid = int(parts[3]) if len(parts) >= 4 else None
    except ValueError:
        return None
    return elapsed_s, cpu_s, pgid, sid


def _parse_compute_apps(stdout: str, gpu_uuid: str) -> set[int]:
    pids: set[int] = set()
    for line in stdout.splitlines():
        parts = [part.strip() for part in line.split(",")]
        if len(parts) >= 2 and parts[0] == gpu_uuid:
            try:
                pids.add(int(parts[1]))
            except ValueError:
                continue
    return pids


def _parse_members(stdout: str, *, pgid: int | None, sid: int | None) -> set[int]:
    pids: set[int] = set()
    for line in stdout.splitlines():
        parts = line.split()
        if len(parts) != 3:
            continue
        try:
            pid, group, session = (int(part) for part in parts)
        except ValueError:
            continue
        if (pgid is not None and group == pgid) or (sid is not None and session == sid):
            pids.add(pid)
    return pids


def host_charge_probe(
    runner: Callable[[list[str]], Any],
    *,
    clock: Callable[[], Any] = None,
    monotonic: Callable[[], float] | None = None,
) -> Callable[[dict, Any], dict | None]:
    """Build a charge probe bound to one host's command runner.

    ``monotonic`` is the accumulation clock and is injectable for tests;
    ``clock`` supplies the recorded wall-clock observation time.
    """
    monotonic = monotonic or time.monotonic
    samples: dict[tuple[str, int], dict] = {}

    def probe(unit: dict, status: Any) -> dict | None:
        pid = getattr(status, "child_pid", None) or getattr(status, "pid", None)
        if not pid:
            return None
        result = runner(["ps", "-o", "etimes=,times=,pgid=,sid=", "-p", str(pid)])
        parsed = _parse_ps(getattr(result, "stdout", "")) if getattr(result, "returncode", 0) == 0 else None
        if parsed is None:
            # A host whose ps does not expose pgid/sid still yields the direct
            # child, which is a smaller but valid bound.
            result = runner(["ps", "-o", "etimes=,times=", "-p", str(pid)])
            if getattr(result, "returncode", 0) != 0:
                return None
            parsed = _parse_ps(getattr(result, "stdout", ""))
        if parsed is None:
            return None
        elapsed_s, cpu_s, pgid, sid = parsed
        if getattr(status, "child_sid", None) is not None:
            sid = int(status.child_sid)
        if getattr(status, "child_pgid", None) is not None:
            pgid = int(status.child_pgid)
        if sid is None and pgid is None:
            # A minimal ``ps`` implementation returned only elapsed/cpu; this
            # attempt is only the direct child.
            pgid = sid = int(pid)
        members = {int(pid)}
        try:
            rows = runner(["ps", "-A", "-o", "pid=,pgid=,sid="])
            if getattr(rows, "returncode", 0) == 0:
                members |= _parse_members(getattr(rows, "stdout", ""), pgid=pgid, sid=sid)
        except Exception:  # noqa: BLE001 - a failed enumeration is a smaller bound
            pass
        gpu_uuid = unit.get("gpu_uuid")
        active = False
        if gpu_uuid:
            try:
                apps = runner(
                    ["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,used_memory", "--format=csv,noheader,nounits"]
                )
            except Exception:  # noqa: BLE001 - a failed probe is not a zero observation
                apps = None
            if apps is not None and getattr(apps, "returncode", 0) == 0:
                active = bool(_parse_compute_apps(getattr(apps, "stdout", ""), str(gpu_uuid)) & members)
        attempt = int(unit.get("attempt", 1))
        key = (str(unit.get("key") or unit.get("unit_key") or unit.get("root_id") or ""), attempt)
        now = monotonic()
        sample = samples.get(key)
        if sample is None:
            sample = {"last": now, "gpu_seconds": 0.0, "active": active}
            samples[key] = sample
        else:
            if sample["active"] and active:
                sample["gpu_seconds"] += max(0.0, now - sample["last"])
            sample["last"] = now
            sample["active"] = active
        gpu_seconds = min(float(sample["gpu_seconds"]), max(0.0, float(elapsed_s)))
        return {
            "sample_kind": "host_process_counter",
            "attempt": attempt,
            "gpu_hours": round(gpu_seconds / 3600.0, 6),
            "cpu_hours": round(max(0.0, cpu_s) / 3600.0, 6),
            "money_cny": 0.0,
            "observed_utc": iso(clock() if clock else None),
        }

    return probe
