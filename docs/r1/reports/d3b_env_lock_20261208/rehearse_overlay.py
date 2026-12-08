"""Scratch rehearsal for the proposed D.3b 8-package overlay (no signed env change).

Run with the campaign 3.11.12 interpreter, shim and overlay on PYTHONPATH.
Prints one JSON object; reads only package metadata, the staged tokenizer cache and
the frozen A3 booster.  No label, test proposal, evaluation value or sealed payload.
"""
import hashlib
import importlib
import importlib.metadata as md
import importlib.util
import json
import os
import re
import sys

OVERLAY = "/data1/zli538/paperb_d3b_smoke_20261208/env-lock-20261208b/overlay"
SHIM = "/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada"
REPO = "/data1/zli538/paperb_d3b_dev_replay_20261208/code-64e45a3e"
A3 = "/data1/zli538/paperb_d3b_smoke_20261208/env-lock-20261208b/a3_repro/arms_t1_20261206/a3/A3"

MODULES = ("numpy", "scipy", "sklearn", "pandas", "tqdm", "filelock", "narwhals",
           "transformers", "tokenizers", "huggingface_hub", "safetensors", "lightgbm")


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


out = {"python": sys.version.split()[0], "executable": sys.executable,
       "pythonpath": os.environ.get("PYTHONPATH"), "sys_path": sys.path,
       "modules": {}, "tokenizers": {}, "a3": {}, "requirements": {}}

for name in MODULES:
    module = importlib.import_module(name)
    dist = name.replace("_", "-")
    try:
        version = md.version(dist)
    except md.PackageNotFoundError:
        version = None
    out["modules"][name] = {"version": getattr(module, "__version__", "?"),
                            "distribution_version": version,
                            "file": getattr(module, "__file__", "?")}

from r1.c3.train.serialize import POOL, pool_tokenizers  # noqa: E402

tokens = pool_tokenizers(local_files_only=True)
for name, tokenizer in sorted(tokens.items()):
    out["tokenizers"][name] = {"class": type(tokenizer).__name__,
                               "vocab_size": int(tokenizer.vocab_size),
                               "len": int(len(tokenizer))}
if set(tokens) != set(POOL):
    raise SystemExit(f"tokenizer pool mismatch: {sorted(tokens)} != {sorted(POOL)}")

from lightgbm import Booster  # noqa: E402
import numpy as np  # noqa: E402

booster = Booster(model_file=f"{A3}/model.txt")
features = booster.feature_name()
zeros = np.zeros((2, len(features)), dtype=np.float64)
pred = booster.predict(zeros)
if pred.shape != (2, 12) or not np.isfinite(pred).all():
    raise SystemExit(f"unexpected A3 synthetic prediction shape {pred.shape}")
out["a3"] = {"booster_sha256": sha(f"{A3}/model.txt"),
             "calibration_sha256": sha(f"{A3}/calibration.json"),
             "n_features": len(features), "features": features,
             "prediction_shape": list(pred.shape),
             "row_sums": [float(x) for x in pred.sum(axis=1)],
             "finite": bool(np.isfinite(pred).all())}

# Declared-requirement audit of the overlay distributions only.
def norm(name):
    return re.sub(r"[-_.]+", "-", name).lower()

provided = {norm(d.metadata["Name"]) for d in md.distributions(path=[OVERLAY])}
for dist in sorted(md.distributions(path=[OVERLAY]), key=lambda d: d.metadata["Name"].lower()):
    unmet = []
    for raw in dist.requires or []:
        if "extra ==" in raw:
            continue
        req = re.match(r"\s*([A-Za-z0-9_.-]+)", raw).group(1)
        if norm(req) in provided:
            continue
        if importlib.util.find_spec(req.replace("-", "_").replace(".", "_")) is not None:
            continue
        unmet.append(raw)
    out["requirements"][dist.metadata["Name"]] = unmet

print(json.dumps(out, indent=1, sort_keys=True))
