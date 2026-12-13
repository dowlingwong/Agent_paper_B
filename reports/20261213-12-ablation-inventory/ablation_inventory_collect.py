#!/usr/bin/env python3
"""Read-only metadata inventory for compute/20261213-12 (train/dev only).

Returns counts, field-presence histograms and sha256 digests. It does not score,
train, tokenize, infer or print a label/evaluation value.
"""
import hashlib
import json
import sys
import time
from pathlib import Path

CHECKOUT = "/work/dwong/c1_chain_rebind_20261213/paper-attempt-02"
sys.path.insert(0, CHECKOUT)
from r1.c3 import p3_split  # noqa: E402

START = time.process_time()
SOURCES = {
    "sweep1": {
        "table": "/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table",
        "label": "/work/dwong/s2_release_20261123/release_sweep1_traindev/sweep1/traindev",
        "receipt": "/work/dwong/s2_release_20261123/release_sweep1_traindev/sweep1/traindev/RECEIPT.json",
    },
    "sweep2": {
        "table": "/work/dwong/s2_audit_20261122/table",
        "label": "/work/dwong/s2_release_20261122/release_sweep2_traindev_v2/sweep2/traindev",
        "receipt": "/work/dwong/s2_release_20261122/release_sweep2_traindev_v2/sweep2/traindev/RECEIPT.json",
    },
}


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rows(path):
    with open(path) as fh:
        for line in fh:
            if line.strip():
                yield json.loads(line)


def field_counts(iterator):
    n = 0
    present = {}
    nonnull = {}
    for row in iterator:
        n += 1
        for key, value in row.items():
            present[key] = present.get(key, 0) + 1
            if value is not None:
                nonnull[key] = nonnull.get(key, 0) + 1
    return {"rows": n, "present": present, "nonnull": nonnull}


out = {"schema": "compute_20261213_12_metadata_inventory/v1", "sources": {}}
for source, spec in SOURCES.items():
    table = Path(spec["table"])
    label = Path(spec["label"])
    receipt_path = Path(spec["receipt"])
    receipt = json.loads(receipt_path.read_text())
    table_rows_path = table / "proposals.jsonl"
    label_path = label / "label_block.traindev.jsonl"
    assignment = p3_split.assignment(p3_split.load_pinned(p3_split.pin_of_sha(receipt["split_sha256"])))
    def split_of(instance):
        row = assignment.get(instance)
        if row is None:
            raise RuntimeError(f"instance {instance} is outside the pinned split")
        return row["split"]
    table_by_split = {"train": [], "dev": []}
    for row in rows(table_rows_path):
        split = split_of(row["instance"])
        if split in table_by_split:
            table_by_split[split].append(row)
    label_by_split = {"train": [], "dev": []}
    for row in rows(label_path):
        instance = row["proposal_id"].split(":", 2)[1]
        split = split_of(instance)
        if split in label_by_split:
            label_by_split[split].append(row)
    def stat(rows_list):
        present, nonnull = {}, {}
        for row in rows_list:
            for key, value in row.items():
                present[key] = present.get(key, 0) + 1
                if value is not None:
                    nonnull[key] = nonnull.get(key, 0) + 1
        return {"rows": len(rows_list), "present": present, "nonnull": nonnull}
    table_stats = {split: stat(rows_list) for split, rows_list in table_by_split.items()}
    label_stats = {split: stat(rows_list) for split, rows_list in label_by_split.items()}
    def by_node_mode(rows_list):
        counts = {}
        for row in rows_list:
            key = f"{row.get('node')}|{row.get('memory_mode')}"
            counts[key] = counts.get(key, 0) + 1
        return counts
    out["sources"][source] = {
        "table_dir": str(table),
        "table_build": {"path": str(table / "build.json"), "sha256": sha(table / "build.json")},
        "table_proposals": {"path": str(table_rows_path), "sha256": sha(table_rows_path),
                            "rows_by_split": {split: s["rows"] for split, s in table_stats.items()},
                            "fields_present": {split: s["present"] for split, s in table_stats.items()},
                            "fields_nonnull": {split: s["nonnull"] for split, s in table_stats.items()},
                            "by_node_mode": {split: by_node_mode(table_by_split[split]) for split in table_by_split}},
        "label_block": {"path": str(label_path), "sha256": sha(label_path),
                        "rows_by_split": {split: s["rows"] for split, s in label_stats.items()},
                        "fields_present": {split: s["present"] for split, s in label_stats.items()},
                        "fields_nonnull": {split: s["nonnull"] for split, s in label_stats.items()},
                        "by_node_mode": {split: by_node_mode(label_by_split[split]) for split in label_by_split}},
        "receipt": {"path": str(receipt_path), "sha256": sha(receipt_path),
                    "counts": receipt.get("counts"), "inputs": receipt.get("inputs"),
                    "outputs": receipt.get("outputs"), "head": receipt.get("head"),
                    "release_commit": receipt.get("release_commit"),
                    "split_sha256": receipt.get("split_sha256")},
        "partitions": sorted(p.name for p in label.glob("*.jsonl")),
    }

