"""Non-evidence exercise of P1 against the unchanged scheduler."""
import copy
import pytest

from r1.batch import interop, policy as B
from r1.c3 import budget_pilot_batch as bridge
from r1.c3.budget_pilot import PilotStop, digest
from r1.tests import test_budget_pilot as pilot, test_batch_integration as integration


@pytest.fixture(scope="module")
def projected():
    roster = pilot.build()
    reg = pilot.registry()
    costs = {s.key: dict(device_seconds=10, cpu_seconds=10, tokens=0,
                         reserved_charge=10, currency="CNY") for s in pilot.starts()}
    return bridge.project_roots(roster, digest(roster), pilot.starts(), roster["master"],
                                reg, digest(reg), costs)


def stage(projected):
    doc = integration.local_data(n=56, size=8, paired=True, stage_type="paper_b_t0_budget_pilot")
    doc["roots"] = copy.deepcopy(projected)
    doc["retry"]["allowlist"] = ["infrastructure_node", "infrastructure_card"]
    caps = {"worker_runs": 5040, "manager_calls": 17920}
    doc["accounting"] = dict(caps=caps, formulas={k: f"sum({k})" for k in caps})
    doc["stage_digest"] = B.manifest_digest(doc)
    return doc


def test_pilot_projection_and_lost_ack(tmp_path, projected):
    local = bridge.check_stage(stage(projected), projected)
    adapter = integration.SyntheticAdapter(tmp_path / "sched", lose_ack=True)
    monitor, _, ledger, _ = integration.build(tmp_path, local, adapter=adapter,
                                             accounting={"require_independent_charge": False})
    assert interop.batches(monitor.manifest) == [
        [r["root_id"] for r in projected[i:i+8]] for i in range(0, 56, 8)]
    assert len(monitor.manifest.roots) == 56
    assert all(len(r.local["children"]) == 4 for r in monitor.manifest.roots)
    assert monitor.run_once().submitted >= 1
    monitor.run_once()
    assert 1 <= len(ledger.state()["units"]) <= 2
    assert all(u["attempt"] == 1 for u in ledger.state()["units"].values())
    assert ledger.frozen() is None


def test_drift_and_missing_pilot_caps(projected):
    doc = stage(projected)
    for mutate in (lambda d: d["roots"][0]["children"].reverse(),
                   lambda d: d["batch"].update(concurrency=1),
                   lambda d: d["retry"]["allowlist"].append("infrastructure_lost_ack"),
                   lambda d: d["accounting"]["caps"].update(worker_runs=5041)):
        candidate = copy.deepcopy(doc)
        mutate(candidate)
        candidate["stage_digest"] = B.manifest_digest(candidate)
        with pytest.raises(PilotStop):
            bridge.check_stage(candidate, projected)
    doc["scope"]["approved_note_sha256"] = "9" * 64
    assert B.manifest_digest(doc) != doc["stage_digest"]
    for field in ("f_worker_runs", "s_manager_calls", "f40_shortfalls", "stage_retries"):
        candidate = copy.deepcopy(doc)
        candidate["accounting"]["caps"][field] = 1
        candidate["accounting"]["formulas"][field] = f"sum({field})"
        candidate["stage_digest"] = B.manifest_digest(candidate)
        with pytest.raises(B.BatchStop, match="unsupported accounting"):
            B.parse_manifest(candidate)
