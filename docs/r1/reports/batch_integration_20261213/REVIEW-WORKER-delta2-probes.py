"""Independent adversarial probes for the delta2 re-review of compute/20261213-12.

Synthetic, non-evidence.  A fresh reviewer wrote these against tip 9e913126c to
test the B6-B8 fixes independently of the author's tests and of the prior
reviewer's probes.  Run from a clean checkout at the tip (or set REVIEW_REPO).

Prints one JSON object.
"""
from __future__ import annotations

import copy
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = os.environ.get("REVIEW_REPO") or str(Path(__file__).resolve().parents[4])
sys.path.insert(0, ROOT)

from r1.batch import interop, manifest as manifest_mod  # noqa: E402
from r1.batch.adapter import SyntheticAdapter  # noqa: E402
from r1.batch.ledger import Ledger  # noqa: E402
from r1.batch.monitor import Monitor  # noqa: E402
from r1.batch.util import iso, sha256_file  # noqa: E402
from r1.c3 import batch as B  # noqa: E402

OUT: dict = {}
BASE = Path(tempfile.mkdtemp(prefix="review-12-delta2-"))


def local_data(*, n=1, size=1):
    roots = []
    for i in range(n):
        seed = 100 + i
        children = [
            {"arm": arm, "cap": 20, "action": "keep", "repeat": 0, "seed": seed}
            for arm in ("full", "static")
        ]
        roots.append(
            {
                "root_id": f"root-{i}",
                "task": f"task-{i}",
                "seeds": [seed],
                "arms": ["full", "static"],
                "budgets": {
                    "worker_runs": 20,
                    "manager_calls": 80,
                    "device_seconds": 10.0,
                    "cpu_seconds": 10.0,
                    "tokens": 0,
                    "reserved_charge": 10.0,
                    "currency": "CNY",
                },
                "audit_policy": {"required": True, "paired": False, "fresh_seeds": 10, "empty_allowed": False},
                "children": children,
            }
        )
    data = {
        "schema": B.MANIFEST_SCHEMA,
        "stage_id": "delta2-probe",
        "stage_digest": "0" * 64,
        "scope": {
            "paper": "B",
            "stage_type": "b_t0_live_ablation",
            "approved_note_path": "docs/r1/authorizations/synthetic.md",
            "approved_note_sha256": "a" * 64,
            "authorization_row": "R1-SYNTHETIC",
        },
        "roles": {"coordinator": "synthetic", "compute": "synthetic", "local": "synthetic"},
        "pins": {
            "paper_commit": "b" * 40,
            "harness_commit": "c" * 40,
            "environment_sha256": "d" * 64,
            "launcher_sha256": "e" * 64,
        },
        "roots": roots,
        "batch": {"size": size, "boundaries": ["task"], "concurrency": min(2, size)},
        "retry": {
            "permission": "one_infrastructure_retry",
            "allowlist": ["infrastructure_node", "infrastructure_lost_ack"],
            "max_attempts": 2,
            "distinct_root_streak": 2,
        },
        "stop_conditions": ["scope_mismatch", "unknown_billing", "two_root_infra_streak"],
        "terminal_statuses": sorted(B.TERMINAL_STATUSES),
        "accounting": {"formulas": {"worker_runs": "sum(worker_runs)"}, "caps": {"worker_runs": 1000}},
    }
    data["stage_digest"] = B.manifest_digest(data)
    return data


def project(base: Path, local, *, accounting=None, caps=None):
    base.mkdir(parents=True, exist_ok=True)
    run_root = base / "run"
    run_root.mkdir(exist_ok=True)
    driver = run_root / "driver.py"
    driver.write_text("print('driver')\n")
    doc = interop.project_local_manifest(
        local.data,
        host={"kind": "synthetic", "run_root": str(run_root)},
        commands={root["root_id"]: ["python3", str(driver)] for root in local.roots},
        roots_meta={root["root_id"]: {"script_sha256": sha256_file(driver)} for root in local.roots},
        caps=caps,
        accounting=accounting,
    )
    return manifest_mod.validate(doc), run_root


