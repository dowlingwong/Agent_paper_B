import hashlib
import json
import os
import statistics
import sys
import time
import traceback
from pathlib import Path

import numpy as np

ROOT = Path("/home/dowling/r1_tracks/pbc-20261216-10-m1-optorder")
SRC = Path(os.environ.get("SRC", "/home/dowling/r1_tracks/pbc-20261216-06-m1-d3mini/src"))
MODEL = Path("/home/dowling/paperb/m1-d3-mini-df99bf4c")
OUT = ROOT / "out"
DATA = ROOT / "data"

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(SRC))
import m1_score_common as C  # noqa: E402


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows_path = OUT / "d3mini_optorder_rows.jsonl"
    if rows_path.exists() and rows_path.stat().st_size > 0:
        raise SystemExit("refusing to reuse nonempty fresh output directory")
    inputs, targets, folds, fold_of = C.verify_inputs(DATA)
    original_path = ROOT / "d3mini_rows_original.jsonl"
    original = {}
    for line in original_path.open():
        r = json.loads(line)
        original[r["proposal_id"]] = r
    result = {
        "model": "d3-mini",
        "repo": "vllm-sr/d3-mini",
        "revision": "df99bf4ca4418bc6908ee68e9b7479af1f3b8800",
        "option_order": list(reversed(range(12))),
        "mapped_back_by": "category id (cat_00..cat_11 keys), never by option position",
        "dtype": "bfloat16",
        "device": "cuda:0",
        "host": "TASL-7",
        "tier": 1,
        "exploratory": True,
        "adapter_commit": C.ADAPTER_COMMIT,
        "model_local_dir": str(MODEL),
        "original_rows_sha256": C.sha256_file(original_path),
        "dev_inputs_sha256": C.EXPECT["dev.inputs.jsonl"],
        "dev_targets_sha256": C.EXPECT["dev.targets.jsonl"],
        "folds_sha256": C.EXPECT["folds.json"],
        "status": "STARTED",
    }
    (OUT / "provenance.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
    try:
        import torch
        from transformers import AutoModel
        from r1.c3.m1_model_adapters import StructuredChoiceAdapter
        from r1.c3.train.types import BIN_OPTIONS, DecisionPrompt
        from r1.c3.train import metrics

        adapter = StructuredChoiceAdapter("d3-mini", option_order=tuple(reversed(range(12))))
        torch.cuda.reset_peak_memory_stats()
        t0 = time.perf_counter()
        model = AutoModel.from_pretrained(
            str(MODEL), trust_remote_code=True, local_files_only=True, device="cuda:0", verify="fast"
        )
        result["load_s"] = time.perf_counter() - t0
        result["gpu_name"] = torch.cuda.get_device_name(0)
        result["peak_alloc_bytes"] = int(torch.cuda.max_memory_allocated())
        result["peak_reserved_bytes"] = int(torch.cuda.max_memory_reserved())
        result["presented_criteria_order"] = list(adapter.criteria().keys())

        def to_prompt(row):
            p = row["prompt"]
            opts = tuple(p["options"])
            if opts != tuple(BIN_OPTIONS):
                raise ValueError("dev prompt options differ from canonical BIN_OPTIONS")
            return DecisionPrompt(
                state=p["state"], proposal=p["proposal"], question=p["question"], options=opts,
                group=row["instance"], meta={"proposal_id": row["proposal_id"], "split": "dev"},
            )

        warm_prompt = DecisionPrompt(
            state="SYNTHETIC STATE (engineering check)", proposal="NO EDIT (synthetic check)",
            options=tuple(BIN_OPTIONS), group="synthetic",
            meta={"proposal_id": "synthetic", "split": "synthetic"},
        )
        w_req, _ = adapter.render_request(warm_prompt)
        tw = time.perf_counter()
        warm_resp = model.system_one(state=w_req["state"], questions=w_req["questions"])
        result["warm_synthetic_request_s"] = time.perf_counter() - tw
        result["warm_synthetic_distribution"] = [float(x) for x in adapter.parse_response(warm_resp)]

        rows = []
        first5_written = False
        lat = []
        fobj = rows_path.open("a")
        for idx, row in enumerate(inputs):
            pid = row["proposal_id"]
            rec = {
                "row_index": idx, "proposal_id": pid, "instance": row["instance"], "node": row["node"],
                "fold": fold_of.get(row["instance"]),
                "model": "d3-mini", "repo": "vllm-sr/d3-mini",
                "revision": "df99bf4ca4418bc6908ee68e9b7479af1f3b8800",
                "option_order": list(reversed(range(12))),
                "reversed": None, "with_edit_original": None,
                "reversed_rps": None, "reversed_rps_no_effect": None, "reversed_rps_conditional": None,
                "original_rps": None, "original_rps_no_effect": None, "original_rps_conditional": None,
                "abs_change_per_bin": None, "abs_change_mean": None,
                "latency_s": None, "usage": None, "status": "ok", "error": None,
            }
            try:
                tgt = targets.get(pid)
                orig = original.get(pid)
                if tgt is None or orig is None:
                    raise ValueError("missing target or original row")
                prompt = to_prompt(row)
                req_w, _ = adapter.render_request(prompt)
                t = time.perf_counter()
                resp_w = model.system_one(state=req_w["state"], questions=req_w["questions"])
                dt = time.perf_counter() - t
                p_rev = C.validate_vector(adapter.parse_response(resp_w))
                p_orig = C.validate_vector(np.asarray(orig["with_edit"], dtype=float))
                y = np.asarray(tgt["y"], dtype=float)
                ne_r, co_r, tot_r = C.rps_components(p_rev, y)
                ne_o, co_o, tot_o = C.rps_components(p_orig, y)
                abs_bin = np.abs(p_rev - p_orig)
                rec.update({
                    "reversed": [float(x) for x in p_rev],
                    "with_edit_original": [float(x) for x in p_orig],
                    "reversed_rps": float(tot_r),
                    "reversed_rps_no_effect": float(ne_r),
                    "reversed_rps_conditional": float(co_r),
                    "original_rps": float(tot_o),
                    "original_rps_no_effect": float(ne_o),
                    "original_rps_conditional": float(co_o),
                    "abs_change_per_bin": [float(x) for x in abs_bin],
                    "abs_change_mean": float(abs_bin.mean()),
                    "latency_s": dt,
                    "usage": resp_w.get("usage") if isinstance(resp_w, dict) else None,
                })
                lat.append(dt)
            except Exception as exc:
                rec["status"] = "failed"
                rec["error"] = f"{type(exc).__name__}: {exc}"
            rows.append(rec)
            fobj.write(json.dumps(rec, sort_keys=True) + "\n")
            fobj.flush()
            os.fsync(fobj.fileno())
            if idx == 4 and not first5_written:
                first5_written = True
                ok5 = [r for r in rows if r["status"] == "ok"]
                check = {"n_rows": 5, "n_ok": len(ok5), "vectors_ok": True, "checks": []}
                for r in ok5:
                    v = np.asarray(r["reversed"], dtype=float)
                    ok_v = v.shape == (12,) and abs(v.sum() - 1) < 1e-3 and np.all(np.isfinite(v))
                    check["checks"].append({"proposal_id": r["proposal_id"], "valid": bool(ok_v),
                                            "sum": float(v.sum())})
                    if not ok_v:
                        check["vectors_ok"] = False
                (OUT / "first5_check.json").write_text(json.dumps(check, indent=1, sort_keys=True) + "\n")
                print("FIRST5_CHECK", json.dumps({k: check[k] for k in ("n_rows", "n_ok", "vectors_ok")}), flush=True)
                if not check["vectors_ok"]:
                    raise RuntimeError("first-5 vector validation failed")
        fobj.close()
        ok = [r for r in rows if r["status"] == "ok"]
        result["peak_alloc_bytes_after_calls"] = int(torch.cuda.max_memory_allocated())
        result["peak_reserved_bytes_after_calls"] = int(torch.cuda.max_memory_reserved())
        result["rows_total"] = len(rows)
        result["rows_scored"] = len(ok)
        result["failures"] = [
            {"proposal_id": r.get("proposal_id"), "status": r.get("status"), "error": r.get("error")}
            for r in rows if r.get("status") != "ok"
        ]
        result["latency_s"] = {
            "mean": statistics.mean(lat) if lat else None,
            "median": statistics.median(lat) if lat else None,
            "total_wall": sum(lat),
        }
        if ok:
            P_rev = np.array([r["reversed"] for r in ok], dtype=float)
            P_orig = np.array([r["with_edit_original"] for r in ok], dtype=float)
            Y = np.array([targets[r["proposal_id"]]["y"] for r in ok], dtype=float)
            rev_tot = np.array([r["reversed_rps"] for r in ok], dtype=float)
            orig_tot = np.array([r["original_rps"] for r in ok], dtype=float)
            rev_ne = np.array([r["reversed_rps_no_effect"] for r in ok], dtype=float)
            orig_ne = np.array([r["original_rps_no_effect"] for r in ok], dtype=float)
            rev_co = np.array([r["reversed_rps_conditional"] for r in ok], dtype=float)
            orig_co = np.array([r["original_rps_conditional"] for r in ok], dtype=float)
            ab = np.array([r["abs_change_per_bin"] for r in ok], dtype=float)
            result.update({
                "mean_abs_change_per_bin": [float(x) for x in ab.mean(axis=0)],
                "mean_abs_change_all_bins": float(ab.mean()),
                "max_abs_change_per_bin": [float(x) for x in ab.max(axis=0)],
                "total_rps_reversed_mean": float(rev_tot.mean()),
                "total_rps_original_mean": float(orig_tot.mean()),
                "change_total_rps_reversed_minus_original": float(rev_tot.mean() - orig_tot.mean()),
                "conditional_rps_reversed_mean": float(rev_co.mean()),
                "conditional_rps_original_mean": float(orig_co.mean()),
                "change_conditional_rps_reversed_minus_original": float(rev_co.mean() - orig_co.mean()),
                "no_effect_rps_reversed_mean": float(rev_ne.mean()),
                "no_effect_rps_original_mean": float(orig_ne.mean()),
                "change_no_effect_rps_reversed_minus_original": float(rev_ne.mean() - orig_ne.mean()),
                "rps_metric_check_max_abs_err_reversed": float(np.max(np.abs(rev_tot - metrics.rps(P_rev, Y)))),
                "rps_metric_check_max_abs_err_original": float(np.max(np.abs(orig_tot - metrics.rps(P_orig, Y)))),
            })
        result["status"] = "DONE"
        (OUT / "d3mini_optorder_metrics.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
        (OUT / "provenance.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
        print(json.dumps({k: result.get(k) for k in (
            "rows_total", "rows_scored", "mean_abs_change_per_bin", "change_total_rps_reversed_minus_original",
            "change_conditional_rps_reversed_minus_original", "latency_s"
        )}, indent=1), flush=True)
        return 0
    except BaseException as exc:
        result["status"] = "FAILED"
        result["error"] = f"{type(exc).__name__}: {exc}"
        result["traceback"] = traceback.format_exc()
        (OUT / "provenance.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
        print(json.dumps(result, indent=1, sort_keys=True), flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
