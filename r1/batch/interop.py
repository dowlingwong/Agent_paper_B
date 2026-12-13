"""Integration bridge between Local's accepted manifest/policy and Compute's ledger.

The integration rule agreed in ``compute/20261213-12`` is:

* **one Compute unit = one Local root.**  A Local root is the indivisible
  scheduling unit (its children are arms/seeds of one paired root).  Compute
  never maps a child to its own scheduler job; it launches one pinned root
  driver per Local root.
* **Compute's event log is the only durable ledger.**  Local's policy functions
  (``validate_receipt``, ``batches()``, retry and close policy) are read-only
  consumers of a snapshot projected from that log.  Nothing writes a second
  ledger.
* **The unit driver emits the scientific receipt fields.**  It writes
  ``local_receipt.json`` inside its attempt directory; the wrapper hashes it and
  records it in ``status.json``; the monitor merges the process fields and asks
  Local's validator before the unit counts as verified.

This module contains no scheduler and no evidence access.  It authorizes no
stage.
"""
from __future__ import annotations

import copy
import math
from typing import Any, Callable, Mapping

from .manifest import ManifestError, Root, StageManifest, validate
from .policy import build_batch_close, map_compute_status, parse_manifest as parse_local_manifest
from .util import canonical_json, sha256_bytes

LOCAL_MANIFEST_SCHEMA = "r1_batch_manifest/v1"
LOCAL_RECEIPT_SCHEMA = "r1_batch_receipt/v1"
LOCAL_CHILD_KEYS = ("arm", "cap", "action", "repeat", "seed")
LOCAL_TERMINAL_STATUSES = {"complete", "scientific_failure", "empty", "infrastructure_stop", "policy_stop"}


class InteropError(RuntimeError):
    pass


class InteropContradiction(InteropError):
    """The driver declaration contradicts adapter-observed process truth."""


class InteropReceiptAbsent(InteropError):
    """The driver wrote no sidecar at all (distinct from a present bad one)."""


def _sha(value: Any) -> str:
    return sha256_bytes(canonical_json(value))


def _child_key(child: Mapping[str, Any]) -> str:
    try:
        return ":".join(str(child[key]) for key in LOCAL_CHILD_KEYS)
    except KeyError as exc:
        raise InteropError(f"Local child is missing {exc.args[0]!r}") from exc


def batches(manifest: StageManifest) -> list[list[str]]:
    """The Local ``batches()`` split, applied to the projected manifest.

    Batch size counts roots, never children.  A mandatory task boundary ends a
    batch as soon as the task changes; the final short batch closes as-is.
    """
    size = manifest.batch_size
    boundaries = set(manifest.batch_boundaries)
    out: list[list[str]] = []
    current: list[str] = []
    task: str | None = None
    for root in manifest.roots:
        if "task" in boundaries and current and root.task != task:
            out.append(current)
            current = []
        current.append(root.root_id)
        task = root.task
        if len(current) == size:
            out.append(current)
            current = []
    if current:
        out.append(current)
    return out


def batch_number(manifest: StageManifest, root_id: str) -> int:
    for number, root_ids in enumerate(batches(manifest), start=1):
        if root_id in root_ids:
            return number
    raise InteropError(f"root {root_id!r} is not in the manifest roster")


def owner_token(manifest: StageManifest, unit: Mapping[str, Any]) -> str:
    """Stable ownership token; one identity per stage, not one per process."""
    key = str(unit.get("key") or "")
    attempt = int(unit.get("attempt", 1))
    return f"{manifest.stage_digest[:8]}:{key[:12]}:a{attempt}"


def _local_budgets(local_root: Mapping[str, Any]) -> dict:
    budgets = local_root.get("budgets")
    if not isinstance(budgets, dict):
        raise InteropError("Local root has no budgets object")
    return budgets


