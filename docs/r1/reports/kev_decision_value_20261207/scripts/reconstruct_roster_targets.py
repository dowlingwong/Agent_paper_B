#!/usr/bin/env python3
"""Rebuild the label-bearing targets of the frozen Exp 1 roster from its authority-bound inputs.

The frozen roster manifest (sha256 dd10715a...) is kept byte-identical.  The two
target files are recomputed from the released Sweep 2 train/dev partition, the
audited proposal table and the pinned P3 split, then checked against the hashes
recorded in the manifest.  No value is invented: a mismatch is a hard failure.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path

import numpy as np

from r1.c3 import arms_freeze as AF, p3_split
from r1.c3.train import qwen4_pilot as pilot


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source-roster", type=Path, required=True)
    ap.add_argument("--release-root", type=Path, required=True)
    ap.add_argument("--table", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    manifest = json.loads((args.source_roster / "manifest.json").read_bytes())
    if manifest.get("release_receipt_sha256") != pilot.SWEEP2_RECEIPT:
        raise SystemExit("STOP: unexpected release receipt in the frozen roster manifest")
    expected = manifest["files"]

    labels, receipt = AF.load_traindev(args.release_root, "sweep2", pilot.SWEEP2_RECEIPT)
    split = p3_split.assignment(p3_split.load_pinned(p3_split.pin_of_sha(receipt["split_sha256"])))
    table = pilot._table_rows(args.table, receipt["inputs"]["proposals_sha256"])
    proposals = {row["proposal_id"]: row for row in table}
    rows = {row["proposal_id"]: row for row in AF.training_rows("sweep2", table, labels, assign=split)}

    if args.out.exists():
        raise SystemExit(f"STOP: output path already exists: {args.out}")
    args.out.mkdir(parents=True)

    for name in ("train", "dev"):
        fields = f"{name}.inputs.jsonl"
        if sha256(args.source_roster / fields) != expected[fields]:
            raise SystemExit(f"STOP: {fields} differs from the frozen roster")
        roster = pilot.read_rows(args.source_roster / fields, expected[fields])
        targets = []
        for item in roster:
            pid = item["proposal_id"]
            row = rows[pid]
            target = {"proposal_id": pid, "node": row["node"], "instance": row["instance"],
                      "y": np.asarray(row["soft"], dtype=float).tolist()}
            if name == "dev":
                proposal = proposals[pid]
                if not np.isfinite(proposal["delta_hat"]):
                    raise SystemExit(f"STOP: non-finite observed trial delta at {pid}")
                target |= {"delta_hat": proposal["delta_hat"], "sigma_node": row["sigma_node"],
                           "sigma_cmp": proposal["sigma_cmp"]}
            targets.append(target)
        out = args.out / f"{name}.targets.jsonl"
        pilot.write_rows(out, targets)
        got = sha256(out)
        if got != expected[out.name]:
            raise SystemExit(f"STOP: {out.name} rebuilt sha256 {got} != frozen {expected[out.name]}")
        print(f"{out.name} {got} OK ({len(targets)} rows)")

    for name in ("train.inputs.jsonl", "dev.inputs.jsonl"):
        shutil.copyfile(args.source_roster / name, args.out / name)
        if sha256(args.out / name) != expected[name]:
            raise SystemExit(f"STOP: copied {name} differs from the frozen roster")
    shutil.copyfile(args.source_roster / "manifest.json", args.out / "manifest.json")
    got = sha256(args.out / "manifest.json")
    if got != "dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b":
        raise SystemExit(f"STOP: manifest sha256 {got} is not the frozen roster hash")
    print(f"manifest.json {got} OK")
    print("ROSTER_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
