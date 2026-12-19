"""Local -80 addendum 4 adversarial checks for the §4F b99e3343e delta.

Tier-2 CPU-only tests: no launch, lease, GPU, campaign, refit, audit, model or
protected read.  Probes the addendum 30/30a paths:
- scheduler-side hard limit (allowed_job_duration_s) missing/invalid/too wide;
- uncapped actual spend variants (missing, capped, clamped, charged-only);
- fresh single-use reconciliation and reload;
- callback-independent unconfirmed-release charge bound persistence and
  overrun clamping.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

from r1.c3 import b4f_guards as G
from r1.c3 import b4f_runner as R

REPO = Path(__file__).resolve().parents[2]


def _load_tool(name: str):
    path = REPO / "tools" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"_local80a4_{name}", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class FakeClock:
    def __init__(self, start: float = 1000.0):
        self.value = float(start)

    def __call__(self) -> float:
        return self.value


def _release_ok(unit_id: str, reason: str):
    return {"released": True}


def _wrapper_config(tmp_path: Path, **extra):
    cfg = {
        "unit_id": "digits_mlp__s11300001",
        "attempt_id": "digits_mlp__s11300001__a01",
        "host": "c03-001-175.gridka.de", "card": "GPU-test-0001",
        "attempt_root": str(tmp_path / "attempt"), "launch_root": str(tmp_path),
        "heartbeat_path": str(tmp_path / "heartbeat.json"),
        "host_free_bytes": {"c03-001-175.gridka.de": 20 * G.GIB},
        "host_free_entries": {"c03-001-175.gridka.de": 2_000_000},
        "copy_host": "c03-001-175.gridka.de",
        "copy_free_bytes": 20 * G.GIB, "copy_free_entries": 2_000_000,
        "retained_bytes": 0, "retained_entries": 0,
    }
    cfg.update(extra)
    return cfg


def test_wrapper_scheduler_limit_missing_defaults_safe_and_invalid_is_rejected(tmp_path):
    wrapper_mod = _load_tool("b4f_job_wrapper")
    # A submit config that omitted the scheduler limit still binds the 3,660 s cap.
    wrapper = wrapper_mod.B4FJobWrapper(
        _wrapper_config(tmp_path),
        release_primary=lambda u, r: {"released": True},
        release_fallback=lambda u, r: {"released": True},
        arm_executor=lambda **kw: None)
    assert wrapper.allowed_job_duration_s == G.SCHEDULER_HARD_LIMIT_S == 3660.0
    for bad in (None, "nan", "inf", float("nan"), float("inf"), 0, -1, 3660.000001):
        with pytest.raises(wrapper_mod.B4FLaunchBindingError):
            wrapper_mod.B4FJobWrapper(
                _wrapper_config(tmp_path, allowed_job_duration_s=bad),
                release_primary=lambda u, r: {"released": True},
                release_fallback=lambda u, r: {"released": True},
                arm_executor=lambda **kw: None)
    ok = wrapper_mod.B4FJobWrapper(
        _wrapper_config(tmp_path, allowed_job_duration_s=3600.0),
        release_primary=lambda u, r: {"released": True},
        release_fallback=lambda u, r: {"released": True},
        arm_executor=lambda **kw: None)
    assert ok.allowed_job_duration_s == 3600.0


def test_uncapped_actual_refusal_variants():
    guard = G.B4FBudgetGuard(require_reconciled_ledger=True)
    bad_entries = [
        {"attempt_id": "a1", "status": "complete", "charged_gpu_h": 1.0},
        {"attempt_id": "a1", "status": "complete", "actual_gpu_h": 1.0,
         "actual_spend_source": "charged"},
        {"attempt_id": "a1", "status": "complete", "actual_gpu_h": 1.0,
         "actual_spend_source": "clamped"},
        {"attempt_id": "a1", "status": "complete", "actual_gpu_h": 1.0,
         "actual_is_uncapped": False},
        {"attempt_id": "a1", "status": "complete", "actual_gpu_h": 1.0,
         "actual_uncapped": False},
        {"attempt_id": "a1", "status": "complete", "actual_gpu_h": 1.0,
         "actual_clamped": True},
        {"attempt_id": "a1", "status": "complete", "actual_gpu_h": 1.0,
         "actual_spend": {"clamped": True, "value": 3600.0}},
        {"attempt_id": "a1", "status": "complete", "actual_gpu_h": 1.0,
         "actual_spend": {"is_uncapped": False, "value": 3600.0}},
    ]
    for entry in bad_entries:
        rec = guard.reconcile_ledger([entry])
        assert rec["reconciled"] is False, entry
        assert guard._reconciled_this_process is False
    good = guard.reconcile_ledger([{
        "attempt_id": "a1", "status": "complete",
        "actual_gpu_h": 0.5, "actual_card_seconds": 1800.0,
        "actual_spend_source": "device"}])
    assert good["reconciled"] is True
    assert guard.accounting_spend_gpu_h == pytest.approx(0.5)


def test_unconfirmed_charge_bound_is_persisted_and_survives_reload(tmp_path):
    state_path = tmp_path / "budget.json"
    guard = G.B4FBudgetGuard(
        state_path, deadman_primary_release=_release_ok,
        deadman_fallback_release=_release_ok, clock=FakeClock(),
        deadman_poll_interval_s=0.01, require_reconciled_ledger=True)
    guard.reconcile_ledger([{"attempt_id": "prior", "actual_gpu_h": 0.0}])
    guard.admit("digits_mlp__s11300001", ["GPU-test-0001"], 1000.0)
    try:
        bound = guard.mark_release_unconfirmed("digits_mlp__s11300001",
                                                {"released": False})
        assert bound["charge_bound_card_seconds"] == 3660.0
        saved = json.loads(state_path.read_text())
        assert saved["unconfirmed_charge_card_seconds"] == 3660.0
        assert saved["active"]["release_unconfirmed"] is True
        assert abs(guard.accounting_spend_gpu_h - 3660.0 / 3600.0) < 1e-12
        reloaded = G.B4FBudgetGuard(
            state_path, deadman_primary_release=_release_ok,
            deadman_fallback_release=_release_ok, clock=FakeClock(),
            deadman_poll_interval_s=0.01, require_reconciled_ledger=True)
        assert reloaded.state["unconfirmed_charge_card_seconds"] == 3660.0
        assert reloaded.accounting_spend_gpu_h >= 3660.0 / 3600.0
        assert reloaded.can_admit()["admit"] is False
    finally:
        if guard.deadman is not None:
            guard.deadman.stop()


def test_late_confirmed_release_after_unconfirmed_still_charges_hard_bound(tmp_path):
    state_path = tmp_path / "budget.json"
    calls = []

    def stalled(unit_id: str, reason: str):
        calls.append(("stalled", unit_id, reason))
        return {"released": False}

    runner = R.B4FUnitRunner(
        unit_id="digits_mlp__s11300001",
        attempt_id="digits_mlp__s11300001__a01",
        host="c03-001-175.gridka.de", card="GPU-test-0001",
        attempt_root=tmp_path / "attempt", launch_root=tmp_path,
        roster_row={"campaign_id": "digits_mlp__s11300001",
                    "arm_order": ["P", "K", "X", "L"]},
        budget_state_path=state_path,
        release_primary=stalled, release_fallback=stalled,
        clock=FakeClock(), deadman_poll_interval_s=0.01)
    runner.admit(
        host_free_bytes={"c03-001-175.gridka.de": 20 * G.GIB},
        host_free_entries={"c03-001-175.gridka.de": 2_000_000})
    try:
        first = runner.abort_active_unit("stalled_release")
        assert first["released"] is False and first["settled"] is None
        assert runner.budget.state["active"] is not None
        # A later confirmed release cannot erase the already-incurred hard bound.
        runner.release_primary = _release_ok
        runner.release_fallback = _release_ok
        record = runner.budget.settle(
            "digits_mlp__s11300001", actual_card_seconds=10.0,
            status="interrupted", outcome=None)
        assert record["charged_card_seconds"] == pytest.approx(3660.0)
        assert record["scientific_outcome_assigned"] is False
        assert runner.budget.state["unconfirmed_charge_card_seconds"] == 0.0
    finally:
        if runner.budget.deadman is not None:
            runner.budget.deadman.stop()
