#!/usr/bin/env python3
"""Coordinator independent recomputation of the frozen SGD-DL pilot summary fields (stage amendment 3/4).

Reads ONLY the raw epoch trace files (root-N/prefix-k.json, root-N/action-a/epoch-e.json) and the
verifier classification; does not import sgd_dl_pilot or any r1 module. Scoring rule (v1.1, stage request):
an action that fails at epoch <= 6 scores 20 for epoch 6; any failure scores 20 terminal; otherwise the raw
validation losses at epoch 6 and epoch 10. z = prefix epoch-5 validation loss, standardised over eligible roots
by mean and population SD (zero if constant). Design: nine columns (1,p,z) x rate indicators; rank by numpy.
Compares field by field with the in-process summary.json and writes a JSON report.

usage: recompute.py OUT_DIR CLASSIFICATION_JSON LEASE_SECONDS REPORT_JSON
"""
import json, math, sys
from pathlib import Path
import numpy as np

OUT, CLS, LEASE_S, REP = Path(sys.argv[1]), Path(sys.argv[2]), float(sys.argv[3]), Path(sys.argv[4])
RATES = (0.001, 0.01, 0.05)
PREFIX = {0: 0.001, 1: 0.01}
TRIG = ("nonfinite_training_loss", "nonfinite_gradient", "nonfinite_weight", "nonfinite_optimizer_buffer",
        "nonfinite_epoch_train_loss", "nonfinite_validation", "divergence_ceiling")
CEIL = 20.0
N = 64

def rj(p):
    return json.loads(Path(p).read_text())

cls = rj(CLS)
complete = set(int(r) for r in (cls.get("complete") or cls.get("complete_roots") or []))
assert complete == set(range(N)), f"verifier-complete set is not 0..63: {sorted(complete)[:5]}..."

roots = {}
for r in range(N):
    d = OUT / f"root-{r}"
    p = r % 2
    prefix = []
    pfail = None
    for k in range(1, 6):
        f = d / f"prefix-{k}.json"
        if not f.exists():
            break
        doc = rj(f)
        prefix.append(doc["trace"])
        if doc.get("failure") is not None:
            pfail = doc["failure"]
            break
    rec = {"root": r, "p": p, "prefix": PREFIX[p], "prefix_traces": prefix, "prefix_failure": pfail,
           "prefix_epoch_s": [t["elapsed_s"] for t in prefix]}
    if pfail is not None:
        rec["eligible"] = False
        roots[r] = rec
        continue
    rec["eligible"] = True
    rec["z"] = float(prefix[-1]["val"])
    acts = {}
    for a, rate in enumerate(RATES):
        ad = d / f"action-{a}"
        traces, fail = [], None
        for e in range(6, 11):
            f = ad / f"epoch-{e}.json"
            if not f.exists():
                break
            doc = rj(f)
            traces.append(doc["trace"])
            if doc.get("failure") is not None:
                fail = doc["failure"]
                break
        raw = {t["epoch"]: t.get("val") for t in traces if not t.get("failed")}
        e6raw = raw.get(6)
        traw = raw.get(traces[-1]["epoch"]) if traces and not traces[-1].get("failed") else None
        if fail is None:
            assert len(traces) == 5, f"root {r} action {a}: incomplete without failure"
        e6 = CEIL if (fail is not None and fail["epoch"] <= 6) else e6raw
        term = CEIL if fail is not None else traw
        acts[a] = {"rate": rate, "failure": fail, "e6": float(e6), "term": float(term),
                   "e6raw": e6raw, "traw": traw, "epoch_s": [t["elapsed_s"] for t in traces]}
    rec["actions"] = acts
    roots[r] = rec

elig = [roots[r] for r in range(N) if roots[r]["eligible"]]
zs = [x["z"] for x in elig]
zm = math.fsum(zs) / len(zs) if zs else 0.0
zsd = math.sqrt(math.fsum((v - zm) ** 2 for v in zs) / len(zs)) if zs else 0.0
zstd = {x["root"]: (0.0 if zsd == 0.0 else (x["z"] - zm) / zsd) for x in elig}

def row(p, z, rate):
    i01 = 1.0 if rate == 0.01 else 0.0
    i05 = 1.0 if rate == 0.05 else 0.0
    return [1.0, p, z, i01, p * i01, z * i01, i05, p * i05, z * i05]

design = [row(float(x["p"]), zstd[x["root"]], rate) for x in elig for rate in RATES]
rank = int(np.linalg.matrix_rank(np.asarray(design, dtype=float))) if design else 0

pdiv, bfail = [], []
for r in range(N):
    x = roots[r]
    if not x["eligible"]:
        f = x["prefix_failure"]
        pdiv.append({"root": r, "prefix": x["prefix"], "scope": "prefix", "epoch": f.get("epoch"),
                     "trigger": f.get("trigger"), "detail": f.get("detail")})
        continue
    for a, rate in enumerate(RATES):
        f = x["actions"][a]["failure"]
        if f is not None:
            bfail.append({"root": r, "prefix": x["prefix"], "rate": rate, "epoch": f.get("epoch"),
                          "trigger": f.get("trigger"), "detail": f.get("detail")})

