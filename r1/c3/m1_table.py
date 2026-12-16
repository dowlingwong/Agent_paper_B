"""Paired M1 development table on the 181 cleared edits (local/20261216-15 B, tier 1).

Reads only the permitted Sweep 2 development roster (dev.inputs.jsonl / targets
2c68f5a2…), the grouped folds (88c52535…), the 757-row training targets and the
delivered model rows from compute/20261216-06/-10/-12.  It never opens a test,
evaluation, gate, C1, predict-only or T1 file.  Invalid model runs are refused by
pinned digest; missing vectors are reported as missing, never imputed.

Calibration is cross-fitted on whole starts by the grouped folds: for rows in
fold f the temperature on the 11 effect bins and the bin-0 logit shift are
fitted on the rows of the other folds only, separately for with-edit and
without-edit forecasts.  Metrics are paired by start, then averaged equally
across tasks, with a within-task start bootstrap; pooled calibration tables are
reported separately.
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

from r1.c3 import arms, rules
from r1.c3 import kev_fold_increments as FI
from r1.c3.labels import INERT, N_BINS
from r1.c3.train import metrics

SCHEMA = "paperb_m1_table/v1"
PRICE_UNITS = 0.1
BOOTSTRAP_DRAWS = 2000
BOOTSTRAP_SEED = 20261216
EPS = 1e-8
CALIB_T_LO, CALIB_T_HI = 0.05, 20.0
CALIB_SHIFT_BOUND = 30.0
RELIABILITY_BINS = 10
EXPECTED_PINS = {
    "dev.inputs.jsonl": "6e9f43553195db6a3501eec07e3081779c908d06bad67a271bf8b5e902664580",
    "dev.targets.jsonl": "2c68f5a299d1a125ccc9aa536bd55843619e3cb89c2348a65d0d4530f9680dae",
    "folds.json": "88c5253528367d5c40a2febd7426c4db1825d401f719db56339ce149ec90d984",
    "train.targets.jsonl": "eaa243ce046685f74a38253eed38bac18d99223b5afa5f8b8049a074a7ca782d",
}
INVALID_DIGESTS = {
    "c510566755a7000781e8386283c417da3173688f459dca27169fbf7cac41d28a":
        "Lightning invalid readout (reports/20261216-m1-four-models-acceptance.md)",
    "cfcfca4a86a69cd3784a45e33632289b0a6ed6679b711d0f734097f01a202731":
        "GLiDE-27B patched two-card inference invalid (reports/20261216-m1-four-models-acceptance.md)",
}
BASELINE_ORDER = ("task_training_mean", "rule_adjusted_prior", "lightgbm", "base_kev_4b",
                  "supervised_kev_4b")


class M1TableError(ValueError):
    """Fail-closed refusal for invalid inputs, leakage or unsupported calibration."""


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
        raise M1TableError(f"{path}: cannot read JSON ({exc})") from exc
    if not isinstance(doc, dict):
        raise M1TableError(f"{path}: JSON object required")
    return doc


def _read_jsonl(path: Path) -> list[dict]:
    out = []
    for lineno, line in enumerate(Path(path).read_text().splitlines(), 1):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except Exception as exc:
            raise M1TableError(f"{path}:{lineno}: invalid JSON ({exc})") from exc
        if not isinstance(obj, dict):
            raise M1TableError(f"{path}:{lineno}: JSON object required")
        out.append(obj)
    return out


def _dist(value, what: str, *, tol: float = 1e-4) -> list[float]:
    if not isinstance(value, (list, tuple)) or len(value) != N_BINS:
        raise M1TableError(f"{what}: 12-bin distribution required")
    if not all(_finite(x) for x in value) or any(float(x) < 0 for x in value):
        raise M1TableError(f"{what}: 12 finite nonnegative probabilities required")
    arr = np.asarray(value, float)
    total = float(arr.sum())
    if not math.isfinite(total) or total <= 0 or abs(total - 1.0) > tol:
        raise M1TableError(f"{what}: probabilities must sum to 1 within {tol}, got {total!r}")
    arr = arr / total
    return [float(x) for x in arr]


def _soft(value, what: str) -> list[float]:
    return _dist(value, what, tol=1e-6)


def _vector_digest(preds: Mapping[str, Sequence[float]]) -> str:
    payload = {pid: [float(x) for x in preds[pid]] for pid in sorted(preds)}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def load_inputs(dev_inputs: Path | str, dev_targets: Path | str, folds_path: Path | str,
                train_targets: Path | str, *, expected_pins: Mapping[str, str] | None = EXPECTED_PINS,
                expected_rows: int | None = None,
                increments_dir: Path | str | None = None,
                expected_increments_sha256: str | None = None,
                expected_increments_manifest_sha256: str | None = None) -> dict:
    paths = {"dev.inputs.jsonl": Path(dev_inputs), "dev.targets.jsonl": Path(dev_targets),
             "folds.json": Path(folds_path), "train.targets.jsonl": Path(train_targets)}
    hashes = {}
    for name, path in paths.items():
        if not path.is_file():
            raise M1TableError(f"{path}: missing input {name}")
        got = sha256_file(path)
        if expected_pins and name in expected_pins and got != expected_pins[name]:
            raise M1TableError(f"{path}: sha256 {got} differs from pinned {expected_pins[name]}")
        hashes[name] = got
    inputs = _read_jsonl(paths["dev.inputs.jsonl"])
    targets_rows = _read_jsonl(paths["dev.targets.jsonl"])
    train_rows = _read_jsonl(paths["train.targets.jsonl"])
    if expected_rows is not None and len(inputs) != expected_rows:
        raise M1TableError(f"expected {expected_rows} development rows, got {len(inputs)}")
    if len(targets_rows) != len(inputs):
        raise M1TableError("dev inputs and targets row counts differ")
    inputs_by_pid = {}
    for raw in inputs:
        pid = raw.get("proposal_id")
        if not isinstance(pid, str) or not pid or pid in inputs_by_pid:
            raise M1TableError(f"dev inputs: invalid or duplicate proposal_id {pid!r}")
        inputs_by_pid[pid] = raw
    targets_by_pid = {}
    for raw in targets_rows:
        pid = raw.get("proposal_id")
        if not isinstance(pid, str) or not pid or pid in targets_by_pid:
            raise M1TableError(f"dev targets: invalid or duplicate proposal_id {pid!r}")
        targets_by_pid[pid] = raw
    if set(inputs_by_pid) != set(targets_by_pid):
        raise M1TableError("dev inputs and targets proposal IDs differ")
    folds_doc = _read_json(paths["folds.json"])
    if folds_doc.get("schema") != "paperb_grouped_dev_audit/v1" or folds_doc.get("fold_count") != 3:
        raise M1TableError("unexpected folds.json schema/fold_count")
    root_fold, root_task = {}, {}
    for item in folds_doc.get("roots", []):
        root, task, fold = item.get("root_id"), item.get("task"), item.get("fold")
        if not isinstance(root, str) or not root or root in root_fold:
            raise M1TableError(f"folds.json: invalid or duplicate root {root!r}")
        if not isinstance(task, str) or task not in set(i.get("node") for i in inputs):
            # tasks outside the dev roster (e.g. sensitivity wdbc) are allowed in folds.json
            if not isinstance(task, str) or not task:
                raise M1TableError(f"folds.json: invalid task for root {root!r}")
        if isinstance(fold, bool) or not isinstance(fold, int) or fold not in (0, 1, 2):
            raise M1TableError(f"folds.json: invalid fold for root {root!r}")
        root_fold[root] = fold
        root_task[root] = task
    rows = []
    for pid in sorted(inputs_by_pid):
        inp, tgt = inputs_by_pid[pid], targets_by_pid[pid]
        root, task = inp.get("instance"), inp.get("node")
        if root not in root_fold:
            raise M1TableError(f"{pid}: root {root!r} not in folds.json")
        if root_task[root] != task:
            raise M1TableError(f"{pid}: task {task!r} differs from folds root task {root_task[root]!r}")
        if tgt.get("instance", root) != root or tgt.get("node", task) != task:
            raise M1TableError(f"{pid}: dev target root/task differs from inputs")
        sig, cmp_sig, dh = tgt.get("sigma_node"), tgt.get("sigma_cmp"), tgt.get("delta_hat")
        if not (_finite(sig) and float(sig) > 0 and _finite(cmp_sig) and float(cmp_sig) > 0 and _finite(dh)):
            raise M1TableError(f"{pid}: positive finite sigma_node/sigma_cmp and finite delta_hat required")
        y = _soft(tgt.get("y"), f"{pid} target y")
        delta_label = tgt.get("delta_label")
        if delta_label is not None and not _finite(delta_label):
            raise M1TableError(f"{pid}: delta_label must be finite when given")
        audit = bool(tgt.get("audit_measured", False) and delta_label is not None)
        rows.append({
            "proposal_id": pid, "root_id": root, "task": task, "fold": root_fold[root],
            "sigma_node": float(sig), "sigma_cmp": float(cmp_sig), "delta_hat": float(dh),
            "y": y, "audit_measured": audit,
            "delta_label": float(delta_label) if audit else None,
        })
    starts = sorted({r["root_id"] for r in rows})
    tasks = sorted({r["task"] for r in rows})
    increments_meta = None
    if increments_dir is not None:
        try:
            increments = FI.load_increments(
                increments_dir, expected_sha256=expected_increments_sha256,
                expected_manifest_sha256=expected_increments_manifest_sha256,
                expected_roots=root_task)
            row_by_pid = {r["proposal_id"]: r for r in rows}
            matched = Counter()
            for pid, inc in increments["by_pid"].items():
                row = row_by_pid.get(pid)
                if row is None:
                    continue
                FI.validate_against_row(inc, row, soft_key="y")
                kind = inc["label_kind"]
                row["label_kind"] = kind
                row["delta_label"] = inc["delta_label"]
                if kind == "audit":
                    row["audit_measured"] = True
                elif kind == "divergent":
                    row["delta_label"] = None
                    row["audit_measured"] = False
                elif kind == "rule_noop":
                    row["noop"] = True
                    row["delta_label"] = 0.0 if inc["delta_label"] is None else inc["delta_label"]
                    row["audit_measured"] = True
                else:
                    row["delta_label"] = None
                    row["audit_measured"] = False
                matched[str(kind)] += 1
            increments_meta = {
                "increments_path": increments["path"],
                "increments_manifest_path": increments["manifest_path"],
                "increments_manifest_sha256": increments["manifest_sha256"],
                "increments_rows_sha256": increments["rows_sha256"],
                "sidecar_rows": len(increments["rows"]),
                "matched_rows": int(sum(matched.values())),
                "matched_by_label_kind": dict(sorted(matched.items())),
                "fold_bundle_sha256": increments["manifest"].get("fold_bundle_sha256"),
                "counts": increments["manifest"].get("counts"),
            }
        except FI.IncrementError as exc:
            raise M1TableError(str(exc)) from exc
    # validate train targets and build the two rule baselines
    train_by_task = defaultdict(list)
    seen_train = set()
    rule_skipped = 0
    for raw in train_rows:
        pid = raw.get("proposal_id")
        if not isinstance(pid, str) or not pid or pid in seen_train:
            raise M1TableError(f"train targets: invalid or duplicate proposal_id {pid!r}")
        seen_train.add(pid)
        task = raw.get("node")
        if not isinstance(task, str) or not task:
            raise M1TableError(f"{pid}: train target task required")
        y = _soft(raw.get("y"), f"{pid} train target y")
        skipped = bool(raw.get("noop", False) or raw.get("duplicate", False) or float(y[0]) >= 1.0 - 1e-9)
        if skipped:
            rule_skipped += 1
            continue
        train_by_task[task].append(y)
    task_mean_vec, rule_vec = {}, {}
    for task in tasks:
        vals = train_by_task.get(task, [])
        if not vals:
            continue
        A = np.asarray(vals, float)
        task_mean_vec[task] = [float(x) for x in A.mean(axis=0)]
        non = A.copy()
        non[:, INERT] = 0.0
        sums = non.sum(axis=1, keepdims=True)
        non = non[sums[:, 0] > 0]
        if len(non):
            v = non.mean(axis=0)
            v = v / v.sum()
            rule_vec[task] = [float(x) for x in v]
    return {
        "rows": rows,
        "root_fold": root_fold,
        "root_task": root_task,
        "tasks": tasks,
        "starts": starts,
        "fold_counts": dict(sorted(Counter(r["fold"] for r in rows).items())),
        "task_counts": dict(sorted(Counter(r["task"] for r in rows).items())),
        "input_hashes": hashes,
        "input_paths": {k: str(v) for k, v in paths.items()},
        "train_rows": len(train_rows),
        "train_rows_per_task": dict(sorted(Counter(r.get("node") for r in train_rows).items())),
        "rule_skipped_train_rows": rule_skipped,
        "task_training_mean_vec": task_mean_vec,
        "rule_adjusted_prior_vec": rule_vec,
        "increments": increments_meta,
    }


def load_vector_file(path: Path | str, rows: Sequence[dict], *, expected_sha256: str | None = None,
                     refuse_invalid: bool = True) -> dict:
    path = Path(path)
    if not path.is_file():
        raise M1TableError(f"{path}: vector file missing")
    sha = sha256_file(path)
    if expected_sha256 is not None and sha != expected_sha256:
        raise M1TableError(f"{path}: sha256 {sha} differs from expected {expected_sha256}")
    if refuse_invalid and sha in INVALID_DIGESTS:
        raise M1TableError(f"{path}: refused invalid run digest {sha}: {INVALID_DIGESTS[sha]}")
    roster = {r["proposal_id"] for r in rows}
    preds = {}
    for raw in _read_jsonl(path):
        pid = raw.get("proposal_id")
        if not isinstance(pid, str) or not pid or pid in preds:
            raise M1TableError(f"{path}: invalid or duplicate proposal_id {pid!r}")
        if pid not in roster:
            raise M1TableError(f"{path}: proposal_id {pid!r} is not in the 181-row development roster")
        vec = raw.get("probabilities", raw.get("with_edit"))
        preds[pid] = _dist(vec, f"{path}:{pid}")
    return {"path": str(path), "sha256": sha, "predictions": preds,
            "coverage": len(preds), "vector_sha256": _vector_digest(preds)}


def load_model_rows(name: str, path: Path | str, rows: Sequence[dict], *,
                    expected_sha256: str | None = None) -> dict:
    path = Path(path)
    if not path.is_file():
        raise M1TableError(f"{path}: model rows missing")
    sha = sha256_file(path)
    if expected_sha256 is not None and sha != expected_sha256:
        raise M1TableError(f"{path}: sha256 {sha} differs from expected {expected_sha256}")
    if sha in INVALID_DIGESTS:
        raise M1TableError(f"{path}: refused invalid run digest {sha}: {INVALID_DIGESTS[sha]}")
    roster = {r["proposal_id"]: r for r in rows}
    recs = {}
    meta = {}
    failures = []
    for raw in _read_jsonl(path):
        pid = raw.get("proposal_id")
        if not isinstance(pid, str) or not pid or pid in recs:
            raise M1TableError(f"{path}: invalid or duplicate proposal_id {pid!r}")
        if pid not in roster:
            raise M1TableError(f"{path}: proposal_id {pid!r} is not in the 181-row development roster")
        row = roster[pid]
        if raw.get("node") is not None and raw["node"] != row["task"]:
            raise M1TableError(f"{path}:{pid}: node differs from development roster")
        if raw.get("instance") is not None and raw["instance"] != row["root_id"]:
            raise M1TableError(f"{path}:{pid}: instance differs from development roster")
        if raw.get("status") not in (None, "ok"):
            failures.append({"proposal_id": pid, "status": raw.get("status"), "error": raw.get("error")})
            continue
        with_edit = _dist(raw.get("with_edit"), f"{path}:{pid} with_edit")
        without_edit = _dist(raw.get("without_edit"), f"{path}:{pid} without_edit")
        recs[pid] = {
            "with_edit": with_edit, "without_edit": without_edit,
            "with_latency_s": float(raw["with_edit_latency_s"]) if _finite(raw.get("with_edit_latency_s")) else None,
            "without_latency_s": float(raw["without_edit_latency_s"]) if _finite(raw.get("without_edit_latency_s")) else None,
            "with_usage": raw.get("with_edit_usage"), "without_usage": raw.get("without_edit_usage"),
        }
        for key in ("model", "repo", "revision"):
            if raw.get(key) is not None:
                meta.setdefault(key, raw[key])
    return {
        "name": name, "path": str(path), "sha256": sha, "records": recs,
        "failures": failures, "coverage": len(recs), "expected": len(rows),
        "meta": meta,
    }


def _bernoulli_logit(p0: float) -> float:
    p = min(max(float(p0), EPS), 1.0 - EPS)
    return math.log(p / (1.0 - p))


def _sigmoid(x: float) -> float:
    if x >= 0:
        return 1.0 / (1.0 + math.exp(-x))
    e = math.exp(x)
    return e / (1.0 + e)


def _conditional_probs(p: np.ndarray) -> np.ndarray:
    rest = np.maximum(p[..., 1:], 0.0)
    s = rest.sum(axis=-1, keepdims=True)
    return rest / np.maximum(s, EPS)


def _conditional_softmax(logq: np.ndarray, T: float) -> np.ndarray:
    z = logq / float(T)
    z = z - z.max(axis=-1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=-1, keepdims=True)


def fit_temperature_effect(probs: Sequence[Sequence[float]], ys: Sequence[Sequence[float]],
                           *, lo: float = CALIB_T_LO, hi: float = CALIB_T_HI,
                           iters: int = 80) -> dict:
    P = np.asarray(probs, float)
    Y = np.asarray(ys, float)
    keep = Y[:, 0] < 1.0 - 1e-9
    if not keep.any():
        raise M1TableError("no non-inert target row to fit the effect-bin temperature")
    Q = _conditional_probs(P[keep])
    R = Y[keep, 1:] / np.maximum(Y[keep, 1:].sum(axis=-1, keepdims=True), EPS)
    logq = np.log(np.maximum(Q, 1e-12))
    def nll(t):
        q = _conditional_softmax(logq, math.exp(t))
        return float(-(R * np.log(np.maximum(q, 1e-12))).sum(axis=-1).mean())
    a, b = math.log(lo), math.log(hi)
    g = (math.sqrt(5.0) - 1.0) / 2.0
    c, d = b - g * (b - a), a + g * (b - a)
    fc, fd = nll(c), nll(d)
    for _ in range(iters):
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - g * (b - a)
            fc = nll(c)
        else:
            a, c, fc = c, d, fd
            d = a + g * (b - a)
            fd = nll(d)
    logT = (a + b) / 2.0
    T = float(math.exp(logT))
    boundary = bool(abs(T - lo) < 1e-6 or abs(T - hi) < 1e-6)
    return {"temperature": T, "fit_rows": int(keep.sum()), "boundary": boundary,
            "bounds": [lo, hi], "family": "one temperature on the 11 effect bins (soft-label cross-entropy)"}


def fit_bin0_shift(probs: Sequence[Sequence[float]], ys: Sequence[Sequence[float]], *,
                   bound: float = CALIB_SHIFT_BOUND, iters: int = 100) -> dict:
    P = np.asarray(probs, float)
    Y = np.asarray(ys, float)
    if len(P) == 0:
        raise M1TableError("no rows to fit the bin-0 shift")
    logits = np.asarray([_bernoulli_logit(x) for x in P[:, 0]], float)
    y0 = Y[:, 0]
    def grad(s):
        return float(np.mean(np.asarray([_sigmoid(z + s) for z in logits]) - y0))
    gl, gh = grad(-bound), grad(bound)
    if gl >= 0.0:
        s, boundary = -bound, True
    elif gh <= 0.0:
        s, boundary = bound, True
    else:
        lo, hi = -bound, bound
        for _ in range(iters):
            mid = 0.5 * (lo + hi)
            if grad(mid) < 0.0:
                lo = mid
            else:
                hi = mid
        s, boundary = 0.5 * (lo + hi), False
    p_after = np.asarray([_sigmoid(z + s) for z in logits], float)
    nll_before = float(-np.mean(y0 * np.log(np.maximum(P[:, 0], 1e-12)) +
                                (1.0 - y0) * np.log(np.maximum(1.0 - P[:, 0], 1e-12))))
    nll_after = float(-np.mean(y0 * np.log(np.maximum(p_after, 1e-12)) +
                               (1.0 - y0) * np.log(np.maximum(1.0 - p_after, 1e-12))))
    return {"shift": float(s), "fit_rows": int(len(P)), "boundary": boundary,
            "bounds": [-bound, bound], "nll_before": nll_before, "nll_after": nll_after,
            "family": "one logit shift for bin 0 (Bernoulli soft-label cross-entropy)"}


def apply_calibration(p: Sequence[float], temperature: float, shift: float) -> list[float]:
    arr = np.asarray(p, float)
    if arr.shape != (N_BINS,) or not np.all(np.isfinite(arr)):
        raise M1TableError("calibration requires a finite 12-bin vector")
    q = _conditional_probs(arr)
    logq = np.log(np.maximum(q, 1e-12))
    qT = _conditional_softmax(logq, temperature)
    p0 = _sigmoid(_bernoulli_logit(arr[0]) + shift)
    out = np.empty(N_BINS, float)
    out[0] = p0
    out[1:] = (1.0 - p0) * qT
    out = np.maximum(out, 0.0)
    out = out / out.sum()
    return [float(x) for x in out]


def cross_fit_calibrate(rows: Sequence[dict], probs: Mapping[str, Sequence[float]]) -> tuple[dict, dict]:
    """Cross-fit (T, bin0 shift) per fold on the other folds' whole starts; returns calibrated probs."""
    root_folds = {}
    for row in rows:
        root = row["root_id"]
        if root in root_folds and root_folds[root] != row["fold"]:
            raise M1TableError(
                f"start {root!r} leaks into its own calibration: it appears in folds "
                f"{root_folds[root]} and {row['fold']}")
        root_folds[root] = row["fold"]
    by_fold = defaultdict(list)
    for row in rows:
        pid = row["proposal_id"]
        if pid in probs:
            by_fold[row["fold"]].append(row)
    calibrated = {}
    params = {}
    for fold in (0, 1, 2):
        target = by_fold.get(fold, [])
        if not target:
            continue
        calib = [r for f in (0, 1, 2) if f != fold for r in by_fold.get(f, [])]
        if not calib:
            raise M1TableError(f"fold {fold}: no rows in the other folds to fit calibration")
        if {r["root_id"] for r in calib} & {r["root_id"] for r in target}:
            raise M1TableError(f"fold {fold}: start leaked into its own calibration")
        P = [probs[r["proposal_id"]] for r in calib]
        Y = [r["y"] for r in calib]
        tfit = fit_temperature_effect(P, Y)
        sfit = fit_bin0_shift(P, Y)
        for r in target:
            calibrated[r["proposal_id"]] = apply_calibration(
                probs[r["proposal_id"]], tfit["temperature"], sfit["shift"])
        params[str(fold)] = {
            "temperature": tfit["temperature"], "temperature_boundary": tfit["boundary"],
            "effect_bin_fit_rows": tfit["fit_rows"],
            "shift": sfit["shift"], "shift_boundary": sfit["boundary"],
            "bin0_fit_rows": sfit["fit_rows"],
            "bin0_nll_before": sfit["nll_before"], "bin0_nll_after": sfit["nll_after"],
            "calibration_rows": len(calib),
            "calibration_starts": len({r["root_id"] for r in calib}),
            "target_rows": len(target),
            "target_starts": len({r["root_id"] for r in target}),
            "calibration_roots_disjoint_from_target": True,
        }
    return calibrated, params


