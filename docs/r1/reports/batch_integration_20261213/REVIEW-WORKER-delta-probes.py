"""Delta probes for the compute/20261213-12 re-review.

Synthetic, non-evidence.  Run from a checkout at 0666adb (or set REVIEW_REPO).
Prints one JSON object; the review quotes the relevant entries.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

ROOT = os.environ.get("REVIEW_REPO") or str(Path(__file__).resolve().parents[4])
sys.path.insert(0, ROOT)

from r1.batch import interop, manifest as manifest_mod  # noqa: E402
from r1.batch.adapter import SyntheticAdapter  # noqa: E402
from r1.batch.ledger import Ledger, unit_key  # noqa: E402
from r1.batch.monitor import Monitor  # noqa: E402
from r1.batch.util import iso, sha256_file  # noqa: E402
from r1.c3 import batch as B  # noqa: E402

OUT: dict = {}
BASE = Path(tempfile.mkdtemp(prefix="review-12-delta-"))


def local_data(*, n=1, size=1, paper="B", stage_type="b_t0_live_ablation", empty=False):
    roots = []
    for i in range(n):
        seed = 100 + i
        children = [{"arm": arm, "cap": 20, "action": "keep", "repeat": 0, "seed": seed} for arm in ("full", "static")]
        if empty:
            children = [{"arm": "reference", "cap": 1, "action": "reference", "repeat": 0, "seed": seed}]
        roots.append(
            {
                "root_id": f"root-{i}",
                "task": f"task-{i}",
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
        "stage_id": "delta-probe",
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


def project(base: Path, local, *, caps=None, accounting=None, stop=None):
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
        stop=stop,
    )
    return manifest_mod.validate(doc), run_root


def build(base: Path, local, *, caps=None, accounting=None, adapter=None, validator=True, charge_probe=None, clock=None):
    manifest, run_root = project(base, local, caps=caps, accounting=accounting)
    ledger = Ledger(base / "ledger", stale_after_s=0)
    adapter = adapter or SyntheticAdapter(base / "sched")
    kwargs = {}
    if validator:
        kwargs["local_manifest"] = local
        kwargs["local_validator"] = B.validate_receipt
    if charge_probe is not None:
        kwargs["charge_probe"] = charge_probe
    if clock is not None:
        kwargs["clock"] = clock
    monitor = Monitor(manifest, adapter, ledger, owner="probe", host="probe", **kwargs)
    return monitor, adapter, ledger, local, run_root


def driver_receipt(local_manifest, root_id, *, status="complete", seed_sets=None, missingness=None, job_ids=True):
    root = local_manifest.root(root_id)
    children = root["children"]
    order = [B.child_key(child) for child in children]
    return {
        "status": status,
        "start_hash": "1" * 64,
        "restore_hash": "2" * 64,
        "run_ids": [f"{root_id}-run-{i}" for i in range(len(children))],
        "job_ids": [f"{root_id}-job-{i}" for i in range(len(children))] if job_ids else [],
        "seed_sets": seed_sets or [[child["seed"], *range(1000, 1010)] for child in children],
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
        "missingness": missingness if missingness is not None else [],
        "failure_cause": None,
    }


def driver_stop(local_manifest, root_id, *, status="infrastructure_stop", failure_cause="infrastructure_node"):
    root = local_manifest.root(root_id)
    return {
        "status": status,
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
        "failure_cause": failure_cause,
    }


def exact_probe(unit, status):
    return {**dict(status.charge or {}), "observed_utc": iso()}


# ------------------------------------------------------------------ D1
def d1_validator_gate():
    local = B.parse_manifest(local_data())
    manifest, _ = project(BASE / "d1", local, accounting={"require_independent_charge": False})
    ledger = Ledger(BASE / "d1" / "ledger", stale_after_s=0)
    adapter = SyntheticAdapter(BASE / "d1" / "sched")
    monitor = Monitor(manifest, adapter, ledger, owner="probe", host="probe")
    result = monitor.run_once()
    OUT["D1a_no_validator"] = {
        "frozen": result.frozen,
        "starts": adapter.starts,
        "units": len(ledger.state()["units"]),
    }
    try:
        interop.close_batch(manifest, ledger, 1)
    except interop.InteropError as exc:
        OUT["D1b_close_no_validator"] = {"refused": str(exc)}
    else:
        OUT["D1b_close_no_validator"] = {"refused": False}
    # CLI without --local-manifest must refuse before doing anything.
    manifest_path = BASE / "d1" / "manifest.json"
    manifest_path.write_text(json.dumps(interop.project_local_manifest(
        local.data,
        host={"kind": "synthetic", "run_root": str(BASE / "d1" / "run")},
        commands={"root-0": ["python3", str(BASE / "d1" / "run" / "driver.py")]},
        roots_meta={"root-0": {"script_sha256": sha256_file(BASE / "d1" / "run" / "driver.py")}},
        accounting={"require_independent_charge": False},
    )))
    cli = subprocess.run(
        [sys.executable, "-m", "r1.batch.monitor", "--manifest", str(manifest_path),
         "--ledger", str(BASE / "d1" / "cli-ledger"), "--once"],
        text=True, capture_output=True, cwd=ROOT, env={**os.environ, "PYTHONPATH": ROOT},
    )
    OUT["D1c_cli"] = {"rc": cli.returncode, "stderr_tail": cli.stderr.strip().splitlines()[-1] if cli.stderr.strip() else ""}


# ------------------------------------------------------------------ D2
def d2_scientific_and_retry():
    local = B.parse_manifest(local_data())
    monitor, adapter, ledger, _, _ = build(
        BASE / "d2", local, accounting={"require_independent_charge": False}, charge_probe=exact_probe
    )
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    receipt = driver_receipt(local, "root-0", status="scientific_failure")
    adapter.advance(unit["remote_name"], "failed", 1, local_receipt=receipt)
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    close = interop.close_batch(monitor.manifest, ledger, 1, local_validator=B.validate_receipt, local_manifest=local)
    OUT["D2a_scientific"] = {
        "state": unit["state"],
        "scientific": unit.get("scientific"),
        "frozen": (ledger.frozen() or {}).get("reason"),
        "close_hashes": len(close["receipt_sha256"]),
        "batch_closes": sorted(ledger.summary().get("batch_closes", {})),
    }
    # A failed attempt with an invalid Local receipt must freeze, not verify.
    monitor2, adapter2, ledger2, _, _ = build(
        BASE / "d2b", local, accounting={"require_independent_charge": False}, charge_probe=exact_probe
    )
    monitor2.run_once()
    unit2 = next(iter(ledger2.state()["units"].values()))
    adapter2.advance(
        unit2["remote_name"], "failed", 1,
        local_receipt=driver_receipt(local, "root-0", status="scientific_failure",
                                     seed_sets=[[999, *range(1000, 1010)], [999, *range(1000, 1010)]]),
    )
    monitor2.run_once()
    OUT["D2b_bad_failed_receipt"] = {"frozen": (ledger2.frozen() or {}).get("reason")}


# ------------------------------------------------------------------ D3
def d3_close_missingness():
    local = B.parse_manifest(local_data())
    monitor, adapter, ledger, _, _ = build(
        BASE / "d3", local, accounting={"require_independent_charge": True}, charge_probe=exact_probe
    )
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    adapter.advance(
        unit["remote_name"], "done", 0,
        local_receipt=driver_receipt(local, "root-0", missingness=[{"code": "unknown_billing", "child": None, "detail": "unresolved"}]),
    )
    result = monitor.run_once()
    OUT["D3_unknown_billing"] = {
        "state": next(iter(ledger.state()["units"].values()))["state"],
        "frozen": result.frozen,
        "batch_closes": sorted(ledger.summary().get("batch_closes", {})),
    }


# ------------------------------------------------------------------ D4
def d4_charge_sample():
    local = B.parse_manifest(local_data())

    # (a) Control: the probe returns the same charge while running, None at done.
    monitor, adapter, ledger, _, _ = build(
        BASE / "d4a", local, accounting={"require_independent_charge": True}, charge_probe=exact_probe
    )
    monitor.run_once()
    monitor.run_once()  # running sample
    unit = next(iter(ledger.state()["units"].values()))
    adapter.advance(unit["remote_name"], "done", 0, local_receipt=driver_receipt(local, "root-0"))
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    OUT["D4a_control"] = {
        "state": unit["state"], "charge_ok": unit.get("charge_ok"),
        "charge_sample": unit.get("charge_sample"), "frozen": (ledger.frozen() or {}).get("reason"),
    }

    # (b) A live sample is a partial counter; the final wrapper charge is larger.
    def partial_probe(unit, status):
        if status.state in ("pending", "running"):
            return {"gpu_hours": 0.0, "cpu_hours": 0.001, "money_cny": 0.0, "observed_utc": iso()}
        return None

    monitor2, adapter2, ledger2, _, _ = build(
        BASE / "d4b", local, accounting={"require_independent_charge": True}, charge_probe=partial_probe
    )
    monitor2.run_once()
    monitor2.run_once()  # sample 0.001
    unit2 = next(iter(ledger2.state()["units"].values()))
    adapter2.advance(
        unit2["remote_name"], "done", 0,
        charge={"gpu_hours": 0.0, "cpu_hours": 0.002, "money_cny": 0.0},
        local_receipt=driver_receipt(local, "root-0"),
    )
    monitor2.run_once()
    unit2 = next(iter(ledger2.state()["units"].values()))
    OUT["D4b_partial_sample"] = {
        "state": unit2["state"], "charge_sample": unit2.get("charge_sample"),
        "final_charge": unit2.get("charge"), "charge_ok": unit2.get("charge_ok"),
        "frozen": (ledger2.frozen() or {}).get("reason"),
    }

    # (c) A unit that finishes before the first running poll has no sample.
    monitor3, adapter3, ledger3, _, _ = build(
        BASE / "d4c", local, accounting={"require_independent_charge": True}, charge_probe=partial_probe
    )
    monitor3.run_once()
    unit3 = next(iter(ledger3.state()["units"].values()))
    adapter3.advance(unit3["remote_name"], "done", 0, local_receipt=driver_receipt(local, "root-0"))
    monitor3.run_once()
    unit3 = next(iter(ledger3.state()["units"].values()))
    OUT["D4c_short_unit"] = {
        "state": unit3["state"], "charge_sample": unit3.get("charge_sample"),
        "frozen": (ledger3.frozen() or {}).get("reason"),
    }


# ------------------------------------------------------------------ D5
def d5_per_arm():
    local = B.parse_manifest(local_data(n=3, size=3))
    caps = {"max_units": 3, "gpu_hours": 0.0, "cpu_hours": 0.0, "money_cny": 0.0, "per_arm": {"full": 1, "static": 1}}
    monitor, adapter, ledger, _, _ = build(
        BASE / "d5", local, caps=caps, accounting={"require_independent_charge": False}, charge_probe=exact_probe
    )
    monitor.run_once()
    OUT["D5_per_arm"] = {
        "projected_root_arms": sorted({root.arms for root in monitor.manifest.roots}),
        "submitted": adapter.starts,
        "units": len(ledger.state()["units"]),
    }


# ------------------------------------------------------------------ D6
def d6_liveness():
    local = B.parse_manifest(local_data())
    manifest, _ = project(
        BASE / "d6", local, accounting={"require_independent_charge": False},
        stop={"max_consecutive_failures": 2, "liveness_timeout_seconds": 60},
    )
    ledger = Ledger(BASE / "d6" / "ledger", stale_after_s=0)
    adapter = SyntheticAdapter(BASE / "d6" / "sched")
    from r1.batch.util import parse_iso
    monitor = Monitor(
        manifest, adapter, ledger, owner="probe", host="probe",
        local_manifest=local, local_validator=B.validate_receipt,
        charge_probe=exact_probe, clock=lambda: parse_iso("2099-01-01T00:00:00+00:00"),
    )
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    record = json.loads(adapter._path(unit["remote_name"]).read_text())
    record["state"] = "running"
    record["started_utc"] = "2000-01-01T00:00:00"
    adapter._path(unit["remote_name"]).write_text(json.dumps(record))
    monitor.run_once()
    OUT["D6_naive_liveness"] = {"frozen": (ledger.frozen() or {}).get("reason")}


# ------------------------------------------------------------------ D7
def d7_unlinked_close():
    base = BASE / "d7"
    ledger = Ledger(base / "ledger", stale_after_s=0)
    ledger.acquire("probe", "probe")
    try:
        ledger.record_batch_close({
            "schema": "r1.batch.batch-receipt/v1", "stage_digest": "a" * 64, "batch": 2,
            "root_ids": ["r"], "receipt_sha256": [], "previous_close_sha256": None,
            "reconciliation": {"jobs": [], "leases": [], "billing": [], "artifacts": []},
            "close_sha256": "b" * 64,
        })
    except Exception as exc:  # noqa: BLE001
        OUT["D7_unlinked_close"] = {"refused": f"{type(exc).__name__}: {exc}"}
    else:
        OUT["D7_unlinked_close"] = {"refused": False}
    finally:
        ledger.release()


# ------------------------------------------------------------------ D8
def d8_infra_without_sidecar():
    local = B.parse_manifest(local_data())
    monitor, adapter, ledger, _, _ = build(
        BASE / "d8", local, accounting={"require_independent_charge": False}, charge_probe=exact_probe
    )
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    # A node failure: the process dies without a driver-written local_receipt.
    adapter.advance(unit["remote_name"], "failed", 1, infrastructure_reason="infrastructure_node")
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    OUT["D8_infra_no_sidecar"] = {
        "state": unit["state"], "attempt": unit.get("attempt"),
        "frozen": (ledger.frozen() or {}).get("reason"),
    }


# ------------------------------------------------------------------ D9
def d9_missing_job_ids():
    local = B.parse_manifest(local_data())
    monitor, adapter, ledger, _, _ = build(
        BASE / "d9", local, accounting={"require_independent_charge": False}, charge_probe=exact_probe
    )
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    adapter.advance(unit["remote_name"], "done", 0,
                    local_receipt=driver_receipt(local, "root-0", job_ids=False))
    monitor.run_once()
    OUT["D9_missing_job_ids"] = {"frozen": (ledger.frozen() or {}).get("reason")}


# ------------------------------------------------------------------ D10
def d10_failed_labelled_complete():
    local = B.parse_manifest(local_data())
    monitor, adapter, ledger, _, _ = build(
        BASE / "d10", local, accounting={"require_independent_charge": False}, charge_probe=exact_probe
    )
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    adapter.advance(
        unit["remote_name"], "failed", 1,
        local_receipt=driver_receipt(local, "root-0", status="complete"),
    )
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    try:
        close = interop.close_batch(monitor.manifest, ledger, 1, local_validator=B.validate_receipt, local_manifest=local)
    except Exception as exc:  # noqa: BLE001
        OUT["D10_failed_complete"] = {
            "unit_state": unit["state"], "scientific": unit.get("scientific"),
            "local_status": (unit.get("scientific_receipt") or {}).get("local_receipt", {}).get("status"),
            "close": f"{type(exc).__name__}: {exc}",
        }
    else:
        OUT["D10_failed_complete"] = {
            "unit_state": unit["state"], "scientific": unit.get("scientific"),
            "local_status": (unit.get("scientific_receipt") or {}).get("local_receipt", {}).get("status"),
            "close_hashes": len(close["receipt_sha256"]),
            "frozen": (ledger.frozen() or {}).get("reason"),
        }


# ------------------------------------------------------------------ D11
def d11_lost_ack_retry_close():
    local = B.parse_manifest(local_data())
    adapter = SyntheticAdapter(BASE / "d11" / "sched", lose_ack=True)
    monitor, adapter, ledger, _, _ = build(
        BASE / "d11", local, accounting={"require_independent_charge": False},
        adapter=adapter, charge_probe=exact_probe,
    )
    monitor.run_once()  # submit, acknowledgement lost -> unknown
    key = next(iter(ledger.state()["units"]))
    unit = ledger.state()["units"][key]
    name1 = monitor.remote_name(key, 1)
    (adapter._path(name1)).unlink()  # the lost job is positively absent
    adapter.lose_ack = False
    monitor.run_once()  # absence check 1
    monitor.run_once()  # absence check 2 -> lost-ack retry
    unit = next(iter(ledger.state()["units"].values()))
    retried = {"state": unit["state"], "attempt": unit.get("attempt"),
               "starts": adapter.starts}
    if unit["state"] in ("submitted", "running"):
        adapter.advance(monitor.remote_name(key, 2), "done", 0,
                        local_receipt=driver_receipt(local, "root-0"))
        monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    OUT["D11_lost_ack_retry"] = {
        "retried": retried,
        "state": unit["state"],
        "attempt": unit.get("attempt"),
        "attempt_receipts": [r.get("attempt") for r in unit.get("attempt_receipts") or []],
        "frozen": (ledger.frozen() or {}).get("reason"),
        "batch_closes": sorted(ledger.summary().get("batch_closes", {})),
    }


def main():
    d1_validator_gate()
    d2_scientific_and_retry()
    d3_close_missingness()
    d4_charge_sample()
    d5_per_arm()
    d6_liveness()
    d7_unlinked_close()
    d8_infra_without_sidecar()
    d9_missing_job_ids()
    d10_failed_labelled_complete()
    d11_lost_ack_retry_close()
    print(json.dumps(OUT, indent=2, sort_keys=True, default=str))


if __name__ == "__main__":
    main()
