"""Durable ledger, fencing, idempotency and crash recovery (synthetic only)."""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from r1.batch.ledger import Fenced, Ledger, WriterBusy, unit_key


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
