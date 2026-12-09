"""Offline tests for the Step5 blind producer and paired decision scorer."""
from __future__ import annotations

from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from itertools import product
import json
from pathlib import Path
import threading
from types import SimpleNamespace
import urllib.error

import numpy as np
import pytest

from r1.c3.train import kev_decision_value, qwen4_pilot as pilot
from r1.c3.train import step5_dev_blind as step5
from r1.c3.train.types import BIN_OPTIONS


def _config(**updates):
    config = {
        "endpoint": "https://api.stepfun.ai/v1",
        "requested_model": "step-5",
        "reasoning_effort": "low",
        "max_tokens": 1024,
        "temperature": 0.0,
        "top_p": 1.0,
        "timeout_seconds": 120.0,
        "max_transport_attempts": 2,
        "currency": "USD",
        "max_cost": 2.0,
        "input_price_per_million": 1.0,
        "cached_input_price_per_million": 0.1,
        "output_price_per_million": 2.7,
    }
    config.update(updates)
    return config


def _prompt(pid="synthetic"):
    return {
        "state": f"state for {pid}; previous trials only",
        "proposal": "change one hyperparameter",
        "question": "Forecast the immediate audited change.",
        "options": list(BIN_OPTIONS),
    }


def _reply(text=None, *, finish="stop", model="step-5", prompt=10, completion=5):
    return {
        "id": "resp-test",
        "model": model,
        "choices": [{"finish_reason": finish,
                     "message": {"content": (text if isinstance(text, str) else json.dumps(text))
                                 if text is not None else "",
                                 "reasoning_content": "synthetic reasoning"}}],
        "usage": {"prompt_tokens": prompt, "completion_tokens": completion,
                  "prompt_cache_hit_tokens": 4},
    }


def _valid_vector():
    return [1.0] + [0.0] * 11


def _patch_safe_bytes(monkeypatch):
    def captured(path, expected=None):
        raw = Path(path).read_bytes()
        if expected is not None and step5.sha256_bytes(raw) != expected:
            raise ValueError("test hash mismatch")
        return raw
    monkeypatch.setattr(pilot, "captured_bytes", captured)


@contextmanager
def _local_server(handler):
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}/v1"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_prompt_serialization_is_the_original_teacher_projection():
    prompt = _prompt()
    assert step5.prompt_messages(prompt) == pilot.teacher_messages(prompt)
    assert "proposal_id" not in json.dumps(step5.prompt_messages(prompt))
    with pytest.raises(ValueError):
        step5.prompt_messages(prompt | {"history": []})


@pytest.mark.parametrize("text,expected", [
    (json.dumps(_valid_vector()), "valid"),
    (json.dumps([0.1] * 10 + [0.0, 0.0]), "valid"),
    ("```json\n[1.0]\n```", "invalid_output"),
    (json.dumps([0.5, 0.5]), "invalid_output"),
    (json.dumps([True] + [0.0] * 11), "invalid_output"),
    (json.dumps([float("nan")] + [0.0] * 11), "invalid_output"),
    (json.dumps([1.0] + [0.0] * 10), "invalid_output"),
])
def test_interpret_reply_enforces_bare_12_bin_contract(text, expected):
    outcome, vector, metadata = step5.interpret_reply(_reply(text), _config(), step5.prompt_messages(_prompt()))
    assert outcome == expected
    assert metadata["reasoning_content_present"] is True
    if expected == "valid":
        assert len(vector) == 12
        assert sum(vector) == pytest.approx(1.0)


def test_truncation_precedes_parsing_and_content_filter_is_invalid():
    outcome, _, _ = step5.interpret_reply(_reply(_valid_vector(), finish="length"), _config(),
                                          step5.prompt_messages(_prompt()))
    assert outcome == "truncated"
    outcome, _, _ = step5.interpret_reply(_reply(_valid_vector(), finish="content_filter"), _config(),
                                          step5.prompt_messages(_prompt()))
    assert outcome == "invalid_output"


def test_usage_cost_uses_cache_and_marks_missing_usage_as_estimate():
    messages = step5.prompt_messages(_prompt())
    reply = _reply(_valid_vector(), prompt=100, completion=20)
    usage = step5.usage_from_reply(reply, messages, _config())
    assert usage["cached_input_tokens"] == 4
    assert usage["cost"] == pytest.approx((96 * 1.0 + 4 * 0.1 + 20 * 2.7) / 1_000_000)
    assert usage["usage_complete"] is True
    reply.pop("usage")
    usage = step5.usage_from_reply(reply, messages, _config())
    assert usage["usage_complete"] is False
    assert usage["cost_is_estimate"] is True
    assert usage["completion_tokens"] == 1024


def test_synthetic_smoke_records_usage_without_raw_output(tmp_path, monkeypatch):
    _patch_safe_bytes(monkeypatch)
    monkeypatch.setattr(step5, "load_config", lambda path: _config())
    monkeypatch.setattr(step5, "post_chat", lambda *a: _reply(_valid_vector(), model="step-5"))
    out = tmp_path / "smoke.json"
    step5.smoke(SimpleNamespace(config=tmp_path / "config.json", out=out, allow_paid=True))
    receipt = json.loads(out.read_text())
    assert receipt["synthetic_label_free"] is True
    assert receipt["output_valid"] is True
    assert receipt["served_model"] == "step-5"
    assert receipt["usage"]["prompt_tokens"] == 10
    encoded = json.dumps(receipt)
    assert "synthetic reasoning" not in encoded
    assert "Authorization" not in encoded
    assert "probabilities" not in receipt


def test_smoke_charges_prior_receipts_before_a_new_request(tmp_path, monkeypatch):
    _patch_safe_bytes(monkeypatch)
    config = _config()
    monkeypatch.setattr(step5, "load_config", lambda path: config)
    prior = tmp_path / "prior-smoke.json"
    prior.write_text(json.dumps({"config_sha256": step5.config_digest(config), "cost": 2.0,
                                 "output_valid": True, "served_model": "step-5"}))
    monkeypatch.setattr(step5, "post_chat", lambda *a: pytest.fail("request sent over the cumulative cap"))
    with pytest.raises(RuntimeError, match="cost cap"):
        step5.smoke(SimpleNamespace(config=tmp_path / "config.json", out=tmp_path / "smoke.json",
                                    allow_paid=True, prior_smoke=[prior]))


def test_smoke_transport_retry_is_billed_at_conservative_reservation(tmp_path, monkeypatch):
    _patch_safe_bytes(monkeypatch)
    monkeypatch.setattr(step5, "load_config", lambda path: _config())
    calls = []
    def fake_post(*args):
        calls.append(args)
        if len(calls) == 1:
            raise step5.TransportFailure(503, True, "HTTPError")
        return _reply(_valid_vector(), model="step-5")
    monkeypatch.setattr(step5, "post_chat", fake_post)
    out = tmp_path / "smoke.json"
    step5.smoke(SimpleNamespace(config=tmp_path / "config.json", out=out, allow_paid=True))
    receipt = json.loads(out.read_text())
    assert len(receipt["attempts"]) == 2
    assert receipt["cost_is_estimate"] is True
    assert receipt["usage"]["prompt_tokens"] > 10
    assert receipt["cost"] > 0


