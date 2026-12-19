#!/usr/bin/env python3
"""compute/20261219-68 addendum 4: Math-pinned phase-wise prior/Kev/history analysis.

PURE STDLIB.  This file is written and tested ONLY on synthetic rows now; it
must not be run on real L1 records until Science ACCEPT, a PLAN row, and an
authorised Mac-local projection exist.  It reads no outcome, label, increment
or prediction values at build time.

Definitions pinned here (see ANALYSIS_SPEC.md):
  * u = charged worker runs already spent / original cap 20, obtained from
    features.budget_frac_left = 1 - worker_runs_used/20 via exact integer check;
  * phases: thirds [0,1/3) early, [1/3,2/3) middle, [2/3,1] late; sensitivity
    [0,1/4) early, [1/4,3/4) middle, [3/4,1] late; boundary goes to later bin;
  * frozen decision layer: selector_ranking._decisions semantics (noop -> inert,
    duplicate -> skip, prior_moments with tau_floor_z=0.15, rules.decide with
    g=0.1*sigma_node and sigma_cmp, execute iff V* >= g, keep iff execute and
    delta_hat > t*);
  * local utility in common task scale sigma_node: keep*d_z - 0.1*charged,
    B=sum_keep[d]_+, H=sum_keep[-d]_+, M=sum_discard[d]_+, C=0.1*charged,
    U=B-H-C;
  * task-equal aggregation: equal rows within root, equal roots within task,
    tasks equally; paired root bootstrap within task, descendants together,
    2000 draws, seed 20261219.
"""
from __future__ import annotations

import hashlib
import json
import math
import random

PRICE_UNITS = 0.1
ORIGINAL_CAP = 20
TAU_FLOOR_Z = 0.15
EPS = 1e-8
MIDPOINTS = (-4.0, -2.5, -1.5, -0.75, -0.325, 0.0, 0.325, 0.75, 1.5, 2.5, 4.0)
BOOTSTRAP_DRAWS = 2000
BOOTSTRAP_SEED = 20261219
TIE_TOL = 1e-12
MIX_GRID = tuple(i / 20.0 for i in range(21))
W_TIE_RULE = ("minimum task-equal mean RPS; values within 1e-12 of the minimum are tied; "
              "ties broken by smaller w (more history-only weight, conservative for the prior)")
PHASE_SCHEDULES = {
    "thirds": ("early", "middle", "late"),
    "quarters": ("early", "middle", "late"),
}
KEV_PRIMARY_SETTING = "lr=0.0001"   # frozen Kev-Decision winner from selector attempt-03
KEV_SECONDARY_SETTING = "lr=3e-05"  # frozen Kev-Pred winner from selector attempt-03
KEV_SELECTION_FROZEN = {
    "source": "coord/compute 62d73b3cf reports/20261217-27-part2-rehearsal-and-selector/evidence/selector-third/attempt-03.json",
    "Kev-Decision": KEV_PRIMARY_SETTING,
    "Kev-Pred": KEV_SECONDARY_SETTING,
    "rule": "settings frozen before any phase scoring; no re-selection on phase rows; "
            "calibrated probabilities, seeds 0,1,2 retained and averaged only as frozen replicates",
}
FORECASTS = ("prior", "history", "mixed_constant", "mixed_decay", "kev_primary", "kev_secondary")


class AnalysisStop(ValueError):
    """Fail-closed refusal for any integrity, validity or resource condition."""