def rps_parts(p, y) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    P = np.asarray(p, float)
    Y = np.asarray(y, float)
    brier0 = (P[..., 0] - Y[..., 0]) ** 2
    rest_p = P[..., 1:]
    cond_p = rest_p / np.maximum(rest_p.sum(axis=-1, keepdims=True), EPS)
    rest_y = Y[..., 1:]
    cond_y = rest_y / np.maximum(rest_y.sum(axis=-1, keepdims=True), EPS)
    Q = np.cumsum(cond_p, axis=-1)[..., :-1]
    R = np.cumsum(cond_y, axis=-1)[..., :-1]
    no_effect = 0.5 * brier0
    conditional = 0.5 * (1.0 - Y[..., 0]) * ((Q - R) ** 2).mean(axis=-1)
    return no_effect, conditional, no_effect + conditional


def brier_scores(p, y) -> np.ndarray:
    P = np.asarray(p, float)
    Y = np.asarray(y, float)
    return ((P - Y) ** 2).sum(axis=-1)


def reliability_bands(p, y, n_bins: int = RELIABILITY_BINS) -> list[dict]:
    P = np.asarray(p, float).ravel()
    Y = np.asarray(y, float).ravel()
    idx = np.clip((P * n_bins).astype(int), 0, n_bins - 1)
    out = []
    for b in range(n_bins):
        m = idx == b
        n = int(m.sum())
        lo, hi = b / n_bins, (b + 1) / n_bins
        out.append({
            "band": f"[{lo:.1f},{hi:.1f})", "count": n,
            "mean_probability": float(P[m].mean()) if n else None,
            "mean_outcome": float(Y[m].mean()) if n else None,
            "abs_gap": float(abs(P[m].mean() - Y[m].mean())) if n else None,
        })
    return out


