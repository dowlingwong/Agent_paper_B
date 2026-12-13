"""Integration tests: Local root unit granularity, canonical ledger and receipt.

Each test is synthetic and non-evidence.  It exercises the integration list of
``compute/20261213-12``: one Compute unit per Local root, Local's validator over
the Compute ledger, batch boundaries and hash-linked closes, the empty Q2 root,
retries/lost acknowledgements, the remaining caps and the m1/m2/m3/minors.
"""
from __future__ import annotations

import copy
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from r1.batch import interop, manifest as manifest_mod
from r1.batch.adapter import SyntheticAdapter
from r1.batch.ledger import Ledger
from r1.batch.monitor import Monitor
from r1.batch.util import iso, parse_iso, sha256_file, utcnow
from r1.batch import policy as B


def local_data(
    *,
    n=3,
    size=2,
    paper="B",
    stage_type="b_t0_live_ablation",
    empty=False,
    boundaries=("task",),
    paired=False,
    same_task=False,
):
    roots = []
    for i in range(n):
        seed = 100 + i
        children = [
            {"arm": arm, "cap": 20, "action": "keep", "repeat": 0, "seed": seed}
            for arm in ("full", "static")
        ]
        if empty:
            children = [{"arm": "reference", "cap": 1, "action": "reference", "repeat": 0, "seed": seed}]
        roots.append(
            {
                "root_id": f"root-{i}",
                "task": "task-0" if same_task else f"task-{i // 2}",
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
                "audit_policy": {
                    "required": True,
                    "paired": paired,
                    "fresh_seeds": 10,
                    "empty_allowed": empty,
                },
                "children": children,
            }
        )
    data = {
        "schema": B.MANIFEST_SCHEMA,
        "stage_id": "synthetic-stage",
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
        "batch": {"size": size, "boundaries": list(boundaries), "concurrency": min(2, size)},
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


def project(tmp_path: Path, local, *, caps=None, accounting=None, **host_kw):
    run_root = tmp_path / "run"
    run_root.mkdir(exist_ok=True)
    driver = run_root / "driver.py"
    driver.write_text("print('driver')\n")
    doc = interop.project_local_manifest(
        local.data if hasattr(local, "data") else local,
        host={"kind": "synthetic", "run_root": str(run_root), **host_kw},
        commands={root["root_id"]: ["python3", str(driver)] for root in (local.roots if hasattr(local, "roots") else local["roots"])},
        roots_meta={
            root["root_id"]: {"script_sha256": sha256_file(driver)}
            for root in (local.roots if hasattr(local, "roots") else local["roots"])
        },
        caps=caps,
        accounting=accounting,
    )
    return manifest_mod.validate(doc), run_root


def build(tmp_path, local, *, caps=None, accounting=None, adapter=None, **monitor_kw):
    manifest, run_root = project(tmp_path, local, caps=caps, accounting=accounting)
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    adapter = adapter or SyntheticAdapter(tmp_path / "sched")
    if "charge_probe" not in monitor_kw:
        def _exact_charge(unit, status):
            charge = dict(status.charge or {})
            charge["observed_utc"] = iso()
            return charge

        monitor_kw["charge_probe"] = _exact_charge
    monitor = Monitor(
        manifest,
        adapter,
        ledger,
        owner="test",
        host="host",
        local_manifest=local if hasattr(local, "root") else B.parse_manifest(local),
        local_validator=B.validate_receipt,
        **monitor_kw,
    )
    return monitor, adapter, ledger, run_root


def driver_receipt(local_manifest, root_id, *, status="complete", actual_charge=0.0):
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


def complete_all(adapter, ledger, local_manifest, *, status="complete"):
    state = ledger.state()
    digest = state["stage_digest"]
    for key, unit in state["units"].items():
        if unit["state"] in ("submitted", "running", "unknown"):
            name = unit.get("remote_name") or f"b{digest[:8]}-{key[:12]}-a{int(unit.get('attempt', 1)):02d}"
            adapter.advance(
                name,
                "done",
                0,
                local_receipt=driver_receipt(local_manifest, unit["root_id"], status=status),
            )


# --------------------------------------------------------------- projection
def test_projection_is_one_unit_per_local_root_and_keeps_order(tmp_path: Path):
    local = B.parse_manifest(local_data(n=3, size=2))
    manifest, _ = project(tmp_path, local)
    assert [root.root_id for root in manifest.roots] == ["root-0", "root-1", "root-2"]
    assert all(root.local is not None for root in manifest.roots)
    assert manifest.stage_digest == local.stage_digest
    assert manifest.pins == local.data["pins"]
    assert interop.batches(manifest) == [["root-0", "root-1"], ["root-2"]]
    assert interop.batch_number(manifest, "root-2") == 2
    # One execution command per Local root, never one per child.
    assert len(manifest.roots) == len(local.roots)


def test_projection_refuses_a_second_currency():
    local = local_data(n=1, size=1)
    local["roots"][0]["budgets"]["currency"] = "USD"
    local["stage_digest"] = B.manifest_digest({k: v for k, v in local.items() if k != "stage_digest"})
    with pytest.raises(interop.InteropError, match="CNY"):
        interop.project_local_manifest(
            local,
            host={"kind": "synthetic", "run_root": "/tmp/x"},
            commands={"root-0": ["python3", "/tmp/x/d.py"]},
            roots_meta={"root-0": {"script_sha256": "a" * 64}},
        )


# ------------------------------------------------------------- e2e receipt
def test_integrated_two_lane_short_final_batch_and_hash_chain(tmp_path: Path):
    local = B.parse_manifest(local_data(n=3, size=2))
    monitor, adapter, ledger, _ = build(tmp_path, local, accounting={"require_independent_charge": False})
    first = monitor.run_once()
    assert first.submitted == 2  # two lanes
    complete_all(adapter, ledger, local)
    second = monitor.run_once()
    assert second.verified == 2
    assert "1" in ledger.summary()["batch_closes"]  # first batch closed before batch 2
    complete_all(adapter, ledger, local)
    third = monitor.run_once()
    assert third.verified == 3
    closes = ledger.summary()["batch_closes"]
    assert sorted(closes) == ["1", "2"]
    assert closes["2"]["previous_close_sha256"] == closes["1"]["close_sha256"]
    assert [unit["state"] for unit in ledger.state()["units"].values()] == ["verified"] * 3
    assert ledger.frozen() is None


def test_local_validator_runs_over_the_compute_ledger_not_a_second_ledger(tmp_path: Path):
    local = B.parse_manifest(local_data(n=1, size=1))
    monitor, adapter, ledger, _ = build(tmp_path, local, accounting={"require_independent_charge": False})
    monitor.run_once()
    complete_all(adapter, ledger, local)
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    receipt = unit["receipt_record"]["receipt"]
    assert receipt["local_validated"] is True
    snapshot = interop.snapshot_for_local(monitor.manifest, ledger.state())
    intent = next(iter(snapshot["intents"].values()))
    assert intent["owner"] == receipt["local_receipt"]["owner"]
    assert snapshot["receipts"]  # projected from the one canonical ledger
    assert not (tmp_path / "ledger" / "local-ledger.jsonl").exists()


def test_empty_q2_root_is_a_verified_zero_resource_receipt(tmp_path: Path):
    local = B.parse_manifest(
        local_data(n=1, size=1, paper="C", stage_type="c_q2_digits_e2", empty=True)
    )
    monitor, adapter, ledger, _ = build(tmp_path, local, accounting={"require_independent_charge": False})
    monitor.run_once()
    complete_all(adapter, ledger, local, status="empty")
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    assert unit["state"] == "verified"
    local_receipt = unit["receipt_record"]["receipt"]["local_receipt"]
    assert local_receipt["status"] == "empty"
    assert local_receipt["resources"]["worker_runs"] == 0
    assert local_receipt["charges"]["actual"] == 0.0
    assert "1" in ledger.summary()["batch_closes"]


def test_lost_ack_is_reconciled_without_a_duplicate(tmp_path: Path):
    local = B.parse_manifest(local_data(n=1, size=1))
    adapter = SyntheticAdapter(tmp_path / "sched", lose_ack=True)
    monitor, adapter, ledger, _ = build(
        tmp_path, local, accounting={"require_independent_charge": False}, adapter=adapter
    )
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    assert unit["state"] == "unknown"
    monitor.run_once()  # adapter proves the same job is running
    assert adapter.starts == 1
    complete_all(adapter, ledger, local)
    monitor.run_once()
    assert next(iter(ledger.state()["units"].values()))["state"] == "verified"
    assert adapter.starts == 1


def test_restart_from_a_new_monitor_does_not_resubmit(tmp_path: Path):
    local = B.parse_manifest(local_data(n=1, size=1))
    monitor, adapter, ledger, _ = build(tmp_path, local, accounting={"require_independent_charge": False})
    monitor.run_once()
    fresh_ledger = Ledger(tmp_path / "ledger", stale_after_s=-1)
    fresh = Monitor(
        monitor.manifest,
        adapter,
        fresh_ledger,
        owner="other-process",
        host="host",
        local_manifest=local,
        local_validator=B.validate_receipt,
        charge_probe=lambda unit, status: {**dict(status.charge or {}), "observed_utc": iso()},
    )
    fresh.run_once()
    assert adapter.starts == 1
    complete_all(adapter, fresh_ledger, local)
    fresh.run_once()
    assert next(iter(fresh_ledger.state()["units"].values()))["state"] == "verified"


# ------------------------------------------------------------------- retry
def test_two_distinct_root_infrastructure_streak_freezes_the_line(tmp_path: Path):
    local = B.parse_manifest(local_data(n=2, size=2))
    monitor, adapter, ledger, _ = build(tmp_path, local, accounting={"require_independent_charge": False})
    monitor.run_once()
    for key, unit in ledger.state()["units"].items():
        adapter.advance(unit["remote_name"], "failed", 1, infrastructure_reason="infrastructure_node", local_receipt=driver_stop(local, unit["root_id"]))
    result = monitor.run_once()
    assert ledger.frozen() is not None
    assert "two consecutive distinct roots" in ledger.frozen()["reason"]


def test_batch_close_refuses_unresolved_billing(tmp_path: Path):
    local = B.parse_manifest(local_data(n=1, size=1))
    monitor, adapter, ledger, _ = build(tmp_path, local, accounting={"require_independent_charge": False})
    monitor.run_once()
    complete_all(adapter, ledger, local)
    monitor.run_once()
    # A later conflict makes the recorded charge unverified; the close must
    # refuse rather than seal a batch with an open billing line.
    unit_key = next(iter(ledger.state()["units"]))
    ledger.append("charge", unit=unit_key, charge={"gpu_hours": 0.0, "cpu_hours": 0.0, "money_cny": 0.0}, ok=False, detail="conflict")
    with pytest.raises(interop.InteropError, match="billing"):
        interop.close_batch(monitor.manifest, ledger, 1, local_validator=B.validate_receipt, local_manifest=local)


def test_scientific_failure_is_retained_with_a_local_receipt(tmp_path: Path):
    local = B.parse_manifest(local_data(n=1, size=1))
    monitor, adapter, ledger, _ = build(tmp_path, local, accounting={"require_independent_charge": False})
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    receipt = driver_receipt(local, "root-0")
    receipt["status"] = "scientific_failure"
    adapter.advance(unit["remote_name"], "failed", 1, local_receipt=receipt)
    result = monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    assert unit["state"] == "failed" and unit["scientific"] is True
    assert ledger.frozen() is None
    assert unit["scientific_receipt"]["local_receipt"]["status"] == "scientific_failure"
    assert result.frozen is None
    # A retained scientific failure is a terminal result, not a missing receipt.
    close = interop.close_batch(monitor.manifest, ledger, 1, local_validator=B.validate_receipt, local_manifest=local)
    assert close["receipt_sha256"]


def test_successful_retry_closes_with_its_prior_infrastructure_receipt(tmp_path: Path):
    local = B.parse_manifest(local_data(n=1, size=1))
    root = local.root("root-0")
    children = root["children"]

    def exact_probe(unit, status):
        charge = dict(status.charge or {})
        charge["observed_utc"] = iso()
        return charge

    monitor, adapter, ledger, _ = build(
        tmp_path, local, accounting={"require_independent_charge": True}, charge_probe=exact_probe
    )
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    stop = {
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
            for child in children
        ],
        "failure_cause": "infrastructure_node",
    }
    adapter.advance(unit["remote_name"], "failed", 1, infrastructure_reason="infrastructure_node", local_receipt=stop)
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    assert unit["state"] == "submitted" and unit["attempt"] == 2
    adapter.advance(unit["remote_name"], "done", 0, local_receipt=driver_receipt(local, "root-0"))
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    assert unit["state"] == "verified"
    close = ledger.summary()["batch_closes"]["1"]
    assert len(close["receipt_sha256"]) == 2
    assert ledger.frozen() is None


