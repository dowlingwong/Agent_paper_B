"""D.3c C8: A5 sidecar placement and free-memory admission (ENGINEERING code).

Q6(a) puts the A5 sidecar on the TASL-2 card beside the worker when the
measured memory fits and the sidecar is idle while a run trains; otherwise
Q6(d) fixes another card for all A5 campaigns.  This unit turns one read-only
host observation into a fail-closed admission record.  It does not start the
service, take a lease, launch a campaign or read any label/evaluation value.

The numbers are measurements, not guesses: the caller supplies the measured
worker reserve, the measured sidecar peak plus headroom, and the free memory at
admission.  The record keeps only process counts and memory totals for other
users (R1-CARD-SHARE), never their PIDs or command lines.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

from r1.c3.analysis_guard import refuse_sealed
from r1.c3.d3.launch import memory_fit

SCHEMA = "r1_d3c_sidecar_placement/v1"
REQUEST_SCHEMA = "r1_d3c_sidecar_request/v1"
OBSERVED_SCHEMA = "r1_d3c_host_observation/v1"
SEAL = "SHA256SUMS"
MODES = ("beside_worker", "fixed_card")
_UUID = re.compile(r"^(GPU|MIG)-[0-9A-Za-z][0-9A-Za-z/\-]{7,}$")
_HEX = "0123456789abcdef"


class D3CPlacementError(ValueError):
    """A malformed placement request or observation."""


@dataclass(frozen=True)
class Request:
    host: str
    mode: str
    worker_gpu_uuid: str
    sidecar_gpu_uuid: str
    endpoint_gpu_uuid: str
    required_worker_mib: int
    required_sidecar_mib: int
    headroom_mib: int
    max_foreign_processes: int = 0
    deployment_digest: str | None = None
    lease_path: str | None = None

    @classmethod
    def from_mapping(cls, payload: Any) -> "Request":
        if not isinstance(payload, dict) or payload.get("schema") != REQUEST_SCHEMA:
            raise D3CPlacementError(f"D.3c placement request must use {REQUEST_SCHEMA}")
        expected = {"schema", "host", "mode", "worker_gpu_uuid", "sidecar_gpu_uuid", "endpoint_gpu_uuid",
                    "required_worker_mib", "required_sidecar_mib", "headroom_mib", "max_foreign_processes",
                    "deployment_digest", "lease_path"}
        if set(payload) != expected:
            raise D3CPlacementError("D.3c placement request has missing or unexpected fields")
        if not isinstance(payload["host"], str) or not payload["host"].strip():
            raise D3CPlacementError("D.3c placement host must be a non-empty string")
        if payload["mode"] not in MODES:
            raise D3CPlacementError(f"D.3c placement mode must be one of {MODES}")
        for key in ("worker_gpu_uuid", "sidecar_gpu_uuid", "endpoint_gpu_uuid"):
            if not isinstance(payload[key], str) or not _UUID.fullmatch(payload[key]):
                raise D3CPlacementError(f"D.3c {key} must be a GPU UUID")
        for key in ("required_worker_mib", "required_sidecar_mib", "headroom_mib"):
            if type(payload[key]) is not int or payload[key] < 0:
                raise D3CPlacementError(f"D.3c {key} must be a non-negative integer")
        if payload["required_sidecar_mib"] < 1:
            raise D3CPlacementError("D.3c sidecar reserve must be positive")
        if payload["mode"] == "beside_worker" and payload["required_worker_mib"] < 1:
            raise D3CPlacementError("D.3c beside_worker needs a positive worker reserve")
        if type(payload["max_foreign_processes"]) is not int or payload["max_foreign_processes"] < 0:
            raise D3CPlacementError("D.3c max_foreign_processes must be a non-negative integer")
        digest = payload["deployment_digest"]
        if not isinstance(digest, str) or len(digest) != 64 or any(c not in _HEX for c in digest):
            raise D3CPlacementError("D.3c deployment_digest must be a pinned sha256")
        lease = payload["lease_path"]
        if not isinstance(lease, str) or not lease.strip():
            raise D3CPlacementError("D.3c lease_path must be a non-empty string")
        return cls(host=payload["host"], mode=payload["mode"],
                   worker_gpu_uuid=payload["worker_gpu_uuid"], sidecar_gpu_uuid=payload["sidecar_gpu_uuid"],
                   endpoint_gpu_uuid=payload["endpoint_gpu_uuid"],
                   required_worker_mib=payload["required_worker_mib"],
                   required_sidecar_mib=payload["required_sidecar_mib"],
                   headroom_mib=payload["headroom_mib"],
                   max_foreign_processes=payload["max_foreign_processes"],
                   deployment_digest=digest, lease_path=lease)

    def validate(self) -> None:
        if self.mode == "beside_worker" and not (
                self.worker_gpu_uuid == self.sidecar_gpu_uuid == self.endpoint_gpu_uuid):
            raise D3CPlacementError("beside_worker needs the worker, sidecar and endpoint on one GPU UUID")
        if self.mode == "fixed_card":
            if self.sidecar_gpu_uuid != self.endpoint_gpu_uuid:
                raise D3CPlacementError("fixed_card needs the sidecar and endpoint on the fixed GPU UUID")
            if self.sidecar_gpu_uuid == self.worker_gpu_uuid:
                raise D3CPlacementError("fixed_card must use a card other than the worker's; use beside_worker")


@dataclass(frozen=True)
class Observation:
    host: str
    gpu_uuid: str
    memory_total_mib: int
    memory_free_mib: int
    compute_apps: tuple[Mapping[str, Any], ...]
    own_pids: tuple[int, ...]
    sidecar_idle: bool
    lease_held: bool
    endpoint_gpu_uuid: str
    timestamp: str
    endpoint_digest: str | None = None

    @classmethod
    def from_mapping(cls, payload: Any) -> "Observation":
        if not isinstance(payload, dict) or payload.get("schema") != OBSERVED_SCHEMA:
            raise D3CPlacementError(f"D.3c host observation must use {OBSERVED_SCHEMA}")
        expected = {"schema", "host", "gpu_uuid", "memory_total_mib", "memory_free_mib", "compute_apps",
                    "own_pids", "sidecar_idle", "lease_held", "endpoint_gpu_uuid", "timestamp",
                    "endpoint_digest"}
        if set(payload) != expected:
            raise D3CPlacementError("D.3c host observation has missing or unexpected fields")
        if not isinstance(payload["host"], str) or not isinstance(payload["timestamp"], str):
            raise D3CPlacementError("D.3c observation host/timestamp must be strings")
        if not isinstance(payload["gpu_uuid"], str) or not _UUID.fullmatch(payload["gpu_uuid"]):
            raise D3CPlacementError("D.3c observation gpu_uuid must be a GPU UUID")
        if not isinstance(payload["endpoint_gpu_uuid"], str) or not _UUID.fullmatch(payload["endpoint_gpu_uuid"]):
            raise D3CPlacementError("D.3c observation endpoint_gpu_uuid must be a GPU UUID")
        for key in ("memory_total_mib", "memory_free_mib"):
            if type(payload[key]) is not int or payload[key] < 0:
                raise D3CPlacementError(f"D.3c observation {key} must be a non-negative integer")
        if payload["memory_free_mib"] > payload["memory_total_mib"]:
            raise D3CPlacementError("D.3c observation free memory exceeds total memory")
        apps = payload["compute_apps"]
        if not isinstance(apps, list) or any(not isinstance(row, dict) for row in apps):
            raise D3CPlacementError("D.3c observation compute_apps must be a list of objects")
        own = payload["own_pids"]
        if not isinstance(own, list) or any(type(pid) is not int or pid <= 0 for pid in own):
            raise D3CPlacementError("D.3c observation own_pids must be positive integers")
        if type(payload["sidecar_idle"]) is not bool or type(payload["lease_held"]) is not bool:
            raise D3CPlacementError("D.3c observation sidecar_idle/lease_held must be booleans")
        digest = payload["endpoint_digest"]
        if digest is not None and (not isinstance(digest, str) or len(digest) != 64 or
                                   any(c not in _HEX for c in digest)):
            raise D3CPlacementError("D.3c endpoint_digest must be a sha256 or null")
        return cls(host=payload["host"], gpu_uuid=payload["gpu_uuid"],
                   memory_total_mib=payload["memory_total_mib"], memory_free_mib=payload["memory_free_mib"],
                   compute_apps=tuple(dict(row) for row in apps), own_pids=tuple(own),
                   sidecar_idle=payload["sidecar_idle"], lease_held=payload["lease_held"],
                   endpoint_gpu_uuid=payload["endpoint_gpu_uuid"], timestamp=payload["timestamp"],
                   endpoint_digest=digest)


def card_processes(compute_apps: Sequence[Mapping[str, Any]], own_pids: Sequence[int],
                   uuid: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Public helper: (own, foreign) compute rows on *uuid*; unattributed rows are foreign."""
    own = set(int(pid) for pid in own_pids)
    own_rows: list[dict[str, Any]] = []
    foreign: list[dict[str, Any]] = []
    for row in compute_apps:
        row_uuid = row.get("gpu_uuid")
        if row_uuid is not None and row_uuid != uuid:
            continue
        pid = row.get("pid")
        if type(pid) is not int:
            foreign.append(dict(row))
        elif pid in own:
            own_rows.append(dict(row))
        else:
            foreign.append(dict(row))
    return own_rows, foreign


