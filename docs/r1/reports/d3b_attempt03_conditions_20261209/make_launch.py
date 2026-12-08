#!/usr/bin/env python3
"""Write one D.3b production launch record from the signed roster.

Inputs are read-only; the record is written to a fresh path.  The record carries the
live card UUID and lease path so the reviewed probe and chunk entry can bind them.

C2 addition (9 Dec 2026): ``--retry-ledger FILE`` installs the reviewed a02
infrastructure-loss ledger for the two chunks a02 reached.  The host tool only checks
the ledger envelope, the exact chunk identity and the current attempt; the signed
campaign code (``r1.c3.d3.evidence_accounting.check_retry_ledger``) re-validates every
prior loss receipt inside the chunk.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

RETRY_SCHEMA = "r1_d3_retry_ledger/v1"
EXPECTED_RUN_ID = "d3b-prod-20261208-a"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_retry_ledger(path: Path, chunk: dict, attempt: str) -> dict:
    """Refuse anything but the reviewed a02-ledger shape for the generated chunk."""
    try:
        ledger = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise SystemExit(f"retry ledger is not readable: {path}: {exc}") from exc
    except ValueError as exc:
        raise SystemExit(f"retry ledger is not JSON: {path}: {exc}") from exc
    if not isinstance(ledger, dict) or set(ledger) != {"schema", "run_id", "chunk", "attempts"}:
        raise SystemExit("retry ledger must have exactly schema, run_id, chunk, attempts")
    if ledger["schema"] != RETRY_SCHEMA:
        raise SystemExit(f"retry ledger schema is not {RETRY_SCHEMA}")
    if ledger["run_id"] != EXPECTED_RUN_ID:
        raise SystemExit(f"retry ledger run_id is not {EXPECTED_RUN_ID}")
    if ledger["chunk"] != chunk:
        raise SystemExit("retry ledger chunk identity differs from the generated chunk")
    attempts = ledger["attempts"]
    if not isinstance(attempts, list) or not attempts:
        raise SystemExit("retry ledger has no attempts")
    seen = set()
    for entry in attempts:
        if not isinstance(entry, dict) or not isinstance(entry.get("attempt_id"), str) or not entry["attempt_id"]:
            raise SystemExit("retry ledger has an invalid attempt entry")
        if entry["attempt_id"] in seen:
            raise SystemExit("retry ledger repeats an attempt ID")
        seen.add(entry["attempt_id"])
    for entry in attempts[:-1]:
        if (set(entry) != {"attempt_id", "state", "job_id", "receipt_sha256", "receipt"}
                or entry["state"] != "infrastructure_lost"
                or not all(isinstance(entry[key], str) and entry[key] for key in ("job_id", "receipt_sha256", "receipt"))):
            raise SystemExit("every prior attempt must be a sealed infrastructure-loss entry")
    last = attempts[-1]
    if set(last) != {"attempt_id", "state"} or last != {"attempt_id": attempt, "state": "current"}:
        raise SystemExit(f"retry ledger must end with the current attempt {attempt}")
    return ledger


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
    ap.add_argument("--retry-ledger", type=Path, default=None,
                    help="reviewed retry ledger to install byte-for-byte (C2)")
    args = ap.parse_args()

    manifest_raw = args.manifest.read_bytes()
    manifest = json.loads(manifest_raw)
    manifest_sha = hashlib.sha256(manifest_raw).hexdigest()
    roster = json.loads(args.roster.read_text())
    rows = [row for row in roster["rows"] if row["arm"] == args.arm and row["node"] == args.node]
    if len(rows) != 1:
        raise SystemExit(f"roster has {len(rows)} rows for {args.arm}/{args.node}")
    row = rows[0]
    seeds = list(row["instance_seeds"])
    model = manifest["campaign_model"]
    ledger = {
        "schema": RETRY_SCHEMA,
        "run_id": EXPECTED_RUN_ID,
        "chunk": {
            "stage": "b",
            "arm": args.arm,
            "node": args.node,
            "repetition": 0,
            "instance_seeds": seeds,
            "manifest_sha256": manifest_sha,
            "gpu_model": model,
        },
        "attempts": [{"attempt_id": args.attempt, "state": "current"}],
    }
    if args.retry_ledger is not None:
        ledger = load_retry_ledger(args.retry_ledger, ledger["chunk"], args.attempt)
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
        "manifest": {"path": str(args.manifest), "sha256": manifest_sha},
        "observed": {"path": str(args.observed), "probe": True},
        "hardware": {
            "campaign_model": model,
            "cpu_affinity": manifest["route"]["cpu_affinity"],
            "proposer_gpu_uuid": args.gpu_uuid,
            "required_memory_mib": 22000,
        },
        "retry_ledger": ledger,
        "production_run_id": EXPECTED_RUN_ID,
        "status": "production",
    }
    if args.out.exists():
        raise SystemExit(f"refusing an existing launch record {args.out}")
    args.out.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"out": str(args.out), "sha256": sha256(args.out),
                      "arm": args.arm, "node": args.node, "gpu_uuid": args.gpu_uuid,
                      "retry_ledger": {"installed": args.retry_ledger is not None,
                                       "attempts": len(ledger["attempts"])}}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
