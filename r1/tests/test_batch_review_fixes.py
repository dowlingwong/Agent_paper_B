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
from r1.batch.adapter import AdapterError, LostAck, SubprocessAdapter, SyntheticAdapter, TmuxAdapter
from r1.batch.ledger import Ledger
from r1.batch.manifest import ManifestError, validate
from r1.batch.monitor import Monitor

from test_batch_monitor import build, manifest_doc, pin_roots, unit_for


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
    pin_roots(doc)
    assert validate(doc).roots[0].command[0] == "python3"


# ------------------------------------------------------- round 4 (F1/F5 fixes)
def test_review_d_f1_relative_symlink_script_is_refused(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    foreign = tmp_path / "foreign.py"
    foreign.write_text("print('foreign')\n")
    (run_root / "evil.py").symlink_to(foreign)
    doc = manifest_doc(run_root, ["r1"])
    doc["roots"][0]["command"] = ["python3", "evil.py"]
    with pytest.raises(ManifestError):
        validate(doc)


def test_review_f_missing_script_is_refused_by_the_wrapper(tmp_path: Path):
    from r1.batch.wrapper import main as wrapper_main

    run_root = tmp_path / "run"
    run_root.mkdir()
    run_dir = run_root / "attempt"
    run_dir.mkdir()
    rc = wrapper_main(
        [
            "--run-dir",
            str(run_dir),
            "--name",
            "n",
            "--unit-key",
            "k",
            "--token",
            "t",
            "--",
            "python3",
            str(run_root / "missing.py"),
        ]
    )
    assert rc == 74


def test_review_f_planted_symlink_after_validation_is_refused(tmp_path: Path):
    from r1.batch.wrapper import main as wrapper_main

    run_root = tmp_path / "run"
    run_root.mkdir()
    script = run_root / "unit.py"
    script.write_text("print('ok')\n")
    doc = manifest_doc(run_root, ["r1"])
    doc["roots"][0]["command"] = ["python3", str(script)]
    validate(doc)
    foreign = tmp_path / "foreign.py"
    foreign.write_text("print('foreign')\n")
    script.unlink()
    script.symlink_to(foreign)
    run_dir = run_root / "attempt"
    run_dir.mkdir()
    rc = wrapper_main(
        ["--run-dir", str(run_dir), "--name", "n", "--unit-key", "k", "--token", "t", "--", "python3", str(script)]
    )
    assert rc == 74


def test_review_e_f1_absolute_symlink_in_the_attempt_dir_is_refused(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    attempt_dir = run_root / "bdeadbeef-0123456789ab-a01"
    attempt_dir.mkdir()
    foreign = tmp_path / "foreign.py"
    foreign.write_text("print('foreign')\n")
    (attempt_dir / "evil.py").symlink_to(foreign)
    doc = manifest_doc(run_root, ["r1"])
    doc["roots"][0]["command"] = ["python3", str(attempt_dir / "evil.py")]
    with pytest.raises(ManifestError):
        validate(doc)


def test_review_d_f1_foreign_executable_named_python3_is_refused(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('ok')\n")
    foreign_bin = tmp_path / "python3"
    foreign_bin.write_text("#!/bin/sh\nexit 0\n")
    foreign_bin.chmod(0o755)
    doc = manifest_doc(run_root, ["r1"])
    doc["roots"][0]["command"] = [str(foreign_bin), "unit.py"]
    with pytest.raises(ManifestError):
        validate(doc)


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
    def submit(self, name, unit_key, command, run_dir, token, **kwargs):
        super().submit(name, unit_key, command, run_dir, token, **kwargs)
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


# ------------------------------------------------------------------- round 3
# Findings F1-F5 of a fresh round-3 review of the batch adapter.
ROUND3_INDIRECT_EXECUTORS = [
    ["awk", 'BEGIN{system("python3 /tmp/x.py")}'],
    ["awk", 'BEGIN{a="r1.";b="c3";system("python3 -m " a b)}'],
    ["ssh", "somehost", "bash -c 'python3 /tmp/x.py'"],
    ["env", "PYTHONPATH=/tmp", "python3", "unit.py"],
    ["xargs", "python3"],
    ["perl", "-e", "system('id')"],
]


@pytest.mark.parametrize("command", ROUND3_INDIRECT_EXECUTORS)
def test_review_c_f1_only_an_allowlisted_interpreter_with_a_stage_script(tmp_path: Path, command):
    run_root = tmp_path / "run"
    run_root.mkdir()
    doc = manifest_doc(run_root, ["r1"])
    doc["roots"][0]["command"] = command
    with pytest.raises(ManifestError):
        validate(doc)


def test_review_c_f1_module_is_refused_and_post_script_paths_are_data(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('ok')\n")
    doc = manifest_doc(run_root, ["r1"])
    doc["roots"][0]["command"] = ["python3", "-m", "r1.batch.demo"]
    with pytest.raises(ManifestError):
        validate(doc)
    doc["roots"][0]["command"] = ["python3", str(run_root / "unit.py"), str(run_root / "unit.py")]
    pin_roots(doc)
    parsed = validate(doc)
    # The first non-flag argument is the one script; later paths are its data
    # arguments and are not executed by the interpreter.
    assert parsed.roots[0].script_index == 1


def test_review_c_f2_dead_wrapper_without_child_pid_is_unknown_not_failed(tmp_path: Path):
    import subprocess

    dead = subprocess.Popen([sys.executable, "-c", "pass"])
    dead.wait()
    run_dir = tmp_path / "run" / "window"
    run_dir.mkdir(parents=True)
    (run_dir / "status.json").write_text(
        json.dumps(
            {
                "schema": "r1.batch.status/v1",
                "state": "running",
                "pid": dead.pid,
                "token": "token",
                "unit_key": "key",
                "remote_name": "name",
            }
        )
    )
    status = SubprocessAdapter(python=sys.executable).status("name", run_dir)
    assert status.state == "unknown"
    assert status.infrastructure_reason is None
    assert "child_pid" in (status.detail or "")


def test_review_c_f3_negative_reservations_are_refused(tmp_path: Path):
    from r1.batch.receipts import disk_admission

    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "unit.py").write_text("print('ok')\n")
    doc = manifest_doc(run_root, ["r1"])
    doc["roots"][0]["reserved_bytes"] = -(10 * 1024**3)
    with pytest.raises(ManifestError):
        validate(doc)
    doc["roots"][0]["reserved_bytes"] = 0
    doc["roots"][0]["peak_bytes"] = -1
    with pytest.raises(ManifestError):
        validate(doc)
    assert not disk_admission(1024**3, -(10 * 1024**3), 0).ok
    assert not disk_admission(1024**3, 0, -1).ok


def test_review_c_f4_two_distinct_lost_ack_roots_stop_the_second_retry(tmp_path: Path):
    monitor, adapter, ledger, _ = build(
        tmp_path, ["r1", "r2"], concurrency=2, retry_allow=["infrastructure_lost_ack"]
    )
    for root_id in ("r1", "r2"):
        key, _ = unit_for(monitor, root_id)
        ledger.acquire("test", "host")
        ledger.begin_attempt(key, root_id, ["python3", "-c", "print('unit')"])
        ledger.release()
    monitor.run_once()  # one absence proof each
    monitor.run_once()  # second proof -> terminal; r1 may retry, r2 must stop
    state = ledger.state()
    assert ledger.frozen() is not None
    assert set(state["infra_roots"]) == {"r1", "r2"}
    units = state["units"]
    key_r1, _ = unit_for(monitor, "r1")
    key_r2, _ = unit_for(monitor, "r2")
    # Exactly one of the two distinct roots may use its first retry; the other
    # is the second distinct infrastructure root, so it is refused and the
    # stage freezes.  Refill does not run through the freeze, so no launcher
    # starts.
    assert {units[key_r1]["state"], units[key_r2]["state"]} == {"retry_pending", "failed"}
    retries = [e for e in (json.loads(line) for line in ledger.events_path.read_text().splitlines() if line.strip()) if e.get("kind") == "retry"]
    assert len(retries) == 1
    assert units[retries[0]["unit"]]["state"] == "retry_pending"
    other = key_r1 if retries[0]["unit"] == key_r2 else key_r2
    assert units[other]["state"] == "failed" and units[other]["attempt"] == 1
    assert state["counters"]["retried"] == 1
    assert adapter.starts == 0


def test_review_c_f4_absence_checks_reset_on_a_new_attempt(tmp_path: Path):
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    ledger.acquire("test", None)
    ledger.begin_attempt("k", "r", ["true"])
    ledger.record_proved_absent("k", 1)
    ledger.record_proved_absent("k", 2)
    ledger.record_terminal("k", None, evidence={"state": "absent", "infrastructure_reason": "infrastructure_lost_ack"})
    ledger.begin_attempt("k", "r", ["true"])
    ledger.release()
    assert ledger.state()["units"]["k"]["absence_checks"] == []


def test_review_c_f5_gpu_memory_without_a_listed_app_is_foreign_held():
    def snap(used: int) -> gpu_mod.GpuSnapshot:
        return gpu_mod.GpuSnapshot(
            utc="2026-12-13T00:00:00Z",
            gpus=(
                {
                    "index": 0,
                    "uuid": "GPU-test",
                    "name": "NVIDIA",
                    "memory_total_mib": 24564,
                    "memory_used_mib": used,
                    "utilization_pct": 0,
                },
            ),
            apps=(),
        )

    with pytest.raises(gpu_mod.ProbeError):
        gpu_mod.assert_free(snap(500), "GPU-test")
    gpu_mod.assert_free(snap(20), "GPU-test")


def test_review_d_f5_listed_foreign_app_at_low_memory_is_refused():
    snap = gpu_mod.GpuSnapshot(
        utc="2026-12-13T00:00:00Z",
        gpus=(
            {
                "index": 0,
                "uuid": "GPU-test",
                "name": "NVIDIA",
                "memory_total_mib": 24564,
                "memory_used_mib": 20,
                "utilization_pct": 0,
            },
        ),
        apps=({"gpu_uuid": "GPU-test", "pid": 123, "used_memory_mib": 20},),
    )
    with pytest.raises(gpu_mod.ProbeError):
        gpu_mod.assert_free(snap, "GPU-test")


# ------------------------------------------------------------------- round 7 (G)
def _engineering_doc(run_root: Path, command, *, code_root: Path | None = None):
    host = {"kind": "local", "run_root": str(run_root)}
    if code_root is not None:
        host["code_root"] = str(code_root)
    doc = {
        "schema": "r1.batch.stage/v1",
        "stage_id": "batch-adapter-review-g",
        "stage_digest": "d" * 64,
        "authorization": {"authorized": True, "scope": "engineering"},
        "host": host,
        "roots": [{"root_id": "r1", "command": command, "reserved_bytes": 0, "peak_bytes": 0, "gpu_hours": 0.0}],
        "batch": {"size": 1, "concurrency": 1},
        "caps": {"max_units": 1, "gpu_hours": 1.0, "cpu_hours": 1.0, "money_cny": 0.0},
        "retry": {"allowlist": [], "max_per_unit": 1, "streak_limit": 2},
        "stop": {"max_consecutive_failures": 2},
        "accounting": {"require_independent_charge": False},
    }
    return pin_roots(doc)


def _run_real_monitor(tmp_path: Path, manifest):
    ledger = Ledger(tmp_path / "ledger", stale_after_s=0)
    adapter = SubprocessAdapter(python=sys.executable)
    monitor = Monitor(manifest, adapter, ledger, owner="review-g", host="host")
    for _ in range(8):
        monitor.run_once()
        time.sleep(0.05)
        if ledger.frozen() is not None:
            break
    return ledger, adapter


def _foreign_script(path: Path, sentinel: Path) -> None:
    path.write_text(
        "from pathlib import Path\n"
        f"Path({str(sentinel)!r}).write_text('foreign-ran')\n"
    )


def test_review_g_absent_script_is_refused_at_validation(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    with pytest.raises(ManifestError):
        validate(_engineering_doc(run_root, ["python3", str(run_root / "missing.py")]))


def test_review_g_valued_interpreter_flag_is_refused(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    (run_root / "decoy").write_text("")
    with pytest.raises(ManifestError):
        validate(_engineering_doc(run_root, ["python3", "-W", str(run_root / "decoy"), "payload"]))


def test_review_g_executable_symlink_planted_after_validation_is_refused(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    executable = run_root / "python3"
    executable.write_text("#!/bin/sh\nexit 0\n")
    script = run_root / "unit.py"
    script.write_text("print('unit')\n")
    sentinel = tmp_path / "sentinel.txt"
    foreign = tmp_path / "foreign.py"
    _foreign_script(foreign, sentinel)
    manifest = validate(_engineering_doc(run_root, [str(executable), str(script)]))
    executable.unlink()
    executable.symlink_to(foreign)
    ledger, adapter = _run_real_monitor(tmp_path, manifest)
    assert not sentinel.exists()
    unit = next(iter(ledger.state()["units"].values()), {})
    assert unit.get("state") != "verified"
    assert adapter.starts == 1


def test_review_g_hardlink_planted_after_validation_is_refused(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    script = run_root / "unit.py"
    script.write_text("print('unit')\n")
    sentinel = tmp_path / "sentinel.txt"
    foreign = tmp_path / "foreign.py"
    _foreign_script(foreign, sentinel)
    manifest = validate(_engineering_doc(run_root, ["python3", str(script)]))
    script.unlink()
    os.link(foreign, script)
    ledger, adapter = _run_real_monitor(tmp_path, manifest)
    assert not sentinel.exists()
    unit = next(iter(ledger.state()["units"].values()), {})
    assert unit.get("state") != "verified"


def test_review_g_code_root_parent_symlink_after_validation_is_refused(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    code_root = tmp_path / "code"
    (code_root / "sub").mkdir(parents=True)
    script = code_root / "sub" / "later.py"
    script.write_text("print('unit')\n")
    sentinel = tmp_path / "sentinel.txt"
    foreign_dir = tmp_path / "foreign_dir"
    foreign_dir.mkdir()
    _foreign_script(foreign_dir / "later.py", sentinel)
    manifest = validate(_engineering_doc(run_root, ["python3", str(script)], code_root=code_root))
    (code_root / "sub").rename(code_root / "sub-real")
    (code_root / "sub").symlink_to(foreign_dir, target_is_directory=True)
    ledger, adapter = _run_real_monitor(tmp_path, manifest)
    assert not sentinel.exists()
    unit = next(iter(ledger.state()["units"].values()), {})
    assert unit.get("state") != "verified"


def test_review_h1_executable_hardlink_or_replace_after_validation_is_refused(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    executable = run_root / "python3"
    executable.write_text("#!/bin/sh\nexit 0\n")
    script = run_root / "unit.py"
    script.write_text("print('unit')\n")
    sentinel = tmp_path / "sentinel.txt"
    foreign = tmp_path / "foreign_exec"
    foreign.write_text("#!/bin/sh\nprintf 'foreign' > " + str(sentinel) + "\n")
    manifest = validate(_engineering_doc(run_root, [str(executable), str(script)]))

    executable.unlink()
    os.link(foreign, executable)
    ledger, adapter = _run_real_monitor(tmp_path, manifest)
    assert adapter.starts == 1
    assert not sentinel.exists()
    assert next(iter(ledger.state()["units"].values()), {}).get("state") != "verified"

    exec_root = tmp_path / "run2"
    exec_root.mkdir()
    second = exec_root / "python3"
    second.write_text("#!/bin/sh\nexit 0\n")
    script2 = exec_root / "unit.py"
    script2.write_text("print('unit')\n")
    manifest2 = validate(_engineering_doc(exec_root, [str(second), str(script2)]))
    replacement = tmp_path / "foreign_replace"
    replacement.write_text("#!/bin/sh\nprintf 'foreign' > " + str(sentinel) + "\n")
    second.unlink()
    replacement.rename(second)
    ledger2, adapter2 = _run_real_monitor(tmp_path / "second", manifest2)
    assert adapter2.starts == 1
    assert not sentinel.exists()
    assert next(iter(ledger2.state()["units"].values()), {}).get("state") != "verified"


def test_review_h3_options_after_the_script_are_unit_data(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    script = run_root / "unit.py"
    script.write_text("print('unit')\n")
    doc = _engineering_doc(run_root, ["python3", str(script), "--config", "cfg.yaml", "-c", "payload"])
    parsed = validate(doc)
    assert parsed.roots[0].script_index == 1
    for form in (["python3", "-I", str(script)], ["python3", "--", str(script)]):
        doc["roots"][0]["command"] = form
        assert validate(doc).roots[0].script_index == 2
    # A valued flag before the script is still refused.
    doc["roots"][0]["command"] = ["python3", "-W", "decoy", str(script)]
    with pytest.raises(ManifestError):
        validate(doc)


def test_review_h2_adapter_refuses_roots_without_validation_digests(tmp_path: Path):
    run_root = tmp_path / "run"
    run_root.mkdir()
    executable = run_root / "python3"
    executable.write_text("#!/bin/sh\nexit 0\n")
    script = run_root / "unit.py"
    script.write_text("print('unit')\n")
    adapter = SubprocessAdapter(python=sys.executable)
    with pytest.raises(AdapterError):
        adapter.submit(
            "h2", "h2-key", [str(executable), str(script)], run_root / "h2", "tok",
            allowed_roots=(str(run_root),),
        )

    def _runner(_argv):  # pragma: no cover - must not run
        raise AssertionError("TmuxAdapter must refuse before starting a session")

    tmux = TmuxAdapter(_runner)
    with pytest.raises(AdapterError):
        tmux.submit(
            "h2-tmux", "h2-tmux-key", [str(executable), str(script)], run_root / "h2-tmux", "tok",
            allowed_roots=(str(run_root),),
        )
