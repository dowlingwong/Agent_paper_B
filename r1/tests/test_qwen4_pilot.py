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
        "s2": "sweep2_train_repeat", "kev": "kev_phase1_repeat",
        "both": "sweep2_train_repeat+kev_phase1_repeat",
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
