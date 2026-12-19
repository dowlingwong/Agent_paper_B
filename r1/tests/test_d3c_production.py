"""Synthetic desk tests for the D.3c production driver (PD-1..PD-10).

No host, lease, model, GPUs, labels or network are used.  The tests cover the
production roster, attestation renewal, no-read-deadline transport, cgroup
scopes/probe, Route-1 data paths, per-arm admission and A5 OOM classification,
serial C6 audits, runtime static walk, recovery policy flag, and the Gate-A
stub rehearsal of three nodes x four arms including audits.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import threading
import time
import types
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

from r1.c3 import d3c_audit as A
from r1.c3 import d3c_namespaces as N
from r1.c3 import d3c_outcome as O
from r1.c3 import d3c_placement as P
from r1.c3 import d3c_production as PX
from r1.c3 import d3c_runner as R
from r1.c3 import d3c_smoke as S
from r1.c3 import d3c_tree as T
from r1.c3.prior_model import Forecast

REPO = Path(__file__).resolve().parents[2]
WORKER_UUID = "GPU-11111111-1111-1111-1111-111111111111"
PROPOSER_UUID = "GPU-22222222-2222-2222-2222-222222222222"
GPU_MODEL = "NVIDIA GeForce RTX 4090"
_MISSING = object()


@pytest.fixture(autouse=True)
def _whitespace_tokenizers(monkeypatch):
    from r1.c3.train import serialize
    class Whitespace:
        def __call__(self, text, add_special_tokens=False):
            return {"input_ids": text.split()}
    monkeypatch.setattr(serialize, "pool_tokenizers", lambda **_kwargs: {"whitespace": Whitespace()})


def _sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha_file(path: Path) -> str:
    return _sha_bytes(Path(path).read_bytes())


def _hex(text: str) -> str:
    return _sha_bytes(text.encode())


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def _utc_text(value: datetime) -> str:
    return value.strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_utc(text: str) -> datetime:
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _node_dir(root: Path, node: str, *, extra_data: bool = True) -> tuple[Path, str | None]:
    root.mkdir(parents=True)
    _write(root / "train.py", "print('train')\n")
    _write(root / "model" / "net.py", "class Net: pass\n")
    if node == PX.BREAKOUT_NODE:
        return root, None
    data = root.parent / f"data-{node}"
    data.mkdir(parents=True)
    manifest = _write(data / "data_manifest.json", json.dumps({"schema": "synthetic", "files": []}) + "\n")
    (root / "data").symlink_to(data, target_is_directory=True)
    return root, _sha_file(manifest)


def _node_spec(tmp_path: Path, node: str, index: int) -> tuple[Path, str]:
    payload = {"name": node, "suite": N.NODE_SUITES[node], "metric_name": "val_accuracy",
               "metric_direction": "maximize",
               "run_budget": {"kind": "steps", "value": 1000 + index},
               "isolation": {"schema": "synthetic"}}
    path = _write(tmp_path / "node_specs" / f"{node}.json", json.dumps(payload) + "\n")
    return path, _sha_file(path)


def _constants_file(tmp_path: Path) -> tuple[Path, dict[str, float]]:
    sigmas = {"mlab_cifar10": 0.02126268458898224, "mlgym_fmnist": 0.004375999475774913,
              "mlgym_breakout_minatar": 8.438601792785187}
    nodes = {}
    for node in N.NODES:
        nodes[node] = {"sigma_node": sigmas[node],
                       "A1": [0.1] * 5 + [0.0] * 7,
                       "A2": [1.0 / 12] * 12}
    path = _write(tmp_path / "constants.json", json.dumps({"nodes": nodes}) + "\n")
    return path, sigmas


def _spec_payload(spec_world: dict, *, stage: str = PX.STAGE) -> dict:
    return {
        "schema": R.LAUNCH_SCHEMA, "stage": stage, "launch_id": "d3c-prod-test-a01", "attempt": 1,
        "paper_commit": spec_world["paper_commit"], "harness_commit": spec_world["harness_commit"],
        "pins": spec_world["pins"], "node_spec_sha256": spec_world["node_spec_sha256"],
        "gpu_models": {node: GPU_MODEL for node in N.NODES},
        "metric_directions": {node: "maximize" for node in N.NODES},
        "nodes": list(N.NODES),
        "instance_seeds": {node: list(range(low, high + 1)) for node, (low, high) in N.INSTANCE_BLOCKS.items()},
        "arms": list(O.ARMS), "W": 20, "llm_call_cap": 80, "memory_mode": "history", "audit_k": 10,
        "baseline_policy": "counted_in_w", "verify_seed_policy": "per_call",
        "fixed_verify_call_index": None,
        "worker": {"host": "tasl2", "gpu_uuid": WORKER_UUID, "required_mib": 1110},
    }


def _world(tmp_path: Path, *, attempt: str = "attempt-01"):
    now = _now()
    paper_commit = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()
    harness_commit = "e" * 40
    harness_root = tmp_path / "harness"
    harness_files = {}
    for relative in PX.REQUIRED_HARNESS_PINS:
        content = f"# synthetic harness {relative}\n"
        path = _write(harness_root / relative, content)
        harness_files[relative] = path
    paper_pins = {relative: _sha_file(REPO / relative)
                  for relative in sorted(PX.required_paper_pins(REPO))}
    harness_pins = {relative: _sha_file(path) for relative, path in harness_files.items()}
    arms = _write(tmp_path / "arms.md", "# synthetic arms-frozen record\n")
    sidecar_runtime = _write(tmp_path / "sidecar-runtime.json", "{}\n")
    for directory in ("a3", "a5", "a5base"):
        (tmp_path / directory).mkdir(parents=True, exist_ok=True)
    _write(tmp_path / "host.json", "{}\n")
    _write(tmp_path / "a5-manifest.json", "{}\n")
    _write(tmp_path / "gpu0.lock", "")
    _write(tmp_path / "cpus-0-3.lock", "")
    constants_path, sigmas = _constants_file(tmp_path)
    node_specs = {}
    node_dirs = {}
    node_configs = {}
    dataset_manifests = {}
    for index, node in enumerate(N.NODES):
        spec_path, spec_sha = _node_spec(tmp_path, node, index)
        root, manifest_sha = _node_dir(tmp_path / "nodes" / node, node)
        start_code = S._node_code_manifest(root)[0]
        node_specs[node] = spec_sha
        node_dirs[node] = root
        dataset_manifests[node] = manifest_sha
        env = PX.NODE_ENVIRONMENTS[node]
        interpreter = str(tmp_path / "envs" / env / "bin" / "python")
        _write(Path(interpreter), "# synthetic interpreter\n")
        node_configs[node] = {
            "node_spec_path": str(spec_path), "node_spec_sha256": spec_sha, "node_dir": str(root),
            "environment": env, "interpreter": interpreter, "measured_run_seconds": 10.0 + index,
            "start_code_sha256": start_code, "dataset_manifest_sha256": manifest_sha,
            "data_path": "none" if node == PX.BREAKOUT_NODE else "external_symlink",
        }
    environments = {}
    for env_name in ("torch312", "jax312"):
        py = str(tmp_path / "envs" / env_name / "bin" / "python")
        _write(Path(py), "# synthetic interpreter\n")
        environments[env_name] = {
            "python": py, "python_version": "3.12.16", "numpy": "2.5.4",
            "torch": "2.6.0+cu124" if env_name == "torch312" else None,
            "jax": None if env_name == "torch312" else "0.4.35",
            "xla_python_client_preallocate": False,
        }
        # node_configs point at the same environment interpreter path
    for node in N.NODES:
        env = PX.NODE_ENVIRONMENTS[node]
        node_configs[node]["interpreter"] = environments[env]["python"]
    proposer_base = "http://127.0.0.1:18080/v1"
    proposer_identity = {
        "model": "gemma4_31b", "base_url": proposer_base,
        "model_file_sha256": "a" * 64, "server_build_sha256": "b" * 64, "adapter_sha256": "c" * 64,
        "context_tokens": 32768, "thinking": False, "schema": "manager_proposal/v2-diff",
        "cache_prompt": False,
    }
    identity_path = _write(tmp_path / "proposer-identity.json", json.dumps(proposer_identity) + "\n")
    attestation = {
        "schema": S.PROPOSER_ATTESTATION_SCHEMA, "host": "TASL-7", "gpu_uuid": PROPOSER_UUID,
        "gpu_model": GPU_MODEL, "base_url": proposer_base,
        "lease_path": "/home/dowling/r1_locks/gpu0.lock", "lease_held": True, "pid": 5678,
        "model_file_sha256": "a" * 64, "server_build_sha256": "b" * 64,
        "observed_utc": _utc_text(now),
    }
    attestation_path = _write(tmp_path / "proposer-attestation.json", json.dumps(attestation) + "\n")
    sidecar_py = _write(tmp_path / "bin" / "sidecar_python", "# synthetic\n")
    sidecar_serve = _write(tmp_path / "bin" / "sidecar_serve.py", "# synthetic\n")
    wrapper_py = _write(tmp_path / "bin" / "wrapper_python", "# synthetic\n")
    wrapper_script = _write(tmp_path / "bin" / "wrapper.py", "# synthetic\n")
    watchdog_py = _write(tmp_path / "bin" / "watchdog_python", "# synthetic\n")
    watchdog_script = _write(tmp_path / "bin" / "watchdog.py", "# synthetic\n")
    heartbeat_py = _write(tmp_path / "bin" / "heartbeat_python", "# synthetic\n")
    heartbeat_script = _write(tmp_path / "bin" / "heartbeat.py", "# synthetic\n")
    driver_py = _write(tmp_path / "bin" / "driver_python", "# synthetic\n")
    argv_pins = {
        str(sidecar_py): _sha_file(sidecar_py), str(sidecar_serve): _sha_file(sidecar_serve),
        str(wrapper_py): _sha_file(wrapper_py), str(wrapper_script): _sha_file(wrapper_script),
        str(watchdog_py): _sha_file(watchdog_py), str(watchdog_script): _sha_file(watchdog_script),
        str(heartbeat_py): _sha_file(heartbeat_py), str(heartbeat_script): _sha_file(heartbeat_script),
    }
    e1_template = json.loads((REPO / "r1/tests/fixtures/d3c_fixed_smoke/e1_record.json").read_text())
    e1_files = {}
    launch_fixtures = {}
    for node in N.NODES:
        record = json.loads(json.dumps(e1_template))
        record["node"]["name"] = node
        row = _write(tmp_path / "fixtures" / f"{node}-e1.json",
                     json.dumps(record, indent=1, sort_keys=True) + "\n")
        e1_files[node] = row
        launch_fixtures[node] = {"e1_record_path": str(row), "e1_record_sha256": _sha_file(row),
                                 "instance_seed": N.INSTANCE_BLOCKS[node][0]}
    proposer_dir = tmp_path / "proposer"
    proposer_dir.mkdir(parents=True, exist_ok=True)
    watchdog_token_path = _write(tmp_path / "watchdog-token.txt", "watchdog-secret\n")
    watchdog_token_path.chmod(0o600)
    remote_lease_path = "/home/dowling/r1_locks/gpu0.lock"
    minimal_watchdog_argv = [
        str(watchdog_py), str(watchdog_script),
        "--proposer-dir", str(proposer_dir),
        "--lease", remote_lease_path,
        "--bind", "100.106.74.51",
        "--port", "18090",
        "--token-file", str(watchdog_token_path),
    ]
    minimal_watchdog_kinds = [
        "file", "file", "literal", "dir", "literal", "file",
        "literal", "literal", "literal", "literal", "literal", "private_token",
    ]
    watchdog_attestation = {
        "schema": PX.WATCHDOG_ATTESTATION_SCHEMA, "host": "TASL-7",
        "pid": 6789, "process_identity": "proc:synthetic-watchdog",
        "argv": minimal_watchdog_argv, "watchdog_sha256": _sha_file(watchdog_script),
        "proposer_dir": str(proposer_dir), "lease_path": remote_lease_path,
        "token_file_path": str(watchdog_token_path), "observed_utc": _utc_text(now),
    }
    watchdog_attestation_path = _write(
        tmp_path / "watchdog-attestation.json",
        json.dumps(watchdog_attestation, indent=1, sort_keys=True) + "\n")
    runtime = {
        "schema": PX.RUNTIME_SCHEMA, "harness_root": str(harness_root),
        "constants_path": str(constants_path), "arms_record_path": str(arms),
        "a3_artifacts": str(tmp_path / "a3"), "a5_artifacts": str(tmp_path / "a5"),
        "a5_base": str(tmp_path / "a5base"), "a5_host_config": str(tmp_path / "host.json"),
        "a5_manifest_path": str(tmp_path / "a5-manifest.json"),
        "proposer": {"base_url": proposer_base, "model": "gemma4_31b", "max_tokens": 4096,
                     "temperature": 0.2, "cache_prompt": False},
        "proposer_identity_path": str(identity_path), "proposer_identity_sha256": _sha_file(identity_path),
        "proposer_attestation_path": str(attestation_path),
        "proposer_attestation_sha256": _sha_file(attestation_path),
        "proposer_renewal_chain": [],
        "sidecar_url": "http://127.0.0.1:18088",
        "sidecar_command": [str(sidecar_py), str(sidecar_serve)],
        "sidecar_runtime_path": str(sidecar_runtime),
        "sidecar_reserve_mib": 9360, "worker_reserve_mib": 1110, "headroom_mib": 2048,
        "placement": {"schema": P.REQUEST_SCHEMA, "host": "tasl2", "mode": "beside_worker",
                      "worker_gpu_uuid": WORKER_UUID, "sidecar_gpu_uuid": WORKER_UUID,
                      "endpoint_gpu_uuid": WORKER_UUID, "required_worker_mib": 1110,
                      "required_sidecar_mib": 9360, "headroom_mib": 2048,
                      "max_foreign_processes": 0, "deployment_digest": "d" * 64,
                      "lease_path": str(tmp_path / "gpu0.lock")},
        "lease_paths": [str(tmp_path / "gpu0.lock"), str(tmp_path / "cpus-0-3.lock")],
        "own_pids": [1234], "worker_pids": [],
        "worker_cpu_list": [0, 1, 2, 3], "worker_memory_limit": "8G",
        "worker_cgroup_parent": "/sys/fs/cgroup/app.slice/pbc-d3c-11111111111111111111111111111111.scope/workers",
        "driver_cgroup_scope": "/sys/fs/cgroup/app.slice/pbc-d3c-11111111111111111111111111111111.scope/driver",
        "driver_interpreter": str(driver_py),
        "driver_environment": {"python_version": "3.12.15", "lightgbm": "4.7.0", "numpy": "2.4.4"},
        "environments": environments, "nodes": node_configs,
        "paper_file_pins": paper_pins, "harness_file_pins": harness_pins,
        "unisolated_reason": "synthetic production desk test",
        "worker_retry_policy": {"max_infra_reruns": 0, "lost_verification": "stop",
                                "manager_transport": "stop"},
        "audit_placement": {"host": "tasl2", "gpu_uuid": WORKER_UUID, "gpu_model": GPU_MODEL,
                            "serial": True, "proposer_audits": False, "same_node_environment": True},
        "argv_file_pins": argv_pins,
        "pinned_argv": {"sidecar": [str(sidecar_py), str(sidecar_serve)],
                        "wrapper": [str(wrapper_py), str(wrapper_script)],
                        "watchdog": list(minimal_watchdog_argv),
                        "heartbeat": [str(heartbeat_py), str(heartbeat_script)]},
        "argv_argument_kinds": {
            "sidecar": ["file", "file"], "wrapper": ["file", "file"],
            "watchdog": list(minimal_watchdog_kinds), "heartbeat": ["file", "file"]},
        "watchdog": {"base_url": "http://127.0.0.1:18090", "token_env": "D3C_WATCHDOG_TOKEN",
                     "wrapper_path": str(wrapper_script), "wrapper_sha256": _sha_file(wrapper_script),
                     "wrapper_argv": [str(wrapper_py), str(wrapper_script)],
                     "watchdog_path": str(watchdog_script), "watchdog_sha256": _sha_file(watchdog_script),
                     "watchdog_argv": list(minimal_watchdog_argv),
                     "heartbeat_path": str(heartbeat_script),
                     "heartbeat_sha256": _sha_file(heartbeat_script),
                     "heartbeat_argv": [str(heartbeat_py), str(heartbeat_script)]},
        "watchdog_attestation_path": str(watchdog_attestation_path),
        "watchdog_attestation_sha256": _sha_file(watchdog_attestation_path),
        "batch_dependencies": [],
        "launch_fixtures": launch_fixtures,
        "call80_prompt_measurement": {"call_index": 80, "peak_sidecar_mib": 9000,
                                      "sidecar_reserve_mib": 9360, "forecast_training_overlap": 0},
        "host_hard_limit": {"implementation": "systemd-run", "seconds_per_host": 8440.21065},
    }
    pins = {name: _hex(f"pin:{name}") for name in sorted(R.REQUIRED_PINS)}
    pins.update({
        "arms_frozen_record": _sha_file(arms), "a2_constants": _sha_file(constants_path),
        "analysis": _sha_file(Path(O.__file__)), "sidecar": _sha_file(sidecar_runtime),
        "a3_model": "f" * 64, "a5_model": "d" * 64,
        "dataset": PX.dataset_map_digest(runtime), "start_code": PX.start_code_map_digest(runtime),
    })
    runtime["placement"]["deployment_digest"] = pins["a5_model"]
    world = {
        "tmp": tmp_path, "now": now, "paper_commit": paper_commit, "harness_commit": harness_commit,
        "runtime": runtime, "pins": pins, "node_spec_sha256": node_specs, "nodes": node_dirs,
        "constants_path": constants_path, "sigmas": sigmas, "environments": environments,
        "node_configs": node_configs, "attestation": attestation, "identity": proposer_identity,
        "launch_fixtures": launch_fixtures, "out": tmp_path / attempt,
        "watchdog_attestation": watchdog_attestation,
        "watchdog_attestation_path": watchdog_attestation_path,
        "watchdog_token_path": watchdog_token_path, "proposer_dir": proposer_dir,
        "remote_lease_path": remote_lease_path,
    }
    payload = _spec_payload(world)
    spec = R.LaunchSpec.from_launch(payload)
    world["spec"] = spec
    world["spec_payload"] = payload
    return world


def _write_json(path: Path, payload) -> tuple[Path, str]:
    path = _write(path, json.dumps(payload, indent=1, sort_keys=True) + "\n")
    return path, _sha_file(path)


def _full_launch(tmp_path: Path, world: dict, *, attempt_override: int | None = None,
                 prior_attempts_payload: dict | None = None):
    runtime = world["runtime"]
    runtime_path, runtime_sha = _write_json(tmp_path / "runtime.json", runtime)
    out = world["out"].resolve()
    spec_payload = json.loads(json.dumps(world["spec_payload"]))
    if attempt_override is not None:
        spec_payload["attempt"] = attempt_override
    spec_payload["notes"] = {
        "production_runtime_sha256": runtime_sha,
        "independent_review_commit": "9" * 40,
        "launch_id_and_fresh_attempt_root": f"{spec_payload['launch_id']}:{out}",
    }
    launch_path, launch_sha = _write_json(tmp_path / "launch.json", spec_payload)
    spec = R.LaunchSpec.from_launch(spec_payload)
    now = _now()
    signed_utc = _utc_text(now - timedelta(minutes=5))
    note_fields = {
        "approved": "true", "stage": PX.STAGE, "classification": PX.CLASSIFICATION,
        "signed_by": "synthetic author", "signed_utc": signed_utc,
        "paper_commit": world["paper_commit"], "harness_commit": world["harness_commit"],
        "launch_spec_sha256": launch_sha, "independent_review_commit": "9" * 40,
        "launch_id_and_fresh_attempt_root": spec_payload["notes"]["launch_id_and_fresh_attempt_root"],
        "baseline_policy": "counted_in_w", "verify_seed_policy": "per_call",
    }
    note_text = "# Synthetic signed production note\n\n```text\n" + \
        "".join(f"{key}: {value}\n" for key, value in note_fields.items()) + "```\n"
    note_path = _write(tmp_path / "note.md", note_text)
    note_sha = _sha_file(note_path)
    tree = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD^{tree}"], text=True).strip()
    final_fixture, final_fixture_sha = _write_json(tmp_path / "final-fixture.json", {
        "schema": PX.FINAL_FIXTURE_SCHEMA, "pass": True, "harness_commit": spec.harness_commit,
        "candidate_commit": world["paper_commit"], "candidate_tree": tree,
        "protected_partition_reads": 0, "pytest_passed": 5, "pytest_skipped": 0,
        "distinct_verify_pairs": True, "production_stage": PX.STAGE,
        "production_roster_campaigns": 144, "per_call_boundary_calls": [20, 21, 79, 80],
    })
    log_file = _write(tmp_path / "focused" / "focused_tests.log", "16 passed in 6.0s\n")
    focused_outputs = {
        "final_fixture": {"skipped": 0, "protected_partition_reads": 0,
                          "production_roster_campaigns": 144,
                          "per_call_boundary_calls": [20, 21, 79, 80]},
        "focused_tests": {"passed": 16, "skipped": 0, "failed": 0, "errors": 0,
                          "log_path": str(log_file), "log_sha256": _sha_file(log_file)},
        "gate_a": {"verdict": "PASS", "campaigns": 12, "audits": 12, "nodes": 3, "arms": 4,
                   "audit_reuse_distinct": True},
        "launch_fixture": {"nodes": list(N.NODES), "sha256": "5" * 64},
        "audit_readiness": {"protected_partition_reads": 0, "passed": 12, "skipped": 0},
        "watchdog": {"heartbeat_ok": True, "release_ok": True, "sigkill_wrapper_release": True,
                     "sigkill_driver_release": True, "stalled_client_release": True,
                     "release_within_s": 12.5},
    }
    evidence_paths = {}
    for key in PX.PRODUCTION_FOCUSED_KEYS:
        command = "python -m pytest -q -p no:cacheprovider -rfE " + " ".join(PX.PRODUCTION_FOCUSED_TESTS[key])
        p, h = _write_json(tmp_path / "focused" / f"{key}.json", {
            "schema": PX.FOCUSED_EVIDENCE_SCHEMA, "check": key, "pass": True,
            "command": command, "outputs": focused_outputs[key],
        })
        evidence_paths[key] = {"pass": True, "evidence_path": str(p), "evidence_sha256": h}
    matched_suite, matched_suite_sha = _write_json(tmp_path / "matched-suite.json", {
        "schema": PX.MATCHED_SUITE_SCHEMA, "zero_new_failures": True, "new_failure_error_ids": [],
        "required_skips": 0,
        "base_commit": world["paper_commit"], "tip_commit": world["paper_commit"],
        "base": {"failed": 0, "errors": 0, "skipped": 2, "passed": 100},
        "tip": {"failed": 0, "errors": 0, "skipped": 2, "passed": 116},
        "base_failure_error_ids": [], "tip_failure_error_ids": [],
        "command": "python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests",
        "focused_checks": evidence_paths,
    })
    fixtures = {node: PX.build_production_launch_fixture_receipt(spec, runtime, node)
                for node in N.NODES}
    launch_fixture, launch_fixture_sha = _write_json(tmp_path / "launch-fixture.json", {
        "schema": PX.LAUNCH_FIXTURE_BUNDLE_SCHEMA, "pass": True, "fixtures": fixtures,
    })
    prior_attempts, prior_attempts_sha = _write_json(
        tmp_path / "prior-attempts.json",
        prior_attempts_payload if prior_attempts_payload is not None else {
            "schema": PX.PRIOR_ATTEMPTS_SCHEMA, "current_attempt": 1, "attempts": [],
        })
    snapshot_policy, snapshot_policy_sha = _write_json(tmp_path / "snapshot-policy.json", {
        "schema": "d3c_snapshot_policy/v1", "code_only_snapshot": True, "data_symlink": True,
        "external_symlinks": True,
        "dataset_manifests": {node: runtime["nodes"][node]["dataset_manifest_sha256"] for node in N.NODES},
        "dataset_manifest_sha256": spec.pins["dataset"],
        "approved_review_commit": world["paper_commit"],
    })
    binding_payload = {
        "schema": S.ADDENDUM_SCHEMA, "note_sha256": note_sha, "launch_spec_sha256": launch_sha,
        "independent_review_commit": "9" * 40,
        "launch_id_and_fresh_attempt_root": spec_payload["notes"]["launch_id_and_fresh_attempt_root"],
        "driver_sha256": _sha_file(Path(PX.__file__)),
        "final_fixture_receipt_path": str(final_fixture), "final_fixture_receipt_sha256": final_fixture_sha,
        "matched_suite_receipt_path": str(matched_suite), "matched_suite_receipt_sha256": matched_suite_sha,
        "launch_fixture_receipt_path": str(launch_fixture),
        "launch_fixture_receipt_sha256": launch_fixture_sha,
        "prior_attempts_path": str(prior_attempts), "prior_attempts_sha256": prior_attempts_sha,
        "paper_file_pins_sha256": PX._mapping_sha(runtime["paper_file_pins"]),
        "harness_file_pins_sha256": PX._mapping_sha(runtime["harness_file_pins"]),
        "snapshot_policy_path": str(snapshot_policy), "snapshot_policy_sha256": snapshot_policy_sha,
        "pin_supersessions": {},
    }
    binding_text = "# Synthetic production launch binding\n\n```json\n" + \
        json.dumps(binding_payload, indent=1, sort_keys=True) + "\n```\n"
    binding_path = _write(tmp_path / "binding.md", binding_text)
    binding_sha = _sha_file(binding_path)
    binding = S.load_launch_binding(binding_path, binding_sha, note_sha)
    note, note_digest = PX.load_production_note(note_path, note_sha)
    loaded_spec, launch_digest = PX.load_production_spec(launch_path, launch_sha)
    loaded_runtime, runtime_digest = PX.load_production_runtime(runtime_path, runtime_sha)
    return {
        "note": note, "note_path": note_path, "note_sha256": note_sha,
        "binding": binding, "binding_path": binding_path, "binding_sha256": binding_sha,
        "spec": loaded_spec, "launch_path": launch_path, "launch_sha256": launch_digest,
        "runtime": loaded_runtime, "runtime_path": runtime_path, "runtime_sha256": runtime_digest,
        "world": world, "out": out,
    }


def _enable_full_production_argv(tmp_path: Path, world: dict) -> dict:
    """Install the complete production argument vectors (all declared kinds)."""
    runtime = world["runtime"]
    driver_script = _write(tmp_path / "bin" / "driver_script.py",
                           "# synthetic production driver script\n")
    driver_python = runtime["driver_interpreter"]
    pins = runtime["argv_file_pins"]
    pins[driver_python] = _sha_file(driver_python)
    pins[str(driver_script)] = _sha_file(driver_script)
    lease_path = world["remote_lease_path"]
    proposer_dir = tmp_path / "proposer"
    proposer_dir.mkdir(parents=True, exist_ok=True)
    wrapper_token = _write(tmp_path / "wrapper-token.txt", "wrapper-secret\n")
    wrapper_token.chmod(0o600)
    watchdog_token = _write(tmp_path / "watchdog-token.txt", "watchdog-secret\n")
    watchdog_token.chmod(0o600)
    sidecar_argv = list(runtime["pinned_argv"]["sidecar"])
    wrapper_py, wrapper_script = runtime["pinned_argv"]["wrapper"][:2]
    watchdog_py, watchdog_script = runtime["pinned_argv"]["watchdog"][:2]
    heartbeat_py, heartbeat_script = runtime["pinned_argv"]["heartbeat"][:2]
    note_path = tmp_path / "note.md"
    binding_path = tmp_path / "binding.md"
    launch_path = tmp_path / "launch.json"
    runtime_path = tmp_path / "runtime.json"
    out_path = str(Path(world["out"]).resolve())
    cfg = runtime["watchdog"]
    wrapper_argv = [wrapper_py, wrapper_script]
    wrapper_kinds = ["file", "file"]
    for flag, value, kind in (
            ("--driver-python", driver_python, "file"),
            ("--driver-script", str(driver_script), "file"),
            ("--watchdog-url", cfg["base_url"], "url"),
            ("--token-file", str(wrapper_token), "private_token"),
            ("--heartbeat-sender", heartbeat_script, "file"),
            ("--token-env", cfg["token_env"], "literal"),
            ("--heartbeat-interval", "5.0", "literal"),
            ("--heartbeat-timeout", "5.0", "literal"),
            ("--max-failures", "3", "literal"),
            ("--freeze-grace-s", "5.0", "literal"),
            ("--", None, "literal"),
            ("--note", str(note_path), "launch_material"),
            ("--note-sha256", "{note_sha256}", "digest_placeholder"),
            ("--binding", str(binding_path), "launch_material"),
            ("--binding-sha256", "{binding_sha256}", "digest_placeholder"),
            ("--launch", str(launch_path), "launch_material"),
            ("--runtime", str(runtime_path), "launch_material"),
            ("--out-root", out_path, "fresh_root")):
        wrapper_argv.append(flag)
        wrapper_kinds.append("literal")
        if value is not None:
            wrapper_argv.append(value)
            wrapper_kinds.append(kind)
    heartbeat_argv = [heartbeat_py, heartbeat_script]
    heartbeat_kinds = ["file", "file"]
    for flag, value, kind in (
            ("--url", cfg["base_url"], "url"),
            ("--token-file", str(wrapper_token), "private_token"),
            ("--wrapper-pid", "{wrapper_pid}", "pid_placeholder"),
            ("--driver-pid", "{driver_pid}", "pid_placeholder"),
            ("--wrapper-identity", "{wrapper_identity}", "identity_placeholder"),
            ("--driver-identity", "{driver_identity}", "identity_placeholder"),
            ("--interval", "5.0", "literal"),
            ("--timeout", "5.0", "literal"),
            ("--max-failures", "3", "literal")):
        heartbeat_argv.extend([flag, value])
        heartbeat_kinds.extend(["literal", kind])
    watchdog_argv = [watchdog_py, watchdog_script]
    watchdog_kinds = ["file", "file"]
    for flag, value, kind in (
            ("--proposer-dir", str(proposer_dir), "dir"),
            ("--lease", lease_path, "file"),
            ("--bind", "100.106.74.51", "literal"),
            ("--port", "18090", "literal"),
            ("--token-file", str(watchdog_token), "private_token"),
            ("--adapter-marker", "d3c_health_adapter.py", "literal"),
            ("--server-marker", "llama-server", "literal"),
            ("--heartbeat-timeout-s", "20", "literal")):
        watchdog_argv.extend([flag, value])
        watchdog_kinds.extend(["literal", kind])
    runtime["pinned_argv"] = {
        "sidecar": sidecar_argv, "wrapper": wrapper_argv,
        "watchdog": watchdog_argv, "heartbeat": heartbeat_argv}
    runtime["argv_argument_kinds"] = {
        "sidecar": ["file", "file"], "wrapper": wrapper_kinds,
        "watchdog": watchdog_kinds, "heartbeat": heartbeat_kinds}
    runtime["sidecar_command"] = sidecar_argv
    runtime["watchdog"]["wrapper_argv"] = wrapper_argv
    runtime["watchdog"]["watchdog_argv"] = watchdog_argv
    runtime["watchdog"]["heartbeat_argv"] = heartbeat_argv
    attestation_path = world["watchdog_attestation_path"]
    attestation = json.loads(attestation_path.read_text(encoding="utf-8"))
    attestation.update({
        "argv": watchdog_argv, "proposer_dir": str(proposer_dir),
        "lease_path": lease_path, "token_file_path": str(watchdog_token),
        "watchdog_sha256": runtime["watchdog"]["watchdog_sha256"],
    })
    attestation_path.write_text(json.dumps(attestation, indent=1, sort_keys=True) + "\n",
                                encoding="utf-8")
    runtime["watchdog_attestation_sha256"] = _sha_file(attestation_path)
    world["watchdog_attestation"] = attestation
    return {
        "note_path": note_path, "binding_path": binding_path,
        "launch_path": launch_path, "runtime_path": runtime_path,
        "out_path": out_path, "wrapper_token": wrapper_token,
        "watchdog_token": watchdog_token, "proposer_dir": proposer_dir,
        "driver_python": driver_python, "driver_script": driver_script,
        "lease_path": lease_path,
    }


def _monitor_row(run_id: str, *, foreign: bool = False, row_flag: bool | None = None,
                 campaign_flag: bool | None = None, foreign_seen: bool | None = None,
                 foreign_samples: list | None = None) -> dict:
    flag = (not foreign) if row_flag is None else row_flag
    campaign = flag if campaign_flag is None else campaign_flag
    seen = foreign if foreign_seen is None else foreign_seen
    if foreign_samples is None:
        foreign_samples = ([{"sample": 1, "count": 1, "memory_mib": 512}] if foreign else [])
    return {"run_id": run_id, "card_to_itself": flag,
            "campaign_card_to_itself": campaign, "foreign_seen": seen,
            "samples": max(1, len(foreign_samples) + 1),
            "peak_foreign_count": 1 if foreign_samples else 0,
            "peak_foreign_memory_mib": 512 if foreign_samples else 0,
            "foreign_samples": list(foreign_samples), "retry_count": 0, "errors": []}


def _ledger_run_ids(runs_root: Path) -> list[str]:
    rows = [json.loads(line) for line in
            (Path(runs_root) / "campaign_ledger.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()]
    return sorted(R._executed_run_ids(rows))


def _populate_complete_sharing(factory, *, arm: str, node: str, seed: int, runs_root: Path,
                               shared: bool = False) -> None:
    ids = _ledger_run_ids(runs_root)
    rows = [_monitor_row(run_id, foreign=shared) for run_id in ids]
    factory.co_tenancy_records.extend(rows)
    factory.worker_intervals.extend(
        {"start_s": 0.0, "end_s": 0.1, "duration_s": 0.1, "run_id": run_id, "node": node}
        for run_id in ids)
    factory.campaign_flags[(arm, node, seed)] = {
        "card_to_itself": not shared, "foreign_seen": shared, "runs_seen": len(ids)}


def _install_fake_audit_monitor(monkeypatch, *, sighting_calls=(), timeout_calls=(), oom_calls=()):
    """Desk adapter mirroring Writer's audit-sharing fixture in R6 §8.2 checks."""
    calls = {"count": 0, "records": []}
    sighting_calls = set(sighting_calls)
    timeout_calls = set(timeout_calls)
    oom_calls = set(oom_calls)

    class FakeMonitor:
        def __init__(self, foreign: bool):
            self.foreign_seen = foreign
            self.foreign_samples = ([{"sample": 2, "time_s": 0.1,
                                      "time_utc": "2026-12-15T00:00:00Z",
                                      "count": 1, "memory_mib": 512}]
                                    if foreign else [])
            self.errors = []
            self.samples = 0

        def sample(self):
            self.samples += 1

        def start(self):
            return None

        def stop(self):
            return None

        def record(self, run_id, start_s, end_s):
            return {"run_id": run_id, "start_s": start_s, "end_s": end_s,
                    "duration_s": end_s - start_s, "samples": self.samples,
                    "foreign_seen": self.foreign_seen,
                    "peak_foreign_count": 1 if self.foreign_seen else 0,
                    "peak_foreign_memory_mib": 512 if self.foreign_seen else 0,
                    "foreign_samples": [dict(row) for row in self.foreign_samples],
                    "foreign_sample_times_s": [row["time_s"] for row in self.foreign_samples],
                    "card_to_itself": not self.foreign_seen,
                    "unknown_memory_samples": 0, "sidecar_peak_memory_mib": 0,
                    "retry_count": 0, "retry_errors": [], "errors": []}

    class FakeBase:
        def __init__(self, *, timed_out: bool, stage: Path):
            self.timed_out, self.stage = timed_out, stage

        def run(self, run_id, limits, **kwargs):
            run_dir = None
            if kwargs.get("_oom") is True:
                run_dir = self.stage
                run_dir.mkdir(parents=True, exist_ok=True)
                (run_dir / "run.log").write_text(
                    "torch.cuda.OutOfMemoryError: out of memory\n", encoding="utf-8")
            return SimpleNamespace(
                run_dir=run_dir,
                outcome=SimpleNamespace(kind="ok", reason="ok", value=0.75, to_dict=lambda: {}),
                record={"process": {"timed_out": self.timed_out}})

    def factory(spec_arg, runtime, node, audit_target, *, arm, seed,
                audit_records, state, monitor_factory=None, campaign_state=None,
                dispatch_gate=None):
        counter = {"n": 0}
        def runner(_node, tree, seeds):
            if dispatch_gate is not None:
                dispatch_gate.wait_ready()
            rows = []
            for audit_seed in seeds:
                index = counter["n"]
                counter["n"] += 1
                calls["count"] += 1
                foreign = index in sighting_calls
                timed_out = index in timeout_calls
                is_oom = index in oom_calls
                monitor = FakeMonitor(foreign)
                base = FakeBase(timed_out=timed_out, stage=Path(audit_target) / f"fake-run-{index}")
                if is_oom:
                    def make_oom_base(base=base):
                        original_run = base.run
                        def run(run_id, limits, **kwargs):
                            kwargs["_oom"] = True
                            return original_run(run_id, limits, **kwargs)
                        return run
                    base.run = make_oom_base(base)
                monitored = PX._MonitoredAuditRunner(
                    base, spec=spec_arg, runtime=runtime, node=node, arm=arm, seed=seed,
                    audit_dir=audit_target, audit_records=audit_records, state=state,
                    monitor_factory=lambda *a, **k: monitor,
                    campaign_state=campaign_state)
                result = monitored.run(f"audit-{index}", limits=None,
                                       train_seed=int(audit_seed), split_seed=int(audit_seed))
                if timed_out or is_oom:
                    raise A.AuditStop("fixture exclusive-card audit timeout/oom")
                value = 0.5 + (int(audit_seed) % 1000) / 10000.0
                rows.append(A.Run(seed=int(audit_seed), metric=value,
                                  run_sha256=_sha_bytes(f"{tree}:{audit_seed}:{index}".encode()),
                                  seconds=0.25))
            return rows
        return runner

    monkeypatch.setattr(PX, "_default_audit_runner", factory)
    return calls