def test_smoke_charges_a_lost_pending_attempt_before_a_new_request(tmp_path, monkeypatch):
    config = _config()
    monkeypatch.setattr(step5, "load_config", lambda path: config)
    out = tmp_path / "smoke.json"
    pending = tmp_path / "smoke.json.pending.json"
    messages = step5.prompt_messages(step5.synthetic_prompt())
    reservation = step5.Budget(config).reserve(messages)
    pending.write_text(step5.canonical_json({
        "config_sha256": step5.config_digest(config), "attempt": 1, "request_sent": True,
        "reserved_cost": reservation, "prompt_tokens": step5.prompt_token_upper_bound(messages),
        "completion_tokens": config["max_tokens"], "currency": config["currency"],
    }).decode())
    calls = []
    def fake_post(*args):
        calls.append(args)
        return _reply(_valid_vector(), model="step-5")
    monkeypatch.setattr(step5, "post_chat", fake_post)
    step5.smoke(SimpleNamespace(config=tmp_path / "config.json", out=out, allow_paid=True))
    receipt = json.loads(out.read_text())
    assert len(calls) == 1  # the lost attempt consumes the first of the two allowed sends
    assert receipt["attempts"][0]["error_class"] == "PendingAttemptLost"
    assert receipt["attempts"][0]["attempt"] == 1
    assert receipt["attempts"][1]["attempt"] == 2
    assert receipt["cost"] >= reservation
    assert receipt["cost_is_estimate"] is True
    assert not pending.exists()


def test_smoke_refuses_orphaned_pending_marker_for_a_different_out(tmp_path, monkeypatch):
    config = _config()
    monkeypatch.setattr(step5, "load_config", lambda path: config)
    messages = step5.prompt_messages(step5.synthetic_prompt())
    orphan = tmp_path / "other-smoke.json.pending.json"
    orphan.write_text(step5.canonical_json({
        "config_sha256": step5.config_digest(config), "attempt": 1, "request_sent": True,
        "reserved_cost": step5.Budget(config).reserve(messages),
        "prompt_tokens": step5.prompt_token_upper_bound(messages),
        "completion_tokens": config["max_tokens"], "currency": config["currency"],
    }).decode())
    monkeypatch.setattr(step5, "post_chat", lambda *a: pytest.fail("request sent with an orphaned marker"))
    with pytest.raises(ValueError, match="different --out"):
        step5.smoke(SimpleNamespace(config=tmp_path / "config.json", out=tmp_path / "smoke.json",
                                    allow_paid=True))
    assert orphan.exists()


def test_smoke_malformed_200_is_charged_and_capped(tmp_path, monkeypatch):
    config = _config()
    monkeypatch.setattr(step5, "load_config", lambda path: config)
    calls = []
    def fake_post(*args):
        calls.append(args)
        return []
    monkeypatch.setattr(step5, "post_chat", fake_post)
    out = tmp_path / "smoke.json"
    with pytest.raises(SystemExit, match="smoke failed"):
        step5.smoke(SimpleNamespace(config=tmp_path / "config.json", out=out, allow_paid=True))
    receipt = json.loads(out.read_text())
    assert len(calls) == 2
    assert receipt["outcome"] == "request_failed"
    assert all(attempt["error_class"] == "MalformedUsage" for attempt in receipt["attempts"])
    assert receipt["cost_is_estimate"] is True
    assert not (tmp_path / "smoke.json.pending.json").exists()



def test_truncated_synthetic_smoke_blocks_dev_collection(tmp_path, monkeypatch):
    _patch_safe_bytes(monkeypatch)
    monkeypatch.setattr(step5, "load_config", lambda path: _config())
    monkeypatch.setattr(step5, "post_chat", lambda *a: _reply(_valid_vector(), finish="length", model="step-5"))
    out = tmp_path / "smoke.json"
    with pytest.raises(SystemExit, match="smoke failed"):
        step5.smoke(SimpleNamespace(config=tmp_path / "config.json", out=out, allow_paid=True))
    receipt = json.loads(out.read_text())
    assert receipt["output_valid"] is False
    assert receipt["outcome"] == "truncated"


def test_budget_reservation_stops_before_a_request():
    budget = step5.Budget(_config(max_cost=0.000001))
    with pytest.raises(RuntimeError, match="cost cap"):
        budget.check(step5.prompt_messages(_prompt()))


@pytest.mark.parametrize("status,retryable", [(400, False), (401, False), (408, True), (429, True), (500, True), (503, True)])
def test_http_failure_retry_classification(monkeypatch, status, retryable):
    monkeypatch.setenv("STEP_API_KEY", "test-only-not-a-real-key")
    class FakeOpener:
        def open(self, request, timeout):
            raise urllib.error.HTTPError(request.full_url, status, "test", {}, None)
    monkeypatch.setattr(step5, "OPENER", FakeOpener())
    with pytest.raises(step5.TransportFailure) as caught:
        step5.post_chat(_config(), step5.prompt_messages(_prompt()))
    assert caught.value.status == status
    assert caught.value.retryable is retryable


def test_post_chat_real_local_http_contract_and_official_cache_field(monkeypatch):
    monkeypatch.setenv("STEP_API_KEY", "local-test-key")
    captured = {}
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            captured["path"] = self.path
            captured["authorization"] = self.headers.get("Authorization")
            captured["content_type"] = self.headers.get("Content-Type")
            captured["body"] = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            reply = _reply(_valid_vector(), model="step-5")
            reply["usage"] = {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15,
                              "cached_tokens": 4}
            raw = json.dumps(reply).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        def log_message(self, *args):
            pass
    with _local_server(Handler) as endpoint:
        config = _config(endpoint=endpoint, timeout_seconds=5)
        messages = step5.prompt_messages(_prompt())
        reply = step5.post_chat(config, messages)
    assert captured["path"] == "/v1/chat/completions"
    assert captured["authorization"] == "Bearer local-test-key"
    assert captured["content_type"] == "application/json"
    assert captured["body"] == {"model": "step-5", "messages": messages, "temperature": 0.0,
                                "top_p": 1.0, "max_tokens": 1024, "reasoning_effort": "low",
                                "stream": False}
    usage = step5.usage_from_reply(reply, messages, config)
    assert usage["cached_input_tokens"] == 4
    assert usage["cost"] == pytest.approx((6 * 1.0 + 4 * 0.1 + 5 * 2.7) / 1_000_000)


def test_post_chat_real_local_http_429_is_retryable_with_retry_after(monkeypatch):
    monkeypatch.setenv("STEP_API_KEY", "local-test-key")
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            self.send_response(429)
            self.send_header("Retry-After", "2")
            self.send_header("Content-Length", "2")
            self.end_headers()
            self.wfile.write(b"{}")
        def log_message(self, *args):
            pass
    with _local_server(Handler) as endpoint:
        with pytest.raises(step5.TransportFailure) as caught:
            step5.post_chat(_config(endpoint=endpoint, timeout_seconds=5), step5.prompt_messages(_prompt()))
    assert caught.value.status == 429
    assert caught.value.retryable is True
    assert caught.value.retry_after == 2.0


def test_post_chat_refuses_redirect_without_following_authenticated_request(monkeypatch):
    monkeypatch.setenv("STEP_API_KEY", "local-test-key")
    calls = []
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            calls.append(self.path)
            self.send_response(302)
            self.send_header("Location", "/redirected")
            self.send_header("Content-Length", "0")
            self.end_headers()
        def log_message(self, *args):
            pass
    with _local_server(Handler) as endpoint:
        with pytest.raises(step5.TransportFailure) as caught:
            step5.post_chat(_config(endpoint=endpoint, timeout_seconds=5), step5.prompt_messages(_prompt()))
    assert caught.value.status == 302
    assert caught.value.retryable is False
    assert calls == ["/v1/chat/completions"]


def test_config_requires_exact_schema_and_https_endpoint(tmp_path, monkeypatch):
    _patch_safe_bytes(monkeypatch)
    path = tmp_path / "config.json"
    path.write_text(json.dumps(_config()))
    assert step5.load_config(path)["requested_model"] == "step-5"
    path.write_text(json.dumps(_config(endpoint="http://api.stepfun.ai/v1")))
    with pytest.raises(ValueError, match="HTTPS"):
        step5.load_config(path)
    path.write_text(json.dumps(_config() | {"unexpected": 1}))
    with pytest.raises(ValueError, match="config keys"):
        step5.load_config(path)


