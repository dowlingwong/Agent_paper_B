import json
import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from r1.c3 import d3c_budget as B
def _release_ok(unit_id, reason):
    return {"released": True}


def _guard(*args, **kwargs):
    kwargs.setdefault("deadman_primary_release", _release_ok)
    kwargs.setdefault("deadman_fallback_release", _release_ok)
    return B.D3CBudgetGuard(*args, **kwargs)




class BudgetTests(unittest.TestCase):
    def test_constants_and_central_fit(self):
        self.assertAlmostEqual(B.U_MAX_GPU_H, (133.74 + 33.864213) / 36)
        self.assertAlmostEqual(B.R_GPU_H, B.U_MAX_GPU_H)
        self.assertAlmostEqual(B.H_GPU_H, 2 * 60 / 3600)
        self.assertAlmostEqual(B.ADMIT_RESERVE_GPU_H, 2 * B.U_MAX_GPU_H + 2 * 60 / 3600)
        g = _guard()
        central = 111.5442 / 36
        for i in range(36):
            now = 1000.0 + i * 10000
            g.admit(f"u{i}", ["c1", "c2"], now)
            g.observe(now + 10, observed_card_seconds=10 * 2, last_telemetry_at=now + 10)
            g.settle(f"u{i}", actual_card_seconds=central * 3600, status="complete", outcome=0.1)
        self.assertFalse(g.state["stopped"])
        self.assertLessEqual(g.spent_gpu_h, 128.0)
        self.assertAlmostEqual(g.spent_gpu_h, 111.5442, places=3)

    def test_refuse_overrun_and_stress_stop_before_exhaustion(self):
        g = _guard()
        with self.assertRaises(B.BudgetStop):
            g.admit("bad", ["c1"], 10, projected_gpu_h=B.U_MAX_GPU_H + 0.01)
        self.assertEqual(g.state["spent_card_seconds"], 0.0)
        g = _guard()
        n = 0
        while True:
            if not g.can_admit()["admit"]:
                with self.assertRaises(B.BudgetStop):
                    g.admit(f"s-extra", ["c1"], 999999999.0)
                break
            uid = f"s{n}"
            now = 1000.0 + n * 20000
            g.admit(uid, ["c1", "c2"], now)
            g.observe(now + B.U_MAX_GPU_H * 3600 / 2, observed_card_seconds=B.U_MAX_GPU_H * 3600,
                      last_telemetry_at=now + B.U_MAX_GPU_H * 3600 / 2)
            g.settle(uid, actual_card_seconds=B.U_MAX_GPU_H * 3600, status="complete", outcome=1.0)
            n += 1
        self.assertTrue(g.state["stopped"])
        self.assertEqual(n, 26)
        self.assertLessEqual(g.spent_gpu_h + B.R_GPU_H + B.H_GPU_H, 128.0)
        self.assertLess(g.balance_gpu_h, B.ADMIT_RESERVE_GPU_H)

    def test_stalled_unit_without_telemetry_stops_before_exhaustion(self):
        g = _guard()
        start = 1000.0
        g.admit("stall", ["c1", "c2"], start, evidence={"path": "/tmp/evidence-stall"})
        calls = []
        def hook(uid, reason):
            calls.append((uid, reason))
            return {"released": True, "release_seconds": 60, "bounded": True}
        # no telemetry at all: two cards x wall time counts as spent
        half = start + (B.U_MAX_GPU_H * 3600 / 2) / 2
        r = g.watchdog(half, stop_hook=hook)
        self.assertEqual(r["action"], "continue")
        r = g.watchdog(start + B.U_MAX_GPU_H * 3600 / 2 + 1, stop_hook=hook)
        self.assertEqual(r["action"], "budget_stop")
        self.assertEqual(calls, [("stall", "held_card_seconds_deadline")])
        self.assertTrue(r["interrupted"])
        self.assertFalse(r["scientific_outcome_assigned"])
        self.assertTrue(g.state["stopped"])
        # further watchdog calls do not call hook twice
        g.watchdog(start + 999999, stop_hook=hook)
        self.assertEqual(len(calls), 1)
        # settlement charges uncertainty at least full unit and assigns no outcome
        rec = g.settle("stall", status="interrupted", outcome=9.9, evidence={"path": "/tmp/evidence-stall"})
        self.assertFalse(rec["scientific_outcome_assigned"])
        self.assertIsNone(rec["outcome"])
        self.assertTrue(rec["uncertain"])
        self.assertAlmostEqual(rec["charged_gpu_h"], B.U_MAX_GPU_H + B.H_GPU_H, places=6)
        self.assertLessEqual(g.spent_gpu_h + B.R_GPU_H + B.H_GPU_H, 128.0)
        with self.assertRaises(B.BudgetStop):
            g.admit("next", ["c1"], start + 1000000)

    def test_lost_telemetry_counts_conservatively_and_recovery_gate(self):
        g = _guard()
        start = 1000.0
        g.admit("u0", ["c1", "c2"], start)
        g.observe(start + 100, observed_card_seconds=200, last_telemetry_at=start + 100)
        res = g.counted_card_seconds(start + 400)
        self.assertTrue(res["uncertain"])
        # 200 observed + 2 cards x 300 s stale gap
        self.assertGreaterEqual(res["card_seconds"], 800)
        g.settle("u0", actual_card_seconds=3600, status="interrupted", outcome=None, evidence={"kept": True})
        self.assertFalse(g.state["units"][-1]["scientific_outcome_assigned"])
        # recovery must pass the same full admission gate including R and H once
        g.state["spent_card_seconds"] = (128.0 - B.U_MAX_GPU_H - 0.02) * 3600
        self.assertFalse(g.can_admit()["admit"])
        g.state["spent_card_seconds"] = (128.0 - B.ADMIT_RESERVE_GPU_H) * 3600
        self.assertTrue(g.can_admit()["admit"])
        g.admit("recovery", ["c1"], start + 5000)
        self.assertEqual(g.state["outstanding_reserved_gpu_h"], B.U_MAX_GPU_H)

    def test_state_round_trip(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "budget.json"
            g = _guard(p)
            g.admit("u0", ["c1"], 10.0)
            g.settle("u0", actual_card_seconds=3600.0, status="complete", outcome=0.0)
            h = _guard(p)
            self.assertAlmostEqual(h.spent_gpu_h, 1.0)
            self.assertEqual(h.state["units"][0]["unit_id"], "u0")

    def test_future_or_backward_telemetry_does_not_delay_deadline(self):
        g = _guard()
        g.admit("u", ["c1", "c2"], 1000.0)
        calls = []
        def hook(uid, reason):
            calls.append((uid, reason))
            return {"released": True, "bounded": True}
        r = g.watchdog(1000.0 + B.UNIT_DEADLINE_CARD_SECONDS / 2.0 + 100.0,
                       observed_card_seconds=10.0,
                       last_telemetry_at=1000.0 + 1_000_000.0, stop_hook=hook)
        self.assertEqual(r["action"], "budget_stop")
        self.assertEqual(len(calls), 1)
        self.assertTrue(g.state["stopped"])
        g = _guard()
        g.admit("neg", ["c1"], 1000.0)
        calls = []
        r = g.watchdog(1000.0 + 20000.0, observed_card_seconds=0.0,
                       last_telemetry_at=-100.0, stop_hook=hook)
        self.assertEqual(r["action"], "budget_stop")
        self.assertTrue(g.state["stopped"])

    def test_stop_hook_exception_persists_stop_and_refuses_admission(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "budget.json"
            g = _guard(p)
            g.admit("u", ["c1"], 1000.0)
            def failing_release(uid, reason):
                raise RuntimeError("release channel down")
            with self.assertRaises(RuntimeError):
                g.watchdog(1000.0 + B.UNIT_DEADLINE_CARD_SECONDS + 1.0,
                           stop_hook=failing_release)
            h = _guard(p)
            self.assertTrue(h.state["stopped"])
            self.assertFalse(h.can_admit()["admit"])
            self.assertIn("stop_hook_error", h.state["events"][-1])
            with self.assertRaises(B.BudgetStop):
                h.admit("next", ["c1"], 1000.0 + 100000.0)

    def test_settle_after_watchdog_stop_assigns_no_outcome(self):
        g = _guard()
        g.admit("u", ["c1"], 1000.0)
        r = g.watchdog(1000.0 + B.UNIT_DEADLINE_CARD_SECONDS + 1.0,
                       stop_hook=lambda uid, reason: {"released": True})
        self.assertEqual(r["action"], "budget_stop")
        rec = g.settle("u", actual_card_seconds=100.0, status="complete", outcome=0.75)
        self.assertFalse(rec["scientific_outcome_assigned"])
        self.assertIsNone(rec["outcome"])

    def test_nonfinite_and_overflow_telemetry_safe_stop_persists(self):
        for kwargs in ({"now": 1e308}, {"now": 1010.0, "observed_card_seconds": 1.0,
                                        "last_telemetry_at": float("nan")},
                       {"now": 1010.0, "observed_card_seconds": float("inf")}):
            with tempfile.TemporaryDirectory() as td:
                p = Path(td) / "budget.json"
                g = _guard(p)
                g.admit("u", ["c1", "c2"], 1000.0)
                now = kwargs.pop("now")
                r = g.watchdog(now, stop_hook=lambda uid, reason: {"released": True}, **kwargs)
                self.assertEqual(r["action"], "budget_stop")
                h = _guard(p)
                self.assertTrue(h.state["stopped"])
                self.assertFalse(h.can_admit()["admit"])

    def test_future_skew_within_tolerance_does_not_stop(self):
        for skew in (0.0015, 1.9):
            with tempfile.TemporaryDirectory() as td:
                p = Path(td) / "budget.json"
                g = _guard(p)
                g.admit("u", ["c1", "c2"], 1000.0)
                calls = []
                now = 1010.0
                r = g.watchdog(now, observed_card_seconds=20.0,
                               last_telemetry_at=now + skew,
                               stop_hook=lambda uid, reason: calls.append((uid, reason)) or {"released": True})
                self.assertEqual(r["action"], "continue", skew)
                self.assertEqual(calls, [], skew)
                self.assertFalse(g.state["stopped"], skew)
                h = _guard(p)
                self.assertFalse(h.state["stopped"])

    def test_future_skew_beyond_tolerance_stops(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "budget.json"
            g = _guard(p)
            g.admit("u", ["c1", "c2"], 1000.0)
            calls = []
            now = 1010.0
            r = g.watchdog(now, observed_card_seconds=20.0,
                           last_telemetry_at=now + 2.1,
                           stop_hook=lambda uid, reason: calls.append((uid, reason)) or {"released": True})
            self.assertEqual(r["action"], "budget_stop")
            self.assertEqual(len(calls), 1)
            self.assertTrue(g.state["stopped"])
            with self.assertRaises(B.BudgetStop):
                g.admit("next", ["c1"], 1020.0)

    def test_overrun_attempt_clamps_charge_and_records_request(self):
        g = _guard()
        g.admit("u", ["c1"], 1000.0)
        rec = g.settle("u", actual_card_seconds=200.0 * 3600.0, status="complete", outcome=0.1)
        self.assertTrue(rec["overrun_clamped"])
        self.assertAlmostEqual(rec["charged_gpu_h"], B.CAP_GPU_H, places=9)
        self.assertAlmostEqual(rec["requested_card_seconds"], 200.0 * 3600.0)
        self.assertAlmostEqual(g.spent_gpu_h, B.CAP_GPU_H, places=9)
        self.assertGreaterEqual(g.balance_gpu_h, -1e-9)
        self.assertTrue(g.state["stopped"])
        self.assertFalse(rec["scientific_outcome_assigned"])
        self.assertIsNone(rec["outcome"])


if __name__ == "__main__":
    unittest.main()
