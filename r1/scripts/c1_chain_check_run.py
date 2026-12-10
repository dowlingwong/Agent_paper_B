"""Run the label-free C1 chain check with the A§7.1 input pins checked first.

This wrapper adds the coordinator's C2 run-condition without changing
``r1.c3.c1_rates``: both proposal tables must match the signed A§7.1 hashes, and
every supplied train/dev receipt must match its published hash and bind the same
proposal-table hash.  Only then is ``c1_rates chain-check`` invoked.  A metadata
run record is written beside the resulting receipt; it contains hashes and counts
only, never label or evaluation values.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from r1.c3 import c1_rates

PROPOSAL_PINS = {
    "sweep1": "b713c42338c42cea6991ee8ac8e598183fc79c22aeef6a2e8539c7f971dd57c4",
    "sweep2": "379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9",
}
RECEIPT_PINS = {
    "sweep1": "f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1",
    "sweep2": "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c",
}


def _sha(path: Path) -> str:
    return c1_rates._sha_file(path)


def verify_inputs(binding: Any) -> dict:
    """Check the signed table/receipt pins before any chain-check output exists."""
    checked_tables: dict[str, dict[str, str]] = {}
    checked_receipts: dict[str, dict[str, str]] = {}
    for source in ("sweep1", "sweep2"):
        table = Path(binding.sources[source]["table_dir"]) / "proposals.jsonl"
        digest = _sha(table)
        if digest != PROPOSAL_PINS[source]:
            raise c1_rates.C1Refusal(f"{source}: proposal table differs from the A§7.1 pin")
        checked_tables[source] = {"path": str(table), "sha256": digest}
        traindev = binding.receipts.get(source, {}).get("traindev")
        if traindev is None:
            if source == "sweep2":
                raise c1_rates.C1Refusal("sweep2: the pinned train/dev receipt is required")
            continue
        receipt_path = Path(traindev["path"])
        receipt_digest = _sha(receipt_path)
        if receipt_digest != RECEIPT_PINS[source] or receipt_digest != traindev.get("sha256"):
            raise c1_rates.C1Refusal(f"{source}: train/dev receipt differs from its published pin")
        receipt = c1_rates._read_json(receipt_path, f"{source} train/dev receipt")
        inputs = receipt.get("inputs") if isinstance(receipt, dict) else None
        if not isinstance(inputs, dict) or inputs.get("proposals_sha256") != PROPOSAL_PINS[source]:
            raise c1_rates.C1Refusal(f"{source}: receipt does not bind the A§7.1 proposal table")
        checked_receipts[source] = {"path": str(receipt_path), "sha256": receipt_digest}
    return {
        "schema": "r1_c1_chain_check_run/v1",
        "binding_sha256": binding.sha256,
        "c1_rates_sha256": _sha(Path(c1_rates.__file__)),
        "runner_sha256": _sha(Path(__file__)),
        "proposal_tables": checked_tables,
        "traindev_receipts": checked_receipts,
        "label_values_read": False,
        "evaluation_values_read": False,
    }


def _write_run_record(out_dir: Path, record: dict, return_code: int) -> dict:
    chain_path = out_dir / "chain_check.json"
    sums_path = out_dir / "SHA256SUMS"
    record.update(
        {
            "return_code": return_code,
            "chain_check": {"path": str(chain_path), "sha256": _sha(chain_path)},
            "sha256sums": {"path": str(sums_path), "sha256": _sha(sums_path)},
        }
    )
    data = (json.dumps(record, indent=1, sort_keys=True) + "\n").encode("utf-8")
    path = out_dir / "run_record.json"
    with path.open("xb") as handle:
        handle.write(data)
    return {"path": str(path), "sha256": hashlib.sha256(data).hexdigest()}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binding", required=True, type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    binding = c1_rates.load_binding(args.binding)
    record = verify_inputs(binding)
    if args.out_dir.exists():
        raise c1_rates.C1Refusal(f"output directory already exists: {args.out_dir}")
    return_code = c1_rates.main(["chain-check", "--binding", str(args.binding), "--out-dir", str(args.out_dir)])
    if return_code not in (0, 2):
        return return_code
    written = _write_run_record(args.out_dir, record, return_code)
    print(json.dumps({"run_record": written, "return_code": return_code}, sort_keys=True))
    return return_code


if __name__ == "__main__":
    raise SystemExit(main())
