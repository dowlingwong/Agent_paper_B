"""Synthetic-fixture tests for the grouped development audit collector (local/20261216-01)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from r1.c3 import analysis_guard, grouped_dev_audit as G, p3_split, release


def _split_nodes():
    split = p3_split.load(p3_split.DEFAULT_PATH)
    return split, split["t0"]["nodes"]


def make_fixture(base: Path):
    """Two tasks × nine train/dev roots × four campaigns × five rows."""
    split, nodes = _split_nodes()
    assign = p3_split.assignment(split)
    tasks = ["digits_mlp", "openml_breast_w"]
    roots = []
    for task in tasks:
        roots += list(nodes[task]["train"]) + list(nodes[task]["dev"])
    rows_by_source = {"sweep1": [], "sweep2": []}
    labels = {"sweep1": [], "sweep2": []}
    sentinel_values = []
    for root_i, inst in enumerate(roots):
        node = inst.split("__s", 1)[0]
        for source in ("sweep1", "sweep2"):
            for mode_i, mode in enumerate(("append_only_summary", "none")):
                for local_b in range(1, 6):
                    b = local_b + 10 * mode_i
                    pid = f"{source}:{inst}:t{b:03d}"
                    if local_b == 1:
                        decision, noop, seen, known = "kept", 0.0, 0.0, None
                    elif local_b == 2:
                        decision, noop, seen, known = "discarded", 0.0, 0.0, None
                    elif local_b == 3:
                        decision, noop, seen, known = "skipped", 1.0, 0.0, None
                    elif local_b == 4:
                        decision, noop, seen, known = "skipped", 0.0, 1.0, 0.5
                    else:
                        decision, noop, seen, known = "skipped", 0.0, 0.0, None
                    row = {
                        "proposal_id": pid, "instance": inst, "node": node, "source": source,
                        "memory_mode": mode, "budget_index": b,
                        "current_best_before": 0.5 + 0.01 * root_i,
                        "incumbent_hash": f"{inst}-inc-{local_b}", "candidate_hash": f"{inst}-cand-{local_b}",
                        "decision": decision,
                        "features": {"active_equals_incumbent": noop, "active_seen_before": seen},
                    }
                    if known is not None:
                        row["known_metric"] = known
                    rows_by_source[source].append(row)
                    if local_b in (1, 2):
                        kind = "audit"
                    elif local_b == 3:
                        kind = "rule_noop"
                    else:
                        kind = None
                    if kind:
                        val = (0.987654321 if (root_i == 0 and source == "sweep1" and mode_i == 0 and local_b == 1)
                               else 0.001 * local_b)
                        sentinel_values.append(val)
                        labels[source].append({
                            "proposal_id": pid, "node": node, "label_kind": kind,
                            "delta_label": val, "se_label": 0.01, "seeds": [7001, 7002, 7003, 7004, 7005],
                            "soft_parameters": {"k_label": 5},
                        })
    paths = {}
    for source in ("sweep1", "sweep2"):
        tdir = base / f"table_{source}"
        tdir.mkdir(parents=True)
        raw = b"".join((json.dumps(r) + "\n").encode() for r in rows_by_source[source])
        # A P3-test line whose JSON body is malformed and carries a sentinel; it must be skipped un-decoded.
        raw += (b'{"instance": "' + nodes["digits_mlp"]["test"][0].encode() + b'", "BODY_SENTINEL_NOT_JSON": [')
        (tdir / "proposals.jsonl").write_bytes(raw)
        (tdir / "build.json").write_text('{"label": "EVIDENCE"}\n')
        rdir = base / f"release_{source}" / source / "traindev"
        rdir.mkdir(parents=True)
        (rdir / "RECEIPT.json").write_text(json.dumps({"stage": "traindev", "source": source,
                                                        "counts": {"evaluation_rows": 0}}))
        (rdir / "label_block.traindev.jsonl").write_text(
            "".join(json.dumps(r) + "\n" for r in labels[source]))
        paths[source] = {
            "table": tdir, "release": base / f"release_{source}", "receipt": hashlib.sha256(
                (rdir / "RECEIPT.json").read_bytes()).hexdigest(),
        }
    return {"paths": paths, "labels": labels, "split": split, "nodes": nodes, "roots": roots,
            "sentinel_values": sentinel_values, "test_instance": nodes["digits_mlp"]["test"][0]}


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


def _collect(fx, out, checkout="a" * 40):
    pw = fx["paths"]
    return G.collect(
        ("sweep1", pw["sweep1"]["table"], pw["sweep1"]["release"], pw["sweep1"]["receipt"]),
        ("sweep2", pw["sweep2"]["table"], pw["sweep2"]["release"], pw["sweep2"]["receipt"]),
        out, split=fx["split"], checkout_sha=checkout,
    )


def test_collect_groups_folds_counts_and_hashes(tmp_path, patched):
    base = tmp_path / "fixture"
    base.mkdir()
    fx = make_fixture(base)
    out = tmp_path / "out1"
    result = _collect(fx, out)
    assert patched["guard"] == 2
    assert [s for s, _ in patched["labels"]] == ["sweep1", "sweep2"]
    manifest = json.loads((out / "manifest.json").read_text())
    folds = json.loads((out / "folds.json").read_text())
    counts = json.loads((out / "counts.json").read_text())
    assert manifest["checkout_commit"] == "a" * 40
    assert manifest["split_file"]["sha256"] == G.SPLIT_FILE_SHA256
    assert len(manifest["roots"]) == 18
    by_id = {r["root_id"]: r for r in manifest["roots"]}
    for root in manifest["roots"]:
        inst = root["root_id"]
        assert root["task"] == inst.split("__s", 1)[0]
        assert root["p3_split"] in ("train", "dev")
        assert root["split_seed"] == root["training_seed"] == root["instance_seed"]
        assert len(root["campaigns"]) == 4
        assert root["campaigns"][0]["parent_run"] is None
        assert root["campaigns"][0]["checkpoint_hashes"] is None
        assert root["descendants"]["linked_group_count"] == 5
        assert root["action_support"]["run_keep"] == {"total": 4, "label_rows": 4,
                                                      "measured_known": 4, "measured_unknown": 0}
        assert root["action_support"]["run_discard"] == {"total": 4, "label_rows": 4,
                                                         "measured_known": 4, "measured_unknown": 0}
        assert root["action_support"]["skip"] == {"total": 12, "label_rows": 4,
                                                  "measured_known": 8, "measured_unknown": 4}
    # grouping: two tasks, 6 train + 3 dev roots each; three folds of three per task
    assert counts["independent_roots"] == 18
    assert counts["roots_by_p3_split"] == {"dev": 6, "train": 12}
    assert counts["overall_action_support"]["skip"]["total"] == 216
    assert counts["overall_action_support"]["run_keep"]["measured_known"] == 72
    assert counts["overall_action_support"]["skip"]["measured_unknown"] == 72
    assert sum(t["edits"] for t in counts["tasks"].values()) == 360
    assert all(v == 0 for v in counts["frozen_out_of_fold_forecasts"]["available_for_planned_folds"].values())
    assert counts["reader"]["allowlist_before_row_decode"] is True
    assert counts["reader"]["test_evaluation_gate_c1_predict_only_opened"] is False
    assert counts["reader"]["t1_material_opened"] is False
    # folds: each root once, 3 per fold per task, linked campaigns always share the root fold
    seen = []
    for fold in folds["folds"]:
        assert fold["root_count"] == 6
        assert all(v == 3 for v in fold["by_task"].values())
        seen += fold["roots"]
    assert sorted(seen) == sorted(by_id)
    for root in manifest["roots"]:
        assert root["fold"] in (0, 1, 2)
    # input hashes
    for item in manifest["input_hashes"]:
        assert item["table"]["proposals_sha256"] == hashlib.sha256(
            (fx["paths"][item["source"]]["table"] / "proposals.jsonl").read_bytes()).hexdigest()
    assert set(result["files"]) == {"manifest.json", "folds.json", "overlap.json", "counts.json",
                                    "verdicts.json", "overlap.tsv"}
    for name in result["files"]:
        assert (out / name).is_file()
    # no label or disallowed-row value is emitted anywhere
    text = "".join((out / n).read_text() for n in list(result["files"]) + ["OUTPUTS.json"])
    assert "0.987654321" not in text
    assert "BODY_SENTINEL_NOT_JSON" not in text
    assert "delta_label" not in text


def test_overlap_leak_and_verdicts(tmp_path, patched):
    base = tmp_path / "fixture"
    base.mkdir()
    fx = make_fixture(base)
    out = tmp_path / "out2"
    _collect(fx, out)
    overlap = json.loads((out / "overlap.json").read_text())
    verdicts = json.loads((out / "verdicts.json").read_text())
    rows = {(r["model"], r["stage"]): r for r in overlap["rows"]}
    old = rows[("trackp_sft_v1", "sft")]
    assert old["test_root_leak"] is True
    assert old["test_roots_by_node"] == {
        "digits_mlp": 5, "openml_breast_w": 7, "openml_climate": 6, "openml_credit_approval": 5,
        "openml_ionosphere": 6, "openml_sonar": 5, "openml_wdbc": 6, "tabular_mlp": 5,
    }
    assert old["roots_by_p3_split"]["test"] == 45
    assert any(l["model"] == "trackp_sft_v1" and l["test_roots"] == 45 for l in overlap["leaks"])
    assert all(l["model"] == "trackp_sft_v1" for l in overlap["leaks"])
    assert rows[("sweep1_kev", "sft")]["roots_by_p3_split"] == {"train": 12, "dev": 0, "test": 0}
    assert rows[("sweep1_kev", "early_stopping")]["roots_by_p3_split"] == {"train": 0, "dev": 6, "test": 0}
    assert rows[("pooled_a5_kev4b", "sft")]["roots_by_p3_split"] == {"train": 12, "dev": 0, "test": 0}
    assert rows[("a3_lightgbm", "preselect_pooled_candidate_fit")]["roots_by_p3_split"] == {
        "train": 12, "dev": 0, "test": 0}
    assert rows[("g2_constants_a2_ladder", "threshold_fitting")]["roots_by_p3_split"] == {
        "train": 0, "dev": 6, "test": 0}
    assert rows[("a3_lightgbm", "normalization")]["used"] is False
    assert any(r["fold_validation_overlap"]["0"] > 0 for r in overlap["rows"] if r["used"])
    assert verdicts["planned_use_verdicts"]["§4F selectors"]["verdict"] == "unsupported"
    assert verdicts["planned_use_verdicts"]["§4A donors"]["verdict"] == "supported with limits"
    assert verdicts["planned_use_verdicts"]["M1 roster"]["verdict"] == "supported with limits"
    assert verdicts["disclosed_leaks"]


def test_refuses_forbidden_path_and_malformed_allowed_row(tmp_path, patched):
    base = tmp_path / "fixture"
    base.mkdir()
    fx = make_fixture(base)
    # path named test refuses before opening
    bad_table = base / "test"
    bad_table.mkdir()
    (bad_table / "proposals.jsonl").write_text("")
    (bad_table / "build.json").write_text("{}")
    with pytest.raises(G.GroupedAuditError):
        G.collect(("sweep1", bad_table, fx["paths"]["sweep1"]["release"], fx["paths"]["sweep1"]["receipt"]),
                  ("sweep2", fx["paths"]["sweep2"]["table"], fx["paths"]["sweep2"]["release"],
                   fx["paths"]["sweep2"]["receipt"]), tmp_path / "out_bad", split=fx["split"],
                  checkout_sha="b" * 40)
    # malformed JSON on an ALLOWED train/dev line fails closed
    table = fx["paths"]["sweep1"]["table"]
    lines = (table / "proposals.jsonl").read_bytes().splitlines()
    lines[0] = lines[0].replace(b'"proposal_id":', b'BROKEN "proposal_id":', 1)
    (table / "proposals.jsonl").write_bytes(b"\n".join(lines) + b"\n")
    with pytest.raises(G.GroupedAuditError):
        _collect(fx, tmp_path / "out_bad2")


def test_receipt_refusals_and_no_overwrite(tmp_path, patched):
    base = tmp_path / "fixture"
    base.mkdir()
    fx = make_fixture(base)
    out = tmp_path / "out3"
    _collect(fx, out)
    with pytest.raises(G.GroupedAuditError):
        _collect(fx, out)  # never overwritten
    # reader receipt with evaluation rows fails closed
    rdir = fx["paths"]["sweep1"]["release"] / "sweep1" / "traindev"
    data = json.loads((rdir / "RECEIPT.json").read_text())
    data["counts"]["evaluation_rows"] = 1
    (rdir / "RECEIPT.json").write_text(json.dumps(data))
    fx["paths"]["sweep1"]["receipt"] = hashlib.sha256((rdir / "RECEIPT.json").read_bytes()).hexdigest()
    with pytest.raises(G.GroupedAuditError):
        _collect(fx, tmp_path / "out_bad3")


def test_guard_refusal_propagates(tmp_path, patched, monkeypatch):
    base = tmp_path / "fixture"
    base.mkdir()
    fx = make_fixture(base)

    def refuse(table_dir, *extra):
        raise RuntimeError("guard refused")

    monkeypatch.setattr(analysis_guard, "guard_table", refuse)
    with pytest.raises(G.GroupedAuditError):
        _collect(fx, tmp_path / "out4")