def test_decision_outcome_matches_frozen_kev_accounting_for_every_combination():
    mapping = {
        "agree": "agree",
        "left_only_runs": "kev_only_runs",
        "right_only_runs": "baseline_only_runs",
        "left_only_keeps": "kev_only_keeps",
        "right_only_keeps": "baseline_only_keeps",
    }
    for run_left, run_right, keep_left, keep_right in product((0, 1), repeat=4):
        group, values = step5.decision_outcome(run_left, run_right, keep_left, keep_right, 0.4)
        old_group, old_values = kev_decision_value.outcome((run_left, run_right),
                                                          (keep_left, keep_right), 0.4)
        assert mapping[group] == old_group
        assert values == pytest.approx(old_values)


def _synthetic_rosters():
    tasks = ["digits_mlp", "openml_breast_w", "openml_climate", "openml_credit_approval",
             "openml_ionosphere", "openml_sonar", "tabular_mlp"]
    train, dev, labels = [], [], []
    low, high = np.eye(12)[[1, 10]].tolist()
    for task_index, node in enumerate(tasks):
        train.append({"proposal_id": f"train-{node}", "node": node, "instance": f"{node}-train", "y": high})
        for start_index in range(3):
            for row_index in range(9):
                pid = f"dev-{node}-{start_index}-{row_index}"
                dev.append({"proposal_id": pid, "node": node, "instance": f"{node}-start-{start_index}",
                            "y": low if row_index % 2 else high, "sigma_node": 2.0,
                            "sigma_cmp": 1.0, "delta_hat": 1.0})
                labels.append({"proposal_id": pid, "delta_label": 1.0,
                               "soft_parameters": {"k_label": 5}})
    # 7 tasks * 3 starts * 9 rows = 189; trim to the frozen 181 while keeping all starts.
    dev, labels = dev[:181], labels[:181]
    labels.append({"proposal_id": "extra-released-train-label", "delta_label": 0.0,
                   "soft_parameters": {"k_label": 5}})
    return train, dev, labels, low, high


def _prediction_rows(dev, valid_ids, vector):
    return [{"proposal_id": row["proposal_id"],
             **({"probabilities": vector} if row["proposal_id"] in valid_ids else {"invalid": "invalid_output"})}
            for row in dev]


def test_scorer_reports_pair_denominators_and_public_summary_has_no_row_data(monkeypatch):
    train, dev, labels, low, high = _synthetic_rosters()
    all_ids = {row["proposal_id"] for row in dev}
    qwen_ids = set(list(sorted(all_ids))[:124])
    step5_ids = set(sorted(all_ids)[:175])
    monkeypatch.setattr(step5, "DEV_IDS_SHA", step5.id_set_digest(all_ids))
    monkeypatch.setattr(step5, "QWEN4_124_IDS_SHA", step5.id_set_digest(qwen_ids))
    result = step5.score_rosters(
        train, dev, _prediction_rows(dev, step5_ids, high), _prediction_rows(dev, qwen_ids, low),
        _prediction_rows(dev, all_ids, high), labels, draws=50,
    )
    assert result["full_181"]["step5_vs_train_mean"]["rps"]["paired_rows"] == 175
    assert result["qwen4_124"]["step5_valid"] == len(step5_ids & qwen_ids)
    assert result["qwen4_124"]["step5_missing"] == len(qwen_ids - step5_ids)
    decisions = result["full_181"]["step5_vs_train_mean"]["decisions"]
    assert sum(decisions["run_table"].values()) == 175
    assert sum(decisions["keep_table_given_both_run"].values()) == decisions["counts"]["both_run"]
    freeze = {
        "failures_sha256": "f" * 64, "prompt_serialization_sha256": "p" * 64,
        "requested_model": "step-5", "served_model": "step-5", "config": _config(),
        "api_requests": 175, "total_api_requests": 176, "transport_retries": 0,
        "smoke_requests": 1, "smoke_failed_receipts": 0, "smoke_transport_retries": 0,
        "tokens": {}, "dev_tokens": {}, "smoke_tokens": {}, "usage_complete": True,
        "cost": 0.1, "cost_is_estimate": False, "currency": "USD", "budget": 2.0,
        "row_failure_rate": 6 / 181,
    }
    result |= {"roster_sha256": step5.ROSTER_SHA, "predictions_sha256": "a" * 64,
               "freeze_sha256": "0" * 64, "dev_starts_also_present_in_kev_phase1_count": 21,
               "exclusions": {}, "code": {}}
    public = step5.public_summary(result, freeze)
    encoded = json.dumps(public, sort_keys=True)
    for forbidden in ("proposal_id", "instance", "probabilities", "delta_label", "sigma_node", "sigma_cmp"):
        assert f'"{forbidden}"' not in encoded
    assert "dev-digits_mlp" not in encoded
    assert "-start-" not in encoded
    assert "endpoint" not in public["model"]["settings"]
    assert "gain_z" not in encoded
    assert "pooled_excluding_case" not in encoded
    assert isinstance(public["full_181"]["step5_vs_train_mean"]["rps"]["by_task"]["digits_mlp"]["search_starts"], int)


def test_rps_pairwise_helper_matches_frozen_pilot_scorer_exactly():
    train, dev, labels, low, high = _synthetic_rosters()
    all_ids = {row["proposal_id"] for row in dev}
    qwen_ids = set(list(sorted(all_ids))[:124])
    qwen_rows = _prediction_rows(dev, qwen_ids, low)
    kev_rows = _prediction_rows(dev, all_ids, high)
    legacy = pilot.score(train, dev, {"qwen4": qwen_rows, "kev-4b": kev_rows}, draws=50)
    dev_by_id = pilot._indexed(dev)
    qwen = pilot.predictions(qwen_rows, all_ids)[0]
    kev = pilot.predictions(kev_rows, all_ids)[0]
    ours = step5._rps_comparison("qwen4", "kev-4b", qwen, kev, qwen_ids, dev_by_id, 50)
    columns = legacy["columns"]
    indices = [columns.index("qwen4"), columns.index("kev-4b"), columns.index("qwen4 - kev-4b")]
    assert ours["pooled"]["estimate"] == pytest.approx([legacy["pooled"]["estimate"][i] for i in indices])
    assert np.asarray(ours["pooled"]["ci95"]) == pytest.approx(
        np.asarray([legacy["pooled"]["ci95"][i] for i in indices]))
    assert ours["equal_task"]["estimate"] == pytest.approx([legacy["equal_task"]["estimate"][i] for i in indices])
    for node in ours["by_task"]:
        assert ours["by_task"][node]["estimate"] == pytest.approx(
            [legacy["by_task"][node]["estimate"][i] for i in indices])


def test_scorer_reports_zero_step5_coverage_without_imputing_estimates(monkeypatch):
    train, dev, labels, low, high = _synthetic_rosters()
    all_ids = {row["proposal_id"] for row in dev}
    qwen_ids = set(list(sorted(all_ids))[:124])
    monkeypatch.setattr(step5, "DEV_IDS_SHA", step5.id_set_digest(all_ids))
    monkeypatch.setattr(step5, "QWEN4_124_IDS_SHA", step5.id_set_digest(qwen_ids))
    result = step5.score_rosters(
        train, dev, _prediction_rows(dev, set(), high), _prediction_rows(dev, qwen_ids, low),
        _prediction_rows(dev, all_ids, high), labels, draws=20,
    )
    assert result["coverage"]["step5"]["valid"] == 0
    assert result["full_181"]["step5_vs_train_mean"]["rps"] is None
    assert result["qwen4_124"]["comparisons"]["step5_vs_qwen4"]["paired_rows"] == 0
    assert result["full_181"]["reference_kev-4b_vs_train_mean"]["rps"]["paired_rows"] == 181