def build(base: Path, local, *, accounting=None, adapter=None, charge_probe=None, caps=None):
    manifest, run_root = project(base, local, accounting=accounting, caps=caps)
    ledger = Ledger(base / "ledger", stale_after_s=0)
    adapter = adapter or SyntheticAdapter(base / "sched")
    monitor = Monitor(
        manifest,
        adapter,
        ledger,
        owner="probe",
        host="probe",
        local_manifest=local,
        local_validator=B.validate_receipt,
        charge_probe=charge_probe,
    )
    return monitor, adapter, ledger, run_root


def driver_receipt(local_manifest, root_id, *, status="complete", missingness=None):
    root = local_manifest.root(root_id)
    children = root["children"]
    order = [B.child_key(child) for child in children]
    return {
        "status": status,
        "start_hash": "1" * 64,
        "restore_hash": "2" * 64,
        "run_ids": [f"{root_id}-run-{i}" for i in range(len(children))],
        "job_ids": [f"{root_id}-job-{i}" for i in range(len(children))],
        "seed_sets": [[child["seed"], *range(1000, 1010)] for child in children],
        "order": order,
        "aa": None,
        "checksums": {key: "4" * 64 for key in order},
        "resources": {
            "worker_runs": len(children),
            "manager_calls": len(children),
            "device_seconds": 1.0,
            "cpu_seconds": 1.0,
            "tokens": 0,
        },
        "missingness": list(missingness) if missingness is not None else [],
        "failure_cause": None,
    }


def unit_of(ledger):
    return next(iter(ledger.state()["units"].values()))


# ------------------------------------------------------------------ X1
def x1_attempt_sample_scoping():
    """B6 attempt scoping: attempt 1's partial sample must not leak into 2."""
    local = B.parse_manifest(local_data())

    def probe(unit, status):
        if int(unit.get("attempt", 1)) == 1 and status.state in ("pending", "running"):
            return {"gpu_hours": 0.0, "cpu_hours": 0.001, "money_cny": 0.0, "observed_utc": iso()}
        return None

    monitor, adapter, ledger, _ = build(
        BASE / "x1", local, accounting={"require_independent_charge": False}, charge_probe=probe,
        caps={"max_units": 1, "gpu_hours": 1.0, "cpu_hours": 1.0, "money_cny": 10.0},
    )
    monitor.run_once()  # submit -> immediate attempt-1 sample 0.001
    key = next(iter(ledger.state()["units"]))
    sample1 = copy.deepcopy(unit_of(ledger).get("charge_sample"))
    # attempt 1 dies as an infrastructure node failure; terminal charge is at
    # or above its live sample so B7 retries.
    adapter.advance(
        unit_of(ledger)["remote_name"], "failed", 1,
        charge={"gpu_hours": 0.0, "cpu_hours": 0.002, "money_cny": 0.0},
        infrastructure_reason="infrastructure_node",
    )
    monitor.run_once()
    unit = unit_of(ledger)
    after_retry = {
        "attempt": unit.get("attempt"),
        "charge_sample": unit.get("charge_sample"),
        "frozen": (ledger.frozen() or {}).get("reason"),
    }
    # attempt 2 finishes below attempt 1's sample and has no sample of its own.
    adapter.advance(
        monitor.remote_name(key, 2), "done", 0,
        charge={"gpu_hours": 0.0, "cpu_hours": 0.0005, "money_cny": 0.0},
        local_receipt=driver_receipt(
            local, "root-0",
            missingness=[{"code": "unknown_billing", "child": None, "detail": "no independent report"}],
        ),
    )
    monitor.run_once()
    unit = unit_of(ledger)
    OUT["X1_attempt_sample_not_inherited"] = {
        "attempt1_sample": sample1,
        "after_retry": after_retry,
        "final_state": unit.get("state"),
        "final_charge_ok": unit.get("charge_ok"),
        "frozen": (ledger.frozen() or {}).get("reason"),
        "lower_bound_freeze_seen": "below the host-observed lower bound"
        in ((ledger.frozen() or {}).get("reason") or ""),
    }


