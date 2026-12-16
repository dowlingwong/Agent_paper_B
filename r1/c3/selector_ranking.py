"""§4F outer selection on development folds: Kev-Pred vs Kev-Decision (local/20261216-03 A, card -06 corrections).

Tier 1 development scoring. One candidate pool and the same prediction vector per
setting/seed/row feed both criteria on ONE common supported row set:

* Kev-Pred: minimises mean RPS of the audited increment over the common set.
* Kev-Decision: maximises mean retained increment minus price times charged
  evaluations over the same common set, in frozen task-scale (sigma_node) units.

Corrections from local/20261216-06:
1. Common support: one row set for all candidates, both selectors and all seed
   replicates (rows with an audited soft label and a known increment -- audited
   increment or forced no-op -- with predictions from every complete setting/seed).
   Both scores and both root-bootstrap intervals use that set. The wider RPS
   population and per-candidate coverage are reported separately.
2. Skip/discard: with an audited increment all three one-step outcomes are known:
   skip = 0 retained / 0 charged, run+discard = 0 retained / 1 charged, run+keep
   = audited increment / 1 charged. Missing increments stay out for every candidate
   (never imputed). Forced duplicates have identical actions under every candidate
   and enter the agreement denominator only when known; otherwise they are coverage.
3. Seeds: candidates are settings (e.g. learning rate, step), not setting × seed.
   Each setting's score is averaged over the same expected seeds; a missing seed
   makes the setting incomplete and it is reported, never ranked.

Frozen before any ranking (``FROZEN_SPEC``): price 0.1 sigma_node per charged
evaluation, verification access none (one charged evaluation per executed decision),
the A5 offline rule layer (no-op inert/skip, duplicate skip, prior moments with
tau floor 0.15, execute iff V* >= g, keep iff execute and Delta_hat > t*), equal row
weight within root, equal roots within task, tasks equally, deterministic tie rule,
root-bootstrap seed/draws. Optional training-prior / history-only forecast vectors
give RPS skill when supplied (undefined on a zero baseline, never divided by zero).
Kev-Return is P2 and not implemented here.
"""
from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from typing import Mapping

import numpy as np

from r1.c3 import arms, rules
from r1.c3.labels import INERT, N_BINS
from r1.c3.train import metrics

SCHEMA = "paperb_kev_selector_ranking/v2"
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
    "common": ("ONE common row set for all candidates, both selectors and all expected seeds: audited 12-bin soft "
               "label present, known increment (audited increment or forced no-op), and a prediction from every "
               "complete setting for every expected seed"),
    "wider_RPS": "rows with an audited soft label and a candidate prediction (reported separately, never used for ranking)",
    "Kev-Decision": ("all three one-step outcomes are known on the common set: skip = 0 retained, 0 charged; "
                     "run+discard = 0 retained, 1 charged; run+keep = audited increment, 1 charged; unknown "
                     "increments stay out for every candidate and are never imputed"),
}
TIE_RULE = ("higher-is-better scores within 1e-12 are tied; deterministic order is score descending then "
            "setting key ascending; ordinal ranks follow that order")
FROZEN_SPEC = {
    "schema": SCHEMA,
    "price_units": PRICE_UNITS,
    "price_basis": "0.1 sigma_node per charged evaluation",
    "verification_access": VERIFICATION_ACCESS,
    "decision_rule": DECISION_RULE,
    "scoring_population": SCORING_POPULATION,
    "task_scale": TASK_SCALE,
    "averaging": AVERAGING,
    "seed_rule": "average scores and root values over the expected seeds within each setting; missing seed = incomplete setting",
    "tie_rule": TIE_RULE,
    "tie_tol": TIE_TOL,
    "bootstrap": {"draws": BOOTSTRAP_DRAWS, "seed": BOOTSTRAP_SEED,
                  "generator": "numpy.random.Generator(PCG64)", "unit": "whole root within task",
                  "interval": "95% linear percentile", "conditional_on": "fixed predictions and fits",
                  "row_set": "the common supported row set"},
    "skill": "RPS skill 1 - mean_rps(setting)/mean_rps(baseline) on the common set; undefined if baseline is missing or zero",
    "kev_return": "P2, not implemented",
}


