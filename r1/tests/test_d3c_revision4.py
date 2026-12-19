"""Revision 4 D.3c tests: per-unit interruption limit, independent dead-man release,
uncapped cost ledger, and storage including retained partial audits/pre-attempt checks."""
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




class Revision4BudgetTests(unittest.TestCase):
    def test_per_unit_interruption_limit_and_task_feasibility(self):
        self.assertAlmostEqual(B.PER_UNIT_INTERRUPTION_LIMIT_GPU_H, B.U_MAX_GPU_H)
        self.assertAlmostEqual(B.U_MAX_GPU_H, (133.74 + 33.864213) / 36)
        self.assertAlmostEqual(B.U_MAX_GPU_H, 4.655672583333333, places=9)
        self.assertEqual(set(B.TASK_UPPER_BOUND_GPU_H), set(B.TASK_SEARCH_CENTRAL_GPU_H))
        for task, central in B.TASK_CENTRAL_UNIT_GPU_H.items():
            self.assertLessEqual(central, B.U_MAX_GPU_H, task)
            self.assertLessEqual(B.TASK_UPPER_BOUND_GPU_H[task], B.U_MAX_GPU_H, task)
        # each task's admission unit can be admitted under the explicit limit when balance allows
        g = _guard()
        for task in B.TASK_CENTRAL_UNIT_GPU_H:
            decision = g.can_admit(projected_gpu_h=B.TASK_UPPER_BOUND_GPU_H[task])
            self.assertTrue(decision["admit"], task)
        self.assertAlmostEqual(B.UNIT_DEADLINE_CARD_SECONDS,
                               B.PER_UNIT_INTERRUPTION_LIMIT_GPU_H * 3600.0)

    def test_h_includes_detection_latency_and_worst_case_extra_card_seconds(self):
        self.assertAlmostEqual(B.RELEASE_BOUND_SECONDS, 60.0)
        self.assertAlmostEqual(B.H_GPU_H, B.BOTH_HOSTS * B.RELEASE_BOUND_SECONDS / 3600.0)
        self.assertAlmostEqual(B.H_GPU_H, 0.03333333333333333)
        self.assertAlmostEqual(B.H_GPU_H * 3600.0, 120.0)
        self.assertAlmostEqual(B.DETECTION_LATENCY_S, 5.0)
        self.assertAlmostEqual(B.RELEASE_AFTER_DETECTION_BOUND_SECONDS, 54.0)
        self.assertAlmostEqual(B.MAX_POLL_INTERVAL_S, 1.0)
        self.assertAlmostEqual(B.DETECTION_LATENCY_S + B.MAX_POLL_INTERVAL_S + B.RELEASE_AFTER_DETECTION_BOUND_SECONDS, 60.0)

    def test_independent_deadman_releases_both_leases_if_primary_hook_fails_or_watchdog_stalls(self):
        calls = []
        def primary(uid, reason):
            calls.append(("primary", uid, reason))
            raise RuntimeError("watchdog release channel down")
        def fallback(uid, reason):
            calls.append(("fallback", uid, reason))
            return {"released": True, "hosts": ["TASL-2", "TASL-7"], "via": "host_lease_expiry"}
        # no watchdog call at all: the independent timer path alone detects silence and releases
        dm = B.DeadmanLeaseRelease("u-campaign", ["TASL-2", "TASL-7"],
                                   primary_release=primary, fallback_release=fallback)
        dm.arm(1000.0)
        self.assertFalse(dm.check(1004.0)["released"])
        snap = dm.check(1005.0)
        self.assertTrue(snap["released"])
        self.assertEqual([c[0] for c in calls], ["primary", "fallback"])
        self.assertIn("primary_release_failed", snap["events"][-1]["errors"][0])
        self.assertIn("used_fallback_release", snap["events"][-1]["errors"])
        self.assertAlmostEqual(snap["events"][-1]["detected_after_s"], 5.0)
        self.assertEqual(snap["events"][-1]["worst_case_extra_card_seconds"], 120.0)

    def test_guard_exposes_independent_deadman_after_admission(self):
        calls = []
        def primary(uid, reason):
            calls.append("primary")
            raise RuntimeError("hook failed")
        def fallback(uid, reason):
            calls.append("fallback")
            return {"released": True}
        g = _guard(deadman_primary_release=primary, deadman_fallback_release=fallback)
        g.admit("u", ["TASL-2", "TASL-7"], 1000.0)
        self.assertIsInstance(g.deadman, B.DeadmanLeaseRelease)
        self.assertTrue(g.deadman.armed)
        g.deadman.check(1005.0)
        self.assertTrue(g.deadman.released)
        self.assertEqual(calls, ["primary", "fallback"])
        g.settle("u", actual_card_seconds=10.0, status="complete", outcome=None)
        self.assertFalse(g.deadman.armed)

    def test_guard_starts_independent_deadman_timer_on_admit_and_stops_on_settle(self):
        calls = []
        now = [1000.0]
        def primary(uid, reason):
            calls.append(("primary", uid, reason))
            raise RuntimeError("watchdog release channel down")
        def fallback(uid, reason):
            calls.append(("fallback", uid, reason))
            return {"released": True}
        g = _guard(
            deadman_primary_release=primary, deadman_fallback_release=fallback,
            clock=lambda: now[0], deadman_poll_interval_s=0.01)
        g.admit("u-timer", ["TASL-2", "TASL-7"], now[0])
        self.assertIsInstance(g.deadman, B.DeadmanLeaseRelease)
        self.assertIsNotNone(g.deadman._thread)
        self.assertTrue(g.deadman._thread.is_alive())
        import time
        time.sleep(0.05)
        self.assertFalse(g.deadman.released)
        now[0] = 1000.0 + B.DETECTION_LATENCY_S
        deadline = time.time() + 2.0
        while not g.deadman.released and time.time() < deadline:
            time.sleep(0.01)
        self.assertTrue(g.deadman.released)
        self.assertEqual([c[0] for c in calls], ["primary", "fallback"])
        self.assertAlmostEqual(g.deadman.result["detected_after_s"], B.DETECTION_LATENCY_S)
        g.settle("u-timer", actual_card_seconds=10.0, status="interrupted", outcome=None)
        self.assertFalse(g.deadman.armed)
        self.assertFalse(g.deadman._thread.is_alive())

    def test_undercounting_fresh_telemetry_stops_below_deadline_and_withholds_outcome(self):
        g = _guard()
        g.admit("under-early", ["c1", "c2"], 1000.0)
        calls = []
        def hook(uid, reason):
            calls.append((uid, reason))
            return {"released": True}
        r = g.watchdog(1100.0, observed_card_seconds=10.0, last_telemetry_at=1100.0,
                       stop_hook=hook)
        self.assertEqual(r["action"], "budget_stop")
        self.assertEqual(calls, [("under-early", "invalid_or_untrusted_telemetry")])
        self.assertTrue(g.state["active"]["telemetry_undercount"])
        self.assertTrue(g.state["stopped"])
        rec = g.settle("under-early", actual_card_seconds=10.0, status="complete", outcome=0.5)
        self.assertFalse(rec["scientific_outcome_assigned"])
        self.assertIsNone(rec["outcome"])

    def test_uncapped_actual_consumption_kept_beside_clamped_charge(self):
        g = _guard()
        g.admit("u", ["c1", "c2"], 1000.0)
        rec = g.settle("u", actual_card_seconds=200.0 * 3600.0, status="complete", outcome=0.1)
        self.assertAlmostEqual(rec["charged_gpu_h"], B.CAP_GPU_H, places=9)
        self.assertAlmostEqual(rec["actual_gpu_h"], 200.0, places=9)
        self.assertAlmostEqual(rec["actual_card_seconds"], 200.0 * 3600.0, places=6)
        self.assertAlmostEqual(g.spent_gpu_h, B.CAP_GPU_H, places=9)
        self.assertAlmostEqual(g.actual_spent_gpu_h, 200.0, places=9)
        self.assertAlmostEqual(g.snapshot()["actual_spent_gpu_h"], 200.0, places=9)
        self.assertEqual(g.state["events"][-1]["actual_gpu_h"], 200.0)
        # normal settlement keeps both ledgers aligned
        g2 = _guard()
        g2.admit("v", ["c1"], 10.0)
        rec2 = g2.settle("v", actual_card_seconds=3600.0, status="complete", outcome=0.0)
        self.assertAlmostEqual(rec2["actual_gpu_h"], 1.0)
        self.assertAlmostEqual(g2.actual_spent_gpu_h, 1.0)
        self.assertAlmostEqual(g2.spent_gpu_h, 1.0)