def tc(items):
    c = {t: 0 for t in TRIG}
    for i in items:
        if i.get("trigger") is not None:
            c[str(i["trigger"])] = c.get(str(i["trigger"]), 0) + 1
    return c

def best(vals):
    return min(RATES, key=lambda q: (vals[q], q))

spa, per_rate = {}, {}
best6 = {str(PREFIX[p]): {str(q): 0 for q in RATES} for p in (0, 1)}
bestT = {str(PREFIX[p]): {str(q): 0 for q in RATES} for p in (0, 1)}
switches, sdir = 0, {}
for q_i, q in enumerate(RATES):
    e6 = [x["actions"][q_i]["e6"] for x in elig]
    te = [x["actions"][q_i]["term"] for x in elig]
    r6 = [float(x["actions"][q_i]["e6raw"]) for x in elig if isinstance(x["actions"][q_i]["e6raw"], (int, float)) and math.isfinite(x["actions"][q_i]["e6raw"])]
    rt = [float(x["actions"][q_i]["traw"]) for x in elig if isinstance(x["actions"][q_i]["traw"], (int, float)) and math.isfinite(x["actions"][q_i]["traw"])]
    failed = sum(1 for x in elig if x["actions"][q_i]["failure"] is not None)
    comp = len(elig) - failed
    sbp = {str(PREFIX[p]): sum(1 for x in elig if x["p"] == p) for p in (0, 1)}
    m = lambda v: round(math.fsum(v) / len(v), 12) if v else None
    spa[str(q)] = {"complete_branches": comp, "failed_branches": failed, "support": comp + failed,
                   "support_by_prefix": sbp, "epoch6_targets": len(e6), "terminal_targets": len(te),
                   "raw_finite_epoch6_targets": len(r6), "raw_finite_terminal_targets": len(rt),
                   "mean_epoch6_loss": m(e6), "mean_terminal_loss": m(te),
                   "mean_epoch6_raw": m(r6), "mean_terminal_raw": m(rt)}
    per_rate[str(q)] = {"complete_branches": comp, "failed_branches": failed,
                        "mean_epoch6_loss": m(e6), "mean_terminal_loss": m(te)}
for x in elig:
    lab = str(x["prefix"])
    b6 = best({q: x["actions"][i]["e6"] for i, q in enumerate(RATES)})
    bt = best({q: x["actions"][i]["term"] for i, q in enumerate(RATES)})
    best6[lab][str(b6)] += 1
    bestT[lab][str(bt)] += 1
    if b6 != bt:
        switches += 1
        k = f"{b6}->{bt}"
        sdir[k] = sdir.get(k, 0) + 1

pe = {str(PREFIX[p]): sum(1 for x in elig if x["p"] == p) for p in (0, 1)}
ge18 = all(v >= 18 for v in pe.values())
failed_roots = sum(1 for x in elig if any(x["actions"][i]["failure"] is not None for i in range(3)))

mine = {
    "planned_roots": N, "returned_roots": N, "missing_roots": [], "eligible_roots": len(elig),
    "empty_roots": N - len(elig), "failed_roots": failed_roots, "failed_branches": len(bfail),
    "infrastructure_failed_roots": 0, "infrastructure_failed_root_ids": [], "infrastructure_failed_actions": 0,
    "prefix_planned": {"0.001": 32, "0.01": 32}, "prefix_eligible": pe,
    "prefix_empty": {str(PREFIX[p]): 32 - pe[str(PREFIX[p])] for p in (0, 1)},
    "z_mean": round(zm, 12), "z_population_sd": round(zsd, 12),
    "standardized_z_by_root": {str(r): round(zstd[r], 12) for r in sorted(zstd)},
    "design_rows": len(design), "design_columns": 9, "design_rank": rank, "design_rank_unpenalized": rank,
    "design_full_rank": rank == 9, "model_fit_eligible": bool(ge18 and rank == 9),
    "min_eligible_per_prefix": 18, "eligible_ge_18_per_prefix": ge18,
    "support_per_action": spa, "per_rate": per_rate,
    "best_rate_counts_epoch6": best6, "best_rate_counts_terminal": bestT,
    "switch_count_terminal_vs_epoch6": switches, "switch_directions": sdir,
    "recommendations_vary_within_prefix_empirical": {lab: sum(1 for q in RATES if bestT[lab][str(q)] > 0) > 1 for lab in bestT},
    "prefix_divergences": pdiv, "branch_failures": bfail,
    "prefix_divergences_by_trigger": tc(pdiv), "branch_divergences_by_trigger": tc(bfail),
    "divergences_by_trigger": tc(pdiv + bfail), "divergence_count": len(pdiv), "branch_failure_count": len(bfail),
    "heldout_evaluation": False, "official_test": "never_loaded",
}

