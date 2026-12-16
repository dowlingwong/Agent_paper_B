"""GLiDE-27B CPU scoring of the 181 cleared Sweep 2 development rows (tier 1, exploratory).

Unpatched Glide code, native BF16 on CPU, vision=False, no device split, 48 threads.
Uses the accepted StructuredChoiceAdapter and the same dev inputs/targets/folds as the
M1 GPU screen. Three known-answer probes and a vector-diversity check precede scoring.
"""
import gc
import json
import math
import os
import resource
import sys
import time
import traceback
from pathlib import Path

import numpy as np

OUT = Path(os.environ.get("OUT_DIR", "/ceph/dwong/m1-scoring-20261216/pbc-20261216-12-glide-cpu-scoring"))
SRC_MAIN = os.environ.get("SRC_MAIN", "/tmp/pbc-20261216-12-fold-bundle-attempt4/src")
DATA = Path(os.environ.get("DATA_DIR", "/ceph/dwong/m1-scoring-20261216/data"))
MODEL = "/ceph/dwong/m1-models-20261216/glide-27b"

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, SRC_MAIN)
sys.path.insert(0, MODEL)
import m1_score_common as C  # noqa: E402

KNOWN_REQUESTS = [
    {"name": "readme_quickstart",
     "state": {"ticket": "I was charged twice for order #4821 and the second charge is still pending.",
               "customer_tier": "gold"},
     "questions": {
         "intent": {"type": "choice", "instructions": "What does the customer want?",
                    "criteria": {"refund": "Get money back", "cancel": "Cancel the order",
                                 "track": "Track a delivery", "other": "Something else"}},
         "urgent": {"type": "noul", "instructions": "Should this ticket be escalated today?"},
         "priority": {"type": "score", "instructions": "What support priority should this ticket get?",
                      "criteria": ["low: no impact on the customer", "medium: the customer is inconvenienced",
                                   "high: the customer has lost money or cannot use the service"]}}},
    {"name": "colour", "state": "A red apple sits on the table.",
     "questions": {"colour": {"type": "choice", "instructions": "Which of these is a colour?",
                              "criteria": {"red": "Red", "table": "Table", "monday": "Monday", "seven": "Seven"}}}},
    {"name": "capital", "state": "The capital of France is Paris.",
     "questions": {"capital": {"type": "choice", "instructions": "What is the capital of France?",
                               "criteria": {"Paris": "Paris", "London": "London", "Berlin": "Berlin"}}}},
]


