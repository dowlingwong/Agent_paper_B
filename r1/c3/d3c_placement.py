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
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping, Sequence

from r1.c3.d3.launch import memory_fit, parse_other_processes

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
        if type(payload["max_foreign_processes"]) is not int or payload["max_foreign_processes"] < 0:
            raise D3CPlacementError("D.3c max_foreign_processes must be a non-negative integer")
        digest = payload["deployment_digest"]
        if digest is not None and (not isinstance(digest, str) or len(digest) != 64 or
                                   any(c not in _HEX for c in digest)):
            raise D3CPlacementError("D.3c deployment_digest must be a sha256 or null")
        lease = payload["lease_path"]
        if lease is not None and not isinstance(lease, str):
            raise D3CPlacementError("D.3c lease_path must be a string or null")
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
        if self.mode == "fixed_card" and not (self.sidecar_gpu_uuid == self.endpoint_gpu_uuid):
            raise D3CPlacementError("fixed_card needs the sidecar and endpoint on the fixed GPU UUID")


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


def admit(request: Request, observation: Observation) -> dict[str, Any]:
    """Return a fail-closed admission record (``verdict`` is PASS or FAIL)."""
    request.validate()
    reasons: list[str] = []
    if request.host != observation.host:
        reasons.append(f"host mismatch: request {request.host!r}, observation {observation.host!r}")
    if observation.endpoint_gpu_uuid != request.endpoint_gpu_uuid:
        reasons.append("endpoint GPU UUID differs from the request")
    if observation.gpu_uuid != request.sidecar_gpu_uuid:
        reasons.append("the observed card is not the requested sidecar card")
    if request.deployment_digest is not None and observation.endpoint_digest != request.deployment_digest:
        reasons.append("the endpoint deployment digest differs from the pinned A5 deployment")
    if request.mode == "beside_worker" and not observation.sidecar_idle:
        reasons.append("the sidecar is not idle while the worker trains (Q6(a) condition)")
    if request.lease_path is not None and not observation.lease_held:
        reasons.append("the per-card lease is not held")

    _own, foreign = _apps_on_card(observation, request.sidecar_gpu_uuid)
    summary = _foreign_summary(foreign)
    if summary["count"] > request.max_foreign_processes:
        reasons.append(f"foreign process count {summary['count']} > {request.max_foreign_processes}")
    if summary["unknown_memory_count"]:
        reasons.append("a foreign process has unknown memory (fail closed)")

    if request.mode == "beside_worker":
        required = request.required_worker_mib + request.required_sidecar_mib + request.headroom_mib
        card_free = observation.memory_free_mib
        card_total = observation.memory_total_mib
        free_basis = "worker+sidecar+headroom"
    else:
        required = request.required_sidecar_mib + request.headroom_mib
        card_free = observation.memory_free_mib
        card_total = observation.memory_total_mib
        free_basis = "sidecar+headroom"
    if card_total < required:
        reasons.append(f"card total {card_total} MiB < required {required} MiB")
    if memory_fit(required, card_free) != "pass":
        reasons.append(f"free memory {card_free} MiB < required {required} MiB ({free_basis})")

    verdict = "PASS" if not reasons else "FAIL"
    return {
        "schema": SCHEMA, "verdict": verdict, "reasons": reasons,
        "request": {**request.__dict__, "deployment_digest": request.deployment_digest,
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
        "required_mib": required, "free_mib": card_free, "free_basis": free_basis,
        "checks": {
            "host": request.host == observation.host,
            "same_card": request.mode != "beside_worker" or
            request.worker_gpu_uuid == request.sidecar_gpu_uuid == request.endpoint_gpu_uuid,
            "endpoint_uuid": observation.endpoint_gpu_uuid == request.endpoint_gpu_uuid,
            "deployment_digest": request.deployment_digest is None or
            observation.endpoint_digest == request.deployment_digest,
            "sidecar_idle": request.mode != "beside_worker" or observation.sidecar_idle,
            "lease": request.lease_path is None or observation.lease_held,
            "foreign_processes": summary["count"] <= request.max_foreign_processes and
            summary["unknown_memory_count"] == 0,
            "memory": card_total >= required and memory_fit(required, card_free) == "pass",
        },
    }


def require_admitted(record: Mapping[str, Any]) -> dict[str, Any]:
    """Raise unless an admission record is a PASS."""
    if not isinstance(record, Mapping) or record.get("schema") != SCHEMA or record.get("verdict") != "PASS":
        reasons = record.get("reasons") if isinstance(record, Mapping) else None
        raise D3CPlacementError(f"D.3c sidecar placement is not admitted: {reasons}")
    return dict(record)


def write_admission(record: Mapping[str, Any], path: str | Path) -> str:
    """Write one admission receipt once; return its sha256."""
    path = Path(path)
    if path.exists() or path.is_symlink():
        raise D3CPlacementError(f"D.3c placement receipt already exists: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(record, indent=1, sort_keys=True, allow_nan=False) + "\n"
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
