"""Revision 6 D.3c tests: one admission predicate, launch integration, final_outcome."""
from __future__ import annotations

import math
import tempfile
import time
import unittest
from pathlib import Path

from r1.c3 import d3c_audit_isolation as AI
from r1.c3 import d3c_budget as B
def _release_ok(unit_id, reason):
    return {"released": True}


def _guard(*args, **kwargs):
    kwargs.setdefault("deadman_primary_release", _release_ok)
    kwargs.setdefault("deadman_fallback_release", _release_ok)
    return B.D3CBudgetGuard(*args, **kwargs)


from r1.c3 import d3c_launch_binding as L


class FakeClock:
    def __init__(self, value=1000.0):
        self.value = float(value)

    def __call__(self):
        return self.value


class Revision6AdmissionPredicateTests(unittest.TestCase):
    def test_admission_predicate_quoted_verbatim(self):
        self.assertIn('projected <= U_max and B = 128 - S - Q >= 9.3446785 GPU-h', L.ADMISSION_PREDICATE)
        self.assertIn('cumulative actual uncapped spend across all attempt directories', L.ADMISSION_PREDICATE)

    def test_one_admission_predicate_with_reconciled_cumulative_spend(self):
        g = _guard(require_reconciled_ledger=True)
        self.assertFalse(g.can_admit()["admit"])
        self.assertEqual(g.can_admit()["reason"], "ledger_unreconciled_or_ambiguous")
        with self.assertRaises(B.BudgetStop):
            g.admit("u0", ["TASL-2", "TASL-7"], 1000.0)
        # S sums actual uncapped spend across all attempt directories, including failed/interrupted/recovered.
        rec = g.reconcile_ledger([
            {"attempt_id": "u0__a01", "actual_gpu_h": 1.25},
            {"attempt_id": "u1__a01", "actual_card_seconds": 3600.0},
            {"attempt_id": "u1__a02", "actual_gpu_h": 0.5},
        ])
        self.assertTrue(rec["reconciled"])
        self.assertAlmostEqual(g.accounting_spend_gpu_h, 2.75)
        # projected <= U_max and B = 128 - S - Q >= 9.3446785 for admission and recovery alike.
        self.assertFalse(g.can_admit(projected_gpu_h=B.U_MAX_GPU_H + 0.01)["admit"])
        self.assertEqual(g.can_admit(projected_gpu_h=B.U_MAX_GPU_H + 0.01)["reason"],
                         "projected_cost_exceeds_U_max")
        boundary = 128.0 - B.ADMIT_RESERVE_GPU_H
        g2 = _guard(require_reconciled_ledger=True)
        self.assertTrue(g2.reconcile_ledger([{"attempt_id": "prior", "actual_gpu_h": boundary}])["reconciled"])
        self.assertTrue(g2.can_admit()["admit"])
        g2.admit("recovery-0", ["TASL-2", "TASL-7"], 1000.0, projected_gpu_h=B.U_MAX_GPU_H)
        g2.settle("recovery-0", actual_card_seconds=3600.0, status="complete", outcome=0.0)
        g3 = _guard(require_reconciled_ledger=True)
        self.assertTrue(g3.reconcile_ledger([{"attempt_id": "prior", "actual_gpu_h": boundary + 1e-6}])["reconciled"])
        self.assertFalse(g3.can_admit()["admit"])
        self.assertEqual(g3.can_admit()["reason"], "insufficient_balance_for_U_max_R_H")
        with self.assertRaises(B.BudgetStop):
            g3.admit("recovery-over", ["TASL-2", "TASL-7"], 1000.0)

    def test_unreconciled_ambiguous_or_mismatched_ledger_refuses(self):
        g = _guard(require_reconciled_ledger=True)
        self.assertTrue(g.reconcile_ledger([{"attempt_id": "a1", "actual_gpu_h": 1.0}])["reconciled"])
        self.assertTrue(g.can_admit()["admit"])
        self.assertFalse(g.reconcile_ledger([{"attempt_id": "a1", "actual_gpu_h": 1.0},
                                             {"attempt_id": "a1", "actual_gpu_h": 1.0}])["reconciled"])
        self.assertFalse(g.can_admit()["admit"])
        self.assertEqual(g.can_admit()["reason"], "ledger_unreconciled_or_ambiguous")
        self.assertFalse(g.reconcile_ledger([{"attempt_id": "a1", "actual_gpu_h": 1.0}],
                                           scheduler_actual_gpu_h=2.0)["reconciled"])
        self.assertFalse(g.can_admit()["admit"])
        self.assertFalse(g.reconcile_ledger([{"attempt_id": "a1", "actual_gpu_h": 1.0}],
                                           error="ambig")["reconciled"])
        with self.assertRaises(B.BudgetStop):
            g.admit("u", ["TASL-2", "TASL-7"], 1000.0)

    def test_reconcile_refuses_charged_only_entries(self):
        for entry in (
                {"attempt_id": "u__a01", "status": "complete", "charged_gpu_h": 1.0},
                {"attempt_id": "u__a01", "status": "complete",
                 "charged_card_seconds": 3600.0}):
            with self.subTest(entry=entry):
                g = _guard(require_reconciled_ledger=True)
                rec = g.reconcile_ledger([entry])
                self.assertFalse(rec["reconciled"])
                self.assertIn("invalid_actual_spend", rec["reason"])
                self.assertFalse(g.state["ledger_reconciled"])
                self.assertFalse(g._reconciled_this_process)
                self.assertFalse(g.can_admit()["admit"])

    def test_reloaded_guard_requires_fresh_reconciliation_before_binding_admission(self):
        hosts = L.D3CLeaseLaunchBinding.HOSTS
        with tempfile.TemporaryDirectory() as td:
            state_path = Path(td) / "budget.json"
            first = _guard(
                state_path, clock=FakeClock(), deadman_poll_interval_s=0.01,
                require_reconciled_ledger=True)
            self.assertTrue(first.reconcile_ledger([
                {"attempt_id": "prior", "actual_gpu_h": 0.0}])["reconciled"])
            self.assertTrue(first.state["ledger_reconciled"])
            self.assertTrue(first._reconciled_this_process)
            reloaded = _guard(
                state_path, clock=FakeClock(), deadman_poll_interval_s=0.01,
                require_reconciled_ledger=True)
            self.assertFalse(reloaded.state["ledger_reconciled"])
            self.assertFalse(reloaded._reconciled_this_process)
            self.assertFalse(reloaded.can_admit()["admit"])
            binding = L.D3CLeaseLaunchBinding(
                unit_id="u", budget=reloaded,
                acquire={h: (lambda: None) for h in hosts},
                release_primary={h: (lambda h=h: {"released": True}) for h in hosts},
                release_fallback={h: (lambda h=h: {"released": True}) for h in hosts},
                clock=FakeClock(), release_timeout_s=0.05)
            with self.assertRaises(L.D3CLaunchBindingError):
                binding.acquire_and_admit(projected_gpu_h=0.5, now=1234.5)
            self.assertIsNone(reloaded.state["active"])
            self.assertIsNone(reloaded.deadman)
            self.assertTrue(reloaded.reconcile_ledger([
                {"attempt_id": "prior", "actual_gpu_h": 0.0}])["reconciled"])
            admitted = binding.acquire_and_admit(projected_gpu_h=0.5, now=1234.5)
            self.assertTrue(admitted["deadman_started"])
            try:
                result = binding.release_and_settle(
                    status="complete", actual_card_seconds=10.0, outcome=0.0)
                self.assertTrue(result["released"])
            finally:
                if reloaded.deadman is not None:
                    reloaded.deadman.stop()