def _run_fixture(tmp_path, monkeypatch):
    _patch_safe_bytes(monkeypatch)
    config = _config()
    dev = [
        {"proposal_id": "d1", "node": "node", "instance": "start", "prompt": _prompt("d1")},
        {"proposal_id": "d2", "node": "node", "instance": "start", "prompt": _prompt("d2")},
    ]
    summary = {"prompt_serialization_sha256": "a" * 64,
               "dev_by_task": {"node": {"rows": 2, "search_starts": 1}}}
    monkeypatch.setattr(step5, "load_config", lambda path: config)
    monkeypatch.setattr(step5, "load_roster", lambda root: ({}, [], dev, summary))
    smoke_path = tmp_path / "smoke.json"
    smoke_path.write_text(json.dumps({
        "config_sha256": step5.config_digest(config), "output_valid": True,
        "served_model": "step-5", "cost": 0.001, "cost_is_estimate": False,
        "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15,
                  "cached_input_tokens": 0, "usage_complete": True},
        "attempts": [{"outcome": "valid"}],
    }))
    return config, dev, smoke_path


def _manual_run(tmp_path, config, smoke_path, *, prompt="a" * 64):
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    (run_dir / "RUN.json").write_text(json.dumps({
        "schema": step5.SCHEMA + "-run/1",
        "config": config, "config_sha256": step5.config_digest(config),
        "roster_sha256": step5.ROSTER_SHA, "dev_inputs_sha256": step5.DEV_INPUT_SHA,
        "prompt_serialization_sha256": prompt,
        "smoke_receipts": [str(smoke_path)], "smoke_receipt_sha256": [step5.file_sha256(smoke_path)],
        "smoke_cost": 0.001, "smoke_cost_is_estimate": False,
        "smoke_api_requests": 1, "smoke_failed_receipts": 0,
        "smoke_served_model": "step-5", "code": step5.code_hashes(),
    }))
    (run_dir / "predictions.jsonl").write_text("")
    (run_dir / "attempts.jsonl").write_text("")
    return run_dir


def test_infer_resumes_by_id_retries_transport_only_and_freezes_before_labels(tmp_path, monkeypatch):
    config, dev, smoke_path = _run_fixture(tmp_path, monkeypatch)
    calls = []
    def fake_post(config, messages):
        calls.append(messages)
        if len(calls) == 1:
            raise step5.TransportFailure(429, True, "HTTPError")
        if len(calls) == 2:
            return _reply(_valid_vector(), model="step-5")
        return _reply("not json", model="step-5")
    monkeypatch.setattr(step5, "post_chat", fake_post)
    args = SimpleNamespace(roster=tmp_path / "roster", config=tmp_path / "config.json",
                           prompt_sha256="a" * 64, smoke=[smoke_path], run_dir=tmp_path / "run",
                           allow_paid=True)
    step5.infer(args)
    assert len(calls) == 3
    predictions = step5.read_jsonl(tmp_path / "run" / "predictions.jsonl")
    assert predictions[0]["probabilities"] == _valid_vector()
    assert predictions[1] == {"proposal_id": "d2", "invalid": "invalid_output"}
    step5.infer(args)
    assert len(calls) == 3  # terminal IDs are not requested again
    step5.freeze(SimpleNamespace(roster=args.roster, run_dir=args.run_dir))
    freeze = json.loads((args.run_dir / "FREEZE.json").read_text())
    assert freeze["targets_read"] is False
    assert freeze["valid"] == 1
    assert freeze["failures"] == {"invalid_output": 1}
    assert freeze["api_requests"] == 3
    assert freeze["transport_retries"] == 1
    assert freeze["cost_is_estimate"] is True
    assert freeze["valid_by_task"] == {"node": 1}
    # A wrong independently accepted digest stops before any target read.
    monkeypatch.setattr(pilot, "read_rows", lambda *a, **k: pytest.fail("target read before freeze verification"))
    with pytest.raises(ValueError, match="independently accepted digest"):
        step5.score(SimpleNamespace(run_dir=args.run_dir, freeze_sha256="0" * 64))


def test_freeze_refuses_duplicate_or_missing_prediction_ids(tmp_path, monkeypatch):
    _config_value, dev, smoke_path = _run_fixture(tmp_path, monkeypatch)
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    config = _config()
    (run_dir / "RUN.json").write_text(json.dumps({
        "schema": step5.SCHEMA + "-run/1",
        "config": config, "config_sha256": step5.config_digest(config),
        "roster_sha256": step5.ROSTER_SHA, "dev_inputs_sha256": step5.DEV_INPUT_SHA,
        "prompt_serialization_sha256": "a" * 64,
        "smoke_receipts": [str(smoke_path)], "smoke_receipt_sha256": [step5.file_sha256(smoke_path)],
        "smoke_cost": 0.001, "smoke_api_requests": 1, "smoke_failed_receipts": 0,
        "smoke_served_model": "step-5", "code": step5.code_hashes(),
    }))
    (run_dir / "predictions.jsonl").write_text(json.dumps({"proposal_id": "d1", "probabilities": _valid_vector()}) + "\n")
    (run_dir / "attempts.jsonl").write_text(json.dumps({"proposal_id": "d1", "attempt": 1,
                                                        "outcome": "valid", "actual_model": "step-5",
                                                        "probabilities": _valid_vector(), "usage": {"cost": 0.0}}) + "\n")
    with pytest.raises(ValueError, match="exactly one terminal row"):
        step5.freeze(SimpleNamespace(roster=tmp_path / "roster", run_dir=run_dir))


def test_nonretryable_http_failure_stops_without_freeze(tmp_path, monkeypatch):
    config, dev, smoke_path = _run_fixture(tmp_path, monkeypatch)
    def fake_post(config, messages):
        raise step5.TransportFailure(400, False, "HTTPError")
    monkeypatch.setattr(step5, "post_chat", fake_post)
    args = SimpleNamespace(roster=tmp_path / "roster", config=tmp_path / "config.json",
                           prompt_sha256="a" * 64, smoke=[smoke_path], run_dir=tmp_path / "run",
                           allow_paid=True)
    with pytest.raises(SystemExit, match="non-retryable"):
        step5.infer(args)
    stop = json.loads((args.run_dir / "RUN_STOPPED.json").read_text())
    assert stop["reason"] == "non_retryable_http_failure"
    assert stop["http_status"] == 400
    assert not (args.run_dir / "FREEZE.json").exists()
    assert step5.read_jsonl(args.run_dir / "predictions.jsonl") == []
    with pytest.raises(ValueError, match="resume refuses"):
        step5.infer(args)
    with pytest.raises(ValueError, match="no freeze is permitted"):
        step5.freeze(SimpleNamespace(roster=args.roster, run_dir=args.run_dir))