def _admission_record(spec: R.LaunchSpec, **overrides):
    card = {"schema": R.WORKER_CARD_SCHEMA, "host": spec.worker["host"],
            "gpu_uuid": spec.worker["gpu_uuid"], "memory_total_mib": 24564,
            "memory_free_mib": 24000,
            "compute_apps": [{"gpu_uuid": spec.worker["gpu_uuid"], "pid": 10, "used_memory_mib": 500}],
            "own_pids": [10], "lease_held": True, "timestamp": _utc_text(_now())}
    card.update(overrides)
    return card


def _observation(spec: R.LaunchSpec, runtime: dict, deployment_digest: str, **overrides):
    value = {
        "schema": P.OBSERVED_SCHEMA, "host": spec.worker["host"],
        "gpu_uuid": spec.worker["gpu_uuid"], "memory_total_mib": 24564,
        "memory_free_mib": 20000, "compute_apps": [
            {"gpu_uuid": spec.worker["gpu_uuid"], "pid": 10, "used_memory_mib": 500},
            {"gpu_uuid": spec.worker["gpu_uuid"], "pid": 99, "used_memory_mib": 9500},
        ], "own_pids": [10, 99], "sidecar_idle": True, "lease_held": True,
        "endpoint_gpu_uuid": spec.worker["gpu_uuid"], "timestamp": _utc_text(_now()),
        "endpoint_digest": deployment_digest,
    }
    value.update(overrides)
    return value


def test_production_pd1_stage_roster_constants_and_node_specs(tmp_path):
    world = _world(tmp_path)
    spec = world["spec"]
    roster = PX.assert_production_roster(spec)
    assert roster["roster"] == 144 and roster["roots"] == 36
    assert [seed for _arm, _node, seed in PX.roster_units(spec)][:4] == [71001] * 4
    assert sorted({seed for _arm, _node, seed in PX.roster_units(spec)}) == list(range(71001, 71037))
    assert not ({79001, 79002} & {seed for _arm, _node, seed in PX.roster_units(spec)})
    constants = PX.build_constants(world["constants_path"], PX._sha_file(world["constants_path"]),
                                   N.NODES)
    for node in N.NODES:
        assert constants.noise[node]["sigma_local"] == constants.noise[node]["sigma_node"]
        assert constants.noise[node]["sigma_structural"] == constants.noise[node]["sigma_node"]
        assert constants.noise[node]["delta_n"] == 0.0
        assert len(constants.vectors["A2"][node]) == 12
    roots = PX.validate_node_roots(spec, world["runtime"])
    assert roots["mlab_cifar10"]["suite"] == "MLAgentBench"
    assert roots["mlgym_fmnist"]["suite"] == "MLGym"
    assert roots["mlgym_breakout_minatar"]["suite"] == "MLGym"
    assert roots["mlab_cifar10"]["run_budget"]["value"] == 1000
    assert roots["mlgym_breakout_minatar"]["run_budget"]["value"] == 1002
    # wrong stage or env pin mismatch is refused fail-closed
    bad = _spec_payload(world, stage="D.3c")
    bad_path, bad_sha = _write_json(tmp_path / "bad-stage.json", bad)
    with pytest.raises(PX.ProductionStop, match="d3c_t1_descriptive"):
        PX.load_production_spec(bad_path, bad_sha)
    broken = json.loads(json.dumps(world["runtime"]))
    broken["nodes"]["mlgym_breakout_minatar"]["environment"] = "torch312"
    with pytest.raises(PX.ProductionStop, match="environment"):
        PX.validate_node_spec("mlgym_breakout_minatar", spec, broken)


def test_production_pd2_attestation_renewal_boundaries_and_live_identity(tmp_path):
    world = _world(tmp_path)
    spec = world["spec"]
    runtime = world["runtime"]
    now = world["now"]
    identity = PX._validate_proposer_identity(runtime)
    state = PX.validate_renewal_chain(runtime, spec, identity, now=now)
    # 23h59m pass, 24h01m stop
    recent = dict(runtime)
    att = json.loads(json.dumps(world["attestation"]))
    att["observed_utc"] = _utc_text(now - timedelta(hours=23, minutes=59))
    recent_path, recent_sha = _write_json(tmp_path / "att-recent.json", att)
    recent["proposer_attestation_path"], recent["proposer_attestation_sha256"] = str(recent_path), recent_sha
    PX.validate_renewal_chain(recent, spec, identity, now=now)
    old = json.loads(json.dumps(att))
    old["observed_utc"] = _utc_text(now - timedelta(hours=24, minutes=1))
    old_path, old_sha = _write_json(tmp_path / "att-old.json", old)
    recent["proposer_attestation_path"], recent["proposer_attestation_sha256"] = str(old_path), old_sha
    with pytest.raises(PX.ProductionStop, match="24 hours|renewal before expiry"):
        PX.validate_renewal_chain(recent, spec, identity, now=now)
    # in-gap renewal passes; >12h gap stops; stale original stops at expiry
    base = now - timedelta(hours=2)
    att_early = json.loads(json.dumps(world["attestation"]))
    att_early["observed_utc"] = _utc_text(base)
    early_path, early_sha = _write_json(tmp_path / "att-early.json", att_early)
    early = dict(runtime)
    early["proposer_attestation_path"], early["proposer_attestation_sha256"] = str(early_path), early_sha
    original = PX.validate_renewal_chain(early, spec, identity, now=base)["original"]
    health = {"status": "ok", "pid": 5678, "gpu_uuid": PROPOSER_UUID,
              "lease_path": "/home/dowling/r1_locks/gpu0.lock"}
    renewal = PX.build_renewal_record(original, identity, health, now=now - timedelta(minutes=30))
    renewed = dict(early)
    renewed["proposer_renewal_chain"] = [renewal]
    PX.validate_renewal_chain(renewed, spec, identity, now=now)
    late_gap = json.loads(json.dumps(renewal))
    late_gap["observed_utc"] = _utc_text(base + timedelta(hours=13))
    late_gap["renewal_of_sha256"] = PX.attestation_digest(original)
    late = dict(early)
    late["proposer_renewal_chain"] = [late_gap]
    with pytest.raises(PX.ProductionStop, match="gap exceeds 12 hours"):
        PX.validate_renewal_chain(late, spec, identity, now=base + timedelta(hours=13))
    # changed PID, GPU, lease, model, server or adapter stops
    for field, value in (("pid", 9999), ("gpu_uuid", "GPU-99999999-9999-9999-9999-999999999999"),
                         ("lease_path", "/other.lock"), ("model_file_sha256", "e" * 64),
                         ("server_build_sha256", "f" * 64), ("adapter_sha256", "1" * 64)):
        bad = json.loads(json.dumps(renewal))
        bad[field] = value
        bad["renewal_of_sha256"] = PX.attestation_digest(original)
        if field in ("model_file_sha256", "server_build_sha256", "adapter_sha256"):
            changed = dict(early)
            changed["proposer_renewal_chain"] = [bad]
            with pytest.raises(PX.ProductionStop):
                PX.validate_renewal_chain(changed, spec, identity, now=now)
        else:
            with pytest.raises(PX.ProductionStop):
                PX.validate_renewal_record(bad, original, identity, now=now)
    # missing renewal at expiry
    expired = dict(early)
    expired["proposer_renewal_chain"] = [renewal]
    with pytest.raises(PX.ProductionStop, match="24 hours|renewal before expiry"):
        PX.validate_renewal_chain(expired, spec, identity, now=now + timedelta(hours=40))
    # live health/model/id mismatch stops
    class Reply:
        def __init__(self, payload):
            self.payload = payload
        def __enter__(self):
            return self
        def __exit__(self, *_args):
            return False
        def read(self):
            return json.dumps(self.payload).encode()
    calls = []
    def opener(url, timeout):
        calls.append((url, timeout))
        if url.endswith("/health"):
            return Reply({"status": "ok", "pid": 5678, "gpu_uuid": PROPOSER_UUID,
                          "lease_path": "/home/dowling/r1_locks/gpu0.lock"})
        return Reply({"data": [{"id": "gemma4_31b"}]})
    live = PX.validate_live_proposer(runtime, spec, identity, state, opener=opener)
    assert live["health"] == "ok" and all(timeout == 30.0 for _url, timeout in calls)
    def bad_opener(url, timeout):
        return Reply({"status": "ok", "pid": 1, "gpu_uuid": PROPOSER_UUID,
                      "lease_path": "/home/dowling/r1_locks/gpu0.lock"}) if url.endswith("/health") \
            else Reply({"data": [{"id": "gemma4_31b"}]})
    with pytest.raises(PX.ProductionStop, match="health identity"):
        PX.validate_live_proposer(runtime, spec, identity, state, opener=bad_opener)
    def bad_model(url, timeout):
        return Reply({"status": "ok", "pid": 5678, "gpu_uuid": PROPOSER_UUID,
                      "lease_path": "/home/dowling/r1_locks/gpu0.lock"}) if url.endswith("/health") \
            else Reply({"data": [{"id": "other"}]})
    with pytest.raises(PX.ProductionStop, match="model id"):
        PX.validate_live_proposer(runtime, spec, identity, state, opener=bad_model)


def test_production_pd3_no_read_deadline_transport_and_bounded_connect():
    class FakeSock:
        def __init__(self):
            self.timeouts = []
        def settimeout(self, value):
            self.timeouts.append(value)
    class FakeResponse:
        def read(self):
            # A reply delayed far beyond the old 10-minute smoke deadline.
            self.clock[0] += 700.0
            return json.dumps({"choices": [{"message": {"content": "ok"}}],
                               "usage": {"prompt_tokens": 1}}).encode()
    class FakeConnection:
        def __init__(self, clock, *args, **kwargs):
            self.sock = FakeSock()
            self.clock = clock
            self.closed = False
            self.requested = None
        def connect(self):
            return None
        def request(self, method, path, body=None, headers=None):
            self.requested = (method, path)
        def getresponse(self):
            response = FakeResponse()
            response.clock = self.clock
            return response
        def close(self):
            self.closed = True
    clock = [0.0]
    made = []
    def factory(host, port, scheme, timeout):
        conn = FakeConnection(clock, host, port, timeout=timeout)
        conn.timeout = timeout
        made.append(conn)
        return conn
    chat = PX.NoReadTimeoutChat("http://127.0.0.1:18080/v1", connection_factory=factory)
    content, usage = chat({"model": "x"})
    assert content == "ok" and usage["prompt_tokens"] == 1
    assert clock[0] == 700.0
    assert made[0].timeout == PX.DEFAULT_CONNECT_TIMEOUT_S
    assert made[0].sock.timeouts == [None]
    source = Path(PX.__file__).read_text(encoding="utf-8")
    assert "timeout=600" not in source and "NO_READ_DEADLINE_SENTINEL = None" in source
    class Failing:
        def connect(self):
            raise TimeoutError("connect timed out")
        def close(self):
            pass
    bad = PX.NoReadTimeoutChat("http://127.0.0.1:18080/v1",
                               connection_factory=lambda *a, **k: Failing())
    with pytest.raises(PX.TransportConnectError, match="bounded connect"):
        bad({"model": "x"})
    # bounded health probe keeps its timeout
    seen = []
    class Reply:
        def __enter__(self): return self
        def __exit__(self, *_args): return False
        def read(self): return b'{"status":"ok"}'
    def opener(url, timeout):
        seen.append(timeout)
        return Reply()
    PX._probe_live_proposer({"proposer": {"base_url": "http://127.0.0.1:18080/v1"}}, opener=opener)
    assert seen == [PX.DEFAULT_HEALTH_TIMEOUT_S, PX.DEFAULT_HEALTH_TIMEOUT_S]


def test_production_pd4_sibling_cgroup_scopes_probe_and_worker_env(tmp_path):
    world = _world(tmp_path)
    spec = world["spec"]
    slice_dir = tmp_path / "cgroup" / "app.slice"
    driver = slice_dir / "pbc-d3c-11111111111111111111111111111111.scope/driver"
    worker = slice_dir / "pbc-d3c-11111111111111111111111111111111.scope/workers"
    for scope in (driver, worker):
        scope.mkdir(parents=True)
        (scope / "cgroup.procs").write_text("", encoding="ascii")
        (scope / "cgroup.controllers").write_text("memory cpu\n", encoding="ascii")
        (scope / "memory.max").write_text(str(8 * 1024 * 1024 * 1024) if scope == worker else "max",
                                          encoding="ascii")
        (scope / "memory.swap.max").write_text("0", encoding="ascii")
    runtime = json.loads(json.dumps(world["runtime"]))
    runtime["driver_cgroup_scope"] = str(driver)
    runtime["worker_cgroup_parent"] = str(worker)
    record = PX.validate_cgroup_scopes(runtime, spec, live=True)
    assert record["delegated"] is True and record["memory_swap_max"] == "0"
    outside = dict(runtime, worker_cgroup_parent=str(slice_dir / "d3c-worker"))
    for node in N.NODES:
        runner = SimpleNamespace(ResourceLimits=lambda **kw: kw)
        limits = PX.build_resource_limits(spec, node, runtime, runner)
        assert Path(limits["cgroup_parent"]) == driver.parent / "workers"
        with pytest.raises(PX.ProductionStop, match="inside the job scope"):
            PX.build_resource_limits(spec, node, outside, runner)
    nested = dict(runtime)
    nested["driver_cgroup_scope"] = str(worker / "nested.scope")
    with pytest.raises(PX.ProductionStop, match="sibling"):
        PX.validate_cgroup_scopes(nested, spec, live=False)
    same = dict(runtime)
    same["driver_cgroup_scope"] = str(worker)
    with pytest.raises(PX.ProductionStop, match="same path"):
        PX.validate_cgroup_scopes(same, spec, live=False)
    probe = PX.run_fork_join_probe(driver, worker, executor=lambda d, w: {
        "pass": True, "joined": True, "child_pid": 42, "scope": w})
    assert probe["joined"] is True and probe["child_pid"] == 42
    with pytest.raises(PX.ProductionStop, match="fork/join probe"):
        PX.run_fork_join_probe(driver, worker, executor=lambda d, w: {
            "pass": True, "joined": False, "child_pid": 42})
    for node in N.NODES:
        env_name = PX.NODE_ENVIRONMENTS[node]
        assert PX._validate_env_record(env_name, runtime["environments"][env_name], node)["name"] == env_name
    bad = json.loads(json.dumps(runtime["environments"]["jax312"]))
    bad["xla_python_client_preallocate"] = True
    with pytest.raises(PX.ProductionStop, match="XLA_PYTHON_CLIENT_PREALLOCATE"):
        PX._validate_env_record("jax312", bad, "mlgym_breakout_minatar")


def test_production_pd5_route1_links_breakout_nodata_and_refusals(tmp_path):
    world = _world(tmp_path)
    spec = world["spec"]
    for node in N.NODES:
        record = PX.validate_node_tree(node, spec, world["runtime"])
        assert record["node"] == node
    # tampered data manifest stops
    cifar = world["nodes"]["mlab_cifar10"]
    manifest = cifar / "data" / "data_manifest.json"
    manifest.write_text('{"schema":"tampered"}\n', encoding="utf-8")
    with pytest.raises(PX.ProductionStop, match="dataset manifest differs"):
        PX.validate_node_tree("mlab_cifar10", spec, world["runtime"])
    # restore then extra top-level symlink stops
    manifest.write_text(json.dumps({"schema": "synthetic", "files": []}) + "\n", encoding="utf-8")
    extra = cifar / "extra_link"
    extra.symlink_to(tmp_path / "data-mlab_cifar10", target_is_directory=True)
    with pytest.raises(PX.ProductionStop, match="extra top-level symlink"):
        PX.validate_node_tree("mlab_cifar10", spec, world["runtime"])
    extra.unlink()
    # nested symlink stops
    nested = cifar / "model" / "nested_link"
    nested.symlink_to(cifar / "train.py")
    with pytest.raises(PX.ProductionStop, match="nested or extra symlink"):
        PX.validate_node_tree("mlab_cifar10", spec, world["runtime"])
    nested.unlink()
    # escaping data symlink stops
    outside = tmp_path / "other_data"
    outside.mkdir()
    (outside / "data_manifest.json").write_text(json.dumps({"schema": "tampered", "files": []}) + "\n",
                                               encoding="utf-8")
    (cifar / "data").unlink()
    (cifar / "data").symlink_to(outside, target_is_directory=True)
    with pytest.raises(PX.ProductionStop, match="dataset manifest differs"):
        PX.validate_node_tree("mlab_cifar10", spec, world["runtime"])
    # Breakout must not have a data directory
    breakout = world["nodes"]["mlgym_breakout_minatar"]
    (breakout / "data").mkdir()
    with pytest.raises(PX.ProductionStop, match="no-data simulator path"):
        PX.validate_node_tree("mlgym_breakout_minatar", spec, world["runtime"])


def test_production_pd6_per_arm_admission_call80_and_a5_oom(tmp_path):
    world = _world(tmp_path)
    spec = world["spec"]
    runtime = world["runtime"]
    a5 = PX.arm_memory_requirements(spec, runtime, "A5")
    assert a5["required_free_mib"] == 12518
    for arm in ("A0", "A2", "A3"):
        req = PX.arm_memory_requirements(spec, runtime, arm)
        assert req["required_free_mib"] == 3158 and req["sidecar_reserve_mib"] == 0
    deployment = SimpleNamespace(digest=spec.pins["a5_model"], version="A5/synthetic")
    card = _admission_record(spec)
    observation = _observation(spec, runtime, deployment.digest)
    record = PX.admit_production_arm("A5", spec, runtime, card=card, observation=observation,
                                     sidecar_present=True, deployment=deployment)
    assert record["verdict"] == "PASS" and record["placement"]["verdict"] == "PASS"
    tight = _admission_record(spec, memory_free_mib=12000)
    with pytest.raises(PX.ProductionStop, match="FAIL|free memory"):
        PX.admit_production_arm("A5", spec, runtime, card=tight, observation=observation,
                                sidecar_present=True, deployment=deployment)
    non = PX.admit_production_arm("A2", spec, runtime, card=card, observation=observation,
                                  sidecar_present=False)
    assert non["verdict"] == "PASS" and non["sidecar_present"] is False
    with pytest.raises(PX.ProductionStop, match="sidecar must be absent"):
        PX.admit_production_arm("A2", spec, runtime, card=card, observation=observation,
                                sidecar_present=True)
    assert PX.classify_resource_loss("A5", oom=True, timed_out=False,
                                     foreign_present=False, card_to_itself=True)["classification"] == "proposal_failure"
    assert PX.classify_resource_loss("A5", oom=True, timed_out=False,
                                     foreign_present=True, card_to_itself=False)["classification"] == "infrastructure_loss"
    assert PX.classify_resource_loss("A2", oom=True, timed_out=True,
                                     foreign_present=False, card_to_itself=False)["classification"] == "infrastructure_loss"
    assert PX.classify_resource_loss("A2", oom=False, timed_out=False,
                                     foreign_present=False, card_to_itself=True) is None
    # call-80 longest prompt peak above reserve stops
    bad = json.loads(json.dumps(runtime))
    bad["call80_prompt_measurement"]["peak_sidecar_mib"] = 9500
    with pytest.raises(PX.ProductionStop, match="call-80"):
        PX.validate_production_runtime_files(spec, bad)


def test_production_pd6_sidecar_faults_classification():
    deployment = SimpleNamespace(digest="a" * 64, version="A5/synthetic")
    fallback = SimpleNamespace(forecast=lambda _row: Forecast(
        probs=(1.0 / 12,) * 12, version="A1/synthetic", digest="1" * 64, latency_s=0.0))
    record = PX.exercise_production_sidecar_faults("mlgym_fmnist", deployment, fallback_prior=fallback)
    assert set(record) == {"normal", "malformed", "digest_mismatch", "disconnect"}
    assert record["digest_mismatch"]["classification"] == "protocol_stop"
    assert record["disconnect"]["classification"] == "infrastructure_loss"


def test_production_pd7_serial_audits_reuse_distinct_and_failure(tmp_path):
    world = _world(tmp_path)
    spec = world["spec"]
    runtime = world["runtime"]
    node = "mlab_cifar10"
    seed = 71001
    admission = PX._gate_a_admission(spec)
    # start equals final -> 10 audit runs and metadata reuse
    same_dir = tmp_path / "campaign-same"
    R.run_campaign(spec, "A2", node, seed, same_dir,
                   campaign=PX._gate_a_campaign(PX._gate_a_tree(tmp_path / "node-same"), node, seed,
                                                "a" * 64, "a" * 64),
                   worker_admission=admission, prechecked=True, code_state_hasher=PX._gate_a_hasher)
    calls = []
    row = PX.run_production_audit(spec, runtime, same_dir, tmp_path / "audit-same", node=node, seed=seed,
                                  runner=PX.default_gate_a_audit_runner(calls),
                                  code_state_hasher=PX._gate_a_hasher)
    assert sum(len(call["seeds"]) for call in calls) == 10
    assert (tmp_path / "audit-same" / "meta.json").is_file()
    assert row["start_metrics"] == row["final_metrics"]
    # distinct start/final -> 20 audit runs, unique run ids
    diff_dir = tmp_path / "campaign-diff"
    R.run_campaign(spec, "A2", node, seed, diff_dir,
                   campaign=PX._gate_a_campaign(PX._gate_a_tree(tmp_path / "node-diff"), node, seed,
                                                "a" * 64, "b" * 64),
                   worker_admission=admission, prechecked=True, code_state_hasher=PX._gate_a_hasher)
    calls2 = []
    row2 = PX.run_production_audit(spec, runtime, diff_dir, tmp_path / "audit-diff", node=node, seed=seed,
                                   runner=PX.default_gate_a_audit_runner(calls2),
                                   code_state_hasher=PX._gate_a_hasher)
    assert sum(len(call["seeds"]) for call in calls2) == 20
    assert row2["start_metrics"] != row2["final_metrics"]
    assert len({call["tree"] for call in calls2}) == 2
    # failed/nonfinite audit is a STOP and preserves the scene
    def bad_runner(_node, _tree, seeds):
        return [A.Run(seed=int(seed), metric=float("nan"), run_sha256="c" * 64, seconds=0.1)
                for seed in seeds]
    with pytest.raises(PX.ProductionStop, match="C6 audit STOP"):
        PX.run_production_audit(spec, runtime, diff_dir, tmp_path / "audit-bad", node=node, seed=seed,
                                runner=bad_runner, code_state_hasher=PX._gate_a_hasher)
    assert (tmp_path / "audit-bad" / "STOP.json").is_file()


def test_production_pd7_audit_co_tenancy_monitor_classifies_shared_resource_loss(tmp_path):
    world = _world(tmp_path)
    spec = world["spec"]
    class FakeOutcome:
        kind = "infrastructure_failure"
        reason = "timeout"
        value = 0.5
        def to_dict(self): return {"kind": self.kind, "reason": self.reason}
    class FakeResult:
        def __init__(self, run_dir, *, timed_out):
            self.run_dir = run_dir
            self.outcome = FakeOutcome()
            self.record = {"run_id": "audit-run", "process": {"timed_out": timed_out}}
    class FakeMonitor:
        def __init__(self, *, foreign=False, errors=None, foreign_sample=None):
            self.foreign_seen = foreign
            self.foreign_samples = ([foreign_sample] if foreign_sample is not None else
                                    ([{"sample": 2, "count": 1, "memory_mib": 890}] if foreign else []))
            self.errors = list(errors or [])
            self.samples = 0
        def sample(self): self.samples += 1
        def start(self): return None
        def stop(self): return None
        def record(self, run_id, start_s, end_s):
            return {"run_id": run_id, "start_s": start_s, "end_s": end_s,
                    "samples": self.samples, "foreign_seen": self.foreign_seen,
                    "foreign_samples": [dict(row) for row in self.foreign_samples],
                    "peak_foreign_count": 1 if self.foreign_samples else 0,
                    "peak_foreign_memory_mib": 890 if self.foreign_samples else 0,
                    "retry_count": 0, "errors": list(self.errors),
                    "card_to_itself": not self.foreign_seen,
                    "foreign_sample_times_s": []}
    class BaseRunner:
        def __init__(self, run_dir, *, timed_out=False, oom=False):
            self.run_dir = run_dir
            self.timed_out = timed_out
            if oom:
                (run_dir / "run.log").write_text(
                    "torch.cuda.OutOfMemoryError: out of memory\n", encoding="utf-8")
        def run(self, run_id, limits, **kwargs):
            return FakeResult(self.run_dir, timed_out=self.timed_out)
    run_counter = [0]

    def make_runner(monitor, *, timed_out=False, oom=False):
        run_counter[0] += 1
        run_dir = tmp_path / f"audit-run-{run_counter[0]}"
        run_dir.mkdir()
        records: list[dict] = []
        state = {"shared_resource_loss": False, "infrastructure_failure": False}
        runner = PX._MonitoredAuditRunner(
            BaseRunner(run_dir, timed_out=timed_out, oom=oom), spec=spec,
            runtime=world["runtime"], node="mlab_cifar10", arm="A2", seed=71001,
            audit_dir=tmp_path / "audit-out", audit_records=records, state=state,
            monitor_factory=lambda *args, **kwargs: monitor,
            campaign_state={"card_to_itself": True, "foreign_seen": False})
        return runner, records, state

    # Shared-card audit timeout/OOM is an infrastructure loss, not an evidence STOP.
    runner, records, state = make_runner(FakeMonitor(foreign=True), timed_out=True)
    with pytest.raises(PX.ProductionStop, match="shared-card audit resource loss"):
        runner.run("audit-run", limits=None, train_seed=1, split_seed=1)
    assert state["shared_resource_loss"] is True
    assert state["resource_classifications"][0]["classification"] == "infrastructure_loss"
    assert state["resource_classifications"][0]["phase"] == "audit"
    assert records[-1]["phase"] == "audit"
    assert records[-1]["start_observation"]["sample"] == 1
    assert records[-1]["end_observation"]["sample"] == 2
    assert records[-1]["end_observation"]["foreign_count"] == 1
    assert records[-1]["production_classification"]["reason"] == "shared_card_resource_loss"
    # A shared-card audit OOM is classified the same way.
    runner, records, state = make_runner(FakeMonitor(foreign=True), oom=True)
    with pytest.raises(PX.ProductionStop, match="shared-card audit resource loss"):
        runner.run("audit-run", limits=None, train_seed=1, split_seed=1)
    assert state["shared_resource_loss"] is True
    # Exclusive-card timeout/OOM is not converted to an infrastructure loss here.
    runner, records, state = make_runner(FakeMonitor(), timed_out=True)
    result = runner.run("audit-run", limits=None, train_seed=1, split_seed=1)
    assert result.outcome.kind == "infrastructure_failure"
    assert state["shared_resource_loss"] is False
    assert records[-1]["timed_out"] is True
    assert "production_classification" not in records[-1]
    # A successful shared audit keeps the observations and does not stop.
    runner, records, state = make_runner(FakeMonitor(foreign=True))
    result = runner.run("audit-run", limits=None, train_seed=1, split_seed=1)
    assert result is not None and state["shared_resource_loss"] is False
    assert records[-1]["end_observation"]["foreign_count"] == 1
    # Monitor errors STOP the audit line. A failed sample after retries is a
    # structured, recoverable monitor loss; other monitor errors stay hard STOPs.
    runner, records, state = make_runner(FakeMonitor(errors=["nvidia-smi failed"]))
    with pytest.raises(PX.ProductionStop, match="audit co-tenancy monitoring failed") as excinfo:
        runner.run("audit-run", limits=None, train_seed=1, split_seed=1)
    assert not isinstance(excinfo.value, PX.StructuredDriverLoss)
    assert records[-1]["errors"] == ["nvidia-smi failed"]
    failed_sample = FakeMonitor(errors=["nvidia-smi co-tenancy sample failed: timeout"])
    failed_sample.retry_count = 3
    runner, records, state = make_runner(failed_sample)
    with pytest.raises(PX.StructuredDriverLoss, match="audit co-tenancy monitoring failed") as excinfo:
        runner.run("audit-run", limits=None, train_seed=1, split_seed=1)
    assert excinfo.value.structured_loss_type == PX.MONITOR_LOSS_TYPE
    assert excinfo.value.structured_evidence["retry_count"] == 3