class Revision6FinalOutcomeTests(unittest.TestCase):
    def _guard(self):
        return AI.AuditIsolationGuard(
            unit_id="u", admission_unit_id="u", campaign_id="b4f:K:u", attempt_id="u__a01",
            unit_root="/tmp/unit", policy=AI.PathPolicy(permitted_read_roots=["/tmp/unit"],
                                                        permitted_write_roots=["/tmp/unit"]))

    def test_only_pre_action_search_final_outcome_is_allowed(self):
        g = self._guard()
        base = {"unit_id": "u", "campaign_id": "b4f:K:u", "attempt_id": "u__a01"}
        ok = g.validate_history([{**base, "final_outcome": {"kind": "ok", "value": 0.5}},
                                 {**base, "final_outcome": {"kind": "divergent"}},
                                 {**base, "final_outcome": {"kind": "infrastructure_failure"}}])
        self.assertEqual(len(ok), 3)
        bad_outcomes = [
            {"kind": "ok", "value": 0.5, "audit_seed": 1},             # direct terminal audit key
            {"kind": "ok", "value": 0.5, "terminal_audit": {"score": 0.5}},
            {"kind": "ok", "value": {"audit_score": 0.5}},             # nested terminal audit info
            {"kind": "ok", "value": [0.5, 0.6]},
            {"kind": "ok", "value": 0.5, "nested": {"audit_value": 0.5}},
            {"kind": "ok", "value": float("nan")},
            {"kind": "ok", "value": float("inf")},
            {"kind": "unknown"},
            "ok",
        ]
        for outcome in bad_outcomes:
            with self.assertRaises(AI.AuditIsolationError):
                g.validate_history([{**base, "final_outcome": outcome}])
        # Ordinary audit/outcome keys outside final_outcome remain refused.
        for entry in ({**base, "audit_value": 0.5}, {**base, "outcome": 0.5}):
            with self.assertRaises(AI.AuditIsolationError):
                g.validate_history([entry])