def foreign_summary(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Public helper: count and memory of foreign processes (no identities)."""
    return _foreign_summary(rows)


def _apps_on_card(observation: Observation, uuid: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Return (own rows, foreign rows) on *uuid*; an unattributed row is foreign."""
    own: list[dict[str, Any]] = []
    foreign: list[dict[str, Any]] = []
    for row in observation.compute_apps:
        row_uuid = row.get("gpu_uuid")
        if row_uuid is not None and row_uuid != uuid:
            continue
        pid = row.get("pid")
        if type(pid) is not int:
            foreign.append(dict(row))
        elif pid in observation.own_pids:
            own.append(dict(row))
        else:
            foreign.append(dict(row))
    return own, foreign


def _foreign_summary(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    total = 0
    unknown = 0
    for row in rows:
        value = row.get("used_memory_mib", row.get("used_memory"))
        if value is None or str(value).strip() in ("", "N/A", "[N/A]", "Not Supported"):
            unknown += 1
            continue
        try:
            total += int(float(str(value).replace("MiB", "").strip()))
        except ValueError as exc:
            raise D3CPlacementError("D.3c foreign process memory is malformed") from exc
    return {"count": len(rows), "used_memory_mib": total, "unknown_memory_count": unknown}


def _evaluate(request: Request, *, host: str, gpu_uuid: str, endpoint_gpu_uuid: str,
              endpoint_digest: str | None, sidecar_idle: bool, lease_held: bool,
              memory_total_mib: int, memory_free_mib: int,
              foreign: Mapping[str, Any]) -> dict[str, Any]:
    """Recompute every admission check from the stored values (no identities)."""
    reasons: list[str] = []
    if request.host != host:
        reasons.append(f"host mismatch: request {request.host!r}, observation {host!r}")
    if endpoint_gpu_uuid != request.endpoint_gpu_uuid:
        reasons.append("endpoint GPU UUID differs from the request")
    if gpu_uuid != request.sidecar_gpu_uuid:
        reasons.append("the observed card is not the requested sidecar card")
    if endpoint_digest != request.deployment_digest:
        reasons.append("the endpoint deployment digest differs from the pinned A5 deployment")
    if request.mode == "beside_worker" and not sidecar_idle:
        reasons.append("the sidecar is not idle while the worker trains (Q6(a) condition)")
    if not lease_held:
        reasons.append("the per-card lease is not held")
    count = foreign.get("count")
    unknown = foreign.get("unknown_memory_count")
    if type(count) is not int or count < 0 or type(unknown) is not int or unknown < 0 or unknown > count:
        raise D3CPlacementError("D.3c placement foreign summary is malformed")
    if count > request.max_foreign_processes:
        reasons.append(f"foreign process count {count} > {request.max_foreign_processes}")
    if unknown:
        reasons.append("a foreign process has unknown memory (fail closed)")

    if request.mode == "beside_worker":
        required = request.required_worker_mib + request.required_sidecar_mib + request.headroom_mib
        free_basis = "worker+sidecar+headroom"
    else:
        required = request.required_sidecar_mib + request.headroom_mib
        free_basis = "sidecar+headroom"
    if memory_total_mib < required:
        reasons.append(f"card total {memory_total_mib} MiB < required {required} MiB")
    if memory_fit(required, memory_free_mib) != "pass":
        reasons.append(f"free memory {memory_free_mib} MiB < required {required} MiB ({free_basis})")
    checks = {
        "host": request.host == host,
        "same_card": request.mode != "beside_worker" or
        request.worker_gpu_uuid == request.sidecar_gpu_uuid == request.endpoint_gpu_uuid,
        "endpoint_uuid": endpoint_gpu_uuid == request.endpoint_gpu_uuid,
        "deployment_digest": endpoint_digest == request.deployment_digest,
        "sidecar_idle": request.mode != "beside_worker" or sidecar_idle,
        "lease": lease_held,
        "foreign_processes": count <= request.max_foreign_processes and unknown == 0,
        "memory": memory_total_mib >= required and memory_fit(required, memory_free_mib) == "pass",
    }
    return {"reasons": reasons, "checks": checks, "required_mib": required,
            "free_basis": free_basis, "verdict": "PASS" if not reasons else "FAIL"}


def admit(request: Request, observation: Observation) -> dict[str, Any]:
    """Return a fail-closed admission record (``verdict`` is PASS or FAIL)."""
    request.validate()
    _own, foreign_rows = _apps_on_card(observation, request.sidecar_gpu_uuid)
    summary = _foreign_summary(foreign_rows)
    evaluated = _evaluate(
        request, host=observation.host, gpu_uuid=observation.gpu_uuid,
        endpoint_gpu_uuid=observation.endpoint_gpu_uuid,
        endpoint_digest=observation.endpoint_digest, sidecar_idle=observation.sidecar_idle,
        lease_held=observation.lease_held, memory_total_mib=observation.memory_total_mib,
        memory_free_mib=observation.memory_free_mib, foreign=summary)
    return {
        "schema": SCHEMA, "verdict": evaluated["verdict"], "reasons": evaluated["reasons"],
        "request": {"schema": REQUEST_SCHEMA, **request.__dict__,
                    "deployment_digest": request.deployment_digest,
                    "lease_path": request.lease_path},
        "observation": {
            "host": observation.host, "gpu_uuid": observation.gpu_uuid,
            "memory_total_mib": observation.memory_total_mib,
            "memory_free_mib": observation.memory_free_mib,
            "sidecar_idle": observation.sidecar_idle, "lease_held": observation.lease_held,
            "endpoint_gpu_uuid": observation.endpoint_gpu_uuid,
            "endpoint_digest": observation.endpoint_digest, "timestamp": observation.timestamp,
        },
        "foreign": summary,
        "required_mib": evaluated["required_mib"], "free_mib": observation.memory_free_mib,
        "free_basis": evaluated["free_basis"], "checks": evaluated["checks"],
    }


def _validate_record(record: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(record, Mapping) or record.get("schema") != SCHEMA:
        raise D3CPlacementError("D.3c placement receipt has the wrong schema")
    verdict, reasons, checks = record.get("verdict"), record.get("reasons"), record.get("checks")
    if verdict not in ("PASS", "FAIL") or not isinstance(reasons, list) or not isinstance(checks, dict):
        raise D3CPlacementError("D.3c placement receipt is malformed")
    if any(not isinstance(reason, str) for reason in reasons) or \
            any(type(value) is not bool for value in checks.values()):
        raise D3CPlacementError("D.3c placement receipt reasons/checks are malformed")
    request = Request.from_mapping(record.get("request"))
    request.validate()
    observation = record.get("observation")
    foreign = record.get("foreign")
    if not isinstance(observation, Mapping) or not isinstance(foreign, Mapping):
        raise D3CPlacementError("D.3c placement receipt is missing its observation or foreign summary")
    for key in ("memory_total_mib", "memory_free_mib"):
        if type(observation.get(key)) is not int or observation[key] < 0:
            raise D3CPlacementError(f"D.3c placement receipt observation {key} is malformed")
    if observation["memory_free_mib"] > observation["memory_total_mib"]:
        raise D3CPlacementError("D.3c placement receipt free memory exceeds total memory")
    for key in ("sidecar_idle", "lease_held"):
        if type(observation.get(key)) is not bool:
            raise D3CPlacementError(f"D.3c placement receipt observation {key} is malformed")
    for key in ("host", "gpu_uuid", "endpoint_gpu_uuid", "timestamp"):
        if not isinstance(observation.get(key), str) or not observation[key].strip():
            raise D3CPlacementError(f"D.3c placement receipt observation {key} is malformed")
    for key in ("gpu_uuid", "endpoint_gpu_uuid"):
        if not _UUID.fullmatch(observation[key]):
            raise D3CPlacementError(f"D.3c placement receipt observation {key} is not a GPU UUID")
    digest = observation.get("endpoint_digest")
    if digest is not None and (not isinstance(digest, str) or len(digest) != 64 or
                               any(c not in _HEX for c in digest)):
        raise D3CPlacementError("D.3c placement receipt observation endpoint_digest is malformed")
    evaluated = _evaluate(
        request, host=observation.get("host"), gpu_uuid=observation.get("gpu_uuid"),
        endpoint_gpu_uuid=observation.get("endpoint_gpu_uuid"),
        endpoint_digest=observation.get("endpoint_digest"),
        sidecar_idle=observation.get("sidecar_idle"), lease_held=observation.get("lease_held"),
        memory_total_mib=observation.get("memory_total_mib"),
        memory_free_mib=observation.get("memory_free_mib"), foreign=foreign)
    if verdict != evaluated["verdict"] or reasons != evaluated["reasons"] or checks != evaluated["checks"] or \
            record.get("required_mib") != evaluated["required_mib"] or \
            record.get("free_mib") != observation.get("memory_free_mib") or \
            record.get("free_basis") != evaluated["free_basis"]:
        raise D3CPlacementError("D.3c placement receipt does not recompute to its own verdict")
    if verdict == "PASS" and (reasons or not all(checks.values())):
        raise D3CPlacementError("D.3c PASS receipt carries a failed check or a reason")
    if verdict == "FAIL" and (not reasons or all(checks.values())):
        raise D3CPlacementError("D.3c FAIL receipt is not tied to a failed check")
    return dict(record)


def require_admitted(record: Mapping[str, Any]) -> dict[str, Any]:
    """Raise unless an admission record is a validated PASS."""
    checked = _validate_record(record)
    if checked["verdict"] != "PASS":
        raise D3CPlacementError(f"D.3c sidecar placement is not admitted: {checked['reasons']}")
    return checked


def write_admission(record: Mapping[str, Any], path: str | Path) -> str:
    """Write one validated admission receipt once; return its sha256."""
    checked = _validate_record(record)
    path = Path(path)
    try:
        refuse_sealed(path)
    except RuntimeError as exc:
        raise D3CPlacementError("D.3c placement refuses an r1_sealed receipt path") from exc
    if path.exists() or path.is_symlink():
        raise D3CPlacementError(f"D.3c placement receipt already exists: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(checked, indent=1, sort_keys=True, allow_nan=False) + "\n"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
    except BaseException:
        path.unlink(missing_ok=True)
        raise
    return hashlib.sha256(text.encode()).hexdigest()


def from_payloads(request_payload: Any, observation_payload: Any) -> dict[str, Any]:
    return admit(Request.from_mapping(request_payload), Observation.from_mapping(observation_payload))


__all__ = [
    "D3CPlacementError", "MODES", "OBSERVED_SCHEMA", "Observation", "REQUEST_SCHEMA", "Request", "SCHEMA",
    "admit", "card_processes", "foreign_summary", "from_payloads", "require_admitted", "write_admission",
]
