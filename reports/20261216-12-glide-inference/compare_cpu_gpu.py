import json, math
from pathlib import Path
import numpy as np

BASE = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/r4b2446-work/glide_inference_check_evidence")
CPU = BASE / "cpu_remote"
GPU = BASE / "gpu_attempt_b"

def load(p): return json.loads(p.read_text())

out = {}
cpu_raw = load(CPU / "raw_logits.json")
gpu_raw = load(GPU / "raw_logits.json")
cpu_cap = load(CPU / "layer_capture.json")
gpu_cap = load(GPU / "layer_capture.json")
cpu_resp = load(CPU / "responses.json")
gpu_resp = load(GPU / "responses.json")

# Raw logits comparison
raw_out = []
for cr, gr in zip(cpu_raw, gpu_raw):
    assert cr["request"] == gr["request"]
    r = {"request": cr["request"], "question_keys": cr["question_keys"]}
    c_calls, g_calls = cr["calls"], gr["calls"]
    r["cpu_n_calls"] = len(c_calls); r["gpu_n_calls"] = len(g_calls)
    per_call = []
    for ci, (cc, gc) in enumerate(zip(c_calls, g_calls)):
        ca = np.asarray(cc["values"], dtype=float)
        ga = np.asarray(gc["values"], dtype=float)
        entry = {"call": ci, "shape": list(ca.shape),
                 "cpu_finite": bool(np.isfinite(ca).all()), "gpu_finite": bool(np.isfinite(ga).all()),
                 "cpu_nan": int(np.isnan(ca).sum()), "gpu_nan": int(np.isnan(ga).sum()),
                 "cpu_inf": int(np.isinf(ca).sum()), "gpu_inf": int(np.isinf(ga).sum())}
        # per question row stats
        rows = []
        for qi in range(ca.shape[0]):
            cq = ca[qi]; gq = ga[qi]
            finite_mask = np.isfinite(cq) & np.isfinite(gq)
            maxdiff = float(np.max(np.abs(cq[finite_mask] - gq[finite_mask]))) if finite_mask.any() else None
            rows.append({
                "question_index": qi,
                "question_key": cr["question_keys"][qi] if qi < len(cr["question_keys"]) else None,
                "cpu_finite": bool(np.isfinite(cq).all()), "gpu_finite": bool(np.isfinite(gq).all()),
                "cpu_max_abs": float(np.max(np.abs(cq[np.isfinite(cq)]))) if np.isfinite(cq).any() else None,
                "gpu_max_abs": float(np.max(np.abs(gq[np.isfinite(gq)]))) if np.isfinite(gq).any() else None,
                "cpu_min": float(np.min(cq)) if np.isfinite(cq).all() else None,
                "gpu_min": float(np.min(gq)) if np.isfinite(gq).all() else None,
                "cpu_range": float(np.ptp(cq)) if np.isfinite(cq).all() else None,
                "gpu_range": float(np.ptp(gq)) if np.isfinite(gq).all() else None,
                "max_abs_diff_finite": maxdiff,
                "gpu_all_equal_finite": bool(np.isfinite(gq).all() and np.ptp(gq) == 0.0),
                "cpu_all_equal_finite": bool(np.isfinite(cq).all() and np.ptp(cq) == 0.0),
            })
        entry["rows"] = rows
        per_call.append(entry)
    r["calls"] = per_call
    raw_out.append(r)
out["raw_logits"] = raw_out

# Responses comparison (answers)
resp_out = []
for cr, gr in zip(cpu_resp, gpu_resp):
    resp_out.append({"request": cr["request"],
                     "cpu_answers": cr["response"].get("answers"),
                     "gpu_answers": gr["response"].get("answers"),
                     "cpu_latency_s": cr["latency_s"], "gpu_latency_s": gr["latency_s"],
                     "cpu_usage": cr["response"].get("usage"), "gpu_usage": gr["response"].get("usage")})
out["responses"] = resp_out

# Layer capture finite map
def cap_index(cap):
    d = {}
    for rec in cap:
        d[(rec["req"], rec["call"])] = rec
    return d
ci, gi = cap_index(cpu_cap), cap_index(gpu_cap)
keys = sorted(set(ci) | set(gi))
layer_diff = []
first_bad_gpu = None
first_nonfinite_gpu = None
first_cpu_nonfinite = None
for k in keys:
    c, g = ci.get(k), gi.get(k)
    e = {"req": k[0], "call": k[1],
         "cpu_layer": c["layer"] if c else None, "gpu_layer": g["layer"] if g else None,
         "cpu_finite": c["finite"] if c else None, "gpu_finite": g["finite"] if g else None,
         "cpu_nan": c["nan"] if c else None, "gpu_nan": g["nan"] if g else None,
         "cpu_inf": c["inf"] if c else None, "gpu_inf": g["inf"] if g else None}
    layer_diff.append(e)
    if g and not g["finite"] and first_nonfinite_gpu is None:
        first_nonfinite_gpu = e
    if c and not c["finite"] and first_cpu_nonfinite is None:
        first_cpu_nonfinite = e
