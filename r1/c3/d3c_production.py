"""D.3c production driver (T1 descriptive stage; pre-signature gate).

This module implements the production stage alongside the closed engineering
smoke driver.  It refuses to run unless a production launch is fully bound by a
signed note, launch binding, production runtime and launch spec.  It removes the
smoke-only node/seed assumptions and adds the PD-1..PD-10 production
requirements: the 144-campaign roster, hash-linked proposer attestation renewal,
no LLM read deadline, delegated job scope with a live fork/join
probe, Route-1 data links with a no-data Breakout path, per-arm memory admission
and A5 OOM classification, serial C6 audits with their own co-tenancy monitor,
a full runtime path/argv walk, author-ruled recovery of only the interrupted
campaign plus its audits from a fresh attempt path with verified completed
campaigns immutable, fail-closed per-campaign card_to_itself reconciliation
against the sealed ledger and raw samples, structured signal/watchdog/monitor
STOPs plus a hash-linked completion journal and an operator reconciliation
record for an unsealed dead root, coordinator-signed second-loss escalation
records and coordinator-signed loss-reclassification records for an
unclassified sealed STOP, heartbeat-failure dispatch freeze, TASL-7 watchdog
attestation and live /health identity checks, and a Gate-A stub rehearsal.

Nothing here authorises a production lease, model call or evidence read.  All
host, model and audit backends are injectable so desk tests stay synthetic.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import http.client
import json
import math
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Callable, Mapping, Sequence
from urllib.parse import urlparse
from urllib.request import urlopen

from r1.c3 import d3c_audit as A
from r1.c3 import d3c_audit_isolation as AI
from r1.c3 import d3c_budget as B
from r1.c3 import d3c_scope as scope_gate
from r1.c3 import d3c_control as CC
from r1.c3 import d3c_namespaces as N
from r1.c3 import d3c_outcome as O
from r1.c3 import d3c_placement as P
from r1.c3 import d3c_runner as R
from r1.c3 import d3c_sidecar as DS
from r1.c3 import d3c_smoke as S
from r1.c3 import d3c_tree as T
from r1.c3.d3_sidecar import SidecarLost, SidecarPinMismatch
from r1.c3.analysis_guard import refuse_sealed
from r1.c3.prior_model import Forecast

STAGE = R.PRODUCTION_STAGE
RUNTIME_SCHEMA = "d3c_t1_descriptive_runtime/v1"
SUMMARY_SCHEMA = "r1_d3c_production_summary/v1"
RECONCILIATION_SCHEMA = "r1_d3c_operator_reconciliation/v1"
RECONCILIATION_FILENAME = "RECONCILIATION.json"
PROGRESS_SCHEMA = "r1_d3c_completion_progress/v1"
PROGRESS_DIR = "progress"
WATCHDOG_ATTESTATION_SCHEMA = "d3c_watchdog_attestation/v1"
HEARTBEAT_FREEZE_SUFFIX = ".heartbeat-freeze.json"
CLASSIFICATION = "DESCRIPTIVE"
RENEWAL_SCHEMA = "d3c_proposer_attestation_renewal/v1"
FINAL_FIXTURE_SCHEMA = S.FINAL_FIXTURE_SCHEMA
MATCHED_SUITE_SCHEMA = S.MATCHED_SUITE_SCHEMA
PRIOR_ATTEMPTS_SCHEMA = S.PRIOR_ATTEMPTS_SCHEMA
PROPOSER_ATTESTATION_SCHEMA = S.PROPOSER_ATTESTATION_SCHEMA
LAUNCH_FIXTURE_SCHEMA = S.LAUNCH_FIXTURE_SCHEMA
LAUNCH_FIXTURE_IDENTITY_FIELDS = S.LAUNCH_FIXTURE_IDENTITY_FIELDS
LAUNCH_FIXTURE_DIGEST_FIELDS = S.LAUNCH_FIXTURE_DIGEST_FIELDS
LAUNCH_FIXTURE_KEYS = S.LAUNCH_FIXTURE_KEYS
LAUNCH_FIXTURE_BUNDLE_SCHEMA = "d3c_production_launch_fixtures/v1"
FOCUSED_EVIDENCE_SCHEMA = S.FOCUSED_EVIDENCE_SCHEMA
PRODUCTION_FOCUSED_KEYS = ("final_fixture", "focused_tests", "gate_a", "launch_fixture",
                           "audit_readiness", "watchdog")
PRODUCTION_FOCUSED_TESTS = {
    "final_fixture": ("r1/tests/test_d3c_final_fixture_receipt.py",),
    "focused_tests": ("r1/tests/test_d3c_production.py",),
    "gate_a": ("r1/tests/test_d3c_production.py",),
    "launch_fixture": ("r1/tests/test_d3c_production.py",),
    "audit_readiness": ("r1/tests/test_d3c_audit.py",),
    "watchdog": ("r1/tests/test_d3c_production_wrapper.py",
                 "r1/tests/test_d3c_proposer_release_watchdog.py"),
}
PROPOSER_ATTESTATION_MAX_AGE_S = 24 * 60 * 60
ATTESTATION_RENEWAL_MAX_GAP_S = 12 * 60 * 60
PROPOSER_ATTESTATION_FUTURE_SKEW_S = 5 * 60
NO_READ_DEADLINE_SENTINEL = None
DEFAULT_CONNECT_TIMEOUT_S = 10.0
DEFAULT_HEALTH_TIMEOUT_S = 30.0
RENEWAL_DUE_AGE_S = 8 * 60 * 60
WORKER_RESERVE_MIN_MIB = 1110
MIN_WORKER_MEMORY_BYTES = 8 * 1024 * 1024 * 1024
SIDECAR_RESERVE_MIN_MIB = 9360
HEADROOM_MIN_MIB = 2048
NON_A5_MIN_FREE_MIB = WORKER_RESERVE_MIN_MIB + HEADROOM_MIN_MIB
A5_MIN_FREE_MIB = WORKER_RESERVE_MIN_MIB + SIDECAR_RESERVE_MIN_MIB + HEADROOM_MIN_MIB
NODE_ENVIRONMENTS = {
    "mlab_cifar10": "torch312",
    "mlgym_fmnist": "torch312",
    "mlgym_breakout_minatar": "jax312",
}
CUDA_IMAGE_NODES = frozenset({"mlab_cifar10", "mlgym_fmnist"})
BREAKOUT_NODE = "mlgym_breakout_minatar"
DRIVER_INTERPRETER = "/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3"
EXPECTED_DRIVER_ENV = {"python_version": "3.12.15", "lightgbm": "4.7.0", "numpy": "2.4.4"}
EXPECTED_WORKER_ENV = {
    "torch312": {"python_version": "3.12.16", "numpy": "2.5.4", "torch": "2.6.0+cu124", "jax": None},
    "jax312": {"python_version": "3.12.16", "numpy": "2.5.4", "torch": None, "jax": "0.4.35"},
}
REQUIRED_PAPER_PINS = (
    "r1/c3/d3c_production.py", "r1/c3/d3c_runner.py", "r1/c3/d3c_control.py",
    "r1/c3/d3c_smoke.py", "r1/c3/d3c_audit.py", "r1/c3/d3c_outcome.py",
    "r1/c3/d3c_placement.py", "r1/c3/d3c_namespaces.py", "r1/c3/d3c_sidecar.py",
    "r1/c3/d3c_tree.py", "r1/c3/d3c_features.py", "r1/c3/d3_sidecar.py",
    "r1/c3/prior_model.py", "r1/c3/d3/adapter.py", "r1/c3/d3/learned.py",
    "r1/c3/train/serialize.py", "r1/c3/control.py",
)
REQUIRED_HARNESS_PINS = (
    "src/autoresearch/trackg/campaign_v2_diff.py",
    "src/autoresearch/trackg/controller_v2_diff.py",
    "src/autoresearch/trackg/manager_v2_diff.py",
    "src/autoresearch/trackg/node_template.py",
    "src/autoresearch/trackg/runner.py",
    "src/autoresearch/trackg/isolation.py",
    "src/autoresearch/trackg/outcome.py",
    "src/autoresearch/trackg/diff_support.py",
    "src/autoresearch/trackg/proposal_v2_diff.py",
)
WATCHDOG_CONFIG_KEYS = frozenset({
    "base_url", "token_env", "wrapper_path", "wrapper_sha256", "wrapper_argv",
    "watchdog_path", "watchdog_sha256", "watchdog_argv",
    "heartbeat_path", "heartbeat_sha256", "heartbeat_argv",
})
PATH_FIELD_KEYS = frozenset({
    "harness_root", "a5_host_config", "a3_artifacts", "a5_artifacts", "a5_base",
    "driver_interpreter", "python", "interpreter",
})
ARGV_ARGUMENT_KINDS = frozenset({
    "literal", "file", "launch_material", "private_token", "dir", "url",
    "fresh_root", "pid_placeholder", "identity_placeholder", "digest_placeholder",
})
ARGV_PLACEHOLDERS = {
    "pid_placeholder": frozenset({"{wrapper_pid}", "{driver_pid}"}),
    "identity_placeholder": frozenset({"{wrapper_identity}", "{driver_identity}"}),
    "digest_placeholder": frozenset({"{note_sha256}", "{binding_sha256}"}),
}
ARGV_DIGEST_PLACEHOLDERS = {"--note-sha256": "{note_sha256}", "--binding-sha256": "{binding_sha256}"}
ARGV_FLAG_KINDS = {
    "wrapper": {
        "--driver-python": "file", "--driver-script": "file", "--watchdog-url": "url",
        "--token-file": "private_token", "--heartbeat-sender": "file",
        "--token-env": "literal", "--heartbeat-interval": "literal",
        "--heartbeat-timeout": "literal", "--max-failures": "literal",
        "--freeze-grace-s": "literal", "--note": "launch_material",
        "--note-sha256": "digest_placeholder", "--binding": "launch_material",
        "--binding-sha256": "digest_placeholder", "--launch": "launch_material",
        "--runtime": "launch_material", "--out-root": "fresh_root",
    },
    "heartbeat": {
        "--url": "url", "--token-file": "private_token", "--wrapper-pid": "pid_placeholder",
        "--driver-pid": "pid_placeholder", "--wrapper-identity": "identity_placeholder",
        "--driver-identity": "identity_placeholder", "--interval": "literal",
        "--timeout": "literal", "--max-failures": "literal",
    },
    "watchdog": {
        "--proposer-dir": "dir", "--lease": "file", "--bind": "literal",
        "--port": "literal", "--token-file": "private_token",
        "--adapter-marker": "literal", "--server-marker": "literal",
        "--heartbeat-timeout-s": "literal",
    },
}
ARGV_LAUNCH_MATERIAL_FLAGS = {
    "--note": "note", "--binding": "binding", "--launch": "launch", "--runtime": "runtime",
}
ARGV_DIGEST_FLAGS = {"--note-sha256": "note", "--binding-sha256": "binding"}
PRODUCTION_NOTE_KEYS = S.NOTE_KEYS
PROPOSER_IDENTITY_KEYS = frozenset({
    "model", "base_url", "model_file_sha256", "server_build_sha256", "adapter_sha256",
    "context_tokens", "thinking", "schema", "cache_prompt",
})
ATTESTATION_KEYS = frozenset({
    "schema", "host", "gpu_uuid", "gpu_model", "base_url", "lease_path", "lease_held", "pid",
    "model_file_sha256", "server_build_sha256", "observed_utc",
})
RENEWAL_KEYS = frozenset({
    "schema", "renewal_of_sha256", "observed_utc", "host", "gpu_uuid", "gpu_model", "base_url",
    "lease_path", "lease_held", "pid", "model_file_sha256", "server_build_sha256",
    "live_health_digest", "adapter_sha256",
})
NODE_CONFIG_KEYS = frozenset({
    "node_spec_path", "node_spec_sha256", "node_dir", "environment", "interpreter",
    "measured_run_seconds", "start_code_sha256", "dataset_manifest_sha256", "data_path",
})
ENV_KEYS = frozenset({
    "python", "python_version", "numpy", "torch", "jax", "xla_python_client_preallocate",
})
ALLOWLISTED_INFRA_LOSSES = frozenset({
    "shared_card_resource_loss", "lost_verification_run", "manager_transport_loss",
    "card_share_timeout_or_oom", "confirmed_lost_connection",
    "confirmed_kill_or_reset", "monitor_lost", "host_or_kill",
})
SIGNAL_LOSS_TYPE = "confirmed_kill_or_reset"
RECONCILIATION_LOSS_TYPE = "host_or_kill"
MONITOR_LOSS_TYPE = "monitor_lost"
HEALTH_LOSS_TYPE = "confirmed_lost_connection"
WATCHDOG_ATTESTATION_KEYS = frozenset({
    "schema", "host", "pid", "process_identity", "argv", "watchdog_sha256",
    "proposer_dir", "lease_path", "token_file_path", "observed_utc",
})
ESCALATION_SCHEMA = "r1_d3c_recovery_escalation/v1"
ESCALATION_KEYS = frozenset({
    "schema", "campaign_id", "prior_losses", "authorized_attempt", "note_sha256",
    "signed_by", "signed_utc", "reason", "evidence",
})
RECLASSIFICATION_SCHEMA = "r1_d3c_loss_reclassification/v1"
RECLASSIFICATION_KEYS = frozenset({
    "schema", "attempt", "campaign_id", "stop_sha256", "reclassified_loss_type",
    "note_sha256", "signed_by", "signed_utc", "reason", "evidence",
})
RECLASSIFIABLE_INFRA_LOSSES = ALLOWLISTED_INFRA_LOSSES - {RECONCILIATION_LOSS_TYPE}
RECONCILIATION_EVIDENCE_KEYS = frozenset({
    "root", "progress_count", "progress_chain_head", "operator_evidence",
})
INELIGIBLE_LOSSES = frozenset({
    "operator_error", "refusal", "ambiguous_acknowledgement", "unknown_job_state",
    "conflicting_receipt", "unreconciled_charge", "nonfinite_or_failed_audit",
    "scientific_failure", "invalid_proposal", "signed_stop",
})
PUBLIC_ERROR = S.SmokeStop
# Use the same fail-closed refusal class as the reviewed helper modules so every
# production path (including reused pin validators) raises one STOP type.
ProductionStop = PUBLIC_ERROR


class ProductionConfigError(ValueError):
    """A malformed production binding or runtime."""


class TransportConnectError(RuntimeError):
    """A bounded-connect failure on the production LLM transport."""


class StructuredDriverLoss(ProductionStop):
    """A driver loss whose allowlisted type is structured, never parsed from text."""

    def __init__(self, loss_type: str, message: str | None = None, *,
                 evidence: Mapping[str, Any] | None = None):
        if loss_type not in ALLOWLISTED_INFRA_LOSSES:
            raise ValueError(f"structured loss type {loss_type!r} is not allowlisted")
        self.structured_loss_type = loss_type
        self.structured_evidence = dict(evidence or {})
        super().__init__(message or f"structured driver loss: {loss_type}")


def _install_driver_signal_handlers() -> tuple[list[tuple[int, Any]], dict[str, Any]]:
    """Install SIGTERM/SIGINT/SIGHUP handlers that raise a structured loss."""
    state: dict[str, Any] = {"signum": None, "triggered": False}
    if threading.current_thread() is not threading.main_thread():
        return [], state

    def _handler(signum: int, _frame: Any) -> None:
        state["signum"] = int(signum)
        if state["triggered"]:
            return
        state["triggered"] = True
        raise StructuredDriverLoss(
            SIGNAL_LOSS_TYPE, f"driver received signal {signum}",
            evidence={"signal": int(signum)})

    previous: list[tuple[int, Any]] = []
    for signum in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        previous.append((signum, signal.getsignal(signum)))
        signal.signal(signum, _handler)
    return previous, state


def _restore_driver_signal_handlers(previous: Sequence[tuple[int, Any]]) -> None:
    for signum, handler in previous:
        try:
            signal.signal(signum, handler)
        except (OSError, ValueError):
            pass


def _heartbeat_freeze_marker_path(out_root: str | Path) -> Path:
    resolved = Path(out_root).resolve()
    return resolved.with_name(resolved.name + HEARTBEAT_FREEZE_SUFFIX)


def _process_alive(pid: int) -> bool:
    if type(pid) is not int or pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    try:
        state = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8").rsplit(")", 1)[1].split()[0]
        return state != "Z"
    except (OSError, IndexError):
        return True


def _read_freeze_marker_owner(marker: Path) -> int:
    if marker.is_symlink():
        raise ProductionStop("the heartbeat freeze marker is malformed: marker is a symlink")
    try:
        payload = json.loads(marker.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ProductionStop(f"the heartbeat freeze marker is unreadable or malformed: {exc}") from exc
    if not isinstance(payload, dict) or payload.get("schema") != "d3c_heartbeat_freeze/v1" or \
            type(payload.get("wrapper_pid")) is not int or payload["wrapper_pid"] <= 0:
        raise ProductionStop("the heartbeat freeze marker is malformed or lacks its wrapper pid")
    return payload["wrapper_pid"]


def _wait_for_heartbeat_resume(out_root: str | Path, events: list[dict[str, Any]]) -> None:
    """Freeze new dispatch while the wrapper's heartbeat-failure marker exists."""
    marker = _heartbeat_freeze_marker_path(out_root)
    if not marker.exists() and not marker.is_symlink():
        return
    events.append({"event": "heartbeat_freeze", "marker": str(marker),
                   "observed_utc": _utc_now().strftime("%Y-%m-%dT%H:%M:%SZ")})
    while marker.exists() or marker.is_symlink():
        if marker.is_symlink():
            raise ProductionStop("the heartbeat freeze marker is malformed: marker is a symlink")
        try:
            wrapper_pid = _read_freeze_marker_owner(marker)
        except FileNotFoundError:
            if not marker.exists() and not marker.is_symlink():
                break
            raise ProductionStop(
                "the heartbeat freeze marker changed while it was being read")
        if not _process_alive(wrapper_pid):
            raise StructuredDriverLoss(
                SIGNAL_LOSS_TYPE,
                "wrapper process exited while the heartbeat freeze marker was active",
                evidence={"reason": "wrapper_gone_during_freeze", "wrapper_pid": wrapper_pid})
        time.sleep(0.05)
    events.append({"event": "heartbeat_resume", "marker": str(marker),
                   "observed_utc": _utc_now().strftime("%Y-%m-%dT%H:%M:%SZ")})


class _DispatchGate:
    """Single dispatch choke point: heartbeat freeze marker plus live health.

    Every launch path calls :meth:`wait_ready` immediately before its actual
    launch (worker or verification run, audit seed, manager call).  The check
    re-reads the freeze marker after the blocking health request, so a freeze
    that starts during the health check or during preceding blocking setup
    cannot slip a launch through.  A wrapper that disappears while frozen seals
    a structured loss; a malformed marker fails closed.
    """

    def __init__(self, out_root: str | Path, *, release_guard: Any = None,
                 events: list[dict[str, Any]] | None = None):
        self.out_root = Path(out_root)
        self.release_guard = release_guard
        self.events = events if events is not None else []

    def wait_ready(self) -> None:
        while True:
            _wait_for_heartbeat_resume(self.out_root, self.events)
            if self.release_guard is not None:
                self.release_guard.check_health(require_armed=True)
            marker = _heartbeat_freeze_marker_path(self.out_root)
            if not marker.exists() and not marker.is_symlink():
                return
            # A freeze began while the health request was blocking.  Back off
            # briefly, wait for the resume, then take a fresh health/identity
            # check before launch.
            time.sleep(0.05)


def _read(path: str | Path, label: str, *, synthetic_fixture: bool = False) -> bytes:
    return S._read_authority_bytes(path, label, synthetic_fixture=synthetic_fixture)


def _json(path: str | Path, expected: str, label: str, *, synthetic_fixture: bool = False) -> dict[str, Any]:
    raw = _read(path, label, synthetic_fixture=synthetic_fixture)
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ProductionStop(f"{label} differs from its pin")
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ProductionStop(f"{label} is not valid JSON") from exc
    if not isinstance(payload, dict):
        raise ProductionStop(f"{label} must be a JSON object")
    return payload


def _mapping_sha(value: Mapping[str, Any]) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode()).hexdigest()


def _sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha_file(path: str | Path) -> str:
    return _sha_bytes(_read(path, "bound file"))


def _utc(value: str) -> datetime:
    if not isinstance(value, str) or not S.UTC.fullmatch(value):
        raise ProductionStop(f"invalid UTC timestamp {value!r}")
    try:
        return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError as exc:
        raise ProductionStop(f"invalid UTC timestamp {value!r}") from exc


def _utc_now(now: datetime | None = None) -> datetime:
    if now is None:
        return datetime.now(timezone.utc)
    if now.tzinfo is None:
        return now.replace(tzinfo=timezone.utc)
    return now.astimezone(timezone.utc)


def _module_candidates(module: str) -> tuple[str, ...]:
    if not isinstance(module, str) or not module:
        return ()
    base = module.replace(".", "/")
    return (base + ".py", base + "/__init__.py",
            "src/" + base + ".py", "src/" + base + "/__init__.py")


def _resolve_relative(rel: str, level: int, module: str | None) -> str | None:
    if level <= 0:
        return module
    parts = list(Path(rel).with_suffix("").parts)
    if parts and parts[-1] == "__init__":
        base = parts[:-1]
    else:
        base = parts[:-1]
    if len(base) < level - 1:
        return None
    prefix_parts = base[:len(base) - (level - 1)] if level > 1 else base
    prefix = ".".join(prefix_parts)
    return prefix + (("." + module) if module else "")


def import_closure(root: str | Path, entries: Sequence[str]) -> set[str]:
    """Mechanically collect the local import closure below *root*."""
    root = Path(root)
    seen: set[str] = set()
    queue = [str(Path(entry).as_posix()) for entry in entries]
    while queue:
        rel = queue.pop()
        if rel in seen:
            continue
        path = root / rel
        if not path.is_file():
            continue
        seen.add(rel)
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, SyntaxError):
            continue
        modules: list[str] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modules.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                resolved = _resolve_relative(rel, node.level, node.module)
                if resolved:
                    modules.append(resolved)
                    for alias in node.names:
                        if alias.name != "*":
                            modules.append(resolved + "." + alias.name)
        for module in modules:
            for candidate in _module_candidates(module):
                if candidate not in seen and (root / candidate).is_file():
                    queue.append(candidate)
    return seen


def required_paper_pins(repo: str | Path | None = None) -> set[str]:
    root = Path(repo) if repo is not None else Path(__file__).resolve().parents[2]
    entries = [relative for relative in REQUIRED_PAPER_PINS if (root / relative).is_file()]
    return import_closure(root, entries)


def required_harness_pins(runtime: Mapping[str, Any]) -> set[str]:
    root = Path(runtime["harness_root"])
    entries = [relative for relative in REQUIRED_HARNESS_PINS if (root / relative).is_file()]
    return import_closure(root, entries)


def load_production_note(path: str | Path, expected_sha256: str) -> tuple[dict[str, str], str]:
    raw = _read(path, "signed production note")
    digest = _sha_bytes(raw)
    if digest != expected_sha256:
        raise ProductionStop("the signed production note SHA-256 differs from the launch input")
    try:
        text = raw.decode("utf-8")
    except UnicodeError as exc:
        raise ProductionStop("the signed production note is not UTF-8") from exc
    if "approved: false" in text:
        raise ProductionStop("the production note contains approved: false")
    blocks = S._fenced_blocks(text)
    if not blocks:
        raise ProductionStop("the signed production note has no fenced binding block")
    fields: dict[str, str] = {}
    for line in blocks[-1]:
        match = re.fullmatch(r"([a-z_0-9]+): (.*)", line)
        if not match or match.group(1) in fields:
            raise ProductionStop("the signed production note block is malformed or repeats a key")
        fields[match.group(1)] = match.group(2).strip()
    if set(fields) != PRODUCTION_NOTE_KEYS:
        raise ProductionStop(f"the signed production note keys differ from {sorted(PRODUCTION_NOTE_KEYS)}")
    if fields["approved"] != "true" or fields["stage"] != STAGE or \
            fields["classification"] != CLASSIFICATION:
        raise ProductionStop("the note is not an approved D.3c production note")
    for key in ("signed_by", "signed_utc"):
        if not fields[key] or fields[key].startswith("<"):
            raise ProductionStop(f"the signed production note has an unsigned {key}")
    _utc(fields["signed_utc"])
    for key in ("paper_commit", "harness_commit"):
        if not S.COMMIT.fullmatch(fields[key]):
            raise ProductionStop(f"the signed production note has an invalid {key}")
    for key in ("launch_spec_sha256", "independent_review_commit", "launch_id_and_fresh_attempt_root"):
        if fields[key] == "<pin>":
            continue
        if not fields[key] or "<" in fields[key] or ">" in fields[key]:
            raise ProductionStop(f"the signed production note has an unresolved {key}")
    if fields["launch_spec_sha256"] != "<pin>" and not S.HEX.fullmatch(fields["launch_spec_sha256"]):
        raise ProductionStop("the signed production note has an invalid launch_spec_sha256")
    if fields["independent_review_commit"] != "<pin>" and not S.COMMIT.fullmatch(fields["independent_review_commit"]):
        raise ProductionStop("the signed production note has an invalid independent_review_commit")
    if fields["baseline_policy"] != "counted_in_w" or fields["verify_seed_policy"] != "per_call":
        raise ProductionStop("the signed production note does not bind the author-selected D.3c policies")
    return fields, digest


def load_production_spec(path: str | Path, expected_sha256: str) -> tuple[R.LaunchSpec, str]:
    raw = _read(path, "production launch spec")
    digest = _sha_bytes(raw)
    if digest != expected_sha256:
        raise ProductionStop("the production launch spec SHA-256 differs from the signed note")
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ProductionStop(f"the production launch spec is invalid: {exc}") from exc
    try:
        spec = R.LaunchSpec.from_launch(payload)
    except R.D3CRunnerError as exc:
        raise ProductionStop(str(exc)) from exc
    if spec.stage != STAGE:
        raise ProductionStop("the production driver accepts only stage d3c_t1_descriptive")
    if spec.baseline_policy != "counted_in_w" or spec.verify_seed_policy != "per_call" or \
            spec.fixed_verify_call_index is not None:
        raise ProductionStop("D.3c production fixes counted_in_w and per_call with no fixed call index")
    if tuple(spec.nodes) != tuple(N.NODES):
        raise ProductionStop("the production driver requires the three pinned nodes")
    if len(roster_units(spec)) != 144:
        raise ProductionStop("the production roster is not exactly 144 campaigns")
    return spec, digest