# ---------------------------------------------------------------- m1/m2/m4
def test_code_root_inside_a_git_work_tree_is_refused(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print(1)\n")
    worktree = tmp_path / "checkout"
    (worktree / ".git").mkdir(parents=True)
    (worktree / "script.py").write_text("print(1)\n")
    doc = {
        "schema": "r1.batch.stage/v1",
        "stage_id": "git-root-test",
        "stage_digest": "a" * 64,
        "authorization": {"authorized": True, "scope": "engineering"},
        "host": {"kind": "synthetic", "run_root": str(run_root), "code_root": str(worktree)},
        "roots": [
            {
                "root_id": "r1",
                "command": ["python3", str(worktree / "script.py")],
                "script_sha256": sha256_file(worktree / "script.py"),
            }
        ],
        "batch": {"size": 1, "concurrency": 1},
        "caps": {"max_units": 1, "gpu_hours": 0.0, "cpu_hours": 0.0, "money_cny": 0.0},
        "retry": {"allowlist": []},
        "stop": {"max_consecutive_failures": 2},
        "accounting": {"require_independent_charge": False},
    }
    with pytest.raises(manifest_mod.ManifestError, match="Git work"):
        manifest_mod.validate(doc)


def test_wrapper_clears_an_inherited_cuda_visible_devices(tmp_path: Path):
    run_dir = tmp_path / "unit"
    run_dir.mkdir()
    script = tmp_path / "env.py"
    script.write_text("import os, pathlib\npathlib.Path('cuda.txt').write_text(os.environ.get('CUDA_VISIBLE_DEVICES', 'absent'))\n")
    env = dict(os.environ)
    env["CUDA_VISIBLE_DEVICES"] = "7"
    env["PYTHONPATH"] = str(Path(__file__).resolve().parents[2])
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "r1.batch.wrapper",
            "--run-dir",
            str(run_dir),
            "--name",
            "b" + "a" * 8 + "-abc-a01",
            "--unit-key",
            "abc",
            "--token",
            "tok",
            "--",
            sys.executable,
            str(script),
        ],
        env=env,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert (run_dir / "cuda.txt").read_text() == "absent"