# ------------------------------------------------------------------ X2
def x2_lost_ack_with_required_charge():
    """B8 with the default require_independent_charge: retry still closes."""
    local = B.parse_manifest(local_data())

    def probe(unit, status):
        if status.state in ("done", "failed"):
            charge = dict(status.charge or {})
            charge["observed_utc"] = iso()
            return charge
        return None

    adapter = SyntheticAdapter(BASE / "x2" / "sched", lose_ack=True)
    monitor, adapter, ledger, _ = build(
        BASE / "x2", local, accounting={"require_independent_charge": True},
        adapter=adapter, charge_probe=probe,
    )
    monitor.run_once()
    key = next(iter(ledger.state()["units"]))
    adapter._path(monitor.remote_name(key, 1)).unlink()
    adapter.lose_ack = False
    monitor.run_once()
    monitor.run_once()
    unit = unit_of(ledger)
    absent = next(r for r in unit.get("attempt_receipts") or [] if r.get("attempt") == 1)
    snapshot = interop.snapshot_for_local(monitor.manifest, ledger.state())
    root = monitor.manifest.root("root-0")
    intent = snapshot["intents"].get((monitor.manifest.stage_digest, root.task, "root-0", 1))
    validated, problem = interop.validate_local_receipt(
        local, absent["local_receipt"], snapshot, B.validate_receipt
    )
    owner_ok = intent is not None and intent["owner"] == absent["local_receipt"]["owner"]
    receipt1 = absent["local_receipt"]
    adapter.advance(monitor.remote_name(key, 2), "done", 0,
                    local_receipt=driver_receipt(local, "root-0"))
    monitor.run_once()
    unit = unit_of(ledger)
    summary = ledger.summary()
    close = (summary.get("batch_closes") or {}).get("1")
    final_local = ((unit.get("receipt_record") or {}).get("receipt") or {}).get("local_receipt")
    hashes = list((close or {}).get("receipt_sha256") or [])
    OUT["X2_lost_ack_required_charge"] = {
        "attempt": unit.get("attempt"),
        "state": unit.get("state"),
        "charge_ok": unit.get("charge_ok"),
        "attempt1_receipt_status": receipt1.get("status"),
        "attempt1_positive_absence": absent.get("positive_absence"),
        "attempt1_charges_reconciled": receipt1.get("charges_reconciled"),
        "attempt1_owner": receipt1.get("owner"),
        "intent_owner": (intent or {}).get("owner"),
        "owner_matches_intent": owner_ok,
        "local_validator_ok": validated,
        "local_validator_problem": problem,
        "frozen": (ledger.frozen() or {}).get("reason"),
        "batch_closes": sorted(summary.get("batch_closes") or {}),
        "receipt_hashes": len(hashes),
        "hash0_matches_attempt1": bool(hashes) and hashes[0] == interop._sha(receipt1),
        "hash1_matches_final": len(hashes) > 1 and final_local is not None
        and hashes[1] == interop._sha(final_local),
    }


# ------------------------------------------------------------------ X3
def x3_infra_unreconciled_charge_freezes():
    """B7 guard: an infrastructure stop with no reconciled charge must halt."""
    local = B.parse_manifest(local_data())
    monitor, adapter, ledger, _ = build(
        BASE / "x3", local, accounting={"require_independent_charge": True},
        charge_probe=lambda unit, status: None,
    )
    monitor.run_once()
    unit = unit_of(ledger)
    starts_before = adapter.starts
    adapter.advance(unit["remote_name"], "failed", 1, infrastructure_reason="infrastructure_node")
    monitor.run_once()
    unit = unit_of(ledger)
    OUT["X3_infra_unreconciled_freezes"] = {
        "attempt": unit.get("attempt"),
        "state": unit.get("state"),
        "starts_before": starts_before,
        "starts_after": adapter.starts,
        "no_retry_submitted": adapter.starts == starts_before,
        "attempt_receipts": [r.get("attempt") for r in unit.get("attempt_receipts") or []],
        "frozen": (ledger.frozen() or {}).get("reason"),
    }


