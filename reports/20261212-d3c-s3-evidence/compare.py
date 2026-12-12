#!/usr/bin/env python3
"""Compare the D3c S3 full-suite tip with the same-base P0 lane."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE_IDS = Path("/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/p0-evidence/full-suite/base-continue-failure-ids.txt")
BASE_LOG = Path("/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/p0-evidence/full-suite/base-continue.log")
TIP_LOG = ROOT / "tip-final.log"
TIP_COMMIT = "982a1779bd50599fb3e0120563c7f978daab90a5"


def summary(log: str):
    for line in reversed(log.splitlines()):
        match = re.search(r"(\d+) failed, (\d+) passed, (\d+) skipped, (\d+) warnings?, (\d+) errors?", line)
        if match:
            return {key: int(match.group(i + 1)) for i, key in enumerate(
                ("failed", "passed", "skipped", "warnings", "errors"))}
    raise SystemExit("no pytest summary")


base_ids = sorted(set(BASE_IDS.read_text().splitlines()))
tip_log = TIP_LOG.read_text(errors="replace")
tip_ids = sorted(set(re.findall(r"^(?:FAILED|ERROR) (\S+)", tip_log, flags=re.M)))
(ROOT / "tip-final-failure-ids.txt").write_text("\n".join(tip_ids) + ("\n" if tip_ids else ""))
result = {
    "schema": "d3c_s3_matched_full_suite/v1",
    "command": "python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests",
    "base_commit": "33e4625f6af8b04a4745f08508b0440cef783d47",
    "tip_commit": TIP_COMMIT,
    "base_reused_from": str(BASE_LOG),
    "base_sha256": hashlib.sha256(BASE_LOG.read_bytes()).hexdigest(),
    "tip_log_sha256": hashlib.sha256(TIP_LOG.read_bytes()).hexdigest(),
    "environment": {"python": "3.11.5", "pytest": "7.4.0", "harness": "9bb416805175149eb87b71f28d77530572aa4bce",
                    "lightgbm": "absent", "fresh_tmpdir_per_lane": True, "serial": True},
    "base": summary(BASE_LOG.read_text(errors="replace")),
    "tip": summary(tip_log),
    "base_failure_error_ids": base_ids,
    "tip_failure_error_ids": tip_ids,
    "new_failure_error_ids": sorted(set(tip_ids) - set(base_ids)),
    "missing_failure_error_ids": sorted(set(base_ids) - set(tip_ids)),
    "zero_new_failures": not (set(tip_ids) - set(base_ids)),
}
(ROOT / "suite-summary.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
print(json.dumps({key: result[key] for key in ("base", "tip", "new_failure_error_ids",
                                               "missing_failure_error_ids", "zero_new_failures")}, indent=2))
