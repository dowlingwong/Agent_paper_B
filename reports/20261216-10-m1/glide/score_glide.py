import gc
import json
import os
import resource
import sys
import time
import traceback
from pathlib import Path

import numpy as np

OUT = Path(os.environ.get("OUT_DIR", "/ceph/dwong/m1-scoring-20261216/pbc-20261216-10-m1-glide"))
SRC_MAIN = os.environ.get("SRC_MAIN", "/tmp/pbc-20261216-06-m1-large-20261216a/src_main")
DATA = Path(os.environ.get("DATA_DIR", "/ceph/dwong/m1-scoring-20261216/data"))
MODEL = "/ceph/dwong/m1-models-20261216/glide-27b"

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, SRC_MAIN)
sys.path.insert(0, MODEL)
import m1_score_common as C  # noqa: E402


def snap(name, extra=""):
    try:
        text = (
            "host=" + os.uname().nodename + " utc=" + time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + "\n"
            + C.read_smi() + C.apps_smi() + extra)
        (OUT / name).write_text(text)
    except Exception:
        pass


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
        "device": "two L40S (deepthought2 GPU 0+1), CPU BF16 load then accelerate dispatch",
        "vision": False,
        "attempt": "20261216a",
        "host": "deepthought2",
        "tier": 1,
        "exploratory": True,
        "model_local_dir": MODEL,
        "adapter_commit": C.ADAPTER_COMMIT,
        "dev_inputs_sha256": C.EXPECT["dev.inputs.jsonl"],
        "dev_targets_sha256": C.EXPECT["dev.targets.jsonl"],
        "folds_sha256": C.EXPECT["folds.json"],
        "memory_policy": "caps = free - 2048 MiB reserve - 4096 MiB safety on each L40S; rebalanced layers to L40S1; stop cleanly if free < 2048 MiB on either card at start or before a row",
        "stop_rule_free_mib": 2048,
        "status": "STARTED",
    }
    (OUT / "provenance.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
    try:
        import torch
        if not hasattr(torch, "accelerator"):
            import types
            torch.accelerator = types.SimpleNamespace(current_accelerator=lambda: None)
        torch.set_num_threads(12)
        try:
            torch.set_num_interop_threads(1)
        except Exception:
            pass
        import accelerate.utils.imports as ai
        import accelerate.utils.modeling as am

        def _backend(check_available=True):
            if torch.cuda.is_available():
                return "cuda", torch.cuda
            return None, None

        ai.get_torch_accelerator_backend = _backend
        am.get_torch_accelerator_backend = _backend
        from accelerate import infer_auto_device_map, dispatch_model
        import glide.recurrent as GR

        def _lerp_safe(h, y, g):
            hf = h.float()
            yf = y.to(h.device).float()
            return (hf + g * (yf - hf)).to(h.dtype)

        GR._lerp = _lerp_safe
        from glide import Glide
        from r1.c3.m1_model_adapters import StructuredChoiceAdapter
        from r1.c3.train.types import BIN_OPTIONS, DecisionPrompt

        snap("before.txt")
        f = C.free_mib()
        result["free_mib_before"] = f
        caps = {i: f[i] - 6144 for i in (0, 1)}
        result["caps_mib"] = caps
        if min(f.values()) < 2048 or min(caps.values()) < 22000 or sum(caps.values()) < 52000:
            result["status"] = "REFUSED_INSUFFICIENT_FREE_MEMORY"
            (OUT / "provenance.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
            return 1
        adapter = StructuredChoiceAdapter("glide-27b")

        t0 = time.perf_counter()
        g = Glide.from_pretrained(MODEL, device="cpu", dtype=torch.bfloat16, vision=False)
        result["cpu_load_s"] = time.perf_counter() - t0
        result["rss_after_cpu_load"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
        snap("cpu_loaded.txt")

        t1 = time.perf_counter()
        dmap = infer_auto_device_map(
            g.network,
            max_memory={0: f"{caps[0]}MiB", 1: f"{caps[1]}MiB"},
            no_split_module_classes=["Qwen3_5DecoderLayer"],
        )
        bad = {k: v for k, v in dmap.items() if not (isinstance(v, int) and v in (0, 1))}
        if bad:
            result["device_map_bad"] = {str(k): str(v) for k, v in list(bad.items())[:20]}
            result["device_map_bad_count"] = len(bad)
            result["status"] = "REFUSED_DEVICE_MAP_NOT_2GPU"
            (OUT / "provenance.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
            return 1
        result["device_map"] = {str(k): v for k, v in dmap.items()}
        counts = {"0": sum(1 for v in dmap.values() if v == 0), "1": sum(1 for v in dmap.values() if v == 1)}
        result["device_map_count"] = counts
        if min(counts.values()) == 0:
            result["status"] = "REFUSED_SINGLE_GPU_MAP"
            (OUT / "provenance.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
            return 1
        g.network = dispatch_model(g.network, device_map=dmap)
        g.device = "cuda:0"
        result["dispatch_s"] = time.perf_counter() - t1
        torch.cuda.synchronize(0)
        torch.cuda.synchronize(1)
        result["peak_alloc_bytes_after_load"] = {
            "0": int(torch.cuda.max_memory_allocated(0)),
            "1": int(torch.cuda.max_memory_allocated(1)),
        }
        result["alloc_bytes_after_load"] = {
            "0": int(torch.cuda.memory_allocated(0)),
            "1": int(torch.cuda.memory_allocated(1)),
        }
        snap("loaded.txt")
        free_loaded = C.free_mib()
        result["free_mib_after_load"] = free_loaded
        if free_loaded[0] < 2048 or free_loaded[1] < 2048:
            result["status"] = "STOPPED_CARD_NEEDED_AT_LOAD"
            del g
            gc.collect()
            torch.cuda.empty_cache()
            snap("after_free.txt")
            (OUT / "provenance.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
            return 2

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

        warm_prompt = DecisionPrompt(
            state="SYNTHETIC STATE (engineering check)", proposal="NO EDIT (synthetic check)",
            options=tuple(BIN_OPTIONS), group="synthetic",
            meta={"proposal_id": "synthetic", "split": "synthetic"},
        )
        warm_s, warm_probs, warm_usage = call(warm_prompt, True)
        result["warm_synthetic_request_s"] = warm_s
        result["warm_synthetic_distribution"] = warm_probs
        result["warm_synthetic_usage"] = warm_usage
        result["free_mib_after_warmup"] = C.free_mib()

        rows = []
        times_with, times_without = [], []
        first5_written = False
        stop_reason = None
        min_free = {"0": min(free_loaded[0], result["free_mib_after_warmup"][0]),
                    "1": min(free_loaded[1], result["free_mib_after_warmup"][1])}
        fobj = rows_path.open("a")
        for idx, row in enumerate(inputs):
            if idx > 0:
                cur = C.free_mib()
                min_free["0"] = min(min_free["0"], cur[0])
                min_free["1"] = min(min_free["1"], cur[1])
                if cur[0] < 2048 or cur[1] < 2048:
                    stop_reason = f"free memory below 2048 MiB before row {idx}: {cur}"
                    break
            pid = row["proposal_id"]
            rec = {
                "row_index": idx, "proposal_id": pid, "instance": row["instance"], "node": row["node"],
                "fold": fold_of.get(row["instance"]),
                "model": "glide-27b", "repo": "fastino/GLiDE-27B",
                "revision": "061c7d4312670f98261c007f5fd24851a64124dc",
                "with_edit": None, "without_edit": None,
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
                check = {"n_rows": 5, "n_ok": len(ok5), "vectors_ok": True, "checks": []}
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
                (OUT / "first5_check.json").write_text(json.dumps(check, indent=1, sort_keys=True) + "\n")
                print("FIRST5_CHECK", json.dumps({k: check[k] for k in ("n_rows", "n_ok", "vectors_ok")}), flush=True)
                if not check["vectors_ok"]:
                    raise RuntimeError("first-5 vector validation failed")
            if (idx + 1) % 5 == 0:
                print(f"progress rows={idx+1}/{len(inputs)} ok={len(times_with)} free={C.free_mib()}", flush=True)
        fobj.close()
        result["min_free_mib_during_calls"] = min_free
        result["peak_alloc_bytes_after_calls"] = {
            "0": int(torch.cuda.max_memory_allocated(0)),
            "1": int(torch.cuda.max_memory_allocated(1)),
        }
        result["rss_after_calls"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
        snap("after_calls.txt")
        meta = dict(result)
        meta.pop("status", None)
        summary = C.compute_summary(rows, targets, meta, times_with, times_without)
        summary["status"] = "STOPPED_CARD_NEEDED" if stop_reason else "DONE"
        summary["stop_reason"] = stop_reason
        (OUT / "glide_metrics.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")
        del g
        gc.collect()
        torch.cuda.empty_cache()
        time.sleep(2)
        snap("after_free.txt")
        result["status"] = summary["status"]
        result["stop_reason"] = stop_reason
        (OUT / "provenance.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
        print(json.dumps({k: summary.get(k) for k in (
            "rows_total", "rows_scored", "mean_rps_with", "mean_rps_without",
            "mean_rps_no_effect_with", "mean_rps_conditional_with", "latency_s", "status"
        )}, indent=1), flush=True)
        return 0 if stop_reason is None else 2
    except BaseException as exc:
        result["status"] = "FAILED"
        result["error"] = f"{type(exc).__name__}: {exc}"
        result["traceback"] = traceback.format_exc()
        snap("after_failure.txt")
        (OUT / "provenance.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
        print(json.dumps(result, indent=1, sort_keys=True), flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
