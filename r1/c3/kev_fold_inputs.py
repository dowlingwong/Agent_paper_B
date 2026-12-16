"""§4F Kev-Pred vs Kev-Decision grouped-fold inputs (local/20261216-03 A, tier 1).

Builds, for the three 72-root/8-task P3 grouped folds of compute/20261216-05
(folds.json sha256 88c52535…), per-fold role-disjoint SFT, early-stopping and
calibration inputs plus the held-out scoring rows and two leakage-free
baselines.  Six fit roots per task are split by root into four SFT, one
early-stopping and one calibration root; the held-out three roots per task are
never written to any fitting file and never enter normalization, stopping,
calibration or baselines.

Fixed Kev-4B base/recipe: Qwen3.5-4B-Base base + jaredpalmer/kev-4b adapter
pins, rps+ce, effective batch 16 (micro 8), five epochs, lr {1e-5,3e-5,1e-4} ×
seeds {0,1,2} = 27 fits.  This module materializes inputs only; it does not
train or read test/protected material.  Real rows are prepared from the cleared
Sweep 1/2 train/dev reader on the data host and passed as a JSONL bundle.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from typing import Mapping, Sequence

import numpy as np

SCHEMA = "paperb_kev_fold_inputs/v1"
FOLDS_SHA256 = "88c5253528367d5c40a2febd7426c4db1825d401f719db56339ce149ec90d984"
PRIMARY_TASKS = ("digits_mlp", "openml_breast_w", "openml_climate", "openml_credit_approval",
                 "openml_ionosphere", "openml_sonar", "openml_wdbc", "tabular_mlp")
FOLDS_PER_TASK = 3
ROOTS_PER_TASK = 9
INNER_ROLES = ("sft", "early_stop", "calibration")
INNER_COUNTS = {"sft": 4, "early_stop": 1, "calibration": 1}
INNER_RULE = ("per task and fold, order the six fit roots by sha256('paperb_kev_fold_inner/v1:' + root_id); "
              "first four = SFT, fifth = early_stop, sixth = calibration")
FOLDS_RULE = "per task, order eligible roots by sha256('paperb_grouped_fold/v1:' + root_id); fold = index % 3"
KEV_BASE = {
    "family": "kev",
    "base_repo": "Qwen/Qwen3.5-4B-Base",
    "base_revision": "1001bb4d826a52d1f399e183466143f4da7b741b",
    "adapter_repo": "jaredpalmer/kev-4b",
    "adapter_revision": "591dcb5bd6d05eb0b5131ea6608f93f10243335c",
    "head_form": "softmax12",
}
KEV_RECIPE = {
    "loss": "rps+ce", "effective_batch": 16, "micro_batch": 8, "max_epochs": 5,
    "warmup_frac": 0.05, "eval_every_frac": 0.25, "patience": 2,
    "lr_grid": [1e-5, 3e-5, 1e-4], "head_lr": 1e-3, "token_lr": 1e-4,
    "temperature_scaling": True, "seeds": [0, 1, 2],
}
TOTAL_FITS = 3 * len(KEV_RECIPE["lr_grid"]) * len(KEV_RECIPE["seeds"])
HISTORY_FEATURES = ("budget_frac_left", "budget_index", "keeps_so_far", "trials_since_keep",
                    "recorded_gain_z", "memory_on", "invalid_so_far")
HISTORY_BASELINE_RULE = (
    "within task, standardize the seven pre-action table history features using the SFT roots only "
    "(population SD; constant/missing columns 0); k=min(20,n) nearest SFT rows by squared Euclidean distance, "
    "tie by proposal_id; predict (sum neighbor soft + 10*T)/(k+10) with T the SFT task prior, normalized; "
    "no current-edit, edit-class, candidate, forecast or held-out information"
)
ROLE_FILES = {"sft": "sft.jsonl", "early_stop": "early_stop.jsonl",
              "calibration": "calibration.jsonl", "heldout": "heldout.jsonl"}


class FoldInputError(ValueError):
    """Fail-closed refusal for folds, row identity, role leakage or baseline inputs."""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _finite(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(float(x))


def _soft(value, what: str) -> np.ndarray | None:
    if value is None:
        return None
    arr = np.asarray(value, dtype=float)
    if arr.shape != (12,) or not np.all(np.isfinite(arr)) or np.any(arr < 0.0):
        raise FoldInputError(f"{what}: soft target must be 12 finite nonnegative values")
    total = float(arr.sum())
    if abs(total - 1.0) > 1e-6:
        raise FoldInputError(f"{what}: soft target must sum to 1 within 1e-6")
    return arr / total


def load_folds(path: Path | str) -> tuple[dict, dict[str, int], dict[int, set[str]]]:
    path = Path(path)
    if not path.is_file() or sha256_file(path) != FOLDS_SHA256:
        raise FoldInputError(f"{path}: folds.json sha256 differs from compute/20261216-05 pin {FOLDS_SHA256}")
    doc = json.loads(path.read_text())
    if doc.get("schema") != "paperb_grouped_dev_audit/v1" or doc.get("fold_count") != 3:
        raise FoldInputError("unexpected folds schema or fold_count")
    fold_of, by_fold = {}, defaultdict(set)
    for item in doc.get("roots", []):
        root, task, fold = item.get("root_id"), item.get("task"), item.get("fold")
        if root in fold_of or task not in PRIMARY_TASKS or fold not in (0, 1, 2):
            raise FoldInputError("invalid or duplicate root in folds.json")
        fold_of[root] = fold
        by_fold[fold].add(root)
    if len(fold_of) != 72 or len(by_fold) != 3:
        raise FoldInputError("folds must contain 72 roots in three folds")
    task_of_root = {item["root_id"]: item["task"] for item in doc["roots"]}
    for task in PRIMARY_TASKS:
        roots = [r for r in fold_of if task_of_root[r] == task]
        if len(roots) != ROOTS_PER_TASK:
            raise FoldInputError(f"{task}: expected 9 roots, got {len(roots)}")
        for fold in (0, 1, 2):
            if sum(1 for r in roots if fold_of[r] == fold) != 3:
                raise FoldInputError(f"{task}: fold {fold} must hold exactly three roots")
    for fold in (0, 1, 2):
        if len(by_fold[fold]) != 24:
            raise FoldInputError(f"fold {fold}: expected 24 held-out roots")
        listed = set(next(f for f in doc.get("folds", []) if f.get("fold") == fold).get("roots", []))
        if listed != by_fold[fold]:
            raise FoldInputError(f"fold {fold}: folds[].roots differs from the root table")
    return doc, fold_of, by_fold


def inner_role_map(fit_roots_by_task: Mapping[str, Sequence[str]], fold: int) -> dict[str, str]:
    roles = {}
    for task in PRIMARY_TASKS:
        roots = sorted(fit_roots_by_task.get(task, ()),
                       key=lambda r: hashlib.sha256(f"paperb_kev_fold_inner/v1:{r}".encode()).hexdigest())
        if len(roots) != 6:
            raise FoldInputError(f"fold {fold}/{task}: expected six fit roots, got {len(roots)}")
        roles.update({r: "sft" for r in roots[:4]})
        roles[roots[4]] = "early_stop"
        roles[roots[5]] = "calibration"
    return roles


def role_plan(folds_doc: Mapping, fold_of: Mapping[str, int], by_fold: Mapping[int, set[str]]) -> dict:
    """Deterministic root roles for all folds, with counts stated per task and fold."""
    tasks_of = {item["root_id"]: item["task"] for item in folds_doc["roots"]}
    plans = {}
    for fold in (0, 1, 2):
        heldout = set(by_fold[fold])
        fit_by_task = defaultdict(list)
        for root, f in fold_of.items():
            if f != fold:
                fit_by_task[tasks_of[root]].append(root)
        if any(len(fit_by_task[t]) != 6 for t in PRIMARY_TASKS):
            raise FoldInputError(f"fold {fold}: fit roots are not six per task")
        inner = inner_role_map(fit_by_task, fold)
        role_for_root = {r: "heldout" for r in heldout} | inner
        if set(role_for_root) != set(fold_of):
            raise FoldInputError(f"fold {fold}: role map does not partition all 72 roots")
        counts = {}
        for task in PRIMARY_TASKS:
            counts[task] = dict(Counter(role_for_root[r] for r in fold_of if tasks_of[r] == task))
            if counts[task] != {"heldout": 3, **INNER_COUNTS}:
                raise FoldInputError(f"fold {fold}/{task}: wrong role counts {counts[task]}")
        plans[fold] = {
            "fold": fold, "heldout_roots": sorted(heldout),
            "sft_roots": sorted(r for r, v in inner.items() if v == "sft"),
            "early_stop_roots": sorted(r for r, v in inner.items() if v == "early_stop"),
            "calibration_roots": sorted(r for r, v in inner.items() if v == "calibration"),
            "role_for_root": role_for_root, "counts_by_task": counts,
            "total_counts": dict(Counter(role_for_root.values())),
        }
    return plans


def _validate_rows(rows: Sequence[Mapping]) -> list[dict]:
    out, seen = [], set()
    for raw in rows:
        if not isinstance(raw, Mapping):
            raise FoldInputError("each input row must be an object")
        pid, root, task = raw.get("proposal_id"), raw.get("root_id", raw.get("instance")), raw.get("task", raw.get("node"))
        if not isinstance(pid, str) or not pid or pid in seen:
            raise FoldInputError(f"invalid or duplicate proposal_id {pid!r}")
        seen.add(pid)
        if not isinstance(root, str) or not root or task not in PRIMARY_TASKS:
            raise FoldInputError(f"{pid}: valid root_id and one of the eight T0 tasks required")
        if raw.get("memory_mode") not in ("append_only_summary", "none"):
            raise FoldInputError(f"{pid}: unsupported memory_mode {raw.get('memory_mode')!r}")
        source = raw.get("source")
        if not isinstance(source, str) or not source:
            raise FoldInputError(f"{pid}: source label required")
        soft = _soft(raw.get("soft"), f"{pid} soft")
        feats = raw.get("features") or {}
        if not isinstance(feats, Mapping):
            raise FoldInputError(f"{pid}: features mapping required")
        hist = {k: (float(feats[k]) if _finite(feats.get(k)) else None) for k in HISTORY_FEATURES}
        item = {
            "proposal_id": pid, "root_id": root, "task": task, "source": source,
            "memory_mode": raw["memory_mode"], "soft": None if soft is None else [float(x) for x in soft],
            "noop": bool(raw.get("noop", False)), "duplicate": bool(raw.get("duplicate", False)),
            "features": dict(feats), "_history_features": hist, "prompt": raw.get("prompt"),
        }
        for extra in ("delta_hat", "sigma_node", "sigma_cmp", "audit_measured", "label_kind"):
            if extra in raw:
                item[extra] = raw[extra]
        out.append(item)
    return out


def _json_safe(value):
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, Mapping):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    return value


def _write_jsonl(path: Path, rows: Sequence[Mapping]) -> str:
    clean = [{k: v for k, v in r.items() if not str(k).startswith("_")} for r in rows]
    raw = "".join(json.dumps(_json_safe(r), sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
                  for r in clean).encode()
    path.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


def _history_predictions(sft_rows: Sequence[Mapping], heldout_rows: Sequence[Mapping],
                         task_priors: Mapping[str, np.ndarray]) -> dict[str, list[float]]:
    """History-only kNN baseline fitted on SFT roots only; no edit/current-edit feature."""
    by_task = defaultdict(list)
    for row in sft_rows:
        if row["soft"] is not None:
            by_task[row["task"]].append(row)
    preds = {}
    for task in sorted({r["task"] for r in heldout_rows}):
        train = by_task.get(task, [])
        if not train:
            raise FoldInputError(f"{task}: no SFT rows for history baseline")
        X = np.asarray([[np.nan if r["_history_features"][k] is None else r["_history_features"][k]
                         for k in HISTORY_FEATURES] for r in train], dtype=float)
        means = np.nanmean(X, axis=0)
        means = np.where(np.isnan(means), 0.0, means)
        sds = np.nanstd(X, axis=0)  # population SD
        sds = np.where(np.isnan(sds), 0.0, sds)
        Z = np.where(np.isnan(X), 0.0, (X - means) / np.where(sds == 0.0, 1.0, sds))
        Z = np.where(sds == 0.0, 0.0, Z)
        Y = np.asarray([r["soft"] for r in train], dtype=float)
        ids = [r["proposal_id"] for r in train]
        T = task_priors[task]
        for row in heldout_rows:
            if row["task"] != task or row["soft"] is None:
                continue
            q = np.asarray([0.0 if row["_history_features"][k] is None or sds[j] == 0.0
                            else (row["_history_features"][k] - means[j]) / sds[j]
                            for j, k in enumerate(HISTORY_FEATURES)], dtype=float)
            dist = ((Z - q) ** 2).sum(axis=1)
            order = sorted(range(len(train)), key=lambda j: (float(dist[j]), ids[j]))
            k = min(20, len(order))
            pred = (Y[order[:k]].sum(axis=0) + 10.0 * T) / (k + 10.0)
            preds[row["proposal_id"]] = [float(x) for x in pred / pred.sum()]
    return preds


def build_fold_inputs(rows: Sequence[Mapping], folds_doc: Mapping, fold_of: Mapping[str, int],
                      by_fold: Mapping[int, set[str]], out_dir: Path | str) -> dict:
    out_dir = Path(out_dir)
    if out_dir.exists() and any(out_dir.iterdir()):
        raise FoldInputError(f"{out_dir}: output directory exists and is not empty")
    clean = _validate_rows(rows)
    # every row's root must be one of the 72 fold roots; task must agree with folds.json
    task_of_root = {item["root_id"]: item["task"] for item in folds_doc["roots"]}
    for row in clean:
        if row["root_id"] not in task_of_root or task_of_root[row["root_id"]] != row["task"]:
            raise FoldInputError(f"{row['proposal_id']}: root/task not in the pinned folds")
    plans = role_plan(folds_doc, fold_of, by_fold)
    out_dir.mkdir(parents=True, exist_ok=True)
    configs = []
    for fold in (0, 1, 2):
        plan = plans[fold]
        role_for = plan["role_for_root"]
        folder = out_dir / f"fold-{fold}"
        folder.mkdir()
        buckets = {role: [] for role in ("sft", "early_stop", "calibration", "heldout")}
        for row in clean:
            role = role_for[row["root_id"]]
            buckets[role].append(dict(row))
        # leakage invariants before writing
        held = set(plan["heldout_roots"])
        fit_roots = set(plan["sft_roots"]) | set(plan["early_stop_roots"]) | set(plan["calibration_roots"])
        role_root_sets = {role: {r["root_id"] for r in buckets[role]} for role in buckets}
        if role_root_sets["heldout"] != held:
            raise FoldInputError(f"fold {fold}: held-out file roots differ from folds.json")
        if role_root_sets["heldout"] & fit_roots:
            raise FoldInputError(f"fold {fold}: held-out root leaked into fit files")
        if role_root_sets["sft"] != set(plan["sft_roots"]) or \
                role_root_sets["early_stop"] != set(plan["early_stop_roots"]) or \
                role_root_sets["calibration"] != set(plan["calibration_roots"]):
            raise FoldInputError(f"fold {fold}: inner role root sets differ from the root rule")
        if role_root_sets["sft"] & role_root_sets["early_stop"] or \
                role_root_sets["sft"] & role_root_sets["calibration"] or \
                role_root_sets["early_stop"] & role_root_sets["calibration"]:
            raise FoldInputError(f"fold {fold}: fitting roles overlap")
        # task priors from SFT rows only (all SFT soft rows, no early/cal/held-out)
        prior_sums = defaultdict(lambda: np.zeros(12))
        prior_counts = Counter()
        for row in buckets["sft"]:
            if row["soft"] is not None:
                prior_sums[row["task"]] += np.asarray(row["soft"], float)
                prior_counts[row["task"]] += 1
        task_priors = {}
        for task in PRIMARY_TASKS:
            if prior_counts[task] == 0:
                raise FoldInputError(f"fold {fold}/{task}: no SFT soft targets")
            v = prior_sums[task] / prior_counts[task]
            task_priors[task] = v / v.sum()
        prior_preds = {}
        for row in buckets["heldout"]:
            if row["soft"] is not None:
                prior_preds[row["proposal_id"]] = [float(x) for x in task_priors[row["task"]]]
        history_preds = _history_predictions(buckets["sft"], buckets["heldout"], task_priors)
        files = {}
        for role, name in ROLE_FILES.items():
            files[name] = _write_jsonl(folder / name, buckets[role])
        baselines = {
            "schema": "paperb_kev_fold_baselines/v1", "fold": fold,
            "training_prior": {"rule": "per-task mean soft target over SFT roots only; held-out rows never enter",
                               "task_priors": {t: [float(x) for x in task_priors[t]] for t in PRIMARY_TASKS},
                               "predictions": prior_preds, "prediction_rows": len(prior_preds)},
            "history_only": {"rule": HISTORY_BASELINE_RULE, "features": list(HISTORY_FEATURES),
                             "predictions": history_preds, "prediction_rows": len(history_preds),
                             "unavailable_no_soft": sorted(r["proposal_id"] for r in buckets["heldout"]
                                                           if r["soft"] is None)},
        }
        (folder / "baselines.json").write_text(json.dumps(baselines, indent=1, sort_keys=True) + "\n")
        files["baselines.json"] = sha256_file(folder / "baselines.json")
        manifest = {
            "schema": SCHEMA, "fold": fold, "folds_sha256": FOLDS_SHA256,
            "folds_rule": FOLDS_RULE, "inner_rule": INNER_RULE,
            "counts_by_task": plan["counts_by_task"], "total_counts": plan["total_counts"],
            "row_counts": {role: len(buckets[role]) for role in buckets},
            "soft_row_counts": {role: sum(1 for r in buckets[role] if r["soft"] is not None) for role in buckets},
            "roots": {role: sorted(role_root_sets[role]) for role in role_root_sets},
            "files_sha256": files, "kev_base": KEV_BASE, "kev_recipe": KEV_RECIPE,
            "leakage_checks": {"root_disjoint_roles": True, "heldout_only_in_heldout_file": True,
                               "baselines_sft_only": True, "no_edit_features_in_history_baseline": True},
            "n_fits_this_fold": len(KEV_RECIPE["lr_grid"]) * len(KEV_RECIPE["seeds"]),
        }
        (folder / "manifest.json").write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
        for lr in KEV_RECIPE["lr_grid"]:
            for seed in KEV_RECIPE["seeds"]:
                configs.append({"fold": fold, "lr": float(lr), "seed": int(seed),
                                "data_dir": f"fold-{fold}", "train_role": "sft",
                                "early_stop_role": "early_stop", "calibration_role": "calibration",
                                "cache_scoring_role": "heldout", "kev_base": KEV_BASE,
                                "kev_recipe": KEV_RECIPE})
    if len(configs) != TOTAL_FITS:
        raise FoldInputError(f"expected {TOTAL_FITS} fit configurations, got {len(configs)}")
    summary = {
        "schema": SCHEMA, "folds_sha256": FOLDS_SHA256, "kev_base": KEV_BASE,
        "kev_recipe": KEV_RECIPE, "inner_rule": INNER_RULE,
        "fold_plans": {str(f): {k: v for k, v in plans[f].items() if k != "role_for_root"} for f in plans},
        "fit_configurations": configs, "total_fits": len(configs),
        "baseline_definitions": {"training_prior": "task mean over SFT soft targets only",
                                 "history_only": HISTORY_BASELINE_RULE},
    }
    (out_dir / "fold_inputs_manifest.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--folds", required=True, type=Path)
    b.add_argument("--rows-jsonl", required=True, type=Path)
    b.add_argument("--out", required=True, type=Path)
    a = ap.parse_args(argv)
    try:
        doc, fold_of, by_fold = load_folds(a.folds)
        rows = [json.loads(line) for line in a.rows_jsonl.read_text().splitlines() if line.strip()]
        res = build_fold_inputs(rows, doc, fold_of, by_fold, a.out)
    except (FoldInputError, OSError, ValueError, KeyError) as exc:
        print(f"STOP: {exc}")
        return 2
    print(json.dumps({"total_fits": res["total_fits"], "folds_sha256": res["folds_sha256"],
                      "fold_plans": res["fold_plans"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
