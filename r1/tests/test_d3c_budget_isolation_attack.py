"""Adversarial review tests for local/20261219-79 (D.3c budget guard and audit isolation).

These tests encode the Science REVISE r2 blocker-1 requirements checked by
Local.  They are written against Compute's branch compute-20261219-76-d3c-budget
@ 1610e277897d941a79d480956ffb61f7c729409e; Local does not edit Compute's code.
"""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from r1.c3 import d3c_audit_isolation as I
from r1.c3 import d3c_budget as B
def _release_ok(unit_id, reason):
    return {"released": True}


def _guard(*args, **kwargs):
    kwargs.setdefault("deadman_primary_release", _release_ok)
    kwargs.setdefault("deadman_fallback_release", _release_ok)
    return B.D3CBudgetGuard(*args, **kwargs)




class BudgetAdversarialTests(unittest.TestCase):
    START = 1000.0

    def _hook(self, calls):
        def hook(unit_id, reason):
            calls.append((unit_id, reason))
            return {"released": True, "bounded": True}
        return hook

    def test_future_telemetry_must_not_delay_hard_deadline(self):
        g = _guard()
        self.assertEqual(g.state["stopped"], False)
        g.admit("u", ["c1", "c2"], self.START)
        calls = []
        hard_wall_deadline = self.START + B.UNIT_DEADLINE_CARD_SECONDS / 2.0
        r = g.watchdog(hard_wall_deadline + 100.0, observed_card_seconds=10.0,
                       last_telemetry_at=self.START + 1_000_000.0,
                       stop_hook=self._hook(calls))
        self.assertEqual(r["action"], "budget_stop")
        self.assertEqual(len(calls), 1)
        self.assertTrue(g.state["stopped"])

    def test_watchdog_stop_hook_exception_must_persist_stop(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "budget.json"
            g = _guard(path)
            g.admit("u", ["c1"], self.START)

            def failing_release(unit_id, reason):
                raise RuntimeError("release channel down")

            with self.assertRaises(RuntimeError):
                g.watchdog(self.START + B.UNIT_DEADLINE_CARD_SECONDS + 1.0,
                           stop_hook=failing_release)
            reloaded = _guard(path)
            self.assertTrue(reloaded.state["stopped"])
            self.assertFalse(reloaded.can_admit()["admit"])
            with self.assertRaises(B.BudgetStop):
                reloaded.admit("next", ["c1"], self.START + 100000.0)

    def test_settle_after_stop_must_not_assign_scientific_outcome(self):
        g = _guard()
        g.admit("u", ["c1"], self.START)
        calls = []
        r = g.watchdog(self.START + B.UNIT_DEADLINE_CARD_SECONDS + 1.0,
                       stop_hook=self._hook(calls))
        self.assertEqual(r["action"], "budget_stop")
        rec = g.settle("u", actual_card_seconds=100.0, status="complete", outcome=0.75)
        self.assertFalse(rec["scientific_outcome_assigned"])
        self.assertIsNone(rec["outcome"])

    def test_overflow_telemetry_must_safe_stop_and_persist(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "budget.json"
            g = _guard(path)
            g.admit("u", ["c1", "c2"], self.START)
            calls = []
            r = g.watchdog(1e308, stop_hook=self._hook(calls))
            self.assertEqual(r["action"], "budget_stop")
            reloaded = _guard(path)
            self.assertTrue(reloaded.state["stopped"])
            self.assertFalse(reloaded.can_admit()["admit"])

    def test_nan_telemetry_must_safe_stop_and_persist(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "budget.json"
            g = _guard(path)
            g.admit("u", ["c1", "c2"], self.START)
            calls = []
            r = g.watchdog(self.START + 10.0, observed_card_seconds=1.0,
                           last_telemetry_at=float("nan"),
                           stop_hook=self._hook(calls))
            self.assertEqual(r["action"], "budget_stop")
            reloaded = _guard(path)
            self.assertTrue(reloaded.state["stopped"])
            self.assertFalse(reloaded.can_admit()["admit"])

    def test_negative_and_duplicate_heartbeat_count_as_spent(self):
        g = _guard()
        g.admit("neg", ["c1"], self.START)
        calls = []
        r = g.watchdog(self.START + 20000.0, observed_card_seconds=0.0,
                       last_telemetry_at=-100.0, stop_hook=self._hook(calls))
        self.assertEqual(r["action"], "budget_stop")
        g = _guard()
        g.admit("dup", ["c1", "c2"], self.START)
        g.observe(self.START + 100.0, observed_card_seconds=200.0,
                  last_telemetry_at=self.START + 100.0)
        calls = []
        hard_wall_deadline = self.START + B.UNIT_DEADLINE_CARD_SECONDS / 2.0
        r = g.watchdog(hard_wall_deadline + 100.0, last_telemetry_at=self.START + 100.0,
                       stop_hook=self._hook(calls))
        self.assertEqual(r["action"], "budget_stop")

    def test_recovery_admission_boundary_counts_r_and_h_once(self):
        self.assertAlmostEqual(B.ADMIT_RESERVE_GPU_H, B.U_MAX_GPU_H + B.R_GPU_H + B.H_GPU_H)
        self.assertAlmostEqual(B.R_GPU_H, B.U_MAX_GPU_H)
        self.assertAlmostEqual(B.H_GPU_H, 2 * 60 / 3600.0)
        g = _guard()
        boundary = B.CAP_GPU_H - B.ADMIT_RESERVE_GPU_H
        g.state["spent_card_seconds"] = boundary * 3600.0
        self.assertTrue(g.can_admit()["admit"])
        g.state["spent_card_seconds"] = (boundary + 1e-6) * 3600.0
        decision = g.can_admit()
        self.assertFalse(decision["admit"])
        with self.assertRaises(B.BudgetStop):
            g.admit("over", ["c1"], self.START)
        self.assertTrue(g.state["stopped"])

    def test_normal_stop_persists_and_refuses_admission(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "budget.json"
            g = _guard(path)
            g.admit("u", ["c1"], self.START)
            calls = []
            r = g.watchdog(self.START + B.UNIT_DEADLINE_CARD_SECONDS + 1.0,
                           stop_hook=self._hook(calls))
            self.assertEqual(r["action"], "budget_stop")
            reloaded = _guard(path)
            self.assertTrue(reloaded.state["stopped"])
            with self.assertRaises(B.BudgetStop):
                reloaded.admit("next", ["c1"], self.START + 100000.0)


class IsolationAdversarialTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.base = Path(self.td.name)
        self.inputs = self.base / "cleared_inputs"
        self.inputs.mkdir()
        (self.inputs / "train.txt").write_text("cleared\n")
        self.cache = self.base / "shared_cache"
        self.cache.mkdir()
        (self.cache / "features.json").write_text("{}\n")
        self.unit = self.base / "runs" / "unit"
        self.unit.mkdir(parents=True)
        self.prior = self.base / "runs" / "prior"
        (self.prior / "audits").mkdir(parents=True)
        (self.prior / "audits" / "a.json").write_text('{"audit":1}\n')
        self.policy = I.PathPolicy(permitted_read_roots=[self.inputs],
                                   sealed_paths=[self.base / "sealed"],
                                   shared_cache_roots=[self.cache])
        self.guard = I.AuditIsolationGuard(
            unit_id="unit", unit_root=self.unit, policy=self.policy,
            prior_unit_roots=[self.prior], prior_audit_roots=[self.prior / "audits"])

    def tearDown(self):
        self.td.cleanup()

    def test_nested_audit_or_outcome_keys_in_history_refused(self):
        with self.assertRaises(I.AuditIsolationError):
            self.guard.validate_history([
                {"unit_id": "unit", "step": 1, "meta": {"audit_result": 0.5}}])
        with self.assertRaises(I.AuditIsolationError):
            self.guard.validate_history([
                {"unit_id": "unit", "step": 1, "provenance": {"terminal_audit": "x"}}])

    def test_cache_symlink_escape_refused(self):
        link = self.unit / "cache_link"
        os.symlink(self.cache / "features.json", link)
        with self.assertRaises(I.AuditIsolationError):
            self.guard.check_read(link)
        with self.assertRaises(I.AuditIsolationError):
            self.guard.check_write(link)


if __name__ == "__main__":
    unittest.main()