def _local_audit(local_root: Mapping[str, Any]) -> dict:
    audit = local_root.get("audit_policy")
    if not isinstance(audit, dict):
        raise InteropError("Local root has no audit_policy object")
    return audit


def project_local_manifest(
    local: Mapping[str, Any],
    *,
    host: Mapping[str, Any],
    commands: Mapping[str, list[str]],
    roots_meta: Mapping[str, Mapping[str, Any]] | None = None,
    caps: Mapping[str, Any] | None = None,
    scope: str = "engineering",
    authorization: Mapping[str, Any] | None = None,
    retry: Mapping[str, Any] | None = None,
    stop: Mapping[str, Any] | None = None,
    accounting: Mapping[str, Any] | None = None,
) -> dict:
    """Derive a Compute manifest from an accepted Local manifest, deterministically.

    ``commands`` supplies the Coordinator-reviewed pinned driver command for
    each Local root.  Host metadata supplies placement and storage. Reservation
    columns are derived from Local budgets. A GPU placement reserves its device
    time on the named GPU. CPU-only placement reserves no GPU hours.
    """
    if not isinstance(local, Mapping) or local.get("schema") != LOCAL_MANIFEST_SCHEMA:
        raise InteropError(f"local manifest schema must be {LOCAL_MANIFEST_SCHEMA}")
    stage_id = local.get("stage_id")
    stage_digest = local.get("stage_digest")
    if not isinstance(stage_id, str) or not isinstance(stage_digest, str):
        raise InteropError("local manifest has no stage_id/stage_digest")
    if len(stage_digest) != 64 or any(ch not in "0123456789abcdef" for ch in stage_digest):
        raise InteropError("local stage_digest must be 64 lowercase hex characters")
    body = {key: value for key, value in local.items() if key != "stage_digest"}
    if _sha(body) != stage_digest:
        raise InteropError("local stage_digest does not match the Local manifest body")
    parse_local_manifest(dict(local))
    local_roots = local.get("roots")
    if not isinstance(local_roots, list) or not local_roots:
        raise InteropError("local manifest has no roots")
    local_scope = local.get("scope") or {}
    pins = copy.deepcopy(local.get("pins") or {})
    batch = local.get("batch") or {}
    root_meta = roots_meta or {}
    roots: list[dict] = []
    for index, local_root in enumerate(local_roots):
        if not isinstance(local_root, Mapping):
            raise InteropError(f"local roots[{index}] is not an object")
        root_id = local_root.get("root_id")
        if not isinstance(root_id, str) or not root_id:
            raise InteropError(f"local roots[{index}] has no root_id")
        command = commands.get(root_id)
        if not isinstance(command, (list, tuple)) or not command:
            raise InteropError(f"no pinned driver command supplied for Local root {root_id!r}")
        meta = dict(root_meta.get(root_id) or {})
        budgets = _local_budgets(local_root)
        audit = _local_audit(local_root)
        device = float(budgets["device_seconds"]) / 3600
        cpu = float(budgets["cpu_seconds"]) / 3600
        if (budgets["device_seconds"] and not device) or (budgets["cpu_seconds"] and not cpu):
            raise InteropError(f"{root_id}: positive seconds rounded to zero hours")
        reservations = {
            "gpu_hours": device if meta.get("gpu_uuid") else 0.0,
            "cpu_hours": cpu,
            "device_hours": device,
            "tokens": float(budgets["tokens"]),
            "money_cny": float(budgets["reserved_charge"]),
        }
        for field, amount in reservations.items():
            if field in meta and (type(meta[field]) not in (int, float) or meta[field] != amount):
                raise InteropError(f"{root_id}: {field} conflicts with Local reservation")
        entry = {
            "root_id": root_id,
            "task": local_root.get("task"),
            "command": list(command),
            "arm": "default",
            "arms": list(local_root.get("arms") or []),
            "script_sha256": meta.get("script_sha256"),
            "executable_sha256": meta.get("executable_sha256", ""),
            "repeat": 0,
            "seed": None,
            "reserved_bytes": int(meta.get("reserved_bytes", 0)),
            "peak_bytes": int(meta.get("peak_bytes", 0)),
            "gpu_uuid": meta.get("gpu_uuid"),
            **reservations,
            "worker": meta.get("worker"),
            "money_usd": float(meta.get("money_usd", 0.0)),
            "local": copy.deepcopy(dict(local_root)),
        }
        # The Local currency must be CNY for the present projection.  A second
        # currency needs a separately reviewed conversion, never a silent map.
        currency = budgets.get("currency")
        if currency != "CNY":
            raise InteropError(
                f"Local root {root_id!r} uses currency {currency!r}; Compute projects CNY only"
            )
        # Keep the audit policy visible to the receipt builder.
        entry["local"]["audit_policy"] = copy.deepcopy(audit)
        roots.append(entry)
    if len({root["root_id"] for root in roots}) != len(roots):
        raise InteropError("local manifest repeats a root_id")

    # Always materialize device_hours, including zero. The monitor otherwise
    # falls back to GPU + CPU, double-counting CPU against the device budget.
    caps = dict(caps) if caps is not None else {}
    caps.setdefault("max_units", len(roots))
    local_caps = local["accounting"]["caps"]
    sources = {"cpu_hours": ("cpu_seconds",), "device_hours": ("device_seconds",),
               "gpu_hours": ("device_seconds",), "tokens": ("tokens",),
               "money_cny": ("reserved_charge", "actual_charge", "monetary")}
    for field, names in sources.items():
        key = f"max_{field}" if field in ("tokens", "device_hours") else field
        amounts = [root[field] for root in roots]
        # Mirror the monitor's ordered additions even on Python versions
        # where sum() uses compensated summation.
        total = 0.0
        for amount in amounts:
            total += amount
        ceiling = min((local_caps[n] / (3600 if n.endswith("_seconds") else 1)
                       for n in names if n in local_caps), default=math.inf)
        # The monitor counts device/token reservations even after completion.
        # Local check_accounting separately enforces actual + outstanding in
        # native units on every admission. Reusing its limit here would count
        # unused reservations as spent, or round an exact seconds cap down.
        cumulative = field in ("tokens", "device_hours")
        default = total if cumulative else min(total, ceiling)
        limit = caps.setdefault(key, default)
        if (type(limit) not in (float, int) or not math.isfinite(limit)
                or min(limit, ceiling) < max(amounts) or (not cumulative and limit > ceiling)):
            raise InteropError(f"{key} must cover the largest root and respect Local caps")
    auth = {
        "authorized": True,
        "scope": scope,
        "note_path": local_scope.get("approved_note_path"),
        "note_sha256": local_scope.get("approved_note_sha256"),
        "authorization_row": local_scope.get("authorization_row"),
    }
    if authorization:
        auth.update(dict(authorization))
    local_retry = local.get("retry") or {}
    max_attempts = int(local_retry.get("max_attempts", 1))
    retry_doc = {
        "allowlist": list((retry or {}).get(
            "allowlist",
            local_retry.get("allowlist", []) if local_retry.get("permission") == "one_infrastructure_retry" else [],
        )),
        "max_per_unit": int((retry or {}).get("max_per_unit", max(0, max_attempts - 1))),
        "streak_limit": int((retry or {}).get("streak_limit", local_retry.get("distinct_root_streak", 2))),
    }
    if stop is not None:
        stop_doc = dict(stop)
    elif isinstance(local.get("stop_conditions"), dict):
        stop_doc = dict(local["stop_conditions"])
    else:
        stop_doc = {"max_consecutive_failures": 2}
    account_doc = dict(accounting or local.get("accounting") or {})
    account_doc.setdefault("require_independent_charge", True)
    doc = {
        "schema": "r1.batch.stage/v1",
        "stage_id": stage_id,
        "stage_digest": stage_digest,
        "authorization": auth,
        "pins": pins,
        "host": dict(host),
        "roots": roots,
        "batch": {
            "size": int(batch.get("size", len(roots))),
            "concurrency": int(batch.get("concurrency", 1)),
            "boundaries": list(batch.get("boundaries", [])),
        },
        "caps": dict(caps),
        "retry": retry_doc,
        "stop": stop_doc,
        "accounting": account_doc,
    }
    # Validate the projection now: a projected manifest that the monitor would
    # refuse must fail in the generator, not after a ledger event.
    validate(doc)
    return doc


