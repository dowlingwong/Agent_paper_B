"""Tier-2 integration tests for the §4F launch binding (compute -75 add. 25 part 2).

Synthetic CPU-only tests: no campaign, model, server, GPU, lease, data read or
reservation is run.  They exercise the guard wiring through the actual
``r1.c3.b4f_runner`` and ``tools/b4f_job_wrapper.py`` paths:

* admission refused (budget guard refuses before the attempt root exists);
* stall leading to dead-man release (independent timer releases on watchdog silence);
* undercount leading to STOP (held-card wall floor; outcome withheld);
* storage refusal (pre-attempt free-space check refuses before any arm work).
"""
from __future__ import annotations

import importlib.util
import json
import time
from pathlib import Path

import pytest

from r1.c3 import b4f_guards as G
from r1.c3 import b4f_runner as R

REPO = Path(__file__).resolve().parents[2]


def _load_tool(name: str):
    path = REPO / "tools" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"_b4f_test_{name}", path)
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


def _release_recorder():
    calls = []

    def primary(unit_id: str, reason: str):
        calls.append(("primary", unit_id, reason))
        return {"released": True, "channel": "primary"}

    def fallback(unit_id: str, reason: str):
        calls.append(("fallback", unit_id, reason))
        return {"released": True, "channel": "fallback"}

    return calls, primary, fallback


def _admit_kwargs():
    free_bytes = { "c03-001-175.gridka.de": 20 * G.GIB }
    free_entries = { "c03-001-175.gridka.de": 2_000_000 }
    return {"host_free_bytes": free_bytes, "host_free_entries": free_entries}


