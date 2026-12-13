"""Monitor fault matrix: serial, two-lane, lost ack, absence, retry, orphan,
charge mismatch and interruption.  Synthetic or local subprocess only; no
remote host and no evidence input is touched.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

from r1.batch.adapter import SubprocessAdapter, SyntheticAdapter
from r1.batch.ledger import Ledger
from r1.batch.manifest import validate
from r1.batch.monitor import Monitor, TRANSIENT_BLOCK_TICKS
from r1.batch.util import iso, sha256_file


def pin_roots(doc):
    """Supply the Coordinator-reviewed script/executable digests (B5)."""
    for root in doc["roots"]:
        command = list(root["command"])
        try:
            root["script_sha256"] = sha256_file(Path(command[1]))
        except (OSError, IndexError):
            # Let validate() report the real reason (missing/invalid script).
            pass
        if "/" in command[0]:
            try:
                root["executable_sha256"] = sha256_file(Path(command[0]))
            except OSError:
                pass
    return doc


def manifest_doc(
    run_root: Path,
    roots,
    *,
    concurrency=1,
    retry_allow=(),
    kind="synthetic",
    caps=None,
    stage_id="batch-adapter-test",
    stage_digest="a" * 64,
    root_gpu_hours=0.0,
    accounting=False,
):
    doc = {
        "schema": "r1.batch.stage/v1",
        "stage_id": stage_id,
        "stage_digest": stage_digest,
        "authorization": {"authorized": True, "scope": "engineering"},
        "host": {"kind": kind, "run_root": str(run_root)},
        "roots": [
            {
                "root_id": r,
                "command": ["python3", str(run_root / "unit.py")],
                "reserved_bytes": 0,
                "peak_bytes": 0,
                "gpu_hours": root_gpu_hours,
            }
            for r in roots
        ],
        "batch": {"size": len(roots), "concurrency": concurrency},
        "caps": caps or {"max_units": len(roots), "gpu_hours": 1.0, "cpu_hours": 1.0, "money_cny": 0.0},
        "retry": {"allowlist": list(retry_allow), "max_per_unit": 1, "streak_limit": 2},
        "stop": {"max_consecutive_failures": 2},
        "accounting": {"require_independent_charge": accounting},
    }
    return pin_roots(doc)


def build(tmp_path: Path, roots, *, adapter=None, concurrency=1, retry_allow=(), manifest_kw=None, **monitor_kw):
    run_root = tmp_path / "run"
    run_root.mkdir(exist_ok=True)
    (run_root / "unit.py").write_text("print('unit')\n")
    doc = manifest_doc(run_root, roots, concurrency=concurrency, retry_allow=retry_allow, **(manifest_kw or {}))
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


def test_disk_shortfall_freezes_without_submitting(tmp_path: Path):
    """I1: a non-transient disk shortfall is a freeze, not an endless block."""
    monitor, adapter, ledger, _ = build(tmp_path, ["r1"])
    adapter.disk_free = lambda path: 10
    result = monitor.run_once()
    assert adapter.starts == 0
    assert result.blocked == 0
    assert result.frozen and "disk shortfall" in result.frozen
    frozen = ledger.frozen()
    assert frozen is not None and "disk shortfall" in frozen["reason"]
    assert frozen["detail"]["problems"]
    assert frozen["detail"]["reservation"]["root_id"] == "r1"
    assert not any(e["kind"] == "blocked_disk" for e in _events(ledger))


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

def test_stage_binding_refuses_a_changed_roster_with_the_same_id_and_digest(tmp_path: Path):
    monitor, adapter, ledger, run_root = build(tmp_path, ["r1"])
    monitor.run_once()
    assert adapter.starts == 1

    # Same stage_id and stage_digest, different canonical body (an extra root).
    doc = manifest_doc(run_root, ["r1", "r2"], concurrency=1)
    second_manifest = validate(doc)
    assert second_manifest.stage_digest == monitor.manifest.stage_digest
    assert second_manifest.body_digest != monitor.manifest.body_digest
    second_adapter = SyntheticAdapter(tmp_path / "sched-2")
    second_ledger = Ledger(tmp_path / "ledger", stale_after_s=-1)
    second = Monitor(second_manifest, second_adapter, second_ledger, owner="test-2", host="host")
    result = second.run_once()
    assert result.frozen and "stage binding" in result.frozen
    assert second_adapter.starts == 0


def test_cap_admission_freezes_and_reserves_in_flight_charge(tmp_path: Path):
    """I1: a reached cap freezes on the first refill with the reservation."""
    caps = {"max_units": 2, "gpu_hours": 1.0, "cpu_hours": 1.0, "money_cny": 0.0}
    monitor, adapter, ledger, _ = build(
        tmp_path,
        ["r1", "r2"],
        concurrency=2,
        manifest_kw={"root_gpu_hours": 0.75, "caps": caps},
    )
    result = monitor.run_once()
    # r1 reserves 0.75 GPU-h; admitting r2 would reserve 1.5 > cap 1.0.
    assert adapter.starts == 1
    assert result.blocked == 0
    assert result.frozen and "GPU-hour cap" in result.frozen
    frozen = ledger.frozen()
    assert frozen is not None and "GPU-hour cap" in frozen["reason"]
    assert frozen["unit"]
    assert frozen["detail"]["reservation"]["root_id"] == "r2"
    assert not any(e["kind"] == "blocked_cap" for e in _events(ledger))


def test_completed_orphan_is_detected_and_freezes(tmp_path: Path):
    monitor, adapter, ledger, run_root = build(tmp_path, ["r1"])
    orphan = f"b{monitor.manifest.stage_digest[:8]}-orphan000000-a01"
    (run_root / orphan).mkdir(parents=True)
    adapter.submit(orphan, "orphan", ["true"], run_root / orphan, "token")
    adapter.advance(orphan, "done", 0)
    assert monitor.scan_orphans() == [orphan]
    result = monitor.run_once()
    assert result.frozen and "orphan" in result.frozen


def test_next_attempt_directory_is_not_masked_as_a_lost_acknowledgement(tmp_path: Path):
    monitor, adapter, ledger, run_root = build(tmp_path, ["r1"])
    monitor.run_once()
    key, name = unit_for(monitor, "r1")
    # The ledger is on attempt 1; a directory for attempt 2 cannot be the
    # unit's own lost acknowledgement and is a genuine orphan.
    next_name = monitor.remote_name(key, 2)
    (run_root / next_name).mkdir(parents=True)
    adapter.submit(next_name, key, ["true"], run_root / next_name, "token")
    assert next_name in monitor.scan_orphans()


def test_freeze_still_collects_a_running_sibling_read_only(tmp_path: Path):
    def probe(unit, status):
        if unit.get("root_id") == "r1":
            return {"gpu_hours": 0.5, "cpu_hours": 0.0, "money_cny": 0.0}
        return {"gpu_hours": 0.0, "cpu_hours": 0.0, "money_cny": 0.0}

    monitor, adapter, ledger, _ = build(tmp_path, ["r1", "r2"], concurrency=2, charge_probe=probe)
    monitor.run_once()
    key1, name1 = unit_for(monitor, "r1")
    key2, name2 = unit_for(monitor, "r2")
    adapter.advance(name1, "done", 0, charge={"gpu_hours": 0.0, "cpu_hours": 0.0, "money_cny": 0.0})
    adapter.advance(name2, "done", 0, charge={"gpu_hours": 0.0, "cpu_hours": 0.0, "money_cny": 0.0})
    monitor.run_once()
    assert ledger.frozen() and "charge mismatch" in ledger.frozen()["reason"]
    # The second unit is still reconciled and verified after the freeze.
    assert ledger.state()["units"][key2]["state"] == "verified"


def test_infra_streak_survives_a_successful_retry(tmp_path: Path):
    monitor, adapter, ledger, _ = build(tmp_path, ["r1", "r2"], retry_allow=["infrastructure_node"])
    monitor.run_once()
    key1, name1 = unit_for(monitor, "r1")
    adapter.advance(name1, "failed", 1, infrastructure_reason="infrastructure_node")
    monitor.run_once()  # r1 retry attempt 2
    assert ledger.state()["units"][key1]["attempt"] == 2
    _, name1b = unit_for(monitor, "r1", attempt=2)
    adapter.advance(name1b, "done", 0)
    monitor.run_once()  # r1 verified; r2 submitted
    key2, name2 = unit_for(monitor, "r2")
    assert ledger.state()["units"][key2]["state"] == "submitted"
    adapter.advance(name2, "failed", 1, infrastructure_reason="infrastructure_node")
    monitor.run_once()
    assert ledger.frozen()["reason"].startswith("retry refused")
    assert ledger.state()["units"][key2]["attempt"] == 1


def test_acknowledged_but_vanished_unit_freezes(tmp_path: Path):
    monitor, adapter, ledger, _ = build(tmp_path, ["r1"])
    monitor.run_once()
    key, name = unit_for(monitor, "r1")
    adapter._path(name).unlink()
    monitor.run_once()
    assert ledger.frozen()["reason"].startswith("acknowledged unit")


def test_restart_from_a_new_process_does_not_resubmit(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('unit')\n")
    doc = manifest_doc(run_root, ["r1"])
    doc["host"] = {"kind": "synthetic", "run_root": str(run_root)}
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(json.dumps(doc, indent=2))
    ledger_dir = tmp_path / "ledger"
    repo = Path(__file__).resolve().parents[2]
    env = {**os.environ, "PYTHONPATH": str(repo)}
    cmd = [
        sys.executable,
        "-m",
        "r1.batch.monitor",
        "--manifest",
        str(manifest_path),
        "--ledger",
        str(ledger_dir),
        "--once",
    ]
    first = subprocess.run(cmd, cwd=str(tmp_path), env=env, capture_output=True, text=True, timeout=60)
    assert first.returncode == 0, first.stderr
    state = json.loads((ledger_dir / "state.json").read_text())
    unit = next(iter(state["units"].values()))
    name = unit["remote_name"]
    assert sum(1 for _ in run_root.glob("*.json")) == 1

    adapter = SyntheticAdapter(run_root)
    adapter.advance(name, "done", 0)
    second = subprocess.run(cmd, cwd=str(tmp_path), env=env, capture_output=True, text=True, timeout=60)
    assert second.returncode == 0, second.stderr
    state = json.loads((ledger_dir / "state.json").read_text())
    assert state["counters"]["submitted"] == 1
    assert next(iter(state["units"].values()))["state"] == "verified"
    assert sum(1 for _ in run_root.glob("*.json")) == 1



# ---------------------------------------------------------------- I1 freezes
def test_cap_reached_freezes_on_the_first_refill(tmp_path: Path):
    """I1: a unit's own reservation over a hard cap freezes immediately."""
    caps = {"max_units": 1, "gpu_hours": 0.5, "cpu_hours": 1.0, "money_cny": 0.0}
    monitor, adapter, ledger, _ = build(
        tmp_path, ["r1"], concurrency=1, manifest_kw={"root_gpu_hours": 0.75, "caps": caps}
    )
    result = monitor.run_once()
    assert adapter.starts == 0
    assert result.blocked == 0
    assert result.frozen and "GPU-hour cap" in result.frozen
    frozen = ledger.frozen()
    assert frozen is not None and "GPU-hour cap" in frozen["reason"]
    assert frozen["unit"]
    assert frozen["detail"]["reservation"]["root_id"] == "r1"
    # A hard refusal is a freeze, never a blocked_cap event on every tick.
    assert not any(e["kind"] == "blocked_cap" for e in _events(ledger))