def _mapped_status(status: Any, driver: Mapping[str, Any]) -> str:
    from .policy import BatchStop
    try:
        return map_compute_status(status, driver)
    except BatchStop as exc:
        raise InteropContradiction(str(exc)) from exc


def local_receipt_for_unit(
    manifest: StageManifest,
    unit: Mapping[str, Any],
    status: Any,
    receipt: Mapping[str, Any],
) -> dict | None:
    """Build Local's ``r1_batch_receipt/v1`` from the unit driver + process facts.

    The driver owns the scientific fields; Compute owns ``owner``, ``job_ids``
    and the process-level charge verdict.  A Local-carried root without a
    driver receipt is refused rather than guessed.
    """
    root: Root = manifest.root(unit["root_id"])
    if not root.local:
        return None
    driver = getattr(status, "local_receipt", None)
    if driver is None:
        raise InteropReceiptAbsent(
            f"unit {unit.get('key')!r} has Local metadata but its driver wrote no local_receipt.json"
        )
    if not isinstance(driver, dict):
        raise InteropError(
            f"unit {unit.get('key')!r} has a present local_receipt sidecar that is not a JSON object "
            f"({type(driver).__name__})"
        )
    local_root = root.local
    children = local_root.get("children")
    if not isinstance(children, list) or not children:
        raise InteropError("Local root has no children")
    mapped_status = _mapped_status(status, driver)
    # A stopped receipt may cover an ordered subset of the root's children;
    # every unstarted child must still be named in missingness by the driver.
    if mapped_status == "empty":
        receipt_children = [child for child in children
                            if child.get("arm") == "reference" or child.get("action") == "reference"]
        if len(receipt_children) != 1:
            raise InteropError("empty Local root needs exactly one reference child")
    elif mapped_status in ("infrastructure_stop", "policy_stop"):
        receipt_children = driver.get("children", [])
        if not isinstance(receipt_children, list):
            raise InteropError("driver children must be an ordered list")
        indices = []
        for child in receipt_children:
            matches = [i for i, expected in enumerate(children) if expected == child]
            if len(matches) != 1:
                raise InteropError("driver child is not in the Local root roster")
            indices.append(matches[0])
        if indices != sorted(indices):
            raise InteropError("driver children must keep the Local roster order")
    else:
        receipt_children = list(children)
    order = [_child_key(child) for child in receipt_children]
    supplied_order = driver.get("order")
    if supplied_order is not None and list(supplied_order) != order:
        raise InteropError("driver order does not match the Local root's ordered children")
    seed_sets = driver.get("seed_sets")
    if not isinstance(seed_sets, list) or len(seed_sets) != len(receipt_children):
        raise InteropError("driver must supply one seed set per receipt child")
    checksums = driver.get("checksums")
    if not isinstance(checksums, dict) or set(checksums) != set(order):
        raise InteropError("driver checksums must name exactly the ordered receipt children")
    resources = driver.get("resources")
    if not isinstance(resources, dict):
        raise InteropError("driver must supply the Local resource counters")
    for key in ("worker_runs", "manager_calls", "device_seconds", "cpu_seconds", "tokens"):
        if key not in resources:
            raise InteropError(f"driver resources is missing {key!r}")
    missingness = copy.deepcopy(driver.get("missingness", []))
    if not isinstance(missingness, list):
        raise InteropError("driver missingness must be a list")
    budget_charge = float(_local_budgets(local_root).get("reserved_charge", 0.0))
    currency = _local_budgets(local_root).get("currency", "CNY")
    actual_charge = float((status.charge or {}).get("money_cny", 0.0))
    job_ids = driver.get("job_ids")
    if mapped_status == "empty":
        # Local's empty Q2 receipt carries no run or job ids at all.
        run_ids = driver.get("run_ids") or []
        job_ids = job_ids or []
        if run_ids or job_ids:
            raise InteropError("an empty Local receipt must not carry run or job ids")
    else:
        if not isinstance(job_ids, list) or len(job_ids) != len(receipt_children):
            raise InteropError("driver must supply one job id per receipt child")
        run_ids = driver.get("run_ids")
        if not isinstance(run_ids, list) or len(run_ids) != len(receipt_children):
            raise InteropError("driver must supply one run id per receipt child")
    charges_reconciled = receipt.get("charge_verified") is True
    reference_run = copy.deepcopy(driver.get("reference_run")) if mapped_status == "empty" else None
    if mapped_status != "empty" and driver.get("reference_run") is not None:
        raise InteropError("reference_run is only valid for an empty Local receipt")
    if not charges_reconciled and mapped_status == "empty" and actual_charge == 0.0:
        # An empty Q2 root spends nothing; its zero charge is reconciled by
        # construction rather than by a missing invoice.
        charges_reconciled = True
    if not charges_reconciled and not any(
        isinstance(row, dict) and row.get("code") == "unknown_billing" for row in missingness
    ):
        raise InteropError(
            "Local receipt needs reconciled charges or an explicit unknown_billing missingness row"
        )
    local_receipt = {
        "schema": LOCAL_RECEIPT_SCHEMA,
        "stage_digest": manifest.stage_digest,
        "task": root.task,
        "root_id": root.root_id,
        "attempt": int(unit.get("attempt", 1)),
        "status": mapped_status,
        "children": copy.deepcopy(receipt_children),
        "pins": copy.deepcopy(manifest.pins),
        "start_hash": driver.get("start_hash"),
        "restore_hash": driver.get("restore_hash"),
        "run_ids": copy.deepcopy(run_ids),
        "job_ids": copy.deepcopy(job_ids),
        "owner": owner_token(manifest, unit),
        "seed_sets": copy.deepcopy(seed_sets),
        "order": order,
        "aa": copy.deepcopy(driver.get("aa")),
        "terminal_marker": "sealed",
        "checksums": copy.deepcopy(checksums),
        "resources": copy.deepcopy(resources),
        "charges": {"reserved": budget_charge, "actual": actual_charge, "currency": currency},
        "missingness": missingness,
        "failure_cause": driver.get("failure_cause")
        or getattr(status, "infrastructure_reason", None),
        "charges_reconciled": charges_reconciled,
        **({"reference_run": reference_run} if reference_run is not None else {}),
    }
    return local_receipt


