"""Synthetic assignments only. Never load the private pilot record."""
import copy
import hashlib
import json

import pytest

from r1.c3 import budget_pilot as P, budget_pilot_batch as bridge
from r1.tests import test_budget_pilot as fixture


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


@pytest.fixture(scope="module")
def original():
    return fixture.build()


@pytest.fixture(autouse=True)
def no_selection(monkeypatch, original):
    def forbidden(*args, **kwargs):
        pytest.fail("attempted assignment after freeze")
    monkeypatch.setattr(P, "build_manifest", forbidden)
    monkeypatch.setattr(P, "_generator", forbidden)


def check(roster, inventory):
    return P.check_frozen_exclusions(canonical(roster), P.digest(roster), inventory, P.digest(inventory))


def test_updated_inventory_projects_same_order_without_private_draws(original):
    inventory = fixture.registry()
    inventory["pending"] = [[1, 2]]
    assert P.digest(inventory) != original["registry_sha256"]
    costs = {s.key: dict(device_seconds=10, cpu_seconds=10, tokens=0,
                         reserved_charge=10, currency="CNY") for s in fixture.starts()}
    roots = bridge.project_frozen_roots(canonical(original), P.digest(original), inventory,
                                        P.digest(inventory), costs)
    assert len(roots) == 56
    for public, private in zip(roots, (r for group in original["batches"] for r in group)):
        start = P.Start(**private["start"])
        assert public == dict(root_id=start.key, task=start.node, seeds=[start.instance],
                              arms=["F", "S"], budgets=dict(costs[start.key], worker_runs=90,
                                                          manager_calls=320),
                              audit_policy=dict(required=True, paired=True, fresh_seeds=10,
                                                empty_allowed=False),
                              children=[dict(arm=name[0], cap=int(name[1:]), action="search",
                                             repeat=0, seed=start.instance) for name in private["order"]])
    with pytest.raises(P.PilotStop, match="snapshot"):
        P.validate_manifest(original, P.digest(original), fixture.starts(), original["master"],
                            inventory, P.digest(inventory))


def test_no_resampling_on_any_late_overlap(original):
    last = original["batches"][-1][-1]
    for value in [original["master"], last["start"]["instance"], last["audits"][-1],
                  *(cap[field][-1][-1] for cap in last["caps"].values()
                    for field in ("manager", "pairs"))]:
        inventory = fixture.registry()
        if value == last["caps"]["40"]["manager"][-1][-1]:
            inventory["prior_d26"].append(value)
        else:
            inventory["pending"].append([value, value + 1])
        with pytest.raises(P.PilotStop, match="^frozen seed collision$"):
            bridge.project_frozen_roots(canonical(original), P.digest(original), inventory,
                                        P.digest(inventory), {})


def test_pins_and_canonical_bytes(original):
    inv = fixture.registry()
    raw = canonical(original)
    for data, pin, current_pin in [(raw, "a" * 64, P.digest(inv)),
                                   (raw, P.digest(original), "b" * 64),
                                   (raw + b"\n", hashlib.sha256(raw + b"\n").hexdigest(), P.digest(inv))]:
        with pytest.raises(P.PilotStop):
            P.check_frozen_exclusions(data, pin, inv, current_pin)


@pytest.mark.parametrize("change", [dict(prior_d26=[]), dict(complete=False), dict(paper_c={}),
                                     dict(pending=[[3, 3]]), dict(pending=[[1, True]]),
                                     dict(prior_d26="7"), dict(pending=[[1]]), dict(pending=None)])
def test_inventory_gaps(original, change):
    with pytest.raises(P.PilotStop):
        check(original, dict(fixture.registry(), **change))


def test_assignment_and_harness_drift(original, monkeypatch):
    inv = fixture.registry()
    for mutate in (lambda r: r["audits"].pop(), lambda r: r["caps"]["40"]["manager"].pop(),
                   lambda r: r["caps"]["5"]["pairs"][-1].reverse(),
                   lambda r: r["audits"].__setitem__(0, original["master"])):
        malformed = copy.deepcopy(original)
        mutate(malformed["batches"][0][0])
        with pytest.raises(P.PilotStop):
            check(malformed, inv)
    monkeypatch.setattr(P, "manager_seed", lambda *args: -1)
    with pytest.raises(P.PilotStop, match="frozen stream drift"):
        check(original, inv)