def test_sibling_held_lane_does_not_count_as_a_stuck_block(tmp_path: Path):
    """C3: a card held by this stage's own in-flight sibling is progress, not a stuck lane."""
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('unit')\n")
    doc = manifest_doc(run_root, ["r1", "r2"], concurrency=2)
    for root in doc["roots"]:
        root["gpu_uuid"] = "GPU-same"
    pin_roots(doc)
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    adapter = SyntheticAdapter(tmp_path / "sched")
    monitor = Monitor(validate(doc), adapter, ledger, owner="test", host="host", gpu_probe=lambda _uuid: True)

    result = monitor.run_once()
    assert adapter.starts == 1
    assert result.blocked == 1
    assert result.frozen is None
    blocked = [e for e in _events(ledger) if e["kind"] == "blocked_cap"]
    assert blocked and blocked[-1]["detail"]["sibling"] is True
    assert blocked[-1]["detail"]["consecutive_ticks"] == 0

    for _ in range(TRANSIENT_BLOCK_TICKS + 3):
        result = monitor.run_once()
        assert result.frozen is None
        assert ledger.frozen() is None
    assert ledger.state().get("transient_blocks", {}) == {}
    assert [e for e in _events(ledger) if e["kind"] == "blocked_cap"][-1]["detail"]["sibling"] is True


