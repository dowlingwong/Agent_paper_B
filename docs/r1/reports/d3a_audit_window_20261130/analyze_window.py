#!/usr/bin/env python3
"""D.3a terminal-audit window projection (compute/20261130-13).

Read-only over the captured a02 driver log.  It projects when chunk 49 will
seal, from the 28 completed chunk durations, and states the signed note's
audit bounds.  It writes no evidence-tree file.
"""

import datetime as dt
import json
import re
from pathlib import Path
import statistics

HERE = Path(__file__).resolve().parent
LOG = HERE / "captures" / "d3a_a02_driver.log"
OUT = HERE / "projection.json"

# Signed d3a_20261129.md and rev 7 pre-declaration sections 7.2 and 11.
AUDIT = {
    "host": "deepthought CPUs",
    "workers": 16,
    "free_cpu_floor": 10,
    "seed_runs_primary": 126 * (10 + 7 * 10),  # 10,080
    "worker_seconds_per_run": 4.68,  # sweep-1 B.2 audit basis
    "secondary_yw_multiplier": [3.6, 7.0],  # rev 7 section 11, cache-aware
    "primary_worker_hours": 126 * (10 + 7 * 10) * 4.68 / 3600.0,
}

STAMP = re.compile(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ) chunk_(start|rc=0) tag=(\d+)")


def main() -> int:
    starts, ends = {}, {}
    for line in LOG.read_text().splitlines():
        m = STAMP.match(line)
        if not m:
            continue
        when = dt.datetime.strptime(m.group(1), "%Y-%m-%dT%H:%M:%SZ")
        tag = int(m.group(3))
        if m.group(2) == "start":
            starts[tag] = when
        else:
            ends[tag] = when

    done = sorted(ends)
    durations = [(ends[i] - starts[i]).total_seconds() / 60.0 for i in done]
    mean = statistics.mean(durations)
    median = statistics.median(durations)
    p90 = sorted(durations)[int(0.9 * len(durations)) - 1]
    total_chunks = 49
    pending = total_chunks - len(done)
    last_end = ends[max(done)]

    def finish(minutes_per_chunk: float) -> str:
        return (last_end + dt.timedelta(minutes=minutes_per_chunk * pending)).strftime(
            "%Y-%m-%dT%H:%MZ"
        )

    audit_runs = AUDIT["seed_runs_primary"]
    audit_worker_seconds = audit_runs * AUDIT["worker_seconds_per_run"]
    audit_primary_min = audit_worker_seconds / AUDIT["workers"] / 60.0
    yw_min = [audit_primary_min * k for k in AUDIT["secondary_yw_multiplier"]]
    keeps = json.loads((HERE / "captures" / "kept_incumbent_count.json").read_text())
    kept_min = (
        keeps["kept_projection_882"]
        * keeps["audit_seed_runs_per_kept"]
        * AUDIT["worker_seconds_per_run"]
        / AUDIT["workers"]
        / 60.0
    )

    stamp = (HERE / "captures" / "snapshot_utc.txt").read_text().strip()
    as_of = f"{stamp[0:4]}-{stamp[4:6]}-{stamp[6:8]}T{stamp[9:11]}:{stamp[11:13]}:{stamp[13:15]}Z"

    out = {
        "task": "compute/20261130-13",
        "as_of_utc": as_of,
        "driver_log_sha256": __import__("hashlib").sha256(LOG.read_bytes()).hexdigest(),
        "progress": {
            "finalized_chunks": len(done),
            "pending_chunks": pending,
            "current_chunk": 29 if 29 in starts and 29 not in ends else None,
            "current_chunk_started_utc": (
                starts[29].strftime("%Y-%m-%dT%H:%M:%SZ") if 29 in starts else None
            ),
            "last_sealed_chunk": max(done),
            "last_seal_utc": last_end.strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
        "chunk_minutes": {
            "n": len(durations),
            "mean": round(mean, 3),
            "median": round(median, 3),
            "p90": round(p90, 3),
            "min": round(min(durations), 3),
            "max": round(max(durations), 3),
            "sum_hours": round(sum(durations) / 60.0, 3),
        },
        "projection": {
            "central_mean_utc": finish(mean),
            "median_utc": finish(median),
            "slow_tail_p90_utc": finish(p90),
            "method": "last seal + pending chunks x per-chunk minutes; chunk 49 seal is the trigger",
        },
        "audit_bounds": {
            "host": AUDIT["host"],
            "workers": AUDIT["workers"],
            "free_cpu_floor": AUDIT["free_cpu_floor"],
            "primary_seed_runs": audit_runs,
            "primary_worker_hours": round(AUDIT["primary_worker_hours"], 3),
            "primary_wall_minutes_at_16_workers": round(audit_primary_min, 2),
            "secondary_yw_wall_minutes_at_16_workers": [round(x, 2) for x in yw_min],
            "secondary_yw_wall_hours_at_16_workers": [round(x / 60.0, 3) for x in yw_min],
            "kept_incumbent_count_observed": keeps["kept_incumbents"],
            "kept_incumbent_count_campaigns": keeps["campaigns"],
            "kept_incumbent_projection_882": keeps["kept_projection_882"],
            "kept_incumbent_wall_hours_at_16_workers": round(kept_min / 60.0, 3),
            "total_planning_hours_low": round(
                (audit_primary_min + yw_min[0] + kept_min) / 60.0, 3
            ),
            "total_planning_hours_high": round(
                (audit_primary_min + yw_min[1] + kept_min) / 60.0, 3
            ),
            "planning_window_hours": 10,
        },
    }
    OUT.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