def test_crash_recovery_refuses_nonretryable_failure_without_freeze(tmp_path, monkeypatch):
    config, dev, smoke_path = _run_fixture(tmp_path, monkeypatch)
    run_dir = _manual_run(tmp_path, config, smoke_path)
    with (run_dir / "attempts.jsonl").open("wb") as fh:
        for row in dev:
            fh.write(step5.canonical_json({"proposal_id": row["proposal_id"], "attempt": 1,
                                           "request_sent": True, "outcome": "request_failed",
                                           "http_status": 400, "error_class": "HTTPError",
                                           "retryable": False}))
    monkeypatch.setattr(step5, "post_chat", lambda *a: pytest.fail("non-retryable failure was retried"))
    args = SimpleNamespace(roster=tmp_path / "roster", config=tmp_path / "config.json",
                           prompt_sha256="a" * 64, smoke=[smoke_path], run_dir=run_dir,
                           allow_paid=True)
    with pytest.raises(SystemExit, match="non-retryable"):
        step5.infer(args)
    stop = json.loads((run_dir / "RUN_STOPPED.json").read_text())
    assert stop["reason"] == "non_retryable_http_failure"
    assert step5.read_jsonl(run_dir / "predictions.jsonl") == []
    with pytest.raises(ValueError, match="no freeze is permitted"):
        step5.freeze(SimpleNamespace(roster=args.roster, run_dir=run_dir))


def test_pending_attempt_is_charged_and_counts_against_the_cap(tmp_path, monkeypatch):
    config, dev, smoke_path = _run_fixture(tmp_path, monkeypatch)
    run_dir = _manual_run(tmp_path, config, smoke_path)
    messages = step5.prompt_messages(dev[0]["prompt"])
    reservation = step5.Budget(config).reserve(messages)
    (run_dir / step5.PENDING_NAME).write_text(json.dumps({
        "proposal_id": "d1", "attempt": 1, "request_sent": True,
        "reserved_cost": reservation,
        "prompt_tokens": step5.prompt_token_upper_bound(messages),
        "completion_tokens": config["max_tokens"], "currency": config["currency"],
    }))
    calls = []
    def fake_post(config, messages):
        calls.append(messages)
        return _reply(_valid_vector(), model="step-5")
    monkeypatch.setattr(step5, "post_chat", fake_post)
    args = SimpleNamespace(roster=tmp_path / "roster", config=tmp_path / "config.json",
                           prompt_sha256="a" * 64, smoke=[smoke_path], run_dir=run_dir,
                           allow_paid=True)
    step5.infer(args)
    attempts = step5.read_jsonl(run_dir / "attempts.jsonl")
    d1 = [row for row in attempts if row["proposal_id"] == "d1"]
    assert d1[0]["error_class"] == "PendingAttemptLost"
    assert d1[0]["attempt"] == 1 and d1[0]["usage"]["cost"] == pytest.approx(reservation)
    assert len(d1) == 2 and d1[1]["outcome"] == "valid"  # the capped retry is the second attempt
    assert len(calls) == 2
    assert not (run_dir / step5.PENDING_NAME).exists()
    step5.freeze(SimpleNamespace(roster=args.roster, run_dir=run_dir))
    freeze = json.loads((run_dir / "FREEZE.json").read_text())
    assert freeze["transport_retries"] == 1
    assert freeze["cost_is_estimate"] is True


def test_public_summary_suppresses_cells_below_five_rows():
    estimate = {"estimate": 0.1, "ci95": [0.0, 0.2]}
    comparison = {
        "paired_rows": 6,
        "rps": {
            "paired_rows": 6, "paired_search_starts": 2, "tasks_in_estimate": ["one", "five"],
            "single_start_tasks": [], "left": "a", "right": "b", "columns": [],
            "by_task": {"one": {"rows": 1, "search_starts": 1} | estimate,
                        "five": {"rows": 5, "search_starts": 2} | estimate},
            "pooled": estimate, "equal_task": estimate,
        },
        "decisions": {
            "paired_rows": 6, "counts": {}, "run_table": {}, "keep_table_given_both_run": {},
            "totals_by_direction": {"left_only_runs": {"rows": 1, "candidate_gain": 1.0,
                                                       "net_runs": 1, "retained_gain": 1.0,
                                                       "net_utility": 0.9},
                                    "agree": {"rows": 5, "candidate_gain": 0.0,
                                              "net_runs": 0, "retained_gain": 0.0, "net_utility": 0.0}},
            "by_task": {"one": {"rows": 1, "search_starts": 1} | estimate,
                        "five": {"rows": 5, "search_starts": 2} | estimate},
            "pooled": estimate, "equal_task": estimate,
            "case_sensitivity": {"largest_negative": {"task": "one", "direction": "left_only_runs",
                                                       "net_utility_bin": "(-1, -0.1]"},
                                 "largest_positive": {"task": "five", "direction": "agree",
                                                      "net_utility_bin": "[0, 0.1)"}},
        },
    }
    public = step5._public_comparison(comparison)
    assert public["rps"]["by_task"]["one"] == {"rows": 1, "search_starts": 1, "suppressed": True}
    assert public["rps"]["by_task"]["five"]["suppressed"] is False
    assert public["decisions"]["totals_by_direction"]["left_only_runs"] == {"rows": 1, "suppressed": True}
    # Joint rule: a small cell in either decision partition suppresses the whole
    # decision block, including the otherwise large direction group.
    assert public["decisions"]["totals_by_direction"]["agree"]["suppressed"] is True
    assert "net_utility" not in public["decisions"]["totals_by_direction"]["agree"]
    # Complementary suppression: the one-row task and one-row direction are
    # each 1..4 rows, so the pooled and equal-task aggregates are hidden too.
    assert public["rps"]["pooled"] == {"rows": 6, "suppressed": True}
    assert public["rps"]["equal_task"] == {"rows": 6, "suppressed": True}
    assert public["decisions"]["pooled"] == {"rows": 6, "suppressed": True}
    assert public["decisions"]["equal_task"] == {"rows": 6, "suppressed": True}
    assert public["decisions"]["case_sensitivity"]["largest_negative"] == {"suppressed": True}
    assert public["decisions"]["case_sensitivity"]["largest_positive"] == {"suppressed": True}


def test_public_summary_complementary_suppression_blocks_task_subtraction_p5c():
    """p5c: pooled minus published task cells must not recover a single-row task."""
    estimate = {"estimate": 0.1, "ci95": [0.0, 0.2]}
    tasks = {f"task{i}": {"rows": 27, "search_starts": 3} | estimate for i in range(6)}
    tasks["single"] = {"rows": 1, "search_starts": 1} | estimate
    comparison = {
        "paired_rows": 163,
        "rps": {
            "paired_rows": 163, "paired_search_starts": 19,
            "tasks_in_estimate": [*tasks], "single_start_tasks": ["single"],
            "left": "a", "right": "b", "columns": [],
            "by_task": tasks, "pooled": estimate, "equal_task": estimate,
        },
        "decisions": {
            "paired_rows": 163, "counts": {}, "run_table": {}, "keep_table_given_both_run": {},
            "totals_by_direction": {"agree": {"rows": 163, "candidate_gain": 0.0,
                                              "net_runs": 0, "retained_gain": 0.0,
                                              "net_utility": 0.0}},
            "by_task": tasks, "pooled": estimate, "equal_task": estimate,
            "case_sensitivity": {"largest_negative": {"task": "single", "direction": "agree",
                                                       "net_utility_bin": "[0, 0.1]"},
                                 "largest_positive": {"task": "task0", "direction": "agree",
                                                      "net_utility_bin": "[0, 0.1]"}},
        },
    }
    public = step5._public_comparison(comparison)
    assert public["rps"]["by_task"]["single"] == {"rows": 1, "search_starts": 1, "suppressed": True}
    assert public["rps"]["by_task"]["task0"]["suppressed"] is False
    assert public["rps"]["pooled"] == {"rows": 163, "suppressed": True}
    assert public["rps"]["equal_task"] == {"rows": 163, "suppressed": True}
    assert "estimate" not in public["rps"]["pooled"]
    # No published aggregate can now be differenced against the six task cells.
    assert all("estimate" not in cell for cell in public["rps"]["by_task"].values()
               if cell["suppressed"])


