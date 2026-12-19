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
import ctypes
import fcntl
import hashlib
import http.client
import json
import math
import os
import re
import shutil
import shlex
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Callable, Mapping
from urllib.parse import urlparse
from urllib.request import urlopen

from r1.c3 import d3c_budget as B
from r1.c3 import d3c_control as CC
from r1.c3 import d3c_namespaces as N
from r1.c3 import d3c_outcome as O
from r1.c3 import d3c_placement as P
from r1.c3 import d3c_runner as R
from r1.c3 import d3c_tree as T
from r1.c3 import d3c_sidecar as DS
from r1.c3.d3_sidecar import SidecarLost, SidecarPinMismatch
from r1.c3.analysis_guard import refuse_sealed
from r1.c3.prior_model import Forecast

RUNTIME_SCHEMA = "d3c_smoke_runtime/v1"
SUMMARY_SCHEMA = "r1_d3c_smoke_summary/v1"
ADDENDUM_SCHEMA = "r1_d3c_launch_binding/v1"
FINAL_FIXTURE_SCHEMA = "d3c_final_fixture_receipt/v1"
MATCHED_SUITE_SCHEMA = "d3c_s2_matched_full_suite/v1"
PRIOR_ATTEMPTS_SCHEMA = "d3c_prior_attempts/v1"
PROPOSER_ATTESTATION_SCHEMA = "d3c_proposer_attestation/v1"
PROPOSER_ATTESTATION_MAX_AGE_S = 24 * 60 * 60
PROPOSER_ATTESTATION_FUTURE_SKEW_S = 5 * 60
# The real-sidecar fixture is the fixed E1 record at call 21, built offline from
# the record, the A2 constants sigma and the pinned A5 digest.  It is a separate
# receipt from the focused readiness evidence (which carries the call-20
# synthetic identity case), so the driver never compares unlike fixtures.
LAUNCH_FIXTURE_SCHEMA = "d3c_launch_fixture/v1"
LAUNCH_FIXTURE_IDENTITY_FIELDS = ("call_index", "record_sha256", "sigma_node", "model_digest")
LAUNCH_FIXTURE_DIGEST_FIELDS = ("features_bytes_sha256", "prompt_bytes_sha256",
                                "model_input_bytes_sha256", "cache_key")
LAUNCH_FIXTURE_KEYS = {"schema", "pass", *LAUNCH_FIXTURE_IDENTITY_FIELDS, *LAUNCH_FIXTURE_DIGEST_FIELDS}
FOCUSED_CHECK_KEYS = ("fixture", "feature_bytes", "noise_floor_import_closure", "t0_loop_identity", "audit_readiness")
FOCUSED_EVIDENCE_SCHEMA = "d3c_focused_check/v1"
FOCUSED_EXPECTED_TESTS = {
    "fixture": ("r1/tests/test_d3c_fixed_smoke_fixture.py", "r1/tests/test_d3c_per_call_integration.py"),
    "feature_bytes": ("r1/tests/test_d3c_c4_features.py",),
    "noise_floor_import_closure": (
        "tests/trackg/test_trackg_noise_floor.py::test_load_node_checks_the_pins",
        "tests/trackg/test_trackg_noise_floor.py::test_data_link_is_left_out_of_the_pin_and_the_data_manifest_is_checked"),
    "t0_loop_identity": (
        "tests/trackg/test_trackg_t0_identity.py::test_no_base_file_differs_and_no_t0_module_imports_trackg",
        "tests/trackg/test_trackg_t0_identity.py::test_normalisation_touches_only_the_documented_fields"),
    "audit_readiness": ("r1/tests/test_d3c_audit.py",),
}
NOTE_KEYS = {
    "approved", "stage", "classification", "signed_by", "signed_utc", "paper_commit",
    "harness_commit", "launch_spec_sha256", "independent_review_commit",
    "launch_id_and_fresh_attempt_root", "baseline_policy", "verify_seed_policy",
}
COMMIT = re.compile(r"[0-9a-f]{40}")
HEX = re.compile(r"[0-9a-f]{64}")
UTC = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")
PIN_SUPERSESSION_KEYS = frozenset({"sidecar", "worker_runtime", "harness_commit"})
PLAN_ROW = re.compile(r"R1-[A-Za-z0-9][A-Za-z0-9._-]*")
# The static fixture lane keeps its reviewed golden harness.  A recorded
# harness_commit supersession moves only the launch lane bound by the note.
STATIC_FIXTURE_HARNESS_COMMIT = "0af0a49c4bee598231ab6f2193d3e25a93838a9b"


class SmokeStop(RuntimeError):
    """A smoke STOP; preserve the scene and do not dispatch another unit."""


def _read_file_bytes(path: str | Path, label: str) -> bytes:
    path = Path(path)
    try:
        refuse_sealed(path)
    except RuntimeError as exc:
        raise SmokeStop(f"{label} is inside a sealed tree") from exc
    if path.is_symlink() or not path.is_file():
        raise SmokeStop(f"{label} is absent, not a regular file, or a symlink")
    try:
        return path.read_bytes()
    except OSError as exc:
        raise SmokeStop(f"cannot read {label}: {exc}") from exc


def _refuse_protected_runtime_path(path: str | Path, label: str, *, synthetic_fixture: bool = False) -> None:
    """Reject data/test/eval/label paths before any driver read.

    Code pins may legitimately live under ``r1/tests``; this stricter guard is
    for runtime data/artifact inputs, not source-file pins.  The one explicit
    exception is the reviewed synthetic D.3c fixture tree.
    """
    path = Path(path)
    try:
        refuse_sealed(path)
    except RuntimeError as exc:
        raise SmokeStop(f"{label} is inside a sealed tree") from exc
    protected = {"test", "tests", "eval", "evaluation", "label", "labels", "sealed", "r1_sealed"}
    parts = {part.casefold() for part in path.parts}
    parts.update(part.casefold() for part in path.resolve().parts)
    if parts & protected:
        repo = Path(__file__).resolve().parents[2]
        allowed = synthetic_fixture and "d3c_fixed_smoke" in parts and path.resolve().is_relative_to(repo)
        if not allowed:
            raise SmokeStop(f"{label} uses a protected test/evaluation/label path")


def _node_code_manifest(root: str | Path) -> tuple[str, dict[str, Any]]:
    """Hash every non-data node-kit file, including frozen code, without following data."""
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise SmokeStop("the staged node root is absent or a symlink")
    files: dict[str, dict[str, Any]] = {}
    dirs: list[str] = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        current = Path(dirpath)
        try:
            refuse_sealed(current)
        except RuntimeError as exc:
            raise SmokeStop("the staged node tree enters a sealed path") from exc
        kept = []
        for name in sorted(dirnames):
            if name in T.IGNORED_DIRS or (current == root and name == "data"):
                continue
            path = current / name
            if path.is_symlink():
                target = os.readlink(path)
                resolved = (path.parent / target).resolve()
                if os.path.isabs(target) or not str(resolved).startswith(str(root.resolve()) + os.sep):
                    raise SmokeStop(f"node-kit symlink escapes the code tree: {path.relative_to(root)}")
                files[path.relative_to(root).as_posix()] = {"type": "symlink", "target": target}
            else:
                kept.append(name)
        dirnames[:] = kept
        dirs.append(current.relative_to(root).as_posix())
        for name in sorted(filenames):
            if name.endswith(T.IGNORED_SUFFIXES):
                continue
            path = current / name
            rel = path.relative_to(root).as_posix()
            try:
                refuse_sealed(path)
            except RuntimeError as exc:
                raise SmokeStop("the staged node tree enters a sealed file") from exc
            if path.is_symlink():
                target = os.readlink(path)
                resolved = (path.parent / target).resolve()
                if os.path.isabs(target) or not str(resolved).startswith(str(root.resolve()) + os.sep):
                    raise SmokeStop(f"node-kit symlink escapes the code tree: {rel}")
                files[rel] = {"type": "symlink", "target": target}
            elif path.is_file():
                data = path.read_bytes()
                files[rel] = {"type": "file", "sha256": hashlib.sha256(data).hexdigest(), "size": len(data)}
            else:
                raise SmokeStop(f"node-kit contains a special file: {rel}")
    manifest = {"schema": T.SCHEMA, "files": files, "dirs": sorted(set(dirs))}
    digest = hashlib.sha256(json.dumps(manifest, sort_keys=True, separators=(",", ":"),
                                       allow_nan=False).encode()).hexdigest()
    return digest, manifest


def _validate_staged_node_tree(runtime: Mapping[str, Any]) -> None:
    root = Path(runtime["node_dir"])
    data = root / "data"
    if not data.is_symlink():
        raise SmokeStop("the staged FMNIST tree must keep data as an external symlink, not materialized bytes")
    target = data.resolve()
    if not target.is_dir() or target.is_relative_to(root.resolve()):
        raise SmokeStop("the FMNIST data symlink must resolve to an external dataset directory")
    _node_code_manifest(root)


def _copy_smoke_code_tree(src: str | Path, dst: str | Path) -> tuple[str, dict[str, Any]]:
    """C5 snapshot copier that omits the external data link and never reads its target."""
    src = Path(src)
    def ignore(directory, names):
        ignored = {name for name in names if name in T.IGNORED_DIRS or name.endswith(T.IGNORED_SUFFIXES)}
        if Path(directory) == src:
            ignored.add("data")
        return ignored
    with tempfile.TemporaryDirectory(prefix="d3c-code-snapshot-") as temporary:
        filtered = Path(temporary) / "tree"
        shutil.copytree(src, filtered, symlinks=True, ignore=ignore)
        return T.copy_tree(filtered, dst)


def _relative_pids(root_pid: int) -> set[int]:
    """Current process plus its ancestors and descendants, from read-only /proc metadata."""
    ppid: dict[int, int] = {}
    try:
        entries = list(Path("/proc").iterdir())
    except OSError as exc:
        raise SmokeStop(f"cannot read process metadata: {exc}") from exc
    for entry in entries:
        if not entry.name.isdigit():
            continue
        try:
            stat = (entry / "stat").read_text()
            fields = stat[stat.rfind(")") + 2:].split()
            ppid[int(entry.name)] = int(fields[1])
        except (OSError, ValueError, IndexError):
            continue
    relatives = {root_pid}
    for pid in list(ppid):
        if pid in relatives:
            continue
        parent = ppid.get(pid)
        if parent in relatives:
            relatives.add(pid)
    for pid in list(relatives):
        parent = ppid.get(pid)
        while parent in ppid and parent not in relatives:
            relatives.add(parent)
            parent = ppid.get(parent)
    changed = True
    while changed:
        changed = False
        for pid, parent in ppid.items():
            if parent in relatives and pid not in relatives:
                relatives.add(pid)
                changed = True
    return relatives