S = rj(OUT / "summary.json")
CONST = {"schema": "paperc_sgd_dl_pilot_summary/v1", "split": "fit",
         "z_standardization_rule": "mean_and_population_sd_over_eligible_roots_zero_if_constant",
         "design_rank_rule": "numpy.linalg.matrix_rank on the unpenalised nine-column (1,p,z)xrate design rows"}

def same(a, b, tol=0.0):
    if isinstance(a, float) or isinstance(b, float):
        if a is None or b is None:
            return a is b
        return abs(float(a) - float(b)) <= tol
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k], tol) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same(x, y, tol) for x, y in zip(a, b))
    return a == b

rows = []
for k, v in mine.items():
    exact = same(v, S.get(k))
    near = exact or same(v, S.get(k), 1e-9)
    rows.append({"field": k, "exact": exact, "within_1e-9": near})
for k, v in CONST.items():
    rows.append({"field": k, "exact": S.get(k) == v, "within_1e-9": S.get(k) == v, "kind": "constant"})
rows.append({"field": "note", "exact": isinstance(S.get("note"), str), "within_1e-9": True, "kind": "constant-present"})

# Timing fields come from in-process clocks; recomputed from per-epoch elapsed and checked for consistency.
timing = {}
tot = 0.0
for r in range(N):
    st = S["per_root_timings"][str(r)]
    x = roots[r]
    ep = math.fsum(x["prefix_epoch_s"] + ([t for i in range(3) for t in x["actions"][i]["epoch_s"]] if x["eligible"] else []))
    timing[str(r)] = {"epoch_s_from_traces": round(ep, 6), "summary_epoch_s": st["epoch_s"],
                      "match": abs(round(ep, 6) - st["epoch_s"]) <= 1e-6, "elapsed_s": st["elapsed_s"],
                      "overhead_s": round(st["elapsed_s"] - ep, 6)}
    tot += st["elapsed_s"]
tr_ok = all(t["match"] for t in timing.values())
tsum = {"total_root_elapsed_s_summary": S["total_root_elapsed_s"], "total_recomputed": round(tot, 6),
        "match": abs(round(tot, 6) - S["total_root_elapsed_s"]) <= 1e-6, "timed_roots": S["timed_roots"],
        "mean_match": abs(round(tot / N, 6) - S["mean_root_elapsed_s"]) <= 1e-6,
        "gpu_hours_total_match": abs(round(tot / 3600.0, 12) - S["gpu_hours_root_elapsed_total"]) <= 1e-9,
        "lease_held_s": LEASE_S, "lease_minus_root_elapsed_s": round(LEASE_S - tot, 6),
        "device": S.get("device")}
rows += [{"field": "per_root_timings (epoch sums from traces)", "exact": tr_ok, "within_1e-9": tr_ok},
         {"field": "total/mean/gpu_hours root elapsed", "exact": tsum["match"] and tsum["mean_match"] and tsum["gpu_hours_total_match"], "within_1e-9": tsum["match"]}]

# Divergences by prefix x rate x epoch (amendment 3 item 3)
pre = {}
for dv in pdiv:
    k = f"prefix={dv['prefix']}|scope=prefix|epoch={dv['epoch']}|trigger={dv['trigger']}"
    pre[k] = pre.get(k, 0) + 1
for dv in bfail:
    k = f"prefix={dv['prefix']}|rate={dv['rate']}|epoch={dv['epoch']}|trigger={dv['trigger']}"
    pre[k] = pre.get(k, 0) + 1

keys_summary = set(S.keys())
covered = set(mine) | set(CONST) | {"note", "per_root_timings", "total_root_elapsed_s", "mean_root_elapsed_s",
                                     "timed_roots", "device", "gpu_hours_root_elapsed_total", "gpu_hours_root_elapsed_per_root"}
rep = {"label": "Coordinator independent recomputation (does not import sgd_dl_pilot)",
       "summary_keys": len(keys_summary), "covered_keys": len(covered & keys_summary),
       "uncovered": sorted(keys_summary - covered), "extra": sorted(covered - keys_summary),
       "fields": rows, "all_exact": all(r["exact"] for r in rows), "all_within_1e-9": all(r["within_1e-9"] for r in rows),
       "mismatches": [r["field"] for r in rows if not r["exact"]],
       "timing_reconciliation": tsum, "divergences_by_prefix_rate_epoch": pre,
       "recomputed": mine}
REP.write_text(json.dumps(rep, indent=1, sort_keys=True))
print(json.dumps({k: rep[k] for k in ("summary_keys", "covered_keys", "uncovered", "extra", "all_exact", "all_within_1e-9", "mismatches")}))
print(json.dumps(tsum))
