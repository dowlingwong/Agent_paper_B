import gc
import json
import os
import resource
import statistics
import subprocess
import sys
import time
import traceback
from pathlib import Path

OUT = Path("/tmp/pbc-20261216-06-m1-large-gpu-d/glide")
SRC_MAIN = Path("/tmp/pbc-20261216-06-m1-large-20261216a/src_main")
MODEL = "/ceph/dwong/m1-models-20261216/glide-27b"
os.environ.setdefault("OMP_NUM_THREADS", "16")
os.environ.setdefault("MKL_NUM_THREADS", "16")
sys.path.insert(0, str(SRC_MAIN))
sys.path.insert(0, MODEL)

def smi():
    return subprocess.check_output([
        "nvidia-smi", "--query-gpu=index,uuid,name,memory.total,memory.used,memory.free",
        "--format=csv,noheader"]).decode()

def apps():
    return subprocess.check_output([
        "nvidia-smi", "--query-compute-apps=gpu_uuid,pid,process_name,used_memory",
        "--format=csv,noheader"]).decode()

def snap(name, extra=""):
    (OUT / name).write_text(
        "host=" + subprocess.check_output(["hostname"]).decode().strip()
        + " utc=" + time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + "\n"
        + smi() + apps() + extra)

def free_mib():
    lines = smi().strip().splitlines()
    out = {}
    for line in lines:
        parts = [p.strip() for p in line.split(",")]
        out[int(parts[0])] = int(parts[5].split()[0])
    return out

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    result = {"model": "glide-27b", "repo": "fastino/GLiDE-27B",
              "revision": "061c7d4312670f98261c007f5fd24851a64124dc",
              "dtype": "bfloat16", "vision": False, "tier": 1, "exploratory": True,
              "attempt": "20261216d", "host": "deepthought2",
              "sharding": "CPU BF16 load then accelerate dispatch_model over L40S 0+1",
              "status": "STARTED"}
    try:
        import torch
        if not hasattr(torch, "accelerator"):
            import types
            torch.accelerator = types.SimpleNamespace(current_accelerator=lambda: None)
        torch.set_num_threads(16)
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
        from r1.c3.train.types import BIN_OPTIONS, QUESTION, DecisionPrompt

        snap("before.txt")
        f = free_mib()
        caps = {i: f[i] - 2048 for i in (0, 1)}
        result["free_mib_before"] = f
        result["caps_mib"] = caps
        if sum(caps.values()) < 52000 or min(caps.values()) < 24000:
            result["status"] = "REFUSED_INSUFFICIENT_FREE_MEMORY"
            (OUT / "glide_measurement.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
            return 1
        adapter = StructuredChoiceAdapter("glide-27b")
        state_short = "Synthetic development state. " + (
            "Node synthetic_task; memory synthetic; budget trial synthetic; incumbent configuration synthetic; "
            "recent kept synthetic edit; validation metric synthetic. " * 8)
        state_long = state_short * 4
        proposal = (
            "Synthetic proposed edit: replace synthetic_parameter 0.01 with 0.02 in synthetic_train.py; "
            "active key; numeric key; not evaluated before.")
        short = DecisionPrompt(state=state_short, proposal=proposal, question=QUESTION,
                               options=tuple(BIN_OPTIONS), group="synthetic",
                               meta={"proposal_id": "synthetic-short", "split": "synthetic"})
        long = DecisionPrompt(state=state_long, proposal=proposal, question=QUESTION,
                              options=tuple(BIN_OPTIONS), group="synthetic-long",
                              meta={"proposal_id": "synthetic-long", "split": "synthetic"})
        result["synthetic_lengths_chars"] = {"state_short": len(state_short), "state_long": len(state_long),
                                             "proposal": len(proposal)}

        t0 = time.perf_counter()
        g = Glide.from_pretrained(MODEL, device="cpu", dtype=torch.bfloat16, vision=False)
        result["cpu_load_s"] = time.perf_counter() - t0
        result["rss_after_cpu_load"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
        snap("cpu_loaded.txt")

        t1 = time.perf_counter()
        dmap = infer_auto_device_map(
            g.network,
            max_memory={0: f"{caps[0]}MiB", 1: f"{caps[1]}MiB"},
            no_split_module_classes=["Qwen3_5DecoderLayer"])
        bad = {k: v for k, v in dmap.items() if not (isinstance(v, int) and v in (0, 1))}
        if bad:
            result["device_map_bad"] = {str(k): str(v) for k, v in list(bad.items())[:20]}
            result["device_map_bad_count"] = len(bad)
            result["status"] = "REFUSED_DEVICE_MAP_NOT_2GPU"
            (OUT / "glide_measurement.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
            return 1
        result["device_map"] = {str(k): v for k, v in dmap.items()}
        result["device_map_count"] = {"0": sum(1 for v in dmap.values() if v == 0),
                                      "1": sum(1 for v in dmap.values() if v == 1)}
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

        def call(prompt, with_edit):
            req_w, req_wo = adapter.render_request(prompt)
            req_obj = req_w if with_edit else req_wo
            t = time.perf_counter()
            resp = g.decide(state=req_obj["state"], questions=req_obj["questions"])
            dt = time.perf_counter() - t
            probs = adapter.parse_response(resp)
            return dt, [float(x) for x in probs], resp.get("usage"), resp.get("answers")

        warm_s, warm_probs, warm_usage, warm_ans = call(short, True)
        result["warmup_s"] = warm_s
        result["warmup_probs_sum"] = float(sum(warm_probs))
        result["warmup_usage"] = warm_usage
        measurements = []
        for label, prompt, with_edit in [
            ("short_with_edit", short, True),
            ("short_without_edit", short, False),
            ("short_with_edit_repeat", short, True),
            ("long_with_edit", long, True),
            ("long_without_edit", long, False),
        ]:
            dt, probs, usage, ans = call(prompt, with_edit)
            measurements.append({
                "label": label, "with_edit": with_edit, "wall_s": dt,
                "probs_sum": float(sum(probs)), "probs_n": len(probs), "usage": usage,
            })
        result["measurements"] = measurements
        short_times = [m["wall_s"] for m in measurements if m["label"].startswith("short_")]
        long_times = [m["wall_s"] for m in measurements if m["label"].startswith("long_")]
        result["short_seconds_per_row"] = {
            "mean": statistics.fmean(short_times), "median": statistics.median(short_times),
            "min": min(short_times), "max": max(short_times), "n": len(short_times),
        }
        result["long_seconds_per_row"] = {
            "mean": statistics.fmean(long_times), "median": statistics.median(long_times),
            "min": min(long_times), "max": max(long_times), "n": len(long_times),
        }
        mean_short = statistics.fmean(short_times)
        result["projected_total_seconds"] = {
            "181_rows_with_and_without_362_calls_at_short_mean": 362 * mean_short,
            "181_rows_one_call_each_at_short_mean": 181 * mean_short,
            "note": "Linear projection from measured synthetic row latency; excludes CPU load, dispatch/cache warmup and I/O.",
        }
        result["peak_alloc_bytes_after_calls"] = {
            "0": int(torch.cuda.max_memory_allocated(0)),
            "1": int(torch.cuda.max_memory_allocated(1)),
        }
        result["rss_after_calls"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
        snap("after_calls.txt")
        del g
        gc.collect()
        torch.cuda.empty_cache()
        time.sleep(2)
        snap("after_free.txt")
        result["status"] = "DONE"
        (OUT / "glide_measurement.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
        print(json.dumps(result, indent=1, sort_keys=True), flush=True)
        return 0
    except BaseException as exc:
        result["status"] = "FAILED"
        result["error"] = f"{type(exc).__name__}: {exc}"
        result["traceback"] = traceback.format_exc()
        try:
            snap("after_failure.txt")
        except Exception:
            pass
        (OUT / "glide_measurement.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
        print(json.dumps(result, indent=1, sort_keys=True), flush=True)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