class SelectorError(ValueError):
    """A refusal for an invalid setting, prediction, row or score input."""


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
        known = bool(noop or (audit_measured and delta_label is not None))
        out.append({
            "proposal_id": pid, "root_id": root, "task": task, "fold": fold,
            "sigma_node": float(sig), "sigma_cmp": float(cmp_sig), "delta_hat": float(dh),
            "noop": noop, "duplicate": dup, "soft": soft, "audit_measured": audit_measured,
            "delta_label": None if delta_label is None else float(delta_label),
            "known_increment": known,
        })
    return out


def _validate_settings(rows, predictions_by_candidate, expected_seeds):
    if not isinstance(predictions_by_candidate, Mapping) or not predictions_by_candidate:
        raise SelectorError("a non-empty candidate setting pool is required")
    pids = {r["proposal_id"] for r in rows}
    raw_settings = {}
    for setting, seeds_map in sorted(predictions_by_candidate.items()):
        if not isinstance(setting, str) or not setting:
            raise SelectorError("candidate setting keys must be non-empty strings")
        if not isinstance(seeds_map, Mapping) or not seeds_map:
            raise SelectorError(f"{setting}: a non-empty mapping seed -> predictions is required")
        seeds = {}
        for seed, preds in seeds_map.items():
            if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
                raise SelectorError(f"{setting}: seed must be a nonnegative int, got {seed!r}")
            if seed in seeds:
                raise SelectorError(f"{setting}: duplicate seed {seed}")
            if not isinstance(preds, Mapping):
                raise SelectorError(f"{setting}/{seed}: prediction mapping required")
            extra = sorted(set(preds) - pids)
            if extra:
                raise SelectorError(f"{setting}/{seed}: predictions for unknown rows {extra[:3]}")
            seeds[seed] = {pid: _dist12(value, f"{setting}/{seed}/{pid}") for pid, value in preds.items()}
        if not seeds:
            raise SelectorError(f"{setting}: no seed predictions")
        raw_settings[setting] = seeds
    union = sorted({s for seeds in raw_settings.values() for s in seeds})
    if expected_seeds is None:
        expected = union
    else:
        if not isinstance(expected_seeds, (list, tuple, set)) or not expected_seeds:
            raise SelectorError("expected_seeds must be a non-empty sequence of nonnegative ints")
        expected = sorted(expected_seeds)
        if any(isinstance(s, bool) or not isinstance(s, int) or s < 0 for s in expected) or len(set(expected)) != len(expected):
            raise SelectorError("expected_seeds must contain distinct nonnegative ints")
        for setting, seeds in raw_settings.items():
            extra = sorted(set(seeds) - set(expected))
            if extra:
                raise SelectorError(f"{setting}: unexpected seeds {extra}")
    complete = {s: seeds for s, seeds in raw_settings.items()
                if all(seed in seeds for seed in expected)}
    incomplete = {s: {"expected_seeds": expected, "present_seeds": sorted(seeds),
                      "missing_seeds": sorted(set(expected) - set(seeds))}
                  for s, seeds in raw_settings.items() if s not in complete}
    return raw_settings, complete, incomplete, expected


def _validate_baselines(rows, skill_baselines):
    if skill_baselines is None:
        return {}
    if not isinstance(skill_baselines, Mapping):
        raise SelectorError("skill_baselines must be a mapping label -> {proposal_id: distribution}")
    pids = {r["proposal_id"] for r in rows}
    out = {}
    for label, preds in sorted(skill_baselines.items()):
        if not isinstance(label, str) or not label:
            raise SelectorError("baseline labels must be non-empty strings")
        if not isinstance(preds, Mapping):
            raise SelectorError(f"baseline {label!r}: prediction mapping required")
        extra = sorted(set(preds) - pids)
        if extra:
            raise SelectorError(f"baseline {label!r}: predictions for unknown rows {extra[:3]}")
        out[label] = {pid: _dist12(value, f"baseline {label}/{pid}") for pid, value in preds.items()}
    return out


def _decisions(rows, preds):
    if not rows:
        return []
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
    return ["run_keep" if keep else "run_discard" if execute else "skip"
            for execute, keep in zip(ex.tolist(), kp.tolist())]


