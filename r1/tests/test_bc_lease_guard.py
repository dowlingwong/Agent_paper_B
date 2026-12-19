"""Module-level tests for the canonical bc_lease_guard module.

One suite, run once against the module itself (independent of the two stage
adapters).  Synthetic CPU-only tests: no launch, lease, GPU, campaign, model or
protected data read.
"""
from __future__ import annotations

import json
import tempfile
import time
import unittest
from pathlib import Path

from r1.c3 import bc_lease_guard as BG


class BoundedReleaseTests(unittest.TestCase):
    def test_two_channel_share_one_deadline_and_confirmation_rule(self):
        calls = []

        def slow_primary():
            calls.append("primary")
            time.sleep(0.20)
            return {"released": True}

        def slow_fallback():
            calls.append("fallback")
            time.sleep(0.20)
            return {"released": True}

        started = time.monotonic()
        result = BG.bounded_two_channel_release(slow_primary, slow_fallback, 0.05)
        elapsed = time.monotonic() - started
        self.assertLessEqual(elapsed, 0.09, elapsed)
        self.assertEqual(calls, ["primary", "fallback"])
        self.assertFalse(result["released"])
        self.assertFalse(result["confirmed"])
        self.assertTrue(result["fallback_stalled_at_bound"])

    def test_stalled_primary_falls_back_inside_one_deadline(self):
        calls = []

        def stalled_primary():
            calls.append("primary")
            time.sleep(0.20)
            return {"released": True}

        def fallback():
            calls.append("fallback")
            return {"released": True}

        started = time.monotonic()
        result = BG.bounded_two_channel_release(stalled_primary, fallback, 0.05)
        elapsed = time.monotonic() - started
        self.assertLessEqual(elapsed, 0.09, elapsed)
        self.assertEqual(calls, ["primary", "fallback"])
        self.assertTrue(result["released"])
        self.assertTrue(result["confirmed"])
        self.assertEqual(result["channel"], "fallback")

    def test_refusal_and_exception_are_unconfirmed(self):
        refused = BG.bounded_two_channel_release(
            lambda: {"released": False}, lambda: {"released": False}, 0.05)
        self.assertFalse(refused["released"])
        self.assertFalse(refused["confirmed"])
        failed = BG.bounded_two_channel_release(
            lambda: (_ for _ in ()).throw(RuntimeError("down")),
            lambda: {"released": True}, 0.05)
        self.assertTrue(failed["released"])
        self.assertEqual(failed["channel"], "fallback")
        calls = BG.bounded_release_callbacks(
            lambda unit, reason: {"released": False},
            lambda unit, reason: {"released": True}, "u", "reason", 0.05)
        self.assertTrue(calls["released"])
        self.assertIn("used_fallback_release", calls["errors"])

    def test_multi_host_release_runs_from_one_detection_instant(self):
        def slow():
            time.sleep(0.20)
            return {"released": True}

        def fast():
            return {"released": True}

        started = time.monotonic()
        results = BG.bounded_release_hosts(
            ["h1", "h2"], {"h1": slow, "h2": fast},
            {"h1": slow, "h2": fast}, 0.05)
        elapsed = time.monotonic() - started
        self.assertLessEqual(elapsed, 0.09, elapsed)
        self.assertFalse(results["h1"]["released"])
        self.assertFalse(results["h1"]["confirmed"])
        self.assertTrue(results["h2"]["released"])
        self.assertTrue(results["h2"]["confirmed"])


