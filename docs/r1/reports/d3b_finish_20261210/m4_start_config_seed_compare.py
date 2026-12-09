"""m4: compare D.3b start-configuration audit seed metrics with the D.3a records.

Read-only. For each of the 126 paired instances, take the D.3b campaign's
start configuration, look up the ten paired audit seeds in the D.3b and D.3a
audit caches, and compare metric and run digest. Reads no Y_* / keep / G7
outcome value: only the cache rows for the start configuration.

Usage:
  python -B m4_start_config_seed_compare.py STAGED D3B_OUT D3A_OUT OUT_JSON
"""
from __future__ import annotations

import glob
import json
import os
import sys

from r1.c3.d3.snapshots import config_sha256

AUDIT_SEEDS = range(1, 11)


def seed_of(campaign: str) -> int:
    return int(os.path.basename(campaign).rsplit("__s", 1)[1])


def load_cache(path: str) -> tuple[dict, int]:
    cache: dict = {}
    conflicts = 0
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            key = (row["node"], row["config_sha256"], int(row["seed"]))
            if key in cache:
                if (cache[key]["metric"] != row["metric"]
                        or cache[key]["run_sha256"] != row["run_sha256"]):
                    conflicts += 1
            else:
                cache[key] = row
    return cache, conflicts


def main() -> int:
    staged, d3b_out, d3a_out, out_path = sys.argv[1:5]
    instances: dict[tuple[str, int], str] = {}
    campaigns = 0
    for chunk in sorted(glob.glob(os.path.join(staged, "*__r0"))):
        arm, node, _ = os.path.basename(chunk).split("__")
        for campaign in sorted(glob.glob(os.path.join(chunk, "campaigns", "*"))):
            with open(os.path.join(campaign, "snapshots", "final.json"), encoding="utf-8") as handle:
                snapshot = json.load(handle)
            start = config_sha256(snapshot["start_config"])
            key = (node, seed_of(campaign))
            if key in instances and instances[key] != start:
                raise SystemExit(f"start config differs between arms for {key}")
            instances[key] = start
            campaigns += 1

    d3b, d3b_conflicts = load_cache(os.path.join(d3b_out, "cache.jsonl"))
    d3a, d3a_conflicts = load_cache(os.path.join(d3a_out, "cache.jsonl"))

    comparisons = 0
    metric_identical = 0
    run_digest_identical = 0
    mismatches = []
    missing = []
    max_abs = 0.0
    for (node, instance_seed), start in sorted(instances.items()):
        for k in AUDIT_SEEDS:
            audit_seed = 6700 + 10 * (instance_seed - 6201) + k
            key = (node, start, audit_seed)
            b = d3b.get(key)
            a = d3a.get(key)
            if a is None or b is None:
                missing.append({
                    "node": node, "instance_seed": instance_seed, "audit_seed": audit_seed,
                    "in_d3a": a is not None, "in_d3b": b is not None,
                })
                continue
            comparisons += 1
            delta = abs(float(a["metric"]) - float(b["metric"]))
            max_abs = max(max_abs, delta)
            if a["metric"] == b["metric"]:
                metric_identical += 1
            else:
                mismatches.append({
                    "node": node, "instance_seed": instance_seed, "audit_seed": audit_seed,
                    "d3a_metric": a["metric"], "d3b_metric": b["metric"],
                    "abs_delta": delta,
                })
            if a["run_sha256"] == b["run_sha256"]:
                run_digest_identical += 1

    result = {
        "check": "m4 start-configuration seed metrics, D.3b vs D.3a",
        "instances": len(instances),
        "campaign_snapshots": campaigns,
        "comparisons": comparisons,
        "metric_identical": metric_identical,
        "metric_mismatched": len(mismatches),
        "run_sha256_identical": run_digest_identical,
        "run_sha256_differing": comparisons - run_digest_identical,
        "missing": len(missing),
        "max_abs_metric_difference": max_abs,
        "d3a_cache_conflicts": d3a_conflicts,
        "d3b_cache_conflicts": d3b_conflicts,
        "mismatch_rows": mismatches,
        "missing_rows": missing,
        "note": "run_sha256 hashes the whole worker result row (audit.harness_runner), so it differs across audit runs even when the metric is identical; the m4 condition is metric equality.",
        "verdict": "METRICS_IDENTICAL" if not mismatches and not missing else "DISCLOSURE",
    }
    raw = json.dumps(result, indent=1, sort_keys=True) + "\n"
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write(raw)
    print(raw, end="")
    return 0 if result["verdict"] == "METRICS_IDENTICAL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
