#!/usr/bin/env python3
"""Synthetic CPU harness for the -77 addendum 8 interruption checks.

Substitutions (documented in the receipts): the deployed pilot CLI
(``r1.c3.sgd_dl_pilot.main``), restore code, config/record/trace writes, root
loop and error handling all run unchanged; only the data loader is replaced by
an in-memory synthetic tensor fixture, plus a store hook that pauses at the
chosen kill point and writes a ready marker.  No CIFAR data, official test set,
GPU or network is touched.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("case", choices=("normal", "midroot", "completion", "between", "watchdog"))
    parser.add_argument("--repo", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--roots", type=int, default=6)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--train-dir", type=Path, required=True)
    parser.add_argument("--ready-file", type=Path, default=None)
    parser.add_argument("--n-train", type=int, default=512)
    parser.add_argument("--n-val", type=int, default=64)
    args = parser.parse_args()

    sys.path.insert(0, args.repo)
    import torch  # noqa: F401 - imported for the synthetic tensors
    from r1.c3 import sgd_dl_pilot as P
    from r1.c3 import sgd_dl_restore as S

    n_train, n_val = args.n_train, args.n_val
    x = torch.randint(0, 256, (n_train + n_val, 3, 32, 32), dtype=torch.uint8,
                      generator=torch.Generator().manual_seed(17))
    y = torch.arange(n_train + n_val, dtype=torch.long) % 10

    def fake_training(directory, split="train"):
        if split != "train":
            raise PermissionError("synthetic CPU fixture denies the test split")
        return (x[:n_train], y[:n_train], x[n_train:], y[n_train:]), {
            "synthetic": True, "split": [n_train, n_val], "files": {"synthetic_fixture": "in-memory"},
        }

    S.load_training = fake_training
    orig_store = S.store
    ready = args.ready_file

    if args.case == "completion":
        def store_hook(path, payload):
            path = Path(path)
            if path.name == "root_record.json" and path.parent.name == "root-0":
                # Simulate a kill while root_record.json is being published:
                # write a truncated non-atomic record, then pause for the driver.
                path.write_bytes(payload[: max(1, len(payload) // 2)])
                if ready is not None:
                    ready.write_text("truncated_root_record_written\n")
                time.sleep(120)
                return
            return orig_store(path, payload)
        S.store = store_hook
    elif args.case == "between":
        def store_hook(path, payload):
            path = Path(path)
            result = orig_store(path, payload)
            if path.name == "complete.json" and path.parent.name == "root-0":
                if ready is not None:
                    ready.write_text("root0_complete_before_root1\n")
                time.sleep(120)
            return result
        S.store = store_hook
    elif args.case in ("midroot", "watchdog"):
        def store_hook(path, payload):
            path = Path(path)
            result = orig_store(path, payload)
            if path.name == "prefix-1.json" and path.parent.name == "root-0" and ready is not None \
                    and not ready.exists():
                ready.write_text("root0_prefix1_written_mid_epoch\n")
            return result
        S.store = store_hook
    elif args.case != "normal":
        raise SystemExit(f"unknown case {args.case}")

    argv = ["run", "--device", "cpu", "--train-dir", str(args.train_dir),
            "--out", str(args.out), "--roots", str(args.roots),
            "--commit", args.commit]
    return P.main(argv)


if __name__ == "__main__":
    raise SystemExit(main())
