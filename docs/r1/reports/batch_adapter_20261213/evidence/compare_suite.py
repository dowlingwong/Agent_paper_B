#!/usr/bin/env python3
"""Compare two pytest -q failure/error sets by test ID.

Base side: the whole-suite capture (includes test_c3_a4_freeze.py).
Tip side: part A (everything except test_c3_a4_freeze.py) plus part B
(test_c3_a4_freeze.py alone), each captured raw.

Only the outcome IDs are compared; pass/skip counts are reported from the
captured summary lines. A message suffix after " - " is stripped so a changed
failure message cannot create a false "new" ID.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

SUMMARY = re.compile(
    r"^(?P<failed>\d+) failed, (?P<passed>\d+) passed"
    r"(?:, (?P<skipped>\d+) skipped)?"
    r"(?:, \d+ warnings?)?"
    r"(?:, (?P<errors>\d+) errors?)?"
    r" in (?P<seconds>[0-9.]+)s"
)


def outcome_ids(paths: list[Path]) -> tuple[set[str], set[str], list[str]]:
    failed: set[str] = set()
    errored: set[str] = set()
    summaries: list[str] = []
    for path in paths:
        for line in path.read_text(errors="replace").splitlines():
            if line.startswith("FAILED "):
                ident = line[len("FAILED "):].split(" - ", 1)[0].strip()
                failed.add(ident)
            elif line.startswith("ERROR "):
                ident = line[len("ERROR "):].split(" - ", 1)[0].strip()
                errored.add(ident)
            elif SUMMARY.match(line):
                summaries.append(line.strip())
    return failed, errored, summaries


def main() -> int:
    if len(sys.argv) < 4:
        print(__doc__)
        print("usage: suite-compare.py BASE_LOG TIP_PART... --base-extra PART...", file=sys.stderr)
        return 2
    sep = sys.argv.index("--") if "--" in sys.argv else len(sys.argv)
    base_paths = [Path(p) for p in sys.argv[1:sep]]
    tip_paths = [Path(p) for p in sys.argv[sep + 1:]] if sep < len(sys.argv) else []
    if not tip_paths:
        return 2
    base_f, base_e, base_s = outcome_ids(base_paths)
    tip_f, tip_e, tip_s = outcome_ids(tip_paths)
    b = base_f | base_e
    t = tip_f | tip_e
    new = sorted(t - b)
    gone = sorted(b - t)
    print("BASE summaries:", *base_s, sep="\n  ")
    print("TIP summaries:", *tip_s, sep="\n  ")
    print(f"BASE failure IDs: {len(base_f)}; base error IDs: {len(base_e)}; union {len(b)}")
    print(f"TIP  failure IDs: {len(tip_f)}; tip  error IDs: {len(tip_e)}; union {len(t)}")
    print(f"NEW ON TIP ({len(new)}):")
    for ident in new:
        print("  +", ident)
    print(f"ONLY ON BASE ({len(gone)}):")
    for ident in gone:
        print("  -", ident)
    print("VERDICT:", "PASS (no new failure or error ID)" if not new else "FAIL (new IDs)")
    return 0 if not new else 1


if __name__ == "__main__":
    raise SystemExit(main())