class DeadmanTests(unittest.TestCase):
    def test_deadman_confirms_only_on_evidence_and_calls_before_release(self):
        events = []

        def before(unit_id, reason):
            events.append(("stop", unit_id, reason))

        def primary(unit_id, reason):
            events.append(("primary", unit_id, reason))
            return {"released": False}

        def fallback(unit_id, reason):
            events.append(("fallback", unit_id, reason))
            return {"released": True}

        dm = BG.DeadmanLeaseRelease(
            "u", ["h1", "h2"], primary_release=primary,
            fallback_release=fallback, detection_latency_s=5.0,
            release_bound_s=54.0, poll_interval_s=1.0,
            total_bound_s=60.0, bound_includes_poll=False,
            include_poll_in_worst_case=True, clock=lambda: 1000.0,
            before_release=before)
        dm.arm(1000.0)
        self.assertFalse(dm.check(1004.0)["released"])
        snap = dm.check(1005.0)
        self.assertTrue(snap["released"])
        self.assertTrue(dm.released)
        self.assertEqual(events[0][0], "stop")
        self.assertEqual(events[1][0], "primary")
        self.assertEqual(events[2][0], "stop")
        self.assertEqual(events[3][0], "fallback")
        self.assertEqual(dm.result["worst_case_extra_card_seconds"], 120.0)
        self.assertAlmostEqual(dm.result["detected_after_s"], 5.0)
        dm.stop()
        self.assertFalse(dm.armed)

    def test_unconfirmed_deadman_release_keeps_poller_unreleased(self):
        def refused(unit_id, reason):
            return {"released": False}

        dm = BG.DeadmanLeaseRelease(
            "u", ["h"], primary_release=refused, fallback_release=refused,
            detection_latency_s=0.0, release_bound_s=0.05, poll_interval_s=0.01,
            total_bound_s=60.0, bound_includes_poll=False,
            include_poll_in_worst_case=True, clock=lambda: 1000.0)
        dm.arm(1000.0)
        snap = dm.check(1001.0)
        self.assertFalse(snap["released"])
        self.assertFalse(dm.released)
        self.assertTrue(snap["armed"])

    def test_deadman_bound_conventions_reject_over_bound(self):
        with self.assertRaises(ValueError):
            BG.DeadmanLeaseRelease(
                "u", ["h"], primary_release=lambda *_: {"released": True},
                fallback_release=lambda *_: {"released": True},
                detection_latency_s=5.0, release_bound_s=55.0,
                poll_interval_s=1.0, total_bound_s=60.0,
                bound_includes_poll=False)
        dm = BG.DeadmanLeaseRelease(
            "u", ["h"], primary_release=lambda *_: {"released": True},
            fallback_release=lambda *_: {"released": True},
            detection_latency_s=5.0, release_bound_s=55.0,
            poll_interval_s=1.0, total_bound_s=60.0,
            bound_includes_poll=True, include_poll_in_worst_case=False)
        self.assertLessEqual(
            dm.snapshot()["worst_case_extra_card_seconds"] + dm.poll_interval_s, 60.0)

    def test_deadman_bound_includes_poll_rejects_poll_above_release_bound(self):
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
        self.assertLessEqual(
            dm.detection_latency_s + dm.poll_interval_s
            + dm.effective_release_timeout_s, 60.0)


