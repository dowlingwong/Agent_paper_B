"""Planted tests for local/20261217-38 (§4A pilot v6 code blockers).

Point 1 pair completeness, point 3 search/audit handshake, point 5 request
ceiling counted per send, point 6 audit CPU (one CPU per fit, fixed 8 CPU-s,
second wall-clock guard).  Synthetic only; no campaign data or real root.
"""
from __future__ import annotations

import hashlib
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from r1.c3 import a4_audit_runner as AR
from r1.c3 import a4_campaign_runner as R
from r1.c3.d3 import audit as G6
from r1.c3.d3.snapshots import config_sha256
from r1.tests import test_a4_pilot_batch as T


# --------------------------------------------------------------------------- helpers

def _pid_gone(pid: int) -> bool:
    try:
        os.kill(int(pid), 0)
    except ProcessLookupError:
        return True
    except PermissionError:
        return False
    return False


def _set_pair_counts(fx, *, worker_runs, manager_requests=0, arms=None):
    for arm in (arms or fx["terminals"]):
        fx["terminals"][arm]["spending"] = {
            "worker_runs": int(worker_runs), "manager_requests": int(manager_requests),
            "reconciled": True}
        fx["terminals"][arm]["spending_reconciled"] = True


def _set_arm_spending(fx, arm, runs, requests=0):
    fx["terminals"][arm]["spending"] = {
        "worker_runs": int(runs), "manager_requests": int(requests), "reconciled": True}
    fx["terminals"][arm]["spending_reconciled"] = True


# --------------------------------------------------------------------------- point 1

def test_p1_equal_lost_tail_stops_both_arms(tmp_path):
    # Cut both the campaign ledger and the action rows in both arms: only the
    # terminal counts still show the fourth trial.
    fx = T._pair_fixture(tmp_path / "both-cut")
    _set_pair_counts(fx, worker_runs=4, manager_requests=0)
    for arm in ("F", "X"):
        T._drop_rows(fx["cdirs"][arm] / "ledger.jsonl", lambda r: r["budget_index"] == 4)
        T._drop_rows(fx["cdirs"][arm] / "a4_ledger.jsonl",
                     lambda r: r["record"]["randomization"]["request_index"] == 4)
    public, private = T._check_pair(fx)
    assert public["status"] != "pass", public
    assert private["field"] in ("terminal_worker_runs", "terminal_counts", "ledger_trial")


def test_p1_action_rows_beyond_last_ledger_trial_stop(tmp_path):
    # Same tail cut from both campaign ledgers, action rows remain (extra trials).
    fx = T._pair_fixture(tmp_path / "actions-only-cut")
    _set_pair_counts(fx, worker_runs=4, manager_requests=0)
    for arm in ("F", "X"):
        T._drop_rows(fx["cdirs"][arm] / "ledger.jsonl", lambda r: r["budget_index"] == 4)
    public, private = T._check_pair(fx)
    assert public["status"] != "pass", public
    assert private["field"] in ("ledger_trial", "a4_row")


def test_p1_undocumented_short_arm_stops_and_documented_passes(tmp_path):
    # X is shorter; counts match its truncated records, but terminal has no
    # named STOP / documented early end.
    fx = T._pair_fixture(tmp_path / "undocumented")
    _set_arm_spending(fx, "F", 4)
    _set_arm_spending(fx, "X", 3)
    T._drop_rows(fx["cdirs"]["X"] / "ledger.jsonl", lambda r: r["budget_index"] == 4)
    T._drop_rows(fx["cdirs"]["X"] / "a4_ledger.jsonl",
                 lambda r: r["record"]["randomization"]["request_index"] == 4)
    fx["terminals"]["X"]["status"] = "INCOMPLETE"
    public, _ = T._check_pair(fx)
    assert public["status"] != "pass", public

    # The same short arm with a documented STOP is refused under the v6 ruling
    # point 2: one arm has the next E0 row and the other does not.
    fx = T._pair_fixture(tmp_path / "documented")
    _set_arm_spending(fx, "F", 4)
    _set_arm_spending(fx, "X", 3)
    T._drop_rows(fx["cdirs"]["X"] / "ledger.jsonl", lambda r: r["budget_index"] == 4)
    T._drop_rows(fx["cdirs"]["X"] / "a4_ledger.jsonl",
                 lambda r: r["record"]["randomization"]["request_index"] == 4)
    fx["terminals"]["X"].update({"status": "STOP", "stop_class": "limit_hit",
                                 "error": "WorkerLimitHit"})
    public, _ = T._check_pair(fx)
    assert public["status"] != "pass", public