# ------------------------------------------------------------------ X4
def x4_short_unit_consistent_terminal():
    """B6: a unit that finishes before any running poll, terminal >= sample."""
    local = B.parse_manifest(local_data())

    def probe(unit, status):
        if status.state in ("pending", "running"):
            return {"gpu_hours": 0.0, "cpu_hours": 0.001, "money_cny": 0.0, "observed_utc": iso()}
        return None

    monitor, adapter, ledger, _ = build(
        BASE / "x4", local, accounting={"require_independent_charge": True}, charge_probe=probe
    )
    monitor.run_once()  # submit only; no running poll is ever observed
    key = next(iter(ledger.state()["units"]))
    sample = copy.deepcopy(unit_of(ledger).get("charge_sample"))
    adapter.advance(
        monitor.remote_name(key, 1), "done", 0,
        charge={"gpu_hours": 0.0, "cpu_hours": 0.0015, "money_cny": 0.0},
        local_receipt=driver_receipt(local, "root-0"),
    )
    monitor.run_once()
    unit = unit_of(ledger)
    OUT["X4_short_unit_consistent"] = {
        "post_submit_sample": sample,
        "state": unit.get("state"),
        "charge_ok": unit.get("charge_ok"),
        "charge": unit.get("charge"),
        "frozen": (ledger.frozen() or {}).get("reason"),
    }


# ------------------------------------------------------------------ X5
def x5_short_unit_no_observation_freezes():
    """B6 residual by design: no host observation at all -> freeze, not invent."""
    local = B.parse_manifest(local_data())
    monitor, adapter, ledger, _ = build(
        BASE / "x5", local, accounting={"require_independent_charge": True},
        charge_probe=lambda unit, status: None,
    )
    monitor.run_once()
    key = next(iter(ledger.state()["units"]))
    adapter.advance(monitor.remote_name(key, 1), "done", 0,
                    local_receipt=driver_receipt(
                        local, "root-0",
                        missingness=[{"code": "unknown_billing", "child": None, "detail": "no live observation"}],
                    ))
    monitor.run_once()
    unit = unit_of(ledger)
    OUT["X5_short_unit_no_observation"] = {
        "state": unit.get("state"),
        "charge_ok": unit.get("charge_ok"),
        "frozen": (ledger.frozen() or {}).get("reason"),
    }