def test_per_arm_cap_blocks_before_submission(tmp_path: Path):
    local = B.parse_manifest(local_data(n=3, size=3))
    run_root = tmp_path / "run"
    run_root.mkdir()
    driver = run_root / "driver.py"
    driver.write_text("print('driver')\n")
    doc = interop.project_local_manifest(
        local.data,
        host={"kind": "synthetic", "run_root": str(run_root)},
        commands={root["root_id"]: ["python3", str(driver)] for root in local.roots},
        roots_meta={root["root_id"]: {"script_sha256": sha256_file(driver)} for root in local.roots},
        caps={"max_units": 3, "per_arm": {"full": 1, "static": 1}},
        accounting={"require_independent_charge": False},
    )
    manifest = manifest_mod.validate(doc)
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    adapter = SyntheticAdapter(tmp_path / "sched")
    monitor = Monitor(
        manifest,
        adapter,
        ledger,
        owner="test",
        host="host",
        local_manifest=local,
        local_validator=B.validate_receipt,
        charge_probe=lambda unit, status: {**dict(status.charge or {}), "observed_utc": iso()},
    )
    monitor.run_once()
    assert adapter.starts == 1
    assert ledger.state()["units"]


def test_liveness_timeout_freezes_a_running_unit(tmp_path: Path):
    local = B.parse_manifest(local_data(n=1, size=1))
    run_root = tmp_path / "run"
    run_root.mkdir()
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
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    adapter = SyntheticAdapter(tmp_path / "sched")
    monitor = Monitor(
        manifest,
        adapter,
        ledger,
        owner="test",
        host="host",
        local_manifest=local,
        local_validator=B.validate_receipt,
        clock=lambda: parse_iso("2099-01-01T00:00:00+00:00"),
    )
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    adapter.advance(unit["remote_name"], "running", None)
    monitor.run_once()
    assert ledger.frozen() is not None
    assert "liveness timeout" in ledger.frozen()["reason"]


def test_stale_charge_report_freezes_the_unit(tmp_path: Path):
    local = B.parse_manifest(local_data(n=1, size=1))
    run_root = tmp_path / "run"
    run_root.mkdir()
    driver = run_root / "driver.py"
    driver.write_text("print('driver')\n")
    doc = interop.project_local_manifest(
        local.data,
        host={"kind": "synthetic", "run_root": str(run_root)},
        commands={"root-0": ["python3", str(driver)]},
        roots_meta={"root-0": {"script_sha256": sha256_file(driver)}},
        accounting={"require_independent_charge": False, "max_charge_age_seconds": 60},
    )
    manifest = manifest_mod.validate(doc)
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    adapter = SyntheticAdapter(tmp_path / "sched")

    def stale_probe(unit, status):
        return {"gpu_hours": 0.0, "cpu_hours": 0.0, "money_cny": 0.0, "observed_utc": "2000-01-01T00:00:00+00:00"}

    monitor = Monitor(
        manifest,
        adapter,
        ledger,
        owner="test",
        host="host",
        local_manifest=local,
        local_validator=B.validate_receipt,
        charge_probe=stale_probe,
    )
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    adapter.advance(unit["remote_name"], "done", 0)
    monitor.run_once()
    assert ledger.frozen() is not None
    assert "stale" in ledger.frozen()["reason"]


