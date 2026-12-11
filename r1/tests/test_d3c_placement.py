"""D.3c C8 sidecar placement tests. Synthetic observations only; no host, GPU or label."""
from __future__ import annotations

import json

import pytest

from r1.c3 import d3c_placement as P

UUID_W = "GPU-11111111-1111-1111-1111-111111111111"
UUID_S = "GPU-22222222-2222-2222-2222-222222222222"
UUID_E = "GPU-33333333-3333-3333-3333-333333333333"


def request(**overrides):
    value = {
        "schema": P.REQUEST_SCHEMA, "host": "tasl2", "mode": "beside_worker",
        "worker_gpu_uuid": UUID_W, "sidecar_gpu_uuid": UUID_S, "endpoint_gpu_uuid": UUID_E,
        "required_worker_mib": 16000, "required_sidecar_mib": 6000, "headroom_mib": 2000,
        "max_foreign_processes": 0, "deployment_digest": "a" * 64, "lease_path": "/tmp/card.lock",
    }
    # Default beside_worker uses one card, as Q6(a) requires.
    value.update(worker_gpu_uuid=UUID_S, sidecar_gpu_uuid=UUID_S, endpoint_gpu_uuid=UUID_S)
    value.update(overrides)
    return value


def observation(**overrides):
    value = {
        "schema": P.OBSERVED_SCHEMA, "host": "tasl2", "gpu_uuid": UUID_S,
        "memory_total_mib": 24564, "memory_free_mib": 24000,
        "compute_apps": [{"gpu_uuid": UUID_S, "pid": 4242, "used_memory_mib": 564}],
        "own_pids": [4242], "sidecar_idle": True, "lease_held": True,
        "endpoint_gpu_uuid": UUID_S, "timestamp": "2026-12-11T18:00:00Z",
        "endpoint_digest": "a" * 64,
    }
    value.update(overrides)
    return value


def test_beside_worker_passes_with_measured_free_memory():
    record = P.from_payloads(request(), observation())
    assert record["verdict"] == "PASS"
    assert record["required_mib"] == 16000 + 6000 + 2000
    assert record["foreign"]["count"] == 0
    assert record["checks"]["same_card"] is True


def test_fixed_card_passes_and_does_not_require_the_worker_card():
    record = P.from_payloads(request(mode="fixed_card", worker_gpu_uuid=UUID_W, sidecar_gpu_uuid=UUID_S,
                                     endpoint_gpu_uuid=UUID_S, required_worker_mib=16000),
                             observation())
    assert record["verdict"] == "PASS" and record["required_mib"] == 6000 + 2000


def test_fixed_card_must_not_be_the_worker_card():
    with pytest.raises(P.D3CPlacementError, match="other than the worker"):
        P.from_payloads(request(mode="fixed_card", worker_gpu_uuid=UUID_S), observation())


def test_lease_and_deployment_digest_are_required():
    with pytest.raises(P.D3CPlacementError, match="deployment_digest"):
        P.from_payloads(request(deployment_digest=None), observation())
    with pytest.raises(P.D3CPlacementError, match="lease_path"):
        P.from_payloads(request(lease_path=None), observation())


def test_beside_worker_needs_a_positive_worker_reserve():
    with pytest.raises(P.D3CPlacementError, match="positive worker reserve"):
        P.from_payloads(request(required_worker_mib=0), observation())


def test_forged_pass_receipt_is_refused():
    forged = P.from_payloads(request(), observation())
    forged["checks"]["memory"] = False
    with pytest.raises(P.D3CPlacementError, match="does not recompute"):
        P.require_admitted(forged)
    with pytest.raises(P.D3CPlacementError, match="does not recompute"):
        P.write_admission(forged, "unused.json")


def test_free_memory_shortfall_fails_closed():
    record = P.from_payloads(request(), observation(memory_free_mib=1000))
    assert record["verdict"] == "FAIL"
    assert any("free memory" in reason for reason in record["reasons"])
    with pytest.raises(P.D3CPlacementError):
        P.require_admitted(record)


def test_foreign_process_on_the_card_fails():
    record = P.from_payloads(request(), observation(
        compute_apps=[{"gpu_uuid": UUID_S, "pid": 999, "used_memory_mib": 8000}]))
    assert record["verdict"] == "FAIL"
    assert record["foreign"]["count"] == 1
    assert any("foreign process" in reason for reason in record["reasons"])


def test_unknown_foreign_memory_is_a_failure():
    record = P.from_payloads(request(), observation(
        compute_apps=[{"gpu_uuid": UUID_S, "pid": 999, "used_memory_mib": "N/A"}]))
    assert record["verdict"] == "FAIL"
    assert any("unknown memory" in reason for reason in record["reasons"])


def test_beside_worker_requires_an_idle_sidecar_but_fixed_card_does_not():
    beside = P.from_payloads(request(), observation(sidecar_idle=False))
    assert beside["verdict"] == "FAIL"
    fixed = P.from_payloads(request(mode="fixed_card", worker_gpu_uuid=UUID_W), observation(sidecar_idle=False))
    assert fixed["verdict"] == "PASS"


def test_endpoint_uuid_and_digest_must_match():
    uuid = P.from_payloads(request(), observation(endpoint_gpu_uuid=UUID_E))
    assert uuid["verdict"] == "FAIL"
    digest = P.from_payloads(request(), observation(endpoint_digest="b" * 64))
    assert digest["verdict"] == "FAIL"


def test_lease_is_required_when_a_lease_path_is_declared():
    record = P.from_payloads(request(), observation(lease_held=False))
    assert record["verdict"] == "FAIL" and any("lease" in reason for reason in record["reasons"])


def test_beside_worker_must_name_one_card():
    with pytest.raises(P.D3CPlacementError, match="beside_worker"):
        P.from_payloads(request(worker_gpu_uuid=UUID_W), observation())


def test_write_admission_is_write_once(tmp_path):
    record = P.from_payloads(request(), observation())
    out = tmp_path / "placement.json"
    digest = P.write_admission(record, out)
    assert len(digest) == 64 and json.loads(out.read_text()) == record
    with pytest.raises(P.D3CPlacementError, match="already exists"):
        P.write_admission(record, out)


def test_malformed_request_and_observation_are_refused():
    with pytest.raises(P.D3CPlacementError, match="must use"):
        P.from_payloads({"schema": "wrong"}, observation())
    with pytest.raises(P.D3CPlacementError, match="fields"):
        P.from_payloads(request(extra=1), observation())
    with pytest.raises(P.D3CPlacementError, match="free memory exceeds"):
        P.from_payloads(request(), observation(memory_free_mib=30000))


def test_receipt_under_a_sealed_path_is_refused(tmp_path):
    record = P.from_payloads(request(), observation())
    sealed = tmp_path / "r1_sealed" / "placement.json"
    sealed.parent.mkdir(parents=True)
    with pytest.raises(P.D3CPlacementError, match="r1_sealed"):
        P.write_admission(record, sealed)


def test_failed_receipt_is_not_admitted():
    record = P.from_payloads(request(), observation(memory_free_mib=1000))
    with pytest.raises(P.D3CPlacementError, match="not admitted"):
        P.require_admitted(record)
