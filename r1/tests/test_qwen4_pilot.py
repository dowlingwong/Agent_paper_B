import json

import numpy as np
import pytest

from r1.c3.train import metrics, qwen4_pilot as P
from r1.c3.train.types import BIN_OPTIONS, DecisionPrompt


LOW = [0.0, 1.0] + [0.0] * 10
HIGH = [0.0] * 11 + [1.0]


def test_common_forecast_text_and_strict_response():
    prompt = DecisionPrompt("prior history only", "new edit", group="private-id", meta={"delta_hat": 0.9})
    payload = P.prompt_payload(prompt)
    messages = P.teacher_messages(payload)
    assert "private-id" not in repr(messages)
    assert "delta_hat" not in repr(messages)
    assert [f"{i}. {b}" for i, b in enumerate(BIN_OPTIONS)] == messages[1]["content"].splitlines()[-12:]
    assert P.parse_teacher(json.dumps(HIGH)) == HIGH
    with pytest.raises(ValueError):
        P.parse_teacher(json.dumps([0.2] * 12))
    with pytest.raises(ValueError):
        P.parse_teacher(json.dumps([True] + [0.0] * 11))
    with pytest.raises(ValueError):
        P.parse_teacher("not JSON " + json.dumps(HIGH))


def test_roster_excludes_cross_source_repeats_and_inert_rows():
    def row(pid, split, **fields):
        return {"proposal_id": pid, "node": "digits_mlp", "split": split, "instance": "inst-" + pid,
                "key": pid, "label_kind": "audit", "soft": HIGH} | fields
    rows = [row("train", "train"), row("dev", "dev"), row("s2", "dev"), row("kev", "dev"), row("both", "dev"),
            row("no-audit", "dev", label_kind=None), row("wdbc", "dev", node="openml_wdbc")]
    train, dev, exclusions, overlap = P.select_rosters(rows, {"s2", "both"}, {"kev", "both"}, {"inst-dev"})
    assert [r["proposal_id"] for r in train] == ["train"]
    assert [r["proposal_id"] for r in dev] == ["dev"]
    assert {e["proposal_id"]: e["reason"] for e in exclusions} == {
        "s2": "pre_dup_train_repeat", "kev": "kev_phase1_repeat",
        "both": "pre_dup_train_repeat+kev_phase1_repeat",
        "no-audit": "no_audited_material_target", "wdbc": "wdbc_sensitivity_only",
    }
    assert overlap == ["inst-dev"]


def test_paired_rps_with_missing_invalid_and_unequal_search_sizes():
    def row(pid, node, inst, y):
        return {"proposal_id": pid, "node": node, "instance": inst, "y": y,
                "delta_hat": 1.0, "sigma_node": 1.0, "sigma_cmp": 1.0}
    train = [row("t1", "a", "train-1", LOW), row("t2", "b", "train-2", HIGH)]
    dev = [row("p1", "a", "dev-1", HIGH), row("p2", "a", "dev-1", HIGH),
           row("p3", "a", "dev-2", HIGH), row("p4", "b", "dev-3", HIGH),
           row("p5", "b", "dev-4", HIGH)]

    def pred(pid, probabilities):
        return {"proposal_id": pid, "probabilities": probabilities}

    result = P.score(train, dev, {"qwen4": [pred(r["proposal_id"], HIGH) for r in dev],
                                 "kev-0.8b": [pred(r["proposal_id"], LOW) for r in dev[:4]],
                                 "kev-4b": [pred(r["proposal_id"], HIGH) for r in dev[:4]]
                                 + [{"proposal_id": "p5", "invalid": "invalid_output"}]}, draws=32)
    col = result["columns"].index("qwen4 - train_mean")
    gap = metrics.rps(LOW, HIGH)
    assert result["common_rows"] == 4
    assert result["roster_search_starts"] == 4
    assert result["by_task"]["a"]["search_starts"] == 2
    assert result["coverage"]["kev-0.8b"]["invalid_or_missing"]["missing"] == 1
    assert result["coverage"]["kev-4b"]["invalid_or_missing"]["invalid_output"] == 1
    assert result["pooled"]["estimate"][col] == pytest.approx(-0.75 * gap)
    assert result["equal_task"]["estimate"][col] == pytest.approx(-0.5 * gap)
    assert np.isfinite(result["equal_task"]["ci95"]).all()
    assert result["decision_diagnostics"]["qwen4 vs kev-0.8b"]["run_disagreements"] == 4