class AdmissionLedgerRecoveryTests(unittest.TestCase):
    def _decide(self, **overrides):
        base = dict(
            projected_gpu_h=0.5, u_max_gpu_h=1.0, balance_gpu_h=2.1,
            reserve_gpu_h=2.0, stopped=False, stop_reason=None,
            ledger_reconciled=True, ledger_detail=None,
            primary_release_present=True, fallback_release_present=True)
        base.update(overrides)
        return BG.admission_decision(**base)

    def test_admission_predicate_refuses_nonfinite_negative_oversize_and_missing_callbacks(self):
        for value in (float("nan"), float("inf"), -0.1, "bad"):
            self.assertFalse(self._decide(projected_gpu_h=value)["admit"])
        self.assertFalse(self._decide(projected_gpu_h=1.0001)["admit"])
        self.assertFalse(self._decide(ledger_reconciled=False)["admit"])
        self.assertFalse(self._decide(primary_release_present=False)["admit"])
        self.assertFalse(self._decide(fallback_release_present=False)["admit"])
        self.assertFalse(self._decide(balance_gpu_h=1.999)["admit"])
        self.assertTrue(self._decide(balance_gpu_h=2.0)["admit"])

    def test_ledger_reconciliation_refuses_duplicate_unknown_and_invalid(self):
        good = BG.reconcile_ledger_entries([
            {"attempt_id": "u__a01", "actual_gpu_h": 1.25},
            {"attempt_id": "v__a01", "actual_card_seconds": 3600.0},
        ], allow_empty=True)
        self.assertTrue(good["reconciled"])
        self.assertAlmostEqual(good["reconciled_actual_gpu_h"], 2.25)
        self.assertFalse(BG.reconcile_ledger_entries(
            [{"attempt_id": "a", "actual_gpu_h": 1.0},
             {"attempt_id": "a", "actual_gpu_h": 1.0}])["reconciled"])
        self.assertFalse(BG.reconcile_ledger_entries(
            [{"attempt_id": "a", "actual_gpu_h": 1.0, "status": "mystery"}])["reconciled"])
        self.assertFalse(BG.reconcile_ledger_entries(
            [{"attempt_id": "a", "actual_gpu_h": float("nan")}])["reconciled"])
        self.assertFalse(BG.reconcile_ledger_entries(
            [{"attempt_id": "a", "actual_gpu_h": 1.0}],
            scheduler_actual_gpu_h=2.0)["reconciled"])
        self.assertFalse(BG.reconcile_ledger_entries(
            [], allow_empty=False)["reconciled"])
        self.assertTrue(BG.reconcile_ledger_entries([], allow_empty=True)["reconciled"])

    def test_ledger_charged_fallback_is_parameterised(self):
        gpu_entry = {"attempt_id": "u__a01", "status": "complete", "charged_gpu_h": 1.0}
        ok = BG.reconcile_ledger_entries([gpu_entry])
        self.assertTrue(ok["reconciled"])
        self.assertAlmostEqual(ok["reconciled_actual_gpu_h"], 1.0)
        refused = BG.reconcile_ledger_entries(
            [gpu_entry], allow_charged_fallback=False)
        self.assertFalse(refused["reconciled"])
        self.assertIn("invalid_actual_spend", refused["reason"])
        card_entry = {"attempt_id": "v__a01", "status": "complete",
                      "charged_card_seconds": 3600.0}
        self.assertTrue(BG.reconcile_ledger_entries([card_entry])["reconciled"])
        self.assertFalse(BG.reconcile_ledger_entries(
            [card_entry], allow_charged_fallback=False)["reconciled"])
        with tempfile.TemporaryDirectory() as td:
            child = Path(td) / "attempts" / "w__a01"
            child.mkdir(parents=True)
            (child / "terminal.json").write_text(json.dumps({
                "unit_id": "w", "attempt_id": "w__a01", "status": "complete",
                "charged_gpu_h": 0.5}) + "\n")
            self.assertTrue(BG.scan_attempt_directories(
                [Path(td) / "attempts"])["reconciled"])
            self.assertFalse(BG.scan_attempt_directories(
                [Path(td) / "attempts"],
                allow_charged_fallback=False)["reconciled"])

    def test_directory_scan_accumulates_and_refuses_unknown_directory_or_state(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            root_a = base / "attempts_a"
            root_b = base / "attempts_b"
            for root, name, value in (
                    (root_a, "u__a01", 1.0), (root_b, "v__a01", 0.5)):
                child = root / name
                child.mkdir(parents=True)
                (child / "terminal.json").write_text(json.dumps({
                    "unit_id": name.rsplit("__", 1)[0],
                    "attempt_id": name, "status": "complete",
                    "actual_gpu_h": value, "actual_card_seconds": value * 3600.0,
                    "completed_arms": [], "outcome": 0.0}) + "\n")
            ok = BG.scan_attempt_directories([root_a, root_b], allow_empty=True)
            self.assertTrue(ok["reconciled"])
            self.assertAlmostEqual(ok["reconciled_actual_gpu_h"], 1.5)

            orphan = root_a / "u__a02"
            orphan.mkdir()
            (orphan / "admission.json").write_text("{}\n")
            bad = BG.scan_attempt_directories([root_a], allow_empty=True)
            self.assertFalse(bad["reconciled"])
            self.assertIn("attempt_directory_without_terminal", bad["reason"])

            orphan_alt = base / "attempts_c" / "u__a03"
            orphan_alt.mkdir(parents=True)
            (orphan_alt / "terminal.json").write_text(json.dumps({
                "attempt_id": "u__a03", "status": "unknown_state",
                "actual_gpu_h": 0.0}) + "\n")
            bad2 = BG.scan_attempt_directories([base / "attempts_c"], allow_empty=True)
            self.assertFalse(bad2["reconciled"])
            self.assertIn("terminal_unknown_state", bad2["reason"])

    def _receipt_entry(self, attempt_id="u__a01", **extra):
        term = {
            "unit_id": "u", "attempt_id": attempt_id, "status": "stopped",
            "receipt_kind": "zero_exposure_admission_failure_receipt",
            "admission_failed": True,
            "completed_arms": [], "outcome": None,
            "scientific_outcome_assigned": False,
            "actual_gpu_h": 0.0,
            "zero_exposure": {
                "proposer_requests": 0, "sidecar_requests": 0,
                "campaign_ledger_records": 0, "data_reads": 0,
                "audit_reads": 0, "no_proposer_request": True,
                "no_sidecar_request": True,
                "no_campaign_ledger_record": True, "no_data_read": True,
                "no_audit_read": True,
            },
        }
        term.update(extra)
        entry = {k: term[k] for k in ("attempt_id", "unit_id", "status",
                                      "completed_arms", "outcome")}
        entry["exposed"] = False
        entry["receipt"] = term
        return entry

    def test_recovery_requires_one_explicit_zero_exposure_receipt(self):
        first = BG.check_recovery_eligibility("u", "u__a01", [])
        self.assertTrue(first["allow"])
        generic = {
            "attempt_id": "u__a01", "unit_id": "u", "status": "interrupted",
            "completed_arms": [], "outcome": None, "exposed": False,
            "receipt": {"unit_id": "u", "attempt_id": "u__a01",
                        "status": "interrupted", "completed_arms": [],
                        "actual_gpu_h": 0.2,
                        "error": "RuntimeError: mid-arm failure"},
        }
        refused = BG.check_recovery_eligibility("u", "u__a02", [generic])
        self.assertFalse(refused["allow"])
        allowed = BG.check_recovery_eligibility("u", "u__a02", [self._receipt_entry()])
        self.assertTrue(allowed["allow"])
        consumed = BG.check_recovery_eligibility(
            "u", "u__a02", [self._receipt_entry(), self._receipt_entry("u__a02")])
        self.assertFalse(consumed["allow"])
        second = BG.check_recovery_eligibility(
            "u", "u__a03", [self._receipt_entry(), self._receipt_entry("u__a02")])
        self.assertFalse(second["allow"])
        exposed_receipt = self._receipt_entry(completed_arms=["b4f:K:u"])
        self.assertFalse(
            BG.check_recovery_eligibility("u", "u__a02", [exposed_receipt])["allow"])


if __name__ == "__main__":
    unittest.main()
