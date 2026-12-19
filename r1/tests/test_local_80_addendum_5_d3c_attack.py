"""Local -80 addendum 5 adversarial checks for the D.3c 06f05ba7d delta.

Tier-2 CPU-only tests: no launch, lease, GPU, campaign, model or protected read.
Covers the three re-checked blockers and the card's additional attacks:
- D3C-R8-1 host hard limit binding, pre-wrapped sidecar argv, and the production
  worker/audit spawn path that starts a new session;
- D3C-R8-2 fresh empty ledger external reconciliation variants;
- D3C-R8-3 failed-admit unconfirmed release persistence through reload.
"""
from __future__ import annotations

import importlib.util
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from r1.c3 import d3c_budget as B
from r1.c3 import d3c_launch_binding as L

REPO = Path(__file__).resolve().parents[2]


class FakeClock:
    def __init__(self, value: float = 1000.0):
        self.value = float(value)

    def __call__(self) -> float:
        return self.value


def _ok(unit_id: str, reason: str):
    return {"released": True}


def _guard(*args, **kwargs):
    kwargs.setdefault("deadman_primary_release", _ok)
    kwargs.setdefault("deadman_fallback_release", _ok)
    return B.D3CBudgetGuard(*args, **kwargs)


def _prod_test_module():
    path = Path(__file__).with_name("test_d3c_production.py")
    spec = importlib.util.spec_from_file_location("_local_tprod_add5", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_runtime_requires_host_limit_and_refuses_bare_prewrapped_sidecar(tmp_path):
    tp = _prod_test_module()
    world = tp._world(tmp_path)
    spec, runtime = world["spec"], world["runtime"]
    tp.PX.validate_production_runtime_files(spec, runtime)
    missing = json.loads(json.dumps(runtime))
    missing.pop("host_hard_limit")
    with pytest.raises(tp.PX.ProductionStop, match="host_hard_limit"):
        tp.PX.validate_production_runtime_files(spec, missing)
    for bad_config in (
            None, [], {"implementation": "timeout"},
            {"implementation": "timeout", "seconds_per_host": 1.0},
            {"implementation": "bash", "seconds_per_host": B.HOST_HARD_LIMIT_S},
            {"implementation": "timeout", "seconds_per_host": float("nan")},
            {"implementation": "timeout", "seconds_per_host": B.HOST_HARD_LIMIT_S,
             "extra": True}):
        bad = json.loads(json.dumps(runtime))
        bad["host_hard_limit"] = bad_config
        with pytest.raises(tp.PX.ProductionStop, match="host_hard_limit"):
            tp.PX.validate_production_runtime_files(spec, bad)
    bare = json.loads(json.dumps(runtime))
    bare["sidecar_command"] = ["timeout", "-k", "30s", "8440.211s", *runtime["sidecar_command"]]
    bare["pinned_argv"]["sidecar"] = list(bare["sidecar_command"])
    bare["argv_argument_kinds"]["sidecar"] = ["literal", "literal", "literal", "literal", "file", "file"]
    with pytest.raises(tp.PX.ProductionStop, match="bare launcher argv"):
        tp.PX.validate_production_runtime_files(spec, bare)


def test_production_worker_and_audit_spawn_paths_use_working_copy_runner():
    text = (REPO / "r1/c3/d3c_production.py").read_text(encoding="utf-8")
    assert "class TimedRunner(runner_mod.WorkingCopyRunner):" in text
    assert "base = runner_mod.WorkingCopyRunner(spec_obj, tree, runs_root, frozen_pin=pin)" in text


def test_host_hard_limit_timeout_does_not_reach_new_session_worker(tmp_path, monkeypatch):
    child_pid_path = tmp_path / "new-session.pid"
    script = (
        "import os, subprocess, sys, time\n"
        "from pathlib import Path\n"
        "child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'],"
        " start_new_session=True)\n"
        f"Path({str(child_pid_path)!r}).write_text(str(child.pid), encoding='utf-8')\n"
        "time.sleep(30)\n"
    )
    monkeypatch.setattr(B, "HOST_HARD_LIMIT_S", 1.0)
    argv = B.host_hard_limit_argv([sys.executable, "-c", script])
    try:
        subprocess.run(argv, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
        deadline = time.monotonic() + 2.0
        while not child_pid_path.is_file() and time.monotonic() < deadline:
            time.sleep(0.02)
        assert child_pid_path.is_file(), "test parent did not spawn the new-session child"
        pid = int(child_pid_path.read_text(encoding="utf-8"))
        time.sleep(0.2)
        try:
            os.kill(pid, 0)
            alive = True
        except ProcessLookupError:
            alive = False
        assert not alive, (
            "the host hard-limit timeout killed the driver but left a new-session "
            "worker/audit child alive (the harness WorkingCopyRunner uses "
            "start_new_session=True), so the GPU process is not bounded on the host")
    finally:
        if child_pid_path.is_file():
            pid = int(child_pid_path.read_text(encoding="utf-8"))
            try:
                os.kill(pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass


def test_fresh_empty_ledger_requires_matching_external_zero_records(tmp_path):
    def fresh():
        return _guard(require_reconciled_ledger=True, require_external_sources=True,
                      clock=FakeClock(), deadman_poll_interval_s=0.01)

    g = fresh()
    assert not g.reconcile_ledger([])["reconciled"]
    assert not g.reconcile_ledger([], scheduler_actual_gpu_h=0.0)["reconciled"]
    assert not g.reconcile_ledger([], lease_actual_gpu_h=0.0)["reconciled"]
    assert not g.reconcile_ledger([], scheduler_actual_gpu_h=0.0,
                                  lease_actual_gpu_h=1e-3)["reconciled"]
    assert not g.reconcile_ledger([], scheduler_actual_gpu_h=float("nan"),
                                  lease_actual_gpu_h=0.0)["reconciled"]
    assert not g.reconcile_ledger([], scheduler_actual_gpu_h=0.0,
                                  lease_actual_gpu_h=-1.0)["reconciled"]
    assert not g.can_admit()["admit"]

    bad_root = tmp_path / "attempts"
    (bad_root / "a1").mkdir(parents=True)
    g_bad = fresh()
    rec = g_bad.reconcile_attempt_directories([bad_root], scheduler_actual_gpu_h=0.0,
                                              lease_actual_gpu_h=0.0)
    assert not rec["reconciled"]
    assert not g_bad.can_admit()["admit"]

    empty_root = tmp_path / "empty-attempts"
    empty_root.mkdir()
    g_ok = fresh()
    rec = g_ok.reconcile_attempt_directories([empty_root], scheduler_actual_gpu_h=0.0,
                                             lease_actual_gpu_h=0.0)
    assert rec["reconciled"] is True
    assert g_ok.can_admit()["admit"] is True


def test_failed_admit_unconfirmed_release_reload_stays_active_and_stopped(tmp_path):
    state_path = tmp_path / "budget.json"
    guard = _guard(state_path, require_reconciled_ledger=True, require_external_sources=True,
                   clock=FakeClock(), deadman_poll_interval_s=0.01)
    assert guard.reconcile_ledger([{"attempt_id": "prior", "actual_gpu_h": 0.0}],
                                  scheduler_actual_gpu_h=0.0,
                                  lease_actual_gpu_h=0.0)["reconciled"] is True

    def fail_second():
        raise RuntimeError("second host acquisition refused")

    def stalled_release():
        return {"released": False}

    hosts = L.D3CLeaseLaunchBinding.HOSTS
    binding = L.D3CLeaseLaunchBinding(
        unit_id="u", budget=guard,
        acquire={hosts[0]: (lambda: None), hosts[1]: fail_second},
        release_primary={h: stalled_release for h in hosts},
        release_fallback={h: stalled_release for h in hosts},
        clock=FakeClock(), release_timeout_s=0.05)
    try:
        with pytest.raises(RuntimeError):
            binding.acquire_and_admit(projected_gpu_h=0.5, now=1000.0)
        assert binding.last_abort_result is not None
        assert binding.last_abort_result.get("settled") is None
        # Simulate process loss after the unconfirmed abort; durable state must keep
        # the unit active, stopped and charged to the hard bound.
        if guard.deadman is not None:
            guard.deadman.stop()
        reloaded = _guard(state_path, require_reconciled_ledger=True,
                          require_external_sources=True, clock=FakeClock(),
                          deadman_poll_interval_s=0.01)
        active = reloaded.state["active"]
        assert active is not None and active["unit_id"] == "u"
        assert active["release_unconfirmed"] is True
        assert reloaded.state["stopped"] is True
        assert reloaded.state["outstanding_reserved_gpu_h"] == pytest.approx(B.U_MAX_GPU_H)
        assert reloaded.accounting_spend_gpu_h == pytest.approx(B.HARD_CHARGE_BOUND_GPU_H)
        assert reloaded.can_admit()["admit"] is False
    finally:
        if guard.deadman is not None:
            guard.deadman.stop()
