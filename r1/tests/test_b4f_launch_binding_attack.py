"""Local -80 adversarial checks for the §4F launch binding (commit 46eb60432).

These tests probe the binding-level gaps against the -80 card:
- acquisition-to-confirmed-release accounting/dead-man, stalled callbacks and
  the complete bound including one polling interval (in-job and submit-host);
- cumulative S across attempt directories and recovery eligibility;
- baseline namespace / scoring-only identity enforcement at consumers;
- STOP persistence before release;
- storage copy-volume checks and audit per-start limits.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import time
from pathlib import Path

import pytest

from r1.c3 import b4f_consumers as CS
from r1.c3 import b4f_guards as G
from r1.c3 import b4f_runner as R
from r1.c3 import d3c_audit_isolation as AI

REPO = Path(__file__).resolve().parents[2]


def _load_tool(name: str):
    path = REPO / "tools" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"_b4f_attack_test_{name}", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class FakeClock:
    def __init__(self, start: float = 1000.0):
        self.value = float(start)

    def __call__(self) -> float:
        return self.value

    def advance(self, seconds: float) -> None:
        self.value += float(seconds)


def _admit_kwargs():
    return {
        "host_free_bytes": {"c03-001-175.gridka.de": 20 * G.GIB},
        "host_free_entries": {"c03-001-175.gridka.de": 2_000_000},
    }


def _runner(tmp_path: Path, *, clock=None, release_primary=None, release_fallback=None,
            deadman_poll_interval_s: float = 1.0, budget_state_path=None,
            storage_state_path=None, attempt_id="digits_mlp__s11300001__a01",
            attempt_root=None, arm_executor=None, stop_hook=None):
    return R.B4FUnitRunner(
        unit_id="digits_mlp__s11300001",
        attempt_id=attempt_id,
        host="c03-001-175.gridka.de",
        card="GPU-test-0001",
        attempt_root=attempt_root or (tmp_path / "attempt"),
        launch_root=tmp_path,
        roster_row={"campaign_id": "digits_mlp__s11300001",
                    "arm_order": ["P", "K", "X", "L"]},
        budget_state_path=budget_state_path,
        storage_state_path=storage_state_path,
        release_primary=release_primary,
        release_fallback=release_fallback,
        stop_hook=stop_hook,
        clock=clock or FakeClock(),
        deadman_poll_interval_s=deadman_poll_interval_s,
        arm_executor=arm_executor,
    )


def _consumer_boundary(tmp_path: Path, *, baseline_sha: str | None = None):
    tmp_path.mkdir(parents=True, exist_ok=True)
    unit_root = tmp_path / "unit"
    unit_root.mkdir()
    inputs = tmp_path / "inputs"
    inputs.mkdir()
    prior = tmp_path / "prior_unit"
    prior.mkdir()
    sealed = tmp_path / "sealed"
    sealed.mkdir()
    shared_cache = tmp_path / "shared_cache"
    shared_cache.mkdir()
    policy = AI.PathPolicy(permitted_read_roots=[inputs, unit_root],
                           permitted_write_roots=[unit_root],
                           sealed_paths=[sealed],
                           shared_cache_roots=[shared_cache])
    boundary = CS.B4FConsumerBoundary(
        admission_unit_id="digits_mlp__s11300001",
        attempt_id="digits_mlp__s11300001__a01",
        unit_root=unit_root, policy=policy,
        prior_unit_roots=[prior], prior_audit_roots=[prior / "audits"],
        baseline_expected_sha256=baseline_sha)
    return boundary, unit_root, inputs, prior, sealed, shared_cache


def test_deadman_stalled_release_callback_is_bounded_and_uses_fallback():
    calls = []

    def stalled_primary(unit_id, reason):
        calls.append("primary")
        time.sleep(0.40)
        return {"released": True}

    def fallback(unit_id, reason):
        calls.append("fallback")
        return {"released": True}

    deadman = G.DeadmanLeaseRelease(
        "digits_mlp__s11300001", ["GPU-test-0001"],
        primary_release=stalled_primary, fallback_release=fallback,
        detection_latency_s=0.01, release_bound_s=0.05, poll_interval_s=0.01)
    deadman.arm(now=1000.0)
    started = time.monotonic()
    result = deadman.check(now=1001.0)
    elapsed = time.monotonic() - started
    assert elapsed <= 0.20, f"stalled primary blocked release for {elapsed:.3f}s"
    assert "fallback" in calls
    assert result["released"] is True


def test_deadman_worst_case_bound_includes_poll_interval():
    deadman = G.DeadmanLeaseRelease(
        "digits_mlp__s11300001", ["GPU-test-0001"],
        primary_release=lambda unit_id, reason: {"released": True},
        fallback_release=lambda unit_id, reason: {"released": True},
        detection_latency_s=5.0, release_bound_s=55.0, poll_interval_s=1.0)
    snapshot = deadman.snapshot()
    assert snapshot["worst_case_extra_card_seconds"] + deadman.poll_interval_s <= 60.0


def test_submit_deadman_stalled_release_callback_is_bounded(tmp_path):
    monitor_mod = _load_tool("b4f_submit_deadman")
    heartbeat = tmp_path / "heartbeat.json"
    heartbeat.write_text(json.dumps({
        "schema": "b4f_job_heartbeat/v1", "unit_id": "digits_mlp__s11300001",
        "job_id": "760500.0", "seq": 3, "utc": "2026-12-19T06:00:00Z"}) + "\n")

    def stalled_release(job_id, unit_id, reason):
        time.sleep(0.40)
        return {"released": True}

    monitor = monitor_mod.B4FSubmitDeadmanMonitor(
        heartbeat_path=heartbeat, job_id="760500.0",
        unit_id="digits_mlp__s11300001", release=stalled_release,
        release_bound_s=0.05, clock=lambda: 1797660006.0)
    started = time.monotonic()
    monitor.evaluate_once()
    elapsed = time.monotonic() - started
    assert elapsed <= 0.20, f"submit-host release blocked for {elapsed:.3f}s"


def test_submit_deadman_rejects_release_timeout_beyond_bound(tmp_path):
    monitor_mod = _load_tool("b4f_submit_deadman")
    heartbeat = tmp_path / "heartbeat.json"
    heartbeat.write_text(json.dumps({
        "schema": "b4f_job_heartbeat/v1", "unit_id": "digits_mlp__s11300001",
        "job_id": "760500.0", "seq": 1, "utc": "2026-12-19T06:00:00Z"}) + "\n")
    with pytest.raises(monitor_mod.B4FDeadmanMonitorError):
        monitor_mod.B4FSubmitDeadmanMonitor(
            heartbeat_path=heartbeat, job_id="760500.0",
            unit_id="digits_mlp__s11300001",
            release_spec={"kind": "command", "argv": ["true"], "timeout_s": 60.0},
            detection_latency_s=5.0, release_bound_s=55.0)


def test_deadman_release_persists_stop_before_release(tmp_path):
    state_path = tmp_path / "budget.json"
    seen_stopped = []

    def primary(unit_id, reason):
        state = json.loads(state_path.read_text())
        seen_stopped.append(bool(state.get("stopped")))
        return {"released": True}

    clock = FakeClock()
    guard = G.B4FBudgetGuard(
        state_path, deadman_primary_release=primary,
        deadman_fallback_release=lambda unit_id, reason: {"released": True},
        clock=clock, deadman_poll_interval_s=0.01)
    guard.admit("digits_mlp__s11300001", ["GPU-test-0001"], 1000.0)
    clock.advance(6.0)
    deadline = time.monotonic() + 2.0
    while time.monotonic() < deadline and not (guard.deadman and guard.deadman.released):
        time.sleep(0.01)
    assert guard.deadman is not None and guard.deadman.released is True
    assert seen_stopped and seen_stopped[0] is True, "STOP was not persisted before release"
    assert json.loads(state_path.read_text())["stopped"] is True


def test_admission_refuses_nan_projected_cost():
    guard = G.B4FBudgetGuard()
    assert guard.can_admit(float("nan"))["admit"] is False


def test_budget_admission_reconciles_prior_attempt_spend(tmp_path):
    # A durable prior attempt spent 258.5 GPU-h of the 260 GPU-h cap and left no
    # transferable balance; S must be cumulative across attempt directories.
    prior = tmp_path / "prior_attempt"
    prior.mkdir()
    (prior / "terminal.json").write_text(json.dumps({
        "schema": "b4f_unit_terminal/v1",
        "unit_id": "digits_mlp__s11199999",
        "attempt_id": "digits_mlp__s11199999__a01",
        "status": "complete",
        "charged_gpu_h": 258.5,
        "actual_gpu_h": 258.5,
        "charged_card_seconds": 258.5 * 3600.0,
        "actual_card_seconds": 258.5 * 3600.0,
    }) + "\n")
    runner = _runner(
        tmp_path, release_primary=lambda unit_id, reason: {"released": True},
        release_fallback=lambda unit_id, reason: {"released": True},
        budget_state_path=tmp_path / "budget.json", attempt_root=tmp_path / "attempt")
    try:
        runner.admit(**_admit_kwargs())
    except G.B4FBudgetStop:
        return
    runner.settle(status="interrupted", actual_card_seconds=0.0)
    pytest.fail("admission ignored cumulative prior-attempt spend (S)")


def test_recovery_admission_requires_zero_exposure_prior_attempt(tmp_path):
    prior = tmp_path / "digits_mlp__s11300001__a01"
    prior.mkdir()
    (prior / "terminal.json").write_text(json.dumps({
        "unit_id": "digits_mlp__s11300001",
        "attempt_id": "digits_mlp__s11300001__a01",
        "status": "interrupted",
        "completed_arms": ["b4f:K:digits_mlp__s11300001"],
        "actual_gpu_h": 0.2,
    }) + "\n")
    runner = _runner(
        tmp_path, release_primary=lambda unit_id, reason: {"released": True},
        release_fallback=lambda unit_id, reason: {"released": True},
        budget_state_path=tmp_path / "budget.json",
        attempt_id="digits_mlp__s11300001__a02",
        attempt_root=tmp_path / "attempt2")
    try:
        runner.admit(**_admit_kwargs())
    except G.B4FBudgetStop:
        return
    runner.settle(status="interrupted", actual_card_seconds=0.0)
    pytest.fail("recovery admission accepted after prior exposure without eligibility check")


def test_baseline_key_refused_by_consumers_and_only_valid_scoring_identity(tmp_path):
    boundary, unit_root, inputs, prior, sealed, shared_cache = _consumer_boundary(tmp_path)
    boundary.prepare_roots()
    baseline_key = "b4f:baseline_shared:digits_mlp__s11300001"
    calls = [
        lambda: boundary.search_write(baseline_key, unit_root / "search" / "x"),
        lambda: boundary.search_read(baseline_key, unit_root / "search" / "x"),
        lambda: boundary.cache_write(baseline_key, unit_root / "cache" / "x"),
        lambda: boundary.cache_read(baseline_key, unit_root / "cache" / "x"),
        lambda: boundary.history_write(baseline_key, unit_root / "ledger" / "x"),
        lambda: boundary.history_read(baseline_key, unit_root / "ledger" / "x"),
        lambda: boundary.history_validate(baseline_key, []),
        lambda: boundary.audit_write(baseline_key, unit_root / "audits" / "x"),
        lambda: boundary.audit_read_search(baseline_key, unit_root / "search" / "x"),
        lambda: boundary.refit_write(baseline_key, unit_root / "refits" / "x"),
        lambda: boundary.refit_read_input(baseline_key, inputs / "fold.json"),
    ]
    for call in calls:
        with pytest.raises((AI.AuditIsolationError, CS.B4FConsumerError)):
            call()

    fake_identity = {
        "schema": CS.B4FBaselineIdentity.SCHEMA,
        "separate_start_identity": "baseline_fits_shared__s0",
        "separate_attempt_identity": "baseline_fits_shared__a00",
        "arm_campaign_output": False,
        "sha256": hashlib.sha256(b"baseline").hexdigest(),
    }
    b2, *_ = _consumer_boundary(tmp_path / "second", baseline_sha=fake_identity["sha256"])
    with pytest.raises(CS.B4FConsumerError):
        b2.scoring_join_baseline(fake_identity)


def test_cross_arm_search_output_refused(tmp_path):
    boundary, unit_root, inputs, prior, sealed, shared_cache = _consumer_boundary(tmp_path)
    boundary.prepare_roots()
    k_path = boundary.search_write(
        boundary.campaign_id("K"), unit_root / "search" / "K-result.jsonl")
    with pytest.raises(AI.AuditIsolationError):
        boundary.search_read(boundary.campaign_id("P"), k_path)


def test_storage_requires_copy_volume_check(tmp_path):
    wrapper_mod = _load_tool("b4f_job_wrapper")
    arms = []
    config = {
        "unit_id": "digits_mlp__s11300001",
        "attempt_id": "digits_mlp__s11300001__a01",
        "host": "c03-001-175.gridka.de",
        "card": "GPU-test-0001",
        "attempt_root": str(tmp_path / "attempt"),
        "launch_root": str(tmp_path),
        "heartbeat_path": str(tmp_path / "attempt" / "heartbeat.json"),
        "executor_config": {
            "schema": "paperb_b4f_executor_config/v1",
            "proposer_manifest": {"proposer": {}},
            "audit_environment_probe": lambda: {"ok": True},
        },
        "refit_state_path": str(tmp_path / "refit.json"),
        "audit_state_path": str(tmp_path / "audit.json"),
        "weight_gate_state_path": str(tmp_path / "weight_gate.json"),
        "budget_state_path": str(tmp_path / "budget.json"),
        "storage_state_path": str(tmp_path / "storage.json"),
        "roster_row": {"campaign_id": "digits_mlp__s11300001",
                       "arm_order": ["K", "P", "L", "X"]},
        "host_free_bytes": {"c03-001-175.gridka.de": 20 * G.GIB},
        "host_free_entries": {"c03-001-175.gridka.de": 2_000_000},
    }
    wrapper = wrapper_mod.B4FJobWrapper(
        config,
        release_primary=lambda unit_id, reason: {"released": True},
        release_fallback=lambda unit_id, reason: {"released": True},
        arm_executor=lambda **kw: arms.append(kw),
        audit_executor=lambda **kw: None, heartbeat_interval_s=0.02)
    with pytest.raises((G.B4FStorageStop, wrapper_mod.B4FLaunchBindingError)):
        wrapper.run()


def test_audit_recovery_attempt_cannot_charge_second_50_fits_for_same_start(tmp_path):
    audit = G.B4FAuditGuard(tmp_path / "audit.json")
    audit.admit_unit("digits_mlp__s11300001__a01", 100.0, seeds=list(range(11400001, 11400011)))
    for _ in range(G.AUDIT_FITS_PER_START):
        audit.charge_fit("digits_mlp__s11300001__a01", cpu_seconds=1.0)
    audit.settle_unit("digits_mlp__s11300001__a01")
    with pytest.raises(G.B4FBudgetStop):
        audit.admit_unit("digits_mlp__s11300001__a02", 101.0, seeds=list(range(11400001, 11400011)))


def _armed_runner(tmp_path, *, stop_hook=None, budget_path=None):
    tmp_path.mkdir(parents=True, exist_ok=True)
    clock = FakeClock()
    calls, primary, fallback = _release_recorder()
    runner = _runner(
        tmp_path, clock=clock, release_primary=primary, release_fallback=fallback,
        stop_hook=stop_hook, budget_state_path=budget_path or (tmp_path / "budget.json"),
        deadman_poll_interval_s=0.01)
    runner.admit(**_admit_kwargs())
    return runner, clock, calls


def _release_recorder():
    calls = []

    def primary(unit_id, reason):
        calls.append(("primary", unit_id, reason))
        return {"released": True}

    def fallback(unit_id, reason):
        calls.append(("fallback", unit_id, reason))
        return {"released": True}

    return calls, primary, fallback


@pytest.mark.parametrize("name,kwargs,expected_reason", [
    ("nan_observed", {"now": 1005.0, "observed_card_seconds": float("nan"),
                      "last_telemetry_at": 1005.0}, "invalid_or_untrusted_telemetry"),
    ("inf_observed", {"now": 1005.0, "observed_card_seconds": float("inf"),
                      "last_telemetry_at": 1005.0}, "invalid_or_untrusted_telemetry"),
    ("future_skew_over_2s", {"now": 1005.0, "observed_card_seconds": 5.0,
                             "last_telemetry_at": 1008.0}, "invalid_or_untrusted_telemetry"),
    ("negative_time", {"now": 1005.0, "observed_card_seconds": 5.0,
                       "last_telemetry_at": -1.0}, "invalid_or_untrusted_telemetry"),
])
def test_telemetry_invalid_values_safe_stop_and_withhold_outcome(
        tmp_path, name, kwargs, expected_reason):
    runner, _clock, _calls = _armed_runner(tmp_path / name)
    result = runner.heartbeat(**kwargs)
    assert result["action"] == "budget_stop"
    assert result["reason"] == expected_reason
    assert runner.budget.state["stopped"] is True
    record = runner.settle(status="complete", actual_card_seconds=5.0,
                           outcome={"must": "be withheld"})
    assert record["scientific_outcome_assigned"] is False
    assert record["outcome"] is None


def test_future_skew_within_tolerance_does_not_stop(tmp_path):
    runner, _clock, _calls = _armed_runner(tmp_path)
    result = runner.heartbeat(now=1005.0, observed_card_seconds=5.0,
                              last_telemetry_at=1006.5)
    assert result["action"] == "continue"
    assert runner.budget.state["stopped"] is False
    record = runner.settle(status="interrupted", actual_card_seconds=5.0)
    assert record["scientific_outcome_assigned"] is False


def test_stop_hook_exception_persists_stop_before_raising(tmp_path):
    budget_path = tmp_path / "budget.json"
    calls = []

    def failing_hook(unit_id, reason):
        calls.append((unit_id, reason))
        raise RuntimeError("release hook failed")

    runner, _clock, _calls = _armed_runner(
        tmp_path, stop_hook=failing_hook, budget_path=budget_path)
    with pytest.raises(RuntimeError):
        runner.heartbeat(now=1100.0, observed_card_seconds=10.0,
                         last_telemetry_at=1090.0)
    persisted = json.loads(budget_path.read_text())
    assert persisted["stopped"] is True
    assert persisted["stop_reason"] == "budget_stop_invalid_or_untrusted_telemetry"
    assert any(event.get("event") == "budget_stop" and event.get("stop_hook_error")
               for event in persisted["events"])
    assert calls == [("digits_mlp__s11300001", "invalid_or_untrusted_telemetry")]
    record = runner.settle(status="complete", actual_card_seconds=100.0, outcome=0.5)
    assert record["scientific_outcome_assigned"] is False


def test_admit_failure_after_deadman_start_releases_and_stops(tmp_path):
    calls, primary, fallback = _release_recorder()
    runner = _runner(
        tmp_path, release_primary=primary, release_fallback=fallback,
        budget_state_path=tmp_path / "budget.json", attempt_root=tmp_path / "attempt")
    # Make attempt-root creation fail after budget admission has armed the dead-man.
    (tmp_path / "attempt").write_text("occupied")
    try:
        with pytest.raises(Exception):
            runner.admit(**_admit_kwargs())
        assert runner.budget.state["active"] is None or runner.budget.state["stopped"] is True
        assert runner.budget.deadman is None or not runner.budget.deadman.armed
    finally:
        if runner.budget.deadman is not None:
            runner.budget.deadman.stop()
