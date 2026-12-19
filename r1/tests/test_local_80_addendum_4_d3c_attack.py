"""Local -80 addendum 4 adversarial checks for the D.3c b1bbb45a5 delta.

Tier-2 CPU-only tests: no launch, lease, GPU, campaign, model or protected read.
Probes Science r5 items 2-4 on the changed paths:
- fresh external single-use reconciliation and empty-stage start;
- first-acquisition accounting/dead-man and failed admission release;
- callback-independent host hard limit (timeout/systemd-run) wiring;
- hard charge bound arithmetic and final_outcome boundary.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from r1.c3 import d3c_budget as B
from r1.c3 import d3c_launch_binding as L

REPO = Path(__file__).resolve().parents[2]


class FakeClock:
    def __init__(self, value: float = 1000.0):
        self.value = float(value)

    def __call__(self) -> float:
        return self.value


def _ok(unit_id: str, reason: str):
    return {"released": True}


def _guard(*args, **kwargs):
    kwargs.setdefault("deadman_primary_release", _ok)
    kwargs.setdefault("deadman_fallback_release", _ok)
    return B.D3CBudgetGuard(*args, **kwargs)


def test_hard_charge_bound_agrees_with_admission_arithmetic():
    assert B.BOTH_HOSTS == 2
    assert B.HOST_HARD_LIMIT_S == pytest.approx(
        (B.U_MAX_GPU_H * 3600.0) / B.BOTH_HOSTS + 60.0)
    assert B.HOST_HARD_LIMIT_S == pytest.approx(8440.21065)
    assert B.HARD_CHARGE_BOUND_CARD_SECONDS == pytest.approx(
        min(B.U_MAX_GPU_H * 3600.0 + B.H_GPU_H * 3600.0,
            B.BOTH_HOSTS * B.HOST_HARD_LIMIT_S))
    assert B.HARD_CHARGE_BOUND_CARD_SECONDS == pytest.approx(16880.4213)
    assert B.HARD_CHARGE_BOUND_GPU_H == pytest.approx(B.U_MAX_GPU_H + B.H_GPU_H)
    assert B.HARD_CHARGE_BOUND_GPU_H == pytest.approx(4.689005916666667)


def test_fresh_stage_empty_ledger_reconciles_zero_against_external_records(tmp_path):
    guard = _guard(require_reconciled_ledger=True, require_external_sources=True,
                   clock=FakeClock(), deadman_poll_interval_s=0.01)
    rec = guard.reconcile_ledger([], scheduler_actual_gpu_h=0.0,
                                 lease_actual_gpu_h=0.0)
    assert rec["reconciled"] is True, rec
    assert rec["external_sources_verified"] is True
    assert guard.can_admit()["admit"] is True
    # The directory-scan entry point must admit a fresh stage with no attempt dirs.
    guard2 = _guard(require_reconciled_ledger=True, require_external_sources=True,
                    clock=FakeClock(), deadman_poll_interval_s=0.01)
    empty_root = tmp_path / "attempts"
    empty_root.mkdir()
    rec2 = guard2.reconcile_attempt_directories(
        [empty_root], scheduler_actual_gpu_h=0.0, lease_actual_gpu_h=0.0)
    assert rec2["reconciled"] is True, rec2
    assert guard2.can_admit()["admit"] is True


def test_host_hard_limit_is_wired_into_production_launch():
    production_sources = [
        REPO / "tools/d3c_production_wrapper.py",
        REPO / "r1/c3/d3c_production.py",
        REPO / "r1/c3/d3c_launch_binding.py",
    ]
    call_sites = []
    for path in production_sources:
        text = path.read_text(encoding="utf-8")
        if "host_hard_limit_argv(" in text and path.name != "d3c_launch_binding.py":
            call_sites.append(str(path.relative_to(REPO)))
    wrapper_text = (REPO / "tools/d3c_production_wrapper.py").read_text(encoding="utf-8")
    assert call_sites or ("host_hard_limit_argv(" in wrapper_text and
                          "timeout" in wrapper_text), (
        "host_hard_limit_argv is only defined/aliased; no production launch path "
        "wraps the GPU process in timeout/systemd-run, so independent host-side "
        "termination is not established")
    # The production wrapper must not launch the driver bare without that bound.
    assert "host_hard_limit_argv(" in wrapper_text or "RuntimeMaxSec" in wrapper_text


def test_failed_admit_unconfirmed_release_keeps_poller_and_active(tmp_path):
    state_path = tmp_path / "budget.json"
    guard = _guard(state_path, require_reconciled_ledger=True,
                   require_external_sources=True, clock=FakeClock(),
                   deadman_poll_interval_s=0.01)
    assert guard.reconcile_ledger([{"attempt_id": "prior", "actual_gpu_h": 0.0}],
                                  scheduler_actual_gpu_h=0.0,
                                  lease_actual_gpu_h=0.0)["reconciled"] is True

    def fail_second():
        raise RuntimeError("second host acquisition refused")

    def stalled_release():
        return {"released": False}

    hosts = L.D3CLeaseLaunchBinding.HOSTS
    binding = L.D3CLeaseLaunchBinding(
        unit_id="u", budget=guard,
        acquire={hosts[0]: (lambda: None), hosts[1]: fail_second},
        release_primary={h: stalled_release for h in hosts},
        release_fallback={h: stalled_release for h in hosts},
        clock=FakeClock(), release_timeout_s=0.05)
    try:
        with pytest.raises(RuntimeError):
            binding.acquire_and_admit(projected_gpu_h=0.5, now=1000.0)
        abort = binding.last_abort_result
        assert abort is not None and abort["released"] is False
        assert abort.get("settled") is None, (
            "unit was settled although lease release was unconfirmed")
        assert abort.get("poller_alive") is True
        assert guard.state["active"] is not None, (
            "active unit cleared before lease release was confirmed")
        assert guard.deadman is not None and guard.deadman.armed is True
        assert guard.state["outstanding_reserved_gpu_h"] == pytest.approx(B.U_MAX_GPU_H)
        assert guard.accounting_spend_gpu_h == pytest.approx(B.HARD_CHARGE_BOUND_GPU_H)
    finally:
        if guard.deadman is not None:
            guard.deadman.stop()


def test_crash_between_begin_acquisition_and_first_host_is_durable_and_fail_closed(tmp_path):
    state_path = tmp_path / "budget.json"
    hosts = list(L.D3CLeaseLaunchBinding.HOSTS)
    first = _guard(state_path, require_reconciled_ledger=True,
                   require_external_sources=True, clock=FakeClock(),
                   deadman_poll_interval_s=0.01)
    assert first.reconcile_ledger([{"attempt_id": "prior", "actual_gpu_h": 0.0}],
                                  scheduler_actual_gpu_h=0.0,
                                  lease_actual_gpu_h=0.0)["reconciled"] is True
    first.begin_acquisition("u", hosts, 1000.0, projected_gpu_h=0.5)
    try:
        saved = json.loads(state_path.read_text())
        assert saved["active"] is not None
        assert saved["active"]["acquiring"] is True
        assert saved["active"]["acquired_hosts"] == []
        assert saved["outstanding_reserved_gpu_h"] == pytest.approx(B.U_MAX_GPU_H)
        # Simulate a process crash after begin_acquisition and before host 1.
        if first.deadman is not None:
            first.deadman.stop()
        reloaded = _guard(state_path, require_reconciled_ledger=True,
                          require_external_sources=True, clock=FakeClock(),
                          deadman_poll_interval_s=0.01)
        assert reloaded.state["active"] is not None
        assert reloaded.state["outstanding_reserved_gpu_h"] == pytest.approx(B.U_MAX_GPU_H)
        assert reloaded.can_admit()["admit"] is False
        assert reloaded.reconcile_ledger(
            [{"attempt_id": "prior", "actual_gpu_h": 0.0}],
            scheduler_actual_gpu_h=0.0, lease_actual_gpu_h=0.0)["reconciled"] is True
        with pytest.raises(B.BudgetStop):
            reloaded.begin_acquisition("u", hosts, 1001.0, projected_gpu_h=0.5)
        assert reloaded.state["active"]["unit_id"] == "u"
        assert reloaded.state["outstanding_reserved_gpu_h"] == pytest.approx(B.U_MAX_GPU_H)
    finally:
        if first.deadman is not None:
            first.deadman.stop()


def test_final_outcome_terminal_audit_scalar_cannot_reach_pre_action_prefix(tmp_path):
    from r1.c3 import d3c_control as C
    from r1.c3 import d3c_features as F
    from r1.c3 import d3c_audit_isolation as AI
    rows = [
        {"step": 0, "decision": "baseline", "best_after": 0.5,
         "final_outcome": {"kind": "ok", "value": 0.5}},
        {"step": 1, "decision": "kept", "best_after": 0.6,
         "final_outcome": {"kind": "ok", "value": 0.55}},
    ]
    p = tmp_path / "campaign_ledger.jsonl"
    p.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows),
                 encoding="utf-8")
    assert [r["step"] for r in C._read_prefix(p, 2)] == [0, 1]
    current = {"step": 2, "decision": "kept", "best_after": 0.7,
               "final_outcome": {"kind": "ok", "value": 0.999999}}
    p2 = tmp_path / "campaign_ledger_with_current.jsonl"
    p2.write_text("".join(json.dumps(r, sort_keys=True) + "\n"
                          for r in rows + [current]), encoding="utf-8")
    with pytest.raises(C.D3CControlError):
        C._read_prefix(p2, 2)
    with pytest.raises(F.D3CFeatureError):
        F.build_online_t1(rows + [current], campaign_id="c", node="mlab_cifar10",
                          spec_suite="c1", metric_direction="maximize",
                          sigma_node=1.0, step=2, proposal_diff="",
                          provenance={}, model_digest="0" * 64)
