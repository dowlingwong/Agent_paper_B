"""Synthetic desk tests for the D.3c note-gated smoke driver."""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from r1.c3 import d3c_outcome as O
from r1.c3 import d3c_runner as R
from r1.c3 import d3c_smoke as S
from r1.c3 import d3c_tree as T

import test_d3c_runner as C


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _note(*, approved="true", paper_commit, harness_commit, placeholders=True):
    fields = {
        "approved": approved, "stage": "d3c_smoke", "classification": "ENGINEERING_ONLY",
        "signed_by": "synthetic author", "signed_utc": "2026-12-12T00:00:00Z",
        "paper_commit": paper_commit, "harness_commit": harness_commit,
        "launch_spec_sha256": "<pin>" if placeholders else "a" * 64,
        "independent_review_commit": "<pin>" if placeholders else "c" * 40,
        "launch_id_and_fresh_attempt_root": "<pin>" if placeholders else "d3c-smoke-test-a01",
        "baseline_policy": "counted_in_w", "verify_seed_policy": "per_call",
    }
    return "# Synthetic signed smoke note\n\n```text\n" + \
        "".join(f"{key}: {value}\n" for key, value in fields.items()) + "```\n"


def _world(tmp_path: Path):
    node = C._tree(tmp_path / "node")
    paper = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    harness = subprocess.check_output(["git", "-C", str(Path(__file__).parents[2] / ".scratch" / "harness-100dd560"),
                                       "rev-parse", "HEAD"], text=True).strip() if \
        (Path(__file__).parents[2] / ".scratch" / "harness-100dd560").exists() else "b" * 40
    payload = C._launch_payload(stage=R.SMOKE_STAGE, policy="per_call",
                                paper_commit=paper, harness_commit=harness)
    payload["notes"] = {"independent_review_commit": "c" * 40,
                        "launch_id_and_fresh_attempt_root": "d3c-smoke-test-a01"}
    files = {
        "arms_record_path": tmp_path / "arms.md",
        "constants_path": tmp_path / "constants.json",
        "sidecar_runtime_path": tmp_path / "sidecar-runtime.json",
        "worker_runtime_path": tmp_path / "worker-runtime.json",
        "dataset_manifest_path": tmp_path / "dataset.json",
        "timeout_basis_path": tmp_path / "timeout.json",
        "fixture_e1_record_path": tmp_path / "fixture-e1.json",
        "proposer_identity_path": tmp_path / "proposer.json",
    }
    for path in files.values():
        path.write_text("{}\n")
    harness_root = tmp_path / "harness"
    harness_pin = harness_root / "src/autoresearch/trackg/campaign_v2_diff.py"
    harness_pin.parent.mkdir(parents=True)
    harness_pin.write_text("# synthetic harness pin\n")
    snapshot_policy = tmp_path / "snapshot-policy.json"
    snapshot_policy.write_text(json.dumps({"schema": "d3c_snapshot_policy/v1", "materialized": True,
                                           "external_symlinks": False,
                                           "dataset_manifest_sha256": _sha(files["dataset_manifest_path"]),
                                           "approved_review_commit": "c" * 40}) + "\n")
    final_fixture = tmp_path / "final-fixture.json"
    final_fixture.write_text(json.dumps({"schema": "d3c_final_fixture_receipt/v1", "pass": True}) + "\n")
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
        "lease_paths": [str(tmp_path / "gpu0.lock"), str(tmp_path / "cpus-12-15.lock")],
        "own_pids": [1234], "worker_pids": [], "unisolated_reason": "synthetic smoke test",
        "paper_file_pins": {"r1/c3/d3c_smoke.py": _sha(Path(S.__file__))},
        "harness_file_pins": {"src/autoresearch/trackg/campaign_v2_diff.py": _sha(harness_pin)},
        "fixture_e1_record_path": str(files["fixture_e1_record_path"]),
        "fixture_e1_record_sha256": _sha(files["fixture_e1_record_path"]),
        "proposer_identity_path": str(files["proposer_identity_path"]),
        "proposer_identity_sha256": _sha(files["proposer_identity_path"]),
    }
    payload["pins"].update({
        "arms_frozen_record": _sha(files["arms_record_path"]),
        "a2_constants": _sha(files["constants_path"]),
        "sidecar": _sha(files["sidecar_runtime_path"]),
        "worker_runtime": _sha(files["worker_runtime_path"]),
        "dataset": _sha(files["dataset_manifest_path"]),
        "analysis": _sha(Path(O.__file__)),
        "start_code": T.digest(node)[0],
    })
    runtime_path = tmp_path / "runtime.json"
    runtime_path.write_text(json.dumps(runtime, indent=1, sort_keys=True) + "\n")
    payload["notes"]["smoke_runtime_sha256"] = _sha(runtime_path)
    launch_path = tmp_path / "launch.json"
    launch_path.write_text(json.dumps(payload, indent=1, sort_keys=True) + "\n")
    note_path = tmp_path / "note.md"
    note_path.write_text(_note(paper_commit=paper, harness_commit=harness))
    binding = {
        "schema": S.ADDENDUM_SCHEMA, "note_sha256": _sha(note_path),
        "launch_spec_sha256": _sha(launch_path), "independent_review_commit": "c" * 40,
        "launch_id_and_fresh_attempt_root": "d3c-smoke-test-a01",
        "driver_sha256": _sha(Path(S.__file__)),
        "final_fixture_receipt_path": str(final_fixture),
        "final_fixture_receipt_sha256": _sha(final_fixture),
        "paper_file_pins_sha256": S._mapping_sha(runtime["paper_file_pins"]),
        "harness_file_pins_sha256": S._mapping_sha(runtime["harness_file_pins"]),
        "snapshot_policy_path": str(snapshot_policy), "snapshot_policy_sha256": _sha(snapshot_policy),
    }
    binding_path = tmp_path / "binding.json"
    binding_path.write_text("# Synthetic launch binding\n\n```json\n" + json.dumps(binding, indent=1, sort_keys=True) +
                            "\n```\n")
    return {"node": node, "runtime": runtime, "note": note_path, "launch": launch_path,
            "runtime_path": runtime_path, "binding": binding_path}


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
    def factory(arm, _node, _seed):
        base = C._fake_campaign(world["node"])
        def run(*, runs_root, record_gate):
            entries = base(runs_root=runs_root, record_gate=record_gate)
            if arm != "A0":
                for entry in entries:
                    if entry.get("decision") not in {"baseline", "campaign_summary"}:
                        entry["control"] = {"e1": {"action": "execute",
                                                   "forecast": {"fallback": None}},
                                            "keep": {"action": "keep"}}
                (runs_root / "campaign_ledger.jsonl").write_text(
                    "".join(json.dumps(entry, sort_keys=True) + "\n" for entry in entries))
            return entries
        return run
    factory.a5_prior = SimpleNamespace(forecasts=10, fallbacks=fallbacks)
    def admissions(_spec, _runtime, _deployment, _sidecar, _probe, _lease):
        return C._admission(), {"verdict": "PASS"}
    return lease, sidecar, factory, admissions


