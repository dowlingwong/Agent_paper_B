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
import subprocess
from pathlib import Path

import pytest
from scipy import stats

from r1.c3 import a4_audit_plan as AP
from r1.c3 import a4_audit_runner as AR
from r1.c3 import a4_campaign_runner as R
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
    model = tmp_path / "gemma.gguf"
    model.write_bytes(b"model-bytes")
    server = tmp_path / "llama-server"
    server.write_bytes(b"server-bytes")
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
        "route": {"llama_server_sha256": _sha(server)},
    }
    return {
        "schema": PB.PINS_SCHEMA,
        "code_commit": "c" * 40,
        "d3": d3,
        "a4_pins": {
            "sidecar": {"url": "http://127.0.0.1:18088", "expected_digest": "a" * 64},
            "x_model": {"path": str(x_model), "sha256": "b" * 64},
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
            "prediction_ledger_sha256": "d" * 64, "x_model_sha256": "b" * 64,
            "donor_counts_sha256": "d" * 64, "folds_sha256": "d" * 64,
            "seed_registry_sha256": "d" * 64, "shadow_diagnostics_sha256": "d" * 64,
            "start_files_sha256": "d" * 64,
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
               observed, harness, repo_root):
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
                  "manifest_sha256": manifest_sha256, "pid": 999999, "process_start_time": None}
        (adir / "intent.json").write_text(json.dumps(intent, indent=1, sort_keys=True) + "\n")
        chunk = adir / "chunk"
        chunk.mkdir()
        summary = {"schema": "r1_d3_chunk_summary/v1", "worker_runs": worker_runs,
                   "llm_calls": llm_calls}
        raw_summary = (json.dumps(summary, indent=1, sort_keys=True) + "\n").encode()
        (chunk / "summary.json").write_bytes(raw_summary)
        terminal = {
            "schema": R.TERMINAL_SCHEMA, "status": status,
            "retry_allowed": status == "INFRASTRUCTURE_STOP", "error": error,
            "job_id": f"job-{campaign_id}-{arm}-{attempt}",
            "spending_reconciled": True,
            "stop_class": counts.get("stop_class", "service_lost" if status == "INFRASTRUCTURE_STOP" else "operational"),
            "manifest_sha256": manifest_sha256, "attempt": attempt,
            "arm": arm, "campaign_id": campaign_id,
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
    plan = PB.run_batch(roster_path, pins_path, out, dry_run=True,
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
    result = PB.run_batch(roster_path, pins_path, out, observed={"model": "NVIDIA L40S"},
                          campaign_runner=runner)
    assert result["status"] == "COMPLETE" and result["campaigns_completed"] == 112
    assert result["attempts_run"] == 112
    assert result["usage"]["charged_runs_first"] == 2240
    assert result["usage"]["manager_requests_first"] == 8960
    assert result["usage"]["charged_runs_retry"] == 0
    assert result["usage"]["manager_requests_retry"] == 0
    assert result["usage"]["audit_fits"] == 2240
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
            return "INFRASTRUCTURE_STOP", "simulated proposer loss"
        return "COMPLETE", None

    runner1 = _fake_runner_factory(behaviour)
    out = tmp_path / "batch"
    result1 = PB.run_batch(roster_path, pins_path, out, observed={}, campaign_runner=runner1)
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
    result2 = PB.run_batch(roster_path, pins2_path, out, observed={}, campaign_runner=runner2)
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
    result = PB.run_batch(roster_path, pins_path, out, observed={}, campaign_runner=runner)
    assert result["status"] == "STOPPED" and "reconciliation" in result["stop_reason"]
    assert runner.calls == []


def test_batch_precondition_failure_prevents_runner(tmp_path, monkeypatch):
    roster_path, _ = _write_roster(tmp_path)
    pins_path, _ = _write_pins(tmp_path)
    _patch_preconditions(monkeypatch)
    monkeypatch.setattr(PB, "verify_checkout",
                        lambda root, commit: (_ for _ in ()).throw(PB.BatchError("tree dirty")))
    runner = _fake_runner_factory()
    result = PB.run_batch(roster_path, pins_path, tmp_path / "batch", observed={},
                          campaign_runner=runner)
    assert result["status"] == "STOPPED" and "tree dirty" in result["stop_reason"]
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
    result = PB.run_batch(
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
    result = PB.run_batch(roster_path, pins_path, tmp_path / "batch", observed={},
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
    result = PB.run_batch(roster_path, pins_path, tmp_path / "batch", observed={},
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
            return {"status": "INFRASTRUCTURE_STOP", "error": "lost attempt",
                    "worker_runs": 5, "llm_calls": 8}
        return "COMPLETE", None

    runner = _fake_runner_factory(behaviour)
    result = PB.run_batch(roster_path, pins_path, tmp_path / "batch", observed={},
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
    }
    (adir / "intent.json").write_text(json.dumps(intent, sort_keys=True) + "\n")
    cdir = adir / "chunk" / "campaigns" / first["campaign_id"]
    cdir.mkdir(parents=True)
    events = "\n".join([json.dumps({"event_type": "llm_call", "payload": {}}),
                        json.dumps({"event_type": "llm_call", "payload": {}}),
                        json.dumps({"event_type": "worker_started", "payload": {}})]) + "\n"
    (cdir / "events.jsonl").write_text(events)
    (cdir / "ledger.jsonl").write_text("".join(
        json.dumps({"worker_mode": "config_metric_worker", "extra": {}}) + "\n" for _ in range(20)))
    before = {p.relative_to(adir).as_posix(): _sha(p) for p in adir.rglob("*") if p.is_file()}
    # An alive/current process cannot be reconciled.
    with pytest.raises(PB.BatchError, match="still alive"):
        PB.reconcile_attempt(adir, "test", process_info=lambda pid: {"alive": True, "start_time": None})
    record = PB.reconcile_attempt(adir, "driver killed during first campaign")
    recon_path = adir.parent / "attempt-01.reconciliation.json"
    assert recon_path.is_file()
    assert record["schema"] == PB.RECON_SCHEMA and record["reason"].startswith("driver killed")
    assert record["process"]["alive"] is False and record["file_digests"] == before
    assert record["last_event"]["event"]["event_type"] == "worker_started"
    prior = R.check_retry_allowed(recon_path, manifest_sha256=first["manifest_sha256"],
                                  attempt=2, max_attempts=2)
    assert prior["schema"] == PB.RECON_SCHEMA and prior["retry_allowed"] is True
    after = {p.relative_to(adir).as_posix(): _sha(p) for p in adir.rglob("*") if p.is_file()}
    assert after == before  # attempt directory untouched
    runner = _fake_runner_factory()
    result = PB.run_batch(roster_path, pins_path, out, observed={}, campaign_runner=runner)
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
    result1 = PB.run_batch(roster_path, pins_path, out, observed={}, campaign_runner=runner1)
    assert result1["status"] == "CAMPAIGN_STOP" and len(runner1.calls) == 1
    stopped_terminal = Path(runner1.calls[0]["attempt_dir"]) / "terminal.json"
    digest = _sha(stopped_terminal)
    # Without acknowledgement the batch halts at the same stop on resume.
    runner2 = _fake_runner_factory()
    result2 = PB.run_batch(roster_path, pins_path, out, observed={}, campaign_runner=runner2)
    assert result2["status"] == "CAMPAIGN_STOP" and runner2.calls == []
    # With the exact terminal digest the stopped campaign stays a failure and is not retried;
    # the next pair runs.
    runner3 = _fake_runner_factory()
    result3 = PB.run_batch(roster_path, pins_path, out, observed={}, campaign_runner=runner3,
                           acknowledge_stop_digests=[digest])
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

def _synthetic_plan() -> dict:
    start_cfg = {"train.py": "X = 1\n"}
    final_f = {"train.py": "X = 2\n"}
    final_x = {"train.py": "X = 3\n"}
    seeds = [11_200_001 + i for i in range(10)]
    rows = []
    for arm, final in (("F", final_f), ("X", final_x)):
        rows.append({
            "campaign_dir": f"/synthetic/{arm}",
            "attempt_dir": f"/synthetic/{arm}/attempt-01",
            "manifest_path": f"/synthetic/{arm}/manifest.json",
            "manifest_sha256": "f" * 64,
            "attempt": 1, "stage": R.STAGE, "arm": arm, "node": "digits_mlp",
            "start_seed": 11_000_001, "repetition": 0,
            "campaign_id": "digits_mlp__s11000001", "audit_seeds": seeds,
            "configs": [
                {"role": "start", "config_sha256": config_sha256(start_cfg),
                 "seeds": seeds, "config": start_cfg},
                {"role": "final", "config_sha256": config_sha256(final),
                 "seeds": seeds, "config": final},
            ],
        })
    bindings = {
        "prediction_ledger_sha256": "d" * 64, "x_model_sha256": "d" * 64,
        "donor_counts_sha256": "d" * 64, "folds_sha256": "d" * 64,
        "seed_registry_sha256": "d" * 64, "shadow_diagnostics_sha256": "d" * 64,
        "start_files_sha256": "d" * 64,
    }
    for row in rows:
        row["bindings"] = dict(bindings)
        row["prediction_ledger_sha256"] = bindings["prediction_ledger_sha256"]
    return {"schema": AP.SCHEMA, "k": AP.K, "campaign_count": 2,
            "audit_seeds_source": "manifest a4.audit_seeds (verbatim)",
            "campaigns": rows}


def _fake_audit_runner(calls, *, fail_final_for=None):
    def runner(node, files, seeds):
        digest = config_sha256(files)
        calls.append((node, digest, tuple(seeds), files["train.py"]))
        if fail_final_for is not None and files["train.py"] == fail_final_for:
            raise G6.AuditStop("synthetic audit failure")
        base = {"X = 1\n": 1.0, "X = 2\n": 2.5, "X = 3\n": 3.0}.get(files["train.py"], 0.0)
        return [G6.Run(seed=int(s), metric=base + 0.001 * int(s),
                       run_sha256=hashlib.sha256(f"{digest}:{s}".encode()).hexdigest())
                for s in seeds]
    return runner


def test_audit_runner_shares_start_once_and_records_only(tmp_path):
    calls: list = []
    plan = _synthetic_plan()
    sigma = {"digits_mlp": 0.5}
    records = AR.run_audit_plan(plan, tmp_path / "audit", sigma_by_task=sigma,
                                runner=_fake_audit_runner(calls))
    assert records["status"] == "COMPLETE"
    assert len(records["starts"]) == 1 and len(records["campaigns"]) == 2
    start_calls = [c for c in calls if c[3] == "X = 1\n"]
    assert len(start_calls) == 1 and len(start_calls[0][2]) == 10
    assert [c[3] for c in calls] == ["X = 1\n", "X = 2\n", "X = 3\n"]
    for row in records["campaigns"]:
        assert row["status"] == "COMPLETE" and len(row["runs"]) == 10
        assert row["y_raw"] > 0 and row["Y"] == pytest.approx(row["y_raw"] / 0.5)
    out = tmp_path / "audit"
    assert (out / "audit_records.json").is_file() and (out / "SHA256SUMS").is_file()
    assert (out / "cache.jsonl").is_file()


def test_audit_runner_start_config_shared_and_unchanged_final_reuses_cache(tmp_path):
    calls: list = []
    plan = _synthetic_plan()
    start_cfg = plan["campaigns"][0]["configs"][0]["config"]
    for row in plan["campaigns"]:
        final = row["configs"][1]
        final["config"] = copy.deepcopy(start_cfg)
        final["config_sha256"] = config_sha256(start_cfg)
    records = AR.run_audit_plan(plan, tmp_path / "audit-eq", sigma_by_task={"digits_mlp": 0.5},
                                runner=_fake_audit_runner(calls))
    assert records["status"] == "COMPLETE"
    assert len(calls) == 1 and calls[0][3] == "X = 1\n"
    assert all(row["y_raw"] == 0.0 and row["Y"] == 0.0 for row in records["campaigns"])


def test_audit_runner_records_missing_campaign_and_refuses_existing_output(tmp_path):
    calls: list = []
    plan = _synthetic_plan()
    records = AR.run_audit_plan(plan, tmp_path / "audit-bad", sigma_by_task={"digits_mlp": 0.5},
                                runner=_fake_audit_runner(calls, fail_final_for="X = 3\n"))
    assert records["status"] == "INCOMPLETE"
    by_arm = {row["arm"]: row for row in records["campaigns"]}
    assert by_arm["F"]["status"] == "COMPLETE" and by_arm["X"]["status"] == "FAILED"
    assert records["failures"] and records["failures"][0]["arm"] == "X"
    with pytest.raises(AR.AuditRunError, match="existing audit output"):
        AR.run_audit_plan(plan, tmp_path / "audit-bad", sigma_by_task={"digits_mlp": 0.5},
                          runner=_fake_audit_runner([]))
    bad = _synthetic_plan()
    bad["campaigns"][1]["configs"][0]["config"] = {"train.py": "X = 9\n"}
    bad["campaigns"][1]["configs"][0]["config_sha256"] = config_sha256({"train.py": "X = 9\n"})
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
    records = AR.run_audit_plan(_synthetic_plan(), tmp_path / "audit-pin",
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
    plan = _synthetic_plan()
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
            runs = [{"seed": s, "delta": 0.01} for s in seeds]
            campaigns.append({
                "campaign_id": f"{task}__s{seed}", "arm": "F", "node": task,
                "start_seed": seed, "status": "COMPLETE", "Y": x + d, "runs": runs,
            })
            campaigns.append({
                "campaign_id": f"{task}__s{seed}", "arm": "X", "node": task,
                "start_seed": seed, "status": "COMPLETE", "Y": x, "runs": runs,
            })
    return {"schema": AR.SCHEMA, "status": "COMPLETE", "k": 10,
            "starts": [], "campaigns": campaigns, "failures": []}


def test_variance_summary_centred_fields_and_planted_shift_invariance(tmp_path):
    records = _audit_records_for_variance()
    summary = VS.summarize_audits(records)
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
    for word in ("mean", "sign", "interval", "arm", "raw", "difference"):
        assert word not in text, word
    shifted = copy.deepcopy(records)
    for row in shifted["campaigns"]:
        if row["arm"] == "F":
            row["Y"] += 5.0
    out1, out2 = tmp_path / "summary1.json", tmp_path / "summary2.json"
    p1 = tmp_path / "audits1.json"
    p2 = tmp_path / "audits2.json"
    p1.write_text(json.dumps(records, indent=1, sort_keys=True) + "\n")
    p2.write_text(json.dumps(shifted, indent=1, sort_keys=True) + "\n")
    captured1, captured2 = io.StringIO(), io.StringIO()
    import contextlib
    with contextlib.redirect_stdout(captured1):
        assert VS.main(["--audits", str(p1), "--out", str(out1)]) == 0
    with contextlib.redirect_stdout(captured2):
        assert VS.main(["--audits", str(p2), "--out", str(out2)]) == 0
    assert out1.read_bytes() == out2.read_bytes()
    assert captured1.getvalue() == captured2.getvalue()


def test_variance_summary_failure_support_and_degenerate_rows_no_n(tmp_path):
    records = _audit_records_for_variance()
    victim = next(r for r in records["campaigns"] if r["node"] == "digits_mlp" and r["arm"] == "X")
    victim["status"] = "FAILED"
    summary = VS.summarize_audits(records)
    assert summary["status"] == "OK"
    assert summary["support_count"] == 55 and summary["failure_count"] == 1
    digits = next(row for row in summary["tasks"] if row["task"] == "digits_mlp")
    assert digits["support_count"] == 7 and digits["failure_count"] == 1
    # Zero variance in one task: status DEGENERATE with all task rows and no N.
    degenerate = _audit_records_for_variance()
    for row in degenerate["campaigns"]:
        if row["node"] == "digits_mlp":
            row["Y"] = 5.0 if row["arm"] == "X" else 6.0
    dsum = VS.summarize_audits(degenerate)
    assert dsum["status"] == "DEGENERATE" and len(dsum["tasks"]) == 7
    assert "starts_total" not in dsum and "starts_per_task" not in dsum and "planning_power" not in dsum
    # Fewer than two pairs in one task: status DEGENERATE, all rows present, no N.
    sparse = _audit_records_for_variance()
    keep_pairs = 1
    for row in sparse["campaigns"]:
        if row["node"] == "openml_sonar" and row["start_seed"] >= 11_000_001 + 5 * 8 + keep_pairs:
            row["status"] = "FAILED"
    ssum = VS.summarize_audits(sparse)
    assert ssum["status"] == "DEGENERATE" and len(ssum["tasks"]) == 7
    assert "starts_total" not in ssum
    sonar = next(row for row in ssum["tasks"] if row["task"] == "openml_sonar")
    assert sonar["support_count"] == 1 and sonar["df"] == 0 and sonar["sample_variance"] is None
    # The degenerate summary is still writable by the CLI (no refusal).
    p = tmp_path / "degenerate.json"
    out = tmp_path / "degenerate_summary.json"
    p.write_text(json.dumps(degenerate, indent=1, sort_keys=True) + "\n")
    assert VS.main(["--audits", str(p), "--out", str(out)]) == 0
    assert json.loads(out.read_text())["status"] == "DEGENERATE"


# --------------------------------------------------------------------------- card 17 planted cases

def _roster_audit_records():
    records = _audit_records_for_variance()
    roster = RS.build_roster()
    by_key = {(row["task"], row["start_seed"]): row for row in roster["starts"]}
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
        rec["runs"] = [{"seed": s, "delta": 0.01} for s in seeds]
    records["starts"] = starts
    return records, roster


def test_variance_summary_roster_missing_start_and_sensitive_no_n():
    records, roster = _roster_audit_records()
    ok = VS.summarize_audits(records, roster)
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
    out = VS.summarize_audits(bad, roster)
    assert out["status"] == "MISSING" and out["missing_arm_count"] == 2
    assert "starts_total" not in out and "starts_per_task" not in out and "planning_power" not in out
    causes = out["missingness"]["by_task_arm_cause"][victim["task"]]
    assert causes["F"] == {"start_audit_absent": 1}
    assert causes["X"] == {"start_audit_absent": 1}
    # Pairwise variance formula (no explicit mean) and equal task weighting.
    ds = [1.0, -1.0, 2.0, -2.0, 0.5, -0.5, 1.5, -1.5]
    expected = sum((ds[i] - ds[j]) ** 2 for i in range(len(ds)) for j in range(i + 1, len(ds))) / (len(ds) * (len(ds) - 1))
    digits = next(row for row in ok["tasks"] if row["task"] == "digits_mlp")
    assert digits["sample_variance"] == pytest.approx(round(expected, 8))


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
    result = PB.run_batch(roster_path, pins_path, tmp_path / "batch-first", observed={},
                          campaign_runner=runner)
    assert result["status"] == "COMPLETE" and result["campaigns_total"] == 2
    assert len(runner.calls) == 2
    assert {c["campaign_id"] for c in runner.calls} == {first["campaign_id"]}
    # A first-pair pin without exactly two named campaign ids is refused.
    bad = dict(pins_doc, admissible_campaign_ids=admitted[:1], first_pair_campaign_ids=admitted[:1])
    bad_path = tmp_path / "bad-first-pair.json"
    bad_path.write_text(json.dumps(bad, indent=1, sort_keys=True) + "\n")
    with pytest.raises(PB.BatchError, match="two"):
        PB.run_batch(roster_path, bad_path, tmp_path / "bad", observed={}, campaign_runner=runner)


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
    r1 = PB.run_batch(roster_path, pins_path, out, observed={}, campaign_runner=runner1)
    assert r1["status"] == "SCIENCE_STOP"
    terminal = Path(runner1.calls[0]["attempt_dir"]) / "terminal.json"
    digest = _sha(terminal)
    # Generic acknowledgment alone cannot release a scientific STOP.
    runner2 = _fake_runner_factory()
    r2 = PB.run_batch(roster_path, pins_path, out, observed={}, campaign_runner=runner2,
                      acknowledge_stop_digests=[digest])
    assert r2["status"] == "SCIENCE_STOP" and runner2.calls == []
    # A Science decision file bound to the terminal digest releases it (campaign stays stopped).
    dec = tmp_path / "decision.json"
    dec.write_text(json.dumps({"schema": PB.SCIENCE_DECISION_SCHEMA, "terminal_sha256": digest,
                               "decision": "CONTINUE"}) + "\n")
    runner3 = _fake_runner_factory()
    r3 = PB.run_batch(roster_path, pins_path, out, observed={}, campaign_runner=runner3,
                      science_decisions=[dec])
    assert r3["campaigns_stopped"] == 1 and r3["science_decisions"][0]["decision"] == "CONTINUE"
    assert runner3.calls and runner3.calls[0]["campaign_id"] == roster["starts"][0]["campaign_id"]


def test_retry_admission_requires_cause_job_spending_and_cpu_admission_rule(tmp_path):
    manifest_sha = "f" * 64
    base = {"schema": R.TERMINAL_SCHEMA, "status": "INFRASTRUCTURE_STOP", "retry_allowed": True,
            "manifest_sha256": manifest_sha, "attempt": 1, "stop_class": "service_lost",
            "error": "SidecarLost", "job_id": "job-1", "spending_reconciled": True}
    good = tmp_path / "good.json"
    good.write_text(json.dumps(base) + "\n")
    assert R.check_retry_allowed(good, manifest_sha256=manifest_sha, attempt=2, max_attempts=2)["job_id"] == "job-1"
    for missing_key in ("job_id", "spending_reconciled"):
        bad = dict(base)
        bad.pop(missing_key)
        p = tmp_path / f"bad-{missing_key}.json"
        p.write_text(json.dumps(bad) + "\n")
        with pytest.raises(R.RunnerError, match="job id|reconciled spending"):
            R.check_retry_allowed(p, manifest_sha256=manifest_sha, attempt=2, max_attempts=2)
    cpu = {"schema": R.TERMINAL_SCHEMA, "status": "INFRASTRUCTURE_STOP", "retry_allowed": True,
           "manifest_sha256": manifest_sha, "attempt": 1, "stop_class": "cpu_admission_retry",
           "error": "CPUAdmissionRefusal", "job_id": "cpu-1", "spending_reconciled": True,
           "scientific_exposure": 0, "scientific_access": False, "exposure": 0,
           "remaining_budget": {"cpu_minutes": 15}, "operation_key": "op-1",
           "retry_kind": "cpu_admission"}
    p = tmp_path / "cpu.json"
    p.write_text(json.dumps(cpu) + "\n")
    assert R.check_retry_allowed(p, manifest_sha256=manifest_sha, attempt=2, max_attempts=2)["operation_key"] == "op-1"
    cpu_bad = dict(cpu, scientific_exposure=1)
    p.write_text(json.dumps(cpu_bad) + "\n")
    with pytest.raises(R.RunnerError, match="zero exposure"):
        R.check_retry_allowed(p, manifest_sha256=manifest_sha, attempt=2, max_attempts=2)


def test_batch_audit_cpu_and_actual_ceiling_refusal_and_outcome_blind_reconcile(tmp_path):
    pins_path, _ = _write_pins(tmp_path)
    pins, _, _ = PB.load_pins(pins_path)
    limits = pins["limits"]
    usage = {"pair_hours_first": 0.0, "pair_hours_retry": 0.0,
             "charged_runs_first": 0, "charged_runs_retry": 0,
             "manager_requests_first": 0, "manager_requests_retry": 0,
             "audit_fits": 0, "audit_cpu_hours": 4.3}
    assert PB._limit_stop_reason(usage, limits, 1) is not None
    # Reconcile output is outcome-blind even when the last event / reason carry metric keys.
    adir = tmp_path / "killed"
    adir.mkdir()
    dead = subprocess.Popen(["true"]); dead.wait()
    (adir / "intent.json").write_text(json.dumps({
        "schema": R.INTENT_SCHEMA, "status": "RUNNING", "attempt": 1, "pid": dead.pid,
        "process_start_time": None, "campaign_id": "c", "arm": "F"}) + "\n")
    ev = adir / "chunk" / "campaigns" / "c" / "events.jsonl"
    ev.parent.mkdir(parents=True)
    ev.write_text(json.dumps({"event_type": "worker_finished",
                              "payload": {"metric": 0.9, "gain": 0.4,
                                          "action_balance": 2, "incumbent_value": 0.8}}) + "\n")
    rec = PB.reconcile_attempt(adir, "metric=0.9 gain=0.4 action=keep incumbent_value=0.8")
    text = json.dumps(rec).lower()
    for word in ("metric", "gain", "incumbent", "action_balance"):
        assert word not in text
    assert rec["last_event"]["event"]["event_type"] == "worker_finished"


def test_audit_plan_and_runner_refuse_missing_bindings():
    plan = _synthetic_plan()
    plan["campaigns"][0].pop("bindings")
    with pytest.raises(AR.AuditRunError, match="bindings"):
        AR.validate_plan(plan)
    plan2 = _synthetic_plan()
    plan2["campaigns"][1]["bindings"]["start_files_sha256"] = "e" * 64
    with pytest.raises(AR.AuditRunError, match="start files"):
        AR.validate_plan(plan2)
