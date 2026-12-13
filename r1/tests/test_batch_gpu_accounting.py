"""I3 GPU accounting: whole-session device time in the wrapper and host probe.

No real card is touched.  The nvidia-smi/ps samplers are injected so driver-only
children, grandchildren that hold the card, and absent card membership are all
reproducible on this host.

Real-card host check (engineering run, not part of this suite):

    BATCH_GPU_HOURS= python -m r1.batch.wrapper --run-dir /tmp/unit \\
        --name bdeadbeef-unit-a01 --unit-key unit --token tok \\
        --gpu-uuid "$UUID" -- python trainer.py
    # While it runs, compare status.json charge.gpu_hours with:
    nvidia-smi --query-compute-apps=gpu_uuid,pid --format=csv,noheader,nounits
    ps -A -o pid=,pgid=,sid=

The wrapper's figure is the admitted card's device time for the whole child
session; the monitor's host probe is the independent lower bound.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

from r1.batch import charge, wrapper


class _FakeClock:
    def __init__(self) -> None:
        self.value = 0.0

    def __call__(self) -> float:
        return self.value

    def advance(self, seconds: float) -> None:
        self.value += seconds


class _FakeChild:
    """A child that stays alive for ``ticks`` sampled intervals, then exits."""

    def __init__(self, clock: _FakeClock, ticks: int, interval: float, code: int = 0) -> None:
        self.clock = clock
        self.ticks = ticks
        self.interval = interval
        self.code = code
        self.waits = 0

    def wait(self, timeout: float | None = None) -> int:
        self.waits += 1
        if self.ticks <= 0:
            return self.code
        self.ticks -= 1
        self.clock.advance(self.interval)
        raise subprocess.TimeoutExpired("fake-child", timeout)


def _wait(child, *, app_pids, member_pids, clock, interval=5.0):
    return wrapper._wait_with_gpu_accounting(
        child,
        "GPU-1",
        100,
        100,
        app_pids=app_pids,
        member_pids=member_pids,
        clock=clock,
        interval=interval,
    )


def test_wrapper_counts_a_driver_only_child():
    clock = _FakeClock()
    child = _FakeChild(clock, 4, 5.0)
    code, seconds = _wait(
        child,
        app_pids=lambda _uuid: {100},
        member_pids=lambda _sid, _pgid: {100},
        clock=clock,
    )
    assert code == 0
    assert seconds == 20.0


def test_wrapper_counts_a_grandchild_holding_the_card():
    clock = _FakeClock()
    child = _FakeChild(clock, 4, 5.0)
    code, seconds = _wait(
        child,
        # The driver (100) is not on the card; its grandchild trainer (200) is.
        app_pids=lambda _uuid: {200},
        member_pids=lambda _sid, _pgid: {100, 200},
        clock=clock,
    )
    assert code == 0
    assert seconds == 20.0


def test_wrapper_counts_the_first_observed_interval():
    """I3: the terminal wrapper must not lose the interval before its first sample."""
    clock = _FakeClock()
    child = _FakeChild(clock, 4, 5.0)
    calls = {"n": 0}

    def apps(_uuid):
        calls["n"] += 1
        # torch/trainer is still importing at the pre-loop sample; it holds the
        # card by the end of the first interval.
        return set() if calls["n"] == 1 else {100}

    code, seconds = _wait(
        child,
        app_pids=apps,
        member_pids=lambda _sid, _pgid: {100},
        clock=clock,
    )
    assert code == 0
    assert seconds == 20.0


def test_wrapper_counts_no_gpu_without_card_membership():
    clock = _FakeClock()
    child = _FakeChild(clock, 4, 5.0)
    code, seconds = _wait(
        child,
        app_pids=lambda _uuid: {999},
        member_pids=lambda _sid, _pgid: {100, 200},
        clock=clock,
    )
    assert code == 0
    assert seconds == 0.0


def test_wrapper_reports_measured_session_gpu_hours(tmp_path: Path, monkeypatch):
    run_dir = tmp_path / "unit"
    run_dir.mkdir()
    script = tmp_path / "sleep.py"
    script.write_text("import time\ntime.sleep(0.4)\n")
    monkeypatch.delenv("BATCH_GPU_HOURS", raising=False)
    monkeypatch.setattr(wrapper, "GPU_SAMPLE_INTERVAL_S", 0.02)
    monkeypatch.setattr(wrapper, "_compute_app_pids", lambda _uuid: {4242})
    monkeypatch.setattr(wrapper, "_session_member_pids", lambda _sid, _pgid: {4242})
    rc = wrapper.main(
        [
            "--run-dir",
            str(run_dir),
            "--name",
            "b" + "a" * 8 + "-gpu-a01",
            "--unit-key",
            "gpu",
            "--token",
            "tok",
            "--gpu-uuid",
            "GPU-test",
            "--",
            sys.executable,
            str(script),
        ]
    )
    assert rc == 0
    record = json.loads((run_dir / "status.json").read_text())
    assert record["charge"]["gpu_hours"] > 0.0
    assert record["charge"]["gpu_hours_source"] == "nvidia_smi_session"
    assert record["child_sid"] is not None
    assert record["child_pgid"] is not None


def test_wrapper_explicit_gpu_hours_override_wins(tmp_path: Path, monkeypatch):
    run_dir = tmp_path / "unit"
    run_dir.mkdir()
    monkeypatch.setenv("BATCH_GPU_HOURS", "1.25")

    def _must_not_sample(*_args, **_kwargs):
        raise AssertionError("BATCH_GPU_HOURS must suppress session sampling")

    monkeypatch.setattr(wrapper, "_wait_with_gpu_accounting", _must_not_sample)
    rc = wrapper.main(
        [
            "--run-dir",
            str(run_dir),
            "--name",
            "b" + "a" * 8 + "-override-a01",
            "--unit-key",
            "override",
            "--token",
            "tok",
            "--gpu-uuid",
            "GPU-test",
            "--",
            sys.executable,
            "-c",
            "pass",
        ]
    )
    assert rc == 0
    record = json.loads((run_dir / "status.json").read_text())
    assert record["charge"]["gpu_hours"] == 1.25
    assert record["charge"]["gpu_hours_source"] == "env_override"


class _FakeRunner:
    """Minimal ps/nvidia-smi output for the host charge probe."""

    def __init__(
        self,
        *,
        members: set[int] | None = None,
        apps: list[tuple[str, int]] | None = None,
    ) -> None:
        self.members = members or set()
        self.apps = apps or []
        self.calls: list[list[str]] = []

    def __call__(self, argv: list[str]) -> subprocess.CompletedProcess:
        self.calls.append(list(argv))
        if argv and argv[0] == "ps" and "-p" in argv:
            return subprocess.CompletedProcess(argv, 0, "100.0 10.0 100 100\n", "")
        if argv and argv[0] == "ps" and "-A" in argv:
            rows = "".join(f"{pid} 100 100\n" for pid in sorted(self.members))
            return subprocess.CompletedProcess(argv, 0, rows, "")
        if argv and argv[0] == "nvidia-smi":
            rows = "".join(f"{uuid}, {pid}, 100\n" for uuid, pid in self.apps)
            return subprocess.CompletedProcess(argv, 0, rows, "")
        return subprocess.CompletedProcess(argv, 0, "", "")


def _probe(runner: _FakeRunner, clock: _FakeClock):
    return charge.host_charge_probe(runner, monotonic=clock)


def test_host_charge_probe_credits_a_driver_only_child():
    clock = _FakeClock()
    runner = _FakeRunner(members={100}, apps=[("GPU-1", 100)])
    probe = _probe(runner, clock)
    unit = {"key": "u", "attempt": 1, "gpu_uuid": "GPU-1"}
    status = SimpleNamespace(child_pid=100, child_sid=None, child_pgid=None)
    first = probe(unit, status)
    assert first is not None and first["gpu_hours"] == 0.0
    clock.advance(10.0)
    second = probe(unit, status)
    assert second is not None and second["gpu_hours"] == round(10.0 / 3600.0, 6)
    clock.advance(10.0)
    third = probe(unit, status)
    # Accumulated, not a one-shot elapsed-time return.
    assert third is not None and third["gpu_hours"] == round(20.0 / 3600.0, 6)


def test_host_charge_probe_credits_a_grandchild_holding_the_card():
    clock = _FakeClock()
    # The direct child (100) is not on the card; the grandchild (200) is.
    runner = _FakeRunner(members={100, 200}, apps=[("GPU-1", 200)])
    probe = _probe(runner, clock)
    unit = {"key": "u", "attempt": 1, "gpu_uuid": "GPU-1"}
    status = SimpleNamespace(child_pid=100, child_sid=None, child_pgid=None)
    probe(unit, status)
    clock.advance(10.0)
    sample = probe(unit, status)
    assert sample is not None and sample["gpu_hours"] == round(10.0 / 3600.0, 6)


def test_host_charge_probe_credits_no_gpu_without_membership():
    clock = _FakeClock()
    runner = _FakeRunner(members={100, 200}, apps=[("GPU-1", 999)])
    probe = _probe(runner, clock)
    unit = {"key": "u", "attempt": 1, "gpu_uuid": "GPU-1"}
    status = SimpleNamespace(child_pid=100, child_sid=None, child_pgid=None)
    probe(unit, status)
    clock.advance(10.0)
    sample = probe(unit, status)
    assert sample is not None and sample["gpu_hours"] == 0.0


def test_charge_marks_a_failed_probe_as_no_sample():
    charge = wrapper._charge(0.0, gpu_seconds=None, gpu_admitted=True)
    assert charge["gpu_hours_source"] == "no_sample"
    assert charge["gpu_hours"] == 0.0
    assert wrapper._charge(0.0, gpu_seconds=None, gpu_admitted=False)["gpu_hours_source"] == "not_admitted"


def test_charge_treats_a_measured_zero_on_an_admitted_card_as_no_sample():
    """C2: a card unit whose whole-session sample sees no membership is unmeasured."""
    charge = wrapper._charge(0.0, gpu_seconds=0.0, gpu_admitted=True)
    assert charge["gpu_hours"] == 0.0
    assert charge["gpu_hours_source"] == "no_sample"


def test_wrapper_measured_zero_is_no_sample_for_a_card_unit(tmp_path: Path, monkeypatch):
    """C2: the wrapper's measured-zero path must reach the monitor as no_sample."""
    run_dir = tmp_path / "unit"
    run_dir.mkdir()
    script = tmp_path / "sleep.py"
    script.write_text("import time\ntime.sleep(0.25)\n")
    monkeypatch.delenv("BATCH_GPU_HOURS", raising=False)
    monkeypatch.setattr(wrapper, "GPU_SAMPLE_INTERVAL_S", 0.02)
    monkeypatch.setattr(wrapper, "_compute_app_pids", lambda _uuid: {999})
    monkeypatch.setattr(wrapper, "_session_member_pids", lambda _sid, _pgid: {4242})
    rc = wrapper.main(
        [
            "--run-dir",
            str(run_dir),
            "--name",
            "b" + "b" * 8 + "-gpu-a01",
            "--unit-key",
            "gpu",
            "--token",
            "tok",
            "--gpu-uuid",
            "GPU-test",
            "--",
            sys.executable,
            str(script),
        ]
    )
    assert rc == 0
    record = json.loads((run_dir / "status.json").read_text())
    assert record["charge"]["gpu_hours"] == 0.0
    assert record["charge"]["gpu_hours_source"] == "no_sample"