def decide(rows: Sequence[dict], probs: Mapping[str, Sequence[float]]) -> dict:
    use = [r for r in rows if r["proposal_id"] in probs]
    if not use:
        return {"actions": {}, "execute": 0, "keep": 0, "skip": 0,
                "rows": 0, "note": "no predictions"}
    P = np.vstack([probs[r["proposal_id"]] for r in use])
    for i, r in enumerate(use):
        if r.get("noop"):
            P[i] = np.eye(N_BINS)[INERT]
    meta_rows = [{"sigma_node": r["sigma_node"]} for r in use]
    pi, mu, tau = arms.prior_moments(P, meta_rows)
    sigma_cmp = np.asarray([r["sigma_cmp"] for r in use], float)
    sigma_node = np.asarray([r["sigma_node"] for r in use], float)
    g = PRICE_UNITS * sigma_node
    dh = np.asarray([r["delta_hat"] for r in use], float)
    execute, keep = rules.decide(pi, mu, tau, sigma_cmp, g, dh)
    skip = np.asarray([bool(r.get("noop") or r.get("duplicate")) for r in use], bool)
    execute = execute & ~skip
    keep = keep & ~skip
    actions = {}
    for r, ex, kp in zip(use, execute.tolist(), keep.tolist()):
        actions[r["proposal_id"]] = "run_keep" if kp else "run_discard" if ex else "skip"
    return {
        "actions": actions, "rows": len(use),
        "execute": int(sum(1 for a in actions.values() if a != "skip")),
        "keep": int(sum(1 for a in actions.values() if a == "run_keep")),
        "skip": int(sum(1 for a in actions.values() if a == "skip")),
    }


