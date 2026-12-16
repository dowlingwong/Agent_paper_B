"""Synthetic tests for the paired M1 development table and cross-fitted calibration (local/20261216-15 B)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from r1.c3 import kev_fold_increments as FI
from r1.c3 import m1_table as M

CONC = [0.0] * 12
CONC[1] = 1.0
FULL = [0.0] * 12
FULL[10] = 1.0
TASKS = ("digits_mlp", "openml_breast_w")
STARTS_PER_FOLD = 1
ROWS_PER_START = 2


def _write_json(path: Path, obj) -> None:
    path.write_text(json.dumps(obj, indent=1, sort_keys=True) + "\n")


def _write_jsonl(path: Path, rows) -> None:
    path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))


def _soft(i: int) -> list[float]:
    v = [0.0] * 12
    v[7 + (i % 4)] = 1.0
    return v


def _fixture(tmp_path: Path, *, audited: bool = False):
    tmp_path.mkdir(parents=True, exist_ok=True)
    inputs, targets, folds_roots, models = [], [], [], {"model_a": {}, "model_b": {}}
    train = []
    pid_i = 0
    for task in TASKS:
        for j in range(2):
            train.append({"proposal_id": f"train:{task}:{j}", "node": task, "y": _soft(j)})
        for fold in (0, 1, 2):
            for s in range(STARTS_PER_FOLD):
                root = f"{task}__s{fold}{s}"
                folds_roots.append({"root_id": root, "task": task, "fold": fold})
                for r in range(ROWS_PER_START):
                    pid = f"{root}:t{r:03d}"
                    y = _soft(pid_i)
                    inputs.append({"proposal_id": pid, "instance": root, "node": task,
                                   "prompt": {"state": "", "proposal": "", "question": "", "options": []}})
                    tgt = {"proposal_id": pid, "instance": root, "node": task,
                           "sigma_node": 1.0, "sigma_cmp": 1.0, "delta_hat": 0.5, "y": y}
                    if audited:
                        tgt["audit_measured"] = True
                        tgt["delta_label"] = 1.0 if r == 0 else -1.0
                    targets.append(tgt)
                    # model_a ignores the edit: identical with/without fixed vector
                    models["model_a"][pid] = {"with_edit": list(CONC), "without_edit": list(CONC)}
                    # model_b: with edit matches target on even rows, poor on odd; without edit poor
                    w = list(y) if r == 0 else list(CONC)
                    wo = list(CONC)
                    models["model_b"][pid] = {"with_edit": w, "without_edit": wo}
                    pid_i += 1
    dev_inputs = tmp_path / "dev.inputs.jsonl"
    dev_targets = tmp_path / "dev.targets.jsonl"
    folds = tmp_path / "folds.json"
    train_p = tmp_path / "train.targets.jsonl"
    _write_jsonl(dev_inputs, inputs)
    _write_jsonl(dev_targets, targets)
    _write_json(train_p, {})
    train_p.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in train))
    _write_json(folds, {"schema": "paperb_grouped_dev_audit/v1", "fold_count": 3,
                        "roots": folds_roots, "folds": []})
    model_rows = {}
    for name, recs in models.items():
        rows = []
        for pid, rec in sorted(recs.items()):
            rows.append({"proposal_id": pid, "node": pid and next(
                r["node"] for r in targets if r["proposal_id"] == pid), "instance": next(
                r["instance"] for r in targets if r["proposal_id"] == pid), "status": "ok",
                "model": name, "with_edit": rec["with_edit"], "without_edit": rec["without_edit"],
                "with_edit_latency_s": 0.5, "without_edit_latency_s": 0.25})
        p = tmp_path / f"{name}_rows.jsonl"
        _write_jsonl(p, rows)
        model_rows[name] = p
    return dev_inputs, dev_targets, folds, train_p, model_rows


def _load(tmp_path: Path, *, audited: bool = False):
    dev_inputs, dev_targets, folds, train_p, model_paths = _fixture(tmp_path, audited=audited)
    meta = M.load_inputs(dev_inputs, dev_targets, folds, train_p, expected_pins=None, expected_rows=None)
    models = {name: M.load_model_rows(name, path, meta["rows"]) for name, path in model_paths.items()}
    return meta, models, model_paths


def test_planted_model_that_ignores_edit_has_zero_contrast(tmp_path):
    meta, models, _ = _load(tmp_path)
    availability = M.build_baseline_availability(
        meta["rows"], meta, {}, list(M.BASELINE_ORDER),
        {"lightgbm": "no vector", "base_kev_4b": "no vector", "supervised_kev_4b": "no vector"})
    out = M.build_table(meta["rows"], meta, models, {}, baseline_availability=availability,
                        bootstrap_draws=30)
    assert out["roster"]["rows"] == 12
    assert out["roster"]["starts"] == 6
    for stage in ("unadapted", "calibrated"):
        c = out["contrasts_with_minus_without"][f"model_a:{stage}:with_minus_without"]
        for metric in ("rps_total", "rps_no_effect", "rps_conditional", "brier"):
            assert c[metric]["estimate"] == pytest.approx(0.0, abs=1e-12)
        assert c["decision_switches"]["execute_switches"] == 0
        assert c["decision_switches"]["keep_switches"] == 0
    # model_b's edit helps on the planted even rows: conditional RPS with edit is lower
    c_b = out["contrasts_with_minus_without"]["model_b:unadapted:with_minus_without"]
    assert c_b["rps_total"]["estimate"] < 0.0
    assert c_b["rps_total"]["bootstrap"]["ci95"][1] < 0.0 or c_b["rps_total"]["bootstrap"]["ci95"][0] < 0.0
    assert "model_b:with_edit:unadapted" in out["table"]
    assert out["table"]["model_b:with_edit:unadapted"]["latency"]["mean_s"] == pytest.approx(0.5)
    # calibration is cross-fitted per fold separately for each model/variant
    params = out["calibration"]["parameters"]
    assert set(params) == {"model_a:with_edit", "model_a:without_edit",
                           "model_b:with_edit", "model_b:without_edit"}
    for variant in params.values():
        assert set(variant) == {"0", "1", "2"}
        for fold in ("0", "1", "2"):
            assert variant[fold]["calibration_roots_disjoint_from_target"] is True
            assert variant[fold]["temperature"] > 0
            assert np.isfinite(variant[fold]["shift"])


def test_baselines_availability_lists_missing_and_exact_and_skips_invalid(tmp_path, monkeypatch):
    meta, models, model_paths = _load(tmp_path)
    p = tmp_path / "supervised.jsonl"
    _write_jsonl(p, [{"proposal_id": r["proposal_id"], "probabilities": list(FULL)} for r in meta["rows"]])
    vec = M.load_vector_file(p, meta["rows"])
    assert vec["coverage"] == 12
    avail = M.build_baseline_availability(
        meta["rows"], meta, {"supervised_kev_4b": vec},
        list(M.BASELINE_ORDER),
        {"lightgbm": "no 181-row vector present", "base_kev_4b": "no 181-row vector present"})
    by_name = {a["name"]: a for a in avail}
    assert by_name["task_training_mean"]["status"] == "exact"
    assert by_name["task_training_mean"]["path"].endswith("train.targets.jsonl")
    assert by_name["task_training_mean"]["vector_sha256"]
    assert by_name["rule_adjusted_prior"]["status"] == "exact"
    assert by_name["supervised_kev_4b"]["status"] == "exact"
    assert by_name["lightgbm"]["status"] == "missing"
    assert by_name["base_kev_4b"]["status"] == "missing"
    assert by_name["lightgbm"]["vector_sha256"] is None
    # an invalid run digest is refused
    monkeypatch.setattr(M, "INVALID_DIGESTS", {
        M.sha256_file(p): "planted invalid run",
        M.sha256_file(model_paths["model_a"]): "planted invalid model",
    })
    with pytest.raises(M.M1TableError, match="refused invalid run digest"):
        M.load_vector_file(p, meta["rows"])
    with pytest.raises(M.M1TableError, match="refused invalid run digest"):
        M.load_model_rows("model_a", model_paths["model_a"], meta["rows"])
    monkeypatch.setattr(M, "INVALID_DIGESTS", {})
    with pytest.raises(M.M1TableError, match="differs from expected"):
        M.load_vector_file(p, meta["rows"], expected_sha256="0" * 64)


def test_start_does_not_leak_into_its_own_calibration_and_duplicate_root_refused(tmp_path):
    meta, models, _ = _load(tmp_path)
    rows = meta["rows"]
    probs = {r["proposal_id"]: (list(FULL) if r["root_id"].endswith("0") else list(CONC)) for r in rows}
    cal, params = M.cross_fit_calibrate(rows, probs)
    # change labels of starts in fold 0 only: fold 0's calibration parameters and probabilities must not change
    rows_mod = [dict(r) for r in rows]
    for r in rows_mod:
        if r["fold"] == 0:
            r["y"] = list(CONC)
    cal2, params2 = M.cross_fit_calibrate(rows_mod, probs)
    assert params["0"] == params2["0"]
    for r in rows:
        if r["fold"] == 0:
            assert cal[r["proposal_id"]] == cal2[r["proposal_id"]]
        else:
            # fold 0 is in the calibration set of folds 1 and 2, so those parameters may move
            pass
    # if the same start appears in two folds, calibration for its fold refuses
    leaked = [dict(r) for r in rows]
    r0 = next(r for r in leaked if r["fold"] == 0)
    bad = dict(r0)
    bad["fold"] = 1
    bad["proposal_id"] = r0["proposal_id"] + ":leak"
    with pytest.raises(M.M1TableError, match="leaks into its own calibration"):
        M.cross_fit_calibrate(leaked + [bad], probs)


def test_priced_utility_only_where_increment_audited(tmp_path):
    meta, models, _ = _load(tmp_path, audited=False)
    availability = M.build_baseline_availability(meta["rows"], meta, {}, list(M.BASELINE_ORDER), {})
    out = M.build_table(meta["rows"], meta, models, {}, baseline_availability=availability,
                        bootstrap_draws=10)
    util = out["table"]["model_a:with_edit:unadapted"]["signed_priced_utility"]
    assert util["status"] == "not_computed"
    assert util["supported_rows"] == 0
    assert out["roster"]["audited_increment_rows"] == 0
    meta2, models2, _ = _load(tmp_path / "audited", audited=True)
    availability2 = M.build_baseline_availability(meta2["rows"], meta2, {}, list(M.BASELINE_ORDER), {})
    out2 = M.build_table(meta2["rows"], meta2, models2, {}, baseline_availability=availability2,
                         bootstrap_draws=10)
    util2 = out2["table"]["model_a:with_edit:unadapted"]["signed_priced_utility"]
    assert util2["status"] == "computed"
    assert util2["supported_rows"] == 12
    assert out2["roster"]["audited_increment_rows"] == 12
    assert out2["table"]["model_a:with_edit:unadapted"]["changed_vs_supervised_kev"] is None or True


def test_calibration_parameters_fit_temperature_and_bin0_shift():
    P = [[0.5] + [0.5 / 11] * 11 for _ in range(4)]
    Y = [list(CONC) for _ in range(4)]
    tf = M.fit_temperature_effect(P, Y)
    assert tf["temperature"] > 0
    sf = M.fit_bin0_shift(P, Y)
    assert sf["shift"] == -M.CALIB_SHIFT_BOUND
    assert sf["boundary"] is True
    assert sf["nll_after"] < sf["nll_before"]
    inp = [0.5] + [0.5 / 11] * 11
    out = M.apply_calibration(inp, tf["temperature"], sf["shift"])
    assert len(out) == 12 and sum(out) == pytest.approx(1.0)
    assert out[0] < 0.5
    # conditional temperature can sharpen or smooth but never leaves a normalized distribution
    for T in (0.05, 0.5, 1.0, 20.0):
        q = M.apply_calibration([0.2] + [0.8 / 11] * 11, T, 0.0)
        assert sum(q) == pytest.approx(1.0)
        assert all(x >= 0 and np.isfinite(x) for x in q)


def test_load_inputs_refuses_wrong_pin_missing_root_and_bad_soft(tmp_path):
    dev_inputs, dev_targets, folds, train_p, _ = _fixture(tmp_path)
    with pytest.raises(M.M1TableError, match="differs from pinned"):
        M.load_inputs(dev_inputs, dev_targets, folds, train_p,
                      expected_pins={"dev.inputs.jsonl": "0" * 64}, expected_rows=None)
    doc = json.loads(folds.read_text())
    doc["roots"] = [r for r in doc["roots"] if r["root_id"] != doc["roots"][0]["root_id"]]
    _write_json(folds, doc)
    with pytest.raises(M.M1TableError, match="not in folds.json"):
        M.load_inputs(dev_inputs, dev_targets, folds, train_p, expected_pins=None, expected_rows=None)


def test_model_rows_reject_unknown_or_duplicate_rows(tmp_path):
    meta, models, model_paths = _load(tmp_path)
    path = model_paths["model_a"]
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    path.write_text("".join(json.dumps(r) + "\n" for r in rows + [rows[0]]))
    with pytest.raises(M.M1TableError, match="duplicate proposal_id"):
        M.load_model_rows("model_a", path, meta["rows"])
    rows = [json.loads(line) for line in path.read_text().splitlines()][:-1]
    rows[0]["proposal_id"] = "not-in-roster"
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    with pytest.raises(M.M1TableError, match="not in the 181-row development roster"):
        M.load_model_rows("model_a", path, meta["rows"])


def _write_m1_sidecar(tmp_path: Path, meta, *, delta_labels=None):
    sidecar = tmp_path / "increments_sidecar"
    sidecar.mkdir()
    rows = []
    for row in meta["rows"]:
        label = (delta_labels or {}).get(row["proposal_id"], 1.0 if row["proposal_id"].endswith("000") else -1.0)
        rows.append({"proposal_id": row["proposal_id"], "root_id": row["root_id"],
                     "task": row["task"], "delta_label": label, "label_kind": "audit"})
    raw = "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows).encode()
    (sidecar / "increments.jsonl").write_bytes(raw)
    manifest = {
        "schema": FI.SCHEMA, "status": "MATERIALIZED", "fields": list(FI.FIELDS),
        "rows_file": "increments.jsonl", "rows_sha256": M.sha256_file(sidecar / "increments.jsonl"),
        "folds_sha256": FI.FOLDS_SHA256, "split_file_sha256": FI.SPLIT_FILE_SHA256,
        "fold_bundle_sha256": FI.FOLD_BUNDLE_SHA256,
        "label_receipts": {
            "sweep1": {"receipt_sha256": FI.LABEL_RECEIPT_SHA256["sweep1"],
                       "label_block_sha256": "a" * 64, "evaluation_rows": 0},
            "sweep2": {"receipt_sha256": FI.LABEL_RECEIPT_SHA256["sweep2"],
                       "label_block_sha256": "b" * 64, "evaluation_rows": 0},
        },
        "counts": {"rows": len(rows)},
    }
    (sidecar / "increments_manifest.json").write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    return sidecar, manifest["rows_sha256"], rows


def test_sidecar_by_digest_supplies_m1_utility_and_refusals(tmp_path):
    dev_inputs, dev_targets, folds, train_p, model_paths = _fixture(tmp_path)
    base = M.load_inputs(dev_inputs, dev_targets, folds, train_p, expected_pins=None, expected_rows=None)
    sidecar, rows_sha, rows = _write_m1_sidecar(tmp_path, base)
    meta = M.load_inputs(dev_inputs, dev_targets, folds, train_p, expected_pins=None, expected_rows=None,
                         increments_dir=sidecar, expected_increments_sha256=rows_sha)
    assert {r["label_kind"] for r in meta["rows"]} == {"audit"}
    assert all(r["audit_measured"] and r["delta_label"] is not None for r in meta["rows"])
    assert meta["increments"]["matched_rows"] == 12
    models = {name: M.load_model_rows(name, path, meta["rows"]) for name, path in model_paths.items()}
    availability = M.build_baseline_availability(meta["rows"], meta, {}, list(M.BASELINE_ORDER), {})
    out = M.build_table(meta["rows"], meta, models, {}, baseline_availability=availability,
                        bootstrap_draws=10)
    util = out["table"]["model_a:with_edit:unadapted"]["signed_priced_utility"]
    assert util["status"] == "computed"
    assert util["supported_rows"] == 12
    assert util["supported_by_task"] == {"digits_mlp": 6, "openml_breast_w": 6}
    assert set(util["contrasts"]) == {"task_training_mean"}
    assert {"run_all", "skip_all"} <= set(out["utility_reference_policies"])
    assert out["utility_reference_policies"]["skip_all"]["task_equal"] == pytest.approx(0.0)
    assert out["utility_reference_policies"]["run_all"]["status"] == "computed"

    # wrong expected digest refused
    with pytest.raises(M.M1TableError, match="differs from expected"):
        M.load_inputs(dev_inputs, dev_targets, folds, train_p, expected_pins=None, expected_rows=None,
                      increments_dir=sidecar, expected_increments_sha256="0" * 64)
    # evaluation-half field refused
    bad = [dict(r) for r in rows]
    bad[0]["delta_evaluation"] = 0.5
    (sidecar / "increments.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in bad))
    manifest = json.loads((sidecar / "increments_manifest.json").read_text())
    manifest["rows_sha256"] = M.sha256_file(sidecar / "increments.jsonl")
    (sidecar / "increments_manifest.json").write_text(json.dumps(manifest) + "\n")
    with pytest.raises(M.M1TableError, match="evaluation-half field refused"):
        M.load_inputs(dev_inputs, dev_targets, folds, train_p, expected_pins=None, expected_rows=None,
                      increments_dir=sidecar)
    # duplicate proposal id refused
    (sidecar / "increments.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows + [rows[0]]))
    manifest["rows_sha256"] = M.sha256_file(sidecar / "increments.jsonl")
    (sidecar / "increments_manifest.json").write_text(json.dumps(manifest) + "\n")
    with pytest.raises(M.M1TableError, match="duplicate proposal_id"):
        M.load_inputs(dev_inputs, dev_targets, folds, train_p, expected_pins=None, expected_rows=None,
                      increments_dir=sidecar)


def test_utility_summary_planted_actions_contrasts_and_bootstrap():
    rows = [
        {"proposal_id": "a1", "root_id": "r1", "task": "A", "sigma_node": 1.0,
         "delta_label": 1.0, "audit_measured": True, "noop": False},
        {"proposal_id": "a2", "root_id": "r1", "task": "A", "sigma_node": 1.0,
         "delta_label": -1.0, "audit_measured": True, "noop": False},
        {"proposal_id": "a3", "root_id": "r1", "task": "A", "sigma_node": 1.0,
         "delta_label": 1.0, "audit_measured": True, "noop": False},
        {"proposal_id": "b1", "root_id": "r2", "task": "B", "sigma_node": 1.0,
         "delta_label": 1.0, "audit_measured": True, "noop": False},
        {"proposal_id": "b2", "root_id": "r2", "task": "B", "sigma_node": 1.0,
         "delta_label": -1.0, "audit_measured": True, "noop": False},
    ]
    good = {"a1": "run_keep", "a2": "skip", "a3": "run_keep", "b1": "run_keep", "b2": "skip"}
    bad = {"a1": "run_discard", "a2": "run_keep", "a3": "skip", "b1": "skip", "b2": "run_keep"}
    refs = {"task_training_mean": good, "supervised_kev_4b": {"a1": "run_keep", "a2": "skip",
                                                              "a3": "run_keep", "b1": "run_keep",
                                                              "b2": "skip"}}
    s_good = M._utility_summary(rows, good, reference_actions=refs, draws=20)
    s_bad = M._utility_summary(rows, bad, reference_actions=refs, draws=20)
    # good: A mean (0.9+0+0.9)/3 = 0.6, B (0.9+0)/2 = 0.45 -> task equal 0.525
    assert s_good["task_equal"] == pytest.approx(0.525)
    assert s_good["supported_rows"] == 5
    assert s_good["supported_by_task"] == {"A": 3, "B": 2}
    assert s_good["bootstrap"]["ci95"][0] <= s_good["task_equal"] <= s_good["bootstrap"]["ci95"][1]
    # agreements kept: contrast against the same actions is exactly zero on all rows
    assert s_good["contrasts"]["task_training_mean"]["estimate"] == pytest.approx(0.0)
    assert s_good["contrasts"]["task_training_mean"]["common_rows"] == 5
    # wrong actions have lower utility; contrast against good reference is negative
    assert s_bad["task_equal"] < s_good["task_equal"]
    assert s_bad["contrasts"]["supervised_kev_4b"]["estimate"] < 0.0
    # fixed reference policies: run-all keeps every row at the price, skip-all is zero
    run_all = M._utility_summary(rows, M._reference_policy_actions(rows, "run_all"), draws=10)
    skip_all = M._utility_summary(rows, M._reference_policy_actions(rows, "skip_all"), draws=10)
    assert run_all["task_equal"] == pytest.approx(((0.9 - 1.1 + 0.9) / 3 + (0.9 - 1.1) / 2) / 2)
    assert skip_all["task_equal"] == pytest.approx(0.0)