class Revision4StorageTests(unittest.TestCase):
    def test_projection_includes_retained_partial_audits(self):
        p = B.D3CStorageGuard.projection()
        self.assertEqual(p["retained_partial_audit_bytes_per_attempt"], 25 * B.MIB)
        self.assertEqual(p["per_campaign_base_MiB"], 150.0)
        self.assertAlmostEqual(p["total_output_tree_GiB"], 21.09375)
        self.assertAlmostEqual(p["host_required_each_GiB"], 47.1875)
        self.assertEqual(p["search_per_campaign_bytes"] + p["terminal_audits_per_campaign_bytes"] +
                         p["retained_failed_attempts_base"] *
                         (p["retained_attempt_search_bytes"] + p["retained_partial_audit_bytes_per_attempt"]),
                         p["per_campaign_base_bytes"])

    def test_base_admission_and_pre_further_attempt_space_check_recorded(self):
        with tempfile.TemporaryDirectory() as td:
            state_path = Path(td) / "storage.json"
            sg = B.D3CStorageGuard(state_path)
            req = B.HOST_REQUIRED_EACH_BYTES
            ok = sg.base_admission_check("u0", {"TASL-2": req, "TASL-7": req})
            self.assertTrue(ok["allow"])
            bad = sg.base_admission_check("u1", {"TASL-2": req - 1, "TASL-7": req})
            self.assertFalse(bad["allow"])
            self.assertTrue(sg.state["stopped"])
            sg2 = B.D3CStorageGuard()
            retained = 2 * B.ATTEMPT_WORST_CASE_BYTES
            required = retained + B.ATTEMPT_WORST_CASE_BYTES + B.HOST_MARGIN_BYTES
            allow = sg2.pre_attempt_check("attempt-3", host="TASL-2", free_bytes=required,
                                          retained_bytes=retained, further_attempt=True)
            self.assertTrue(allow["allow"])
            self.assertEqual(allow["required_free_bytes"], required)
            refuse = sg2.pre_attempt_check("attempt-4", host="TASL-2", free_bytes=required - 1,
                                           retained_bytes=retained, further_attempt=True)
            self.assertFalse(refuse["allow"])
            self.assertEqual(refuse["event"]["event"], "pre_attempt_space_check")
            self.assertEqual(refuse["event"]["retained_bytes"], retained)
            self.assertEqual(refuse["event"]["attempt_worst_case_bytes"], B.ATTEMPT_WORST_CASE_BYTES)
            self.assertTrue(sg2.state["stopped"])
            h = B.D3CStorageGuard(state_path)
            self.assertEqual(len(h.state["events"]), 2)


if __name__ == "__main__":
    unittest.main()
