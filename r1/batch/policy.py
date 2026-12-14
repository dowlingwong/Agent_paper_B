"""Durable batch manifests, reservations and independent receipt validation.

This module implements the Local handoff in ``docs/r1/runbooks/BATCH_EXECUTION.md``.  It is
scheduler-independent: callers supply manifests and receipts, while this module validates policy,
serializes writers, keeps idempotent reservations and refuses incomplete or conflicting batches.
It never opens an evidence partition and never decides a scientific outcome.
"""
from __future__ import annotations

from contextlib import contextmanager
import copy
from dataclasses import dataclass
from enum import Enum
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import threading
from typing import Any, Iterator, Mapping
import unicodedata


MANIFEST_SCHEMA = "r1_batch_manifest/v1"
LEDGER_SCHEMA = "r1_batch_ledger/v1"
RECEIPT_SCHEMA = "r1_batch_receipt/v1"
HEX = re.compile(r"[0-9a-f]{64}")
COMMIT = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")
PROTECTED_STAGES = {
    "test_release", "one_write_export", "one_read_export", "gate", "c1_formal_read",
    "c1_chain_rebind", "blinded_scoring", "scoring", "analysis", "publication",
    "arms_freeze", "model_freeze", "d3c_engineering_smoke",
}
PROTECTED_ALIASES = {
    "release", "c1", "blind_score", "d3c_smoke", "one_write", "one_read",
    "test_release_export", "gate_read", "preregistered_gate", "formal_read", "model_freeze_export",
}
PROTECTED_TOKENS = {"release", "gate", "c1", "scoring", "analysis", "publication", "sealed", "unblind"}
PROTECTED_COMPACT_STEMS = {
    "formalread", "onewrite", "oneread", "d3csmoke", "d3cengineeringsmoke",
    "armsfreeze", "modelfreeze", "testrelease", "blindedscoring", "c1chainrebind",
}
# Fail closed on compact spellings as well as separated tokens. Ambiguous names such as
# ``aggregate`` therefore need a non-protected stage identifier rather than a bypass.
PROTECTED_COMPACT_TOKENS = {
    "gate", "release", "scoring", "analysis", "publication", "sealed", "unblind", "blind", "freeze",
}
FORBIDDEN_RETRY_REASONS = {
    "operatorerror", "operatormistake", "refusedinvocation", "refusedcall", "refusedinvocationerror",
}
INFRA_REASONS = {
    "infrastructure_ssh", "infrastructure_node", "infrastructure_card",
    "infrastructure_disk", "infrastructure_scheduler", "infrastructure_lost_ack",
}
TERMINAL_STATUSES = {"complete", "scientific_failure", "empty", "infrastructure_stop", "policy_stop"}
CHILD_KEYS = ("arm", "cap", "action", "repeat", "seed")
RECEIPT_KEYS = {
    "schema", "stage_digest", "task", "root_id", "attempt", "status", "children", "pins",
    "start_hash", "restore_hash", "run_ids", "job_ids", "owner", "seed_sets", "order", "aa",
    "terminal_marker", "checksums", "resources", "charges", "missingness", "failure_cause",
    "charges_reconciled",
}


class BatchStop(RuntimeError):
    """A policy, integrity or accounting refusal; no new work may be submitted."""


class BatchConflict(BatchStop):
    """A keyed reservation or receipt was replayed with different bytes."""


class RetryHeld(BatchStop):
    """A retry is not yet admissible because an earlier root is unresolved."""


class RetryDecision(Enum):
    ALLOW = "allow"
    HOLD = "hold"
    DENY = "deny"


def stage_owner(manifest: "BatchManifest") -> str:
    """One stable owner identity per stage, independent of process or checkout."""
    return f"local-{manifest.stage_digest[:16]}"