def test_p1_executed_trial_without_worker_seed_stops(tmp_path):
    fx = T._pair_fixture(tmp_path / "no-seed")
    _set_pair_counts(fx, worker_runs=4, manager_requests=0)
    for arm in ("F", "X"):
        def drop_seed(row):
            if row.get("budget_index") == 2:
                row["training_seed"] = None
                (row.get("extra") or {}).pop("worker", None)
        T._set_ledger_trial(fx["cdirs"][arm], 2, drop_seed)
    public, private = T._check_pair(fx)
    assert public["status"] == "worker_seed_missing", public
    assert private["row"] == 2


@pytest.mark.parametrize("shape", ["inactive_key", "precondition"])
def test_p1_legitimate_skips_without_seed_pass(tmp_path, shape):
    fx = T._pair_fixture(tmp_path / shape)
    _set_pair_counts(fx, worker_runs=3, manager_requests=0)
    for arm in ("F", "X"):
        if shape == "inactive_key":
            def mutate(row):
                row.update(decision="skipped", worker_mode="control_plane",
                           training_seed=None, parsed_metrics={},
                           execution_status="failed", validity_status="invalid",
                           failure_category="proposal_precondition_failed",
                           extra={"control": {"reason": "inactive_key"},
                                  "manager": {"scripted": {"seed": 13000001,
                                                           "repetition": 0}}})
        else:
            def mutate(row):
                row.update(decision="failed_invalid", worker_mode="local_worker_precheck",
                           training_seed=None, parsed_metrics={},
                           execution_status="failed", validity_status="invalid",
                           failure_category="proposal_precondition_failed",
                           extra={"manager": {"scripted": {"seed": 13000001,
                                                           "repetition": 0}}})
        T._set_ledger_trial(fx["cdirs"][arm], 2, mutate)
    public, _ = T._check_pair(fx)
    assert public["status"] == "pass", public


# --------------------------------------------------------------------------- point 3

def _campaign_worker(marker: Path):
    class Worker:
        def run_trial(self, *a, **k):
            marker.write_text("ran")
            return "ran"

        def run_trial_at_seed(self, *a, **k):
            return self.run_trial(*a, **k)
    return Worker()


@pytest.mark.parametrize("fault", ["select", "read", "closed-pipe"])
def test_p3_campaign_handshake_exceptions_stop_cleanly(tmp_path, monkeypatch, fault):
    marker = tmp_path / f"ran-{fault}"
    temp_paths: list[Path] = []
    orig_mkstemp = R.tempfile.mkstemp

    def mkstemp(*a, **k):
        fd, name = orig_mkstemp(*a, **k)
        temp_paths.append(Path(name))
        return fd, name
    monkeypatch.setattr(R.tempfile, "mkstemp", mkstemp)
    pids: list[int] = []
    orig_fork = R.os.fork

    def fork():
        pid = orig_fork()
        if pid > 0:
            pids.append(pid)
        return pid
    monkeypatch.setattr(R.os, "fork", fork)
    if fault == "select":
        def boom(*a, **k):
            raise OSError("select failed")
        monkeypatch.setattr(R.select, "select", boom)
    elif fault == "read":
        def boom(*a, **k):
            raise OSError("read failed")
        monkeypatch.setattr(R.os, "read", boom)
    else:
        def boom(*a, **k):
            raise OSError("closed pipe")
        monkeypatch.setattr(R.os, "write", boom)
    guard = R.BudgetGuard({"charged_runs_first": 5, "manager_requests_first": 5,
                           "pair_hours_first": 1.0}, 1)
    wrapped = R._BudgetedWorker(R._SearchLimitWorker(_campaign_worker(marker), limit_s=0.5), guard)
    with pytest.raises(R.WorkerLimitHit):
        wrapped.run_trial(None, None, 0)
    assert not marker.exists()
    assert guard.runs == 1
    assert pids and all(_pid_gone(p) for p in pids)
    assert temp_paths and all(not p.exists() for p in temp_paths)


