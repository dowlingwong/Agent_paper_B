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

import hashlib
import importlib.util
import json
import time
from pathlib import Path

import pytest

from r1.c3 import b4f_consumers as CS
from r1.c3 import b4f_contracts as C
from r1.c3 import b4f_guards as G
from r1.c3 import b4f_runner as R
from r1.c3 import d3c_audit_isolation as AI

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
            budget_state_path=None, storage_state_path=None, arm_executor=None,
            audit_state_path=None, roster_row=None, weight_gate_state_path=None,
            weight_gate_inputs=None, executor_config=None):
    return R.B4FUnitRunner(
        unit_id="digits_mlp__s11300001",
        attempt_id="digits_mlp__s11300001__a01",
        host="c03-001-175.gridka.de",
        card="GPU-test-0001",
        attempt_root=tmp_path / "attempt",
        launch_root=tmp_path,
        roster_row=roster_row or {"campaign_id": "digits_mlp__s11300001",
                                  "order": 1,
                                  "arm_order": ["P", "K", "X", "L"],
                                  "audit_seeds": list(range(11400001, 11400011))},
        budget_state_path=budget_state_path,
        storage_state_path=storage_state_path,
        audit_state_path=audit_state_path,
        weight_gate_state_path=weight_gate_state_path,
        weight_gate_inputs=weight_gate_inputs,
        release_primary=release_primary,
        release_fallback=release_fallback,
        stop_hook=stop_hook,
        clock=clock or FakeClock(),
        deadman_poll_interval_s=deadman_poll_interval_s,
        arm_executor=arm_executor,
        executor_config=(executor_config if executor_config is not None else _executor_config()),
    )


def _executor_config():
    return {
        "schema": "paperb_b4f_executor_config/v1",
        "proposer_manifest": {"proposer": {}},
        "audit_environment_probe": lambda: {"ok": True},
    }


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
    assert G.SCHEDULER_JOB_LIMIT_S == 3599.0
    assert G.PERIODIC_EXPR_INTERVAL_S == 60.0 and G.REMOVAL_LATENCY_S == 0.804
    assert G.CHARGE_BOUND_CARD_SECONDS == 3660.0
    assert G.WORST_CASE_SCHEDULER_OCCUPANCY_S == pytest.approx(3659.804)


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
        "executor_config": _executor_config(),
        "unit_id": "digits_mlp__s11300001",
        "attempt_id": "digits_mlp__s11300001__a01",
        "host": "c03-001-175.gridka.de",
        "card": "GPU-test-0001",
        "attempt_root": str(tmp_path / "attempt"),
        "launch_root": str(tmp_path),
        "heartbeat_path": str(tmp_path / "attempt" / "heartbeat.json"),
        "refit_state_path": str(tmp_path / "refit.json"),
        "audit_state_path": str(tmp_path / "audit.json"),
        "weight_gate_state_path": str(tmp_path / "weight_gate.json"),
        "budget_state_path": str(tmp_path / "budget.json"),
        "storage_state_path": str(tmp_path / "storage.json"),
        "roster_row": {"campaign_id": "digits_mlp__s11300001",
                       "arm_order": ["K", "P", "L", "X"]},
        # Base check passes (>=13.76 GB / 1.69M entries), but with 10 GiB retained
        # the pre-attempt check needs ~15 GiB and refuses.
        "host_free_bytes": {"c03-001-175.gridka.de": 14 * G.GIB},
        "host_free_entries": {"c03-001-175.gridka.de": 1_800_000},
        "copy_host": "c03-001-175.gridka.de",
        "copy_free_bytes": 20 * G.GIB,
        "copy_free_entries": 2_000_000,
        "retained_bytes": 10 * G.GIB,
        "retained_entries": 0,
    }
    wrapper = wrapper_mod.B4FJobWrapper(
        config, release_primary=primary, release_fallback=fallback,
        arm_executor=lambda **kw: arms.append(kw),
        audit_executor=lambda **kw: None, heartbeat_interval_s=0.01)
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
        "executor_config": _executor_config(),
        "unit_id": "digits_mlp__s11300001",
        "attempt_id": "digits_mlp__s11300001__a01",
        "host": "c03-001-175.gridka.de",
        "card": "GPU-test-0001",
        "attempt_root": str(tmp_path / "attempt"),
        "launch_root": str(tmp_path),
        "heartbeat_path": str(tmp_path / "attempt" / "heartbeat.json"),
        "refit_state_path": str(tmp_path / "refit.json"),
        "audit_state_path": str(tmp_path / "audit.json"),
        "weight_gate_state_path": str(tmp_path / "weight_gate.json"),
        "budget_state_path": str(tmp_path / "budget.json"),
        "storage_state_path": str(tmp_path / "storage.json"),
        "job_key": "pbc-20261219-4f-s11300001-a01",
        "job_id": "760500.0",
        "roster_row": {"campaign_id": "digits_mlp__s11300001",
                       "order": 1,
                       "arm_order": ["P", "K", "X", "L"],
                       "audit_seeds": list(range(11400001, 11400011))},
        "host_free_bytes": {"c03-001-175.gridka.de": 20 * G.GIB},
        "host_free_entries": {"c03-001-175.gridka.de": 2_000_000},
        "copy_host": "c03-001-175.gridka.de",
        "copy_free_bytes": 20 * G.GIB,
        "copy_free_entries": 2_000_000,
        "retained_bytes": 0,
        "retained_entries": 0,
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
    assert wrapper.runner.consumers is not None
    for name in ("search", "cache", "ledger", "audits", "refits"):
        assert (tmp_path / "attempt" / name).is_dir()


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


def _consumer_boundary(tmp_path: Path, *, baseline_sha: str | None = None):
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
    foreign = tmp_path / "foreign"
    foreign.mkdir()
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
    return boundary, unit_root, inputs, prior, sealed, shared_cache, foreign


def test_consumer_search_isolation_receipt(tmp_path):
    boundary, unit_root, inputs, prior, sealed, shared_cache, foreign = _consumer_boundary(tmp_path)
    boundary.prepare_roots()
    cid = boundary.campaign_id("K")
    allowed = boundary.search_write(cid, unit_root / "search" / "out.jsonl")
    assert allowed.is_relative_to(unit_root.resolve())
    assert boundary.search_read(cid, unit_root / "search" / "out.jsonl") == allowed
    assert boundary.search_read(cid, inputs / "cleared.json") == (inputs / "cleared.json").resolve()
    for path in (prior / "search" / "old.jsonl", foreign / "search" / "other.jsonl",
                 sealed / "labels.json", unit_root / "sealed" / "x.json"):
        with pytest.raises(AI.AuditIsolationError):
            boundary.search_read(cid, path)
        with pytest.raises(AI.AuditIsolationError):
            boundary.search_write(cid, path)


def test_consumer_cache_isolation_receipt(tmp_path):
    boundary, unit_root, inputs, prior, sealed, shared_cache, foreign = _consumer_boundary(tmp_path)
    boundary.prepare_roots()
    cid = boundary.campaign_id("P")
    allowed = boundary.cache_write(cid, unit_root / "cache" / "entry.bin")
    assert allowed.is_relative_to(unit_root.resolve())
    assert boundary.cache_read(cid, unit_root / "cache" / "entry.bin") == allowed
    for path in (shared_cache / "entry.bin", prior / "cache" / "old.bin",
                 foreign / "cache" / "other.bin", sealed / "cache.bin"):
        with pytest.raises(AI.AuditIsolationError):
            boundary.cache_read(cid, path)
        with pytest.raises(AI.AuditIsolationError):
            boundary.cache_write(cid, path)


