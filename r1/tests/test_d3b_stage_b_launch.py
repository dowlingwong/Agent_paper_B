"""Synthetic-only tests for the stage-b authority and direct campaign entry."""
import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from r1.c3.d3 import adapter, campaign_chunk, d3b_launch as stage, launch
from r1.c3.d3_sidecar import SidecarLost, SidecarPinMismatch

SHA = "a" * 64
NOTE = """```text
approved: true
signed_by: author
label: EVIDENCE
phase: d3b_closed_loop
a6_entered: false
sidecar_decision: R1-D3B-SIDECAR
sidecar_route: ada_direct_p4_venv_same_job
```
"""


def test_d3b_note_and_plan_need_the_exact_authority():
    assert stage.note_fields(NOTE.encode())["a6_entered"] == "false"
    for old, new in (("approved: true", "approved: false"), ("signed_by: author", "signed_by: <pending>"),
                     ("a6_entered: false", "a6_entered: true"),
                     ("phase: d3b_closed_loop", "phase: d3a_closed_loop\nphase: d3b_closed_loop")):
        with pytest.raises(launch.LaunchStop):
            stage.note_fields(NOTE.replace(old, new).encode())
    row = f"| R1-D3B-LAUNCH | Use `{SHA}`. |"
    stage.plan_row(f"## 10. Decisions\n{row}\n## 11. Other\n".encode(), "R1-D3B-LAUNCH", SHA)
    for plan in (f"## 9. Other\n{row}\n## 10. Decisions\n", f"## 10. Decisions\n{row}\n{row}\n"):
        with pytest.raises(launch.LaunchStop, match="PLAN"):
            stage.plan_row(plan.encode(), "R1-D3B-LAUNCH", SHA)


def test_d3b_roster_fixes_every_arm_node_pair_and_seed():
    nodes = adapter.D3_NODES
    rows = [{"stage": "b", "arm": arm, "node": node, "repetition": 0, "W": 20,
             "llm_cap": 80, "instance_seeds": list(range(6201, 6219)), "campaign_model": stage.ADA_MODEL}
            for arm in ("A3", "A5") for node in nodes]
    roster = {"production_run_id": "test-stage-b", "a6_entered": False, "chunks": 14, "campaigns": 252, "rows": rows}
    stage.verify_roster(roster, "test-stage-b", nodes, rows[0])
    rows[1] = {**rows[1], "repetition": 1}
    with pytest.raises(launch.LaunchStop, match="paired instance"):
        stage.verify_roster(roster, "test-stage-b", nodes, rows[0])


def test_environment_and_smoke_bind_train_dev_and_tokens():
    env = {"schema": "r1_d3b_campaign_environment/v1", "lock_sha256": SHA, "a3_booster_sha256": SHA,
           "a3_calibration_sha256": SHA, "a3_train_dev_only": True, "a3_deterministic": True,
           "a3_max_abs_diff": 1.11e-16, "a3_reproduction_receipt_sha256": SHA}
    fields = {"arms_frozen_record_sha256": SHA, "campaign_environment_receipt_sha256": SHA, "paper_commit": "b" * 40}
    smoke = {"schema": "r1_d3b_same_job_smoke/v1", "status": "PASS", "cases_passed": list(range(1, 10)),
             "arms_frozen_sha256": SHA, "campaign_environment_receipt_sha256": SHA, "paper_commit": "b" * 40,
             "harness_commit": adapter.HARNESS_PIN, "manager_usage": {"prompt_tokens": 20, "completion_tokens": 2},
             "sidecar_runtime": {"interpreter_sha256": SHA}}
    extension = {"lock": {"sha256": SHA}, "a3_train_dev_reproduction": {"sha256": SHA}}
    manifest = SimpleNamespace(harness_commit=adapter.HARNESS_PIN,
                               raw={"route": {"environment": {"extension_proposal": extension},
                                              "sidecar_runtime": smoke["sidecar_runtime"]}})
    deploy = {"a3": {"checkpoint": {"sha256": SHA}, "calibration": {"sha256": SHA}}}
    stage.verify_receipts(env, smoke, fields, manifest, deploy)
    for change in ({"a3_train_dev_only": False}, {"a3_deterministic": False}, {"a3_max_abs_diff": 2e-12},
                   {"a3_reproduction_receipt_sha256": "b" * 64}):
        with pytest.raises(launch.LaunchStop, match="train/dev receipt"):
            stage.verify_receipts({**env, **change}, smoke, fields, manifest, deploy)
    with pytest.raises(launch.LaunchStop, match="nine-case"):
        stage.verify_receipts(env, {**smoke, "cases_passed": list(range(1, 9))}, fields, manifest, deploy)
    with pytest.raises(launch.LaunchStop, match="nine-case"):
        stage.verify_receipts(env, {**smoke, "sidecar_runtime": {}}, fields, manifest, deploy)
    with pytest.raises(launch.LaunchStop, match="positive"):
        stage.verify_receipts(env, {**smoke, "manager_usage": {"prompt_tokens": 20, "completion_tokens": 0}},
                              fields, manifest, deploy)


