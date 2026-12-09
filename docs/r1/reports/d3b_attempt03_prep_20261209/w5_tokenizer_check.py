#!/usr/bin/env python3
"""W5: hash the six pinned tokenizer snapshots exactly as d3b_smoke.snapshot_tokenizers does.

Reads an offline `HF_HUB_CACHE` root, not a model.  Prints PASS/FAIL per
tokenizer and the differing file names only; it never reads a prompt,
metric, proposal or label value.
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import sys
from pathlib import Path

# Mirrors r1/c3/train/serialize.py:TOKENIZER_FILES at the signed pin.
TOKENIZER_FILES = ["tokenizer*", "*/tokenizer*", "vocab.json", "merges.txt", "special_tokens_map.json",
                   "added_tokens.json", "chat_template.jinja", "config.json"]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def check(cache: Path, expected: dict) -> dict:
    report = {}
    for name, item in expected.items():
        snapshot = cache / ("models--" + item["repo"].replace("/", "--")) / "snapshots" / item["revision"]
        base = snapshot / item["subfolder"] if item["subfolder"] else snapshot
        if not base.is_dir():
            report[name] = {"pass": False, "reason": "snapshot directory missing"}
            continue
        got = {}
        for path in sorted(base.iterdir()):
            if path.is_file() and any(fnmatch.fnmatch(path.name, pattern) for pattern in TOKENIZER_FILES):
                got[path.name] = sha256_file(path)
        want = item["file_sha256"]
        report[name] = {
            "pass": got == want,
            "missing": sorted(set(want) - set(got)),
            "unexpected": sorted(set(got) - set(want)),
            "different": sorted(key for key in set(got) & set(want) if got[key] != want[key]),
        }
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", required=True, type=Path, help="HF_HUB_CACHE (…/hf/hub)")
    parser.add_argument("--expected", required=True, type=Path, help="tokenizers-expected.json")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    expected = json.loads(args.expected.read_text())
    report = check(args.cache, expected)
    ok = all(item["pass"] for item in report.values())
    args.out.write_text(json.dumps({"cache": str(args.cache), "pass": ok, "tokenizers": report}, indent=1, sort_keys=True) + "\n")
    for name, item in report.items():
        detail = "" if item["pass"] else f" {item}"
        print(f"{name}: {'PASS' if item['pass'] else 'FAIL'}{detail}")
    print("W5_PASS" if ok else "W5_FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
