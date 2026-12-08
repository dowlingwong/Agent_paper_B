#!/usr/bin/env python3
"""W4: prepare (never apply) the a02 infrastructure-loss retry ledger for one chunk.

The ledger is only used if the coordinator/author classifies the a02 chunk
or run as a host/infrastructure loss.  It reads the sealed attempt root and
the roster; it writes nothing into any sealed root.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

RETRY_SCHEMA = "r1_d3_retry_ledger/v1"
LOSS_SCHEMA = "r1_d3_infrastructure_loss/v1"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sealed-root", required=True, type=Path)
    parser.add_argument("--roster", required=True, type=Path)
    parser.add_argument("--tag", required=True, help="two-digit roster tag, 01..14")
    parser.add_argument("--prior-attempt", default="a02")
    parser.add_argument("--current-attempt", default="a03")
    parser.add_argument("--run-id", default="d3b-prod-20261208-a")
    parser.add_argument("--job-id", default="d3b-prod-20261208-a-a02")
    parser.add_argument("--job-record", default="driver.log", help="file under the sealed root whose SHA-256 is the job record")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()

    rows = json.loads(args.roster.read_text())["rows"]
    index = int(args.tag) - 1
    if not 0 <= index < len(rows):
        raise SystemExit(f"STOP: roster has no tag {args.tag}")
    row = rows[index]
    chunk_dir = args.sealed_root / "chunks" / f"{args.tag}-{row['arm']}-{row['node']}"
    prior_ledger_path = chunk_dir / "retry_ledger.json"
    if prior_ledger_path.is_file():
        manifest_sha256 = json.loads(prior_ledger_path.read_text())["chunk"]["manifest_sha256"]
    else:
        # chunk 02 stopped before the chunk record existed; the run manifest is the
        # one chunk 01 recorded (same signed deployment).  Refuse if it is absent.
        first = args.sealed_root / "chunks" / f"01-{rows[0]['arm']}-{rows[0]['node']}" / "retry_ledger.json"
        manifest_sha256 = json.loads(first.read_text())["chunk"]["manifest_sha256"]
    chunk = {key: row[key] for key in ("stage", "node", "arm", "repetition", "instance_seeds")}
    chunk["manifest_sha256"] = manifest_sha256
    chunk["gpu_model"] = row["campaign_model"]

    job_record = args.sealed_root / args.job_record
    if not job_record.is_file():
        raise SystemExit(f"STOP: job record not found: {job_record}")
    receipt = {
        "attempt_id": args.prior_attempt,
        "state": "infrastructure_lost",
        "job_id": args.job_id,
        "schema": LOSS_SCHEMA,
        "run_id": args.run_id,
        "chunk": chunk,
        "job_record_sha256": sha256_file(job_record),
    }
    receipt_text = json.dumps(receipt, sort_keys=True) + "\n"
    ledger = {
        "schema": RETRY_SCHEMA,
        "run_id": args.run_id,
        "chunk": chunk,
        "attempts": [
            {"attempt_id": args.prior_attempt, "state": "infrastructure_lost", "job_id": args.job_id,
             "receipt_sha256": hashlib.sha256(receipt_text.encode()).hexdigest(), "receipt": receipt_text},
            {"attempt_id": args.current_attempt, "state": "current"},
        ],
    }
    args.out.write_text(json.dumps(ledger, indent=1, sort_keys=True) + "\n")
    print(f"PREPARED tag={args.tag} arm={row['arm']} node={row['node']} out={args.out} "
          f"manifest_sha256={manifest_sha256} job_record_sha256={receipt['job_record_sha256']}")
    print("NOT APPLIED: use only after the coordinator/author classifies the a02 loss.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