def test_remote_gpu_probe_uses_the_target_host_runner(monkeypatch):
    from types import SimpleNamespace

    from r1.batch import gpu

    calls = []

    def runner(argv):
        calls.append(argv)
        if "--query-gpu=index,uuid,name,memory.total,memory.used,utilization.gpu" in argv:
            return SimpleNamespace(returncode=0, stdout="0, GPU-x, L40S, 46000, 0, 0\n", stderr="")
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    assert gpu.remote_probe(runner, "GPU-x") is True
    assert gpu.remote_occupancy(runner, "GPU-x") is True
    assert any("nvidia-smi" in call[0] for call in calls)


# ------------------------------------------------------------- review fixes
def test_local_carried_manifest_without_validator_freezes_before_submit(tmp_path: Path):
    local = B.parse_manifest(local_data(n=1, size=1))
    manifest, _ = project(tmp_path, local, accounting={"require_independent_charge": False})
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    adapter = SyntheticAdapter(tmp_path / "sched")
    monitor = Monitor(manifest, adapter, ledger, owner="test", host="host")
    result = monitor.run_once()
    assert adapter.starts == 0
    assert result.frozen is not None
    assert "Local" in result.frozen and "validator" in result.frozen
    assert not ledger.state()["units"]


def test_batch_close_refuses_unknown_billing_missingness(tmp_path: Path):
    local = B.parse_manifest(local_data(n=1, size=1))
    monitor, adapter, ledger, _ = build(tmp_path, local, accounting={"require_independent_charge": False})
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    receipt = driver_receipt(local, "root-0")
    receipt["missingness"] = [{"code": "unknown_billing", "child": None, "detail": "unresolved"}]
    adapter.advance(unit["remote_name"], "done", 0, local_receipt=receipt)
    monitor.run_once()
    assert ledger.frozen() is not None
    assert "billing" in ledger.frozen()["reason"]


def test_charge_sample_while_alive_is_used_at_collect(tmp_path: Path):
    local = B.parse_manifest(local_data(n=1, size=1))
    seen = []

    def probe(unit, status):
        seen.append(status.state)
        if status.state in ("pending", "running"):
            return {"gpu_hours": 0.0, "cpu_hours": 0.0, "money_cny": 0.0, "observed_utc": iso()}
        return None

    monitor, adapter, ledger, _ = build(
        tmp_path, local, accounting={"require_independent_charge": True}, charge_probe=probe
    )
    monitor.run_once()  # submit
    monitor.run_once()  # running -> sample
    unit = next(iter(ledger.state()["units"].values()))
    assert unit.get("charge_sample") is not None
    adapter.advance(unit["remote_name"], "done", 0, local_receipt=driver_receipt(local, "root-0"))
    monitor.run_once()  # collect: probe returns None, last sample is used
    unit = next(iter(ledger.state()["units"].values()))
    assert unit["state"] == "verified"
    assert unit["charge_ok"] is True


def test_naive_liveness_timestamp_is_not_bypassed(tmp_path: Path):
    local = B.parse_manifest(local_data(n=1, size=1))
    run_root = tmp_path / "run"
    run_root.mkdir()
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
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    adapter = SyntheticAdapter(tmp_path / "sched")
    monitor = Monitor(
        manifest,
        adapter,
        ledger,
        owner="test",
        host="host",
        local_manifest=local,
        local_validator=B.validate_receipt,
        charge_probe=lambda unit, status: {**dict(status.charge or {}), "observed_utc": iso()},
        clock=lambda: parse_iso("2099-01-01T00:00:00+00:00"),
    )
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    record = json.loads(adapter._path(unit["remote_name"]).read_text())
    record["state"] = "running"
    record["started_utc"] = "2000-01-01T00:00:00"  # naive
    adapter._path(unit["remote_name"]).write_text(json.dumps(record))
    monitor.run_once()
    assert ledger.frozen() is not None
    assert "liveness timeout" in ledger.frozen()["reason"]


def test_out_of_order_batch_close_is_refused(tmp_path: Path):
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    ledger.acquire("test", "host")
    try:
        with pytest.raises(Exception, match="before batch 1"):
            ledger.record_batch_close(
                {
                    "schema": "r1.batch.batch-receipt/v1",
                    "stage_digest": "a" * 64,
                    "batch": 2,
                    "root_ids": ["r"],
                    "receipt_sha256": [],
                    "previous_close_sha256": None,
                    "reconciliation": {"jobs": [], "leases": [], "billing": [], "artifacts": []},
                    "close_sha256": "b" * 64,
                }
            )
    finally:
        ledger.release()


def test_projection_refuses_a_tampered_local_digest(tmp_path: Path):
    data = local_data(n=1, size=1)
    data["roots"][0]["task"] = "tampered"
    with pytest.raises(interop.InteropError, match="stage_digest"):
        interop.project_local_manifest(
            data,
            host={"kind": "synthetic", "run_root": str(tmp_path / "run")},
            commands={"root-0": ["python3", str(tmp_path / "run" / "d.py")]},
            roots_meta={"root-0": {"script_sha256": "a" * 64}},
        )


