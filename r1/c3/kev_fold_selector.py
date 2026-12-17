"""§4F selector inputs from the 27 Kev folded fits and the fold rows (local/20261216-15 A).

Tier 1 development analysis loader (fail-closed).  It joins the frozen fold
inputs of compute/20261216-12 (``fold_inputs_manifest.json`` / ``fold-*/``)
with the per-fit reports and ``heldout_predictions.jsonl`` files, checks every
digest recorded in the fit report against the fold inputs, refuses a missing
fit, a held-out root placed in another role of its fold, and duplicated rows,
and hands the common row set to ``selector_ranking.rank_candidates``.  The
training prior and history-only forecasts from each fold's ``baselines.json``
are passed as skill baselines (they were fitted on that fold's SFT roots only).
No model, training step or network call is performed here.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Mapping, Sequence

import numpy as np

from r1.c3 import kev_fold_increments as FI
from r1.c3 import selector_ranking as SR
from r1.c3.labels import N_BINS
from r1.c3.train import metrics

SCHEMA = "paperb_kev_fold_selector_inputs/v1"
FOLD_SCHEMA = "paperb_kev_fold_inputs/v1"
FIT_SCHEMA = "paperb_kev_fold_fit/v1"
BASELINE_SCHEMA = "paperb_kev_fold_baselines/v1"
ROLES = ("sft", "early_stop", "calibration", "heldout")


class SelectorLoadError(ValueError):
    """Fail-closed refusal for a missing/inconsistent fold fit or fold row."""


def sha256_file(path: Path | str) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _finite(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(float(x))


def _read_json(path: Path) -> dict:
    try:
        doc = json.loads(Path(path).read_text())
    except Exception as exc:
        raise SelectorLoadError(f"{path}: cannot read JSON ({exc})") from exc
    if not isinstance(doc, dict):
        raise SelectorLoadError(f"{path}: JSON object required")
    return doc


def _read_jsonl(path: Path) -> list[dict]:
    rows = []
    for lineno, line in enumerate(Path(path).read_text().splitlines(), 1):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except Exception as exc:
            raise SelectorLoadError(f"{path}:{lineno}: invalid JSON ({exc})") from exc
        if not isinstance(obj, dict):
            raise SelectorLoadError(f"{path}:{lineno}: JSON object required")
        rows.append(obj)
    return rows


def _dist12(value, what: str) -> list[float]:
    if not isinstance(value, (list, tuple)) or len(value) != N_BINS:
        raise SelectorLoadError(f"{what}: 12-bin distribution required")
    if not all(_finite(x) for x in value) or any(float(x) < 0 for x in value):
        raise SelectorLoadError(f"{what}: 12 finite nonnegative probabilities required")
    arr = np.asarray(value, float)
    total = float(arr.sum())
    if not math.isclose(total, 1.0, abs_tol=1e-6, rel_tol=0.0):
        raise SelectorLoadError(f"{what}: probabilities must sum to 1 within 1e-6, got {total!r}")
    if not math.isclose(total, 1.0, abs_tol=1e-12, rel_tol=0.0):
        arr = arr / total
    return [float(x) for x in arr]


def _setting_key(lr: float) -> str:
    return f"lr={float(lr):g}"


def _check_fit_report(report: dict, *, fold: int, lr: float, seed: int,
                      fold_manifest_sha: str, manifest_sha: str,
                      role_hashes: Mapping[str, str], fold_dir: Path) -> None:
    if report.get("schema") != FIT_SCHEMA:
        raise SelectorLoadError(f"fit report schema differs: {report.get('schema')!r}")
    if report.get("fold") != fold or not _finite(report.get("lr")) or int(report.get("seed")) != seed:
        raise SelectorLoadError(
            f"fit report key (fold={report.get('fold')!r}, lr={report.get('lr')!r}, "
            f"seed={report.get('seed')!r}) differs from expected ({fold}, {lr}, {seed})")
    if not math.isclose(float(report.get("lr")), float(lr), rel_tol=1e-12, abs_tol=0.0):
        raise SelectorLoadError(f"fit report lr {report.get('lr')!r} differs from fit directory key {lr!r}")
    inputs = report.get("inputs")
    if not isinstance(inputs, dict):
        raise SelectorLoadError("fit report lacks inputs digests")
    if inputs.get("manifest_sha256") != manifest_sha:
        raise SelectorLoadError(
            f"fit report inputs.manifest_sha256 {inputs.get('manifest_sha256')!r} differs from fold inputs manifest {manifest_sha}")
    if inputs.get("fold_manifest_sha256") != fold_manifest_sha:
        raise SelectorLoadError(
            f"fit report inputs.fold_manifest_sha256 {inputs.get('fold_manifest_sha256')!r} differs from fold manifest {fold_manifest_sha}")
    role = inputs.get("role_files_sha256")
    if not isinstance(role, dict) or "heldout.jsonl" not in role:
        raise SelectorLoadError("fit report lacks inputs.role_files_sha256['heldout.jsonl']")
    for name, want in role.items():
        if name not in role_hashes:
            raise SelectorLoadError(f"fit report binds unknown role file {name!r}")
        if role_hashes[name] != want:
            raise SelectorLoadError(
                f"fit report role file digest for {name} ({want!r}) differs from {role_hashes[name]}")


def _verify_fold_dir(fold_dir: Path, fold: int) -> tuple[dict, str, dict[str, str], list[dict], dict]:
    manifest_path = fold_dir / "manifest.json"
    if not manifest_path.is_file():
        raise SelectorLoadError(f"{manifest_path}: missing fold manifest")
    fm = _read_json(manifest_path)
    if fm.get("schema") != FOLD_SCHEMA or fm.get("fold") != fold:
        raise SelectorLoadError(f"{manifest_path}: unexpected fold manifest schema/fold")
    files = fm.get("files_sha256")
    if not isinstance(files, dict) or "heldout.jsonl" not in files or "baselines.json" not in files:
        raise SelectorLoadError(f"{manifest_path}: files_sha256 must include heldout.jsonl and baselines.json")
    actual_hashes = {}
    for name, want in files.items():
        path = fold_dir / name
        if not path.is_file():
            raise SelectorLoadError(f"{path}: file listed in fold manifest is missing")
        got = sha256_file(path)
        if got != want:
            raise SelectorLoadError(f"{path}: sha256 {got} differs from fold manifest {want}")
        actual_hashes[name] = got
    roots = fm.get("roots")
    if not isinstance(roots, dict) or set(roots) != set(ROLES):
        raise SelectorLoadError(f"{manifest_path}: roots must name all four roles")
    seen_roots: dict[str, str] = {}
    for role in ROLES:
        vals = roots[role]
        if not isinstance(vals, list) or any(not isinstance(x, str) or not x for x in vals):
            raise SelectorLoadError(f"{manifest_path}: roots.{role} must be a list of root ids")
        if len(set(vals)) != len(vals):
            raise SelectorLoadError(f"{manifest_path}: duplicate root in roots.{role}")
        for root in vals:
            if root in seen_roots:
                raise SelectorLoadError(
                    f"{manifest_path}: held-out/role root {root!r} occurs in another role "
                    f"({seen_roots[root]} and {role})")
            seen_roots[root] = role
    heldout_rows = _read_jsonl(fold_dir / "heldout.jsonl")
    if not heldout_rows:
        raise SelectorLoadError(f"{fold_dir / 'heldout.jsonl'}: no rows")
    seen_pids = set()
    for raw in heldout_rows:
        pid = raw.get("proposal_id")
        if not isinstance(pid, str) or not pid or pid in seen_pids:
            raise SelectorLoadError(f"{fold_dir / 'heldout.jsonl'}: invalid or duplicate proposal_id {pid!r}")
        seen_pids.add(pid)
        root = raw.get("root_id")
        if not isinstance(root, str) or root not in set(roots["heldout"]):
            raise SelectorLoadError(f"{pid}: root_id {root!r} is not in the held-out roots of fold {fold}")
    if {r.get("root_id") for r in heldout_rows} != set(roots["heldout"]):
        raise SelectorLoadError(f"{fold_dir / 'heldout.jsonl'}: held-out roots differ from fold manifest")
    baselines = _read_json(fold_dir / "baselines.json")
    if baselines.get("schema") != BASELINE_SCHEMA or baselines.get("fold") != fold:
        raise SelectorLoadError(f"{fold_dir / 'baselines.json'}: unexpected schema/fold")
    return fm, sha256_file(manifest_path), actual_hashes, heldout_rows, baselines


def _validate_heldout_row(raw: dict, fold: int, fold_manifest: dict) -> dict | None:
    pid = raw["proposal_id"]
    root, task = raw.get("root_id"), raw.get("task")
    if not isinstance(task, str) or not task:
        raise SelectorLoadError(f"{pid}: task required")
    if raw.get("fold", fold) != fold:
        raise SelectorLoadError(f"{pid}: row fold {raw.get('fold')!r} differs from fold {fold}")
    sig, cmp_sig = raw.get("sigma_node"), raw.get("sigma_cmp")
    dh = raw.get("delta_hat")
    soft = raw.get("soft")
    numeric_ok = (_finite(sig) and float(sig) > 0 and _finite(cmp_sig) and float(cmp_sig) > 0
                  and _finite(dh))
    if not numeric_ok:
        # Rows without a soft label cannot enter either selector score.  They are
        # kept in the fold files but omitted from the ranker rows when the optional
        # scoring fields are absent (reported as coverage, never imputed).
        if soft is None and not bool(raw.get("noop", False) or raw.get("duplicate", False)):
            return None
        raise SelectorLoadError(f"{pid}: positive finite sigma_node/sigma_cmp and finite delta_hat required for selector ranking")
    if soft is not None:
        soft = _dist12(soft, f"{pid} soft")
    delta_label = raw.get("delta_label")
    if delta_label is not None:
        if not _finite(delta_label):
            raise SelectorLoadError(f"{pid}: delta_label must be finite when given")
        delta_label = float(delta_label)
    audit_measured = bool(raw.get("audit_measured", False) and delta_label is not None)
    return {
        "proposal_id": pid, "root_id": root, "task": task, "fold": fold,
        "sigma_node": float(sig), "sigma_cmp": float(cmp_sig), "delta_hat": float(dh),
        "soft": soft, "noop": bool(raw.get("noop", False)),
        "duplicate": bool(raw.get("duplicate", False)),
        "audit_measured": audit_measured,
        "delta_label": delta_label if audit_measured else None,
        "raw_audit_measured": bool(raw.get("audit_measured", False)),
    }


def _verify_heldout_metrics(predictions: list[dict], heldout_rows: list[dict], report: dict) -> None:
    held = report.get("heldout")
    if not isinstance(held, dict):
        raise SelectorLoadError("fit report lacks heldout verification block")
    soft_by_pid = {r["proposal_id"]: r["soft"] for r in heldout_rows}
    raw = []
    cal = []
    ys = []
    tasks = []
    for rec in predictions:
        pid = rec["proposal_id"]
        y = soft_by_pid.get(pid)
        if y is None:
            continue
        ys.append(y)
        raw.append(rec.get("probabilities_raw", rec["probabilities"]))
        cal.append(rec["probabilities"])
        tasks.append(rec.get("task"))
    # The fit built soft targets at float32 (kev_fold_fit.build_rows:
    # torch.tensor(r["soft"], dtype=torch.float32)); take the stored target
    # vectors at float32 here too.  Ranking keeps its own targets.
    Y = np.asarray(ys, dtype=np.float32).astype(float)
    R = np.asarray(raw, float)
    C = np.asarray(cal, float)
    checks = {
        "n_rows": (len(predictions), int(held.get("n_rows", -1))),
        "n_soft_rows": (len(ys), int(held.get("n_soft_rows", -1))),
        "n_unavailable_no_soft": (len(predictions) - len(ys), int(held.get("n_unavailable_no_soft", -1))),
    }
    if len(ys):
        checks["mean_rps_raw"] = (float(metrics.mean_rps(R, Y)), held.get("mean_rps_raw"))
        checks["mean_rps_calibrated"] = (float(metrics.mean_rps(C, Y)), held.get("mean_rps_calibrated"))
        for label, key in (("mean_rps_raw", "per_task_rps_raw"),
                           ("mean_rps_calibrated", "per_task_rps_calibrated")):
            want = held.get(key)
            if isinstance(want, dict):
                for task in sorted(set(tasks)):
                    idx = [i for i, t in enumerate(tasks) if t == task]
                    if task not in want:
                        raise SelectorLoadError(f"fit report heldout.{key} lacks task {task!r}")
                    arr = R if label == "mean_rps_raw" else C
                    got = float(metrics.mean_rps(arr[idx], Y[idx]))
                    checks[f"{key}.{task}"] = (got, want[task])
    for name, (got, want) in checks.items():
        if want is None or not _finite(want):
            raise SelectorLoadError(f"fit report heldout check {name} has no finite value")
        if not math.isclose(float(got), float(want), rel_tol=1e-8, abs_tol=1e-12):
            raise SelectorLoadError(
                f"fit report heldout check {name} differs from heldout predictions: {got!r} != {want!r}")


def load_selector_inputs(fold_inputs: Path | str, fit_dirs: Sequence[Path | str], *,
                         expected_fold_inputs_sha256: str | None = None,
                         increments_dir: Path | str | None = None,
                         expected_increments_sha256: str | None = None,
                         expected_increments_manifest_sha256: str | None = None) -> dict:
    """Validate fold inputs and all expected fits, then build ranker inputs."""
    root = Path(fold_inputs)
    manifest_path = root / "fold_inputs_manifest.json"
    if not manifest_path.is_file():
        raise SelectorLoadError(f"{manifest_path}: missing fold inputs manifest")
    manifest_sha = sha256_file(manifest_path)
    if expected_fold_inputs_sha256 is not None and manifest_sha != expected_fold_inputs_sha256:
        raise SelectorLoadError(
            f"{manifest_path}: sha256 {manifest_sha} differs from expected {expected_fold_inputs_sha256}")
    manifest = _read_json(manifest_path)
    if manifest.get("schema") != FOLD_SCHEMA:
        raise SelectorLoadError(f"{manifest_path}: unexpected schema {manifest.get('schema')!r}")
    configs = manifest.get("fit_configurations")
    if not isinstance(configs, list) or len(configs) != int(manifest.get("total_fits", -1)) or not configs:
        raise SelectorLoadError(f"{manifest_path}: invalid fit_configurations/total_fits")
    expected: dict[tuple[int, float, int], dict] = {}
    for cfg in configs:
        fold, lr, seed = cfg.get("fold"), cfg.get("lr"), cfg.get("seed")
        if not isinstance(fold, int) or isinstance(fold, bool) or not _finite(lr) or not isinstance(seed, int) or isinstance(seed, bool):
            raise SelectorLoadError(f"{manifest_path}: invalid fit configuration {cfg!r}")
        key = (fold, float(lr), seed)
        if key in expected:
            raise SelectorLoadError(f"{manifest_path}: duplicate fit configuration {key}")
        expected[key] = cfg
    folds = sorted({k[0] for k in expected})
    if folds != [0, 1, 2]:
        raise SelectorLoadError(f"{manifest_path}: selector ranking expects folds 0,1,2, got {folds}")
    lrs = sorted({k[1] for k in expected})
    seeds = sorted({k[2] for k in expected})
    for lr in lrs:
        for seed in seeds:
            for fold in folds:
                if (fold, lr, seed) not in expected:
                    raise SelectorLoadError(f"{manifest_path}: incomplete grid missing fold={fold} lr={lr} seed={seed}")
        if lr <= 0:
            raise SelectorLoadError(f"{manifest_path}: lr must be positive, got {lr}")

    fold_docs: dict[int, dict] = {}
    fold_sha: dict[int, str] = {}
    fold_hashes: dict[int, dict[str, str]] = {}
    heldout_rows: dict[int, list[dict]] = {}
    baselines_docs: dict[int, dict] = {}
    heldout_pids: set[str] = set()
    for fold in folds:
        fold_dir = root / f"fold-{fold}"
        fm, fm_sha, hashes, rows, baselines = _verify_fold_dir(fold_dir, fold)
        for raw in rows:
            if raw["proposal_id"] in heldout_pids:
                raise SelectorLoadError(f"{raw['proposal_id']}: duplicated held-out row across folds")
            heldout_pids.add(raw["proposal_id"])
        fold_docs[fold], fold_sha[fold], fold_hashes[fold] = fm, fm_sha, hashes
        heldout_rows[fold], baselines_docs[fold] = rows, baselines
    if len(heldout_pids) == 0:
        raise SelectorLoadError("no held-out rows across folds")

    # Root fold uniqueness across the fold manifests
    root_fold: dict[str, int] = {}
    for fold in folds:
        for root_id in fold_docs[fold]["roots"]["heldout"]:
            if root_id in root_fold:
                raise SelectorLoadError(f"held-out root {root_id!r} occurs in folds {root_fold[root_id]} and {fold}")
            root_fold[root_id] = fold

    increments_meta = None
    if increments_dir is not None:
        expected_roots: dict[str, str] = {}
        for fold in folds:
            for raw in heldout_rows[fold]:
                root_id, task = raw.get("root_id"), raw.get("task")
                if not isinstance(root_id, str) or not isinstance(task, str) or not root_id or not task:
                    raise SelectorLoadError(f"fold {fold}: held-out row lacks root_id/task")
                if root_id in expected_roots and expected_roots[root_id] != task:
                    raise SelectorLoadError(f"root {root_id!r} carries conflicting tasks")
                expected_roots[root_id] = task
        try:
            increments = FI.load_increments(
                increments_dir, expected_sha256=expected_increments_sha256,
                expected_manifest_sha256=expected_increments_manifest_sha256,
                expected_roots=expected_roots, expected_fold_bundle_sha256=manifest_sha)
            union_pids = {r["proposal_id"] for fold in folds for r in heldout_rows[fold]}
            extra = sorted(set(increments["by_pid"]) - union_pids)
            if extra:
                raise FI.IncrementError(
                    f"increments sidecar has rows outside the fold bundle: {extra[:3]}")
            for fold in folds:
                heldout_rows[fold], _matched = FI.overlay_fold_rows(
                    heldout_rows[fold], increments, require_all_known=False)
        except FI.IncrementError as exc:
            raise SelectorLoadError(str(exc)) from exc
        increments_meta = {
            "increments_path": increments["path"],
            "increments_manifest_path": increments["manifest_path"],
            "increments_manifest_sha256": increments["manifest_sha256"],
            "increments_rows_sha256": increments["rows_sha256"],
            "sidecar_rows": len(increments["rows"]),
            "fold_bundle_sha256": increments["manifest"].get("fold_bundle_sha256"),
            "counts": increments["manifest"].get("counts"),
        }

    meta_rows: dict[tuple[int, float, int], dict] = {}
    present: dict[tuple[int, float, int], Path] = {}
    for raw_dir in fit_dirs:
        fit_dir = Path(raw_dir)
        report_path = fit_dir / "fit_report.json"
        pred_path = fit_dir / "heldout_predictions.jsonl"
        if not report_path.is_file() or not pred_path.is_file():
            raise SelectorLoadError(f"{fit_dir}: fit_report.json and heldout_predictions.jsonl required")
        report = _read_json(report_path)
        try:
            fold = int(report["fold"])
            lr = float(report["lr"])
            seed = int(report["seed"])
        except Exception as exc:
            raise SelectorLoadError(f"{report_path}: invalid fold/lr/seed ({exc})") from exc
        key = (fold, lr, seed)
        if key not in expected:
            raise SelectorLoadError(f"{fit_dir}: fit key {key} is not in the expected fold grid")
        if key in present:
            raise SelectorLoadError(f"duplicate fit for {key}: {present[key]} and {fit_dir}")
        present[key] = fit_dir
        _check_fit_report(report, fold=fold, lr=lr, seed=seed,
                          fold_manifest_sha=fold_sha[fold], manifest_sha=manifest_sha,
                          role_hashes=fold_hashes[fold], fold_dir=root / f"fold-{fold}")
        pred_sha = sha256_file(pred_path)
        for container in (report, report.get("heldout") if isinstance(report.get("heldout"), dict) else {}):
            if isinstance(container, dict):
                for dkey in ("heldout_predictions_sha256", "predictions_sha256"):
                    want = container.get(dkey)
                    if want is not None and want != pred_sha:
                        raise SelectorLoadError(
                            f"{pred_path}: sha256 {pred_sha} differs from fit report {dkey} {want}")
        predictions = _read_jsonl(pred_path)
        by_pid: dict[str, dict] = {}
        stored_for_check: list[dict] = []
        for rec in predictions:
            pid = rec.get("proposal_id")
            if not isinstance(pid, str) or not pid or pid in by_pid:
                raise SelectorLoadError(f"{pred_path}: invalid or duplicate proposal_id {pid!r}")
            by_pid[pid] = rec
        held_by_pid = {r["proposal_id"]: r for r in heldout_rows[fold]}
        if set(by_pid) != set(held_by_pid):
            missing = sorted(set(held_by_pid) - set(by_pid))[:3]
            extra = sorted(set(by_pid) - set(held_by_pid))[:3]
            raise SelectorLoadError(f"{pred_path}: prediction IDs differ from fold held-out rows (missing {missing}, extra {extra})")
        if len(predictions) != len(by_pid):
            raise SelectorLoadError(f"{pred_path}: duplicated prediction rows")
        for pid, rec in by_pid.items():
            row = held_by_pid[pid]
            if rec.get("fold") != fold or rec.get("seed") != seed or not _finite(rec.get("lr")) or \
                    not math.isclose(float(rec["lr"]), lr, rel_tol=1e-12, abs_tol=0.0):
                raise SelectorLoadError(f"{pred_path}: {pid}: row fold/lr/seed differs from fit key {key}")
            if rec.get("root_id") != row.get("root_id") or rec.get("task") != row.get("task"):
                raise SelectorLoadError(f"{pred_path}: {pid}: root/task differs from held-out row")
            root_id = rec.get("root_id")
            for other in ("sft", "early_stop", "calibration"):
                if root_id in set(fold_docs[fold]["roots"][other]):
                    raise SelectorLoadError(
                        f"{pred_path}: {pid}: held-out root {root_id!r} occurs in role {other} of fold {fold}")
            raw_probabilities = rec.get("probabilities")
            normalized = _dist12(raw_probabilities, f"{pred_path}:{pid} probabilities")
            stored_rec = {"proposal_id": pid, "task": rec.get("task"),
                          "probabilities": list(raw_probabilities)}
            if "probabilities_raw" in rec:
                raw_raw = rec["probabilities_raw"]
                normalized_raw = _dist12(raw_raw, f"{pred_path}:{pid} probabilities_raw")
                stored_rec["probabilities_raw"] = list(raw_raw)
                rec["probabilities_raw"] = normalized_raw
            rec["probabilities"] = normalized
            stored_for_check.append(stored_rec)
            if "temperature" in rec and not (_finite(rec["temperature"]) and float(rec["temperature"]) > 0):
                raise SelectorLoadError(f"{pred_path}: {pid}: invalid temperature")
        # Recompute the report's held-out metrics from the numbers exactly as stored
        # (before _dist12 renormalises for ranking), as the fit computed them.
        _verify_heldout_metrics(stored_for_check, heldout_rows[fold], report)
        meta_rows[key] = {"dir": str(fit_dir), "report_sha256": sha256_file(report_path),
                          "predictions_sha256": pred_sha}

    missing = sorted(set(expected) - set(present))
    if missing:
        raise SelectorLoadError(f"missing fit(s) for expected grid keys: {missing[:6]} (total {len(missing)})")

    predictions_by_candidate: dict[str, dict[int, dict[str, list[float]]]] = {}
    for key in sorted(expected):
        fold, lr, seed = key
        pred_path = present[key] / "heldout_predictions.jsonl"
        recs = _read_jsonl(pred_path)
        setting = _setting_key(lr)
        predictions_by_candidate.setdefault(setting, {}).setdefault(seed, {})
        for rec in recs:
            pid = rec["proposal_id"]
            if pid in predictions_by_candidate[setting][seed]:
                raise SelectorLoadError(f"duplicate prediction for {setting}/{seed}/{pid}")
            predictions_by_candidate[setting][seed][pid] = list(rec["probabilities"])
    for setting, seeds_map in predictions_by_candidate.items():
        if sorted(seeds_map) != seeds:
            raise SelectorLoadError(f"{setting}: seeds {sorted(seeds_map)} differ from expected {seeds}")
        for seed, preds in seeds_map.items():
            if set(preds) != heldout_pids:
                raise SelectorLoadError(f"{setting}/{seed}: predictions do not cover the held-out rows")

    rows: list[dict] = []
    raw_audit_measured = 0
    audited_increment = 0
    omitted_no_soft_rows = 0
    for fold in folds:
        for raw in heldout_rows[fold]:
            item = _validate_heldout_row(raw, fold, fold_docs[fold])
            if item is None:
                omitted_no_soft_rows += 1
                continue
            if item.pop("raw_audit_measured"):
                raw_audit_measured += 1
            if item["audit_measured"]:
                audited_increment += 1
            rows.append(item)
    if len(rows) != len(heldout_pids):
        raise SelectorLoadError("selector row count differs from held-out row count")

    skill_baselines: dict[str, dict[str, list[float]]] = {}
    baseline_meta = {}
    for fold in folds:
        base = baselines_docs[fold]
        held_pids_f = {r["proposal_id"] for r in heldout_rows[fold]}
        for label in ("training_prior", "history_only"):
            block = base.get(label)
            if not isinstance(block, dict) or not isinstance(block.get("predictions"), dict):
                raise SelectorLoadError(f"fold {fold} baselines.json lacks {label}.predictions")
            preds = block["predictions"]
            extra = sorted(set(preds) - held_pids_f)
            if extra:
                raise SelectorLoadError(f"fold {fold} {label}: predictions for non-held-out rows {extra[:3]}")
            for pid, vec in preds.items():
                if pid in skill_baselines.setdefault(label, {}):
                    raise SelectorLoadError(f"{label}: duplicate prediction for {pid}")
                skill_baselines[label][pid] = _dist12(vec, f"{label}/{pid}")
        baseline_meta[str(fold)] = {
            "baselines_sha256": fold_hashes[fold]["baselines.json"],
            "training_prior_rows": len(base["training_prior"]["predictions"]),
            "history_only_rows": len(base["history_only"]["predictions"]),
            "training_prior_rule": base["training_prior"].get("rule"),
            "history_only_rule": base["history_only"].get("rule"),
        }

    return {
        "schema": SCHEMA,
        "rows": rows,
        "predictions_by_candidate": predictions_by_candidate,
        "expected_seeds": seeds,
        "skill_baselines": {k: v for k, v in skill_baselines.items() if v},
        "metadata": {
            "fold_inputs_dir": str(root),
            "fold_inputs_manifest_sha256": manifest_sha,
            "fold_manifests_sha256": {str(f): fold_sha[f] for f in folds},
            "fold_files_sha256": {str(f): fold_hashes[f] for f in folds},
            "fit_count": len(present),
            "fits": {f"fold={k[0]},lr={k[1]},seed={k[2]}": meta_rows[k] for k in sorted(meta_rows)},
            "heldout_rows": len(rows),
            "heldout_roots": len(root_fold),
            "soft_rows": sum(1 for r in rows if r["soft"] is not None),
            "raw_audit_measured_rows": raw_audit_measured,
            "audited_increment_rows": audited_increment,
            "omitted_no_soft_rows_missing_ranking_fields": omitted_no_soft_rows,
            "audited_increment_note": (
                "selector rows carry an audited increment only when the fold row provides a finite "
                "delta_label and audit_measured; missing increments are never imputed"),
            "increments": increments_meta,
            "baselines": baseline_meta,
        },
    }


def rank_from_fold_fits(fold_inputs: Path | str, fit_dirs: Sequence[Path | str], *,
                        expected_fold_inputs_sha256: str | None = None,
                        increments_dir: Path | str | None = None,
                        expected_increments_sha256: str | None = None,
                        expected_increments_manifest_sha256: str | None = None,
                        bootstrap_draws: int = SR.BOOTSTRAP_DRAWS,
                        bootstrap_seed: int = SR.BOOTSTRAP_SEED) -> dict:
    loaded = load_selector_inputs(
        fold_inputs, fit_dirs,
        expected_fold_inputs_sha256=expected_fold_inputs_sha256,
        increments_dir=increments_dir,
        expected_increments_sha256=expected_increments_sha256,
        expected_increments_manifest_sha256=expected_increments_manifest_sha256)
    ranked = SR.rank_candidates(
        loaded["rows"], loaded["predictions_by_candidate"],
        expected_seeds=loaded["expected_seeds"],
        skill_baselines=loaded["skill_baselines"] or None,
        bootstrap_draws=bootstrap_draws, bootstrap_seed=bootstrap_seed)
    wp, wd = ranked["overall"]["winners"]["Kev-Pred"], ranked["overall"]["winners"]["Kev-Decision"]
    summary = {
        "schema": "paperb_kev_fold_selector_result/v1",
        "loader": loaded["metadata"],
        "ranking": ranked,
        "selected": {
            "Kev-Pred": wp, "Kev-Decision": wd,
            "same_setting": bool(wp is not None and wp == wd),
            "note": "agreement means both selectors chose the same setting; ties are reported in the ranking",
        },
    }
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--fold-inputs", required=True, type=Path)
    ap.add_argument("--fit-dir", required=True, type=Path, action="append",
                    help="one fit directory (fit_report.json + heldout_predictions.jsonl); repeat for all 27")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--expected-fold-inputs-sha256", default=None)
    ap.add_argument("--increments-dir", type=Path, default=None)
    ap.add_argument("--expected-increments-sha256", default=None)
    ap.add_argument("--expected-increments-manifest-sha256", default=None)
    ap.add_argument("--bootstrap-draws", type=int, default=SR.BOOTSTRAP_DRAWS)
    ap.add_argument("--bootstrap-seed", type=int, default=SR.BOOTSTRAP_SEED)
    args = ap.parse_args(argv)
    if args.out.exists():
        print(f"STOP: output already exists: {args.out}")
        return 2
    try:
        result = rank_from_fold_fits(
            args.fold_inputs, args.fit_dir,
            expected_fold_inputs_sha256=args.expected_fold_inputs_sha256,
            increments_dir=args.increments_dir,
            expected_increments_sha256=args.expected_increments_sha256,
            expected_increments_manifest_sha256=args.expected_increments_manifest_sha256,
            bootstrap_draws=args.bootstrap_draws, bootstrap_seed=args.bootstrap_seed)
    except Exception as exc:  # noqa: BLE001 - fail closed with a readable refusal
        print(f"STOP: {exc}")
        return 2
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
    print(json.dumps({
        "out": str(args.out), "selected": result["selected"],
        "common_support_rows": result["ranking"]["overall"]["common_support"]["rows"],
        "heldout_rows": result["loader"]["heldout_rows"],
        "fit_count": result["loader"]["fit_count"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
