"""Durable ledger, fencing, idempotency and crash recovery (synthetic only)."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from r1.batch.ledger import Fenced, Ledger, LedgerError, WriterBusy, unit_key


class Clock:
    def __init__(self) -> None:
        self.now = datetime(2026, 12, 13, 1, 0, 0, tzinfo=timezone.utc)

    def __call__(self):
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += timedelta(seconds=seconds)


def test_stable_unit_key_is_attempt_independent():
    a = unit_key("a" * 64, "root-1", "A2", 0, 7)
    b = unit_key("a" * 64, "root-1", "A2", 0, 7)
    c = unit_key("a" * 64, "root-1", "A2", 0, 8)
    assert a == b and a != c and len(a) == 32


def test_intent_is_durable_before_submit_and_survives_reload(tmp_path: Path):
    ledger = Ledger(tmp_path / "ledger")
    ledger.acquire("worker", "host")
    unit = ledger.begin_attempt("k1", "root-1", ["python3", "-c", "pass"])
    assert unit["state"] == "reserved"
    intent = json.loads((ledger.unit_dir("k1") / "intent-1.json").read_text())
    assert intent["unit"] == "k1" and intent["attempt"] == 1
    assert intent["command"] == ["python3", "-c", "pass"]
    ledger.record_submitted("k1", "bdeadbeef-k1-a01", "job-1")
    ledger.release()

    fresh = Ledger(tmp_path / "ledger")
    state = fresh.state()
    assert state["units"]["k1"]["state"] == "submitted"
    assert state["units"]["k1"]["remote_name"] == "bdeadbeef-k1-a01"
    assert state["seq"] == 3  # writer_acquired, reserve, submitted


def test_second_begin_attempt_while_live_is_idempotent(tmp_path: Path):
    ledger = Ledger(tmp_path / "ledger")
    ledger.acquire("worker", "host")
    ledger.begin_attempt("k1", "root-1", ["true"])
    ledger.record_submitted("k1", "name", "id")
    again = ledger.begin_attempt("k1", "root-1", ["true"])
    assert again["attempt"] == 1
    assert ledger.summary()["counters"]["submitted"] == 1


def test_writer_fence_blocks_a_second_writer_and_stale_takeover_fences_the_first(tmp_path: Path):
    clock = Clock()
    first = Ledger(tmp_path / "ledger", clock=clock, stale_after_s=10)
    first.acquire("one", "host-a")
    second = Ledger(tmp_path / "ledger", clock=clock, stale_after_s=10)
    with pytest.raises(WriterBusy):
        second.acquire("two", "host-b")

    clock.advance(11)
    token = second.acquire("two", "host-b")
    assert token.epoch == 2
    with pytest.raises(Fenced):
        first.append("poll", unit="k1", state="running")


def test_snapshot_tail_replay_after_a_crash(tmp_path: Path):
    ledger = Ledger(tmp_path / "ledger")
    ledger.acquire("worker", "host")
    ledger.begin_attempt("k1", "root-1", ["true"])
    # Simulate a crash that lost the snapshot but kept the fsynced event log.
    (tmp_path / "ledger" / "state.json").unlink()
    fresh = Ledger(tmp_path / "ledger")
    assert fresh.state()["units"]["k1"]["state"] == "reserved"
    ledger.release()


def test_snapshot_ahead_of_log_is_a_stop_not_a_guess(tmp_path: Path):
    ledger = Ledger(tmp_path / "ledger")
    ledger.acquire("worker", "host")
    snap = json.loads((tmp_path / "ledger" / "state.json").read_text())
    snap["seq"] = 99
    (tmp_path / "ledger" / "state.json").write_text(json.dumps(snap))
    from r1.batch.ledger import LedgerCorrupt

    with pytest.raises(LedgerCorrupt):
        Ledger(tmp_path / "ledger").state()


def test_freeze_is_durable_and_cleared_with_an_operator_record(tmp_path: Path):
    ledger = Ledger(tmp_path / "ledger")
    ledger.acquire("worker", "host")
    ledger.freeze("charge mismatch", unit="k1", by="monitor")
    ledger.release()
    fresh = Ledger(tmp_path / "ledger")
    assert fresh.frozen()["reason"] == "charge mismatch"
    fresh.acquire("operator", "host")
    fresh.clear_freeze("operator:alice", "checked receipts")
    fresh.release()
    assert Ledger(tmp_path / "ledger").frozen() is None
    assert (tmp_path / "ledger" / "FREEZE.cleared.json").exists()

def test_stage_body_binding_refuses_a_changed_body(tmp_path: Path):
    ledger = Ledger(tmp_path / "ledger")
    ledger.acquire("worker", "host")
    ledger.init_stage("stage-a", "a" * 64, "b" * 64)
    ledger.init_stage("stage-a", "a" * 64, "b" * 64)  # idempotent
    with pytest.raises(LedgerError):
        ledger.init_stage("stage-a", "a" * 64, "c" * 64)
    with pytest.raises(LedgerError):
        ledger.init_stage("stage-b", "a" * 64, "b" * 64)
    ledger.release()


def test_charge_buckets_separate_verified_and_unverified(tmp_path: Path):
    ledger = Ledger(tmp_path / "ledger")
    ledger.acquire("worker", "host")
    ledger.begin_attempt("k1", "root-1", ["true"])
    ledger.record_charge("k1", {"gpu_hours": 0.1, "cpu_hours": 0.0, "money_cny": 0.0}, True)
    ledger.record_charge("k1", {"gpu_hours": 0.2, "cpu_hours": 0.0, "money_cny": 0.0}, None)
    ledger.record_charge("k1", {"gpu_hours": 0.3, "cpu_hours": 0.0, "money_cny": 0.0}, False)
    summary = ledger.summary()
    assert summary["charges"]["gpu_hours"] == pytest.approx(0.1)
    assert summary["unverified_charges"]["gpu_hours"] == pytest.approx(0.5)
    ledger.release()


def _acquire_script(tmp_path: Path) -> Path:
    script = tmp_path / "acquire_child.py"
    script.write_text(
        """
