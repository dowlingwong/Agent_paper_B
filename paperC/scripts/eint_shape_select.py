#!/usr/bin/env python3
"""Read the sixteen E-INT shape receipts and write the brief's context/cap selection."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from paperc import eint_shape as S


def sha256_file(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True, help="directory holding the shape receipt subdirectories")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    receipts, summary = {}, {}
    for result_path in sorted(args.root.glob("*/result.json")):
        receipt = json.loads(result_path.read_text())
        if receipt.get("kind") != "sweep":
            continue
        key = (int(receipt["context"]), bool(receipt["packed"]), int(receipt["repeat"]))
        if key in receipts:
            raise SystemExit(f"duplicate shape receipt for {key}")
        receipts[key] = receipt
        summary[result_path.parent.name] = {
            "context": key[0], "packed": key[1], "repeat": key[2],
            "peak_reserved_bytes": receipt.get("whole_process_peak_reserved_bytes"),
            "gpu_uuid": receipt.get("gpu_uuid"),
            "allocator_cap_bytes": receipt.get("allocator_cap_bytes"),
            "seed": receipt.get("seed"),
            "brief_sha256": receipt.get("brief_sha256"),
            "binding_receipt_sha256": receipt.get("binding_receipt_sha256"),
            "result_sha256": sha256_file(result_path),
        }
    commits = {receipt.get("paper_commit") for receipt in receipts.values()}
    if commits != {S.EXPECTED_PAPER_COMMIT}:
        raise SystemExit(f"receipts do not all come from {S.EXPECTED_PAPER_COMMIT}: {sorted(commits)}")
    selection = S.select_shape(receipts)
    payload = {"schema": "paperc_eint_shape_selection/v1", "task": "compute/20261129-19",
               "paper_commit": S.EXPECTED_PAPER_COMMIT, "selection": selection, "receipts": summary}
    args.out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    print(json.dumps(payload, indent=1, sort_keys=True))
    return 0 if selection["common_cap_bytes"] is not None else 1


if __name__ == "__main__":
    raise SystemExit(main())
