"""r1_d3b_campaign_environment/v1 receipt.

Run with the signed campaign 3.11.12 interpreter, PYTHONPATH=shim:overlay,
from a clean code checkout (so r1 imports from cwd).  CPU only: metadata,
module origins, six offline tokenizers and the frozen A3 booster.  No label,
test proposal, evaluation value or sealed payload is read.
"""
import argparse
import hashlib
import importlib
import importlib.metadata as md
import json
import os
from pathlib import Path
import subprocess
import sys

EXPECTED = {
    "transformers": "5.19.0",
    "tokenizers": "0.23.3",
    "huggingface-hub": "2.2.0",
    "safetensors": "0.8.0",
    "lightgbm": "4.7.0",
    "narwhals": "2.29.0",
    "filelock": "4.2.4",
    "tqdm": "4.67.3",
}
MODULES = ("numpy", "scipy", "sklearn", "pandas", "tqdm", "filelock", "narwhals",
           "transformers", "tokenizers", "huggingface_hub", "safetensors", "lightgbm")


def sha_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def sha_file(path):
    return sha_bytes(Path(path).read_bytes())


def tree_sha256(directory):
    # Exact rev 7 environment-tree method: regular files, no __pycache__, sorted
    # NUL list piped through sha256sum.
    command = "find . -type f ! -path '*/__pycache__/*' -print0 | sort -z | xargs -0 sha256sum | sha256sum"
    return subprocess.check_output(["bash", "-o", "pipefail", "-c", command],
                                   cwd=directory).decode().split()[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--overlay", required=True)
    ap.add_argument("--a3", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--a3-receipt")
    args = ap.parse_args()

    overlay = Path(args.overlay)
    a3 = Path(args.a3)
    out = {
        "schema": "r1_d3b_campaign_environment/v1",
        "host": os.uname().nodename,
        "user": os.environ.get("USER") or os.environ.get("LOGNAME"),
        "python": sys.version.split()[0],
        "executable": sys.executable,
        "executable_sha256": sha_file(sys.executable),
        "pythonpath": os.environ.get("PYTHONPATH"),
        "sys_path": sys.path,
        "overlay": {"path": str(overlay), "tree_sha256": tree_sha256(overlay), "distributions": {}},
        "modules": {},
        "tokenizers": {},
        "a3": {},
    }

    dists = sorted(md.distributions(path=[str(overlay)]), key=lambda d: d.metadata["Name"].lower())
    for dist in dists:
        name = dist.metadata["Name"]
        out["overlay"]["distributions"][name] = dist.version
    normalised = {name.lower().replace("_", "-"): version for name, version in
                  ((k, v) for k, v in out["overlay"]["distributions"].items())}
    if normalised != EXPECTED:
        raise SystemExit(f"overlay distributions differ: {normalised} != {EXPECTED}")

    for name in MODULES:
        module = importlib.import_module(name)
        dist = name.replace("_", "-")
        try:
            version = md.version(dist)
        except md.PackageNotFoundError:
            version = None
        out["modules"][name] = {
            "version": getattr(module, "__version__", "?"),
            "distribution_version": version,
            "file": getattr(module, "__file__", "?"),
        }

    from r1.c3.train.serialize import POOL, pool_tokenizers  # noqa: E402

    tokens = pool_tokenizers(local_files_only=True)
    for name, tokenizer in sorted(tokens.items()):
        out["tokenizers"][name] = {
            "class": type(tokenizer).__name__,
            "vocab_size": int(tokenizer.vocab_size),
            "len": int(len(tokenizer)),
        }
    if set(tokens) != set(POOL):
        raise SystemExit(f"tokenizer pool mismatch: {sorted(tokens)} != {sorted(POOL)}")

    from lightgbm import Booster  # noqa: E402
    import numpy as np  # noqa: E402

    booster = Booster(model_file=str(a3 / "model.txt"))
    features = booster.feature_name()
    zeros = np.zeros((2, len(features)), dtype=np.float64)
    pred = booster.predict(zeros)
    if pred.shape != (2, 12) or not np.isfinite(pred).all():
        raise SystemExit(f"unexpected A3 synthetic prediction shape {pred.shape}")
    out["a3"] = {
        "booster_sha256": sha_file(a3 / "model.txt"),
        "calibration_sha256": sha_file(a3 / "calibration.json"),
        "n_features": len(features),
        "prediction_shape": list(pred.shape),
        "row_sums": [float(x) for x in pred.sum(axis=1)],
        "finite": bool(np.isfinite(pred).all()),
    }

    if args.a3_receipt:
        receipt = Path(args.a3_receipt)
        if receipt.is_file():
            out["a3"]["reproduction_receipt_sha256"] = sha_file(receipt)

    Path(args.out).write_text(json.dumps(out, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: out[k] for k in ("python", "executable", "overlay", "a3")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
