#!/usr/bin/env python3
"""compute/20261219-68 addendum 4: projection key and join checks (stdlib only).

Not run on real L1 rows now.  The production adapter will call the pinned main
a4_exposure_map.parse_prompt_opportunity (sha 2c414f8f...) to obtain the
canonical edit text; this module keys and checks supplied canonical edit text.
"""
from __future__ import annotations

import hashlib
import json
import math

from phase_prior_analysis import AnalysisStop, ORIGINAL_CAP, runs_from_budget_frac_left, row_phase

KEY_SCHEMA = "paperb_l1_projection_keys/v1"
EXPECTED = {
    "roots": 72, "tasks": 8, "folds": 3,
    "rows": 5055, "soft_rows": 2141, "unlabelled_or_duplicate_rows": 2914,
    "heldout_roots_per_fold": 24,
    "fold_soft": {0: 733, 1: 693, 2: 715},
    "fold_rows": {0: 1692, 1: 1676, 2: 1687},
}


def edit_key(task, canonical_edit_text):
    if not isinstance(task, str) or not task:
        raise AnalysisStop("task required for edit key")
    if not isinstance(canonical_edit_text, str) or not canonical_edit_text.strip():
        raise AnalysisStop("canonical edit text required for edit key")
    payload = json.dumps(["paperb_l1_edit/v1", task, canonical_edit_text],
                         separators=(",", ":"), sort_keys=False).encode()
    return hashlib.sha256(payload).hexdigest()


def exact_edit_key(task, active_config_canonical, canonical_edit_text):
    payload = json.dumps(["paperb_l1_exact_edit/v1", task, active_config_canonical,
                          canonical_edit_text], separators=(",", ":"), sort_keys=False).encode()
    return hashlib.sha256(payload).hexdigest()


def projection_keys(row, folds_by_root, canonical_edit_text=None, active_config=None):
    task = row.get("task")
    root = row.get("root_id")
    pid = row.get("proposal_id")
    if not isinstance(pid, str) or not pid:
        raise AnalysisStop("proposal_id required")
    if root not in folds_by_root:
        raise AnalysisStop(f"{pid}: root_id {root!r} not in folds roster")
    if task != folds_by_root[root]["task"]:
        raise AnalysisStop(f"{pid}: task differs from folds roster")
    if canonical_edit_text is None:
        prompt = row.get("prompt")
        if isinstance(prompt, dict):
            canonical_edit_text = prompt.get("canonical_edit_text")
    if canonical_edit_text is None:
        raise AnalysisStop(f"{pid}: canonical edit text not supplied; production uses pinned parser")
    keys = {
        "schema": KEY_SCHEMA,
        "task_key": task,
        "root_key": root,
        "fold_key": folds_by_root[root]["fold"],
        "descendant_key": pid,
        "edit_key": edit_key(task, canonical_edit_text),
    }
    if active_config is not None:
        keys["exact_edit_key"] = exact_edit_key(task, active_config, canonical_edit_text)
    return keys