def _row_utility(row, action):
    """Normalised one-step utility on a common-set row; all three actions are known there."""
    if not row["known_increment"]:
        raise SelectorError(f"{row['proposal_id']}: utility requested outside the common support")
    if action == "skip":
        return 0.0
    if action == "run_discard":
        return -PRICE_UNITS
    if action == "run_keep":
        retained = 0.0 if row["noop"] else float(row["delta_label"])
        return retained / row["sigma_node"] - PRICE_UNITS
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
    missing_tasks = sorted({r["task"] for r, _ in rows_with_values} - set(task_scores))
    return score, {
        "eligible_rows": len(rows_with_values),
        "scored_rows": sum(1 for _, v in rows_with_values if v is not None),
        "missing_rows": sum(1 for _, v in rows_with_values if v is None),
        "total_roots": roots_total,
        "scored_roots": len(by_task_root),
        "missing_roots": roots_total - len(by_task_root),
        "total_tasks": tasks_total,
        "scored_tasks": len(task_scores),
        "missing_tasks": missing_tasks,
    }


def _root_values(rows, values):
    by_task = defaultdict(lambda: defaultdict(list))
    for row, value in zip(rows, values):
        if value is not None:
            by_task[row["task"]][row["root_id"]].append(float(value))
    return {task: {root: float(np.mean(vals)) for root, vals in sorted(roots.items()) if vals}
            for task, roots in sorted(by_task.items())}


def _bootstrap_root_values(root_values, *, draws=BOOTSTRAP_DRAWS, seed=BOOTSTRAP_SEED):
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
    lo, hi = np.quantile(np.asarray(got, float), [0.025, 0.975], method="linear")
    return {"ci95": [float(lo), float(hi)], "draws": draws, "seed": seed,
            "conditional_on": "fixed fits/predictions on the common set; resamples whole roots within task equally across tasks",
            "root_counts_by_task": {t: len(root_values[t]) for t in tasks}}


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


def _switch_summary(rows, pred_actions_by_seed, dec_actions_by_seed):
    pair_counts = Counter()
    dirs = {"execute_switch": 0, "keep_switch": 0, "skip_to_run": 0, "run_to_skip": 0,
            "discard_to_keep": 0, "keep_to_discard": 0}
    agreements = switches = unmeasured_switches = unmeasured_agreements = 0
    signed_switches, signed_all = [], []

    def execute(a):
        return a != "skip"

    for seed in sorted(pred_actions_by_seed):
        for row, pa, da in zip(rows, pred_actions_by_seed[seed], dec_actions_by_seed[seed]):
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
            # all three outcomes are known on every common-set row
            diff = _row_utility(row, da) - _row_utility(row, pa)
            signed_all.append(0.0 if pa == da else diff)
            if pa != da:
                signed_switches.append(diff)
    return {
        "seeds": sorted(pred_actions_by_seed),
        "agreements": agreements,
        "switches": switches,
        "action_pairs": dict(sorted(pair_counts.items())),
        "directions": dirs,
        "signed_value": {
            "agreements_at_zero": True,
            "switches_supported": len(signed_switches),
            "switches_unmeasured": 0,
            "agreements_unmeasured": 0,
            "mean_over_supported_switches": (float(np.mean(signed_switches)) if signed_switches else None),
            "sum_over_supported_switches": (float(np.sum(signed_switches)) if signed_switches else None),
            "mean_over_all_supported_including_agreements": (
                float(np.mean(signed_all)) if signed_all else None),
        },
        "note": "common-set outcomes are all known; agreements contribute zero signed difference",
    }