a5 = Path("/ceph/dwong/paperb_arms_frozen_20261208/artefacts/a5-predict-only/A5")
a5_complete = json.loads((a5 / "complete.json").read_text())
a5_pred = json.loads((a5 / "predictions.json").read_text())["predictions"]
by_node = {}
for key in a5_pred:
    parts = key.split(":")
    instance = parts[1] if len(parts) > 1 else ""
    node = instance.split("__s", 1)[0]
    by_node[node] = by_node.get(node, 0) + 1
out["a5"] = {
    "predictions_path": str(a5 / "predictions.json"),
    "predictions_sha256": sha(a5 / "predictions.json"),
    "predictions": len(a5_pred),
    "by_node": by_node,
    "complete_path": str(a5 / "complete.json"),
    "complete_sha256": sha(a5 / "complete.json"),
    "n_predictions": a5_complete.get("n_predictions"),
    "dev_replay": a5_complete.get("dev_replay"),
    "temperature": {"path": "/ceph/dwong/paperb_arms_frozen_20261208/artefacts/out/trackp-p4-p2-a5-20261206-a/full/pooled/kev-4b-lr0.0001-s0/attempt-02/calibrated/temperature.json",
                     "sha256": sha("/ceph/dwong/paperb_arms_frozen_20261208/artefacts/out/trackp-p4-p2-a5-20261206-a/full/pooled/kev-4b-lr0.0001-s0/attempt-02/calibrated/temperature.json")},
}
roster = Path("/ceph/dwong/qwen4_20261206/roster-decision-20261207")
dev_inputs = list(rows(roster / "dev.inputs.jsonl"))
dev_targets = list(rows(roster / "dev.targets.jsonl"))
out["roster"] = {
    "path": str(roster),
    "manifest_sha256": sha(roster / "manifest.json"),
    "dev_inputs": {"path": str(roster / "dev.inputs.jsonl"), "sha256": sha(roster / "dev.inputs.jsonl"),
                    "rows": len(dev_inputs), "nodes": sorted({r.get("node") for r in dev_inputs})},
    "dev_targets": {"path": str(roster / "dev.targets.jsonl"), "sha256": sha(roster / "dev.targets.jsonl"),
                     "rows": len(dev_targets)},
    "dev_instance_overlap": len({r.get("instance") for r in dev_inputs} & {r.get("instance") for r in dev_targets}),
}
a3 = Path("/ceph/dwong/paperb_arms_frozen_20261208/artefacts/arms_t1_20261206/a3/A3")
out["a3"] = {
    "model": {"path": str(a3 / "model.txt"), "sha256": sha(a3 / "model.txt")},
    "calibration": {"path": str(a3 / "calibration.json"), "sha256": sha(a3 / "calibration.json")},
}
out["elapsed_cpu_s"] = round(time.process_time() - START, 3)
print(json.dumps(out, indent=1, sort_keys=True))
