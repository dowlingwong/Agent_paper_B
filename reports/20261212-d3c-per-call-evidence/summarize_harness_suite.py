#!/usr/bin/env python3
"""Summarize matched per-call harness suites and exact failure-ID differences."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def lane(name: str, commit: str) -> dict:
    log = (ROOT / f"{name}.log").read_text(encoding="utf-8", errors="replace")
    ids = (ROOT / f"{name}-failure-ids.txt").read_text(encoding="utf-8").splitlines()
    summary = None
    for line in reversed(log.splitlines()):
        match = re.search(r"(\d+) failed, (\d+) passed, (\d+) skipped, (\d+) errors?(?:, (\d+) subtests passed)?", line)
        if match:
            summary = {"failed": int(match.group(1)), "passed": int(match.group(2)),
                       "skipped": int(match.group(3)), "errors": int(match.group(4)),
                       "subtests_passed": int(match.group(5) or 0), "summary_line": line}
            break
    if summary is None:
        raise SystemExit(f"no pytest summary in {name}.log")
    return {"commit": commit, "pytest_exit": int((ROOT / f"{name}.exit").read_text().strip()),
            "failure_error_ids": ids, "failure_error_id_count": len(ids), **summary}


base = lane("harness-base-full", "0af0a49c4bee598231ab6f2193d3e25a93838a9b")
tip = lane("harness-tip-full", "100dd560a3819853aebe2d366eca581e0bd3014a")
base_ids, tip_ids = set(base["failure_error_ids"]), set(tip["failure_error_ids"])
result = {
    "schema": "d3c_per_call_matched_harness_suite/v1",
    "command": "python -m pytest -q -p no:cacheprovider -rfE",
    "environment": {"python": "3.12.8", "fresh_tmpdir_per_lane": True, "serial": True,
                    "one_thread_blas_openmp": True, "copyfile_disable": True,
                    "legacy_claw_code_submodule": "1af5ef124d2c2e0cabbf53576212bf5dc7361174"},
    "base": base,
    "tip": tip,
    "new_failure_error_ids": sorted(tip_ids - base_ids),
    "missing_failure_error_ids": sorted(base_ids - tip_ids),
    "zero_new_failures": not (tip_ids - base_ids),
    "watchdog": "The pre-existing test_elapsed_time_beyond_the_t0 helper deadlocks by waiting for a file before SIGSTOP of its pytest parent; the helper was terminated after 120 seconds in each lane so pytest could record the failure and continue.",
}
(ROOT / "harness-suite-summary.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps({"base": {k: base[k] for k in ("failed", "passed", "skipped", "errors", "failure_error_id_count")},
                  "tip": {k: tip[k] for k in ("failed", "passed", "skipped", "errors", "failure_error_id_count")},
                  "new_failure_error_ids": result["new_failure_error_ids"],
                  "missing_failure_error_ids": result["missing_failure_error_ids"],
                  "zero_new_failures": result["zero_new_failures"]}, indent=2))
