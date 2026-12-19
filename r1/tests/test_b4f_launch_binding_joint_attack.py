"""Local -80 addendum 1 joint root-cause cross-port adversarial checks for §4F.

Ported in intent from the -79 D.3c revision-6 attack patterns onto
``compute-20261219-75-b4f-launch-binding`` @ ``e2055be4b``:

* primary and fallback share one per-host release deadline;
* the failure-cleanup path is bounded and keeps the poller alive until
  release is confirmed;
* re-check of the remaining -80 findings on changed paths (recovery
  eligibility, unknown attempt directories in the ledger, cross-arm
  directory isolation).

Synthetic CPU-only tests: no launch, lease, campaign, refit, audit, model,
GPU or protected data read.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import pytest

from r1.c3 import b4f_consumers as CS
from r1.c3 import b4f_guards as G
from r1.c3 import b4f_runner as R
from r1.c3 import d3c_audit_isolation as AI


class FakeClock:
    def __init__(self, start: float = 1000.0):
        self.value = float(start)

    def __call__(self) -> float:
        return self.value


def _admit_kwargs():
    return {
        "host_free_bytes": {"c03-001-175.gridka.de": 20 * G.GIB},
        "host_free_entries": {"c03-001-175.gridka.de": 2_000_000},
    }


def _runner(tmp_path: Path, *, release_primary=None, release_fallback=None,
            attempt_id="digits_mlp__s11300001__a01", attempt_root=None):
    return R.B4FUnitRunner(
        unit_id="digits_mlp__s11300001",
        attempt_id=attempt_id,
        host="c03-001-175.gridka.de",
        card="GPU-test-0001",
        attempt_root=attempt_root or (tmp_path / "attempt"),
        launch_root=tmp_path,
        roster_row={"campaign_id": "digits_mlp__s11300001",
                    "arm_order": ["P", "K", "X", "L"]},
        budget_state_path=tmp_path / "budget.json",
        release_primary=release_primary,
        release_fallback=release_fallback,
        clock=FakeClock(),
        deadman_poll_interval_s=0.01,
    )


def _consumer_boundary(tmp_path: Path):
    tmp_path.mkdir(parents=True, exist_ok=True)
    unit_root = tmp_path / "unit"
    unit_root.mkdir()
    inputs = tmp_path / "inputs"
    inputs.mkdir()
    prior = tmp_path / "prior_unit"
    prior.mkdir()
    policy = AI.PathPolicy(permitted_read_roots=[inputs, unit_root],
                           permitted_write_roots=[unit_root],
                           sealed_paths=[tmp_path / "sealed"],
                           shared_cache_roots=[tmp_path / "cache"])
    boundary = CS.B4FConsumerBoundary(
        admission_unit_id="digits_mlp__s11300001",
        attempt_id="digits_mlp__s11300001__a01",
        unit_root=unit_root, policy=policy,
        prior_unit_roots=[prior], prior_audit_roots=[prior / "audits"])
    return boundary, unit_root


def test_deadman_primary_and_fallback_share_one_host_deadline():
    calls = []

    def slow_primary(unit_id, reason):
        calls.append("primary")
        time.sleep(0.20)
        return {"released": True}

    def slow_fallback(unit_id, reason):
        calls.append("fallback")
        time.sleep(0.20)
        return {"released": True}

    deadman = G.DeadmanLeaseRelease(
        "digits_mlp__s11300001", ["GPU-test-0001"],
        primary_release=slow_primary, fallback_release=slow_fallback,
        detection_latency_s=0.01, release_bound_s=0.10, poll_interval_s=0.01)
    deadman.arm(now=1000.0)
    started = time.monotonic()
    snapshot = deadman.check(now=1001.0)
    elapsed = time.monotonic() - started
    assert calls == ["primary", "fallback"]
    assert elapsed <= 0.13, f"primary+fallback exceeded one host deadline: {elapsed:.3f}s"
    assert snapshot["released"] is False


def test_failure_cleanup_release_is_bounded(monkeypatch, tmp_path):
    monkeypatch.setattr(G, "RELEASE_CALL_BOUND_SECONDS", 0.05)
    calls = []

    def slow_primary(unit_id, reason):
        calls.append("primary")
        time.sleep(0.30)
        return {"released": True}

    def slow_fallback(unit_id, reason):
        calls.append("fallback")
        time.sleep(0.30)
        return {"released": True}

    runner = _runner(tmp_path, release_primary=slow_primary,
                     release_fallback=slow_fallback)
    runner.admit(**_admit_kwargs())
    try:
        started = time.monotonic()
        result = runner.abort_active_unit("cleanup_probe")
        elapsed = time.monotonic() - started
        assert calls == ["primary", "fallback"]
        assert elapsed <= 0.05 + 0.04, f"cleanup path was not bounded: {elapsed:.3f}s"
        assert result["released"] is False
    finally:
        if runner.budget.deadman is not None:
            runner.budget.deadman.stop()


def test_unconfirmed_release_keeps_poller_alive_and_unit_unsettled(tmp_path):
    def refuse_primary(unit_id, reason):
        return {"released": False}

    def refuse_fallback(unit_id, reason):
        return {"released": False}

    runner = _runner(tmp_path, release_primary=refuse_primary,
                     release_fallback=refuse_fallback)
    runner.admit(**_admit_kwargs())
    try:
        result = runner.abort_active_unit("cleanup_unconfirmed")
        assert result["released"] is False
        assert result.get("settled") is None, "unit was settled before release was confirmed"
        assert runner.budget.state["active"] is not None
        assert runner.budget.deadman is not None
        assert runner.budget.deadman.armed is True
        assert runner.budget.state["stopped"] is True
    finally:
        if runner.budget.deadman is not None:
            runner.budget.deadman.stop()


def test_recovery_refuses_generic_interrupted_attempt_without_admission_failure_receipt(tmp_path):
    prior = tmp_path / "digits_mlp__s11300001__a01"
    prior.mkdir()
    (prior / "terminal.json").write_text(json.dumps({
        "unit_id": "digits_mlp__s11300001",
        "attempt_id": "digits_mlp__s11300001__a01",
        "status": "interrupted",
        "completed_arms": [],
        "error": "RuntimeError: mid-arm failure",
        "actual_gpu_h": 0.2,
    }) + "\n")
    runner = _runner(
        tmp_path,
        release_primary=lambda unit_id, reason: {"released": True},
        release_fallback=lambda unit_id, reason: {"released": True},
        attempt_id="digits_mlp__s11300001__a02",
        attempt_root=tmp_path / "attempt2")
    try:
        runner.admit(**_admit_kwargs())
    except G.B4FBudgetStop:
        return
    if runner.budget.state.get("active") is not None:
        runner.settle(status="interrupted", actual_card_seconds=0.0)
    pytest.fail("generic interrupted attempt admitted as zero-exposure recovery")


def test_attempt_directory_without_terminal_refuses_admission(tmp_path):
    prior = tmp_path / "digits_mlp__s11199999__a01"
    prior.mkdir()
    (prior / "admission.json").write_text(json.dumps({
        "unit_id": "digits_mlp__s11199999",
        "attempt_id": "digits_mlp__s11199999__a01",
        "partial": True,
    }) + "\n")
    runner = _runner(
        tmp_path,
        release_primary=lambda unit_id, reason: {"released": True},
        release_fallback=lambda unit_id, reason: {"released": True},
        attempt_root=tmp_path / "attempt")
    try:
        runner.admit(**_admit_kwargs())
    except G.B4FBudgetStop:
        return
    if runner.budget.state.get("active") is not None:
        runner.settle(status="interrupted", actual_card_seconds=0.0)
    pytest.fail("unknown attempt directory without terminal.json was silently skipped")


def test_cross_arm_directory_read_refused(tmp_path):
    boundary, unit_root = _consumer_boundary(tmp_path)
    boundary.prepare_roots()
    k_dir = boundary.search_write(boundary.campaign_id("K"), unit_root / "search" / "K")
    k_dir.mkdir()
    k_file = k_dir / "out.jsonl"
    k_file.write_text("K search output\n")
    with pytest.raises((AI.AuditIsolationError, CS.B4FConsumerError)):
        boundary.search_read(boundary.campaign_id("P"), k_file)


def test_cross_arm_directory_write_refused(tmp_path):
    boundary, unit_root = _consumer_boundary(tmp_path)
    boundary.prepare_roots()
    k_dir = boundary.search_write(boundary.campaign_id("K"), unit_root / "search" / "K")
    k_dir.mkdir()
    with pytest.raises((AI.AuditIsolationError, CS.B4FConsumerError)):
        boundary.search_write(boundary.campaign_id("P"), k_dir / "intruder.jsonl")


def test_admission_refuses_negative_cost_and_missing_release_callbacks():
    guard = G.B4FBudgetGuard()
    assert guard.can_admit(float("nan"))["admit"] is False
    assert guard.can_admit(-0.1)["admit"] is False
    assert guard.can_admit(0.5)["admit"] is False
    primary_only = G.B4FBudgetGuard(
        deadman_primary_release=lambda unit_id, reason: {"released": True})
    assert primary_only.can_admit(0.5)["admit"] is False
