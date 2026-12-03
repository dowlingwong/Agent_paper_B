#!/usr/bin/env python3
"""Collect the four G.5 addendum run-final receipts (metadata only).

Run on TASL-2, once per addendum, from its launch checkout:

    /home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python collect_run_final.py \
        --checkout /home/dowling/r1_tracks/t1_tasl/paper_g5_add1_20261201 \
        --spec sweep2/t1_tasl/g5_tasl_addendum_mlgym_titanic_20261128.json \
        --node mlgym_titanic > run_final_addendum_1.json

The collector writes nothing.  It reads the sealed node and run receipts,
the run-root K lock, access log, server-span receipts and remote-claim files,
and the metadata fields of each job record (K, engine_rc, stop_class).  It
never opens a campaign ledger, an audit row or any label/evaluation value.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkout", required=True)
    ap.add_argument("--spec", required=True)
    ap.add_argument("--node", required=True)
    args = ap.parse_args()

    checkout = Path(args.checkout).resolve()
    tool_dir = checkout / "sweep2" / "t1_tasl"
    os.chdir(tool_dir)
    sys.path.insert(0, str(tool_dir))

    import g5_tasl as T  # noqa: PLC0415
    import g5_seal as SE  # noqa: PLC0415

    spec_path = Path(args.spec)
    spec = T.load_spec(spec_path)
    node = args.node
    run_id = spec["run_id"]
    run_root = SE.run_root(spec)
    sealed_run = SE.sealed_run(spec)
    node_dir = sealed_run / node / "_node"
    run_dir = sealed_run / "_run"

    node_receipt = SE.verify_sealed(node_dir)
    run_receipt = SE.verify_sealed(run_dir)
    binding = SE.addendum_binding(spec, run_receipt)
    SE.addendum_binding(spec, node_receipt)

    jobs = []
    for rec_path in sorted((sealed_run / node).rglob("job_record.json")):
        rel = rec_path.relative_to(sealed_run)
        rec = json.loads(rec_path.read_text())
        jobs.append({
            "path": str(rel),
            "sha256": sha256(rec_path),
            "job": rec.get("job"),
            "K": rec.get("K"),
            "engine_rc": rec.get("engine_rc"),
            "stop_class": rec.get("stop_class"),
            "stop": rec.get("stop"),
            "started_utc": rec.get("started_utc"),
            "ended_utc": rec.get("ended_utc"),
        })

    spans = []
    for span_path in sorted((run_root / "_server_spans").glob("*.json")):
        span = json.loads(span_path.read_text())
        spans.append({
            "file": span_path.name,
            "sha256": sha256(span_path),
            "server": span.get("server"),
            "host": span.get("host"),
            "pid": span.get("pid"),
            "started_utc": span.get("started_utc"),
            "stopped_utc": span.get("stopped_utc"),
            "span_seconds": span.get("span_seconds"),
            "closed": span.get("closed"),
            "server_rc": span.get("server_rc"),
            "server_end_sha256": span.get("server_end_sha256"),
            "server_record_sha256": span.get("server_record_sha256"),
            "server_log_sha256": span.get("server_log_sha256"),
            "server_tar_sha256": (span.get("files") or {}).get("server.tar"),
        })

    k_lock = None
    k_path = run_root / "_k_lock.json"
    if k_path.is_file():
        k_lock = {"sha256": sha256(k_path), "content": json.loads(k_path.read_text())}
    access = None
    a_path = run_root / "_access_log.jsonl"
    if a_path.is_file():
        access = {"sha256": sha256(a_path), "bytes": a_path.stat().st_size}

    claims = sorted((run_root / "_remote" / "claims").rglob("*.json"))
    final = run_root / "_remote" / "TASL-7" / "final.json"
    remote = {
        "claims": [str(p.relative_to(run_root)) for p in claims],
        "claims_count": len(claims),
        "final_registration": ({"sha256": sha256(final), "content": json.loads(final.read_text())}
                               if final.is_file() else None),
    }

    out = {
        "run_id": run_id,
        "node": node,
        "checkout": str(checkout),
        "spec": str(spec_path),
        "spec_file_sha256": sha256(spec_path),
        "spec_sha256": binding["spec_sha256"],
        "addendum_note_sha256": binding["addendum_note_sha256"],
        "run_root": str(run_root),
        "sealed_run": str(sealed_run),
        "node_receipt": {
            "path": str(node_dir / "SEAL_RECEIPT.json"),
            "sha256": sha256(node_dir / "SEAL_RECEIPT.json"),
            "sealed_utc": node_receipt.get("sealed_utc"),
            "ended": node_receipt.get("ended"),
            "attempts": node_receipt.get("attempts"),
            "files": node_receipt.get("files"),
        },
        "run_receipt": {
            "path": str(run_dir / "SEAL_RECEIPT.json"),
            "sha256": sha256(run_dir / "SEAL_RECEIPT.json"),
            "sealed_utc": run_receipt.get("sealed_utc"),
            "copied": run_receipt.get("copied"),
            "not_run": run_receipt.get("not_run"),
            "remote_final": run_receipt.get("remote_final"),
            "files": run_receipt.get("files"),
        },
        "k_lock": k_lock,
        "access_log": access,
        "remote": remote,
        "jobs": jobs,
        "server_spans": spans,
        "run_seal_partial_exists": (sealed_run / "_run.partial").exists(),
    }
    print(json.dumps(out, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
