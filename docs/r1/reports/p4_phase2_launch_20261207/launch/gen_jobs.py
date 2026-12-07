#!/usr/bin/env python3
"""Emit per-GPU P.4 phase-2 grid job lists, skipping completed cells."""
import json
import sys
from pathlib import Path

ROOT = Path("/data1/zli538/paperb_p4_phase2_20261206")
OUT = ROOT / "out" / "trackp-p4-p2-a5-20261206-a"
RUN = ROOT / "run"
VARIANTS = ("pooled", "sweep2_only")
KEV = ("kev-0.8b", "kev-4b")
ARMS = (*KEV, "qwen3.5-0.8b-base", "qwen3.5-4b-base")
FOLDS = ("full", "node:digits_mlp", "node:openml_breast_w", "node:openml_climate",
         "node:openml_credit_approval", "node:openml_ionosphere", "node:openml_sonar",
         "node:tabular_mlp", "suite:MLAgentBench", "suite:MLGym")
RATES = (1e-5, 3e-5, 1e-4)
SEEDS = (0, 1, 2)
LANES = 8


def completed(fold, variant, arm, rate, seed):
    name = f"{arm}-lr{rate:g}-s{seed}"
    cell = OUT / fold.replace(":", "-") / variant / name
    return bool(list(cell.glob("attempt-*/complete.json")))


def main():
    jobs = []
    for fold in FOLDS:
        for variant in VARIANTS:
            for arm in (ARMS if fold == "full" else KEV):
                for rate in RATES:
                    for seed in SEEDS:
                        if not completed(fold, variant, arm, rate, seed):
                            jobs.append({"fold": fold, "variant": variant, "arm": arm,
                                         "rate": rate, "seed": seed,
                                         "cost": 4.0 if "4b" in arm else 1.0})
    lanes = [{"load": 0.0, "jobs": []} for _ in range(LANES)]
    for job in sorted(jobs, key=lambda j: (-j["cost"], j["fold"], j["variant"], j["arm"], j["rate"], j["seed"])):
        lane = min(range(LANES), key=lambda i: (lanes[i]["load"], i))
        lanes[lane]["jobs"].append(job)
        lanes[lane]["load"] += job["cost"]
    RUN.mkdir(parents=True, exist_ok=True)
    for i, lane in enumerate(lanes):
        with (RUN / f"jobs.{i}").open("w") as out:
            for job in lane["jobs"]:
                out.write("\t".join(str(job[k]) for k in ("fold", "variant", "arm", "rate", "seed")) + "\n")
    print(json.dumps({"pending": len(jobs), "lane_loads": [lane["load"] for lane in lanes],
                      "lane_jobs": [len(lane["jobs"]) for lane in lanes]}, indent=1))


if __name__ == "__main__":
    main()
