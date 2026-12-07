#!/usr/bin/env python3
"""Summarise the sealed P.4 phase-2 grid for compute/20261207-04.

Reads only completed-cell metadata (no label value, no prediction content) and
prints one JSON object: cell counts, attempts, stops, foreign-process checks,
held device-hours, the per-cell published_main spread, and the selection and
calibration file hashes.
"""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/data1/zli538/paperb_p4_phase2_20261206")
OUT = ROOT / "out" / "trackp-p4-p2-a5-20261206-a"


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    cells = []
    for complete in sorted(OUT.glob("*/*/*/attempt-*/complete.json")):
        if complete.parent.name == "calibrated" or "calibrated" in complete.parts:
            continue
        data = json.loads(complete.read_text())
        if data.get("learning_rows") is not None:
            continue
        rel = complete.relative_to(OUT)
        cells.append({
            "path": str(rel),
            "fold": rel.parts[0],
            "variant": rel.parts[1],
            "cell": rel.parts[2],
            "attempt": rel.parts[3],
            "held_device_hours": data["lease"]["held_device_hours"],
            "step_gpu_hours": data["step_gpu_hours"],
            "published_main": data["launch"]["published_main"],
            "launch_commit": data["launch"]["project_signed_launch_commit"],
            "spec_sha256": data["launch"]["spec_sha256"],
            "stop": data["lease"].get("stop"),
            "foreign_start": data["lease"]["other_processes_start"]["count"],
            "foreign_end": data["lease"]["other_processes_end"]["count"],
        })
    by_fold, by_published, by_attempt, by_launch, by_spec = {}, {}, {}, {}, {}
    for cell in cells:
        by_fold[cell["fold"]] = by_fold.get(cell["fold"], 0) + 1
        by_published[cell["published_main"]] = by_published.get(cell["published_main"], 0) + 1
        by_attempt[cell["attempt"]] = by_attempt.get(cell["attempt"], 0) + 1
        by_launch[cell["launch_commit"]] = by_launch.get(cell["launch_commit"], 0) + 1
        by_spec[cell["spec_sha256"]] = by_spec.get(cell["spec_sha256"], 0) + 1
    selections = {}
    for path in sorted(OUT.glob("*/selection.json")):
        data = json.loads(path.read_text())
        selections[path.parent.name] = {
            "sha256": sha256(path),
            "fold": data.get("fold"),
            "primary_kev": data.get("primary_kev"),
            "best_by_arm": data.get("best_by_arm"),
            "candidates": sorted(data.get("candidates", {})),
        }
    calibrations = []
    for path in sorted(OUT.glob("*/*/*/attempt-*/calibrated/complete.json")):
        data = json.loads(path.read_text())
        calibrations.append({
            "path": str(path.relative_to(OUT)),
            "sha256": sha256(path),
            "arm": data.get("arm"),
            "lr": data.get("lr"),
            "seed": data.get("seed"),
        })
    summary = {
        "captured_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "output_root": str(OUT),
        "grid_cells": len(cells),
        "stops": sum(1 for cell in cells if cell["stop"] is not None),
        "foreign_start_or_end": sum(1 for cell in cells if cell["foreign_start"] or cell["foreign_end"]),
        "held_device_hours": sum(cell["held_device_hours"] for cell in cells),
        "step_gpu_hours": sum(cell["step_gpu_hours"] for cell in cells),
        "by_fold": by_fold,
        "by_attempt": by_attempt,
        "by_published_main": by_published,
        "by_launch_commit": by_launch,
        "by_spec_sha256": by_spec,
        "selections": selections,
        "calibrations": calibrations,
        "attempt02_cells": sorted(cell["path"] for cell in cells if cell["attempt"] == "attempt-02"),
        "cells": cells,
    }
    print(json.dumps(summary, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