def test_wait_returns_none_when_no_card_sample_succeeds():
    clock = _FakeClock()
    child = _FakeChild(clock, 2, 5.0)
    child.pid = 100
    code, seconds = _wait(
        child,
        app_pids=lambda _uuid: None,
        member_pids=lambda _sid, _pgid: {100},
        clock=clock,
    )
    assert code == 0
    assert seconds is None


def test_wait_falls_back_to_the_direct_child_when_member_probe_fails():
    clock = _FakeClock()
    child = _FakeChild(clock, 2, 5.0)
    child.pid = 100
    code, seconds = _wait(
        child,
        app_pids=lambda _uuid: {100},
        member_pids=lambda _sid, _pgid: None,
        clock=clock,
    )
    assert code == 0
    assert seconds == 10.0


def test_unit_on_card_is_unknown_when_the_app_probe_fails():
    assert wrapper._unit_on_card(
        "GPU-1", 100, 100, child_pid=100,
        app_pids=lambda _uuid: None, member_pids=lambda _sid, _pgid: {100},
    ) is None


def test_compute_app_pids_returns_none_when_the_probe_fails(monkeypatch):
    """A failed nvidia-smi is unknown, not an empty card (delta minor 1)."""
    def _raise(*_args, **_kwargs):
        raise OSError("nvidia-smi unavailable")

    monkeypatch.setattr(wrapper.subprocess, "run", _raise)
    assert wrapper._compute_app_pids("GPU-1") is None

    monkeypatch.setattr(
        wrapper.subprocess,
        "run",
        lambda argv, **_kwargs: subprocess.CompletedProcess(argv, 1, "", "driver error"),
    )
    assert wrapper._compute_app_pids("GPU-1") is None

    monkeypatch.setattr(
        wrapper.subprocess,
        "run",
        lambda argv, **_kwargs: subprocess.CompletedProcess(argv, 0, "GPU-1, 4242\n", ""),
    )
    assert wrapper._compute_app_pids("GPU-1") == {4242}