def adapter_stop_receipt(
    manifest: StageManifest,
    unit: Mapping[str, Any],
    status: Any,
    *,
    reason: str,
    attempt: int,
    charges_reconciled: bool,
    actual_charge: float = 0.0,
    positive_absence: bool = False,
) -> dict | None:
    """Build the Local ``infrastructure_stop`` receipt for an attempt that died
    before its driver could write one.

    The adapter's terminal evidence is the authority for the stop; no scientific
    field is invented.  The receipt covers no started child (an empty ordered
    subset), declares every unstarted child, and carries zero resources.  A
    retry remains possible only when the charge position reconciles; otherwise
    the receipt declares ``unknown_billing`` and the ordinary halt rules apply.
    """
    root: Root = manifest.root(unit["root_id"])
    if not root.local:
        return None
    local_root = root.local
    children = local_root.get("children")
    if not isinstance(children, list) or not children:
        raise InteropError("Local root has no children")
    detail = (
        "positive adapter absence: no child started and nothing was charged"
        if positive_absence
        else f"adapter-verified {reason}: the driver wrote no Local receipt"
    )
    code = "resolved" if charges_reconciled else "unknown_billing"
    missingness = [
        {"code": code, "child": _child_key(child), "detail": detail}
        for child in children
    ]
    evidence = {
        "remote_name": getattr(status, "remote_name", None),
        "state": getattr(status, "state", None),
        "exit": getattr(status, "exit", None),
        "reason": reason,
        "positive_absence": bool(positive_absence),
        "detail": detail,
    }
    budgets = _local_budgets(local_root)
    reserved = float(budgets.get("reserved_charge", 0.0))
    return {
        "schema": LOCAL_RECEIPT_SCHEMA,
        "stage_digest": manifest.stage_digest,
        "task": root.task,
        "root_id": root.root_id,
        "attempt": int(attempt),
        "status": "infrastructure_stop",
        "children": [],
        "pins": copy.deepcopy(manifest.pins),
        "start_hash": _sha({"start": evidence}),
        "restore_hash": _sha({"restore": evidence}),
        "run_ids": [],
        "job_ids": [],
        "owner": owner_token(manifest, {"key": unit.get("key"), "attempt": attempt}),
        "seed_sets": [],
        "order": [],
        "aa": None,
        "terminal_marker": "sealed",
        "checksums": {},
        "resources": {
            "worker_runs": 0,
            "manager_calls": 0,
            "device_seconds": 0.0,
            "cpu_seconds": 0.0,
            "tokens": 0,
        },
        "charges": {
            "reserved": reserved,
            "actual": float(actual_charge),
            "currency": budgets.get("currency", "CNY"),
        },
        "missingness": missingness,
        "failure_cause": reason,
        "charges_reconciled": bool(charges_reconciled),
    }


