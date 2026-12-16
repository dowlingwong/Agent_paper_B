#!/usr/bin/env python3
"""Cost bound for 2,240 T0 audit fits from the released D.3b terminal audit times.

Read-only.  Reads only:
  /work/dwong/d3b_audit_20261210/logs/audit-20261210b.log
  /work/dwong/d3b_audit_20261210/out-d3b-terminal-audit-20261210-b/cache.jsonl
The log has one 'run_command finished in Xs' line per audit worker run; it does
not print the task.  The sealed cache maps each task's metric value to its task
(score metric val_score for digits_mlp/tabular_mlp, val_auc for the five OpenML
tasks).  Values shared by two OpenML tasks remain ambiguous; digits_mlp and
tabular_mlp are fully mapped.  No outcome value is printed.
"""
import collections
import hashlib
import json
import re
import statistics

LOG = "/work/dwong/d3b_audit_20261210/logs/audit-20261210b.log"
CACHE = "/work/dwong/d3b_audit_20261210/out-d3b-terminal-audit-20261210-b/cache.jsonl"
FITS = 2240


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    score = {}
    auc = {}
    cache_rows = collections.Counter()
    with open(CACHE, encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            node = d["node"]
            cache_rows[node] += 1
            v = round(float(d["metric"]), 6)
            (score if node in ("digits_mlp", "tabular_mlp") else auc).setdefault(v, set()).add(node)

    by_node = collections.defaultdict(list)
    amb = collections.defaultdict(list)
    unmatched = 0
    lines = 0
    with open(LOG, encoding="utf-8", errors="replace") as f:
        for line in f:
            lines += 1
            m = re.search(r"in ([0-9.]+)s; success=(\w+) metrics=\{(.*)\}", line)
            if not m:
                continue
            sec = float(m.group(1))
            met = m.group(3)
            if "val_score" in met:
                v = round(float(re.search(r"val_score.: ([0-9.eE+-]+)", met).group(1)), 6)
                ns = score.get(v, set())
            elif "val_auc" in met:
                v = round(float(re.search(r"val_auc.: ([0-9.eE+-]+)", met).group(1)), 6)
                ns = auc.get(v, set())
            else:
                unmatched += 1
                continue
            if len(ns) == 1:
                by_node[next(iter(ns))].append(sec)
            elif len(ns) > 1:
                amb[tuple(sorted(ns))].append(sec)
            else:
                unmatched += 1

    per_task = {}
    for node, vals in sorted(by_node.items()):
        per_task[node] = {
            "mapped_n": len(vals),
            "cache_rows": int(cache_rows[node]),
            "fully_mapped": len(vals) == cache_rows[node],
            "mean_s": sum(vals) / len(vals),
            "median_s": statistics.median(vals),
        }
    # Exact worst task: digits_mlp and tabular_mlp are fully mapped; the highest
    # OpenML task upper bound even if every ambiguous OpenML run belonged to it
    # must stay below the worst fully-mapped task.
    worst_node = max(by_node, key=lambda n: sum(by_node[n]) / len(by_node[n]))
    worst_mean = sum(by_node[worst_node]) / len(by_node[worst_node])
    amb_all = [s for vals in amb.values() for s in vals]
    openml = [n for n in by_node if n not in ("digits_mlp", "tabular_mlp")]
    openml_upper = {}
    for node in openml:
        vals = by_node[node]
        openml_upper[node] = (sum(vals) + sum(amb_all)) / (len(vals) + len(amb_all))
    out = {
        "schema": "paperb_a4_audit_cost_bound/v1",
        "source": {
            "audit_log": LOG,
            "audit_log_sha256": sha256(LOG),
            "audit_log_lines": lines,
            "cache": CACHE,
            "cache_sha256": sha256(CACHE),
            "d3b_audit_seal_sha256": "d99f0ceebf1cb5286bfdc39220bf112ad5c3ae36359f75a90f3df4a62fb5d780",
        },
        "mapped_timing_lines": sum(len(v) for v in by_node.values()),
        "ambiguous_lines": sum(len(v) for v in amb.values()),
        "ambiguous_groups": [
            {"nodes": list(k), "n": len(v), "mean_s": sum(v) / len(v)}
            for k, v in sorted(amb.items())
        ],
        "unmatched_lines": unmatched,
        "per_task": per_task,
        "worst_task": worst_node,
        "worst_task_mean_s": worst_mean,
        "fits": FITS,
        "bound_seconds": worst_mean * FITS,
        "bound_cpu_hours": worst_mean * FITS / 3600.0,
        "openml_conservative_alloc_upper_means_s": openml_upper,
        "worst_task_remains_worst_under_openml_alloc": all(v < worst_mean for v in openml_upper.values()),
    }
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
