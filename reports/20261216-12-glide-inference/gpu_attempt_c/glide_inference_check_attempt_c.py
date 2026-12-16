"""GLiDE-27B inference soundness check: three obvious short requests, per-layer capture.

Mode 'cpu': native BF16 on CPU, unpatched Glide code, no device split.
Mode 'gpu': same requests split over the two L40S cards with the script-only device-safe _lerp
            and accelerate compatibility shim used by the M1 scoring run.
Forward hooks only observe; they do not alter model code or weights.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import resource
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import torch

MODEL = "/ceph/dwong/m1-models-20261216/glide-27b"

REQUESTS = [
    {
        "name": "readme_quickstart",
        "state": {
            "ticket": "I was charged twice for order #4821 and the second charge is still pending.",
            "customer_tier": "gold",
        },
        "questions": {
            "intent": {
                "type": "choice",
                "instructions": "What does the customer want?",
                "criteria": {
                    "refund": "Get money back",
                    "cancel": "Cancel the order",
                    "track": "Track a delivery",
                    "other": "Something else",
                },
            },
            "urgent": {
                "type": "noul",
                "instructions": "Should this ticket be escalated today?",
            },
            "priority": {
                "type": "score",
                "instructions": "What support priority should this ticket get?",
                "criteria": [
                    "low: no impact on the customer",
                    "medium: the customer is inconvenienced",
                    "high: the customer has lost money or cannot use the service",
                ],
            },
        },
    },
    {
        "name": "colour",
        "state": "A red apple sits on the table.",
        "questions": {
            "colour": {
                "type": "choice",
                "instructions": "Which of these is a colour?",
                "criteria": {
                    "red": "Red",
                    "table": "Table",
                    "monday": "Monday",
                    "seven": "Seven",
                },
            },
        },
    },
    {
        "name": "capital",
        "state": "The capital of France is Paris.",
        "questions": {
            "capital": {
                "type": "choice",
                "instructions": "What is the capital of France?",
                "criteria": {"Paris": "Paris", "London": "London", "Berlin": "Berlin"},
            },
        },
    },
]


def iso_now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("cpu", "gpu"), required=True)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--threads", type=int, default=48)
    ap.add_argument("--reserve-mib", type=int, default=6144)
    args = ap.parse_args()

    OUT = args.out
    if OUT.exists():
        raise SystemExit(f"refusing to reuse existing output directory {OUT}")
    OUT.mkdir(parents=True, mode=0o700)

    env = {
        "mode": args.mode,
        "host": os.uname().nodename,
        "start_utc": iso_now(),
        "python": sys.version.split()[0],
        "executable": sys.executable,
        "torch": torch.__version__,
        "cuda_available": bool(torch.cuda.is_available()),
        "cuda_visible_devices": os.environ.get("CUDA_VISIBLE_DEVICES"),
        "threads": args.threads,
        "reserve_mib": args.reserve_mib,
        "model_local_dir": MODEL,
        "vision": False,
        "dtype": "bfloat16",
        "unpatched_glide_code": args.mode == "cpu",
        "device_split": args.mode == "gpu",
    }
    try:
        import transformers
        import accelerate
        env["transformers"] = transformers.__version__
        env["accelerate"] = accelerate.__version__
    except Exception as exc:  # noqa: BLE001
        env["package_error"] = f"{type(exc).__name__}: {exc}"
    (OUT / "env.json").write_text(json.dumps(env, indent=1, sort_keys=True) + "\n")

    status = {"status": "STARTED", "mode": args.mode}
    try:
        if args.mode == "cpu":
            torch.set_num_threads(args.threads)
            try:
                torch.set_num_interop_threads(1)
            except Exception:
                pass
            from glide import Glide
        else:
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

        t0 = time.perf_counter()
        g = Glide.from_pretrained(MODEL, device="cpu", dtype=torch.bfloat16, vision=False)
        env["load_s"] = time.perf_counter() - t0
        env["rss_mib_after_load"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
        env["temperature"] = g.temperature
        env["codes_first12"] = g.codes[:12]
        env["midloop"] = (g.network.backbone.recurrence if getattr(g.network.backbone, "recurrence", None) else None)
        env["network_class"] = g.network.__class__.__name__
        env["backbone_class"] = g.network.backbone.__class__.__name__

        if args.mode == "gpu":
            free = {i: torch.cuda.mem_get_info(i)[0] // (1024 * 1024) for i in (0, 1)}
            env["free_mib_before_dispatch"] = free
            caps = {i: free[i] - args.reserve_mib for i in (0, 1)}
            env["caps_mib"] = caps
            if min(free.values()) < 2048 or min(caps.values()) < 22000 or sum(caps.values()) < 52000:
                status.update(status="REFUSED_INSUFFICIENT_FREE_MEMORY", end_utc=iso_now())
                (OUT / "env.json").write_text(json.dumps(env, indent=1, sort_keys=True) + "\n")
                (OUT / "STATUS").write_text(json.dumps(status, sort_keys=True) + "\n")
                return 2
            t1 = time.perf_counter()
            dmap = infer_auto_device_map(
                g.network,
                max_memory={0: f"{caps[0]}MiB", 1: f"{caps[1]}MiB"},
                no_split_module_classes=["Qwen3_5DecoderLayer"],
            )
            bad = {k: v for k, v in dmap.items() if not (isinstance(v, int) and v in (0, 1))}
            if bad:
                status.update(status="REFUSED_DEVICE_MAP_NOT_2GPU", bad={str(k): str(v) for k, v in list(bad.items())[:20]}, end_utc=iso_now())
                (OUT / "env.json").write_text(json.dumps(env, indent=1, sort_keys=True) + "\n")
                (OUT / "STATUS").write_text(json.dumps(status, sort_keys=True) + "\n")
                return 2
            g.network = dispatch_model(g.network, device_map=dmap)
            g.device = "cuda:0"
            env["dispatch_s"] = time.perf_counter() - t1
            env["device_map_count"] = {"0": sum(1 for v in dmap.values() if v == 0),
                                       "1": sum(1 for v in dmap.values() if v == 1)}
            env["device_map"] = {str(k): v for k, v in dmap.items()}
            torch.cuda.synchronize(0)
            torch.cuda.synchronize(1)
            env["alloc_bytes_after_load"] = {
                "0": int(torch.cuda.memory_allocated(0)), "1": int(torch.cuda.memory_allocated(1))}
            env["free_mib_after_load"] = {i: torch.cuda.mem_get_info(i)[0] // (1024 * 1024) for i in (0, 1)}

        # Observation-only hooks.
        state = {"req": -1, "call": 0}
        layer_records = []
        vectors = {}

        def make_layer_hook(li):
            def hook(module, inputs, output):
                out = output[0] if isinstance(output, (tuple, list)) else output
                if not torch.is_tensor(out):
                    return
                v = out[:, -1, :]
                finite = bool(torch.isfinite(v).all().item()) if v.is_floating_point() else True
                rec = {
                    "req": state["req"], "call": state["call"], "layer": li,
                    "device": str(v.device), "finite": finite,
                    "nan": int(torch.isnan(v).sum().item()) if v.is_floating_point() else 0,
                    "inf": int(torch.isinf(v).sum().item()) if v.is_floating_point() else 0,
                    "max_abs": float(v.detach().float().abs().max().item()) if finite else None,
                }
                layer_records.append(rec)
                vectors[f"r{state['req']}_c{state['call']}_l{li}"] = v.detach().float().cpu().numpy().copy()
                state["call"] += 1
            return hook

        handles = [layer.register_forward_hook(make_layer_hook(i))
                   for i, layer in enumerate(g.network.backbone.layers)]
        readout_calls = []

        def readout_hook(module, inputs, output):
            out = output[0] if isinstance(output, (tuple, list)) else output
            if torch.is_tensor(out):
                arr = out.detach().float().cpu().tolist()
                readout_calls.append({"shape": list(out.shape), "values": arr})

        handles.append(g.network.readout.register_forward_hook(readout_hook))

        responses = []
        raw_logits = []
        for ri, req in enumerate(REQUESTS):
            state["req"] = ri
            state["call"] = 0
            readout_calls.clear()
            t = time.perf_counter()
            resp = g.decide(state=req["state"], questions=req["questions"])
            dt = time.perf_counter() - t
            responses.append({"request": req["name"], "latency_s": dt, "response": resp})
            raw_logits.append({
                "request": req["name"],
                "question_keys": list(req["questions"].keys()),
                "n_readout_calls": len(readout_calls),
                "calls": json.loads(json.dumps(readout_calls)),
            })
            print(json.dumps({"request": req["name"], "latency_s": dt,
                              "answers": resp.get("answers"), "readout_calls": len(readout_calls)}))

        for h in handles:
            h.remove()

        (OUT / "requests.json").write_text(json.dumps(REQUESTS, indent=1, sort_keys=True) + "\n")
        (OUT / "responses.json").write_text(json.dumps(responses, indent=1, sort_keys=True) + "\n")
        (OUT / "raw_logits.json").write_text(json.dumps(raw_logits, indent=1, sort_keys=True) + "\n")
        (OUT / "layer_capture.json").write_text(json.dumps(layer_records, indent=1, sort_keys=True) + "\n")
        np.savez_compressed(OUT / "layer_states.npz", **vectors)

        env["end_utc"] = iso_now()
        env["rss_mib_after_calls"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
        if args.mode == "gpu":
            env["free_mib_after_calls"] = {i: torch.cuda.mem_get_info(i)[0] // (1024 * 1024) for i in (0, 1)}
            env["peak_alloc_bytes_after_calls"] = {
                "0": int(torch.cuda.max_memory_allocated(0)), "1": int(torch.cuda.max_memory_allocated(1))}
        env["n_layer_calls"] = len(layer_records)
        env["all_layer_calls_finite"] = all(r["finite"] for r in layer_records)
        (OUT / "env.json").write_text(json.dumps(env, indent=1, sort_keys=True) + "\n")
        status.update(status="DONE", end_utc=iso_now(),
                      layer_calls=len(layer_records),
                      all_finite=env["all_layer_calls_finite"])
        (OUT / "STATUS").write_text(json.dumps(status, sort_keys=True) + "\n")
        return 0
    except Exception as exc:  # noqa: BLE001
        status.update(status="FAILED", end_utc=iso_now(), error=f"{type(exc).__name__}: {exc}",
                      traceback=traceback.format_exc())
        (OUT / "STATUS").write_text(json.dumps(status, sort_keys=True) + "\n")
        print(traceback.format_exc(), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