class Revision6LaunchIntegrationTests(unittest.TestCase):
    def _binding(self, *, release_override=None, release_timeout_s=0.05, clock=None):
        guard = _guard(
            deadman_primary_release=lambda unit, reason: {"released": True},
            deadman_fallback_release=lambda unit, reason: {"released": True},
            clock=clock or FakeClock(), deadman_poll_interval_s=0.01,
            require_reconciled_ledger=True)
        guard.reconcile_ledger([{"attempt_id": "prior", "actual_gpu_h": 0.0}])
        order = []
        acquire = {h: (lambda h=h: order.append(("acquire", h))) for h in L.D3CLeaseLaunchBinding.HOSTS}
        releases = {}

        def make_release(host):
            def release():
                order.append(("release", host, bool(guard.deadman and guard.deadman.armed)))
                if release_override:
                    return release_override(host)
                releases[host] = True
                return {"released": True}
            return release
        binding = L.D3CLeaseLaunchBinding(
            unit_id="u", budget=guard, acquire=acquire,
            release_primary={h: make_release(h) for h in L.D3CLeaseLaunchBinding.HOSTS},
            release_fallback={h: (lambda h=h: {"released": False}) for h in L.D3CLeaseLaunchBinding.HOSTS},
            clock=clock or FakeClock(), release_timeout_s=release_timeout_s)
        return binding, guard, order

    def test_accounting_and_deadman_start_at_acquisition_and_poller_stays_until_confirmed_release(self):
        binding, guard, order = self._binding()
        admitted = binding.acquire_and_admit(projected_gpu_h=0.5, now=1234.5)
        self.assertEqual(order, [("acquire", "TASL-2"), ("acquire", "TASL-7")])
        self.assertTrue(admitted["deadman_started"])
        self.assertEqual(guard.state["active"]["started_at"], 1234.5)
        self.assertTrue(guard.deadman.armed and guard.deadman._thread.is_alive())
        result = binding.release_and_settle(status="complete", actual_card_seconds=100.0, outcome=0.0)
        self.assertTrue(result["released"])
        self.assertEqual(order[:2], [("acquire", "TASL-2"), ("acquire", "TASL-7")])
        releases = order[2:]
        self.assertEqual({(item[0], item[1]) for item in releases},
                         {("release", "TASL-2"), ("release", "TASL-7")})
        self.assertTrue(all(item[2] is True for item in releases))
        self.assertFalse(result["poller_alive"])
        self.assertFalse(guard.deadman.armed)
        self.assertIsNone(guard.state["active"])
        self.assertEqual(guard.state["units"][-1]["status"], "complete")

    def test_stalled_release_callback_is_bounded_and_poller_stays_alive_until_confirmed(self):
        def stalled(host):
            time.sleep(2.0)
            return {"released": True}
        binding, guard, order = self._binding(release_override=stalled, release_timeout_s=0.05)
        binding.acquire_and_admit(projected_gpu_h=0.5, now=1000.0)
        t0 = time.monotonic()
        result = binding.release_and_settle(status="complete", actual_card_seconds=10.0, outcome=0.0)
        elapsed = time.monotonic() - t0
        self.assertLess(elapsed, 1.0)  # bounded by release timeout per channel, not the 2 s callback
        self.assertFalse(result["released"])
        self.assertIsNone(result["settled"])
        self.assertTrue(result["poller_alive"])
        self.assertTrue(guard.deadman.armed and guard.deadman._thread.is_alive())
        self.assertIsNotNone(guard.state["active"])  # not settled before confirmed release
        self.assertFalse(guard.state["stopped"])
        # Once both leases are confirmed the poller stops and the unit settles.
        binding.release_primary = {h: (lambda h=h: {"released": True}) for h in L.D3CLeaseLaunchBinding.HOSTS}
        done = binding.release_and_settle(status="complete", actual_card_seconds=10.0, outcome=0.0)
        self.assertTrue(done["released"])
        self.assertFalse(guard.deadman.armed)
        self.assertIsNone(guard.state["active"])

    def test_complete_60s_per_host_bound_includes_polling_latency(self):
        self.assertAlmostEqual(B.DETECTION_LATENCY_S, 5.0)
        self.assertAlmostEqual(B.MAX_POLL_INTERVAL_S, 1.0)
        self.assertAlmostEqual(B.RELEASE_AFTER_DETECTION_BOUND_SECONDS, 54.0)
        self.assertAlmostEqual(B.DETECTION_LATENCY_S + B.MAX_POLL_INTERVAL_S +
                               B.RELEASE_AFTER_DETECTION_BOUND_SECONDS, 60.0)
        self.assertAlmostEqual(B.RELEASE_BOUND_SECONDS, 60.0)
        self.assertAlmostEqual(B.H_GPU_H, 2 * 60.0 / 3600.0)
        with self.assertRaises(ValueError):
            B.DeadmanLeaseRelease("u", ["TASL-2", "TASL-7"],
                                  primary_release=lambda *_: {"released": True},
                                  detection_latency_s=5.0, poll_interval_s=1.0,
                                  release_bound_s=55.0)