def _run(world, out, **kwargs):
    return S.run_smoke(world["note"], _sha(world["note"]), world["launch"], world["runtime_path"], out,
                       binding_path=world["binding"], binding_sha256=_sha(world["binding"]), **kwargs)


def test_unsigned_or_wrong_hash_note_refuses_before_attempt_root(tmp_path):
    world = _world(tmp_path)
    out = tmp_path / "attempt"
    world["note"].write_text(_note(approved="false", paper_commit="a" * 40, harness_commit="b" * 40))
    with pytest.raises(S.SmokeStop, match="approved: false"):
        _run(world, out)
    world["note"].write_text(_note(paper_commit="a" * 40, harness_commit="b" * 40))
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
    with pytest.raises(S.SmokeStop, match="fallbacks exceeded"):
        _run(world, out, campaign_factory=factory, admission_factory=admissions,
             lease_factory=lambda _paths: lease, sidecar_factory=lambda *_args: sidecar,
             fault_exerciser=lambda _deployment: {})
    assert json.loads((out / "smoke-summary.json").read_text())["verdict"] == "STOP"
    assert lease.released and sidecar.stopped


def test_live_driver_refuses_macos_before_model_or_lease(tmp_path, monkeypatch):
    world = _world(tmp_path)
    monkeypatch.setattr(S.sys, "platform", "darwin")
    with pytest.raises(S.SmokeStop, match="refuses macOS"):
        _run(world, tmp_path / "attempt")
    assert not (tmp_path / "attempt").exists()


def test_sidecar_fault_stub_classifies_all_four_replies():
    deployment = SimpleNamespace(digest="a" * 64, version="A5/synthetic")
    record = S.exercise_sidecar_faults(deployment)
    assert set(record) == {"normal", "malformed", "digest_mismatch", "disconnect"}
    assert record["digest_mismatch"]["classification"] == "protocol_stop"
    assert record["disconnect"]["classification"] == "infrastructure_loss"