def _audit_fit(marker: Path):
    def fit(node, files, seeds):
        marker.write_text("ran")
        digest = config_sha256(files)
        return [G6.Run(seed=int(s), metric=1.0,
                       run_sha256=hashlib.sha256(f"{digest}:{s}".encode()).hexdigest())
                for s in seeds]
    return fit


@pytest.mark.parametrize("fault", ["select", "read", "closed-pipe"])
def test_p3_audit_handshake_exceptions_stop_cleanly(tmp_path, monkeypatch, fault):
    marker = tmp_path / f"ran-audit-{fault}"
    temp_paths: list[Path] = []
    orig_mkstemp = AR.tempfile.mkstemp

    def mkstemp(*a, **k):
        fd, name = orig_mkstemp(*a, **k)
        temp_paths.append(Path(name))
        return fd, name
    monkeypatch.setattr(AR.tempfile, "mkstemp", mkstemp)
    pids: list[int] = []
    orig_fork = AR.os.fork

    def fork():
        pid = orig_fork()
        if pid > 0:
            pids.append(pid)
        return pid
    monkeypatch.setattr(AR.os, "fork", fork)
    orig_wait4 = AR.os.wait4

    def no_blocking_wait4(pid, options):
        if options == 0:
            raise AssertionError("blocking wait4")
        return orig_wait4(pid, options)
    monkeypatch.setattr(AR.os, "wait4", no_blocking_wait4)
    if fault == "select":
        def boom(*a, **k):
            raise OSError("select failed")
        monkeypatch.setattr(AR.select, "select", boom)
    elif fault == "read":
        def boom(*a, **k):
            raise OSError("read failed")
        monkeypatch.setattr(AR.os, "read", boom)
    else:
        def boom(*a, **k):
            raise OSError("closed pipe")
        monkeypatch.setattr(AR.os, "write", boom)
    with pytest.raises(AR.AuditRunError):
        AR._run_fit_in_group(_audit_fit(marker), (), {}, limit_s=0.5,
                             thread_vars={k: "1" for k in AR.THREAD_VARS})
    assert not marker.exists()
    assert pids and all(_pid_gone(p) for p in pids)
    assert temp_paths and all(not p.exists() for p in temp_paths)


# --------------------------------------------------------------------------- point 5

def _retrying_manager(llm, *, fail_plan=None):
    from autoresearch.llm.transport_retry import TransportRetryPolicy, invoke_with_retry

    class Manager:
        deterministic = False

        def __init__(self):
            self._llm = llm

        def _resolve_llm(self, seed=None):
            return self._llm

        def propose_next_trial(self, status, memory_context, node_spec, *,
                               revision_feedback=None):
            result, attempts = invoke_with_retry(
                lambda: self._resolve_llm().invoke([], seed=1),
                TransportRetryPolicy(max_attempts=3, backoff_seconds=(0.0, 0.0)),
                sleep=lambda _s: None)
            return SimpleNamespace(extra={"llm_call": {
                "seed": 1, "transport_attempts": attempts}})
    return Manager()


def test_p5_successful_retry_charges_every_send(tmp_path):
    class FakeLLM:
        def __init__(self):
            self.calls = 0

        def invoke(self, messages, seed=None):
            self.calls += 1
            if self.calls == 1:
                raise ConnectionError("response lost")
            return SimpleNamespace(content="ok", usage_metadata={}, response_metadata={})

    llm = FakeLLM()
    guard = R.BudgetGuard({"charged_runs_first": 5, "manager_requests_first": 5,
                           "pair_hours_first": 1.0}, 1)
    wrapped = R._BudgetedManager(_retrying_manager(llm), guard)
    wrapped.propose_next_trial(None, None, None)
    assert llm.calls == 2
    assert guard.requests == 2


