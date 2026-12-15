#!/usr/bin/env python3
"""Engineering node preflight: start the staged frozen worker, train the fixed budget, stop before any
logits/metric request.  Reads only training data (CIFAR's frozen worker loads its evaluation arrays into
memory exactly as in a campaign); never requests a validation or test metric.  Engineering only."""
from __future__ import annotations

import json
import os
import sys
import time

NODE_DIR = os.environ["NODE_DIR"]
NODE_KIND = os.environ["NODE_KIND"]
BUDGET = int(os.environ.get("MEASURE_BUDGET", "1950"))
SEED = int(os.environ.get("MEASURE_TRAIN_SEED", "0"))
SPLIT_SEED = int(os.environ.get("MEASURE_SPLIT_SEED", "0"))
VAL_SIZE = int(os.environ.get("MEASURE_VAL_SIZE", "5000"))

sys.path.insert(0, NODE_DIR)
sys.argv[0] = os.path.join(NODE_DIR, "run_fixed_budget.py")
import numpy as np  # noqa: E402
import ar_parent as P  # noqa: E402

started = time.time()
print(json.dumps({"event": "start", "kind": NODE_KIND, "seed": SEED, "split_seed": SPLIT_SEED,
                  "budget": BUDGET, "node_dir": NODE_DIR,
                  "time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}), flush=True)
worker = P.start_worker()
try:
    if NODE_KIND == "mlab_cifar10":
        import ar_data  # noqa: E402
        data_dir = ar_data.data_dir_of(os.path.join(NODE_DIR, "run_fixed_budget.py"))
        train_y = np.load(data_dir / "train_y.npy").astype(np.int64)
        perm = np.random.RandomState(SPLIT_SEED).permutation(len(train_y))
        val_idx, tr_idx = perm[:VAL_SIZE], perm[VAL_SIZE:]
        P.call(worker, "train", {"budget": BUDGET, "train_seed": SEED},
               {"train_idx": tr_idx.astype(np.int64), "val_idx": val_idx.astype(np.int64)})
    elif NODE_KIND == "mlgym_breakout_minatar":
        P.call(worker, "train", {"budget": BUDGET, "train_seed": SEED})
    else:
        raise SystemExit(f"unknown node kind {NODE_KIND!r}")
    trained = time.time()
finally:
    P.stop_worker(worker)
print(json.dumps({"event": "done", "kind": NODE_KIND, "seed": SEED, "budget": BUDGET,
                  "train_seconds": round(trained - started, 3),
                  "total_seconds": round(time.time() - started, 3)}), flush=True)