def _finite(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(float(x))


def validate_dist12(p, what="vector"):
    if not isinstance(p, (list, tuple)) or len(p) != 12:
        raise AnalysisStop(f"{what}: 12-bin list required")
    out = []
    for i, x in enumerate(p):
        if not _finite(x) or float(x) < 0.0:
            raise AnalysisStop(f"{what}: bin {i} is not finite nonnegative")
        out.append(float(x))
    total = sum(out)
    if abs(total - 1.0) > 1e-6:
        raise AnalysisStop(f"{what}: probabilities sum to {total!r}, outside 1e-6 of 1")
    return [x / total for x in out]


def mix_dist(w, p_prior, p_history, what="mixture"):
    if not _finite(w) or not (0.0 <= float(w) <= 1.0):
        raise AnalysisStop(f"{what}: w must be finite in [0,1]")
    a = validate_dist12(p_prior, what + " prior")
    b = validate_dist12(p_history, what + " history")
    w = float(w)
    out = [w * a[i] + (1.0 - w) * b[i] for i in range(12)]
    return validate_dist12(out, what)


def runs_from_budget_frac_left(budget_frac_left, budget_index=None):
    """Convert W2 feature budget_frac_left=1-worker_runs_used/20 to exact runs spent."""
    if not _finite(budget_frac_left):
        raise AnalysisStop("budget_frac_left missing or non-finite")
    f = float(budget_frac_left)
    if f < -1e-12 or f > 1.0 + 1e-12:
        raise AnalysisStop(f"budget_frac_left out of [0,1]: {f!r}")
    x = ORIGINAL_CAP * (1.0 - f)
    k = int(round(x))
    if k < 0 or k > ORIGINAL_CAP or abs(x - k) > 1e-9:
        raise AnalysisStop(f"budget_frac_left={f!r} does not convert to an integer 0..20 runs: {x!r}")
    if budget_index is not None:
        if not _finite(budget_index):
            raise AnalysisStop("budget_index missing or non-finite")
        b = float(budget_index)
        if abs(b - round(b)) > 1e-9 or int(round(b)) < 1:
            raise AnalysisStop(f"budget_index invalid: {budget_index!r}")
        if k > int(round(b)) - 1:
            raise AnalysisStop(
                f"runs_spent={k} exceeds trials before action budget_index-1={int(round(b))-1}")
    return k, k / ORIGINAL_CAP


def phase_of_runs(runs_spent, schedule="thirds"):
    """Exact integer phase assignment; boundaries go to the later bin."""
    if isinstance(runs_spent, bool) or not isinstance(runs_spent, int) or not (0 <= runs_spent <= ORIGINAL_CAP):
        raise AnalysisStop(f"runs_spent invalid: {runs_spent!r}")
    if schedule == "thirds":
        # u < 1/3 <=> 3k < 20; u < 2/3 <=> 3k < 40
        if 3 * runs_spent < ORIGINAL_CAP:
            return "early"
        if 3 * runs_spent < 2 * ORIGINAL_CAP:
            return "middle"
        return "late"
    if schedule == "quarters":
        # u < 1/4 <=> 4k < 20; u < 3/4 <=> 4k < 60
        if 4 * runs_spent < ORIGINAL_CAP:
            return "early"
        if 4 * runs_spent < 3 * ORIGINAL_CAP:
            return "middle"
        return "late"
    raise AnalysisStop(f"unknown phase schedule {schedule!r}")


def row_phase(row, schedule="thirds"):
    feats = row.get("features")
    if not isinstance(feats, dict):
        raise AnalysisStop(f"{row.get('proposal_id')}: features mapping required")
    k, u = runs_from_budget_frac_left(feats.get("budget_frac_left"), feats.get("budget_index"))
    return phase_of_runs(k, schedule), k, u


def _conditional(p):
    rest = [max(x, 0.0) for x in p[1:]]
    s = max(sum(rest), EPS)
    return [x / s for x in rest]


def rps(p, y):
    """Selector/repository RPS: 0.5*(bin0 Brier + (1-y0)*mean over 10 cumulative terms)."""
    p = validate_dist12(p, "rps p")
    y = validate_dist12(y, "rps y")
    q = _conditional(p)
    r = _conditional(y)
    cq = cr = 0.0
    val = 0.0
    for i in range(10):
        cq += q[i]
        cr += r[i]
        val += (cq - cr) ** 2
    return 0.5 * ((p[0] - y[0]) ** 2 + (1.0 - y[0]) * (val / 10.0))


def prob_positive(p):
    p = validate_dist12(p, "prob_positive")
    return sum(p[7:]) + 0.5 * p[6]


def _norm_pdf(z):
    return math.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)


def _norm_sf(z):
    return 0.5 * math.erfc(z / math.sqrt(2.0))