def test_p5_refusal_at_last_available_send_is_budgetstop_no_send():
    class LostLLM:
        def __init__(self):
            self.calls = 0

        def invoke(self, messages, seed=None):
            self.calls += 1
            raise ConnectionError("response lost")

    llm = LostLLM()
    guard = R.BudgetGuard({"charged_runs_first": 5, "manager_requests_first": 2,
                           "pair_hours_first": 1.0}, 1)
    wrapped = R._BudgetedManager(_retrying_manager(llm), guard)
    with pytest.raises(R.BudgetStop):
        wrapped.propose_next_trial(None, None, None)
    assert llm.calls == 2
    assert guard.requests == 2


def test_p5_campaign_request_cap_counts_sends():
    class OneSendManager:
        deterministic = False

        def __init__(self, llm):
            self._llm = llm

        def _resolve_llm(self, seed=None):
            return self._llm

        def propose_next_trial(self, status, memory_context, node_spec, *,
                               revision_feedback=None):
            self._resolve_llm().invoke([], seed=1)
            return SimpleNamespace(extra={})

    class LLM:
        def __init__(self):
            self.calls = 0

        def invoke(self, messages, seed=None):
            self.calls += 1
            return SimpleNamespace(content="ok")

    llm = LLM()
    guard = R.BudgetGuard({"charged_runs_first": 5, "manager_requests_first": 1000,
                           "pair_hours_first": 5.0}, 1)
    wrapped = R._BudgetedManager(OneSendManager(llm), guard)
    for _ in range(R.A.LLM_CAP):
        wrapped.propose_next_trial(None, None, None)
    assert guard.requests == R.A.LLM_CAP and llm.calls == R.A.LLM_CAP
    with pytest.raises(R.BudgetStop):
        wrapped.propose_next_trial(None, None, None)
    assert llm.calls == R.A.LLM_CAP


@pytest.mark.parametrize("cap,lost", [(2, 2), (1, 1)])
def test_p5_sends_before_a_refusal_are_recorded(tmp_path, cap, lost):
    """BudgetStop passes the retry loop without an attempt log; the sends must not vanish."""
    class LostLLM:
        calls = 0

        def invoke(self, messages, seed=None):
            type(self).calls += 1
            raise ConnectionError("response lost")

    llm, recorded = LostLLM(), []
    guard = R.BudgetGuard({"charged_runs_first": 5, "manager_requests_first": cap,
                           "pair_hours_first": 1.0}, 1)
    wrapped = R._BudgetedManager(_retrying_manager(llm), guard,
                                 record_sends=lambda status, payload: recorded.append(
                                     {"event_type": "llm_call_failed", "payload": payload}))
    with pytest.raises(R.BudgetStop):
        wrapped.propose_next_trial(SimpleNamespace(budget_index=1), None, None)
    assert llm.calls == guard.requests == R._event_request_count(recorded) == lost
    assert recorded[0]["payload"]["seed"] == 1
    with pytest.raises(R.BudgetStop):  # refused at once: no send and no event
        wrapped.propose_next_trial(SimpleNamespace(budget_index=2), None, None)
    assert llm.calls == lost and len(recorded) == 1


@pytest.mark.parametrize("injected", [True, False])
def test_p5_real_manager_counts_every_send(monkeypatch, injected):
    """The released LangGraph manager, with an injected and with a resolved client."""
    pytest.importorskip("langgraph")
    from autoresearch.llm.transport_retry import TransportRetryPolicy
    from autoresearch.manager import langgraph_manager as LM

    class LLM:
        calls = 0

        def invoke(self, messages, seed=None):
            type(self).calls += 1
            if type(self).calls % 2:
                raise ConnectionError("response lost")
            return SimpleNamespace(content="{}", usage_metadata={}, response_metadata={})

    llm = LLM()
    manager = LM.LangGraphManager(
        **({"llm": llm} if injected else {}),
        transport_retry=TransportRetryPolicy(max_attempts=3, backoff_seconds=(0.0, 0.0)))
    if not injected:
        monkeypatch.setattr(manager, "_resolve_llm", lambda seed=None: llm)
    monkeypatch.setattr(LM, "_prepare_context", lambda state: {**state, "context_text": "x"})
    monkeypatch.setattr(LM, "_validate_proposal", lambda state: {**state, "proposal": state["llm_meta"]})
    guard = R.BudgetGuard({"charged_runs_first": 5, "manager_requests_first": 9,
                           "pair_hours_first": 1.0}, 1)
    wrapped = R._BudgetedManager(manager, guard)
    meta = wrapped.propose_next_trial(SimpleNamespace(campaign_id="c", budget_index=1), None, None)
    assert llm.calls == guard.requests == len(meta["transport_attempts"]) == 2