def test_consumer_history_isolation_receipt(tmp_path):
    boundary, unit_root, inputs, prior, sealed, shared_cache, foreign = _consumer_boundary(tmp_path)
    boundary.prepare_roots()
    cid = boundary.campaign_id("K")
    ok_entries = [{"trial": 1, "action": "keep", "unit_id": "digits_mlp__s11300001",
                   "campaign_id": cid, "attempt_id": "digits_mlp__s11300001__a01",
                   "final_outcome": {"kind": "ok", "value": 0.5}}]
    out = boundary.history_validate(cid, ok_entries)
    assert len(out) == 1 and out[0]["campaign_id"] == cid
    bad_entries = [
        [{"unit_id": "other_unit"}],
        [{"campaign_id": "b4f:P:digits_mlp__s11300001"}],
        [{"attempt_id": "digits_mlp__s11300001__a02"}],
        [{"trial": 1, "outcome": 0.5}],
        [{"trial": 1, "nested": {"audit_value": 0.5}}],
        [{"trial": 1, "final_outcome": {"audit_result": 0.5}}],
    ]
    for entries in bad_entries:
        with pytest.raises(AI.AuditIsolationError):
            boundary.history_validate(cid, entries)
    allowed = boundary.history_write(cid, unit_root / "ledger" / "ledger.jsonl")
    assert allowed.is_relative_to(unit_root.resolve())
    assert boundary.history_read(cid, unit_root / "ledger" / "ledger.jsonl") == allowed
    for path in (prior / "ledger" / "old.jsonl", foreign / "ledger" / "other.jsonl",
                 sealed / "ledger.jsonl"):
        with pytest.raises(AI.AuditIsolationError):
            boundary.history_read(cid, path)


def test_consumer_history_final_outcome_is_canonical_search_only(tmp_path):
    """Canonical shared guard: final_outcome is a pre-action search outcome only."""
    boundary, unit_root, inputs, prior, sealed, shared_cache, foreign = _consumer_boundary(tmp_path)
    boundary.prepare_roots()
    cid = boundary.campaign_id("K")
    base = {"unit_id": "digits_mlp__s11300001", "campaign_id": cid,
            "attempt_id": "digits_mlp__s11300001__a01"}
    ok = boundary.history_validate(cid, [
        {**base, "final_outcome": {"kind": "ok", "value": 0.5}},
        {**base, "final_outcome": {"kind": "divergent"}},
        {**base, "final_outcome": {"kind": "infrastructure_failure"}},
    ])
    assert len(ok) == 3
    bad_outcomes = [
        {"kind": "ok", "value": 0.5, "audit_seed": 1},
        {"kind": "ok", "value": 0.5, "terminal_audit": {"score": 0.5}},
        {"kind": "ok", "value": {"audit_score": 0.5}},
        {"kind": "ok", "value": [0.5, 0.6]},
        {"kind": "ok", "value": 0.5, "nested": {"audit_value": 0.5}},
        {"kind": "ok", "value": float("nan")},
        {"kind": "ok", "value": float("inf")},
        {"kind": "unknown"},
        {"keep": True},
        "ok",
    ]
    for outcome in bad_outcomes:
        with pytest.raises(AI.AuditIsolationError):
            boundary.history_validate(cid, [{**base, "final_outcome": outcome}])
    for entry in ({**base, "audit_value": 0.5}, {**base, "outcome": 0.5}):
        with pytest.raises(AI.AuditIsolationError):
            boundary.history_validate(cid, [entry])


def test_consumer_audit_refit_and_baseline_isolation_receipt(tmp_path):
    baseline_identity = C.build_shared_baseline_identity({
        "campaign_id": "digits_mlp__s11300001",
        "audit_seeds": [11, 12, 13, 14, 15, 16, 17, 18, 19, 20],
    })
    boundary, unit_root, inputs, prior, sealed, shared_cache, foreign = _consumer_boundary(
        tmp_path, baseline_sha=baseline_identity["sha256"])
    boundary.prepare_roots()
    cid = boundary.campaign_id("L")
    assert boundary.audit_write(cid, unit_root / "audits" / "audit.json").is_relative_to(unit_root.resolve())
    assert boundary.refit_write(cid, unit_root / "refits" / "refit.json").is_relative_to(unit_root.resolve())
    assert boundary.audit_read_search(cid, unit_root / "search" / "out.jsonl").is_relative_to(unit_root.resolve())
    assert boundary.refit_read_input(cid, inputs / "fold.json") == (inputs / "fold.json").resolve()
    for fn in (boundary.audit_write, boundary.refit_write, boundary.audit_read_search,
               boundary.refit_read_input):
        for path in (prior / "search" / "old.jsonl", foreign / "search" / "other.jsonl",
                     sealed / "labels.json"):
            with pytest.raises(AI.AuditIsolationError):
                fn(cid, path)
    # Only same unit/campaign/attempt and identical tree may reuse an audit.
    assert boundary.audit_reuse_allowed(
        cid, source_unit_id="digits_mlp__s11300001",
        source_attempt_id="digits_mlp__s11300001__a01",
        source_campaign_id=cid, same_tree=True) is True
    for kwargs in (
        {"source_attempt_id": "digits_mlp__s11300001__a02", "source_campaign_id": cid, "same_tree": True},
        {"source_attempt_id": "digits_mlp__s11300001__a01", "source_campaign_id": boundary.campaign_id("K"), "same_tree": True},
        {"source_attempt_id": "digits_mlp__s11300001__a01", "source_campaign_id": cid, "same_tree": False},
    ):
        with pytest.raises(AI.AuditIsolationError):
            boundary.audit_reuse_allowed(cid, source_unit_id="digits_mlp__s11300001", **kwargs)
    joined = boundary.scoring_join_baseline(baseline_identity)
    assert joined.join_identity()["joined_at"] == "scoring_only"
    bad = dict(baseline_identity, sha256="0" * 64)
    with pytest.raises(CS.B4FConsumerError):
        boundary.scoring_join_baseline(bad)
    missing_identity = CS.B4FConsumerBoundary(
        admission_unit_id="digits_mlp__s11300001",
        attempt_id="digits_mlp__s11300001__a01", unit_root=unit_root,
        policy=AI.PathPolicy(permitted_read_roots=[inputs, unit_root],
                             permitted_write_roots=[unit_root]))
    with pytest.raises(CS.B4FConsumerError):
        missing_identity.scoring_join_baseline(baseline_identity)