# ------------------------------------------------- B6-B8 delta (B6-B8 re-review)
def test_partial_live_sample_is_a_lower_bound(tmp_path: Path):
    """B6: the last live sample bounds the terminal charge from below."""
    local = B.parse_manifest(local_data(n=1, size=1))

    def probe(unit, status):
        if status.state in ("pending", "running"):
            return {"gpu_hours": 0.0, "cpu_hours": 0.001, "money_cny": 0.0, "observed_utc": iso()}
        return None

    monitor, adapter, ledger, _ = build(
        tmp_path, local, accounting={"require_independent_charge": True}, charge_probe=probe
    )
    monitor.run_once()  # submit: the immediate sample exists even for a short unit
    unit = next(iter(ledger.state()["units"].values()))
    assert unit["charge_sample"]["attempt"] == 1
    adapter.advance(
        unit["remote_name"], "done", 0,
        charge={"gpu_hours": 0.0, "cpu_hours": 0.002, "money_cny": 0.0},
        local_receipt=driver_receipt(local, "root-0"),
    )
    monitor.run_once()  # collect: terminal above the sample is not a mismatch
    unit = next(iter(ledger.state()["units"].values()))
    assert unit["state"] == "verified"
    assert unit["charge_ok"] is True
    assert unit["charge"]["cpu_hours"] == 0.002
    assert ledger.frozen() is None


def test_terminal_charge_below_a_live_sample_freezes(tmp_path: Path):
    """B6: a terminal charge below the observed lower bound is a contradiction."""
    local = B.parse_manifest(local_data(n=1, size=1))

    def probe(unit, status):
        if status.state in ("pending", "running"):
            return {"gpu_hours": 0.0, "cpu_hours": 0.001, "money_cny": 0.0, "observed_utc": iso()}
        return None

    monitor, adapter, ledger, _ = build(
        tmp_path, local, accounting={"require_independent_charge": True}, charge_probe=probe
    )
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    adapter.advance(unit["remote_name"], "done", 0, local_receipt=driver_receipt(local, "root-0"))
    monitor.run_once()
    assert ledger.frozen() is not None
    assert "below the host-observed lower bound" in ledger.frozen()["reason"]


def test_infrastructure_failure_without_a_driver_sidecar_retries(tmp_path: Path):
    """B7: adapter terminal evidence synthesizes the Local infrastructure_stop."""
    local = B.parse_manifest(local_data(n=1, size=1))
    monitor, adapter, ledger, _ = build(
        tmp_path, local, accounting={"require_independent_charge": True}
    )
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    adapter.advance(unit["remote_name"], "failed", 1, infrastructure_reason="infrastructure_node")
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    assert unit["state"] == "submitted" and unit["attempt"] == 2
    assert ledger.frozen() is None
    receipts = unit.get("attempt_receipts") or []
    assert [item["attempt"] for item in receipts] == [1]
    assert receipts[0]["local_receipt"]["status"] == "infrastructure_stop"
    assert receipts[0]["local_receipt"]["failure_cause"] == "infrastructure_node"
    assert all(row["code"] == "resolved" for row in receipts[0]["local_receipt"]["missingness"])
    adapter.advance(unit["remote_name"], "done", 0, local_receipt=driver_receipt(local, "root-0"))
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    assert unit["state"] == "verified"
    assert len(ledger.summary()["batch_closes"]["1"]["receipt_sha256"]) == 2
    assert ledger.frozen() is None


def test_lost_ack_retry_records_absent_attempt_and_closes(tmp_path: Path):
    """B8: a proven-absent attempt gets the reconciled Local stop it cannot write."""
    local = B.parse_manifest(local_data(n=1, size=1))
    adapter = SyntheticAdapter(tmp_path / "sched", lose_ack=True)
    monitor, adapter, ledger, _ = build(
        tmp_path, local, accounting={"require_independent_charge": True}, adapter=adapter
    )
    monitor.run_once()
    key = next(iter(ledger.state()["units"]))
    adapter._path(monitor.remote_name(key, 1)).unlink()
    adapter.lose_ack = False
    monitor.run_once()  # absence check 1
    monitor.run_once()  # absence check 2 -> lost-ack receipt and retry
    unit = ledger.state()["units"][key]
    assert unit["state"] in ("submitted", "running") and unit["attempt"] == 2
    receipts = unit.get("attempt_receipts") or []
    assert [item["attempt"] for item in receipts] == [1]
    assert receipts[0]["positive_absence"] is True
    assert receipts[0]["local_receipt"]["failure_cause"] == "infrastructure_lost_ack"
    assert receipts[0]["local_receipt"]["charges_reconciled"] is True
    adapter.advance(monitor.remote_name(key, 2), "done", 0, local_receipt=driver_receipt(local, "root-0"))
    monitor.run_once()
    unit = ledger.state()["units"][key]
    assert unit["state"] == "verified"
    assert len(ledger.summary()["batch_closes"]["1"]["receipt_sha256"]) == 2
    assert ledger.frozen() is None


def test_local_generator_projects_roots_and_no_retry_policy(tmp_path: Path):
    data = local_data(n=2, size=2)
    data["retry"] = {"permission": "none", "allowlist": [], "max_attempts": 1,
                     "distinct_root_streak": 2}
    data["stage_digest"] = B.manifest_digest(data)
    local = B.parse_manifest(data)
    run_root = tmp_path / "run"
    run_root.mkdir()
    driver = run_root / "driver.py"
    driver.write_text("print('driver')\n")
    doc = B.project_compute_manifest(
        local,
        host={"kind": "synthetic", "run_root": str(run_root)},
        commands={root["root_id"]: ["python3", str(driver)] for root in local.roots},
        roots_meta={root["root_id"]: {"script_sha256": sha256_file(driver)} for root in local.roots},
    )
    projected = manifest_mod.validate(doc)
    assert len(projected.roots) == 2
    assert projected.retry["max_per_unit"] == 0
    assert projected.retry["allowlist"] == []


def test_local_generator_refuses_an_excluded_command(tmp_path: Path):
    local = B.parse_manifest(local_data(n=1, size=1))
    run_root = tmp_path / "run"
    run_root.mkdir()
    script = run_root / "release.py"
    script.write_text("print('refused')\n")
    with pytest.raises(manifest_mod.ManifestError, match="excluded|release"):
        B.project_compute_manifest(
            local,
            host={"kind": "synthetic", "run_root": str(run_root)},
            commands={"root-0": ["python3", str(script)]},
            roots_meta={"root-0": {"script_sha256": sha256_file(script)}},
        )


