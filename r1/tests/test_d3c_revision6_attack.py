"""Local -79 addendum 5 adversarial checks for the D.3c revision 6 launch integration."""
from __future__ import annotations

import time
import unittest

from r1.c3 import d3c_budget as B
from r1.c3 import d3c_launch_binding as L


class FakeClock:
    def __init__(self, value=1000.0):
        self.value = float(value)

    def __call__(self):
        return self.value


class Revision6LaunchBoundAdversarialTests(unittest.TestCase):
    def _binding(self, *, timeout_s, primary_sleep, fallback_sleep):
        guard = B.D3CBudgetGuard(
            deadman_primary_release=lambda unit, reason: {"released": True},
            deadman_fallback_release=lambda unit, reason: {"released": True},
            clock=FakeClock(), deadman_poll_interval_s=0.01,
            require_reconciled_ledger=True)
        guard.reconcile_ledger([{"attempt_id": "prior", "actual_gpu_h": 0.0}])

        def primary():
            time.sleep(primary_sleep)
            return {"released": True}

        def fallback():
            time.sleep(fallback_sleep)
            return {"released": True}

        binding = L.D3CLeaseLaunchBinding(
            unit_id="u", budget=guard,
            acquire={h: (lambda: None) for h in L.D3CLeaseLaunchBinding.HOSTS},
            release_primary={h: primary for h in L.D3CLeaseLaunchBinding.HOSTS},
            release_fallback={h: fallback for h in L.D3CLeaseLaunchBinding.HOSTS},
            clock=FakeClock(), release_timeout_s=timeout_s)
        binding.acquire_and_admit(projected_gpu_h=0.5, now=1000.0)
        return binding

    def test_stalled_primary_and_fallback_share_one_per_host_bound(self):
        # The configured release timeout bounds a host's release phase. A stalled
        # primary plus a stalled fallback must fit inside one bound per host.
        timeout_s = 0.05
        binding = self._binding(timeout_s=timeout_s, primary_sleep=0.20, fallback_sleep=0.20)
        t0 = time.monotonic()
        result = binding.release_and_settle(status="complete", actual_card_seconds=10.0,
                                            outcome=0.0)
        elapsed = time.monotonic() - t0
        self.assertLessEqual(elapsed, timeout_s + 0.02, elapsed)
        self.assertFalse(result["released"])

    def test_both_hosts_release_within_one_shared_release_bound(self):
        # Both hosts are detected/released together; a stalled primary on each host
        # must not make the second host finish after the per-host bound.
        timeout_s = 0.05
        binding = self._binding(timeout_s=timeout_s, primary_sleep=0.20, fallback_sleep=0.0)
        t0 = time.monotonic()
        result = binding.release_and_settle(status="complete", actual_card_seconds=10.0,
                                            outcome=0.0)
        elapsed = time.monotonic() - t0
        self.assertLessEqual(elapsed, timeout_s + 0.02, elapsed)
        self.assertTrue(result["released"])

    def test_deadman_stalled_primary_callback_is_bounded_and_falls_back(self):
        calls = []

        def primary(uid, reason):
            calls.append("primary")
            time.sleep(0.30)
            return {"released": True}

        def fallback(uid, reason):
            calls.append("fallback")
            return {"released": True}

        dm = B.DeadmanLeaseRelease(
            "u", ["TASL-2", "TASL-7"], primary_release=primary,
            fallback_release=fallback, detection_latency_s=0.0,
            poll_interval_s=0.0, release_bound_s=0.05, clock=FakeClock())
        dm.arm(1000.0)
        t0 = time.monotonic()
        snap = dm.check(1000.0)
        elapsed = time.monotonic() - t0
        self.assertLessEqual(elapsed, 0.05 + 0.02, elapsed)
        self.assertTrue(snap["released"])
        self.assertIn("fallback", calls)


if __name__ == "__main__":
    unittest.main()