def test_gpu_stage_freezes_when_batch_gpu_hours_is_set(tmp_path: Path, monkeypatch):
    """C4: an environment override replaces measurement and must be unset."""
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('unit')\n")
    doc = manifest_doc(run_root, ["r1"])
    doc["roots"][0]["gpu_uuid"] = "GPU-1"
    pin_roots(doc)
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    adapter = SyntheticAdapter(tmp_path / "sched")
    monkeypatch.setenv("BATCH_GPU_HOURS", "1.25")
    monitor = Monitor(validate(doc), adapter, ledger, owner="test", host="host",
                      gpu_probe=lambda _uuid: True)
    result = monitor.run_once()
    assert result.frozen and "BATCH_GPU_HOURS" in result.frozen
    frozen = ledger.frozen()
    assert frozen is not None and "BATCH_GPU_HOURS" in frozen["reason"]
    assert adapter.starts == 0


def test_cpu_stage_ignores_batch_gpu_hours(tmp_path: Path, monkeypatch):
    """C4: the environment guard is scoped to a stage with a GPU root."""
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('unit')\n")
    doc = manifest_doc(run_root, ["r1"])
    pin_roots(doc)
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    adapter = SyntheticAdapter(tmp_path / "sched")
    monkeypatch.setenv("BATCH_GPU_HOURS", "1.25")
    monitor = Monitor(validate(doc), adapter, ledger, owner="test", host="host")
    assert monitor.run_once().frozen is None
    assert adapter.starts == 1


