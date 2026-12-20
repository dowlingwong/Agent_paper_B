"""§4F containment fixes for Local's add. 93 findings F1, F4–F9 (Mac, local processes only; t27 test span).

F2 and F3 (path 1 as its own process with its own whole-tree membership) are the next unit.
"""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from r1.c3 import b4f_containment as C

REPO = Path(__file__).resolve().parents[2]
TEST_SPANS = {"t27": 27.0}

# F1: a TERM-ignoring parent forks a TERM-ignoring child every 20 ms; each child leaves the process group.
FORK_STORM = r'''
import os, signal, sys, time
out = sys.argv[1]
signal.signal(signal.SIGTERM, signal.SIG_IGN)
kids = []
while True:
    pid = os.fork()
    if pid == 0:
        os.setpgid(0, 0)
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        time.sleep(600)
        os._exit(0)
    kids.append(pid)
    with open(out, "a") as fh:
        fh.write(f"{pid}\n")
    time.sleep(0.02)
'''

HANG = "import signal,time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(600)"


def _alive(pid: int) -> bool:
    return C.start_identity(pid) is not None and not C._is_zombie(pid)


def _wait(path: Path, timeout: float) -> dict:
    end = time.time() + timeout
    while time.time() < end:
        if path.exists():
            try:
                return json.loads(path.read_bytes())
            except ValueError:
                pass
        time.sleep(0.1)
    raise AssertionError(f"{path.name} not written within {timeout} s")


def _plan(tmp: Path, argv, disabled, *, drain=True, release=None):
    marker = tmp / "released"
    rel = release or [sys.executable, "-c",
                      f"open({str(marker)!r}, 'a').write('ok\\n')"]
    plan = C.make_plan("t27", time.time(), job_argv=argv, release_argv=rel,
                       drain_argv=[sys.executable, "-c", "pass"] if drain else (),
                       disabled_path=disabled, spans=TEST_SPANS)
    run = tmp / "run"
    run.mkdir()
    return run, C.seal_plan(run, plan), plan, marker


def test_f1_fork_storm_is_killed_to_a_fixpoint_external_alone(tmp_path):
    script = tmp_path / "storm.py"
    script.write_text(FORK_STORM)
    run, digest, plan, _ = _plan(tmp_path, [sys.executable, "-B", str(script), str(tmp_path / "kids")], "in_job")
    C.start_external_watchdog(run, digest)
    C.wait_armed(run, "external")
    C.admit(run, digest, production=False)
    job = _wait(run / "job.external.json", 5)
    rec = _wait(run / "settled.external.json", plan.F - time.time() + C.TAIL_S)
    time.sleep(0.5)
    kids = [int(x) for x in (tmp_path / "kids").read_text().split()]
    survivors = [p for p in kids + [job["leader_pid"]] if _alive(p)]
    assert len(kids) > 20 and survivors == []
    assert rec["termination"]["empty"] and rec["termination"]["empty_scans"] >= C.EMPTY_SCANS
    assert rec["ok"], rec["phases"]


def test_f6_leader_rc_records_the_kill(tmp_path):
    run, digest, plan, _ = _plan(tmp_path, [sys.executable, "-c", HANG], "in_job")
    C.start_external_watchdog(run, digest)
    C.wait_armed(run, "external")
    C.admit(run, digest, production=False)
    rec = _wait(run / "settled.external.json", plan.F - time.time() + C.TAIL_S)
    assert rec["termination"]["leader_rc"] == -signal.SIGKILL  # TERM ignored, then killed


def test_f6_leader_rc_records_a_clean_and_a_failing_exit(tmp_path):
    for code in (0, 3):
        sub = tmp_path / f"c{code}"
        sub.mkdir()
        run, digest, plan, _ = _plan(sub, [sys.executable, "-c", f"import sys,time; time.sleep(0.5); sys.exit({code})"],
                                     "in_job")
        C.start_external_watchdog(run, digest)
        C.wait_armed(run, "external")
        C.admit(run, digest, production=False)
        rec = _wait(run / "settled.external.json", 15)
        assert rec["reason"] == "leader_exit" and rec["termination"]["leader_rc"] == code


