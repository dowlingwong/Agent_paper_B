"""Local/20261219-80 addendum 10 v2 adversarial tests for the §4F launch-binding
M1/B9 fixes at 58b8a6fd7 (tier 2, Mac CPU only).

Versioned copy of addendum 10: the environment-refusal audit fixture carries a sealed
COMPLETE terminal per addendum 48 semantics. Old file unchanged.

Synthetic CPU-only tests: no launch, GPU, lease, campaign, real model call,
data read or protected read.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

import pytest

from r1.c3 import b4f_analysis as BA
from r1.c3 import b4f_consumers as CS
from r1.c3 import b4f_executor as E
from r1.c3 import b4f_guards as G
from r1.c3 import b4f_runner as BR
from r1.c3 import d3c_audit_isolation as AI
from r1.c3.d3 import audit as G6
from tools import b4f_job_wrapper as W

SEEDS = list(range(11400001, 11400011))
PROBE = "r1.c3.b4f_executor:production_audit_environment_probe"


def _executor_config(**overrides):
    cfg = {
        "schema": E.EXECUTOR_SCHEMA,
        "proposer_manifest": {"proposer": {}},
        "audit_environment_probe": PROBE,
    }
    cfg.update(overrides)
    return cfg


def _launch_config(tmp_path, *, executor_config=None, executor_config_path=None):
    cfg = {
        "unit_id": "openml_climate__s11300005",
        "attempt_id": "openml_climate__s11300005__a01",
        "host": "c03-001-175.gridka.de",
        "card": "GPU-test-0001",
        "attempt_root": str(tmp_path / "attempt"),
        "heartbeat_path": str(tmp_path / "heartbeat.json"),
        "host_free_bytes": {},
        "host_free_entries": {},
        "refit_state_path": str(tmp_path / "refit.json"),
        "audit_state_path": str(tmp_path / "audit.json"),
        "weight_gate_state_path": str(tmp_path / "gate.json"),
        "arm_executor": "r1.c3.b4f_executor:arm_executor",
        "audit_executor": "r1.c3.b4f_executor:audit_executor",
    }
    if executor_config is not None:
        cfg["executor_config"] = executor_config
    if executor_config_path is not None:
        cfg["executor_config_path"] = str(executor_config_path)
    return cfg


def _release(unit_id, reason):
    return {"released": True, "channel": "primary"}


def _roster_row():
    return {
        "campaign_id": "openml_climate__s11300005",
        "task": "openml_climate",
        "start_seed": 11300005,
        "order": 4,
        "arm_order": ["L", "K", "P", "X"],
        "audit_seeds": list(SEEDS),
    }


def _runner_kwargs(tmp_path, **overrides):
    row = _roster_row()
    unit_id = row["campaign_id"]
    kw = {
        "unit_id": unit_id,
        "attempt_id": f"{unit_id}__a01",
        "host": "c03-001-175.gridka.de",
        "card": "GPU-test-0001",
        "attempt_root": tmp_path / "attempt",
        "launch_root": tmp_path,
        "roster_row": row,
        "budget_state_path": tmp_path / "budget.json",
        "storage_state_path": tmp_path / "storage.json",
        "audit_state_path": tmp_path / "audit.json",
        "weight_gate_state_path": tmp_path / "gate.json",
        "release_primary": _release,
        "release_fallback": _release,
        "arm_executor": lambda **kwargs: None,
        "audit_executor": lambda **kwargs: None,
        "deadman_poll_interval_s": 0.05,
    }
    kw.update(overrides)
    return kw


@pytest.mark.parametrize("probe", [
    "math:pi",
    "definitely_missing_module_for_add10:probe",
])
def test_wrapper_refuses_declared_probe_not_resolving_to_callable(tmp_path, probe):
    """B9: a declared module:name probe that does not resolve to a callable
    is not a valid environment-refusal producer; the wrapper must refuse the
    launch binding instead of accepting it and discovering the error only in
    the audit phase after the four arm campaigns already ran."""
    cfg = _launch_config(
        tmp_path, executor_config=_executor_config(audit_environment_probe=probe))
    with pytest.raises(W.B4FLaunchBindingError, match="probe|callable|unavailable|resolve"):
        W.B4FJobWrapper(cfg, release_primary=_release, release_fallback=_release)


def test_wrapper_refuses_declared_probe_not_resolving_from_config_path(tmp_path):
    """B9: the same refusal is needed when executor_config_path is a JSON file
    (a JSON file cannot carry a Python callable, so only a resolvable
    module:callable string is valid)."""
    path = tmp_path / "executor_config.json"
    path.write_text(json.dumps(_executor_config(audit_environment_probe="math:pi")),
                    encoding="utf-8")
    cfg = _launch_config(tmp_path, executor_config_path=path)
    with pytest.raises(W.B4FLaunchBindingError, match="probe|callable|unavailable|resolve"):
        W.B4FJobWrapper(cfg, release_primary=_release, release_fallback=_release)


@pytest.mark.parametrize("probe", [
    "math:pi",
    "definitely_missing_module_for_add10:probe",
])
def test_runner_refuses_declared_probe_not_resolving_to_callable(tmp_path, probe):
    """B9: B4FUnitRunner must refuse an executor_config whose declared
    'module:callable' probe does not resolve to a callable producer."""
    with pytest.raises(BR.B4FRunnerError, match="probe|callable|unavailable|resolve"):
        BR.B4FUnitRunner(
            **_runner_kwargs(
                tmp_path,
                executor_config=_executor_config(audit_environment_probe=probe)))


@pytest.mark.parametrize("probe", [
    "os:getcwd",
])
def test_wrapper_refuses_always_passing_nonproduction_module_probe(tmp_path, probe):
    """B9: a string probe that resolves to an unrelated always-pass callable
    is not the bound production environment-refusal producer; a launch JSON
    must not silently substitute it."""
    cfg = _launch_config(
        tmp_path, executor_config=_executor_config(audit_environment_probe=probe))
    with pytest.raises(W.B4FLaunchBindingError,
                       match="probe|production|callable|environment|resolve"):
        W.B4FJobWrapper(cfg, release_primary=_release, release_fallback=_release)


def test_runner_refuses_always_passing_nonproduction_module_probe(tmp_path):
    """B9: the same non-production always-pass string probe must be refused by
    the runner's launch-binding validation."""
    with pytest.raises(BR.B4FRunnerError,
                       match="probe|production|callable|environment|resolve"):
        BR.B4FUnitRunner(
            **_runner_kwargs(
                tmp_path,
                executor_config=_executor_config(
                    audit_environment_probe="os:getcwd")))


