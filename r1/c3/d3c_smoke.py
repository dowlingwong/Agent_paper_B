"""D.3c live engineering-smoke driver (ENGINEERING_ONLY).

The driver is note-gated: it refuses to create an attempt root unless the
signed note hash matches, the note reads ``approved: true``, and the launch
spec/runtime hashes agree.  It composes the accepted C5 ``HarnessCampaign``
with the A2/A3/A5 controllers, the frozen A5 sidecar failure rule, file leases,
host admission and a loopback fault-injection stub.  Host/model backends are
injectable so the desk tests are synthetic; no module here authorises a run.
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import http.client
import json
import math
import os
import re
import signal
import socket
import subprocess
import sys
import threading
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Callable, Mapping

from r1.c3 import d3c_control as CC
from r1.c3 import d3c_namespaces as N
from r1.c3 import d3c_outcome as O
from r1.c3 import d3c_placement as P
from r1.c3 import d3c_runner as R
from r1.c3 import d3c_tree as T
from r1.c3 import d3c_sidecar as DS
from r1.c3.d3_sidecar import SidecarLost, SidecarPinMismatch
from r1.c3.prior_model import Forecast

RUNTIME_SCHEMA = "d3c_smoke_runtime/v1"
SUMMARY_SCHEMA = "r1_d3c_smoke_summary/v1"
ADDENDUM_SCHEMA = "r1_d3c_launch_binding/v1"
NOTE_KEYS = {
    "approved", "stage", "classification", "signed_by", "signed_utc", "paper_commit",
    "harness_commit", "launch_spec_sha256", "independent_review_commit",
    "launch_id_and_fresh_attempt_root", "baseline_policy", "verify_seed_policy",
}
COMMIT = re.compile(r"[0-9a-f]{40}")
HEX = re.compile(r"[0-9a-f]{64}")
UTC = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")


class SmokeStop(RuntimeError):
    """A smoke STOP; preserve the scene and do not dispatch another unit."""


def sha256_file(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _fenced_blocks(text: str) -> list[list[str]]:
    blocks, current, fence = [], None, None
    for line in text.splitlines():
        match = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if fence is None:
            if match:
                current, fence = [], match.group(1)
        elif re.fullmatch(r"^ {0,3}(`{3,}|~{3,})\s*", line) and \
                line.strip()[0] == fence[0] and len(line.strip()) >= len(fence):
            blocks.append(current)
            current, fence = None, None
        else:
            current.append(line)
    if fence is not None:
        raise SmokeStop("the signed note has an unclosed fenced block")
    return blocks


def load_signed_note(path: str | Path, expected_sha256: str) -> tuple[dict[str, str], str]:
    path = Path(path)
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != expected_sha256:
        raise SmokeStop("the signed note SHA-256 differs from the launch input")
    try:
        text = raw.decode("utf-8")
    except UnicodeError as exc:
        raise SmokeStop("the signed note is not UTF-8") from exc
    if "approved: false" in text:
        raise SmokeStop("the note contains approved: false")
    blocks = _fenced_blocks(text)
    if not blocks:
        raise SmokeStop("the signed note has no fenced binding block")
    fields: dict[str, str] = {}
    for line in blocks[-1]:
        match = re.fullmatch(r"([a-z_0-9]+): (.*)", line)
        if not match or match.group(1) in fields:
            raise SmokeStop("the signed note block is malformed or repeats a key")
        fields[match.group(1)] = match.group(2).strip()
    if set(fields) != NOTE_KEYS:
        raise SmokeStop(f"the signed note keys differ from {sorted(NOTE_KEYS)}")
    if fields["approved"] != "true" or fields["stage"] != "d3c_smoke" or \
            fields["classification"] != "ENGINEERING_ONLY":
        raise SmokeStop("the note is not an approved D.3c engineering-smoke note")
    for key in ("signed_by", "signed_utc"):
        if not fields[key] or fields[key].startswith("<"):
            raise SmokeStop(f"the signed note has an unsigned {key}")
    if not UTC.fullmatch(fields["signed_utc"]):
        raise SmokeStop("the signed note has an invalid signed_utc")
    for key in ("paper_commit", "harness_commit"):
        if not COMMIT.fullmatch(fields[key]):
            raise SmokeStop(f"the signed note has an invalid {key}")
    for key in ("launch_spec_sha256", "independent_review_commit", "launch_id_and_fresh_attempt_root"):
        if not fields[key]:
            raise SmokeStop(f"the signed note has an empty {key}")
    if not fields["launch_spec_sha256"].startswith("<") and not HEX.fullmatch(fields["launch_spec_sha256"]):
        raise SmokeStop("the signed note has an invalid launch_spec_sha256")
    if not fields["independent_review_commit"].startswith("<") and not COMMIT.fullmatch(fields["independent_review_commit"]):
        raise SmokeStop("the signed note has an invalid independent_review_commit")
    if fields["baseline_policy"] != "counted_in_w" or fields["verify_seed_policy"] != "per_call":
        raise SmokeStop("the signed note does not bind the author-selected D.3c policies")
    return fields, digest


ADDENDUM_KEYS = {
    "schema", "note_sha256", "launch_spec_sha256", "independent_review_commit",
    "launch_id_and_fresh_attempt_root", "driver_sha256", "final_fixture_receipt_path",
    "final_fixture_receipt_sha256", "paper_file_pins_sha256", "harness_file_pins_sha256",
    "snapshot_policy_path", "snapshot_policy_sha256",
}


def load_launch_binding(path: str | Path, expected_sha256: str, note_sha256: str) -> dict[str, str]:
    path = Path(path)
    digest = sha256_file(path)
    if digest != expected_sha256:
        raise SmokeStop("the launch-binding addendum SHA-256 differs from the launch input")
    try:
        text = path.read_text(encoding="utf-8")
        payload = json.loads("\n".join(_fenced_blocks(text)[-1]))
    except (OSError, UnicodeError, json.JSONDecodeError, IndexError) as exc:
        raise SmokeStop(f"the launch-binding addendum is invalid: {exc}") from exc
    if not isinstance(payload, dict) or set(payload) != ADDENDUM_KEYS or payload.get("schema") != ADDENDUM_SCHEMA:
        raise SmokeStop(f"the launch-binding addendum must use exactly {ADDENDUM_SCHEMA} and {sorted(ADDENDUM_KEYS)}")
    if payload["note_sha256"] != note_sha256:
        raise SmokeStop("the launch-binding addendum binds another signed note")
    for key in ("launch_spec_sha256", "driver_sha256", "final_fixture_receipt_sha256",
                "paper_file_pins_sha256", "harness_file_pins_sha256", "snapshot_policy_sha256"):
        if not HEX.fullmatch(str(payload[key])):
            raise SmokeStop(f"the launch-binding addendum has an invalid {key}")
    if not COMMIT.fullmatch(str(payload["independent_review_commit"])):
        raise SmokeStop("the launch-binding addendum has an invalid independent review commit")
    if not payload["launch_id_and_fresh_attempt_root"] or \
            not payload["final_fixture_receipt_path"] or not payload["snapshot_policy_path"]:
        raise SmokeStop("the launch-binding addendum has an empty launch/fixture/snapshot binding")
    _check_file_pin(payload["final_fixture_receipt_path"], payload["final_fixture_receipt_sha256"],
                    "final fixture receipt")
    _check_file_pin(payload["snapshot_policy_path"], payload["snapshot_policy_sha256"], "snapshot policy")
    return payload


def load_runtime(path: str | Path, expected_sha256: str) -> tuple[dict[str, Any], str]:
    path = Path(path)
    digest = sha256_file(path)
    if digest != expected_sha256:
        raise SmokeStop("the smoke runtime SHA-256 differs from the launch spec")
    try:
        runtime = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise SmokeStop(f"the smoke runtime is invalid: {exc}") from exc
    if not isinstance(runtime, dict) or runtime.get("schema") != RUNTIME_SCHEMA:
        raise SmokeStop(f"the smoke runtime must use {RUNTIME_SCHEMA}")
    return runtime, digest


def _mapping_sha(value: Mapping[str, str]) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _git_ancestor(ancestor: str, descendant: str) -> None:
    root = Path(__file__).resolve().parents[2]
    try:
        subprocess.check_call(["git", "-C", str(root), "merge-base", "--is-ancestor", ancestor, descendant],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError as exc:
        raise SmokeStop("the launch paper commit is not a descendant of the signed base commit") from exc


def validate_bindings(note: Mapping[str, str], spec: R.LaunchSpec, runtime: Mapping[str, Any], *,
                      launch_spec_sha256: str, runtime_sha256: str, binding: Mapping[str, str]) -> None:
    if binding["launch_spec_sha256"] != launch_spec_sha256:
        raise SmokeStop("the launch-binding addendum does not bind this launch spec")
    for key in ("launch_spec_sha256", "independent_review_commit", "launch_id_and_fresh_attempt_root"):
        if not note[key].startswith("<") and note[key] != binding[key]:
            raise SmokeStop(f"the signed note and addendum disagree on {key}")
    _git_ancestor(note["paper_commit"], spec.paper_commit)
    if spec.harness_commit != note["harness_commit"]:
        raise SmokeStop("the launch spec harness commit differs from the signed note")
    if spec.baseline_policy != note["baseline_policy"] or spec.verify_seed_policy != note["verify_seed_policy"]:
        raise SmokeStop("the launch spec policies differ from the signed note")
    if spec.notes.get("smoke_runtime_sha256") != runtime_sha256:
        raise SmokeStop("the launch spec does not bind this smoke runtime")
    if spec.notes.get("independent_review_commit") != binding["independent_review_commit"]:
        raise SmokeStop("the launch spec does not bind the addendum's independent review commit")
    if spec.notes.get("launch_id_and_fresh_attempt_root") != binding["launch_id_and_fresh_attempt_root"]:
        raise SmokeStop("the launch spec does not bind the addendum's fresh-attempt declaration")
    if binding["driver_sha256"] != sha256_file(Path(__file__)):
        raise SmokeStop("the launch-binding addendum does not bind this driver")
    if _mapping_sha(runtime.get("paper_file_pins", {})) != binding["paper_file_pins_sha256"] or \
            _mapping_sha(runtime.get("harness_file_pins", {})) != binding["harness_file_pins_sha256"]:
        raise SmokeStop("the addendum does not bind the runtime file-pin maps")
    repo = Path(__file__).resolve().parents[2]
    for relative, digest in runtime["paper_file_pins"].items():
        path = Path(relative)
        if path.is_absolute() or ".." in path.parts:
            raise SmokeStop("a paper file pin escapes the repository")
        _check_file_pin(repo / path, digest, f"paper pin {relative}")
    harness_root = Path(runtime["harness_root"])
    for relative, digest in runtime["harness_file_pins"].items():
        path = Path(relative)
        if path.is_absolute() or ".." in path.parts:
            raise SmokeStop("a harness file pin escapes the harness root")
        _check_file_pin(harness_root / path, digest, f"harness pin {relative}")
    policy = json.loads(Path(binding["snapshot_policy_path"]).read_text(encoding="utf-8"))
    if policy.get("schema") != "d3c_snapshot_policy/v1" or policy.get("materialized") is not True or \
            policy.get("external_symlinks") is not False or \
            policy.get("dataset_manifest_sha256") != spec.pins["dataset"] or \
            not COMMIT.fullmatch(str(policy.get("approved_review_commit", ""))):
        raise SmokeStop("the snapshot policy does not authorize a materialized, self-contained FMNIST tree")


def _check_file_pin(path: str | Path, expected: str, label: str) -> None:
    if not HEX.fullmatch(str(expected)) or sha256_file(path) != expected:
        raise SmokeStop(f"{label} differs from its launch-spec pin")


def validate_runtime_files(spec: R.LaunchSpec, runtime: Mapping[str, Any]) -> None:
    required = {
        "harness_root", "node_spec_path", "node_dir", "constants_path", "arms_record_path",
        "a3_artifacts", "a5_artifacts", "a5_base", "a5_host_config", "a5_manifest_path",
        "proposer", "sidecar_url", "sidecar_command", "sidecar_runtime_path", "interpreter",
        "measured_run_seconds", "timeout_basis_path", "timeout_basis_sha256", "placement",
        "worker_runtime_path", "dataset_manifest_path", "lease_paths", "own_pids",
        "paper_file_pins", "harness_file_pins", "fixture_e1_record_path", "fixture_e1_record_sha256",
        "worker_pids", "proposer_identity_path", "proposer_identity_sha256",
    }
    if required - set(runtime):
        raise SmokeStop(f"the smoke runtime lacks {sorted(required - set(runtime))}")
    _check_file_pin(runtime["arms_record_path"], spec.pins["arms_frozen_record"], "arms-frozen record")
    _check_file_pin(runtime["constants_path"], spec.pins["a2_constants"], "A2 constants")
    _check_file_pin(runtime["sidecar_runtime_path"], spec.pins["sidecar"], "sidecar runtime")
    _check_file_pin(runtime["worker_runtime_path"], spec.pins["worker_runtime"], "worker runtime")
    _check_file_pin(runtime["dataset_manifest_path"], spec.pins["dataset"], "dataset manifest")
    _check_file_pin(runtime["timeout_basis_path"], runtime["timeout_basis_sha256"], "run-budget basis")
    _check_file_pin(runtime["fixture_e1_record_path"], runtime["fixture_e1_record_sha256"], "fixed E1 fixture")
    _check_file_pin(runtime["proposer_identity_path"], runtime["proposer_identity_sha256"], "proposer identity")
    _check_file_pin(Path(__file__).with_name("d3c_outcome.py"), spec.pins["analysis"], "C7 analysis")
    if T.digest(Path(runtime["node_dir"]))[0] != spec.pins["start_code"]:
        raise SmokeStop("the start code tree differs from its launch-spec pin")
    if not isinstance(runtime["proposer"], dict) or \
            set(runtime["proposer"]) != {"base_url", "model", "max_tokens", "temperature", "cache_prompt"}:
        raise SmokeStop("the proposer runtime must bind base_url, model, max_tokens, temperature and cache_prompt")
    if runtime["proposer"]["temperature"] != 0.2 or runtime["proposer"]["cache_prompt"] is not False:
        raise SmokeStop("D.3c keeps temperature 0.2 and cache_prompt false")
    if not isinstance(runtime["lease_paths"], list) or not runtime["lease_paths"] or \
            any(not isinstance(path, str) or not path for path in runtime["lease_paths"]):
        raise SmokeStop("the smoke runtime must declare its GPU/CPU lease paths")
    if not isinstance(runtime["own_pids"], list) or any(type(pid) is not int or pid <= 0 for pid in runtime["own_pids"]):
        raise SmokeStop("the smoke runtime own_pids must be positive integers")
    if not isinstance(runtime["worker_pids"], list) or any(type(pid) is not int or pid <= 0 for pid in runtime["worker_pids"]):
        raise SmokeStop("the smoke runtime worker_pids must be a list of positive integers")
    if runtime["worker_pids"]:
        raise SmokeStop("worker PIDs must be empty at pre-campaign admission")


class FileLease:
    """Non-blocking exclusive leases on the declared TASL lock files."""

    def __init__(self, paths: list[str]):
        self.paths, self.fds = list(paths), []

    def acquire(self):
        try:
            for path in self.paths:
                fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
                self.fds.append(fd)
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            self.release()
            raise SmokeStop(f"a declared GPU/CPU lease is busy: {exc}") from exc
        return self

    def release(self):
        for fd in reversed(self.fds):
            try:
                fcntl.flock(fd, fcntl.LOCK_UN)
            finally:
                os.close(fd)
        self.fds.clear()

    def __enter__(self):
        return self.acquire()

    def __exit__(self, *_args):
        self.release()


class ProcessSidecar:
    """Run the exact runtime-bound A5 sidecar command and require a clean stop."""

    def __init__(self, runtime: Mapping[str, Any], deployment: Any):
        self.runtime, self.deployment, self.process = runtime, deployment, None

    @property
    def pid(self) -> int:
        if self.process is None:
            raise SmokeStop("the sidecar has not started")
        return self.process.pid

    def start(self):
        command = self.runtime["sidecar_command"]
        if not isinstance(command, list) or not command or any(not isinstance(arg, str) for arg in command):
            raise SmokeStop("the sidecar command must be a non-empty string list")
        self.process = subprocess.Popen(command, cwd=self.runtime.get("sidecar_cwd"),
                                        env={**os.environ, **self.runtime.get("sidecar_env", {})})
        return self

    def wait_healthy(self):
        if self.process is None:
            raise SmokeStop("the sidecar has not started")
        while self.process.poll() is None:
            try:
                return DS.check_health(self.deployment, self.runtime["sidecar_url"])
            except SidecarLost:
                time.sleep(0.05)
        raise SmokeStop("the sidecar exited before its pinned health response")

    def stop(self):
        if self.process is None:
            return
        if self.process.poll() is None:
            self.process.send_signal(signal.SIGINT)
        rc = self.process.wait()
        if rc != 0:
            raise SmokeStop(f"the sidecar exited with {rc}")


class LocalHostProbe:
    """Read-only nvidia-smi admission probe for the declared TASL card."""

    def __call__(self, spec: R.LaunchSpec, runtime: Mapping[str, Any], deployment: Any,
                 sidecar: ProcessSidecar | None, lease: FileLease | None = None) -> tuple[dict[str, Any], dict[str, Any]]:
        uuid = spec.worker["gpu_uuid"]
        gpu = subprocess.check_output([
            "nvidia-smi", "--query-gpu=uuid,memory.total,memory.free", "--format=csv,noheader,nounits",
        ], text=True)
        rows = [row.split(",") for row in gpu.strip().splitlines()]
        matches = [row for row in rows if row[0].strip() == uuid]
        if len(matches) != 1:
            raise SmokeStop("the declared worker GPU UUID is not uniquely visible")
        total, free = (int(float(value.strip())) for value in matches[0][1:])
        apps = subprocess.check_output([
            "nvidia-smi", "--query-compute-apps=gpu_uuid,pid,used_memory", "--format=csv,noheader,nounits",
        ], text=True)
        compute_apps = []
        for line in apps.strip().splitlines():
            values = [value.strip() for value in line.split(",")]
            if len(values) != 3:
                raise SmokeStop("nvidia-smi returned a malformed compute-app row")
            try:
                memory = int(float(values[2]))
            except ValueError:
                memory = values[2]
            compute_apps.append({"gpu_uuid": values[0], "pid": int(values[1]), "used_memory_mib": memory})
        own = list(runtime["own_pids"]) + [os.getpid()]
        if sidecar is not None:
            own.append(sidecar.pid)
        lease_held = bool(lease is not None and getattr(lease, "fds", []))
        if not lease_held:
            raise SmokeStop("the host probe cannot verify a held GPU/CPU lease")
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        host = socket.gethostname()
        request = P.Request.from_mapping(runtime["placement"])
        endpoint_uuid = request.endpoint_gpu_uuid
        if sidecar is not None:
            sidecar_rows = [row for row in compute_apps if row["pid"] == sidecar.pid]
            if len(sidecar_rows) != 1:
                raise SmokeStop("the sidecar PID is not uniquely visible on the worker card")
            endpoint_uuid = sidecar_rows[0]["gpu_uuid"]
            if endpoint_uuid != request.endpoint_gpu_uuid:
                raise SmokeStop("the observed sidecar GPU UUID differs from the pinned endpoint")
        card = {"schema": R.WORKER_CARD_SCHEMA, "host": host, "gpu_uuid": uuid,
                "memory_total_mib": total, "memory_free_mib": free, "compute_apps": compute_apps,
                "own_pids": own, "lease_held": lease_held, "timestamp": now}
        observation = {"schema": P.OBSERVED_SCHEMA, "host": host, "gpu_uuid": request.sidecar_gpu_uuid,
                       "memory_total_mib": total, "memory_free_mib": free, "compute_apps": compute_apps,
                       "own_pids": own, "sidecar_idle": not runtime["worker_pids"],
                       "lease_held": lease_held, "endpoint_gpu_uuid": endpoint_uuid, "timestamp": now,
                       "endpoint_digest": deployment.digest}
        return card, observation


class _StubHandler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        return

    def _reply(self, payload: bytes):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path != "/health":
            self.send_error(404)
            return
        self._reply(json.dumps({"status": "ok", "digest": self.server.digest,
                                "version": self.server.version}).encode())

    def do_POST(self):
        if self.path != "/forecast":
            self.send_error(404)
            return
        mode = self.server.mode
        if mode == "disconnect":
            self.close_connection = True
            return
        if mode == "malformed":
            self._reply(b"not-json")
            return
        digest = "0" * 64 if mode == "digest_mismatch" else self.server.digest
        self._reply(json.dumps({"digest": digest, "version": self.server.version,
                                "probs": [1.0 / 12] * 12, "compute_s": 0.0}).encode())


@contextmanager
def stub_sidecar(deployment: Any, mode: str = "normal"):
    if mode not in {"normal", "malformed", "digest_mismatch", "disconnect"}:
        raise ValueError("unknown stub mode")
    server = ThreadingHTTPServer(("127.0.0.1", 0), _StubHandler)
    server.digest, server.version, server.mode = deployment.digest, deployment.version, mode
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


class _FallbackPrior:
    version = "A1/d3c-smoke-fallback"
    digest = "1" * 64

    def forecast(self, _row):
        return Forecast(probs=(1.0 / 12,) * 12, version=self.version, digest=self.digest, latency_s=0.0)


def exercise_sidecar_faults(deployment: Any, forecast_callable=None) -> dict[str, Any]:
    """Exercise normal, malformed, digest-mismatch and disconnect replies."""
    from r1.c3.d3_sidecar import D3SidecarPrior
    row = {"node": N.SMOKE_NODE, "features": {"budget_frac_left": 1.0}}
    records = {}
    with stub_sidecar(deployment, "normal") as url:
        prior = D3SidecarPrior(url, _FallbackPrior(), name="A5", expected_digest=deployment.digest)
        forecast = (forecast_callable(prior) if forecast_callable is not None else prior.forecast(row))
        if forecast.fallback is not None or len(forecast.probs) != 12:
            raise SmokeStop("the normal stub sidecar did not return 12 pinned probabilities")
        records["normal"] = {"pass": True, "fallback": None}
    with stub_sidecar(deployment, "malformed") as url:
        prior = D3SidecarPrior(url, _FallbackPrior(), name="A5", expected_digest=deployment.digest)
        forecast = (forecast_callable(prior) if forecast_callable is not None else prior.forecast(row))
        if not str(forecast.fallback).startswith("prior_unavailable"):
            raise SmokeStop("the malformed stub reply did not use the A1 fallback")
        records["malformed"] = {"pass": True, "fallback": forecast.fallback}
    with stub_sidecar(deployment, "digest_mismatch") as url:
        prior = D3SidecarPrior(url, _FallbackPrior(), name="A5", expected_digest=deployment.digest)
        try:
            (forecast_callable(prior) if forecast_callable is not None else prior.forecast(row))
        except SidecarPinMismatch:
            records["digest_mismatch"] = {"pass": True, "classification": "protocol_stop"}
        else:
            raise SmokeStop("the digest-mismatch stub reply was not a protocol STOP")
    with stub_sidecar(deployment, "disconnect") as url:
        prior = D3SidecarPrior(url, _FallbackPrior(), name="A5", expected_digest=deployment.digest)
        try:
            (forecast_callable(prior) if forecast_callable is not None else prior.forecast(row))
        except SidecarLost:
            records["disconnect"] = {"pass": True, "classification": "infrastructure_loss"}
        else:
            raise SmokeStop("the disconnect stub reply was not an infrastructure loss")
    return records


def build_constants(path: str | Path, expected_sha256: str):
    from r1.c3.d3 import adapter
    _check_file_pin(path, expected_sha256, "A2 constants")
    obj = json.loads(Path(path).read_text(encoding="utf-8"))
    entry = obj["nodes"][N.SMOKE_NODE]
    sigma = float(entry["sigma_node"])
    if not math.isfinite(sigma) or sigma <= 0:
        raise SmokeStop("the Fashion-MNIST sigma_node is invalid")
    vectors = {arm: tuple(float(value) for value in entry[arm]) for arm in ("A1", "A2")}
    if any(len(vector) != 12 or any(not math.isfinite(value) for value in vector)
           for vector in vectors.values()):
        raise SmokeStop("the Fashion-MNIST A1/A2 vectors are malformed")
    noise = {N.SMOKE_NODE: {"sigma_node": sigma, "sigma_local": sigma,
                            "sigma_structural": sigma, "delta_n": 0.0}}
    return adapter.Constants(vectors={N.SMOKE_NODE: vectors}, noise=noise, ladder={})


def _load_harness(runtime: Mapping[str, Any]):
    root = Path(runtime["harness_root"]).resolve()
    src = root / "src"
    if not src.is_dir():
        raise SmokeStop(f"harness src is absent at {src}")
    if str(src) not in sys.path:
        sys.path.insert(0, str(src))
    from autoresearch.trackg import campaign_v2_diff, manager_v2_diff, node_template, runner
    return root, campaign_v2_diff, manager_v2_diff, node_template, runner


def load_deployment(spec: R.LaunchSpec, runtime: Mapping[str, Any], *, booster_loader=None):
    """Load and verify the frozen A3/A5 artefacts and T1 constants on the host."""
    from r1.c3.d3 import learned
    validate_runtime_files(spec, runtime)
    constants = build_constants(runtime["constants_path"], spec.pins["a2_constants"])
    record_path, record_sha = runtime["arms_record_path"], spec.pins["arms_frozen_record"]
    a3 = learned.load_a3(Path(record_path), record_sha, Path(runtime["a3_artifacts"]),
                         booster_loader=booster_loader)
    if a3.digest != spec.pins["a3_model"]:
        raise SmokeStop("the frozen A3 identity differs from its launch pin")
    deployment = DS.bind_d3c_a5(
        Path(record_path), record_sha, Path(runtime["a5_artifacts"]), base=Path(runtime["a5_base"]),
        host_config=Path(runtime["a5_host_config"]), manifest_path=Path(runtime["a5_manifest_path"]))
    if deployment.digest != spec.pins["a5_model"]:
        raise SmokeStop("the frozen A5 identity differs from its launch pin")
    return deployment, a3, constants


def build_campaign_factory(spec: R.LaunchSpec, runtime: Mapping[str, Any], out_root: Path, *,
                           sidecar_url: str, booster_loader=None, deployment=None):
    """Build the real HarnessCampaign objects; called only on an approved host."""
    from r1.c3 import d3c_sidecar
    from r1.c3.d3 import adapter
    from r1.c3.train import serialize

    validate_runtime_files(spec, runtime)
    root, campaign_mod, manager_mod, node_mod, runner_mod = _load_harness(runtime)
    if subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip() != spec.harness_commit:
        raise SmokeStop("the harness checkout differs from the signed harness commit")
    node_spec = node_mod.TrackGNodeSpec.from_mapping(json.loads(Path(runtime["node_spec_path"]).read_text()))
    if node_spec.raw_sha256 != spec.node_spec_sha256[N.SMOKE_NODE]:
        raise SmokeStop("the Fashion-MNIST node spec differs from its launch pin")
    if deployment is None:
        deployment, a3, constants = load_deployment(spec, runtime, booster_loader=booster_loader)
    else:
        a3, constants = load_deployment(spec, runtime, booster_loader=booster_loader)[1:]
    tokenizers = serialize.pool_tokenizers(local_files_only=True)
    limits = runner_mod.ResourceLimits(uncapped_reason="D.3c signed engineering-smoke run budget",
                                       measured_run_seconds=float(runtime["measured_run_seconds"]))
    fallback = adapter.build_prior("A1", N.SMOKE_NODE, constants)
    a5_prior = d3c_sidecar.make_prior(deployment, sidecar_url, fallback)
    built = {}
    for seed in N.SMOKE_INSTANCE_SEEDS:
        chat = manager_mod.openai_compatible_chat(runtime["proposer"]["base_url"], timeout=600.0)
        manager = manager_mod.V2DiffManager(
            chat, runtime["proposer"]["model"], seed=seed,
            max_tokens=int(runtime["proposer"]["max_tokens"]),
            temperature=float(runtime["proposer"]["temperature"]), include_history=True,
            extra_payload={"cache_prompt": False})
        for arm in spec.arms:
            if arm == "A0":
                controllers, keep_rules = {}, {}
            else:
                prior = a5_prior if arm == "A5" else a3 if arm == "A3" else \
                    adapter.build_prior("A2", N.SMOKE_NODE, constants)
                ledger_path = out_root / arm / N.SMOKE_NODE / R.instance_id(spec, N.SMOKE_NODE, seed) / \
                    "runs" / "campaign_ledger.jsonl"
                forecast = None
                if arm == "A5":
                    forecast = lambda online, _d=deployment, _p=a5_prior: d3c_sidecar.forecast_online(_d, _p, online)
                controller = CC.D3CController(
                    prior, arm=arm, node=N.SMOKE_NODE,
                    campaign_id=f"g5.history:{N.SMOKE_NODE}__s{seed}", spec_suite="mlgym",
                    metric_direction=spec.metric_directions[N.SMOKE_NODE],
                    sigma_node=constants.noise[N.SMOKE_NODE]["sigma_node"],
                    model_digest=deployment.digest if arm == "A5" else prior.digest,
                    tokenizers=tokenizers, ledger_path=ledger_path, forecast_callable=forecast)
                controllers, keep_rules = {arm: controller}, {arm: controller}
            built[(arm, N.SMOKE_NODE, seed)] = R.HarnessCampaign(
                campaign_mod, spec, node_spec, Path(runtime["node_dir"]), manager, limits,
                controllers, keep_rules, runtime["unisolated_reason"], interpreter=runtime["interpreter"])

    def factory(arm, node, seed):
        return built[(arm, node, seed)].campaign(arm, node, seed)

    factory.a5_prior = a5_prior
    from autoresearch.trackg.diff_support import code_state_hashes
    factory.code_state_hasher = lambda _node, tree: code_state_hashes(
        Path(tree), node_spec.to_base_node_spec())[0]
    return factory


def _admissions(spec: R.LaunchSpec, runtime: Mapping[str, Any], deployment: Any, sidecar: Any,
                probe: Callable[..., Any], lease: FileLease | None = None) -> tuple[dict[str, Any], dict[str, Any]]:
    card, observation = probe(spec, runtime, deployment, sidecar, lease)
    worker = R.admit_worker_card(R.WorkerCard.from_mapping(card), spec.worker["required_mib"])
    placement = P.admit(P.Request.from_mapping(runtime["placement"]), P.Observation.from_mapping(observation))
    if worker["verdict"] != "PASS" or placement["verdict"] != "PASS":
        raise SmokeStop(f"worker/placement admission failed: worker={worker['verdict']} placement={placement['verdict']}")
    return worker, placement


def validate_smoke_campaign(target: Path, spec: R.LaunchSpec, arm: str, node: str, seed: int) -> dict[str, Any]:
    """Driver-local smoke validation; production C7 deliberately rejects smoke seeds."""
    T.verify_seal(target, required=("run.json", "campaign.json"))
    run = json.loads((target / "run.json").read_text())
    campaign = json.loads((target / "campaign.json").read_text())
    summary = campaign["summary"]
    if summary["worker_run_cap"] != 20 or summary["llm_call_cap"] != 80 or \
            summary["worker_runs"] > 20 or summary["llm_calls"] > 80 or \
            summary["ended_on"] not in {"worker_runs", "llm_call_cap", "no_fundable_candidate"}:
        raise SmokeStop(f"{arm}/{node}__s{seed}: invalid smoke caps or end reason")
    executed = sum(1 for entry in campaign["ledger"] for row in entry.get("runs") or []
                   if row.get("executed") is True)
    executed += sum(1 for entry in campaign["ledger"] for row in (entry.get("verify") or {}).get("runs") or []
                    if row.get("executed") is True)
    if executed < 1 or executed != summary["worker_runs"]:
        raise SmokeStop(f"{arm}/{node}__s{seed}: missing or inconsistent worker executions")
    if arm != "A0":
        if not any(entry.get("control", {}).get("e1") for entry in campaign["ledger"]) or \
                not any(entry.get("control", {}).get("keep") for entry in campaign["ledger"]):
            raise SmokeStop(f"{arm}/{node}__s{seed}: controlled path was not exercised")
    if arm == "A5":
        accepted = any((entry.get("control", {}).get("e1") or {}).get("forecast", {}).get("fallback") is None
                       for entry in campaign["ledger"])
        if not accepted:
            raise SmokeStop(f"{arm}/{node}__s{seed}: no accepted real-sidecar response")
    if run.get("campaign") != R.campaign_id(spec, arm, node, seed):
        raise SmokeStop(f"{arm}/{node}__s{seed}: campaign identity differs")
    return campaign


def _run_campaigns(spec: R.LaunchSpec, runtime: Mapping[str, Any], deployment: Any, sidecar: Any,
                   out: Path, factory: Callable[..., Any], admission_factory: Callable[..., Any],
                   probe: Callable[..., Any], lease: FileLease) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    out.mkdir(parents=True, exist_ok=False)
    done, records, admissions = [], [], []
    try:
        for arm in spec.arms:
            for node in spec.nodes:
                for seed in spec.instance_seeds[node]:
                    worker, placement = admission_factory(spec, runtime, deployment, sidecar, probe, lease)
                    target = out / arm / node / R.instance_id(spec, node, seed)
                    R.run_campaign(spec, arm, node, seed, target, campaign=factory(arm, node, seed),
                                   charges=runtime.get("charges", {}).get(arm, {}),
                                   worker_admission=worker, prechecked=True,
                                   code_state_hasher=getattr(factory, "code_state_hasher", None))
                    records.append(validate_smoke_campaign(target, spec, arm, node, seed))
                    end_worker, end_placement = admission_factory(spec, runtime, deployment, sidecar, probe, lease)
                    admissions.append({"arm": arm, "node": node, "instance_seed": seed,
                                       "worker": worker, "placement": placement,
                                       "end_worker": end_worker, "end_placement": end_placement})
                    done.append(R.campaign_id(spec, arm, node, seed))
        starts: dict[tuple[str, int], set[str]] = {}
        for row in records:
            starts.setdefault((row["node"], row["instance_seed"]), set()).add(row["start_config_hash"])
        if any(len(values) != 1 for values in starts.values()):
            raise SmokeStop("arms on one smoke instance do not share the start identity")
        if sum(row["summary"]["worker_runs"] for row in records) > 160 or \
                sum(row["summary"]["llm_calls"] for row in records) > 640:
            raise SmokeStop("aggregate smoke caps exceeded")
        launch = {"schema": R.RUN_SCHEMA, "stage": spec.stage, "launch_id": spec.launch_id,
                  "attempt": spec.attempt, "paper_commit": spec.paper_commit,
                  "harness_commit": spec.harness_commit, "pins": dict(spec.pins),
                  "campaigns": done, "baseline_policy": spec.baseline_policy,
                  "verify_seed_policy": spec.verify_seed_policy, "W": 20, "llm_call_cap": 80}
        T.write_json_once(out / "launch.json", launch)
        T.seal(out)
        return launch, records, admissions
    except BaseException as exc:
        try:
            T.write_json_once(out / "STOP.json", {"schema": R.STOP_SCHEMA, "stage": spec.stage,
                                                  "launch_id": spec.launch_id, "campaigns_done": done,
                                                  "error": f"{type(exc).__name__}: {exc}"[:2000]})
            T.seal(out)
        except Exception:
            pass
        if isinstance(exc, SmokeStop):
            raise
        raise SmokeStop(f"{type(exc).__name__}: {exc}") from exc


def _fault_forecaster(spec: R.LaunchSpec, runtime: Mapping[str, Any], deployment: Any):
    from r1.c3 import d3c_features as F
    from r1.c3 import d3c_sidecar
    from r1.c3.d3 import adapter
    from r1.c3.train import serialize
    constants = build_constants(runtime["constants_path"], spec.pins["a2_constants"])
    tokenizers = serialize.pool_tokenizers(local_files_only=True)
    record = json.loads(Path(runtime["fixture_e1_record_path"]).read_text())
    online = F.build_online_t1_from_record(
        record, instance_seed=N.SMOKE_INSTANCE_SEEDS[0], node=N.SMOKE_NODE, spec_suite="mlgym",
        sigma_node=constants.noise[N.SMOKE_NODE]["sigma_node"], model_digest=deployment.digest,
        tokenizers=tokenizers)
    if online is None:
        raise SmokeStop("the fixed E1 fixture has no model input")
    fallback = adapter.build_prior("A1", N.SMOKE_NODE, constants)
    return lambda prior: d3c_sidecar.forecast_online(deployment, prior, online)


def run_smoke(note_path: str | Path, note_sha256: str, launch_path: str | Path, runtime_path: str | Path,
              out_root: str | Path, *, binding_path: str | Path, binding_sha256: str,
              campaign_factory=None, admission_factory=None,
              fault_exerciser: Callable[[Any], dict[str, Any]] | None = None,
              sidecar_factory=None, lease_factory=FileLease, probe=LocalHostProbe()) -> dict[str, Any]:
    """Run one fresh, approved eight-campaign smoke attempt, or refuse before creation."""
    note, note_digest = load_signed_note(note_path, note_sha256)
    binding = load_launch_binding(binding_path, binding_sha256, note_digest)
    launch_digest = sha256_file(launch_path)
    spec = R.load_launch(launch_path)
    if spec.stage != R.SMOKE_STAGE:
        raise SmokeStop("the live smoke driver accepts only stage d3c_smoke")
    runtime, runtime_digest = load_runtime(runtime_path, spec.notes.get("smoke_runtime_sha256", ""))
    validate_bindings(note, spec, runtime, launch_spec_sha256=launch_digest,
                      runtime_sha256=runtime_digest, binding=binding)
    validate_runtime_files(spec, runtime)
    repo = Path(__file__).resolve().parents[2]
    if Path(note_path).resolve().is_relative_to(repo) or Path(binding_path).resolve().is_relative_to(repo):
        raise SmokeStop("the signed note and addendum must stay outside the launch checkout")
    out = Path(out_root)
    if out.exists() or out.is_symlink():
        raise SmokeStop("the smoke attempt root exists; attempts never resume")
    if campaign_factory is None:
        if sys.platform == "darwin":
            raise SmokeStop("the live smoke refuses macOS; run it on the signed TASL host")
        if subprocess.check_output(["git", "-C", str(repo), "status", "--porcelain"], text=True).strip():
            raise SmokeStop("the launch checkout is dirty")
        if subprocess.call(["git", "-C", str(repo), "symbolic-ref", "-q", "HEAD"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0:
            raise SmokeStop("the launch checkout must be detached at the signed commit")
    deployment = load_deployment(spec, runtime)[0] if campaign_factory is None else \
        SimpleNamespace(digest=spec.pins["a5_model"], version="A5/d3c-smoke")
    sidecar = (sidecar_factory or (lambda _runtime, _deployment: ProcessSidecar(_runtime, _deployment)))(runtime, deployment)
    fault_exerciser = fault_exerciser or (lambda dep: exercise_sidecar_faults(
        dep, _fault_forecaster(spec, runtime, dep)))
    fault_record = fault_exerciser(deployment)
    lease = lease_factory(runtime["lease_paths"])
    sidecar_started = False
    lease_started = None
    try:
        lease.acquire()
        lease_started = time.monotonic()
        (admission_factory or _admissions)(spec, runtime, deployment, None, probe, lease)
        sidecar.start()
        sidecar_started = True
        sidecar.wait_healthy()
        (admission_factory or _admissions)(spec, runtime, deployment, sidecar, probe, lease)
        if campaign_factory is None:
            campaign_factory = build_campaign_factory(spec, runtime, out, sidecar_url=runtime["sidecar_url"],
                                                      deployment=deployment)
        launch, records, admissions = _run_campaigns(
            spec, runtime, deployment, sidecar, out, campaign_factory,
            admission_factory or _admissions, probe, lease)
        prior = getattr(campaign_factory, "a5_prior", None)
        forecasts = int(getattr(prior, "forecasts", 0))
        fallbacks = int(getattr(prior, "fallbacks", 0))
        share = fallbacks / forecasts if forecasts else 0.0
        stop = share > 0.01
        summary = {"schema": SUMMARY_SCHEMA, "verdict": "STOP" if stop else "PASS",
                   "note_sha256": note_digest, "launch_binding_sha256": binding_sha256,
                   "launch_spec_sha256": launch_digest, "runtime_sha256": runtime_digest,
                   "launch": launch, "campaigns": records, "admissions": admissions,
                   "lease_held_seconds": time.monotonic() - lease_started if lease_started is not None else 0.0,
                   "fault_injection": fault_record,
                   "a5": {"forecasts": forecasts, "fallbacks": fallbacks, "share": share,
                          "threshold": 0.01, "stop": stop}}
        T.write_json_once(out / "smoke-summary.json", summary)
        T.seal(out)
        if stop:
            raise SmokeStop("A5 fallbacks exceeded 1% of fresh forecasts")
        return summary
    finally:
        try:
            if sidecar_started:
                sidecar.stop()
        finally:
            lease.release()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("note", "note-sha256", "binding", "binding-sha256", "launch", "runtime", "out-root"):
        parser.add_argument(f"--{name}", required=True)
    args = parser.parse_args(argv)
    summary = run_smoke(args.note, args.note_sha256, args.launch, args.runtime, args.out_root,
                        binding_path=args.binding, binding_sha256=args.binding_sha256)
    print(json.dumps(summary, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