def _decisions_changed(actions, ref_actions) -> dict:
    pids = sorted(set(actions) & set(ref_actions))
    ex_a = {p: actions[p] != "skip" for p in pids}
    ex_b = {p: ref_actions[p] != "skip" for p in pids}
    kp_a = {p: actions[p] == "run_keep" for p in pids}
    kp_b = {p: ref_actions[p] == "run_keep" for p in pids}
    return {
        "common_rows": len(pids),
        "execute_changed": int(sum(ex_a[p] != ex_b[p] for p in pids)),
        "execute_0to1": int(sum((not ex_b[p]) and ex_a[p] for p in pids)),
        "execute_1to0": int(sum(ex_b[p] and not ex_a[p] for p in pids)),
        "keep_changed": int(sum(kp_a[p] != kp_b[p] for p in pids)),
        "keep_0to1": int(sum((not kp_b[p]) and kp_a[p] for p in pids)),
        "keep_1to0": int(sum(kp_b[p] and not kp_a[p] for p in pids)),
    }


def _known_increment(row) -> bool:
    return bool((row.get("audit_measured") and row.get("delta_label") is not None)
                or row.get("noop"))


def _utility(row, action) -> float:
    if action == "skip":
        return 0.0
    if action == "run_discard":
        return -PRICE_UNITS
    retained = 0.0 if row.get("noop") else float(row["delta_label"])
    return retained / float(row["sigma_node"]) - PRICE_UNITS