def test_production_probe_refuses_missing_environment_components(tmp_path, monkeypatch):
    """B9: the bound production probe is a real fail-closed refusal producer,
    not an always-pass stub: missing interpreter, harness root, module or
    declared cache root all raise B4FEnvironmentRefusal, while a complete
    environment passes."""
    for key in ("B4F_AUDIT_PYTHON", "B4F_AUDIT_HARNESS_ROOT",
                "B4F_AUDIT_REQUIRED_MODULES", "B4F_AUDIT_DATA_CACHE_ROOT"):
        monkeypatch.delenv(key, raising=False)
    with pytest.raises(G.B4FEnvironmentRefusal):
        E.production_audit_environment_probe()
    monkeypatch.setenv("B4F_AUDIT_PYTHON", sys.executable)
    monkeypatch.setenv("B4F_AUDIT_HARNESS_ROOT", str(tmp_path))
    monkeypatch.setenv("B4F_AUDIT_REQUIRED_MODULES", "definitely_missing_module_add10")
    with pytest.raises(G.B4FEnvironmentRefusal):
        E.production_audit_environment_probe()
    monkeypatch.setenv("B4F_AUDIT_REQUIRED_MODULES", "json")
    monkeypatch.setenv("B4F_AUDIT_DATA_CACHE_ROOT", str(tmp_path / "missing-cache"))
    with pytest.raises(G.B4FEnvironmentRefusal):
        E.production_audit_environment_probe()
    monkeypatch.delenv("B4F_AUDIT_DATA_CACHE_ROOT")
    result = E.production_audit_environment_probe()
    assert result["ok"] is True
    assert result["schema"] == E.AUDIT_ENVIRONMENT_PROBE_SCHEMA


def test_wrapper_refuses_empty_executor_config_and_manifestless_path(tmp_path):
    """M1 regression checks: an empty mapping or a JSON path without the
    required proposer_manifest cannot bypass the launch-binding check."""
    with pytest.raises(W.B4FLaunchBindingError, match="proposer_manifest"):
        W.B4FJobWrapper(
            _launch_config(tmp_path, executor_config={}),
            release_primary=_release, release_fallback=_release)
    path = tmp_path / "executor_config.json"
    path.write_text(json.dumps({"schema": E.EXECUTOR_SCHEMA,
                                "audit_environment_probe": PROBE}), encoding="utf-8")
    with pytest.raises(W.B4FLaunchBindingError, match="proposer_manifest"):
        W.B4FJobWrapper(
            _launch_config(tmp_path, executor_config_path=path),
            release_primary=_release, release_fallback=_release)


