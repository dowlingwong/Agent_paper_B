"""Regression tests for the round-2 independent review (compute/20261213-02).

Each test reproduces one finding from /private/tmp/pb-review-20261213-b.md:
B1 exclusion obfuscation, B2 in-flight disk reservation, H1 post-launch submit
exception, H2 wrapper-only death, H3 same-name double submit, H4 GPU admission,
M4 streak reset and m1 orphan accounting.  Synthetic/local backends only; no
evidence input, scheduler, GPU or sealed path is touched.
"""
from __future__ import annotations

import json
import os
import signal
import sys
import threading
import time
from pathlib import Path

import pytest

from r1.batch import gpu as gpu_mod
from r1.batch.adapter import LostAck, SubprocessAdapter, SyntheticAdapter
from r1.batch.ledger import Ledger
from r1.batch.manifest import ManifestError, validate
from r1.batch.monitor import Monitor

from test_batch_monitor import build, manifest_doc, unit_for


# --------------------------------------------------------------------------- B1
@pytest.mark.parametrize(
    "command",
    [
        ["python3", "-c", "import importlib; m=importlib.import_module('r1.'+chr(99)+'3'); m.main()"],
        ["python3", "-c", "import base64;exec(base64.b64decode('aW1wb3J0IHIxLmMz')).main()"],
        ["bash", "-lc", "python3 /tmp/x.py"],
        ["python3", "-c", "import os;open(os.environ['P']).read()"],
        ["python3", "/tmp/not-stage-local.py"],
    ],
)
def test_review_b1_exclusion_scan_refuses_inline_code_and_foreign_scripts(tmp_path: Path, command):
    run_root = tmp_path / "run"
    run_root.mkdir()
    doc = manifest_doc(run_root, ["r1"])
    doc["roots"][0]["command"] = command
    with pytest.raises(ManifestError):
        validate(doc)