def _validate_proposer_attestation(runtime: Mapping[str, Any], spec: R.LaunchSpec,
                                   identity: Mapping[str, Any], *, not_before: str | None = None) -> dict[str, Any]:
    receipt = _json_pin(runtime["proposer_attestation_path"], runtime["proposer_attestation_sha256"],
                        "proposer host/GPU/lease attestation")
    keys = {"schema", "host", "gpu_uuid", "gpu_model", "base_url", "lease_path", "lease_held", "pid",
            "model_file_sha256", "server_build_sha256", "observed_utc"}
    if set(receipt) != keys or receipt.get("schema") != PROPOSER_ATTESTATION_SCHEMA or \
            receipt.get("host") != "TASL-7" or \
            receipt.get("gpu_model") != spec.gpu_models[N.SMOKE_NODE] or \
            receipt.get("gpu_uuid") == spec.worker["gpu_uuid"] or \
            receipt.get("base_url") != runtime["proposer"]["base_url"] or \
            not re.fullmatch(r"(GPU|MIG)-[0-9A-Za-z][0-9A-Za-z/\-]{7,}", str(receipt.get("gpu_uuid", ""))) or \
            not isinstance(receipt.get("lease_path"), str) or not receipt["lease_path"] or \
            receipt.get("lease_held") is not True or type(receipt.get("pid")) is not int or receipt["pid"] <= 0 or \
            receipt.get("model_file_sha256") != identity["model_file_sha256"] or \
            receipt.get("server_build_sha256") != identity["server_build_sha256"] or \
            not UTC.fullmatch(str(receipt.get("observed_utc", ""))) or \
            (not_before is not None and receipt["observed_utc"] < not_before):
        raise SmokeStop("the proposer host/GPU/lease attestation is incomplete, stale, or binds another identity")
    try:
        observed = datetime.strptime(receipt["observed_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError as exc:
        raise SmokeStop("the proposer attestation timestamp is invalid") from exc
    age = (datetime.now(timezone.utc) - observed).total_seconds()
    if age > PROPOSER_ATTESTATION_MAX_AGE_S or age < -PROPOSER_ATTESTATION_FUTURE_SKEW_S:
        raise SmokeStop("the proposer attestation is older than 24 hours or from the future")
    return dict(receipt)


def _validate_live_proposer(runtime: Mapping[str, Any], spec: R.LaunchSpec) -> dict[str, Any]:
    identity = _json_pin(runtime["proposer_identity_path"], runtime["proposer_identity_sha256"],
                         "proposer identity")
    attestation = _validate_proposer_attestation(runtime, spec, identity)
    base = runtime["proposer"]["base_url"].rstrip("/")
    parsed = urlparse(base)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise SmokeStop("the live proposer base URL is malformed")
    health_url = f"{parsed.scheme}://{parsed.netloc}/health"
    try:
        with urlopen(health_url, timeout=30) as response:
            health = json.loads(response.read().decode("utf-8"))
        with urlopen(base + "/models", timeout=30) as response:
            models = json.loads(response.read().decode("utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise SmokeStop(f"the live proposer health/model preflight failed: {exc}") from exc
    if not isinstance(health, dict) or health.get("status") != "ok":
        raise SmokeStop("the live proposer health response is not ready")
    if health.get("pid") != attestation["pid"] or health.get("gpu_uuid") != attestation["gpu_uuid"] or \
            health.get("lease_path") != attestation["lease_path"]:
        raise SmokeStop("the live proposer health identity differs from the signed host/GPU/lease attestation")
    ids = [row.get("id") for row in models.get("data", []) if isinstance(row, dict)] if isinstance(models, dict) else []
    if identity["model"] not in ids:
        raise SmokeStop("the live proposer does not expose the pinned model id")
    return {"health": "ok", "model": identity["model"], "base_url": base,
            "host_attestation": attestation}


def _read_authority_bytes(path: str | Path, label: str, *, synthetic_fixture: bool = False) -> bytes:
    _refuse_protected_runtime_path(path, label, synthetic_fixture=synthetic_fixture)
    return _read_file_bytes(path, label)


def sha256_file(path: str | Path) -> str:
    return hashlib.sha256(_read_file_bytes(path, "launch input")).hexdigest()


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
    raw = _read_authority_bytes(path, "signed note")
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
    # The signed draft deliberately leaves launch-bound fields unresolved; the
    # note-hash-bound addendum fills them after the author signs.
    for key in ("launch_spec_sha256", "independent_review_commit", "launch_id_and_fresh_attempt_root"):
        if fields[key] == "<pin>":
            continue
        if not fields[key] or "<" in fields[key] or ">" in fields[key]:
            raise SmokeStop(f"the signed note has an unresolved {key}")
    if fields["launch_spec_sha256"] != "<pin>" and not HEX.fullmatch(fields["launch_spec_sha256"]):
        raise SmokeStop("the signed note has an invalid launch_spec_sha256")
    if fields["independent_review_commit"] != "<pin>" and not COMMIT.fullmatch(fields["independent_review_commit"]):
        raise SmokeStop("the signed note has an invalid independent_review_commit")
    if fields["baseline_policy"] != "counted_in_w" or fields["verify_seed_policy"] != "per_call":
        raise SmokeStop("the signed note does not bind the author-selected D.3c policies")
    return fields, digest


ADDENDUM_KEYS = {
    "schema", "note_sha256", "launch_spec_sha256", "independent_review_commit",
    "launch_id_and_fresh_attempt_root", "driver_sha256", "final_fixture_receipt_path",
    "final_fixture_receipt_sha256", "matched_suite_receipt_path", "matched_suite_receipt_sha256",
    "launch_fixture_receipt_path", "launch_fixture_receipt_sha256",
    "prior_attempts_path", "prior_attempts_sha256", "paper_file_pins_sha256", "harness_file_pins_sha256",
    "snapshot_policy_path", "snapshot_policy_sha256", "pin_supersessions",
}


def _pin_supersessions(raw: Any) -> dict[str, list[dict[str, str]]]:
    """Validate the addendum's explicit pin-supersession chains.

    Each key maps to a transition object or a non-empty ordered list of
    transition objects forming one linear chain
    (row[i].to_sha256 == row[i+1].from_sha256).  _check_pin_supersessions
    verifies that the final to_sha256 equals the launch spec value.
    """
    if not isinstance(raw, dict):
        raise SmokeStop("the launch-binding addendum pin_supersessions must be an object")
    supersessions: dict[str, list[dict[str, str]]] = {}
    for key, value in raw.items():
        if not isinstance(key, str) or not key or key.strip() != key:
            raise SmokeStop("a pin_supersessions key is malformed")
        if key not in PIN_SUPERSESSION_KEYS:
            raise SmokeStop(f"pin_supersessions key is not in the coded allowlist: {key}")
        rows = [value] if isinstance(value, dict) else value
        if not isinstance(rows, list) or not rows:
            raise SmokeStop(f"pin_supersessions[{key}] must be a transition object or a non-empty chain")
        pattern = COMMIT if key == "harness_commit" else HEX
        chain: list[dict[str, str]] = []
        for row in rows:
            if not isinstance(row, dict) or set(row) != {"from_sha256", "to_sha256", "plan_row"}:
                raise SmokeStop(f"pin_supersessions[{key}] must use exactly from_sha256, to_sha256 and plan_row")
            if not pattern.fullmatch(str(row["from_sha256"])) or not pattern.fullmatch(str(row["to_sha256"])):
                raise SmokeStop(f"pin_supersessions[{key}] has an invalid sha256")
            if not isinstance(row["plan_row"], str) or not PLAN_ROW.fullmatch(row["plan_row"]):
                raise SmokeStop(f"pin_supersessions[{key}] has an empty or malformed plan_row")
            if row["from_sha256"] == row["to_sha256"]:
                raise SmokeStop(f"pin_supersessions[{key}] has a no-op transition")
            chain.append({"from_sha256": row["from_sha256"], "to_sha256": row["to_sha256"],
                          "plan_row": row["plan_row"]})
        for previous, current in zip(chain, chain[1:]):
            if current["from_sha256"] != previous["to_sha256"]:
                raise SmokeStop(f"pin_supersessions[{key}] is not a single linear chain (gap or branch)")
        if len({row["from_sha256"] for row in chain} | {row["to_sha256"] for row in chain}) != len(chain) + 1:
            raise SmokeStop(f"pin_supersessions[{key}] is not a simple linear chain")
        supersessions[key] = chain
    return supersessions


def effective_harness_commit(note: Mapping[str, str], addendum: Mapping[str, Any], *,
                             harness_root: str | Path | None = None) -> str:
    """Resolve the launch harness from the signed note and the addendum.

    The note's harness is used unless the addendum's pin_supersessions records a
    harness_commit chain from that exact note commit to descendants in the
    runtime harness checkout.  The plan_row of every link must be a published
    R1-... row id.
    """
    base = str(note.get("harness_commit", ""))
    if not COMMIT.fullmatch(base):
        raise SmokeStop("the signed note has an invalid harness_commit")
    supersessions = _pin_supersessions((addendum or {}).get("pin_supersessions", {}))
    chain = supersessions.get("harness_commit")
    if chain is None:
        return base
    if chain[0]["from_sha256"] != base:
        raise SmokeStop(
            "pin_supersessions[harness_commit] from_sha256 differs from the signed note harness commit")
    if harness_root is None:
        raise SmokeStop("a harness_commit supersession requires the harness checkout to verify ancestry")
    for row in chain:
        try:
            subprocess.check_call(
                ["git", "-C", str(harness_root), "merge-base", "--is-ancestor",
                 row["from_sha256"], row["to_sha256"]],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except (OSError, subprocess.CalledProcessError) as exc:
            raise SmokeStop("the new harness commit is not a descendant of the superseded harness commit") from exc
    return chain[-1]["to_sha256"]


def _check_pin_supersessions(supersessions: Mapping[str, list[Mapping[str, str]]],
                             spec: R.LaunchSpec) -> None:
    for key, value in supersessions.items():
        chain = value if isinstance(value, list) else [value]
        if key == "harness_commit":
            if chain[-1]["to_sha256"] != spec.harness_commit:
                raise SmokeStop(
                    "pin_supersessions[harness_commit] to_sha256 differs from the launch spec harness commit")
            continue
        if key not in spec.pins:
            raise SmokeStop(f"pin_supersessions names a pin absent from the launch spec: {key}")
        if chain[-1]["to_sha256"] != spec.pins[key]:
            raise SmokeStop(f"pin_supersessions[{key}] to_sha256 differs from the launch spec pin")


def _require_prior_pins(prior: Any, pins: Mapping[str, str],
                        supersessions: Mapping[str, list[Mapping[str, str]]]) -> None:
    """A prior record's pins may differ only where the addendum records the chain."""
    if not isinstance(prior, dict) or set(prior) != set(pins):
        raise SmokeStop("a prior record pins mapping does not cover exactly the launch pins")
    for key, expected in pins.items():
        if prior[key] == expected:
            continue
        value = supersessions.get(key)
        if value is None:
            raise SmokeStop(f"a prior pin {key} differs without a recorded supersession")
        chain = value if isinstance(value, list) else [value]
        if prior[key] not in {row["from_sha256"] for row in chain}:
            raise SmokeStop(f"a prior pin {key} differs from the recorded supersession from_sha256 chain")
        if expected != chain[-1]["to_sha256"]:
            raise SmokeStop(f"the launch pin {key} differs from the recorded supersession to_sha256")


def load_launch_binding(path: str | Path, expected_sha256: str, note_sha256: str) -> dict[str, Any]:
    path = Path(path)
    raw = _read_authority_bytes(path, "launch-binding addendum")
    digest = hashlib.sha256(raw).hexdigest()
    if digest != expected_sha256:
        raise SmokeStop("the launch-binding addendum SHA-256 differs from the launch input")
    try:
        text = raw.decode("utf-8")
        payload = json.loads("\n".join(_fenced_blocks(text)[-1]))
    except (UnicodeError, json.JSONDecodeError, IndexError) as exc:
        raise SmokeStop(f"the launch-binding addendum is invalid: {exc}") from exc
    if not isinstance(payload, dict) or set(payload) != ADDENDUM_KEYS or payload.get("schema") != ADDENDUM_SCHEMA:
        raise SmokeStop(f"the launch-binding addendum must use exactly {ADDENDUM_SCHEMA} and {sorted(ADDENDUM_KEYS)}")
    if payload["note_sha256"] != note_sha256:
        raise SmokeStop("the launch-binding addendum binds another signed note")
    for key in ("launch_spec_sha256", "driver_sha256", "final_fixture_receipt_sha256",
                "matched_suite_receipt_sha256", "launch_fixture_receipt_sha256",
                "prior_attempts_sha256", "paper_file_pins_sha256",
                "harness_file_pins_sha256", "snapshot_policy_sha256"):
        if not HEX.fullmatch(str(payload[key])):
            raise SmokeStop(f"the launch-binding addendum has an invalid {key}")
    _pin_supersessions(payload["pin_supersessions"])
    if not COMMIT.fullmatch(str(payload["independent_review_commit"])):
        raise SmokeStop("the launch-binding addendum has an invalid independent review commit")
    if not payload["launch_id_and_fresh_attempt_root"] or \
            not payload["final_fixture_receipt_path"] or not payload["matched_suite_receipt_path"] or \
            not payload["launch_fixture_receipt_path"] or \
            not payload["prior_attempts_path"] or not payload["snapshot_policy_path"]:
        raise SmokeStop("the launch-binding addendum has an empty launch/fixture/suite/attempt/snapshot binding")
    return payload


def load_runtime(path: str | Path, expected_sha256: str) -> tuple[dict[str, Any], str]:
    path = Path(path)
    raw = _read_authority_bytes(path, "smoke runtime")
    digest = hashlib.sha256(raw).hexdigest()
    if digest != expected_sha256:
        raise SmokeStop("the smoke runtime SHA-256 differs from the launch spec")
    try:
        runtime = json.loads(raw.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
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


def _json_pin(path: str | Path, expected: str, label: str) -> dict[str, Any]:
    raw = _read_authority_bytes(path, label)
    if hashlib.sha256(raw).hexdigest() != expected:
        raise SmokeStop(f"{label} differs from its launch-spec pin")
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise SmokeStop(f"{label} is not valid JSON") from exc
    if not isinstance(payload, dict):
        raise SmokeStop(f"{label} must be a JSON object")
    return payload


def _validate_final_fixture_receipt(binding: Mapping[str, str], spec: R.LaunchSpec) -> None:
    receipt = _json_pin(binding["final_fixture_receipt_path"], binding["final_fixture_receipt_sha256"],
                        "final fixture receipt")
    required = {"schema", "pass", "harness_commit", "candidate_commit", "candidate_tree",
                "protected_partition_reads", "pytest_passed", "pytest_skipped", "distinct_verify_pairs",
                "static_verify_seeds", "static_worker_runs", "per_call_verify_seeds",
                "per_call_worker_runs", "per_call_provider_calls"}
    if required - set(receipt) or receipt.get("schema") != FINAL_FIXTURE_SCHEMA or receipt.get("pass") is not True:
        raise SmokeStop("the final fixture receipt is incomplete or not PASS")
    if receipt.get("harness_commit") != spec.harness_commit or \
            receipt.get("candidate_commit") != spec.paper_commit or \
            not COMMIT.fullmatch(str(receipt.get("candidate_commit", ""))) or \
            not (COMMIT.fullmatch(str(receipt.get("candidate_tree", ""))) or
                 HEX.fullmatch(str(receipt.get("candidate_tree", "")))):
        raise SmokeStop("the final fixture receipt binds another harness or candidate")
    repo = Path(__file__).resolve().parents[2]
    try:
        spec_tree = subprocess.check_output(
            ["git", "-C", str(repo), "rev-parse", f"{spec.paper_commit}^{{tree}}"], text=True).strip()
        candidate_tree = subprocess.check_output(
            ["git", "-C", str(repo), "rev-parse", f"{receipt['candidate_commit']}^{{tree}}"],
            text=True).strip()
    except subprocess.CalledProcessError as exc:
        raise SmokeStop("the final fixture candidate commit is not available") from exc
    if candidate_tree != spec_tree or candidate_tree != receipt["candidate_tree"]:
        raise SmokeStop("the final fixture candidate tree does not match the signed launch tree")
    if receipt.get("protected_partition_reads") != 0 or receipt.get("pytest_skipped") != 0 or \
            type(receipt.get("pytest_passed")) is not int or receipt["pytest_passed"] < 2 or \
            receipt.get("distinct_verify_pairs") is not True:
        raise SmokeStop("the final fixture receipt lacks the required no-skip, no-protected-read evidence")
    if receipt.get("static_verify_seeds") != [201, 202] or receipt.get("static_worker_runs") != 6 or \
            receipt.get("per_call_verify_seeds") != [[79203, 79204], [79205, 79206]] or \
            receipt.get("per_call_worker_runs") != 11 or \
            not isinstance(receipt.get("per_call_provider_calls"), list) or \
            [(row.get("call_index"), row.get("instance_seed")) for row in receipt.get("per_call_provider_calls", [])
             if isinstance(row, dict)] != [(2, 79001), (3, 79001)]:
        raise SmokeStop("the final fixture receipt does not cover the reviewed static and two-pair per-call paths")
    _git_ancestor(receipt["candidate_commit"], spec.paper_commit)


def _validate_launch_fixture_receipt(binding: Mapping[str, str], runtime: Mapping[str, Any],
                                     spec: R.LaunchSpec) -> dict[str, Any]:
    """Load the offline receipt for the real-sidecar fixture (no sidecar involved)."""
    receipt = _json_pin(binding["launch_fixture_receipt_path"], binding["launch_fixture_receipt_sha256"],
                        "launch fixture receipt")
    if set(receipt) != LAUNCH_FIXTURE_KEYS or receipt.get("schema") != LAUNCH_FIXTURE_SCHEMA or \
            receipt.get("pass") is not True:
        raise SmokeStop(f"the launch fixture receipt must use exactly {LAUNCH_FIXTURE_SCHEMA} "
                        f"and {sorted(LAUNCH_FIXTURE_KEYS)}")
    if type(receipt["call_index"]) is not int or receipt["call_index"] < 1:
        raise SmokeStop("the launch fixture receipt has an invalid call index")
    if isinstance(receipt["sigma_node"], bool) or not isinstance(receipt["sigma_node"], (int, float)) or \
            not math.isfinite(float(receipt["sigma_node"])) or float(receipt["sigma_node"]) <= 0:
        raise SmokeStop("the launch fixture receipt has an invalid sigma")
    for key in ("record_sha256", *LAUNCH_FIXTURE_DIGEST_FIELDS):
        if not HEX.fullmatch(str(receipt[key])):
            raise SmokeStop(f"the launch fixture receipt has an invalid {key}")
    if receipt["model_digest"] != spec.pins["a5_model"]:
        raise SmokeStop("the launch fixture receipt binds another A5 model digest")
    if receipt["record_sha256"] != runtime["fixture_e1_record_sha256"]:
        raise SmokeStop("the launch fixture receipt binds another fixed E1 record")
    return receipt


def _check_launch_fixture(real: Mapping[str, Any], expected: Mapping[str, Any]) -> None:
    """Identity first, then the four byte digests; both are strict equality."""
    for field in LAUNCH_FIXTURE_IDENTITY_FIELDS:
        if real.get(field) != expected.get(field):
            raise SmokeStop(
                f"the real sidecar fixture identity differs at {field}: "
                f"launch receipt {expected.get(field)!r}, live {real.get(field)!r}")
    for field in LAUNCH_FIXTURE_DIGEST_FIELDS:
        if real.get(field) != expected.get(field):
            raise SmokeStop(f"the real sidecar fixture {field} differs from the launch fixture receipt")


def _validate_matched_suite_receipt(binding: Mapping[str, str], note: Mapping[str, str],
                                    spec: R.LaunchSpec, *,
                                    harness_root: str | Path | None = None) -> dict[str, dict[str, Any]]:
    launch_harness = effective_harness_commit(note, binding, harness_root=harness_root)
    if launch_harness != spec.harness_commit:
        raise SmokeStop("the launch spec harness commit differs from the effective signed harness commit")
    receipt = _json_pin(binding["matched_suite_receipt_path"], binding["matched_suite_receipt_sha256"],
                        "matched full-suite receipt")
    if receipt.get("schema") != MATCHED_SUITE_SCHEMA or receipt.get("zero_new_failures") is not True or \
            receipt.get("new_failure_error_ids") != []:
        raise SmokeStop("the matched full-suite receipt is not a zero-new-failure PASS")
    if receipt.get("base_commit") != note["paper_commit"] or receipt.get("tip_commit") != spec.paper_commit:
        raise SmokeStop("the matched full-suite receipt binds another base or tip")
    if not isinstance(receipt.get("base"), dict) or not isinstance(receipt.get("tip"), dict):
        raise SmokeStop("the matched full-suite receipt lacks the two suite summaries")
    try:
        command = shlex.split(str(receipt.get("command", "")))
    except ValueError as exc:
        raise SmokeStop("the matched full-suite command is malformed") from exc
    expected_command = ["python", "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rfE",
                        "--continue-on-collection-errors", "r1/tests"]
    if command != expected_command:
        raise SmokeStop("the matched full-suite receipt is not the exact required serial r1/tests command")
    focused = receipt.get("focused_checks")
    if not isinstance(focused, dict) or set(focused) != set(FOCUSED_CHECK_KEYS):
        raise SmokeStop("the matched full-suite receipt lacks a required focused readiness check")
    focused_outputs: dict[str, dict[str, Any]] = {}
    for key, row in focused.items():
        if not isinstance(row, dict) or row.get("pass") is not True or \
                not isinstance(row.get("evidence_path"), str) or not row["evidence_path"] or \
                not HEX.fullmatch(str(row.get("evidence_sha256", ""))):
            raise SmokeStop(f"the focused {key} receipt is incomplete")
        evidence = _json_pin(row["evidence_path"], row["evidence_sha256"], f"focused {key} evidence")
        if evidence.get("schema") != FOCUSED_EVIDENCE_SCHEMA or evidence.get("check") != key or \
                evidence.get("pass") is not True or (key != "fixture" and
                (not isinstance(evidence.get("command"), str) or not evidence["command"])):
            raise SmokeStop(f"the focused {key} evidence does not match its receipt")
        if key == "fixture":
            lanes = evidence.get("lanes")
            if not isinstance(lanes, list) or len(lanes) != 2 or [lane.get("name") for lane in lanes if isinstance(lane, dict)] != ["static", "launch"]:
                raise SmokeStop("the focused fixture evidence must contain separate static and launch lanes")
            lane_contracts = {
                "static": (STATIC_FIXTURE_HARNESS_COMMIT,
                           ("r1/tests/test_d3c_fixed_smoke_fixture.py",), 5),
                "launch": (launch_harness,
                           ("r1/tests/test_d3c_per_call_integration.py",), 1),
            }
            for lane in lanes:
                harness_commit, tests, expected_passed = lane_contracts[lane["name"]]
                expected_argv = ["-m", "pytest", "-q", "-p", "no:cacheprovider", "-rfE", *tests]
                if not isinstance(lane.get("command"), str):
                    raise SmokeStop("a fixture lane command is malformed")
                try:
                    argv = shlex.split(lane["command"])
                except (KeyError, ValueError) as exc:
                    raise SmokeStop("a fixture lane command is malformed") from exc
                if len(argv) != len(expected_argv) + 1 or Path(argv[0]).name not in {"python", "python3", "python3.11", "python3.12", "python3.13"} or \
                        argv[1:] != expected_argv or lane.get("harness_commit") != harness_commit or \
                        lane.get("pass") is not True or lane.get("skipped") != 0 or \
                        type(lane.get("passed")) is not int or lane["passed"] != expected_passed or \
                        not isinstance(lane.get("log_path"), str) or not HEX.fullmatch(str(lane.get("log_sha256", ""))):
                    raise SmokeStop("a fixture lane does not bind its exact command, harness, or no-skip result")
                log_raw = _read_authority_bytes(lane["log_path"], f"fixture {lane['name']} log")
                if hashlib.sha256(log_raw).hexdigest() != lane["log_sha256"]:
                    raise SmokeStop("a fixture lane log hash does not verify")
                try:
                    lines = log_raw.decode("utf-8").splitlines()
                except UnicodeError as exc:
                    raise SmokeStop("a fixture lane log is not UTF-8") from exc
                match = re.fullmatch(r"(\d+) passed in [0-9.]+s", lines[-1].strip()) if lines else None
                if match is None or int(match.group(1)) != expected_passed:
                    raise SmokeStop("a fixture lane log is not the expected no-skip PASS")
        else:
            try:
                argv = shlex.split(evidence["command"])
            except ValueError as exc:
                raise SmokeStop(f"the focused {key} command is malformed") from exc
            expected_argv = ["-m", "pytest", "-q", "-p", "no:cacheprovider", "-rfE",
                             *FOCUSED_EXPECTED_TESTS[key]]
            if len(argv) != len(expected_argv) + 1 or Path(argv[0]).name not in {"python", "python3", "python3.11", "python3.12", "python3.13"} or \
                    argv[1:] != expected_argv:
                raise SmokeStop(f"the focused {key} command is not the exact required pytest invocation")
        outputs = evidence.get("outputs")
        if not isinstance(outputs, dict):
            raise SmokeStop(f"the focused {key} evidence lacks outputs")
        if key == "fixture":
            if outputs.get("static_verify_seeds") != [201, 202] or \
                    outputs.get("per_call_verify_seeds") != [[79203, 79204], [79205, 79206]] or \
                    outputs.get("distinct_verify_pairs") is not True or \
                    outputs.get("static_harness_commit") != STATIC_FIXTURE_HARNESS_COMMIT or \
                    outputs.get("launch_harness_commit") != launch_harness or \
                    outputs.get("skipped") != 0:
                raise SmokeStop("the focused fixture evidence lacks the reviewed verify coverage")
        elif key == "feature_bytes":
            for field in ("features_bytes_sha256", "prompt_bytes_sha256", "model_input_bytes_sha256", "cache_key"):
                if not HEX.fullmatch(str(outputs.get(field, ""))):
                    raise SmokeStop("the focused feature-byte evidence lacks a digest")
            if outputs.get("call_indices") != [20, 21, 79, 80] or outputs.get("tokenizer_scope") != "host":
                raise SmokeStop("the focused feature-byte evidence lacks the 80-call host-tokenizer checks")
        elif key == "noise_floor_import_closure":
            if not isinstance(outputs.get("import_closure_files"), list) or not outputs["import_closure_files"] or \
                    not HEX.fullmatch(str(outputs.get("noise_floor_bytes_sha256", ""))):
                raise SmokeStop("the focused noise-floor evidence lacks its import-closure digest")
        elif key == "t0_loop_identity":
            if outputs.get("t0_identity_pass") is not True or \
                    type(outputs.get("t0_files_checked")) is not int or outputs["t0_files_checked"] <= 0:
                raise SmokeStop("the focused T0 identity evidence is incomplete")
        elif key == "audit_readiness":
            if outputs.get("audit_readiness_pass") is not True or outputs.get("protected_partition_reads") != 0:
                raise SmokeStop("the focused audit-readiness evidence is incomplete")
        focused_outputs[key] = outputs
    base_ids, tip_ids = receipt.get("base_failure_error_ids"), receipt.get("tip_failure_error_ids")
    if not isinstance(base_ids, list) or not isinstance(tip_ids, list) or \
            any(not isinstance(value, str) for value in base_ids + tip_ids):
        raise SmokeStop("the matched full-suite receipt lacks FAILED/ERROR id lists")
    if set(tip_ids) - set(base_ids):
        raise SmokeStop("the matched full-suite receipt has new FAILED/ERROR ids despite its flag")
    for label, ids in (("base", base_ids), ("tip", tip_ids)):
        counts = receipt[label]
        if type(counts.get("failed")) is not int or type(counts.get("errors")) is not int or \
                counts["failed"] + counts["errors"] != len(set(ids)):
            raise SmokeStop(f"the matched full-suite {label} counts do not reconcile with its id list")
    return focused_outputs


def _validate_prior_attempts(binding: Mapping[str, Any], spec: R.LaunchSpec, out_root: Path, *,
                             note: Mapping[str, str], harness_root: Path | str | None = None) -> dict[str, Any]:
    receipt = _json_pin(binding["prior_attempts_path"], binding["prior_attempts_sha256"], "prior attempts receipt")
    supersessions = _pin_supersessions(binding.get("pin_supersessions", {}))
    effective_harness = effective_harness_commit(note, binding, harness_root=harness_root)
    if effective_harness != spec.harness_commit:
        raise SmokeStop("the launch spec harness commit differs from the effective signed harness commit")
    _check_pin_supersessions(supersessions, spec)
    harness_supersession = supersessions.get("harness_commit")
    seen_harness = {row["from_sha256"] for row in harness_supersession} if harness_supersession else set()

    def prior_harness_ok(actual: Any) -> None:
        if actual == effective_harness:
            return
        if actual in seen_harness:
            return
        raise SmokeStop("a prior attempt harness commit is neither the launch harness nor a recorded supersession")
    if receipt.get("schema") != PRIOR_ATTEMPTS_SCHEMA or receipt.get("current_attempt") != spec.attempt or \
            not isinstance(receipt.get("attempts"), list):
        raise SmokeStop("the prior-attempts receipt has the wrong schema or current attempt")
    attempts = receipt["attempts"]
    if any(not isinstance(row, dict) for row in attempts) or \
            [row.get("attempt") for row in attempts] != list(range(1, spec.attempt)):
        raise SmokeStop("the prior-attempts receipt does not cover every earlier attempt in order")
    if any(not isinstance(row.get("root"), str) or not row["root"] for row in attempts):
        raise SmokeStop("a prior-attempts receipt row has a malformed root")
    roots = [Path(row["root"]).resolve() for row in attempts]
    if len(set(roots)) != len(roots):
        raise SmokeStop("the prior-attempts receipt repeats a root")
    expected_units = [(arm, node, seed) for arm in spec.arms for node in spec.nodes
                      for seed in spec.instance_seeds[node]]
    expected_campaigns = [R.campaign_id(spec, arm, node, seed) for arm, node, seed in expected_units]
    expected_by_id = dict(zip(expected_campaigns, expected_units))
    for row in attempts:
        if set(row) != {"attempt", "launch_id", "root", "paper_commit", "seal_sha256", "worker_host",
                        "worker_gpu_uuid", "gpu_model"} or \
                row["launch_id"] != spec.launch_id or \
                not isinstance(row["launch_id"], str) or not row["launch_id"] or \
                not isinstance(row["root"], str) or not row["root"] or \
                not COMMIT.fullmatch(str(row["paper_commit"])) or \
                not HEX.fullmatch(str(row["seal_sha256"])) or Path(row["root"]).resolve() == out_root.resolve() or \
                row["worker_host"] != spec.worker["host"] or row["worker_gpu_uuid"] != spec.worker["gpu_uuid"] or \
                row["gpu_model"] != spec.gpu_models[N.SMOKE_NODE]:
            raise SmokeStop("a prior-attempts receipt row is incomplete, aliases the current root, or changes hardware class")
        # Earlier attempts may have run on an ancestor of the launch commit: the
        # driver pin itself is superseded by the addendum, so a prior attempt need
        # not carry the launch commit's tree, only a commit in its history.
        try:
            _git_ancestor(row["paper_commit"], spec.paper_commit)
        except SmokeStop as exc:
            raise SmokeStop("a prior-attempts receipt paper commit is not an ancestor of the launch commit") from exc
        prior_root = Path(row["root"])
        seal = prior_root / "SHA256SUMS"
        seal_raw = _read_authority_bytes(seal, "prior attempt seal")
        if hashlib.sha256(seal_raw).hexdigest() != row["seal_sha256"]:
            raise SmokeStop("a prior-attempts receipt seal hash does not match the preserved attempt")
        try:
            seal_text = seal_raw.decode("utf-8")
        except UnicodeError as exc:
            raise SmokeStop("a prior-attempts seal is not UTF-8") from exc
        for line in seal_text.splitlines():
            if "  " not in line:
                raise SmokeStop("a prior-attempts seal is malformed")
            rel = line.split("  ", 1)[1]
            if "data" in {part.casefold() for part in Path(rel).parts}:
                raise SmokeStop("a prior-attempts seal contains a protected data path")
        terminal = "STOP.json" if any(line.rstrip().endswith("  STOP.json") for line in seal_text.splitlines()) else \
            "smoke-summary.json" if any(line.rstrip().endswith("  smoke-summary.json") for line in seal_text.splitlines()) else None
        if terminal is None:
            raise SmokeStop("a prior-attempts seal does not contain a valid terminal record")
        try:
            T.verify_seal(prior_root, required=(terminal,))
        except Exception as exc:
            raise SmokeStop(f"a prior-attempts seal does not verify: {exc}") from exc
        try:
            terminal_payload = json.loads(_read_authority_bytes(prior_root / terminal,
                                                                "prior attempt terminal record"))
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise SmokeStop("a prior terminal record is not valid JSON") from exc
        if not isinstance(terminal_payload, dict):
            raise SmokeStop("a prior terminal record must be a JSON object")
        if terminal == "STOP.json":
            campaigns_done = terminal_payload.get("campaigns_done")
            _require_prior_pins(terminal_payload.get("pins"), spec.pins, supersessions)
            prior_harness_ok(terminal_payload.get("harness_commit"))
            if terminal_payload.get("schema") != R.STOP_SCHEMA or terminal_payload.get("stage") != spec.stage or \
                    terminal_payload.get("launch_id") != spec.launch_id or terminal_payload.get("attempt") != row["attempt"] or \
                    terminal_payload.get("paper_commit") != row["paper_commit"] or \
                    not isinstance(campaigns_done, list) or any(not isinstance(cid, str) for cid in campaigns_done) or \
                    campaigns_done != expected_campaigns[:len(campaigns_done)] or not terminal_payload.get("error"):
                raise SmokeStop("a prior STOP record has the wrong schema, launch, attempt, pins, or ordered coverage")
            failed_unit = terminal_payload.get("failed_unit")
            if failed_unit is not None:
                if not isinstance(failed_unit, dict) or set(failed_unit) != {"arm", "node", "instance_seed"}:
                    raise SmokeStop("a prior STOP has a malformed failed unit")
                failed = (failed_unit["arm"], failed_unit["node"], failed_unit["instance_seed"])
                allowed = set()
                if campaigns_done:
                    allowed.add(expected_units[len(campaigns_done) - 1])
                if len(campaigns_done) < len(expected_units):
                    allowed.add(expected_units[len(campaigns_done)])
                if failed not in allowed:
                    raise SmokeStop("a prior STOP failed unit does not match its ordered campaign coverage")
        else:
            launch = terminal_payload.get("launch")
            campaigns_done = launch.get("campaigns") if isinstance(launch, dict) else None
            if isinstance(launch, dict):
                _require_prior_pins(launch.get("pins"), spec.pins, supersessions)
            if isinstance(launch, dict):
                prior_harness_ok(launch.get("harness_commit"))
            if terminal_payload.get("schema") != SUMMARY_SCHEMA or not isinstance(launch, dict) or \
                    launch.get("launch_id") != spec.launch_id or launch.get("attempt") != row["attempt"] or \
                    launch.get("paper_commit") != row["paper_commit"] or \
                    not isinstance(campaigns_done, list) or any(not isinstance(cid, str) for cid in campaigns_done) or \
                    campaigns_done != expected_campaigns or terminal_payload.get("verdict") not in {"PASS", "STOP"}:
                raise SmokeStop("a prior smoke summary has the wrong schema, launch, attempt, pins, verdict, or ordered coverage")
        attestation = terminal_payload.get("runtime_attestation")
        if campaigns_done or terminal != "STOP.json":
            if not isinstance(attestation, dict) or attestation.get("gpu_uuid") != row["worker_gpu_uuid"] or \
                    attestation.get("gpu_model") != row["gpu_model"]:
                raise SmokeStop("a prior terminal record does not bind the receipt's worker hardware")
        elif attestation is not None and (not isinstance(attestation, dict) or
                                          attestation.get("gpu_uuid") != row["worker_gpu_uuid"] or
                                          attestation.get("gpu_model") != row["gpu_model"]):
            raise SmokeStop("a prior early-STOP runtime attestation changes the receipt's worker hardware")
        admissions = terminal_payload.get("admissions")
        if not isinstance(admissions, list):
            raise SmokeStop("a prior terminal record has malformed admissions")
        admission_units = []
        for admission in admissions:
            if not isinstance(admission, dict):
                raise SmokeStop("a prior terminal record has a malformed admission")
            unit = (admission.get("arm"), admission.get("node"), admission.get("instance_seed"))
            if unit not in expected_units or unit in admission_units:
                raise SmokeStop("a prior terminal record has an out-of-roster or duplicate admission")
            try:
                worker = R.require_worker_admitted(admission.get("worker"))
            except Exception as exc:
                raise SmokeStop("a prior terminal admission is not a valid worker admission") from exc
            if worker.get("host") != row["worker_host"] or worker.get("gpu_uuid") != row["worker_gpu_uuid"]:
                raise SmokeStop("a prior admission does not bind the receipt's worker host/GPU")
            admission_units.append(unit)
        if terminal == "STOP.json":
            if admission_units != expected_units[:len(admission_units)] or len(admission_units) > len(campaigns_done):
                raise SmokeStop("a prior STOP admission roster is not an ordered prefix of its completed campaigns")
        elif admission_units != expected_units:
            raise SmokeStop("a prior smoke summary lacks one ordered admission per campaign")
        for index, cid in enumerate(campaigns_done):
            arm, node, seed = expected_by_id[cid]
            target = prior_root / arm / node / R.instance_id(spec, node, seed)
            try:
                T.verify_seal(target, required=("run.json", "campaign.json"))
                run = json.loads(_read_authority_bytes(target / "run.json", "prior smoke run record"))
            except Exception as exc:
                raise SmokeStop(f"a prior completed campaign does not verify: {exc}") from exc
            if isinstance(run, dict):
                _require_prior_pins(run.get("pins"), spec.pins, supersessions)
            if not isinstance(run, dict):
                raise SmokeStop("a prior completed campaign run record is not an object")
            prior_harness_ok(run.get("harness_commit"))
            if run.get("schema") != R.RUN_SCHEMA or \
                    run.get("launch_id") != spec.launch_id or run.get("attempt") != row["attempt"] or \
                    run.get("paper_commit") != row["paper_commit"] or \
                    run.get("campaign") != cid:
                raise SmokeStop("a prior completed campaign run record has the wrong identity or pins")
            try:
                worker = R.require_worker_admitted(run.get("worker_admission"))
            except Exception as exc:
                raise SmokeStop("a prior completed campaign has no valid worker admission") from exc
            if worker.get("host") != row["worker_host"] or worker.get("gpu_uuid") != row["worker_gpu_uuid"]:
                raise SmokeStop("a prior completed campaign ran on different worker hardware")
            if index < len(admissions) and admissions[index].get("worker") != worker:
                raise SmokeStop("a prior terminal admission differs from its sealed campaign run record")
    return receipt


def _validate_live_checkout(repo: Path, spec: R.LaunchSpec) -> None:
    try:
        head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
        dirty = subprocess.check_output(["git", "-C", str(repo), "status", "--porcelain"], text=True).strip()
        attached = subprocess.call(["git", "-C", str(repo), "symbolic-ref", "-q", "HEAD"],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0
    except (OSError, subprocess.CalledProcessError) as exc:
        raise SmokeStop(f"cannot verify the live launch checkout: {exc}") from exc
    if head != spec.paper_commit:
        raise SmokeStop("the live checkout HEAD differs from the signed launch paper commit")
    if dirty:
        raise SmokeStop("the launch checkout is dirty")
    if attached:
        raise SmokeStop("the launch checkout must be detached at the signed commit")


def _validate_harness_checkout(runtime: Mapping[str, Any], spec: R.LaunchSpec) -> None:
    root = Path(runtime["harness_root"])
    try:
        head = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
        dirty = subprocess.check_output(["git", "-C", str(root), "status", "--porcelain"], text=True).strip()
        attached = subprocess.call(["git", "-C", str(root), "symbolic-ref", "-q", "HEAD"],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0
    except (OSError, subprocess.CalledProcessError) as exc:
        raise SmokeStop(f"cannot verify the live harness checkout: {exc}") from exc
    if head != spec.harness_commit:
        raise SmokeStop("the live harness HEAD differs from the signed harness commit")
    if dirty:
        raise SmokeStop("the harness checkout is dirty")
    if attached:
        raise SmokeStop("the harness checkout must be detached at the signed commit")


def _validate_attempt_root_binding(spec: R.LaunchSpec, binding: Mapping[str, str], out_root: str | Path) -> Path:
    out = Path(out_root).resolve()
    expected = f"{spec.launch_id}:{out}"
    if binding["launch_id_and_fresh_attempt_root"] != expected:
        raise SmokeStop("the signed fresh-attempt declaration does not name this exact output root")
    return out


def _memory_limit_bytes(value: str) -> int:
    match = re.fullmatch(r"(\d+)([KMGT]?)", value.strip().upper())
    if not match:
        raise SmokeStop("worker_memory_limit must be an integer with an optional K/M/G/T suffix")
    amount = int(match.group(1))
    if amount <= 0:
        raise SmokeStop("worker_memory_limit must be positive")
    return amount * (1024 ** ("KMGT".index(match.group(2)) + 1) if match.group(2) else 1)


def _require_cgroup_reserve(memory_max: str, required_mib: int) -> None:
    if not memory_max.isdigit() or int(memory_max) // (1024 * 1024) < required_mib:
        raise SmokeStop(f"cgroup memory.max {memory_max!r} is below the signed worker reserve {required_mib} MiB")


def _validate_live_runtime(runtime: Mapping[str, Any], spec: R.LaunchSpec) -> dict[str, Any]:
    if sys.platform == "darwin":
        raise SmokeStop("the live smoke refuses macOS; run it on the signed TASL host")
    cgroup = Path(runtime["worker_cgroup_parent"])
    if cgroup.is_symlink() or not cgroup.is_dir():
        raise SmokeStop("worker_cgroup_parent is not a concrete cgroup v2 directory")
    try:
        memory_max = (cgroup / "memory.max").read_text(encoding="ascii").strip()
        swap_max = (cgroup / "memory.swap.max").read_text(encoding="ascii").strip()
        affinity = sorted(os.sched_getaffinity(0))
        gpu_rows = subprocess.check_output([
            "nvidia-smi", "--query-gpu=uuid,name,driver_version", "--format=csv,noheader,nounits",
        ], text=True).strip().splitlines()
    except (OSError, AttributeError, subprocess.CalledProcessError) as exc:
        raise SmokeStop(f"cannot attest the worker cgroup/CPU/GPU runtime: {exc}") from exc
    expected = _memory_limit_bytes(runtime["worker_memory_limit"])
    if not memory_max.isdigit() or int(memory_max) != expected:
        raise SmokeStop(f"cgroup memory.max {memory_max!r} differs from worker_memory_limit")
    if swap_max != "0":
        raise SmokeStop("the worker cgroup must set memory.swap.max=0")
    requested = set(runtime["worker_cpu_list"])
    if not requested <= set(affinity):
        raise SmokeStop(f"worker CPU list {sorted(requested)} is outside the process affinity {affinity}")
    placement = P.Request.from_mapping(runtime["placement"])
    required_mib = max(spec.worker["required_mib"], placement.required_worker_mib)
    _require_cgroup_reserve(memory_max, required_mib)
    matches = []
    for row in gpu_rows:
        values = [value.strip() for value in row.split(",")]
        if len(values) == 3 and values[0] == spec.worker["gpu_uuid"]:
            matches.append(values)
    if len(matches) != 1:
        raise SmokeStop("the signed worker GPU UUID is not uniquely visible")
    gpu_uuid, gpu_model, driver = matches[0]
    if gpu_model != spec.gpu_models[N.SMOKE_NODE]:
        raise SmokeStop(f"worker GPU model {gpu_model!r} differs from {spec.gpu_models[N.SMOKE_NODE]!r}")
    relatives = _relative_pids(os.getpid())
    for pid in runtime["own_pids"]:
        try:
            owner = Path(f"/proc/{pid}").stat().st_uid
        except OSError as exc:
            raise SmokeStop(f"own PID {pid} is not live") from exc
        if owner != os.geteuid():
            raise SmokeStop(f"own PID {pid} belongs to another user")
        if pid not in relatives:
            raise SmokeStop(f"own PID {pid} is not the driver, its ancestor, or its descendant")
    proposer = _validate_live_proposer(runtime, spec)
    return {"cgroup_parent": str(cgroup), "memory_max": memory_max, "memory_swap_max": swap_max,
            "process_affinity": affinity, "worker_cpu_list": sorted(requested),
            "required_placement_mib": required_mib,
            "gpu_uuid": gpu_uuid, "gpu_model": gpu_model, "gpu_driver": driver,
            "proposer": proposer}


def validate_bindings(note: Mapping[str, str], spec: R.LaunchSpec, runtime: Mapping[str, Any], *,
                      launch_spec_sha256: str, runtime_sha256: str, binding: Mapping[str, str]) -> dict[str, dict[str, Any]]:
    if binding["launch_spec_sha256"] != launch_spec_sha256:
        raise SmokeStop("the launch-binding addendum does not bind this launch spec")
    for key in ("launch_spec_sha256", "independent_review_commit", "launch_id_and_fresh_attempt_root"):
        if note[key] != "<pin>" and note[key] != binding[key]:
            raise SmokeStop(f"the signed note and addendum disagree on {key}")
    _git_ancestor(note["paper_commit"], spec.paper_commit)
    harness_root = Path(runtime["harness_root"])
    effective_harness = effective_harness_commit(note, binding, harness_root=harness_root)
    if spec.harness_commit != effective_harness:
        raise SmokeStop("the launch spec harness commit differs from the effective signed harness commit")
    _validate_final_fixture_receipt(binding, spec)
    focused_outputs = _validate_matched_suite_receipt(binding, note, spec, harness_root=harness_root)
    proposer_identity = _json_pin(runtime["proposer_identity_path"], runtime["proposer_identity_sha256"],
                                  "proposer identity")
    _validate_proposer_attestation(runtime, spec, proposer_identity, not_before=note["signed_utc"])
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
    _check_pin_supersessions(_pin_supersessions(binding["pin_supersessions"]), spec)
    if not isinstance(runtime.get("paper_file_pins"), dict) or not isinstance(runtime.get("harness_file_pins"), dict):
        raise SmokeStop("the runtime file-pin maps must be objects")
    if _mapping_sha(runtime["paper_file_pins"]) != binding["paper_file_pins_sha256"] or \
            _mapping_sha(runtime["harness_file_pins"]) != binding["harness_file_pins_sha256"]:
        raise SmokeStop("the addendum does not bind the runtime file-pin maps")
    repo = Path(__file__).resolve().parents[2]
    for relative, digest in runtime["paper_file_pins"].items():
        path = Path(relative)
        if path.is_absolute() or ".." in path.parts:
            raise SmokeStop("a paper file pin escapes the repository")
        _check_file_pin(repo / path, digest, f"paper pin {relative}")
    for relative, digest in runtime["harness_file_pins"].items():
        path = Path(relative)
        if path.is_absolute() or ".." in path.parts:
            raise SmokeStop("a harness file pin escapes the harness root")
        _check_file_pin(harness_root / path, digest, f"harness pin {relative}")
    policy = _json_pin(binding["snapshot_policy_path"], binding["snapshot_policy_sha256"], "snapshot policy")
    if policy.get("schema") != "d3c_snapshot_policy/v1" or policy.get("code_only_snapshot") is not True or \
            policy.get("data_symlink") is not True or policy.get("external_symlinks") is not True or \
            policy.get("dataset_manifest_sha256") != spec.pins["dataset"] or \
            not COMMIT.fullmatch(str(policy.get("approved_review_commit", ""))):
        raise SmokeStop("the snapshot policy does not authorize code-only snapshots with an external data symlink")
    return focused_outputs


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
        "proposer_attestation_path", "proposer_attestation_sha256",
        "worker_cpu_list", "worker_memory_limit", "worker_cgroup_parent", "unisolated_reason",
    }
    if required - set(runtime):
        raise SmokeStop(f"the smoke runtime lacks {sorted(required - set(runtime))}")
    for key in ("node_spec_path", "node_dir", "constants_path", "arms_record_path", "a3_artifacts",
                "a5_artifacts", "a5_base", "a5_host_config", "a5_manifest_path", "sidecar_runtime_path",
                "worker_runtime_path", "dataset_manifest_path", "timeout_basis_path",
                "proposer_identity_path", "proposer_attestation_path"):
        _refuse_protected_runtime_path(runtime[key], key)
    _refuse_protected_runtime_path(runtime["fixture_e1_record_path"], "fixed E1 fixture", synthetic_fixture=True)
    _check_file_pin(runtime["arms_record_path"], spec.pins["arms_frozen_record"], "arms-frozen record")
    _check_file_pin(runtime["constants_path"], spec.pins["a2_constants"], "A2 constants")
    _check_file_pin(runtime["sidecar_runtime_path"], spec.pins["sidecar"], "sidecar runtime")
    _check_file_pin(runtime["worker_runtime_path"], spec.pins["worker_runtime"], "worker runtime")
    _check_file_pin(runtime["dataset_manifest_path"], spec.pins["dataset"], "dataset manifest")
    _check_file_pin(runtime["timeout_basis_path"], runtime["timeout_basis_sha256"], "run-budget basis")
    _check_file_pin(runtime["fixture_e1_record_path"], runtime["fixture_e1_record_sha256"], "fixed E1 fixture")
    identity = _json_pin(runtime["proposer_identity_path"], runtime["proposer_identity_sha256"],
                         "proposer identity")
    identity_keys = {"model", "base_url", "model_file_sha256", "server_build_sha256",
                     "context_tokens", "thinking", "schema", "cache_prompt"}
    if set(identity) != identity_keys or not HEX.fullmatch(str(identity.get("model_file_sha256", ""))) or \
            not HEX.fullmatch(str(identity.get("server_build_sha256", ""))) or \
            identity.get("context_tokens") != 32768 or identity.get("thinking") is not False or \
            identity.get("schema") != "manager_proposal/v2-diff" or identity.get("cache_prompt") is not False:
        raise SmokeStop("the proposer identity does not bind the reviewed model/server/schema/settings")
    _validate_proposer_attestation(runtime, spec, identity)
    _check_file_pin(Path(__file__).with_name("d3c_outcome.py"), spec.pins["analysis"], "C7 analysis")
    if not isinstance(runtime["proposer"], dict) or \
            set(runtime["proposer"]) != {"base_url", "model", "max_tokens", "temperature", "cache_prompt"}:
        raise SmokeStop("the proposer runtime must bind base_url, model, max_tokens, temperature and cache_prompt")
    if identity["model"] != runtime["proposer"]["model"] or identity["base_url"] != runtime["proposer"]["base_url"]:
        raise SmokeStop("the proposer identity differs from the runtime endpoint/model")
    if runtime["proposer"]["temperature"] != 0.2 or runtime["proposer"]["cache_prompt"] is not False or \
            type(runtime["proposer"]["max_tokens"]) is not int or runtime["proposer"]["max_tokens"] <= 0:
        raise SmokeStop("D.3c keeps temperature 0.2, cache_prompt false and a positive max_tokens")
    if not isinstance(runtime["sidecar_url"], str) or not runtime["sidecar_url"] or \
            not isinstance(runtime["sidecar_command"], list) or not runtime["sidecar_command"] or \
            any(not isinstance(arg, str) or not arg for arg in runtime["sidecar_command"]) or \
            not isinstance(runtime["interpreter"], str) or not runtime["interpreter"]:
        raise SmokeStop("the sidecar/interpreter runtime is malformed")
    if type(runtime["measured_run_seconds"]) not in (int, float) or \
            not math.isfinite(float(runtime["measured_run_seconds"])) or runtime["measured_run_seconds"] <= 0:
        raise SmokeStop("measured_run_seconds must be finite and positive")
    cpus = runtime["worker_cpu_list"]
    if not isinstance(cpus, list) or not cpus or any(type(cpu) is not int or cpu < 0 for cpu in cpus) or \
            len(set(cpus)) != len(cpus):
        raise SmokeStop("worker_cpu_list must be a non-empty list of distinct non-negative integers")
    if "tasl2" in spec.worker["host"].casefold().replace("-", "") and {8, 9, 10, 11} & set(cpus):
        raise SmokeStop("TASL-2 worker CPUs must exclude 8-11")
    if not isinstance(runtime["worker_memory_limit"], str):
        raise SmokeStop("worker_memory_limit must be a string")
    _memory_limit_bytes(runtime["worker_memory_limit"])
    if not isinstance(runtime["worker_cgroup_parent"], str) or not runtime["worker_cgroup_parent"]:
        raise SmokeStop("worker_cgroup_parent must be a non-empty cgroup v2 path")
    request = P.Request.from_mapping(runtime["placement"])
    request.validate()
    if request.host != spec.worker["host"] or request.worker_gpu_uuid != spec.worker["gpu_uuid"]:
        raise SmokeStop("the placement request differs from the signed worker host/GPU")
    if request.mode != "beside_worker":
        raise SmokeStop("S2 live smoke is the Q6(a) beside-worker check; Q6(d) needs a separately bound smoke")
    if not (request.worker_gpu_uuid == request.sidecar_gpu_uuid == request.endpoint_gpu_uuid):
        raise SmokeStop("beside-worker placement must bind one worker/sidecar/endpoint GPU UUID")
    if request.required_worker_mib < spec.worker["required_mib"]:
        raise SmokeStop("the placement worker reserve is below the signed worker requirement")
    if request.deployment_digest != spec.pins["a5_model"]:
        raise SmokeStop("the placement request binds another A5 deployment")
    if not isinstance(runtime["lease_paths"], list) or not runtime["lease_paths"] or \
            any(not isinstance(path, str) or not path for path in runtime["lease_paths"]) or \
            len(set(runtime["lease_paths"])) != len(runtime["lease_paths"]) or \
            request.lease_path not in runtime["lease_paths"]:
        raise SmokeStop("the smoke runtime must declare unique leases including the placement lease")
    if not isinstance(runtime["own_pids"], list) or not runtime["own_pids"] or \
            any(type(pid) is not int or pid <= 0 for pid in runtime["own_pids"]) or \
            len(set(runtime["own_pids"])) != len(runtime["own_pids"]):
        raise SmokeStop("the smoke runtime own_pids must be distinct positive integers")
    if not isinstance(runtime["worker_pids"], list) or any(type(pid) is not int or pid <= 0 for pid in runtime["worker_pids"]):
        raise SmokeStop("the smoke runtime worker_pids must be a list of positive integers")
    if runtime["worker_pids"]:
        raise SmokeStop("worker PIDs must be empty at pre-campaign admission")
    if not isinstance(runtime["paper_file_pins"], dict) or \
            not {"r1/c3/d3c_smoke.py", "r1/c3/d3c_control.py", "r1/c3/d3c_runner.py"} <= set(runtime["paper_file_pins"]):
        raise SmokeStop("the paper file-pin map must cover the S2 driver, controller and C5 runner")
    if not isinstance(runtime["harness_file_pins"], dict) or \
            "src/autoresearch/trackg/campaign_v2_diff.py" not in runtime["harness_file_pins"]:
        raise SmokeStop("the harness file-pin map must cover the v2-diff campaign engine")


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


def _set_pdeathsig() -> None:
    """Linux child dies if the smoke driver dies; no orphan sidecar survives."""
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.prctl(1, signal.SIGTERM, 0, 0, 0) != 0:  # PR_SET_PDEATHSIG
        raise OSError(ctypes.get_errno(), "prctl(PR_SET_PDEATHSIG) failed")


def _assert_port_free(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme != "http" or parsed.hostname not in {"127.0.0.1", "localhost", "::1"} or parsed.port is None:
        raise SmokeStop("the sidecar URL must be an exact HTTP loopback endpoint")
    sock = socket.socket(socket.AF_INET6 if parsed.hostname == "::1" else socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.settimeout(0.2)
        if sock.connect_ex((parsed.hostname, parsed.port)) == 0:
            raise SmokeStop("the sidecar port is already occupied before the owned process starts")
    finally:
        sock.close()


class ProcessSidecar:
    """Run the exact runtime-bound A5 sidecar command and require a clean stop."""

    def __init__(self, runtime: Mapping[str, Any], deployment: Any, log_path: str | Path | None = None):
        self.runtime, self.deployment, self.process = runtime, deployment, None
        self.log_path = Path(log_path) if log_path is not None else None
        self.log_handle = None

    @property
    def pid(self) -> int:
        if self.process is None:
            raise SmokeStop("the sidecar has not started")
        return self.process.pid

    def start(self):
        command = self.runtime["sidecar_command"]
        if not isinstance(command, list) or not command or any(not isinstance(arg, str) for arg in command):
            raise SmokeStop("the sidecar command must be a non-empty string list")
        if B.is_prewrapped_host_limit_argv(command):
            raise SmokeStop("sidecar_command must be the bare launcher argv; the host hard limit is applied at spawn")
        try:
            host_limit = B.validate_host_hard_limit_config(self.runtime.get("host_hard_limit"))
        except ValueError as exc:
            raise SmokeStop(
                f"refusing to launch a bare GPU sidecar argv without a host_hard_limit binding: {exc}") from exc
        from r1.c3 import d3c_scope as scope
        unit = os.environ.get("PBC_D3C_SCOPE")
        env = {**os.environ, **self.runtime.get("sidecar_env", {})}
        if unit:
            active = scope.verified(unit)
            if (scope.proc_identity(os.getpid())["cgroup"] not in (active["cgroup"], active["cgroup"] + "/driver")
                    or any(env.get(k) != os.environ.get(k) for k in (
                        "PBC_D3C_SCOPE", "PBC_D3C_RUN_DIR", "PBC_RUN_KEY", "PBC_ATTEMPT_ID", "CUDA_VISIBLE_DEVICES"))):
                raise SmokeStop("sidecar must inherit the verified driver scope and GPU")
            limited_command = command
        else:
            limited_command = B.host_hard_limit_argv(command, implementation=host_limit["implementation"])
            self.standalone_unit = limited_command[-len(command)-1]
        _assert_port_free(self.runtime["sidecar_url"])
        if self.log_path is not None:
            self.log_handle = self.log_path.open("xb")
        try:
            self.process = subprocess.Popen(
                limited_command, cwd=self.runtime.get("sidecar_cwd"),
                env=env,
                stdout=self.log_handle if self.log_handle is not None else None,
                stderr=subprocess.STDOUT if self.log_handle is not None else None,
                preexec_fn=_set_pdeathsig if sys.platform.startswith("linux") else None,
            )
            if unit:
                self.owned_child = scope.OwnedChild(self.process, unit, "sidecar")
        except BaseException:
            if self.log_handle is not None:
                self.log_handle.close()
                self.log_handle = None
            raise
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
            from r1.c3 import d3c_scope as scope
            if hasattr(self, "standalone_unit"):
                scope.stop_scope(self.standalone_unit)
            else:
                self.owned_child.send(signal.SIGINT)
        rc = self.process.wait()
        if self.log_handle is not None:
            self.log_handle.close()
            self.log_handle = None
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


class _CoTenancyMonitor:
    """Sample only foreign-process counts/memory on the signed worker card."""

    # nvidia-smi normally returns in ~16 ms on TASL-2; bound a hung child to 5 s.
    SAMPLE_TIMEOUT_S = 5.0
    RETRY_DELAYS_S = (0.5, 1.0, 2.0)

    def __init__(self, runtime: Mapping[str, Any], gpu_uuid: str, *, sidecar_pid: int | None = None,
                 ignored_cgroups: set[Path] | None = None, interval_s: float = 1.0):
        self.runtime, self.gpu_uuid, self.sidecar_pid = runtime, gpu_uuid, sidecar_pid
        self.ignored_cgroups = ignored_cgroups or set()
        self.interval_s = interval_s
        self.stop_event = threading.Event()
        self.thread: threading.Thread | None = None
        self.started_monotonic = time.monotonic()
        self.samples = 0
        self.foreign_seen = False
        self.peak_foreign_count = 0
        self.peak_foreign_memory_mib = 0
        self.unknown_memory_samples = 0
        self.sidecar_peak_memory_mib = 0
        self.retry_count = 0
        self.retry_errors: list[str] = []
        self.errors: list[str] = []
        self.foreign_samples: list[dict[str, Any]] = []

    def _own_cgroup_pids(self) -> set[int]:
        own: set[int] = set()
        parent = Path(self.runtime["worker_cgroup_parent"])
        try:
            children = list(parent.iterdir())
        except OSError as exc:
            self.errors.append(f"cannot list worker cgroup children: {exc}")
            return own
        for child in children:
            if child in self.ignored_cgroups or not child.is_dir():
                continue
            try:
                own.update(int(value) for value in (child / "cgroup.procs").read_text().split())
            except (OSError, ValueError):
                continue
        return own

    def _parse_sample_rows(self, rows: str) -> tuple[list[dict[str, Any]], int, list[str]]:
        own = set(self.runtime["own_pids"]) | {os.getpid()}
        if self.sidecar_pid is not None:
            own.add(self.sidecar_pid)
        own.update(self._own_cgroup_pids())
        foreign = []
        sidecar_peak = self.sidecar_peak_memory_mib
        warnings: list[str] = []
        for raw_line in rows.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            values = [value.strip() for value in line.split(",")]
            if len(values) != 3:
                raise ValueError("unparsable compute-app row: expected 3 comma-separated fields")
            gpu, pid_text, memory_text = values
            if gpu != self.gpu_uuid:
                continue
            try:
                pid = int(pid_text)
            except ValueError as exc:
                raise ValueError("non-integer compute-app PID") from exc
            if pid in own:
                if pid == self.sidecar_pid:
                    try:
                        memory = int(float(memory_text))
                    except ValueError:
                        warnings.append("sidecar memory is unknown")
                        continue
                    sidecar_peak = max(sidecar_peak, memory)
                continue
            try:
                memory = int(float(memory_text))
            except ValueError:
                memory = memory_text
            foreign.append({"gpu_uuid": gpu, "used_memory_mib": memory})
        return foreign, sidecar_peak, warnings

    def sample(self) -> None:
        delays = self.RETRY_DELAYS_S
        attempt = 0
        while True:
            try:
                rows = subprocess.check_output([
                    "nvidia-smi", "--query-compute-apps=gpu_uuid,pid,used_memory", "--format=csv,noheader,nounits",
                ], text=True, timeout=self.SAMPLE_TIMEOUT_S)
                foreign, sidecar_peak, warnings = self._parse_sample_rows(rows)
                summary = P.foreign_summary(foreign)
            except (OSError, subprocess.SubprocessError, ValueError) as exc:
                message = f"nvidia-smi co-tenancy sample failed: {exc}"
                if attempt < len(delays):
                    self.retry_count += 1
                    self.retry_errors.append(message)
                    time.sleep(delays[attempt])
                    attempt += 1
                    continue
                self.errors.append(message)
                return
            self.samples += 1
            self.sidecar_peak_memory_mib = max(self.sidecar_peak_memory_mib, sidecar_peak)
            self.errors.extend(warnings)
            self.foreign_seen = self.foreign_seen or summary["count"] > 0
            self.peak_foreign_count = max(self.peak_foreign_count, summary["count"])
            self.peak_foreign_memory_mib = max(self.peak_foreign_memory_mib, summary["used_memory_mib"])
            self.unknown_memory_samples += summary["unknown_memory_count"]
            if summary["count"] > 0:
                self.foreign_samples.append({
                    "sample": self.samples,
                    "time_s": round(time.monotonic() - self.started_monotonic, 6),
                    "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "count": summary["count"],
                    "memory_mib": summary["used_memory_mib"],
                    "unknown_memory_count": summary["unknown_memory_count"],
                })
            return

    def _run(self) -> None:
        while not self.stop_event.is_set():
            self.sample()
            if self.errors:
                break
            self.stop_event.wait(self.interval_s)

    def start(self) -> None:
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def stop(self) -> None:
        self.stop_event.set()
        if self.thread is not None:
            self.thread.join()

    def record(self, run_id: str, start_s: float, end_s: float) -> dict[str, Any]:
        return {"run_id": run_id, "start_s": start_s, "end_s": end_s,
                "duration_s": end_s - start_s, "samples": self.samples,
                "foreign_seen": self.foreign_seen, "peak_foreign_count": self.peak_foreign_count,
                "peak_foreign_memory_mib": self.peak_foreign_memory_mib,
                "foreign_samples": [dict(row) for row in self.foreign_samples],
                "foreign_sample_times_s": [row["time_s"] for row in self.foreign_samples],
                "card_to_itself": not self.foreign_seen,
                "unknown_memory_samples": self.unknown_memory_samples,
                "sidecar_peak_memory_mib": self.sidecar_peak_memory_mib,
                "retry_count": self.retry_count, "retry_errors": list(self.retry_errors),
                "errors": list(self.errors)}


def _run_log_oom(run_dir: str | Path) -> bool:
    path = Path(run_dir) / "run.log"
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8", errors="replace")
    return bool(re.search(r"(?i)(out of memory|CUBLAS_STATUS_ALLOC_FAILED|MemoryError)", text))


def _sample_sidecar_memory(runtime: Mapping[str, Any], gpu_uuid: str, sidecar_pid: int | None) -> int:
    if sidecar_pid is None:
        return 0
    try:
        rows = subprocess.check_output([
            "nvidia-smi", "--query-compute-apps=gpu_uuid,pid,used_memory", "--format=csv,noheader,nounits",
        ], text=True)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise SmokeStop(f"cannot sample sidecar memory: {exc}") from exc
    for line in rows.strip().splitlines():
        values = [value.strip() for value in line.split(",")]
        if len(values) == 3 and values[0] == gpu_uuid and values[1] == str(sidecar_pid):
            try:
                return int(float(values[2]))
            except ValueError as exc:
                raise SmokeStop("the owned sidecar memory is unknown") from exc
    raise SmokeStop("the owned sidecar PID is not visible on the signed worker card")


def _apply_shared_resource_reclassification(result: Any, monitor: _CoTenancyMonitor, outcome_mod: Any):
    """A shared-card timeout/OOM is infrastructure, never a proposal outcome."""
    if not monitor.foreign_seen or result.outcome is None:
        return None
    timed_out = bool(result.record.get("process", {}).get("timed_out"))
    oom = _run_log_oom(result.run_dir)
    if not (timed_out or oom):
        return None
    original = result.outcome
    replacement = outcome_mod.RunOutcome.infrastructure_failure(
        "shared_card_resource_loss", original_reason=original.reason, timeout=timed_out, oom=oom)
    result.outcome = replacement
    result.record["outcome"] = replacement.to_dict()
    return replacement


def _stop_or_reclassify_co_tenancy(result: Any, monitor: _CoTenancyMonitor, outcome_mod: Any,
                                   run_id: str, state: dict[str, Any], record: dict[str, Any]) -> None:
    if monitor.errors:
        raise SmokeStop(f"co-tenancy monitoring failed for {run_id}: {monitor.errors[:3]}")
    replacement = _apply_shared_resource_reclassification(result, monitor, outcome_mod)
    if replacement is not None:
        state["shared_resource_loss"] = True
        record["shared_resource_reclassification"] = replacement.to_dict()
        record["card_to_itself"] = False
        result_record = getattr(result, "record", None)
        if isinstance(result_record, dict):
            result_record["card_to_itself"] = False
        return
    # R1-CARD-SHARE: a mid-run foreign process is recorded, not a STOP unless it
    # caused an infrastructure loss (handled above).  Admission still refuses
    # any foreign process before the campaign starts.
    record["card_to_itself"] = not monitor.foreign_seen
    result_record = getattr(result, "record", None)
    if isinstance(result_record, dict):
        result_record["card_to_itself"] = not monitor.foreign_seen


def _campaign_card_to_itself(co_tenancy: list[Mapping[str, Any]]) -> bool:
    return not any(bool(row.get("foreign_seen")) for row in co_tenancy)


def _timed_forecast(call: Callable[[], Forecast], intervals: list[dict[str, float]], t0: float) -> Forecast:
    start = time.monotonic()
    try:
        return call()
    finally:
        end = time.monotonic()
        intervals.append({"start_s": start - t0, "end_s": end - t0, "duration_s": end - start})


def _interval_overlap_count(forecasts: list[dict[str, float]], workers: list[dict[str, float]]) -> int:
    return sum(1 for forecast in forecasts for worker in workers
               if max(forecast["start_s"], worker["start_s"]) < min(forecast["end_s"], worker["end_s"]))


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


def exercise_sidecar_faults(deployment: Any, forecast_callable=None, *, fallback_prior) -> dict[str, Any]:
    """Exercise normal, malformed, digest-mismatch and disconnect replies with the pinned A1 fallback."""
    from r1.c3.d3_sidecar import D3SidecarPrior
    row = {"node": N.SMOKE_NODE, "features": {"budget_frac_left": 1.0}}
    records = {}
    with stub_sidecar(deployment, "normal") as url:
        prior = D3SidecarPrior(url, fallback_prior, name="A5", expected_digest=deployment.digest)
        forecast = (forecast_callable(prior) if forecast_callable is not None else prior.forecast(row))
        if forecast.fallback is not None or len(forecast.probs) != 12:
            raise SmokeStop("the normal stub sidecar did not return 12 pinned probabilities")
        records["normal"] = {"pass": True, "fallback": None}
    with stub_sidecar(deployment, "malformed") as url:
        prior = D3SidecarPrior(url, fallback_prior, name="A5", expected_digest=deployment.digest)
        forecast = (forecast_callable(prior) if forecast_callable is not None else prior.forecast(row))
        if not str(forecast.fallback).startswith("prior_unavailable"):
            raise SmokeStop("the malformed stub reply did not use the A1 fallback")
        records["malformed"] = {"pass": True, "fallback": forecast.fallback}
    with stub_sidecar(deployment, "digest_mismatch") as url:
        prior = D3SidecarPrior(url, fallback_prior, name="A5", expected_digest=deployment.digest)
        try:
            (forecast_callable(prior) if forecast_callable is not None else prior.forecast(row))
        except SidecarPinMismatch:
            records["digest_mismatch"] = {"pass": True, "classification": "protocol_stop"}
        else:
            raise SmokeStop("the digest-mismatch stub reply was not a protocol STOP")
    with stub_sidecar(deployment, "disconnect") as url:
        prior = D3SidecarPrior(url, fallback_prior, name="A5", expected_digest=deployment.digest)
        try:
            (forecast_callable(prior) if forecast_callable is not None else prior.forecast(row))
        except SidecarLost:
            records["disconnect"] = {"pass": True, "classification": "infrastructure_loss"}
        else:
            raise SmokeStop("the disconnect stub reply was not an infrastructure loss")
    return records


def build_constants(path: str | Path, expected_sha256: str):
    from r1.c3.d3 import adapter
    raw = _read_authority_bytes(path, "A2 constants")
    if hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise SmokeStop("A2 constants differ from their launch-spec pin")
    obj = json.loads(raw)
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


def _prior_constants(constants):
    """Adapt the smoke's node-keyed constants to the D.3 adapter's arm-keyed contract."""
    from r1.c3.d3 import adapter
    return adapter.Constants(
        vectors={arm: {N.SMOKE_NODE: constants.vectors[N.SMOKE_NODE][arm]} for arm in ("A1", "A2")},
        noise=constants.noise, ladder=constants.ladder)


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


def build_resource_limits(spec: R.LaunchSpec, runtime: Mapping[str, Any], runner_mod: Any):
    """Bind the real worker GPU, CPU set, memory cgroup and measured run budget."""
    return runner_mod.ResourceLimits(
        gpu_uuids=(spec.worker["gpu_uuid"],), cpu_list=tuple(runtime["worker_cpu_list"]),
        memory_method="external", external_limit=runtime["worker_memory_limit"],
        cgroup_parent=runtime["worker_cgroup_parent"],
        measured_run_seconds=float(runtime["measured_run_seconds"]),
    )


def build_campaign_factory(spec: R.LaunchSpec, runtime: Mapping[str, Any], out_root: Path, *,
                           sidecar_url: str, booster_loader=None, deployment=None, sidecar_pid: int | None = None):
    """Build the real HarnessCampaign objects; called only on an approved host."""
    from r1.c3 import d3c_sidecar
    from r1.c3.d3 import adapter
    from r1.c3.train import serialize
    from autoresearch.trackg import isolation, outcome as outcome_mod
    from autoresearch.trackg.diff_support import code_state_hashes

    validate_runtime_files(spec, runtime)
    root, campaign_mod, manager_mod, node_mod, runner_mod = _load_harness(runtime)
    if subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip() != spec.harness_commit:
        raise SmokeStop("the harness checkout differs from the signed harness commit")
    node_spec = node_mod.TrackGNodeSpec.from_mapping(json.loads(
        _read_authority_bytes(runtime["node_spec_path"], "Fashion-MNIST node spec").decode("utf-8")))
    if node_spec.raw_sha256 != spec.node_spec_sha256[N.SMOKE_NODE]:
        raise SmokeStop("the Fashion-MNIST node spec differs from its launch pin")
    if node_spec.isolation is None:
        raise SmokeStop("the D.3c FMNIST worker must use the reviewed isolated node spec")
    if node_spec.name != N.SMOKE_NODE or node_spec.suite != "mlgym" or \
            node_spec.metric_direction != spec.metric_directions[N.SMOKE_NODE] or \
            node_spec.metric_name != "val_accuracy" or node_spec.run_budget.kind != "steps" or \
            node_spec.run_budget.value != 9380:
        raise SmokeStop("the node spec is not the reviewed FMNIST validation/step-budget contract")
    _validate_staged_node_tree(runtime)
    start_code, _ = _node_code_manifest(runtime["node_dir"])
    if start_code != spec.pins["start_code"]:
        raise SmokeStop("the complete non-data node-kit code manifest differs from its launch-spec pin")
    expected_frozen_pin = isolation.frozen_file_hashes(Path(runtime["node_dir"]), node_spec.frozen_paths)
    if deployment is None:
        deployment, a3, constants = load_deployment(spec, runtime, booster_loader=booster_loader)
    else:
        a3, constants = load_deployment(spec, runtime, booster_loader=booster_loader)[1:]
    tokenizers = serialize.pool_tokenizers(local_files_only=True)
    limits = build_resource_limits(spec, runtime, runner_mod)
    fallback = adapter.build_prior("A1", N.SMOKE_NODE, _prior_constants(constants))
    a5_prior = d3c_sidecar.make_prior(deployment, sidecar_url, fallback)
    t0 = time.monotonic()
    forecast_intervals: list[dict[str, float]] = []
    worker_intervals: list[dict[str, float]] = []
    proposer_intervals: list[dict[str, float]] = []
    co_tenancy_records: list[dict[str, Any]] = []
    state = {"shared_resource_loss": False, "infrastructure_failure": False,
             "sidecar_peak_memory_mib": 0}
    cgroup_parent = Path(runtime["worker_cgroup_parent"])

    class TimedRunner(runner_mod.WorkingCopyRunner):
        def __init__(self, *args, **kwargs):
            provided_frozen_pin = kwargs.get("frozen_pin")
            if provided_frozen_pin != expected_frozen_pin:
                raise SmokeStop("the harness frozen-code pin differs from the reviewed node-kit manifest")
            super().__init__(*args, **kwargs)
            if Path(self.node_root).resolve() == Path(runtime["node_dir"]).resolve():
                current_start, _ = _node_code_manifest(self.node_root)
                if current_start != spec.pins["start_code"]:
                    raise SmokeStop("the initial node-kit code changed after factory validation")

        def run(self, run_id, limits, **kwargs):
            ignored = set(cgroup_parent.iterdir()) if cgroup_parent.is_dir() else set()
            monitor = _CoTenancyMonitor(runtime, spec.worker["gpu_uuid"], sidecar_pid=sidecar_pid,
                                        ignored_cgroups=ignored)
            evaluated = kwargs.get("evaluated")
            register = bool(kwargs.get("register_evaluated", True))
            kwargs["register_evaluated"] = False
            monitor.start()
            start = time.monotonic()
            try:
                result = super().run(run_id, limits, **kwargs)
            finally:
                end = time.monotonic()
                monitor.stop()
                state["sidecar_peak_memory_mib"] = max(
                    state["sidecar_peak_memory_mib"], monitor.sidecar_peak_memory_mib)
                record = monitor.record(run_id, start - t0, end - t0)
                co_tenancy_records.append(record)
                worker_intervals.append({"start_s": start - t0, "end_s": end - t0,
                                         "duration_s": end - start, "run_id": run_id})
            _stop_or_reclassify_co_tenancy(result, monitor, outcome_mod, run_id, state, record)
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

    def timed_a5_forecast(online, _d=deployment, _p=a5_prior):
        stop = threading.Event()
        peak = [0]
        errors: list[str] = []
        def sample_memory():
            while not stop.is_set():
                try:
                    peak[0] = max(peak[0], _sample_sidecar_memory(
                        runtime, spec.worker["gpu_uuid"], sidecar_pid))
                except BaseException as exc:
                    errors.append(f"{type(exc).__name__}: {exc}")
                    return
                stop.wait(0.05)
        sampler = threading.Thread(target=sample_memory, daemon=True)
        sampler.start()
        try:
            forecast = _timed_forecast(lambda: d3c_sidecar.forecast_online(_d, _p, online),
                                       forecast_intervals, t0)
        finally:
            stop.set()
            sampler.join()
        if errors:
            raise SmokeStop(f"sidecar memory sampling failed: {errors[:3]}")
        state["sidecar_peak_memory_mib"] = max(state["sidecar_peak_memory_mib"], peak[0])
        return forecast

    built = {}
    for seed in N.SMOKE_INSTANCE_SEEDS:
        transport = manager_mod.openai_compatible_chat(runtime["proposer"]["base_url"], timeout=600.0)
        def timed_chat(payload, _transport=transport):
            start = time.monotonic()
            try:
                return _transport(payload)
            finally:
                end = time.monotonic()
                proposer_intervals.append({"start_s": start - t0, "end_s": end - t0,
                                           "duration_s": end - start})
        manager = manager_mod.V2DiffManager(
            timed_chat, runtime["proposer"]["model"], seed=seed,
            max_tokens=int(runtime["proposer"]["max_tokens"]),
            temperature=float(runtime["proposer"]["temperature"]), include_history=True,
            extra_payload={"cache_prompt": False})
        for arm in spec.arms:
            if arm == "A0":
                controllers, keep_rules = {}, {}
            else:
                prior = a5_prior if arm == "A5" else a3 if arm == "A3" else \
                    adapter.build_prior("A2", N.SMOKE_NODE, _prior_constants(constants))
                ledger_path = out_root / arm / N.SMOKE_NODE / R.instance_id(spec, N.SMOKE_NODE, seed) / \
                    "runs" / "campaign_ledger.jsonl"
                forecast = timed_a5_forecast if arm == "A5" else None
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
                controllers, keep_rules, runtime["unisolated_reason"], interpreter=runtime["interpreter"],
                runner_factory=TimedRunner, max_infra_reruns=0,
                stop_on_record=lambda _record: state["shared_resource_loss"] or state["infrastructure_failure"])

    def factory(arm, node, seed):
        return built[(arm, node, seed)].campaign(arm, node, seed)

    factory.a5_prior = a5_prior
    factory.code_state_hasher = lambda _node, tree: code_state_hashes(
        Path(tree), node_spec.to_base_node_spec())[0]
    factory.forecast_intervals = forecast_intervals
    factory.worker_intervals = worker_intervals
    factory.proposer_intervals = proposer_intervals
    factory.co_tenancy_records = co_tenancy_records
    factory.shared_resource_loss_state = state
    factory.timed_a5_forecast = timed_a5_forecast
    return factory


def _admissions(spec: R.LaunchSpec, runtime: Mapping[str, Any], deployment: Any, sidecar: Any,
                probe: Callable[..., Any], lease: FileLease | None = None) -> tuple[dict[str, Any], dict[str, Any]]:
    card, observation = probe(spec, runtime, deployment, sidecar, lease)
    worker = R.admit_worker_card(R.WorkerCard.from_mapping(card), spec.worker["required_mib"])
    placement = P.admit(P.Request.from_mapping(runtime["placement"]), P.Observation.from_mapping(observation))
    if worker["verdict"] != "PASS" or placement["verdict"] != "PASS":
        raise SmokeStop(f"worker/placement admission failed: worker={worker['verdict']} placement={placement['verdict']}")
    return worker, placement


def _validate_verify_block(entry: Mapping[str, Any], spec: R.LaunchSpec, arm: str, node: str, seed: int) -> None:
    verify = entry.get("verify")
    if verify is None:
        return
    if arm == "A0":
        raise SmokeStop(f"{arm}/{node}__s{seed}: A0 cannot verify")
    expected_pair = spec.verify_seeds(seed, entry["step"])
    pairs = verify.get("pairs") or []
    if verify.get("r") != 2 or verify.get("complete") is not True or \
            verify.get("charged_worker_runs") != 4 or len(pairs) != 2 or \
            [pair.get("seed") for pair in pairs] != expected_pair:
        raise SmokeStop(f"{arm}/{node}__s{seed}: verify pair differs from the per-call smoke seed law")
    planned = [(row.get("pair_index"), row.get("role"), row.get("seed"))
               for row in verify.get("planned_runs") or []]
    expected_planned = [(1, "candidate", expected_pair[0]), (1, "incumbent", expected_pair[0]),
                        (2, "candidate", expected_pair[1]), (2, "incumbent", expected_pair[1])]
    if planned != expected_planned or len(verify.get("runs") or []) != 4 or \
            any(row.get("executed") is not True for row in verify.get("runs") or []):
        raise SmokeStop(f"{arm}/{node}__s{seed}: verify runs/roles/charges are incomplete")


def validate_smoke_campaign(target: Path, spec: R.LaunchSpec, arm: str, node: str, seed: int, *,
                            card_to_itself: bool = True) -> dict[str, Any]:
    """Driver-local smoke validation; production C7 deliberately rejects smoke seeds."""
    T.verify_seal(target, required=("run.json", "campaign.json"))
    run = json.loads(_read_file_bytes(target / "run.json", "smoke run record"))
    campaign = json.loads(_read_file_bytes(target / "campaign.json", "smoke campaign record"))
    summary = campaign["summary"]
    if summary["worker_run_cap"] != 20 or summary["llm_call_cap"] != 80 or \
            summary["worker_runs"] > 20 or summary["llm_calls"] > 80 or \
            summary["ended_on"] not in {"worker_runs", "llm_call_cap", "no_fundable_candidate"}:
        raise SmokeStop(f"{arm}/{node}__s{seed}: invalid smoke caps or end reason")
    # C7's production roster intentionally excludes smoke seeds.  Validate the
    # same accounting on a copy with the first production FMNIST seed; the smoke
    # identity and every ledger value remain unchanged.
    account_campaign = dict(campaign)
    account_campaign["instance_seed"] = N.INSTANCE_BLOCKS[N.SMOKE_NODE][0]
    account = O._account_campaign(account_campaign, spec.baseline_policy, production=False)
    O._check_ended_on(account)
    if account["failed_proposals"] or any(
            (entry.get("final_outcome") or {}).get("kind") == "infrastructure_failure" or
            any((row.get("outcome") or {}).get("kind") == "infrastructure_failure"
                for row in (entry.get("runs") or []) + ((entry.get("verify") or {}).get("runs") or []))
            for entry in campaign["ledger"]):
        raise SmokeStop(f"{arm}/{node}__s{seed}: infrastructure loss requires a fresh smoke attempt")
    baseline = [entry for entry in campaign["ledger"] if entry.get("decision") == "baseline"]
    baseline_runs = [row for row in baseline[0].get("runs") or [] if row.get("executed") is True] \
        if len(baseline) == 1 else []
    if len(baseline) != 1 or (baseline[0].get("final_outcome") or {}).get("kind") != "ok" or \
            not baseline_runs:
        raise SmokeStop(f"{arm}/{node}__s{seed}: the charged baseline did not complete successfully")
    baseline_meta = json.loads(_read_file_bytes(
        target / "snapshots" / "runs" / f"{baseline_runs[0]['run_id']}.json", "baseline run record"))
    if (baseline_meta.get("outcome") or {}).get("kind") != "ok":
        raise SmokeStop(f"{arm}/{node}__s{seed}: the charged baseline did not complete successfully")
    executed_rows = [row for entry in campaign["ledger"] for row in entry.get("runs") or []
                     if row.get("executed") is True]
    executed_rows += [row for entry in campaign["ledger"] for row in (entry.get("verify") or {}).get("runs") or []
                      if row.get("executed") is True]
    executed = len(executed_rows)
    if executed < 1 or executed != summary["worker_runs"]:
        raise SmokeStop(f"{arm}/{node}__s{seed}: missing or inconsistent worker executions")
    outcome_counts = dict.fromkeys(("ok", "divergent", "infrastructure_failure"), 0)
    durations = []
    for row in executed_rows:
        meta = json.loads(_read_file_bytes(
            target / "snapshots" / "runs" / f"{row['run_id']}.json", "smoke run record"))
        kind = (meta.get("outcome") or {}).get("kind")
        if kind in outcome_counts:
            outcome_counts[kind] += 1
        elapsed = meta.get("elapsed_seconds")
        if isinstance(elapsed, (int, float)) and math.isfinite(float(elapsed)):
            durations.append(float(elapsed))
    campaign["smoke_validation"] = {
        "baseline_ok": True,
        "run_outcome_counts": outcome_counts,
        "shortest_run_seconds": min(durations) if durations else None,
        "card_to_itself": card_to_itself,
    }
    campaign["card_to_itself"] = card_to_itself
    if arm != "A0":
        if not any(entry.get("control", {}).get("e1") for entry in campaign["ledger"]) or \
                not any(entry.get("control", {}).get("keep") for entry in campaign["ledger"]):
            raise SmokeStop(f"{arm}/{node}__s{seed}: controlled path was not exercised")
    for entry in campaign["ledger"]:
        status = (entry.get("diff_application") or {}).get("status")
        entry_runs = [row for row in entry.get("runs") or [] if row.get("executed") is True]
        if arm == "A0" and entry.get("control"):
            raise SmokeStop(f"{arm}/{node}__s{seed}: A0 must not use a controller")
        if status == "duplicate" and arm == "A0" and not entry_runs:
            raise SmokeStop(f"{arm}/{node}__s{seed}: A0 did not execute an applicable duplicate")
        if status in {"inert", "duplicate"} and arm != "A0" and entry_runs:
            raise SmokeStop(f"{arm}/{node}__s{seed}: controlled arm executed a rule-layer skip")
        if status in {"inert", "duplicate"} and arm != "A0" and \
                (entry.get("control", {}).get("e1") or {}).get("action") != "skip":
            raise SmokeStop(f"{arm}/{node}__s{seed}: controlled rule skip was not recorded")
        _validate_verify_block(entry, spec, arm, node, seed)
    if arm == "A5":
        accepted = any((entry.get("control", {}).get("e1") or {}).get("forecast", {}).get("fallback") is None
                       and (entry.get("control", {}).get("e1") or {}).get("forecast", {}).get("digest") ==
                       spec.pins["a5_model"] for entry in campaign["ledger"])
        if not accepted:
            raise SmokeStop(f"{arm}/{node}__s{seed}: no accepted pinned real-sidecar response")
    if run.get("campaign") != R.campaign_id(spec, arm, node, seed):
        raise SmokeStop(f"{arm}/{node}__s{seed}: campaign identity differs")
    return campaign


def _run_campaigns(spec: R.LaunchSpec, runtime: Mapping[str, Any], deployment: Any, sidecar: Any,
                   out: Path, factory: Callable[..., Any], admission_factory: Callable[..., Any],
                   probe: Callable[..., Any], lease: FileLease) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    done, records, admissions = [], [], []
    current = None
    try:
        for arm in spec.arms:
            for node in spec.nodes:
                for seed in spec.instance_seeds[node]:
                    current = {"arm": arm, "node": node, "instance_seed": seed}
                    worker, placement = admission_factory(spec, runtime, deployment, sidecar, probe, lease)
                    target = out / arm / node / R.instance_id(spec, node, seed)
                    co_tenancy_before = len(getattr(factory, "co_tenancy_records", []))
                    R.run_campaign(spec, arm, node, seed, target, campaign=factory(arm, node, seed),
                                   charges=runtime.get("charges", {}).get(arm, {}),
                                   worker_admission=worker, prechecked=True,
                                   code_state_hasher=getattr(factory, "code_state_hasher", None),
                                   tree_copier=_copy_smoke_code_tree)
                    campaign_card_to_itself = _campaign_card_to_itself(
                        getattr(factory, "co_tenancy_records", [])[co_tenancy_before:])
                    records.append(validate_smoke_campaign(
                        target, spec, arm, node, seed, card_to_itself=campaign_card_to_itself))
                    done.append(R.campaign_id(spec, arm, node, seed))
                    if getattr(factory, "shared_resource_loss_state", {}).get("shared_resource_loss"):
                        raise SmokeStop("shared-card resource loss; the whole smoke needs a fresh attempt root")
                    end_worker, end_placement = admission_factory(spec, runtime, deployment, sidecar, probe, lease)
                    admissions.append({"arm": arm, "node": node, "instance_seed": seed,
                                       "worker": worker, "placement": placement,
                                       "end_worker": end_worker, "end_placement": end_placement})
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
        return launch, records, admissions
    except BaseException as exc:
        try:
            T.write_json_once(out / "CAMPAIGN-STOP.json", {"schema": R.STOP_SCHEMA, "stage": spec.stage,
                                                          "launch_id": spec.launch_id, "campaigns_done": done,
                                                          "failed_unit": current, "admissions": admissions,
                                                          "error": f"{type(exc).__name__}: {exc}"[:2000]})
        except Exception:
            pass
        if isinstance(exc, SmokeStop):
            raise
        raise SmokeStop(f"{type(exc).__name__}: {exc}") from exc


def _fixed_fixture_parts(spec: R.LaunchSpec, runtime: Mapping[str, Any], model_digest: str):
    """Build the fixed E1-record proposal and its identity, offline from the sidecar."""
    from r1.c3 import d3c_features as F
    from r1.c3.train import serialize
    constants = build_constants(runtime["constants_path"], spec.pins["a2_constants"])
    tokenizers = serialize.pool_tokenizers(local_files_only=True)
    raw = _read_authority_bytes(runtime["fixture_e1_record_path"], "fixed E1 fixture",
                                synthetic_fixture=True)
    record = json.loads(raw)
    sigma_node = constants.noise[N.SMOKE_NODE]["sigma_node"]
    online = F.build_online_t1_from_record(
        record, instance_seed=N.SMOKE_INSTANCE_SEEDS[0], node=N.SMOKE_NODE, spec_suite="mlgym",
        sigma_node=sigma_node, model_digest=model_digest, tokenizers=tokenizers)
    if online is None:
        raise SmokeStop("the fixed E1 fixture has no model input")
    identity = {"call_index": record["step"], "record_sha256": hashlib.sha256(raw).hexdigest(),
                "sigma_node": float(sigma_node), "model_digest": model_digest}
    return online, identity


def _fixed_online_fixture(spec: R.LaunchSpec, runtime: Mapping[str, Any], deployment: Any):
    online, _identity = _fixed_fixture_parts(spec, runtime, deployment.digest)
    return online


def build_launch_fixture_receipt(spec: R.LaunchSpec, runtime: Mapping[str, Any]) -> dict[str, Any]:
    """The expected real-sidecar fixture, built without starting or calling the sidecar."""
    online, identity = _fixed_fixture_parts(spec, runtime, spec.pins["a5_model"])
    return {"schema": LAUNCH_FIXTURE_SCHEMA, "pass": True, **identity,
            "features_bytes_sha256": hashlib.sha256(online.features_bytes).hexdigest(),
            "prompt_bytes_sha256": hashlib.sha256(online.prompt_bytes).hexdigest(),
            "model_input_bytes_sha256": hashlib.sha256(online.model_input_bytes).hexdigest(),
            "cache_key": online.cache_key}


def _fault_forecaster(spec: R.LaunchSpec, runtime: Mapping[str, Any], deployment: Any):
    from r1.c3 import d3c_sidecar
    from r1.c3.d3 import adapter
    constants = build_constants(runtime["constants_path"], spec.pins["a2_constants"])
    online = _fixed_online_fixture(spec, runtime, deployment)
    fallback = adapter.build_prior("A1", N.SMOKE_NODE, _prior_constants(constants))
    return (lambda prior: d3c_sidecar.forecast_online(deployment, prior, online), fallback)


def _exercise_real_sidecar_fixture(spec: R.LaunchSpec, runtime: Mapping[str, Any], deployment: Any,
                                   factory: Any) -> dict[str, Any]:
    """POST the fixed audited-free fixture through the real owned A5 process."""
    online, identity = _fixed_fixture_parts(spec, runtime, deployment.digest)
    forecast = factory.timed_a5_forecast(online)
    probs = tuple(float(value) for value in forecast.probs)
    if forecast.fallback is not None or len(probs) != 12 or any(not math.isfinite(value) or value < 0 for value in probs) or \
            not math.isclose(math.fsum(probs), 1.0, rel_tol=0.0, abs_tol=1e-6) or \
            forecast.digest != deployment.digest or forecast.version != deployment.version:
        raise SmokeStop("the real sidecar fixture did not return 12 finite normalized pinned probabilities")
    record = {"pass": True, "forecast_digest": forecast.digest, "forecast_version": forecast.version,
              "latency_s": forecast.latency_s, **identity, "cache_key": online.cache_key,
              "features_bytes_sha256": hashlib.sha256(online.features_bytes).hexdigest(),
              "prompt_bytes_sha256": hashlib.sha256(online.prompt_bytes).hexdigest(),
              "model_input_bytes_sha256": hashlib.sha256(online.model_input_bytes).hexdigest(),
              "protected_partition_reads": 0}
    prior = factory.a5_prior
    prior.forecasts = 0
    prior.fallbacks = 0
    return record


def _ledger_a5_counts(records: list[dict[str, Any]]) -> tuple[int, int]:
    forecasts = fallbacks = 0
    for campaign in records:
        if campaign["arm"] != "A5":
            continue
        for entry in campaign["ledger"]:
            forecast = (entry.get("control", {}).get("e1") or {}).get("forecast")
            if isinstance(forecast, dict) and forecast.get("digest"):
                forecasts += 1
                fallbacks += int(bool(forecast.get("fallback")))
    return forecasts, fallbacks


def _cleanup(sidecar: Any, lease: Any, sidecar_started: bool) -> list[str]:
    errors: list[str] = []
    if sidecar_started and sidecar is not None:
        try:
            sidecar.stop()
        except BaseException as exc:
            errors.append(f"sidecar cleanup: {type(exc).__name__}: {exc}")
    if lease is not None:
        try:
            lease.release()
        except BaseException as exc:
            errors.append(f"lease cleanup: {type(exc).__name__}: {exc}")
    return errors


def run_smoke(note_path: str | Path, note_sha256: str, launch_path: str | Path, runtime_path: str | Path,
              out_root: str | Path, *, binding_path: str | Path, binding_sha256: str,
              campaign_factory=None, admission_factory=None,
              fault_exerciser: Callable[[Any], dict[str, Any]] | None = None,
              sidecar_factory=None, lease_factory=FileLease, probe=LocalHostProbe()) -> dict[str, Any]:
    """Run one fresh, approved eight-campaign smoke attempt, or refuse before creation."""
    note, note_digest = load_signed_note(note_path, note_sha256)
    binding = load_launch_binding(binding_path, binding_sha256, note_digest)
    launch_raw = _read_authority_bytes(launch_path, "D.3c launch spec")
    launch_digest = hashlib.sha256(launch_raw).hexdigest()
    try:
        spec = R.LaunchSpec.from_launch(json.loads(launch_raw.decode("utf-8")))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise SmokeStop(f"the D.3c launch spec is invalid: {exc}") from exc
    if spec.stage != R.SMOKE_STAGE:
        raise SmokeStop("the live smoke driver accepts only stage d3c_smoke")
    runtime, runtime_digest = load_runtime(runtime_path, spec.notes.get("smoke_runtime_sha256", ""))
    focused_outputs = validate_bindings(note, spec, runtime, launch_spec_sha256=launch_digest,
                                         runtime_sha256=runtime_digest, binding=binding)
    validate_runtime_files(spec, runtime)
    launch_fixture = _validate_launch_fixture_receipt(binding, runtime, spec)
    namespace_check = R.check_preconditions(spec)
    if namespace_check.get("verdict") != "PASS":
        raise SmokeStop("the D.3c namespace preconditions did not pass")
    repo = Path(__file__).resolve().parents[2]
    if Path(note_path).resolve().is_relative_to(repo) or Path(binding_path).resolve().is_relative_to(repo):
        raise SmokeStop("the signed note and addendum must stay outside the launch checkout")
    out_candidate = Path(out_root).resolve()
    for label, root in (("paper checkout", repo), ("harness checkout", Path(runtime["harness_root"])),
                        ("node tree", Path(runtime["node_dir"]))):
        if out_candidate.is_relative_to(root.resolve()):
            raise SmokeStop(f"the smoke output root must stay outside the {label}")
    out = _validate_attempt_root_binding(spec, binding, out_root)
    prior_attempts = _validate_prior_attempts(binding, spec, out, note=note,
                                              harness_root=Path(runtime["harness_root"]))
    if out.exists() or out.is_symlink():
        raise SmokeStop("the smoke attempt root exists; attempts never resume")
    try:
        refuse_sealed(out)
    except RuntimeError as exc:
        raise SmokeStop("the smoke attempt root is inside a sealed tree") from exc
    live = campaign_factory is None
    if live:
        _validate_live_checkout(repo, spec)
        _validate_harness_checkout(runtime, spec)
    out.mkdir(parents=True, exist_ok=False)
    lease = None
    sidecar = None
    sidecar_started = False
    cleaned = False
    lease_started = None
    fault_record: dict[str, Any] = {}
    real_fixture: dict[str, Any] | None = None
    runtime_attestation: dict[str, Any] | None = None
    records: list[dict[str, Any]] = []
    admissions: list[dict[str, Any]] = []
    done: list[str] = []
    try:
        if live:
            runtime_attestation = _validate_live_runtime(runtime, spec)
            deployment = load_deployment(spec, runtime)[0]
        else:
            deployment = SimpleNamespace(digest=spec.pins["a5_model"], version="A5/d3c-smoke")
        sidecar = (sidecar_factory or (lambda _runtime, _deployment: ProcessSidecar(
            _runtime, _deployment, log_path=out / "sidecar.log")))(runtime, deployment)
        def exercise_faults(dep):
            forecaster, fallback = _fault_forecaster(spec, runtime, dep)
            return exercise_sidecar_faults(dep, forecaster, fallback_prior=fallback)
        fault_exerciser = fault_exerciser or exercise_faults
        fault_record = fault_exerciser(deployment)
        lease = lease_factory(runtime["lease_paths"])
        lease.acquire()
        lease_started = time.monotonic()
        (admission_factory or _admissions)(spec, runtime, deployment, None, probe, lease)
        sidecar.start()
        sidecar_started = True
        sidecar.wait_healthy()
        (admission_factory or _admissions)(spec, runtime, deployment, sidecar, probe, lease)
        if live:
            campaign_factory = build_campaign_factory(
                spec, runtime, out, sidecar_url=runtime["sidecar_url"], deployment=deployment,
                sidecar_pid=sidecar.pid)
            real_fixture = _exercise_real_sidecar_fixture(spec, runtime, deployment, campaign_factory)
            _check_launch_fixture(real_fixture, launch_fixture)
        launch, records, admissions = _run_campaigns(
            spec, runtime, deployment, sidecar, out, campaign_factory,
            admission_factory or _admissions, probe, lease)
        done = list(launch["campaigns"])
        cleanup_errors = _cleanup(sidecar, lease, sidecar_started)
        if cleanup_errors:
            raise SmokeStop(f"post-campaign cleanup failed: {cleanup_errors}")
        cleaned = True
        prior = getattr(campaign_factory, "a5_prior", None)
        forecasts = int(getattr(prior, "forecasts", 0))
        fallbacks = int(getattr(prior, "fallbacks", 0))
        ledger_forecasts, ledger_fallbacks = _ledger_a5_counts(records)
        if (forecasts, fallbacks) != (ledger_forecasts, ledger_fallbacks):
            raise SmokeStop("A5 in-memory forecast counters differ from the sealed campaign ledgers")
        share = fallbacks / forecasts if forecasts else 0.0
        overlap = _interval_overlap_count(getattr(campaign_factory, "forecast_intervals", []),
                                          getattr(campaign_factory, "worker_intervals", []))
        co_tenancy = list(getattr(campaign_factory, "co_tenancy_records", []))
        sidecar_peak = max([getattr(campaign_factory, "shared_resource_loss_state", {}).get(
            "sidecar_peak_memory_mib", 0)] + [row.get("sidecar_peak_memory_mib", 0) for row in co_tenancy])
        stop_reasons = []
        if getattr(campaign_factory, "shared_resource_loss_state", {}).get("shared_resource_loss"):
            stop_reasons.append("shared_card_resource_loss")
        if getattr(campaign_factory, "shared_resource_loss_state", {}).get("infrastructure_failure"):
            stop_reasons.append("infrastructure_failure")
        if forecasts == 0:
            stop_reasons.append("no_fresh_a5_forecasts")
        if share > 0.01:
            stop_reasons.append("a5_fallbacks_above_one_percent")
        if live and overlap:
            stop_reasons.append("a5_forecast_overlapped_worker_run")
        stop = bool(stop_reasons)
        summary = {"schema": SUMMARY_SCHEMA, "verdict": "STOP" if stop else "PASS",
                   "classification": "ENGINEERING_ONLY", "evidence_authority": False,
                   "note_sha256": note_digest, "launch_binding_sha256": binding_sha256,
                   "launch_spec_sha256": launch_digest, "runtime_sha256": runtime_digest,
                   "final_fixture_receipt_sha256": binding["final_fixture_receipt_sha256"],
                   "matched_suite_receipt_sha256": binding["matched_suite_receipt_sha256"],
                   "launch_fixture_receipt_sha256": binding["launch_fixture_receipt_sha256"],
                   "prior_attempts_sha256": binding["prior_attempts_sha256"],
                   "launch": launch, "campaigns": records, "admissions": admissions,
                   "lease_held_seconds": time.monotonic() - lease_started if lease_started is not None else 0.0,
                   "fault_injection": fault_record, "real_sidecar_fixture": real_fixture,
                   "namespace_check": namespace_check, "prior_attempts": prior_attempts,
                   "focused_checks": focused_outputs,
                   "runtime_attestation": runtime_attestation, "co_tenancy": co_tenancy,
                   "sidecar_peak_memory_mib": sidecar_peak,
                   "forecast_intervals": list(getattr(campaign_factory, "forecast_intervals", [])),
                   "worker_intervals": list(getattr(campaign_factory, "worker_intervals", [])),
                   "proposer_intervals": list(getattr(campaign_factory, "proposer_intervals", [])),
                   "forecast_worker_overlap_count": overlap,
                   "cleanup": {"sidecar_stopped": True, "lease_released": True, "errors": []},
                   "a5": {"forecasts": forecasts, "fallbacks": fallbacks, "share": share,
                          "ledger_forecasts": ledger_forecasts, "ledger_fallbacks": ledger_fallbacks,
                          "threshold": 0.01, "stop": stop, "stop_reasons": stop_reasons}}
        T.write_json_once(out / "smoke-summary.json", summary)
        T.seal(out)
        if stop:
            raise SmokeStop(f"smoke acceptance STOP: {stop_reasons}")
        return summary
    except BaseException as exc:
        cleanup_errors = [] if cleaned else _cleanup(sidecar, lease, sidecar_started)
        cleaned = True
        summary_path = out / "smoke-summary.json"
        if summary_path.is_file():
            prior_summary = json.loads(_read_file_bytes(summary_path, "smoke summary"))
            if prior_summary.get("verdict") == "PASS":
                os.replace(summary_path, out / "smoke-summary.invalid.json")
        campaign_stop = None
        if (out / "CAMPAIGN-STOP.json").is_file():
            campaign_stop = json.loads(_read_file_bytes(out / "CAMPAIGN-STOP.json", "campaign STOP record"))
            done = campaign_stop.get("campaigns_done", done)
            admissions = campaign_stop.get("admissions", admissions)
        payload = {"schema": R.STOP_SCHEMA, "stage": spec.stage, "launch_id": spec.launch_id,
                   "classification": "ENGINEERING_ONLY", "evidence_authority": False,
                   "attempt": spec.attempt, "paper_commit": spec.paper_commit,
                   "harness_commit": spec.harness_commit, "pins": dict(spec.pins),
                   "note_sha256": note_digest, "launch_binding_sha256": binding_sha256,
                   "launch_spec_sha256": launch_digest, "runtime_sha256": runtime_digest,
                   "final_fixture_receipt_sha256": binding["final_fixture_receipt_sha256"],
                   "matched_suite_receipt_sha256": binding["matched_suite_receipt_sha256"],
                   "launch_fixture_receipt_sha256": binding["launch_fixture_receipt_sha256"],
                   "prior_attempts_sha256": binding["prior_attempts_sha256"],
                   "campaigns_done": done, "failed_unit": campaign_stop.get("failed_unit") if campaign_stop else None,
                   "admissions": admissions,
                   "lease_held_seconds": time.monotonic() - lease_started if lease_started is not None else 0.0,
                   "fault_injection": fault_record, "real_sidecar_fixture": real_fixture,
                   "namespace_check": namespace_check, "prior_attempts": prior_attempts,
                   "focused_checks": focused_outputs,
                   "runtime_attestation": runtime_attestation,
                   "co_tenancy": list(getattr(campaign_factory, "co_tenancy_records", [])),
                   "forecast_intervals": list(getattr(campaign_factory, "forecast_intervals", [])),
                   "worker_intervals": list(getattr(campaign_factory, "worker_intervals", [])),
                   "proposer_intervals": list(getattr(campaign_factory, "proposer_intervals", [])),
                   "cleanup_errors": cleanup_errors, "campaign_stop": campaign_stop,
                   "error": f"{type(exc).__name__}: {exc}"[:2000]}
        if not (out / "STOP.json").exists():
            T.write_json_once(out / "STOP.json", payload)
        else:
            T.write_json_once(out / "SMOKE-CONTEXT.json", payload)
        T.seal(out)
        if isinstance(exc, SmokeStop):
            raise
        raise SmokeStop(f"{type(exc).__name__}: {exc}") from exc


def build_launch_fixture_main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Build the D.3c launch-fixture receipt offline (no sidecar, lease or model load).")
    parser.add_argument("--launch", required=True)
    parser.add_argument("--runtime", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    launch_raw = _read_authority_bytes(args.launch, "D.3c launch spec")
    try:
        spec = R.LaunchSpec.from_launch(json.loads(launch_raw.decode("utf-8")))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise SmokeStop(f"the D.3c launch spec is invalid: {exc}") from exc
    runtime, _runtime_digest = load_runtime(args.runtime, spec.notes.get("smoke_runtime_sha256", ""))
    _check_file_pin(runtime["constants_path"], spec.pins["a2_constants"], "A2 constants")
    _check_file_pin(runtime["fixture_e1_record_path"], runtime["fixture_e1_record_sha256"],
                    "fixed E1 fixture")
    receipt = build_launch_fixture_receipt(spec, runtime)
    output = Path(args.output)
    if output.exists() or output.is_symlink():
        raise SmokeStop("the launch-fixture receipt output exists")
    output.parent.mkdir(parents=True, exist_ok=True)
    T.write_json_once(output, receipt)
    print(json.dumps({"output": str(output), "sha256": sha256_file(output)}, sort_keys=True))
    return 0


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--build-launch-fixture" in argv:
        return build_launch_fixture_main([arg for arg in argv if arg != "--build-launch-fixture"])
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
