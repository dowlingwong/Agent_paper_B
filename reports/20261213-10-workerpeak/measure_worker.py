#!/usr/bin/env python3
"""compute/20261213-10 worker-peak engineering measurement (no campaign, no proposer, no sidecar).

Starts the real frozen worker of the staged mlgym_fmnist node through ar_parent, trains exactly the
node's fixed 9,380-step budget, and stops it before any logits/evaluation request.  Reads train data
only (the worker itself loads its evaluation tensors, exactly as it does in a campaign); never requests
a test metric.  The torch peak is printed by sitecustomize.py in the worker at exit.
"""
from __future__ import annotations

import json
import os
import sys
import time

NODE = "/home/dowling/r1_tracks/d3c_smoke_20261213a/node/mlgym_fmnist"
BUDGET = int(os.environ.get("MEASURE_BUDGET", "9380"))
VAL_SIZE = 6000
sys.path.insert(0, NODE)
sys.argv[0] = os.path.join(NODE, "run_fixed_budget.py")  # ar_parent locates ar_worker.py beside argv[0]

import numpy as np  # noqa: E402
import ar_data  # noqa: E402
import ar_parent as P  # noqa: E402

seed = int(os.environ.get("MEASURE_TRAIN_SEED", "0"))
split_seed = int(os.environ.get("MEASURE_SPLIT_SEED", "0"))
data_dir = ar_data.data_dir_of(os.path.join(NODE, "run_fixed_budget.py"))
train_y = np.load(data_dir / "train_y.npy").astype(np.int64)
perm = np.random.RandomState(split_seed).permutation(len(train_y))
val_idx, tr_idx = perm[:VAL_SIZE], perm[VAL_SIZE:]
started = time.time()
print(json.dumps({"event": "start", "seed": seed, "split_seed": split_seed, "budget": BUDGET,
                  "n_train": int(len(tr_idx)), "n_val": int(len(val_idx)),
                  "node": NODE, "time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}), flush=True)
worker = P.start_worker()
P.call(worker, "train", {"budget": BUDGET, "train_seed": seed},
       {"train_idx": tr_idx.astype(np.int64), "val_idx": val_idx.astype(np.int64)})
trained = time.time()
P.stop_worker(worker)
print(json.dumps({"event": "done", "seed": seed, "budget": BUDGET,
                  "train_seconds": round(trained - started, 3),
                  "total_seconds": round(time.time() - started, 3)}), flush=True)