def test_empty_q2_reference_run_flows_through_compute_and_close(tmp_path: Path):
    local = B.parse_manifest(local_data(n=1, size=1, paper="C", stage_type="c_q2_digits_e2", empty=True))
    monitor, adapter, ledger, _ = build(tmp_path, local, accounting={"require_independent_charge": False})
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    driver = driver_receipt(local, "root-0", status="empty")
    driver["reference_run"] = {
        "run_id": "reference-run",
        "job_id": "reference-job",
        "resources": {"worker_runs": 1, "manager_calls": 0, "device_seconds": 1.0,
                      "cpu_seconds": 0.1, "tokens": 0},
        "actual_charge": 1.0,
    }
    adapter.advance(unit["remote_name"], "done", 0, local_receipt=driver)
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    assert unit["state"] == "verified"
    receipt = unit["receipt_record"]["receipt"]["local_receipt"]
    assert receipt["resources"]["worker_runs"] == 0
    assert receipt["charges"]["actual"] == 0.0
    assert receipt["reference_run"]["actual_charge"] == 1.0
    assert B.receipt_resource_totals(receipt)["worker_runs"] == 1
    assert "1" in ledger.summary()["batch_closes"]


def test_local_batch_close_validator_accepts_and_rejects_tamper(tmp_path: Path):
    local = B.parse_manifest(local_data(n=1, size=1))
    monitor, adapter, ledger, _ = build(tmp_path, local, accounting={"require_independent_charge": False})
    monitor.run_once()
    complete_all(adapter, ledger, local)
    monitor.run_once()
    close = ledger.summary()["batch_closes"]["1"]
    snapshot = interop.snapshot_for_local(monitor.manifest, ledger.state())
    assert B.validate_batch_close(local, snapshot, close) == close
    tampered = copy.deepcopy(close)
    tampered["receipt_sha256"] = ["f" * 64]
    with pytest.raises(B.BatchConflict, match="differs"):
        B.validate_batch_close(local, snapshot, tampered)


@pytest.mark.parametrize("process_state,exit_code,driver_status", [
    ("failed", 1, "empty"),
    ("done", 0, "scientific_failure"),
])
def test_driver_status_must_match_adapter_truth(tmp_path: Path, process_state, exit_code, driver_status):
    local = B.parse_manifest(local_data(n=1, size=1))
    monitor, adapter, ledger, _ = build(tmp_path, local, accounting={"require_independent_charge": False})
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    adapter.advance(unit["remote_name"], process_state, exit_code,
                   local_receipt=driver_receipt(local, "root-0", status=driver_status))
    monitor.run_once()
    assert ledger.frozen() is not None
    assert "contradicts adapter" in ledger.frozen()["reason"]
    assert not ledger.summary()["batch_closes"]


def test_run_and_job_ids_are_unique_across_batches(tmp_path: Path):
    local = B.parse_manifest(local_data(n=3, size=2))
    monitor, adapter, ledger, _ = build(tmp_path, local, accounting={"require_independent_charge": False})
    monitor.run_once()
    complete_all(adapter, ledger, local)
    monitor.run_once()
    assert "1" in ledger.summary()["batch_closes"]
    unit = next(unit for unit in ledger.state()["units"].values() if unit["root_id"] == "root-2")
    duplicate = driver_receipt(local, "root-2")
    duplicate["run_ids"] = ["root-0-run-0", "root-0-run-1"]
    duplicate["job_ids"] = ["root-0-job-0", "root-0-job-1"]
    adapter.advance(unit["remote_name"], "done", 0, local_receipt=duplicate)
    monitor.run_once()
    assert ledger.frozen() is not None
    assert "repeats run ids" in ledger.frozen()["reason"]
    assert "2" not in ledger.summary()["batch_closes"]


def test_local_accounting_cap_stops_before_dispatch(tmp_path: Path):
    data = local_data(n=3, size=3, same_task=True)
    data["roots"][2]["budgets"]["worker_runs"] = 5
    data["accounting"]["caps"]["worker_runs"] = 25
    data["stage_digest"] = B.manifest_digest(data)
    local = B.parse_manifest(data)
    monitor, adapter, ledger, _ = build(tmp_path, local, accounting={"require_independent_charge": False})
    result = monitor.run_once()
    assert adapter.starts == 1
    assert result.frozen is not None
    assert "Local accounting admission STOP" in result.frozen
    assert all(unit.get("root_id") != "root-2" for unit in ledger.state()["units"].values())


@pytest.mark.parametrize("argument", ["analysis", "scoring", "analysishelpers", "scoringpipeline"])
def test_generator_scans_all_command_arguments(tmp_path: Path, argument):
    local = B.parse_manifest(local_data(n=1, size=1))
    run_root = tmp_path / "run"
    run_root.mkdir()
    driver = run_root / "driver.py"
    driver.write_text("print('driver')\n")
    with pytest.raises(manifest_mod.ManifestError, match="excluded operation"):
        B.project_compute_manifest(
            local,
            host={"kind": "synthetic", "run_root": str(run_root)},
            commands={"root-0": ["python3", str(driver), "--mode", argument]},
            roots_meta={"root-0": {"script_sha256": sha256_file(driver)}},
        )


def test_generator_allows_nonprotected_aggregate_control(tmp_path: Path):
    local = B.parse_manifest(local_data(n=1, size=1))
    run_root = tmp_path / "run"
    run_root.mkdir()
    driver = run_root / "driver.py"
    driver.write_text("print('driver')\n")
    doc = B.project_compute_manifest(
        local,
        host={"kind": "synthetic", "run_root": str(run_root)},
        commands={"root-0": ["python3", str(driver), "--mode", "aggregate"]},
        roots_meta={"root-0": {"script_sha256": sha256_file(driver)}},
    )
    assert manifest_mod.validate(doc).roots[0].command[-1] == "aggregate"


