import json
import os
import resource
import statistics
import subprocess
import sys
import time
import traceback
from pathlib import Path

OUT = Path("/tmp/pbc-20261216-06-m1-d3ultra-cpu-c")
SRC_MAIN = Path("/tmp/pbc-20261216-06-m1-large-20261216a/src_main")
MODEL = "/ceph/dwong/m1-models-20261216/d3-ultra"
os.environ.setdefault("OMP_NUM_THREADS", "48")
os.environ.setdefault("MKL_NUM_THREADS", "48")
sys.path.insert(0, str(SRC_MAIN))

def lscpu_flag(flag):
    out = subprocess.check_output(["lscpu"]).decode()
    return flag in out

def peak_rss_mib():
    ru = resource.getrusage(resource.RUSAGE_SELF)
    return {"ru_maxrss_mib": ru.ru_maxrss / 1024.0}

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    result = {"model": "d3-ultra", "repo": "vllm-sr/d3-ultra",
              "revision": "3ac9ff15579ca9193a0d44f4fa9056f2ea62731d",
              "dtype": "bfloat16", "device": "cpu", "threads": 48,
              "attempt": "20261216c", "host": "deepthought2",
              "tier": 1, "exploratory": True,
              "note": "D3-Ultra runtime accepts one device only; dual-L40S split refused by runtime; CPU alternative measured",
              "host_cpu_flag_avx512_bf16": lscpu_flag("avx512_bf16"),
              "status": "STARTED"}
    try:
        import torch
        torch.set_num_threads(48)
        try:
            torch.set_num_interop_threads(1)
        except Exception:
            pass
        from transformers import AutoModel
        from r1.c3.m1_model_adapters import StructuredChoiceAdapter
        from r1.c3.train.types import BIN_OPTIONS, QUESTION, DecisionPrompt

        adapter = StructuredChoiceAdapter("d3-ultra")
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
        model = AutoModel.from_pretrained(
            MODEL, trust_remote_code=True, local_files_only=True,
            device="cpu", verify="fast")
        result["load_s"] = time.perf_counter() - t0
        result["rss_after_load"] = peak_rss_mib()
        result["max_input_tokens"] = getattr(model, "max_input_tokens", None)
        result["device"] = str(model.runtime.device)

        def call(prompt, with_edit):
            req_w, req_wo = adapter.render_request(prompt)
            req_obj = req_w if with_edit else req_wo
            t = time.perf_counter()
            resp = model.system_one(state=req_obj["state"], questions=req_obj["questions"])
            dt = time.perf_counter() - t
            probs = adapter.parse_response(resp)
            return dt, [float(x) for x in probs], resp.get("usage")

        warm_s, warm_probs, warm_usage = call(short, True)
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
            dt, probs, usage = call(prompt, with_edit)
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
            "note": "Linear projection from measured synthetic row latency; excludes model load and I/O.",
        }
        result["rss_after_calls"] = peak_rss_mib()
        result["status"] = "DONE"
        (OUT / "d3ultra_cpu_measurement.json").write_text(
            json.dumps(result, indent=1, sort_keys=True) + "\n")
        print(json.dumps(result, indent=1, sort_keys=True), flush=True)
        return 0
    except BaseException as exc:
        result["status"] = "FAILED"
        result["error"] = f"{type(exc).__name__}: {exc}"
        result["traceback"] = traceback.format_exc()
        result["rss_after_failure"] = peak_rss_mib()
        (OUT / "d3ultra_cpu_measurement.json").write_text(
            json.dumps(result, indent=1, sort_keys=True) + "\n")
        print(json.dumps(result, indent=1, sort_keys=True), flush=True)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
