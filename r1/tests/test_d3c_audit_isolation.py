import json
import os
import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from r1.c3 import d3c_audit_isolation as I


class IsolationTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.base = Path(self.td.name)
        self.inputs = self.base / "cleared_inputs"
        self.inputs.mkdir()
        (self.inputs / "train_data.txt").write_text("cleared input\n")
        self.prior_a = self.base / "runs" / "unit_a"
        (self.prior_a / "audits").mkdir(parents=True)
        (self.prior_a / "audits" / "audit-0.json").write_text('{"audit": 1}\n')
        self.unit_b = self.base / "runs" / "unit_b"
        self.unit_b.mkdir(parents=True)
        self.sealed = self.base / "data" / "sealed_test"
        self.sealed.mkdir(parents=True)
        (self.sealed / "labels.json").write_text("sealed\n")
        self.cache = self.base / "shared_cache"
        self.cache.mkdir()
        self.policy = I.PathPolicy(
            permitted_read_roots=[self.inputs],
            permitted_write_roots=[],
            sealed_paths=[self.sealed],
            shared_cache_roots=[self.cache],
        )
        self.guard = I.AuditIsolationGuard(
            unit_id="unit_b", unit_root=self.unit_b, policy=self.policy,
            prior_unit_roots=[self.prior_a],
            prior_audit_roots=[self.prior_a / "audits"],
        )

    def tearDown(self):
        self.td.cleanup()

    def test_allowed_inputs_and_current_unit_reads_and_writes(self):
        self.assertEqual(self.guard.check_read(self.inputs / "train_data.txt"), (self.inputs / "train_data.txt").resolve())
        f = self.unit_b / "ledger.jsonl"
        f.write_text("{}\n")
        self.assertEqual(self.guard.check_read(f), f.resolve())
        self.assertEqual(self.guard.check_write(self.unit_b / "out.txt"), (self.unit_b / "out.txt").resolve())

    def test_prior_audit_and_campaign_reads_refused(self):
        with self.assertRaises(I.AuditIsolationError):
            self.guard.check_read(self.prior_a / "audits" / "audit-0.json")
        with self.assertRaises(I.AuditIsolationError):
            self.guard.check_read(self.prior_a / "ledger.jsonl")
        with self.assertRaises(I.AuditIsolationError):
            self.guard.check_write(self.prior_a / "new.txt")

    def test_symlink_and_hardlink_escape_refused(self):
        link = self.unit_b / "link_to_audit"
        os.symlink(self.prior_a / "audits" / "audit-0.json", link)
        with self.assertRaises(I.AuditIsolationError):
            self.guard.check_read(link)
        hl = self.unit_b / "hardlink_audit"
        os.link(self.prior_a / "audits" / "audit-0.json", hl)
        with self.assertRaises(I.AuditIsolationError):
            self.guard.check_read(hl)
        with self.assertRaises(I.AuditIsolationError):
            self.guard.check_write(hl)

    def test_sealed_outside_allowlist_and_cache_refused(self):
        with self.assertRaises(I.AuditIsolationError):
            self.guard.check_read(self.sealed / "labels.json")
        other = self.base / "other.txt"; other.write_text("x")
        with self.assertRaises(I.AuditIsolationError):
            self.guard.check_read(other)
        cached = self.cache / "features.json"; cached.write_text("{}")
        with self.assertRaises(I.AuditIsolationError):
            self.guard.check_read(cached)
        with self.assertRaises(I.AuditIsolationError):
            self.guard.check_write(self.cache / "new.json")

    def test_history_only_current_unit_no_audit_fields(self):
        ok = self.guard.validate_history([{"unit_id": "unit_b", "step": 1, "decision": "kept"},
                                          {"unit_id": "unit_b", "step": 2, "decision": "discarded"}])
        self.assertEqual(len(ok), 2)
        with self.assertRaises(I.AuditIsolationError):
            self.guard.validate_history([{"unit_id": "unit_a", "step": 1}])
        with self.assertRaises(I.AuditIsolationError):
            self.guard.validate_history([{"unit_id": "unit_b", "audit_result": 0.5}])
        with self.assertRaises(I.AuditIsolationError):
            self.guard.validate_history([{"unit_id": "unit_b", "imported_from": "unit_a"}])

    def test_audit_reuse_same_unit_same_tree_only(self):
        self.assertTrue(self.guard.allow_audit_reuse(source_unit_id="unit_b", current_unit_id="unit_b", same_tree=True))
        with self.assertRaises(I.AuditIsolationError):
            self.guard.allow_audit_reuse(source_unit_id="unit_a", current_unit_id="unit_b", same_tree=True)
        with self.assertRaises(I.AuditIsolationError):
            self.guard.allow_audit_reuse(source_unit_id="unit_b", current_unit_id="unit_b", same_tree=False)

    def test_fresh_roots_and_retry_retry_cannot_consume_prior(self):
        fresh_a = I.make_fresh_unit_root(self.base / "runs", "retry_1")
        (fresh_a / "audits").mkdir()
        (fresh_a / "audits" / "a.json").write_text("{}")
        with self.assertRaises(I.AuditIsolationError):
            I.make_fresh_unit_root(self.base / "runs", "retry_1")
        fresh_b = I.make_fresh_unit_root(self.base / "runs", "retry_2")
        g2 = I.AuditIsolationGuard(unit_id="retry_2", unit_root=fresh_b, policy=self.policy,
                                   prior_unit_roots=[self.prior_a, fresh_a],
                                   prior_audit_roots=[fresh_a / "audits"])
        with self.assertRaises(I.AuditIsolationError):
            g2.check_read(fresh_a / "audits" / "a.json")
        with self.assertRaises(I.AuditIsolationError):
            g2.check_read(self.prior_a / "audits" / "audit-0.json")

    def test_policy_round_trip(self):
        doc = {"schema": I.SCHEMA, "permitted_read_roots": [str(self.inputs)],
               "permitted_write_roots": [], "sealed_paths": [str(self.sealed)],
               "sealed_markers": list(I.DEFAULT_SEALED_MARKERS),
               "shared_cache_roots": [str(self.cache)]}
        p = I.PathPolicy.from_mapping(doc)
        self.assertEqual(len(p.permitted_read_roots), 1)

    def test_nested_audit_outcome_keys_refused_recursively(self):
        with self.assertRaises(I.AuditIsolationError):
            self.guard.validate_history([{"unit_id": "unit_b", "meta": {"audit_result": 0.5}}])
        with self.assertRaises(I.AuditIsolationError):
            self.guard.validate_history([{"unit_id": "unit_b", "provenance": {"terminal_audit": "x"}}])
        with self.assertRaises(I.AuditIsolationError):
            self.guard.validate_history([{"unit_id": "unit_b", "rows": [{"nested": {"outcome": 1}}]}])
        ok = self.guard.validate_history([{"unit_id": "unit_b", "meta": {"step": 2, "decision": "kept"}}])
        self.assertEqual(len(ok), 1)

    def test_cross_attempt_audit_reuse_refused(self):
        g = I.AuditIsolationGuard(unit_id="unit_b", unit_root=self.unit_b, policy=self.policy,
                                  prior_unit_roots=[self.prior_a],
                                  prior_audit_roots=[self.prior_a / "audits"],
                                  current_attempt_id="attempt-2")
        self.assertTrue(g.allow_audit_reuse(source_unit_id="unit_b", current_unit_id="unit_b",
                                            same_tree=True, source_attempt_id="attempt-2",
                                            current_attempt_id="attempt-2"))
        with self.assertRaises(I.AuditIsolationError):
            g.allow_audit_reuse(source_unit_id="unit_b", current_unit_id="unit_b", same_tree=True,
                                source_attempt_id="attempt-1", current_attempt_id="attempt-2")
        with self.assertRaises(I.AuditIsolationError):
            g.allow_audit_reuse(source_unit_id="unit_b", current_unit_id="unit_b", same_tree=True,
                                source_attempt_id="attempt-1")
        with self.assertRaises(I.AuditIsolationError):
            g.allow_audit_reuse(source_unit_id="unit_b", current_unit_id="unit_b", same_tree=True,
                                current_attempt_id="attempt-1")


if __name__ == "__main__":
    unittest.main()
