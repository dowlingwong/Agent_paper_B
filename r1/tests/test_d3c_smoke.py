"""Synthetic desk tests for the D.3c note-gated smoke driver."""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

from r1.c3 import d3c_namespaces as N
from r1.c3 import d3c_outcome as O
from r1.c3 import d3c_placement as P
from r1.c3 import d3c_runner as R
from r1.c3 import d3c_smoke as S
from r1.c3 import d3c_tree as T
from r1.c3.prior_model import Forecast

import test_d3c_runner as C


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _note(*, approved="true", paper_commit, harness_commit, launch_spec_sha256,
          independent_review_commit, launch_id_and_fresh_attempt_root):
    fields = {
        "approved": approved, "stage": "d3c_smoke", "classification": "ENGINEERING_ONLY",
        "signed_by": "synthetic author", "signed_utc": "2026-12-12T00:00:00Z",
        "paper_commit": paper_commit, "harness_commit": harness_commit,
        "launch_spec_sha256": launch_spec_sha256,
        "independent_review_commit": independent_review_commit,
        "launch_id_and_fresh_attempt_root": launch_id_and_fresh_attempt_root,
        "baseline_policy": "counted_in_w", "verify_seed_policy": "per_call",
    }
    return "# Synthetic signed smoke note\n\n```text\n" + \
        "".join(f"{key}: {value}\n" for key, value in fields.items()) + "```\n"