def test_review_b1_stage_local_script_is_accepted(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('ok')\n")
    doc = manifest_doc(run_root, ["r1"])
    doc["roots"][0]["command"] = ["python3", str(run_root / "unit.py")]
    assert validate(doc).roots[0].command[0] == "python3"


# --------------------------------------------------------------------------- B2
def test_review_b2_disk_admission_counts_in_flight_reservations(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('unit')\n")
    doc = manifest_doc(run_root, ["r1", "r2"], concurrency=2)
    for root in doc["roots"]:
        root["reserved_bytes"] = 3 << 30
    manifest = validate(doc)
    adapter = SyntheticAdapter(tmp_path / "sched")
    adapter.disk_free = lambda path: 10 << 30  # type: ignore[assignment]
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    monitor = Monitor(manifest, adapter, ledger, owner="test", host="host")
    monitor.run_once()
    assert adapter.starts == 1
    states = [u["state"] for u in ledger.state()["units"].values()]
    assert states == ["submitted"]


# --------------------------------------------------------------------------- H1
class _RaiseAfterSubmit(SyntheticAdapter):
    def submit(self, name, unit_key, command, run_dir, token):
        super().submit(name, unit_key, command, run_dir, token)
        raise RuntimeError("post-launch failure after the job record was written")


def test_review_h1_post_launch_submit_exception_is_unknown_and_not_retried(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('unit')\n")
    manifest = validate(manifest_doc(run_root, ["r1"]))
    adapter = _RaiseAfterSubmit(tmp_path / "sched")
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    monitor = Monitor(manifest, adapter, ledger, owner="test", host="host")
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    assert unit["state"] == "unknown"
    assert adapter.starts == 1
    # A second tick must reconcile the existing job, never launch a second one.
    adapter.advance(monitor.remote_name(unit["key"], 1), "running")
    monitor.run_once()
    assert adapter.starts == 1
    assert next(iter(ledger.state()["units"].values()))["state"] in ("running", "unknown")


# --------------------------------------------------------------------------- H2
def test_review_h2_wrapper_only_death_is_ambiguous_and_never_retried(tmp_path: Path):
    adapter = SubprocessAdapter(python=sys.executable)
    run_dir = tmp_path / "run" / "wrapper-only"
    adapter.submit("wrapper-only", "key-h2", [sys.executable, "-c", "import time; time.sleep(30)"], run_dir, "tok-h2")
    deadline = time.time() + 10
    record = {}
    while time.time() < deadline:
        try:
            record = json.loads((run_dir / "status.json").read_text())
        except FileNotFoundError:
            time.sleep(0.05)
            continue
        if record.get("child_pid"):
            break
        time.sleep(0.05)
    child_pid = record["child_pid"]
    os.kill(record["pid"], signal.SIGKILL)  # wrapper only, not the process group
    deadline = time.time() + 10
    status = adapter.status("wrapper-only", run_dir)
    while time.time() < deadline and status.state != "unknown":
        time.sleep(0.05)
        status = adapter.status("wrapper-only", run_dir)
    try:
        assert status.state == "unknown"
        assert "child is still alive" in (status.detail or "")
        os.kill(child_pid, 0)  # the child survived the wrapper kill
    finally:
        try:
            os.killpg(record["pid"], signal.SIGKILL)
        except ProcessLookupError:
            pass


# --------------------------------------------------------------------------- H3
def test_review_h3_same_name_double_submit_claims_once(tmp_path: Path):
    adapter = SubprocessAdapter(python=sys.executable)
    run_dir = tmp_path / "run" / "same-name"
    barrier = threading.Barrier(2)
    outcomes: list[str] = []

    def submit():
        barrier.wait()
        try:
            adapter.submit("same-name", "key-h3", [sys.executable, "-c", "import time; time.sleep(1)"], run_dir, "tok-h3")
            outcomes.append("submitted")
        except LostAck:
            outcomes.append("lost-ack")

    threads = [threading.Thread(target=submit) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=30)
    assert adapter.starts == 1
    assert "submitted" in outcomes


# --------------------------------------------------------------------------- H4
def test_review_h4_missing_gpu_refuses_admission(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(gpu_mod, "default_probe", lambda uuid: False)
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('unit')\n")
    doc = manifest_doc(run_root, ["r1"])
    doc["roots"][0]["gpu_uuid"] = "GPU-does-not-exist"
    manifest = validate(doc)
    adapter = SyntheticAdapter(tmp_path / "sched")
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    monitor = Monitor(manifest, adapter, ledger, owner="test", host="host")
    monitor.run_once()
    assert adapter.starts == 0
    assert ledger.state()["units"] == {}


# --------------------------------------------------------------------------- M4
def test_review_m4_streak_resets_after_a_different_root_succeeds(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('unit')\n")
    doc = manifest_doc(run_root, ["r1", "r2", "r3"], concurrency=1, retry_allow=("infrastructure_node",))
    manifest = validate(doc)
    adapter = SyntheticAdapter(tmp_path / "sched")
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    monitor = Monitor(manifest, adapter, ledger, owner="test", host="host")

    monitor.run_once()  # r1 attempt 1
    key1, name1 = unit_for(monitor, "r1", 1)
    adapter.advance(name1, "failed", None, infrastructure_reason="infrastructure_node")
    monitor.run_once()  # r1 retry pending
    monitor.run_once()  # r1 attempt 2
    adapter.advance(unit_for(monitor, "r1", 2)[1], "done", 0)
    monitor.run_once()  # r1 verified; the streak keeps r1 because it is a retry

    monitor.run_once()  # r2 attempt 1
    adapter.advance(unit_for(monitor, "r2", 1)[1], "done", 0)
    monitor.run_once()  # r2 verified; different root success resets the streak

    monitor.run_once()  # r3 attempt 1
    adapter.advance(unit_for(monitor, "r3", 1)[1], "failed", None, infrastructure_reason="infrastructure_node")
    monitor.run_once()  # r3 retry must be allowed, not frozen
    unit = ledger.state()["units"][unit_for(monitor, "r3", 1)[0]]
    assert unit["attempt"] == 2  # the allowed retry was dispatched
    assert ledger.frozen() is None


# --------------------------------------------------------------------------- m1
def test_review_m1_orphan_is_recorded_and_counted(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('unit')\n")
    manifest = validate(manifest_doc(run_root, ["r1"]))
    orphan = run_root / f"b{manifest.stage_digest[:8]}-orphan-a01"
    orphan.mkdir()
    (orphan / "status.json").write_text(json.dumps({"state": "done", "exit": 0, "pid": 1}))
    adapter = SyntheticAdapter(tmp_path / "sched")
    adapter.submit(orphan.name, "orphan-key", ["true"], orphan, "orphan-token")
    adapter.advance(orphan.name, "done", 0)
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    monitor = Monitor(manifest, adapter, ledger, owner="test", host="host")
    monitor.run_once()
    assert ledger.frozen() is not None
    assert ledger.state()["counters"]["orphans"] == 1
    assert any(e.get("kind") == "orphan" for e in [json.loads(line) for line in ledger.events_path.read_text().splitlines() if line.strip()])