def snapshot_for_local(manifest: StageManifest, state: Mapping[str, Any]) -> dict:
    """Project Compute's ledger state into the snapshot Local's policy reads.

    This is a read adapter.  It never writes a Local ledger and never mutates
    Compute's state.
    """
    intents: dict[tuple, dict] = {}
    receipts: dict[tuple, dict] = {}
    for key, unit in (state.get("units") or {}).items():
        root = manifest.root(unit["root_id"])
        if not root.local:
            continue
        budgets = _local_budgets(root.local)
        audit = _local_audit(root.local)
        # Every attempt has its own reservation key; a retry's prior attempt is
        # still part of the same root and Local's validator needs it.
        attempts = {int(item.get("attempt", 0)) for item in unit.get("attempts") or []}
        attempts.add(int(unit.get("attempt", 0)))
        attempts.discard(0)
        for attempt in sorted(attempts):
            intent_key = (manifest.stage_digest, root.task, root.root_id, attempt)
            intents[intent_key] = {
                "stage_digest": manifest.stage_digest,
                "task": root.task,
                "root_id": root.root_id,
                "attempt": attempt,
                "owner": owner_token(manifest, {"key": key, "attempt": attempt}),
                "children": copy.deepcopy(root.local["children"]),
                "reservation": {
                    "worker_runs": budgets.get("worker_runs"),
                    "manager_calls": budgets.get("manager_calls"),
                    "device_seconds": budgets.get("device_seconds"),
                    "cpu_seconds": budgets.get("cpu_seconds"),
                    "tokens": budgets.get("tokens"),
                    "reserved_charge": budgets.get("reserved_charge"),
                    "fresh_audit_seeds": audit.get("fresh_seeds"),
                },
            }
            attempt_receipt = next(
                (item for item in unit.get("attempt_receipts") or [] if int(item.get("attempt", 0)) == attempt),
                None,
            )
            local_receipt = (attempt_receipt or {}).get("local_receipt")
            if not isinstance(local_receipt, dict):
                record = unit.get("receipt_record") or {}
                candidate = (record.get("receipt") or {}).get("local_receipt")
                if isinstance(candidate, dict) and int(unit.get("attempt", 0)) == attempt:
                    local_receipt = candidate
            if not isinstance(local_receipt, dict):
                scientific = unit.get("scientific_receipt") or {}
                candidate = scientific.get("local_receipt")
                if isinstance(candidate, dict) and int(unit.get("attempt", 0)) == attempt:
                    local_receipt = candidate
            if isinstance(local_receipt, dict):
                receipts[intent_key] = {
                    "stage_digest": manifest.stage_digest,
                    "task": root.task,
                    "root_id": root.root_id,
                    "attempt": attempt,
                    "receipt": copy.deepcopy(local_receipt),
                    "receipt_sha256": _sha(local_receipt),
                }
    return {
        "intents": intents,
        "receipts": receipts,
        "closes": copy.deepcopy(state.get("batch_closes") or {}),
        "halts": [],
        "records": [],
    }