UTILITY_DEFINITION = (
    "signed priced utility in noise units: (retained_increment - 0.1*sigma_node*charged_run)/sigma_node "
    "under the frozen A5 rule layer; skip = 0, run+discard = -0.1, run+keep = retained/sigma_node - 0.1; "
    "agreements kept; supported rows require a known audited increment (audit_measured + delta_label, or no-op)"
)


def _counts_by_task(rows) -> dict:
    return dict(sorted(Counter(r["task"] for r in rows).items()))


def _utility_summary(rows, actions, *, reference_actions=None, draws: int = BOOTSTRAP_DRAWS,
                     seed: int = BOOTSTRAP_SEED) -> dict:
    supported = [r for r in rows if r["proposal_id"] in actions and _known_increment(r)]
    eligible = [r for r in rows if _known_increment(r)]
    base = {
        "supported_rows": len(supported),
        "supported_by_task": _counts_by_task(supported),
        "audit_eligible_by_task": _counts_by_task(eligible),
        "rows_by_task": _counts_by_task(rows),
        "price_units": PRICE_UNITS,
        "definition": UTILITY_DEFINITION,
    }
    if not supported:
        out = {"status": "not_computed", **base,
               "reason": "no row carries a known audited increment (delta_label + audit_measured or no-op); "
                         "no utility is imputed from the soft label or delta_hat"}
        out["contrasts"] = {name: {"status": "not_computed", "common_rows": 0}
                            for name in sorted(reference_actions or {})}
        return out
    vals = {r["proposal_id"]: _utility(r, actions[r["proposal_id"]]) for r in supported}
    estimate = _task_equal(supported, vals)["estimate"]
    pooled = float(np.mean(list(vals.values())))
    out = {"status": "computed", **base,
           "task_equal": estimate, "estimate": estimate, "pooled": pooled,
           "mean_utility": pooled,
           "bootstrap": _bootstrap_task_equal(supported, vals, draws=draws, seed=seed)}
    contrasts = {}
    for name, ref_actions in sorted((reference_actions or {}).items()):
        if not isinstance(ref_actions, Mapping):
            contrasts[name] = {"status": "not_computed", "common_rows": 0,
                               "reason": "reference actions missing"}
            continue
        common = [r for r in supported if r["proposal_id"] in ref_actions]
        if not common:
            contrasts[name] = {"status": "not_computed", "common_rows": 0,
                               "reason": "no common supported rows"}
            continue
        diffs = {r["proposal_id"]: vals[r["proposal_id"]] - _utility(r, ref_actions[r["proposal_id"]])
                 for r in common}
        c_est = _task_equal(common, diffs)["estimate"]
        c_pool = float(np.mean(list(diffs.values())))
        block = {
            "status": "computed", "common_rows": len(common),
            "supported_by_task": _counts_by_task(common),
            "task_equal": c_est, "estimate": c_est, "pooled": c_pool,
            "mean_difference": c_pool,
            "bootstrap": _bootstrap_task_equal(common, diffs, draws=draws, seed=seed),
        }
        contrasts[name] = block
        out[f"contrast_vs_{name}"] = block
    out["contrasts"] = contrasts
    return out


def priced_utility(rows, actions, ref_actions=None) -> dict:
    refs = {"supervised_kev_4b": ref_actions} if ref_actions is not None else None
    return _utility_summary(rows, actions, reference_actions=refs)


def _reference_policy_actions(rows, policy: str) -> dict:
    if policy not in ("run_all", "skip_all"):
        raise M1TableError(f"unknown fixed utility reference policy {policy!r}")
    action = "run_keep" if policy == "run_all" else "skip"
    return {r["proposal_id"]: action for r in rows if _known_increment(r)}


def _task_equal(rows, values: Mapping[str, float]) -> dict:
    by_task_start = defaultdict(lambda: defaultdict(list))
    for row in rows:
        v = values.get(row["proposal_id"])
        if v is not None and math.isfinite(float(v)):
            by_task_start[row["task"]][row["root_id"]].append(float(v))
    task_means = {}
    for task, starts in sorted(by_task_start.items()):
        start_means = [float(np.mean(vals)) for _s, vals in sorted(starts.items()) if vals]
        if start_means:
            task_means[task] = float(np.mean(start_means))
    estimate = float(np.mean(list(task_means.values()))) if task_means else None
    return {"estimate": estimate, "task_means": task_means,
            "tasks": len(task_means),
            "starts": sum(len(v) for v in by_task_start.values()),
            "rows": sum(len(vals) for starts in by_task_start.values() for vals in starts.values())}


