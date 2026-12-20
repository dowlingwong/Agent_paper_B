#!/usr/bin/env python3
"""§4F add. 86 S2/S3: print the digests a production lane-service spec binds.

    python3 -B tools/b4f_tree_digest.py --tree <dir> [--tree <dir> ...] [--file <path> ...]

Prints one JSON object ``{"trees_sha256": {...}, "files_sha256": {...}}`` with absolute paths, using
the same ``b4f_tree_sha256/v1`` and file SHA-256 rules that ``b4f_lane_services.verify_pins``
re-checks before every spawn. Read-only.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from r1.c3 import b4f_lane_services as LS  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tree", action="append", default=[])
    ap.add_argument("--file", action="append", default=[])
    args = ap.parse_args(argv)
    if not args.tree and not args.file:
        ap.error("give at least one --tree or --file")
    out = {"schema": LS.TREE_SCHEMA,
           "trees_sha256": {os.path.abspath(t): LS.tree_sha256(t) for t in args.tree},
           "files_sha256": {os.path.abspath(f): LS.file_sha256(f) for f in args.file}}
    print(json.dumps(out, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