def test_public_summary_complementary_suppression_blocks_direction_subtraction_p5b():
    """p5b: pooled net utility minus published directions must not recover one row."""
    estimate = {"estimate": 0.1, "ci95": [0.0, 0.2]}
    tasks = {f"task{i}": {"rows": 26, "search_starts": 3} | estimate for i in range(7)}
    tasks["task0"]["rows"] = 25  # 180 agreeing rows + 1 disagreeing row = 181
    comparison = {
        "paired_rows": 181,
        "rps": {
            "paired_rows": 181, "paired_search_starts": 21, "tasks_in_estimate": [*tasks],
            "single_start_tasks": [], "left": "a", "right": "b", "columns": [],
            "by_task": tasks, "pooled": estimate, "equal_task": estimate,
        },
        "decisions": {
            "paired_rows": 181, "counts": {}, "run_table": {}, "keep_table_given_both_run": {},
            "totals_by_direction": {
                "agree": {"rows": 180, "candidate_gain": 0.0, "net_runs": 0,
                          "retained_gain": 0.0, "net_utility": 0.0},
                "left_only_runs": {"rows": 1, "candidate_gain": -0.267595,
                                   "net_runs": 1, "retained_gain": -0.167595,
                                   "net_utility": -0.267595},
            },
            "by_task": tasks,
            "pooled": {"estimate": [-1.0, -1.0, -0.267595], "ci95": [[-1.0] * 3, [0.0] * 3]},
            "equal_task": estimate,
            "case_sensitivity": {"largest_negative": {"task": "task0", "direction": "left_only_runs",
                                                       "net_utility_bin": "(-1, -0.1]"},
                                 "largest_positive": {"task": "task1", "direction": "agree",
                                                      "net_utility_bin": "[0, 0.1]"}},
        },
    }
    public = step5._public_comparison(comparison)
    assert public["decisions"]["totals_by_direction"]["left_only_runs"] == {"rows": 1, "suppressed": True}
    assert public["decisions"]["pooled"] == {"rows": 181, "suppressed": True}
    assert "estimate" not in public["decisions"]["pooled"]
    assert public["decisions"]["case_sensitivity"]["largest_negative"] == {"suppressed": True}
    # Joint rule: the 1-row direction hides the full task split and every direction value.
    assert public["decisions"]["totals_by_direction"]["agree"]["suppressed"] is True


def test_public_summary_joint_suppression_blocks_task_partition_recovery_p5c_joint():
    """p5c-joint: a small decision task must also hide the fully published direction split."""
    estimate = {"estimate": 0.1, "ci95": [0.0, 0.2]}
    tasks = {f"task{i}": {"rows": 26, "search_starts": 3} | estimate for i in range(6)}
    tasks["single"] = {"rows": 1, "search_starts": 1} | estimate
    rps_tasks = {f"task{i}": {"rows": 26, "search_starts": 3} | estimate for i in range(7)}
    comparison = {
        "paired_rows": 157,
        "rps": {
            "paired_rows": 157, "paired_search_starts": 19,
            "tasks_in_estimate": [*rps_tasks], "single_start_tasks": [],
            "left": "a", "right": "b", "columns": [],
            "by_task": rps_tasks, "pooled": estimate, "equal_task": estimate,
        },
        "decisions": {
            "paired_rows": 157, "counts": {}, "run_table": {}, "keep_table_given_both_run": {},
            "totals_by_direction": {
                "agree": {"rows": 148, "candidate_gain": 0.0, "net_runs": 0,
                          "retained_gain": 0.0, "net_utility": 0.0},
                "left_only_runs": {"rows": 9, "candidate_gain": 0.0, "net_runs": 9,
                                   "retained_gain": 0.0, "net_utility": -0.9},
            },
            "by_task": tasks, "pooled": estimate, "equal_task": estimate,
            "case_sensitivity": {"largest_negative": {"task": "single", "direction": "agree",
                                                       "net_utility_bin": "(-1, -0.1]"},
                                 "largest_positive": {"task": "task0", "direction": "agree",
                                                      "net_utility_bin": "[0, 0.1)"}},
        },
    }
    public = step5._public_comparison(comparison)
    # The 1-row task is hidden AND the fully published direction split is hidden,
    # so the same rows cannot be recovered by subtracting one split from the other.
    assert all(cell["suppressed"] is True for cell in public["decisions"]["by_task"].values())
    for cell in public["decisions"]["totals_by_direction"].values():
        assert set(cell) == {"rows", "suppressed"}
        assert cell["suppressed"] is True
    assert public["decisions"]["pooled"] == {"rows": 157, "suppressed": True}
    assert public["decisions"]["equal_task"] == {"rows": 157, "suppressed": True}
    # RPS is a separate partition and stays published because all its cells are large.
    assert public["rps"]["pooled"]["suppressed"] is False
    assert public["rps"]["by_task"]["task0"]["suppressed"] is False


def test_public_summary_joint_suppression_blocks_direction_partition_recovery_p5b_joint():
    """p5b-joint: a small direction must also hide the fully published task split."""
    estimate = {"estimate": 0.1, "ci95": [0.0, 0.2]}
    tasks = {f"task{i}": {"rows": 26, "search_starts": 3} | estimate for i in range(6)}
    tasks["task6"] = {"rows": 25, "search_starts": 3} | estimate
    rps_tasks = {f"task{i}": {"rows": 26, "search_starts": 3} | estimate for i in range(6)}
    rps_tasks["task6"] = {"rows": 25, "search_starts": 3} | estimate
    comparison = {
        "paired_rows": 181,
        "rps": {
            "paired_rows": 181, "paired_search_starts": 21, "tasks_in_estimate": [*rps_tasks],
            "single_start_tasks": [], "left": "a", "right": "b", "columns": [],
            "by_task": rps_tasks, "pooled": estimate, "equal_task": estimate,
        },
        "decisions": {
            "paired_rows": 181, "counts": {}, "run_table": {}, "keep_table_given_both_run": {},
            "totals_by_direction": {
                "agree": {"rows": 180, "candidate_gain": 0.0, "net_runs": 0,
                          "retained_gain": 0.0, "net_utility": 0.0},
                "left_only_runs": {"rows": 1, "candidate_gain": -0.267595,
                                   "net_runs": 1, "retained_gain": -0.167595,
                                   "net_utility": -0.267595},
            },
            "by_task": tasks,
            "pooled": {"estimate": [-1.0, -1.0, -0.267595], "ci95": [[-1.0] * 3, [0.0] * 3]},
            "equal_task": estimate,
            "case_sensitivity": {"largest_negative": {"task": "task0", "direction": "left_only_runs",
                                                       "net_utility_bin": "(-1, -0.1]"},
                                 "largest_positive": {"task": "task1", "direction": "agree",
                                                      "net_utility_bin": "[0, 0.1)"}},
        },
    }
    public = step5._public_comparison(comparison)
    # The 1-row direction is hidden AND every fully sized task cell is hidden.
    assert all(cell["suppressed"] is True for cell in public["decisions"]["by_task"].values())
    for cell in public["decisions"]["totals_by_direction"].values():
        assert set(cell) == {"rows", "suppressed"}
        assert cell["suppressed"] is True
    assert public["decisions"]["pooled"] == {"rows": 181, "suppressed": True}
    assert "estimate" not in public["decisions"]["pooled"]
    assert public["decisions"]["case_sensitivity"]["largest_negative"] == {"suppressed": True}
    assert public["decisions"]["case_sensitivity"]["largest_positive"] == {"suppressed": True}