def _bootstrap_task_equal(rows, values: Mapping[str, float], *, draws: int, seed: int) -> dict | None:
    by_task_start = defaultdict(lambda: defaultdict(list))
    for row in rows:
        v = values.get(row["proposal_id"])
        if v is not None and math.isfinite(float(v)):
            by_task_start[row["task"]][row["root_id"]].append(float(v))
    tasks = {}
    for task, starts in sorted(by_task_start.items()):
        arr = [float(np.mean(vals)) for _s, vals in sorted(starts.items()) if vals]
        if arr:
            tasks[task] = np.asarray(arr, float)
    if not tasks:
        return None
    rng = np.random.Generator(np.random.PCG64(seed))
    task_names = sorted(tasks)
    got = []
    for _ in range(draws):
        means = []
        for t in task_names:
            arr = tasks[t]
            pick = rng.integers(0, len(arr), len(arr))
            means.append(float(arr[pick].mean()))
        got.append(float(np.mean(means)))
    lo, hi = np.quantile(np.asarray(got, float), [0.025, 0.975], method="linear")
    return {"ci95": [float(lo), float(hi)], "draws": draws, "seed": seed,
            "root_counts_by_task": {t: int(len(tasks[t])) for t in task_names},
            "conditional_on": "fixed forecasts and calibration; resamples whole starts within task, tasks equally"}


def _latency_summary(values: Sequence[float]) -> dict:
    arr = np.asarray([v for v in values if v is not None and math.isfinite(float(v))], float)
    if arr.size == 0:
        return {"rows": 0, "mean_s": None, "median_s": None, "total_s": None}
    return {"rows": int(arr.size), "mean_s": float(arr.mean()),
            "median_s": float(np.median(arr)), "total_s": float(arr.sum())}


def _model_latency(recs: Mapping[str, dict], variant: str) -> dict:
    key = "with_latency_s" if variant == "with_edit" else "without_latency_s"
    vals = [rec[key] for rec in recs.values() if rec.get(key) is not None]
    return _latency_summary(vals)


def _forecast_summary(rows, probs, *, baseline_actions=None, supervised_actions=None,
                      utility_references=None, draws=BOOTSTRAP_DRAWS, seed=BOOTSTRAP_SEED) -> dict:
    use = [r for r in rows if r["proposal_id"] in probs]
    if not use:
        return {"coverage": {"rows": 0, "expected": len(rows)},
                "metrics": {}, "decisions": {"actions": {}, "rows": 0},
                "changed_vs_supervised_kev": None,
                "signed_priced_utility": {"status": "not_computed", "supported_rows": 0,
                                          "reason": "no scored rows"}}
    P = np.asarray([probs[r["proposal_id"]] for r in use], float)
    Y = np.asarray([r["y"] for r in use], float)
    ne, co, tot = rps_parts(P, Y)
    br = brier_scores(P, Y)
    row_vals = {"rps_total": {}, "rps_no_effect": {}, "rps_conditional": {}, "brier": {}}
    for i, r in enumerate(use):
        pid = r["proposal_id"]
        row_vals["rps_total"][pid] = float(tot[i])
        row_vals["rps_no_effect"][pid] = float(ne[i])
        row_vals["rps_conditional"][pid] = float(co[i])
        row_vals["brier"][pid] = float(br[i])
    metrics_out = {}
    for name, vals in row_vals.items():
        agg = _task_equal(rows, vals)
        pooled = float(np.mean(list(vals.values()))) if vals else None
        metrics_out[name] = {
            "task_equal": agg["estimate"], "pooled": pooled,
            "tasks": agg["tasks"], "starts": agg["starts"], "scored_rows": agg["rows"],
            "bootstrap": _bootstrap_task_equal(rows, vals, draws=draws, seed=seed),
        }
    ece_all = float(metrics.ece_all_bins(P, Y))
    ece_top1 = float(metrics.ece_top1(P, Y))
    decision = decide(use, probs)
    changed = None
    util = _utility_summary(rows, decision["actions"], reference_actions=utility_references,
                            draws=draws, seed=seed)
    if supervised_actions is not None:
        changed = _decisions_changed(decision["actions"], supervised_actions)
    coverage_by_task = {}
    for task in sorted({r["task"] for r in rows}):
        expected = sum(1 for r in rows if r["task"] == task)
        scored = sum(1 for r in use if r["task"] == task)
        coverage_by_task[task] = {"scored": scored, "total": expected}
    return {
        "coverage": {"rows": len(use), "expected": len(rows),
                     "missing_rows": len(rows) - len(use), "by_task": coverage_by_task},
        "metrics": metrics_out,
        "calibration": {
            "ece_all_bins": ece_all, "ece_top1": ece_top1,
            "reliability_bands": reliability_bands(P, Y),
        },
        "decisions": {
            "rows": decision["rows"], "execute": decision["execute"], "keep": decision["keep"],
            "skip": decision["skip"],
            "actions": decision["actions"],
        },
        "changed_vs_supervised_kev": changed,
        "signed_priced_utility": util,
    }


def _contrast_summary(rows, probs_a, probs_b, ref_actions_a=None, ref_actions_b=None,
                      *, draws=BOOTSTRAP_DRAWS, seed=BOOTSTRAP_SEED) -> dict:
    common = [r for r in rows if r["proposal_id"] in probs_a and r["proposal_id"] in probs_b]
    if not common:
        return {"status": "not_computed", "reason": "no common rows"}
    A = np.asarray([probs_a[r["proposal_id"]] for r in common], float)
    B = np.asarray([probs_b[r["proposal_id"]] for r in common], float)
    Y = np.asarray([r["y"] for r in common], float)
    nea, coa, tota = rps_parts(A, Y)
    neb, cob, totb = rps_parts(B, Y)
    bra, brb = brier_scores(A, Y), brier_scores(B, Y)
    arrays = {"rps_total": tota - totb, "rps_no_effect": nea - neb,
              "rps_conditional": coa - cob, "brier": bra - brb}
    out = {"common_rows": len(common), "row_ids_sha256": hashlib.sha256(
        json.dumps(sorted(r["proposal_id"] for r in common), separators=(",", ":")).encode()).hexdigest()}
    for name, diff in arrays.items():
        vals = {r["proposal_id"]: float(diff[i]) for i, r in enumerate(common)}
        out[name] = {"estimate": _task_equal(common, vals)["estimate"],
                     "bootstrap": _bootstrap_task_equal(common, vals, draws=draws, seed=seed)}
    da = decide(common, probs_a)
    db = decide(common, probs_b)
    pairs = Counter()
    for pid in sorted(set(da["actions"]) & set(db["actions"])):
        pairs[f"{da['actions'][pid]}->{db['actions'][pid]}"] += 1
    ex_a = {p: da["actions"][p] != "skip" for p in da["actions"]}
    ex_b = {p: db["actions"][p] != "skip" for p in db["actions"]}
    kp_a = {p: da["actions"][p] == "run_keep" for p in da["actions"]}
    kp_b = {p: db["actions"][p] == "run_keep" for p in db["actions"]}
    out["decision_switches"] = {
        "common_rows": len(common), "agreements": int(sum(da["actions"][p] == db["actions"][p]
                                                           for p in set(da["actions"]) & set(db["actions"]))),
        "action_pairs": dict(sorted(pairs.items())),
        "execute_switches": int(sum(ex_a[p] != ex_b[p] for p in set(ex_a) & set(ex_b))),
        "keep_switches": int(sum(kp_a[p] != kp_b[p] for p in set(kp_a) & set(kp_b))),
    }
    return out


