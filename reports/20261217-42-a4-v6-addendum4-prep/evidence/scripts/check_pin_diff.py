#!/usr/bin/env python3
"""Check that a v7 pin refresh changed only the allowed leaf fields.

Usage: check_pin_diff.py OLD_FULL OLD_FIRST NEW_FULL NEW_FIRST EXPECTED_COMMIT OUT_JSON
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

ALLOWED = {
    "code_commit",
    "storage.checked_utc", "storage.free_bytes", "storage.free_entries",
    "durable_root_storage.checked_utc", "durable_root_storage.free_bytes",
    "durable_root_storage.free_entries",
}


def flatten(value, prefix=""):
    out = {}
    if isinstance(value, dict):
        for key, item in value.items():
            out.update(flatten(item, f"{prefix}.{key}" if prefix else str(key)))
    else:
        out[prefix] = value
    return out


def diff(old_path: Path, new_path: Path, expected: str, label: str) -> dict:
    old_doc = json.loads(old_path.read_text())
    new_doc = json.loads(new_path.read_text())
    old, new = flatten(old_doc), flatten(new_doc)
    if set(old) != set(new):
        raise SystemExit(f"STOP: {label}: pin leaf keys differ: "
                         f"missing={sorted(set(old) - set(new))[:8]} "
                         f"extra={sorted(set(new) - set(old))[:8]}")
    changed = sorted(k for k in old if old[k] != new[k])
    unexpected = [k for k in changed if k not in ALLOWED]
    if unexpected:
        raise SystemExit(f"STOP: {label}: unexpected pin fields changed: {unexpected}")
    if new.get("code_commit") != expected:
        raise SystemExit(f"STOP: {label}: code_commit is {new.get('code_commit')} != {expected}")
    if "code_commit" not in changed:
        raise SystemExit(f"STOP: {label}: code_commit did not change")
    return {
        "file": label,
        "changed": {k: {"old": old[k], "new": new[k]} for k in changed},
        "unchanged_scientific": "all other leaf fields equal",
    }


def main() -> int:
    if len(sys.argv) != 7:
        raise SystemExit("usage: check_pin_diff.py OLD_FULL OLD_FIRST NEW_FULL NEW_FIRST EXPECTED OUT_JSON")
    old_full, old_first, new_full, new_first, expected, out_path = sys.argv[1:7]
    if len(expected) != 40 or any(c not in "0123456789abcdef" for c in expected):
        raise SystemExit("STOP: expected commit is not a full lowercase hex commit")
    doc = {
        "expected_commit": expected,
        "allowed_fields": sorted(ALLOWED),
        "diffs": [
            diff(Path(old_full), Path(new_full), expected, "pins-full.json"),
            diff(Path(old_first), Path(new_first), expected, "pins-first-pair.json"),
        ],
    }
    text = json.dumps(doc, indent=1, sort_keys=True) + "\n"
    Path(out_path).write_text(text)
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
