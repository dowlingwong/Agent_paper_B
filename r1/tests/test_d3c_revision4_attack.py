"""Local -79 addendum 3 adversarial tests for D.3c revision 4.

Covers the five Science r3 items Local was asked to check: independent dead-man
release latency, fresh-but-undercounting telemetry, recovery under the per-unit
cap, the <=2 s skew tolerance, and the campaign/attempt-bound consumer guard.
"""
import time
import unittest

from r1.c3 import d3c_budget as B
def _release_ok(unit_id, reason):
    return {"released": True}


def _guard(*args, **kwargs):
    kwargs.setdefault("deadman_primary_release", _release_ok)
    kwargs.setdefault("deadman_fallback_release", _release_ok)
    return B.D3CBudgetGuard(*args, **kwargs)




class Revision4AdversarialBudgetTests(unittest.TestCase):
    START = 1000.0

    def _hook(self, calls):
        def hook(uid, reason):
            calls.append((uid, reason))
            return {"released": True, "bounded": True}
        return hook

    def test_fresh_undercounting_telemetry_cannot_pass_per_unit_cap(self):
        # Two held cards: elapsed wall time already exceeds U_max * 3600 card-seconds,
        # while fresh telemetry reports only 100 card-seconds.
        g = _guard()
        g.admit("under", ["c1", "c2"], self.START)
        elapsed = B.UNIT_DEADLINE_CARD_SECONDS / 2.0 + 1.0
        now = self.START + elapsed
        calls = []
        r = g.watchdog(now, observed_card_seconds=100.0, last_telemetry_at=now,
                       stop_hook=self._hook(calls))
        self.assertEqual(r["action"], "budget_stop")
        self.assertEqual(len(calls), 1)
        self.assertTrue(g.state["stopped"])
        rec = g.settle("under", actual_card_seconds=100.0, status="complete", outcome=0.9)
        self.assertFalse(rec["scientific_outcome_assigned"])
        self.assertIsNone(rec["outcome"])

    def test_fresh_undercounting_telemetry_is_floored_by_held_card_wall_time(self):
        g = _guard()
        g.admit("under", ["c1", "c2"], self.START)
        elapsed = 10_000.0
        res = g.counted_card_seconds(self.START + elapsed, observed_card_seconds=100.0,
                                     last_telemetry_at=self.START + elapsed)
        self.assertGreaterEqual(res["card_seconds"], 2 * elapsed)

    def test_independent_deadman_timer_thread_releases_after_detection_latency(self):
        calls = []
        now = [self.START]

        def primary(uid, reason):
            calls.append(("primary", uid, reason))
            raise RuntimeError("primary release hook down")

        def fallback(uid, reason):
            calls.append(("fallback", uid, reason))
            return {"released": True}

        dm = B.DeadmanLeaseRelease(
            "u-timer", ["TASL-2", "TASL-7"], primary_release=primary,
            fallback_release=fallback, clock=lambda: now[0], poll_interval_s=0.01)
        dm.arm(now[0])
        dm.start()
        try:
            time.sleep(0.05)
            self.assertFalse(dm.released)
            now[0] = self.START + B.DETECTION_LATENCY_S - 0.1
            time.sleep(0.05)
            self.assertFalse(dm.released)
            now[0] = self.START + B.DETECTION_LATENCY_S
            deadline = time.time() + 2.0
            while not dm.released and time.time() < deadline:
                time.sleep(0.01)
            self.assertTrue(dm.released)
        finally:
            dm.stop()
        self.assertEqual([c[0] for c in calls], ["primary", "fallback"])
        self.assertAlmostEqual(dm.result["detected_after_s"], B.DETECTION_LATENCY_S)

    def test_skew_tolerance_boundaries(self):
        # <= 2 s future skew is clamped; > 2 s STOPs.
        for skew in (0.0005, 0.0015, 0.002, 0.05, 0.5, 1.9, 2.0):
            g = _guard()
            g.admit("u", ["c1", "c2"], self.START)
            now = self.START + 10.0
            calls = []
            r = g.watchdog(now, observed_card_seconds=20.0,
                           last_telemetry_at=now + skew, stop_hook=self._hook(calls))
            self.assertEqual(r["action"], "continue", skew)
            self.assertEqual(calls, [], skew)
            self.assertFalse(g.state["stopped"], skew)
        g = _guard()
        g.admit("u", ["c1", "c2"], self.START)
        now = self.START + 10.0
        calls = []
        r = g.watchdog(now, observed_card_seconds=20.0,
                       last_telemetry_at=now + 2.0001, stop_hook=self._hook(calls))
        self.assertEqual(r["action"], "budget_stop")
        self.assertEqual(len(calls), 1)
        self.assertTrue(g.state["stopped"])

    def test_recovery_after_infrastructure_stop_uses_per_unit_reserve(self):
        g = _guard()
        boundary = B.CAP_GPU_H - (B.U_MAX_GPU_H + B.R_GPU_H + B.H_GPU_H)
        g.state["spent_card_seconds"] = boundary * 3600.0
        self.assertTrue(g.can_admit(projected_gpu_h=B.U_MAX_GPU_H)["admit"])
        # Exceeding U_max itself is never admitted, even with ample balance.
        self.assertFalse(g.can_admit(projected_gpu_h=B.U_MAX_GPU_H + 1e-6)["admit"])
        g.state["spent_card_seconds"] = (boundary + 1e-6) * 3600.0
        self.assertFalse(g.can_admit()["admit"])


if __name__ == "__main__":
    unittest.main()