def test_guards_enforce_refit_and_audit_and_campaign_limits(tmp_path):
    recipe, inputs = "a" * 64, "b" * 64
    refit = G.B4FRefitGuard(tmp_path / "refit.json")
    refit.admit("K", 100.0, projected_gpu_h=0.2,
                recipe_sha256=recipe, inputs_sha256=inputs)
    with pytest.raises(G.B4FBudgetStop):
        refit.admit("K", 101.0, projected_gpu_h=0.2,
                    recipe_sha256=recipe, inputs_sha256=inputs)
    r1 = refit.settle("K", actual_gpu_h=1.2)
    assert r1["remaining_gpu_h"] == pytest.approx(0.8)
    refit.admit("P", 102.0, projected_gpu_h=0.5,
                recipe_sha256=recipe, inputs_sha256=inputs)
    r2 = refit.settle("P", actual_gpu_h=1.5)
    assert r2["overrun_clamped"] is True and refit.state["stopped"] is True
    assert refit.state["charged_gpu_h"] == pytest.approx(2.0)
    assert refit.state["actual_gpu_h"] == pytest.approx(2.7)
    with pytest.raises(G.B4FBudgetStop):
        refit.admit("K", 103.0, recipe_sha256=recipe, inputs_sha256=inputs)
    fresh_refit = G.B4FRefitGuard()
    with pytest.raises(G.B4FBudgetStop):
        fresh_refit.admit("K", 1.0, projected_gpu_h=2.1,
                          recipe_sha256=recipe, inputs_sha256=inputs)

    audit = G.B4FAuditGuard(tmp_path / "audit.json")
    audit.admit_unit("digits_mlp__s11300001__a01", 100.0, seeds=list(range(11400001, 11400011)))
    for _ in range(50):
        audit.charge_fit("digits_mlp__s11300001__a01", cpu_seconds=1.0)
    with pytest.raises(G.B4FBudgetStop):
        audit.charge_fit("digits_mlp__s11300001__a01", cpu_seconds=1.0)
    assert audit.state["fits_used"] == 50
    audit.settle_unit("digits_mlp__s11300001__a01")
    # First-attempt unit is single-use (only the separate R1-BC-CPU-ADMISSION-RETRY allowance can reopen).
    with pytest.raises(G.B4FBudgetStop):
        audit.admit_unit("digits_mlp__s11300001__a01", 101.0, seeds=list(range(11400001, 11400011)))
    audit2 = G.B4FAuditGuard(tmp_path / "audit2.json")
    audit2.state["charged_cpu_h"] = 47.9
    with pytest.raises(G.B4FBudgetStop):
        audit2.admit_unit("digits_mlp__s11300001__a01", 100.0, seeds=list(range(11400001, 11400011)))
    assert audit2.state["stopped"] is True
    audit3 = G.B4FAuditGuard(tmp_path / "audit3.json")
    audit3.admit_unit("u", 100.0, seeds=list(range(11400001, 11400011)))
    with pytest.raises(G.B4FBudgetStop):
        audit3.charge_fit("u", cpu_seconds=G.AUDIT_FIT_CEILING_S + 0.01)
    assert audit3.state["stop_reason"] == "audit_stop_fit_ceiling"

    limits = G.B4FCampaignLimits("b4f:K:digits_mlp__s11300001")
    for _ in range(80):
        limits.manager_call()
    with pytest.raises(G.B4FBudgetStop):
        limits.manager_call()
    for _ in range(80):
        limits.sidecar_forecast()
    with pytest.raises(G.B4FBudgetStop):
        limits.sidecar_forecast()
    for _ in range(20):
        limits.worker_run()
    with pytest.raises(G.B4FBudgetStop):
        limits.worker_run()
    for _ in range(50):
        limits.audit_fit()
    with pytest.raises(G.B4FBudgetStop):
        limits.audit_fit()


def test_submit_deadman_reads_log_heartbeat_and_start_deadline(tmp_path):
    monitor_mod = _load_tool("b4f_submit_deadman")
    log = tmp_path / "job.log"
    payload = {
        "schema": "b4f_job_heartbeat/v1", "unit_id": "digits_mlp__s11300001",
        "job_id": "760500.0", "seq": 2, "utc": "2026-12-19T06:00:00Z"}
    log.write_text("noise\n" + json.dumps({"b4f_heartbeat": payload}) + "\n")
    releases = []
    monitor = monitor_mod.B4FSubmitDeadmanMonitor(
        heartbeat_path=tmp_path / "missing.json", heartbeat_log_path=log,
        job_id="760500.0", unit_id="digits_mlp__s11300001",
        release=lambda job_id, unit_id, reason: (releases.append(reason) or
                                                 {"released": True}),
        clock=lambda: 1797660001.0)
    ok = monitor.evaluate_once()
    assert ok["action"] == "ok" and ok["seq"] == 2 and releases == []
    # Without any heartbeat, a bound job start triggers release after detection.
    monitor2 = monitor_mod.B4FSubmitDeadmanMonitor(
        heartbeat_path=tmp_path / "missing.json",
        job_id="760500.0", unit_id="digits_mlp__s11300001",
        job_start_utc="2026-12-19T06:00:00Z",
        release=lambda job_id, unit_id, reason: (releases.append(reason) or
                                                 {"released": True}),
        clock=lambda: 1797660006.0)
    released = monitor2.evaluate_once()
    assert released["action"] == "release_requested"
    assert releases == ["no_heartbeat_after_start_deadline"]


def test_wrapper_rejects_release_timeout_beyond_bound(tmp_path):
    wrapper_mod = _load_tool("b4f_job_wrapper")
    config = {
        "executor_config": _executor_config(),
        "unit_id": "digits_mlp__s11300001",
        "attempt_id": "digits_mlp__s11300001__a01",
        "host": "c03-001-175.gridka.de",
        "card": "GPU-test-0001",
        "attempt_root": str(tmp_path / "attempt"),
        "launch_root": str(tmp_path),
        "heartbeat_path": str(tmp_path / "attempt" / "heartbeat.json"),
        "refit_state_path": str(tmp_path / "refit.json"),
        "audit_state_path": str(tmp_path / "audit.json"),
        "weight_gate_state_path": str(tmp_path / "weight_gate.json"),
        "job_id": "760500.0",
        "host_free_bytes": {"c03-001-175.gridka.de": 20 * G.GIB},
        "host_free_entries": {"c03-001-175.gridka.de": 2_000_000},
        "copy_host": "c03-001-175.gridka.de",
        "copy_free_bytes": 20 * G.GIB,
        "copy_free_entries": 2_000_000,
        "retained_bytes": 0,
        "retained_entries": 0,
        "roster_row": {"campaign_id": "digits_mlp__s11300001",
                       "arm_order": ["K", "P", "L", "X"]},
        "release": {"primary": {"kind": "command", "argv": ["true"], "timeout_s": 60.0},
                    "fallback": {"kind": "command", "argv": ["true"], "timeout_s": 5.0}},
    }
    with pytest.raises(wrapper_mod.B4FLaunchBindingError):
        wrapper_mod.B4FJobWrapper(config, arm_executor=lambda **kw: None)


def test_wrapper_requires_both_executors_bound(tmp_path):
    wrapper_mod = _load_tool("b4f_job_wrapper")
    config = {
        "executor_config": _executor_config(),
        "unit_id": "digits_mlp__s11300001",
        "attempt_id": "digits_mlp__s11300001__a01",
        "host": "c03-001-175.gridka.de",
        "card": "GPU-test-0001",
        "attempt_root": str(tmp_path / "attempt"),
        "launch_root": str(tmp_path),
        "heartbeat_path": str(tmp_path / "attempt" / "heartbeat.json"),
        "refit_state_path": str(tmp_path / "refit.json"),
        "audit_state_path": str(tmp_path / "audit.json"),
        "weight_gate_state_path": str(tmp_path / "weight_gate.json"),
        "host_free_bytes": {"c03-001-175.gridka.de": 20 * G.GIB},
        "host_free_entries": {"c03-001-175.gridka.de": 2_000_000},
        "release": {"primary": {"kind": "command", "argv": ["true"], "timeout_s": 5.0},
                    "fallback": {"kind": "command", "argv": ["true"], "timeout_s": 5.0}},
    }
    with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="arm_executor and audit_executor"):
        wrapper_mod.B4FJobWrapper(config)
    with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="arm_executor and audit_executor"):
        wrapper_mod.B4FJobWrapper(config, arm_executor=lambda **kw: None)
    with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="arm_executor and audit_executor"):
        wrapper_mod.B4FJobWrapper(config, audit_executor=lambda **kw: None)
    wrapper = wrapper_mod.B4FJobWrapper(
        config, arm_executor=lambda **kw: None, audit_executor=lambda **kw: None)
    assert callable(wrapper.arm_executor) and callable(wrapper.audit_executor)


