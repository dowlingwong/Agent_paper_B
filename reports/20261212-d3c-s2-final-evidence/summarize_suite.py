#!/usr/bin/env python3
"""Build the final D.3c S2 matched-suite summary from retained logs."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TIP_COMMIT = sys.argv[1]


def summary(log: str):
    for line in reversed(log.splitlines()):
        match = re.search(r"(\d+) failed, (\d+) passed, (\d+) skipped, (\d+) warnings?, (\d+) errors?", line)
        if match:
            return {key: int(match.group(i + 1)) for i, key in enumerate(
                ("failed", "passed", "skipped", "warnings", "errors"))}
    raise SystemExit("no pytest summary")


def failure_ids(log: str):
    return sorted(set(re.findall(r"^(?:FAILED|ERROR) (\S+)", log, flags=re.M)))


base_log_path = ROOT / "base-full.log"
tip_log_path = ROOT / "tip-full.log"
base_log = base_log_path.read_text(errors="replace")
tip_log = tip_log_path.read_text(errors="replace")
base_ids = failure_ids(base_log)
tip_ids = failure_ids(tip_log)
result = {
    "schema": "d3c_s2_matched_full_suite/v1",
    "command": "python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests",
    "base_commit": "33e4625f6af8b04a4745f08508b0440cef783d47",
    "tip_commit": TIP_COMMIT,
    "base_log_sha256": hashlib.sha256(base_log_path.read_bytes()).hexdigest(),
    "tip_log_sha256": hashlib.sha256(tip_log_path.read_bytes()).hexdigest(),
    "environment": {"python": "3.11.5", "pytest": "7.4.0", "lightgbm": "absent",
                    "fresh_tmpdir_per_lane": True, "one_thread_blas_openmp": True, "serial": True},
    "base": summary(base_log),
    "tip": summary(tip_log),
    "base_failure_error_ids": base_ids,
    "tip_failure_error_ids": tip_ids,
    "new_failure_error_ids": sorted(set(tip_ids) - set(base_ids)),
    "missing_failure_error_ids": sorted(set(base_ids) - set(tip_ids)),
    "zero_new_failures": not (set(tip_ids) - set(base_ids)),
}
(ROOT / "base-failure-ids.txt").write_text("".join(value + "\n" for value in base_ids))
(ROOT / "tip-failure-ids.txt").write_text("".join(value + "\n" for value in tip_ids))
(ROOT / "suite-summary.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
print(json.dumps({key: result[key] for key in ("base", "tip", "new_failure_error_ids",
                                               "missing_failure_error_ids", "zero_new_failures")}, indent=2))
