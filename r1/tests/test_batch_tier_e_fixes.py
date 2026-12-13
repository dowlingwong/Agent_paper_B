"""Regression tests for the tier-E blockers B1-B6 (compute/20261213-04).

Each test is derived from a probe in
``docs/r1/reviews/BATCH_ADAPTER_TIER_E_PROBES_20261213.py.txt``.  The probe
asserted the old, unsafe behaviour; these tests assert the fix.  Synthetic and
local subprocess fixtures only: no remote host, scheduler, GPU, sealed input or
evidence path is touched.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

from r1.batch.adapter import (
    AdapterError,
    LostAck,
    SubprocessAdapter,
    SyntheticAdapter,
    TmuxAdapter,
)
from r1.batch.ledger import Fenced, Ledger
from r1.batch.manifest import ManifestError, validate
from r1.batch.monitor import Monitor
from r1.batch.util import atomic_write_json, sha256_file

from test_batch_monitor import build, manifest_doc, pin_roots, unit_for


def _advance_status(adapter, monitor, root_id, state, exit_code=None, **kw):
    _, name = unit_for(monitor, root_id)
    adapter.advance(name, state, exit_code, **kw)
    return name


# --------------------------------------------------------------------- B1
def test_b1_retry_is_held_for_an_earlier_roster_root(tmp_path: Path):
    """B cannot retry while an earlier roster root has no first outcome.

    The reference protocol holds the retry and later submissions; it does not
    halt the stage.
    """
    monitor, adapter, ledger, _ = build(
        tmp_path, ["A", "B", "C"], concurrency=2, retry_allow=("infrastructure_node",)
    )
    monitor.run_once()  # A, B submitted
    _advance_status(adapter, monitor, "B", "failed", None, infrastructure_reason="infrastructure_node")
    monitor.run_once()
    key_b, _ = unit_for(monitor, "B")
    unit = ledger.state()["units"][key_b]
    assert ledger.frozen() is None
    assert unit["attempt"] == 1 and unit["state"] == "failed"
    # The same hold keeps a later roster root out of the free slot.
    _, name_c = unit_for(monitor, "C")
    assert adapter.status(name_c, monitor.run_root / name_c).state == "absent"
    # A resolves; on the next tick B's retry is admitted and C is not ahead.
    _advance_status(adapter, monitor, "A", "done", 0)
    monitor.run_once()
    assert ledger.frozen() is None
    assert ledger.state()["units"][key_b]["attempt"] == 2


def test_b1_late_success_of_an_earlier_root_cannot_erase_the_pair(tmp_path: Path):
    """A/B/C in roster order: B infra, A succeeds late, C infra -> stop.

    This is the tier-E completion-order probe: the old code erased the B-C
    streak when A (earlier in the roster) completed last.  The first-attempt
    pair must stop C's retry regardless of A's late success.
    """
    monitor, adapter, ledger, _ = build(
        tmp_path, ["A", "B", "C"], concurrency=2, retry_allow=("infrastructure_node",)
    )
    monitor.run_once()  # A, B submitted
    _advance_status(adapter, monitor, "B", "failed", None, infrastructure_reason="infrastructure_node")
    monitor.run_once()  # B held behind unresolved A, no freeze
    assert ledger.frozen() is None
    _advance_status(adapter, monitor, "A", "done", 0)
    monitor.run_once()  # A ok; B retry admitted
    key_b, _ = unit_for(monitor, "B")
    assert ledger.state()["units"][key_b]["attempt"] == 2
    _, b2 = unit_for(monitor, "B", attempt=2)
    adapter.advance(b2, "done", 0)
    monitor.run_once()
    # C is now submitted (or was already admitted alongside B's retry).
    _, c1 = unit_for(monitor, "C")
    status_c = adapter.status(c1, monitor.run_root / c1)
    if status_c.state == "absent":
        monitor.run_once()
    adapter.advance(c1, "failed", None, infrastructure_reason="infrastructure_node")
    monitor.run_once()
    key_c, _ = unit_for(monitor, "C")
    assert ledger.frozen() and "two consecutive distinct roots" in ledger.frozen()["reason"]
    assert ledger.state()["units"][key_c]["attempt"] == 1


# --------------------------------------------------------------------- B2
def test_b2_retry_refused_without_reconciled_charge_when_required(tmp_path: Path):
    monitor, adapter, ledger, _ = build(
        tmp_path, ["a"], retry_allow=("infrastructure_node",), manifest_kw={"accounting": True}
    )
    monitor.run_once()
    _advance_status(adapter, monitor, "a", "failed", None, infrastructure_reason="infrastructure_node")
    monitor.run_once()
    key, _ = unit_for(monitor, "a")
    assert ledger.frozen() and "charges are not reconciled" in ledger.frozen()["reason"]
    assert ledger.state()["units"][key]["attempt"] == 1


def test_b2_explicit_waiver_allows_an_unverified_engineering_retry(tmp_path: Path):
    monitor, adapter, ledger, _ = build(
        tmp_path, ["a"], retry_allow=("infrastructure_node",), manifest_kw={"accounting": False}
    )
    monitor.run_once()
    _advance_status(adapter, monitor, "a", "failed", None, infrastructure_reason="infrastructure_node")
    monitor.run_once()
    key, _ = unit_for(monitor, "a")
    assert ledger.frozen() is None
    assert ledger.state()["units"][key]["attempt"] == 2


def test_b2_retry_refused_without_adapter_verified_terminal(tmp_path: Path):
    """A terminal record that the adapter did not verify cannot authorise a retry."""
    monitor, adapter, ledger, _ = build(
        tmp_path, ["a"], retry_allow=("infrastructure_node",)
    )
    monitor.run_once()
    key, _ = unit_for(monitor, "a")
    ledger.acquire("test", "host")
    ledger.record_terminal(key, None, {"state": "failed"})  # no adapter_verified
    unit = ledger.state()["units"][key]
    monitor._maybe_retry(key, unit, "infrastructure_node")
    ledger.release()
    frozen = ledger.frozen()
    assert frozen and "adapter-verified terminal state" in frozen["reason"]
    assert ledger.state()["units"][key]["attempt"] == 1


# --------------------------------------------------------------------- B3
def test_b3_tmux_ssh_failure_is_unreachable_not_absent(tmp_path: Path):
    """A lost ssh connection must never be counted as two absence proofs."""

    class DownRunner:
        def __init__(self):
            self.calls = []
            self.started = False

        def __call__(self, argv):
            self.calls.append(list(argv))
            if argv[:2] == ["tmux", "new-session"]:
                return subprocess.CompletedProcess(argv, 255, "", "ssh: connection reset")
            if argv and argv[0] == "cat":
                return subprocess.CompletedProcess(argv, 255, "", "ssh: no route")
            if argv[:2] == ["tmux", "has-session"]:
                return subprocess.CompletedProcess(argv, 255, "", "ssh: no route")
            if argv and argv[0] == "df":
                return subprocess.CompletedProcess(argv, 0, "Avail\n999999999999999\n", "")
            return subprocess.CompletedProcess(argv, 255, "", "ssh: no route")

    runner = DownRunner()
    adapter = TmuxAdapter(runner)
    monitor, _, ledger, _ = build(
        tmp_path, ["a"], adapter=adapter, retry_allow=("infrastructure_lost_ack",)
    )
    key, _ = unit_for(monitor, "a")
    monitor.run_once()  # submit raises, state unknown
    assert ledger.state()["units"][key]["state"] == "unknown"
    monitor.run_once()  # ssh failure -> unreachable -> freeze
    assert ledger.frozen() and "unreachable" in ledger.frozen()["reason"]
    assert ledger.state()["units"][key]["attempt"] == 1


def test_b3_tmux_live_session_without_status_is_unknown_not_absent(tmp_path: Path):
    class Runner:
        def __call__(self, argv):
            if argv and argv[0] == "cat":
                return subprocess.CompletedProcess(argv, 1, "", "No such file")
            if argv[:2] == ["tmux", "has-session"]:
                return subprocess.CompletedProcess(argv, 0, "", "")
            return subprocess.CompletedProcess(argv, 0, "", "")

    adapter = TmuxAdapter(Runner())
    run_dir = tmp_path / "run" / "unit"
    run_dir.mkdir(parents=True)
    status = adapter.status("unit", run_dir)
    assert status.state == "unknown"


def test_b3_subprocess_launch_evidence_without_status_is_unknown(tmp_path: Path):
    run_dir = tmp_path / "run" / "unit"
    run_dir.mkdir(parents=True)
    (run_dir / "claim").write_text("x\n")
    atomic_write_json(run_dir / "launched.json", {"pid": 999999, "token": "tok"})
    status = SubprocessAdapter().status("unit", run_dir)
    assert status.state == "unknown"
    assert "absence is not established" in (status.detail or "")


# --------------------------------------------------------------------- B4
def test_b4_writer_epoch_is_checked_immediately_before_submit(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('unit')\n")
    doc = pin_roots(manifest_doc(run_root, ["a"], retry_allow=("infrastructure_lost_ack",)))
    adapter = SyntheticAdapter(tmp_path / "sched")
    ledger_a = Ledger(tmp_path / "ledger", stale_after_s=0)
    monitor_a = Monitor(validate(doc), adapter, ledger_a, owner="A", host="hA")
    ledger_b = Ledger(tmp_path / "ledger", stale_after_s=0)
    monitor_b = Monitor(validate(doc), adapter, ledger_b, owner="B", host="hB")
    original = adapter.submit

    def submit_after_takeover(*args, **kwargs):
        # A is inside submit; B looks stale, takes the ledger and runs three
        # ticks (absence -> terminal -> retry attempt 2).
        monitor_b.run_once()
        monitor_b.run_once()
        monitor_b.run_once()
        return original(*args, **kwargs)

    adapter.submit = submit_after_takeover
    with pytest.raises(Fenced):
        monitor_a.run_once()
    adapter.submit = original
    key, name1 = unit_for(monitor_a, "a", 1)
    _, name2 = unit_for(monitor_a, "a", 2)
    # B's retry is the only job; A's late submit was refused by the fence.
    assert adapter.status(name2, run_root / name2).state in ("running", "done", "failed")
    assert adapter.status(name1, run_root / name1).state == "absent"
    assert adapter.starts == 1


def test_b4_late_first_attempt_after_retry_is_detected(tmp_path: Path):
    monitor, adapter, ledger, run_root = build(
        tmp_path, ["a"], retry_allow=("infrastructure_lost_ack",)
    )
    key, name1 = unit_for(monitor, "a", 1)
    original = adapter.submit
    calls = []

    def lost_ack(*args, **kwargs):
        calls.append((args, kwargs))
        raise LostAck("ack lost before the remote record was written")

    adapter.submit = lost_ack
    monitor.run_once()
    adapter.submit = original
    monitor.run_once()
    monitor.run_once()
    _, name2 = unit_for(monitor, "a", 2)
    assert ledger.state()["units"][key]["attempt"] == 2
    # The delayed first submission now materialises.
    args, kwargs = calls[0]
    original(*args, **kwargs)
    monitor.run_once()
    assert ledger.frozen() and "duplicate attempt" in ledger.frozen()["reason"]


# --------------------------------------------------------------------- B4 tmux
def test_b4_tmux_rechecks_the_fence_before_new_session(tmp_path: Path):
    calls = []

    class Runner:
        def __call__(self, argv):
            calls.append(list(argv))
            if argv and argv[0] == "cat":
                return subprocess.CompletedProcess(argv, 1, "", "No such file")
            if argv[:2] == ["tmux", "has-session"]:
                return subprocess.CompletedProcess(argv, 1, "", "no session")
            if argv and argv[0] == "test":
                return subprocess.CompletedProcess(argv, 1, "", "")
            if argv and argv[0] == "df":
                return subprocess.CompletedProcess(argv, 0, "Avail\n999999999999999\n", "")
            return subprocess.CompletedProcess(argv, 0, "", "")

    adapter = TmuxAdapter(Runner())
    checks = 0

    def fence():
        nonlocal checks
        checks += 1
        if checks == 2:
            raise Fenced("ledger moved during the status probe")

    with pytest.raises(Fenced):
        adapter.submit("n", "k", ["true"], tmp_path / "run" / "n", "tok", fence_check=fence)
    assert not any(argv[:2] == ["tmux", "new-session"] for argv in calls)


def test_gpu_one_lane_per_card_per_tick(tmp_path: Path):
    monitor, adapter, ledger, run_root = build(tmp_path, ["a", "b"], concurrency=2)
    # Rebuild the manifest with both roots on the same card.
    doc = manifest_doc(run_root, ["a", "b"], concurrency=2)
    for root in doc["roots"]:
        root["gpu_uuid"] = "GPU-same"
    pin_roots(doc)
    monitor = Monitor(validate(doc), adapter, ledger, owner="test", host="host", gpu_probe=lambda _uuid: True)
    result = monitor.run_once()
    assert adapter.starts == 1
    assert result.blocked >= 1
    assert any(e["kind"] == "blocked_cap" for e in _events(ledger))


# --------------------------------------------------------------------- B5
def test_b5_symlinked_code_root_is_refused(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('unit')\n")
    link = tmp_path / "stagecode"
    link.symlink_to(Path(__file__).resolve().parents[2] / "r1" / "c3")
    doc = manifest_doc(run_root, ["x"])
    doc["host"]["code_root"] = str(link)
    doc["roots"][0]["command"] = ["python3", str(link / "gate.py")]
    with pytest.raises(ManifestError):
        validate(doc)


def test_b5_filesystem_root_is_refused(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('unit')\n")
    doc = manifest_doc(run_root, ["x"])
    doc["host"]["code_root"] = "/"
    with pytest.raises(ManifestError):
        validate(doc)


def test_b5_unrelated_basename_is_not_a_false_positive(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "aggregate.py").write_text("print('aggregate')\n")
    doc = manifest_doc(run_root, ["x"])
    doc["roots"][0]["command"] = ["python3", str(run_root / "aggregate.py")]
    pin_roots(doc)
    assert validate(doc).roots[0].command[1].endswith("aggregate.py")
    # The real analysis module is still refused.
    (run_root / "d3_analysis.py").write_text("print('analysis')\n")
    doc = manifest_doc(run_root, ["x"])
    doc["roots"][0]["command"] = ["python3", str(run_root / "d3_analysis.py")]
    pin_roots(doc)
    with pytest.raises(ManifestError):
        validate(doc)


def test_b5_script_and_executable_pins_are_required_and_compared(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('unit')\n")
    doc = manifest_doc(run_root, ["x"])
    del doc["roots"][0]["script_sha256"]
    with pytest.raises(ManifestError):
        validate(doc)
    doc = manifest_doc(run_root, ["x"])
    doc["roots"][0]["script_sha256"] = "0" * 64
    with pytest.raises(ManifestError):
        validate(doc)
    # A path-valued executable must carry its own reviewed digest.  Keep the
    # executable inside the stage root so the check reaches the pin comparison
    # rather than failing the root confinement first.
    local_python = run_root / "python3"
    local_python.write_text("#!/bin/sh\nexec python3 \"$@\"\n")
    local_python.chmod(0o755)
    doc = manifest_doc(run_root, ["x"])
    doc["roots"][0]["command"] = [str(local_python), str(run_root / "unit.py")]
    pin_roots(doc)
    assert validate(doc).roots[0].executable_sha256  # the correct pins are accepted
    del doc["roots"][0]["executable_sha256"]
    with pytest.raises(ManifestError, match="executable_sha256 must be the 64-character"):
        validate(doc)
    doc = manifest_doc(run_root, ["x"])
    doc["roots"][0]["command"] = [str(local_python), str(run_root / "unit.py")]
    pin_roots(doc)
    doc["roots"][0]["executable_sha256"] = "0" * 64
    with pytest.raises(ManifestError, match="does not match the on-disk executable"):
        validate(doc)


def test_b5_unit_child_does_not_inherit_the_repository_on_pythonpath(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    script = run_root / "probe.py"
    script.write_text(
        "import pathlib, sys\n"
        "hits=[p for p in sys.path if p and (pathlib.Path(p)/'r1'/'batch'/'manifest.py').exists()]\n"
        "pathlib.Path('reach.txt').write_text(repr(hits))\n"
    )
    doc = manifest_doc(run_root, ["x"], kind="local")
    doc["roots"][0]["command"] = ["python3", str(script)]
    pin_roots(doc)
    manifest = validate(doc)
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    monitor = Monitor(manifest, SubprocessAdapter(), ledger, owner="p", host="h")
    monitor.run_once()
    key, name = unit_for(monitor, "x")
    out = run_root / name / "reach.txt"
    deadline = time.time() + 20
    while time.time() < deadline and not out.exists():
        time.sleep(0.05)
    assert out.exists(), "unit child did not run"
    assert str(Path(__file__).resolve().parents[2]) not in out.read_text()


# --------------------------------------------------------------------- B6
def test_b6_cancel_ignores_a_unit_writable_status_pid(tmp_path: Path):
    foreign = subprocess.Popen(["sleep", "30"], start_new_session=True)
    try:
        run_dir = tmp_path / "unit"
        run_dir.mkdir()
        atomic_write_json(
            run_dir / "status.json",
            {
                "schema": "r1.batch.status/v1",
                "state": "running",
                "token": "tok",
                "pid": foreign.pid,
            },
        )
        assert SubprocessAdapter().cancel("n", run_dir, "tok") is False
        time.sleep(0.2)
        assert foreign.poll() is None
    finally:
        if foreign.poll() is None:
            foreign.kill()


def test_b6_cancel_requires_the_launch_record_token(tmp_path: Path):
    adapter = SubprocessAdapter(python=sys.executable)
    run_dir = tmp_path / "run" / "victim"
    adapter.submit("victim", "key", [sys.executable, "-c", "import time; time.sleep(30)"], run_dir, "token-v")
    assert adapter.cancel("victim", run_dir, "wrong-token") is False
    assert adapter.cancel("victim", run_dir, "token-v") is True


def test_b4_scan_duplicates_flags_an_unreachable_earlier_attempt(tmp_path: Path):
    monitor, adapter, ledger, _ = build(tmp_path, ["a"])
    key, name1 = unit_for(monitor, "a", 1)
    monitor.run_once()
    # Force the unit to attempt 2 through the normal retry path.
    _advance_status(adapter, monitor, "a", "failed", None, infrastructure_reason="infrastructure_node")
    adapter.submit = lambda *a, **kw: (_ for _ in ()).throw(AssertionError("must not resubmit"))
    ledger.acquire("test", "host")
    ledger.record_terminal(key, None, {"state": "absent", "adapter_verified": True})
    ledger.record_retry(key, "infrastructure_lost_ack")
    # A retry only advances the attempt after the earlier one is terminal.
    ledger.begin_attempt(key, "a", ["python3", "-c", "print('unit')"])
    assert ledger.state()["units"][key]["attempt"] == 2
    ledger.release()

    class UnreachableEarlier(SyntheticAdapter):
        def status(self, name, run_dir):
            if name.endswith("-a01"):
                return __import__("r1.batch.adapter", fromlist=["RemoteStatus"]).RemoteStatus(
                    name, "unreachable", detail="ssh down"
                )
            return super().status(name, run_dir)

    monitor.adapter = UnreachableEarlier(tmp_path / "sched")
    found = monitor.scan_duplicates()
    assert found and found[0][1] == name1 and found[0][2] == "unreachable"


# ------------------------------------------------------------------ M1 / M3
def test_m1_a_conflicting_second_receipt_halts_the_stage(tmp_path: Path):
    ledger = Ledger(tmp_path / "ledger")
    ledger.acquire("worker", "host")
    ledger.begin_attempt("k", "r", ["true"])
    ledger.record_submitted("k", "name", "id")
    ledger.record_terminal("k", 0, {"adapter_verified": True})
    ledger.record_receipt("k", True, [], {"value": 1, "verified_utc": "t1"})
    assert ledger.state()["units"]["k"]["state"] == "verified"
    # An identical replay is a no-op; a different receipt freezes.
    ledger.record_receipt("k", True, [], {"value": 1, "verified_utc": "t2"})
    assert ledger.frozen() is None
    ledger.record_receipt("k", False, ["conflict"], {"value": 2})
    assert ledger.frozen() and "conflicting receipt" in ledger.frozen()["reason"]
    assert ledger.state()["counters"]["verified"] == 1


def test_m3_a_scientific_failure_is_retained_without_a_stage_freeze(tmp_path: Path):
    monitor, adapter, ledger, _ = build(tmp_path, ["a", "b"], retry_allow=("infrastructure_node",))
    monitor.run_once()
    _advance_status(adapter, monitor, "a", "failed", 1)
    monitor.run_once()
    key, _ = unit_for(monitor, "a")
    assert ledger.frozen() is None
    unit = ledger.state()["units"][key]
    assert unit["state"] == "failed" and unit.get("scientific") is True
    assert unit.get("scientific_receipt", {}).get("adapter_verified") is True


def _events(ledger: Ledger) -> list[dict]:
    return [json.loads(line) for line in ledger.events_path.read_text().splitlines() if line.strip()]