def test_wrapper_requires_durable_state_paths(tmp_path):
    wrapper_mod = _load_tool("b4f_job_wrapper")
    base = {
        "unit_id": "digits_mlp__s11300001",
        "attempt_id": "digits_mlp__s11300001__a01",
        "host": "c03-001-175.gridka.de", "card": "GPU-test-0001",
        "attempt_root": str(tmp_path / "attempt"), "launch_root": str(tmp_path),
        "heartbeat_path": str(tmp_path / "heartbeat.json"),
        "executor_config": _executor_config(),
        "host_free_bytes": {"c03-001-175.gridka.de": 20 * G.GIB},
        "host_free_entries": {"c03-001-175.gridka.de": 2_000_000},
        "refit_state_path": str(tmp_path / "refit.json"),
        "audit_state_path": str(tmp_path / "audit.json"),
        "weight_gate_state_path": str(tmp_path / "gate.json"),
        "release": {"primary": {"kind": "command", "argv": ["true"], "timeout_s": 5.0},
                    "fallback": {"kind": "command", "argv": ["true"], "timeout_s": 5.0}},
    }
    for key in ("refit_state_path", "audit_state_path", "weight_gate_state_path"):
        missing = dict(base)
        missing.pop(key)
        with pytest.raises(wrapper_mod.B4FLaunchBindingError, match=key):
            wrapper_mod.B4FJobWrapper(
                missing, arm_executor=lambda **kw: None, audit_executor=lambda **kw: None)


def test_runner_refuses_audit_when_start_guard_consumed(tmp_path):
    audit_path = tmp_path / "audit.json"
    audit = G.B4FAuditGuard(audit_path)
    audit.admit_unit("digits_mlp__s11300001__a01", 100.0, seeds=list(range(11400001, 11400011)))
    for _ in range(G.AUDIT_FITS_PER_START):
        audit.charge_fit("digits_mlp__s11300001__a01", cpu_seconds=1.0)
    audit.settle_unit("digits_mlp__s11300001__a01")
    calls, primary, fallback = _release_recorder()
    audits = []
    runner = _runner(
        tmp_path, release_primary=primary, release_fallback=fallback,
        audit_state_path=audit_path, arm_executor=lambda **kw: None)
    runner.audit_executor = lambda **kw: audits.append(kw)
    runner.admit(**_admit_kwargs())
    with pytest.raises(R.B4FRunnerError):
        runner.execute()
    assert audits == []
    assert runner.budget.state["active"] is None
    assert runner.budget.state["stopped"] is True


def test_storage_copy_refusal(tmp_path):
    wrapper_mod = _load_tool("b4f_job_wrapper")
    calls, primary, fallback = _release_recorder()
    config = {
        "executor_config": _executor_config(),
        "unit_id": "digits_mlp__s11300001",
        "attempt_id": "digits_mlp__s11300001__a01",
        "host": "c03-001-175.gridka.de",
        "card": "GPU-test-0001",
        "attempt_root": str(tmp_path / "attempt"),
        "launch_root": str(tmp_path),
        "heartbeat_path": str(tmp_path / "attempt" / "heartbeat.json"),
        "refit_state_path": str(tmp_path / "refit.json"),
        "audit_state_path": str(tmp_path / "audit.json"),
        "weight_gate_state_path": str(tmp_path / "weight_gate.json"),
        "host_free_bytes": {"c03-001-175.gridka.de": 20 * G.GIB,
                            "copy-submit-host": 20 * G.GIB},
        "host_free_entries": {"c03-001-175.gridka.de": 2_000_000,
                              "copy-submit-host": 2_000_000},
        # Primary host is sufficient; the copy volume is below the pre-attempt requirement.
        "copy_host": "copy-submit-host",
        "copy_free_bytes": 5 * G.GIB,
        "copy_free_entries": 2_000_000,
        "retained_bytes": 0,
        "retained_entries": 0,
    }
    wrapper = wrapper_mod.B4FJobWrapper(
        config, release_primary=primary, release_fallback=fallback,
        arm_executor=lambda **kw: None, audit_executor=lambda **kw: None,
        heartbeat_interval_s=0.02)
    with pytest.raises(G.B4FStorageStop):
        wrapper.run()
    runner = wrapper.runner
    assert runner is not None and runner.storage.state["stopped"] is True
    assert runner.storage.state["events"][-1]["copy_allow"] is False
    assert runner.budget.state["active"] is None
    assert not (tmp_path / "attempt").exists()


def test_cross_arm_p_first_write_and_read_refused(tmp_path):
    boundary, unit_root, *_ = _consumer_boundary(tmp_path)
    boundary.prepare_roots()
    p_cid = boundary.campaign_id("P")
    k_cid = boundary.campaign_id("K")
    k_dir = unit_root / "search" / "K"
    k_file = k_dir / "out.jsonl"
    with pytest.raises((AI.AuditIsolationError, CS.B4FConsumerError)):
        boundary.search_write(p_cid, k_dir / "intruder.jsonl")
    with pytest.raises((AI.AuditIsolationError, CS.B4FConsumerError)):
        boundary.search_read(p_cid, k_file)
    assert not (k_dir / "intruder.jsonl").exists()
    assert not k_dir.exists()
    allowed = boundary.search_write(k_cid, k_file)
    assert allowed.is_relative_to(unit_root.resolve())
    for intruder in (unit_root / "search" / "b4f:K" / "x.jsonl",
                     unit_root / "search" / k_cid / "x.jsonl"):
        with pytest.raises((AI.AuditIsolationError, CS.B4FConsumerError)):
            boundary.search_write(p_cid, intruder)
    # Addendum 30 item 4: §4F also refuses charged-only entries and requires
    # uncapped actual spend, as D.3c does.
    guard = G.B4FBudgetGuard()
    rec = guard.reconcile_ledger([{
        "attempt_id": "digits_mlp__s11300001__a01", "status": "complete",
        "charged_gpu_h": 1.0}])
    assert rec["reconciled"] is False
    assert G.ALLOW_CHARGED_FALLBACK is False


def test_poll_interval_over_bound_rejected(tmp_path):
    with pytest.raises(ValueError):
        G.B4FBudgetGuard(deadman_poll_interval_s=G.MAX_POLL_INTERVAL_S + 0.1)
    with pytest.raises(ValueError):
        G.B4FBudgetGuard(deadman_poll_interval_s=float("nan"))
    wrapper_mod = _load_tool("b4f_job_wrapper")
    config = {
        "executor_config": _executor_config(),
        "unit_id": "digits_mlp__s11300001",
        "attempt_id": "digits_mlp__s11300001__a01",
        "host": "c03-001-175.gridka.de",
        "card": "GPU-test-0001",
        "attempt_root": str(tmp_path / "attempt"),
        "launch_root": str(tmp_path),
        "heartbeat_path": str(tmp_path / "attempt" / "heartbeat.json"),
        "refit_state_path": str(tmp_path / "refit.json"),
        "audit_state_path": str(tmp_path / "audit.json"),
        "weight_gate_state_path": str(tmp_path / "weight_gate.json"),
        "host_free_bytes": {"c03-001-175.gridka.de": 20 * G.GIB},
        "host_free_entries": {"c03-001-175.gridka.de": 2_000_000},
        "copy_host": "copy-submit-host",
        "copy_free_bytes": 20 * G.GIB,
        "copy_free_entries": 2_000_000,
        "retained_bytes": 0,
        "retained_entries": 0,
        "deadman_poll_interval_s": G.MAX_POLL_INTERVAL_S + 0.1,
    }
    with pytest.raises(wrapper_mod.B4FLaunchBindingError):
        wrapper_mod.B4FJobWrapper(
            config, release_primary=lambda u, r: {"released": True},
            release_fallback=lambda u, r: {"released": True},
            arm_executor=lambda **kw: None, audit_executor=lambda **kw: None)