def test_sidecar_runtime_refuses_path_hash_and_package_changes(monkeypatch):
    from importlib import metadata
    import sys

    from r1.c3.d3 import learned

    versions = {"torch": "2.6.0+cu124", "transformers": "5.19.0"}
    runtime = {"python": sys.executable, "python_version": ".".join(map(str, sys.version_info[:3])),
               "interpreter_sha256": SHA, **versions}
    monkeypatch.setattr(learned, "sha256_file", lambda path: SHA)
    monkeypatch.setattr(metadata, "version", versions.__getitem__)
    learned.check_sidecar_runtime(runtime)
    for change, message in (({"python": "/wrong/bin/python"}, "path or version"),
                            ({"interpreter_sha256": "b" * 64}, "interpreter"),
                            ({"torch": "2.6.1"}, "torch")):
        with pytest.raises(learned.PinError, match=message):
            learned.check_sidecar_runtime({**runtime, **change})


def test_sidecar_must_be_job_owned_and_serve_the_frozen_digest(monkeypatch):
    probe = SimpleNamespace(alive=lambda pid: True, listener_pids=lambda port: [5],
                            server_holds_lease=lambda pid, lease: True, timeout=1)
    http = Mock()
    response = http.getresponse.return_value
    response.status = 200
    response.read.return_value = json.dumps({"status": "ok", "digest": SHA}).encode()
    opener = Mock(return_value=http)
    monkeypatch.setattr(stage, "HTTPConnection", opener)
    endpoint = "http://127.0.0.1:18088"
    stage.verify_sidecar(probe, endpoint, 5, "lease", SHA)
    opener.assert_called_once_with("127.0.0.1", 18088, timeout=1)
    with pytest.raises(launch.LaunchStop, match="job's PID"):
        stage.verify_sidecar(probe, endpoint, 6, "lease", SHA)
    with pytest.raises(SidecarPinMismatch, match="digest"):
        stage.verify_sidecar(probe, endpoint, 5, "lease", "other")
    http.request.side_effect = ConnectionRefusedError
    with pytest.raises(SidecarLost, match="unreachable"):
        stage.verify_sidecar(probe, endpoint, 5, "lease", SHA)


def test_stage_b_cli_requires_authority_and_seals_sidecar_loss(tmp_path, monkeypatch):
    import socket

    record = {"schema": launch.LAUNCH_SCHEMA, "stage": "b", "arm": "A5", "node": "digits_mlp", "repetition": 0,
              "instance_seeds": list(range(6201, 6219)), "W": 20, "llm_cap": 80, "launcher": "ssh", "host": "ucrtasl",
              "campaign_model_source": {"sha256": SHA}, "manifest": {"sha256": SHA},
              "retry_ledger": {"run_id": "stage-b-fixture", "attempts": [{"attempt_id": "a01"}]}}
    manifest = SimpleNamespace(stage="b", arms=("A3", "A5"), campaign_model=stage.ADA_MODEL,
                               chunk_manifest=lambda: {"campaign_model": stage.ADA_MODEL})
    monkeypatch.setattr(launch, "validate_deployment_launch", lambda record: record)
    monkeypatch.setattr(launch, "check_pin", lambda *args: SHA)
    monkeypatch.setattr(launch, "read_json", lambda path: record if path == "launch" else
                        {"host": socket.gethostname(), "gpu_uuid": "GPU-fixture"})
    accounting = SimpleNamespace(gpu_uuid="GPU-fixture", ledger=record["retry_ledger"])
    monkeypatch.setattr(campaign_chunk.CampaignAccounting, "from_job", lambda *args: accounting)
    monkeypatch.setattr(adapter, "load_manifest", lambda *args, **kwargs: manifest)
    run = Mock()
    monkeypatch.setattr(campaign_chunk, "run_chunk", run)
    out = tmp_path / "chunk"
    argv = ["--launch", "launch", "--manifest", "manifest", "--observed", "observed", "--out", str(out)]
    with pytest.raises(campaign_chunk.ChunkStop, match="canonical signed D.3b note"):
        campaign_chunk.main(argv)
    run.assert_not_called()
    assert not out.exists()

    check_live = Mock()
    monkeypatch.setattr(stage, "learned_factory", lambda *args: (Mock(), check_live))
    run.side_effect = SidecarLost("synthetic transport loss")
    monkeypatch.setattr(campaign_chunk, "_sample_compute_apps", lambda *args, **kwargs: {"count": 0})
    assert campaign_chunk.main(argv) == 3
    stop = json.loads((out / "stage_b_stop.json").read_text())
    assert stop["reason"] == "SidecarLost" and stop["other_processes_end"] == {"count": 0}
    assert (out / "SHA256SUMS").is_file()
    assert not (out / "chunk.json").exists()
