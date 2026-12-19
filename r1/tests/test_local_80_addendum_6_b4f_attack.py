"""Local -80 addendum 6 adversarial tests for the §4F item-3 code (ae0e559ae)
and addendum 33 changes (2e2e19259), tier 2, Mac CPU only.

These tests fail on the reviewed tip and pass once the corresponding
refusals/gate bounds are enforced.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

from r1.c3 import b4f_guards as G
from r1.c3 import b4f_runner as R

SEEDS = list(range(11400001, 11400011))


class FakeClock:
    def __init__(self, start: float = 1000.0):
        self.value = float(start)

    def __call__(self) -> float:
        return self.value

    def advance(self, seconds: float) -> None:
        self.value += float(seconds)


def _release(unit_id: str, reason: str):
    return {"released": True, "channel": "primary"}


def _admit_kwargs():
    return {
        "host_free_bytes": {"c03-001-175.gridka.de": 20 * G.GIB},
        "host_free_entries": {"c03-001-175.gridka.de": 2_000_000},
    }


def _runner(tmp_path: Path, *, roster_row=None, weight_gate_inputs=None,
            weight_gate_state_path=None, arm_executor=None):
    return R.B4FUnitRunner(
        unit_id="digits_mlp__s11300001",
        attempt_id="digits_mlp__s11300001__a01",
        host="c03-001-175.gridka.de",
        card="GPU-test-0001",
        attempt_root=tmp_path / "attempt",
        launch_root=tmp_path,
        roster_row=roster_row,
        budget_state_path=tmp_path / "budget.json",
        storage_state_path=tmp_path / "storage.json",
        audit_state_path=tmp_path / "audit.json",
        weight_gate_state_path=weight_gate_state_path,
        weight_gate_inputs=weight_gate_inputs,
        release_primary=_release,
        release_fallback=_release,
        clock=FakeClock(),
        deadman_poll_interval_s=1.0,
        arm_executor=arm_executor,
    )


@pytest.mark.parametrize("roster_row", [
    {"campaign_id": "digits_mlp__s11300001", "arm_order": ["P", "K", "X", "L"]},
    {"campaign_id": "digits_mlp__s11300001", "order": "0",
     "arm_order": ["P", "K", "X", "L"]},
    None,
])
def test_add6_order_zero_weight_gate_is_not_skipped_on_missing_or_mistyped_order(
        tmp_path, roster_row):
    """The gate must not be bypassed when order 0 cannot be established."""
    arms: list[str] = []
    runner = _runner(tmp_path, roster_row=roster_row,
                     weight_gate_state_path=tmp_path / "gate.json",
                     weight_gate_inputs=None,
                     arm_executor=lambda **kw: arms.append(kw["arm"]))
    runner.admit(**_admit_kwargs())
    try:
        terminal = runner.execute()
    except (G.B4FWeightGateStop, G.B4FBudgetStop, R.B4FRunnerError):
        assert arms == []
        return
    assert arms == [], "order-0 campaigns ran without the pre-campaign weight gate"
    assert terminal.get("status") == "stopped"
    assert runner.weight_gate_result is not None
    assert runner.weight_gate_result.get("checked") is True


def test_add6_audit_orphan_consumption_record_refuses_new_attempt_after_state_loss(
        tmp_path):
    """A consumption record without a terminal receipt must refuse on restart
    even when a new attempt id is presented and the guard state was not saved."""
    state = tmp_path / "audit.json"
    guard = G.B4FAuditGuard(state)
    res = guard.admit_unit("digits_mlp__s11300001__a01", 100.0, seeds=SEEDS)
    cp = Path(res["consumption_record"])
    assert cp.is_file() and not Path(
        str(cp).replace(".consumption.json", ".terminal.json")).exists()
    state.unlink()  # crash before the guard state save
    reloaded = G.B4FAuditGuard(state)
    with pytest.raises(G.B4FBudgetStop):
        reloaded.admit_unit("digits_mlp__s11300001__a02", 101.0, seeds=SEEDS)


def test_add6_audit_retry_allowance_is_stage_wide(tmp_path):
    """One reserved audit retry for the whole stage, not one per start."""
    guard = G.B4FAuditGuard(tmp_path / "audit.json")
    for uid in ("digits_mlp__s11300001__a01", "digits_mlp__s11300001__a02"):
        guard.admit_unit(uid, 100.0, seeds=SEEDS)
        guard.settle_unit(uid, status="environment_refusal")
    guard.admit_unit("mlgym_fmnist__s11300002__a01", 100.0, seeds=SEEDS)
    guard.settle_unit("mlgym_fmnist__s11300002__a01", status="environment_refusal")
    with pytest.raises(G.B4FBudgetStop):
        guard.admit_unit("mlgym_fmnist__s11300002__a02", 101.0, seeds=SEEDS)


def test_add6_audit_admission_requires_ten_common_seeds(tmp_path):
    """The audit consumption record must bind the ten common seeds."""
    guard = G.B4FAuditGuard(tmp_path / "audit.json")
    with pytest.raises(G.B4FBudgetStop):
        guard.admit_unit("digits_mlp__s11300001__a01", 100.0, seeds=None)
    # Runner path: a roster row without audit_seeds must refuse, not admit null.
    runner = _runner(
        tmp_path / "runner",
        roster_row={"campaign_id": "digits_mlp__s11300001", "order": 1,
                    "arm_order": ["P", "K", "X", "L"]},
    )
    with pytest.raises((G.B4FBudgetStop, R.B4FRunnerError)):
        runner.admit_audit_unit(now=100.0)


def test_add6_durable_consumption_root_required(tmp_path):
    """Refit/audit admission without a durable consumption root must refuse."""
    refit = G.B4FRefitGuard()
    with pytest.raises(G.B4FBudgetStop):
        refit.admit("K", 100.0, projected_gpu_h=0.1,
                    recipe_sha256="a" * 64, inputs_sha256="b" * 64)
    audit = G.B4FAuditGuard()
    with pytest.raises(G.B4FBudgetStop):
        audit.admit_unit("digits_mlp__s11300001__a01", 100.0, seeds=SEEDS)


def test_add6_audit_retry_requires_proven_environment_refusal(tmp_path):
    """execution_plan audit_retry is limited to a proven environment refusal;
    an interrupted zero-fit attempt must not consume the retry allowance."""
    guard = G.B4FAuditGuard(tmp_path / "audit.json")
    guard.admit_unit("digits_mlp__s11300001__a01", 100.0, seeds=SEEDS)
    guard.settle_unit("digits_mlp__s11300001__a01", status="interrupted")
    with pytest.raises(G.B4FBudgetStop):
        guard.admit_unit("digits_mlp__s11300001__a02", 101.0, seeds=SEEDS)


def test_add6_weight_gate_requires_distinct_policy_identity_digests(tmp_path):
    """Policy identities must be present and distinct, not only the weights."""
    k_sha, p_sha = "1" * 64, "2" * 64
    arm_pins = {
        "K": {"model": {"sha256": k_sha}},
        "P": {"model": {"sha256": p_sha}},
    }
    refit_receipts = {
        "K": {"terminal": True, "status": "complete", "weights_sha256": k_sha},
        "P": {"terminal": True, "status": "complete", "weights_sha256": p_sha},
    }
    routing_table = {"routing": {
        "K": {"channel": "kev_sidecar", "model_source": "refit_K",
              "deployed_model": {"sha256": k_sha}},
        "P": {"channel": "kev_sidecar", "model_source": "refit_P",
              "deployed_model": {"sha256": p_sha}},
    }}
    published = {
        "K": {"published": True, "sha256": k_sha},
        "P": {"published": True, "sha256": p_sha},
    }
    gate = G.B4FLoadedWeightGate(tmp_path / "gate.json")
    with pytest.raises(G.B4FWeightGateStop):
        gate.check_order_zero(
            roster_row={"order": 0, "campaign_id": "digits_mlp__s11300001"},
            arm_pins=arm_pins, refit_receipts=refit_receipts,
            routing_table=routing_table, published_digests=published)