def test_accounting_missing_capped_actual_and_single_use_reconciliation(tmp_path):
    calls, primary, fallback = _release_recorder()
    guard = G.B4FBudgetGuard(
        tmp_path / "budget.json", deadman_primary_release=primary,
        deadman_fallback_release=fallback, require_reconciled_ledger=True)
    missing = guard.reconcile_ledger([{
        "attempt_id": "digits_mlp__s11300001__a01", "status": "complete",
        "charged_card_seconds": 3600.0}])
    assert missing["reconciled"] is False
    capped = guard.reconcile_ledger([{
        "attempt_id": "digits_mlp__s11300001__a01", "status": "complete",
        "actual_card_seconds": 3600.0, "actual_capped": True}])
    assert capped["reconciled"] is False
    nested_capped = guard.reconcile_ledger([{
        "attempt_id": "digits_mlp__s11300001__a01", "status": "complete",
        "actual_card_seconds": 3600.0,
        "actual_spend": {"capped": True, "value": 3600.0}}])
    assert nested_capped["reconciled"] is False
    good = guard.reconcile_ledger([{
        "attempt_id": "digits_mlp__s11300001__a01", "status": "complete",
        "actual_gpu_h": 1.0, "actual_card_seconds": 3600.0}])
    assert good["reconciled"] is True and guard.accounting_spend_gpu_h == pytest.approx(1.0)
    guard.state["stopped"] = False
    active = guard.admit("digits_mlp__s11300001__a02", ["GPU-test-0001"], 1000.0)
    assert active["unit_id"] == "digits_mlp__s11300001__a02"
    # One reconciliation is consumed by one admission.
    assert guard._reconciled_this_process is False
    assert guard.can_admit()["admit"] is False
    assert guard.can_admit()["reason"] == "ledger_unreconciled_or_ambiguous"
    guard.settle("digits_mlp__s11300001__a02", actual_card_seconds=1.0)


def test_restart_reload_needs_fresh_reconciliation_and_Q_counts(tmp_path):
    state_path = tmp_path / "budget.json"
    calls, primary, fallback = _release_recorder()
    guard = G.B4FBudgetGuard(
        state_path, deadman_primary_release=primary,
        deadman_fallback_release=fallback, require_reconciled_ledger=True)
    rec = guard.reconcile_ledger([{
        "attempt_id": "digits_mlp__s11300001__a01", "status": "complete",
        "actual_gpu_h": 1.0}])
    assert rec["reconciled"] is True
    assert guard.can_admit()["admit"] is True
    # Reload in a new process: the persisted reconciled flag is stale.
    reloaded = G.B4FBudgetGuard(
        state_path, deadman_primary_release=primary,
        deadman_fallback_release=fallback, require_reconciled_ledger=True)
    assert reloaded.state["ledger_reconciled"] is False
    assert reloaded.can_admit()["reason"] == "ledger_unreconciled_or_ambiguous"
    assert reloaded.reconcile_ledger([{
        "attempt_id": "digits_mlp__s11300001__a01", "status": "complete",
        "actual_gpu_h": 1.0}])["reconciled"] is True
    assert reloaded.can_admit()["admit"] is True
    # Outstanding reservations Q count before admission: B = 260 - S - Q.
    reloaded.reconcile_ledger([{
        "attempt_id": "digits_mlp__s11300001__a01", "status": "complete",
        "actual_gpu_h": 257.0}])
    reloaded.state["outstanding_reserved_gpu_h"] = 1.0
    refused = reloaded.can_admit()
    assert refused["admit"] is False
    assert refused["reason"] == "insufficient_balance_for_U_max_R_H"
    assert refused["Q_gpu_h"] == 1.0
    assert refused["balance_gpu_h"] == pytest.approx(2.0)
    reloaded.state["outstanding_reserved_gpu_h"] = 0.9
    assert reloaded.can_admit()["admit"] is True


def test_hard_scheduler_limit_and_unconfirmed_release_charge_bound(tmp_path):
    assert G.SCHEDULER_HARD_LIMIT_S == G.UNIT_DEADLINE_CARD_SECONDS + G.RELEASE_RESERVE_CARD_SECONDS
    assert G.SCHEDULER_HARD_LIMIT_S == 3660.0
    assert G.SCHEDULER_JOB_LIMIT_S == 3599.0
    assert G.CHARGE_BOUND_CARD_SECONDS == min(3660.0, G.SCHEDULER_HARD_LIMIT_S) == 3660.0
    assert G.WORST_CASE_SCHEDULER_OCCUPANCY_S == pytest.approx(3659.804)
    assert G.WORST_CASE_SCHEDULER_OCCUPANCY_S <= G.CHARGE_BOUND_CARD_SECONDS
    # The in-job U_max watchdog still fires before the scheduler expression when live.
    assert G.SCHEDULER_JOB_LIMIT_S < G.UNIT_DEADLINE_CARD_SECONDS < (
        G.SCHEDULER_JOB_LIMIT_S + G.PERIODIC_EXPR_INTERVAL_S)
    wrapper_mod = _load_tool("b4f_job_wrapper")
    # The scheduler side action limit is 3,599 s and cannot be widened.
    base_config = {
        "executor_config": _executor_config(),
        "unit_id": "digits_mlp__s11300001",
        "attempt_id": "digits_mlp__s11300001__a01",
        "host": "c03-001-175.gridka.de", "card": "GPU-test-0001",
        "attempt_root": str(tmp_path / "attempt"), "launch_root": str(tmp_path),
        "heartbeat_path": str(tmp_path / "heartbeat.json"),
        "refit_state_path": str(tmp_path / "refit.json"),
        "audit_state_path": str(tmp_path / "audit.json"),
        "weight_gate_state_path": str(tmp_path / "weight_gate.json"),
        "host_free_bytes": {"c03-001-175.gridka.de": 20 * G.GIB},
        "host_free_entries": {"c03-001-175.gridka.de": 2_000_000},
        "copy_host": "c03-001-175.gridka.de",
        "copy_free_bytes": 20 * G.GIB, "copy_free_entries": 2_000_000,
        "retained_bytes": 0, "retained_entries": 0,
        "allowed_job_duration_s": G.SCHEDULER_JOB_LIMIT_S + 1.0,
    }
    with pytest.raises(wrapper_mod.B4FLaunchBindingError):
        wrapper_mod.B4FJobWrapper(
            base_config, release_primary=lambda u, r: {"released": True},
            release_fallback=lambda u, r: {"released": True},
            arm_executor=lambda **kw: None, audit_executor=lambda **kw: None)
    # Default allowed_job_duration_s is the 3,599 s scheduler limit.
    ok_config = {k: v for k, v in base_config.items() if k != "allowed_job_duration_s"}
    wrapped = wrapper_mod.B4FJobWrapper(
        ok_config, release_primary=lambda u, r: {"released": True},
        release_fallback=lambda u, r: {"released": True},
        arm_executor=lambda **kw: None, audit_executor=lambda **kw: None)
    assert wrapped.allowed_job_duration_s == G.SCHEDULER_JOB_LIMIT_S
    # Until a release is confirmed the ledger charges the hard bound, not the
    # last poll: min(U_max + 60 s, scheduler limit), independent of callbacks.
    calls, primary, fallback = _release_recorder()
    def stalled(unit_id, reason):
        calls.append(("stalled", unit_id, reason))
        return {"released": False, "stalled": True}
    runner = _runner(tmp_path, release_primary=stalled, release_fallback=stalled)
    runner.admit(**_admit_kwargs())
    result = runner.settle(status="interrupted", actual_card_seconds=10.0)
    assert result["released"] is False and result["settled"] is None
    assert result["poller_alive"] is True
    assert result["charge_bound_card_seconds"] == G.CHARGE_BOUND_CARD_SECONDS
    assert result["scheduler_job_limit_s"] == G.SCHEDULER_JOB_LIMIT_S
    assert result["scheduler_hard_limit_s"] == G.SCHEDULER_HARD_LIMIT_S
    assert result["ledger_charged_to_hard_bound_gpu_h"] == pytest.approx(3660.0 / 3600.0)
    assert result["S_gpu_h"] >= 3660.0 / 3600.0
    assert runner.budget.state["active"] is not None
    assert runner.budget.deadman is not None and runner.budget.deadman.armed is True
    assert runner.budget.accounting_spend_gpu_h == pytest.approx(3660.0 / 3600.0)
    assert runner.budget.state["unconfirmed_charge_card_seconds"] == G.CHARGE_BOUND_CARD_SECONDS


