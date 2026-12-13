"""Independent host-counter charge source for the batch monitor.

The unit's own ``status.json`` charge is an estimate written by the wrapper.
For an independent reconciliation the monitor asks the *host* that ran the unit
for process accounting: ``ps`` elapsed/CPU seconds for the admitted child, and
``nvidia-smi`` compute-app membership for the admitted card.  This is a host
counter, not a scheduler invoice; a backend with a real scheduler report should
inject that instead.

The counter is cumulative only up to the observation instant.  A sample taken
while the child is alive is therefore a *lower bound* on the final charge: the
monitor keeps the last per-attempt sample and, at collect time, accepts a
terminal wrapper charge at or above it (the residual is the sampling gap) and
freezes only when the terminal charge is below the observed lower bound.  See
``receipts.reconcile_charge_lower_bound``.
"""
from __future__ import annotations

from typing import Any, Callable

from .util import iso


def _parse_ps(stdout: str) -> tuple[float, float] | None:
    line = stdout.strip().splitlines()
    if not line:
        return None
    parts = line[-1].split()
    if len(parts) != 2:
        return None
    try:
        return float(parts[0]), float(parts[1])
    except ValueError:
        return None


def host_charge_probe(
    runner: Callable[[list[str]], Any],
    *,
    clock: Callable[[], Any] = None,
) -> Callable[[dict, Any], dict | None]:
    """Build a charge probe bound to one host's command runner."""

    def probe(unit: dict, status: Any) -> dict | None:
        pid = getattr(status, "child_pid", None) or getattr(status, "pid", None)
        if not pid:
            return None
        result = runner(["ps", "-o", "etimes=,times=", "-p", str(pid)])
        if getattr(result, "returncode", 0) != 0:
            return None
        parsed = _parse_ps(getattr(result, "stdout", ""))
        if parsed is None:
            return None
        elapsed_s, cpu_s = parsed
        gpu_hours = 0.0
        gpu_uuid = unit.get("gpu_uuid")
        if gpu_uuid:
            apps = runner(
                ["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,used_memory", "--format=csv,noheader,nounits"]
            )
            if getattr(apps, "returncode", 0) == 0:
                for line in getattr(apps, "stdout", "").splitlines():
                    parts = [part.strip() for part in line.split(",")]
                    if len(parts) >= 2 and parts[0] == gpu_uuid and parts[1] == str(pid):
                        gpu_hours = max(0.0, elapsed_s) / 3600.0
                        break
        return {
            "sample_kind": "host_process_counter",
            "attempt": int(unit.get("attempt", 1)),
            "gpu_hours": round(gpu_hours, 6),
            "cpu_hours": round(max(0.0, cpu_s) / 3600.0, 6),
            "money_cny": 0.0,
            "observed_utc": iso(clock() if clock else None),
        }

    return probe
