"""Synthetic tests for the cleared fold rows materializer (local/20261216-10)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from r1.c3 import analysis_guard, grouped_dev_audit as G, kev_fold_inputs as K
from r1.c3 import kev_fold_materialize as M, p3_split, release


def _split():
    split = p3_split.load(p3_split.DEFAULT_PATH)
    return split, split["t0"]["nodes"]


def _write_folds(path: Path, roots, *, replace_first=None):
    roots = list(roots)
    if replace_first is not None:
        roots[0] = replace_first
    by_task = {}
    for inst in roots:
        by_task.setdefault(inst.split("__s", 1)[0], []).append(inst)
    rows, folds = [], []
    for fold in range(3):
        members = []
        for task, insts in sorted(by_task.items()):
            insts = sorted(insts)
            assert len(insts) == 9
            chosen = insts[fold::3]
            assert len(chosen) == 3
            members += chosen
            for inst in chosen:
                rows.append({"root_id": inst, "task": task, "p3_split": "train",
                             "fold": fold, "seed": int(inst.rsplit("__s", 1)[1])})
        folds.append({"fold": fold, "roots": sorted(members), "root_count": len(members)})
    doc = {"schema": "paperb_grouped_dev_audit/v1", "fold_count": 3,
           "rule": G.FOLD_RULE, "folds": folds, "roots": rows}
    raw = (json.dumps(doc, sort_keys=True) + "\n").encode()
    path.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest(), doc


def make_fixture(base: Path):
    split, nodes = _split()
    assign = p3_split.assignment(split)
    tasks = sorted(nodes)
    roots = []
    for task in tasks:
        roots += list(nodes[task]["train"]) + list(nodes[task]["dev"])
    assert len(roots) == 72
    rows_by_source = {"sweep1": [], "sweep2": []}
    labels = {"sweep1": [], "sweep2": []}
    for root_i, inst in enumerate(roots):
        node = inst.split("__s", 1)[0]
        for source in ("sweep1", "sweep2"):
            for mode_i, mode in enumerate(("append_only_summary", "none")):
                for local_b in range(1, 6):
                    b = local_b + 10 * mode_i
                    pid = f"{source}:{inst}:t{b:03d}"
                    features = {"budget_index": b, "keeps_so_far": 1.0, "trials_since_keep": 1.0,
                                "recorded_gain_z": 0.1, "budget_frac_left": 0.5,
                                "memory_on": 1.0 if mode != "none" else 0.0, "invalid_so_far": 0.0,
                                "active_equals_incumbent": 0.0, "active_seen_before": 0.0}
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
                    row = {"proposal_id": pid, "instance": inst, "node": node,
                           "source": f"c3_syn_{mode}", "memory_mode": mode,
                           "budget_index": b, "sigma_node": 0.005, "sigma_cmp": 0.005,
                           "current_best_before": 0.5, "decision": decision,
                           "noop": noop, "duplicate": duplicate,
                           "delta_hat": 0.01 if decision == "kept" else -0.01,
                           "metric": 0.51 if decision == "kept" else 0.49,
                           "features": features}
                    rows_by_source[source].append(row)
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
    paths = {}
    for source in ("sweep1", "sweep2"):
        tdir = base / f"table_{source}"
        tdir.mkdir(parents=True)
        (tdir / "proposals.jsonl").write_bytes(
            b"".join((json.dumps(r) + "\n").encode() for r in rows_by_source[source]))
        (tdir / "build.json").write_text('{"label": "EVIDENCE"}\n')
        rdir = base / f"release_{source}" / source / "traindev"
        rdir.mkdir(parents=True)
        (rdir / "RECEIPT.json").write_text(json.dumps({
            "stage": "traindev", "source": source, "counts": {"evaluation_rows": 0}}))
        (rdir / "label_block.traindev.jsonl").write_text(
            "".join(json.dumps(r) + "\n" for r in labels[source]))
        paths[source] = {"table": tdir, "release": base / f"release_{source}",
                         "receipt": hashlib.sha256((rdir / "RECEIPT.json").read_bytes()).hexdigest(),
                         "index": base / "index.json", "paper_root": base,
                         "classification": None}
    folds = base / "folds.json"
    sha, doc = _write_folds(folds, roots)
    return {"paths": paths, "labels": labels, "roots": roots, "folds": folds,
            "folds_sha": sha, "folds_doc": doc}


@pytest.fixture
def patched(monkeypatch):
    calls = {"guard": 0, "labels": []}

    def fake_guard(table_dir, *extra):
        calls["guard"] += 1
        return None

    def fake_labels(release_root, source, *, receipt_sha256=None):
        calls["labels"].append((source, receipt_sha256))
        rdir = Path(release_root) / source / "traindev"
        rows = [json.loads(x) for x in (rdir / "label_block.traindev.jsonl").read_text().splitlines() if x.strip()]
        receipt = json.loads((rdir / "RECEIPT.json").read_text())
        return rows, receipt

    monkeypatch.setattr(analysis_guard, "guard_table", fake_guard)
    monkeypatch.setattr(release, "traindev_labels", fake_labels)
    return calls


def _prompt_replay(**kw):
    def replay(cfg, wanted, tokenizers):
        return ({pid: {"state": "Node: synthetic\nHistory (oldest first):\n(none)",
                       "proposal": "Edit: x", "question": "q", "options": [str(i) for i in range(12)]}
                 for pid in wanted}, {"stub": True, "wanted": len(wanted)})
    return replay


def test_materialize_rows_fields_prompts_and_build_integration(tmp_path, patched, monkeypatch):
    fx = make_fixture(tmp_path / "fixture")
    monkeypatch.setattr(K, "FOLDS_SHA256", fx["folds_sha"])
    out = tmp_path / "rows"
    result = M.materialize(fx["paths"]["sweep1"], fx["paths"]["sweep2"], fx["folds"], out,
                           tokenizers=None, prompt_replay=_prompt_replay())
    assert result["rows"] == 72 * 2 * 2 * 5 == 1440
    assert result["roots"] == 72
    assert patched["guard"] == 2
    assert [s for s, _ in patched["labels"]] == ["sweep1", "sweep2"]
    rows = [json.loads(line) for line in (out / "rows.jsonl").read_text().splitlines()]
    assert len(rows) == 1440
    for row in rows:
        assert set(row) == set(M.ROWS_FIELDS)
        assert row["root_id"] in set(fx["roots"])
        assert row["task"] == row["root_id"].split("__s", 1)[0]
        assert row["prompt"] and set(row["prompt"]) == {"state", "proposal", "question", "options"}
        assert len(row["prompt"]["options"]) == 12
        assert row["features"]["keeps_so_far"] == 1.0
        if row["noop"]:
            assert row["soft"] == [1.0] + [0.0] * 11 and row["label_kind"] == "rule_noop"
        elif row["duplicate"]:
            assert row["soft"] is None and row["label_kind"] is None
        else:
            assert row["soft"] is not None and len(row["soft"]) == 12
            assert abs(sum(row["soft"]) - 1.0) < 1e-9
    manifest = json.loads((out / "materialization_manifest.json").read_text())
    assert manifest["rows_sha256"] == hashlib.sha256((out / "rows.jsonl").read_bytes()).hexdigest()
    assert manifest["readers"]["table"].startswith("grouped_dev_audit.read_table_train_dev")
    assert manifest["readers"]["labels"].startswith("grouped_dev_audit.read_labels_train_dev")
    # Both commands together: the rows bundle feeds kev_fold_inputs build.
    doc, fold_of, by_fold = K.load_folds(fx["folds"])
    summary = K.build_fold_inputs(rows, doc, fold_of, by_fold, tmp_path / "fold_inputs")
    assert summary["total_fits"] == 27
    assert (tmp_path / "fold_inputs" / "fold-0" / "sft.jsonl").is_file()


def test_materialize_refuses_root_outside_72_and_missing_prompt(tmp_path, patched, monkeypatch):
    fx = make_fixture(tmp_path / "fixture")
    bad_folds = tmp_path / "bad_folds.json"
    root0 = fx["roots"][0]
    fake = root0.split("__s", 1)[0] + "__s99999"
    sha, _ = _write_folds(bad_folds, fx["roots"], replace_first=fake)
    monkeypatch.setattr(K, "FOLDS_SHA256", sha)
    with pytest.raises(M.MaterializeError, match="outside the 72"):
        M.materialize(fx["paths"]["sweep1"], fx["paths"]["sweep2"], bad_folds, tmp_path / "bad_out",
                      prompt_replay=_prompt_replay())
    assert not (tmp_path / "bad_out").exists()

    monkeypatch.setattr(K, "FOLDS_SHA256", fx["folds_sha"])
    def short_replay(cfg, wanted, tokenizers):
        prompts, meta = _prompt_replay()(cfg, wanted, tokenizers)
        prompts.pop(wanted[0])
        return prompts, meta
    with pytest.raises(M.MaterializeError, match="prompt replay lacks"):
        M.materialize(fx["paths"]["sweep1"], fx["paths"]["sweep2"], fx["folds"], tmp_path / "missing_out",
                      prompt_replay=short_replay)
    # wrong folds pin and existing output directory refuse
    monkeypatch.setattr(K, "FOLDS_SHA256", "0" * 64)
    with pytest.raises(M.MaterializeError, match="folds refused"):
        M.materialize(fx["paths"]["sweep1"], fx["paths"]["sweep2"], fx["folds"], tmp_path / "badpin",
                      prompt_replay=_prompt_replay())
    monkeypatch.setattr(K, "FOLDS_SHA256", fx["folds_sha"])
    out = tmp_path / "existing"
    out.mkdir()
    with pytest.raises(M.MaterializeError, match="exists"):
        M.materialize(fx["paths"]["sweep1"], fx["paths"]["sweep2"], fx["folds"], out,
                      prompt_replay=_prompt_replay())
