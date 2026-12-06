"""Unit tests for the development-only Qwen4/Kev inference producer."""
from __future__ import annotations

import json

import pytest

from r1.c3.train.types import BIN_OPTIONS
from r1.scripts import qwen4_kev_infer as q


def _payload():
    return {"state": "s", "proposal": "p", "question": "q", "options": list(BIN_OPTIONS)}


def test_decision_prompt_accepts_the_common_projection():
    prompt = q.decision_prompt(_payload())
    assert tuple(prompt.options) == BIN_OPTIONS


def test_decision_prompt_rejects_extra_fields_or_wrong_bin_order():
    with pytest.raises(ValueError):
        q.decision_prompt(_payload() | {"history": []})
    bad = _payload()
    bad["options"] = list(reversed(bad["options"]))
    with pytest.raises(ValueError):
        q.decision_prompt(bad)


def test_write_jsonl_refuses_to_overwrite(tmp_path):
    out = tmp_path / "predictions.jsonl"
    q._write_jsonl(out, [{"proposal_id": "a", "probabilities": [1.0] + [0.0] * 11}])
    line = out.read_text()
    assert line.endswith("\n")
    assert json.loads(line)["proposal_id"] == "a"
    with pytest.raises(FileExistsError):
        q._write_jsonl(out, [{"proposal_id": "b", "probabilities": [1.0] + [0.0] * 11}])
