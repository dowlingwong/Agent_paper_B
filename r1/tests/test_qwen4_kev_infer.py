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


# --- response handling in the real teacher() path (review m1) -----------------

from types import SimpleNamespace
import urllib.error


def _row(pid):
    return {"proposal_id": pid, "prompt": _payload()}


def _args(tmp_path, out_name="predictions.jsonl", strict=False):
    return SimpleNamespace(
        roster=tmp_path,
        roster_sha256="roster-sha",
        split="train",
        out=tmp_path / out_name,
        receipt=tmp_path / (out_name + ".receipt.json"),
        limit=0,
        url="http://127.0.0.1:9",
        timeout=1.0,
        model="qwen4-35b-a3b",
        max_tokens=256,
        seed=20261206,
        strict_requests=strict,
        progress=0,
    )


def _patch_teacher(monkeypatch, rows, replies, props=None):
    it = iter(replies)

    def fake_post(url, body, timeout):
        item = next(it)
        if isinstance(item, BaseException):
            raise item
        return item

    monkeypatch.setattr(q, "load_roster", lambda root, digest: {"files": {}, "rows": {"train": len(rows)}})
    monkeypatch.setattr(q, "split_rows", lambda root, record, split: list(rows))
    monkeypatch.setattr(q, "_get", lambda url, timeout: dict(props or {"n_ctx": 8192}))
    monkeypatch.setattr(q, "_post", fake_post)


def _valid_reply(prompt_tokens=10, completion_tokens=5):
    return {
        "choices": [{"message": {"content": json.dumps([0.1] * 10 + [0.0, 0.0])}, "finish_reason": "stop"}],
        "usage": {"prompt_tokens": prompt_tokens, "completion_tokens": completion_tokens},
    }


def test_teacher_valid_row_is_one_bin_vector_and_counts_tokens(monkeypatch, tmp_path):
    rows = [_row("p1")]
    _patch_teacher(monkeypatch, rows, [_valid_reply(11, 7)])
    q.teacher(_args(tmp_path, strict=True))
    out = [json.loads(line) for line in (tmp_path / "predictions.jsonl").read_text().splitlines()]
    receipt = json.loads((tmp_path / "predictions.jsonl.receipt.json").read_text())
    assert out[0]["proposal_id"] == "p1"
    assert len(out[0]["probabilities"]) == 12
    assert sum(out[0]["probabilities"]) == pytest.approx(1.0)
    assert out[0]["probabilities"][:10] == pytest.approx([0.1] * 10)
    assert receipt["counts"] == {"valid": 1}
    assert receipt["tokens"] == {"prompt": 11, "completion": 7}
    assert receipt["rows"] == 1


def test_teacher_sum_outside_tolerance_is_invalid_output(monkeypatch, tmp_path):
    rows = [_row("p1")]
    reply = {"choices": [{"message": {"content": "[0.5, 0.5]"}, "finish_reason": "stop"}],
             "usage": {"prompt_tokens": 99, "completion_tokens": 99}}
    _patch_teacher(monkeypatch, rows, [reply])
    q.teacher(_args(tmp_path))
    out = [json.loads(line) for line in (tmp_path / "predictions.jsonl").read_text().splitlines()]
    receipt = json.loads((tmp_path / "predictions.jsonl.receipt.json").read_text())
    assert out == [{"proposal_id": "p1", "invalid": "invalid_output"}]
    assert receipt["counts"] == {"invalid_output": 1}
    # The run's receipts count tokens on valid rows only; the all-row count is a record
    # correction taken from the server log, not a change to this driver's behaviour.
    assert receipt["tokens"] == {"prompt": 0, "completion": 0}


def test_teacher_length_finish_is_truncated_before_parsing(monkeypatch, tmp_path):
    rows = [_row("p1")]
    reply = {"choices": [{"message": {"content": "not json"}, "finish_reason": "length"}]}
    _patch_teacher(monkeypatch, rows, [reply])
    q.teacher(_args(tmp_path))
    out = [json.loads(line) for line in (tmp_path / "predictions.jsonl").read_text().splitlines()]
    assert out == [{"proposal_id": "p1", "invalid": "truncated"}]


def test_teacher_request_failure_is_recorded_and_can_be_strict(monkeypatch, tmp_path):
    rows = [_row("p1")]
    _patch_teacher(monkeypatch, rows, [urllib.error.URLError("connection refused")])
    q.teacher(_args(tmp_path))
    out = [json.loads(line) for line in (tmp_path / "predictions.jsonl").read_text().splitlines()]
    assert out == [{"proposal_id": "p1", "invalid": "request_failed"}]

    _patch_teacher(monkeypatch, rows, [urllib.error.URLError("connection refused")])
    with pytest.raises(SystemExit):
        q.teacher(_args(tmp_path, "strict.jsonl", strict=True))


def test_teacher_reasoning_content_aborts(monkeypatch, tmp_path):
    rows = [_row("p1")]
    reply = {"choices": [{"message": {"content": "[0.0]", "reasoning_content": "thinking"}, "finish_reason": "stop"}]}
    _patch_teacher(monkeypatch, rows, [reply])
    with pytest.raises(SystemExit):
        q.teacher(_args(tmp_path))


def test_teacher_counts_usage_only_for_valid_rows(monkeypatch, tmp_path):
    rows = [_row("p1"), _row("p2")]
    invalid = {"choices": [{"message": {"content": "bad"}, "finish_reason": "stop"}],
               "usage": {"prompt_tokens": 20, "completion_tokens": 7}}
    _patch_teacher(monkeypatch, rows, [_valid_reply(10, 5), invalid])
    q.teacher(_args(tmp_path))
    receipt = json.loads((tmp_path / "predictions.jsonl.receipt.json").read_text())
    assert receipt["counts"] == {"valid": 1, "invalid_output": 1}
    assert receipt["tokens"] == {"prompt": 10, "completion": 5}