def _publication_comparison(*, task_rows, direction_rows, rps_rows=None):
    """Minimal private comparison for the public-summary scope tests."""
    estimate = {"estimate": 0.1, "ci95": [0.0, 0.2]}
    rps_rows = task_rows if rps_rows is None else rps_rows
    tasks = {name: {"rows": rows, "search_starts": 1} | estimate
             for name, rows in task_rows.items()}
    rps_tasks = {name: {"rows": rows, "search_starts": 1} | estimate
                 for name, rows in rps_rows.items()}
    directions = {name: {"rows": rows, "candidate_gain": 0.0, "net_runs": 0,
                         "retained_gain": 0.0, "net_utility": 0.0}
                  for name, rows in direction_rows.items()}
    first_direction = next(iter(directions))
    return {
        "paired_rows": sum(task_rows.values()),
        "rps": {"paired_rows": sum(task_rows.values()), "paired_search_starts": 1,
                "tasks_in_estimate": [*rps_tasks], "single_start_tasks": [],
                "left": "left", "right": "right", "columns": [],
                "by_task": rps_tasks, "pooled": estimate, "equal_task": estimate},
        "decisions": {
            "paired_rows": sum(task_rows.values()), "counts": {}, "run_table": {},
            "keep_table_given_both_run": {},
            "totals_by_direction": directions,
            "by_task": tasks, "pooled": estimate, "equal_task": estimate,
            "case_sensitivity": {
                "largest_negative": {"task": next(iter(tasks)), "direction": first_direction,
                                     "net_utility_bin": "(-1, -0.1]"},
                "largest_positive": {"task": next(iter(tasks)), "direction": first_direction,
                                     "net_utility_bin": "[0, 0.1)"},
            },
        },
    }


def test_public_summary_per_scope_decision_suppression_blocks_p9_cross_comparison_recovery():
    """p9: U(step5,mean) = U(step5,kev) + U(kev,mean), so one hidden comparison hides the scope."""
    published = _publication_comparison(task_rows={"t1": 175, "t2": 6},
                                        direction_rows={"agree": 181})
    hidden = _publication_comparison(task_rows={"t1": 180, "small": 1},
                                     direction_rows={"agree": 180, "left_only_runs": 1},
                                     rps_rows={"t1": 175, "t2": 6})
    public = step5._public_comparisons({
        "step5_vs_mean": published,
        "step5_vs_kev": hidden,
        "reference_kev_vs_mean": published,
    })
    # The hidden comparison forces every decision value in the scope to be hidden,
    # so no additive cross-comparison contrast can recover it.
    for comparison in public.values():
        assert comparison["decisions"]["pooled"] == {"rows": 181, "suppressed": True}
        assert comparison["decisions"]["equal_task"]["suppressed"] is True
        assert all(cell["suppressed"] for cell in comparison["decisions"]["by_task"].values())
        assert all(cell["suppressed"] for cell in comparison["decisions"]["totals_by_direction"].values())
    # RPS has no hidden cell here, so the same scope may publish it.
    assert all(not comparison["rps"]["pooled"]["suppressed"] for comparison in public.values())


def test_public_summary_per_scope_rps_suppression_blocks_additive_recovery():
    """The RPS difference is additive too; one hidden RPS cell hides the scope's RPS values."""
    published = _publication_comparison(task_rows={"t1": 175, "t2": 6},
                                        direction_rows={"agree": 181})
    hidden = _publication_comparison(task_rows={"t1": 175, "t2": 6},
                                     direction_rows={"agree": 181},
                                     rps_rows={"t1": 180, "small": 1})
    public = step5._public_comparisons({
        "step5_vs_mean": hidden,
        "step5_vs_kev": published,
        "reference_kev_vs_mean": published,
    })
    for comparison in public.values():
        assert comparison["rps"]["pooled"]["suppressed"] is True
        assert comparison["rps"]["equal_task"]["suppressed"] is True
        assert all(cell["suppressed"] for cell in comparison["rps"]["by_task"].values())
        # The decision partition is independently safe and stays published.
        assert comparison["decisions"]["pooled"]["suppressed"] is False


def test_publication_guard_refuses_mixed_suppression_in_a_scope():
    published = _publication_comparison(task_rows={"t1": 175, "t2": 6},
                                        direction_rows={"agree": 181})
    hidden = _publication_comparison(task_rows={"t1": 180, "small": 1},
                                     direction_rows={"agree": 180, "left_only_runs": 1},
                                     rps_rows={"t1": 175, "t2": 6})
    public = {"full_181": {"a": step5._public_comparison(published),
                           "b": step5._public_comparison(hidden)},
              "qwen4_124": {"comparisons": {}}}
    with pytest.raises(ValueError, match="publication guard: full_181/decisions mixes"):
        step5._assert_publication_guard(public)


def test_public_case_publishes_only_the_coarse_bin():
    case = {"task": "t1", "direction": "agree", "net_utility_bin": "[0.1, 1)",
            "net_runs": 1, "retained_gain": 0.4, "net_utility": 0.3, "candidate_gain": 0.2}
    cell = step5._public_case(case, {"agree": {"rows": 5, "suppressed": False}})
    assert cell == {"net_utility_bin": "[0.1, 1)"}


def test_crash_recovery_refuses_completed_response_without_served_model(tmp_path, monkeypatch):
    config, dev, smoke_path = _run_fixture(tmp_path, monkeypatch)
    run_dir = _manual_run(tmp_path, config, smoke_path)
    (run_dir / "attempts.jsonl").write_text(step5.canonical_json({
        "proposal_id": "d1", "attempt": 1, "outcome": "valid", "actual_model": None,
        "probabilities": _valid_vector(), "usage": {"cost": 0.0},
    }).decode())
    monkeypatch.setattr(step5, "post_chat", lambda *a: pytest.fail("request sent before model validation"))
    args = SimpleNamespace(roster=tmp_path / "roster", config=tmp_path / "config.json",
                           prompt_sha256="a" * 64, smoke=[smoke_path], run_dir=run_dir,
                           allow_paid=True)
    with pytest.raises(ValueError, match="served model"):
        step5.infer(args)


def test_freeze_refuses_a_stale_nonretryable_http_4xx_attempt(tmp_path, monkeypatch):
    config, dev, smoke_path = _run_fixture(tmp_path, monkeypatch)
    run_dir = _manual_run(tmp_path, config, smoke_path)
    with (run_dir / "predictions.jsonl").open("wb") as preds, (run_dir / "attempts.jsonl").open("wb") as attempts:
        for row in dev:
            preds.write(step5.canonical_json({"proposal_id": row["proposal_id"], "probabilities": _valid_vector()}))
        attempts.write(step5.canonical_json({"proposal_id": "d1", "attempt": 1, "request_sent": True,
                                            "outcome": "request_failed", "http_status": 401,
                                            "error_class": "HTTPError", "retryable": False,
                                            "usage": {"cost": 0.0}}))
        attempts.write(step5.canonical_json({"proposal_id": "d2", "attempt": 1, "request_sent": True,
                                            "outcome": "valid", "http_status": 200,
                                            "actual_model": "step-5", "probabilities": _valid_vector(),
                                            "usage": {"cost": 0.0}}))
    with pytest.raises(ValueError, match="non-retryable HTTP 4xx"):
        step5.freeze(SimpleNamespace(roster=tmp_path / "roster", run_dir=run_dir))


