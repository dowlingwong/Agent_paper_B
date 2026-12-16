import json
import os
import resource
import subprocess
import sys
import time
import traceback
from pathlib import Path

import numpy as np

OUT = Path(os.environ.get("OUT_DIR", "/ceph/dwong/m1-scoring-20261216/pbc-20261216-10-m1-cpu/lightning"))
SRC_MAIN = os.environ.get("SRC_MAIN", "/tmp/pbc-20261216-06-m1-large-20261216a/src_main")
DATA = Path(os.environ.get("DATA_DIR", "/ceph/dwong/m1-scoring-20261216/data"))
MODEL = os.environ.get("MODEL_PATH", "/ceph/dwong/m1-models-20261216/nemotron-3.5-lightning")

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, SRC_MAIN)
import m1_score_common as C  # noqa: E402


def lscpu_flag(flag):
    out = subprocess.check_output(["lscpu"]).decode()
    return flag in out


def meminfo():
    out = {}
    for line in Path("/proc/meminfo").read_text().splitlines():
        k, v = line.split(":", 1)
        out[k.strip()] = v.strip()
    return out


def peak_rss_mib():
    ru = resource.getrusage(resource.RUSAGE_SELF)
    rss = ru.ru_maxrss / 1024.0
    hwm = None
    try:
        for line in Path("/proc/self/status").read_text().splitlines():
            if line.startswith("VmHWM:"):
                hwm = int(line.split()[1]) / 1024.0
    except Exception:
        pass
    return {"ru_maxrss_mib": rss, "VmHWM_mib": hwm}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows_path = OUT / "lightning_rows.jsonl"
    if rows_path.exists() and rows_path.stat().st_size > 0:
        raise SystemExit("refusing to reuse nonempty fresh output directory")
    inputs, targets, folds, fold_of = C.verify_inputs(DATA)
    result = {
        "model": "nemotron-3.5-lightning",
        "repo": "nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16",
        "revision": "a9904d24bcc1d289a1950fa9d2b978c47cf903b9",
        "dtype": "bfloat16",
        "device": "cpu",
        "threads": 32,
        "attempt": "20261216a",
        "host": "deepthought2",
        "tier": 1,
        "exploratory": True,
        "host_cpu_flag_avx512_bf16": lscpu_flag("avx512_bf16"),
        "model_local_dir": MODEL,
        "adapter_commit": C.ADAPTER_COMMIT,
        "dev_inputs_sha256": C.EXPECT["dev.inputs.jsonl"],
        "dev_targets_sha256": C.EXPECT["dev.targets.jsonl"],
        "folds_sha256": C.EXPECT["folds.json"],
        "status": "STARTED",
    }
    (OUT / "provenance.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
    try:
        import torch
        if not hasattr(torch, "accelerator"):
            import types
            torch.accelerator = types.SimpleNamespace(current_accelerator=lambda: None)
        torch.set_num_threads(32)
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
        from transformers import AutoTokenizer, AutoModelForCausalLM, AutoConfig
        from r1.c3.m1_model_adapters import LightningReadoutAdapter
        from r1.c3.train.types import BIN_OPTIONS, DecisionPrompt
        from r1.c3.m1_adapters import readout_distribution

        (OUT / "mem_before.txt").write_text(json.dumps(meminfo(), indent=1, sort_keys=True) + "\n")
        adapter = LightningReadoutAdapter()
        t0 = time.perf_counter()
        tok = AutoTokenizer.from_pretrained(MODEL, local_files_only=True)
        enc = lambda s: tok.encode(s, add_special_tokens=False)
        identifiers = {i: " " + chr(ord("A") + i) for i in range(12)}
        binding = adapter.bind(
            enc, prefix="Forecast category:", identifiers=identifiers,
            reasoning_mode="raw_prefill_no_generation_no_chat_template",
        )
        result["tokenizer_load_s"] = time.perf_counter() - t0
        result["binding"] = {k: v for k, v in binding.items() if k != "prefix_token_ids"}
        result["prefix_token_ids"] = binding["prefix_token_ids"]

        t1 = time.perf_counter()
        config = AutoConfig.from_pretrained(MODEL, local_files_only=True)
        result["config_use_mamba_kernels"] = getattr(config, "use_mamba_kernels", None)
        load_note = "default"
        try:
            model = AutoModelForCausalLM.from_pretrained(
                MODEL, torch_dtype=torch.bfloat16, local_files_only=True,
                low_cpu_mem_usage=True, device_map="cpu")
        except Exception as exc:
            load_note = f"default_failed_then_use_mamba_kernels_false: {type(exc).__name__}: {exc}"
            config.use_mamba_kernels = False
            model = AutoModelForCausalLM.from_pretrained(
                MODEL, config=config, torch_dtype=torch.bfloat16, local_files_only=True,
                low_cpu_mem_usage=True, device_map="cpu")
        model.eval()
        result["load_s"] = time.perf_counter() - t1
        result["load_note"] = load_note
        result["rss_after_load"] = peak_rss_mib()
        cat_ids = [int(binding["category_token_ids"][str(i)]) for i in range(12)]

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
            req_w, req_wo = adapter.render_request(prompt, binding)
            req_obj = req_w if with_edit else req_wo
            ids = tok.encode(req_obj["prompt"], add_special_tokens=False)
            x = torch.tensor([ids], dtype=torch.long)
            t = time.perf_counter()
            with torch.inference_mode():
                out = model(input_ids=x, use_cache=False)
                logits = out.logits[0, -1]
                vals = [float(logits[i]) for i in cat_ids]
            dt = time.perf_counter() - t
            dist = readout_distribution({str(i): vals[i] for i in range(12)}, binding)
            return dt, len(ids), [float(v) for v in dist]

        warm_prompt = DecisionPrompt(
            state="SYNTHETIC STATE (engineering check)", proposal="NO EDIT (synthetic check)",
            options=tuple(BIN_OPTIONS), group="synthetic",
            meta={"proposal_id": "synthetic", "split": "synthetic"},
        )
        warm_s, warm_tokens, warm_probs = call(warm_prompt, True)
        result["warm_synthetic_request_s"] = warm_s
        result["warm_synthetic_tokens"] = warm_tokens
        result["warm_synthetic_distribution"] = warm_probs

        rows = []
        times_with, times_without = [], []
        first5_written = False
        f = rows_path.open("a")
        for idx, row in enumerate(inputs):
            pid = row["proposal_id"]
            rec = {
                "row_index": idx, "proposal_id": pid, "instance": row["instance"], "node": row["node"],
                "fold": fold_of.get(row["instance"]),
                "model": "nemotron-3.5-lightning",
                "repo": "nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16",
                "revision": "a9904d24bcc1d289a1950fa9d2b978c47cf903b9",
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
                dt_w, ntok_w, p_w_raw = call(prompt, True)
                dt_wo, ntok_wo, p_wo_raw = call(prompt, False)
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
                    "with_edit_usage": {"prompt_tokens": ntok_w},
                    "without_edit_usage": {"prompt_tokens": ntok_wo},
                })
                times_with.append(dt_w)
                times_without.append(dt_wo)
            except Exception as exc:
                rec["status"] = "failed"
                rec["error"] = f"{type(exc).__name__}: {exc}"
            rows.append(rec)
            f.write(json.dumps(rec, sort_keys=True) + "\n")
            f.flush()
            os.fsync(f.fileno())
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
            if (idx + 1) % 10 == 0:
                print(f"progress rows={idx+1}/{len(inputs)} ok={len(times_with)}", flush=True)
        f.close()
        result["rss_after_calls"] = peak_rss_mib()
        result["mem_after"] = meminfo()
        meta = dict(result)
        meta.pop("status", None)
        summary = C.compute_summary(rows, targets, meta, times_with, times_without)
        summary["status"] = "DONE"
        (OUT / "lightning_metrics.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")
        result["status"] = "DONE"
        (OUT / "provenance.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
        print(json.dumps({k: summary.get(k) for k in (
            "rows_total", "rows_scored", "mean_rps_with", "mean_rps_without",
            "mean_rps_no_effect_with", "mean_rps_conditional_with", "latency_s"
        )}, indent=1), flush=True)
        return 0
    except BaseException as exc:
        result["status"] = "FAILED"
        result["error"] = f"{type(exc).__name__}: {exc}"
        result["traceback"] = traceback.format_exc()
        result["rss_after_failure"] = peak_rss_mib()
        (OUT / "provenance.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
        print(json.dumps(result, indent=1, sort_keys=True), flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