def _runner(tmp_path: Path, *, clock=None, release_primary=None, release_fallback=None,
            deadman_poll_interval_s: float = 1.0, stop_hook=None,
            budget_state_path=None, storage_state_path=None, arm_executor=None):
    return R.B4FUnitRunner(
        unit_id="digits_mlp__s11300001",
        attempt_id="digits_mlp__s11300001__a01",
        host="c03-001-175.gridka.de",
        card="GPU-test-0001",
        attempt_root=tmp_path / "attempt",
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


def test_constants_match_stage_record():
    assert G.CAP_GPU_H == 260.0
    assert G.U_MAX_GPU_H == 1.0 and G.R_GPU_H == 1.0
    assert abs(G.H_GPU_H - 60.0 / 3600.0) < 1e-15
    assert abs(G.ADMIT_RESERVE_GPU_H - (2.0 + 60.0 / 3600.0)) < 1e-15
    assert (G.BASE_BYTES, G.BASE_ENTRIES) == (1399238692, 282185)
    assert (G.ATTEMPT_WORST_CASE_BYTES, G.ATTEMPT_WORST_CASE_ENTRIES) == (3844063, 776)
    assert (G.RETAINED_BYTES_MAX, G.RETAINED_ENTRIES_MAX) == (2798477864, 564928)
    assert (G.TOTAL_OUTPUT_TREE_BYTES, G.TOTAL_OUTPUT_TREE_ENTRIES) == (4197716556, 847113)
    assert (G.HOST_REQUIRED_EACH_BYTES, G.HOST_REQUIRED_EACH_ENTRIES) == (13764142232, 1694226)


def test_admission_refused_before_attempt_root(tmp_path):
    budget_path = tmp_path / "budget_state.json"
    state_guard = G.B4FBudgetGuard(budget_path)
    # Leave balance 2.0 GPU-h, below the 2.0166667 GPU-h admission reserve.
    state_guard.state["spent_card_seconds"] = (G.CAP_GPU_H - 2.0) * 3600.0
    state_guard._save()
    calls, primary, fallback = _release_recorder()
    arms = []
    runner = _runner(tmp_path, release_primary=primary, release_fallback=fallback,
                     budget_state_path=budget_path,
                     arm_executor=lambda **kw: arms.append(kw))
    with pytest.raises(G.B4FBudgetStop):
        runner.admit(**_admit_kwargs())
    assert runner.budget.state["stopped"] is True
    assert runner.budget.state["stop_reason"] == "budget_stop_before_admission"
    assert runner.budget.state["active"] is None
    assert runner.budget.deadman is None
    assert calls == []
    assert not runner.attempt_root.exists()
    assert arms == []
    assert runner.admission_refusal["stage"] == "budget_admission"


def test_stall_leads_to_deadman_release(tmp_path):
    clock = FakeClock()
    calls, primary, fallback = _release_recorder()
    runner = _runner(tmp_path, clock=clock, release_primary=primary, release_fallback=fallback,
                     deadman_poll_interval_s=0.01)
    runner.admit(**_admit_kwargs())
    assert runner.budget.deadman is not None
    assert runner.budget.deadman.armed is True
    # Simulate a stalled watchdog/heartbeat: no heartbeat for more than 5 s.
    clock.advance(6.0)
    deadline = time.monotonic() + 3.0
    while time.monotonic() < deadline and not runner.budget.deadman.released:
        time.sleep(0.01)
    assert runner.budget.deadman.released is True
    assert calls and calls[0][0] == "primary"
    assert calls[0][2] == "independent_deadman_lease_expiry"
    result = runner.budget.deadman.result
    assert result is not None and result["released"] is True
    assert result["detection_latency_s"] == 5.0
    assert result["release_bound_s"] == 55.0
    record = runner.settle(status="interrupted", actual_card_seconds=6.0)
    assert record["scientific_outcome_assigned"] is False
    assert runner.budget.deadman.armed is False


def test_deadman_primary_failure_uses_fallback(tmp_path):
    clock = FakeClock()
    calls, primary, fallback = _release_recorder()

    def failing_primary(unit_id: str, reason: str):
        calls.append(("primary", unit_id, reason))
        raise RuntimeError("primary hook failed")

    runner = _runner(tmp_path, clock=clock, release_primary=failing_primary,
                     release_fallback=fallback, deadman_poll_interval_s=0.01)
    runner.admit(**_admit_kwargs())
    clock.advance(6.0)
    deadline = time.monotonic() + 3.0
    while time.monotonic() < deadline and not runner.budget.deadman.released:
        time.sleep(0.01)
    assert runner.budget.deadman.released is True
    assert [c[0] for c in calls] == ["primary", "fallback"]
    assert "used_fallback_release" in runner.budget.deadman.result["errors"]
    runner.settle(status="interrupted", actual_card_seconds=6.0)


def test_undercount_leads_to_stop_and_withheld_outcome(tmp_path):
    clock = FakeClock()
    calls, primary, fallback = _release_recorder()
    stop_calls = []

    def stop_hook(unit_id: str, reason: str):
        stop_calls.append((unit_id, reason))
        return {"stopped": True}

    runner = _runner(tmp_path, clock=clock, release_primary=primary,
                     release_fallback=fallback, stop_hook=stop_hook,
                     deadman_poll_interval_s=0.01)
    runner.admit(**_admit_kwargs())
    # Held one card for 90 s at the telemetry timestamp, but the counter says 10.
    result = runner.heartbeat(now=1100.0, observed_card_seconds=10.0,
                              last_telemetry_at=1090.0)
    assert result["action"] == "budget_stop"
    assert result["reason"] == "invalid_or_untrusted_telemetry"
    assert runner.budget.state["stopped"] is True
    assert runner.budget.state["stop_reason"] == "budget_stop_invalid_or_untrusted_telemetry"
    active = runner.budget.state["active"]
    assert active["telemetry_undercount"] is True
    assert active["undercount_held_card_seconds_floor"] == 90.0
    assert stop_calls == [("digits_mlp__s11300001", "invalid_or_untrusted_telemetry")]
    record = runner.settle(status="complete", actual_card_seconds=100.0,
                           outcome={"must": "be withheld"})
    assert record["scientific_outcome_assigned"] is False
    assert record["outcome"] is None
    assert record["uncertain"] is True
    assert record["charged_card_seconds"] >= G.UNIT_DEADLINE_CARD_SECONDS + G.RELEASE_RESERVE_CARD_SECONDS
    assert runner.budget.deadman.armed is False


def test_wrapper_storage_refusal_before_any_arm(tmp_path):
    wrapper_mod = _load_tool("b4f_job_wrapper")
    arms = []
    calls, primary, fallback = _release_recorder()
    config = {
        "unit_id": "digits_mlp__s11300001",
        "attempt_id": "digits_mlp__s11300001__a01",
        "host": "c03-001-175.gridka.de",
        "card": "GPU-test-0001",
        "attempt_root": str(tmp_path / "attempt"),
        "launch_root": str(tmp_path),
        "heartbeat_path": str(tmp_path / "attempt" / "heartbeat.json"),
        "budget_state_path": str(tmp_path / "budget.json"),
        "storage_state_path": str(tmp_path / "storage.json"),
        "roster_row": {"campaign_id": "digits_mlp__s11300001",
                       "arm_order": ["K", "P", "L", "X"]},
        # Base check passes (>=13.76 GB / 1.69M entries), but with 10 GiB retained
        # the pre-attempt check needs ~15 GiB and refuses.
        "host_free_bytes": {"c03-001-175.gridka.de": 14 * G.GIB},
        "host_free_entries": {"c03-001-175.gridka.de": 1_800_000},
        "retained_bytes": 10 * G.GIB,
        "retained_entries": 0,
    }
    wrapper = wrapper_mod.B4FJobWrapper(
        config, release_primary=primary, release_fallback=fallback,
        arm_executor=lambda **kw: arms.append(kw), heartbeat_interval_s=0.01)
    with pytest.raises(G.B4FStorageStop):
        wrapper.run()
    runner = wrapper.runner
    assert runner is not None
    assert runner.storage.state["stopped"] is True
    assert runner.storage.state["stop_reason"] == "storage_stop_pre_attempt_space"
    assert runner.budget.state["active"] is None
    assert runner.budget.state["spent_card_seconds"] == 0.0
    assert runner.budget.deadman is None
    assert arms == []
    assert not (tmp_path / "attempt").exists()
    assert not (tmp_path / "attempt" / "heartbeat.json").exists()


def test_wrapper_heartbeat_arms_and_complete_settlement(tmp_path):
    wrapper_mod = _load_tool("b4f_job_wrapper")
    arms = []
    audits = []
    calls, primary, fallback = _release_recorder()
    clock = FakeClock()
    config = {
        "unit_id": "digits_mlp__s11300001",
        "attempt_id": "digits_mlp__s11300001__a01",
        "host": "c03-001-175.gridka.de",
        "card": "GPU-test-0001",
        "attempt_root": str(tmp_path / "attempt"),
        "launch_root": str(tmp_path),
        "heartbeat_path": str(tmp_path / "attempt" / "heartbeat.json"),
        "budget_state_path": str(tmp_path / "budget.json"),
        "storage_state_path": str(tmp_path / "storage.json"),
        "job_key": "pbc-20261219-4f-s11300001-a01",
        "job_id": "760500.0",
        "roster_row": {"campaign_id": "digits_mlp__s11300001",
                       "arm_order": ["P", "K", "X", "L"]},
        "host_free_bytes": {"c03-001-175.gridka.de": 20 * G.GIB},
        "host_free_entries": {"c03-001-175.gridka.de": 2_000_000},
    }
    wrapper = wrapper_mod.B4FJobWrapper(
        config, release_primary=primary, release_fallback=fallback, clock=clock,
        arm_executor=lambda **kw: arms.append(kw),
        audit_executor=lambda **kw: audits.append(kw),
        heartbeat_interval_s=0.02)
    terminal = wrapper.run()
    assert terminal["status"] == "complete"
    assert [a["arm"] for a in arms] == ["P", "K", "X", "L"]
    assert [a["campaign_id"] for a in arms] == [
        "b4f:P:digits_mlp__s11300001", "b4f:K:digits_mlp__s11300001",
        "b4f:X:digits_mlp__s11300001", "b4f:L:digits_mlp__s11300001"]
    assert len(audits) == 1 and audits[0]["unit_id"] == "digits_mlp__s11300001"
    assert wrapper.heartbeats_written >= 1
    heartbeat = json.loads((tmp_path / "attempt" / "heartbeat.json").read_text())
    assert heartbeat["schema"] == "b4f_job_heartbeat/v1"
    assert heartbeat["unit_id"] == "digits_mlp__s11300001"
    assert heartbeat["job_id"] == "760500.0"
    assert (tmp_path / "attempt" / "terminal.json").is_file()
    assert (tmp_path / "attempt" / "wrapper.json").is_file()
    assert wrapper.runner.budget.deadman.armed is False
    assert terminal["scientific_outcome_assigned"] is False


def test_submit_deadman_releases_exact_job_on_stale_heartbeat(tmp_path):
    monitor_mod = _load_tool("b4f_submit_deadman")
    heartbeat = tmp_path / "heartbeat.json"
    heartbeat.write_text(json.dumps({
        "schema": "b4f_job_heartbeat/v1", "unit_id": "digits_mlp__s11300001",
        "job_id": "760500.0", "seq": 3, "utc": "2026-12-19T06:00:00Z"}) + "\n")
    releases = []
    monitor = monitor_mod.B4FSubmitDeadmanMonitor(
        heartbeat_path=heartbeat, job_id="760500.0",
        unit_id="digits_mlp__s11300001",
        release=lambda job_id, unit_id, reason: (releases.append((job_id, unit_id, reason)) or
                                                 {"released": True}),
        clock=lambda: 1797660000.0)  # 2026-12-19T06:00:00Z exactly
    result = monitor.evaluate_once()
    assert result["action"] == "ok" and result["age_s"] == 0.0
    assert releases == []
    monitor.clock = lambda: 1797660000.0 + 6.0
    stale = monitor.evaluate_once()
    assert stale["action"] == "release_requested"
    assert releases == [("760500.0", "digits_mlp__s11300001", "stale_heartbeat_deadman")]
    assert stale["release_bound_s"] == 55.0