def test_production_shared_card_audit_loss_stops_as_recoverable_infrastructure_loss(tmp_path, monkeypatch):
    world = _world(tmp_path)
    launch = _full_launch(tmp_path, world)
    spec = launch["spec"]
    class FakeLease:
        def __init__(self, paths): self.paths, self.fds = list(paths), []
        def acquire(self): self.fds = [1]; return self
        def release(self): self.fds = []
    class FakeSidecar:
        pid = 4242
        def __init__(self, runtime, deployment, log_path=None): pass
        def start(self): return self
        def wait_healthy(self): return True
        def stop(self): return None
    class FakeMonitor:
        foreign_seen = True
        foreign_samples = [{"sample": 2, "count": 1, "memory_mib": 890}]
        errors = []
        samples = 0
        def sample(self): self.samples += 1
        def start(self): return None
        def stop(self): return None
        def record(self, run_id, start_s, end_s):
            return {"run_id": run_id, "samples": self.samples, "foreign_seen": True,
                    "foreign_samples": list(self.foreign_samples),
                    "peak_foreign_count": 1, "peak_foreign_memory_mib": 890,
                    "retry_count": 0, "errors": [], "card_to_itself": False,
                    "foreign_sample_times_s": []}
    class FakeResult:
        run_dir = None
        outcome = SimpleNamespace(kind="infrastructure_failure", reason="timeout", value=0.5)
        record = {"run_id": "audit-run", "process": {"timed_out": True}}
    class FakeBase:
        def run(self, run_id, limits, **kwargs):
            return FakeResult()
    def fake_default_audit_runner(spec_arg, runtime, node, audit_target, *, arm, seed,
                                  audit_records, state, monitor_factory=None, campaign_state=None,
                                  dispatch_gate=None):
        def runner(_node, _tree, _seeds):
            monitored = PX._MonitoredAuditRunner(
                FakeBase(), spec=spec_arg, runtime=runtime, node=node, arm=arm, seed=seed,
                audit_dir=audit_target, audit_records=audit_records, state=state,
                monitor_factory=lambda *a, **k: FakeMonitor(),
                campaign_state=campaign_state, dispatch_gate=dispatch_gate)
            monitored.run("audit-run", limits=None)
            return []
        return runner
    monkeypatch.setattr(PX, "_default_audit_runner", fake_default_audit_runner)
    def campaign_factory(arm, node, seed):
        def run(*, runs_root, record_gate):
            inner = PX._gate_a_campaign(world["nodes"][node], node, seed, "a" * 64, "a" * 64)
            inner(runs_root=runs_root, record_gate=record_gate)
            _populate_complete_sharing(
                campaign_factory, arm=arm, node=node, seed=seed, runs_root=runs_root)
            return runs_root
        return run
    campaign_factory.code_state_hasher = PX._gate_a_hasher
    campaign_factory.forecast_intervals = []
    campaign_factory.worker_intervals = []
    campaign_factory.proposer_intervals = []
    campaign_factory.co_tenancy_records = []
    campaign_factory.campaign_flags = {}
    campaign_factory.shared_resource_loss_state = {
        "shared_resource_loss": False, "infrastructure_failure": False,
        "sidecar_peak_memory_mib": 0, "resource_classifications": []}
    with pytest.raises(PX.ProductionStop):
        PX.run_production(
            launch["note_path"], launch["note_sha256"], launch["launch_path"],
            launch["runtime_path"], launch["out"], binding_path=launch["binding_path"],
            binding_sha256=launch["binding_sha256"], campaign_factory=campaign_factory,
            admission_factory=lambda *args: (PX._gate_a_admission(args[1]), {"verdict": "PASS"}),
            sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep), lease_factory=FakeLease,
            fault_exerciser=lambda dep: {"synthetic": True})
    stop = json.loads((launch["out"] / "STOP.json").read_text(encoding="utf-8"))
    assert stop["loss_type"] == "shared_card_resource_loss"
    assert stop["failed_unit"]["campaign_id"] == "d3c:A0:mlab_cifar10__s71001"
    assert stop["campaigns_done"] == []
    assert stop["audit_co_tenancy"] and stop["audit_co_tenancy"][0]["phase"] == "audit"
    assert stop["audit_co_tenancy"][0]["production_classification"]["classification"] == \
        "infrastructure_loss"
    assert stop["resource_classifications"][0]["phase"] == "audit"
    assert stop["recovery_plan"]["eligible"] is False


def test_production_r6_audit_sharing_carries_flag_and_prior_sighting_loss(tmp_path, monkeypatch):
    class FakeLease:
        def __init__(self, paths): self.paths, self.fds = list(paths), []
        def acquire(self): self.fds = [1]; return self
        def release(self): self.fds = []
    class FakeSidecar:
        pid = 4242
        def __init__(self, runtime, deployment, log_path=None): pass
        def start(self): return self
        def wait_healthy(self): return True
        def stop(self): return None

    def run_scenario(name, *, sighting=(), timeouts=(), ooms=()):
        world = _world(tmp_path / name, attempt=f"attempt-{name}")
        launch = _full_launch(tmp_path / name, world)
        spec = launch["spec"]
        calls = _install_fake_audit_monitor(
            monkeypatch, sighting_calls=sighting, timeout_calls=timeouts, oom_calls=ooms)
        target = ("A0", "mlab_cifar10", 71001)

        def factory(arm, node, seed):
            def run(*, runs_root, record_gate):
                inner = PX._gate_a_campaign(world["nodes"][node], node, seed, "a" * 64, "b" * 64)
                inner(runs_root=runs_root, record_gate=record_gate)
                _populate_complete_sharing(
                    factory, arm=arm, node=node, seed=seed, runs_root=runs_root)
                return runs_root
            return run
        factory.code_state_hasher = PX._gate_a_hasher
        factory.forecast_intervals = []
        factory.worker_intervals = []
        factory.proposer_intervals = []
        factory.co_tenancy_records = []
        factory.campaign_flags = {}
        factory.shared_resource_loss_state = {
            "shared_resource_loss": False, "infrastructure_failure": False,
            "sidecar_peak_memory_mib": 0, "resource_classifications": []}

        def admission(arm, spec_arg, runtime, deployment, sidecar, probe, lease, sidecar_started):
            if arm == "A2":
                raise PX.ProductionStop("fixture refusal before A2")
            return PX._gate_a_admission(spec_arg), {"verdict": "PASS", "arm": arm}

        with pytest.raises(PX.ProductionStop):
            PX.run_production(
                launch["note_path"], launch["note_sha256"], launch["launch_path"],
                launch["runtime_path"], launch["out"], binding_path=launch["binding_path"],
                binding_sha256=launch["binding_sha256"], campaign_factory=factory,
                admission_factory=admission, sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep),
                lease_factory=FakeLease, fault_exerciser=lambda dep: {"synthetic": True})
        stop = json.loads((launch["out"] / "STOP.json").read_text(encoding="utf-8"))
        inputs = json.loads((launch["out"] / "analysis-inputs.json").read_text(encoding="utf-8"))
        assert stop["analysis_inputs"] == inputs
        assert stop["audit_monitoring"] is True
        return stop, inputs

    # Case 1: exclusive search and audits.
    stop, inputs = run_scenario("r6-exclusive")
    assert stop["loss_type"] is None and stop["failed_unit"] is None
    assert len(stop["audit_co_tenancy"]) == 20
    assert inputs["campaigns"][0]["card_to_itself"] is True
    assert "card_to_itself_reason" not in inputs["campaigns"][0]
    assert stop["resource_classifications"] == []

    # Case 2: A0 ran alone during search; audit 1 saw a foreign process and
    # every audit completed. The campaign must be exported shared, not exclusive.
    stop, inputs = run_scenario("r6-audit-sighting", sighting=(0,))
    assert stop["loss_type"] is None and stop["failed_unit"] is None
    assert inputs["campaigns"][0]["card_to_itself"] is False
    assert "card_to_itself_reason" not in inputs["campaigns"][0]
    assert len(stop["audit_co_tenancy"]) == 20
    assert stop["audit_co_tenancy"][0]["foreign_seen"] is True
    assert stop["audit_co_tenancy"][0]["card_to_itself"] is False
    assert all(row["card_to_itself"] is False for row in stop["audit_co_tenancy"])
    assert stop["resource_classifications"] == []

    # Case 3: an exclusive-card audit timeout stays an evidence STOP.
    stop, inputs = run_scenario("r6-exclusive-timeout", timeouts=(1,))
    assert stop["loss_type"] is None and stop["campaigns_done"] == []
    assert len(stop["audit_co_tenancy"]) == 2
    assert stop["resource_classifications"] == []

    # Case 4: timeout during the shared audit is shared-card infrastructure loss.
    stop, _ = run_scenario("r6-shared-timeout", sighting=(0,), timeouts=(0,))
    assert stop["loss_type"] == "shared_card_resource_loss"
    assert stop["campaigns_done"] == []
    assert stop["failed_unit"]["card_to_itself"] is False
    assert len(stop["audit_co_tenancy"]) == 1
    assert stop["resource_classifications"][0]["phase"] == "audit"
    assert stop["resource_classifications"][0]["classification"] == "infrastructure_loss"

    # Case 5: an earlier shared sighting carries into the next audit timeout,
    # even when the foreign process has left before that audit.
    stop, _ = run_scenario("r6-carry-timeout", sighting=(0,), timeouts=(1,))
    assert stop["loss_type"] == "shared_card_resource_loss"
    assert stop["campaigns_done"] == []
    assert stop["failed_unit"]["card_to_itself"] is False
    assert len(stop["audit_co_tenancy"]) == 2
    classification = stop["resource_classifications"][0]
    assert classification["phase"] == "audit"
    assert classification["classification"] == "infrastructure_loss"
    assert classification["prior_shared"] is True

    # OOM after an earlier audit sighting follows the same shared-card rule.
    stop, _ = run_scenario("r6-carry-oom", sighting=(0,), ooms=(1,))
    assert stop["loss_type"] == "shared_card_resource_loss"
    assert stop["campaigns_done"] == []
    assert stop["resource_classifications"][0]["oom"] is True
    assert stop["resource_classifications"][0]["classification"] == "infrastructure_loss"


def test_production_r6_worker_sighting_carried_into_audit_timeout(tmp_path):
    world = _world(tmp_path)
    spec = world["spec"]
    class FakeMonitor:
        foreign_seen = False
        foreign_samples = []
        errors = []
        samples = 0
        def sample(self): self.samples += 1
        def start(self): return None
        def stop(self): return None
        def record(self, run_id, start_s, end_s):
            return {"run_id": run_id, "samples": self.samples,
                    "foreign_seen": False, "foreign_samples": [],
                    "peak_foreign_count": 0, "peak_foreign_memory_mib": 0,
                    "retry_count": 0, "errors": [], "card_to_itself": True,
                    "foreign_sample_times_s": []}
    class FakeBase:
        def run(self, run_id, limits, **kwargs):
            return SimpleNamespace(
                run_dir=None,
                outcome=SimpleNamespace(kind="infrastructure_failure", reason="timeout", value=0.5),
                record={"process": {"timed_out": True}})
    records, state = [], {"shared_resource_loss": False, "infrastructure_failure": False}
    campaign_state = {"card_to_itself": False, "foreign_seen": True, "runs_seen": 20}
    runner = PX._MonitoredAuditRunner(
        FakeBase(), spec=spec, runtime=world["runtime"], node="mlab_cifar10", arm="A0",
        seed=71001, audit_dir=tmp_path / "audit", audit_records=records, state=state,
        monitor_factory=lambda *a, **k: FakeMonitor(), campaign_state=campaign_state)
    with pytest.raises(PX.ProductionStop, match="shared-card audit resource loss"):
        runner.run("audit-0", limits=None, train_seed=71001, split_seed=71001)
    assert state["shared_resource_loss"] is True
    assert state["resource_classifications"][0]["prior_shared"] is True
    assert records[-1]["card_to_itself"] is False
    assert campaign_state["card_to_itself"] is False


def test_production_r6_audit_tenancy_validation_rejects_missing_and_contradictory_records(tmp_path):
    world = _world(tmp_path)
    spec = world["spec"]
    class FakeMonitor:
        def __init__(self, foreign=False):
            self.foreign_seen = foreign
            self.foreign_samples = ([{"sample": 2, "count": 1, "memory_mib": 512}]
                                    if foreign else [])
            self.errors = []
            self.samples = 0
        def sample(self): self.samples += 1
        def start(self): return None
        def stop(self): return None
        def record(self, run_id, start_s, end_s):
            return {"run_id": run_id, "samples": self.samples,
                    "foreign_seen": self.foreign_seen,
                    "foreign_samples": [dict(row) for row in self.foreign_samples],
                    "peak_foreign_count": 1 if self.foreign_seen else 0,
                    "peak_foreign_memory_mib": 512 if self.foreign_seen else 0,
                    "retry_count": 0, "errors": [], "card_to_itself": not self.foreign_seen,
                    "foreign_sample_times_s": []}
    class FakeBase:
        def run(self, run_id, limits, **kwargs):
            return SimpleNamespace(
                run_dir=None, outcome=SimpleNamespace(kind="ok", reason="ok", value=0.5),
                record={"process": {"timed_out": False}})
    def build(campaign, total):
        records, state = [], {"shared_resource_loss": False, "infrastructure_failure": False}
        campaign_state = {"card_to_itself": True, "foreign_seen": False, "runs_seen": 20}
        runner = PX._MonitoredAuditRunner(
            FakeBase(), spec=spec, runtime=world["runtime"], node="mlab_cifar10", arm="A0",
            seed=71001, audit_dir=tmp_path / "audit", audit_records=records, state=state,
            monitor_factory=lambda *a, **k: FakeMonitor(), campaign_state=campaign_state)
        for index in range(total):
            runner.run(f"audit-{index}", limits=None,
                       train_seed=N.audit_seed(71001, index % 10), split_seed=0)
        return records
    distinct = {"arm": "A0", "start_config_hash": "a" * 64, "final_config_hash": "b" * 64}
    reused = {"arm": "A0", "start_config_hash": "a" * 64, "final_config_hash": "a" * 64}
    records = build(distinct, 20)
    result = PX.validate_audit_co_tenancy(records, distinct, spec, "mlab_cifar10", 71001)
    assert result["physical_runs"] == 20 and result["reused"] is False
    with pytest.raises(PX.ProductionStop, match="physical runs"):
        PX.validate_audit_co_tenancy(records[:-1], distinct, spec, "mlab_cifar10", 71001)
    duplicate = [dict(records[0]), dict(records[0])] + [dict(row) for row in records[2:]]
    with pytest.raises(PX.ProductionStop, match="duplicated"):
        PX.validate_audit_co_tenancy(duplicate, distinct, spec, "mlab_cifar10", 71001)
    contradictory = [dict(row) for row in records]
    contradictory[0] = dict(contradictory[0], foreign_samples=[{"sample": 2, "count": 1,
                                                               "memory_mib": 512}])
    with pytest.raises(PX.ProductionStop, match="conflicts with raw samples"):
        PX.validate_audit_co_tenancy(contradictory, distinct, spec, "mlab_cifar10", 71001)
    reset = [dict(row) for row in records]
    reset[0] = dict(reset[0], card_to_itself=False, campaign_card_to_itself=False,
                    foreign_seen=True,
                    foreign_samples=[{"sample": 2, "count": 1, "memory_mib": 512}],
                    run_card_to_itself=False,
                    end_observation={"sample": 2, "foreign_count": 1})
    with pytest.raises(PX.ProductionStop, match="flag reset"):
        PX.validate_audit_co_tenancy(reset, distinct, spec, "mlab_cifar10", 71001)
    reused_records = build(reused, 10)
    result = PX.validate_audit_co_tenancy(reused_records, reused, spec, "mlab_cifar10", 71001)
    assert result["physical_runs"] == 10 and result["reused"] is True
    with pytest.raises(PX.ProductionStop, match="physical runs"):
        PX.validate_audit_co_tenancy(build(reused, 20), reused, spec, "mlab_cifar10", 71001)