def rank_candidates(rows, predictions_by_candidate, *, folds=None, expected_seeds=None,
                    skill_baselines=None, bootstrap_draws=BOOTSTRAP_DRAWS,
                    bootstrap_seed=BOOTSTRAP_SEED) -> dict:
    """Rank settings by Kev-Pred and Kev-Decision on the common supported row set.

    ``predictions_by_candidate``: {setting: {seed: {proposal_id: 12-bin probabilities}}}.
    """
    rows = _validate_rows(rows, folds)
    raw_settings, complete, incomplete, expected = _validate_settings(
        rows, predictions_by_candidate, expected_seeds)
    baselines = _validate_baselines(rows, skill_baselines)

    def row_pred(setting, seed, row):
        return complete[setting][seed].get(row["proposal_id"])

    def common_rows_for(scope_rows):
        out, reasons = [], Counter()
        for row in scope_rows:
            if row["soft"] is None:
                reasons["missing_soft_label"] += 1
                continue
            if not row["known_increment"]:
                reasons["missing_audited_increment"] += 1
                continue
            missing = []
            for setting in sorted(complete):
                for seed in expected:
                    if row_pred(setting, seed, row) is None:
                        missing.append(f"{setting}/{seed}")
            if missing:
                reasons["missing_prediction"] += 1
                continue
            out.append(row)
        return out, dict(sorted(reasons.items()))

    def scope(scope_rows, label):
        common, excluded = common_rows_for(scope_rows)
        common_ids = {r["proposal_id"] for r in common}
        # actions per setting / seed on the common row set
        actions_by_setting = {}
        for setting in sorted(complete):
            actions_by_setting[setting] = {}
            for seed in expected:
                if common:
                    actions_by_setting[setting][seed] = _decisions(
                        common, complete[setting][seed])
                else:
                    actions_by_setting[setting][seed] = []
        # per-setting scores: average per-seed scores (same expected seeds)
        scores = {}
        coverage = {}
        baseline_mean_rps = {}
        for label_b, preds_b in sorted(baselines.items()):
            if not common or any(row["proposal_id"] not in preds_b for row in common):
                baseline_mean_rps[label_b] = None
                continue
            vals = [(row, -float(metrics.rps(preds_b[row["proposal_id"]].reshape(1, -1),
                                             row["soft"].reshape(1, -1))[0])) for row in common]
            bscore, _bcov = _aggregate(vals)
            baseline_mean_rps[label_b] = None if bscore is None else -bscore
        for setting in sorted(complete):
            pred_seed_scores, dec_seed_scores, wider_seed_scores = [], [], []
            per_seed_cov = {}
            for seed in expected:
                pred_vals, dec_vals = [], []
                actions = actions_by_setting[setting][seed]
                for row, action in zip(common, actions):
                    p = complete[setting][seed][row["proposal_id"]]
                    pred_vals.append((row, -float(metrics.rps(p.reshape(1, -1),
                                                               row["soft"].reshape(1, -1))[0])))
                    dec_vals.append((row, _row_utility(row, action)))
                ps, _pc = _aggregate(pred_vals)
                ds, _dc = _aggregate(dec_vals)
                if ps is not None:
                    pred_seed_scores.append(ps)
                if ds is not None:
                    dec_seed_scores.append(ds)
                # wider RPS: rows with soft and this seed's prediction, in this scope
                wider_vals = []
                for row in scope_rows:
                    if row["soft"] is None:
                        continue
                    p = complete[setting][seed].get(row["proposal_id"])
                    if p is None:
                        continue
                    wider_vals.append((row, -float(metrics.rps(p.reshape(1, -1),
                                                               row["soft"].reshape(1, -1))[0])))
                ws, wcov = _aggregate(wider_vals)
                if ws is not None:
                    wider_seed_scores.append(ws)
                per_seed_cov[str(seed)] = {
                    "prediction_rows_in_scope": sum(1 for r in scope_rows
                                                    if r["proposal_id"] in complete[setting][seed]),
                    "scored_common_rows": len(common),
                    "wider_rps_rows": len(wider_vals),
                    "wider_rps_roots": wcov["scored_roots"],
                }
            p_score = float(np.mean(pred_seed_scores)) if len(pred_seed_scores) == len(expected) else None
            d_score = float(np.mean(dec_seed_scores)) if len(dec_seed_scores) == len(expected) else None
            wider_score = float(np.mean(wider_seed_scores)) if len(wider_seed_scores) == len(expected) else None
            skill = {}
            for label_b, base_rps in baseline_mean_rps.items():
                if base_rps is None or base_rps <= 0.0 or p_score is None:
                    skill[label_b] = {"skill": None, "baseline_mean_rps": base_rps,
                                      "reason": "baseline unavailable, missing on common rows, or zero baseline"}
                else:
                    skill[label_b] = {"skill": float(1.0 - (-p_score) / base_rps),
                                      "baseline_mean_rps": base_rps}
            coverage[setting] = {
                "eligible_rows": len(scope_rows),
                "common_rows": len(common),
                "excluded_rows": dict(excluded),
                "by_seed": per_seed_cov,
                "wider_rps_rows": {str(seed): per_seed_cov[str(seed)]["wider_rps_rows"] for seed in expected},
            }
            scores[setting] = {
                "Kev-Pred": {"score": p_score, "mean_rps": None if p_score is None else -p_score,
                             "coverage": coverage[setting], "skill": skill},
                "Kev-Decision": {"score": d_score, "mean_utility": d_score, "coverage": coverage[setting]},
                "wider_rps": {
                    "mean_rps": None if wider_score is None else -wider_score,
                    "score": wider_score,
                    "scored_rows_by_seed": {str(seed): per_seed_cov[str(seed)]["wider_rps_rows"]
                                            for seed in expected},
                    "note": "wider soft-label RPS population, reported separately and not used for ranking",
                },
            }
        pred_scores = {c: scores[c]["Kev-Pred"]["score"] for c in sorted(scores)}
        dec_scores = {c: scores[c]["Kev-Decision"]["score"] for c in sorted(scores)}
        ranks_pred = _rank(pred_scores)
        ranks_dec = _rank(dec_scores)
        wp, wd = ranks_pred["winner"], ranks_dec["winner"]
        switch = None
        if wp is not None and wd is not None:
            switch = _switch_summary(common, actions_by_setting[wp], actions_by_setting[wd])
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
            "common_support": {
                "rows": len(common),
                "eligible_rows": len(scope_rows),
                "excluded": dict(excluded),
                "row_ids_sha256": hashlib.sha256(
                    json.dumps(sorted(common_ids), separators=(",", ":")).encode()).hexdigest(),
                "shared_by_all_settings_selectors_and_seeds": True,
            },
            "incomplete_settings": incomplete,
        }

    overall = scope(rows, "overall")
    by_fold = {}
    for f in (0, 1, 2):
        sub = [r for r in rows if r["fold"] == f]
        if sub:
            by_fold[str(f)] = scope(sub, f"fold{f}")

    cands = sorted(complete)
    spearman = {}
    for label, block in [("overall", overall)] + [(f"fold{f}", by_fold[str(f)]) for f in (0, 1, 2) if str(f) in by_fold]:
        x = [block["scores"][c]["Kev-Pred"]["score"] for c in cands]
        y = [block["scores"][c]["Kev-Decision"]["score"] for c in cands]
        spearman[label] = _spearman(x, y)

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

    # root bootstrap on the common set, averaging seed root values within each setting
    boot = {"Kev-Pred": {}, "Kev-Decision": {}}
    common_overall, _ = common_rows_for(rows)
    for sel in ("Kev-Pred", "Kev-Decision"):
        for setting in cands:
            if not common_overall:
                boot[sel][setting] = None
                continue
            seed_roots = []
            for seed in expected:
                if sel == "Kev-Pred":
                    vals = []
                    for row in common_overall:
                        p = complete[setting][seed][row["proposal_id"]]
                        vals.append(-float(metrics.rps(p.reshape(1, -1), row["soft"].reshape(1, -1))[0]))
                    seed_roots.append(_root_values(common_overall, vals))
                else:
                    acts = _decisions(common_overall, complete[setting][seed])
                    vals = [_row_utility(row, a) for row, a in zip(common_overall, acts)]
                    seed_roots.append(_root_values(common_overall, vals))
            acc = {}
            for rv in seed_roots:
                for task, roots in rv.items():
                    t = acc.setdefault(task, defaultdict(list))
                    for root, val in roots.items():
                        t[root].append(val)
            mean_roots = {task: {root: float(np.mean(vals)) for root, vals in sorted(roots.items())}
                          for task, roots in sorted(acc.items())}
            boot[sel][setting] = _bootstrap_root_values(
                mean_roots, draws=bootstrap_draws, seed=bootstrap_seed)

    return {
        "schema": SCHEMA,
        "frozen_spec": FROZEN_SPEC,
        "candidates": cands,
        "incomplete_settings": incomplete,
        "expected_seeds": expected,
        "overall": overall,
        "by_fold": by_fold,
        "spearman": spearman,
        "winner_stability": stability,
        "bootstrap": boot,
        "predictions_sha256": {
            c: hashlib.sha256(json.dumps(
                {str(seed): {pid: complete[c][seed][pid].tolist() for pid in sorted(complete[c][seed])}
                 for seed in expected}, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            for c in cands
        },
        "coverage_note": "common support is shared by all candidates/settings, selectors and seeds; wider RPS and per-candidate coverage are reported separately; missing increments or labels are never imputed",
    }
