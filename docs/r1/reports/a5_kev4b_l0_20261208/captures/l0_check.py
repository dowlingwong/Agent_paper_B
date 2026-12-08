"""A5 L0: per-batch maxima and bit-exact row indices vs the sealed Phase-2 logits.

Host CPU only. Reads the four probe legs' private saved logits and the sealed
pred_val_logits.npy. Prints logits aggregates only; no labels, no predictions file.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

SEALED = Path("/data1/zli538/paperb_p4_phase2_20261206/out/trackp-p4-p2-a5-20261206-a/full/pooled/kev-4b-lr0.0001-s0/attempt-02/stage_s/pred_val_logits.npy")
SEALED_SHA256 = "10251774f6493a45fc3eb390ec3dc11ac1ae76d704b935bce858ebfe5a3af7be"
DIAG = Path("/data1/zli538/paperb_p4_phase2_20261206/trackp-p4-p2-a5-dev-diagnostics-20261208")
LEGS = {
    "fresh-a": DIAG / "A5-fresh-a/attempt-01",
    "fresh-b": DIAG / "A5-fresh-b/attempt-01",
    "original-card": DIAG / "A5-original-card/attempt-01",
    "phase2-path": DIAG / "A5-phase2-path/attempt-01",
}
N_ROWS = 371
BATCH = 16


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    arr = np.load(path, allow_pickle=False)
    if arr.dtype != np.dtype("float32") or arr.shape != (N_ROWS, 12):
        raise SystemExit(f"{path}: unexpected {arr.dtype} {arr.shape}")
    if not np.isfinite(arr).all():
        raise SystemExit(f"{path}: non-finite")
    return arr


def main():
    out = {
        "schema": "trackp_p4_a5_l0_check/v1",
        "sealed": {"path": str(SEALED), "sha256": sha(SEALED), "expected_sha256": SEALED_SHA256},
        "n_rows": N_ROWS, "batch": BATCH,
        "legs": {}, "pass_checks": {},
    }
    if out["sealed"]["sha256"] != SEALED_SHA256:
        raise SystemExit("sealed logits sha256 mismatch")
    sealed = load(SEALED)
    for name, d in LEGS.items():
        first = load(d / "logits-1.npy")
        delta = np.abs(first.astype(np.float64) - sealed.astype(np.float64))
        equal = np.all(first.view(np.uint32) == sealed.view(np.uint32), axis=1)
        out["legs"][name] = {
            "logits_sha256": sha(d / "logits-1.npy"),
            "max_abs_logit_error": float(delta.max()),
            "bit_identical_rows": int(equal.sum()),
            "bit_identical_row_indices": [int(i) for i in np.flatnonzero(equal)],
            "per_batch_max_abs_logit_error": [
                float(delta[i:i + BATCH].max()) for i in range(0, N_ROWS, BATCH)
            ],
        }
        second = d / "logits-2.npy"
        if second.exists():
            two = load(second)
            same = np.array_equal(first.view(np.uint32), two.view(np.uint32))
            out["pass_checks"][name] = {
                "logits_2_sha256": sha(second),
                "pass1_vs_pass2_bit_identical": bool(same),
                "pass1_vs_pass2_max_abs_logit_error": float(
                    np.abs(first.astype(np.float64) - two.astype(np.float64)).max()),
            }
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
