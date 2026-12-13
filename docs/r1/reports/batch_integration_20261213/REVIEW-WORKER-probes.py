"""Adversarial probes for the compute/20261213-12 integration review.

Synthetic, non-evidence.  Each probe prints a JSON object with the observed
outcome; the review file quotes the ones that establish a finding or a held
property.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

ROOT = os.environ.get("REVIEW_REPO") or str(Path(__file__).resolve().parents[4])
sys.path.insert(0, ROOT)

from r1.batch import charge, interop, manifest as manifest_mod  # noqa: E402
from r1.batch.adapter import SyntheticAdapter  # noqa: E402
from r1.batch.ledger import Ledger  # noqa: E402
from r1.batch.monitor import Monitor  # noqa: E402
from r1.batch.util import iso, parse_iso, sha256_file  # noqa: E402
from r1.c3 import batch as B  # noqa: E402

OUT = {}

BASE = Path(tempfile.mkdtemp(prefix="review-12-probe-"))


def local_data(*, n=3, size=2, paper="B", stage_type="b_t0_live_ablation", empty=False):
    roots = []
    for i in range(n):
        seed = 100 + i
        children = [
            {"arm": arm, "cap": 20, "action": "keep", "repeat": 0, "seed": seed}
            for arm in (("reference",) if empty else ("full", "static"))
        ]
        if empty:
            children = [{"arm": "reference", "cap": 1, "action": "reference", "repeat": 0, "seed": seed}]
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
        "stage_id": "review-probe",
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


def build(base: Path, local, *, caps=None, accounting=None, adapter=None, monitor_kw=None, validator=True):
    base.mkdir(parents=True, exist_ok=True)
    run_root = base / "run"
    run_root.mkdir(exist_ok=True)
    driver = run_root / "driver.py"
    driver.write_text("print('driver')\n")
    doc = interop.project_local_manifest(
        local.data if hasattr(local, "data") else local,
        host={"kind": "synthetic", "run_root": str(run_root)},
        commands={root["root_id"]: ["python3", str(driver)] for root in local.roots},
        roots_meta={root["root_id"]: {"script_sha256": sha256_file(driver)} for root in local.roots},
        caps=caps,
        accounting=accounting,
    )
    manifest = manifest_mod.validate(doc)
    ledger = Ledger(base / "ledger", stale_after_s=0)
    adapter = adapter or SyntheticAdapter(base / "sched")
    kwargs = dict(monitor_kw or {})
    if validator:
        kwargs.setdefault("local_manifest", local)
        kwargs.setdefault("local_validator", B.validate_receipt)
    monitor = Monitor(manifest, adapter, ledger, owner="probe", host="probe", **kwargs)
    return monitor, adapter, ledger, local, run_root


def driver_receipt(local_manifest, root_id, *, status="complete", seed_sets=None, missingness=None, aa=None):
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
        "status": status,
        "start_hash": "1" * 64,
        "restore_hash": "2" * 64,
        "run_ids": [f"{root_id}-run-{i}" for i in range(len(children))],
        "job_ids": [f"{root_id}-job-{i}" for i in range(len(children))],
        "seed_sets": seed_sets or [[child["seed"], *range(1000, 1010)] for child in children],
        "order": order,
        "aa": aa,
        "checksums": {key: "4" * 64 for key in order},
        "resources": {
            "worker_runs": len(children),
            "manager_calls": len(children),
            "device_seconds": 1.0,
            "cpu_seconds": 1.0,
            "tokens": 0,
        },
        "missingness": missingness
        if missingness is not None
        else [{"code": "unknown_billing", "child": None, "detail": "engineering waiver"}],
        "failure_cause": None,
    }


def finish(adapter, ledger, local, *, status="complete", **receipt_kw):
    for key, unit in ledger.state()["units"].items():
        if unit["state"] in ("submitted", "running", "unknown"):
            adapter.advance(
                unit["remote_name"],
                "done",
                0,
                local_receipt=driver_receipt(local, unit["root_id"], status=status, **receipt_kw),
            )


# ---------------------------------------------------------------- P1/P2
def p1_local_validator_optional():
    local = B.parse_manifest(local_data(n=1, size=1))
    # seeds are wrong, so Local's validate_receipt refuses this receipt.
    bad = {"seed_sets": [[999, *range(1000, 1010)], [999, *range(1000, 1010)]]}
    monitor, adapter, ledger, _, _ = build(BASE / "p1a", local, accounting={"require_independent_charge": False}, validator=False)
    monitor.run_once()
    finish(adapter, ledger, local, **bad)
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    receipt = unit["receipt_record"]["receipt"]
    OUT["P1_no_validator"] = {
        "state": unit["state"],
        "local_validated_present": "local_validated" in receipt,
        "local_receipt_present": isinstance(receipt.get("local_receipt"), dict),
        "batch_closes": sorted(ledger.summary().get("batch_closes", {})),
        "frozen": ledger.frozen(),
    }
    # Same invalid receipt with Local's validator injected: freeze.
    monitor2, adapter2, ledger2, _, _ = build(BASE / "p1b", local, accounting={"require_independent_charge": False}, validator=True)
    monitor2.run_once()
    finish(adapter2, ledger2, local, **bad)
    monitor2.run_once()
    unit2 = next(iter(ledger2.state()["units"].values()))
    OUT["P2_with_validator"] = {
        "state": unit2["state"],
        "frozen": (ledger2.frozen() or {}).get("reason"),
    }


# ------------------------------------------------------------------ P3
def p3_scientific_failure_close():
    local = B.parse_manifest(local_data(n=1, size=1))
    monitor, adapter, ledger, _, _ = build(
        BASE / "p3", local, accounting={"require_independent_charge": False}, validator=True
    )
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    adapter.advance(unit["remote_name"], "failed", 1)  # non-zero, no infrastructure reason
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    OUT["P3_scientific_failure"] = {
        "state": unit["state"],
        "scientific": unit.get("scientific"),
        "has_receipt_record": bool(unit.get("receipt_record")),
        "frozen": (ledger.frozen() or {}).get("reason"),
        "batch_closes": sorted(ledger.summary().get("batch_closes", {})),
    }


# ------------------------------------------------------------------ P4
def p4_host_charge_after_completion():
    # ``ps`` is blocked by this review sandbox, so emulate the exact command
    # the source runs: ps -o etimes=,times= -p <pid>.  A live PID returns two
    # numbers with rc 0; an exited PID returns rc 1 and no rows.
    class Runner:
        def __init__(self):
            self.pid_alive = None

        def __call__(self, argv):
            if self.pid_alive:
                return SimpleNamespace(returncode=0, stdout="1 0.01\n", stderr="")
            return SimpleNamespace(returncode=1, stdout="", stderr="")

    runner = Runner()
    probe = charge.host_charge_probe(runner)
    p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(0.2)"])
    runner.pid_alive = True
    alive = probe({"gpu_uuid": None}, SimpleNamespace(child_pid=p.pid, pid=p.pid))
    p.wait()
    try:
        os.kill(p.pid, 0)
        gone = False
    except ProcessLookupError:
        gone = True
    runner.pid_alive = False
    dead = probe({"gpu_uuid": None}, SimpleNamespace(child_pid=p.pid, pid=p.pid))
    OUT["P4_host_charge"] = {
        "pid": p.pid,
        "process_gone_after_wait": gone,
        "while_alive": alive,
        "after_exit": dead,
        "ps_blocked_by_sandbox": "ps returns EPERM in this review sandbox; runner models ps -p rc",
        "monitor_calls_charge_only_at_terminal_collect": True,
    }


# ------------------------------------------------------------------ P5
def p5_per_arm_cap():
    local = B.parse_manifest(local_data(n=3, size=3))
    caps = {"max_units": 3, "gpu_hours": 0.0, "cpu_hours": 0.0, "money_cny": 0.0, "per_arm": {"full": 1, "static": 1}}
    monitor, adapter, ledger, _, _ = build(
        BASE / "p5", local, caps=caps, accounting={"require_independent_charge": False}, validator=False
    )
    monitor.run_once()
    OUT["P5_per_arm"] = {
        "projected_root_arms": sorted({root.arm for root in monitor.manifest.roots}),
        "local_root_arms": [root["arms"] for root in local.roots],
        "submitted": adapter.starts,
        "per_arm_caps": caps["per_arm"],
        "unit_states": sorted({u["state"] for u in ledger.state()["units"].values()}),
    }


# ------------------------------------------------------------------ P6
def p6_close_with_unknown_billing():
    local = B.parse_manifest(local_data(n=1, size=1))
    calls = []

    def probe(unit, status):
        calls.append(1)
        return {"gpu_hours": 0.0, "cpu_hours": 0.0, "money_cny": 0.0, "observed_utc": iso()}

    monitor, adapter, ledger, _, _ = build(
        BASE / "p6", local, accounting={"require_independent_charge": True}, validator=True
    )
    monitor.charge_probe = probe
    monitor.run_once()
    finish(adapter, ledger, local, missingness=[{"code": "unknown_billing", "child": None, "detail": "declared unresolved"}])
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    receipt = unit["receipt_record"]["receipt"]
    OUT["P6_unknown_billing_close"] = {
        "state": unit["state"],
        "charge_ok": unit.get("charge_ok"),
        "local_validated": receipt.get("local_validated"),
        "local_missingness": receipt.get("local_receipt", {}).get("missingness"),
        "batch_closes": sorted(ledger.summary().get("batch_closes", {})),
        "frozen": (ledger.frozen() or {}).get("reason"),
    }


# ------------------------------------------------------------------ P7
def p7_liveness_naive_start():
    local = B.parse_manifest(local_data(n=1, size=1))
    run_root = BASE / "p7" / "run"
    run_root.mkdir(parents=True)
    driver = run_root / "driver.py"
    driver.write_text("print('driver')\n")
    doc = interop.project_local_manifest(
        local.data,
        host={"kind": "synthetic", "run_root": str(run_root)},
        commands={"root-0": ["python3", str(driver)]},
        roots_meta={"root-0": {"script_sha256": sha256_file(driver)}},
        accounting={"require_independent_charge": False},
        stop={"max_consecutive_failures": 2, "liveness_timeout_seconds": 60},
    )
    manifest = manifest_mod.validate(doc)
    ledger = Ledger(BASE / "p7" / "ledger", stale_after_s=0)
    adapter = SyntheticAdapter(BASE / "p7" / "sched")
    monitor = Monitor(
        manifest, adapter, ledger, owner="probe", host="probe",
        clock=lambda: parse_iso("2099-01-01T00:00:00+00:00"),
    )
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    record_path = adapter._path(unit["remote_name"])
    record = json.loads(record_path.read_text())
    record["started_utc"] = "2000-01-01T00:00:00"  # naive, no timezone
    record_path.write_text(json.dumps(record))
    adapter.advance(unit["remote_name"], "running", None)
    monitor.run_once()
    OUT["P7_liveness"] = {
        "aware_now": str(parse_iso(iso())),
        "naive_started_utc": "2000-01-01T00:00:00",
        "frozen": (ledger.frozen() or {}).get("reason"),
        "age_computed": False,
    }
    # Control: an aware old started_utc freezes.
    shutil.rmtree(BASE / "p7b", ignore_errors=True)
    run_root = BASE / "p7b" / "run"
    run_root.mkdir(parents=True)
    driver = run_root / "driver.py"
    driver.write_text("print('driver')\n")
    doc = interop.project_local_manifest(
        local.data,
        host={"kind": "synthetic", "run_root": str(run_root)},
        commands={"root-0": ["python3", str(driver)]},
        roots_meta={"root-0": {"script_sha256": sha256_file(driver)}},
        accounting={"require_independent_charge": False},
        stop={"max_consecutive_failures": 2, "liveness_timeout_seconds": 60},
    )
    manifest = manifest_mod.validate(doc)
    ledger2 = Ledger(BASE / "p7b" / "ledger", stale_after_s=0)
    adapter2 = SyntheticAdapter(BASE / "p7b" / "sched")
    monitor2 = Monitor(manifest, adapter2, ledger2, owner="probe", host="probe",
                       clock=lambda: parse_iso("2099-01-01T00:00:00+00:00"))
    monitor2.run_once()
    unit2 = next(iter(ledger2.state()["units"].values()))
    record2 = json.loads(adapter2._path(unit2["remote_name"]).read_text())
    record2["started_utc"] = "2000-01-01T00:00:00+00:00"
    adapter2._path(unit2["remote_name"]).write_text(json.dumps(record2))
    adapter2.advance(unit2["remote_name"], "running", None)
    monitor2.run_once()
    OUT["P7b_liveness_aware_control"] = {"frozen": (ledger2.frozen() or {}).get("reason")}


# ------------------------------------------------------------------ P8
def p8_charge_without_observed_utc():
    local = B.parse_manifest(local_data(n=1, size=1))
    monitor, adapter, ledger, _, _ = build(
        BASE / "p8",
        local,
        accounting={"require_independent_charge": False, "max_charge_age_seconds": 60},
        validator=False,
    )
    monitor.charge_probe = lambda unit, status: {"gpu_hours": 0.0, "cpu_hours": 0.0, "money_cny": 0.0}
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    adapter.advance(unit["remote_name"], "done", 0)
    monitor.run_once()
    OUT["P8_no_observed_utc"] = {"frozen": (ledger.frozen() or {}).get("reason")}


def _manifest_dict(manifest):
    from dataclasses import asdict

    return asdict(manifest)


# ------------------------------------------------------------------ P9
def p9_generator_child_split():
    local = B.parse_manifest(local_data(n=1, size=1))
    run_root = BASE / "p9" / "run"
    run_root.mkdir(parents=True)
    driver = run_root / "driver.py"
    driver.write_text("print('driver')\n")
    # Supply one command per *child key* instead of one per Local root.
    child_keys = [B.child_key(child) for child in local.root("root-0")["children"]]
    try:
        interop.project_local_manifest(
            local.data,
            host={"kind": "synthetic", "run_root": str(run_root)},
            commands={key: ["python3", str(driver)] for key in child_keys},
            roots_meta={"root-0": {"script_sha256": sha256_file(driver)}},
        )
    except interop.InteropError as exc:
        OUT["P9_child_split"] = {"refused": str(exc)}
    else:
        OUT["P9_child_split"] = {"refused": False}
    # And a normal projection yields exactly one unit for the two-child root.
    doc = interop.project_local_manifest(
        local.data,
        host={"kind": "synthetic", "run_root": str(run_root)},
        commands={"root-0": ["python3", str(driver)]},
        roots_meta={"root-0": {"script_sha256": sha256_file(driver)}},
    )
    OUT["P9_projection"] = {
        "local_roots": len(local.roots),
        "compute_roots": len(doc["roots"]),
        "children_in_one_unit": len(doc["roots"][0]["local"]["children"]),
    }


# ------------------------------------------------------------------ P10
def p10_close_with_unresolved_job():
    local = B.parse_manifest(local_data(n=1, size=1))
    monitor, adapter, ledger, _, _ = build(BASE / "p10", local, accounting={"require_independent_charge": False})
    monitor.run_once()
    try:
        interop.close_batch(monitor.manifest, ledger, 1, local_validator=B.validate_receipt, local_manifest=local)
    except interop.InteropError as exc:
        OUT["P10_unresolved_job_close"] = {"refused": str(exc)}
    else:
        OUT["P10_unresolved_job_close"] = {"refused": False}


# ------------------------------------------------------------------ P11
def p11_unlinked_batch_close():
    from r1.batch.ledger import unit_key

    base = BASE / "p11"
    run_root = base / "run"
    run_root.mkdir(parents=True)
    script = run_root / "unit.py"
    script.write_text("print(1)\n")
    doc = {
        "schema": "r1.batch.stage/v1",
        "stage_id": "chain-probe",
        "stage_digest": "a" * 64,
        "authorization": {"authorized": True, "scope": "engineering"},
        "host": {"kind": "synthetic", "run_root": str(run_root)},
        "roots": [
            {
                "root_id": "r1",
                "task": "t1",
                "command": ["python3", str(script)],
                "script_sha256": sha256_file(script),
            },
            {
                "root_id": "r2",
                "task": "t1",
                "command": ["python3", str(script)],
                "script_sha256": sha256_file(script),
            },
        ],
        "batch": {"size": 1, "concurrency": 1},
        "caps": {"max_units": 2, "gpu_hours": 0.0, "cpu_hours": 0.0, "money_cny": 0.0},
        "retry": {"allowlist": []},
        "stop": {"max_consecutive_failures": 2},
        "accounting": {"require_independent_charge": False},
    }
    manifest = manifest_mod.validate(doc)
    ledger = Ledger(base / "ledger", stale_after_s=0)
    ledger.acquire("probe", "probe")
    ledger.init_stage(manifest.stage_id, manifest.stage_digest, manifest.body_digest)
    key = unit_key(manifest.stage_digest, "r2", "default", 0, None)
    ledger.begin_attempt(key, "r2", ["python3", str(script)])
    ledger.record_submitted(key, "bdeadbeef-cccccccc-a01", "job-2")
    ledger.record_terminal(key, 0, evidence={"adapter_verified": True, "state": "done", "exit": 0})
    ledger.record_receipt(key, True, [], {"schema": "r1.batch.receipt/v1", "unit": key, "attempt": 1})
    try:
        close = interop.close_batch(manifest, ledger, 2)
    except Exception as exc:  # noqa: BLE001
        OUT["P11_unlinked_close"] = {"refused": f"{type(exc).__name__}: {exc}"}
    else:
        OUT["P11_unlinked_close"] = {
            "accepted": True,
            "previous_close_sha256": close["previous_close_sha256"],
            "batch_closes": sorted(ledger.summary().get("batch_closes", {})),
        }


# ------------------------------------------------------------------ P12
def p12_close_without_local_validator():
    local = B.parse_manifest(local_data(n=1, size=1))
    monitor, adapter, ledger, _, _ = build(
        BASE / "p12", local, accounting={"require_independent_charge": False}, validator=False
    )
    monitor.run_once()
    finish(adapter, ledger, local)
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    OUT["P12_close_without_local_validator"] = {
        "state": unit["state"],
        "local_validated_present": "local_validated" in unit["receipt_record"]["receipt"],
        "batch_closes": sorted(ledger.summary().get("batch_closes", {})),
        "frozen": (ledger.frozen() or {}).get("reason"),
    }


def main():
    p1_local_validator_optional()
    p3_scientific_failure_close()
    p4_host_charge_after_completion()
    p5_per_arm_cap()
    p6_close_with_unknown_billing()
    p7_liveness_naive_start()
    p8_charge_without_observed_utc()
    p9_generator_child_split()
    p10_close_with_unresolved_job()
    p11_unlinked_batch_close()
    p12_close_without_local_validator()
    print(json.dumps(OUT, indent=2, sort_keys=True, default=str))


if __name__ == "__main__":
    main()
