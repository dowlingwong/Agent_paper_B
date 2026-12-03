#!/usr/bin/env python3
"""Read-only verification of the four G.5 addendum run-final seals.

Run on TASL-2 after ``g5_tasl.py seal-run`` for each addendum:

    /home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python verify_seals.py \
        --checkout /home/dowling/r1_tracks/t1_tasl/paper_g5_add1_20261201 \
        --spec sweep2/t1_tasl/g5_tasl_addendum_mlgym_titanic_20261128.json \
        --node mlgym_titanic

It re-verifies the node and run receipts (every listed file, no extra file),
and reports the run receipt digest, the copied run-level files and the node
receipt digest.  It writes nothing.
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
    run_id = spec["run_id"]
    node = args.node
    sealed_run = SE.sealed_run(spec)
    node_dir = sealed_run / node / "_node"
    run_dir = sealed_run / "_run"

    node_receipt = SE.verify_sealed(node_dir)
    run_receipt = SE.verify_sealed(run_dir)
    binding = SE.addendum_binding(spec, run_receipt)
    SE.addendum_binding(spec, node_receipt)

    out = {
        "run_id": run_id,
        "node": node,
        "spec_file_sha256": sha256(spec_path),
        "spec_sha256": binding["spec_sha256"],
        "addendum_note_sha256": binding["addendum_note_sha256"],
        "node_receipt": {
            "path": str(node_dir / "SEAL_RECEIPT.json"),
            "sha256": sha256(node_dir / "SEAL_RECEIPT.json"),
            "sealed_utc": node_receipt.get("sealed_utc"),
            "ended": node_receipt.get("ended"),
            "files": len(node_receipt.get("files") or {}),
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
        "run_seal_partial_exists": (sealed_run / "_run.partial").exists(),
        "verified": True,
    }
    print(json.dumps(out, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