def build_table(rows: Sequence[dict], input_meta: dict, models: Mapping[str, dict],
                baselines: Mapping[str, dict], *, baseline_availability: Sequence[dict],
                missing_models: Mapping[str, str] | None = None,
                bootstrap_draws: int = BOOTSTRAP_DRAWS, bootstrap_seed: int = BOOTSTRAP_SEED) -> dict:
    forecasts = {}

    def add_forecast(key, base, kind, variant, calibration, probs, *, latency=None):
        forecasts[key] = {
            "key": key, "source": base, "kind": kind, "variant": variant,
            "calibration": calibration, "probs": probs, "latency": latency,
        }

    # task baselines
    for name in ("task_training_mean", "rule_adjusted_prior"):
        vec = input_meta.get(name + "_vec", {})
        if vec:
            probs = {r["proposal_id"]: list(vec[r["task"]]) for r in rows if r["task"] in vec}
            add_forecast(f"{name}:with_edit:unadapted", name, "baseline", "with_edit", "unadapted", probs)
    for name in sorted(baselines):
        if name in ("task_training_mean", "rule_adjusted_prior"):
            continue
        block = baselines[name]
        probs = dict(block["predictions"])
        add_forecast(f"{name}:with_edit:unadapted", name, "baseline", "with_edit", "unadapted", probs)

    calibration_params = {}
    model_meta = {}
    for name in sorted(models):
        recs = models[name]["records"]
        model_meta[name] = {
            "path": models[name]["path"], "sha256": models[name]["sha256"],
            "rows": models[name]["coverage"], "expected": models[name]["expected"],
            "failures": models[name]["failures"],
            "latency": {"with_edit": _model_latency(recs, "with_edit"),
                        "without_edit": _model_latency(recs, "without_edit")},
            "meta": models[name]["meta"],
        }
        for variant in ("with_edit", "without_edit"):
            probs = {pid: rec[variant] for pid, rec in recs.items()}
            add_forecast(f"{name}:{variant}:unadapted", name, "model", variant, "unadapted", probs,
                         latency=model_meta[name]["latency"][variant])
            calibrated, params = cross_fit_calibrate(rows, probs)
            add_forecast(f"{name}:{variant}:calibrated", name, "model", variant, "calibrated", calibrated,
                         latency=model_meta[name]["latency"][variant])
            calibration_params[f"{name}:{variant}"] = params

    supervised_by_variant = {}
    if "supervised_kev_4b:with_edit:unadapted" in forecasts:
        supervised_by_variant["with_edit"] = decide(
            rows, forecasts["supervised_kev_4b:with_edit:unadapted"]["probs"])["actions"]
    utility_references = {}
    for ref_name in ("task_training_mean", "supervised_kev_4b"):
        key = f"{ref_name}:with_edit:unadapted"
        if key in forecasts:
            utility_references[ref_name] = decide(rows, forecasts[key]["probs"])["actions"]

    table = {}
    for key, fc in forecasts.items():
        ref_actions = supervised_by_variant.get(fc["variant"]) if fc["source"] != "supervised_kev_4b" else None
        summary = _forecast_summary(rows, fc["probs"], supervised_actions=ref_actions,
                                    utility_references=utility_references,
                                    draws=bootstrap_draws, seed=bootstrap_seed)
        summary.update({
            "source": fc["source"], "kind": fc["kind"], "variant": fc["variant"],
            "calibration_stage": fc["calibration"], "latency": fc.get("latency"),
        })
        # do not keep the full per-row action map in the aggregate table
        summary["decisions"] = {k: v for k, v in summary["decisions"].items() if k != "actions"}
        table[key] = summary

    contrasts = {}
    for name in sorted(models):
        for stage in ("unadapted", "calibrated"):
            ka = f"{name}:with_edit:{stage}"
            kb = f"{name}:without_edit:{stage}"
            if ka in forecasts and kb in forecasts:
                contrasts[f"{name}:{stage}:with_minus_without"] = _contrast_summary(
                    rows, forecasts[ka]["probs"], forecasts[kb]["probs"],
                    draws=bootstrap_draws, seed=bootstrap_seed)

    utility_reference_policies = {}
    for policy in ("run_all", "skip_all"):
        actions = _reference_policy_actions(rows, policy)
        utility_reference_policies[policy] = {
            **_utility_summary(rows, actions, reference_actions=utility_references,
                               draws=bootstrap_draws, seed=bootstrap_seed),
            "policy": policy,
            "actions": "run_keep on every supported row (retains its increment, charges one run)" if policy == "run_all"
                       else "skip every supported row (retains 0, charges 0)",
        }

    return {
        "schema": SCHEMA,
        "tier": "1 exploratory (development-only; this roster overlaps earlier selection and ranks nothing as a test)",
        "price_units": PRICE_UNITS,
        "bootstrap": {"draws": bootstrap_draws, "seed": bootstrap_seed,
                      "unit": "whole start within task, tasks equally",
                      "interval": "95% linear percentile"},
        "inputs": {"paths": input_meta["input_paths"], "sha256": input_meta["input_hashes"],
                   "train_rows": input_meta["train_rows"],
                   "train_rows_per_task": input_meta["train_rows_per_task"],
                   "rule_skipped_train_rows": input_meta["rule_skipped_train_rows"],
                   "increments": input_meta.get("increments")},
        "increments": input_meta.get("increments"),
        "roster": {"rows": len(rows), "starts": len(input_meta["starts"]),
                   "tasks": input_meta["tasks"], "fold_counts": input_meta["fold_counts"],
                   "task_counts": input_meta["task_counts"],
                   "starts_by_fold": {str(f): len({r["root_id"] for r in rows if r["fold"] == f}) for f in (0, 1, 2)},
                   "audited_increment_rows": sum(1 for r in rows if _known_increment(r)),
                   "audited_increment_rows_by_task": _counts_by_task([r for r in rows if _known_increment(r)]),
                   "audit_eligible_rows_by_task": _counts_by_task([r for r in rows if _known_increment(r)])},
        "utility_definition": UTILITY_DEFINITION,
        "utility_reference_policies": utility_reference_policies,
        "baseline_availability": list(baseline_availability),
        "models": model_meta,
        "missing_models": dict(sorted((missing_models or {}).items())),
        "invalid_runs_refused": dict(INVALID_DIGESTS),
        "calibration": {
            "definition": "per model/variant and grouped fold, one temperature on the 11 effect bins and one "
                          "logit shift for bin 0 fitted by soft-label cross-entropy on the rows of the other "
                          "folds only (whole starts); with and without edit each have their own fit",
            "parameters": calibration_params,
        },
        "table": table,
        "contrasts_with_minus_without": contrasts,
    }


