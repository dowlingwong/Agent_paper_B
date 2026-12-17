"""Synthetic tests for the §4A training-exposure map (local/20261217-29)."""
from __future__ import annotations

import hashlib
import json

import pytest

from r1.c3 import a4_confirmation_roster as CR
from r1.c3 import a4_exposure_map as EM
from r1.c3 import features
from r1.c3 import p3_split
from r1.c3.train import serialize as S
from r1.diagnostics import di_test


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _instances(node: str, split: str) -> list[str]:
    doc = p3_split.load(p3_split.V2_PATH)
    return list(doc["t0"]["nodes"][node][split])


def _prompt(node: str, config: dict, edit: dict | None, *, trial: int = 2) -> dict:
    sigma = 0.01
    history = [] if trial == 1 else ["t1: ALPHA 1e-4 -> 1e-5; discarded, z +0.00"]
    head = (S.node_lines(node, sigma, "append_only_summary")
            + [S.budget_line(trial, 20, trial - 1)]
            + S.incumbent_lines(config, 0.9, 0.8, sigma))
    state = S.state_text(head, history)
    proposal = "Edit: " + S.edit_text(edit)
    return {"state": state, "proposal": proposal, "question": S.QUESTION,
            "options": list(S.BIN_OPTIONS)}


def _config_from_files(files: dict[str, str]) -> dict:
    return di_test.configuration(features.normalise_files(files))


def _row(pid: str, instance: str, node: str, prompt: dict) -> dict:
    return {"proposal_id": pid, "instance": instance, "node": node, "prompt": prompt}


def _write_jsonl(path, rows) -> tuple[str, str]:
    raw = "".join(json.dumps(r, sort_keys=True, separators=(",", ":")) + "\n" for r in rows).encode()
    path.write_bytes(raw)
    return str(path), _sha(raw)


def test_prompt_parser_uses_released_normal_form_across_order_numbers_comments():
    cfg1 = _config_from_files({"train.py": "MAX_ITER = 40\nALPHA = 1e-4 # lr\n"})
    cfg2 = _config_from_files({"train.py": "# comment\nALPHA = 0.0001\nMAX_ITER = 40.0\n"})
    assert cfg2 == {"ALPHA": 0.0001, "MAX_ITER": 40}
    assert S.incumbent_lines(cfg1, None, None, 1.0)[0] == S.incumbent_lines(cfg2, None, None, 1.0)[0]
    edit1 = {"symbol": "MAX_ITER", "old": "40", "new": "100", "path": "train.py"}
    edit2 = {"symbol": "MAX_ITER", "old": "40.0", "new": "1e2", "path": "train.py"}
    p1 = EM.parse_prompt_opportunity("digits_mlp", _prompt("digits_mlp", cfg1, edit1))
    p2 = EM.parse_prompt_opportunity("digits_mlp", _prompt("digits_mlp", cfg2, edit2))
    expected_cfg = S.incumbent_lines(cfg1, None, None, 1.0)[0]
    assert p1["active_config"] == expected_cfg and p2["active_config"] == expected_cfg
    assert p1["exact_key"] == p2["exact_key"]
    assert p1["edit"] == {"symbol": "MAX_ITER", "old": "40", "new": "100", "path": "train.py"}

    yaml1 = _config_from_files({"config.yaml": "C: 0.3\nmodel_type: logistic_regression\n"
                                               "class_weight: balanced\nscaler: standard\nmax_iter: 1000\n"})
    yaml2 = _config_from_files({"config.yaml": "# header\nmax_iter: 1000\nscaler: standard\n"
                                               "class_weight: balanced\nmodel_type: logistic_regression\nC: 3e-1\n"})
    assert yaml2 == yaml1
    assert S.incumbent_lines(yaml1, None, None, 1.0)[0] == S.incumbent_lines(yaml2, None, None, 1.0)[0]
    q1 = EM.parse_prompt_opportunity("openml_climate", _prompt("openml_climate", yaml1, {
        "symbol": "max_iter", "old": "1000", "new": "2000", "path": "config.yaml"}))
    q2 = EM.parse_prompt_opportunity("openml_climate", _prompt("openml_climate", yaml2, {
        "symbol": "max_iter", "old": "1000.0", "new": "2e3", "path": "config.yaml"}))
    assert q1["exact_key"] == q2["exact_key"]


