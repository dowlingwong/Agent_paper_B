"""Independent attack on §4A v6 code (local/20261217-40).

Covers the nine normal campaign paths through a4_pilot_batch, the real
LangGraphManager/client over a loopback stand-in (one HTTP 500 and one lost
reply), the 8 CPU-s audit fit limits and plan/runner/summary accounting, and
the pair-check retry boundary after an INFRASTRUCTURE_STOP in the first arm.
All contracts are synthetic: no campaign data, real root or launch.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import threading
import time
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from r1.c3 import a4_audit_runner as AR
from r1.c3 import a4_campaign_runner as R
from r1.c3 import a4_live_binding as LB
from r1.c3 import a4_pair_check as PC
from r1.c3 import a4_pilot_batch as PB
from r1.c3.d3_sidecar import D3SidecarRuleController
from r1.c3.d3.snapshots import config_sha256
from r1.tests import test_a4_campaign_runner as CT
from r1.tests import test_a4_pilot_batch as PT

CONT = [0.0] * 10 + [0.5, 0.5]
SKIP = [0.99] + [0.01 / 11.0] * 11
VERIFY = [0.023629, 0.53232, 0.0, 1e-06, 0.0, 1.8e-05, 0.0, 3e-06,
          0.004004, 0.000246, 1e-06, 0.439777]
CLIENT_PACKAGES = {
    "langgraph": "1.1.10", "langgraph-checkpoint": "4.0.3",
    "langgraph-prebuilt": "1.0.13", "langgraph-sdk": "0.3.14",
    "langchain-core": "1.3.3", "langchain-openai": "1.2.1",
    "langchain-protocol": "0.0.15", "langsmith": "0.8.3", "openai": "2.36.0",
    "ormsgpack": "1.12.2", "pydantic": "2.13.4", "pydantic-core": "2.46.4",
    "typing-inspection": "0.4.2", "typing_extensions": "4.15.0",
    "tiktoken": "0.12.0", "uuid_utils": "0.14.1", "xxhash": "3.7.0",
    "jiter": "0.14.0", "tenacity": "9.1.4", "annotated-types": "0.7.0",
    "distro": "1.9.0", "requests-toolbelt": "1.0.0", "zstandard": "0.25.0",
}
WORKER_VENV = Path("/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/card40-venv/venv/bin")
HARNESS = Path("/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/frozen18h")
HARNESS_PIN = "9bb416805175149eb87b71f28d77530572aa4bce"


# --------------------------------------------------------------------------- helpers

def _patch_arms(monkeypatch, vectors):
    fallback = [0.1] + [0.9 / 11.0] * 11
    original_make_x = LB.make_x_arm

    def vec_for(arm, view, row):
        fn = vectors[arm]
        v = fn(view, row) if callable(fn) else fn
        total = float(sum(v))
        return [float(x) / total for x in v]

    def fake_make_f(ctx, tokenizers, sidecar_prior, **kw):
        prior = LB.SuppliedVectorPrior(
            lambda view, row: {"vector": vec_for("F", view, row)},
            arm="F", version="F/scripted/v1", digest="f" * 64)
        controller = D3SidecarRuleController(
            prior, ctx, tokenizers=tokenizers, fallback=kw.get("fallback"),
            sigma_cmp=kw.get("sigma_cmp"), verify_runs=kw.get("verify_runs"),
            split_policy=kw.get("split_policy"), on_progress=kw.get("on_progress"))
        return LB.LiveA4Arm(
            "F", controller, ledger_path=kw["ledger_path"], start_id=kw["start_id"],
            prior=prior, shadow_x=lambda view, row: {"vector": list(fallback)},
            model_pin=kw.get("model_pin") or {"arm": "F"},
            calibration_pin=kw.get("calibration_pin") or {
                "temperature_applied": False, "bin0": "as_served",
                "sidecar_released_unchanged": True},
            shadow_log_path=kw.get("shadow_log_path"))

    def fake_make_x(ctx, tokenizers, supply=None, **kw):
        return original_make_x(ctx, tokenizers,
                               lambda view, row: {"vector": vec_for("X", view, row)}, **kw)

    monkeypatch.setattr(LB, "make_f_arm", fake_make_f)
    monkeypatch.setattr(LB, "make_x_arm", fake_make_x)


def _valid_proposal(status, **kw):
    current = str((status.current_constants or {}).get("C") or "0.15")
    try:
        new = f"{float(current) * 1.01:.4g}"
    except Exception:
        new = "0.2"
    return {
        "summary": f"c-{status.budget_index}",
        "objective": f"In config.yaml, change C from {current} to {new}. Edit only config.yaml.",
        "structured_edit": {"type": "config_value", "path": "config.yaml",
                            "symbol": "C", "old": current, "new": new},
    }


class TelemetryManager:
    """Scripted non-deterministic manager: one send/telemetry record per proposal call."""
    mode = "scripted_telemetry"
    deterministic = False

    def __init__(self, node, *, proposals, seed, repetition=0, fail_flag=None):
        self.node = node
        self.proposals = proposals
        self.seed = int(seed)
        self.repetition = int(repetition)
        self.fail_flag = fail_flag
        self.calls = 0

    def propose_next_trial(self, status, memory_context, node_spec, *,
                           revision_feedback=None, revision_attempt=None):
        if self.fail_flag is not None and not self.fail_flag[0]:
            self.fail_flag[0] = True
            exc = ConnectionError("simulated proposer loss")
            exc.llm_call_attempts = [{"attempt": 1, "error_class": "connection_error"}]
            exc.llm_call_seed = self.seed
            exc.llm_call_retry_policy = {"version": "bounded_transport_retry/v1",
                                         "max_attempts": 3}
            raise exc
        self.calls += 1
        b = int(status.budget_index)
        spec = self.proposals(b, int(revision_attempt or 0), status)
        if spec is None:
            spec = {"summary": f"noop-{b}", "objective": "no change", "extra": {}}
        from autoresearch.manager.base import ManagerProposal
        extra = dict(spec.get("extra") or {})
        if spec.get("structured_edit"):
            extra["structured_edit"] = spec["structured_edit"]
        extra["llm_call"] = {
            "seed": self.seed, "latency_ms": 0.1,
            "transport_attempts": [{"attempt": 1, "error_class": None}],
        }
        extra["scripted"] = {"seed": self.seed, "repetition": self.repetition}
        return ManagerProposal(
            manager_mode=self.mode, proposal_summary=spec.get("summary", f"edit-{b}"),
            proposal_rationale="scripted", target_files=("config.yaml",),
            objective=spec.get("objective", "In config.yaml, change C from 0.15 to 0.2. Edit only config.yaml."),
            extra=extra)


class DeterministicManager:
    """Scripted deterministic manager: no LLM send, no request charge."""
    mode = "scripted_deterministic"
    deterministic = True

    def __init__(self, node, *, proposals, seed, repetition=0):
        self.node = node
        self.proposals = proposals
        self.seed = int(seed)
        self.repetition = int(repetition)

    def propose_next_trial(self, status, memory_context, node_spec):
        b = int(status.budget_index)
        spec = self.proposals(b, 0, status)
        from autoresearch.manager.base import ManagerProposal
        extra = dict(spec.get("extra") or {})
        if spec.get("structured_edit"):
            extra["structured_edit"] = spec["structured_edit"]
        extra["scripted"] = {"seed": self.seed, "repetition": self.repetition}
        return ManagerProposal(
            manager_mode=self.mode, proposal_summary=spec.get("summary", f"edit-{b}"),
            proposal_rationale="scripted", target_files=("config.yaml",),
            objective=spec.get("objective", "In config.yaml, change C from 0.15 to 0.2. Edit only config.yaml."),
            extra=extra)


class ScriptedWorker:
    mode = "scripted_card40"
    deterministic = True

    def __init__(self, node, *, behaviour=None, seed=0):
        self.node_root = Path(node)
        self.behaviour = behaviour
        self.seed = int(seed)

    def run_trial(self, proposal, node_spec, budget_index):
        return self._run(proposal, node_spec, budget_index, self.seed)

    def run_trial_at_seed(self, proposal, node_spec, budget_index, *, train_seed,
                          split_seed=None):
        return self._run(proposal, node_spec, budget_index, train_seed)

    def _run(self, proposal, node_spec, budget_index, seed):
        from autoresearch.worker.base import WorkerResult
        action = self.behaviour(int(budget_index), int(seed), proposal) if self.behaviour else "ok"
        if action == "crash":
            os.kill(os.getpid(), 9)
        if action == "exception":
            raise RuntimeError("scripted worker crash")
        if action == "fail":
            return WorkerResult(worker_mode=self.mode, changed_files=(), success=False,
                                parsed_metrics={}, raw_log_ref="fake.log", patch_ref="",
                                git_commit_before="b", git_commit_after="b",
                                failure_message="scripted training failure",
                                extra={"failure_category": "runtime_error"})
        metric = 0.5 if int(budget_index) < 2 else 0.55
        if isinstance(action, (int, float)):
            metric = float(action)
        path = node_spec.editable_paths[0]
        edit = (proposal.extra or {}).get("structured_edit")
        if isinstance(edit, dict) and edit.get("type") == "config_value":
            target = self.node_root / edit["path"]
            text = target.read_text()
            text = re.sub(rf"(?m)^{re.escape(edit['symbol'])}:.*$",
                          f"{edit['symbol']}: {edit['new']}", text)
            target.write_text(text)
        return WorkerResult(
            worker_mode=self.mode, changed_files=(path,), success=True,
            parsed_metrics={node_spec.metric_name: float(metric)},
            raw_log_ref="fake.log", patch_ref="fake.diff",
            git_commit_before="b", git_commit_after="a")


@contextmanager
def _pair_environment(tmp_path, monkeypatch, **kwargs):
    from r1.c3.serve import FakeLoader, Pin, Sidecar, write_fake_pin
    from r1.tests.c3_campaign_fixtures import HARNESS as FIX_HARNESS

    monkeypatch.delenv("LLAMACPP_BASE_URL", raising=False)
    pin = Pin.load(write_fake_pin(tmp_path / "pin"))
    sc = Sidecar(pin, FakeLoader({"default": CT.RAW}))
    url = sc.start()
    try:
        roster_path, roster = PT._write_roster(tmp_path)
        start = next(s for s in roster["starts"]
                     if s["task"] == kwargs.get("task", "openml_climate")
                     and s["start_seed"] == kwargs.get("seed", 11000018))
        if kwargs.get("arm_order"):
            start["arm_order"] = list(kwargs["arm_order"])
        limits = {"charged_runs_first": 200, "charged_runs_retry": 200,
                  "manager_requests_first": 500, "manager_requests_retry": 500,
                  "pair_hours_first": 20.0, "pair_hours_retry": 20.0,
                  "bounded_pair_hours_per_campaign": 5.0,
                  "audit_fits": 2240, "audit_cpu_hours": 4.3, "max_attempts": 2}
        limits.update(kwargs.get("limits_extra") or {})
        doc = PT._pins_doc(tmp_path, limits=limits)
        x_model = tmp_path / "x_model.json"
        x_model.write_text(json.dumps(PT._campaign_model_payload(), sort_keys=True,
                                      separators=(",", ":")) + "\n")
        doc["a4_pins"]["x_model"] = {"path": str(x_model), "sha256": PT._sha(x_model)}
        doc["a4_pins"]["sidecar"] = {"url": url, "expected_digest": pin.digest}
        doc["runtime"]["sidecar_health_url"] = url.rstrip("/") + "/health"
        doc["bindings"]["x_model"] = {"path": str(x_model), "sha256": PT._sha(x_model)}
        doc["admissible_campaign_ids"] = [f"{start['campaign_id']}:{arm}" for arm in start["arm_order"]]
        if kwargs.get("proposer_base_url"):
            doc["d3"]["proposer"]["base_url"] = kwargs["proposer_base_url"]
        pins_path = tmp_path / "pins-card40.json"
        pins_path.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
        monkeypatch.setattr(PB, "verify_checkout", lambda root, commit: None)
        monkeypatch.setattr(PB, "verify_harness", lambda root, commit: None)
        monkeypatch.setattr(PB, "verify_runtime_digests",
                            lambda pins, **kw: {"proposer": {"pid": 1},
                                                "sidecar_digest": pin.digest})
        monkeypatch.setattr(PB, "wait_for_memory",
                            lambda pins, **kw: {"proposer_free_mib": 25000.0,
                                                "sidecar_free_mib": 15000.0, "waits": 0})
        _patch_arms(monkeypatch, kwargs["vectors"])
        observed = PT._campaign_observed(doc["d3"])
        calls = []

        def runner(manifest_path, attempt_dir, **kw):
            calls.append({"manifest_path": str(manifest_path), "attempt_dir": str(attempt_dir),
                          "prior_terminal": kw.get("prior_terminal")})
            kw.pop("harness", None)
            return R.run_campaign_from_manifest(
                manifest_path, attempt_dir,
                worker_factory=kwargs["worker_factory"],
                manager_factory=kwargs["manager_factory"],
                tokenizers=CT._tokenizers(), harness=FIX_HARNESS, apply_env=True, **kw)

        yield {"sc": sc, "url": url, "pin": pin, "roster_path": roster_path,
               "roster": roster, "start": start, "pins_path": pins_path, "doc": doc,
               "observed": observed, "runner": runner, "calls": calls}
    finally:
        try:
            sc.stop()
        except Exception:
            pass


@contextmanager
def _run_pair(tmp_path, monkeypatch, *, name, proposals=None, worker_behaviour=None,
              vectors=None, manager_factory=None, deterministic=False, real_manager=False, **kwargs):
    if proposals is None:
        def proposals(b, rev, status):
            return _valid_proposal(status)
    guards = []
    orig_bm = R._BudgetedManager

    class RecBM(orig_bm):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            guards.append(self._guard)

    monkeypatch.setattr(R, "_BudgetedManager", RecBM)
    if real_manager:
        manager_factory = None
    elif manager_factory is None:
        def manager_factory(manifest, seed, rep):
            cls = DeterministicManager if deterministic else TelemetryManager
            return cls("openml_climate", proposals=proposals, seed=seed, repetition=rep)
    if kwargs.get("worker_factory") is None:
        kwargs["worker_factory"] = lambda node, seed: ScriptedWorker(
            node, behaviour=worker_behaviour)
    kwargs["vectors"] = vectors if vectors is not None else {"F": CONT, "X": CONT}
    kwargs["manager_factory"] = manager_factory
    with _pair_environment(tmp_path, monkeypatch, **kwargs) as env:
        result = PB.run_batch(env["roster_path"], env["pins_path"], tmp_path / "batch",
                              job_id=f"card40-{name}", observed=env["observed"],
                              campaign_runner=env["runner"])
        terminals = {}
        for call in env["calls"]:
            path = Path(call["attempt_dir"]) / "terminal.json"
            if path.is_file():
                terminals[(Path(call["attempt_dir"]).parent.parent.name,
                           Path(call["attempt_dir"]).parent.name,
                           Path(call["attempt_dir"]).name)] = json.loads(path.read_text())
        yield result, env, guards, terminals


def _assert_spending_agrees(env, guards, result, *, expect_guard=True):
    total_req = total_runs = 0
    for call in env["calls"]:
        term = json.loads((Path(call["attempt_dir"]) / "terminal.json").read_text())
        sp = term["spending"]
        assert sp["reconciled"] is True and term["spending_reconciled"] is True
        for field in ("worker_runs", "manager_requests"):
            vals = list(sp["counts"][field].values())
            assert vals and len(set(vals)) == 1, (field, sp)
            assert sp[field] == vals[0]
        total_req += sp["manager_requests"]
        total_runs += sp["worker_runs"]
        cdir = Path(term["campaign_dir"])
        events = [json.loads(line) for line in (cdir / "events.jsonl").read_text().splitlines()
                  if line.strip()]
        assert R._event_request_count(events) == sp["manager_requests"]
        if sp["counts"]["manager_requests"].get("events.llm_call_attempts") is not None:
            assert sp["counts"]["manager_requests"]["events.llm_call_attempts"] == sp["manager_requests"]
    assert (result["usage"]["manager_requests_first"]
            + result["usage"]["manager_requests_retry"]) == total_req
    if expect_guard and guards:
        assert guards[-1].requests == total_req, ([g.requests for g in guards], total_req)


# --------------------------------------------------------------------------- 1 normal paths

def _vector_at(budget_index, special):
    return special if budget_index == 2 else CONT


@pytest.mark.parametrize("scenario", [
    "end_at_w", "request_cap_with_skips", "verify_runs", "controller_stop",
    "rejected_edit_first", "parse_failed_first", "inactive_key_first",
    "repeated_inactive_revision", "duplicate_proposal", "training_failure",
    "worker_exception", "worker_kill",
])
def test_normal_paths_through_pilot_batch(tmp_path, monkeypatch, scenario):
    kwargs = {"name": scenario}
    def proposals(b, rev, status):
        if scenario == "rejected_edit_first" and b == 1:
            return {"summary": "bad-edit",
                    "objective": "In config.yaml, change C from 99.0 to 0.2. Edit only config.yaml.",
                    "structured_edit": {"type": "config_value", "path": "config.yaml",
                                        "symbol": "C", "old": "99.0", "new": "0.2"}}
        if scenario == "parse_failed_first" and b == 1:
            return {"summary": "unparseable", "objective": "",
                    "extra": {"parse_failed": True}}
        if scenario in ("inactive_key_first", "repeated_inactive_revision") and b == 1:
            return {"summary": "inactive-lr",
                    "objective": "In config.yaml, change learning_rate from 0.05 to 0.1. Edit only config.yaml.",
                    "structured_edit": {"type": "config_value", "path": "config.yaml",
                                        "symbol": "learning_rate", "old": "0.05", "new": "0.1"}}
        if scenario == "duplicate_proposal" and b in (2, 3):
            return {"summary": "dup",
                    "objective": "In config.yaml, change C from 0.15 to 0.2. Edit only config.yaml.",
                    "structured_edit": {"type": "config_value", "path": "config.yaml",
                                        "symbol": "C", "old": "0.15", "new": "0.2"}}
        return _valid_proposal(status)

    def behaviour(b, seed, proposal):
        if scenario == "verify_runs":
            if b == 2:
                return 0.514
            if 900000 <= b < 950000:
                return 0.6
            if b >= 950000:
                return 0.5
            return 0.5
        if scenario == "training_failure" and b == 2:
            return "fail"
        if scenario == "worker_exception" and b == 1:
            return "exception"
        if scenario == "worker_kill" and b == 1:
            return "crash"
        return 0.5 + 0.001 * b

    vectors = {"F": CONT, "X": CONT}
    if scenario == "request_cap_with_skips":
        vectors = {"F": SKIP, "X": SKIP}
    elif scenario == "verify_runs":
        from autoresearch.control_plane.controller import ControlDecision
        orig_decide = D3SidecarRuleController.decide
        def decide_verify(self, view, mask):
            if view.epoch == "E2" and int(view.budget_index) == 2 and mask.get("verify"):
                return ControlDecision("verify", {}, self.version, view.input_hash(), detail={})
            return orig_decide(self, view, mask)
        monkeypatch.setattr(D3SidecarRuleController, "decide", decide_verify)
    if scenario == "controller_stop":
        def decide(self, view, mask):
            if view.epoch == "E0" and int(view.budget_index) == 3:
                from autoresearch.control_plane.controller import ControlDecision
                return ControlDecision("stop", {}, self.version, view.input_hash(), detail={})
            return orig_decide(self, view, mask)
        orig_decide = D3SidecarRuleController.decide
        monkeypatch.setattr(D3SidecarRuleController, "decide", decide)

    with _run_pair(tmp_path, monkeypatch, proposals=proposals,
                   worker_behaviour=behaviour, vectors=vectors, **kwargs) as (result, env, guards, terms):
        assert result["status"] == "COMPLETE", (scenario, result)
        assert len(result["pair_checks"]) == 1, result["pair_checks"]
        assert all(p["status"] == "pass" for p in result["pair_checks"]), result["pair_checks"]
        _assert_spending_agrees(env, guards, result)
        if scenario == "end_at_w":
            assert result["usage"]["charged_runs_first"] == 40
            assert result["usage"]["manager_requests_first"] == 40
        elif scenario == "request_cap_with_skips":
            assert result["usage"]["manager_requests_first"] == 160
            assert result["usage"]["charged_runs_first"] < 40
        elif scenario == "verify_runs":
            verified = 0
            for term in terms.values():
                rows = [json.loads(l) for l in (Path(term["campaign_dir"]) / "ledger.jsonl").read_text().splitlines()
                        if l.strip()]
                verified += sum(1 for r in rows if ((r.get("extra") or {}).get("control") or {}).get("verify"))
            assert verified >= 2, verified
        elif scenario == "controller_stop":
            assert result["usage"]["charged_runs_first"] == 4
        elif scenario in ("rejected_edit_first", "parse_failed_first"):
            assert result["usage"]["charged_runs_first"] == 40
            assert result["usage"]["manager_requests_first"] == 42
        elif scenario in ("inactive_key_first", "repeated_inactive_revision"):
            assert result["usage"]["charged_runs_first"] == 40
            assert result["usage"]["manager_requests_first"] > 40
        elif scenario == "duplicate_proposal":
            assert result["usage"]["charged_runs_first"] == 40
        elif scenario in ("training_failure", "worker_exception", "worker_kill"):
            assert result["usage"]["charged_runs_first"] == 40


def test_controller_stop_first_trial_and_asymmetric_pair(tmp_path, monkeypatch):
    from autoresearch.control_plane.controller import ControlDecision
    orig_decide = D3SidecarRuleController.decide

    # Skip at E1 for trials 1 and 2, then stop at E0 trial 3: w_final = 0 in both arms.
    sub1 = tmp_path / "first"
    sub1.mkdir()
    def decide_both(self, view, mask):
        if view.epoch == "E1" and int(view.budget_index) <= 2 and mask.get("skip"):
            return ControlDecision("skip", {}, self.version, view.input_hash(), detail={})
        if view.epoch == "E0" and int(view.budget_index) == 3:
            return ControlDecision("stop", {}, self.version, view.input_hash(), detail={})
        return orig_decide(self, view, mask)
    monkeypatch.setattr(D3SidecarRuleController, "decide", decide_both)
    with _run_pair(sub1, monkeypatch, name="controller-stop-first") as (result, env, guards, terms):
        assert result["status"] == "COMPLETE", result
        assert all(p["status"] == "pass" for p in result["pair_checks"])
        _assert_spending_agrees(env, guards, result)
        assert result["usage"]["charged_runs_first"] == 0
        assert result["usage"]["manager_requests_first"] == 4

    # One arm stops at trial 3, the other continues to W: no false alarm.
    sub2 = tmp_path / "asymmetric"
    sub2.mkdir()
    def decide_one(self, view, mask):
        if view.epoch == "E0" and int(view.budget_index) == 3 and "F/scripted" in str(self.version):
            return ControlDecision("stop", {}, self.version, view.input_hash(), detail={})
        return orig_decide(self, view, mask)
    monkeypatch.setattr(D3SidecarRuleController, "decide", decide_one)
    with _run_pair(sub2, monkeypatch, name="controller-stop-asym") as (result, env, guards, terms):
        assert result["status"] == "COMPLETE", result
        assert all(p["status"] == "pass" for p in result["pair_checks"])
        _assert_spending_agrees(env, guards, result)


def test_deterministic_manager_spending_and_guard_agree(tmp_path, monkeypatch):
    def proposals(b, rev, status):
        return _valid_proposal(status)
    with _run_pair(tmp_path, monkeypatch, name="deterministic", proposals=proposals,
                   deterministic=True) as (result, env, guards, terms):
        assert result["status"] == "COMPLETE", result
        assert all(p["status"] == "pass" for p in result["pair_checks"])
        assert result["usage"]["manager_requests_first"] == 0
        assert [g.requests for g in guards] == [0, 0]
        _assert_spending_agrees(env, guards, result)


# --------------------------------------------------------------------------- 2 real client

class _StandIn:
    def __init__(self, actions):
        self.actions = list(actions)
        self.posts = 0
        self.log = []
        standin = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"
            def log_message(self, *a):
                return
            def do_POST(self):
                n = int(self.headers.get("Content-Length") or 0)
                body = self.rfile.read(n).decode("utf-8", "replace")
                standin.posts += 1
                idx = standin.posts - 1
                action = standin.actions[idx] if idx < len(standin.actions) else "ok"
                standin.log.append({"n": standin.posts, "action": action})
                if action == "500":
                    payload = json.dumps({"error": {"message": "server broke",
                                                    "type": "server_error"}}).encode()
                    self.send_response(500)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(payload)))
                    self.end_headers()
                    self.wfile.write(payload)
                    return
                if action == "lost":
                    try:
                        self.connection.close()
                    except Exception:
                        pass
                    self.close_connection = True
                    return
                m = re.search(r"C = ([^\s\"\\]+)", body)
                old = m.group(1).strip() if m else "0.15"
                try:
                    new = f"{float(old) * 1.01:.4g}"
                except Exception:
                    new = "0.2"
                content = json.dumps({
                    "summary": f"c-{old}", "rationale": "stand-in",
                    "objective": f"In config.yaml, change C from {old} to {new}. Edit only config.yaml.",
                    "param": "C", "old_value": old, "new_value": new})
                payload = json.dumps({
                    "id": "chatcmpl-1", "object": "chat.completion", "created": 1,
                    "model": "gemma4_31b",
                    "choices": [{"index": 0, "message": {"role": "assistant", "content": content},
                                 "finish_reason": "stop"}],
                    "usage": {"prompt_tokens": 5, "completion_tokens": 5, "total_tokens": 10},
                }).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def stop(self):
        self.server.shutdown()
        self.server.server_close()


def test_real_client_langgraph_f_and_x(tmp_path, monkeypatch):
    pytest.importorskip("langgraph")
    pytest.importorskip("langchain_openai")
    import importlib.metadata as md
    for name, version in CLIENT_PACKAGES.items():
        try:
            assert md.version(name) == version, (name, md.version(name), version)
        except md.PackageNotFoundError:
            pytest.skip(f"released client package missing: {name}")
    # Each arm makes 20 proposals: the first one encounters one HTTP 500 and one
    # lost reply (three sends), then 19 single sends: 22 posts per arm, 44 total.
    actions = ["500", "lost", "ok"] + ["ok"] * 19 + ["500", "lost", "ok"] + ["ok"] * 19
    standin = _StandIn(actions)
    guards = []
    orig_bm = R._BudgetedManager

    class RecBM(orig_bm):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            guards.append(self._guard)

    monkeypatch.setattr(R, "_BudgetedManager", RecBM)
    kwargs = {
        "name": "real-client", "proposals": None,
        "worker_factory": lambda node, seed: ScriptedWorker(node),
        "vectors": {"F": CONT, "X": CONT},
        "proposer_base_url": f"http://127.0.0.1:{standin.port}/v1",
    }
    try:
        with _run_pair(tmp_path, monkeypatch, real_manager=True, **kwargs) as (result, env, guards, terms):
            assert result["status"] == "COMPLETE", result
            assert all(p["status"] == "pass" for p in result["pair_checks"])
            assert standin.posts == 44, standin.posts
            assert result["usage"]["manager_requests_first"] == 44
            for arm in ("F", "X"):
                term = next(t for (cid, a, att), t in terms.items() if a == arm)
                assert term["status"] == "COMPLETE"
                assert term["spending"]["manager_requests"] == 22
                assert term["spending"]["reconciled"] is True
            _assert_spending_agrees(env, guards, result)
            assert guards[-1].requests == 44
    finally:
        standin.stop()


# --------------------------------------------------------------------------- 3 audit

def _probe_worker(python_bin: str):
    code = r'''import hashlib, importlib.metadata as m, json, os, sys
p={}
for d in m.distributions():
    n=(d.metadata.get('Name') or '').lower().replace('_','-')
    if not n or n in p: continue
    p[n]=d.version
v={n:m.version(n) for n in ('scikit-learn','numpy','scipy','pandas')}
print(json.dumps({'worker_python':sys.executable,'prefix':sys.prefix,'versions':v,'package_list_sha256':hashlib.sha256(json.dumps(p,sort_keys=True,separators=(',',':')).encode()).hexdigest()}))'''
    return json.loads(subprocess.check_output(
        [python_bin, "-B", "-c", code], text=True))


def test_audit_real_worker_one_start_and_counts_agree(tmp_path, monkeypatch):
    if not (WORKER_VENV / "python3").exists():
        pytest.skip("card40 worker venv missing")
    monkeypatch.setenv("PATH", f"{WORKER_VENV}:{os.environ.get('PATH', '')}")
    plan = PT._synthetic_plan(tmp_path)
    row = plan["campaigns"][0]
    plan["campaigns"] = [row]
    plan["campaign_count"] = 1
    train_text = (HARNESS / "nodes" / "digits_mlp" / "train.py").read_text()
    start_cfg = {"train.py": train_text}
    start_sha = config_sha256(start_cfg)
    row["node"] = "digits_mlp"
    row["campaign_id"] = "digits_mlp__s11000001"
    row["configs"] = [
        {"role": "start", "config_sha256": start_sha, "seeds": row["audit_seeds"],
         "config": start_cfg},
        {"role": "final", "config_sha256": start_sha, "seeds": row["audit_seeds"],
         "config": start_cfg},
    ]
    row["start_files_sha256"] = start_sha
    args = PT._audit_args(plan, tmp_path / "audit-real")
    worker = _probe_worker(str(WORKER_VENV / "python3"))
    audit_worker = {
        "worker_python": worker["worker_python"], "worker_prefix": worker["prefix"],
        "worker_versions": worker["versions"],
        "package_list_sha256": worker["package_list_sha256"],
    }
    route = {"python": worker["worker_python"], "prefix": worker["prefix"],
             "packages": worker["versions"],
             "package_list_sha256": worker["package_list_sha256"]}
    out = tmp_path / "audit-real-out"
    records = AR.run_audit_plan(
        plan, out, sigma_by_task={"digits_mlp": 0.5},
        audit_worker=audit_worker, audit_data_caches=args["audit_data_caches"],
        audit_thread_vars=args["audit_thread_vars"], route_environment=route,
        harness_root=HARNESS, harness_commit=HARNESS_PIN)
    assert records["status"] == "COMPLETE", records["failures"]
    assert records["audit_fits"]["planned"] == AR.planned_audit_fits(plan) == 20
    assert records["audit_fits"]["started_this_run"] == 20
    assert records["audit_fits"]["used"] == 20
    assert records["audit_cpu"]["stop"] is False
    assert records["audit_cpu"]["used_child_cpu_seconds"] < records["audit_cpu"]["limit_hours"] * 3600
    state = json.loads((out / "audit_fits_state.json").read_text())
    assert state["fits_started"] == records["audit_fits"]["used"]
    assert abs(state["charged_cpu_seconds"]
               - records["audit_cpu"]["used_child_cpu_seconds"]) < 1e-5
    assert state["whole_audit_repeat_used"] is False


def _pid_gone(pid):
    try:
        os.kill(int(pid), 0)
    except ProcessLookupError:
        return True
    except PermissionError:
        return False
    return False


def test_audit_fit_limit_delayed_monitor_and_lost_child(tmp_path, monkeypatch):
    assert AR.AUDIT_FIT_BOUND_CPU_S == AR.AUDIT_FIT_MIN_START_CPU_S == 8.0
    assert AR.AUDIT_REPEAT_CPU_S_PER_FIT == 8.0
    assert 1680 * AR.AUDIT_REPEAT_CPU_S_PER_FIT == 13440.0 < 4.3 * 3600.0

    def burn():
        t = time.process_time()
        while time.process_time() - t < 10:
            pass
        return "x"

    with pytest.raises(AR._FitCpuLimit) as ei:
        AR._run_fit_in_group(burn, (), {}, limit_s=AR.AUDIT_FIT_BOUND_CPU_S,
                             thread_vars={k: "1" for k in AR.THREAD_VARS})
    assert ei.value.cpu_seconds >= AR.AUDIT_FIT_BOUND_CPU_S
    assert AR.AUDIT_FIT_BOUND_CPU_S <= 8.0

    pid_file = tmp_path / "child.pid"

    def fit_with_descendant(node, files, seeds):
        code = ("import os, time\n"
                f"open({str(pid_file)!r}, 'w').write(str(os.getpid()))\n"
                "t=time.process_time()\nwhile time.process_time()-t<5: pass\n")
        proc = subprocess.Popen([sys.executable, "-B", "-c", code])
        time.sleep(0.05)
        proc.wait()
        return "ok"

    calls = {"n": 0}
    orig_group_cpu = AR._group_cpu_seconds

    def delayed_group_cpu(pgid):
        calls["n"] += 1
        if calls["n"] == 1:
            time.sleep(1.0)
        return orig_group_cpu(pgid)

    monkeypatch.setattr(AR, "_group_cpu_seconds", delayed_group_cpu)
    with pytest.raises(AR._FitCpuLimit) as ei2:
        AR._run_fit_in_group(fit_with_descendant, (None, {}, []), {}, limit_s=0.5,
                             thread_vars={k: "1" for k in AR.THREAD_VARS})
    assert ei2.value.cpu_seconds <= 0.5 + 1e-6
    if pid_file.exists():
        assert _pid_gone(int(pid_file.read_text().strip()))
    monkeypatch.setattr(AR, "_group_cpu_seconds", orig_group_cpu)

    def lost():
        os._exit(0)

    with pytest.raises(AR.AuditRunError, match="without a result"):
        AR._run_fit_in_group(lost, (), {}, limit_s=0.5,
                             thread_vars={k: "1" for k in AR.THREAD_VARS})


def test_audit_interruption_repeat_bound_and_counts_agree(tmp_path):
    plan = PT._synthetic_plan(tmp_path)
    assert AR.planned_audit_fits(plan) == 30
    fail_seed = plan["campaigns"][0]["audit_seeds"][4]

    def runner(node, files, seeds):
        if int(seeds[0]) == int(fail_seed):
            raise AR.AuditRunError("simulated interruption")
        return [AR.G6.Run(seed=int(s), metric=1.0,
                          run_sha256=f"{int(s):064x}") for s in seeds]

    first = PT._run_audit(plan, tmp_path / "audit-interrupt",
                          sigma_by_task={"digits_mlp": 0.5},
                          runner=runner, audit_fits_limit=40)
    state1 = json.loads((tmp_path / "audit-interrupt" / "audit_fits_state.json").read_text())
    assert first["status"] == "INCOMPLETE"
    assert state1["fits_started"] == 5, state1

    def runner2(node, files, seeds):
        return [AR.G6.Run(seed=int(s), metric=1.0,
                          run_sha256=f"{int(s):064x}") for s in seeds]

    repeat = PT._run_audit(plan, tmp_path / "audit-repeat",
                           sigma_by_task={"digits_mlp": 0.5},
                           runner=runner2, audit_fits_limit=40,
                           audit_fits_started=state1["fits_started"],
                           audit_cpu_seconds_used=state1["charged_cpu_seconds"])
    assert repeat["status"] == "COMPLETE"
    adm = repeat["audit_fits"]["admission"]
    assert adm["kind"] == "interrupted_repeat"
    assert adm["repeat_cpu_seconds_bound"] == AR.planned_audit_fits(plan) * 8.0
    assert repeat["audit_fits"]["prior_started"] == 5
    assert repeat["audit_fits"]["started_this_run"] == 30
    assert repeat["audit_fits"]["planned"] == 30
    assert repeat["audit_fits"]["used"] == 35
    assert repeat["audit_fits"]["whole_audit_repeat_used"] is True
    state2 = json.loads((tmp_path / "audit-repeat" / "audit_fits_state.json").read_text())
    assert state2["fits_started"] == repeat["audit_fits"]["used"]
    assert abs(state2["charged_cpu_seconds"]
               - repeat["audit_cpu"]["used_child_cpu_seconds"]) < 1e-5
    # A second whole-audit repeat is refused; remaining CPU below the fixed 13,440 s
    # bound for the full 1,680-fit plan is refused.
    with pytest.raises(AR.AuditRunError, match="second whole-audit repeat"):
        PT._run_audit(plan, tmp_path / "audit-repeat-2",
                      sigma_by_task={"digits_mlp": 0.5}, runner=runner2,
                      audit_fits_limit=40,
                      audit_fits_started=5, audit_cpu_seconds_used=100.0,
                      prior_audit_repeat_used=True)
    full_rows = [{"node": "digits_mlp", "start_seed": 11_000_001 + i,
                  "arm": arm, "campaign_id": f"c{i}"}
                 for i in range(56) for arm in ("F", "X")]
    full_plan = {"campaigns": full_rows}
    assert AR.planned_audit_fits(full_plan) == 1680
    admitted = AR.check_audit_admission(
        full_plan, audit_fits_limit=2240, audit_fits_started=100,
        audit_cpu_hours_limit=4.3, audit_cpu_seconds_used=2040.0,
        repeat_cpu_seconds_bound=13440.0)
    assert admitted["kind"] == "interrupted_repeat"
    with pytest.raises(AR.AuditRunError, match="CPU seconds"):
        AR.check_audit_admission(
            full_plan, audit_fits_limit=2240, audit_fits_started=100,
            audit_cpu_hours_limit=4.3, audit_cpu_seconds_used=2041.0,
            repeat_cpu_seconds_bound=13440.0)


# --------------------------------------------------------------------------- 4 retry boundary

def test_pair_check_retry_boundary_after_infrastructure_stop(tmp_path, monkeypatch):
    fault = [False]

    def proposals(b, rev, status):
        return _valid_proposal(status)

    def manager_factory(manifest, seed, rep):
        return TelemetryManager("openml_climate", proposals=proposals, seed=seed,
                                repetition=rep, fail_flag=fault)

    with _run_pair(tmp_path, monkeypatch, name="retry-boundary",
                   proposals=proposals, manager_factory=manager_factory,
                   worker_behaviour=None) as (result, env, guards, terms):
        assert result["status"] == "COMPLETE", result
        assert len(result["pair_checks"]) == 1
        assert result["pair_checks"][0]["status"] == "pass"
        attempts = sorted(str(Path(c["attempt_dir"]).relative_to(tmp_path / "batch"))
                          for c in env["calls"])
        assert any("attempt-01" in a for a in attempts)
        assert any("attempt-02" in a for a in attempts)
        assert len(env["calls"]) == 3
        failed = terms[("openml_climate__s11000018", "F", "attempt-01")]
        accepted = terms[("openml_climate__s11000018", "F", "attempt-02")]
        assert failed["status"] == "INFRASTRUCTURE_STOP"
        assert failed["stop_class"] == "service_lost"
        assert accepted["status"] == "COMPLETE"
        assert Path(env["calls"][0]["attempt_dir"]).is_dir()
        _assert_spending_agrees(env, guards, result, expect_guard=False)
        # first-bucket guard (failed attempt + X) and retry-bucket guard (F retry)
        assert [g.requests for g in guards] == [1, 20, 21]