def frozen_action(row, p):
    """Frozen §4F selector decision layer for one row and one 12-bin forecast."""
    p = validate_dist12(p, f"frozen_action {row.get('proposal_id')}")
    if not _finite(row.get("sigma_node")) or float(row["sigma_node"]) <= 0:
        raise AnalysisStop("positive finite sigma_node required")
    if not _finite(row.get("sigma_cmp")) or float(row["sigma_cmp"]) <= 0:
        raise AnalysisStop("positive finite sigma_cmp required")
    if not _finite(row.get("delta_hat")):
        raise AnalysisStop("finite delta_hat required")
    if bool(row.get("noop", False)):
        P = [1.0] + [0.0] * 11
    else:
        P = p
    pi = P[0]
    q = list(P[1:])
    mass = sum(q)
    if mass > 0.0:
        q = [x / mass for x in q]
    else:
        q = [1.0 / 11.0] * 11
    mu_z = sum(q[i] * MIDPOINTS[i] for i in range(11))
    var_z = sum(q[i] * (MIDPOINTS[i] - mu_z) ** 2 for i in range(11))
    tau_z = max(math.sqrt(max(var_z, 0.0)), TAU_FLOOR_Z)
    sig = float(row["sigma_node"])
    mu = mu_z * sig
    tau = tau_z * sig
    sigma_cmp = float(row["sigma_cmp"])
    g = PRICE_UNITS * sig
    t_star = -mu * (sigma_cmp ** 2) / (tau ** 2)
    s = math.sqrt(tau ** 2 + sigma_cmp ** 2)
    z = (t_star - mu) / s
    V = mu * _norm_sf(z) + (tau ** 2 / s) * _norm_pdf(z)
    V_star = (1.0 - pi) * V
    execute = V_star >= g
    keep = execute and float(row["delta_hat"]) > t_star
    skip = bool(row.get("noop", False) or row.get("duplicate", False))
    if skip:
        action = "skip"
    elif keep:
        action = "run_keep"
    elif execute:
        action = "run_discard"
    else:
        action = "skip"
    return {
        "action": action, "execute": bool(execute and not skip), "keep": bool(keep and not skip),
        "pi": pi, "mu": mu, "tau": tau, "t_star": t_star, "V_star": V_star, "g": g,
    }


def actions_for_rows(rows, preds):
    if len(rows) != len(preds):
        raise AnalysisStop("rows/predictions length mismatch")
    return [frozen_action(r, p) for r, p in zip(rows, preds)]


def aggregate_task_equal(rows, values):
    """Equal rows within root, equal roots within task, tasks equally.

    Returns overall mean and detail counts; None values are excluded and counted.
    """
    if len(rows) != len(values):
        raise AnalysisStop("rows/values length mismatch")
    by_task_root = {}
    exclusions = 0
    for r, v in zip(rows, values):
        task = r.get("task")
        root = r.get("root_id")
        if not isinstance(task, str) or not isinstance(root, str):
            raise AnalysisStop("task and root_id strings required for aggregation")
        if v is None:
            exclusions += 1
            continue
        if not _finite(v):
            raise AnalysisStop("non-finite metric value")
        by_task_root.setdefault((task, root), []).append(float(v))
    by_task = {}
    for (task, root), vals in sorted(by_task_root.items()):
        by_task.setdefault(task, []).append(sum(vals) / len(vals))
    task_means = {t: sum(v) / len(v) for t, v in sorted(by_task.items())}
    overall = sum(task_means.values()) / len(task_means) if task_means else None
    return overall, {
        "excluded_missing": exclusions,
        "roots_total": len({(r.get("task"), r.get("root_id")) for r in rows}),
        "roots_scored": len(by_task_root),
        "tasks_scored": len(task_means),
        "task_means": task_means,
        "root_counts_by_task": {t: len(v) for t, v in sorted(by_task.items())},
    }


def _quantile_linear(vals, q):
    arr = sorted(float(x) for x in vals)
    if not arr:
        return None
    if len(arr) == 1:
        return arr[0]
    pos = (len(arr) - 1) * q
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return arr[lo]
    return arr[lo] + (pos - lo) * (arr[hi] - arr[lo])


