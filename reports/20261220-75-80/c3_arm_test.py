"""add. 80 C3: arm-terminal evidence on the production option-(b) manager (development-only, Tier 1).

The §4F unit runner runs one digits_mlp start through ``b4f_executor.arm_executor`` with **no**
injected manager factory, so every arm builds ``b4f_proposals.option_b_manager`` (the harness
9bb4168 LangGraphManager through langchain-openai 1.2.1 / openai 2.36.0 / httpx 0.28.1, lock
versions). The proposer is a 127.0.0.1 stub: valid structured proposals read off the request's
current constants, with a length stop (finish_reason "length", 1,024 tokens) at every request
index = 3 mod 10 and an unparseable reply at every index = 7 mod 10. Workers, sidecars and the
audit runner are the test fixture's synthetic ones. Writes the per-arm evidence to OUT_JSON.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from r1.c3 import b4f_contracts as C
from r1.c3 import b4f_executor as E
from r1.c3 import b4f_guards as G
from r1.c3 import b4f_roster as R
from r1.c3 import b4f_runner as BR
from r1.tests import test_b4f_executor as T
from r1.tests import test_b4f_launch_binding as T_LB
from r1.tests.test_b4f_executor import sidecars  # noqa: F401  (fixture)

OUT = Path(os.environ["C3_OUT_JSON"])
PARAMS = ("HIDDEN_UNITS", "ALPHA", "LEARNING_RATE_INIT", "BATCH_SIZE", "MAX_ITER")


def completion(content, reason, x=900, y=40):
    body = dict(id="chatcmpl-stub", object="chat.completion", created=1, model="proposer.gguf",
                choices=[dict(index=0, finish_reason=reason,
                              message=dict(role="assistant", content=content))],
                usage=dict(prompt_tokens=x, completion_tokens=y, total_tokens=x + y))
    return json.dumps(body).encode()


def proposal_for(body_text, i):
    param = PARAMS[i % len(PARAMS)]
    found = re.findall(rf'{param}\W{{1,8}}?([0-9][0-9.eE+-]*)', body_text)
    old = found[-1] if found else {"HIDDEN_UNITS": "32", "ALPHA": "1e-4",
                                   "LEARNING_RATE_INIT": "1e-3", "BATCH_SIZE": "64",
                                   "MAX_ITER": "40"}[param]
    try:
        new = str(int(old) + 8) if re.fullmatch(r"\d+", old) else repr(float(old) * 2)
    except ValueError:
        new = old
    return json.dumps(dict(summary=f"change {param}", rationale="stub", param=param,
                           old_value=old, new_value=new,
                           objective=f"change {param} from {old} to {new}"))


class Stub:
    def __init__(self):
        self.ingress, self.kinds = [], []
        stub = self

        class H(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *a):
                pass

            def do_POST(self):
                raw = self.rfile.read(int(self.headers.get("Content-Length", "0")))
                i = len(stub.ingress)
                stub.ingress.append(raw)
                if i % 10 == 3:
                    kind, body = "length", completion(proposal_for(raw.decode(), i)[:200], "length", y=1024)
                elif i % 10 == 7:
                    kind, body = "unparseable", completion("I would rather not say.", "stop")
                else:
                    kind, body = "valid", completion(proposal_for(raw.decode(), i), "stop")
                stub.kinds.append(kind)
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()


def test_c3_production_option_b_arm_terminals(tmp_path, sidecars, monkeypatch):  # noqa: F811
    stub = Stub()
    monkeypatch.setenv("LLAMACPP_BASE_URL", f"http://127.0.0.1:{stub.port}/v1")
    monkeypatch.delenv("LLAMACPP_API_KEY", raising=False)
    monkeypatch.delenv("LLAMACPP_CACHE_PROMPT", raising=False)
    urls, digests = sidecars
    roster = R.build_roster(n=14)
    roster_row = next(row for row in roster["starts"] if row["task"] == "digits_mlp")
    unit_id = roster_row["campaign_id"]
    attempt_id = f"{unit_id}__a01"
    pins = T._arm_pins(digests["K"], digests["P"])
    routing = C.policy_routing_table(pins)
    events = {"fits": []}
    config = {
        "schema": E.EXECUTOR_SCHEMA, "roster_row": roster_row, "arm_pins": pins,
        "proposer_manifest": {
            "proposer": dict(C.EXPECTED_PROPOSER_SETTINGS),
            "arms": {arm: {"proposer": dict(C.EXPECTED_PROPOSER_SETTINGS), "state_reset": {
                "state_id": f"{unit_id}:{arm}", "cache_id": f"{unit_id}:{arm}:cache",
                "fresh_service_state": True, "shared_conversation": False, "shared_cache": False,
                "fresh_start": arm == roster_row["arm_order"][0], "reset_before_arm": True,
                "reset_after_previous_arm": True}} for arm in roster_row["arm_order"]},
        },
        "d3_manifest": T._d3_doc(), "observed": T._observed(), "harness_root": str(T.HARNESS),
        "apply_env": False, "sidecar": {"urls": urls, "poll_s": 0.001},
        # no "manager_factory": the production option-(b) manager is built for every arm
        "worker_factory": T._worker_factory, "tokenizers": T._tokenizers(),
        "x_supply": lambda _view, _row: {"vector": T.RAW, "version": "fixture-X/v1",
                                          "digest": R.X_MODEL_SHA256},
        "audit_runner": T._audit_runner_factory(events),
        "audit_environment_probe": lambda: {"ok": True}, "base_dir": str(T.REPO),
    }
    refit_state = tmp_path / "refit.json"
    refit_guard = G.B4FRefitGuard(refit_state)
    for arm in ("K", "P"):
        refit_guard.admit(arm, 100.0, projected_gpu_h=0.1, recipe_sha256="a" * 64, inputs_sha256="b" * 64)
        refit_guard.settle(arm, actual_gpu_h=0.1, status="complete", weights_sha256=pins[arm]["model"]["sha256"])
    receipts = {arm: refit_guard.terminal_receipt(arm) for arm in ("K", "P")}
    published = {arm: {"sha256": pins[arm]["model"]["sha256"], "published": True} for arm in ("K", "P")}
    weight_inputs = {"arm_pins": pins, "refit_receipts": receipts, "routing_table": routing,
                     "published_digests": published}
    attempt_root = tmp_path / "launch" / unit_id / attempt_id
    host = "c03-001-175.gridka.de"
    # The production job wrapper (heartbeat thread, admission, settlement) drives the runner.
    wrapper_mod = T_LB._load_tool("b4f_job_wrapper")
    launch = {
        "executor_config": config, "unit_id": unit_id, "attempt_id": attempt_id, "host": host,
        "card": "GPU-fixture-0001", "attempt_root": str(attempt_root),
        "launch_root": str(tmp_path / "launch"), "heartbeat_path": str(tmp_path / "heartbeat.json"),
        "refit_state_path": str(refit_state), "audit_state_path": str(tmp_path / "audit.json"),
        "weight_gate_state_path": str(tmp_path / "weight_gate.json"),
        "weight_gate_inputs": weight_inputs,
        "budget_state_path": str(tmp_path / "budget.json"),
        "storage_state_path": str(tmp_path / "storage.json"), "roster_row": roster_row,
        "host_free_bytes": {host: 20 * G.GIB}, "host_free_entries": {host: 2_000_000},
        "copy_host": host, "copy_free_bytes": 20 * G.GIB, "copy_free_entries": 2_000_000,
        "retained_bytes": 0, "retained_entries": 0,
    }
    wrapper = wrapper_mod.B4FJobWrapper(
        launch, release_primary=lambda u, r: {"released": True},
        release_fallback=lambda u, r: {"released": True},
        arm_executor=E.arm_executor, audit_executor=E.audit_executor, heartbeat_interval_s=0.5)
    error = None
    try:
        terminal = wrapper.run()
    except Exception as exc:  # noqa: BLE001 - recorded
        terminal, error = (wrapper.runner.terminal if wrapper.runner else None), f"{type(exc).__name__}: {exc}"
    runner = wrapper.runner
    arms = {}
    for arm in roster_row["arm_order"]:
        sdir = attempt_root / "search" / arm / attempt_id
        if not (sdir / "terminal.json").is_file():
            arms[arm] = {"status": "NO_TERMINAL", "files": sorted(str(p.relative_to(attempt_root))
                                                                 for p in (attempt_root / "search").rglob("*")
                                                                 if p.is_file())[:40]}
            continue
        term = json.loads((sdir / "terminal.json").read_text())
        wa = term.get("worker_accounting") or {}
        calls = [json.loads(line) for line in (sdir / "proposal_calls.jsonl").read_text().splitlines()
                 if line.strip()]
        invalid_idx = sorted(c["budget_index"] for c in calls if c.get("invalid_proposal") is True)
        synth = wa.get("synthetic_budget_indices") or []
        search_idx = wa.get("search_budget_indices") or []
        arms[arm] = {
            "status": term.get("status"), "error": term.get("error"),
            "proposal_manager": wa.get("proposal_manager"), "meters_agree": wa.get("meters_agree"),
            "disagreements": wa.get("disagreements"),
            "worker_invocations": wa.get("worker_invocations"),
            "search_budget_indices": search_idx, "synthetic_budget_indices": synth,
            "unexplained_synthetic_indices": wa.get("unexplained_synthetic_indices"),
            "answered_proposal_calls": wa.get("answered_proposal_calls"),
            "charged_sends": wa.get("charged_sends"), "limits_runs": wa.get("limits_runs"),
            "proposal_calls_summary": {k: v for k, v in (term.get("proposal_calls") or {}).items()
                                       if k not in ("path", "failed_attempts_path")},
            "invalid_proposal_budget_indices": invalid_idx,
            "length_calls": sum(bool(c["length"]) for c in calls),
            # an unparseable reply ends "stop" and is an invalid proposal (invalid_call is length/limit)
            "unparseable_calls": sum(c["finish_reason"] == "stop" and c.get("invalid_proposal") is True
                                     for c in calls),
            "invalid_call_flags": sum(bool(c["invalid_call"]) for c in calls),
            "finish_reasons": [c["finish_reason"] for c in calls],
            "no_worker_at_synthetic_indices": not (set(i for i in synth if i is not None) & set(search_idx)),
            "proposal_calls_file_sha256": hashlib.sha256((sdir / "proposal_calls.jsonl").read_bytes()).hexdigest(),
            "terminal_file_sha256": hashlib.sha256((sdir / "terminal.json").read_bytes()).hexdigest(),
        }
    import httpx
    import langchain_openai  # noqa: F401
    import openai
    from importlib.metadata import version
    doc = {"unit_status": (terminal or {}).get("status"), "unit_error": error,
           "stub_requests": len(stub.ingress), "stub_kinds": {k: stub.kinds.count(k) for k in set(stub.kinds)},
           "ingress_max_tokens": sorted({json.loads(b).get("max_tokens") for b in stub.ingress}),
           "ingress_sha256": hashlib.sha256(b"".join(stub.ingress)).hexdigest(),
           "versions": {"httpx": httpx.__version__, "openai": openai.__version__,
                        "langchain_openai": version("langchain-openai")},
           "arms": arms}
    doc["runner_error"] = getattr(runner, "error", None)
    doc["runner_stop"] = {"stop_event": runner._stop_event.is_set(),
                          "stop_reason": getattr(runner, "_stop_reason", None),
                          "budget": {k: runner.budget.state.get(k) for k in
                                     ("stopped", "stop_reason", "spent_card_seconds")},
                          "deadman": {k: getattr(runner.budget.deadman, k, None)
                                      for k in ("armed", "fired", "reason")}
                          if runner.budget.deadman is not None else None}
    doc["unit_terminal"] = {k: (terminal or {}).get(k) for k in ("status", "error", "completed_arms",
                                                                  "stop_reason")}
    doc["heartbeats_written"] = wrapper.heartbeats_written
    doc["audit_fits_used"] = runner.audit_guard.state.get("fits_used")
    OUT.write_text(json.dumps(doc, indent=1, sort_keys=True, default=str) + "\n")
    stub.server.shutdown()
    for arm, a in arms.items():
        assert a["proposal_manager"] == "option_b", (arm, a)
        assert a["meters_agree"] is True, (arm, a)
        assert a["unexplained_synthetic_indices"] == [], (arm, a)
        assert a["no_worker_at_synthetic_indices"], (arm, a)
    assert sum(a["length_calls"] for a in arms.values()) >= 1
    assert sum(a["unparseable_calls"] for a in arms.values()) >= 1