def test_prediction_join_refuses_unknown_and_duplicate_ids():
    row = {"proposal_id": "p", "probabilities": HIGH}
    with pytest.raises(ValueError, match="outside"):
        P.predictions([row], {"not-p"})
    with pytest.raises(ValueError, match="duplicate"):
        P.predictions([row, row], {"p"})


def test_handoff_captures_digest_checked_bytes_and_refuses_aliases(tmp_path_factory):
    path = tmp_path_factory.mktemp("pilot-input")
    captured = path / "predictions.jsonl"
    P.write_rows(captured, [{"proposal_id": "p", "probabilities": HIGH}])
    digest = P.sha256(captured)
    assert P.read_rows(captured, digest)[0]["proposal_id"] == "p"
    alias = path / "alias.jsonl"
    alias.symlink_to(captured)
    with pytest.raises(ValueError, match="symlink"):
        P.read_rows(alias, digest)
    with pytest.raises(ValueError, match="SHA-256"):
        P.read_rows(captured, "0" * 64)
    with pytest.raises(ValueError, match="evaluation blocks"):
        P.read_rows(path / "evaluation_block.jsonl", digest)
    (path / "evidence_completion.json").write_text("{}")
    with pytest.raises(ValueError, match="raw audit evidence trees"):
        P.read_rows(captured, digest)


def test_sealed_phase1_exposure_follows_chosen_seed_and_refuses_shrunk_rows(tmp_path_factory, monkeypatch):
    root = tmp_path_factory.mktemp("phase1-fixture")
    assign = {"a": {"split": "train", "node": "digits_mlp"}, "b": {"split": "dev", "node": "digits_mlp"}}
    train = {"proposal_id": "s1:a:1", "instance": "a", "source": "s1", "split": "train", "dup_key": "digits_mlp|a|x"}
    dev = {"proposal_id": "s1:b:1", "instance": "b", "source": "s1", "split": "val", "dup_key": "digits_mlp|a|y"}
    rows = root / "rows.jsonl"
    P.write_rows(rows, [train, dev])
    rows_sha = P.sha256(rows)
    splits_sha = "f" * 64
    arm = "kev-0.8b"
    manifest = root / "sft_data.json"
    manifest.write_bytes(P.json_bytes({
        "rows_sha256": rows_sha, "splits_sha256": splits_sha, "counts": {"train": 1, "val": 1, "val_seen": 0},
        "labels": {"kind": "label_block_partition", "sweep": "sweep1"}, "table": {"pin": "sweep1_v3"},
    }))
    sft_sha = P.sha256(manifest)
    picked = {"seed": 0, "lr": 1e-5, "data_sha256": sft_sha}
    other = {**picked, "seed": 1}
    pin = root / "arm_pin.json"
    pin.write_bytes(P.json_bytes({
        "arm": arm, "data_sft_data_sha256": sft_sha, "selected_lr": 1e-5,
        "grid": [picked, other], "learning_curve": {"full": [other, picked]},
        "base": {}, "staged_weights_sha256": {},
    }))
    job = root / "job_record.json"
    job.write_bytes(P.json_bytes({
        "stop": None, "select": {"selected_lr": 1e-5}, "arm_pin_sha256": P.sha256(pin),
        "data": {"sft_data_sha256": sft_sha, "identity": {"rows_sha256": rows_sha, "splits_sha256": splits_sha}},
    }))
    seal = root / "SEAL_RECEIPT.json"
    seal.write_bytes(P.json_bytes({
        "arm": arm, "run_id": "trackp-p4-p1-20261122-a", "stop": None, "identity_verified": True,
        "sums": "verified", "job_record_sha256": P.sha256(job),
    }))
    monkeypatch.setitem(P.KEV_SEALS, arm, P.sha256(seal))
    keys, starts, receipt = P._kev_exposure(arm, root, pin, root, assign)
    assert keys == {"digits_mlp|a|x", "digits_mlp|a|y"}
    assert starts == {"a", "b"}
    assert receipt["checkpoint"] == picked
    P.write_rows(rows, [train])
    with pytest.raises(ValueError, match="SHA-256"):
        P._kev_exposure(arm, root, pin, root, assign)