# ------------------------------------------------------------------ X6
def x6_infra_retry_receipt_and_close():
    """B7: synthesized infra receipt validates, is attempt/owner-scoped, and
    close hashes both attempts in order."""
    local = B.parse_manifest(local_data())

    def probe(unit, status):
        charge = dict(status.charge or {})
        charge["observed_utc"] = iso()
        return charge

    monitor, adapter, ledger, _ = build(
        BASE / "x6", local, accounting={"require_independent_charge": True}, charge_probe=probe
    )
    monitor.run_once()
    key = next(iter(ledger.state()["units"]))
    adapter.advance(unit_of(ledger)["remote_name"], "failed", 1,
                    infrastructure_reason="infrastructure_node")
    monitor.run_once()
    unit = unit_of(ledger)
    absent = next(r for r in unit.get("attempt_receipts") or [] if r.get("attempt") == 1)
    receipt1 = absent["local_receipt"]
    snapshot = interop.snapshot_for_local(monitor.manifest, ledger.state())
    root = monitor.manifest.root("root-0")
    intent1 = snapshot["intents"].get((monitor.manifest.stage_digest, root.task, "root-0", 1))
    intent2 = snapshot["intents"].get((monitor.manifest.stage_digest, root.task, "root-0", 2))
    validated, problem = interop.validate_local_receipt(
        local, receipt1, snapshot, B.validate_receipt
    )
    adapter.advance(monitor.remote_name(key, 2), "done", 0,
                    local_receipt=driver_receipt(local, "root-0"))
    monitor.run_once()
    unit = unit_of(ledger)
    final_local = ((unit.get("receipt_record") or {}).get("receipt") or {}).get("local_receipt")
    close = (ledger.summary().get("batch_closes") or {}).get("1") or {}
    hashes = list(close.get("receipt_sha256") or [])
    OUT["X6_infra_retry_receipt_and_close"] = {
        "attempt1_status": receipt1.get("status"),
        "attempt1_failure_cause": receipt1.get("failure_cause"),
        "attempt1_attempt_field": receipt1.get("attempt"),
        "attempt1_owner": receipt1.get("owner"),
        "intent1_owner": (intent1 or {}).get("owner"),
        "owner1_matches": intent1 is not None and intent1["owner"] == receipt1.get("owner"),
        "intent2_owner_differs": intent2 is not None and intent2["owner"] != receipt1.get("owner"),
        "all_missingness_resolved": all(
            row.get("code") == "resolved" for row in receipt1.get("missingness") or []
        ),
        "local_validator_ok": validated,
        "local_validator_problem": problem,
        "final_state": unit.get("state"),
        "frozen": (ledger.frozen() or {}).get("reason"),
        "batch_closes": sorted(ledger.summary().get("batch_closes") or {}),
        "receipt_hashes": hashes,
        "hash_count": len(hashes),
        "hash0_matches_attempt1": bool(hashes) and hashes[0] == interop._sha(receipt1),
        "hash1_matches_final": len(hashes) > 1 and final_local is not None
        and hashes[1] == interop._sha(final_local),
    }


# ------------------------------------------------------------------ X7
def x7_present_invalid_sidecar_is_synthesized():
    """N14: a present-but-unprojectable driver sidecar is replaced by the
    no-child synthesized stop (B7 synthesis does not require absence)."""
    local = B.parse_manifest(local_data())

    def probe(unit, status):
        charge = dict(status.charge or {})
        charge["observed_utc"] = iso()
        return charge

    monitor, adapter, ledger, _ = build(
        BASE / "x7", local, accounting={"require_independent_charge": True}, charge_probe=probe
    )
    monitor.run_once()
    key = next(iter(ledger.state()["units"]))
    root = local.root("root-0")
    sidecar = driver_receipt(local, "root-0")
    sidecar["status"] = "infrastructure_stop"
    sidecar["failure_cause"] = "infrastructure_node"
    sidecar["job_ids"] = []  # deliberate projection failure: one per child due
    sidecar["missingness"] = [
        {"code": "resolved", "child": B.child_key(child), "detail": "driver says started, resolved"}
        for child in root["children"]
    ]
    adapter.advance(unit_of(ledger)["remote_name"], "failed", 1,
                    local_receipt=sidecar, infrastructure_reason="infrastructure_node")
    monitor.run_once()
    unit = unit_of(ledger)
    receipt = next(r for r in unit.get("attempt_receipts") or [] if r.get("attempt") == 1)["local_receipt"]
    OUT["X7_present_invalid_sidecar_synthesized"] = {
        "attempt": unit.get("attempt"),
        "state": unit.get("state"),
        "starts": adapter.starts,
        "sidecar_had_children": len(root["children"]),
        "synthesized_children": receipt.get("children"),
        "synthesized_missingness": [row.get("code") for row in receipt.get("missingness") or []],
        "synthesized_detail": (receipt.get("missingness") or [{}])[0].get("detail"),
        "frozen": (ledger.frozen() or {}).get("reason"),
    }


def main():
    x1_attempt_sample_scoping()
    x2_lost_ack_with_required_charge()
    x3_infra_unreconciled_charge_freezes()
    x4_short_unit_consistent_terminal()
    x5_short_unit_no_observation_freezes()
    x6_infra_retry_receipt_and_close()
    x7_present_invalid_sidecar_is_synthesized()
    print(json.dumps(OUT, indent=2, sort_keys=True, default=str))


if __name__ == "__main__":
    main()