def test_foreign_busy_lane_still_freezes_after_the_bound(tmp_path: Path):
    """C3 keeps the bounded stuck-lane freeze for a card this stage does not own."""
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('unit')\n")
    doc = manifest_doc(run_root, ["r1", "r2"], concurrency=2)
    doc["roots"][0]["gpu_uuid"] = "GPU-1"
    doc["roots"][1]["gpu_uuid"] = "GPU-2"
    pin_roots(doc)
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    adapter = SyntheticAdapter(tmp_path / "sched")
    monitor = Monitor(validate(doc), adapter, ledger, owner="test", host="host",
                      gpu_probe=lambda uuid: uuid == "GPU-1")

    for _ in range(TRANSIENT_BLOCK_TICKS - 1):
        result = monitor.run_once()
        assert result.frozen is None
        assert ledger.frozen() is None
    result = monitor.run_once()
    assert result.frozen and "transient admission refusal" in result.frozen
    frozen = ledger.frozen()
    assert frozen is not None and "transient admission refusal" in frozen["reason"]


def test_gpu_env_override_charge_freezes_at_collect(tmp_path: Path):
    """C4/D3: a wrapper-local BATCH_GPU_HOURS charge is not a measurement."""
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('unit')\n")
    doc = manifest_doc(run_root, ["r1"], root_gpu_hours=0.1)
    doc["roots"][0]["gpu_uuid"] = "GPU-1"
    pin_roots(doc)
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    adapter = SyntheticAdapter(tmp_path / "sched")
    monitor = Monitor(validate(doc), adapter, ledger, owner="test", host="host", gpu_probe=lambda _uuid: True)

    monitor.run_once()
    key, name = unit_for(monitor, "r1")
    adapter.advance(
        name,
        "done",
        0,
        charge={
            "gpu_hours": 1.25,
            "gpu_hours_source": "env_override",
            "cpu_hours": 0.0,
            "money_cny": 0.0,
            "observed_utc": iso(),
        },
    )
    result = monitor.run_once()
    assert result.frozen and "BATCH_GPU_HOURS" in result.frozen
    frozen = ledger.frozen()
    assert frozen is not None and "environment override" in frozen["reason"]


