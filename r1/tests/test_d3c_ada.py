from dataclasses import replace
from unittest.mock import Mock
import pytest
from r1.c3 import d3c_ada as a
from r1.tests import test_d3c_outcome as fixture
from r1.tests.test_d3c_revision6 import _guard, FakeClock


def receipt(arm, runs=1, audits=10, foreign=False):
    workers = [f"w{i}" for i in range(runs)]
    physical = [f"a{i}" for i in range(audits)]
    windows = [a.Window(0, 1, "", "admission", (), 0, True)]
    for i, rid in enumerate(workers + physical, 1):
        phase = "worker" if rid in workers else "audit"
        owned = [(phase, rid, "ctx", 512, True)]
        if arm == "A5":
            owned.append(("A5", "svc", "idle", 8000, False))
        windows.append(a.Window(i, i+1, rid, phase, tuple(owned), int(i == 1 and foreign), True))
    windows.append(a.Window(i+1, i+2, "", "end", (), 0, True))
    return dict(windows=windows, worker_ids=workers, audit_ids=physical,
                authorized={p[:3] for w in windows for p in w.owned})


def test_history():
    key = (a.c7.NODES[0], 71001, "A5")
    r = receipt("A5")
    flags = a.replay(key, **r)
    assert flags["card_to_itself"] and not flags["sole"]
    assert not a.replay(key, **receipt("A5", foreign=True))["card_to_itself"]
    w = r["windows"][1]
    for bad in [replace(w, verified=None), replace(w, start_ns=0), replace(w, owned=w.owned[:1]),
                replace(w, owned=(w.owned[0], ("A5", "svc", "idle", 8000, True))),
                replace(w, foreign_count=None), replace(w, run="other")]:
        r["windows"][1] = bad
        with pytest.raises(ValueError):
            a.replay(key, **r)


def test_events():
    for n in a.SLOWEST:
        for phase in ("proposal", "audit"):
            assert a.resource_event(n, phase, False, oom=True) == "8.4_reconcile"
            assert a.resource_event(n, phase, False) is None
        assert a.resource_event(n, "proposal", True) == 3*a.SLOWEST[n]
        assert a.resource_event(n, "proposal", True, timeout=True) == "charge_proposal"
        for phase in ("audit", "baseline", "service"):
            assert a.resource_event(n, phase, True, oom=True) == "STOP"
        with pytest.raises(ValueError):
            a.resource_event(n, "proposal", None)


def test_sensitivity():
    source = fixture._sigma_source()
    t = a.c7.build_table(*fixture._design(), sigma_node=fixture._sigma(),
                         sigma_source=source, baseline_policy="counted_in_w")
    receipts = {}
    for row in t["rows"]:
        n, s, arm = k = tuple(row[f] for f in ("node", "instance_seed", "arm"))
        n_keep = (0, 5, 6)[a.c7.NODES.index(n)]
        receipts[k] = receipt(arm, row["worker_runs"],
                              10 if row["start_config_hash"] == row["final_config_hash"] else 20,
                              arm == "A0" and s-a.c7.INSTANCE_BLOCKS[n][0] >= n_keep)
    result = a.analyse(t, receipts, sigma_source=source)
    rows = result["sensitivity"]
    assert len(rows) == 15
    assert [r["status"] for r in rows[::5]] == ["no_pairs", "too_few_pairs", "reduced"]
    assert all(r["n"] == 12 for r in rows[2::5])
    assert all(v["A5"]["sole"] == 0 for v in result["counts"].values())
    receipts.popitem()
    with pytest.raises(ValueError):
        a.analyse(t, receipts, sigma_source=source)


def test_one_uuid():
    broker = Mock()
    broker.acquire_if_armed.return_value = True
    broker.close_primary.return_value = {"released": True, "confirmed": True}
    clock = FakeClock()
    lease = a.AdaLease(index=6, uuid="GPU-12345678-1234-1234-1234-123456789abc",
                       broker=broker, budget=_guard(require_reconciled_ledger=True), unit_id="unit", clock=clock)
    with pytest.raises(ValueError):
        lease.acquire_and_admit(projected_gpu_h=3)
    lease.budget.reconcile_ledger([{"attempt_id": "prior", "actual_gpu_h": 0.1}])
    result = lease.acquire_and_admit(projected_gpu_h=1)
    assert len(result["hosts"]) == 1
    broker.acquire_if_armed.assert_called_once()
    clock.value += 1
    assert lease.release_and_settle(actual_card_seconds=1)["released"]


def test_foreign_only_after_proposal():
    r = receipt("A2", runs=2)
    key = (a.c7.NODES[0], 71001, "A2")
    r["windows"][3] = replace(r["windows"][3], foreign_count=1)
    assert a.classify_run(key, r, "w1", "proposal", timeout=True) == "charge_proposal"
    assert a.classify_run(key, r, "a9", "audit", oom=True) == "8.4_reconcile"
    assert a.classify_run(key, r, "w0", "baseline", oom=True) == "STOP"
    with pytest.raises(ValueError):
        a.classify_run(key, r, "w0", "proposal", oom=True)
