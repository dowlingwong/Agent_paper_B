"""Local -79 addendum 6 joint root-cause cross-port adversarial checks for D.3c.

Ports the -80 §4F attack patterns that apply to the D.3c release-bound guard
at ``compute-20261219-76-d3c-budget`` @ ``35a1975bc``:

* the dead-man persists STOP before release;
* admission fails closed without primary and fallback release callbacks;
* a projected cost that is NaN or negative is refused;
* fallback stalled at the shared bound (confirmed: false) leaves the unit
  unsettled, the poller alive and H covering the per-host bound;
* failure cleanup is bounded;
* the launch binding refuses a budget guard whose ledger was never reconciled.

Synthetic CPU-only tests: no D.3c launch, lease, campaign, model call or
protected read.
"""
from __future__ import annotations

import json
import tempfile
import time
import unittest
from pathlib import Path

from r1.c3 import d3c_budget as B
from r1.c3 import d3c_launch_binding as L


class FakeClock:
    def __init__(self, value=1000.0):
        self.value = float(value)

    def __call__(self):
        return self.value


class JointCrossPortAdversarialTests(unittest.TestCase):
    HOSTS = L.D3CLeaseLaunchBinding.HOSTS

    def _binding(self, *, timeout_s=0.05, primary_sleep=0.0, fallback_sleep=0.0,
                 require_reconciled=True, reconcile=True):
        guard = B.D3CBudgetGuard(
            deadman_primary_release=lambda unit, reason: {"released": True},
            deadman_fallback_release=lambda unit, reason: {"released": True},
            clock=FakeClock(), deadman_poll_interval_s=0.01,
            require_reconciled_ledger=require_reconciled)
        if reconcile:
            guard.reconcile_ledger([{"attempt_id": "prior", "actual_gpu_h": 0.0}])

        def primary():
            time.sleep(primary_sleep)
            return {"released": True}

        def fallback():
            time.sleep(fallback_sleep)
            return {"released": True}

        binding = L.D3CLeaseLaunchBinding(
            unit_id="u", budget=guard,
            acquire={h: (lambda: None) for h in self.HOSTS},
            release_primary={h: primary for h in self.HOSTS},
            release_fallback={h: fallback for h in self.HOSTS},
            clock=FakeClock(), release_timeout_s=timeout_s)
        return binding, guard

    def test_deadman_persists_stop_before_release(self):
        with tempfile.TemporaryDirectory() as td:
            state_path = Path(td) / "budget.json"
            seen_stopped = []

            def primary(unit_id, reason):
                seen_stopped.append(
                    bool(json.loads(state_path.read_text()).get("stopped")))
                return {"released": True}

            guard = B.D3CBudgetGuard(
                state_path,
                deadman_primary_release=primary,
                deadman_fallback_release=lambda unit_id, reason: {"released": True},
                clock=FakeClock(), deadman_poll_interval_s=0.01)
            guard.admit("u", list(self.HOSTS), 1000.0)
            try:
                snapshot = guard.deadman.check(1006.0)
                self.assertTrue(snapshot["released"])
                self.assertTrue(seen_stopped and seen_stopped[0] is True,
                                "STOP was not persisted before dead-man release")
                self.assertTrue(json.loads(state_path.read_text())["stopped"])
            finally:
                if guard.deadman is not None:
                    guard.deadman.stop()

    def test_admission_fails_closed_without_both_release_callbacks(self):
        for guard in (
            B.D3CBudgetGuard(),
            B.D3CBudgetGuard(deadman_primary_release=lambda unit, reason: {"released": True}),
            B.D3CBudgetGuard(deadman_fallback_release=lambda unit, reason: {"released": True}),
        ):
            with self.subTest(guard=guard):
                self.assertFalse(guard.can_admit(0.5)["admit"])
                with self.assertRaises(B.BudgetStop):
                    guard.admit("u", list(self.HOSTS), 1000.0, projected_gpu_h=0.5)

    def test_admission_refuses_nan_and_negative_projected_cost(self):
        for value in (float("nan"), float("inf"), -0.5):
            guard = B.D3CBudgetGuard(
                deadman_primary_release=lambda unit, reason: {"released": True},
                deadman_fallback_release=lambda unit, reason: {"released": True},
                require_reconciled_ledger=True)
            guard.reconcile_ledger([{"attempt_id": "prior", "actual_gpu_h": 0.0}])
            with self.subTest(value=value):
                self.assertFalse(guard.can_admit(value)["admit"])
                with self.assertRaises(B.BudgetStop):
                    guard.admit("u", list(self.HOSTS), 1000.0, projected_gpu_h=value)

    def test_fallback_stalled_at_bound_keeps_poller_alive_and_unit_unsettled(self):
        timeout_s = 0.05
        binding, guard = self._binding(
            timeout_s=timeout_s, primary_sleep=0.20, fallback_sleep=0.20)
        binding.acquire_and_admit(projected_gpu_h=0.5, now=1000.0)
        try:
            started = time.monotonic()
            result = binding.release_and_settle(
                status="complete", actual_card_seconds=10.0, outcome=0.0)
            elapsed = time.monotonic() - started
            self.assertLessEqual(elapsed, timeout_s + 0.04, elapsed)
            self.assertTrue(all(
                host.get("fallback_stalled_at_bound") is True
                and host.get("confirmed") is False
                for host in result["hosts"].values()))
            self.assertFalse(result["released"])
            self.assertIsNone(result["settled"])
            self.assertTrue(result["poller_alive"])
            self.assertTrue(guard.deadman.armed)
            self.assertIsNotNone(guard.state["active"])
            self.assertAlmostEqual(guard.state["outstanding_reserved_gpu_h"],
                                   B.U_MAX_GPU_H)
            self.assertAlmostEqual(B.H_GPU_H, 2 * 60.0 / 3600.0)
            self.assertLessEqual(
                B.DETECTION_LATENCY_S + B.MAX_POLL_INTERVAL_S
                + binding.release_timeout_s, 60.0)
        finally:
            if guard.deadman is not None:
                guard.deadman.stop()

    def test_failure_cleanup_is_bounded(self):
        timeout_s = 0.05
        guard = B.D3CBudgetGuard(
            deadman_primary_release=lambda unit, reason: {"released": True},
            deadman_fallback_release=lambda unit, reason: {"released": True},
            clock=FakeClock(), deadman_poll_interval_s=0.01,
            require_reconciled_ledger=True)
        guard.reconcile_ledger([{"attempt_id": "prior", "actual_gpu_h": 0.0}])

        def fail_second():
            raise RuntimeError("second lease refused")

        def slow_release():
            time.sleep(0.20)
            return {"released": True}

        binding = L.D3CLeaseLaunchBinding(
            unit_id="u", budget=guard,
            acquire={self.HOSTS[0]: (lambda: None), self.HOSTS[1]: fail_second},
            release_primary={h: slow_release for h in self.HOSTS},
            release_fallback={h: slow_release for h in self.HOSTS},
            clock=FakeClock(), release_timeout_s=timeout_s)
        started = time.monotonic()
        with self.assertRaises(RuntimeError):
            binding.acquire_and_admit(projected_gpu_h=0.5, now=1000.0)
        elapsed = time.monotonic() - started
        self.assertLessEqual(elapsed, timeout_s + 0.04, elapsed)
        abort = binding.last_abort_result
        self.assertIsNotNone(abort)
        self.assertFalse(abort["released"])
        self.assertIsNone(abort["settled"])
        self.assertTrue(abort["poller_alive"])
        self.assertIsNotNone(guard.state["active"])
        self.assertIsNotNone(guard.deadman)
        self.assertTrue(guard.deadman.armed)
        try:
            binding.release_primary = {
                h: (lambda: {"released": True}) for h in self.HOSTS}
            binding.release_fallback = {
                h: (lambda: {"released": True}) for h in self.HOSTS}
            done = binding.release_and_settle(status="admission_failed", actual_card_seconds=0.0)
            self.assertTrue(done["released"])
            self.assertIsNone(guard.state["active"])
            self.assertIsNone(guard.deadman)
        finally:
            if guard.deadman is not None:
                guard.deadman.stop()

    def test_launch_binding_refuses_unreconciled_ledger(self):
        try:
            binding, guard = self._binding(
                require_reconciled=False, reconcile=False)
            binding.acquire_and_admit(projected_gpu_h=0.5, now=1000.0)
        except (B.BudgetStop, L.D3CLaunchBindingError):
            return
        else:
            if guard.deadman is not None:
                guard.deadman.stop()
            self.fail("launch binding admitted with an unreconciled default ledger")


if __name__ == "__main__":
    unittest.main()
