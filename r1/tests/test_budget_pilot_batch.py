"""Non-evidence exercise of P1 against the synthetic scheduler."""
import copy
from dataclasses import replace
from r1.c3 import budget_pilot_policy as policy
from r1.c3.budget_pilot_replay import SyntheticReplay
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
                                             pilot_replay=replay(local))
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


def replay(local, **changes):
    roots = tuple(r for group in pilot.build()["batches"] for r in group)
    def meter(attempts, candidate):
        active = sum(not a.terminal for a in attempts)
        return True, (len(attempts)-active)*1000, active*10000, 560000, 10000 if candidate else 0

    def missing(job):
        raise ValueError("private data must stay private")

    return replace(SyntheticReplay(roots, local.data["roots"], local.stage_digest,
                                   meter, missing, missing), **changes)


def test_commitment(projected):
    doc = stage(projected)
    projection = B.pilot_projection_digest(doc)
    note = b"fixture only"
    doc["scope"]["approved_note_sha256"] = policy.sha(note)
    doc["stage_digest"] = B.manifest_digest(doc)
    raw = B._canonical(doc)
    pins = dict(projection=projection, signed_note=note, note_sha256=policy.sha(note),
                stage_digest=doc["stage_digest"], file_sha256=policy.sha(raw))
    assert B.verify_pilot_bytes(raw, **pins).data == doc
    for field in pins:
        with pytest.raises(B.BatchStop):
            B.verify_pilot_bytes(raw, **dict(pins, **{field: b"bad" if field == "signed_note" else "1"*64}))
    with pytest.raises(B.BatchStop):
        B.verify_pilot_bytes(raw+b"\n", **dict(pins, file_sha256=policy.sha(raw+b"\n")))
    doc["roles"]["local"] = "other"
    assert B.pilot_projection_digest(doc) != projection


def test_generic_monitor_cannot_launch(tmp_path, projected):
    local = bridge.check_stage(stage(projected), projected)
    monitor, adapter, ledger, _ = integration.build(tmp_path, local)
    assert monitor.run_once().frozen and not adapter.starts and not ledger.state()["units"]


def test_rechecks_meter_before_second_intent(tmp_path, projected):
    local = bridge.check_stage(stage(projected), projected)
    def meter(attempts, candidate):
        return True, 65*policy.HOUR-10000, 10000*len(attempts), 10000, 10000
    monitor, adapter, ledger, _ = integration.build(tmp_path, local, pilot_replay=replay(local, meter=meter))
    assert monitor.run_once().frozen and adapter.starts == 1
    assert len(ledger.state()["units"]) == 1


def test_private_check_precedes_charge_and_refill(tmp_path, projected):
    local = bridge.check_stage(stage(projected), projected)
    monitor, adapter, ledger, _ = integration.build(tmp_path, local, pilot_replay=replay(local))
    assert monitor.run_once().submitted == 2
    unit = next(iter(ledger.state()["units"].values()))
    driver = integration.driver_receipt(local, unit["root_id"])
    driver.update(aa=dict(passed=True, pairs=[dict(restore_hash="1"*64, reference_hash="1"*64, passed=True)]))
    adapter.advance(unit["remote_name"], "done", 0, local_receipt=driver)
    result = monitor.run_once()
    assert result.frozen and "pilot terminal" in result.frozen and "private data" not in result.frozen
    assert adapter.starts == 2 and "receipt_record" not in unit


def test_classified_loss_retries_same_root(tmp_path, projected):
    local = bridge.check_stage(stage(projected), projected)
    zeros = (policy.Usage(0, 0, 0, 0, 0),)*2
    check = replay(local, classify=lambda job: ("host_preemption", zeros, False))
    monitor, adapter, ledger, _ = integration.build(tmp_path, local, pilot_replay=check)
    assert monitor.run_once().submitted == 2
    unit = next(iter(ledger.state()["units"].values()))
    adapter.advance(unit["remote_name"], "failed", 1, infrastructure_reason="infrastructure_node",
                    local_receipt=integration.driver_stop(local, unit["root_id"]))
    result = monitor.run_once()
    assert not result.frozen and result.submitted == 1 and unit["attempt"] == 2
    assert len(ledger.state()["units"]) == 2