def _canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def _sha(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _close_digest(record: Mapping[str, Any]) -> str:
    payload = {key: value for key, value in record.items()
               if key not in {"schema", "writer_fence", "close_sha256"}}
    return _sha(_canonical(payload))


def _write_all(fd: int, data: bytes) -> None:
    view = memoryview(data)
    while view:
        written = os.write(fd, view)
        if written <= 0:
            raise OSError("short write")
        view = view[written:]


def _fsync_dir(path: Path) -> None:
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _hex(value: Any, label: str) -> str:
    if not isinstance(value, str) or not HEX.fullmatch(value):
        raise BatchStop(f"{label} must be a lowercase SHA-256")
    return value


def _commit(value: Any, label: str) -> str:
    if not isinstance(value, str) or not COMMIT.fullmatch(value):
        raise BatchStop(f"{label} must be a full commit id")
    return value


def _text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise BatchStop(f"{label} must be non-empty text")
    return value


def _refuse_protected(value: str, label: str) -> None:
    if not value.isascii():
        raise BatchStop(f"{label} must use ASCII identifiers; Unicode confusables are refused")
    value = unicodedata.normalize("NFKC", value)
    separated = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", value)
    normalized = re.sub(r"[^a-z0-9]+", "_", separated.casefold()).strip("_")
    compact = re.sub(r"[^a-z0-9]+", "", value.casefold())
    tokens = set(normalized.split("_"))
    c1_token = re.search(r"(?:^|[^a-z0-9])c[^a-z0-9]*1(?:$|[^a-z0-9])", value.casefold()) is not None
    if normalized in PROTECTED_STAGES or normalized in PROTECTED_ALIASES or \
            tokens & PROTECTED_TOKENS or c1_token or compact.startswith("c1") or \
            any(stem in compact for stem in PROTECTED_COMPACT_STEMS) or \
            any(token in compact for token in PROTECTED_COMPACT_TOKENS):
        raise BatchStop(f"{label} names excluded one-shot stage {value!r}")


def _exact(value: Any, keys: set[str], label: str) -> dict:
    if not isinstance(value, dict) or set(value) != keys:
        raise BatchStop(f"{label} must have exactly {sorted(keys)}")
    return value


def _string_list(value: Any, label: str, *, nonempty: bool = True) -> list[str]:
    if not isinstance(value, list) or (nonempty and not value) or any(not isinstance(x, str) or not x for x in value):
        raise BatchStop(f"{label} must be a list of non-empty strings")
    if len(set(value)) != len(value):
        raise BatchStop(f"{label} repeats a value")
    return value


def _int_list(value: Any, label: str, *, nonempty: bool = True) -> list[int]:
    if not isinstance(value, list) or (nonempty and not value) or any(type(x) is not int for x in value):
        raise BatchStop(f"{label} must be a list of integers")
    if len(set(value)) != len(value):
        raise BatchStop(f"{label} repeats a value")
    return value


def _nonnegative(value: Any, label: str, *, integer: bool = False) -> int | float:
    kinds = (int,) if integer else (int, float)
    if type(value) not in kinds or value < 0 or (isinstance(value, float) and not math.isfinite(value)):
        raise BatchStop(f"{label} must be a finite non-negative {'integer' if integer else 'number'}")
    return value


def child_key(child: Mapping[str, Any]) -> str:
    return ":".join(str(child[key]) for key in CHILD_KEYS)


def receipt_run_ids(receipt: Mapping[str, Any]) -> list[str]:
    values = list(receipt.get("run_ids") or [])
    reference = receipt.get("reference_run")
    if isinstance(reference, Mapping):
        values.append(reference.get("run_id"))
    return values


def receipt_job_ids(receipt: Mapping[str, Any]) -> list[str]:
    values = list(receipt.get("job_ids") or [])
    reference = receipt.get("reference_run")
    if isinstance(reference, Mapping):
        values.append(reference.get("job_id"))
    return values


def receipt_resource_totals(receipt: Mapping[str, Any]) -> dict[str, int | float]:
    totals = dict(receipt.get("resources") or {})
    reference = receipt.get("reference_run")
    if isinstance(reference, Mapping):
        for key, value in (reference.get("resources") or {}).items():
            totals[key] = totals.get(key, 0) + value
    return totals


def receipt_actual_charge(receipt: Mapping[str, Any]) -> int | float:
    total = (receipt.get("charges") or {}).get("actual", 0)
    reference = receipt.get("reference_run")
    if isinstance(reference, Mapping):
        total += reference.get("actual_charge", 0)
    return total


def map_compute_status(status: Any, driver: Mapping[str, Any] | None = None) -> str:
    """Map Compute process state plus a compatible driver declaration to Local status."""
    state = getattr(status, "state", None)
    exit_code = getattr(status, "exit", None)
    reason = getattr(status, "infrastructure_reason", None)
    declared = (driver or {}).get("status")
    if isinstance(declared, str) and declared in TERMINAL_STATUSES:
        compatible = {
            "complete": state == "done" and exit_code == 0,
            "empty": state == "done" and exit_code == 0,
            "scientific_failure": state == "failed" and reason is None,
            "infrastructure_stop": state == "failed" and reason is not None,
            "policy_stop": state == "failed" and reason is None,
        }
        if not compatible[declared]:
            raise BatchStop(
                f"driver status {declared!r} contradicts adapter state={state!r}, exit={exit_code!r}, reason={reason!r}"
            )
        return declared
    if state == "done" and exit_code == 0:
        return "complete"
    if reason is not None:
        return "infrastructure_stop"
    return "scientific_failure"


def _formula_field(formula: str) -> str:
    match = re.fullmatch(r"sum\((worker_runs|manager_calls|device_seconds|cpu_seconds|tokens|reserved_charge|actual_charge|monetary)\)", formula)
    if not match:
        raise BatchStop(f"unsupported accounting formula {formula!r}")
    return match.group(1)


@dataclass(frozen=True)
class BatchManifest:
    _data: dict

    @property
    def data(self) -> dict:
        return copy.deepcopy(self._data)

    @property
    def stage_digest(self) -> str:
        return self._data["stage_digest"]

    @property
    def roots(self) -> tuple[dict, ...]:
        return tuple(copy.deepcopy(self._data["roots"]))

    def root(self, root_id: str) -> dict:
        for root in self.roots:
            if root["root_id"] == root_id:
                return root
        raise BatchStop(f"unknown root_id {root_id!r}")

    def batches(self) -> list[list[str]]:
        size = self._data["batch"]["size"]
        boundaries = set(self._data["batch"]["boundaries"])
        batches, current, task = [], [], None
        for root in self.roots:
            if "task" in boundaries and current and root["task"] != task:
                batches.append(current)
                current = []
            current.append(root["root_id"])
            task = root["task"]
            if len(current) == size:
                batches.append(current)
                current = []
        if current:
            batches.append(current)
        return batches

    def batch(self, number: int) -> list[str]:
        batches = self.batches()
        if type(number) is not int or not 1 <= number <= len(batches):
            raise BatchStop(f"batch number must be in 1..{len(batches)}")
        return batches[number - 1]


def manifest_digest(manifest: Mapping[str, Any]) -> str:
    payload = {key: value for key, value in manifest.items() if key != "stage_digest"}
    return _sha(_canonical(payload))


def parse_manifest(value: Any) -> BatchManifest:
    try:
        return _parse_manifest(value)
    except BatchStop:
        raise
    except (TypeError, ValueError, KeyError) as exc:
        raise BatchStop(f"malformed manifest: {type(exc).__name__}: {exc}") from exc


def _parse_manifest(value: Any) -> BatchManifest:
    top = _exact(value, {
        "schema", "stage_id", "stage_digest", "scope", "roles", "pins", "roots", "batch",
        "retry", "stop_conditions", "terminal_statuses", "accounting",
    }, "manifest")
    if top["schema"] != MANIFEST_SCHEMA:
        raise BatchStop(f"manifest schema must be {MANIFEST_SCHEMA}")
    _text(top["stage_id"], "stage_id")
    _refuse_protected(top["stage_id"], "stage_id")
    _hex(top["stage_digest"], "stage_digest")
    if top["stage_digest"] != manifest_digest(top):
        raise BatchStop("manifest stage_digest differs from its canonical bytes")

    scope = _exact(top["scope"], {
        "paper", "stage_type", "approved_note_path", "approved_note_sha256", "authorization_row",
    }, "scope")
    if scope["paper"] not in {"B", "C"}:
        raise BatchStop("scope.paper must be B or C")
    stage_type = _text(scope["stage_type"], "scope.stage_type")
    _refuse_protected(stage_type, "scope.stage_type")
    normalized_stage = re.sub(r"[^a-z0-9]+", "_", stage_type.casefold().replace(".", "")).strip("_")
    if normalized_stage in PROTECTED_STAGES or normalized_stage in PROTECTED_ALIASES:
        raise BatchStop(f"stage {stage_type!r} is excluded from batch automation")
    _text(scope["approved_note_path"], "scope.approved_note_path")
    _refuse_protected(scope["approved_note_path"], "scope.approved_note_path")
    _hex(scope["approved_note_sha256"], "scope.approved_note_sha256")
    _text(scope["authorization_row"], "scope.authorization_row")
    _refuse_protected(scope["authorization_row"], "scope.authorization_row")

    if not isinstance(top["roles"], dict) or not top["roles"]:
        raise BatchStop("roles must be a non-empty object")
    for key, val in top["roles"].items():
        _text(key, "role name")
        _refuse_protected(key, "role name")
        _text(val, f"role {key}")
        _refuse_protected(val, f"role {key}")

    pins = _exact(top["pins"], {
        "paper_commit", "harness_commit", "environment_sha256", "launcher_sha256",
    }, "pins")
    _commit(pins["paper_commit"], "pins.paper_commit")
    _commit(pins["harness_commit"], "pins.harness_commit")
    _hex(pins["environment_sha256"], "pins.environment_sha256")
    _hex(pins["launcher_sha256"], "pins.launcher_sha256")

    if not isinstance(top["roots"], list) or not top["roots"]:
        raise BatchStop("roots must be a non-empty ordered list")
    root_ids = []
    currencies = set()
    for index, raw_root in enumerate(top["roots"]):
        root = _exact(raw_root, {
            "root_id", "task", "seeds", "arms", "budgets", "audit_policy", "children",
        }, f"roots[{index}]")
        root_id = _text(root["root_id"], f"roots[{index}].root_id")
        _refuse_protected(root_id, f"roots[{index}].root_id")
        root_ids.append(root_id)
        _text(root["task"], f"{root_id}.task")
        _refuse_protected(root["task"], f"{root_id}.task")
        seeds = _int_list(root["seeds"], f"{root_id}.seeds")
        arms = _string_list(root["arms"], f"{root_id}.arms")
        for arm in arms:
            _refuse_protected(arm, f"{root_id}.arms")
        budgets = _exact(root["budgets"], {
            "worker_runs", "manager_calls", "device_seconds", "cpu_seconds", "tokens",
            "reserved_charge", "currency",
        }, f"{root_id}.budgets")
        for key in ("worker_runs", "manager_calls"):
            if type(budgets[key]) is not int or budgets[key] <= 0:
                raise BatchStop(f"{root_id}.budgets.{key} must be a positive integer")
        for key in ("device_seconds", "cpu_seconds", "tokens"):
            _nonnegative(budgets[key], f"{root_id}.budgets.{key}")
        _nonnegative(budgets["reserved_charge"], f"{root_id}.budgets.reserved_charge")
        _text(budgets["currency"], f"{root_id}.budgets.currency")
        currencies.add(budgets["currency"])
        audit = _exact(root["audit_policy"], {
            "required", "paired", "fresh_seeds", "empty_allowed",
        }, f"{root_id}.audit_policy")
        if type(audit["required"]) is not bool or type(audit["paired"]) is not bool or \
                type(audit["empty_allowed"]) is not bool:
            raise BatchStop(f"{root_id}.audit_policy flags must be boolean")
        if type(audit["fresh_seeds"]) is not int or audit["fresh_seeds"] < 0:
            raise BatchStop(f"{root_id}.audit_policy.fresh_seeds must be a non-negative integer")
        if not isinstance(root["children"], list):
            raise BatchStop(f"{root_id}.children must be a list")
        if not root["children"] and not audit["empty_allowed"]:
            raise BatchStop(f"{root_id} has no children and does not allow an empty root")
        child_keys = []
        for child_index, raw_child in enumerate(root["children"]):
            child = _exact(raw_child, set(CHILD_KEYS), f"{root_id}.children[{child_index}]")
            if child["arm"] not in arms:
                raise BatchStop(f"{root_id} child arm is outside its roster")
            if type(child["cap"]) is not int or child["cap"] <= 0:
                raise BatchStop(f"{root_id} child cap must be a positive integer")
            _text(child["action"], f"{root_id} child action")
            _refuse_protected(child["action"], f"{root_id} child action")
            if type(child["repeat"]) is not int or child["repeat"] < 0:
                raise BatchStop(f"{root_id} child repeat must be a non-negative integer")
            if type(child["seed"]) is not int or child["seed"] not in seeds:
                raise BatchStop(f"{root_id} child seed is outside its seed set")
            child_keys.append(child_key(child))
        if len(set(child_keys)) != len(child_keys):
            raise BatchStop(f"{root_id} repeats a child key")
    if len(set(root_ids)) != len(root_ids):
        raise BatchStop("roots repeats a root_id")
    if len(currencies) != 1:
        raise BatchStop("all roots must use one accounting currency")

    batch = _exact(top["batch"], {"size", "boundaries", "concurrency"}, "batch")
    if type(batch["size"]) is not int or batch["size"] <= 0:
        raise BatchStop("batch.size must be a positive integer")
    _string_list(batch["boundaries"], "batch.boundaries", nonempty=False)
    if not set(batch["boundaries"]) <= {"task", "stage"} or "task" not in batch["boundaries"]:
        raise BatchStop("batch.boundaries must include task and may only name task or stage")
    if type(batch["concurrency"]) is not int or not 1 <= batch["concurrency"] <= 2:
        raise BatchStop("batch.concurrency must be 1 or 2")
    if batch["concurrency"] > batch["size"]:
        raise BatchStop("batch.concurrency cannot exceed batch.size")

    retry = _exact(top["retry"], {
        "permission", "allowlist", "max_attempts", "distinct_root_streak",
    }, "retry")
    if retry["permission"] not in {"none", "one_infrastructure_retry"}:
        raise BatchStop("retry.permission must be none or one_infrastructure_retry")
    _string_list(retry["allowlist"], "retry.allowlist", nonempty=False)
    for reason in retry["allowlist"]:
        compact = re.sub(r"[^a-z0-9]+", "", reason.casefold())
        if compact in FORBIDDEN_RETRY_REASONS:
            raise BatchStop(f"retry reason {reason!r} is an ineligible operator/refusal error")
    if not set(retry["allowlist"]) <= INFRA_REASONS:
        raise BatchStop("retry.allowlist must use the approved infrastructure reason names")
    if type(retry["max_attempts"]) is not int or retry["max_attempts"] not in {1, 2}:
        raise BatchStop("retry.max_attempts must be 1 or 2")
    if type(retry["distinct_root_streak"]) is not int or retry["distinct_root_streak"] != 2:
        raise BatchStop("retry.distinct_root_streak must be 2")

    _string_list(top["stop_conditions"], "stop_conditions")
    if not isinstance(top["terminal_statuses"], list) or \
            len(top["terminal_statuses"]) != len(TERMINAL_STATUSES) or \
            set(top["terminal_statuses"]) != TERMINAL_STATUSES:
        raise BatchStop("terminal_statuses differ from the approved set")
    accounting = _exact(top["accounting"], {"formulas", "caps"}, "accounting")
    if not isinstance(accounting["formulas"], dict) or not accounting["formulas"]:
        raise BatchStop("accounting.formulas must be a non-empty object")
    for key, val in accounting["formulas"].items():
        _text(key, "accounting formula name")
        _text(val, f"accounting formula {key}")
        _formula_field(val)
    if not isinstance(accounting["caps"], dict) or not accounting["caps"]:
        raise BatchStop("accounting.caps must be a non-empty object")
    if set(accounting["formulas"]) != set(accounting["caps"]):
        raise BatchStop("accounting formulas must cover exactly the declared caps")
    for cap, formula in accounting["formulas"].items():
        if _formula_field(formula) != cap:
            raise BatchStop(f"accounting cap {cap} does not match its formula unit")
    for key, val in accounting["caps"].items():
        _text(key, "accounting cap name")
        _nonnegative(val, f"accounting cap {key}")
    return BatchManifest(copy.deepcopy(top))


def load_manifest(path: str | Path) -> BatchManifest:
    try:
        value = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise BatchStop(f"cannot read manifest: {exc}") from exc
    return parse_manifest(value)


def _accounting_totals(manifest: BatchManifest, snapshot: Mapping[str, Any], extra: Mapping[str, Any] | None = None) -> dict:
    totals = {}
    for cap, formula in manifest.data["accounting"]["formulas"].items():
        field = _formula_field(formula)
        total = 0
        for record in snapshot["receipts"].values():
            if record["stage_digest"] != manifest.stage_digest:
                continue
            receipt = record["receipt"]
            resources = receipt_resource_totals(receipt)
            if field in resources:
                total += resources[field]
            elif field == "reserved_charge":
                total += receipt["charges"]["reserved"]
            else:
                total += receipt_actual_charge(receipt)
        for key, record in snapshot["intents"].items():
            if record["stage_digest"] != manifest.stage_digest or key in snapshot["receipts"]:
                continue
            reservation = record["reservation"]
            if field in reservation:
                total += reservation[field]
            elif field == "reserved_charge":
                total += reservation["reserved_charge"]
            else:
                total += reservation["reserved_charge"]
        if extra is not None:
            reservation = extra["reservation"]
            if field in reservation:
                total += reservation[field]
            elif field == "reserved_charge":
                total += reservation["reserved_charge"]
            else:
                total += reservation["reserved_charge"]
        totals[cap] = total
    return totals


def _check_accounting(manifest: BatchManifest, snapshot: Mapping[str, Any], extra: Mapping[str, Any] | None = None) -> None:
    totals = _accounting_totals(manifest, snapshot, extra)
    for cap, limit in manifest.data["accounting"]["caps"].items():
        if totals[cap] > limit:
            raise BatchStop(f"cumulative accounting cap {cap} exceeded")


def check_accounting(manifest: BatchManifest, snapshot: Mapping[str, Any], extra: Mapping[str, Any] | None = None) -> None:
    """Public admission/close accounting check for the integrated Compute path."""
    _check_accounting(manifest, snapshot, extra)


class BatchLedger:
    """One append-only ledger shared by every checkout, with a fenced exclusive writer."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.lock_path = self.path.with_name(self.path.name + ".lock")
        self.fence = 0
        self._local = threading.local()

    @contextmanager
    def _writer(self) -> Iterator[None]:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        _fsync_dir(self.path.parent)
        fd = os.open(self.lock_path, os.O_RDWR | os.O_CREAT, 0o600)
        self._local.fd = fd
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            _fsync_dir(self.path.parent)
            os.lseek(fd, 0, os.SEEK_SET)
            raw = os.read(fd, 128)
            try:
                self._local.fence = int(raw or b"0")
            except ValueError as exc:
                raise BatchStop("ledger fence is malformed") from exc
            if self._local.fence < 0:
                raise BatchStop("ledger fence is malformed")
            yield
        finally:
            self._local.fd = None
            fcntl.flock(fd, fcntl.LOCK_UN)
            os.close(fd)

    @contextmanager
    def _reader(self) -> Iterator[None]:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(self.lock_path, os.O_RDWR | os.O_CREAT, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_SH)
            yield
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)
            os.close(fd)

    def _records(self) -> list[dict]:
        if not self.path.exists():
            return []
        records = []
        seen_run_ids: dict[str, set[str]] = {}
        seen_job_ids: dict[str, set[str]] = {}
        for number, line in enumerate(self.path.read_text(encoding="utf-8").splitlines(), start=1):
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise BatchStop(f"ledger line {number} is invalid JSON") from exc
            if not isinstance(record, dict) or record.get("schema") != LEDGER_SCHEMA or \
                    record.get("type") not in {"intent", "receipt", "close", "halt"} or \
                    type(record.get("writer_fence")) is not int:
                raise BatchStop(f"ledger line {number} has an invalid envelope")
            if record["type"] == "halt":
                halt_stage = record.get("stage_digest")
                if (halt_stage != "*" and not isinstance(halt_stage, str)) or \
                        (halt_stage != "*" and not HEX.fullmatch(halt_stage)) or \
                        record.get("task") != "*" or record.get("attempt") != 0 or \
                        not isinstance(record.get("reason"), str) or not record["reason"]:
                    raise BatchStop(f"ledger line {number} has an invalid halt envelope")
            else:
                _hex(record.get("stage_digest"), f"ledger line {number} stage_digest")
                _text(record.get("task"), f"ledger line {number} task")
                _text(record.get("root_id"), f"ledger line {number} root_id")
                if type(record.get("attempt")) is not int:
                    raise BatchStop(f"ledger line {number} has an invalid attempt")
            if record["type"] == "intent":
                _text(record.get("owner"), f"ledger line {number} owner")
                if not isinstance(record.get("children"), list) or not isinstance(record.get("reservation"), dict):
                    raise BatchStop(f"ledger line {number} has an invalid intent payload")
            if record["type"] == "receipt":
                try:
                    digest = _sha(_canonical(record["receipt"]))
                except (TypeError, ValueError) as exc:
                    raise BatchStop(f"ledger line {number} has an invalid receipt payload") from exc
                if not isinstance(record.get("receipt"), dict) or record.get("receipt_sha256") != digest:
                    raise BatchStop(f"ledger line {number} has an invalid receipt hash")
                if any(record.get(field) != record["receipt"].get(field)
                       for field in ("stage_digest", "task", "root_id", "attempt")):
                    raise BatchStop(f"ledger line {number} receipt envelope differs from its payload")
                run_ids = receipt_run_ids(record["receipt"])
                if any(not isinstance(run_id, str) or not run_id for run_id in run_ids):
                    raise BatchStop(f"ledger line {number} has invalid run ids")
                stage_run_ids = seen_run_ids.setdefault(record["stage_digest"], set())
                if len(set(run_ids)) != len(run_ids) or stage_run_ids.intersection(run_ids):
                    raise BatchStop(f"ledger line {number} duplicates a run id")
                stage_run_ids.update(run_ids)
                job_ids = receipt_job_ids(record["receipt"])
                if any(not isinstance(job_id, str) or not job_id for job_id in job_ids):
                    raise BatchStop(f"ledger line {number} has invalid job ids")
                stage_job_ids = seen_job_ids.setdefault(record["stage_digest"], set())
                if len(set(job_ids)) != len(job_ids) or stage_job_ids.intersection(job_ids):
                    raise BatchStop(f"ledger line {number} duplicates a job id")
                stage_job_ids.update(job_ids)
            if record["type"] == "close":
                hashes = record.get("receipt_sha256")
                root_ids = record.get("root_ids")
                if not isinstance(hashes, list) or not hashes or \
                        any(not isinstance(h, str) or not HEX.fullmatch(h) for h in hashes) or \
                        len(set(hashes)) != len(hashes) or not isinstance(root_ids, list) or not root_ids or \
                        any(not isinstance(root_id, str) for root_id in root_ids) or len(set(root_ids)) != len(root_ids) or \
                        record.get("task") != "__batch__" or record.get("attempt") != 0 or \
                        type(record.get("batch")) is not int or record["batch"] < 1 or \
                        not isinstance(record.get("stage_digest"), str) or not HEX.fullmatch(record["stage_digest"]):
                    raise BatchStop(f"ledger line {number} has an invalid close structure or receipt hash list")
                root_order = {root_id: index for index, root_id in enumerate(root_ids)}
                expected = sorted(
                    (prior for prior in records if prior["type"] == "receipt" and
                     prior["stage_digest"] == record["stage_digest"] and prior["root_id"] in root_ids),
                    key=lambda prior: (root_order[prior["root_id"]], prior["attempt"]),
                )
                if hashes != [prior["receipt_sha256"] for prior in expected]:
                    raise BatchStop(f"ledger line {number} has an inexact close receipt hash list")
                reconciliation = record.get("reconciliation")
                if record.get("root_id") != str(record["batch"]) or not isinstance(reconciliation, dict) or \
                        set(reconciliation) != {"jobs", "leases", "billing", "artifacts"} or \
                        any(not isinstance(reconciliation[key], list) or reconciliation[key] for key in reconciliation):
                    raise BatchStop(f"ledger line {number} has invalid close metadata")
                previous = record.get("previous_close_sha256")
                if previous is not None and (not isinstance(previous, str) or not HEX.fullmatch(previous)):
                    raise BatchStop(f"ledger line {number} has an invalid previous close hash")
                if record.get("close_sha256") != _close_digest(record):
                    raise BatchStop(f"ledger line {number} has an invalid close hash")
                prior_closes = [prior for prior in records if prior["type"] == "close" and
                                prior["stage_digest"] == record["stage_digest"] and
                                prior.get("batch") == record["batch"] - 1]
                expected_previous = None if record["batch"] == 1 else \
                    _close_digest(prior_closes[-1]) if len(prior_closes) == 1 else "missing"
                if previous != expected_previous:
                    raise BatchStop(f"ledger line {number} has a broken close hash chain")
            records.append(record)
        fences = [record["writer_fence"] for record in records]
        if fences and fences[0] != 1:
            raise BatchStop("ledger writer fence is missing its prefix")
        if fences != sorted(set(fences)):
            raise BatchStop("ledger writer fences are duplicated or out of order")
        return records

    def _append(self, record: dict) -> None:
        lock_fd = getattr(self._local, "fd", None)
        if lock_fd is None:
            raise BatchStop("ledger append requires the writer fence")
        self._local.fence += 1
        os.lseek(lock_fd, 0, os.SEEK_SET)
        os.ftruncate(lock_fd, 0)
        _write_all(lock_fd, str(self._local.fence).encode("ascii"))
        os.fsync(lock_fd)
        payload = {"schema": LEDGER_SCHEMA, "writer_fence": self._local.fence, **record}
        fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        try:
            _write_all(fd, _canonical(payload) + b"\n")
            os.fsync(fd)
        finally:
            os.close(fd)
        _fsync_dir(self.path.parent)

    def _halt_locked(self, records: list[dict], reason: str, stage_digest: str | None = None) -> None:
        stage_digest = stage_digest or "*"
        if any(record["type"] == "halt" and record.get("stage_digest") in {"*", stage_digest}
               for record in records):
            return
        self._append({"type": "halt", "stage_digest": stage_digest, "task": "*", "root_id": reason,
                      "attempt": 0, "reason": reason})

    @staticmethod
    def _require_not_halted(records: list[dict], stage_digest: str | None = None) -> None:
        if any(record["type"] == "halt" and
               (stage_digest is None or record.get("stage_digest") in {"*", stage_digest})
               for record in records):
            raise BatchStop("batch ledger is halted; coordinator disposition is required")

    def _halt_external(self, reason: str, stage_digest: str | None = None) -> None:
        with self._writer():
            records = self._records()
            self._halt_locked(records, reason, stage_digest)

    @staticmethod
    def _key(record: dict) -> tuple:
        return (record["stage_digest"], record["task"], record["root_id"], record["attempt"])

    @staticmethod
    def _snapshot_records(records: list[dict]) -> dict:
        intents: dict[tuple, dict] = {}
        receipts: dict[tuple, dict] = {}
        closes: dict[tuple, dict] = {}
        halts = []
        for record in records:
            if record["type"] == "halt":
                halts.append(record)
                continue
            key = BatchLedger._key(record)
            target = {"intent": intents, "receipt": receipts, "close": closes}[record["type"]]
            if key in target:
                raise BatchConflict(f"duplicate ledger record for {key}")
            target[key] = record
        return {"intents": intents, "receipts": receipts, "closes": closes,
                "halts": halts, "records": records}

    def snapshot(self) -> dict:
        with self._reader():
            return self._snapshot_records(self._records())

    def reserve(self, manifest: BatchManifest, root_id: str, *, attempt: int = 1,
                owner: str | None = None) -> dict:
        if type(attempt) is not int or attempt < 1:
            raise BatchStop("attempt must be a positive integer")
        root = manifest.root(root_id)
        owner = owner or stage_owner(manifest)
        _text(owner, "reservation owner")
        intent = {
            "type": "intent", "stage_digest": manifest.stage_digest, "task": root["task"],
            "root_id": root_id, "attempt": attempt, "owner": owner,
            "children": list(root["children"]),
            "reservation": {
                "worker_runs": root["budgets"]["worker_runs"],
                "manager_calls": root["budgets"]["manager_calls"],
                "device_seconds": root["budgets"]["device_seconds"],
                "cpu_seconds": root["budgets"]["cpu_seconds"],
                "tokens": root["budgets"]["tokens"],
                "reserved_charge": root["budgets"]["reserved_charge"],
                "fresh_audit_seeds": root["audit_policy"]["fresh_seeds"],
            },
        }
        with self._writer():
            records = self._records()
            key = self._key(intent)
            for record in records:
                if record["type"] == "intent" and self._key(record) == key:
                    if _canonical(record) != _canonical({"schema": LEDGER_SCHEMA,
                                                          "writer_fence": record["writer_fence"], **intent}):
                        self._halt_locked(records, f"conflicting reservation {key}", manifest.stage_digest)
                        raise BatchConflict(f"conflicting reservation for {key}")
                    return record
            self._require_not_halted(records, manifest.stage_digest)
            snapshot = self._snapshot_records(records)
            root_batch = next(number for number, batch in enumerate(manifest.batches(), start=1)
                              if root_id in batch)
            if root_batch > 1:
                prior_closes = [record for record in records if record["type"] == "close" and
                                record["stage_digest"] == manifest.stage_digest and
                                record.get("batch") == root_batch - 1]
                if len(prior_closes) != 1:
                    self._halt_locked(records, f"batch {root_batch} started before batch {root_batch - 1} closed", manifest.stage_digest)
                    raise BatchStop("reservation requires the preceding batch close")
            order = [item["root_id"] for item in manifest.roots]
            if attempt == 1:
                reserved_roots = {key[2] for key in snapshot["intents"] if key[0] == manifest.stage_digest}
                index = order.index(root_id)
                missing_prior = [prior for prior in order[:index] if prior not in reserved_roots]
                if missing_prior:
                    self._halt_locked(records, f"out-of-order reservation before {missing_prior}", manifest.stage_digest)
                    raise BatchStop(f"out-of-order reservation; reserve {missing_prior[0]} first")
            active = [key for key in snapshot["intents"]
                      if key[0] == manifest.stage_digest and key not in snapshot["receipts"]]
            if len(active) >= manifest.data["batch"]["concurrency"]:
                raise BatchStop("batch concurrency limit reached; wait for a verified terminal unit")
            if attempt > manifest.data["retry"]["max_attempts"]:
                self._halt_locked(records, "reservation attempt exceeds retry.max_attempts", manifest.stage_digest)
                raise BatchStop("reservation attempt exceeds retry.max_attempts")
            if attempt > 1:
                try:
                    decision = retry_decision(manifest, snapshot, root_id)
                except BatchStop as exc:
                    self._halt_locked(records, f"reservation retry refused for {root_id}: {exc}", manifest.stage_digest)
                    raise
                if decision is RetryDecision.HOLD:
                    raise RetryHeld(f"retry for {root_id} is held until earlier roster roots resolve")
                if decision is RetryDecision.DENY:
                    self._halt_locked(records, f"reservation retry refused for {root_id}", manifest.stage_digest)
                    raise BatchStop("reservation retry is not allowed by policy or prior receipt")
            try:
                _check_accounting(manifest, snapshot, intent)
            except BatchStop as exc:
                self._halt_locked(records, f"admission accounting stop: {exc}", manifest.stage_digest)
                raise
            self._append(intent)
            return self._records()[-1]

    def record_receipt(self, manifest: BatchManifest, receipt: dict) -> bool:
        receipt = copy.deepcopy(receipt)
        try:
            validate_receipt(manifest, receipt)
            envelope = {
                "type": "receipt", "stage_digest": receipt["stage_digest"], "task": receipt["task"],
                "root_id": receipt["root_id"], "attempt": receipt["attempt"],
                "receipt_sha256": _sha(_canonical(receipt)), "receipt": receipt,
            }
        except BatchStop as exc:
            self._halt_external(f"invalid receipt refused: {exc}", manifest.stage_digest)
            raise
        except (TypeError, ValueError, KeyError) as exc:
            self._halt_external(f"malformed receipt refused: {type(exc).__name__}: {exc}", manifest.stage_digest)
            raise BatchStop(f"malformed receipt: {type(exc).__name__}: {exc}") from exc
        with self._writer():
            records = self._records()
            key = self._key(envelope)
            for record in records:
                if record["type"] == "receipt" and self._key(record) == key:
                    if _canonical(record) != _canonical({"schema": LEDGER_SCHEMA,
                                                          "writer_fence": record["writer_fence"], **envelope}):
                        self._halt_locked(records, f"conflicting receipt {key}", manifest.stage_digest)
                        raise BatchConflict(f"conflicting receipt for {key}")
                    return False
            self._require_not_halted(records, manifest.stage_digest)
            snapshot = self._snapshot_records(records)
            try:
                validate_receipt(manifest, receipt, snapshot)
                if receipt["attempt"] > 1:
                    allowed = _retry_allowed(manifest, snapshot, root_id=receipt["root_id"])
                    if not allowed:
                        raise BatchStop("receipt retry is not allowed by policy or prior receipt")
                existing_run_ids = {
                    run_id for record in snapshot["receipts"].values()
                    if record["stage_digest"] == manifest.stage_digest
                    for run_id in receipt_run_ids(record["receipt"])
                }
                duplicates = existing_run_ids.intersection(receipt_run_ids(receipt))
                if duplicates:
                    raise BatchStop(f"receipt repeats run ids from another unit: {sorted(duplicates)}")
                existing_job_ids = {
                    job_id for record in snapshot["receipts"].values()
                    if record["stage_digest"] == manifest.stage_digest
                    for job_id in receipt_job_ids(record["receipt"])
                }
                duplicate_jobs = existing_job_ids.intersection(receipt_job_ids(receipt))
                if duplicate_jobs:
                    raise BatchStop(f"receipt repeats job ids from another unit: {sorted(duplicate_jobs)}")
            except BatchStop as exc:
                self._halt_locked(records, f"receipt refused for {key}: {exc}", manifest.stage_digest)
                raise
            self._append(envelope)
            if _halt_after_receipt(manifest, self._snapshot_records(records + [envelope]), receipt):
                self._halt_locked(records + [envelope], f"receipt policy halt {key}", manifest.stage_digest)
            return True

    def close_batch(self, manifest: BatchManifest, number: int, *, reconciliation: dict) -> dict:
        try:
            return self._close_batch_locked(manifest, number, reconciliation=reconciliation)
        except BatchStop as exc:
            with self._writer():
                records = self._records()
                self._halt_locked(records, f"batch close refused: {exc}", manifest.stage_digest)
            raise

    def _close_batch_locked(self, manifest: BatchManifest, number: int, *, reconciliation: dict) -> dict:
        reconciliation = copy.deepcopy(reconciliation)
        roots = manifest.batch(number)
        recon = _exact(reconciliation, {"jobs", "leases", "billing", "artifacts"}, "reconciliation")
        for key in recon:
            _string_list(recon[key], f"reconciliation.{key}", nonempty=False)
            if recon[key]:
                raise BatchStop(f"batch close refuses unresolved {key}")
        with self._writer():
            records = self._records()
            self._require_not_halted(records, manifest.stage_digest)
            snapshot = self._snapshot_records(records)
            for key in snapshot["receipts"]:
                if key[0] != manifest.stage_digest:
                    continue
                try:
                    root = manifest.root(key[2])
                except BatchStop as exc:
                    raise BatchStop(f"batch close found unknown root {key[2]}") from exc
                if key[1] != root["task"]:
                    raise BatchStop(f"batch close found orphan receipt for {key[2]}")
            for key, intent in snapshot["intents"].items():
                if key[0] == manifest.stage_digest and key[2] in roots and key not in snapshot["receipts"]:
                    raise BatchStop(f"batch close found an unresolved intent for {key[2]}")
            final_receipts = []
            for root_id in roots:
                root = manifest.root(root_id)
                matches = sorted(
                    (record for key, record in snapshot["receipts"].items()
                     if key[:3] == (manifest.stage_digest, root["task"], root_id)),
                    key=lambda record: record["attempt"],
                )
                if not matches:
                    raise BatchStop(f"batch close needs a terminal receipt for {root_id}")
                if [record["attempt"] for record in matches] != list(range(1, len(matches) + 1)):
                    raise BatchStop(f"batch close found a missing or duplicate attempt for {root_id}")
                if len(matches) > manifest.data["retry"]["max_attempts"]:
                    raise BatchStop(f"batch close found too many attempts for {root_id}")
                for prior in matches[:-1]:
                    validate_receipt(manifest, prior["receipt"], snapshot)
                    if prior["receipt"]["status"] != "infrastructure_stop":
                        raise BatchStop(f"batch close found a non-infrastructure prior attempt for {root_id}")
                    if prior["receipt"]["failure_cause"] not in manifest.data["retry"]["allowlist"] or \
                            any(row["code"] != "resolved" for row in prior["receipt"]["missingness"]):
                        raise BatchStop(f"batch close found an unreconciled prior retry for {root_id}")
                receipt = matches[-1]["receipt"]
                validate_receipt(manifest, receipt, snapshot)
                if receipt["status"] in {"infrastructure_stop", "policy_stop"}:
                    raise BatchStop(f"batch close refuses an unresolved terminal stop for {root_id}")
                if receipt["missingness"] and any(row["code"] != "empty_root" for row in receipt["missingness"]):
                    raise BatchStop(f"batch close refuses missingness for {root_id}")
                final_receipts.append(receipt)
            root_order = {root_id: index for index, root_id in enumerate(roots)}
            stage_receipts = sorted(
                (record for record in snapshot["receipts"].values()
                 if record["stage_digest"] == manifest.stage_digest and record["root_id"] in roots),
                key=lambda record: (root_order[record["root_id"]], record["attempt"]),
            )
            seen_run_ids = set()
            for record in stage_receipts:
                for run_id in receipt_run_ids(record["receipt"]):
                    if run_id in seen_run_ids:
                        raise BatchStop(f"duplicate run id across units or attempts: {run_id}")
                    seen_run_ids.add(run_id)
            _check_accounting(manifest, snapshot)
            prior_closes = [record for record in records if record["type"] == "close" and
                            record["stage_digest"] == manifest.stage_digest and
                            record.get("batch") == number - 1]
            if number > 1 and len(prior_closes) != 1:
                raise BatchStop("batch close requires the preceding batch close")
            close = {
                "type": "close", "stage_digest": manifest.stage_digest,
                "task": "__batch__", "root_id": str(number), "attempt": 0, "batch": number,
                "root_ids": roots,
                "receipt_sha256": [_sha(_canonical(record["receipt"])) for record in stage_receipts],
                "previous_close_sha256": None if number == 1 else _close_digest(prior_closes[0]),
                "reconciliation": recon,
            }
            close["close_sha256"] = _close_digest(close)
            for record in records:
                if record["type"] == "close" and record["stage_digest"] == manifest.stage_digest and \
                        record["root_id"] == str(number):
                    stored = record.get("receipt_sha256")
                    actual = [_sha(_canonical(r["receipt"])) for r in stage_receipts]
                    if stored != actual or _canonical(record) != _canonical({
                            "schema": LEDGER_SCHEMA, "writer_fence": record["writer_fence"], **close}):
                        self._halt_locked(records, f"conflicting batch close {number}", manifest.stage_digest)
                        raise BatchConflict(f"conflicting batch close for batch {number}")
                    return record
            self._append(close)
            return self._records()[-1]


def _receipt_key(receipt: Mapping[str, Any]) -> tuple:
    return (receipt["stage_digest"], receipt["task"], receipt["root_id"], receipt["attempt"])


def validate_receipt(manifest: BatchManifest, receipt: Any, snapshot: Mapping[str, Any] | None = None) -> dict:
    if not isinstance(receipt, dict) or set(receipt) not in (RECEIPT_KEYS, RECEIPT_KEYS | {"reference_run"}):
        _exact(receipt, RECEIPT_KEYS, "receipt")
    value = receipt
    if value["schema"] != RECEIPT_SCHEMA:
        raise BatchStop(f"receipt schema must be {RECEIPT_SCHEMA}")
    if value["stage_digest"] != manifest.stage_digest:
        raise BatchStop("receipt stage_digest differs from the manifest")
    root = manifest.root(value["root_id"])
    if value["task"] != root["task"]:
        raise BatchStop("receipt task differs from the manifest root")
    if type(value["attempt"]) is not int or value["attempt"] < 1:
        raise BatchStop("receipt attempt must be a positive integer")
    if not isinstance(value["status"], str) or value["status"] not in TERMINAL_STATUSES:
        raise BatchStop("receipt status is not a valid terminal status")
    if type(value["charges_reconciled"]) is not bool:
        raise BatchStop("receipt charges_reconciled must be boolean")
    _text(value["owner"], "receipt.owner")
    if value["charges_reconciled"] is not True and not (
            isinstance(value["missingness"], list) and any(
                isinstance(row, dict) and row.get("code") == "unknown_billing"
                for row in value["missingness"])):
        raise BatchStop("receipt charges must be reconciled or explicitly unknown")
    if value["status"] in {"infrastructure_stop", "policy_stop"}:
        _text(value["failure_cause"], "receipt.failure_cause")
    elif value["failure_cause"] is not None:
        raise BatchStop("non-stop receipt must not carry a failure cause")
    if value["status"] == "empty":
        if manifest.data["scope"]["paper"] != "C" or manifest.data["scope"]["stage_type"] != "c_q2_digits_e2" or \
                not root["audit_policy"]["empty_allowed"]:
            raise BatchStop("empty status is only valid for an empty-enabled Paper C Q2 root")
        reference = [child for child in root["children"]
                     if child["arm"] == "reference" or child["action"] == "reference"]
        if len(reference) != 1:
            raise BatchStop("empty Q2 root needs exactly one reference child")
        expected_children = reference
    elif value["status"] in {"infrastructure_stop", "policy_stop"}:
        if not isinstance(value["children"], list):
            raise BatchStop("stopped receipt children must be a list")
        expected_children = []
        last_index = -1
        for child in value["children"]:
            _exact(child, set(CHILD_KEYS), "stopped receipt child")
            matches = [index for index, expected in enumerate(root["children"])
                       if _canonical(child) == _canonical(expected)]
            if len(matches) != 1 or matches[0] <= last_index:
                raise BatchStop("stopped receipt children must be an ordered subset of the manifest")
            last_index = matches[0]
            expected_children.append(child)
    else:
        expected_children = list(root["children"])
    if _canonical(value["children"]) != _canonical(expected_children):
        raise BatchStop("receipt children differ from the expected ordered children")
    if _canonical(value["pins"]) != _canonical(manifest.data["pins"]):
        raise BatchStop("receipt pins differ from the manifest")
    _hex(value["start_hash"], "receipt.start_hash")
    _hex(value["restore_hash"], "receipt.restore_hash")
    run_ids = _string_list(value["run_ids"], "receipt.run_ids", nonempty=False)
    job_ids = _string_list(value["job_ids"], "receipt.job_ids", nonempty=False)
    if value["status"] in {"complete", "scientific_failure", "infrastructure_stop", "policy_stop"}:
        if len(run_ids) != len(expected_children) or len(job_ids) != len(expected_children):
            raise BatchStop("receipt run and job ids must align with children")
    elif run_ids or job_ids:
        raise BatchStop("empty receipt must not carry run or job ids")
    if not isinstance(value["seed_sets"], list) or len(value["seed_sets"]) != len(expected_children):
        raise BatchStop("receipt seed_sets must align with children")
    for child, seeds in zip(expected_children, value["seed_sets"]):
        values = _int_list(seeds, "receipt seed set")
        expected_seeds = 1 if value["status"] == "empty" else \
            1 + (root["audit_policy"]["fresh_seeds"] if root["audit_policy"]["required"] else 0)
        if child["seed"] not in values or len(values) != expected_seeds:
            raise BatchStop("receipt seed set differs from its child and audit policy")
    expected_order = [child_key(child) for child in expected_children]
    if value["order"] != expected_order:
        raise BatchStop("receipt child order differs from the manifest")
    if root["audit_policy"]["paired"] and value["status"] in {"complete", "scientific_failure"}:
        aa = value["aa"]
        if not isinstance(aa, dict) or set(aa) != {"passed", "pairs"} or aa["passed"] is not True or \
                not isinstance(aa["pairs"], list) or not aa["pairs"]:
            raise BatchStop("paired receipt lacks a passing A/A record")
        for pair in aa["pairs"]:
            pair = _exact(pair, {"restore_hash", "reference_hash", "passed"}, "A/A pair")
            _hex(pair["restore_hash"], "A/A restore_hash")
            _hex(pair["reference_hash"], "A/A reference_hash")
            if pair["passed"] is not True or pair["restore_hash"] != pair["reference_hash"]:
                raise BatchStop("A/A restore does not match its reference")
    elif value["aa"] is not None:
        raise BatchStop("receipt carries an A/A record where none is due")
    if value["terminal_marker"] != "sealed":
        raise BatchStop("receipt terminal_marker must be sealed")
    if not isinstance(value["checksums"], dict):
        raise BatchStop("receipt checksums must be an object")
    for key, val in value["checksums"].items():
        _text(key, "checksum name")
        _hex(val, f"checksum {key}")
    if set(value["checksums"]) != set(expected_order):
        raise BatchStop("receipt checksums must name exactly the ordered children")
    resources = _exact(value["resources"], {
        "worker_runs", "manager_calls", "device_seconds", "cpu_seconds", "tokens",
    }, "receipt.resources")
    _nonnegative(resources["worker_runs"], "worker_runs", integer=True)
    _nonnegative(resources["manager_calls"], "manager_calls", integer=True)
    for key in ("device_seconds", "cpu_seconds", "tokens"):
        _nonnegative(resources[key], key)
    if resources["worker_runs"] > root["budgets"]["worker_runs"] or \
            resources["manager_calls"] > root["budgets"]["manager_calls"] or \
            any(resources[key] > root["budgets"][key] for key in ("device_seconds", "cpu_seconds", "tokens")):
        raise BatchStop("receipt resources exceed the root budgets")
    charges = _exact(value["charges"], {"reserved", "actual", "currency"}, "receipt.charges")
    _nonnegative(charges["reserved"], "charges.reserved")
    _nonnegative(charges["actual"], "charges.actual")
    _text(charges["currency"], "charges.currency")
    if charges["reserved"] != root["budgets"]["reserved_charge"] or \
            charges["currency"] != root["budgets"]["currency"]:
        raise BatchStop("receipt charge reservation differs from the root budget")
    if charges["actual"] > charges["reserved"]:
        raise BatchStop("receipt actual charge exceeds its reservation")
    if value["status"] == "empty" and (any(resources[key] != 0 for key in resources) or
                                       charges["actual"] != 0):
        raise BatchStop("empty Q2 receipt must carry zero branch resources and charge")
    reference = value.get("reference_run")
    if reference is not None:
        if value["status"] != "empty":
            raise BatchStop("reference_run is only valid for an empty Q2 receipt")
        reference = _exact(reference, {"run_id", "job_id", "resources", "actual_charge"}, "reference_run")
        _text(reference["run_id"], "reference_run.run_id")
        _text(reference["job_id"], "reference_run.job_id")
        reference_resources = _exact(reference["resources"], {
            "worker_runs", "manager_calls", "device_seconds", "cpu_seconds", "tokens",
        }, "reference_run.resources")
        _nonnegative(reference_resources["worker_runs"], "reference worker_runs", integer=True)
        _nonnegative(reference_resources["manager_calls"], "reference manager_calls", integer=True)
        for key in ("device_seconds", "cpu_seconds", "tokens"):
            _nonnegative(reference_resources[key], f"reference {key}")
        _nonnegative(reference["actual_charge"], "reference_run.actual_charge")
        if reference["actual_charge"] > charges["reserved"]:
            raise BatchStop("reference run actual charge exceeds its reservation")
        totals = receipt_resource_totals(value)
        if totals["worker_runs"] > root["budgets"]["worker_runs"] or \
                totals["manager_calls"] > root["budgets"]["manager_calls"] or \
                any(totals[key] > root["budgets"][key] for key in ("device_seconds", "cpu_seconds", "tokens")):
            raise BatchStop("reference run resources exceed the root budgets")
    if not isinstance(value["missingness"], list):
        raise BatchStop("receipt missingness must be a list")
    valid_children = {child_key(child) for child in root["children"]}
    missingness_keys = []
    for row in value["missingness"]:
        row = _exact(row, {"code", "child", "detail"}, "missingness row")
        if not isinstance(row["code"], str) or row["code"] not in {
                "empty_root", "missing_run", "unknown_billing", "unresolved_job", "resolved"}:
            raise BatchStop("receipt has an unknown missingness code")
        if row["child"] is not None:
            _text(row["child"], "missingness child")
            if row["child"] not in valid_children:
                raise BatchStop("missingness child is not in the root roster")
        _text(row["detail"], "missingness detail")
        if row["code"] == "empty_root" and value["status"] != "empty":
            raise BatchStop("empty_root missingness requires an empty receipt")
        missingness_keys.append(_canonical(row))
    if value["status"] in {"infrastructure_stop", "policy_stop"}:
        declared_children = {row["child"] for row in value["missingness"] if row["child"] is not None}
        missing_children = valid_children - set(expected_order)
        if not missing_children <= declared_children:
            raise BatchStop("stopped receipt must account for every unstarted child")
    if len(set(missingness_keys)) != len(missingness_keys):
        raise BatchStop("receipt repeats a missingness row")
    if value["status"] in {"infrastructure_stop", "policy_stop"} and not value["missingness"]:
        raise BatchStop("stop receipt needs explicit missingness")
    if value["status"] == "empty" and (len(value["missingness"]) != 1 or
                                       value["missingness"][0]["code"] != "empty_root"):
        raise BatchStop("empty receipt needs exactly one declared empty_root reason")
    if snapshot is not None:
        key = _receipt_key(value)
        intent = snapshot["intents"].get(key)
        if intent is None:
            raise BatchStop("receipt has no matching reservation")
        if value["owner"] != intent["owner"]:
            raise BatchStop("receipt owner differs from the durable reservation")
        if _canonical(intent["children"]) != _canonical(root["children"]):
            raise BatchStop("receipt reservation children differ from the manifest")
        expected_reservation = {
            "worker_runs": root["budgets"]["worker_runs"],
            "manager_calls": root["budgets"]["manager_calls"],
            "device_seconds": root["budgets"]["device_seconds"],
            "cpu_seconds": root["budgets"]["cpu_seconds"],
            "tokens": root["budgets"]["tokens"],
            "reserved_charge": root["budgets"]["reserved_charge"],
            "fresh_audit_seeds": root["audit_policy"]["fresh_seeds"],
        }
        if _canonical(intent["reservation"]) != _canonical(expected_reservation):
            raise BatchStop("durable reservation differs from the root budgets")
        if key in snapshot["receipts"] and _canonical(snapshot["receipts"][key]["receipt"]) != _canonical(value):
            raise BatchConflict("receipt conflicts with the durable ledger")
        new_runs = set(receipt_run_ids(value))
        new_jobs = set(receipt_job_ids(value))
        for other_key, record in snapshot["receipts"].items():
            if other_key == key or record.get("stage_digest") != manifest.stage_digest:
                continue
            other = record["receipt"]
            if new_runs.intersection(receipt_run_ids(other)):
                raise BatchConflict("receipt repeats run ids from another unit or attempt")
            if new_jobs.intersection(receipt_job_ids(other)):
                raise BatchConflict("receipt repeats job ids from another unit or attempt")
    return value


def _halt_after_receipt(manifest: BatchManifest, snapshot: Mapping[str, Any], receipt: Mapping[str, Any]) -> bool:
    if receipt["status"] == "policy_stop" or receipt["failure_cause"] in manifest.data["stop_conditions"]:
        return True
    if any(row["code"] in {"unknown_billing", "unresolved_job", "missing_run"}
           for row in receipt["missingness"]):
        return True
    if receipt["status"] != "infrastructure_stop":
        return False
    return retry_decision(manifest, snapshot, receipt["root_id"]) is RetryDecision.DENY


def retry_decision(manifest: BatchManifest, snapshot: Mapping[str, Any], root_id: str) -> RetryDecision:
    """The single retry decision point: ALLOW, HOLD for a gap, or DENY/STOP."""
    if any(halt.get("stage_digest") in {"*", manifest.stage_digest}
           for halt in snapshot.get("halts", [])):
        raise BatchStop("batch ledger is halted; coordinator disposition is required")
    root = manifest.root(root_id)
    matches = sorted(
        (record for key, record in snapshot["receipts"].items()
         if key[:3] == (manifest.stage_digest, root["task"], root_id)),
        key=lambda record: record["attempt"],
    )
    if not matches:
        return RetryDecision.DENY
    if len(matches) > 1:
        return RetryDecision.DENY
    receipt = matches[0]["receipt"]
    validate_receipt(manifest, receipt, snapshot)
    if receipt["status"] != "infrastructure_stop":
        return RetryDecision.DENY
    policy = manifest.data["retry"]
    if policy["permission"] != "one_infrastructure_retry" or policy["max_attempts"] < 2:
        return RetryDecision.DENY
    if receipt["attempt"] >= policy["max_attempts"]:
        return RetryDecision.DENY
    if receipt["failure_cause"] not in policy["allowlist"] or receipt["failure_cause"] in manifest.data["stop_conditions"]:
        return RetryDecision.DENY
    if receipt["charges_reconciled"] is not True or any(
            row["code"] != "resolved" for row in receipt["missingness"]):
        return RetryDecision.DENY

    order = [item["root_id"] for item in manifest.roots]
    index = order.index(root_id)
    first_status: dict[str, str] = {}
    for item in manifest.roots:
        rows = [record for key, record in snapshot["receipts"].items()
                if key[:3] == (manifest.stage_digest, item["task"], item["root_id"]) and key[3] == 1]
        if len(rows) > 1:
            raise BatchStop("retry decision found duplicate first attempts")
        if rows:
            first_status[item["root_id"]] = rows[0]["receipt"]["status"]

    # A known adjacent two-root infrastructure streak stops even if an earlier
    # root is still unresolved. A lone failure with an earlier gap only holds.
    streak = 0
    for prior in order[:index + 1]:
        streak = streak + 1 if first_status.get(prior) == "infrastructure_stop" else 0
        if streak >= policy["distinct_root_streak"]:
            return RetryDecision.DENY
    if any(prior not in first_status for prior in order[:index]):
        return RetryDecision.HOLD
    return RetryDecision.ALLOW


def _retry_allowed(manifest: BatchManifest, snapshot: Mapping[str, Any], root_id: str) -> bool:
    return retry_decision(manifest, snapshot, root_id) is RetryDecision.ALLOW


def retry_allowed(manifest: BatchManifest, ledger: BatchLedger, root_id: str) -> bool:
    """Apply the single infrastructure retry and ordered distinct-root streak rules."""
    return _retry_allowed(manifest, ledger.snapshot(), root_id)


def project_compute_manifest(local_manifest: BatchManifest | Mapping[str, Any], **kwargs: Any) -> dict:
    """Local-owned entry point for the agreed Compute manifest projection."""
    parsed = local_manifest if isinstance(local_manifest, BatchManifest) else parse_manifest(local_manifest)
    from r1.batch.interop import project_local_manifest
    return project_local_manifest(parsed.data, **kwargs)


def _close_receipts(manifest: BatchManifest, snapshot: Mapping[str, Any], root_ids: list[str]) -> list[dict]:
    known_roots = {root["root_id"] for root in manifest.roots}
    for key, record in snapshot["receipts"].items():
        if key[0] == manifest.stage_digest and key[2] not in known_roots:
            raise BatchStop(f"batch close found unknown root {key[2]}")
    for key in snapshot["intents"]:
        if key[0] == manifest.stage_digest and key[2] in root_ids and key not in snapshot["receipts"]:
            raise BatchStop(f"batch close found an unresolved intent for {key[2]}")
    receipts: list[dict] = []
    for root_id in root_ids:
        root = manifest.root(root_id)
        matches = sorted(
            (record for key, record in snapshot["receipts"].items()
             if key[:3] == (manifest.stage_digest, root["task"], root_id)),
            key=lambda record: record["attempt"],
        )
        if not matches:
            raise BatchStop(f"batch close needs a terminal receipt for {root_id}")
        if [record["attempt"] for record in matches] != list(range(1, len(matches) + 1)):
            raise BatchStop(f"batch close found a missing or duplicate attempt for {root_id}")
        if len(matches) > manifest.data["retry"]["max_attempts"]:
            raise BatchStop(f"batch close found too many attempts for {root_id}")
        for prior in matches[:-1]:
            validate_receipt(manifest, prior["receipt"], snapshot)
            if prior["receipt"]["status"] != "infrastructure_stop":
                raise BatchStop(f"batch close found a non-infrastructure prior attempt for {root_id}")
            if prior["receipt"]["failure_cause"] not in manifest.data["retry"]["allowlist"] or \
                    any(row["code"] != "resolved" for row in prior["receipt"]["missingness"]):
                raise BatchStop(f"batch close found an unreconciled prior retry for {root_id}")
        final = matches[-1]["receipt"]
        validate_receipt(manifest, final, snapshot)
        if final["status"] in {"infrastructure_stop", "policy_stop"}:
            raise BatchStop(f"batch close refuses an unresolved terminal stop for {root_id}")
        if final["missingness"] and any(row["code"] != "empty_root" for row in final["missingness"]):
            raise BatchStop(f"batch close refuses missingness for {root_id}")
        receipts.extend(record["receipt"] for record in matches)
    seen_runs: set[str] = set()
    seen_jobs: set[str] = set()
    for receipt in receipts:
        runs = receipt_run_ids(receipt)
        jobs = receipt_job_ids(receipt)
        if len(set(runs)) != len(runs) or seen_runs.intersection(runs):
            raise BatchStop("batch close found duplicate run ids")
        if len(set(jobs)) != len(jobs) or seen_jobs.intersection(jobs):
            raise BatchStop("batch close found duplicate job ids")
        seen_runs.update(runs)
        seen_jobs.update(jobs)
    _check_accounting(manifest, snapshot)
    return receipts


def build_batch_close(manifest: BatchManifest, snapshot: Mapping[str, Any], number: int,
                      *, reconciliation: Mapping[str, Any]) -> dict:
    """Build Compute's hash-linked close payload from Local's validated policy."""
    roots = manifest.batch(number)
    recon = _exact(dict(reconciliation), {"jobs", "leases", "billing", "artifacts"}, "reconciliation")
    for key in recon:
        _string_list(recon[key], f"reconciliation.{key}", nonempty=False)
        if recon[key]:
            raise BatchStop(f"batch close refuses unresolved {key}")
    receipts = _close_receipts(manifest, snapshot, roots)
    closes = snapshot.get("closes") or {}
    prior = closes.get(str(number - 1)) if isinstance(closes, Mapping) else None
    if prior is None and isinstance(closes, Mapping):
        prior = closes.get((manifest.stage_digest, "__batch__", str(number - 1), 0))
    if number > 1:
        if not isinstance(prior, Mapping) or prior.get("batch") != number - 1 or \
                prior.get("stage_digest") != manifest.stage_digest or \
                not isinstance(prior.get("close_sha256"), str) or not HEX.fullmatch(prior["close_sha256"]):
            raise BatchStop(f"batch close requires the validated close for batch {number - 1}")
        if prior.get("schema") == "r1.batch.batch-receipt/v1":
            prior_payload = {key: value for key, value in prior.items() if key != "close_sha256"}
            expected_prior_hash = _sha(_canonical(prior_payload))
        else:
            expected_prior_hash = _close_digest(prior)
        if expected_prior_hash != prior["close_sha256"]:
            raise BatchStop(f"batch close predecessor {number - 1} has an invalid close hash")
    close = {
        "schema": "r1.batch.batch-receipt/v1",
        "stage_digest": manifest.stage_digest,
        "batch": number,
        "root_ids": roots,
        "receipt_sha256": [_sha(_canonical(receipt)) for receipt in receipts],
        "previous_close_sha256": None if number == 1 else (prior or {}).get("close_sha256"),
        "reconciliation": recon,
    }
    close["close_sha256"] = _sha(_canonical(close))
    return close


def validate_batch_close(manifest: BatchManifest, snapshot: Mapping[str, Any], close: Mapping[str, Any]) -> dict:
    expected = build_batch_close(manifest, snapshot, close.get("batch"), reconciliation=close.get("reconciliation") or {})
    if _canonical(dict(close)) != _canonical(expected):
        raise BatchConflict("batch close differs from Local's validated hash-linked payload")
    return dict(close)


def pilot_projection_digest(document: Mapping[str, Any]) -> str:
    """Pre-signature pilot commitment. The final stage digest stays unchanged."""
    scope = document["scope"]
    if scope["paper"] != "B" or scope["stage_type"] != "paper_b_t0_budget_pilot":
        raise BatchStop("wrong pilot scope")
    _hex(scope["approved_note_sha256"], "approved_note_sha256")
    projected = dict(document, scope=dict(scope, approved_note_sha256="0" * 64))
    projected["stage_digest"] = manifest_digest(projected)
    return parse_manifest(projected).stage_digest


def verify_pilot_bytes(raw: bytes, *, projection: str, signed_note: bytes,
                       note_sha256: str, stage_digest: str, file_sha256: str) -> BatchManifest:
    """Compare exact bytes to independent published pins. Does not grant authority."""
    if _sha(raw) != file_sha256 or not signed_note or _sha(signed_note) != note_sha256:
        raise BatchStop("pilot file or note hash mismatch")
    local = parse_manifest(json.loads(raw))
    if (raw != _canonical(local.data) or local.stage_digest != stage_digest
            or local.data["scope"]["approved_note_sha256"] != note_sha256
            or pilot_projection_digest(local.data) != projection):
        raise BatchStop("pilot projection or final manifest mismatch")
    return local