def test_p5_campaign_records_reconcile_after_a_refused_resend(tmp_path):
    """Full campaign path: two lost sends, the third refused; every record says two."""
    from r1.tests import test_a4_campaign_runner as C

    class LostLLM:
        calls = 0

        def invoke(self, messages, seed=None):
            type(self).calls += 1
            raise ConnectionError("response lost")

    term = C._run(tmp_path, "refused-resend", C._manifest_doc("L", max_attempts=2),
                  manager_factory=lambda m, s, r: _retrying_manager(LostLLM()),
                  limits={"charged_runs_first": 20, "charged_runs_retry": 20,
                          "manager_requests_first": 2, "manager_requests_retry": 2,
                          "pair_hours_first": 25.1, "pair_hours_retry": 2.5},
                  prior_usage={"charged_runs_first": 0, "manager_requests_first": 0,
                               "pair_hours_first": 0.0})
    assert term["status"] == "BUDGET_STOP" and LostLLM.calls == 2
    cdir = Path(term["campaign_dir"])
    failed = [e for e in map(json.loads, (cdir / "events.jsonl").read_text().splitlines())
              if e["event_type"] == "llm_call_failed"]
    assert len(failed) == 1 and failed[0]["trial_id"].endswith("-trial-001")
    assert term["spending"]["manager_requests"] == 2
    assert term["spending_reconciled"] is True


def test_p5_event_count_and_reconciliation_count_sends(tmp_path):
    events = [
        {"event_type": "llm_call", "payload": {"seed": 1,
         "transport_attempts": [{"attempt": 1, "error_class": "connection_error"},
                                {"attempt": 2, "error_class": "connection_error"},
                                {"attempt": 3, "error_class": None}]}},
        {"event_type": "llm_call", "payload": {"seed": 2}},
        {"event_type": "control_decision", "payload": {"epoch": "E2"}},
        {"event_type": "control_decision", "payload": {"epoch": "E2"}},
    ]
    assert R._event_request_count(events) == 4
    cdir = tmp_path / "campaign"
    cdir.mkdir()
    (cdir / "events.jsonl").write_text("".join(json.dumps(e, sort_keys=True) + "\n"
                                               for e in events))
    (cdir / "a4_ledger.jsonl").write_text("".join(json.dumps(
        {"record": {"charges": {"llm_calls_used": used}}}, sort_keys=True) + "\n"
        for used in (1, 2)))
    summary = tmp_path / "summary.json"
    summary.write_text(json.dumps({"worker_runs": 0, "llm_calls": 2}, sort_keys=True) + "\n")
    spending, _ = R.measure_spending_and_exposure(cdir, summary)
    assert spending["manager_requests"] == 4
    assert spending["reconciled"] is True


# --------------------------------------------------------------------------- point 6

def test_p6_fixed_fit_limit_and_repeat_bound():
    assert AR.AUDIT_FIT_MIN_START_CPU_S == 8.0
    assert AR.AUDIT_FIT_BOUND_CPU_S == 8.0
    assert AR.AUDIT_REPEAT_CPU_S_PER_FIT == 8.0
    assert 1680 * AR.AUDIT_REPEAT_CPU_S_PER_FIT == 13440.0
    assert 13440.0 < 4.3 * 3600.0


