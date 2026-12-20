"""compute/20261219-75 add. 146 item 2 (Science isolation reassessment W1): the automated inter-proof gate of the
compressed six-proof chain. INACTIVE module; Tier-2 CPU only, no GPU, no transport, no launch.

Each condition the ruling names (delayed settlement, duplicate receipts, stale leases, monitoring gaps,
foreign occupancy, insufficient remaining time) and the gate's other inputs must block the next receipt."""
from __future__ import annotations

import hashlib

import pytest

from r1.c3 import b4f_w1_chain as W

BOUND = {"index": 5, "uuid": "GPU-5", "pci_bus_id": "0000:81:00.0", "device_node": "/dev/nvidia5"}
RECEIPT = b'{"proof": "proof-01c-t95-injob", "pass": true}\n'


def _ok(**over):
    F = 1000.0
    kw = dict(
        index=1,
        previous={"proof": "proof-01c-t95-injob", "unit_id": "u01c", "F": F, "verdict": {"pass": True},
                  "receipt_sha256": hashlib.sha256(RECEIPT).hexdigest()},
        receipt_bytes=RECEIPT,
        releases=[{"unit_id": "u01c", "released": True, "by": "containment_settlement", "uuid": "GPU-5",
                   "at": F + 12.0}],
        idle_probe={"observed_at": F + 25.0, "uuid": "GPU-5", "processes": 0, "contexts": 0,
                    "foreign_processes": []},
        settlement={"settled": True, "at": F + 18.0},
        ledger={"reconciled": True, "charges": [{"unit_id": "u01c", "card_seconds": 101.3}],
                "remaining_gpu_s": 1900.0, "active_leases": []},
        mapping_now=dict(BOUND), bound=dict(BOUND), monitor_gaps_s=[1.0, 1.2],
        exclusion_until=F + 4000.0, privileges_ok=True, now=F + 30.0, window_end=F + 3000.0,
        gate_s=120.0, hand_back_s=300.0, used_identities=["proof-01c-t95-injob"],
        next_identity="proof-02c-t95-external")
    kw.update(over)
    return kw


def test_all_conditions_resolved_admits_the_next_proof():
    res = W.gate(**_ok())
    assert res["admit"] is True and res["refusals"] == [] and res["next"] == "proof-02c-t95-external"


def _refuses(reason, **over):
    res = W.gate(**_ok(**over))
    assert res["admit"] is False and reason in res["refusals"], res
    return res


def test_delayed_settlement_blocks():
    _refuses("settlement_delayed", settlement={"settled": True, "at": 1000.0 + 21.5})
    _refuses("settlement_missing", settlement=None)


def test_duplicate_release_receipts_block():
    rel = _ok()["releases"][0]
    _refuses("duplicate_release_receipts", releases=[rel, dict(rel, at=rel["at"] + 1.0)])
    _refuses("release_missing", releases=[])
    _refuses("release_not_attributed", releases=[dict(rel, by="operator")])


def test_stale_lease_blocks():
    _refuses("stale_lease", ledger=dict(_ok()["ledger"], active_leases=[{"unit_id": "u01c"}]))


def test_monitoring_gap_blocks():
    _refuses("monitoring_gap", monitor_gaps_s=[1.0, 5.5])
    _refuses("monitoring_gap", monitor_gaps_s=[])                       # no monitoring evidence is a gap


def test_foreign_occupancy_and_non_idle_card_block():
    probe = _ok()["idle_probe"]
    _refuses("foreign_occupancy", idle_probe=dict(probe, foreign_processes=[{"pid": 1}]))
    _refuses("card_not_idle", idle_probe=dict(probe, contexts=1))
    _refuses("idle_probe_other_card", idle_probe=dict(probe, uuid="GPU-6"))
    _refuses("idle_probe_not_after_release", idle_probe=dict(probe, observed_at=1000.0 + 5.0))
    _refuses("idle_probe_stale", now=1000.0 + 25.0 + W.MAX_PROBE_AGE_S + 1.0)


def test_insufficient_remaining_time_blocks():
    # next R 120 + gate 120 + hand-back 300 = 540 s needed
    _refuses("insufficient_remaining_time", window_end=1000.0 + 30.0 + 539.0)
    _refuses("insufficient_allowance", ledger=dict(_ok()["ledger"], remaining_gpu_s=119.0))


def test_ledger_charge_exactly_once_within_R():
    led = _ok()["ledger"]
    _refuses("charge_not_exactly_once", ledger=dict(led, charges=led["charges"] * 2))
    _refuses("charge_above_R", ledger=dict(led, charges=[{"unit_id": "u01c", "card_seconds": 121.0}]))
    _refuses("ledger_unreconciled", ledger=dict(led, reconciled=False))


def test_mapping_privileges_exclusion_and_durability():
    _refuses("device_mapping_changed", mapping_now=dict(BOUND, pci_bus_id="0000:82:00.0"))
    _refuses("privileges_changed", privileges_ok=False)
    _refuses("exclusion_not_effective_through_window", exclusion_until=1000.0 + 2000.0)
    _refuses("receipt_not_durable_or_digest_mismatch", receipt_bytes=RECEIPT + b" ")


def test_order_identity_and_fail_is_a_chain_stop():
    _refuses("next_identity_out_of_order", next_identity="proof-03b-t339-injob")
    _refuses("identity_already_used", used_identities=["proof-01c-t95-injob", "proof-02c-t95-external"])
    _refuses("previous_proof_out_of_order", previous=dict(_ok()["previous"], proof="proof-02c-t95-external"))
    res = _refuses("previous_not_pass", previous=dict(_ok()["previous"], verdict={"pass": False}))
    assert res["chain_stop"] is True                                    # zero retries: escalate, never re-run
    assert W.gate(**_ok(index=5))["admit"] is False                     # 6b is last; no gate after it
    assert W.gate(**_ok(index=0))["chain_stop"] is True


def test_window_is_costed_at_its_full_guaranteed_duration():
    assert (W.R_TOTAL_S, W.T_TOTAL_S) == (2020, 1870)
    w = W.window_s(entry_s=300.0, gate_s=120.0, hand_back_s=300.0)
    assert w["window_s"] == pytest.approx(3220.0) and w["fits_1h"] is True
    assert w["beyond_R_allowance_gpu_s"] == pytest.approx(1200.0)        # billed in full: not inside R
    assert W.window_s(entry_s=300.0, gate_s=200.0, hand_back_s=300.0)["fits_1h"] is False  # 1,600 > 1,580
