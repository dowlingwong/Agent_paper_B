"""Synthetic tests for the Kev fold-fit selector loader (local/20261216-15 A)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from r1.c3 import kev_fold_selector as K
from r1.c3 import selector_ranking as SR
from r1.c3.train import metrics

ONE_HOT_10 = [0.0] * 12
ONE_HOT_10[10] = 1.0
ONE_HOT_1 = [0.0] * 12
ONE_HOT_1[1] = 1.0
TASKS = ("digits_mlp", "openml_breast_w")
LRS = (1e-5, 3e-5)
SEEDS = (0, 1)


def _row(fold, task, j, *, delta_label=1.0, audit_measured=True):
    root = f"{task}__s{fold}{j}"
    return {
        "proposal_id": f"{root}:t{j:03d}", "root_id": root, "task": task, "fold": fold,
        "sigma_node": 1.0, "sigma_cmp": 1.0, "delta_hat": 0.5,
        "soft": list(ONE_HOT_10), "noop": False, "duplicate": False,
        "audit_measured": audit_measured,
        **({"delta_label": delta_label} if delta_label is not None else {}),
    }


def _write_json(path: Path, obj) -> str:
    path.write_text(json.dumps(obj, indent=1, sort_keys=True) + "\n")
    return K.sha256_file(path)


def _write_jsonl(path: Path, rows) -> str:
    path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    return K.sha256_file(path)


def _pred_metrics(rows, preds):
    soft = [r for r in rows if r.get("soft") is not None]
    Y = np.asarray([r["soft"] for r in soft], float)
    R = np.asarray([preds[r["proposal_id"]][0] for r in soft], float)
    C = np.asarray([preds[r["proposal_id"]][1] for r in soft], float)
    per_raw, per_cal = {}, {}
    for task in sorted({r["task"] for r in soft}):
        idx = [i for i, r in enumerate(soft) if r["task"] == task]
        per_raw[task] = float(metrics.mean_rps(R[idx], Y[idx]))
        per_cal[task] = float(metrics.mean_rps(C[idx], Y[idx]))
    return {
        "n_rows": len(rows), "n_soft_rows": len(soft), "n_unavailable_no_soft": len(rows) - len(soft),
        "mean_rps_raw": float(metrics.mean_rps(R, Y)), "mean_rps_calibrated": float(metrics.mean_rps(C, Y)),
        "per_task_rps_raw": per_raw, "per_task_rps_calibrated": per_cal,
    }


def _build(tmp_path: Path, *, lrs=LRS, seeds=SEEDS, rows_override=None,
           pred_fn=None, mutate=None):
    root = tmp_path / "fold_inputs"
    root.mkdir()
    configs = [{"fold": f, "lr": lr, "seed": s} for f in (0, 1, 2) for lr in lrs for s in seeds]
    manifest = {"schema": K.FOLD_SCHEMA, "total_fits": len(configs), "fit_configurations": configs}
    _write_json(root / "fold_inputs_manifest.json", manifest)
    manifest_sha = K.sha256_file(root / "fold_inputs_manifest.json")
    heldout = {}
    fold_sha = {}
    fold_hashes = {}
    for fold in (0, 1, 2):
        fd = root / f"fold-{fold}"
        fd.mkdir()
        rows = rows_override(fold) if rows_override else [
            _row(fold, task, j) for task in TASKS for j in (0, 1)
        ]
        heldout[fold] = rows
        hsha = _write_jsonl(fd / "heldout.jsonl", rows)
        prior_preds = {r["proposal_id"]: list(ONE_HOT_1) for r in rows if r.get("soft") is not None}
        hist_preds = {r["proposal_id"]: list(ONE_HOT_1) for r in rows if r.get("soft") is not None}
        baselines = {
            "schema": K.BASELINE_SCHEMA, "fold": fold,
            "training_prior": {"rule": "task mean over SFT soft targets only", "predictions": prior_preds},
            "history_only": {"rule": "kNN on SFT history features", "predictions": hist_preds},
        }
        bsha = _write_json(fd / "baselines.json", baselines)
        roots = {
            "heldout": sorted({r["root_id"] for r in rows}),
            "sft": [f"{t}__fit{fold}" for t in TASKS],
            "early_stop": [f"{t}__es{fold}" for t in TASKS],
            "calibration": [f"{t}__cal{fold}" for t in TASKS],
        }
        fm = {"schema": K.FOLD_SCHEMA, "fold": fold, "roots": roots,
              "files_sha256": {"heldout.jsonl": hsha, "baselines.json": bsha}}
        fm_sha = _write_json(fd / "manifest.json", fm)
        fold_sha[fold] = fm_sha
        fold_hashes[fold] = {"heldout.jsonl": hsha, "baselines.json": bsha}
    fit_dirs = []
    for cfg in configs:
        fold, lr, seed = cfg["fold"], float(cfg["lr"]), cfg["seed"]
        fit_dir = tmp_path / f"fit-f{fold}-lr{lr}-s{seed}"
        fit_dir.mkdir()
        preds = {}
        recs = []
        for r in heldout[fold]:
            if pred_fn is not None:
                p = pred_fn(fold, lr, seed, r)
            else:
                p = list(ONE_HOT_10) if lr == 3e-5 else list(ONE_HOT_1)
            preds[r["proposal_id"]] = (list(p), list(p))
            recs.append({"proposal_id": r["proposal_id"], "root_id": r["root_id"], "task": r["task"],
                         "fold": fold, "lr": lr, "seed": seed, "has_soft": r.get("soft") is not None,
                         "probabilities": p, "probabilities_raw": p, "temperature": 1.0})
        psha = _write_jsonl(fit_dir / "heldout_predictions.jsonl", recs)
        report = {
            "schema": K.FIT_SCHEMA, "fold": fold, "lr": lr, "seed": seed,
            "inputs": {"manifest_sha256": manifest_sha, "fold_manifest_sha256": fold_sha[fold],
                       "role_files_sha256": fold_hashes[fold]},
            "heldout": _pred_metrics(heldout[fold], preds),
            "calibration": {"temperature": 1.0},
        }
        if mutate is not None:
            mutate(fit_dir, report, recs, psha, fold, lr, seed)
        _write_json(fit_dir / "fit_report.json", report)
        fit_dirs.append(fit_dir)
    return root, fit_dirs


def test_loader_builds_complete_grid_with_baselines_and_selects_matching_setting(tmp_path):
    root, fit_dirs = _build(tmp_path)
    out = K.rank_from_fold_fits(root, fit_dirs, bootstrap_draws=30)
    assert out["loader"]["fit_count"] == 12
    assert out["loader"]["heldout_rows"] == 12
    assert out["loader"]["heldout_roots"] == 12
    assert out["loader"]["audited_increment_rows"] == 12
    assert out["selected"]["Kev-Pred"] == "lr=3e-05"
    assert out["selected"]["Kev-Decision"] == "lr=3e-05"
    assert out["selected"]["same_setting"] is True
    ranking = out["ranking"]
    assert ranking["overall"]["common_support"]["rows"] == 12
    assert set(ranking["overall"]["scores"]["lr=3e-05"]["Kev-Pred"]["skill"]) == {"training_prior", "history_only"}
    assert ranking["overall"]["scores"]["lr=3e-05"]["Kev-Pred"]["mean_rps"] == pytest.approx(0.0)
    assert ranking["overall"]["scores"]["lr=1e-05"]["Kev-Pred"]["mean_rps"] > 0.0
    assert out["loader"]["fold_files_sha256"]["0"]["heldout.jsonl"] == out["loader"]["fold_files_sha256"]["0"]["heldout.jsonl"]


def test_lucky_single_seed_is_averaged_not_selected(tmp_path):
    def pred_fn(fold, lr, seed, row):
        if lr == 1e-5:
            return list(ONE_HOT_10) if seed == 0 else list(ONE_HOT_1)
        return list(ONE_HOT_10)

    root, fit_dirs = _build(tmp_path, pred_fn=pred_fn)
    out = K.rank_from_fold_fits(root, fit_dirs, bootstrap_draws=20)
    assert out["selected"]["Kev-Pred"] == "lr=3e-05"
    assert out["ranking"]["overall"]["ranks"]["Kev-Pred"]["winner"] == "lr=3e-05"


def test_missing_fit_is_refused(tmp_path):
    root, fit_dirs = _build(tmp_path)
    with pytest.raises(K.SelectorLoadError, match="missing fit"):
        K.load_selector_inputs(root, fit_dirs[:-1])


def test_digest_mismatch_with_fit_report_is_refused(tmp_path):
    def mutate(fit_dir, report, recs, psha, fold, lr, seed):
        report["inputs"]["fold_manifest_sha256"] = "0" * 64

    root, fit_dirs = _build(tmp_path, mutate=mutate)
    with pytest.raises(K.SelectorLoadError, match="fold_manifest_sha256"):
        K.load_selector_inputs(root, fit_dirs)


def test_tampered_predictions_differing_from_fit_report_metrics_refused(tmp_path):
    root, fit_dirs = _build(tmp_path)
    target = next(d for d in fit_dirs if "lr3e-05" in d.name)
    pred_path = target / "heldout_predictions.jsonl"
    recs = [json.loads(line) for line in pred_path.read_text().splitlines()]
    recs[0]["probabilities"] = list(ONE_HOT_1)
    recs[0]["probabilities_raw"] = list(ONE_HOT_1)
    _write_jsonl(pred_path, recs)
    with pytest.raises(K.SelectorLoadError, match="heldout check"):
        K.load_selector_inputs(root, fit_dirs)


def test_prediction_digest_field_in_fit_report_is_checked(tmp_path):
    def mutate(fit_dir, report, recs, psha, fold, lr, seed):
        report["heldout"]["predictions_sha256"] = "f" * 64

    root, fit_dirs = _build(tmp_path, mutate=mutate)
    with pytest.raises(K.SelectorLoadError, match="predictions_sha256"):
        K.load_selector_inputs(root, fit_dirs)


def test_heldout_root_in_another_role_is_refused(tmp_path):
    root, fit_dirs = _build(tmp_path)
    fd = root / "fold-0"
    fm = json.loads((fd / "manifest.json").read_text())
    fm["roots"]["sft"].append(fm["roots"]["heldout"][0])
    _write_json(fd / "manifest.json", fm)
    with pytest.raises(K.SelectorLoadError, match="occurs in another role"):
        K.load_selector_inputs(root, fit_dirs)


def test_duplicated_prediction_row_is_refused(tmp_path):
    root, fit_dirs = _build(tmp_path)
    pred_path = fit_dirs[0] / "heldout_predictions.jsonl"
    lines = pred_path.read_text().splitlines()
    pred_path.write_text("\n".join(lines + [lines[0]]) + "\n")
    with pytest.raises(K.SelectorLoadError, match="duplicate proposal_id"):
        K.load_selector_inputs(root, fit_dirs)


def test_duplicated_heldout_row_is_refused(tmp_path):
    def rows_override(fold):
        rows = [_row(fold, task, j) for task in TASKS for j in (0, 1)]
        if fold == 0:
            rows.append(dict(rows[0]))
        return rows

    root, fit_dirs = _build(tmp_path, rows_override=rows_override)
    with pytest.raises(K.SelectorLoadError, match="duplicate proposal_id"):
        K.load_selector_inputs(root, fit_dirs)


def test_missing_audited_increment_is_coverage_not_zero_imputed(tmp_path):
    def rows_override(fold):
        return [_row(fold, task, j, delta_label=None, audit_measured=True) for task in TASKS for j in (0, 1)]

    root, fit_dirs = _build(tmp_path, rows_override=rows_override)
    out = K.rank_from_fold_fits(root, fit_dirs, bootstrap_draws=10)
    assert out["loader"]["audited_increment_rows"] == 0
    assert out["loader"]["raw_audit_measured_rows"] == 12
    common = out["ranking"]["overall"]["common_support"]
    assert common["rows"] == 0
    assert common["excluded"].get("missing_audited_increment") == 12
    assert out["ranking"]["overall"]["winners"]["Kev-Decision"] is None
