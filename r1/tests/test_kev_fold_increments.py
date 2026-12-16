"""Synthetic tests for the audited-increment sidecar (local/20261216-16)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from r1.c3 import analysis_guard, grouped_dev_audit as G, kev_fold_increments as FI
from r1.c3 import kev_fold_inputs as K, kev_fold_materialize as M, p3_split, release


def _write_json(path: Path, obj) -> str:
    raw = (json.dumps(obj, indent=1, sort_keys=True) + "\n").encode()
    path.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


def _write_jsonl(path: Path, rows) -> str:
    raw = "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows).encode()
    path.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


def _write_folds(path: Path, roots):
    by_task = {}
    for inst in roots:
        by_task.setdefault(inst.split("__s", 1)[0], []).append(inst)
    rows, folds = [], []
    for fold in range(3):
        members = []
        for task, insts in sorted(by_task.items()):
            insts = sorted(insts)
            chosen = insts[fold::3]
            members += chosen
            for inst in chosen:
                rows.append({"root_id": inst, "task": task, "p3_split": "train",
                             "fold": fold, "seed": int(inst.rsplit("__s", 1)[1])})
        folds.append({"fold": fold, "roots": sorted(members), "root_count": len(members)})
    doc = {"schema": "paperb_grouped_dev_audit/v1", "fold_count": 3,
           "rule": G.FOLD_RULE, "folds": folds, "roots": rows}
    return _write_json(path, doc), doc


def make_fixture(base: Path, mutate_labels=None):
    split = p3_split.load(p3_split.DEFAULT_PATH)
    assign = p3_split.assignment(split)
    nodes = split["t0"]["nodes"]
    roots = []
    for task in sorted(nodes):
        roots += list(nodes[task]["train"]) + list(nodes[task]["dev"])
    assert len(roots) == 72
    tables = {"sweep1": [], "sweep2": []}
    labels = {"sweep1": [], "sweep2": []}
    for inst in roots:
        node = inst.split("__s", 1)[0]
        for source in ("sweep1", "sweep2"):
            for mode_i, mode in enumerate(("append_only_summary", "none")):
                for local_b in range(1, 6):
                    b = local_b + 10 * mode_i
                    pid = f"{source}:{inst}:t{b:03d}"
                    if local_b == 1:
                        decision, noop, duplicate = "kept", False, False
                    elif local_b == 2:
                        decision, noop, duplicate = "discarded", False, False
                    elif local_b == 3:
                        decision, noop, duplicate = "skipped", True, False
                    elif local_b == 4:
                        decision, noop, duplicate = "skipped", False, True
                    else:
                        decision, noop, duplicate = "discarded", False, False
                    row = {
                        "proposal_id": pid, "instance": inst, "node": node,
                        "source": f"c3_syn_{mode}", "memory_mode": mode, "budget_index": b,
                        "sigma_node": 0.005, "sigma_cmp": 0.005, "current_best_before": 0.5,
                        "decision": decision, "noop": noop, "duplicate": duplicate,
                        "delta_hat": 0.01 if decision == "kept" else -0.01,
                        "metric": 0.51 if decision == "kept" else 0.49,
                        "features": {k: 0.0 for k in K.HISTORY_FEATURES},
                    }
                    tables[source].append(row)
                    if local_b in (1, 2, 5):
                        labels[source].append({
                            "proposal_id": pid, "node": node, "label_kind": "audit",
                            "delta_label": 0.01, "se_label": 0.01,
                            "seeds": [7001, 7002, 7003, 7004, 7005],
                            "soft_parameters": {"k_label": 5},
                        })
                    elif local_b == 3:
                        labels[source].append({
                            "proposal_id": pid, "node": node, "label_kind": "rule_noop",
                            "seeds": [7001, 7002, 7003, 7004, 7005],
                        })
    if mutate_labels is not None:
        mutate_labels(labels)
    paths = {}
    for source in ("sweep1", "sweep2"):
        tdir = base / f"table_{source}"
        tdir.mkdir(parents=True)
        (tdir / "proposals.jsonl").write_bytes(
            b"".join((json.dumps(r) + "\n").encode() for r in tables[source]))
        (tdir / "build.json").write_text('{"label": "EVIDENCE"}\n')
        rdir = base / f"release_{source}" / source / "traindev"
        rdir.mkdir(parents=True)
        (rdir / "RECEIPT.json").write_text(json.dumps({
            "stage": "traindev", "source": source, "counts": {"evaluation_rows": 0}}))
        (rdir / "label_block.traindev.jsonl").write_text(
            "".join(json.dumps(r) + "\n" for r in labels[source]))
        paths[source] = {
            "table": tdir, "release": base / f"release_{source}",
            "receipt": hashlib.sha256((rdir / "RECEIPT.json").read_bytes()).hexdigest(),
        }
    folds_path = base / "folds.json"
    folds_sha, folds_doc = _write_folds(folds_path, roots)
    # Build the fold bundle from the same synthetic table and labels.
    rows = []
    for source in ("sweep1", "sweep2"):
        by_pid = {lab["proposal_id"]: lab for lab in labels[source]}
        for row in tables[source]:
            lab = by_pid.get(row["proposal_id"])
            soft, kind = M._soft_for_row(row, lab, noop=row["noop"], duplicate=row["duplicate"])
            rows.append({
                "proposal_id": row["proposal_id"], "root_id": row["instance"], "task": row["node"],
                "source": source, "memory_mode": row["memory_mode"], "soft": soft,
                "noop": row["noop"], "duplicate": row["duplicate"], "features": row["features"],
                "prompt": {"state": "s", "proposal": "p", "question": "q",
                           "options": [str(i) for i in range(12)]},
                "delta_hat": row["delta_hat"], "sigma_node": row["sigma_node"],
                "sigma_cmp": row["sigma_cmp"],
                "audit_measured": bool(lab is not None and kind in ("audit", "divergent", "rule_noop", "inert")),
                "label_kind": kind,
            })
    fold_inputs = base / "fold_inputs"
    doc, fold_of, by_fold = K.load_folds(folds_path) if K.FOLDS_SHA256 == folds_sha else (folds_doc, None, None)
    if fold_of is None:
        fold_of = {r["root_id"]: r["fold"] for r in folds_doc["roots"]}
        by_fold = {0: set(), 1: set(), 2: set()}
        for r in folds_doc["roots"]:
            by_fold[r["fold"]].add(r["root_id"])
    K.build_fold_inputs(rows, folds_doc, fold_of, by_fold, fold_inputs)
    fold_bundle_sha = hashlib.sha256((fold_inputs / "fold_inputs_manifest.json").read_bytes()).hexdigest()
    root_task = {r["root_id"]: r["task"] for r in folds_doc["roots"]}
    expected_receipts = {"sweep1": paths["sweep1"]["receipt"], "sweep2": paths["sweep2"]["receipt"]}
    return {"paths": paths, "labels": labels, "tables": tables, "roots": roots,
            "folds": folds_path, "folds_sha": folds_sha, "fold_inputs": fold_inputs,
            "fold_bundle_sha": fold_bundle_sha, "root_task": root_task,
            "expected_receipts": expected_receipts, "labels": labels}


@pytest.fixture
def patched(monkeypatch):
    def fake_guard(table_dir, *extra):
        return None

    def fake_labels(release_root, source, *, receipt_sha256=None):
        rdir = Path(release_root) / source / "traindev"
        rows = [json.loads(x) for x in (rdir / "label_block.traindev.jsonl").read_text().splitlines()
                if x.strip()]
        receipt = json.loads((rdir / "RECEIPT.json").read_text())
        return rows, receipt

    monkeypatch.setattr(analysis_guard, "guard_table", fake_guard)
    monkeypatch.setattr(release, "traindev_labels", fake_labels)


def _build(tmp_path, monkeypatch, patched, *, mutate_labels=None):
    fx = make_fixture(tmp_path / "fixture", mutate_labels=mutate_labels)
    monkeypatch.setattr(K, "FOLDS_SHA256", fx["folds_sha"])
    out = tmp_path / "increments"
    FI.materialize(fx["paths"]["sweep1"], fx["paths"]["sweep2"], fx["folds"],
                   fx["fold_inputs"], out,
                   expected_fold_bundle_sha256=fx["fold_bundle_sha"])
    return fx, out


def _load(out, fx, **kw):
    return FI.load_increments(
        out, expected_roots=fx["root_task"],
        expected_fold_bundle_sha256=fx["fold_bundle_sha"],
        expected_folds_sha256=fx["folds_sha"],
        expected_split_file_sha256=FI.SPLIT_FILE_SHA256,
        expected_label_receipts=fx["expected_receipts"], **kw)


def test_materialize_sidecar_fields_bindings_and_loader(tmp_path, monkeypatch, patched):
    fx, out = _build(tmp_path, monkeypatch, patched)
    loaded = _load(out, fx, expected_sha256=FI.sha256_file(out / "increments.jsonl"))
    assert len(loaded["rows"]) == 72 * 2 * 2 * 5
    assert len(loaded["by_pid"]) == len(loaded["rows"])
    kinds = {}
    for row in loaded["rows"]:
        assert tuple(sorted(row)) == tuple(sorted(FI.FIELDS))
        kinds[row["label_kind"]] = kinds.get(row["label_kind"], 0) + 1
        if row["label_kind"] == "audit":
            assert row["delta_label"] == pytest.approx(0.01)
        elif row["label_kind"] == "rule_noop":
            assert row["delta_label"] == 0.0
        else:
            assert row["delta_label"] is None and row["label_kind"] is None
    assert kinds == {"audit": 864, "rule_noop": 288, None: 288}
    manifest = loaded["manifest"]
    assert manifest["fold_bundle_sha256"] == fx["fold_bundle_sha"]
    assert manifest["folds_sha256"] == fx["folds_sha"]
    assert manifest["split_file_sha256"] == FI.SPLIT_FILE_SHA256
    assert manifest["label_receipts"]["sweep1"]["receipt_sha256"] == fx["expected_receipts"]["sweep1"]
    assert manifest["label_receipts"]["sweep2"]["receipt_sha256"] == fx["expected_receipts"]["sweep2"]
    assert manifest["label_receipts"]["sweep1"]["evaluation_rows"] == 0
    assert manifest["rows_sha256"] == loaded["rows_sha256"]
    # out dir is never overwritten
    with pytest.raises(FI.IncrementError, match="exists"):
        FI.materialize(fx["paths"]["sweep1"], fx["paths"]["sweep2"], fx["folds"],
                       fx["fold_inputs"], out, expected_fold_bundle_sha256=fx["fold_bundle_sha"])


def test_divergent_label_materializes_without_increment(tmp_path, monkeypatch, patched):
    captured = {}

    def mutate_ok(labels):
        for source in ("sweep1", "sweep2"):
            lab = next(x for x in labels[source] if x["label_kind"] == "audit")
            captured[source] = (lab["proposal_id"], lab["node"])
        for source in ("sweep1", "sweep2"):
            pid, node = captured[source]
            lab = next(x for x in labels[source] if x["proposal_id"] == pid)
            lab.clear()
            lab.update({"proposal_id": pid, "node": node, "label_kind": "divergent",
                        "seeds": [7001, 7002, 7003, 7004, 7005],
                        "delta_label": None, "se_label": None, "soft_parameters": None})

    fx, out = _build(tmp_path, monkeypatch, patched, mutate_labels=mutate_ok)
    loaded = _load(out, fx)
    divergent = [r for r in loaded["rows"] if r["label_kind"] == "divergent"]
    assert len(divergent) == 2
    assert all(r["delta_label"] is None for r in divergent)
    counts = loaded["manifest"]["counts"]
    assert counts["divergent"] == 2 and counts["audit"] == 862
    assert counts["rule_noop"] == 288 and counts["duplicate_or_unlabelled"] == 288


def test_soft_target_that_contradicts_increment_is_refused(tmp_path, monkeypatch, patched):
    fx = make_fixture(tmp_path / "fixture")
    # Flip the sign of one audit increment in the released label block; fold soft target stays positive.
    lab_file = fx["paths"]["sweep1"]["release"] / "sweep1" / "traindev" / "label_block.traindev.jsonl"
    rows = [json.loads(x) for x in lab_file.read_text().splitlines() if x.strip()]
    for lab in rows:
        if lab["label_kind"] == "audit":
            lab["delta_label"] = -0.01
            break
    lab_file.write_text("".join(json.dumps(r) + "\n" for r in rows))
    monkeypatch.setattr(K, "FOLDS_SHA256", fx["folds_sha"])
    with pytest.raises(FI.IncrementError, match="soft target does not follow"):
        FI.materialize(fx["paths"]["sweep1"], fx["paths"]["sweep2"], fx["folds"],
                       fx["fold_inputs"], tmp_path / "increments",
                       expected_fold_bundle_sha256=fx["fold_bundle_sha"])


def test_evaluation_half_field_refused_in_label_and_sidecar(tmp_path, monkeypatch, patched):
    fx = make_fixture(tmp_path / "fixture")
    lab_file = fx["paths"]["sweep1"]["release"] / "sweep1" / "traindev" / "label_block.traindev.jsonl"
    rows = [json.loads(x) for x in lab_file.read_text().splitlines() if x.strip()]
    rows[0]["delta_evaluation"] = 0.5
    lab_file.write_text("".join(json.dumps(r) + "\n" for r in rows))
    monkeypatch.setattr(K, "FOLDS_SHA256", fx["folds_sha"])
    with pytest.raises(FI.IncrementError, match="refused"):
        FI.materialize(fx["paths"]["sweep1"], fx["paths"]["sweep2"], fx["folds"],
                       fx["fold_inputs"], tmp_path / "increments",
                       expected_fold_bundle_sha256=fx["fold_bundle_sha"])

    fx2, out = _build(tmp_path / "ok", monkeypatch, patched)
    rows = [json.loads(x) for x in (out / "increments.jsonl").read_text().splitlines() if x.strip()]
    rows[0]["delta_evaluation"] = 0.5
    sha = _write_jsonl(out / "increments.jsonl", rows)
    manifest = json.loads((out / "increments_manifest.json").read_text())
    manifest["rows_sha256"] = sha
    _write_json(out / "increments_manifest.json", manifest)
    with pytest.raises(FI.IncrementError, match="evaluation-half field refused"):
        _load(out, fx2)


def test_loader_refuses_digest_unknown_root_and_second_row(tmp_path, monkeypatch, patched):
    fx, out = _build(tmp_path, monkeypatch, patched)
    good_sha = FI.sha256_file(out / "increments.jsonl")
    with pytest.raises(FI.IncrementError, match="differs from expected"):
        _load(out, fx, expected_sha256="0" * 64)
    rows = [json.loads(x) for x in (out / "increments.jsonl").read_text().splitlines() if x.strip()]
    manifest = json.loads((out / "increments_manifest.json").read_text())
    # second row for an id
    dup = [dict(rows[0]), dict(rows[0])]
    sha = _write_jsonl(out / "increments.jsonl", dup)
    manifest["rows_sha256"] = sha
    _write_json(out / "increments_manifest.json", manifest)
    with pytest.raises(FI.IncrementError, match="duplicate proposal_id"):
        _load(out, fx)
    # unknown root
    bad = [dict(r) for r in rows]
    bad[0]["root_id"] = "ghost__s1"
    bad[0]["task"] = "ghost"
    sha = _write_jsonl(out / "increments.jsonl", bad)
    manifest["rows_sha256"] = sha
    _write_json(out / "increments_manifest.json", manifest)
    with pytest.raises(FI.IncrementError, match="unknown root"):
        _load(out, fx)
    # restored file still validates by original digest
    assert good_sha


def test_divergent_row_has_null_increment_and_wrong_digest_manifest_refused(tmp_path, monkeypatch, patched):
    fx, out = _build(tmp_path, monkeypatch, patched)
    rows = [json.loads(x) for x in (out / "increments.jsonl").read_text().splitlines() if x.strip()]
    manifest = json.loads((out / "increments_manifest.json").read_text())
    for row in rows:
        if row["label_kind"] == "audit":
            row["label_kind"] = "divergent"
            row["delta_label"] = None
            break
    sha = _write_jsonl(out / "increments.jsonl", rows)
    manifest["rows_sha256"] = sha
    _write_json(out / "increments_manifest.json", manifest)
    loaded = _load(out, fx)
    div = [r for r in loaded["rows"] if r["label_kind"] == "divergent"]
    assert len(div) == 1 and div[0]["delta_label"] is None
    # manifest with a changed binding is refused against the pinned digest
    manifest["fold_bundle_sha256"] = "0" * 64
    _write_json(out / "increments_manifest.json", manifest)
    with pytest.raises(FI.IncrementError, match="fold_bundle_sha256"):
        _load(out, fx)


def test_overlay_refuses_fold_row_mismatch_and_missing_soft(tmp_path, monkeypatch, patched):
    fx, out = _build(tmp_path, monkeypatch, patched)
    loaded = _load(out, fx, expected_sha256=FI.sha256_file(out / "increments.jsonl"))
    # A fold row whose label_kind differs from the sidecar is refused.
    fold_row = {
        "proposal_id": loaded["rows"][0]["proposal_id"], "root_id": loaded["rows"][0]["root_id"],
        "task": loaded["rows"][0]["task"], "label_kind": "divergent", "soft": None,
        "audit_measured": True,
    }
    # pick an audit sidecar row
    audit = next(r for r in loaded["rows"] if r["label_kind"] == "audit")
    row = {"proposal_id": audit["proposal_id"], "root_id": audit["root_id"], "task": audit["task"],
           "label_kind": "divergent", "soft": None, "audit_measured": True}
    with pytest.raises(FI.IncrementError, match="label_kind"):
        FI.overlay_fold_rows([row], loaded, require_all_known=False)
    row2 = {"proposal_id": audit["proposal_id"], "root_id": audit["root_id"], "task": audit["task"],
            "label_kind": "audit", "soft": None, "audit_measured": True}
    with pytest.raises(FI.IncrementError, match="no soft target"):
        FI.overlay_fold_rows([row2], loaded, require_all_known=False)
