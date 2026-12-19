"""Local/20261219-80 addendum 9 adversarial tests for the §4F executor fixes at 5a68f3cf8.

Synthetic CPU-only tests: no launch, GPU, lease, real campaign, model call, data
read or protected read.  They re-check B1-B10/M1 on the changed paths and add
reproducers for the remaining binding gaps found in review.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from r1.c3 import b4f_consumers as CS
from r1.c3 import b4f_contracts as C
from r1.c3 import b4f_executor as E
from r1.c3 import b4f_roster as R
from r1.c3 import b4f_runner as BR
from r1.c3 import d3c_audit_isolation as AI
from r1.c3.d3 import adapter as A
from r1.harness import import_harness
from tools import b4f_job_wrapper as W

HARNESS = import_harness()
REPO = Path(__file__).resolve().parents[2]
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


def _proposer_manifest(row):
    return {
        "proposer": dict(C.EXPECTED_PROPOSER_SETTINGS),
        "arms": {arm: {
            "proposer": dict(C.EXPECTED_PROPOSER_SETTINGS),
            "state_reset": {
                "state_id": f"{row['campaign_id']}:{arm}",
                "cache_id": f"{row['campaign_id']}:{arm}:cache",
                "fresh_service_state": True,
                "shared_conversation": False,
                "shared_cache": False,
                "fresh_start": arm == row["arm_order"][0],
                "reset_before_arm": True,
                "reset_after_previous_arm": True,
            },
        } for arm in row["arm_order"]},
    }


def _context(tmp_path, *, metric_override=None):
    row = _roster_row()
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
        "harness_root": str(HARNESS), "base_dir": str(REPO), "apply_env": False,
        "sidecar": {"urls": {"K": "http://127.0.0.1:9", "P": "http://127.0.0.1:9"}},
    }
    return consumers, cfg, row, attempt_id


def _fake_run_chunk(tmp_path, *, metric_name="val_score", events_rows=None):
    def fake(spec, chunk_dir, factory, *, manifest, observed):
        cdir = Path(chunk_dir) / "campaigns" / spec.instance_id(spec.instance_seeds[0])
        (cdir / "snapshots").mkdir(parents=True)
        final = {"ended_on": "worker_runs", "w": 20,
                 "start_config": {"train.py": "start"},
                 "incumbent_config": {"train.py": "final"}}
        (cdir / "snapshots" / "final.json").write_text(json.dumps(final), encoding="utf-8")
        ledger_rows = [{"budget_index": 0, "decision": "kept",
                        "parsed_metrics": {metric_name: 0.9, "val_score": 0.1,
                                           "val_auc": 0.2}}]
        (cdir / "ledger.jsonl").write_text(
            "".join(json.dumps(r) + "\n" for r in ledger_rows), encoding="utf-8")
        if events_rows is not None:
            (cdir / "events.jsonl").write_text(
                "".join(json.dumps(r) + "\n" for r in events_rows), encoding="utf-8")
        return {"campaigns": 1}
    return fake


def _launch_config(tmp_path):
    return {
        "unit_id": "digits_mlp__s11300001",
        "attempt_id": "digits_mlp__s11300001__a01",
        "host": "c03-001-175.gridka.de",
        "card": "GPU-test-0001",
        "attempt_root": str(tmp_path / "attempt"),
        "heartbeat_path": str(tmp_path / "heartbeat.json"),
        "host_free_bytes": {}, "host_free_entries": {},
        "refit_state_path": str(tmp_path / "refit.json"),
        "audit_state_path": str(tmp_path / "audit.json"),
        "weight_gate_state_path": str(tmp_path / "gate.json"),
        "arm_executor": "r1.c3.b4f_executor:arm_executor",
        "audit_executor": "r1.c3.b4f_executor:audit_executor",
    }


def test_wrapper_refuses_launch_without_executor_config(tmp_path):
    """M1: a launch binding with no executor_config cannot establish the
    required proposer_manifest; the wrapper must refuse it, not pass None to
    the runner where the manifest requirement is skipped."""
    cfg = _launch_config(tmp_path)
    with pytest.raises(W.B4FLaunchBindingError, match="executor_config"):
        W.B4FJobWrapper(
            cfg,
            release_primary=lambda unit, reason: {"released": True},
            release_fallback=lambda unit, reason: {"released": True})


def test_launch_binding_requires_environment_refusal_producer(tmp_path):
    """B9: the environment_refusal retry path needs a bound pre-fit producer.
    A launch executor_config that supplies neither audit_environment_probe nor
    an audit_runner exposing environment_probe/preflight provides no producer
    and must be refused unless the binding records why no path can produce it."""
    row = _roster_row()
    def runner_fn(node, files, seeds):
        raise RuntimeError("worker interpreter missing before any fit")
    cfg = {
        "schema": E.EXECUTOR_SCHEMA,
        "roster_row": row,
        "proposer_manifest": _proposer_manifest(row),
        "audit_runner": runner_fn,
    }
    with pytest.raises((BR.B4FRunnerError, W.B4FLaunchBindingError), match="environment"):
        BR.B4FUnitRunner(
            unit_id=row["campaign_id"], attempt_id=f"{row['campaign_id']}__a01",
            host="c03-001-175.gridka.de", card="GPU-test-0001",
            attempt_root=tmp_path / "attempt", launch_root=tmp_path,
            roster_row=row,
            budget_state_path=tmp_path / "budget.json",
            storage_state_path=tmp_path / "storage.json",
            audit_state_path=tmp_path / "audit.json",
            weight_gate_state_path=tmp_path / "gate.json",
            release_primary=lambda unit, reason: {"released": True},
            release_fallback=lambda unit, reason: {"released": True},
            arm_executor=lambda **kwargs: None,
            audit_executor=lambda **kwargs: None,
            executor_config=cfg)


def test_arm_executor_reads_metric_from_registered_registry(tmp_path, monkeypatch):
    """B1: production arm_executor uses the registered metric, not a hardcoded
    val_score/val_auc mapping, even when a legacy metric is also present."""
    consumers, cfg, row, attempt_id = _context(tmp_path)
    monkeypatch.setattr(
        E.A, "load_registered_node",
        lambda task, repo_root=None: SimpleNamespace(metric_name="registered_metric_v9"))
    monkeypatch.setattr(E, "run_chunk",
                        _fake_run_chunk(tmp_path, metric_name="registered_metric_v9"))
    terminal = E.arm_executor(
        campaign_id=consumers.campaign_id("L"), arm="L", index=0, attempt_id=attempt_id,
        consumers=consumers, limits=None, refit_guard=None, executor_config=cfg)
    assert terminal["metric_name"] == "registered_metric_v9"
    history = [json.loads(line) for line in
               (Path(terminal["search_root"]) / "history.jsonl").read_text().splitlines()
               if line.strip()]
    assert history and history[0]["final_outcome"] == {"kind": "ok", "value": 0.9}


def test_arm_executor_refuses_unknown_or_metricless_registry_entry(tmp_path, monkeypatch):
    """B1: a missing/unknown registry entry or a spec without metric_name must
    refuse before any run_chunk call, never default to val_score."""
    consumers, cfg, row, attempt_id = _context(tmp_path)
    called = []
    monkeypatch.setattr(E, "run_chunk",
                        lambda *a, **k: called.append(True) or {"campaigns": 1})
    monkeypatch.setattr(E.A, "load_registered_node",
                        lambda task, repo_root=None: SimpleNamespace())
    with pytest.raises(E.B4FExecutorError, match="metric"):
        E.arm_executor(
            campaign_id=consumers.campaign_id("L"), arm="L", index=0, attempt_id=attempt_id,
            consumers=consumers, limits=None, refit_guard=None, executor_config=cfg)
    assert called == []
    monkeypatch.setattr(
        E.A, "load_registered_node",
        lambda task, repo_root=None: (_ for _ in ()).throw(KeyError("unknown node")))
    with pytest.raises(KeyError):
        E.arm_executor(
            campaign_id=consumers.campaign_id("L"), arm="L", index=0, attempt_id=attempt_id,
            consumers=consumers, limits=None, refit_guard=None, executor_config=cfg)
    assert called == []


def test_real_registry_metric_names_cover_all_roster_tasks():
    """B1: every §4F primary task resolves through the real registry."""
    for task in R.TASKS:
        spec = A.load_registered_node(task, repo_root=HARNESS)
        assert E._task_metric_name(task, HARNESS) == spec.metric_name
        assert spec.metric_name in {"val_score", "val_auc"}


def test_arm_executor_fallback_rule_reads_actual_event_stream(tmp_path, monkeypatch):
    """B4: the frozen rule runs on the campaign's real events.jsonl and a
    fallback STOP makes the arm endpoint MISSING."""
    consumers, cfg, row, attempt_id = _context(tmp_path)
    events = [
        {"event_type": "control_decision",
         "payload": {"detail": {"sidecar_compute_s": 0.01}}},
        {"event_type": "control_decision",
         "payload": {"detail": {"fallback": "prior_unavailable: ValueError"}}},
        {"event_type": "prior_unavailable",
         "payload": {"reason": "prior_unavailable: ValueError",
                     "error": "ValueError('HTTP 500')"}},
    ]
    monkeypatch.setattr(E, "run_chunk", _fake_run_chunk(tmp_path, events_rows=events))
    terminal = E.arm_executor(
        campaign_id=consumers.campaign_id("L"), arm="L", index=0, attempt_id=attempt_id,
        consumers=consumers, limits=None, refit_guard=None, executor_config=cfg)
    assert terminal["fallback_rule"]["action"] == "STOP"
    assert terminal["endpoint_status"] == "MISSING"
    assert terminal["status"] == "STOP"


def test_trace_steps_map_real_sealed_ledger_format(tmp_path):
    """B8: K/P traces are read from the wrapped ForecastLedger record format."""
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
    search_root = attempt_root / "search" / "K" / attempt_id
    ledger = search_root / "chunk" / "campaigns" / unit_id / "a4_ledger.jsonl"
    ledger.parent.mkdir(parents=True)
    record = {
        "prefix_sha256": "1" * 64, "proposal_sha256": "2" * 64,
        "charges": {"worker_runs_remaining": 19, "llm_calls_remaining": 79},
        "randomization": {"action_selected": "execute", "epoch": "E1"},
    }
    ledger.write_text(json.dumps({"seq": 0, "prev": "0" * 64,
                                  "record": record, "hash": "3" * 64}) + "\n",
                      encoding="utf-8")
    steps = E._trace_steps(consumers, "K", search_root, unit_id)
    assert steps == [{
        "pre_action_history_sha256": "1" * 64,
        "proposal_sha256": "2" * 64,
        "remaining": {"runs": 19, "calls": 79},
        "action": "execute",
        "epoch": "E1",
    }]