def test_production_recovery_preserves_shared_audit_flag_and_records(tmp_path, monkeypatch):
    class FakeLease:
        def __init__(self, paths): self.paths, self.fds = list(paths), []
        def acquire(self): self.fds = [1]; return self
        def release(self): self.fds = []
    class FakeSidecar:
        pid = 4242
        def __init__(self, runtime, deployment, log_path=None): pass
        def start(self): return self
        def wait_healthy(self): return True
        def stop(self): return None
    class ManagerTransportStop(Exception):
        pass
    world = _world(tmp_path / "origin", attempt="attempt-01")
    launch1 = _full_launch(tmp_path / "origin-files", world)
    spec1 = launch1["spec"]
    out1 = launch1["out"]
    expected_units = PX.roster_units(spec1)
    expected_campaigns = [R.campaign_id(spec1, arm, node, seed)
                          for arm, node, seed in expected_units]
    _install_fake_audit_monitor(monkeypatch, sighting_calls=(0,))
    synthetic_nodes = {node: PX._gate_a_tree(tmp_path / "synth-nodes" / node, f"{node}-start")
                       for node in N.NODES}
    def factory(arm, node, seed):
        cid = R.campaign_id(spec1, arm, node, seed)
        if cid == expected_campaigns[1]:
            def failing(*, runs_root, record_gate):
                raise ManagerTransportStop("manager transport failed before dispatch")
            return failing
        def run(*, runs_root, record_gate):
            inner = PX._gate_a_campaign(synthetic_nodes[node], node, seed, "a" * 64, "b" * 64)
            inner(runs_root=runs_root, record_gate=record_gate)
            _populate_complete_sharing(
                factory, arm=arm, node=node, seed=seed, runs_root=runs_root)
            return runs_root
        return run
    factory.code_state_hasher = PX._gate_a_hasher
    factory.forecast_intervals = []
    factory.worker_intervals = []
    factory.proposer_intervals = []
    factory.co_tenancy_records = []
    factory.campaign_flags = {}
    factory.shared_resource_loss_state = {
        "shared_resource_loss": False, "infrastructure_failure": False,
        "sidecar_peak_memory_mib": 0, "resource_classifications": []}
    with pytest.raises(PX.ProductionStop):
        PX.run_production(
            launch1["note_path"], launch1["note_sha256"], launch1["launch_path"],
            launch1["runtime_path"], out1, binding_path=launch1["binding_path"],
            binding_sha256=launch1["binding_sha256"], campaign_factory=factory,
            admission_factory=lambda *args: (PX._gate_a_admission(args[1]), {"verdict": "PASS"}),
            sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep), lease_factory=FakeLease,
            fault_exerciser=lambda dep: {"synthetic": True})
    stop1 = json.loads((out1 / "STOP.json").read_text(encoding="utf-8"))
    assert stop1["campaigns_done"] == expected_campaigns[:1]
    assert stop1["analysis_inputs"]["campaigns"][0]["card_to_itself"] is False
    assert len(stop1["audit_co_tenancy"]) == 20
    prior_receipt = {
        "schema": PX.PRIOR_ATTEMPTS_SCHEMA, "current_attempt": 2,
        "attempts": [{
            "attempt": 1, "launch_id": spec1.launch_id, "root": str(out1.resolve()),
            "paper_commit": world["paper_commit"], "seal_sha256": _sha_file(out1 / "SHA256SUMS"),
            "worker_host": spec1.worker["host"], "worker_gpu_uuid": spec1.worker["gpu_uuid"],
            "gpu_model": GPU_MODEL}]}
    tampered = tmp_path / "tampered-monitoring"
    shutil.copytree(out1, tampered)
    tampered_stop = json.loads((tampered / "STOP.json").read_text(encoding="utf-8"))
    tampered_stop.pop("audit_monitoring", None)
    for entry in tampered_stop.get("campaign_provenance", []):
        entry["root"] = str(tampered.resolve())
    (tampered / "STOP.json").write_text(
        json.dumps(tampered_stop, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    T.seal(tampered)
    tampered_receipt = {
        "schema": PX.PRIOR_ATTEMPTS_SCHEMA, "current_attempt": 2,
        "attempts": [{
            "attempt": 1, "launch_id": spec1.launch_id, "root": str(tampered.resolve()),
            "paper_commit": world["paper_commit"],
            "seal_sha256": _sha_file(tampered / "SHA256SUMS"),
            "worker_host": spec1.worker["host"],
            "worker_gpu_uuid": spec1.worker["gpu_uuid"], "gpu_model": GPU_MODEL}]}
    tampered_world = dict(world)
    tampered_world["out"] = tmp_path / "tampered-current" / "attempt-02"
    tampered_launch = _full_launch(
        tmp_path / "tampered-files", tampered_world, attempt_override=2,
        prior_attempts_payload=tampered_receipt)
    with pytest.raises(PX.ProductionStop, match="audit_monitoring|audit-monitored"):
        PX._validate_prior_attempts_data(
            tampered_launch["binding"], tampered_launch["spec"], tampered_launch["out"])
    world2 = dict(world)
    world2["out"] = tmp_path / "recovery" / "attempt-02"
    launch2 = _full_launch(tmp_path / "recovery-files", world2, attempt_override=2,
                           prior_attempts_payload=prior_receipt)
    spec2 = launch2["spec"]
    out2 = launch2["out"]
    calls = []
    def recovery_factory(arm, node, seed):
        calls.append(R.campaign_id(spec2, arm, node, seed))
        def run(*, runs_root, record_gate):
            raise AssertionError("no campaign may run after the admission refusal")
        return run
    recovery_factory.code_state_hasher = PX._gate_a_hasher
    recovery_factory.forecast_intervals = []
    recovery_factory.worker_intervals = []
    recovery_factory.proposer_intervals = []
    recovery_factory.co_tenancy_records = []
    recovery_factory.campaign_flags = {}
    recovery_factory.shared_resource_loss_state = {
        "shared_resource_loss": False, "infrastructure_failure": False,
        "sidecar_peak_memory_mib": 0, "resource_classifications": []}
    def admission(arm, spec_arg, runtime, deployment, sidecar, probe, lease, sidecar_started):
        if arm == "A2":
            raise PX.ProductionStop("fixture refusal before A2")
        return PX._gate_a_admission(spec_arg), {"verdict": "PASS", "arm": arm}
    with pytest.raises(PX.ProductionStop) as excinfo:
        PX.run_production(
            launch2["note_path"], launch2["note_sha256"], launch2["launch_path"],
            launch2["runtime_path"], out2, binding_path=launch2["binding_path"],
            binding_sha256=launch2["binding_sha256"], campaign_factory=recovery_factory,
            admission_factory=admission, sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep),
            lease_factory=FakeLease, fault_exerciser=lambda dep: {"synthetic": True})
    assert (out2 / "STOP.json").is_file(), str(excinfo.value)
    stop2 = json.loads((out2 / "STOP.json").read_text(encoding="utf-8"))
    assert stop2["recovery"]["reused_campaign_ids"] == expected_campaigns[:1]
    assert stop2["recovery"]["new_campaign_ids"] == []
    assert stop2["analysis_inputs"]["campaigns"][0]["card_to_itself"] is False
    assert stop2["analysis_inputs"]["counts"] == {
        "total": 1, "card_to_itself_false": 1, "card_to_itself_true": 0}
    assert len(stop2["audit_co_tenancy"]) == 20
    assert all(row["card_to_itself"] is False for row in stop2["audit_co_tenancy"])
    assert stop2["partial_co_tenancy"] == []
    assert len(stop2["co_tenancy"]) == len(stop2["admissions"][0]["co_tenancy"]) > 0
    assert calls == []


def test_production_pd8_static_walk_paths_argv_and_batch_dependencies(tmp_path):
    world = _world(tmp_path)
    runtime = world["runtime"]
    spec = world["spec"]
    walk = PX.walk_production_paths(runtime, spec=spec)
    assert walk["batch_dependencies"] == []
    assert walk["argv_roles"] == ["heartbeat", "sidecar", "watchdog", "wrapper"]
    # missing bound path stops
    missing = json.loads(json.dumps(runtime))
    missing["nodes"]["mlab_cifar10"]["node_spec_path"] = str(tmp_path / "does-not-exist.json")
    with pytest.raises(PX.ProductionStop, match="absent"):
        PX.walk_production_paths(missing, spec=spec)
    # wrong argv pin stops
    wrong = json.loads(json.dumps(runtime))
    first_arg = next(iter(wrong["argv_file_pins"]))
    wrong["argv_file_pins"][first_arg] = "0" * 64
    with pytest.raises(PX.ProductionStop, match="differs from its sha256|argv file pin differs"):
        PX.walk_production_paths(wrong, spec=spec)
    # unpinned argv path stops
    unpinned = json.loads(json.dumps(runtime))
    unpinned["pinned_argv"]["wrapper"].append("/opt/unpinned/tool.bin")
    unpinned["argv_argument_kinds"]["wrapper"].append("file")
    with pytest.raises(PX.ProductionStop, match="not pinned"):
        PX.walk_production_paths(unpinned, spec=spec)
    undeclared = json.loads(json.dumps(runtime))
    undeclared["pinned_argv"]["wrapper"].append("/opt/unpinned/tool.bin")
    with pytest.raises(PX.ProductionStop, match="align one-to-one"):
        PX.walk_production_paths(undeclared, spec=spec)
    # unpinned r1/batch dependency stops; pinned one passes
    batch = json.loads(json.dumps(runtime))
    batch["batch_dependencies"] = ["r1/batch/unlisted.py"]
    with pytest.raises(PX.ProductionStop, match="r1/batch dependency"):
        PX.walk_production_paths(batch, spec=spec)
    pinned = json.loads(json.dumps(runtime))
    pinned["batch_dependencies"] = ["r1/c3/d3c_production.py"]
    assert PX.walk_production_paths(pinned, spec=spec)["batch_dependencies"] == ["r1/c3/d3c_production.py"]


def test_production_pd9_recovery_affected_unit_only_and_completed_immutable():
    base = dict(confirmed_terminal_state=True, charges_reconciled=True, leases_reconciled=True,
                inputs_unchanged=True, fresh_path=True, same_hardware_class=True)
    for loss_type in ("lost_verification_run", "manager_transport_loss",
                      "shared_card_resource_loss", "confirmed_lost_connection",
                      "card_share_timeout_or_oom", "monitor_lost"):
        plan = PX.plan_recovery(loss_type, **base, completed_campaigns=("d3c:A0:mlab_cifar10__s71001",),
                                affected_unit="d3c:A2:mlab_cifar10__s71001")
        assert plan["action"] == "recover_affected_unit" and plan["eligible"] is True
        assert plan["recovery_unit"] == "interrupted_campaign_and_audits"
        assert plan["include_audits"] is True
        assert plan["rerun_completed_campaigns"] is False
        assert plan["completed_campaigns_immutable"] is True
        assert plan["automatic"] is False
        assert "affected_work_only" not in plan and "automatic_retry" not in plan
    # a plan that touches a completed campaign STOPs
    stopped = PX.plan_recovery("lost_verification_run", **base,
                               completed_campaigns=("d3c:A0:mlab_cifar10__s71001",),
                               rerun_campaigns=["d3c:A0:mlab_cifar10__s71001"],
                               affected_unit="d3c:A2:mlab_cifar10__s71001")
    assert stopped["action"] == "STOP" and stopped["eligible"] is False
    assert "completed campaign" in stopped["reason"]
    # affected unit itself completed with no rerun list still STOPs
    already_done = PX.plan_recovery("lost_verification_run", **base,
                                    completed_campaigns=("d3c:A2:mlab_cifar10__s71001",),
                                    affected_unit="d3c:A2:mlab_cifar10__s71001")
    assert already_done["action"] == "STOP" and "completed campaign" in already_done["reason"]
    # missing affected unit STOPs rather than guessing
    assert PX.plan_recovery("lost_verification_run", **base)["action"] == "STOP"
    # rerunning another non-affected campaign also STOPs
    extra = PX.plan_recovery("lost_verification_run", **base,
                             rerun_campaigns=["d3c:A3:mlab_cifar10__s71001"],
                             affected_unit="d3c:A2:mlab_cifar10__s71001")
    assert extra["action"] == "STOP" and "affected lost unit" in extra["reason"]
    second = PX.plan_recovery("shared_card_resource_loss", **base, prior_losses_same_unit=1)
    assert second["action"] == "STOP"
    for loss in ("operator_error", "refusal", "ambiguous_acknowledgement",
                 "unknown_job_state", "conflicting_receipt", "nonfinite_or_failed_audit",
                 "signed_stop"):
        assert PX.plan_recovery(loss, **base)["action"] == "STOP"
    for key in ("confirmed_terminal_state", "charges_reconciled", "leases_reconciled",
                "inputs_unchanged", "fresh_path", "same_hardware_class"):
        args = dict(base)
        args[key] = False
        assert PX.plan_recovery("lost_verification_run", **args)["action"] == "STOP"
    runtime = {}
    absent = PX.production_loss_plan("manager_transport_loss", runtime)
    assert absent["action"] == "STOP" and absent["eligible"] is False
    explicit = PX.production_loss_plan("manager_transport_loss", runtime, recovery_context=base,
                                       affected_unit="d3c:A2:mlab_cifar10__s71001")
    assert explicit["action"] == "recover_affected_unit"
    assert PX.production_loss_plan("manager_transport_loss", runtime,
                                   recovery_context=base)["action"] == "STOP"
    only_charges = dict(base); only_charges["charges_reconciled"] = False
    assert PX.production_loss_plan("manager_transport_loss", runtime,
                                   recovery_context=only_charges)["action"] == "STOP"
    assert PX.production_loss_plan("manager_transport_loss", runtime, recovery_context=base,
                                   prior_losses_same_unit=1)["action"] == "STOP"
    # retired recovery_policy flag is refused
    with pytest.raises(PX.ProductionStop, match="recovery_policy options are retired"):
        PX.production_loss_plan("manager_transport_loss",
                                {"recovery_policy": {"affected_work_only": True}},
                                recovery_context=base)

def test_production_pd9_harness_campaign_binds_retry_and_per_call_provider(tmp_path):
    world = _world(tmp_path)
    spec = world["spec"]
    node = "mlgym_fmnist"
    calls = []
    class FakeHarness:
        def run_v2_diff_campaign(self, node_spec, node_dir, runs_root, manager, limits, budget, **kwargs):
            calls.append({"node": node_spec, "node_dir": node_dir, "budget": budget, **kwargs})
            return []
    node_spec = SimpleNamespace(raw_sha256=spec.node_spec_sha256[node])
    adapter = PX.ProductionHarnessCampaign(
        harness=FakeHarness(), launch=spec, node_spec=node_spec,
        node_dir=world["nodes"][node], manager="manager", limits="limits",
        controllers={"A2": "controller"}, keep_rules={"A2": "keep"},
        unisolated_reason="synthetic", interpreter="/env/torch312/bin/python",
        max_infra_reruns=0, data_manifest_sha256=world["runtime"]["nodes"][node]["dataset_manifest_sha256"])
    callback = adapter.campaign("A2", node, 71013)
    callback(runs_root=tmp_path / "runs", record_gate=lambda _record: None)
    call = calls[-1]
    assert call["max_infra_reruns"] == 0
    assert call["worker_run_cap"] == 20 and call["llm_call_cap"] == 80
    assert call["data_manifest_sha256"] == world["runtime"]["nodes"][node]["dataset_manifest_sha256"]
    assert call["train_seed"] == 71013 and call["split_seed"] == 71013
    provider = call["verify_seed_provider"]
    for call_index in (20, 21, 79, 80):
        assert provider(71013, call_index) == [N.verify_seed(71013, call_index, 0),
                                               N.verify_seed(71013, call_index, 1)]
    a0 = adapter.campaign("A0", node, 71013)
    a0(runs_root=tmp_path / "runs0", record_gate=lambda _record: None)
    assert calls[-1]["execute_duplicates"] is True and "verify_seed_provider" not in calls[-1]


def test_production_pd10_gate_a_stub_rehearsal_three_nodes_four_arms_with_audits(tmp_path):
    world = _world(tmp_path)
    spec = world["spec"]
    out = tmp_path / "gate-a-out"
    report = PX.run_gate_a_stub_rehearsal(out, spec=spec, runtime=world["runtime"])
    assert report["verdict"] == "PASS" and report["stage"] == PX.STAGE
    assert len(report["campaigns"]) == 12 and len(report["audits"]) == 12
    assert report["shared_start_identity"] is True
    for node in N.NODES:
        for arm in spec.arms:
            assert report["audit_call_counts"][f"{arm}/{node}"] == (10 if arm == "A0" else 20)
        assert set(report["boundary_calls"][node]) == {"20", "21", "79", "80"}
    assert (out / "gate-a-stub-rehearsal.json").is_file()
    assert (out / "SHA256SUMS").is_file()


def test_production_pd10_release_guard_heartbeat_and_release_contract():
    posted = []
    class Reply:
        def __init__(self, payload): self.payload = payload
        def __enter__(self): return self
        def __exit__(self, *_args): return False
        def read(self): return json.dumps(self.payload).encode()
    def opener(request, timeout):
        body = json.loads(request.data.decode())
        headers = {key.lower(): value for key, value in request.headers.items()}
        posted.append((request.full_url, headers.get("x-d3c-release-token"), body, timeout))
        if request.full_url.endswith("/heartbeat"):
            return Reply({"status": "ok", "heartbeat": {"armed": True, "count": 1}})
        return Reply({"status": "RELEASED", "trigger": "http_release"})
    guard = PX.ReleaseGuard("http://127.0.0.1:18090", "secret-token", opener=opener)
    assert guard.heartbeat(100, 101)["heartbeat"]["armed"] is True
    assert guard.release("driver exit")["status"] == "RELEASED"
    assert [row[0].rsplit("/", 1)[-1] for row in posted] == ["heartbeat", "release"]
    assert all(row[1] == "secret-token" for row in posted)
    def not_armed(request, timeout):
        return Reply({"status": "ok", "heartbeat": {"armed": False, "count": 0}})
    bad = PX.ReleaseGuard("http://127.0.0.1:18090", "secret-token", opener=not_armed)
    with pytest.raises(PX.ProductionStop, match="armed=true"):
        bad.heartbeat(100, 101)
    def failed_release(request, timeout):
        return Reply({"status": "FAILED", "trigger": "http_release"})
    failed = PX.ReleaseGuard("http://127.0.0.1:18090", "secret-token", opener=failed_release)
    with pytest.raises(PX.ProductionStop, match="RELEASED"):
        failed.release("x")


def test_production_full_binding_validation_and_fail_closed_mutations(tmp_path):
    world = _world(tmp_path)
    launch = _full_launch(tmp_path, world)
    context = PX.validate_production_launch(
        launch["note"], launch["binding"], launch["spec"], launch["runtime"],
        launch_spec_sha256=launch["launch_sha256"], runtime_sha256=launch["runtime_sha256"],
        binding_sha256=launch["binding_sha256"])
    assert context["chain_state"]["chain_depth"] == 1
    assert context["static_walk"]["batch_dependencies"] == []
    assert set(context["launch_fixtures"]) == set(N.NODES)
    # final fixture protected read fails
    fixture_path = Path(launch["binding"]["final_fixture_receipt_path"])
    fixture = json.loads(fixture_path.read_text())
    fixture["protected_partition_reads"] = 1
    fixture_path.write_text(json.dumps(fixture, indent=1, sort_keys=True) + "\n")
    binding_payload = json.loads(json.dumps(launch["binding"]))
    binding_payload["final_fixture_receipt_sha256"] = _sha_file(fixture_path)
    with pytest.raises(PX.ProductionStop, match="protected|final fixture"):
        PX.validate_production_launch(
            launch["note"], binding_payload, launch["spec"], launch["runtime"],
            launch_spec_sha256=launch["launch_sha256"], runtime_sha256=launch["runtime_sha256"],
            binding_sha256=launch["binding_sha256"])
    # matched suite with new FAILED id fails
    fixture_path.write_text(json.dumps({**fixture, "protected_partition_reads": 0},
                                      indent=1, sort_keys=True) + "\n")
    binding_payload["final_fixture_receipt_sha256"] = _sha_file(fixture_path)
    suite_path = Path(launch["binding"]["matched_suite_receipt_path"])
    suite = json.loads(suite_path.read_text())
    suite["tip_failure_error_ids"] = ["r1/tests/test_new.py::test_new"]
    suite["tip"] = {"failed": 1, "errors": 0}
    suite_path.write_text(json.dumps(suite, indent=1, sort_keys=True) + "\n")
    binding_payload["matched_suite_receipt_sha256"] = _sha_file(suite_path)
    with pytest.raises(PX.ProductionStop, match="new FAILED/ERROR ids"):
        PX.validate_production_launch(
            launch["note"], binding_payload, launch["spec"], launch["runtime"],
            launch_spec_sha256=launch["launch_sha256"], runtime_sha256=launch["runtime_sha256"],
            binding_sha256=launch["binding_sha256"])


def test_production_pd9_runtime_binds_explicit_retry_and_recovery_policy(tmp_path):
    world = _world(tmp_path)
    spec = world["spec"]
    runtime = world["runtime"]
    PX.validate_production_runtime_files(spec, runtime)
    bad = json.loads(json.dumps(runtime))
    bad["worker_retry_policy"]["lost_verification"] = "retry"
    with pytest.raises(PX.ProductionStop, match="lost verification/transport"):
        PX.validate_production_runtime_files(spec, bad)
    bad = json.loads(json.dumps(runtime))
    bad["worker_retry_policy"]["max_infra_reruns"] = 1
    with pytest.raises(PX.ProductionStop, match="max_infra_reruns=0"):
        PX.validate_production_runtime_files(spec, bad)
    bad = json.loads(json.dumps(runtime))
    bad["driver_environment"]["python_version"] = "0"
    with pytest.raises(PX.ProductionStop, match="driver venv"):
        PX.validate_production_runtime_files(spec, bad)
    bad = json.loads(json.dumps(runtime))
    bad["recovery_policy"] = {"affected_work_only": False, "automatic_retry": False}
    with pytest.raises(PX.ProductionStop, match="recovery_policy options are retired"):
        PX.validate_production_runtime_files(spec, bad)


def test_production_driver_refuses_existing_root_and_wrong_note_hash(tmp_path):
    world = _world(tmp_path)
    launch = _full_launch(tmp_path, world)
    launch["out"].mkdir(parents=True)
    with pytest.raises(PX.ProductionStop, match="exists"):
        PX.run_production(
            launch["note_path"], launch["note_sha256"], launch["launch_path"], launch["runtime_path"],
            launch["out"], binding_path=launch["binding_path"], binding_sha256=launch["binding_sha256"])
    launch["out"].rmdir()
    with pytest.raises(PX.ProductionStop, match="SHA-256"):
        PX.run_production(
            launch["note_path"], "0" * 64, launch["launch_path"], launch["runtime_path"],
            launch["out"], binding_path=launch["binding_path"], binding_sha256=launch["binding_sha256"])


def test_production_pd2_live_renewal_path_across_multiday_and_run_record(tmp_path):
    world = _world(tmp_path)
    spec = world["spec"]
    runtime = world["runtime"]
    identity = PX._validate_proposer_identity(runtime)
    base = world["now"]
    att = json.loads(json.dumps(world["attestation"]))
    att["observed_utc"] = _utc_text(base)
    att_path, att_sha = _write_json(tmp_path / "att-live.json", att)
    runtime = json.loads(json.dumps(runtime))
    runtime["proposer_attestation_path"], runtime["proposer_attestation_sha256"] = str(att_path), att_sha
    out = tmp_path / "run-record"
    out.mkdir()
    class Reply:
        def __init__(self, payload): self.payload = payload
        def __enter__(self): return self
        def __exit__(self, *_args): return False
        def read(self): return json.dumps(self.payload).encode()
    def opener(url, timeout):
        if url.endswith("/health"):
            return Reply({"status": "ok", "pid": 5678, "gpu_uuid": PROPOSER_UUID,
                          "lease_path": "/home/dowling/r1_locks/gpu0.lock"})
        return Reply({"data": [{"id": "gemma4_31b"}]})
    renewals = []
    written = []
    times = [base + timedelta(hours=2), base + timedelta(hours=10),
             base + timedelta(hours=19), base + timedelta(hours=28),
             base + timedelta(hours=31)]
    signed = _utc_text(base - timedelta(hours=1))
    for when in times:
        result = PX.production_root_check(
            runtime, spec, signed_utc=signed, now=when, opener=opener, renewals=renewals,
            renewal_interval_s=PX.RENEWAL_DUE_AGE_S,
            renewal_writer=lambda rec: (written.append(rec), PX._append_renewal_line(out, rec)))
        renewals = result["renewals"]
        assert result["health"] == "ok"
    assert len(written) >= 3
    assert len({rec["observed_utc"] for rec in written}) == len(written)
    prev = identity
    chain = PX.validate_renewal_chain({**runtime, "proposer_renewal_chain": renewals},
                                      spec, identity, now=times[-1], not_before=signed,
                                      require_original_fresh=False)
    assert chain["chain_depth"] == len(renewals) + 1
    for index, rec in enumerate(renewals):
        previous = chain["chain"][index]
        assert rec["renewal_of_sha256"] == PX.attestation_digest(previous)
    lines = (out / "proposer_renewals.jsonl").read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == len(written)
    parsed = [json.loads(line) for line in lines]
    assert all(row["digest"] == PX.attestation_digest(row["renewal"]) for row in parsed)


def test_production_pd6_a5_oom_classification_is_wired_to_runner_helper(tmp_path):
    world = _world(tmp_path)
    class Outcome:
        kind = "infrastructure_failure"
        reason = "killed"
        def to_dict(self): return {"kind": self.kind, "reason": self.reason}
    class RunOutcome:
        @staticmethod
        def infrastructure_failure(reason, **detail):
            value = Outcome(); value.kind = "infrastructure_failure"; value.reason = reason
            value.detail = detail
            return value
        @staticmethod
        def divergent(reason, **detail):
            value = Outcome(); value.kind = "divergent"; value.reason = reason
            value.detail = detail
            return value
    outcome_mod = SimpleNamespace(RunOutcome=RunOutcome)
    oom_dir = tmp_path / "oom-run"
    oom_dir.mkdir()
    (oom_dir / "run.log").write_text("torch.cuda.OutOfMemoryError: out of memory\n", encoding="utf-8")
    class Result:
        outcome = Outcome()
        record = {"run_id": "s001", "process": {"timed_out": False}}
        run_dir = oom_dir
    class Monitor:
        def __init__(self, foreign):
            self.foreign_seen = foreign
            self.foreign_samples = ([{"sample": 1, "count": 1, "memory_mib": 512}]
                                    if foreign else [])
    exclusive = Result()
    state = {"shared_resource_loss": False, "infrastructure_failure": False}
    record = {"run_id": "s001"}
    classification = PX.apply_production_resource_classification(
        exclusive, "A5", Monitor(False), outcome_mod, state, record,
        campaign_state={"card_to_itself": True})
    assert classification["classification"] == "proposal_failure"
    assert exclusive.outcome.kind == "divergent"
    assert state.get("shared_resource_loss") is not True
    assert state["resource_classifications"][0]["arm"] == "A5"
    shared = Result()
    shared.outcome = Outcome()
    shared_state = {"shared_resource_loss": False, "infrastructure_failure": False}
    shared_record = {"run_id": "s002"}
    shared_class = PX.apply_production_resource_classification(
        shared, "A5", Monitor(True), outcome_mod, shared_state, shared_record,
        campaign_state={"card_to_itself": True})
    assert shared_class["classification"] == "infrastructure_loss"
    assert shared.outcome.kind == "infrastructure_failure"
    assert shared_state["shared_resource_loss"] is True
    broken_monitor = Monitor(False)
    broken_monitor.errors = ["nvidia-smi co-tenancy sample failed: timeout"]
    broken_monitor.retry_count = 3
    with pytest.raises(PX.StructuredDriverLoss, match="co-tenancy monitoring failed") as excinfo:
        PX.apply_production_resource_classification(
            Result(), "A5", broken_monitor, outcome_mod,
            {"shared_resource_loss": False, "infrastructure_failure": False}, {"run_id": "s003"},
            campaign_state={"card_to_itself": True})
    assert excinfo.value.structured_loss_type == "monitor_lost"
    warning_monitor = Monitor(False)
    warning_monitor.errors = ["sidecar memory is unknown"]
    with pytest.raises(PX.ProductionStop, match="co-tenancy monitoring failed") as excinfo:
        PX.apply_production_resource_classification(
            Result(), "A5", warning_monitor, outcome_mod,
            {"shared_resource_loss": False, "infrastructure_failure": False}, {"run_id": "s003b"},
            campaign_state={"card_to_itself": True})
    assert not isinstance(excinfo.value, PX.StructuredDriverLoss)
    normal = Result()
    normal_dir = tmp_path / "normal-run"
    normal_dir.mkdir()
    (normal_dir / "run.log").write_text("val_accuracy=0.5\n", encoding="utf-8")
    normal.run_dir = normal_dir
    normal_state = {"shared_resource_loss": False, "infrastructure_failure": False}
    normal_record = {"run_id": "s004"}
    assert PX.apply_production_resource_classification(
        normal, "A5", Monitor(False), outcome_mod, normal_state, normal_record,
        campaign_state={"card_to_itself": True}) is None
    assert normal.record["card_to_itself"] is True and normal_record["card_to_itself"] is True
    # R4 section 8.2 campaign-level sharing flag persists across runs and clears per campaign
    campaign_state = {"card_to_itself": True}
    first = Result(); first.run_dir = normal_dir; first.outcome = Outcome()
    assert PX.apply_production_resource_classification(
        first, "A5", Monitor(False), outcome_mod,
        {"shared_resource_loss": False, "infrastructure_failure": False}, {"run_id": "s010"},
        campaign_state=campaign_state) is None
    assert campaign_state["card_to_itself"] is True
    second = Result(); second.run_dir = oom_dir; second.outcome = Outcome()
    second_class = PX.apply_production_resource_classification(
        second, "A5", Monitor(True), outcome_mod,
        {"shared_resource_loss": False, "infrastructure_failure": False}, {"run_id": "s011"},
        campaign_state=campaign_state)
    assert second_class["classification"] == "infrastructure_loss"
    assert campaign_state["card_to_itself"] is False
    third = Result(); third.run_dir = oom_dir; third.outcome = Outcome()
    third_class = PX.apply_production_resource_classification(
        third, "A5", Monitor(False), outcome_mod,
        {"shared_resource_loss": False, "infrastructure_failure": False}, {"run_id": "s012"},
        campaign_state=campaign_state)
    assert third_class["classification"] == "infrastructure_loss"
    assert third.record["campaign_card_to_itself"] is False
    fresh_state = {"card_to_itself": True}
    fresh = Result(); fresh.run_dir = oom_dir; fresh.outcome = Outcome()
    fresh_class = PX.apply_production_resource_classification(
        fresh, "A5", Monitor(False), outcome_mod,
        {"shared_resource_loss": False, "infrastructure_failure": False}, {"run_id": "s013"},
        campaign_state=fresh_state)
    assert fresh_class["classification"] == "proposal_failure"
    assert fresh_state["card_to_itself"] is True
    card = _admission_record(world["spec"], memory_free_mib=12518)
    assert PX.pre_admit_a5(world["spec"], world["runtime"], card)["verdict"] == "PASS"
    tight = _admission_record(world["spec"], memory_free_mib=12517)
    with pytest.raises(PX.ProductionStop, match="pre-start card admission failed"):
        PX.pre_admit_a5(world["spec"], world["runtime"], tight)
    PX.enforce_sidecar_peak(9000, world["runtime"])
    with pytest.raises(PX.ProductionStop, match="exceeds reserve"):
        PX.enforce_sidecar_peak(9361, world["runtime"])


def test_production_pd8_walk_covers_artifacts_sidecar_argv_and_import_closure(tmp_path):
    world = _world(tmp_path)
    runtime = world["runtime"]
    spec = world["spec"]
    # sidecar_command must equal pinned_argv.sidecar and every path pinned
    bad = json.loads(json.dumps(runtime))
    bad["sidecar_command"] = ["/bin/sh", "-c", "true"]
    with pytest.raises(PX.ProductionStop, match="sidecar_command differs"):
        PX.validate_production_runtime_files(spec, bad)
    # all non-_path runtime paths are walked and must exist
    missing = json.loads(json.dumps(runtime))
    missing["environments"]["torch312"]["python"] = str(tmp_path / "missing-env-python")
    with pytest.raises(PX.ProductionStop, match="absent"):
        PX.walk_production_paths(missing, spec=spec)
    missing = json.loads(json.dumps(runtime))
    missing["nodes"]["mlab_cifar10"]["interpreter"] = str(tmp_path / "missing-node-interpreter")
    with pytest.raises(PX.ProductionStop, match="absent"):
        PX.walk_production_paths(missing, spec=spec)
    missing = json.loads(json.dumps(runtime))
    missing["lease_paths"].append(str(tmp_path / "missing-lease.lock"))
    with pytest.raises(PX.ProductionStop, match="absent"):
        PX.walk_production_paths(missing, spec=spec)
    missing = json.loads(json.dumps(runtime))
    missing["a5_host_config"] = str(tmp_path / "missing-host.json")
    with pytest.raises(PX.ProductionStop, match="absent"):
        PX.walk_production_paths(missing, spec=spec)
    missing = json.loads(json.dumps(runtime))
    missing["a3_artifacts"] = str(tmp_path / "missing-a3")
    with pytest.raises(PX.ProductionStop, match="absent"):
        PX.walk_production_paths(missing, spec=spec)
    missing = json.loads(json.dumps(runtime))
    missing["driver_interpreter"] = str(tmp_path / "missing-driver-python")
    with pytest.raises(PX.ProductionStop, match="absent"):
        PX.walk_production_paths(missing, spec=spec)
    # a newly imported local harness module must be pinned by the closure
    runner_file = Path(runtime["harness_root"]) / "src/autoresearch/trackg/runner.py"
    runner_file.write_text("import autoresearch.trackg.extra_local\n", encoding="utf-8")
    extra = Path(runtime["harness_root"]) / "src/autoresearch/trackg/extra_local.py"
    extra.write_text("# extra local module\n", encoding="utf-8")
    pin_update = json.loads(json.dumps(runtime))
    pin_update["harness_file_pins"]["src/autoresearch/trackg/runner.py"] = _sha_file(runner_file)
    with pytest.raises(PX.ProductionStop, match="lacks imported closure files"):
        PX.validate_production_runtime_files(spec, pin_update)
    # relative import from the same package is also included in the closure
    runner_file.write_text("from . import extra_local\n", encoding="utf-8")
    pin_update["harness_file_pins"]["src/autoresearch/trackg/runner.py"] = _sha_file(runner_file)
    with pytest.raises(PX.ProductionStop, match="lacks imported closure files"):
        PX.validate_production_runtime_files(spec, pin_update)
    assert "src/autoresearch/trackg/extra_local.py" in PX.required_harness_pins(pin_update)


def test_production_pd8_prior_attempts_reject_forged_empty_or_wrong_launch(tmp_path):
    world = _world(tmp_path)
    spec_payload = json.loads(json.dumps(world["spec_payload"]))
    spec_payload["attempt"] = 2
    spec = R.LaunchSpec.from_launch(spec_payload)
    prior_root = tmp_path / "prior-empty"
    prior_root.mkdir()
    (prior_root / "SHA256SUMS").write_text("", encoding="utf-8")
    receipt = {"schema": PX.PRIOR_ATTEMPTS_SCHEMA, "current_attempt": 2, "attempts": [{
        "attempt": 1, "launch_id": "wrong-launch", "root": str(prior_root),
        "paper_commit": "f" * 40, "seal_sha256": _sha_file(prior_root / "SHA256SUMS"),
        "worker_host": spec.worker["host"], "worker_gpu_uuid": spec.worker["gpu_uuid"],
        "gpu_model": GPU_MODEL}]}
    prior_path, prior_sha = _write_json(tmp_path / "prior.json", receipt)
    binding = {"prior_attempts_path": str(prior_path), "prior_attempts_sha256": prior_sha,
               "pin_supersessions": {}}
    with pytest.raises(PX.ProductionStop, match="malformed|wrong launch|terminal|seal"):
        PX._validate_production_prior_attempts(binding, spec, tmp_path / "current-attempt")


def test_production_watchdog_runtime_binding_and_guard_arming(tmp_path):
    world = _world(tmp_path)
    spec = world["spec"]
    runtime = world["runtime"]
    PX.validate_watchdog_config(runtime)
    bad = json.loads(json.dumps(runtime))
    bad["watchdog"]["watchdog_sha256"] = "0" * 64
    with pytest.raises(PX.ProductionStop, match="watchdog watchdog differs"):
        PX.validate_watchdog_config(bad)
    posted = []
    health_state = {"armed": False, "count": 0}
    class Reply:
        def __init__(self, payload): self.payload = payload
        def __enter__(self): return self
        def __exit__(self, *_args): return False
        def read(self): return json.dumps(self.payload).encode()
    def opener(request, timeout):
        headers = {key.lower(): value for key, value in request.headers.items()}
        posted.append((request.full_url, headers.get("x-d3c-release-token")))
        if request.full_url.endswith("/health"):
            return Reply({"status": "ok", "pid": 6789,
                          "proposer_dir": str(world["proposer_dir"]),
                          "lease_path": world["remote_lease_path"],
                          "released": False,
                          "heartbeat": {"armed": health_state["armed"],
                                        "count": health_state["count"],
                                        "silence_s": 0.1, "timeout_s": 20.0}})
        if request.full_url.endswith("/heartbeat"):
            health_state["armed"] = True
            health_state["count"] += 1
            return Reply({"status": "ok", "heartbeat": {"armed": True,
                                                        "count": health_state["count"]}})
        return Reply({"status": "RELEASED",
                      "lease_lock_free": True, "remaining_pids": [], "errors": []})
    guard = PX.arm_release_guard(runtime, env={"D3C_WATCHDOG_TOKEN": "tok"},
                                 wrapper_pid=100, driver_pid=101, opener=opener)
    assert guard.armed is True and guard.heartbeats == 1
    assert guard.health_checks == 2 and guard.last_heartbeat_count == 1
    assert guard.release("done")["status"] == "RELEASED"
    assert all(headers == "tok" for url, headers in posted if not url.endswith("/health"))
    assert all(headers is None for url, headers in posted if url.endswith("/health"))
    with pytest.raises(PX.ProductionStop, match="token environment"):
        PX.arm_release_guard(runtime, env={}, wrapper_pid=100, driver_pid=101, opener=opener)


def test_production_launch_fixture_digest_mutation_fails_full_binding(tmp_path):
    world = _world(tmp_path)
    launch = _full_launch(tmp_path, world)
    context = PX.validate_production_launch(
        launch["note"], launch["binding"], launch["spec"], launch["runtime"],
        launch_spec_sha256=launch["launch_sha256"], runtime_sha256=launch["runtime_sha256"],
        binding_sha256=launch["binding_sha256"])
    assert set(context["launch_fixtures"]) == set(N.NODES)
    bundle_path = Path(launch["binding"]["launch_fixture_receipt_path"])
    bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
    bundle["fixtures"]["mlab_cifar10"]["features_bytes_sha256"] = "0" * 64
    bundle["fixtures"]["mlab_cifar10"]["cache_key"] = "0" * 64
    bundle_path.write_text(json.dumps(bundle, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    binding_payload = json.loads(json.dumps(launch["binding"]))
    binding_payload["launch_fixture_receipt_sha256"] = _sha_file(bundle_path)
    with pytest.raises(PX.ProductionStop, match="recomputed features_bytes_sha256|recomputed cache_key"):
        PX.validate_production_launch(
            launch["note"], binding_payload, launch["spec"], launch["runtime"],
            launch_spec_sha256=launch["launch_sha256"], runtime_sha256=launch["runtime_sha256"],
            binding_sha256=launch["binding_sha256"])


def test_production_driver_full_synthetic_144_campaign_loop_and_recovery_plan(tmp_path):
    world = _world(tmp_path)
    _enable_full_production_argv(tmp_path, world)
    launch = _full_launch(tmp_path, world)
    spec = launch["spec"]
    out = launch["out"]
    class FakeLease:
        def __init__(self, paths): self.paths, self.fds = list(paths), []
        def acquire(self): self.fds = [1]; return self
        def release(self): self.fds = []
    class FakeSidecar:
        pid = 4242
        def __init__(self, runtime, deployment, log_path=None): self.log_path = log_path
        def start(self): return self
        def wait_healthy(self): return True
        def stop(self): return None
    calls = []
    def campaign_factory(arm, node, seed):
        def run(*, runs_root, record_gate):
            # Reuse the Gate-A ledger but count A5 forecasts in its control records.
            inner = PX._gate_a_campaign(world["nodes"][node], node, seed,
                                        "a" * 64, "a" * 64 if arm == "A0" else "b" * 64)
            inner(runs_root=runs_root, record_gate=record_gate)
            if arm == "A5":
                path = runs_root / "campaign_ledger.jsonl"
                rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
                for row in rows:
                    if row["step"] >= 1 and row["decision"] != "campaign_summary":
                        row["control"] = {"e1": {"forecast": {"digest": spec.pins["a5_model"],
                                                             "fallback": None}}}
                path.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows),
                                encoding="utf-8")
            _populate_complete_sharing(
                campaign_factory, arm=arm, node=node, seed=seed, runs_root=runs_root,
                shared=(arm == "A0" and node == "mlab_cifar10" and seed == 71001))
            return runs_root
        return run
    campaign_factory.code_state_hasher = PX._gate_a_hasher
    campaign_factory.a5_priors = {"mlgym_fmnist": SimpleNamespace(forecasts=36 * 19, fallbacks=0)}
    campaign_factory.forecast_intervals = []
    campaign_factory.worker_intervals = []
    campaign_factory.proposer_intervals = []
    campaign_factory.co_tenancy_records = []
    campaign_factory.campaign_flags = {
        (arm, node, seed): {"card_to_itself": not (
            arm == "A0" and node == "mlab_cifar10" and seed == 71001),
            "foreign_seen": False, "runs_seen": 0}
        for arm in spec.arms for node in spec.nodes for seed in spec.instance_seeds[node]}
    campaign_factory.shared_resource_loss_state = {
        "shared_resource_loss": False, "infrastructure_failure": False,
        "sidecar_peak_memory_mib": 9000, "resource_classifications": []}
    def admission_factory(arm, spec_arg, runtime, deployment, sidecar, probe, lease, sidecar_present):
        return PX._gate_a_admission(spec_arg), {"verdict": "PASS", "arm": arm}
    def audit_runner_factory(node, target, arm, seed):
        return PX.default_gate_a_audit_runner()
    class Reply:
        def __init__(self, payload): self.payload = payload
        def __enter__(self): return self
        def __exit__(self, *_args): return False
        def read(self): return json.dumps(self.payload).encode()
    def proposer_opener(url, timeout):
        if url.endswith("/health"):
            return Reply({"status": "ok", "pid": 5678, "gpu_uuid": PROPOSER_UUID,
                          "lease_path": "/home/dowling/r1_locks/gpu0.lock"})
        return Reply({"data": [{"id": "gemma4_31b"}]})
    summary = PX.run_production(
        launch["note_path"], launch["note_sha256"], launch["launch_path"], launch["runtime_path"],
        out, binding_path=launch["binding_path"], binding_sha256=launch["binding_sha256"],
        campaign_factory=campaign_factory, admission_factory=admission_factory,
        audit_runner_factory=audit_runner_factory, sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep),
        lease_factory=FakeLease, fault_exerciser=lambda dep: {"synthetic": True},
        proposer_probe=proposer_opener, now=world["now"] + timedelta(hours=10))
    assert len(summary["root_checks"]) == 36
    assert len(summary["proposer_renewal_chain"]) == 1
    assert (out / "proposer_renewals.jsonl").is_file()
    assert summary["verdict"] == "PASS" and len(summary["campaigns"]) == 144
    assert len(summary["audits"]) == 144 and len(summary["campaign_ids"]) == 144
    assert summary["launch"]["schema"] == R.RUN_SCHEMA and summary["launch"]["campaigns"] == summary["campaign_ids"]
    assert summary["a5"]["forecasts"] == 36 * 19 and summary["a5"]["fallbacks"] == 0
    assert sum(1 for row in summary["admissions"] if row["campaign_card_to_itself"] is False) == 1
    assert all(row["campaign_card_to_itself"] is True for row in summary["admissions"][1:])
    inputs = summary["analysis_inputs"]
    assert inputs["schema"] == "r1_d3c_production_analysis_inputs/v1"
    assert len(inputs["campaigns"]) == 144
    assert [row["campaign_id"] for row in inputs["campaigns"]] == summary["campaign_ids"]
    assert sum(1 for row in inputs["campaigns"] if row["card_to_itself"] is False) == 1
    assert inputs["campaigns"][0]["card_to_itself"] is False
    assert inputs["counts"] == {"total": 144, "card_to_itself_false": 1, "card_to_itself_true": 143}
    assert (out / "analysis-inputs.json").is_file()
    assert json.loads((out / "analysis-inputs.json").read_text(encoding="utf-8")) == inputs
    assert (out / "production-summary.json").is_file() and (out / "SHA256SUMS").is_file()
    # Driver-level loss classification and recovery policy flag (R2 default vs work-only/auto)
    runtime = launch["runtime"]
    assert PX.classify_driver_loss(RuntimeError("manager transport failed")) == "manager_transport_loss"
    assert PX.classify_driver_loss(RuntimeError("stop_verify_infrastructure: lost verify")) == "lost_verification_run"
    class ManagerTransportStop(Exception):
        pass
    assert PX.classify_driver_loss(ManagerTransportStop("x")) == "manager_transport_loss"
    reconciled = {"confirmed_terminal_state": True, "charges_reconciled": True,
                  "leases_reconciled": True, "inputs_unchanged": True,
                  "fresh_path": True, "same_hardware_class": True}
    assert PX.production_loss_plan("manager_transport_loss", runtime)["action"] == "STOP"
    affected_plan = PX.production_loss_plan("manager_transport_loss", runtime,
                                            recovery_context=reconciled,
                                            affected_unit="d3c:A2:mlab_cifar10__s71001")
    assert affected_plan["action"] == "recover_affected_unit"
    assert affected_plan["recovery_unit"] == "interrupted_campaign_and_audits"
    assert affected_plan["include_audits"] is True
    assert affected_plan["rerun_completed_campaigns"] is False
    completed_plan = PX.production_loss_plan(
        "manager_transport_loss", runtime, recovery_context=reconciled,
        completed_campaigns=("d3c:A0:mlab_cifar10__s71001",),
        rerun_campaigns=["d3c:A0:mlab_cifar10__s71001"],
        affected_unit="d3c:A2:mlab_cifar10__s71001")
    assert completed_plan["action"] == "STOP" and "completed campaign" in completed_plan["reason"]
    assert PX.production_loss_plan("operator_error", runtime,
                                   recovery_context=reconciled)["action"] == "STOP"
    # A refused driver invocation records the recovery plan in the STOP payload.
    refusal_world = _world(tmp_path / "refusal", attempt="attempt-refusal")
    refusal_launch = _full_launch(tmp_path / "refusal", refusal_world)
    def refusing_factory(arm, node, seed):
        def run(*, runs_root, record_gate):
            raise ManagerTransportStop("manager transport failed before dispatch")
        return run
    refusing_factory.code_state_hasher = PX._gate_a_hasher
    with pytest.raises(PX.ProductionStop):
        PX.run_production(
            refusal_launch["note_path"], refusal_launch["note_sha256"],
            refusal_launch["launch_path"], refusal_launch["runtime_path"],
            refusal_launch["out"], binding_path=refusal_launch["binding_path"],
            binding_sha256=refusal_launch["binding_sha256"],
            campaign_factory=refusing_factory,
            admission_factory=lambda *args: (PX._gate_a_admission(args[1]), {"verdict": "PASS"}),
            sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep),
            lease_factory=FakeLease, fault_exerciser=lambda dep: {"synthetic": True})
    stop = json.loads((refusal_launch["out"] / "STOP.json").read_text(encoding="utf-8"))
    assert stop["loss_type"] == "manager_transport_loss"
    assert stop["recovery_plan"]["action"] == "STOP"
    assert stop["recovery_plan"]["eligible"] is False