def test_runner_without_executor_config_refuses_launch_before_any_arm(tmp_path):
    """M1: a directly constructed runner without executor_config must refuse
    execute() and admit_audit_unit() before running any arm or audit."""
    arms = []
    runner = BR.B4FUnitRunner(**_runner_kwargs(
        tmp_path, executor_config=None,
        arm_executor=lambda **kwargs: arms.append(kwargs["arm"])))
    runner.admit(
        host_free_bytes={"c03-001-175.gridka.de": 20 * G.GIB},
        host_free_entries={"c03-001-175.gridka.de": 2_000_000},
        now=time.monotonic(), acquired_at=time.monotonic())
    with pytest.raises(BR.B4FRunnerError, match="executor_config"):
        runner.execute()
    assert arms == []
    with pytest.raises(BR.B4FRunnerError, match="executor_config"):
        runner.admit_audit_unit(now=time.monotonic())


def _write_valid_arm_10(unit_root, row, attempt_id, arm):
    unit_id = row["campaign_id"]
    root = unit_root / "search" / arm / attempt_id
    cdir = root / "chunk" / "campaigns" / unit_id
    (cdir / "snapshots").mkdir(parents=True)
    final_bytes = (json.dumps({
        "ended_on": "worker_runs", "start_config": {"train.py": "start"},
        "incumbent_config": {"train.py": "final"}, "last_kept_trial_index": 0,
    }) + "\n").encode("utf-8")
    final_path = cdir / "snapshots" / "final.json"
    final_path.write_bytes(final_bytes)
    ledger_path = cdir / "ledger.jsonl"
    ledger_bytes = (json.dumps({
        "budget_index": 0, "decision": "kept", "parsed_metrics": {"val_score": 0.9},
    }) + "\n").encode("utf-8")
    ledger_path.write_bytes(ledger_bytes)
    term = {
        "schema": "paperb_b4f_arm_terminal/v1", "status": "COMPLETE",
        "retry_allowed": False, "retry_attempted": False, "stop_class": None,
        "error": None, "private_error_path": None,
        "campaign_id": f"b4f:{arm}:{unit_id}", "unit_id": unit_id,
        "attempt_id": attempt_id, "arm": arm, "arm_index": 0, "task": row["task"],
        "start_seed": row["start_seed"], "audit_seeds": list(row["audit_seeds"]),
        "roster_arm_order": list(row["arm_order"]), "campaign_dir": str(cdir),
        "chunk_dir": str(root / "chunk"), "search_root": str(root),
        "final_snapshot": str(final_path),
        "final_snapshot_sha256": hashlib.sha256(final_bytes).hexdigest(),
        "ledger_sha256": hashlib.sha256(ledger_bytes).hexdigest(),
        "early_final_error": None, "metric_name": "val_score", "routing": {},
        "limits": None, "divergent_runs": 0, "history_entries": 1,
        "history_sha256": hashlib.sha256(b"").hexdigest(), "cap_stop": True,
        "sidecar_calls_attempted": 0, "fallback_calls": 0,
        "non_context_overflow_errors": 0, "proposer_errors": 0,
        "fallback_rule": {"action": "continue", "endpoint_status": "OK"},
        "endpoint_status": "OK", "search_semantics": "synthetic",
        "completed_utc": "2026-12-19T00:00:00Z", "binding": {}, "ended_on": "worker_runs",
    }
    (root / "terminal.json").write_text(json.dumps(term), encoding="utf-8")
    return term