def load_production_runtime(path: str | Path, expected_sha256: str) -> tuple[dict[str, Any], str]:
    raw = _read(path, "production runtime")
    digest = _sha_bytes(raw)
    if digest != expected_sha256:
        raise ProductionStop("the production runtime SHA-256 differs from the launch spec")
    try:
        runtime = json.loads(raw.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ProductionStop(f"the production runtime is invalid: {exc}") from exc
    if not isinstance(runtime, dict) or runtime.get("schema") != RUNTIME_SCHEMA:
        raise ProductionStop(f"the production runtime must use {RUNTIME_SCHEMA}")
    return runtime, digest


def roster_units(spec: R.LaunchSpec) -> list[tuple[str, str, int]]:
    """Root-major production roster: (arm, node, seed), one root = node/seed.

    The scheduled unit is one complete task/start with its four arms and audits;
    campaign records still identify arm/node/seed and C7 orders its table
    independently.
    """
    units: list[tuple[str, str, int]] = []
    for node in spec.nodes:
        for seed in spec.instance_seeds[node]:
            for arm in spec.arms:
                units.append((arm, node, seed))
    return units


def root_units(spec: R.LaunchSpec) -> list[tuple[str, int]]:
    return [(node, seed) for node in spec.nodes for seed in spec.instance_seeds[node]]


def assert_production_roster(spec: R.LaunchSpec) -> dict[str, Any]:
    units = roster_units(spec)
    expected = [(arm, node, seed) for node in N.NODES
                for seed in range(N.INSTANCE_BLOCKS[node][0], N.INSTANCE_BLOCKS[node][1] + 1)
                for arm in O.ARMS]
    if units != expected or len(units) != 144:
        raise ProductionStop("the production roster differs from 3 nodes x 12 seeds x 4 arms")
    if any(seed in N.SMOKE_INSTANCE_SEEDS for _arm, _node, seed in units):
        raise ProductionStop("a smoke instance seed appears in the production roster")
    return {"roster": len(units), "roots": len(root_units(spec)),
            "nodes": list(spec.nodes), "arms": list(spec.arms),
            "instance_seeds": {node: list(spec.instance_seeds[node]) for node in spec.nodes}}


def build_constants(path: str | Path, expected_sha256: str, nodes: Sequence[str]):
    """Load the per-node A1/A2 vectors and the controller noise scales.

    The controller scale is structural: sigma_local = sigma_structural =
    sigma_node and delta_n = 0.0 for every node.  C7 alone divides by
    sigma_joint.
    """
    from r1.c3.d3 import adapter
    raw = _read(path, "A2 constants")
    if _sha_bytes(raw) != expected_sha256:
        raise ProductionStop("A2 constants differ from their launch-spec pin")
    try:
        obj = json.loads(raw.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ProductionStop("A2 constants are not valid JSON") from exc
    entries = obj.get("nodes") if isinstance(obj, dict) else None
    if not isinstance(entries, dict):
        raise ProductionStop("A2 constants lack the nodes table")
    if set(nodes) - set(entries):
        raise ProductionStop(f"A2 constants miss nodes {sorted(set(nodes) - set(entries))}")
    vectors: dict[str, dict[str, tuple[float, ...]]] = {"A1": {}, "A2": {}}
    noise: dict[str, dict[str, float]] = {}
    for node in nodes:
        entry = entries[node]
        if not isinstance(entry, dict):
            raise ProductionStop(f"A2 constants entry for {node} is malformed")
        sigma = float(entry["sigma_node"])
        if not math.isfinite(sigma) or sigma <= 0:
            raise ProductionStop(f"{node} sigma_node is invalid")
        for arm in ("A1", "A2"):
            if arm not in entry or not isinstance(entry[arm], list) or len(entry[arm]) != 12:
                raise ProductionStop(f"{node} {arm} vector is malformed")
            values = tuple(float(value) for value in entry[arm])
            if any(not math.isfinite(value) for value in values):
                raise ProductionStop(f"{node} {arm} vector is not finite")
            vectors[arm][node] = values
        noise[node] = {"sigma_node": sigma, "sigma_local": sigma,
                       "sigma_structural": sigma, "delta_n": 0.0}
    return adapter.Constants(vectors=vectors, noise=noise, ladder={})


def _validate_env_record(name: str, record: Any, node: str) -> dict[str, Any]:
    if name != NODE_ENVIRONMENTS[node]:
        raise ProductionStop(f"{node} must use worker environment {NODE_ENVIRONMENTS[node]}")
    if not isinstance(record, dict) or set(record) != ENV_KEYS:
        raise ProductionStop(f"environment {name} must carry exactly {sorted(ENV_KEYS)}")
    if not isinstance(record["python"], str) or not record["python"].startswith("/"):
        raise ProductionStop(f"environment {name} python must be an absolute path")
    for key in ("python_version", "numpy"):
        if not isinstance(record[key], str) or not record[key]:
            raise ProductionStop(f"environment {name} {key} must be a non-empty string")
    if node in CUDA_IMAGE_NODES:
        if not isinstance(record["torch"], str) or not record["torch"] or record["jax"] is not None:
            raise ProductionStop(f"{node} uses torch312 and must bind torch with no JAX")
    elif node == BREAKOUT_NODE:
        if not isinstance(record["jax"], str) or not record["jax"] or record["torch"] is not None:
            raise ProductionStop("Breakout uses jax312 and must bind JAX with no torch")
        if record["xla_python_client_preallocate"] is not False:
            raise ProductionStop("Breakout requires XLA_PYTHON_CLIENT_PREALLOCATE=false")
    else:
        raise ProductionStop(f"unknown production node {node}")
    if type(record["xla_python_client_preallocate"]) is not bool:
        raise ProductionStop("environment xla_python_client_preallocate must be boolean")
    expected = EXPECTED_WORKER_ENV[name]
    for field, value in expected.items():
        if record[field] != value:
            raise ProductionStop(f"environment {name} {field} differs from the pinned {value!r}")
    return {"name": name, **record}


def validate_node_spec(node: str, spec: R.LaunchSpec, runtime: Mapping[str, Any]) -> dict[str, Any]:
    nodes = runtime.get("nodes")
    if not isinstance(nodes, dict) or set(nodes) != set(spec.nodes):
        raise ProductionStop("runtime nodes must cover exactly the launch nodes")
    cfg = nodes[node]
    if not isinstance(cfg, dict) or set(cfg) != NODE_CONFIG_KEYS:
        raise ProductionStop(f"runtime node config {node} must carry exactly {sorted(NODE_CONFIG_KEYS)}")
    if cfg["node_spec_sha256"] != spec.node_spec_sha256[node]:
        raise ProductionStop(f"{node} runtime node_spec_sha256 differs from the launch spec")
    _refuse = S._refuse_protected_runtime_path(cfg["node_spec_path"], f"{node} node spec")
    raw = _read(cfg["node_spec_path"], f"{node} node spec")
    if _sha_bytes(raw) != spec.node_spec_sha256[node]:
        raise ProductionStop(f"{node} node spec differs from its launch pin")
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ProductionStop(f"{node} node spec is not valid JSON") from exc
    if not isinstance(payload, dict):
        raise ProductionStop(f"{node} node spec must be an object")
    if payload.get("name") != node:
        raise ProductionStop(f"node spec name {payload.get('name')!r} differs from {node!r}")
    if payload.get("suite") != N.NODE_SUITES[node]:
        raise ProductionStop(f"{node} node spec suite differs from {N.NODE_SUITES[node]!r}")
    if payload.get("metric_direction") != spec.metric_directions[node]:
        raise ProductionStop(f"{node} metric direction differs from the launch pin")
    metric = payload.get("metric_name")
    if not isinstance(metric, str) or not metric.strip():
        raise ProductionStop(f"{node} node spec has no metric_name")
    budget = payload.get("run_budget")
    if not isinstance(budget, dict) or budget.get("kind") not in ("steps", "seconds", "minutes") or \
            type(budget.get("value")) is not int or budget["value"] <= 0:
        raise ProductionStop(f"{node} node spec run_budget is malformed")
    if payload.get("isolation") is None:
        raise ProductionStop(f"{node} must use the reviewed isolated node spec")
    env_name = cfg["environment"]
    env_record = runtime.get("environments", {}).get(env_name) if isinstance(runtime.get("environments"), dict) else None
    env = _validate_env_record(env_name, env_record, node)
    if cfg["interpreter"] != env["python"]:
        raise ProductionStop(f"{node} interpreter differs from its environment python")
    if env_name == "jax312" and runtime.get("environments", {}).get("jax312", {}).get(
            "xla_python_client_preallocate") is not False:
        raise ProductionStop("jax312 must bind XLA_PYTHON_CLIENT_PREALLOCATE=false")
    if type(cfg["measured_run_seconds"]) not in (int, float) or \
            not math.isfinite(float(cfg["measured_run_seconds"])) or cfg["measured_run_seconds"] <= 0:
        raise ProductionStop(f"{node} measured_run_seconds must be finite and positive")
    return {"node": node, "suite": payload["suite"], "metric_name": metric,
            "metric_direction": payload["metric_direction"], "run_budget": budget,
            "environment": env_name, "interpreter": cfg["interpreter"],
            "measured_run_seconds": float(cfg["measured_run_seconds"])}


def _validate_node_links(root: Path, node: str, cfg: Mapping[str, Any]) -> None:
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ProductionStop(f"{node} node_dir is absent, not a directory, or a symlink")
    entries = sorted(root.iterdir(), key=lambda p: p.name)
    data = root / "data"
    for entry in entries:
        if entry.name == "data":
            continue
        if entry.is_symlink():
            raise ProductionStop(f"{node} has an extra top-level symlink {entry.name}")
    if node == BREAKOUT_NODE:
        if data.exists() or data.is_symlink():
            raise ProductionStop("Breakout must use the no-data simulator path without a data directory")
        if cfg.get("dataset_manifest_sha256") is not None:
            raise ProductionStop("Breakout must not bind a dataset manifest")
        if cfg.get("data_path") != "none":
            raise ProductionStop("Breakout data_path must be 'none'")
        return
    if not data.is_symlink():
        raise ProductionStop(f"{node} must keep data as a top-level external symlink")
    target = data.resolve()
    if not target.is_dir() or target.is_relative_to(root.resolve()):
        raise ProductionStop(f"{node} data symlink must resolve to an external dataset directory")
    expected = cfg.get("dataset_manifest_sha256")
    if not isinstance(expected, str) or not S.HEX.fullmatch(expected):
        raise ProductionStop(f"{node} binds no valid dataset manifest sha256")
    manifest_path = target / "data_manifest.json"
    if manifest_path.is_symlink() or not manifest_path.is_file():
        raise ProductionStop(f"{node} data manifest is absent or not a regular file")
    manifest = _read(manifest_path, f"{node} data manifest")
    if _sha_bytes(manifest) != expected:
        raise ProductionStop(f"{node} dataset manifest differs from its bound sha256")
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        current = Path(dirpath)
        for name in list(dirnames) + list(filenames):
            path = current / name
            if current == root and name == "data":
                continue
            if path.is_symlink():
                raise ProductionStop(f"{node} has a nested or extra symlink {path.relative_to(root)}")


def validate_node_tree(node: str, spec: R.LaunchSpec, runtime: Mapping[str, Any]) -> dict[str, Any]:
    cfg = runtime["nodes"][node]
    root = Path(cfg["node_dir"])
    S._refuse_protected_runtime_path(root, f"{node} node_dir")
    _validate_node_links(root, node, cfg)
    try:
        digest, manifest = S._node_code_manifest(root)
    except PUBLIC_ERROR as exc:
        raise ProductionStop(str(exc)) from exc
    if digest != cfg["start_code_sha256"]:
        raise ProductionStop(f"{node} node-kit code manifest differs from its runtime start_code_sha256")
    return {"node": node, "node_dir": str(root), "start_code_sha256": digest,
            "dataset_manifest_sha256": cfg["dataset_manifest_sha256"],
            "files": len(manifest["files"]),
            "data_path": cfg["data_path"]}


def dataset_map_digest(runtime: Mapping[str, Any]) -> str:
    return _mapping_sha({node: runtime["nodes"][node]["dataset_manifest_sha256"]
                         for node in sorted(runtime["nodes"])})


def start_code_map_digest(runtime: Mapping[str, Any]) -> str:
    return _mapping_sha({node: runtime["nodes"][node]["start_code_sha256"]
                         for node in sorted(runtime["nodes"])})


def validate_node_roots(spec: R.LaunchSpec, runtime: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(runtime.get("nodes"), dict) or set(runtime["nodes"]) != set(spec.nodes):
        raise ProductionStop("runtime nodes differ from the launch nodes")
    records = {}
    for node in spec.nodes:
        spec_record = validate_node_spec(node, spec, runtime)
        tree_record = validate_node_tree(node, spec, runtime)
        records[node] = {**spec_record, **tree_record}
    if spec.pins["dataset"] != dataset_map_digest(runtime):
        raise ProductionStop("launch-spec dataset pin differs from the per-node dataset manifest map")
    if spec.pins["start_code"] != start_code_map_digest(runtime):
        raise ProductionStop("launch-spec start_code pin differs from the per-node node-kit map")
    return records


def validate_cgroup_scopes(runtime: Mapping[str, Any], spec: R.LaunchSpec, *, live: bool = False) -> dict[str, Any]:
    driver = runtime.get("driver_cgroup_scope")
    worker = runtime.get("worker_cgroup_parent")
    if not isinstance(driver, str) or not driver or not driver.startswith("/") or \
            not isinstance(worker, str) or not worker or not worker.startswith("/"):
        raise ProductionStop("driver_cgroup_scope and worker_cgroup_parent must be absolute cgroup v2 paths")
    if driver == worker:
        raise ProductionStop("driver and worker cgroup scopes must be siblings, not the same path")
    dp, wp = Path(driver), Path(worker)
    if (dp.name != "driver" or wp.name != "workers" or dp.parent != wp.parent
            or not scope_gate.UNIT.fullmatch(dp.parent.name) or dp.parent.parent.name != "app.slice"
            or ".." in dp.parts or str(dp) != driver or str(wp) != worker):
        raise ProductionStop("require driver and workers sibling leaves inside the job scope")
    if not live:
        return {"driver_scope": driver, "worker_scope": worker, "parent": str(dp.parent),
                "delegated": True}
    for label, scope in (("driver", dp), ("worker", wp)):
        if scope.is_symlink() or not scope.is_dir():
            raise ProductionStop(f"{label} cgroup scope is not a concrete directory")
        if not (scope / "cgroup.procs").is_file() or not (scope / "cgroup.controllers").is_file():
            raise ProductionStop(f"{label} cgroup scope is not a delegated cgroup v2 scope")
    memory_max = (wp / "memory.max").read_text(encoding="ascii").strip()
    swap_max = (wp / "memory.swap.max").read_text(encoding="ascii").strip()
    expected = S._memory_limit_bytes(runtime["worker_memory_limit"])
    if not memory_max.isdigit() or int(memory_max) != expected:
        raise ProductionStop("worker cgroup memory.max differs from worker_memory_limit")
    if int(memory_max) < MIN_WORKER_MEMORY_BYTES:
        raise ProductionStop("worker cgroup memory.max is below 8 GiB")
    if swap_max != "0":
        raise ProductionStop("worker cgroup must set memory.swap.max=0")
    return {"driver_scope": driver, "worker_scope": worker, "parent": str(dp.parent),
            "delegated": True, "memory_max": memory_max, "memory_swap_max": swap_max}


def join_cgroup_preexec(worker_scope: str | Path):
    """Return a Linux preexec that joins the child into the worker scope."""
    path = Path(worker_scope) / "cgroup.procs"

    def join() -> None:
        if not path.is_file():
            raise OSError(f"cgroup.procs is absent: {path}")
        Path(path).write_text("0\n", encoding="ascii")
    return join


def run_fork_join_probe(driver_scope: str | Path, worker_scope: str | Path, *,
                        executor: Callable[[str, str], Mapping[str, Any]] | None = None) -> dict[str, Any]:
    """Prove a child can fork, join the worker scope and exit there."""
    if executor is not None:
        record = dict(executor(str(driver_scope), str(worker_scope)))
        if record.get("pass") is not True or not record.get("joined") or not record.get("child_pid"):
            raise ProductionStop("injected fork/join probe did not prove a joined child")
        return record
    if not sys.platform.startswith("linux"):
        raise ProductionStop("the live cgroup fork/join probe requires Linux")
    script = ("import json,os,sys;"
              "p=sys.argv[1];"
              "open(p+'/cgroup.procs','w').write('0\\n');"
              "print(json.dumps({'pid':os.getpid(),'cgroup':open('/proc/self/cgroup').read()}))")
    try:
        out = subprocess.check_output([sys.executable, "-c", script, str(worker_scope)],
                                      preexec_fn=join_cgroup_preexec(worker_scope), text=True,
                                      timeout=10)
        evidence = json.loads(out.strip().splitlines()[-1])
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError, IndexError) as exc:
        raise ProductionStop(f"cgroup fork/join probe failed: {exc}") from exc
    if not isinstance(evidence, dict) or type(evidence.get("pid")) is not int or \
            evidence["pid"] == os.getpid() or \
            "0::" + str(worker_scope).removeprefix("/sys/fs/cgroup") not in str(evidence.get("cgroup")).splitlines():
        raise ProductionStop("the fork/join probe child did not join the worker scope")
    return {"pass": True, "joined": True, "child_pid": evidence["pid"], "scope": str(worker_scope),
            "evidence": str(evidence.get("cgroup", ""))[:512]}


def arm_memory_requirements(spec: R.LaunchSpec, runtime: Mapping[str, Any], arm: str) -> dict[str, int]:
    if arm not in spec.arms:
        raise ProductionStop(f"arm {arm!r} is outside the launch roster")
    worker = runtime.get("worker_reserve_mib")
    sidecar = runtime.get("sidecar_reserve_mib")
    headroom = runtime.get("headroom_mib")
    for name, value in (("worker_reserve_mib", worker), ("sidecar_reserve_mib", sidecar),
                        ("headroom_mib", headroom)):
        if type(value) is not int or value < 0:
            raise ProductionStop(f"{name} must be a non-negative integer")
    worker_reserve = max(int(spec.worker["required_mib"]), worker, WORKER_RESERVE_MIN_MIB)
    headroom_mib = max(headroom, HEADROOM_MIN_MIB)
    sidecar_reserve = max(sidecar, SIDECAR_RESERVE_MIN_MIB) if arm == "A5" else 0
    required = worker_reserve + headroom_mib + sidecar_reserve
    minimum = A5_MIN_FREE_MIB if arm == "A5" else NON_A5_MIN_FREE_MIB
    if required < minimum:
        raise ProductionStop(f"{arm} admission threshold {required} MiB is below the signed minimum {minimum}")
    return {"worker_reserve_mib": worker_reserve, "headroom_mib": headroom_mib,
            "sidecar_reserve_mib": sidecar_reserve, "required_free_mib": required,
            "minimum_free_mib": minimum}


def admit_production_arm(arm: str, spec: R.LaunchSpec, runtime: Mapping[str, Any], *,
                         card: Mapping[str, Any], observation: Mapping[str, Any] | None,
                         sidecar_present: bool, deployment: Any | None = None) -> dict[str, Any]:
    req = arm_memory_requirements(spec, runtime, arm)
    worker = R.admit_worker_card(R.WorkerCard.from_mapping(dict(card)), req["required_free_mib"])
    if card.get("host") != spec.worker["host"] or card.get("gpu_uuid") != spec.worker["gpu_uuid"]:
        raise ProductionStop("host observation differs from the signed worker host/GPU")
    record: dict[str, Any] = {
        "schema": "r1_d3c_production_admission/v1", "arm": arm,
        "requirements": req, "sidecar_required": arm == "A5",
        "sidecar_present": sidecar_present, "worker": worker, "placement": None,
    }
    if arm == "A5":
        if not sidecar_present or observation is None or deployment is None:
            raise ProductionStop("A5 admission requires the owned sidecar and a host observation")
        base = P.Request.from_mapping(runtime["placement"])
        request = P.Request(
            host=base.host, mode=base.mode, worker_gpu_uuid=base.worker_gpu_uuid,
            sidecar_gpu_uuid=base.sidecar_gpu_uuid, endpoint_gpu_uuid=base.endpoint_gpu_uuid,
            required_worker_mib=req["worker_reserve_mib"],
            required_sidecar_mib=req["sidecar_reserve_mib"], headroom_mib=req["headroom_mib"],
            max_foreign_processes=0, deployment_digest=deployment.digest,
            lease_path=base.lease_path)
        placement = P.admit(request, P.Observation.from_mapping(dict(observation)))
        if worker["verdict"] != "PASS" or placement["verdict"] != "PASS":
            raise ProductionStop(f"A5 admission failed: worker={worker['verdict']} placement={placement['verdict']}")
        record["placement"] = placement
    else:
        if sidecar_present:
            raise ProductionStop(f"sidecar must be absent for {arm}")
        if worker["verdict"] != "PASS":
            raise ProductionStop(f"{arm} admission failed: {worker['reasons']}")
        record["placement"] = {"verdict": "PASS", "mode": "non_a5_no_sidecar",
                               "required_free_mib": req["required_free_mib"],
                               "free_mib": card.get("memory_free_mib")}
    record["verdict"] = "PASS"
    return record


def classify_resource_loss(arm: str, *, oom: bool, timed_out: bool, foreign_present: bool,
                           card_to_itself: bool) -> dict[str, Any] | None:
    """Classify a timeout/OOM under R1-CARD-SHARE and the A5 memory asymmetry."""
    if not (oom or timed_out):
        return None
    if foreign_present or not card_to_itself:
        return {"classification": "infrastructure_loss",
                "reason": "shared_card_resource_loss", "arm": arm,
                "oom": bool(oom), "timed_out": bool(timed_out), "foreign_present": bool(foreign_present)}
    if oom and arm == "A5":
        return {"classification": "proposal_failure", "reason": "a5_oom_beside_own_sidecar",
                "arm": arm, "oom": True, "timed_out": bool(timed_out), "foreign_present": False}
    if timed_out:
        return {"classification": "proposal_failure", "reason": "exclusive_card_time_budget",
                "arm": arm, "oom": bool(oom), "timed_out": True, "foreign_present": False}
    return {"classification": "proposal_failure", "reason": "exclusive_card_oom",
            "arm": arm, "oom": True, "timed_out": False, "foreign_present": False}


class NoReadTimeoutChat:
    """OpenAI-compatible chat with bounded connect and no read deadline (PD-3).

    The connection timeout bounds TCP/TLS set-up only.  Immediately after
    connect the socket timeout is set to ``None`` so a long generation never
    triggers a read timeout.  Health probes remain separately bounded.
    """

    def __init__(self, base_url: str, *, connect_timeout: float = DEFAULT_CONNECT_TIMEOUT_S,
                 connection_factory: Callable[..., Any] | None = None):
        if not (isinstance(connect_timeout, (int, float)) and math.isfinite(float(connect_timeout))
                and float(connect_timeout) > 0):
            raise ValueError("connect_timeout must be finite and positive")
        self.base_url = base_url.rstrip("/")
        self.connect_timeout = float(connect_timeout)
        parsed = urlparse(self.base_url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("base_url must be an http(s) URL")
        self._parsed = parsed
        self._factory = connection_factory or self._default_connection

    def _default_connection(self, host: str, port: int, scheme: str, timeout: float):
        cls = http.client.HTTPSConnection if scheme == "https" else http.client.HTTPConnection
        return cls(host, port, timeout=timeout)

    def __call__(self, payload: dict[str, Any]) -> tuple[str, dict[str, Any]]:
        url = self._parsed
        path = url.path.rstrip("/") + "/chat/completions"
        host, port = url.hostname, url.port
        try:
            conn = self._factory(host, port, url.scheme, self.connect_timeout)
            conn.connect()
        except (OSError, TimeoutError, http.client.HTTPException) as exc:
            raise TransportConnectError(f"bounded connect failed: {type(exc).__name__}: {exc}") from exc
        sock = getattr(conn, "sock", None)
        if sock is not None:
            sock.settimeout(NO_READ_DEADLINE_SENTINEL)
        try:
            conn.request("POST", path, body=json.dumps(payload).encode("utf-8"),
                         headers={"Content-Type": "application/json"})
            response = conn.getresponse()
            raw = response.read()
        except (OSError, TimeoutError, http.client.HTTPException) as exc:
            raise TransportConnectError(f"LLM transport failed: {type(exc).__name__}: {exc}") from exc
        finally:
            try:
                conn.close()
            except Exception:
                pass
        try:
            reply = json.loads(raw.decode("utf-8"))
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise TransportConnectError(f"LLM reply is not JSON: {exc}") from exc
        return str(reply["choices"][0]["message"]["content"]), dict(reply.get("usage") or {})


def attestation_digest(record: Mapping[str, Any]) -> str:
    return _sha_bytes(json.dumps(dict(record), sort_keys=True, separators=(",", ":"),
                                 allow_nan=False).encode())


def _validate_proposer_identity(runtime: Mapping[str, Any]) -> dict[str, Any]:
    identity = _json(runtime["proposer_identity_path"], runtime["proposer_identity_sha256"], "proposer identity")
    if set(identity) != PROPOSER_IDENTITY_KEYS:
        raise ProductionStop(f"production proposer identity must carry exactly {sorted(PROPOSER_IDENTITY_KEYS)}")
    for key in ("model_file_sha256", "server_build_sha256", "adapter_sha256"):
        if not isinstance(identity.get(key), str) or not S.HEX.fullmatch(identity[key]):
            raise ProductionStop(f"proposer identity {key} must be a sha256")
    if identity.get("context_tokens") != 32768 or identity.get("thinking") is not False or \
            identity.get("schema") != "manager_proposal/v2-diff" or identity.get("cache_prompt") is not False:
        raise ProductionStop("proposer identity does not bind the reviewed model/schema/settings")
    if not isinstance(identity.get("model"), str) or not identity["model"] or \
            not isinstance(identity.get("base_url"), str) or not identity["base_url"]:
        raise ProductionStop("proposer identity model/base_url is malformed")
    return identity


def _validate_original_attestation(runtime: Mapping[str, Any], spec: R.LaunchSpec,
                                   identity: Mapping[str, Any], *, not_before: str | None,
                                   now: datetime, require_fresh: bool = True) -> dict[str, Any]:
    receipt = _json(runtime["proposer_attestation_path"], runtime["proposer_attestation_sha256"],
                    "proposer host/GPU/lease attestation")
    if set(receipt) != ATTESTATION_KEYS or receipt.get("schema") != PROPOSER_ATTESTATION_SCHEMA or \
            receipt.get("host") != "TASL-7" or \
            receipt.get("gpu_model") not in set(spec.gpu_models.values()) or \
            receipt.get("gpu_uuid") == spec.worker["gpu_uuid"] or \
            receipt.get("base_url") != runtime["proposer"]["base_url"] or \
            not re.fullmatch(r"(GPU|MIG)-[0-9A-Za-z][0-9A-Za-z/\-]{7,}", str(receipt.get("gpu_uuid", ""))) or \
            not isinstance(receipt.get("lease_path"), str) or not receipt["lease_path"] or \
            receipt.get("lease_held") is not True or type(receipt.get("pid")) is not int or receipt["pid"] <= 0 or \
            receipt.get("model_file_sha256") != identity["model_file_sha256"] or \
            receipt.get("server_build_sha256") != identity["server_build_sha256"]:
        raise ProductionStop("the proposer host/GPU/lease attestation is incomplete, stale, or binds another identity")
    observed = _utc(receipt.get("observed_utc"))
    if not_before is not None and receipt["observed_utc"] < not_before:
        raise ProductionStop("the proposer attestation predates the signed note")
    age = (now - observed).total_seconds()
    if age < -PROPOSER_ATTESTATION_FUTURE_SKEW_S:
        raise ProductionStop("the proposer attestation is from the future")
    if require_fresh and age > PROPOSER_ATTESTATION_MAX_AGE_S:
        raise ProductionStop("the proposer attestation is older than 24 hours or from the future")
    return dict(receipt)


def validate_renewal_record(record: Any, previous: Mapping[str, Any], identity: Mapping[str, Any],
                            *, now: datetime) -> dict[str, Any]:
    if not isinstance(record, dict) or set(record) != RENEWAL_KEYS or \
            record.get("schema") != RENEWAL_SCHEMA:
        raise ProductionStop(f"a proposer renewal must use exactly {RENEWAL_SCHEMA} and its keys")
    if record.get("renewal_of_sha256") != attestation_digest(previous):
        raise ProductionStop("a proposer renewal does not link to the prior attestation digest")
    observed = _utc(record.get("observed_utc"))
    prev_observed = _utc(previous.get("observed_utc"))
    if observed <= prev_observed:
        raise ProductionStop("a proposer renewal must be strictly later than the previous observation")
    if (observed - prev_observed).total_seconds() > ATTESTATION_RENEWAL_MAX_GAP_S:
        raise ProductionStop("a proposer renewal gap exceeds 12 hours")
    if (now - observed).total_seconds() < -PROPOSER_ATTESTATION_FUTURE_SKEW_S:
        raise ProductionStop("a proposer renewal is from the future")
    fixed = ("host", "gpu_uuid", "gpu_model", "base_url", "lease_path", "pid",
             "model_file_sha256", "server_build_sha256")
    if any(record.get(key) != previous.get(key) for key in fixed):
        raise ProductionStop("a proposer renewal changes the live proposer identity, GPU, lease or model")
    if record.get("lease_held") is not True:
        raise ProductionStop("a proposer renewal must bind lease_held=true")
    if record.get("model_file_sha256") != identity["model_file_sha256"] or \
            record.get("server_build_sha256") != identity["server_build_sha256"] or \
            record.get("adapter_sha256") != identity["adapter_sha256"]:
        raise ProductionStop("a proposer renewal differs from the pinned model/server/adapter")
    if not isinstance(record.get("live_health_digest"), str) or \
            not S.HEX.fullmatch(record["live_health_digest"]):
        raise ProductionStop("a proposer renewal needs a live_health_digest sha256")
    return dict(record)


def validate_renewal_chain(runtime: Mapping[str, Any], spec: R.LaunchSpec,
                           identity: Mapping[str, Any], *, now: datetime,
                           not_before: str | None = None,
                           require_original_fresh: bool = True) -> dict[str, Any]:
    original = _validate_original_attestation(runtime, spec, identity, not_before=not_before, now=now,
                                              require_fresh=require_original_fresh)
    chain = [original]
    raw_chain = runtime.get("proposer_renewal_chain", [])
    if not isinstance(raw_chain, list):
        raise ProductionStop("proposer_renewal_chain must be a list")
    for row in raw_chain:
        chain.append(validate_renewal_record(row, chain[-1], identity, now=now))
    effective = chain[-1]
    last_observed = _utc(effective["observed_utc"])
    if (now - last_observed).total_seconds() > PROPOSER_ATTESTATION_MAX_AGE_S:
        raise ProductionStop("the proposer attestation chain has no valid renewal before expiry")
    return {"original": original, "chain": chain,
            "renewals": [dict(row) for row in chain[1:]],
            "chain_depth": len(chain), "effective": effective,
            "effective_digest": attestation_digest(effective),
            "effective_observed_utc": effective["observed_utc"]}


def build_renewal_record(previous: Mapping[str, Any], identity: Mapping[str, Any],
                         health: Mapping[str, Any], *, now: datetime) -> dict[str, Any]:
    observed = _utc_now(now).strftime("%Y-%m-%dT%H:%M:%SZ")
    health_digest = _sha_bytes(json.dumps(dict(health), sort_keys=True, separators=(",", ":"),
                                          allow_nan=False).encode())
    return {
        "schema": RENEWAL_SCHEMA, "renewal_of_sha256": attestation_digest(previous),
        "observed_utc": observed, "host": previous["host"], "gpu_uuid": previous["gpu_uuid"],
        "gpu_model": previous["gpu_model"], "base_url": previous["base_url"],
        "lease_path": previous["lease_path"], "lease_held": True, "pid": previous["pid"],
        "model_file_sha256": identity["model_file_sha256"],
        "server_build_sha256": identity["server_build_sha256"],
        "live_health_digest": health_digest, "adapter_sha256": identity["adapter_sha256"],
    }


def _probe_live_proposer(runtime: Mapping[str, Any], *, timeout: float = DEFAULT_HEALTH_TIMEOUT_S,
                         opener: Callable[..., Any] | None = None) -> tuple[dict[str, Any], Any]:
    base = runtime["proposer"]["base_url"].rstrip("/")
    parsed = urlparse(base)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ProductionStop("the live proposer base URL is malformed")
    health_url = f"{parsed.scheme}://{parsed.netloc}/health"
    open_fn = opener or urlopen
    try:
        with open_fn(health_url, timeout=timeout) as response:
            health = json.loads(response.read().decode("utf-8"))
        with open_fn(base + "/models", timeout=timeout) as response:
            models = json.loads(response.read().decode("utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ProductionStop(f"the live proposer health/model preflight failed: {exc}") from exc
    return health, models


def validate_live_proposer(runtime: Mapping[str, Any], spec: R.LaunchSpec, identity: Mapping[str, Any],
                           chain_state: Mapping[str, Any], *, opener: Callable[..., Any] | None = None) -> dict[str, Any]:
    effective = chain_state["effective"]
    health, models = _probe_live_proposer(runtime, opener=opener)
    if not isinstance(health, dict) or health.get("status") != "ok":
        raise ProductionStop("the live proposer health response is not ready")
    if health.get("pid") != effective["pid"] or health.get("gpu_uuid") != effective["gpu_uuid"] or \
            health.get("lease_path") != effective["lease_path"]:
        raise ProductionStop("the live proposer health identity differs from the attestation chain")
    ids = [row.get("id") for row in models.get("data", []) if isinstance(row, dict)] if isinstance(models, dict) else []
    if identity["model"] not in ids:
        raise ProductionStop("the live proposer does not expose the pinned model id")
    return {"health": "ok", "model": identity["model"], "base_url": runtime["proposer"]["base_url"],
            "health_payload": health,
            "effective_attestation_digest": chain_state["effective_digest"],
            "effective_observed_utc": chain_state["effective_observed_utc"],
            "live_health_digest": _sha_bytes(json.dumps(health, sort_keys=True, separators=(",", ":"),
                                                        allow_nan=False).encode())}


def production_root_check(runtime: Mapping[str, Any], spec: R.LaunchSpec, *, signed_utc: str,
                          now: datetime | None = None, opener: Callable[..., Any] | None = None,
                          renewals: Sequence[Mapping[str, Any]] | None = None,
                          renewal_interval_s: int = RENEWAL_DUE_AGE_S,
                          renewal_writer: Callable[[Mapping[str, Any]], None] | None = None) -> dict[str, Any]:
    """Recheck the live proposer at a root and renew the chain when due (PD-2)."""
    now = _utc_now(now)
    active = dict(runtime)
    current = list(renewals) if renewals is not None else list(runtime.get("proposer_renewal_chain", []))
    active["proposer_renewal_chain"] = current
    identity = _validate_proposer_identity(active)
    chain_state = validate_renewal_chain(active, spec, identity, now=now, not_before=signed_utc,
                                         require_original_fresh=False)
    live = validate_live_proposer(active, spec, identity, chain_state, opener=opener)
    added = None
    age = (now - _utc(chain_state["effective"]["observed_utc"])).total_seconds()
    if age >= renewal_interval_s:
        renewal = build_renewal_record(chain_state["effective"], identity, live["health_payload"], now=now)
        validate_renewal_record(renewal, chain_state["effective"], identity, now=now)
        current.append(renewal)
        added = renewal
        if renewal_writer is not None:
            renewal_writer(renewal)
    return {"schema": "r1_d3c_production_root_check/v1", "observed_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "chain_depth": len(chain_state["chain"]) + (1 if added else 0),
            "renewal_added": added is not None,
            "renewal_digest": attestation_digest(added) if added is not None else None,
            "effective_observed_utc": added["observed_utc"] if added is not None else chain_state["effective_observed_utc"],
            "renewals": current, "health": live["health"], "model": live["model"],
            "base_url": live["base_url"],
            "effective_attestation_digest": attestation_digest(added) if added is not None
            else live["effective_attestation_digest"],
            "live_health_digest": live["live_health_digest"]}


def attestation_root_check(runtime: Mapping[str, Any], spec: R.LaunchSpec, *, signed_utc: str,
                           now: datetime | None = None, opener: Callable[..., Any] | None = None) -> dict[str, Any]:
    return production_root_check(runtime, spec, signed_utc=signed_utc, now=now, opener=opener)


def enforce_sidecar_peak(peak_mib: Any, runtime: Mapping[str, Any]) -> None:
    reserve = runtime["sidecar_reserve_mib"]
    if isinstance(peak_mib, bool) or not isinstance(peak_mib, (int, float)) or \
            not math.isfinite(float(peak_mib)) or float(peak_mib) < 0:
        raise ProductionStop("sidecar peak memory is malformed")
    if float(peak_mib) > float(reserve):
        raise ProductionStop(f"sidecar peak {peak_mib} MiB exceeds reserve {reserve} MiB")


def pre_admit_a5(spec: R.LaunchSpec, runtime: Mapping[str, Any], card: Mapping[str, Any]) -> dict[str, Any]:
    req = arm_memory_requirements(spec, runtime, "A5")
    admission = R.admit_worker_card(R.WorkerCard.from_mapping(dict(card)), req["required_free_mib"])
    if card.get("host") != spec.worker["host"] or card.get("gpu_uuid") != spec.worker["gpu_uuid"]:
        raise ProductionStop("A5 pre-start host observation differs from the signed worker host/GPU")
    if admission["verdict"] != "PASS":
        raise ProductionStop(f"A5 pre-start card admission failed: {admission['reasons']}")
    return {"verdict": "PASS", "requirements": req, "worker": admission,
            "sidecar_present": False, "phase": "pre_start"}


def classify_driver_loss(exc: BaseException, state: Mapping[str, Any] | None = None) -> str | None:
    state = state or {}
    if state.get("shared_resource_loss"):
        return "shared_card_resource_loss"
    name = type(exc).__name__
    text = str(exc).lower()
    if name == "ManagerTransportStop" or "manager transport" in text or "transport failed" in text:
        return "manager_transport_loss"
    if "verify" in text and ("infrastructure" in text or "lost" in text or "stop_verify" in text):
        return "lost_verification_run"
    if "lost connection" in text:
        return "confirmed_lost_connection"
    if "shared_card_resource_loss" in text or "shared-card resource loss" in text:
        return "shared_card_resource_loss"
    return None


def production_loss_plan(loss_type: str | None, runtime: Mapping[str, Any] | None = None, *,
                         prior_losses_same_unit: int = 0,
                         escalation_authorized: bool = False,
                         recovery_context: Mapping[str, Any] | None = None,
                         completed_campaigns: Sequence[str] = (),
                         rerun_campaigns: Sequence[str] | None = None,
                         affected_unit: str | None = None) -> dict[str, Any] | None:
    if loss_type is None:
        return None
    validate_recovery_policy(runtime if isinstance(runtime, Mapping) else {})
    context = dict(recovery_context or {})
    args = {
        "confirmed_terminal_state": context.get("confirmed_terminal_state") is True,
        "charges_reconciled": context.get("charges_reconciled") is True,
        "leases_reconciled": context.get("leases_reconciled") is True,
        "inputs_unchanged": context.get("inputs_unchanged") is True,
        "fresh_path": context.get("fresh_path") is True,
        "same_hardware_class": context.get("same_hardware_class") is True,
    }
    return plan_recovery(loss_type, prior_losses_same_unit=prior_losses_same_unit,
                         escalation_authorized=escalation_authorized,
                         completed_campaigns=completed_campaigns, rerun_campaigns=rerun_campaigns,
                         affected_unit=affected_unit, **args)


def arm_release_guard(runtime: Mapping[str, Any], *, env: Mapping[str, str],
                      wrapper_pid: int, driver_pid: int,
                      opener: Callable[..., Any] | None = None) -> ReleaseGuard:
    cfg = validate_watchdog_config(runtime)
    attestation = validate_watchdog_attestation(runtime)
    token = env.get(cfg["token_env"])
    if not token:
        raise ProductionStop(f"release watchdog token environment {cfg['token_env']} is missing")
    guard = ReleaseGuard(cfg["base_url"], token, opener=opener)
    guard.bind_watchdog_identity(attestation)
    guard.check_health(require_armed=False)
    guard.heartbeat(wrapper_pid, driver_pid)
    guard.check_health(require_armed=True, require_advance=True)
    return guard


REQUIRED_RUNTIME = frozenset({
    "schema", "harness_root", "constants_path", "arms_record_path", "a3_artifacts", "a5_artifacts",
    "a5_base", "a5_host_config", "a5_manifest_path", "proposer", "proposer_identity_path",
    "proposer_identity_sha256", "proposer_attestation_path", "proposer_attestation_sha256",
    "proposer_renewal_chain", "sidecar_url", "sidecar_command", "sidecar_runtime_path",
    "sidecar_reserve_mib", "worker_reserve_mib", "headroom_mib", "placement", "lease_paths",
    "own_pids", "worker_pids", "worker_cpu_list", "worker_memory_limit", "worker_cgroup_parent",
    "driver_cgroup_scope", "driver_interpreter", "driver_environment", "environments", "nodes",
    "paper_file_pins", "harness_file_pins", "unisolated_reason", "worker_retry_policy",
    "audit_placement", "argv_file_pins", "pinned_argv", "argv_argument_kinds",
    "batch_dependencies", "launch_fixtures", "call80_prompt_measurement",
    "watchdog_attestation_path", "watchdog_attestation_sha256",
    "host_hard_limit",
})


def _validate_argv_literal(value: str, trail: str) -> None:
    if not isinstance(value, str) or not value or value != value.strip() or \
            any(char.isspace() for char in value) or "/" in value or "\\" in value or \
            value.startswith(("http:", "https:")):
        raise ProductionStop(f"argv literal {trail} is malformed")


def _normalise_endpoint(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value or value != value.strip():
        raise ProductionStop(f"{label} must be an http(s) URL")
    parsed = urlparse(value)
    try:
        port = parsed.port
    except ValueError as exc:
        raise ProductionStop(f"{label} has an invalid port") from exc
    if parsed.scheme not in {"http", "https"} or not parsed.hostname or \
            parsed.username is not None or parsed.password is not None or \
            parsed.query or parsed.fragment or port is not None and not 0 < port < 65536:
        raise ProductionStop(f"{label} must be an http(s) URL without credentials, query or fragment")
    return value.rstrip("/")


def _validate_argv_flag_kinds(role: str, argv: Sequence[str], kinds: Sequence[str]) -> None:
    allowed = ARGV_FLAG_KINDS.get(role)
    if allowed is None:
        return
    index = 0
    while index < len(argv):
        token, kind = argv[index], kinds[index]
        if token == "--":
            if kind != "literal":
                raise ProductionStop(f"argv separator {role}[{index}] must be literal")
            index += 1
            continue
        if token.startswith("--"):
            if token not in allowed:
                raise ProductionStop(f"argv flag {token} in role {role} is not declared")
            if kind != "literal":
                raise ProductionStop(f"argv flag {token} in role {role} must be literal")
            if index + 1 >= len(argv):
                raise ProductionStop(f"argv flag {token} in role {role} lacks a value")
            expected = allowed[token]
            if kinds[index + 1] != expected:
                raise ProductionStop(
                    f"argv flag {token} in role {role} must be declared kind {expected}")
            index += 2
            continue
        index += 1


def validate_argv_binding(runtime: Mapping[str, Any]) -> None:
    pinned = runtime.get("pinned_argv")
    if not isinstance(pinned, dict) or not pinned:
        raise ProductionStop("runtime pinned_argv must list every bound argv")
    required_roles = {"sidecar", "wrapper", "watchdog", "heartbeat"}
    if required_roles - set(pinned):
        raise ProductionStop(f"pinned_argv lacks required roles {sorted(required_roles - set(pinned))}")
    if pinned.get("sidecar") != runtime.get("sidecar_command"):
        raise ProductionStop("sidecar_command differs from pinned_argv.sidecar")
    argv_pins = runtime.get("argv_file_pins")
    if not isinstance(argv_pins, dict):
        raise ProductionStop("runtime argv_file_pins must be an object")
    kinds_map = runtime.get("argv_argument_kinds")
    if not isinstance(kinds_map, dict):
        raise ProductionStop("runtime argv_argument_kinds must be an object")
    if set(kinds_map) != set(pinned):
        raise ProductionStop("runtime argv_argument_kinds must declare exactly the pinned argv roles")
    for role, argv in pinned.items():
        if not isinstance(role, str) or not isinstance(argv, list) or not argv or \
                any(not isinstance(arg, str) or not arg for arg in argv):
            raise ProductionStop(f"pinned argv {role!r} is malformed")
        kinds = kinds_map.get(role)
        if not isinstance(kinds, list) or len(kinds) != len(argv):
            raise ProductionStop(f"argv_argument_kinds[{role!r}] must align one-to-one with pinned_argv")
        previous: str | None = None
        for index, (arg, kind) in enumerate(zip(argv, kinds)):
            if not isinstance(kind, str) or kind not in ARGV_ARGUMENT_KINDS:
                raise ProductionStop(f"argv_argument_kinds[{role!r}][{index}] is not a declared kind")
            remote_watchdog = role == "watchdog" and previous in {
                "--proposer-dir", "--lease", "--token-file"} and kind != "literal"
            if (arg.startswith("/") or ("/" in arg and not arg.startswith("-"))) and not remote_watchdog:
                if arg not in argv_pins and kind != "url" and kind != "launch_material" and \
                        kind != "fresh_root" and kind != "dir" and kind != "private_token":
                    raise ProductionStop(
                        f"argv path {arg} in role {role} is not pinned in argv_file_pins")
            if kind == "literal":
                _validate_argv_literal(arg, f"{role}[{index}]")
            elif kind in ARGV_PLACEHOLDERS and arg not in ARGV_PLACEHOLDERS[kind]:
                raise ProductionStop(f"argv placeholder {role}[{index}] is malformed for {kind}")
            previous = arg
        _validate_argv_flag_kinds(role, argv, kinds)


def _argv_flag_value(argv: Sequence[str], flag: str) -> str:
    """Return the single value bound to ``flag`` in a pinned argv list."""
    positions = [index for index, token in enumerate(argv) if token == flag]
    if len(positions) != 1:
        raise ProductionStop(f"argv must bind {flag} exactly once")
    index = positions[0] + 1
    if index >= len(argv) or argv[index].startswith("-"):
        raise ProductionStop(f"argv flag {flag} lacks a value")
    return argv[index]


def validate_watchdog_config(runtime: Mapping[str, Any]) -> dict[str, Any]:
    cfg = runtime.get("watchdog")
    if not isinstance(cfg, dict) or set(cfg) != WATCHDOG_CONFIG_KEYS:
        raise ProductionStop(f"runtime watchdog must carry exactly {sorted(WATCHDOG_CONFIG_KEYS)}")
    parsed = urlparse(cfg["base_url"]) if isinstance(cfg["base_url"], str) else None
    if parsed is None or parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ProductionStop("watchdog base_url must be an http(s) URL")
    if parsed.username is not None or parsed.password is not None or parsed.query or parsed.fragment:
        raise ProductionStop("watchdog base_url must not carry credentials, query or fragment")
    try:
        client_port = parsed.port
    except ValueError as exc:
        raise ProductionStop("watchdog base_url has an invalid port") from exc
    if client_port is None or not 0 < client_port < 65536:
        raise ProductionStop("watchdog base_url must bind an explicit port")
    if not isinstance(cfg["token_env"], str) or not re.fullmatch(r"[A-Z][A-Z0-9_]{2,}", cfg["token_env"]):
        raise ProductionStop("watchdog token_env must be an environment variable name")
    for role in ("wrapper", "watchdog", "heartbeat"):
        path = cfg.get(role + "_path")
        digest = cfg.get(role + "_sha256")
        if not isinstance(path, str) or not Path(path).is_absolute() or \
                not isinstance(digest, str) or not S.HEX.fullmatch(digest):
            raise ProductionStop(f"watchdog {role} path/sha256 is malformed")
        if _sha_file(path) != digest:
            raise ProductionStop(f"watchdog {role} differs from its bound sha256")
        argv = cfg.get(role + "_argv")
        if not isinstance(argv, list) or not argv or any(not isinstance(arg, str) or not arg for arg in argv):
            raise ProductionStop(f"watchdog {role}_argv is malformed")
    if runtime["pinned_argv"].get("wrapper") != cfg["wrapper_argv"] or \
            runtime["pinned_argv"].get("watchdog") != cfg["watchdog_argv"] or \
            runtime["pinned_argv"].get("heartbeat") != cfg["heartbeat_argv"]:
        raise ProductionStop("pinned_argv differs from the watchdog wrapper/watchdog/heartbeat argv")
    # The client endpoint and the watchdog listener must bind the same port.
    # The host part may differ: TASL-2 routinely reaches the TASL-7 peer by a
    # routable Tailscale address while the listener binds its own interface.
    listener_port_text = _argv_flag_value(cfg["watchdog_argv"], "--port")
    if not re.fullmatch(r"[0-9]{1,5}", listener_port_text) or not 0 < int(listener_port_text) < 65536:
        raise ProductionStop("watchdog_argv --port must be a valid TCP port")
    if int(listener_port_text) != client_port:
        raise ProductionStop(
            "watchdog base_url port differs from the watchdog listener --port")
    bind_value = _argv_flag_value(cfg["watchdog_argv"], "--bind")
    if not bind_value or bind_value != bind_value.strip():
        raise ProductionStop("watchdog_argv --bind must be a non-empty listener address")
    for flag in ("--proposer-dir", "--lease", "--token-file"):
        value = _argv_flag_value(cfg["watchdog_argv"], flag)
        if not Path(value).is_absolute():
            raise ProductionStop(f"watchdog_argv {flag} must be an absolute TASL-7 path")
    return dict(cfg)


def validate_watchdog_attestation(runtime: Mapping[str, Any]) -> dict[str, Any]:
    """Validate the hash-bound TASL-7 watchdog attestation and its remote paths."""
    cfg = validate_watchdog_config(runtime)
    path = runtime.get("watchdog_attestation_path")
    expected = runtime.get("watchdog_attestation_sha256")
    if not isinstance(path, str) or not Path(path).is_absolute() or \
            not isinstance(expected, str) or not S.HEX.fullmatch(expected):
        raise ProductionStop("runtime watchdog attestation path/sha256 is malformed")
    raw = _read(path, "TASL-7 watchdog attestation")
    if _sha_bytes(raw) != expected:
        raise ProductionStop("the TASL-7 watchdog attestation differs from its bound sha256")
    try:
        record = json.loads(raw.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ProductionStop("the TASL-7 watchdog attestation is not valid JSON") from exc
    if not isinstance(record, dict) or set(record) != WATCHDOG_ATTESTATION_KEYS or \
            record.get("schema") != WATCHDOG_ATTESTATION_SCHEMA:
        raise ProductionStop(
            f"the TASL-7 watchdog attestation must use {WATCHDOG_ATTESTATION_SCHEMA} and its keys")
    if not isinstance(record.get("host"), str) or not record["host"].strip() or \
            type(record.get("pid")) is not int or record["pid"] <= 0 or \
            not isinstance(record.get("process_identity"), str) or not record["process_identity"].strip():
        raise ProductionStop("the TASL-7 watchdog attestation identity is malformed")
    if not isinstance(record.get("argv"), list) or \
            any(not isinstance(arg, str) or not arg for arg in record["argv"]):
        raise ProductionStop("the TASL-7 watchdog attestation argv is malformed")
    if record["argv"] != cfg["watchdog_argv"]:
        raise ProductionStop("the TASL-7 watchdog attestation argv differs from the bound watchdog argv")
    if record.get("watchdog_sha256") != cfg["watchdog_sha256"]:
        raise ProductionStop("the TASL-7 watchdog attestation binds another watchdog sha256")
    if record.get("proposer_dir") != _argv_flag_value(cfg["watchdog_argv"], "--proposer-dir") or \
            record.get("lease_path") != _argv_flag_value(cfg["watchdog_argv"], "--lease") or \
            record.get("token_file_path") != _argv_flag_value(cfg["watchdog_argv"], "--token-file"):
        raise ProductionStop("the TASL-7 watchdog attestation paths differ from the bound watchdog argv")
    if not isinstance(record.get("observed_utc"), str) or \
            not S.UTC.fullmatch(record["observed_utc"]):
        raise ProductionStop("the TASL-7 watchdog attestation observed_utc is malformed")
    return dict(record)


def validate_production_runtime_files(spec: R.LaunchSpec, runtime: Mapping[str, Any]) -> dict[str, Any]:
    missing = REQUIRED_RUNTIME - set(runtime)
    if missing:
        raise ProductionStop(f"the production runtime lacks {sorted(missing)}")
    for key in ("constants_path", "arms_record_path", "sidecar_runtime_path", "proposer_identity_path",
                "proposer_attestation_path", "watchdog_attestation_path"):
        S._refuse_protected_runtime_path(runtime[key], key)
    for key in ("driver_interpreter", "sidecar_url"):
        if not isinstance(runtime[key], str) or not runtime[key]:
            raise ProductionStop(f"runtime {key} must be a non-empty string")
    if not isinstance(runtime["driver_interpreter"], str) or \
            not Path(runtime["driver_interpreter"]).is_absolute():
        raise ProductionStop("runtime driver_interpreter must be an absolute path")
    driver_env = runtime["driver_environment"]
    if not isinstance(driver_env, dict) or set(driver_env) != {"python_version", "lightgbm", "numpy"} or \
            any(not isinstance(driver_env[key], str) or not driver_env[key] for key in driver_env):
        raise ProductionStop("driver_environment must bind python_version, lightgbm and numpy")
    if any(driver_env[key] != value for key, value in EXPECTED_DRIVER_ENV.items()):
        raise ProductionStop("driver_environment python_version/lightgbm/numpy differs from the pinned driver venv")
    S._check_file_pin(runtime["arms_record_path"], spec.pins["arms_frozen_record"], "arms-frozen record")
    S._check_file_pin(runtime["constants_path"], spec.pins["a2_constants"], "A2 constants")
    S._check_file_pin(runtime["sidecar_runtime_path"], spec.pins["sidecar"], "sidecar runtime")
    identity = _validate_proposer_identity(runtime)
    original_attestation = _validate_original_attestation(
        runtime, spec, identity, not_before=None, now=_utc_now())
    watchdog_attestation = validate_watchdog_attestation(runtime)
    if watchdog_attestation["host"] != original_attestation["host"]:
        raise ProductionStop("the TASL-7 watchdog attestation host differs from the proposer host")
    if watchdog_attestation["lease_path"] != original_attestation["lease_path"]:
        raise ProductionStop("the TASL-7 watchdog attestation lease differs from the proposer attestation lease")
    if not isinstance(runtime["proposer"], dict) or \
            set(runtime["proposer"]) != {"base_url", "model", "max_tokens", "temperature", "cache_prompt"}:
        raise ProductionStop("the proposer runtime must bind base_url, model, max_tokens, temperature and cache_prompt")
    if identity["model"] != runtime["proposer"]["model"] or \
            identity["base_url"] != runtime["proposer"]["base_url"]:
        raise ProductionStop("the proposer identity differs from the runtime endpoint/model")
    if runtime["proposer"]["temperature"] != 0.2 or runtime["proposer"]["cache_prompt"] is not False or \
            type(runtime["proposer"]["max_tokens"]) is not int or runtime["proposer"]["max_tokens"] != 4096:
        raise ProductionStop("D.3c keeps temperature 0.2, cache_prompt false and max_tokens 4096")
    if not isinstance(runtime["sidecar_url"], str) or not runtime["sidecar_url"] or \
            not isinstance(runtime["sidecar_command"], list) or not runtime["sidecar_command"] or \
            any(not isinstance(arg, str) or not arg for arg in runtime["sidecar_command"]):
        raise ProductionStop("the sidecar runtime is malformed")
    if B.is_prewrapped_host_limit_argv(runtime["sidecar_command"]):
        raise ProductionStop(
            "sidecar_command must be the bare launcher argv; the host hard limit is applied at spawn")
    try:
        B.validate_host_hard_limit_config(runtime.get("host_hard_limit"))
    except ValueError as exc:
        raise ProductionStop(
            f"production runtime requires a valid host_hard_limit for GPU processes: {exc}") from exc
    validate_argv_binding(runtime)
    validate_watchdog_config(runtime)
    for key in ("worker_reserve_mib", "sidecar_reserve_mib", "headroom_mib"):
        if type(runtime[key]) is not int or runtime[key] < 0:
            raise ProductionStop(f"runtime {key} must be a non-negative integer")
    if runtime["worker_reserve_mib"] < WORKER_RESERVE_MIN_MIB or \
            runtime["headroom_mib"] < HEADROOM_MIN_MIB or \
            runtime["sidecar_reserve_mib"] < SIDECAR_RESERVE_MIN_MIB:
        raise ProductionStop("runtime memory reserves are below the signed production minima")
    if not isinstance(runtime["worker_cpu_list"], list) or not runtime["worker_cpu_list"] or \
            any(type(cpu) is not int or cpu < 0 for cpu in runtime["worker_cpu_list"]) or \
            len(set(runtime["worker_cpu_list"])) != len(runtime["worker_cpu_list"]):
        raise ProductionStop("worker_cpu_list must be a non-empty list of distinct non-negative integers")
    if "tasl2" in spec.worker["host"].casefold().replace("-", "") and \
            {8, 9, 10, 11} & set(runtime["worker_cpu_list"]):
        raise ProductionStop("TASL-2 worker CPUs must exclude 8-11")
    if not isinstance(runtime["worker_memory_limit"], str):
        raise ProductionStop("worker_memory_limit must be a string")
    memory_limit = S._memory_limit_bytes(runtime["worker_memory_limit"])
    if memory_limit < MIN_WORKER_MEMORY_BYTES or \
            memory_limit < runtime["worker_reserve_mib"] * 1024 * 1024:
        raise ProductionStop("worker_memory_limit must be at least 8 GiB and cover the worker reserve")
    if not isinstance(runtime["worker_cgroup_parent"], str) or not runtime["worker_cgroup_parent"] or \
            not isinstance(runtime["driver_cgroup_scope"], str) or not runtime["driver_cgroup_scope"]:
        raise ProductionStop("driver_cgroup_scope and worker_cgroup_parent must be non-empty strings")
    request = P.Request.from_mapping(runtime["placement"])
    request.validate()
    if request.host != spec.worker["host"] or request.worker_gpu_uuid != spec.worker["gpu_uuid"]:
        raise ProductionStop("the placement request differs from the signed worker host/GPU")
    if request.mode != "beside_worker":
        raise ProductionStop("production D.3c fixes Q6(a) beside_worker placement")
    if not (request.worker_gpu_uuid == request.sidecar_gpu_uuid == request.endpoint_gpu_uuid):
        raise ProductionStop("beside-worker placement must bind one worker/sidecar/endpoint GPU UUID")
    if request.deployment_digest != spec.pins["a5_model"]:
        raise ProductionStop("the placement request binds another A5 deployment")
    if not isinstance(runtime["lease_paths"], list) or not runtime["lease_paths"] or \
            any(not isinstance(path, str) or not path for path in runtime["lease_paths"]) or \
            len(set(runtime["lease_paths"])) != len(runtime["lease_paths"]) or \
            request.lease_path not in runtime["lease_paths"]:
        raise ProductionStop("the runtime must declare unique leases including the placement lease")
    if not isinstance(runtime["own_pids"], list) or not runtime["own_pids"] or \
            any(type(pid) is not int or pid <= 0 for pid in runtime["own_pids"]) or \
            len(set(runtime["own_pids"])) != len(runtime["own_pids"]):
        raise ProductionStop("runtime own_pids must be distinct positive integers")
    if not isinstance(runtime["worker_pids"], list) or runtime["worker_pids"]:
        raise ProductionStop("runtime worker_pids must be an empty list before admission")
    if not isinstance(runtime["unisolated_reason"], str) or not runtime["unisolated_reason"].strip():
        raise ProductionStop("runtime unisolated_reason must be a non-empty string")
    if not isinstance(runtime["paper_file_pins"], dict) or not isinstance(runtime["harness_file_pins"], dict):
        raise ProductionStop("runtime file-pin maps must be objects")
    paper_required = required_paper_pins(Path(__file__).resolve().parents[2])
    harness_required = required_harness_pins(runtime)
    if paper_required - set(runtime["paper_file_pins"]):
        raise ProductionStop(f"runtime paper_file_pins lacks imported closure files: {sorted(paper_required - set(runtime['paper_file_pins']))[:8]}")
    if harness_required - set(runtime["harness_file_pins"]):
        raise ProductionStop(f"runtime harness_file_pins lacks imported closure files: {sorted(harness_required - set(runtime['harness_file_pins']))[:8]}")
    if not isinstance(runtime["worker_retry_policy"], dict) or \
            set(runtime["worker_retry_policy"]) != {"max_infra_reruns", "lost_verification", "manager_transport"}:
        raise ProductionStop("worker_retry_policy must explicitly bind max_infra_reruns, lost_verification and manager_transport")
    retry = runtime["worker_retry_policy"]
    if type(retry["max_infra_reruns"]) is not int or retry["max_infra_reruns"] != 0 or \
            retry["lost_verification"] != "stop" or retry["manager_transport"] != "stop":
        raise ProductionStop("production binds explicit worker retry settings (max_infra_reruns=0) and stops on lost verification/transport")
    if "recovery_policy" in runtime:
        raise ProductionStop("recovery_policy options are retired; affected-unit recovery is the only behaviour")
    placement = runtime["audit_placement"]
    if not isinstance(placement, dict) or set(placement) != {
            "host", "gpu_uuid", "gpu_model", "serial", "proposer_audits", "same_node_environment"} or \
            placement["host"] != spec.worker["host"] or placement["gpu_uuid"] != spec.worker["gpu_uuid"] or \
            placement["gpu_model"] not in set(spec.gpu_models.values()) or \
            placement["serial"] is not True or placement["proposer_audits"] is not False or \
            placement["same_node_environment"] is not True:
        raise ProductionStop("audit_placement must bind serial audits on the TASL-2 worker card with the same node environment")
    fixtures = runtime["launch_fixtures"]
    if not isinstance(fixtures, dict) or set(fixtures) != set(spec.nodes):
        raise ProductionStop("runtime launch_fixtures must cover exactly the three nodes")
    for node in spec.nodes:
        row = fixtures[node]
        if not isinstance(row, dict) or set(row) != {"e1_record_path", "e1_record_sha256", "instance_seed"} or \
                not isinstance(row["e1_record_path"], str) or not S.HEX.fullmatch(str(row["e1_record_sha256"])) or \
                row["instance_seed"] != spec.instance_seeds[node][0]:
            raise ProductionStop(f"{node} launch fixture config is malformed")
        raw = _read(row["e1_record_path"], f"{node} E1 fixture", synthetic_fixture=True)
        if _sha_bytes(raw) != row["e1_record_sha256"]:
            raise ProductionStop(f"{node} E1 fixture differs from its sha256")
    measurement = runtime["call80_prompt_measurement"]
    if not isinstance(measurement, dict) or set(measurement) != {
            "call_index", "peak_sidecar_mib", "sidecar_reserve_mib", "forecast_training_overlap"}:
        raise ProductionStop("call80_prompt_measurement must bind call_index, peak_sidecar_mib, sidecar_reserve_mib and overlap")
    if measurement["call_index"] != 80 or type(measurement["peak_sidecar_mib"]) not in (int, float) or \
            not math.isfinite(float(measurement["peak_sidecar_mib"])) or measurement["peak_sidecar_mib"] <= 0 or \
            measurement["sidecar_reserve_mib"] != runtime["sidecar_reserve_mib"] or \
            measurement["peak_sidecar_mib"] > measurement["sidecar_reserve_mib"] or \
            measurement["forecast_training_overlap"] != 0:
        raise ProductionStop("the call-80 longest-prompt sidecar peak exceeds its reserve or overlaps training")
    validate_cgroup_scopes(runtime, spec, live=False)
    envs = runtime["environments"]
    if not isinstance(envs, dict):
        raise ProductionStop("runtime environments must be an object")
    for node in spec.nodes:
        env_name = runtime["nodes"][node]["environment"]
        if env_name not in envs:
            raise ProductionStop(f"{node} names an absent environment {env_name}")
        _validate_env_record(env_name, envs[env_name], node)
    return {"nodes": validate_node_roots(spec, runtime), "cgroup": validate_cgroup_scopes(runtime, spec, live=False),
            "call80_peak_mib": measurement["peak_sidecar_mib"]}


def validate_snapshot_policy(binding: Mapping[str, str], spec: R.LaunchSpec, runtime: Mapping[str, Any]) -> dict[str, Any]:
    policy = _json(binding["snapshot_policy_path"], binding["snapshot_policy_sha256"], "snapshot policy")
    if policy.get("schema") != "d3c_snapshot_policy/v1" or policy.get("code_only_snapshot") is not True or \
            policy.get("data_symlink") is not True or policy.get("external_symlinks") is not True or \
            not S.COMMIT.fullmatch(str(policy.get("approved_review_commit", ""))):
        raise ProductionStop("the snapshot policy does not authorize code-only snapshots with a bound external data link")
    manifests = {node: runtime["nodes"][node]["dataset_manifest_sha256"] for node in spec.nodes}
    if policy.get("dataset_manifests") != manifests:
        raise ProductionStop("the snapshot policy does not bind the per-node dataset manifests")
    if policy.get("dataset_manifest_sha256") != spec.pins["dataset"]:
        raise ProductionStop("the snapshot policy aggregate dataset pin differs from the launch spec")
    return policy


def _validate_production_final_fixture(binding: Mapping[str, str], spec: R.LaunchSpec) -> None:
    receipt = _json(binding["final_fixture_receipt_path"], binding["final_fixture_receipt_sha256"],
                    "final fixture receipt")
    required = {"schema", "pass", "harness_commit", "candidate_commit", "candidate_tree",
                "protected_partition_reads", "pytest_passed", "pytest_skipped", "distinct_verify_pairs",
                "production_stage", "production_roster_campaigns", "per_call_boundary_calls"}
    if required - set(receipt) or receipt.get("schema") != FINAL_FIXTURE_SCHEMA or receipt.get("pass") is not True:
        raise ProductionStop("the production final fixture receipt is incomplete or not PASS")
    if receipt.get("harness_commit") != spec.harness_commit or \
            receipt.get("candidate_commit") != spec.paper_commit or \
            not S.COMMIT.fullmatch(str(receipt.get("candidate_commit", ""))) or \
            not (S.COMMIT.fullmatch(str(receipt.get("candidate_tree", ""))) or
                 S.HEX.fullmatch(str(receipt.get("candidate_tree", "")))):
        raise ProductionStop("the final fixture receipt binds another harness or candidate")
    repo = Path(__file__).resolve().parents[2]
    try:
        spec_tree = subprocess.check_output(
            ["git", "-C", str(repo), "rev-parse", f"{spec.paper_commit}^{{tree}}"], text=True).strip()
        candidate_tree = subprocess.check_output(
            ["git", "-C", str(repo), "rev-parse", f"{receipt['candidate_commit']}^{{tree}}"],
            text=True).strip()
    except subprocess.CalledProcessError as exc:
        raise ProductionStop("the production final fixture candidate commit is not available") from exc
    if candidate_tree != spec_tree or candidate_tree != receipt["candidate_tree"]:
        raise ProductionStop("the production final fixture candidate tree does not match the signed launch tree")
    if receipt.get("protected_partition_reads") != 0 or receipt.get("pytest_skipped") != 0 or \
            type(receipt.get("pytest_passed")) is not int or receipt["pytest_passed"] < 2 or \
            receipt.get("distinct_verify_pairs") is not True or \
            receipt.get("production_stage") != STAGE or receipt.get("production_roster_campaigns") != 144 or \
            receipt.get("per_call_boundary_calls") != [20, 21, 79, 80]:
        raise ProductionStop("the production final fixture receipt lacks no-skip, boundary-call or roster evidence")
    S._git_ancestor(receipt["candidate_commit"], spec.paper_commit)


def _validate_production_matched_suite(binding: Mapping[str, str], note: Mapping[str, str],
                                       spec: R.LaunchSpec, *, harness_root: str | Path | None = None) -> dict[str, Any]:
    launch_harness = S.effective_harness_commit(note, binding, harness_root=harness_root)
    if launch_harness != spec.harness_commit:
        raise ProductionStop("the launch spec harness commit differs from the effective signed harness commit")
    receipt = _json(binding["matched_suite_receipt_path"], binding["matched_suite_receipt_sha256"],
                    "matched full-suite receipt")
    if receipt.get("schema") != MATCHED_SUITE_SCHEMA or receipt.get("zero_new_failures") is not True or \
            receipt.get("new_failure_error_ids") != [] or receipt.get("required_skips") != 0:
        raise ProductionStop("the production matched full-suite receipt is not a zero-new-failure, no-required-skip PASS")
    if receipt.get("base_commit") != note["paper_commit"] or receipt.get("tip_commit") != spec.paper_commit:
        raise ProductionStop("the production matched full-suite receipt binds another base or tip")
    if not isinstance(receipt.get("base"), dict) or not isinstance(receipt.get("tip"), dict):
        raise ProductionStop("the production matched full-suite receipt lacks summaries")
    try:
        command = S.shlex.split(str(receipt.get("command", "")))
    except ValueError as exc:
        raise ProductionStop("the production matched full-suite command is malformed") from exc
    expected_command = ["python", "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rfE",
                        "--continue-on-collection-errors", "r1/tests"]
    if command != expected_command:
        raise ProductionStop("the production matched full-suite receipt is not the exact required command")
    focused = receipt.get("focused_checks")
    if not isinstance(focused, dict) or set(focused) != set(PRODUCTION_FOCUSED_KEYS):
        raise ProductionStop("the production matched full-suite receipt lacks a required focused check")
    for key, row in focused.items():
        if not isinstance(row, dict) or row.get("pass") is not True or \
                not isinstance(row.get("evidence_path"), str) or not row["evidence_path"] or \
                not S.HEX.fullmatch(str(row.get("evidence_sha256", ""))):
            raise ProductionStop(f"the production focused {key} receipt is incomplete")
        evidence = _json(row["evidence_path"], row["evidence_sha256"], f"focused {key} evidence")
        if evidence.get("schema") != FOCUSED_EVIDENCE_SCHEMA or evidence.get("check") != key or \
                evidence.get("pass") is not True or not isinstance(evidence.get("command"), str) or \
                not isinstance(evidence.get("outputs"), dict):
            raise ProductionStop(f"the production focused {key} evidence does not match its receipt")
        try:
            argv = S.shlex.split(evidence["command"])
        except ValueError as exc:
            raise ProductionStop(f"the production focused {key} command is malformed") from exc
        expected_tests = ["-m", "pytest", "-q", "-p", "no:cacheprovider", "-rfE",
                          *PRODUCTION_FOCUSED_TESTS[key]]
        if len(argv) != len(expected_tests) + 1 or Path(argv[0]).name not in {
                "python", "python3", "python3.11", "python3.12", "python3.13"} or argv[1:] != expected_tests:
            raise ProductionStop(f"the production focused {key} command is not the exact required invocation")
        repo_root = Path(__file__).resolve().parents[2]
        for test_path in PRODUCTION_FOCUSED_TESTS[key]:
            if not (repo_root / test_path).is_file():
                raise ProductionStop(f"the production focused {key} expected test file is absent: {test_path}")
        outputs = evidence["outputs"]
        if key == "final_fixture":
            if outputs.get("skipped") != 0 or outputs.get("protected_partition_reads") != 0 or \
                    outputs.get("production_roster_campaigns") != 144 or \
                    outputs.get("per_call_boundary_calls") != [20, 21, 79, 80]:
                raise ProductionStop("the production final-fixture focused evidence lacks no-skip/boundary/roster outputs")
        elif key == "focused_tests":
            for field in ("passed", "skipped", "failed", "errors"):
                if type(outputs.get(field)) is not int or outputs[field] < 0:
                    raise ProductionStop("the production focused_tests evidence lacks exact counts")
            if outputs["passed"] < 1 or outputs["skipped"] != 0 or outputs["failed"] != 0 or outputs["errors"] != 0:
                raise ProductionStop("the production focused_tests evidence is not a zero-skip PASS")
            if not isinstance(outputs.get("log_path"), str) or not S.HEX.fullmatch(str(outputs.get("log_sha256", ""))):
                raise ProductionStop("the production focused_tests evidence lacks its log binding")
            log_raw = _read(outputs["log_path"], "focused_tests log")
            if _sha_bytes(log_raw) != outputs["log_sha256"]:
                raise ProductionStop("the production focused_tests log hash differs")
        elif key == "gate_a":
            if outputs.get("verdict") != "PASS" or outputs.get("campaigns") != 12 or \
                    outputs.get("audits") != 12 or outputs.get("nodes") != 3 or \
                    outputs.get("arms") != 4 or outputs.get("audit_reuse_distinct") is not True:
                raise ProductionStop("the production Gate-A focused evidence is incomplete")
        elif key == "launch_fixture":
            if not isinstance(outputs.get("nodes"), list) or set(outputs["nodes"]) != set(spec.nodes) or \
                    not S.HEX.fullmatch(str(outputs.get("sha256", ""))):
                raise ProductionStop("the production launch-fixture focused evidence is incomplete")
        elif key == "audit_readiness":
            if outputs.get("protected_partition_reads") != 0 or \
                    type(outputs.get("passed")) is not int or outputs["passed"] < 1 or outputs.get("skipped") != 0:
                raise ProductionStop("the production audit-readiness focused evidence is incomplete")
        elif key == "watchdog":
            if outputs.get("heartbeat_ok") is not True or outputs.get("release_ok") is not True or \
                    outputs.get("sigkill_wrapper_release") is not True or \
                    outputs.get("sigkill_driver_release") is not True or \
                    outputs.get("stalled_client_release") is not True or \
                    type(outputs.get("release_within_s")) not in (int, float) or \
                    not 0 < float(outputs["release_within_s"]) <= 60:
                raise ProductionStop("the production watchdog focused evidence is incomplete")
    base_ids, tip_ids = receipt.get("base_failure_error_ids"), receipt.get("tip_failure_error_ids")
    if not isinstance(base_ids, list) or not isinstance(tip_ids, list) or \
            any(not isinstance(value, str) for value in base_ids + tip_ids):
        raise ProductionStop("the production matched full-suite receipt lacks FAILED/ERROR id lists")
    if set(tip_ids) - set(base_ids):
        raise ProductionStop("the production matched full-suite receipt has new FAILED/ERROR ids")
    for label, ids in (("base", base_ids), ("tip", tip_ids)):
        counts = receipt[label]
        for field in ("failed", "errors", "skipped", "passed"):
            if type(counts.get(field)) is not int or counts[field] < 0:
                raise ProductionStop(f"the production matched full-suite {label} counts lack {field}")
        if counts["failed"] + counts["errors"] != len(set(ids)):
            raise ProductionStop(f"the production matched full-suite {label} counts do not reconcile")
    if receipt["base"]["skipped"] != receipt["tip"]["skipped"]:
        raise ProductionStop("the production matched full-suite base/tip skip counts differ")
    return receipt

def _validate_production_launch_fixtures(binding: Mapping[str, str], runtime: Mapping[str, Any],
                                         spec: R.LaunchSpec) -> dict[str, Any]:
    bundle = _json(binding["launch_fixture_receipt_path"], binding["launch_fixture_receipt_sha256"],
                   "launch fixture bundle")
    if set(bundle) != {"schema", "pass", "fixtures"} or \
            bundle.get("schema") != LAUNCH_FIXTURE_BUNDLE_SCHEMA or bundle.get("pass") is not True:
        raise ProductionStop("the production launch fixture bundle is malformed or not PASS")
    fixtures = bundle.get("fixtures")
    if not isinstance(fixtures, dict) or set(fixtures) != set(spec.nodes):
        raise ProductionStop("the production launch fixture bundle must cover the three nodes")
    from r1.c3.train import serialize
    constants = build_constants(runtime["constants_path"], spec.pins["a2_constants"], spec.nodes)
    tokenizers = serialize.pool_tokenizers(local_files_only=True)
    out = {}
    for node in spec.nodes:
        receipt = fixtures[node]
        if not isinstance(receipt, dict) or set(receipt) != LAUNCH_FIXTURE_KEYS or \
                receipt.get("schema") != LAUNCH_FIXTURE_SCHEMA or receipt.get("pass") is not True:
            raise ProductionStop(f"the production launch fixture for {node} is malformed or not PASS")
        expected = build_production_launch_fixture_receipt(
            spec, runtime, node, tokenizers=tokenizers, constants=constants)
        for field in LAUNCH_FIXTURE_IDENTITY_FIELDS + LAUNCH_FIXTURE_DIGEST_FIELDS:
            if receipt.get(field) != expected.get(field):
                raise ProductionStop(
                    f"the production launch fixture for {node} differs from the recomputed {field}")
        out[node] = receipt
    return out


PRIOR_PROVENANCE_KEYS = frozenset({
    "campaign_id", "attempt", "root", "campaign_seal_sha256", "audit_seal_sha256"})


def _prior_campaign_audit_dir(root: Path, spec: R.LaunchSpec, arm: str, node: str, seed: int) -> Path:
    return root / "audits" / arm / node / R.instance_id(spec, node, seed)


def _verify_prior_completed_campaign(spec: R.LaunchSpec, cid: str, provenance: Mapping[str, Any],
                                     attempt_row: Mapping[str, Any], arm: str, node: str, seed: int,
                                     supersessions: Any) -> dict[str, Any]:
    """Verify one previously completed campaign and its C6 audit by sealed bytes."""
    source_root = Path(provenance["root"]).resolve()
    source_attempt = int(provenance["attempt"])
    target = source_root / arm / node / R.instance_id(spec, node, seed)
    try:
        seal_sha = _sha_file(target / "SHA256SUMS")
    except OSError as exc:
        raise ProductionStop(f"a production prior campaign seal is absent: {exc}") from exc
    if seal_sha != provenance["campaign_seal_sha256"]:
        raise ProductionStop("a production prior campaign seal hash differs from its provenance")
    try:
        T.verify_seal(target, required=("run.json", "campaign.json"))
        run = json.loads(_read(target / "run.json", "prior production run record").decode("utf-8"))
        campaign = json.loads(_read(target / "campaign.json", "prior production campaign record").decode("utf-8"))
    except Exception as exc:
        raise ProductionStop(f"a production prior campaign does not verify: {exc}") from exc
    if not isinstance(run, dict) or run.get("schema") != R.RUN_SCHEMA or \
            run.get("launch_id") != spec.launch_id or run.get("attempt") != source_attempt or \
            run.get("paper_commit") != attempt_row["paper_commit"] or \
            run.get("harness_commit") != spec.harness_commit or run.get("campaign") != cid:
        raise ProductionStop("a production prior campaign run record has the wrong identity or pins")
    try:
        S._require_prior_pins(run.get("pins"), spec.pins, supersessions)
    except PUBLIC_ERROR as exc:
        raise ProductionStop(str(exc)) from exc
    worker = R.require_worker_admitted(run.get("worker_admission"))
    if worker.get("host") != attempt_row["worker_host"] or \
            worker.get("gpu_uuid") != attempt_row["worker_gpu_uuid"]:
        raise ProductionStop("a production prior completed campaign ran on different worker hardware")
    validate_production_campaign_record(campaign, spec, arm, node, seed)
    audit_dir = _prior_campaign_audit_dir(source_root, spec, arm, node, seed)
    try:
        audit_seal_sha = _sha_file(audit_dir / "SHA256SUMS")
    except OSError as exc:
        raise ProductionStop(f"a production prior campaign audit seal is absent: {exc}") from exc
    if audit_seal_sha != provenance["audit_seal_sha256"]:
        raise ProductionStop("a production prior audit seal hash differs from its provenance")
    try:
        T.verify_seal(audit_dir, required=("audit.json",))
        audit_row = json.loads(_read(audit_dir / "audit.json", "prior production audit row").decode("utf-8"))
    except Exception as exc:
        raise ProductionStop(f"a production prior campaign audit does not verify: {exc}") from exc
    validate_production_audit_row(audit_row, campaign, spec, node, seed)
    reused = campaign.get("start_config_hash") == campaign.get("final_config_hash")
    if reused != (audit_dir / "meta.json").is_file():
        raise ProductionStop("a production prior audit reuse metadata conflicts with its campaign hashes")
    return {"provenance": dict(provenance), "unit": (arm, node, seed),
            "campaign_record": campaign, "run_record": run, "audit_row": audit_row,
            "campaign_dir": target, "audit_dir": audit_dir}


def _validate_production_analysis_inputs(payload: Any, campaigns_done: Sequence[str],
                                         expected_by_id: Mapping[str, tuple[str, str, int]]) -> dict[str, dict[str, Any]]:
    if not isinstance(payload, Mapping) or payload.get("schema") != "r1_d3c_production_analysis_inputs/v1":
        raise ProductionStop("a production prior analysis_inputs record has the wrong schema")
    rows = payload.get("campaigns")
    if not isinstance(rows, list) or len(rows) != len(campaigns_done):
        raise ProductionStop("a production prior analysis_inputs campaign list is malformed")
    by_id: dict[str, dict[str, Any]] = {}
    for index, row in enumerate(rows):
        if not isinstance(row, dict) or row.get("campaign_id") != campaigns_done[index] or \
                row.get("campaign_id") not in expected_by_id:
            raise ProductionStop("a production prior analysis row identity or order is malformed")
        unit = expected_by_id[row["campaign_id"]]
        if (row.get("arm"), row.get("node"), row.get("instance_seed")) != unit:
            raise ProductionStop("a production prior analysis row differs from the roster")
        flag = row.get("card_to_itself")
        if type(flag) is not bool:
            raise ProductionStop("a production prior analysis row sharing flag is malformed")
        reason = row.get("card_to_itself_reason")
        if reason is not None and (not isinstance(reason, str) or not reason.strip()):
            raise ProductionStop("a production prior analysis row sharing reason is malformed")
        if flag is True and reason is not None:
            raise ProductionStop("a production prior exclusive analysis row carries a sharing reason")
        if row["campaign_id"] in by_id:
            raise ProductionStop("a production prior analysis_inputs campaign is duplicated")
        by_id[row["campaign_id"]] = row
    counts = payload.get("counts")
    expected_counts = {"total": len(rows),
                       "card_to_itself_false": sum(1 for row in rows if row["card_to_itself"] is False),
                       "card_to_itself_true": sum(1 for row in rows if row["card_to_itself"] is True)}
    if not isinstance(counts, dict) or counts != expected_counts:
        raise ProductionStop("a production prior analysis_inputs counts do not reconcile")
    return by_id


def validate_reconciliation_record(payload: Mapping[str, Any], root: Path,
                                   spec: R.LaunchSpec, attempt_row: Mapping[str, Any]) -> None:
    """Validate an operator reconciliation STOP record for an unsealed dead root."""
    if payload.get("schema") != RECONCILIATION_SCHEMA:
        raise ProductionStop("a production reconciliation record has the wrong schema")
    if payload.get("stage") != spec.stage or payload.get("classification") != CLASSIFICATION or \
            payload.get("launch_id") != spec.launch_id or \
            payload.get("attempt") != attempt_row["attempt"] or \
            payload.get("paper_commit") != attempt_row["paper_commit"] or \
            payload.get("harness_commit") != spec.harness_commit or \
            not isinstance(payload.get("error"), str) or not payload["error"].strip():
        raise ProductionStop("a production reconciliation record has the wrong identity or pins")
    if payload.get("loss_type") != RECONCILIATION_LOSS_TYPE:
        raise ProductionStop("a production reconciliation record must bind loss_type host_or_kill")
    operator = payload.get("operator")
    if not isinstance(operator, str) or not operator.strip() or len(operator) > 200 or "\n" in operator:
        raise ProductionStop("a production reconciliation record lacks a valid operator")
    if not isinstance(payload.get("signed_utc"), str) or not S.UTC.fullmatch(payload["signed_utc"]):
        raise ProductionStop("a production reconciliation record lacks a valid signed_utc")
    evidence = payload.get("evidence")
    if not isinstance(evidence, dict) or set(evidence) != RECONCILIATION_EVIDENCE_KEYS:
        raise ProductionStop(
            f"a production reconciliation record evidence must carry exactly {sorted(RECONCILIATION_EVIDENCE_KEYS)}")
    if not isinstance(evidence.get("root"), str) or \
            Path(evidence["root"]).resolve() != root.resolve():
        raise ProductionStop("a production reconciliation record binds another root")
    if type(evidence.get("progress_count")) is not int or evidence["progress_count"] < 0:
        raise ProductionStop("a production reconciliation progress_count is malformed")
    head = evidence.get("progress_chain_head")
    if evidence["progress_count"] == 0:
        if head is not None:
            raise ProductionStop("an empty reconciliation record must not bind a progress chain head")
    elif not isinstance(head, str) or not S.HEX.fullmatch(head):
        raise ProductionStop("a production reconciliation progress_chain_head is malformed")
    if not isinstance(evidence.get("operator_evidence"), str) or \
            not evidence["operator_evidence"].strip():
        raise ProductionStop("a production reconciliation record needs operator evidence")


def _validate_prior_attempts_data(binding: Mapping[str, Any], spec: R.LaunchSpec,
                                  out_root: Path) -> tuple[dict[str, Any], dict[str, dict[str, Any]],
                                                           list[dict[str, Any]]]:
    receipt = _json(binding["prior_attempts_path"], binding["prior_attempts_sha256"], "prior attempts receipt")
    try:
        supersessions = S._pin_supersessions(binding.get("pin_supersessions", {}))
        S._check_pin_supersessions(supersessions, spec)
    except PUBLIC_ERROR as exc:
        raise ProductionStop(str(exc)) from exc
    if receipt.get("schema") != PRIOR_ATTEMPTS_SCHEMA or receipt.get("current_attempt") != spec.attempt or \
            not isinstance(receipt.get("attempts"), list):
        raise ProductionStop("the production prior-attempts receipt has the wrong schema or current attempt")
    attempts = receipt["attempts"]
    if len(attempts) != spec.attempt - 1 or \
            [row.get("attempt") for row in attempts if isinstance(row, dict)] != list(range(1, spec.attempt)):
        raise ProductionStop("the production prior-attempts receipt does not cover every earlier attempt in order")
    expected_units = roster_units(spec)
    expected_campaigns = [R.campaign_id(spec, arm, node, seed) for arm, node, seed in expected_units]
    expected_by_id = dict(zip(expected_campaigns, expected_units))
    roots_by_attempt: dict[int, Path] = {}
    rows_by_attempt: dict[int, dict[str, Any]] = {}
    completed: dict[str, dict[str, Any]] = {}
    attempt_info: list[dict[str, Any]] = []
    reclassification_entries = _validate_loss_reclassification_entries(receipt, binding, spec)
    reclassification_matched: set[int] = set()
    for row in attempts:
        if not isinstance(row, dict) or set(row) != {"attempt", "launch_id", "root", "paper_commit",
                                                     "seal_sha256", "worker_host", "worker_gpu_uuid", "gpu_model"} or \
                row["launch_id"] != spec.launch_id or not isinstance(row["root"], str) or not row["root"] or \
                not S.COMMIT.fullmatch(str(row["paper_commit"])) or \
                not S.HEX.fullmatch(str(row["seal_sha256"])):
            raise ProductionStop("a production prior-attempts row is malformed, wrong launch or not hash-bound")
        attempt = row["attempt"]
        root_resolved = Path(row["root"]).resolve()
        if root_resolved == out_root.resolve() or root_resolved in roots_by_attempt.values():
            raise ProductionStop("a production prior-attempts row aliases the current root or repeats a root")
        if row["worker_host"] != spec.worker["host"] or row["worker_gpu_uuid"] != spec.worker["gpu_uuid"] or \
                row["gpu_model"] not in set(spec.gpu_models.values()):
            raise ProductionStop("a production prior attempt changes the worker hardware class")
        try:
            S._git_ancestor(row["paper_commit"], spec.paper_commit)
        except PUBLIC_ERROR as exc:
            raise ProductionStop("a production prior-attempt paper commit is not an ancestor of the launch commit") from exc
        roots_by_attempt[attempt] = root_resolved
        rows_by_attempt[attempt] = row
        prior_root = Path(row["root"])
        seal = prior_root / "SHA256SUMS"
        raw = _read(seal, "prior attempt seal")
        if _sha_bytes(raw) != row["seal_sha256"]:
            raise ProductionStop("a production prior-attempt seal hash does not match the preserved attempt")
        try:
            seal_text = raw.decode("utf-8")
        except UnicodeError as exc:
            raise ProductionStop("a production prior-attempt seal is not UTF-8") from exc
        seal_lines = []
        for line in seal_text.splitlines():
            if "  " not in line:
                raise ProductionStop("a production prior-attempt seal is malformed or empty")
            rel = line.split("  ", 1)[1]
            if "data" in {part.casefold() for part in Path(rel).parts}:
                raise ProductionStop("a production prior-attempt seal contains a protected data path")
            seal_lines.append(line.rstrip())
        terminals = [name for name in ("STOP.json", "production-summary.json", RECONCILIATION_FILENAME)
                     if any(line.endswith(f"  {name}") for line in seal_lines)]
        if len(terminals) > 1:
            raise ProductionStop("a production prior-attempt seal contains multiple terminal records")
        terminal = terminals[0] if terminals else None
        if terminal is None:
            raise ProductionStop("a production prior-attempt seal does not contain a valid terminal record")
        stop_terminal = terminal in {"STOP.json", RECONCILIATION_FILENAME}
        failed_unit_id: str | None = None
        try:
            T.verify_seal(prior_root, required=(terminal,))
        except Exception as exc:
            raise ProductionStop(f"a production prior-attempt seal does not verify: {exc}") from exc
        try:
            terminal_raw = _read(prior_root / terminal, "prior production terminal record")
            terminal_payload = json.loads(terminal_raw.decode("utf-8"))
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise ProductionStop("a production prior terminal record is not valid JSON") from exc
        terminal_sha256 = _sha_bytes(terminal_raw)
        if not isinstance(terminal_payload, dict):
            raise ProductionStop("a production prior terminal record must be an object")
        if terminal == "STOP.json":
            if terminal_payload.get("schema") != R.STOP_SCHEMA or \
                    terminal_payload.get("stage") != spec.stage or \
                    terminal_payload.get("launch_id") != spec.launch_id or \
                    terminal_payload.get("attempt") != row["attempt"] or \
                    terminal_payload.get("paper_commit") != row["paper_commit"] or \
                    terminal_payload.get("harness_commit") != spec.harness_commit or \
                    not terminal_payload.get("error"):
                raise ProductionStop("a production prior STOP record has the wrong identity, schema or pins")
            try:
                S._require_prior_pins(terminal_payload.get("pins"), spec.pins, supersessions)
            except PUBLIC_ERROR as exc:
                raise ProductionStop(str(exc)) from exc
            campaigns_done = terminal_payload.get("campaigns_done")
            admissions = terminal_payload.get("admissions")
        elif terminal == RECONCILIATION_FILENAME:
            validate_reconciliation_record(terminal_payload, prior_root, spec, row)
            try:
                S._require_prior_pins(terminal_payload.get("pins"), spec.pins, supersessions)
            except PUBLIC_ERROR as exc:
                raise ProductionStop(str(exc)) from exc
            campaigns_done = terminal_payload.get("campaigns_done")
            admissions = terminal_payload.get("admissions")
        else:
            if terminal_payload.get("schema") != SUMMARY_SCHEMA or terminal_payload.get("stage") != STAGE or \
                    terminal_payload.get("verdict") not in {"PASS", "STOP"}:
                raise ProductionStop("a production prior summary has the wrong schema, stage or verdict")
            launch = terminal_payload.get("launch")
            if not isinstance(launch, dict) or launch.get("schema") != R.RUN_SCHEMA or \
                    launch.get("stage") != STAGE or launch.get("launch_id") != spec.launch_id or \
                    launch.get("attempt") != row["attempt"] or launch.get("paper_commit") != row["paper_commit"] or \
                    launch.get("harness_commit") != spec.harness_commit:
                raise ProductionStop("a production prior summary launch record has the wrong identity or schema")
            try:
                S._require_prior_pins(launch.get("pins"), spec.pins, supersessions)
            except PUBLIC_ERROR as exc:
                raise ProductionStop(str(exc)) from exc
            campaigns_done = launch.get("campaigns")
            admissions = terminal_payload.get("admissions")
        if not isinstance(campaigns_done, list) or any(not isinstance(cid, str) for cid in campaigns_done):
            raise ProductionStop("a production prior terminal campaign list is malformed")
        if stop_terminal:
            if campaigns_done != expected_campaigns[:len(campaigns_done)]:
                raise ProductionStop("a production prior STOP campaign list is not an ordered roster prefix")
        elif campaigns_done != expected_campaigns:
            raise ProductionStop("a production prior summary does not cover the exact ordered 144-campaign roster")
        if not isinstance(admissions, list):
            raise ProductionStop("a production prior terminal record has malformed admissions")
        admission_units = []
        admission_by_unit: dict[tuple[str, str, int], dict[str, Any]] = {}
        for admission in admissions:
            if not isinstance(admission, dict):
                raise ProductionStop("a production prior terminal admission is malformed")
            unit = (admission.get("arm"), admission.get("node"), admission.get("instance_seed"))
            if unit not in expected_units or unit in admission_units:
                raise ProductionStop("a production prior terminal admission is out of roster or duplicated")
            worker = R.require_worker_admitted(admission.get("worker"))
            if worker.get("host") != row["worker_host"] or worker.get("gpu_uuid") != row["worker_gpu_uuid"]:
                raise ProductionStop("a production prior admission binds another worker host/GPU")
            admission_units.append(unit)
            admission_by_unit[unit] = admission
        if stop_terminal:
            if admission_units != expected_units[:len(admission_units)] or \
                    len(admission_units) > len(campaigns_done) or len(admission_units) != len(campaigns_done):
                raise ProductionStop("a production prior STOP admission roster is not an ordered prefix")
        elif admission_units != expected_units:
            raise ProductionStop("a production prior summary lacks one ordered admission per campaign")
        analysis_by_id = _validate_production_analysis_inputs(
            terminal_payload.get("analysis_inputs"), campaigns_done, expected_by_id)
        provenance = terminal_payload.get("campaign_provenance")
        if not isinstance(provenance, list) or len(provenance) != len(campaigns_done):
            raise ProductionStop("a production prior terminal provenance list is missing or malformed")
        for entry, cid in zip(provenance, campaigns_done):
            if not isinstance(entry, dict) or set(entry) != PRIOR_PROVENANCE_KEYS or \
                    entry.get("campaign_id") != cid or \
                    type(entry.get("attempt")) is not int or \
                    not isinstance(entry.get("root"), str) or not entry["root"] or \
                    not S.HEX.fullmatch(str(entry.get("campaign_seal_sha256"))) or \
                    not S.HEX.fullmatch(str(entry.get("audit_seal_sha256"))):
                raise ProductionStop("a production prior campaign provenance entry is malformed")
            source_attempt = entry["attempt"]
            if not 1 <= source_attempt <= attempt or source_attempt not in roots_by_attempt:
                raise ProductionStop("a production prior provenance names an unknown attempt")
            if canonical_campaign_key(cid) != cid or cid not in expected_by_id:
                raise ProductionStop("a production prior completed campaign id is not canonical or in roster")
            if Path(entry["root"]).resolve() != roots_by_attempt[source_attempt]:
                raise ProductionStop("a production prior provenance root differs from its attempt root")
            arm, node, seed = expected_by_id[cid]
            if source_attempt == attempt:
                if cid in completed:
                    raise ProductionStop("a production prior attempt repeated a completed campaign")
                info = _verify_prior_completed_campaign(
                    spec, cid, entry, rows_by_attempt[source_attempt], arm, node, seed, supersessions)
                info["admission"] = admission_by_unit[(arm, node, seed)]
                info["analysis_row"] = analysis_by_id[cid]
                completed[cid] = info
            else:
                prior = completed.get(cid)
                if prior is None or prior["provenance"] != dict(entry):
                    raise ProductionStop("a production prior imported campaign provenance conflicts with its source")
                if prior["admission"] != admission_by_unit[(arm, node, seed)] or \
                        prior["analysis_row"] != analysis_by_id[cid]:
                    raise ProductionStop("a production prior imported campaign record changed after completion")
        if terminal == "production-summary.json":
            if terminal_payload.get("campaign_ids") != expected_campaigns:
                raise ProductionStop("a production prior summary campaign_ids differ from the roster")
            listed_campaigns = terminal_payload.get("campaigns")
            listed_audits = terminal_payload.get("audits")
            if not isinstance(listed_campaigns, list) or len(listed_campaigns) != len(expected_campaigns) or \
                    not isinstance(listed_audits, list) or len(listed_audits) != len(expected_campaigns):
                raise ProductionStop("a production prior summary lacks the 144 campaign and audit rows")
            for index, cid in enumerate(expected_campaigns):
                info = completed[cid]
                if listed_campaigns[index] != info["campaign_record"] or \
                        listed_audits[index] != info["audit_row"]:
                    raise ProductionStop("a production prior summary campaign/audit row differs from its sealed input")
        else:
            if "audits" in terminal_payload:
                listed_audits = terminal_payload.get("audits")
                if not isinstance(listed_audits, list) or len(listed_audits) != len(campaigns_done):
                    raise ProductionStop("a production prior STOP audit list is malformed")
                for index, cid in enumerate(campaigns_done):
                    if listed_audits[index] != completed[cid]["audit_row"]:
                        raise ProductionStop("a production prior STOP audit row differs from its sealed input")
            failed_unit = terminal_payload.get("failed_unit")
            if failed_unit is not None:
                if not isinstance(failed_unit, dict) or \
                        (failed_unit.get("arm"), failed_unit.get("node"), failed_unit.get("instance_seed")) not in expected_units:
                    raise ProductionStop("a production prior STOP failed_unit is malformed")
                failed_cid = canonical_campaign_key(failed_unit.get("campaign_id"))
                if failed_cid is None:
                    raise ProductionStop("a production prior STOP failed_unit id is not canonical")
                unit = (failed_unit.get("arm"), failed_unit.get("node"), failed_unit.get("instance_seed"))
                if failed_cid != R.campaign_id(spec, *unit):
                    raise ProductionStop("a production prior STOP failed_unit identity differs from its id")
                if failed_cid in campaigns_done:
                    raise ProductionStop("a production prior STOP failed_unit names a completed campaign")
                if len(campaigns_done) < len(expected_campaigns) and \
                        failed_cid != expected_campaigns[len(campaigns_done)]:
                    raise ProductionStop("a production prior STOP failed_unit is not the next roster campaign")
                failed_unit_id = failed_cid
        audit_monitoring = terminal_payload.get("audit_monitoring")
        if type(audit_monitoring) is not bool:
            raise ProductionStop("a production prior audit_monitoring flag is missing or malformed")
        if audit_monitoring is not True:
            raise ProductionStop(
                "a production prior attempt was not audit-monitored; recovery is refused")
        prior_audit_records = terminal_payload.get("audit_co_tenancy")
        if not isinstance(prior_audit_records, list):
            raise ProductionStop("a production prior monitored audit_co_tenancy list is missing")
        for cid in campaigns_done:
            arm, node, seed = expected_by_id[cid]
            group = [record for record in prior_audit_records
                     if isinstance(record, Mapping) and
                     (record.get("arm"), record.get("node"), record.get("instance_seed")) ==
                     (arm, node, seed)]
            audit_validation = validate_audit_co_tenancy(
                group, completed[cid]["campaign_record"], spec, node, seed)
            row = analysis_by_id[cid]
            expected_shared = audit_validation["audit_foreign"] or \
                audit_validation["any_card_shared"]
            if expected_shared and row["card_to_itself"] is not False:
                raise ProductionStop(
                    "a production prior analysis row marks an audit-shared campaign exclusive")
            if not expected_shared and row["card_to_itself"] is not True:
                raise ProductionStop(
                    "a production prior analysis row marks an exclusive campaign shared")
        loss_type = terminal_payload.get("loss_type")
        if loss_type is not None and not isinstance(loss_type, str):
            raise ProductionStop("a production prior STOP loss_type is malformed")
        original_loss_type = loss_type
        reclassification: dict[str, Any] | None = None
        reclassification_matches = [
            (index, record) for index, record in enumerate(reclassification_entries)
            if record["attempt"] == attempt and record["stop_sha256"] == terminal_sha256]
        if len(reclassification_matches) > 1:
            raise ProductionStop("multiple loss reclassification records match the same sealed STOP")
        if reclassification_matches:
            index, reclassification = reclassification_matches[0]
            if terminal != "STOP.json":
                raise ProductionStop("a loss reclassification record must target a sealed STOP.json")
            if reclassification["campaign_id"] != failed_unit_id:
                raise ProductionStop(
                    "a loss reclassification record campaign_id differs from the sealed STOP failed_unit")
            if loss_type is not None:
                raise ProductionStop(
                    "a loss reclassification record may only target an unclassified STOP")
            loss_type = reclassification["reclassified_loss_type"]
            reclassification_matched.add(index)
        if terminal == RECONCILIATION_FILENAME:
            if loss_type != RECONCILIATION_LOSS_TYPE:
                raise ProductionStop("a production reconciliation record must bind loss_type host_or_kill")
            if terminal_payload.get("evidence", {}).get("progress_count") != len(campaigns_done):
                raise ProductionStop("a production reconciliation progress_count differs from campaigns_done")
        recoverable = stop_terminal and len(campaigns_done) < len(expected_campaigns) and \
            loss_type in ALLOWLISTED_INFRA_LOSSES
        attempt_entry = {"attempt": attempt, "terminal": terminal,
                         "campaigns_done": list(campaigns_done),
                         "loss_type": loss_type, "recoverable": recoverable,
                         "failed_unit_id": failed_unit_id,
                         "verdict": terminal_payload.get("verdict"),
                         "audit_co_tenancy": list(terminal_payload.get("audit_co_tenancy"))
                         if isinstance(terminal_payload.get("audit_co_tenancy"), list) else [],
                         "co_tenancy": list(terminal_payload.get("co_tenancy"))
                         if isinstance(terminal_payload.get("co_tenancy"), list) else []}
        if reclassification is not None:
            attempt_entry["original_loss_type"] = original_loss_type
            attempt_entry["loss_reclassification_sha256"] = reclassification["record_sha256"]
        attempt_info.append(attempt_entry)
    if len(reclassification_matched) != len(reclassification_entries):
        raise ProductionStop("a loss reclassification record does not match a sealed prior STOP")
    _validate_escalation_entries(receipt, binding, spec)
    return receipt, completed, attempt_info


def _validate_production_prior_attempts(binding: Mapping[str, Any], spec: R.LaunchSpec,
                                        out_root: Path) -> dict[str, Any]:
    receipt, _completed, _attempts = _validate_prior_attempts_data(binding, spec, out_root)
    return receipt


def _validate_escalation_entries(prior_attempts: Mapping[str, Any], binding: Mapping[str, Any],
                                 spec: R.LaunchSpec) -> list[dict[str, Any]]:
    """Validate coordinator-signed second-loss escalation records bound in the receipt."""
    entries = prior_attempts.get("recovery_escalations", [])
    if entries is None:
        entries = []
    if not isinstance(entries, list):
        raise ProductionStop("prior attempts recovery_escalations must be a list")
    expected_campaigns = {R.campaign_id(spec, arm, node, seed) for arm, node, seed in roster_units(spec)}
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {"path", "sha256"}:
            raise ProductionStop("a recovery escalation binding entry is malformed")
        path = entry.get("path")
        expected = entry.get("sha256")
        if not isinstance(path, str) or not Path(path).is_absolute() or \
                not isinstance(expected, str) or not S.HEX.fullmatch(expected):
            raise ProductionStop("a recovery escalation binding entry path/sha256 is malformed")
        raw = _read(path, "recovery escalation record")
        if _sha_bytes(raw) != expected:
            raise ProductionStop("a recovery escalation record differs from its bound sha256")
        try:
            record = json.loads(raw.decode("utf-8"))
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise ProductionStop("a recovery escalation record is not valid JSON") from exc
        if not isinstance(record, dict) or set(record) != ESCALATION_KEYS or \
                record.get("schema") != ESCALATION_SCHEMA:
            raise ProductionStop(
                f"a recovery escalation record must use {ESCALATION_SCHEMA} and its keys")
        campaign_id = canonical_campaign_key(record.get("campaign_id"))
        if campaign_id is None or campaign_id != record.get("campaign_id") or \
                campaign_id not in expected_campaigns:
            raise ProductionStop("a recovery escalation record names an invalid campaign")
        if type(record.get("prior_losses")) is not int or record["prior_losses"] < 1:
            raise ProductionStop("a recovery escalation record prior_losses is malformed")
        if type(record.get("authorized_attempt")) is not int or record["authorized_attempt"] < 2:
            raise ProductionStop("a recovery escalation record authorized_attempt is malformed")
        if not isinstance(record.get("note_sha256"), str) or not S.HEX.fullmatch(record["note_sha256"]) or \
                record["note_sha256"] != binding.get("note_sha256"):
            raise ProductionStop("a recovery escalation record does not bind the signed note/addendum")
        if not isinstance(record.get("signed_by"), str) or not record["signed_by"].strip():
            raise ProductionStop("a recovery escalation record lacks signed_by")
        if not isinstance(record.get("signed_utc"), str) or not S.UTC.fullmatch(record["signed_utc"]):
            raise ProductionStop("a recovery escalation record lacks a valid signed_utc")
        if not isinstance(record.get("reason"), str) or not record["reason"].strip() or \
                not isinstance(record.get("evidence"), str) or not record["evidence"].strip():
            raise ProductionStop("a recovery escalation record needs a reason and evidence")
    return list(entries)


def verify_recovery_escalation(prior_attempts: Mapping[str, Any], binding: Mapping[str, Any],
                               spec: R.LaunchSpec, *, campaign_id: str,
                               prior_losses: int, attempt: int) -> dict[str, Any] | None:
    """Return the matching escalation record for a second loss, else None."""
    entries = _validate_escalation_entries(prior_attempts, binding, spec)
    matches = []
    for entry in entries:
        raw = _read(entry["path"], "recovery escalation record")
        record = json.loads(raw.decode("utf-8"))
        if record.get("campaign_id") == campaign_id and \
                record.get("prior_losses") == prior_losses and \
                record.get("authorized_attempt") == attempt:
            record = dict(record)
            record["record_sha256"] = entry["sha256"]
            matches.append(record)
    if len(matches) > 1:
        raise ProductionStop("multiple recovery escalation records authorize the same attempt")
    return matches[0] if matches else None


def _validate_loss_reclassification_entries(prior_attempts: Mapping[str, Any],
                                              binding: Mapping[str, Any],
                                              spec: R.LaunchSpec) -> list[dict[str, Any]]:
    """Validate coordinator-signed reclassification records bound in the receipt."""
    entries = prior_attempts.get("loss_reclassifications", [])
    if entries is None:
        entries = []
    if not isinstance(entries, list):
        raise ProductionStop("prior attempts loss_reclassifications must be a list")
    expected_campaigns = {R.campaign_id(spec, arm, node, seed) for arm, node, seed in roster_units(spec)}
    records: list[dict[str, Any]] = []
    seen_paths: set[str] = set()
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {"path", "sha256"}:
            raise ProductionStop("a loss reclassification binding entry is malformed")
        path = entry.get("path")
        expected = entry.get("sha256")
        if not isinstance(path, str) or not Path(path).is_absolute() or \
                not isinstance(expected, str) or not S.HEX.fullmatch(expected):
            raise ProductionStop("a loss reclassification binding entry path/sha256 is malformed")
        if path in seen_paths:
            raise ProductionStop("a loss reclassification binding entry path is duplicated")
        seen_paths.add(path)
        raw = _read(path, "loss reclassification record")
        if _sha_bytes(raw) != expected:
            raise ProductionStop("a loss reclassification record differs from its bound sha256")
        try:
            record = json.loads(raw.decode("utf-8"))
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise ProductionStop("a loss reclassification record is not valid JSON") from exc
        if not isinstance(record, dict) or set(record) != RECLASSIFICATION_KEYS or \
                record.get("schema") != RECLASSIFICATION_SCHEMA:
            raise ProductionStop(
                f"a loss reclassification record must use {RECLASSIFICATION_SCHEMA} and its keys")
        if type(record.get("attempt")) is not int or record["attempt"] < 1:
            raise ProductionStop("a loss reclassification record attempt is malformed")
        campaign_id = record.get("campaign_id")
        if campaign_id is not None:
            canonical = canonical_campaign_key(campaign_id)
            if canonical is None or canonical != campaign_id or canonical not in expected_campaigns:
                raise ProductionStop("a loss reclassification record names an invalid campaign")
        if not isinstance(record.get("stop_sha256"), str) or \
                not S.HEX.fullmatch(record["stop_sha256"]):
            raise ProductionStop("a loss reclassification record stop_sha256 is malformed")
        if record.get("reclassified_loss_type") not in RECLASSIFIABLE_INFRA_LOSSES:
            raise ProductionStop(
                "a loss reclassification record names a non-allowlisted infrastructure loss type")
        if not isinstance(record.get("note_sha256"), str) or \
                not S.HEX.fullmatch(record["note_sha256"]) or \
                record["note_sha256"] != binding.get("note_sha256"):
            raise ProductionStop("a loss reclassification record does not bind the signed note/addendum")
        if not isinstance(record.get("signed_by"), str) or not record["signed_by"].strip():
            raise ProductionStop("a loss reclassification record lacks signed_by")
        if not isinstance(record.get("signed_utc"), str) or not S.UTC.fullmatch(record["signed_utc"]):
            raise ProductionStop("a loss reclassification record lacks a valid signed_utc")
        if not isinstance(record.get("reason"), str) or not record["reason"].strip() or \
                not isinstance(record.get("evidence"), str) or not record["evidence"].strip():
            raise ProductionStop("a loss reclassification record needs a reason and evidence")
        item = dict(record)
        item["record_sha256"] = entry["sha256"]
        records.append(item)
    return records


def verify_loss_reclassification(prior_attempts: Mapping[str, Any], binding: Mapping[str, Any],
                                 spec: R.LaunchSpec, *, attempt: int,
                                 stop_sha256: str) -> dict[str, Any] | None:
    """Return the matching reclassification record for one sealed STOP, else None."""
    entries = _validate_loss_reclassification_entries(prior_attempts, binding, spec)
    matches = [record for record in entries
               if record["attempt"] == attempt and record["stop_sha256"] == stop_sha256]
    if len(matches) > 1:
        raise ProductionStop("multiple loss reclassification records match the same sealed STOP")
    return matches[0] if matches else None


def _json_copy(value: Any) -> Any:
    return json.loads(json.dumps(value, sort_keys=True, allow_nan=False))


def _write_completion_progress(out_root: Path, index: int, payload: Mapping[str, Any]) -> str:
    """Atomically persist one completed campaign's evidence for dead-root recovery."""
    directory = Path(out_root) / PROGRESS_DIR
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{index:03d}.json"
    if path.exists() or path.is_symlink():
        raise ProductionStop(f"completion progress record already exists: {path}")
    text = json.dumps(payload, indent=1, sort_keys=True, allow_nan=False) + "\n"
    tmp = directory / f".{index:03d}.json.tmp-{os.getpid()}"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            pass
        raise
    return _sha_file(path)


PROGRESS_RECORD_KEYS = frozenset({
    "schema", "index", "stage", "launch_id", "attempt", "paper_commit", "harness_commit",
    "pins", "campaign_id", "arm", "node", "instance_seed", "campaign_seal_sha256",
    "audit_seal_sha256", "campaign_record", "audit_row", "admission", "analysis_row",
    "co_tenancy", "audit_co_tenancy", "worker_run_ids", "campaign_flag_entry",
    "audit_monitoring", "previous_progress_sha256", "source_root", "source_attempt",
    "source_paper_commit",
})


def reconcile_attempt_root(root: str | Path, spec: R.LaunchSpec, *,
                           operator: str, evidence: str,
                           binding: Mapping[str, Any] | None = None,
                           note: Mapping[str, Any] | None = None,
                           note_digest: str | None = None,
                           launch_spec_sha256: str | None = None,
                           harness_root: str | Path | None = None,
                           now: datetime | None = None) -> dict[str, Any]:
    """Write a signed operator reconciliation record for an unsealed dead root.

    Read-only inspection first: verify the root is the signed fresh-attempt
    path for this note/binding/launch spec, verify every journaled completed
    campaign and audit against its own seal, then write RECONCILIATION.json and
    seal the root so a recovery attempt (attempt N+1) can import the prefix.
    """
    if not isinstance(binding, Mapping) or not isinstance(note, Mapping) or \
            not isinstance(note_digest, str) or not S.HEX.fullmatch(note_digest) or \
            not isinstance(launch_spec_sha256, str) or not S.HEX.fullmatch(launch_spec_sha256):
        raise ProductionStop(
            "operator reconciliation requires the signed note, its digest, the launch binding and the launch spec digest")
    if binding.get("schema") != S.ADDENDUM_SCHEMA or binding.get("note_sha256") != note_digest or \
            binding.get("launch_spec_sha256") != launch_spec_sha256:
        raise ProductionStop("the reconciliation note/binding/launch digests disagree")
    if note.get("approved") != "true" or note.get("stage") != STAGE or \
            note.get("classification") != CLASSIFICATION:
        raise ProductionStop("the reconciliation note is not an approved production note")
    if note.get("launch_spec_sha256") not in {"<pin>", launch_spec_sha256}:
        raise ProductionStop("the reconciliation note does not bind this launch spec")
    try:
        S._git_ancestor(note.get("paper_commit", ""), spec.paper_commit)
    except PUBLIC_ERROR as exc:
        raise ProductionStop(
            "the reconciliation note paper commit is not an ancestor of the launch commit") from exc
    try:
        supersessions = S._pin_supersessions(binding.get("pin_supersessions", {}))
        S._check_pin_supersessions(supersessions, spec)
    except PUBLIC_ERROR as exc:
        raise ProductionStop(str(exc)) from exc
    harness_chain = supersessions.get("harness_commit")
    note_harness = note.get("harness_commit")
    if harness_chain is None:
        if note_harness != spec.harness_commit:
            raise ProductionStop(
                "the reconciliation note harness commit differs from the launch spec without a recorded supersession")
    elif harness_chain[0]["from_sha256"] != note_harness or \
            harness_chain[-1]["to_sha256"] != spec.harness_commit:
        raise ProductionStop(
            "the reconciliation note harness commit differs from the launch spec without a recorded supersession")
    if harness_chain is not None and harness_root is not None:
        try:
            effective = S.effective_harness_commit(note, binding, harness_root=harness_root)
        except PUBLIC_ERROR as exc:
            raise ProductionStop(str(exc)) from exc
        if effective != spec.harness_commit:
            raise ProductionStop(
                "the reconciliation effective harness commit differs from the launch spec")
    declaration = binding.get("launch_id_and_fresh_attempt_root")
    prefix = f"{spec.launch_id}:"
    if not isinstance(declaration, str) or not declaration.startswith(prefix) or \
            not declaration[len(prefix):]:
        raise ProductionStop("the reconciliation binding has no signed fresh-attempt-root declaration")
    if note.get("launch_id_and_fresh_attempt_root") not in {"<pin>", declaration}:
        raise ProductionStop("the reconciliation note and binding disagree on the fresh-attempt root")
    declared_root = Path(declaration[len(prefix):]).resolve()
    root_path = Path(root)
    if not root_path.is_dir() or root_path.is_symlink():
        raise ProductionStop("the attempted root is absent, not a directory or a symlink")
    if root_path.resolve() != declared_root:
        raise ProductionStop("the reconciliation root differs from the signed fresh-attempt-root declaration")
    try:
        refuse_sealed(root_path)
    except RuntimeError as exc:
        raise ProductionStop(f"the attempted root is inside a sealed tree: {exc}") from exc
    if not isinstance(operator, str) or not operator.strip() or len(operator) > 200 or "\n" in operator:
        raise ProductionStop("reconciliation requires a valid operator name")
    if not isinstance(evidence, str) or not evidence.strip():
        raise ProductionStop("reconciliation requires non-empty operator evidence")
    for terminal_name in ("STOP.json", "production-summary.json", RECONCILIATION_FILENAME):
        if (root_path / terminal_name).exists() or (root_path / terminal_name).is_symlink():
            raise ProductionStop(f"the attempted root already has {terminal_name}; reconciliation refuses")
    # A torn SHA256SUMS from a killed seal is untrusted and will be replaced by
    # the new seal; require the attempt root to contain only attempt structure.
    allowed_top = {"progress", "audits", "proposer_renewals.jsonl", "analysis-inputs.json",
                   "SHA256SUMS", *spec.arms}
    allowed_dirs = {PROGRESS_DIR, "audits", *spec.arms}
    allowed_files = {"proposer_renewals.jsonl", "analysis-inputs.json", "SHA256SUMS"}
    for entry in sorted(root_path.iterdir()):
        name = entry.name
        if entry.is_symlink():
            raise ProductionStop(f"unexpected symlink in the reconciliation attempt root: {name}")
        if name in allowed_top:
            if name in allowed_dirs and not entry.is_dir():
                raise ProductionStop(
                    f"reconciliation attempt root entry {name} is not a directory")
            if name in allowed_files and not entry.is_file():
                raise ProductionStop(
                    f"reconciliation attempt root entry {name} is not a regular file")
            continue
        if entry.is_file() and name.startswith("sidecar-") and name.endswith(".log"):
            continue
        raise ProductionStop(f"unexpected entry in the reconciliation attempt root: {name}")
    expected_units = roster_units(spec)
    expected_campaigns = [R.campaign_id(spec, arm, node, seed) for arm, node, seed in expected_units]
    progress_dir = root_path / PROGRESS_DIR
    progress_files: list[Path] = []
    if progress_dir.exists() or progress_dir.is_symlink():
        if not progress_dir.is_dir() or progress_dir.is_symlink():
            raise ProductionStop("the completion progress path is malformed")
        raw_entries = sorted(progress_dir.iterdir())
        for item in raw_entries:
            if re.fullmatch(r"\.\d{3}\.json\.tmp-\d+", item.name):
                continue
            if not item.is_file() or item.is_symlink():
                raise ProductionStop("the completion progress directory contains a non-regular entry")
            progress_files.append(item)
    records: list[dict[str, Any]] = []
    chain_head: str | None = None
    for index, path in enumerate(progress_files):
        if path.name != f"{index:03d}.json":
            raise ProductionStop("completion progress records are not contiguous from 000.json")
        raw = _read(path, "completion progress record")
        digest = _sha_bytes(raw)
        try:
            record = json.loads(raw.decode("utf-8"))
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise ProductionStop(f"completion progress record {path.name} is not valid JSON") from exc
        if not isinstance(record, dict) or set(record) != PROGRESS_RECORD_KEYS or \
                record.get("schema") != PROGRESS_SCHEMA:
            raise ProductionStop(f"completion progress record {path.name} is malformed")
        if record.get("index") != index or record.get("previous_progress_sha256") != chain_head:
            raise ProductionStop(f"completion progress record {path.name} breaks the hash chain")
        if record.get("stage") != STAGE or record.get("launch_id") != spec.launch_id or \
                record.get("attempt") != spec.attempt or record.get("paper_commit") != spec.paper_commit or \
                record.get("harness_commit") != spec.harness_commit or record.get("pins") != dict(spec.pins):
            raise ProductionStop(f"completion progress record {path.name} has the wrong identity or pins")
        arm, node, seed = expected_units[index]
        cid = expected_campaigns[index]
        if record.get("campaign_id") != cid or \
                (record.get("arm"), record.get("node"), record.get("instance_seed")) != (arm, node, seed):
            raise ProductionStop(f"completion progress record {path.name} is out of roster order")
        if record.get("audit_monitoring") is not True:
            raise ProductionStop(f"completion progress record {path.name} was not audit-monitored")
        source_root = record.get("source_root")
        source_attempt = record.get("source_attempt")
        source_paper_commit = record.get("source_paper_commit")
        if not isinstance(source_root, str) or not source_root or \
                type(source_attempt) is not int or not 1 <= source_attempt <= spec.attempt or \
                not isinstance(source_paper_commit, str) or not S.COMMIT.fullmatch(source_paper_commit):
            raise ProductionStop(f"completion progress record {path.name} source provenance is malformed")
        if source_attempt == spec.attempt and Path(source_root).resolve() != root_path.resolve():
            raise ProductionStop(f"completion progress record {path.name} current-attempt source root differs")
        provenance = {"campaign_id": cid, "attempt": source_attempt, "root": source_root,
                      "campaign_seal_sha256": record.get("campaign_seal_sha256"),
                      "audit_seal_sha256": record.get("audit_seal_sha256")}
        attempt_row = {"attempt": source_attempt, "paper_commit": source_paper_commit,
                       "worker_host": spec.worker["host"], "worker_gpu_uuid": spec.worker["gpu_uuid"],
                       "gpu_model": spec.gpu_models[node]}
        info = _verify_prior_completed_campaign(
            spec, cid, provenance, attempt_row, arm, node, seed, {})
        if info["campaign_record"] != record.get("campaign_record") or \
                info["audit_row"] != record.get("audit_row"):
            raise ProductionStop(f"completion progress record {path.name} differs from its sealed campaign/audit")
        admission = record.get("admission")
        analysis_row = record.get("analysis_row")
        if not isinstance(admission, dict) or not isinstance(analysis_row, dict):
            raise ProductionStop(f"completion progress record {path.name} lacks admission/analysis rows")
        if (admission.get("arm"), admission.get("node"), admission.get("instance_seed")) != (arm, node, seed) or \
                (analysis_row.get("campaign_id"), analysis_row.get("arm"), analysis_row.get("node"),
                 analysis_row.get("instance_seed")) != (cid, arm, node, seed) or \
                type(analysis_row.get("card_to_itself")) is not bool:
            raise ProductionStop(f"completion progress record {path.name} admission/analysis identity is malformed")
        worker = R.require_worker_admitted(admission.get("worker"))
        if worker.get("host") != spec.worker["host"] or worker.get("gpu_uuid") != spec.worker["gpu_uuid"]:
            raise ProductionStop(f"completion progress record {path.name} binds another worker host/GPU")
        co_rows = record.get("co_tenancy")
        audit_rows = record.get("audit_co_tenancy")
        worker_ids = record.get("worker_run_ids")
        if not isinstance(co_rows, list) or not isinstance(audit_rows, list) or \
                not isinstance(worker_ids, list) or any(not isinstance(item, str) for item in worker_ids):
            raise ProductionStop(f"completion progress record {path.name} sharing evidence is malformed")
        audit_validation = validate_audit_co_tenancy(
            audit_rows, info["campaign_record"], spec, node, seed)
        expected_shared = audit_validation["audit_foreign"] or audit_validation["any_card_shared"]
        if expected_shared and analysis_row["card_to_itself"] is not False:
            raise ProductionStop(f"completion progress record {path.name} marks a shared campaign exclusive")
        if not expected_shared and analysis_row["card_to_itself"] is not True:
            raise ProductionStop(f"completion progress record {path.name} marks an exclusive campaign shared")
        ledger_ids = sorted(R._executed_run_ids(info["campaign_record"].get("ledger") or []))
        flags = { (arm, node, seed): record.get("campaign_flag_entry") }
        resolved_flag, resolved_reason = resolve_campaign_card_to_itself(
            flags, (arm, node, seed), co_tenancy_rows=co_rows, state={},
            ledger_run_ids=ledger_ids, worker_run_ids=worker_ids,
            audit_foreign=audit_validation["audit_foreign"])
        if resolved_flag is not analysis_row["card_to_itself"] or \
                resolved_reason != analysis_row.get("card_to_itself_reason"):
            raise ProductionStop(
                f"completion progress record {path.name} sharing resolution differs from its analysis row")
        records.append(record)
        chain_head = digest
    # Refuse an unjournaled sealed campaign+audit pair beyond the verified prefix.
    for arm, node, seed in expected_units[len(records):]:
        target = root_path / arm / node / R.instance_id(spec, node, seed)
        audit_dir = root_path / "audits" / arm / node / R.instance_id(spec, node, seed)
        if (target / "SHA256SUMS").is_file() and (audit_dir / "SHA256SUMS").is_file():
            raise ProductionStop(
                "a sealed completed campaign/audit is not in the completion progress journal")
    campaigns_done = [record["campaign_id"] for record in records]
    admissions = [_json_copy(record["admission"]) for record in records]
    audits = [_json_copy(record["audit_row"]) for record in records]
    analysis_rows = [_json_copy(record["analysis_row"]) for record in records]
    analysis_inputs = {
        "schema": "r1_d3c_production_analysis_inputs/v1",
        "campaigns": analysis_rows,
        "counts": {"total": len(analysis_rows),
                   "card_to_itself_false": sum(1 for row in analysis_rows if row["card_to_itself"] is False),
                   "card_to_itself_true": sum(1 for row in analysis_rows if row["card_to_itself"] is True)},
    }
    provenance = [{"campaign_id": record["campaign_id"], "attempt": record["source_attempt"],
                   "root": record["source_root"],
                   "campaign_seal_sha256": record["campaign_seal_sha256"],
                   "audit_seal_sha256": record["audit_seal_sha256"]} for record in records]
    failed_unit = None
    if len(records) < len(expected_campaigns):
        arm, node, seed = expected_units[len(records)]
        failed_unit = {"arm": arm, "node": node, "instance_seed": seed,
                       "campaign_id": expected_campaigns[len(records)]}
    audit_co_tenancy = [dict(row) for record in records for row in record["audit_co_tenancy"]]
    co_tenancy = [dict(row) for record in records for row in record["co_tenancy"]]
    signed_utc = _utc_now(now).strftime("%Y-%m-%dT%H:%M:%SZ")
    payload = {
        "schema": RECONCILIATION_SCHEMA, "stage": STAGE, "classification": CLASSIFICATION,
        "launch_id": spec.launch_id, "attempt": spec.attempt,
        "paper_commit": spec.paper_commit, "harness_commit": spec.harness_commit,
        "pins": dict(spec.pins), "campaigns_done": campaigns_done,
        "campaign_provenance": provenance, "admissions": admissions, "audits": audits,
        "analysis_inputs": analysis_inputs, "audit_monitoring": True,
        "audit_co_tenancy": audit_co_tenancy, "co_tenancy": co_tenancy,
        "failed_unit": failed_unit, "loss_type": RECONCILIATION_LOSS_TYPE,
        "operator": operator, "signed_utc": signed_utc,
        "evidence": {"root": str(root_path.resolve()), "progress_count": len(records),
                     "progress_chain_head": chain_head, "operator_evidence": evidence},
        "recovery": {"mode": "operator_reconciliation", "reused_campaign_ids": campaigns_done,
                     "rerun_start_campaign": failed_unit["campaign_id"] if failed_unit else None},
        "error": "operator reconciliation of an unsealed dead attempt root",
    }
    validate_reconciliation_record(payload, root_path, spec,
                                   {"attempt": spec.attempt, "paper_commit": spec.paper_commit})
    T.write_json_once(root_path / RECONCILIATION_FILENAME, payload)
    T.seal(root_path)
    return {"reconciliation": payload,
            "record_sha256": _sha_file(root_path / RECONCILIATION_FILENAME),
            "root_seal_sha256": _sha_file(root_path / "SHA256SUMS"),
            "root": str(root_path.resolve())}


def reconcile_production_attempt(root: str | Path, note_path: str | Path, note_sha256: str,
                                 launch_path: str | Path, launch_sha256: str,
                                 binding_path: str | Path, binding_sha256: str, *,
                                 operator: str, evidence: str,
                                 harness_root: str | Path | None = None,
                                 now: datetime | None = None) -> dict[str, Any]:
    """CLI/operator entry point: verify the signed note/binding, then reconcile."""
    note, note_digest = load_production_note(note_path, note_sha256)
    binding = S.load_launch_binding(binding_path, binding_sha256, note_digest)
    if binding.get("launch_spec_sha256") != launch_sha256:
        raise ProductionStop("the launch-binding addendum does not bind this launch spec")
    spec, digest = load_production_spec(launch_path, launch_sha256)
    if digest != launch_sha256:
        raise ProductionStop("the production launch spec digest differs")
    return reconcile_attempt_root(
        root, spec, operator=operator, evidence=evidence, binding=binding,
        note=note, note_digest=note_digest, launch_spec_sha256=launch_sha256,
        harness_root=harness_root, now=now)

def validate_production_launch(note: Mapping[str, str], binding: Mapping[str, Any], spec: R.LaunchSpec,
                               runtime: Mapping[str, Any], *, launch_spec_sha256: str,
                               runtime_sha256: str, binding_sha256: str,
                               repo: Path | None = None, note_path: str | Path | None = None,
                               note_sha256: str | None = None, binding_path: str | Path | None = None,
                               launch_path: str | Path | None = None,
                               runtime_path: str | Path | None = None,
                               out_root: str | Path | None = None) -> dict[str, Any]:
    repo = Path(repo) if repo is not None else Path(__file__).resolve().parents[2]
    if binding["launch_spec_sha256"] != launch_spec_sha256:
        raise ProductionStop("the launch-binding addendum does not bind this launch spec")
    for key in ("launch_spec_sha256", "independent_review_commit", "launch_id_and_fresh_attempt_root"):
        if note[key] != "<pin>" and note[key] != binding[key]:
            raise ProductionStop(f"the signed note and addendum disagree on {key}")
    S._git_ancestor(note["paper_commit"], spec.paper_commit)
    harness_root = Path(runtime["harness_root"])
    effective = S.effective_harness_commit(note, binding, harness_root=harness_root)
    if spec.harness_commit != effective:
        raise ProductionStop("the launch spec harness commit differs from the effective signed harness commit")
    _validate_production_final_fixture(binding, spec)
    _validate_production_matched_suite(binding, note, spec, harness_root=harness_root)
    _validate_production_launch_fixtures(binding, runtime, spec)
    identity = _validate_proposer_identity(runtime)
    chain_state = validate_renewal_chain(runtime, spec, identity, now=_utc_now(), not_before=note["signed_utc"])
    if spec.notes.get("production_runtime_sha256") != runtime_sha256:
        raise ProductionStop("the launch spec does not bind this production runtime")
    if spec.notes.get("independent_review_commit") != binding["independent_review_commit"]:
        raise ProductionStop("the launch spec does not bind the addendum's independent review commit")
    if spec.notes.get("launch_id_and_fresh_attempt_root") != binding["launch_id_and_fresh_attempt_root"]:
        raise ProductionStop("the launch spec does not bind the addendum's fresh-attempt declaration")
    if binding["driver_sha256"] != _sha_file(Path(__file__)):
        raise ProductionStop("the launch-binding addendum does not bind this production driver")
    S._check_pin_supersessions(S._pin_supersessions(binding["pin_supersessions"]), spec)
    runtime_check = validate_production_runtime_files(spec, runtime)
    if _mapping_sha(runtime["paper_file_pins"]) != binding["paper_file_pins_sha256"] or \
            _mapping_sha(runtime["harness_file_pins"]) != binding["harness_file_pins_sha256"]:
        raise ProductionStop("the addendum does not bind the runtime file-pin maps")
    for relative, digest in runtime["paper_file_pins"].items():
        path = Path(relative)
        if path.is_absolute() or ".." in path.parts:
            raise ProductionStop("a paper file pin escapes the repository")
        S._check_file_pin(repo / path, digest, f"paper pin {relative}")
    for relative, digest in runtime["harness_file_pins"].items():
        path = Path(relative)
        if path.is_absolute() or ".." in path.parts:
            raise ProductionStop("a harness file pin escapes the harness root")
        S._check_file_pin(harness_root / path, digest, f"harness pin {relative}")
    validate_snapshot_policy(binding, spec, runtime)
    launch_materials: dict[str, str] = {}
    launch_material_digests: dict[str, str] = {}
    if note_path is not None:
        resolved = str(Path(note_path).resolve())
        actual = _sha_file(note_path)
        if note_sha256 is not None and actual != note_sha256:
            raise ProductionStop("the signed note file differs from its supplied sha256")
        launch_materials["note"] = resolved
        launch_material_digests[resolved] = actual
    if binding_path is not None:
        resolved = str(Path(binding_path).resolve())
        if _sha_file(binding_path) != binding_sha256:
            raise ProductionStop("the launch-binding file differs from its supplied sha256")
        launch_materials["binding"] = resolved
        launch_material_digests[resolved] = binding_sha256
    if launch_path is not None:
        resolved = str(Path(launch_path).resolve())
        if _sha_file(launch_path) != launch_spec_sha256:
            raise ProductionStop("the launch-spec file differs from its supplied sha256")
        launch_materials["launch"] = resolved
        launch_material_digests[resolved] = launch_spec_sha256
    if runtime_path is not None:
        resolved = str(Path(runtime_path).resolve())
        if _sha_file(runtime_path) != runtime_sha256:
            raise ProductionStop("the runtime file differs from its supplied sha256")
        launch_materials["runtime"] = resolved
        launch_material_digests[resolved] = runtime_sha256
    walk = walk_production_paths(
        runtime, binding, spec=spec, out_root=out_root,
        launch_materials=launch_materials, launch_material_digests=launch_material_digests)
    return {"runtime": runtime_check, "chain_state": chain_state, "static_walk": walk,
            "launch_fixtures": _validate_production_launch_fixtures(binding, runtime, spec)}


def _walk_path_fields(value: Any, trail: str = "") -> list[tuple[str, Mapping[str, Any], str, str]]:
    found: list[tuple[str, Mapping[str, Any], str, str]] = []
    if isinstance(value, Mapping):
        for key, item in value.items():
            here = f"{trail}.{key}" if trail else str(key)
            if isinstance(item, (Mapping, list)):
                found.extend(_walk_path_fields(item, here))
            elif isinstance(item, str) and (key == "path" or key.endswith("_path") or key in PATH_FIELD_KEYS) and \
                    (key != "data_path" and "/" in item):
                found.append((here, value, key, item))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            if isinstance(item, (Mapping, list)):
                found.extend(_walk_path_fields(item, f"{trail}[{index}]"))
            elif isinstance(item, str) and (trail.endswith("lease_paths") or trail.endswith("_paths")) \
                    and "/" in item:
                found.append((f"{trail}[{index}]", {}, "path", item))
    return found


def _validate_argv_arguments(runtime: Mapping[str, Any], *,
                             binding: Mapping[str, Any] | None = None,
                             spec: R.LaunchSpec | None = None,
                             out_root: str | Path | None = None,
                             launch_materials: Mapping[str, str | Path] | None = None,
                             launch_material_digests: Mapping[str, str] | None = None
                             ) -> list[dict[str, str]]:
    """Validate every pinned argv token by its declared runtime kind."""
    validate_argv_binding(runtime)
    cfg = validate_watchdog_config(runtime)
    watchdog_attestation = validate_watchdog_attestation(runtime)
    pinned = runtime["pinned_argv"]
    kinds_map = runtime["argv_argument_kinds"]
    argv_pins = runtime["argv_file_pins"]
    expected_materials = {
        name: str(Path(path).resolve()) for name, path in (launch_materials or {}).items()}
    material_digests = {
        str(Path(path).resolve()): digest
        for path, digest in (launch_material_digests or {}).items()}
    declared_urls: set[str] = set()
    for value, label in ((cfg["base_url"], "watchdog base_url"),
                         (runtime.get("sidecar_url"), "sidecar_url"),
                         ((runtime.get("proposer") or {}).get("base_url"), "proposer base_url")):
        if value is not None:
            declared_urls.add(_normalise_endpoint(value, label))
    watchdog_url = _normalise_endpoint(cfg["base_url"], "watchdog base_url")
    expected_fresh_root: str | None = None
    if binding is not None and spec is not None:
        declaration = binding.get("launch_id_and_fresh_attempt_root")
        prefix = f"{spec.launch_id}:"
        if not isinstance(declaration, str) or not declaration.startswith(prefix) or \
                not declaration[len(prefix):]:
            raise ProductionStop("the signed fresh-attempt declaration does not name an output root")
        expected_fresh_root = str(Path(declaration[len(prefix):]).resolve())
    checked: list[dict[str, str]] = []
    referenced_files: set[str] = set()
    token_paths: dict[str, str] = {}
    for role, argv in pinned.items():
        kinds = kinds_map[role]
        previous: str | None = None
        for index, (arg, kind) in enumerate(zip(argv, kinds)):
            trail = f"argv.{role}[{index}]"
            remote_flag = previous if role == "watchdog" and previous in {
                "--proposer-dir", "--lease", "--token-file"} else None
            if remote_flag is not None and kind != "literal":
                if not Path(arg).is_absolute():
                    raise ProductionStop(f"{trail} {remote_flag} must be an absolute TASL-7 path")
                if arg in argv_pins:
                    raise ProductionStop(
                        f"{trail} remote watchdog path must not be hashed in argv_file_pins")
                expected_remote = {
                    "--proposer-dir": watchdog_attestation["proposer_dir"],
                    "--lease": watchdog_attestation["lease_path"],
                    "--token-file": watchdog_attestation["token_file_path"],
                }[remote_flag]
                if arg != expected_remote:
                    raise ProductionStop(
                        f"{trail} {remote_flag} differs from the TASL-7 watchdog attestation")
                checked.append({"trail": trail, "path": arg, "kind": "remote_watchdog_path"})
                previous = arg
                continue
            if kind == "literal":
                if previous in ARGV_DIGEST_FLAGS:
                    raise ProductionStop(
                        f"{trail} digest flag {previous} must use its declared placeholder kind")
                if role == "wrapper" and previous == "--token-env" and arg != cfg["token_env"]:
                    raise ProductionStop(
                        f"{trail} --token-env differs from the watchdog token_env")
            elif kind == "digest_placeholder":
                expected_placeholder = ARGV_DIGEST_PLACEHOLDERS.get(previous)
                if expected_placeholder is None or arg != expected_placeholder:
                    raise ProductionStop(f"{trail} digest placeholder is malformed for {previous}")
                semantic = ARGV_DIGEST_FLAGS.get(previous)
                if semantic is not None and semantic not in expected_materials:
                    raise ProductionStop(
                        f"{trail} digest placeholder {previous} lacks a bound {semantic} material")
                checked.append({"trail": trail, "path": arg, "kind": "digest_placeholder"})
            elif kind == "file":
                path = Path(arg)
                if not path.is_absolute() or not path.is_file():
                    raise ProductionStop(f"{trail} file argument is absent or not absolute: {arg}")
                if arg not in argv_pins:
                    raise ProductionStop(f"{trail} file argument is not pinned in argv_file_pins")
                expected = argv_pins.get(arg)
                if not isinstance(expected, str) or not S.HEX.fullmatch(expected):
                    raise ProductionStop(f"{trail} file pin is malformed")
                actual = _sha_file(path)
                if actual != expected:
                    raise ProductionStop(f"{trail} file argument differs from its sha256")
                referenced_files.add(arg)
                checked.append({"trail": trail, "path": arg, "kind": "file", "sha256": actual})
            elif kind == "launch_material":
                semantic = ARGV_LAUNCH_MATERIAL_FLAGS.get(previous)
                if semantic is None:
                    raise ProductionStop(f"{trail} launch_material has no declared flag")
                expected_path = expected_materials.get(semantic)
                if expected_path is None:
                    raise ProductionStop(
                        f"{trail} launch material {semantic} lacks bound path context")
                if str(Path(arg).resolve()) != expected_path:
                    raise ProductionStop(
                        f"{trail} launch material differs from the bound {semantic} path")
                if arg in argv_pins:
                    raise ProductionStop(
                        f"{trail} launch material must not be self-pinned in argv_file_pins")
                path = Path(expected_path)
                if not path.is_file():
                    raise ProductionStop(f"{trail} launch material is absent: {arg}")
                expected_digest = material_digests.get(expected_path)
                if not isinstance(expected_digest, str) or not S.HEX.fullmatch(expected_digest):
                    raise ProductionStop(
                        f"{trail} launch material {semantic} lacks a bound digest")
                actual = _sha_file(path)
                if actual != expected_digest:
                    raise ProductionStop(
                        f"{trail} launch material {semantic} differs from its bound digest")
                checked.append({"trail": trail, "path": arg, "kind": "launch_material",
                                "sha256": actual})
            elif kind == "private_token":
                path = Path(arg)
                if not path.is_absolute() or path.is_symlink() or not path.is_file():
                    raise ProductionStop(f"{trail} private token path is absent or not a regular file")
                if arg in argv_pins:
                    raise ProductionStop(
                        f"{trail} private token path must never be hashed in argv_file_pins")
                try:
                    mode = path.stat().st_mode
                except OSError as exc:
                    raise ProductionStop(f"{trail} private token path is unreadable") from exc
                if mode & 0o077:
                    raise ProductionStop(f"{trail} private token file must be mode 0600")
                token_paths[role] = arg
                checked.append({"trail": trail, "path": arg, "kind": "private_token"})
            elif kind == "dir":
                path = Path(arg)
                if not path.is_absolute() or not path.is_dir():
                    raise ProductionStop(f"{trail} directory argument is absent or not a directory")
                if arg in argv_pins:
                    raise ProductionStop(f"{trail} directory must not be hashed in argv_file_pins")
                checked.append({"trail": trail, "path": arg, "kind": "dir"})
            elif kind == "url":
                normalised = _normalise_endpoint(arg, f"{trail} URL")
                if (role == "wrapper" and previous == "--watchdog-url") or \
                        (role == "heartbeat" and previous == "--url"):
                    if normalised != watchdog_url:
                        raise ProductionStop(
                            f"{trail} URL differs from the declared watchdog endpoint")
                elif normalised not in declared_urls:
                    raise ProductionStop(f"{trail} URL is not a declared service endpoint")
                checked.append({"trail": trail, "path": normalised, "kind": "url"})
            elif kind == "fresh_root":
                path = Path(arg)
                if not path.is_absolute():
                    raise ProductionStop(f"{trail} fresh root must be absolute")
                if path.exists() or path.is_symlink():
                    raise ProductionStop(f"{trail} fresh output root exists: {arg}")
                parent = path.parent
                if not parent.is_dir():
                    raise ProductionStop(f"{trail} fresh output root parent is absent: {parent}")
                resolved = str(path.resolve())
                if expected_fresh_root is not None and resolved != expected_fresh_root:
                    raise ProductionStop(
                        f"{trail} fresh root differs from the signed fresh-attempt declaration")
                if out_root is not None and resolved != str(Path(out_root).resolve()):
                    raise ProductionStop(f"{trail} fresh root differs from the launch --out-root")
                checked.append({"trail": trail, "path": resolved, "kind": "fresh_root"})
            elif kind in ARGV_PLACEHOLDERS:
                checked.append({"trail": trail, "path": arg, "kind": kind})
            else:  # pragma: no cover - validate_argv_binding rejects unknown kinds
                raise ProductionStop(f"{trail} has an undeclared argument kind")
            previous = arg
    if set(argv_pins) != referenced_files:
        missing = sorted(set(argv_pins) - referenced_files)
        if missing:
            raise ProductionStop(f"argv file pin is unreferenced by a file argument: {missing[:4]}")
    if "wrapper" in token_paths and "heartbeat" in token_paths and \
            token_paths["wrapper"] != token_paths["heartbeat"]:
        raise ProductionStop("wrapper and heartbeat token-file paths disagree")
    return checked


def walk_production_paths(runtime: Mapping[str, Any], binding: Mapping[str, Any] | None = None,
                          *, spec: R.LaunchSpec | None = None,
                          out_root: str | Path | None = None,
                          launch_materials: Mapping[str, str | Path] | None = None,
                          launch_material_digests: Mapping[str, str] | None = None) -> dict[str, Any]:
    """Resolve every bound path and argv path before Gate A or launch (PD-8)."""
    checked: list[dict[str, str]] = []
    seen: set[str] = set()
    for trail, owner, key, value in _walk_path_fields(runtime):
        path = Path(value)
        if not path.exists():
            raise ProductionStop(f"bound path {trail} is absent: {value}")
        record = {"trail": trail, "path": str(path), "kind": "dir" if path.is_dir() else "file"}
        if path.is_file():
            sibling = key[:-5] + "_sha256" if key.endswith("_path") else None
            expected = owner.get(sibling) if sibling else None
            if isinstance(expected, str):
                actual = _sha_file(path)
                if actual != expected:
                    raise ProductionStop(f"bound path {trail} differs from its sha256")
                record["sha256"] = actual
        seen.add(str(path.resolve()))
        checked.append(record)
    argv_pins = runtime.get("argv_file_pins")
    if not isinstance(argv_pins, dict):
        raise ProductionStop("runtime argv_file_pins must be an object")
    # Validate declared argument kinds before touching any argv_file_pins path:
    # a private token path illegally listed in the pin map is rejected without
    # being read or hashed first.
    checked.extend(_validate_argv_arguments(
        runtime, binding=binding, spec=spec, out_root=out_root,
        launch_materials=launch_materials, launch_material_digests=launch_material_digests))
    # Every argv_file_pins entry was already verified once as a declared file
    # argument by _validate_argv_arguments (and unreferenced pins were refused);
    # do not hash the same file a second time here.
    for path_text in argv_pins:
        seen.add(str(Path(path_text).resolve()))
    pinned_argv = runtime["pinned_argv"]
    batch = runtime.get("batch_dependencies")
    if not isinstance(batch, list) or any(not isinstance(item, str) for item in batch):
        raise ProductionStop("batch_dependencies must be a list of paths")
    for item in batch:
        if item not in runtime.get("paper_file_pins", {}):
            raise ProductionStop(f"r1/batch dependency {item} is not pinned in paper_file_pins")
    if binding is not None:
        for key in ("final_fixture_receipt_path", "matched_suite_receipt_path",
                    "launch_fixture_receipt_path", "prior_attempts_path", "snapshot_policy_path"):
            path = Path(binding[key])
            if not path.is_file():
                raise ProductionStop(f"binding path {key} is absent: {path}")
            digest = binding[key.replace("_path", "_sha256")]
            if _sha_file(path) != digest:
                raise ProductionStop(f"binding path {key} differs from its sha256")
    if spec is not None:
        for node in spec.nodes:
            cfg = runtime["nodes"][node]
            if _sha_file(cfg["node_spec_path"]) != spec.node_spec_sha256[node]:
                raise ProductionStop(f"{node} node spec differs from its launch pin")
    return {"paths_checked": len(checked), "argv_roles": sorted(pinned_argv), "batch_dependencies": list(batch),
            "checked": checked}


def validate_recovery_policy(runtime: Mapping[str, Any]) -> dict[str, Any]:
    if "recovery_policy" in runtime:
        raise ProductionStop("recovery_policy options are retired; affected-unit recovery is the only behaviour")
    return {"mode": "affected_unit_only", "rerun_completed_campaigns": False}


_CAMPAIGN_KEY_RE = re.compile(
    r"^(?:d3c:)?(?P<arm>[A-Za-z0-9]+):(?P<node>[A-Za-z0-9_]+?)(?::|__s)(?P<seed>[0-9]+)$")


def canonical_campaign_key(value: Any) -> str | None:
    """Return the one production campaign key (``d3c:<arm>:<node>__s<seed>``).

    Both the canonical production id and the legacy exception-handler spelling
    (``<arm>:<node>:<seed>``) normalise to the same key.  Anything else is
    rejected so a recovery plan cannot bypass completed-campaign immutability
    through an alternate spelling.
    """
    if not isinstance(value, str) or not value or value != value.strip():
        return None
    match = _CAMPAIGN_KEY_RE.fullmatch(value)
    if match is None:
        return None
    try:
        return O.campaign_id(match.group("arm"), match.group("node"), int(match.group("seed")))
    except Exception:
        return None


def plan_recovery(loss_type: str, *, confirmed_terminal_state: bool, charges_reconciled: bool,
                  leases_reconciled: bool, inputs_unchanged: bool, fresh_path: bool,
                  same_hardware_class: bool, prior_losses_same_unit: int = 0,
                  escalation_authorized: bool = False,
                  completed_campaigns: Sequence[str] = (),
                  rerun_campaigns: Sequence[str] | None = None,
                  affected_unit: str | None = None) -> dict[str, Any]:
    """Author-ruled recovery: rerun only the affected lost unit in a fresh path.

    Completed campaigns are immutable inputs.  A plan that would rerun any
    completed campaign, or any campaign other than the affected lost unit,
    STOPs.  No flag changes this behaviour (R1-D3C-PRODUCTION-AUTHOR-RULINGS).
    """
    if loss_type in INELIGIBLE_LOSSES or loss_type not in ALLOWLISTED_INFRA_LOSSES:
        return {"action": "STOP", "eligible": False, "reason": f"loss type {loss_type!r} is not allowlisted"}
    if not all(value is True for value in (
            confirmed_terminal_state, charges_reconciled, leases_reconciled, inputs_unchanged,
            fresh_path, same_hardware_class)):
        return {"action": "STOP", "eligible": False,
                "reason": "terminal state, charges, leases, inputs, fresh path or hardware class not reconciled"}
    completed = set()
    for item in completed_campaigns:
        canonical_item = canonical_campaign_key(item)
        if canonical_item is None:
            return {"action": "STOP", "eligible": False,
                    "reason": f"completed campaign identifier is not canonical: {item!r}"}
        completed.add(canonical_item)
    if not isinstance(affected_unit, str) or not affected_unit or not affected_unit.strip():
        return {"action": "STOP", "eligible": False,
                "reason": "the affected lost unit is not identified"}
    affected_key = canonical_campaign_key(affected_unit)
    if affected_key is None:
        return {"action": "STOP", "eligible": False,
                "reason": f"the affected lost unit identifier is not canonical: {affected_unit!r}"}
    if affected_key in completed:
        return {"action": "STOP", "eligible": False,
                "reason": "recovery cannot reopen a completed campaign",
                "completed_campaigns": [affected_key]}
    requested = set()
    for item in rerun_campaigns or ():
        canonical_item = canonical_campaign_key(item)
        if canonical_item is None:
            return {"action": "STOP", "eligible": False,
                    "reason": f"rerun campaign identifier is not canonical: {item!r}"}
        requested.add(canonical_item)
    if requested & completed:
        return {"action": "STOP", "eligible": False,
                "reason": "recovery cannot reopen a completed campaign",
                "completed_campaigns": sorted(requested & completed)}
    if requested and requested != {affected_key}:
        return {"action": "STOP", "eligible": False,
                "reason": "recovery may rerun only the affected lost unit",
                "unexpected_campaigns": sorted(requested - {affected_key})}
    if prior_losses_same_unit >= 1 and escalation_authorized is not True:
        return {"action": "STOP", "eligible": False,
                "reason": "a second loss on the same unit requires a coordinator-signed escalation record"}
    plan = {"action": "recover_affected_unit", "eligible": True, "automatic": False,
            "recovery_unit": "interrupted_campaign_and_audits", "affected_unit": affected_key,
            "include_audits": True, "rerun_from_campaign_start": True,
            "rerun_completed_campaigns": False, "completed_campaigns_immutable": True,
            "fresh_path": True, "same_hardware_class": True, "unchanged_seeds": True,
            "preserve_prior_stop": True}
    if prior_losses_same_unit >= 1:
        plan["escalation_used"] = True
    return plan



class ReleaseGuard:
    """Small authenticated watchdog client: live identity checks, heartbeat, release."""

    def __init__(self, base_url: str, token: str, *, opener: Callable[..., Any] | None = None,
                 timeout: float = 5.0):
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.opener = opener or urlopen
        self.timeout = timeout
        self.armed = False
        self.heartbeats = 0
        self.released = False
        self.expected_identity: dict[str, Any] | None = None
        self.health_checks = 0
        self.last_heartbeat_count = 0

    TOKEN_HEADER = "X-D3C-Release-Token"

    def bind_watchdog_identity(self, attestation: Mapping[str, Any]) -> None:
        self.expected_identity = {
            "pid": attestation.get("pid"),
            "proposer_dir": attestation.get("proposer_dir"),
            "lease_path": attestation.get("lease_path"),
        }

    def _open_json(self, request: Any, label: str) -> dict[str, Any]:
        import urllib.error
        try:
            with self.opener(request, timeout=self.timeout) as response:
                raw = response.read()
        except (OSError, urllib.error.URLError, http.client.HTTPException) as exc:
            raise StructuredDriverLoss(
                HEALTH_LOSS_TYPE,
                f"the release watchdog {label} failed: {exc}",
                evidence={"watchdog_endpoint": label, "error_type": type(exc).__name__}) from exc
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise ProductionStop(f"the release watchdog {label} returned invalid JSON: {exc}") from exc
        if not isinstance(payload, dict):
            raise ProductionStop(f"the release watchdog {label} returned a non-object body")
        return payload

    def _post(self, path: str, payload: Mapping[str, Any]) -> dict[str, Any]:
        import urllib.request
        request = urllib.request.Request(
            self.base_url + path, data=json.dumps(dict(payload)).encode("utf-8"),
            headers={"Content-Type": "application/json", self.TOKEN_HEADER: self.token})
        return self._open_json(request, path)

    def check_health(self, *, require_armed: bool, require_advance: bool = False) -> dict[str, Any]:
        """Verify the live watchdog identity (and heartbeat) before dispatch."""
        import urllib.request
        if self.expected_identity is None:
            raise ProductionStop("the release watchdog identity is not bound")
        request = urllib.request.Request(self.base_url + "/health", method="GET")
        payload = self._open_json(request, "/health")
        for key in ("pid", "proposer_dir", "lease_path"):
            if payload.get(key) != self.expected_identity.get(key):
                raise ProductionStop(
                    f"the release watchdog live health {key} differs from the TASL-7 attestation")
        if payload.get("released") is True:
            raise StructuredDriverLoss(
                HEALTH_LOSS_TYPE,
                "the release watchdog live health reports released=true at dispatch",
                evidence={"watchdog_event": "released_true", "base_url": self.base_url})
        if payload.get("status") != "ok" or payload.get("released") is not False:
            raise ProductionStop("the release watchdog live health is not ready/unreleased")
        heartbeat = payload.get("heartbeat")
        if not isinstance(heartbeat, dict) or type(heartbeat.get("armed")) is not bool or \
                type(heartbeat.get("count")) is not int or heartbeat["count"] < 0:
            raise ProductionStop("the release watchdog live health heartbeat is malformed")
        count = heartbeat["count"]
        if require_armed and heartbeat["armed"] is not True:
            raise ProductionStop("the release watchdog live health is not armed")
        if require_armed and count < 1:
            raise ProductionStop("the release watchdog live health has no heartbeat count")
        if count < self.last_heartbeat_count:
            raise ProductionStop("the release watchdog live health heartbeat count decreased")
        if require_advance and count <= self.last_heartbeat_count:
            raise ProductionStop("the release watchdog live health heartbeat count did not advance")
        if heartbeat["armed"] is True:
            silence = heartbeat.get("silence_s")
            timeout_s = heartbeat.get("timeout_s")
            if not isinstance(silence, (int, float)) or not isinstance(timeout_s, (int, float)) or \
                    silence < 0 or timeout_s <= 0 or silence >= timeout_s:
                raise ProductionStop("the release watchdog live health heartbeat is stale")
        self.last_heartbeat_count = count
        self.health_checks += 1
        return payload

    def heartbeat(self, wrapper_pid: int, driver_pid: int, *, now: datetime | None = None) -> dict[str, Any]:
        if self.released:
            raise ProductionStop("the release guard is already released")
        record = self._post("/heartbeat", {"wrapper_pid": wrapper_pid, "driver_pid": driver_pid,
                                           "observed_utc": _utc_now(now).strftime("%Y-%m-%dT%H:%M:%SZ")})
        heartbeat = record.get("heartbeat") if isinstance(record, dict) else None
        if record.get("status") != "ok" or not isinstance(heartbeat, dict) or \
                heartbeat.get("armed") is not True:
            raise ProductionStop("the release watchdog did not report armed=true")
        self.armed = True
        self.heartbeats += 1
        return record

    def release(self, reason: str) -> dict[str, Any]:
        if self.released:
            return {"released": True, "duplicate": True}
        record = self._post("/release", {"reason": reason})
        if not isinstance(record, dict) or record.get("status") != "RELEASED":
            raise ProductionStop("the release watchdog did not confirm RELEASED")
        self.released = True
        return record


class _ProductionHostProbe:
    """Production host observation with per-arm sidecar absence/presence."""

    def __call__(self, spec: R.LaunchSpec, runtime: Mapping[str, Any], deployment: Any,
                 sidecar: Any, lease: Any = None, *, arm: str,
                 sidecar_idle: bool = True) -> tuple[dict[str, Any], dict[str, Any]]:
        uuid = spec.worker["gpu_uuid"]
        gpu = subprocess.check_output([
            "nvidia-smi", "--query-gpu=uuid,name,memory.total,memory.free", "--format=csv,noheader,nounits",
        ], text=True)
        rows = [[value.strip() for value in row.split(",")] for row in gpu.strip().splitlines()]
        matches = [row for row in rows if row and row[0] == uuid]
        if len(matches) != 1 or len(matches[0]) != 4:
            raise ProductionStop("the signed worker GPU UUID is not uniquely visible")
        _uuid, model, total_text, free_text = matches[0]
        total, free = int(float(total_text)), int(float(free_text))
        if model not in set(spec.gpu_models.values()):
            raise ProductionStop(f"worker GPU model {model!r} differs from the launch pin")
        apps_raw = subprocess.check_output([
            "nvidia-smi", "--query-compute-apps=gpu_uuid,pid,used_memory", "--format=csv,noheader,nounits",
        ], text=True)
        compute_apps = []
        for line in apps_raw.strip().splitlines():
            values = [value.strip() for value in line.split(",")]
            if len(values) != 3:
                raise ProductionStop("nvidia-smi returned a malformed compute-app row")
            try:
                memory = int(float(values[2]))
            except ValueError:
                memory = values[2]
            compute_apps.append({"gpu_uuid": values[0], "pid": int(values[1]), "used_memory_mib": memory})
        own = list(runtime["own_pids"]) + [os.getpid()]
        sidecar_present = sidecar is not None
        if sidecar_present:
            own.append(sidecar.pid)
        lease_held = bool(lease is not None and getattr(lease, "fds", []))
        if not lease_held:
            raise ProductionStop("the host probe cannot verify a held GPU/CPU lease")
        now = _utc_now().strftime("%Y-%m-%dT%H:%M:%SZ")
        host = socket.gethostname()
        request = P.Request.from_mapping(runtime["placement"])
        endpoint_uuid = request.endpoint_gpu_uuid
        if sidecar is not None:
            sidecar_rows = [row for row in compute_apps if row["pid"] == sidecar.pid]
            if len(sidecar_rows) != 1:
                raise ProductionStop("the sidecar PID is not uniquely visible on the worker card")
            endpoint_uuid = sidecar_rows[0]["gpu_uuid"]
        card = {"schema": R.WORKER_CARD_SCHEMA, "host": host, "gpu_uuid": uuid,
                "memory_total_mib": total, "memory_free_mib": free, "compute_apps": compute_apps,
                "own_pids": own, "lease_held": lease_held, "timestamp": now}
        observation = {"schema": P.OBSERVED_SCHEMA, "host": host, "gpu_uuid": request.sidecar_gpu_uuid,
                       "memory_total_mib": total, "memory_free_mib": free, "compute_apps": compute_apps,
                       "own_pids": own, "sidecar_idle": bool(sidecar_idle),
                       "lease_held": lease_held, "endpoint_gpu_uuid": endpoint_uuid, "timestamp": now,
                       "endpoint_digest": deployment.digest if deployment is not None else None}
        return card, observation


def exercise_production_sidecar_faults(node: str, deployment: Any, forecast_callable=None, *,
                                       fallback_prior) -> dict[str, Any]:
    from r1.c3.d3_sidecar import D3SidecarPrior
    row = {"node": node, "features": {"budget_frac_left": 1.0}}
    records = {}
    with S.stub_sidecar(deployment, "normal") as url:
        prior = D3SidecarPrior(url, fallback_prior, name="A5", expected_digest=deployment.digest)
        forecast = (forecast_callable(prior) if forecast_callable is not None else prior.forecast(row))
        if forecast.fallback is not None or len(forecast.probs) != 12:
            raise ProductionStop("the normal stub sidecar did not return 12 pinned probabilities")
        records["normal"] = {"pass": True, "fallback": None}
    with S.stub_sidecar(deployment, "malformed") as url:
        prior = D3SidecarPrior(url, fallback_prior, name="A5", expected_digest=deployment.digest)
        forecast = (forecast_callable(prior) if forecast_callable is not None else prior.forecast(row))
        if not str(forecast.fallback).startswith("prior_unavailable"):
            raise ProductionStop("the malformed stub reply did not use the A1 fallback")
        records["malformed"] = {"pass": True, "fallback": forecast.fallback}
    with S.stub_sidecar(deployment, "digest_mismatch") as url:
        prior = D3SidecarPrior(url, fallback_prior, name="A5", expected_digest=deployment.digest)
        try:
            (forecast_callable(prior) if forecast_callable is not None else prior.forecast(row))
        except SidecarPinMismatch:
            records["digest_mismatch"] = {"pass": True, "classification": "protocol_stop"}
        else:
            raise ProductionStop("the digest-mismatch stub reply was not a protocol STOP")
    with S.stub_sidecar(deployment, "disconnect") as url:
        prior = D3SidecarPrior(url, fallback_prior, name="A5", expected_digest=deployment.digest)
        try:
            (forecast_callable(prior) if forecast_callable is not None else prior.forecast(row))
        except SidecarLost:
            records["disconnect"] = {"pass": True, "classification": "infrastructure_loss"}
        else:
            raise ProductionStop("the disconnect stub reply was not an infrastructure loss")
    return records


def _load_production_harness(runtime: Mapping[str, Any]):
    root = Path(runtime["harness_root"]).resolve()
    src = root / "src"
    if not src.is_dir():
        raise ProductionStop(f"harness src is absent at {src}")
    if str(src) not in sys.path:
        sys.path.insert(0, str(src))
    from autoresearch.trackg import campaign_v2_diff, manager_v2_diff, node_template, runner
    return root, campaign_v2_diff, manager_v2_diff, node_template, runner


def load_production_deployment(spec: R.LaunchSpec, runtime: Mapping[str, Any], *, booster_loader=None):
    from r1.c3.d3 import learned
    constants = build_constants(runtime["constants_path"], spec.pins["a2_constants"], spec.nodes)
    record_path, record_sha = runtime["arms_record_path"], spec.pins["arms_frozen_record"]
    a3 = learned.load_a3(Path(record_path), record_sha, Path(runtime["a3_artifacts"]),
                         booster_loader=booster_loader)
    if a3.digest != spec.pins["a3_model"]:
        raise ProductionStop("the frozen A3 identity differs from its launch pin")
    deployment = DS.bind_d3c_a5(
        Path(record_path), record_sha, Path(runtime["a5_artifacts"]), base=Path(runtime["a5_base"]),
        host_config=Path(runtime["a5_host_config"]), manifest_path=Path(runtime["a5_manifest_path"]))
    if deployment.digest != spec.pins["a5_model"]:
        raise ProductionStop("the frozen A5 identity differs from its launch pin")
    return deployment, a3, constants


def build_resource_limits(spec: R.LaunchSpec, node: str, runtime: Mapping[str, Any], runner_mod: Any):
    validate_cgroup_scopes(runtime, spec)
    if "PBC_D3C_SCOPE" in os.environ:
        root = Path(runtime["worker_cgroup_parent"]).parent
        bound = scope_gate.verified(os.environ["PBC_D3C_SCOPE"])
        if root != Path("/sys/fs/cgroup" + bound["cgroup"]) or root.resolve(strict=True) != root:
            raise ProductionStop("unbound worker scope")
        scope_gate.attest_tree(root, os.getpid())
    cfg = runtime["nodes"][node]
    return runner_mod.ResourceLimits(
        gpu_uuids=(spec.worker["gpu_uuid"],), cpu_list=tuple(runtime["worker_cpu_list"]),
        memory_method="external", external_limit=runtime["worker_memory_limit"],
        cgroup_parent=runtime["worker_cgroup_parent"],
        measured_run_seconds=float(cfg["measured_run_seconds"]),
    )


def production_fixture_parts(spec: R.LaunchSpec, runtime: Mapping[str, Any], node: str,
                             model_digest: str, *, tokenizers=None, constants=None):
    from r1.c3 import d3c_features as F
    from r1.c3.train import serialize
    cfg = runtime["launch_fixtures"][node]
    constants = constants or build_constants(runtime["constants_path"], spec.pins["a2_constants"], spec.nodes)
    tokenizers = tokenizers or serialize.pool_tokenizers(local_files_only=True)
    raw = _read(cfg["e1_record_path"], f"{node} E1 fixture", synthetic_fixture=True)
    if _sha_bytes(raw) != cfg["e1_record_sha256"]:
        raise ProductionStop(f"{node} E1 fixture differs from its runtime pin")
    try:
        record = json.loads(raw.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ProductionStop(f"{node} E1 fixture is not valid JSON") from exc
    sigma_node = constants.noise[node]["sigma_node"]
    online = F.build_online_t1_from_record(
        record, instance_seed=cfg["instance_seed"], node=node, spec_suite=N.NODE_SUITES[node].lower(),
        sigma_node=sigma_node, model_digest=model_digest, tokenizers=tokenizers)
    if online is None:
        raise ProductionStop(f"{node} launch fixture has no model input")
    identity = {"call_index": record["step"], "record_sha256": _sha_bytes(raw),
                "sigma_node": float(sigma_node), "model_digest": model_digest}
    return online, identity


def build_production_launch_fixture_receipt(spec: R.LaunchSpec, runtime: Mapping[str, Any], node: str,
                                            *, tokenizers=None, constants=None) -> dict[str, Any]:
    online, identity = production_fixture_parts(spec, runtime, node, spec.pins["a5_model"],
                                                tokenizers=tokenizers, constants=constants)
    return {"schema": LAUNCH_FIXTURE_SCHEMA, "pass": True, **identity,
            "features_bytes_sha256": _sha_bytes(online.features_bytes),
            "prompt_bytes_sha256": _sha_bytes(online.prompt_bytes),
            "model_input_bytes_sha256": _sha_bytes(online.model_input_bytes),
            "cache_key": online.cache_key}


def exercise_production_real_fixture(spec: R.LaunchSpec, runtime: Mapping[str, Any], node: str,
                                     deployment: Any, factory: Any) -> dict[str, Any]:
    online, identity = production_fixture_parts(spec, runtime, node, deployment.digest)
    if isinstance(getattr(factory, "a5_priors", None), dict) and node in factory.a5_priors:
        forecast = factory.timed_a5_forecast(online, factory.a5_priors[node])
    else:
        forecast = factory.timed_a5_forecast(online)
    probs = tuple(float(value) for value in forecast.probs)
    if forecast.fallback is not None or len(probs) != 12 or \
            any(not math.isfinite(value) or value < 0 for value in probs) or \
            not math.isclose(math.fsum(probs), 1.0, rel_tol=0.0, abs_tol=1e-6) or \
            forecast.digest != deployment.digest or forecast.version != deployment.version:
        raise ProductionStop("the production real sidecar fixture did not return 12 normalized pinned probabilities")
    record = {"pass": True, "forecast_digest": forecast.digest, "forecast_version": forecast.version,
              "latency_s": forecast.latency_s, **identity, "cache_key": online.cache_key,
              "features_bytes_sha256": _sha_bytes(online.features_bytes),
              "prompt_bytes_sha256": _sha_bytes(online.prompt_bytes),
              "model_input_bytes_sha256": _sha_bytes(online.model_input_bytes),
              "protected_partition_reads": 0}
    prior = getattr(factory, "a5_priors", {}).get(node) or getattr(factory, "a5_prior", None)
    if prior is not None:
        prior.forecasts = 0
        prior.fallbacks = 0
    return record


def _validate_campaign_sharing_state(campaign_state: Any) -> bool:
    """Return the persisted campaign sharing flag; malformed/missing input STOPs."""
    if not isinstance(campaign_state, dict):
        raise ProductionStop("campaign sharing state is missing or malformed")
    if "card_to_itself" not in campaign_state:
        raise ProductionStop("campaign card_to_itself sharing flag is missing")
    flag = campaign_state["card_to_itself"]
    if type(flag) is not bool:
        raise ProductionStop("campaign card_to_itself sharing flag is malformed")
    if "foreign_seen" in campaign_state and type(campaign_state["foreign_seen"]) is not bool:
        raise ProductionStop("campaign foreign_seen sharing flag is malformed")
    return flag


def _sample_list_foreign(samples: Any, label: str) -> tuple[bool, str | None]:
    """Derive foreign presence from raw co-tenancy samples; malformed input refuses."""
    if not isinstance(samples, (list, tuple)):
        return False, f"{label} foreign samples are missing or malformed"
    foreign = False
    for sample in samples:
        if not isinstance(sample, Mapping):
            return False, f"{label} foreign sample is malformed"
        count = sample.get("count")
        if type(count) is not int or count < 0:
            return False, f"{label} foreign sample count is malformed"
        memory = sample.get("memory_mib")
        if memory is not None and (type(memory) is not int or memory < 0):
            return False, f"{label} foreign sample memory is malformed"
        if count > 0:
            foreign = True
    return foreign, None


def _run_id_set(values: Any, label: str) -> tuple[set[str] | None, str | None]:
    if isinstance(values, (str, bytes)) or not isinstance(values, (list, tuple, set, frozenset)):
        return None, f"{label} are missing or malformed"
    out: set[str] = set()
    for value in values:
        if not isinstance(value, str) or not value.strip():
            return None, f"{label} contain a malformed run id"
        if value in out:
            return None, f"{label} contain a duplicated run id"
        out.add(value)
    return out, None


_MISSING_LEDGER_RUN_IDS = object()


def resolve_campaign_card_to_itself(campaign_flags: Any, key: tuple[str, str, int],
                                    co_tenancy_rows: Sequence[Mapping[str, Any]] | None = None,
                                    state: Mapping[str, Any] | None = None, *,
                                    ledger_run_ids: Any = _MISSING_LEDGER_RUN_IDS,
                                    worker_run_ids: Any = None,
                                    audit_foreign: bool = False) -> tuple[bool, str | None]:
    """Fail-closed campaign sharing export for analysis rows and STOP records.

    A missing, malformed or conflicting campaign flag never becomes an
    exclusive row: the resolver returns ``(False, reason)`` so the caller can
    STOP or record a conservative non-exclusive row with its reason.  Each
    monitor row must carry raw samples consistent with its summary flags and
    the cumulative campaign flag.  When the sealed campaign ledger is supplied,
    monitor run ids, factory worker-interval run ids and the ledger's charged
    worker run ids must be exactly equal, and ``runs_seen`` must equal the
    ledger count before exclusive use is exported.
    """
    if type(audit_foreign) is not bool:
        return False, "audit sharing flag is malformed"
    if not isinstance(campaign_flags, Mapping):
        return False, "campaign sharing flags are missing or malformed"
    if key not in campaign_flags:
        return False, "campaign card_to_itself sharing flag is missing"
    entry = campaign_flags[key]
    if not isinstance(entry, Mapping):
        return False, "campaign sharing record is malformed"
    if "card_to_itself" not in entry:
        return False, "campaign card_to_itself sharing flag is missing"
    flag = entry["card_to_itself"]
    if type(flag) is not bool:
        return False, "campaign card_to_itself sharing flag is malformed"
    entry_foreign = False
    has_entry_foreign = "foreign_seen" in entry
    if has_entry_foreign:
        entry_foreign = entry["foreign_seen"]
        if type(entry_foreign) is not bool:
            return False, "campaign foreign_seen sharing flag is malformed"
        if entry_foreign and flag:
            return False, "campaign card_to_itself conflicts with foreign_seen"
    if co_tenancy_rows is None:
        return False, "co-tenancy sharing records are missing"
    if not isinstance(co_tenancy_rows, (list, tuple)):
        return False, "co-tenancy sharing records are malformed"
    rows = list(co_tenancy_rows)
    if ledger_run_ids is _MISSING_LEDGER_RUN_IDS or ledger_run_ids is None:
        return False, "campaign ledger run ids are required"
    ledger_ids, error = _run_id_set(ledger_run_ids, "campaign ledger run ids")
    if error is not None or ledger_ids is None:
        return False, error or "campaign ledger run ids are required"
    worker_ids: set[str] | None = None
    if worker_run_ids is not None:
        worker_ids, error = _run_id_set(worker_run_ids, "co-tenancy worker interval run ids")
        if error is not None:
            return False, error
    if worker_ids is None:
        return False, "co-tenancy worker interval run ids are missing"
    if worker_ids != ledger_ids:
        return False, "co-tenancy worker interval run ids differ from the campaign ledger"
    any_shared = False
    any_exclusive = False
    any_foreign = False
    seen_runs: set[str] = set()
    for row in rows:
        if not isinstance(row, Mapping):
            return False, "co-tenancy sharing record is malformed"
        run_id = row.get("run_id")
        if not isinstance(run_id, str) or not run_id.strip():
            return False, "co-tenancy monitor run id is missing or malformed"
        if run_id in seen_runs:
            return False, "co-tenancy monitor run id is duplicated"
        seen_runs.add(run_id)
        if "card_to_itself" not in row:
            return False, "co-tenancy card_to_itself sharing flag is missing"
        row_flag = row["card_to_itself"]
        if type(row_flag) is not bool:
            return False, "co-tenancy card_to_itself sharing flag is malformed"
        if "campaign_card_to_itself" not in row:
            return False, "co-tenancy campaign_card_to_itself sharing flag is missing"
        row_campaign_flag = row["campaign_card_to_itself"]
        if type(row_campaign_flag) is not bool:
            return False, "co-tenancy campaign_card_to_itself sharing flag is malformed"
        if row_flag is not row_campaign_flag:
            return False, "co-tenancy sharing flags disagree"
        if "foreign_seen" not in row:
            return False, "co-tenancy foreign_seen sharing flag is missing"
        row_foreign = row["foreign_seen"]
        if type(row_foreign) is not bool:
            return False, "co-tenancy foreign_seen sharing flag is malformed"
        if row.get("errors"):
            return False, "co-tenancy monitor recorded errors"
        sample_foreign, error = _sample_list_foreign(row.get("foreign_samples"), "co-tenancy")
        if error is not None:
            return False, error
        if row_foreign != sample_foreign:
            return False, "co-tenancy foreign_seen conflicts with raw samples"
        peak = row.get("peak_foreign_count")
        if peak is not None:
            if type(peak) is not int or peak < 0:
                return False, "co-tenancy peak_foreign_count is malformed"
            if sample_foreign and peak == 0:
                return False, "co-tenancy peak_foreign_count conflicts with raw samples"
        peak_memory = row.get("peak_foreign_memory_mib")
        if peak_memory is not None and (type(peak_memory) is not int or peak_memory < 0):
            return False, "co-tenancy peak_foreign_memory_mib is malformed"
        if row_foreign and row_flag:
            return False, "co-tenancy card_to_itself conflicts with foreign_seen"
        if row_foreign:
            any_foreign = True
        if row_flag is False or row_foreign:
            any_shared = True
        else:
            any_exclusive = True
    if ledger_ids is not None:
        if worker_ids != ledger_ids:
            return False, "co-tenancy worker interval run ids differ from the campaign ledger"
        if seen_runs != ledger_ids:
            return False, "co-tenancy monitor run ids differ from the campaign ledger"
        if len(rows) != len(ledger_ids):
            return False, "co-tenancy monitor run count differs from the campaign ledger"
    if "runs_seen" not in entry:
        return False, "campaign runs_seen sharing count is missing"
    runs_seen = entry["runs_seen"]
    if type(runs_seen) is not int or runs_seen < 0:
        return False, "campaign runs_seen sharing count is malformed"
    if ledger_ids is not None:
        if runs_seen != len(ledger_ids):
            return False, "campaign runs_seen conflicts with the campaign ledger"
    elif flag:
        if len(rows) != runs_seen:
            return False, "campaign runs_seen conflicts with co-tenancy run records"
    else:
        if len(rows) > runs_seen:
            return False, "co-tenancy run records exceed campaign runs_seen"
    if flag and not rows:
        return False, "co-tenancy monitor records are missing"
    if any_shared and flag:
        return False, "campaign card_to_itself conflicts with run sharing records"
    if audit_foreign and flag:
        return False, "campaign card_to_itself conflicts with audit sharing records"
    if audit_foreign and not has_entry_foreign:
        return False, "campaign foreign_seen sharing flag is missing for an audit sighting"
    if any_exclusive and not flag and not any_shared and not audit_foreign:
        return False, "campaign card_to_itself conflicts with exclusive run records"
    if has_entry_foreign:
        if entry_foreign and rows and not any_foreign and not audit_foreign:
            return False, "campaign foreign_seen conflicts with run sharing records"
        if not entry_foreign and (any_foreign or audit_foreign):
            return False, "campaign foreign_seen conflicts with run sharing records"
    if isinstance(state, Mapping) and state.get("shared_resource_loss") is True and flag:
        return False, "campaign card_to_itself conflicts with shared_resource_loss"
    return flag, None


def _record_worker_run_monitor(result: Any, monitor: Any, *, run_id: str, start_s: float,
                               end_s: float, duration_s: float, node: str,
                               co_tenancy_records: list[dict[str, Any]],
                               worker_intervals: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Append a co-tenancy record only for an executed (charged) worker run.

    Refused or inert proposals return ``executed=False`` from the reviewed
    harness and are absent from ``campaign_ledger.jsonl``'s charged run ids.
    Recording them would make sharing reconciliation disagree with the ledger
    and falsely STOP a normal completed campaign.
    """
    record = monitor.record(run_id, start_s, end_s)
    if not (isinstance(getattr(result, "record", None), Mapping) and
            result.record.get("executed") is True):
        return None
    co_tenancy_records.append(record)
    worker_intervals.append({"start_s": start_s, "end_s": end_s,
                             "duration_s": duration_s, "run_id": run_id, "node": node})
    return record


def _monitor_failed_samples(monitor: Any) -> bool:
    """True when the co-tenancy monitor exhausted its retries on failed samples.

    ``_CoTenancyMonitor`` records one ``nvidia-smi co-tenancy sample failed``
    entry after its bounded three-retry loop.  Non-sample warnings (for example
    an unknown sidecar memory reading or a cgroup listing error) remain hard
    STOPs and are not reclassified as infrastructure losses.
    """
    errors = getattr(monitor, "errors", None) or []
    return any(isinstance(item, str) and
               item.startswith("nvidia-smi co-tenancy sample failed:") for item in errors)


def _raise_monitor_failure(monitor: Any, *, prefix: str = "") -> None:
    errors = list(getattr(monitor, "errors", None) or [])
    message = f"{prefix}co-tenancy monitoring failed: {errors[:3]}"
    if _monitor_failed_samples(monitor):
        raise StructuredDriverLoss(
            MONITOR_LOSS_TYPE, message,
            evidence={"errors": errors[:3],
                      "retry_count": getattr(monitor, "retry_count", None)})
    raise ProductionStop(message)


def apply_production_resource_classification(result: Any, arm: str, monitor: Any, outcome_mod: Any,
                                              state: dict[str, Any], record: dict[str, Any],
                                              campaign_state: dict[str, Any] | None = None):
    """Apply the PD-6 shared-card and A5-OOM rules to one production run.

    R4 §8.2 persists ``card_to_itself = false`` for the whole campaign once any
    run saw a foreign process; a fresh per-run monitor cannot clear it.
    """
    if getattr(monitor, "errors", None):
        _raise_monitor_failure(monitor)
    run_dir = getattr(result, "run_dir", None)
    oom = S._run_log_oom(run_dir) if run_dir is not None else False
    timed_out = bool((getattr(result, "record", {}) or {}).get("process", {}).get("timed_out"))
    raw_foreign = getattr(monitor, "foreign_seen", None)
    if type(raw_foreign) is not bool:
        raise ProductionStop("co-tenancy foreign_seen sharing flag is missing or malformed")
    sample_foreign, sample_error = _sample_list_foreign(
        getattr(monitor, "foreign_samples", None), "co-tenancy monitor")
    if sample_error is not None:
        raise ProductionStop(sample_error)
    # Derive sharing from the raw samples as well as the summary flag: a clean
    # summary flag cannot turn a shared-card timeout/OOM into a proposal failure.
    foreign = raw_foreign or sample_foreign
    if raw_foreign != sample_foreign:
        record["co_tenancy_flag_conflict"] = True
    prior_card = _validate_campaign_sharing_state(campaign_state)
    card_to_itself = prior_card and not foreign
    campaign_state["card_to_itself"] = card_to_itself
    if foreign:
        campaign_state["foreign_seen"] = True
    campaign_state["runs_seen"] = int(campaign_state.get("runs_seen", 0)) + 1
    if isinstance(getattr(result, "record", None), dict):
        result.record["card_to_itself"] = card_to_itself
        result.record["campaign_card_to_itself"] = card_to_itself
    record["card_to_itself"] = card_to_itself
    record["campaign_card_to_itself"] = card_to_itself
    classification = classify_resource_loss(arm, oom=oom, timed_out=timed_out,
                                            foreign_present=foreign, card_to_itself=card_to_itself)
    if classification is None:
        return None
    original = getattr(result, "outcome", None)
    entry = {**classification, "run_id": record.get("run_id"),
             "omitted_foreign_pids": True}
    state.setdefault("resource_classifications", []).append(entry)
    record["production_classification"] = entry
    if classification["classification"] == "infrastructure_loss":
        replacement = outcome_mod.RunOutcome.infrastructure_failure(
            "shared_card_resource_loss", original_reason=getattr(original, "reason", ""),
            timeout=timed_out, oom=oom)
        result.outcome = replacement
        result.record["outcome"] = replacement.to_dict()
        result.record["card_to_itself"] = False
        record["card_to_itself"] = False
        record["shared_resource_reclassification"] = replacement.to_dict()
        state["shared_resource_loss"] = True
        return classification
    if original is not None and getattr(original, "kind", None) == "infrastructure_failure":
        replacement = outcome_mod.RunOutcome.divergent(
            classification["reason"], original_reason=getattr(original, "reason", ""),
            timeout=timed_out, oom=oom)
        result.outcome = replacement
        result.record["outcome"] = replacement.to_dict()
    result.record["production_classification"] = entry
    return classification


class ProductionHarnessCampaign:
    """Production C1-C3 campaign adapter with per-node data/env and explicit retry policy."""

    def __init__(self, *, harness: Any, launch: R.LaunchSpec, node_spec: Any, node_dir: Path,
                 manager: Any, limits: Any, controllers: Mapping[str, Any], keep_rules: Mapping[str, Any],
                 unisolated_reason: str, interpreter: str, runner_factory: Any = None,
                 max_infra_reruns: int = 0, data_manifest_sha256: str | None = None,
                 stop_on_record: Callable[[Mapping[str, Any]], bool] | None = None,
                 isolation_guard: Any | None = None):
        self.harness, self.launch, self.node_spec, self.node_dir = harness, launch, node_spec, Path(node_dir)
        self.manager, self.limits = manager, limits
        self.controllers, self.keep_rules = controllers, keep_rules
        self.unisolated_reason, self.interpreter, self.runner_factory = unisolated_reason, interpreter, runner_factory
        self.max_infra_reruns, self.data_manifest_sha256 = int(max_infra_reruns), data_manifest_sha256
        self.stop_on_record = stop_on_record
        self.isolation_guard = isolation_guard

    def campaign(self, arm: str, node: str, instance_seed: int) -> Callable[..., Any]:
        if arm not in self.launch.arms or node not in self.launch.nodes:
            raise ProductionStop("campaign is outside the production roster")
        raw = getattr(self.node_spec, "raw_sha256", None)
        if raw is not None and raw != self.launch.node_spec_sha256[node]:
            raise ProductionStop(f"node spec {node} sha256 differs from the launch pin")

        def run(*, runs_root: Path, record_gate: Callable[[Mapping[str, Any]], None]) -> Any:
            if self.isolation_guard is not None:
                # Isolation guard in front of the actual search consumer: node tree read and
                # current campaign runs-root write only; prior campaign/audit roots are refused.
                self.isolation_guard.check_read(self.node_dir)
                self.isolation_guard.check_write(runs_root)
            controller = None if arm == "A0" else self.controllers.get(arm)
            keep_rule = None if arm == "A0" else self.keep_rules.get(arm)
            if self.stop_on_record is not None:
                original_gate = record_gate
                def checked_gate(record: Mapping[str, Any]) -> None:
                    original_gate(record)
                    if self.stop_on_record(record):
                        raise R.RunnerStop("D.3c production stop condition observed after the charged run record")
                record_gate = checked_gate
            kwargs: dict[str, Any] = {
                "enable_v2_diff": True, "controller": controller, "keep_rule": keep_rule,
                "verify_seeds": None, "worker_run_cap": self.launch.W,
                "llm_call_cap": self.launch.llm_call_cap, "execute_duplicates": arm == "A0",
                "record_gate": record_gate, "unisolated_reason": self.unisolated_reason,
                "interpreter": self.interpreter, "train_seed": instance_seed, "split_seed": instance_seed,
                "max_infra_reruns": self.max_infra_reruns,
            }
            if self.data_manifest_sha256 is not None:
                kwargs["data_manifest_sha256"] = self.data_manifest_sha256
            if arm != "A0":
                kwargs["verify_seed_provider"] = self.launch.verify_seeds
            if self.runner_factory is not None:
                kwargs["runner_factory"] = self.runner_factory
            return self.harness.run_v2_diff_campaign(
                self.node_spec, self.node_dir, runs_root, self.manager, self.limits,
                self.launch.llm_call_cap, **kwargs)

        return run


def build_production_campaign_factory(spec: R.LaunchSpec, runtime: Mapping[str, Any], out_root: Path, *,
                                      sidecar_url: str, sidecar_state: dict[str, int | None],
                                      booster_loader=None, deployment=None,
                                      dispatch_gate: Any = None,
                                      isolation_guard_factory: Any | None = None):
    from r1.c3 import d3c_sidecar
    from r1.c3.d3 import adapter
    from r1.c3.train import serialize
    from autoresearch.trackg import isolation, outcome as outcome_mod
    from autoresearch.trackg.diff_support import code_state_hashes

    validate_production_runtime_files(spec, runtime)
    validate_node_roots(spec, runtime)
    root, campaign_mod, manager_mod, node_mod, runner_mod = _load_production_harness(runtime)
    if subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip() != spec.harness_commit:
        raise ProductionStop("the harness checkout differs from the signed harness commit")
    if deployment is None:
        deployment, a3, constants = load_production_deployment(spec, runtime, booster_loader=booster_loader)
    else:
        _, a3, constants = load_production_deployment(spec, runtime, booster_loader=booster_loader)
    tokenizers = serialize.pool_tokenizers(local_files_only=True)
    node_specs: dict[str, Any] = {}
    frozen_pins: dict[str, dict[str, str]] = {}
    for node in spec.nodes:
        cfg = runtime["nodes"][node]
        payload = json.loads(_read(cfg["node_spec_path"], f"{node} node spec").decode("utf-8"))
        node_spec = node_mod.TrackGNodeSpec.from_mapping(payload)
        if node_spec.raw_sha256 != spec.node_spec_sha256[node]:
            raise ProductionStop(f"{node} node spec differs from its launch pin")
        node_specs[node] = node_spec
        frozen_pins[node] = isolation.frozen_file_hashes(Path(cfg["node_dir"]), node_spec.frozen_paths)
    chat = NoReadTimeoutChat(runtime["proposer"]["base_url"])
    t0 = time.monotonic()
    forecast_intervals: list[dict[str, float]] = []
    worker_intervals: list[dict[str, float]] = []
    proposer_intervals: list[dict[str, float]] = []
    co_tenancy_records: list[dict[str, Any]] = []
    state = {"shared_resource_loss": False, "infrastructure_failure": False,
             "sidecar_peak_memory_mib": 0, "sidecar_residence": [], "resource_classifications": [],
             "forecast_active": False}
    campaign_flags: dict[tuple[str, str, int], dict[str, Any]] = {}
    cgroup_parent = Path(runtime["worker_cgroup_parent"])
    managers: dict[tuple[str, int], Any] = {}

    def manager_for(node: str, seed: int):
        key = (node, seed)
        if key not in managers:
            def timed_chat(payload, _seed=seed):
                # Single dispatch choke point immediately before the manager
                # LLM call (outside the timed proposer interval).
                if dispatch_gate is not None:
                    dispatch_gate.wait_ready()
                start = time.monotonic()
                try:
                    return chat(payload)
                finally:
                    end = time.monotonic()
                    proposer_intervals.append({"start_s": start - t0, "end_s": end - t0,
                                               "duration_s": end - start, "node": node, "seed": _seed})
            managers[key] = manager_mod.V2DiffManager(
                timed_chat, runtime["proposer"]["model"], seed=seed,
                max_tokens=int(runtime["proposer"]["max_tokens"]),
                temperature=float(runtime["proposer"]["temperature"]), include_history=True,
                extra_payload={"cache_prompt": False})
        return managers[key]

    def timed_a5_forecast(online, _p=None):
        active_prior = _p if _p is not None else a5_prior_holder[0]
        stop = threading.Event()
        peak = [0]
        errors: list[str] = []
        state["forecast_active"] = True
        if isinstance(sidecar_state, dict):
            sidecar_state["forecast_active"] = True
        def sample_memory():
            while not stop.is_set():
                try:
                    peak[0] = max(peak[0], S._sample_sidecar_memory(
                        runtime, spec.worker["gpu_uuid"], sidecar_state.get("pid")))
                except BaseException as exc:
                    errors.append(f"{type(exc).__name__}: {exc}")
                    return
                stop.wait(0.05)
        sampler = threading.Thread(target=sample_memory, daemon=True)
        sampler.start()
        try:
            forecast = S._timed_forecast(lambda: d3c_sidecar.forecast_online(deployment, active_prior, online),
                                         forecast_intervals, t0)
        finally:
            state["forecast_active"] = False
            if isinstance(sidecar_state, dict):
                sidecar_state["forecast_active"] = False
            stop.set()
            sampler.join()
        if errors:
            raise ProductionStop(f"sidecar memory sampling failed: {errors[:3]}")
        state["sidecar_peak_memory_mib"] = max(state["sidecar_peak_memory_mib"], peak[0])
        return forecast

    from r1.c3.d3 import adapter as _adapter
    a5_priors = {node: d3c_sidecar.make_prior(
        deployment, sidecar_url, _adapter.build_prior("A1", node, constants)) for node in spec.nodes}
    a5_prior_holder = [a5_priors[spec.nodes[0]]]

    def make_runner_factory(node: str, arm: str, campaign_state: dict[str, Any]):
        cfg = runtime["nodes"][node]
        expected_pin = frozen_pins[node]
        start_code = cfg["start_code_sha256"]
        class TimedRunner(runner_mod.WorkingCopyRunner):
            def __init__(self, *args, **kwargs):
                provided = kwargs.get("frozen_pin")
                if provided != expected_pin:
                    raise ProductionStop("the harness frozen-code pin differs from the reviewed node-kit manifest")
                super().__init__(*args, **kwargs)
                if Path(self.node_root).resolve() == Path(cfg["node_dir"]).resolve():
                    current, _ = S._node_code_manifest(self.node_root)
                    if current != start_code:
                        raise ProductionStop("the initial node-kit code changed after factory validation")

            def build_environment(self, run_dir, limits, train_seed, split_seed):
                env, applied = super().build_environment(run_dir, limits, train_seed, split_seed)
                if node == BREAKOUT_NODE:
                    env["XLA_PYTHON_CLIENT_PREALLOCATE"] = "false"
                    applied["XLA_PYTHON_CLIENT_PREALLOCATE"] = "false"
                return env, applied

            def run(self, run_id, limits, **kwargs):
                ignored = set(cgroup_parent.iterdir()) if cgroup_parent.is_dir() else set()
                monitor = S._CoTenancyMonitor(runtime, spec.worker["gpu_uuid"],
                                              sidecar_pid=sidecar_state.get("pid"),
                                              ignored_cgroups=ignored)
                evaluated = kwargs.get("evaluated")
                register = bool(kwargs.get("register_evaluated", True))
                kwargs["register_evaluated"] = False
                monitor.start()
                start = time.monotonic()
                result = None
                record = None
                try:
                    # Single dispatch choke point immediately before the base
                    # worker (or verification) runner launches.
                    if dispatch_gate is not None:
                        dispatch_gate.wait_ready()
                    start = time.monotonic()
                    result = super().run(run_id, limits, **kwargs)
                finally:
                    end = time.monotonic()
                    monitor.stop()
                    state["sidecar_peak_memory_mib"] = max(
                        state["sidecar_peak_memory_mib"], monitor.sidecar_peak_memory_mib)
                    record = _record_worker_run_monitor(
                        result, monitor, run_id=run_id, start_s=start - t0,
                        end_s=end - t0, duration_s=end - start, node=node,
                        co_tenancy_records=co_tenancy_records,
                        worker_intervals=worker_intervals)
                if record is None:
                    # A refused/inert proposal reaches the runner with executed=False
                    # and no charged worker run; it is outside the campaign ledger and
                    # the co-tenancy sharing timeline, but monitor errors still STOP.
                    if getattr(monitor, "errors", None):
                        _raise_monitor_failure(monitor)
                    return result
                apply_production_resource_classification(
                    result, arm, monitor, outcome_mod, state, record, campaign_state=campaign_state)
                if result.outcome is not None and result.outcome.kind == outcome_mod.INFRASTRUCTURE_FAILURE:
                    state["infrastructure_failure"] = True
                if register and evaluated is not None and result.record.get("executed") and \
                        result.outcome is not None and result.outcome.kind != outcome_mod.INFRASTRUCTURE_FAILURE:
                    diff = result.record.get("diff") or {}
                    evaluated.register(
                        run_id, code_state_sha256=result.record["code_state_sha256"],
                        normalised_diff_sha256=diff.get("normalised_diff_sha256"),
                        incumbent_code_state_sha256=result.record.get("incumbent_code_state_sha256"))
                return result
        return TimedRunner

    builders = {}
    isolation_guards: dict[tuple[str, str, int], Any] = {}

    def build_unit(arm: str, node: str, seed: int):
        cfg = runtime["nodes"][node]
        campaign_state = {"card_to_itself": True, "foreign_seen": False, "runs_seen": 0}
        unit_guard = None
        if isolation_guard_factory is not None:
            unit_guard = isolation_guard_factory(
                admission_unit_id=R.instance_id(spec, node, seed),
                campaign_id=R.campaign_id(spec, arm, node, seed),
                attempt_id=str(spec.attempt), arm=arm, node=node, seed=seed)
            isolation_guards[(arm, node, seed)] = unit_guard
        campaign_flags[(arm, node, seed)] = campaign_state
        node_spec = node_specs[node]
        limits = build_resource_limits(spec, node, runtime, runner_mod)
        manager = manager_for(node, seed)
        instance = R.instance_id(spec, node, seed)
        if arm == "A0":
            controllers, keep_rules = {}, {}
        else:
            if arm == "A5":
                prior = a5_priors[node]
                forecast = lambda online, _prior=prior: timed_a5_forecast(online, _prior)
            elif arm == "A3":
                prior = a3
                forecast = None
            elif arm == "A2":
                prior = _adapter.build_prior("A2", node, constants)
                forecast = None
            else:
                raise ProductionStop(f"arm {arm!r} is not implemented for production")
            ledger_path = out_root / arm / node / instance / "runs" / "campaign_ledger.jsonl"
            controller = CC.D3CController(
                prior, arm=arm, node=node, campaign_id=f"g5.history:{node}__s{seed}",
                spec_suite=N.NODE_SUITES[node].lower(), metric_direction=spec.metric_directions[node],
                sigma_node=constants.noise[node]["sigma_node"],
                model_digest=deployment.digest if arm == "A5" else prior.digest,
                tokenizers=tokenizers, ledger_path=ledger_path, forecast_callable=forecast,
                isolation_guard=unit_guard)
            controllers, keep_rules = {arm: controller}, {arm: controller}
        adapter_campaign = ProductionHarnessCampaign(
            harness=campaign_mod, launch=spec, node_spec=node_spec, node_dir=Path(cfg["node_dir"]),
            manager=manager, limits=limits, controllers=controllers, keep_rules=keep_rules,
            unisolated_reason=runtime["unisolated_reason"], interpreter=cfg["interpreter"],
            runner_factory=make_runner_factory(node, arm, campaign_state),
            max_infra_reruns=runtime["worker_retry_policy"]["max_infra_reruns"],
            data_manifest_sha256=cfg["dataset_manifest_sha256"],
            stop_on_record=lambda _record: bool(state["shared_resource_loss"] or state["infrastructure_failure"]),
            isolation_guard=unit_guard)
        return adapter_campaign.campaign(arm, node, seed)

    def factory(arm, node, seed):
        key = (arm, node, seed)
        if key not in builders:
            builders[key] = build_unit(arm, node, seed)
        return builders[key]

    factory.a5_prior = a5_prior_holder[0]
    factory.a5_priors = a5_priors
    factory.deployment = deployment
    factory.constants = constants
    factory.code_state_hasher = lambda node, tree: code_state_hashes(
        Path(tree), node_specs[node].to_base_node_spec())[0]
    factory.forecast_intervals = forecast_intervals
    factory.worker_intervals = worker_intervals
    factory.proposer_intervals = proposer_intervals
    factory.co_tenancy_records = co_tenancy_records
    factory.shared_resource_loss_state = state
    factory.campaign_flags = campaign_flags
    factory.timed_a5_forecast = timed_a5_forecast
    factory.isolation_guards = isolation_guards
    return factory


def run_production_audit(spec: R.LaunchSpec, runtime: Mapping[str, Any], campaign_dir: Path,
                         audit_dir: Path, *, node: str, seed: int, runner: A.Runner,
                         code_state_hasher: Callable[[str, Path], str],
                         isolation_guard: Any | None = None) -> dict[str, Any]:
    if isolation_guard is not None:
        # Isolation guard in front of the actual cache/audit consumer.
        isolation_guard.check_read(campaign_dir)
        isolation_guard.check_write(audit_dir)
    placement = runtime["audit_placement"]
    if placement["host"] != spec.worker["host"] or placement["gpu_uuid"] != spec.worker["gpu_uuid"] or \
            placement["serial"] is not True or placement["proposer_audits"] is not False:
        raise ProductionStop("audit placement differs from the signed serial TASL-2 worker-card placement")
    expected_gpu = spec.gpu_models[node]
    if placement["gpu_model"] != expected_gpu:
        raise ProductionStop("audit_placement gpu_model differs from the campaign node GPU model")
    try:
        row = A.audit_campaign(campaign_dir, audit_dir, runner=runner, code_state_hasher=code_state_hasher,
                               expected_gpu_model=expected_gpu, cache=None,
                               isolation_guard=isolation_guard)
    except (A.AuditStop, A.D3CAuditError) as exc:
        raise ProductionStop(f"C6 audit STOP: {exc}") from exc
    if row["audit_seeds"] != [N.audit_seed(seed, k) for k in range(N.AUDIT_K)]:
        raise ProductionStop("C6 audit row seeds differ from the production namespace")
    return row


def _gate_a_hasher(_node: str, tree: Path) -> str:
    return (Path(tree) / "state.txt").read_text(encoding="utf-8").strip()


def _gate_a_tree(root: Path, marker: str = "start") -> Path:
    (root / "model").mkdir(parents=True, exist_ok=True)
    (root / "train.py").write_text(f"print({marker!r})\n", encoding="utf-8")
    (root / "model" / "net.py").write_text("class Net: pass\n", encoding="utf-8")
    (root / "state.txt").write_text(marker, encoding="utf-8")
    return root


def _gate_a_campaign(node_dir: Path, node: str, seed: int, start_state: str, final_state: str):
    states = [_sha_bytes(f"{node}-state-{index}".encode()) for index in range(18)] + [final_state]
    if start_state == final_state:
        states = [start_state] * 19

    def run(*, runs_root: Path, record_gate):
        runs_root.mkdir(parents=True, exist_ok=True)
        all_states = [start_state] + states
        for index, state in enumerate(all_states):
            run_id = "s000_baseline" if index == 0 else f"s{index:03d}"
            code = runs_root / run_id / "code"
            shutil.copytree(node_dir, code)
            work = runs_root / run_id / "work"
            shutil.copytree(code, work)
            (code / "state.txt").write_text(state, encoding="utf-8")
            (runs_root / run_id / "state.txt").write_text(state, encoding="utf-8")
            record_gate({"run_id": run_id, "executed": True, "code_state_sha256": state,
                         "code_state_raw_sha256": state, "elapsed_seconds_info_only": 0.1,
                         "seeds": {"train": seed, "split": seed},
                         "outcome": {"kind": "ok", "value": 0.5}})
        summary = {"schema": O.SUMMARY_SCHEMA, "worker_run_cap": 20, "worker_runs": 20,
                   "worker_runs_remaining": 0, "llm_call_cap": 80, "llm_calls": 19,
                   "llm_calls_remaining": 61, "proposal_cap": 80, "proposals": 19,
                   "ended_on": "worker_runs", "incumbent": "/synthetic/final", "best": 0.6}
        entries = [{"schema": O.LEDGER_SCHEMA, "step": 0, "decision": "baseline",
                    "final_outcome": {"kind": "ok"},
                    "runs": [{"run_id": "s000_baseline", "executed": True, "code_state_sha256": start_state}]}]
        for index, state in enumerate(states, start=1):
            entries.append({"schema": O.LEDGER_SCHEMA, "step": index, "decision": "kept",
                            "final_outcome": {"kind": "ok"},
                            "runs": [{"run_id": f"s{index:03d}", "executed": True,
                                      "code_state_sha256": state}]})
        entries.append({"schema": O.LEDGER_SCHEMA, "step": 19, "decision": "campaign_summary",
                        "summary": summary})
        (runs_root / "campaign_ledger.jsonl").write_text(
            "".join(json.dumps(entry, sort_keys=True) + "\n" for entry in entries), encoding="utf-8")
        (runs_root / "campaign_summary.json").write_text(json.dumps(summary), encoding="utf-8")

    return run


def _gate_a_admission(spec: R.LaunchSpec) -> dict[str, Any]:
    card = {"schema": R.WORKER_CARD_SCHEMA, "host": spec.worker["host"], "gpu_uuid": spec.worker["gpu_uuid"],
            "memory_total_mib": 24564, "memory_free_mib": 24000,
            "compute_apps": [{"gpu_uuid": spec.worker["gpu_uuid"], "pid": 10, "used_memory_mib": 500}],
            "own_pids": [10], "lease_held": True, "timestamp": _utc_now().strftime("%Y-%m-%dT%H:%M:%SZ")}
    return R.admit_worker_card(R.WorkerCard.from_mapping(card), 3000)


def default_gate_a_audit_runner(calls: list[dict[str, Any]] | None = None):
    def runner(node: str, tree: Path, seeds: Sequence[int]) -> list[A.Run]:
        if calls is not None:
            calls.append({"node": node, "tree": str(tree), "seeds": list(seeds)})
        rows = []
        for seed in seeds:
            state = (Path(tree) / "state.txt").read_text(encoding="utf-8").strip()
            value = 0.5 + (int(_sha_bytes(state.encode())[:8], 16) % 1000) / 10000.0 + int(seed) * 1e-9
            rows.append(A.Run(seed=int(seed), metric=value,
                              run_sha256=_sha_bytes(f"{tree}:{seed}:{state}".encode()),
                              seconds=0.25))
        return rows
    return runner


def run_gate_a_stub_rehearsal(out_root: str | Path, *, spec: R.LaunchSpec, runtime: Mapping[str, Any],
                             node_seeds: Mapping[str, int] | None = None,
                             audit_runner_factory: Callable[[], A.Runner] | None = None) -> dict[str, Any]:
    """Gate-A stub rehearsal: all three nodes x four arms, through C6 audits."""
    roster = assert_production_roster(spec)
    out = Path(out_root)
    if out.exists() or out.is_symlink():
        raise ProductionStop("the Gate-A rehearsal output root exists")
    out.mkdir(parents=True, exist_ok=False)
    seeds = {node: (node_seeds[node] if node_seeds else spec.instance_seeds[node][0]) for node in spec.nodes}
    for node, seed in seeds.items():
        if seed not in spec.instance_seeds[node]:
            raise ProductionStop(f"Gate-A seed {seed} is outside the {node} production block")
    nodes_root = out / "nodes"
    campaigns = out / "campaigns"
    audits_root = out / "audits"
    calls: list[dict[str, Any]] = []
    audit_rows: dict[str, dict[str, Any]] = {}
    audit_call_counts: dict[str, int] = {}
    campaigns_done: list[str] = []
    admission = _gate_a_admission(spec)
    nodes_root.mkdir()
    tree_map = {}
    for node, seed in seeds.items():
        root = _gate_a_tree(nodes_root / node, f"{node}-start")
        tree_map[node] = root
    for node in spec.nodes:
        seed = seeds[node]
        start_state = hashlib.sha256(f"{node}-start".encode()).hexdigest()
        for arm in spec.arms:
            final_state = start_state if arm == "A0" else hashlib.sha256(f"{node}-{arm}-final".encode()).hexdigest()
            target = campaigns / arm / node / R.instance_id(spec, node, seed)
            runner = (audit_runner_factory() if audit_runner_factory else default_gate_a_audit_runner(calls))
            before = len(calls)
            A_row_dir = audits_root / arm / node / R.instance_id(spec, node, seed)
            R.run_campaign(spec, arm, node, seed, target,
                           campaign=_gate_a_campaign(tree_map[node], node, seed, start_state, final_state),
                           worker_admission=admission, prechecked=True, code_state_hasher=_gate_a_hasher)
            row = run_production_audit(spec, runtime, target, A_row_dir, node=node, seed=seed,
                                       runner=runner, code_state_hasher=_gate_a_hasher)
            audit_rows[f"{arm}/{node}/{R.instance_id(spec, node, seed)}"] = row
            audit_call_counts[f"{arm}/{node}"] = sum(len(entry["seeds"]) for entry in calls[before:])
            campaigns_done.append(R.campaign_id(spec, arm, node, seed))
    # shared start identity per root and C6 reuse/distinct cases
    starts: dict[tuple[str, int], set[str]] = {}
    for path in campaigns.glob("*/*/*/campaign.json"):
        campaign = json.loads(path.read_text(encoding="utf-8"))
        starts.setdefault((campaign["node"], campaign["instance_seed"]), set()).add(campaign["start_config_hash"])
    if any(len(values) != 1 for values in starts.values()):
        raise ProductionStop("Gate-A arms on one root do not share the start identity")
    if len(campaigns_done) != 12:
        raise ProductionStop(f"Gate-A stub rehearsal expected 12 campaigns, got {len(campaigns_done)}")
    reuse_failures = []
    for (arm, node, _seed) in [(arm, node, seeds[node]) for node in spec.nodes for arm in spec.arms]:
        key = f"{arm}/{node}/{node}__s{seeds[node]}"
        cdir = audits_root / arm / node / f"{node}__s{seeds[node]}"
        meta = cdir / "meta.json"
        if arm == "A0" and not meta.is_file():
            reuse_failures.append(key)
        if arm != "A0" and meta.is_file():
            reuse_failures.append(key)
    if reuse_failures:
        raise ProductionStop(f"Gate-A audit reuse/start-equal-final mismatch: {reuse_failures}")
    if any(audit_call_counts.get(f"{arm}/{node}") != (10 if arm == "A0" else 20)
           for node in spec.nodes for arm in spec.arms):
        raise ProductionStop("Gate-A C6 audit did not run 10 runs for reused start=final or 20 otherwise")
    boundary = {}
    for node in spec.nodes:
        seed = seeds[node]
        pairs = {call: spec.verify_seeds(seed, call) for call in (20, 21, 79, 80)}
        for call, pair in pairs.items():
            if pair != [N.verify_seed(seed, call, 0), N.verify_seed(seed, call, 1)]:
                raise ProductionStop(f"Gate-A per-call verify seed mismatch at call {call}")
        if len({tuple(pair) for pair in pairs.values()}) != 4:
            raise ProductionStop("Gate-A boundary calls reused a verify pair")
        boundary[node] = {str(call): pair for call, pair in pairs.items()}
    if spec.W != 20 or spec.llm_call_cap != 80:
        raise ProductionStop("Gate-A stub rehearsal requires W=20 and the 80-call cap")
    report = {"schema": "r1_d3c_gate_a_stub/v1", "verdict": "PASS", "stage": STAGE,
              "roster": roster, "campaigns": campaigns_done,
              "audits": audit_rows, "audit_call_counts": audit_call_counts,
              "boundary_calls": boundary, "shared_start_identity": True,
              "wrapper": {"W": spec.W, "llm_call_cap": spec.llm_call_cap}}
    T.write_json_once(out / "gate-a-stub-rehearsal.json", report)
    T.seal(out)
    return report


def _validate_live_runtime_production(runtime: Mapping[str, Any], spec: R.LaunchSpec, *,
                                      signed_utc: str, opener: Callable[..., Any] | None = None,
                                      now: datetime | None = None) -> dict[str, Any]:
    if sys.platform == "darwin":
        raise ProductionStop("the live production driver refuses macOS; run it on the signed TASL host")
    validate_cgroup_scopes(runtime, spec)
    root = Path(runtime["driver_cgroup_scope"]).parent
    try:
        members = scope_gate.delegate(root, S._memory_limit_bytes(runtime["worker_memory_limit"]),
                                      spec.worker["gpu_uuid"])
    except (OSError, RuntimeError, KeyError, ValueError) as exc:
        raise ProductionStop("cannot establish delegated run subtree") from exc
    cgroup = validate_cgroup_scopes(runtime, spec, live=True)
    cgroup["initial_members"] = members
    if Path(runtime["driver_interpreter"]) != Path(DRIVER_INTERPRETER):
        raise ProductionStop("live driver_interpreter differs from the launch-08 trackp-gpu interpreter")
    if Path(sys.executable).resolve() != Path(runtime["driver_interpreter"]).resolve():
        raise ProductionStop("the running driver interpreter differs from the bound driver_interpreter")
    try:
        affinity = sorted(os.sched_getaffinity(0))
        gpu_rows = subprocess.check_output([
            "nvidia-smi", "--query-gpu=uuid,name,driver_version", "--format=csv,noheader,nounits",
        ], text=True).strip().splitlines()
    except (OSError, AttributeError, subprocess.CalledProcessError) as exc:
        raise ProductionStop(f"cannot attest the worker cgroup/CPU/GPU runtime: {exc}") from exc
    requested = set(runtime["worker_cpu_list"])
    if not requested <= set(affinity):
        raise ProductionStop(f"worker CPU list {sorted(requested)} is outside the process affinity")
    matches = []
    for row in gpu_rows:
        values = [value.strip() for value in row.split(",")]
        if len(values) == 3 and values[0] == spec.worker["gpu_uuid"]:
            matches.append(values)
    if len(matches) != 1:
        raise ProductionStop("the signed worker GPU UUID is not uniquely visible")
    gpu_uuid, gpu_model, driver = matches[0]
    if any(model != gpu_model for model in spec.gpu_models.values()):
        raise ProductionStop(f"worker GPU model {gpu_model!r} differs from a launch node GPU pin")
    relatives = S._relative_pids(os.getpid())
    for pid in runtime["own_pids"]:
        try:
            owner = Path(f"/proc/{pid}").stat().st_uid
        except OSError as exc:
            raise ProductionStop(f"own PID {pid} is not live") from exc
        if owner != os.geteuid():
            raise ProductionStop(f"own PID {pid} belongs to another user")
        if pid not in relatives:
            raise ProductionStop(f"own PID {pid} is not the driver, its ancestor, or its descendant")
    probe = validate_live_proposer(runtime, spec, _validate_proposer_identity(runtime),
                                   validate_renewal_chain(runtime, spec, _validate_proposer_identity(runtime),
                                                          now=_utc_now(now), not_before=signed_utc),
                                   opener=opener)
    return {"cgroup": cgroup, "process_affinity": affinity, "worker_cpu_list": sorted(requested),
            "gpu_uuid": gpu_uuid, "gpu_model": gpu_model, "gpu_driver": driver, "proposer": probe}


class _MonitoredAuditRunner:
    """Wrap one audit WorkingCopyRunner with the worker-card co-tenancy monitor.

    A shared-card audit timeout/OOM is an infrastructure loss (the interrupted
    campaign plus its audits is rerun from its start), never an evidence STOP.
    Start and end card observations are recorded together with the raw sample
    list and the monitor's bounded-retry errors.
    """

    def __init__(self, base_runner: Any, *, spec: R.LaunchSpec, runtime: Mapping[str, Any],
                 node: str, arm: str, seed: int, audit_dir: Path,
                 audit_records: list[dict[str, Any]] | None, state: dict[str, Any] | None,
                 monitor_factory: Callable[..., Any] | None = None,
                 campaign_state: dict[str, Any] | None = None,
                 dispatch_gate: Any = None):
        self.base_runner = base_runner
        self.spec, self.runtime = spec, runtime
        self.node, self.arm, self.seed = node, arm, seed
        self.audit_dir = Path(audit_dir)
        self.audit_records = audit_records
        self.state = state
        self.monitor_factory = monitor_factory or S._CoTenancyMonitor
        if not isinstance(campaign_state, dict):
            raise ProductionStop("C6 audit campaign sharing state is required")
        self.campaign_state = campaign_state
        self.dispatch_gate = dispatch_gate

    def _new_monitor(self):
        parent = Path(self.runtime["worker_cgroup_parent"])
        ignored = set(parent.iterdir()) if parent.is_dir() else set()
        return self.monitor_factory(self.runtime, self.spec.worker["gpu_uuid"],
                                    sidecar_pid=None, ignored_cgroups=ignored)

    @staticmethod
    def _foreign_count_at(monitor: Any, sample_index: int) -> int:
        if sample_index <= 0:
            return 0
        for row in getattr(monitor, "foreign_samples", []) or []:
            if isinstance(row, Mapping) and row.get("sample") == sample_index:
                count = row.get("count")
                return int(count) if type(count) is int and count >= 0 else 0
        return 0

    def run(self, run_id: str, limits: Any, **kwargs: Any):
        monitor = self._new_monitor()
        monitor.sample()  # start observation (sample 1)
        monitor.start()
        try:
            # Single dispatch choke point immediately before this audit seed's
            # base runner launch (after the monitor/setup blocking work).
            if self.dispatch_gate is not None:
                self.dispatch_gate.wait_ready()
        except BaseException:
            monitor.stop()
            raise
        started = time.monotonic()
        result = None
        error: BaseException | None = None
        try:
            result = self.base_runner.run(run_id, limits, **kwargs)
        except BaseException as exc:
            error = exc
        finally:
            elapsed = time.monotonic() - started
            monitor.stop()
            if not getattr(monitor, "errors", None):
                monitor.sample()  # end observation (last sample)
            record = monitor.record(run_id, 0.0, elapsed)
            audit_seed = kwargs.get("train_seed")
            record.update({
                "phase": "audit", "node": self.node, "arm": self.arm,
                "instance_seed": self.seed,
                "audit_seed": audit_seed if type(audit_seed) is int else None,
                "audit_dir": str(self.audit_dir),
                "start_observation": {
                    "sample": 1 if getattr(monitor, "samples", 0) else 0,
                    "foreign_count": self._foreign_count_at(monitor, 1)},
                "end_observation": {
                    "sample": int(getattr(monitor, "samples", 0) or 0),
                    "foreign_count": self._foreign_count_at(
                        monitor, int(getattr(monitor, "samples", 0) or 0))},
            })
            if isinstance(self.audit_records, list):
                self.audit_records.append(dict(record))
        if getattr(monitor, "errors", None):
            try:
                _raise_monitor_failure(monitor, prefix="C6 audit ")
            except BaseException as monitor_exc:
                if error is not None:
                    raise monitor_exc from error
                raise
        if error is not None:
            raise error
        sample_foreign, sample_error = _sample_list_foreign(
            getattr(monitor, "foreign_samples", None), "co-tenancy monitor")
        if sample_error is not None:
            raise ProductionStop(sample_error)
        raw_foreign = getattr(monitor, "foreign_seen", None)
        if type(raw_foreign) is not bool:
            raise ProductionStop("co-tenancy foreign_seen sharing flag is missing or malformed")
        if raw_foreign != sample_foreign:
            record["co_tenancy_flag_conflict"] = True
            if isinstance(self.audit_records, list) and self.audit_records:
                self.audit_records[-1]["co_tenancy_flag_conflict"] = True
            raise ProductionStop(
                "C6 audit co-tenancy summary flag conflicts with raw samples; stop for reconciliation")
        foreign = sample_foreign
        campaign_state = self.campaign_state
        if not isinstance(campaign_state, dict):
            raise ProductionStop("C6 audit campaign sharing state is missing or malformed")
        prior_card = _validate_campaign_sharing_state(campaign_state)
        prior_foreign = bool(campaign_state.get("foreign_seen", False))
        card_to_itself = prior_card and not foreign
        campaign_state["card_to_itself"] = card_to_itself
        campaign_state["foreign_seen"] = prior_foreign or foreign
        run_dir = getattr(result, "run_dir", None)
        oom = S._run_log_oom(run_dir) if run_dir is not None else False
        timed_out = bool((getattr(result, "record", {}) or {}).get("process", {}).get("timed_out"))
        record.update({
            "oom": bool(oom), "timed_out": bool(timed_out),
            "run_card_to_itself": not foreign,
            "card_to_itself": card_to_itself,
            "campaign_card_to_itself": card_to_itself,
            "foreign_seen": foreign,
        })
        if isinstance(self.audit_records, list) and self.audit_records:
            self.audit_records[-1].update({
                "oom": bool(oom), "timed_out": bool(timed_out),
                "run_card_to_itself": not foreign,
                "card_to_itself": card_to_itself,
                "campaign_card_to_itself": card_to_itself,
                "foreign_seen": foreign,
            })
        classification = classify_resource_loss(
            self.arm, oom=oom, timed_out=timed_out, foreign_present=foreign,
            card_to_itself=card_to_itself)
        if classification is not None and classification["classification"] == "infrastructure_loss":
            if not isinstance(self.state, dict):
                raise ProductionStop("audit resource-loss state is missing")
            entry = {**classification, "run_id": run_id, "phase": "audit",
                     "audit_seed": record.get("audit_seed"),
                     "prior_shared": not prior_card, "omitted_foreign_pids": True}
            self.state.setdefault("resource_classifications", []).append(entry)
            self.state["shared_resource_loss"] = True
            record["production_classification"] = entry
            if isinstance(self.audit_records, list) and self.audit_records:
                self.audit_records[-1].update({"production_classification": entry})
            raise ProductionStop(
                "shared-card audit resource loss; production needs an operator recovery decision")
        return result


def _default_audit_runner(spec: R.LaunchSpec, runtime: Mapping[str, Any], node: str,
                          audit_dir: Path, *, arm: str = "A0", seed: int = 0,
                          audit_records: list[dict[str, Any]] | None = None,
                          state: dict[str, Any] | None = None,
                          monitor_factory: Callable[..., Any] | None = None,
                          campaign_state: dict[str, Any] | None = None,
                          dispatch_gate: Any = None) -> A.Runner:
    root, campaign_mod, manager_mod, node_mod, runner_mod = _load_production_harness(runtime)
    cfg = runtime["nodes"][node]
    node_payload = json.loads(_read(cfg["node_spec_path"], f"{node} node spec").decode("utf-8"))
    node_spec = node_mod.TrackGNodeSpec.from_mapping(node_payload)
    from autoresearch.trackg import isolation
    frozen_pin = isolation.frozen_file_hashes(Path(cfg["node_dir"]), node_spec.frozen_paths)
    limits = build_resource_limits(spec, node, runtime, runner_mod)
    def factory(spec_obj, tree, runs_root, pin):
        base = runner_mod.WorkingCopyRunner(spec_obj, tree, runs_root, frozen_pin=pin)
        return _MonitoredAuditRunner(
            base, spec=spec, runtime=runtime, node=node, arm=arm, seed=seed,
            audit_dir=audit_dir, audit_records=audit_records, state=state,
            monitor_factory=monitor_factory, campaign_state=campaign_state,
            dispatch_gate=dispatch_gate)
    return A.HarnessTreeRunner(
        spec_loader=lambda path: node_mod.TrackGNodeSpec.from_mapping(json.loads(Path(path).read_text())),
        runner_factory=factory, limits=limits, runs_root=audit_dir.parent / "audit_runs",
        interpreter=cfg["interpreter"], frozen_pin=frozen_pin, node_spec_path=Path(cfg["node_spec_path"]))


def validate_production_campaign_record(record: Mapping[str, Any], spec: R.LaunchSpec,
                                        arm: str, node: str, seed: int) -> None:
    if not isinstance(record, dict) or record.get("schema") != O.CAMPAIGN_SCHEMA:
        raise ProductionStop("production campaign record has the wrong schema")
    if (record.get("arm"), record.get("node"), record.get("instance_seed")) != (arm, node, seed):
        raise ProductionStop("production campaign record identity differs from the roster")
    if record.get("gpu_model") != spec.gpu_models[node]:
        raise ProductionStop("production campaign GPU model differs from the launch pin")
    O._account_campaign(record, spec.baseline_policy)


def validate_production_audit_row(row: Mapping[str, Any], campaign: Mapping[str, Any],
                                  spec: R.LaunchSpec, node: str, seed: int) -> None:
    if not isinstance(row, dict) or row.get("schema") != O.AUDIT_SCHEMA:
        raise ProductionStop("production C6 audit row has the wrong schema")
    arm = str(campaign.get("arm"))
    expected_id = O.campaign_id(arm, node, seed)
    if row.get("campaign_id") != expected_id:
        raise ProductionStop("production C6 audit row campaign identity differs from the roster")
    if row.get("start_config_hash") != campaign.get("start_config_hash") or \
            row.get("final_config_hash") != campaign.get("final_config_hash"):
        raise ProductionStop("production C6 audit row hashes differ from the sealed campaign")
    expected_seeds = [N.audit_seed(seed, k) for k in range(N.AUDIT_K)]
    if row.get("audit_seeds") != expected_seeds:
        raise ProductionStop("production C6 audit seeds differ from the production namespace")
    if row.get("gpu_model") != campaign.get("gpu_model") or \
            row.get("gpu_model") != spec.gpu_models[node]:
        raise ProductionStop("production C6 audit GPU model differs from the launch pin")
    for key in ("start_metrics", "final_metrics"):
        values = row.get(key)
        if not isinstance(values, list) or len(values) != N.AUDIT_K:
            raise ProductionStop(f"production C6 audit row {key} is malformed")
        if any(isinstance(value, bool) or not isinstance(value, (int, float)) or
               not math.isfinite(float(value)) for value in values):
            raise ProductionStop(f"production C6 audit row {key} is non-finite or missing")
    worker_seconds = row.get("worker_seconds")
    if isinstance(worker_seconds, bool) or not isinstance(worker_seconds, (int, float)) or \
            not math.isfinite(float(worker_seconds)) or float(worker_seconds) < 0:
        raise ProductionStop("production C6 audit worker_seconds is malformed")


def _audit_observation_counts(record: Mapping[str, Any], *, node: str, arm: str, seed: int) -> tuple[dict[int, int], int]:
    total_samples = record.get("samples")
    if type(total_samples) is not int or total_samples < 1:
        raise ProductionStop("C6 audit co-tenancy sample count is missing or malformed")
    raw_samples = record.get("foreign_samples")
    if not isinstance(raw_samples, list):
        raise ProductionStop("C6 audit co-tenancy foreign samples are missing or malformed")
    counts: dict[int, int] = {}
    for row in raw_samples:
        if not isinstance(row, Mapping):
            raise ProductionStop("C6 audit co-tenancy foreign sample is malformed")
        sample_index = row.get("sample")
        if type(sample_index) is not int or sample_index < 1 or sample_index > total_samples:
            raise ProductionStop("C6 audit co-tenancy foreign sample index is outside the record")
        if sample_index in counts:
            raise ProductionStop("C6 audit co-tenancy foreign sample index is duplicated")
        count = row.get("count")
        if type(count) is not int or count < 0:
            raise ProductionStop("C6 audit co-tenancy foreign sample count is malformed")
        counts[sample_index] = count
    observations: dict[str, tuple[int, int]] = {}
    for key in ("start_observation", "end_observation"):
        observation = record.get(key)
        if not isinstance(observation, Mapping):
            raise ProductionStop(f"C6 audit co-tenancy {key} is malformed")
        sample_index = observation.get("sample")
        foreign_count = observation.get("foreign_count")
        if type(sample_index) is not int or sample_index < 0 or \
                type(foreign_count) is not int or foreign_count < 0:
            raise ProductionStop(f"C6 audit co-tenancy {key} is malformed")
        observations[key] = (sample_index, foreign_count)
    start_sample, start_count = observations["start_observation"]
    end_sample, end_count = observations["end_observation"]
    if start_sample != 1 or end_sample != total_samples or not 1 <= start_sample <= end_sample:
        raise ProductionStop("C6 audit co-tenancy observations do not match the sample count")
    if start_count != counts.get(start_sample, 0):
        raise ProductionStop("C6 audit co-tenancy start observation conflicts with raw samples")
    if end_count != counts.get(end_sample, 0):
        raise ProductionStop("C6 audit co-tenancy end observation conflicts with raw samples")
    return counts, total_samples


def validate_audit_co_tenancy(records: Any, campaign: Mapping[str, Any], spec: R.LaunchSpec,
                              node: str, seed: int) -> dict[str, Any]:
    """Reconcile physical C6 audit monitor records against the C6 execution record.

    Start-equals-final reuse has ten physical audit runs (not twenty); distinct
    start/final trees have twenty. Every physical run must have one raw-sample
    record, unique run id, consistent run/cumulative flags, consistent
    start/end observations, a concrete audit seed and no reset before a new
    campaign attempt. Missing or contradictory records STOP.
    """
    if not isinstance(records, list):
        raise ProductionStop("C6 audit co-tenancy records are missing or malformed")
    reused = campaign.get("start_config_hash") == campaign.get("final_config_hash")
    expected_runs = N.AUDIT_K if reused else 2 * N.AUDIT_K
    if len(records) != expected_runs:
        raise ProductionStop(
            f"C6 audit co-tenancy has {len(records)} physical runs; expected {expected_runs}")
    expected_seeds = [N.audit_seed(seed, k) for k in range(N.AUDIT_K)]
    arm = str(campaign.get("arm"))
    seen_ids: set[str] = set()
    seed_counts: dict[int, int] = {}
    any_foreign = False
    seen_shared = False
    for record in records:
        if not isinstance(record, Mapping) or record.get("phase") != "audit" or \
                record.get("node") != node or record.get("arm") != arm or \
                record.get("instance_seed") != seed:
            raise ProductionStop("C6 audit co-tenancy record identity is malformed")
        run_id = record.get("run_id")
        if not isinstance(run_id, str) or not run_id.strip():
            raise ProductionStop("C6 audit co-tenancy run id is missing or malformed")
        if run_id in seen_ids:
            raise ProductionStop("C6 audit co-tenancy run id is duplicated")
        seen_ids.add(run_id)
        if record.get("errors"):
            raise ProductionStop("C6 audit co-tenancy record carries monitor errors")
        sample_foreign, error = _sample_list_foreign(
            record.get("foreign_samples"), "co-tenancy audit")
        if error is not None:
            raise ProductionStop(error)
        row_foreign = record.get("foreign_seen")
        if type(row_foreign) is not bool or row_foreign != sample_foreign:
            raise ProductionStop("C6 audit co-tenancy summary flag conflicts with raw samples")
        run_flag = record.get("run_card_to_itself")
        if type(run_flag) is not bool or run_flag is not (not sample_foreign):
            raise ProductionStop("C6 audit co-tenancy run flag conflicts with raw samples")
        card_flag = record.get("card_to_itself")
        campaign_flag = record.get("campaign_card_to_itself")
        if type(card_flag) is not bool or type(campaign_flag) is not bool or \
                card_flag is not campaign_flag:
            raise ProductionStop("C6 audit co-tenancy sharing flags are malformed or disagree")
        if sample_foreign and card_flag:
            raise ProductionStop("C6 audit co-tenancy card_to_itself conflicts with raw samples")
        if card_flag is False:
            seen_shared = True
        elif seen_shared:
            raise ProductionStop("C6 audit co-tenancy flag reset inside a campaign attempt")
        _audit_observation_counts(record, node=node, arm=arm, seed=seed)
        audit_seed = record.get("audit_seed")
        if type(audit_seed) is not int or audit_seed not in expected_seeds:
            raise ProductionStop("C6 audit co-tenancy seed is missing or outside the C6 execution record")
        seed_counts[audit_seed] = seed_counts.get(audit_seed, 0) + 1
        if sample_foreign:
            any_foreign = True
    expected_count = 1 if reused else 2
    if set(seed_counts) != set(expected_seeds) or \
            any(count != expected_count for count in seed_counts.values()):
        raise ProductionStop("C6 audit co-tenancy seeds do not match the C6 execution record")
    return {"physical_runs": len(records), "reused": reused,
            "audit_foreign": any_foreign, "any_card_shared": seen_shared}

def inspect_stop_audit_slice(records: Any, *, node: str, arm: str, seed: int) -> tuple[bool, str | None]:
    """Fail-closed audit sharing inspection for a STOP before the campaign completes."""
    if not isinstance(records, list):
        return False, "audit co-tenancy records are malformed"
    expected_seeds = [N.audit_seed(seed, k) for k in range(N.AUDIT_K)]
    foreign = False
    for record in records:
        if not isinstance(record, Mapping) or record.get("phase") != "audit" or \
                record.get("node") != node or record.get("arm") != arm or \
                record.get("instance_seed") != seed:
            return False, "audit co-tenancy record identity is malformed"
        if record.get("errors"):
            return False, "audit co-tenancy monitor recorded errors"
        sample_foreign, error = _sample_list_foreign(
            record.get("foreign_samples"), "co-tenancy audit")
        if error is not None:
            return False, error
        if type(record.get("foreign_seen")) is not bool or \
                record.get("foreign_seen") != sample_foreign:
            return False, "C6 audit co-tenancy summary flag conflicts with raw samples"
        run_flag = record.get("run_card_to_itself")
        if type(run_flag) is not bool or run_flag is not (not sample_foreign):
            return False, "C6 audit co-tenancy run flag conflicts with raw samples"
        card_flag = record.get("card_to_itself")
        campaign_flag = record.get("campaign_card_to_itself")
        if type(card_flag) is not bool or type(campaign_flag) is not bool or \
                card_flag is not campaign_flag:
            return False, "C6 audit co-tenancy sharing flags are malformed or disagree"
        if sample_foreign and card_flag:
            return False, "C6 audit co-tenancy card_to_itself conflicts with raw samples"
        try:
            _audit_observation_counts(record, node=node, arm=arm, seed=seed)
        except ProductionStop as exc:
            return False, str(exc)
        audit_seed = record.get("audit_seed")
        if type(audit_seed) is not int or audit_seed not in expected_seeds:
            return False, "C6 audit co-tenancy seed is missing or outside the C6 execution record"
        if sample_foreign or card_flag is False:
            foreign = True
    return foreign, None


def _append_renewal_line(out: Path, renewal: Mapping[str, Any]) -> None:
    path = out / "proposer_renewals.jsonl"
    line = json.dumps({"schema": "r1_d3c_proposer_renewal_record/v1",
                       "renewal": dict(renewal), "digest": attestation_digest(renewal)},
                      sort_keys=True, separators=(",", ":")) + "\n"
    with path.open("a", encoding="utf-8") as handle:
        handle.write(line)
        handle.flush()
        os.fsync(handle.fileno())


def _call_host_probe(probe: Any, spec: R.LaunchSpec, runtime: Mapping[str, Any], deployment: Any,
                     sidecar: Any, lease: Any, *, arm: str, sidecar_idle: bool = True):
    if isinstance(probe, _ProductionHostProbe):
        return probe(spec, runtime, deployment, sidecar, lease, arm=arm, sidecar_idle=sidecar_idle)
    return probe(spec, runtime, deployment, sidecar, lease)


def run_production(note_path: str | Path, note_sha256: str, launch_path: str | Path,
                   runtime_path: str | Path, out_root: str | Path, *, binding_path: str | Path,
                   binding_sha256: str, campaign_factory=None, admission_factory=None,
                   audit_runner_factory=None, proposer_probe=None, sidecar_factory=None,
                   lease_factory=S.FileLease, probe=None, fault_exerciser=None,
                   fixture_exerciser=None, deployment_override=None, now=None, opener=None,
                   release_guard_opener=None, env: Mapping[str, str] | None = None,
                   isolation_guard_factory: Any | None = None) -> dict[str, Any]:
    """Run one fresh, fully bound 144-campaign production attempt, or refuse."""
    note, note_digest = load_production_note(note_path, note_sha256)
    binding = S.load_launch_binding(binding_path, binding_sha256, note_digest)
    launch_raw = _read(launch_path, "production launch spec")
    launch_digest = _sha_bytes(launch_raw)
    spec, _ = load_production_spec(launch_path, launch_digest)
    runtime, runtime_digest = load_production_runtime(runtime_path, spec.notes.get("production_runtime_sha256", ""))
    context = validate_production_launch(
        note, binding, spec, runtime,
        launch_spec_sha256=launch_digest, runtime_sha256=runtime_digest,
        binding_sha256=binding_sha256, note_path=note_path, note_sha256=note_digest,
        binding_path=binding_path, launch_path=launch_path, runtime_path=runtime_path,
        out_root=out_root)
    namespace_check = R.check_preconditions(spec)
    if namespace_check.get("verdict") != "PASS":
        raise ProductionStop("the D.3c namespace preconditions did not pass")
    repo = Path(__file__).resolve().parents[2]
    if Path(note_path).resolve().is_relative_to(repo) or Path(binding_path).resolve().is_relative_to(repo):
        raise ProductionStop("the signed note and addendum must stay outside the launch checkout")
    out_candidate = Path(out_root).resolve()
    for label, root_path in (("paper checkout", repo), ("harness checkout", Path(runtime["harness_root"])),
                             ("node tree", Path(runtime["nodes"][spec.nodes[0]]["node_dir"]))):
        if out_candidate.is_relative_to(root_path.resolve()):
            raise ProductionStop(f"the production output root must stay outside the {label}")
    out = S._validate_attempt_root_binding(spec, binding, out_root)
    prior_attempts, completed_inputs, attempt_info = _validate_prior_attempts_data(binding, spec, out)
    expected_units = roster_units(spec)
    expected_campaigns = [R.campaign_id(spec, arm, node, seed) for arm, node, seed in expected_units]
    completed_ids = [cid for cid in expected_campaigns if cid in completed_inputs]
    if len(completed_ids) != len(completed_inputs):
        raise ProductionStop("the prior completed campaign set contains an out-of-roster campaign")
    used_escalation: dict[str, Any] | None = None
    if spec.attempt > 1:
        if not attempt_info or attempt_info[-1]["terminal"] not in {"STOP.json", RECONCILIATION_FILENAME}:
            raise ProductionStop(
                "a recovery attempt requires the latest prior attempt to end in STOP.json or an operator reconciliation record")
        if len(completed_ids) >= len(expected_campaigns):
            raise ProductionStop("all 144 campaigns are already completed; nothing to recover")
        if not attempt_info[-1]["recoverable"]:
            raise ProductionStop("the prior STOP loss is not an allowlisted infrastructure loss; recovery refused")
        latest_failed = attempt_info[-1].get("failed_unit_id")
        prior_losses_latest = (sum(1 for info in attempt_info
                                   if latest_failed is not None and
                                   info.get("failed_unit_id") == latest_failed))
        if latest_failed is not None and prior_losses_latest >= 2:
            used_escalation = verify_recovery_escalation(
                prior_attempts, binding, spec, campaign_id=latest_failed,
                prior_losses=prior_losses_latest, attempt=spec.attempt)
            if used_escalation is None:
                raise ProductionStop(
                    "a second loss on the same unit requires a coordinator-signed escalation record")
    elif completed_ids:
        raise ProductionStop("attempt 1 cannot import completed campaigns")
    recovery_info: dict[str, Any] = {
        "mode": "interrupted_campaign_plus_audits" if spec.attempt > 1 else "fresh_attempt",
        "reused_campaign_ids": list(completed_ids),
        "rerun_start_campaign": (expected_campaigns[len(completed_ids)]
                                 if len(completed_ids) < len(expected_campaigns) else None),
        "new_campaign_ids": [],
        "prior_attempt_count": len(attempt_info),
    }
    if used_escalation is not None:
        recovery_info["escalation_record_sha256"] = used_escalation["record_sha256"]
        recovery_info["escalation_authorized_attempt"] = used_escalation["authorized_attempt"]
        recovery_info["escalation_prior_losses"] = used_escalation["prior_losses"]
    if attempt_info and attempt_info[-1].get("loss_reclassification_sha256"):
        recovery_info["loss_reclassification_record_sha256"] = \
            attempt_info[-1]["loss_reclassification_sha256"]
    if out.exists() or out.is_symlink():
        raise ProductionStop("the production attempt root exists; attempts never resume")
    try:
        S.refuse_sealed(out)
    except RuntimeError as exc:
        raise ProductionStop("the production attempt root is inside a sealed tree") from exc
    live = campaign_factory is None
    if live:
        S._validate_live_checkout(repo, spec)
        S._validate_harness_checkout(runtime, spec)
    lease = None
    sidecar = None
    sidecar_started = False
    cleaned = False
    lease_started = None
    release_guard = None
    runtime_attestation: dict[str, Any] | None = None
    fault_record: dict[str, Any] = {}
    root_checks: list[dict[str, Any]] = []
    service_residence: list[dict[str, Any]] = []
    pre_admissions: list[dict[str, Any]] = []
    real_fixtures: dict[str, Any] = {}
    records: list[dict[str, Any]] = []
    audits: list[dict[str, Any]] = []
    admissions: list[dict[str, Any]] = []
    analysis_campaign_rows: list[dict[str, Any]] = []
    done: list[str] = []
    campaign_provenance: list[dict[str, Any]] = []
    audit_monitoring_enabled = audit_runner_factory is None
    prior_audit_pool = list(attempt_info[-1].get("audit_co_tenancy", [])) if attempt_info else []
    completed_units = {completed_inputs[cid]["unit"] for cid in completed_ids}
    audit_co_tenancy_records: list[dict[str, Any]] = [
        dict(record) for record in prior_audit_pool
        if isinstance(record, Mapping) and
        (record.get("arm"), record.get("node"), record.get("instance_seed")) in completed_units]
    renewals = list(runtime.get("proposer_renewal_chain", []))
    state: dict[str, Any] = getattr(campaign_factory, "shared_resource_loss_state", {}) if campaign_factory is not None else {}
    if not isinstance(state, dict):
        state = {}
    current_unit: dict[str, Any] | None = None
    current_target: Path | None = None
    current_co_tenancy: list[dict[str, Any]] = []
    current_co_before = 0
    current_worker_before = 0
    current_audit_before = 0
    prior_completed_co_tenancy: list[dict[str, Any]] = []
    progress_chain_head: str | None = None
    progress_count = 0
    freeze_events: list[dict[str, Any]] = []
    out.mkdir(parents=True, exist_ok=False)
    previous_signal_handlers, signal_state = _install_driver_signal_handlers()
    try:
        for cid in completed_ids:
            info = completed_inputs[cid]
            records.append(info["campaign_record"])
            audits.append(info["audit_row"])
            admissions.append(info["admission"])
            analysis_campaign_rows.append(info["analysis_row"])
            done.append(cid)
            campaign_provenance.append(info["provenance"])
            prior_rows = info["admission"].get("co_tenancy", [])
            if isinstance(prior_rows, list):
                prior_completed_co_tenancy.extend(
                    dict(row) for row in prior_rows if isinstance(row, Mapping))
            unit = info["unit"]
            prior_audit_slice = [dict(record) for record in audit_co_tenancy_records
                                 if isinstance(record, Mapping) and
                                 (record.get("arm"), record.get("node"), record.get("instance_seed")) == unit]
            prior_worker_ids = sorted(
                row.get("run_id") for row in prior_rows
                if isinstance(row, Mapping) and isinstance(row.get("run_id"), str))
            imported_flag = info["analysis_row"]["card_to_itself"]
            imported_progress = {
                "schema": PROGRESS_SCHEMA, "index": progress_count,
                "stage": STAGE, "launch_id": spec.launch_id, "attempt": spec.attempt,
                "paper_commit": spec.paper_commit, "harness_commit": spec.harness_commit,
                "pins": dict(spec.pins), "campaign_id": cid,
                "arm": unit[0], "node": unit[1], "instance_seed": unit[2],
                "campaign_seal_sha256": info["provenance"]["campaign_seal_sha256"],
                "audit_seal_sha256": info["provenance"]["audit_seal_sha256"],
                "campaign_record": _json_copy(info["campaign_record"]),
                "audit_row": _json_copy(info["audit_row"]),
                "admission": _json_copy(info["admission"]),
                "analysis_row": _json_copy(info["analysis_row"]),
                "co_tenancy": _json_copy(prior_rows if isinstance(prior_rows, list) else []),
                "audit_co_tenancy": prior_audit_slice,
                "worker_run_ids": prior_worker_ids,
                "campaign_flag_entry": {
                    "card_to_itself": imported_flag, "foreign_seen": not imported_flag,
                    "runs_seen": len(prior_worker_ids)},
                "audit_monitoring": True,
                "previous_progress_sha256": progress_chain_head,
                "source_root": info["provenance"]["root"],
                "source_attempt": info["provenance"]["attempt"],
                "source_paper_commit": info["run_record"]["paper_commit"],
            }
            progress_chain_head = _write_completion_progress(out, progress_count, imported_progress)
            progress_count += 1
        if live:
            runtime_attestation = _validate_live_runtime_production(
                runtime, spec, signed_utc=note["signed_utc"], opener=proposer_probe, now=now)
            runtime_attestation["cgroup_probe"] = run_fork_join_probe(
                runtime["driver_cgroup_scope"], runtime["worker_cgroup_parent"])
            deployment, a3, constants = load_production_deployment(spec, runtime)
            env_map = dict(os.environ if env is None else env)
            wrapper_pid = int(env_map.get("D3C_WRAPPER_PID", os.getppid()))
            release_guard = arm_release_guard(runtime, env=env_map, wrapper_pid=wrapper_pid,
                                              driver_pid=os.getpid(), opener=release_guard_opener)
        else:
            deployment = deployment_override or SimpleNamespace(digest=spec.pins["a5_model"], version="A5/d3c-production")
        if fault_exerciser is None:
            if live:
                from r1.c3.d3 import adapter as _adapter
                constants = constants if "constants" in locals() else build_constants(
                    runtime["constants_path"], spec.pins["a2_constants"], spec.nodes)
                fallback = _adapter.build_prior("A1", spec.nodes[0], constants)
                def _default_fault(dep):
                    return exercise_production_sidecar_faults(spec.nodes[0], dep, fallback_prior=fallback)
                fault_exerciser = _default_fault
            else:
                fault_exerciser = lambda dep: {"synthetic": True}
        fault_record = fault_exerciser(deployment)
        lease = lease_factory(runtime["lease_paths"])
        lease.acquire()
        lease_started = time.monotonic()
        sidecar_state: dict[str, int | None] = {"pid": None, "forecast_active": False}
        dispatch_gate = _DispatchGate(out, release_guard=release_guard, events=freeze_events)
        if campaign_factory is None:
            campaign_factory = build_production_campaign_factory(
                spec, runtime, out, sidecar_url=runtime["sidecar_url"], sidecar_state=sidecar_state,
                deployment=deployment, dispatch_gate=dispatch_gate,
                isolation_guard_factory=isolation_guard_factory)
        elif hasattr(campaign_factory, "__dict__"):
            try:
                campaign_factory.dispatch_gate = dispatch_gate
            except Exception:
                pass
        state = getattr(campaign_factory, "shared_resource_loss_state", state)
        if not isinstance(state, dict):
            state = {}
        host_probe = probe or _ProductionHostProbe()
        default_audit_root = out / "audits"
        for node in spec.nodes:
            for seed in spec.instance_seeds[node]:
                pending_arms = [arm for arm in spec.arms
                                if R.campaign_id(spec, arm, node, seed) not in completed_inputs]
                if not pending_arms:
                    continue
                if (admission_factory is None or proposer_probe is not None) and \
                        isinstance(host_probe, _ProductionHostProbe):
                    root_check = production_root_check(
                        runtime, spec, signed_utc=note["signed_utc"], now=now, opener=proposer_probe,
                        renewals=renewals, renewal_writer=lambda rec: _append_renewal_line(out, rec))
                    renewals = root_check.pop("renewals")
                else:
                    root_check = {"schema": "r1_d3c_production_root_check/v1",
                                  "observed_utc": _utc_now(now).strftime("%Y-%m-%dT%H:%M:%SZ"),
                                  "node": node, "instance_seed": seed, "synthetic": True}
                root_checks.append(root_check)
                for arm in spec.arms:
                    canonical_id = R.campaign_id(spec, arm, node, seed)
                    if canonical_id in completed_inputs:
                        continue
                    # Heartbeat failure freezes new dispatch (not the in-flight
                    # campaign): wait for the wrapper marker to clear. A live
                    # watchdog identity check runs before every dispatch.
                    dispatch_gate.wait_ready()
                    if arm == "A5":
                        if not sidecar_started:
                            if admission_factory is None and isinstance(host_probe, _ProductionHostProbe):
                                pre_card, _pre_obs = _call_host_probe(
                                    host_probe, spec, runtime, deployment, None, lease,
                                    arm=arm, sidecar_idle=True)
                                pre_record = pre_admit_a5(spec, runtime, pre_card)
                                pre_record.update({"node": node, "instance_seed": seed})
                                pre_admissions.append(pre_record)
                            sidecar = (sidecar_factory or (lambda rt, dep: S.ProcessSidecar(
                                rt, dep, log_path=out / f"sidecar-{node}-{seed}.log")))(runtime, deployment)
                            sidecar.start()
                            sidecar_started = True
                            sidecar.wait_healthy()
                            sidecar_state["pid"] = sidecar.pid
                            service_residence.append({"arm": arm, "node": node, "seed": seed,
                                                      "started_s": time.monotonic() - lease_started,
                                                      "pid": sidecar.pid})
                            if node not in real_fixtures and (live or fixture_exerciser is not None):
                                if fixture_exerciser is not None:
                                    real_fixture = fixture_exerciser(node, deployment, campaign_factory)
                                else:
                                    real_fixture = exercise_production_real_fixture(
                                        spec, runtime, node, deployment, campaign_factory)
                                S._check_launch_fixture(real_fixture, context["launch_fixtures"][node])
                                real_fixtures[node] = real_fixture
                    elif sidecar_started:
                        sidecar.stop()
                        sidecar_started = False
                        sidecar_state["pid"] = None
                        service_residence[-1]["ended_s"] = time.monotonic() - lease_started
                    if admission_factory is not None:
                        worker, placement = admission_factory(arm, spec, runtime, deployment, sidecar,
                                                              host_probe, lease, sidecar_started)
                    else:
                        card, observation = _call_host_probe(
                            host_probe, spec, runtime, deployment, sidecar, lease, arm=arm,
                            sidecar_idle=not bool(sidecar_state.get("forecast_active", False)))
                        admission = admit_production_arm(
                            arm, spec, runtime, card=card, observation=observation,
                            sidecar_present=sidecar_started, deployment=deployment)
                        worker, placement = admission["worker"], admission["placement"]
                    target = out / arm / node / R.instance_id(spec, node, seed)
                    current_unit = {"arm": arm, "node": node, "instance_seed": seed,
                                    "campaign_id": canonical_id, "target": str(target)}
                    current_target = target
                    co_before = len(getattr(campaign_factory, "co_tenancy_records", []))
                    current_co_before = co_before
                    current_audit_before = len(audit_co_tenancy_records)
                    worker_before = len(getattr(campaign_factory, "worker_intervals", []))
                    current_worker_before = worker_before
                    campaign_callable = campaign_factory(arm, node, seed)
                    unit_guard = None
                    if isolation_guard_factory is not None:
                        guards = getattr(campaign_factory, "isolation_guards", None)
                        if isinstance(guards, Mapping) and (arm, node, seed) in guards:
                            unit_guard = guards[(arm, node, seed)]
                        else:
                            unit_guard = isolation_guard_factory(
                                admission_unit_id=R.instance_id(spec, node, seed),
                                campaign_id=canonical_id, attempt_id=str(spec.attempt),
                                arm=arm, node=node, seed=seed)
                    if unit_guard is not None:
                        # Guard in front of the search consumer target and node tree.
                        unit_guard.check_read(Path(runtime["nodes"][node]["node_dir"]))
                        unit_guard.check_write(target)
                    R.run_campaign(spec, arm, node, seed, target,
                                   campaign=campaign_callable,
                                   charges=runtime.get("charges", {}).get(arm, {}),
                                   worker_admission=worker, prechecked=True,
                                   code_state_hasher=getattr(campaign_factory, "code_state_hasher", None),
                                   tree_copier=S._copy_smoke_code_tree)
                    campaign = json.loads(_read(target / "campaign.json", "production campaign record"))
                    validate_production_campaign_record(campaign, spec, arm, node, seed)
                    co_tenancy = list(getattr(campaign_factory, "co_tenancy_records", []))[co_before:]
                    current_co_tenancy = co_tenancy
                    worker_rows = list(getattr(campaign_factory, "worker_intervals", []))[worker_before:]
                    worker_run_ids = [row.get("run_id") if isinstance(row, Mapping) else None
                                      for row in worker_rows]
                    ledger_run_ids = sorted(R._executed_run_ids(campaign.get("ledger") or []))
                    state = getattr(campaign_factory, "shared_resource_loss_state", state)
                    if state.get("shared_resource_loss"):
                        raise ProductionStop("shared-card resource loss; production needs an operator recovery decision")
                    if admission_factory is None and not isinstance(host_probe, _ProductionHostProbe):
                        end_worker, end_placement = worker, placement
                    elif admission_factory is not None:
                        end_worker, end_placement = admission_factory(
                            arm, spec, runtime, deployment, sidecar, host_probe, lease, sidecar_started)
                    else:
                        end_card, end_observation = _call_host_probe(
                            host_probe, spec, runtime, deployment, sidecar, lease, arm=arm,
                            sidecar_idle=not bool(sidecar_state.get("forecast_active", False)))
                        end_admission = admit_production_arm(
                            arm, spec, runtime, card=end_card, observation=end_observation,
                            sidecar_present=sidecar_started, deployment=deployment)
                        end_worker, end_placement = end_admission["worker"], end_admission["placement"]
                    if arm == "A5" and sidecar_started:
                        sidecar.stop()
                        sidecar_started = False
                        sidecar_state["pid"] = None
                        service_residence[-1]["ended_s"] = time.monotonic() - lease_started
                    audit_target = default_audit_root / arm / node / R.instance_id(spec, node, seed)
                    audit_before = len(audit_co_tenancy_records)
                    current_audit_before = audit_before
                    if audit_runner_factory is None:
                        audit_campaign_state = None
                        flags_map = getattr(campaign_factory, "campaign_flags", None)
                        if isinstance(flags_map, Mapping):
                            audit_campaign_state = flags_map.get((arm, node, seed))
                        if not isinstance(audit_campaign_state, dict):
                            raise ProductionStop(
                                "campaign sharing state is missing before the monitored C6 audits")
                        runner = _default_audit_runner(
                            spec, runtime, node, audit_target, arm=arm, seed=seed,
                            audit_records=audit_co_tenancy_records, state=state,
                            campaign_state=audit_campaign_state, dispatch_gate=dispatch_gate)
                    else:
                        runner = audit_runner_factory(node, target, arm, seed)
                    dispatch_gate.wait_ready()
                    row = run_production_audit(
                        spec, runtime, target, audit_target, node=node, seed=seed, runner=runner,
                        code_state_hasher=getattr(campaign_factory, "code_state_hasher", None) or _gate_a_hasher,
                        isolation_guard=unit_guard)
                    validate_production_audit_row(row, campaign, spec, node, seed)
                    audit_slice = list(audit_co_tenancy_records[audit_before:])
                    audit_validation = None
                    audit_foreign = False
                    if audit_monitoring_enabled:
                        audit_validation = validate_audit_co_tenancy(
                            audit_slice, campaign, spec, node, seed)
                        audit_foreign = audit_validation["audit_foreign"]
                    audits.append(row)
                    records.append(campaign)
                    done.append(canonical_id)
                    campaign_provenance.append({
                        "campaign_id": canonical_id, "attempt": spec.attempt,
                        "root": str(out),
                        "campaign_seal_sha256": _sha_file(target / "SHA256SUMS"),
                        "audit_seal_sha256": _sha_file(audit_target / "SHA256SUMS")})
                    campaign_flag, sharing_reason = resolve_campaign_card_to_itself(
                        getattr(campaign_factory, "campaign_flags", None), (arm, node, seed),
                        co_tenancy_rows=co_tenancy, state=state,
                        ledger_run_ids=ledger_run_ids, worker_run_ids=worker_run_ids,
                        audit_foreign=audit_foreign)
                    admissions.append({"arm": arm, "node": node, "instance_seed": seed,
                                       "worker": worker, "placement": placement,
                                       "end_worker": end_worker, "end_placement": end_placement,
                                       "campaign_card_to_itself": campaign_flag,
                                       "co_tenancy": co_tenancy,
                                       "audit_co_tenancy": audit_slice,
                                       "audit_physical_runs": audit_validation["physical_runs"]
                                       if audit_validation is not None else None,
                                       "audit_card_to_itself": not audit_foreign
                                       if audit_monitoring_enabled else None})
                    campaign_row = {
                        "campaign_id": canonical_id, "arm": arm,
                        "node": node, "instance_seed": seed, "card_to_itself": campaign_flag}
                    if sharing_reason is not None:
                        campaign_row["card_to_itself_reason"] = sharing_reason
                        if "campaign_card_to_itself_reason" not in admissions[-1]:
                            admissions[-1]["campaign_card_to_itself_reason"] = sharing_reason
                    analysis_campaign_rows.append(campaign_row)
                    if sharing_reason is not None:
                        raise ProductionStop(
                            f"campaign sharing flag failed closed for {canonical_id}: {sharing_reason}")
                    flags_map = getattr(campaign_factory, "campaign_flags", None)
                    flag_entry = flags_map.get((arm, node, seed)) if isinstance(flags_map, Mapping) else None
                    progress_payload = {
                        "schema": PROGRESS_SCHEMA, "index": progress_count,
                        "stage": STAGE, "launch_id": spec.launch_id, "attempt": spec.attempt,
                        "paper_commit": spec.paper_commit, "harness_commit": spec.harness_commit,
                        "pins": dict(spec.pins), "campaign_id": canonical_id,
                        "arm": arm, "node": node, "instance_seed": seed,
                        "campaign_seal_sha256": campaign_provenance[-1]["campaign_seal_sha256"],
                        "audit_seal_sha256": campaign_provenance[-1]["audit_seal_sha256"],
                        "campaign_record": _json_copy(campaign),
                        "audit_row": _json_copy(row),
                        "admission": _json_copy(admissions[-1]),
                        "analysis_row": _json_copy(campaign_row),
                        "co_tenancy": _json_copy(co_tenancy),
                        "audit_co_tenancy": _json_copy(audit_slice),
                        "worker_run_ids": list(worker_run_ids),
                        "campaign_flag_entry": _json_copy(flag_entry) if isinstance(flag_entry, Mapping) else None,
                        "audit_monitoring": bool(audit_monitoring_enabled),
                        "previous_progress_sha256": progress_chain_head,
                        "source_root": str(out),
                        "source_attempt": spec.attempt,
                        "source_paper_commit": spec.paper_commit,
                    }
                    progress_chain_head = _write_completion_progress(out, progress_count, progress_payload)
                    progress_count += 1
                    current_unit = None
                    current_target = None
                    current_co_tenancy = []
                    current_co_before = 0
                    current_worker_before = 0
                    current_audit_before = 0
        if sidecar_started and sidecar is not None:
            sidecar.stop()
            sidecar_started = False
            sidecar_state["pid"] = None
            service_residence[-1]["ended_s"] = time.monotonic() - lease_started
        cleanup_errors = S._cleanup(sidecar if sidecar_started else None, lease, sidecar_started)
        if release_guard is not None and not release_guard.released:
            try:
                release_guard.release("production run complete")
            except BaseException as exc:
                cleanup_errors.append(f"release guard: {type(exc).__name__}: {exc}")
        if cleanup_errors:
            raise ProductionStop(f"post-campaign cleanup failed: {cleanup_errors}")
        cleaned = True
        starts: dict[tuple[str, int], set[str]] = {}
        for row in records:
            starts.setdefault((row["node"], row["instance_seed"]), set()).add(row["start_config_hash"])
        if any(len(values) != 1 for values in starts.values()):
            raise ProductionStop("arms on one production root do not share the start identity")
        if len(records) != 144 or len(audits) != 144:
            raise ProductionStop(f"production run must seal 144 campaigns and 144 audits, got {len(records)}/{len(audits)}")
        if done != expected_campaigns or \
                [row["campaign_id"] for row in campaign_provenance] != expected_campaigns or \
                len(set(row["campaign_id"] for row in campaign_provenance)) != 144:
            raise ProductionStop("production summary does not contain exactly one completion per roster campaign")
        if [row["campaign_id"] for row in analysis_campaign_rows] != expected_campaigns or \
                len(analysis_campaign_rows) != 144:
            raise ProductionStop("production analysis inputs do not contain exactly 144 ordered campaign rows")
        if isinstance(getattr(campaign_factory, "a5_priors", None), dict):
            new_forecasts = sum(int(getattr(p, "forecasts", 0)) for p in campaign_factory.a5_priors.values())
            new_fallbacks = sum(int(getattr(p, "fallbacks", 0)) for p in campaign_factory.a5_priors.values())
        else:
            prior = getattr(campaign_factory, "a5_prior", None)
            new_forecasts = int(getattr(prior, "forecasts", 0))
            new_fallbacks = int(getattr(prior, "fallbacks", 0))
        imported_forecasts, imported_fallbacks = S._ledger_a5_counts(records[:len(completed_ids)])
        new_ledger_forecasts, new_ledger_fallbacks = S._ledger_a5_counts(records[len(completed_ids):])
        if (new_forecasts, new_fallbacks) != (new_ledger_forecasts, new_ledger_fallbacks):
            raise ProductionStop("A5 in-memory forecast counters differ from the sealed campaign ledgers")
        ledger_forecasts = imported_forecasts + new_ledger_forecasts
        ledger_fallbacks = imported_fallbacks + new_ledger_fallbacks
        forecasts, fallbacks = ledger_forecasts, ledger_fallbacks
        share = fallbacks / forecasts if forecasts else 0.0
        overlap = S._interval_overlap_count(getattr(campaign_factory, "forecast_intervals", []),
                                            getattr(campaign_factory, "worker_intervals", []))
        sidecar_peak = max([state.get("sidecar_peak_memory_mib", 0)] + [
            row.get("sidecar_peak_memory_mib", 0) for row in getattr(campaign_factory, "co_tenancy_records", [])])
        stop_reasons = []
        if forecasts == 0:
            stop_reasons.append("no_fresh_a5_forecasts")
        if share > 0.01:
            stop_reasons.append("a5_fallbacks_above_one_percent")
        if live and overlap:
            stop_reasons.append("a5_forecast_overlapped_worker_run")
        try:
            enforce_sidecar_peak(sidecar_peak, runtime)
        except ProductionStop:
            stop_reasons.append("sidecar_peak_above_reserve")
        if state.get("shared_resource_loss"):
            stop_reasons.append("shared_card_resource_loss")
        if state.get("infrastructure_failure"):
            stop_reasons.append("infrastructure_failure")
        stop = bool(stop_reasons)
        analysis_inputs = {"schema": "r1_d3c_production_analysis_inputs/v1",
                           "campaigns": analysis_campaign_rows,
                           "counts": {"total": len(analysis_campaign_rows),
                                      "card_to_itself_false": sum(
                                          1 for row in analysis_campaign_rows
                                          if row["card_to_itself"] is False),
                                      "card_to_itself_true": sum(
                                          1 for row in analysis_campaign_rows
                                          if row["card_to_itself"] is True)}}
        recovery_info["new_campaign_ids"] = done[len(completed_ids):]
        launch_record = {"schema": R.RUN_SCHEMA, "stage": STAGE, "launch_id": spec.launch_id,
                         "attempt": spec.attempt, "paper_commit": spec.paper_commit,
                         "harness_commit": spec.harness_commit, "pins": dict(spec.pins),
                         "campaigns": done, "baseline_policy": spec.baseline_policy,
                         "verify_seed_policy": spec.verify_seed_policy, "W": spec.W,
                         "llm_call_cap": spec.llm_call_cap}
        summary = {"schema": SUMMARY_SCHEMA, "verdict": "STOP" if stop else "PASS",
                   "classification": CLASSIFICATION, "evidence_authority": True, "stage": STAGE,
                   "launch": launch_record,
                   "note_sha256": note_digest, "launch_binding_sha256": binding_sha256,
                   "launch_spec_sha256": launch_digest, "runtime_sha256": runtime_digest,
                   "final_fixture_receipt_sha256": binding["final_fixture_receipt_sha256"],
                   "matched_suite_receipt_sha256": binding["matched_suite_receipt_sha256"],
                   "launch_fixture_receipt_sha256": binding["launch_fixture_receipt_sha256"],
                   "prior_attempts_sha256": binding["prior_attempts_sha256"],
                   "roster": assert_production_roster(spec), "campaigns": records, "audits": audits,
                   "campaign_ids": done, "admissions": admissions,
                   "campaign_provenance": campaign_provenance, "recovery": recovery_info,
                   "analysis_inputs": analysis_inputs, "pre_admissions": pre_admissions,
                   "root_checks": root_checks, "proposer_renewal_chain": renewals,
                   "service_residence": service_residence, "real_sidecar_fixtures": real_fixtures,
                   "runtime_attestation": runtime_attestation,
                   "namespace_check": namespace_check, "prior_attempts": prior_attempts,
                   "static_walk": context["static_walk"],
                   "co_tenancy": prior_completed_co_tenancy + list(
                       getattr(campaign_factory, "co_tenancy_records", [])),
                   "audit_monitoring": audit_monitoring_enabled,
                   "audit_co_tenancy": list(audit_co_tenancy_records),
                   "sidecar_peak_memory_mib": sidecar_peak,
                   "resource_classifications": list(state.get("resource_classifications", [])),
                   "forecast_intervals": list(getattr(campaign_factory, "forecast_intervals", [])),
                   "worker_intervals": list(getattr(campaign_factory, "worker_intervals", [])),
                   "proposer_intervals": list(getattr(campaign_factory, "proposer_intervals", [])),
                   "forecast_worker_overlap_count": overlap,
                   "lease_held_seconds": time.monotonic() - lease_started if lease_started is not None else 0.0,
                   "fault_injection": fault_record,
                   "watchdog": ({"armed": release_guard.armed, "heartbeats": release_guard.heartbeats,
                                 "released": release_guard.released,
                                 "health_checks": release_guard.health_checks}
                                if release_guard is not None else None),
                   "heartbeat_freeze_events": freeze_events,
                   "progress_records": progress_count,
                   "progress_chain_head": progress_chain_head,
                   "cleanup": {"sidecar_stopped": True, "lease_released": True, "errors": []},
                   "a5": {"forecasts": forecasts, "fallbacks": fallbacks, "share": share,
                          "ledger_forecasts": ledger_forecasts, "ledger_fallbacks": ledger_fallbacks,
                          "threshold": 0.01, "stop": stop, "stop_reasons": stop_reasons}}
        T.write_json_once(out / "analysis-inputs.json", analysis_inputs)
        T.write_json_once(out / "production-summary.json", summary)
        T.seal(out)
        if stop:
            raise ProductionStop(f"production acceptance STOP: {stop_reasons}")
        return summary
    except BaseException as exc:
        cleanup_errors = [] if cleaned else S._cleanup(sidecar, lease, sidecar_started)
        if release_guard is not None and not release_guard.released:
            try:
                release_guard.release(f"production stop: {type(exc).__name__}")
            except BaseException as release_exc:
                cleanup_errors.append(f"release guard: {type(release_exc).__name__}: {release_exc}")
        cleaned = True
        factory_state = getattr(campaign_factory, "shared_resource_loss_state", None)
        if isinstance(factory_state, dict) and factory_state:
            state = factory_state
        structured_loss = getattr(exc, "structured_loss_type", None)
        structured_evidence = getattr(exc, "structured_evidence", None)
        wrapper = exc
        visited_wrappers: set[int] = set()
        while not isinstance(structured_loss, str) and wrapper is not None and \
                id(wrapper) not in visited_wrappers:
            visited_wrappers.add(id(wrapper))
            candidate = getattr(wrapper, "structured_loss_type", None)
            if isinstance(candidate, str):
                structured_loss = candidate
                structured_evidence = getattr(wrapper, "structured_evidence", None)
                break
            cause = getattr(wrapper, "__cause__", None)
            if isinstance(cause, BaseException):
                wrapper = cause
                continue
            context = getattr(wrapper, "__context__", None)
            if isinstance(context, BaseException):
                wrapper = context
                continue
            wrapper = None
        if signal_state.get("signum") is not None:
            loss_type = SIGNAL_LOSS_TYPE
            loss_source = "signal"
            structured_evidence = {"signal": signal_state["signum"]}
        elif isinstance(structured_loss, str):
            loss_type = structured_loss
            loss_source = "structured"
        else:
            loss_type = classify_driver_loss(exc, state)
            loss_source = "classified"
        co_records = getattr(campaign_factory, "co_tenancy_records", None)
        if current_target is not None and isinstance(co_records, list):
            current_co_tenancy = list(co_records[current_co_before:]) if current_co_before <= len(co_records) \
                else list(co_records)
        if current_unit is not None:
            unit_key = (current_unit["arm"], current_unit["node"], current_unit["instance_seed"])
            current_unit["campaign_id"] = canonical_campaign_key(
                current_unit.get("campaign_id")) or R.campaign_id(
                spec, current_unit["arm"], current_unit["node"], current_unit["instance_seed"])
            worker_records = getattr(campaign_factory, "worker_intervals", None)
            if isinstance(worker_records, list) and current_worker_before <= len(worker_records):
                worker_run_ids = [row.get("run_id") if isinstance(row, Mapping) else None
                                  for row in worker_records[current_worker_before:]]
            else:
                worker_run_ids = []
            ledger_ids: list[str] | None = []
            ledger_error: str | None = None
            if current_target is not None:
                ledger_path = current_target / "runs" / "campaign_ledger.jsonl"
                if ledger_path.is_file():
                    try:
                        ledger_rows = [json.loads(line) for line in
                                       ledger_path.read_text(encoding="utf-8").splitlines()
                                       if line.strip()]
                        ledger_ids = sorted(R._executed_run_ids(ledger_rows))
                    except (OSError, UnicodeError, json.JSONDecodeError):
                        ledger_ids = None
                        ledger_error = "campaign ledger is unreadable"
            current_audit_slice = (list(audit_co_tenancy_records[current_audit_before:])
                                   if current_audit_before <= len(audit_co_tenancy_records)
                                   else list(audit_co_tenancy_records))
            stop_audit_foreign = False
            stop_audit_error: str | None = None
            if audit_monitoring_enabled:
                stop_audit_foreign, stop_audit_error = inspect_stop_audit_slice(
                    current_audit_slice, node=current_unit["node"], arm=current_unit["arm"],
                    seed=current_unit["instance_seed"])
            if ledger_error is not None:
                unit_flag, unit_reason = False, ledger_error
            elif stop_audit_error is not None:
                unit_flag, unit_reason = False, stop_audit_error
            else:
                unit_flag, unit_reason = resolve_campaign_card_to_itself(
                    getattr(campaign_factory, "campaign_flags", None), unit_key,
                    co_tenancy_rows=current_co_tenancy, state=state,
                    ledger_run_ids=ledger_ids, worker_run_ids=worker_run_ids,
                    audit_foreign=stop_audit_foreign)
            current_unit["card_to_itself"] = unit_flag
            if unit_reason is not None:
                current_unit["card_to_itself_reason"] = unit_reason
        prior_losses_same_unit = sum(
            1 for info in attempt_info
            if current_unit is not None and
            info.get("failed_unit_id") == current_unit["campaign_id"])
        recovery_plan = production_loss_plan(
            loss_type, runtime, recovery_context={}, completed_campaigns=done,
            prior_losses_same_unit=prior_losses_same_unit,
            affected_unit=current_unit["campaign_id"] if current_unit is not None else None) \
            if loss_type else None
        recovery_info["new_campaign_ids"] = done[len(completed_ids):]
        stop_payload = {"schema": R.STOP_SCHEMA, "stage": STAGE, "classification": CLASSIFICATION,
                        "launch_id": spec.launch_id, "attempt": spec.attempt,
                        "paper_commit": spec.paper_commit, "harness_commit": spec.harness_commit,
                        "pins": dict(spec.pins), "note_sha256": note_digest,
                        "launch_binding_sha256": binding_sha256, "launch_spec_sha256": launch_digest,
                        "runtime_sha256": runtime_digest, "campaigns_done": done,
                        "campaign_provenance": campaign_provenance, "recovery": recovery_info,
                        "admissions": admissions, "audits": audits, "root_checks": root_checks,
                        "failed_unit": current_unit,
                        "failed_target": str(current_target) if current_target is not None else None,
                        "partial_co_tenancy": current_co_tenancy,
                        "co_tenancy": prior_completed_co_tenancy + list(
                            getattr(campaign_factory, "co_tenancy_records", [])),
                        "audit_monitoring": audit_monitoring_enabled,
                        "audit_co_tenancy": list(audit_co_tenancy_records),
                        "analysis_inputs": {"schema": "r1_d3c_production_analysis_inputs/v1",
                                            "campaigns": analysis_campaign_rows,
                                            "counts": {"total": len(analysis_campaign_rows),
                                                       "card_to_itself_false": sum(
                                                           1 for row in analysis_campaign_rows
                                                           if row["card_to_itself"] is False),
                                                       "card_to_itself_true": sum(
                                                           1 for row in analysis_campaign_rows
                                                           if row["card_to_itself"] is True)}},
                        "resource_classifications": list(state.get("resource_classifications", []))
                        if isinstance(state, dict) else [],
                        "proposer_renewal_chain": renewals,
                        "runtime_attestation": runtime_attestation,
                        "heartbeat_freeze_events": freeze_events,
                        "progress_records": progress_count,
                        "progress_chain_head": progress_chain_head,
                        "loss_type": loss_type, "loss_source": loss_source,
                        "structured_loss_evidence": structured_evidence,
                        "recovery_plan": recovery_plan,
                        "cleanup_errors": cleanup_errors,
                        "error": f"{type(exc).__name__}: {exc}"[:2000]}
        if not (out / "analysis-inputs.json").exists():
            T.write_json_once(out / "analysis-inputs.json", stop_payload["analysis_inputs"])
        if not (out / "STOP.json").exists():
            T.write_json_once(out / "STOP.json", stop_payload)
        T.seal(out)
        if isinstance(exc, ProductionStop):
            raise
        if isinstance(exc, (R.RunnerStop, R.D3CRunnerError)):
            raise ProductionStop(f"{type(exc).__name__}: {exc}") from exc
        raise ProductionStop(f"{type(exc).__name__}: {exc}") from exc
    finally:
        _restore_driver_signal_handlers(previous_signal_handlers)

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("note", "note-sha256", "binding", "binding-sha256", "launch", "launch-sha256",
                 "runtime", "out-root", "operator", "evidence", "reconcile-root", "harness-root"):
        parser.add_argument(f"--{name}", required=False)
    args = parser.parse_args(argv)
    if args.reconcile_root:
        required_reconcile = ("note", "note-sha256", "binding", "binding-sha256",
                              "launch", "launch-sha256", "operator", "evidence")
        if any(not getattr(args, name.replace("-", "_")) for name in required_reconcile):
            parser.error(
                "--reconcile-root requires --note, --note-sha256, --binding, --binding-sha256, "
                "--launch, --launch-sha256, --operator and --evidence")
        result = reconcile_production_attempt(
            args.reconcile_root, args.note, args.note_sha256, args.launch, args.launch_sha256,
            args.binding, args.binding_sha256, operator=args.operator, evidence=args.evidence,
            harness_root=args.harness_root)
        print(json.dumps(result, indent=1, sort_keys=True))
        return 0
    for name in ("note", "note-sha256", "binding", "binding-sha256", "launch", "runtime", "out-root"):
        if not getattr(args, name.replace("-", "_")):
            parser.error(f"--{name} is required")
    summary = run_production(args.note, args.note_sha256, args.launch, args.runtime, args.out_root,
                             binding_path=args.binding, binding_sha256=args.binding_sha256)
    print(json.dumps(summary, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())



