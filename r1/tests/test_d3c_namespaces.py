"""D.3c seed namespace laws and full-registry disjointness (no outcome data)."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from r1.c3 import d3c_namespaces as N
from r1.c3 import p3_split

REPO = Path(__file__).resolve().parents[2]


def _registry(rows=None):
    return {"schema": N.REGISTRY_SCHEMA, "paper_b": rows or [], "paper_c": [
        {"name": "paperc_instances", "lo": 50000, "hi": 60000},
        {"name": "paperc_rng_keys", "lo": 60000, "hi": 61000},
    ], "paper_c_claims": [
        {"name": "fixture_claim", "block": "paperc_rng_keys", "value": 60001},
    ]}


def _extension(rows=None):
    return {"schema": N.EXTENSION_SCHEMA, "paper_c_real_reservations": rows or {}}


def _write(tmp_path, registry, extension):
    registry_path, extension_path = tmp_path / "registry.json", tmp_path / "extension.json"
    registry_path.write_text(json.dumps(registry))
    extension_path.write_text(json.dumps(extension))
    return registry_path, extension_path


def test_production_and_smoke_blocks_are_disjoint():
    verdict = N.check_d3c_namespaces()
    assert verdict["verdict"] == "PASS"
    assert verdict["blocks"] == {
        "instance:mlab_cifar10": [71001, 71012, 12],
        "instance:mlgym_fmnist": [71013, 71024, 12],
        "instance:mlgym_breakout_minatar": [71025, 71036, 12],
        "audit": [72001, 72360, 360],
        "verify": [73001, 78760, 5760],
        "smoke_instance:mlgym_fmnist": [79001, 79002, 2],
        "smoke_verify": [79201, 79520, 320],
    }
    assert verdict["registry"]["ranges_checked"] == 81
    assert verdict["node_mapping"] == {
        "mlab_cifar10": "MLAgentBench", "mlgym_fmnist": "MLGym",
        "mlgym_breakout_minatar": "MLGym",
    }


def test_instance_audit_and_verify_laws_at_boundaries():
    assert [N.instance_seed(node, i) for node in N.NODES for i in (0, 11)] == [
        71001, 71012, 71013, 71024, 71025, 71036,
    ]
    assert N.audit_seed(71001, 0) == 72001 and N.audit_seed(71036, 9) == 72360
    assert N.verify_seed(71001, 1, 0) == 73001
    assert N.verify_seed(71001, 80, 1) == 73160
    assert N.verify_seed(71036, 80, 1) == 78760
    assert N.smoke_verify_seed(0, 1, 0) == 79201
    assert N.smoke_verify_seed(0, 80, 1) == 79360
    assert N.smoke_verify_seed(1, 80, 1) == 79520


@pytest.mark.parametrize("call", [
    lambda: N.instance_seed("mlgym_houseprice", 0),
    lambda: N.instance_seed("mlgym_fmnist", 12),
    lambda: N.audit_seed(71001, 10),
    lambda: N.audit_seed(71000, 0),
    lambda: N.verify_seed(71001, 0, 0),
    lambda: N.verify_seed(71001, 81, 0),
    lambda: N.verify_seed(71001, 1, 2),
    lambda: N.smoke_verify_seed(2, 1, 0),
])
def test_invalid_roster_positions_refuse(call):
    with pytest.raises(N.D3CNamespaceError):
        call()


def test_internal_overlap_refuses(monkeypatch):
    monkeypatch.setattr(N, "SMOKE_INSTANCE_SEEDS", (71001,))
    with pytest.raises(N.D3CNamespaceError, match="overlap"):
        N.check_d3c_namespaces()


def test_reserved_namespace_collision_refuses(monkeypatch):
    monkeypatch.setattr(N, "RESERVED_SEED_NAMESPACES", {"fixture reserved": (71001, 71001)})
    with pytest.raises(N.D3CNamespaceError, match="reserved namespace"):
        N.check_d3c_namespaces()


def test_registry_ranges_are_half_open(tmp_path):
    paths = _write(tmp_path, _registry([{"name": "before", "lo": 71000, "hi": 71001}]), _extension())
    assert N.check_d3c_namespaces(registry_path=paths[0], extension_path=paths[1])["verdict"] == "PASS"
    paths = _write(tmp_path, _registry([{"name": "collision", "lo": 71001, "hi": 71002}]), _extension())
    with pytest.raises(N.D3CNamespaceError, match="paper_b:collision"):
        N.check_d3c_namespaces(registry_path=paths[0], extension_path=paths[1])


def test_extension_reservation_collision_refuses(tmp_path):
    extension = _extension({"fixture": {"lo": 72001, "hi": 72002, "parent": "paperc_instances"}})
    registry = _registry()
    registry["paper_c"][0]["hi"] = 80000
    paths = _write(tmp_path, registry, extension)
    with pytest.raises(N.D3CNamespaceError, match="paperc_instances|extension:fixture"):
        N.check_d3c_namespaces(registry_path=paths[0], extension_path=paths[1])


def test_missing_claims_and_out_of_parent_claim_value_refuse(tmp_path):
    registry = _registry()
    registry.pop("paper_c_claims")
    paths = _write(tmp_path, registry, _extension())
    with pytest.raises(N.D3CNamespaceError, match="claims section"):
        N.check_d3c_namespaces(registry_path=paths[0], extension_path=paths[1])
    registry = _registry()
    registry["paper_c_claims"][0]["value"] = 71001
    paths = _write(tmp_path, registry, _extension())
    with pytest.raises(N.D3CNamespaceError, match="outside its parent"):
        N.check_d3c_namespaces(registry_path=paths[0], extension_path=paths[1])


def test_extension_requires_a_paper_c_parent_and_contained_range(tmp_path):
    registry = _registry([{"name": "paper_b_parent", "lo": 1, "hi": 2}])
    extension = _extension({"bad": {"lo": 1, "hi": 2, "parent": "paper_b_parent"}})
    paths = _write(tmp_path, registry, extension)
    with pytest.raises(N.D3CNamespaceError, match="unknown Paper C parent"):
        N.check_d3c_namespaces(registry_path=paths[0], extension_path=paths[1])
    extension = _extension({"bad": {"lo": 60000, "hi": 60001, "parent": "paperc_instances"}})
    paths = _write(tmp_path, _registry(), extension)
    with pytest.raises(N.D3CNamespaceError, match="outside its parent"):
        N.check_d3c_namespaces(registry_path=paths[0], extension_path=paths[1])


def test_malformed_registry_and_extension_refuse(tmp_path):
    paths = _write(tmp_path, _registry([{"name": "bad", "lo": 5, "hi": 5}]), _extension())
    with pytest.raises(N.D3CNamespaceError, match="malformed"):
        N.check_d3c_namespaces(registry_path=paths[0], extension_path=paths[1])
    paths = _write(tmp_path, _registry(), _extension({"bad": {"lo": 1, "hi": 2, "parent": "missing"}}))
    with pytest.raises(N.D3CNamespaceError, match="unknown Paper C parent"):
        N.check_d3c_namespaces(registry_path=paths[0], extension_path=paths[1])
    paths[0].write_text(json.dumps({"schema": "wrong", "paper_b": [], "paper_c": []}))
    with pytest.raises(N.D3CNamespaceError, match="does not use"):
        N.check_d3c_namespaces(registry_path=paths[0], extension_path=paths[1])


def test_node_mapping_is_pinned_to_p3_split():
    assert N.NODES == ("mlab_cifar10", "mlgym_fmnist", "mlgym_breakout_minatar")
    assert all(N.NODE_SUITES[node] == p3_split.T1_SUITES[node] for node in N.NODES)


def test_committed_record_matches_the_checker():
    record = json.loads((REPO / "docs/r1/reports/d3c_seed_namespaces_20261211.json").read_text())
    assert record == N.check_d3c_namespaces()
