#!/usr/bin/env python3
"""Integrated synthetic end-to-end run for compute/20261213-12.

Non-evidence, CPU-only.  Exercises the joint acceptance matrix:

* two lanes and a short final batch;
* interruption and restart from a different monitor/checkout identity;
* a lost acknowledgement reconciled without a duplicate submission;
* a two-distinct-root infrastructure streak that freezes the line;
* an empty Paper C Q2 root with zero resources and a declared reason;
* hash-linked batch closes, with Local's validator reading the one Compute
  ledger (no second ledger).

Run from a clean checkout of the deliverable branch:

    PYTHONPATH=. python3 docs/r1/reports/batch_integration_20261213/e2e_integration.py \
        --out evidence/e2e-summary.json

It writes a JSON summary and exits non-zero on any failed expectation.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from r1.batch import interop, manifest as manifest_mod
from r1.batch.adapter import SyntheticAdapter
from r1.batch.ledger import Ledger
from r1.batch.monitor import Monitor
from r1.batch.util import iso, sha256_file
from r1.batch import policy as B


def local_data(*, n, size, paper="B", stage_type="b_t0_live_ablation", empty=False):
    roots = []
    for i in range(n):
        seed = 100 + i
        if empty:
            children = [{"arm": "reference", "cap": 1, "action": "reference", "repeat": 0, "seed": seed}]
        else:
            children = [
                {"arm": arm, "cap": 20, "action": "keep", "repeat": 0, "seed": seed}
                for arm in ("full", "static")
            ]
        roots.append(
            {
                "root_id": f"root-{i}",
                "task": f"task-{i // 2}",
                "seeds": [seed],
                "arms": ["reference"] if empty else ["full", "static"],
                "budgets": {
                    "worker_runs": 20,
                    "manager_calls": 80,
                    "device_seconds": 10.0,
                    "cpu_seconds": 10.0,
                    "tokens": 0,
                    "reserved_charge": 10.0,
                    "currency": "CNY",
                },
                "audit_policy": {"required": True, "paired": False, "fresh_seeds": 10, "empty_allowed": empty},
                "children": children,
            }
        )
    data = {
        "schema": B.MANIFEST_SCHEMA,
        "stage_id": "e2e-integration",
        "stage_digest": "0" * 64,
        "scope": {
            "paper": paper,
            "stage_type": stage_type,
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


def build(base: Path, data: dict, *, adapter=None, clock=None):
    base.mkdir(parents=True, exist_ok=True)
    local = B.parse_manifest(data)
    run_root = base / "run"
    run_root.mkdir(exist_ok=True)
    driver = run_root / "driver.py"
    driver.write_text("print('driver')\n")
    doc = interop.project_local_manifest(
        local.data,
        host={"kind": "synthetic", "run_root": str(run_root)},
        commands={root["root_id"]: ["python3", str(driver)] for root in local.roots},
        roots_meta={root["root_id"]: {"script_sha256": sha256_file(driver)} for root in local.roots},
        accounting={"require_independent_charge": True},
    )
    manifest = manifest_mod.validate(doc)
    ledger = Ledger(base / "ledger", stale_after_s=0)
    adapter = adapter or SyntheticAdapter(base / "sched")
    monitor = Monitor(
        manifest,
        adapter,
        ledger,
        owner="e2e",
        host="e2e",
        local_manifest=local,
        local_validator=B.validate_receipt,
        charge_probe=lambda unit, status: {**dict(status.charge or {}), "observed_utc": iso()},
        clock=clock,
    )
    return monitor, adapter, ledger, local


def driver_receipt(local_manifest, root_id, *, status="complete"):
    root = local_manifest.root(root_id)
    children = root["children"]
    order = [B.child_key(child) for child in children]
    if status == "empty":
        return {
            "status": "empty",
            "start_hash": "1" * 64,
            "restore_hash": "2" * 64,
            "run_ids": [],
            "job_ids": [],
            "seed_sets": [[child["seed"]] for child in children],
            "order": order,
            "aa": None,
            "checksums": {key: "4" * 64 for key in order},
            "resources": {"worker_runs": 0, "manager_calls": 0, "device_seconds": 0.0, "cpu_seconds": 0.0, "tokens": 0},
            "missingness": [{"code": "empty_root", "child": None, "detail": "no eligible point"}],
            "failure_cause": None,
        }
    return {
        "status": "complete",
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
        "missingness": [],
        "failure_cause": None,
    }


def driver_stop(local_manifest, root_id):
    root = local_manifest.root(root_id)
    return {
        "status": "infrastructure_stop",
        "start_hash": "1" * 64,
        "restore_hash": "2" * 64,
        "run_ids": [],
        "job_ids": [],
        "seed_sets": [],
        "order": [],
        "aa": None,
        "checksums": {},
        "resources": {"worker_runs": 0, "manager_calls": 0, "device_seconds": 0.0, "cpu_seconds": 0.0, "tokens": 0},
        "missingness": [
            {"code": "resolved", "child": B.child_key(child), "detail": "not started; reconciled"}
            for child in root["children"]
        ],
        "failure_cause": "infrastructure_node",
    }


def complete(adapter, ledger, local, *, status="complete"):
    state = ledger.state()
    for key, unit in state["units"].items():
        if unit["state"] in ("submitted", "running", "unknown"):
            name = unit.get("remote_name") or f"b{state['stage_digest'][:8]}-{key[:12]}-a{int(unit.get('attempt', 1)):02d}"
            adapter.advance(name, "done", 0, local_receipt=driver_receipt(local, unit["root_id"], status=status))


def scenario_two_lanes(base: Path):
    monitor, adapter, ledger, local = build(base, local_data(n=3, size=2))
    checks = {}
    first = monitor.run_once()
    checks["two_lanes_submitted"] = first.submitted == 2 and adapter.starts == 2
    # Interruption: a new monitor identity takes over the same ledger.
    fresh_ledger = Ledger(base / "ledger", stale_after_s=-1)
    fresh = Monitor(
        monitor.manifest,
        adapter,
        fresh_ledger,
        owner="e2e-restart",
        host="e2e",
        local_manifest=local,
        local_validator=B.validate_receipt,
        charge_probe=lambda unit, status: {**dict(status.charge or {}), "observed_utc": iso()},
    )
    fresh.run_once()
    checks["restart_does_not_resubmit"] = adapter.starts == 2
    complete(adapter, fresh_ledger, local)
    second = fresh.run_once()
    checks["first_batch_verified"] = second.verified == 2
    checks["batch_1_closed_before_refill"] = "1" in fresh_ledger.summary()["batch_closes"]
    # The final short batch (one root) is admitted only after the close.
    complete(adapter, fresh_ledger, local)
    third = fresh.run_once()
    checks["final_short_batch_verified"] = third.verified == 3
    closes = fresh_ledger.summary()["batch_closes"]
    checks["two_batch_closes"] = sorted(closes) == ["1", "2"]
    checks["hash_chain"] = closes["2"]["previous_close_sha256"] == closes["1"]["close_sha256"]
    checks["no_freeze"] = fresh_ledger.frozen() is None
    return checks, fresh_ledger.summary()


def scenario_lost_ack(base: Path):
    adapter = SyntheticAdapter(base / "sched", lose_ack=True)
    monitor, adapter, ledger, local = build(base, local_data(n=1, size=1), adapter=adapter)
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    checks = {"lost_ack_is_unknown": unit["state"] == "unknown"}
    monitor.run_once()
    checks["no_duplicate_submit"] = adapter.starts == 1
    complete(adapter, ledger, local)
    monitor.run_once()
    checks["lost_ack_reconciled"] = next(iter(ledger.state()["units"].values()))["state"] == "verified"
    return checks, ledger.summary()


def scenario_retry_streak(base: Path):
    monitor, adapter, ledger, local = build(base, local_data(n=2, size=2))
    monitor.run_once()
    for key, unit in ledger.state()["units"].items():
        adapter.advance(
            unit["remote_name"],
            "failed",
            1,
            infrastructure_reason="infrastructure_node",
            local_receipt=driver_stop(local, unit["root_id"]),
        )
    monitor.run_once()
    frozen = ledger.frozen() or {}
    checks = {
        "two_root_streak_freezes": "two consecutive distinct roots" in (frozen.get("reason") or ""),
        "no_retry_submitted": adapter.starts == 2,
    }
    return checks, ledger.summary()


def scenario_empty_q2(base: Path):
    data = local_data(n=1, size=1, paper="C", stage_type="c_q2_digits_e2", empty=True)
    monitor, adapter, ledger, local = build(base, data)
    monitor.run_once()
    complete(adapter, ledger, local, status="empty")
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    receipt = unit["receipt_record"]["receipt"]
    local_receipt = receipt["local_receipt"]
    checks = {
        "empty_verified": unit["state"] == "verified",
        "zero_resources": local_receipt["resources"]["worker_runs"] == 0
        and local_receipt["resources"]["device_seconds"] == 0.0,
        "zero_charge": local_receipt["charges"]["actual"] == 0.0,
        "declared_reason": [row["code"] for row in local_receipt["missingness"]] == ["empty_root"],
        "batch_closed": "1" in ledger.summary()["batch_closes"],
    }
    return checks, ledger.summary()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    parser.add_argument("--work", default=None)
    args = parser.parse_args(argv)
    base = Path(args.work) if args.work else Path(args.out).resolve().parent / "e2e-work"
    if base.exists():
        raise SystemExit(f"refusing to reuse existing work directory: {base}")
    base.mkdir(parents=True)
    summary = {}
    all_ok = True
    for name, fn in (
        ("two_lanes_short_final_batch_interruption", scenario_two_lanes),
        ("lost_ack", scenario_lost_ack),
        ("retry_streak", scenario_retry_streak),
        ("empty_q2", scenario_empty_q2),
    ):
        checks, state = fn(base / name)
        ok = all(checks.values())
        all_ok = all_ok and ok
        summary[name] = {
            "ok": ok,
            "checks": checks,
            "units": state["units"],
            "batch_closes": {number: close["close_sha256"] for number, close in state["batch_closes"].items()},
            "frozen": state["frozen"],
        }
    summary["ok"] = all_ok
    summary["python"] = sys.version.split()[0]
    summary["base"] = str(base)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"ok": all_ok, "out": str(args.out)}, sort_keys=True))
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
