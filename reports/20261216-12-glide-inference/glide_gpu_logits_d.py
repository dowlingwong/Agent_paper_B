"""Minimal GPU two-L40S direct-logits check (attempt d): actual _logits return values, no readout hook."""
import json, os, sys, time
from pathlib import Path
import numpy as np
import torch

MODEL = "/ceph/dwong/m1-models-20261216/glide-27b"
OUT = Path(os.environ.get("OUT_DIR", "/ceph/dwong/m1-scoring-20261216/pbc-20261216-12-glide-gpu-logits-d"))
sys.path.insert(0, MODEL)
REQUESTS = [
    {"name": "readme_quickstart",
     "state": {"ticket": "I was charged twice for order #4821 and the second charge is still pending.", "customer_tier": "gold"},
     "questions": {
         "intent": {"type": "choice", "instructions": "What does the customer want?",
                    "criteria": {"refund": "Get money back", "cancel": "Cancel the order", "track": "Track a delivery", "other": "Something else"}},
         "urgent": {"type": "noul", "instructions": "Should this ticket be escalated today?"},
         "priority": {"type": "score", "instructions": "What support priority should this ticket get?",
                      "criteria": ["low: no impact on the customer", "medium: the customer is inconvenienced", "high: the customer has lost money or cannot use the service"]}}},
    {"name": "colour", "state": "A red apple sits on the table.",
     "questions": {"colour": {"type": "choice", "instructions": "Which of these is a colour?",
                              "criteria": {"red": "Red", "table": "Table", "monday": "Monday", "seven": "Seven"}}}},
    {"name": "capital", "state": "The capital of France is Paris.",
     "questions": {"capital": {"type": "choice", "instructions": "What is the capital of France?",
                               "criteria": {"Paris": "Paris", "London": "London", "Berlin": "Berlin"}}}},
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if (OUT / "direct_logits.json").exists():
        raise SystemExit("refusing existing output")
    if not hasattr(torch, "accelerator"):
        import types
        torch.accelerator = types.SimpleNamespace(current_accelerator=lambda: None)
    import accelerate.utils.imports as ai
    import accelerate.utils.modeling as am
    def _backend(check_available=True):
        return ("cuda", torch.cuda) if torch.cuda.is_available() else (None, None)
    ai.get_torch_accelerator_backend = _backend
    am.get_torch_accelerator_backend = _backend
    from accelerate import infer_auto_device_map, dispatch_model
    import glide.recurrent as GR
    def _lerp_safe(h, y, g):
        hf = h.float(); yf = y.to(h.device).float()
        return (hf + g * (yf - hf)).to(h.dtype)
    GR._lerp = _lerp_safe
    from glide import Glide
    env = {"host": os.uname().nodename, "torch": torch.__version__,
           "start_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    t0 = time.perf_counter()
    g = Glide.from_pretrained(MODEL, device="cpu", dtype=torch.bfloat16, vision=False)
    env["load_s"] = time.perf_counter() - t0
    free = {i: torch.cuda.mem_get_info(i)[0] // (1024 * 1024) for i in (0, 1)}
    env["free_mib_before_dispatch"] = free
    caps = {i: free[i] - 5120 for i in (0, 1)}
    env["caps_mib"] = caps
    dmap = infer_auto_device_map(g.network, max_memory={0: f"{caps[0]}MiB", 1: f"{caps[1]}MiB"},
                                 no_split_module_classes=["Qwen3_5DecoderLayer"])
    env["device_map_count"] = {"0": sum(1 for v in dmap.values() if v == 0),
                               "1": sum(1 for v in dmap.values() if v == 1)}
    g.network = dispatch_model(g.network, device_map=dmap)
    g.device = "cuda:0"
    env["free_mib_after_dispatch"] = {i: torch.cuda.mem_get_info(i)[0] // (1024 * 1024) for i in (0, 1)}
    out = {"env": env, "requests": []}
    for req in REQUESTS:
        entries, vis = g._prepare(req)
        texts = [e[3] for e in entries]
        ids = g.tokenizer(texts, add_special_tokens=False)["input_ids"]
        seqs = list(ids)
        vis_list = [vis] * len(entries)
        # Direct forward through the model's own _logits (same path decide_batch calls).
        t = time.perf_counter()
        direct = g._logits(seqs, vis_list)
        dt_direct = time.perf_counter() - t
        t = time.perf_counter()
        resp = g.decide(state=req["state"], questions=req["questions"])
        dt_decide = time.perf_counter() - t
        arr = np.asarray(direct, dtype=float)
        rec = {
            "name": req["name"],
            "question_keys": list(req["questions"].keys()),
            "direct_latency_s": dt_direct, "decide_latency_s": dt_decide,
            "direct_shape": list(arr.shape),
            "direct_finite": bool(np.isfinite(arr).all()),
            "direct_nan": int(np.isnan(arr).sum()),
            "direct_inf": int(np.isinf(arr).sum()),
            "direct_min": float(np.nanmin(arr)) if np.isfinite(arr).any() else None,
            "direct_max": float(np.nanmax(arr)) if np.isfinite(arr).any() else None,
            "direct_all_zero": bool(np.isfinite(arr).all() and np.count_nonzero(arr) == 0),
            "direct_rows": arr.tolist(),
            "decide_answers": resp.get("answers"),
            "decide_usage": resp.get("usage"),
        }
        print(json.dumps({k: rec[k] for k in ("name", "direct_shape", "direct_finite", "direct_nan",
                                               "direct_min", "direct_max", "direct_all_zero")}), flush=True)
        out["requests"].append(rec)
    env["end_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    (OUT / "direct_logits.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    (OUT / "STATUS").write_text(json.dumps({"status": "DONE", "end_utc": env["end_utc"]}, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