def test_mark_release_unconfirmed_requires_matching_active_unit(tmp_path):
    calls, primary, fallback = _release_recorder()
    guard = G.B4FBudgetGuard(
        tmp_path / "budget.json", deadman_primary_release=primary,
        deadman_fallback_release=fallback, require_reconciled_ledger=True,
        deadman_poll_interval_s=0.01)
    guard.reconcile_ledger([{
        "attempt_id": "digits_mlp__s11300001__a01", "status": "complete",
        "actual_gpu_h": 0.0}])
    # No active unit: a stray call refuses and does not raise S.
    with pytest.raises(ValueError):
        guard.mark_release_unconfirmed("digits_mlp__s11300001__a02")
    assert guard.accounting_spend_gpu_h == 0.0
    assert guard.state["unconfirmed_charge_card_seconds"] == 0.0
    # A different unit_id than the active unit also refuses without charging.
    guard.reconcile_ledger([{
        "attempt_id": "digits_mlp__s11300001__a01", "status": "complete",
        "actual_gpu_h": 0.0}])
    guard.admit("digits_mlp__s11300001__a02", ["GPU-test-0001"], 1000.0,
                projected_gpu_h=0.5)
    try:
        with pytest.raises(ValueError):
            guard.mark_release_unconfirmed("digits_mlp__s11300001__a99")
        assert guard.accounting_spend_gpu_h == 0.0
        assert guard.state["unconfirmed_charge_card_seconds"] == 0.0
        assert "release_unconfirmed" not in (guard.state["active"] or {})
    finally:
        if guard.deadman is not None:
            guard.deadman.stop()


def _weight_gate_inputs():
    k_sha, p_sha = "1" * 64, "2" * 64
    arm_pins = {
        "K": {"name": "Kev-Decision", "selector": "Kev-Decision",
              "learning_rate": 1e-4, "model": {"path": "/tmp/k", "sha256": k_sha}},
        "P": {"name": "Kev-Pred", "selector": "Kev-Pred",
              "learning_rate": 3e-5, "model": {"path": "/tmp/p", "sha256": p_sha}},
    }
    refit_receipts = {
        "K": {"refit_id": "K", "status": "complete",
              "weights_sha256": k_sha, "terminal": True},
        "P": {"refit_id": "P", "status": "complete",
              "weights_sha256": p_sha, "terminal": True},
    }
    routing_table = {"routing": {
        "K": {"channel": "kev_sidecar", "model_source": "refit_K",
              "deployed_model": {"sha256": k_sha}, "identity_sha256": "3" * 64},
        "P": {"channel": "kev_sidecar", "model_source": "refit_P",
              "deployed_model": {"sha256": p_sha}, "identity_sha256": "4" * 64},
    }}
    published = {
        "K": {"sha256": k_sha, "published": True},
        "P": {"sha256": p_sha, "published": True},
    }
    return {"arm_pins": arm_pins, "refit_receipts": refit_receipts,
            "routing_table": routing_table, "published_digests": published}


def test_refit_consumption_record_durable_and_ambiguous(tmp_path):
    recipe, inputs, w_k = "a" * 64, "b" * 64, "c" * 64
    refit = G.B4FRefitGuard(tmp_path / "refit.json")
    with pytest.raises(G.B4FBudgetStop):
        refit.admit("K", 100.0, projected_gpu_h=0.2)
    res = refit.admit("K", 100.0, projected_gpu_h=0.2,
                      recipe_sha256=recipe, inputs_sha256=inputs)
    cp = Path(res["consumption_record"])
    assert cp.is_file()
    doc = json.loads(cp.read_text())
    assert doc["schema"] == G.REFIT_CONSUMPTION_SCHEMA
    assert doc["refit_id"] == "K" and doc["recipe_sha256"] == recipe
    assert doc["inputs_sha256"] == inputs and doc["started_at"] == 100.0
    assert doc["consumed"] is True
    # Restart with record and no terminal receipt refuses the refit.
    reloaded = G.B4FRefitGuard(tmp_path / "refit.json")
    with pytest.raises(G.B4FBudgetStop):
        reloaded.admit("K", 101.0, recipe_sha256=recipe, inputs_sha256=inputs)
    # Duplicate/extra record file is ambiguous.
    extra = cp.with_name(cp.name.replace(".consumption.json", ".extra.json"))
    extra.write_text("{}\n")
    with pytest.raises(G.B4FBudgetStop):
        reloaded.admit("K", 101.0, recipe_sha256=recipe, inputs_sha256=inputs)
    extra.unlink()
    # Malformed record is refused.
    saved = cp.read_text()
    cp.write_text("{malformed")
    with pytest.raises(G.B4FBudgetStop):
        reloaded.admit("K", 101.0, recipe_sha256=recipe, inputs_sha256=inputs)
    cp.write_text(saved)
    # Settle writes a terminal receipt; repeat refused; the other refit still admitted.
    term = reloaded.settle("K", actual_gpu_h=0.2, weights_sha256=w_k)
    assert term["weights_sha256"] == w_k
    tp = cp.with_name(cp.name.replace(".consumption.json", ".terminal.json"))
    assert tp.is_file() and json.loads(tp.read_text())["terminal"] is True
    again = G.B4FRefitGuard(tmp_path / "refit.json")
    assert again.terminal_receipt("K")["weights_sha256"] == w_k
    with pytest.raises(G.B4FBudgetStop):
        again.admit("K", 102.0, recipe_sha256=recipe, inputs_sha256=inputs)
    again.admit("P", 103.0, recipe_sha256=recipe, inputs_sha256=inputs)


def test_audit_consumption_record_durable_restart_and_retry(tmp_path):
    seeds = list(range(11400001, 11400011))
    audit = G.B4FAuditGuard(tmp_path / "audit.json")
    with pytest.raises(G.B4FBudgetStop):
        audit.admit_unit("digits_mlp__s11300001__a01", 100.0, seeds=[1, 2])
    res = audit.admit_unit("digits_mlp__s11300001__a01", 100.0, seeds=seeds)
    cp = Path(res["consumption_record"])
    doc = json.loads(cp.read_text())
    assert doc["schema"] == G.AUDIT_CONSUMPTION_SCHEMA
    assert doc["unit_id"] == "digits_mlp__s11300001__a01"
    assert doc["start_id"] == "digits_mlp__s11300001"
    assert doc["seeds"] == seeds and doc["consumed"] is True
    assert doc["fits_charged"] == 0 and doc["label_read"] is False
    # Crash after record write but before state save: restart still refuses the same unit.
    crash_dir = tmp_path / "crash"
    crash_dir.mkdir()
    crash_guard = G.B4FAuditGuard(crash_dir / "audit.json")
    crash_res = crash_guard.admit_unit("digits_mlp__s11300001__a01", 100.0, seeds=seeds)
    crash_state = crash_dir / "audit.json"
    crash_state.unlink()
    crash_reload = G.B4FAuditGuard(crash_state)
    with pytest.raises(G.B4FBudgetStop):
        crash_reload.admit_unit("digits_mlp__s11300001__a01", 101.0, seeds=seeds)
    # Restart of the live record without terminal receipt refuses the same unit.
    reloaded = G.B4FAuditGuard(tmp_path / "audit.json")
    with pytest.raises(G.B4FBudgetStop):
        reloaded.admit_unit("digits_mlp__s11300001__a01", 101.0, seeds=seeds)
    # Environment refusal before any fit/label read permits the single stage-wide retry.
    reloaded.settle_unit("digits_mlp__s11300001__a01", status="environment_refusal")
    retry = reloaded.admit_unit("digits_mlp__s11300001__a02", 102.0, seeds=seeds)
    assert retry["admit"] is True
    reloaded.charge_fit("digits_mlp__s11300001__a02", cpu_seconds=1.0)
    after = json.loads(Path(retry["consumption_record"]).read_text())
    assert after["fits_charged"] == 1 and after["label_read"] is True
    reloaded.settle_unit("digits_mlp__s11300001__a02", status="complete")
    assert reloaded.terminal_receipt("digits_mlp__s11300001__a02")["fits"] == 1
    with pytest.raises(G.B4FBudgetStop):
        reloaded.admit_unit("digits_mlp__s11300001__a03", 103.0, seeds=seeds)
    # Malformed/duplicate consumption record is ambiguous.
    a2 = G.B4FAuditGuard(tmp_path / "audit2.json")
    r2 = a2.admit_unit("digits_mlp__s11300002__a01", 100.0, seeds=seeds)
    cp2 = Path(r2["consumption_record"])
    extra = cp2.with_name(cp2.name.replace(".json", ".extra.json"))
    extra.write_text("{}\n")
    with pytest.raises(G.B4FBudgetStop):
        G.B4FAuditGuard(tmp_path / "audit2.json")._validate_consumption_record(
            "digits_mlp__s11300002__a01")
    extra.unlink()
    cp2.write_text(json.dumps({**json.loads(cp2.read_text()), "consumed": False}))
    with pytest.raises(G.B4FBudgetStop):
        G.B4FAuditGuard(tmp_path / "audit2.json")._validate_consumption_record(
            "digits_mlp__s11300002__a01")