def bootstrap_root_paired(rows, values_by_method, draws=BOOTSTRAP_DRAWS,
                          seed=BOOTSTRAP_SEED, baseline="history", methods=None):
    """Paired root bootstrap within task, all descendants of a root together, equal task weights."""
    if not isinstance(values_by_method, dict):
        raise AnalysisStop("values_by_method mapping required")
    if methods is None:
        methods = [m for m in values_by_method if m != baseline]
    if len(rows) != len(next(iter(values_by_method.values()))):
        raise AnalysisStop("rows/value length mismatch")
    by_task_roots = {}
    for idx, r in enumerate(rows):
        task, root = r.get("task"), r.get("root_id")
        if not isinstance(task, str) or not isinstance(root, str):
            raise AnalysisStop("task and root_id required")
        by_task_roots.setdefault(task, {}).setdefault(root, []).append(idx)
    rng = random.Random(seed)
    out = {
        "draws": draws, "seed": seed, "generator": "python random.Random (MT19937)",
        "unit": "whole root within task, descendants together", "paired": True,
        "baseline": baseline, "conditional_on": "fixed fits, forecasts and projection",
        "methods": {},
    }
    tasks = sorted(by_task_roots)
    root_counts = {t: len(by_task_roots[t]) for t in tasks}
    for method in methods:
        if method not in values_by_method:
            raise AnalysisStop(f"missing method {method!r}")
        diffs_all = []
        # per-row paired difference; None if either missing
        for idx in range(len(rows)):
            a = values_by_method[method][idx]
            b = values_by_method[baseline][idx]
            diffs_all.append(None if (a is None or b is None) else float(a) - float(b))
        # root-level mean difference within each task
        root_means = {}
        for t in tasks:
            root_means[t] = {}
            for root, idxs in by_task_roots[t].items():
                vals = [diffs_all[i] for i in idxs if diffs_all[i] is not None]
                if vals:
                    root_means[t][root] = sum(vals) / len(vals)
        draws_vals = []
        for _ in range(draws):
            task_means = []
            for t in tasks:
                roots = sorted(root_means[t])
                if not roots:
                    continue
                pick = [roots[rng.randrange(len(roots))] for _ in range(len(roots))]
                task_means.append(sum(root_means[t][p] for p in pick) / len(pick))
            if task_means:
                draws_vals.append(sum(task_means) / len(task_means))
        point_task_means = []
        for t in tasks:
            vals = list(root_means[t].values())
            if vals:
                point_task_means.append(sum(vals) / len(vals))
        point = sum(point_task_means) / len(point_task_means) if point_task_means else None
        out["methods"][method] = {
            "point_task_equal_mean": point,
            "ci95_linear_percentile": [
                _quantile_linear(draws_vals, 0.025), _quantile_linear(draws_vals, 0.975)
            ] if draws_vals else [None, None],
            "root_counts_by_task": root_counts,
        }
    return out


def overlapping_root_sensitivity(rows, values_by_method, phase_a="early", phase_b="late",
                                 baseline="history", schedule="thirds"):
    """Sensitivity on roots contributing eligible rows to both phases."""
    if len(rows) != len(next(iter(values_by_method.values()))):
        raise AnalysisStop("rows/value length mismatch")
    roots_by_phase = {}
    for r in rows:
        ph, _, _ = row_phase(r, schedule)
        if ph in (phase_a, phase_b):
            roots_by_phase.setdefault(ph, set()).add((r["task"], r["root_id"]))
    overlap = roots_by_phase.get(phase_a, set()) & roots_by_phase.get(phase_b, set())
    idx_keep = [i for i, r in enumerate(rows) if (r["task"], r["root_id"]) in overlap]
    rows_keep = [rows[i] for i in idx_keep]
    out = {
        "phase_a": phase_a, "phase_b": phase_b, "schedule": schedule,
        "overlap_roots": len(overlap),
        "overlap_rows": len(idx_keep),
        "roots_by_phase": {p: len(v) for p, v in roots_by_phase.items()},
        "methods": {},
    }
    for method in values_by_method:
        if method == baseline:
            continue
        rps_vals = []
        for i in idx_keep:
            a = values_by_method[method][i]
            b = values_by_method[baseline][i]
            rps_vals.append(None if (a is None or b is None) else float(a) - float(b))
        # per-phase not recomputed here: sensitivity contrast for phase_b - phase_a
        # uses rows of both phases; caller reports phase means separately on overlap.
        out["methods"][method] = {
            "overlap_contrast_definition": "mean over overlap roots in phase_b minus phase_a vs baseline; "
                                           "computed by caller on per-phase paired values",
            "rows_with_both_phases": len(idx_keep),
        }
    return out, rows_keep, idx_keep


