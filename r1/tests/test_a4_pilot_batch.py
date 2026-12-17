"""Synthetic tests for the §4A pilot roster, batch driver, audit runner and blinded summary.

Covers local/20261216-12 and the local/20261216-14 driver repairs (memory phases, proposer
health/process binding and per-process hashing, separate first/retry allowances, lost-attempt
request counting, reconciliation and acknowledged STOP, harness pin, degenerate variance).
"""
from __future__ import annotations

import copy
import hashlib
import io
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest
from scipy import stats

from r1.c3 import a4_audit_plan as AP
from r1.c3 import a4_audit_runner as AR
from r1.c3 import a4_campaign_runner as R
from r1.c3 import a4_pair_check as PC
from r1.c3 import a4_pilot_batch as PB
from r1.c3 import a4_seed_roster as RS
from r1.c3 import a4_variance_summary as VS
from r1.c3.d3 import adapter as A
from r1.c3.d3 import audit as G6
from r1.c3.d3.snapshots import config_sha256

CONSTANTS = "docs/r1/reports/d3_g2_20261127/d3_constants.json"
NOISE = "results/r1/noise/D28_REPAIR_20261027/summary.json"
PREDECL = "docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261122.md"
SPLIT = "r1/c3/splits/c3_p3_split_v1.json"
REPO = Path(A.REPO)


def _sha(path: Path | str) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _write_roster(tmp_path: Path, roster: dict | None = None) -> tuple[Path, dict]:
    roster = roster or RS.build_roster()
    path = tmp_path / "roster.json"
    path.write_text(json.dumps(roster, indent=1, sort_keys=True) + "\n")
    return path, roster


def _pins_doc(tmp_path: Path, *, limits: dict | None = None) -> dict:
    x_model = tmp_path / "x_model.json"
    x_model.write_text("{}\n")
    donor_counts = tmp_path / "donor_counts.json"
    donor_counts.write_text('{"donor": 1}\n')
    folds = tmp_path / "folds.json"
    folds.write_text('{"folds": 1}\n')
    seed_registry = tmp_path / "seed_registry.json"
    seed_registry.write_text('{"seeds": 1}\n')
    model = tmp_path / "gemma.gguf"
    model.write_bytes(b"model-bytes")
    server = tmp_path / "llama-server"
    server.write_bytes(b"server-bytes")
    from r1.scripts.c3_env_replay import tree_digest
    cache_root = tmp_path / "data_cache_root"
    cache_trees = {}
    for node in ("openml_breast_w", "openml_climate", "openml_credit_approval",
                 "openml_ionosphere", "openml_sonar", "openml_wdbc"):
        d = cache_root / node / "data_cache"
        d.mkdir(parents=True, exist_ok=True)
        (d / "payload.csv").write_text(f"{node}\n", encoding="utf-8")
        cache_trees[node] = tree_digest(d)
    route_environment = {
        "python": "/opt/worker/bin/python3", "prefix": "/opt/worker",
        "packages": {"numpy": "2.4.4", "pandas": "3.0.3",
                     "scikit-learn": "1.8.0", "scipy": "1.17.1"},
        "package_list_sha256": "e" * 64,
    }
    limit_doc = {
        "pair_hours_first": 25.1, "pair_hours_retry": 2.5,
        "charged_runs_first": 2240, "charged_runs_retry": 224,
        "manager_requests_first": 8960, "manager_requests_retry": 896,
        "audit_fits": 2240, "audit_cpu_hours": 4.3,
        "bounded_pair_hours_per_campaign": 25.1 / 112, "max_attempts": 2,
    }
    if limits:
        limit_doc.update(limits)
    d3 = {
        "schema": A.SCHEMA, "stage": "b", "campaign_model": "NVIDIA L40S",
        "campaign_model_source": {
            "path": "docs/r1/proposals/d3_design_20261126/D3_G1_G6_DESIGN_20261126.md",
            "sha256": "b" * 64},
        "proposer": {"model": "gemma4_31b", "alias": "gemma4_31b",
                     "base_url": "http://127.0.0.1:18087/v1", "model_sha256": _sha(model),
                     "schema": "manager_proposal/v1", "temperature": 0.2, "thinking": False},
        "harness_commit": A.HARNESS_PIN,
        "constants": {"path": CONSTANTS, "sha256": _sha(REPO / CONSTANTS)},
        "noise": {"path": NOISE, "sha256": _sha(REPO / NOISE)},
        "predeclaration": {"path": PREDECL, "sha256": _sha(REPO / PREDECL)},
        "split": {"path": SPLIT, "sha256": _sha(REPO / SPLIT)},
        "W": 20, "llm_cap": 80, "trial_budget": 80, "memory_mode": "append_only_summary",
        "verify_runs": 2, "verify_seed_base": 20000, "verify_split_policy": "vary",
        "nodes": list(A.D3_NODES), "arms": ["A3", "A5"],
        "data_cache_root": str(cache_root),
        "route": {"llama_server_sha256": _sha(server), "environment": route_environment},
    }
    return {
        "schema": PB.PINS_SCHEMA,
        "code_commit": "c" * 40,
        "d3": d3,
        "audit_worker": {
            "worker_python": route_environment["python"],
            "worker_prefix": route_environment["prefix"],
            "worker_versions": dict(route_environment["packages"]),
            "package_list_sha256": route_environment["package_list_sha256"],
        },
        "audit_data_caches": {"root": str(cache_root), "tree_sha256": cache_trees},
        "audit_thread_vars": {
            "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
            "OPENBLAS_NUM_THREADS": "1", "NUMEXPR_NUM_THREADS": "1",
        },
        "a4_pins": {
            "sidecar": {"url": "http://127.0.0.1:18088", "expected_digest": "a" * 64},
            "x_model": {"path": str(x_model), "sha256": _sha(x_model)},
        },
        "runtime": {
            "proposer_model_path": str(model), "proposer_server_path": str(server),
            "sidecar_health_url": "http://127.0.0.1:18088/health",
            "proposer_health_url": "http://127.0.0.1:18087/health",
        },
        "memory": {
            "proposer_gpu_uuid": "GPU-proposer", "sidecar_gpu_uuid": "GPU-sidecar",
            "proposer_min_free_mib": 23608, "sidecar_min_free_mib": 11390,
            "proposer_running_min_free_mib": 2048, "sidecar_running_min_free_mib": 2048,
            "poll_seconds": 0.01,
        },
        "limits": limit_doc,
        "bindings": {
            "x_model": {"path": str(x_model), "sha256": _sha(x_model)},
            "donor_counts": {"path": str(donor_counts), "sha256": _sha(donor_counts)},
            "folds": {"path": str(folds), "sha256": _sha(folds)},
            "seed_registry": {"path": str(seed_registry), "sha256": _sha(seed_registry)},
        },
        "admissible_campaign_ids": [f"{row['campaign_id']}:{arm}"
                                    for row in RS.build_roster()["starts"]
                                    for arm in row["arm_order"]],
        "repo_root": str(REPO),
        "harness_root": str(tmp_path / "harness"),
        "observed_path": str(tmp_path / "observed.json"),
    }


def _write_pins(tmp_path: Path, *, limits: dict | None = None) -> tuple[Path, dict]:
    doc = _pins_doc(tmp_path, limits=limits)
    (tmp_path / "observed.json").write_text(json.dumps({"model": "NVIDIA L40S"}) + "\n")
    path = tmp_path / "pins.json"
    path.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    return path, doc


def _audit_args(plan, out):
    from r1.scripts.c3_env_replay import tree_digest
    tasks = sorted({str(r["node"]) for r in plan["campaigns"]})
    root = Path(out).parent / ("audit-cache-" + Path(out).name)
    tree = {}
    for node in [t for t in tasks if t.startswith("openml_")]:
        d = root / node / "data_cache"
        d.mkdir(parents=True, exist_ok=True)
        (d / "payload.csv").write_text(f"{node}\n", encoding="utf-8")
        tree[node] = tree_digest(d)
    if not tree:
        # Pins require non-empty OpenML tree; include a harmless entry.
        node = "openml_breast_w"
        d = root / node / "data_cache"
        d.mkdir(parents=True, exist_ok=True)
        (d / "payload.csv").write_text(f"{node}\n", encoding="utf-8")
        tree[node] = tree_digest(d)
    route_env = {
        "python": "/opt/worker/bin/python3", "prefix": "/opt/worker",
        "packages": {"numpy": "2.4.4", "pandas": "3.0.3",
                     "scikit-learn": "1.8.0", "scipy": "1.17.1"},
    }
    return {
        "audit_worker": {
            "worker_python": route_env["python"],
            "worker_prefix": route_env["prefix"],
            "worker_versions": dict(route_env["packages"]),
            "package_list_sha256": "e" * 64,
        },
        "audit_data_caches": {"root": str(root), "tree_sha256": tree},
        "audit_thread_vars": {
            "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
            "OPENBLAS_NUM_THREADS": "1", "NUMEXPR_NUM_THREADS": "1",
        },
        "route_environment": route_env,
    }


def _run_audit(plan, out, **kwargs):
    if not any(k in kwargs for k in ("pins", "audit_worker", "audit_data_caches",
                                     "audit_thread_vars")):
        kwargs.update(_audit_args(plan, out))
    return AR.run_audit_plan(plan, out, **kwargs)


def _batch(*args, **kwargs):
    kwargs.setdefault("job_id", "test-launcher-job")
    return PB.run_batch(*args, **kwargs)


# --------------------------------------------------------------------------- roster

def test_roster_counts_blocks_balance_digest_and_collision_refusal(tmp_path):
    roster = RS.build_roster()
    assert len(roster["starts"]) == 56
    assert roster["start_block"] == [11_000_001, 11_000_056]
    assert roster["audit_block"] == [11_200_001, 11_200_560]
    assert roster["confirmation_block"] == [11_100_001, 11_100_427]
    assert roster["audit_reserved_block"] == [11_200_001, 11_204_830]
    by_task: dict[str, list] = {}
    for row in roster["starts"]:
        assert len(row["audit_seeds"]) == 10
        by_task.setdefault(row["task"], []).append(row)
    assert list(by_task) == list(RS.TASKS)
    assert all(len(rows) == 8 for rows in by_task.values())
    assert all(sum(r["arm_order"] == ["F", "X"] for r in rows) == 4 for rows in by_task.values())
    assert RS.check_roster(roster)["verdict"] == "PASS"
    assert roster["roster_sha256"] == RS.build_roster()["roster_sha256"]
    with pytest.raises(RS.RosterError, match="collision"):
        RS.build_roster(start_base=3_000_001, audit_base=3_200_001,
                        confirmation_block=(3_100_001, 3_100_427))
    path = tmp_path / "roster.json"
    assert RS.main(["--out", str(path)]) == 0
    loaded = json.loads(path.read_text())
    assert loaded["roster_sha256"] == roster["roster_sha256"]
    assert RS.main(["--out", str(path)]) == 2
    tampered = copy.deepcopy(loaded)
    tampered["starts"][0]["arm_order"] = ["X", "F"] if loaded["starts"][0]["arm_order"] == ["F", "X"] else ["F", "X"]
    with pytest.raises(RS.RosterError, match="roster_sha256"):
        RS.check_roster(tampered)


# --------------------------------------------------------------------------- batch driver

def _fake_runner_factory(behaviour=None):
    calls: list[dict] = []
    counter = {"n": 0}

    def runner(manifest_path, attempt_dir, *, manifest_sha256, attempt, prior_terminal,
               observed, harness, repo_root, job_id=None, limits=None, prior_usage=None,
               pair_deadline=None):
        counter["n"] += 1
        doc = json.loads(Path(manifest_path).read_text())
        a4 = doc["a4"]
        campaign_id = a4["start"]["campaign_id"]
        arm = a4["arm"]
        calls.append({
            "manifest_path": str(manifest_path), "manifest_sha256": manifest_sha256,
            "attempt_dir": str(attempt_dir), "attempt": attempt,
            "prior_terminal": str(prior_terminal) if prior_terminal is not None else None,
            "campaign_id": campaign_id, "arm": arm, "arm_order": list(a4["arm_order"]),
            "observed": observed, "root_kind": str(repo_root),
            "job_id": job_id, "limits": limits, "prior_usage": prior_usage,
            "pair_deadline": pair_deadline,
        })
        override = None
        if behaviour is None:
            status, error = "COMPLETE", None
        else:
            result = behaviour(call_index=counter["n"], campaign_id=campaign_id,
                               arm=arm, attempt=attempt, prior_terminal=prior_terminal)
            if isinstance(result, dict):
                override = result
                status, error = result.get("status", "COMPLETE"), result.get("error")
            else:
                status, error = result
        counts = override or {}
        worker_runs = int(counts.get("worker_runs", 20 if status == "COMPLETE" else 0))
        llm_calls = int(counts.get("llm_calls", 80 if status == "COMPLETE" else 0))
        adir = Path(attempt_dir)
        adir.mkdir(parents=True, exist_ok=False)
        intent = {"schema": R.INTENT_SCHEMA, "status": "RUNNING",
                  "started_utc": "2026-12-16T10:00:00Z",
                  "campaign_id": campaign_id, "arm": arm, "attempt": attempt,
                  "manifest_sha256": manifest_sha256, "pid": 999999, "process_start_time": None,
                  "job_id": job_id or f"job-{campaign_id}-{arm}-{attempt}"}
        (adir / "intent.json").write_text(json.dumps(intent, indent=1, sort_keys=True) + "\n")
        chunk = adir / "chunk"
        chunk.mkdir()
        start_cfg = {"train.py": "X = 1\n"}
        start_sha = config_sha256(start_cfg)
        cdir = chunk / "campaigns" / campaign_id
        (cdir / "snapshots").mkdir(parents=True)
        (cdir / "snapshots" / "final.json").write_text(json.dumps({
            "schema": "r1_d3_snapshot/v1", "stage": "4a", "arm": arm,
            "node": a4["start"]["task"], "instance_id": campaign_id,
            "w": 0, "start_config": start_cfg,
            "config_sha256": start_sha, "final": True,
        }, indent=1, sort_keys=True) + "\n")
        a4_rows = [{"seq": seq, "prev": "0" * 64, "hash": "0" * 64,
                    "record": {"prefix_sha256": "1" * 64, "proposal_sha256": "2" * 64,
                               "charges": {"worker_runs_used": 0, "llm_calls_used": 0,
                                           "trial_index": 1},
                               "randomization": {"action_selected": "continue", "epoch": epoch,
                                                 "request_index": 1}}}
                   for seq, epoch in enumerate(("E0", "E1", "E2"))]
        (cdir / "a4_ledger.jsonl").write_text(
            "".join(json.dumps(row, sort_keys=True) + "\n" for row in a4_rows))
        trial_row = {"budget_index": 1, "campaign_id": campaign_id,
                     "decision": "kept",
                     "parsed_metrics": {"val_score": 0.5},
                     "execution_status": "success", "validity_status": "valid",
                     "failure_category": None,
                     "training_seed": int(a4["start"]["start_seed"]),
                     "extra": {"manager": {"scripted": {
                         "seed": int(a4["start"]["start_seed"]), "repetition": 0}}}}
        (cdir / "ledger.jsonl").write_text(json.dumps(trial_row, sort_keys=True) + "\n")
        summary = {"schema": "r1_d3_chunk_summary/v1", "worker_runs": worker_runs,
                   "llm_calls": llm_calls}
        raw_summary = (json.dumps(summary, indent=1, sort_keys=True) + "\n").encode()
        (chunk / "summary.json").write_bytes(raw_summary)
        counts_map = {
            "worker_runs": {"fake.worker_runs": 1, "summary.worker_runs": 1},
            "manager_requests": {"fake.llm_calls": 0, "summary.llm_calls": 0},
        }
        terminal = {
            "schema": R.TERMINAL_SCHEMA, "status": status,
            "retry_allowed": status == "INFRASTRUCTURE_STOP",
            "error": error if status != "INFRASTRUCTURE_STOP" or not error or error.startswith("SidecarLost")
                     else f"SidecarLost: {error}",
            "job_id": job_id or f"job-{campaign_id}-{arm}-{attempt}",
            "spending_reconciled": True,
            "spending": {"worker_runs": 1, "manager_requests": 0,
                         "counts": counts_map, "reconciled": True},
            "exposure": {"known": True, "source": "fake", "prompts_sent": 0,
                         "model_replies": 0, "worker_results": worker_runs,
                         "scientific_exposure": worker_runs, "scientific_access": bool(worker_runs)},
            "scientific_exposure": worker_runs, "scientific_access": bool(worker_runs),
            "stop_class": counts.get("stop_class", "service_lost" if status == "INFRASTRUCTURE_STOP" else "operational"),
            "manifest_sha256": manifest_sha256, "attempt": attempt,
            "arm": arm, "campaign_id": campaign_id,
            "task": a4["start"]["task"], "start_seed": int(a4["start"]["start_seed"]),
            "repetition": int(a4["start"].get("repetition", 0)),
            "verify_seed_base": int(doc["d3"]["verify_seed_base"]),
            "start_files_sha256": start_sha,
            "campaign_dir": str(cdir), "chunk_dir": str(chunk),
            "completed_utc": "2026-12-16T10:00:01Z",
            "records_written": worker_runs,
            "chunk_summary_sha256": hashlib.sha256(raw_summary).hexdigest(),
        }
        (adir / "terminal.json").write_text(json.dumps(terminal, indent=1, sort_keys=True) + "\n")
        return terminal

    runner.calls = calls
    return runner


def _patch_preconditions(monkeypatch):
    seen = {"checkout": 0, "harness": 0, "digests": 0, "memory": 0}

    def checkout(root, commit):
        seen["checkout"] += 1

    def harness(root, commit):
        seen["harness"] += 1

    def digests(pins, **kwargs):
        seen["digests"] += 1
        return {"proposer": {"pid": 1}, "sidecar_digest": "a" * 64}

    def memory(pins, **kwargs):
        seen["memory"] += 1
        return {"proposer_free_mib": 25000.0, "sidecar_free_mib": 15000.0, "waits": 0}

    monkeypatch.setattr(PB, "verify_checkout", checkout)
    monkeypatch.setattr(PB, "verify_harness", harness)
    monkeypatch.setattr(PB, "verify_runtime_digests", digests)
    monkeypatch.setattr(PB, "wait_for_memory", memory)
    return seen