def test_p6_wall_guard_bounds_late_monitor(tmp_path, monkeypatch):
    limit_s = 0.5
    pid_file = tmp_path / "child.pid"

    def fit(node, files, seeds):
        code = ("import time, os, sys\n"
                f"open({str(pid_file)!r}, 'w').write(str(os.getpid()))\n"
                "t = time.process_time()\n"
                "while time.process_time() - t < 10:\n"
                "    pass\n")
        proc = subprocess.Popen([sys.executable, "-B", "-c", code])
        proc.wait()
        return []

    orig_group_cpu = AR._group_cpu_seconds
    calls = {"n": 0}

    def delayed_group_cpu(pgid):
        calls["n"] += 1
        if calls["n"] == 1:
            time.sleep(1.5)
        return orig_group_cpu(pgid)

    monkeypatch.setattr(AR, "_group_cpu_seconds", delayed_group_cpu)
    with pytest.raises(AR._FitCpuLimit) as ei:
        AR._run_fit_in_group(fit, (None, {}, []), {}, limit_s=limit_s,
                             thread_vars={k: "1" for k in AR.THREAD_VARS})
    assert ei.value.cpu_seconds <= limit_s + 1e-6
    if pid_file.exists():
        assert _pid_gone(int(pid_file.read_text().strip()))


def test_p6_affinity_single_cpu_and_equal_results_on_linux(tmp_path):
    if not sys.platform.startswith("linux"):
        pytest.skip("CPU affinity is only available on Linux")

    def fit(node, files, seeds):
        return {"affinity": sorted(os.sched_getaffinity(0)),
                "metric": 1.25, "digest": hashlib.sha256(b"fixture").hexdigest()}

    direct = fit(None, {}, [])
    outcome = AR._run_fit_in_group(fit, (None, {}, []), {}, limit_s=4.0,
                                   thread_vars={k: "1" for k in AR.THREAD_VARS})
    assert outcome["kind"] == "ok"
    assert len(outcome["value"]["affinity"]) == 1
    assert {k: outcome["value"][k] for k in ("metric", "digest")} == {
        k: direct[k] for k in ("metric", "digest")}

def test_p5_batch_usage_counts_sends_across_retries(tmp_path):
    from r1.c3 import a4_pilot_batch as PB
    attempt = tmp_path / "attempt-01"
    cdir = attempt / "chunk" / "campaigns" / "c1"
    cdir.mkdir(parents=True)
    (attempt / "intent.json").write_text(json.dumps({
        "campaign_id": "c1", "started_utc": "2026-12-17T00:00:00Z"}))
    events = [
        {"event_type": "llm_call", "payload": {"seed": 1,
         "transport_attempts": [{"attempt": 1, "error_class": "connection_error"},
                                {"attempt": 2, "error_class": None}]}},
        {"event_type": "llm_call", "payload": {"seed": 2}},
    ]
    (cdir / "events.jsonl").write_text("".join(json.dumps(e, sort_keys=True) + "\n"
                                               for e in events))
    summary = {"worker_runs": 1, "llm_calls": 2}
    raw_summary = (json.dumps(summary, sort_keys=True) + "\n").encode()
    (attempt / "chunk" / "summary.json").write_bytes(raw_summary)
    terminal = {"campaign_id": "c1", "completed_utc": "2026-12-17T00:00:01Z",
                "chunk_summary_sha256": hashlib.sha256(raw_summary).hexdigest(),
                "records_written": 1}
    notes = []
    usage = PB._attempt_usage(attempt, terminal, usage_notes=notes)
    assert usage["manager_requests"] == 3
    assert usage["requests_source"] == "events.llm_call"
    assert usage["charged_runs"] == 1

def test_p6_affinity_failure_prevents_fit_on_linux(tmp_path, monkeypatch):
    if not sys.platform.startswith("linux"):
        pytest.skip("CPU affinity is only available on Linux")
    marker = tmp_path / "ran"
    def fail(*a, **k):
        raise OSError("affinity failed")
    monkeypatch.setattr(AR.os, "sched_setaffinity", fail)
    with pytest.raises(AR.AuditRunError):
        AR._run_fit_in_group(_audit_fit(marker), (), {}, limit_s=2.0,
                             thread_vars={k: "1" for k in AR.THREAD_VARS})
    assert not marker.exists()