def test_pre_campaign_loaded_weight_gate_checks_and_stop(tmp_path):
    gate = G.B4FLoadedWeightGate(tmp_path / "weight_gate.json")
    roster = {"campaign_id": "digits_mlp__s11300001", "order": 0}
    inputs = _weight_gate_inputs()
    result = gate.check_order_zero(roster_row=roster, **inputs)
    assert result["passed"] is True and result["separate_from_blind_checkpoint"] is True
    assert result["blind_checkpoint"] is False and result["K_ne_P"] is True
    assert result["digests"] == {"K": "1" * 64, "P": "2" * 64}
    # Non-order-0 is not gated.
    with pytest.raises(G.B4FWeightGateStop):
        G.B4FLoadedWeightGate().check_order_zero(
            roster_row={"campaign_id": "x", "order": 1}, **inputs)
    # Failure cases each stop before any exposure.
    cases = []
    bad = {k: (dict(v) if isinstance(v, dict) else v) for k, v in inputs.items()}
    bad["published_digests"] = {
        "K": {"sha256": "1" * 64, "published": False},
        "P": {"sha256": "2" * 64, "published": True}}
    cases.append(bad)
    bad2 = {**inputs, "refit_receipts": {
        "K": {**inputs["refit_receipts"]["K"], "terminal": False},
        "P": inputs["refit_receipts"]["P"]}}
    cases.append(bad2)
    bad3 = {**inputs, "routing_table": {"routing": {
        **inputs["routing_table"]["routing"],
        "P": {**inputs["routing_table"]["routing"]["P"],
              "deployed_model": {"sha256": "9" * 64}}}}}
    cases.append(bad3)
    bad4 = {**inputs, "arm_pins": {
        **inputs["arm_pins"],
        "P": {**inputs["arm_pins"]["P"], "model": {"path": "/tmp/p", "sha256": "1" * 64}}}}
    cases.append(bad4)
    for bad_inputs in cases:
        g = G.B4FLoadedWeightGate()
        with pytest.raises(G.B4FWeightGateStop):
            g.check_order_zero(roster_row=roster, **bad_inputs)
        assert g.state["stopped"] is True
        with pytest.raises(G.B4FWeightGateStop):
            g.check_order_zero(roster_row=roster, **inputs)


def test_runner_order_zero_weight_gate_blocks_before_arms_and_is_separate(tmp_path):
    seeds = list(range(11400001, 11400011))
    roster = {"campaign_id": "digits_mlp__s11300001", "order": 0,
              "arm_order": ["P", "K", "X", "L"], "audit_seeds": seeds}
    bad_inputs = _weight_gate_inputs()
    bad_inputs["published_digests"] = {
        "K": {"sha256": "1" * 64, "published": False},
        "P": {"sha256": "2" * 64, "published": True}}
    calls, primary, fallback = _release_recorder()
    arms = []
    runner = _runner(tmp_path / "bad", clock=FakeClock(),
                     release_primary=primary, release_fallback=fallback,
                     roster_row=roster, weight_gate_state_path=tmp_path / "bad" / "gate.json",
                     weight_gate_inputs=bad_inputs, arm_executor=lambda **kw: arms.append(kw))
    runner.admit(**_admit_kwargs())
    terminal = runner.execute()
    assert terminal["status"] == "stopped" and arms == []
    assert terminal["scientific_outcome_assigned"] is False
    assert runner.weight_gate_result["passed"] is False
    assert runner.weight_gate_result["separate_from_blind_checkpoint"] is True
    assert runner.weight_gate.state["stopped"] is True
    assert runner.budget.state["stopped"] is True
    # Passing gate: arms run only after the gate and gate stays separate from the checkpoint.
    good = _weight_gate_inputs()
    calls2, primary2, fallback2 = _release_recorder()
    good_dir = tmp_path / "good"
    arms2 = []
    runner2 = _runner(good_dir, clock=FakeClock(),
                      release_primary=primary2, release_fallback=fallback2,
                      roster_row=roster, weight_gate_state_path=good_dir / "gate.json",
                      weight_gate_inputs=good, arm_executor=lambda **kw: arms2.append(kw))
    runner2.admit(**_admit_kwargs())
    terminal2 = runner2.execute()
    assert terminal2["status"] == "complete"
    assert [a["arm"] for a in arms2] == ["P", "K", "X", "L"]
    assert runner2.weight_gate_result["passed"] is True
    assert runner2.weight_gate_result["blind_checkpoint"] is False
    assert runner2.weight_gate_result["separate_from_blind_checkpoint"] is True
    # Order 1 is not the order-0 gate; no gate inputs are required.
    roster1 = {"campaign_id": "digits_mlp__s11300001", "order": 1,
               "arm_order": ["P", "K", "X", "L"], "audit_seeds": seeds}
    calls3, primary3, fallback3 = _release_recorder()
    arms3 = []
    runner3 = _runner(tmp_path / "order1", clock=FakeClock(),
                      release_primary=primary3, release_fallback=fallback3,
                      roster_row=roster1, arm_executor=lambda **kw: arms3.append(kw))
    runner3.admit(**_admit_kwargs())
    terminal3 = runner3.execute()
    assert terminal3["status"] == "complete" and len(arms3) == 4



def _wrapper_min_config(tmp_path, *, executor_config=None, executor_config_path=None):
    config = {
        "unit_id": "digits_mlp__s11300001",
        "attempt_id": "digits_mlp__s11300001__a01",
        "host": "c03-001-175.gridka.de",
        "card": "GPU-test-0001",
        "attempt_root": str(tmp_path / "attempt"),
        "launch_root": str(tmp_path),
        "heartbeat_path": str(tmp_path / "attempt" / "heartbeat.json"),
        "refit_state_path": str(tmp_path / "refit.json"),
        "audit_state_path": str(tmp_path / "audit.json"),
        "weight_gate_state_path": str(tmp_path / "weight_gate.json"),
        "host_free_bytes": {"c03-001-175.gridka.de": 20 * G.GIB},
        "host_free_entries": {"c03-001-175.gridka.de": 2_000_000},
        "release": {"primary": {"kind": "command", "argv": ["true"], "timeout_s": 5.0},
                    "fallback": {"kind": "command", "argv": ["true"], "timeout_s": 5.0}},
    }
    if executor_config is not None:
        config["executor_config"] = executor_config
    if executor_config_path is not None:
        config["executor_config_path"] = str(executor_config_path)
    return config