def test_policy_stop_freezes_before_refill(tmp_path: Path):
    local = B.parse_manifest(local_data(n=3, size=3, same_task=True))
    monitor, adapter, ledger, _ = build(tmp_path, local, accounting={"require_independent_charge": False})
    monitor.run_once()
    assert adapter.starts == 2
    unit = next(unit for unit in ledger.state()["units"].values() if unit["root_id"] == "root-0")
    stop = driver_stop(local, "root-0")
    stop["status"] = "policy_stop"
    stop["failure_cause"] = "policy_stop"
    adapter.advance(unit["remote_name"], "failed", 1, local_receipt=stop)
    monitor.run_once()
    assert adapter.starts == 2
    assert ledger.frozen() is not None
    assert "Local policy stop" in ledger.frozen()["reason"]


def test_tampered_local_projection_is_refused_before_submit(tmp_path: Path):
    local = B.parse_manifest(local_data(n=2, size=2))
    projected, run_root = project(tmp_path, local, accounting={"require_independent_charge": False})
    projected.roots[0].local["budgets"]["worker_runs"] = 5
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    adapter = SyntheticAdapter(tmp_path / "sched")
    monitor = Monitor(projected, adapter, ledger, owner="test", host="host",
                      local_manifest=local, local_validator=B.validate_receipt)
    result = monitor.run_once()
    assert adapter.starts == 0
    assert result.frozen is not None
    assert "manifest binding refused" in result.frozen


def test_tampered_authorization_binding_is_refused_before_submit(tmp_path: Path):
    from dataclasses import replace
    local = B.parse_manifest(local_data(n=1, size=1))
    projected, _ = project(tmp_path, local, accounting={"require_independent_charge": False})
    auth = dict(projected.authorization)
    auth.update(note_path="docs/r1/authorizations/other.md", note_sha256="f" * 64,
                authorization_row="OTHER-ROW")
    projected = replace(projected, authorization=auth)
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    adapter = SyntheticAdapter(tmp_path / "sched")
    monitor = Monitor(projected, adapter, ledger, owner="test", host="host",
                      local_manifest=local, local_validator=B.validate_receipt)
    result = monitor.run_once()
    assert adapter.starts == 0
    assert result.frozen is not None
    assert "authorization note, hash or row differs" in result.frozen


def test_tampered_arm_roster_is_refused_before_submit(tmp_path: Path):
    from dataclasses import replace
    local = B.parse_manifest(local_data(n=2, size=2))
    projected, _ = project(tmp_path, local, accounting={"require_independent_charge": False})
    projected = replace(projected, roots=tuple(replace(root, arms=()) for root in projected.roots))
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    adapter = SyntheticAdapter(tmp_path / "sched")
    monitor = Monitor(projected, adapter, ledger, owner="test", host="host",
                      local_manifest=local, local_validator=B.validate_receipt)
    result = monitor.run_once()
    assert adapter.starts == 0
    assert result.frozen is not None
    assert "arm roster differs" in result.frozen


def test_generator_refuses_unicode_command_path(tmp_path: Path):
    local = B.parse_manifest(local_data(n=1, size=1))
    run_root = tmp_path / "run"
    run_root.mkdir()
    driver = run_root / "g\u0430te.py"
    driver.write_text("print('driver')\n")
    with pytest.raises(manifest_mod.ManifestError, match="ASCII"):
        B.project_compute_manifest(
            local,
            host={"kind": "synthetic", "run_root": str(run_root)},
            commands={"root-0": ["python3", str(driver)]},
            roots_meta={"root-0": {"script_sha256": sha256_file(driver)}},
        )


def test_local_close_refusal_is_durably_frozen(tmp_path: Path):
    local = B.parse_manifest(local_data(n=1, size=1))
    monitor, adapter, ledger, _ = build(tmp_path, local, accounting={"require_independent_charge": False})
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    receipt = driver_receipt(local, "root-0")
    receipt["missingness"] = [{"code": "resolved", "child": None, "detail": "close must refuse"}]
    adapter.advance(unit["remote_name"], "done", 0, local_receipt=receipt)
    monitor.run_once()
    assert ledger.frozen() is not None
    assert "close refused" in ledger.frozen()["reason"]
    assert not ledger.summary()["batch_closes"]


def test_default_caps_admit_nonzero_charges_across_batches(tmp_path):
    data = local_data(n=3, size=2)
    for i, root in enumerate(data["roots"]):
        root["budgets"].update(cpu_seconds=30+i, device_seconds=4+i, tokens=50+i, reserved_charge=2+i)
    data["stage_digest"] = B.manifest_digest(data)
    local = B.parse_manifest(data)
    charge = {"gpu_hours": 0.0, "cpu_hours": 1/3600, "money_cny": 1.0}
    monitor, adapter, ledger, _ = build(
        tmp_path, local, charge_probe=lambda unit, status: dict(charge, observed_utc=iso()))
    for expected in (2, 1):
        assert monitor.run_once().submitted == expected
        for key, unit in ledger.state()["units"].items():
            if unit["state"] != "submitted":
                continue
            receipt = driver_receipt(local, unit["root_id"])
            receipt["resources"]["tokens"] = 20
            adapter.advance(unit["remote_name"], "done", 0, charge=charge, local_receipt=receipt)
    assert monitor.run_once().verified == 3
    assert len(ledger.summary()["batch_closes"]) == 2 and ledger.frozen() is None
    for unit in ledger.state()["units"].values():
        assert unit["charge"]["money_cny"] == 1
        assert unit["charge"]["cpu_hours"] == 1/3600
    m = monitor.manifest
    assert m.caps["cpu_hours"] == pytest.approx(93/3600)
    assert m.caps["max_device_hours"] == pytest.approx(15/3600)
    assert m.caps["max_tokens"] == 153 and m.caps["money_cny"] == 9
    for i, root in enumerate(m.roots):
        assert root.cpu_hours == (30+i)/3600 and root.device_hours == (4+i)/3600
        assert root.tokens == 50+i and root.money_cny == 2+i


