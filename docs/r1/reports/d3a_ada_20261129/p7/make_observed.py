#!/usr/bin/env python3
"""Write the D.3 P7 observed.json for the Ada route from the live card.

ENGINEERING_ONLY. Refuses if the card is not the manifest's card, if another compute
process is on it, or if free memory is below the required footprint plus the 2 GiB
operating margin. The caller must pass --lease-held after taking the canonical lease.
"""
from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def smi_rows(query: str) -> list[list[str]]:
    out = subprocess.check_output(
        ["nvidia-smi", f"--query-{query}", "--format=csv,noheader,nounits"], text=True
    )
    return [[part.strip() for part in line.split(",")] for line in out.splitlines() if line.strip()]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--lease-held", action="store_true")
    args = ap.parse_args()
    manifest = json.loads(Path(args.manifest).read_text())
    route = manifest["route"]
    uuid = str(route["gpu_uuid"])
    required = int(route.get("required_memory_mib", 22000))
    gpus = smi_rows("gpu=index,uuid,name,driver_version,memory.total,memory.used,memory.free")
    row = next((r for r in gpus if r[1] == uuid), None)
    if row is None:
        raise SystemExit(f"STOP: card {uuid} is not present")
    index, _uuid, name, driver, total, used, free = row
    if name != manifest["campaign_model"]:
        raise SystemExit(f"STOP: card model {name!r} != manifest {manifest['campaign_model']!r}")
    apps = smi_rows("compute-apps=gpu_uuid,pid,used_memory")
    mine = [a for a in apps if a[0] == uuid]
    if mine:
        raise SystemExit(f"STOP: {len(mine)} foreign compute process(es) on {uuid}: {mine}")
    free_i, total_i, used_i = int(free), int(total), int(used)
    if free_i < required + 2048:
        raise SystemExit(f"STOP: free {free_i} MiB < required {required} + 2048 MiB")
    if not args.lease_held:
        raise SystemExit("STOP: --lease-held is required")
    env = route["environment"]
    observed = {
        "chunk_start_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "driver": driver,
        "environment_freeze": {
            "harness_commit": manifest["harness_commit"],
            "llamacpp": route["server_argv"][0],
            "model": "gemma4_31b Q4_K_M",
            "python": env["python"],
            "python_version": (
                f"{env['python_version']}+audit-shim(pandas {env['packages']['pandas']}, "
                f"sklearn {env['packages']['scikit-learn']}, numpy {env['packages']['numpy']}, "
                f"scipy {env['packages']['scipy']})"
            ),
        },
        "gpu_uuid": uuid,
        "host": route["host"],
        "host_class": None,
        "lease": True,
        "lease_path": route["gpu_lease_path"],
        "memory_check": "pass",
        "memory_free": free_i,
        "memory_total": total_i,
        "model": name,
        "other_processes_end": None,
        "other_processes_start": {
            "count": 0, "unknown_memory_count": 0, "used_memory_mib": used_i,
        },
        "proposer_model": manifest["proposer"]["model"],
        "request": None,
        "required_memory_mib": required,
        "schema": "r1_d3_observed/v1",
        "scope": "systemd-run-user-scope",
    }
    Path(args.out).write_text(json.dumps(observed, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"gpu_index": index, "gpu_uuid": uuid, "memory_free": free_i}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