def test_gpu_invalid_env_override_charge_freezes_at_collect(tmp_path: Path):
    """C4/D3: an unparsable BATCH_GPU_HOURS is still an override, never a measurement."""
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('unit')\n")
    doc = manifest_doc(run_root, ["r1"], root_gpu_hours=0.1)
    doc["roots"][0]["gpu_uuid"] = "GPU-1"
    pin_roots(doc)
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    adapter = SyntheticAdapter(tmp_path / "sched")
    monitor = Monitor(validate(doc), adapter, ledger, owner="test", host="host", gpu_probe=lambda _uuid: True)

    monitor.run_once()
    key, name = unit_for(monitor, "r1")
    adapter.advance(
        name,
        "done",
        0,
        charge={
            "gpu_hours": 0.0,
            "gpu_hours_source": "env_override_invalid",
            "cpu_hours": 0.0,
            "money_cny": 0.0,
            "observed_utc": iso(),
        },
    )
    result = monitor.run_once()
    assert result.frozen and "BATCH_GPU_HOURS" in result.frozen
    frozen = ledger.frozen()
    assert frozen is not None and "environment override" in frozen["reason"]


def test_same_card_foreign_holder_still_freezes_after_the_bound(tmp_path: Path):
    """C3: once the sibling is gone, a foreign holder on the same card freezes."""
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('unit')\n")
    doc = manifest_doc(run_root, ["r1", "r2"], concurrency=2, root_gpu_hours=0.1)
    for root in doc["roots"]:
        root["gpu_uuid"] = "GPU-1"
    pin_roots(doc)
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    adapter = SyntheticAdapter(tmp_path / "sched")
    card = {"free": True}
    monitor = Monitor(validate(doc), adapter, ledger, owner="test", host="host",
                      gpu_probe=lambda _uuid: card["free"])

    assert monitor.run_once().frozen is None
    assert adapter.starts == 1
    key, name = unit_for(monitor, "r1")
    adapter.advance(
        name,
        "done",
        0,
        charge={
            "gpu_hours": 0.1,
            "gpu_hours_source": "nvidia_smi_session",
            "cpu_hours": 0.0,
            "money_cny": 0.0,
            "observed_utc": iso(),
        },
    )
    card["free"] = False
    assert monitor.run_once().frozen is None
    for _ in range(TRANSIENT_BLOCK_TICKS - 2):
        result = monitor.run_once()
        assert result.frozen is None
        assert ledger.frozen() is None
    result = monitor.run_once()
    assert result.frozen and "transient admission refusal" in result.frozen
    assert ledger.frozen() is not None


def test_terminal_gpu_hours_below_the_observed_bound_freezes(tmp_path: Path):
    """I3: terminal wrapper GPU hours below the host-observed bound freeze."""
    def probe(unit, status):
        if status.state in ("pending", "running"):
            return {"gpu_hours": 0.25, "cpu_hours": 0.0, "money_cny": 0.0, "observed_utc": iso()}
        return None

    monitor, adapter, ledger, _ = build(tmp_path, ["r1"], charge_probe=probe)
    monitor.run_once()
    key, name = unit_for(monitor, "r1")
    assert ledger.state()["units"][key]["charge_sample"]["gpu_hours"] == 0.25
    adapter.advance(name, "done", 0, charge={"gpu_hours": 0.0, "cpu_hours": 0.0, "money_cny": 0.0})
    monitor.run_once()
    frozen = ledger.frozen()
    assert frozen is not None
    assert "below the host-observed lower bound" in frozen["reason"]