def _world(tmp_path: Path, out_root: Path | None = None):
    out_root = out_root or (tmp_path / "attempt")
    node = C._tree(tmp_path / "node")
    paper = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    harness = subprocess.check_output(["git", "-C", str(Path(__file__).parents[2] / ".scratch" / "harness-100dd560"),
                                       "rev-parse", "HEAD"], text=True).strip() if \
        (Path(__file__).parents[2] / ".scratch" / "harness-100dd560").exists() else "b" * 40
    attempt_declaration = f"d3c-test-a01:{out_root.resolve()}"
    payload = C._launch_payload(stage=R.SMOKE_STAGE, policy="per_call",
                                paper_commit=paper, harness_commit=harness)
    payload["notes"] = {"independent_review_commit": "c" * 40,
                        "launch_id_and_fresh_attempt_root": attempt_declaration}
    files = {
        "arms_record_path": tmp_path / "arms.md",
        "constants_path": tmp_path / "constants.json",
        "sidecar_runtime_path": tmp_path / "sidecar-runtime.json",
        "worker_runtime_path": tmp_path / "worker-runtime.json",
        "dataset_manifest_path": tmp_path / "dataset.json",
        "timeout_basis_path": tmp_path / "timeout.json",
        "fixture_e1_record_path": tmp_path / "fixture-e1.json",
        "proposer_identity_path": tmp_path / "proposer.json",
        "proposer_attestation_path": tmp_path / "proposer-attestation.json",
    }
    for path in files.values():
        path.write_text("{}\n")
    files["fixture_e1_record_path"].write_bytes(
        (Path(__file__).parents[2] / "r1/tests/fixtures/d3c_fixed_smoke/e1_record.json").read_bytes())
    files["proposer_identity_path"].write_text(json.dumps({
        "model": "gemma4_31b", "base_url": "http://127.0.0.1:18080/v1",
        "model_file_sha256": "a" * 64, "server_build_sha256": "b" * 64,
        "context_tokens": 32768, "thinking": False, "schema": "manager_proposal/v2-diff",
        "cache_prompt": False,
    }) + "\n")
    files["proposer_attestation_path"].write_text(json.dumps({
        "schema": S.PROPOSER_ATTESTATION_SCHEMA, "host": "TASL-7",
        "gpu_uuid": "GPU-22222222-2222-2222-2222-222222222222",
        "gpu_model": "NVIDIA GeForce RTX 4090", "base_url": "http://127.0.0.1:18080/v1",
        "lease_path": "/home/dowling/r1_locks/gpu0.lock", "lease_held": True, "pid": 5678,
        "model_file_sha256": "a" * 64, "server_build_sha256": "b" * 64,
        "observed_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }) + "\n")
    harness_root = tmp_path / "harness"
    harness_pin = harness_root / "src/autoresearch/trackg/campaign_v2_diff.py"
    harness_pin.parent.mkdir(parents=True)
    harness_pin.write_text("# synthetic harness pin\n")
    paper_tree = subprocess.check_output(["git", "rev-parse", "HEAD^{tree}"], text=True).strip()
    snapshot_policy = tmp_path / "snapshot-policy.json"
    snapshot_policy.write_text(json.dumps({"schema": "d3c_snapshot_policy/v1", "code_only_snapshot": True,
                                           "data_symlink": True, "external_symlinks": True,
                                           "dataset_manifest_sha256": _sha(files["dataset_manifest_path"]),
                                           "approved_review_commit": paper}) + "\n")
    final_fixture = tmp_path / "final-fixture.json"
    final_fixture.write_text(json.dumps({
        "schema": S.FINAL_FIXTURE_SCHEMA, "pass": True, "harness_commit": harness,
        "candidate_commit": paper, "candidate_tree": paper_tree,
        "protected_partition_reads": 0, "pytest_passed": 2, "pytest_skipped": 0,
        "distinct_verify_pairs": True, "static_verify_seeds": [201, 202], "static_worker_runs": 6,
        "per_call_verify_seeds": [[79203, 79204], [79205, 79206]], "per_call_worker_runs": 11,
        "per_call_provider_calls": [{"call_index": 2, "instance_seed": 79001},
                                    {"call_index": 3, "instance_seed": 79001}],
    }) + "\n")
    runtime = {
        "schema": S.RUNTIME_SCHEMA, "harness_root": str(harness_root),
        "node_spec_path": str(tmp_path / "node-spec.json"), "node_dir": str(node),
        "constants_path": str(files["constants_path"]),
        "arms_record_path": str(files["arms_record_path"]),
        "a3_artifacts": str(tmp_path / "a3"), "a5_artifacts": str(tmp_path / "a5"),
        "a5_base": str(tmp_path / "base"), "a5_host_config": str(tmp_path / "host.json"),
        "a5_manifest_path": str(tmp_path / "a5-manifest.json"),
        "proposer": {"base_url": "http://127.0.0.1:18080/v1", "model": "gemma4_31b",
                     "max_tokens": 4096, "temperature": 0.2, "cache_prompt": False},
        "sidecar_url": "http://127.0.0.1:18088", "sidecar_command": ["python3", "-m", "synthetic"],
        "sidecar_runtime_path": str(files["sidecar_runtime_path"]), "interpreter": "python3",
        "measured_run_seconds": 10.0, "timeout_basis_path": str(files["timeout_basis_path"]),
        "timeout_basis_sha256": _sha(files["timeout_basis_path"]),
        "placement": {}, "worker_runtime_path": str(files["worker_runtime_path"]),
        "dataset_manifest_path": str(files["dataset_manifest_path"]),
        "lease_paths": [str(tmp_path / "gpu0.lock"), str(tmp_path / "cpus-0-3.lock")],
        "own_pids": [1234], "worker_pids": [], "unisolated_reason": "synthetic smoke test",
        "worker_cpu_list": [0, 1, 2, 3], "worker_memory_limit": "8G",
        "worker_cgroup_parent": "/sys/fs/cgroup/synthetic",
        "paper_file_pins": {relative: _sha(Path(__file__).parents[2] / relative) for relative in (
            "r1/c3/d3c_smoke.py", "r1/c3/d3c_control.py", "r1/c3/d3c_runner.py")},
        "harness_file_pins": {"src/autoresearch/trackg/campaign_v2_diff.py": _sha(harness_pin)},
        "fixture_e1_record_path": str(files["fixture_e1_record_path"]),
        "fixture_e1_record_sha256": _sha(files["fixture_e1_record_path"]),
        "proposer_identity_path": str(files["proposer_identity_path"]),
        "proposer_identity_sha256": _sha(files["proposer_identity_path"]),
        "proposer_attestation_path": str(files["proposer_attestation_path"]),
        "proposer_attestation_sha256": _sha(files["proposer_attestation_path"]),
    }
    payload["pins"].update({
        "arms_frozen_record": _sha(files["arms_record_path"]),
        "a2_constants": _sha(files["constants_path"]),
        "sidecar": _sha(files["sidecar_runtime_path"]),
        "worker_runtime": _sha(files["worker_runtime_path"]),
        "dataset": _sha(files["dataset_manifest_path"]),
        "analysis": _sha(Path(O.__file__)),
        "start_code": S._node_code_manifest(node)[0],
    })
    worker = payload["worker"]
    runtime["placement"] = {
        "schema": P.REQUEST_SCHEMA, "host": worker["host"], "mode": "beside_worker",
        "worker_gpu_uuid": worker["gpu_uuid"], "sidecar_gpu_uuid": worker["gpu_uuid"],
        "endpoint_gpu_uuid": worker["gpu_uuid"], "required_worker_mib": worker["required_mib"],
        "required_sidecar_mib": 4096, "headroom_mib": 2048, "max_foreign_processes": 0,
        "deployment_digest": payload["pins"]["a5_model"], "lease_path": runtime["lease_paths"][0],
    }
    runtime_path = tmp_path / "runtime.json"
    runtime_path.write_text(json.dumps(runtime, indent=1, sort_keys=True) + "\n")
    payload["notes"]["smoke_runtime_sha256"] = _sha(runtime_path)
    launch_path = tmp_path / "launch.json"
    launch_path.write_text(json.dumps(payload, indent=1, sort_keys=True) + "\n")
    focused_checks = {}
    focused_outputs = {
        "fixture": {"static_verify_seeds": [201, 202], "per_call_verify_seeds": [[79203, 79204], [79205, 79206]],
                    "distinct_verify_pairs": True,
                    "static_harness_commit": "0af0a49c4bee598231ab6f2193d3e25a93838a9b",
                    "launch_harness_commit": harness, "skipped": 0},
        "feature_bytes": {"features_bytes_sha256": "a" * 64, "prompt_bytes_sha256": "b" * 64,
                          "model_input_bytes_sha256": "c" * 64, "cache_key": "d" * 64,
                          "call_indices": [20, 21, 79, 80], "tokenizer_scope": "host"},
        "noise_floor_import_closure": {"import_closure_files": ["src/autoresearch/trackg/noise_floor.py"],
                                        "noise_floor_bytes_sha256": "e" * 64},
        "t0_loop_identity": {"t0_identity_pass": True, "t0_files_checked": 1},
        "audit_readiness": {"audit_readiness_pass": True, "protected_partition_reads": 0},
    }
    for key in S.FOCUSED_CHECK_KEYS:
        evidence_path = tmp_path / f"focused-{key}.json"
        command = "python -m pytest -q -p no:cacheprovider -rfE " + " ".join(S.FOCUSED_EXPECTED_TESTS[key])
        evidence = {"schema": S.FOCUSED_EVIDENCE_SCHEMA, "check": key,
                    "pass": True, "command": command, "outputs": focused_outputs[key]}
        if key == "fixture":
            static_log = tmp_path / "fixture-static.log"
            launch_log = tmp_path / "fixture-launch.log"
            static_log.write_text("5 passed in 0.82s\n")
            launch_log.write_text("1 passed in 2.38s\n")
            evidence.pop("command")
            evidence["lanes"] = [
                {"name": "static", "command": "python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_fixed_smoke_fixture.py",
                 "harness_commit": "0af0a49c4bee598231ab6f2193d3e25a93838a9b", "pass": True,
                 "passed": 5, "skipped": 0, "log_path": str(static_log), "log_sha256": _sha(static_log)},
                {"name": "launch", "command": "python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_per_call_integration.py",
                 "harness_commit": harness, "pass": True,
                 "passed": 1, "skipped": 0, "log_path": str(launch_log), "log_sha256": _sha(launch_log)},
            ]
        evidence_path.write_text(json.dumps(evidence) + "\n")
        focused_checks[key] = {"pass": True, "evidence_path": str(evidence_path),
                               "evidence_sha256": _sha(evidence_path)}
    matched_suite = tmp_path / "matched-suite.json"
    matched_suite.write_text(json.dumps({
        "schema": S.MATCHED_SUITE_SCHEMA, "base_commit": paper, "tip_commit": paper,
        "command": "python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests",
        "environment": {"python": "3.11.5", "pytest": "7.4.0", "lightgbm": "absent"},
        "base": {"failed": 105, "passed": 5558, "skipped": 187, "warnings": 2, "errors": 27},
        "tip": {"failed": 105, "passed": 5558, "skipped": 187, "warnings": 2, "errors": 27},
        "base_failure_error_ids": [f"synthetic/id-{i}" for i in range(132)],
        "tip_failure_error_ids": [f"synthetic/id-{i}" for i in range(132)],
        "new_failure_error_ids": [], "missing_failure_error_ids": [], "zero_new_failures": True,
        "focused_checks": focused_checks,
    }) + "\n")
    prior_attempts = tmp_path / "prior-attempts.json"
    prior_attempts.write_text(json.dumps({"schema": S.PRIOR_ATTEMPTS_SCHEMA,
                                          "current_attempt": 1, "attempts": []}) + "\n")
    launch_fixture = tmp_path / "launch-fixture.json"
    launch_fixture.write_text(json.dumps({
        "schema": S.LAUNCH_FIXTURE_SCHEMA, "pass": True, "call_index": 21,
        "record_sha256": _sha(files["fixture_e1_record_path"]),
        "sigma_node": 0.05, "model_digest": payload["pins"]["a5_model"],
        "features_bytes_sha256": "f" * 64, "prompt_bytes_sha256": "1" * 64,
        "model_input_bytes_sha256": "2" * 64, "cache_key": "3" * 64,
    }) + "\n")
    note_path = tmp_path / "note.md"
    note_path.write_text(_note(paper_commit=paper, harness_commit=harness,
                               launch_spec_sha256=_sha(launch_path),
                               independent_review_commit="c" * 40,
                               launch_id_and_fresh_attempt_root=attempt_declaration))
    binding = {
        "schema": S.ADDENDUM_SCHEMA, "note_sha256": _sha(note_path),
        "launch_spec_sha256": _sha(launch_path), "independent_review_commit": "c" * 40,
        "launch_id_and_fresh_attempt_root": attempt_declaration,
        "driver_sha256": _sha(Path(S.__file__)),
        "final_fixture_receipt_path": str(final_fixture),
        "final_fixture_receipt_sha256": _sha(final_fixture),
        "matched_suite_receipt_path": str(matched_suite),
        "matched_suite_receipt_sha256": _sha(matched_suite),
        "launch_fixture_receipt_path": str(launch_fixture),
        "launch_fixture_receipt_sha256": _sha(launch_fixture),
        "prior_attempts_path": str(prior_attempts), "prior_attempts_sha256": _sha(prior_attempts),
        "paper_file_pins_sha256": S._mapping_sha(runtime["paper_file_pins"]),
        "harness_file_pins_sha256": S._mapping_sha(runtime["harness_file_pins"]),
        "snapshot_policy_path": str(snapshot_policy), "snapshot_policy_sha256": _sha(snapshot_policy),
        "pin_supersessions": {},
    }
    binding_path = tmp_path / "binding.json"
    binding_path.write_text("# Synthetic launch binding\n\n```json\n" + json.dumps(binding, indent=1, sort_keys=True) +
                            "\n```\n")
    return {"node": node, "runtime": runtime, "note": note_path, "launch": launch_path,
            "runtime_path": runtime_path, "binding": binding_path, "out": out_root,
            "matched_suite": matched_suite, "final_fixture": final_fixture}


class _Lease:
    def __init__(self, paths):
        self.paths, self.acquired, self.released = paths, False, False

    def acquire(self):
        self.acquired = True
        return self

    def release(self):
        self.released = True


class _Sidecar:
    def __init__(self):
        self.started = self.healthy = self.stopped = False

    def start(self):
        self.started = True

    def wait_healthy(self):
        self.healthy = True

    def stop(self):
        self.stopped = True


def _injected(world, *, fallbacks=0):
    lease, sidecar = _Lease(world["runtime"]["lease_paths"]), _Sidecar()
    spec = R.load_launch(world["launch"])
    fallback_marked = False
    def factory(arm, _node, _seed):
        base = C._fake_campaign(world["node"])
        def run(*, runs_root, record_gate):
            nonlocal fallback_marked
            entries = base(runs_root=runs_root, record_gate=record_gate)
            if arm != "A0":
                for entry in entries:
                    if entry.get("decision") not in {"baseline", "campaign_summary"}:
                        fallback = None
                        if arm == "A5" and fallbacks and not fallback_marked:
                            fallback = "prior_unavailable: synthetic"
                            fallback_marked = True
                        entry["control"] = {"e1": {"action": "execute",
                                                   "forecast": {"fallback": fallback,
                                                                "digest": spec.pins["a5_model"]}},
                                            "keep": {"action": "keep"}}
                (runs_root / "campaign_ledger.jsonl").write_text(
                    "".join(json.dumps(entry, sort_keys=True) + "\n" for entry in entries))
            return entries
        return run
    factory.a5_prior = SimpleNamespace(forecasts=38, fallbacks=fallbacks)
    def admissions(_spec, _runtime, _deployment, _sidecar, _probe, _lease):
        return C._admission(), {"verdict": "PASS"}
    return lease, sidecar, factory, admissions


def _run(world, out, **kwargs):
    return S.run_smoke(world["note"], _sha(world["note"]), world["launch"], world["runtime_path"], out,
                       binding_path=world["binding"], binding_sha256=_sha(world["binding"]), **kwargs)


def _refresh_focused_evidence(world, key, evidence):
    path = Path(world["matched_suite"]).parent / f"focused-{key}.json"
    path.write_text(json.dumps(evidence) + "\n")
    receipt = json.loads(world["matched_suite"].read_text())
    receipt["focused_checks"][key]["evidence_sha256"] = _sha(path)
    world["matched_suite"].write_text(json.dumps(receipt) + "\n")
    return {"matched_suite_receipt_path": str(world["matched_suite"]),
            "matched_suite_receipt_sha256": _sha(world["matched_suite"])}


def _prior_attempt(tmp_path, spec, terminal_payload, *, completed=(), run_worker=None, paper_commit=None,
                   harness_commit=None):
    paper_commit = paper_commit or spec.paper_commit
    harness_commit = harness_commit or spec.harness_commit
    root = tmp_path / "old"
    root.mkdir()
    worker = run_worker or C._admission()
    for arm, node, seed in completed:
        cid = R.campaign_id(spec, arm, node, seed)
        target = root / arm / node / R.instance_id(spec, node, seed)
        target.mkdir(parents=True)
        (target / "run.json").write_text(json.dumps({
            "schema": R.RUN_SCHEMA, "launch_id": spec.launch_id, "attempt": 1,
            "paper_commit": paper_commit, "harness_commit": harness_commit,
            "pins": dict(spec.pins), "campaign": cid, "worker_admission": worker,
        }) + "\n")
        (target / "campaign.json").write_text("{}\n")
        T.seal(target)
    (root / "STOP.json").write_text(json.dumps(terminal_payload) + "\n")
    T.seal(root)
    receipt = {"schema": S.PRIOR_ATTEMPTS_SCHEMA, "current_attempt": 2, "attempts": [{
        "attempt": 1, "launch_id": spec.launch_id, "root": str(root), "paper_commit": paper_commit,
        "seal_sha256": _sha(root / "SHA256SUMS"), "worker_host": spec.worker["host"],
        "worker_gpu_uuid": spec.worker["gpu_uuid"], "gpu_model": spec.gpu_models[N.SMOKE_NODE],
    }]}
    path = tmp_path / "prior.json"
    path.write_text(json.dumps(receipt) + "\n")
    return {"prior_attempts_path": str(path), "prior_attempts_sha256": _sha(path)}, root


def _early_stop(spec, *, failed_unit=None, paper_commit=None, harness_commit=None):
    return {"schema": R.STOP_SCHEMA, "stage": spec.stage, "launch_id": spec.launch_id,
            "attempt": 1, "paper_commit": paper_commit or spec.paper_commit,
            "harness_commit": harness_commit or spec.harness_commit,
            "pins": dict(spec.pins), "campaigns_done": [], "failed_unit": failed_unit,
            "runtime_attestation": None, "admissions": [], "error": "synthetic pre-campaign STOP"}


def test_unsigned_or_wrong_hash_note_refuses_before_attempt_root(tmp_path):
    world = _world(tmp_path)
    out = tmp_path / "attempt"
    world["note"].write_text(_note(approved="false", paper_commit="a" * 40, harness_commit="b" * 40,
                                   launch_spec_sha256="a" * 64, independent_review_commit="c" * 40,
                                   launch_id_and_fresh_attempt_root="unused"))
    with pytest.raises(S.SmokeStop, match="approved: false"):
        _run(world, out)
    world["note"].write_text(_note(paper_commit="a" * 40, harness_commit="b" * 40,
                                   launch_spec_sha256="a" * 64, independent_review_commit="c" * 40,
                                   launch_id_and_fresh_attempt_root="unused"))
    with pytest.raises(S.SmokeStop, match="SHA-256"):
        S.run_smoke(world["note"], "0" * 64, world["launch"], world["runtime_path"], out,
                    binding_path=world["binding"], binding_sha256=_sha(world["binding"]))
    assert not out.exists()


def test_existing_attempt_root_is_refused_before_lease_or_sidecar(tmp_path):
    world = _world(tmp_path)
    lease, sidecar, factory, admissions = _injected(world)
    out = tmp_path / "attempt"
    out.mkdir()
    with pytest.raises(S.SmokeStop, match="exists"):
        _run(world, out, campaign_factory=factory, admission_factory=admissions,
             lease_factory=lambda _paths: lease, sidecar_factory=lambda *_args: sidecar,
             fault_exerciser=lambda _deployment: {})
    assert not lease.acquired and not sidecar.started


def test_approved_smoke_runs_eight_synthetic_campaigns_and_seals(tmp_path):
    world = _world(tmp_path)
    lease, sidecar, factory, admissions = _injected(world)
    out = tmp_path / "attempt"
    summary = _run(world, out, campaign_factory=factory, admission_factory=admissions,
                   lease_factory=lambda _paths: lease, sidecar_factory=lambda *_args: sidecar,
                   fault_exerciser=lambda _deployment: {"synthetic": {"pass": True}})
    assert summary["verdict"] == "PASS" and len(summary["launch"]["campaigns"]) == 8
    assert len(summary["admissions"]) == 8
    assert lease.acquired and lease.released and sidecar.started and sidecar.healthy and sidecar.stopped
    assert json.loads((out / "smoke-summary.json").read_text()) == summary
    assert (out / "SHA256SUMS").is_file()


def test_fallback_above_one_percent_is_a_sealed_stop(tmp_path):
    world = _world(tmp_path)
    lease, sidecar, factory, admissions = _injected(world, fallbacks=1)
    out = tmp_path / "attempt"
    with pytest.raises(S.SmokeStop, match="smoke acceptance STOP"):
        _run(world, out, campaign_factory=factory, admission_factory=admissions,
             lease_factory=lambda _paths: lease, sidecar_factory=lambda *_args: sidecar,
             fault_exerciser=lambda _deployment: {})
    assert json.loads((out / "smoke-summary.json").read_text())["verdict"] == "STOP"
    assert lease.released and sidecar.stopped


def test_live_driver_refuses_macos_before_model_or_lease(tmp_path, monkeypatch):
    world = _world(tmp_path)
    monkeypatch.setattr(S.sys, "platform", "darwin")
    monkeypatch.setattr(S, "_validate_live_checkout", lambda *_args: None)
    monkeypatch.setattr(S, "_validate_harness_checkout", lambda *_args: None)
    def forbidden(*_args, **_kwargs):
        raise AssertionError("model deployment must not load on macOS")
    monkeypatch.setattr(S, "load_deployment", forbidden)
    with pytest.raises(S.SmokeStop, match="refuses macOS"):
        _run(world, tmp_path / "attempt")
    assert (tmp_path / "attempt" / "STOP.json").is_file()
    assert (tmp_path / "attempt" / "SHA256SUMS").is_file()


def test_sidecar_fault_stub_classifies_all_four_replies():
    deployment = SimpleNamespace(digest="a" * 64, version="A5/synthetic")
    fallback = SimpleNamespace(forecast=lambda _row: Forecast(
        probs=(1.0 / 12,) * 12, version="A1/synthetic", digest="1" * 64, latency_s=0.0))
    record = S.exercise_sidecar_faults(deployment, fallback_prior=fallback)
    assert set(record) == {"normal", "malformed", "digest_mismatch", "disconnect"}
    assert record["digest_mismatch"]["classification"] == "protocol_stop"
    assert record["disconnect"]["classification"] == "infrastructure_loss"


def test_fault_forecaster_uses_real_forecast_online_and_pinned_a1(tmp_path, monkeypatch):
    from r1.c3.d3_sidecar import D3SidecarPrior
    from r1.c3.train import serialize

    class Whitespace:
        def __call__(self, text, add_special_tokens=False):
            return {"input_ids": text.split()}

    world = _world(tmp_path)
    a1 = [0.2] * 5 + [0.0] * 7
    constants_path = Path(world["runtime"]["constants_path"])
    constants_path.write_text(json.dumps({"nodes": {N.SMOKE_NODE: {
        "sigma_node": 0.05, "A1": a1, "A2": [1.0 / 12] * 12,
    }}}) + "\n")
    launch = json.loads(world["launch"].read_text())
    launch["pins"]["a2_constants"] = _sha(constants_path)
    world["launch"].write_text(json.dumps(launch, indent=1, sort_keys=True) + "\n")
    monkeypatch.setattr(serialize, "pool_tokenizers", lambda **_kwargs: {"whitespace": Whitespace()})
    spec = R.load_launch(world["launch"])
    deployment = SimpleNamespace(digest=spec.pins["a5_model"], version="A5/d3c-smoke")

    forecaster, fallback = S._fault_forecaster(spec, world["runtime"], deployment)
    assert fallback.version.startswith("A1/")
    assert fallback.forecast({"node": N.SMOKE_NODE}).probs == tuple(a1)
    with S.stub_sidecar(deployment, "malformed") as url:
        prior = D3SidecarPrior(url, fallback, name="A5", expected_digest=deployment.digest)
        forecast = forecaster(prior)
        assert forecast.fallback.startswith("prior_unavailable")
        assert forecast.info["fallback_version"] == fallback.version
        assert forecast.info["fallback_digest"] == fallback.digest

    record = S.exercise_sidecar_faults(deployment, forecaster, fallback_prior=fallback)
    assert set(record) == {"normal", "malformed", "digest_mismatch", "disconnect"}
    assert record["normal"]["pass"] is True
    assert record["malformed"]["pass"] is True
    assert record["digest_mismatch"]["classification"] == "protocol_stop"
    assert record["disconnect"]["classification"] == "infrastructure_loss"


def test_signed_note_accepts_addendum_resolved_pins(tmp_path):
    world = _world(tmp_path)
    old_note_sha = _sha(world["note"])
    text = world["note"].read_text()
    for key in ("launch_spec_sha256", "independent_review_commit", "launch_id_and_fresh_attempt_root"):
        text = re.sub(rf"^{key}: .*$", f"{key}: <pin>", text, flags=re.MULTILINE)
    world["note"].write_text(text)
    new_note_sha = _sha(world["note"])
    world["binding"].write_text(world["binding"].read_text().replace(old_note_sha, new_note_sha))
    lease, sidecar, factory, admissions = _injected(world)
    summary = _run(world, tmp_path / "attempt", campaign_factory=factory, admission_factory=admissions,
                   lease_factory=lambda _paths: lease, sidecar_factory=lambda *_args: sidecar,
                   fault_exerciser=lambda _deployment: {})
    assert summary["verdict"] == "PASS"
    assert summary["classification"] == "ENGINEERING_ONLY"
    assert summary["evidence_authority"] is False
    assert all(campaign["smoke_validation"]["baseline_ok"] for campaign in summary["campaigns"])
    for campaign in summary["campaigns"]:
        validation = campaign["smoke_validation"]
        assert validation["run_outcome_counts"]["ok"] == campaign["summary"]["worker_runs"]
        assert validation["run_outcome_counts"]["divergent"] == 0
        assert validation["shortest_run_seconds"] == 1.0
        assert validation["card_to_itself"] is True
        assert campaign["card_to_itself"] is True


def test_real_draft_signature_passes_binding_validation(tmp_path, monkeypatch):
    world = _world(tmp_path)
    fixture = tmp_path / "signed-draft.md"
    fixture.write_bytes((Path(__file__).parent / "fixtures/d3c_smoke_note_d9adc780_signed.md").read_bytes())
    note, note_sha = S.load_signed_note(fixture, _sha(fixture))
    runtime = world["runtime"]
    binding = json.loads("\n".join(S._fenced_blocks(world["binding"].read_text())[-1]))
    binding.update({
        "note_sha256": note_sha,
        "launch_spec_sha256": "1" * 64,
        "independent_review_commit": "c" * 40,
        "launch_id_and_fresh_attempt_root": "d3c-real-draft-a01:/synthetic/attempt",
        "driver_sha256": _sha(Path(S.__file__)),
        "paper_file_pins_sha256": S._mapping_sha(runtime["paper_file_pins"]),
        "harness_file_pins_sha256": S._mapping_sha(runtime["harness_file_pins"]),
    })
    policy = json.loads(Path(binding["snapshot_policy_path"]).read_text())
    spec = SimpleNamespace(
        paper_commit=note["paper_commit"], harness_commit=note["harness_commit"],
        baseline_policy=note["baseline_policy"], verify_seed_policy=note["verify_seed_policy"],
        notes={"smoke_runtime_sha256": "2" * 64,
               "independent_review_commit": binding["independent_review_commit"],
               "launch_id_and_fresh_attempt_root": binding["launch_id_and_fresh_attempt_root"]},
        pins={"dataset": policy["dataset_manifest_sha256"]},
        gpu_models={N.SMOKE_NODE: "NVIDIA GeForce RTX 4090"},
        worker={"gpu_uuid": "GPU-11111111-1111-1111-1111-111111111111"},
    )
    monkeypatch.setattr(S, "_git_ancestor", lambda *_args: None)
    monkeypatch.setattr(S, "_validate_final_fixture_receipt", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(S, "_validate_matched_suite_receipt", lambda *_args, **_kwargs: {})
    assert S.validate_bindings(note, spec, runtime, launch_spec_sha256="1" * 64,
                               runtime_sha256="2" * 64, binding=binding) == {}

    stale = dict(runtime)
    attestation_path = Path(stale["proposer_attestation_path"])
    attestation = json.loads(attestation_path.read_text())
    attestation["observed_utc"] = "2026-12-12T23:59:59Z"
    attestation_path.write_text(json.dumps(attestation) + "\n")
    stale["proposer_attestation_sha256"] = _sha(attestation_path)
    with pytest.raises(S.SmokeStop, match="stale"):
        S.validate_bindings(note, spec, stale, launch_spec_sha256="1" * 64,
                            runtime_sha256="2" * 64, binding=binding)


def test_runtime_requires_worker_resources_and_safe_placement(tmp_path):
    world = _world(tmp_path)
    spec = R.load_launch(world["launch"])
    runtime = dict(world["runtime"])
    runtime["worker_cpu_list"] = [0, 1, 2, 3, 8]
    with pytest.raises(S.SmokeStop, match="exclude 8-11"):
        S.validate_runtime_files(spec, runtime)
    runtime["worker_cpu_list"] = [0, 1, 2, 3]
    runtime["placement"] = dict(runtime["placement"])
    for key in ("worker_gpu_uuid", "sidecar_gpu_uuid", "endpoint_gpu_uuid"):
        runtime["placement"][key] = "GPU-22222222-2222-2222-2222-222222222222"
    with pytest.raises(S.SmokeStop, match="placement request differs"):
        S.validate_runtime_files(spec, runtime)


@pytest.mark.parametrize("root_kind,label", [
    ("paper", "paper checkout"), ("harness", "harness checkout"), ("node", "node tree"),
])
def test_output_root_inside_checkout_is_refused(tmp_path, root_kind, label):
    world = _world(tmp_path)
    root = {"paper": Path(S.__file__).resolve().parents[2],
            "harness": Path(world["runtime"]["harness_root"]),
            "node": Path(world["runtime"]["node_dir"])}[root_kind]
    out = root / "d3c-smoke-out"
    with pytest.raises(S.SmokeStop, match=f"outside the {label}"):
        _run(world, out)
    assert not out.exists()


def test_failed_baseline_seals_engineering_stop(tmp_path, monkeypatch):
    world = _world(tmp_path)
    monkeypatch.setattr(S.O, "_account_campaign", lambda *_args, **_kwargs: {"failed_proposals": 0})
    monkeypatch.setattr(S.O, "_check_ended_on", lambda *_args: None)
    lease, sidecar, factory, admissions = _injected(world)

    def failed_baseline_factory(arm, node, seed):
        base = factory(arm, node, seed)
        def run(*, runs_root, record_gate):
            entries = base(runs_root=runs_root, record_gate=record_gate)
            for entry in entries:
                if entry.get("decision") == "baseline":
                    entry["final_outcome"] = {"kind": "divergent"}
            (runs_root / "campaign_ledger.jsonl").write_text(
                "".join(json.dumps(entry, sort_keys=True) + "\n" for entry in entries))
            return entries
        return run

    failed_baseline_factory.a5_prior = factory.a5_prior
    with pytest.raises(S.SmokeStop, match="baseline did not complete successfully"):
        _run(world, tmp_path / "attempt", campaign_factory=failed_baseline_factory,
             admission_factory=admissions, lease_factory=lambda _paths: lease,
             sidecar_factory=lambda *_args: sidecar, fault_exerciser=lambda _deployment: {})
    stop = json.loads((tmp_path / "attempt/STOP.json").read_text())
    assert stop["classification"] == "ENGINEERING_ONLY"
    assert stop["evidence_authority"] is False


def test_resource_limits_bind_gpu_cpu_memory_and_cgroup(tmp_path):
    world = _world(tmp_path)
    spec = R.load_launch(world["launch"])
    class Limits:
        def __init__(self, **kwargs):
            self.kwargs = kwargs
    limits = S.build_resource_limits(spec, world["runtime"], SimpleNamespace(ResourceLimits=Limits))
    assert limits.kwargs["gpu_uuids"] == (spec.worker["gpu_uuid"],)
    assert limits.kwargs["cpu_list"] == (0, 1, 2, 3)
    assert limits.kwargs["memory_method"] == "external"
    assert limits.kwargs["external_limit"] == "8G"
    assert limits.kwargs["cgroup_parent"] == "/sys/fs/cgroup/synthetic"


def test_namespace_precondition_failure_refuses_before_attempt(tmp_path, monkeypatch):
    world = _world(tmp_path)
    def forbidden(_spec):
        raise R.D3CRunnerError("synthetic namespace collision")
    monkeypatch.setattr(S.R, "check_preconditions", forbidden)
    with pytest.raises(R.D3CRunnerError, match="namespace collision"):
        _run(world, tmp_path / "attempt")
    assert not (tmp_path / "attempt").exists()


def test_operational_failure_seals_stop(tmp_path):
    world = _world(tmp_path)
    lease, sidecar, factory, admissions = _injected(world)
    def busy():
        raise S.SmokeStop("synthetic busy lease")
    lease.acquire = busy
    with pytest.raises(S.SmokeStop, match="busy lease"):
        _run(world, tmp_path / "attempt", campaign_factory=factory, admission_factory=admissions,
             lease_factory=lambda _paths: lease, sidecar_factory=lambda *_args: sidecar,
             fault_exerciser=lambda _deployment: {})
    assert (tmp_path / "attempt" / "STOP.json").is_file()
    assert (tmp_path / "attempt" / "SHA256SUMS").is_file()
    assert not (tmp_path / "attempt" / "smoke-summary.json").exists()


def test_cleanup_failure_never_leaves_sealed_pass(tmp_path):
    world = _world(tmp_path)
    lease, sidecar, factory, admissions = _injected(world)
    def bad_stop():
        raise S.SmokeStop("synthetic nonzero sidecar exit")
    sidecar.stop = bad_stop
    with pytest.raises(S.SmokeStop, match="cleanup failed"):
        _run(world, tmp_path / "attempt", campaign_factory=factory, admission_factory=admissions,
             lease_factory=lambda _paths: lease, sidecar_factory=lambda *_args: sidecar,
             fault_exerciser=lambda _deployment: {})
    assert (tmp_path / "attempt" / "STOP.json").is_file()
    assert (tmp_path / "attempt" / "SHA256SUMS").is_file()
    assert not (tmp_path / "attempt" / "smoke-summary.json").exists()
    assert lease.released


def test_zero_a5_forecasts_is_a_sealed_stop(tmp_path, monkeypatch):
    world = _world(tmp_path)
    lease, sidecar, factory, admissions = _injected(world)
    factory.a5_prior.forecasts = 0
    factory.a5_prior.fallbacks = 0
    monkeypatch.setattr(S, "_ledger_a5_counts", lambda _records: (0, 0))
    with pytest.raises(S.SmokeStop, match="no_fresh_a5_forecasts"):
        _run(world, tmp_path / "attempt", campaign_factory=factory, admission_factory=admissions,
             lease_factory=lambda _paths: lease, sidecar_factory=lambda *_args: sidecar,
             fault_exerciser=lambda _deployment: {})
    assert json.loads((tmp_path / "attempt" / "smoke-summary.json").read_text())["verdict"] == "STOP"


def test_protected_runtime_path_is_refused_before_read(tmp_path):
    world = _world(tmp_path)
    spec = R.load_launch(world["launch"])
    runtime = dict(world["runtime"])
    runtime["dataset_manifest_path"] = str(tmp_path / "labels" / "dataset.json")
    with pytest.raises(S.SmokeStop, match="protected test/evaluation/label path"):
        S.validate_runtime_files(spec, runtime)


def test_live_checkout_requires_exact_head_and_detached(tmp_path, monkeypatch):
    world = _world(tmp_path)
    spec = R.load_launch(world["launch"])
    def wrong_head(cmd, **_kwargs):
        return "0" * 40 if "rev-parse" in cmd else ""
    monkeypatch.setattr(S.subprocess, "check_output", wrong_head)
    monkeypatch.setattr(S.subprocess, "call", lambda *_args, **_kwargs: 1)
    with pytest.raises(S.SmokeStop, match="HEAD differs"):
        S._validate_live_checkout(tmp_path, spec)
    def right_head(cmd, **_kwargs):
        return spec.paper_commit if "rev-parse" in cmd else ""
    monkeypatch.setattr(S.subprocess, "check_output", right_head)
    monkeypatch.setattr(S.subprocess, "call", lambda *_args, **_kwargs: 0)
    with pytest.raises(S.SmokeStop, match="detached"):
        S._validate_live_checkout(tmp_path, spec)


def test_matched_suite_receipt_must_be_zero_new_failures(tmp_path):
    world = _world(tmp_path)
    spec = R.load_launch(world["launch"])
    note, _ = S.load_signed_note(world["note"], _sha(world["note"]))
    payload = json.loads(world["matched_suite"].read_text())
    payload["zero_new_failures"] = False
    payload["new_failure_error_ids"] = ["synthetic/new-failure"]
    world["matched_suite"].write_text(json.dumps(payload) + "\n")
    binding = {"matched_suite_receipt_path": str(world["matched_suite"]),
               "matched_suite_receipt_sha256": _sha(world["matched_suite"])}
    with pytest.raises(S.SmokeStop, match="zero-new-failure"):
        S._validate_matched_suite_receipt(binding, note, spec)


def test_attempt_root_declaration_must_match_exact_path(tmp_path):
    world = _world(tmp_path)
    spec = R.load_launch(world["launch"])
    binding = {"launch_id_and_fresh_attempt_root": "another-attempt"}
    with pytest.raises(S.SmokeStop, match="exact output root"):
        S._validate_attempt_root_binding(spec, binding, tmp_path / "different")


def test_verify_block_requires_exact_per_call_smoke_pairs(tmp_path):
    world = _world(tmp_path)
    spec = R.load_launch(world["launch"])
    seed = N.SMOKE_INSTANCE_SEEDS[0]
    pair = spec.verify_seeds(seed, 2)
    entry = {"step": 2, "verify": {
        "r": 2, "complete": True, "charged_worker_runs": 4,
        "pairs": [{"seed": pair[0]}, {"seed": pair[1]}],
        "planned_runs": [
            {"pair_index": 1, "role": "candidate", "seed": pair[0]},
            {"pair_index": 1, "role": "incumbent", "seed": pair[0]},
            {"pair_index": 2, "role": "candidate", "seed": pair[1]},
            {"pair_index": 2, "role": "incumbent", "seed": pair[1]},
        ],
        "runs": [{"executed": True} for _ in range(4)],
    }}
    S._validate_verify_block(entry, spec, "A2", N.SMOKE_NODE, seed)
    entry["verify"]["pairs"][1]["seed"] = pair[1] + 1
    with pytest.raises(S.SmokeStop, match="per-call smoke seed law"):
        S._validate_verify_block(entry, spec, "A2", N.SMOKE_NODE, seed)


def test_shared_card_timeout_is_reclassified_as_infrastructure(tmp_path):
    class FakeOutcome:
        def __init__(self, kind, reason="", **detail):
            self.kind, self.reason, self.detail = kind, reason, detail
        def to_dict(self):
            return {"kind": self.kind, "reason": self.reason, "detail": self.detail}
        @classmethod
        def infrastructure_failure(cls, reason, **detail):
            return cls("infrastructure_failure", reason, **detail)
    class OutcomeMod:
        RunOutcome = FakeOutcome
        INFRASTRUCTURE_FAILURE = "infrastructure_failure"
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    (run_dir / "run.log").write_text("synthetic worker log\n")
    result = SimpleNamespace(run_dir=run_dir, outcome=FakeOutcome("divergent", "timeout"),
                             record={"process": {"timed_out": True}, "outcome": {"kind": "divergent"}})
    replacement = S._apply_shared_resource_reclassification(
        result, SimpleNamespace(foreign_seen=True), OutcomeMod)
    assert replacement.kind == OutcomeMod.INFRASTRUCTURE_FAILURE
    assert replacement.reason == "shared_card_resource_loss"
    assert result.record["outcome"]["kind"] == OutcomeMod.INFRASTRUCTURE_FAILURE


def test_real_sidecar_fixture_contract_and_counter_reset(monkeypatch):
    deployment = SimpleNamespace(digest="a" * 64, version="A5/synthetic")
    online = SimpleNamespace(cache_key="b" * 64, features_bytes=b"features", prompt_bytes=b"prompt",
                             model_input_bytes=b"model-input")
    identity = {"call_index": 21, "record_sha256": "c" * 64, "sigma_node": 0.05,
                "model_digest": deployment.digest}
    monkeypatch.setattr(S, "_fixed_fixture_parts", lambda *_args: (online, identity))
    prior = SimpleNamespace(forecasts=9, fallbacks=2)
    factory = SimpleNamespace(
        timed_a5_forecast=lambda _online: Forecast(
            probs=(1.0 / 12,) * 12, version=deployment.version, digest=deployment.digest, latency_s=0.1),
        a5_prior=prior)
    record = S._exercise_real_sidecar_fixture(None, {}, deployment, factory)
    assert record["pass"] is True and record["protected_partition_reads"] == 0
    assert {field: record[field] for field in S.LAUNCH_FIXTURE_IDENTITY_FIELDS} == identity
    assert prior.forecasts == 0 and prior.fallbacks == 0


def _launch_fixture_row(**overrides):
    row = {"call_index": 21, "record_sha256": "a" * 64, "sigma_node": 0.004375999475774913,
           "model_digest": "b" * 64, "features_bytes_sha256": "c" * 64,
           "prompt_bytes_sha256": "d" * 64, "model_input_bytes_sha256": "e" * 64,
           "cache_key": "f" * 64}
    row.update(overrides)
    return row


def test_launch_fixture_identity_stops_when_the_focused_call20_is_bound():
    live = _launch_fixture_row()  # the fixed E1 record at call 21, runtime sigma and A5 digest
    receipt = _launch_fixture_row(call_index=20, record_sha256="9" * 64, sigma_node=0.05,
                                  model_digest="8" * 64)
    with pytest.raises(S.SmokeStop, match="identity differs at call_index"):
        S._check_launch_fixture(live, receipt)


def test_launch_fixture_accepts_matched_identity_and_rejects_a_digest():
    expected = _launch_fixture_row()
    S._check_launch_fixture(_launch_fixture_row(), expected)
    with pytest.raises(S.SmokeStop, match="features_bytes_sha256 differs"):
        S._check_launch_fixture(_launch_fixture_row(features_bytes_sha256="0" * 64), expected)


def test_launch_fixture_receipt_must_bind_this_record_and_a5_model(tmp_path):
    receipt = tmp_path / "launch-fixture.json"
    receipt.write_text(json.dumps({"schema": S.LAUNCH_FIXTURE_SCHEMA, "pass": True,
                                   **_launch_fixture_row()}) + "\n")
    runtime = {"fixture_e1_record_sha256": "a" * 64}
    spec = SimpleNamespace(pins={"a5_model": "b" * 64})
    binding = {"launch_fixture_receipt_path": str(receipt),
               "launch_fixture_receipt_sha256": _sha(receipt)}
    assert S._validate_launch_fixture_receipt(binding, runtime, spec)["call_index"] == 21
    with pytest.raises(S.SmokeStop, match="another fixed E1 record"):
        S._validate_launch_fixture_receipt(
            binding, {"fixture_e1_record_sha256": "7" * 64}, spec)
    with pytest.raises(S.SmokeStop, match="another A5 model digest"):
        S._validate_launch_fixture_receipt(
            binding, runtime, SimpleNamespace(pins={"a5_model": "6" * 64}))


def test_co_tenancy_record_contains_no_foreign_pids(tmp_path, monkeypatch):
    cgroup = tmp_path / "cgroup"
    child = cgroup / "ar_run"
    child.mkdir(parents=True)
    (child / "cgroup.procs").write_text(str(os.getpid()) + "\n")
    runtime = {"worker_cgroup_parent": str(cgroup), "own_pids": [1234]}
    rows = f"GPU-11111111-1111-1111-1111-111111111111,{os.getpid()},N/A\n" \
           "GPU-11111111-1111-1111-1111-111111111111,1234,N/A\n" \
           "GPU-11111111-1111-1111-1111-111111111111,999999,200\n"
    monkeypatch.setattr(S.subprocess, "check_output", lambda *_args, **_kwargs: rows)
    monitor = S._CoTenancyMonitor(runtime, "GPU-11111111-1111-1111-1111-111111111111",
                                  sidecar_pid=1234, ignored_cgroups=set())
    monitor.sample()
    record = monitor.record("s001", 0.0, 1.0)
    assert record["foreign_seen"] is True and record["peak_foreign_count"] == 1
    assert record["peak_foreign_memory_mib"] == 200
    assert record["card_to_itself"] is False
    assert record["foreign_samples"] == [{
        "sample": 1, "time_s": record["foreign_sample_times_s"][0],
        "time_utc": record["foreign_samples"][0]["time_utc"],
        "count": 1, "memory_mib": 200, "unknown_memory_count": 0}]
    assert record["foreign_sample_times_s"] == [record["foreign_samples"][0]["time_s"]]
    assert record["foreign_samples"][0]["time_s"] >= 0
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z",
                        record["foreign_samples"][0]["time_utc"])
    assert "999999" not in json.dumps(record)


def _co_tenancy_runtime(tmp_path):
    cgroup = tmp_path / "cgroup"
    child = cgroup / "ar_run"
    child.mkdir(parents=True)
    (child / "cgroup.procs").write_text(str(os.getpid()) + "\n")
    return {"worker_cgroup_parent": str(cgroup), "own_pids": [1234]}


def test_co_tenancy_transient_failure_then_success_continues_and_records(tmp_path, monkeypatch):
    runtime = _co_tenancy_runtime(tmp_path)
    calls = {"n": 0, "timeouts": []}
    sleeps = []
    def fake_check_output(*_args, **kwargs):
        calls["n"] += 1
        calls["timeouts"].append(kwargs.get("timeout"))
        if calls["n"] == 1:
            raise subprocess.CalledProcessError(-9, ["nvidia-smi"])
        return f"GPU-11111111-1111-1111-1111-111111111111,{os.getpid()},100\n"
    monkeypatch.setattr(S.subprocess, "check_output", fake_check_output)
    monkeypatch.setattr(S.time, "sleep", sleeps.append)
    monitor = S._CoTenancyMonitor(runtime, "GPU-11111111-1111-1111-1111-111111111111",
                                  ignored_cgroups=set())
    monitor.sample()
    record = monitor.record("s001", 0.0, 1.0)
    assert monitor.errors == [] and record["samples"] == 1
    assert record["foreign_seen"] is False
    assert record["retry_count"] == 1 and len(record["retry_errors"]) == 1
    assert "nvidia-smi co-tenancy sample failed" in record["retry_errors"][0]
    assert sleeps == [0.5] and calls["n"] == 2
    assert calls["timeouts"] == [S._CoTenancyMonitor.SAMPLE_TIMEOUT_S] * 2


def test_co_tenancy_three_failed_retries_stop(tmp_path, monkeypatch):
    runtime = _co_tenancy_runtime(tmp_path)
    calls = {"n": 0}
    sleeps = []
    def fake_check_output(*_args, **_kwargs):
        calls["n"] += 1
        raise subprocess.TimeoutExpired(["nvidia-smi"], S._CoTenancyMonitor.SAMPLE_TIMEOUT_S)
    monkeypatch.setattr(S.subprocess, "check_output", fake_check_output)
    monkeypatch.setattr(S.time, "sleep", sleeps.append)
    monitor = S._CoTenancyMonitor(runtime, "GPU-11111111-1111-1111-1111-111111111111",
                                  ignored_cgroups=set())
    monitor.sample()
    record = monitor.record("s001", 0.0, 1.0)
    assert calls["n"] == 4 and sleeps == [0.5, 1.0, 2.0]
    assert record["retry_count"] == 3 and len(record["retry_errors"]) == 3
    assert len(record["errors"]) == 1
    with pytest.raises(S.SmokeStop, match="co-tenancy monitoring failed"):
        S._stop_or_reclassify_co_tenancy(
            SimpleNamespace(outcome=None), monitor, None, "s001", {}, record)


def test_co_tenancy_unparsable_output_is_retried(tmp_path, monkeypatch):
    runtime = _co_tenancy_runtime(tmp_path)
    responses = iter(["GPU-11111111-1111-1111-1111-111111111111,999999,200,extra\n", ""])
    sleeps = []
    monkeypatch.setattr(S.subprocess, "check_output", lambda *_args, **_kwargs: next(responses))
    monkeypatch.setattr(S.time, "sleep", sleeps.append)
    monitor = S._CoTenancyMonitor(runtime, "GPU-11111111-1111-1111-1111-111111111111",
                                  ignored_cgroups=set())
    monitor.sample()
    record = monitor.record("s001", 0.0, 1.0)
    assert monitor.errors == [] and record["samples"] == 1
    assert record["retry_count"] == 1 and "unparsable compute-app row" in record["retry_errors"][0]
    assert "999999" not in json.dumps(record)
    assert sleeps == [0.5]


def test_co_tenancy_foreign_process_on_retry_continues_and_marks_false(tmp_path, monkeypatch):
    runtime = _co_tenancy_runtime(tmp_path)
    calls = {"n": 0}
    sleeps = []
    def fake_check_output(*_args, **_kwargs):
        calls["n"] += 1
        if calls["n"] == 1:
            raise subprocess.CalledProcessError(-9, ["nvidia-smi"])
        return f"GPU-11111111-1111-1111-1111-111111111111,{os.getpid()},100\n" \
               "GPU-11111111-1111-1111-1111-111111111111,999999,200\n"
    monkeypatch.setattr(S.subprocess, "check_output", fake_check_output)
    monkeypatch.setattr(S.time, "sleep", sleeps.append)
    monitor = S._CoTenancyMonitor(runtime, "GPU-11111111-1111-1111-1111-111111111111",
                                  ignored_cgroups=set())
    monitor.sample()
    record = monitor.record("s001", 0.0, 1.0)
    assert record["retry_count"] == 1 and len(record["retry_errors"]) == 1
    assert record["foreign_seen"] is True and record["peak_foreign_count"] == 1
    assert record["peak_foreign_memory_mib"] == 200
    assert record["card_to_itself"] is False
    assert record["foreign_samples"][0]["count"] == 1
    assert record["foreign_samples"][0]["memory_mib"] == 200
    assert "999999" not in json.dumps(record)
    result = SimpleNamespace(outcome=SimpleNamespace(kind="ok", reason=""),
                             record={"process": {"timed_out": False}}, run_dir=tmp_path)
    state: dict = {}
    S._stop_or_reclassify_co_tenancy(result, monitor, None, "s001", state, record)
    assert state == {}
    assert record["card_to_itself"] is False
    assert result.record["card_to_itself"] is False


def test_co_tenancy_foreign_with_oom_still_stops(tmp_path):
    class FakeOutcome:
        def __init__(self, kind, reason="", **detail):
            self.kind, self.reason, self.detail = kind, reason, detail
        def to_dict(self):
            return {"kind": self.kind, "reason": self.reason, "detail": self.detail}
        @classmethod
        def infrastructure_failure(cls, reason, **detail):
            return cls("infrastructure_failure", reason, **detail)
    class OutcomeMod:
        RunOutcome = FakeOutcome
        INFRASTRUCTURE_FAILURE = "infrastructure_failure"
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    (run_dir / "run.log").write_text("RuntimeError: CUDA out of memory\n")
    result = SimpleNamespace(run_dir=run_dir, outcome=FakeOutcome("divergent", "oom"),
                             record={"process": {"timed_out": False}, "outcome": {"kind": "divergent"}})
    monitor = SimpleNamespace(errors=[], foreign_seen=True, peak_foreign_count=1,
                              peak_foreign_memory_mib=200, sidecar_peak_memory_mib=0)
    state: dict = {}
    record = {"card_to_itself": False}
    S._stop_or_reclassify_co_tenancy(result, monitor, OutcomeMod, "s001", state, record)
    assert state["shared_resource_loss"] is True
    assert record["shared_resource_reclassification"]["reason"] == "shared_card_resource_loss"
    assert record["shared_resource_reclassification"]["detail"] == {
        "original_reason": "oom", "timeout": False, "oom": True}
    assert result.record["outcome"]["kind"] == "infrastructure_failure"
    assert result.record["card_to_itself"] is False


def test_co_tenancy_monitor_keeps_sampling_after_foreign(tmp_path, monkeypatch):
    runtime = _co_tenancy_runtime(tmp_path)
    monitor = S._CoTenancyMonitor(runtime, "GPU-11111111-1111-1111-1111-111111111111",
                                  ignored_cgroups=set(), interval_s=0.001)
    calls = {"n": 0}
    def fake_check_output(*_args, **_kwargs):
        calls["n"] += 1
        if calls["n"] == 1:
            return "GPU-11111111-1111-1111-1111-111111111111,999999,200\n"
        if calls["n"] >= 3:
            monitor.stop_event.set()
        return f"GPU-11111111-1111-1111-1111-111111111111,{os.getpid()},100\n"
    monkeypatch.setattr(S.subprocess, "check_output", fake_check_output)
    monitor._run()
    record = monitor.record("s001", 0.0, 1.0)
    assert calls["n"] >= 3 and record["samples"] == calls["n"]
    assert monitor.errors == [] and record["errors"] == []
    assert record["foreign_seen"] is True and record["card_to_itself"] is False
    assert len(record["foreign_samples"]) == 1


def test_campaign_card_to_itself_flag_and_admission_with_foreign_stops(tmp_path, monkeypatch):
    assert S._campaign_card_to_itself([]) is True
    assert S._campaign_card_to_itself([{"foreign_seen": False}]) is True
    assert S._campaign_card_to_itself([{"foreign_seen": False}, {"foreign_seen": True}]) is False
    world = _world(tmp_path)
    spec = R.load_launch(world["launch"])
    gpu = spec.worker["gpu_uuid"]
    card = C._worker_card(gpu_uuid=gpu, compute_apps=[
        {"gpu_uuid": gpu, "pid": 10, "used_memory_mib": 500},
        {"gpu_uuid": gpu, "pid": 99, "used_memory_mib": 100}], own_pids=[10])
    monkeypatch.setattr(S.P, "admit", lambda *_args, **_kwargs: {"verdict": "PASS"})
    monkeypatch.setattr(S.P.Request, "from_mapping", lambda payload: payload)
    monkeypatch.setattr(S.P.Observation, "from_mapping", lambda payload: payload)
    with pytest.raises(S.SmokeStop, match="worker/placement admission failed"):
        S._admissions(spec, world["runtime"], None, None, lambda *_args: (card, {}), None)


def test_final_fixture_receipt_requires_no_skips_and_no_protected_reads(tmp_path):
    world = _world(tmp_path)
    spec = R.load_launch(world["launch"])
    payload = json.loads(world["final_fixture"].read_text())
    payload["pytest_skipped"] = 1
    world["final_fixture"].write_text(json.dumps(payload) + "\n")
    binding = {"final_fixture_receipt_path": str(world["final_fixture"]),
               "final_fixture_receipt_sha256": _sha(world["final_fixture"])}
    with pytest.raises(S.SmokeStop, match="no-skip, no-protected-read"):
        S._validate_final_fixture_receipt(binding, spec)


def test_final_seal_failure_invalidates_canonical_pass(tmp_path, monkeypatch):
    world = _world(tmp_path)
    lease, sidecar, factory, admissions = _injected(world)
    out = tmp_path / "attempt"
    real_seal = S.T.seal
    failed = False
    def flaky_seal(root, **kwargs):
        nonlocal failed
        if Path(root) == out and not failed:
            failed = True
            raise OSError("synthetic final seal failure")
        return real_seal(root, **kwargs)
    monkeypatch.setattr(S.T, "seal", flaky_seal)
    with pytest.raises(S.SmokeStop, match="final seal failure"):
        _run(world, out, campaign_factory=factory, admission_factory=admissions,
             lease_factory=lambda _paths: lease, sidecar_factory=lambda *_args: sidecar,
             fault_exerciser=lambda _deployment: {})
    assert not (out / "smoke-summary.json").exists()
    assert (out / "smoke-summary.invalid.json").is_file()
    assert (out / "STOP.json").is_file()
    assert (out / "SHA256SUMS").is_file()


def test_matched_suite_reconciles_failure_ids_not_only_flag(tmp_path):
    world = _world(tmp_path)
    spec = R.load_launch(world["launch"])
    note, _ = S.load_signed_note(world["note"], _sha(world["note"]))
    payload = json.loads(world["matched_suite"].read_text())
    payload["tip_failure_error_ids"].append("synthetic/new-id")
    payload["tip"]["failed"] += 1
    world["matched_suite"].write_text(json.dumps(payload) + "\n")
    binding = {"matched_suite_receipt_path": str(world["matched_suite"]),
               "matched_suite_receipt_sha256": _sha(world["matched_suite"])}
    with pytest.raises(S.SmokeStop, match="new FAILED/ERROR ids"):
        S._validate_matched_suite_receipt(binding, note, spec)


def test_prior_attempts_receipt_must_cover_every_earlier_attempt(tmp_path):
    world = _world(tmp_path)
    payload = json.loads(world["launch"].read_text())
    payload["attempt"] = 2
    spec = R.LaunchSpec.from_launch(payload)
    receipt = {"schema": S.PRIOR_ATTEMPTS_SCHEMA, "current_attempt": 2, "attempts": []}
    path = tmp_path / "prior.json"
    path.write_text(json.dumps(receipt) + "\n")
    binding = {"prior_attempts_path": str(path), "prior_attempts_sha256": _sha(path)}
    with pytest.raises(S.SmokeStop, match="every earlier attempt"):
        S._validate_prior_attempts(binding, spec, tmp_path / "current",
                                      note={"harness_commit": spec.harness_commit})
    binding, _ = _prior_attempt(tmp_path, spec, _early_stop(spec))
    assert S._validate_prior_attempts(binding, spec, tmp_path / "current",
                                      note={"harness_commit": spec.harness_commit})["current_attempt"] == 2


def _commit_rev(rev):
    return subprocess.check_output(["git", "rev-parse", rev], text=True).strip()


def _synthetic_non_ancestor_commit():
    return subprocess.check_output(
        ["git", "-c", "user.name=d3c-test", "-c", "user.email=d3c-test@example.invalid",
         "commit-tree", _commit_rev("HEAD^{tree}"), "-p", "HEAD", "-m", "synthetic non-ancestor attempt"],
        text=True).strip()


def test_prior_attempt_paper_commit_may_be_an_ancestor(tmp_path):
    world = _world(tmp_path)
    payload = json.loads(world["launch"].read_text())
    payload["attempt"] = 2
    spec = R.LaunchSpec.from_launch(payload)
    ancestor = _commit_rev("HEAD~1")
    binding, _ = _prior_attempt(tmp_path, spec, _early_stop(spec, paper_commit=ancestor),
                                paper_commit=ancestor)
    assert S._validate_prior_attempts(binding, spec, tmp_path / "current",
                                      note={"harness_commit": spec.harness_commit})["current_attempt"] == 2


def test_prior_attempt_paper_commit_must_be_an_ancestor(tmp_path):
    world = _world(tmp_path)
    payload = json.loads(world["launch"].read_text())
    payload["attempt"] = 2
    spec = R.LaunchSpec.from_launch(payload)
    descendant = _synthetic_non_ancestor_commit()
    binding, _ = _prior_attempt(tmp_path, spec, _early_stop(spec, paper_commit=descendant),
                                paper_commit=descendant)
    with pytest.raises(S.SmokeStop, match="not an ancestor"):
        S._validate_prior_attempts(binding, spec, tmp_path / "current",
                                      note={"harness_commit": spec.harness_commit})


def test_prior_attempt_each_row_requires_its_paper_commit(tmp_path):
    world = _world(tmp_path)
    payload = json.loads(world["launch"].read_text())
    payload["attempt"] = 2
    spec = R.LaunchSpec.from_launch(payload)
    binding, _ = _prior_attempt(tmp_path, spec, _early_stop(spec))
    path = Path(binding["prior_attempts_path"])
    receipt = json.loads(path.read_text())
    del receipt["attempts"][0]["paper_commit"]
    path.write_text(json.dumps(receipt) + "\n")
    binding["prior_attempts_sha256"] = _sha(path)
    with pytest.raises(S.SmokeStop, match="incomplete"):
        S._validate_prior_attempts(binding, spec, tmp_path / "current",
                                      note={"harness_commit": spec.harness_commit})


def _superseded_prior(tmp_path, spec, *, pin="sidecar", prior_value="a" * 64):
    stop = _early_stop(spec)
    stop["pins"] = dict(spec.pins, **{pin: prior_value})
    return _prior_attempt(tmp_path, spec, stop)


def test_prior_pin_supersession_allows_the_recorded_transition(tmp_path):
    world = _world(tmp_path)
    payload = json.loads(world["launch"].read_text())
    payload["attempt"] = 2
    spec = R.LaunchSpec.from_launch(payload)
    old_sidecar = "a" * 64
    binding, _ = _superseded_prior(tmp_path, spec, prior_value=old_sidecar)
    binding["pin_supersessions"] = {
        "sidecar": {"from_sha256": old_sidecar, "to_sha256": spec.pins["sidecar"],
                    "plan_row": "R1-D3C-SIDECAR-SUPERSESSION"}}
    assert S._validate_prior_attempts(binding, spec, tmp_path / "current",
                                      note={"harness_commit": spec.harness_commit})["current_attempt"] == 2


def test_prior_pin_supersession_rejects_an_unlisted_pin(tmp_path):
    world = _world(tmp_path)
    payload = json.loads(world["launch"].read_text())
    payload["attempt"] = 2
    spec = R.LaunchSpec.from_launch(payload)
    binding, _ = _superseded_prior(tmp_path, spec, pin="dataset", prior_value="b" * 64)
    binding["pin_supersessions"] = {}
    with pytest.raises(S.SmokeStop, match="without a recorded supersession"):
        S._validate_prior_attempts(binding, spec, tmp_path / "current",
                                      note={"harness_commit": spec.harness_commit})


def test_prior_pin_supersession_rejects_a_from_mismatch(tmp_path):
    world = _world(tmp_path)
    payload = json.loads(world["launch"].read_text())
    payload["attempt"] = 2
    spec = R.LaunchSpec.from_launch(payload)
    binding, _ = _superseded_prior(tmp_path, spec, prior_value="a" * 64)
    binding["pin_supersessions"] = {
        "sidecar": {"from_sha256": "b" * 64, "to_sha256": spec.pins["sidecar"],
                    "plan_row": "R1-D3C-SIDECAR-SUPERSESSION"}}
    with pytest.raises(S.SmokeStop, match="from_sha256"):
        S._validate_prior_attempts(binding, spec, tmp_path / "current",
                                      note={"harness_commit": spec.harness_commit})


def test_prior_pin_supersession_rejects_a_to_mismatch(tmp_path):
    world = _world(tmp_path)
    payload = json.loads(world["launch"].read_text())
    payload["attempt"] = 2
    spec = R.LaunchSpec.from_launch(payload)
    binding, _ = _superseded_prior(tmp_path, spec, prior_value="a" * 64)
    binding["pin_supersessions"] = {
        "sidecar": {"from_sha256": "a" * 64, "to_sha256": "c" * 64,
                    "plan_row": "R1-D3C-SIDECAR-SUPERSESSION"}}
    with pytest.raises(S.SmokeStop, match="to_sha256 differs from the launch spec pin"):
        S._validate_prior_attempts(binding, spec, tmp_path / "current",
                                      note={"harness_commit": spec.harness_commit})


def test_effective_harness_commit_resolves_note_or_recorded_ancestor(tmp_path):
    repo, old, new = _git_harness_repo(tmp_path)
    note = {"harness_commit": old}
    assert S.effective_harness_commit(note, {"pin_supersessions": {}}) == old
    addendum = {"pin_supersessions": {
        "harness_commit": {"from_sha256": old, "to_sha256": new,
                           "plan_row": "R1-D3C-HARNESS-SUPERSESSION"}}}
    assert S.effective_harness_commit(note, addendum, harness_root=repo) == new


def test_effective_harness_commit_stops_on_bad_supersession(tmp_path):
    repo, old, new = _git_harness_repo(tmp_path)
    stray = _harness_stray_commit(repo)
    note = {"harness_commit": old}
    row = {"from_sha256": old, "to_sha256": new, "plan_row": "R1-D3C-HARNESS-SUPERSESSION"}
    with pytest.raises(S.SmokeStop, match="from_sha256 differs"):
        S.effective_harness_commit(
            note, {"pin_supersessions": {"harness_commit": dict(row, from_sha256="c" * 40)}},
            harness_root=repo)
    with pytest.raises(S.SmokeStop, match="requires the harness checkout"):
        S.effective_harness_commit(note, {"pin_supersessions": {"harness_commit": row}})
    with pytest.raises(S.SmokeStop, match="plan_row"):
        S.effective_harness_commit(
            note, {"pin_supersessions": {"harness_commit": dict(row, plan_row="D3C-X")}},
            harness_root=repo)
    with pytest.raises(S.SmokeStop, match="not a descendant"):
        S.effective_harness_commit(
            {"harness_commit": stray},
            {"pin_supersessions": {"harness_commit": dict(row, from_sha256=stray)}},
            harness_root=repo)


def test_matched_suite_receipt_uses_superseded_harness_for_launch_lane(tmp_path):
    world = _world(tmp_path)
    payload = json.loads(world["launch"].read_text())
    note, _ = S.load_signed_note(world["note"], _sha(world["note"]))
    repo, old, new = _git_harness_repo(tmp_path)
    note = dict(note, harness_commit=old)
    payload["harness_commit"] = new
    spec = R.LaunchSpec.from_launch(payload)
    evidence = json.loads((tmp_path / "focused-fixture.json").read_text())
    evidence["lanes"][1]["harness_commit"] = new
    evidence["outputs"]["launch_harness_commit"] = new
    binding = _refresh_focused_evidence(world, "fixture", evidence)
    supersession = {"harness_commit": {"from_sha256": old, "to_sha256": new,
                                       "plan_row": "R1-D3C-HARNESS-SUPERSESSION"}}
    binding["pin_supersessions"] = supersession
    outputs = S._validate_matched_suite_receipt(binding, note, spec, harness_root=repo)
    assert outputs["fixture"]["launch_harness_commit"] == new
    stale = json.loads(json.dumps(evidence))
    stale["lanes"][1]["harness_commit"] = old
    stale["outputs"]["launch_harness_commit"] = old
    binding = _refresh_focused_evidence(world, "fixture", stale)
    binding["pin_supersessions"] = supersession
    with pytest.raises(S.SmokeStop, match="fixture lane does not bind"):
        S._validate_matched_suite_receipt(binding, note, spec, harness_root=repo)


def _git_harness_repo(tmp_path):
    repo = tmp_path / "harness-repo"
    repo.mkdir()
    for args in (["init", "-q"], ["config", "user.email", "d3c-test@example.invalid"],
                 ["config", "user.name", "d3c-test"]):
        subprocess.check_call(["git", "-C", str(repo), *args])
    (repo / "a.txt").write_text("a\n", encoding="utf-8")
    subprocess.check_call(["git", "-C", str(repo), "add", "a.txt"])
    subprocess.check_call(["git", "-C", str(repo), "commit", "-q", "-m", "old"])
    old = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    (repo / "b.txt").write_text("b\n", encoding="utf-8")
    subprocess.check_call(["git", "-C", str(repo), "add", "b.txt"])
    subprocess.check_call(["git", "-C", str(repo), "commit", "-q", "-m", "new"])
    new = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    return repo, old, new


def _harness_stray_commit(repo):
    tree = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD^{tree}"], text=True).strip()
    return subprocess.check_output(
        ["git", "-C", str(repo), "-c", "user.name=d3c-test",
         "-c", "user.email=d3c-test@example.invalid", "commit-tree", tree, "-m", "stray"],
        text=True).strip()


def test_prior_harness_commit_supersession_allows_recorded_ancestor(tmp_path):
    world = _world(tmp_path)
    payload = json.loads(world["launch"].read_text())
    payload["attempt"] = 2
    repo, old, new = _git_harness_repo(tmp_path)
    payload["harness_commit"] = new
    spec = R.LaunchSpec.from_launch(payload)
    binding, _ = _prior_attempt(tmp_path, spec, _early_stop(spec, harness_commit=old),
                                harness_commit=old)
    binding["pin_supersessions"] = {
        "harness_commit": {"from_sha256": old, "to_sha256": new,
                           "plan_row": "R1-D3C-HARNESS-SUPERSESSION"}}
    assert S._validate_prior_attempts(binding, spec, tmp_path / "current",
                                      note={"harness_commit": old},
                                      harness_root=repo)["current_attempt"] == 2


def test_prior_harness_commit_difference_requires_supersession(tmp_path):
    world = _world(tmp_path)
    payload = json.loads(world["launch"].read_text())
    payload["attempt"] = 2
    repo, old, new = _git_harness_repo(tmp_path)
    payload["harness_commit"] = new
    spec = R.LaunchSpec.from_launch(payload)
    binding, _ = _prior_attempt(tmp_path, spec, _early_stop(spec, harness_commit=old),
                                harness_commit=old)
    with pytest.raises(S.SmokeStop, match="neither the launch harness nor a recorded supersession"):
        S._validate_prior_attempts(binding, spec, tmp_path / "current",
                                   note={"harness_commit": new}, harness_root=repo)


def test_prior_harness_supersession_requires_ancestry_and_checkout(tmp_path):
    world = _world(tmp_path)
    payload = json.loads(world["launch"].read_text())
    payload["attempt"] = 2
    repo, old, new = _git_harness_repo(tmp_path)
    stray = _harness_stray_commit(repo)
    payload["harness_commit"] = new
    spec = R.LaunchSpec.from_launch(payload)
    binding, _ = _prior_attempt(tmp_path, spec, _early_stop(spec, harness_commit=stray),
                                harness_commit=stray)
    binding["pin_supersessions"] = {
        "harness_commit": {"from_sha256": stray, "to_sha256": new,
                           "plan_row": "R1-D3C-HARNESS-SUPERSESSION"}}
    with pytest.raises(S.SmokeStop, match="not a descendant"):
        S._validate_prior_attempts(binding, spec, tmp_path / "current",
                                   note={"harness_commit": stray}, harness_root=repo)
    second = tmp_path / "second"
    second.mkdir()
    binding, _ = _prior_attempt(second, spec, _early_stop(spec, harness_commit=old),
                                harness_commit=old)
    binding["pin_supersessions"] = {
        "harness_commit": {"from_sha256": old, "to_sha256": new,
                           "plan_row": "R1-D3C-HARNESS-SUPERSESSION"}}
    with pytest.raises(S.SmokeStop, match="requires the harness checkout"):
        S._validate_prior_attempts(binding, spec, tmp_path / "current",
                                   note={"harness_commit": old})


def test_prior_harness_supersession_binds_a_completed_run_record(tmp_path):
    world = _world(tmp_path)
    payload = json.loads(world["launch"].read_text())
    payload["attempt"] = 2
    repo, old, new = _git_harness_repo(tmp_path)
    payload["harness_commit"] = new
    spec = R.LaunchSpec.from_launch(payload)
    first = {"arm": spec.arms[0], "node": spec.nodes[0],
             "instance_seed": spec.instance_seeds[spec.nodes[0]][0]}
    stop = _early_stop(spec, failed_unit=first, harness_commit=old)
    stop["campaigns_done"] = [R.campaign_id(spec, first["arm"], first["node"], first["instance_seed"])]
    stop["runtime_attestation"] = {"gpu_uuid": spec.worker["gpu_uuid"],
                                   "gpu_model": spec.gpu_models[N.SMOKE_NODE]}
    binding, _ = _prior_attempt(
        tmp_path, spec, stop, completed=[(first["arm"], first["node"], first["instance_seed"])],
        harness_commit=old)
    binding["pin_supersessions"] = {
        "harness_commit": {"from_sha256": old, "to_sha256": new,
                           "plan_row": "R1-D3C-HARNESS-SUPERSESSION"}}
    assert S._validate_prior_attempts(binding, spec, tmp_path / "current",
                                      note={"harness_commit": old},
                                      harness_root=repo)["current_attempt"] == 2
    binding["pin_supersessions"] = {}
    with pytest.raises(S.SmokeStop, match="neither the launch harness nor a recorded supersession"):
        S._validate_prior_attempts(binding, spec, tmp_path / "current",
                                   note={"harness_commit": new}, harness_root=repo)


def test_pin_supersessions_allowlist_and_plan_row_shape(tmp_path):
    world = _world(tmp_path)
    payload = json.loads(world["launch"].read_text())
    spec = R.LaunchSpec.from_launch(payload)
    assert S.PIN_SUPERSESSION_KEYS == frozenset({"sidecar", "worker_runtime", "harness_commit"})
    good = {
        "sidecar": {"from_sha256": "a" * 64, "to_sha256": spec.pins["sidecar"],
                    "plan_row": "R1-D3C-SIDECAR-SUPERSESSION"},
        "worker_runtime": {"from_sha256": "b" * 64, "to_sha256": spec.pins["worker_runtime"],
                           "plan_row": "R1-D3C-WORKER-RUNTIME-SUPERSESSION"},
        "harness_commit": {"from_sha256": "a" * 40, "to_sha256": "b" * 40,
                           "plan_row": "R1-D3C-HARNESS-SUPERSESSION"},
    }
    expected = {key: [row] for key, row in good.items()}
    assert S._pin_supersessions(good) == expected
    chain = {
        "sidecar": [
            {"from_sha256": "a" * 64, "to_sha256": "b" * 64,
             "plan_row": "R1-D3C-SIDECAR-SUPERSESSION-1"},
            {"from_sha256": "b" * 64, "to_sha256": spec.pins["sidecar"],
             "plan_row": "R1-D3C-SIDECAR-SUPERSESSION-2"},
        ],
    }
    assert S._pin_supersessions(chain) == chain
    for key, row, match in (
        ("dataset", {"from_sha256": "a" * 64, "to_sha256": spec.pins["dataset"],
                     "plan_row": "R1-D3C-DATASET-SUPERSESSION"}, "allowlist"),
        ("sidecar", {"from_sha256": "a" * 64, "to_sha256": spec.pins["sidecar"],
                     "plan_row": "D3C-SIDECAR-SUPERSESSION"}, "plan_row"),
        ("sidecar", {"from_sha256": "a" * 64, "to_sha256": spec.pins["sidecar"],
                     "plan_row": "R1-"}, "plan_row"),
        ("harness_commit", {"from_sha256": "a" * 64, "to_sha256": "b" * 64,
                            "plan_row": "R1-D3C-HARNESS-SUPERSESSION"}, "invalid sha256"),
        ("sidecar", [], "non-empty chain"),
    ):
        with pytest.raises(S.SmokeStop, match=match):
            S._pin_supersessions({key: row})
    mismatch = {"harness_commit": {"from_sha256": "a" * 40, "to_sha256": "c" * 40,
                                   "plan_row": "R1-D3C-HARNESS-SUPERSESSION"}}
    with pytest.raises(S.SmokeStop, match="differs from the launch spec harness commit"):
        S._check_pin_supersessions(mismatch, spec)


def _two_superseded_priors(tmp_path, spec, first_value, second_value, *, pin="sidecar"):
    rows = []
    for index, value in enumerate((first_value, second_value), start=1):
        root = tmp_path / f"old-{index}"
        root.mkdir()
        stop = _early_stop(spec)
        stop["attempt"] = index
        stop["pins"] = dict(spec.pins, **{pin: value})
        (root / "STOP.json").write_text(json.dumps(stop) + "\n")
        T.seal(root)
        rows.append({
            "attempt": index, "launch_id": spec.launch_id, "root": str(root),
            "paper_commit": spec.paper_commit, "seal_sha256": _sha(root / "SHA256SUMS"),
            "worker_host": spec.worker["host"], "worker_gpu_uuid": spec.worker["gpu_uuid"],
            "gpu_model": spec.gpu_models[N.SMOKE_NODE],
        })
    receipt = {"schema": S.PRIOR_ATTEMPTS_SCHEMA, "current_attempt": spec.attempt,
               "attempts": rows}
    path = tmp_path / "prior-chain.json"
    path.write_text(json.dumps(receipt) + "\n")
    return {"prior_attempts_path": str(path), "prior_attempts_sha256": _sha(path)}


def test_prior_pin_supersession_chain_allows_each_recorded_transition(tmp_path):
    world = _world(tmp_path)
    payload = json.loads(world["launch"].read_text())
    payload["attempt"] = 3
    spec = R.LaunchSpec.from_launch(payload)
    old1, old2 = "a" * 64, "b" * 64
    binding = _two_superseded_priors(tmp_path, spec, old1, old2)
    binding["pin_supersessions"] = {"sidecar": [
        {"from_sha256": old1, "to_sha256": old2, "plan_row": "R1-D3C-SIDECAR-CHAIN-1"},
        {"from_sha256": old2, "to_sha256": spec.pins["sidecar"],
         "plan_row": "R1-D3C-SIDECAR-CHAIN-2"},
    ]}
    assert S._validate_prior_attempts(
        binding, spec, tmp_path / "current",
        note={"harness_commit": spec.harness_commit})["current_attempt"] == 3


def test_prior_pin_supersession_chain_rejects_a_value_not_in_chain(tmp_path):
    world = _world(tmp_path)
    payload = json.loads(world["launch"].read_text())
    payload["attempt"] = 3
    spec = R.LaunchSpec.from_launch(payload)
    old1, old2 = "a" * 64, "b" * 64
    binding = _two_superseded_priors(tmp_path, spec, old1, "c" * 64)
    binding["pin_supersessions"] = {"sidecar": [
        {"from_sha256": old1, "to_sha256": old2, "plan_row": "R1-D3C-SIDECAR-CHAIN-1"},
        {"from_sha256": old2, "to_sha256": spec.pins["sidecar"],
         "plan_row": "R1-D3C-SIDECAR-CHAIN-2"},
    ]}
    with pytest.raises(S.SmokeStop, match="from_sha256 chain"):
        S._validate_prior_attempts(binding, spec, tmp_path / "current",
                                   note={"harness_commit": spec.harness_commit})


def test_pin_supersession_chain_rejects_gap_and_branch(tmp_path):
    world = _world(tmp_path)
    payload = json.loads(world["launch"].read_text())
    spec = R.LaunchSpec.from_launch(payload)
    dest = spec.pins["sidecar"]
    gap = {"sidecar": [
        {"from_sha256": "a" * 64, "to_sha256": "b" * 64, "plan_row": "R1-D3C-GAP-1"},
        {"from_sha256": "c" * 64, "to_sha256": dest, "plan_row": "R1-D3C-GAP-2"},
    ]}
    with pytest.raises(S.SmokeStop, match="gap or branch"):
        S._pin_supersessions(gap)
    branch = {"sidecar": [
        {"from_sha256": "a" * 64, "to_sha256": "b" * 64, "plan_row": "R1-D3C-BRANCH-1"},
        {"from_sha256": "a" * 64, "to_sha256": dest, "plan_row": "R1-D3C-BRANCH-2"},
    ]}
    with pytest.raises(S.SmokeStop, match="gap or branch"):
        S._pin_supersessions(branch)


def _harness_third_commit(repo):
    (repo / "c.txt").write_text("c\n", encoding="utf-8")
    subprocess.check_call(["git", "-C", str(repo), "add", "c.txt"])
    subprocess.check_call(["git", "-C", str(repo), "commit", "-q", "-m", "third"])
    return subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"],
                                   text=True).strip()


def test_effective_harness_commit_resolves_recorded_chain_with_ancestry(tmp_path):
    repo, old, new = _git_harness_repo(tmp_path)
    third = _harness_third_commit(repo)
    note = {"harness_commit": old}
    addendum = {"pin_supersessions": {"harness_commit": [
        {"from_sha256": old, "to_sha256": new, "plan_row": "R1-D3C-HARNESS-CHAIN-1"},
        {"from_sha256": new, "to_sha256": third, "plan_row": "R1-D3C-HARNESS-CHAIN-2"},
    ]}}
    assert S.effective_harness_commit(note, addendum, harness_root=repo) == third
    stray = _harness_stray_commit(repo)
    bad = {"pin_supersessions": {"harness_commit": [
        {"from_sha256": stray, "to_sha256": third, "plan_row": "R1-D3C-HARNESS-CHAIN-1"}]}}
    with pytest.raises(S.SmokeStop, match="not a descendant"):
        S.effective_harness_commit({"harness_commit": stray}, bad, harness_root=repo)
    gap = {"pin_supersessions": {"harness_commit": [
        {"from_sha256": old, "to_sha256": third, "plan_row": "R1-D3C-HARNESS-CHAIN-1"},
        {"from_sha256": new, "to_sha256": third, "plan_row": "R1-D3C-HARNESS-CHAIN-2"},
    ]}}
    with pytest.raises(S.SmokeStop, match="gap or branch"):
        S.effective_harness_commit(note, gap, harness_root=repo)


def test_prior_harness_commit_chain_allows_a_recorded_intermediate(tmp_path):
    world = _world(tmp_path)
    payload = json.loads(world["launch"].read_text())
    payload["attempt"] = 2
    repo, old, new = _git_harness_repo(tmp_path)
    third = _harness_third_commit(repo)
    payload["harness_commit"] = third
    spec = R.LaunchSpec.from_launch(payload)
    binding, _ = _prior_attempt(tmp_path, spec, _early_stop(spec, harness_commit=new),
                                harness_commit=new)
    binding["pin_supersessions"] = {"harness_commit": [
        {"from_sha256": old, "to_sha256": new, "plan_row": "R1-D3C-HARNESS-CHAIN-1"},
        {"from_sha256": new, "to_sha256": third, "plan_row": "R1-D3C-HARNESS-CHAIN-2"},
    ]}
    assert S._validate_prior_attempts(
        binding, spec, tmp_path / "current", note={"harness_commit": old},
        harness_root=repo)["current_attempt"] == 2


def test_prior_first_campaign_stop_can_retry_without_admission(tmp_path):
    world = _world(tmp_path)
    payload = json.loads(world["launch"].read_text())
    payload["attempt"] = 2
    spec = R.LaunchSpec.from_launch(payload)
    first = {"arm": spec.arms[0], "node": spec.nodes[0],
             "instance_seed": spec.instance_seeds[spec.nodes[0]][0]}
    binding, _ = _prior_attempt(tmp_path, spec, _early_stop(spec, failed_unit=first))
    assert S._validate_prior_attempts(binding, spec, tmp_path / "current",
                                      note={"harness_commit": spec.harness_commit})["current_attempt"] == 2


def test_prior_pass_requires_exact_ordered_roster_and_no_duplicates(tmp_path):
    world = _world(tmp_path)
    payload = json.loads(world["launch"].read_text())
    payload["attempt"] = 2
    spec = R.LaunchSpec.from_launch(payload)
    ids = spec.campaign_ids()
    for campaigns in (ids[:1], ids + [ids[0]]):
        root = tmp_path / ("old-partial" if len(campaigns) == 1 else "old-duplicate")
        root.mkdir()
        summary = {"schema": S.SUMMARY_SCHEMA, "verdict": "PASS",
                   "launch": {"launch_id": spec.launch_id, "attempt": 1,
                              "paper_commit": spec.paper_commit, "harness_commit": spec.harness_commit,
                              "pins": dict(spec.pins), "campaigns": campaigns},
                   "runtime_attestation": {"gpu_uuid": spec.worker["gpu_uuid"],
                                           "gpu_model": spec.gpu_models[N.SMOKE_NODE]},
                   "admissions": []}
        (root / "smoke-summary.json").write_text(json.dumps(summary) + "\n")
        T.seal(root)
        receipt = {"schema": S.PRIOR_ATTEMPTS_SCHEMA, "current_attempt": 2, "attempts": [{
            "attempt": 1, "launch_id": spec.launch_id, "root": str(root),
            "paper_commit": spec.paper_commit,
            "seal_sha256": _sha(root / "SHA256SUMS"), "worker_host": spec.worker["host"],
            "worker_gpu_uuid": spec.worker["gpu_uuid"], "gpu_model": spec.gpu_models[N.SMOKE_NODE],
        }]}
        path = tmp_path / (root.name + ".json")
        path.write_text(json.dumps(receipt) + "\n")
        binding = {"prior_attempts_path": str(path), "prior_attempts_sha256": _sha(path)}
        with pytest.raises(S.SmokeStop, match="ordered coverage"):
            S._validate_prior_attempts(binding, spec, tmp_path / "current",
                                      note={"harness_commit": spec.harness_commit})


def test_prior_completed_campaign_hardware_comes_from_sealed_run_record(tmp_path):
    world = _world(tmp_path)
    payload = json.loads(world["launch"].read_text())
    payload["attempt"] = 2
    spec = R.LaunchSpec.from_launch(payload)
    first = {"arm": spec.arms[0], "node": spec.nodes[0],
             "instance_seed": spec.instance_seeds[spec.nodes[0]][0]}
    stop = _early_stop(spec, failed_unit=first)
    stop["campaigns_done"] = [R.campaign_id(spec, first["arm"], first["node"], first["instance_seed"])]
    stop["runtime_attestation"] = {"gpu_uuid": spec.worker["gpu_uuid"],
                                   "gpu_model": spec.gpu_models[N.SMOKE_NODE]}
    binding, _ = _prior_attempt(tmp_path, spec, stop, completed=[(first["arm"], first["node"], first["instance_seed"])],
                                run_worker=C._admission(host="other-host"))
    with pytest.raises(S.SmokeStop, match="different worker hardware"):
        S._validate_prior_attempts(binding, spec, tmp_path / "current",
                                      note={"harness_commit": spec.harness_commit})


def test_fixture_evidence_requires_two_verified_harness_lanes(tmp_path):
    world = _world(tmp_path)
    spec = R.load_launch(world["launch"])
    note, _ = S.load_signed_note(world["note"], _sha(world["note"]))
    evidence_path = tmp_path / "focused-fixture.json"
    evidence = json.loads(evidence_path.read_text())
    original = json.loads(json.dumps(evidence))
    evidence["lanes"] = evidence["lanes"][:1]
    binding = _refresh_focused_evidence(world, "fixture", evidence)
    with pytest.raises(S.SmokeStop, match="separate static and launch lanes"):
        S._validate_matched_suite_receipt(binding, note, spec)
    evidence = original
    evidence["lanes"][1]["log_sha256"] = "0" * 64
    binding = _refresh_focused_evidence(world, "fixture", evidence)
    with pytest.raises(S.SmokeStop, match="log hash does not verify"):
        S._validate_matched_suite_receipt(binding, note, spec)
    evidence = json.loads(json.dumps(original))
    evidence["lanes"][0]["command"] = None
    binding = _refresh_focused_evidence(world, "fixture", evidence)
    with pytest.raises(S.SmokeStop, match="command is malformed"):
        S._validate_matched_suite_receipt(binding, note, spec)


def test_proposer_attestation_binds_host_gpu_lease_and_hashes(tmp_path):
    world = _world(tmp_path)
    spec = R.load_launch(world["launch"])
    identity = json.loads(Path(world["runtime"]["proposer_identity_path"]).read_text())
    attestation = S._validate_proposer_attestation(world["runtime"], spec, identity)
    assert attestation["host"] == "TASL-7" and attestation["lease_held"] is True
    payload = json.loads(Path(world["runtime"]["proposer_attestation_path"]).read_text())
    payload["lease_held"] = False
    Path(world["runtime"]["proposer_attestation_path"]).write_text(json.dumps(payload) + "\n")
    world["runtime"]["proposer_attestation_sha256"] = _sha(Path(world["runtime"]["proposer_attestation_path"]))
    with pytest.raises(S.SmokeStop, match="host/GPU/lease attestation"):
        S._validate_proposer_attestation(world["runtime"], spec, identity)


def test_live_proposer_health_and_model_are_checked(monkeypatch):
    class Response:
        def __init__(self, payload):
            self.payload = payload
        def __enter__(self):
            return self
        def __exit__(self, *_args):
            return False
        def read(self):
            return json.dumps(self.payload).encode()
    runtime = {"proposer": {"base_url": "http://127.0.0.1:18080/v1"},
               "proposer_identity_path": "/synthetic/proposer.json",
               "proposer_identity_sha256": "a" * 64,
               "proposer_attestation_path": "/synthetic/attestation.json",
               "proposer_attestation_sha256": "b" * 64}
    identity = {"model": "gemma4_31b", "base_url": "http://127.0.0.1:18080/v1",
                "model_file_sha256": "a" * 64, "server_build_sha256": "b" * 64,
                "context_tokens": 32768, "thinking": False, "schema": "manager_proposal/v2-diff",
                "cache_prompt": False}
    monkeypatch.setattr(S, "_json_pin", lambda *_args: identity)
    attestation = {"host": "TASL-7", "pid": 5678,
                   "gpu_uuid": "GPU-22222222-2222-2222-2222-222222222222",
                   "lease_path": "/home/dowling/r1_locks/gpu0.lock"}
    monkeypatch.setattr(S, "_validate_proposer_attestation", lambda *_args, **_kwargs: attestation)
    def fake_urlopen(url, **_kwargs):
        if url.endswith("/health"):
            return Response({"status": "ok", "pid": 5678,
                             "gpu_uuid": attestation["gpu_uuid"], "lease_path": attestation["lease_path"]})
        return Response({"data": [{"id": "gemma4_31b"}]})
    monkeypatch.setattr(S, "urlopen", fake_urlopen)
    assert S._validate_live_proposer(runtime, SimpleNamespace(worker={"host": "TASL-2"}))["model"] == "gemma4_31b"


def test_cgroup_reserve_compares_bytes_to_mib():
    S._require_cgroup_reserve(str(8 * 1024 ** 3), 6000)
    with pytest.raises(S.SmokeStop, match="below the signed worker reserve"):
        S._require_cgroup_reserve(str(8 * 1024 ** 3), 9000)


def test_infrastructure_failure_cannot_pass_smoke_validation(tmp_path, monkeypatch):
    world = _world(tmp_path)
    spec = R.load_launch(world["launch"])
    target = tmp_path / "campaign"
    target.mkdir()
    (target / "run.json").write_text(json.dumps({"campaign": R.campaign_id(spec, "A2", N.SMOKE_NODE, 79001)}))
    (target / "campaign.json").write_text(json.dumps({
        "summary": {"worker_run_cap": 20, "llm_call_cap": 80, "worker_runs": 1,
                    "llm_calls": 1, "ended_on": "worker_runs"},
        "ledger": [], "arm": "A2", "node": N.SMOKE_NODE, "instance_seed": 79001,
    }))
    monkeypatch.setattr(S.T, "verify_seal", lambda *_args, **_kwargs: {})
    monkeypatch.setattr(S.O, "_account_campaign", lambda *_args, **_kwargs: {"failed_proposals": 1})
    monkeypatch.setattr(S.O, "_check_ended_on", lambda *_args: None)
    with pytest.raises(S.SmokeStop, match="fresh smoke attempt"):
        S.validate_smoke_campaign(target, spec, "A2", N.SMOKE_NODE, 79001)


def test_stop_on_record_prevents_later_harness_work(tmp_path):
    world = _world(tmp_path)
    spec = R.load_launch(world["launch"])
    continued = []
    class FakeHarness:
        def run_v2_diff_campaign(self, *_args, **kwargs):
            kwargs["record_gate"]({"executed": True})
            continued.append(True)
            return []
    node_spec = SimpleNamespace(raw_sha256=spec.node_spec_sha256[N.SMOKE_NODE])
    campaign = R.HarnessCampaign(
        FakeHarness(), spec, node_spec, world["node"], SimpleNamespace(), SimpleNamespace(),
        {}, {}, "synthetic", stop_on_record=lambda _record: True).campaign(
            "A2", N.SMOKE_NODE, N.SMOKE_INSTANCE_SEEDS[0])
    with pytest.raises(R.RunnerStop, match="stop condition"):
        campaign(runs_root=tmp_path / "runs", record_gate=lambda _record: None)
    assert continued == []


@pytest.mark.skipif(not Path("/proc").is_dir(), reason="Linux process metadata only")
def test_own_pid_relatives_include_driver_and_parent():
    relatives = S._relative_pids(os.getpid())
    assert os.getpid() in relatives and os.getppid() in relatives