def test_prepare_and_score_cli_contract_on_synthetic_release(tmp_path_factory, monkeypatch):
    from pathlib import Path
    import sys

    from r1.c3 import arms_freeze as AF, dataset as D, p3_split
    from r1.c3.train import sft_data

    root = tmp_path_factory.mktemp("qwen-roster")
    index = root / "index.json"
    index.write_text("{}")
    run_rows = [
        {"proposal_id": "train", "node": "digits_mlp", "instance": "a", "split": "train", "label_kind": "audit",
         "soft": np.array(LOW), "features": {}, "key": "digits_mlp|a|x", "sigma_node": 1.0, "sigma_cmp": 1.0,
         "delta_hat": -1.0},
        {"proposal_id": "dev", "node": "digits_mlp", "instance": "b", "split": "dev", "label_kind": "audit",
         "soft": np.array(HIGH), "features": {}, "key": "digits_mlp|a|y", "sigma_node": 1.0, "sigma_cmp": 1.0,
         "delta_hat": 1.0},
    ]
    receipt = {"split_sha256": "fixture", "inputs": {"proposals_sha256": "fixture"},
               "integrity": {"completion": {"index_sha256": P.sha256(index)}}}
    monkeypatch.setattr(AF, "load_traindev", lambda *args: ([], receipt))
    monkeypatch.setattr(AF, "training_rows", lambda *args, **kwargs: run_rows)
    monkeypatch.setattr(p3_split, "pin_of_sha", lambda digest: digest)
    monkeypatch.setattr(p3_split, "load_pinned", lambda pin: {})
    monkeypatch.setattr(p3_split, "assignment", lambda split: {})
    monkeypatch.setattr(D, "sweep_replay_inputs", lambda *args, **kwargs: {})
    monkeypatch.setattr(P, "_kev_exposure", lambda *args: (set(), set(), {}))
    monkeypatch.setattr(P, "_table_rows", lambda path, digest: run_rows if path.name == "sweep2-table" else [])
    common = DecisionPrompt("past trials", "current edit")
    monkeypatch.setattr(sft_data, "sweep_prompts", lambda *args, **kwargs: {r["proposal_id"]: (common, {}) for r in run_rows})
    roster = root / "roster"
    monkeypatch.setattr(sys, "argv", list(map(str, [
        "pilot", "prepare", "--release-root", root, "--paper-root", root, "--index", index,
        "--table", root / "sweep2-table", "--sweep1-table", root / "sweep1-table",
        "--kev-08b", root, root, root, "--kev-4b", root, root, root, "--out", roster,
    ])))
    P.main()
    prompt = P.read_rows(roster / "dev.inputs.jsonl")[0]
    assert set(prompt) == {"proposal_id", "node", "instance", "prompt"}
    assert "delta_hat" not in repr(prompt)
    report = root / "score.json"
    args = ["pilot", "score", "--roster", roster, "--roster-sha256", P.sha256(roster / "manifest.json"),
            "--out", report]
    for arm in ("qwen4", "kev-08b", "kev-4b"):
        predictions = root / f"{arm}.jsonl"
        P.write_rows(predictions, [{"proposal_id": "dev", "probabilities": HIGH}])
        args += [f"--{arm}", predictions, f"--{arm}-sha256", P.sha256(predictions)]
    monkeypatch.setattr(sys, "argv", list(map(str, args)))
    P.main()
    assert json.loads(report.read_bytes())["common_rows"] == 1
    Path(predictions).write_text("{}")
    with pytest.raises(ValueError, match="SHA-256"):
        P.main()
