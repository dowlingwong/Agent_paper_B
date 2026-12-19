"""Revision 4 integration tests: the actual D.3c search, cache and history consumers
call the AuditIsolationGuard in front of their reads/writes and refuse earlier-arm/attempt audits."""
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from r1.c3 import d3c_audit as A
from r1.c3 import d3c_audit_isolation as I
from r1.c3 import d3c_namespaces as N
from r1.c3 import d3c_control as CC
from r1.c3 import d3c_production as PX


class _GuardBase(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.base = Path(self.td.name)
        self.inputs = self.base / "cleared_inputs"
        self.inputs.mkdir()
        self.prior_audit = self.base / "prior" / "audits"
        self.prior_audit.mkdir(parents=True)
        (self.prior_audit / "audit.json").write_text('{"audit": 1}\n')
        self.prior_unit = self.base / "prior"
        self.shared_cache = self.base / "shared_cache"
        self.shared_cache.mkdir()
        (self.shared_cache / "features.jsonl").write_text("{}\n")
        self.current_root = self.base / "runs" / "unit"
        self.current_root.mkdir(parents=True)
        self.policy = I.PathPolicy(
            permitted_read_roots=[self.inputs],
            sealed_paths=[self.base / "sealed"],
            shared_cache_roots=[self.shared_cache],
        )
        self.guard = I.AuditIsolationGuard(
            unit_id="mlgym_fmnist__s71013",
            admission_unit_id="mlgym_fmnist__s71013",
            campaign_id="d3c:A2:mlgym_fmnist__s71013",
            attempt_id="attempt-1",
            unit_root=self.current_root, policy=self.policy,
            prior_unit_roots=[self.prior_unit], prior_audit_roots=[self.prior_audit],
        )

    def tearDown(self):
        self.td.cleanup()


class SearchConsumerIntegrationTests(_GuardBase):
    def _campaign(self, node_dir):
        class H:
            def __init__(self): self.calls = []
            def run_v2_diff_campaign(self, *args, **kwargs):
                self.calls.append((args, kwargs))
                return "ok"
        harness = H()
        launch = SimpleNamespace(arms=["A0"], nodes=["mlgym_fmnist"], W=20, llm_call_cap=80,
                                 node_spec_sha256={"mlgym_fmnist": None}, verify_seeds=None)
        node_spec = SimpleNamespace(raw_sha256=None)
        adapter = PX.ProductionHarnessCampaign(
            harness=harness, launch=launch, node_spec=node_spec, node_dir=node_dir,
            manager=None, limits=None, controllers={}, keep_rules={},
            unisolated_reason="test", interpreter="python3",
            isolation_guard=self.guard)
        return adapter.campaign("A0", "mlgym_fmnist", 71013), harness

    def test_search_consumer_guard_allows_current_and_refuses_prior_audit(self):
        node_dir = self.inputs / "node"
        node_dir.mkdir()
        runs_root = self.current_root / "search" / "runs"
        runs_root.mkdir(parents=True)
        campaign, harness = self._campaign(node_dir)
        self.assertEqual(campaign(runs_root=runs_root, record_gate=lambda rec: None), "ok")
        self.assertEqual(len(harness.calls), 1)
        # a later campaign/attempt pointing its node tree at an earlier audit root is refused
        campaign_bad, harness_bad = self._campaign(self.prior_audit)
        with self.assertRaises(I.AuditIsolationError):
            campaign_bad(runs_root=self.current_root / "search2" / "runs", record_gate=lambda rec: None)
        self.assertEqual(harness_bad.calls, [])


class CacheConsumerIntegrationTests(_GuardBase):
    def test_cache_consumer_refuses_prior_and_shared_cache_paths(self):
        current_cache = self.current_root / "audits" / "cache.jsonl"
        cache = A.Cache(current_cache, isolation_guard=self.guard)
        seed = N.audit_seed(71013, 0)
        run = A.Run(seed=seed, metric=0.5, run_sha256="a" * 64, seconds=1.0)
        cache.put("mlgym_fmnist", "b" * 64, run)
        self.assertIsNotNone(A.Cache(current_cache, isolation_guard=self.guard).get(
            "mlgym_fmnist", "b" * 64, seed))
        with self.assertRaises(I.AuditIsolationError):
            A.Cache(self.prior_audit / "cache.jsonl", isolation_guard=self.guard)
        with self.assertRaises(I.AuditIsolationError):
            A.Cache(self.shared_cache / "cache.jsonl", isolation_guard=self.guard)

    def test_production_audit_guard_refuses_prior_campaign_before_audit(self):
        spec = SimpleNamespace(worker={"host": "tasl2", "gpu_uuid": "GPU-x"},
                               gpu_models={"mlgym_fmnist": "RTX 4090"})
        runtime = {"audit_placement": {"host": "tasl2", "gpu_uuid": "GPU-x", "gpu_model": "RTX 4090",
                                        "serial": True, "proposer_audits": False}}
        with self.assertRaises(I.AuditIsolationError):
            PX.run_production_audit(
                spec, runtime, self.prior_audit, self.current_root / "audits" / "out",
                node="mlgym_fmnist", seed=71013,
                runner=lambda *a, **k: [], code_state_hasher=lambda *a, **k: "0" * 64,
                isolation_guard=self.guard)


class HistoryConsumerIntegrationTests(_GuardBase):
    def _controller(self, ledger_path):
        prior = SimpleNamespace(version="test-prior")
        return CC.D3CController(
            prior, arm="A2", node="mlgym_fmnist", campaign_id="d3c:A2:mlgym_fmnist__s71013",
            spec_suite="mlgym_fmnist", metric_direction="maximize", sigma_node=0.004,
            model_digest="c" * 64, ledger_path=ledger_path, isolation_guard=self.guard)

    def test_history_consumer_reads_only_current_attempt_live_ledger_prefix(self):
        ledger = self.current_root / "ledger" / "campaign_ledger.jsonl"
        ledger.parent.mkdir(parents=True)
        row = {"schema": "trackg_v2_diff_campaign_ledger/v1", "step": 0, "decision": "baseline",
               "best_after": 0.5, "final_outcome": {"kind": "ok", "value": 0.5}}
        ledger.write_text(json.dumps(row) + "\n", encoding="utf-8")
        context = SimpleNamespace(step=1, to_record=lambda: {})
        rows = self._controller(ledger)._prefix(context)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["step"], 0)
        # a path under an earlier campaign/audit root is refused before reading
        prior_ledger = self.prior_audit / "campaign_ledger.jsonl"
        prior_ledger.write_text(json.dumps(row) + "\n", encoding="utf-8")
        with self.assertRaises(I.AuditIsolationError):
            self._controller(prior_ledger)._prefix(context)
        # a row claiming another campaign or carrying a nested audit key is refused
        ledger.write_text(json.dumps({**row, "campaign_id": "d3c:A2:other__s1"}) + "\n", encoding="utf-8")
        with self.assertRaises(I.AuditIsolationError):
            self._controller(ledger)._prefix(context)
        ledger.write_text(json.dumps({**row, "meta": {"audit_result": 1.0}}) + "\n", encoding="utf-8")
        with self.assertRaises(I.AuditIsolationError):
            self._controller(ledger)._prefix(context)


if __name__ == "__main__":
    unittest.main()