def check_join_counts(rows, folds_doc, expected=None):
    exp = dict(EXPECTED)
    if expected:
        exp.update(expected)
    roots = {r["root_id"]: r for r in folds_doc["roots"]}
    if len(roots) != exp["roots"]:
        raise AnalysisStop(f"folds roots {len(roots)} != {exp['roots']}")
    tasks = {r["task"] for r in roots.values()}
    if len(tasks) != exp["tasks"]:
        raise AnalysisStop(f"folds tasks {len(tasks)} != {exp['tasks']}")
    folds = {r["fold"] for r in roots.values()}
    if folds != set(range(exp["folds"])):
        raise AnalysisStop(f"folds keys {sorted(folds)} != 0..{exp['folds']-1}")
    per_fold_roots = {f: sum(1 for r in roots.values() if r["fold"] == f) for f in folds}
    if any(v != exp["heldout_roots_per_fold"] for v in per_fold_roots.values()):
        raise AnalysisStop(f"heldout roots per fold {per_fold_roots} != {exp['heldout_roots_per_fold']}")
    seen = set()
    soft = 0
    per_fold_soft = {f: 0 for f in folds}
    per_fold_rows = {f: 0 for f in folds}
    unsupported_reasons = {}
    seen_edit = {}
    for row in rows:
        pid = row.get("proposal_id")
        if not isinstance(pid, str) or not pid or pid in seen:
            raise AnalysisStop(f"invalid or duplicate proposal_id {pid!r}")
        seen.add(pid)
        root = row.get("root_id")
        if root not in roots:
            raise AnalysisStop(f"{pid}: root not in folds")
        if row.get("task") != roots[root]["task"]:
            raise AnalysisStop(f"{pid}: task mismatch")
        fold = row.get("fold", roots[root]["fold"])
        if fold != roots[root]["fold"]:
            raise AnalysisStop(f"{pid}: fold mismatch")
        per_fold_rows[fold] += 1
        has_soft = row.get("soft") is not None
        if has_soft:
            soft += 1
            per_fold_soft[fold] += 1
        known_inc = bool(row.get("audit_measured")) and isinstance(row.get("delta_label"), (int, float))
        if not has_soft or not known_inc:
            reason = "missing_soft_label" if not has_soft else "missing_audited_increment"
            unsupported_reasons[reason] = unsupported_reasons.get(reason, 0) + 1
        ek = row.get("edit_key")
        if ek is not None:
            seen_edit[ek] = seen_edit.get(ek, 0) + 1
    if len(rows) != exp["rows"]:
        raise AnalysisStop(f"rows {len(rows)} != {exp['rows']}")
    if soft != exp["soft_rows"]:
        raise AnalysisStop(f"soft rows {soft} != {exp['soft_rows']}")
    for f in folds:
        if per_fold_rows[f] != exp["fold_rows"][f]:
            raise AnalysisStop(f"fold {f} rows {per_fold_rows[f]} != {exp['fold_rows'][f]}")
        if per_fold_soft[f] != exp["fold_soft"][f]:
            raise AnalysisStop(f"fold {f} soft rows {per_fold_soft[f]} != {exp['fold_soft'][f]}")
    unlabelled = len(rows) - soft
    if unlabelled != exp["unlabelled_or_duplicate_rows"]:
        raise AnalysisStop(f"unlabelled rows {unlabelled} != {exp['unlabelled_or_duplicate_rows']}")
    return {
        "rows": len(rows), "soft_rows": soft, "unlabelled_or_duplicate_rows": unlabelled,
        "roots": len(roots), "tasks": len(tasks), "folds": sorted(folds),
        "heldout_roots_per_fold": per_fold_roots,
        "per_fold_rows": per_fold_rows, "per_fold_soft": per_fold_soft,
        "unique_descendant_keys": len(seen),
        "edit_keys": len(seen_edit),
        "repeated_edit_keys": sum(1 for v in seen_edit.values() if v > 1),
        "unsupported_reasons": unsupported_reasons,
    }


def check_phase_feature_conversion(rows):
    """Verify budget_frac_left conversion, budget_index bound and monotonicity per campaign."""
    prev = {}
    violations = []
    for row in rows:
        feats = row.get("features")
        if not isinstance(feats, dict):
            raise AnalysisStop(f"{row.get('proposal_id')}: features mapping required")
        k, u = runs_from_budget_frac_left(feats.get("budget_frac_left"), feats.get("budget_index"))
        camp = (row.get("task"), row.get("root_id"), row.get("source"), row.get("memory_mode"))
        b = int(round(float(feats["budget_index"])))
        if camp in prev:
            pb, pk = prev[camp]
            if b <= pb:
                violations.append((row.get("proposal_id"), "budget_index not strictly increasing"))
            if k < pk:
                violations.append((row.get("proposal_id"), "runs_spent decreased"))
            if k - pk > 2:
                violations.append((row.get("proposal_id"), f"runs_spent jump {pk}->{k} > 2"))
        prev[camp] = (b, k)
    if violations:
        raise AnalysisStop(f"phase feature conversion violations: {violations[:5]}")
    return {"rows_checked": len(rows), "campaigns": len(prev), "violations": 0}


def missingness_report(rows):
    """Count every missing/unsupported field without imputing anything."""
    fields = ("soft", "delta_label", "audit_measured", "sigma_node", "sigma_cmp",
              "delta_hat", "prompt", "features")
    counts = {f: 0 for f in fields}
    reasons = {}
    for r in rows:
        for f in fields:
            v = r.get(f)
            if v is None:
                counts[f] += 1
        if r.get("soft") is None:
            reasons["missing_soft_label"] = reasons.get("missing_soft_label", 0) + 1
        if not (bool(r.get("audit_measured")) and isinstance(r.get("delta_label"), (int, float))):
            reasons["missing_audited_increment"] = reasons.get("missing_audited_increment", 0) + 1
        for f in ("delta_hat", "sigma_node", "sigma_cmp"):
            if not isinstance(r.get(f), (int, float)) or not math.isfinite(float(r.get(f))):
                reasons[f"invalid_{f}"] = reasons.get(f"invalid_{f}", 0) + 1
    return {"field_missing_counts": counts, "unsupported_reasons": reasons}