def iso_now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def snap(name, extra=""):
    text = "host=" + os.uname().nodename + " utc=" + iso_now() + "\n" + extra
    (OUT / name).write_text(text)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows_path = OUT / "glide_rows.jsonl"
    if rows_path.exists() and rows_path.stat().st_size > 0:
        raise SystemExit("refusing to reuse nonempty fresh output directory")
    inputs, targets, folds, fold_of = C.verify_inputs(DATA)
    result = {
        "model": "glide-27b",
        "repo": "fastino/GLiDE-27B",
        "revision": "061c7d4312670f98261c007f5fd24851a64124dc",
        "dtype": "bfloat16",
        "device": "CPU only (deepthought2, 48 threads, CUDA_VISIBLE_DEVICES empty)",
        "vision": False,
        "unpatched_glide_code": True,
        "device_split": False,
        "threads": 48,
        "attempt": "20261216-cpu",
        "host": "deepthought2",
        "tier": 1,
        "exploratory": True,
        "model_local_dir": MODEL,
        "adapter_commit": C.ADAPTER_COMMIT,
        "dev_inputs_sha256": C.EXPECT["dev.inputs.jsonl"],
        "dev_targets_sha256": C.EXPECT["dev.targets.jsonl"],
        "folds_sha256": C.EXPECT["folds.json"],
        "status": "STARTED",
    }
    (OUT / "provenance.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
    status = {"status": "STARTED"}
    try:
        import torch
        torch.set_num_threads(48)
        try:
            torch.set_num_interop_threads(1)
        except Exception:
            pass
        result["torch"] = torch.__version__
        import transformers
        result["transformers"] = transformers.__version__
        from glide import Glide
        from r1.c3.m1_model_adapters import StructuredChoiceAdapter
        from r1.c3.train.types import BIN_OPTIONS, DecisionPrompt

        snap("before.txt")
        t0 = time.perf_counter()
        g = Glide.from_pretrained(MODEL, device="cpu", dtype=torch.bfloat16, vision=False)
        result["cpu_load_s"] = time.perf_counter() - t0
        result["rss_mib_after_load"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
        result["vision_loaded"] = bool(g.vision)
        result["midloop"] = (g.network.backbone.recurrence if getattr(g.network.backbone, "recurrence", None) else None)
        result["backbone_class"] = g.network.backbone.__class__.__name__
        snap("loaded.txt")

        adapter = StructuredChoiceAdapter("glide-27b")

        known_raw_buf = []

        def _readout_hook(module, inputs, output):
            out = output[0] if isinstance(output, (tuple, list)) else output
            if torch.is_tensor(out):
                known_raw_buf.append({"shape": list(out.shape),
                                      "values": out.detach().float().cpu().tolist()})

        _ro_handle = g.network.readout.register_forward_hook(_readout_hook)

        def to_prompt(row):
            p = row["prompt"]
            opts = tuple(p["options"])
            if opts != tuple(BIN_OPTIONS):
                raise ValueError("dev prompt options differ from canonical BIN_OPTIONS")
            return DecisionPrompt(
                state=p["state"], proposal=p["proposal"], question=p["question"], options=opts,
                group=row["instance"], meta={"proposal_id": row["proposal_id"], "split": "dev"},
            )

        def call(prompt, with_edit):
            req_w, req_wo = adapter.render_request(prompt)
            req_obj = req_w if with_edit else req_wo
            t = time.perf_counter()
            resp = g.decide(state=req_obj["state"], questions=req_obj["questions"])
            dt = time.perf_counter() - t
            probs = adapter.parse_response(resp)
            return dt, [float(x) for x in probs], resp.get("usage") if isinstance(resp, dict) else None

        # Three known-answer probes before any scoring row.
        known = []
        known_vecs = []
        for req in KNOWN_REQUESTS:
            known_raw_buf.clear()
            t = time.perf_counter()
            resp = g.decide(state=req["state"], questions=req["questions"])
            dt = time.perf_counter() - t
            known.append({"request": req["name"], "latency_s": dt, "response": resp,
                          "raw_readout_calls": json.loads(json.dumps(known_raw_buf))})
            for qk, ans in resp.get("answers", {}).items():
                probs = ans.get("probabilities")
                if probs:
                    known_vecs.append([float(v) for v in probs.values()])
        diffs = []
        for i in range(len(known_vecs)):
            for j in range(i + 1, len(known_vecs)):
                if len(known_vecs[i]) == len(known_vecs[j]):
                    diffs.append(float(np.max(np.abs(np.asarray(known_vecs[i]) - np.asarray(known_vecs[j])))))
        _ro_handle.remove()
        known_ok = bool(len(known_vecs) >= 3 and diffs and max(diffs) > 1e-3)
        (OUT / "known_answers.json").write_text(json.dumps(
            {"requests": known, "max_pairwise_abs_diff": max(diffs) if diffs else 0.0,
             "vectors_differ": known_ok}, indent=1, sort_keys=True) + "\n")
        print("KNOWN_ANSWERS", json.dumps({"n_requests": len(known), "max_diff": max(diffs) if diffs else 0.0,
                                           "vectors_differ": known_ok}), flush=True)
        if not known_ok:
            raise RuntimeError("known-answer vectors do not differ; refusing to score rows")

        rows = []
        times_with, times_without = [], []
        first5_written = False
        stop_reason = None
        fobj = rows_path.open("a")
        for idx, row in enumerate(inputs):
            pid = row["proposal_id"]
            rec = {
                "row_index": idx, "proposal_id": pid, "instance": row["instance"], "node": row["node"],
                "fold": fold_of.get(row["instance"]),
                "model": "glide-27b", "repo": "fastino/GLiDE-27B",
                "revision": "061c7d4312670f98261c007f5fd24851a64124dc",
                "device": "cpu", "with_edit": None, "without_edit": None,
                "with_edit_rps": None, "without_edit_rps": None,
                "with_edit_rps_no_effect": None, "with_edit_rps_conditional": None,
                "without_edit_rps_no_effect": None, "without_edit_rps_conditional": None,
                "with_edit_brier": None, "without_edit_brier": None,
                "with_edit_latency_s": None, "without_edit_latency_s": None,
                "with_edit_usage": None, "without_edit_usage": None,
                "status": "ok", "error": None,
            }
            try:
                tgt = targets.get(pid)
                if tgt is None:
                    raise ValueError("missing target")
                prompt = to_prompt(row)
                dt_w, p_w_raw, usage_w = call(prompt, True)
                dt_wo, p_wo_raw, usage_wo = call(prompt, False)
                p_w = C.validate_vector(p_w_raw)
                p_wo = C.validate_vector(p_wo_raw)
                y = np.asarray(tgt["y"], dtype=float)
                ne_w, co_w, tot_w = C.rps_components(p_w, y)
                ne_wo, co_wo, tot_wo = C.rps_components(p_wo, y)
                rec.update({
                    "with_edit": [float(x) for x in p_w],
                    "without_edit": [float(x) for x in p_wo],
                    "with_edit_rps": float(tot_w),
                    "without_edit_rps": float(tot_wo),
                    "with_edit_rps_no_effect": float(ne_w),
                    "with_edit_rps_conditional": float(co_w),
                    "without_edit_rps_no_effect": float(ne_wo),
                    "without_edit_rps_conditional": float(co_wo),
                    "with_edit_brier": float(np.sum((p_w - y) ** 2)),
                    "without_edit_brier": float(np.sum((p_wo - y) ** 2)),
                    "with_edit_latency_s": dt_w,
                    "without_edit_latency_s": dt_wo,
                    "with_edit_usage": usage_w,
                    "without_edit_usage": usage_wo,
                })
                times_with.append(dt_w)
                times_without.append(dt_wo)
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
                check = {"n_rows": 5, "n_ok": len(ok5), "vectors_ok": True, "checks": [],
                         "vectors_differ_between_rows": False}
                uniq_w, uniq_wo = set(), set()
                for r in ok5:
                    v1 = np.asarray(r["with_edit"], dtype=float)
                    v2 = np.asarray(r["without_edit"], dtype=float)
                    ok_v = (v1.shape == (12,) and v2.shape == (12,) and abs(v1.sum() - 1) < 1e-3
                            and abs(v2.sum() - 1) < 1e-3 and np.all(np.isfinite(v1)) and np.all(np.isfinite(v2)))
                    check["checks"].append({
                        "proposal_id": r["proposal_id"], "valid": bool(ok_v),
                        "with_sum": float(v1.sum()), "without_sum": float(v2.sum()),
                    })
                    if not ok_v:
                        check["vectors_ok"] = False
                    uniq_w.add(tuple(np.round(v1, 6).tolist()))
                    uniq_wo.add(tuple(np.round(v2, 6).tolist()))
                check["unique_with"] = len(uniq_w)
                check["unique_without"] = len(uniq_wo)
                check["vectors_differ_between_rows"] = bool(len(uniq_w) > 1 or len(uniq_wo) > 1)
                (OUT / "first5_check.json").write_text(json.dumps(check, indent=1, sort_keys=True) + "\n")
                print("FIRST5_CHECK", json.dumps({k: check[k] for k in (
                    "n_rows", "n_ok", "vectors_ok", "unique_with", "unique_without",
                    "vectors_differ_between_rows")}), flush=True)
                if not check["vectors_ok"]:
                    raise RuntimeError("first-5 vector validation failed")
                if not check["vectors_differ_between_rows"]:
                    raise RuntimeError("first-5 vectors do not differ between rows")
            if (idx + 1) % 5 == 0:
                elapsed = sum(times_with) + sum(times_without)
                print(f"progress rows={idx+1}/{len(inputs)} ok={len(times_with)} elapsed_calls_s={elapsed:.1f}", flush=True)
        fobj.close()
        result["rss_after_calls"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
        snap("after_calls.txt")
        meta = dict(result)
        meta.pop("status", None)
        summary = C.compute_summary(rows, targets, meta, times_with, times_without)
        summary["status"] = "DONE"
        summary["stop_reason"] = stop_reason
        (OUT / "glide_metrics.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")
        del g
        gc.collect()
        snap("after_free.txt")
        result["status"] = summary["status"]
        result["end_utc"] = iso_now()
        (OUT / "provenance.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
        status.update(status="DONE", end_utc=iso_now(), rows_scored=summary.get("rows_scored"))
        (OUT / "STATUS").write_text(json.dumps(status, sort_keys=True) + "\n")
        print(json.dumps({k: summary.get(k) for k in (
            "rows_total", "rows_scored", "mean_rps_with", "mean_rps_without",
            "mean_rps_no_effect_with", "mean_rps_conditional_with", "latency_s", "status"
        )}, indent=1), flush=True)
        return 0
    except BaseException as exc:
        status.update(status="FAILED", end_utc=iso_now(), error=f"{type(exc).__name__}: {exc}")
        (OUT / "STATUS").write_text(json.dumps(status, sort_keys=True) + "\n")
        result["status"] = "FAILED"
        result["error"] = f"{type(exc).__name__}: {exc}"
        result["traceback"] = traceback.format_exc()
        (OUT / "provenance.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
        snap("after_failure.txt")
        print(traceback.format_exc(), flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