def test_production_recovery_reruns_only_interrupted_campaign_and_keeps_completed_immutable(tmp_path, monkeypatch):
    _install_fake_audit_monitor(monkeypatch)
    class FakeLease:
        def __init__(self, paths): self.paths, self.fds = list(paths), []
        def acquire(self): self.fds = [1]; return self
        def release(self): self.fds = []
    class FakeSidecar:
        pid = 4242
        def __init__(self, runtime, deployment, log_path=None): pass
        def start(self): return self
        def wait_healthy(self): return True
        def stop(self): return None
    class ManagerTransportStop(Exception):
        pass

    world = _world(tmp_path / "origin", attempt="attempt-01")
    launch1 = _full_launch(tmp_path / "origin-files", world)
    spec1 = launch1["spec"]
    out1 = launch1["out"]
    expected_units = PX.roster_units(spec1)
    expected_campaigns = [R.campaign_id(spec1, arm, node, seed)
                          for arm, node, seed in expected_units]
    fail_index = 2  # third campaign: two completed campaigns are kept immutable
    failing_cid = expected_campaigns[fail_index]
    completed_expected = expected_campaigns[:fail_index]
    pending_expected = expected_campaigns[fail_index:]
    synthetic_nodes = {node: PX._gate_a_tree(tmp_path / "synth-nodes" / node, f"{node}-start")
                       for node in N.NODES}

    def attempt1_factory(arm, node, seed):
        cid = R.campaign_id(spec1, arm, node, seed)
        if cid == failing_cid:
            def failing(*, runs_root, record_gate):
                raise ManagerTransportStop("manager transport failed before dispatch")
            return failing
        def run(*, runs_root, record_gate):
            inner = PX._gate_a_campaign(synthetic_nodes[node], node, seed,
                                        "a" * 64, "a" * 64 if arm == "A0" else "b" * 64)
            inner(runs_root=runs_root, record_gate=record_gate)
            _populate_complete_sharing(
                attempt1_factory, arm=arm, node=node, seed=seed, runs_root=runs_root)
            return runs_root
        return run
    attempt1_factory.code_state_hasher = PX._gate_a_hasher
    attempt1_factory.forecast_intervals = []
    attempt1_factory.worker_intervals = []
    attempt1_factory.proposer_intervals = []
    attempt1_factory.co_tenancy_records = []
    attempt1_factory.campaign_flags = {}
    attempt1_factory.shared_resource_loss_state = {
        "shared_resource_loss": False, "infrastructure_failure": False,
        "sidecar_peak_memory_mib": 0, "resource_classifications": []}
    with pytest.raises(PX.ProductionStop):
        PX.run_production(
            launch1["note_path"], launch1["note_sha256"], launch1["launch_path"],
            launch1["runtime_path"], out1, binding_path=launch1["binding_path"],
            binding_sha256=launch1["binding_sha256"], campaign_factory=attempt1_factory,
            admission_factory=lambda *args: (PX._gate_a_admission(args[1]), {"verdict": "PASS"}),
            sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep), lease_factory=FakeLease,
            fault_exerciser=lambda dep: {"synthetic": True})
    stop1 = json.loads((out1 / "STOP.json").read_text(encoding="utf-8"))
    assert stop1["loss_type"] == "manager_transport_loss"
    assert stop1["campaigns_done"] == completed_expected
    assert stop1["failed_unit"]["campaign_id"] == failing_cid
    assert stop1["recovery"]["reused_campaign_ids"] == []
    assert (out1 / "SHA256SUMS").is_file()
    prior_campaign_digests = {
        cid: T.digest(out1 / arm / node / R.instance_id(spec1, node, seed))[0]
        for cid, (arm, node, seed) in zip(completed_expected,
                                          expected_units[:fail_index])}
    prior_audit_digests = {
        cid: T.digest(out1 / "audits" / arm / node / R.instance_id(spec1, node, seed))[0]
        for cid, (arm, node, seed) in zip(completed_expected,
                                          expected_units[:fail_index])}
    prior_seal_sha = _sha_file(out1 / "SHA256SUMS")

    prior_receipt = {
        "schema": PX.PRIOR_ATTEMPTS_SCHEMA, "current_attempt": 2,
        "attempts": [{
            "attempt": 1, "launch_id": spec1.launch_id, "root": str(out1.resolve()),
            "paper_commit": world["paper_commit"], "seal_sha256": prior_seal_sha,
            "worker_host": spec1.worker["host"], "worker_gpu_uuid": spec1.worker["gpu_uuid"],
            "gpu_model": GPU_MODEL}]}
    world2 = dict(world)
    world2["out"] = tmp_path / "recovery" / "attempt-02"
    launch2 = _full_launch(tmp_path / "recovery-files", world2, attempt_override=2,
                           prior_attempts_payload=prior_receipt)
    spec2 = launch2["spec"]
    out2 = launch2["out"]
    assert spec2.attempt == 2 and spec2.launch_id == spec1.launch_id

    calls: list[str] = []
    def attempt2_factory(arm, node, seed):
        cid = R.campaign_id(spec2, arm, node, seed)
        def run(*, runs_root, record_gate):
            calls.append(cid)
            inner = PX._gate_a_campaign(synthetic_nodes[node], node, seed,
                                        "a" * 64, "a" * 64 if arm == "A0" else "b" * 64)
            inner(runs_root=runs_root, record_gate=record_gate)
            if arm == "A5":
                path = runs_root / "campaign_ledger.jsonl"
                rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()
                        if line.strip()]
                for row in rows:
                    if row["step"] >= 1 and row["decision"] != "campaign_summary":
                        row["control"] = {"e1": {"forecast": {"digest": spec2.pins["a5_model"],
                                                             "fallback": None}}}
                path.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows),
                                encoding="utf-8")
            _populate_complete_sharing(
                attempt2_factory, arm=arm, node=node, seed=seed, runs_root=runs_root)
            return runs_root
        return run
    attempt2_factory.code_state_hasher = PX._gate_a_hasher
    attempt2_factory.a5_priors = {"mlgym_fmnist": SimpleNamespace(forecasts=36 * 19, fallbacks=0)}
    attempt2_factory.forecast_intervals = []
    attempt2_factory.worker_intervals = []
    attempt2_factory.proposer_intervals = []
    attempt2_factory.co_tenancy_records = []
    attempt2_factory.campaign_flags = {}
    attempt2_factory.shared_resource_loss_state = {
        "shared_resource_loss": False, "infrastructure_failure": False,
        "sidecar_peak_memory_mib": 9000, "resource_classifications": []}

    def run_recovery():
        return PX.run_production(
            launch2["note_path"], launch2["note_sha256"], launch2["launch_path"],
            launch2["runtime_path"], out2, binding_path=launch2["binding_path"],
            binding_sha256=launch2["binding_sha256"], campaign_factory=attempt2_factory,
            admission_factory=lambda *args: (PX._gate_a_admission(args[1]), {"verdict": "PASS"}),
            sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep), lease_factory=FakeLease,
            fault_exerciser=lambda dep: {"synthetic": True})

    # Tampering any completed campaign or audit byte STOPs before the new root exists.
    first_arm, first_node, first_seed = expected_units[0]
    prior_campaign_file = out1 / first_arm / first_node / R.instance_id(spec2, first_node, first_seed) / "campaign.json"
    prior_campaign_original = prior_campaign_file.read_bytes()
    prior_campaign_file.write_bytes(prior_campaign_original + b"\n")
    with pytest.raises(PX.ProductionStop, match="verify|seal|differs"):
        run_recovery()
    assert not out2.exists()
    prior_campaign_file.write_bytes(prior_campaign_original)
    prior_audit_file = out1 / "audits" / first_arm / first_node / R.instance_id(spec2, first_node, first_seed) / "audit.json"
    prior_audit_original = prior_audit_file.read_bytes()
    prior_audit_file.write_bytes(prior_audit_original + b"\n")
    with pytest.raises(PX.ProductionStop, match="verify|seal|differs"):
        run_recovery()
    assert not out2.exists()
    prior_audit_file.write_bytes(prior_audit_original)

    summary = run_recovery()
    assert calls == pending_expected
    assert failing_cid == calls[0]
    assert not (set(completed_expected) & set(calls))
    assert summary["verdict"] == "PASS"
    assert summary["campaign_ids"] == expected_campaigns
    assert summary["recovery"]["mode"] == "interrupted_campaign_plus_audits"
    assert summary["recovery"]["reused_campaign_ids"] == completed_expected
    assert summary["recovery"]["new_campaign_ids"] == pending_expected
    assert summary["recovery"]["rerun_start_campaign"] == failing_cid
    assert len(summary["campaigns"]) == 144 and len(summary["audits"]) == 144
    assert [row["campaign_id"] for row in summary["campaign_provenance"]] == expected_campaigns
    assert len({row["campaign_id"] for row in summary["campaign_provenance"]}) == 144
    for row in summary["campaign_provenance"][:fail_index]:
        assert row["attempt"] == 1 and Path(row["root"]).resolve() == out1.resolve()
    for row in summary["campaign_provenance"][fail_index:]:
        assert row["attempt"] == 2 and Path(row["root"]).resolve() == out2.resolve()
    inputs = summary["analysis_inputs"]
    assert len(inputs["campaigns"]) == 144
    assert [row["campaign_id"] for row in inputs["campaigns"]] == expected_campaigns
    assert len({row["campaign_id"] for row in inputs["campaigns"]}) == 144
    assert inputs["counts"] == {"total": 144, "card_to_itself_false": 0,
                                "card_to_itself_true": 144}
    assert len(summary["co_tenancy"]) == sum(
        len(row.get("co_tenancy", [])) for row in summary["admissions"])
    assert summary["co_tenancy"]
    # Completed campaigns and audits in the prior root remained byte-identical.
    for cid, digest in prior_campaign_digests.items():
        index = completed_expected.index(cid)
        arm, node, seed = expected_units[index]
        assert T.digest(out1 / arm / node / R.instance_id(spec1, node, seed))[0] == digest
    for cid, digest in prior_audit_digests.items():
        index = completed_expected.index(cid)
        arm, node, seed = expected_units[index]
        assert T.digest(out1 / "audits" / arm / node / R.instance_id(spec1, node, seed))[0] == digest
    assert _sha_file(out1 / "SHA256SUMS") == prior_seal_sha
    T.verify_seal(out1, required=("STOP.json",))


def test_production_driver_first_campaign_stop_keeps_loss_state_and_records(tmp_path):
    class FakeLease:
        def __init__(self, paths): self.paths, self.fds = list(paths), []
        def acquire(self): self.fds = [1]; return self
        def release(self): self.fds = []
    class FakeSidecar:
        pid = 4242
        def __init__(self, runtime, deployment, log_path=None): pass
        def start(self): return self
        def wait_healthy(self): return True
        def stop(self): return None
    def settle(world, launch, *, prior_completion: bool):
        state = {"shared_resource_loss": False, "infrastructure_failure": False,
                 "sidecar_peak_memory_mib": 0, "resource_classifications": [],
                 "forecast_active": False}
        co_records = []
        flags = {}
        holder = {}
        def factory(arm, node, seed):
            holder["unit"] = (arm, node, seed)
            if prior_completion and arm == "A0":
                def completed(*, runs_root, record_gate):
                    inner = PX._gate_a_campaign(world["nodes"][node], node, seed, "a" * 64, "a" * 64)
                    result = inner(runs_root=runs_root, record_gate=record_gate)
                    _populate_complete_sharing(
                        factory, arm=arm, node=node, seed=seed, runs_root=runs_root, shared=True)
                    return result
                return completed
            def interrupted(*, runs_root, record_gate):
                runs_root.mkdir(parents=True, exist_ok=True)
                code = runs_root / "s001" / "code"
                code.mkdir(parents=True)
                (code / "state.txt").write_text("b" * 64, encoding="utf-8")
                record_gate({"run_id": "s001", "executed": True, "code_state_sha256": "b" * 64,
                             "code_state_raw_sha256": "b" * 64, "elapsed_seconds_info_only": 0.1,
                             "seeds": {"train": seed, "split": seed},
                             "outcome": {"kind": "infrastructure_failure", "reason": "timeout"}})
                co_records.append({"run_id": "s001", "card_to_itself": False,
                                   "campaign_card_to_itself": False,
                                   "foreign_seen": True, "peak_foreign_count": 1,
                                   "peak_foreign_memory_mib": 512, "samples": 3,
                                   "foreign_samples": [{"sample": 1, "count": 1, "memory_mib": 512}],
                                   "retry_count": 0, "errors": []})
                state["shared_resource_loss"] = True
                state["resource_classifications"].append({
                    "classification": "infrastructure_loss", "reason": "shared_card_resource_loss",
                    "arm": arm, "run_id": "s001", "omitted_foreign_pids": True})
                raise R.RunnerStop("production stop condition observed after the charged run record")
            return interrupted
        factory.code_state_hasher = PX._gate_a_hasher
        factory.shared_resource_loss_state = state
        factory.co_tenancy_records = co_records
        factory.campaign_flags = flags
        factory.forecast_intervals = []
        factory.worker_intervals = []
        factory.proposer_intervals = []
        with pytest.raises(PX.ProductionStop):
            PX.run_production(
                launch["note_path"], launch["note_sha256"], launch["launch_path"],
                launch["runtime_path"], launch["out"], binding_path=launch["binding_path"],
                binding_sha256=launch["binding_sha256"], campaign_factory=factory,
                admission_factory=lambda *args: (PX._gate_a_admission(args[1]), {"verdict": "PASS"}),
                audit_runner_factory=lambda node, target, arm, seed: PX.default_gate_a_audit_runner(),
                sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep), lease_factory=FakeLease,
                fault_exerciser=lambda dep: {"synthetic": True})
        stop = json.loads((launch["out"] / "STOP.json").read_text(encoding="utf-8"))
        return stop, holder
    first_world = _world(tmp_path / "first", attempt="attempt-first")
    first_launch = _full_launch(tmp_path / "first", first_world)
    first_stop, first_unit = settle(first_world, first_launch, prior_completion=False)
    assert first_stop["loss_type"] == "shared_card_resource_loss"
    assert first_stop["recovery_plan"]["action"] == "STOP"
    assert first_stop["recovery_plan"]["eligible"] is False
    assert first_stop["campaigns_done"] == [] and first_stop["admissions"] == []
    assert first_stop["failed_unit"]["arm"] == "A0"
    assert first_stop["failed_unit"]["node"] == "mlab_cifar10"
    assert first_stop["failed_unit"]["instance_seed"] == 71001
    assert first_stop["failed_target"].endswith("A0/mlab_cifar10/mlab_cifar10__s71001")
    assert first_stop["partial_co_tenancy"] and first_stop["partial_co_tenancy"][0]["card_to_itself"] is False
    assert first_stop["resource_classifications"][0]["reason"] == "shared_card_resource_loss"
    assert first_stop["failed_unit"]["card_to_itself"] is False
    assert first_stop["analysis_inputs"]["campaigns"] == []
    assert first_unit["unit"] == ("A0", "mlab_cifar10", 71001)
    second_world = _world(tmp_path / "second", attempt="attempt-second")
    second_launch = _full_launch(tmp_path / "second", second_world)
    second_stop, second_unit = settle(second_world, second_launch, prior_completion=True)
    assert second_stop["loss_type"] == "shared_card_resource_loss"
    assert second_stop["recovery_plan"]["action"] == "STOP"
    assert second_stop["recovery_plan"]["eligible"] is False
    assert len(second_stop["campaigns_done"]) == 1
    assert second_stop["campaigns_done"][0] == "d3c:A0:mlab_cifar10__s71001"
    assert len(second_stop["admissions"]) == 1
    assert second_stop["admissions"][0]["campaign_card_to_itself"] is False
    assert second_stop["analysis_inputs"]["campaigns"] == [{
        "campaign_id": "d3c:A0:mlab_cifar10__s71001", "arm": "A0",
        "node": "mlab_cifar10", "instance_seed": 71001, "card_to_itself": False}]
    assert second_stop["analysis_inputs"]["counts"] == {
        "total": 1, "card_to_itself_false": 1, "card_to_itself_true": 0}
    assert (second_launch["out"] / "analysis-inputs.json").is_file()
    assert not second_launch["out"].joinpath("A0", "mlab_cifar10", "mlab_cifar10__s71001", "STOP.json").exists()
    assert second_stop["failed_unit"]["arm"] == "A2"
    assert second_unit["unit"] == ("A2", "mlab_cifar10", 71001)


def test_production_campaign_key_is_canonical_across_spellings_and_planner():
    canonical = "d3c:A0:mlab_cifar10__s71001"
    legacy = "A0:mlab_cifar10:71001"
    assert PX.canonical_campaign_key(canonical) == canonical
    assert PX.canonical_campaign_key(legacy) == canonical
    assert PX.canonical_campaign_key("   ") is None
    assert PX.canonical_campaign_key("A0:mlab_cifar10") is None
    assert PX.canonical_campaign_key("unknown:A0:mlab_cifar10__s71001") is None
    base = dict(confirmed_terminal_state=True, charges_reconciled=True, leases_reconciled=True,
                inputs_unchanged=True, fresh_path=True, same_hardware_class=True)
    # Completed campaign is immutable under either spelling on either side.
    for completed, affected in ((canonical, legacy), (legacy, canonical)):
        stopped = PX.plan_recovery("lost_verification_run", **base,
                                   completed_campaigns=(completed,), affected_unit=affected)
        assert stopped["action"] == "STOP" and stopped["eligible"] is False
        assert "completed campaign" in stopped["reason"]
    completed_rerun = PX.plan_recovery(
        "lost_verification_run", **base, completed_campaigns=(canonical,),
        affected_unit="d3c:A2:mlab_cifar10__s71001",
        rerun_campaigns=[legacy])
    assert completed_rerun["action"] == "STOP" and "completed campaign" in completed_rerun["reason"]
    allowed = PX.plan_recovery(
        "lost_verification_run", **base, completed_campaigns=(canonical,),
        affected_unit="A2:mlab_cifar10:71001",
        rerun_campaigns=["A2:mlab_cifar10:71001"])
    assert allowed["action"] == "recover_affected_unit"
    assert allowed["affected_unit"] == "d3c:A2:mlab_cifar10__s71001"
    # A non-canonical or whitespace-only unit is never accepted as a key.
    assert PX.plan_recovery("lost_verification_run", **base,
                            affected_unit="   ")["action"] == "STOP"
    assert PX.plan_recovery("lost_verification_run", **base,
                            affected_unit="not-a-campaign-id")["action"] == "STOP"
    # Every reconciliation proof must be literal True, not a truthy string/number.
    for field in ("confirmed_terminal_state", "charges_reconciled", "leases_reconciled",
                  "inputs_unchanged", "fresh_path", "same_hardware_class"):
        for bad_value in ("false", 1):
            args = dict(base); args[field] = bad_value
            assert PX.plan_recovery(
                "lost_verification_run", **args,
                affected_unit="d3c:A2:mlab_cifar10__s71001")["action"] == "STOP"
            context = dict(base); context[field] = bad_value
            assert PX.production_loss_plan(
                "manager_transport_loss", {},
                recovery_context=context,
                affected_unit="d3c:A2:mlab_cifar10__s71001")["action"] == "STOP"


def test_production_sharing_resolver_fails_closed_on_missing_malformed_and_conflicting():
    key = ("A0", "mlab_cifar10", 71001)
    row_shared = _monitor_row("s001", foreign=True)
    row_exclusive = _monitor_row("s001")
    entry_true = {"card_to_itself": True, "foreign_seen": False, "runs_seen": 1}
    entry_false = {"card_to_itself": False, "foreign_seen": True, "runs_seen": 1}

    def resolve(flags, key_arg=key, *, ledger=("s001",), worker=("s001",), **kwargs):
        if ledger is not None:
            kwargs.setdefault("ledger_run_ids", list(ledger))
        if worker is not None:
            kwargs.setdefault("worker_run_ids", list(worker))
        return PX.resolve_campaign_card_to_itself(flags, key_arg, **kwargs)

    assert resolve(None) == (False, "campaign sharing flags are missing or malformed")
    assert resolve({}) == (False, "campaign card_to_itself sharing flag is missing")
    assert resolve({key: None}) == (False, "campaign sharing record is malformed")
    assert resolve({key: {}}) == (False, "campaign card_to_itself sharing flag is missing")
    assert resolve({key: {"card_to_itself": "false"}}) == (
        False, "campaign card_to_itself sharing flag is malformed")
    assert resolve({key: entry_true}, co_tenancy_rows=[row_shared]) == (
        False, "campaign card_to_itself conflicts with run sharing records")
    assert resolve({key: entry_true}, co_tenancy_rows=[row_exclusive]) == (True, None)
    assert resolve({key: entry_false}, co_tenancy_rows=[row_shared]) == (False, None)
    assert resolve({key: entry_false}, co_tenancy_rows=[row_exclusive])[0] is False
    assert resolve({key: entry_true}, state={"shared_resource_loss": True})[0] is False
    assert resolve({key: entry_true},
                   co_tenancy_rows=[dict(row_exclusive, card_to_itself="true")])[0] is False
    # Missing monitor row despite one recorded run, contradictory/malformed
    # second flag, duplicate/bad run ids and missing runs_seen all fail closed.
    assert resolve({key: entry_true}, co_tenancy_rows=[]) == (
        False, "co-tenancy monitor run ids differ from the campaign ledger")
    assert resolve({key: {"card_to_itself": True, "foreign_seen": False}},
                   co_tenancy_rows=[row_exclusive])[0] is False
    bad_second = dict(row_exclusive, campaign_card_to_itself=False)
    assert resolve({key: entry_true}, co_tenancy_rows=[bad_second]) == (
        False, "co-tenancy sharing flags disagree")
    malformed_second = dict(row_exclusive, campaign_card_to_itself="false")
    assert resolve({key: entry_true}, co_tenancy_rows=[malformed_second]) == (
        False, "co-tenancy campaign_card_to_itself sharing flag is malformed")
    duplicate_ids = [row_exclusive, dict(row_exclusive)]
    assert resolve({key: {"card_to_itself": True, "foreign_seen": False, "runs_seen": 2}},
                   co_tenancy_rows=duplicate_ids) == (
        False, "co-tenancy monitor run id is duplicated")
    missing_id = dict(row_exclusive, run_id="")
    assert resolve({key: entry_true}, co_tenancy_rows=[missing_id])[0] is False
    assert resolve({key: {"card_to_itself": True, "foreign_seen": False, "runs_seen": "1"}},
                   co_tenancy_rows=[row_exclusive])[0] is False
    # Raw samples overrule a clean summary flag and missing rows never export exclusive.
    clean_with_foreign_sample = _monitor_row(
        "s001", foreign_seen=False, foreign_samples=[{"sample": 1, "count": 1, "memory_mib": 512}])
    assert resolve({key: entry_true}, co_tenancy_rows=[clean_with_foreign_sample]) == (
        False, "co-tenancy foreign_seen conflicts with raw samples")
    assert resolve({key: entry_true}, co_tenancy_rows=None) == (
        False, "co-tenancy sharing records are missing")
    # Ledger IDs are mandatory: a call without them never exports exclusive.
    assert PX.resolve_campaign_card_to_itself(
        {key: entry_true}, key, co_tenancy_rows=[row_exclusive]) == (
        False, "campaign ledger run ids are required")
    assert PX.resolve_campaign_card_to_itself(
        {key: entry_true}, key, co_tenancy_rows=[row_exclusive],
        ledger_run_ids=None, worker_run_ids=["s001"]) == (
        False, "campaign ledger run ids are required")
    # Classification entry point also refuses missing or malformed campaign sharing state.
    class Monitor:
        foreign_seen = False
        foreign_samples = []
    class Outcome:
        kind = "ok"
        reason = "ok"
    class Result:
        outcome = Outcome()
        record = {"run_id": "s001", "process": {"timed_out": False}}
        run_dir = None
    state = {"shared_resource_loss": False, "infrastructure_failure": False}
    for bad_state in (None, {}, {"card_to_itself": "false"}, {"card_to_itself": 1}):
        with pytest.raises(PX.ProductionStop, match="campaign (sharing state|card_to_itself)"):
            PX.apply_production_resource_classification(
                Result(), "A5", Monitor(), SimpleNamespace(), state, {"run_id": "s001"},
                campaign_state=bad_state)
    # A clean summary flag plus a foreign raw sample and a timeout is shared-card
    # infrastructure loss, never a proposal failure.
    shared_monitor = Monitor()
    shared_monitor.foreign_samples = [{"sample": 1, "count": 1, "memory_mib": 512}]
    shared_result = Result()
    shared_result.record = {"run_id": "s001", "process": {"timed_out": True}}
    shared_state = {"shared_resource_loss": False, "infrastructure_failure": False}
    class FakeOutcome:
        kind = "ok"
        reason = "ok"
        def to_dict(self): return {"kind": self.kind, "reason": self.reason}
    class FakeRunOutcome:
        @staticmethod
        def infrastructure_failure(reason, **detail):
            value = FakeOutcome(); value.kind = "infrastructure_failure"; value.reason = reason
            return value
        @staticmethod
        def divergent(reason, **detail):
            value = FakeOutcome(); value.kind = "divergent"; value.reason = reason
            return value
    entry = PX.apply_production_resource_classification(
        shared_result, "A2", shared_monitor, SimpleNamespace(RunOutcome=FakeRunOutcome),
        shared_state, {"run_id": "s001"},
        campaign_state={"card_to_itself": True, "foreign_seen": False, "runs_seen": 0})
    assert entry["classification"] == "infrastructure_loss"
    assert shared_state["shared_resource_loss"] is True


def test_production_sharing_resolver_rejects_writer_ledger_probes():
    key = ("A0", "mlab_cifar10", 71001)
    ids = ["s000_baseline"] + [f"s{i:03d}" for i in range(1, 20)]
    rows = [_monitor_row(run_id) for run_id in ids]
    flags = {key: {"card_to_itself": True, "foreign_seen": False, "runs_seen": len(ids)}}
    assert PX.resolve_campaign_card_to_itself(
        flags, key, co_tenancy_rows=rows, ledger_run_ids=ids, worker_run_ids=ids) == (True, None)
    # Probe 1: an unrelated monitor id.
    replaced = [dict(row) for row in rows]
    replaced[-1] = dict(replaced[-1], run_id="other")
    assert PX.resolve_campaign_card_to_itself(
        flags, key, co_tenancy_rows=replaced, ledger_run_ids=ids, worker_run_ids=ids) == (
        False, "co-tenancy monitor run ids differ from the campaign ledger")
    # Probe 2: zero runs and no monitor rows despite 20 ledger runs.
    zero = {key: {"card_to_itself": True, "foreign_seen": False, "runs_seen": 0}}
    assert PX.resolve_campaign_card_to_itself(
        zero, key, co_tenancy_rows=[], ledger_run_ids=ids, worker_run_ids=ids)[0] is False
    # Probe 3: a raw foreign sample with clean summary flags.
    dirty = [dict(row) for row in rows]
    dirty[-1] = _monitor_row(
        ids[-1], foreign_seen=False, foreign_samples=[{"sample": 3, "count": 1, "memory_mib": 890}])
    assert PX.resolve_campaign_card_to_itself(
        flags, key, co_tenancy_rows=dirty, ledger_run_ids=ids, worker_run_ids=ids) == (
        False, "co-tenancy foreign_seen conflicts with raw samples")
    # Probe 4: monitor rows missing entirely.
    assert PX.resolve_campaign_card_to_itself(
        flags, key, co_tenancy_rows=None, ledger_run_ids=ids, worker_run_ids=ids) == (
        False, "co-tenancy sharing records are missing")
    # Factory worker-interval ids must equal the ledger and monitor ids; duplicate
    # ids cannot collapse through set comparison.
    assert PX.resolve_campaign_card_to_itself(
        flags, key, co_tenancy_rows=rows, ledger_run_ids=ids,
        worker_run_ids=ids[:-1]) == (
        False, "co-tenancy worker interval run ids differ from the campaign ledger")
    assert PX.resolve_campaign_card_to_itself(
        flags, key, co_tenancy_rows=rows, ledger_run_ids=ids,
        worker_run_ids=ids + [ids[-1]]) == (
        False, "co-tenancy worker interval run ids contain a duplicated run id")
    # runs_seen must equal the ledger count even for a shared flag.
    bad_seen = {key: {"card_to_itself": False, "foreign_seen": False, "runs_seen": 1}}
    shared_rows = [_monitor_row(run_id, row_flag=False, campaign_flag=False) for run_id in ids]
    assert PX.resolve_campaign_card_to_itself(
        bad_seen, key, co_tenancy_rows=shared_rows, ledger_run_ids=ids, worker_run_ids=ids) == (
        False, "campaign runs_seen conflicts with the campaign ledger")


def test_production_non_executed_runner_calls_stay_out_of_sharing_reconciliation():
    co_records, worker_intervals = [], []
    class Monitor:
        def record(self, run_id, start_s, end_s):
            return {"run_id": run_id, "card_to_itself": True,
                    "campaign_card_to_itself": True, "foreign_seen": False,
                    "samples": 1, "foreign_samples": [], "errors": []}
    inert = SimpleNamespace(record={"run_id": "s001", "executed": False})
    assert PX._record_worker_run_monitor(
        inert, Monitor(), run_id="s001", start_s=0.0, end_s=0.1,
        duration_s=0.1, node="mlab_cifar10", co_tenancy_records=co_records,
        worker_intervals=worker_intervals) is None
    assert co_records == [] and worker_intervals == []
    executed = SimpleNamespace(record={"run_id": "s000_baseline", "executed": True})
    row = PX._record_worker_run_monitor(
        executed, Monitor(), run_id="s000_baseline", start_s=0.0, end_s=0.1,
        duration_s=0.1, node="mlab_cifar10", co_tenancy_records=co_records,
        worker_intervals=worker_intervals)
    assert row is not None and len(co_records) == 1 and len(worker_intervals) == 1
    key = ("A0", "mlab_cifar10", 71001)
    flags = {key: {"card_to_itself": True, "foreign_seen": False, "runs_seen": 1}}
    assert PX.resolve_campaign_card_to_itself(
        flags, key, co_tenancy_rows=co_records, ledger_run_ids=["s000_baseline"],
        worker_run_ids=[item["run_id"] for item in worker_intervals]) == (True, None)


def test_production_stop_failed_unit_sharing_reconciles_against_the_ledger(tmp_path):
    class FakeLease:
        def __init__(self, paths): self.paths, self.fds = list(paths), []
        def acquire(self): self.fds = [1]; return self
        def release(self): self.fds = []
    class FakeSidecar:
        pid = 4242
        def __init__(self, runtime, deployment, log_path=None): pass
        def start(self): return self
        def wait_healthy(self): return True
        def stop(self): return None
    class ManagerTransportStop(Exception):
        pass
    world = _world(tmp_path / "stop-sharing", attempt="attempt-stop-sharing")
    launch = _full_launch(tmp_path / "stop-sharing-files", world)
    spec = launch["spec"]
    target = ("A0", "mlab_cifar10", 71001)
    co_records = []
    flags = {}
    state = {"shared_resource_loss": False, "infrastructure_failure": False,
             "sidecar_peak_memory_mib": 0, "resource_classifications": []}

    def factory(arm, node, seed):
        def run(*, runs_root, record_gate):
            if (arm, node, seed) != target:
                raise AssertionError("unexpected campaign before the stop")
            inner = PX._gate_a_campaign(world["nodes"][node], node, seed, "a" * 64, "b" * 64)
            inner(runs_root=runs_root, record_gate=record_gate)
            ids = _ledger_run_ids(runs_root)
            co_records.extend(_monitor_row(run_id) for run_id in ids)
            factory.worker_intervals.extend(
                {"start_s": 0.0, "end_s": 0.1, "duration_s": 0.1,
                 "run_id": run_id, "node": node} for run_id in ids)
            flags[(arm, node, seed)] = {"card_to_itself": True, "foreign_seen": False,
                                        "runs_seen": len(ids)}
            # One monitor id replaced by an unrelated id while summary flags stay clean.
            co_records[-1]["run_id"] = "other"
            raise ManagerTransportStop("manager transport failed after the run record")
        return run
    factory.code_state_hasher = PX._gate_a_hasher
    factory.shared_resource_loss_state = state
    factory.co_tenancy_records = co_records
    factory.worker_intervals = []
    factory.campaign_flags = flags
    factory.forecast_intervals = []
    factory.proposer_intervals = []
    with pytest.raises(PX.ProductionStop):
        PX.run_production(
            launch["note_path"], launch["note_sha256"], launch["launch_path"],
            launch["runtime_path"], launch["out"], binding_path=launch["binding_path"],
            binding_sha256=launch["binding_sha256"], campaign_factory=factory,
            admission_factory=lambda *args: (PX._gate_a_admission(args[1]), {"verdict": "PASS"}),
            audit_runner_factory=lambda node, target_path, arm, seed: PX.default_gate_a_audit_runner(),
            sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep), lease_factory=FakeLease,
            fault_exerciser=lambda dep: {"synthetic": True})
    stop = json.loads((launch["out"] / "STOP.json").read_text(encoding="utf-8"))
    assert stop["failed_unit"]["campaign_id"] == "d3c:A0:mlab_cifar10__s71001"
    assert stop["failed_unit"]["card_to_itself"] is False
    assert "monitor run ids differ from the campaign ledger" in \
        stop["failed_unit"]["card_to_itself_reason"]
    assert stop["analysis_inputs"]["campaigns"] == []


