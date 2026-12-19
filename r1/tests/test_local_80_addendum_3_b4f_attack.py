"""Local -80 addendum 3 adversarial re-checks for the §4F residual blockers.

Synthetic CPU-only probes turned into tests. No launch, lease, GPU, campaign,
model call, audit, refit or protected read is performed.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

from r1.c3 import b4f_consumers as CS
from r1.c3 import b4f_guards as G
from r1.c3 import bc_lease_guard as BG
from r1.c3 import d3c_audit_isolation as AI

REPO = Path(__file__).resolve().parents[2]


def _load_tool(name: str):
    path = REPO / "tools" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"_local80_add3_{name}", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _consumer_boundary(tmp_path: Path):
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
    policy = AI.PathPolicy(
        permitted_read_roots=[inputs, unit_root],
        permitted_write_roots=[unit_root], sealed_paths=[sealed],
        shared_cache_roots=[shared_cache])
    boundary = CS.B4FConsumerBoundary(
        admission_unit_id="digits_mlp__s11300001",
        attempt_id="digits_mlp__s11300001__a01",
        unit_root=unit_root, policy=policy,
        prior_unit_roots=[prior], prior_audit_roots=[prior / "audits"])
    return boundary, unit_root


def _wrapper_config(tmp_path: Path, poll=None):
    cfg = {
        "unit_id": "digits_mlp__s11300001",
        "attempt_id": "digits_mlp__s11300001__a01",
        "host": "c03-001-175.gridka.de",
        "card": "GPU-test-0001",
        "attempt_root": str(tmp_path / "attempt"),
        "launch_root": str(tmp_path),
        "heartbeat_path": str(tmp_path / "attempt" / "heartbeat.json"),
        "host_free_bytes": {"c03-001-175.gridka.de": 20 * G.GIB},
        "host_free_entries": {"c03-001-175.gridka.de": 2_000_000},
        "copy_host": "copy-submit-host",
        "copy_free_bytes": 20 * G.GIB,
        "copy_free_entries": 2_000_000,
        "retained_bytes": 0,
        "retained_entries": 0,
    }
    if poll is not None:
        cfg["deadman_poll_interval_s"] = poll
    return cfg


def test_add3_cross_arm_p_first_write_and_read_refused(tmp_path):
    boundary, unit_root = _consumer_boundary(tmp_path)
    boundary.prepare_roots()
    p_cid = boundary.campaign_id("P")
    k_cid = boundary.campaign_id("K")
    k_dir = unit_root / "search" / "K"
    k_file = k_dir / "out.jsonl"

    # P cannot create anything in K's directory before K has ever written.
    with pytest.raises((AI.AuditIsolationError, CS.B4FConsumerError)):
        boundary.search_write(p_cid, k_dir / "intruder.jsonl")
    assert not (k_dir / "intruder.jsonl").exists()
    assert not k_dir.exists()

    # K still writes its own directory after the refused P attempt.
    allowed = boundary.search_write(k_cid, k_file)
    assert allowed.is_relative_to(unit_root.resolve())
    k_dir.mkdir(parents=True, exist_ok=True)
    k_file.write_text('{"ok": true}\n')

    for cam in (p_cid, boundary.campaign_id("L"), boundary.campaign_id("X")):
        with pytest.raises((AI.AuditIsolationError, CS.B4FConsumerError)):
            boundary.search_write(cam, k_file)
        with pytest.raises((AI.AuditIsolationError, CS.B4FConsumerError)):
            boundary.search_read(cam, k_file)

    # Explicit b4f: campaign namespaces and an unknown b4f namespace are not a bypass.
    for intruder in (
            unit_root / "search" / "b4f:K" / "x.jsonl",
            unit_root / "search" / f"b4f:K:{boundary.admission_unit_id}" / "x.jsonl",
            unit_root / "search" / "b4f:baseline_shared:digits_mlp" / "x.jsonl",
            unit_root / "b4f:K" / "x.jsonl",
            unit_root / "K" / "x.jsonl"):
        for cam in (p_cid, boundary.campaign_id("L"), boundary.campaign_id("X")):
            with pytest.raises((AI.AuditIsolationError, CS.B4FConsumerError)):
                boundary.search_write(cam, intruder)
        assert not intruder.exists()

    # A symlink alias resolves to K's directory and is still refused.
    alias = unit_root / "alias_to_k"
    alias.symlink_to(k_dir, target_is_directory=True)
    with pytest.raises((AI.AuditIsolationError, CS.B4FConsumerError)):
        boundary.search_write(p_cid, alias / "intruder.jsonl")
    with pytest.raises((AI.AuditIsolationError, CS.B4FConsumerError)):
        boundary.search_read(p_cid, alias / "out.jsonl")


def test_add3_structural_arm_roots_registered_before_prepare_roots(tmp_path):
    boundary, unit_root = _consumer_boundary(tmp_path)
    p_cid = boundary.campaign_id("P")
    k_cid = boundary.campaign_id("K")
    # No prepare_roots() call: construction alone must pre-register the arm roots.
    with pytest.raises((AI.AuditIsolationError, CS.B4FConsumerError)):
        boundary.search_write(p_cid, unit_root / "search" / "K" / "early.jsonl")
    with pytest.raises((AI.AuditIsolationError, CS.B4FConsumerError)):
        boundary.search_write(p_cid, unit_root / "K" / "early.jsonl")
    assert boundary.search_write(k_cid, unit_root / "search" / "K" / "own.jsonl").name == "own.jsonl"
    assert boundary.search_write(p_cid, unit_root / "P" / "own.jsonl").name == "own.jsonl"
    assert boundary.search_write(
        p_cid, unit_root / "search" / f"b4f:P:{boundary.admission_unit_id}" / "own.jsonl"
    ).name == "own.jsonl"


def test_add3_poll_bound_module_guard_and_wrapper(tmp_path):
    # Canonical module: poll must not exceed the release bound in the
    # bound_includes_poll convention (detection 5 + release_bound 55 <= 60).
    for poll in (56.0, 100.0):
        with pytest.raises(ValueError):
            BG.DeadmanLeaseRelease(
                "u", ["h"], primary_release=lambda *_: {"released": True},
                fallback_release=lambda *_: {"released": True},
                detection_latency_s=5.0, release_bound_s=55.0,
                poll_interval_s=poll, total_bound_s=60.0,
                bound_includes_poll=True, include_poll_in_worst_case=False)
    dm = BG.DeadmanLeaseRelease(
        "u", ["h"], primary_release=lambda *_: {"released": True},
        fallback_release=lambda *_: {"released": True},
        detection_latency_s=5.0, release_bound_s=55.0,
        poll_interval_s=55.0, total_bound_s=60.0,
        bound_includes_poll=True, include_poll_in_worst_case=False)
    assert dm.effective_release_timeout_s == 0.0
    assert dm.detection_latency_s + dm.poll_interval_s + dm.effective_release_timeout_s <= 60.0

    # §4F budget guard rejects invalid poll intervals, including non-finite and negative.
    for poll in (1.0000001, 1.1, 100.0, float("nan"), float("inf"), -0.1):
        with pytest.raises(ValueError):
            G.B4FBudgetGuard(deadman_poll_interval_s=poll)
    valid = G.B4FBudgetGuard(deadman_poll_interval_s=1.0)
    assert valid.deadman_poll_interval_s == 1.0

    # §4F wrapper rejects invalid config/parameter polls and uses the validated value.
    wrapper_mod = _load_tool("b4f_job_wrapper")
    bad_configs = [_wrapper_config(tmp_path, poll=bad)
                   for bad in (1.0000001, 1.1, 100.0, float("nan"),
                               float("inf"), -0.1, "nan")]
    none_cfg = _wrapper_config(tmp_path)
    none_cfg["deadman_poll_interval_s"] = None
    bad_configs.append(none_cfg)
    for cfg in bad_configs:
        with pytest.raises(wrapper_mod.B4FLaunchBindingError):
            wrapper_mod.B4FJobWrapper(
                cfg,
                release_primary=lambda *_: {"released": True},
                release_fallback=lambda *_: {"released": True},
                arm_executor=lambda **kw: None,
                audit_executor=lambda **kw: None)
    with pytest.raises(wrapper_mod.B4FLaunchBindingError):
        wrapper_mod.B4FJobWrapper(
            _wrapper_config(tmp_path),
            deadman_poll_interval_s=2.0,
            release_primary=lambda *_: {"released": True},
            release_fallback=lambda *_: {"released": True},
            arm_executor=lambda **kw: None,
            audit_executor=lambda **kw: None)
    wrapper = wrapper_mod.B4FJobWrapper(
        _wrapper_config(tmp_path, poll=0.5),
        release_primary=lambda *_: {"released": True},
        release_fallback=lambda *_: {"released": True},
        arm_executor=lambda **kw: None,
        audit_executor=lambda **kw: None)
    assert wrapper.deadman_poll_interval_s == 0.5


def test_add3_charged_fallback_parameter_and_b4f_retention(tmp_path):
    gpu_entry = {"attempt_id": "u__a01", "status": "complete", "charged_gpu_h": 1.0}
    card_entry = {"attempt_id": "v__a01", "status": "complete",
                  "charged_card_seconds": 3600.0}
    zero_actual = {"attempt_id": "w__a01", "status": "complete", "actual_gpu_h": 0.0}
    # Module default preserves the §4F historical fallback.
    ok = BG.reconcile_ledger_entries([gpu_entry])
    assert ok["reconciled"] is True and ok["reconciled_actual_gpu_h"] == 1.0
    assert BG.reconcile_ledger_entries([card_entry])["reconciled"] is True
    # Parameter false refuses charged-only fields, but accepts an explicit actual zero.
    for entry in (gpu_entry, card_entry):
        refused = BG.reconcile_ledger_entries(
            [entry], allow_charged_fallback=False)
        assert refused["reconciled"] is False
        assert "invalid_actual_spend" in refused["reason"]
    zero = BG.reconcile_ledger_entries(
        [zero_actual], allow_charged_fallback=False)
    assert zero["reconciled"] is True
    assert zero["reconciled_actual_gpu_h"] == 0.0

    # The same parameter is threaded through attempt-directory scanning.
    attempts = tmp_path / "attempts"
    child = attempts / "w__a01"
    child.mkdir(parents=True)
    (child / "terminal.json").write_text(json.dumps({
        "unit_id": "w", "attempt_id": "w__a01", "status": "complete",
        "charged_gpu_h": 0.5}) + "\n")
    assert BG.scan_attempt_directories([attempts])["reconciled"] is True
    refused = BG.scan_attempt_directories(
        [attempts], allow_charged_fallback=False)
    assert refused["reconciled"] is False
    assert "invalid_actual_spend" in refused["reason"]

    # §4F keeps its charged fallback through the stage guard.
    guard = G.B4FBudgetGuard()
    rec = guard.reconcile_ledger([{
        "attempt_id": "digits_mlp__s11300001__a01", "status": "complete",
        "charged_gpu_h": 1.0}])
    assert rec["reconciled"] is True
    assert guard.accounting_spend_gpu_h == 1.0
