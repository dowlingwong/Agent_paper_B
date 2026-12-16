"""Synthetic tests for frozen reduced-X one-shot fit and pre-action-ledger history (local/20261216-10)."""
import hashlib
import json

import numpy as np
import pytest

from r1.c3 import a4_reduced_x_fit as RX
from r1.c3 import a4_x_context as XC


def _state(*, trial=4, keeps=1, n_hist=3, history_lines=None):
    if history_lines is None:
        lines = []
        if keeps:
            lines.append("t1: HIDDEN_UNITS 64 -> 128; kept, z +1.00")
        else:
            lines.append("t1: HIDDEN_UNITS 64 -> 128; discarded, z -0.50")
        lines.append("t2: ALPHA 0.0001 -> 0.0002; skipped")
        while len(lines) < n_hist:
            lines.append(f"t{len(lines)+1}: BATCH_SIZE 64 -> 128; discarded, z -0.25")
        history_lines = lines
    return ("Node: digits_mlp\nMetric: val_score\nMemory: append_only_summary\n"
            f"Budget: trial {trial}; worker runs used 1 of 20\n"
            "Incumbent metric: 0.80; recorded gain since the first valid trial: z = +0.10\n"
            "History (oldest first):\n" + "\n".join(history_lines) + "\n")


def _payload(**kw):
    return {"state": _state(**kw), "proposal": "p", "question": "q", "options": ["0"] * 12}


def _row(i, task=0):
    tasks = RX.PRIMARY_TASKS
    return {
        "proposal_id": f"p{i:04d}", "task": tasks[i % 7], "mode": "append_only_summary" if i % 2 else "none",
        "remaining_worker_credits": 19 - (i % 5), "manager_calls": 2.0 + (i % 5),
        "incumbent_metric": 0.8 - 0.01 * (i % 7), "recorded_gain_sigma": 0.1 * ((i % 4) - 1),
        "previous_keeps": i % 2, "trials_since_last_keep": (i % 3) if i % 2 else None,
        "recent_increments_sigma": [0.1, -0.2][: i % 3],
        "history_length": 2 + (i % 3),
        "target": (np.array([0.05 + 0.01 * ((i + k) % 4) for k in range(12)]) /
                   sum(0.05 + 0.01 * ((i + k) % 4) for k in range(12))).tolist(),
        "masked_dropped_lines": None, "root_id": f"root{i % 42}",
    }


def _table_row(pid="p1", *, task="digits_mlp", instance="digits_mlp__s1",
               mode="append_only_summary", budget=4, sigma=0.005, keeps=1, trials=3, **extra):
    features = {"budget_index": budget, "keeps_so_far": keeps, "trials_since_keep": trials,
                "active_equals_incumbent": 0.0, "active_seen_before": 0.0}
    row = {"proposal_id": pid, "task": task, "node": task, "instance": instance,
           "source": "c3_test_append_only_summary", "memory_mode": mode, "budget_index": budget,
           "sigma_node": sigma, "sigma_cmp": sigma, "features": features,
           "decision": "discarded", "metric": 0.8, "delta_hat": -0.01}
    row.update(extra)
    return row


def _prompt_input(pid="p1", *, task="digits_mlp", instance="digits_mlp__s1", payload=None):
    return {"proposal_id": pid, "node": task, "instance": instance, "prompt": payload or _payload()}


def _target(pid="p1", *, task="digits_mlp", instance="digits_mlp__s1"):
    return {"proposal_id": pid, "node": task, "instance": instance, "y": [1 / 12] * 12}


def test_parse_prompt_head_fields_and_history_diagnostics():
    p = RX.parse_prompt_payload(_payload())
    assert p["trial"] == 4 and p["remaining_worker_credits"] == 19
    assert p["mode"] == "append_only_summary" and p["incumbent_metric"] == 0.8
    assert p["recorded_gain_sigma"] == 0.1
    assert len(p["history_lines"]) == 3
    with pytest.raises(RX.FitError):
        RX.parse_prompt_payload({"state": _state(), "proposal": "p"})  # full projection required
    with pytest.raises(RX.FitError):
        RX.parse_prompt_payload({"state": _state().replace("Budget: trial", "No budget: trial"),
                                 "proposal": "p", "question": "q", "options": ["0"] * 12})