def test_build_map_classify_both_arms_skip_and_deterministic_digest(tmp_path):
    task = "digits_mlp"
    train_inst = _instances(task, "train")[0]
    dev_inst = _instances(task, "dev")[0]
    base = _config_from_files({"train.py": "MAX_ITER = 40\nALPHA = 1e-4\n"})
    other = _config_from_files({"train.py": "MAX_ITER = 40\nALPHA = 1e-3\n"})
    edit_a = {"symbol": "MAX_ITER", "old": "40", "new": "100", "path": "train.py"}
    edit_b = {"symbol": "ALPHA", "old": "1e-4", "new": "1e-5", "path": "train.py"}
    edit_c = {"symbol": "BATCH_SIZE", "old": "64", "new": "32", "path": "train.py"}
    train_rows = [
        _row("syn:t1", train_inst, task, _prompt(task, base, edit_a)),
        _row("syn:t2", train_inst, task, _prompt(task, base, edit_b)),
    ]
    dev_rows = [
        _row("syn:d1", dev_inst, task, _prompt(task, other, edit_b)),
    ]
    train_path, train_sha = _write_jsonl(tmp_path / "train.inputs.jsonl", train_rows)
    dev_path, dev_sha = _write_jsonl(tmp_path / "dev.inputs.jsonl", dev_rows)
    doc = EM.build_map([("sweep2_train", train_path, train_sha), ("sweep2_dev", dev_path, dev_sha)])
    assert doc["schema"] == EM.SCHEMA
    assert doc["counts"]["rows"] == 3 and doc["counts"]["by_split"] == {"dev": 1, "train": 2}
    assert doc["counts"]["unique_exact_keys"] == 3 and doc["counts"]["unique_task_edit_keys"] == 2
    assert doc["map_sha256"] == _sha(EM._canonical_bytes({k: v for k, v in doc.items() if k != "map_sha256"}))
    assert EM.build_map([("sweep2_train", train_path, train_sha), ("sweep2_dev", dev_path, dev_sha)]) == doc

    # Opportunities on one start in both arms, including a skipped row and all three classes.
    opp_rows = []
    for arm in ("F", "X"):
        opp_rows.extend([
            {"proposal_id": f"{arm}-exact", "arm": arm, "node": task, "prompt": _prompt(task, base, edit_a)},
            {"proposal_id": f"{arm}-other-config", "arm": arm, "node": task,
             "prompt": _prompt(task, other, edit_a), "decision": "skipped"},
            {"proposal_id": f"{arm}-neither", "arm": arm, "node": task, "prompt": _prompt(task, base, edit_c)},
        ])
    opp_path, opp_sha = _write_jsonl(tmp_path / "opportunities.jsonl", opp_rows)
    opps, meta = EM._load_opportunities(opp_path, opp_sha)
    result = EM.classify_opportunities(doc, opps)
    assert result["map_sha256"] == doc["map_sha256"]
    assert "decision" not in json.dumps(result)
    for arm in ("F", "X"):
        counts = result["arms"][arm]["tasks"][task]
        assert counts == {"exact": 1, "same_task_edit_other_config": 1, "neither": 1, "total": 3}
        assert result["arms"][arm]["totals"]["total"] == 3

    map_path = tmp_path / "map.json"
    assert EM.main(["build-map", "--input", f"a={train_path}", "--input", f"b={dev_path}",
                    "--expected-sha256", f"a={train_sha}", "--expected-sha256", f"b={dev_sha}",
                    "--out", str(map_path)]) == 0
    map_raw = map_path.read_bytes()
    map_sha = _sha(map_raw)
    opp_out = tmp_path / "classified.json"
    assert EM.main(["classify", "--map", str(map_path), "--expected-map-sha256", map_sha,
                    "--opportunities", opp_path, "--expected-sha256", opp_sha,
                    "--out", str(opp_out)]) == 0
    assert json.loads(opp_out.read_text())["arms"]["F"]["tasks"][task]["exact"] == 1
    # No overwrite of an existing output.
    assert EM.main(["build-map", "--input", f"a={train_path}", "--input", f"b={dev_path}",
                    "--expected-sha256", f"a={train_sha}", "--expected-sha256", f"b={dev_sha}",
                    "--out", str(map_path)]) == 2


def test_exposure_map_refuses_labels_test_rows_and_forbidden_paths(tmp_path):
    task = "digits_mlp"
    inst = _instances(task, "train")[0]
    cfg = _config_from_files({"train.py": "MAX_ITER = 40\nALPHA = 1e-4\n"})
    good = _row("syn:t1", inst, task, _prompt(task, cfg, None))
    # Any label/increment field is refused before it can be read.
    bad = dict(good, soft=[0.0] * 12)
    p, sha = _write_jsonl(tmp_path / "train.inputs.jsonl", [bad])
    with pytest.raises(EM.ExposureMapError) as ei:
        EM._load_exposure_file(p, sha)
    assert ei.value.code == "input_row_keys_invalid"
    # A test row is refused (stop and ask); no classification proceeds.
    test_inst = _instances(task, "test")[0]
    test_row = _row("syn:test", test_inst, task, _prompt(task, cfg, None))
    p2, sha2 = _write_jsonl(tmp_path / "dev.inputs.jsonl", [test_row])
    with pytest.raises(EM.ExposureMapError) as ei:
        EM._load_exposure_file(p2, sha2)
    assert ei.value.code == "input_contains_test_row"
    # Forbidden file names and wrong digests fail closed.
    p3, sha3 = _write_jsonl(tmp_path / "label_block.traindev.jsonl", [good])
    with pytest.raises(EM.ExposureMapError) as ei:
        EM._load_exposure_file(p3, sha3)
    assert ei.value.code == "forbidden_input_path"
    p4, sha4 = _write_jsonl(tmp_path / "train.ok.jsonl", [good])
    with pytest.raises(EM.ExposureMapError) as ei:
        EM._load_exposure_file(p4, "0" * 64)
    assert ei.value.code == "input_digest_mismatch"
    # Malformed prompt identity is refused.
    wrong_node = _row("syn:t2", inst, task, _prompt("tabular_mlp", cfg, None))
    with pytest.raises(EM.ExposureMapError) as ei:
        EM.parse_prompt_opportunity(task, wrong_node["prompt"])
    assert ei.value.code == "prompt_task_mismatch"


def test_seed_overlap_check_against_historical_label_seeds():
    roster = CR.build_confirmation_roster(112)
    result = EM.check_roster_audit_seed_overlap(roster)
    assert result["common_count"] == 0 and result["pass"] is True
    assert result["historical_label_seeds"] == [7001, 7002, 7003, 7004, 7005]
    assert result["roster_audit_seed_count"] == 1120
    planted = EM.check_roster_audit_seed_overlap(roster, historical_seeds=[11_200_561])
    assert planted["common_count"] == 1 and planted["pass"] is False
