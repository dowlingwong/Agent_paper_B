#!/usr/bin/env python3
"""Emit per-GPU P.4 phase-2 learning-curve job lists, skipping completed cells.

Fixed for compute/20261207-04 after the learning-stage STOP at
2026-12-07T18:21:23Z: ``select --fold full`` writes one ``selection.json`` at
``out/<run>/full/selection.json`` (all arms and variants), which is also the
file the signed launcher's ``fit --rows`` reads (``group.parent /
"selection.json"``).  The original generator looked for
``full/<variant>/selection.json``, which is never written.  The only change
here is that one read: the selection is loaded once from the full fold and the
per-variant match is ``selection["candidates"]["<arm>/<variant>"]``.
"""

import json
from pathlib import Path

ROOT = Path("/data1/zli538/paperb_p4_phase2_20261206")
OUT = ROOT / "out" / "trackp-p4-p2-a5-20261206-a" / "full"
RUN = ROOT / "run"
VARIANTS = ("pooled", "sweep2_only")
ARMS = ("kev-0.8b", "kev-4b", "qwen3.5-0.8b-base", "qwen3.5-4b-base")
POINTS = (250, 500, 1000, 2000)
SEEDS = (0, 1, 2)
LANES = 8


def completed(variant, arm, rate, seed, rows):
    name = f"{arm}-lr{rate:g}-s{seed}-n{rows}"
    cell = OUT / variant / name
    return bool(list(cell.glob("attempt-*/complete.json")))


def main():
    jobs = []
    train_counts = {}
    selection = json.loads((OUT / "selection.json").read_text())
    if selection.get("fold") != "full":
        raise SystemExit(f"selection fold is {selection.get('fold')!r}, not 'full'")
    for variant in VARIANTS:
        receipt = json.loads((OUT / variant / "build-receipt.json").read_text())
        train = receipt["counts"]["train"]
        train_counts[variant] = train
        for arm in ARMS:
            chosen = selection["candidates"][f"{arm}/{variant}"]
            rate = chosen["lr"]
            for rows in POINTS:
                if rows >= train:
                    continue
                for seed in SEEDS:
                    if not completed(variant, arm, rate, seed, rows):
                        jobs.append({
                            "variant": variant,
                            "arm": arm,
                            "rate": rate,
                            "seed": seed,
                            "rows": rows,
                            "cost": 4.0 if "4b" in arm else 1.0,
                        })
    lanes = [{"load": 0.0, "jobs": []} for _ in range(LANES)]
    for job in sorted(jobs, key=lambda j: (-j["cost"], j["variant"], j["arm"], j["rows"], j["seed"])):
        lane = min(range(LANES), key=lambda i: (lanes[i]["load"], i))
        lanes[lane]["jobs"].append(job)
        lanes[lane]["load"] += job["cost"]
    RUN.mkdir(parents=True, exist_ok=True)
    for i, lane in enumerate(lanes):
        with (RUN / f"learning-jobs.{i}").open("w") as out:
            for job in lane["jobs"]:
                out.write("\t".join(str(job[k]) for k in ("variant", "arm", "rate", "seed", "rows")) + "\n")
    print(json.dumps({"pending": len(jobs), "train_counts": train_counts,
                      "lane_loads": [lane["load"] for lane in lanes],
                      "lane_jobs": [len(lane["jobs"]) for lane in lanes]}, indent=1))


if __name__ == "__main__":
    main()