def test_production_sharing_export_never_emits_exclusive_on_bad_injected_flags(tmp_path):
    class FakeLease:
        def __init__(self, paths): self.paths, self.fds = list(paths), []
        def acquire(self): self.fds = [1]; return self
        def release(self): self.fds = []
    class FakeSidecar:
        pid = 4242
        def __init__(self, runtime, deployment, log_path=None): pass
        def start(self): return self
        def wait_healthy(self): return True
        def stop(self): return None

    def run_case(name, target_flags):
        world = _world(tmp_path / name, attempt=f"attempt-{name}")
        launch = _full_launch(tmp_path / name, world)
        spec = launch["spec"]
        co_records = []
        flags = {
            (arm, node, seed): {"card_to_itself": True}
            for arm in spec.arms for node in spec.nodes for seed in spec.instance_seeds[node]}
        target = ("A0", "mlab_cifar10", 71001)
        if target_flags is _MISSING:
            flags.pop(target)
        else:
            flags[target] = target_flags
        state = {"shared_resource_loss": False, "infrastructure_failure": False,
                 "sidecar_peak_memory_mib": 0, "resource_classifications": [],
                 "forecast_active": False}

        def factory(arm, node, seed):
            def run(*, runs_root, record_gate):
                inner = PX._gate_a_campaign(world["nodes"][node], node, seed, "a" * 64, "b" * 64)
                inner(runs_root=runs_root, record_gate=record_gate)
                if (arm, node, seed) == target:
                    ids = _ledger_run_ids(runs_root)
                    co_records.extend(_monitor_row(run_id, foreign=True) for run_id in ids)
                    factory.worker_intervals.extend(
                        {"start_s": 0.0, "end_s": 0.1, "duration_s": 0.1,
                         "run_id": run_id, "node": node} for run_id in ids)
                return runs_root
            return run
        factory.code_state_hasher = PX._gate_a_hasher
        factory.shared_resource_loss_state = state
        factory.co_tenancy_records = co_records
        factory.campaign_flags = flags
        factory.forecast_intervals = []
        factory.worker_intervals = []
        factory.proposer_intervals = []

        def admission(arm, spec_arg, runtime, deployment, sidecar, probe, lease, sidecar_started):
            if arm == "A2":
                raise PX.ProductionStop("synthetic admission refusal before A2")
            return PX._gate_a_admission(spec_arg), {"verdict": "PASS", "arm": arm}

        with pytest.raises(PX.ProductionStop):
            PX.run_production(
                launch["note_path"], launch["note_sha256"], launch["launch_path"],
                launch["runtime_path"], launch["out"], binding_path=launch["binding_path"],
                binding_sha256=launch["binding_sha256"], campaign_factory=factory,
                admission_factory=admission,
                audit_runner_factory=lambda node, target_path, arm, seed: PX.default_gate_a_audit_runner(),
                sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep), lease_factory=FakeLease,
                fault_exerciser=lambda dep: {"synthetic": True})
        stop = json.loads((launch["out"] / "STOP.json").read_text(encoding="utf-8"))
        file_rows = json.loads((launch["out"] / "analysis-inputs.json").read_text(encoding="utf-8"))
        stop_rows = stop["analysis_inputs"]
        assert file_rows == stop_rows
        a0 = next(row for row in file_rows["campaigns"]
                  if row["campaign_id"] == "d3c:A0:mlab_cifar10__s71001")
        assert a0["card_to_itself"] is False
        assert file_rows["counts"]["card_to_itself_true"] == 0
        return a0

    consistent = run_case("sharing-false", {
        "card_to_itself": False, "foreign_seen": True, "runs_seen": 20})
    assert "card_to_itself_reason" not in consistent
    for name, value in (("sharing-absent", _MISSING),
                        ("sharing-true", {"card_to_itself": True, "foreign_seen": False,
                                          "runs_seen": 20}),
                        ("sharing-string", {"card_to_itself": "false"})):
        row = run_case(name, value)
        assert row["card_to_itself"] is False
        assert row.get("card_to_itself_reason")


def test_production_sharing_export_reconciles_monitor_ids_and_cumulative_flag(tmp_path):
    class FakeLease:
        def __init__(self, paths): self.paths, self.fds = list(paths), []
        def acquire(self): self.fds = [1]; return self
        def release(self): self.fds = []
    class FakeSidecar:
        pid = 4242
        def __init__(self, runtime, deployment, log_path=None): pass
        def start(self): return self
        def wait_healthy(self): return True
        def stop(self): return None

    def run_probe(name, row_value, *, provide_row):
        world = _world(tmp_path / name, attempt=f"attempt-{name}")
        launch = _full_launch(tmp_path / name, world)
        spec = launch["spec"]
        target = ("A0", "mlab_cifar10", 71001)
        co_records = []
        flags = {
            (arm, node, seed): {"card_to_itself": True, "foreign_seen": False, "runs_seen": 0}
            for arm in spec.arms for node in spec.nodes for seed in spec.instance_seeds[node]}
        flags[target] = {"card_to_itself": True, "foreign_seen": False, "runs_seen": 20}
        state = {"shared_resource_loss": False, "infrastructure_failure": False,
                 "sidecar_peak_memory_mib": 0, "resource_classifications": [],
                 "forecast_active": False}

        def factory(arm, node, seed):
            def run(*, runs_root, record_gate):
                inner = PX._gate_a_campaign(world["nodes"][node], node, seed, "a" * 64, "b" * 64)
                inner(runs_root=runs_root, record_gate=record_gate)
                if (arm, node, seed) == target:
                    ids = _ledger_run_ids(runs_root)
                    if provide_row:
                        co_records.extend(
                            _monitor_row(run_id, campaign_flag=row_value)
                            for run_id in ids)
                    factory.worker_intervals.extend(
                        {"start_s": 0.0, "end_s": 0.1, "duration_s": 0.1,
                         "run_id": run_id, "node": node} for run_id in ids)
                return runs_root
            return run
        factory.code_state_hasher = PX._gate_a_hasher
        factory.shared_resource_loss_state = state
        factory.co_tenancy_records = co_records
        factory.campaign_flags = flags
        factory.forecast_intervals = []
        factory.worker_intervals = []
        factory.proposer_intervals = []

        def admission(arm, spec_arg, runtime, deployment, sidecar, probe, lease, sidecar_started):
            if arm == "A2":
                raise PX.ProductionStop("synthetic admission refusal before A2")
            return PX._gate_a_admission(spec_arg), {"verdict": "PASS", "arm": arm}

        with pytest.raises(PX.ProductionStop):
            PX.run_production(
                launch["note_path"], launch["note_sha256"], launch["launch_path"],
                launch["runtime_path"], launch["out"], binding_path=launch["binding_path"],
                binding_sha256=launch["binding_sha256"], campaign_factory=factory,
                admission_factory=admission,
                audit_runner_factory=lambda node, target_path, arm, seed: PX.default_gate_a_audit_runner(),
                sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep), lease_factory=FakeLease,
                fault_exerciser=lambda dep: {"synthetic": True})
        stop = json.loads((launch["out"] / "STOP.json").read_text(encoding="utf-8"))
        file_rows = json.loads((launch["out"] / "analysis-inputs.json").read_text(encoding="utf-8"))
        assert file_rows == stop["analysis_inputs"]
        a0 = next(row for row in file_rows["campaigns"]
                  if row["campaign_id"] == "d3c:A0:mlab_cifar10__s71001")
        return a0, stop

    consistent, stop = run_probe("monitor-consistent", True, provide_row=True)
    assert consistent["card_to_itself"] is True
    assert "card_to_itself_reason" not in consistent
    # Between-campaign refusal must not carry the completed A0 target or slice.
    assert stop["failed_unit"] is None
    assert stop["failed_target"] is None
    assert stop["partial_co_tenancy"] == []
    for name, value, present in (("monitor-missing", True, False),
                                 ("monitor-contradictory", False, True),
                                 ("monitor-malformed", "false", True)):
        row, _ = run_probe(name, value, provide_row=present)
        assert row["card_to_itself"] is False
        assert row.get("card_to_itself_reason")

def test_production_full_argument_rehearsal_all_kinds_and_substitutions(tmp_path):
    world = _world(tmp_path)
    info = _enable_full_production_argv(tmp_path, world)
    launch = _full_launch(tmp_path, world)
    runtime = launch["runtime"]
    spec = launch["spec"]
    PX.validate_watchdog_config(runtime)
    materials = {
        "note": launch["note_path"], "binding": launch["binding_path"],
        "launch": launch["launch_path"], "runtime": launch["runtime_path"]}
    digests = {str(Path(path).resolve()): _sha_file(path)
               for path in materials.values()}
    context = PX.validate_production_launch(
        launch["note"], launch["binding"], spec, runtime,
        launch_spec_sha256=launch["launch_sha256"], runtime_sha256=launch["runtime_sha256"],
        binding_sha256=launch["binding_sha256"], note_path=launch["note_path"],
        note_sha256=launch["note_sha256"], binding_path=launch["binding_path"],
        launch_path=launch["launch_path"], runtime_path=launch["runtime_path"],
        out_root=launch["out"])
    assert context["static_walk"]["argv_roles"] == ["heartbeat", "sidecar", "watchdog", "wrapper"]
    complete = PX.walk_production_paths(
        runtime, launch["binding"], spec=spec, out_root=launch["out"],
        launch_materials=materials, launch_material_digests=digests)
    kinds = {row["kind"] for row in complete["checked"]}
    assert {"file", "dir", "url", "private_token", "fresh_root", "launch_material",
            "pid_placeholder", "identity_placeholder", "digest_placeholder"} <= kinds

    def mutate(role, old_value, new_value):
        changed = json.loads(json.dumps(runtime))
        argv = changed["pinned_argv"][role]
        index = argv.index(old_value)
        argv[index] = new_value
        if role in ("wrapper", "watchdog", "heartbeat"):
            changed["watchdog"][role + "_argv"][index] = new_value
        return changed

    bad_url = mutate("wrapper", runtime["watchdog"]["base_url"], "http://127.0.0.1:19999")
    with pytest.raises(PX.ProductionStop, match="watchdog endpoint"):
        PX.walk_production_paths(
            bad_url, launch["binding"], spec=spec, out_root=launch["out"],
            launch_materials=materials, launch_material_digests=digests)
    launch["out"].mkdir()
    try:
        with pytest.raises(PX.ProductionStop, match="fresh output root exists"):
            PX.walk_production_paths(
                runtime, launch["binding"], spec=spec, out_root=launch["out"],
                launch_materials=materials, launch_material_digests=digests)
    finally:
        launch["out"].rmdir()
    missing_parent = mutate("wrapper", info["out_path"],
                            str(tmp_path / "absent-parent" / "attempt-01"))
    with pytest.raises(PX.ProductionStop, match="parent is absent"):
        PX.walk_production_paths(
            missing_parent, launch["binding"], spec=spec, out_root=launch["out"],
            launch_materials=materials, launch_material_digests=digests)
    missing_dir = mutate("watchdog", str(info["proposer_dir"]),
                         str(tmp_path / "absent-proposer-dir"))
    with pytest.raises(PX.ProductionStop, match="attestation argv differs"):
        PX.walk_production_paths(
            missing_dir, launch["binding"], spec=spec, out_root=launch["out"],
            launch_materials=materials, launch_material_digests=digests)
    info["wrapper_token"].chmod(0o644)
    try:
        with pytest.raises(PX.ProductionStop, match="mode 0600"):
            PX.walk_production_paths(
                runtime, launch["binding"], spec=spec, out_root=launch["out"],
                launch_materials=materials, launch_material_digests=digests)
    finally:
        info["wrapper_token"].chmod(0o600)
    hashed_token = json.loads(json.dumps(runtime))
    hashed_token["argv_file_pins"][str(info["wrapper_token"])] = _sha_file(info["wrapper_token"])
    with pytest.raises(PX.ProductionStop, match="never be hashed"):
        PX.walk_production_paths(
            hashed_token, launch["binding"], spec=spec, out_root=launch["out"],
            launch_materials=materials, launch_material_digests=digests)
    bad_pin = json.loads(json.dumps(runtime))
    first_pin = next(iter(bad_pin["argv_file_pins"]))
    bad_pin["argv_file_pins"][first_pin] = "0" * 64
    with pytest.raises(PX.ProductionStop, match="differs from its sha256|argv file pin differs"):
        PX.walk_production_paths(
            bad_pin, launch["binding"], spec=spec, out_root=launch["out"],
            launch_materials=materials, launch_material_digests=digests)
    bad_digest = dict(digests)
    binding_resolved = str(Path(launch["binding_path"]).resolve())
    bad_digest[binding_resolved] = "0" * 64
    with pytest.raises(PX.ProductionStop, match="differs from its bound digest"):
        PX.walk_production_paths(
            runtime, launch["binding"], spec=spec, out_root=launch["out"],
            launch_materials=materials, launch_material_digests=bad_digest)
    bad_placeholder = mutate("wrapper", "{note_sha256}", "{binding_sha256}")
    with pytest.raises(PX.ProductionStop, match="digest placeholder"):
        PX.walk_production_paths(
            bad_placeholder, launch["binding"], spec=spec, out_root=launch["out"],
            launch_materials=materials, launch_material_digests=digests)


def test_production_audit_validator_requires_seed_run_flag_and_observations(tmp_path):
    world = _world(tmp_path)
    spec = world["spec"]
    campaign = {"arm": "A0", "start_config_hash": "a" * 64, "final_config_hash": "a" * 64}
    def records():
        return [{
            "phase": "audit", "node": "mlab_cifar10", "arm": "A0", "instance_seed": 71001,
            "run_id": f"audit-{index}", "errors": [], "foreign_samples": [],
            "foreign_seen": False, "run_card_to_itself": True, "card_to_itself": True,
            "campaign_card_to_itself": True, "samples": 2,
            "start_observation": {"sample": 1, "foreign_count": 0},
            "end_observation": {"sample": 2, "foreign_count": 0},
            "audit_seed": N.audit_seed(71001, index),
        } for index in range(10)]
    records_valid = records()
    assert PX.validate_audit_co_tenancy(records_valid, campaign, spec, "mlab_cifar10", 71001)[
        "physical_runs"] == 10
    no_run_flag = records()
    del no_run_flag[0]["run_card_to_itself"]
    with pytest.raises(PX.ProductionStop, match="run flag"):
        PX.validate_audit_co_tenancy(no_run_flag, campaign, spec, "mlab_cifar10", 71001)
    no_seed = records()
    for row in no_seed:
        row["audit_seed"] = None
    with pytest.raises(PX.ProductionStop, match="seed is missing"):
        PX.validate_audit_co_tenancy(no_seed, campaign, spec, "mlab_cifar10", 71001)
    bad_observation = records()
    bad_observation[0]["start_observation"] = {"sample": 1, "foreign_count": 9}
    with pytest.raises(PX.ProductionStop, match="start observation conflicts"):
        PX.validate_audit_co_tenancy(bad_observation, campaign, spec, "mlab_cifar10", 71001)
    duplicate_sample = records()
    duplicate_sample[0]["foreign_samples"] = [
        {"sample": 1, "count": 1, "memory_mib": 512},
        {"sample": 1, "count": 1, "memory_mib": 512}]
    duplicate_sample[0]["foreign_seen"] = True
    duplicate_sample[0]["run_card_to_itself"] = False
    duplicate_sample[0]["card_to_itself"] = False
    duplicate_sample[0]["campaign_card_to_itself"] = False
    duplicate_sample[0]["start_observation"] = {"sample": 1, "foreign_count": 1}
    duplicate_sample[0]["end_observation"] = {"sample": 2, "foreign_count": 0}
    with pytest.raises(PX.ProductionStop, match="duplicated"):
        PX.validate_audit_co_tenancy(duplicate_sample, campaign, spec, "mlab_cifar10", 71001)


def test_production_stop_audit_slice_fails_closed_and_shared_state_required(tmp_path):
    world = _world(tmp_path)
    spec = world["spec"]
    def record(**overrides):
        value = {
            "phase": "audit", "node": "mlab_cifar10", "arm": "A0", "instance_seed": 71001,
            "run_id": "audit-0", "errors": [], "foreign_samples": [], "foreign_seen": False,
            "run_card_to_itself": True, "card_to_itself": True,
            "campaign_card_to_itself": True, "samples": 2,
            "start_observation": {"sample": 1, "foreign_count": 0},
            "end_observation": {"sample": 2, "foreign_count": 0},
            "audit_seed": N.audit_seed(71001, 0),
        }
        value.update(overrides)
        return value
    assert PX.inspect_stop_audit_slice(
        [record()], node="mlab_cifar10", arm="A0", seed=71001) == (False, None)
    foreign, error = PX.inspect_stop_audit_slice(
        [record(errors=["monitor failed"])], node="mlab_cifar10", arm="A0", seed=71001)
    assert foreign is False and "monitor recorded errors" in error
    foreign, error = PX.inspect_stop_audit_slice(
        [record(audit_seed=None)], node="mlab_cifar10", arm="A0", seed=71001)
    assert foreign is False and "seed is missing" in error
    shared = record(foreign_samples=[{"sample": 2, "count": 1, "memory_mib": 512}],
                    foreign_seen=True, run_card_to_itself=False,
                    card_to_itself=False, campaign_card_to_itself=False,
                    end_observation={"sample": 2, "foreign_count": 1})
    assert PX.inspect_stop_audit_slice(
        [shared], node="mlab_cifar10", arm="A0", seed=71001) == (True, None)
    with pytest.raises(PX.ProductionStop, match="campaign sharing state is required"):
        PX._MonitoredAuditRunner(
            SimpleNamespace(), spec=spec, runtime=world["runtime"], node="mlab_cifar10",
            arm="A0", seed=71001, audit_dir=tmp_path / "audit", audit_records=[],
            state={}, campaign_state=None)


def test_production_second_loss_same_unit_blocks_manual_recovery_gate(tmp_path, monkeypatch):
    world = _world(tmp_path)
    prior = {"schema": PX.PRIOR_ATTEMPTS_SCHEMA, "current_attempt": 3,
             "attempts": [
                 {"attempt": 1, "probe": "prior-1"},
                 {"attempt": 2, "probe": "prior-2"}]}
    launch = _full_launch(tmp_path, world, attempt_override=3, prior_attempts_payload=prior)
    attempts = [
        {"terminal": "STOP.json", "failed_unit_id": "d3c:A0:mlab_cifar10__s71001",
         "recoverable": True},
        {"terminal": "STOP.json", "failed_unit_id": "d3c:A0:mlab_cifar10__s71001",
         "recoverable": True}]
    monkeypatch.setattr(PX, "_validate_prior_attempts_data",
                        lambda binding, spec, out: ({}, {}, attempts))
    with pytest.raises(PX.ProductionStop, match="second loss on the same unit"):
        PX.run_production(
            launch["note_path"], launch["note_sha256"], launch["launch_path"],
            launch["runtime_path"], launch["out"], binding_path=launch["binding_path"],
            binding_sha256=launch["binding_sha256"])
    assert not launch["out"].exists()

@pytest.mark.parametrize("signum", [signal.SIGTERM, signal.SIGINT, signal.SIGHUP])
def test_production_signal_handlers_seal_structured_stop(tmp_path, signum):
    world = _world(tmp_path)
    launch = _full_launch(tmp_path, world)
    spec = launch["spec"]
    out = launch["out"]
    class FakeLease:
        def __init__(self, paths): self.paths, self.fds = list(paths), []
        def acquire(self): self.fds = [1]; return self
        def release(self): self.fds = []
    class FakeSidecar:
        pid = 4242
        def __init__(self, runtime, deployment, log_path=None): pass
        def start(self): return self
        def wait_healthy(self): return True
        def stop(self): return None

    def factory(arm, node, seed):
        def run(*, runs_root, record_gate):
            os.kill(os.getpid(), signum)
            raise AssertionError("signal did not interrupt the campaign")
        return run
    factory.code_state_hasher = PX._gate_a_hasher
    factory.forecast_intervals = []
    factory.worker_intervals = []
    factory.proposer_intervals = []
    factory.co_tenancy_records = []
    factory.campaign_flags = {}
    factory.shared_resource_loss_state = {
        "shared_resource_loss": False, "infrastructure_failure": False,
        "sidecar_peak_memory_mib": 0, "resource_classifications": []}
    previous = {sig: signal.getsignal(sig) for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP)}
    with pytest.raises(PX.ProductionStop):
        PX.run_production(
            launch["note_path"], launch["note_sha256"], launch["launch_path"],
            launch["runtime_path"], out, binding_path=launch["binding_path"],
            binding_sha256=launch["binding_sha256"], campaign_factory=factory,
            admission_factory=lambda *args: (PX._gate_a_admission(args[1]), {"verdict": "PASS"}),
            sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep), lease_factory=FakeLease,
            fault_exerciser=lambda dep: {"synthetic": True})
    stop = json.loads((out / "STOP.json").read_text(encoding="utf-8"))
    assert stop["loss_type"] == "confirmed_kill_or_reset"
    assert stop["loss_source"] == "signal"
    assert stop["structured_loss_evidence"] == {"signal": int(signum)}
    assert stop["campaigns_done"] == []
    assert stop["recovery_plan"]["action"] == "STOP"
    for sig, handler in previous.items():
        assert signal.getsignal(sig) == handler


def test_production_r7_bindings_enforce_max_tokens_port_and_tasl7_attestation(tmp_path):
    world = _world(tmp_path)
    launch = _full_launch(tmp_path, world)
    spec = launch["spec"]
    runtime = launch["runtime"]
    bad = json.loads(json.dumps(runtime))
    bad["proposer"]["max_tokens"] = 2048
    with pytest.raises(PX.ProductionStop, match="max_tokens 4096"):
        PX.validate_production_runtime_files(spec, bad)
    bad_port = json.loads(json.dumps(runtime))
    bad_port["watchdog"]["base_url"] = "http://127.0.0.1:19999"
    with pytest.raises(PX.ProductionStop, match="base_url port differs"):
        PX.validate_watchdog_config(bad_port)
    attestation_path = Path(runtime["watchdog_attestation_path"])
    original = attestation_path.read_bytes()
    try:
        attestation = json.loads(original.decode("utf-8"))
        attestation["lease_path"] = "/home/dowling/r1_locks/other.lock"
        attestation_path.write_text(json.dumps(attestation, indent=1, sort_keys=True) + "\n",
                                    encoding="utf-8")
        changed = json.loads(json.dumps(runtime))
        changed["watchdog_attestation_sha256"] = _sha_file(attestation_path)
        with pytest.raises(PX.ProductionStop, match="attestation paths differ|lease differs"):
            PX.validate_production_runtime_files(spec, changed)
        attestation = json.loads(original.decode("utf-8"))
        attestation["argv"] = list(attestation["argv"]) + ["--extra"]
        attestation_path.write_text(json.dumps(attestation, indent=1, sort_keys=True) + "\n",
                                    encoding="utf-8")
        changed["watchdog_attestation_sha256"] = _sha_file(attestation_path)
        with pytest.raises(PX.ProductionStop, match="attestation argv differs"):
            PX.validate_production_runtime_files(spec, changed)
    finally:
        attestation_path.write_bytes(original)


def test_production_release_guard_live_health_checks_identity_and_heartbeat(tmp_path):
    world = _world(tmp_path)
    runtime = world["runtime"]
    att = world["watchdog_attestation"]
    class Reply:
        def __init__(self, payload): self.payload = payload
        def __enter__(self): return self
        def __exit__(self, *_args): return False
        def read(self): return json.dumps(self.payload).encode()
    def payload(**overrides):
        value = {"status": "ok", "pid": att["pid"], "proposer_dir": att["proposer_dir"],
                 "lease_path": att["lease_path"], "released": False,
                 "heartbeat": {"armed": False, "count": 0, "silence_s": 0.1, "timeout_s": 20.0}}
        value.update(overrides)
        return value
    def make_guard(**overrides):
        guard = PX.ReleaseGuard(runtime["watchdog"]["base_url"], "tok",
                                opener=lambda request, timeout: Reply(payload(**overrides)))
        guard.bind_watchdog_identity(att)
        return guard
    guard = make_guard()
    assert guard.check_health(require_armed=False)["pid"] == att["pid"]
    for field, value in (("pid", 9999), ("proposer_dir", "/tmp/other"),
                         ("lease_path", "/tmp/other.lock")):
        with pytest.raises(PX.ProductionStop, match="live health") as excinfo:
            make_guard(**{field: value}).check_health(require_armed=False)
        assert not isinstance(excinfo.value, PX.StructuredDriverLoss)
    with pytest.raises(PX.StructuredDriverLoss, match="live health") as excinfo:
        make_guard(released=True).check_health(require_armed=False)
    assert excinfo.value.structured_loss_type == "confirmed_lost_connection"
    assert excinfo.value.structured_evidence["watchdog_event"] == "released_true"
    # A watchdog transport failure at the dispatch gate is a structured
    # confirmed_lost_connection loss (the >20 s partition -> watchdog exit path).
    import urllib.error
    def transport_failure(request, timeout):
        raise urllib.error.URLError(ConnectionRefusedError(61, "Connection refused"))
    transport_guard = PX.ReleaseGuard(runtime["watchdog"]["base_url"], "tok",
                                      opener=transport_failure)
    transport_guard.bind_watchdog_identity(att)
    gate_out = tmp_path / "watchdog-transport"
    gate_out.mkdir()
    with pytest.raises(PX.StructuredDriverLoss, match="/health failed") as excinfo:
        PX._DispatchGate(gate_out, release_guard=transport_guard).wait_ready()
    assert excinfo.value.structured_loss_type == "confirmed_lost_connection"
    assert excinfo.value.structured_evidence["watchdog_endpoint"] == "/health"
    with pytest.raises(PX.ProductionStop, match="not armed"):
        make_guard().check_health(require_armed=True)
    with pytest.raises(PX.ProductionStop, match="stale"):
        make_guard(heartbeat={"armed": True, "count": 2, "silence_s": 21.0,
                              "timeout_s": 20.0}).check_health(require_armed=True)
    good = make_guard(heartbeat={"armed": True, "count": 3, "silence_s": 0.2,
                                 "timeout_s": 20.0})
    assert good.check_health(require_armed=True, require_advance=True)["heartbeat"]["count"] == 3
    with pytest.raises(PX.ProductionStop, match="count did not advance"):
        good.check_health(require_armed=True, require_advance=True)
    lower = make_guard(heartbeat={"armed": True, "count": 2, "silence_s": 0.2,
                                  "timeout_s": 20.0})
    lower.last_heartbeat_count = 3
    with pytest.raises(PX.ProductionStop, match="count decreased"):
        lower.check_health(require_armed=True)


def test_production_r7_second_loss_escalation_record_and_plan(tmp_path, monkeypatch):
    base = dict(confirmed_terminal_state=True, charges_reconciled=True, leases_reconciled=True,
                inputs_unchanged=True, fresh_path=True, same_hardware_class=True)
    blocked = PX.plan_recovery("shared_card_resource_loss", **base,
                               prior_losses_same_unit=1,
                               affected_unit="d3c:A2:mlab_cifar10__s71001")
    assert blocked["action"] == "STOP" and "escalation" in blocked["reason"]
    allowed = PX.plan_recovery("shared_card_resource_loss", **base,
                               prior_losses_same_unit=1, escalation_authorized=True,
                               affected_unit="d3c:A2:mlab_cifar10__s71001")
    assert allowed["action"] == "recover_affected_unit" and allowed["escalation_used"] is True
    world = _world(tmp_path)
    launch = _full_launch(tmp_path, world)
    campaign_id = "d3c:A2:mlab_cifar10__s71001"
    record = {
        "schema": PX.ESCALATION_SCHEMA, "campaign_id": campaign_id, "prior_losses": 2,
        "authorized_attempt": 3, "note_sha256": launch["binding"]["note_sha256"],
        "signed_by": "Paper B Coordinator", "signed_utc": "2026-12-15T18:00:00Z",
        "reason": "second loss on the same campaign after reconciliation",
        "evidence": "operator report and preserved STOP records",
    }
    esc_path, esc_sha = _write_json(tmp_path / "escalation.json", record)
    prior = {"schema": PX.PRIOR_ATTEMPTS_SCHEMA, "current_attempt": 3, "attempts": [],
             "recovery_escalations": [{"path": str(esc_path), "sha256": esc_sha}]}
    found = PX.verify_recovery_escalation(
        prior, launch["binding"], launch["spec"], campaign_id=campaign_id,
        prior_losses=2, attempt=3)
    assert found is not None and found["record_sha256"] == esc_sha
    assert PX.verify_recovery_escalation(
        prior, launch["binding"], launch["spec"], campaign_id=campaign_id,
        prior_losses=2, attempt=4) is None
    tampered = json.loads(json.dumps(prior))
    tampered["recovery_escalations"][0]["sha256"] = "0" * 64
    with pytest.raises(PX.ProductionStop, match="differs from its bound sha256"):
        PX.verify_recovery_escalation(
            tampered, launch["binding"], launch["spec"], campaign_id=campaign_id,
            prior_losses=2, attempt=3)
    wrong_note = json.loads(json.dumps(record))
    wrong_note["note_sha256"] = "1" * 64
    wrong_path, wrong_sha = _write_json(tmp_path / "escalation-wrong-note.json", wrong_note)
    bad_prior = {"schema": PX.PRIOR_ATTEMPTS_SCHEMA, "current_attempt": 3, "attempts": [],
                 "recovery_escalations": [{"path": str(wrong_path), "sha256": wrong_sha}]}
    with pytest.raises(PX.ProductionStop, match="does not bind the signed note"):
        PX.verify_recovery_escalation(
            bad_prior, launch["binding"], launch["spec"], campaign_id=campaign_id,
            prior_losses=2, attempt=3)


def test_production_r7_second_loss_accepted_with_escalation_before_dispatch(tmp_path, monkeypatch):
    world = _world(tmp_path)
    dummy = {"schema": PX.PRIOR_ATTEMPTS_SCHEMA, "current_attempt": 3,
             "attempts": [{"attempt": 1, "probe": 1}, {"attempt": 2, "probe": 2}]}
    launch = _full_launch(tmp_path, world, attempt_override=3, prior_attempts_payload=dummy)
    campaign_id = "d3c:A0:mlab_cifar10__s71001"
    record = {
        "schema": PX.ESCALATION_SCHEMA, "campaign_id": campaign_id, "prior_losses": 2,
        "authorized_attempt": 3, "note_sha256": launch["binding"]["note_sha256"],
        "signed_by": "Paper B Coordinator", "signed_utc": "2026-12-15T18:00:00Z",
        "reason": "second loss on the same campaign after reconciliation",
        "evidence": "operator report and preserved STOP records",
    }
    esc_path, esc_sha = _write_json(tmp_path / "escalation.json", record)
    receipt = {"schema": PX.PRIOR_ATTEMPTS_SCHEMA, "current_attempt": 3, "attempts": [],
               "recovery_escalations": [{"path": str(esc_path), "sha256": esc_sha}]}
    attempts = [{"terminal": "STOP.json", "failed_unit_id": campaign_id, "recoverable": True,
                 "campaigns_done": [], "loss_type": "manager_transport_loss",
                 "audit_co_tenancy": [], "co_tenancy": []},
                {"terminal": "STOP.json", "failed_unit_id": campaign_id, "recoverable": True,
                 "campaigns_done": [], "loss_type": "manager_transport_loss",
                 "audit_co_tenancy": [], "co_tenancy": []}]
    monkeypatch.setattr(PX, "_validate_prior_attempts_data",
                        lambda binding, spec, out: (receipt, {}, attempts))
    class FakeLease:
        def __init__(self, paths): self.paths, self.fds = list(paths), []
        def acquire(self): self.fds = [1]; return self
        def release(self): self.fds = []
    class FakeSidecar:
        pid = 4242
        def __init__(self, runtime, deployment, log_path=None): pass
        def start(self): return self
        def wait_healthy(self): return True
        def stop(self): return None
    seen = []
    def factory(arm, node, seed):
        def run(*, runs_root, record_gate):
            seen.append((arm, node, seed))
            raise RuntimeError("stop after escalation precheck")
        return run
    factory.code_state_hasher = PX._gate_a_hasher
    factory.forecast_intervals = []
    factory.worker_intervals = []
    factory.proposer_intervals = []
    factory.co_tenancy_records = []
    factory.campaign_flags = {}
    factory.shared_resource_loss_state = {
        "shared_resource_loss": False, "infrastructure_failure": False,
        "sidecar_peak_memory_mib": 0, "resource_classifications": []}
    with pytest.raises(PX.ProductionStop, match="stop after escalation precheck"):
        PX.run_production(
            launch["note_path"], launch["note_sha256"], launch["launch_path"],
            launch["runtime_path"], launch["out"], binding_path=launch["binding_path"],
            binding_sha256=launch["binding_sha256"], campaign_factory=factory,
            admission_factory=lambda *args: (PX._gate_a_admission(args[1]), {"verdict": "PASS"}),
            sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep), lease_factory=FakeLease,
            fault_exerciser=lambda dep: {"synthetic": True})
    assert seen and seen[0] == ("A0", "mlab_cifar10", 71001)

