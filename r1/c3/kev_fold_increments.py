"""Audited-increment sidecar for the §4F fold bundle (local/20261216-16, tier 2).

The fold rows bundle (``kev_fold_materialize``) carries the audited soft target
but drops the scalar audited increment.  This module writes a small sidecar
``increments.jsonl`` from the same cleared Sweep 1/2 train/dev readers and the
same 72 pinned roots, without changing the fold bundle or any of its digests:

    proposal_id, root_id, task, delta_label, label_kind

A ``divergent`` label has no increment (``delta_label`` is null).  A no-op
carries ``label_kind = "rule_noop"`` and ``delta_label = 0.0`` and follows the
frozen selector specification (skip with zero retained increment).  Duplicates
have no label row (``label_kind`` and ``delta_label`` are null).  The manifest
binds both label receipts, the P3 split digest, the folds digest and the fold
bundle attempt-4 manifest digest (244b37ed...).  Any evaluation-half field, an
unknown root, a second row for an id, or a soft target that does not follow
from ``delta_label`` by the released ``labels.soft_label`` is refused.

The loaders (``kev_fold_selector``, ``m1_table``) accept this sidecar by
digest; without it they behave exactly as before.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter
from pathlib import Path
from typing import Mapping, Sequence

from r1.c3 import arms_freeze, grouped_dev_audit as G, labels as LB, p3_split
from r1.c3 import kev_fold_inputs as K
from r1.c3 import kev_fold_materialize as M

SCHEMA = "paperb_kev_fold_increments/v1"
FIELDS = ("proposal_id", "root_id", "task", "delta_label", "label_kind")
LABEL_KINDS = (None, "audit", "divergent", "rule_noop", "inert")
EVAL_KEYS = frozenset({
    "delta_evaluation", "se_evaluation", "k_evaluation",
    "evaluation_block", "evaluation_rows", "y_eval",
})
# Pinned by compute/20261216-12 fold-bundle attempt 4 and the 16 Dec cleared inputs.
FOLD_BUNDLE_SHA256 = "244b37ed2231990960ba804a8e4e6d7b355d3d581d52bcbbcc1d002fc892ee86"
FOLDS_SHA256 = K.FOLDS_SHA256
SPLIT_FILE_SHA256 = p3_split.P3_SPLIT_SHA256
LABEL_RECEIPT_SHA256 = {
    "sweep1": "f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1",
    "sweep2": "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c",
}


class IncrementError(ValueError):
    """Fail-closed refusal for the audited-increment sidecar."""


def sha256_file(path: Path | str) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _finites(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def _read_json(path: Path) -> dict:
    try:
        doc = json.loads(Path(path).read_text())
    except Exception as exc:
        raise IncrementError(f"{path}: cannot read JSON ({exc})") from exc
    if not isinstance(doc, dict):
        raise IncrementError(f"{path}: JSON object required")
    return doc


def _read_jsonl(path: Path) -> list[dict]:
    out = []
    for lineno, line in enumerate(Path(path).read_text().splitlines(), 1):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except Exception as exc:
            raise IncrementError(f"{path}:{lineno}: invalid JSON ({exc})") from exc
        if not isinstance(obj, dict):
            raise IncrementError(f"{path}:{lineno}: JSON object required")
        out.append(obj)
    return out


def _close(a, b, tol: float = 1e-12) -> bool:
    return _finites(a) and _finites(b) and abs(float(a) - float(b)) <= tol


def _check_eval_fields(obj: Mapping, where: str) -> None:
    bad = sorted(k for k in obj if k in EVAL_KEYS or "evaluation" in str(k).lower()
                 or str(k).lower().startswith(("delta_eval", "se_eval", "k_eval")))
    if bad:
        raise IncrementError(f"{where}: evaluation-half field refused ({bad})")


def _load_fold_bundle(fold_inputs: Path, expected_sha256: str, root_task: Mapping[str, str],
                      fold_of: Mapping[str, int]) -> tuple[list[dict], dict]:
    root = Path(fold_inputs)
    manifest_path = root / "fold_inputs_manifest.json"
    if not manifest_path.is_file():
        raise IncrementError(f"{manifest_path}: missing fold inputs manifest")
    manifest_sha = sha256_file(manifest_path)
    if manifest_sha != expected_sha256:
        raise IncrementError(
            f"{manifest_path}: sha256 {manifest_sha} differs from expected fold bundle {expected_sha256}")
    manifest = _read_json(manifest_path)
    if manifest.get("schema") != K.SCHEMA:
        raise IncrementError(f"{manifest_path}: unexpected schema {manifest.get('schema')!r}")
    rows: list[dict] = []
    seen: set[str] = set()
    fold_manifests = {}
    heldout_hashes = {}
    for fold in (0, 1, 2):
        folder = root / f"fold-{fold}"
        fm_path = folder / "manifest.json"
        if not fm_path.is_file():
            raise IncrementError(f"{fm_path}: missing fold manifest")
        fm = _read_json(fm_path)
        if fm.get("schema") != K.SCHEMA or fm.get("fold") != fold:
            raise IncrementError(f"{fm_path}: unexpected fold manifest schema/fold")
        files = fm.get("files_sha256")
        if not isinstance(files, dict) or "heldout.jsonl" not in files:
            raise IncrementError(f"{fm_path}: files_sha256 must include heldout.jsonl")
        held = folder / "heldout.jsonl"
        if not held.is_file():
            raise IncrementError(f"{held}: missing held-out rows")
        got = sha256_file(held)
        if got != files["heldout.jsonl"]:
            raise IncrementError(f"{held}: sha256 {got} differs from fold manifest {files['heldout.jsonl']}")
        roots = fm.get("roots")
        if not isinstance(roots, dict) or not isinstance(roots.get("heldout"), list):
            raise IncrementError(f"{fm_path}: held-out roots required")
        expected_roots = sorted(r for r, f in fold_of.items() if f == fold)
        if sorted(roots["heldout"]) != expected_roots:
            raise IncrementError(f"{fm_path}: held-out roots differ from folds.json")
        for row in _read_jsonl(held):
            pid = row.get("proposal_id")
            root_id, task = row.get("root_id"), row.get("task")
            if not isinstance(pid, str) or not pid or pid in seen:
                raise IncrementError(f"{held}: invalid or duplicate proposal_id {pid!r}")
            seen.add(pid)
            if root_id not in root_task or root_task[root_id] != task:
                raise IncrementError(f"{held}: {pid}: root {root_id!r} / task {task!r} outside the 72 pinned roots")
            if fold_of.get(root_id) != fold:
                raise IncrementError(f"{held}: {pid}: root {root_id!r} is not in fold {fold}")
            rows.append(row)
        fold_manifests[str(fold)] = sha256_file(fm_path)
        heldout_hashes[str(fold)] = got
    if not rows:
        raise IncrementError("fold bundle carries no held-out rows")
    return rows, {"manifest_sha256": manifest_sha, "fold_manifests_sha256": fold_manifests,
                  "heldout_sha256": heldout_hashes}


def materialize(sweep1: Mapping, sweep2: Mapping, folds_path: Path | str,
                fold_inputs: Path | str, out_dir: Path | str, *, split=None,
                expected_fold_bundle_sha256: str = FOLD_BUNDLE_SHA256) -> dict:
    """Build the increments sidecar and manifest; ``out_dir`` must not exist."""
    out_dir = Path(out_dir)
    if out_dir.exists():
        raise IncrementError(f"{out_dir}: output directory exists (never overwritten)")
    try:
        folds_doc, fold_of, _by_fold = K.load_folds(Path(folds_path))
    except Exception as exc:
        raise IncrementError(f"folds refused: {exc}") from exc
    root_task = {item["root_id"]: item["task"] for item in folds_doc["roots"]}
    if len(root_task) != 72 or set(root_task) != set(fold_of):
        raise IncrementError("folds must define exactly 72 roots")
    try:
        fold_rows, fold_meta = _load_fold_bundle(Path(fold_inputs), expected_fold_bundle_sha256,
                                                 root_task, fold_of)
    except IncrementError:
        raise
    except Exception as exc:
        raise IncrementError(f"fold bundle refused ({exc})") from exc
    split_obj = split if split is not None else p3_split.load(p3_split.DEFAULT_PATH)
    assign = p3_split.assignment(split_obj)
    table_by_pid: dict[str, dict] = {}
    table_meta = {}
    labels_by_pid: dict[str, dict] = {}
    receipts = {}
    for source, cfg in (("sweep1", sweep1), ("sweep2", sweep2)):
        try:
            rows, tmeta = G.read_table_train_dev(Path(cfg["table"]), source, assign)
            labels, lmeta = G.read_labels_train_dev(Path(cfg["release"]), source, cfg["receipt"], assign)
        except Exception as exc:
            raise IncrementError(f"{source}: cleared reader refused ({exc})") from exc
        table_meta[source] = tmeta
        for row in rows:
            pid = row.get("proposal_id")
            if not isinstance(pid, str) or not pid or pid in table_by_pid:
                raise IncrementError(f"{source}: invalid or duplicate proposal_id {pid!r}")
            table_by_pid[pid] = row
        for lab in labels:
            _check_eval_fields(lab, f"{source} label {lab.get('proposal_id')!r}")
            pid = lab.get("proposal_id")
            if not isinstance(pid, str) or not pid or pid in labels_by_pid:
                raise IncrementError(f"{source}: invalid or duplicate label row {pid!r}")
            labels_by_pid[pid] = lab
        receipts[source] = {
            "receipt_path": lmeta["receipt_path"], "receipt_sha256": lmeta["receipt_sha256"],
            "label_block_path": lmeta["label_block_path"],
            "label_block_sha256": lmeta["label_block_sha256"], "label_rows": lmeta["label_rows"],
            "evaluation_rows": lmeta["evaluation_rows"],
        }
    fold_pids = {row["proposal_id"] for row in fold_rows}
    if fold_pids != set(table_by_pid):
        extra_fold = sorted(fold_pids - set(table_by_pid))[:3]
        missing_fold = sorted(set(table_by_pid) - fold_pids)[:3]
        raise IncrementError(
            f"fold bundle rows differ from the cleared table rows (extra {extra_fold}, missing {missing_fold})")
    unused_labels = sorted(set(labels_by_pid) - fold_pids)
    if unused_labels:
        raise IncrementError(f"label rows outside the fold bundle: {unused_labels[:3]}")
    out_rows: list[dict] = []
    for fold_row in sorted(fold_rows, key=lambda r: r["proposal_id"]):
        pid = fold_row["proposal_id"]
        row = table_by_pid[pid]
        root_id, task = row.get("instance"), row.get("node")
        if fold_row.get("root_id") != root_id or fold_row.get("task") != task:
            raise IncrementError(f"{pid}: fold row root/task differs from the table row")
        if not _finites(row.get("sigma_node")) or float(row["sigma_node"]) <= 0:
            raise IncrementError(f"{pid}: positive finite sigma_node required")
        noop = bool(arms_freeze.is_noop(row))
        duplicate = bool(arms_freeze.is_duplicate(row))
        label = labels_by_pid.get(pid)
        if duplicate and label is not None:
            raise IncrementError(f"{pid}: a within-campaign duplicate carries a label row")
        if noop and label is None:
            raise IncrementError(f"{pid}: a no-op without its rule_noop label row")
        if not noop and not duplicate and label is None:
            raise IncrementError(f"{pid}: non-inert proposal without its label row")
        try:
            expected_soft, kind = M._soft_for_row(row, label, noop=noop, duplicate=duplicate)
        except Exception as exc:
            raise IncrementError(f"{pid}: soft target refused ({exc})") from exc
        if fold_row.get("label_kind") != kind:
            raise IncrementError(
                f"{pid}: fold row label_kind {fold_row.get('label_kind')!r} differs from label {kind!r}")
        expected_measured = bool(label is not None and kind in ("audit", "divergent", "rule_noop", "inert"))
        if bool(fold_row.get("audit_measured", False)) != expected_measured:
            raise IncrementError(f"{pid}: fold row audit_measured differs from its label state")
        fold_soft = fold_row.get("soft")
        if expected_soft is None:
            if fold_soft is not None:
                raise IncrementError(f"{pid}: soft target does not follow from the increment (expected none)")
        else:
            if not isinstance(fold_soft, (list, tuple)) or len(fold_soft) != LB.N_BINS:
                raise IncrementError(f"{pid}: fold row lacks its 12-bin soft target")
            if any(not _close(a, b) for a, b in zip(fold_soft, expected_soft)):
                raise IncrementError(f"{pid}: soft target does not follow from the increment by labels.soft_label")
        if kind == "audit":
            dl = label.get("delta_label")
            if not _finites(dl):
                raise IncrementError(f"{pid}: audit label lacks a finite delta_label")
            delta_label = float(dl)
        elif kind == "divergent":
            if label.get("delta_label") is not None:
                raise IncrementError(f"{pid}: divergent label must have no increment")
            delta_label = None
        elif kind == "rule_noop":
            dl = label.get("delta_label")
            if dl is not None and not (_finites(dl) and float(dl) == 0.0):
                raise IncrementError(f"{pid}: rule_noop label must have delta_label 0.0 or null")
            delta_label = 0.0
        elif kind == "inert":
            delta_label = None
        else:
            delta_label = None
        out_rows.append({"proposal_id": pid, "root_id": root_id, "task": task,
                         "delta_label": delta_label, "label_kind": kind})
    if not out_rows:
        raise IncrementError("increments sidecar produced no rows")
    if {r["root_id"] for r in out_rows} != set(root_task):
        raise IncrementError("increments sidecar does not cover all 72 pinned roots")
    out_dir.mkdir(parents=True, mode=0o700, exist_ok=False)
    raw = "".join(json.dumps(r, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
                  for r in out_rows).encode()
    with (out_dir / "increments.jsonl").open("xb") as fh:
        fh.write(raw)
        fh.flush()
    counts = {
        "rows": len(out_rows), "roots": len({r["root_id"] for r in out_rows}),
        "audit": sum(1 for r in out_rows if r["label_kind"] == "audit"),
        "divergent": sum(1 for r in out_rows if r["label_kind"] == "divergent"),
        "rule_noop": sum(1 for r in out_rows if r["label_kind"] == "rule_noop"),
        "inert": sum(1 for r in out_rows if r["label_kind"] == "inert"),
        "duplicate_or_unlabelled": sum(1 for r in out_rows if r["label_kind"] is None),
        "with_increment": sum(1 for r in out_rows if r["delta_label"] is not None
                              and r["label_kind"] in ("audit", "rule_noop")),
        "by_task": dict(sorted(Counter(r["task"] for r in out_rows).items())),
    }
    manifest = {
        "schema": SCHEMA, "status": "MATERIALIZED",
        "fields": list(FIELDS),
        "rows_file": "increments.jsonl", "rows_sha256": hashlib.sha256(raw).hexdigest(),
        "folds_path": str(Path(folds_path)), "folds_sha256": K.FOLDS_SHA256,
        "split_file_sha256": p3_split.P3_SPLIT_SHA256,
        "fold_bundle_path": str(Path(fold_inputs)),
        "fold_bundle_sha256": fold_meta["manifest_sha256"],
        "fold_bundle": fold_meta,
        "label_receipts": receipts,
        "tables": {s: {"proposals_sha256": m["proposals_sha256"], "build_json_sha256": m["build_json_sha256"]}
                   for s, m in table_meta.items()},
        "counts": counts,
        "readers": {
            "table": "grouped_dev_audit.read_table_train_dev (P3 allowlist before decode)",
            "labels": "grouped_dev_audit.read_labels_train_dev -> release.traindev_labels",
            "soft_check": "r1.c3.labels.soft_label via kev_fold_materialize._soft_for_row",
            "forbidden_inputs_opened": [],
        },
        "no_overwrite": True,
    }
    mraw = (json.dumps(manifest, indent=1, sort_keys=True) + "\n").encode()
    with (out_dir / "increments_manifest.json").open("xb") as fh:
        fh.write(mraw)
        fh.flush()
    return {"schema": SCHEMA, "rows": counts["rows"], "roots": counts["roots"],
            "rows_sha256": manifest["rows_sha256"], "manifest_sha256": hashlib.sha256(mraw).hexdigest()}


def load_increments(path: Path | str, *, expected_sha256: str | None = None,
                    expected_manifest_sha256: str | None = None,
                    expected_roots: Mapping[str, str] | None = None,
                    expected_fold_bundle_sha256: str | None = None,
                    expected_folds_sha256: str | None = None,
                    expected_split_file_sha256: str | None = None,
                    expected_label_receipts: Mapping[str, str] | None = None) -> dict:
    """Load and validate the sidecar (directory or increments.jsonl path)."""
    path = Path(path)
    if path.is_dir():
        rows_path, manifest_path = path / "increments.jsonl", path / "increments_manifest.json"
    else:
        rows_path, manifest_path = path, path.parent / "increments_manifest.json"
    if not rows_path.is_file():
        raise IncrementError(f"{rows_path}: missing increments.jsonl")
    if not manifest_path.is_file():
        raise IncrementError(f"{manifest_path}: missing increments_manifest.json")
    manifest_sha = sha256_file(manifest_path)
    if expected_manifest_sha256 is not None and manifest_sha != expected_manifest_sha256:
        raise IncrementError(f"{manifest_path}: sha256 {manifest_sha} differs from expected {expected_manifest_sha256}")
    actual_sha = sha256_file(rows_path)
    if expected_sha256 is not None and actual_sha != expected_sha256:
        raise IncrementError(f"{rows_path}: sha256 {actual_sha} differs from expected {expected_sha256}")
    manifest = _read_json(manifest_path)
    if manifest.get("schema") != SCHEMA or manifest.get("status") != "MATERIALIZED":
        raise IncrementError(f"{manifest_path}: unexpected schema/status")
    if manifest.get("fields") != list(FIELDS):
        raise IncrementError(f"{manifest_path}: unexpected fields declaration")
    if manifest.get("rows_file") != "increments.jsonl":
        raise IncrementError(f"{manifest_path}: rows_file must be increments.jsonl")
    if manifest.get("rows_sha256") != actual_sha:
        raise IncrementError(f"{manifest_path}: rows_sha256 differs from increments.jsonl")
    folds_sha = expected_folds_sha256 if expected_folds_sha256 is not None else FOLDS_SHA256
    split_sha = expected_split_file_sha256 if expected_split_file_sha256 is not None else SPLIT_FILE_SHA256
    bundle_sha = expected_fold_bundle_sha256 if expected_fold_bundle_sha256 is not None else FOLD_BUNDLE_SHA256
    if manifest.get("folds_sha256") != folds_sha:
        raise IncrementError(f"{manifest_path}: folds_sha256 differs from the pinned folds digest")
    if manifest.get("split_file_sha256") != split_sha:
        raise IncrementError(f"{manifest_path}: split_file_sha256 differs from the pinned split digest")
    if manifest.get("fold_bundle_sha256") != bundle_sha:
        raise IncrementError(f"{manifest_path}: fold_bundle_sha256 differs from the expected fold bundle digest")
    receipts = manifest.get("label_receipts")
    if not isinstance(receipts, dict):
        raise IncrementError(f"{manifest_path}: label_receipts missing")
    want_receipts = expected_label_receipts if expected_label_receipts is not None else LABEL_RECEIPT_SHA256
    for source in ("sweep1", "sweep2"):
        block = receipts.get(source)
        if not isinstance(block, dict):
            raise IncrementError(f"{manifest_path}: label receipt for {source} missing")
        if block.get("receipt_sha256") != want_receipts[source]:
            raise IncrementError(f"{manifest_path}: {source} receipt digest differs from the pinned receipt")
        if not (isinstance(block.get("label_block_sha256"), str) and len(block["label_block_sha256"]) == 64):
            raise IncrementError(f"{manifest_path}: {source} label block digest missing")
        if block.get("evaluation_rows") != 0:
            raise IncrementError(f"{manifest_path}: {source} label receipt reports evaluation rows")
    rows = []
    by_pid: dict[str, dict] = {}
    for raw in _read_jsonl(rows_path):
        _check_eval_fields(raw, f"{rows_path}:{raw.get('proposal_id')!r}")
        if set(raw) != set(FIELDS):
            extra = sorted(set(raw) - set(FIELDS))
            missing = sorted(set(FIELDS) - set(raw))
            raise IncrementError(f"{rows_path}: row fields differ (extra {extra}, missing {missing})")
        pid, root_id, task = raw.get("proposal_id"), raw.get("root_id"), raw.get("task")
        if not isinstance(pid, str) or not pid or pid in by_pid:
            raise IncrementError(f"{rows_path}: invalid or duplicate proposal_id {pid!r}")
        if not isinstance(root_id, str) or not root_id or not isinstance(task, str) or not task:
            raise IncrementError(f"{pid}: root_id and task required")
        if expected_roots is not None:
            if root_id not in expected_roots:
                raise IncrementError(f"{pid}: unknown root {root_id!r}")
            if expected_roots[root_id] != task:
                raise IncrementError(f"{pid}: task {task!r} differs from the fold task {expected_roots[root_id]!r}")
        kind = raw.get("label_kind")
        if kind not in LABEL_KINDS:
            raise IncrementError(f"{pid}: unsupported label_kind {kind!r}")
        dl = raw.get("delta_label")
        if kind == "audit":
            if not _finites(dl):
                raise IncrementError(f"{pid}: audit label requires a finite delta_label")
            dl = float(dl)
        elif kind == "divergent":
            if dl is not None:
                raise IncrementError(f"{pid}: divergent label carries no increment")
        elif kind == "rule_noop":
            if dl is not None and not (_finites(dl) and float(dl) == 0.0):
                raise IncrementError(f"{pid}: rule_noop delta_label must be 0.0 or null")
            dl = 0.0 if dl is not None else None
        else:
            if dl is not None:
                raise IncrementError(f"{pid}: label_kind {kind!r} carries no increment")
        item = {"proposal_id": pid, "root_id": root_id, "task": task,
                "delta_label": None if dl is None else float(dl), "label_kind": kind}
        rows.append(item)
        by_pid[pid] = item
    return {"rows": rows, "by_pid": by_pid, "manifest": manifest,
            "manifest_sha256": manifest_sha, "rows_sha256": actual_sha,
            "path": str(rows_path), "manifest_path": str(manifest_path)}


def _inert_soft() -> list[float]:
    return [1.0] + [0.0] * (LB.N_BINS - 1)


def validate_against_row(inc: Mapping, row: Mapping, *, soft_key: str = "soft") -> None:
    """Check one sidecar row against its fold-row or target-row counterpart."""
    pid = inc["proposal_id"]
    if row.get("root_id") != inc["root_id"] or row.get("task") != inc["task"]:
        raise IncrementError(f"{pid}: sidecar root/task differs from the row")
    kind = inc["label_kind"]
    if "label_kind" in row and row.get("label_kind") != kind:
        raise IncrementError(f"{pid}: fold row label_kind {row.get('label_kind')!r} differs from sidecar {kind!r}")
    if row.get("duplicate") and kind is not None:
        raise IncrementError(f"{pid}: duplicate row carries label_kind {kind!r}")
    if row.get("noop") is False and kind == "rule_noop":
        raise IncrementError(f"{pid}: sidecar marks a rule_noop but the row is not a no-op")
    soft = row.get(soft_key) if soft_key in row else row.get("soft")
    if kind == "audit":
        if not _finites(inc["delta_label"]):
            raise IncrementError(f"{pid}: audit sidecar row lacks a finite delta_label")
        if soft is None:
            raise IncrementError(f"{pid}: audit sidecar row has no soft target on the row")
    elif kind == "divergent":
        if inc["delta_label"] is not None:
            raise IncrementError(f"{pid}: divergent sidecar row carries an increment")
        if soft_key == "soft" and soft is not None and not row.get("duplicate"):
            raise IncrementError(f"{pid}: divergent sidecar row has a soft target")
    elif kind == "rule_noop":
        if soft is not None:
            if not isinstance(soft, (list, tuple)) or len(soft) != LB.N_BINS or \
                    any(not _close(a, b) for a, b in zip(soft, _inert_soft())):
                raise IncrementError(f"{pid}: rule_noop soft target is not the inert vector")
    elif soft_key == "soft" and soft is not None and not row.get("duplicate") and not row.get("noop"):
        raise IncrementError(f"{pid}: unlabelled sidecar row carries a soft target")


def overlay_fold_rows(rows: Sequence[Mapping], increments: Mapping,
                      *, require_all_known: bool = True) -> tuple[list[dict], dict]:
    """Return copies of fold rows with sidecar increments overlaid."""
    by_pid = increments["by_pid"]
    row_pids = {r["proposal_id"] for r in rows}
    if require_all_known:
        missing = sorted(row_pids - set(by_pid))
        if missing:
            raise IncrementError(f"increments sidecar lacks fold rows: {missing[:3]}")
    out = []
    matched = Counter()
    for row in rows:
        pid = row["proposal_id"]
        inc = by_pid.get(pid)
        if inc is None:
            out.append(dict(row))
            continue
        validate_against_row(inc, row, soft_key="soft")
        new = dict(row)
        new["label_kind"] = inc["label_kind"]
        new["delta_label"] = inc["delta_label"]
        if inc["label_kind"] == "audit":
            new["audit_measured"] = True
        elif inc["label_kind"] == "divergent":
            new["delta_label"] = None
            new["audit_measured"] = bool(row.get("audit_measured", False))
        elif inc["label_kind"] == "rule_noop":
            new["noop"] = True
            new["delta_label"] = 0.0 if inc["delta_label"] is None else inc["delta_label"]
            new["audit_measured"] = bool(row.get("audit_measured", False))
        else:
            new["delta_label"] = None
            new["audit_measured"] = bool(row.get("audit_measured", False))
        matched[inc["label_kind"]] += 1
        out.append(new)
    meta = {"rows": len(rows), "matched_rows": int(sum(matched.values())), "sidecar_rows": len(by_pid),
            "matched_by_label_kind": {str(k): v for k, v in sorted(matched.items(), key=lambda kv: str(kv[0]))},
            "increments_path": increments["path"],
            "increments_manifest_sha256": increments["manifest_sha256"],
            "increments_rows_sha256": increments["rows_sha256"],
            "sidecar_bindings": {
                "fold_bundle_sha256": increments["manifest"].get("fold_bundle_sha256"),
                "folds_sha256": increments["manifest"].get("folds_sha256"),
                "split_file_sha256": increments["manifest"].get("split_file_sha256"),
                "label_receipts": increments["manifest"].get("label_receipts"),
            }}
    return out, meta


def _cfg_from_args(args, source: str) -> dict:
    return {
        "table": getattr(args, f"{source}_table"),
        "release": getattr(args, f"{source}_release"),
        "receipt": getattr(args, f"{source}_receipt"),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--folds", required=True, type=Path)
    ap.add_argument("--fold-inputs", required=True, type=Path)
    ap.add_argument("--expected-fold-bundle-sha256", default=FOLD_BUNDLE_SHA256)
    for src in ("sweep1", "sweep2"):
        ap.add_argument(f"--{src}-table", required=True, type=Path)
        ap.add_argument(f"--{src}-release", required=True, type=Path)
        ap.add_argument(f"--{src}-receipt", required=True)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args(argv)
    try:
        result = materialize(_cfg_from_args(args, "sweep1"), _cfg_from_args(args, "sweep2"),
                             args.folds, args.fold_inputs, args.out,
                             expected_fold_bundle_sha256=args.expected_fold_bundle_sha256)
    except (IncrementError, OSError, ValueError, KeyError) as exc:
        print(f"STOP: {exc}")
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