def test_freeze_refuses_a_stale_nonretryable_3xx_attempt(tmp_path, monkeypatch):
    config, dev, smoke_path = _run_fixture(tmp_path, monkeypatch)
    run_dir = _manual_run(tmp_path, config, smoke_path)
    with (run_dir / "predictions.jsonl").open("wb") as preds, (run_dir / "attempts.jsonl").open("wb") as attempts:
        for row in dev:
            preds.write(step5.canonical_json({"proposal_id": row["proposal_id"], "probabilities": _valid_vector()}))
        attempts.write(step5.canonical_json({"proposal_id": "d1", "attempt": 1, "request_sent": True,
                                            "outcome": "request_failed", "http_status": 302,
                                            "error_class": "HTTPError", "retryable": False,
                                            "usage": {"cost": 0.0}}))
        attempts.write(step5.canonical_json({"proposal_id": "d2", "attempt": 1, "request_sent": True,
                                            "outcome": "valid", "http_status": 200,
                                            "actual_model": "step-5", "probabilities": _valid_vector(),
                                            "usage": {"cost": 0.0}}))
    with pytest.raises(ValueError, match="non-retryable transport failure"):
        step5.freeze(SimpleNamespace(roster=tmp_path / "roster", run_dir=run_dir))


def test_freeze_independently_checks_run_prompt_binding(tmp_path, monkeypatch):
    config, dev, smoke_path = _run_fixture(tmp_path, monkeypatch)
    run_dir = _manual_run(tmp_path, config, smoke_path, prompt="b" * 64)
    with (run_dir / "predictions.jsonl").open("wb") as preds, (run_dir / "attempts.jsonl").open("wb") as attempts:
        for row in dev:
            pid = row["proposal_id"]
            preds.write(step5.canonical_json({"proposal_id": pid, "probabilities": _valid_vector()}))
            attempts.write(step5.canonical_json({"proposal_id": pid, "attempt": 1, "outcome": "valid",
                                                 "actual_model": "step-5", "probabilities": _valid_vector(),
                                                 "usage": {"cost": 0.0}}))
    with pytest.raises(ValueError, match="prompt binding"):
        step5.freeze(SimpleNamespace(roster=tmp_path / "roster", run_dir=run_dir))


def test_score_preflights_baseline_prediction_hash_before_target_read(tmp_path, monkeypatch):
    config, dev, smoke_path = _run_fixture(tmp_path, monkeypatch)
    monkeypatch.setattr(step5, "post_chat", lambda *a: _reply(_valid_vector(), model="step-5"))
    args = SimpleNamespace(roster=tmp_path / "roster", config=tmp_path / "config.json",
                           prompt_sha256="a" * 64, smoke=[smoke_path], run_dir=tmp_path / "run",
                           allow_paid=True)
    step5.infer(args)
    step5.freeze(SimpleNamespace(roster=args.roster, run_dir=args.run_dir))
    freeze_hash = step5.file_sha256(args.run_dir / "FREEZE.json")
    wrong_qwen = tmp_path / "wrong-qwen.jsonl"
    wrong_qwen.write_text("{}\n")
    monkeypatch.setattr(pilot, "read_rows", lambda *a, **k: pytest.fail("target read before prediction preflight"))
    with pytest.raises(ValueError, match="test hash mismatch"):
        step5.score(SimpleNamespace(run_dir=args.run_dir, freeze_sha256=freeze_hash,
                                    roster=args.roster, qwen4=wrong_qwen, kev4b=tmp_path / "kev.jsonl",
                                    release_root=tmp_path / "release", out=tmp_path / "score.json",
                                    public_out=tmp_path / "public.json"))


def test_synthetic_end_to_end_infer_freeze_score_and_public_summary(tmp_path, monkeypatch):
    train, dev, labels, low, high = _synthetic_rosters()
    all_ids = {row["proposal_id"] for row in dev}
    qwen_ids = set(list(sorted(all_ids))[:124])
    monkeypatch.setattr(step5, "DEV_IDS_SHA", step5.id_set_digest(all_ids))
    monkeypatch.setattr(step5, "QWEN4_124_IDS_SHA", step5.id_set_digest(qwen_ids))
    _patch_safe_bytes(monkeypatch)
    config = _config()
    smoke_path = tmp_path / "smoke.json"
    smoke_path.write_text(json.dumps({
        "config_sha256": step5.config_digest(config), "output_valid": True,
        "served_model": "step-5", "cost": 0.001, "cost_is_estimate": False,
        "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15,
                  "cached_input_tokens": 0, "usage_complete": True},
        "attempts": [{"outcome": "valid"}],
    }))
    roster = tmp_path / "roster"
    roster.mkdir()
    train_path, dev_path = roster / "train.targets.jsonl", roster / "dev.targets.jsonl"
    train_path.write_bytes(b"".join(step5.canonical_json(row) for row in train))
    dev_path.write_bytes(b"".join(step5.canonical_json(row) for row in dev))
    inputs = [{"proposal_id": row["proposal_id"], "node": row["node"], "instance": row["instance"],
               "prompt": _prompt(row["proposal_id"])} for row in dev]
    summary = {"prompt_serialization_sha256": step5.prompt_digest(inputs),
               "dev_by_task": {node: {"rows": sum(row["node"] == node for row in dev),
                                      "search_starts": len({row["instance"] for row in dev if row["node"] == node})}
                               for node in sorted({row["node"] for row in dev})}}
    manifest = {"files": {"train.targets.jsonl": step5.file_sha256(train_path),
                          "dev.targets.jsonl": step5.file_sha256(dev_path)},
                "dev_starts_also_present_in_kev_phase1": [f"synthetic-{i}" for i in range(21)],
                "exclusions": {}}
    monkeypatch.setattr(step5, "load_config", lambda path: config)
    monkeypatch.setattr(step5, "load_roster", lambda root: (manifest, [], inputs, summary))
    monkeypatch.setattr(step5, "post_chat", lambda *a: _reply(high, model="step-5"))
    infer_args = SimpleNamespace(roster=roster, config=tmp_path / "config.json",
                                 prompt_sha256=summary["prompt_serialization_sha256"],
                                 smoke=[smoke_path], run_dir=tmp_path / "run", allow_paid=True)
    step5.infer(infer_args)
    step5.freeze(SimpleNamespace(roster=roster, run_dir=infer_args.run_dir))
    freeze_hash = step5.file_sha256(infer_args.run_dir / "FREEZE.json")
    qwen_path, kev_path = tmp_path / "qwen.jsonl", tmp_path / "kev.jsonl"
    qwen_path.write_bytes(b"".join(step5.canonical_json(row) for row in _prediction_rows(dev, qwen_ids, low)))
    kev_path.write_bytes(b"".join(step5.canonical_json(row) for row in _prediction_rows(dev, all_ids, high)))
    monkeypatch.setattr(step5, "QWEN4_DEV_SHA", step5.file_sha256(qwen_path))
    monkeypatch.setattr(step5, "KEV4B_DEV_SHA", step5.file_sha256(kev_path))
    monkeypatch.setattr(pilot, "_safe_path", lambda path: Path(path))
    monkeypatch.setattr(step5.arms_freeze, "load_traindev", lambda *a, **k: (labels, {}))
    private_path, public_path = tmp_path / "private.json", tmp_path / "public.json"
    step5.score(SimpleNamespace(run_dir=infer_args.run_dir, freeze_sha256=freeze_hash,
                                roster=roster, qwen4=qwen_path, kev4b=kev_path,
                                release_root=tmp_path / "release", out=private_path,
                                public_out=public_path))
    private = json.loads(private_path.read_text())
    public = json.loads(public_path.read_text())
    assert private["full_181"]["step5_vs_train_mean"]["rps"]["paired_rows"] == 181
    assert private["qwen4_124"]["step5_valid"] == 124
    assert private["qwen4_124"]["step5_missing"] == 0
    assert public["full_181"]["step5_vs_train_mean"]["paired_rows"] == 181
    encoded = json.dumps(public, sort_keys=True)
    assert "dev-digits_mlp" not in encoded
    assert "synthetic-0" not in encoded
    assert '"proposal_id"' not in encoded