def reliability_table(pred_vals, obs_vals, bands=10):
    """Equal-width [0,1] confidence bands for soft binary probability."""
    if len(pred_vals) != len(obs_vals):
        raise AnalysisStop("pred/obs length mismatch")
    buckets = [[] for _ in range(bands)]
    for p, y in zip(pred_vals, obs_vals):
        if not (_finite(p) and _finite(y)):
            raise AnalysisStop("non-finite calibration input")
        p, y = float(p), float(y)
        if p < -1e-12 or p > 1.0 + 1e-12 or y < -1e-12 or y > 1.0 + 1e-12:
            raise AnalysisStop("probability outside [0,1]")
        b = min(bands - 1, max(0, int(math.floor(p * bands))))
        buckets[b].append((p, y))
    rows = []
    ece = 0.0
    n = len(pred_vals)
    for b, items in enumerate(buckets):
        if not items:
            rows.append({"band": [b / bands, (b + 1) / bands], "n": 0,
                         "mean_pred": None, "mean_obs": None, "abs_gap": None})
            continue
        mp = sum(x for x, _ in items) / len(items)
        mo = sum(y for _, y in items) / len(items)
        ece += (len(items) / n) * abs(mp - mo) if n else 0.0
        rows.append({"band": [b / bands, (b + 1) / bands], "n": len(items),
                     "mean_pred": mp, "mean_obs": mo, "abs_gap": abs(mp - mo)})
    return {"n": n, "mean_pred": sum(map(float, pred_vals)) / n if n else None,
            "mean_obs": sum(map(float, obs_vals)) / n if n else None,
            "ece_all_bins": ece, "bands": rows}


def decision_metrics(rows, actions):
    """B, H, M, C, U for a fixed action list; only known-increment rows enter.

    Per-row values are in common task scale z=Delta/sigma_node for aggregation
    and raw units for reporting; totals are row sums, task-equal means are
    computed by aggregate_task_equal.
    """
    if len(rows) != len(actions):
        raise AnalysisStop("rows/actions length mismatch")
    per_row = []
    missing = 0
    for r, a in zip(rows, actions):
        action = a["action"] if isinstance(a, dict) else a
        if action not in ("skip", "run_discard", "run_keep"):
            raise AnalysisStop(f"unknown action {action!r}")
        known = bool(r.get("audit_measured")) and _finite(r.get("delta_label"))
        if not known:
            missing += 1
            per_row.append(None)
            continue
        sig = float(r["sigma_node"])
        if sig <= 0:
            raise AnalysisStop("sigma_node must be positive")
        d_raw = float(r["delta_label"])
        d_z = d_raw / sig
        charged = 1.0 if action != "skip" else 0.0
        keep = action == "run_keep"
        discard = action == "run_discard"
        b_z = max(d_z, 0.0) if keep else 0.0
        h_z = max(-d_z, 0.0) if keep else 0.0
        m_z = max(d_z, 0.0) if discard else 0.0
        c_z = PRICE_UNITS * charged
        u_z = b_z - h_z - c_z
        b_raw = max(d_raw, 0.0) if keep else 0.0
        h_raw = max(-d_raw, 0.0) if keep else 0.0
        m_raw = max(d_raw, 0.0) if discard else 0.0
        c_raw = PRICE_UNITS * sig * charged
        u_raw = b_raw - h_raw - c_raw
        per_row.append({
            "proposal_id": r.get("proposal_id"), "task": r.get("task"), "root_id": r.get("root_id"),
            "action": action, "charged": int(charged),
            "d_z": d_z, "d_raw": d_raw,
            "B_z": b_z, "H_z": h_z, "M_z": m_z, "C_z": c_z, "U_z": u_z,
            "B_raw": b_raw, "H_raw": h_raw, "M_raw": m_raw, "C_raw": c_raw, "U_raw": u_raw,
        })
    vals = {}
    for key in ("B_z", "H_z", "M_z", "C_z", "U_z", "B_raw", "H_raw", "M_raw", "C_raw", "U_raw"):
        seq = []
        for item in per_row:
            seq.append(None if item is None else item[key])
        mean, detail = aggregate_task_equal(rows, seq)
        vals[key] = {
            "sum": None if all(x is None for x in seq) else sum(x for x in seq if x is not None),
            "task_equal_mean": mean, "aggregation": detail,
        }
    counts = {
        "eligible_rows": sum(1 for x in per_row if x is not None),
        "missing_increment_rows": missing,
        "skip": sum(1 for x in per_row if x and x["action"] == "skip"),
        "run_discard": sum(1 for x in per_row if x and x["action"] == "run_discard"),
        "run_keep": sum(1 for x in per_row if x and x["action"] == "run_keep"),
        "charged_runs": sum(x["charged"] for x in per_row if x),
    }
    counts["execute_rate"] = ((counts["run_discard"] + counts["run_keep"]) / counts["eligible_rows"]
                              if counts["eligible_rows"] else None)
    counts["keep_rate"] = (counts["run_keep"] / counts["eligible_rows"] if counts["eligible_rows"] else None)
    counts["identity_G_eq_B_minus_H_residual"] = (
        None if vals["U_z"]["sum"] is None
        else vals["U_z"]["sum"] - (vals["B_z"]["sum"] - vals["H_z"]["sum"] - vals["C_z"]["sum"]))
    return {"per_row": per_row, "counts": counts, "metrics": vals}


