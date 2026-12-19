"""Local -80 addendum 3 adversarial re-checks for the D.3c residual blockers.

Synthetic CPU-only probes turned into tests. No launch, lease, GPU, campaign,
model call, audit, refit or protected read is performed.
"""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from r1.c3 import bc_lease_guard as BG
from r1.c3 import d3c_budget as B
from r1.c3 import d3c_launch_binding as L


def _release_ok(unit_id, reason):
    return {"released": True}


def _guard(*args, **kwargs):
    kwargs.setdefault("deadman_primary_release", _release_ok)
    kwargs.setdefault("deadman_fallback_release", _release_ok)
    return B.D3CBudgetGuard(*args, **kwargs)


class FakeClock:
    def __init__(self, value=1000.0):
        self.value = float(value)

    def __call__(self):
        return self.value


class Local80Add3D3CTests(unittest.TestCase):
    def test_charged_only_entries_refused_and_actual_fields_accepted(self):
        bad = [
            {"attempt_id": "u__a01", "status": "complete", "charged_gpu_h": 1.0},
            {"attempt_id": "u__a01", "status": "complete",
             "charged_card_seconds": 3600.0},
            {"attempt_id": "u__a01", "status": "complete",
             "actual_gpu_h": None, "charged_gpu_h": 1.0},
            {"attempt_id": "u__a01", "status": "complete",
             "actual_card_seconds": None, "charged_card_seconds": 3600.0},
        ]
        for entry in bad:
            with self.subTest(entry=entry):
                g = _guard(require_reconciled_ledger=True)
                rec = g.reconcile_ledger([entry])
                self.assertFalse(rec["reconciled"])
                self.assertIn("invalid_actual_spend", rec["reason"])
                self.assertFalse(g.state["ledger_reconciled"])
                self.assertFalse(g._reconciled_this_process)
                self.assertFalse(g.can_admit()["admit"])

        g = _guard(require_reconciled_ledger=True)
        zero = g.reconcile_ledger([
            {"attempt_id": "u__a01", "status": "complete", "actual_gpu_h": 0.0}])
        self.assertTrue(zero["reconciled"])
        self.assertEqual(zero["reconciled_actual_gpu_h"], 0.0)
        self.assertTrue(g.can_admit()["admit"])
        one = g.reconcile_ledger([
            {"attempt_id": "v__a01", "status": "complete",
             "actual_card_seconds": 3600.0}])
        self.assertTrue(one["reconciled"])
        self.assertAlmostEqual(g.accounting_spend_gpu_h, 1.0)
        # A later charged-only failure must clear the same-process flag again.
        refused = g.reconcile_ledger([
            {"attempt_id": "w__a01", "status": "complete", "charged_gpu_h": 5.0}])
        self.assertFalse(refused["reconciled"])
        self.assertFalse(g.state["ledger_reconciled"])
        self.assertFalse(g._reconciled_this_process)
        self.assertFalse(g.can_admit()["admit"])

    def test_reloaded_stale_reconciled_flag_refused_until_fresh_reconcile(self):
        hosts = L.D3CLeaseLaunchBinding.HOSTS
        with tempfile.TemporaryDirectory() as td:
            state_path = Path(td) / "budget.json"
            first = _guard(
                state_path, clock=FakeClock(), deadman_poll_interval_s=0.01,
                require_reconciled_ledger=True)
            self.assertTrue(first.reconcile_ledger([
                {"attempt_id": "prior", "actual_gpu_h": 0.0}])["reconciled"])
            persisted = json.loads(state_path.read_text())
            self.assertTrue(persisted["ledger_reconciled"])

            reloaded = _guard(
                state_path, clock=FakeClock(), deadman_poll_interval_s=0.01,
                require_reconciled_ledger=True)
            self.assertFalse(reloaded.state["ledger_reconciled"])
            self.assertFalse(reloaded._reconciled_this_process)
            self.assertFalse(reloaded.can_admit()["admit"])
            with self.assertRaises(B.BudgetStop):
                reloaded.admit("u", list(hosts), 1000.0)

            acquired = []

            def acquire(host):
                acquired.append(host)

            binding = L.D3CLeaseLaunchBinding(
                unit_id="u", budget=reloaded,
                acquire={h: (lambda h=h: acquire(h)) for h in hosts},
                release_primary={h: (lambda: {"released": True}) for h in hosts},
                release_fallback={h: (lambda: {"released": True}) for h in hosts},
                clock=FakeClock(), release_timeout_s=0.05)
            with self.assertRaises(L.D3CLaunchBindingError):
                binding.acquire_and_admit(projected_gpu_h=0.5, now=1234.5)
            self.assertEqual(acquired, [])
            self.assertIsNone(reloaded.state["active"])
            self.assertIsNone(reloaded.deadman)

            # A fresh same-process reconciliation allows admission through the binding.
            self.assertTrue(reloaded.reconcile_ledger([
                {"attempt_id": "prior", "actual_gpu_h": 0.0}])["reconciled"])
            admitted = binding.acquire_and_admit(projected_gpu_h=0.5, now=1234.5)
            self.assertTrue(admitted["deadman_started"])
            self.assertEqual(acquired, list(hosts))
            try:
                result = binding.release_and_settle(
                    status="complete", actual_card_seconds=10.0, outcome=0.0)
                self.assertTrue(result["released"])
            finally:
                if reloaded.deadman is not None:
                    reloaded.deadman.stop()

    def test_module_poll_bound_and_charged_scan_parameter(self):
        for poll in (56.0, 100.0):
            with self.assertRaises(ValueError):
                BG.DeadmanLeaseRelease(
                    "u", ["h"], primary_release=lambda *_: {"released": True},
                    fallback_release=lambda *_: {"released": True},
                    detection_latency_s=5.0, release_bound_s=55.0,
                    poll_interval_s=poll, total_bound_s=60.0,
                    bound_includes_poll=True, include_poll_in_worst_case=False)
        dm = BG.DeadmanLeaseRelease(
            "u", ["h"], primary_release=lambda *_: {"released": True},
            fallback_release=lambda *_: {"released": True},
            detection_latency_s=5.0, release_bound_s=55.0,
            poll_interval_s=55.0, total_bound_s=60.0,
            bound_includes_poll=True, include_poll_in_worst_case=False)
        self.assertEqual(dm.effective_release_timeout_s, 0.0)
        self.assertLessEqual(
            dm.detection_latency_s + dm.poll_interval_s
            + dm.effective_release_timeout_s, 60.0)

        with tempfile.TemporaryDirectory() as td:
            attempts = Path(td) / "attempts"
            child = attempts / "w__a01"
            child.mkdir(parents=True)
            (child / "terminal.json").write_text(json.dumps({
                "unit_id": "w", "attempt_id": "w__a01",
                "status": "complete", "charged_gpu_h": 0.5}) + "\n")
            self.assertTrue(BG.scan_attempt_directories(
                [attempts])["reconciled"])
            refused = BG.scan_attempt_directories(
                [attempts], allow_charged_fallback=False)
            self.assertFalse(refused["reconciled"])
            self.assertIn("invalid_actual_spend", refused["reason"])
        with self.assertRaises(ValueError):
            _guard(deadman_poll_interval_s=1.1)


if __name__ == "__main__":
    unittest.main()