def test_f5_spawn_failure_still_settles_and_releases(tmp_path):
    run, digest, plan, marker = _plan(tmp_path, [str(tmp_path / "no-such-executable")], "in_job")
    wd = C.start_external_watchdog(run, digest)
    C.wait_armed(run, "external")
    C.admit(run, digest, production=False)
    rec = _wait(run / "settled.external.json", 15)
    assert rec["reason"] == "watchdog_error" and "FileNotFoundError" in rec["termination"]["error"]
    assert rec["termination"]["spawned"] is False and not rec["ok"]
    assert marker.read_text() == "ok\n" and rec["release"]["ok"]
    assert wd.wait(10) == 1


def test_f4_production_job_that_never_arms_path_1_is_stopped_and_not_ok(tmp_path, monkeypatch):
    run, digest, plan, marker = _plan(tmp_path, [sys.executable, "-c", HANG], None)
    C.start_external_watchdog(run, digest)
    C.wait_armed(run, "external")
    C.admit(run, digest, production=True)
    rec = _wait(run / "settled.external.json", plan.F - time.time() + C.TAIL_S)
    # T = 2 s < ARM_WAIT_S, so the deadline comes first here; either way path 1 is missing and not ok
    assert rec["armings"]["in_job"] is None and not rec["armings"]["all_enabled_armed"]
    assert not rec["ok"] and marker.read_text() == "ok\n"


def test_f4_arm_wait_reason_in_the_watchdog():
    src = (REPO / "tools" / "b4f_containment_watchdog.py").read_text()
    assert 'reason = "in_job_not_armed"' in src and "ARM_WAIT_S = 30.0" in src


def test_f7_reused_pid_children_are_not_adopted(monkeypatch):
    # deterministic table: tracked pid 100 (identity A) exited; pid 100 now belongs to another process
    # (identity B) whose child 101 must not become a member.
    table = [(100, 1, 100), (101, 100, 101)]
    idents = {100: "B", 101: "b1"}
    monkeypatch.setattr(C, "process_table", lambda: table)
    monkeypatch.setattr(C, "start_identity", lambda pid: idents.get(pid))
    monkeypatch.setattr(C, "_sid", lambda pid: pid)
    t = C.TreeTracker(root_pid=99, sid=99)
    t.seen = {100: "A"}
    t.exclude = set()
    t.snapshot()
    assert 101 not in t.seen
    idents[100] = "A"  # same process: its child is a member
    t.snapshot()
    assert 101 in t.seen


def test_f8_release_runs_exactly_once_with_both_settlements(tmp_path):
    count = tmp_path / "count"
    rel = [sys.executable, "-c", f"open({str(count)!r}, 'a').write('x')"]
    plan = C.make_plan("t27", time.time(), job_argv=["x"], release_argv=rel,
                       drain_argv=[sys.executable, "-c", "pass"], disabled_path=None, spans=TEST_SPANS)
    run = tmp_path / "run"
    run.mkdir()
    digest = C.seal_plan(run, plan)
    now = time.time()
    term = {"empty": True, "term_at": now, "confirmed_at": now, "empty_scans": 3}
    a = C.settle(run, "external", plan, digest, "deadline", term)
    b = C.settle(run, "in_job", plan, digest, "deadline", term)
    assert count.read_text() == "x"
    assert a["release"]["claimed_by"] == "external" and b["release"]["adopted_by"] == "in_job"
    assert b["release"]["ok"] is True


def test_f9_ok_requires_within_R_a_recorded_drain_and_the_phases(tmp_path):
    plan = C.make_plan("t27", time.time() - 100, job_argv=["x"], release_argv=["true"],
                       drain_argv=[], disabled_path="in_job", spans=TEST_SPANS)
    run = tmp_path / "run"
    run.mkdir()
    digest = C.seal_plan(run, plan)
    C._write_excl(run / "armed.external.json",
                  C._canon({"path": "external", "plan_sha256": digest, "F": plan.F}), 0o444)
    now = time.time()
    rec = C.settle(run, "external", plan, digest, "deadline",
                   {"empty": True, "term_at": now, "confirmed_at": now, "empty_scans": 3})
    assert not rec["within_R"] and not rec["ok"]
    assert rec["phases"]["drain_recorded_by_term+15"] is False  # skipped drain is not a drain
    assert rec["phases"]["term_by_F"] is False  # TERM long after F
    with pytest.raises(C.ContainmentError, match="drain_argv"):
        p2 = C.make_plan("t27", time.time(), job_argv=["x"], release_argv=["true"], spans=TEST_SPANS)
        run2 = tmp_path / "run2"
        run2.mkdir()
        C.admit(run2, C.seal_plan(run2, p2), production=True)
