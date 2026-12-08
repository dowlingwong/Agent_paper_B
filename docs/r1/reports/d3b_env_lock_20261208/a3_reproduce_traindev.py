"""M1 successor (m6): recompute the frozen A3 calibrated predictions on train/dev rows only.

Engineering only, CPU only.  Scored train/dev only; the feature tables were loaded in full,
as in the A3 fit; no labels read.  Reads the released gate-source proposal tables
(label-free by construction) and the frozen A3 booster/calibration/predictions, then
restricts the target rows to the P3 train and dev instances.  No evaluation value or
sealed payload is read.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

W = Path("/data1/zli538/paperb_d3b_smoke_20261208/env-lock-20261208b")
A3_DIR = W / "a3_repro/arms_t1_20261206/a3/A3"
TABLES = {"sweep1": W / "a3_tables/sweep1",
          "sweep2": W / "a3_tables/sweep2",
          "g5": W / "a3_tables/g5"}
REPO = Path("/data1/zli538/paperb_d3b_dev_replay_20261208/code-64e45a3e")
sys.path.insert(0, str(REPO))

from r1.c3 import arms_freeze  # noqa: E402
from r1.c3 import p3_split  # noqa: E402
from r1.c3.d3 import learned  # noqa: E402

entry = json.loads((A3_DIR / "arm_entry.json").read_text())
record = {"schema": "r1_c3_arms_frozen/v1", "arms": {"A3": entry}}
record_md = W / "A3_ENGINEERING_RECORD.md"
record_md.write_text("# Engineering-only A3 record (not the signed arms-frozen record)\n\n"
                     "```json\n" + json.dumps(record, indent=1) + "\n```\n")
record_sha = hashlib.sha256(record_md.read_bytes()).hexdigest()

prior = learned.load_a3(record_md, record_sha, W / "a3_repro")
tables = {name: arms_freeze.load_table_rows(path) for name, path in TABLES.items()}
all_targets = [row for name in sorted(tables) if name in arms_freeze.B.GATE_SOURCES
               for row in tables[name]]

assign = p3_split.assignment(p3_split.load(p3_split.V2_PATH))
all_splits = {row["proposal_id"]: p3_split.split_of(assign, row["instance"]) for row in all_targets}
targets = [row for row in all_targets if all_splits[row["proposal_id"]] in ("train", "dev")]
P = prior.arm.predict(targets)

committed = json.loads((A3_DIR / "predictions.json").read_text())["predictions"]
ids = [row["proposal_id"] for row in targets]
if len(ids) != len(set(ids)):
    raise SystemExit("duplicate proposal id in the target rows")
if not set(ids) <= set(committed):
    missing = sorted(set(ids) - set(committed))[:5]
    raise SystemExit(f"target/committed key mismatch: missing={missing}")

deltas = []
exact = 0
for row, p in zip(targets, P):
    ref = np.asarray(committed[row["proposal_id"]], dtype=np.float64)
    d = float(np.max(np.abs(np.asarray(p, dtype=np.float64) - ref)))
    deltas.append(d)
    if d == 0.0:
        exact += 1

split_counts = {s: sum(1 for v in all_splits.values() if v == s) for s in ("train", "dev", "test")}
out = {"python": sys.version.split()[0],
       "record_sha256": record_sha,
       "restriction": {"included": ["train", "dev"], "excluded": ["test"],
                       "split_file": p3_split.V2_REL,
                       "split_sha256": p3_split.P3_SPLIT_V2_SHA256},
       "all_gate_source_rows": len(all_targets),
       "all_gate_source_split_counts": split_counts,
       "n_targets": len(targets),
       "a3": {"booster_sha256": hashlib.sha256((A3_DIR / "model.txt").read_bytes()).hexdigest(),
              "calibration_sha256": hashlib.sha256((A3_DIR / "calibration.json").read_bytes()).hexdigest(),
              "predictions_sha256": hashlib.sha256((A3_DIR / "predictions.json").read_bytes()).hexdigest(),
              "prior_digest": prior.digest},
       "gate_sources": sorted(arms_freeze.B.GATE_SOURCES),
       "table_rows": {name: len(rows) for name, rows in tables.items()},
       "exact_rows": exact, "max_abs_diff": max(deltas),
       "n_over_1e_12": sum(d > 1e-12 for d in deltas),
       "n_nonzero_rows": sum(d > 0 for d in deltas),
       "min_nonzero_diff": min([d for d in deltas if d > 0], default=0.0),
       "max_nonzero_diff": max([d for d in deltas if d > 0], default=0.0),
       "distinct_diffs": sorted({float(d) for d in deltas})[:10],
       "distinct_diffs_rounded15": sorted({round(d, 15) for d in deltas})[:10],
       "sys_path": sys.path}
print(json.dumps(out, indent=1, sort_keys=True))