out["layer_finite_summary"] = {
    "cpu_calls": len(cpu_cap), "gpu_calls": len(gpu_cap),
    "cpu_all_finite": all(r["finite"] for r in cpu_cap),
    "gpu_all_finite": all(r["finite"] for r in gpu_cap),
    "gpu_nonfinite_calls": sum(1 for r in gpu_cap if not r["finite"]),
    "cpu_nonfinite_calls": sum(1 for r in cpu_cap if not r["finite"]),
    "first_gpu_nonfinite": first_nonfinite_gpu,
    "first_cpu_nonfinite": first_cpu_nonfinite,
}

# Numeric per-call comparison from layer_states npz
cz = np.load(CPU / "layer_states.npz")
gz = np.load(GPU / "layer_states.npz")
common = sorted(set(cz.files) & set(gz.files))
diffs = []
for key in common:
    a = cz[key].astype(np.float64); b = gz[key].astype(np.float64)
    # parse key r{req}_c{call}_l{layer}
    parts = key.split("_")
    req = int(parts[0][1:]); call = int(parts[1][1:]); layer = int(parts[2][1:])
    a_fin = np.isfinite(a); b_fin = np.isfinite(b)
    both = a_fin & b_fin
    maxdiff = float(np.max(np.abs(a[both] - b[both]))) if both.any() else None
    # relative to cpu norm
    cnorm = float(np.linalg.norm(a[a_fin])) if a_fin.any() else 0.0
    diffs.append({"key": key, "req": req, "call": call, "layer": layer,
                  "cpu_finite": bool(a_fin.all()), "gpu_finite": bool(b_fin.all()),
                  "max_abs_diff_finite": maxdiff,
                  "rel_diff": (maxdiff / cnorm if maxdiff is not None and cnorm > 0 else None)})
diffs_by_req = {}
for req in sorted({d["req"] for d in diffs}):
    ds = sorted([d for d in diffs if d["req"] == req], key=lambda d: d["call"])
    first_nonfin = next((d for d in ds if not d["gpu_finite"]), None)
    first_gt = {}
    for thr in (1e-3, 1e-2, 1e-1, 1.0):
        first_gt[str(thr)] = next((d for d in ds if (d["max_abs_diff_finite"] or 0.0) > thr), None)
    first_gpu_nonfinite_or_big = next((d for d in ds if (not d["gpu_finite"]) or (d["max_abs_diff_finite"] or 0.0) > 1e-2), None)
    diffs_by_req[str(req)] = {
        "n_calls": len(ds),
        "first_gpu_nonfinite": first_nonfin,
        "first_diff_gt": first_gt,
        "first_nonfinite_or_diff_gt_1e-2": first_gpu_nonfinite_or_big,
        "max_diff_overall": max((d["max_abs_diff_finite"] or 0.0) for d in ds) if ds else None,
        "calls_detail_gt_1e-2": [d for d in ds if (d["max_abs_diff_finite"] or 0.0) > 1e-2][:20],
    }
out["layer_state_comparison"] = {"common_keys": len(common), "cpu_keys": len(cz.files), "gpu_keys": len(gz.files),
                                 "by_request": diffs_by_req}

(BASE / "comparison.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
# concise print
for r in raw_out:
    print("RAW", r["request"])
    for c in r["calls"]:
        for row in c["rows"]:
            print("  Q", row["question_key"], "cpu_finite", row["cpu_finite"], "gpu_finite", row["gpu_finite"],
                  "cpu_range", row["cpu_range"], "gpu_range", row["gpu_range"],
                  "cpu_absmax", row["cpu_max_abs"], "gpu_absmax", row["gpu_max_abs"],
                  "maxdiff", row["max_abs_diff_finite"], "gpu_all_equal", row["gpu_all_equal_finite"])
print("LAYER_FINITE", json.dumps(out["layer_finite_summary"], sort_keys=True))
for req, d in diffs_by_req.items():
    print("LAYER_REQ", req, "n", d["n_calls"], "first_nonfinite", d["first_gpu_nonfinite"],
          "first_diff_gt", {k: (v["call"] if v else None, v["layer"] if v else None) for k, v in d["first_diff_gt"].items()},
          "maxdiff", d["max_diff_overall"])
    print("  detail", [(x["call"], x["layer"], x["max_abs_diff_finite"]) for x in d["calls_detail_gt_1e-2"][:8]])