KILL_AFTER_PROGRESS_SCRIPT = r"""
import json, os, signal, sys, threading, time
from pathlib import Path
from types import SimpleNamespace
repo = Path(sys.argv[1])
sys.path.insert(0, str(repo))
sys.path.insert(0, str(repo / "r1" / "tests"))
import test_d3c_production as T
from r1.c3 import d3c_production as PX
from r1.c3.train import serialize
class Whitespace:
    def __call__(self, text, add_special_tokens=False):
        return {"input_ids": text.split()}
serialize.pool_tokenizers = lambda **_kwargs: {"whitespace": Whitespace()}
class _MP:
    def setattr(self, obj, name, value):
        setattr(obj, name, value)
T._install_fake_audit_monitor(_MP())

base = Path(sys.argv[2])
world = T._world(base)
launch = T._full_launch(base, world)
spec = launch["spec"]
out = launch["out"]

class FakeLease:
    def __init__(self, paths): self.paths, self.fds = list(paths), []
    def acquire(self): self.fds = [1]; return self
    def release(self): self.fds = []

class FakeSidecar:
    pid = 4242
    def __init__(self, runtime, deployment, log_path=None): pass
    def start(self): return self
    def wait_healthy(self): return True
    def stop(self): return None

synthetic_nodes = {node: PX._gate_a_tree(base / "synth-nodes" / node, f"{node}-start")
                   for node in world["nodes"]}

def campaign_factory(arm, node, seed):
    def run(*, runs_root, record_gate):
        inner = PX._gate_a_campaign(synthetic_nodes[node], node, seed,
                                    "a" * 64, "a" * 64 if arm == "A0" else "b" * 64)
        inner(runs_root=runs_root, record_gate=record_gate)
        if arm == "A5":
            path = runs_root / "campaign_ledger.jsonl"
            rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
            for row in rows:
                if row["step"] >= 1 and row["decision"] != "campaign_summary":
                    row["control"] = {"e1": {"forecast": {"digest": spec.pins["a5_model"],
                                                         "fallback": None}}}
            path.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows),
                            encoding="utf-8")
        T._populate_complete_sharing(campaign_factory, arm=arm, node=node, seed=seed, runs_root=runs_root)
        return runs_root
    return run
campaign_factory.code_state_hasher = PX._gate_a_hasher
campaign_factory.a5_priors = {"mlgym_fmnist": SimpleNamespace(forecasts=36 * 19, fallbacks=0)}
campaign_factory.forecast_intervals = []
campaign_factory.worker_intervals = []
campaign_factory.proposer_intervals = []
campaign_factory.co_tenancy_records = []
campaign_factory.campaign_flags = {}
campaign_factory.shared_resource_loss_state = {
    "shared_resource_loss": False, "infrastructure_failure": False,
    "sidecar_peak_memory_mib": 9000, "resource_classifications": []}

def killer():
    while True:
        progress = out / "progress"
        if progress.is_dir():
            files = [item for item in progress.iterdir() if item.name.endswith(".json")]
            if len(files) >= 2:
                os.kill(os.getpid(), signal.SIGKILL)
        time.sleep(0.002)
threading.Thread(target=killer, daemon=True).start()

PX.run_production(
    launch["note_path"], launch["note_sha256"], launch["launch_path"], launch["runtime_path"],
    out, binding_path=launch["binding_path"], binding_sha256=launch["binding_sha256"],
    campaign_factory=campaign_factory,
    admission_factory=lambda *args: (PX._gate_a_admission(args[1]), {"verdict": "PASS"}),
    sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep),
    lease_factory=FakeLease, fault_exerciser=lambda dep: {"synthetic": True})
"""


def test_production_r7_killed_root_operator_reconciliation_and_recovery_start(tmp_path):
    base = tmp_path / "killed"
    base.mkdir()
    proc = subprocess.run(
        [sys.executable, "-c", KILL_AFTER_PROGRESS_SCRIPT, str(REPO), str(base)],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=120)
    assert proc.returncode == -signal.SIGKILL, proc.stderr[-2000:]
    launch_path = base / "launch.json"
    launch_sha = _sha_file(launch_path)
    spec, _ = PX.load_production_spec(launch_path, launch_sha)
    note_path = base / "note.md"
    note_digest = _sha_file(note_path)
    note, loaded_digest = PX.load_production_note(note_path, note_digest)
    assert loaded_digest == note_digest
    binding_path = base / "binding.md"
    binding_sha = _sha_file(binding_path)
    binding = S.load_launch_binding(binding_path, binding_sha, note_digest)
    reconcile_args = dict(operator="operator-a", evidence="host power loss after kill -9",
                          binding=binding, note=note, note_digest=note_digest,
                          launch_spec_sha256=launch_sha)
    out = base / "attempt-01"
    assert out.is_dir() and not (out / "STOP.json").exists()
    assert not (out / "SHA256SUMS").exists()
    progress_files = sorted((out / "progress").glob("*.json"))
    assert len(progress_files) >= 2
    first_progress = json.loads(progress_files[0].read_text(encoding="utf-8"))
    unrelated = tmp_path / "unrelated"
    unrelated.mkdir()
    (unrelated / "important.txt").write_text("keep me\n", encoding="utf-8")
    with pytest.raises(PX.ProductionStop, match="requires the signed note"):
        PX.reconcile_attempt_root(unrelated, spec, operator="operator-a",
                                  evidence="wrong path")
    with pytest.raises(PX.ProductionStop, match="fresh-attempt-root declaration"):
        PX.reconcile_attempt_root(unrelated, spec, now=datetime(2026, 12, 15, 18, 0, tzinfo=timezone.utc),
                                  **reconcile_args)
    assert not (unrelated / "RECONCILIATION.json").exists()
    assert (unrelated / "important.txt").read_text(encoding="utf-8") == "keep me\n"
    # A tampered completion in the declared attempt root is refused by seals.
    tamper_world = _world(tmp_path / "tamper", attempt="tampered-root")
    tampered = tamper_world["out"]
    shutil.copytree(out, tampered)
    target = tampered / first_progress["arm"] / first_progress["node"] /         R.instance_id(spec, first_progress["node"], first_progress["instance_seed"])
    with (target / "campaign.json").open("a", encoding="utf-8") as handle:
        handle.write("\n")
    tamper_launch = _full_launch(tmp_path / "tamper", tamper_world)
    tamper_note_path = tmp_path / "tamper" / "note.md"
    tamper_note_digest = _sha_file(tamper_note_path)
    tamper_note, _ = PX.load_production_note(tamper_note_path, tamper_note_digest)
    tamper_binding_path = tmp_path / "tamper" / "binding.md"
    tamper_binding = S.load_launch_binding(
        tamper_binding_path, _sha_file(tamper_binding_path), tamper_note_digest)
    with pytest.raises(PX.ProductionStop, match="verify|seal|differs|progress record"):
        PX.reconcile_attempt_root(
            tampered, tamper_launch["spec"], operator="operator-a",
            evidence="tampered root", binding=tamper_binding, note=tamper_note,
            note_digest=tamper_note_digest,
            launch_spec_sha256=tamper_launch["launch_sha256"], now=datetime(2026, 12, 15, 18, 0, tzinfo=timezone.utc))
    # R16 m1: positive sealed reconciliation for an ancestor base note and for
    # a recorded harness supersession chain, not only an early refusal.
    ancestor_commit = subprocess.check_output(
        ["git", "-C", str(REPO), "rev-parse", "HEAD~1"], text=True).strip()
    def reconciliation_binding(name: str, *, paper_commit: str | None = None,
                               harness_commit: str | None = None,
                               pin_supersessions: dict | None = None):
        note_copy = dict(note)
        if paper_commit is not None:
            note_copy["paper_commit"] = paper_commit
        if harness_commit is not None:
            note_copy["harness_commit"] = harness_commit
        digest = _hex(name + "-signed-note")
        binding_copy = dict(binding)
        binding_copy["note_sha256"] = digest
        if pin_supersessions is not None:
            binding_copy["pin_supersessions"] = pin_supersessions
        return binding_copy, note_copy, digest
    ancestor_binding, ancestor_note, ancestor_digest = reconciliation_binding(
        "ancestor-reconciled", paper_commit=ancestor_commit)
    ancestor_result = PX.reconcile_attempt_root(
        out, spec, operator="operator-a", evidence="ancestor note accepted",
        binding=ancestor_binding, note=ancestor_note, note_digest=ancestor_digest,
        launch_spec_sha256=launch_sha, now=datetime(2026, 12, 15, 18, 0, tzinfo=timezone.utc))
    assert ancestor_result["reconciliation"]["loss_type"] == "host_or_kill"
    assert ancestor_result["reconciliation"]["campaigns_done"] == [
        json.loads(path.read_text(encoding="utf-8"))["campaign_id"]
        for path in progress_files]
    assert (out / "RECONCILIATION.json").is_file()
    T.verify_seal(out, required=("RECONCILIATION.json",))
    (out / "RECONCILIATION.json").unlink()
    (out / "SHA256SUMS").unlink()
    old_harness = "d" * 40
    supersession_chain = {
        "harness_commit": [{
            "from_sha256": old_harness, "to_sha256": spec.harness_commit,
            "plan_row": "R1-D3C-ROUTE1-SUPERSESSION"}]}
    chain_binding, chain_note, chain_digest = reconciliation_binding(
        "chain-reconciled", harness_commit=old_harness,
        pin_supersessions=supersession_chain)
    chain_result = PX.reconcile_attempt_root(
        out, spec, operator="operator-a", evidence="harness chain accepted",
        binding=chain_binding, note=chain_note, note_digest=chain_digest,
        launch_spec_sha256=launch_sha, now=datetime(2026, 12, 15, 18, 0, tzinfo=timezone.utc))
    assert chain_result["reconciliation"]["loss_type"] == "host_or_kill"
    assert (out / "RECONCILIATION.json").is_file()
    T.verify_seal(out, required=("RECONCILIATION.json",))
    (out / "RECONCILIATION.json").unlink()
    (out / "SHA256SUMS").unlink()
    result = PX.reconcile_attempt_root(
        out, spec, now=datetime(2026, 12, 15, 18, 0, tzinfo=timezone.utc), **reconcile_args)
    record = result["reconciliation"]
    assert record["schema"] == PX.RECONCILIATION_SCHEMA
    assert record["loss_type"] == "host_or_kill" and record["operator"] == "operator-a"
    assert record["signed_utc"] == "2026-12-15T18:00:00Z"
    assert record["evidence"]["root"] == str(out.resolve())
    assert record["evidence"]["progress_count"] == len(record["campaigns_done"])
    assert 2 <= len(record["campaigns_done"]) < 144
    assert (out / "RECONCILIATION.json").is_file() and (out / "SHA256SUMS").is_file()
    assert result["root_seal_sha256"] == _sha_file(out / "SHA256SUMS")
    with pytest.raises(PX.ProductionStop, match="already has RECONCILIATION"):
        PX.reconcile_attempt_root(out, spec, **{**reconcile_args, "evidence": "duplicate"})
    # The sealed reconciliation record lets a recovery launch validate and import
    # exactly the verified completed prefix; the next pending campaign runs first.
    prior_receipt = {
        "schema": PX.PRIOR_ATTEMPTS_SCHEMA, "current_attempt": 2,
        "attempts": [{
            "attempt": 1, "launch_id": spec.launch_id, "root": str(out.resolve()),
            "paper_commit": spec.paper_commit, "seal_sha256": result["root_seal_sha256"],
            "worker_host": spec.worker["host"], "worker_gpu_uuid": spec.worker["gpu_uuid"],
            "gpu_model": GPU_MODEL}]}
    recovery_world = _world(tmp_path / "recovery", attempt="attempt-02")
    launch2 = _full_launch(tmp_path / "recovery", recovery_world, attempt_override=2,
                           prior_attempts_payload=prior_receipt)
    receipt, completed, attempt_info = PX._validate_prior_attempts_data(
        launch2["binding"], launch2["spec"], launch2["out"])
    assert receipt == prior_receipt
    assert list(completed) == record["campaigns_done"]
    assert attempt_info[-1]["terminal"] == "RECONCILIATION.json"
    assert attempt_info[-1]["loss_type"] == "host_or_kill"
    assert attempt_info[-1]["recoverable"] is True
    assert attempt_info[-1]["failed_unit_id"] == record["failed_unit"]["campaign_id"]
    class FakeLease:
        def __init__(self, paths): self.paths, self.fds = list(paths), []
        def acquire(self): self.fds = [1]; return self
        def release(self): self.fds = []
    class FakeSidecar:
        pid = 4242
        def __init__(self, runtime, deployment, log_path=None): pass
        def start(self): return self
        def wait_healthy(self): return True
        def stop(self): return None
    seen = []
    def recovery_factory(arm, node, seed):
        def run(*, runs_root, record_gate):
            seen.append(R.campaign_id(launch2["spec"], arm, node, seed))
            raise RuntimeError("stop after importing the reconciled prefix")
        return run
    recovery_factory.code_state_hasher = PX._gate_a_hasher
    recovery_factory.forecast_intervals = []
    recovery_factory.worker_intervals = []
    recovery_factory.proposer_intervals = []
    recovery_factory.co_tenancy_records = []
    recovery_factory.campaign_flags = {}
    recovery_factory.shared_resource_loss_state = {
        "shared_resource_loss": False, "infrastructure_failure": False,
        "sidecar_peak_memory_mib": 0, "resource_classifications": []}
    with pytest.raises(PX.ProductionStop, match="stop after importing the reconciled prefix"):
        PX.run_production(
            launch2["note_path"], launch2["note_sha256"], launch2["launch_path"],
            launch2["runtime_path"], launch2["out"], binding_path=launch2["binding_path"],
            binding_sha256=launch2["binding_sha256"], campaign_factory=recovery_factory,
            admission_factory=lambda *args: (PX._gate_a_admission(args[1]), {"verdict": "PASS"}),
            sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep), lease_factory=FakeLease,
            fault_exerciser=lambda dep: {"synthetic": True})
    assert seen == [record["failed_unit"]["campaign_id"]]
    stop2 = json.loads((launch2["out"] / "STOP.json").read_text(encoding="utf-8"))
    assert stop2["recovery"]["reused_campaign_ids"] == record["campaigns_done"]
    assert stop2["recovery"]["new_campaign_ids"] == []

def test_production_r7_seal_refuses_symlinked_sums_file(tmp_path):
    root = tmp_path / "seal-root"
    root.mkdir()
    (root / "record.json").write_text("{}\n", encoding="utf-8")
    outside = tmp_path / "outside.txt"
    outside.write_text("keep me\n", encoding="utf-8")
    (root / "SHA256SUMS").symlink_to(outside)
    with pytest.raises(T.D3CTreeError, match="symlinked sums"):
        T.seal(root)
    assert outside.read_text(encoding="utf-8") == "keep me\n"


def test_production_r7_dispatch_gate_freeze_resume_owner_loss_and_health(tmp_path):
    out = tmp_path / "attempt-01"
    out.mkdir()
    marker = PX._heartbeat_freeze_marker_path(out)
    events: list[dict] = []
    gate = PX._DispatchGate(out, events=events)
    gate.wait_ready()
    assert events == []

    def marker_payload(wrapper_pid: int) -> dict:
        return {"schema": "d3c_heartbeat_freeze/v1", "reason": "heartbeat_failure",
                "wrapper_pid": wrapper_pid, "driver_pid": os.getpid(),
                "written_utc": "2026-12-15T18:00:00Z"}

    marker.write_text(json.dumps(marker_payload(os.getpid())), encoding="utf-8")
    times: dict[str, float] = {}
    def remover():
        time.sleep(0.25)
        times["removed"] = time.monotonic()
        marker.unlink()
    threading.Thread(target=remover, daemon=True).start()
    start = time.monotonic()
    gate.wait_ready()
    end = time.monotonic()
    assert end - start >= 0.2 and end >= times["removed"]
    assert [row["event"] for row in events] == ["heartbeat_freeze", "heartbeat_resume"]
    # A marker whose wrapper is gone must not wait forever; it seals a
    # structured allowlisted loss.
    marker.write_text(json.dumps(marker_payload(99999999)), encoding="utf-8")
    with pytest.raises(PX.StructuredDriverLoss) as excinfo:
        PX._DispatchGate(out).wait_ready()
    assert excinfo.value.structured_loss_type == PX.SIGNAL_LOSS_TYPE
    assert excinfo.value.structured_evidence["reason"] == "wrapper_gone_during_freeze"
    marker.unlink()
    # Malformed marker fails closed instead of blocking forever.
    marker.write_text("{}", encoding="utf-8")
    with pytest.raises(PX.ProductionStop, match="freeze marker is malformed"):
        PX._DispatchGate(out).wait_ready()
    marker.unlink()
    # A dangling or live symlinked marker is malformed (STOP), never a busy wait.
    marker.symlink_to(tmp_path / "missing-freeze-target.json")
    with pytest.raises(PX.ProductionStop, match="freeze marker is malformed"):
        PX._DispatchGate(out).wait_ready()
    marker.unlink()
    target = tmp_path / "freeze-target.json"
    target.write_text(json.dumps(marker_payload(os.getpid())), encoding="utf-8")
    marker.symlink_to(target)
    with pytest.raises(PX.ProductionStop, match="freeze marker is malformed"):
        PX._DispatchGate(out).wait_ready()
    marker.unlink()
    class Guard:
        def __init__(self): self.calls = []
        def check_health(self, *, require_armed):
            self.calls.append(require_armed)
            return {}
    guard = Guard()
    PX._DispatchGate(out, release_guard=guard).wait_ready()
    assert guard.calls == [True]
    class FailingGuard:
        def check_health(self, *, require_armed):
            raise PX.ProductionStop("live watchdog health identity changed")
    with pytest.raises(PX.ProductionStop, match="health identity changed"):
        PX._DispatchGate(out, release_guard=FailingGuard()).wait_ready()
    # A freeze that starts while the blocking health check is in flight must be
    # re-read before dispatch; after resume the gate takes a fresh health check
    # and still returns with the marker cleared.
    class FreezeDuringHealthGuard:
        def __init__(self):
            self.calls = 0
            self.cleared_at = None
        def check_health(self, *, require_armed):
            self.calls += 1
            if self.calls == 1:
                marker.write_text(json.dumps(marker_payload(os.getpid())), encoding="utf-8")
                def clear():
                    self.cleared_at = time.monotonic()
                    marker.unlink()
                threading.Timer(0.15, clear).start()
            return {}
    fresh_events: list[dict] = []
    fresh_guard = FreezeDuringHealthGuard()
    started = time.monotonic()
    PX._DispatchGate(out, release_guard=fresh_guard, events=fresh_events).wait_ready()
    finished = time.monotonic()
    assert fresh_guard.calls == 2
    assert fresh_guard.cleared_at is not None and finished >= fresh_guard.cleared_at
    assert finished - started >= 0.1
    assert not marker.exists()
    assert [row["event"] for row in fresh_events] == ["heartbeat_freeze", "heartbeat_resume"]


def test_production_r7_audit_runner_gates_consecutive_seeds_and_monitor_start(tmp_path):
    world = _world(tmp_path)
    spec = world["spec"]
    runtime = world["runtime"]
    out = tmp_path / "attempt-01"
    out.mkdir()
    marker = PX._heartbeat_freeze_marker_path(out)
    events: list[dict] = []
    gate = PX._DispatchGate(out, events=events)
    payload = {"schema": "d3c_heartbeat_freeze/v1", "reason": "heartbeat_failure",
               "wrapper_pid": os.getpid(), "driver_pid": os.getpid(),
               "written_utc": "2026-12-15T18:00:00Z"}
    entries: list[tuple[str, bool, float]] = []
    cleared: dict[str, float] = {}

    def freeze(hold: float = 0.15):
        marker.write_text(json.dumps(payload), encoding="utf-8")
        def remover():
            time.sleep(hold)
            cleared[str(len(entries))] = time.monotonic()
            marker.unlink(missing_ok=True)
        threading.Thread(target=remover, daemon=True).start()

    monitor_starts = {"count": 0}

    class FakeMonitor:
        foreign_seen = False
        foreign_samples: list = []
        errors: list = []
        samples = 0
        sidecar_peak_memory_mib = 0
        def sample(self):
            self.samples += 1
        def start(self):
            monitor_starts["count"] += 1
            if monitor_starts["count"] == 1:
                freeze()  # freeze begins inside the blocking monitor setup
        def stop(self):
            return None
        def record(self, run_id, start_s, end_s):
            return {"run_id": run_id, "start_s": start_s, "end_s": end_s,
                    "duration_s": end_s - start_s, "samples": self.samples,
                    "foreign_seen": False, "peak_foreign_count": 0,
                    "peak_foreign_memory_mib": 0, "foreign_samples": [],
                    "foreign_sample_times_s": [], "card_to_itself": True,
                    "campaign_card_to_itself": True, "unknown_memory_samples": 0,
                    "sidecar_peak_memory_mib": 0, "retry_count": 0,
                    "retry_errors": [], "errors": []}

    class Base:
        def run(self, run_id, limits, **kwargs):
            entries.append((run_id, marker.exists(), time.monotonic()))
            if run_id == "audit-0":
                freeze()  # freeze during in-flight seed 0; seed 1 must wait
            return SimpleNamespace(
                run_dir=None,
                outcome=SimpleNamespace(kind="ok", reason="ok", value=0.5),
                record={"process": {"timed_out": False}})

    records: list = []
    state = {"shared_resource_loss": False, "infrastructure_failure": False}
    campaign_state = {"card_to_itself": True, "foreign_seen": False, "runs_seen": 0}
    runner = PX._MonitoredAuditRunner(
        Base(), spec=spec, runtime=runtime, node="mlab_cifar10", arm="A0", seed=71001,
        audit_dir=tmp_path / "audit", audit_records=records, state=state,
        monitor_factory=lambda *a, **k: FakeMonitor(), campaign_state=campaign_state,
        dispatch_gate=gate)
    runner.run("audit-0", None, train_seed=71001, split_seed=71001)
    runner.run("audit-1", None, train_seed=71002, split_seed=71002)
    assert [row[0] for row in entries] == ["audit-0", "audit-1"]
    assert all(not row[1] for row in entries)
    assert entries[0][2] >= cleared["0"]
    assert entries[1][2] >= cleared["1"]
    assert [row["event"] for row in events] == [
        "heartbeat_freeze", "heartbeat_resume", "heartbeat_freeze", "heartbeat_resume"]


def test_production_r7_factory_gates_manager_worker_and_verification_dispatch(tmp_path, monkeypatch):
    world = _world(tmp_path)
    launch = _full_launch(tmp_path, world)
    spec = launch["spec"]
    runtime = launch["runtime"]
    out = tmp_path / "campaign-out"
    out.mkdir()
    marker = PX._heartbeat_freeze_marker_path(out)
    events: list[dict] = []
    gate = PX._DispatchGate(out, events=events)
    started = time.monotonic()
    cleared: list[float] = []
    entries: list[tuple[str, str, bool, float]] = []
    freeze_count = {"n": 0}

    def freeze(hold: float = 0.15):
        marker.write_text(json.dumps({
            "schema": "d3c_heartbeat_freeze/v1", "reason": "heartbeat_failure",
            "wrapper_pid": os.getpid(), "driver_pid": os.getpid(),
            "written_utc": "2026-12-15T18:00:00Z"}), encoding="utf-8")
        freeze_count["n"] += 1
        def remover():
            time.sleep(hold)
            cleared.append(time.monotonic())
            marker.unlink(missing_ok=True)
        threading.Thread(target=remover, daemon=True).start()

    # Freeze active before the campaign's first manager call.
    freeze()
    expected_pin = {"frozen.py": "h" * 64}
    chat_calls: list[tuple[dict, bool, float]] = []

    class FakeChat:
        def __init__(self, base_url):
            self.base_url = base_url
        def __call__(self, payload):
            chat_calls.append((dict(payload), marker.exists(), time.monotonic()))
            return {"content": "{}"}

    class FakeWorkingCopyRunner:
        def __init__(self, spec_obj, tree, runs_root, *, frozen_pin=None, protect_paths=None):
            self.node_root = Path(tree)
        def run(self, run_id, limits, **kwargs):
            entries.append(("run", run_id, marker.exists(), time.monotonic()))
            if run_id == "worker-1":
                freeze()  # in-flight worker finishes; verification must wait
            return SimpleNamespace(
                run_dir=None,
                outcome=SimpleNamespace(kind="ok", reason="ok", value=0.5),
                record={"executed": False, "process": {"timed_out": False}})

    monitor_starts = {"n": 0}
    class FakeMonitor:
        def __init__(self, *args, **kwargs):
            self.foreign_seen = False
            self.foreign_samples = []
            self.errors = []
            self.samples = 0
            self.sidecar_peak_memory_mib = 0
        def start(self):
            monitor_starts["n"] += 1
            if monitor_starts["n"] == 1:
                freeze()  # freeze begins inside monitor.start before the worker launch
            self.samples = 1
        def stop(self):
            return None
        def record(self, run_id, start_s, end_s):
            return {"run_id": run_id, "start_s": start_s, "end_s": end_s,
                    "duration_s": end_s - start_s, "samples": 1,
                    "foreign_seen": False, "peak_foreign_count": 0,
                    "peak_foreign_memory_mib": 0, "foreign_samples": [],
                    "foreign_sample_times_s": [], "card_to_itself": True,
                    "campaign_card_to_itself": True, "unknown_memory_samples": 0,
                    "sidecar_peak_memory_mib": 0, "retry_count": 0,
                    "retry_errors": [], "errors": []}

    class V2DiffManager:
        def __init__(self, chat, *args, **kwargs):
            self.chat = chat
        def __call__(self, payload):
            return self.chat(payload)

    class CampaignMod:
        @staticmethod
        def run_v2_diff_campaign(node_spec, node_dir, runs_root, manager, limits, budget, **kwargs):
            manager({"proposal": True})
            entries.append(("manager", "call", marker.exists(), time.monotonic()))
            runner = kwargs["runner_factory"](
                spec, tmp_path / "execution-tree", runs_root, frozen_pin=expected_pin)
            runner.run("worker-1", None, train_seed=1, split_seed=1)
            runner.run("verify-0", None, train_seed=2, split_seed=2)
            return {}

    class NodeSpec:
        def __init__(self, name):
            self.raw_sha256 = spec.node_spec_sha256[name]
            self.frozen_paths = []
        def to_base_node_spec(self):
            return {}

    class TrackGNodeSpec:
        @classmethod
        def from_mapping(cls, payload):
            return NodeSpec(payload["name"])

    class ResourceLimits:
        def __init__(self, **kwargs):
            self.kwargs = kwargs

    node_mod = types.ModuleType("node_mod")
    node_mod.TrackGNodeSpec = TrackGNodeSpec
    runner_mod = types.ModuleType("runner_mod")
    runner_mod.WorkingCopyRunner = FakeWorkingCopyRunner
    runner_mod.ResourceLimits = ResourceLimits
    manager_mod = types.ModuleType("manager_mod")
    manager_mod.V2DiffManager = V2DiffManager
    campaign_mod = types.ModuleType("campaign_mod")
    campaign_mod.run_v2_diff_campaign = CampaignMod.run_v2_diff_campaign

    isolation = types.ModuleType("isolation")
    isolation.frozen_file_hashes = lambda node_dir, paths: dict(expected_pin)
    outcome_mod = types.ModuleType("outcome")
    diff_support = types.ModuleType("diff_support")
    diff_support.code_state_hashes = lambda *a, **k: ("hash", None)
    trackg = types.ModuleType("autoresearch.trackg")
    trackg.isolation = isolation
    trackg.outcome = outcome_mod
    autoresearch = types.ModuleType("autoresearch")
    autoresearch.trackg = trackg
    for name, module in (
            ("autoresearch", autoresearch), ("autoresearch.trackg", trackg),
            ("autoresearch.trackg.isolation", isolation),
            ("autoresearch.trackg.outcome", outcome_mod),
            ("autoresearch.trackg.diff_support", diff_support)):
        monkeypatch.setitem(sys.modules, name, module)
    monkeypatch.setattr(PX, "_load_production_harness",
                        lambda rt: (tmp_path / "harness", campaign_mod, manager_mod,
                                    node_mod, runner_mod))
    monkeypatch.setattr(PX, "validate_production_runtime_files", lambda *a, **k: {})
    monkeypatch.setattr(PX, "validate_node_roots", lambda *a, **k: {})
    monkeypatch.setattr(PX.subprocess, "check_output",
                        lambda *a, **k: spec.harness_commit + "\n")
    monkeypatch.setattr(PX, "load_production_deployment",
                        lambda *a, **k: (SimpleNamespace(digest=spec.pins["a5_model"]),
                                         SimpleNamespace(), {"noise": {}}))
    monkeypatch.setattr(PX, "NoReadTimeoutChat", FakeChat)
    monkeypatch.setattr(PX.S, "_CoTenancyMonitor", FakeMonitor)
    from r1.c3 import d3c_sidecar as sidecar_mod
    from r1.c3.d3 import adapter as adapter_mod
    prior = SimpleNamespace(digest="prior")
    monkeypatch.setattr(sidecar_mod, "make_prior", lambda *a, **k: prior)
    monkeypatch.setattr(adapter_mod, "build_prior", lambda *a, **k: prior)
    factory = PX.build_production_campaign_factory(
        spec, runtime, out, sidecar_url=runtime["sidecar_url"],
        sidecar_state={"pid": None, "forecast_active": False},
        deployment=SimpleNamespace(digest=spec.pins["a5_model"]), dispatch_gate=gate)
    node = spec.nodes[0]
    seed = spec.instance_seeds[node][0]
    campaign = factory("A0", node, seed)
    campaign(runs_root=tmp_path / "runs", record_gate=lambda record: None)
    # One manager call, one worker run and one verification run; each launched
    # only after its preceding freeze cleared and never with the marker present.
    assert [entry[0:2] for entry in entries] == [
        ("manager", "call"), ("run", "worker-1"), ("run", "verify-0")]
    assert len(chat_calls) == 1
    assert all(not entry[2] for entry in entries)
    assert chat_calls[0][1] is False
    assert len(cleared) >= 3
    assert chat_calls[0][2] >= cleared[0]
    assert entries[1][3] >= cleared[1]
    assert entries[2][3] >= cleared[2]
    assert not marker.exists()
    assert [row["event"] for row in events] == [
        "heartbeat_freeze", "heartbeat_resume"] * 3


def test_production_r7_audit_runner_calls_dispatch_gate_before_run(tmp_path):
    world = _world(tmp_path)
    spec = world["spec"]
    runtime = world["runtime"]
    calls: list[str] = []
    class Gate:
        def wait_ready(self): calls.append("gate")
    class Base:
        def run(self, run_id, limits, **kwargs):
            calls.append("run")
            return SimpleNamespace(
                run_dir=None,
                outcome=SimpleNamespace(kind="ok", reason="ok", value=0.5),
                record={"process": {"timed_out": False}})
    class Monitor:
        foreign_seen = False
        foreign_samples: list = []
        errors: list = []
        samples = 0
        sidecar_peak_memory_mib = 0
        def sample(self): self.samples += 1
        def start(self): return None
        def stop(self): return None
        def record(self, run_id, start_s, end_s):
            return {"run_id": run_id, "card_to_itself": True,
                    "campaign_card_to_itself": True, "foreign_seen": False,
                    "samples": 1, "foreign_samples": [], "errors": []}
    records: list = []
    state = {"shared_resource_loss": False, "infrastructure_failure": False}
    campaign_state = {"card_to_itself": True, "foreign_seen": False, "runs_seen": 0}
    runner = PX._MonitoredAuditRunner(
        Base(), spec=spec, runtime=runtime, node="mlab_cifar10", arm="A0", seed=71001,
        audit_dir=tmp_path / "audit", audit_records=records, state=state,
        monitor_factory=lambda *a, **k: Monitor(), campaign_state=campaign_state,
        dispatch_gate=Gate())
    runner.run("audit-0", None, train_seed=71001, split_seed=71001)
    assert calls == ["gate", "run"]


def test_production_r7_marker_freeze_mid_campaign_blocks_run_and_records_resume(tmp_path):
    world = _world(tmp_path)
    launch = _full_launch(tmp_path, world)
    out = launch["out"]
    marker = PX._heartbeat_freeze_marker_path(out)
    class FakeLease:
        def __init__(self, paths): self.paths, self.fds = list(paths), []
        def acquire(self): self.fds = [1]; return self
        def release(self): self.fds = []
    class FakeSidecar:
        pid = 4242
        def __init__(self, runtime, deployment, log_path=None): pass
        def start(self): return self
        def wait_healthy(self): return True
        def stop(self): return None
    class ManagerTransportStop(Exception):
        pass
    times: dict[str, float] = {}
    calls: list[str] = []
    def factory(arm, node, seed):
        def run(*, runs_root, record_gate):
            gate = factory.dispatch_gate
            gate.wait_ready()
            calls.append("run1")
            times["run1"] = time.monotonic()
            marker.write_text(json.dumps({
                "schema": "d3c_heartbeat_freeze/v1", "reason": "heartbeat_failure",
                "wrapper_pid": os.getpid(), "driver_pid": os.getpid(),
                "written_utc": "2026-12-15T18:00:00Z"}), encoding="utf-8")
            def remover():
                time.sleep(0.25)
                times["removed"] = time.monotonic()
                marker.unlink()
            threading.Thread(target=remover, daemon=True).start()
            gate.wait_ready()
            calls.append("run2")
            times["run2"] = time.monotonic()
            raise ManagerTransportStop("manager transport failed after resume")
        return run
    factory.code_state_hasher = PX._gate_a_hasher
    factory.forecast_intervals = []
    factory.worker_intervals = []
    factory.proposer_intervals = []
    factory.co_tenancy_records = []
    factory.campaign_flags = {}
    factory.shared_resource_loss_state = {
        "shared_resource_loss": False, "infrastructure_failure": False,
        "sidecar_peak_memory_mib": 0, "resource_classifications": []}
    with pytest.raises(PX.ProductionStop):
        PX.run_production(
            launch["note_path"], launch["note_sha256"], launch["launch_path"],
            launch["runtime_path"], out, binding_path=launch["binding_path"],
            binding_sha256=launch["binding_sha256"], campaign_factory=factory,
            admission_factory=lambda *args: (PX._gate_a_admission(args[1]), {"verdict": "PASS"}),
            sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep), lease_factory=FakeLease,
            fault_exerciser=lambda dep: {"synthetic": True})
    assert calls == ["run1", "run2"]
    assert times["run2"] - times["run1"] >= 0.2
    assert times["run2"] >= times["removed"]
    stop = json.loads((out / "STOP.json").read_text(encoding="utf-8"))
    assert [row["event"] for row in stop["heartbeat_freeze_events"]] == [
        "heartbeat_freeze", "heartbeat_resume"]