def complete_pair(local, check, adapter, ledger, private, *, failures=False):
    for unit in ledger.state()["units"].values():
        if unit["state"] != "submitted":
            continue
        root = next(r for r in check.roots if bridge.search_cells(r)[0].start.key == unit["root_id"])
        traces, forecasts = [], {}
        driver = integration.driver_receipt(local, unit["root_id"])
        sha = root["start"]["start_sha256"]
        for cell in bridge.search_cells(root):
            trials = [pilot.trial(cell, i, "failure" if failures else "valid",
                                  kept=not failures and i == 1) for i in range(1, cell.W+1)]
            counts = pilot.P.reconcile(cell, trials)
            forecasts[cell.key] = 0
            audit = [dict(endpoint=endpoint, seed=s, config=config, cell=cell.key,
                          run_sha256=digest([cell.key, s, endpoint]), valid=True)
                     for endpoint, config in (("start", sha), ("terminal", counts["terminal"]))
                     for s in root["audits"]]
            traces.append(dict(trials=trials, counts=counts, start=sha,
                               terminal=counts["terminal"], audit=audit))
        private[unit["job_id"]] = traces, forecasts
        driver.update(start_hash=sha, restore_hash=sha,
                      seed_sets=[[root["start"]["instance"], *root["audits"]]]*4,
                      aa=dict(passed=True, pairs=[dict(restore_hash=sha, reference_hash=sha, passed=True)]),
                      checksums=dict(zip(driver["order"], map(bridge.trace_digest, traces))))
        driver["resources"].update(worker_runs=90, manager_calls=90)
        adapter.advance(unit["remote_name"], "done", 0, local_receipt=driver,
                        charge=dict(gpu_hours=1/3600, cpu_hours=1/3600, money_cny=1.0))


@pytest.mark.parametrize("failures", [False, True])
def test_close_before_next_batch(tmp_path, projected, failures):
    local = bridge.check_stage(stage(projected), projected)
    private = {}
    check = replay(local, private=private.__getitem__)
    monitor, adapter, ledger, _ = integration.build(tmp_path, local, pilot_replay=check, caps={"gpu_hours":65, "cpu_hours":1, "money_cny":560})
    for _ in range(4):
        result = monitor.run_once()
        assert not result.frozen and result.submitted == 2, result
        complete_pair(local, check, adapter, ledger, private, failures=failures)
    result = monitor.run_once()
    if failures:
        assert "pilot closing" in result.frozen and adapter.starts == 8
        assert not ledger.state()["batch_closes"]
    else:
        assert not result.frozen and adapter.starts == 10, result
        assert list(ledger.state()["batch_closes"]) == ["1"]


def test_retry_lost_ack_recovers_current_job(tmp_path, projected):
    local = bridge.check_stage(stage(projected), projected)
    zeros = (policy.Usage(0, 0, 0, 0, 0),)*2
    check = replay(local, classify=lambda job: ("host_preemption", zeros, False))
    monitor, adapter, ledger, _ = integration.build(tmp_path, local, pilot_replay=check)
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    adapter.lose_ack = True
    adapter.advance(unit["remote_name"], "failed", 1, infrastructure_reason="infrastructure_node",
                    local_receipt=integration.driver_stop(local, unit["root_id"]))
    assert monitor.run_once().submitted == 1
    assert not monitor.run_once().frozen and adapter.starts == 3
    assert unit["job_id"] == "syn-3" and unit["remote_name"].endswith("a02")


def test_job_id_drift(tmp_path, projected):
    local = bridge.check_stage(stage(projected), projected)
    zeros = (policy.Usage(0, 0, 0, 0, 0),)*2
    check = replay(local, classify=lambda job: ("host_preemption", zeros, False))
    monitor, adapter, ledger, _ = integration.build(tmp_path, local, pilot_replay=check)
    monitor.run_once()
    unit = next(iter(ledger.state()["units"].values()))
    name = unit["remote_name"]
    adapter.advance(name, "failed", 1, infrastructure_reason="infrastructure_node",
                    local_receipt=integration.driver_stop(local, unit["root_id"]))
    path = adapter._path(name)
    path.write_text(path.read_text().replace("syn-1", "other"))
    assert monitor.run_once().frozen and adapter.starts == 2 and "charge" not in unit


@pytest.mark.parametrize("crash", [True, False])
def test_billing_reentry(tmp_path, projected, crash):
    local = bridge.check_stage(stage(projected), projected)
    private = {}
    check = replay(local, private=private.__getitem__)
    caps = {"gpu_hours":65, "cpu_hours":1, "money_cny":560}
    monitor, adapter, ledger, _ = integration.build(tmp_path, local, pilot_replay=check, caps=caps)
    monitor.run_once()
    complete_pair(local, check, adapter, ledger, private)
    if crash:
        def interrupt(*args):
            raise RuntimeError("interrupted")
        ledger.record_receipt = interrupt
        with pytest.raises(RuntimeError, match="interrupted"):
            monitor.run_once(release_after=True)
        monitor, _, ledger, _ = integration.build(tmp_path, local, pilot_replay=check,
                                                   caps=caps, adapter=adapter)
        assert monitor.run_once().frozen and ledger.state()["charges"]["money_cny"] == 2
        assert adapter.starts == 2
    else:
        assert monitor.run_once().submitted == 2
        name = next(iter(ledger.state()["units"].values()))["remote_name"]
        adapter.advance(name, "done", 0, charge=dict(gpu_hours=66, cpu_hours=0, money_cny=1))
        complete_pair(local, check, adapter, ledger, private)
        assert monitor.run_once().frozen and adapter.starts == 4