class Revision8ReconciliationAndAcquisitionTests(unittest.TestCase):
    def test_external_reconciliation_and_single_use_consumption(self):
        g = _guard(require_reconciled_ledger=True, require_external_sources=True,
                   deadman_poll_interval_s=0.01)
        # External lease and scheduler records are mandatory when required.
        rec = g.reconcile_ledger([{"attempt_id": "u0__a01", "actual_gpu_h": 1.0}])
        self.assertFalse(rec["reconciled"])
        self.assertEqual(rec["reason"], "external_lease_and_scheduler_records_required")
        self.assertFalse(g.can_admit()["admit"])
        # Both external records must agree with the ledger and each other.
        rec = g.reconcile_ledger([{"attempt_id": "u0__a01", "actual_gpu_h": 1.0}],
                                 scheduler_actual_gpu_h=1.0, lease_actual_gpu_h=1.25)
        self.assertFalse(rec["reconciled"])
        self.assertEqual(rec["reason"], "ledger_disagrees_with_lease_record")
        rec = g.reconcile_ledger([{"attempt_id": "u0__a01", "actual_gpu_h": 1.0}],
                                 scheduler_actual_gpu_h=1.1, lease_actual_gpu_h=1.0)
        self.assertFalse(rec["reconciled"])
        self.assertIn(rec["reason"], ("ledger_disagrees_with_scheduler_or_lease_records",
                                      "scheduler_and_lease_records_disagree"))
        rec = g.reconcile_ledger([{"attempt_id": "u0__a01", "actual_gpu_h": 1.0}],
                                 scheduler_actual_gpu_h=1.0, lease_actual_gpu_h=1.0)
        self.assertTrue(rec["reconciled"])
        self.assertTrue(rec["external_sources_verified"])
        self.assertTrue(g.can_admit()["admit"])
        # One admission consumes the reconciliation.
        g.admit("u0", ["TASL-2", "TASL-7"], 1000.0, projected_gpu_h=B.U_MAX_GPU_H)
        self.assertFalse(g._reconciled_this_process)
        self.assertFalse(g.can_admit()["admit"])
        self.assertEqual(g.can_admit()["reason"], "ledger_unreconciled_or_ambiguous")
        g.settle("u0", actual_card_seconds=3600.0, status="complete", outcome=0.0)
        # After spend has changed, a second admission (recovery) refuses until fresh external reconciliation.
        self.assertFalse(g.can_admit()["admit"])
        self.assertEqual(g.can_admit()["reason"], "ledger_unreconciled_or_ambiguous")
        entries = [{"attempt_id": "u0__a01", "actual_gpu_h": 1.0}]
        self.assertTrue(g.reconcile_ledger(entries, scheduler_actual_gpu_h=1.0,
                                           lease_actual_gpu_h=1.0)["reconciled"])
        # Recovery uses the same predicate and boundary: B = 128 - S - Q >= 9.3446785.
        self.assertTrue(g.can_admit()["admit"])
        g.admit("u0__a02", ["TASL-2", "TASL-7"], 2000.0, projected_gpu_h=B.U_MAX_GPU_H)
        g.settle("u0__a02", actual_card_seconds=3600.0, status="complete", outcome=0.0)

    def test_fresh_stage_empty_ledger_reconciles_zero_only_with_external_records(self):
        g = _guard(require_reconciled_ledger=True, require_external_sources=True,
                   deadman_poll_interval_s=0.01)
        self.assertFalse(g.reconcile_ledger([])["reconciled"])
        self.assertFalse(g.reconcile_ledger([], scheduler_actual_gpu_h=0.0)["reconciled"])
        self.assertFalse(g.can_admit()["admit"])
        rec = g.reconcile_ledger([], scheduler_actual_gpu_h=0.0, lease_actual_gpu_h=0.0)
        self.assertTrue(rec["reconciled"])
        self.assertTrue(rec["external_sources_verified"])
        self.assertTrue(g.can_admit()["admit"])
        with tempfile.TemporaryDirectory() as td:
            empty_root = Path(td) / "attempts"
            empty_root.mkdir()
            g2 = _guard(require_reconciled_ledger=True, require_external_sources=True,
                        deadman_poll_interval_s=0.01)
            self.assertFalse(g2.reconcile_attempt_directories([empty_root])["reconciled"])
            rec2 = g2.reconcile_attempt_directories(
                [empty_root], scheduler_actual_gpu_h=0.0, lease_actual_gpu_h=0.0)
            self.assertTrue(rec2["reconciled"])
            self.assertTrue(g2.can_admit()["admit"])
            g3 = _guard(require_reconciled_ledger=True, require_external_sources=True,
                        deadman_poll_interval_s=0.01)
            self.assertFalse(g3.reconcile_ledger(
                [], scheduler_actual_gpu_h=0.1, lease_actual_gpu_h=0.0)["reconciled"])
            self.assertFalse(g3.can_admit()["admit"])

    def test_accounting_and_deadman_start_at_first_acquisition_failed_admit_and_hard_bound(self):
        observed = {}

        def fail_second():
            observed["active_at_second"] = guard.state["active"] is not None
            observed["deadman_alive_at_second"] = bool(
                guard.deadman is not None and guard.deadman.armed and guard.deadman._thread.is_alive())
            observed["Q_at_second"] = guard.state["outstanding_reserved_gpu_h"]
            raise RuntimeError("second acquisition refused")

        guard = _guard(require_reconciled_ledger=True, clock=FakeClock(),
                       deadman_poll_interval_s=0.01)
        guard.reconcile_ledger([{"attempt_id": "prior", "actual_gpu_h": 0.0}])
        reason_states = []
        def slow_release():
            return {"released": False}
        binding = L.D3CLeaseLaunchBinding(
            unit_id="u", budget=guard,
            acquire={L.D3CLeaseLaunchBinding.HOSTS[0]: (lambda: None),
                     L.D3CLeaseLaunchBinding.HOSTS[1]: fail_second},
            release_primary={h: slow_release for h in L.D3CLeaseLaunchBinding.HOSTS},
            release_fallback={h: slow_release for h in L.D3CLeaseLaunchBinding.HOSTS},
            clock=FakeClock(), release_timeout_s=0.02)
        with self.assertRaises(RuntimeError):
            binding.acquire_and_admit(projected_gpu_h=0.5, now=1000.0)
        self.assertEqual(observed["active_at_second"], True)
        self.assertEqual(observed["deadman_alive_at_second"], True)
        self.assertAlmostEqual(observed["Q_at_second"], B.U_MAX_GPU_H)
        abort = binding.last_abort_result
        self.assertIsNotNone(abort)
        self.assertFalse(abort["released"])
        self.assertTrue(abort["release_unconfirmed"])
        self.assertIsNone(abort["settled"])
        self.assertTrue(abort["poller_alive"])
        self.assertIsNotNone(guard.state["active"])
        self.assertIsNotNone(guard.deadman)
        self.assertTrue(guard.deadman.armed)
        self.assertAlmostEqual(guard.state["outstanding_reserved_gpu_h"], B.U_MAX_GPU_H)
        self.assertAlmostEqual(guard.accounting_spend_gpu_h, B.HARD_CHARGE_BOUND_GPU_H)
        # Settle only after the acquired lease release is confirmed.
        try:
            binding.release_primary = {
                h: (lambda: {"released": True}) for h in L.D3CLeaseLaunchBinding.HOSTS}
            binding.release_fallback = {
                h: (lambda: {"released": True}) for h in L.D3CLeaseLaunchBinding.HOSTS}
            done = binding.release_and_settle(status="admission_failed", actual_card_seconds=0.0)
            self.assertTrue(done["released"])
            self.assertEqual(done["settled"]["status"], "admission_failed")
            self.assertFalse(done["settled"]["scientific_outcome_assigned"])
            self.assertEqual(done["settled"]["charged_card_seconds"], B.HARD_CHARGE_BOUND_CARD_SECONDS)
            self.assertAlmostEqual(done["settled"]["charged_card_seconds"] / 3600.0,
                                   B.HARD_CHARGE_BOUND_GPU_H)
            self.assertIsNone(guard.state["active"])
            self.assertIsNone(guard.deadman)
        finally:
            if guard.deadman is not None:
                guard.deadman.stop()
        # Callback-independent host-side hard limit wraps the GPU process on each host.
        self.assertAlmostEqual(B.HARD_CHARGE_BOUND_GPU_H, B.U_MAX_GPU_H + B.H_GPU_H)
        self.assertAlmostEqual(B.HOST_HARD_LIMIT_S,
                               (B.U_MAX_GPU_H * 3600.0) / B.BOTH_HOSTS + 60.0)
        systemd_argv = B.host_hard_limit_argv(["python", "gpu_job.py"], implementation="systemd-run")
        self.assertEqual(systemd_argv[:5], [
            "systemd-run", "--user", "--scope", "-p", f"RuntimeMaxSec={B.HOST_HARD_LIMIT_S:.3f}"])
        self.assertEqual(systemd_argv[-2:], ["python", "gpu_job.py"])
        reaper_argv = B.host_hard_limit_argv(["python", "gpu_job.py"], implementation="reaper")
        self.assertIn(B.HOST_HARD_LIMIT_REAPER.name, " ".join(reaper_argv))
        self.assertIn("--seconds", reaper_argv)
        self.assertIn(f"{B.HOST_HARD_LIMIT_S:.3f}", reaper_argv)
        self.assertEqual(reaper_argv[-2:], ["python", "gpu_job.py"])

    def test_normal_unconfirmed_release_keeps_poller_and_charges_hard_bound(self):
        guard = _guard(require_reconciled_ledger=True, clock=FakeClock(),
                       deadman_poll_interval_s=0.01)
        guard.reconcile_ledger([{"attempt_id": "prior", "actual_gpu_h": 0.0}])
        def stalled():
            return {"released": False}
        binding = L.D3CLeaseLaunchBinding(
            unit_id="u", budget=guard,
            acquire={h: (lambda: None) for h in L.D3CLeaseLaunchBinding.HOSTS},
            release_primary={h: stalled for h in L.D3CLeaseLaunchBinding.HOSTS},
            release_fallback={h: stalled for h in L.D3CLeaseLaunchBinding.HOSTS},
            clock=FakeClock(), release_timeout_s=0.02)
        binding.acquire_and_admit(projected_gpu_h=0.5, now=1000.0)
        try:
            result = binding.release_and_settle(status="complete", actual_card_seconds=10.0,
                                               outcome=0.0)
            self.assertFalse(result["released"])
            self.assertIsNone(result["settled"])
            self.assertTrue(result["poller_alive"])
            self.assertIsNotNone(guard.deadman)
            self.assertTrue(guard.deadman.armed)
            self.assertIsNotNone(guard.state["active"])
            self.assertEqual(result["charge_bound_card_seconds"],
                             B.HARD_CHARGE_BOUND_CARD_SECONDS)
            self.assertAlmostEqual(result["S_gpu_h"], B.HARD_CHARGE_BOUND_GPU_H)
            self.assertAlmostEqual(guard.accounting_spend_gpu_h, B.HARD_CHARGE_BOUND_GPU_H)
        finally:
            if guard.deadman is not None:
                guard.deadman.stop()