@pytest.mark.parametrize("cap", ["cpu_hours", "max_device_hours", "max_tokens", "money_cny"])
def test_explicit_zero_cannot_erase_reservation(tmp_path, cap):
    data = local_data(n=1)
    data["roots"][0]["budgets"]["tokens"] = 10
    data["stage_digest"] = B.manifest_digest(data)
    with pytest.raises(interop.InteropError, match=cap):
        project(tmp_path, data, caps={cap: 0})


def test_local_stage_cap_is_preserved_in_hours(tmp_path):
    data = local_data(n=2)
    data["accounting"]["formulas"]["cpu_seconds"] = "sum(cpu_seconds)"
    data["accounting"]["caps"]["cpu_seconds"] = 15
    data["stage_digest"] = B.manifest_digest(data)
    assert project(tmp_path, data)[0].caps["cpu_hours"] == 15/3600
    with pytest.raises(interop.InteropError, match="cpu_hours"):
        project(tmp_path, data, caps={"cpu_hours": 20/3600})
    data["accounting"]["caps"]["cpu_seconds"] = 0
    data["stage_digest"] = B.manifest_digest(data)
    with pytest.raises(interop.InteropError, match="cpu_hours"):
        project(tmp_path, data)


def test_gpu_uses_local_device_time_and_metadata_cannot_override(tmp_path):
    data = local_data(n=1)
    driver = tmp_path / "driver.py"
    driver.write_text("pass\n")
    meta = {"script_sha256": sha256_file(driver), "gpu_uuid": "GPU-synthetic"}
    def generate():
        return interop.project_local_manifest(
            data, host={"kind": "synthetic", "run_root": str(tmp_path)},
            commands={"root-0": ["python3", str(driver)]}, roots_meta={"root-0": meta})
    doc = generate()
    assert doc["roots"][0]["gpu_hours"] == doc["caps"]["gpu_hours"] == 10/3600
    for field in ("device_hours", "cpu_hours", "gpu_hours", "money_cny", "tokens"):
        meta[field] = 100
        with pytest.raises(interop.InteropError, match=field):
            generate()
        del meta[field]


@pytest.mark.parametrize("field,limit,n,size,verified", [
    ("device_seconds", 50, 5, 2, 5),  # five rounded hours exceed 50/3600
    ("device_seconds", 11, 2, 1, 2),  # one spent and ten reserved
    ("tokens", 10, 2, 1, 2),         # zero spent and ten reserved
    ("device_seconds", 10, 2, 1, 1),  # one spent would put us over
])
def test_local_actual_plus_outstanding_vs_cumulative_reservations(tmp_path, field, limit, n, size, verified):
    data = local_data(n=n, size=size)
    for root in data["roots"]:
        root["budgets"][field] = 10
    data["accounting"]["caps"][field] = limit
    data["accounting"]["formulas"][field] = f"sum({field})"
    data["stage_digest"] = B.manifest_digest(data)
    local = B.parse_manifest(data)
    monitor, adapter, ledger, _ = build(tmp_path, local)
    for _ in range(n + 1):
        tick = monitor.run_once()
        if ledger.frozen() or tick.verified == n:
            break
        assert tick.submitted > 0
        complete_all(adapter, ledger, local)
    assert tick.verified == verified
    if verified < n:
        assert "Local accounting admission refused" in ledger.frozen()["reason"]
    else:
        assert ledger.frozen() is None


# ---------------------------------------------------------------- N14 sidecar
def test_present_but_unprojectable_sidecar_freezes_and_preserves_evidence(tmp_path: Path):
    """N14: a present bad sidecar freezes; it is never replaced by a zero stop."""
    local = B.parse_manifest(local_data(n=1, size=1))
    monitor, adapter, ledger, run_root = build(tmp_path, local, accounting={"require_independent_charge": True})
    monitor.run_once()
    key = next(iter(ledger.state()["units"]))
    name = ledger.state()["units"][key]["remote_name"]

    sidecar = run_root / name / "local_receipt.json"
    sidecar.parent.mkdir(parents=True, exist_ok=True)
    sidecar.write_text("{not json")
    evidence = sidecar.read_text()
    corrupt = {"parse_error": "JSONDecodeError: Expecting property name"}
    adapter.advance(name, "failed", 1, infrastructure_reason="infrastructure_node", local_receipt=corrupt)

    monitor.run_once()

    frozen = ledger.frozen()
    assert frozen is not None
    assert "present but cannot be projected" in frozen["reason"]
    # The bad sidecar is evidence, not something to overwrite with a stop.
    assert sidecar.read_text() == evidence
    record = json.loads(adapter._path(name).read_text())
    assert record["local_receipt"] == corrupt
    assert not (ledger.state()["units"][key].get("attempt_receipts") or [])


def test_absent_sidecar_still_synthesizes_an_infrastructure_stop(tmp_path: Path):
    """N14: genuine adapter-verified absence still gets the synthesized stop."""
    local = B.parse_manifest(local_data(n=1, size=1))
    monitor, adapter, ledger, _ = build(tmp_path, local, accounting={"require_independent_charge": True})
    monitor.run_once()
    key = next(iter(ledger.state()["units"]))
    name = ledger.state()["units"][key]["remote_name"]
    adapter.advance(name, "failed", 1, infrastructure_reason="infrastructure_node")
    monitor.run_once()

    unit = ledger.state()["units"][key]
    receipts = unit.get("attempt_receipts") or []
    assert [item["attempt"] for item in receipts] == [1]
    stop = receipts[0]["local_receipt"]
    assert stop["status"] == "infrastructure_stop"
    assert stop["children"] == []
    assert all(row["code"] == "resolved" for row in stop["missingness"])
    assert unit["attempt"] == 2 and unit["state"] in ("submitted", "running")
    assert ledger.frozen() is None
