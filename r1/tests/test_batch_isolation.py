"""Lane isolation, A/A restore, cancellation and the tmux adapter contract.

The subprocess tests use tiny local sleeps and text files only: no GPU, no
remote host, no evidence input.  The tmux test injects a fake runner, so no
session is created either.
"""
from __future__ import annotations

import json
import os
import signal
import sys
import time
from pathlib import Path

import pytest

from r1.batch.adapter import SubprocessAdapter, TmuxAdapter


def wait_done(adapter, name, run_dir, timeout=20.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        status = adapter.status(name, run_dir)
        if status.state in ("done", "failed"):
            return status
        time.sleep(0.1)
    raise AssertionError(f"unit {name} did not finish: {adapter.status(name, run_dir)}")


def write_unit(token: str) -> list[str]:
    return [sys.executable, "-c", f"open('artifact.txt','w').write({token!r})"]


def test_two_local_lanes_have_distinct_ownership_paths_and_sentinels(tmp_path: Path):
    adapter = SubprocessAdapter(python=sys.executable)
    lane_a = tmp_path / "run" / "lane-a"
    lane_b = tmp_path / "run" / "lane-b"
    sub_a = adapter.submit("lane-a", "key-a", write_unit("A"), lane_a, "token-a")
    sub_b = adapter.submit("lane-b", "key-b", write_unit("B"), lane_b, "token-b")
    assert sub_a.remote_name != sub_b.remote_name and sub_a.run_dir != sub_b.run_dir
    status_a = wait_done(adapter, "lane-a", lane_a)
    status_b = wait_done(adapter, "lane-b", lane_b)
    assert status_a.state == status_b.state == "done"
    assert status_a.token == "token-a" and status_b.token == "token-b"
    assert status_a.unit_key == "key-a" and status_b.unit_key == "key-b"
    assert (lane_a / "artifact.txt").read_text() == "A"
    assert (lane_b / "artifact.txt").read_text() == "B"
    assert status_a.artifacts["artifact.txt"] != status_b.artifacts["artifact.txt"]

    (lane_a / "sentinel.txt").write_text("only-a")
    assert not (lane_b / "sentinel.txt").exists()


def test_a_a_restore_produces_the_same_expected_state_and_artifact(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("BATCH_PINS", '{"code": "c1", "seed_base": "20000"}')
    adapter = SubprocessAdapter(python=sys.executable)
    first = tmp_path / "run" / "aa-1"
    second = tmp_path / "run" / "aa-2"
    adapter.submit("aa-1", "same-key", write_unit("same"), first, "aa-token")
    adapter.submit("aa-2", "same-key", write_unit("same"), second, "aa-token")
    a = wait_done(adapter, "aa-1", first)
    b = wait_done(adapter, "aa-2", second)
    assert a.state == b.state == "done"
    assert a.artifacts == b.artifacts
    assert a.pins == b.pins == {"code": "c1", "seed_base": "20000"}
    assert a.unit_key == b.unit_key == "same-key"
    assert a.token == b.token == "aa-token"
    assert a.charge["gpu_hours"] == b.charge["gpu_hours"] == 0.0
    # Only documented immutable inputs may be shared: a sentinel written in one
    # lane must not appear in its sibling.
    (first / "sentinel.txt").write_text("only-aa-1")
    assert not (second / "sentinel.txt").exists()


def test_cancel_requires_the_ownership_token_and_ends_only_its_own_lane(tmp_path: Path):
    adapter = SubprocessAdapter(python=sys.executable)
    victim = tmp_path / "run" / "victim"
    sibling = tmp_path / "run" / "sibling"
    adapter.submit("victim", "key-v", [sys.executable, "-c", "import time; time.sleep(30)"], victim, "token-v")
    adapter.submit("sibling", "key-s", [sys.executable, "-c", "import time; time.sleep(2)"], sibling, "token-s")
    deadline = time.time() + 10
    while time.time() < deadline and adapter.status("victim", victim).state not in ("pending", "running"):
        time.sleep(0.05)
    assert adapter.cancel("victim", victim, "wrong-token") is False
    assert adapter.cancel("victim", victim, "token-v") is True
    dead = wait_done(adapter, "victim", victim)
    assert dead.state == "failed"
    good = wait_done(adapter, "sibling", sibling)
    assert good.state == "done"


class FakeResult:
    def __init__(self, returncode=0, stdout="", stderr=""):
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


class FakeRunner:
    def __init__(self):
        self.calls = []
        self.status = None

    def __call__(self, argv):
        self.calls.append(list(argv))
        if argv and argv[0] == "cat":
            if self.status is None:
                return FakeResult(1, "", "missing")
            return FakeResult(0, json.dumps(self.status), "")
        if argv[:3] == ["tmux", "new-session", "-d"]:
            return FakeResult(0, "", "")
        if argv[:2] == ["tmux", "kill-session"]:
            return FakeResult(0, "", "")
        if argv and argv[0] == "df":
            return FakeResult(0, "avail\n100000000000\n", "")
        return FakeResult(1, "", "unexpected")


def test_tmux_adapter_is_idempotent_by_stable_name_and_parses_status(tmp_path: Path):
    runner = FakeRunner()
    adapter = TmuxAdapter(runner, python="python3")
    run_dir = tmp_path / "run" / "unit"
    sub = adapter.submit("bdeadbeef-unit-a01", "unit", ["python3", "-c", "pass"], run_dir, "tok")
    assert sub.remote_name == "bdeadbeef-unit-a01"
    new_sessions = [c for c in runner.calls if c[:3] == ["tmux", "new-session", "-d"]]
    assert len(new_sessions) == 1
    assert "bdeadbeef-unit-a01" in new_sessions[0]
    assert adapter.status("bdeadbeef-unit-a01", run_dir).state == "absent"

    runner.status = {
        "schema": "r1.batch.status/v1",
        "remote_name": "bdeadbeef-unit-a01",
        "unit_key": "unit",
        "token": "tok",
        "state": "done",
        "exit": 0,
        "started_utc": "2026-12-13T00:00:00Z",
        "ended_utc": "2026-12-13T00:00:01Z",
        "charge": {"gpu_hours": 0.0, "cpu_hours": 0.1, "money_cny": 0.0},
        "artifacts": {"artifact.txt": "a" * 64},
    }
    again = adapter.submit("bdeadbeef-unit-a01", "unit", ["python3", "-c", "pass"], run_dir, "tok")
    assert again.remote_name == "bdeadbeef-unit-a01"
    assert len([c for c in runner.calls if c[:3] == ["tmux", "new-session", "-d"]]) == 1
    status = adapter.status("bdeadbeef-unit-a01", run_dir)
    assert status.state == "done" and status.unit_key == "unit" and status.artifacts["artifact.txt"] == "a" * 64
    assert adapter.cancel("bdeadbeef-unit-a01", run_dir, "tok") is False  # already terminal


def test_tmux_adapter_refuses_a_failed_new_session(tmp_path: Path):
    adapter = TmuxAdapter(lambda argv: FakeResult(1, "", "no server"))
    with pytest.raises(Exception):
        adapter.submit("bdeadbeef-x-a01", "x", ["true"], tmp_path / "run" / "x", "t")

def test_killed_wrapper_is_reported_as_an_infrastructure_failure(tmp_path: Path):
    adapter = SubprocessAdapter(python=sys.executable)
    run_dir = tmp_path / "run" / "killed"
    adapter.submit("killed", "key-k", [sys.executable, "-c", "import time; time.sleep(30)"], run_dir, "token-k")
    deadline = time.time() + 10
    while time.time() < deadline and adapter.status("killed", run_dir).state not in ("pending", "running"):
        time.sleep(0.05)
    # Wait for the wrapper to record child_pid: this test covers the case where
    # both wrapper and child are killed.  The Popen->child_pid window is
    # ambiguous by design and is covered separately.
    deadline = time.time() + 10
    while time.time() < deadline:
        record = json.loads((run_dir / "status.json").read_text())
        if record.get("child_pid"):
            break
        time.sleep(0.01)
    os.killpg(record["pid"], signal.SIGKILL)
    deadline = time.time() + 10
    while time.time() < deadline:
        status = adapter.status("killed", run_dir)
        if status.state == "failed":
            break
        time.sleep(0.05)
    assert status.state == "failed"
    assert status.infrastructure_reason == "infrastructure_node"
    assert status.detail == "wrapper pid and child are gone"

