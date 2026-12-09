#!/usr/bin/env python3
"""Write one D.3b production launch record from the signed roster.

Inputs are read-only; the record is written to a fresh path.  The record carries the
live card UUID and lease path so the reviewed probe and chunk entry can bind them.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--roster", type=Path, required=True)
    ap.add_argument("--arm", required=True)
    ap.add_argument("--node", required=True)
    ap.add_argument("--lease", type=Path, required=True)
    ap.add_argument("--gpu-uuid", required=True)
    ap.add_argument("--observed", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--attempt", default="a01")
    args = ap.parse_args()

    manifest_raw = args.manifest.read_bytes()
    manifest = json.loads(manifest_raw)
    roster = json.loads(args.roster.read_text())
    rows = [row for row in roster["rows"] if row["arm"] == args.arm and row["node"] == args.node]
    if len(rows) != 1:
        raise SystemExit(f"roster has {len(rows)} rows for {args.arm}/{args.node}")
    row = rows[0]
    seeds = list(row["instance_seeds"])
    model = manifest["campaign_model"]
    record = {
        "schema": "r1_d3_launch/v1",
        "stage": "b",
        "arm": args.arm,
        "node": args.node,
        "repetition": 0,
        "instance_seeds": seeds,
        "W": 20,
        "llm_cap": 80,
        "launcher": "ssh",
        "host": "ucrtasl",
        "scope": "systemd-run --user --scope -p Delegate=yes -p MemoryMax=20G -p MemorySwapMax=0",
        "lease_path": str(args.lease),
        "campaign_model_source": {
            "path": manifest["campaign_model_source"]["path"],
            "sha256": manifest["campaign_model_source"]["sha256"],
        },
        "manifest": {"path": str(args.manifest), "sha256": hashlib.sha256(manifest_raw).hexdigest()},
        "observed": {"path": str(args.observed), "probe": True},
        "hardware": {
            "campaign_model": model,
            "cpu_affinity": manifest["route"]["cpu_affinity"],
            "proposer_gpu_uuid": args.gpu_uuid,
            "required_memory_mib": 22000,
        },
        "retry_ledger": {
            "schema": "r1_d3_retry_ledger/v1",
            "run_id": "d3b-prod-20261208-a",
            "chunk": {
                "stage": "b",
                "arm": args.arm,
                "node": args.node,
                "repetition": 0,
                "instance_seeds": seeds,
                "manifest_sha256": hashlib.sha256(manifest_raw).hexdigest(),
                "gpu_model": model,
            },
            "attempts": [{"attempt_id": args.attempt, "state": "current"}],
        },
        "production_run_id": "d3b-prod-20261208-a",
        "status": "production",
    }
    if args.out.exists():
        raise SystemExit(f"refusing an existing launch record {args.out}")
    args.out.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"out": str(args.out), "sha256": sha256(args.out),
                      "arm": args.arm, "node": args.node, "gpu_uuid": args.gpu_uuid}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
