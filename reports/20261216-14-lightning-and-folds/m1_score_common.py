"""Shared helpers for compute/20261216-10 M1 scoring (tier 1 exploratory).

Cleared Sweep 2 development inputs/targets/folds only.  No test/eval material.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

EXPECT = {
    "dev.inputs.jsonl": "6e9f43553195db6a3501eec07e3081779c908d06bad67a271bf8b5e902664580",
    "dev.targets.jsonl": "2c68f5a299d1a125ccc9aa536bd55843619e3cb89c2348a65d0d4530f9680dae",
    "folds.json": "88c5253528367d5c40a2febd7426c4db1825d401f719db56339ce149ec90d984",
}
ADAPTER_COMMIT = "18d70f856db3f9e68836e27cce75c1fcb3eed419"
T_CRIT_20 = 2.085963447265819  # two-sided 95% Student-t critical value, df=20
EPS = 1e-8


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_inputs(data_dir):
    data_dir = Path(data_dir)
    for name, want in EXPECT.items():
        got = sha256_file(data_dir / name)
        if got != want:
            raise SystemExit(f"pinned input mismatch {name}: {got} != {want}")
    inputs = [json.loads(line) for line in (data_dir / "dev.inputs.jsonl").open()]
    targets = {}
    for line in (data_dir / "dev.targets.jsonl").open():
        row = json.loads(line)
        targets[row["proposal_id"]] = row
    folds = json.loads((data_dir / "folds.json").read_text())
    fold_of = {}
    for fold in folds["folds"]:
        for root in fold["roots"]:
            fold_of[root] = fold["fold"]
    if len(inputs) != 181 or len(targets) != 181:
        raise SystemExit("unexpected dev roster size")
    return inputs, targets, folds, fold_of


def rps_components(p, y):
    """Return (no_effect, conditional, total) per row, matching metrics.rps terms.

    metrics.rps = 0.5 * (brier0 + (1 - y0) * ordinal), so
    no_effect = 0.5 * (p0 - y0)^2, conditional = 0.5 * (1 - y0) * ordinal,
    total = no_effect + conditional.
    """
    p = np.asarray(p, dtype=float)
    y = np.asarray(y, dtype=float)
    brier0 = (p[..., 0] - y[..., 0]) ** 2
    rest_p = p[..., 1:]
    cond_p = rest_p / np.maximum(rest_p.sum(axis=-1, keepdims=True), EPS)
    rest_y = y[..., 1:]
    cond_y = rest_y / np.maximum(rest_y.sum(axis=-1, keepdims=True), EPS)
    Q = np.cumsum(cond_p, axis=-1)[..., :-1]
    R = np.cumsum(cond_y, axis=-1)[..., :-1]
    no_effect = 0.5 * brier0
    conditional = 0.5 * (1.0 - y[..., 0]) * ((Q - R) ** 2).mean(axis=-1)
    return no_effect, conditional, no_effect + conditional


def validate_vector(v):
    arr = np.asarray(v, dtype=float)
    if arr.shape != (12,):
        raise ValueError(f"expected 12 probabilities, got shape {arr.shape}")
    if not np.all(np.isfinite(arr)):
        raise ValueError("non-finite probability")
    if np.any(arr < -1e-12) or np.any(arr > 1.0 + 1e-12):
        raise ValueError("probability outside [0,1]")
    s = float(arr.sum())
    if abs(s - 1.0) > 1e-3:
        raise ValueError(f"probabilities sum to {s}, not 1")
    return arr


def start_interval(values_by_start):
    vals = np.asarray(list(values_by_start.values()), dtype=float)
    n = len(vals)
    mean = float(vals.mean()) if n else None
    if n < 2:
        return {"n_starts": n, "mean": mean, "sd": None, "ci95": None}
    sd = float(vals.std(ddof=1))
    half = T_CRIT_20 * sd / math.sqrt(n)
    return {"n_starts": n, "mean": mean, "sd": sd, "ci95": [mean - half, mean + half]}


def compute_summary(rows, targets, model_meta, times_with, times_without, extra=None):
    ok = [r for r in rows if r.get("status") == "ok"]
    by_task = {}
    for r in rows:
        by_task.setdefault(r["node"], {"total": 0, "scored": 0})
        by_task[r["node"]]["total"] += 1
        if r.get("status") == "ok":
            by_task[r["node"]]["scored"] += 1
    task_out = {}
    for task, d in sorted(by_task.items()):
        tr = [r for r in ok if r["node"] == task]
        task_out[task] = {
            "total": d["total"],
            "scored": d["scored"],
            "mean_rps_with": float(np.mean([r["with_edit_rps"] for r in tr])) if tr else None,
            "mean_rps_without": float(np.mean([r["without_edit_rps"] for r in tr])) if tr else None,
            "mean_conditional_with": float(np.mean([r["with_edit_rps_conditional"] for r in tr])) if tr else None,
            "mean_conditional_without": float(np.mean([r["without_edit_rps_conditional"] for r in tr])) if tr else None,
            "mean_no_effect_with": float(np.mean([r["with_edit_rps_no_effect"] for r in tr])) if tr else None,
            "mean_no_effect_without": float(np.mean([r["without_edit_rps_no_effect"] for r in tr])) if tr else None,
        }
    out = {
        "schema": "paperb_m1_dev_screen_v1",
        "tier": 1,
        "exploratory": True,
        "rows_total": len(rows),
        "rows_scored": len(ok),
        "failures": [f for f in ([r.get("error") for r in rows if r.get("status") != "ok"]) if f],
        "failure_rows": [
            {"proposal_id": r.get("proposal_id"), "status": r.get("status"), "error": r.get("error")}
            for r in rows if r.get("status") != "ok"
        ],
        "coverage_by_task": task_out,
        "latency_s": {
            "with_mean": statistics.mean(times_with) if times_with else None,
            "with_median": statistics.median(times_with) if times_with else None,
            "without_mean": statistics.mean(times_without) if times_without else None,
            "without_median": statistics.median(times_without) if times_without else None,
            "total_wall": (sum(times_with) + sum(times_without)) if (times_with or times_without) else None,
        },
    }
    out.update(model_meta)
    if extra:
        out.update(extra)
    if not ok:
        out["note"] = "no rows scored"
        return out

    P_w = np.array([r["with_edit"] for r in ok], dtype=float)
    P_wo = np.array([r["without_edit"] for r in ok], dtype=float)
    Y = np.array([targets[r["proposal_id"]]["y"] for r in ok], dtype=float)
    ne_w = np.array([r["with_edit_rps_no_effect"] for r in ok], dtype=float)
    ne_wo = np.array([r["without_edit_rps_no_effect"] for r in ok], dtype=float)
    co_w = np.array([r["with_edit_rps_conditional"] for r in ok], dtype=float)
    co_wo = np.array([r["without_edit_rps_conditional"] for r in ok], dtype=float)
    tot_w = np.array([r["with_edit_rps"] for r in ok], dtype=float)
    tot_wo = np.array([r["without_edit_rps"] for r in ok], dtype=float)

    # Per-start (21 starts) means and paired intervals over starts.
    starts = sorted(set(r["instance"] for r in ok))
    start_metrics = {}
    for metric_name, arr_w, arr_wo in (
        ("total", tot_w, tot_wo),
        ("no_effect", ne_w, ne_wo),
        ("conditional", co_w, co_wo),
    ):
        w_by_s, wo_by_s, diff_by_s = {}, {}, {}
        for s in starts:
            idx = [i for i, r in enumerate(ok) if r["instance"] == s]
            w_by_s[s] = float(arr_w[idx].mean())
            wo_by_s[s] = float(arr_wo[idx].mean())
            diff_by_s[s] = float((arr_wo[idx] - arr_w[idx]).mean())  # without - with
        start_metrics[metric_name] = {
            "with": start_interval(w_by_s),
            "without": start_interval(wo_by_s),
            "without_minus_with": start_interval(diff_by_s),
        }

    # Frozen rule-layer decisions (descriptive only; same definition as D3-Mini screen).
    sys.path.insert(0, os.environ.get("SRC_MAIN", "/tmp/pbc-20261216-06-m1-large-20261216a/src_main"))
    from r1.c3 import arms, rules
    from r1.c3.train import metrics as _metrics

    sig = np.array([targets[r["proposal_id"]]["sigma_node"] for r in ok], dtype=float)
    sig_cmp = np.array([targets[r["proposal_id"]]["sigma_cmp"] for r in ok], dtype=float)
    dh = np.array([targets[r["proposal_id"]]["delta_hat"] for r in ok], dtype=float)
    meta_rows = [{"sigma_node": float(s)} for s in sig]
    pi_w, mu_w, tau_w = arms.prior_moments(P_w, meta_rows)
    pi_wo, mu_wo, tau_wo = arms.prior_moments(P_wo, meta_rows)
    g = 0.1 * sig
    ex_w, kp_w = rules.decide(pi_w, mu_w, tau_w, sig_cmp, g, dh)
    ex_wo, kp_wo = rules.decide(pi_wo, mu_wo, tau_wo, sig_cmp, g, dh)

    out.update(
        {
            "adapter_commit": ADAPTER_COMMIT,
            "mean_rps_with": float(tot_w.mean()),
            "mean_rps_without": float(tot_wo.mean()),
            "mean_rps_edit_contribution_without_minus_with": float(tot_wo.mean() - tot_w.mean()),
            "mean_rps_no_effect_with": float(ne_w.mean()),
            "mean_rps_no_effect_without": float(ne_wo.mean()),
            "mean_rps_no_effect_diff_without_minus_with": float(ne_wo.mean() - ne_w.mean()),
            "mean_rps_conditional_with": float(co_w.mean()),
            "mean_rps_conditional_without": float(co_wo.mean()),
            "mean_rps_conditional_diff_without_minus_with": float(co_wo.mean() - co_w.mean()),
            "rps_metric_check_max_abs_err": float(np.max(np.abs(tot_w - _metrics.rps(P_w, Y)))),
            "per_task": {
                t: {
                    "rps_with": task_out[t]["mean_rps_with"],
                    "rps_without": task_out[t]["mean_rps_without"],
                    "no_effect_with": task_out[t]["mean_no_effect_with"],
                    "no_effect_without": task_out[t]["mean_no_effect_without"],
                    "conditional_with": task_out[t]["mean_conditional_with"],
                    "conditional_without": task_out[t]["mean_conditional_without"],
                }
                for t in sorted(task_out)
            },
            "task_equal_mean_rps_with": float(np.mean([task_out[t]["mean_rps_with"] for t in task_out if task_out[t]["scored"]])),
            "task_equal_mean_rps_without": float(np.mean([task_out[t]["mean_rps_without"] for t in task_out if task_out[t]["scored"]])),
            "start_level_interval_21_starts": start_metrics,
            "mean_brier_with": float(np.mean([r["with_edit_brier"] for r in ok])),
            "mean_brier_without": float(np.mean([r["without_edit_brier"] for r in ok])),
            "ece_all_bins_with": float(_metrics.ece_all_bins(P_w, Y)),
            "ece_all_bins_without": float(_metrics.ece_all_bins(P_wo, Y)),
            "ece_top1_with": float(_metrics.ece_top1(P_w, Y)),
            "ece_top1_without": float(_metrics.ece_top1(P_wo, Y)),
            "action_switches_frozen_rule_layer": {
                "execute_with": int(ex_w.sum()),
                "execute_without": int(ex_wo.sum()),
                "execute_0to1": int((~ex_wo & ex_w).sum()),
                "execute_1to0": int((ex_wo & ~ex_w).sum()),
                "keep_with": int(kp_w.sum()),
                "keep_without": int(kp_wo.sum()),
                "keep_0to1": int((~kp_wo & kp_w).sum()),
                "keep_1to0": int((kp_wo & ~kp_w).sum()),
                "note": "descriptive frozen rule-layer switches; no priced utility or outcome claim here",
            },
            "task_training_mean_rps_reference": 0.0213,
            "task_training_mean_note": "declared reference value from compute/20261216-10; task prior baseline belongs to Local's common M1 table",
        }
    )
    return out


def read_smi():
    out = subprocess.check_output(
        ["nvidia-smi", "--query-gpu=index,uuid,name,memory.total,memory.used,memory.free", "--format=csv,noheader"]
    ).decode()
    return out


def free_mib():
    lines = read_smi().strip().splitlines()
    out = {}
    for line in lines:
        parts = [p.strip() for p in line.split(",")]
        out[int(parts[0])] = int(parts[5].split()[0])
    return out


def apps_smi():
    return subprocess.check_output(
        ["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,process_name,used_memory", "--format=csv,noheader"]
    ).decode()