def _audit_context(tmp_path, monkeypatch):
    row = _roster_row()
    unit_id = row["campaign_id"]
    attempt_id = f"{unit_id}__a01"
    unit_root = tmp_path / "unit"
    unit_root.mkdir()
    policy = AI.PathPolicy(permitted_read_roots=[unit_root, tmp_path],
                           permitted_write_roots=[unit_root, tmp_path])
    consumers = CS.B4FConsumerBoundary(
        admission_unit_id=unit_id, attempt_id=attempt_id,
        unit_root=unit_root, policy=policy)
    consumers.prepare_roots()
    consumers.terminal_seals = {}
    for arm in ("K", "P", "L", "X"):
        term = _write_valid_arm_10(unit_root, row, attempt_id, arm)
        consumers.terminal_seals[arm] = BA.terminal_digest(term)

    def fake_load_snapshot(path, **kwargs):
        return {"ended_on": "worker_runs",
                "start_config": {"train.py": "start"},
                "incumbent_config": {"train.py": "final"},
                "last_kept_trial_index": 0,
                "config_sha256": "x" * 64}

    monkeypatch.setattr(E.G6, "load_snapshot", fake_load_snapshot)
    return consumers, unit_root, attempt_id, row


def test_always_passing_probe_plus_real_failure_after_fit_is_not_environment_refusal(
        tmp_path, monkeypatch):
    """B9: a probe that always passes cannot manufacture an
    environment_refusal when the actual audit environment fails after a fit
    has been charged; the fit is retained and no refusal receipt is written."""
    consumers, unit_root, attempt_id, row = _audit_context(tmp_path, monkeypatch)

    def failing_runner(node, files, seeds):
        raise G.B4FEnvironmentRefusal("environment disappeared after fit started")

    charged = []
    cfg = {
        "schema": E.EXECUTOR_SCHEMA,
        "roster_row": row,
        "audit_runner": failing_runner,
        "audit_environment_probe": lambda: {"ok": True},
    }
    result = E.audit_executor(
        unit_id=row["campaign_id"], attempt_id=attempt_id,
        attempt_root=unit_root, consumers=consumers,
        audit_fit=lambda **kwargs: charged.append(dict(kwargs)),
        limits=None, executor_config=cfg)
    assert len(charged) == 1, "the real post-probe failure must follow its charged fit"
    assert result["fits"] == 1
    refusal = unit_root / "audits" / f"environment-refusal-{attempt_id}.json"
    assert not refusal.exists(), (
        "a failure after a fit/label read must not be recorded as environment_refusal")
    assert result["arm_statuses"]["K"] != "COMPLETE"


def test_environment_refusal_after_fit_is_not_settled_as_environment_refusal(
        tmp_path):
    """B9/retry: if a runner audit path raises B4FEnvironmentRefusal after a
    fit was charged, the unit settles interrupted (not environment_refusal)
    and cannot take the single environment_refusal retry."""
    runner = BR.B4FUnitRunner(**_runner_kwargs(
        tmp_path,
        executor_config=_executor_config(audit_environment_probe=lambda: {"ok": True})))

    def refuse_after_fit(**kwargs):
        kwargs["audit_fit"](cpu_seconds=1.0)
        raise G.B4FEnvironmentRefusal("synthetic post-fit environment refusal")

    runner.admit(
        host_free_bytes={"c03-001-175.gridka.de": 20 * G.GIB},
        host_free_entries={"c03-001-175.gridka.de": 2_000_000},
        now=time.monotonic(), acquired_at=time.monotonic())
    with pytest.raises(BR.B4FRunnerError):
        runner.execute(audit_executor=refuse_after_fit)
    receipt = runner.audit_guard.terminal_receipt(runner.attempt_id)
    assert receipt is not None
    assert receipt["status"] == "interrupted"
    assert receipt["fits"] == 1
    with pytest.raises(G.B4FBudgetStop):
        runner.audit_guard.admit_unit(
            f"{runner.unit_id}__a02", 1000.0, seeds=SEEDS)


def test_prior_label_read_or_fit_refuses_environment_refusal_retry(tmp_path):
    """B9/retry: a prior attempt with a consumed fit or label_read=True cannot
    be retried even if its terminal status was recorded environment_refusal."""
    state = tmp_path / "audit.json"
    uid1 = "openml_climate__s11300005__a01"
    guard = G.B4FAuditGuard(state)
    res = guard.admit_unit(uid1, 100.0, seeds=SEEDS)
    consumption = Path(res["consumption_record"])
    rec = json.loads(consumption.read_text())
    rec["label_read"] = True
    rec["fits_charged"] = 0
    consumption.write_text(json.dumps(rec), encoding="utf-8")
    guard.settle_unit(uid1, status="environment_refusal")
    reloaded = G.B4FAuditGuard(state)
    with pytest.raises(G.B4FBudgetStop):
        reloaded.admit_unit(
            "openml_climate__s11300005__a02", 101.0, seeds=SEEDS)