def build_baseline_availability(rows, input_meta, external_vectors: Mapping[str, dict],
                                expected_names: Sequence[str], missing_reasons: Mapping[str, str]) -> list[dict]:
    out = []
    names = list(expected_names)
    for n in list(BASELINE_ORDER) + list(external_vectors) + list(missing_reasons):
        if n not in names:
            names.append(n)
    for name in names:
        if name == "task_training_mean":
            vec = input_meta.get("task_training_mean_vec", {})
            preds = {r["proposal_id"]: list(vec[r["task"]]) for r in rows if r["task"] in vec}
            status = "exact" if len(preds) == len(rows) else ("partial" if preds else "missing")
            out.append({"name": name, "status": status, "rows": len(preds), "expected": len(rows),
                        "path": input_meta["input_paths"]["train.targets.jsonl"],
                        "sha256": input_meta["input_hashes"]["train.targets.jsonl"],
                        "vector_sha256": _vector_digest(preds) if preds else None,
                        "note": "per-task mean of the 757 training soft targets (inert rows included)"})
        elif name == "rule_adjusted_prior":
            vec = input_meta.get("rule_adjusted_prior_vec", {})
            preds = {r["proposal_id"]: list(vec[r["task"]]) for r in rows if r["task"] in vec}
            status = "exact" if len(preds) == len(rows) else ("partial" if preds else "missing")
            same = preds == {r["proposal_id"]: list(input_meta["task_training_mean_vec"][r["task"]])
                             for r in rows if r["task"] in input_meta.get("task_training_mean_vec", {})}
            out.append({"name": name, "status": status, "rows": len(preds), "expected": len(rows),
                        "path": input_meta["input_paths"]["train.targets.jsonl"],
                        "sha256": input_meta["input_hashes"]["train.targets.jsonl"],
                        "vector_sha256": _vector_digest(preds) if preds else None,
                        "note": "task mean after rule skips with bin 0 zeroed; identical to task_training_mean "
                                "on this all-material roster" if same else
                                "task mean after rule skips with bin 0 zeroed"})
        elif name in external_vectors:
            block = external_vectors[name]
            status = "exact" if set(block["predictions"]) == {r["proposal_id"] for r in rows} else (
                "partial" if block["predictions"] else "missing")
            out.append({"name": name, "status": status, "rows": block["coverage"], "expected": len(rows),
                        "path": block["path"], "sha256": block["sha256"],
                        "vector_sha256": block["vector_sha256"], "note": "provided vector file"})
        else:
            out.append({"name": name, "status": "missing", "rows": 0, "expected": len(rows),
                        "path": None, "sha256": None, "vector_sha256": None,
                        "note": missing_reasons.get(name, "no vector for exactly these rows supplied")})
    return out


def parse_pairs(items: Sequence[str] | None, what: str) -> dict[str, str]:
    out = {}
    for item in items or ():
        if "=" not in item:
            raise M1TableError(f"{what} must be name=value, got {item!r}")
        name, val = item.split("=", 1)
        if not name or name in out:
            raise M1TableError(f"{what}: invalid or duplicate name {name!r}")
        out[name] = val
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dev-inputs", required=True, type=Path)
    ap.add_argument("--dev-targets", required=True, type=Path)
    ap.add_argument("--folds", required=True, type=Path)
    ap.add_argument("--train-targets", required=True, type=Path)
    ap.add_argument("--model", action="append", default=[], help="name=rows.jsonl (repeatable)")
    ap.add_argument("--vector", action="append", default=[], help="baseline=vector.jsonl (repeatable)")
    ap.add_argument("--expected-baseline", action="append", default=None)
    ap.add_argument("--missing-baseline", action="append", default=[], help="name=reason")
    ap.add_argument("--missing-model", action="append", default=[], help="name=reason")
    ap.add_argument("--expected-sha256", action="append", default=[], help="path_or_name=sha256")
    ap.add_argument("--expected-rows", type=int, default=181)
    ap.add_argument("--increments-dir", type=Path, default=None)
    ap.add_argument("--expected-increments-sha256", default=None)
    ap.add_argument("--expected-increments-manifest-sha256", default=None)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--bootstrap-draws", type=int, default=BOOTSTRAP_DRAWS)
    ap.add_argument("--bootstrap-seed", type=int, default=BOOTSTRAP_SEED)
    args = ap.parse_args(argv)
    if args.out.exists():
        print(f"STOP: output already exists: {args.out}")
        return 2
    try:
        model_paths = parse_pairs(args.model, "--model")
        vector_paths = parse_pairs(args.vector, "--vector")
        missing_baseline = parse_pairs(args.missing_baseline, "--missing-baseline")
        missing_model = parse_pairs(args.missing_model, "--missing-model")
        expected_hashes = parse_pairs(args.expected_sha256, "--expected-sha256")
        input_meta = load_inputs(
            args.dev_inputs, args.dev_targets, args.folds, args.train_targets,
            expected_rows=args.expected_rows, increments_dir=args.increments_dir,
            expected_increments_sha256=args.expected_increments_sha256,
            expected_increments_manifest_sha256=args.expected_increments_manifest_sha256)
        rows = input_meta["rows"]
        models = {}
        for name, path in sorted(model_paths.items()):
            models[name] = load_model_rows(name, path, rows, expected_sha256=expected_hashes.get(f"model:{name}"))
        baselines = {}
        for name, path in sorted(vector_paths.items()):
            baselines[name] = load_vector_file(path, rows, expected_sha256=expected_hashes.get(f"vector:{name}"))
        expected_baseline = args.expected_baseline if args.expected_baseline is not None else list(BASELINE_ORDER)
        availability = build_baseline_availability(rows, input_meta, baselines,
                                                   expected_baseline, missing_baseline)
        result = build_table(rows, input_meta, models, baselines,
                             baseline_availability=availability, missing_models=missing_model,
                             bootstrap_draws=args.bootstrap_draws, bootstrap_seed=args.bootstrap_seed)
    except Exception as exc:  # noqa: BLE001 - fail closed with a readable refusal
        print(f"STOP: {exc}")
        return 2
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
    print(json.dumps({
        "out": str(args.out), "roster_rows": result["roster"]["rows"],
        "forecasts": len(result["table"]),
        "models": sorted(result["models"]), "baselines": [b["name"] + ":" + b["status"] for b in result["baseline_availability"]],
        "contrasts": sorted(result["contrasts_with_minus_without"]),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