def validate_local_receipt(
    local_manifest: Any,
    local_receipt: Mapping[str, Any],
    snapshot: Mapping[str, Any],
    validator: Callable[[Any, Any, Any], Any],
) -> tuple[bool, str | None]:
    """Run Local's independent validator against the canonical snapshot."""
    try:
        validator(local_manifest, copy.deepcopy(dict(local_receipt)), snapshot)
    except Exception as exc:  # Local raises BatchStop/BatchConflict, both stop
        return False, f"{type(exc).__name__}: {exc}"
    return True, None


def close_batch(
    manifest: StageManifest,
    ledger: Any,
    number: int,
    *,
    local_validator: Callable[[Any, Any, Any], Any] | None = None,
    local_manifest: Any = None,
    reconciliation: Mapping[str, Any] | None = None,
) -> dict:
    """Seal one hash-linked batch receipt after a full reconciliation.

    A close is refused while any root in the batch has an unresolved job, an
    unverified charge or a missing receipt.  Refusals are the caller's STOP;
    the ledger is not advanced.
    """
    batch = batches(manifest)
    if not 1 <= number <= len(batch):
        raise InteropError(f"batch number must be in 1..{len(batch)}")
    if local_validator is None and any(root.local is not None for root in manifest.roots):
        raise InteropError("a Local-carried batch close requires Local's independent validator")
    root_ids = batch[number - 1]
    state = ledger.state()
    units_by_root: dict[str, dict] = {}
    for key, unit in (state.get("units") or {}).items():
        root_id = unit.get("root_id")
        if root_id not in root_ids:
            continue
        current = units_by_root.get(root_id)
        if current is None or int(unit.get("attempt", 0)) > int(current.get("attempt", 0)):
            units_by_root[root_id] = unit
    jobs: list[str] = []
    billing: list[str] = []
    artifacts: list[str] = []
    receipts: list[dict] = []
    snapshot = snapshot_for_local(manifest, state)
    for root_id in root_ids:
        unit = units_by_root.get(root_id)
        if unit is None or unit.get("state") not in ("verified", "failed", "stopped"):
            raise InteropError(f"batch {number} has an unresolved root {root_id!r}")
        if unit.get("state") == "failed" and not unit.get("scientific"):
            raise InteropError(f"batch {number} has an unresolved infrastructure root {root_id!r}")
        if unit.get("state") == "stopped":
            raise InteropError(f"batch {number} has a stopped root {root_id!r}")
        if unit.get("charge_ok") is False or (
            unit.get("charge_ok") is not True
            and (manifest.accounting or {}).get("require_independent_charge", True)
        ):
            billing.append(str(unit.get("remote_name") or root_id))
        # Collect every attempt's Local receipt: a retry's prior attempt is an
        # infrastructure_stop whose receipt Local's close policy also checks.
        attempts: dict[int, dict] = {}
        for attempt_receipt in unit.get("attempt_receipts") or []:
            local_receipt = attempt_receipt.get("local_receipt")
            if isinstance(local_receipt, dict):
                attempts[int(attempt_receipt.get("attempt", 0))] = local_receipt
        record = unit.get("receipt_record") or {}
        if record.get("ok"):
            local_receipt = (record.get("receipt") or {}).get("local_receipt")
            if isinstance(local_receipt, dict):
                attempts[int(unit.get("attempt", 0))] = local_receipt
        elif unit.get("scientific"):
            local_receipt = (unit.get("scientific_receipt") or {}).get("local_receipt")
            if isinstance(local_receipt, dict):
                attempts[int(unit.get("attempt", 0))] = local_receipt
        if manifest.root(root_id).local:
            if not attempts:
                raise InteropError(f"batch {number} root {root_id!r} has no Local receipt")
            sequence = sorted(attempts)
            if sequence != list(range(1, len(sequence) + 1)):
                raise InteropError(f"batch {number} root {root_id!r} has a missing or duplicate attempt")
            for attempt in sequence:
                local_receipt = attempts[attempt]
                if local_validator is not None:
                    ok, problem = validate_local_receipt(local_manifest, local_receipt, snapshot, local_validator)
                    if not ok:
                        raise InteropError(f"Local validator refused {root_id!r} attempt {attempt}: {problem}")
                # B3: an unresolved Local missingness line is a reconciliation
                # failure even when the process-level receipt looks complete.
                for row in local_receipt.get("missingness") or []:
                    code = row.get("code")
                    label = f"{root_id} attempt {attempt}: {code} ({row.get('detail')})"
                    if code == "unknown_billing":
                        billing.append(label)
                    elif code == "unresolved_job":
                        jobs.append(label)
                    elif code == "missing_run":
                        artifacts.append(label)
                if attempt != sequence[-1]:
                    if local_receipt.get("status") != "infrastructure_stop":
                        raise InteropError(
                            f"batch {number} root {root_id!r} has a non-infrastructure prior attempt {attempt}"
                        )
                    if any(row.get("code") != "resolved" for row in local_receipt.get("missingness", [])):
                        raise InteropError(
                            f"batch {number} root {root_id!r} has an unreconciled prior attempt {attempt}"
                        )
                receipts.append(local_receipt)
        elif unit.get("state") == "verified":
            if not record.get("ok"):
                raise InteropError(f"batch {number} root {root_id!r} has no verified receipt")
            receipts.append(record.get("receipt") or {})
        elif unit.get("state") == "failed" and unit.get("scientific"):
            receipts.append(unit.get("scientific_receipt") or {})
        else:
            raise InteropError(f"batch {number} root {root_id!r} has no terminal receipt")
    requested = dict(reconciliation or {})
    for key in ("jobs", "leases", "billing", "artifacts"):
        requested.setdefault(key, [])
    requested["jobs"] = list(requested["jobs"]) + jobs
    requested["billing"] = list(requested["billing"]) + billing
    requested["artifacts"] = list(requested["artifacts"]) + artifacts
    for key in ("jobs", "leases", "billing", "artifacts"):
        if requested[key]:
            raise InteropError(f"batch {number} close refuses unresolved {key}: {requested[key]}")
    prior = (state.get("batch_closes") or {}).get(str(number - 1))
    if local_manifest is not None and any(root.local is not None for root in manifest.roots):
        close = build_batch_close(local_manifest, snapshot, number, reconciliation=requested)
    else:
        close = {
            "schema": "r1.batch.batch-receipt/v1",
            "stage_digest": manifest.stage_digest,
            "batch": number,
            "root_ids": list(root_ids),
            "receipt_sha256": [_sha(receipt) for receipt in receipts],
            "previous_close_sha256": None if number == 1 else (prior or {}).get("close_sha256"),
            "reconciliation": requested,
        }
        close["close_sha256"] = _sha(close)
    ledger.record_batch_close(close)
    return close