def test_wrapper_refuses_nonproduction_or_unresolvable_hook_declarations(tmp_path):
    """Add.39: every launch-path module:name hook declaration is resolved as a
    callable and pinned to its exact production identity before any arm."""
    wrapper_mod = _load_tool("b4f_job_wrapper")
    for key in ("arm_executor", "audit_executor"):
        for spec in ("os:getcwd", "definitely_missing_module_add39:fn", "math:pi"):
            config = _wrapper_min_config(tmp_path, executor_config=_executor_config())
            config[key] = spec
            with pytest.raises(wrapper_mod.B4FLaunchBindingError,
                               match="production|callable|unavailable|resolve"):
                wrapper_mod.B4FJobWrapper(config)


def test_runner_refuses_invalid_declared_hooks_and_injected_strings(tmp_path):
    """Add.39: the runner validates every declared executor_config hook at
    binding and refuses non-production injected executor strings."""
    for extra, match in (
        ({"manager_factory": "math:pi"}, "callable|resolve"),
        ({"audit_runner": "definitely_missing_module_add39:fn"},
         "unavailable|resolve"),
    ):
        cfg = dict(_executor_config(), **extra)
        with pytest.raises(R.B4FRunnerError, match=match):
            _runner(tmp_path / f"bad-{next(iter(extra))}", executor_config=cfg)
    with pytest.raises(R.B4FRunnerError, match="production"):
        _runner(tmp_path / "bad-injected-arm", arm_executor="os:getcwd")
    direct = dict(
        unit_id="digits_mlp__s11300001",
        attempt_id="digits_mlp__s11300001__a01",
        host="c03-001-175.gridka.de", card="GPU-test-0001",
        attempt_root=tmp_path / "bad-injected-audit" / "attempt",
        launch_root=tmp_path / "bad-injected-audit",
        roster_row={"campaign_id": "digits_mlp__s11300001",
                    "order": 1, "arm_order": ["P", "K", "X", "L"],
                    "audit_seeds": list(range(11400001, 11400011))},
        executor_config=_executor_config(),
    )
    with pytest.raises(R.B4FRunnerError, match="production"):
        R.B4FUnitRunner(**direct, audit_executor="os:getcwd")


def test_wrapper_accepts_exact_production_hooks_from_json_config_path(tmp_path):
    """Add.39 positive path: exact production module:name declarations resolve
    and pin at binding validation, including from an executor_config_path JSON."""
    wrapper_mod = _load_tool("b4f_job_wrapper")
    cfg_path = tmp_path / "executor_config.json"
    cfg_path.write_text(json.dumps({
        "schema": "paperb_b4f_executor_config/v1",
        "proposer_manifest": {"proposer": {}},
        "audit_environment_probe":
            "r1.c3.b4f_executor:production_audit_environment_probe",
    }), encoding="utf-8")
    config = _wrapper_min_config(tmp_path, executor_config_path=cfg_path)
    config["arm_executor"] = "r1.c3.b4f_executor:arm_executor"
    config["audit_executor"] = "r1.c3.b4f_executor:audit_executor"
    wrapper = wrapper_mod.B4FJobWrapper(
        config, release_primary=lambda unit, reason: {"released": True},
        release_fallback=lambda unit, reason: {"released": True})
    assert callable(wrapper.arm_executor) and wrapper.arm_executor.__name__ == "arm_executor"
    assert callable(wrapper.audit_executor) and wrapper.audit_executor.__name__ == "audit_executor"
    runner = _runner(tmp_path / "runner-json", executor_config=cfg_path)
    assert runner.executor_config == cfg_path


def test_bound_launch_hook_identities_and_nested_maps_are_immutable(tmp_path):
    """Add.41: hook identities (and every nested mapping) are frozen; strict
    revalidation checks the captured production identity."""
    from r1.c3 import b4f_executor as E
    wrapper_mod = _load_tool("b4f_job_wrapper")
    config = _wrapper_min_config(tmp_path, executor_config=_executor_config())
    config["arm_executor"] = R.PRODUCTION_ARM_EXECUTOR
    config["audit_executor"] = R.PRODUCTION_AUDIT_EXECUTOR
    wrapper = wrapper_mod.B4FJobWrapper(
        config,
        release_primary=lambda unit, reason: {"released": True},
        release_fallback=lambda unit, reason: {"released": True})
    identity = wrapper.bound_launch.hook_identities["executor.audit_environment_probe"]
    before = dict(identity)
    with pytest.raises(TypeError):
        identity["pinned"] = False
    with pytest.raises(TypeError):
        identity["declaration"] = "injected_callable"
    with pytest.raises(TypeError):
        wrapper.bound_launch.hook_identities["executor.extra"] = {}
    assert dict(wrapper.bound_launch.hook_identities[
        "executor.audit_environment_probe"]) == before
    assert R.PINNED_EXECUTOR_MODULE_SHA256 == hashlib.sha256(
        Path(E.__file__).read_bytes()).hexdigest()
    assert R.PINNED_LAUNCH_HOOKS["audit_runner"] == E.PRODUCTION_AUDIT_RUNNER
    assert R.PINNED_LAUNCH_HOOK_IDENTITIES["audit_runner"]["qualname"] == (
        "production_audit_runner")


def test_production_json_binds_pinned_default_audit_runner(tmp_path):
    """Add.41: a production JSON config with only module:name declarations binds
    the pinned production audit_runner so audit_executor cannot fail late."""
    from r1.c3 import b4f_executor as E
    wrapper_mod = _load_tool("b4f_job_wrapper")
    cfg_path = tmp_path / "executor_config.json"
    cfg_path.write_text(json.dumps({
        "schema": "paperb_b4f_executor_config/v1",
        "proposer_manifest": {"proposer": {}},
        "audit_environment_probe": E.PRODUCTION_AUDIT_ENVIRONMENT_PROBE,
    }), encoding="utf-8")
    config = _wrapper_min_config(tmp_path, executor_config_path=cfg_path)
    config["arm_executor"] = R.PRODUCTION_ARM_EXECUTOR
    config["audit_executor"] = R.PRODUCTION_AUDIT_EXECUTOR
    wrapper = wrapper_mod.B4FJobWrapper(
        config, release_primary=lambda unit, reason: {"released": True},
        release_fallback=lambda unit, reason: {"released": True})
    bound = wrapper.bound_launch
    assert bound.executor_hook("audit_runner") is E.production_audit_runner
    identity = dict(bound.hook_identities["executor.audit_runner"])
    assert identity["declaration"] == "module:name" and identity["pinned"] is True
    assert identity["module"] == "r1.c3.b4f_executor"
    assert identity["qualname"] == "production_audit_runner"
    assert identity["file_sha256"] == R.PINNED_EXECUTOR_MODULE_SHA256
    # The pinned default is accepted by the runner launch binding too.
    runner = _runner(tmp_path / "runner-json", executor_config=cfg_path)
    assert runner.bound_launch is not None
    assert runner.bound_launch.executor_hook("audit_runner") is E.production_audit_runner
    # An explicit unpinned audit_runner declaration is still refused.
    bad = tmp_path / "bad_executor_config.json"
    bad.write_text(json.dumps({
        "schema": "paperb_b4f_executor_config/v1",
        "proposer_manifest": {"proposer": {}},
        "audit_environment_probe": E.PRODUCTION_AUDIT_ENVIRONMENT_PROBE,
        "audit_runner": "os:getcwd",
    }), encoding="utf-8")
    with pytest.raises((wrapper_mod.B4FLaunchBindingError, R.B4FRunnerError),
                       match="production|unavailable|callable|resolve"):
        bad_config = _wrapper_min_config(tmp_path / "bad",
                                         executor_config_path=bad)
        bad_config["arm_executor"] = R.PRODUCTION_ARM_EXECUTOR
        bad_config["audit_executor"] = R.PRODUCTION_AUDIT_EXECUTOR
        wrapper_mod.B4FJobWrapper(
            bad_config,
            release_primary=lambda unit, reason: {"released": True},
            release_fallback=lambda unit, reason: {"released": True})