class Revision8FinalOutcomeBoundaryTests(unittest.TestCase):
    def test_terminal_audit_scalar_cannot_reach_pre_action_features(self):
        import json
        from r1.c3 import d3c_control as C
        from r1.c3 import d3c_features as F
        terminal_audit_scalar = 0.999999
        rows = [
            {"step": 0, "decision": "baseline", "best_after": 0.5,
             "final_outcome": {"kind": "ok", "value": 0.5}},
            {"step": 1, "decision": "kept", "best_after": 0.6,
             "final_outcome": {"kind": "ok", "value": 0.55}},
            {"step": 2, "decision": "discarded", "best_after": 0.7,
             "final_outcome": {"kind": "ok", "value": 0.65}},
        ]
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "campaign_ledger.jsonl"
            p.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows), encoding="utf-8")
            prefix = C._read_prefix(p, 3)
            self.assertEqual([r["step"] for r in prefix], [0, 1, 2])
            history = F.history_rows_from_prefix(prefix, campaign_id="campaign", sign=1.0)
            self.assertTrue(history)
            self.assertFalse(any(str(row.get("delta_hat")) == str(terminal_audit_scalar)
                                 for row in history))
            # A schema-valid terminal-audit scalar in the current step 3 cannot enter the prefix.
            current = {"step": 3, "decision": "kept", "best_after": 0.7,
                       "final_outcome": {"kind": "ok", "value": terminal_audit_scalar}}
            p2 = Path(td) / "campaign_ledger_with_current.jsonl"
            p2.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows + [current]),
                          encoding="utf-8")
            with self.assertRaises(C.D3CControlError):
                C._read_prefix(p2, 3)
            # build_online_t1 refuses a prefix that contains the current step.
            with self.assertRaises(F.D3CFeatureError):
                F.build_online_t1(
                    rows + [current], campaign_id="campaign", node="mlab_cifar10",
                    spec_suite="c1", metric_direction="maximize", sigma_node=1.0, step=3,
                    proposal_diff="", provenance={}, model_digest="0" * 64)
            # The history guard refuses terminal-audit metadata around a final_outcome scalar.
            g = AI.AuditIsolationGuard(
                unit_id="u", admission_unit_id="u", campaign_id="b4f:K:u", attempt_id="u__a01",
                unit_root=td, policy=AI.PathPolicy(permitted_read_roots=[td], permitted_write_roots=[td]))
            base = {"unit_id": "u", "campaign_id": "b4f:K:u", "attempt_id": "u__a01"}
            for outcome in (
                    {"kind": "ok", "value": terminal_audit_scalar, "terminal_audit": {"score": terminal_audit_scalar}},
                    {"kind": "ok", "value": {"audit_score": terminal_audit_scalar}},
                    {"kind": "ok", "value": terminal_audit_scalar, "audit_seed": 1}):
                with self.assertRaises(AI.AuditIsolationError):
                    g.validate_history([{**base, "final_outcome": outcome}])
