"""§4F outer selection on development folds: Kev-Pred vs Kev-Decision (local/20261216-03 A).

Tier 1 development scoring. One candidate pool and the same prediction vector per
candidate/row feed both criteria:

* Kev-Pred: minimises mean RPS of the audited increment over the scoring rows.
* Kev-Decision: maximises mean retained increment minus price times charged
  evaluations on supported decisions, in frozen task-scale (sigma_node) units.

Frozen before any ranking (``FROZEN_SPEC``): scoring populations, price 0.1 sigma per
run, verification access none (one charged evaluation per executed decision), the
A5 offline rule layer (prior moments with tau floor 0.15, execute iff V* >= g,
keep iff execute and Delta_hat > t*), no-op/duplicate skipping, equal row weight
within root, equal scored roots within task, equal tasks, deterministic tie rule,
root-bootstrap seed/draws. Missing/unmeasured outcomes are reported as coverage
and are never imputed as zero. Kev-Return is P2 and not implemented here.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Mapping

import numpy as np

from r1.c3 import arms, rules
from r1.c3.labels import INERT, N_BINS
from r1.c3.train import metrics

SCHEMA = "paperb_kev_selector_ranking/v1"
PRICE_UNITS = 0.1
VERIFICATION_ACCESS = "none: offline development ranking uses the frozen A5 rule layer without verification; one charged evaluation per executed decision"
TIE_TOL = 1e-12
BOOTSTRAP_DRAWS = 2000
BOOTSTRAP_SEED = 20261216
TASK_SCALE = "sigma_node (positive row noise scale); utility = (retained_increment - 0.1*sigma_node*charged)/sigma_node"
AVERAGING = "equal rows within root, then equal scored roots within task, then tasks equally"
DECISION_RULE = ("no-op -> inert/skip; duplicate -> skip; else arms.prior_moments(P, sigma_node, tau_floor_z=0.15), "
                 "rules.decide with g=0.1*sigma_node and sigma_cmp; execute iff V*>=g, keep iff execute and delta_hat>t*")
SCORING_POPULATION = {
    "Kev-Pred": "rows with a finite audited 12-bin soft label; rows without one are coverage misses, never imputed",
    "Kev-Decision": ("rows whose selected action is supported: skip requires skip_known (no-op gain 0 known); "
                     "run_keep/run_discard require audit_measured with finite delta_label; rows with unsupported "
                     "actions are coverage misses, never imputed as zero"),
}
TIE_RULE = ("higher-is-better scores within 1e-12 are tied; deterministic order is score descending then "
            "candidate key ascending; ordinal ranks follow that order")
FROZEN_SPEC = {
    "schema": SCHEMA,
    "price_units": PRICE_UNITS,
    "price_basis": "0.1 sigma_node per charged evaluation",
    "verification_access": VERIFICATION_ACCESS,
    "decision_rule": DECISION_RULE,
    "scoring_population": SCORING_POPULATION,
    "task_scale": TASK_SCALE,
    "averaging": AVERAGING,
    "tie_rule": TIE_RULE,
    "tie_tol": TIE_TOL,
    "bootstrap": {"draws": BOOTSTRAP_DRAWS, "seed": BOOTSTRAP_SEED,
                  "generator": "numpy.random.Generator(PCG64)", "unit": "whole root within task",
                  "interval": "95% linear percentile", "conditional_on": "fixed predictions and fits"},
    "kev_return": "P2, not implemented",
}


class SelectorError(ValueError):
    """A refusal for an invalid candidate pool, prediction, row or score input."""


def _finite(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and np.isfinite(float(value))


def _dist12(value, what: str) -> np.ndarray:
    if not isinstance(value, (list, tuple, np.ndarray)):
        raise SelectorError(f"{what}: 12-bin distribution required")
    arr = np.asarray(value, dtype=float)
    if arr.shape != (N_BINS,) or not np.all(np.isfinite(arr)) or np.any(arr < 0.0):
        raise SelectorError(f"{what}: need 12 finite nonnegative probabilities")
    total = float(arr.sum())
    if not np.isclose(total, 1.0, atol=1e-6, rtol=0.0):
        raise SelectorError(f"{what}: probabilities must sum to 1 within 1e-6, got {total!r}")
    return arr / total


def _validate_rows(rows, folds):
    if not isinstance(rows, list) or not rows:
        raise SelectorError("rows must be a non-empty list")
    folds = folds or {}
    seen = set()
    out = []
    for raw in rows:
        if not isinstance(raw, dict):
            raise SelectorError("each row must be a mapping")
        pid = raw.get("proposal_id")
        if not isinstance(pid, str) or not pid or pid in seen:
            raise SelectorError(f"invalid or duplicate proposal_id {pid!r}")
        seen.add(pid)
        root = raw.get("root_id")
        task = raw.get("task")
        if not isinstance(root, str) or not root or not isinstance(task, str) or not task:
            raise SelectorError(f"{pid}: root_id and task are required strings")
        fold = raw.get("fold")
        if fold is None:
            fold = folds.get(root)
        if isinstance(fold, bool) or not isinstance(fold, int) or fold not in (0, 1, 2):
            raise SelectorError(f"{pid}: fold must be int 0..2 (from row or folds[root_id])")
        if root in folds and folds[root] != fold:
            raise SelectorError(f"{pid}: row fold differs from folds mapping for root {root}")
        sig, cmp_sig = raw.get("sigma_node"), raw.get("sigma_cmp")
        if not (_finite(sig) and sig > 0) or not (_finite(cmp_sig) and cmp_sig > 0):
            raise SelectorError(f"{pid}: positive finite sigma_node and sigma_cmp required")
        dh = raw.get("delta_hat")
        if not _finite(dh):
            raise SelectorError(f"{pid}: finite delta_hat required")
        noop, dup = bool(raw.get("noop", False)), bool(raw.get("duplicate", False))
        soft = raw.get("soft")
        if soft is not None:
            soft = _dist12(soft, f"{pid} soft")
        audit_measured = bool(raw.get("audit_measured", False))
        delta_label = raw.get("delta_label")
        if audit_measured and not _finite(delta_label):
            raise SelectorError(f"{pid}: audit_measured requires finite delta_label")
        if delta_label is not None and not _finite(delta_label):
            raise SelectorError(f"{pid}: delta_label must be finite when given")
        skip_known = bool(raw.get("skip_known", noop))
        skip_gain = raw.get("skip_gain", 0.0 if noop else None)
        if noop:
            skip_known = True
            if skip_gain is None:
                skip_gain = 0.0
            if float(skip_gain) != 0.0:
                raise SelectorError(f"{pid}: a no-op has known zero gain")
        if skip_known and not _finite(skip_gain):
            raise SelectorError(f"{pid}: skip_known requires finite skip_gain")
        out.append({
            "proposal_id": pid, "root_id": root, "task": task, "fold": fold,
            "sigma_node": float(sig), "sigma_cmp": float(cmp_sig), "delta_hat": float(dh),
            "noop": noop, "duplicate": dup, "soft": soft, "audit_measured": audit_measured,
            "delta_label": None if delta_label is None else float(delta_label),
            "skip_known": skip_known, "skip_gain": None if skip_gain is None else float(skip_gain),
        })
    return out


def _validate_predictions(rows, predictions_by_candidate):
    if not isinstance(predictions_by_candidate, Mapping) or not predictions_by_candidate:
        raise SelectorError("a non-empty candidate pool is required")
    pids = {r["proposal_id"] for r in rows}
    out = {}
    for cand, preds in sorted(predictions_by_candidate.items()):
        if not isinstance(cand, str) or not cand:
            raise SelectorError("candidate keys must be non-empty strings")
        if not isinstance(preds, Mapping) or set(preds) != pids:
            missing = sorted(pids - set(preds)) if isinstance(preds, Mapping) else []
            extra = sorted(set(preds) - pids) if isinstance(preds, Mapping) else []
            raise SelectorError(f"{cand}: predictions must cover exactly the candidate pool rows "
                                f"(missing {len(missing)}, extra {len(extra)})")
        out[cand] = {pid: _dist12(preds[pid], f"{cand}/{pid}") for pid in sorted(pids)}
    return out


def _decisions(rows, preds):
    P = np.vstack([preds[r["proposal_id"]] for r in rows])
    for i, r in enumerate(rows):
        if r["noop"]:
            P[i] = np.eye(N_BINS)[INERT]
    pi, mu, tau = arms.prior_moments(P, rows)
    sig = np.array([r["sigma_cmp"] for r in rows], dtype=float)
    sig_node = np.array([r["sigma_node"] for r in rows], dtype=float)
    g = PRICE_UNITS * sig_node
    dh = np.array([r["delta_hat"] for r in rows], dtype=float)
    ex, kp = rules.decide(pi, mu, tau, sig, g, dh)
    skip = np.array([r["noop"] or r["duplicate"] for r in rows], bool)
    ex, kp = ex & ~skip, kp & ~skip
    actions = []
    for execute, keep in zip(ex.tolist(), kp.tolist()):
        actions.append("run_keep" if keep else "run_discard" if execute else "skip")
    return actions, {"execute": ex.tolist(), "keep": kp.tolist(), "g": g.tolist()}


def _row_utility(row, action):
    """(supported, normalised utility, charged evaluations) under the frozen rule."""
    if action == "skip":
        if not row["skip_known"]:
            return False, None, 0
        return True, row["skip_gain"] / row["sigma_node"], 0
    if action in ("run_keep", "run_discard"):
        if not row["audit_measured"] or row["delta_label"] is None:
            return False, None, 1
        retained = row["delta_label"] if action == "run_keep" else 0.0
        return True, retained / row["sigma_node"] - PRICE_UNITS, 1
    raise SelectorError(f"unknown action {action!r}")


def _aggregate(rows_with_values):
    """Equal rows within root, equal scored roots within task, tasks equally."""
    by_task_root = defaultdict(list)
    for row, value in rows_with_values:
        if value is not None:
            by_task_root[(row["task"], row["root_id"])].append(float(value))
    by_task = defaultdict(list)
    for (task, _root), vals in by_task_root.items():
        by_task[task].append(float(np.mean(vals)))
    task_scores = {task: float(np.mean(vals)) for task, vals in sorted(by_task.items()) if vals}
    score = float(np.mean(list(task_scores.values()))) if task_scores else None
    roots_total = len({(r["task"], r["root_id"]) for r, _ in rows_with_values})
    tasks_total = len({r["task"] for r, _ in rows_with_values})
    scored_tasks = sorted(task_scores)
    missing_tasks = sorted({r["task"] for r, _ in rows_with_values} - set(task_scores))
    return score, {
        "eligible_rows": len(rows_with_values),
        "scored_rows": sum(1 for _, v in rows_with_values if v is not None),
        "missing_rows": sum(1 for _, v in rows_with_values if v is None),
        "total_roots": roots_total,
        "scored_roots": len(by_task_root),
        "missing_roots": roots_total - len(by_task_root),
        "total_tasks": tasks_total,
        "scored_tasks": len(scored_tasks),
        "missing_tasks": missing_tasks,
    }


def _rank(scores):
    entries = [(c, float(s)) for c, s in scores.items() if s is not None]
    entries.sort(key=lambda cs: (-cs[1], cs[0]))
    ranked = [{"candidate": c, "score": s, "rank": i + 1} for i, (c, s) in enumerate(entries)]
    winner = entries[0][0] if entries else None
    tied = sorted(c for c, s in entries if entries and abs(s - entries[0][1]) <= TIE_TOL)
    return {"ranking": ranked, "winner": winner, "tied_with_winner": tied,
            "unranked": sorted(c for c, s in scores.items() if s is None)}


def _avg_ranks(values):
    arr = np.asarray(values, float)
    order = np.argsort(arr, kind="mergesort")
    ranks = np.empty(len(arr), float)
    i = 0
    while i < len(arr):
        j = i
        while j + 1 < len(arr) and arr[order[j + 1]] == arr[order[i]]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2.0 + 1.0
        i = j + 1
    return ranks


def _spearman(x, y):
    if any(v is None for v in list(x) + list(y)) or len(x) != len(y) or len(x) < 2:
        return None
    rx, ry = _avg_ranks(x), _avg_ranks(y)
    if float(np.std(rx)) == 0.0 or float(np.std(ry)) == 0.0:
        return None
    return float(np.corrcoef(rx, ry)[0, 1])


def _scope_scores(rows, actions_by_cand, preds_by_cand):
    scores = {}
    coverage = {}
    for cand in sorted(preds_by_cand):
        actions = actions_by_cand[cand]
        pred_vals, dec_vals = [], []
        for row, action in zip(rows, actions):
            pred = preds_by_cand[cand][row["proposal_id"]]
            pred_v = None if row["soft"] is None else -float(metrics.rps(pred.reshape(1, -1),
                                                                         row["soft"].reshape(1, -1))[0])
            pred_vals.append((row, pred_v))
            supported, utility, _charged = _row_utility(row, action)
            dec_vals.append((row, utility if supported else None))
        pred_score, pred_cov = _aggregate(pred_vals)
        dec_score, dec_cov = _aggregate(dec_vals)
        scores[cand] = {
            "Kev-Pred": {"score": pred_score, "mean_rps": None if pred_score is None else -pred_score,
                         "coverage": pred_cov},
            "Kev-Decision": {"score": dec_score, "mean_utility": dec_score, "coverage": dec_cov},
        }
        coverage[cand] = {"Kev-Pred": pred_cov, "Kev-Decision": dec_cov}
    return scores, coverage


def _switch_summary(rows, pred_actions, dec_actions):
    pair_counts = Counter()
    dirs = {"execute_switch": 0, "keep_switch": 0, "skip_to_run": 0, "run_to_skip": 0,
            "discard_to_keep": 0, "keep_to_discard": 0}
    agreements = switches = 0
    signed_switches, signed_all = [], []
    unmeasured_switches = unmeasured_agreements = 0

    def execute(a):
        return a != "skip"

    for row, pa, da in zip(rows, pred_actions, dec_actions):
        pair_counts[f"{pa}->{da}"] += 1
        if pa == da:
            agreements += 1
        else:
            switches += 1
            if execute(pa) != execute(da):
                dirs["execute_switch"] += 1
                dirs["skip_to_run" if not execute(pa) else "run_to_skip"] += 1
            if execute(pa) and execute(da) and pa != da:
                dirs["keep_switch"] += 1
                dirs["discard_to_keep" if pa == "run_discard" else "keep_to_discard"] += 1
        sp, up, _ = _row_utility(row, pa)
        sd, ud, _ = _row_utility(row, da)
        if sp and sd:
            diff = ud - up
            signed_all.append(0.0 if pa == da else diff)
            if pa != da:
                signed_switches.append(diff)
        elif pa == da:
            unmeasured_agreements += 1
        else:
            unmeasured_switches += 1
    return {
        "agreements": agreements,
        "switches": switches,
        "action_pairs": dict(sorted(pair_counts.items())),
        "directions": dirs,
        "signed_value": {
            "agreements_at_zero": True,
            "switches_supported": len(signed_switches),
            "switches_unmeasured": unmeasured_switches,
            "agreements_unmeasured": unmeasured_agreements,
            "mean_over_supported_switches": (float(np.mean(signed_switches)) if signed_switches else None),
            "sum_over_supported_switches": (float(np.sum(signed_switches)) if signed_switches else None),
            "mean_over_all_supported_including_agreements": (
                float(np.mean(signed_all)) if signed_all else None),
        },
        "note": "unsupported actions are excluded from signed value and reported as unmeasured, never zero-imputed",
    }


def _root_values(rows, values):
    by_task = defaultdict(lambda: defaultdict(list))
    for row, value in zip(rows, values):
        if value is not None:
            by_task[row["task"]][row["root_id"]].append(float(value))
    out = {}
    for task, roots in sorted(by_task.items()):
        out[task] = {root: float(np.mean(vals)) for root, vals in sorted(roots.items()) if vals}
    return out


def _bootstrap(rows, values, *, draws=BOOTSTRAP_DRAWS, seed=BOOTSTRAP_SEED):
    root_values = _root_values(rows, values)
    if not root_values:
        return None
    rng = np.random.Generator(np.random.PCG64(seed))
    tasks = sorted(root_values)
    task_arrays = [np.array([root_values[t][r] for r in sorted(root_values[t])], float) for t in tasks]
    got = []
    for _ in range(draws):
        means = []
        for arr in task_arrays:
            pick = rng.integers(0, len(arr), len(arr))
            means.append(float(arr[pick].mean()))
        got.append(float(np.mean(means)))
    arr = np.asarray(got, float)
    lo, hi = np.quantile(arr, [0.025, 0.975], method="linear")
    return {"ci95": [float(lo), float(hi)], "draws": draws, "seed": seed,
            "conditional_on": "fixed fits/predictions; resamples whole roots within task equally across tasks",
            "root_counts_by_task": {t: len(root_values[t]) for t in tasks}}


def rank_candidates(rows, predictions_by_candidate, *, folds=None, bootstrap_draws=BOOTSTRAP_DRAWS,
                    bootstrap_seed=BOOTSTRAP_SEED) -> dict:
    """Rank candidates by Kev-Pred and Kev-Decision on development folds.

    ``rows``: list of row dicts (see module contract); ``folds``: optional root_id->fold
    mapping compatible with row['fold']/root fold file; ``predictions_by_candidate``:
    {candidate: {proposal_id: 12-bin probabilities}} shared by both criteria.
    """
    rows = _validate_rows(rows, folds)
    preds = _validate_predictions(rows, predictions_by_candidate)
    actions_by_cand = {}
    for cand in sorted(preds):
        actions_list = []
        # process all rows for this candidate
        acts, _ = _decisions(rows, preds[cand])
        actions_by_cand[cand] = acts

    def scope(rows_subset, label):
        scores, coverage = _scope_scores(rows_subset, actions_by_cand, preds)
        pred_scores = {c: scores[c]["Kev-Pred"]["score"] for c in sorted(scores)}
        dec_scores = {c: scores[c]["Kev-Decision"]["score"] for c in sorted(scores)}
        ranks_pred = _rank(pred_scores)
        ranks_dec = _rank(dec_scores)
        # paired selector winner switch summary uses actions over this subset
        wp, wd = ranks_pred["winner"], ranks_dec["winner"]
        switch = None
        if wp is not None and wd is not None:
            idx = {r["proposal_id"]: i for i, r in enumerate(rows)}
            pa = [actions_by_cand[wp][idx[r["proposal_id"]]] for r in rows_subset]
            da = [actions_by_cand[wd][idx[r["proposal_id"]]] for r in rows_subset]
            switch = _switch_summary(rows_subset, pa, da)
            switch["Kev-Pred_winner"] = wp
            switch["Kev-Decision_winner"] = wd
        return {
            "scores": scores,
            "ranks": {"Kev-Pred": ranks_pred, "Kev-Decision": ranks_dec},
            "winners": {"Kev-Pred": wp, "Kev-Decision": wd},
            "winner_scores": {"Kev-Pred": pred_scores.get(wp) if wp else None,
                              "Kev-Decision": dec_scores.get(wd) if wd else None},
            "switch_summary": switch,
            "coverage": coverage,
        }

    overall = scope(rows, "overall")
    by_fold = {}
    for f in (0, 1, 2):
        sub = [r for r in rows if r["fold"] == f]
        if sub:
            by_fold[str(f)] = scope(sub, f"fold{f}")

    # Spearman between higher-is-better scores (same candidate ordering)
    cands = sorted(preds)
    spearman = {}
    for label, block in [("overall", overall)] + [(f"fold{f}", by_fold[str(f)]) for f in (0, 1, 2) if str(f) in by_fold]:
        x = [block["scores"][c]["Kev-Pred"]["score"] for c in cands]
        y = [block["scores"][c]["Kev-Decision"]["score"] for c in cands]
        spearman[label] = _spearman(x, y)

    # winner stability per selector
    stability = {}
    for sel in ("Kev-Pred", "Kev-Decision"):
        fw = {f: by_fold[f]["winners"][sel] for f in sorted(by_fold)}
        ow = overall["winners"][sel]
        stability[sel] = {
            "overall_winner": ow,
            "fold_winners": fw,
            "folds_agreeing_with_overall": sum(1 for v in fw.values() if v == ow),
            "stable_across_folds": bool(fw) and all(v == ow for v in fw.values()),
        }

    # root bootstrap conditional on fixed predictions
    index_of = {r["proposal_id"]: i for i, r in enumerate(rows)}
    boot = {}
    for sel in ("Kev-Pred", "Kev-Decision"):
        boot[sel] = {}
        for c in cands:
            pred_rows, pred_vals = [], []
            for row in rows:
                if sel == "Kev-Pred":
                    if row["soft"] is None:
                        continue
                    p = preds[c][row["proposal_id"]]
                    pred_vals.append(-float(metrics.rps(p.reshape(1, -1), row["soft"].reshape(1, -1))[0]))
                    pred_rows.append(row)
                else:
                    action = actions_by_cand[c][index_of[row["proposal_id"]]]
                    ok, util, _ = _row_utility(row, action)
                    if ok:
                        pred_rows.append(row)
                        pred_vals.append(util)
            boot[sel][c] = _bootstrap(pred_rows, pred_vals, draws=bootstrap_draws, seed=bootstrap_seed)
    return {
        "schema": SCHEMA,
        "frozen_spec": FROZEN_SPEC,
        "candidates": cands,
        "overall": overall,
        "by_fold": by_fold,
        "spearman": spearman,
        "winner_stability": stability,
        "bootstrap": {"Kev-Pred": boot["Kev-Pred"], "Kev-Decision": boot["Kev-Decision"]},
        "predictions_sha256": {
            c: hashlib.sha256(json.dumps({pid: preds[c][pid].tolist() for pid in sorted(preds[c])},
                                         sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            for c in cands
        },
        "coverage_note": "missing/unmeasured outcomes are reported in coverage and never imputed as zero",
    }