def test_build_x_row_derives_history_from_pre_action_ledger():
    # The prompt state is deliberately truncated (one history line, oldest dropped), while the
    # pre-action table/features carry the full history.
    payload = _payload(history_lines=["t3: MAX_ITER 40 -> 80; discarded, z -0.25"])
    inp = _prompt_input(payload=payload)
    tgt = _target()
    rows = [
        _table_row("p2", budget=2, metric=0.9, delta_hat=-0.01),
        _table_row("p3", budget=3, metric=0.93, delta_hat=0.03),
        _table_row("p1", budget=4, metric=0.8, delta_hat=-0.01),
    ]
    table_row = rows[-1]
    row = RX.build_x_row(inp, tgt, table_row, rows)
    assert row["task"] == "digits_mlp" and row["mode"] == "append_only_summary"
    assert row["remaining_worker_credits"] == 19 and row["manager_calls"] == 4
    assert row["previous_keeps"] == 1 and row["trials_since_last_keep"] == 3
    assert row["history_length"] == 3  # full prior history, not the one line left in the prompt
    assert row["recent_increments_sigma"] == [0.03 / 0.005, -0.01 / 0.005]
    assert row["masked_dropped_lines"] is None and row["root_id"] == "digits_mlp__s1"
    assert row["target"] == [1 / 12] * 12
    with pytest.raises(RX.FitError):
        RX.build_x_row(dict(inp, node="other"), tgt, table_row, rows)


def test_missing_fields_refuse_in_build_x_row():
    inp, tgt = _prompt_input(), _target()
    bad_features = _table_row()
    bad_features["features"].pop("keeps_so_far")
    rows = [bad_features]
    with pytest.raises(RX.FitError):
        RX.build_x_row(inp, tgt, bad_features, rows)
    table = _table_row()
    rows = [table]
    with pytest.raises(RX.FitError):
        RX.build_x_row(_prompt_input(payload={"state": "nope", "proposal": "p",
                                              "question": "q", "options": ["0"] * 12}),
                       tgt, table, rows)
    bad_mode = _table_row(mode="none")
    with pytest.raises(RX.FitError):
        RX.build_x_row(inp, tgt, bad_mode, [bad_mode])


def test_fit_reduced_x_once_writes_model_and_receipt(tmp_path):
    rows = [_row(i) for i in range(757)]
    out = tmp_path / "attempt-01"
    receipt = RX.fit_rows(rows, out, input_record={"manifest_sha256": RX.ROSTER_SHA})
    assert receipt["status"] == "FIT" and receipt["mode"] == "reduced"
    assert receipt["k_neighbors"] == 20 and receipt["shrinkage"] == 10
    assert receipt["training_rows"] == 757 and receipt["starts"] == 42
    assert receipt["tasks"] == sorted(RX.PRIMARY_TASKS)
    assert "masked_dropped_lines" not in receipt["features"]
    assert len(receipt["features"]) == 15  # 10 base + 4 missing indicators + mode indicator
    assert receipt["no_score"] is True and receipt["no_comparison"] is True and receipt["no_tuning"] is True
    assert receipt["history_source"] == "pre_action_ledger"
    model_bytes = (out / "model.json").read_bytes()
    assert receipt["model_sha256"] == hashlib.sha256(model_bytes).hexdigest()
    model = json.loads(model_bytes)
    assert model["mode"] == "reduced" and model["k_neighbors"] == 20 and model["shrinkage"] == 10
    assert set(model["tasks"]) == set(RX.PRIMARY_TASKS)
    for task, item in model["tasks"].items():
        assert len(item["means"]) == 10 and len(item["sds"]) == 10
        assert len(item["X"]) == len(item["Y"]) and all(len(v) == 15 for v in item["X"])
        assert np.allclose(np.asarray(item["Y"]).sum(axis=1), 1.0)
    # one attempt: existing non-empty output refuses, preserved
    with pytest.raises(RX.FitError):
        RX.fit_rows(rows, out)
    assert (out / "model.json").read_bytes() == model_bytes
    # wrong count / masked counts supplied refuse
    with pytest.raises(RX.FitError):
        RX.fit_rows(rows[:-1], tmp_path / "short")
    bad = [dict(r) for r in rows]
    bad[0]["masked_dropped_lines"] = 0
    with pytest.raises(RX.FitError):
        RX.fit_rows(bad, tmp_path / "bad")
    # roster optional absent exclusions recorded, mandatory missing/altered refuses
    roster = tmp_path / "roster"
    roster.mkdir()
    files = {}
    for name in ("train.inputs.jsonl", "train.targets.jsonl"):
        (roster / name).write_text("{}\n")
        files[name] = RX.sha256_file(roster / name)
    files["exclusions.jsonl"] = "f" * 64
    st = RX.verify_roster_files(roster, files)
    assert st["exclusions.jsonl"]["status"] == "missing_recorded"
    assert not (roster / "exclusions.jsonl").exists()
    files["manifest.json"] = "a" * 64
    with pytest.raises(RX.FitError):
        RX.verify_roster_files(roster, files)


def test_shared_context_parser_refuses_legacy_budget_line():
    with pytest.raises(XC.XContextError):
        XC.parse_state_text("Memory: none\nBudget index (trial number): 4\n"
                            "Incumbent metric: 0.8; recorded gain since the first valid trial: z = +0.1\n"
                            "History (oldest first):\n")
