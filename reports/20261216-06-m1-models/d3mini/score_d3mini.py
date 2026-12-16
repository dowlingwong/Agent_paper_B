"""Tier 1 exploratory M1 screening of D3-Mini on the cleared Sweep 2 dev roster.

No protected/test data: reads dev.inputs.jsonl / dev.targets.jsonl and folds.json only.
Uses the accepted M1 adapter contract at commit 18d70f856.
"""
import hashlib
import json
import math
import statistics
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path("/home/dowling/r1_tracks/pbc-20261216-06-m1-d3mini-b")
SRC = Path("/home/dowling/r1_tracks/pbc-20261216-06-m1-d3mini/src")
MODEL = Path("/home/dowling/paperb/m1-d3-mini-df99bf4c")
OUT = ROOT
DATA = ROOT / "data"
EXPECT = {
    "dev.inputs.jsonl": "6e9f43553195db6a3501eec07e3081779c908d06bad67a271bf8b5e902664580",
    "dev.targets.jsonl": "2c68f5a299d1a125ccc9aa536bd55843619e3cb89c2348a65d0d4530f9680dae",
    "folds.json": "88c5253528367d5c40a2febd7426c4db1825d401f719db56339ce149ec90d984",
}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    for name, want in EXPECT.items():
        got = sha256_file(DATA / name)
        if got != want:
            raise SystemExit(f"pinned input mismatch {name}: {got} != {want}")
    inputs = [json.loads(line) for line in (DATA / "dev.inputs.jsonl").open()]
    targets = {json.loads(line)["proposal_id"]: json.loads(line) for line in (DATA / "dev.targets.jsonl").open()}
    folds = json.loads((DATA / "folds.json").read_text())
    fold_of = {}
    for fold in folds["folds"]:
        for root in fold["roots"]:
            fold_of[root] = fold["fold"]
    if len(inputs) != 181 or len(targets) != 181:
        raise SystemExit("unexpected dev roster size")

    import torch
    from transformers import AutoModel
    sys.path.insert(0, str(SRC))
    from r1.c3.m1_model_adapters import StructuredChoiceAdapter
    from r1.c3.train.types import BIN_OPTIONS, DecisionPrompt
    from r1.c3.train import metrics
    from r1.c3 import arms, rules

    adapter = StructuredChoiceAdapter("d3-mini")
    torch.cuda.reset_peak_memory_stats()
    tload = time.perf_counter()
    model = AutoModel.from_pretrained(
        str(MODEL), trust_remote_code=True, local_files_only=True, device="cuda:0", verify="fast"
    )
    load_s = time.perf_counter() - tload
    provenance = model.runtime.provenance()
    provenance.update(
        {
            "model_local_dir": str(MODEL),
            "load_s": load_s,
            "gpu_name": torch.cuda.get_device_name(0),
            "peak_alloc_bytes": int(torch.cuda.max_memory_allocated()),
            "peak_reserved_bytes": int(torch.cuda.max_memory_reserved()),
            "alloc_after_load": int(torch.cuda.memory_allocated()),
            "reserved_after_load": int(torch.cuda.memory_reserved()),
            "adapter_commit": "18d70f856db3f9e68836e27cce75c1fcb3eed419",
            "dev_inputs_sha256": EXPECT["dev.inputs.jsonl"],
            "dev_targets_sha256": EXPECT["dev.targets.jsonl"],
            "folds_sha256": EXPECT["folds.json"],
            "exploratory_tier": 1,
        }
    )
    (OUT / "provenance.json").write_text(json.dumps(provenance, indent=1, sort_keys=True) + "\n")

    def to_prompt(row):
        p = row["prompt"]
        opts = tuple(p["options"])
        if opts != tuple(BIN_OPTIONS):
            raise ValueError("dev prompt options differ from canonical BIN_OPTIONS")
        return DecisionPrompt(
            state=p["state"], proposal=p["proposal"], question=p["question"], options=opts,
            group=row["instance"], meta={"proposal_id": row["proposal_id"], "split": "dev"},
        )

    # One synthetic warm call before scoring (not counted as a roster row).
    warm_prompt = DecisionPrompt(
        state="SYNTHETIC STATE (engineering check)", proposal="SYNTHETIC PROPOSAL (engineering check)",
        options=tuple(BIN_OPTIONS), group="synthetic", meta={"proposal_id": "synthetic", "split": "synthetic"},
    )
    w_req, wo_req = adapter.render_request(warm_prompt)
    tw = time.perf_counter()
    warm_resp = model.system_one(state=w_req["state"], questions=w_req["questions"])
    warm_s = time.perf_counter() - tw
    warm_probs = adapter.parse_response(warm_resp)

    rows_out = []
    failures = []
    times_with, times_without = [], []
    for idx, row in enumerate(inputs):
        pid = row["proposal_id"]
        tgt = targets.get(pid)
        if tgt is None:
            failures.append({"proposal_id": pid, "reason": "missing_target"})
            continue
        rec = {
            "row_index": idx, "proposal_id": pid, "instance": row["instance"], "node": row["node"],
            "fold": fold_of.get(row["instance"]),
            "model": "d3-mini", "repo": "vllm-sr/d3-mini",
            "revision": "df99bf4ca4418bc6908ee68e9b7479af1f3b8800",
            "with_edit": None, "without_edit": None,
            "with_edit_rps": None, "without_edit_rps": None,
            "with_edit_brier": None, "without_edit_brier": None,
            "with_edit_latency_s": None, "without_edit_latency_s": None,
            "with_edit_usage": None, "without_edit_usage": None,
            "status": "ok", "error": None,
        }
        try:
            prompt = to_prompt(row)
            req_w, req_wo = adapter.render_request(prompt)
            t0 = time.perf_counter()
            resp_w = model.system_one(state=req_w["state"], questions=req_w["questions"])
            dt_w = time.perf_counter() - t0
            t1 = time.perf_counter()
            resp_wo = model.system_one(state=req_wo["state"], questions=req_wo["questions"])
            dt_wo = time.perf_counter() - t1
            p_w = adapter.parse_response(resp_w)
            p_wo = adapter.parse_response(resp_wo)
            y = np.asarray(tgt["y"], dtype=float)
            rec.update(
                {
                    "with_edit": [float(x) for x in p_w],
                    "without_edit": [float(x) for x in p_wo],
                    "with_edit_rps": float(metrics.rps(p_w[None, :], y[None, :])[0]),
                    "without_edit_rps": float(metrics.rps(p_wo[None, :], y[None, :])[0]),
                    "with_edit_brier": float(np.sum((p_w - y) ** 2)),
                    "without_edit_brier": float(np.sum((p_wo - y) ** 2)),
                    "with_edit_latency_s": dt_w,
                    "without_edit_latency_s": dt_wo,
                    "with_edit_usage": resp_w.get("usage"),
                    "without_edit_usage": resp_wo.get("usage"),
                }
            )
            times_with.append(dt_w)
            times_without.append(dt_wo)
        except Exception as exc:  # fail-closed coverage row; never impute a forecast
            rec["status"] = "failed"
            rec["error"] = f"{type(exc).__name__}: {exc}"
            failures.append({"proposal_id": pid, "reason": rec["error"]})
        rows_out.append(rec)

    ok = [r for r in rows_out if r["status"] == "ok"]
    if len(ok) != len(rows_out):
        # still write rows and metrics for the covered set
        pass

    (OUT / "d3mini_rows.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows_out))

    metrics_out = {
        "schema": "paperb_m1_d3mini_dev_screen/v1",
        "tier": 1,
        "exploratory": True,
        "model": "d3-mini",
        "repo": "vllm-sr/d3-mini",
        "revision": "df99bf4ca4418bc6908ee68e9b7479af1f3b8800",
        "adapter_commit": "18d70f856db3f9e68836e27cce75c1fcb3eed419",
        "rows_total": len(inputs),
        "rows_scored": len(ok),
        "failures": failures,
        "coverage_by_task": {},
        "warm_synthetic_request_s": warm_s,
        "warm_synthetic_distribution": [float(x) for x in warm_probs],
        "load_s": load_s,
        "gpu_name": torch.cuda.get_device_name(0),
        "peak_alloc_bytes": int(torch.cuda.max_memory_allocated()),
        "peak_reserved_bytes": int(torch.cuda.max_memory_reserved()),
        "latency_s": {
            "with_mean": statistics.mean(times_with) if times_with else None,
            "with_median": statistics.median(times_with) if times_with else None,
            "without_mean": statistics.mean(times_without) if times_without else None,
            "without_median": statistics.median(times_without) if times_without else None,
            "total_wall": sum(times_with) + sum(times_without),
        },
    }
    by_task = {}
    for r in rows_out:
        by_task.setdefault(r["node"], {"total": 0, "scored": 0, "with_rps": [], "without_rps": []})
        by_task[r["node"]]["total"] += 1
        if r["status"] == "ok":
            by_task[r["node"]]["scored"] += 1
            by_task[r["node"]]["with_rps"].append(r["with_edit_rps"])
            by_task[r["node"]]["without_rps"].append(r["without_edit_rps"])
    for task, d in sorted(by_task.items()):
        metrics_out["coverage_by_task"][task] = {
            "total": d["total"], "scored": d["scored"],
            "mean_rps_with": statistics.mean(d["with_rps"]) if d["with_rps"] else None,
            "mean_rps_without": statistics.mean(d["without_rps"]) if d["without_rps"] else None,
        }

    if ok:
        P_w = np.array([r["with_edit"] for r in ok], dtype=float)
        P_wo = np.array([r["without_edit"] for r in ok], dtype=float)
        Y = np.array([targets[r["proposal_id"]]["y"] for r in ok], dtype=float)
        rps_w = metrics.rps(P_w, Y)
        rps_wo = metrics.rps(P_wo, Y)
        task_means_w, task_means_wo = {}, {}
        for task in sorted(set(r["node"] for r in ok)):
            idx = [i for i, r in enumerate(ok) if r["node"] == task]
            task_means_w[task] = float(rps_w[idx].mean())
            task_means_wo[task] = float(rps_wo[idx].mean())
        # action switches under the frozen rule layer (descriptive, not a priced conclusion)
        sig = np.array([targets[r["proposal_id"]]["sigma_node"] for r in ok], dtype=float)
        sig_cmp = np.array([targets[r["proposal_id"]]["sigma_cmp"] for r in ok], dtype=float)
        dh = np.array([targets[r["proposal_id"]]["delta_hat"] for r in ok], dtype=float)
        meta_rows = [{"sigma_node": float(s)} for s in sig]
        pi_w, mu_w, tau_w = arms.prior_moments(P_w, meta_rows)
        pi_wo, mu_wo, tau_wo = arms.prior_moments(P_wo, meta_rows)
        g = 0.1 * sig
        ex_w, kp_w = rules.decide(pi_w, mu_w, tau_w, sig_cmp, g, dh)
        ex_wo, kp_wo = rules.decide(pi_wo, mu_wo, tau_wo, sig_cmp, g, dh)
        metrics_out.update(
            {
                "mean_rps_with": float(metrics.mean_rps(P_w, Y)),
                "mean_rps_without": float(metrics.mean_rps(P_wo, Y)),
                "mean_rps_edit_contribution_without_minus_with": float(metrics.mean_rps(P_wo, Y) - metrics.mean_rps(P_w, Y)),
                "task_equal_mean_rps_with": float(np.mean(list(task_means_w.values()))),
                "task_equal_mean_rps_without": float(np.mean(list(task_means_wo.values()))),
                "task_equal_mean_rps_diff_without_minus_with": float(np.mean(list(task_means_wo.values())) - np.mean(list(task_means_w.values()))),
                "per_task": {
                    t: {"rps_with": task_means_w[t], "rps_without": task_means_wo[t]} for t in sorted(task_means_w)
                },
                "mean_brier_with": float(np.mean([r["with_edit_brier"] for r in ok])),
                "mean_brier_without": float(np.mean([r["without_edit_brier"] for r in ok])),
                "ece_all_bins_with": float(metrics.ece_all_bins(P_w, Y)),
                "ece_all_bins_without": float(metrics.ece_all_bins(P_wo, Y)),
                "ece_top1_with": float(metrics.ece_top1(P_w, Y)),
                "ece_top1_without": float(metrics.ece_top1(P_wo, Y)),
                "action_switches_frozen_rule_layer": {
                    "execute_with": int(ex_w.sum()), "execute_without": int(ex_wo.sum()),
                    "execute_0to1": int((~ex_wo & ex_w).sum()), "execute_1to0": int((ex_wo & ~ex_w).sum()),
                    "keep_with": int(kp_w.sum()), "keep_without": int(kp_wo.sum()),
                    "keep_0to1": int((~kp_wo & kp_w).sum()), "keep_1to0": int((kp_wo & ~kp_w).sum()),
                    "note": "descriptive frozen rule-layer switches; no priced utility or outcome claim here",
                },
                "base_rate_rps_note": "skill is not computed here; training-mean baseline belongs to the common M1 table",
            }
        )
    (OUT / "d3mini_metrics.json").write_text(json.dumps(metrics_out, indent=1, sort_keys=True) + "\n")
    print(json.dumps({k: metrics_out.get(k) for k in (
        "rows_total", "rows_scored", "mean_rps_with", "mean_rps_without",
        "task_equal_mean_rps_with", "task_equal_mean_rps_without", "load_s", "latency_s"
    )}, indent=1), flush=True)


if __name__ == "__main__":
    main()