def test_batch_dry_run_prints_plan_and_touches_nothing(tmp_path, monkeypatch):
    roster_path, roster = _write_roster(tmp_path)
    pins_path, _ = _write_pins(tmp_path)
    out = tmp_path / "batch-out"
    called = []
    monkeypatch.setattr(PB, "_load_observed", lambda *a, **k: called.append("observed"))
    plan = _batch(roster_path, pins_path, out, dry_run=True,
                        campaign_runner=lambda *a, **k: called.append("runner"))
    assert plan["dry_run"] is True and plan["campaigns"] == 112
    assert len(plan["manifests"]) == 112
    assert not out.exists() and not called
    for i in range(0, 112, 2):
        first, second = plan["manifests"][i], plan["manifests"][i + 1]
        assert first["campaign_id"] == second["campaign_id"]
        assert [first["arm"], second["arm"]] == first["arm_order"]
        assert second["arm_order"] == first["arm_order"]
        assert first["task"] == roster["starts"][i // 2]["task"]


def test_batch_cli_dry_run_touches_nothing(tmp_path, capsys):
    roster_path, _ = _write_roster(tmp_path)
    pins_path, _ = _write_pins(tmp_path)
    rc = PB.main(["--roster", str(roster_path), "--pins", str(pins_path), "--dry-run"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["dry_run"] is True and out["campaigns"] == 112
    assert not (tmp_path / "batch-out").exists()


def test_batch_runs_112_manifests_in_order_and_validates(tmp_path, monkeypatch):
    roster_path, roster = _write_roster(tmp_path)
    pins_path, _ = _write_pins(tmp_path)
    seen = _patch_preconditions(monkeypatch)
    runner = _fake_runner_factory()
    out = tmp_path / "batch"
    result = _batch(roster_path, pins_path, out, observed={"model": "NVIDIA L40S"},
                          campaign_runner=runner)
    assert result["status"] == "COMPLETE" and result["campaigns_completed"] == 112
    assert result["attempts_run"] == 112
    assert result["usage"]["charged_runs_first"] == 2240
    assert result["usage"]["manager_requests_first"] == 8960
    assert result["usage"]["charged_runs_retry"] == 0
    assert result["usage"]["manager_requests_retry"] == 0
    assert result["usage"]["audit_fits"] == 1680
    assert seen == {"checkout": 224, "harness": 224, "digests": 224, "memory": 112}
    assert len(runner.calls) == 112
    assert len(list((out / "manifests").glob("*.json"))) == 112
    for i in range(0, 112, 2):
        a, b = runner.calls[i], runner.calls[i + 1]
        assert a["campaign_id"] == b["campaign_id"] == roster["starts"][i // 2]["campaign_id"]
        assert [a["arm"], b["arm"]] == a["arm_order"] == b["arm_order"]
    for path in sorted((out / "manifests").glob("*.json")):
        doc = json.loads(path.read_text())
        info = R.validate_manifest(doc, base_dir=REPO, repo_root=REPO)
        assert info.arm in ("F", "X")
    assert len({c["manifest_sha256"] for c in runner.calls}) == 112
    assert (out / "batch_result.json").is_file()


def test_batch_retry_only_after_infrastructure_stop_and_resume(tmp_path, monkeypatch):
    roster_path, roster = _write_roster(tmp_path)
    pins_path, _ = _write_pins(tmp_path, limits={"charged_runs_first": 20})
    _patch_preconditions(monkeypatch)

    def behaviour(*, call_index, campaign_id, arm, attempt, prior_terminal):
        if call_index == 1 and attempt == 1:
            return "INFRASTRUCTURE_STOP", "SidecarLost: simulated proposer loss"
        return "COMPLETE", None

    runner1 = _fake_runner_factory(behaviour)
    out = tmp_path / "batch"
    result1 = _batch(roster_path, pins_path, out, observed={}, campaign_runner=runner1)
    assert result1["status"] == "LIMIT_STOP"
    assert result1["campaigns_completed"] == 2  # retry completion is charged only to the retry allowance
    assert [(c["attempt"], c["campaign_id"], c["arm"]) for c in runner1.calls] == [
        (1, roster["starts"][0]["campaign_id"], roster["starts"][0]["arm_order"][0]),
        (2, roster["starts"][0]["campaign_id"], roster["starts"][0]["arm_order"][0]),
        (1, roster["starts"][0]["campaign_id"], roster["starts"][0]["arm_order"][1]),
    ]
    first, retry = runner1.calls[0], runner1.calls[1]
    assert first["prior_terminal"] is None
    assert retry["prior_terminal"].endswith("attempt-01/terminal.json")
    assert retry["attempt_dir"] != first["attempt_dir"] and retry["attempt_dir"].endswith("attempt-02")
    assert retry["manifest_sha256"] == first["manifest_sha256"]
    assert runner1.calls[2]["prior_terminal"] is None
    pins2_path, _ = _write_pins(tmp_path, limits={"charged_runs_first": 2240})
    runner2 = _fake_runner_factory()
    result2 = _batch(roster_path, pins2_path, out, observed={}, campaign_runner=runner2,
                     pair_hours_before=0.0)
    assert result2["status"] == "COMPLETE" and result2["campaigns_completed"] == 112
    assert result2["attempts_run"] == 110
    assert all(c["attempt"] == 1 and c["prior_terminal"] is None for c in runner2.calls)
    assert runner2.calls[0]["campaign_id"] == roster["starts"][1]["campaign_id"]
    assert runner2.calls[0]["arm"] == roster["starts"][1]["arm_order"][0]


def test_batch_refuses_incomplete_attempt_before_rerun(tmp_path, monkeypatch):
    roster_path, roster = _write_roster(tmp_path)
    pins_path, _ = _write_pins(tmp_path)
    _patch_preconditions(monkeypatch)
    out = tmp_path / "batch"
    first = roster["starts"][0]
    incomplete = out / "attempts" / first["campaign_id"] / first["arm_order"][0] / "attempt-01"
    incomplete.mkdir(parents=True)
    (incomplete / "intent.json").write_text("{}\n")
    runner = _fake_runner_factory()
    result = _batch(roster_path, pins_path, out, observed={}, campaign_runner=runner,
                    pair_hours_before=0.0)
    assert result["status"] == "STOPPED" and "reconciliation" in result["stop_reason"]
    assert runner.calls == []


def test_batch_precondition_failure_prevents_runner(tmp_path, monkeypatch):
    roster_path, _ = _write_roster(tmp_path)
    pins_path, _ = _write_pins(tmp_path)
    _patch_preconditions(monkeypatch)
    monkeypatch.setattr(PB, "verify_checkout",
                        lambda root, commit: (_ for _ in ()).throw(PB.BatchError("tree dirty")))
    runner = _fake_runner_factory()
    result = _batch(roster_path, pins_path, tmp_path / "batch", observed={},
                          campaign_runner=runner)
    assert result["status"] == "STOPPED" and result["stop_reason"] == "precondition_refused"
    assert runner.calls == []


# ---- fault 1: service-start vs running memory floors

def test_wait_for_memory_uses_running_floor_with_services_loaded(tmp_path):
    doc = _pins_doc(tmp_path)
    # Service-start floors remain 23,608 / 11,390, but with both services loaded only 2,048 is needed.
    result = PB.wait_for_memory(doc, memory_probe=lambda: {"GPU-proposer": 10846.0, "GPU-sidecar": 9342.0},
                                sleep=lambda seconds: (_ for _ in ()).throw(AssertionError("slept")))
    assert result["waits"] == 0 and result["proposer_floor_mib"] == 2048.0
    assert result["sidecar_floor_mib"] == 2048.0
    sleeps: list[float] = []
    readings = [
        {"GPU-proposer": 2000.0, "GPU-sidecar": 12000.0},
        {"GPU-proposer": 24000.0, "GPU-sidecar": 12000.0},
    ]
    result2 = PB.wait_for_memory(doc, memory_probe=lambda: readings[min(len(sleeps), 1)],
                                 sleep=sleeps.append)
    assert result2["waits"] == 1 and sleeps == [0.01]


def test_batch_does_not_start_while_memory_is_low(tmp_path, monkeypatch):
    roster_path, roster = _write_roster(tmp_path)
    pins_path, _ = _write_pins(tmp_path, limits={"charged_runs_first": 20})
    for name in ("verify_checkout", "verify_harness", "verify_runtime_digests"):
        monkeypatch.setattr(PB, name, lambda *a, **k: None)
    readings = [
        {"GPU-proposer": 1000.0, "GPU-sidecar": 20000.0},
        {"GPU-proposer": 24000.0, "GPU-sidecar": 12000.0},
    ]
    seen_probes: list[int] = []
    sleeps: list[float] = []

    def probe():
        seen_probes.append(1)
        return readings[min(len(seen_probes) - 1, len(readings) - 1)]

    runner = _fake_runner_factory()
    result = _batch(
        roster_path, pins_path, tmp_path / "batch", observed={}, campaign_runner=runner,
        memory_probe=probe, sleep=sleeps.append,
    )
    assert result["status"] == "LIMIT_STOP" and len(runner.calls) == 1
    assert sleeps == [0.01] and len(seen_probes) == 2
    assert runner.calls[0]["campaign_id"] == roster["starts"][0]["campaign_id"]


# ---- fault 2: proposer health/process binding and per-process hashing

def _process_info(pins, *, pid=1234, start=99, exe=None, argv=None):
    server = pins["runtime"]["proposer_server_path"]
    model = pins["runtime"]["proposer_model_path"]
    return {"pid": pid, "start_time": start,
            "exe": exe if exe is not None else server,
            "argv": argv if argv is not None else [server, "-m", model, "--port", "18087"]}


def test_proposer_process_binding_health_and_hash_once_per_process(tmp_path, monkeypatch):
    pins_path, _ = _write_pins(tmp_path)
    pins, _, _ = PB.load_pins(pins_path)
    expected = pins["a4_pins"]["sidecar"]["expected_digest"]
    calls = {"model": 0, "server": 0}
    original = PB._sha256_file

    def counting_sha(path):
        p = Path(path)
        if p == Path(pins["runtime"]["proposer_model_path"]):
            calls["model"] += 1
        if p == Path(pins["runtime"]["proposer_server_path"]):
            calls["server"] += 1
        return original(p)

    monkeypatch.setattr(PB, "_sha256_file", counting_sha)
    cache: dict = {}
    args = dict(sidecar_probe=lambda url: expected, health_probe=lambda url: True,
                process_probe=lambda p: _process_info(p), digest_cache=cache)
    first = PB.verify_runtime_digests(pins, **args)
    second = PB.verify_runtime_digests(pins, **args)
    assert first["proposer"]["hashes_cached"] is False
    assert second["proposer"]["hashes_cached"] is True
    assert calls == {"model": 1, "server": 1}
    # A new server process identity hashes the files once more.
    PB.verify_runtime_digests(pins, sidecar_probe=lambda url: expected, health_probe=lambda url: True,
                              process_probe=lambda p: _process_info(p, pid=5678, start=100),
                              digest_cache=cache)
    assert calls == {"model": 2, "server": 2}
    with pytest.raises(PB.ProposerUnavailable, match="not ready"):
        PB.verify_runtime_digests(pins, sidecar_probe=lambda url: expected,
                                  health_probe=lambda url: False, process_probe=lambda p: _process_info(p),
                                  digest_cache={})
    with pytest.raises(PB.ProposerUnavailable, match="/proc"):
        PB.verify_runtime_digests(pins, sidecar_probe=lambda url: expected,
                                  health_probe=lambda url: True,
                                  process_probe=lambda p: _process_info(p, exe="/bin/other"),
                                  digest_cache={})
    with pytest.raises(PB.ProposerUnavailable, match="argv model"):
        PB.verify_runtime_digests(pins, sidecar_probe=lambda url: expected,
                                  health_probe=lambda url: True,
                                  process_probe=lambda p: _process_info(
                                      p, argv=[p["runtime"]["proposer_server_path"], "-m", "/wrong/model"]),
                                  digest_cache={})
    with pytest.raises(PB.BatchError, match="sidecar digest"):
        PB.verify_runtime_digests(pins, sidecar_probe=lambda url: "0" * 64,
                                  health_probe=lambda url: True, process_probe=lambda p: _process_info(p),
                                  digest_cache={})
    Path(pins["runtime"]["proposer_model_path"]).write_bytes(b"changed")
    with pytest.raises(PB.BatchError, match="proposer model sha256"):
        PB.verify_runtime_digests(pins, sidecar_probe=lambda url: expected,
                                  health_probe=lambda url: True, process_probe=lambda p: _process_info(p),
                                  digest_cache={})


def test_batch_waits_when_proposer_dies_between_campaigns(tmp_path, monkeypatch):
    roster_path, roster = _write_roster(tmp_path)
    pins_path, _ = _write_pins(tmp_path, limits={"charged_runs_first": 40})
    monkeypatch.setattr(PB, "verify_checkout", lambda *a, **k: None)
    monkeypatch.setattr(PB, "verify_harness", lambda *a, **k: None)
    monkeypatch.setattr(PB, "wait_for_memory", lambda *a, **k: {"waits": 0})
    state = {"digest_calls": 0, "runner_calls": 0}
    sleeps: list[float] = []

    def digests(pins, **kwargs):
        state["digest_calls"] += 1
        # First attempt (two digest checks: before/after memory) healthy; next attempt starts down.
        if state["digest_calls"] == 3:
            raise PB.ProposerUnavailable("proposer missing")
        return {"proposer": {"pid": 1}, "sidecar_digest": "a" * 64}

    monkeypatch.setattr(PB, "verify_runtime_digests", digests)

    def behaviour(*, call_index, campaign_id, arm, attempt, prior_terminal):
        state["runner_calls"] += 1
        return "COMPLETE", None

    runner = _fake_runner_factory(behaviour)
    result = _batch(roster_path, pins_path, tmp_path / "batch", observed={},
                          campaign_runner=runner, sleep=sleeps.append)
    # First campaign runs; then one wait for the dead proposer; then second campaign runs.
    assert result["status"] == "LIMIT_STOP"
    assert result["campaigns_completed"] == 2 and len(runner.calls) == 2
    assert sleeps == [0.01] and result["service_waits"] == 1
    assert runner.calls[0]["attempt_dir"] != runner.calls[1]["attempt_dir"]


# ---- fault 3: separate first-attempt and retry allowances

def test_retry_limits_do_not_block_first_attempts(tmp_path, monkeypatch):
    roster_path, _ = _write_roster(tmp_path)
    pins_path, _ = _write_pins(tmp_path, limits={"pair_hours_retry": 0.0,
                                                 "charged_runs_retry": 0,
                                                 "manager_requests_retry": 0,
                                                 "charged_runs_first": 20})
    _patch_preconditions(monkeypatch)
    runner = _fake_runner_factory()
    result = _batch(roster_path, pins_path, tmp_path / "batch", observed={},
                          campaign_runner=runner)
    assert len(runner.calls) == 1 and result["campaigns_completed"] == 1
    assert result["status"] == "LIMIT_STOP"
    assert result["usage"]["charged_runs_first"] == 20


def test_bounded_pair_hour_limit_refuses_next_campaign(tmp_path):
    pins_path, _ = _write_pins(tmp_path)
    pins, _, _ = PB.load_pins(pins_path)
    limits = pins["limits"]
    usage = {"pair_hours_first": 25.09, "pair_hours_retry": 0.0,
             "charged_runs_first": 0, "charged_runs_retry": 0,
             "manager_requests_first": 0, "manager_requests_retry": 0, "audit_fits": 0}
    assert PB._limit_stop_reason(usage, limits, 1) is not None
    usage["pair_hours_first"] = 24.8
    assert PB._limit_stop_reason(usage, limits, 1) is None
    # Retry-only limits bind retries only.
    usage_bad_retry = dict(usage, pair_hours_first=0.0, pair_hours_retry=2.4)
    assert PB._limit_stop_reason(usage_bad_retry, limits, 1) is None
    assert PB._limit_stop_reason(usage_bad_retry, limits, 2) is not None


def test_lost_five_run_attempt_does_not_refuse_last_campaign(tmp_path, monkeypatch):
    roster_path, _ = _write_roster(tmp_path)
    pins_path, _ = _write_pins(tmp_path)
    _patch_preconditions(monkeypatch)
    seen = {"lost": False}

    def behaviour(*, call_index, campaign_id, arm, attempt, prior_terminal):
        if not seen["lost"] and attempt == 1:
            seen["lost"] = True
            return {"status": "INFRASTRUCTURE_STOP", "error": "SidecarLost: lost attempt",
                    "worker_runs": 5, "llm_calls": 8}
        return "COMPLETE", None

    runner = _fake_runner_factory(behaviour)
    result = _batch(roster_path, pins_path, tmp_path / "batch", observed={},
                          campaign_runner=runner)
    assert result["status"] == "COMPLETE" and result["campaigns_completed"] == 112
    assert result["attempts_run"] == 113  # one lost first attempt plus one retry
    assert result["usage"]["charged_runs_first"] == 5 + 111 * 20
    assert result["usage"]["charged_runs_retry"] == 20
    assert result["usage"]["manager_requests_first"] == 8 + 111 * 80
    assert result["usage"]["manager_requests_retry"] == 80


# ---- fault 4: lost-attempt request accounting

def test_lost_attempt_counts_requests_from_events_and_caps_when_unreadable(tmp_path):
    entry = {"pid": 123, "process_start_time": None}

    def make_attempt(name: str, *, events: str | None, ledger: str | None):
        adir = tmp_path / name
        adir.mkdir()
        (adir / "intent.json").write_text(json.dumps({
            "schema": R.INTENT_SCHEMA, "started_utc": "2026-12-16T10:00:00Z",
            "campaign_id": "digits_mlp__s11000001", "arm": "F", "attempt": 1,
        }) + "\n")
        terminal = {"schema": R.TERMINAL_SCHEMA, "status": "INFRASTRUCTURE_STOP",
                    "retry_allowed": True, "attempt": 1, "completed_utc": "2026-12-16T10:00:10Z",
                    "records_written": 0}
        (adir / "terminal.json").write_text(json.dumps(terminal) + "\n")
        cdir = adir / "chunk" / "campaigns" / "digits_mlp__s11000001"
        cdir.mkdir(parents=True)
        if events is not None:
            (cdir / "events.jsonl").write_text(events)
        if ledger is not None:
            (cdir / "ledger.jsonl").write_text(ledger)
        return adir, terminal

    records = "\n".join(json.dumps({"worker_mode": "config_metric_worker",
                                    "extra": {}}) for _ in range(5)) + "\n"
    events = "\n".join([
        json.dumps({"event_type": "llm_call", "payload": {}}),
        json.dumps({"event_type": "llm_call", "payload": {}}),
        json.dumps({"event_type": "llm_call_failed", "payload": {}}),
        json.dumps({"event_type": "worker_finished", "payload": {}}),
    ]) + "\n"
    adir, terminal = make_attempt("good", events=events, ledger=records)
    notes: list[dict] = []
    part = PB._attempt_usage(adir, terminal, usage_notes=notes)
    assert part["manager_requests"] == 3 and part["requests_source"] == "events.llm_call"
    assert part["charged_runs"] == 5 and part["runs_source"] == "lost:runs.jsonl" or \
        part["runs_source"] == "lost:ledger.jsonl"
    assert notes == []
    bad_dir, bad_terminal = make_attempt("bad", events="{not json}\n", ledger=None)
    notes2: list[dict] = []
    bad = PB._attempt_usage(bad_dir, bad_terminal, usage_notes=notes2)
    assert bad["manager_requests"] == 80 and bad["requests_source"] == "cap_unreadable"
    assert notes2 and notes2[0]["manager_requests"] == 80 and "cap" in notes2[0]["reason"]


# ---- fault 5: reconciliation and acknowledged STOP

def test_reconcile_killed_attempt_and_retry(tmp_path, monkeypatch):
    roster_path, roster = _write_roster(tmp_path)
    pins_path, _ = _write_pins(tmp_path, limits={"charged_runs_first": 20})
    _patch_preconditions(monkeypatch)
    pins, _, _ = PB.load_pins(pins_path)
    roster = json.loads(roster_path.read_text())
    items = PB.build_plan(roster, pins, repo_root=REPO)
    first = items[0]
    out = tmp_path / "batch"
    adir = out / "attempts" / first["campaign_id"] / first["arm"] / "attempt-01"
    adir.mkdir(parents=True)
    dead = subprocess.Popen(["true"])
    dead_pid = dead.pid
    dead.wait()
    intent = {
        "schema": R.INTENT_SCHEMA, "status": "RUNNING", "out_dir": str(adir),
        "manifest_path": str(tmp_path / "unused.json"), "manifest_sha256": first["manifest_sha256"],
        "attempt": 1, "stage": R.STAGE, "arm": first["arm"], "campaign_id": first["campaign_id"],
        "task": first["task"], "start_seed": first["start_seed"], "repetition": 0,
        "started_utc": "2026-12-16T00:00:00Z", "pid": dead_pid, "process_start_time": None,
        "job_id": "launcher-killed-1",
    }
    (adir / "intent.json").write_text(json.dumps(intent, sort_keys=True) + "\n")
    cdir = adir / "chunk" / "campaigns" / first["campaign_id"]
    cdir.mkdir(parents=True)
    event_rows = [json.dumps({"event_type": "llm_call", "payload": {}}) for _ in range(2)]
    # The released loop logs every controller decision; the action ledger row follows it.
    event_rows.append(json.dumps({"event_type": "control_decision",
                                  "payload": {"epoch": "E1", "action": "continue"}}))
    event_rows.append(json.dumps({"event_type": "worker_started", "payload": {}}))
    event_rows += [json.dumps({"event_type": "worker_finished", "payload": {}}) for _ in range(20)]
    (cdir / "events.jsonl").write_text("\n".join(event_rows) + "\n")
    (cdir / "ledger.jsonl").write_text("".join(
        json.dumps({"worker_mode": "config_metric_worker", "extra": {}}) + "\n" for _ in range(20)))
    (cdir / "a4_ledger.jsonl").write_text(json.dumps(
        {"record": {"charges": {"llm_calls_used": 2, "worker_runs_used": 20}}}) + "\n")
    before = {p.relative_to(adir).as_posix(): _sha(p) for p in adir.rglob("*") if p.is_file()}
    # An alive/current process or a free-text reason cannot be reconciled.
    with pytest.raises(PB.BatchError, match="still alive"):
        PB.reconcile_attempt(adir, "process_lost", process_info=lambda pid: {"alive": True, "start_time": None})
    with pytest.raises(PB.BatchError, match="allowed code"):
        PB.reconcile_attempt(adir, "driver killed during first campaign")
    record = PB.reconcile_attempt(adir, "driver_killed")
    recon_path = adir.parent / "attempt-01.reconciliation.json"
    assert recon_path.is_file()
    assert record["schema"] == PB.RECON_SCHEMA and record["reason"] == "driver_killed"
    assert record["process"]["alive"] is False and record["file_digests"] == before
    assert record["last_event"]["event"]["event_type"] == "worker_finished"
    assert record["spending_reconciled"] is True
    prior = R.check_retry_allowed(recon_path, manifest_sha256=first["manifest_sha256"],
                                  attempt=2, max_attempts=2)
    assert prior["schema"] == PB.RECON_SCHEMA and prior["retry_allowed"] is True
    after = {p.relative_to(adir).as_posix(): _sha(p) for p in adir.rglob("*") if p.is_file()}
    assert after == before  # attempt directory untouched
    runner = _fake_runner_factory()
    result = _batch(roster_path, pins_path, out, observed={}, campaign_runner=runner,
                    pair_hours_before=0.0)
    assert len(runner.calls) == 1 and runner.calls[0]["attempt"] == 2
    assert runner.calls[0]["prior_terminal"] == str(recon_path)
    assert runner.calls[0]["campaign_id"] == first["campaign_id"]
    # Lost attempt's two events and 20 ledger runs were counted (not the 80 cap).
    assert result["usage_notes"] == []
    assert result["usage"]["manager_requests_first"] == 2
    assert result["usage"]["charged_runs_first"] == 20
    assert result["status"] == "LIMIT_STOP"


def test_acknowledged_campaign_stop_continues_next_pair_without_retry(tmp_path, monkeypatch):
    roster_path, roster = _write_roster(tmp_path)
    pins_path, _ = _write_pins(tmp_path, limits={"charged_runs_first": 20})
    _patch_preconditions(monkeypatch)

    def stop_first(*, call_index, campaign_id, arm, attempt, prior_terminal):
        if call_index == 1:
            return "STOP", "synthetic scientific stop"
        return "COMPLETE", None

    runner1 = _fake_runner_factory(stop_first)
    out = tmp_path / "batch"
    result1 = _batch(roster_path, pins_path, out, observed={}, campaign_runner=runner1)
    assert result1["status"] == "CAMPAIGN_STOP" and len(runner1.calls) == 1
    stopped_terminal = Path(runner1.calls[0]["attempt_dir"]) / "terminal.json"
    digest = _sha(stopped_terminal)
    # Without acknowledgement the batch halts at the same stop on resume.
    runner2 = _fake_runner_factory()
    result2 = _batch(roster_path, pins_path, out, observed={}, campaign_runner=runner2,
                     pair_hours_before=0.0)
    assert result2["status"] == "CAMPAIGN_STOP" and runner2.calls == []
    # With the exact terminal digest the stopped campaign stays a failure and is not retried;
    # the next pair runs.
    runner3 = _fake_runner_factory()
    result3 = _batch(roster_path, pins_path, out, observed={}, campaign_runner=runner3,
                     acknowledge_stop_digests=[digest], pair_hours_before=0.0)
    assert result3["campaigns_stopped"] == 1
    assert result3["acknowledged_stops"][0]["terminal_sha256"] == digest
    assert runner3.calls and runner3.calls[0]["campaign_id"] == roster["starts"][0]["campaign_id"]
    assert runner3.calls[0]["arm"] == roster["starts"][0]["arm_order"][1]
    assert not (out / "attempts" / roster["starts"][0]["campaign_id"] /
                roster["starts"][0]["arm_order"][0] / "attempt-02").exists()


def test_runtime_digest_check_and_sidecar_health_probe(tmp_path):
    pins_path, _ = _write_pins(tmp_path)
    pins, _, _ = PB.load_pins(pins_path)
    expected = pins["a4_pins"]["sidecar"]["expected_digest"]
    got = PB.verify_runtime_digests(pins, sidecar_probe=lambda url: expected,
                                    health_probe=lambda url: True,
                                    process_probe=lambda p: _process_info(p))
    assert got["sidecar_digest"] == expected
    with pytest.raises(PB.BatchError, match="sidecar digest"):
        PB.verify_runtime_digests(pins, sidecar_probe=lambda url: "0" * 64,
                                  health_probe=lambda url: True,
                                  process_probe=lambda p: _process_info(p))


def test_git_checkout_and_harness_verification(tmp_path):
    def git(repo, *args):
        return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()

    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init")
    git(repo, "config", "user.email", "test@example.invalid")
    git(repo, "config", "user.name", "test")
    (repo / "a.txt").write_text("a\n")
    git(repo, "add", "a.txt")
    git(repo, "commit", "-m", "one")
    head = git(repo, "rev-parse", "HEAD")
    PB.verify_checkout(repo, head)
    PB.verify_harness(repo, head)
    (repo / "a.txt").write_text("dirty\n")
    with pytest.raises(PB.BatchError, match="not clean"):
        PB.verify_checkout(repo, head)
    with pytest.raises(PB.BatchError, match="dirty"):
        PB.verify_harness(repo, head)
    with pytest.raises(PB.BatchError, match="differs"):
        PB.verify_checkout(repo, "0" * 40)


# --------------------------------------------------------------------------- audit runner

def _synthetic_plan(tmp_path: Path) -> dict:
    start_cfg = {"train.py": "X = 1\n"}
    final_f = {"train.py": "X = 2\n"}
    final_x = {"train.py": "X = 3\n"}
    seeds = [11_200_001 + i for i in range(10)]
    bind_dir = tmp_path / "bindings"
    bind_dir.mkdir(exist_ok=True)
    binding_paths = {}
    for name in ("x_model.json", "donor_counts.json", "folds.json", "seed_registry.json"):
        path = bind_dir / name
        path.write_text(f'{{"{name}": 1}}\n')
        binding_paths[name] = path
    bindings = {
        "x_model": {"path": str(binding_paths["x_model.json"]), "sha256": _sha(binding_paths["x_model.json"])},
        "donor_counts": {"path": str(binding_paths["donor_counts.json"]), "sha256": _sha(binding_paths["donor_counts.json"])},
        "folds": {"path": str(binding_paths["folds.json"]), "sha256": _sha(binding_paths["folds.json"])},
        "seed_registry": {"path": str(binding_paths["seed_registry.json"]), "sha256": _sha(binding_paths["seed_registry.json"])},
    }
    rows = []
    for arm, final in (("F", final_f), ("X", final_x)):
        cdir = tmp_path / "synthetic" / arm
        cdir.mkdir(parents=True, exist_ok=True)
        ledger = cdir / "a4_ledger.jsonl"
        shadow = cdir / "shadow.jsonl"
        ledger.write_text(f'{{"arm": "{arm}", "seq": 1}}\n')
        shadow.write_text(f'{{"arm": "{arm}", "seq": 1}}\n')
        rows.append({
            "campaign_dir": str(cdir),
            "attempt_dir": str(cdir / "attempt-01"),
            "manifest_path": str(cdir / "manifest.json"),
            "manifest_sha256": "f" * 64,
            "attempt": 1, "stage": R.STAGE, "arm": arm, "node": "digits_mlp",
            "start_seed": 11_000_001, "repetition": 0,
            "campaign_id": "digits_mlp__s11000001", "audit_seeds": seeds,
            "bindings": dict(bindings),
            "start_files_sha256": config_sha256(start_cfg),
            "prediction_ledger_sha256": _sha(ledger),
            "shadow_sha256": _sha(shadow),
            "configs": [
                {"role": "start", "config_sha256": config_sha256(start_cfg),
                 "seeds": seeds, "config": start_cfg},
                {"role": "final", "config_sha256": config_sha256(final),
                 "seeds": seeds, "config": final},
            ],
        })
    return {"schema": AP.SCHEMA, "k": AP.K, "campaign_count": 2,
            "audit_seeds_source": "manifest a4.audit_seeds (verbatim)",
            "campaigns": rows}


def _fake_audit_runner(calls, *, calls_path=None, fail_final_for=None):
    def runner(node, files, seeds):
        digest = config_sha256(files)
        row = [node, digest, list(seeds), files["train.py"]]
        calls.append(tuple(row[:3]) + (row[3],))
        if calls_path is not None:
            with Path(calls_path).open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(row, sort_keys=True) + "\n")
        if fail_final_for is not None and files["train.py"] == fail_final_for:
            raise G6.AuditFitFailed("synthetic audit failure")
        base = {"X = 1\n": 1.0, "X = 2\n": 2.5, "X = 3\n": 3.0}.get(files["train.py"], 0.0)
        return [G6.Run(seed=int(s), metric=base + 0.001 * int(s),
                       run_sha256=hashlib.sha256(f"{digest}:{s}".encode()).hexdigest())
                for s in seeds]
    return runner


def _read_calls(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def test_audit_runner_shares_start_once_and_records_only(tmp_path):
    calls: list = []
    calls_path = tmp_path / "calls.jsonl"
    plan = _synthetic_plan(tmp_path)
    sigma = {"digits_mlp": 0.5}
    records = _run_audit(plan, tmp_path / "audit", sigma_by_task=sigma,
                                runner=_fake_audit_runner(calls, calls_path=calls_path))
    assert records["status"] == "COMPLETE"
    assert len(records["starts"]) == 1 and len(records["campaigns"]) == 2
    call_rows = _read_calls(calls_path)
    start_calls = [c for c in call_rows if c[3] == "X = 1\n"]
    assert len(start_calls) == 10 and all(len(c[2]) == 1 for c in start_calls)
    assert [c[3] for c in call_rows] == (["X = 1\n"] * 10 + ["X = 2\n"] * 10 + ["X = 3\n"] * 10)
    for row in records["campaigns"]:
        assert row["status"] == "COMPLETE" and len(row["runs"]) == 10
        assert row["y_raw"] > 0 and row["Y"] == pytest.approx(row["y_raw"] / 0.5)
    out = tmp_path / "audit"
    assert (out / "audit_records.json").is_file() and (out / "SHA256SUMS").is_file()
    assert (out / "cache.jsonl").is_file()


def test_audit_runner_start_config_shared_and_unchanged_final_reuses_cache(tmp_path):
    calls: list = []
    calls_path = tmp_path / "calls-eq.jsonl"
    plan = _synthetic_plan(tmp_path)
    start_cfg = plan["campaigns"][0]["configs"][0]["config"]
    for row in plan["campaigns"]:
        final = row["configs"][1]
        final["config"] = copy.deepcopy(start_cfg)
        final["config_sha256"] = config_sha256(start_cfg)
        row["start_files_sha256"] = config_sha256(start_cfg)
    records = _run_audit(plan, tmp_path / "audit-eq", sigma_by_task={"digits_mlp": 0.5},
                                runner=_fake_audit_runner(calls, calls_path=calls_path))
    assert records["status"] == "COMPLETE"
    call_rows = _read_calls(calls_path)
    assert len(call_rows) == 10 and all(c[3] == "X = 1\n" for c in call_rows)
    assert all(row["y_raw"] == 0.0 and row["Y"] == 0.0 for row in records["campaigns"])


def test_audit_runner_records_missing_campaign_and_refuses_existing_output(tmp_path):
    calls: list = []
    plan = _synthetic_plan(tmp_path)
    records = _run_audit(plan, tmp_path / "audit-bad", sigma_by_task={"digits_mlp": 0.5},
                                runner=_fake_audit_runner(calls, fail_final_for="X = 3\n"))
    assert records["status"] == "INCOMPLETE"
    by_arm = {row["arm"]: row for row in records["campaigns"]}
    assert by_arm["F"]["status"] == "COMPLETE" and by_arm["X"]["status"] == "FAILED"
    assert records["failures"] and records["failures"][0]["arm"] == "X"
    assert records["failures"][0]["error"] == "AuditStop"
    assert by_arm["X"]["error"] == "AuditStop" and "synthetic audit failure" not in json.dumps(records)
    private = (tmp_path / "audit-bad" / "private_errors.jsonl").read_text()
    assert "synthetic audit failure" in private
    with pytest.raises(AR.AuditRunError, match="existing audit output"):
        _run_audit(plan, tmp_path / "audit-bad", sigma_by_task={"digits_mlp": 0.5},
                          runner=_fake_audit_runner([]))
    bad = _synthetic_plan(tmp_path)
    bad_start = {"train.py": "X = 9\n"}
    bad["campaigns"][1]["configs"][0]["config"] = bad_start
    bad["campaigns"][1]["configs"][0]["config_sha256"] = config_sha256(bad_start)
    bad["campaigns"][1]["start_files_sha256"] = config_sha256(bad_start)
    with pytest.raises(AR.AuditRunError, match="differ in seeds or start config"):
        AR.validate_plan(bad)


def test_audit_runner_harness_pin_is_verified_and_recorded(tmp_path):
    def git(repo, *args):
        return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()

    repo = tmp_path / "harness"
    repo.mkdir()
    git(repo, "init")
    git(repo, "config", "user.email", "test@example.invalid")
    git(repo, "config", "user.name", "test")
    (repo / "h.txt").write_text("h\n")
    git(repo, "add", "h.txt")
    git(repo, "commit", "-m", "h")
    head = git(repo, "rev-parse", "HEAD")
    assert AR.verify_harness(repo, head) == {"root": str(repo.resolve()), "commit": head,
                                             "clean": True, "pin": head}
    records = _run_audit(_synthetic_plan(tmp_path), tmp_path / "audit-pin",
                                sigma_by_task={"digits_mlp": 0.5},
                                runner=_fake_audit_runner([]), harness_root=repo,
                                harness_commit=head)
    assert records["harness"]["commit"] == head and records["harness"]["clean"] is True
    with pytest.raises(AR.AuditRunError, match="differs from pinned"):
        AR.verify_harness(repo, "0" * 40)
    (repo / "h.txt").write_text("dirty\n")
    with pytest.raises(AR.AuditRunError, match="dirty"):
        AR.verify_harness(repo, head)


def test_audit_runner_constants_sigma_and_cli_digest(tmp_path):
    constants = json.loads((REPO / CONSTANTS).read_text())
    sigma = AR.sigma_from_constants(constants, list(RS.TASKS))
    assert set(sigma) == set(RS.TASKS)
    assert all(v > 0 and math.isfinite(v) for v in sigma.values())
    plan = _synthetic_plan(tmp_path)
    plan_path = tmp_path / "plan.json"
    plan_path.write_text(json.dumps(plan, indent=1, sort_keys=True) + "\n")
    plan_sha = _sha(plan_path)
    loaded, actual = AR.load_plan(plan_path, plan_sha256=plan_sha)
    assert actual == plan_sha and loaded["schema"] == AP.SCHEMA
    with pytest.raises(AR.AuditRunError, match="plan sha256"):
        AR.load_plan(plan_path, plan_sha256="0" * 64)


# --------------------------------------------------------------------------- blinded variance summary

def _audit_records_for_variance() -> dict:
    seeds = [11_200_001 + i for i in range(10)]
    campaigns = []
    base = {
        "digits_mlp": ([5.0] * 8, [1.0, -1.0, 2.0, -2.0, 0.5, -0.5, 1.5, -1.5]),
        "openml_breast_w": ([1.0] * 8, [0.5, -0.5, 0.25, -0.25, 0.1, -0.1, 0.2, -0.2]),
        "openml_climate": ([2.0] * 8, [1.0, 2.0, -1.0, -2.0, 0.5, 1.5, -0.5, -1.5]),
        "openml_credit_approval": ([3.0] * 8, [0.2, -0.2, 0.4, -0.4, 0.6, -0.6, 0.8, -0.8]),
        "openml_ionosphere": ([4.0] * 8, [0.0, 0.5, -0.5, 1.0, -1.0, 1.5, -1.5, 0.25]),
        "openml_sonar": ([6.0] * 8, [-0.3, 0.3, -0.6, 0.6, -0.9, 0.9, 0.1, -0.1]),
        "tabular_mlp": ([7.0] * 8, [2.0, -2.0, 1.0, -1.0, 0.0, 0.5, -0.5, 1.5]),
    }
    for task, (xs, ds) in base.items():
        for i, (x, d) in enumerate(zip(xs, ds)):
            seed = 11_000_001 + list(RS.TASKS).index(task) * 8 + i
            for arm, y in (("F", x + d), ("X", x)):
                runs = [{"seed": s, "delta": y} for s in seeds]
                campaigns.append({
                    "campaign_id": f"{task}__s{seed}", "arm": arm, "node": task,
                    "start_seed": seed, "status": "COMPLETE", "Y": y, "y_raw": y,
                    "sigma_node": 1.0, "final_config_sha256": "b" * 64,
                    "start_config_sha256": "a" * 64, "runs": runs,
                })
    return {"schema": AR.SCHEMA, "status": "COMPLETE", "k": 10,
            "starts": [], "campaigns": campaigns, "failures": []}


def _set_arm_y(rec, y, *, start_metric=None):
    seeds = list(rec["audit_seeds"])
    start = 100.0 + (int(rec["start_seed"]) % 97) if start_metric is None else float(start_metric)
    rec["Y"] = float(y)
    rec["y_raw"] = float(y)
    rec["runs"] = [
        {"seed": s,
         "start": {"metric": start, "run_sha256": "c" * 64, "cached": False},
         "final": {"metric": start + float(y), "run_sha256": "d" * 64, "cached": False},
         "delta": float(y)}
        for s in seeds
    ]


def _roster_audit_records():
    records = _audit_records_for_variance()
    roster = RS.build_roster()
    seeds_by = {(row["task"], row["start_seed"]): row["audit_seeds"] for row in roster["starts"]}
    starts = []
    for row in roster["starts"]:
        seeds = list(row["audit_seeds"])
        starts.append({"node": row["task"], "start_seed": row["start_seed"],
                       "status": "COMPLETE", "config_sha256": "a" * 64,
                       "audit_seeds": seeds, "runs": []})
    for rec in records["campaigns"]:
        seeds = list(seeds_by[(rec["node"], rec["start_seed"])])
        rec["audit_seeds"] = seeds
        rec["start_config_sha256"] = "a" * 64
        rec["final_config_sha256"] = "b" * 64
        _set_arm_y(rec, rec["Y"])
    records["starts"] = starts
    return records, roster


def _build_summary_plan(records, roster):
    rows = []
    by_key = {(r["node"], int(r["start_seed"]), str(r["arm"])): r
              for r in records.get("campaigns", [])}
    for start in roster["starts"]:
        for arm in start["arm_order"]:
            rec = by_key.get((start["task"], int(start["start_seed"]), str(arm)))
            start_sha = rec.get("start_config_sha256") if rec else "a" * 64
            final_sha = rec.get("final_config_sha256") if rec else "b" * 64
            if not isinstance(start_sha, str) or len(start_sha) != 64:
                start_sha = "a" * 64
            if not isinstance(final_sha, str) or len(final_sha) != 64:
                final_sha = "b" * 64
            rows.append({
                "campaign_id": start["campaign_id"], "arm": str(arm),
                "node": start["task"], "start_seed": int(start["start_seed"]),
                "audit_seeds": list(start["audit_seeds"]),
                "start_files_sha256": start_sha,
                "configs": [
                    {"role": "start", "config_sha256": start_sha,
                     "seeds": list(start["audit_seeds"]),
                     "config": {"train.py": "X = 1\n"}},
                    {"role": "final", "config_sha256": final_sha,
                     "seeds": list(start["audit_seeds"]),
                     "config": {"train.py": "X = 2\n"}},
                ],
            })
    return {"schema": AP.SCHEMA, "k": AP.K, "campaign_count": len(rows),
            "audit_seeds_source": "manifest a4.audit_seeds (verbatim)",
            "campaigns": rows}


def _summary_context(tmp_path, records, roster, *, plan=None, tag="summary",
                     pins_constants_sha=None, plan_arg_sha=None, audits_arg_sha=None,
                     constants_arg_sha=None, sums_extra=None):
    import tempfile
    folder = Path(tempfile.mkdtemp(prefix=tag + "-", dir=str(tmp_path)))
    plan_doc = copy.deepcopy(plan) if plan is not None else _build_summary_plan(records, roster)
    plan_raw = (json.dumps(plan_doc, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    plan_sha = hashlib.sha256(plan_raw).hexdigest()
    records["plan_sha256"] = plan_sha
    records["plan_canonical_sha256"] = hashlib.sha256(
        json.dumps(plan_doc, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()
    audits_path = folder / "audit_records.json"
    raw = (json.dumps(records, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    audits_path.write_bytes(raw)
    audits_sha = hashlib.sha256(raw).hexdigest()
    sums = {"audit_records.json": audits_sha}
    if sums_extra:
        sums.update(sums_extra)
    sums_path = folder / "SHA256SUMS"
    sums_path.write_text("".join(f"{v}  {k}\n" for k, v in sorted(sums.items())), encoding="utf-8")
    plan_path = folder / "plan.json"
    plan_path.write_bytes(plan_raw)
    constants_doc = {"nodes": {task: {"sigma_node": 1.0} for task in RS.TASKS}}
    constants_path = folder / "constants.json"
    constants_path.write_text(json.dumps(constants_doc, indent=1, sort_keys=True) + "\n",
                              encoding="utf-8")
    constants_sha = hashlib.sha256(constants_path.read_bytes()).hexdigest()
    pins_doc = {"d3": {"constants": {"path": "constants.json",
                                     "sha256": pins_constants_sha or constants_sha},
                       "nodes": list(RS.TASKS)}}
    pins_path = folder / "pins.json"
    pins_path.write_text(json.dumps(pins_doc, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    roster_path = folder / "roster.json"
    roster_path.write_text(json.dumps(roster, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return {
        "plan": plan_doc, "plan_sha256": plan_sha,
        "audit_records_sha256": audits_sha, "audit_sums": sums,
        "constants": constants_doc, "constants_sha256": constants_sha, "pins": pins_doc,
        "files": {"audits": audits_path, "sums": sums_path, "plan": plan_path,
                  "constants": constants_path, "pins": pins_path, "roster": roster_path,
                  "folder": folder},
        "arg_shas": {"plan": plan_arg_sha or plan_sha,
                     "audits": audits_arg_sha or audits_sha,
                     "constants": constants_arg_sha or constants_sha},
    }


def _summary_kwargs(ctx):
    return {k: ctx[k] for k in ("plan", "plan_sha256", "audit_records_sha256",
                                "audit_sums", "constants", "constants_sha256", "pins")}


def _summary_cli_args(ctx, out, *, private=None):
    files, shas = ctx["files"], ctx["arg_shas"]
    args = ["--audits", str(files["audits"]), "--audit-sums", str(files["sums"]),
            "--roster", str(files["roster"]), "--plan", str(files["plan"]),
            "--plan-sha256", shas["plan"], "--constants", str(files["constants"]),
            "--constants-sha256", shas["constants"], "--pins", str(files["pins"]),
            "--out", str(out)]
    if private is not None:
        args.extend(["--private-errors", str(private)])
    return args


def _rewrite_summary_audits(ctx, records):
    files = ctx["files"]
    raw = (json.dumps(records, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    files["audits"].write_bytes(raw)
    sha = hashlib.sha256(raw).hexdigest()
    ctx["audit_records_sha256"] = sha
    ctx["audit_sums"]["audit_records.json"] = sha
    files["sums"].write_text("".join(f"{v}  {k}\n" for k, v in sorted(ctx["audit_sums"].items())),
                             encoding="utf-8")
    ctx["arg_shas"]["audits"] = sha


def test_variance_summary_centred_fields_and_planted_shift_invariance(tmp_path):
    records, roster = _roster_audit_records()
    ctx = _summary_context(tmp_path, records, roster)
    summary = VS.summarize_audits(records, roster, **_summary_kwargs(ctx))
    assert summary["status"] == "OK"
    assert summary["support_count"] == 56 and summary["failure_count"] == 0
    assert summary["pooled_df"] == 49 and len(summary["tasks"]) == 7
    assert summary["min_starts_per_task"] == 16 and summary["starts_per_task"] >= 16
    assert summary["starts_total"] == 7 * summary["starts_per_task"]
    assert summary["planning_power"] >= 0.80
    digits = next(row for row in summary["tasks"] if row["task"] == "digits_mlp")
    ds = [1.0, -1.0, 2.0, -2.0, 0.5, -0.5, 1.5, -1.5]
    mean = sum(ds) / len(ds)
    expected = sum((v - mean) ** 2 for v in ds) / (len(ds) - 1)
    assert digits["sample_variance"] == pytest.approx(round(expected, 8))
    assert digits["df"] == 7
    text = VS._canonical(summary).decode().lower()
    import re as _re
    for word in ("mean", "sign", "interval", "arm", "raw", "difference"):
        assert not _re.search(rf"\b{word}\b", text), word
    shifted = copy.deepcopy(records)
    for row in shifted["campaigns"]:
        if row["arm"] == "F":
            _set_arm_y(row, row["Y"] + 5.0)
    ctx2 = _summary_context(tmp_path, shifted, roster, plan=ctx["plan"], tag="shifted")
    out1, out2 = tmp_path / "summary1.json", tmp_path / "summary2.json"
    captured1, captured2 = io.StringIO(), io.StringIO()
    import contextlib
    with contextlib.redirect_stdout(captured1):
        assert VS.main(_summary_cli_args(ctx, out1)) == 0
    with contextlib.redirect_stdout(captured2):
        assert VS.main(_summary_cli_args(ctx2, out2)) == 0
    assert out1.read_bytes() == out2.read_bytes()
    assert captured1.getvalue() == captured2.getvalue()


def test_variance_summary_failure_support_and_degenerate_rows_no_n(tmp_path):
    records, roster = _roster_audit_records()
    ctx = _summary_context(tmp_path, records, roster)
    kwargs = _summary_kwargs(ctx)
    victim = next(r for r in records["campaigns"] if r["node"] == "digits_mlp" and r["arm"] == "X")
    victim["status"] = "FAILED"
    summary = VS.summarize_audits(records, roster, **kwargs)
    assert summary["status"] == "MISSING"
    assert summary["support_count"] == 55 and summary["failure_count"] == 1
    assert summary["upper_planning_sd"] is None and "sensitivity" not in summary
    digits = next(row for row in summary["tasks"] if row["task"] == "digits_mlp")
    assert digits["support_count"] == 7 and digits["failure_count"] == 1
    # Zero variance in one task with all arms present: DEGENERATE, no planning values.
    degenerate, roster2 = _roster_audit_records()
    ctx_d = _summary_context(tmp_path, degenerate, roster2, tag="degenerate")
    for row in degenerate["campaigns"]:
        if row["node"] == "digits_mlp":
            _set_arm_y(row, 5.0 if row["arm"] == "X" else 6.0)
    dsum = VS.summarize_audits(degenerate, roster2, **_summary_kwargs(ctx_d))
    assert dsum["status"] == "DEGENERATE" and len(dsum["tasks"]) == 7
    assert dsum["upper_planning_sd"] is None and "sensitivity" not in dsum
    assert "starts_total" not in dsum and "starts_per_task" not in dsum and "planning_power" not in dsum
    # Fewer than two pairs in one task: MISSING, all rows present, no planning values.
    sparse, roster3 = _roster_audit_records()
    ctx_s = _summary_context(tmp_path, sparse, roster3, tag="sparse")
    keep_pairs = 1
    for row in sparse["campaigns"]:
        if row["node"] == "openml_sonar" and row["start_seed"] >= 11_000_001 + 5 * 8 + keep_pairs:
            row["status"] = "FAILED"
    ssum = VS.summarize_audits(sparse, roster3, **_summary_kwargs(ctx_s))
    assert ssum["status"] == "MISSING" and len(ssum["tasks"]) == 7
    assert ssum["upper_planning_sd"] is None and "sensitivity" not in ssum
    assert "starts_total" not in ssum
    sonar = next(row for row in ssum["tasks"] if row["task"] == "openml_sonar")
    assert sonar["support_count"] == 1 and sonar["df"] == 0 and sonar["sample_variance"] is None
    # The degenerate summary is still writable by the CLI with its required inputs.
    _rewrite_summary_audits(ctx_d, degenerate)
    out = tmp_path / "degenerate_summary.json"
    assert VS.main(_summary_cli_args(ctx_d, out)) == 0
    assert json.loads(out.read_text())["status"] == "DEGENERATE"
    # The roster is required in the function and CLI (no silent fallback to N=350).
    with pytest.raises(VS.VarianceSummaryError, match="roster is required"):
        VS.summarize_audits(records, None, **kwargs)
    args = _summary_cli_args(ctx_d, tmp_path / "no-roster.json")
    i = args.index("--roster")
    with pytest.raises(SystemExit):
        VS.main(args[:i] + args[i + 2:])


def test_variance_summary_roster_missing_start_and_sensitive_no_n(tmp_path):
    records, roster = _roster_audit_records()
    ctx = _summary_context(tmp_path, records, roster)
    kwargs = _summary_kwargs(ctx)
    ok = VS.summarize_audits(records, roster, **kwargs)
    assert ok["status"] == "OK" and ok["assigned_arm_count"] == 112 and ok["missing_arm_count"] == 0
    vs = [row["sample_variance"] for row in ok["tasks"]]
    ds = [row["df"] for row in ok["tasks"]]
    expected_df = (sum(vs) ** 2) / sum((v * v) / d for v, d in zip(vs, ds))
    assert ok["support_count"] == 56
    assert ok["satterthwaite_df"] == pytest.approx(round(expected_df, 8))
    assert ok["sensitivity"]["largest_task_variance"]["task"] in RS.TASKS
    assert ok["sensitivity"]["leave_one_task_out_planning_sd"]["range"][0] is not None
    # An absent start disappears from campaigns AND starts: missingness must be reported, no N.
    victim = roster["starts"][0]
    bad = copy.deepcopy(records)
    bad["campaigns"] = [r for r in bad["campaigns"]
                        if not (r["node"] == victim["task"] and r["start_seed"] == victim["start_seed"])]
    bad["starts"] = [s for s in bad["starts"]
                     if not (s["node"] == victim["task"] and s["start_seed"] == victim["start_seed"])]
    out = VS.summarize_audits(bad, roster, **kwargs)
    assert out["status"] == "MISSING" and out["missing_arm_count"] == 2
    assert out["upper_planning_sd"] is None and "sensitivity" not in out
    assert "starts_total" not in out and "starts_per_task" not in out and "planning_power" not in out
    causes = out["missingness"]["by_task_arm_cause"][victim["task"]]
    assert causes["F"] == {"start_audit_absent": 1}
    assert causes["X"] == {"start_audit_absent": 1}
    # Pairwise variance formula (no explicit mean) and equal task weighting.
    ds = [1.0, -1.0, 2.0, -2.0, 0.5, -0.5, 1.5, -1.5]
    expected = sum((ds[i] - ds[j]) ** 2 for i in range(len(ds)) for j in range(i + 1, len(ds))) / (len(ds) * (len(ds) - 1))
    digits = next(row for row in ok["tasks"] if row["task"] == "digits_mlp")
    assert digits["sample_variance"] == pytest.approx(round(expected, 8))


def test_card24_summary_bound_to_sealed_audit_and_plan(tmp_path):
    records, roster = _roster_audit_records()
    ctx = _summary_context(tmp_path, records, roster)
    assert VS.summarize_audits(records, roster, **_summary_kwargs(ctx))["status"] == "OK"

    # Substituted final digest: counted missing with a code, no N.
    sub = copy.deepcopy(records)
    v = next(r for r in sub["campaigns"] if r["node"] == "digits_mlp" and r["arm"] == "F")
    v["final_config_sha256"] = "e" * 64
    s1 = VS.summarize_audits(sub, roster, **_summary_kwargs(ctx))
    assert s1["status"] == "MISSING" and s1["missing_arm_count"] == 1
    assert s1["missingness"]["by_task_arm_cause"]["digits_mlp"]["F"] == {"final_config_plan_mismatch": 1}

    # Sigma and Y rescaled together: sigma must equal the pinned constant.
    res = copy.deepcopy(records)
    v = next(r for r in res["campaigns"] if r["node"] == "digits_mlp" and r["arm"] == "X")
    v["sigma_node"] = 2.0
    v["Y"] = v["Y"] / 2.0
    v["y_raw"] = v["Y"]
    s2 = VS.summarize_audits(res, roster, **_summary_kwargs(ctx))
    assert s2["status"] == "MISSING" and s2["valid_arm_count"] == 111
    assert s2["missingness"]["by_task_arm_cause"]["digits_mlp"]["X"] == {"sigma_constant_mismatch": 1}

    # Finite delta that does not follow from the metrics: refused.
    bad = copy.deepcopy(records)
    v = next(r for r in bad["campaigns"] if r["node"] == "digits_mlp" and r["arm"] == "F")
    v["runs"][0]["delta"] = v["runs"][0]["delta"] + 1.0
    with pytest.raises(VS.VarianceSummaryError, match="divergent audit"):
        VS.summarize_audits(bad, roster, **_summary_kwargs(ctx))

    # Missing final metric: missing with a code, no N.
    miss = copy.deepcopy(records)
    v = next(r for r in miss["campaigns"] if r["node"] == "digits_mlp" and r["arm"] == "F")
    v["runs"][0]["final"].pop("metric")
    s3 = VS.summarize_audits(miss, roster, **_summary_kwargs(ctx))
    assert s3["status"] == "MISSING"
    assert s3["missingness"]["by_task_arm_cause"]["digits_mlp"]["F"] == {"missing_final_metric": 1}

    # Start measurements different between F and X of one start: both arms missing.
    diff = copy.deepcopy(records)
    task = roster["starts"][0]["task"]
    seed0 = roster["starts"][0]["start_seed"]
    v = next(r for r in diff["campaigns"] if r["node"] == task and r["start_seed"] == seed0 and r["arm"] == "F")
    for run in v["runs"]:
        run["start"]["metric"] += 10.0
        run["final"]["metric"] += 10.0
    s4 = VS.summarize_audits(diff, roster, **_summary_kwargs(ctx))
    assert s4["status"] == "MISSING" and s4["missing_arm_count"] == 2
    assert s4["missingness"]["by_task_arm_cause"][task]["F"] == {"start_measurement_mismatch": 1}
    assert s4["missingness"]["by_task_arm_cause"][task]["X"] == {"start_measurement_mismatch": 1}

    # Plan digest mismatch is refused before any summary.
    bad_plan = copy.deepcopy(records)
    bad_plan["plan_sha256"] = "0" * 64
    with pytest.raises(VS.VarianceSummaryError, match="plan digest"):
        VS.summarize_audits(bad_plan, roster, **_summary_kwargs(ctx))
    # Constants digest cap and pins binding are required.
    with pytest.raises(VS.VarianceSummaryError, match="constants pin"):
        VS.summarize_audits(records, roster, **{**_summary_kwargs(ctx),
                                                "pins": {"d3": {"constants": {"sha256": "0" * 64}}}})
    # Audit records SHA256SUMS binding is required.
    with pytest.raises(VS.VarianceSummaryError, match="audit sums"):
        VS.summarize_audits(records, roster, **{**_summary_kwargs(ctx),
                                                "audit_sums": {"audit_records.json": "0" * 64}})


def test_batch_first_pair_boundary_and_science_stop_decision(tmp_path, monkeypatch):
    roster_path, roster = _write_roster(tmp_path)
    first = roster["starts"][0]
    pins_path, pins_doc = _write_pins(tmp_path, limits={"audit_fits": 40})
    # First-pair pin file admits exactly the two manifest ids of the first start.
    admitted = [f"{first['campaign_id']}:{arm}" for arm in first["arm_order"]]
    pins_doc["admissible_campaign_ids"] = admitted
    pins_doc["first_pair_campaign_ids"] = admitted
    pins_path.write_text(json.dumps(pins_doc, indent=1, sort_keys=True) + "\n")
    _patch_preconditions(monkeypatch)
    runner = _fake_runner_factory()
    result = _batch(roster_path, pins_path, tmp_path / "batch-first", observed={},
                          campaign_runner=runner)
    assert result["status"] == "COMPLETE" and result["campaigns_total"] == 2
    assert len(runner.calls) == 2
    assert {c["campaign_id"] for c in runner.calls} == {first["campaign_id"]}
    # A first-pair pin without exactly two named campaign ids is refused.
    bad = dict(pins_doc, admissible_campaign_ids=admitted[:1], first_pair_campaign_ids=admitted[:1])
    bad_path = tmp_path / "bad-first-pair.json"
    bad_path.write_text(json.dumps(bad, indent=1, sort_keys=True) + "\n")
    with pytest.raises(PB.BatchError, match="two"):
        _batch(roster_path, bad_path, tmp_path / "bad", observed={}, campaign_runner=runner)


def test_batch_scientific_stop_requires_science_decision_and_generic_ack_refused(tmp_path, monkeypatch):
    roster_path, roster = _write_roster(tmp_path)
    pins_path, _ = _write_pins(tmp_path, limits={"charged_runs_first": 20})
    _patch_preconditions(monkeypatch)

    def stop_first(*, call_index, campaign_id, arm, attempt, prior_terminal):
        if call_index == 1:
            return {"status": "STOP", "error": "LimitHit", "stop_class": "limit_hit"}
        return "COMPLETE", None

    runner1 = _fake_runner_factory(stop_first)
    out = tmp_path / "batch-science"
    r1 = _batch(roster_path, pins_path, out, observed={}, campaign_runner=runner1)
    assert r1["status"] == "SCIENCE_STOP"
    terminal = Path(runner1.calls[0]["attempt_dir"]) / "terminal.json"
    digest = _sha(terminal)
    # Generic acknowledgment alone cannot release a scientific STOP.
    runner2 = _fake_runner_factory()
    r2 = _batch(roster_path, pins_path, out, observed={}, campaign_runner=runner2,
                acknowledge_stop_digests=[digest], pair_hours_before=0.0)
    assert r2["status"] == "SCIENCE_STOP" and runner2.calls == []
    # A Science decision file bound to the terminal digest releases it (campaign stays stopped).
    dec = tmp_path / "decision.json"
    dec.write_text(json.dumps({"schema": PB.SCIENCE_DECISION_SCHEMA, "terminal_sha256": digest,
                               "decision": "CONTINUE"}) + "\n")
    runner3 = _fake_runner_factory()
    r3 = _batch(roster_path, pins_path, out, observed={}, campaign_runner=runner3,
                science_decisions=[dec], pair_hours_before=0.0)
    assert r3["campaigns_stopped"] == 1 and r3["science_decisions"][0]["decision"] == "CONTINUE"
    assert runner3.calls and runner3.calls[0]["campaign_id"] == roster["starts"][0]["campaign_id"]


def _spending_record(worker_runs=20, manager_requests=0):
    return {"worker_runs": worker_runs, "manager_requests": manager_requests,
            "counts": {"worker_runs": {"a.worker_runs": worker_runs, "b.worker_runs": worker_runs},
                       "manager_requests": {"a.llm_calls": manager_requests, "b.llm_calls": manager_requests}},
            "reconciled": True}


def test_retry_admission_requires_cause_job_spending_and_cpu_admission_rule(tmp_path):
    manifest_sha = "f" * 64
    base = {"schema": R.TERMINAL_SCHEMA, "status": "INFRASTRUCTURE_STOP", "retry_allowed": True,
            "manifest_sha256": manifest_sha, "attempt": 1, "stop_class": "service_lost",
            "error": "SidecarLost", "job_id": "job-1", "spending_reconciled": True,
            "spending": _spending_record()}
    good = tmp_path / "good.json"
    good.write_text(json.dumps(base) + "\n")
    assert R.check_retry_allowed(good, manifest_sha256=manifest_sha, attempt=2, max_attempts=2)["job_id"] == "job-1"
    for missing_key in ("job_id", "spending_reconciled", "spending"):
        bad = dict(base)
        bad.pop(missing_key)
        p = tmp_path / f"bad-{missing_key}.json"
        p.write_text(json.dumps(bad) + "\n")
        with pytest.raises(R.RunnerError, match="job id|reconciled spending"):
            R.check_retry_allowed(p, manifest_sha256=manifest_sha, attempt=2, max_attempts=2)
    # Digest drift is not an infrastructure retry class; unknown text is scientific.
    for stop_class, error in (("digest_or_pin_drift", "x"), ("operational", "y"),
                              (R.DEFAULT_UNCLASSIFIED_STOP_CLASS, "KeyError: 'mapping'")):
        bad = dict(base, stop_class=stop_class, error=error)
        p = tmp_path / f"bad-class-{stop_class}.json"
        p.write_text(json.dumps(bad) + "\n")
        with pytest.raises(R.RunnerError, match="verified infrastructure stop class"):
            R.check_retry_allowed(p, manifest_sha256=manifest_sha, attempt=2, max_attempts=2)
    assert R.classify_stop_class("something nobody foresaw") == R.DEFAULT_UNCLASSIFIED_STOP_CLASS
    assert R.classify_stop_class("KeyError: 'mapping'") == R.DEFAULT_UNCLASSIFIED_STOP_CLASS
    assert R.classify_stop_class("F and X action inputs not equal before step 2") == R.DEFAULT_UNCLASSIFIED_STOP_CLASS
    assert R.classify_stop_class(R.ScienceStop("input_mismatch", "F and X action inputs not equal")) == "input_mismatch"
    cpu = {"schema": R.TERMINAL_SCHEMA, "status": "INFRASTRUCTURE_STOP", "retry_allowed": True,
           "manifest_sha256": manifest_sha, "attempt": 1, "stop_class": "cpu_admission_retry",
           "error": "CPUAdmissionRefusal", "job_id": "cpu-1", "spending_reconciled": True,
           "spending": _spending_record(0, 0),
           "scientific_exposure": 0, "scientific_access": False,
           "exposure": {"known": True, "source": "events.jsonl", "prompts_sent": 0,
                        "model_replies": 0, "worker_results": 0, "scientific_exposure": 0},
           "remaining_budget": {"cpu_minutes": 15}, "operation_bound_cpu_minutes": 10,
           "operation_key": "op-1", "retry_kind": "cpu_admission"}
    p = tmp_path / "cpu.json"
    p.write_text(json.dumps(cpu) + "\n")
    assert R.check_retry_allowed(p, manifest_sha256=manifest_sha, attempt=2, max_attempts=2)["operation_key"] == "op-1"
    for key, value, match in (
            ("scientific_exposure", 1, "zero exposure"),
            ("scientific_exposure", "unknown", "zero exposure"),
            ("_drop_exposure", None, "zero exposure"),
            ("remaining_budget", {"cpu_minutes": 9}, "below the operation bound"),
            ("remaining_budget", {}, "remaining budget or operation bound"),
            ("_drop_bound", None, "remaining budget or operation bound")):
        bad = dict(cpu)
        if key == "_drop_exposure":
            bad.pop("exposure")
        elif key == "_drop_bound":
            bad.pop("operation_bound_cpu_minutes")
        else:
            bad[key] = value
        p.write_text(json.dumps(bad) + "\n")
        with pytest.raises(R.RunnerError, match=match):
            R.check_retry_allowed(p, manifest_sha256=manifest_sha, attempt=2, max_attempts=2)


def test_batch_audit_cpu_and_actual_ceiling_refusal_and_outcome_blind_reconcile(tmp_path):
    pins_path, _ = _write_pins(tmp_path)
    pins, _, _ = PB.load_pins(pins_path)
    limits = pins["limits"]
    usage = {"pair_hours_first": 0.0, "pair_hours_retry": 0.0,
             "charged_runs_first": 0, "charged_runs_retry": 0,
             "manager_requests_first": 0, "manager_requests_retry": 0,
             "audit_fits": 0}
    assert PB._limit_stop_reason(usage, limits, 1) is None
    assert PB._limit_stop_reason(dict(usage, audit_fits=2230), limits, 1) is not None
    assert PB._limit_stop_reason(dict(usage, charged_runs_first=2221), limits, 1) is not None
    # Reconcile output is outcome-blind: reason is a code; only the event type is kept.
    adir = tmp_path / "killed"
    adir.mkdir()
    dead = subprocess.Popen(["true"]); dead.wait()
    (adir / "intent.json").write_text(json.dumps({
        "schema": R.INTENT_SCHEMA, "status": "RUNNING", "attempt": 1, "pid": dead.pid,
        "process_start_time": None, "campaign_id": "c", "arm": "F",
        "job_id": "launcher-killed-2"}) + "\n")
    ev = adir / "chunk" / "campaigns" / "c" / "events.jsonl"
    ev.parent.mkdir(parents=True)
    ev.write_text(json.dumps({"event_type": "worker_finished",
                              "payload": {"metric": 0.9, "gain": 0.4,
                                          "action_balance": 2, "incumbent_value": 0.8}}) + "\n")
    with pytest.raises(PB.BatchError, match="allowed code"):
        PB.reconcile_attempt(adir, "metric=0.9 gain=0.4 action=keep incumbent_value=0.8")
    rec = PB.reconcile_attempt(adir, "process_lost")
    text = json.dumps(rec).lower()
    for word in ("metric", "gain", "incumbent", "action_balance"):
        assert word not in text
    assert rec["last_event"]["event"]["event_type"] == "worker_finished"
    assert rec["spending_reconciled"] is False and rec["retry_allowed"] is False


def test_audit_plan_and_runner_refuse_missing_bindings(tmp_path):
    plan = _synthetic_plan(tmp_path)
    plan["campaigns"][0].pop("bindings")
    with pytest.raises(AR.AuditRunError, match="bindings"):
        AR.validate_plan(plan)
    plan2 = _synthetic_plan(tmp_path)
    plan2["campaigns"][1]["start_files_sha256"] = "e" * 64
    with pytest.raises(AR.AuditRunError, match="start-files digest"):
        AR.validate_plan(plan2)
    plan3 = _synthetic_plan(tmp_path)
    Path(plan3["campaigns"][0]["campaign_dir"], "a4_ledger.jsonl").write_text("tampered\n")
    with pytest.raises(AR.AuditRunError, match="a4_ledger"):
        _run_audit(plan3, tmp_path / "audit-tamper", sigma_by_task={"digits_mlp": 0.5},
                          runner=_fake_audit_runner([]))


# --------------------------------------------------------------------------- local/20261216-18 planted cases

def _campaign_observed(d3_doc: dict) -> dict:
    return {"model": d3_doc["campaign_model"], "proposer_model": d3_doc["proposer"]["model"],
            "memory_check": "pass", "lease": True, "gpu_uuid": "GPU-test", "driver": "test",
            "memory_total": 24564, "memory_free": 24000, "other_processes_start": 0,
            "other_processes_end": 0, "request": "test", "scope": "test",
            "environment_freeze": "test", "host_class": "test", "lease_path": "/tmp/test.lock",
            "chunk_start_utc": "2026-12-16T00:00:00Z"}


def _campaign_model_payload() -> dict:
    from r1.c3 import live_ablation as LA
    features = list(LA.X_BASE_FEATURES) + list(LA.X_MISSING_INDICATORS) + ["mode_is_second"]
    base = list(LA.X_BASE_FEATURES)
    y = [1.0 / 12.0] * 12
    return {
        "schema": LA.X_MODEL_SCHEMA, "mode": "reduced", "reason": "batch test",
        "features": features, "base_features": base,
        "modes": ["append_only_summary", "none"], "second_mode": "none",
        "k_neighbors": 20, "shrinkage": 10,
        "tasks": {"digits_mlp": {"means": [0.0] * len(base), "sds": [1.0] * len(base),
                                 "ids": ["r1"], "X": [[0.0] * len(features)], "Y": [y], "T": y}},
    }


def _campaign_tokenizers():
    from r1.c3.train.serialize import POOL
    tok = lambda text, **kwargs: {"input_ids": text.split()}
    return dict.fromkeys(POOL, tok)


def _prepare_real_batch_pins(tmp_path: Path, sidecar, monkeypatch, *, limits: dict | None = None):
    import socket
    from r1.c3.serve import FakeLoader, Pin, Sidecar, write_fake_pin
    monkeypatch.setattr(PB, "verify_checkout", lambda root, commit: None)
    monkeypatch.setattr(PB, "verify_harness", lambda root, commit: None)
    monkeypatch.setattr(PB, "verify_runtime_digests", lambda pins, **kw: {"proposer": {"pid": 1},
                                                                         "sidecar_digest": "a" * 64})
    monkeypatch.setattr(PB, "wait_for_memory", lambda pins, **kw: {"proposer_free_mib": 25000.0,
                                                                  "sidecar_free_mib": 15000.0, "waits": 0})
    roster_path, roster = _write_roster(tmp_path)
    doc = _pins_doc(tmp_path, limits=limits)
    x_model = tmp_path / "x_model.json"
    x_model.write_text(json.dumps(_campaign_model_payload(), sort_keys=True, separators=(",", ":")) + "\n")
    doc["a4_pins"]["x_model"] = {"path": str(x_model), "sha256": _sha(x_model)}
    doc["a4_pins"]["sidecar"] = {"url": sidecar[1], "expected_digest": sidecar[0].digest}
    doc["runtime"]["sidecar_health_url"] = sidecar[1].rstrip("/") + "/health"
    doc["bindings"]["x_model"] = {"path": str(x_model), "sha256": _sha(x_model)}
    pins_path = tmp_path / "pins-real.json"
    pins_path.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    return roster_path, roster, pins_path, doc


def _real_batch_runner(observed, *, manager_factory=None, calls=None):
    from r1.headroom.scripted_manager import ScriptedRandomManager
    from r1.tests.c3_campaign_fixtures import HARNESS, SeededConfigMetricWorker

    def runner(manifest_path, attempt_dir, **kw):
        if calls is not None:
            calls.append({**dict(kw), "manifest_path": str(manifest_path),
                          "attempt_dir": str(attempt_dir)})
        mf = manager_factory or (lambda m, s, r: ScriptedRandomManager("digits_mlp", seed=s, repetition=r))
        kw.pop("harness", None)
        return R.run_campaign_from_manifest(
            manifest_path, attempt_dir,
            worker_factory=lambda node, seed: SeededConfigMetricWorker(node),
            manager_factory=mf, tokenizers=_campaign_tokenizers(), harness=HARNESS,
            apply_env=False, **kw)
    return runner


def test_card18_batch_passes_job_id_and_limits_and_real_batch_runner(tmp_path, monkeypatch):
    from r1.c3.serve import FakeLoader, Pin, Sidecar, write_fake_pin
    import r1.tests.test_a4_campaign_runner as CT
    pin = Pin.load(write_fake_pin(tmp_path / "pin-batch"))
    sc = Sidecar(pin, FakeLoader({"default": CT.RAW}))
    url = sc.start()
    try:
        roster_path, roster, pins_path, doc = _prepare_real_batch_pins(
            tmp_path, (sc, url), monkeypatch,
            limits={"charged_runs_first": 20, "charged_runs_retry": 20,
                    "manager_requests_first": 80, "manager_requests_retry": 80,
                    "pair_hours_first": 0.2, "pair_hours_retry": 0.2,
                    "bounded_pair_hours_per_campaign": 0.01,
                    "audit_fits": 2240, "audit_cpu_hours": 4.3})
        monkeypatch.setattr(R, "SEARCH_RUN_LIMIT_S", 3600.0)
        calls = []
        observed = _campaign_observed(doc["d3"])
        out = tmp_path / "batch-real"
        result = PB.run_batch(
            roster_path, pins_path, out, job_id="launcher-batch-real-7",
            observed=observed, campaign_runner=_real_batch_runner(observed, calls=calls))
        assert result["status"] == "LIMIT_STOP" and result["campaigns_total"] == 112, result
        assert result["launcher_job_id"] == "launcher-batch-real-7"
        assert len(calls) == 1
        assert calls[0]["job_id"] == "launcher-batch-real-7"
        assert calls[0]["limits"] == doc["limits"]
        assert calls[0]["prior_usage"]["charged_runs_first"] == 0
        manifests = sorted((out / "manifests").glob("*.json"))
        assert manifests
        first_manifest = json.loads(manifests[0].read_text())
        assert "limits" not in first_manifest["a4"] and "usage" not in first_manifest["a4"]
        attempt = Path(calls[0]["attempt_dir"])
        terminal = json.loads((attempt / "terminal.json").read_text())
        assert terminal["job_id"] == "launcher-batch-real-7"
        assert terminal["status"] == "BUDGET_STOP"
        assert terminal["spending_reconciled"] == terminal["spending"]["reconciled"]
        assert terminal["exposure"]["known"] is True
        # Missing launcher id: no batch output directory is created.
        no_job = tmp_path / "batch-no-job"
        with pytest.raises(PB.BatchError, match="job_id"):
            PB.run_batch(roster_path, pins_path, no_job, observed=observed,
                         campaign_runner=_real_batch_runner(observed))
        assert not no_job.exists()
    finally:
        try:
            sc.stop()
        except Exception:
            pass


def test_card18_batch_unknown_stop_is_scientific_and_requires_science(tmp_path, monkeypatch):
    from r1.c3.serve import FakeLoader, Pin, Sidecar, write_fake_pin
    import r1.tests.test_a4_campaign_runner as CT
    pin = Pin.load(write_fake_pin(tmp_path / "pin-batch-stop"))
    sc = Sidecar(pin, FakeLoader({"default": CT.RAW}))
    url = sc.start()
    try:
        roster_path, roster, pins_path, doc = _prepare_real_batch_pins(tmp_path, (sc, url), monkeypatch)
        observed = _campaign_observed(doc["d3"])

        class KeyErrorManager:
            mode = "keyerror_manager"
            deterministic = True

            def propose_next_trial(self, status, memory_context, node_spec):
                raise KeyError("mapping")

        out = tmp_path / "batch-real-stop"
        first = PB.run_batch(
            roster_path, pins_path, out, job_id="launcher-batch-stop-1",
            observed=observed,
            campaign_runner=_real_batch_runner(
                observed, manager_factory=lambda m, s, r: KeyErrorManager()))
        assert first["status"] == "SCIENCE_STOP", first
        terminal = next((out / "attempts").rglob("attempt-01/terminal.json"))
        digest = _sha(terminal)
        terminal_doc = json.loads(terminal.read_text())
        assert terminal_doc["stop_class"] == R.DEFAULT_UNCLASSIFIED_STOP_CLASS
        second = PB.run_batch(
            roster_path, pins_path, out, job_id="launcher-batch-stop-2",
            observed=observed, acknowledge_stop_digests=[digest],
            pair_hours_before=0.0,
            campaign_runner=_real_batch_runner(observed))
        assert second["status"] == "SCIENCE_STOP"
        dec = tmp_path / "decision-card18.json"
        dec.write_text(json.dumps({"schema": PB.SCIENCE_DECISION_SCHEMA,
                                   "terminal_sha256": digest, "decision": "CONTINUE"}) + "\n")
        third = PB.run_batch(
            roster_path, pins_path, out, job_id="launcher-batch-stop-3",
            observed=observed, science_decisions=[dec],
            pair_hours_before=0.0,
            campaign_runner=_real_batch_runner(observed))
        assert third["campaigns_stopped"] == 1
        assert third["science_decisions"][0]["decision"] == "CONTINUE"
    finally:
        try:
            sc.stop()
        except Exception:
            pass


def _burning_audit_runner(*, seconds=0.5, in_child=False):
    def runner(node, files, seeds):
        digest = config_sha256(files)
        if in_child:
            code = (
                "import time\n"
                f"t = time.process_time()\n"
                f"while time.process_time() - t < {float(seconds)}:\n"
                "    pass\n"
            )
            subprocess.run([sys.executable, "-B", "-c", code], check=True)
        else:
            t = time.process_time()
            while time.process_time() - t < float(seconds):
                pass
        base = 1.0
        return [G6.Run(seed=int(s), metric=base + 0.001 * int(s),
                       run_sha256=hashlib.sha256(f"{digest}:{s}".encode()).hexdigest())
                for s in seeds]
    return runner


def test_card24_audit_cpu_fit_limit_direct_and_child_process(tmp_path, monkeypatch):
    monkeypatch.setattr(AR, "AUDIT_FIT_MIN_START_CPU_S", 0.0)  # seconds instead of hours
    plan = _synthetic_plan(tmp_path)
    for name, in_child in (("direct", False), ("child", True)):
        out = tmp_path / f"audit-cpu-{name}"
        records = _run_audit(
            plan, out, sigma_by_task={"digits_mlp": 0.5},
            runner=_burning_audit_runner(seconds=0.6, in_child=in_child),
            audit_cpu_hours_limit=0.2 / 3600.0)
        assert records["status"] == "BUDGET_STOP", records["status"]
        assert records["audit_fits"]["used"] == 1
        assert records["audit_fits"]["started_this_run"] == 1
        assert records["audit_cpu"]["stop"] is True
        used = records["audit_cpu"]["used_child_cpu_seconds"]
        assert 0.15 <= used <= 0.21, used
        state = json.loads((out / "audit_fits_state.json").read_text())
        assert state["fits_started"] == 1
        assert state["fits_limit"] == AR.planned_audit_fits(plan) == 30
        assert state["charged_cpu_seconds"] == pytest.approx(used, abs=1e-6)
        assert state["whole_audit_repeat_used"] is False
        assert records["failures"] and records["failures"][0]["error"] == "AuditBudgetStop"


def test_card24_audit_cpu_cumulative_allowance_and_second_repeat(tmp_path, monkeypatch):
    monkeypatch.setattr(AR, "AUDIT_CPU_GUARD_S", 0.05)
    monkeypatch.setattr(AR, "AUDIT_FIT_MIN_START_CPU_S", 0.0)  # seconds instead of hours
    plan = _synthetic_plan(tmp_path)
    # Remaining allowance below the fixed reservation is enforced as the fit cap.
    out = tmp_path / "audit-cumulative"
    records = _run_audit(
        plan, out, sigma_by_task={"digits_mlp": 0.5},
        runner=_burning_audit_runner(seconds=0.4),
        audit_cpu_hours_limit=1.0 / 3600.0,
        audit_cpu_seconds_used=0.0)
    assert records["status"] == "BUDGET_STOP"
    assert records["audit_fits"]["used"] >= 3
    assert records["audit_cpu"]["used_child_cpu_seconds"] == pytest.approx(1.0, abs=0.03)
    state = json.loads((out / "audit_fits_state.json").read_text())
    assert state["charged_cpu_seconds"] == pytest.approx(1.0, abs=0.03)
    assert state["charged_cpu_seconds"] <= 4.3 * 3600.0

    # First whole-audit repeat is admitted; a second is refused whatever the numbers say.
    calls_path = tmp_path / "repeat-calls.jsonl"
    admitted = _run_audit(
        plan, tmp_path / "repeat-one", sigma_by_task={"digits_mlp": 0.5},
        runner=_fake_audit_runner([], calls_path=calls_path),
        audit_fits_limit=40, audit_fits_started=5,
        audit_cpu_hours_limit=4.3, audit_cpu_seconds_used=100.0,
        repeat_cpu_seconds_bound=300.0)
    assert admitted["status"] == "COMPLETE"
    assert admitted["audit_fits"]["whole_audit_repeat_used"] is True
    assert admitted["audit_fits"]["admission"]["kind"] == "interrupted_repeat"
    state_r = json.loads((tmp_path / "repeat-one" / "audit_fits_state.json").read_text())
    assert state_r["whole_audit_repeat_used"] is True
    with pytest.raises(AR.AuditRunError, match="second whole-audit repeat"):
        _run_audit(
            plan, tmp_path / "repeat-two", sigma_by_task={"digits_mlp": 0.5},
            runner=_fake_audit_runner([]), audit_fits_limit=40, audit_fits_started=5,
            audit_cpu_hours_limit=4.3, audit_cpu_seconds_used=100.0,
            repeat_cpu_seconds_bound=300.0, prior_audit_repeat_used=True)
    # Refused even with zero prior fits/seconds if the repeat flag was already used.
    with pytest.raises(AR.AuditRunError, match="second whole-audit repeat"):
        AR.check_audit_admission(
            plan, audit_fits_limit=2240, audit_fits_started=0,
            audit_cpu_hours_limit=4.3, audit_cpu_seconds_used=0.0,
            prior_audit_repeat_used=True)


# --------------------------------------------------------------------------- local/20261216-20 planted cases

def test_card20_summary_complete_arms_only_and_reconciliation(tmp_path):
    records, roster = _roster_audit_records()
    ctx = _summary_context(tmp_path, records, roster)
    kwargs = _summary_kwargs(ctx)
    ok = VS.summarize_audits(records, roster, **kwargs)
    assert ok["status"] == "OK"
    assert ok["assigned_arm_count"] == 112 and ok["valid_arm_count"] == 112
    assert ok["missing_arm_count"] == 0 and ok["complete_pair_count"] == 56
    assert all(row["support_count"] == 8 for row in ok["tasks"])

    # COMPLETE arm without audit_seeds is missing with its own code, never a match.
    no_seeds = copy.deepcopy(records)
    victim = next(r for r in no_seeds["campaigns"] if r["node"] == "digits_mlp" and r["arm"] == "F")
    victim.pop("audit_seeds")
    s1 = VS.summarize_audits(no_seeds, roster, **kwargs)
    assert s1["status"] == "MISSING"
    assert s1["valid_arm_count"] == 111 and s1["missing_arm_count"] == 1
    assert s1["valid_arm_count"] + s1["missing_arm_count"] == 112
    assert s1["missingness"]["by_task_arm_cause"]["digits_mlp"]["F"] == {"missing_audit_seeds": 1}
    assert s1["upper_planning_sd"] is None and "sensitivity" not in s1 and "starts_total" not in s1

    # Both configuration digests missing -> each missing field has its own code.
    no_start = copy.deepcopy(records)
    v = next(r for r in no_start["campaigns"] if r["node"] == "digits_mlp" and r["arm"] == "X")
    v.pop("start_config_sha256")
    v.pop("final_config_sha256")
    s2 = VS.summarize_audits(no_start, roster, **kwargs)
    assert s2["missingness"]["by_task_arm_cause"]["digits_mlp"]["X"] == {"missing_start_config_digest": 1}
    no_final = copy.deepcopy(records)
    v = next(r for r in no_final["campaigns"] if r["node"] == "digits_mlp" and r["arm"] == "X")
    v.pop("final_config_sha256")
    s3 = VS.summarize_audits(no_final, roster, **kwargs)
    assert s3["missingness"]["by_task_arm_cause"]["digits_mlp"]["X"] == {"missing_final_config_digest": 1}

    # Changed Y is a divergent audit and is refused.
    changed = copy.deepcopy(records)
    v = next(r for r in changed["campaigns"] if r["node"] == "digits_mlp" and r["arm"] == "F")
    v["Y"] += 0.5
    with pytest.raises(VS.VarianceSummaryError, match="divergent audit"):
        VS.summarize_audits(changed, roster, **kwargs)


def test_card20_summary_unreliable_variance_no_planning_or_sensitivity(tmp_path):
    records, roster = _roster_audit_records()
    ctx = _summary_context(tmp_path, records, roster, tag="unreliable")
    kwargs = _summary_kwargs(ctx)
    roster_by_key = {(row["task"], row["start_seed"]): row for row in roster["starts"]}
    diffs = [1.0] * 7 + [-10.0]
    by_start = {}
    for rec in records["campaigns"]:
        if rec["node"] != "digits_mlp":
            continue
        key = (rec["node"], rec["start_seed"])
        idx = sorted(k for k in roster_by_key if k[0] == "digits_mlp").index(key)
        y = diffs[idx] if rec["arm"] == "F" else 0.0
        _set_arm_y(rec, y)
        by_start[key] = by_start.get(key, 0) + 1
    assert len(by_start) == 8
    summary = VS.summarize_audits(records, roster, **kwargs)
    assert summary["status"] == "UNRELIABLE_VARIANCE"
    assert "UNRELIABLE_VARIANCE" not in summary["status_reason"]
    for key in ("starts_per_task", "starts_total", "planning_power", "sensitivity"):
        assert key not in summary, key
    assert summary["upper_planning_sd"] is None
    assert summary["upper_90_variance_allowance"] is None
    assert summary["satterthwaite_df"] is None
    assert summary["pooled_rms_sd"] is None


def test_card20_summary_closed_failure_codes_and_no_sentinel_text(tmp_path):
    sentinel = "947261853"
    records, roster = _roster_audit_records()
    ctx = _summary_context(tmp_path, records, roster, tag="sentinel")
    kwargs = _summary_kwargs(ctx)
    victims = [r for r in records["campaigns"] if r["status"] == "COMPLETE"][:5]
    victims[0]["status"] = "FAILED"
    victims[0]["error"] = f"AuditStop{sentinel}: value {sentinel}"
    victims[1]["status"] = f"WEIRD_STATUS_{sentinel}"
    victims[1]["error"] = f"ValueError{sentinel}: {sentinel}"
    victims[2]["status"] = "BUDGET_STOP"
    victims[2]["error"] = f"AuditBudgetStop {sentinel}"
    victims[3]["status"] = "STOP"
    victims[3]["error"] = f"ScienceStop {sentinel}"
    victims[4]["status"] = "MISSING"
    victims[4]["error"] = f"missing {sentinel}"
    records["starts"][0]["error"] = f"sentinel {sentinel}"
    summary = VS.summarize_audits(records, roster, **kwargs)
    text = VS._canonical(summary).decode()
    assert sentinel not in text
    codes = set()
    for arms in summary["missingness"]["by_task_arm_cause"].values():
        for causes in arms.values():
            codes.update(causes)
    assert codes
    assert codes <= VS.MISSINGNESS_CODES
    assert summary["status"] == "MISSING"
    assert summary["valid_arm_count"] + summary["missing_arm_count"] == 112


def test_card20_audit_fits_counted_started_limit_and_interrupted_repeat(tmp_path):
    plan = _synthetic_plan(tmp_path)
    assert AR.planned_audit_fits(plan) == 30
    full_rows = []
    for i in range(56):
        for arm in ("F", "X"):
            full_rows.append({"node": f"task{i // 8}", "start_seed": 11_000_000 + i + 1,
                              "arm": arm, "campaign_id": f"c{i}"})
    assert AR.planned_audit_fits({"campaigns": full_rows}) == 1680

    calls: list = []
    calls_path_limit = tmp_path / "calls-limit.jsonl"
    with pytest.raises(AR.AuditRunError, match="remaining fits"):
        _run_audit(plan, tmp_path / "audit-fit-limit",
                          sigma_by_task={"digits_mlp": 0.5},
                          runner=_fake_audit_runner(calls, calls_path=calls_path_limit),
                          audit_fits_limit=5)
    assert not calls_path_limit.exists()
    assert not (tmp_path / "audit-fit-limit").exists()
    # An initial plan exactly at the remaining fits is admitted and uses every fit.
    calls_exact: list = []
    calls_path_exact = tmp_path / "calls-exact.jsonl"
    exact = _run_audit(plan, tmp_path / "audit-fit-exact",
                              sigma_by_task={"digits_mlp": 0.5},
                              runner=_fake_audit_runner(calls_exact, calls_path=calls_path_exact),
                              audit_fits_limit=30)
    assert exact["status"] == "COMPLETE"
    assert exact["audit_fits"]["started_this_run"] == 30
    assert exact["audit_fits"]["used"] == 30 and exact["audit_fits"]["stop"] is False
    assert len(_read_calls(calls_path_exact)) == 30
    state = json.loads((tmp_path / "audit-fit-exact" / "audit_fits_state.json").read_text())
    assert state["fits_started"] == 30 and state["fits_limit"] == 30
    assert state["charged_cpu_seconds"] >= 0.0
    assert state["whole_audit_repeat_used"] is False

    # Interrupted after 15 fits: 40 - 15 = 25 remaining < 30 required -> refused, no output.
    with pytest.raises(AR.AuditRunError, match="remaining fits"):
        _run_audit(plan, tmp_path / "repeat-refused",
                          sigma_by_task={"digits_mlp": 0.5},
                          runner=_fake_audit_runner([]), audit_fits_limit=40,
                          audit_fits_started=15, audit_cpu_hours_limit=4.3,
                          audit_cpu_seconds_used=100.0, repeat_cpu_seconds_bound=300.0)
    assert not (tmp_path / "repeat-refused").exists()
    # Interrupted after 5 fits: remaining fits 35 >= 30 and CPU seconds cover the bound.
    calls2: list = []
    calls_path2 = tmp_path / "calls-repeat.jsonl"
    admitted = _run_audit(plan, tmp_path / "repeat-admitted",
                                 sigma_by_task={"digits_mlp": 0.5},
                                 runner=_fake_audit_runner(calls2, calls_path=calls_path2),
                                 audit_fits_limit=40,
                                 audit_fits_started=5, audit_cpu_hours_limit=4.3,
                                 audit_cpu_seconds_used=100.0, repeat_cpu_seconds_bound=300.0)
    assert admitted["status"] == "COMPLETE"
    assert admitted["audit_fits"]["prior_started"] == 5
    assert admitted["audit_fits"]["started_this_run"] == 30
    assert admitted["audit_fits"]["used"] == 35
    assert len(_read_calls(calls_path2)) == 30
    assert admitted["audit_fits"]["admission"]["kind"] == "interrupted_repeat"
    # Remaining CPU seconds below the bound -> refused.
    with pytest.raises(AR.AuditRunError, match="CPU seconds"):
        _run_audit(plan, tmp_path / "repeat-cpu-refused",
                          sigma_by_task={"digits_mlp": 0.5},
                          runner=_fake_audit_runner([]), audit_fits_limit=40,
                          audit_fits_started=5, audit_cpu_hours_limit=0.1,
                          audit_cpu_seconds_used=300.0, repeat_cpu_seconds_bound=300.0)
    assert not (tmp_path / "repeat-cpu-refused").exists()
    # A missing explicit CPU bound at the admission function still fails closed;
    # run_audit_plan derives the whole-plan bound (8 CPU-s * planned fits) when omitted.
    with pytest.raises(AR.AuditRunError, match="CPU-seconds bound"):
        AR.check_audit_admission(plan, audit_fits_limit=40, audit_fits_started=5,
                                 audit_cpu_hours_limit=4.3, audit_cpu_seconds_used=100.0)
    derived = _run_audit(plan, tmp_path / "repeat-bound-derived",
                         sigma_by_task={"digits_mlp": 0.5},
                         runner=_fake_audit_runner([]), audit_fits_limit=40,
                         audit_fits_started=5, audit_cpu_hours_limit=4.3,
                         audit_cpu_seconds_used=100.0)
    assert derived["audit_fits"]["admission"]["kind"] == "interrupted_repeat"
    assert derived["audit_fits"]["admission"]["repeat_cpu_seconds_bound"] == pytest.approx(
        AR.planned_audit_fits(plan) * AR.AUDIT_REPEAT_CPU_S_PER_FIT)
    # Eligible zero-exposure CPU admission retry is distinguished from a repeat.
    calls3: list = []
    retry = _run_audit(plan, tmp_path / "cpu-admission-retry",
                              sigma_by_task={"digits_mlp": 0.5},
                              runner=_fake_audit_runner(calls3), audit_fits_limit=40,
                              audit_cpu_hours_limit=4.3, audit_cpu_seconds_used=0.0,
                              prior_audit_zero_exposure=True, cpu_admission_retry=True,
                              operation_bound_cpu_minutes=10.0, operation_key="audit-op-1")
    assert retry["audit_fits"]["admission"]["kind"] == "cpu_admission_retry"
    assert retry["audit_fits"]["used"] == 30
    with pytest.raises(AR.AuditRunError, match="zero exposure"):
        _run_audit(plan, tmp_path / "cpu-retry-not-zero",
                          sigma_by_task={"digits_mlp": 0.5},
                          runner=_fake_audit_runner([]), audit_fits_limit=40,
                          audit_cpu_hours_limit=4.3, audit_cpu_seconds_used=0.0,
                          prior_audit_zero_exposure=False, cpu_admission_retry=True,
                          operation_bound_cpu_minutes=10.0, operation_key="audit-op-1")
    with pytest.raises(AR.AuditRunError, match="15"):
        _run_audit(plan, tmp_path / "cpu-retry-too-large",
                          sigma_by_task={"digits_mlp": 0.5},
                          runner=_fake_audit_runner([]), audit_fits_limit=40,
                          audit_cpu_hours_limit=4.3, audit_cpu_seconds_used=0.0,
                          prior_audit_zero_exposure=True, cpu_admission_retry=True,
                          operation_bound_cpu_minutes=16.0, operation_key="audit-op-1")


def test_card33_audit_default_limit_is_planned_fits_not_2240(tmp_path):
    plan = _synthetic_plan(tmp_path)
    planned = AR.planned_audit_fits(plan)
    assert planned == 30
    out = tmp_path / "audit-default-planned"
    records = _run_audit(plan, out, sigma_by_task={"digits_mlp": 0.5},
                         runner=_fake_audit_runner([]))
    assert records["status"] == "COMPLETE"
    assert records["audit_fits"]["planned"] == planned
    assert records["audit_fits"]["limit"] == planned
    assert records["audit_fits"]["limit"] != 2240


def test_card20_batch_pair_hours_include_service_wait_setup_and_run(tmp_path, monkeypatch):
    roster_path, roster = _write_roster(tmp_path)
    pins_path, doc = _write_pins(tmp_path)
    first = roster["starts"][0]
    doc["admissible_campaign_ids"] = [f"{first['campaign_id']}:{first['arm_order'][0]}"]
    pins_path.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    t = [0.0]
    seen = {"checkout": 0, "harness": 0, "digests": 0, "memory": 0, "sleeps": 0}

    def checkout(root, commit):
        seen["checkout"] += 1
        t[0] += 0.2

    def harness(root, commit):
        seen["harness"] += 1

    def digests(pins, **kwargs):
        seen["digests"] += 1
        if seen["digests"] <= 2:
            raise PB.ProposerUnavailable("synthetic service wait")
        return {"proposer": {"pid": 1}, "sidecar_digest": "a" * 64}

    def memory(pins, **kwargs):
        seen["memory"] += 1
        return {"proposer_free_mib": 25000.0, "sidecar_free_mib": 15000.0, "waits": 0}

    def fake_sleep(seconds):
        seen["sleeps"] += 1
        t[0] += 1.0

    monkeypatch.setattr(PB, "verify_checkout", checkout)
    monkeypatch.setattr(PB, "verify_harness", harness)
    monkeypatch.setattr(PB, "verify_runtime_digests", digests)
    monkeypatch.setattr(PB, "wait_for_memory", memory)
    base_runner = _fake_runner_factory()

    def runner(*args, **kwargs):
        t[0] += 0.5
        return base_runner(*args, **kwargs)

    result = PB.run_batch(
        roster_path, pins_path, tmp_path / "batch-pair-clock", job_id="job-pair-clock",
        observed={}, campaign_runner=runner, sleep=fake_sleep,
        clock=lambda: t[0])
    assert result["status"] == "COMPLETE" and result["campaigns_completed"] == 1
    assert result["service_waits"] == 2 and seen["sleeps"] == 2
    expected_seconds = 2 * 1.0 + 2 * 0.2 + 0.5
    assert result["usage"]["pair_hours_first"] == pytest.approx(expected_seconds / 3600.0)
    assert base_runner.calls[0]["pair_deadline"] is not None
    assert result["pair_hours_state"]["clock"] == "injected"


def test_card20_batch_pair_hour_deadline_ends_campaign_during_service_wait(tmp_path, monkeypatch):
    roster_path, roster = _write_roster(tmp_path)
    pins_path, doc = _write_pins(tmp_path, limits={
        "pair_hours_first": 1.08 / 3600.0, "bounded_pair_hours_per_campaign": 0.18 / 3600.0})
    first = roster["starts"][0]
    doc["admissible_campaign_ids"] = [f"{first['campaign_id']}:{first['arm_order'][0]}"]
    pins_path.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    t = [0.0]
    seen = {"digests": 0}

    monkeypatch.setattr(PB, "verify_checkout", lambda root, commit: None)
    monkeypatch.setattr(PB, "verify_harness", lambda root, commit: None)

    def digests(pins, **kwargs):
        seen["digests"] += 1
        raise PB.ProposerUnavailable("synthetic wait forever")

    def memory(pins, **kwargs):
        return {"proposer_free_mib": 25000.0, "sidecar_free_mib": 15000.0, "waits": 0}

    monkeypatch.setattr(PB, "verify_runtime_digests", digests)
    monkeypatch.setattr(PB, "wait_for_memory", memory)
    base_runner = _fake_runner_factory()

    def runner(*args, **kwargs):
        return base_runner(*args, **kwargs)

    result = PB.run_batch(
        roster_path, pins_path, tmp_path / "batch-pair-deadline", job_id="job-pair-deadline",
        observed={}, campaign_runner=runner,
        sleep=lambda seconds: t.__setitem__(0, t[0] + 0.5),
        clock=lambda: t[0])
    assert result["status"] == "LIMIT_STOP"
    assert "pair-hours" in (result["stop_reason"] or "")
    assert base_runner.calls == []
    assert result["usage"]["pair_hours_first"] >= 1.08 / 3600.0 - 1e-12


# --------------------------------------------------------------------------- local/20261216-21 planted cases

def test_card21_two_jobs_one_hour_wait_seen_by_second_and_stops_at_limit(tmp_path, monkeypatch):
    roster_path, roster = _write_roster(tmp_path)
    limit_seconds = 3610.1
    bound_seconds = 10.0
    pins_path, doc = _write_pins(tmp_path, limits={
        "pair_hours_first": limit_seconds / 3600.0,
        "bounded_pair_hours_per_campaign": bound_seconds / 3600.0,
    })
    first = roster["starts"][0]
    doc["admissible_campaign_ids"] = [f"{first['campaign_id']}:{arm}" for arm in first["arm_order"]]
    pins_path.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    t = [0.0]
    seen = {"digests": 0}

    monkeypatch.setattr(PB, "verify_checkout", lambda root, commit: None)
    monkeypatch.setattr(PB, "verify_harness", lambda root, commit: None)

    def digests(pins, **kwargs):
        seen["digests"] += 1
        if seen["digests"] == 1:
            raise PB.ProposerUnavailable("synthetic one-hour service wait")
        return {"proposer": {"pid": 1}, "sidecar_digest": "a" * 64}

    def memory(pins, **kwargs):
        return {"proposer_free_mib": 25000.0, "sidecar_free_mib": 15000.0, "waits": 0}

    monkeypatch.setattr(PB, "verify_runtime_digests", digests)
    monkeypatch.setattr(PB, "wait_for_memory", memory)

    base_runner = _fake_runner_factory()

    def runner(*args, **kwargs):
        t[0] += 0.5
        return base_runner(*args, **kwargs)

    out = tmp_path / "batch-two-jobs"
    first_job = PB.run_batch(
        roster_path, pins_path, out, job_id="job-one-hour-1", observed={},
        campaign_runner=runner, sleep=lambda seconds: t.__setitem__(0, t[0] + 3600.0),
        clock=lambda: t[0])
    assert first_job["status"] == "LIMIT_STOP"
    assert first_job["campaigns_completed"] == 1 and len(base_runner.calls) == 1
    assert first_job["pair_hours_before"] == 0.0
    assert first_job["usage"]["pair_hours_first"] == pytest.approx(3600.5 / 3600.0)
    # Recorded attempt duration alone is one second; the one-hour wait is only in the batch clock.
    terminal = next((out / "attempts").rglob("attempt-01/terminal.json"))
    assert json.loads(terminal.read_text())["completed_utc"] == "2026-12-16T10:00:01Z"

    runner2 = _fake_runner_factory()
    second_job = PB.run_batch(
        roster_path, pins_path, out, job_id="job-one-hour-2", observed={},
        campaign_runner=runner2, sleep=lambda seconds: t.__setitem__(0, t[0] + 3600.0),
        clock=lambda: t[0], pair_hours_before=first_job["usage"]["pair_hours_first"])
    assert second_job["status"] == "LIMIT_STOP"
    assert "pair_hours_first" in (second_job["stop_reason"] or "")
    assert second_job["campaigns_completed"] == 1 and runner2.calls == []
    assert second_job["pair_hours_before"] == pytest.approx(first_job["usage"]["pair_hours_first"])
    assert second_job["usage"]["pair_hours_first"] == pytest.approx(3600.5 / 3600.0)


def test_card21_missing_pair_hours_before_on_used_root_refused_before_request(tmp_path, monkeypatch):
    roster_path, _ = _write_roster(tmp_path)
    pins_path, _ = _write_pins(tmp_path, limits={"charged_runs_first": 20})
    _patch_preconditions(monkeypatch)
    out = tmp_path / "batch-used"
    first = _batch(roster_path, pins_path, out, observed={}, campaign_runner=_fake_runner_factory())
    assert first["status"] == "LIMIT_STOP" and first["campaigns_completed"] == 1
    runner = _fake_runner_factory()
    with pytest.raises(PB.BatchError, match="pair_hours_before"):
        _batch(roster_path, pins_path, out, observed={}, campaign_runner=runner)
    assert runner.calls == []

    fresh = tmp_path / "batch-invalid"
    for bad in (-0.001, float("nan"), float("inf"), float("-inf"), True):
        with pytest.raises(PB.BatchError, match="pair_hours_before"):
            _batch(roster_path, pins_path, fresh, observed={}, campaign_runner=runner,
                   pair_hours_before=bad)
        assert not fresh.exists()


def test_card21_pair_hours_before_bucket_formula_and_result_record(tmp_path, monkeypatch):
    roster_path, roster = _write_roster(tmp_path)
    pins_path, doc = _write_pins(tmp_path, limits={"charged_runs_first": 20})
    first = roster["starts"][0]
    doc["admissible_campaign_ids"] = [f"{first['campaign_id']}:{first['arm_order'][0]}"]
    pins_path.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    _patch_preconditions(monkeypatch)

    def behaviour(*, call_index, campaign_id, arm, attempt, prior_terminal):
        if attempt == 1:
            return "INFRASTRUCTURE_STOP", "SidecarLost: simulated proposer loss"
        return "COMPLETE", None

    runner = _fake_runner_factory(behaviour)
    out = tmp_path / "batch-formula"
    first_job = PB.run_batch(
        roster_path, pins_path, out, job_id="job-formula-1", observed={},
        campaign_runner=runner, clock=lambda: 0.0)
    assert first_job["status"] == "COMPLETE"
    assert [c["attempt"] for c in runner.calls] == [1, 2]
    one_second = 1.0 / 3600.0

    second = PB.run_batch(
        roster_path, pins_path, out, job_id="job-formula-2", observed={},
        campaign_runner=_fake_runner_factory(), clock=lambda: 5.0,
        pair_hours_before=10.0 / 3600.0)
    assert second["status"] == "COMPLETE"
    assert second["pair_hours_before"] == pytest.approx(10.0 / 3600.0)
    assert second["usage"]["pair_hours_retry"] == pytest.approx(one_second)
    assert second["usage"]["pair_hours_first"] == pytest.approx(9.0 / 3600.0)
    state = second["pair_hours_state"]
    assert state["pair_hours_before"] == pytest.approx(10.0 / 3600.0)
    assert state["prior_first_attempt_hours"] == pytest.approx(one_second)
    assert state["prior_retry_attempt_hours"] == pytest.approx(one_second)
    assert state["first_bucket_start_hours"] == pytest.approx(9.0 / 3600.0)

    third = PB.run_batch(
        roster_path, pins_path, out, job_id="job-formula-3", observed={},
        campaign_runner=_fake_runner_factory(), clock=lambda: 6.0,
        pair_hours_before=0.5 / 3600.0)
    assert third["status"] == "COMPLETE"
    assert third["usage"]["pair_hours_retry"] == pytest.approx(one_second)
    assert third["usage"]["pair_hours_first"] == pytest.approx(one_second)
    assert third["pair_hours_state"]["first_bucket_start_hours"] == pytest.approx(one_second)


def test_card21_audit_initial_plan_above_remaining_fits_refused(tmp_path):
    plan = _synthetic_plan(tmp_path)
    assert AR.planned_audit_fits(plan) == 30
    with pytest.raises(AR.AuditRunError, match="remaining fits"):
        AR.check_audit_admission(
            plan, audit_fits_limit=29, audit_fits_started=0,
            audit_cpu_hours_limit=4.3, audit_cpu_seconds_used=0.0)
    admitted = AR.check_audit_admission(
        plan, audit_fits_limit=30, audit_fits_started=0,
        audit_cpu_hours_limit=4.3, audit_cpu_seconds_used=0.0)
    assert admitted["kind"] == "initial" and admitted["required_fits"] == 30

# --------------------------------------------------------------------------- local/20261217-24 planted cases

def _pair_fixture(tmp_path, *, n_trials=4, start_seed=13000001, arms=("F", "X")):
    task = "digits_mlp"
    cid = f"{task}__s{start_seed}"
    start = {"task": task, "start_seed": start_seed, "campaign_id": cid,
             "arm_order": list(arms), "audit_seeds": [13200001 + i for i in range(10)]}
    start_cfg = {"train.py": "X = 1\n"}
    start_sha = config_sha256(start_cfg)
    manifests, attempts, terminals, cdirs = {}, {}, {}, {}
    for arm in arms:
        adir = tmp_path / "attempts" / cid / arm / "attempt-01"
        cdir = adir / "chunk" / "campaigns" / cid
        (cdir / "snapshots").mkdir(parents=True)
        (cdir / "snapshots" / "final.json").write_text(json.dumps({
            "schema": "r1_d3_snapshot/v1", "stage": "4a", "arm": arm,
            "node": task, "instance_id": cid, "w": 0,
            "start_config": start_cfg, "config_sha256": start_sha, "final": True,
        }, sort_keys=True) + "\n")
        a4_rows = []
        seq = 0
        for trial in range(1, n_trials + 1):
            for epoch in ("E0", "E1", "E2"):
                a4_rows.append({"seq": seq, "prev": "0" * 64, "hash": "0" * 64,
                                "record": {
                                    "prefix_sha256": hashlib.sha256(
                                        f"h-{trial}-{epoch}".encode()).hexdigest(),
                                    "proposal_sha256": hashlib.sha256(
                                        f"p-{trial}-{epoch}".encode()).hexdigest(),
                                    "charges": {"worker_runs_used": trial - 1},
                                    "randomization": {
                                        "action_selected": "continue", "epoch": epoch,
                                        "request_index": trial}}})
                seq += 1
        (cdir / "a4_ledger.jsonl").write_text(
            "".join(json.dumps(r, sort_keys=True) + "\n" for r in a4_rows))
        trial_rows = []
        for trial in range(1, n_trials + 1):
            trial_rows.append({
                "budget_index": trial, "campaign_id": cid, "decision": "kept",
                "parsed_metrics": {"val_score": 0.5},
                "execution_status": "success", "validity_status": "valid",
                "failure_category": None, "training_seed": start_seed,
                "extra": {"manager": {"scripted": {"seed": start_seed, "repetition": 0}}},
            })
        (cdir / "ledger.jsonl").write_text(
            "".join(json.dumps(r, sort_keys=True) + "\n" for r in trial_rows))
        manifests[arm] = {
            "schema": R.SCHEMA,
            "a4": {"start": {"campaign_id": cid, "task": task,
                             "start_seed": start_seed, "repetition": 0}},
            "d3": {"verify_seed_base": 20000, "verify_split_policy": "vary"},
        }
        attempts[arm] = adir
        terminals[arm] = {"status": "COMPLETE", "campaign_dir": str(cdir),
                          "start_files_sha256": start_sha, "start_seed": start_seed,
                          "repetition": 0, "verify_seed_base": 20000,
                          "spending": {"worker_runs": n_trials, "manager_requests": 0,
                                       "reconciled": True},
                          "spending_reconciled": True, "ledger_entries": n_trials}
        cdirs[arm] = cdir
    return {"start": start, "manifests": manifests, "attempts": attempts,
            "terminals": terminals, "cdirs": cdirs}


def _check_pair(fixture):
    checked = PC.check_pair(fixture["start"], fixture["manifests"],
                            fixture["attempts"], fixture["terminals"])
    return checked["public"], checked["private"]


def _set_terminal_counts(fixture, arm, *, runs, requests=0):
    fixture["terminals"][arm]["spending"] = {
        "worker_runs": int(runs), "manager_requests": int(requests), "reconciled": True}
    fixture["terminals"][arm]["spending_reconciled"] = True


def _mutate_a4_row(cdir, index, **changes):
    path = cdir / "a4_ledger.jsonl"
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    rec = rows[index]["record"]
    for key, value in changes.items():
        if key in ("prefix_sha256", "proposal_sha256"):
            rec[key] = value
        elif key == "action":
            rec["randomization"]["action_selected"] = value
    path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))


def _mutate_ledger_row(cdir, trial, *, decision=None, seed=None):
    path = cdir / "ledger.jsonl"
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    for row in rows:
        if row["budget_index"] == trial:
            if decision is not None:
                row["decision"] = decision
            if seed is not None:
                row["extra"]["manager"]["scripted"]["seed"] = seed
    path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))


def test_card33_pair_check_checks_every_three_arm_pair_until_its_divergence(tmp_path):
    # All three arms equal: every pair passes.
    three = _pair_fixture(tmp_path / "pass", arms=("F", "X", "L"))
    public, private = _check_pair(three)
    assert public["status"] == "pass"
    assert public["arms"] == ["F", "X", "L"]
    assert private["row"] is None

    # L differs from the identical F/X at row 5: the F/X pair passes but the pair
    # check stops the start on the L pair.
    three = _pair_fixture(tmp_path / "l-bad", arms=("F", "X", "L"))
    _mutate_a4_row(three["cdirs"]["L"], 5, prefix_sha256="e" * 64)
    public, private = _check_pair(three)
    assert public["status"] == "history_mismatch"
    assert public["arms"] == ["F", "X", "L"]
    assert private["row"] == 5 and private["field"] == "history"

    # L diverges by an execute action at row 4; later row 5 differs after that
    # divergence and is not compared.
    three = _pair_fixture(tmp_path / "l-diverge", arms=("F", "X", "L"))
    _mutate_a4_row(three["cdirs"]["L"], 4, action="skip")
    _mutate_a4_row(three["cdirs"]["L"], 5, prefix_sha256="e" * 64)
    public, private = _check_pair(three)
    assert public["status"] == "pass"
    # The F/X pair has no divergence; the F/L and X/L pairs diverge at row 4, so
    # the later row 5 differs only after their first divergence.
    assert private["kind"] is None

    # F and X diverge at row 2 (so their pair stops there), while L matches F until
    # row 5 where it differs: the F/L pair is still checked and stops the start.
    three = _pair_fixture(tmp_path / "fx-div", arms=("F", "X", "L"))
    _mutate_a4_row(three["cdirs"]["X"], 2, action="skip")
    _mutate_a4_row(three["cdirs"]["L"], 5, prefix_sha256="e" * 64)
    public, private = _check_pair(three)
    assert public["status"] == "history_mismatch"
    assert private["row"] == 5 and private["field"] == "history"

    # A malformed arm set is still refused.
    bad = _pair_fixture(tmp_path / "bad-arms", arms=("F", "L"))
    public, private = _check_pair(bad)
    assert public["status"] == "pair_identity_mismatch"
    assert private["field"] == "arms"


def test_card24_pair_check_planted_cases(tmp_path):
    fx = _pair_fixture(tmp_path / "base")
    public, private = _check_pair(fx)
    assert public["status"] == "pass" and private["row"] is None

    # A changed history digest at row 5 fails with row 5 private and no public row.
    fx = _pair_fixture(tmp_path / "hist")
    _mutate_a4_row(fx["cdirs"]["F"], 5, prefix_sha256="e" * 64)
    public, private = _check_pair(fx)
    assert public["status"] == "history_mismatch"
    assert private["row"] == 5 and private["field"] == "history"
    assert "row" not in public and "kind" not in public

    # A changed proposal digest fails.
    fx = _pair_fixture(tmp_path / "prop")
    _mutate_a4_row(fx["cdirs"]["X"], 4, proposal_sha256="f" * 64)
    public, private = _check_pair(fx)
    assert public["status"] == "proposal_mismatch" and private["row"] == 4

    # A changed recorded proposer seed fails.
    fx = _pair_fixture(tmp_path / "seed")
    _mutate_ledger_row(fx["cdirs"]["X"], 2, seed=999999)
    public, private = _check_pair(fx)
    assert public["status"] == "proposer_seed_mismatch"
    assert private["field"] == "proposer_seed"

    # Start digest of null (or of an empty object) is refused.
    fx = _pair_fixture(tmp_path / "null")
    p = fx["cdirs"]["F"] / "snapshots" / "final.json"
    doc = json.loads(p.read_text())
    doc["start_config"] = {}
    p.write_text(json.dumps(doc, sort_keys=True) + "\n")
    public, _private = _check_pair(fx)
    assert public["status"] == "start_digest_missing"
    fx = _pair_fixture(tmp_path / "null2")
    fx["terminals"]["F"]["start_files_sha256"] = hashlib.sha256(b"null").hexdigest()
    public, _private = _check_pair(fx)
    assert public["status"] == "start_digest_invalid"

    # A keep divergence is allowed: the private record names row and kind; later
    # differing history/proposal rows are not compared past the divergence.
    fx = _pair_fixture(tmp_path / "keep")
    _mutate_ledger_row(fx["cdirs"]["X"], 2, decision="discarded")
    _mutate_a4_row(fx["cdirs"]["X"], 6, prefix_sha256="d" * 64)
    public, private = _check_pair(fx)
    assert public["status"] == "pass"
    assert private["kind"] == "keep_decision" and private["row"] == 2

    # An execute-action divergence is allowed; pre-action inputs through that row
    # must still match.
    fx = _pair_fixture(tmp_path / "exec")
    _mutate_a4_row(fx["cdirs"]["X"], 4, action="skip")
    _mutate_a4_row(fx["cdirs"]["X"], 5, prefix_sha256="c" * 64)
    public, private = _check_pair(fx)
    assert public["status"] == "pass"
    assert private["kind"] == "execute_action" and private["row"] == 4

    # An earlier unexplained mismatch before a later divergence halts admission.
    fx = _pair_fixture(tmp_path / "early")
    _mutate_a4_row(fx["cdirs"]["F"], 5, prefix_sha256="e" * 64)
    _mutate_a4_row(fx["cdirs"]["X"], 8, action="skip")
    public, private = _check_pair(fx)
    assert public["status"] == "history_mismatch" and private["row"] == 5


def test_card24_batch_pair_check_stops_and_no_continuation(tmp_path, monkeypatch):
    roster_path, roster = _write_roster(tmp_path)
    pins_path, _ = _write_pins(tmp_path)
    _patch_preconditions(monkeypatch)
    base_runner = _fake_runner_factory()

    def runner(manifest_path, attempt_dir, **kw):
        terminal = base_runner(manifest_path, attempt_dir, **kw)
        doc = json.loads(Path(manifest_path).read_text())
        if doc["a4"]["arm"] == "X":
            cdir = Path(attempt_dir) / "chunk" / "campaigns" / doc["a4"]["start"]["campaign_id"]
            path = cdir / "a4_ledger.jsonl"
            rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
            rows[0]["record"]["prefix_sha256"] = "e" * 64
            path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
        return terminal

    out = tmp_path / "batch-pair-stop"
    result = _batch(roster_path, pins_path, out, observed={}, campaign_runner=runner)
    assert result["status"] == "SCIENCE_STOP"
    assert result["stop_reason"] == "pair_check:history_mismatch"
    assert result["campaigns_completed"] == 2
    assert len(list((out / "attempts").glob("*/*/attempt-*"))) == 2
    assert len(result["pair_checks"]) == 1
    assert result["pair_checks"][0]["status"] == "history_mismatch"
    assert "row" not in result["pair_checks"][0]
    private = list((out / "pair-checks").glob("*.json"))
    assert len(private) == 1
    pdoc = json.loads(private[0].read_text())
    assert pdoc["row"] == 0 and pdoc["field"] == "history"
    # Rerun with the same root cannot continue into the next start.
    runner2 = _fake_runner_factory()
    again = _batch(roster_path, pins_path, out, observed={}, campaign_runner=runner2,
                   pair_hours_before=0.0)
    assert again["status"] == "SCIENCE_STOP" and runner2.calls == []

def test_card24_no_text_channel_summary_audit_batch(tmp_path, monkeypatch, capsys):
    sentinel = "991827364"
    records, roster = _roster_audit_records()
    ctx = _summary_context(tmp_path, records, roster, tag="sentinel-cli")
    # Malformed identity values in summary inputs: public error fixed, detail private.
    for mutator, expected in (
            (lambda r: r["campaigns"][0].__setitem__("node", f"SENTINEL_{sentinel}"), "unknown task"),
            (lambda r: r["campaigns"][0].__setitem__("arm", f"SENTINEL_{sentinel}"), "arm invalid"),
            (lambda r: r["campaigns"][0].__setitem__("start_seed", f"SENTINEL_{sentinel}"), "start_seed"),
            (lambda r: r["campaigns"][0].__setitem__("campaign_id", f"SENTINEL_{sentinel}"), "different campaign id"),
            (lambda r: r.__setitem__("schema", f"SENTINEL_{sentinel}"), "schema mismatch")):
        bad = copy.deepcopy(records)
        mutator(bad)
        with pytest.raises(VS.VarianceSummaryError) as ei:
            VS.summarize_audits(bad, roster, **_summary_kwargs(ctx))
        assert sentinel not in str(ei.value)
        bad_ctx = _summary_context(tmp_path, copy.deepcopy(bad), roster, tag="sentinel-bad",
                                   plan=ctx["plan"])
        out = tmp_path / "sentinel-summary-out.json"
        private = tmp_path / "sentinel-summary-private.jsonl"
        rc = VS.main(_summary_cli_args(bad_ctx, out, private=private))
        captured = capsys.readouterr()
        assert rc == 2 and sentinel not in (captured.out + captured.err)
        assert not out.exists()
        assert sentinel in private.read_text()
    # A duplicate JSON key sentinel in the audit file never reaches stdout/stderr.
    folder = Path(ctx["files"]["folder"])
    bad_raw = (json.dumps(records, indent=1, sort_keys=True) + "\n").encode()
    bad_raw = bad_raw.replace(b'"schema": "paperb_a4_audit_run/v1"',
                              b'"schema": "paperb_a4_audit_run/v1", "SENTINEL_K": 1, "SENTINEL_K": 2')
    audits_bad = folder / "audit_duplicate.json"
    audits_bad.write_bytes(bad_raw)
    sha = hashlib.sha256(bad_raw).hexdigest()
    (folder / "SHA256SUMS").write_text(f"{sha}  audit_duplicate.json\n", encoding="utf-8")
    args = _summary_cli_args(ctx, tmp_path / "no-summary.json",
                             private=tmp_path / "dup-private.jsonl")
    i = args.index("--audits")
    args[i + 1] = str(audits_bad)
    j = args.index("--audit-sums")
    args[j + 1] = str(folder / "SHA256SUMS")
    k = args.index("--audits") + 4
    # also fix the audit records digest argument position via arg_shas: rebuild args manually
    args = ["--audits", str(audits_bad), "--audit-sums", str(folder / "SHA256SUMS"),
            "--roster", str(folder / "roster.json"), "--plan", str(folder / "plan.json"),
            "--plan-sha256", ctx["arg_shas"]["plan"], "--constants", str(folder / "constants.json"),
            "--constants-sha256", ctx["arg_shas"]["constants"], "--pins", str(folder / "pins.json"),
            "--out", str(tmp_path / "no-summary.json"),
            "--private-errors", str(tmp_path / "dup-private.jsonl")]
    rc = VS.main(args)
    captured = capsys.readouterr()
    assert rc == 2 and sentinel not in (captured.out + captured.err)
    # Path sentinel in a missing input is not echoed.
    rc = VS.main(["--audits", str(tmp_path / f"SENTINEL_{sentinel}" / "audit_records.json"),
                  "--roster", str(folder / "roster.json"), "--plan", str(folder / "plan.json"),
                  "--plan-sha256", ctx["arg_shas"]["plan"], "--constants", str(folder / "constants.json"),
                  "--constants-sha256", ctx["arg_shas"]["constants"], "--pins", str(folder / "pins.json"),
                  "--out", str(tmp_path / "no-summary2.json")])
    captured = capsys.readouterr()
    assert rc == 2 and sentinel not in (captured.out + captured.err)

    # Audit plan: malformed identity/schema values raise fixed errors and print fixed codes.
    plan = _synthetic_plan(tmp_path)
    bad_plans = []
    for field, value in (("node", f"SENTINEL_{sentinel}"), ("arm", f"SENTINEL_{sentinel}"),
                         ("campaign_id", f"SENTINEL_{sentinel}"),
                         ("start_seed", f"SENTINEL_{sentinel}")):
        bad = copy.deepcopy(plan)
        bad["campaigns"][0][field] = value
        bad_plans.append(bad)
    bad = copy.deepcopy(plan)
    bad["schema"] = f"SENTINEL_{sentinel}"
    bad_plans.append(bad)
    for bad in bad_plans:
        with pytest.raises(AR.AuditRunError) as ei:
            AR.validate_plan(bad)
        assert sentinel not in str(ei.value)
    bad_plan_path = tmp_path / "bad-plan.json"
    bad = copy.deepcopy(plan)
    bad["campaigns"][0]["bindings"]["x_model"]["path"] = str(tmp_path / f"SENTINEL_{sentinel}" / "x")
    bad_plan_path.write_text(json.dumps(bad, indent=1, sort_keys=True) + "\n")
    rc = AR.main(["--plan", str(bad_plan_path), "--plan-sha256", _sha(bad_plan_path),
                  "--constants", str(REPO / CONSTANTS),
                  "--harness-commit", A.HARNESS_PIN,
                  "--out", str(tmp_path / "audit-sentinel")])
    captured = capsys.readouterr()
    assert rc == 2 and sentinel not in (captured.out + captured.err)
    # Audit failure detail is private; the released records only carry fixed classes/codes.
    calls_path = tmp_path / "fail-calls.jsonl"

    def failing_runner(node, files, seeds):
        raise G6.AuditStop(f"SENTINEL_{sentinel}: raw detail")

    records_fail = _run_audit(plan, tmp_path / "audit-fail-sentinel",
                                     sigma_by_task={"digits_mlp": 0.5},
                                     runner=failing_runner)
    assert sentinel not in json.dumps(records_fail)
    private_text = (tmp_path / "audit-fail-sentinel" / "private_errors.jsonl").read_text()
    assert sentinel in private_text

    # Batch: roster/pins identity sentinels are refused with fixed public text.
    roster_path, roster = _write_roster(tmp_path)
    bad_roster = copy.deepcopy(roster)
    bad_roster["starts"][0]["task"] = f"SENTINEL_{sentinel}"
    bad_roster["starts"][0]["campaign_id"] = f"SENTINEL_{sentinel}__s1"
    bad_roster_path = tmp_path / "bad-roster.json"
    bad_roster_path.write_text(json.dumps(bad_roster, indent=1, sort_keys=True) + "\n")
    pins_path, _doc = _write_pins(tmp_path)
    with pytest.raises(PB.BatchError) as ei:
        PB.run_batch(bad_roster_path, pins_path, tmp_path / "bad-batch", job_id="job-bad",
                     dry_run=True)
    assert sentinel not in str(ei.value)
    rc = PB.main(["--roster", str(bad_roster_path), "--pins", str(pins_path), "--dry-run"])
    captured = capsys.readouterr()
    assert rc == 2 and sentinel not in (captured.out + captured.err)
    # A STOP error sentinel in an attempt stays out of batch_result and stdout.
    _patch_preconditions(monkeypatch)

    def stop_runner(manifest_path, attempt_dir, **kw):
        terminal = _fake_runner_factory()(manifest_path, attempt_dir, **kw)
        # rewrite terminal with a sentinel stop class/error and recompute status STOP
        path = Path(attempt_dir) / "terminal.json"
        doc = json.loads(path.read_text())
        doc.update({"status": "STOP", "retry_allowed": False,
                    "stop_class": f"SENTINEL_{sentinel}",
                    "error": f"SENTINEL_{sentinel}"})
        path.write_text(json.dumps(doc, sort_keys=True) + "\n")
        return doc

    out = tmp_path / "batch-sentinel"
    result = _batch(roster_path, pins_path, out, observed={}, campaign_runner=stop_runner)
    text = json.dumps(result)
    assert sentinel not in text
    assert result["status"] == "SCIENCE_STOP"
    assert sentinel not in (out / "batch_result.json").read_text()

def test_card24_audit_state_records_in_progress_reservation_and_persists(tmp_path, monkeypatch):
    monkeypatch.setattr(AR, "AUDIT_FIT_MIN_START_CPU_S", 0.0)  # seconds instead of hours
    plan = _synthetic_plan(tmp_path)
    out = tmp_path / "audit-state-reserve"
    observed_path = tmp_path / "observed-states.jsonl"

    def runner(node, files, seeds):
        state = json.loads((out / "audit_fits_state.json").read_text())
        with observed_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(state, sort_keys=True) + "\n")
        digest = config_sha256(files)
        base = {"X = 1\n": 1.0, "X = 2\n": 2.5, "X = 3\n": 3.0}.get(files["train.py"], 0.0)
        return [G6.Run(seed=int(s), metric=base + 0.001 * int(s),
                       run_sha256=hashlib.sha256(f"{digest}:{s}".encode()).hexdigest())
                for s in seeds]

    records = _run_audit(
        plan, out, sigma_by_task={"digits_mlp": 0.5}, runner=runner,
        audit_cpu_hours_limit=4.3, audit_fits_limit=30)
    assert records["status"] == "COMPLETE"
    observed_states = [json.loads(line) for line in observed_path.read_text().splitlines() if line.strip()]
    assert len(observed_states) == 30
    # During the first fit the state file already carries the fit count and the
    # reservation charge (min(600 s, remaining allowance)).
    first = observed_states[0]
    assert first["fits_started"] == 1 and first["fits_limit"] == 30
    assert first["charged_cpu_seconds"] == pytest.approx(
        min(AR.AUDIT_FIT_BOUND_CPU_S, 4.3 * 3600.0), abs=1e-6)
    assert first["whole_audit_repeat_used"] is False
    # After every fit the state file carries the cumulative charged CPU seconds.
    final_state = json.loads((out / "audit_fits_state.json").read_text())
    assert final_state["fits_started"] == 30
    assert final_state["charged_cpu_seconds"] == pytest.approx(
        records["audit_cpu"]["used_child_cpu_seconds"], abs=1e-5)
    assert final_state["charged_cpu_seconds"] < first["charged_cpu_seconds"] * 30

    # An interrupted audit's state can be used as the prior numbers for the one
    # allowed repeat; that repeat is marked as having consumed the whole-audit repeat.
    interrupted = _run_audit(
        plan, tmp_path / "audit-interrupted", sigma_by_task={"digits_mlp": 0.5},
        runner=_burning_audit_runner(seconds=0.4),
        audit_cpu_hours_limit=0.2 / 3600.0)
    assert interrupted["status"] == "BUDGET_STOP"
    state_i = json.loads((tmp_path / "audit-interrupted" / "audit_fits_state.json").read_text())
    assert state_i["fits_started"] >= 1
    assert state_i["charged_cpu_seconds"] > 0
    repeat = _run_audit(
        plan, tmp_path / "audit-repeat-from-interrupted",
        sigma_by_task={"digits_mlp": 0.5},
        runner=_fake_audit_runner([], calls_path=tmp_path / "repeat-i.jsonl"),
        audit_fits_limit=40, audit_fits_started=state_i["fits_started"],
        audit_cpu_hours_limit=4.3, audit_cpu_seconds_used=state_i["charged_cpu_seconds"],
        repeat_cpu_seconds_bound=300.0)
    assert repeat["status"] == "COMPLETE"
    assert repeat["audit_fits"]["whole_audit_repeat_used"] is True
    state_r = json.loads((tmp_path / "audit-repeat-from-interrupted" / "audit_fits_state.json").read_text())
    assert state_r["whole_audit_repeat_used"] is True
    assert state_r["charged_cpu_seconds"] >= state_i["charged_cpu_seconds"]

def test_card25_pair_measurement_and_duplicate_row(tmp_path):
    # Equal proposal, different metric, different keep decision: measurement mismatch STOP.
    fx = _pair_fixture(tmp_path / "metric")
    _mutate_ledger_row(fx["cdirs"]["X"], 2, decision="discarded")
    path = fx["cdirs"]["X"] / "ledger.jsonl"
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    for row in rows:
        if row["budget_index"] == 2:
            row["parsed_metrics"]["val_score"] = 0.5000001
    path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    public, private = _check_pair(fx)
    assert public["status"] == "measurement_mismatch"
    assert private["row"] == 2 and private["field"] == "parsed_metrics"
    assert "0.5000001" not in json.dumps(private)

    # Equal metric, different keep decision: still a policy divergence and passes.
    fx = _pair_fixture(tmp_path / "keep-equal-metric")
    _mutate_ledger_row(fx["cdirs"]["X"], 2, decision="discarded")
    public, private = _check_pair(fx)
    assert public["status"] == "pass"
    assert private["kind"] == "keep_decision" and private["row"] == 2

    # One arm crashed in the same trial: crash/failure state differs -> measurement mismatch STOP.
    fx = _pair_fixture(tmp_path / "crash")
    _mutate_ledger_row(fx["cdirs"]["X"], 2, decision="discarded")
    path = fx["cdirs"]["X"] / "ledger.jsonl"
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    for row in rows:
        if row["budget_index"] == 2:
            row["execution_status"] = "failed"
            row["validity_status"] = "invalid"
            row["failure_category"] = "crash"
    path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    public, private = _check_pair(fx)
    assert public["status"] == "measurement_mismatch"
    assert private["row"] == 2
    assert private["field"] in ("execution_status", "validity_status", "failure_category")

    # One arm carrying a different recorded worker seed stops.
    fx = _pair_fixture(tmp_path / "worker-seed")
    path = fx["cdirs"]["X"] / "ledger.jsonl"
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    for row in rows:
        if row["budget_index"] == 3:
            row["training_seed"] = 13000002
    path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    public, private = _check_pair(fx)
    assert public["status"] == "worker_seed_mismatch"
    assert private["row"] == 3 and private["field"] == "worker_seed"
    assert "13000002" not in json.dumps(private)

    # Duplicate trial/epoch row (a second E1) is refused with a code, not silently last-wins.
    fx = _pair_fixture(tmp_path / "duplicate")
    path = fx["cdirs"]["F"] / "a4_ledger.jsonl"
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    duplicate = copy.deepcopy(rows[1])
    rows.append(duplicate)
    path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    public, private = _check_pair(fx)
    assert public["status"] == "duplicate_row"
    assert private["row"] == 1 and private["field"] == "duplicate_E1"

def test_card25_released_rule_controllers_never_revise():
    import inspect
    from r1.c3 import a4_live_binding as LB
    from r1.c3 import control as C
    from r1.c3 import d3_controllers as DC
    from r1.c3 import d3_sidecar as DS
    assert inspect.signature(C.RuleController.__init__).parameters["hybrid_revise"].default is False
    assert issubclass(DS.D3SidecarRuleController, C.RuleController)
    assert issubclass(DC.LadderController, DC.RuleLayerController)
    for fn in (LB.make_f_arm, LB.make_x_arm):
        src = inspect.getsource(fn)
        assert "hybrid_revise" not in src and "revise" not in src
    assert "revise" not in inspect.getsource(DC.RuleLayerController.decide)
    assert "decide" not in DC.LadderController.__dict__

def _rewrite_ledger(cdir, mutate):
    path = cdir / "ledger.jsonl"
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    for row in rows:
        mutate(row)
    path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))


def _write_events(cdir, campaign_id, events):
    path = cdir / "events.jsonl"
    path.write_text("".join(json.dumps(e, sort_keys=True) + "\n" for e in events))


def test_card26_skipped_trial_seeds_come_from_event_record(tmp_path):
    fx = _pair_fixture(tmp_path / "skip")
    cid = fx["start"]["campaign_id"]
    for arm in ("F", "X"):
        cdir = fx["cdirs"][arm]
        def skipped(row):
            if row.get("budget_index") == 2:
                row["decision"] = "skipped"
                row["worker_mode"] = "control_plane"
                row.pop("extra", None)
        _rewrite_ledger(cdir, skipped)
        _write_events(cdir, cid, [
            {"campaign_id": cid, "trial_id": f"{cid}-trial-002",
             "event_type": "llm_call", "payload": {"seed": 777}},
        ])
        _set_terminal_counts(fx, arm, runs=3, requests=1)
    public, private = _check_pair(fx)
    assert public["status"] == "pass"
    # A different recorded request seed on the skipped trial stops.
    _write_events(fx["cdirs"]["X"], cid, [
        {"campaign_id": cid, "trial_id": f"{cid}-trial-002",
         "event_type": "llm_call", "payload": {"seed": 778}},
    ])
    public, private = _check_pair(fx)
    assert public["status"] == "proposer_seed_mismatch"
    # A request event without a recorded seed is still refused.
    _write_events(fx["cdirs"]["X"], cid, [
        {"campaign_id": cid, "trial_id": f"{cid}-trial-002",
         "event_type": "llm_call_failed", "payload": {"seed": None}},
    ])
    public, private = _check_pair(fx)
    assert public["status"] == "proposer_seed_missing"
    # Revisions are compared as an ordered list of all request seeds for the trial.
    events = [
        {"campaign_id": cid, "trial_id": f"{cid}-trial-002",
         "event_type": "llm_call", "payload": {"seed": 777}},
        {"campaign_id": cid, "trial_id": f"{cid}-trial-002",
         "event_type": "llm_call_failed", "payload": {"seed": 888}},
    ]
    for arm in ("F", "X"):
        _write_events(fx["cdirs"][arm], cid, events)
        _set_terminal_counts(fx, arm, runs=3, requests=2)
    public, _ = _check_pair(fx)
    assert public["status"] == "pass"
    _write_events(fx["cdirs"]["X"], cid, list(reversed(events)))
    public, _ = _check_pair(fx)
    assert public["status"] == "proposer_seed_mismatch"


def test_card26_audit_pins_accept_new_fields_and_refuse_planted(tmp_path):
    doc = _pins_doc(tmp_path)
    assert PB.validate_pins(doc) == doc
    bad = copy.deepcopy(doc)
    bad.pop("audit_worker")
    with pytest.raises(PB.BatchError, match="audit_worker"):
        PB.validate_pins(bad)
    bad = copy.deepcopy(doc)
    bad["audit_worker"]["worker_versions"]["numpy"] = "9.9.9"
    with pytest.raises(PB.BatchError, match="worker_versions"):
        PB.validate_pins(bad)
    bad = copy.deepcopy(doc)
    bad["audit_worker"]["worker_python"] = "/other/python3"
    with pytest.raises(PB.BatchError, match="worker_python"):
        PB.validate_pins(bad)
    bad = copy.deepcopy(doc)
    bad["audit_worker"]["package_list_sha256"] = "f" * 64
    with pytest.raises(PB.BatchError, match="package_list_sha256"):
        PB.validate_pins(bad)
    bad = copy.deepcopy(doc)
    bad["audit_data_caches"]["root"] = str(tmp_path / "other-cache")
    with pytest.raises(PB.BatchError, match="audit_data_caches"):
        PB.validate_pins(bad)
    bad = copy.deepcopy(doc)
    del bad["audit_thread_vars"]["OMP_NUM_THREADS"]
    with pytest.raises(PB.BatchError, match="audit_thread_vars"):
        PB.validate_pins(bad)
    bad = copy.deepcopy(doc)
    bad["audit_thread_vars"]["MKL_NUM_THREADS"] = "2"
    with pytest.raises(PB.BatchError, match="audit_thread_vars"):
        PB.validate_pins(bad)


def _openml_synthetic_plan(tmp_path):
    plan = _synthetic_plan(tmp_path)
    for row in plan["campaigns"]:
        row["node"] = "openml_breast_w"
        row["campaign_id"] = f"openml_breast_w__s{row['start_seed']}"
    return plan


def test_card26_audit_runner_refuses_bad_environment_before_output(tmp_path):
    plan = _openml_synthetic_plan(tmp_path)
    calls = []
    fake = _fake_audit_runner(calls)
    base = _audit_args(plan, tmp_path / "out")
    for label, mutate in (
            ("missing worker", lambda a: (a.pop("audit_worker"), a)[1]),
            ("bad cache digest", lambda a: (a["audit_data_caches"]["tree_sha256"].update(
                {"openml_breast_w": "0" * 64}), a)[1]),
            ("thread missing", lambda a: (a["audit_thread_vars"].pop("OMP_NUM_THREADS"), a)[1]),
            ("thread wrong", lambda a: (a["audit_thread_vars"].update(
                {"NUMEXPR_NUM_THREADS": "4"}), a)[1])):
        args = copy.deepcopy(base)
        mutate(args)
        out = tmp_path / ("refuse-" + label.replace(" ", "-"))
        with pytest.raises(AR.AuditRunError):
            AR.run_audit_plan(plan, out, sigma_by_task={"openml_breast_w": 0.5},
                              runner=fake, **args)
        assert not out.exists(), label


def test_card26_real_harness_runner_gets_expected_worker_and_cache(tmp_path, monkeypatch):
    plan = _openml_synthetic_plan(tmp_path)
    args = _audit_args(plan, tmp_path / "audit-real-runner")
    seen_path = tmp_path / "seen.jsonl"

    def fake_run_config(node, files, seeds, tmp, stop_on_failure=False, stop_on_invalid=False,
                        prepare_cache=None, journal_identity=None, **kw):
        key = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()[:12]
        node_dir = Path(tmp) / "prep" / f"{key}-{seeds[0]}" / node
        node_dir.mkdir(parents=True)
        checker = prepare_cache(node_dir) if prepare_cache is not None else None
        row = {"node": node, "prepare_cache_callable": callable(prepare_cache),
               "cache_copied": (node_dir / "data_cache" / "payload.csv").is_file(),
               "checker_callable": callable(checker),
               "journal_identity": journal_identity, "seeds": list(seeds)}
        with seen_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, sort_keys=True) + "\n")
        return [{"seed": int(s), "success": True, "changed_files": False,
                 "failure": None, "metric": 1.0 + 0.001 * int(s)}
                for s in seeds]

    monkeypatch.setattr(AR, "verify_harness",
                        lambda root, pin: {"clean": True, "commit": pin, "pin": pin, "root": str(root)})
    monkeypatch.setattr(AR, "verify_audit_worker", lambda *a, **k: None)
    monkeypatch.setattr("r1.c3.audit.run_config", fake_run_config)
    records = AR.run_audit_plan(
        plan, tmp_path / "audit-real-runner", sigma_by_task={"openml_breast_w": 0.5},
        harness_root=Path(__import__("os").environ["AR_HARNESS_ROOT"]),
        harness_commit="9bb416805175149eb87b71f28d77530572aa4bce", **args)
    assert records["status"] == "COMPLETE"
    seen = _read_calls(seen_path)
    assert seen and seen[0]["journal_identity"]["expected_worker"] == args["audit_worker"]
    assert seen[0]["prepare_cache_callable"] and seen[0]["cache_copied"]
    assert seen[0]["checker_callable"]
    prepare = lambda nd: AR._prepare_audit_cache(nd, args["audit_data_caches"])
    node_dir = tmp_path / "prepare-node" / "openml_breast_w"
    node_dir.mkdir(parents=True)
    checker = prepare(node_dir)
    assert (node_dir / "data_cache" / "payload.csv").is_file()
    (node_dir / "data_cache" / "payload.csv").write_text("tampered\n")
    with pytest.raises(AR.AuditRunError, match="digest"):
        checker()


def test_card26_worker_probe_refuses_wrong_package_digest_before_output(tmp_path, monkeypatch):
    plan = _openml_synthetic_plan(tmp_path)
    args = _audit_args(plan, tmp_path / "probe-out")
    calls = []

    def probe(expected, command, env):
        calls.append(dict(expected))
        if expected["package_list_sha256"] != "e" * 64:
            raise ValueError("STOP: worker interpreter, versions, or package list mismatch")
        return {"worker_python": expected["worker_python"]}

    monkeypatch.setattr("r1.c3.audit.worker_runtime", probe)
    monkeypatch.setattr(AR, "verify_harness",
                        lambda root, pin: {"clean": True, "commit": pin, "pin": pin, "root": str(root)})
    bad = copy.deepcopy(args)
    bad["audit_worker"]["package_list_sha256"] = "f" * 64
    out = tmp_path / "probe-out"
    with pytest.raises(AR.AuditRunError, match="worker environment"):
        AR.run_audit_plan(
            plan, out, sigma_by_task={"openml_breast_w": 0.5},
            harness_root=Path(__import__("os").environ["AR_HARNESS_ROOT"]),
            harness_commit="9bb416805175149eb87b71f28d77530572aa4bce", **bad)
    assert not out.exists()
    assert calls and calls[0]["package_list_sha256"] == "f" * 64


def test_card26_fit_child_uses_pinned_thread_environment(tmp_path):
    observed = {}

    def probe_env(*_args):
        return {k: os.environ.get(k) for k in AR.THREAD_VARS}

    outcome = AR._run_fit_in_group(
        probe_env, (), {}, 10.0, {k: "1" for k in AR.THREAD_VARS})
    assert outcome["kind"] == "ok"
    assert outcome["value"] == {k: "1" for k in AR.THREAD_VARS}

def _set_ledger_trial(cdir, trial, mutate):
    path = cdir / "ledger.jsonl"
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    for row in rows:
        if row.get("budget_index") == trial:
            mutate(row)
    path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))


def _set_verify(cdir, trial, *, seeds, candidate_metrics, incumbent_metrics):
    def apply(row):
        extra = row.setdefault("extra", {})
        control = extra.setdefault("control", {})
        control["verify"] = {"seeds": list(seeds), "candidate_metrics": list(candidate_metrics),
                             "incumbent_metrics": list(incumbent_metrics)}
    _set_ledger_trial(cdir, trial, apply)


def test_card26_e2_divergence_compares_measurement_and_e0_e1_do_not(tmp_path):
    # Trial 2 E2 is index 5 in a4_ledger (E0,E1,E2 per trial).
    fx = _pair_fixture(tmp_path / "e2-equal")
    _mutate_a4_row(fx["cdirs"]["X"], 5, action="verify")
    _set_verify(fx["cdirs"]["X"], 2, seeds=[20020, 20021],
                candidate_metrics=[0.5, 0.51], incumbent_metrics=[0.49, 0.5])
    public, _ = _check_pair(fx)
    assert public["status"] == "pass"

    fx = _pair_fixture(tmp_path / "e2-diff")
    _mutate_a4_row(fx["cdirs"]["X"], 5, action="verify")
    _set_verify(fx["cdirs"]["X"], 2, seeds=[20020, 20021],
                candidate_metrics=[0.5, 0.51], incumbent_metrics=[0.49, 0.5])
    _set_ledger_trial(fx["cdirs"]["X"], 2,
                      lambda row: row["parsed_metrics"].update({"val_score": 0.5000001}))
    public, private = _check_pair(fx)
    assert public["status"] == "measurement_mismatch"
    assert private["row"] == 2 and private["field"] == "parsed_metrics"

    # At E1 divergence a worker run may be missing, so measurement is not compared.
    fx = _pair_fixture(tmp_path / "e1-diff")
    _mutate_a4_row(fx["cdirs"]["X"], 4, action="skip")
    _set_ledger_trial(fx["cdirs"]["X"], 2,
                      lambda row: row["parsed_metrics"].update({"val_score": 0.5000001}))
    public, _ = _check_pair(fx)
    assert public["status"] == "pass"


def test_card26_both_verified_requires_equal_verify_metrics(tmp_path):
    fx = _pair_fixture(tmp_path / "verify-equal")
    for arm in ("F", "X"):
        _mutate_a4_row(fx["cdirs"][arm], 5, action="verify")
        _set_verify(fx["cdirs"][arm], 2, seeds=[20020, 20021],
                    candidate_metrics=[0.5, 0.51], incumbent_metrics=[0.49, 0.5])
    public, _ = _check_pair(fx)
    assert public["status"] == "pass"
    # Different candidate verify results stop.
    _set_verify(fx["cdirs"]["X"], 2, seeds=[20020, 20021],
                candidate_metrics=[0.5000001, 0.51], incumbent_metrics=[0.49, 0.5])
    public, private = _check_pair(fx)
    assert public["status"] == "measurement_mismatch"
    assert private["row"] == 2 and private["field"] == "candidate_metrics"
    assert "0.5000001" not in json.dumps(private)
    # Different incumbent verify results stop too.
    _set_verify(fx["cdirs"]["X"], 2, seeds=[20020, 20021],
                candidate_metrics=[0.5, 0.51], incumbent_metrics=[0.49, 0.5000001])
    public, private = _check_pair(fx)
    assert public["status"] == "measurement_mismatch"
    assert private["row"] == 2 and private["field"] == "incumbent_metrics"



@pytest.mark.parametrize("arm", ["F", "X"])
@pytest.mark.parametrize("epoch", ["E1", "E2"])
def test_first_action_change_can_change_same_trial_decision(tmp_path, arm, epoch):
    fx = _pair_fixture(tmp_path)
    cdir = fx["cdirs"][arm]
    cid = fx["start"]["campaign_id"]
    for arm_name, folder in fx["cdirs"].items():
        _write_events(folder, cid, [{"campaign_id": cid, "trial_id": f"{cid}-trial-002",
                                     "event_type": "llm_call", "payload": {"seed": 777}}])
        _set_terminal_counts(fx, arm_name, runs=4, requests=1)
    index = 4 if epoch == "E1" else 5
    if epoch == "E1":
        _mutate_a4_row(cdir, index, action="skip")
        _set_ledger_trial(cdir, 2, lambda row: row.update(
            decision="skipped", worker_mode="control_plane", parsed_metrics={},
            execution_status="failed", training_seed=None, extra={"control": {}}))
        _set_terminal_counts(fx, arm, runs=3, requests=1)
    else:
        _mutate_a4_row(cdir, index, action="verify")
        _set_verify(cdir, 2, seeds=[20020, 20021],
                    candidate_metrics=[0.49, 0.49], incumbent_metrics=[0.52, 0.52])
        _mutate_ledger_row(cdir, 2, decision="discarded")
    public, private = _check_pair(fx)
    assert public["status"] == "pass"
    assert (private["kind"], private["row"]) == ("execute_action", index)
    if epoch == "E2":
        _set_ledger_trial(cdir, 2, lambda row: row["parsed_metrics"].update(val_score=0.51))
        assert _check_pair(fx)[0]["status"] == "measurement_mismatch"
        _set_ledger_trial(cdir, 2, lambda row: row["parsed_metrics"].update(val_score=0.5))
    _write_events(cdir, cid, [{"campaign_id": cid, "trial_id": f"{cid}-trial-002",
                               "event_type": "llm_call", "payload": {"seed": 778}}])
    assert _check_pair(fx)[0]["status"] == "proposer_seed_mismatch"
    _mutate_a4_row(cdir, 1, prefix_sha256="e" * 64)
    assert _check_pair(fx)[0]["status"] == "history_mismatch"


# --------------------------------------------------------------------------- local/20261217-28 real campaigns

def test_card28_real_scripted_campaign_pairs_first_action_changes_decision(tmp_path, monkeypatch):
    """Real F/X campaigns through run_campaign_from_manifest with scripted proposer/worker.

    Twelve clean pairs cover skip-at-E1, verify-at-E2 (equal and different final
    decisions, both arms), keep-decision divergence, no divergence, a trial both
    arms skip, a failed worker run in both arms, and early-ended campaigns.
    """
    from autoresearch.worker.base import WorkerResult
    from r1.c3 import a4_live_binding as LB
    from r1.c3.d3_sidecar import D3SidecarRuleController
    from r1.c3.serve import FakeLoader, Pin, Sidecar, write_fake_pin
    from r1.headroom.scripted_manager import ScriptedRandomManager
    from r1.tests.c3_campaign_fixtures import HARNESS
    import r1.tests.test_a4_campaign_runner as CT

    fallback = [0.1] + [0.9 / 11.0] * 11
    cont = [0.0] * 10 + [0.5, 0.5]
    skip = [0.99] + [0.01 / 11.0] * 11
    verify_vec = [0.023629, 0.53232, 0.0, 1e-06, 0.0, 1.8e-05, 0.0, 3e-06,
                  0.004004, 0.000246, 1e-06, 0.439777]
    discard_vec = [0.01087, 0.37691, 0.0753, 0.01906, 0.02669, 0.08483,
                   0.05495, 0.02719, 0.03683, 0.00603, 0.03487, 0.24647]
    state: dict[str, object] = {}

    def vector_for(arm, view, row):
        fn = state[arm]
        vec = fn(view, row) if callable(fn) else fn
        total = float(sum(vec))
        return [float(x) / total for x in vec]

    original_make_x = LB.make_x_arm

    def fake_make_f(ctx, tokenizers, sidecar_prior, **kw):
        prior = LB.SuppliedVectorPrior(
            lambda view, row: {"vector": vector_for("F", view, row)},
            arm="F", version="F/scripted/v1", digest="f" * 64)
        controller = D3SidecarRuleController(
            prior, ctx, tokenizers=tokenizers, fallback=kw.get("fallback"),
            sigma_cmp=kw.get("sigma_cmp"), verify_runs=kw.get("verify_runs"),
            split_policy=kw.get("split_policy"), on_progress=kw.get("on_progress"))
        return LB.LiveA4Arm(
            "F", controller, ledger_path=kw["ledger_path"], start_id=kw["start_id"],
            prior=prior, shadow_x=lambda view, row: {"vector": list(fallback)},
            model_pin=kw.get("model_pin") or {"arm": "F"},
            calibration_pin=kw.get("calibration_pin") or {
                "temperature_applied": False, "bin0": "as_served",
                "sidecar_released_unchanged": True},
            shadow_log_path=kw.get("shadow_log_path"))

    def fake_make_x(ctx, tokenizers, supply=None, **kw):
        return original_make_x(
            ctx, tokenizers, lambda view, row: {"vector": vector_for("X", view, row)}, **kw)

    monkeypatch.setattr(LB, "make_f_arm", fake_make_f)
    monkeypatch.setattr(LB, "make_x_arm", fake_make_x)

    class ScriptedSeqWorker:
        mode = "scripted_seq"

        def __init__(self, node_root, *, search=None, default=0.5, cand=0.5, inc=0.5,
                     fail_trial=None):
            self.node_root = Path(node_root)
            self.search = dict(search or {})
            self.default = float(default)
            self.cand, self.inc = float(cand), float(inc)
            self.fail_trial = fail_trial

        def run_trial(self, proposal, node_spec, budget_index):
            return self.run_trial_at_seed(proposal, node_spec, budget_index,
                                          train_seed=0, split_seed=0)

        def run_trial_at_seed(self, proposal, node_spec, budget_index, *, train_seed,
                              split_seed=None):
            index = int(budget_index)
            if self.fail_trial is not None and index == int(self.fail_trial):
                return WorkerResult(worker_mode=self.mode, changed_files=(), success=False,
                                    parsed_metrics={}, raw_log_ref="fake.log", patch_ref="",
                                    git_commit_before="b", git_commit_after="b",
                                    failure_message="scripted failure")
            if 900000 <= index < 950000:
                metric = self.cand
            elif index >= 950000:
                metric = self.inc
            else:
                metric = self.search.get(index, self.default)
            path = node_spec.editable_paths[0]
            return WorkerResult(
                worker_mode=self.mode, changed_files=(path,), success=True,
                parsed_metrics={node_spec.metric_name: float(metric)},
                raw_log_ref="fake.log", patch_ref="fake.diff",
                git_commit_before="b", git_commit_after="a")

    def sched(default, overrides):
        def fn(view, row):
            index = int(getattr(view, "budget_index", 0)) if view is not None else 0
            return overrides.get(index, default)
        return fn

    pin = Pin.load(write_fake_pin(tmp_path / "pin-card28"))
    sidecar = Sidecar(pin, FakeLoader({"default": CT.RAW}))
    url = sidecar.start()
    try:
        cache_root = tmp_path / "cache"
        (cache_root / "openml_climate" / "data_cache").mkdir(parents=True)
        (cache_root / "openml_climate" / "data_cache" / "payload").write_text("x\n")
        x_model_path, x_model_sha = CT._write_x_model(tmp_path)
        task, seed = "openml_climate", 3

        cases = [
            ("skip_F", {"f": sched(cont, {2: skip}), "x": sched(cont, {}),
                        "worker": {"search": {1: 0.5, 2: 0.514}, "default": 0.5}}),
            ("skip_X", {"f": sched(cont, {}), "x": sched(cont, {2: skip}),
                        "worker": {"search": {1: 0.5, 2: 0.514}, "default": 0.5}}),
            ("verify_equal_F", {"f": sched(cont, {2: verify_vec}), "x": sched(cont, {}),
                                "worker": {"search": {1: 0.5, 2: 0.514}, "default": 0.5,
                                           "cand": 0.6, "inc": 0.5}}),
            ("verify_diff_F", {"f": sched(cont, {2: verify_vec}), "x": sched(cont, {}),
                               "worker": {"search": {1: 0.5, 2: 0.514}, "default": 0.5,
                                          "cand": 0.4, "inc": 0.5}}),
            ("verify_equal_X", {"f": sched(cont, {}), "x": sched(cont, {2: verify_vec}),
                                "worker": {"search": {1: 0.5, 2: 0.514}, "default": 0.5,
                                           "cand": 0.6, "inc": 0.5}}),
            ("verify_diff_X", {"f": sched(cont, {}), "x": sched(cont, {2: verify_vec}),
                               "worker": {"search": {1: 0.5, 2: 0.514}, "default": 0.5,
                                          "cand": 0.4, "inc": 0.5}}),
            ("keep_F_disc", {"f": sched(cont, {2: discard_vec}), "x": sched(cont, {}),
                             "worker": {"search": {1: 0.5, 2: 0.514}, "default": 0.5}}),
            ("keep_X_disc", {"f": sched(cont, {}), "x": sched(cont, {2: discard_vec}),
                             "worker": {"search": {1: 0.5, 2: 0.514}, "default": 0.5}}),
            ("none_a", {"f": sched(cont, {}), "x": sched(cont, {}),
                        "worker": {"search": {1: 0.5, 2: 0.514}, "default": 0.5}}),
            ("none_b", {"f": sched(cont, {}), "x": sched(cont, {}),
                        "worker": {"search": {1: 0.5, 2: 0.49}, "default": 0.5}}),
            ("both_skip", {"f": sched(cont, {2: skip}), "x": sched(cont, {2: skip}),
                           "worker": {"search": {1: 0.5, 2: 0.514}, "default": 0.5}}),
            ("failed_both", {"f": sched(cont, {}), "x": sched(cont, {}),
                             "worker": {"search": {1: 0.5, 2: 0.514}, "default": 0.5,
                                        "fail_trial": 2}}),
        ]
        results = {}
        for name, spec in cases:
            pair_dir = tmp_path / name
            pair_dir.mkdir()
            state["F"], state["X"] = spec["f"], spec["x"]
            out = {}
            for arm in ("F", "X"):
                doc = CT._manifest_doc(
                    arm, sidecar_url=url, sidecar_digest=pin.digest,
                    x_model_path=x_model_path, x_model_sha=x_model_sha, task=task,
                    seed=seed, arm_order=["F", "X"], data_cache_root=str(cache_root))
                manifest_path = pair_dir / f"manifest-{arm}.json"
                sha = CT._write_manifest(manifest_path, doc)
                out[arm] = R.run_campaign_from_manifest(
                    manifest_path, pair_dir / f"out-{arm}", manifest_sha256=sha,
                    job_id=f"card28-{name}-{arm}", attempt=1, prior_terminal=None,
                    observed=CT._observed(doc["d3"]),
                    worker_factory=lambda node, s, wk=dict(spec["worker"]): ScriptedSeqWorker(
                        node, **wk),
                    manager_factory=lambda m, s, r: ScriptedRandomManager(
                        task, seed=s, repetition=r, categorical_prob=1.0),
                    tokenizers=CT._tokenizers(), harness=HARNESS, apply_env=False)
                assert out[arm]["status"] == "COMPLETE", (name, arm, out[arm].get("error"))
                assert out[arm]["spending_reconciled"] is True, (name, arm, out[arm]["spending"])
            start = {"campaign_id": f"{task}__s{seed}", "task": task, "start_seed": seed,
                     "arm_order": ["F", "X"], "audit_seeds": CT.SEEDS}
            manifests = {arm: json.loads((pair_dir / f"manifest-{arm}.json").read_text())
                         for arm in ("F", "X")}
            attempts = {arm: pair_dir / f"out-{arm}" for arm in ("F", "X")}
            terminals = {arm: out[arm] for arm in ("F", "X")}
            checked = PC.check_pair(start, manifests, attempts, terminals)
            assert checked["public"]["status"] == "pass", (name, checked)
            results[name] = (checked, attempts, terminals, pair_dir)

        # Check the divergence kind and final-decision relations in the clean pairs.
        assert results["skip_F"][0]["private"]["kind"] == "execute_action"
        assert results["skip_X"][0]["private"]["kind"] == "execute_action"
        for name in ("verify_equal_F", "verify_equal_X", "verify_diff_F", "verify_diff_X"):
            assert results[name][0]["private"]["kind"] == "execute_action"
            assert results[name][0]["private"]["row"] == 5
        for name in ("keep_F_disc", "keep_X_disc"):
            assert results[name][0]["private"]["kind"] == "keep_decision"
        for name in ("none_a", "none_b", "both_skip", "failed_both"):
            assert results[name][0]["private"]["kind"] is None

        def decisions(case):
            rows = {}
            for arm in ("F", "X"):
                path = (Path(results[case][2][arm]["campaign_dir"]) / "ledger.jsonl")
                rows[arm] = [json.loads(line) for line in path.read_text().splitlines()
                             if line.strip()]
            return rows

        for name in ("verify_equal_F", "verify_equal_X"):
            rows = decisions(name)
            assert rows["F"][1]["decision"] == rows["X"][1]["decision"]
        for name in ("verify_diff_F", "verify_diff_X"):
            rows = decisions(name)
            assert rows["F"][1]["decision"] != rows["X"][1]["decision"]
        # Both arms skip trial 2; both arms fail trial 2 in the failed case.
        assert decisions("both_skip")["F"][1]["decision"] == "skipped"
        assert decisions("both_skip")["X"][1]["decision"] == "skipped"
        assert decisions("failed_both")["F"][1]["decision"] == "failed_invalid"
        assert decisions("failed_both")["X"][1]["decision"] == "failed_invalid"
        # A campaign ends early relative to the other (verify consumes extra worker runs).
        lengths = {arm: len(decisions("verify_equal_F")[arm]) for arm in ("F", "X")}
        assert lengths["F"] < lengths["X"]

        # One changed record before the divergence stops the pair.
        case = "verify_equal_F"
        x_ledger = Path(results[case][2]["X"]["campaign_dir"]) / "ledger.jsonl"
        rows = [json.loads(line) for line in x_ledger.read_text().splitlines() if line.strip()]
        rows[0]["parsed_metrics"]["val_auc"] = 0.5001
        x_ledger.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
        changed = PC.check_pair(
            {"campaign_id": f"{task}__s{seed}", "task": task, "start_seed": seed,
             "arm_order": ["F", "X"], "audit_seeds": CT.SEEDS},
            {arm: json.loads((results[case][3] / f"manifest-{arm}.json").read_text())
             for arm in ("F", "X")},
            results[case][1], results[case][2])
        assert changed["public"]["status"] == "measurement_mismatch"
        assert changed["private"]["row"] == 1
    finally:
        try:
            sidecar.stop()
        except Exception:
            pass


def test_lost_request_event_stops_the_pair(tmp_path):
    """A skipped trial without a request event stops when other trials have one."""
    fx = _pair_fixture(tmp_path)
    cid = fx["start"]["campaign_id"]

    def event(trial):
        return {"campaign_id": cid, "trial_id": f"{cid}-trial-{trial:03d}",
                "event_type": "llm_call", "payload": {"seed": 776 + trial}}

    trials = sorted({json.loads(line)["budget_index"] for line in
                     (fx["cdirs"]["F"] / "ledger.jsonl").read_text().splitlines()
                     if line.strip()})
    for arm_name, folder in fx["cdirs"].items():
        _set_ledger_trial(folder, 2, lambda row: row.update(
            decision="skipped", worker_mode="control_plane", parsed_metrics={},
            execution_status="failed", training_seed=None, extra={"control": {}}))
        _write_events(folder, cid, [event(t) for t in trials])
        _set_terminal_counts(fx, arm_name, runs=3, requests=len(trials))
    assert _check_pair(fx)[0]["status"] == "pass"
    for folder in fx["cdirs"].values():
        _write_events(folder, cid, [event(t) for t in trials if t != 2])
    public, private = _check_pair(fx)
    assert public["status"] == "proposer_seed_missing"
    assert private["row"] == 2
    # All request events lost: the seeds recorded in the rows are compared.
    for arm, seed in (("F", 778), ("X", 779)):
        _write_events(fx["cdirs"][arm], cid, [])
        _set_ledger_trial(fx["cdirs"][arm], 2, lambda row: row.update(
            extra={"manager": {"llm_call": {"seed": seed}}, "control": {}}))
        _set_terminal_counts(fx, arm, runs=3, requests=0)
    public, private = _check_pair(fx)
    assert public["status"] == "proposer_seed_mismatch"


# --------------------------------------------------------------------------- §4A v4 ruling, points 1 and 5
def _drop_rows(path, drop):
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows if not drop(r)))


def test_v5_interior_gap_stops_before_a_hidden_mismatch(tmp_path):
    fx = _pair_fixture(tmp_path / "gap")
    cdir = fx["cdirs"]["X"]
    _drop_rows(cdir / "ledger.jsonl", lambda r: r["budget_index"] == 2)
    _mutate_a4_row(cdir, 6, prefix_sha256="e" * 64)  # trial 3, E0: hidden by the gap before
    public, private = _check_pair(fx)
    assert public["status"] == "missing_field"
    assert (private["row"], private["field"]) == (2, "ledger_trial")
    # The same rows missing from both a4 ledgers are not silently equal.
    fx = _pair_fixture(tmp_path / "a4-gap")
    for folder in fx["cdirs"].values():
        _drop_rows(folder / "a4_ledger.jsonl",
                   lambda r: r["record"]["randomization"]["request_index"] == 2)
    public, private = _check_pair(fx)
    assert public["status"] == "missing_field" and private["field"] == "a4_row"


def test_v5_lost_tail_stops_and_documented_early_end_passes(tmp_path):
    fx = _pair_fixture(tmp_path)
    cdir = fx["cdirs"]["X"]
    _drop_rows(cdir / "ledger.jsonl", lambda r: r["budget_index"] == 4)
    _drop_rows(cdir / "a4_ledger.jsonl",
               lambda r: r["record"]["randomization"]["request_index"] == 4)
    public, private = _check_pair(fx)
    assert public["status"] == "invalid_field" and private["field"] == "terminal_worker_runs"
    _set_terminal_counts(fx, "X", runs=3, requests=0)
    fx["terminals"]["X"]["status"] = "STOP"
    public, private = _check_pair(fx)
    assert public["status"] == "missing_field" and private["row"] == 4
    fx["terminals"]["X"].update({"stop_class": "limit_hit", "error": "WorkerLimitHit"})
    assert _check_pair(fx)[0]["status"] == "pass"


@pytest.mark.parametrize("value", [20_000, 20_030, 13000002, "13000001", True])
def test_v5_recorded_worker_seed_must_be_exact_even_if_both_arms_agree(tmp_path, value):
    fx = _pair_fixture(tmp_path)
    for folder in fx["cdirs"].values():
        _set_ledger_trial(folder, 2, lambda row: row.update(training_seed=value))
    public, private = _check_pair(fx)
    assert public["status"] == "worker_seed_mismatch" and private["row"] == 2


def test_v5_verify_needs_its_own_seeds_and_evidence(tmp_path):
    good = {"candidate_metrics": [0.5, 0.51], "incumbent_metrics": [0.49, 0.5]}

    def pair(name, **verify):
        fx = _pair_fixture(tmp_path / name)
        for folder in fx["cdirs"].values():
            _mutate_a4_row(folder, 5, action="verify")
            if verify:
                _set_verify(folder, 2, **verify)
        return fx

    assert _check_pair(pair("good", seeds=[20020, 20021], **good))[0]["status"] == "pass"
    # Seeds of another trial: inside the range, equal in both arms, still wrong.
    assert _check_pair(pair("other", seeds=[20030, 20031], **good))[0]["status"] \
        == "split_seed_mismatch"
    # Verification was chosen but its evidence is missing or incomplete in both arms.
    public, private = _check_pair(pair("none"))
    assert public["status"] == "missing_field" and private["field"] == "verify"
    half = {**good, "incumbent_metrics": [0.49]}
    assert _check_pair(pair("half", seeds=[20020, 20021], **half))[0]["status"] == "missing_field"
    # Evidence without the action is refused as well.
    fx = _pair_fixture(tmp_path / "no-action")
    _set_verify(fx["cdirs"]["F"], 2, seeds=[20020, 20021], **good)
    assert _check_pair(fx)[0]["status"] == "missing_field"


def _one_fit(tmp_path, **kw):
    records = _run_audit(_synthetic_plan(tmp_path), tmp_path / "out",
                         sigma_by_task={"digits_mlp": 0.5}, **kw)
    state = json.loads((tmp_path / "out" / "audit_fits_state.json").read_text())
    return records, state


def test_v5_no_fit_starts_with_a_small_remaining_balance(tmp_path):
    records, state = _one_fit(tmp_path, runner=_burning_audit_runner(seconds=0.1),
                              audit_cpu_hours_limit=(AR.AUDIT_FIT_MIN_START_CPU_S - 1) / 3600.0)
    assert records["status"] == "BUDGET_STOP"
    assert state["fits_started"] == 0 and state["charged_cpu_seconds"] == 0


def test_v5_concurrent_descendants_stay_inside_a_small_allowance(tmp_path):
    allowance = AR.AUDIT_FIT_MIN_START_CPU_S

    def runner(node, files, seeds):
        code = "while True: pass"
        children = [subprocess.Popen([sys.executable, "-B", "-c", code]) for _ in range(4)]
        for child in children:
            child.wait()
        return []

    records, state = _one_fit(tmp_path, runner=runner, audit_cpu_hours_limit=allowance / 3600.0)
    assert records["status"] == "BUDGET_STOP" and state["fits_started"] == 1
    # Charged in full, and what was measured lies inside the allowance.
    assert state["charged_cpu_seconds"] == pytest.approx(allowance, abs=1e-6)


def test_v5_measured_overrun_is_charged_and_not_clipped(tmp_path, monkeypatch):
    allowance = 20.0
    monkeypatch.setattr(AR, "_group_cpu_seconds", lambda pgid: allowance + 3.0)
    plan = _synthetic_plan(tmp_path)
    again = tmp_path / "run"
    again.mkdir()
    records, state = _one_fit(again, runner=_burning_audit_runner(seconds=5.0),
                              audit_cpu_hours_limit=allowance / 3600.0)
    assert records["status"] == "BUDGET_STOP"
    assert state["charged_cpu_seconds"] == pytest.approx(allowance + 3.0)
    with pytest.raises(AR.AuditRunError, match="exhausted"):
        AR.check_audit_admission(
            plan, audit_fits_limit=2240, audit_fits_started=1,
            audit_cpu_hours_limit=allowance / 3600.0,
            audit_cpu_seconds_used=state["charged_cpu_seconds"], repeat_cpu_seconds_bound=100.0)


@pytest.mark.parametrize("fault", ["accounting", "own_limit", "handshake"])
def test_v5_unavailable_cpu_control_ends_the_fit_and_charges_the_reservation(
        tmp_path, monkeypatch, fault):
    marker = tmp_path / "finished"

    def runner(node, files, seeds):
        time.sleep(1.0)
        marker.write_text("ran to the end")
        return []

    def fail(*_a, **_k):
        raise OSError("synthetic")

    if fault == "accounting":
        monkeypatch.setattr(AR, "_group_cpu_seconds", lambda pgid: None)
    elif fault == "own_limit":
        monkeypatch.setattr(AR.resource, "setrlimit", fail)
    else:
        monkeypatch.setattr(AR, "HANDSHAKE_WAIT_S", 0.2)
        monkeypatch.setattr(AR.os, "setsid", lambda: time.sleep(30))
    records, state = _one_fit(tmp_path, runner=runner, audit_cpu_hours_limit=4.3)
    assert records["status"] != "COMPLETE" and not marker.exists()
    started = state["fits_started"]
    assert started >= 1
    assert state["charged_cpu_seconds"] == pytest.approx(started * AR.AUDIT_FIT_BOUND_CPU_S)


def test_v5_repeat_bound_must_cover_the_whole_plan(tmp_path):
    plan = _synthetic_plan(tmp_path)
    need = AR.planned_audit_fits(plan) * AR.AUDIT_REPEAT_CPU_S_PER_FIT
    kw = dict(audit_fits_limit=2240, audit_fits_started=5, audit_cpu_hours_limit=4.3,
              audit_cpu_seconds_used=100.0)
    with pytest.raises(AR.AuditRunError, match="below the whole plan"):
        AR.check_audit_admission(plan, repeat_cpu_seconds_bound=need - 1, **kw)
    assert AR.check_audit_admission(plan, repeat_cpu_seconds_bound=need, **kw)["kind"] \
        == "interrupted_repeat"


# --------------------------------------------------------------------------- v5 review: released trials without an E1 row

def _llm_like_pair(tmp_path, monkeypatch, *, script=None, lose_at=None, limits=None, seed=3):
    """Real F/X campaigns through the released loop with a manager that reports LLM calls.

    ``script`` maps a trial to what the manager returns there: ``noop`` (the edit keeps the
    old value), ``parse_failed`` or ``inactive`` (a key without effect, also on revision).
    ``lose_at`` makes the proposer connection fail at that trial.
    """
    import dataclasses
    from r1.c3 import a4_live_binding as LB
    from r1.c3.d3_sidecar import D3SidecarRuleController
    from r1.c3.serve import FakeLoader, Pin, Sidecar, write_fake_pin
    from r1.headroom.scripted_manager import ScriptedRandomManager
    from r1.tests.c3_campaign_fixtures import HARNESS, SeededConfigMetricWorker
    import r1.tests.test_a4_campaign_runner as CT

    script = dict(script or {})
    cont = [0.0] * 10 + [0.5, 0.5]
    original_make_x = LB.make_x_arm

    def make_f(ctx, tokenizers, sidecar_prior, **kw):
        prior = LB.SuppliedVectorPrior(lambda view, row: {"vector": list(cont)}, arm="F",
                                       version="F/scripted/v1", digest="f" * 64)
        controller = D3SidecarRuleController(
            prior, ctx, tokenizers=tokenizers, fallback=kw.get("fallback"),
            sigma_cmp=kw.get("sigma_cmp"), verify_runs=kw.get("verify_runs"),
            split_policy=kw.get("split_policy"), on_progress=kw.get("on_progress"))
        return LB.LiveA4Arm(
            "F", controller, ledger_path=kw["ledger_path"], start_id=kw["start_id"],
            prior=prior, shadow_x=lambda view, row: {"vector": [1.0 / 12] * 12},
            model_pin={"arm": "F"}, shadow_log_path=kw.get("shadow_log_path"))

    monkeypatch.setattr(LB, "make_f_arm", make_f)
    monkeypatch.setattr(LB, "make_x_arm", lambda ctx, tok, supply=None, **kw: original_make_x(
        ctx, tok, lambda view, row: {"vector": list(cont)}, **kw))

    class ReportingManager:
        mode = "reporting_scripted"
        deterministic = False

        def __init__(self, task, s, r):
            self.inner = ScriptedRandomManager(task, seed=s, repetition=r, categorical_prob=0.0)
            self.s = int(s)

        def propose_next_trial(self, status, memory_context, node_spec, *,
                               revision_feedback=None, revision_attempt=None):
            trial = int(status.budget_index)
            call = {"seed": 1000 * self.s + 10 * trial + int(revision_attempt or 0)}
            if lose_at is not None and trial == lose_at:
                exc = ConnectionError("proposer gone")
                exc.llm_call_attempts = [{"attempt": 0, "error_class": "connection"},
                                         {"attempt": 1, "error_class": "connection"}]
                exc.llm_call_seed = call["seed"]
                raise exc
            proposal = self.inner.propose_next_trial(status, memory_context, node_spec)
            extra = {**proposal.extra, "llm_call": call}
            kind = script.get(trial)
            edit = dict(extra.get("structured_edit") or {})
            if kind == "noop":
                edit["new"] = edit["old"]
                extra["structured_edit"] = edit
            elif kind == "parse_failed":
                extra["parse_failed"] = True
                extra.pop("structured_edit", None)
            elif kind == "inactive":
                key = {"logistic_regression": "n_estimators"}.get(
                    str(status.current_constants.get("model_type")), "C")
                value = str(status.current_constants[key])
                edit.update(symbol=key, old=value, new=str(int(float(value)) + 1))
                extra["structured_edit"] = edit
                extra["parameter_name"] = key
            return dataclasses.replace(proposal, extra=extra)

    pin = Pin.load(write_fake_pin(tmp_path / "pin-llm-like"))
    sidecar = Sidecar(pin, FakeLoader({"default": CT.RAW}))
    url = sidecar.start()
    task = "openml_climate"
    try:
        cache_root = tmp_path / "cache"
        (cache_root / task / "data_cache").mkdir(parents=True)
        (cache_root / task / "data_cache" / "payload").write_text("x\n")
        x_path, x_sha = CT._write_x_model(tmp_path)
        manifests, attempts, terminals = {}, {}, {}
        for arm in ("F", "X"):
            doc = CT._manifest_doc(arm, sidecar_url=url, sidecar_digest=pin.digest,
                                   x_model_path=x_path, x_model_sha=x_sha, task=task, seed=seed,
                                   arm_order=["F", "X"], data_cache_root=str(cache_root),
                                   max_attempts=2)
            path = tmp_path / f"manifest-{arm}.json"
            sha = CT._write_manifest(path, doc)
            kw = {} if limits is None else {"limits": dict(limits)}
            terminals[arm] = R.run_campaign_from_manifest(
                path, tmp_path / f"out-{arm}", manifest_sha256=sha, job_id=f"llm-like-{arm}",
                attempt=1, prior_terminal=None, observed=CT._observed(doc["d3"]),
                worker_factory=lambda node, s: SeededConfigMetricWorker(node),
                manager_factory=lambda m, s, r: ReportingManager(task, s, r),
                tokenizers=CT._tokenizers(), harness=HARNESS, apply_env=False, **kw)
            manifests[arm] = json.loads(path.read_text())
            attempts[arm] = tmp_path / f"out-{arm}"
        start = {"campaign_id": f"{task}__s{seed}", "task": task, "start_seed": seed,
                 "arm_order": ["F", "X"], "audit_seeds": CT.SEEDS}
        return start, manifests, attempts, terminals
    finally:
        sidecar.stop()


def _jsonl_rows(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


@pytest.mark.parametrize("kind", ["noop", "parse_failed", "inactive"])
def test_v5r_trial_without_e1_row_passes_and_spending_reconciles(tmp_path, monkeypatch, kind):
    start, manifests, attempts, terminals = _llm_like_pair(
        tmp_path, monkeypatch, script={2: kind, 5: kind})
    for arm in ("F", "X"):
        term = terminals[arm]
        assert term["status"] == "COMPLETE", term.get("error")
        cdir = Path(term["campaign_dir"])
        epochs = {(r["record"]["randomization"]["request_index"],
                   r["record"]["randomization"]["epoch"]) for r in _jsonl_rows(cdir / "a4_ledger.jsonl")}
        assert (2, "E1") not in epochs, kind
        assert term["spending_reconciled"] is True, term["spending"]
    checked = PC.check_pair(start, manifests, attempts, terminals)
    assert checked["public"]["status"] == "pass", checked
    # The same trial without its recorded reason is still a gap.
    for arm in ("F", "X"):
        path = Path(terminals[arm]["campaign_dir"]) / "ledger.jsonl"
        rows = _jsonl_rows(path)
        if kind == "inactive":
            rows[1]["extra"]["control"].pop("reason")
        else:
            rows[1]["failure_category"] = "train_failed"
        path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    checked = PC.check_pair(start, manifests, attempts, terminals)
    assert checked["public"]["status"] == "missing_field", checked
    assert checked["private"]["row"] == 2


def test_v5r_lost_proposer_spending_reconciles_and_one_retry_is_admitted(tmp_path, monkeypatch):
    _, _, attempts, terminals = _llm_like_pair(tmp_path, monkeypatch, script={2: "noop"}, lose_at=4)
    for arm in ("F", "X"):
        term = terminals[arm]
        assert term["status"] == "INFRASTRUCTURE_STOP" and term["stop_class"] == "service_lost"
        assert term["spending_reconciled"] is True, term["spending"]
        # Three answered requests and two failed attempts; two executed edits.
        assert term["spending"]["manager_requests"] == 5
        assert term["spending"]["worker_runs"] == 2
        assert R._verified_spending(term)
        assert PB._count_requests([Path(term["campaign_dir"])])[0] == 5


def test_v5r_requests_are_checked_and_charged_before_they_are_sent(tmp_path, monkeypatch):
    _, _, _, terminals = _llm_like_pair(
        tmp_path, monkeypatch, limits={"charged_runs_first": 20, "manager_requests_first": 3,
                                       "pair_hours_first": 10.0})
    for arm in ("F", "X"):
        assert terminals[arm]["status"] == "BUDGET_STOP", terminals[arm]
        assert terminals[arm]["spending"]["manager_requests"] == 3


def test_v5r_budgeted_manager_keeps_signature_and_charges_failed_attempts():
    import inspect

    class Manager:
        deterministic = False

        def propose_next_trial(self, status, memory_context, node_spec, *, revision_feedback=None):
            exc = ConnectionError("gone")
            exc.llm_call_attempts = [{}, {}, {}]
            raise exc

    guard = R.BudgetGuard({"charged_runs_first": 5, "manager_requests_first": 3,
                           "pair_hours_first": 1.0}, 1)
    wrapped = R._BudgetedManager(Manager(), guard)
    assert list(inspect.signature(wrapped.propose_next_trial).parameters) == [
        "status", "memory_context", "node_spec", "revision_feedback"]
    with pytest.raises(ConnectionError):
        wrapped.propose_next_trial(None, None, None)
    assert guard.requests == 3
    with pytest.raises(R.BudgetStop):
        wrapped.propose_next_trial(None, None, None)
