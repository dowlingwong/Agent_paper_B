#!/usr/bin/env python3
"""Summarize the matched P0 full-suite lanes without hiding failures."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def lane(name: str, commit: str) -> dict:
    log = (ROOT / f"{name}.log").read_text(encoding="utf-8", errors="replace")
    ids = sorted(set(re.findall(r"^(?:FAILED|ERROR) (\S+)", log, flags=re.M)))
    (ROOT / f"{name}-failure-ids.txt").write_text("\n".join(ids) + ("\n" if ids else ""))
    summary = None
    for line in reversed(log.splitlines()):
        match = re.search(
            r"(\d+) failed, (\d+) passed, (\d+) skipped, (\d+) warnings?, "
            r"(\d+) errors?(?:, (\d+) subtests passed)?", line)
        if match:
            summary = {
                "failed": int(match.group(1)),
                "passed": int(match.group(2)),
                "skipped": int(match.group(3)),
                "warnings": int(match.group(4)),
                "errors": int(match.group(5)),
                "subtests_passed": int(match.group(6) or 0),
                "summary_line": line,
            }
            break
    if summary is None:
        raise SystemExit(f"no pytest summary in {name}.log")
    return {
        "commit": commit,
        "pytest_exit": int((ROOT / f"{name}.exit").read_text().strip()),
        "failure_error_ids": ids,
        "failure_error_id_count": len(ids),
        **summary,
    }


base = lane("base-continue", "33e4625f6af8b04a4745f08508b0440cef783d47")
tip = lane("tip-continue", (ROOT / "tip.commit").read_text().strip())
base_ids, tip_ids = set(base["failure_error_ids"]), set(tip["failure_error_ids"])
result = {
    "schema": "p0_release_path_matched_full_suite/v1",
    "command": "python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests",
    "environment": {
        "python": "3.11.5",
        "pytest": "7.4.0",
        "lightgbm": "absent",
        "harness_root": "9bb416805175149eb87b71f28d77530572aa4bce",
        "fresh_tmpdir_per_lane": True,
        "serial": True,
        "one_thread_blas_openmp": True,
        "copyfile_disable": True,
    },
    "base": base,
    "tip": tip,
    "new_failure_error_ids": sorted(tip_ids - base_ids),
    "missing_failure_error_ids": sorted(base_ids - tip_ids),
    "zero_new_failures": not (tip_ids - base_ids),
}
(ROOT / "suite-summary.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
print(json.dumps({
    "base": {k: base[k] for k in ("failed", "passed", "skipped", "warnings", "errors", "failure_error_id_count")},
    "tip": {k: tip[k] for k in ("failed", "passed", "skipped", "warnings", "errors", "failure_error_id_count")},
    "new_failure_error_ids": result["new_failure_error_ids"],
    "missing_failure_error_ids": result["missing_failure_error_ids"],
    "zero_new_failures": result["zero_new_failures"],
}, indent=2))