def test_transient_block_bound_survives_a_monitor_restart(tmp_path: Path):
    """I1: the bounded transient streak is durable across a monitor restart."""
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('unit')\n")
    doc = manifest_doc(run_root, ["r1", "r2"], concurrency=2)
    doc["roots"][0]["gpu_uuid"] = "GPU-1"
    doc["roots"][1]["gpu_uuid"] = "GPU-2"
    pin_roots(doc)
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    adapter = SyntheticAdapter(tmp_path / "sched")
    probe = lambda uuid: uuid == "GPU-1"
    monitor = Monitor(validate(doc), adapter, ledger, owner="test", host="host", gpu_probe=probe)
    for _ in range(TRANSIENT_BLOCK_TICKS - 2):
        assert monitor.run_once().frozen is None
    assert ledger.state()["transient_blocks"] == {"r2": TRANSIENT_BLOCK_TICKS - 2}
    ledger.release()

    fresh_ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    fresh = Monitor(
        monitor.manifest, adapter, fresh_ledger, owner="test", host="host", gpu_probe=probe
    )
    assert fresh.run_once().frozen is None
    result = fresh.run_once()
    assert result.frozen and "transient admission refusal" in result.frozen
    assert fresh_ledger.frozen() is not None


def test_busy_lane_does_not_mask_a_breached_hard_cap(tmp_path: Path):
    """Minor 1: the hard GPU-hour cap must be the freeze reason, not the lane."""
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('unit')\n")
    doc = manifest_doc(
        run_root,
        ["r1", "r2"],
        concurrency=2,
        root_gpu_hours=0.75,
        caps={"max_units": 2, "gpu_hours": 1.0, "cpu_hours": 1.0, "money_cny": 0.0},
    )
    for root in doc["roots"]:
        root["gpu_uuid"] = "GPU-same"
    pin_roots(doc)
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    adapter = SyntheticAdapter(tmp_path / "sched")
    monitor = Monitor(validate(doc), adapter, ledger, owner="test", host="host", gpu_probe=lambda _uuid: True)

    # r1 is admitted; r2's 0.75 reservation would exceed the 1.0 GPU-hour cap
    # in the same tick.  The cap, not the shared lane, is the freeze reason.
    result = monitor.run_once()
    assert adapter.starts == 1
    assert result.frozen and "GPU-hour cap" in result.frozen
    assert "busy" not in result.frozen.lower() and "already reserved" not in result.frozen
    frozen = ledger.frozen()
    assert frozen is not None and "GPU-hour cap" in frozen["reason"]
    assert frozen["detail"]["problems"]


def test_busy_lane_does_not_mask_a_disk_shortfall(tmp_path: Path):
    """Minor 1: a hard disk shortfall must be the freeze reason, not the lane."""
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('unit')\n")
    doc = manifest_doc(run_root, ["r1", "r2"], concurrency=2)
    for root in doc["roots"]:
        root["gpu_uuid"] = "GPU-same"
        root["reserved_bytes"] = 1024
        root["peak_bytes"] = 1024
    pin_roots(doc)
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    adapter = SyntheticAdapter(tmp_path / "sched")
    adapter.disk_free = lambda path: 10 * 1024**3
    monitor = Monitor(validate(doc), adapter, ledger, owner="test", host="host", gpu_probe=lambda _uuid: True)

    assert monitor.run_once().frozen is None
    assert adapter.starts == 1
    adapter.disk_free = lambda path: 10
    result = monitor.run_once()
    assert result.frozen and "disk shortfall" in result.frozen
    assert "already reserved" not in result.frozen
    frozen = ledger.frozen()
    assert frozen is not None and "disk shortfall" in frozen["reason"]


def test_no_sample_gpu_measurement_freezes_instead_of_measured_zero(tmp_path: Path):
    """Minor 2: a card unit with no wrapper sample is unmeasured, not zero."""
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('unit')\n")
    doc = manifest_doc(run_root, ["r1"], root_gpu_hours=0.1)
    doc["roots"][0]["gpu_uuid"] = "GPU-1"
    pin_roots(doc)
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    adapter = SyntheticAdapter(tmp_path / "sched")
    monitor = Monitor(validate(doc), adapter, ledger, owner="test", host="host", gpu_probe=lambda _uuid: True)

    monitor.run_once()
    key, name = unit_for(monitor, "r1")
    adapter.advance(
        name,
        "done",
        0,
        charge={
            "gpu_hours": 0.0,
            "gpu_hours_source": "no_sample",
            "cpu_hours": 0.0,
            "money_cny": 0.0,
            "observed_utc": iso(),
        },
    )
    result = monitor.run_once()
    assert result.frozen and "no card sample" in result.frozen
    frozen = ledger.frozen()
    assert frozen is not None and "measured zero" in frozen["reason"]