def directional_changes(actions_a, actions_b):
    """Paired action changes (a minus b) on identical rows."""
    if len(actions_a) != len(actions_b):
        raise AnalysisStop("action length mismatch")
    pair_counts = {}
    out = {"agreements": 0, "switches": 0, "action_pairs": {}, "execute_0_to_1": 0,
           "execute_1_to_0": 0, "keep_0_to_1": 0, "keep_1_to_0": 0}
    for a, b in zip(actions_a, actions_b):
        aa = a["action"] if isinstance(a, dict) else a
        bb = b["action"] if isinstance(b, dict) else b
        key = f"{bb}->{aa}"
        pair_counts[key] = pair_counts.get(key, 0) + 1
        if aa == bb:
            out["agreements"] += 1
            continue
        out["switches"] += 1
        ea, eb = aa != "skip", bb != "skip"
        if not eb and ea:
            out["execute_0_to_1"] += 1
        elif eb and not ea:
            out["execute_1_to_0"] += 1
        if ea and eb:
            ka, kb = aa == "run_keep", bb == "run_keep"
            if not kb and ka:
                out["keep_0_to_1"] += 1
            elif kb and not ka:
                out["keep_1_to_0"] += 1
    out["action_pairs"] = dict(sorted(pair_counts.items()))
    return out


def select_constant_w(tuning_rows, prior_preds, history_preds):
    """Select one constant w on disjoint tuning source-root families.

    Objective: minimum task-equal mean RPS (soft-label observations), equal
    rows within root, equal roots within task, tasks equally; grid 0..1 step
    0.05; ties within 1e-12 broken by smaller w.
    """
    if not (len(tuning_rows) == len(prior_preds) == len(history_preds)):
        raise AnalysisStop("tuning rows/preds length mismatch")
    grid_scores = []
    for w in MIX_GRID:
        rps_vals = []
        for r, pp, ph in zip(tuning_rows, prior_preds, history_preds):
            if r.get("soft") is None:
                rps_vals.append(None)
                continue
            pm = mix_dist(w, pp, ph)
            rps_vals.append(rps(pm, r["soft"]))
        score, detail = aggregate_task_equal(tuning_rows, rps_vals)
        grid_scores.append({"w": w, "task_equal_mean_rps": score, "aggregation": detail})
    finite = [(s["task_equal_mean_rps"], s["w"]) for s in grid_scores if s["task_equal_mean_rps"] is not None]
    if not finite:
        raise AnalysisStop("no eligible tuning rows")
    best = min(v for v, _ in finite)
    tied = sorted(w for v, w in finite if abs(v - best) <= TIE_TOL)
    chosen = tied[0]  # smaller w on tie
    return {
        "chosen_w": chosen, "objective": "minimum task-equal mean RPS",
        "grid": list(MIX_GRID), "tie_tolerance": TIE_TOL, "tie_rule": W_TIE_RULE,
        "tied_w": tied, "best_score": best, "grid_scores": grid_scores,
    }


def calibration_and_rps(rows, preds):
    if len(rows) != len(preds):
        raise AnalysisStop("rows/preds length mismatch")
    rps_vals = []
    pos_pred, pos_obs, zero_pred, zero_obs = [], [], [], []
    soft_rows = 0
    for r, p in zip(rows, preds):
        if r.get("soft") is None:
            rps_vals.append(None)
            continue
        y = validate_dist12(r["soft"], f"{r.get('proposal_id')} soft")
        p = validate_dist12(p, f"{r.get('proposal_id')} pred")
        soft_rows += 1
        rps_vals.append(rps(p, y))
        pos_pred.append(prob_positive(p))
        pos_obs.append(prob_positive(y))
        zero_pred.append(p[0])
        zero_obs.append(y[0])
    mean, detail = aggregate_task_equal(rows, rps_vals)
    return {
        "rps": {"task_equal_mean": mean, "aggregation": detail},
        "soft_rows": soft_rows,
        "positive_calibration": reliability_table(pos_pred, pos_obs),
        "no_effect_calibration": reliability_table(zero_pred, zero_obs),
    }


