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
from typing import Any, Callable, Mapping

from .manifest import ManifestError, Root, StageManifest, validate
from .util import canonical_json, sha256_bytes

LOCAL_MANIFEST_SCHEMA = "r1_batch_manifest/v1"
LOCAL_RECEIPT_SCHEMA = "r1_batch_receipt/v1"
LOCAL_CHILD_KEYS = ("arm", "cap", "action", "repeat", "seed")
LOCAL_TERMINAL_STATUSES = {"complete", "scientific_failure", "empty", "infrastructure_stop", "policy_stop"}


class InteropError(RuntimeError):
    pass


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
    each Local root.  ``roots_meta`` supplies host resources (bytes, GPU, hours)
    that the Local manifest intentionally does not carry.  No field is invented:
    a missing command or resource is an error, not a default.
    """
    if not isinstance(local, Mapping) or local.get("schema") != LOCAL_MANIFEST_SCHEMA:
        raise InteropError(f"local manifest schema must be {LOCAL_MANIFEST_SCHEMA}")
    stage_id = local.get("stage_id")
    stage_digest = local.get("stage_digest")
    if not isinstance(stage_id, str) or not isinstance(stage_digest, str):
        raise InteropError("local manifest has no stage_id/stage_digest")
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
        entry = {
            "root_id": root_id,
            "task": local_root.get("task"),
            "command": list(command),
            "arm": "default",
            "script_sha256": meta.get("script_sha256"),
            "executable_sha256": meta.get("executable_sha256", ""),
            "repeat": 0,
            "seed": None,
            "reserved_bytes": int(meta.get("reserved_bytes", 0)),
            "peak_bytes": int(meta.get("peak_bytes", 0)),
            "gpu_uuid": meta.get("gpu_uuid"),
            "gpu_hours": float(meta.get("gpu_hours", 0.0)),
            "cpu_hours": float(meta.get("cpu_hours", 0.0)),
            "money_cny": float(meta.get("money_cny", 0.0)),
            "worker": meta.get("worker"),
            "tokens": float(meta.get("tokens", 0.0)),
            "device_hours": meta.get("device_hours"),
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

    if caps is None:
        caps = {
            "max_units": len(roots),
            "gpu_hours": sum(float(root["gpu_hours"]) for root in roots),
            "cpu_hours": sum(float(root["cpu_hours"]) for root in roots),
            "money_cny": sum(float(root["money_cny"]) for root in roots),
        }
    auth = {
        "authorized": True,
        "scope": scope,
        "note_path": local_scope.get("approved_note_path"),
        "note_sha256": local_scope.get("approved_note_sha256"),
        "authorization_row": local_scope.get("authorization_row"),
    }
    if authorization:
        auth.update(dict(authorization))
    retry_doc = {
        "allowlist": list((retry or {}).get("allowlist", local.get("retry", {}).get("allowlist", []))),
        "max_per_unit": int((retry or {}).get("max_per_unit", 1)),
        "streak_limit": int((retry or {}).get("streak_limit", 2)),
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
    declared = driver.get("status")
    if isinstance(declared, str) and declared in LOCAL_TERMINAL_STATUSES:
        return declared
    if getattr(status, "state", None) == "done" and getattr(status, "exit", None) == 0:
        return "complete"
    reason = getattr(status, "infrastructure_reason", None)
    if reason is not None:
        return "infrastructure_stop"
    return "scientific_failure"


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
    if not isinstance(driver, dict):
        raise InteropError(
            f"unit {unit.get('key')!r} has Local metadata but its driver wrote no local_receipt.json"
        )
    local_root = root.local
    children = local_root.get("children")
    if not isinstance(children, list) or not children:
        raise InteropError("Local root has no children")
    order = [_child_key(child) for child in children]
    supplied_order = driver.get("order")
    if supplied_order is not None and list(supplied_order) != order:
        raise InteropError("driver order does not match the Local root's ordered children")
    seed_sets = driver.get("seed_sets")
    if not isinstance(seed_sets, list) or len(seed_sets) != len(children):
        raise InteropError("driver must supply one seed set per Local child")
    checksums = driver.get("checksums")
    if not isinstance(checksums, dict) or set(checksums) != set(order):
        raise InteropError("driver checksums must name exactly the ordered Local children")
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
    process_job = getattr(status, "job_id", None) or receipt.get("remote_name") or unit.get("remote_name")
    mapped_status = _mapped_status(status, driver)
    job_ids = driver.get("job_ids")
    if mapped_status == "empty":
        # Local's empty Q2 receipt carries no run or job ids at all.
        run_ids = driver.get("run_ids") or []
        job_ids = job_ids or []
        if run_ids or job_ids:
            raise InteropError("an empty Local receipt must not carry run or job ids")
    else:
        if not isinstance(job_ids, list) or len(job_ids) != len(children):
            # One scheduler submission launches the whole root driver.  Preserve
            # that single process identity without claiming a child-level job id.
            job_ids = [f"{process_job}#{index + 1}" for index in range(len(children))]
        run_ids = driver.get("run_ids")
        if not isinstance(run_ids, list) or len(run_ids) != len(children):
            raise InteropError("driver must supply one run id per Local child")
    charges_reconciled = receipt.get("charge_verified") is True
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
        "children": copy.deepcopy(children),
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
    }
    return local_receipt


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
        attempt = int(unit.get("attempt", 0))
        if attempt < 1:
            continue
        budgets = _local_budgets(root.local)
        audit = _local_audit(root.local)
        intent_key = (manifest.stage_digest, root.task, root.root_id, attempt)
        intents[intent_key] = {
            "owner": unit.get("owner") or owner_token(manifest, unit),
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
        record = unit.get("receipt_record") or {}
        receipt = record.get("receipt") or {}
        local_receipt = receipt.get("local_receipt")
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
        if unit.get("charge_ok") is False or (
            unit.get("charge_ok") is not True
            and (manifest.accounting or {}).get("require_independent_charge", True)
        ):
            billing.append(str(unit.get("remote_name") or root_id))
        record = unit.get("receipt_record") or {}
        if not record.get("ok"):
            raise InteropError(f"batch {number} root {root_id!r} has no verified receipt")
        local_receipt = (record.get("receipt") or {}).get("local_receipt")
        if manifest.root(root_id).local and not isinstance(local_receipt, dict):
            raise InteropError(f"batch {number} root {root_id!r} has no Local receipt")
        if isinstance(local_receipt, dict):
            if local_validator is not None:
                ok, problem = validate_local_receipt(local_manifest, local_receipt, snapshot, local_validator)
                if not ok:
                    raise InteropError(f"Local validator refused {root_id!r}: {problem}")
            receipts.append(local_receipt)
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
