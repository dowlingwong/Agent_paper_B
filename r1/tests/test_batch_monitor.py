"""Monitor fault matrix: serial, two-lane, lost ack, absence, retry, orphan,
charge mismatch and interruption.  Synthetic or local subprocess only; no
remote host and no evidence input is touched.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import pytest

from r1.batch.adapter import SubprocessAdapter, SyntheticAdapter
from r1.batch.ledger import Ledger
from r1.batch.manifest import validate
from r1.batch.monitor import Monitor


def manifest_doc(run_root: Path, roots, *, concurrency=1, retry_allow=(), kind="synthetic", caps=None):
    return {
        "schema": "r1.batch.stage/v1",
        "stage_id": "batch-adapter-test",
        "stage_digest": "a" * 64,
        "authorization": {"authorized": True, "scope": "engineering"},
        "host": {"kind": kind, "run_root": str(run_root)},
        "roots": [
            {
                "root_id": r,
                "command": ["python3", "-c", "print('unit')"],
                "reserved_bytes": 0,
                "peak_bytes": 0,
            }
            for r in roots
        ],
        "batch": {"size": len(roots), "concurrency": concurrency},
        "caps": caps or {"max_units": len(roots), "gpu_hours": 1.0, "cpu_hours": 1.0, "money_cny": 0.0},
        "retry": {"allowlist": list(retry_allow), "max_per_unit": 1, "streak_limit": 2},
        "stop": {"max_consecutive_failures": 2},
    }


def build(tmp_path: Path, roots, *, adapter=None, concurrency=1, retry_allow=(), **monitor_kw):
    run_root = tmp_path / "run"
    run_root.mkdir(exist_ok=True)
    doc = manifest_doc(run_root, roots, concurrency=concurrency, retry_allow=retry_allow)
    m = validate(doc)
    adapter = adapter or SyntheticAdapter(tmp_path / "sched")
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    monitor = Monitor(m, adapter, ledger, owner="test", host="host", **monitor_kw)
    return monitor, adapter, ledger, run_root


def unit_for(monitor: Monitor, root_id: str, attempt: int = 1):
    root = monitor.manifest.root(root_id)
    key = monitor.key_for(root)
    name = monitor.remote_name(key, attempt)
    return key, name


def test_serial_concurrency_one_dispatches_in_roster_order(tmp_path: Path):
    monitor, adapter, ledger, _ = build(tmp_path, ["r1", "r2"])
    monitor.run_once()
    assert adapter.starts == 1
    key1, name1 = unit_for(monitor, "r1")
    assert ledger.state()["units"][key1]["remote_name"] == name1
    adapter.advance(name1, "done", 0)
    monitor.run_once()
    assert ledger.state()["units"][key1]["state"] == "verified"
    assert adapter.starts == 2
    key2, name2 = unit_for(monitor, "r2")
    adapter.advance(name2, "done", 0)
    monitor.run_once()
    assert ledger.state()["units"][key2]["state"] == "verified"
    assert ledger.summary()["counters"]["verified"] == 2


def test_two_lane_concurrency_starts_both_and_keeps_keys_separate(tmp_path: Path):
    monitor, adapter, ledger, _ = build(tmp_path, ["r1", "r2"], concurrency=2)
    monitor.run_once()
    assert adapter.starts == 2
    units = ledger.state()["units"]
    names = {u["remote_name"] for u in units.values()}
    assert len(names) == 2 and len(units) == 2
    for unit in units.values():
        adapter.advance(unit["remote_name"], "done", 0)
    monitor.run_once()
    assert all(u["state"] == "verified" for u in ledger.state()["units"].values())


def test_lost_acknowledgement_is_reconciled_in_place_without_a_duplicate(tmp_path: Path):
    adapter = SyntheticAdapter(tmp_path / "sched", lose_ack=True)
    monitor, adapter, ledger, _ = build(tmp_path, ["r1"], adapter=adapter)
    monitor.run_once()
    assert adapter.starts == 1
    key, name = unit_for(monitor, "r1")
    assert ledger.state()["units"][key]["state"] == "unknown"
    adapter.advance(name, "running")
    monitor.run_once()
    assert adapter.starts == 1
    assert ledger.state()["units"][key]["state"] == "running"
    adapter.advance(name, "done", 0)
    monitor.run_once()
    assert ledger.state()["units"][key]["state"] == "verified"
    assert adapter.starts == 1


def test_local_lost_acknowledgement_is_not_an_orphan_and_is_not_duplicated(tmp_path: Path):
    """A lost ack on the real subprocess backend leaves a run directory behind.

    The next tick must reconcile that directory through the unknown unit, not
    freeze it as an orphan and not start a second wrapper.
    """
    adapter = SubprocessAdapter(lose_ack=True)
    monitor, adapter, ledger, run_root = build(tmp_path, ["r1"], adapter=adapter)
    monitor.run_once()
    key, name = unit_for(monitor, "r1")
    assert ledger.state()["units"][key]["state"] == "unknown"
    assert (run_root / name).is_dir()
    assert monitor.scan_orphans() == []

    deadline = time.time() + 20.0
    while time.time() < deadline:
        adapter.lose_ack = False
        if adapter.status(name, run_root / name).state in ("done", "failed"):
            break
        time.sleep(0.05)
    for _ in range(4):
        monitor.run_once()
        if ledger.state()["units"][key]["state"] == "verified":
            break
        time.sleep(0.1)
    assert ledger.frozen() is None
    assert ledger.state()["units"][key]["state"] == "verified"
    assert adapter.starts == 1


def test_intent_without_submission_is_proved_absent_twice_then_retried(tmp_path: Path):
    monitor, adapter, ledger, _ = build(tmp_path, ["r1"], retry_allow=["infrastructure_lost_ack"])
    key, _ = unit_for(monitor, "r1")
    ledger.acquire("test", "host")
    ledger.begin_attempt(key, "r1", ["python3", "-c", "print('unit')"])
    ledger.release()
    monitor.run_once()
    assert ledger.state()["units"][key]["state"] == "reserved"
    monitor.run_once()
    unit = ledger.state()["units"][key]
    assert unit["attempt"] == 2 and unit["state"] == "submitted"
    assert adapter.starts == 1


def test_charge_mismatch_freezes_before_acceptance(tmp_path: Path):
    monitor, adapter, ledger, _ = build(
        tmp_path, ["r1"], charge_probe=lambda unit, status: {"gpu_hours": 0.5, "cpu_hours": 0.0, "money_cny": 0.0}
    )
    monitor.run_once()
    key, name = unit_for(monitor, "r1")
    adapter.advance(name, "done", 0)
    monitor.run_once()
    assert ledger.frozen()["reason"].startswith("charge mismatch")
    assert ledger.state()["units"][key]["state"] == "done"


def test_disk_shortfall_blocks_without_freezing_or_submitting(tmp_path: Path):
    monitor, adapter, ledger, _ = build(tmp_path, ["r1"])
    adapter.disk_free = lambda path: 10
    result = monitor.run_once()
    assert adapter.starts == 0
    assert result.blocked == 1
    assert ledger.frozen() is None
    assert any(e["kind"] == "blocked_disk" for e in _events(ledger))


def test_second_failure_on_one_unit_stops(tmp_path: Path):
    monitor, adapter, ledger, _ = build(tmp_path, ["r1"], retry_allow=["infrastructure_node"])
    monitor.run_once()
    key, name = unit_for(monitor, "r1")
    adapter.advance(name, "failed", 1, infrastructure_reason="infrastructure_node")
    monitor.run_once()  # retry allowed, second attempt dispatched
    assert ledger.state()["units"][key]["attempt"] == 2
    assert adapter.starts == 2
    _, name2 = unit_for(monitor, "r1", attempt=2)
    adapter.advance(name2, "failed", 1, infrastructure_reason="infrastructure_node")
    monitor.run_once()
    assert ledger.frozen()["reason"].startswith("retry refused")


def test_orphan_remote_freezes_new_submissions(tmp_path: Path):
    monitor, adapter, ledger, run_root = build(tmp_path, ["r1"])
    orphan = f"b{monitor.manifest.stage_digest[:8]}-orphan000000-a01"
    (run_root / orphan).mkdir(parents=True)
    adapter.submit(orphan, "orphan", ["true"], run_root / orphan, "token")
    assert monitor.scan_orphans() == [orphan]
    result = monitor.run_once()
    assert adapter.starts == 1  # only the orphan
    assert result.frozen and "orphan" in result.frozen


def test_interruption_and_restart_from_a_new_process_does_not_resubmit(tmp_path: Path):
    monitor, adapter, ledger, _ = build(tmp_path, ["r1"])
    monitor.run_once()
    assert adapter.starts == 1
    # The first monitor process "dies" without releasing; a new process takes
    # over because the writer heartbeat is stale and finds the live remote.
    fresh_ledger = Ledger(tmp_path / "ledger", stale_after_s=-1)
    fresh = Monitor(monitor.manifest, adapter, fresh_ledger, owner="test-2", host="host")
    fresh.run_once()
    assert adapter.starts == 1
    key, name = unit_for(fresh, "r1")
    assert fresh_ledger.state()["units"][key]["state"] == "running"
    adapter.advance(name, "done", 0)
    fresh.run_once()
    assert fresh_ledger.state()["units"][key]["state"] == "verified"
    assert adapter.starts == 1


def test_a_a_restore_repeats_the_same_expected_state(tmp_path: Path):
    monitor, adapter, ledger, _ = build(tmp_path, ["r1"])
    monitor.run_once()
    key, name = unit_for(monitor, "r1")
    adapter.advance(name, "done", 0, charge={"gpu_hours": 0.0, "cpu_hours": 0.1, "money_cny": 0.0})
    monitor.run_once()
    first = dict(ledger.state()["units"][key]["charge"])
    # A/A: same command, same unit key, a fresh attempt in a new directory.
    ledger.append("retry", unit=key, reason="aa_restore", detail={})
    monitor.run_once()
    _, name2 = unit_for(monitor, "r1", attempt=2)
    adapter.advance(name2, "done", 0, charge={"gpu_hours": 0.0, "cpu_hours": 0.1, "money_cny": 0.0})
    monitor.run_once()
    second = dict(ledger.state()["units"][key]["charge"])
    assert second == first


def _events(ledger: Ledger) -> list[dict]:
    return [json.loads(line) for line in ledger.events_path.read_text().splitlines() if line.strip()]