def analyze(rows, forecast_vectors, tuning_root_keys=None):
    """Full phase analysis on an in-memory synthetic/future released projection.

    rows: list of dicts with task, root_id, fold, proposal_id, edit_key,
          soft, delta_label, audit_measured, sigma_node, sigma_cmp, delta_hat,
          noop, duplicate, features{budget_frac_left,budget_index,keeps_so_far,recorded_gain_z}
    forecast_vectors: dict method -> list of 12-bin vectors (same length/order)
    tuning_root_keys: set of (task, root_id) used for constant-w selection
                      (disjoint from scoring roots); required for mixed_constant.
    """
    n = len(rows)
    if "history" not in forecast_vectors or "prior" not in forecast_vectors:
        raise AnalysisStop("prior and history forecasts required")
    for m, vals in forecast_vectors.items():
        if len(vals) != n:
            raise AnalysisStop(f"forecast {m} length mismatch")
    out = {
        "schema": "paperb_phase_prior_analysis/v1",
        "task": "compute/20261219-68 addendum 4",
        "settings": {
            "price_units": PRICE_UNITS, "original_cap": ORIGINAL_CAP,
            "phase_schedules": list(PHASE_SCHEDULES),
            "bootstrap": {"draws": BOOTSTRAP_DRAWS, "seed": BOOTSTRAP_SEED,
                          "unit": "whole root within task, descendants together",
                          "generator": "python random.Random (MT19937)"},
            "kev_selection_frozen": KEV_SELECTION_FROZEN,
            "aggregation": "equal rows within root, equal roots within task, tasks equally",
            "phase_boundary": "later bin",
            "w_tuning": {"grid": list(MIX_GRID), "tie_tolerance": TIE_TOL,
                         "objective": "minimum task-equal mean RPS", "tie_rule": W_TIE_RULE},
        },
        "phase_coverage": {},
        "forecasts": {},
        "comparisons": {},
        "w_selection": None,
    }
    # phase assignment and coverage
    phases = {}
    for sched in PHASE_SCHEDULES:
        phases[sched] = []
        cov = {}
        for r in rows:
            ph, k, u = row_phase(r, sched)
            phases[sched].append(ph)
            rec = cov.setdefault(ph, {"rows": 0, "roots": set(), "tasks": set(),
                                      "soft_rows": 0, "known_increment_rows": 0,
                                      "unsupported_rows": 0})
            rec["rows"] += 1
            rec["roots"].add((r["task"], r["root_id"]))
            rec["tasks"].add(r["task"])
            if r.get("soft") is not None:
                rec["soft_rows"] += 1
            if bool(r.get("audit_measured")) and _finite(r.get("delta_label")):
                rec["known_increment_rows"] += 1
            if r.get("soft") is None or not (bool(r.get("audit_measured")) and _finite(r.get("delta_label"))):
                rec["unsupported_rows"] += 1
        out["phase_coverage"][sched] = {
            ph: {"rows": v["rows"], "roots": len(v["roots"]), "tasks": len(v["tasks"]),
                 "soft_rows": v["soft_rows"], "known_increment_rows": v["known_increment_rows"],
                 "unsupported_rows": v["unsupported_rows"]}
            for ph, v in cov.items()
        }

    # constant w from disjoint tuning roots (only if provided)
    w_choice = None
    if tuning_root_keys is not None:
        idx = [i for i, r in enumerate(rows) if (r["task"], r["root_id"]) in set(tuning_root_keys)]
        w_choice = select_constant_w(
            [rows[i] for i in idx],
            [forecast_vectors["prior"][i] for i in idx],
            [forecast_vectors["history"][i] for i in idx],
        )
        w_choice["tuning_rows"] = len(idx)
        w_choice["tuning_roots"] = len(set(tuning_root_keys))
        out["w_selection"] = w_choice
        w = w_choice["chosen_w"]
        forecast_vectors = dict(forecast_vectors)
        forecast_vectors["mixed_constant"] = [
            mix_dist(w, pp, ph) for pp, ph in zip(forecast_vectors["prior"], forecast_vectors["history"])
        ]
        decay = []
        for r, pp, ph in zip(rows, forecast_vectors["prior"], forecast_vectors["history"]):
            ph_name, k, u = row_phase(r, "thirds")
            decay.append(mix_dist(1.0 - u, pp, ph))
        forecast_vectors["mixed_decay"] = decay

    methods = [m for m in FORECASTS if m in forecast_vectors]
    # per method per phase metrics
    for m in methods:
        preds = forecast_vectors[m]
        acts = actions_for_rows(rows, preds)
        out["forecasts"][m] = {}
        for sched in PHASE_SCHEDULES:
            for ph in PHASE_SCHEDULES[sched]:
                idx = [i for i, p in enumerate(phases[sched]) if p == ph]
                sub_rows = [rows[i] for i in idx]
                sub_preds = [preds[i] for i in idx]
                sub_acts = [acts[i] for i in idx]
                cal = calibration_and_rps(sub_rows, sub_preds)
                dec = decision_metrics(sub_rows, sub_acts)
                out["forecasts"][m].setdefault(sched, {})[ph] = {
                    "rows": len(idx),
                    "rps": cal["rps"],
                    "soft_rows": cal["soft_rows"],
                    "positive_calibration": cal["positive_calibration"],
                    "no_effect_calibration": cal["no_effect_calibration"],
                    "decisions": dec,
                }
        out["forecasts"][m]["actions"] = [a["action"] for a in acts]
        out["forecasts"][m]["rps_all"] = [
            None if rows[i].get("soft") is None else rps(preds[i], rows[i]["soft"])
            for i in range(n)
        ]
    # paired comparisons at thirds/quarters
    baseline = "history"
    for sched in PHASE_SCHEDULES:
        out["comparisons"][sched] = {}
        for ph in PHASE_SCHEDULES[sched]:
            idx = [i for i, p in enumerate(phases[sched]) if p == ph]
            sub_rows = [rows[i] for i in idx]
            comp = {}
            for m in methods:
                if m == baseline:
                    continue
                rps_vals = [out["forecasts"][m]["rps_all"][i] for i in idx]
                base_vals = [out["forecasts"][baseline]["rps_all"][i] for i in idx]
                diff = [None if (a is None or b is None) else a - b for a, b in zip(rps_vals, base_vals)]
                mean, detail = aggregate_task_equal(sub_rows, diff)
                acts_m = [out["forecasts"][m]["actions"][i] for i in idx]
                acts_b = [out["forecasts"][baseline]["actions"][i] for i in idx]
                comp[m] = {
                    "rps_diff_vs_history": {"task_equal_mean": mean, "aggregation": detail},
                    "directional_changes_vs_history": directional_changes(acts_m, acts_b),
                }
            out["comparisons"][sched][ph] = comp
        # paired root bootstrap over all rows for RPS diff vs history and per phase
        vals = {m: out["forecasts"][m]["rps_all"] for m in methods}
        out["comparisons"][sched]["bootstrap_all"] = bootstrap_root_paired(
            rows, vals, baseline=baseline)
        for ph in PHASE_SCHEDULES[sched]:
            idx = [i for i, p in enumerate(phases[sched]) if p == ph]
            sub_rows = [rows[i] for i in idx]
            sub_vals = {m: [vals[m][i] for i in idx] for m in methods}
            out["comparisons"][sched].setdefault("bootstrap_by_phase", {})[ph] = bootstrap_root_paired(
                sub_rows, sub_vals, baseline=baseline)
        # overlapping-root sensitivity (early vs late)
        out["comparisons"][sched]["overlapping_root_sensitivity"] = {
            "definition": "roots contributing eligible rows to both early and late phases; "
                          "per-phase metrics on that intersection are reported when scored",
            "overlap": overlapping_root_sensitivity(rows, vals, baseline=baseline, schedule=sched)[0],
        }
    # directional changes mixture constant vs mixed decay
    if "mixed_constant" in out["forecasts"] and "mixed_decay" in out["forecasts"]:
        out["comparisons"]["mixture_constant_vs_decay"] = directional_changes(
            out["forecasts"]["mixed_constant"]["actions"], out["forecasts"]["mixed_decay"]["actions"])
    return out


def write_output(path, doc):
    text = json.dumps(doc, indent=1, sort_keys=False) + "\n"
    with open(path, "w") as fh:
        fh.write(text)
    return hashlib.sha256(text.encode()).hexdigest()
