import json
import os
import resource
import statistics
import subprocess
import sys
import time
import traceback
from pathlib import Path

OUT = Path("/tmp/pbc-20261216-06-m1-lightning-cpu-c")
SRC_MAIN = Path("/tmp/pbc-20261216-06-m1-large-20261216a/src_main")
MODEL = "/ceph/dwong/m1-models-20261216/nemotron-3.5-lightning"
os.environ.setdefault("OMP_NUM_THREADS", "32")
os.environ.setdefault("MKL_NUM_THREADS", "32")
sys.path.insert(0, str(SRC_MAIN))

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
    result = {"model": "nemotron-3.5-lightning",
              "repo": "nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16",
              "revision": "a9904d24bcc1d289a1950fa9d2b978c47cf903b9",
              "dtype": "bfloat16", "device": "cpu", "threads": 32,
              "attempt": "20261216c", "host": "deepthought2",
              "tier": 1, "exploratory": True,
              "host_cpu_flag_avx512_bf16": lscpu_flag("avx512_bf16"),
              "status": "STARTED"}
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
        from r1.c3.train.types import BIN_OPTIONS, QUESTION, DecisionPrompt
        from r1.c3.m1_adapters import readout_distribution

        (OUT / "mem_before.txt").write_text(json.dumps(meminfo(), indent=1, sort_keys=True) + "\n")
        adapter = LightningReadoutAdapter()
        t0 = time.perf_counter()
        tok = AutoTokenizer.from_pretrained(MODEL, local_files_only=True)
        enc = lambda s: tok.encode(s, add_special_tokens=False)
        identifiers = {i: " " + chr(ord("A") + i) for i in range(12)}
        binding = adapter.bind(enc, prefix="Forecast category:", identifiers=identifiers,
                               reasoning_mode="raw_prefill_no_generation_no_chat_template")
        result["tokenizer_load_s"] = time.perf_counter() - t0
        result["binding"] = {k: v for k, v in binding.items() if k != "prefix_token_ids"}
        result["prefix_token_ids"] = binding["prefix_token_ids"]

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

        warm_s, warm_tokens, warm_probs = call(short, True)
        result["warmup_s"] = warm_s
        result["warmup_tokens"] = warm_tokens
        result["warmup_probs_sum"] = float(sum(warm_probs))
        measurements = []
        for label, prompt, with_edit in [
            ("short_with_edit", short, True),
            ("short_without_edit", short, False),
            ("short_with_edit_repeat", short, True),
            ("long_with_edit", long, True),
            ("long_without_edit", long, False),
        ]:
            dt, ntok, probs = call(prompt, with_edit)
            measurements.append({
                "label": label, "with_edit": with_edit, "wall_s": dt,
                "tokens": ntok, "probs_sum": float(sum(probs)), "probs_n": len(probs),
            })
        result["measurements"] = measurements
        short_times = [m["wall_s"] for m in measurements if m["label"].startswith("short_")]
        long_times = [m["wall_s"] for m in measurements if m["label"].startswith("long_")]
        short_tokens = [m["tokens"] for m in measurements if m["label"].startswith("short_")]
        long_tokens = [m["tokens"] for m in measurements if m["label"].startswith("long_")]
        result["short_seconds_per_row"] = {
            "mean": statistics.fmean(short_times), "median": statistics.median(short_times),
            "min": min(short_times), "max": max(short_times), "n": len(short_times),
            "tokens_median": statistics.median(short_tokens),
        }
        result["long_seconds_per_row"] = {
            "mean": statistics.fmean(long_times), "median": statistics.median(long_times),
            "min": min(long_times), "max": max(long_times), "n": len(long_times),
            "tokens_median": statistics.median(long_tokens),
        }
        mean_short = statistics.fmean(short_times)
        result["projected_total_seconds"] = {
            "181_rows_with_and_without_362_calls_at_short_mean": 362 * mean_short,
            "181_rows_one_call_each_at_short_mean": 181 * mean_short,
            "note": "Linear projection from measured synthetic row latency; excludes model load and I/O.",
        }
        result["rss_after_calls"] = peak_rss_mib()
        result["mem_after"] = meminfo()
        result["status"] = "DONE"
        (OUT / "lightning_cpu_measurement.json").write_text(
            json.dumps(result, indent=1, sort_keys=True) + "\n")
        print(json.dumps(result, indent=1, sort_keys=True), flush=True)
        return 0
    except BaseException as exc:
        result["status"] = "FAILED"
        result["error"] = f"{type(exc).__name__}: {exc}"
        result["traceback"] = traceback.format_exc()
        result["rss_after_failure"] = peak_rss_mib()
        (OUT / "lightning_cpu_measurement.json").write_text(
            json.dumps(result, indent=1, sort_keys=True) + "\n")
        print(json.dumps(result, indent=1, sort_keys=True), flush=True)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