import sys, time
from r1.batch.ledger import Ledger, WriterBusy

ledger = Ledger(sys.argv[1], stale_after_s=float(sys.argv[2]))
try:
    ledger.acquire("child", "host")
except WriterBusy:
    print("BUSY")
    raise SystemExit(3)
print("OK", flush=True)
time.sleep(float(sys.argv[3]))
ledger.release()
"""
    )
    return script


def test_writer_guard_blocks_a_second_process(tmp_path: Path):
    ledger = Ledger(tmp_path / "ledger")
    ledger.acquire("parent", "host")
    script = _acquire_script(tmp_path)
    repo = Path(__file__).resolve().parents[2]
    env = {**os.environ, "PYTHONPATH": str(repo)}
    busy = subprocess.run(
        [sys.executable, str(script), str(tmp_path / "ledger"), "999", "0"],
        env=env, capture_output=True, text=True, timeout=30,
    )
    assert busy.returncode == 3 and "BUSY" in busy.stdout
    ledger.release()
    free = subprocess.run(
        [sys.executable, str(script), str(tmp_path / "ledger"), "999", "0"],
        env=env, capture_output=True, text=True, timeout=30,
    )
    assert free.returncode == 0 and "OK" in free.stdout


def test_acquisition_race_admits_exactly_one_writer(tmp_path: Path):
    script = _acquire_script(tmp_path)
    repo = Path(__file__).resolve().parents[2]
    env = {**os.environ, "PYTHONPATH": str(repo)}
    procs = [
        subprocess.Popen(
            [sys.executable, str(script), str(tmp_path / "ledger"), "120", "0.5"],
            env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        for _ in range(4)
    ]
    outs = [p.communicate(timeout=30) for p in procs]
    results = [(p.returncode, out) for p, (out, _err) in zip(procs, outs)]
    assert sum(1 for code, out in results if code == 0 and "OK" in out) == 1, results
    assert all(code == 3 or code == 0 for code, _ in results), results

