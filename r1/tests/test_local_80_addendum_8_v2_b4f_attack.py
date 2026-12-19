"""Local/20261219-80 addendum 8 v2 adversarial tests for the §4F executors at 58b8a6fd7.

Versioned copy of addendum 8: a KEPT non-finite metric is now refused (not divergent),
and audit fixtures carry sealed COMPLETE terminals per addendum 48 semantics. Old file unchanged.

Synthetic CPU-only tests: no launch, GPU, lease, real campaign, model call, data
read or protected read.  They target the executor contract gaps found in review:
task metric name, cap_stop, early final snapshot, fallback rule, audit fit
charging and consumer read guards.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from r1.c3 import a4_campaign_runner as R4
from r1.c3 import b4f_analysis as BA
from r1.c3 import b4f_consumers as CS
from r1.c3 import b4f_contracts as C
from r1.c3 import b4f_executor as E
from r1.c3 import b4f_roster as R
from r1.c3 import d3c_audit_isolation as AI
from r1.c3.d3 import adapter as A
from r1.c3.d3 import audit as G6
from r1.harness import import_harness

REPO = Path(__file__).resolve().parents[2]
HARNESS = import_harness()
CONSTANTS = "docs/r1/reports/d3_g2_20261127/d3_constants.json"
NOISE = "results/r1/noise/D28_REPAIR_20261027/summary.json"
PREDECL = "docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261122.md"
SPLIT = "r1/c3/splits/c3_p3_split_v1.json"


def _sha_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _d3_doc():
    return {
        "schema": A.SCHEMA, "stage": "b", "campaign_model": "NVIDIA A100-PCIE-40GB",
        "campaign_model_source": {
            "path": "docs/r1/proposals/d3_design_20261126/D3_G1_G6_DESIGN_20261126.md",
            "sha256": "b" * 64},
        "proposer": {"model": "gemma4_31b", "alias": "gemma4_31b",
                     "base_url": "http://127.0.0.1:18087/v1", "model_sha256": "a" * 64,
                     "schema": "manager_proposal/v1", "temperature": 0.2, "thinking": False},
        "harness_commit": A.HARNESS_PIN,
        "constants": {"path": CONSTANTS, "sha256": _sha_file(REPO / CONSTANTS)},
        "noise": {"path": NOISE, "sha256": _sha_file(REPO / NOISE)},
        "predeclaration": {"path": PREDECL, "sha256": _sha_file(REPO / PREDECL)},
        "split": {"path": SPLIT, "sha256": _sha_file(REPO / SPLIT)},
        "W": 20, "llm_cap": 80, "trial_budget": 80, "memory_mode": "append_only_summary",
        "verify_runs": 2, "verify_seed_base": 20000, "verify_split_policy": "vary",
        "nodes": list(A.D3_NODES), "arms": ["A3", "A5"],
        "route": {"llama_server_sha256": "1" * 64},
    }


def _observed():
    return {"model": "NVIDIA A100-PCIE-40GB", "proposer_model": "gemma4_31b",
            "memory_check": "pass", "lease": True, "gpu_uuid": "GPU-test", "driver": "test",
            "memory_total": 40960, "memory_free": 39000, "other_processes_start": 0,
            "other_processes_end": 0, "request": "test", "scope": "test",
            "environment_freeze": "test", "host_class": "test", "lease_path": "/tmp/test.lock",
            "chunk_start_utc": "2026-12-19T00:00:00Z"}


def _arm_pins():
    return {
        "K": {"name": "Kev-Decision", "selector": "Kev-Decision", "learning_rate": 1e-4,
              "model": {"path": "/tmp/kev_decision-refit", "sha256": "a" * 64}},
        "P": {"name": "Kev-Pred", "selector": "Kev-Pred", "learning_rate": 3e-5,
              "model": {"path": "/tmp/kev_pred-refit", "sha256": "b" * 64}},
        "L": {"name": "fitted LADDER", "selector": "fitted LADDER",
              "constants": {"path": CONSTANTS, "sha256": R.LADDER_CONSTANTS_SHA256},
              "rule": R.LADDER_RULE},
        "X": {"name": "History-only", "selector": "History-only",
              "model": {"path": "/tmp/x_model.json", "sha256": R.X_MODEL_SHA256},
              "rule": R.X_RULE},
    }


def _roster_row(task="digits_mlp", start_seed=11300001):
    unit_id = f"{task}__s{start_seed}"
    return {
        "campaign_id": unit_id, "task": task, "start_seed": start_seed, "order": 0,
        "arm_order": ["L", "K", "P", "X"],
        "audit_seeds": list(range(11400001, 11400011)),
    }


def _context(tmp_path, *, task="digits_mlp", apply_env=False):
    row = _roster_row(task=task)
    unit_id = row["campaign_id"]
    attempt_id = f"{unit_id}__a01"
    unit_root = tmp_path / "unit"
    unit_root.mkdir()
    policy = AI.PathPolicy(permitted_read_roots=[unit_root, tmp_path],
                           permitted_write_roots=[unit_root, tmp_path])
    consumers = CS.B4FConsumerBoundary(
        admission_unit_id=unit_id, attempt_id=attempt_id, unit_root=unit_root, policy=policy)
    consumers.prepare_roots()
    cfg = {
        "schema": E.EXECUTOR_SCHEMA, "roster_row": row, "arm_pins": _arm_pins(),
        "d3_manifest": _d3_doc(), "observed": _observed(),
        "harness_root": str(HARNESS), "base_dir": str(REPO), "apply_env": apply_env,
        "sidecar": {"urls": {"K": "http://127.0.0.1:9", "P": "http://127.0.0.1:9"}},
    }
    return consumers, cfg, row, attempt_id


def _fake_run_chunk(tmp_path, *, ended_on="worker_runs",
                    rows=None):
    def fake(spec, chunk_dir, factory, *, manifest, observed):
        cdir = Path(chunk_dir) / "campaigns" / spec.instance_id(spec.instance_seeds[0])
        (cdir / "snapshots").mkdir(parents=True)
        final = {"ended_on": ended_on, "w": 20,
                 "start_config": {"train.py": "start"},
                 "incumbent_config": {"train.py": "final"}}
        (cdir / "snapshots" / "final.json").write_text(json.dumps(final), encoding="utf-8")
        ledger_rows = rows or [{"budget_index": 0, "decision": "kept",
                                "parsed_metrics": {"val_score": 0.9}}]
        (cdir / "ledger.jsonl").write_text(
            "".join(json.dumps(r) + "\n" for r in ledger_rows), encoding="utf-8")
        return {"campaigns": 1}
    return fake


def test_arm_terminal_entries_uses_task_metric_not_hardcoded_val_score(tmp_path):
    # Five of the seven §4F primary tasks report val_auc; a valid row must still carry ok.
    ledger = tmp_path / "ledger.jsonl"
    ledger.write_text(json.dumps({
        "budget_index": 0, "decision": "kept", "parsed_metrics": {"val_auc": 0.91},
    }) + "\n", encoding="utf-8")
    entries = E._arm_terminal_entries(ledger, campaign_id="b4f:K:u", attempt_id="u__a01")
    assert entries and entries[0].get("final_outcome") == {"kind": "ok", "value": 0.91}


def test_arm_terminal_entries_refuses_nonfinite_kept_task_metric(tmp_path):
    ledger = tmp_path / "ledger.jsonl"
    ledger.write_text('{"budget_index": 0, "decision": "kept", '
                      '"parsed_metrics": {"val_auc": NaN}}\n', encoding="utf-8")
    with pytest.raises(E.B4FExecutorError, match="KEPT"):
        E._arm_terminal_entries(ledger, campaign_id="b4f:K:u", attempt_id="u__a01",
                                metric_name="val_auc")
    # A non-kept non-finite row stays divergent, never a valid value.
    ledger.write_text('{"budget_index": 1, "decision": "discarded", '
                      '"parsed_metrics": {"val_auc": NaN}}\n', encoding="utf-8")
    entries = E._arm_terminal_entries(ledger, campaign_id="b4f:K:u", attempt_id="u__a01",
                                      metric_name="val_auc")
    assert entries and (entries[0].get("final_outcome") or {}).get("kind") == "divergent"


@pytest.mark.parametrize("ended_on", ["worker_runs", "llm_call_cap"])
def test_arm_cap_stop_true_for_both_legitimate_caps(tmp_path, monkeypatch, ended_on):
    consumers, cfg, row, attempt_id = _context(tmp_path)
    monkeypatch.setattr(E, "run_chunk", _fake_run_chunk(tmp_path, ended_on=ended_on))
    terminal = E.arm_executor(
        campaign_id=consumers.campaign_id("L"), arm="L", index=0, attempt_id=attempt_id,
        consumers=consumers, limits=None, refit_guard=None, executor_config=cfg)
    assert terminal["status"] == "COMPLETE"
    assert terminal["cap_stop"] is True, (
        f"ended_on={ended_on!r} is a legitimate cap stop but terminal cap_stop is false")


def test_arm_executor_writes_early_final_snapshot_on_infrastructure_stop(tmp_path, monkeypatch):
    consumers, cfg, row, attempt_id = _context(tmp_path)
    state_holder = {}
    final_written = []

    class FakeRecorder:
        count = 0
        start_config = {"train.py": "start"}

        def trial_configs(self):
            return []

        def write_final_live(self, **kwargs):
            final_written.append(kwargs)
            cdir = Path(kwargs["ledger_path"]).parent
            path = cdir / "snapshots" / "final.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({"ended_on": kwargs["ended_on"]}), encoding="utf-8")
            return "sha"

    def fake_make_factory(**kwargs):
        state_holder["runtime_state"] = kwargs["runtime_state"]

        def factory(spec, seed, campaign_dir, recorder):
            kwargs["runtime_state"]["recorder"] = FakeRecorder()
            kwargs["runtime_state"]["worker"] = None
            kwargs["runtime_state"]["node_spec"] = None
            return {}, lambda rec: "stop"
        return factory

    def fake_run_chunk(spec, chunk_dir, factory, *, manifest, observed):
        cdir = Path(chunk_dir) / "campaigns" / spec.instance_id(spec.instance_seeds[0])
        (cdir / "snapshots").mkdir(parents=True)
        factory(spec, spec.instance_seeds[0], cdir, None)
        raise E.SidecarLost("synthetic sidecar loss")

    monkeypatch.setattr(E, "_make_factory", fake_make_factory)
    monkeypatch.setattr(E, "run_chunk", fake_run_chunk)
    terminal = E.arm_executor(
        campaign_id=consumers.campaign_id("L"), arm="L", index=0, attempt_id=attempt_id,
        consumers=consumers, limits=None, refit_guard=None, executor_config=cfg)
    assert terminal["status"] == "INFRASTRUCTURE_STOP"
    final_path = Path(terminal["final_snapshot"])
    assert final_path.is_file(), (
        "the §4A terminal rule writes an early final snapshot on a non-COMPLETE status; "
        "the executor omitted _write_early_final")


def test_arm_executor_evaluates_frozen_fallback_rule(tmp_path, monkeypatch):
    consumers, cfg, row, attempt_id = _context(tmp_path)
    called = []
    original = C.B4FFallbackRule.evaluate

    def spy(cls, campaign_id, **kwargs):
        called.append(campaign_id)
        return original(campaign_id, **kwargs)

    monkeypatch.setattr(C.B4FFallbackRule, "evaluate", classmethod(spy))
    monkeypatch.setattr(E, "run_chunk", _fake_run_chunk(tmp_path))
    terminal = E.arm_executor(
        campaign_id=consumers.campaign_id("L"), arm="L", index=0, attempt_id=attempt_id,
        consumers=consumers, limits=None, refit_guard=None, executor_config=cfg)
    assert terminal["status"] == "COMPLETE"
    assert called, "executor never evaluated the frozen §4F sidecar fallback STOP rule"


def test_arm_executor_applies_proposer_environment_when_bound(tmp_path, monkeypatch):
    consumers, cfg, row, attempt_id = _context(tmp_path, apply_env=True)
    called = []
    monkeypatch.setattr(E.A, "apply_proposer_environment", lambda manifest: called.append(manifest))
    monkeypatch.setattr(E, "run_chunk", _fake_run_chunk(tmp_path))
    terminal = E.arm_executor(
        campaign_id=consumers.campaign_id("L"), arm="L", index=0, attempt_id=attempt_id,
        consumers=consumers, limits=None, refit_guard=None, executor_config=cfg)
    assert terminal["status"] == "COMPLETE"
    assert called, "executor_config.apply_env=True was ignored; proposer environment not bound"


def _write_valid_arm(attempt_root, row, attempt_id, arm):
    unit_id = row["campaign_id"]
    root = attempt_root / "search" / arm / attempt_id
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


def _audit_setup(tmp_path, monkeypatch, *, spy_read=False):
    row = _roster_row()
    unit_id = row["campaign_id"]
    attempt_id = f"{unit_id}__a01"
    attempt_root = tmp_path / "unit"
    attempt_root.mkdir()
    policy = AI.PathPolicy(permitted_read_roots=[attempt_root, tmp_path],
                           permitted_write_roots=[attempt_root, tmp_path])
    consumers = CS.B4FConsumerBoundary(
        admission_unit_id=unit_id, attempt_id=attempt_id, unit_root=attempt_root, policy=policy)
    consumers.prepare_roots()
    consumers.terminal_seals = {}
    read_calls = []
    if spy_read:
        original = consumers.audit_read_search

        def audit_read_search(campaign_id, path):
            read_calls.append((campaign_id, str(path)))
            return original(campaign_id, path)
        consumers.audit_read_search = audit_read_search
    for arm in R.ARMS:
        term = _write_valid_arm(attempt_root, row, attempt_id, arm)
        consumers.terminal_seals[arm] = BA.terminal_digest(term)

    def runner(node, files, seeds):
        return [G6.Run(seed=int(s), metric=1.0, run_sha256="a" * 64, cached=False)
                for s in seeds]

    def fake_load_snapshot(path, **kwargs):
        return {"ended_on": "worker_runs",
                "start_config": {"train.py": "start"},
                "incumbent_config": {"train.py": "final"},
                "last_kept_trial_index": 0,
                "config_sha256": "x" * 64}

    monkeypatch.setattr(E.G6, "load_snapshot", fake_load_snapshot)
    cfg = {"schema": E.EXECUTOR_SCHEMA, "roster_row": row, "audit_runner": runner}
    return consumers, attempt_root, attempt_id, cfg, read_calls


def test_audit_executor_charges_durable_guard_per_fit_via_audit_fit(tmp_path, monkeypatch):
    consumers, attempt_root, attempt_id, cfg, _ = _audit_setup(tmp_path, monkeypatch)
    charged = []

    def audit_fit(**kwargs):
        charged.append(dict(kwargs))
        return {}

    result = E.audit_executor(
        unit_id=consumers.admission_unit_id, attempt_id=attempt_id,
        attempt_root=attempt_root, consumers=consumers, audit_fit=audit_fit,
        limits=None, executor_config=cfg)
    assert len(charged) == 50, (
        f"the runner-supplied audit_fit callback must charge the durable B4FAuditGuard "
        f"before/at each fit; got {len(charged)} calls for {result.get('fits_started', 'unknown')} fits")


def test_audit_executor_calls_consumer_read_guard_for_search_snapshots(tmp_path, monkeypatch):
    consumers, attempt_root, attempt_id, cfg, read_calls = _audit_setup(
        tmp_path, monkeypatch, spy_read=True)
    E.audit_executor(
        unit_id=consumers.admission_unit_id, attempt_id=attempt_id,
        attempt_root=attempt_root, consumers=consumers, audit_fit=lambda **kw: {},
        limits=None, executor_config=cfg)
    assert read_calls, "audit_executor opened search snapshots directly without consumers.audit_read_search"