def test_production_r7_real_two_stop_escalation_gate_end_to_end(tmp_path):
    class FakeLease:
        def __init__(self, paths): self.paths, self.fds = list(paths), []
        def acquire(self): self.fds = [1]; return self
        def release(self): self.fds = []
    class FakeSidecar:
        pid = 4242
        def __init__(self, runtime, deployment, log_path=None): pass
        def start(self): return self
        def wait_healthy(self): return True
        def stop(self): return None
    class ManagerTransportStop(Exception):
        pass

    def make_factory(fail: bool, seen: list[str] | None = None):
        def factory(arm, node, seed):
            def run(*, runs_root, record_gate):
                if seen is not None:
                    seen.append(R.campaign_id(factory.spec, arm, node, seed))
                if fail:
                    raise ManagerTransportStop("manager transport failed before dispatch")
                raise RuntimeError("stop after real escalation precheck")
            return run
        factory.code_state_hasher = PX._gate_a_hasher
        factory.forecast_intervals = []
        factory.worker_intervals = []
        factory.proposer_intervals = []
        factory.co_tenancy_records = []
        factory.campaign_flags = {}
        factory.shared_resource_loss_state = {
            "shared_resource_loss": False, "infrastructure_failure": False,
            "sidecar_peak_memory_mib": 0, "resource_classifications": []}
        return factory

    def prior_row(attempt: int, launch_obj: dict) -> dict:
        spec = launch_obj["spec"]
        return {"attempt": attempt, "launch_id": spec.launch_id,
                "root": str(launch_obj["out"].resolve()),
                "paper_commit": spec.paper_commit,
                "seal_sha256": _sha_file(launch_obj["out"] / "SHA256SUMS"),
                "worker_host": spec.worker["host"],
                "worker_gpu_uuid": spec.worker["gpu_uuid"], "gpu_model": GPU_MODEL}

    world1 = _world(tmp_path / "a1", attempt="attempt-01")
    launch1 = _full_launch(tmp_path / "a1", world1)
    factory1 = make_factory(True)
    factory1.spec = launch1["spec"]
    with pytest.raises(PX.ProductionStop):
        PX.run_production(
            launch1["note_path"], launch1["note_sha256"], launch1["launch_path"],
            launch1["runtime_path"], launch1["out"], binding_path=launch1["binding_path"],
            binding_sha256=launch1["binding_sha256"], campaign_factory=factory1,
            admission_factory=lambda *args: (PX._gate_a_admission(args[1]), {"verdict": "PASS"}),
            sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep), lease_factory=FakeLease,
            fault_exerciser=lambda dep: {"synthetic": True})
    stop1 = json.loads((launch1["out"] / "STOP.json").read_text(encoding="utf-8"))
    failed_campaign = stop1["failed_unit"]["campaign_id"]
    assert failed_campaign == "d3c:A0:mlab_cifar10__s71001"

    prior2 = {"schema": PX.PRIOR_ATTEMPTS_SCHEMA, "current_attempt": 2,
              "attempts": [prior_row(1, launch1)]}
    world2 = _world(tmp_path / "a2", attempt="attempt-02")
    launch2 = _full_launch(tmp_path / "a2", world2, attempt_override=2,
                           prior_attempts_payload=prior2)
    factory2 = make_factory(True)
    factory2.spec = launch2["spec"]
    with pytest.raises(PX.ProductionStop):
        PX.run_production(
            launch2["note_path"], launch2["note_sha256"], launch2["launch_path"],
            launch2["runtime_path"], launch2["out"], binding_path=launch2["binding_path"],
            binding_sha256=launch2["binding_sha256"], campaign_factory=factory2,
            admission_factory=lambda *args: (PX._gate_a_admission(args[1]), {"verdict": "PASS"}),
            sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep), lease_factory=FakeLease,
            fault_exerciser=lambda dep: {"synthetic": True})
    stop2 = json.loads((launch2["out"] / "STOP.json").read_text(encoding="utf-8"))
    assert stop2["failed_unit"]["campaign_id"] == failed_campaign

    prior3 = {"schema": PX.PRIOR_ATTEMPTS_SCHEMA, "current_attempt": 3,
              "attempts": [prior_row(1, launch1), prior_row(2, launch2)]}
    world3 = _world(tmp_path / "a3", attempt="attempt-03")
    launch3 = _full_launch(tmp_path / "a3", world3, attempt_override=3,
                           prior_attempts_payload=prior3)
    seen3: list[str] = []
    factory3 = make_factory(False, seen=seen3)
    factory3.spec = launch3["spec"]
    with pytest.raises(PX.ProductionStop, match="second loss on the same unit"):
        PX.run_production(
            launch3["note_path"], launch3["note_sha256"], launch3["launch_path"],
            launch3["runtime_path"], launch3["out"], binding_path=launch3["binding_path"],
            binding_sha256=launch3["binding_sha256"], campaign_factory=factory3,
            admission_factory=lambda *args: (PX._gate_a_admission(args[1]), {"verdict": "PASS"}),
            sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep), lease_factory=FakeLease,
            fault_exerciser=lambda dep: {"synthetic": True})
    assert not launch3["out"].exists() and seen3 == []

    escalation = {
        "schema": PX.ESCALATION_SCHEMA, "campaign_id": failed_campaign, "prior_losses": 2,
        "authorized_attempt": 3, "note_sha256": launch3["note_sha256"],
        "signed_by": "Paper B Coordinator", "signed_utc": "2026-12-15T18:00:00Z",
        "reason": "second loss on the same campaign after reconciliation",
        "evidence": "two preserved STOP records",
    }
    esc_path, esc_sha = _write_json(tmp_path / "a3" / "escalation.json", escalation)
    with_esc = dict(prior3)
    with_esc["recovery_escalations"] = [{"path": str(esc_path), "sha256": esc_sha}]
    prior_path = tmp_path / "a3" / "prior-attempts.json"
    prior_path.write_text(json.dumps(with_esc, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    binding_payload = dict(launch3["binding"])
    binding_payload["prior_attempts_sha256"] = _sha_file(prior_path)
    binding_path = tmp_path / "a3" / "binding.md"
    binding_path.write_text("# Synthetic production launch binding\n\n```json\n" +
                            json.dumps(binding_payload, indent=1, sort_keys=True) +
                            "\n```\n", encoding="utf-8")
    launch3["binding_sha256"] = _sha_file(binding_path)
    launch3["binding"] = S.load_launch_binding(
        binding_path, launch3["binding_sha256"], launch3["note_sha256"])
    with pytest.raises(PX.ProductionStop, match="stop after real escalation precheck"):
        PX.run_production(
            launch3["note_path"], launch3["note_sha256"], launch3["launch_path"],
            launch3["runtime_path"], launch3["out"], binding_path=launch3["binding_path"],
            binding_sha256=launch3["binding_sha256"], campaign_factory=factory3,
            admission_factory=lambda *args: (PX._gate_a_admission(args[1]), {"verdict": "PASS"}),
            sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep), lease_factory=FakeLease,
            fault_exerciser=lambda dep: {"synthetic": True})
    assert seen3 == [failed_campaign]
    stop3 = json.loads((launch3["out"] / "STOP.json").read_text(encoding="utf-8"))
    assert stop3["recovery"]["escalation_record_sha256"] == esc_sha


def test_production_r7_remote_watchdog_paths_not_local_and_token_never_hashed(tmp_path, monkeypatch):
    world = _world(tmp_path)
    info = _enable_full_production_argv(tmp_path, world)
    launch = _full_launch(tmp_path, world)
    runtime = launch["runtime"]
    spec = launch["spec"]
    materials = {
        "note": launch["note_path"], "binding": launch["binding_path"],
        "launch": launch["launch_path"], "runtime": launch["runtime_path"]}
    digests = {str(Path(path).resolve()): _sha_file(path) for path in materials.values()}
    # A remote TASL-7 proposer dir that does not exist on this desk host is
    # accepted when the bound TASL-7 attestation matches it (not local-checked).
    remote_missing = "/tasl7-only/absent-proposer-dir"
    changed = json.loads(json.dumps(runtime))
    argv = changed["pinned_argv"]["watchdog"]
    argv[argv.index(str(info["proposer_dir"]))] = remote_missing
    changed["watchdog"]["watchdog_argv"] = list(argv)
    att_path = Path(changed["watchdog_attestation_path"])
    att_original = att_path.read_bytes()
    try:
        att = json.loads(att_original.decode("utf-8"))
        att["argv"] = list(argv)
        att["proposer_dir"] = remote_missing
        att_path.write_text(json.dumps(att, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        changed["watchdog_attestation_sha256"] = _sha_file(att_path)
        assert not Path(remote_missing).exists()
        walk = PX.walk_production_paths(
            changed, launch["binding"], spec=spec, out_root=launch["out"],
            launch_materials=materials, launch_material_digests=digests)
        assert walk["paths_checked"] > 0
    finally:
        att_path.write_bytes(att_original)
    # A private token path listed in argv_file_pins is rejected before hashing.
    bad = json.loads(json.dumps(runtime))
    token_path = str(info["wrapper_token"])
    bad["argv_file_pins"][token_path] = _sha_file(info["wrapper_token"])
    seen_paths: list[str] = []
    original_sha = PX._sha_file
    def tracking_sha(path):
        seen_paths.append(str(Path(path).resolve()))
        return original_sha(path)
    monkeypatch.setattr(PX, "_sha_file", tracking_sha)
    with pytest.raises(PX.ProductionStop, match="never be hashed|must be validated"):
        PX.walk_production_paths(
            bad, launch["binding"], spec=spec, out_root=launch["out"],
            launch_materials=materials, launch_material_digests=digests)
    assert token_path not in [str(Path(p).resolve()) for p in seen_paths]

def test_production_r7_reconciliation_accepts_ancestor_note_and_harness_supersession(tmp_path):
    world = _world(tmp_path)
    launch = _full_launch(tmp_path, world)
    note = dict(launch["note"])
    binding = dict(launch["binding"])
    unrelated = tmp_path / "unrelated"
    unrelated.mkdir()
    parent_commit = subprocess.check_output(
        ["git", "-C", str(REPO), "rev-parse", "HEAD~1"], text=True).strip()
    ancestor_note = dict(note)
    ancestor_note["paper_commit"] = parent_commit
    with pytest.raises(PX.ProductionStop, match="fresh-attempt-root declaration"):
        PX.reconcile_attempt_root(
            unrelated, launch["spec"], operator="operator-a", evidence="ancestor note",
            binding=binding, note=ancestor_note, note_digest=launch["note_sha256"],
            launch_spec_sha256=launch["launch_sha256"])
    bad_note = dict(note)
    bad_note["paper_commit"] = "f" * 40
    with pytest.raises(PX.ProductionStop, match="paper commit is not an ancestor"):
        PX.reconcile_attempt_root(
            unrelated, launch["spec"], operator="operator-a", evidence="bad ancestor",
            binding=binding, note=bad_note, note_digest=launch["note_sha256"],
            launch_spec_sha256=launch["launch_sha256"])
    old_harness = "d" * 40
    sup_binding = dict(binding)
    sup_binding["pin_supersessions"] = {
        "harness_commit": [{"from_sha256": old_harness,
                            "to_sha256": launch["spec"].harness_commit,
                            "plan_row": "R1-D3C-ROUTE1-SUPERSESSION"}]}
    sup_note = dict(note)
    sup_note["harness_commit"] = old_harness
    with pytest.raises(PX.ProductionStop, match="fresh-attempt-root declaration"):
        PX.reconcile_attempt_root(
            unrelated, launch["spec"], operator="operator-a", evidence="harness chain",
            binding=sup_binding, note=sup_note, note_digest=launch["note_sha256"],
            launch_spec_sha256=launch["launch_sha256"])
    no_sup_note = dict(note)
    no_sup_note["harness_commit"] = old_harness
    with pytest.raises(PX.ProductionStop, match="without a recorded supersession"):
        PX.reconcile_attempt_root(
            unrelated, launch["spec"], operator="operator-a", evidence="no chain",
            binding=binding, note=no_sup_note, note_digest=launch["note_sha256"],
            launch_spec_sha256=launch["launch_sha256"])
    # R16 m2: a recorded harness chain is checked even when the note and spec
    # name the same harness commit; a chain that starts elsewhere is rejected.
    equal_note = dict(note)
    equal_note["harness_commit"] = launch["spec"].harness_commit
    wrong_from = dict(binding)
    wrong_from["pin_supersessions"] = {
        "harness_commit": [{"from_sha256": "c" * 40,
                            "to_sha256": launch["spec"].harness_commit,
                            "plan_row": "R1-D3C-ROUTE1-SUPERSESSION"}]}
    with pytest.raises(PX.ProductionStop, match="without a recorded supersession"):
        PX.reconcile_attempt_root(
            unrelated, launch["spec"], operator="operator-a", evidence="wrong chain start",
            binding=wrong_from, note=equal_note, note_digest=launch["note_sha256"],
            launch_spec_sha256=launch["launch_sha256"])
    # A gapped chain is malformed and refused.
    gapped = dict(sup_binding)
    gapped["pin_supersessions"] = {
        "harness_commit": [
            {"from_sha256": old_harness, "to_sha256": "a" * 40,
             "plan_row": "R1-D3C-ROUTE1-SUPERSESSION"},
            {"from_sha256": "b" * 40, "to_sha256": launch["spec"].harness_commit,
             "plan_row": "R1-D3C-ROUTE1-SUPERSESSION"}]}
    with pytest.raises(PX.ProductionStop, match="linear chain|gap|branch"):
        PX.reconcile_attempt_root(
            unrelated, launch["spec"], operator="operator-a", evidence="gapped chain",
            binding=gapped, note=sup_note, note_digest=launch["note_sha256"],
            launch_spec_sha256=launch["launch_sha256"])
    # When a harness checkout is supplied, ancestry of every chain link is
    # verified like effective_harness_commit; a synthetic non-ancestor refuses.
    with pytest.raises(PX.ProductionStop, match="descendant|not a descendant"):
        PX.reconcile_attempt_root(
            unrelated, launch["spec"], operator="operator-a", evidence="bad ancestry",
            binding=sup_binding, note=sup_note, note_digest=launch["note_sha256"],
            launch_spec_sha256=launch["launch_sha256"], harness_root=REPO)


def test_production_r7_reconciliation_rejects_root_symlinks_and_replaces_torn_seal(tmp_path):
    world = _world(tmp_path / "world")
    launch = _full_launch(tmp_path / "world", world)
    out = launch["out"]
    out.mkdir()
    note_digest = launch["note_sha256"]
    launch_sha = launch["launch_sha256"]
    args = dict(operator="operator-a", evidence="root entries",
                binding=launch["binding"], note=launch["note"],
                note_digest=note_digest, launch_spec_sha256=launch_sha,
                now=datetime(2026, 12, 15, 18, 0, tzinfo=timezone.utc))
    outside = tmp_path / "outside.txt"
    outside.write_text("keep me\n", encoding="utf-8")
    (out / "SHA256SUMS").symlink_to(outside)
    with pytest.raises(PX.ProductionStop, match="unexpected symlink"):
        PX.reconcile_attempt_root(out, launch["spec"], **args)
    assert outside.read_text(encoding="utf-8") == "keep me\n"
    assert not (out / "RECONCILIATION.json").exists()
    (out / "SHA256SUMS").unlink()
    (out / "unexpected.bin").write_text("x\n", encoding="utf-8")
    with pytest.raises(PX.ProductionStop, match="unexpected entry"):
        PX.reconcile_attempt_root(out, launch["spec"], **args)
    (out / "unexpected.bin").unlink()
    # A torn SHA256SUMS from an interrupted seal is tolerated and replaced by
    # the new reconciliation seal; an orphan progress temp is skipped.
    (out / "SHA256SUMS").write_text("torn partial\n", encoding="utf-8")
    (out / "progress").mkdir()
    (out / "progress" / ".000.json.tmp-999").write_text("partial\n", encoding="utf-8")
    result = PX.reconcile_attempt_root(out, launch["spec"], **args)
    assert result["reconciliation"]["campaigns_done"] == []
    assert result["reconciliation"]["failed_unit"]["campaign_id"]
    assert (out / "RECONCILIATION.json").is_file()
    assert "torn partial" not in (out / "SHA256SUMS").read_text(encoding="utf-8")
    T.verify_seal(out, required=("RECONCILIATION.json",))

def test_production_r18_structured_health_stop_and_recovery_proceeds(tmp_path):
    class FakeLease:
        def __init__(self, paths): self.paths, self.fds = list(paths), []
        def acquire(self): self.fds = [1]; return self
        def release(self): self.fds = []
    class FakeSidecar:
        pid = 4242
        def __init__(self, runtime, deployment, log_path=None): pass
        def start(self): return self
        def wait_healthy(self): return True
        def stop(self): return None

    def make_factory(seen=None, *, failure=None):
        def factory(arm, node, seed):
            def run(*, runs_root, record_gate):
                if seen is not None:
                    seen.append(R.campaign_id(factory.spec, arm, node, seed))
                if failure is not None:
                    raise failure
                raise RuntimeError("stop after structured recovery precheck")
            return run
        factory.code_state_hasher = PX._gate_a_hasher
        factory.forecast_intervals = []
        factory.worker_intervals = []
        factory.proposer_intervals = []
        factory.co_tenancy_records = []
        factory.campaign_flags = {}
        factory.shared_resource_loss_state = {
            "shared_resource_loss": False, "infrastructure_failure": False,
            "sidecar_peak_memory_mib": 0, "resource_classifications": []}
        return factory

    world1 = _world(tmp_path / "attempt1", attempt="attempt-01")
    launch1 = _full_launch(tmp_path / "attempt1", world1)
    spec = launch1["spec"]
    factory1 = make_factory(failure=PX.StructuredDriverLoss(
        "confirmed_lost_connection",
        "the release watchdog /health failed: connection refused",
        evidence={"watchdog_endpoint": "/health", "error_type": "ConnectionRefusedError"}))
    with pytest.raises(PX.ProductionStop, match="/health failed"):
        PX.run_production(
            launch1["note_path"], launch1["note_sha256"], launch1["launch_path"],
            launch1["runtime_path"], launch1["out"], binding_path=launch1["binding_path"],
            binding_sha256=launch1["binding_sha256"], campaign_factory=factory1,
            admission_factory=lambda *args: (PX._gate_a_admission(args[1]), {"verdict": "PASS"}),
            sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep), lease_factory=FakeLease,
            fault_exerciser=lambda dep: {"synthetic": True})
    stop1 = json.loads((launch1["out"] / "STOP.json").read_text(encoding="utf-8"))
    assert stop1["loss_type"] == "confirmed_lost_connection"
    assert stop1["loss_source"] == "structured"
    assert stop1["failed_unit"]["campaign_id"] == "d3c:A0:mlab_cifar10__s71001"
    assert stop1["campaigns_done"] == []
    prior_receipt = {
        "schema": PX.PRIOR_ATTEMPTS_SCHEMA, "current_attempt": 2,
        "attempts": [{
            "attempt": 1, "launch_id": spec.launch_id, "root": str(launch1["out"].resolve()),
            "paper_commit": spec.paper_commit,
            "seal_sha256": _sha_file(launch1["out"] / "SHA256SUMS"),
            "worker_host": spec.worker["host"], "worker_gpu_uuid": spec.worker["gpu_uuid"],
            "gpu_model": GPU_MODEL}]}
    world2 = _world(tmp_path / "attempt2", attempt="attempt-02")
    launch2 = _full_launch(tmp_path / "attempt2", world2, attempt_override=2,
                           prior_attempts_payload=prior_receipt)
    receipt, completed, attempt_info = PX._validate_prior_attempts_data(
        launch2["binding"], launch2["spec"], launch2["out"])
    assert completed == {}
    assert attempt_info[-1]["loss_type"] == "confirmed_lost_connection"
    assert attempt_info[-1]["recoverable"] is True
    seen = []
    factory2 = make_factory(seen)
    factory2.spec = launch2["spec"]
    with pytest.raises(PX.ProductionStop, match="stop after structured recovery precheck"):
        PX.run_production(
            launch2["note_path"], launch2["note_sha256"], launch2["launch_path"],
            launch2["runtime_path"], launch2["out"], binding_path=launch2["binding_path"],
            binding_sha256=launch2["binding_sha256"], campaign_factory=factory2,
            admission_factory=lambda *args: (PX._gate_a_admission(args[1]), {"verdict": "PASS"}),
            sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep), lease_factory=FakeLease,
            fault_exerciser=lambda dep: {"synthetic": True})
    assert seen == ["d3c:A0:mlab_cifar10__s71001"]
    stop2 = json.loads((launch2["out"] / "STOP.json").read_text(encoding="utf-8"))
    assert stop2["recovery"]["reused_campaign_ids"] == []
    assert stop2["recovery"]["new_campaign_ids"] == []


def test_production_r18_unclassified_stop_reclassification_record(tmp_path):
    class FakeLease:
        def __init__(self, paths): self.paths, self.fds = list(paths), []
        def acquire(self): self.fds = [1]; return self
        def release(self): self.fds = []
    class FakeSidecar:
        pid = 4242
        def __init__(self, runtime, deployment, log_path=None): pass
        def start(self): return self
        def wait_healthy(self): return True
        def stop(self): return None

    def make_factory(seen=None):
        def factory(arm, node, seed):
            def run(*, runs_root, record_gate):
                if seen is not None:
                    seen.append(R.campaign_id(factory.spec, arm, node, seed))
                if seen is None:
                    raise RuntimeError("unexpected infrastructure exception outside classification")
                raise RuntimeError("stop after reclassified recovery")
            return run
        factory.code_state_hasher = PX._gate_a_hasher
        factory.forecast_intervals = []
        factory.worker_intervals = []
        factory.proposer_intervals = []
        factory.co_tenancy_records = []
        factory.campaign_flags = {}
        factory.shared_resource_loss_state = {
            "shared_resource_loss": False, "infrastructure_failure": False,
            "sidecar_peak_memory_mib": 0, "resource_classifications": []}
        return factory

    world1 = _world(tmp_path / "attempt1", attempt="attempt-01")
    launch1 = _full_launch(tmp_path / "attempt1", world1)
    spec = launch1["spec"]
    factory1 = make_factory()
    factory1.spec = spec
    with pytest.raises(PX.ProductionStop, match="outside classification"):
        PX.run_production(
            launch1["note_path"], launch1["note_sha256"], launch1["launch_path"],
            launch1["runtime_path"], launch1["out"], binding_path=launch1["binding_path"],
            binding_sha256=launch1["binding_sha256"], campaign_factory=factory1,
            admission_factory=lambda *args: (PX._gate_a_admission(args[1]), {"verdict": "PASS"}),
            sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep), lease_factory=FakeLease,
            fault_exerciser=lambda dep: {"synthetic": True})
    stop_path = launch1["out"] / "STOP.json"
    stop1 = json.loads(stop_path.read_text(encoding="utf-8"))
    assert stop1["loss_type"] is None
    assert stop1["failed_unit"]["campaign_id"] == "d3c:A0:mlab_cifar10__s71001"
    stop_sha = _sha_file(stop_path)
    prior_receipt = {
        "schema": PX.PRIOR_ATTEMPTS_SCHEMA, "current_attempt": 2,
        "attempts": [{
            "attempt": 1, "launch_id": spec.launch_id, "root": str(launch1["out"].resolve()),
            "paper_commit": spec.paper_commit,
            "seal_sha256": _sha_file(launch1["out"] / "SHA256SUMS"),
            "worker_host": spec.worker["host"], "worker_gpu_uuid": spec.worker["gpu_uuid"],
            "gpu_model": GPU_MODEL}]}

    def rebind_prior_attempts(launch, payload):
        prior_path = Path(launch["binding"]["prior_attempts_path"])
        _write_json(prior_path, payload)
        prior_sha = _sha_file(prior_path)
        binding_path = Path(launch["binding_path"])
        text = binding_path.read_text(encoding="utf-8")
        prefix, rest = text.split("```json\n", 1)
        json_text, suffix = rest.rsplit("\n```", 1)
        binding_payload = json.loads(json_text)
        binding_payload["prior_attempts_sha256"] = prior_sha
        binding_path.write_text(
            prefix + "```json\n" + json.dumps(binding_payload, indent=1, sort_keys=True) +
            "\n```" + suffix, encoding="utf-8")
        new_sha = _sha_file(binding_path)
        launch["binding_sha256"] = new_sha
        launch["binding"] = S.load_launch_binding(binding_path, new_sha, launch["note_sha256"])

    world2 = _world(tmp_path / "attempt2", attempt="attempt-02")
    launch2 = _full_launch(tmp_path / "attempt2", world2, attempt_override=2,
                           prior_attempts_payload=prior_receipt)
    record = {
        "schema": PX.RECLASSIFICATION_SCHEMA, "attempt": 1,
        "campaign_id": stop1["failed_unit"]["campaign_id"],
        "stop_sha256": stop_sha, "reclassified_loss_type": "confirmed_lost_connection",
        "note_sha256": launch2["binding"]["note_sha256"],
        "signed_by": "Paper B Coordinator", "signed_utc": "2026-12-15T22:30:00Z",
        "reason": "coordinator confirmed the unclassified exception was host infrastructure",
        "evidence": "operator report and preserved node logs",
    }
    record_path, record_sha = _write_json(tmp_path / "reclassification.json", record)
    prior_receipt["loss_reclassifications"] = [
        {"path": str(record_path), "sha256": record_sha}]
    rebind_prior_attempts(launch2, prior_receipt)
    found = PX.verify_loss_reclassification(
        prior_receipt, launch2["binding"], launch2["spec"],
        attempt=1, stop_sha256=stop_sha)
    assert found is not None and found["record_sha256"] == record_sha
    assert PX.verify_loss_reclassification(
        prior_receipt, launch2["binding"], launch2["spec"], attempt=1,
        stop_sha256="0" * 64) is None
    tampered = json.loads(json.dumps(prior_receipt))
    tampered["loss_reclassifications"][0]["sha256"] = "0" * 64
    with pytest.raises(PX.ProductionStop, match="differs from its bound sha256"):
        PX.verify_loss_reclassification(
            tampered, launch2["binding"], launch2["spec"], attempt=1, stop_sha256=stop_sha)
    wrong_note = dict(record)
    wrong_note["note_sha256"] = "1" * 64
    wrong_path, wrong_sha = _write_json(tmp_path / "reclassification-wrong-note.json", wrong_note)
    bad_prior = json.loads(json.dumps(prior_receipt))
    bad_prior["loss_reclassifications"] = [{"path": str(wrong_path), "sha256": wrong_sha}]
    with pytest.raises(PX.ProductionStop, match="does not bind the signed note"):
        PX.verify_loss_reclassification(
            bad_prior, launch2["binding"], launch2["spec"], attempt=1, stop_sha256=stop_sha)
    bad_type = dict(record)
    bad_type["reclassified_loss_type"] = "host_or_kill"
    bad_type_path, bad_type_sha = _write_json(tmp_path / "reclassification-bad-type.json", bad_type)
    bad_type_prior = json.loads(json.dumps(prior_receipt))
    bad_type_prior["loss_reclassifications"] = [
        {"path": str(bad_type_path), "sha256": bad_type_sha}]
    with pytest.raises(PX.ProductionStop, match="non-allowlisted infrastructure loss type"):
        PX.verify_loss_reclassification(
            bad_type_prior, launch2["binding"], launch2["spec"], attempt=1,
            stop_sha256=stop_sha)
    receipt, completed, attempt_info = PX._validate_prior_attempts_data(
        launch2["binding"], launch2["spec"], launch2["out"])
    assert completed == {}
    assert attempt_info[-1]["loss_type"] == "confirmed_lost_connection"
    assert attempt_info[-1]["original_loss_type"] is None
    assert attempt_info[-1]["recoverable"] is True
    assert attempt_info[-1]["loss_reclassification_sha256"] == record_sha
    seen = []
    factory2 = make_factory(seen)
    factory2.spec = launch2["spec"]
    with pytest.raises(PX.ProductionStop, match="stop after reclassified recovery"):
        PX.run_production(
            launch2["note_path"], launch2["note_sha256"], launch2["launch_path"],
            launch2["runtime_path"], launch2["out"], binding_path=launch2["binding_path"],
            binding_sha256=launch2["binding_sha256"], campaign_factory=factory2,
            admission_factory=lambda *args: (PX._gate_a_admission(args[1]), {"verdict": "PASS"}),
            sidecar_factory=lambda rt, dep: FakeSidecar(rt, dep), lease_factory=FakeLease,
            fault_exerciser=lambda dep: {"synthetic": True})
    assert seen == ["d3c:A0:mlab_cifar10__s71001"]
    stop2 = json.loads((launch2["out"] / "STOP.json").read_text(encoding="utf-8"))
    assert stop2["recovery"]["loss_reclassification_record_sha256"] == record_sha


def test_production_r8_host_hard_limit_binding_required_and_refuses_bare(tmp_path):
    world = _world(tmp_path)
    spec = world["spec"]
    runtime = world["runtime"]
    PX.validate_production_runtime_files(spec, runtime)
    missing = json.loads(json.dumps(runtime))
    missing.pop("host_hard_limit")
    with pytest.raises(PX.ProductionStop, match="host_hard_limit|lacks"):
        PX.validate_production_runtime_files(spec, missing)
    bad = json.loads(json.dumps(runtime))
    bad["host_hard_limit"]["seconds_per_host"] = 1.0
    with pytest.raises(PX.ProductionStop, match="host_hard_limit"):
        PX.validate_production_runtime_files(spec, bad)
    for wrapped in (
            ["timeout", "-k", "30s", "8440.211s", *runtime["sidecar_command"]],
            ["/usr/bin/timeout", "-k", "30s", "8440.211s", *runtime["sidecar_command"]],
            ["env", "timeout", "-k", "30s", "8440.211s", *runtime["sidecar_command"]],
            ["/usr/bin/env", "-i", "A=1", "systemd-run", "--user", "--scope", *runtime["sidecar_command"]]):
        bare = json.loads(json.dumps(runtime))
        bare["sidecar_command"] = wrapped
        bare["pinned_argv"]["sidecar"] = list(wrapped)
        bare["argv_argument_kinds"]["sidecar"] = ["literal"] * (len(wrapped) - 2) + ["file", "file"]
        with pytest.raises(PX.ProductionStop, match="bare launcher argv"):
            PX.validate_production_runtime_files(spec, bare)


def test_production_r8_process_sidecar_spawns_with_host_limit_and_refuses_bare(tmp_path, monkeypatch):
    import socket
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    command = [str(tmp_path / "python"), str(tmp_path / "launcher.py")]
    runtime = {
        "sidecar_command": command,
        "sidecar_url": f"http://127.0.0.1:{port}",
        "host_hard_limit": {"implementation": "systemd-run", "seconds_per_host": 8440.21065},
    }
    calls = []
    class FakeProc:
        pid = 12345
        def poll(self): return None
    def fake_popen(argv, **kwargs):
        calls.append(list(argv))
        return FakeProc()
    monkeypatch.setattr(S.subprocess, "Popen", fake_popen)
    sidecar = S.ProcessSidecar(runtime, SimpleNamespace(digest="a" * 64))
    sidecar.start()
    assert len(calls) == 1 and calls[0][-2:] == command
    assert calls[0][:5] == ["/usr/bin/systemd-run", "--user", "--scope", "-p",
                            "RuntimeMaxSec=8380s"]
    bare = dict(runtime)
    bare.pop("host_hard_limit")
    calls.clear()
    with pytest.raises(S.SmokeStop, match="host_hard_limit"):
        S.ProcessSidecar(bare, SimpleNamespace(digest="a" * 64)).start()
    assert calls == []
    reaper = dict(runtime)
    reaper["host_hard_limit"] = {"implementation": "reaper", "seconds_per_host": 8440.21065}
    with pytest.raises(S.SmokeStop, match="host_hard_limit"):
        S.ProcessSidecar(reaper, SimpleNamespace(digest="a" * 64)).start()
    assert not calls
    for wrapped in (["/usr/bin/timeout", "x"], ["env", "timeout", "x"],
                    ["/usr/bin/env", "A=1", "systemd-run", "x"]):
        prewrapped = dict(runtime)
        prewrapped["sidecar_command"] = wrapped
        calls.clear()
        with pytest.raises(S.SmokeStop, match="bare launcher argv"):
            S.ProcessSidecar(prewrapped, SimpleNamespace(digest="a" * 64)).start()
        assert calls == []

